"""assetgen: the NEW kit's sign sheet, painted fresh by the tool (no real brand, no pixel from the old kit).
    python tools/assetgen/ag_sheets.py signs          (or: python tools/assetgen/ag_signsheet.py)
Writes assets/coronado_kit/textures_q/newkit/signs_a1_color.png + signs_a1_layout.json: 1024 x 1024, RGBA, its own
material (kit_one.gdshader with glow_from_colour = 1: a sign glows in its own colours). Sharper than the district sheet:
100 texels a metre (budgets.json), so a 0.30 m letter is 30 texels tall. ALPHA = the night light: a painted board is
dimly lit (its lamp), a light box and a neon tube are bright.

The words are short beginner English, one word a sign (the game teaches English): the sign place a model carries (a
mark of kind "sign", ag_marks.py) names the board that fits it:
  W_<word>   a painted board for the sign band over a shop, 2.40 x 0.42 m, letters 0.30 m
  B_<word>   a hanging sign, 0.70 x 0.70 m, read from both sides: a picture of the trade and the word under it
  T_<word>   a door plate, 0.42 x 0.21 m (open, closed), painted twice as sharp
  M_<word>   a marquee's light box, 4.80 x 0.58 m, letters 0.40 m, a row of bulbs round it
  N_<word>   a standing neon sign, 0.90 x 4.00 m, the letters one under the other
Each region in the layout: px, uv (v from the top), w_m, h_m, text, letter_m (the capital's height in metres),
letter_px, texels_per_m."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_budget, ag_fonts
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'assets', 'coronado_kit', 'textures_q', 'newkit')
K = 4                                            # painted four times as large, then shrunk: smooth letters

#        word        board   letters  font
STYLE = {'cafe': ('#6b2f2a', '#f1e6c8', 'serif'), 'bakery': ('#efe2bd', '#5a3320', 'serif'), 'hotel': ('#24364f', '#e6c36a', 'serif'),
         'bank': ('#23423a', '#f1e6c8', 'serif'), 'market': ('#d9a93c', '#2b2620', 'sans'), 'bar': ('#1e1e20', '#f0734a', 'sans'),
         'barber': ('#ece8dc', '#24364f', 'sans'), 'books': ('#2f6266', '#f1e6c8', 'serif'), 'pharmacy': ('#f0eee6', '#2f7d5a', 'sans'),
         'shop': ('#a8322a', '#f6f1e4', 'sans'), 'theatre': ('#4a2a3a', '#e6c36a', 'serif'), 'tickets': ('#efe2bd', '#a8322a', 'mono'),
         'bus stop': ('#2a5b9c', '#f6f1e4', 'sans'), 'open': ('#2f7d5a', '#f6f1e4', 'sans'), 'closed': ('#a8322a', '#f6f1e4', 'sans'),
         'taxi': ('#e8c53a', '#1e1e20', 'sans')}
NEON = {'theatre': '#ff5f8a', 'hotel': '#5fe0ff', 'bar': '#ff8a3c', 'cafe': '#7dff9a'}


def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mixc(a, b, t): return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))
def key(word): return word.replace(' ', '')


def fit(word, font, cap_px, max_w):
    """the font at which the word's capitals are cap_px tall, made smaller if the word is then wider than max_w"""
    size = max(8, int(round(cap_px / 0.729))); f = ag_fonts.font(font, size); w = f.getbbox(word)[2] - f.getbbox(word)[0]
    if w > max_w: size = max(8, int(size * max_w / w)); f = ag_fonts.font(font, size)
    b = f.getbbox('H'); return f, b[3] - b[1]


def text(d, a, cx, cy, word, f, col, shadow=None, glow=255):
    b = f.getbbox(word); x = cx - (b[0] + b[2]) / 2; hb = f.getbbox('H'); y = cy - (hb[1] + hb[3]) / 2
    if shadow: d.text((x + K * 1.2, y + K * 1.2), word, font=f, fill=shadow)
    d.text((x, y), word, font=f, fill=col)
    if a is not None: a.text((x, y), word, font=f, fill=glow)


def board(word, w, h, cap, lit=80):
    """a painted board: lighter at its top, a ruled line inside its edge, the word with a painted shadow, worn"""
    bg, fg, font = STYLE[word]; bg, fg = rgb(bg), rgb(fg); W, H = w * K, h * K
    im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im); al = Image.new('L', (W, H), lit)
    for y in range(H): d.line([(0, y), (W, y)], fill=mixc(mixc(bg, (255, 240, 210), 0.10), mixc(bg, (20, 24, 40), 0.16), y / H))
    d.rectangle([K * 2.5, K * 2.5, W - K * 2.5 - 1, H - K * 2.5 - 1], outline=mixc(bg, fg, 0.75), width=K)
    d.line([(0, 0), (W, 0)], fill=mixc(bg, (255, 255, 255), 0.35), width=K); d.line([(0, H - K // 2), (W, H - K // 2)], fill=mixc(bg, (0, 0, 20), 0.45), width=K)
    f, cap_px = fit(word.upper(), font, cap * K, W - K * 22)
    text(d, None, W / 2, H / 2, word.upper(), f, fg, shadow=mixc(bg, (0, 0, 20), 0.55))
    for s in (-1, 1):                                    # a small ornament each side, if there is room
        tw = f.getbbox(word.upper())[2]; x = W / 2 + s * (tw / 2 + K * 7)
        if K * 8 < x < W - K * 8: d.ellipse([x - K * 1.6, H / 2 - K * 1.6, x + K * 1.6, H / 2 + K * 1.6], fill=fg)
    return im, al, cap_px / K


def pict(d, word, x0, y0, x1, y1, fg, bg):
    """a plain picture of the trade, drawn in the box"""
    w, h = x1 - x0, y1 - y0; X = lambda t: x0 + w * t; Y = lambda t: y0 + h * t; L = max(2, int(w * 0.07))
    if word == 'cafe':
        d.rectangle([X(.22), Y(.42), X(.66), Y(.86)], fill=fg); d.arc([X(.56), Y(.48), X(.84), Y(.76)], -90, 90, fill=fg, width=L)
        for t in (.32, .46, .58): d.line([(X(t), Y(.34)), (X(t + .05), Y(.22)), (X(t), Y(.10))], fill=fg, width=L)
    elif word == 'bakery':
        d.ellipse([X(.08), Y(.32), X(.92), Y(.82)], fill=fg)
        for t in (.30, .48, .66): d.line([(X(t), Y(.44)), (X(t + .08), Y(.66))], fill=bg, width=L)
    elif word == 'hotel':
        d.rectangle([X(.10), Y(.25), X(.20), Y(.85)], fill=fg); d.rectangle([X(.10), Y(.55), X(.90), Y(.72)], fill=fg); d.rectangle([X(.82), Y(.55), X(.90), Y(.85)], fill=fg)
        d.ellipse([X(.24), Y(.38), X(.44), Y(.54)], fill=fg)
    elif word == 'bank':
        d.polygon([(X(.08), Y(.38)), (X(.5), Y(.12)), (X(.92), Y(.38))], fill=fg); d.rectangle([X(.08), Y(.78), X(.92), Y(.88)], fill=fg)
        for t in (.18, .44, .70): d.rectangle([X(t), Y(.42), X(t + .12), Y(.76)], fill=fg)
    elif word == 'market':
        d.polygon([(X(.12), Y(.48)), (X(.88), Y(.48)), (X(.76), Y(.86)), (X(.24), Y(.86))], fill=fg); d.arc([X(.26), Y(.12), X(.74), Y(.80)], 180, 360, fill=fg, width=L)
    elif word == 'bar':
        d.polygon([(X(.18), Y(.14)), (X(.82), Y(.14)), (X(.5), Y(.52))], fill=fg); d.line([(X(.5), Y(.5)), (X(.5), Y(.82))], fill=fg, width=L); d.line([(X(.30), Y(.84)), (X(.70), Y(.84))], fill=fg, width=L)
    elif word == 'barber':
        d.rounded_rectangle([X(.36), Y(.10), X(.64), Y(.90)], radius=int(w * .1), outline=fg, width=L)
        for t in (.18, .40, .62): d.line([(X(.38), Y(t + .16)), (X(.62), Y(t))], fill=fg, width=L)
    elif word == 'books':
        d.polygon([(X(.08), Y(.24)), (X(.48), Y(.32)), (X(.48), Y(.84)), (X(.08), Y(.76))], fill=fg); d.polygon([(X(.92), Y(.24)), (X(.52), Y(.32)), (X(.52), Y(.84)), (X(.92), Y(.76))], fill=fg)
    elif word == 'pharmacy':
        d.rounded_rectangle([X(.08), Y(.34), X(.92), Y(.70)], radius=int(h * .18), fill=fg); d.rounded_rectangle([X(.52), Y(.40), X(.86), Y(.64)], radius=int(h * .12), fill=bg)
    elif word == 'shop':
        d.rectangle([X(.18), Y(.38), X(.82), Y(.88)], fill=fg); d.arc([X(.32), Y(.12), X(.68), Y(.62)], 180, 360, fill=fg, width=L)
    elif word == 'theatre':
        pts = [(X(.5) + w * (.42 if i % 2 == 0 else .17) * math.sin(i * math.pi / 5), Y(.5) - h * (.42 if i % 2 == 0 else .17) * math.cos(i * math.pi / 5)) for i in range(10)]; d.polygon(pts, fill=fg)
    elif word == 'tickets':
        d.rectangle([X(.06), Y(.30), X(.94), Y(.74)], fill=fg)
        for t in (.30, .74): d.ellipse([X(.5) - w * .08, Y(t) - w * .08, X(.5) + w * .08, Y(t) + w * .08], fill=bg)
        for t in (.38, .50, .62): d.line([(X(.66), Y(t)), (X(.66), Y(t + .06))], fill=bg, width=L)
    elif word == 'bus stop':
        d.rounded_rectangle([X(.06), Y(.22), X(.94), Y(.76)], radius=int(w * .08), fill=fg)
        for t in (.14, .36, .58): d.rectangle([X(t), Y(.30), X(t + .16), Y(.48)], fill=bg)
        for t in (.26, .74): d.ellipse([X(t) - w * .09, Y(.76) - w * .09, X(t) + w * .09, Y(.76) + w * .09], fill=fg, outline=bg, width=L // 2)


def blade(word, w, h):
    bg, fg, font = STYLE[word]; bg, fg = rgb(bg), rgb(fg); W, H = w * K, h * K
    im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im); al = Image.new('L', (W, H), 80)
    for y in range(H): d.line([(0, y), (W, y)], fill=mixc(mixc(bg, (255, 240, 210), 0.10), mixc(bg, (20, 24, 40), 0.16), y / H))
    d.rectangle([K * 2, K * 2, W - K * 2 - 1, H - K * 2 - 1], outline=mixc(bg, fg, 0.75), width=K)
    pict(d, word, W * 0.22, H * 0.08, W * 0.78, H * 0.64, fg, bg)
    f, cap_px = fit(word.upper(), font, 13 * K, W - K * 9); text(d, None, W / 2, H * 0.80, word.upper(), f, fg)
    return im, al, cap_px / K


def marquee(word, w, h):
    """a light box: black letters on a lit white field between two red rules, bulbs round the edge"""
    W, H = w * K, h * K; im = Image.new('RGB', (W, H), rgb('#f4efe0')); d = ImageDraw.Draw(im); al = Image.new('L', (W, H), 215); a = ImageDraw.Draw(al)
    for y0 in (K * 9, H - K * 11): d.rectangle([K * 10, y0, W - K * 10, y0 + K * 2], fill=rgb('#a8322a')); a.rectangle([K * 10, y0, W - K * 10, y0 + K * 2], fill=120)
    f, cap_px = fit(word.upper(), 'sans', 34 * K, W - K * 60); text(d, a, W / 2, H / 2, word.upper(), f, rgb('#1e1e20'), glow=25)
    for s in (-1, 1):
        x = W / 2 + s * (f.getbbox(word.upper())[2] / 2 + K * 26); pict(d, 'theatre', x - K * 13, H / 2 - K * 13, x + K * 13, H / 2 + K * 13, rgb('#a8322a'), rgb('#f4efe0'))
    n = int(w / 12)
    for i in range(n):                                   # the bulbs: lit, on a dark rim
        for y in (K * 3.5, H - K * 3.5):
            x = (i + 0.5) * W / n; d.ellipse([x - K * 2.4, y - K * 2.4, x + K * 2.4, y + K * 2.4], fill=rgb('#ffe9a8')); a.ellipse([x - K * 2.4, y - K * 2.4, x + K * 2.4, y + K * 2.4], fill=255)
    for y in (0, H - K * 7): d.rectangle([0, y, W, y + K * 7], outline=None, fill=None)
    return im, al, cap_px / K


def neon(word, w, h):
    """letters of glass tube one under the other on a dark board; the glow is in the colour and in the night light"""
    W, H = w * K, h * K; col = rgb(NEON[word]); mask = Image.new('L', (W, H), 0); d = ImageDraw.Draw(mask)
    n = len(word); step = (H - K * 30) / n; f, cap_px = fit('M', 'sans', min(step * 0.70, W * 0.62), W)
    for i, ch in enumerate(word.upper()): text(d, None, W / 2, K * 15 + step * (i + 0.5), ch, f, 255)
    d.rounded_rectangle([K * 5, K * 5, W - K * 5, H - K * 5], radius=K * 6, outline=255, width=int(K * 1.6))
    m = np.asarray(mask, np.float32) / 255; core = np.asarray(mask.filter(ImageFilter.GaussianBlur(K * 0.6)), np.float32) / 255
    halo = np.asarray(mask.filter(ImageFilter.GaussianBlur(K * 4)), np.float32) / 255
    base = np.array(rgb('#1c1d22'), np.float32) / 255; c = np.array(col, np.float32) / 255
    out = base[None, None] * (1 - np.clip(halo * 1.6, 0, 1))[..., None] + c[None, None] * np.clip(halo * 1.6, 0, 1)[..., None] * 0.75
    out = out + (np.array([1, 1, 1], np.float32) * 0.75 + c * 0.25 - out) * np.clip(core * 1.3 - 0.25, 0, 1)[..., None]
    al = np.clip(np.maximum(m, halo * 1.3), 0, 1)
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), 'RGB'), Image.fromarray((al * 255).astype(np.uint8), 'L'), cap_px / K


def main():
    S = ag_budget.tex('sign_sheet_px'); ppm = ag_budget.tex('sign_texels_per_m'); G = 4
    sheet = Image.new('RGBA', (S, S), (60, 60, 62, 0)); R = {}; x = 0; y = G; row = 0
    def place(k, w_m, h_m, made, text_, scale=1):
        nonlocal x, y, row
        w, h = int(round(w_m * ppm * scale)), int(round(h_m * ppm * scale)); im, al, cap = made(w, h)
        if x + w + 2 * G > S: x = 0; y += row + 2 * G; row = 0
        t = im.resize((w, h), Image.LANCZOS).convert('RGBA'); t.putalpha(al.resize((w, h), Image.LANCZOS))
        for dx, dy in ((-G, 0), (G, 0), (0, -G), (0, G), (0, 0)): sheet.paste(t, (x + G + dx, y + dy))        # (a gutter of the board's own edge)
        sheet.paste(t, (x + G, y))
        R[k] = dict(px=[x + G, y, x + G + w, y + h], uv=[(x + G) / S, y / S, (x + G + w) / S, (y + h) / S], w_m=w_m, h_m=h_m, text=text_,
                    letter_px=round(cap, 1), letter_m=round(cap / (ppm * scale), 3), texels_per_m=ppm * scale)
        x += w + 2 * G; row = max(row, h)
    for wd in STYLE: place('W_' + key(wd), 2.40, 0.42, lambda w, h, wd=wd: board(wd, w, h, 30), wd)
    x = 0; y += row + 2 * G; row = 0
    for wd in STYLE:
        if wd not in ('open', 'closed', 'taxi'): place('B_' + key(wd), 0.70, 0.70, lambda w, h, wd=wd: blade(wd, w, h), wd)
    x = 0; y += row + 2 * G; row = 0
    for wd in ('open', 'closed'): place('T_' + wd, 0.42, 0.21, lambda w, h, wd=wd: board(wd, w, h, 22, lit=110), wd, scale=2)
    for wd in ('theatre', 'hotel'): place('M_' + wd, 4.80, 0.58, lambda w, h, wd=wd: marquee(wd, w, h), wd)
    for wd in ('market', 'cinema'): place('M_' + wd, 4.80, 0.58, lambda w, h, wd=wd: marquee(wd, w, h), wd)
    x = 0; y += row + 2 * G; row = 0
    for wd in NEON: place('N_' + wd, 0.90, 4.00, lambda w, h, wd=wd: neon(wd, w, h), wd)
    assert y + row <= S, 'the sign sheet is full: %d rows of %d' % (y + row, S)
    L = dict(name='signs_a1', image='signs_a1_color.png', size=[S, S], texels_per_m=ppm, rows_used=y + row, alpha='night light: a painted board dim (its lamp), a light box and a tube bright',
             material='kit_one.gdshader with glow_from_colour = 1', regions=R)
    os.makedirs(OUT, exist_ok=True); json.dump(L, open(os.path.join(OUT, 'signs_a1_layout.json'), 'w'), indent=1)
    p = os.path.join(OUT, L['image']); sheet.save(p, optimize=True)
    small = [(k, r['letter_px']) for k, r in R.items() if k[0] in 'WM' and r['letter_px'] < ag_budget.tex('sign_letter_texels_min')]
    print('sign sheet signs_a1: %d signs, %d of %d rows used, %d texels a metre; main-word boards under %d texels a letter: %s' % (len(R), y + row, S, ppm, ag_budget.tex('sign_letter_texels_min'), small or 'none'))
    import ag_sheets; print(json.dumps(ag_sheets.size_report(p)))


if __name__ == '__main__':
    main()
