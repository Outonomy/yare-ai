#!/usr/bin/env python3
"""Build a deck's review page from <deck dir>/deck.json.

  build.py <deck dir> [--freeze]
  build.py <deck dir> --published <id> [--url <url>]

Writes <deck dir>/publish/: index.html, the page, and its pictures as p/<slide><letter>.<ext>, fitted to at most
1600 px wide. Every build rewrites p/ to hold exactly the current deck's pictures, so a renumbered slide leaves
nothing stale behind. The folder is self-contained: publish or open it as it is.

--freeze writes each slide's number into deck.json. Do it at the first publish. From then on every build writes the
number of each new slide too (a slide inserted after 14 becomes 14.1, the next 14.2), and keeps the list of numbers
ever given, so no number anyone has commented on moves to another slide, even after deletions.

The last line printed is JSON naming what to publish: {"root", "index", "files", "published"}, paths relative to
root. "published" is the content of <deck dir>/published.json, or null before the first publish.

--published records where the page was published (an artifact id, or any id or address a later session needs to
republish the same page) in <deck dir>/published.json, and builds nothing. Keep that file with the deck.

Runs anywhere Python 3.9+ does. Resizing uses Pillow if it is installed, else macOS `sips`, else ffmpeg; with
none of them, wide pictures are published at full size and a warning says so.
"""
import argparse
import html
import json
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import PICTURE_TYPES, ensure_ignored, fail, image_size  # noqa: E402

e = lambda t: html.escape(str(t), quote=True)
LETTERS = 'abcdefghijklmnopqrstuvwxyz'
MAX_W = 1600
SAY_WORDS = 70
VIDEO_TYPES = ('.mp4', '.webm', '.mov', '.m4v')
HOW = {  # how to answer, by how the page reaches its reader
    'page': 'Comment right on a slide or a lettered item, or note the number in a message or a voice note.',
    'message': 'This page takes no comments: answer in a message or a voice note, by number.',
}


def number(slides, used=()):
    """Give each slide its number: 1, 2, 3 before the freeze. After it, a slide without a number takes the number of
    the numbered slide before it plus .1, .2, skipping every number any slide has had (`used`), so a number someone
    may have commented on is never moved to another slide. A slide inserted before an earlier insert therefore takes
    the next free number (14.2 before 14.1): out of order, but never reassigned."""
    frozen = any('n' in s for s in slides)
    taken = {str(s['n']) for s in slides if 'n' in s} | {str(u) for u in used}
    prev = 0
    for i, s in enumerate(slides, 1):
        if 'n' in s:
            prev = s['n']
        elif frozen:
            k = 1
            while f'{prev}.{k}' in taken:
                k += 1
            s['n'] = f'{prev}.{k}'
            taken.add(s['n'])
        else:
            s['n'] = i
    return slides


def example(S):
    """The header's example of naming a slide, from this deck: the first slide with lettered items and its first
    item ("2 or 2a"), else the first slide."""
    for s in S:
        lettered = [l for _, l, _ in items(s) if l]
        if lettered:
            return f'<code>{s["n"]}</code> or <code>{s["n"]}{lettered[0]}</code>'
    return f'<code>{S[0]["n"]}</code>' if S else 'its number'


def span(ss):
    """A section's slide numbers: "7" for one slide, "7–9" for several."""
    a, b = ss[0]['n'], ss[-1]['n']
    return f'{a}' if a == b else f'{a}–{b}'


def items(s):
    """Pictures, then points, lettered in one sequence: 14a, 14b, …"""
    out, k = [], 0
    pics = s.get('images') or ([s['image']] if s.get('image') else [])
    pts = s.get('points', [])
    if len(pics) + len(pts) > len(LETTERS):
        fail(f'slide {s.get("n")} "{s["title"]}" has {len(pics) + len(pts)} pictures and points; at most 26 can be lettered')
    lettered = len(pics) + len(pts) > 1
    for p in pics:
        p = p if isinstance(p, dict) else {'src': p}
        out.append(('pic', LETTERS[k] if lettered else '', p)); k += 1
    for p in pts:
        out.append(('pt', LETTERS[k], p)); k += 1
    return out


def pub(s, letter, src):
    return f'p/{s["n"]}{letter}{pathlib.Path(src).suffix.lower()}'


def pictures(deck):
    """(source, published name) for every picture in the deck."""
    return [(p['src'], pub(s, l, p['src'])) for s in deck['slides'] for k, l, p in items(s) if k == 'pic']


def links(s, deck):
    t = deck.get('links') or {}
    if not t and deck.get('repo'):  # decks written before link templates
        t = {'pr': f'https://github.com/{deck["repo"]}/pull/{{n}}', 'ticket': f'https://github.com/{deck["repo"]}/issues/{{n}}'}
    out = []
    for key, word in (('prs', 'PR'), ('tickets', 'Ticket')):
        for n in s.get(key, []):
            url = t.get(key[:-1])
            out.append(f'<a href="{e(url.format(n=n))}">{word} {e(n)}</a>' if url else f'{word} {e(n)}')
    return ' '.join(out)


def review(deck, video=None, poster=None):
    """The page. video: the address of the deck's video, shown as a player under the title, with a plain link
    beneath for where the player doesn't play; poster: a still shown before it plays."""
    S = deck['slides']
    groups = []
    for s in S:
        if not groups or groups[-1][0] != s.get('section', ''):
            groups.append((s.get('section', ''), []))
        groups[-1][1].append(s)
    toc = ' · '.join(f'<a href="#s{g[1][0]["n"]}">{e(g[0] or "Start")} <i>{span(g[1])}</i></a>'
                     for g in groups if len(groups) > 1)
    body = []
    for name, ss in groups:
        body.append('<section class="group">' + (f'<h2>{e(name)}<i>{span(ss)}</i></h2>' if name else ''))
        for s in ss:
            n, it = s['n'], items(s)
            pics = [x for x in it if x[0] == 'pic']
            pts = [x for x in it if x[0] == 'pt']
            visual = ''.join(
                f'<div class="pic" id="s{n}{l}">' + (f'<span class="tag">{n}{l}</span>' if l else '')
                + f'<img loading="lazy" src="{e(pub(s, l, p["src"]))}" alt="{e(p.get("alt", s["title"]))}">'
                + (f'<p class="pcap">{e(p["caption"])}</p>' if p.get('caption') else '') + '</div>'
                for _, l, p in pics)
            if s.get('html'):
                visual += f'<div class="html">{s["html"]}</div>'
            ol = ''.join(f'<li id="s{n}{l}"><b>{n}{l}</b><span>{e(p)}</span></li>' for _, l, p in pts)
            note = f'<p class="note"><b>Worth a look:</b> {e(s["note"])}</p>' if s.get('note') else ''
            if s.get('decided'):
                note = f'<p class="decided"><b>Decided:</b> {e(s["decided"])}</p>' + note
            cap = (f'<figcaption><div class="step"><b>{n}</b><span>{links(s, deck)}</span></div>'
                   f'<h3>{e(s["title"])}</h3>' + (f'<p>{e(s["caption"])}</p>' if s.get('caption') else '')
                   + (f'<ol class="pts">{ol}</ol>' if ol else '') + note + '</figcaption>')
            cls = '' if visual else ' class="text"'
            body.append(f'<figure id="s{n}" data-n="{n}"{cls}>' + (f'<div class="shot">{visual}</div>' if visual else '') + cap + '</figure>')
        body.append('</section>')
    tpl = (HERE / 'review_template.html').read_text()
    return (tpl.replace('{{TITLE}}', e(deck['title'])).replace('{{SUBTITLE}}', e(deck.get('subtitle', '')))
            .replace('{{COUNT}}', f'{len(S)} slide' + ('' if len(S) == 1 else 's')).replace('{{EG}}', example(S)).replace('{{HOW}}', HOW[deck.get('answer', 'page')])
            .replace('{{VIDEO}}', (f'<div class="video"><video controls preload="none" src="{e(video)}"'
                                   + (f' poster="{e(poster)}"' if poster else '') + '></video>'
                                   f'<p><a href="{e(video)}">Open the narrated video</a></p></div>') if video else '')
            .replace('{{STATUS}}', f'<p class="status">{e(deck["status"])}</p>' if deck.get('status') else '')
            .replace('{{TOC}}', toc).replace('{{BODY}}', ''.join(body)))


def resizer():
    """A function (src, dst) that writes src at MAX_W wide, from the first tool available; None if there is none."""
    try:
        from PIL import Image

        def pil(src, dst):
            with Image.open(src) as im:
                im.thumbnail((MAX_W, 10 ** 6))
                im.save(dst)
        return pil
    except ImportError:
        pass
    if shutil.which('sips'):
        return lambda src, dst: subprocess.run(['sips', '--resampleWidth', str(MAX_W), str(src), '--out', str(dst)],
                                               check=True, capture_output=True)
    if shutil.which('ffmpeg'):
        return lambda src, dst: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-vf', f'scale={MAX_W}:-1',
                                                '-frames:v', '1', '-update', '1', str(dst)], check=True, capture_output=True)
    return None


def fit(src, dst, width, resize):
    """Copy a picture for publishing, at most MAX_W wide. Always written: after a renumbering, a name may now
    belong to a different picture, so a newer file under that name proves nothing."""
    if width > MAX_W and resize:
        resize(src, dst)
    else:
        shutil.copy2(src, dst)


def main():
    ap = argparse.ArgumentParser(description='Build a deck\'s review page from <deck dir>/deck.json.')
    ap.add_argument('deck', help='the deck folder, holding deck.json')
    ap.add_argument('--freeze', action='store_true', help='write each slide\'s number into deck.json (first publish)')
    ap.add_argument('--published', metavar='ID', help='record where the page was published in published.json, and stop')
    ap.add_argument('--url', help='with --published: the page\'s address')
    ap.add_argument('--answer', choices=sorted(HOW), help='how the reader answers, overriding deck.json: page '
                    '(published where comments can be left) or message (a local file)')
    a = ap.parse_args()
    d = pathlib.Path(a.deck).resolve()
    record = d / 'published.json'
    if a.published:
        record.write_text(json.dumps({k: v for k, v in (('id', a.published), ('url', a.url)) if v}, indent=1) + '\n')
        print(f'recorded in {record}')
        return
    if not (d / 'deck.json').exists():
        fail(f'{d / "deck.json"} not found; run the deck folder\'s deck.py first')
    deck = json.loads((d / 'deck.json').read_text())
    for i, s in enumerate(deck['slides'], 1):
        if not s.get('title'):
            fail(f'slide {i} has no title')
    frozen = any('n' in s for s in deck['slides'])
    number(deck['slides'], deck.get('used', []))
    if a.answer:
        deck['answer'] = a.answer
    ns = [str(s['n']) for s in deck['slides']]
    twice = sorted({n for n in ns if ns.count(n) > 1})
    if twice:
        fail('two slides have the same number: ' + ', '.join(twice) + '; give one of them another n')
    pics = pictures(deck)
    problems, widths = [], {}
    for src, _ in pics:  # every problem with the pictures at once, not one per run
        f = d / src
        if not f.exists():
            problems.append(f'missing: {src}')
        elif f.suffix.lower() not in PICTURE_TYPES:
            problems.append(f'not a picture type a browser shows ({", ".join(PICTURE_TYPES)}): {src}')
        else:
            try:
                widths[src] = image_size(f)[0]
            except (ValueError, OSError) as x:
                problems.append(f'cannot read: {src} ({x})')
    if problems:
        fail('pictures:\n  ' + '\n  '.join(problems))
    if a.freeze or frozen:   # once frozen, every number given is written down, so no later build can move it
        deck['used'] = sorted(set(map(str, deck.get('used', []))) | set(ns))
        (d / 'deck.json').write_text(json.dumps(deck, indent=1, ensure_ascii=False) + '\n')
    for s in deck['slides']:
        words = len(s.get('say', '').split())
        if words > SAY_WORDS:
            print(f'slide {s["n"]}: narration is {words} words; aim for under {SAY_WORDS}', file=sys.stderr)
    ensure_ignored(d, ['publish/'])
    out = d / 'publish'
    (out / 'p').mkdir(parents=True, exist_ok=True)
    video, extra, poster = deck.get('video'), [], None
    if video and not re.match(r'[a-z][a-z0-9+.-]*://', video, re.I):   # a file beside the deck: published with the page
        v = (d / video).resolve()
        if v.is_file():
            if not (out / v.name).exists() or (out / v.name).stat().st_size != v.stat().st_size \
                    or (out / v.name).stat().st_mtime < v.stat().st_mtime:
                shutil.copy2(v, out / v.name)
            video, extra = v.name, [v.name]
            still = v.with_suffix('.jpg')   # video.py writes the first shot beside the video
            if still.is_file():
                shutil.copy2(still, out / still.name)
                poster, extra = still.name, extra + [still.name]
        else:
            print(f'warning: the video {video} is not there yet; the page has no link to it until a build finds it',
                  file=sys.stderr)
            video = None
    (out / 'index.html').write_text(review(deck, video, poster), encoding='utf-8')
    resize = resizer()
    if not resize and any(w > MAX_W for w in widths.values()):
        print(f'warning: no Pillow, sips or ffmpeg to resize with; pictures wider than {MAX_W} px are published at full size',
              file=sys.stderr)
    for src, name in pics:
        fit(d / src, out / name, widths[src], resize)
    files = ['index.html'] + extra + [name for _, name in pics]
    for old in out.iterdir():   # a video, or its poster, the deck no longer names
        if old.is_file() and old.suffix.lower() in VIDEO_TYPES + ('.jpg',) and old.name not in files:
            old.unlink()
    for old in (out / 'p').iterdir():   # pictures of slides since renumbered or removed
        if f'p/{old.name}' not in files:
            old.unlink() if old.is_file() else shutil.rmtree(old)
    print(f'{len(deck["slides"])} slides, {len(pics)} pictures → {out / "index.html"}', file=sys.stderr)
    published = json.loads(record.read_text()) if record.exists() else None
    print(json.dumps({'root': str(out), 'index': 'index.html', 'files': files, 'published': published}))


if __name__ == '__main__':
    main()
