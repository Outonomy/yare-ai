# deck-groom

A [deck](decks.md) of a batch of tickets before any of it is built: what is ready, what needs your call, and the
order of work, so the build works from your answers.

<img src="media/deck-groom.gif" width="560" alt="An animation in four cards from a sample grooming deck on Tally, an expense-splitting app, each a slide's number and finding over a cropped picture: slide 2, a sketch of Add expense refusing to save with nobody ticked; slide 6, a timeline comparing settling everything so far with settling up to 30 November; slide 8, the draft design deleting past rents against the proposal keeping them; slide 9, a notice with Undo straight after a delete.">

[<img src="media/deck-groom-video.jpg" width="560" alt="A still from the sample grooming deck's narrated video, with a play button: opens the 3:16 video.">](https://outonomy.github.io/yare-ai/decks/groom/review.mp4)

[Watch the narrated video](https://outonomy.github.io/yare-ai/decks/groom/review.mp4) (3:16) · [Open the sample deck](https://outonomy.github.io/yare-ai/decks/groom/): six Tally tickets, three ready and three with a call.

## When it's useful

- You have a batch of tickets and want them settled in one sitting before builders start.
- Several tickets touch the same screen, and you want that screen judged as a whole.
- A ticket has an open choice, and you want to see each option drawn, with what leaving it for later costs.

## Try it

```
/yare:deck-groom tickets 001 to 007, before we build any of them
```

```
Groom the three repeating-expenses tickets together, as one feature.
```

## What it does

- *Ready to build*: a slide per ticket, with where it is in the product, a picture, and what it proposes.
- *To discuss*: each open choice with today's screen, the options as rough sketches, and a recommendation.
- Each item opens with *Proposed why*, its draft of who the item helps, for you to correct rather than a blank question.
- It ends on a graph of what waits on what, and every decision with a recommendation. Your answers are written
  down where the work is kept, so builders work from them and not from the deck.

## What it doesn't

- It doesn't groom a ticket whose real question is what the product should do; that is talked through first.
- Its sketches settle the shape and the flow, not the final wording.
- A ready ticket you didn't comment on is not approved; your own "everything else is fine" approves it.

The video is macOS only; see [what each piece needs](requirements.md).
The full text is in [`skills/deck-groom/`](../skills/deck-groom/SKILL.md), with the shared rules in
[`skills/deck/`](../skills/deck/SKILL.md).
