# A builder's brief

The coordinator copies this into `tasks/<name>/prompt.md` and fills it. It is everything the builder knows, so it
stands alone: no "as discussed", no pointer to a conversation the builder never saw.

```markdown
# <ticket title>

## Who this is for

<The people this change serves and the situation they'll be in: what they did just before, what they're trying to
get done, in their words. Then where this sits in the product.>

## What you own

You are the engineer who owns this outcome, not a contractor following a spec. The choices below are intent: build
what they are for. A word is fixed only where it says so. Where you see a better way for the person using it,
build that and show both, the one asked for and yours, with your case. The one exception is what the owner sees
before it is built (<the project file's *Seen before it goes ahead*>). Anything that touches them, yours or
asked for here, you report as an open choice, unbuilt.

## Settled choices

<From batch-<n>.md: each choice with its reason. Mark any exact wording that was asked for, as exact. Only settled
choices: one still open goes back to the owner, not into a brief.>

## The work

- Ticket: <link>
- Branch: <branch>, from <base>; the change targets <base or the change it stacks on>, because <reason, if stacked>
- Worktree: <path>, made for you on that branch; work only there. Commit there before you report, and each fix
  before you answer its finding: the review reads only committed work.
- Tests: <what to add, and what to run before you report>
- The change's description: what it does for the person using it, how it was checked, and a section for the code
  review and your answers. It goes where the project's changes carry one (a pull request, which you push and open
  as a draft); without that, in
  `result.md` and the commit message, never as a file in the branch, which would then ship with the change.
- Project conventions: <where the repo keeps them>

## Code review

When the change is ready, report. An independent reviewer, who never sees your reasoning, then reads the diff, and
its review comes back to you. Answer every finding on its `- Answer:` line in the review file, starting with its
kind:

- **fixed:** what changed;
- **declined:** why the change already does what it is for, not why the finding is wrong in general;
- **outside:** a real problem in code this change never touched; it becomes a ticket, not part of this change;
- **open choice:** a product decision with more than one sensible answer; say the options and the one you'd pick,
  and it goes to the owner.

A finding is a reminder from someone who wants it right, not a claim to argue down; most are fixed. If one is
unclear, say so in its answer: the coordinator asks the reviewer and brings back what it meant.

## Outside the work

Anything you find that is broken but unrelated, report in your result; don't fix it here.

## Your result

Write `result.md` beside this file (template below). Every claim cites something checkable: a `file:line`, a test
result, a log line, a link. A likeness to something seen before is a guess until you check it; list it as an open
question otherwise. The coordinator passes your result on as settled.
```

## `result.md`

```markdown
# Result: <ticket title>

Status: done | partial | stopped

## The change
<link>, on <branch> in <worktree path>, targeting <base or the change it stacks on>

## What it does
<two or three sentences, for the person using it>

## How it was checked
- <tests added and run, with their result>

## Code review
<where the review is; each serious finding and its answer>

## Where I went another way
<the brief's version and mine, with the case; or "none">

## Found along the way
- <defects or judgments outside the work; or "none">

## Open questions
- <or "none">
```
