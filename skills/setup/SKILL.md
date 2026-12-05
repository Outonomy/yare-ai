---
name: setup
description: Get a project ready for the Yare AI skills. Reads the repository first, proposes what it found, asks only for what it couldn't find, writes .yare/project.md, and offers to install the tools the installed pieces need. Started only by its command (`/yare:setup`, or a single piece's own prefix), and run again to update.
argument-hint: "[a piece to set up for, e.g. deck]"
disable-model-invocation: true
---

# Setup

Get this project ready for the set with as little of the person's time as it takes. The other skills read
`.yare/project.md` for the facts they would otherwise ask about every time: who the product is for, where
tickets live, how a change reaches the base branch, what the owner wants to see before work goes ahead. None of
them needs this file to work; it saves asking.

Two rules shape the whole thing:

- **Read first, ask last.** Most of what the file holds is already in the repository. A questionnaire of every
  heading spends the person's time on facts you could have read, and their quick answers, given to get through it,
  harden into rules nobody judged.
- **What you inferred is shown as inferred.** Other skills will hold work to whatever this file says: a reviewer
  checks a change against it, a coordinator stops for what it lists. A guess saved as a fact becomes a rule. So
  everything you worked out from the code, rather than found written down, is confirmed by the person before it is
  saved.

## 1. Which pieces are here

Don't go by your own list of skills: `coordinate`, `hi`, `bye` and `setup` start only when typed, so they never
appear in it even when installed. Go by the command that started this skill:

- `/yare:setup`: the whole set is installed, hooks included.
- `/yare-<piece>:setup`: only that piece, without hooks. `yare-deck` is the four deck skills,
  `yare-improve` is `improve` and `learn`; `review` and `coordinate` are themselves. The folder this skill
  sits in holds every skill of the set either way, so listing it tells you nothing here.
- A command with no prefix: the skills were copied by hand, and the skill folders beside this one
  (`ls "${CLAUDE_SKILL_DIR}/.."`) are the ones copied. The hooks are on only if a settings file names
  `stale-skill.sh`, `away.sh` or `compact.sh`.

Say in one line, at the start of your first message, what you found installed and from what ("the whole set,
hooks included, from `/yare:setup`"), so a wrong reading is caught before it shapes the rest. Only ask about
and check for what those pieces use (table at the end). If the person named a piece (`$ARGUMENTS`),
set up for that one.

## 2. Read the repository

Before asking anything, find out:

- **The remote and the tracker**: `git remote -v`; whether issues live on the host (for GitHub, `gh issue list`
  works if `gh` is signed in), or a link to another tracker in the README, the contributing guide or the
  instructions file.
- **The base branch and how changes reach it**: the remote's default branch, recent merges in `git log` (pull
  requests, direct pushes, squash), branch protection where you can see it, a release branch.
- **Instructions and docs**: `CLAUDE.md`, `AGENTS.md` or similar, the README, `docs/`, a contributing guide.
- **Where decisions are written**: decision records, a design or architecture folder, a changelog, the docs.
- **Tests**: the command that runs them locally (a package script, a Makefile, CI config), for *Decisions and
  docs*: a builder is told what to run before it reports.
- **Who the product is for**: the README's opening, the docs, the site copy in the repository.
- **The look**, only if the deck is here, because its drawings of the product's screens should look like the
  product and use the same example data throughout: take it from the product itself where you can (colour and
  font variables in the theme or stylesheet, design tokens, the screenshots in its docs, names and amounts in its
  fixtures or seed data), and ask only for what isn't there. A product with no screens may need none.
- **An existing `.yare/project.md`**: on a second run, this is what you update (step 5).

If the folder isn't a git repository, say so: `coordinate` and `review` need one, and what reads history is
skipped. Note for each fact where it came from: **found** (written down: a file and the line) or **inferred** (worked out
from code, history or config).

## 3. Propose, then ask for what's missing

Show what you found in one short message, the headings below with their proposed text, each inferred item marked
as inferred with what it rests on ("inferred from the last 30 merges: changes arrive as squashed pull requests").
Ask the person to correct or confirm. Then ask, one at a time, only for what you couldn't find and an installed
piece needs. A heading nothing needs is left out rather than asked about.

## 4. What the owner sees first, and what is never the agent's call

The owner is whoever decides what the product does; usually the person running setup.

This is the one heading always worth asking about, because it can't be read from the code and every piece that
works on its own leans on it. Offer defaults and let the person change them:

- **Seen before it goes ahead**: a batch of work before it is built, and any product choice with more than one
  sensible answer.
- **Never the agent's call**, each asked for on its own, whatever a general go-ahead seemed to cover: merging into
  the base branch; publishing, releasing or deploying; sending anything to people outside the project; spending
  money; accepting terms or opening accounts; anything that can't be undone (deleting data or branches, rewriting
  shared history).

Ask what they would add or remove, and save their answer as they gave it.

## 5. Write `.yare/project.md`

Short Markdown, one `##` heading for each fact that has content, in this order and with exactly these names, since
the other skills look them up by name:

```markdown
# <project name>

## Who it is for
<a sentence, or a pointer to the document that says it>

## Tracker
<where tickets live, and how to list and open one: a command or a link>

## Branches
<the base branch, and how a change reaches it>

## Decisions and docs
<where the project keeps what has been decided, and its conventions: paths; how the tests are run>

## Work folder
`.yare/work/`

## Decks
<where a deck and its video are written; inside the work folder unless they say otherwise>

## Look
<the product's colours, fonts and example data for drawings>

## Seen before it goes ahead
<what the owner sees and agrees before work starts; what is never the agent's call>
```

- Write *Work folder* as a path in backticks: the compaction hook reads the first such path under that heading.
  Leave the default unless the person wants another place.
- **Run again, update; never overwrite.** Read the existing file first. Add headings that are new; for a heading
  that exists, keep the person's text and show any change you'd make to it, as a change they approve. Never drop
  something they wrote because the repository now suggests otherwise: say what you see and ask.
- **Whether to commit it** is the project's call. Recommend committing `project.md`, so teammates and their agents
  read the same facts, and ask whether the work folder should be committed or kept out of git; it holds journals,
  briefs and reviews, which some teams keep and some don't. To keep it out, add it to `.gitignore` if they will
  commit that change, else to `.git/info/exclude`, which needs no commit. A file setup writes and leaves
  uncommitted can block other work: the review launcher won't review a checkout with uncommitted changes outside
  `.yare/`.

## 6. Check the machine

Run the check beside this file, limited to the pieces that are here (`deck`, `review`, `coordinate`, `improve`,
`learn`, `hooks`; `talk` needs nothing):

```bash
python3 "${CLAUDE_SKILL_DIR}/check.py" --for deck,review
```

It changes nothing. For each missing tool it prints what it is, roughly how big, what it is for, and the command
that installs it on this system. A tool installed where this shell's PATH doesn't reach is reported as such, with
what puts it on PATH for good: a line for the shell's startup file, read by the next session, and until then the
folder put before each command, since an `export` lasts only one of an agent's commands. Offer that, not an install.
Off macOS it leaves out the video's tools, since the video runs only on macOS; say the deck will have no video and
skip the video test below.

**Installing is offered, never done silently.** For each missing tool, in one line: what it is, its size, what the
person gets from it ("ffmpeg, a few hundred MB: crops pictures and encodes the deck's video"). Then ask, and run
the install only after their yes for that tool. A tool that needs an administrator password, or a download of
gigabytes, gets said so before the yes. If an install fails, show the error's last lines and move on; don't try
another way to install without asking.

**Declining is fine.** Say what still works without it: without the video tools, a deck is still made and
commented on, only without a video; without `gh`, tickets are read from a file or a link; without the transcriber,
the person types their notes instead of recording them.

**Offer a test of the video** once its tools are in place, because a missing piece otherwise shows up only when the
first real deck is due. The deck skill carries a small example (an invented expense-splitting app) that uses every
tool the video does. Say that it takes a few minutes the first time (uv fetches the video's packages, about 100 MB,
and the text finder is compiled once), a minute or two after that, and that it loads the machine while it renders.
On a yes, run it in a temporary folder, with `<deck>` standing for the `deck` skill's own folder (beside this one
when the set is installed as a plugin: `${CLAUDE_SKILL_DIR}/../deck`):

```bash
t=$(mktemp -d)
python3 "<deck>/example-pictures.py" "$t" && python3 "<deck>/mocks.py" "$t"
cp "<deck>/example-story.py" "$t/story.py" && DECK_SKILL_DIR="<deck>" python3 "$t/story.py"
uv run "<deck>/video.py" "$t" --check && uv run "<deck>/video.py" "$t"
```

It ends with `$t/review.mp4`, about two minutes long; offer to open it, and remove the folder afterwards. If the
check reports a problem, it names the tool or the step: fix that one and run it again.

## 7. Say what they can do now

End with a few lines: for every installed skill, what it is for and its full command, written out each time with
the prefix this skill was started under (`/yare:deck-demo`, `/yare-review:review`; no prefix for copied
skills). Where a skill also starts from words, give one phrase after its command ("or say: let's talk this
through"); `coordinate`, `hi`, `bye` and `setup` start only from the command. Then what is left: a tool they
declined, a heading to fill in later, and any file setup wrote that is still uncommitted, by name.

## What each piece uses

| Piece | Headings it reads | On the machine |
|---|---|---|
| `coordinate` | *Seen before it goes ahead*, *Who it is for*, *Tracker*, *Branches*, *Decisions and docs*, *Work folder* | git with worktrees; the tracker's tool (`gh` for GitHub) |
| `review` | *Decisions and docs*, *Seen before it goes ahead*, *Tracker*, *Branches*, *Work folder* | a recent `claude` CLI, Python 3.8+, git; `gh` optional |
| `talk` | none | nothing |
| `improve` | *Decisions and docs*, *Tracker* | git |
| `learn` | *Decisions and docs*, *Work folder* | git |
| `hi`, `bye` | *Seen before it goes ahead*, *Work folder* (the journal) | nothing |
| the hooks | *Work folder* (the compaction hook finds the journal there) | bash and Python 3 |
| the deck (`deck`, `deck-demo`, `deck-groom`, `deck-design`) | *Decks*, *Look*, *Who it is for*, *Work folder*; *Decisions and docs* (`deck-design`), *Seen before it goes ahead* (reading comments back) | Python 3.9+ and a Chromium browser for the page and its drawings; for the video, macOS, uv, ffmpeg, the Swift compiler and the Kokoro speech model; for voice notes, whisper.cpp and a model; Claude's Artifacts to comment in place |
