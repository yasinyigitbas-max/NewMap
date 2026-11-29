#!/usr/bin/env python3
"""Chain brand artwork for the hand-made shop rooms (29 Nov 2026, Yasin: "make the shops that we do keep parody places
... complete with their signs and stuff"; "design their shop signs too, not only with texts but with logos of the
place"). Each chain is drawn here by hand in code - shapes, colours, words - once, and every branch, sign, menu board
and uniform uses the same pictures:
  map_dc/coronado/city_kit/interiors/brands/<chain>/<piece>.png
Fonts: the project's own OFL fonts only (ui/fonts). Drawn at 4x and scaled down (smooth edges).
  python3 -I tools/city/rooms/brands/brand_art.py [chain]
Menus are A1 English on purpose (an English-learning game): short item names, prices in dollars and cents.
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
OUT = os.path.join(ROOT, "map_dc/coronado/city_kit/interiors/brands")
FONT = os.path.join(ROOT, "ui/fonts/Overpass.ttf")
FONT2 = os.path.join(ROOT, "ui/fonts/Nunito.ttf")
SS = 4  # supersampling


def font(size, weight="Bold", path=FONT):
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def canvas(w, h, bg=(0, 0, 0, 0)):
    im = Image.new("RGBA", (w * SS, h * SS), bg)
    return im, ImageDraw.Draw(im)


def done(im, path, w, h, rgb=False):
    im = im.resize((w, h), Image.LANCZOS)
    if rgb:
        im = im.convert("RGB")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    print("BRAND", os.path.relpath(path, ROOT), im.size)


def text_c(d, xy, s, f, fill, anchor="mm", stroke=0, stroke_fill=None):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)


def text_fit(d, s, weight, max_w, start, path=FONT):
    sz = start
    while sz > 8:
        f = font(sz, weight, path)
        if d.textlength(s, font=f) <= max_w:
            return f
        sz -= 2
    return font(8, weight, path)


def ring_text(im, cx, cy, r, s, f, fill, start_deg, span_deg, upright=True):
    """letters along a circle (clockwise from start_deg, 0 = top), each one turned to the circle"""
    n = len(s)
    for i, ch in enumerate(s):
        a = start_deg + span_deg * (i + 0.5) / n
        rad = math.radians(a)
        x = cx + r * math.sin(rad)
        y = cy - r * math.cos(rad)
        g = Image.new("RGBA", (f.size * 2, f.size * 2), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gd.text((f.size, f.size), ch, font=f, fill=fill, anchor="mm")
        rot = -a if upright else 180 - a
        g = g.rotate(rot, resample=Image.BICUBIC)
        im.alpha_composite(g, (int(x - f.size), int(y - f.size)))


def star(d, cx, cy, r, fill, inner=0.45, rot=0.0):
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * inner
        a = math.radians(rot + k * 36)
        pts.append((cx + rr * math.sin(a), cy - rr * math.cos(a)))
    d.polygon(pts, fill=fill)


# ============================================================================================================ STARDUCKS
# Coffee chain. Green and cream, a gold star: a duck in a star crown inside a ring badge. The parody: a duck, not a
# siren; "Quack open your day"; cup sizes Duckling / Duck / Big Duck.
SD_GREEN = hexc("#136B45")
SD_DARK = hexc("#0B3D2A")
SD_CREAM = hexc("#F4EDE1")
SD_GOLD = hexc("#E2B13C")
SD_BLACK = hexc("#1B1F1D")
SD_WOOD = hexc("#6B4A2F")


def sd_duck(d, cx, cy, s, col, bg):
    """the duck, a bust looking right: a round head, a short rounded bill with a smile line, an eye with a shine,
    a full chest with a wing, a crown band with three stars (the middle star is drawn gold by sd_logo)"""
    lw = max(2, int(0.035 * s))
    # chest and wing
    d.ellipse([cx - 0.72 * s, cy + 0.22 * s, cx + 0.62 * s, cy + 1.4 * s], fill=col)
    # the wing: a leaf shape on the chest, tip to the back (left), tilted up a little
    pts = []
    L, Hh, x0, y0, tilt = 0.62 * s, 0.17 * s, cx + 0.3 * s, cy + 0.68 * s, math.radians(-14)
    for k in range(25):
        t = k / 24.0
        pts.append((-L * t, -Hh * math.sin(math.pi * t) * (1.0 - 0.35 * t)))
    for k in range(25):
        t = 1.0 - k / 24.0
        pts.append((-L * t, Hh * 0.55 * math.sin(math.pi * t)))
    pts = [(x0 + px * math.cos(tilt) - py * math.sin(tilt), y0 + px * math.sin(tilt) + py * math.cos(tilt)) for px, py in pts]
    d.line(pts + [pts[0]], fill=bg, width=lw, joint="curve")
    # neck and head
    d.rectangle([cx - 0.3 * s, cy + 0.0 * s, cx + 0.2 * s, cy + 0.45 * s], fill=col)
    d.ellipse([cx - 0.42 * s, cy - 0.52 * s, cx + 0.34 * s, cy + 0.24 * s], fill=col)
    # bill: a rounded block, its top a little higher at the head
    d.rounded_rectangle([cx + 0.16 * s, cy - 0.1 * s, cx + 0.66 * s, cy + 0.13 * s], radius=0.115 * s, fill=col)
    d.arc([cx + 0.3 * s, cy - 0.05 * s, cx + 0.62 * s, cy + 0.09 * s], 10, 170, fill=bg, width=lw)
    # eye with a shine
    d.ellipse([cx - 0.02 * s, cy - 0.3 * s, cx + 0.16 * s, cy - 0.12 * s], fill=bg)
    d.ellipse([cx + 0.07 * s, cy - 0.27 * s, cx + 0.12 * s, cy - 0.22 * s], fill=col)
    # crown band and three stars
    d.rounded_rectangle([cx - 0.34 * s, cy - 0.66 * s, cx + 0.24 * s, cy - 0.53 * s], radius=0.04 * s, fill=col)
    for k, (dx, r) in enumerate([(-0.26, 0.1), (-0.05, 0.14), (0.15, 0.1)]):
        star(d, cx + dx * s, cy - (0.8 if k == 1 else 0.75) * s, r * s, col)


def sd_logo(size=1024, path=None, plain=False):
    w = size
    im, d = canvas(w, w)
    W = w * SS
    c = W / 2
    # ring badge: dark outer, cream line, green field
    d.ellipse([0, 0, W - 1, W - 1], fill=SD_DARK)
    d.ellipse([W * 0.035, W * 0.035, W * 0.965, W * 0.965], fill=SD_GREEN)
    d.ellipse([W * 0.215, W * 0.215, W * 0.785, W * 0.785], fill=SD_CREAM)
    d.ellipse([W * 0.235, W * 0.235, W * 0.765, W * 0.765], fill=SD_GREEN)
    if not plain:
        f = font(int(W * 0.105), "Black")
        ring_text(im, c, c, W * 0.395, "STARDUCKS", f, SD_CREAM, -76, 152)
        ring_text(im, c, c, W * 0.395, "COFFEE", f, SD_CREAM, 180 + 52, -104, upright=False)
        d = ImageDraw.Draw(im)
        for a in (-90, 90):   # two gold stars between the words
            rad = math.radians(a)
            star(d, c + W * 0.395 * math.sin(rad), c - W * 0.395 * math.cos(rad), W * 0.045, SD_GOLD)
    S = W * 0.27; dx, dy = c - W * 0.03, c + W * 0.0
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    sd_duck(ld, dx, dy, S, SD_CREAM, SD_GREEN)
    star(ld, dx - 0.05 * S, dy - 0.8 * S, 0.14 * S, SD_GOLD)      # the middle star of the crown in gold
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).ellipse([W * 0.235, W * 0.235, W * 0.765, W * 0.765], fill=255)
    clip = Image.new("RGBA", im.size, (0, 0, 0, 0)); clip.paste(lay, (0, 0), Image.composite(lay.getchannel("A"), mask, mask))
    im.alpha_composite(clip)
    d = ImageDraw.Draw(im)
    done(im, path or os.path.join(OUT, "starducks/logo.png"), w, w)
    return im


def sd_board(path, w, h, word="STARDUCKS", sub="COFFEE", logo_side="left"):
    """a fascia board: green, a cream border, the badge, the wordmark and a gold sub-line"""
    im, d = canvas(w, h, SD_GREEN)
    W, H = w * SS, h * SS
    b = max(3 * SS, int(H * 0.06))
    d.rectangle([b, b, W - b - 1, H - b - 1], outline=SD_CREAM, width=max(SS, int(b * 0.45)))
    lg = Image.open(os.path.join(OUT, "starducks/logo.png")).resize((int(H * 0.82), int(H * 0.82)), Image.LANCZOS)
    lg = lg.resize((lg.width, lg.height))
    pad = int(H * 0.09)
    if logo_side == "left":
        im.alpha_composite(lg, (pad + b, (H - lg.height) // 2))
        x0 = pad + b + lg.width + pad
    else:
        x0 = b + pad
    x1 = W - b - pad
    f = text_fit(d, word, "Black", (x1 - x0), int(H * 0.56))
    fs = font(int(f.size * 0.36), "Bold")
    tw = d.textlength(word, font=f)
    cx = (x0 + x1) / 2
    text_c(d, (cx, H * 0.43), word, f, SD_CREAM)
    if sub:
        # gold sub-line between two short rules
        sw = d.textlength(sub, font=fs)
        y = H * 0.78
        text_c(d, (cx, y), sub, fs, SD_GOLD)
        for sgn in (-1, 1):
            xa = cx + sgn * (sw / 2 + H * 0.06)
            xb = cx + sgn * min(tw / 2, sw / 2 + H * 0.5)
            d.line([xa, y, xb, y], fill=SD_GOLD, width=max(SS, int(H * 0.025)))
    done(im, path, w, h, rgb=True)


def sd_band(path, w, h):
    """the long box sign over the awnings: green, a cream line top and bottom, the badge at both ends, the wordmark in
    the middle with COFFEE in gold after it"""
    im, d = canvas(w, h, SD_GREEN)
    W, H = w * SS, h * SS
    d.rectangle([0, H * 0.07, W, H * 0.11], fill=SD_CREAM); d.rectangle([0, H * 0.89, W, H * 0.93], fill=SD_CREAM)
    lg = Image.open(os.path.join(OUT, "starducks/logo.png")).resize((int(H * 0.9), int(H * 0.9)), Image.LANCZOS)
    for x in (int(H * 0.35), int(W - H * 0.35 - lg.width)):
        im.alpha_composite(lg, (x, int(H * 0.05)))
    f = font(int(H * 0.62), "Black"); f2 = font(int(H * 0.46), "Black")
    t1, t2 = "STARDUCKS", "COFFEE"
    gap = H * 0.4
    tw = d.textlength(t1, font=f) + gap + d.textlength(t2, font=f2)
    x0 = (W - tw) / 2
    d.text((x0, H * 0.53), t1, font=f, fill=SD_CREAM, anchor="lm")
    x1 = x0 + d.textlength(t1, font=f) + gap
    star(d, x1 - gap / 2, H * 0.5, H * 0.13, SD_GOLD)
    d.text((x1, H * 0.55), t2, font=f2, fill=SD_GOLD, anchor="lm")
    done(im, path, w, h, rgb=True)


def sd_menu(path, title, items, note=None, w=840, h=560):
    """a menu board: dark green, cream letters, a gold title, dotted leaders to the prices"""
    im, d = canvas(w, h, SD_DARK)
    W, H = w * SS, h * SS
    m = int(W * 0.05)
    d.rectangle([m * 0.35, m * 0.35, W - m * 0.35, H - m * 0.35], outline=SD_WOOD, width=int(m * 0.3))
    ft = font(int(H * 0.11), "Black")
    text_c(d, (W / 2, H * 0.13), title, ft, SD_GOLD)
    star(d, W / 2 - d.textlength(title, font=ft) / 2 - H * 0.07, H * 0.13, H * 0.03, SD_GOLD)
    star(d, W / 2 + d.textlength(title, font=ft) / 2 + H * 0.07, H * 0.13, H * 0.03, SD_GOLD)
    n = len(items)
    top, bot = H * 0.26, H * (0.86 if note else 0.93)
    step = (bot - top) / n
    fi = font(int(min(step * 0.56, H * 0.075)), "SemiBold")
    for i, (name, price) in enumerate(items):
        y = top + step * (i + 0.5)
        d.text((m * 1.6, y), name, font=fi, fill=SD_CREAM, anchor="lm")
        d.text((W - m * 1.6, y), price, font=fi, fill=SD_CREAM, anchor="rm")
        x0 = m * 1.6 + d.textlength(name, font=fi) + H * 0.02
        x1 = W - m * 1.6 - d.textlength(price, font=fi) - H * 0.02
        x = x0
        while x < x1:
            d.ellipse([x, y + H * 0.012, x + H * 0.008, y + H * 0.02], fill=(244, 237, 225, 150))
            x += H * 0.025
    if note:
        fn = font(int(H * 0.05), "Regular")
        text_c(d, (W / 2, H * 0.92), note, fn, SD_GOLD)
    done(im, path, w, h, rgb=True)


def sd_mural(path, w=1600, h=640):
    """the brand wall: cream, a big badge, the slogan in green, a row of cups"""
    im, d = canvas(w, h, SD_CREAM)
    W, H = w * SS, h * SS
    # soft stripes like a painted wall
    for k in range(0, W, int(W / 40)):
        d.line([k, 0, k, H], fill=(236, 226, 210, 255), width=int(W / 160))
    lg = Image.open(os.path.join(OUT, "starducks/logo.png")).resize((int(H * 0.8), int(H * 0.8)), Image.LANCZOS)
    im.alpha_composite(lg, (int(H * 0.12), int(H * 0.1)))
    x0 = H * 1.05
    f1 = text_fit(d, "Quack open your day.", "Black", W - x0 - H * 0.12, int(H * 0.2))
    d.text((x0, H * 0.36), "Quack open your day.", font=f1, fill=SD_GREEN, anchor="lm")
    f2 = text_fit(d, "Good coffee. Good people. Since 1987.", "SemiBold", W - x0 - H * 0.12, int(H * 0.085))
    d.text((x0, H * 0.56), "Good coffee. Good people. Since 1987.", font=f2, fill=SD_DARK, anchor="lm")
    # three cups: Duckling, Duck, Big Duck
    fx = font(int(H * 0.05), "Bold")
    for k, (name, s) in enumerate([("DUCKLING", 0.55), ("DUCK", 0.7), ("BIG DUCK", 0.85)]):
        cx = x0 + H * 0.12 + (W - x0 - H * 0.6) * k / 2.6
        ch = H * 0.24 * s
        cw = ch * 0.7
        yb = H * 0.85
        d.polygon([(cx - cw / 2, yb - ch), (cx + cw / 2, yb - ch), (cx + cw * 0.38, yb), (cx - cw * 0.38, yb)], fill=(255, 255, 255, 255), outline=SD_DARK)
        d.rectangle([cx - cw * 0.55, yb - ch - ch * 0.12, cx + cw * 0.55, yb - ch], fill=SD_DARK)
        d.ellipse([cx - cw * 0.22, yb - ch * 0.66, cx + cw * 0.22, yb - ch * 0.22], fill=SD_GREEN)
        d.text((cx, yb + H * 0.025), name, font=fx, fill=SD_DARK, anchor="mt")
    done(im, path, w, h, rgb=True)


def sd_hanging(path, text, w=720, h=180):
    im, d = canvas(w, h, SD_GREEN)
    W, H = w * SS, h * SS
    d.rectangle([H * 0.06, H * 0.06, W - H * 0.06, H - H * 0.06], outline=SD_CREAM, width=int(H * 0.035))
    f = text_fit(d, text, "Black", W - H * 1.6, int(H * 0.5))
    star(d, H * 0.45, H / 2, H * 0.15, SD_GOLD)
    star(d, W - H * 0.45, H / 2, H * 0.15, SD_GOLD)
    text_c(d, (W / 2, H * 0.5), text, f, SD_CREAM)
    done(im, path, w, h, rgb=True)


def sd_door_plate(path, top, bottom, w=360, h=240):
    """a small plate for a door: a word and a second line (cream on dark green)"""
    im, d = canvas(w, h, SD_DARK)
    W, H = w * SS, h * SS
    d.rectangle([H * 0.05, H * 0.05, W - H * 0.05, H - H * 0.05], outline=SD_GOLD, width=int(H * 0.03))
    f1 = text_fit(d, top, "Black", W * 0.82, int(H * 0.34))
    f2 = text_fit(d, bottom, "SemiBold", W * 0.82, int(H * 0.17))
    text_c(d, (W / 2, H * 0.42), top, f1, SD_CREAM)
    text_c(d, (W / 2, H * 0.74), bottom, f2, SD_GOLD)
    done(im, path, w, h, rgb=True)


def sd_counter_front(path, w=1024, h=440, badge=True):
    """the counter's customer side: vertical oak slats, a dark green kick plate, a small badge"""
    import random
    rnd = random.Random(7)
    im, d = canvas(w, h, SD_WOOD)
    W, H = w * SS, h * SS
    n = 18
    sw = W / n
    for k in range(n):
        base = 150 + rnd.randint(-14, 14)
        col = (base, int(base * 0.72), int(base * 0.48), 255)
        d.rectangle([k * sw, 0, (k + 1) * sw - SS * 3, H], fill=col)
        for g in range(5):   # grain
            gx = k * sw + rnd.uniform(0.1, 0.9) * sw
            d.line([gx, 0, gx + rnd.uniform(-8, 8) * SS, H], fill=(col[0] - 18, col[1] - 14, col[2] - 10, 255), width=SS)
    d.rectangle([0, H * 0.86, W, H], fill=SD_DARK)
    d.rectangle([0, H * 0.84, W, H * 0.86], fill=SD_GOLD)
    if badge:
        lg = Image.open(os.path.join(OUT, "starducks/logo.png")).resize((int(H * 0.42), int(H * 0.42)), Image.LANCZOS)
        im.alpha_composite(lg, (int((W - lg.width) / 2), int(H * 0.22)))
    done(im, path, w, h, rgb=True)


def sd_window(path, w=1024, h=600):
    """a window decal (alpha): the badge and the hours, cream with a thin dark edge so it reads on glass"""
    im, d = canvas(w, h)
    W, H = w * SS, h * SS
    lg = Image.open(os.path.join(OUT, "starducks/logo.png")).resize((int(H * 0.62), int(H * 0.62)), Image.LANCZOS)
    im.alpha_composite(lg, (int((W - lg.width) / 2), int(H * 0.02)))
    f1 = font(int(H * 0.085), "Black")
    f2 = font(int(H * 0.065), "Bold")
    text_c(d, (W / 2, H * 0.74), "OPEN EVERY DAY  6 AM - 9 PM", f1, SD_CREAM, stroke=int(H * 0.008), stroke_fill=SD_DARK)
    text_c(d, (W / 2, H * 0.88), "FREE WI-FI  •  COFFEE TO GO", f2, SD_CREAM, stroke=int(H * 0.007), stroke_fill=SD_DARK)
    done(im, path, w, h)


def sd_chalk(path, w=520, h=760):
    """the A-board / chalkboard of the day: hand-written look (Nunito), green frame"""
    im, d = canvas(w, h, (32, 36, 34, 255))
    W, H = w * SS, h * SS
    d.rectangle([0, 0, W - 1, H - 1], outline=SD_WOOD, width=int(W * 0.05))
    fa = font(int(W * 0.1), "Black", FONT2)
    fb = font(int(W * 0.075), "Bold", FONT2)
    fc = font(int(W * 0.065), "Regular", FONT2)
    lines = [("TODAY", fa, SD_GOLD, 0.12), ("Iced", fb, SD_CREAM, 0.27), ("Quackuccino", fb, SD_CREAM, 0.36),
             ("$4.95", fa, SD_GOLD, 0.49), ("Buy 2 muffins,", fc, SD_CREAM, 0.64), ("get 1 free!", fc, SD_CREAM, 0.72),
             ("Have a nice day :)", fc, SD_CREAM, 0.88)]
    for s, f, col, y in lines:
        text_c(d, (W / 2, H * y), s, f, col)
    star(d, W * 0.2, H * 0.12, W * 0.04, SD_GOLD)
    star(d, W * 0.8, H * 0.12, W * 0.04, SD_GOLD)
    done(im, path, w, h, rgb=True)


def sd_apron(path, w=512, h=512):
    """the apron's chest print (alpha): the badge only; the clerk tool projects it on the apron's front"""
    lg = Image.open(os.path.join(OUT, "starducks/logo.png")).resize((w, h), Image.LANCZOS)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lg.save(path)
    print("BRAND", os.path.relpath(path, ROOT), lg.size)


def starducks():
    o = os.path.join(OUT, "starducks")
    sd_logo(1024)
    sd_board(os.path.join(o, "fascia.png"), 960, 200)                 # the building's 2.48 x 0.52 m board
    sd_logo(512, os.path.join(o, "blade.png"))
    sd_band(os.path.join(o, "band_front.png"), 2440, 112)              # 12.2 x 0.56 m over the front awning
    sd_band(os.path.join(o, "band_side.png"), 1600, 112)               # 8.0 x 0.56 m over the side awning                         # the round sign over the corner door
    sd_menu(os.path.join(o, "menu_coffee.png"), "COFFEE", [
        ("Espresso", "$2.45"), ("Americano", "$2.95"), ("Cappuccino", "$3.95"), ("Latte", "$3.95"),
        ("Mocha", "$4.45"), ("Iced Quackuccino", "$4.95")], "Duckling  •  Duck  •  Big Duck  (+50¢ a size)")
    sd_menu(os.path.join(o, "menu_drinks.png"), "TEA & MORE", [
        ("Green Tea", "$2.75"), ("Black Tea", "$2.75"), ("Chai Latte", "$3.95"), ("Hot Chocolate", "$3.25"),
        ("Orange Juice", "$2.95"), ("Bottled Water", "$1.50")], "Milk: whole, low-fat, oat, soy")
    sd_menu(os.path.join(o, "menu_food.png"), "FOOD", [
        ("Croissant", "$2.95"), ("Blueberry Muffin", "$3.25"), ("Bagel & Cream Cheese", "$3.45"),
        ("Banana Bread", "$2.95"), ("Turkey Sandwich", "$6.95"), ("Fruit Cup", "$3.95")], "Ask us: \"Is it vegan?\"")
    sd_mural(os.path.join(o, "mural.png"))
    sd_hanging(os.path.join(o, "order_here.png"), "ORDER HERE")
    sd_hanging(os.path.join(o, "pickup_here.png"), "PICK UP HERE")
    sd_hanging(os.path.join(o, "restrooms.png"), "RESTROOMS  →")
    sd_window(os.path.join(o, "window.png"))
    sd_counter_front(os.path.join(o, "counter_front.png"))
    sd_counter_front(os.path.join(o, "counter_plain.png"), badge=False)
    sd_door_plate(os.path.join(o, "door_staff.png"), "STAFF ONLY", "Thank you!")
    sd_door_plate(os.path.join(o, "door_restroom.png"), "RESTROOM", "For customers")
    sd_door_plate(os.path.join(o, "door_wifi.png"), "FREE WI-FI", "Password: QUACK123")
    sd_chalk(os.path.join(o, "chalk.png"))
    sd_apron(os.path.join(o, "apron_print.png"))


# ============================================================================================================ 6 SEVEN
# The 24-hour corner store. Navy, sunshine yellow, signal red: a big yellow 6 on a navy tile, a red band with SEVEN on
# it. The parody: a number short of the real one. Signs in plain A1 English (DRINKS, SNACKS, OPEN 24 HOURS ...).
SS_NAVY = hexc("#1C2E6E")
SS_YEL = hexc("#FFC62B")
SS_RED = hexc("#E23B2E")
SS_WHITE = hexc("#FFFFFF")


def ss_logo(size=1024, path=None):
    im, d = canvas(size, size)
    W = size * SS
    d.rounded_rectangle([0, 0, W - 1, W - 1], radius=W * 0.16, fill=SS_NAVY)
    d.rounded_rectangle([W * 0.04, W * 0.04, W * 0.96, W * 0.96], radius=W * 0.13, outline=SS_WHITE, width=int(W * 0.018))
    # the red band with SEVEN
    d.polygon([(W * 0.04, W * 0.64), (W * 0.96, W * 0.56), (W * 0.96, W * 0.8), (W * 0.04, W * 0.88)], fill=SS_RED)
    f6 = font(int(W * 0.5), "Black")
    d.text((W * 0.5, W * 0.36), "6", font=f6, fill=SS_YEL, anchor="mm", stroke_width=int(W * 0.012), stroke_fill=SS_WHITE)
    fs = font(int(W * 0.17), "Black")
    g = Image.new("RGBA", (W, W), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.text((W * 0.5, W * 0.72), "SEVEN", font=fs, fill=SS_WHITE, anchor="mm")
    g = g.rotate(5, resample=Image.BICUBIC, center=(W * 0.5, W * 0.72))
    im.alpha_composite(g)
    done(im, path or os.path.join(OUT, "6seven/logo.png"), size, size)


def ss_stripes(d, W, y0, y1):
    h = (y1 - y0) / 3
    for k, c in enumerate((SS_YEL, SS_RED, SS_YEL)):
        d.rectangle([0, y0 + k * h, W, y0 + (k + 1) * h], fill=c)


def ss_band(path, w, h, sub="OPEN 24 HOURS  \u2022  7 DAYS A WEEK"):
    im, d = canvas(w, h, SS_NAVY)
    W, H = w * SS, h * SS
    ss_stripes(d, W, H * 0.84, H)
    lg = Image.open(os.path.join(OUT, "6seven/logo.png")).resize((int(H * 0.74), int(H * 0.74)), Image.LANCZOS)
    for x in (int(H * 0.12), int(W - H * 0.12 - lg.width)):
        im.alpha_composite(lg, (x, int(H * 0.05)))
    f = font(int(H * 0.52), "Black")
    t1, t2 = "6", "SEVEN"
    x0 = W / 2 - (d.textlength(t1 + " " + t2, font=f)) / 2
    d.text((x0, H * 0.36), t1, font=f, fill=SS_YEL, anchor="lm")
    d.text((x0 + d.textlength(t1 + " ", font=f), H * 0.36), t2, font=f, fill=SS_WHITE, anchor="lm")
    fs = text_fit(d, sub, "Bold", W - H * 2.2, int(H * 0.15))
    text_c(d, (W / 2, H * 0.72), sub, fs, SS_YEL)
    done(im, path, w, h, rgb=True)


def ss_hanging(path, text, color=None, w=800, h=200):
    im, d = canvas(w, h, SS_NAVY)
    W, H = w * SS, h * SS
    ss_stripes(d, W, H * 0.82, H)
    f = text_fit(d, text, "Black", W * 0.88, int(H * 0.5))
    text_c(d, (W / 2, H * 0.42), text, f, color or SS_WHITE)
    done(im, path, w, h, rgb=True)


def ss_poster(path, lines, w=600, h=840):
    """an offer poster: yellow, a red price burst, navy words"""
    im, d = canvas(w, h, SS_YEL)
    W, H = w * SS, h * SS
    d.rectangle([0, 0, W, H * 0.16], fill=SS_NAVY)
    text_c(d, (W / 2, H * 0.08), lines[0], text_fit(d, lines[0], "Black", W * 0.9, int(H * 0.09)), SS_WHITE)
    text_c(d, (W / 2, H * 0.32), lines[1], text_fit(d, lines[1], "Black", W * 0.9, int(H * 0.12)), SS_NAVY)
    d.ellipse([W / 2 - H * 0.17, H * 0.58 - H * 0.17, W / 2 + H * 0.17, H * 0.58 + H * 0.17], fill=SS_RED, outline=SS_WHITE, width=int(H * 0.012))
    text_c(d, (W / 2, H * 0.58), lines[2], text_fit(d, lines[2], "Black", H * 0.28, int(H * 0.11)), SS_WHITE)
    text_c(d, (W / 2, H * 0.86), lines[3], text_fit(d, lines[3], "Bold", W * 0.9, int(H * 0.06)), SS_NAVY)
    done(im, path, w, h, rgb=True)


def ss_notice(path, top, bottom, w=600, h=300, bg=None, fg=None):
    im, d = canvas(w, h, bg or SS_WHITE)
    W, H = w * SS, h * SS
    d.rectangle([H * 0.04, H * 0.04, W - H * 0.04, H - H * 0.04], outline=fg or SS_RED, width=int(H * 0.04))
    text_c(d, (W / 2, H * 0.4), top, text_fit(d, top, "Black", W * 0.86, int(H * 0.3)), fg or SS_RED)
    text_c(d, (W / 2, H * 0.72), bottom, text_fit(d, bottom, "Bold", W * 0.86, int(H * 0.15)), SS_NAVY)
    done(im, path, w, h, rgb=True)


def ss_window(path, w=1024, h=640):
    im, d = canvas(w, h)
    W, H = w * SS, h * SS
    lg = Image.open(os.path.join(OUT, "6seven/logo.png")).resize((int(H * 0.5), int(H * 0.5)), Image.LANCZOS)
    im.alpha_composite(lg, (int((W - lg.width) / 2), int(H * 0.02)))
    for y, t, sz in ((0.64, "OPEN 24 HOURS", 0.12), (0.8, "ATM  \u2022  ICE  \u2022  COLD DRINKS", 0.075), (0.92, "HOT COFFEE  $1.29", 0.075)):
        text_c(d, (W / 2, H * y), t, font(int(H * sz), "Black"), SS_YEL, stroke=int(H * 0.01), stroke_fill=SS_NAVY)
    done(im, path, w, h)


def sixseven():
    o = os.path.join(OUT, "6seven")
    ss_logo(1024)
    ss_band(os.path.join(o, "band_front.png"), 2240, 160)            # 11.2 x 0.8 m over the canopy
    ss_logo(512, os.path.join(o, "blade.png"))
    for nm, t in (("aisle_drinks", "DRINKS"), ("aisle_snacks", "SNACKS & CANDY"), ("aisle_food", "FOOD & MILK"),
                  ("aisle_home", "HOME & HEALTH"), ("pay_here", "PLEASE PAY HERE"), ("coffee_bar", "HOT COFFEE & HOT DOGS")):
        ss_hanging(os.path.join(o, nm + ".png"), t)
    ss_poster(os.path.join(o, "poster_coffee.png"), ["ANY SIZE", "HOT COFFEE", "$1.29", "Fresh all day and all night"])
    ss_poster(os.path.join(o, "poster_hotdog.png"), ["TODAY", "HOT DOGS", "2 for $3", "With free onions"])
    ss_poster(os.path.join(o, "poster_ice.png"), ["SUMMER", "BAG OF ICE", "$2.49", "In the freezer by the door"])
    ss_notice(os.path.join(o, "notice_id.png"), "WE CHECK ID", "Under 21? No beer, no wine.")
    ss_notice(os.path.join(o, "notice_shoes.png"), "NO SHIRT, NO SHOES", "No service. Thank you!")
    ss_notice(os.path.join(o, "notice_thanks.png"), "THANK YOU!", "Please come again.", bg=SS_NAVY, fg=SS_YEL)
    ss_window(os.path.join(o, "window.png"))


# ====================================================================================== CROWNADO ENGLISH SCHOOL
# One of a kind (a learning place, KEEP_LIST A): blue and orange, a speech bubble saying Hello!. The walls teach: the
# alphabet over the board, numbers, colours, days, classroom English.
ES_BLUE = hexc("#1F6FB2")
ES_ORANGE = hexc("#F28C28")
ES_DARK = hexc("#23303B")
ES_PAPER = hexc("#FBF7EE")


def es_logo(size=1024, path=None):
    im, d = canvas(size, size)
    W = size * SS
    d.ellipse([0, 0, W - 1, W - 1], fill=ES_BLUE)
    # the speech bubble
    d.rounded_rectangle([W * 0.18, W * 0.22, W * 0.82, W * 0.62], radius=W * 0.1, fill=ES_PAPER)
    d.polygon([(W * 0.3, W * 0.6), (W * 0.42, W * 0.6), (W * 0.26, W * 0.74)], fill=ES_PAPER)
    text_c(d, (W * 0.5, W * 0.42), "Hello!", font(int(W * 0.17), "Black"), ES_ORANGE)
    text_c(d, (W * 0.5, W * 0.8), "ENGLISH", font(int(W * 0.1), "Black"), ES_PAPER)
    done(im, path or os.path.join(OUT, "english_school/logo.png"), size, size)


def es_band(path, w, h):
    im, d = canvas(w, h, ES_BLUE)
    W, H = w * SS, h * SS
    d.rectangle([0, H * 0.86, W, H], fill=ES_ORANGE)
    lg = Image.open(os.path.join(OUT, "english_school/logo.png")).resize((int(H * 0.8), int(H * 0.8)), Image.LANCZOS)
    im.alpha_composite(lg, (int(H * 0.1), int(H * 0.04)))
    x0 = H * 1.05
    f = text_fit(d, "CROWNADO ENGLISH SCHOOL", "Black", W - x0 - H * 0.2, int(H * 0.42))
    d.text((x0, H * 0.4), "CROWNADO ENGLISH SCHOOL", font=f, fill=ES_PAPER, anchor="lm")
    f2 = text_fit(d, "Classes for adults  \u2022  Start today!", "Bold", W - x0 - H * 0.2, int(H * 0.2))
    d.text((x0, H * 0.72), "Classes for adults  \u2022  Start today!", font=f2, fill=ES_ORANGE, anchor="lm")
    done(im, path, w, h, rgb=True)


def es_strip(path, title, items, cols, w=1400, h=700, bg=None):
    """a teaching poster: a title, then a grid of words (each word: [text, colour or None])"""
    im, d = canvas(w, h, bg or ES_PAPER)
    W, H = w * SS, h * SS
    d.rectangle([0, 0, W, H * 0.17], fill=ES_BLUE)
    text_c(d, (W / 2, H * 0.085), title, text_fit(d, title, "Black", W * 0.92, int(H * 0.11)), ES_PAPER)
    rows = (len(items) + cols - 1) // cols
    cw = W / cols; ch = (H * 0.78) / rows
    fs = int(min(ch * 0.5, cw * 0.22))
    for i, it in enumerate(items):
        t, c = it if isinstance(it, tuple) else (it, None)
        cx = cw * (i % cols + 0.5); cy = H * 0.2 + ch * (i // cols + 0.5)
        if c is not None:
            d.rounded_rectangle([cx - cw * 0.42, cy - ch * 0.4, cx + cw * 0.42, cy + ch * 0.4], radius=ch * 0.12, fill=hexc(c))
            light = sum(hexc(c)[:3]) > 450
            text_c(d, (cx, cy), t, text_fit(d, t, "Black", cw * 0.8, fs), ES_DARK if light else ES_PAPER)
        else:
            text_c(d, (cx, cy), t, text_fit(d, t, "Bold", cw * 0.9, fs), ES_DARK)
    done(im, path, w, h, rgb=True)


def es_alphabet(path, w=2800, h=260):
    im, d = canvas(w, h, ES_PAPER)
    W, H = w * SS, h * SS
    cw = W / 26
    for i, ch in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
        col = (ES_BLUE, ES_ORANGE, hexc("#2E9E5B"), hexc("#C0392B"))[i % 4]
        text_c(d, (cw * (i + 0.5), H * 0.42), ch + ch.lower(), text_fit(d, "Ww", "Black", cw * 0.86, int(H * 0.5)), col)
    d.rectangle([0, H * 0.86, W, H], fill=ES_BLUE)
    done(im, path, w, h, rgb=True)


def english_school():
    o = os.path.join(OUT, "english_school")
    es_logo(1024)
    es_band(os.path.join(o, "band_front.png"), 1600, 160)
    es_logo(512, os.path.join(o, "blade.png"))
    es_alphabet(os.path.join(o, "alphabet.png"))
    es_strip(os.path.join(o, "colours.png"), "COLOURS", [("red", "#D63B30"), ("blue", "#1F6FB2"), ("green", "#2E9E5B"), ("yellow", "#F5C518"),
             ("orange", "#F28C28"), ("purple", "#7D4AA8"), ("pink", "#EE82B0"), ("brown", "#8A5A35"), ("black", "#1E1E1E"),
             ("white", "#FFFFFF"), ("grey", "#9AA3A8"), ("gold", "#D9A63A")], 4)
    es_strip(os.path.join(o, "numbers.png"), "NUMBERS", ["1 one", "2 two", "3 three", "4 four", "5 five", "6 six", "7 seven",
             "8 eight", "9 nine", "10 ten", "11 eleven", "12 twelve", "20 twenty", "50 fifty", "100 a hundred"], 3)
    es_strip(os.path.join(o, "days.png"), "DAYS OF THE WEEK", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
             "Saturday", "Sunday", "today", "tomorrow", "yesterday"], 2)
    es_strip(os.path.join(o, "classroom_english.png"), "CLASSROOM ENGLISH", ["How do you say ... in English?", "What does ... mean?",
             "How do you spell it?", "Can you repeat that, please?", "Can you speak slowly, please?", "I don't understand.",
             "Mistakes are good!"], 1, w=1000, h=1100)
    es_strip(os.path.join(o, "timetable.png"), "CLASS TIMES", ["A1 Starters  Mon - Fri  9:00", "A1 Evening  Mon - Thu  18:30",
             "Conversation Club  Sat  11:00", "Ask at the desk: \"Can I join?\""], 1, w=900, h=760)
    es_strip(os.path.join(o, "welcome.png"), "WELCOME", ["Hello!", "Hola!", "Merhaba!", "Bonjour!", "Ciao!", "Ni hao!", "Salam!", "Ola!"], 4, w=1400, h=560)
    sd_door_plate(os.path.join(o, "door_class.png"), "CLASSROOM 1", "Please come in")


# ============================================================================================================ BURGER KONG
# Burgers. Flame red, bun orange, sesame cream, a crown: the word KONG between two bun halves, a gold crown on top.
# The parody: a gorilla-sized king ("Eat like a king. Eat like a KONG."). Menus in A1 English with sizes and prices.
BK_RED = hexc("#C8261B")
BK_BUN = hexc("#F0A030")
BK_CREAM = hexc("#FFF4DC")
BK_BROWN = hexc("#4A2A16")
BK_GOLD = hexc("#F6C744")
BK_BLUE = hexc("#1E4FA0")


def bk_logo(size=1024, path=None):
    im, d = canvas(size, size)
    W = size * SS
    d.ellipse([W * 0.04, W * 0.04, W * 0.96, W * 0.96], fill=BK_BLUE)
    d.ellipse([W * 0.07, W * 0.07, W * 0.93, W * 0.93], fill=BK_CREAM)
    # the bun: a dome on top, a flat half under; sesame seeds
    d.chord([W * 0.14, W * 0.2, W * 0.86, W * 0.78], 180, 360, fill=BK_BUN)
    d.rounded_rectangle([W * 0.16, W * 0.64, W * 0.84, W * 0.76], radius=W * 0.06, fill=BK_BUN)
    for sx, sy in ((0.32, 0.33), (0.45, 0.28), (0.58, 0.3), (0.68, 0.38), (0.38, 0.42), (0.55, 0.4)):
        d.ellipse([W * (sx - 0.015), W * (sy - 0.008), W * (sx + 0.015), W * (sy + 0.008)], fill=BK_CREAM)
    # the word between the halves
    f1 = text_fit(d, "BURGER", "Black", W * 0.62, int(W * 0.1))
    text_c(d, (W * 0.5, W * 0.455), "BURGER", f1, BK_RED, stroke=int(W * 0.008), stroke_fill=BK_CREAM)
    f2 = text_fit(d, "KONG", "Black", W * 0.66, int(W * 0.17))
    text_c(d, (W * 0.5, W * 0.57), "KONG", f2, BK_RED, stroke=int(W * 0.01), stroke_fill=BK_CREAM)
    # the crown on top
    cx, cy, cw = W * 0.5, W * 0.14, W * 0.26
    d.polygon([(cx - cw / 2, cy + W * 0.08), (cx - cw / 2, cy), (cx - cw / 4, cy + W * 0.04), (cx, cy - W * 0.03),
               (cx + cw / 4, cy + W * 0.04), (cx + cw / 2, cy), (cx + cw / 2, cy + W * 0.08)], fill=BK_GOLD, outline=BK_BROWN)
    done(im, path or os.path.join(OUT, "burgerkong/logo.png"), size, size)


def bk_band(path, w, h, sub="EAT LIKE A KING. EAT LIKE A KONG."):
    im, d = canvas(w, h, BK_RED)
    W, H = w * SS, h * SS
    d.rectangle([0, H * 0.86, W, H], fill=BK_BUN)
    lg = Image.open(os.path.join(OUT, "burgerkong/logo.png")).resize((int(H * 0.86), int(H * 0.86)), Image.LANCZOS)
    for x in (int(H * 0.1), int(W - H * 0.1 - lg.width)):
        im.alpha_composite(lg, (x, int(H * 0.02)))
    f = text_fit(d, "BURGER KONG", "Black", W - H * 2.4, int(H * 0.5))
    text_c(d, (W / 2, H * 0.38), "BURGER KONG", f, BK_CREAM)
    fs = text_fit(d, sub, "Bold", W - H * 2.4, int(H * 0.16))
    text_c(d, (W / 2, H * 0.72), sub, fs, BK_GOLD)
    done(im, path, w, h, rgb=True)


def bk_menu(path, title, items, note=None, w=900, h=600):
    im, d = canvas(w, h, BK_BROWN)
    W, H = w * SS, h * SS
    d.rectangle([0, 0, W, H * 0.2], fill=BK_RED)
    text_c(d, (W / 2, H * 0.1), title, text_fit(d, title, "Black", W * 0.9, int(H * 0.12)), BK_CREAM)
    n = len(items); top, bot = H * 0.27, H * (0.86 if note else 0.95); step = (bot - top) / n
    fi = font(int(min(step * 0.55, H * 0.07)), "Bold")
    for i, (nm, pr) in enumerate(items):
        y = top + step * (i + 0.5)
        d.text((W * 0.06, y), nm, font=fi, fill=BK_CREAM, anchor="lm")
        d.text((W * 0.94, y), pr, font=fi, fill=BK_GOLD, anchor="rm")
    if note: text_c(d, (W / 2, H * 0.92), note, font(int(H * 0.05), "SemiBold"), BK_BUN)
    done(im, path, w, h, rgb=True)


def bk_hanging(path, text, w=720, h=180):
    im, d = canvas(w, h, BK_RED)
    W, H = w * SS, h * SS
    d.rectangle([0, H * 0.84, W, H], fill=BK_BUN)
    text_c(d, (W / 2, H * 0.42), text, text_fit(d, text, "Black", W * 0.86, int(H * 0.5)), BK_CREAM)
    done(im, path, w, h, rgb=True)


def bk_poster(path, top, big, price, w=600, h=840):
    im, d = canvas(w, h, BK_CREAM)
    W, H = w * SS, h * SS
    d.rectangle([0, 0, W, H * 0.15], fill=BK_RED)
    text_c(d, (W / 2, H * 0.075), top, text_fit(d, top, "Black", W * 0.9, int(H * 0.08)), BK_CREAM)
    # a burger drawn big
    cx, cy, bw = W / 2, H * 0.47, W * 0.7
    d.chord([cx - bw / 2, cy - H * 0.17, cx + bw / 2, cy + H * 0.05], 180, 360, fill=BK_BUN)
    d.rectangle([cx - bw * 0.52, cy - H * 0.04, cx + bw * 0.52, cy - H * 0.01], fill=hexc("#5DAA3C"))
    d.rounded_rectangle([cx - bw * 0.5, cy - H * 0.015, cx + bw * 0.5, cy + H * 0.045], radius=H * 0.02, fill=BK_BROWN)
    d.rectangle([cx - bw * 0.5, cy + H * 0.04, cx + bw * 0.5, cy + H * 0.06], fill=BK_GOLD)
    d.rounded_rectangle([cx - bw * 0.48, cy + H * 0.055, cx + bw * 0.48, cy + H * 0.11], radius=H * 0.025, fill=BK_BUN)
    text_c(d, (W / 2, H * 0.72), big, text_fit(d, big, "Black", W * 0.9, int(H * 0.09)), BK_RED)
    text_c(d, (W / 2, H * 0.86), price, text_fit(d, price, "Black", W * 0.6, int(H * 0.1)), BK_BROWN)
    done(im, path, w, h, rgb=True)


def bk_notice(path, top, bottom, w=600, h=300):
    im, d = canvas(w, h, BK_CREAM)
    W, H = w * SS, h * SS
    d.rectangle([H * 0.04, H * 0.04, W - H * 0.04, H - H * 0.04], outline=BK_RED, width=int(H * 0.04))
    text_c(d, (W / 2, H * 0.4), top, text_fit(d, top, "Black", W * 0.86, int(H * 0.28)), BK_RED)
    text_c(d, (W / 2, H * 0.72), bottom, text_fit(d, bottom, "Bold", W * 0.86, int(H * 0.14)), BK_BROWN)
    done(im, path, w, h, rgb=True)


def bk_window(path, w=1024, h=600):
    im, d = canvas(w, h)
    W, H = w * SS, h * SS
    lg = Image.open(os.path.join(OUT, "burgerkong/logo.png")).resize((int(H * 0.56), int(H * 0.56)), Image.LANCZOS)
    im.alpha_composite(lg, (int((W - lg.width) / 2), int(H * 0.02)))
    text_c(d, (W / 2, H * 0.7), "OPEN 6 AM - MIDNIGHT", font(int(H * 0.1), "Black"), BK_GOLD, stroke=int(H * 0.01), stroke_fill=BK_BROWN)
    text_c(d, (W / 2, H * 0.86), "KIDS MEAL WITH A TOY  \u2022  FREE REFILLS", font(int(H * 0.065), "Black"), BK_CREAM, stroke=int(H * 0.008), stroke_fill=BK_BROWN)
    done(im, path, w, h)


def counter_panel(path, bg, band, logo, w=1024, h=440):
    """a chain's counter front (the kit counter's own front is blue): its colour, a kick band, the badge"""
    im, d = canvas(w, h, bg)
    W, H = w * SS, h * SS
    for k in range(1, 6):
        d.line([W * k / 6, 0, W * k / 6, H * 0.84], fill=tuple(max(0, c - 22) for c in bg[:3]) + (255,), width=SS * 3)
    d.rectangle([0, H * 0.84, W, H], fill=band)
    if logo:
        lg = Image.open(logo).resize((int(H * 0.5), int(H * 0.5)), Image.LANCZOS)
        im.alpha_composite(lg, (int((W - lg.width) / 2), int(H * 0.17)))
    done(im, path, w, h, rgb=True)


def burgerkong():
    o = os.path.join(OUT, "burgerkong")
    bk_logo(1024)
    counter_panel(os.path.join(o, "counter_front.png"), BK_RED, BK_BUN, os.path.join(o, "logo.png"))
    counter_panel(os.path.join(o, "counter_plain.png"), BK_RED, BK_BUN, None)
    bk_band(os.path.join(o, "band_front.png"), 2240, 160)
    bk_menu(os.path.join(o, "menu_burgers.png"), "BURGERS", [("Kong Burger", "$5.99"), ("Double Kong", "$7.49"),
            ("Cheeseburger", "$3.49"), ("Chicken Burger", "$4.49"), ("Veggie Burger", "$4.49")], "Make it a meal: + fries + drink  $2.99")
    bk_menu(os.path.join(o, "menu_sides.png"), "SIDES & DRINKS", [("Small Fries", "$1.99"), ("Large Fries", "$2.99"),
            ("Onion Rings", "$2.49"), ("Soda  (free refills)", "$1.79"), ("Milkshake", "$2.99"), ("Coffee", "$1.29")])
    bk_menu(os.path.join(o, "menu_kids.png"), "KIDS & DESSERTS", [("Kids Meal (with a toy)", "$4.99"), ("Apple Pie", "$1.49"),
            ("Ice Cream Cone", "$1.29"), ("Cookies (3)", "$1.99"), ("Water", "$1.00")], "Ask us: \"Can I have ... , please?\"")
    bk_hanging(os.path.join(o, "order_here.png"), "ORDER HERE")
    bk_hanging(os.path.join(o, "pick_up.png"), "PICK UP")
    bk_hanging(os.path.join(o, "restrooms.png"), "RESTROOMS  \u2192")
    bk_poster(os.path.join(o, "poster_kong.png"), "NEW!", "THE KONG BURGER", "$5.99")
    bk_poster(os.path.join(o, "poster_meal.png"), "TODAY", "KONG MEAL", "$8.99")
    bk_notice(os.path.join(o, "notice_tray.png"), "THANK YOU!", "Please put your tray here.")
    bk_notice(os.path.join(o, "notice_wifi.png"), "FREE WI-FI", "Password: BANANA")
    bk_window(os.path.join(o, "window.png"))
    sd_door_plate(os.path.join(o, "door_staff.png"), "STAFF ONLY", "Kitchen")


# ======================================================================================================= BIG BANG FIREARMS
# The gun shop (Yasin 29 Nov: "We do need a gun shop as there are guns in the game. It's a learning game for adults").
# Gunmetal black, signal red, brass: a target with a red bullseye inside a starburst. The rules on the walls are A1.
BB_BLACK = hexc("#17181A")
BB_RED = hexc("#C8102E")
BB_BRASS = hexc("#C9A23F")
BB_STEEL = hexc("#8A9096")
BB_WHITE = hexc("#F2F2F0")


def bb_logo(size=1024, path=None):
    im, d = canvas(size, size)
    W = size * SS
    c = W / 2
    # the starburst
    pts = []
    for k in range(32):
        r = W * (0.49 if k % 2 == 0 else 0.4)
        a = math.radians(k * 360 / 32)
        pts.append((c + r * math.sin(a), c - r * math.cos(a)))
    d.polygon(pts, fill=BB_RED)
    d.ellipse([W * 0.13, W * 0.13, W * 0.87, W * 0.87], fill=BB_BLACK)
    for r, col in ((0.3, BB_WHITE), (0.24, BB_BLACK), (0.18, BB_WHITE), (0.12, BB_BLACK), (0.065, BB_RED)):
        d.ellipse([c - W * r, c - W * r, c + W * r, c + W * r], fill=col)
    d.line([c, W * 0.15, c, W * 0.85], fill=BB_BRASS, width=int(W * 0.008))
    d.line([W * 0.15, c, W * 0.85, c], fill=BB_BRASS, width=int(W * 0.008))
    f = font(int(W * 0.085), "Black")
    ring_text(im, c, c, W * 0.335, "BIG BANG", f, BB_BRASS, -58, 116)
    ring_text(im, c, c, W * 0.335, "FIREARMS", f, BB_BRASS, 180 + 62, -124, upright=False)
    done(im, path or os.path.join(OUT, "bigbang/logo.png"), size, size)


def bb_band(path, w, h, sub="GUNS  \u2022  AMMO  \u2022  INDOOR RANGE  \u2022  CLASSES"):
    im, d = canvas(w, h, BB_BLACK)
    W, H = w * SS, h * SS
    d.rectangle([0, H * 0.06, W, H * 0.1], fill=BB_BRASS); d.rectangle([0, H * 0.9, W, H * 0.94], fill=BB_BRASS)
    lg = Image.open(os.path.join(OUT, "bigbang/logo.png")).resize((int(H * 0.86), int(H * 0.86)), Image.LANCZOS)
    for x in (int(H * 0.1), int(W - H * 0.1 - lg.width)):
        im.alpha_composite(lg, (x, int(H * 0.07)))
    f = text_fit(d, "BIG BANG FIREARMS", "Black", W - H * 2.4, int(H * 0.46))
    tw = d.textlength("BIG BANG ", font=f); tw2 = d.textlength("FIREARMS", font=f); x0 = W / 2 - (tw + tw2) / 2
    d.text((x0, H * 0.38), "BIG BANG ", font=f, fill=BB_RED, anchor="lm")
    d.text((x0 + tw, H * 0.38), "FIREARMS", font=f, fill=BB_WHITE, anchor="lm")
    text_c(d, (W / 2, H * 0.72), sub, text_fit(d, sub, "Bold", W - H * 2.4, int(H * 0.16)), BB_BRASS)
    done(im, path, w, h, rgb=True)


def bb_notice(path, top, bottom, w=640, h=320, bg=None, fg=None):
    im, d = canvas(w, h, bg or BB_WHITE)
    W, H = w * SS, h * SS
    d.rectangle([0, 0, W, H * 0.12], fill=fg or BB_RED); d.rectangle([0, H * 0.88, W, H], fill=fg or BB_RED)
    text_c(d, (W / 2, H * 0.42), top, text_fit(d, top, "Black", W * 0.88, int(H * 0.24)), fg or BB_RED)
    text_c(d, (W / 2, H * 0.7), bottom, text_fit(d, bottom, "Bold", W * 0.88, int(H * 0.13)), BB_BLACK if (bg is None) else BB_WHITE)
    done(im, path, w, h, rgb=True)


def bb_target(path, w=460, h=600):
    """a paper range target: a man-shaped silhouette with scoring rings"""
    im, d = canvas(w, h, BB_WHITE)
    W, H = w * SS, h * SS
    d.ellipse([W * 0.38, H * 0.08, W * 0.62, H * 0.27], fill=BB_BLACK)
    d.rounded_rectangle([W * 0.18, H * 0.26, W * 0.82, H * 0.95], radius=W * 0.12, fill=BB_BLACK)
    for r, col in ((0.24, BB_WHITE), (0.2, BB_BLACK), (0.14, BB_WHITE), (0.1, BB_BLACK), (0.05, BB_RED)):
        d.ellipse([W * 0.5 - W * r, H * 0.55 - W * r, W * 0.5 + W * r, H * 0.55 + W * r], fill=col)
    done(im, path, w, h, rgb=True)


def bb_window(path, w=1024, h=600):
    im, d = canvas(w, h)
    W, H = w * SS, h * SS
    lg = Image.open(os.path.join(OUT, "bigbang/logo.png")).resize((int(H * 0.56), int(H * 0.56)), Image.LANCZOS)
    im.alpha_composite(lg, (int((W - lg.width) / 2), int(H * 0.02)))
    text_c(d, (W / 2, H * 0.7), "INDOOR RANGE  $15 AN HOUR", font(int(H * 0.09), "Black"), BB_WHITE, stroke=int(H * 0.01), stroke_fill=BB_BLACK)
    text_c(d, (W / 2, H * 0.86), "YOU MUST BE 21  \u2022  BRING YOUR ID", font(int(H * 0.065), "Black"), BB_BRASS, stroke=int(H * 0.008), stroke_fill=BB_BLACK)
    done(im, path, w, h)


def bigbang():
    o = os.path.join(OUT, "bigbang")
    bb_logo(1024)
    bb_band(os.path.join(o, "band_front.png"), 2240, 160)
    bb_logo(512, os.path.join(o, "blade.png"))
    counter_panel(os.path.join(o, "counter_front.png"), BB_BLACK, BB_BRASS, os.path.join(o, "logo.png"))
    counter_panel(os.path.join(o, "counter_plain.png"), BB_BLACK, BB_BRASS, None)
    bb_notice(os.path.join(o, "notice_21.png"), "YOU MUST BE 21", "Show your ID at the counter.")
    bb_notice(os.path.join(o, "notice_loaded.png"), "NO LOADED GUNS", "past this point. Thank you.")
    bb_notice(os.path.join(o, "notice_eyes.png"), "EYES AND EARS ON!", "Glasses and ear protection on the range.")
    bb_notice(os.path.join(o, "notice_range.png"), "RANGE  $15 AN HOUR", "Lanes 1 and 2. Ask at the counter.", bg=BB_BLACK, fg=BB_BRASS)
    bb_notice(os.path.join(o, "notice_check.png"), "BACKGROUND CHECK", "Please take a number and wait.")
    bb_notice(os.path.join(o, "notice_rules.png"), "SAFETY FIRST", "Always point the gun at the floor.")
    bb_target(os.path.join(o, "target.png"))
    bb_window(os.path.join(o, "window.png"))
    sd_door_plate(os.path.join(o, "door_range.png"), "RANGE", "Eyes and ears on!")


# ============================================================================================ CROWNADO POLICE DEPARTMENT
# One of a kind (KEEP_LIST B). Navy and gold: a seven-point star badge. The building keeps its painted POLICE sign.
PD_NAVY = hexc("#14213D")
PD_GOLD = hexc("#C9A23F")
PD_WHITE = hexc("#F4F4F2")
PD_RED = hexc("#B3261E")


def pd_logo(size=1024, path=None):
    im, d = canvas(size, size)
    W = size * SS; c = W / 2
    pts = []
    for k in range(14):
        r = W * (0.48 if k % 2 == 0 else 0.3)
        a = math.radians(k * 360 / 14)
        pts.append((c + r * math.sin(a), c - r * math.cos(a)))
    d.polygon(pts, fill=PD_GOLD)
    for k in range(7):
        a = math.radians(k * 360 / 7)
        d.ellipse([c + W * 0.47 * math.sin(a) - W * 0.035, c - W * 0.47 * math.cos(a) - W * 0.035, c + W * 0.47 * math.sin(a) + W * 0.035, c - W * 0.47 * math.cos(a) + W * 0.035], fill=PD_GOLD)
    d.ellipse([c - W * 0.24, c - W * 0.24, c + W * 0.24, c + W * 0.24], fill=PD_NAVY)
    text_c(d, (c, c - W * 0.07), "CROWNADO", text_fit(d, "CROWNADO", "Black", W * 0.4, int(W * 0.08)), PD_GOLD)
    text_c(d, (c, c + W * 0.03), "POLICE", text_fit(d, "POLICE", "Black", W * 0.36, int(W * 0.1)), PD_WHITE)
    star(d, c, c + W * 0.13, W * 0.04, PD_GOLD)
    done(im, path or os.path.join(OUT, "police/logo.png"), size, size)


def pd_sign(path, top, bottom="", w=900, h=260, bg=None, fg=None):
    im, d = canvas(w, h, bg or PD_NAVY)
    W, H = w * SS, h * SS
    d.rectangle([H * 0.05, H * 0.05, W - H * 0.05, H - H * 0.05], outline=PD_GOLD, width=int(H * 0.03))
    if bottom:
        text_c(d, (W / 2, H * 0.4), top, text_fit(d, top, "Black", W * 0.88, int(H * 0.34)), fg or PD_WHITE)
        text_c(d, (W / 2, H * 0.74), bottom, text_fit(d, bottom, "Bold", W * 0.88, int(H * 0.16)), PD_GOLD)
    else:
        text_c(d, (W / 2, H * 0.5), top, text_fit(d, top, "Black", W * 0.88, int(H * 0.42)), fg or PD_WHITE)
    done(im, path, w, h, rgb=True)


def pd_wanted(path, name, crime, reward, seed, w=500, h=700):
    import random
    rnd = random.Random(seed)
    im, d = canvas(w, h, hexc("#EFE6CF"))
    W, H = w * SS, h * SS
    text_c(d, (W / 2, H * 0.09), "WANTED", font(int(H * 0.11), "Black"), PD_RED)
    # a face: a head, hair, eyes, a mouth (simple, different each time)
    cx, cy = W / 2, H * 0.37
    skin = [hexc(x) for x in ("#E0B58F", "#B98A63", "#8A5A3C", "#F1CDA8")][seed % 4]
    d.rectangle([W * 0.16, H * 0.18, W * 0.84, H * 0.58], fill=hexc("#C9C2B0"))
    d.ellipse([cx - W * 0.17, cy - H * 0.13, cx + W * 0.17, cy + H * 0.15], fill=skin)
    d.chord([cx - W * 0.18, cy - H * 0.15, cx + W * 0.18, cy + H * 0.02], 180, 360, fill=hexc(["#2A1E14", "#5A3A20", "#111111", "#7A6A50"][rnd.randint(0, 3)]))
    for ex in (-0.06, 0.06): d.ellipse([cx + W * ex - W * 0.018, cy - H * 0.005, cx + W * ex + W * 0.018, cy + H * 0.02], fill=hexc("#222222"))
    d.line([cx - W * 0.05, cy + H * 0.08, cx + W * 0.05, cy + H * 0.08], fill=hexc("#5A2A20"), width=SS * 4)
    if rnd.random() < 0.5: d.rectangle([cx - W * 0.08, cy + H * 0.05, cx + W * 0.08, cy + H * 0.065], fill=hexc("#3A2A1A"))
    d.rectangle([cx - W * 0.22, cy + H * 0.15, cx + W * 0.22, H * 0.58], fill=hexc("#3D4A5A"))
    text_c(d, (W / 2, H * 0.66), name, text_fit(d, name, "Black", W * 0.86, int(H * 0.07)), PD_NAVY)
    text_c(d, (W / 2, H * 0.75), crime, text_fit(d, crime, "Bold", W * 0.86, int(H * 0.045)), PD_NAVY)
    text_c(d, (W / 2, H * 0.87), "REWARD " + reward, text_fit(d, "REWARD " + reward, "Black", W * 0.86, int(H * 0.07)), PD_RED)
    done(im, path, w, h, rgb=True)


def pd_missing_dog(path, w=500, h=700):
    im, d = canvas(w, h, PD_WHITE)
    W, H = w * SS, h * SS
    text_c(d, (W / 2, H * 0.09), "MISSING DOG", font(int(H * 0.08), "Black"), PD_RED)
    cx, cy = W / 2, H * 0.4
    d.ellipse([cx - W * 0.22, cy - H * 0.05, cx + W * 0.22, cy + H * 0.14], fill=hexc("#C68B4E"))
    d.ellipse([cx - W * 0.14, cy - H * 0.17, cx + W * 0.14, cy + H * 0.02], fill=hexc("#C68B4E"))
    for ex in (-0.15, 0.15): d.ellipse([cx + W * ex - W * 0.05, cy - H * 0.16, cx + W * ex + W * 0.05, cy - H * 0.04], fill=hexc("#7A4E26"))
    for ex in (-0.05, 0.05): d.ellipse([cx + W * ex - W * 0.015, cy - H * 0.1, cx + W * ex + W * 0.015, cy - H * 0.085], fill=hexc("#222222"))
    d.ellipse([cx - W * 0.03, cy - H * 0.06, cx + W * 0.03, cy - H * 0.04], fill=hexc("#222222"))
    for t, y, sz in (("His name is BISCUIT.", 0.66, 0.055), ("He is small and brown.", 0.74, 0.05), ("He likes children.", 0.81, 0.05), ("Call 555-0142", 0.9, 0.06)):
        text_c(d, (W / 2, H * y), t, text_fit(d, t, "Bold", W * 0.88, int(H * sz)), PD_NAVY)
    done(im, path, w, h, rgb=True)


def pd_caseboard(path, w=1400, h=700):
    """the detectives' board: a map, photos, notes, red string"""
    import random
    rnd = random.Random(3)
    im, d = canvas(w, h, hexc("#B48A5A"))
    W, H = w * SS, h * SS
    d.rectangle([W * 0.36, H * 0.12, W * 0.64, H * 0.62], fill=hexc("#E8E2C8"))
    for k in range(8):
        y = H * (0.15 + k * 0.06); d.line([W * 0.37, y, W * 0.63, y + rnd.uniform(-H * 0.02, H * 0.02)], fill=hexc("#8FB0C8"), width=SS * 3)
    pins = []
    for k in range(7):
        x = rnd.uniform(0.05, 0.9) * W; y = rnd.uniform(0.1, 0.75) * H
        if W * 0.33 < x < W * 0.66 and y < H * 0.65: x = W * (0.1 if k % 2 else 0.78)
        col = hexc("#F4F1E6") if k % 2 else hexc("#FFF59A")
        d.rectangle([x, y, x + W * 0.11, y + H * 0.17], fill=col)
        if k % 2: d.ellipse([x + W * 0.03, y + H * 0.02, x + W * 0.08, y + H * 0.11], fill=hexc("#9A8270"))
        else:
            for l in range(3): d.line([x + W * 0.01, y + H * (0.04 + l * 0.04), x + W * 0.1, y + H * (0.04 + l * 0.04)], fill=hexc("#555555"), width=SS * 2)
        pins.append((x + W * 0.055, y + H * 0.01))
    for a, b in zip(pins, pins[1:] + pins[:1]):
        d.line([a, b], fill=PD_RED, width=SS * 3)
    for p in pins: d.ellipse([p[0] - SS * 6, p[1] - SS * 6, p[0] + SS * 6, p[1] + SS * 6], fill=PD_RED)
    text_c(d, (W / 2, H * 0.9), "CASE 1986-14", font(int(H * 0.07), "Black"), hexc("#2A1E14"))
    done(im, path, w, h, rgb=True)


def police():
    o = os.path.join(OUT, "police")
    pd_logo(1024)
    pd_sign(os.path.join(o, "front_desk.png"), "FRONT DESK", "Can we help you?")
    pd_sign(os.path.join(o, "take_number.png"), "PLEASE TAKE A NUMBER", "An officer will call your number.")
    pd_sign(os.path.join(o, "emergency.png"), "EMERGENCY? CALL 911", "", bg=PD_RED)
    pd_sign(os.path.join(o, "lost_found.png"), "LOST & FOUND", "Ask at the front desk.")
    pd_sign(os.path.join(o, "interview.png"), "INTERVIEW ROOM", "Please knock.", w=600, h=260)
    pd_sign(os.path.join(o, "staff.png"), "STAFF ONLY", "Officers only past this door", w=600, h=260)
    pd_sign(os.path.join(o, "report.png"), "REPORT A CRIME", "Tell us: What? Where? When?")
    pd_wanted(os.path.join(o, "wanted_1.png"), "\"BIG TONY\" RUSSO", "Bank robbery, Amber Ave", "$5,000", 1)
    pd_wanted(os.path.join(o, "wanted_2.png"), "DEE MARLOWE", "Car theft (12 cars!)", "$1,000", 2)
    pd_wanted(os.path.join(o, "wanted_3.png"), "THE QUIET MAN", "Stole the town clock", "$500", 3)
    pd_missing_dog(os.path.join(o, "missing_dog.png"))
    pd_caseboard(os.path.join(o, "caseboard.png"))


# ============================================================================================ ISLAND HOSPITAL EMERGENCY
# One of a kind (KEEP_LIST B). Hospital red, white, clinic blue. The building keeps its painted ISLAND HOSPITAL and
# EMERGENCY signs. The walls teach A1 health English: the body, the pain scale, "Where does it hurt?".
HO_RED = hexc("#C62828")
HO_BLUE = hexc("#1F5FA8")
HO_WHITE = hexc("#FAFAF7")
HO_DARK = hexc("#1E2A36")
HO_GREEN = hexc("#2E8B57")


def ho_sign(path, top, bottom="", w=900, h=240, bg=None, fg=None, cross=True):
    im, d = canvas(w, h, bg or HO_BLUE)
    W, H = w * SS, h * SS
    x0 = H * 0.12
    if cross:
        cw = H * 0.62; cx0 = H * 0.18; cy0 = H * 0.19
        d.rectangle([cx0, cy0, cx0 + cw, cy0 + cw], fill=HO_WHITE)
        d.rectangle([cx0 + cw * 0.36, cy0 + cw * 0.12, cx0 + cw * 0.64, cy0 + cw * 0.88], fill=HO_RED)
        d.rectangle([cx0 + cw * 0.12, cy0 + cw * 0.36, cx0 + cw * 0.88, cy0 + cw * 0.64], fill=HO_RED)
        x0 = cx0 + cw + H * 0.15
    mx = (x0 + W - H * 0.12) / 2; mw = W - H * 0.12 - x0
    if bottom:
        text_c(d, (mx, H * 0.4), top, text_fit(d, top, "Black", mw, int(H * 0.36)), fg or HO_WHITE)
        text_c(d, (mx, H * 0.75), bottom, text_fit(d, bottom, "Bold", mw, int(H * 0.17)), fg or HO_WHITE)
    else:
        text_c(d, (mx, H * 0.5), top, text_fit(d, top, "Black", mw, int(H * 0.44)), fg or HO_WHITE)
    done(im, path, w, h, rgb=True)


def ho_body(path, w=900, h=1200):
    """WHERE DOES IT HURT? a figure with the body's words"""
    im, d = canvas(w, h, HO_WHITE)
    W, H = w * SS, h * SS
    d.rectangle([0, 0, W, H * 0.1], fill=HO_BLUE)
    text_c(d, (W / 2, H * 0.05), "WHERE DOES IT HURT?", text_fit(d, "WHERE DOES IT HURT?", "Black", W * 0.9, int(H * 0.06)), HO_WHITE)
    cx = W / 2; body = hexc("#9CC3E6")
    d.ellipse([cx - W * 0.08, H * 0.14, cx + W * 0.08, H * 0.27], fill=body)                      # head
    d.rectangle([cx - W * 0.03, H * 0.265, cx + W * 0.03, H * 0.3], fill=body)                    # neck
    d.rounded_rectangle([cx - W * 0.14, H * 0.3, cx + W * 0.14, H * 0.58], radius=W * 0.05, fill=body)   # body
    for sx in (-1, 1):
        d.polygon([(cx + sx * W * 0.14, H * 0.31), (cx + sx * W * 0.2, H * 0.31), (cx + sx * W * 0.27, H * 0.56), (cx + sx * W * 0.22, H * 0.57)], fill=body)   # arms
        d.ellipse([cx + sx * W * 0.245 - W * 0.035, H * 0.555, cx + sx * W * 0.245 + W * 0.035, H * 0.61], fill=body)   # hands
        d.polygon([(cx + sx * W * 0.01, H * 0.57), (cx + sx * W * 0.13, H * 0.57), (cx + sx * W * 0.11, H * 0.9), (cx + sx * W * 0.03, H * 0.9)], fill=body)   # legs
        d.ellipse([cx + sx * W * 0.07 - W * 0.06, H * 0.89, cx + sx * W * 0.07 + W * 0.06, H * 0.93], fill=body)   # feet
    f = font(int(H * 0.03), "Bold")
    labels = [("head", 0.18, cx + W * 0.09), ("eye", 0.2, cx - W * 0.09), ("ear", 0.22, cx + W * 0.09), ("mouth", 0.245, cx - W * 0.09),
              ("neck", 0.285, cx + W * 0.09), ("chest", 0.36, cx - W * 0.15), ("arm", 0.42, cx + W * 0.24), ("stomach", 0.48, cx - W * 0.15),
              ("hand", 0.585, cx + W * 0.29), ("leg", 0.72, cx - W * 0.13), ("knee", 0.75, cx + W * 0.13), ("foot", 0.91, cx + W * 0.14)]
    for t, y, x in labels:
        right = x > cx
        tx = W * 0.82 if right else W * 0.18
        d.line([x, H * y, tx + (-W * 0.06 if right else W * 0.06), H * y], fill=HO_DARK, width=SS * 3)
        d.text((tx, H * y), t, font=f, fill=HO_RED, anchor="lm" if right else "rm")
    text_c(d, (W / 2, H * 0.96), "My ... hurts.   I have a pain in my ...", text_fit(d, "My ... hurts.   I have a pain in my ...", "Bold", W * 0.9, int(H * 0.03)), HO_DARK)
    done(im, path, w, h, rgb=True)


def ho_pain(path, w=1400, h=520):
    im, d = canvas(w, h, HO_WHITE)
    W, H = w * SS, h * SS
    d.rectangle([0, 0, W, H * 0.2], fill=HO_BLUE)
    text_c(d, (W / 2, H * 0.1), "HOW MUCH DOES IT HURT?", text_fit(d, "HOW MUCH DOES IT HURT?", "Black", W * 0.9, int(H * 0.13)), HO_WHITE)
    words = ["no pain", "a little", "some", "a lot", "very bad", "the worst"]
    cols = [hexc(x) for x in ("#4CAF50", "#9CCC65", "#FFEB3B", "#FFB300", "#F4511E", "#C62828")]
    cw = W / 6
    for i in range(6):
        cx = cw * (i + 0.5); cy = H * 0.5; r = H * 0.16
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=cols[i])
        for ex in (-0.35, 0.35): d.ellipse([cx + r * ex - r * 0.08, cy - r * 0.3, cx + r * ex + r * 0.08, cy - r * 0.14], fill=HO_DARK)
        curve = 1 - i * 0.4
        if abs(curve) < 0.1: d.line([cx - r * 0.4, cy + r * 0.35, cx + r * 0.4, cy + r * 0.35], fill=HO_DARK, width=SS * 4)
        elif curve > 0: d.arc([cx - r * 0.45, cy - r * 0.1, cx + r * 0.45, cy + r * 0.55], 20, 160, fill=HO_DARK, width=SS * 4)
        else: d.arc([cx - r * 0.45, cy + r * 0.3, cx + r * 0.45, cy + r * 0.95], 200, 340, fill=HO_DARK, width=SS * 4)
        text_c(d, (cx, H * 0.75), str(i * 2), font(int(H * 0.08), "Black"), HO_DARK)
        text_c(d, (cx, H * 0.88), words[i], text_fit(d, words[i], "Bold", cw * 0.9, int(H * 0.06)), HO_DARK)
    done(im, path, w, h, rgb=True)


def hospital():
    o = os.path.join(OUT, "hospital")
    ho_sign(os.path.join(o, "check_in.png"), "EMERGENCY CHECK-IN", "Please tell us your name.", bg=HO_RED)
    ho_sign(os.path.join(o, "waiting.png"), "WAITING ROOM", "A nurse will call your name.")
    ho_sign(os.path.join(o, "triage.png"), "TRIAGE", "Nurses only", w=700)
    ho_sign(os.path.join(o, "take_number.png"), "PLEASE TAKE A NUMBER", "", w=900, cross=False)
    ho_sign(os.path.join(o, "wash_hands.png"), "WASH YOUR HANDS", "Soap and water, 20 seconds.", bg=HO_GREEN)
    ho_sign(os.path.join(o, "no_smoking.png"), "NO SMOKING", "", w=700, bg=HO_WHITE, fg=HO_RED, cross=False)
    for i in range(1, 5): ho_sign(os.path.join(o, "exam_%d.png" % i), "EXAM %d" % i, "", w=500, h=200, cross=False)
    ho_sign(os.path.join(o, "staff.png"), "STAFF ONLY", "Doctors and nurses", w=600)
    ho_body(os.path.join(o, "body.png"))
    ho_pain(os.path.join(o, "pain.png"))


# ============================================================================================ shared pieces (29 Nov, later)
# The same sign shapes in each chain's colours: a long band, a menu board, a hanging sign, a notice, a window decal.
def g_band(path, w, h, bg, line, logo, title, tcol, sub, scol):
    im, d = canvas(w, h, bg)
    W, H = w * SS, h * SS
    d.rectangle([0, H * 0.86, W, H], fill=line)
    lg = Image.open(logo).resize((int(H * 0.84), int(H * 0.84)), Image.LANCZOS)
    for x in (int(H * 0.1), int(W - H * 0.1 - lg.width)):
        im.alpha_composite(lg, (x, int(H * 0.01)))
    text_c(d, (W / 2, H * 0.38), title, text_fit(d, title, "Black", W - H * 2.4, int(H * 0.5)), tcol)
    text_c(d, (W / 2, H * 0.72), sub, text_fit(d, sub, "Bold", W - H * 2.4, int(H * 0.16)), scol)
    done(im, path, w, h, rgb=True)


def g_menu(path, title, items, bg, head, tcol, pcol, note=None, w=900, h=600, title_col=None):
    im, d = canvas(w, h, bg)
    W, H = w * SS, h * SS
    d.rectangle([0, 0, W, H * 0.2], fill=head)
    text_c(d, (W / 2, H * 0.1), title, text_fit(d, title, "Black", W * 0.9, int(H * 0.12)), title_col or tcol)
    n = len(items); top, bot = H * 0.27, H * (0.86 if note else 0.95); step = (bot - top) / n
    fi = font(int(min(step * 0.55, H * 0.07)), "Bold")
    for i, (nm, pr) in enumerate(items):
        y = top + step * (i + 0.5)
        d.text((W * 0.06, y), nm, font=fi, fill=tcol, anchor="lm")
        d.text((W * 0.94, y), pr, font=fi, fill=pcol, anchor="rm")
    if note: text_c(d, (W / 2, H * 0.92), note, text_fit(d, note, "SemiBold", W * 0.9, int(H * 0.05)), pcol)
    done(im, path, w, h, rgb=True)


def g_hanging(path, text, bg, line, tcol, w=720, h=180):
    im, d = canvas(w, h, bg)
    W, H = w * SS, h * SS
    d.rectangle([0, H * 0.84, W, H], fill=line)
    text_c(d, (W / 2, H * 0.42), text, text_fit(d, text, "Black", W * 0.86, int(H * 0.5)), tcol)
    done(im, path, w, h, rgb=True)


def g_notice(path, top, bottom, bg, edge, tcol, bcol, w=600, h=300):
    im, d = canvas(w, h, bg)
    W, H = w * SS, h * SS
    d.rectangle([H * 0.04, H * 0.04, W - H * 0.04, H - H * 0.04], outline=edge, width=int(H * 0.04))
    text_c(d, (W / 2, H * 0.4), top, text_fit(d, top, "Black", W * 0.86, int(H * 0.28)), tcol)
    text_c(d, (W / 2, H * 0.72), bottom, text_fit(d, bottom, "Bold", W * 0.86, int(H * 0.14)), bcol)
    done(im, path, w, h, rgb=True)


def g_window(path, logo, l1, l2, c1, c2, edge, w=1024, h=600):
    im, d = canvas(w, h)
    W, H = w * SS, h * SS
    lg = Image.open(logo).resize((int(H * 0.56), int(H * 0.56)), Image.LANCZOS)
    im.alpha_composite(lg, (int((W - lg.width) / 2), int(H * 0.02)))
    text_c(d, (W / 2, H * 0.7), l1, text_fit(d, l1, "Black", W * 0.95, int(H * 0.1)), c1, stroke=int(H * 0.01), stroke_fill=edge)
    text_c(d, (W / 2, H * 0.86), l2, text_fit(d, l2, "Black", W * 0.95, int(H * 0.065)), c2, stroke=int(H * 0.008), stroke_fill=edge)
    done(im, path, w, h)


# ================================================================================================= KFP (Kentucky Fried Pigeon)
KF_RED = hexc("#B5121B"); KF_WHITE = hexc("#FFFFFF"); KF_BLACK = hexc("#1A1A1A"); KF_CREAM = hexc("#F6EBD9")


def kf_logo(size=1024, path=None):
    """a red bucket with white stripes, KFP on it, a pigeon looking over the rim"""
    im, d = canvas(size, size)
    W = size * SS
    d.ellipse([0, 0, W - 1, W - 1], fill=KF_WHITE)
    d.ellipse([W * 0.03, W * 0.03, W * 0.97, W * 0.97], outline=KF_RED, width=int(W * 0.03))
    # the pigeon's head and body over the rim
    d.ellipse([W * 0.36, W * 0.14, W * 0.6, W * 0.38], fill=hexc("#8A94A6"))
    d.ellipse([W * 0.3, W * 0.28, W * 0.72, W * 0.5], fill=hexc("#9AA4B4"))
    d.ellipse([W * 0.47, W * 0.21, W * 0.53, W * 0.27], fill=KF_WHITE); d.ellipse([W * 0.49, W * 0.225, W * 0.52, W * 0.255], fill=KF_BLACK)
    d.polygon([(W * 0.59, W * 0.25), (W * 0.67, W * 0.27), (W * 0.59, W * 0.29)], fill=hexc("#E8A23A"))
    # the bucket
    d.polygon([(W * 0.22, W * 0.4), (W * 0.78, W * 0.4), (W * 0.7, W * 0.86), (W * 0.3, W * 0.86)], fill=KF_RED)
    for k in range(4):
        x0 = 0.28 + k * 0.13
        d.polygon([(W * x0, W * 0.4), (W * (x0 + 0.05), W * 0.4), (W * (x0 + 0.04 - (x0 - 0.5) * 0.12), W * 0.86), (W * (x0 - 0.01 - (x0 - 0.5) * 0.12), W * 0.86)], fill=KF_WHITE)
    d.rectangle([W * 0.2, W * 0.38, W * 0.8, W * 0.43], fill=KF_RED)
    d.rounded_rectangle([W * 0.3, W * 0.52, W * 0.7, W * 0.7], radius=W * 0.03, fill=KF_WHITE)
    text_c(d, (W * 0.5, W * 0.61), "KFP", text_fit(d, "KFP", "Black", W * 0.36, int(W * 0.15)), KF_RED)
    done(im, path or os.path.join(OUT, "kfp/logo.png"), size, size)


def kfp():
    o = os.path.join(OUT, "kfp"); L = os.path.join(o, "logo.png")
    kf_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 2240, 160, KF_RED, KF_WHITE, L, "KFP  KENTUCKY FRIED PIGEON", KF_WHITE, "IT'S FINGER-PECKIN' GOOD", KF_CREAM)
    counter_panel(os.path.join(o, "counter_front.png"), KF_RED, KF_WHITE, L)
    counter_panel(os.path.join(o, "counter_plain.png"), KF_RED, KF_WHITE, None)
    g_menu(os.path.join(o, "menu_buckets.png"), "BUCKETS", [("8 pieces", "$14.99"), ("12 pieces", "$19.99"), ("16 pieces", "$24.99"),
           ("Family Meal (8 + 2 sides)", "$22.99")], KF_BLACK, KF_RED, KF_WHITE, KF_CREAM, "Original or Spicy?")
    g_menu(os.path.join(o, "menu_meals.png"), "MEALS", [("2-piece Meal", "$7.49"), ("3-piece Meal", "$8.99"), ("Chicken Sandwich", "$5.49"),
           ("Popcorn Pigeon", "$4.99"), ("Wings (6)", "$6.49")], KF_BLACK, KF_RED, KF_WHITE, KF_CREAM, "Every meal: a side and a drink")
    g_menu(os.path.join(o, "menu_sides.png"), "SIDES & DRINKS", [("Mashed Potatoes", "$2.49"), ("Coleslaw", "$2.49"), ("Corn", "$2.29"),
           ("Biscuit", "$1.29"), ("Soda", "$1.99"), ("Lemonade", "$2.29")], KF_BLACK, KF_RED, KF_WHITE, KF_CREAM)
    g_hanging(os.path.join(o, "order_here.png"), "ORDER HERE", KF_RED, KF_WHITE, KF_WHITE)
    g_hanging(os.path.join(o, "pick_up.png"), "PICK UP", KF_RED, KF_WHITE, KF_WHITE)
    g_hanging(os.path.join(o, "drive_thru.png"), "DRIVE-THRU", KF_BLACK, KF_RED, KF_WHITE)
    g_notice(os.path.join(o, "notice_hot.png"), "CAREFUL! IT'S HOT", "Fresh from the fryer.", KF_CREAM, KF_RED, KF_RED, KF_BLACK)
    g_notice(os.path.join(o, "notice_tray.png"), "THANK YOU!", "Please put your tray here.", KF_CREAM, KF_RED, KF_RED, KF_BLACK)
    g_window(os.path.join(o, "window.png"), L, "OPEN 10 AM - 11 PM", "BUCKET FOR THE FAMILY $22.99", KF_WHITE, KF_CREAM, KF_RED)


# ================================================================================================================ PIZZA HURT
PZ_RED = hexc("#C8102E"); PZ_GREEN = hexc("#2E7D32"); PZ_CREAM = hexc("#FFF6E5"); PZ_BLACK = hexc("#211A17"); PZ_YEL = hexc("#F2B33D")


def pz_logo(size=1024, path=None):
    """a red roof (the hut) over a pizza slice with a bandage on it"""
    im, d = canvas(size, size)
    W = size * SS
    d.rounded_rectangle([W * 0.02, W * 0.02, W * 0.98, W * 0.98], radius=W * 0.12, fill=PZ_CREAM)
    d.polygon([(W * 0.1, W * 0.42), (W * 0.5, W * 0.1), (W * 0.9, W * 0.42), (W * 0.8, W * 0.42), (W * 0.5, W * 0.2), (W * 0.2, W * 0.42)], fill=PZ_RED)
    # the slice
    d.polygon([(W * 0.32, W * 0.4), (W * 0.68, W * 0.4), (W * 0.5, W * 0.72)], fill=PZ_YEL)
    d.rectangle([W * 0.31, W * 0.37, W * 0.69, W * 0.42], fill=hexc("#C98A3C"))
    for cx, cy in ((0.44, 0.47), (0.56, 0.49), (0.5, 0.58)): d.ellipse([W * (cx - 0.03), W * (cy - 0.03), W * (cx + 0.03), W * (cy + 0.03)], fill=PZ_RED)
    d.rounded_rectangle([W * 0.42, W * 0.52, W * 0.6, W * 0.56], radius=W * 0.01, fill=hexc("#F1D3B0"))
    text_c(d, (W * 0.5, W * 0.84), "PIZZA HURT", text_fit(d, "PIZZA HURT", "Black", W * 0.84, int(W * 0.14)), PZ_RED)
    done(im, path or os.path.join(OUT, "pizzahurt/logo.png"), size, size)


def pizzahurt():
    o = os.path.join(OUT, "pizzahurt"); L = os.path.join(o, "logo.png")
    pz_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 2240, 160, PZ_RED, PZ_GREEN, L, "PIZZA HURT", PZ_CREAM, "SO GOOD IT HURTS  \u2022  EAT IN OR TAKE AWAY", PZ_YEL)
    counter_panel(os.path.join(o, "counter_front.png"), PZ_RED, PZ_GREEN, L)
    counter_panel(os.path.join(o, "counter_plain.png"), PZ_RED, PZ_GREEN, None)
    g_menu(os.path.join(o, "menu_pizza.png"), "PIZZA", [("Cheese", "$9.99"), ("Pepperoni", "$11.99"), ("Veggie", "$11.49"),
           ("Hawaiian", "$12.49"), ("Meat Lover's", "$13.99")], PZ_BLACK, PZ_RED, PZ_CREAM, PZ_YEL, "Small / Medium / Large: + $2 a size")
    g_menu(os.path.join(o, "menu_more.png"), "SLICES & SIDES", [("A slice of cheese", "$2.99"), ("A slice of pepperoni", "$3.49"),
           ("Garlic Bread", "$3.99"), ("Salad", "$4.99"), ("Wings (8)", "$7.99")], PZ_BLACK, PZ_GREEN, PZ_CREAM, PZ_YEL)
    g_menu(os.path.join(o, "menu_drinks.png"), "DRINKS & DESSERT", [("Soda", "$1.99"), ("Water", "$1.00"), ("Lemonade", "$2.29"),
           ("Ice Cream", "$2.49"), ("Brownie", "$2.49")], PZ_BLACK, PZ_RED, PZ_CREAM, PZ_YEL, "\"Can I have a large pepperoni, please?\"")
    g_hanging(os.path.join(o, "order_here.png"), "ORDER HERE", PZ_RED, PZ_GREEN, PZ_CREAM)
    g_notice(os.path.join(o, "notice_tuesday.png"), "TUESDAY", "Two large pizzas for $20!", PZ_CREAM, PZ_RED, PZ_RED, PZ_BLACK)
    g_notice(os.path.join(o, "notice_wait.png"), "PLEASE WAIT", "We will call your name.", PZ_CREAM, PZ_GREEN, PZ_GREEN, PZ_BLACK)
    g_window(os.path.join(o, "window.png"), L, "OPEN 11 AM - 11 PM", "EAT IN  \u2022  TAKE AWAY  \u2022  DELIVERY", PZ_CREAM, PZ_YEL, PZ_RED)
    g_band(os.path.join(o, "board_side.png"), 1280, 280, PZ_RED, PZ_GREEN, L, "PIZZA HURT", PZ_CREAM, "EAT IN  \u2022  TAKE AWAY", PZ_YEL)


# ================================================================================================================ WALLGREED'S
WG_RED = hexc("#D2232A"); WG_WHITE = hexc("#FFFFFF"); WG_NAVY = hexc("#22313F"); WG_GREY = hexc("#EEF0F2")


def wg_logo(size=1024, path=None):
    """a red W in a white circle, a dollar sign worked into it (the parody: greed)"""
    im, d = canvas(size, size)
    W = size * SS
    d.ellipse([0, 0, W - 1, W - 1], fill=WG_RED)
    d.ellipse([W * 0.06, W * 0.06, W * 0.94, W * 0.94], fill=WG_WHITE)
    text_c(d, (W * 0.5, W * 0.5), "W", font(int(W * 0.62), "Black"), WG_RED)
    text_c(d, (W * 0.5, W * 0.14), "$", font(int(W * 0.14), "Black"), WG_RED)
    done(im, path or os.path.join(OUT, "wallgreeds/logo.png"), size, size)


def wallgreeds():
    o = os.path.join(OUT, "wallgreeds"); L = os.path.join(o, "logo.png")
    wg_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 2240, 160, WG_RED, WG_WHITE, L, "Wallgreed's", WG_WHITE, "PHARMACY  \u2022  HEALTH  \u2022  BEAUTY  \u2022  OPEN 24 HOURS", WG_WHITE)
    for nm, t in (("aisle_cold", "COLD & FLU"), ("aisle_pain", "PAIN RELIEF"), ("aisle_vitamins", "VITAMINS"), ("aisle_baby", "BABY"),
                  ("aisle_beauty", "BEAUTY"), ("aisle_snacks", "SNACKS & DRINKS"), ("pharmacy", "PHARMACY"), ("drop_off", "DROP OFF"), ("pick_up", "PICK UP")):
        g_hanging(os.path.join(o, nm + ".png"), t, WG_RED if nm in ("pharmacy", "drop_off", "pick_up") else WG_WHITE, WG_NAVY, WG_WHITE if nm in ("pharmacy", "drop_off", "pick_up") else WG_RED)
    g_notice(os.path.join(o, "notice_ask.png"), "ASK THE PHARMACIST", "\"How many do I take?\"  \"Twice a day.\"", WG_GREY, WG_RED, WG_RED, WG_NAVY)
    g_notice(os.path.join(o, "notice_flu.png"), "FLU SHOTS TODAY", "No appointment. Ask at the counter.", WG_GREY, WG_RED, WG_RED, WG_NAVY)
    g_notice(os.path.join(o, "notice_words.png"), "I HAVE A ...", "headache  \u2022  cold  \u2022  cough  \u2022  fever  \u2022  sore throat", WG_WHITE, WG_NAVY, WG_NAVY, WG_RED, w=900, h=300)
    g_window(os.path.join(o, "window.png"), L, "PHARMACY OPEN 24 HOURS", "PHOTOS  \u2022  SNACKS  \u2022  FLU SHOTS", WG_WHITE, WG_WHITE, WG_RED)


# ================================================================================================================ WELLS CARGO
WC_RED = hexc("#B31B1B"); WC_GOLD = hexc("#F2C230"); WC_BROWN = hexc("#3A2717"); WC_CREAM = hexc("#F7F0DE")


def wc_logo(size=1024, path=None):
    """a gold stagecoach wheel and a cargo crate on a red square (the parody: cargo, not fargo)"""
    im, d = canvas(size, size)
    W = size * SS
    d.rectangle([0, 0, W - 1, W - 1], fill=WC_RED)
    cx, cy, r = W * 0.5, W * 0.42, W * 0.26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=WC_GOLD, width=int(W * 0.04))
    for k in range(12):
        a = math.radians(k * 30); d.line([cx, cy, cx + r * math.sin(a), cy - r * math.cos(a)], fill=WC_GOLD, width=int(W * 0.02))
    d.ellipse([cx - W * 0.05, cy - W * 0.05, cx + W * 0.05, cy + W * 0.05], fill=WC_GOLD)
    text_c(d, (W * 0.5, W * 0.76), "WELLS", text_fit(d, "WELLS", "Black", W * 0.8, int(W * 0.14)), WC_GOLD)
    text_c(d, (W * 0.5, W * 0.9), "CARGO", text_fit(d, "CARGO", "Black", W * 0.8, int(W * 0.12)), WC_GOLD)
    done(im, path or os.path.join(OUT, "wellscargo/logo.png"), size, size)


def wellscargo():
    o = os.path.join(OUT, "wellscargo"); L = os.path.join(o, "logo.png")
    wc_logo(1024)
    counter_panel(os.path.join(o, "counter_front.png"), WC_BROWN, WC_GOLD, L)
    g_band(os.path.join(o, "band_front.png"), 2000, 160, WC_RED, WC_GOLD, L, "WELLS CARGO", WC_GOLD, "YOUR MONEY. OUR WAGON. SINCE 1852.", WC_CREAM)
    g_hanging(os.path.join(o, "tellers.png"), "TELLERS", WC_RED, WC_GOLD, WC_GOLD)
    g_hanging(os.path.join(o, "wait_here.png"), "PLEASE WAIT HERE", WC_BROWN, WC_GOLD, WC_CREAM)
    g_menu(os.path.join(o, "rates.png"), "TODAY'S RATES", [("Savings account", "2.5%"), ("1-year deposit", "4.0%"), ("Car loan", "6.9%"),
           ("Home loan", "6.5%"), ("US dollar / euro", "0.92")], WC_BROWN, WC_RED, WC_CREAM, WC_GOLD, "Ask us: \"Can I open an account?\"")
    g_notice(os.path.join(o, "notice_account.png"), "OPEN AN ACCOUNT", "Bring your ID and $25.", WC_CREAM, WC_RED, WC_RED, WC_BROWN)
    g_notice(os.path.join(o, "notice_atm.png"), "ATM", "Withdraw  \u2022  Deposit  \u2022  Check your balance", WC_CREAM, WC_RED, WC_RED, WC_BROWN)
    g_notice(os.path.join(o, "notice_words.png"), "MONEY WORDS", "cash  \u2022  card  \u2022  check  \u2022  balance  \u2022  receipt", WC_CREAM, WC_GOLD, WC_BROWN, WC_RED, w=900, h=300)
    g_window(os.path.join(o, "window.png"), L, "OPEN MON - FRI  9 - 5", "ATM INSIDE  \u2022  24 HOURS", WC_GOLD, WC_CREAM, WC_BROWN)

# ================================================================================================================ IFFY LUBE
IL_RED = hexc("#D52B1E"); IL_YEL = hexc("#FFC72C"); IL_BLUE = hexc("#1D3C78"); IL_WHITE = hexc("#FFFFFF"); IL_DARK = hexc("#1B1B1B")


def il_logo(size=1024, path=None):
    """a yellow oil drop on a red disc with a blue question mark in it (the parody: iffy, not jiffy)"""
    im, d = canvas(size, size)
    W = size * SS
    d.ellipse([0, 0, W - 1, W - 1], fill=IL_RED)
    d.ellipse([W * 0.05, W * 0.05, W * 0.95, W * 0.95], outline=IL_WHITE, width=int(W * 0.025))
    cx, cy, r = W * 0.5, W * 0.56, W * 0.25
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=IL_YEL)
    d.polygon([(cx - r * 0.93, cy - r * 0.36), (cx, W * 0.12), (cx + r * 0.93, cy - r * 0.36)], fill=IL_YEL)
    text_c(d, (cx, cy + W * 0.01), "?", font(int(W * 0.36), "Black"), IL_BLUE)
    done(im, path or os.path.join(OUT, "iffylube/logo.png"), size, size)


def g_cards(path, title, items, cols, bg, head, tcol, ccol, w=1400, h=700, draw=None):
    """a teaching chart: a title, then a grid of cards, each a little picture (draw(d, cx, cy, s, i)) over its word"""
    im, d = canvas(w, h, bg)
    W, H = w * SS, h * SS
    d.rectangle([0, 0, W, H * 0.16], fill=head)
    text_c(d, (W / 2, H * 0.08), title, text_fit(d, title, "Black", W * 0.92, int(H * 0.1)), tcol)
    rows = (len(items) + cols - 1) // cols
    cw = W / cols; ch = (H * 0.8) / rows
    for i, t in enumerate(items):
        cx = cw * (i % cols + 0.5); cy = H * 0.19 + ch * (i // cols + 0.5)
        d.rounded_rectangle([cx - cw * 0.45, cy - ch * 0.45, cx + cw * 0.45, cy + ch * 0.45], radius=ch * 0.08, fill=hexc("#FFFFFF"), outline=head, width=int(H * 0.006))
        if draw: draw(d, cx, cy - ch * 0.1, min(cw, ch) * 0.3, i)
        text_c(d, (cx, cy + ch * 0.33), t, text_fit(d, t, "Black", cw * 0.84, int(ch * 0.14)), ccol)
    done(im, path, w, h, rgb=True)


def il_parts(d, cx, cy, s, i):
    """car words as simple pictograms: tyre, brake disc, battery, oil can, wiper, headlight, engine, spark plug"""
    k = IL_DARK; w = int(s * 0.12)
    if i == 0:
        d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=k); d.ellipse([cx - s * 0.5, cy - s * 0.5, cx + s * 0.5, cy + s * 0.5], fill=hexc("#9AA0A6"))
    elif i == 1:
        d.ellipse([cx - s, cy - s, cx + s, cy + s], outline=k, width=w); d.ellipse([cx - s * 0.3, cy - s * 0.3, cx + s * 0.3, cy + s * 0.3], fill=k)
        d.rectangle([cx + s * 0.55, cy - s * 0.5, cx + s * 1.05, cy + s * 0.5], fill=IL_RED)
    elif i == 2:
        d.rectangle([cx - s, cy - s * 0.6, cx + s, cy + s * 0.8], fill=k)
        d.rectangle([cx - s * 0.7, cy - s * 0.85, cx - s * 0.4, cy - s * 0.6], fill=IL_RED); d.rectangle([cx + s * 0.4, cy - s * 0.85, cx + s * 0.7, cy - s * 0.6], fill=k)
        text_c(d, (cx, cy + s * 0.1), "+  -", font(int(s * 0.6), "Black"), IL_YEL)
    elif i == 3:
        d.rectangle([cx - s * 0.7, cy - s * 0.5, cx + s * 0.5, cy + s * 0.8], fill=IL_YEL)
        d.polygon([(cx + s * 0.5, cy - s * 0.3), (cx + s * 1.1, cy - s * 0.8), (cx + s * 1.15, cy - s * 0.65), (cx + s * 0.5, cy)], fill=IL_YEL)
        d.ellipse([cx - s * 0.2, cy - s * 0.1, cx + s * 0.1, cy + s * 0.3], fill=k)
    elif i == 4:
        d.line([cx - s, cy + s * 0.7, cx + s * 0.8, cy - s * 0.6], fill=k, width=w); d.line([cx - s * 0.1, cy + s * 0.05, cx + s * 0.2, cy + s * 0.6], fill=k, width=w)
    elif i == 5:
        d.pieslice([cx - s, cy - s * 0.8, cx + s * 0.3, cy + s * 0.8], 90, 270, fill=IL_YEL, outline=k, width=w)
        for k2 in (-0.5, 0, 0.5): d.line([cx + s * 0.1, cy + s * k2, cx + s, cy + s * k2 * 1.4], fill=IL_YEL, width=w)
    elif i == 6:
        d.rectangle([cx - s * 0.8, cy - s * 0.4, cx + s * 0.8, cy + s * 0.7], fill=k)
        for k2 in (-0.5, 0, 0.5): d.rectangle([cx + s * k2 - s * 0.15, cy - s * 0.8, cx + s * k2 + s * 0.15, cy - s * 0.4], fill=k)
    else:
        d.rectangle([cx - s * 0.15, cy - s, cx + s * 0.15, cy - s * 0.3], fill=k); d.rectangle([cx - s * 0.35, cy - s * 0.3, cx + s * 0.35, cy + s * 0.5], fill=hexc("#E8E8E8"), outline=k, width=w // 2)
        d.rectangle([cx - s * 0.1, cy + s * 0.5, cx + s * 0.1, cy + s], fill=k)


def iffylube():
    o = os.path.join(OUT, "iffylube"); L = os.path.join(o, "logo.png")
    il_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 2400, 150, IL_RED, IL_YEL, L, "IFFY LUBE", IL_WHITE, "OIL CHANGE  •  TYRES  •  BRAKES  •  RESPRAY  •  PROBABLY 10 MINUTES", IL_YEL)
    for nm, t in (("bay_1", "BAY 1"), ("bay_2", "BAY 2")):
        g_hanging(os.path.join(o, nm + ".png"), t, IL_BLUE, IL_YEL, IL_WHITE, w=720, h=200)
    g_hanging(os.path.join(o, "office.png"), "WAITING ROOM  •  PAY HERE", IL_YEL, IL_RED, IL_BLUE, w=1440, h=200)
    g_hanging(os.path.join(o, "service.png"), "SERVICE DESK", IL_RED, IL_YEL, IL_WHITE)
    g_menu(os.path.join(o, "services.png"), "OUR SERVICES", [("Oil change", "$39.99"), ("Tyre rotation", "$24.99"), ("Brake check", "$49.99"),
           ("New battery", "$129"), ("Wipers", "$19.99"), ("Respray", "$299")], IL_BLUE, IL_RED, IL_WHITE, IL_YEL, "Ask us: \"How long will it take?\"")
    g_cards(os.path.join(o, "car_words.png"), "CAR WORDS", ["tyre", "brake", "battery", "oil", "wiper", "headlight", "engine", "spark plug"], 4,
            hexc("#F4F1EA"), IL_BLUE, IL_WHITE, IL_DARK, draw=il_parts)
    g_notice(os.path.join(o, "notice_staff.png"), "STAFF ONLY", "Customers wait in the waiting room", IL_YEL, IL_DARK, IL_DARK, IL_DARK)
    g_notice(os.path.join(o, "notice_coffee.png"), "FREE WATER", "while you wait (the coffee machine is broken)", hexc("#FFFFFF"), IL_RED, IL_RED, IL_BLUE)
    g_notice(os.path.join(o, "notice_ready.png"), "YOUR CAR IS READY", "when we say so", hexc("#FFFFFF"), IL_BLUE, IL_BLUE, IL_RED)
    counter_panel(os.path.join(o, "counter_front.png"), IL_BLUE, IL_YEL, L)
    g_window(os.path.join(o, "window.png"), L, "OIL CHANGE $39.99", "NO APPOINTMENT  •  WAIT INSIDE", IL_YEL, IL_WHITE, IL_DARK)


# ================================================================================================================ MOTEL 5 1/2
M5_BLUE = hexc("#1F4E9C"); M5_RED = hexc("#D7261E"); M5_WHITE = hexc("#FFFFFF"); M5_CREAM = hexc("#F5EFE0"); M5_DARK = hexc("#1A2238")


def m5_logo(size=1024, path=None):
    """a big red 5 with a small 1/2 on a blue square, MOTEL across the top (the parody: half a number better)"""
    im, d = canvas(size, size)
    W = size * SS
    d.rounded_rectangle([0, 0, W - 1, W - 1], radius=W * 0.08, fill=M5_BLUE)
    text_c(d, (W * 0.5, W * 0.16), "MOTEL", text_fit(d, "MOTEL", "Black", W * 0.8, int(W * 0.18)), M5_WHITE)
    text_c(d, (W * 0.42, W * 0.6), "5", font(int(W * 0.66), "Black"), M5_RED, stroke=int(W * 0.02), stroke_fill=M5_WHITE)
    text_c(d, (W * 0.78, W * 0.72), "½", font(int(W * 0.3), "Black"), M5_WHITE)
    done(im, path or os.path.join(OUT, "motel5/logo.png"), size, size)


def motel5():
    o = os.path.join(OUT, "motel5"); L = os.path.join(o, "logo.png")
    m5_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 1800, 200, M5_BLUE, M5_RED, L, "MOTEL 5½", M5_WHITE, "WE'LL LEAVE THE LIGHT ON. MOSTLY.", M5_WHITE)
    g_hanging(os.path.join(o, "office.png"), "OFFICE", M5_RED, M5_WHITE, M5_WHITE)
    g_hanging(os.path.join(o, "front_desk.png"), "FRONT DESK", M5_BLUE, M5_RED, M5_WHITE)
    g_menu(os.path.join(o, "rates.png"), "ROOM RATES", [("One night, one person", "$59"), ("One night, two people", "$69"), ("A week", "$299"),
           ("Extra bed", "$10"), ("Wi-Fi", "$5 a day"), ("Ice", "FREE")], M5_DARK, M5_BLUE, M5_WHITE, M5_RED, "Check-in 3 PM  •  Check-out 11 AM")
    g_menu(os.path.join(o, "phrases.png"), "AT THE FRONT DESK", [("\"I'd like a room for one night.\"", ""), ("\"Is breakfast included?\"", ""),
           ("\"What time is check-out?\"", ""), ("\"Can I have a wake-up call?\"", ""), ("\"The ice machine is broken.\"", "")], M5_CREAM, M5_RED, M5_DARK, M5_BLUE)
    g_notice(os.path.join(o, "notice_checkout.png"), "CHECK-OUT 11 AM", "Leave your key at the desk", M5_WHITE, M5_BLUE, M5_BLUE, M5_RED)
    g_notice(os.path.join(o, "notice_rules.png"), "NO PETS  •  NO SMOKING", "No parties after 10 PM", M5_WHITE, M5_RED, M5_RED, M5_DARK)
    g_notice(os.path.join(o, "notice_ice.png"), "ICE", "Free for guests. Please share.", M5_WHITE, M5_BLUE, M5_BLUE, M5_DARK)
    g_notice(os.path.join(o, "notice_breakfast.png"), "FREE BREAKFAST", "6 - 9 AM  •  Coffee and a donut", M5_CREAM, M5_RED, M5_RED, M5_DARK)
    # the window: VACANCY in red neon, the rate under it
    im, d = canvas(1024, 600)
    W, H = 1024 * SS, 600 * SS
    for g, a in ((int(H * 0.05), 70), (int(H * 0.025), 140)):
        text_c(d, (W / 2, H * 0.3), "VACANCY", text_fit(d, "VACANCY", "Black", W * 0.9, int(H * 0.26)), M5_RED[:3] + (a,), stroke=g, stroke_fill=M5_RED[:3] + (a // 2,))
    text_c(d, (W / 2, H * 0.3), "VACANCY", text_fit(d, "VACANCY", "Black", W * 0.9, int(H * 0.26)), hexc("#FFB0A8"))
    lg = Image.open(L).resize((int(H * 0.36), int(H * 0.36)), Image.LANCZOS)
    im.alpha_composite(lg, (int(W * 0.08), int(H * 0.56)))
    d.text((W * 0.32, H * 0.66), "ROOMS FROM $59", font=text_fit(d, "ROOMS FROM $59", "Black", W * 0.62, int(H * 0.1)), fill=M5_WHITE, anchor="lm", stroke_width=int(H * 0.008), stroke_fill=M5_DARK)
    d.text((W * 0.32, H * 0.82), "FREE ICE  •  WI-FI  •  TV", font=text_fit(d, "FREE ICE  •  WI-FI  •  TV", "Black", W * 0.62, int(H * 0.07)), fill=M5_WHITE, anchor="lm", stroke_width=int(H * 0.006), stroke_fill=M5_DARK)
    done(im, os.path.join(o, "window.png"), 1024, 600)
    counter_panel(os.path.join(o, "counter_front.png"), M5_BLUE, M5_RED, L)


# ================================================================================================================ GRATE CLIPS
GC_BLUE = hexc("#0B5FA5"); GC_RED = hexc("#E03A3E"); GC_WHITE = hexc("#FFFFFF"); GC_GREY = hexc("#E9EEF3"); GC_DARK = hexc("#1D2B3A"); GC_CHEESE = hexc("#F4C542")


def gc_scissors(d, cx, cy, s, col, w):
    """open scissors: two finger rings and two crossed blades"""
    for sx in (-1, 1):
        d.ellipse([cx + sx * s * 0.55 - s * 0.28, cy + s * 0.5 - s * 0.28, cx + sx * s * 0.55 + s * 0.28, cy + s * 0.5 + s * 0.28], outline=col, width=w)
        d.polygon([(cx + sx * s * 0.45, cy + s * 0.28), (cx - sx * s * 0.62, cy - s * 0.95), (cx - sx * s * 0.48, cy - s * 0.98), (cx + sx * s * 0.62, cy + s * 0.3)], fill=col)
    d.ellipse([cx - s * 0.07, cy - s * 0.07, cx + s * 0.07, cy + s * 0.07], fill=GC_RED)


def gc_logo(size=1024, path=None):
    """white scissors over a yellow cheese grater on a blue disc (the parody: grate, not great)"""
    im, d = canvas(size, size)
    W = size * SS
    d.ellipse([0, 0, W - 1, W - 1], fill=GC_BLUE)
    d.polygon([(W * 0.3, W * 0.82), (W * 0.38, W * 0.3), (W * 0.62, W * 0.3), (W * 0.7, W * 0.82)], fill=GC_CHEESE)
    for yy in (0.4, 0.52, 0.64, 0.76):
        for xx in (0.42, 0.5, 0.58):
            d.ellipse([W * xx - W * 0.025, W * yy - W * 0.012, W * xx + W * 0.025, W * yy + W * 0.012], fill=hexc("#9C7A1A"))
    d.rectangle([W * 0.45, W * 0.2, W * 0.55, W * 0.3], fill=GC_CHEESE)
    gc_scissors(d, W * 0.5, W * 0.46, W * 0.3, GC_WHITE, int(W * 0.035))
    done(im, path or os.path.join(OUT, "grateclips/logo.png"), size, size)


def gc_heads(d, cx, cy, s, i):
    """a head and the haircut: buzz cut, crew cut, fade, side part, quiff, long layers, bob, bald with a beard"""
    skin = hexc("#E8B48C"); hair = hexc("#3B2A1E"); k = GC_DARK
    d.ellipse([cx - s * 0.62, cy - s * 0.75, cx + s * 0.62, cy + s * 0.8], fill=skin)
    d.rectangle([cx - s * 0.25, cy + s * 0.7, cx + s * 0.25, cy + s * 1.05], fill=skin)
    if i == 0: d.chord([cx - s * 0.64, cy - s * 0.8, cx + s * 0.64, cy + s * 0.3], 180, 360, fill=hexc("#7A6A5E"))
    elif i == 1: d.chord([cx - s * 0.66, cy - s * 0.95, cx + s * 0.66, cy + s * 0.25], 180, 360, fill=hair)
    elif i == 2:
        d.chord([cx - s * 0.66, cy - s * 0.85, cx + s * 0.66, cy + s * 0.35], 180, 360, fill=hexc("#8F8073"))
        d.chord([cx - s * 0.5, cy - s * 1.05, cx + s * 0.5, cy + s * 0.1], 180, 360, fill=hair)
    elif i == 3:
        d.chord([cx - s * 0.68, cy - s * 0.95, cx + s * 0.68, cy + s * 0.3], 180, 360, fill=hair)
        d.line([cx - s * 0.2, cy - s * 0.9, cx - s * 0.3, cy - s * 0.4], fill=skin, width=int(s * 0.07))
    elif i == 4:
        d.chord([cx - s * 0.66, cy - s * 0.85, cx + s * 0.66, cy + s * 0.3], 180, 360, fill=hair)
        d.ellipse([cx - s * 0.5, cy - s * 1.25, cx + s * 0.4, cy - s * 0.5], fill=hair)
    elif i == 5:
        d.chord([cx - s * 0.72, cy - s * 0.95, cx + s * 0.72, cy + s * 0.4], 180, 360, fill=hexc("#6B3E1F"))
        for sx in (-1, 1): d.rectangle([cx + sx * s * 0.72 - (s * 0.22 if sx > 0 else 0), cy - s * 0.3, cx + sx * s * 0.72 + (0 if sx > 0 else s * 0.22), cy + s * 1.05], fill=hexc("#6B3E1F"))
    elif i == 6:
        d.chord([cx - s * 0.75, cy - s * 0.95, cx + s * 0.75, cy + s * 0.5], 180, 360, fill=hexc("#1E1A18"))
        for sx in (-1, 1): d.rectangle([cx + sx * s * 0.75 - (s * 0.2 if sx > 0 else 0), cy - s * 0.25, cx + sx * s * 0.75 + (0 if sx > 0 else s * 0.2), cy + s * 0.45], fill=hexc("#1E1A18"))
    else:
        d.chord([cx - s * 0.62, cy - s * 0.2, cx + s * 0.62, cy + s * 0.95], 0, 180, fill=hair)
        d.ellipse([cx - s * 0.22, cy + s * 0.25, cx + s * 0.22, cy + s * 0.45], fill=skin)
    for sx in (-1, 1): d.ellipse([cx + sx * s * 0.22 - s * 0.06, cy - s * 0.1, cx + sx * s * 0.22 + s * 0.06, cy + s * 0.02], fill=k)


def grateclips():
    o = os.path.join(OUT, "grateclips"); L = os.path.join(o, "logo.png")
    gc_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 2000, 168, GC_BLUE, GC_RED, L, "GRATE CLIPS", GC_WHITE, "HAIRCUTS  •  NO APPOINTMENT  •  NO PROMISES", GC_WHITE)
    g_menu(os.path.join(o, "prices.png"), "PRICES", [("Men's cut", "$18"), ("Women's cut", "$24"), ("Kids (under 12)", "$14"), ("Beard trim", "$10"),
           ("Wash & cut", "$26"), ("Seniors", "$14")], GC_WHITE, GC_BLUE, GC_DARK, GC_RED, "Cash or card  •  Tips welcome")
    g_cards(os.path.join(o, "styles.png"), "HAIRSTYLES", ["buzz cut", "crew cut", "fade", "side part", "quiff", "long layers", "bob", "beard"], 4,
            GC_GREY, GC_BLUE, GC_WHITE, GC_DARK, draw=gc_heads)
    g_menu(os.path.join(o, "phrases.png"), "HOW WOULD YOU LIKE IT?", [("\"Just a trim, please.\"", ""), ("\"Short on the sides, longer on top.\"", ""),
           ("\"A number two all over.\"", ""), ("\"Not too short!\"", ""), ("\"Can you trim my beard too?\"", "")], GC_WHITE, GC_RED, GC_DARK, GC_BLUE)
    g_notice(os.path.join(o, "notice_walkin.png"), "WALK-INS WELCOME", "Take a seat, we'll call your name", GC_WHITE, GC_BLUE, GC_BLUE, GC_RED)
    g_notice(os.path.join(o, "notice_staff.png"), "STAFF ONLY", "", GC_GREY, GC_DARK, GC_DARK, GC_DARK)
    g_hanging(os.path.join(o, "pay_here.png"), "PAY HERE", GC_RED, GC_BLUE, GC_WHITE)
    counter_panel(os.path.join(o, "counter_front.png"), GC_BLUE, GC_RED, L)
    g_window(os.path.join(o, "window.png"), L, "WALK-INS WELCOME", "MEN  •  WOMEN  •  KIDS  •  FROM $14", GC_WHITE, GC_WHITE, GC_BLUE)


# ================================================================================================================ TRADER JOSE'S
TJ_RED = hexc("#C8102E"); TJ_CREAM = hexc("#FBF3E2"); TJ_NAVY = hexc("#1F3354"); TJ_GREEN = hexc("#3B7D3A"); TJ_DARK = hexc("#2A2420"); TJ_KRAFT = hexc("#C9A97A")


def tj_logo(size=1024, path=None):
    """a red ship's wheel round a cream disc, TRADER JOSE'S across it (the parody: a neighbourhood grocer with a sailor's past)"""
    im, d = canvas(size, size)
    W = size * SS
    cx = cy = W / 2
    for k in range(8):
        a = math.radians(k * 45)
        d.line([cx, cy, cx + W * 0.48 * math.sin(a), cy - W * 0.48 * math.cos(a)], fill=TJ_RED, width=int(W * 0.05))
        x, y = cx + W * 0.46 * math.sin(a), cy - W * 0.46 * math.cos(a)
        d.ellipse([x - W * 0.04, y - W * 0.04, x + W * 0.04, y + W * 0.04], fill=TJ_RED)
    d.ellipse([W * 0.12, W * 0.12, W * 0.88, W * 0.88], fill=TJ_RED)
    d.ellipse([W * 0.16, W * 0.16, W * 0.84, W * 0.84], fill=TJ_CREAM)
    text_c(d, (cx, W * 0.42), "TRADER", text_fit(d, "TRADER", "Black", W * 0.58, int(W * 0.13)), TJ_RED)
    text_c(d, (cx, W * 0.58), "JOSÉ'S", text_fit(d, "JOSÉ'S", "Black", W * 0.58, int(W * 0.15)), TJ_RED)
    done(im, path or os.path.join(OUT, "traderjoses/logo.png"), size, size)


def tj_items(d, cx, cy, s, i):
    """a bunch of bananas, a loaf of bread, a carton of milk, a bottle of water, a bag of apples, a can of beans, a jar of jam, a box of cereal"""
    k = TJ_DARK; w = int(s * 0.06)
    if i == 0:
        for a in (-0.5, 0, 0.5): d.arc([cx - s + a * s * 0.4, cy - s * 0.9, cx + s + a * s * 0.4, cy + s * 0.9], 30, 150, fill=hexc("#F2C230"), width=int(s * 0.3))
    elif i == 1:
        d.rounded_rectangle([cx - s, cy - s * 0.4, cx + s, cy + s * 0.6], radius=s * 0.4, fill=hexc("#C98B45"))
        for a in (-0.5, 0, 0.5): d.line([cx + a * s - s * 0.1, cy - s * 0.3, cx + a * s + s * 0.1, cy + s * 0.1], fill=hexc("#8A5A2A"), width=w)
    elif i == 2:
        d.rectangle([cx - s * 0.5, cy - s * 0.5, cx + s * 0.5, cy + s], fill=hexc("#FFFFFF"), outline=k, width=w)
        d.polygon([(cx - s * 0.5, cy - s * 0.5), (cx, cy - s), (cx + s * 0.5, cy - s * 0.5)], fill=hexc("#7FB3E0"), outline=k)
        text_c(d, (cx, cy + s * 0.3), "MILK", font(int(s * 0.3), "Black"), hexc("#1F5FA8"))
    elif i == 3:
        d.rounded_rectangle([cx - s * 0.35, cy - s * 0.5, cx + s * 0.35, cy + s], radius=s * 0.15, fill=hexc("#9CD3F0"), outline=k, width=w)
        d.rectangle([cx - s * 0.15, cy - s, cx + s * 0.15, cy - s * 0.5], fill=hexc("#1F5FA8"))
    elif i == 4:
        d.polygon([(cx - s * 0.8, cy - s * 0.5), (cx + s * 0.8, cy - s * 0.5), (cx + s * 0.7, cy + s), (cx - s * 0.7, cy + s)], fill=TJ_KRAFT, outline=k)
        for ax, ay in ((-0.35, -0.6), (0.3, -0.65), (0, -0.85)): d.ellipse([cx + ax * s - s * 0.3, cy + ay * s - s * 0.3, cx + ax * s + s * 0.3, cy + ay * s + s * 0.3], fill=hexc("#C8102E"))
    elif i == 5:
        d.rectangle([cx - s * 0.5, cy - s * 0.7, cx + s * 0.5, cy + s * 0.8], fill=hexc("#B0B5BA"), outline=k, width=w)
        d.rectangle([cx - s * 0.5, cy - s * 0.3, cx + s * 0.5, cy + s * 0.4], fill=TJ_GREEN)
    elif i == 6:
        d.rounded_rectangle([cx - s * 0.55, cy - s * 0.4, cx + s * 0.55, cy + s * 0.9], radius=s * 0.2, fill=hexc("#8E1B3A"), outline=k, width=w)
        d.rectangle([cx - s * 0.6, cy - s * 0.75, cx + s * 0.6, cy - s * 0.4], fill=hexc("#E8D9B5"), outline=k, width=w)
    else:
        d.rectangle([cx - s * 0.6, cy - s, cx + s * 0.6, cy + s], fill=hexc("#F28C28"), outline=k, width=w)
        d.ellipse([cx - s * 0.35, cy - s * 0.35, cx + s * 0.35, cy + s * 0.35], fill=hexc("#FFF2CC"))


def traderjoses():
    o = os.path.join(OUT, "traderjoses"); L = os.path.join(o, "logo.png")
    tj_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 2000, 120, TJ_RED, TJ_CREAM, L, "TRADER JOSÉ'S", TJ_CREAM, "YOUR NEIGHBORHOOD GROCERY STORE (MOSTLY)", TJ_CREAM)
    for nm, t, c in (("aisle_fruit", "FRUIT & VEG", TJ_GREEN), ("aisle_bakery", "BAKERY", TJ_KRAFT), ("aisle_dairy", "DAIRY & EGGS", hexc("#1F5FA8")),
                     ("aisle_frozen", "FROZEN", hexc("#2E86C1")), ("aisle_snacks", "SNACKS", TJ_RED), ("aisle_wine", "WINE", hexc("#7B1E3A")),
                     ("aisle_pantry", "PANTRY", TJ_NAVY), ("aisle_flowers", "FLOWERS", hexc("#C2185B")), ("checkout", "CHECKOUT", TJ_RED)):
        g_hanging(os.path.join(o, nm + ".png"), t, c, TJ_CREAM, TJ_CREAM)
    g_cards(os.path.join(o, "words.png"), "SHOPPING WORDS", ["a bunch of bananas", "a loaf of bread", "a carton of milk", "a bottle of water",
            "a bag of apples", "a can of beans", "a jar of jam", "a box of cereal"], 4, TJ_CREAM, TJ_RED, TJ_CREAM, TJ_DARK, draw=tj_items)
    g_menu(os.path.join(o, "prices.png"), "FRUIT & VEG", [("Bananas", "19¢ each"), ("Apples", "$1.29 / lb"), ("Avocados", "2 for $3"),
           ("Tomatoes", "$2.49 / lb"), ("Lemons", "49¢ each"), ("Flowers", "$4.99")], TJ_DARK, TJ_GREEN, TJ_CREAM, hexc("#F2C230"), "\"How much are the apples?\"")
    g_notice(os.path.join(o, "notice_sample.png"), "FREE SAMPLES", "Today: mango salsa. Try it!", TJ_CREAM, TJ_RED, TJ_RED, TJ_DARK)
    g_notice(os.path.join(o, "notice_bags.png"), "PAPER OR PLASTIC?", "Bring your own bag, save a tree", TJ_CREAM, TJ_NAVY, TJ_NAVY, TJ_RED)
    g_notice(os.path.join(o, "notice_staff.png"), "CREW ONLY", "", TJ_CREAM, TJ_DARK, TJ_DARK, TJ_DARK)
    counter_panel(os.path.join(o, "counter_front.png"), TJ_NAVY, TJ_RED, L)
    g_window(os.path.join(o, "window.png"), L, "FRESH FLOWERS  •  BAKERY", "OPEN 8 AM - 9 PM EVERY DAY", TJ_CREAM, TJ_CREAM, TJ_RED)


# ================================================================================================================ OLD GRAVY
OG_NAVY = hexc("#002A5C"); OG_WHITE = hexc("#FFFFFF"); OG_YEL = hexc("#FFD23F"); OG_RED = hexc("#E4002B"); OG_GREY = hexc("#EEF1F5"); OG_BROWN = hexc("#7A4A21")


def og_logo(size=1024, path=None):
    """OLD GRAVY in white on a navy square, a gravy boat pouring over the words (the parody: navy - gravy)"""
    im, d = canvas(size, size)
    W = size * SS
    d.rectangle([0, 0, W - 1, W - 1], fill=OG_NAVY)
    text_c(d, (W * 0.5, W * 0.6), "OLD", text_fit(d, "OLD", "Black", W * 0.8, int(W * 0.22)), OG_WHITE)
    text_c(d, (W * 0.5, W * 0.8), "GRAVY", text_fit(d, "GRAVY", "Black", W * 0.86, int(W * 0.2)), OG_WHITE)
    d.chord([W * 0.26, W * 0.08, W * 0.7, W * 0.44], 0, 180, fill=OG_WHITE)
    d.polygon([(W * 0.66, W * 0.26), (W * 0.84, W * 0.18), (W * 0.8, W * 0.27)], fill=OG_WHITE)
    d.rectangle([W * 0.4, W * 0.42, W * 0.56, W * 0.45], fill=OG_WHITE)
    d.arc([W * 0.14, W * 0.14, W * 0.34, W * 0.34], 90, 270, fill=OG_WHITE, width=int(W * 0.025))
    d.line([W * 0.82, W * 0.25, W * 0.84, W * 0.44], fill=OG_BROWN, width=int(W * 0.025))
    done(im, path or os.path.join(OUT, "oldgravy/logo.png"), size, size)


def og_clothes(d, cx, cy, s, i):
    """shirt, T-shirt, jeans, dress, skirt, jacket, shoes, hat"""
    k = OG_NAVY; w = int(s * 0.05)
    if i in (0, 1, 5):
        col = (hexc("#FFFFFF"), hexc("#E4002B"), hexc("#7A4A21"))[(0, 1, 5).index(i)]
        sl = 1.0 if i != 1 else 0.6
        d.polygon([(cx - s * 0.5, cy - s * 0.8), (cx - s, cy - s * 0.5), (cx - s * (1.0 if sl > 0.8 else 0.9), cy - s * (0.5 - sl * 0.6)), (cx - s * 0.55, cy - s * 0.1),
                   (cx - s * 0.55, cy + s), (cx + s * 0.55, cy + s), (cx + s * 0.55, cy - s * 0.1), (cx + s * (1.0 if sl > 0.8 else 0.9), cy - s * (0.5 - sl * 0.6)),
                   (cx + s, cy - s * 0.5), (cx + s * 0.5, cy - s * 0.8)], fill=col, outline=k)
        if i == 0: d.polygon([(cx - s * 0.2, cy - s * 0.8), (cx, cy - s * 0.5), (cx + s * 0.2, cy - s * 0.8)], fill=hexc("#BBD3EA"), outline=k)
        if i == 5: d.line([cx, cy - s * 0.7, cx, cy + s], fill=k, width=w)
    elif i == 2:
        d.polygon([(cx - s * 0.6, cy - s), (cx + s * 0.6, cy - s), (cx + s * 0.65, cy + s), (cx + s * 0.1, cy + s), (cx, cy - s * 0.3), (cx - s * 0.1, cy + s), (cx - s * 0.65, cy + s)], fill=hexc("#3B5F8F"), outline=k)
    elif i == 3:
        d.polygon([(cx - s * 0.3, cy - s), (cx + s * 0.3, cy - s), (cx + s * 0.35, cy - s * 0.3), (cx + s * 0.8, cy + s), (cx - s * 0.8, cy + s), (cx - s * 0.35, cy - s * 0.3)], fill=hexc("#C2185B"), outline=k)
    elif i == 4:
        d.polygon([(cx - s * 0.5, cy - s * 0.5), (cx + s * 0.5, cy - s * 0.5), (cx + s * 0.85, cy + s * 0.7), (cx - s * 0.85, cy + s * 0.7)], fill=hexc("#6A4C93"), outline=k)
    elif i == 6:
        d.polygon([(cx - s, cy + s * 0.5), (cx - s, cy - s * 0.2), (cx - s * 0.3, cy - s * 0.2), (cx + s * 0.9, cy + s * 0.25), (cx + s, cy + s * 0.5)], fill=hexc("#4E342E"), outline=k)
    else:
        d.ellipse([cx - s, cy + s * 0.1, cx + s, cy + s * 0.5], fill=hexc("#C9A97A"), outline=k)
        d.rounded_rectangle([cx - s * 0.55, cy - s * 0.6, cx + s * 0.55, cy + s * 0.3], radius=s * 0.3, fill=hexc("#C9A97A"), outline=k)
        d.rectangle([cx - s * 0.55, cy, cx + s * 0.55, cy + s * 0.15], fill=OG_NAVY)


def oldgravy():
    o = os.path.join(OUT, "oldgravy"); L = os.path.join(o, "logo.png")
    og_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 2000, 128, OG_NAVY, OG_YEL, L, "OLD GRAVY", OG_WHITE, "CLOTHES FOR THE WHOLE FAMILY. GRAVY NOT INCLUDED.", OG_WHITE)
    for nm, t, c, tc in (("dept_women", "WOMEN", OG_NAVY, OG_WHITE), ("dept_men", "MEN", OG_NAVY, OG_WHITE), ("dept_kids", "KIDS", OG_YEL, OG_NAVY),
                         ("dept_shoes", "SHOES", OG_NAVY, OG_WHITE), ("dept_sale", "SALE", OG_RED, OG_WHITE), ("fitting", "FITTING ROOMS", OG_NAVY, OG_YEL),
                         ("checkout", "CHECKOUT", OG_YEL, OG_NAVY)):
        g_hanging(os.path.join(o, nm + ".png"), t, c, OG_WHITE if c != OG_NAVY else OG_YEL, tc)
    g_cards(os.path.join(o, "words.png"), "CLOTHES WORDS", ["shirt", "T-shirt", "jeans", "dress", "skirt", "jacket", "shoes", "hat"], 4,
            OG_GREY, OG_NAVY, OG_WHITE, OG_NAVY, draw=og_clothes)
    g_menu(os.path.join(o, "phrases.png"), "IN THE SHOP", [("\"Can I try this on?\"", ""), ("\"Do you have this in a large?\"", ""),
           ("\"It's too small. / It's too big.\"", ""), ("\"Where are the fitting rooms?\"", ""), ("\"I'll take it.\"", "")], OG_WHITE, OG_NAVY, OG_NAVY, OG_RED)
    g_menu(os.path.join(o, "sizes.png"), "SIZES", [("XS  extra small", "0 - 2"), ("S  small", "4 - 6"), ("M  medium", "8 - 10"),
           ("L  large", "12 - 14"), ("XL  extra large", "16 - 18")], OG_NAVY, OG_YEL, OG_WHITE, OG_YEL)
    for nm, a, b in (("poster_sale", "50% OFF", "EVERYTHING WITH A RED TAG"), ("poster_jeans", "JEANS $19", "ALL FITS. ALL WEEK.")):
        im, d = canvas(600, 840, OG_RED if nm == "poster_sale" else OG_YEL)
        W, H = 600 * SS, 840 * SS
        tc = OG_WHITE if nm == "poster_sale" else OG_NAVY
        text_c(d, (W / 2, H * 0.4), a, text_fit(d, a, "Black", W * 0.88, int(H * 0.2)), tc)
        text_c(d, (W / 2, H * 0.62), b, text_fit(d, b, "Bold", W * 0.86, int(H * 0.05)), tc)
        lg = Image.open(L).resize((int(W * 0.3), int(W * 0.3)), Image.LANCZOS); im.alpha_composite(lg, (int(W * 0.35), int(H * 0.74)))
        done(im, os.path.join(o, nm + ".png"), 600, 840, rgb=True)
    g_notice(os.path.join(o, "notice_fitting.png"), "MAX 6 ITEMS", "Please hang up what you don't take", OG_WHITE, OG_NAVY, OG_NAVY, OG_RED)
    g_notice(os.path.join(o, "notice_staff.png"), "STAFF ONLY", "", OG_GREY, OG_NAVY, OG_NAVY, OG_NAVY)
    counter_panel(os.path.join(o, "counter_front.png"), OG_NAVY, OG_YEL, L)
    g_window(os.path.join(o, "window.png"), L, "NEW SEASON  •  50% OFF", "WOMEN  •  MEN  •  KIDS  •  BABY", OG_WHITE, OG_WHITE, OG_NAVY)


# ================================================================================================================ PLANET FITLESS
PF_PURPLE = hexc("#5C2D91"); PF_YEL = hexc("#FFD100"); PF_WHITE = hexc("#FFFFFF"); PF_DARK = hexc("#221B2E"); PF_GREY = hexc("#EFECF4")


def pf_logo(size=1024, path=None):
    """a yellow planet with a purple ring, a little couch sitting on the ring (the parody: fitless)"""
    im, d = canvas(size, size)
    W = size * SS
    d.ellipse([0, 0, W - 1, W - 1], fill=PF_PURPLE)
    cx, cy, r = W * 0.5, W * 0.48, W * 0.26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PF_YEL)
    d.arc([cx - r * 1.65, cy - r * 0.45, cx + r * 1.65, cy + r * 0.45], 0, 180, fill=PF_WHITE, width=int(W * 0.035))
    d.arc([cx - r * 1.65, cy - r * 0.45, cx + r * 1.65, cy + r * 0.45], 200, 340, fill=PF_WHITE, width=int(W * 0.02))
    sx, sy = cx + r * 0.95, cy + r * 0.2
    d.rounded_rectangle([sx - W * 0.09, sy - W * 0.07, sx + W * 0.09, sy], radius=W * 0.02, fill=hexc("#E4572E"))
    d.rounded_rectangle([sx - W * 0.11, sy - W * 0.04, sx + W * 0.11, sy + W * 0.035], radius=W * 0.02, fill=hexc("#B83B1E"))
    text_c(d, (W * 0.5, W * 0.86), "FITLESS", text_fit(d, "FITLESS", "Black", W * 0.6, int(W * 0.1)), PF_WHITE)
    done(im, path or os.path.join(OUT, "planetfitless/logo.png"), size, size)


def pf_moves(d, cx, cy, s, i):
    """stick figures: lift, push, pull, run, stretch, jump, sit up, breathe"""
    k = PF_PURPLE; w = int(s * 0.12)
    def fig(hx, hy, body, arms, legs):
        d.ellipse([hx - s * 0.18, hy - s * 0.18, hx + s * 0.18, hy + s * 0.18], fill=k)
        d.line(body, fill=k, width=w)
        for a in arms + legs: d.line(a, fill=k, width=w)
    if i == 0:
        fig(cx, cy - s * 0.45, [cx, cy - s * 0.27, cx, cy + s * 0.4], [[cx, cy - s * 0.1, cx - s * 0.5, cy - s * 0.9], [cx, cy - s * 0.1, cx + s * 0.5, cy - s * 0.9]], [[cx, cy + s * 0.4, cx - s * 0.35, cy + s], [cx, cy + s * 0.4, cx + s * 0.35, cy + s]])
        d.line([cx - s * 0.9, cy - s * 0.9, cx + s * 0.9, cy - s * 0.9], fill=PF_DARK, width=w); [d.ellipse([x - s * 0.15, cy - s * 1.1, x + s * 0.15, cy - s * 0.7], fill=PF_DARK) for x in (cx - s * 0.9, cx + s * 0.9)]
    elif i == 1:
        fig(cx - s * 0.6, cy - s * 0.1, [cx - s * 0.45, cy, cx + s * 0.6, cy + s * 0.25], [[cx - s * 0.35, cy + s * 0.05, cx - s * 0.35, cy + s * 0.7]], [[cx + s * 0.6, cy + s * 0.25, cx + s, cy + s * 0.7]])
        d.line([cx - s, cy + s * 0.72, cx + s, cy + s * 0.72], fill=PF_DARK, width=w // 2)
    elif i == 2:
        fig(cx, cy - s * 0.2, [cx, cy - s * 0.02, cx, cy + s * 0.6], [[cx, cy + s * 0.15, cx + s * 0.8, cy + s * 0.1], [cx, cy + s * 0.25, cx + s * 0.8, cy + s * 0.2]], [[cx, cy + s * 0.6, cx - s * 0.4, cy + s], [cx, cy + s * 0.6, cx + s * 0.2, cy + s]])
        d.line([cx + s * 0.85, cy - s, cx + s * 0.85, cy + s], fill=PF_DARK, width=w // 2)
    elif i == 3:
        fig(cx + s * 0.1, cy - s * 0.6, [cx + s * 0.05, cy - s * 0.42, cx - s * 0.1, cy + s * 0.25], [[cx, cy - s * 0.2, cx + s * 0.5, cy], [cx, cy - s * 0.2, cx - s * 0.5, cy - s * 0.4]], [[cx - s * 0.1, cy + s * 0.25, cx + s * 0.5, cy + s * 0.6], [cx - s * 0.1, cy + s * 0.25, cx - s * 0.6, cy + s]])
    elif i == 4:
        fig(cx, cy - s * 0.6, [cx, cy - s * 0.42, cx, cy + s * 0.3], [[cx, cy - s * 0.3, cx - s * 0.2, cy - s], [cx, cy - s * 0.3, cx + s * 0.2, cy - s]], [[cx, cy + s * 0.3, cx - s * 0.8, cy + s], [cx, cy + s * 0.3, cx + s * 0.8, cy + s]])
    elif i == 5:
        fig(cx, cy - s * 0.75, [cx, cy - s * 0.57, cx, cy + s * 0.1], [[cx, cy - s * 0.4, cx - s * 0.6, cy - s * 0.9], [cx, cy - s * 0.4, cx + s * 0.6, cy - s * 0.9]], [[cx, cy + s * 0.1, cx - s * 0.5, cy + s * 0.6], [cx, cy + s * 0.1, cx + s * 0.5, cy + s * 0.6]])
        d.line([cx - s, cy + s, cx + s, cy + s], fill=PF_DARK, width=w // 2)
    elif i == 6:
        fig(cx - s * 0.3, cy - s * 0.2, [cx - s * 0.2, cy - s * 0.05, cx + s * 0.3, cy + s * 0.6], [[cx - s * 0.1, cy + s * 0.1, cx - s * 0.5, cy - s * 0.3]], [[cx + s * 0.3, cy + s * 0.6, cx + s * 0.8, cy + s * 0.2], [cx + s * 0.8, cy + s * 0.2, cx + s, cy + s * 0.65]])
        d.line([cx - s, cy + s * 0.68, cx + s, cy + s * 0.68], fill=PF_DARK, width=w // 2)
    else:
        fig(cx, cy - s * 0.3, [cx, cy - s * 0.12, cx, cy + s * 0.5], [[cx, cy + s * 0.05, cx - s * 0.5, cy + s * 0.3], [cx, cy + s * 0.05, cx + s * 0.5, cy + s * 0.3]], [[cx, cy + s * 0.5, cx - s * 0.6, cy + s * 0.8], [cx, cy + s * 0.5, cx + s * 0.6, cy + s * 0.8]])
        for a in (-1, 1): d.arc([cx + a * s * 0.5 - s * 0.3, cy - s * 0.9, cx + a * s * 0.5 + s * 0.3, cy - s * 0.3], 200 if a < 0 else -20, 340 if a < 0 else 160, fill=hexc("#7FB3E0"), width=w // 2)


def planetfitless():
    o = os.path.join(OUT, "planetfitless"); L = os.path.join(o, "logo.png")
    pf_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 1800, 300, PF_PURPLE, PF_YEL, L, "PLANET FITLESS", PF_YEL, "THE NO-SWEAT ZONE  •  OPEN 24/7", PF_WHITE)
    g_band(os.path.join(o, "band_side.png"), 2000, 200, PF_PURPLE, PF_YEL, L, "PLANET FITLESS", PF_YEL, "$10 A MONTH  •  NO JUDGEMENT, NO RESULTS", PF_WHITE)
    for nm, t in (("zone_cardio", "CARDIO"), ("zone_weights", "WEIGHTS"), ("zone_stretch", "STRETCH"), ("lockers", "LOCKER ROOMS"), ("front_desk", "FRONT DESK")):
        g_hanging(os.path.join(o, nm + ".png"), t, PF_PURPLE if nm != "front_desk" else PF_YEL, PF_YEL if nm != "front_desk" else PF_PURPLE, PF_YEL if nm != "front_desk" else PF_PURPLE)
    g_cards(os.path.join(o, "words.png"), "GYM WORDS", ["lift!", "push!", "pull!", "run!", "stretch!", "jump!", "sit up!", "breathe!"], 4,
            PF_GREY, PF_PURPLE, PF_YEL, PF_DARK, draw=pf_moves)
    g_menu(os.path.join(o, "prices.png"), "MEMBERSHIP", [("Classic", "$10 / month"), ("Black Card", "$25 / month"), ("Day pass", "$5"),
           ("Towel", "$1"), ("Personal trainer", "Ask us")], PF_PURPLE, PF_YEL, PF_WHITE, PF_YEL, "\"How do I use this machine?\"")
    g_notice(os.path.join(o, "notice_pizza.png"), "FREE PIZZA MONDAYS", "Seriously. Every Monday.", PF_YEL, PF_PURPLE, PF_PURPLE, PF_DARK)
    g_notice(os.path.join(o, "notice_rack.png"), "RE-RACK YOUR WEIGHTS", "Put them back. Thank you!", PF_WHITE, PF_PURPLE, PF_PURPLE, PF_DARK)
    g_notice(os.path.join(o, "notice_grunt.png"), "NO GRUNTING", "This is a no-sweat zone", PF_WHITE, PF_YEL, PF_PURPLE, PF_DARK)
    g_notice(os.path.join(o, "notice_wipe.png"), "WIPE IT DOWN", "after you use it", PF_WHITE, PF_PURPLE, PF_PURPLE, PF_DARK)
    counter_panel(os.path.join(o, "counter_front.png"), PF_PURPLE, PF_YEL, L)
    g_window(os.path.join(o, "window.png"), L, "JOIN FOR $10", "OPEN 24 HOURS  •  7 DAYS", PF_YEL, PF_WHITE, PF_PURPLE)


# ================================================================================================ CROWNADO PUBLIC LIBRARY
LB_GREEN = hexc("#1E5B3A"); LB_GOLD = hexc("#D4A72C"); LB_CREAM = hexc("#FAF4E4"); LB_DARK = hexc("#22302A"); LB_RED = hexc("#A33B2B")


def lb_logo(size=1024, path=None):
    """an open book under a small gold crown, on green"""
    im, d = canvas(size, size)
    W = size * SS
    d.ellipse([0, 0, W - 1, W - 1], fill=LB_GREEN)
    cx = W / 2
    for sx in (-1, 1):
        d.polygon([(cx, W * 0.42), (cx + sx * W * 0.3, W * 0.36), (cx + sx * W * 0.3, W * 0.68), (cx, W * 0.74)], fill=LB_CREAM)
        for k in range(4):
            y = W * (0.45 + k * 0.06)
            d.line([cx + sx * W * 0.05, y + W * 0.01, cx + sx * W * 0.25, y - W * 0.02], fill=LB_GREEN, width=int(W * 0.01))
    d.polygon([(cx - W * 0.14, W * 0.3), (cx - W * 0.14, W * 0.16), (cx - W * 0.07, W * 0.23), (cx, W * 0.13), (cx + W * 0.07, W * 0.23), (cx + W * 0.14, W * 0.16), (cx + W * 0.14, W * 0.3)], fill=LB_GOLD)
    text_c(d, (cx, W * 0.86), "LIBRARY", text_fit(d, "LIBRARY", "Black", W * 0.5, int(W * 0.09)), LB_GOLD)
    done(im, path or os.path.join(OUT, "library/logo.png"), size, size)


def library():
    o = os.path.join(OUT, "library"); L = os.path.join(o, "logo.png")
    lb_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 1300, 100, LB_GREEN, LB_GOLD, L, "CROWNADO PUBLIC LIBRARY", LB_CREAM, "FREE FOR EVERYONE  •  OPEN 9 - 8", LB_GOLD)
    for nm, t in (("sec_fiction", "FICTION"), ("sec_nonfiction", "NON-FICTION"), ("sec_history", "LOCAL HISTORY"), ("sec_children", "CHILDREN"),
                  ("sec_news", "NEWSPAPERS"), ("sec_computers", "COMPUTERS"), ("sec_reading", "READING ROOM"), ("sec_ask", "ASK HERE"), ("sec_learn", "LEARN ENGLISH")):
        g_hanging(os.path.join(o, nm + ".png"), t, LB_GREEN if nm != "sec_ask" else LB_GOLD, LB_GOLD if nm != "sec_ask" else LB_GREEN, LB_CREAM if nm != "sec_ask" else LB_GREEN)
    g_menu(os.path.join(o, "ask.png"), "ASK A LIBRARIAN", [("\"I'd like a library card.\"", ""), ("\"Can I borrow this book?\"", ""),
           ("\"When is it due back?\"", ""), ("\"Where can I find books about ...?\"", ""), ("\"Can I use a computer?\"", "")], LB_CREAM, LB_GREEN, LB_DARK, LB_RED)
    g_menu(os.path.join(o, "hours.png"), "OPENING HOURS", [("Monday - Friday", "9 AM - 8 PM"), ("Saturday", "10 AM - 5 PM"), ("Sunday", "closed"),
           ("Story time", "Sat 10 AM"), ("Library card", "FREE")], LB_GREEN, LB_GOLD, LB_CREAM, LB_GOLD)
    # the word of the day: a big word, what it means, how you say it in a sentence
    im, d = canvas(1200, 700, LB_CREAM)
    W, H = 1200 * SS, 700 * SS
    d.rectangle([0, 0, W, H * 0.18], fill=LB_GREEN)
    text_c(d, (W / 2, H * 0.09), "WORD OF THE DAY", text_fit(d, "WORD OF THE DAY", "Black", W * 0.9, int(H * 0.11)), LB_GOLD)
    text_c(d, (W / 2, H * 0.38), "borrow", font(int(H * 0.22), "Black"), LB_GREEN)
    text_c(d, (W / 2, H * 0.58), "(verb) to take something and give it back later", text_fit(d, "(verb) to take something and give it back later", "Bold", W * 0.9, int(H * 0.06)), LB_DARK)
    text_c(d, (W / 2, H * 0.76), "\"Can I borrow this book for two weeks?\"", text_fit(d, "\"Can I borrow this book for two weeks?\"", "SemiBold", W * 0.9, int(H * 0.065)), LB_RED)
    text_c(d, (W / 2, H * 0.9), "lend  •  return  •  due  •  late", text_fit(d, "lend  •  return  •  due  •  late", "Bold", W * 0.9, int(H * 0.05)), LB_GREEN)
    done(im, os.path.join(o, "word_of_day.png"), 1200, 700, rgb=True)
    ww = ["author", "title", "page", "chapter", "story", "poem", "map", "dictionary"]
    g_cards(os.path.join(o, "word_wall.png"), "WORD WALL", ww, 4, LB_CREAM, LB_GREEN, LB_GOLD, LB_DARK, w=1600, h=700,
            draw=lambda d, cx, cy, sz, i: text_c(d, (cx, cy), ww[i][0].upper() + ww[i][0], font(int(sz * 1.3), "Black"), (LB_GREEN, LB_RED, LB_GOLD)[i % 3]))
    g_notice(os.path.join(o, "notice_quiet.png"), "QUIET PLEASE", "People are reading", LB_CREAM, LB_GREEN, LB_GREEN, LB_DARK)
    g_notice(os.path.join(o, "notice_lessons.png"), "THE LESSON PAGES", "Read with us here. Ask for a copy.", LB_CREAM, LB_GOLD, LB_GREEN, LB_RED)
    g_notice(os.path.join(o, "notice_story.png"), "STORY TIME", "Saturday 10 AM. Children and parents welcome!", hexc("#FFF2CC"), LB_RED, LB_RED, LB_DARK)
    counter_panel(os.path.join(o, "counter_front.png"), LB_GREEN, LB_GOLD, L)


# ================================================================================================ ENGLISH CLUB
EC_ORANGE = hexc("#F28C28"); EC_BLUE = hexc("#1F6FB2"); EC_CREAM = hexc("#FFF8EC"); EC_DARK = hexc("#23303B"); EC_GREEN = hexc("#2E9E5B")


def ec_logo(size=1024, path=None):
    """two speech bubbles, Hi! and Hello!"""
    im, d = canvas(size, size)
    W = size * SS
    d.rounded_rectangle([0, 0, W - 1, W - 1], radius=W * 0.12, fill=EC_CREAM)
    for (x0, y0, x1, y1, col, tail, t) in ((0.06, 0.1, 0.62, 0.46, EC_ORANGE, -1, "Hi!"), (0.36, 0.44, 0.94, 0.8, EC_BLUE, 1, "Hello!")):
        d.rounded_rectangle([W * x0, W * y0, W * x1, W * y1], radius=W * 0.1, fill=col)
        tx = W * (x0 + 0.12) if tail < 0 else W * (x1 - 0.12)
        d.polygon([(tx - W * 0.05, W * y1 - 2), (tx + W * 0.05, W * y1 - 2), (tx + tail * W * 0.08, W * (y1 + 0.1))], fill=col)
        text_c(d, (W * (x0 + x1) / 2, W * (y0 + y1) / 2), t, text_fit(d, t, "Black", W * (x1 - x0) * 0.8, int(W * 0.16)), EC_CREAM)
    text_c(d, (W / 2, W * 0.92), "ENGLISH CLUB", text_fit(d, "ENGLISH CLUB", "Black", W * 0.8, int(W * 0.08)), EC_DARK)
    done(im, path or os.path.join(OUT, "englishclub/logo.png"), size, size)


def englishclub():
    o = os.path.join(OUT, "englishclub"); L = os.path.join(o, "logo.png")
    ec_logo(1024)
    g_band(os.path.join(o, "banner.png"), 2000, 300, EC_BLUE, EC_ORANGE, L, "ENGLISH CLUB", EC_CREAM, "Tuesday & Thursday 6 PM  •  everyone welcome  •  free", EC_CREAM)
    g_window(os.path.join(o, "poster_tonight.png"), L, "ENGLISH CLUB TONIGHT", "6 PM  •  FREE  •  ALL LEVELS", EC_BLUE, EC_ORANGE, EC_CREAM)
    for i, t in enumerate(("your weekend", "food you love", "your family", "your job", "travel", "films and music")):
        im, d = canvas(600, 300, EC_CREAM)
        W, H = 600 * SS, 300 * SS
        d.rectangle([0, 0, W, H * 0.32], fill=(EC_ORANGE, EC_BLUE, EC_GREEN)[i % 3])
        text_c(d, (W / 2, H * 0.16), "TALK ABOUT", text_fit(d, "TALK ABOUT", "Black", W * 0.8, int(H * 0.2)), EC_CREAM)
        text_c(d, (W / 2, H * 0.64), t, text_fit(d, t, "Black", W * 0.86, int(H * 0.24)), EC_DARK)
        done(im, os.path.join(o, "topic_%d.png" % i), 600, 300, rgb=True)
    g_menu(os.path.join(o, "starters.png"), "CONVERSATION STARTERS", [("\"How was your weekend?\"", ""), ("\"Where are you from?\"", ""),
           ("\"What do you do?\"", ""), ("\"What do you like to do?\"", ""), ("\"Have you ever been to ...?\"", ""), ("\"Sorry, can you say that again?\"", "")],
           EC_CREAM, EC_BLUE, EC_DARK, EC_ORANGE)
    g_menu(os.path.join(o, "schedule.png"), "THIS WEEK", [("Tuesday 6 PM", "Beginners"), ("Thursday 6 PM", "Conversation"), ("Saturday 11 AM", "Grammar café"),
           ("Sunday 3 PM", "Film club")], EC_BLUE, EC_ORANGE, EC_CREAM, EC_ORANGE, "Crownado Community Center")
    # today's topic on the whiteboard
    im, d = canvas(1200, 600, (255, 255, 255))
    W, H = 1200 * SS, 600 * SS
    text_c(d, (W / 2, H * 0.14), "TODAY: AT THE DOCTOR", text_fit(d, "TODAY: AT THE DOCTOR", "Black", W * 0.9, int(H * 0.12)), EC_BLUE)
    for k, t in enumerate(("I have a headache.", "My back hurts.", "How long have you felt like this?", "Take this twice a day.")):
        d.text((W * 0.08, H * (0.34 + k * 0.16)), "• " + t, font=text_fit(d, "• " + t, "Bold", W * 0.85, int(H * 0.08)), fill=EC_DARK if k % 2 == 0 else hexc("#C0392B"), anchor="lm")
    done(im, os.path.join(o, "today.png"), 1200, 600, rgb=True)
    g_notice(os.path.join(o, "notice_hello.png"), "HELLO my name is", "take a sticker, write your name", hexc("#FFFFFF"), hexc("#C0392B"), hexc("#C0392B"), EC_DARK)
    g_notice(os.path.join(o, "notice_tea.png"), "TEA & COFFEE", "help yourself, 50¢ in the jar", EC_CREAM, EC_ORANGE, EC_ORANGE, EC_DARK)
    g_notice(os.path.join(o, "notice_books.png"), "BOOK SWAP", "Take a book, leave a book", EC_CREAM, EC_GREEN, EC_GREEN, EC_DARK)
    g_notice(os.path.join(o, "notice_kitchen.png"), "KITCHEN", "volunteers only", EC_CREAM, EC_DARK, EC_DARK, EC_DARK)


# ================================================================================================ CROWNADO DRIVING SCHOOL
DS_RED = hexc("#C62828"); DS_WHITE = hexc("#FFFFFF"); DS_DARK = hexc("#1E1E24"); DS_YEL = hexc("#FFC107"); DS_GREY = hexc("#ECEFF1")


def ds_logo(size=1024, path=None):
    """a steering wheel round a big L (the learner's plate), STUDENT DRIVER under it"""
    im, d = canvas(size, size)
    W = size * SS
    d.rounded_rectangle([0, 0, W - 1, W - 1], radius=W * 0.1, fill=DS_WHITE)
    cx, cy, r = W / 2, W * 0.44, W * 0.34
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=DS_DARK, width=int(W * 0.06))
    d.rectangle([cx - W * 0.16, cy - W * 0.16, cx + W * 0.16, cy + W * 0.16], fill=DS_RED)
    text_c(d, (cx, cy), "L", font(int(W * 0.3), "Black"), DS_WHITE)
    for a in (90, 210, 330):
        x, y = cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
        d.line([cx + W * 0.16 * math.cos(math.radians(a)), cy + W * 0.16 * math.sin(math.radians(a)), x, y], fill=DS_DARK, width=int(W * 0.05))
    text_c(d, (cx, W * 0.9), "STUDENT DRIVER", text_fit(d, "STUDENT DRIVER", "Black", W * 0.86, int(W * 0.1)), DS_RED)
    done(im, path or os.path.join(OUT, "drivingschool/logo.png"), size, size)


def ds_signs(d, cx, cy, s, i):
    """road signs: STOP, YIELD, NO ENTRY, ONE WAY, SPEED LIMIT 25, NO PARKING, SCHOOL, PEDESTRIAN CROSSING"""
    w = int(s * 0.08)
    if i == 0:
        pts = [(cx + s * math.cos(math.radians(22.5 + k * 45)), cy + s * math.sin(math.radians(22.5 + k * 45))) for k in range(8)]
        d.polygon(pts, fill=DS_RED, outline=DS_WHITE); text_c(d, (cx, cy), "STOP", font(int(s * 0.5), "Black"), DS_WHITE)
    elif i == 1:
        d.polygon([(cx - s, cy - s * 0.8), (cx + s, cy - s * 0.8), (cx, cy + s)], fill=DS_RED)
        d.polygon([(cx - s * 0.62, cy - s * 0.58), (cx + s * 0.62, cy - s * 0.58), (cx, cy + s * 0.55)], fill=DS_WHITE)
    elif i == 2:
        d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=DS_RED); d.rectangle([cx - s * 0.7, cy - s * 0.18, cx + s * 0.7, cy + s * 0.18], fill=DS_WHITE)
    elif i == 3:
        d.rectangle([cx - s * 1.2, cy - s * 0.4, cx + s * 1.2, cy + s * 0.4], fill=DS_DARK)
        d.polygon([(cx - s, cy - s * 0.12), (cx + s * 0.5, cy - s * 0.12), (cx + s * 0.5, cy - s * 0.3), (cx + s, cy), (cx + s * 0.5, cy + s * 0.3), (cx + s * 0.5, cy + s * 0.12), (cx - s, cy + s * 0.12)], fill=DS_WHITE)
    elif i == 4:
        d.rectangle([cx - s * 0.7, cy - s, cx + s * 0.7, cy + s], fill=DS_WHITE, outline=DS_DARK, width=w)
        text_c(d, (cx, cy - s * 0.5), "SPEED", font(int(s * 0.3), "Black"), DS_DARK); text_c(d, (cx, cy - s * 0.15), "LIMIT", font(int(s * 0.3), "Black"), DS_DARK)
        text_c(d, (cx, cy + s * 0.45), "25", font(int(s * 0.7), "Black"), DS_DARK)
    elif i == 5:
        d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=hexc("#1F5FA8"), outline=DS_RED, width=int(s * 0.18))
        d.line([cx - s * 0.65, cy - s * 0.65, cx + s * 0.65, cy + s * 0.65], fill=DS_RED, width=int(s * 0.18))
    elif i == 6:
        d.polygon([(cx, cy - s), (cx + s * 0.8, cy - s * 0.2), (cx + s * 0.8, cy + s), (cx - s * 0.8, cy + s), (cx - s * 0.8, cy - s * 0.2)], fill=hexc("#C6E03A"), outline=DS_DARK)
        text_c(d, (cx, cy + s * 0.35), "SCHOOL", font(int(s * 0.32), "Black"), DS_DARK)
    else:
        d.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], fill=DS_YEL, outline=DS_DARK)
        d.ellipse([cx - s * 0.1, cy - s * 0.6, cx + s * 0.1, cy - s * 0.4], fill=DS_DARK)
        d.line([cx, cy - s * 0.4, cx, cy + s * 0.1], fill=DS_DARK, width=w); d.line([cx, cy + s * 0.1, cx - s * 0.25, cy + s * 0.5], fill=DS_DARK, width=w)
        d.line([cx, cy + s * 0.1, cx + s * 0.25, cy + s * 0.5], fill=DS_DARK, width=w); d.line([cx - s * 0.25, cy - s * 0.2, cx + s * 0.25, cy - s * 0.2], fill=DS_DARK, width=w)


def drivingschool():
    o = os.path.join(OUT, "drivingschool"); L = os.path.join(o, "logo.png")
    ds_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 1800, 200, DS_RED, DS_YEL, L, "CROWNADO DRIVING SCHOOL", DS_WHITE, "LESSONS  •  THEORY TEST  •  ROAD TEST", DS_WHITE)
    g_band(os.path.join(o, "band_side.png"), 1800, 200, DS_DARK, DS_RED, L, "LEARN TO DRIVE", DS_YEL, "FIRST LESSON $25  •  BOOK TODAY", DS_WHITE)
    g_cards(os.path.join(o, "road_signs.png"), "ROAD SIGNS", ["stop", "yield", "no entry", "one way", "speed limit", "no parking", "school zone", "crossing"], 4,
            DS_GREY, DS_DARK, DS_WHITE, DS_DARK, draw=ds_signs)
    g_menu(os.path.join(o, "rules.png"), "ROAD RULES", [("Stop at a red light.", ""), ("Look in your mirrors.", ""), ("Signal before you turn.", ""),
           ("Slow down near schools.", ""), ("Wear your seat belt.", ""), ("Don't use your phone.", "")], DS_WHITE, DS_RED, DS_DARK, DS_RED)
    g_menu(os.path.join(o, "prices.png"), "LESSONS", [("First lesson", "$25"), ("One hour", "$45"), ("Ten hours", "$399"), ("Theory test", "$30"),
           ("Car for the road test", "$60")], DS_DARK, DS_RED, DS_WHITE, DS_YEL, "\"I'd like to book a lesson.\"")
    g_hanging(os.path.join(o, "theory.png"), "THEORY TEST", DS_RED, DS_YEL, DS_WHITE)
    g_hanging(os.path.join(o, "reception.png"), "RECEPTION", DS_DARK, DS_RED, DS_WHITE)
    g_hanging(os.path.join(o, "classroom.png"), "CLASSROOM", DS_RED, DS_YEL, DS_WHITE)
    g_notice(os.path.join(o, "notice_pass.png"), "PASS RATE 98%*", "*of the people who passed", DS_YEL, DS_DARK, DS_DARK, DS_DARK)
    g_notice(os.path.join(o, "notice_book.png"), "BOOK YOUR TEST", "Bring your ID and your learner's permit", DS_WHITE, DS_RED, DS_RED, DS_DARK)
    g_notice(os.path.join(o, "notice_quiet.png"), "TEST IN PROGRESS", "Please be quiet", DS_WHITE, DS_RED, DS_RED, DS_DARK)
    counter_panel(os.path.join(o, "counter_front.png"), DS_RED, DS_YEL, L)
    g_window(os.path.join(o, "window.png"), L, "LEARN TO DRIVE", "FIRST LESSON $25  •  THEORY TEST INSIDE", DS_WHITE, DS_YEL, DS_RED)


# ================================================================================================ ONE-OFF PLACES (29 Nov)
PW_GREEN = hexc("#1E3A2A"); PW_GOLD = hexc("#E0B030"); PW_CREAM = hexc("#F6F0DC"); PW_RED = hexc("#A8322A")
TT_BLACK = hexc("#141414"); TT_RED = hexc("#C21F2B"); TT_CREAM = hexc("#F2E8D5"); TT_TEAL = hexc("#1F7A74")
CA_GREEN = hexc("#1B4332"); CA_GOLD = hexc("#D4A72C"); CA_CREAM = hexc("#F4ECD6"); CA_RED = hexc("#8E2C22"); CA_SLATE = hexc("#23282B")
AC_BLACK = hexc("#121014"); AC_PINK = hexc("#FF3FA4"); AC_CYAN = hexc("#2FE0E8"); AC_WHITE = hexc("#F4F4F4"); AC_YEL = hexc("#FFD23F")
HI_TERRA = hexc("#C0573A"); HI_NAVY = hexc("#1E3557"); HI_CREAM = hexc("#FAF1E0"); HI_SAND = hexc("#E8C987"); HI_SEA = hexc("#2F8FA6")


def pawn_logo(size=1024, path=None):
    """the pawnbroker's three gold balls hanging from a bar, an open book over them (TEXTBOOK)"""
    im, d = canvas(size, size)
    W = size * SS
    d.rounded_rectangle([0, 0, W - 1, W - 1], radius=W * 0.1, fill=PW_GREEN)
    d.rectangle([W * 0.18, W * 0.3, W * 0.82, W * 0.34], fill=PW_GOLD)
    for cx, cy in ((0.3, 0.6), (0.7, 0.6), (0.5, 0.78)):
        d.line([W * cx, W * 0.34, W * cx, W * cy], fill=PW_GOLD, width=int(W * 0.012))
        r = W * 0.1; d.ellipse([W * cx - r, W * cy - r, W * cx + r, W * cy + r], fill=PW_GOLD)
        d.ellipse([W * cx - r * 0.5, W * cy - r * 0.6, W * cx - r * 0.1, W * cy - r * 0.2], fill=hexc("#F6DA8A"))
    for sx in (-1, 1): d.polygon([(W * 0.5, W * 0.2), (W * 0.5 + sx * W * 0.2, W * 0.14), (W * 0.5 + sx * W * 0.2, W * 0.27), (W * 0.5, W * 0.29)], fill=PW_CREAM)
    done(im, path or os.path.join(OUT, "pawn/logo.png"), size, size)


def pawn():
    o = os.path.join(OUT, "pawn"); L = os.path.join(o, "logo.png")
    pawn_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 2000, 168, PW_GREEN, PW_GOLD, L, "TEXTBOOK PAWN & LOAN", PW_GOLD, "WE BUY  •  WE SELL  •  WE LEND  •  GOLD  •  GUITARS  •  TOOLS  •  TVs", PW_CREAM)
    for nm, t in (("we_buy", "WE BUY"), ("we_sell", "WE SELL"), ("loans", "LOANS")):
        g_hanging(os.path.join(o, nm + ".png"), t, PW_GOLD if nm != "loans" else PW_RED, PW_GREEN, PW_GREEN if nm != "loans" else PW_CREAM)
    g_menu(os.path.join(o, "phrases.png"), "AT THE PAWN SHOP", [("\"How much will you give me for this?\"", ""), ("\"I'd like to sell my watch.\"", ""),
           ("\"Can I see that guitar?\"", ""), ("\"That's too expensive.\"", ""), ("\"Can you do fifty dollars?\"", "")], PW_CREAM, PW_GOLD, PW_GREEN, PW_RED)
    g_menu(os.path.join(o, "deals.png"), "TODAY'S DEALS", [("Guitar", "$120"), ("TV, 40 inch", "$90"), ("Drill", "$35"), ("Gold ring", "$210"),
           ("Bicycle", "$75"), ("Watch", "$60")], PW_GREEN, PW_GOLD, PW_CREAM, PW_GOLD, "Everything has a price.")
    g_notice(os.path.join(o, "notice_id.png"), "NO ID, NO DEAL", "We check every ID. Every time.", PW_CREAM, PW_RED, PW_RED, PW_GREEN)
    g_notice(os.path.join(o, "notice_loan.png"), "CASH LOANS", "30 days. Bring it back, take it home.", PW_CREAM, PW_GOLD, PW_GREEN, PW_RED)
    g_notice(os.path.join(o, "notice_staff.png"), "STAFF ONLY", "", PW_CREAM, PW_GREEN, PW_GREEN, PW_GREEN)
    counter_panel(os.path.join(o, "counter_front.png"), PW_GREEN, PW_GOLD, L)
    g_window(os.path.join(o, "window.png"), L, "WE BUY GOLD", "GUITARS  •  TOOLS  •  TVs  •  LOANS", PW_GOLD, PW_CREAM, PW_GREEN)


def tattoo_logo(size=1024, path=None):
    """a black anchor with a red banner across it"""
    im, d = canvas(size, size)
    W = size * SS
    d.ellipse([0, 0, W - 1, W - 1], fill=TT_CREAM)
    d.ellipse([W * 0.03, W * 0.03, W * 0.97, W * 0.97], outline=TT_BLACK, width=int(W * 0.02))
    cx = W / 2; k = TT_BLACK; w = int(W * 0.06)
    d.ellipse([cx - W * 0.06, W * 0.12, cx + W * 0.06, W * 0.24], outline=k, width=int(W * 0.03))
    d.line([cx, W * 0.24, cx, W * 0.8], fill=k, width=w)
    d.line([cx - W * 0.16, W * 0.32, cx + W * 0.16, W * 0.32], fill=k, width=int(W * 0.045))
    d.arc([cx - W * 0.3, W * 0.42, cx + W * 0.3, W * 0.86], 20, 160, fill=k, width=w)
    for sx in (-1, 1): d.polygon([(cx + sx * W * 0.3, W * 0.6), (cx + sx * W * 0.36, W * 0.72), (cx + sx * W * 0.22, W * 0.7)], fill=k)
    d.polygon([(W * 0.08, W * 0.48), (W * 0.92, W * 0.48), (W * 0.86, W * 0.56), (W * 0.92, W * 0.64), (W * 0.08, W * 0.64), (W * 0.14, W * 0.56)], fill=TT_RED)
    text_c(d, (cx, W * 0.56), "BLACK ANCHOR", text_fit(d, "BLACK ANCHOR", "Black", W * 0.66, int(W * 0.08)), TT_CREAM)
    done(im, path or os.path.join(OUT, "tattoo/logo.png"), size, size)


def tt_body(d, cx, cy, s, i):
    """a body's outline, the part named in red: arm, shoulder, back, ankle, wrist, neck, chest, leg"""
    k = hexc("#B9B2A6"); red = TT_RED
    head = [cx - s * 0.18, cy - s, cx + s * 0.18, cy - s * 0.64]
    torso = [cx - s * 0.3, cy - s * 0.58, cx + s * 0.3, cy + s * 0.1]
    parts = {"neck": [cx - s * 0.08, cy - s * 0.66, cx + s * 0.08, cy - s * 0.56], "chest": [cx - s * 0.28, cy - s * 0.52, cx + s * 0.28, cy - s * 0.26],
             "back": [cx - s * 0.28, cy - s * 0.4, cx + s * 0.28, cy + s * 0.05]}
    d.ellipse(head, fill=k); d.rounded_rectangle(torso, radius=s * 0.08, fill=k)
    for sx in (-1, 1):
        d.line([cx + sx * s * 0.3, cy - s * 0.52, cx + sx * s * 0.48, cy + s * 0.05], fill=k, width=int(s * 0.12))
        d.line([cx + sx * s * 0.14, cy + s * 0.1, cx + sx * s * 0.18, cy + s * 0.95], fill=k, width=int(s * 0.15))
    nm = ["arm", "shoulder", "back", "ankle", "wrist", "neck", "chest", "leg"][i]
    if nm == "arm": d.line([cx + s * 0.32, cy - s * 0.45, cx + s * 0.44, cy - s * 0.1], fill=red, width=int(s * 0.12))
    elif nm == "shoulder": d.ellipse([cx + s * 0.18, cy - s * 0.62, cx + s * 0.4, cy - s * 0.42], fill=red)
    elif nm == "ankle": d.ellipse([cx + s * 0.1, cy + s * 0.78, cx + s * 0.26, cy + s * 0.92], fill=red)
    elif nm == "wrist": d.ellipse([cx + s * 0.4, cy - s * 0.04, cx + s * 0.54, cy + s * 0.08], fill=red)
    elif nm == "leg": d.line([cx + s * 0.15, cy + s * 0.15, cx + s * 0.17, cy + s * 0.7], fill=red, width=int(s * 0.15))
    else: d.rounded_rectangle(parts[nm], radius=s * 0.04, fill=red)


def tattoo():
    o = os.path.join(OUT, "tattoo"); L = os.path.join(o, "logo.png")
    tattoo_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 2000, 150, TT_BLACK, TT_RED, L, "BLACK ANCHOR TATTOO", TT_CREAM, "CUSTOM WORK  •  WALK-INS WELCOME  •  PIERCING", TT_CREAM)
    g_cards(os.path.join(o, "body_words.png"), "WHERE DO YOU WANT IT?", ["arm", "shoulder", "back", "ankle", "wrist", "neck", "chest", "leg"], 4,
            TT_CREAM, TT_BLACK, TT_CREAM, TT_BLACK, draw=tt_body)
    g_menu(os.path.join(o, "aftercare.png"), "AFTERCARE", [("Keep it clean.", ""), ("Don't scratch it.", ""), ("Use the cream twice a day.", ""),
           ("No swimming for a week.", ""), ("Stay out of the sun.", "")], TT_CREAM, TT_RED, TT_BLACK, TT_RED)
    g_menu(os.path.join(o, "prices.png"), "PRICES", [("Small (5 cm)", "$60"), ("Medium (10 cm)", "$150"), ("Large, per hour", "$120"),
           ("Piercing", "$40"), ("Cover-up", "Ask us")], TT_BLACK, TT_RED, TT_CREAM, TT_RED, "\"Does it hurt?\"  \"A little.\"")
    g_notice(os.path.join(o, "notice_18.png"), "18+ ONLY", "ID required. No exceptions.", TT_CREAM, TT_RED, TT_RED, TT_BLACK)
    g_notice(os.path.join(o, "notice_drunk.png"), "NO DRUNK CUSTOMERS", "Come back tomorrow.", TT_CREAM, TT_BLACK, TT_BLACK, TT_RED)
    g_notice(os.path.join(o, "notice_staff.png"), "STAFF ONLY", "", TT_CREAM, TT_BLACK, TT_BLACK, TT_BLACK)
    counter_panel(os.path.join(o, "counter_front.png"), TT_BLACK, TT_RED, L)
    g_window(os.path.join(o, "window.png"), L, "WALK-INS WELCOME", "TATTOO  •  PIERCING  •  18+", TT_CREAM, TT_CREAM, TT_BLACK)


def pub_logo(size=1024, path=None):
    """a gold crown over a gold anchor on green"""
    im, d = canvas(size, size)
    W = size * SS
    d.ellipse([0, 0, W - 1, W - 1], fill=CA_GREEN)
    d.ellipse([W * 0.04, W * 0.04, W * 0.96, W * 0.96], outline=CA_GOLD, width=int(W * 0.02))
    cx = W / 2; g = CA_GOLD; w = int(W * 0.05)
    d.polygon([(cx - W * 0.2, W * 0.36), (cx - W * 0.2, W * 0.16), (cx - W * 0.1, W * 0.26), (cx, W * 0.12), (cx + W * 0.1, W * 0.26), (cx + W * 0.2, W * 0.16), (cx + W * 0.2, W * 0.36)], fill=g)
    d.line([cx, W * 0.42, cx, W * 0.82], fill=g, width=w)
    d.line([cx - W * 0.14, W * 0.5, cx + W * 0.14, W * 0.5], fill=g, width=int(W * 0.04))
    d.arc([cx - W * 0.26, W * 0.5, cx + W * 0.26, W * 0.86], 20, 160, fill=g, width=w)
    done(im, path or os.path.join(OUT, "pub/logo.png"), size, size)


def pub():
    o = os.path.join(OUT, "pub"); L = os.path.join(o, "logo.png")
    pub_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 2000, 142, CA_GREEN, CA_GOLD, L, "THE CROWN & ANCHOR", CA_GOLD, "FREE HOUSE  •  REAL ALE  •  POOL  •  QUIZ TUESDAY  •  KARAOKE FRIDAY", CA_CREAM)
    g_band(os.path.join(o, "board_side.png"), 1600, 380, CA_GREEN, CA_GOLD, L, "THE CROWN & ANCHOR", CA_GOLD, "PUB  \u2022  POOL  \u2022  QUIZ", CA_CREAM)
    g_menu(os.path.join(o, "on_tap.png"), "ON TAP", [("Crown Lager", "$6"), ("Anchor Ale", "$7"), ("Black Stout", "$7"), ("Cider", "$6"),
           ("Wine, a glass", "$8"), ("Soft drinks", "$3")], CA_SLATE, CA_GREEN, CA_CREAM, CA_GOLD, "Fish & chips $14  •  Pie of the day $12")
    g_menu(os.path.join(o, "phrases.png"), "AT THE BAR", [("\"What can I get you?\"", ""), ("\"A pint of lager, please.\"", ""), ("\"Same again!\"", ""),
           ("\"It's my round.\"", ""), ("\"Cheers!\"", "")], CA_CREAM, CA_GOLD, CA_SLATE, CA_RED)
    g_notice(os.path.join(o, "notice_quiz.png"), "QUIZ NIGHT", "Tuesday 8 PM. Teams of four. Prize: a round!", CA_CREAM, CA_GREEN, CA_GREEN, CA_RED)
    g_notice(os.path.join(o, "notice_karaoke.png"), "KARAOKE FRIDAY", "Sing badly. Everybody does.", CA_CREAM, CA_RED, CA_RED, CA_SLATE)
    g_notice(os.path.join(o, "notice_pool.png"), "POOL $1 A GAME", "Winner stays on. Put your coin on the table.", CA_CREAM, CA_GREEN, CA_GREEN, CA_SLATE)
    g_notice(os.path.join(o, "notice_staff.png"), "STAFF ONLY", "", CA_CREAM, CA_SLATE, CA_SLATE, CA_SLATE)
    counter_panel(os.path.join(o, "counter_front.png"), CA_GREEN, CA_GOLD, L)
    g_window(os.path.join(o, "window.png"), L, "REAL ALE  •  POOL", "QUIZ TUESDAY  •  KARAOKE FRIDAY", CA_GOLD, CA_CREAM, CA_GREEN)


def divebar_logo(size=1024, path=None):
    """a pink neon cat's head with a cocked ear"""
    im, d = canvas(size, size)
    W = size * SS
    d.rounded_rectangle([0, 0, W - 1, W - 1], radius=W * 0.12, fill=AC_BLACK)
    cx, cy = W / 2, W * 0.5
    for g, a in ((int(W * 0.05), 70), (int(W * 0.025), 150), (int(W * 0.012), 255)):
        col = AC_PINK[:3] + (a,)
        d.ellipse([cx - W * 0.28, cy - W * 0.24, cx + W * 0.28, cy + W * 0.28], outline=col, width=g)
        d.line([cx - W * 0.24, cy - W * 0.14, cx - W * 0.28, cy - W * 0.42, cx - W * 0.08, cy - W * 0.24], fill=col, width=g)
        d.line([cx + W * 0.08, cy - W * 0.24, cx + W * 0.36, cy - W * 0.36, cx + W * 0.24, cy - W * 0.14], fill=col, width=g)
    for sx in (-1, 1): d.ellipse([cx + sx * W * 0.11 - W * 0.04, cy - W * 0.04, cx + sx * W * 0.11 + W * 0.04, cy + W * 0.04], fill=AC_CYAN)
    text_c(d, (cx, W * 0.9), "THE ALLEY CAT", text_fit(d, "THE ALLEY CAT", "Black", W * 0.8, int(W * 0.09)), AC_CYAN)
    done(im, path or os.path.join(OUT, "divebar/logo.png"), size, size)


def divebar():
    o = os.path.join(OUT, "divebar"); L = os.path.join(o, "logo.png")
    divebar_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 2000, 208, AC_BLACK, AC_PINK, L, "THE ALLEY CAT", AC_PINK, "BEER  •  POOL  •  LIVE MUSIC  •  OPEN TILL 2", AC_CYAN)
    g_menu(os.path.join(o, "drinks.png"), "CHEAP", [("Beer, a can", "$3"), ("Beer, a pitcher", "$10"), ("Shots", "$4"), ("Whiskey", "$5"),
           ("Happy hour 5-7", "2 for 1")], AC_BLACK, AC_PINK, AC_WHITE, AC_YEL, "CASH ONLY")
    g_menu(os.path.join(o, "slang.png"), "BAR TALK", [("\"What's up?\"  -  \"Not much.\"", ""), ("\"I'm broke.\"  (no money)", ""), ("\"It's on me.\"  (I'll pay)", ""),
           ("\"Last call!\"  (the last drinks)", ""), ("\"Let's call it a night.\"  (go home)", "")], AC_BLACK, AC_CYAN, AC_WHITE, AC_PINK)
    g_notice(os.path.join(o, "notice_rules.png"), "NO FIGHTING", "Cash only  •  No tabs  •  No dancing on the pool table", AC_YEL, AC_BLACK, AC_BLACK, AC_BLACK)
    g_notice(os.path.join(o, "notice_staff.png"), "STAFF ONLY", "", AC_BLACK, AC_PINK, AC_PINK, AC_WHITE)
    for nm, a, b, bg in (("poster_band", "LIVE TONIGHT", "THE SCRATCHES  •  10 PM  •  $5", hexc("#2B1B3D")), ("poster_pool", "POOL TOURNAMENT", "SUNDAY 4 PM  •  WINNER TAKES ALL", hexc("#173A2B"))):
        im, d = canvas(600, 840, bg)
        W, H = 600 * SS, 840 * SS
        text_c(d, (W / 2, H * 0.3), a, text_fit(d, a, "Black", W * 0.88, int(H * 0.1)), AC_YEL)
        text_c(d, (W / 2, H * 0.5), b, text_fit(d, b, "Bold", W * 0.88, int(H * 0.05)), AC_WHITE)
        lg = Image.open(L).resize((int(W * 0.34), int(W * 0.34)), Image.LANCZOS); im.alpha_composite(lg, (int(W * 0.33), int(H * 0.64)))
        done(im, os.path.join(o, nm + ".png"), 600, 840, rgb=True)
    counter_panel(os.path.join(o, "counter_front.png"), AC_BLACK, AC_PINK, L)
    g_window(os.path.join(o, "window.png"), L, "OPEN", "BEER  •  POOL  •  LIVE MUSIC", AC_PINK, AC_CYAN, AC_BLACK)


def hotel_logo(size=1024, path=None):
    """a sun setting over waves, the inn's name round it"""
    im, d = canvas(size, size)
    W = size * SS
    d.ellipse([0, 0, W - 1, W - 1], fill=HI_CREAM)
    d.ellipse([W * 0.04, W * 0.04, W * 0.96, W * 0.96], outline=HI_TERRA, width=int(W * 0.03))
    d.pieslice([W * 0.25, W * 0.25, W * 0.75, W * 0.75], 180, 360, fill=HI_SAND)
    for k, y in enumerate((0.52, 0.6, 0.68)):
        d.arc([W * 0.18, W * (y - 0.04), W * 0.5, W * (y + 0.04)], 0, 180, fill=HI_SEA, width=int(W * 0.03))
        d.arc([W * 0.5, W * (y - 0.04), W * 0.82, W * (y + 0.04)], 0, 180, fill=HI_SEA, width=int(W * 0.03))
    text_c(d, (W / 2, W * 0.2), "CASA DEL MAR", text_fit(d, "CASA DEL MAR", "Black", W * 0.62, int(W * 0.09)), HI_NAVY)
    text_c(d, (W / 2, W * 0.84), "INN", font(int(W * 0.1), "Black"), HI_TERRA)
    done(im, path or os.path.join(OUT, "hotel/logo.png"), size, size)


def hi_things(d, cx, cy, s, i):
    """key card, lift, stairs, towel, pillow, breakfast, luggage, receipt"""
    k = HI_NAVY; w = int(s * 0.07)
    if i == 0:
        d.rounded_rectangle([cx - s * 0.8, cy - s * 0.5, cx + s * 0.8, cy + s * 0.5], radius=s * 0.1, fill=HI_TERRA); d.rectangle([cx - s * 0.6, cy - s * 0.1, cx + s * 0.6, cy + s * 0.05], fill=k)
    elif i == 1:
        d.rectangle([cx - s * 0.6, cy - s, cx + s * 0.6, cy + s], outline=k, width=w); d.line([cx, cy - s, cx, cy + s], fill=k, width=w)
        d.polygon([(cx - s * 0.3, cy - s * 0.2), (cx - s * 0.15, cy - s * 0.5), (cx, cy - s * 0.2)], fill=HI_TERRA); d.polygon([(cx, cy + s * 0.2), (cx + s * 0.15, cy + s * 0.5), (cx + s * 0.3, cy + s * 0.2)], fill=HI_TERRA)
    elif i == 2:
        pts = [(cx - s, cy + s)]
        for j in range(4): pts += [(cx - s + j * s * 0.5, cy + s - (j + 1) * s * 0.5), (cx - s + (j + 1) * s * 0.5, cy + s - (j + 1) * s * 0.5)]
        d.line(pts, fill=k, width=w)
    elif i == 3:
        d.rounded_rectangle([cx - s * 0.7, cy - s * 0.6, cx + s * 0.7, cy + s * 0.6], radius=s * 0.1, fill=HI_SEA)
        for y in (-0.3, 0.3): d.line([cx - s * 0.7, cy + y * s, cx + s * 0.7, cy + y * s], fill=HI_CREAM, width=w)
    elif i == 4:
        d.rounded_rectangle([cx - s * 0.9, cy - s * 0.45, cx + s * 0.9, cy + s * 0.45], radius=s * 0.35, fill=hexc("#FFFFFF"), outline=k, width=w)
    elif i == 5:
        d.ellipse([cx - s * 0.8, cy - s * 0.5, cx + s * 0.8, cy + s * 0.7], fill=hexc("#FFFFFF"), outline=k, width=w)
        d.ellipse([cx - s * 0.3, cy - s * 0.1, cx + s * 0.3, cy + s * 0.4], fill=HI_SAND); d.ellipse([cx - s * 0.12, cy + s * 0.05, cx + s * 0.12, cy + s * 0.25], fill=hexc("#F2B33D"))
    elif i == 6:
        d.rounded_rectangle([cx - s * 0.7, cy - s * 0.5, cx + s * 0.7, cy + s * 0.8], radius=s * 0.1, fill=HI_TERRA)
        d.rectangle([cx - s * 0.25, cy - s * 0.9, cx + s * 0.25, cy - s * 0.5], outline=k, width=w)
    else:
        d.rectangle([cx - s * 0.5, cy - s, cx + s * 0.5, cy + s], fill=hexc("#FFFFFF"), outline=k, width=w // 2)
        for y in (-0.6, -0.3, 0.0, 0.3): d.line([cx - s * 0.35, cy + y * s, cx + s * 0.35, cy + y * s], fill=k, width=w // 2)
        d.line([cx + s * 0.05, cy + s * 0.65, cx + s * 0.35, cy + s * 0.65], fill=HI_TERRA, width=w)


def hotel():
    o = os.path.join(OUT, "hotel"); L = os.path.join(o, "logo.png")
    hotel_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 1800, 380, HI_NAVY, HI_TERRA, L, "CASA DEL MAR INN", HI_CREAM, "HOTEL  •  RECEPTION OPEN 24 HOURS", HI_SAND)
    g_hanging(os.path.join(o, "reception.png"), "RECEPTION", HI_TERRA, HI_NAVY, HI_CREAM)
    g_hanging(os.path.join(o, "lounge.png"), "LOUNGE", HI_NAVY, HI_TERRA, HI_CREAM)
    g_cards(os.path.join(o, "words.png"), "HOTEL WORDS", ["key card", "lift", "stairs", "towel", "pillow", "breakfast", "luggage", "receipt"], 4,
            HI_CREAM, HI_NAVY, HI_CREAM, HI_NAVY, draw=hi_things)
    g_menu(os.path.join(o, "phrases.png"), "AT THE HOTEL", [("\"I have a reservation.\"", ""), ("\"Could I have a room with a view?\"", ""),
           ("\"What's the Wi-Fi password?\"", ""), ("\"Can I leave my bags here?\"", ""), ("\"Could you call me a taxi?\"", "")], HI_CREAM, HI_TERRA, HI_NAVY, HI_SEA)
    g_menu(os.path.join(o, "things_to_do.png"), "CROWNADO: THINGS TO DO", [("The beach", "5 min walk"), ("Harbour tours", "from $20"), ("The pier", "10 min walk"),
           ("Old Town", "by bus"), ("Bike hire", "ask here")], HI_NAVY, HI_SEA, HI_CREAM, HI_SAND)
    g_notice(os.path.join(o, "notice_breakfast.png"), "BREAKFAST 7 - 10 AM", "on the patio, weather permitting", HI_CREAM, HI_TERRA, HI_TERRA, HI_NAVY)
    g_notice(os.path.join(o, "notice_checkout.png"), "CHECK-OUT 12 NOON", "Late check-out? Ask at reception.", HI_CREAM, HI_NAVY, HI_NAVY, HI_TERRA)
    g_notice(os.path.join(o, "notice_staff.png"), "STAFF ONLY", "", HI_CREAM, HI_NAVY, HI_NAVY, HI_NAVY)
    counter_panel(os.path.join(o, "counter_front.png"), HI_NAVY, HI_TERRA, L)


# ================================================================================================ SHOAL (gas), DRUNKIN' DONUTS, TACO HELL
SH_YEL = hexc("#FFD200"); SH_RED = hexc("#DD1D21"); SH_WHITE = hexc("#FFFFFF"); SH_DARK = hexc("#2B2B2B")
DD_PINK = hexc("#E0157F"); DD_ORANGE = hexc("#FF671F"); DD_CREAM = hexc("#FFF4E8"); DD_BROWN = hexc("#5A3A22")
TH_PURPLE = hexc("#6A1B9A"); TH_PINK = hexc("#E91E63"); TH_YEL = hexc("#FFC400"); TH_DARK = hexc("#1E1230"); TH_CREAM = hexc("#FFF6E5")


def shoal_logo(size=1024, path=None):
    """a yellow scallop shell edged in red, waves under it (the parody: a shoal, not a shell)"""
    im, d = canvas(size, size)
    W = size * SS
    cx, cy = W / 2, W * 0.58
    d.pieslice([cx - W * 0.46, cy - W * 0.46, cx + W * 0.46, cy + W * 0.46], 180, 360, fill=SH_RED)
    d.pieslice([cx - W * 0.41, cy - W * 0.41, cx + W * 0.41, cy + W * 0.41], 180, 360, fill=SH_YEL)
    for k in range(7):
        a = math.radians(195 + k * 25)
        d.line([cx, cy, cx + W * 0.4 * math.cos(a), cy + W * 0.4 * math.sin(a)], fill=SH_RED, width=int(W * 0.022))
    d.polygon([(cx - W * 0.12, cy), (cx + W * 0.12, cy), (cx + W * 0.07, cy + W * 0.16), (cx - W * 0.07, cy + W * 0.16)], fill=SH_RED)
    for y in (0.83, 0.92):
        for x0 in (0.14, 0.38, 0.62):
            d.arc([W * x0, W * (y - 0.04), W * (x0 + 0.24), W * (y + 0.04)], 180, 360, fill=hexc("#2F8FC6"), width=int(W * 0.025))
    done(im, path or os.path.join(OUT, "shoal/logo.png"), size, size)


def shoal():
    o = os.path.join(OUT, "shoal"); L = os.path.join(o, "logo.png")
    shoal_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 2000, 126, SH_YEL, SH_RED, L, "SHOAL", SH_RED, "FUEL  •  SNACKS  •  COFFEE  •  OPEN 24 HOURS", SH_DARK)
    g_band(os.path.join(o, "canopy.png"), 1200, 220, SH_YEL, SH_RED, L, "SHOAL", SH_RED, "FUEL  •  FOOD", SH_DARK)
    im, d = canvas(840, 390, SH_YEL)      # the pump's own board: the shell and the name
    W, H = 840 * SS, 390 * SS
    d.rectangle([0, H * 0.86, W, H], fill=SH_RED)
    lg = Image.open(L).resize((int(H * 0.74), int(H * 0.74)), Image.LANCZOS); im.alpha_composite(lg, (int(W * 0.04), int(H * 0.06)))
    text_c(d, (W * 0.68, H * 0.38), "SHOAL", text_fit(d, "SHOAL", "Black", W * 0.5, int(H * 0.36)), SH_RED)
    text_c(d, (W * 0.68, H * 0.7), "PAY INSIDE", text_fit(d, "PAY INSIDE", "Bold", W * 0.5, int(H * 0.13)), SH_DARK)
    done(im, os.path.join(o, "pump.png"), 840, 390, rgb=True)
    g_menu(os.path.join(o, "prices.png"), "SHOAL", [("Unleaded", "4.59"), ("Premium", "4.99"), ("Diesel", "4.89")], SH_DARK, SH_RED, SH_WHITE, SH_YEL, w=760, h=360)
    g_menu(os.path.join(o, "phrases.png"), "AT THE GAS STATION", [("\"Fill it up, please.\"", ""), ("\"Pump number three.\"", ""), ("\"Can I pay inside?\"", ""),
           ("\"Where's the air for the tyres?\"", ""), ("\"A coffee and a donut, please.\"", "")], SH_WHITE, SH_RED, SH_DARK, SH_RED)
    g_hanging(os.path.join(o, "pay_here.png"), "PAY HERE FOR PUMPS", SH_RED, SH_YEL, SH_WHITE, w=1080, h=180)
    for nm, t, c in (("aisle_snacks", "SNACKS", SH_RED), ("aisle_drinks", "COLD DRINKS", hexc("#2F8FC6")), ("aisle_car", "CAR CARE", SH_DARK)):
        g_hanging(os.path.join(o, nm + ".png"), t, c, SH_YEL, SH_WHITE)
    g_notice(os.path.join(o, "notice_prepay.png"), "PRE-PAY AFTER 10 PM", "Pay first, then pump.", SH_WHITE, SH_RED, SH_RED, SH_DARK)
    g_notice(os.path.join(o, "notice_ice.png"), "ICE", "$3 a bag", SH_WHITE, hexc("#2F8FC6"), hexc("#2F8FC6"), SH_DARK)
    counter_panel(os.path.join(o, "counter_front.png"), SH_RED, SH_YEL, L)
    g_window(os.path.join(o, "window.png"), L, "COFFEE $1  •  HOT DOGS", "OPEN 24 HOURS  •  ATM INSIDE", SH_YEL, SH_WHITE, SH_RED)


def dd_logo(size=1024, path=None):
    """DD in fat pink and orange letters, a coffee cup tipping out of the second D (the parody: drunk-in)"""
    im, d = canvas(size, size)
    W = size * SS
    d.rounded_rectangle([0, 0, W - 1, W - 1], radius=W * 0.18, fill=DD_CREAM)
    f = font(int(W * 0.5), "Black")
    d.text((W * 0.3, W * 0.48), "D", font=f, fill=DD_PINK, anchor="mm")
    d.text((W * 0.66, W * 0.48), "D", font=f, fill=DD_ORANGE, anchor="mm")
    d.polygon([(W * 0.62, W * 0.82), (W * 0.86, W * 0.74), (W * 0.9, W * 0.86), (W * 0.68, W * 0.94)], fill=DD_BROWN)
    text_c(d, (W * 0.5, W * 0.9), "DRUNKIN'", text_fit(d, "DRUNKIN'", "Black", W * 0.5, int(W * 0.08)), DD_PINK)
    done(im, path or os.path.join(OUT, "drunkin/logo.png"), size, size)


def drunkin():
    o = os.path.join(OUT, "drunkin"); L = os.path.join(o, "logo.png")
    dd_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 2000, 224, DD_PINK, DD_ORANGE, L, "DRUNKIN' DONUTS", DD_CREAM, "CROWNADO RUNS ON DRUNKIN'", DD_CREAM)
    g_menu(os.path.join(o, "menu_donuts.png"), "DONUTS", [("Glazed", "$1.29"), ("Chocolate", "$1.49"), ("Boston cream", "$1.69"), ("Jelly", "$1.49"),
           ("Half a dozen", "$6.99"), ("A dozen", "$11.99")], DD_CREAM, DD_PINK, DD_BROWN, DD_ORANGE)
    g_menu(os.path.join(o, "menu_coffee.png"), "COFFEE", [("Small", "$1.99"), ("Medium", "$2.49"), ("Large", "$2.99"), ("Iced coffee", "$2.99"),
           ("Hot chocolate", "$2.49")], DD_CREAM, DD_ORANGE, DD_BROWN, DD_PINK)
    g_menu(os.path.join(o, "counting.png"), "COUNTING DONUTS", [("a couple", "2"), ("a few", "3"), ("half a dozen", "6"), ("a dozen", "12"), ("a baker's dozen", "13")],
           DD_BROWN, DD_PINK, DD_CREAM, DD_ORANGE)
    g_menu(os.path.join(o, "phrases.png"), "ORDERING", [("\"Can I get a medium iced coffee?\"", ""), ("\"For here or to go?\"", ""), ("\"To go, please.\"", ""),
           ("\"With milk, no sugar.\"", ""), ("\"Half a dozen glazed, please.\"", "")], DD_CREAM, DD_ORANGE, DD_BROWN, DD_PINK)
    g_hanging(os.path.join(o, "order_here.png"), "ORDER HERE", DD_PINK, DD_ORANGE, DD_CREAM)
    g_notice(os.path.join(o, "notice_fresh.png"), "FRESH EVERY MORNING", "Made here from 4 AM", DD_CREAM, DD_PINK, DD_PINK, DD_BROWN)
    counter_panel(os.path.join(o, "counter_front.png"), DD_PINK, DD_ORANGE, L)
    g_window(os.path.join(o, "window.png"), L, "COFFEE + DONUT $2.99", "OPEN 5 AM  •  DRIVE-WALK-THRU", DD_PINK, DD_ORANGE, DD_CREAM)


def th_logo(size=1024, path=None):
    """a purple bell with little horns and a flame on top (the parody: hell, not bell)"""
    im, d = canvas(size, size)
    W = size * SS
    d.rounded_rectangle([0, 0, W - 1, W - 1], radius=W * 0.14, fill=TH_PURPLE)
    cx = W / 2
    d.polygon([(cx - W * 0.1, W * 0.26), (cx - W * 0.05, W * 0.08), (cx, W * 0.2), (cx + W * 0.06, W * 0.06), (cx + W * 0.1, W * 0.26)], fill=hexc("#FF7A00"))
    d.chord([cx - W * 0.24, W * 0.24, cx + W * 0.24, W * 0.72], 180, 360, fill=TH_PINK)
    d.polygon([(cx - W * 0.24, W * 0.48), (cx + W * 0.24, W * 0.48), (cx + W * 0.32, W * 0.68), (cx - W * 0.32, W * 0.68)], fill=TH_PINK)
    d.ellipse([cx - W * 0.06, W * 0.66, cx + W * 0.06, W * 0.78], fill=TH_PINK)
    for sx in (-1, 1): d.polygon([(cx + sx * W * 0.16, W * 0.3), (cx + sx * W * 0.26, W * 0.14), (cx + sx * W * 0.22, W * 0.34)], fill=TH_YEL)
    text_c(d, (cx, W * 0.88), "TACO HELL", text_fit(d, "TACO HELL", "Black", W * 0.8, int(W * 0.11)), TH_CREAM)
    done(im, path or os.path.join(OUT, "tacohell/logo.png"), size, size)


def tacohell():
    o = os.path.join(OUT, "tacohell"); L = os.path.join(o, "logo.png")
    th_logo(1024)
    g_band(os.path.join(o, "band_front.png"), 2000, 104, TH_PURPLE, TH_PINK, L, "TACO HELL", TH_CREAM, "THINK OUTSIDE THE BUN. IT'S HOT IN HERE.", TH_YEL)
    g_band(os.path.join(o, "board_side.png"), 1000, 220, TH_PURPLE, TH_PINK, L, "TACO HELL", TH_CREAM, "LIVE MAS", TH_YEL)
    g_menu(os.path.join(o, "menu_tacos.png"), "TACOS", [("Crunchy taco", "$1.99"), ("Soft taco", "$1.99"), ("Burrito", "$3.49"), ("Quesadilla", "$4.29"),
           ("Nachos", "$2.99")], TH_DARK, TH_PURPLE, TH_CREAM, TH_YEL)
    g_menu(os.path.join(o, "menu_combos.png"), "COMBOS", [("2 tacos + drink", "$5.99"), ("Burrito box", "$7.49"), ("Party pack (12)", "$19.99"),
           ("Fire sauce", "free")], TH_DARK, TH_PINK, TH_CREAM, TH_YEL)
    g_menu(os.path.join(o, "menu_drinks.png"), "DRINKS", [("Soda", "$1.99"), ("Horchata", "$2.49"), ("Agua fresca", "$2.49"), ("Water", "$1.00")],
           TH_DARK, TH_PURPLE, TH_CREAM, TH_YEL)
    # HOW HOT? a heat scale: mild, medium, hot, fire, HELL
    im, d = canvas(1400, 520, TH_CREAM)
    W, H = 1400 * SS, 520 * SS
    d.rectangle([0, 0, W, H * 0.22], fill=TH_PURPLE)
    text_c(d, (W / 2, H * 0.11), "HOW HOT?", text_fit(d, "HOW HOT?", "Black", W * 0.8, int(H * 0.15)), TH_YEL)
    cols = [hexc("#7CB342"), hexc("#FBC02D"), hexc("#FB8C00"), hexc("#E53935"), hexc("#4A148C")]
    for k, t in enumerate(("mild", "medium", "hot", "fire", "HELL")):
        x0 = W * (0.04 + k * 0.19); d.rounded_rectangle([x0, H * 0.32, x0 + W * 0.17, H * 0.72], radius=H * 0.05, fill=cols[k])
        for j in range(k + 1): d.ellipse([x0 + W * 0.02 + j * W * 0.028, H * 0.38, x0 + W * 0.04 + j * W * 0.028, H * 0.46], fill=TH_CREAM)
        text_c(d, (x0 + W * 0.085, H * 0.6), t, text_fit(d, t, "Black", W * 0.15, int(H * 0.12)), TH_CREAM)
    text_c(d, (W / 2, H * 0.86), "\"Is it spicy?\"  \"Not too spicy, please.\"", text_fit(d, "\"Is it spicy?\"  \"Not too spicy, please.\"", "Bold", W * 0.9, int(H * 0.08)), TH_DARK)
    done(im, os.path.join(o, "how_hot.png"), 1400, 520, rgb=True)
    g_menu(os.path.join(o, "phrases.png"), "YOUR WAY", [("\"No onions, please.\"", ""), ("\"Can I have extra cheese?\"", ""), ("\"Is it spicy?\"", ""),
           ("\"Can I get a bag of fire sauce?\"", ""), ("\"For here, please.\"", "")], TH_CREAM, TH_PURPLE, TH_DARK, TH_PINK)
    g_hanging(os.path.join(o, "order_here.png"), "ORDER HERE", TH_PINK, TH_PURPLE, TH_CREAM)
    g_hanging(os.path.join(o, "pick_up.png"), "PICK UP", TH_PURPLE, TH_PINK, TH_CREAM)
    g_notice(os.path.join(o, "notice_sauce.png"), "FIRE SAUCE", "Take what you need. Then take one more.", TH_CREAM, TH_PINK, TH_PINK, TH_DARK)
    counter_panel(os.path.join(o, "counter_front.png"), TH_PURPLE, TH_PINK, L)
    g_window(os.path.join(o, "window.png"), L, "2 TACOS + DRINK $5.99", "OPEN LATE  •  FIRE SAUCE FREE", TH_YEL, TH_CREAM, TH_PURPLE)


def branches():
    """29 Nov (Yasin: option A, the chains' designs fitted to other buildings): the signs sized to each new building."""
    bk = os.path.join(OUT, "burgerkong"); kf = os.path.join(OUT, "kfp"); ss = os.path.join(OUT, "6seven"); og = os.path.join(OUT, "oldgravy")
    bk_band(os.path.join(bk, "band_wide.png"), 1560, 140)                 # 7.8 x 0.7 m, each side of a flats' door (stucco3)
    bk_band(os.path.join(bk, "band_strip.png"), 1640, 136)                # 8.2 x 0.68 m over a strip mall bay's storefront
    g_band(os.path.join(kf, "band_corner.png"), 2240, 124, KF_RED, KF_WHITE, os.path.join(kf, "logo.png"), "KFP  KENTUCKY FRIED PIGEON", KF_WHITE, "IT'S FINGER-PECKIN' GOOD", KF_CREAM)
    g_band(os.path.join(kf, "board_side.png"), 1280, 280, KF_RED, KF_WHITE, os.path.join(kf, "logo.png"), "KFP", KF_WHITE, "BUCKETS  \u2022  EAT IN  \u2022  TAKE AWAY", KF_CREAM)
    ss_band(os.path.join(ss, "band_wide.png"), 1560, 140)
    g_band(os.path.join(og, "band_wide.png"), 1420, 140, OG_NAVY, OG_YEL, os.path.join(og, "logo.png"), "OLD GRAVY", OG_WHITE, "CLOTHES FOR THE WHOLE FAMILY", OG_WHITE)


def closed():
    """29 Nov (Yasin: the cheap extras for the closed shops): FOR LEASE posters on the glass, CLOSED signs on the door -
    A1 English a learner reads in the street (FOR LEASE, AVAILABLE NOW, SORRY WE'RE CLOSED, OPENING SOON)."""
    o = os.path.join(OUT, "..", "fake_rooms")      # (beside the fake rooms: the game loads them, brands/ is not imported)
    RED = hexc("#C62828"); WHITE = hexc("#FFFFFF"); INK = hexc("#1B1B1B"); KRAFT = hexc("#D9C29A"); NAVY = hexc("#1F3354")
    # a realtor's poster: red band, FOR LEASE, the space, the phone
    im, d = canvas(600, 800, WHITE); W, H = 600 * SS, 800 * SS
    d.rectangle([0, 0, W, H * 0.3], fill=RED)
    text_c(d, (W / 2, H * 0.15), "FOR LEASE", text_fit(d, "FOR LEASE", "Black", W * 0.86, int(H * 0.16)), WHITE)
    for k, (t, wt, sz, col) in enumerate((("RETAIL SPACE", "Black", 0.07, INK), ("AVAILABLE NOW", "Bold", 0.06, RED), ("120 m\u00b2  \u2022  street front", "Bold", 0.045, INK))):
        text_c(d, (W / 2, H * (0.4 + k * 0.1)), t, text_fit(d, t, wt, W * 0.86, int(H * sz)), col)
    d.rectangle([W * 0.06, H * 0.72, W * 0.94, H * 0.9], fill=NAVY)
    text_c(d, (W / 2, H * 0.77), "CALL 555-0147", text_fit(d, "CALL 555-0147", "Black", W * 0.8, int(H * 0.07)), WHITE)
    text_c(d, (W / 2, H * 0.855), "Crownado Commercial Realty", text_fit(d, "Crownado Commercial Realty", "Bold", W * 0.8, int(H * 0.04)), WHITE)
    done(im, os.path.join(o, "sign_for_lease.png"), 600, 800, rgb=True)
    # the owner's own: marker on kraft paper, taped
    im, d = canvas(700, 500, KRAFT); W, H = 700 * SS, 500 * SS
    for tx, ty in ((0.02, 0.02), (0.86, 0.02), (0.02, 0.88), (0.86, 0.88)):
        d.rectangle([W * tx, H * ty, W * (tx + 0.12), H * (ty + 0.1)], fill=(235, 232, 220, 255))
    text_c(d, (W / 2, H * 0.3), "FOR RENT", text_fit(d, "FOR RENT", "Black", W * 0.8, int(H * 0.24)), INK)
    text_c(d, (W / 2, H * 0.58), "Space available. Ask next door.", text_fit(d, "Space available. Ask next door.", "Bold", W * 0.86, int(H * 0.09)), INK)
    text_c(d, (W / 2, H * 0.78), "555-0182", text_fit(d, "555-0182", "Black", W * 0.6, int(H * 0.14)), RED)
    done(im, os.path.join(o, "sign_for_rent.png"), 700, 500, rgb=True)
    # the door sign: SORRY, WE'RE CLOSED with the hours under it
    im, d = canvas(600, 360, (0, 0, 0, 0)); W, H = 600 * SS, 360 * SS
    d.rounded_rectangle([0, H * 0.1, W, H], radius=H * 0.08, fill=RED)
    d.line([(W * 0.3, H * 0.1), (W * 0.5, 0), (W * 0.7, H * 0.1)], fill=INK, width=SS * 4)
    text_c(d, (W / 2, H * 0.33), "SORRY,", text_fit(d, "SORRY,", "Bold", W * 0.6, int(H * 0.16)), WHITE)
    text_c(d, (W / 2, H * 0.55), "WE'RE CLOSED", text_fit(d, "WE'RE CLOSED", "Black", W * 0.9, int(H * 0.22)), WHITE)
    text_c(d, (W / 2, H * 0.82), "Open: Mon - Fri  9 am - 5 pm", text_fit(d, "Open: Mon - Fri  9 am - 5 pm", "Bold", W * 0.86, int(H * 0.09)), WHITE)
    done(im, os.path.join(o, "sign_closed.png"), 600, 360)
    # opening soon, behind papered glass
    im, d = canvas(600, 800, WHITE); W, H = 600 * SS, 800 * SS
    d.rectangle([0, 0, W, H], outline=NAVY, width=SS * 14)
    text_c(d, (W / 2, H * 0.22), "OPENING", text_fit(d, "OPENING", "Black", W * 0.84, int(H * 0.14)), NAVY)
    text_c(d, (W / 2, H * 0.37), "SOON!", text_fit(d, "SOON!", "Black", W * 0.7, int(H * 0.16)), RED)
    text_c(d, (W / 2, H * 0.58), "Something new is coming.", text_fit(d, "Something new is coming.", "Bold", W * 0.84, int(H * 0.05)), INK)
    text_c(d, (W / 2, H * 0.68), "See you next month!", text_fit(d, "See you next month!", "Bold", W * 0.84, int(H * 0.05)), INK)
    text_c(d, (W / 2, H * 0.85), "CLOSED FOR RENOVATION", text_fit(d, "CLOSED FOR RENOVATION", "Black", W * 0.86, int(H * 0.05)), RED)
    done(im, os.path.join(o, "sign_opening_soon.png"), 600, 800, rgb=True)


def heroes():
    """29 Nov (Yasin: "build the hotel rooms, hospital ward and main lobby, indoors of hero locations too"): the boards of
    the new places - hanging signs, door plates, notices, and one A1 English board each (the words of the place)."""
    def P(*a): return os.path.join(OUT, "heroes", *a)
    C = hexc
    places = {
        # name: (bg, line/head, text, accent)
        "hb": (C("#14284B"), C("#C9A24A"), C("#FBF5E6"), C("#C9A24A")),
        "hm": (C("#0E6E5C"), C("#FFFFFF"), C("#FFFFFF"), C("#0E6E5C")),
        "vt": (C("#7A0E16"), C("#E8B83A"), C("#FFF3D6"), C("#E8B83A")),
        "rc": (C("#1F3A5F"), C("#E9DFC7"), C("#FBF6EA"), C("#8A2B22")),
        "fl": (C("#0D5C8C"), C("#FFFFFF"), C("#FFFFFF"), C("#F2B705")),
        "mm": (C("#1B2A3A"), C("#B8893B"), C("#F4EBD8"), C("#B8893B")),
        "ch": (C("#23523A"), C("#D9C38A"), C("#FFFFFF"), C("#D9C38A")),
        "ct": (C("#3B2416"), C("#C9A24A"), C("#F7EEDC"), C("#C9A24A")),
        "fh": (C("#1C2D5A"), C("#E0B13B"), C("#FFFFFF"), C("#E0B13B")),
        "am": (C("#111111"), C("#FFFFFF"), C("#FFFFFF"), C("#D2302C")),
    }
    def hang(pl, name, text):
        bg, ln, tx, ac = places[pl]; g_hanging(P(pl + "_" + name + ".png"), text, bg, ln, tx)
    def note(pl, name, top, bottom):
        bg, ln, tx, ac = places[pl]; g_notice(P(pl + "_" + name + ".png"), top, bottom, tx, bg, bg, ac if pl not in ("hm", "fl") else bg)
    def board(pl, name, title, items, note_=None):
        bg, ln, tx, ac = places[pl]; g_menu(P(pl + "_" + name + ".png"), title, items, tx, bg, bg, ac if pl not in ("hm", "fl", "am") else C("#D2302C"), note_, title_col=tx if pl != "am" else C("#FFFFFF"))
    # ---- Hotel Bel
    hang("hb", "reception", "RECEPTION"); hang("hb", "crown_room", "THE CROWN ROOM"); hang("hb", "rooms", "ROOMS 101 - 110  →")
    note("hb", "door101", "101", "HOTEL BEL"); note("hb", "checkin", "CHECK-IN 3 PM", "Check-out 11 am")
    note("hb", "dnd", "PLEASE DO NOT DISTURB", "Room service: dial 0")
    board("hb", "menu", "THE CROWN ROOM", [("Coffee", "$3"), ("Tea", "$3"), ("Lemonade", "$4"), ("Wine (glass)", "$9"), ("Club sandwich", "$14")])
    board("hb", "words", "IN YOUR ROOM", [("the bed", "the pillow"), ("the towel", "the shower"), ("the key card", "the TV"), ("\"Can I have more towels?\"", ""), ("\"The air conditioning is broken.\"", "")])
    # ---- the motel room, the inn's room
    board("hb", "motel_rules", "ROOM RULES", [("No smoking", ""), ("Check-out", "11 am"), ("Ice machine", "outside"), ("Pool", "8 am - 8 pm"), ("Front desk", "dial 9")], "Motel 5½: we'll leave the light on. Mostly.")
    note("hb", "door6", "6", "MOTEL 5½"); note("hb", "door1", "ROOM 1", "CASA DEL MAR INN")
    # ---- Island Hospital
    hang("hm", "information", "INFORMATION"); hang("hm", "ward3", "WARD 3"); hang("hm", "cafe", "ATRIUM CAFE")
    note("hm", "visiting", "VISITING HOURS", "2 pm - 8 pm every day"); note("hm", "quiet", "QUIET PLEASE", "Patients are resting")
    board("hm", "guide", "FLOOR GUIDE", [("Emergency", "→"), ("Ward 3", "→"), ("X-ray", "←"), ("Atrium Cafe", "←"), ("Toilets", "↑")])
    board("hm", "words", "IN THE WARD", [("the nurse", "the doctor"), ("the bed", "the medicine"), ("\"How are you feeling?\"", ""), ("\"I feel better, thank you.\"", ""), ("\"Can I go home today?\"", "")])
    board("hm", "cafe_menu", "ATRIUM CAFE", [("Coffee", "$2.50"), ("Tea", "$2"), ("Soup of the day", "$5"), ("Sandwich", "$6"), ("Fruit cup", "$3")])
    # ---- Village Theatre
    hang("vt", "box_office", "BOX OFFICE"); hang("vt", "snacks", "SNACKS"); hang("vt", "screen1", "SCREEN 1  →")
    board("vt", "snacks_menu", "SNACKS", [("Popcorn (small)", "$5"), ("Popcorn (large)", "$8"), ("Soda", "$4"), ("Candy", "$3"), ("Nachos", "$6")])
    board("vt", "prices", "TICKETS", [("Adult", "$12"), ("Child", "$7"), ("Senior", "$8"), ("Tuesday: all seats", "$6")])
    board("vt", "words", "AT THE CINEMA", [("the ticket", "the seat"), ("the row", "the screen"), ("\"Two tickets, please.\"", ""), ("\"What time does it start?\"", ""), ("\"Where is screen 1?\"", "")])
    for k, (t, b) in enumerate((("THE BIG WAVE", "Now showing"), ("CROWN OF THE BAY", "Now showing"), ("NIGHT FERRY", "Coming soon"))):
        note("vt", "poster%d" % k, t, b)
    # ---- Red Spire Church
    note("rc", "welcome", "WELCOME", "All are welcome here"); board("rc", "hymns", "HYMNS", [("Opening", "112"), ("", "245"), ("", "378"), ("Closing", "401")])
    board("rc", "notices", "THIS WEEK", [("Sunday service", "10 am"), ("Choir practice", "Thu 7 pm"), ("Food bank", "Sat 9 am"), ("Coffee morning", "Wed 10 am")])
    # ---- Ferry Landing
    hang("fl", "tickets", "TICKETS"); hang("fl", "to_ferry", "TO THE FERRY  →")
    board("fl", "timetable", "FERRY TO SAN DIEGO", [("Every day", "every 30 min"), ("First ferry", "6:30 am"), ("Last ferry", "11:00 pm"), ("Trip time", "15 min")])
    board("fl", "fares", "FARES", [("Adult", "$8"), ("Child", "$4"), ("Senior", "$5"), ("Bike", "$1")])
    board("fl", "words", "AT THE FERRY", [("the ticket", "the pier"), ("one way", "return"), ("\"One ticket to San Diego, please.\"", ""), ("\"When is the next ferry?\"", ""), ("\"Which pier is it?\"", "")])
    # ---- Maritime Museum
    hang("mm", "admission", "ADMISSION"); hang("mm", "gallery_bay", "THE BAY"); hang("mm", "gallery_air", "NAVAL AIR"); hang("mm", "shop", "MUSEUM SHOP")
    board("mm", "prices", "ADMISSION", [("Adults", "$12"), ("Students", "$6"), ("Children", "free"), ("Open", "10 am - 5 pm")])
    board("mm", "panel_boat", "THE CROWN LAUNCH", [("Built", "1912"), ("Length", "9 metres"), ("Used for", "ferry and fishing"), ("Engine", "steam, then diesel")])
    board("mm", "panel_air", "NAVAL AIR", [("First flight here", "1911"), ("North Island", "the air station"), ("Planes", "seaplanes, jets"), ("Today", "helicopters")])
    board("mm", "words", "AT THE MUSEUM", [("the ship", "the sail"), ("the map", "the anchor"), ("\"How old is it?\"", ""), ("\"Can I take a photo?\"", ""), ("\"Where is the gift shop?\"", "")])
    # ---- City Hall
    hang("ch", "information", "INFORMATION"); hang("ch", "permits", "PERMITS"); hang("ch", "bills", "PAY BILLS"); hang("ch", "council", "COUNCIL CHAMBER")
    note("ch", "number", "TAKE A NUMBER", "Please wait to be called")
    board("ch", "words", "AT CITY HALL", [("the form", "the permit"), ("sign here", "the bill"), ("\"I need a parking permit.\"", ""), ("\"Where do I pay this bill?\"", ""), ("\"Can you help me fill this in?\"", "")])
    # ---- Courthouse
    hang("ct", "courtroom1", "COURTROOM 1"); note("ct", "all_rise", "ALL RISE", "when the judge comes in"); note("ct", "silence", "SILENCE", "No phones in court")
    board("ct", "words", "IN COURT", [("the judge", "the jury"), ("the witness", "the lawyer"), ("guilty", "not guilty"), ("\"I swear to tell the truth.\"", ""), ("\"Objection!\"", "")])
    board("ct", "list", "TODAY IN COURTROOM 1", [("9:30", "Parking appeal"), ("11:00", "Small claims"), ("2:00", "Traffic court"), ("3:30", "Hearing")])
    # ---- Founders Hall
    hang("fh", "welcome", "FOUNDERS HALL"); hang("fh", "lecture", "LECTURE HALL A")
    board("fh", "timetable", "TODAY IN HALL A", [("9:00", "English 101"), ("11:00", "History of the Bay"), ("2:00", "Biology"), ("4:00", "Film club")])
    board("fh", "words", "AT UNIVERSITY", [("the lecture", "the professor"), ("the student", "the exam"), ("homework", "the library"), ("\"Is this seat free?\"", ""), ("\"Can you say that again, please?\"", "")])
    # ---- Art Museum
    hang("am", "admission", "ADMISSION - FREE"); hang("am", "gallery1", "GALLERY 1: THE SEA"); hang("am", "gallery2", "GALLERY 2: PEOPLE")
    note("am", "touch", "PLEASE DO NOT TOUCH", "Photos OK - no flash")
    board("am", "words", "AT THE MUSEUM", [("the painting", "the artist"), ("the sculpture", "the frame"), ("\"Who painted this?\"", ""), ("\"I like the colours.\"", ""), ("\"Where is gallery 2?\"", "")])

    # ---- paintings for the museums' walls (flat pictures in their frames: a gallery is all walls)
    import random
    def painting(path, kind, seed, w=600, h=450):
        rnd = random.Random(seed)
        im, d = canvas(w, h, C("#2B2B2B")); W, H = w * SS, h * SS; m = int(H * 0.07)
        frame = C("#B8893B") if kind != "people" else C("#1A1A1A")
        d.rectangle([0, 0, W, H], fill=frame); d.rectangle([m, m, W - m, H - m], fill=C("#F4EBD8"))
        x0, y0, x1, y1 = m * 1.6, m * 1.6, W - m * 1.6, H - m * 1.6
        if kind in ("sea", "ship"):
            sky = [hexc(c) for c in rnd.choice([("#9EC9E2", "#F6D7A7"), ("#F2A65A", "#6A4C93"), ("#BFD7EA", "#FFFFFF"), ("#1D3557", "#E9C46A")])]
            hz = y0 + (y1 - y0) * rnd.uniform(0.42, 0.6)
            for k in range(40):
                t = k / 39.0; c = tuple(int(sky[0][i] * (1 - t) + sky[1][i] * t) for i in range(3)) + (255,)
                d.rectangle([x0, y0 + (hz - y0) * k / 40, x1, y0 + (hz - y0) * (k + 1) / 40 + 1], fill=c)
            sea = hexc(rnd.choice(["#1F5F8B", "#2A6F97", "#14405E", "#3D7EA6"]))
            d.rectangle([x0, hz, x1, y1], fill=sea)
            sx = rnd.uniform(x0 + (x1 - x0) * 0.2, x1 - (x1 - x0) * 0.2); r = (y1 - y0) * 0.07
            d.ellipse([sx - r, hz - r * 2.4, sx + r, hz - r * 0.4], fill=hexc("#FFF1C1"))
            for k in range(14):
                yy = rnd.uniform(hz + 8, y1 - 8); xx = rnd.uniform(x0, x1 - 60 * SS)
                d.line([(xx, yy), (xx + rnd.uniform(30, 90) * SS, yy)], fill=hexc("#E8F1F5"), width=SS * 3)
            if kind == "ship":
                bx = rnd.uniform(x0 + (x1 - x0) * 0.25, x1 - (x1 - x0) * 0.35); bw = (x1 - x0) * 0.3; bh = (y1 - y0) * 0.08
                d.polygon([(bx, hz - bh * 0.2), (bx + bw, hz - bh * 0.2), (bx + bw * 0.85, hz + bh), (bx + bw * 0.12, hz + bh)], fill=hexc("#3A2618"))
                for k, mx in enumerate((0.3, 0.6)):
                    px = bx + bw * mx; d.line([(px, hz - bh * 0.2), (px, hz - bh * 5)], fill=hexc("#3A2618"), width=SS * 3)
                    d.polygon([(px + 3, hz - bh * 4.8), (px + bw * 0.22, hz - bh * 1.2), (px + 3, hz - bh * 1.0)], fill=hexc("#F7F1E3"))
        else:
            bg = hexc(rnd.choice(["#7A9E7E", "#C97C5D", "#5B6C8F", "#D8B26E", "#8E6C88"]))
            d.rectangle([x0, y0, x1, y1], fill=bg)
            cx = (x0 + x1) / 2 + rnd.uniform(-0.1, 0.1) * (x1 - x0); hr = (y1 - y0) * 0.17
            cloth = hexc(rnd.choice(["#22333B", "#6D2E46", "#1D4E89", "#3E5641", "#F2E8CF"]))
            d.ellipse([cx - hr * 2.4, y1 - hr * 2.2, cx + hr * 2.4, y1 + hr * 2.0], fill=cloth)
            skin = hexc(rnd.choice(["#F1C27D", "#C68642", "#8D5524", "#E0AC69", "#FFDBAC"]))
            d.ellipse([cx - hr, y1 - hr * 4.6, cx + hr, y1 - hr * 2.1], fill=skin)
            hair = hexc(rnd.choice(["#2B1B17", "#5A3825", "#B55239", "#DCD0C0", "#111111"]))
            d.chord([cx - hr * 1.05, y1 - hr * 4.75, cx + hr * 1.05, y1 - hr * 3.0], 180, 360, fill=hair)
        # the mat and the frame over whatever ran past the picture's edge
        for (a0, a1, b0, b1, col) in ((m, W - m, m, y0, C("#F4EBD8")), (m, W - m, y1, H - m, C("#F4EBD8")), (m, x0, m, H - m, C("#F4EBD8")), (x1, W - m, m, H - m, C("#F4EBD8")),
                                      (0, W, 0, m, frame), (0, W, H - m, H, frame), (0, m, 0, H, frame), (W - m, W, 0, H, frame)):
            d.rectangle([a0, b0, a1, b1], fill=col)
        done(im, path, w, h, rgb=True)
    for k in range(6): painting(P("am_paint_sea%d.png" % k), "sea", 11 + k)
    for k in range(6): painting(P("am_paint_people%d.png" % k), "people", 31 + k, 450, 600)
    for k in range(6): painting(P("mm_paint_ship%d.png" % k), "ship", 51 + k)

    # ---- the badges on the hero places' uniforms (make_uniform.py: <chain>/logo.png)
    for ch, (bg, fg, ini) in {"theatre": ("#7A0E16", "#E8B83A", "VT"), "ferry": ("#0D5C8C", "#FFFFFF", "CF"), "museum": ("#1B2A3A", "#B8893B", "MM"),
                              "cityhall": ("#23523A", "#D9C38A", "CH"), "court": ("#3B2416", "#C9A24A", "CC"), "university": ("#1C2D5A", "#E0B13B", "CU"),
                              "artmuseum": ("#111111", "#FFFFFF", "AM")}.items():
        im, d = canvas(1024, 1024); W = 1024 * SS
        d.ellipse([W * 0.04, W * 0.04, W * 0.96, W * 0.96], fill=hexc(bg), outline=hexc(fg), width=int(W * 0.04))
        text_c(d, (W / 2, W / 2), ini, text_fit(d, ini, "Black", W * 0.62, int(W * 0.42)), hexc(fg))
        done(im, os.path.join(OUT, ch, "logo.png"), 1024, 1024)


CHAINS = {"starducks": starducks, "6seven": sixseven, "english_school": english_school, "burgerkong": burgerkong, "bigbang": bigbang,
          "police": police, "hospital": hospital, "kfp": kfp, "pizzahurt": pizzahurt, "wallgreeds": wallgreeds, "wellscargo": wellscargo,
          "iffylube": iffylube, "motel5": motel5, "grateclips": grateclips,
          "traderjoses": traderjoses, "oldgravy": oldgravy, "planetfitless": planetfitless,
          "library": library, "englishclub": englishclub, "drivingschool": drivingschool,
          "pawn": pawn, "tattoo": tattoo, "pub": pub, "divebar": divebar, "hotel": hotel,
          "shoal": shoal, "drunkin": drunkin, "tacohell": tacohell, "branches": branches, "closed": closed, "heroes": heroes}

if __name__ == "__main__":
    for k in (sys.argv[1:] or CHAINS):
        CHAINS[k]()
