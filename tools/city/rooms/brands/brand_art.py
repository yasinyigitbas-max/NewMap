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


CHAINS = {"starducks": starducks}

if __name__ == "__main__":
    for k in (sys.argv[1:] or CHAINS):
        CHAINS[k]()
