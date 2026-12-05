# deck-demo

A [deck](decks.md) of finished work: each change on the real screens, before and after, with what still looks
wrong and the calls left for you.

<img src="media/deck-demo.gif" width="560" alt="An animation in four cards from a sample demo deck on Tally, an expense-splitting app, each a slide's number and finding over a cropped screenshot: slide 2, the Amount field refusing 5 typed with a full stop; slide 3, Bin bags saved as 5.00 at the top of the list; slide 5, before the change, Paper towels saved split between nobody; slide 7, every row of the list starting with its date.">

[<img src="media/deck-demo-video.jpg" width="560" alt="A still from the sample demo deck's narrated video, with a play button: opens the 3:17 video.">](https://outonomy.github.io/yare-ai/decks/demo/review.mp4)

[Watch the narrated video](https://outonomy.github.io/yare-ai/decks/demo/review.mp4) (3:17) · [Open the sample deck](https://outonomy.github.io/yare-ai/decks/demo/): three changes to Tally, two questions and the merge.

## When it's useful

- A batch of changes is built, and you want to judge them as the person using the product would, before merging.
- An agent built while you were away, and you want the result, not the transcript.
- A builder departed from what you agreed, and you want to weigh it rather than find it later.

## Try it

```
/yare:deck-demo the three changes on the batch-1 branches, with the video
```

```
Show me what changed in Add expense since the last deck.
```

## What it does

- Screenshots the real build with every change applied, from a detached checkout, so you see the end state.
- Goes topic by topic, in the order a user meets them: before, after, then that topic's decisions and a
  *Worth a look* note for what still looks off.
- A departure from what was agreed, or a review finding the builder declined, becomes a decision with both sides.
- The video tells each topic as how it was, what was wrong, and what changed, and ends on the decisions.

## What it doesn't

- It merges nothing, and a change you didn't comment on is not approved by silence.
- Screenshots are of the real build; a state that isn't built is drawn as a mock, marked as one.
- It brings no screenshot tool: the agent uses whatever runs your product, or writes a small script for it.

The video is macOS only; see [what each piece needs](requirements.md).
The full text is in [`skills/deck-demo/`](../skills/deck-demo/SKILL.md), with the shared rules in
[`skills/deck/`](../skills/deck/SKILL.md).
