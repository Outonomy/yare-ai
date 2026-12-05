#!/usr/bin/env python3
"""Draw the pictures example-story.py uses, for an invented app, Tally, which splits shared expenses between
housemates: its expense list, the Add expense dialog before and after a change, and Settle up before and after.

  example-pictures.py <deck dir>        writes <deck dir>/mock/*.html; then run mocks.py <deck dir>

Together with example-story.py it makes a whole deck folder to try the video on:

  S=<this folder>; D=$(mktemp -d)/tally
  python3 "$S/example-pictures.py" "$D" && python3 "$S/mocks.py" "$D"
  cp "$S/example-story.py" "$D/story.py" && DECK_SKILL_DIR="$S" python3 "$D/story.py"
  uv run "$S/video.py" "$D" --check && uv run "$S/video.py" "$D"
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from svg import R, T, L, svg  # noqa: E402

INK, MUTED, LINE, ACCENT, BACK, CARD = '#1f2933', '#5f6b7a', '#d5dae0', '#0f766e', '#dfe3e8', '#ffffff'
HOUSE = '14 Elm Street'


def frame(h, body, tab=None):
    """The app's window: a header with the house's name and three tabs."""
    top = R(0, 0, 1150, 64, '#0f766e', rx=0) + T(32, 41, 'Tally', 24, '#ffffff', w='700') + T(118, 41, HOUSE, 18, '#cdeae6')
    for i, name in enumerate(('Expenses', 'Balances', 'Settle up')):
        x = 640 + i * 165
        top += T(x, 41, name, 18, '#ffffff', w='700' if name == tab else None)
        if name == tab:
            top += R(x, 54, len(name) * 10, 4, '#ffffff', rx=2)
    return svg(h, R(0, 0, 1150, h, BACK, rx=0) + top + body)


def dialog(x, y, w, h, title):
    return (R(x, y, w, h, CARD, LINE, rx=12, sw=1.5) + T(x + 32, y + 52, title, 26, INK, w='700')
            + L(x, y + 76, x + w, y + 76, LINE))


def field(x, y, label, value, w=470):
    return T(x, y, label, 15, MUTED) + R(x, y + 10, w, 44, '#f7f8fa', LINE, rx=8) + T(x + 14, y + 39, value, 18, INK)


def button(x, y, text, primary=False):
    w = len(text) * 10 + 40
    return (R(x, y, w, 42, ACCENT if primary else CARD, None if primary else LINE, rx=8)
            + T(x + w / 2, y + 27, text, 17, '#ffffff' if primary else INK, w='600', a='middle'))


def expenses():
    rows = [('Groceries', 'Ana paid', '$96.00', 'Mar 3'), ('Internet', 'Ben paid', '$60.00', 'Mar 1'),
            ('Cleaning supplies', 'Chloe paid', '$18.40', 'Feb 27'), ('Pizza night', 'Dev paid', '$42.00', 'Feb 25')]
    body = T(40, 120, 'Expenses', 28, INK, w='700') + button(940, 92, 'Add expense', True)
    for i, (what, who, amount, when) in enumerate(rows):
        y = 150 + i * 86
        body += (R(40, y, 1070, 72, CARD, LINE, rx=10) + T(68, y + 32, what, 20, INK, w='600') + T(68, y + 56, who, 16, MUTED)
                 + T(1000, y + 44, amount, 20, INK, w='600', a='end') + T(1080, y + 44, when, 15, MUTED, a='end'))
    return frame(520, body, 'Expenses')


def add_expense(after):
    x, y, w = 300, 100, 550
    body = R(0, 64, 1150, 656, '#9aa3ad', rx=0, op=.35) + dialog(x, y, w, 590, 'Add expense')
    body += field(x + 32, y + 110, 'What for', 'Groceries') + field(x + 32, y + 190, 'Amount', '$96.00', 220)
    body += field(x + 282, y + 190, 'Paid by', 'Ana', 220)
    if not after:
        body += (R(x + 32, y + 284, 22, 22, ACCENT, rx=4) + T(x + 37, y + 301, '✓', 16, '#ffffff', w='700')
                 + T(x + 66, y + 301, 'Split equally between everyone', 18, INK)
                 + T(x + 32, y + 350, "Each person's share is shown after saving.", 16, MUTED))
    else:
        body += T(x + 32, y + 290, 'Split', 15, MUTED)
        for i, (name, on) in enumerate((('Equally', False), ('By shares', True), ('Exact amounts', False))):
            bx = x + 32 + i * 162
            body += R(bx, y + 300, 156, 40, ACCENT if on else '#f7f8fa', LINE, rx=8)
            body += T(bx + 78, y + 326, name, 16, '#ffffff' if on else INK, w='600' if on else None, a='middle')
        for i, (name, shares, owes) in enumerate((('Ana', '2 shares', '$48.00'), ('Ben', '1 share', '$24.00'),
                                                  ('Chloe', '1 share', '$24.00'), ('Dev', '0 shares', '$0.00'))):
            ry = y + 378 + i * 34
            body += (T(x + 40, ry, name, 17, INK) + T(x + 200, ry, shares, 17, MUTED)
                     + T(x + w - 40, ry, owes, 17, INK, w='600', a='end'))
        body += T(x + 40, y + 520, 'Shares add up to $96.00', 15, ACCENT, w='600')
    body += button(x + w - 230, y + 530, 'Cancel') + button(x + w - 110, y + 530, 'Save', True)
    return frame(720, body, 'Expenses')


def settle_up(after):
    if after:
        rows = [('Chloe pays Ana', '$24.00'), ('Dev pays Ana', '$9.00'), ('Dev pays Ben', '$6.00')]
        lead = 'Three payments settle everything.'
    else:
        rows = [('Chloe pays Ana', '$24.00'), ('Dev pays Ana', '$21.00'), ('Ana pays Ben', '$12.00'), ('Ben pays Dev', '$6.00')]
        lead = 'Every debt between two housemates, as it was added.'
    body = T(40, 120, 'Settle up', 28, INK, w='700') + T(40, 152, lead, 17, MUTED)
    for i, (who, amount) in enumerate(rows):
        y = 180 + i * 78
        body += R(40, y, 1070, 64, CARD, LINE, rx=10) + T(68, y + 40, who, 20, INK) + T(820, y + 40, amount, 20, INK, w='600', a='end')
        if after:
            body += button(960, y + 11, 'Mark paid')
    if after:
        body += T(40, 180 + len(rows) * 78 + 36, 'Show every debt', 17, ACCENT, w='600', deco='underline')
    return frame(560, body, 'Settle up')


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    out = pathlib.Path(sys.argv[1]) / 'mock'
    out.mkdir(parents=True, exist_ok=True)
    for name, page in (('expenses', expenses()), ('add-expense-before', add_expense(False)),
                       ('add-expense-after', add_expense(True)), ('settle-up-before', settle_up(False)),
                       ('settle-up-after', settle_up(True))):
        (out / f'{name}.html').write_text(page)
        print(out / f'{name}.html')
