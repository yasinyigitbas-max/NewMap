#!/usr/bin/env python3
"""Facing audit sheets (29 Nov 2026): puts facing_audit.gd's pictures together, 8 props a sheet, one row a prop, the
four sides as columns, the prop's name and what its slot needs at the arrow (+Z) side.
  python3 -I tools/city/rooms/builtin/facing_sheets.py IN_DIR OUT_DIR [prop,prop,...]   (default: every prop of the sets)
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
SETS = os.path.join(ROOT, "map_dc/coronado/city_kit/interiors/builtin/furniture_sets.json")
# what the arrow (+Z) side must be, by slot type (builtin_lib._facing_bay: a slot's +Z points at the prop's user)
NEED = {
    "counter": "customer side", "till": "customer side (the side the customer sees)", "desk": "sitter's side (knee-hole)",
    "staff": "seat front", "visitor": "seat front", "seat": "seat front", "desk_users": "seat front", "row": "seat front",
    "waiting": "seat front", "booth": "seat front", "station": "client's front (seat front)",
    "back": "into the room (its usable face)", "shelf": "into the room (its usable face)", "board": "into the room (the face)",
    "decor": "into the room (the face)", "front": "toward the audience", "island": "shopper side",
    "big": "user side", "table": "any (symmetric)", "top": "toward the viewer", "plant": "any", "bin": "opening / front",
    "queue": "any", }

def main() -> None:
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    sets = json.load(open(SETS))["sets"]
    use = {}
    for st in sets.values():
        for slot, lst in st.items():
            if slot.startswith("_") or slot == "required" or not isinstance(lst, list): continue
            for p in lst: use.setdefault(p, set()).add(slot)
    want = sys.argv[3].split(",") if len(sys.argv) > 3 else list(use)
    names = sorted(n for n in set(want) if os.path.exists(os.path.join(src, n + "_z.png")))
    try:
        font = ImageFont.truetype(os.path.join(ROOT, "ui/fonts/Overpass.ttf"), 22)
        small = ImageFont.truetype(os.path.join(ROOT, "ui/fonts/Overpass.ttf"), 17)
    except OSError:
        font = small = ImageFont.load_default()
    cell, lab, per = 240, 300, 8
    cols = [("z", "+Z (ARROW side)"), ("x", "+X"), ("nz", "-Z (back)"), ("nx", "-X")]
    for si in range(0, len(names), per):
        chunk = names[si:si + per]
        im = Image.new("RGB", (lab + cell * 4, 34 + cell * len(chunk)), (250, 250, 250))
        d = ImageDraw.Draw(im)
        for ci, (_, t) in enumerate(cols): d.text((lab + ci * cell + 8, 6), t, fill=(0, 0, 0), font=font)
        for ri, n in enumerate(chunk):
            y = 34 + ri * cell
            d.text((8, y + 10), "%d. %s" % (si + ri + 1, n), fill=(0, 0, 0), font=font)
            yy = y + 44
            for s in sorted(use.get(n, [])):
                d.text((8, yy), "%s: %s" % (s, NEED.get(s, "?")), fill=(60, 60, 60), font=small); yy += 22
            for ci, (k, _) in enumerate(cols):
                p = Image.open(os.path.join(src, "%s_%s.png" % (n, k))).resize((cell - 4, cell - 4))
                im.paste(p, (lab + ci * cell + 2, y + 2))
            d.line([(0, y), (im.width, y)], fill=(160, 160, 160), width=2)
        im.save(os.path.join(out, "facing_%02d.jpg" % (si // per + 1)), quality=88)
    print("sheets", (len(names) + per - 1) // per, "props", len(names))

if __name__ == "__main__":
    main()
