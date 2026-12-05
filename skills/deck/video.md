# The video

**The video tells the story a presenter would**, so the owner can follow the whole piece of work from it alone,
then comment on the page. It is not the slides read aloud, and it never sends them off to read a slide or a file:
what a slide shows, the video walks through, and what the narration proposes is on a slide, where they can comment
on it.

**Length follows the content, and it never rushes.** A short video they have to pause and rewind costs more than a
longer one they can follow. Each new section is named aloud, with why we are there.

**Write from the ideas, not the slides.** First list what each slide holds (every concept, rule, choice, number and
name), then give each idea its own beats, as many as it takes to follow from the narration alone. Written slide by
slide, a narration skips most of what a dense slide holds. A dense slide runs long and a light one short; an idea
not worth saying aloud comes off the slide.

**Say what we are looking at before making the point.** "This is the Add expense dialog; you open it from the
expense list" comes before "and the split was always equal". A point made over a picture nobody has placed is lost.

**It tells the result, never how the deck was made.** What a check or a review found and fixed is already in what
they see, and no video or slide counts it. Only what is still open is spoken, as an unknown or a decision.

## The shape

The purpose skill gives the story's order. Every video opens on its title (the first frame, and the thumbnail),
then a short list of what is coming, and ends on the decisions, each lit as it is spoken, and where to answer them.
[`example-story.py`](example-story.py) beside this file is a whole one to copy from: a demo of two changes to
Tally, an expense-splitting app.

## A beat is one shot and one or two sentences

Written in `<deck>/story.py` with `storygen.py`, whose opening comment lists every field.

- **A screen is introduced** with what it is for and how you get there, the menu or key said aloud and shown as a
  `caption`.
- **Whole screen first, then zoom** on the part being talked about, with a `mark` on the exact line. Aim zooms and
  marks at a longer text where you can: short words are the ones the text finder misreads.
- **Before, then After.** The Before alone with its problem, then the pair, zoomed together on each detail
  (`zoom`, or `zooms=[a, b]` where the two differ).
- **Text on screen is labels, not paragraphs**: a key, a menu path, a short list.
- The slide number on each beat matches the deck, so chapters and comments line up. A pause inviting a comment
  follows each slide; `nopause=True` skips one.

## The voice

Kokoro, a speech model that runs on the machine, `af_heart` at 1.2× by default. A colleague presenting: plain and
warm, no exclamations. Write for the ear: "version one point two", numbers in words where the voice would stumble,
no slide numbers read aloud.

## The words before the render, the framing after

A render takes minutes and loads the machine, so everything that can be checked without one is checked first.

1. **A cold read of the script before the first render.** A fresh sub-agent gets only the spoken lines
   (`story.json`'s `say` fields, in order) and the pictures each beat shows, since the video has to stand alone.
   It does what the deck's fresh reader does (`SKILL.md`): terms it can't place, a thing with two names, and a
   sentence each on what is proposed and what each decision chooses between, and every line about how the work or
   its review was made, which the narration never speaks. A second pass, given the deck's
   words too, lists each idea a slide holds that the narration never speaks.
2. **`video.py <deck> --check` before every render.** It renders nothing (it does build the text finder once, into
   the cache) and finds every problem at once: missing tools, pictures, zoom
   and mark texts it can't find (with the closest text it did read), boxes outside their picture, a picture
   retaken since a pixel box was written for it. Fix them all, then render.
3. **After the render, the framing.** Look at every sheet, `<work>/stills/sheet-<k>.jpg` (four stills at 960 px),
   beside `stills.md`'s spoken lines; a smaller tiling hides a cut header. The check catches cut text lines and
   marks past an edge: a line the zoom is about, cut at the frame's side, stops the render, and other cut lines
   are one note a picture (a panel zoom ignores what is behind it, such as a dimmed backdrop). Only your eye catches a cut through something that isn't text (a header bar, a card's
   border), a mark on the wrong one of two equal texts, and a shot that doesn't show what its sentence is about.
   Re-render only for what is wrong there. A wide drawing seldom gains from a zoom (it is already near the frame's
   width, so the check turns the zoom into a mark); a mark, or a drawing of just that part, serves it better.

The video is written to `<deck>/review.mp4`. If the project file's *Decks* names another place for videos, pass it
with `--copy-to`. Add `video='review.mp4'` to `Deck(...)` and rebuild the page, so it shows the video as a player under its
title, with `review.jpg`, the first shot, as its poster (`SKILL.md`).
