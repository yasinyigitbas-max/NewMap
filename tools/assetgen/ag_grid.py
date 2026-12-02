"""assetgen grid sheets for a batch: python3 tools/assetgen/ag_grid.py <out_dir> <shots_dir> <sheet_prefix> [group=lo-hi ...]
Each model a tile (front three-quarter over back three-quarter), labelled with its name, triangles against its quarter
budget and its checks; the a/b alternatives of a type sit side by side. One sheet per group of type numbers."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

out, shots, pre = sys.argv[1:4]
groups = [g.split('=') for g in sys.argv[4:]] or [['all', '0-999']]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ag_fonts
F = lambda n, b=False: ag_fonts.font('sans' if b else 'sansr', n)
W, H, LAB, COLS = 400, 300, 58, 6
names = sorted(n for n in os.listdir(out) if os.path.exists(os.path.join(out, n, 'report.json')))
for gname, rng in groups:
    lo, hi = map(int, rng.split('-'))
    sel = [n for n in names if n[:2] == 'sd' and lo <= int(n[2:4]) <= hi] or [n for n in names if not n.startswith('sd')]
    rows = (len(sel) + COLS - 1) // COLS
    sheet = Image.new('RGB', (W * COLS, 70 + rows * (LAB + 2 * H)), (24, 24, 26)); g = ImageDraw.Draw(sheet)
    g.text((14, 18), '%s  (%d models, quarter budgets)' % (gname.replace('_', ' ').upper(), len(sel)), font=F(30, True), fill=(255, 214, 120))
    for i, n in enumerate(sel):
        r = json.load(open(os.path.join(out, n, 'report.json')))
        x, y = (i % COLS) * W, 70 + (i // COLS) * (LAB + 2 * H)
        ok = all(c['ok'] for c in r['checks'])
        g.text((x + 8, y + 4), n, font=F(19, True), fill=(255, 255, 255))
        g.text((x + 8, y + 30), '%d / %d tris  %s' % (r['tris'], r['budget'], 'checks pass' if ok else 'CHECK FAIL'), font=F(16), fill=(160, 220, 160) if ok else (255, 120, 120))
        for k, v in enumerate(('front', 'back')):
            sheet.paste(Image.open(os.path.join(shots, '%s_%s.png' % (n, v))).convert('RGB').resize((W, H), Image.LANCZOS), (x, y + LAB + k * H))
    dst = '%s_%s.png' % (pre, gname); sheet.save(dst); print('SHEET', dst, sheet.size)
