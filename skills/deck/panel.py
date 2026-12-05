"""The box of the same-coloured panel around a text box: what a {'panel': text} zoom fills the frame with.

  panel.py <picture> <x> <y> <w> <h>      prints [x, y, w, h] as JSON

Used by video.py in-process. Needs numpy, and ffmpeg/ffprobe to decode the picture (any format ffmpeg reads).
"""
import json
import subprocess
import sys
from collections import deque


def panel(pic, box):
    """[x, y, w, h] of the region of the text's background colour that holds box; the box itself if there is none."""
    import numpy as np
    bx, by, bw, bh = map(float, box)
    probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height',
                            '-of', 'csv=p=0', str(pic)], check=True, capture_output=True, text=True).stdout.split(',')
    W, H = int(probe[0]), int(probe[1])
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(pic), '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         check=True, capture_output=True).stdout
    img = np.frombuffer(raw, np.uint8)[:W * H * 3].reshape(H, W, 3).astype(int)
    S = 2                                   # work at half size: fast enough, and panels are large
    small = img[::S, ::S]
    h, w = small.shape[:2]
    x0, y0, x1, y1 = int(bx / S), int(by / S), int((bx + bw) / S), int((by + bh) / S)
    patch = small[y0:y1 + 1, x0:x1 + 1].reshape(-1, 3)
    if not len(patch):
        return [bx, by, bw, bh]
    cols, counts = np.unique(patch, axis=0, return_counts=True)
    bg = cols[counts.argmax()]              # the commonest colour under the text is its background
    same = np.abs(small - bg).sum(axis=2) < 40
    for _ in range(3):                      # erode, so thin lines of the same colour don't join panels
        e = same.copy()
        e[1:] &= same[:-1]; e[:-1] &= same[1:]; e[:, 1:] &= same[:, :-1]; e[:, :-1] &= same[:, 1:]
        same = e
    seen = np.zeros_like(same)
    q = deque((y, x) for y in range(max(0, y0 - 6), min(h, y1 + 7)) for x in range(max(0, x0), min(w, x1 + 1)) if same[y, x])
    for p in q:
        seen[p] = True
    while q:
        y, x = q.popleft()
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= ny < h and 0 <= nx < w and same[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True; q.append((ny, nx))
    ys, xs = np.nonzero(seen)
    if not len(xs):                         # no panel around it: the text itself
        return [bx, by, bw, bh]
    G = 3 + 1                               # grow back what the erosion took
    x, y = max(0, (xs.min() - G) * S), max(0, (ys.min() - G) * S)
    return [int(x), int(y), int(min(W, (xs.max() + 1 + G) * S) - x), int(min(H, (ys.max() + 1 + G) * S) - y)]


if __name__ == '__main__':
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    print(json.dumps(panel(sys.argv[1], sys.argv[2:6])))
