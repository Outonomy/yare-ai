# deck

A page of numbered slides that shows a piece of work so you can decide from it alone, a narrated video of it on
macOS, and your notes read back into one list.

<img src="media/decks.gif" width="560" alt="An animation in four cards from a sample deck on Tally, an expense-splitting app. Slide 4, a question: the Amount field refusing 12,50 typed with a comma. Slide 8, a question: Settle up's list of who owes whom. A shot from the narrated video, with the new message in the Add expense dialog marked in yellow. Last, typed notes by slide number, and the list they became, one row per slide and a General row for the rest is fine.">

**Watch a sample.** Each is a narrated video of about three minutes, with the deck it walks through:

[<img src="media/deck-demo-video.jpg" width="270" alt="Play the sample demo deck's narrated video, 3:17">](https://outonomy.github.io/yare-ai/decks/demo/review.mp4) [<img src="media/deck-groom-video.jpg" width="270" alt="Play the sample grooming deck's narrated video, 3:16">](https://outonomy.github.io/yare-ai/decks/groom/review.mp4) [<img src="media/deck-design-video.jpg" width="270" alt="Play the sample design deck's narrated video, 3:02">](https://outonomy.github.io/yare-ai/decks/design/review.mp4)

Finished work: [video](https://outonomy.github.io/yare-ai/decks/demo/review.mp4), [deck](https://outonomy.github.io/yare-ai/decks/demo/). A batch of tickets: [video](https://outonomy.github.io/yare-ai/decks/groom/review.mp4),
[deck](https://outonomy.github.io/yare-ai/decks/groom/). A design: [video](https://outonomy.github.io/yare-ai/decks/design/review.mp4), [deck](https://outonomy.github.io/yare-ai/decks/design/).

## When it's useful

- An agent did work while you were elsewhere, and you want to judge the result without reading the transcript.
- A choice has more than one sensible answer, and you want each option drawn before you pick.

## Pick the kind

| You have | Use |
|---|---|
| finished work to judge | [`/yare:deck-demo`](deck-demo.md) |
| a batch of tickets to settle before building | [`/yare:deck-groom`](deck-groom.md) |
| a design or architecture to settle | [`/yare:deck-design`](deck-design.md) |
| anything else | `/yare:deck` |

## Try it

```
/yare:deck make a review deck of the three ways we could store recurring expenses
```

```
Make the video too.
```

```
Here are my notes on the deck:
4: a comma and two digits is a decimal point, accept it.
slide 8 go with (a), and file the ticket.
The rest is fine.
```

## What it does

- Every slide has a number and every picture or point a letter (`8`, `8b`), so a note lands on one spot.
- Each line says what it is (*Done*, *Proposed*, *Question*, *Recommend*), and the last slide lists every decision
  with a recommendation. Silence decides nothing: an unanswered decision is asked about before anything rests on it.
- The video walks the story: each screen named first, then a zoom and a yellow mark on the line being spoken, a
  pause after each slide, a chapter per slide. "At 1:40" in your notes finds its slide.
- Typed notes, a pasted transcript or a recording become one table, `review-comments.md`: a row for each slide
  mentioned, and a General row for the rest.

## What it doesn't

- Commenting on the page itself needs Claude's Artifacts connector, and is untried. The tried route is a page you
  open from disk and answer in the conversation.
- The video is macOS only and needs several gigabytes of tools. Without them you get the page, and no video.
- A voice note becomes text with whisper.cpp and its model (about 550 MB) on your machine. A pasted transcript
  works like typed notes.
- It takes screenshots with whatever runs your product; it brings no tool of its own for that.

Needs Python 3.9 and a Chromium browser for the page; see [what each piece needs](requirements.md).
The full text is in [`skills/deck/`](../skills/deck/SKILL.md).
