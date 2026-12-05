"""Tests for the parts of the deck scripts that need no browser, speech model or text finder.

  python3 -m unittest discover -s <this folder>

Each test writes only inside its own temporary folder.
"""
import json
import pathlib
import struct
import sys
import tempfile
import unittest
import zlib

SKILL = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL))

import build  # noqa: E402
import common  # noqa: E402
import storygen  # noqa: E402
import video  # noqa: E402


def png(w, h):
    chunk = lambda kind, data: struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    raw = b''.join(b'\0' + b'\xff' * (w * 3) for _ in range(h))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))


def jpeg_header(w, h):
    """Enough of a JPEG for its size to be read: start, an APP0 segment, a frame header."""
    app0 = b'JFIF\0\x01\x01\0\0\x01\0\x01\0\0'
    sof = struct.pack('>BHHB', 8, h, w, 3) + b'\x01\x22\0\x02\x11\x01\x03\x11\x01'
    return (b'\xff\xd8' + b'\xff\xe0' + struct.pack('>H', len(app0) + 2) + app0
            + b'\xff\xc0' + struct.pack('>H', len(sof) + 2) + sof + b'\xff\xd9')


class Pictures(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = pathlib.Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_sizes_of_png_jpeg_gif(self):
        (self.dir / 'a.png').write_bytes(png(30, 20))
        (self.dir / 'b.jpg').write_bytes(jpeg_header(640, 480))
        (self.dir / 'c.gif').write_bytes(b'GIF89a' + struct.pack('<HH', 7, 9) + b'\0' * 8)
        self.assertEqual(common.image_size(self.dir / 'a.png'), (30, 20))
        self.assertEqual(common.image_size(self.dir / 'b.jpg'), (640, 480))
        self.assertEqual(common.image_size(self.dir / 'c.gif'), (7, 9))

    def test_unknown_file_is_an_error(self):
        (self.dir / 'x.png').write_bytes(b'not a picture at all')
        with self.assertRaises(ValueError):
            common.image_size(self.dir / 'x.png')

    def test_gitignore_keeps_existing_lines(self):
        (self.dir / '.gitignore').write_text('notes/\n')
        common.ensure_ignored(self.dir, ['publish/', 'notes/'])
        self.assertEqual((self.dir / '.gitignore').read_text(), 'notes/\npublish/\n')

    def test_pinned_pictures_follow_boxes_only(self):
        beats = [{'show': ['a.png', 'b.png'], 'marks': [{'on': 1, 'find': {'box': [0, 0, 5, 5]}}]},
                 {'say': 'keeps what is on screen', 'zoom': {'box': [0, 0, 5, 5]}},
                 {'show': ['c.png'], 'zoom': 'Some text'}]
        self.assertEqual(storygen.boxed_pictures(beats), {'a.png', 'b.png'})


class Words(unittest.TestCase):
    def test_look_alikes_fold_together(self):
        for want, read in (('Paid', 'Раid'), ('Settle up — 3 payments', 'Settle up - 3 payments'), ('Ana · $48.00', 'Ana • $48.00'),
                           ('Owes $24.00', '0wes $24.00'), ('Internet', 'lnternet'), ('Add expense…', 'Add expense...'),
                           ("Each person's share", 'Each person’s share')):
            self.assertEqual(video.norm(want), video.norm(read), (want, read))

    def test_different_words_stay_apart(self):
        self.assertNotEqual(video.norm('Save'), video.norm('Cancel'))


class Numbers(unittest.TestCase):
    def test_numbering_before_and_after_the_freeze(self):
        slides = build.number([{'title': 'a'}, {'title': 'b'}, {'title': 'c'}])
        self.assertEqual([s['n'] for s in slides], [1, 2, 3])
        frozen = build.number([{'title': 'a', 'n': 1}, {'title': 'new'}, {'title': 'b', 'n': 2}])
        self.assertEqual([s['n'] for s in frozen], [1, '1.1', 2])

    def test_a_number_once_given_never_moves(self):
        # frozen [Expenses 1, Settle up 2]; "Add expense" inserted after 1 becomes 1.1
        first = build.number([{'title': 'Expenses', 'n': 1}, {'title': 'Add expense'}, {'title': 'Settle up', 'n': 2}])
        self.assertEqual(first[1]['n'], '1.1')
        # later, "Split by shares" lands before it: 1.1 stays with Add expense
        second = build.number([{'title': 'Expenses', 'n': 1}, {'title': 'Split by shares'},
                               {'title': 'Add expense', 'n': '1.1'}, {'title': 'Settle up', 'n': 2}])
        self.assertEqual([s['n'] for s in second], [1, '1.2', '1.1', 2])
        # Add expense deleted: its number is never handed to a new slide
        third = build.number([{'title': 'Expenses', 'n': 1}, {'title': 'Balances'}, {'title': 'Settle up', 'n': 2}],
                             used=['1', '1.1', '1.2', '2'])
        self.assertEqual(third[1]['n'], '1.3')

    def test_pictures_then_points_are_lettered(self):
        s = {'n': 4, 'title': 't', 'images': ['p/x.png', {'src': 'p/y.JPG'}], 'points': ['one']}
        self.assertEqual([(k, l) for k, l, _ in build.items(s)], [('pic', 'a'), ('pic', 'b'), ('pt', 'c')])
        self.assertEqual(build.pictures({'slides': [s]})[1][1], 'p/4b.jpg')


class Layout(unittest.TestCase):
    def test_region_stays_inside_the_picture(self):
        for box in ([0, 0, 10, 10], [1590, 990, 10, 10], [700, 400, 50, 20]):
            x, y, w, h = video.region(box, 1600, 1000, 16 / 9, 50)
            self.assertTrue(0 <= x and 0 <= y and x + w <= 1600.001 and y + h <= 1000.001, (box, (x, y, w, h)))

    def test_notes_read_jotted_numbers_once(self):
        import subprocess
        with tempfile.TemporaryDirectory() as t:
            d = pathlib.Path(t)
            (d / 'deck.json').write_text(json.dumps({'title': 'Tally', 'slides': [
                {'title': 'Opening', 'n': 1}, {'title': 'Settle up', 'n': 5}, {'title': 'Calls', 'n': 12}]}))
            (d / 'n.txt').write_text('slide 5: what does this mean?\n12: go with (a)\n#1 - typo\n1. a list item\n')
            for _ in range(2):
                subprocess.run([sys.executable, str(SKILL / 'notes.py'), str(d), str(d / 'n.txt')], check=True,
                               capture_output=True)
            rows = [l for l in (d / 'review-comments.md').read_text().splitlines() if l.startswith('| ') and '---' not in l][1:]
            self.assertEqual([r.split(' | ')[0] for r in rows], ['| 5 Settle up', '| 12 Calls', '| 1 Opening'])
            self.assertIn('typo a list item', rows[2])   # a list marker is dropped; the line joins the row before

    def test_notes_a_closing_line_is_general(self):
        import subprocess
        cases = {
            'at 1:40 the message reads well.\nThe rest is fine.\n': [('6', 'the message reads well'), ('General', 'The rest is fine')],
            'slide 5 drop it. Everything else looks good': [('5', 'drop it'), ('General', 'Everything else looks good')],
            '12: the rest of the list is too long': [('12', 'the rest of the list is too long')],
            # a numbered list of comments, as the owner typed it in the smoke run
            '1. Slide 5: yes, stopping ends future months only.\n2. On 7b the label is wrong.\n3. Slide 12: keep it.'
            '\nThe rest is fine.\n': [('5', 'yes, stopping ends future months only'), ('7b', 'the label is wrong'),
                                       ('12', 'keep it'), ('General', 'The rest is fine')],
            # a slide named at a line's start is not a list marker
            '6: a comma and two digits is a decimal point\n5b the box is too big\n12) fine':
                [('6', 'a comma and two digits is a decimal point'), ('5b', 'the box is too big'), ('12', 'fine')],
        }
        for notes, want in cases.items():
            with tempfile.TemporaryDirectory() as t:
                d = pathlib.Path(t)
                (d / 'deck.json').write_text(json.dumps({'title': 'Tally', 'slides': [
                    {'title': 'A', 'n': 5}, {'title': 'B', 'n': 6}, {'title': 'D', 'n': 7}, {'title': 'C', 'n': 12}]}))
                (d / 'timing.json').write_text(json.dumps({'5': 0, '6': 90, '12': 200}))
                (d / 'n.txt').write_text(notes)
                subprocess.run([sys.executable, str(SKILL / 'notes.py'), str(d), str(d / 'n.txt')], check=True,
                               capture_output=True)
                rows = [l.split(' | ') for l in (d / 'review-comments.md').read_text().splitlines()
                        if l.startswith('| ') and '---' not in l][1:]
                self.assertEqual([(r[0][2:].split(' ')[0], r[1]) for r in rows], want, notes)

    def test_the_page_links_its_video_only_when_named(self):
        import subprocess
        with tempfile.TemporaryDirectory() as t:
            d = pathlib.Path(t)
            slides = [{'title': 'Settle up', 'caption': 'Fewer payments.'}]
            run = lambda: subprocess.run([sys.executable, str(SKILL / 'build.py'), str(d)], check=True,
                                         capture_output=True, text=True).stdout
            (d / 'deck.json').write_text(json.dumps({'title': 'Tally', 'slides': slides}))
            out = json.loads(run().splitlines()[-1])
            self.assertNotIn('class="video"', (d / 'publish/index.html').read_text())
            self.assertEqual(out['files'], ['index.html'])
            (d / 'review.mp4').write_bytes(b'not really a video')
            (d / 'deck.json').write_text(json.dumps({'title': 'Tally', 'video': 'review.mp4', 'answer': 'message',
                                                     'slides': slides}))
            out = json.loads(run().splitlines()[-1])
            page = (d / 'publish/index.html').read_text()
            self.assertIn('<video controls preload="none" src="review.mp4"', page)
            self.assertIn('<a href="review.mp4">', page)
            self.assertNotIn('poster=', page)
            self.assertIn('takes no comments', page)
            self.assertIn('1 slide.', page)
            self.assertIn('so <code>1</code> names it', page)   # the header's example is a slide this deck has
            self.assertIn('review.mp4', out['files'])
            self.assertTrue((d / 'publish/review.mp4').exists())
            (d / 'review.jpg').write_bytes(b'a still')   # video.py's first shot, beside the video
            out = json.loads(run().splitlines()[-1])
            self.assertIn('poster="review.jpg"', (d / 'publish/index.html').read_text())
            self.assertIn('review.jpg', out['files'])
            (d / 'deck.json').write_text(json.dumps({'title': 'Tally', 'slides': slides}))
            run()
            self.assertFalse((d / 'publish/review.mp4').exists())
            self.assertFalse((d / 'publish/review.jpg').exists())
            self.assertNotIn('<video', (d / 'publish/index.html').read_text())

    def test_a_zoom_moves_rather_than_cut_a_line(self):
        header = {'text': 'Tally', 'x': 40, 'y': 20, 'w': 120, 'h': 40}
        view = [0, 40, 800, 450]                  # its top edge runs through the header
        self.assertEqual(video.cut_lines(view, [header]), [header])
        moved = video.uncut(view, [100, 200, 300, 60], [header], 1000)
        self.assertEqual(video.cut_lines(moved, [header]), [])
        self.assertEqual(moved[2:], view[2:])     # moved, never resized

    def test_expand_adds_pauses_and_carries_the_picture(self):
        beats = video.expand({'beats': [{'slide': 1, 'say': 'a', 'show': ['p.png']}, {'slide': 1, 'say': 'b'},
                                        {'slide': 2, 'say': 'c', 'show': ['q.png']}]})
        self.assertEqual(beats[1]['show'], ['p.png'])
        self.assertTrue(beats[2].get('_pause'))
        self.assertEqual(len(beats), 4)


if __name__ == '__main__':
    unittest.main()
