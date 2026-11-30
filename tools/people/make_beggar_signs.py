"""The beggars' cardboard signs (30 Nov; Yasin: "give some funny posters in beggars hands, like 'can't get it up, need
viagra money' or 'I'll be honest I need wine money'"): one 1024 x 1024 atlas, 2 columns x 4 rows of 512 x 256 signs
(torn brown cardboard, black marker), read by CityCrowd (native/src/city_crowd_extra.cpp: one batch for every sign).
A beggar's sign is fixed by who he is. To change a line: edit LINES and run this again (the order is the cell).
    python3 -I tools/people/make_beggar_signs.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'assets', 'people', 'signs', 'beggar_signs.png')
FONT = os.path.join(ROOT, 'ui', 'fonts', 'Nunito.ttf')

LINES = [
    "CAN'T GET IT UP\nNEED VIAGRA MONEY",
    "I'LL BE HONEST\nI NEED WINE MONEY",
    "WHY LIE?\nIT'S FOR BEER",
    "ALIENS STOLE\nMY WALLET",
    "WIFE LEFT ME\nTOOK THE DOG\nMISS THE DOG",
    "WILL NOT WORK\nFOR FOOD",
    "SMILE IF YOU\nHAVE A DOLLAR",
    "SAVING UP\nFOR A YACHT",
]
W, H = 512, 256


def sign(text, seed):
    rnd = random.Random(seed)
    img = Image.new('RGB', (W, H), (60, 60, 60))
    d = ImageDraw.Draw(img)
    # the cardboard: a torn edge, a brown with blotches and the corrugation's faint lines
    base = (176 + rnd.randint(-10, 10), 136 + rnd.randint(-10, 8), 88 + rnd.randint(-8, 8))
    pts = []
    for k in range(24):
        t = k / 24.0
        if t < 0.25: x, y = t / 0.25 * W, 0
        elif t < 0.5: x, y = W, (t - 0.25) / 0.25 * H
        elif t < 0.75: x, y = W - (t - 0.5) / 0.25 * W, H
        else: x, y = 0, H - (t - 0.75) / 0.25 * H
        pts.append((min(max(x + rnd.uniform(-7, 7), 4), W - 4), min(max(y + rnd.uniform(-7, 7), 4), H - 4)))
    d.polygon(pts, fill=base)
    for k in range(40):
        cx, cy, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(10, 50)
        sh = rnd.randint(-18, 10)
        d.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6], fill=(base[0] + sh, base[1] + sh, base[2] + sh))
    for y in range(6, H, 9):
        d.line([(0, y), (W, y)], fill=(base[0] - 12, base[1] - 12, base[2] - 10), width=1)
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    # the marker: big, uneven, a little crooked
    lines = text.split('\n')
    size = 52 if len(lines) <= 2 else 42
    txt = Image.new('L', (W, H), 0)
    td = ImageDraw.Draw(txt)

    def font_of(sz):
        f = ImageFont.truetype(FONT, sz)
        try: f.set_variation_by_axes([900])
        except Exception: pass
        return f
    font = font_of(size)
    while size > 20 and max(td.textlength(ln, font=font) for ln in lines) > W - 56:   # (the whole line on the card)
        size -= 2; font = font_of(size)
    total = len(lines) * (size + 8)
    y = (H - total) / 2
    for ln in lines:
        w = td.textlength(ln, font=font)
        x = (W - w) / 2 + rnd.uniform(-10, 10)
        td.text((x, y + rnd.uniform(-3, 3)), ln, font=font, fill=255)
        y += size + 8
    txt = txt.rotate(rnd.uniform(-4, 4), resample=Image.BICUBIC, center=(W / 2, H / 2))
    ink = Image.new('RGB', (W, H), (22, 20, 24))
    img.paste(ink, (0, 0), txt)
    return img


def main():
    atlas = Image.new('RGB', (1024, 1024), (60, 60, 60))
    for k, t in enumerate(LINES[:8]):
        atlas.paste(sign(t, 1000 + k), ((k % 2) * W, (k // 2) * H))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    atlas.save(OUT)
    print('SIGNS %d signs -> %s' % (len(LINES[:8]), os.path.relpath(OUT, ROOT)))


if __name__ == '__main__':
    main()
