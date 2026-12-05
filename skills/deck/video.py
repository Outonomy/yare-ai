#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["playwright", "numpy", "kokoro-onnx", "soundfile"]
# ///
"""Render a deck's storyboard (story.json, written by its story.py) into a narrated video: pictures that move and
zoom, a yellow box on what is being spoken about, Before sliding aside for After, captions only where they help.

  video.py <deck dir> --check                 check everything the render needs; render nothing
  video.py <deck dir> [options]               check, then render

The check lists every problem at once: missing or unreadable pictures, zoom and mark texts the text finder can't
find (with the closest text it did read), boxes outside their picture, pictures changed since their pixel boxes
were written, missing tools. A render runs the same check first and starts only when it passes.

Writes, in the deck folder: review.mp4 (a chapter per slide), review.jpg (its first shot, which the page shows
before the video plays), timing.json (where each slide starts, for notes.py) and chapters.md. In the work folder:
stills/, each beat's last frame, its spoken line (stills.md) and sheets of four stills (sheet-<k>.jpg), for
checking the framing without watching; and the caches (narration by text, text-finder results by picture).

Options:
  --work DIR          scratch folder (default <deck>/video-work); keep it between renders: only changed lines are
                      spoken again
  --out FILE          the video (default <deck>/review.mp4)
  --copy-to PATH      also copy the video there: a folder (named from the story's title) or a file name
  --voice, --speed    Kokoro voice and speed (default: story.json's, else af_heart at 1.2)
  --lang              Kokoro language code (default en-us)
  --kokoro-dir DIR    holds kokoro-v1.0.onnx and voices-v1.0.bin (default $KOKORO_DIR, else
                      ${XDG_DATA_HOME:-~/.local/share}/kokoro)
  --speech-python PY  a Python that has kokoro-onnx and soundfile, when they live in another environment
                      (default: this Python)
  --accept-pictures   record the current pictures as the ones the story's pixel boxes were checked against, then
                      check as --check does; nothing is rendered

macOS only: the text finder is Apple's Vision framework (ocr.swift, compiled with swiftc on first use). Needs
ffmpeg and ffprobe on PATH; Python 3.10-3.13 with playwright, numpy, kokoro-onnx and soundfile; a Chromium
browser (DECK_CHROME, Google Chrome, or `uvx playwright install chromium`); the Kokoro model files. The simplest way
to get the Python packages is `uv run video.py ...`, which reads the list above. scripts.md has the setup.
"""
import argparse
import difflib
import hashlib
import json
import os
import pathlib
import re
import shutil
import statistics
import subprocess
import sys
import unicodedata
import wave

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import (Missing, PICTURE_TYPES, cache_dir, data_dir, ensure_ignored, find_chrome, image_size,  # noqa: E402
                    is_mac, need)
from storygen import boxed_pictures, fingerprint  # noqa: E402

PAUSE = 2.0                                  # seconds of stillness between slides: room to stop and comment
W, H, FPS, TRANS = 1920, 1080, 30, 0.7       # frame, frame rate, seconds a move between beats takes
LEAD, TAIL = 0.55, 0.6                       # silence before and after each spoken line
AREA = (80, 120, W - 160, H - 180)           # x, y, w, h for the pictures
GAP = 50                                     # between two pictures side by side
BADGE = (48, 36, 46)                         # the slide badge's left, top and height, as stage.html draws it
LABEL_UP = 52                                # a picture's label sits this far above it
MARK_PAD = 15                                # a mark is drawn this far outside its box (padding and border)
MIN_TEXT = 16                                # median text height on screen below which it is hard to read, px at 1080p
SAY_WORDS = 45                               # a beat is one or two sentences
BROWSER_ARGS = ['--allow-file-access-from-files']

SPEAK = '''
import json, sys, soundfile as sf
from kokoro_onnx import Kokoro
model, voices, jobs = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
k = Kokoro(model, voices)
for n, j in enumerate(jobs, 1):
    s, r = k.create(j["text"], voice=j["voice"], speed=j["speed"], lang=j["lang"])
    sf.write(j["out"], s, r, subtype="PCM_16")
    print(f"  spoken {n}/{len(jobs)}", flush=True)
'''


# ---------------------------------------------------------------- problems, collected rather than raised one by one

class Problems:
    def __init__(self):
        self.errors, self.notes = [], []

    def error(self, msg):
        if msg not in self.errors:
            self.errors.append(msg)

    def note(self, msg):
        if msg not in self.notes:
            self.notes.append(msg)


class NotFound(Exception):
    pass


def where(b):
    return f"beat {b['_n']} (slide {b['slide']})"


# ---------------------------------------------------------------- the text finder

# The text finder reads some characters as look-alikes: Cyrillic or Greek letters for Latin ("Раid" for "Paid"),
# a hyphen for a dash, a bullet for a middle dot, 0 for O, l for I. Both sides of a match are folded the same way.
FOLD = str.maketrans({
    **dict(zip('АВЕКМНОРСТХаеорсухіјѕԁ', 'ABEKMHOPCTXaeopcyxijsd')),
    **dict(zip('ΑΒΕΖΗΙΚΜΝΟΡΤΥΧοαιν', 'ABEZHIKMNOPTYXoaiv')),
    **{c: '-' for c in '‐‑‒–—―−⁃'}, **{c: '·' for c in '•∙‧⋅●◦・'},
    **{c: "'" for c in '‘’‚‛′`´'}, **{c: '"' for c in '“”„‟″«»'},
    '×': 'x', '|': 'l', '​': None, '‌': None, '‍': None, '﻿': None,
})


def norm(s):
    s = unicodedata.normalize('NFKC', s).translate(FOLD).replace('…', '...').lower()
    return ''.join(s.split()).replace('0', 'o').replace('i', 'l')


def ocr_binary():
    """The compiled text finder, built from ocr.swift into the user's cache on first use (and when it changes)."""
    src = HERE / 'ocr.swift'
    out = cache_dir('deck-video') / f"ocr-{hashlib.sha1(src.read_bytes()).hexdigest()[:10]}"
    if not out.exists():
        swiftc = need('swiftc')
        out.parent.mkdir(parents=True, exist_ok=True)
        print('building the text finder (once)', flush=True)
        subprocess.run([swiftc, '-O', str(src), '-o', str(out)], check=True, capture_output=True)
    return out


class Finder:
    """Finds texts in pictures and turns zoom and mark targets into boxes, in picture pixels."""

    def __init__(self, work):
        self.dir = work / 'ocr'
        self.dir.mkdir(parents=True, exist_ok=True)
        self.cache, self.panels, self.bin = {}, {}, None

    def lines(self, pic):
        """The picture's text lines, cached by the picture's content, so a retaken picture is read again."""
        if pic not in self.cache:
            out = self.dir / (fingerprint(pic)[:16] + '.json')
            if not out.exists():
                self.bin = self.bin or ocr_binary()
                r = subprocess.run([str(self.bin), str(pic)], capture_output=True, text=True, timeout=120)
                if r.returncode:
                    raise NotFound(f'the text finder could not read {pic.name}: {r.stderr.strip()}')
                out.write_text(r.stdout)
            self.cache[pic] = json.loads(out.read_text())['lines']
        return self.cache[pic]

    def matches(self, pic, want):
        """Lines holding the text, best first: the exact line, then one starting with it, then any holding it."""
        w = norm(want)
        rank = lambda l: (norm(l['text']) != w, not norm(l['text']).startswith(w))
        return [(rank(l), l) for l in sorted((l for l in self.lines(pic) if w in norm(l['text'])), key=rank)]

    def ties(self, pic, want):
        """How many lines match the text equally well; above 1, the first in reading order is the one used."""
        m = self.matches(pic, want)
        return sum(1 for r, _ in m if r == m[0][0]) if m else 0

    def line(self, pic, want):
        w, lines = norm(want), self.lines(pic)
        hit = self.matches(pic, want)
        if hit:
            return hit[0][1]
        if not lines:
            raise NotFound(f'{want!r} not found in {pic.name}: the text finder read no text in it at all')
        close = difflib.get_close_matches(w, [norm(l['text']) for l in lines], n=1, cutoff=0.4)
        said = next((l['text'] for l in lines if close and norm(l['text']) == close[0]), None)
        hint = f'; the closest it read is {said!r}' if said else ''
        if len(w) <= 4:
            hint += '; a short word is easily misread, so aim at a longer text beside it'
        raise NotFound(f'{want!r} not found in {pic.name}{hint}')

    def text(self, pic, want):
        l = self.line(pic, want)
        return [l[k] for k in 'xywh']

    def row(self, pic, b):
        """Grow a line's box over the lines beside it on the same row, so a zoom on a label keeps its values."""
        iw = image_size(pic)[0]
        x0, y0, x1, y1 = b[0], b[1], b[0] + b[2], b[1] + b[3]
        grew = True
        while grew:
            grew = False
            for l in self.lines(pic):
                lx0, ly0, lx1, ly1 = l['x'], l['y'], l['x'] + l['w'], l['y'] + l['h']
                if lx0 >= x0 and lx1 <= x1 or min(y1, ly1) - max(y0, ly0) < .5 * min(b[3], l['h']):
                    continue
                if max(lx0 - x1, x0 - lx1) > .2 * iw:
                    continue
                x0, y0, x1, y1 = min(x0, lx0), min(y0, ly0), max(x1, lx1), max(y1, ly1)
                grew = True
        return [x0, y0, x1 - x0, y1 - y0]

    def one(self, pic, want, row=False):
        if isinstance(want, str):
            t = self.text(pic, want)
            return self.row(pic, t) if row else t
        if 'box' in want:
            return list(want['box'])
        t = self.text(pic, want['panel'])
        key = (pic, tuple(t))
        if key not in self.panels:
            from panel import panel
            self.panels[key] = panel(pic, t)
        return self.panels[key]

    def box(self, pic, spec, row=False):
        boxes = [self.one(pic, w, row) for w in (spec if isinstance(spec, list) else [spec])]
        x0 = min(b[0] for b in boxes); y0 = min(b[1] for b in boxes)
        x1 = max(b[0] + b[2] for b in boxes); y1 = max(b[1] + b[3] for b in boxes)
        return [x0, y0, x1 - x0, y1 - y0]


# ---------------------------------------------------------------- layout

def fit(iw, ih, box):
    x, y, w, h = box
    s = min(w / iw, h / ih)
    return [x + (w - iw * s) / 2, y + (h - ih * s) / 2, iw * s, ih * s]


def region(b, iw, ih, aspect, margin):
    """Grow box b by margin, to at least 45% of the picture's width, and to the given aspect (w/h); kept inside."""
    x, y, w, h = b[0] - margin, b[1] - margin, b[2] + 2 * margin, b[3] + 2 * margin
    if w < .45 * iw:
        x -= (.45 * iw - w) / 2; w = .45 * iw
    if w / h < aspect:                # widen toward the aspect, but show little beyond the subject
        nw = min(h * aspect, w * 1.3); x -= (nw - w) / 2; w = nw
    else:
        nh = min(w / aspect, h * 1.3); y -= (nh - h) / 2; h = nh
    if w > iw:
        x, w = 0, iw
    if h > ih:
        y, h = 0, ih
    x = min(max(0, x), iw - w); y = min(max(0, y), ih - h)
    return [x, y, w, h]


def targets(spec):
    """The forms inside a zoom or mark spec, one by one."""
    return spec if isinstance(spec, list) else [spec]


def validate(b, base, find, P):
    """Every problem this beat would hit in the render. True when it can be laid out."""
    at, ok = where(b), True
    if not isinstance(b.get('say', ''), str):
        P.error(f'{at}: say must be text'); ok = False
    elif len(b.get('say', '').split()) > SAY_WORDS:
        P.note(f"{at}: {len(b['say'].split())} words spoken over one shot; split it so the picture changes with the words")
    if 'list' in b:
        items = b['list'].get('items') if isinstance(b['list'], dict) else None
        if not items or not all(isinstance(i, (list, tuple)) and len(i) == 2 for i in items):
            P.error(f"{at}: list needs {{'items': [[key, text], ...]}}"); return False
        if sum(item_height(k, t) for k, t in items) > H - 60:
            P.note(f'{at}: the list is taller than the frame; shorten it or split it over two beats')
        return ok
    if 'title' in b:
        return ok
    show = b.get('show') or []
    if not show:
        P.error(f'{at}: shows nothing: give it show, list or title'); return False
    if len(show) > 2:
        P.error(f'{at}: show one picture or two, not {len(show)}'); return False
    sizes = []
    for rel in show:
        p = base / rel
        if not p.exists():
            P.error(f'{at}: picture not found: {rel}'); ok = False; continue
        if p.suffix.lower() not in PICTURE_TYPES:
            P.error(f'{at}: {rel} is not PNG, JPEG, GIF or WebP'); ok = False; continue
        try:
            sizes.append(image_size(p))
        except (ValueError, OSError) as x:
            P.error(f'{at}: cannot read {rel}: {x}'); ok = False
    if not ok:
        return False
    if len(show) == 2 and show[0] == show[1] and not b.get('labels'):
        P.note(f'{at}: the same picture twice; give labels=[...] so the two can be told apart')
    if 'zoom' in b and 'zooms' in b:
        P.error(f'{at}: give zoom or zooms, not both'); ok = False
    if 'zooms' in b and len(b['zooms']) != len(show):
        P.error(f"{at}: zooms has {len(b['zooms'])} entries for {len(show)} pictures"); ok = False
    checks = []                       # (picture index, spec, required)
    if b.get('zoom'):
        checks += [(0, b['zoom'], True)] + [(k, b['zoom'], False) for k in range(1, len(show))]
    for k, z in enumerate(b.get('zooms') or []):
        if z and k < len(show):
            checks.append((k, z, True))
    for j, m in enumerate(b.get('marks') or []):
        if not isinstance(m, dict) or 'find' not in m:
            P.error(f"{at}: mark {j + 1} needs {{'find': ...}}"); ok = False; continue
        on = m.get('on', 0)
        if on not in range(len(show)):
            P.error(f'{at}: mark {j + 1} is on picture {on}, but the beat shows {len(show)}'); ok = False; continue
        checks.append((on, m['find'], True))
    for k, spec, required in checks:
        rel, (iw, ih) = show[k], sizes[k]
        for t in targets(spec):
            if isinstance(t, dict) and 'box' in t:
                bx = t['box']
                if not (isinstance(bx, (list, tuple)) and len(bx) == 4 and all(isinstance(v, (int, float)) for v in bx)):
                    P.error(f'{at}: a box is [x, y, w, h] in picture pixels, not {bx!r}'); ok = False
                elif bx[2] <= 0 or bx[3] <= 0 or bx[0] < 0 or bx[1] < 0 or bx[0] + bx[2] > iw + 2 or bx[1] + bx[3] > ih + 2:
                    P.error(f'{at}: box {list(bx)} is outside {rel} ({iw}x{ih})'); ok = False
                continue
            text = t if isinstance(t, str) else t.get('panel') if isinstance(t, dict) else None
            if not isinstance(text, str) or not text.strip():
                P.error(f"{at}: a target is a text, a list of texts, {{'panel': text}} or {{'box': [x, y, w, h]}}, not {t!r}")
                ok = False; continue
            if find is None or not required:
                continue
            try:
                tb = find.text(base / rel, text)
            except NotFound as x:
                P.error(f'{at}: {x}'); ok = False; continue
            n = find.ties(base / rel, text)
            if n > 1:
                P.note(f'{at}: {text!r} is on {n} lines of {rel}, equally well; the first, top-left, is used. '
                       'Aim at a longer or unique text if that is not the one')
            if isinstance(t, dict):
                try:
                    pb = find.one(base / rel, t)
                except ImportError:
                    continue      # numpy missing: reported with the tools
                if pb[3] < 4 * tb[3]:
                    P.note(f"{at}: the panel around {text!r} is little more than that line itself (a divider line or "
                           f"a colour change cuts it off); use a list from {text!r} to the last line, or a box")
    return ok


def state(b, base, find, P):
    """What the stage shows at the end of this beat: layers (pictures), marks, list items, caption."""
    st = {'badge': str(b['slide']), 'layers': {}, 'marks': {}, 'items': {}, 'caption': b.get('caption', '')}
    if 'title' in b:
        st['badge'] = ''
        st['items']['title'] = {'text': b['title'], 'cls': 'title', 'y': 300, 'alpha': 1}
        if b.get('sub'):
            st['items']['sub'] = {'text': b['sub'], 'cls': 'sub', 'y': 640, 'alpha': 1}
        return st
    if 'list' in b:
        items, hi = b['list']['items'], b['list'].get('hi', -1)
        heights = [item_height(k, t) for k, t in items]
        y = (H - sum(heights)) / 2
        for i, ((k, t), h) in enumerate(zip(items, heights)):
            st['items'][f'i{i}'] = {'key': k, 'text': t, 'y': y, 'alpha': 1 if hi in (-1, i) else .32}
            y += h
        return st
    at = where(b)
    pics = [base / p for p in b['show']]
    auto = lambda p: 'Before' if 'before' in p.name.lower() else 'After' if 'after' in p.name.lower() else None
    labels = b.get('labels') or [auto(p) for p in pics]
    iw0, ih0 = image_size(pics[0])
    area = (AREA[0], AREA[1], AREA[2], AREA[3] - (60 if b.get('caption') else 0))   # room for the caption
    hh, hw = (area[3] - 100) / 2, (area[2] - GAP) / 2

    def layout(z):
        sw, sh = (z[2] + 100, z[3] + 100) if z else (iw0, ih0)
        if len(pics) == 1:
            return False, [area]
        if min(area[2] / sw, hh / sh) > min(hw / sw, (area[3] - 40) / sh):   # whichever shows the subject larger
            return True, [(area[0], area[1] + 40, area[2], hh), (area[0], area[1] + 40 + hh + 60, area[2], hh)]
        return False, [(area[0], area[1] + 40, hw, area[3] - 40), (area[0] + hw + GAP, area[1] + 40, hw, area[3] - 40)]

    def regions(row):                 # each picture's own region where the target is in it, all made one size
        zs = []
        for k, p in enumerate(pics):
            try:
                zs.append(find.box(p, b['zooms'][k] if 'zooms' in b else b['zoom'], row=row))
            except NotFound:
                zs.append(None)
        zs = [q or zs[0] for q in zs]
        zw, zh = max(q[2] for q in zs), max(q[3] for q in zs)
        return [[q[0] + q[2] / 2 - zw / 2, q[1] + q[3] / 2 - zh / 2, zw, zh] for q in zs]

    def gain(zs):                     # how much larger the zoom shows its subject than the full picture does
        box = layout(zs[0])[1][0]
        view = region(zs[0], iw0, ih0, box[2] / box[3], b.get('margin', 50))
        return fit(view[2], view[3], box)[2] / view[2] / (fit(iw0, ih0, layout(None)[1][0])[2] / iw0)

    zs = []
    spec = b.get('zooms', [None])[0] if 'zooms' in b else b.get('zoom')
    if spec:
        tight = regions(False)
        zs = regions(b.get('row', True))   # a label with its values beside it, unless that makes the zoom weak
        if gain(zs) < 1.5:
            zs = max(zs, tight, key=gain)
        if isinstance(spec, str) and zs is not tight:
            line = find.line(pics[0], spec)
            heights = [l['h'] for l in find.lines(pics[0])]
            if zs[0][2] > 3 * line['w'] and zs[0][2] > .4 * iw0:
                P.note(f'{at}: the zoom on {spec!r} grew over its whole row ({zs[0][2]:.0f} px wide); if that pulls in '
                       f"other columns, add row=False or use a box")
            elif line['h'] >= 1.3 * statistics.median(heights) and zs[0][3] <= 1.2 * line['h'] + 2:
                P.note(f"{at}: {spec!r} looks like a heading, and a text zoom frames only its own line. For what is "
                       f"under it, use {{'panel': {spec!r}}}, a list from it to the last line, or a box")
        if gain(zs) < 1.25:           # a zoom that shows its subject no larger than the full picture does: mark it
            P.note(f'{at}: the zoom adds nothing at this size, so it is shown as a mark instead')
            b['marks'] = b.get('marks', []) + [{'find': {'box': q}, 'on': i} for i, q in enumerate(zs)]
            zs = []
    z = zs[0] if zs else None
    stacked, boxes = layout(z)
    seen = {}
    for i, (pic, box) in enumerate(zip(pics, boxes)):
        iw, ih = image_size(pic)
        view = region(zs[i], iw, ih, box[2] / box[3], b.get('margin', 50)) if z else [0, 0, iw, ih]
        if z:
            lines = find.lines(pic)
            pspec = (b['zooms'][i] if i < len(b['zooms']) else b['zooms'][0]) if 'zooms' in b else b['zoom']
            for t in targets(pspec):   # a panel zoom: what lies outside the panel (a dimmed backdrop) is not read
                if isinstance(t, dict) and 'panel' in t:
                    try:
                        q = find.box(pic, t)
                    except NotFound:
                        continue
                    lines = [l for l in lines if q[0] <= l['x'] + l['w'] / 2 <= q[0] + q[2]
                             and q[1] <= l['y'] + l['h'] / 2 <= q[1] + q[3]]
            view = uncut(view, zs[i], lines, ih)
            subject, other = [], []
            for l in cut_lines(view, lines):   # a cut line in the rows the zoom is about reads wrong on screen
                inrows = zs[i][1] - 2 <= l['y'] + l['h'] / 2 <= zs[i][1] + zs[i][3] + 2
                (subject if inrows else other).append(l)
            for l in subject:
                edge = 'left' if l['x'] < view[0] else 'right' if l['x'] + l['w'] > view[0] + view[2] else 'edge'
                P.error(f"{at}: the zoom shows {l['text']!r}, a line it is about, cut at the {edge} of the frame "
                        f'({pic.name}); zoom on a box that holds the whole line, or mark it instead')
            if other:
                names = ', '.join(repr(l['text']) for l in other[:3]) + (f' and {len(other) - 3} more' if len(other) > 3 else '')
                P.note(f'{at}: the zoom cuts {len(other)} line(s) of {pic.name} at its edge: {names}; '
                       'change the margin, or zoom on a box that holds them or leaves them out')
        key = str(pic) if str(pic) not in seen else f'{pic}#{i}'    # one picture twice in a pair is two layers
        seen[str(pic)] = True
        st['layers'][key] = {'src': pic.as_uri(), 'path': str(pic), 'iw': iw, 'ih': ih, 'rect': fit(view[2], view[3], box),
                             'view': view, 'label': labels[i] if i < len(labels) else None}
    for L in st['layers'].values():   # legibility: the median text height as it will be on screen
        hs = sorted(l['h'] for l in find.lines(pathlib.Path(L['path'])))
        if hs:
            px = hs[len(hs) // 2] * L['rect'][2] / L['view'][2]
            if px < MIN_TEXT:
                P.note(f'{at}: text on screen is about {px:.0f} px high in {pathlib.Path(L["path"]).name}; zoom in further')
    if len(pics) == 2 and not stacked:   # side by side: one top edge
        top = min(L['rect'][1] for L in st['layers'].values())
        for L in st['layers'].values():
            L['rect'][1] = top
    for L in st['layers'].values():   # a label sits above its picture's corner, moved right if the badge is there
        if L['label']:
            lx, ly = L['rect'][0], L['rect'][1] - LABEL_UP
            right = BADGE[0] + 32 + 17 * len(st['badge']) if st['badge'] else 0
            if st['badge'] and lx < right + 12 and ly < BADGE[1] + BADGE[2] + 8:
                L['ldx'] = right + 16 - lx
    layers = list(st['layers'].values())
    for j, m in enumerate(b.get('marks', [])):
        L = layers[m.get('on', 0)]
        mb = find.box(pathlib.Path(L['path']), m['find'])
        s = L['rect'][2] / L['view'][2]
        box = [L['rect'][0] + (mb[0] - L['view'][0]) * s, L['rect'][1] + (mb[1] - L['view'][1]) * s, mb[2] * s, mb[3] * s]
        r, pad = L['rect'], MARK_PAD           # the mark is drawn MARK_PAD outside its box: keep that inside the picture
        x0, y0 = max(box[0], r[0] + pad), max(box[1], r[1] + pad)
        x1, y1 = min(box[0] + box[2], r[0] + r[2] - pad), min(box[1] + box[3], r[1] + r[3] - pad)
        what = m['find'] if isinstance(m['find'], str) else 'its target'
        kept = max(0, x1 - x0) * max(0, y1 - y0) / max(1, box[2] * box[3])
        if kept < .5:
            P.error(f'{at}: mark {j + 1} on {what!r} is mostly outside what this shot shows of '
                    f"{pathlib.Path(L['path']).name}; zoom so it is in view, or mark something that is")
            continue
        if kept < .95:
            P.note(f'{at}: mark {j + 1} on {what!r} runs past the edge of the picture as shown, and is cut to fit')
        st['marks'][f"{b['_i']}-{j}"] = [x0, y0, x1 - x0, y1 - y0]
    return st


def item_height(key, text):
    """The height a list item takes on the stage (stage.html's .item: 44 px type, line height 1.3, 1600 px wide),
    with the space under it. The width a line holds is estimated on the safe side: at about 62 characters a line
    with the key in front, a long item wraps sooner than this counts rather than later, so items never overlap."""
    lines = max(1, -(-(len(str(key)) + 2 + len(str(text))) // 62))
    return 58 * lines + 34

def cut_lines(view, lines):
    """Text lines a view's edge cuts through: its top or bottom leaving 15-85% of a line's height in view, or its left
    or right edge cutting a line it otherwise holds whole (the words read cut, like "$24.0")."""
    vx0, vy0, vx1, vy1 = view[0], view[1], view[0] + view[2], view[1] + view[3]
    out = []
    for l in lines:
        if l['x'] + l['w'] <= vx0 or l['x'] >= vx1 or l['h'] <= 0 or l['w'] <= 0:
            continue
        tall = (min(vy1, l['y'] + l['h']) - max(vy0, l['y'])) / l['h']
        wide = (min(vx1, l['x'] + l['w']) - max(vx0, l['x'])) / l['w']
        if .15 < tall < .85 or (tall >= .85 and wide < .97):
            out.append(l)
    return out


def uncut(view, target, lines, ih):
    """Move a zoom up or down, never resizing it, so no text line is cut in half at its top or bottom edge: first
    taking the cut line in whole, else leaving it out, as long as the zoom's target stays in view."""
    for _ in range(3):
        cuts = [l for l in cut_lines(view, lines) if not (view[1] <= l['y'] and l['y'] + l['h'] <= view[1] + view[3])]
        if not cuts:
            break
        l, vy, vh = cuts[0], view[1], view[3]
        if l['y'] < vy:
            moves = [l['y'] - 6 - vy, l['y'] + l['h'] + 4 - vy]
        else:
            moves = [l['y'] + l['h'] + 6 - (vy + vh), l['y'] - 4 - (vy + vh)]
        for d in moves:
            ny = vy + d
            if 0 <= ny and ny + vh <= ih and ny <= target[1] and target[1] + target[3] <= ny + vh:
                view = [view[0], ny, view[2], vh]
                break
        else:
            break
    return view


def expand(spec):
    """The story's beats, with a pause after each slide, and what is on screen carried into beats that show nothing."""
    beats = []
    raw = spec.get('beats') or []
    for i, b in enumerate(raw):
        b = dict(b, _n=i + 1)
        beats.append(b)
        nxt = raw[i + 1] if i + 1 < len(raw) else None
        if nxt and nxt.get('slide') != b.get('slide') and 'title' not in b and not b.get('nopause'):
            beats.append({**b, 'say': '', 'marks': [], 'hold': PAUSE - TRANS - 1.2, '_pause': True,
                          'caption': f"Slide {b.get('slide')} · pause here to comment"})
    shown, out = None, []
    for b in beats:
        if 'slide' not in b:
            b['slide'] = '?'
        if any(k in b for k in ('show', 'list', 'title')):
            if isinstance(b.get('show'), str):
                b['show'] = [b['show']]
            shown = {k: b[k] for k in ('show', 'list', 'title', 'sub', 'zoom', 'zooms', 'labels', 'margin', 'row') if k in b}
        elif shown:
            b.update({k: v for k, v in shown.items() if k not in b})
        b['_i'] = len(out)
        out.append(b)
    return out


# ---------------------------------------------------------------- tools

def kokoro_files(folder):
    """(model, voices) inside the folder, or Missing naming what to download."""
    d = pathlib.Path(folder)
    model = next((d / n for n in ('kokoro-v1.0.onnx', 'kokoro-v1.0.fp16.onnx', 'kokoro-v1.0.int8.onnx') if (d / n).exists()),
                 next(iter(sorted(d.glob('kokoro*.onnx'))), None) if d.is_dir() else None)
    voices = (d / 'voices-v1.0.bin') if (d / 'voices-v1.0.bin').exists() else (
        next(iter(sorted(d.glob('voices*.bin'))), None) if d.is_dir() else None)
    if not model or not voices:
        raise Missing(f'Kokoro model files not found in {d}: download kokoro-v1.0.onnx and voices-v1.0.bin from the '
                      'kokoro-onnx project\'s releases into it, or pass --kokoro-dir')
    return model, voices


def launch(p):
    """A headless Chromium: DECK_CHROME, else Playwright's own, else an installed Chrome, Chromium or Edge."""
    if not os.environ.get('DECK_CHROME'):
        try:
            return p.chromium.launch(args=BROWSER_ARGS)
        except Exception:
            pass
    exe = find_chrome()
    if not exe:
        raise Missing('No browser for the render. Install Google Chrome, or Playwright\'s Chromium '
                      '(`uvx playwright install chromium`), or set DECK_CHROME')
    return p.chromium.launch(executable_path=exe, args=BROWSER_ARGS)


def tools(a, P):
    """Every missing tool, each with what to install. True when the text finder can run."""
    if not is_mac():
        P.error("the video needs macOS: its text finder is Apple's Vision framework. The page (build.py) works anywhere.")
        return False
    finder = False
    for cmd in ('ffmpeg', 'ffprobe'):
        try:
            need(cmd)
        except Missing as x:
            P.error(str(x))
    try:
        ocr_binary()
        finder = True
    except Missing as x:
        P.error(str(x))
    except subprocess.CalledProcessError as x:
        P.error(f'the text finder (ocr.swift) did not compile: {x.stderr.decode(errors="replace").strip()[:400]}')
    for mod, why in (('numpy', 'panel zooms'), ('playwright', 'drawing the frames')):
        try:
            __import__(mod)
        except ImportError:
            P.error(f'the Python package {mod} is missing ({why}): run with `uv run video.py`, or '
                    f'`pip install {mod}` in this environment' + ('; then `uvx playwright install chromium` unless '
                                                                  'Google Chrome is installed' if mod == 'playwright' else ''))
    try:
        kokoro_files(a.kokoro_dir)
    except Missing as x:
        P.error(str(x))
    r = subprocess.run([a.speech_python, '-c', 'import kokoro_onnx, soundfile'], capture_output=True, text=True)
    if r.returncode:
        P.error(f'{a.speech_python} cannot import kokoro_onnx and soundfile: run with `uv run video.py`, install them '
                '(`pip install kokoro-onnx soundfile`), or pass --speech-python for an environment that has them')
    if not find_chrome():
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                if not pathlib.Path(p.chromium.executable_path).exists():
                    raise FileNotFoundError
        except Exception:
            P.error('No browser for the render. Install Google Chrome, or Playwright\'s Chromium '
                    '(`uvx playwright install chromium`), or set DECK_CHROME')
    return finder


def pinned(spec, base, beats, P, accept):
    """Pictures changed since the story's pixel boxes were written into them."""
    rec = spec.get('pinned') or {}
    changed = []
    for rel, r in rec.items():
        f = base / rel
        if f.exists() and fingerprint(f) != r.get('sha1'):
            changed.append(rel)
    if accept:
        for rel in changed:
            rec[rel]['sha1'] = fingerprint(base / rel)
        return changed
    for rel in changed:
        used = sorted({b['_n'] for b in beats if not b.get('_pause') and rel in boxed_pictures([b])})
        P.error(f'{rel} has changed since the story was written, and pixel boxes point into it (beats '
                f'{", ".join(map(str, used))}): check each box against the new picture, then run with --accept-pictures')
    return []


# ---------------------------------------------------------------- render

def wav_seconds(f):
    with wave.open(str(f)) as w:
        return w.getnframes() / w.getframerate()


def mix(clips, total, out):
    """One mono track: each clip (16-bit WAV) placed at its time."""
    import numpy as np
    rate, track = None, None
    for c in clips:
        with wave.open(c['file']) as w:
            r, a = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float32)
        if track is None:
            rate = r; track = np.zeros(int(total * rate) + rate, dtype=np.float32)
        elif r != rate:
            raise SystemExit(f'error: narration clips have different sample rates ({r}, {rate})')
        i = int(c['at'] * rate); track[i:i + len(a)] += a[:len(track) - i]
    if track is None:
        rate = 24000; track = np.zeros(int(total * rate) + rate, dtype=np.float32)
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(np.clip(track, -32768, 32767).astype('<i2').tobytes())


def render(a, spec, deck, beats, states, work):
    from playwright.sync_api import sync_playwright
    voice = a.voice or spec.get('voice') or 'af_heart'
    speed = a.speed or spec.get('speed') or 1.2
    model, voices = kokoro_files(a.kokoro_dir)

    # narration, cached by its text and voice
    (work / 'audio').mkdir(parents=True, exist_ok=True)
    jobs, files = [], []
    for b in beats:
        if not b.get('say'):
            files.append(None); continue
        f = work / 'audio' / (hashlib.sha1(f"{b['say']}|{voice}|{speed}|{a.lang}".encode()).hexdigest()[:16] + '.wav')
        files.append(f)
        if not f.exists() and not any(j['out'] == str(f) for j in jobs):
            jobs.append({'text': b['say'], 'voice': voice, 'speed': speed, 'lang': a.lang, 'out': str(f)})
    if jobs:
        (work / 'jobs.json').write_text(json.dumps(jobs))
        print(f'speaking {len(jobs)} lines', flush=True)
        subprocess.run([a.speech_python, '-c', SPEAK, str(model), str(voices), str(work / 'jobs.json')], check=True)
    durs = {str(f): wav_seconds(f) for f in files if f}

    # frames: each move between beats drawn frame by frame, then the beat held as one frame
    frames = work / 'frames'
    shutil.rmtree(frames, ignore_errors=True); frames.mkdir(parents=True)
    concat, clips, t, chapters, holds = [], [], 0.0, [], []
    n = int(TRANS * FPS)
    with sync_playwright() as p:
        br = launch(p)
        try:
            pg = br.new_page(viewport={'width': W, 'height': H})
            pg.goto((HERE / 'stage.html').as_uri())
            prev, k = {'badge': '', 'layers': {}, 'marks': {}, 'items': {}}, 0
            for i, (b, st) in enumerate(zip(beats, states)):
                if not chapters or chapters[-1][1] != str(b['slide']):
                    chapters.append((t, str(b['slide'])))
                speech = durs.get(str(files[i]), 0) if files[i] else 0
                dur = max(LEAD + speech + TAIL, TRANS + 1.2) + b.get('hold', 0)
                if files[i]:
                    clips.append({'file': str(files[i]), 'at': t + LEAD})
                for j in range(1, n + 1):
                    pg.evaluate('([a, b, p]) => draw(a, b, p)', [prev if i else st, st, j / n])
                    f = frames / f'{k:05d}.jpg'; k += 1
                    pg.screenshot(path=str(f), type='jpeg', quality=90)
                    concat.append((f, (1 / FPS) if j < n else dur - TRANS + 1 / FPS))
                holds.append((f, b, t))
                t += dur
                prev = st
                print(f'beat {i + 1}/{len(beats)}', flush=True)
        finally:
            br.close()

    stills = work / 'stills'
    shutil.rmtree(stills, ignore_errors=True); stills.mkdir()
    md = ['| Beat | Slide | At | Still | Spoken |', '|---|---|---|---|---|']
    for i, (f, b, s) in enumerate(holds, 1):
        shutil.copy2(f, stills / f'beat-{i:02d}.jpg')
        md.append(f"| {i} | {b['slide']} | {int(s // 60)}:{int(s % 60):02d} | beat-{i:02d}.jpg | {b.get('say', '')} |")
    (stills / 'stills.md').write_text('\n'.join(md) + '\n')
    shots = sorted(stills.glob('beat-*.jpg'))   # four stills a sheet at 960 px each: large enough to see a cut line
    for k in range(0, len(shots), 4):
        lst4 = stills / 'sheet.txt'
        lst4.write_text(''.join(f"file '{f}'\n" for f in shots[k:k + 4]))
        subprocess.run([need('ffmpeg'), '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst4),
                        '-vf', 'scale=960:-1,tile=2x2', '-frames:v', '1', '-q:v', '3', str(stills / f'sheet-{k // 4 + 1}.jpg')],
                       check=True)
        lst4.unlink()
    lst = work / 'frames.txt'
    lst.write_text(''.join(f"file '{f}'\nduration {d:.4f}\n" for f, d in concat) + f"file '{concat[-1][0]}'\n")
    mix(clips, t, work / 'track.wav')
    meta = work / 'chapters.txt'
    meta.write_text(';FFMETADATA1\n' + ''.join(
        f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(s * 1000)}\nEND={int((chapters[i + 1][0] if i + 1 < len(chapters) else t) * 1000)}\ntitle=Slide {n_}\n'
        for i, (s, n_) in enumerate(chapters)))
    out = pathlib.Path(a.out).resolve() if a.out else deck / 'review.mp4'
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([need('ffmpeg'), '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-i', str(work / 'track.wav'),
                    '-i', str(meta), '-map_metadata', '2', '-map_chapters', '2', '-map', '0:v', '-map', '1:a',
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-crf', '20', '-preset', 'medium',
                    '-c:a', 'aac', '-b:a', '128k', '-t', f'{t:.2f}', '-movflags', '+faststart', str(out)], check=True)
    first = stills / 'beat-01.jpg'
    if first.exists():   # the page's poster for the video: its first shot, beside it with the same name
        shutil.copy2(first, out.with_suffix('.jpg'))
    timing = {}
    for s_, n_ in chapters:
        timing.setdefault(n_, round(s_, 2))
    (deck / 'timing.json').write_text(json.dumps(timing, indent=1) + '\n')
    (deck / 'chapters.md').write_text(f"# {spec.get('title', deck.name)} — where each slide starts\n\n" +
                                      ''.join(f'- {int(s_ // 60)}:{int(s_ % 60):02d}  slide {n_}\n' for s_, n_ in chapters))
    print(f'{out}  {int(t // 60)}:{int(t % 60):02d}, {len(beats)} beats; stills and lines in {stills}')
    if a.copy_to:
        dest = pathlib.Path(a.copy_to).expanduser()
        if dest.is_dir() or a.copy_to.endswith(('/', os.sep)):
            name = re.sub(r'\s*[\\/:*?"<>|]+\s*', ' - ', spec.get('title') or deck.name).strip(' .-') or 'review'
            dest = dest / f'{name}.mp4'
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(out, dest)
        print(f'copied to {dest}')


def main():
    ap = argparse.ArgumentParser(description='Render a deck\'s story.json into a narrated video (macOS).',
                                 epilog='See the top of this file, or scripts.md, for what it needs.')
    ap.add_argument('deck', help='the deck folder, holding story.json')
    ap.add_argument('--check', action='store_true', help='check everything the render needs, and render nothing')
    ap.add_argument('--work', help='scratch folder (default <deck>/video-work)')
    ap.add_argument('--out', help='the video file (default <deck>/review.mp4)')
    ap.add_argument('--copy-to', help='also copy the video to this folder or file')
    ap.add_argument('--voice'); ap.add_argument('--speed', type=float); ap.add_argument('--lang', default='en-us')
    ap.add_argument('--kokoro-dir', default=os.environ.get('KOKORO_DIR') or str(data_dir('kokoro')))
    ap.add_argument('--speech-python', default=sys.executable)
    ap.add_argument('--accept-pictures', action='store_true',
                    help='record the current pictures as the ones the pixel boxes were checked against, then check; no render')
    a = ap.parse_args()

    deck = pathlib.Path(a.deck).resolve()
    sf = deck / 'story.json'
    if not sf.exists():
        sys.exit(f'error: {sf} not found; run the deck folder\'s story.py first')
    spec = json.loads(sf.read_text())
    work = pathlib.Path(a.work).resolve() if a.work else deck / 'video-work'
    work.mkdir(parents=True, exist_ok=True)
    if not a.work or not a.out:
        ensure_ignored(deck, [x for x, used in (('video-work/', not a.work), ('review.mp4', not a.out)) if used])

    P = Problems()
    can_find = tools(a, P)
    beats = expand(spec)
    if not beats:
        P.error('story.json has no beats')
    dj = deck / 'deck.json'
    if dj.exists():   # the badge and chapters must name slides the page has, or a time in a note maps to no slide
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        from build import number
        d = json.loads(dj.read_text())
        have = [str(s['n']) for s in number(d['slides'], d.get('used', []))]
        for n in sorted({str(b['slide']) for b in beats if b.get('slide') not in (None, '?')} - set(have)):
            P.error(f'the story names slide {n}, which the page does not have (its slides: {", ".join(have)}); '
                    'give each beat the number the page shows')
    if a.accept_pictures:
        changed = pinned(spec, deck, beats, P, accept=True)
        sf.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + '\n')
        print(f'recorded {len(changed)} changed picture(s) as checked' if changed else 'no picture had changed')
    else:
        pinned(spec, deck, beats, P, accept=False)
    find = Finder(work) if can_find else None
    if find is None:
        P.note('zoom and mark texts were not looked for, since the text finder cannot run (see the problems)')
    ok = []
    for b in beats:                  # a pause repeats the beat before it, so it shares that beat's verdict
        ok.append(ok[-1] if b.get('_pause') and ok else validate(b, deck, find, P))
    states = []
    for b, good in zip(beats, ok):   # every beat that can be laid out is, so its notes come with the rest
        if find and good:
            try:
                states.append(state(b, deck, find, P))
            except NotFound as x:
                P.error(f'{where(b)}: {x}')
            except Exception as x:   # an unforeseen layout failure, reported with the rest
                P.error(f'{where(b)}: could not lay out this beat: {type(x).__name__}: {x}')
    for m in P.notes:
        print(f'note: {m}', flush=True)
    for m in P.errors:
        print(f'problem: {m}', flush=True)
    said = sum(1 for b in beats if b.get('say'))
    if P.errors:
        sys.exit(f'{len(P.errors)} problem(s); nothing rendered')
    if a.check or a.accept_pictures:   # accepting pictures records and checks; the render is its own run
        print(f'check passed: {len(spec["beats"])} beats, {said} spoken lines, '
              f'{len({p for b in beats for p in b.get("show") or []})} pictures')
        return
    render(a, spec, deck, beats, states, work)


if __name__ == '__main__':
    main()
