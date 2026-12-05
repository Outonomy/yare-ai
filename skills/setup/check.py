#!/usr/bin/env python3
"""What the set's pieces need on this machine, which of it is here, and how to install what is missing.

    python3 check.py                      every piece
    python3 check.py --for deck,review    only what those pieces need
    python3 check.py --json               the same, as JSON

It installs nothing and changes nothing: it prints, for each missing tool, what it is, roughly how big, what it is
for, and the command that would install it on this system. Installing is the person's call, one tool at a time.
Standard library only; runs on Python 3.8 or later.
"""
import argparse, glob, json, os, platform, shutil, subprocess, sys
from pathlib import Path

SYSTEM = platform.system()                       # 'Darwin', 'Linux', 'Windows'
HOME = Path.home()
# The scripts find programs on PATH only. Homebrew's folders are often missing from a non-interactive shell's PATH,
# so a program found there but not on PATH is reported as installed but not on PATH, with the line that fixes it.
EXTRA_PATH = ['/opt/homebrew/bin', '/usr/local/bin']
MAC = SYSTEM == 'Darwin'
WHISPER_DIR = Path(os.environ.get('XDG_DATA_HOME') or HOME / '.local/share') / 'whisper'


def which(cmd):
    return shutil.which(cmd)


def off_path(cmd):
    """Where a program is installed outside PATH, in one of Homebrew's folders; None otherwise."""
    return None if shutil.which(cmd) else shutil.which(cmd, path=os.pathsep.join(EXTRA_PATH))


def claude_restricted():
    """The claude CLI, if it has --restricted (the review launcher needs it to keep the reviewer read-only)."""
    exe = which('claude')
    if not exe:
        return None
    try:
        out = subprocess.run([exe, '--help'], capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    return exe if '--restricted' in out else None


def whisper_model():
    env = os.environ.get('WHISPER_MODEL')
    if env and Path(env).is_file():
        return env
    found = sorted(glob.glob(str(WHISPER_DIR / 'ggml-*.bin')))
    return found[0] if found else None


def browser():
    """A Chromium-based browser, for drawing the deck's frames."""
    env = os.environ.get('DECK_CHROME')
    if env and Path(env).exists():
        return env
    for name in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'msedge'):
        if which(name):
            return which(name)
    places = []
    if SYSTEM == 'Darwin':
        for app in ('Google Chrome', 'Chromium', 'Microsoft Edge'):
            places += [f'/Applications/{app}.app', str(HOME / f'Applications/{app}.app')]
    for cache in (HOME / 'Library/Caches/ms-playwright', HOME / '.cache/ms-playwright'):
        places += glob.glob(str(cache / 'chromium-*'))
    return next((p for p in places if Path(p).exists()), None)


def swiftc():
    # On macOS /usr/bin/swiftc exists as a stub even without the Command Line Tools; xcrun finds the real one.
    if SYSTEM != 'Darwin':
        return None
    try:
        p = subprocess.run(['xcrun', '--find', 'swiftc'], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    return p.stdout.strip() if p.returncode == 0 else None


MODEL = 'large-v3-turbo-q5_0'
WHISPER_SCRIPT = 'https://raw.githubusercontent.com/ggml-org/whisper.cpp/master/models/download-ggml-model.sh'
KOKORO_DIR = Path(os.environ.get('KOKORO_DIR') or Path(os.environ.get('XDG_DATA_HOME') or HOME / '.local/share') / 'kokoro')
KOKORO_URL = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0'
KOKORO_FILES = ('kokoro-v1.0.onnx', 'voices-v1.0.bin')


def kokoro():
    # The video also accepts the fp16 and int8 model names; any kokoro-v1.0*.onnx beside the voices file counts.
    if (KOKORO_DIR / 'voices-v1.0.bin').is_file() and glob.glob(str(KOKORO_DIR / 'kokoro-v1.0*.onnx')):
        return str(KOKORO_DIR)
    return None

# One entry per tool. 'for_' names the pieces that use it; 'need' is 'required', 'optional', or 'video' (needed only
# for the deck's video: without it a deck is still made, without a video).
# 'install' is per system; a missing key means this set has no command for that system, so say so and stop there.
TOOLS = [
    dict(name='python3', cmd='python3', find=lambda: which('python3'), need='required',
         for_=['review', 'deck', 'hooks'],
         what='Python 3, which runs the scripts in the skills and the hooks.', size='',
         install={'Darwin': 'xcode-select --install', 'Linux': 'sudo apt install python3'}),
    dict(name='git', cmd='git', find=lambda: which('git'), need='required', for_=['review', 'coordinate', 'improve', 'learn'],
         what='git, for diffs, branches and worktrees.', size='',
         install={'Darwin': 'xcode-select --install', 'Linux': 'sudo apt install git'}),
    dict(name='gh', cmd='gh', find=lambda: which('gh'), need='optional', for_=['review', 'coordinate', 'deck'],
         what="GitHub's command line, to read issues and pull requests; only for projects on GitHub.",
         size='about 50 MB', install={'Darwin': 'brew install gh', 'Linux': 'sudo apt install gh'}),
    dict(name='claude with --restricted', cmd='claude', find=claude_restricted, need='required', for_=['review'],
         what='A recent Claude Code CLI; the review launcher uses --restricted to keep the reviewer read-only. '
              'Without it, review runs as a sub-agent instead.', size='',
         install={s: ('claude update' if shutil.which('claude') else
                      'see https://code.claude.com/docs/en/setup') for s in ('Darwin', 'Linux')}),
    dict(name='brew', cmd='brew', find=lambda: which('brew'), need='video', for_=['deck'], systems=['Darwin'],
         what='Homebrew, the package manager the install commands below use on macOS. '
              'Its own installer is on its website (https://brew.sh).', size='', install={}),
    dict(name='uv', cmd='uv', find=lambda: which('uv'), need='video', for_=['deck'], systems=['Darwin'],
         what='uv, which runs the video script with its Python packages (Playwright, numpy, the speech model\'s '
              'runtime); the first run fetches them, about 100 MB, into uv\'s own cache, and a Python 3.10 to 3.13 as '
              'well (a few dozen MB) when the machine has none.',
         size='about 50 MB', install={'Darwin': 'brew install uv'}),
    dict(name='browser', find=browser, need='required', for_=['deck'],
         what='A Chromium-based browser (Chrome, Chromium or Edge), which renders the drawings and each frame of '
              'the video. One already installed is used as it is; otherwise the command installs one (on macOS, '
              'Playwright\'s own Chromium, through uv).', size='about 150 MB if Chromium is fetched',
         install={'Darwin': 'uvx playwright install chromium', 'Linux': 'sudo apt install chromium'}),
    dict(name='ffmpeg', cmd='ffmpeg', find=lambda: which('ffprobe') and which('ffmpeg'),
         need='video' if MAC else 'optional', for_=['deck'],
         what='ffmpeg and ffprobe, which ' + ('encode the video, ' if MAC else '') + 'crop pictures and read '
              'recordings.',
         size='a few hundred MB with its libraries',
         install={'Darwin': 'brew install ffmpeg', 'Linux': 'sudo apt install ffmpeg'}),
    dict(name='swiftc', find=swiftc, need='video', for_=['deck'], systems=['Darwin'],
         what="Apple's Swift compiler, from the Xcode Command Line Tools; it builds the small text finder that "
              'lets the video zoom to a line on a screenshot. Opens a system installer.', size='a few GB',
         install={'Darwin': 'xcode-select --install'}),
    dict(name='speech model', find=kokoro, need='video', for_=['deck'], systems=['Darwin'],
         what=f'Kokoro, an open speech model that narrates the video on this machine: two files, kept in '
              f'{KOKORO_DIR}.', size='about 350 MB',
         install={s: f'mkdir -p "{KOKORO_DIR}" && cd "{KOKORO_DIR}" && ' + ' && '.join(
                     f'curl -fL -O {KOKORO_URL}/{f}' for f in KOKORO_FILES) for s in ('Darwin',)}),
    dict(name='whisper-cli', cmd='whisper-cli', find=lambda: which('whisper-cli'), need='optional', for_=['deck'],
         what='whisper.cpp, a transcriber that runs on this machine, for answering a deck with a voice note.',
         size='a few MB', install={'Darwin': 'brew install whisper-cpp'}),
    dict(name='whisper model', find=whisper_model, need='optional', for_=['deck'],
         what=f'A speech recognition model for whisper.cpp, fetched by whisper.cpp\'s own download script into '
              f'{WHISPER_DIR}.', size='about 550 MB',
         install={s: f'd=$(mktemp -d) && curl -fsSL -o "$d/download-ggml-model.sh" {WHISPER_SCRIPT} && '
                     f'mkdir -p "{WHISPER_DIR}" && sh "$d/download-ggml-model.sh" {MODEL} "{WHISPER_DIR}"; '
                     f'rm -rf "$d"' for s in ('Darwin', 'Linux')}),
]


def main():
    p = argparse.ArgumentParser(description='Check what the pieces of the set need on this machine.')
    p.add_argument('--for', dest='pieces', help='comma-separated pieces: deck, review, coordinate, improve, learn, hooks')
    p.add_argument('--json', action='store_true', help='print JSON')
    a = p.parse_args()
    want = set(a.pieces.split(',')) if a.pieces else None

    rows = []
    for t in TOOLS:
        if want and not want & set(t['for_']):
            continue
        if SYSTEM not in t.get('systems', [SYSTEM]):
            continue
        try:
            at = t['find']()
        except Exception:
            at = None
        off = None if at or not t.get('cmd') else off_path(t['cmd'])
        rows.append(dict(name=t['name'], present=bool(at), at=at or '', off_path=off or '', need=t['need'],
                         pieces=t['for_'], what=t['what'], size=t['size'], install=t['install'].get(SYSTEM, '')))

    if a.json:
        print(json.dumps(dict(system=SYSTEM, tools=rows), indent=1))
        return
    print(f'System: {SYSTEM}' + ('' if SYSTEM == 'Darwin' else ' (the deck\'s video is macOS only)'))
    for r in rows:
        if r['present']:
            print(f"  here     {r['name']}: {r['at']}")
    dirs = []
    for r in rows:
        if r['off_path']:
            d = os.path.dirname(r['off_path'])
            dirs += [] if d in dirs else [d]
            print(f"  off PATH {r['name']}: installed at {r['off_path']}, but this shell's PATH doesn't reach it, so the")
            print("           scripts won't find it.")
    if dirs:
        # An agent's shell keeps no state between its commands, so an export run once is gone by the next one.
        p = ':'.join(dirs)
        print(f"           To fix it for good, add export PATH=\"{p}:$PATH\" to the shell's startup file")
        print("           (~/.zshrc for zsh, ~/.bashrc for bash), and start a new session to read it. Until then,")
        print(f"           begin each command with PATH=\"{p}:$PATH\" (an agent's export lasts one command).")
    for r in rows:
        if not r['present'] and not r['off_path']:
            why = {'required': 'needed by ', 'optional': 'optional, for ', 'video': 'for the video of '}[r['need']]
            print(f"  missing  {r['name']} ({why}{', '.join(r['pieces'])})")
            print(f"           {r['what']}" + (f" Size: {r['size']}." if r['size'] else ''))
            print(f"           Install: {r['install']}" if r['install'] else
                  '           No install command for this system here; see the tool\'s own documentation.')


if __name__ == '__main__':
    sys.exit(main())
