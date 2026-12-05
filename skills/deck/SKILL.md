---
name: deck
description: A review deck the owner comments on, slide by slide, with a narrated video of it, so they can understand a piece of work and decide from the deck alone; and reading their comments, notes or voice note back. Use on "make a review deck", "show me this in slides", "something I can comment on", "narrate it", "make the video", "read my comments on the deck", "here are my notes on the deck", "here is a voice note about the deck". For finished work use `deck-demo`, for a batch of tickets before building `deck-groom`, for a design `deck-design`; each loads this.
---

# Deck

**A deck is how an agent shows its work to the person who decides**, the owner: a page of numbered slides they
comment on, and a narrated video of it. It is made so they can understand and decide from the deck alone, without
having followed the work, often days later. A deck they have to decode has failed, even when every fact in it is
right.

**Every slide has a number and every picture or point a letter** (`14`, `14b`), so a comment, a typed line or a
sentence in a voice note lands on one spot. Numbers freeze at the first publish, and after that no number moves or
is given again: a slide added after 14 becomes `14.1`, and one added later before it `14.2`.

**Pick the purpose first**; it sets the order, what each item carries and what comes back. `deck-demo`: finished
work. `deck-groom`: a batch of tickets before any of it is built. `deck-design`: a design or architecture. The
four skill folders travel together, and each of those three loads this one. None fits: this file alone.

## What a deck asks of you

- **It holds one piece of work, and only that.** Other work, even as an "out of scope" list, is something the owner
  can't act on here, and it costs them the effort of working out why it is there.
- **They see what they are choosing between**: today and the alternative, each as a picture, and the screens it
  changes. Leaving something for later is a choice too, and shows its cost: what the person using the product
  lives with meanwhile. A choice told in half a sentence, or a rule in a table with no picture, can't be decided
  from the deck. When they say they already have the context, a picture and two lines.
- **The concept before its picture.** Say what is proposed, in the product's terms and as yours ("I propose a new
  idea, X, which…"), and what it does for the person using it, before a mock asks them to judge it; otherwise
  the mock is judged on its looks and the idea goes unexamined.
- **Each section says why we are there**, then the content, then what it means for the decision. Without the why,
  the reader can't tell what to look at.
- **Options only where they are real.** Where the story makes the answer plain, say it; where there were
  alternatives, weigh them where they come up.
- **Every line says what it is**, *Done*, *Proposed*, *Question* with its options, or *Recommend*, and a slide's
  title states its finding, not its topic. The reader should never have to guess whether something is built.
- **A claim that decides between options carries a source they can open**: the doc, the issue, the line of code,
  or the script you ran, saved in the deck folder. Otherwise they decide on your word, or stop to check it themselves.
- **Show the end state.** When changes build on one another, show the screens and the design as they are with all
  of them applied, not as they were partway: a middle state never ships, and comments on it may already be moot.
- **People in it are the product's users** as its docs describe them (the project file's *Who it is for*), by the
  names those docs give, with a reminder of who they are after a gap.
- **Size and length follow the content.** Split only where the subject really changes: one long deck on one
  subject beats two that split it. Each deck stands alone.

## No assumed yes

Only the owner's comment on a point, an answer they gave in conversation, or their own "everything else is fine"
decides it. Silence decides nothing: a slide they didn't comment on may be one they didn't reach. So the last slide
lists every decision with your recommendation, and whatever is still open afterwards is asked
([reading-back.md](reading-back.md)). Nothing is built on a guess about what they wanted.

## The words, for a cold reader

- **Whole sentences, not telegraph.** Not *"Uneven split. Shares, live total."* but *"When one housemate was away
  for part of a shared cost, you can now split it by shares, and Tally shows each share in dollars as you type."*
- **No labels from your own thinking.** A name you coined while working means nothing to them until a slide has
  shown what earns it. Where in the product, in its users' words, comes before any class or service.
- **The steps, not only the conclusion**: the situation, what the person does, what happens. *"Today…"*,
  *"After this…"*.
- **One thing, one name**, and the product's own name for it. Words from the code read as plain English and pass
  unnoticed while meaning something else. Wording the product shows on screen is quoted exactly.

## Before it goes out: the fresh reader

**Start a sub-agent that has seen none of the work** and give it only the deck: `deck.json` and the pictures, or
the built page. Give it what the owner already knows, so it doesn't flag that: the product's vocabulary and who it
is for, from the docs, and the previous deck if there was one. Ask it to:

1. List every term it couldn't place, every thing the deck calls by two names, every number, name or date that
   differs between two pictures or a picture and its text, and every line about how the work was made.
2. List every slide it couldn't decide from, and why.
3. State back, a sentence each: what is proposed, each new concept and what it does for the person using the
   product, and for each decision what the owner would be choosing between.

Where its account differs from what you meant, that is a finding: fix the deck, and after a large fix, ask a new fresh
reader. A fix says more about what the product does, never how the work was made (who reviewed it, what was checked):
that is already in what the owner sees, and only what is still open is theirs to read. You can't do this check
yourself, because you read your own deck with everything you know filled in. The video's script gets the same cold
read before its first render ([video.md](video.md)).

## Making it

**The deck folder**: where a calling skill names one (`coordinate` gives a grooming deck `deck-batch-<n>/` in its
work's folder), else where the project file's *Decks* says (`.yare/project.md`), else
`<work folder>/<YYYY-MM-DD>-<topic>/deck/`, the work folder being *Work folder* or `.yare/work/`.

**Scratch** (drawing scripts, contact sheets, checkouts, notes to split, a check you ran while reading back) goes
in `<deck>/scratch/`, added to the deck folder's `.gitignore`, never in a system temporary folder (the scripts'
own short-lived files, removed as they finish, are the exception), and is removed
when the review closes, after the last round, not when the page goes out. What a later round needs is kept in the
deck folder: the script that takes the screenshots, so they are retaken the same way, and a run a slide cites.

**Scripts do the mechanical work and you write the words.** Write `deck.py` and `story.py` in one or two passes
each, never `deck.json` or `story.json` by hand. Drawings go to sub-agents ([visuals.md](visuals.md)), which keeps
the many small tries of drawing out of your context. [scripts.md](scripts.md) has every script, field and option.
`deck.py` and `story.py` begin with `import sys; sys.path.insert(0, '${CLAUDE_SKILL_DIR}')`.

```bash
# drawings: sub-agents write <deck>/mock/<id>.html (visuals.md); render and look at every sheet
python3 "${CLAUDE_SKILL_DIR}/mocks.py" <deck> --sheet <deck>/scratch/sheets
# words: write <deck>/deck.py (deck-demo: scaffold.py writes a first deck.py from screenshots)
python3 <deck>/deck.py
python3 "${CLAUDE_SKILL_DIR}/build.py" <deck>              # drafts, and what the fresh reader reads
python3 "${CLAUDE_SKILL_DIR}/build.py" <deck> --freeze     # once, when the page first goes out; numbers hold after
```

**The page goes out first; the video follows only if the owner wants one.** A video costs a storyboard, its cold
read and minutes of rendering, so ask in a line when you send the page, unless they already said, in their request
or the project file's *Decks*. It is macOS only and needs the tools `scripts.md` lists (uv, ffmpeg, a Chromium
browser, the Swift compiler, the Kokoro speech model); without them, say the deck has no video, so they don't look
for one. Then write `<deck>/story.py` ([video.md](video.md)), give it its cold read, and:

```bash
python3 <deck>/story.py
uv run "${CLAUDE_SKILL_DIR}/video.py" <deck> --check     # builds the text finder once; renders nothing
uv run "${CLAUDE_SKILL_DIR}/video.py" <deck>
```

Once it is made, add `video='review.mp4'` to `Deck(...)` in `deck.py`, rerun it and `build.py`: the page then shows
the video as a player under its title and publishes it beside the page, so the owner has one thing to open, not
two.

## Publishing, and where comments come from

`build.py` writes `<deck>/publish/index.html` and its pictures; its last line lists the files to publish. The page
loads its fonts from Google Fonts, so opening a deck makes a request to Google; it falls back to system fonts
offline.

- **With Claude's Artifacts:** publish every file the list names, at its listed path, and record the artifact's id
  with `build.py <deck> --published <id>`, so a later round republishes the same page. The owner comments on any
  slide or item in place. Tell them where it is and to say when they are done, not to send each comment.
- **Without them:** build with `Deck(answer='message')`, so the page says it takes no comments (true of a local file
  and of a page on a plain web server alike), and say in one line that it is not published because Artifacts
  aren't available here, with its path. Comments come back in the
  conversation, as typed notes or a voice note the bundled transcriber turns into text, each by slide number.

Whatever the page or an opening slide says about answering must be true of how this deck was delivered. Then
[reading-back.md](reading-back.md).

## Beside this file

[visuals.md](visuals.md) (which picture, briefing drawing agents), [STYLE.md](STYLE.md) (what the drawing agents
read), [video.md](video.md), [reading-back.md](reading-back.md), [scripts.md](scripts.md) (every script and option).
