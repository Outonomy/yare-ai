# What each piece needs, and its limits

Each skill is a folder under [`skills/`](../skills/), and the three hooks are under [`hooks/`](../hooks/).

## What each piece needs

| Piece | Needs |
|---|---|
| every piece | Claude Code, with sub-agents; Python 3; git |
| `talk`, `hi`, `bye`, `improve`, `learn` | nothing more |
| `coordinate` | git with worktrees; the tracker's tool, such as `gh` for GitHub issues |
| the hooks | bash as well; the whole set installed (or `hooks/` copied by hand), not a single piece |
| `deck`: the page | Python 3.9 or later; a Chromium-based browser (Chrome, Chromium or Edge) for its drawings |
| `deck`: the video | macOS, and the tools below |
| `deck`: a voice note into comments | whisper.cpp and a model (about 550 MB), and ffmpeg |
| `deck`: publishing, and commenting in place | Claude's Artifacts connector, with its publish and comment tools |
| `review` | a recent `claude` CLI, one with `--restricted`, and a sign-in the reviewer's session can reach; Python 3.8 or later; `gh`, optional, to review by pull request or ticket number |

The deck's video, macOS only, with rough sizes:

| Tool | Size | Why |
|---|---|---|
| Xcode Command Line Tools | a few GB | the Swift compiler, to find text in screenshots with Apple's Vision framework |
| ffmpeg | a few hundred MB | encodes the video |
| uv | the video's Python packages, about 100 MB | on the first run it fetches them, and a Python 3.10 to 3.13 if the machine has none |
| the Kokoro speech model | about 350 MB | the narration |
| a Chromium browser | about 150 MB | plays the slides while they are filmed; needed only if none is installed |

`/yare:setup` checks for each, offers to install it with your yes, and can run a short example to check that the
video works. Without them you still get a deck, without a video.

## Limits

**The deck**
- The page loads its fonts from Google Fonts, so opening a deck makes a request to Google; offline it falls back to
  system fonts.
- Without the Artifacts connector, the deck is a page you open from disk, and your comments come back in the
  conversation. Only the page from disk has been tried so far.

**`review`**
- The reviewer is a separate `claude` session. When Claude Code is signed in only through a token in the
  environment (CI, headless runs), the reviewer starts signed out, and the skill falls back to a sub-agent.

**The hooks**
- They lean on Claude Code's internals: they read the session transcript, whose format can change with any release.
- The compaction hook relies on its printed text being added to the summary's instructions; that text is shown to
  you as well.
- When something they read is missing, they go quiet instead of breaking.
- The notice that you have been away is unproven in an open interactive session. In a headless one it can't tell
  who typed, so it guesses and stays quiet when unsure.
- The changed-skill notice asks for a re-read only when the session is in the middle of using that skill, since
  starting a skill again reloads its text.

**Single pieces**
- `yare-review` has been installed alone and run. The other single pieces have been installed into a fresh Claude
  Code configuration and listed their own skills, but not each run.
- The hooks, `hi` and `bye` come only with the whole set.
