"""Before / after picture pairs of one switch (30 Nov, building LOD; reports/BUILDING SHADER LOD.md).

Reads the shots of two runs of tools/city/look/look_shots.gd that differ only in one switch (file names ending in
_<tag>0 / _<tag>1, e.g. _bldglod0 / _bldglod1), and writes into OUT:
  - stats.txt: per pair the mean and largest difference (0-255) and the share of pixels that differ by more than 2, 4
    and 8 steps (of 255), in the whole picture and in its centre (the facade the camera looks at)
  - sheet_<view>_<time>.jpg: one row per distance: before | after | difference x8 (black = the same)
  - crop_<view>_d<dist>_<time>.png: the picture's centre at 2x (nearest), before | after | difference x8
Run:  python3 -I tools/city/look/compare_pairs.py SHOTS_DIR OUT_DIR [--tag=bldglod] [--crop=360x220] [--sheetw=780]
"""
import os
import re
import sys

import numpy as np
from PIL import Image


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    src, out = args[0], args[1]
    tag = opts.get("tag", "bldglod")
    cw, ch = (int(v) for v in opts.get("crop", "360x220").split("x"))
    sheet_w = int(opts.get("sheetw", "780"))
    os.makedirs(out, exist_ok=True)
    pat = re.compile(r"^(?P<view>.+?)(_d(?P<dist>\d+))?_(?P<time>[a-z]+)_" + tag + r"(?P<on>[01])\.(png|jpg)$")
    pairs = {}
    for f in sorted(os.listdir(src)):
        m = pat.match(f)
        if m:
            pairs.setdefault((m["view"], m["time"], int(m["dist"] or 0)), {})[m["on"]] = os.path.join(src, f)
    lines = ["# %s: off (0) against on (1). diff = |after - before| per channel, 0-255; share of pixels over 2 / 4 / 8 steps" % tag,
             "%-28s %5s %8s | %-28s | %-28s" % ("view_time", "dist", "", "whole picture: mean max >2 >4 >8", "centre crop: mean max >2 >4 >8")]
    rows = {}
    for (view, time, dist), pr in sorted(pairs.items()):
        if "0" not in pr or "1" not in pr:
            continue
        a = np.asarray(Image.open(pr["0"]).convert("RGB")).astype(np.int16)
        b = np.asarray(Image.open(pr["1"]).convert("RGB")).astype(np.int16)
        d = np.abs(b - a).max(axis=2)
        h, w = d.shape
        y0, x0 = h // 2 - ch // 2, w // 2 - cw // 2
        dc = d[y0:y0 + ch, x0:x0 + cw]

        def st(x):
            return "%5.2f %3d %5.1f%% %5.1f%% %5.1f%%" % (x.mean(), x.max(), (x > 2).mean() * 100, (x > 4).mean() * 100, (x > 8).mean() * 100)
        lines.append("%-28s %4dm %8s | %s | %s" % (view + "_" + time, dist, "", st(d), st(dc)))
        amp = np.clip(d * 8, 0, 255).astype(np.uint8)
        trip = [Image.fromarray(a.astype(np.uint8)), Image.fromarray(b.astype(np.uint8)), Image.fromarray(amp).convert("RGB")]
        rows.setdefault((view, time), []).append((dist, trip))
        crop = Image.new("RGB", (cw * 2 * 3 + 8, ch * 2), (255, 255, 255))
        for i, im in enumerate(trip):
            c = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((cw * 2, ch * 2), Image.NEAREST)
            crop.paste(c, (i * (cw * 2 + 4), 0))
        crop.save(os.path.join(out, ("crop_%s_d%02d_%s.png" % (view, dist, time)) if dist else ("crop_%s_%s.png" % (view, time))))
    for (view, time), rr in rows.items():
        tw = sheet_w
        th = int(rr[0][1][0].height * tw / rr[0][1][0].width)
        sheet = Image.new("RGB", (tw * 3 + 8, th * len(rr) + 2 * (len(rr) - 1)), (255, 255, 255))
        for j, (dist, trip) in enumerate(sorted(rr, key=lambda r: r[0])):
            for i, im in enumerate(trip):
                sheet.paste(im.resize((tw, th), Image.LANCZOS), (i * (tw + 4), j * (th + 2)))
        sheet.save(os.path.join(out, "sheet_%s_%s.jpg" % (view, time)), quality=88)
    with open(os.path.join(out, "stats.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
