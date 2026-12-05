# deck-design

A [deck](decks.md) of a software design or an architecture, proposed or as it stands, put to you as diagrams and
decisions before code is written on it.

<img src="media/deck-design.gif" width="560" alt="An animation in four cards from a sample design deck on Tally, an expense-splitting app, about recurring expenses, each a slide's number and finding over a cropped drawing: slide 3, the saved data with a new list of recurring expenses; slide 6, what Settle up shows once past rents are deleted; slide 7, months typed by hand and added again, counted twice; slide 8, changing a recurring expense in two steps, stop it and add a new one.">

[<img src="media/deck-design-video.jpg" width="560" alt="A still from the sample design deck's narrated video, with a play button: opens the 3:02 video.">](https://outonomy.github.io/yare-ai/decks/design/review.mp4)

[Watch the narrated video](https://outonomy.github.io/yare-ai/decks/design/review.mp4) (3:02) · [Open the sample deck](https://outonomy.github.io/yare-ai/decks/design/): recurring expenses in Tally, three calls and whether to build it this way.

## When it's useful

- A feature needs a new part or a new kind of data, and you want the shape settled before it is built.
- A draft design exists, and you want its weak points shown as choices rather than buried in a doc.
- You've inherited code and want a map of how it stands, and where it hurts.

## Try it

```
/yare:deck-design the design in docs/design/recurring-expenses.md, before we build it
```

```
Show me how settling up works today, as a design deck.
```

## What it does

- A proposal runs: the problem in the user's words, how it works today, the design as component and data-flow
  diagrams, each decision with its options and costs, then risks, what is tested first, and the rollout.
- How it stands runs: one map of the parts, a flow per slide with the files that hold it, and where it hurts.
- A proposal is reviewed before it goes out, by [`review`](review.md) if installed, otherwise by a fresh sub-agent.
  A point it raised that is still open becomes a decision on its slide.
- A claim that decides between options carries a source you can open: a run, a doc, a line of code.

## What it doesn't

- It writes no code; your answers go where the project keeps its decisions.
- It shows where a design ends up, then the steps, so a middle step isn't judged as the destination.

The video is macOS only; see [what each piece needs](requirements.md).
The full text is in [`skills/deck-design/`](../skills/deck-design/SKILL.md), with the shared rules in
[`skills/deck/`](../skills/deck/SKILL.md).
