#!/usr/bin/env python3
"""Render a deck's drawings, mock/<id>.html (one <svg> each), to pictures/<id>.png with a headless browser.

  mocks.py <deck dir> [<id>...] [--sheet <folder>] [--scale 1.4]

With no ids, every drawing newer than its picture is rendered. Each is sized from its viewBox and rendered at
--scale (1.4 by default: a 1150-wide drawing comes out about 1600 px wide). --sheet also writes
<folder>/mocks-<k>.png, nine drawings to a sheet, so the whole set can be checked in one look.

Needs a Chromium-based browser: DECK_CHROME, or Chrome, Chromium or Edge where they are usually installed, or
Playwright's Chromium. Runs on macOS, Linux and Windows.
"""
import argparse
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import Missing, fail, need_chrome  # noqa: E402

PAGE = '<!doctype html><html><head><meta charset="utf-8"></head><body style="margin:0;background:#fbfbfa">{}</body></html>'


def shoot(chrome, page, png, size, profile, scale=None, timeout=60):
    """Screenshot one local page; False when the browser wrote nothing."""
    png.unlink(missing_ok=True)
    args = [chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
            '--allow-file-access-from-files', f'--window-size={size[0]},{size[1]}', f'--user-data-dir={profile}',
            f'--screenshot={png}', page.as_uri()]
    if scale:
        args.insert(4, f'--force-device-scale-factor={scale}')
    try:
        subprocess.run(args, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return False
    return png.exists() and png.stat().st_size > 0


def main():
    ap = argparse.ArgumentParser(description='Render mock/<id>.html drawings to pictures/<id>.png.')
    ap.add_argument('deck'); ap.add_argument('ids', nargs='*')
    ap.add_argument('--sheet', help='also write contact sheets of every drawing into this folder')
    ap.add_argument('--scale', type=float, default=1.4)
    a = ap.parse_args()
    try:
        chrome = need_chrome()
    except Missing as x:
        fail(x)
    d = pathlib.Path(a.deck).resolve()
    src, out = d / 'mock', d / 'pictures'
    if not src.is_dir():
        fail(f'{src} not found: drawings go in <deck>/mock/<id>.html')
    out.mkdir(exist_ok=True)
    ids = a.ids or [f.stem for f in sorted(src.glob('*.html'))
                    if not (out / f'{f.stem}.png').exists() or (out / f'{f.stem}.png').stat().st_mtime < f.stat().st_mtime]
    bad = []
    with tempfile.TemporaryDirectory() as t:
        tmp = pathlib.Path(t)
        for i in ids:
            f = src / f'{i}.html'
            if not f.exists():
                bad.append(f'{i}: {f} not found'); continue
            svg = f.read_text()
            m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
            if not m:
                bad.append(f'{i}: no viewBox="0 0 W H" on its <svg>'); continue
            w, h = int(float(m.group(1))), int(float(m.group(2)))
            (tmp / f'{i}.html').write_text(PAGE.format(svg))
            if shoot(chrome, tmp / f'{i}.html', out / f'{i}.png', (w, h), tmp / 'profile', a.scale):
                print(f'{i}  {w}x{h}')
            else:
                bad.append(f'{i}: the browser wrote no picture ({chrome})')
        if a.sheet:
            sheet = pathlib.Path(a.sheet).resolve(); sheet.mkdir(parents=True, exist_ok=True)
            pics = sorted(out / f'{f.stem}.png' for f in src.glob('*.html') if (out / f'{f.stem}.png').exists())
            cell = ('<figure style="margin:0;height:480px;overflow:hidden;background:#fff">'
                    '<img src="{}" style="width:100%"><figcaption style="font:16px system-ui">{}</figcaption></figure>')
            for k in range(0, len(pics), 9):
                page = tmp / f'sheet{k}.html'
                page.write_text(PAGE.format('<div style="display:grid;grid-template-columns:repeat(3,640px);gap:8px;'
                                            'background:#888;padding:8px">'
                                            + ''.join(cell.format(p.as_uri(), p.stem) for p in pics[k:k + 9]) + '</div>'))
                name = sheet / f'mocks-{k // 9 + 1}.png'
                if not shoot(chrome, page, name, (1952, 1480), tmp / 'profile'):
                    bad.append(f'sheet {k // 9 + 1}: the browser wrote no picture')
            print(f'sheets: {sheet}/mocks-*.png')
    if bad:
        fail('\n'.join(bad))


if __name__ == '__main__':
    main()
