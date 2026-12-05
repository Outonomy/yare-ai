#!/usr/bin/env python3
"""Start a deck from folders of pictures: writes a first deck.py, a slide per picture, so only the words are left.

  scaffold.py <deck dir> <pictures dir>... [--title "…"] [--repo owner/name] [--pr-url TEMPLATE] [--ticket-url TEMPLATE]

deck.py is the deck's source from then on: fill in its titles, captions and `say`, reorder or add slides, then run
`python3 <deck dir>/deck.py` to write deck.json and build.py as usual. It never overwrites an existing deck.py.

Each picture (PNG, JPEG, GIF, WebP) becomes a slide, in name order. A folder named like `112-settle-up` gives the
section ("Settle up") and the PR (112: three digits or more, so `01-intro` is only a section); a file named
`03-add-expense-dialog.png` gives a draft title ("Add expense dialog"). A `captions.json` in a folder, a list of
{file, section, title, caption, note, prs}, is used instead where it names a file. Pictures are referenced where
they are, by a path relative to the deck, not copied.

Links: as in deckgen.py. --pr-url and --ticket-url take a template with {n}; --repo owner/name means GitHub;
with none of them, deck.py looks at the deck folder's `origin` remote when it runs.
"""
import argparse
import json
import os
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import PICTURE_TYPES, fail  # noqa: E402

ap = argparse.ArgumentParser(description='Start a deck.py from folders of pictures.')
ap.add_argument('deck', help='the deck folder to write deck.py into')
ap.add_argument('dirs', nargs='+', help='folders of pictures, one section each')
ap.add_argument('--title', default='Review')
ap.add_argument('--repo', help='GitHub owner/name, for PR and ticket links')
ap.add_argument('--pr-url', help='link template for a PR, with {n}')
ap.add_argument('--ticket-url', help='link template for a ticket, with {n}')
a = ap.parse_args()

d = pathlib.Path(a.deck).resolve()
if (d / 'deck.py').exists():
    fail(f'{d / "deck.py"} exists; not overwriting')
missing = [x for x in a.dirs if not pathlib.Path(x).is_dir()]
if missing:
    fail('not a folder: ' + ', '.join(missing))
d.mkdir(parents=True, exist_ok=True)

words = lambda t: re.sub(r'[-_]+', ' ', t).strip().capitalize()
slides = []
for folder in map(pathlib.Path, a.dirs):
    m = re.match(r'([\d-]*\d)?-?(.*)', folder.name)
    prs = [int(x) for x in re.findall(r'\d{3,}', m.group(1) or '')]
    section = words(m.group(2)) or words(folder.name)
    caps = {}
    if (folder / 'captions.json').exists():
        caps = {pathlib.Path(c['file']).name: c for c in json.loads((folder / 'captions.json').read_text())}
    for f in sorted(p for p in folder.iterdir() if p.suffix.lower() in PICTURE_TYPES):
        c = caps.get(f.name, {})
        s = {'section': c.get('section', section),
             'title': c.get('title') or words(re.sub(r'^\d+-', '', f.stem)),
             'caption': c.get('caption', ''), 'images': [os.path.relpath(f.resolve(), d)]}
        if c.get('prs') or prs:
            s['prs'] = c.get('prs') or prs
        if c.get('note'):
            s['note'] = c['note']
        s['say'] = ''
        slides.append(s)

titles = [s['title'] for s in slides]
for i, s in enumerate(slides):  # deckgen keeps numbers by title, so draft titles must differ
    if titles.count(s['title']) > 1:
        s['title'] = f"{s['title']} ({i + 1})"
opts = ''.join(f', {k}={v!r}' for k, v in (('repo', a.repo), ('pr_url', a.pr_url), ('ticket_url', a.ticket_url)) if v)
lines = ['# The deck\'s source: fill in titles, captions and say, then run this file to write deck.json.',
         f'import sys; sys.path.insert(0, {str(HERE)!r})',
         'from deckgen import Deck, table',
         f'd = Deck(__file__, {a.title!r}, \'\'{opts})',
         f"d.slide(section='Overview', title={a.title!r}, caption='', say='')"]
for s in slides:
    lines.append('d.slide(' + ', '.join(f'{k}={v!r}' for k, v in s.items()) + ')')
lines.append('d.save()')
(d / 'deck.py').write_text('\n'.join(lines) + '\n')
print(f'{len(slides)} pictures → {d / "deck.py"}; fill in titles, captions and say, then run it')
