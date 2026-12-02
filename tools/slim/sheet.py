"""Slim pilot contact sheet: python3 tools/slim/sheet.py <dir> <out.png>
Rows: each asset whole and close; columns: full, half, quarter, stylised (the quarter's shape, one painted map). Each
picture is labelled with its triangles and the ASTC 4x4 memory of its texture set (with mipmaps; the kit's sets are shared atlases, so that memory is the whole atlas's)."""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont

d, out = sys.argv[1], sys.argv[2]
rep = json.load(open(os.path.join(d, 'report.json')))
siz = json.load(open(os.path.join(d, 'sizes.json')))
NAMES = {'shelter': 'Bus shelter (prop)', 'house': 'Ranch house (ranch_peach)', 'tower': 'Glass tower (twr_glass, 59 m)', 'car': 'Sedan (stern_e)'}
STEP = {'full': 'FULL (now)', 'half': 'HALF', 'quarter': 'QUARTER (fixed)', 'style': 'STYLISED (quarter shape)'}
W, H, HEAD, TOP = 560, 420, 44, 70


def font(n):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, n)
    return ImageFont.load_default()


F1, F2 = font(30), font(20)
assets = ['shelter', 'house', 'tower', 'car']
sheet = Image.new('RGB', (W * 4, TOP + len(assets) * (HEAD + 2 * H)), (24, 24, 26))
g = ImageDraw.Draw(sheet)
for c, k in enumerate(STEP):
    g.text((c * W + 16, 18), STEP[k], font=F1, fill=(255, 255, 255))
y = TOP
for a in assets:
    g.text((16, y + 8), NAMES[a], font=F1, fill=(255, 214, 120))
    y += HEAD
    for v in ('whole', 'close'):
        for c, k in enumerate(STEP):
            im = Image.open(os.path.join(d, 'shot_%s_%s_%s.png' % (a, k, v))).convert('RGB').resize((W, H), Image.LANCZOS)
            sheet.paste(im, (c * W, y))
            if v == 'whole':
                rk = 'quarter' if k == 'style' else k
                t = rep[a][rk]['tris']; s = siz[a][k]
                how = {'house': ' hand-built', 'tower': ' hand-built'}.get(a, ' cut') if k in ('quarter', 'style') else ''
                maps = ' + '.join('%s %d' % (r, s[r][0]) for r in ('color', 'normal', 'orm') if r in s)
                lab = ['%d tris (%d%%)%s' % (t, round(100 * t / rep[a]['full']['tris']), how),
                       '%s  |  %.2f MB' % (maps, s['astc_bytes'] / 2 ** 20)]
                g.rectangle((c * W, y, c * W + W, y + 62), fill=(0, 0, 0))
                g.text((c * W + 12, y + 6), lab[0], font=F2, fill=(255, 255, 255))
                g.text((c * W + 12, y + 32), lab[1], font=F2, fill=(200, 200, 200))
        y += H
sheet.save(out)
print('SHEET', out, sheet.size)
