"""Drawing primitives for deck drawings: each returns an SVG string; svg() wraps a body into the whole drawing.

    import sys; sys.path.insert(0, '<the folder holding this file>')
    from svg import *
    body = R(20, 20, 300, 80, '#ffffff', '#2b2b2b') + T(40, 68, 'Add expense') + callout('new', 360, 30, 320, 60)
    open('<deck>/mock/add-expense.html', 'w').write(svg(140, body))

Then mocks.py renders <deck>/mock/<id>.html to <deck>/pictures/<id>.png.

Defaults are dark ink on a light ground, which reads on the page in both themes and in a video frame. Pass the
product's own colours to sketch its screens.
"""
import math

SANS = '-apple-system, system-ui, Helvetica, Arial, sans-serif'
MONO = 'ui-monospace, Menlo, Consolas, monospace'
W = 1150      # the drawing's width: about its size in a 1920x1080 video frame
INK, LINE, PAPER, NOTE = '#1f1f1f', '#2b2b2b', '#f3f3f1', '#ffd75e'


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def T(x, y, s, sz=17, fill=INK, w=None, a=None, mono=False, deco=None):
    """Text at baseline (x, y); a='middle' or 'end' anchors it; w is the weight ('600', '700')."""
    at = f' text-anchor="{a}"' if a else ''
    wt = f' font-weight="{w}"' if w else ''
    dc = f' text-decoration="{deco}"' if deco else ''
    return f'<text x="{x}" y="{y}" font-family="{MONO if mono else SANS}" font-size="{sz}" fill="{fill}"{wt}{at}{dc}>{esc(s)}</text>'


def R(x, y, w, h, fill='none', stroke=None, rx=6, sw=1, dash=None, op=None):
    """A rectangle; op is the fill's opacity."""
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    d = f' stroke-dasharray="{dash}"' if dash else ''
    o = f' fill-opacity="{op}"' if op is not None else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{o}{s}{d}/>'


def L(x1, y1, x2, y2, stroke=LINE, sw=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"{d}/>'


def P(d, fill='none', stroke=None, sw=1, extra=''):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ''
    return f'<path d="{d}" fill="{fill}"{s}{extra}/>'


def C(cx, cy, r, fill='none', stroke=None, sw=1):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"{s}/>'


def box(x, y, w, h, lines, fill='#ffffff', stroke=LINE, sz=17, col=INK, bold_last=False):
    """A rounded box with centred lines of text: the node of a flow or architecture diagram."""
    o = R(x, y, w, h, fill, stroke, rx=8, sw=1.5)
    lh = sz + 6
    y0 = y + h / 2 - (len(lines) - 1) * lh / 2 + sz * 0.35
    for i, s in enumerate(lines):
        o += T(x + w / 2, y0 + i * lh, s, sz, col, w='700' if bold_last and i == len(lines) - 1 else None, a='middle')
    return o


def arrow(pts, color=LINE, sw=2.5, dash=None, head=10):
    """A polyline through pts, [(x, y), …], with a head at the last point."""
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    ang = math.atan2(y1 - y0, x1 - x0)
    bx, by = x1 - head * math.cos(ang), y1 - head * math.sin(ang)
    d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in list(pts[:-1]) + [(bx, by)])
    hw = head * 0.6
    return (P(d, stroke=color, sw=sw, extra=f' stroke-dasharray="{dash}"' if dash else '')
            + f'<polygon points="{x1},{y1} {bx + hw * math.sin(ang):.1f},{by - hw * math.cos(ang):.1f} '
              f'{bx - hw * math.sin(ang):.1f},{by + hw * math.cos(ang):.1f}" fill="{color}"/>')


def callout(text, x, y, tx, ty, sz=15):
    """A yellow label at (x, y) with a line to the point (tx, ty) it is about."""
    w, h = len(text) * 7.9 + 22, 28
    cx, cy = min(max(tx, x), x + w), (y + h if ty > y + h else (y if ty < y else y + h / 2))
    if y <= ty <= y + h:
        cx = x if tx < x else x + w
    return (L(cx, cy, tx, ty, NOTE, 2) + C(tx, ty, 4, NOTE) + R(x, y, w, h, NOTE, rx=6)
            + T(x + 11, y + 19, text, sz, '#1a1a1a', w='600'))


def lg(id, c1, c2, x2=1, y2=1):
    """A linear gradient for svg(defs=…), used as fill="url(#id)"."""
    return (f'<linearGradient id="{id}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient>')


def cursor(x, y):
    """A mouse pointer with its tip at (x, y)."""
    return P(f'M{x},{y} l0,22 l5,-5 l4,9 l4,-2 l-4,-9 l7,0 z', '#ffffff', '#1a1a1a', 1.2)


def svg(h, body, bg=None, defs=''):
    """The whole drawing, W wide and h high. Keep h at most 760, so it fits a video frame beside its caption."""
    b = R(0, 0, W, h, bg, rx=0) if bg else ''
    d = f'<defs>{defs}</defs>' if defs else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="100%" style="display:block">{d}{b}{body}</svg>\n'


if __name__ == '__main__':   # imported, not run: say how to use it
    print(__doc__)
