"""Helpers shared by the deck scripts: picture sizes, finding programs, and one clear message per missing tool.

Standard library only, so the page generator runs on any Python 3.9 or later.
"""
import glob
import os
import pathlib
import platform
import shutil
import struct
import sys

# What to install, per tool, shown when it is missing.
INSTALL = {
    'ffmpeg': 'ffmpeg (macOS: `brew install ffmpeg`; Debian/Ubuntu: `sudo apt install ffmpeg`)',
    'ffprobe': 'ffmpeg, which includes ffprobe (macOS: `brew install ffmpeg`)',
    'swiftc': "Apple's Swift compiler, part of the Xcode Command Line Tools (`xcode-select --install`)",
    'whisper-cli': 'whisper.cpp (macOS: `brew install whisper-cpp`), which provides `whisper-cli`',
    'chrome': ('a Chromium-based browser: Google Chrome, Chromium, or Playwright\'s own Chromium '
               '(`uvx playwright install chromium`); or set DECK_CHROME to the browser\'s executable'),
}

PICTURE_TYPES = ('.png', '.jpg', '.jpeg', '.gif', '.webp')


class Missing(Exception):
    """A tool the script needs is not found; the message says what to install."""


def need(cmd):
    """The full path of a program on PATH, or Missing naming what to install."""
    p = shutil.which(cmd)
    if not p:
        raise Missing(f'`{cmd}` not found on PATH. If it is installed, put its folder on PATH (setup\'s check.py '
                      f'shows where it is); if not, install {INSTALL.get(cmd, cmd)}.')
    return p


def fail(msg):
    """Exit with a message on stderr and status 1."""
    sys.exit(msg if str(msg).startswith('error') else f'error: {msg}')


def is_mac():
    return platform.system() == 'Darwin'


def image_size(path):
    """(width, height) in pixels of a PNG, JPEG, GIF or WebP file, read from its header.

    Raises ValueError for a file that is not one of those, or is cut short.
    """
    with open(path, 'rb') as f:
        head = f.read(32)
        if head[:8] == b'\x89PNG\r\n\x1a\n':
            return struct.unpack('>II', head[16:24])
        if head[:6] in (b'GIF87a', b'GIF89a'):
            return struct.unpack('<HH', head[6:10])
        if head[:4] == b'RIFF' and head[8:12] == b'WEBP':
            kind = head[12:16]
            if kind == b'VP8 ':
                w, h = struct.unpack('<HH', head[26:30])
                return w & 0x3FFF, h & 0x3FFF
            if kind == b'VP8L':
                b = head[21:25]
                return 1 + (((b[1] & 0x3F) << 8) | b[0]), 1 + (((b[3] & 0xF) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
            if kind == b'VP8X':
                return 1 + int.from_bytes(head[24:27], 'little'), 1 + int.from_bytes(head[27:30], 'little')
        if head[:2] == b'\xff\xd8':  # JPEG: walk the segments to the frame header
            f.seek(2)
            while True:
                b = f.read(1)
                while b and b != b'\xff':
                    b = f.read(1)
                while b == b'\xff':
                    b = f.read(1)
                if not b:
                    break
                marker = b[0]
                if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                    continue
                size = struct.unpack('>H', f.read(2))[0]
                if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                    h, w = struct.unpack('>xHH', f.read(5))
                    return w, h
                f.seek(size - 2, 1)
    raise ValueError(f'{path}: not a PNG, JPEG, GIF or WebP picture, or the file is damaged')


def find_chrome():
    """A Chromium-based browser's executable, or None.

    Looks at DECK_CHROME, then PATH, then the usual install places on macOS, Windows and Linux, then the
    Chromium that Playwright downloads.
    """
    env = os.environ.get('DECK_CHROME')
    if env:
        return env if os.path.exists(env) else None
    for name in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome', 'msedge'):
        p = shutil.which(name)
        if p:
            return p
    home = pathlib.Path.home()
    places = []
    for root in ('/Applications', str(home / 'Applications')):
        places += [f'{root}/Google Chrome.app/Contents/MacOS/Google Chrome',
                   f'{root}/Chromium.app/Contents/MacOS/Chromium',
                   f'{root}/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']
    for root in (os.environ.get('PROGRAMFILES', ''), os.environ.get('PROGRAMFILES(X86)', ''), os.environ.get('LOCALAPPDATA', '')):
        if root:
            places += [f'{root}/Google/Chrome/Application/chrome.exe', f'{root}/Microsoft/Edge/Application/msedge.exe']
    for cache in (home / 'Library/Caches/ms-playwright', home / '.cache/ms-playwright',
                  pathlib.Path(os.environ.get('LOCALAPPDATA', home)) / 'ms-playwright'):
        places += sorted(glob.glob(str(cache / 'chromium-*/chrome-*/*.app/Contents/MacOS/*')), reverse=True)
        places += sorted(glob.glob(str(cache / 'chromium-*/chrome-*/chrome')), reverse=True)
        places += sorted(glob.glob(str(cache / 'chromium-*/chrome-*/chrome.exe')), reverse=True)
    for p in places:
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return None


def need_chrome():
    p = find_chrome()
    if not p:
        raise Missing(f'No browser found. Install {INSTALL["chrome"]}.')
    return p


def ensure_ignored(folder, lines):
    """Add each line to folder/.gitignore if it is not there yet; the rest of the file is kept."""
    f = pathlib.Path(folder) / '.gitignore'
    have = f.read_text().splitlines() if f.exists() else []
    add = [l for l in lines if l not in have]
    if add:
        text = '\n'.join(have + add) + '\n'
        f.write_text(text.lstrip('\n'))


def data_dir(name):
    """A per-user folder for downloaded models: $XDG_DATA_HOME/<name>, else ~/.local/share/<name>."""
    return pathlib.Path(os.environ.get('XDG_DATA_HOME') or pathlib.Path.home() / '.local/share') / name


def cache_dir(name):
    """A per-user folder for things built once and reused: $XDG_CACHE_HOME/<name>, else ~/.cache/<name>."""
    return pathlib.Path(os.environ.get('XDG_CACHE_HOME') or pathlib.Path.home() / '.cache') / name


if __name__ == '__main__':   # imported, not run: say how to use it
    print(__doc__)
