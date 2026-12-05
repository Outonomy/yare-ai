"""An example storyboard: a demo of finished work on Tally, an app that splits shared expenses between housemates.

It shows the shape a video takes: the title, then a short list of what is coming; each screen introduced with
what it is for and how you get there; the whole screen first, then a zoom on the part being talked about, with a
mark on the exact line; the old screen alone with its problem, then old and new side by side, zoomed together;
and at the end the decisions, each lit as it is spoken, and where to answer them. It tells what changed for the
person using the app, never how the work or the deck was made.

Copy it into a deck folder as story.py; example-pictures.py draws the pictures it uses. Run it to write
story.json, then video.py renders it. The import line finds storygen.py through DECK_SKILL_DIR, or beside this
file when it is run where it ships.
"""
import os
import pathlib
import sys

sys.path.insert(0, os.environ.get('DECK_SKILL_DIR') or str(pathlib.Path(__file__).resolve().parent))
from storygen import Story  # noqa: E402

s = Story(__file__, 'Tally: fairer splits, fewer payments', sub='Two changes, built, and three calls for you')
b = s.beat

# 1 · the opening: the title, then what is coming
b(1, 'This is what changed in Tally this week, and three calls I need from you.')
COMING = [['1', 'Add expense: split by shares'], ['2', 'Settle up: fewer payments'], ['3', 'Three calls for you']]
b(1, 'First, adding an expense can now split it unevenly.', list={'items': COMING, 'hi': 0})
b(1, 'Then Settle up asks for fewer payments.', list={'items': COMING, 'hi': 1})
b(1, 'And at the end, three calls the work left open.', list={'items': COMING, 'hi': 2})

# 2 · Add expense
B, A = 'pictures/add-expense-before.png', 'pictures/add-expense-after.png'
b(2, 'Every shared cost starts in the Add expense dialog. You open it from the expense list.',
  show=['pictures/expenses.png'], marks=[{'find': 'Add expense'}], caption='Expenses › Add expense')
b(2, 'This is how it was. You said what it was for, how much, and who paid.', show=[B], caption='Add expense, before')
b(2, 'And the cost was always split equally between everyone in the house.', show=[B],
  zoom=['Amount', 'shown after saving'], marks=[{'find': 'Split equally between everyone'}])
b(2, 'So when Ana bought groceries for a weekend Dev was away, Dev paid a quarter anyway, and nobody saw the '
     'shares until after saving.', show=[B], zoom=['Amount', 'shown after saving'],
  marks=[{'find': "shown after saving"}])
b(2, 'Here are the old dialog and the new one together.', show=[B, A],
  zooms=[['Add expense', 'Save'], ['Add expense', 'Save']], margin=30)
b(2, 'The new one asks how to split: equally, by shares, or by exact amounts.', show=[B, A],
  zooms=[['Amount', 'shown after saving'], ['Amount', 'Exact amounts']],
  marks=[{'on': 0, 'find': 'Split equally between everyone'}, {'on': 1, 'find': ['Equally', 'Exact amounts']}])
b(2, 'By shares, Ana takes two shares, Ben and Chloe one each, and Dev none, so he is left out of this one.',
  show=[A], zoom=['Split', '$48.00', 'Shares add up to'], marks=[{'find': ['Dev', '0 shares']}])
b(2, 'Each share shows in dollars as you type, and the line underneath says when the shares add up to the whole.',
  show=[A], zoom=['Split', '$48.00', 'Shares add up to'], marks=[{'find': 'Shares add up to $96.00'}])

# 3 · Settle up
B, A = 'pictures/settle-up-before.png', 'pictures/settle-up-after.png'
b(3, 'Settle up is where the house squares up at the end of the month. It is the third tab.', show=[B],
  caption='Settle up tab')
b(3, 'It used to list every debt between two people, as it was added. Here, Ana pays Ben, and Ben pays Dev, while '
     'Dev also pays Ana: money going round in a circle.', show=[B],
  marks=[{'find': ['Ana pays Ben', 'Ben pays Dev']}])
b(3, 'Now Settle up works out the fewest payments that leave everyone even. Four payments became three.',
  show=[B, A])
b(3, 'Each one has a Mark paid button, so the list shrinks as people pay.', show=[A],
  marks=[{'find': {'box': [1336, 258, 198, 76]}}])
b(3, 'And Show every debt, underneath, brings back the old list, for anyone who wants to check the arithmetic.',
  show=[A], marks=[{'find': 'Show every debt'}])

# 4 · the calls, each lit as it is spoken
CALLS = [['A', 'Settle up shows the fewest payments, with every debt one tap away'],
         ['B', 'When a split leaves a spare cent, the person who paid keeps it'],
         ['C', 'Everyone starts with one share, and zero leaves a person out']]
b(4, 'Three calls are yours. Each has my recommendation.', list={'items': CALLS, 'hi': -1})
b(4, 'First: Settle up shows the fewest payments by default. I would keep it: it is what people come to the tab for.',
  list={'items': CALLS, 'hi': 0})
b(4, 'Second: ninety-six dollars split three ways leaves a spare cent. I propose the person who paid keeps it, '
     'so the shares always add up.', list={'items': CALLS, 'hi': 1})
b(4, 'Third: everyone starts with one share, and zero leaves a person out of that expense.',
  list={'items': CALLS, 'hi': 2})
b(4, 'Each call has its own slide in the deck, with the pictures behind it; answer it there.', list={'items': CALLS, 'hi': -1})

s.save()
