#!/usr/bin/env python3
"""Split review notes (a voice-note transcript or typed text) into one row per slide mentioned.

  notes.py <deck dir> <notes.txt>      appends rows to <deck dir>/review-comments.md; a row already there is not added again

A new row starts at each "slide 14", "slide 14b", "slide 14.1", or "at 3:20" (a time in the video, mapped to its
slide through the timing.json video.py writes); and at a line that begins with a slide number and ":", ")", a dash
("12: …", "12b - …", "14.1) …", "8b …", also "#12", "s12", "On 7b"), or with a time ("3:20 …"). A list marker
at a line's start is dropped first: a bullet, a number with a dot ("1. Slide 4: …"), or a number with a bracket
before a slide reference ("2) On 7b …"). Text before the first mention is a "General" row, and so is a sentence
for everything not named ("The rest is fine.", "Everything else looks good."), wherever it comes. The Handling column
is left blank, to fill in once each comment is understood. The trigger words are English.
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build import number  # noqa: E402

if len(sys.argv) != 3:
    sys.exit(__doc__)
d, notes = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2])
for f in (d / 'deck.json', notes):
    if not f.exists():
        sys.exit(f'error: {f} not found')
deck = json.loads((d / 'deck.json').read_text())
titles = {str(s['n']): s['title'] for s in number(deck['slides'], deck.get('used', []))}
tf = d / 'timing.json'
starts = sorted((t, n) for n, t in json.loads(tf.read_text()).items()) if tf.exists() else []


def at(m, s):
    t = int(m) * 60 + int(s)
    hit = [n for start, n in starts if start <= t + 0.5]
    return hit[-1] if hit else None


raw = notes.read_text()
# A list marker at the start of a line is dropped first: a bullet ("-", "*", "•", ">"), and a plain number with a dot
# ("1. Slide 4: …", "3. the colours"), or with a bracket when a slide reference follows it ("2) On 7b …"). What is
# left is read as below, so "4: …", "4) …", "8b …" and "14.1) …" still name a slide: a slide is a number with ":", a
# dash, a letter or a decimal part, or a bracket with no slide named after it.
SLIDE_NEXT = r'(?=(?:on |in )?(?:slides? |#|s(?=\d))?\d+(?:\.\d+)?[a-z]?\b\s*(?:[:)–—-]|\s)|(?:on|in|slides?) \d)'
raw = re.sub(r'(?mi)^[ \t]*(?:[-*•>][ \t]+|\d{1,2}\.[ \t]+|\d{1,2}\)[ \t]+' + SLIDE_NEXT + ')', '', raw)
raw = re.sub(r'(?mi)^(?:on|in) (?=\d+(?:\.\d+)?[a-z]?\b)', '', raw)          # "On 7b, …" at a line's start
raw = re.sub(r'(?mi)^(\d+(?:\.\d+)?[a-z])(?=\s)', r'\1:', raw)                # "8b the box …": a lettered item
# Notes typed fast start a line with the slide alone: "12: …", "12b - …", "14.1) …", "#12 …", "s12: …", or a time,
# "3:20 …". Each is rewritten as "slide 12 …" or "at 3:20 …" so one pattern below splits them all.
raw = re.sub(r'(?mi)^[ \t>*•-]*(\d{1,2}[:.]\d\d)\b', r'at \1', raw)
raw = re.sub(r'(?mi)^[ \t>*•-]*(?:[#sp](\d+(?:\.\d+)?[a-z]?)\b\s*(?:[:)–—]|-(?=\s))?'
             r'|(\d+(?:\.\d+)?[a-z]?)\s*(?:[:)–—]|-(?=\s)))\s*', lambda m: f'slide {m.group(1) or m.group(2)} ', raw)
text = re.sub(r'\s+', ' ', raw).strip()
# A sentence that speaks for everything not named ("The rest is fine.", "Everything else looks good.") answers every
# slide left without a comment, so it starts a General row instead of joining the last slide's.
text = re.sub(r'(?i)(?:^|(?<=[.!?;] ))(?=(?:the rest(?! of th)|all the rest(?! of th)|everything else|all else|anything else|'
              r'(?:in )?general(?:ly)?[:,])\b)', '\x00general ', text)
clean = lambda c: re.sub(r'[\s,.;]*\b(and|also|then|so|okay|ok)[\s,.;]*$', '', c.strip(' ,.;:)-–—'), flags=re.I).strip(' ,.;:)-–—')
pat = re.compile(r'\b(?:on |in )?slides? (\d+(?:\.\d+)?[a-z]?)\b|\bat (\d{1,2})[:.](\d\d)\b|\x00(general) ', re.I)
rows, cur, last = [], 'General', 0
for m in pat.finditer(text):
    chunk = clean(text[last:m.start()])
    if chunk:
        rows.append((cur, chunk))
    if m.group(4):
        cur = 'General'
    else:
        cur = m.group(1) or at(m.group(2), m.group(3)) or f'at {m.group(2)}:{m.group(3)}'
    last = m.end()
tail = clean(text[last:])
if tail:
    rows.append((cur, tail))

out = d / 'review-comments.md'
new = not out.exists()
have = '' if new else out.read_text()
added = 0
with out.open('a') as f:
    if new:
        f.write(f'# {deck["title"]} — review comments\n\n| Slide | Comment | Handling |\n|---|---|---|\n')
    for n, c in rows:
        base = re.match(r'[\d.]+', n)
        label = f'{n} {titles[base.group(0)]}' if base and base.group(0) in titles else n
        row = f'| {label} | {c.replace("|", "/")} |'
        if row in have:           # the same notes read a second time: their rows are there already
            continue
        f.write(row + ' |\n')
        added += 1
skipped = len(rows) - added
print(f'{added} rows → {out}' + (f' ({skipped} already there, left as they were)' if skipped else ''))
