# coordinate

Hand one stream of work, such as a milestone or a batch of tickets, to a coordinating session. It settles the open
choices with you, has builders make the changes, gets each change reviewed, and hands the changes back in the order
to read them.

<img src="media/coordinate.svg" width="560" alt="A diagram of one stream of work on the Tally project. The person types /yare:coordinate. The coordinator brings three open choices and the person settles each, then says go. Three builders appear under the coordinator, one ticket each, and build their changes. Each change gets a review, and every finding gets an answer; one finding becomes a choice for the person. The builders finish, and the changes go back to the person as a list in the order to read them, with the one choice that needs them. Nothing is merged.">

## When it's useful

- You have a handful of tickets and would rather decide what they should do once than watch each one being built.
- Several changes have to land in a certain order, and you want them ready to read and merge one after another.
- A stream you started earlier needs picking up in a fresh session.

## Try it

```
/yare:coordinate the open tickets in tickets/
```

```
/yare:coordinate the tickets labelled "settle up"
```

```
/yare:coordinate pick up the stream on the open tickets
```

## What it does

- It reads the tickets and the code first, then brings a batch, an order and the open choices, one question at a time.
- Once you say go, builder sub-agents build every ticket to the end, each on its own branch and worktree.
- Every change gets an independent review. The builder answers each finding, and the coordinator reads the answers.
- It hands the changes back in the order to read them, and keeps a journal a fresh session can carry on from.

## What it doesn't

- It runs one stream, and isn't meant for a single small fix.
- Merging, publishing, speaking for the project, spending and anything that can't be undone stay yours, each asked for on its own.
- A change you asked to see first comes back as a choice, unbuilt. A defect found on the way becomes a ticket and a change of its own, outside the batch.
- It starts only when typed.

Needs git and sub-agents, and `gh` if your tickets are GitHub issues; reviews use [`review`](review.md) when it is installed, and a fresh sub-agent when it isn't. See [requirements](requirements.md).
The full text is in [`skills/coordinate/`](../skills/coordinate/SKILL.md).
