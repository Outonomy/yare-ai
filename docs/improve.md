# improve

A retrospective on the conversation you just had: what slowed it down, a few proposals for the next session doing
similar work, and no change until you pick.

<img src="media/improve.svg" width="560" alt="A long session about Tally shrinks to a strip of messages, and the person types /yare:improve. Three spots in the session are marked 1, 2 and 3, and become three proposals: ask before choosing who pays the odd cent, which the agent had decided by itself, add a browser check to the skill, and file a ticket for the equal split's extra cent. A line says nothing changed yet. The person types: Do 2. Proposal 2 is outlined as picked, the other two dim, and the agent says the check is in the skill, added after reading its history, and 1 and 3 are left as they were.">

## When it's useful

- A long session took more back-and-forth than it should have, and the same kind of work comes up again.
- You corrected the agent, or explained a convention, and don't want to do it again next time.
- The work turned up problems in the code that were off its path and would otherwise be forgotten.

## Try it

```
/yare:improve
```

```
/yare:improve the long search for where amounts are formatted
```

```
Do 2. Leave the others.
```

## What it does

- Reads the whole conversation for what slowed it down, and the code it met for what is wrong or missing.
- Proposes a short numbered list, each with what, why and how: a skill, a line in `CLAUDE.md`, a doc, a ticket.
- Names its own mistakes plainly, since those are what the next session would repeat.
- Makes only the changes you pick; before changing a skill it reads the skill's history, so it doesn't undo what earlier changes were for.

## What it doesn't

- It changes nothing until you pick, and it doesn't go back to the conversation's task.
- It skips one-off friction, and may find nothing worth capturing; it says so.
- It sees only this conversation, and after a compaction only its summary.

Needs git; see [requirements](requirements.md). It reads `.yare/project.md`, if [setup](getting-started.md) wrote
one, for where docs and tickets go. The full text is in [`skills/improve/`](../skills/improve/SKILL.md).
