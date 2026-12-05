# Getting started

Install the set in Claude Code, then let `/yare:setup` read your project so the skills don't have to ask.

## Install

```
/plugin marketplace add Outonomy/yare-ai
/plugin install yare@yare-ai
```

Skills are then typed as `/yare:<skill>`. Setup, like `coordinate`, `hi` and `bye`, starts only when typed; the
others also start when you say what they are for ("let's talk this through", "review this before I merge").

## Set up your project

```
/yare:setup
```

<img src="media/setup.svg" width="560" alt="An agent chat. The person types /yare:setup. The agent says the whole set is installed and that it read the repository first, then proposes what it found: tickets are files in a folder, the tests run with node --test, and, marked as inferred, one branch per change that the person merges. It asks the person to correct anything that's off, and one question: what they want to see before work goes ahead. The person confirms it and answers: any change to how money is counted, and merging is always theirs. The agent saves the project file, says the voice-note tools are missing and offers to install them; the person declines, and the agent says what still works and what to try next.">

The same exchange, on Tally, a small app that splits expenses between housemates:

> **You:** `/yare:setup`
>
> **Agent:** The whole set is installed, hooks included. I read the repository first. Tickets are files in
> `tickets/`; the tests run with `node --test`; changes go on a branch of their own, which you merge (inferred from
> the merges in the history). Correct anything that's off. One question: what do you want to see before work goes
> ahead?
>
> **You:** That's right. Any change to how money is counted, and merging is always mine.
>
> **Agent:** Saved to `.yare/project.md`. Missing on this machine: whisper.cpp and a speech model, about 550 MB, to
> answer a deck by voice. Install them?
>
> **You:** No, I'll type.
>
> **Agent:** Then you type your deck notes. Nothing else changes. Next, try `/yare:coordinate` on your tickets.

It writes `.yare/project.md` (who the product is for, the tracker, the branches, what you want to see first) and
asks whether to commit it. It checks the machine for what the installed pieces need and offers to install each,
with your yes. No piece requires it; without the file, the skills ask instead. Run it again to update
the file: it keeps what you wrote and shows any change as a change for you to approve.

## Other ways in

- **One piece.** `yare-deck`, `yare-review`, `yare-coordinate`, `yare-talk` or `yare-improve` (with `learn`), for
  example `/plugin install yare-review@yare-ai`, then `/yare-review:review`. Each brings its own setup, typed
  with its name (`/yare-review:setup`); `yare-talk` needs none and has none. The hooks, `hi` and `bye` come only
  with the whole set. Install the whole set or pieces, not both, or each skill appears twice.
- **Copy a folder.** Each skill keeps what it runs in its own folder, so copying `skills/review/` into your
  project's `.claude/skills/` (or `~/.claude/skills/`) is enough. Copy the deck's four folders side by side (the
  other three use the scripts in `deck`). For the hooks, copy `hooks/` and add the entries from `hooks/hooks.json`
  to your settings with the scripts' real paths; their two options are then set with the environment variables
  `CLAUDE_PLUGIN_OPTION_AWAY_MINUTES` (default 30) and `CLAUDE_PLUGIN_OPTION_SKILL_CHECK_MINUTES` (default 15). A
  copied skill named like a built-in command (`review`) may be hidden by it; rename its folder if so.
- **Install nothing.** Point your own agent at this repository and ask it to adapt the ideas into your own skills.
  Each practice says why it exists, so it can be judged against your case.

Only `yare-review` has been installed alone and run; the other single pieces have been installed and listed their
skills, but not each run. What each piece needs on your machine is in [requirements](requirements.md).

## Where to go next

Each skill has a page, listed in the [README](../README.md#the-skills).

The full text of setup is in [`skills/setup/`](../skills/setup/SKILL.md).
