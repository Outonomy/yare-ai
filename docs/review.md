# review

Have a change, or a design before it is built, read by a separate session that checks it against what it was for.

<img src="media/review.svg" width="560" alt="A diagram of a code review on the Tally project. The person's session built a change; a separate, read-only reviewer session gets the commits and the request, not the builder's reasoning, and writes a review file: a Blocker, shares that don't add up to the total; an open choice, who pays the odd cent; and a finding that a payer who isn't ticked owes nothing back. The builder answers each: the Blocker fixed with a test, the open choice brought to the person with a pick, the third declined because the project's decisions ask for exactly that. The person keeps today's rule and agrees with the decline. The reviewer checks the Blocker's fix again: it holds.">

## When it's useful

- A change is committed and you want a second reader before you merge it.
- You've written a design and want its gaps found while fixing them costs an edit, not a rebuild.
- A review came back and you want each finding worked through, not argued away.

## Try it

```
/yare:review the settle-up-rounding branch before I merge it into main
```

```
Review the design in docs/design/recurring-expenses.md before I build anything. It's for the recurring expenses ticket.
```

```
Answer the review, then ask the reviewer whether the Blocker's fix holds.
```

## What it does

- A separate Claude Code session reads the committed change with read-only tools. It gets the ticket or request, not the builder's reasoning.
- Each review says first what it checked against, then lists findings by severity.
- Every finding gets an answer: fixed, declined with a reason, outside the change, or a choice for you. Someone other than the builder reads the declines.
- A fix to a Blocker goes back to the same reviewer for one more look.

## What it doesn't

- It reads, it doesn't run: a flaky test or a race is out of its reach.
- It refuses to review uncommitted work, since it would pass edits it never saw.
- It takes minutes, in the background, and tends to rate findings as more serious than they are: read severity as an order, not a verdict.
- Where the separate session can't sign in (a token in the environment, as in CI), it falls back to a sub-agent, which is less independent.

Needs a recent `claude` CLI, Python 3 and git; see [requirements](requirements.md).
The full text is in [`skills/review/`](../skills/review/SKILL.md).
