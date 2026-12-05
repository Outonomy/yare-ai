# Yare AI

"Yare" is a sailor's word: a yare boat is quick and easy to handle, and a yare crew is ready. We wanted our AI to
be yare, so we built this.

We built these skills at Outonomy for our own work with AI agents, and we use them ourselves. We're making them
available for anyone to use or adapt, as we build more and improve them.

They are skills for Claude Code that let you work with an agent the way you would with a colleague: it talks
things through with you, shows its work so you can decide, builds to the end once you've said go, and catches you up
when you come back.

<img src="docs/media/overview.svg" width="560" alt="An animation of one working day on Tally, a small expense-splitting app, in six cards: at 09:10, talk it through one question at a time (/yare:talk); at 10:30, settle the batch of tickets on numbered slides (/yare:deck-groom); at 11:15, the person types /yare:coordinate with their go, then /yare:bye as they leave, and merging stays theirs; builders make the three changes and each is reviewed, then the work waits for the person; at 15:30, /yare:hi and a short catch-up; at 15:45, a demo deck of what was built, with a narrated video (/yare:deck-demo). It ends on a timeline of the day.">

## The skills

| Skill | What it is |
|---|---|
| [**talk**](docs/talk.md) | Talk something through in short turns, one idea at a time, instead of reading a report. |
| [**hi** and **bye**](docs/hi-bye.md) | Leave a session working on its own; come back to a short catch-up. |
| [**review**](docs/review.md) | An independent review of a change or a design, with an answer to every finding. |
| [**deck**](docs/decks.md) | A page of numbered slides you comment on, with a narrated video on macOS. |
| &emsp;[deck-demo](docs/deck-demo.md) | Finished work and what changed on screen, to judge and decide on. |
| &emsp;[deck-groom](docs/deck-groom.md) | A batch of tickets, settled with you before any of it is built. |
| &emsp;[deck-design](docs/deck-design.md) | A design or an architecture, settled before code is written on it. |
| [**coordinate**](docs/coordinate.md) | A batch of tickets run to the end: choices settled with you, then builders and reviews. |
| [**improve**](docs/improve.md) | A retrospective on the conversation that proposes fixes and changes nothing until you pick. |
| [**learn**](docs/learn.md) | Teach a process step by step, and it is written down as a skill or doc. |

Every skill works on its own and says what to do when another isn't there.

## Install

In Claude Code:

```
/plugin marketplace add Outonomy/yare-ai
/plugin install yare@yare-ai
```

Then run `/yare:setup` in your project.

**Start here:** [getting started](docs/getting-started.md): install, set up, one piece, copying, or installing nothing.

What each piece needs, and what is still unproven: [requirements and limits](docs/requirements.md).

## Licence

MIT. See `LICENSE`.
