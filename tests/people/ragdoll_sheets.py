"""Frame sheets of the graded reactions (30 Nov 2026, reports/RAGDOLL STUDY.md).

    python3 -I tests/people/ragdoll_sheets.py <frames dir> <out dir>

<frames dir> holds <case>_<k>.png from tests/people/test_ragdoll.gd -- --shots=DIR (one picture every 0.25 s of each
case, from the person's right). Each case becomes one sheet at full size: 4 frames across, the time under each.
"""
import os
import sys
from collections import defaultdict

from PIL import Image, ImageDraw

STEP = 0.25
COLS = 4


def main() -> None:
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    cases = defaultdict(list)
    for f in sorted(os.listdir(src)):
        if not f.endswith(".png") or "_" not in f:
            continue
        name, k = f[:-4].rsplit("_", 1)
        if k.isdigit():
            cases[name].append((int(k), os.path.join(src, f)))
    for name, frames in sorted(cases.items()):
        frames.sort()
        if len(frames) < 4:
            print("SHEETS skip %s: %d frames" % (name, len(frames)))
            continue
        first = Image.open(frames[0][1])
        w, h = first.size
        rows = (len(frames) + COLS - 1) // COLS
        bar = 26
        sheet = Image.new("RGB", (w * COLS, (h + bar) * rows + 40), (24, 24, 24))
        d = ImageDraw.Draw(sheet)
        d.text((10, 12), "%s  (a frame every %.2f s, from his right)" % (name, STEP), fill=(240, 240, 240))
        for i, (k, path) in enumerate(frames):
            im = Image.open(path).convert("RGB")
            x, y = (i % COLS) * w, 40 + (i // COLS) * (h + bar)
            sheet.paste(im, (x, y))
            d.text((x + 8, y + h + 6), "t = %.2f s" % (k * STEP), fill=(230, 230, 230))
        p = os.path.join(out, name + ".png")
        sheet.save(p, optimize=True)
        print("SHEETS %s: %d frames -> %s" % (name, len(frames), p))


if __name__ == "__main__":
    main()
