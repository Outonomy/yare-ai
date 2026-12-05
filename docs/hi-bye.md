# hi and bye

Type `/yare:bye` when you leave a session to work on its own, and `/yare:hi` when you come back to be caught up.

<img src="media/hi-bye.svg" width="560" alt="An agent chat. The agent asks a last question; the person answers, asks it to build all of the fixes they talked about, and types /yare:bye. The agent says what it is carrying on with and what it keeps for them. A clock runs from 12:31 to 15:06 while the fixes are logged, then the session waits; the clock runs on to 18:05 with nothing happening. The person types /yare:hi and gets a short catch-up: where it stands, the one decision that needs them with the agent's pick, and what comes next.">

## When it's useful

- The plan is agreed and you're leaving for a meeting or the afternoon: the session carries on past the first question.
- You come back hours later and don't remember where the session was.

## Try it

```
Now go build all of the fixes we talked about. /yare:bye
```

```
/yare:bye back after lunch. Fix the rounding on Settle up first, then the date on each row.
```

```
/yare:hi is the Settle up fix done?
```

At the start of a message, the command runs at once and the rest is what to carry on with. At the end, as its own
word, it asks Claude to start it.

## What it does

- `bye` first says what it is carrying on with and what it keeps for you, and why.
- Then it builds, tests and fixes to the end, and notes each small call it made with its reason.
- It keeps for you merging, spending, publishing, messages outside the project, accepting terms and deleting what can't be restored, each taken as far as it goes without doing it.
- `hi` checks the work, then gives you where it stands, the one thing that needs you, and the next step.

## What it doesn't

- `bye` keeps nothing running: the session works through its turn, then waits for you.
- Neither ends the session.
- Both start only when typed.

## The hooks

- **Away:** after 30 minutes away (by default), the session is told, and writes for someone coming back.
- **Changed skill:** when a skill the session is following changes on disk, it is told which files.
- **Compaction:** the summary is asked to keep decisions with their reasons, what is open and your corrections.
- They read Claude Code's transcript, whose format can change; when it does they go quiet.
- The away notice is unproven in a session left open.

Needs the whole set (not a single piece), and Python 3 and bash for the hooks; see [requirements](requirements.md).
The full text is in [`skills/bye/`](../skills/bye/SKILL.md), [`skills/hi/`](../skills/hi/SKILL.md) and [`hooks/`](../hooks/).
