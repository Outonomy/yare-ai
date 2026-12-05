# learn

Teach the agent a process step by step, and it is written down as a skill or a doc in your project, with the reason
for each step.

<img src="media/learn.svg" width="560" alt="The person types /yare:learn. Above, the person teaches the agent how Tally adds a new kind of expense split, a short exchange at a time: the leftover cent goes to the payer, the agent asks why, and the person gives the reason. Below, a draft file fills in with each rule and its reason. In the recap the agent finds that no step covers the screen, and the person adds it. The person says to write it up, confirms it as a skill named add-split-kind, and the draft becomes the project's skill file, with one case noted as not yet covered.">

## When it's useful

- You keep explaining the same process to new sessions: a release, a migration, adding a new kind of something.
- The why and the exceptions matter more than the steps, so a list written in one go would miss them.

## Try it

```
/yare:learn let me teach you how we add a new kind of expense split.
```

```
I'll show you how we cut a release. Walk through it with me and write it down as a skill.
```

```
That's how it's done. Write it up.
```

## What it does

- Frames it first: what the process is for, what starts it, and whether today's example is done for real or only walked through.
- Asks one or two questions a turn: why this step, when it differs, what goes wrong.
- Keeps a draft as it goes, then recaps from the top and asks about what you left out.
- Confirms the form and name, then writes a skill, a doc or a few lines in `CLAUDE.md`, with each reason inline and
  a *Not yet covered* list.

## What it doesn't

- It doesn't fill gaps from the code or the web: you are the source, and the code only sharpens its questions.
- It doesn't keep the result in its memory, only in a file you can read, review and share.
- It doesn't start using the new skill when it is done; it stops and waits.

Needs git; see [requirements](requirements.md). [improve](improve.md) may suggest a learning session when a
conversation walked through a process worth keeping. The full text is in [`skills/learn/`](../skills/learn/SKILL.md).
