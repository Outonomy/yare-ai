# Yare AI

"Yare" is a sailor's word: a yare boat is quick and easy to handle, and a yare crew is ready. We wanted our AI to
be yare, so we built this.

We built these skills at Outonomy for our own work with AI agents, and we use them ourselves. We're making them
available for anyone to use or adapt, as we build more and improve them.

They are skills for Claude Code that let you work with an agent the way you would with a colleague. It shows its
work so you can decide, talks things through in turns instead of reporting at you, builds to the end once you've
said go, and catches you up when you come back.

Each piece is a skill folder under `skills/`, plus three hooks under `hooks/`. Every piece works on its own and
says what to do when another one isn't there.

## The pieces

- **`deck`**, with `deck-demo`, `deck-groom` and `deck-design`: a review page of numbered slides you comment on,
  with a narrated video of it on macOS, and your comments, typed notes or a voice note read back into one list.
  Good for judging finished work, settling what a batch of tickets should do before it is built, or deciding on a
  design, from the deck alone.
- **`review`**: an independent review of a change, or of a design before it is built, by a separate read-only
  session that checks it against what it was for. Every finding gets an answer, and someone other than the builder
  reads the declines.
- **`coordinate`**: one stream of work (a milestone, a batch of tickets) run by a coordinating session. The open
  choices are settled with you first; then builder sub-agents build to the end, each change is reviewed, and the
  changes come back in the order to read them.
- **`talk`**: talking something through in short turns, one idea at a time, with a section for answers that will
  be read aloud. Good for design questions and walkthroughs where you want to steer.
- **`improve`** and **`learn`**: a retrospective on the conversation that proposes a few improvements and changes
  nothing until you pick; and a learning session where you teach a process step by step and it is written down as
  a skill or doc, with the reasons.
- **`hi`**, **`bye`** and the hooks, for long sessions: `bye` when you leave a session to work on its own, `hi` when
  you come back and want to be caught up. The hooks tell a session when you have been away a while, when a skill it
  loaded has changed on disk, and what a compaction must keep.
- **`setup`**: reads your repository, proposes what it found, asks only for what it couldn't find, and writes
  `.yare/project.md` (who the product is for, the tracker, the branches, what you want to see before work goes
  ahead). It checks the machine for the tools the installed pieces need and offers to install each one. No piece
  requires it; it saves the pieces from asking.

## Installing

The whole set, in Claude Code:

```
/plugin marketplace add Outonomy/yare-ai
/plugin install yare@yare-ai
```

Then run `/yare:setup` in your project. Skills are typed as `/yare:<skill>`; most also start when you say
what they are for ("let's talk this through", "review this before I merge"). `hi`, `bye`, `setup` and `coordinate`
start only when typed.

**One piece** installs the same way, under its own name: `yare-deck`, `yare-review`, `yare-coordinate`,
`yare-talk` or `yare-improve` (with `learn`), for example `/plugin install yare-review@yare-ai`. Each brings
`setup` along where it reads the project file. Its skills are then typed with that name, for example
`/yare-review:review`. Install the whole set or pieces, not both, or each skill appears twice. The hooks, `hi` and
`bye` come only with the whole set. `yare-review` has been installed alone and run; the other single pieces have
been installed into a fresh Claude Code configuration and listed their own skills, but not each run.

**Copying works too.** Every skill keeps what it runs inside its own folder, so copying `skills/review/` into your
project's `.claude/skills/` (or your own `~/.claude/skills/`) is enough. The deck is the one piece of four folders:
`deck-demo`, `deck-groom` and `deck-design` use the scripts in `deck`, so copy the four side by side. To copy the
hooks, copy `hooks/` and add the entries from `hooks/hooks.json` to your settings, with the scripts' real paths;
their two options are then set with the environment variables `CLAUDE_PLUGIN_OPTION_AWAY_MINUTES` and
`CLAUDE_PLUGIN_OPTION_SKILL_CHECK_MINUTES`. A copied skill whose name matches a built-in command (`review`) may be
hidden by it; rename its folder if so.

**Or install nothing.** Pointing your own agent at this repository and asking it to adapt the ideas into your own
skills is a fine way to use it. Each practice is written with the reason it exists, so it can be judged against
your case.

## What it needs, and its limits

- Claude Code, with sub-agents. Every piece assumes them.
- Python 3 and git; the hooks also need bash.
- The deck's page runs anywhere Python 3.9 does; its drawings need a Chromium-based browser (Chrome, Chromium or
  Edge). The page loads its fonts from Google Fonts, so opening a deck makes a request to Google; offline it falls
  back to system fonts.
- The deck's video is macOS only (it finds text in screenshots with Apple's Vision framework). It needs, with rough
  sizes: the Xcode Command Line Tools for the Swift compiler (a few GB), ffmpeg (a few hundred MB), uv, which on the
  first run fetches the video's Python packages (about 100 MB) and a Python 3.10 to 3.13 if the machine has none,
  the Kokoro speech model (about 350 MB), and a Chromium browser if none is installed (about 150 MB). Turning a
  voice note into comments needs whisper.cpp and a model (about 550 MB). `setup` checks for each, offers to install
  it with your yes, and can run a short example to check that the video works. Without them you still get a deck,
  without a video.
- Publishing a deck and commenting on it in place use Claude's Artifacts, a connector whose publish and comment
  tools a session either has or doesn't. Without it the deck is a page you open from disk, and your comments come
  back in the conversation. Only the page from disk has been tried so far.
- `review` starts a separate `claude` session and needs a recent CLI (one with `--restricted`) and a sign-in that
  session can reach. When Claude Code is signed in only through a token in the environment (CI, headless runs),
  the reviewer starts signed out, and the skill falls back to a sub-agent.
- The hooks lean on Claude Code's internals: they read the session transcript, whose format can change with any
  release, and the compaction hook relies on its printed text being added to the summary's instructions (that text
  is shown to you as well). When something they read is missing, they go quiet instead of breaking. The notice that
  you have been away is unproven in an open interactive session; in a headless one it can't tell who typed, so it
  guesses and stays quiet when unsure. The changed-skill notice asks for a re-read only when the session is in the
  middle of using that skill, since starting a skill again reloads its text.

## Licence

MIT. See `LICENSE`.
