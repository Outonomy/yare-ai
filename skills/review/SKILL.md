---
name: review
description: An independent review of a change, or of a design before it is built, by a separate read-only session that checks it against what it was for, followed by an answer to every finding. Use when a change is ready to hand over or merge, when a design or architecture document is written and nothing is built yet, when acting on a review's findings, or on "review this before I merge", "get a second pair of eyes on this", "review the design doc", "check this against the ticket", "answer the review".
argument-hint: "[code | design <doc> | ask | gate]"
---

# Review

**Whoever built it doesn't review it.** A builder's own reasoning hides what a fresh reader sees at once: the case
it made for each choice reads as settled, and the gap it never thought of stays unthought. So a review runs as a
separate session that has not seen the builder's conversation.

**Fresh to the change, not to the project.** The reviewer reads what a teammate would know: the repository's
instructions file, its docs, the decisions it has written down. A reviewer who knows nothing about the project
raises what any teammate already knows and buries the findings that matter. Independence means not having the
builder's case for the change; it does not mean knowing nothing.

What this adds to a plain diff review: the change is checked against **what it was for** (the ticket or request, and
the project's own decisions and conventions), a **design** can be reviewed before any code exists, **every finding
gets an answer**, and a **fix that matters is looked at again** by the same reviewer.

## What the reviewer checks against

Only what the project has written down:

- the ticket or request the work answers;
- what has been settled with the owner and isn't in the project's docs yet (grooming notes, a batch's decisions),
  passed with `--agreed <file>`. Without it, a change that follows an agreed decision reads as work nobody asked for.
  Pass the record as it was agreed, not a list written for the review (below);
- `.yare/project.md`, if it exists, and the places its *Decisions and docs* section names. The reviewer can reach
  only the checkout, so for a second worktree without the file the launcher passes along the main checkout's;
- the repository's instructions file (CLAUDE.md, AGENTS.md or similar) and its docs.

Every review starts with a *Checked against* line naming what it had. Where there is none of these, that line says
so, and the review covers correctness and soundness only. It doesn't pretend to judge intent it can't see. If the
work has no ticket, write the request down in a few lines and pass it: that is the cheapest way to give the review its
most useful check.

Point the reviewer at where the project keeps its decisions; don't write it a list of what to protect. A list made
for the review reads as a fence, and the reviewer stops questioning what fails behind it.

## The two reviews

| Review | When | The reviewer has |
|---|---|---|
| **Code** | A change that is ready to hand over or merge | The checkout, the diff against its base, what it was for, the project's docs; read-only git |
| **Design** | An approach or architecture document, before anything is built | The document, the checkout it lands in, what it was for, the project's docs, and the web, to check what the design claims about other software |

A design review is the cheaper of the two: what it finds costs an edit to a document, where the same finding after
the build costs the build. The briefs are [code.md](code.md) and [design.md](design.md), beside this file.

## Running it

**Who starts it.** Whoever holds the finished change, from outside the builder's own reasoning. Working alone, you
start it yourself once the change is committed. Where a coordinator runs a stream of work with builder sub-agents (the
`coordinate` skill, if installed), the coordinator starts it when a builder reports, since a sub-agent usually
can't start sub-agents of its own; it sends the review file to the builder to answer, then reads the `gate`.

The launcher, `review.py` beside this file, starts a separate headless Claude Code session in the change's checkout.
The reviewer can read files, run git and the shell commands Claude Code itself treats as read-only (`cat`, `ls`,
`grep`), and for a design search the web; anything that writes, builds or runs tests is refused. The launcher sends
the brief with its slots filled and writes the review to a file. It needs a recent `claude` CLI (one that has
`--restricted`, which keeps the reviewer to the checkout and ignores settings that could widen its permissions),
Python 3.8 or later and git; `gh` only for `--pr` and `--ticket`. **The reviewer needs a sign-in it can reach**:
it is a separate process, so a session that signs in through a token in its own environment may start it signed
out. Claude Code signed in on the machine, or an API key in the environment, works; the launcher says plainly when
the reviewer is not signed in.

`${CLAUDE_SKILL_DIR}/review.py` is the launcher's path however this skill was installed: with the whole plugin,
alone, or copied. Another skill that runs it should load this one to get that path, not guess it from its own
folder.

```bash
# --context: the ticket, or the request in a few lines (or --ticket N | --pr N); --agreed: decisions settled with the owner
python3 "${CLAUDE_SKILL_DIR}/review.py" code <checkout> --context request.md [--agreed agreed.md]
python3 "${CLAUDE_SKILL_DIR}/review.py" design <checkout> <design.md> --context request.md [--agreed agreed.md]
python3 "${CLAUDE_SKILL_DIR}/review.py" ask <review.md> "<question>"   # a follow-up to the same reviewer
python3 "${CLAUDE_SKILL_DIR}/review.py" gate <review.md>               # the serious findings and their answers
```

- **What it was for.** `--context FILE` takes the ticket or request as text, from any tracker: open it the way the
  project file's *Tracker* section says and save it to a file. `--ticket N` reads a GitHub issue, and `--pr N` reads
  a pull request's base branch and the issues it closes.
- **The builder's description stays out by default**, because it is the builder's case for the change and the
  review is meant to be free of it. `--with-description` adds a pull request's description, labelled as a claim to
  check. Use it only when the description is the only place the intent is written.
- **The change must be committed**, and the review covers exactly the commits between the base and HEAD of
  `<checkout>`. Uncommitted work can't be reviewed: the reviewer reads the committed diff, so it would pass edits it
  never saw. The launcher stops when the checkout has uncommitted files or when there is nothing between the base
  and HEAD. Commit the change on its own branch; work committed straight onto the default branch is reviewed with
  `--base <the commit before it>`. To review a branch that isn't checked out, add a worktree for it
  (`git worktree add`) and remove it afterwards.
- **The base** is found without help: the pull request's base, else the remote's default branch, else a local
  `main` or `master`, with or without a remote. Pass `--base` only for something else: a base branch the project
  file's *Branches* section names that isn't the default, or **a change stacked on another**, reviewed with
  `--base <the branch it stacks on>`; otherwise the review covers both, and the upper change is never looked at on
  its own.
- **Model and effort**: `--model` and `--effort`; without them the reviewer runs as Claude Code is configured. To
  match your own session, pass its model.
- **Where it writes**: `review-code.md` or `review-design.md` in the current folder, or `--out`. Where the project
  has a folder for this piece of work (`<work folder>/<YYYY-MM-DD>-<topic>/`, under `.yare/work/` by default),
  write it there; under a coordinator, in the builder's task folder. Otherwise pass `--out` outside the checkout, so
  the review isn't committed with the change by accident. A file beside it, ending `.json`, holds the
  reviewer's session, for `ask`.
- **It takes minutes.** Start it in the background and carry on. A review that comes back empty or failed is
  reported as failed, never filled in by the builder. Read why before running it again: a sign-in or setup failure
  fails the same way twice, and the sub-agent below is the way on.
- `--dry-run` prints the command and the whole prompt without running anything.

## Without the launcher

Where the script can't run, start a fresh sub-agent with the Agent tool. Give it the brief from `code.md` or
`design.md` with the slots filled, the base to diff against or the design's path, and the ticket or request pasted
in, with any decisions settled with the owner. Give it nothing of your own reasoning: no summary of the change, no account of what you tried, no "I think this
part is fine". Tell it not to edit anything. Paste its reply, unchanged, into a review file and answer it as below. Paste every later reply too (a follow-up
or a re-check) at the end of the file under `## Follow-up, <date>`, quoted, as the launcher does: whichever way the
review ran, the file is the record of what the reviewer said.

What is weaker: you write the sub-agent's prompt, so your framing can leak into it, which the fixed brief exists to
prevent; it runs with your session's permissions, so read-only is a request rather than a limit; and a follow-up
to the same reviewer works only if your setup lets you continue a sub-agent. Otherwise, start a new one with the
review and the fix.

## Answering a review

The builder answers. **A finding is a reminder to someone who wants it right**, not a claim to argue down, and most
are fixed. An earlier decision or approval says what the work does; none of them is a reason to keep something that
fails the person using it.

Every finding gets its `- Answer:` line in the review file (the launcher adds an empty one), starting with its kind:

- **fixed:** what changed;
- **declined:** why the code or the design already does what it's for, not why the finding is wrong in general;
- **outside:** a real problem in code this change never touched. It becomes a ticket (under a coordinator, the
  coordinator files it), not part of this change;
- **open choice:** a product decision with more than one sensible answer. It goes to the owner with the options and
  a recommendation, and waits for their answer.

A fix that changes what the work does, rather than how well it does it, is an open choice too. Where the change is
of a kind the owner wants to see first (the project file's *Seen before it goes ahead*, or what they have said),
bring it to them before building it. Otherwise build the version you think is right and show it beside the one that
was asked for. Before answering, the builder may `ask` the reviewer what it meant.

**Who reads the answers.** Declines are where a review most often goes wrong: a builder can write a reasonable-
sounding reason for keeping almost anything. So someone other than the builder reads the serious findings and their
answers before the work is handed over. `gate` prints them: every Blocker and High, every open choice, every
decline and every finding still without an answer (it exits non-zero while any is unanswered). Where a coordinator
runs the stream of work (the `coordinate` skill, if installed), it reads them and accepts each answer or takes it to
the owner. Where there is none, the builder shows them to the owner.

## Looking again

A fix to a Blocker, to anything that could lose data or open a hole, to anything the owner wants to see first, or a
fix large enough to be a change of its own, is looked at again: a re-check of an important fix often finds it
incomplete. Ask the same reviewer:

```bash
python3 "${CLAUDE_SKILL_DIR}/review.py" ask review-code.md "Findings 1 and 4 are fixed. Do the fixes hold, and did they break anything?"
```

A re-check asks one thing: **did the fix do what the finding asked**, without breaking what it touches. It is not a
fresh review of everything, and it ends there. If a fix doesn't hold, fix it and ask once more; if it still doesn't,
take it to the owner rather than going round again. Anything else the reviewer notices comes back under *Noticed
besides*: a real problem goes to a ticket, and anything that would add a feature, a rule or a constraint goes to
the owner as a choice, not into the code or the design. Each round of "fix everything it noticed" grows the work
past what was asked for.

`ask` tells the reviewer when the checkout has moved or the design has been revised, so it reads the current text
instead of answering from memory. The reply is appended to the review file as a quoted follow-up; it never adds to
or changes the review's findings, so `gate` reads the same findings before and after. Record the outcome in the
finding's answer (`fixed: …; re-checked, holds`). For anything else, the answers stand without a second look.

## What a review can't do

- **It reads, it doesn't run.** A defect that only shows when the code runs (a flaky test, a script that fails in
  CI, a race) is outside its reach. Tests and running the thing still matter.
- **It grades high.** The brief asks for the lower of two severities, and reviewers still lean high. Read severity
  as a sort order, not a verdict.
- **It finds, it doesn't decide.** A product question it raises is the owner's, not the reviewer's and not the
  builder's.
- **The session variables are internal.** The launcher clears the environment variables that mark a process as
  running inside another Claude Code session, so the reviewer starts as its own session. Their names are internal
  to Claude Code and can change with a release; if a review ever behaves like a child of the builder's session,
  that list is the place to look.
