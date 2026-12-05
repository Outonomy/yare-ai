# Visuals: what to show, and who draws it

## Which picture for which item

| The item | Show |
|---|---|
| something that exists in the product | a **screenshot** of the real build |
| something to be built, or a change to a screen | a **mock**, today and after side by side when it changes something |
| options for one screen | one mock with the options labelled A, B, C |
| a flow, a rule, what happens when | a **flow diagram** |
| a design or architecture | **component and data-flow diagrams**; a sequence where timing matters |
| an order of work, what blocks what | a **dependency graph** |
| numbers: usage, sizes, costs | a **chart**, drawn like any drawing |
| options with several properties | a **table** (`deckgen.table`, about four columns at most) |

## Screenshots

- **Of the real build**, however the project runs its product (a dev server, a headless browser, a test harness).
  Never fake a state by editing a screenshot: the owner would judge something that doesn't exist. That is what a
  mock is for, and a mock looks like one.
- **Framed on the subject**: the dialog, panel or card the change is in, with enough around it to say where in the
  product it is. A menu item in a full-window shot is unreadable on a laptop: take a closer one, or crop with
  `crop.py`.
- At most about 1600 px wide; `build.py` shrinks wider ones.

## Drawings: sub-agents draw, you decide what

You decide what each drawing shows, in a line; sub-agents draw. Group the drawings three or four ways, start one
sub-agent per group in one message, and wait for all of them.

**Every drawing agent gets the same three things**, or the drawings disagree with each other and with the product
and the owner comments on the disagreement instead of the idea: the same **example data** (the same people,
amounts and names on every screen), the same **interface rules** (the product's colours, fonts and controls, from
the project file's *Look*, or from two or three real screenshots), and the same **vocabulary** (the product's
names for things). **Each gets its own scratch folder**, so two agents never overwrite each other's scripts.
In the brief, `<skill folder>` is the full path of the folder this file is in.

```
Draw these for a review deck. First read <skill folder>/STYLE.md. The product's look: <Look, or screenshots to
open>. Example data, the same on every drawing: <people, amounts, names>. Vocabulary: <the product's terms>.
Deck folder: <deck>. Your scratch folder: <deck>/scratch/<group>; write your scripts only there.
For each drawing, write a short script that uses <skill folder>/svg.py and writes <deck>/mock/<id>.html, render it
with `python3 <skill folder>/mocks.py <deck> <id>`, look at <deck>/pictures/<id>.png, and fix it until it shows
the brief.
- <id>: <what it shows, today and after, what the callout points at; one line>
Report the ids you finished, a line each, and anything you could not draw. Nothing else.
```

Then `mocks.py <deck> --sheet <deck>/scratch/sheets` and look at every sheet. A wrong drawing goes back to the agent
that drew it with one line on what to change; it has the context, you don't.
