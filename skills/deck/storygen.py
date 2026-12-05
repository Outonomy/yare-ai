"""Write a deck's video storyboard: imported by <deck>/story.py, which writes story.json for video.py.

    import sys; sys.path.insert(0, '<the folder holding this file>')
    from storygen import Story
    s = Story(__file__, 'Tally: splitting by shares', sub='What changed in Add expense, and one call for you')
    s.beat(1, 'What is said over this shot.')                       # the first beat, over the title
    s.beat(2, 'One or two sentences.', show=['pictures/split-before.png', 'pictures/split-after.png'],
           zoom={'panel': 'Split'}, marks=[{'on': 1, 'find': 'By shares'}], caption='Add expense › Split')
    s.save()

A beat is one shot and one or two spoken sentences. Its first argument is the slide number it belongs to, as on
the review page; the video's chapters and the badge in its corner use it. Its fields:
  show     one picture, or two (Before and After; side by side or stacked, whichever shows them larger). Paths
           from the deck folder; PNG, JPEG, GIF or WebP. A file name with "before" or "after" in it gets that
           label; labels=[...] overrides. Two different files: one picture twice is shown twice, but say so with
           labels, since nothing else tells them apart.
  zoom     what to fill the frame with, the same region on both pictures of a pair:
             'text'               a line of text in the picture, found by the text finder; it takes the rest of
                                  its row (a label keeps its values) unless that makes the zoom weak, or row=False
             ['text', 'text']     several, boxed together: from a heading to the last line under it, say
             {'panel': 'text'}    the same-coloured panel around that text (a dialog, a card, a pane)
             {'box': [x, y, w, h]} picture pixels, from the top-left corner
           zooms=[a, b] gives each picture of a pair its own. A zoom that would show its subject no larger than
           the full picture becomes a mark on it.
  marks    yellow boxes: [{'on': 0 or 1, 'find': any zoom form}]
  caption  a short line under the picture: how you get here (a key, a menu)
  list     {'items': [[key, text], ...], 'hi': i}: a list on screen, item i lit (-1 all); for openings and decisions
  hold     extra seconds on this beat; margin: picture pixels around a zoom (default 50)
  row      False: a text zoom keeps to the text itself, not its whole row (for wide tables)
  nopause  no pause after this slide
A first beat with nothing to show is spoken over the title: the video's first frame and its thumbnail. A later
beat with nothing to show keeps what is on screen.

save() records the size and a fingerprint of every picture that a pixel box ({'box': ...}) points into, and keeps
the first record it made. video.py --check reports a picture that has changed since, because its boxes point at
the old picture's pixels; once they are checked, video.py --accept-pictures records the new one.
"""
import hashlib
import json
import pathlib


def you(text):
    """A reviewer's own words as a caption: 'You: “…”'."""
    return f'You: “{text}”'


def fingerprint(path):
    return hashlib.sha1(pathlib.Path(path).read_bytes()).hexdigest()


def has_box(spec):
    if isinstance(spec, list):
        return any(has_box(s) for s in spec)
    return isinstance(spec, dict) and 'box' in spec


def boxed_pictures(beats):
    """Paths of the pictures that a pixel box points into, following a beat that keeps what is on screen."""
    out, shown = set(), []
    for b in beats:
        if 'show' in b or 'list' in b or 'title' in b:
            shown = b.get('show', [])
        if not shown:
            continue
        if has_box(b.get('zoom')):
            out.update(shown)
        for k, z in enumerate(b.get('zooms') or []):
            if has_box(z) and k < len(shown):
                out.add(shown[k])
        for m in b.get('marks') or []:
            if has_box(m.get('find')) and m.get('on', 0) < len(shown):
                out.add(shown[m.get('on', 0)])
    return out


class Story:
    def __init__(self, source, title, sub='', voice=None, speed=None):
        self.path = pathlib.Path(source).resolve().with_name('story.json')
        self.spec = {'title': title, 'beats': []}
        if sub:
            self.spec['sub'] = sub
        if voice:
            self.spec['voice'] = voice
        if speed:
            self.spec['speed'] = speed
        self.title, self.sub = title, sub

    def beat(self, slide, say, **k):
        if isinstance(k.get('show'), str):
            k['show'] = [k['show']]
        b = {'slide': slide, 'say': say, **k}
        if not self.spec['beats'] and not (k.get('show') or k.get('list')):
            b.update(title=self.title, sub=self.sub)      # the opening line, over the title
        self.spec['beats'].append(b)
        return b

    def save(self):
        old = {}
        if self.path.exists():
            old = json.loads(self.path.read_text()).get('pinned', {})
        pinned = {}
        for rel in sorted(boxed_pictures(self.spec['beats'])):
            f = self.path.parent / rel
            if rel in old:
                pinned[rel] = old[rel]
            elif f.exists():
                pinned[rel] = {'sha1': fingerprint(f)}
        if pinned:
            self.spec['pinned'] = pinned
        self.path.write_text(json.dumps(self.spec, indent=1, ensure_ascii=False) + '\n')
        print(f"{len(self.spec['beats'])} beats → {self.path}")


if __name__ == '__main__':   # imported, not run: say how to use it
    print(__doc__)
