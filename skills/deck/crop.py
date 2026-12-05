#!/usr/bin/env python3
"""Crop a picture to a box measured from its top-left corner.

  crop.py <in> <out> <x> <y> <w> <h>

Coordinates are pixels of the picture as it is on disk. A box that runs off the picture is an error, not
silently moved. Uses ffmpeg, so it behaves the same on every platform (macOS `sips --cropOffset` does not count
from the corner: an offset of 0 0 centres the crop).
"""
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import Missing, fail, image_size, need  # noqa: E402

if len(sys.argv) != 7:
    sys.exit(__doc__)
src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
try:
    x, y, w, h = (int(float(v)) for v in sys.argv[3:7])
    iw, ih = image_size(src)
    ffmpeg = need('ffmpeg')
except (ValueError, OSError, Missing) as e:
    fail(e)
if w <= 0 or h <= 0 or x < 0 or y < 0 or x + w > iw or y + h > ih:
    fail(f'box {x},{y} {w}x{h} is not inside the picture ({iw}x{ih})')
subprocess.run([ffmpeg, '-v', 'error', '-y', '-i', str(src), '-vf', f'crop={w}:{h}:{x}:{y}', '-frames:v', '1',
                '-q:v', '2', '-update', '1', str(dst)], check=True)
print(f'{dst}  {w}x{h}')
