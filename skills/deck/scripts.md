# The deck scripts

**Where each part runs.** The review page (`deckgen.py`, `build.py`, `scaffold.py`, `notes.py`, `svg.py`) runs
anywhere Python 3.9 or later does, with nothing else installed. Drawings (`mocks.py`) also need a Chromium-based
browser, on any platform. **The video (`video.py`) runs on macOS only**: it finds text in pictures with Apple's
Vision framework, through `ocr.swift`. On another system `video.py` stops with a message saying so, and the page is
unaffected. `transcribe.sh` runs wherever bash, ffmpeg and whisper.cpp do.

Every script prints its usage when run with `--help` (or with no arguments); the modules other files import
(`deckgen.py`, `storygen.py`, `svg.py`, `common.py`) print theirs when run. Each says what to install when a tool
it needs is missing. In the commands below, `$S` is this folder's full path (set `S=/full/path/to/this/folder`, or
write the path in), so every command works from any working folder.

## The scripts

| Script | Does | Needs |
|---|---|---|
| `deckgen.py` | imported by the deck's `deck.py`: `Deck`, `slide()`, `table()`, `save()` → `deck.json` | Python |
| `scaffold.py` | writes a first `deck.py` from folders of screenshots, a slide per picture, titles drafted from file names | Python |
| `build.py` | `deck.json` → `publish/`, the review page and its pictures | Python; Pillow, `sips` or ffmpeg to shrink wide pictures (optional) |
| `svg.py` | drawing primitives (text, boxes, arrows, callouts) for drawings in `mock/` | Python |
| `mocks.py` | `mock/<id>.html` → `pictures/<id>.png`; `--sheet` for contact sheets, in `<deck>/scratch/sheets` | a Chromium browser |
| `crop.py` | crops a picture to a box measured from its top-left corner | ffmpeg |
| `storygen.py` | imported by the deck's `story.py`: `Story`, `beat()`, `save()` → `story.json` | Python |
| `video.py` | `story.json` → `review.mp4`, narrated, with chapters; `--check` checks without rendering (it builds the text finder once, into the cache) | macOS; see *Setting up* |
| `stage.html`, `panel.py`, `ocr.swift` | `video.py`'s parts: the stage it draws frames on, the panel around a text, the text finder | (with `video.py`) |
| `notes.py` | typed notes or a voice-note transcript → rows in `review-comments.md` | Python |
| `transcribe.sh` | a recording → its transcript beside it, `.txt` in place of its extension, locally | ffmpeg, whisper.cpp and a model |
| `example-story.py`, `example-pictures.py` | a model storyboard and the pictures it uses, for an invented expense-splitting app | (as above) |
| `common.py` | shared helpers: picture sizes, finding programs and the browser | Python |
| `tests/` | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s "$S/tests"` | Python |

## The deck folder

One folder per deck. The scripts write only inside it, except where an option says otherwise.

```
deck.py              the deck's source, written with deckgen (or begun by scaffold.py)   keep (commit)
deck.json            written by deck.py; holds the frozen slide numbers   keep
mock/<id>.html       drawings, one <svg> each                             keep
pictures/            rendered drawings and screenshots                    the published page holds copies
story.py             the video's storyboard, written with storygen        keep
story.json           written by story.py                                  keep
timing.json          where each slide starts in the video (video.py)      keep: notes.py reads "at 3:20" through it
chapters.md          the same, for people                                 keep
review-comments.md   the review, read back (notes.py)                     keep
published.json       where the page was published: {"id", "url"} (build.py --published)   keep: a later round republishes there
publish/             the page, built by build.py                          ignored: build.py adds it to .gitignore
review.mp4           the video                                            ignored: video.py adds it to .gitignore
video-work/          the video's scratch and caches                       ignored: video.py adds it to .gitignore
```

`.gitignore` lines are added only when missing; nothing else in the file is touched.

## deck.py

```python
import sys; sys.path.insert(0, '/full/path/to/this/folder')
from deckgen import Deck, table
d = Deck(__file__, 'Tally: settling up, before we build', 'What is ready to build, and what needs your call.')
d.slide(section='Ready to build', title='Settle up asks for the fewest payments', tickets=[44],
        mock='settle-after', caption='…', points=['Proposed: …'], say='…')
d.slide(section='Discuss: rounding', title='Who keeps a spare cent', html=table(['Option', 'Effect'], [['Payer', '…']]))
d.save()
```

Run it with `python3 <deck>/deck.py`; it writes `deck.json` beside itself, every time, so `deck.py` is the source
and `deck.json` is never edited by hand. `mock='<id>'` puts `pictures/<id>.png` first
among the slide's pictures. Two slides may not share a title, since numbers are kept by title.

**Links.** `Deck(..., ticket_url='https://tracker.example/TAL-{n}', pr_url='…/{n}')` links tickets and PRs in any
tracker; `repo='owner/name'` means GitHub. With none of them, the deck folder's git `origin` is used when it is on
GitHub; otherwise the numbers show without links. `tickets=` and `prs=` show what they are given: `tickets=[7]`
shows "Ticket 7", `tickets=['007']` shows it as a tracker that pads numbers writes it.

### deck.json fields

Every field but `title` is optional; a slide with no picture and no `html` is a text slide.

```json
{ "title": "…", "subtitle": "…", "answer": "page", "status": "…", "video": "review.mp4", "links": { "pr": "https://…/{n}", "ticket": "https://…/{n}" },
  "slides": [
    { "section": "Settle up", "title": "Settle up asks for the fewest payments",
      "caption": "One plain line: the situation and what it shows.",
      "images": ["pictures/a.png", { "src": "pictures/b.png", "caption": "…", "alt": "…" }],
      "points": ["Proposed: …"], "html": "<table …>…</table>", "prs": [118], "tickets": [44],
      "note": "Something that looked wrong.", "decided": "B, from 5 Dec.", "say": "The narration for this slide." } ],
  "used": ["1", "2", "2.1"] }
```

- Pictures and then `points` are lettered in one sequence (`14a`, `14b`, …); `note` becomes a yellow
  "Worth a look" box.
- `html` is inline SVG or HTML with literal colours on a light box, readable in both page themes (`table()` makes
  one; keep tables to about four columns). Large drawings belong in `mock/`, as pictures.
- `say` is not used by the scripts beyond a length warning; the video's words are in `story.py`.
- `answer` sets the page's how-to-answer sentence: `page` (the default) when it is published where comments can be
  left on it, `message` anywhere else (a local file, a plain web server), so the reader answers by slide number in a
  message. Set it with `Deck(answer=…)`, or override it with `build.py --answer page|message`.
- `video` names the deck's video: a path from the deck folder (`Deck(video='review.mp4')`), copied into `publish/`
  and listed with the files to publish, or a full address, used as it is. The page shows it under the title as a player (16:9, at most 720 px wide,
  nothing loaded until it is played), with a plain link beneath for where the player doesn't play. The `.jpg` of the
  same name beside a local video (`review.jpg`, which `video.py` writes from the first shot) becomes its poster and
  is published too. A path not there yet gives a warning and no player, so the page can go out before the video.
- `status` is a line under the heading saying what the page is now ("Decisions of 5 Dec marked on their slides",
  "Replaced by the next deck"); `decided` puts the owner's answer in a green box on its slide. Both keep an old page
  true after a round of comments: `Deck(status=…)`, `slide(decided=…)`.

### Numbering

`build.py --freeze` at the first publish writes each slide's number into `deck.json`. From then on every build
writes the number of each new slide too, and keeps every number ever given in `used`, so no number moves to another
slide or is given again, even after its slide is deleted. A slide inserted after 14 becomes `14.1`; one inserted
later before it takes the next free number, `14.2`, out of order on the page but never reassigned. Two slides with
one number stop the build. Rerunning `deck.py` keeps each slide's number by its title; to retitle a published
slide, pass its old number with it (`n=14`).

## build.py

```bash
python3 "$S/build.py" <deck dir> [--freeze] [--answer page|message]
python3 "$S/build.py" <deck dir> --published <id> [--url <address>]
```

Writes `<deck>/publish/index.html` and `publish/p/<slide><letter>.<ext>`, each picture at most 1600 px wide. Every
build rewrites `publish/p/` to hold exactly the current deck's pictures: after a renumbering, a stale file would
otherwise sit under a name the page no longer uses, or a name would keep an older picture. The folder is
self-contained: open `index.html` in a browser, or publish the folder. The last line printed is JSON naming what to
publish: `{"root": "<publish folder>", "index": "index.html", "files": [...], "published": {...} or null}`, paths
relative to `root`.

**Where the page was published** lives in one file, `<deck>/published.json`: after the first publish, record it
with `build.py <deck> --published <id> [--url <address>]` (an artifact's id, or whatever a later session needs to
republish the same page). Each build's last line repeats it under `"published"`, so the next round republishes to
the same place and the owner's link and comments stay valid. Keep the file with the deck.
Before writing anything, `build.py` lists every missing or unreadable picture at once, and it warns when a slide's
`say` runs over 70 words. The page loads IBM Plex from Google Fonts when online, and falls back to system fonts.

## scaffold.py

```bash
python3 "$S/scaffold.py" <deck dir> <pictures dir>... [--title "…"] [--repo owner/name] [--pr-url T] [--ticket-url T]
```

Writes a first `<deck>/deck.py`, which is the deck's source from then on: fill in its titles, captions and `say`,
reorder or add slides, run it to write `deck.json`, then build as usual. A slide per picture, in name order. A folder named `112-settle-up` gives the section "Settle up" and PR 112 (three
digits or more); a file named `03-add-expense.png` gives the draft title "Add expense". A `captions.json` in a
folder (a list of `{file, section, title, caption, note, prs}`) is used where it names a file. Pictures stay where
they are. It never overwrites a `deck.py`.

## svg.py and mocks.py: drawings

A drawing is `<deck>/mock/<id>.html` holding one `<svg viewBox="0 0 1150 H">` (H at most 760) and nothing else,
with literal colours: it goes onto the page and into a 1920×1080 video frame. Build it with `svg.py` from a short
script; its defaults are dark ink on a light ground; pass the product's own colours to sketch its screens.

```bash
python3 "$S/mocks.py" <deck dir> [<id>...] [--sheet <folder>] [--scale 1.4]
```

Renders every drawing newer than its picture (or the ids given) to `pictures/<id>.png` at 1.4× (about 1600 px wide).
`--sheet` also writes `<folder>/mocks-<k>.png`, nine drawings a sheet, to check a set in one look; the folder is
scratch space, normally `<deck>/scratch/sheets`, and nothing reads the sheets afterwards. It finds the
browser in this order: `DECK_CHROME`; `google-chrome`, `chromium`, `chrome` or `msedge` on PATH; Chrome, Chromium or
Edge in the usual install places on macOS and Windows; Playwright's downloaded Chromium. A drawing the browser
did not write is reported by name.

## crop.py

```bash
python3 "$S/crop.py" <in> <out> <x> <y> <w> <h>
```

Crops to a box measured in pixels from the top-left corner, and refuses a box that runs off the picture. Use it
rather than macOS `sips` for crops: `sips --cropOffset` counts from the centre, so an offset of `0 0` gives the
middle of the picture, not its corner.

## story.py and storygen.py: the storyboard

```python
import sys; sys.path.insert(0, '/full/path/to/this/folder')
from storygen import Story
s = Story(__file__, 'Tally: fairer splits, fewer payments', sub='Two changes, built, and three calls for you')
s.beat(1, 'Spoken over the title.')
s.beat(2, 'One or two sentences.', show=['pictures/split-before.png', 'pictures/split-after.png'],
       zoom=['Amount', 'Exact amounts'], marks=[{'on': 1, 'find': 'By shares'}], caption='Expenses › Add expense')
s.save()
```

`storygen.py`'s opening comment lists every beat field. In short: a beat is one shot and one or two sentences;
its first argument is the slide number. `show` is one picture or a Before and After pair (labels come from
"before"/"after" in the file name, or `labels=[...]`). `zoom` fills the frame with a text, a list of texts boxed
together, `{'panel': text}` (the same-coloured panel around it) or `{'box': [x, y, w, h]}` in picture pixels;
`zooms=[a, b]` zooms each picture of a pair its own way. `marks` draw yellow boxes in the same forms. `caption`,
`list`, `hold`, `margin`, `row=False` and `nopause` are described there. `Story(..., voice='af_heart', speed=1.2)`
sets the narration voice for this video.

`example-story.py` is a whole storyboard to copy from. To try it, with the pictures `example-pictures.py` draws:

```bash
D=$(mktemp -d)/tally
python3 "$S/example-pictures.py" "$D" && python3 "$S/mocks.py" "$D"
cp "$S/example-story.py" "$D/story.py" && DECK_SKILL_DIR="$S" python3 "$D/story.py"
uv run "$S/video.py" "$D" --check && uv run "$S/video.py" "$D"
```

## video.py

```bash
uv run "$S/video.py" <deck dir> --check      # everything the render needs, checked; nothing rendered
uv run "$S/video.py" <deck dir> [options]    # the same check, then the render
```

`uv run` reads the Python packages from the top of `video.py` and keeps them in uv's own cache; any Python 3.10 to
3.13 that has `playwright`, `numpy`, `kokoro-onnx` and `soundfile` installed works as well (`python3 "$S/video.py" …`).

| Option | Default | |
|---|---|---|
| `--check` | | check only; it still builds the text finder once into the cache, and creates `--work` |
| `--work DIR` | `<deck>/video-work` | scratch: frames, stills, caches. Keep it: only changed lines are spoken again |
| `--out FILE` | `<deck>/review.mp4` | the video |
| `--copy-to PATH` | | also copy the video there: a folder (the file is named from the story's title) or a file |
| `--voice`, `--speed` | story's, else `af_heart`, `1.2` | the Kokoro voice and speed |
| `--lang` | `en-us` | Kokoro's language code; pick a voice of that language |
| `--kokoro-dir DIR` | `$KOKORO_DIR`, else `${XDG_DATA_HOME:-~/.local/share}/kokoro` | holds `kokoro-v1.0.onnx` and `voices-v1.0.bin` |
| `--speech-python PY` | this Python | a Python with `kokoro-onnx` and `soundfile`, if they live in another environment |
| `--accept-pictures` | | records changed pictures as checked (below), then checks; never renders |

**Writes**: `review.mp4` (H.264 and AAC, 1920×1080, a chapter per slide), `timing.json` and `chapters.md` in the
deck folder; in the work folder, `stills/beat-NN.jpg` (each beat's last frame) and `stills/stills.md` (each beat's
time and spoken line) and `stills/sheet-<k>.jpg` (four stills a sheet at 960 px each, large enough to see a cut
line), for checking the framing without watching the video. After every render, look at the sheets: the check
knows whether a target was found, not whether the shot shows what the narration is about, nor a cut through
something that isn't text (a header bar, a card's border, an icon).

A render speaks each new line with Kokoro on every core, then draws each move between beats frame by frame in a
headless browser, then encodes with ffmpeg. It takes minutes and loads the machine: run one at a time.

### What the check finds, all at once

The render runs the same check first and starts only when it passes. Problems stop it; notes are printed and let
it go on.

- **Problems**: a missing tool, each with what to install; a picture missing, unreadable, or not PNG, JPEG, GIF
  or WebP; a zoom or mark text the text finder can't find, with the closest text it did read; a box outside its
  picture; a mark on a picture the beat doesn't show, or mostly outside what the shot shows of it; a malformed
  beat; a picture that changed after the story's pixel boxes were written into it.
- **Notes**: a text that appears on several lines equally well (the first, top-left, is used); a text zoom on what
  looks like a heading, which frames only that line, not what is under it; a `panel` cut down to its own line by a
  divider; a row zoom that grew across a wide table (use `row=False` or a box); a zoom too weak to be worth it,
  shown as a mark instead; a mark that runs past the picture's edge (it is cut to fit); a text line the zoom cuts
  through that moving it up or down couldn't avoid, or one cut at the left or right ("$24.0"); text too small to
  read on screen; a beat with too many words; a list taller than the frame. A Before or After label that would
  cover the slide badge is moved right of it, without a note.

**Look-alike characters.** The text finder reads some characters as others: Cyrillic or Greek letters for Latin
ones, a hyphen for a dash, a bullet for a middle dot, 0 for O, l for I, straight quotes for curly ones. Targets are
matched with all of these folded together. Short words are still the most often misread: aim at a longer text.

**A retaken picture.** A `box` is in the picture's own pixels, so retaking the picture silently moves what the box
shows. `story.py` records a fingerprint of every picture a box points into, the first time; the check reports a
picture that has changed since, with the beats whose boxes need looking at. Check them against the new picture,
then run `video.py <deck> --accept-pictures`, which records them and checks, without rendering. Text targets need nothing: they are found again in the new picture.

**Pictures as they are on disk.** Any file name works, `@2x` included, and a pair may show one picture twice (give
it `labels`, since nothing else tells the two apart).

## notes.py

```bash
python3 "$S/notes.py" <deck dir> <notes.txt>
```

Appends a row to `<deck>/review-comments.md` for each part of the notes: a new row starts at "slide 14", "slide 14b",
"slide 14.1", or "at 3:20" (a time in the video, mapped to its slide through `timing.json`), and at a line that
begins with a slide number and ":", ")" or a dash ("12: …", "12b - …", "14.1) …", also "#12", "s12") or with a time
("3:20 …"). A list marker at a line's start is dropped first: a bullet, a number with a dot ("1. Slide 4: …"), or with a bracket before a slide reference ("2) On 7b …"); so "4: …", "4) …" and "8b …" name slides, and "3. …" with no slide joins the row before. Text before the first mention is a
"General" row, and so is a sentence for everything not named ("The rest is fine.", "Everything else looks good."),
wherever it comes, rather than joining the last slide's row. A row already in the table is skipped, so running it twice on the same notes is safe. The Handling
column is left empty. The trigger words are English.

## transcribe.sh

```bash
bash "$S/transcribe.sh" <recording> [--timestamps] [--lang en|auto|…] [--model <ggml model file>]
```

Writes the transcript beside the recording, with `.txt` in place of its extension (`note.m4a` gives `note.txt`), and
prints its path. An older transcript there is removed first, and the new one is written only when the transcriber
succeeds, so a failed run leaves none. The model is `--model`, else
`$WHISPER_MODEL`, else the first `ggml-*.bin` in `${XDG_DATA_HOME:-~/.local/share}/whisper`. The language is
detected unless `--lang` says otherwise.

## Setting up

Only what the parts in use need. Commands are for macOS with Homebrew; on Linux use the system's packages.

| For | What | Install | How the scripts find it |
|---|---|---|---|
| everything | Python 3.9+ | usually present; `brew install python` | `python3` |
| drawings, the video | a Chromium browser | Google Chrome, or `uvx playwright install chromium` | `DECK_CHROME`, PATH, usual app folders, Playwright's cache |
| the video, `crop.py`, `transcribe.sh` | ffmpeg and ffprobe | `brew install ffmpeg` | PATH |
| the video | uv (to run it with its packages) | `brew install uv`, or see uv's documentation | PATH |
| the video | Xcode Command Line Tools (`swiftc`) | `xcode-select --install` | PATH; compiles `ocr.swift` once into `${XDG_CACHE_HOME:-~/.cache}/deck-video/` |
| the video | Python packages `playwright`, `numpy`, `kokoro-onnx`, `soundfile` | `uv run video.py` installs them; or `pip install` them into a Python 3.10–3.13 | the Python running `video.py` (`--speech-python` for the speech) |
| the video | Kokoro's model files, `kokoro-v1.0.onnx` and `voices-v1.0.bin` (about 350 MB) | download both from the kokoro-onnx project's releases (tag `model-files-v1.0`) into `~/.local/share/kokoro/` | `--kokoro-dir`, `$KOKORO_DIR`, `${XDG_DATA_HOME:-~/.local/share}/kokoro` |
| voice notes | whisper.cpp | `brew install whisper-cpp` | `whisper-cli` on PATH |
| voice notes | a whisper model, e.g. `ggml-large-v3-turbo-q5_0.bin` | whisper.cpp's `models/download-ggml-model.sh large-v3-turbo-q5_0`, into `~/.local/share/whisper/` | `--model`, `$WHISPER_MODEL`, `${XDG_DATA_HOME:-~/.local/share}/whisper` |
| smaller published pictures (optional) | Pillow, or macOS `sips` | `pip install pillow` | import, then PATH |

Fonts: the video's stage and the drawings use the system's UI font (`-apple-system`, falling back to Helvetica
and Arial); nothing to install on macOS. Licences of what is downloaded: Kokoro-82M and kokoro-onnx, Apache 2.0;
Playwright, Apache 2.0; whisper.cpp and its models, MIT; ffmpeg, LGPL or GPL by build, used as a separate program.

The quickest end-to-end test of a setup is the example above: it needs every tool the video does.

## Environment variables

| Variable | Read by | Means |
|---|---|---|
| `DECK_CHROME` | `mocks.py`, `video.py` | the browser executable to use |
| `DECK_SKILL_DIR` | `example-story.py` | this folder, when the example runs from a deck folder |
| `KOKORO_DIR` | `video.py` | the folder holding Kokoro's model files |
| `WHISPER_MODEL` | `transcribe.sh` | the whisper model file |
| `XDG_DATA_HOME`, `XDG_CACHE_HOME` | `video.py`, `transcribe.sh` | where models are looked for, and where the compiled text finder is kept |
