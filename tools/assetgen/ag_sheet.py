"""assetgen contact sheet: python3 tools/assetgen/ag_sheet.py <out_dir> <shots_dir> <sheet.png>
Two bands, houses then towers; each model a column (front three-quarter, back three-quarter, the entrance close), labelled
with its triangles against its budget and what was dropped to fit. Today's kit model leads each band for comparison."""
import json, os, sys
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

out, shots, dst = sys.argv[1:4]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ag_fonts
F = lambda n: ag_fonts.font('sans' if n > 22 else 'sansr', n)
W, H, LAB = 480, 360, 92
BANDS = [('HOUSES  (budget a quarter of today: 375 tris; textures 2.0 MB set, today 9.33)',
          [('now', 'TODAY: ranch_peach', '1450 tris, full textures'), ('ranch', 'ranch_peach', None), ('craftsman', 'craftsman_l', None),
           ('spanish', 'spanish_garage', None), ('modern', 'modern_2sty', None)]),
         ('TOWERS  (budget a quarter of today: 100 tris a storey; same texture set as the houses use for the city atlas)',
          [('tnow', 'TODAY: twr_glass', '5368 tris, full textures'), ('tglass', 'tower_glass', None), ('toffice', 'tower_office', None),
           ('tcondo', 'tower_condo', None)])]
cols = max(len(b[1]) for b in BANDS)
sheet = Image.new('RGB', (W * cols, sum(60 + LAB + 3 * H for _ in BANDS)), (24, 24, 26)); g = ImageDraw.Draw(sheet); y = 0
for title, items in BANDS:
    g.text((14, y + 16), title, font=F(26), fill=(255, 214, 120)); y += 60
    for c, (tag, name, note) in enumerate(items):
        x = c * W
        if note is None:
            r = json.load(open(os.path.join(out, name, 'report.json')))
            cap = next(ch['msg'] for ch in r['checks'] if ch['check'] == 'budget').split('(cap ')[1].split(')')[0].split(' ')[0]
            dr = Counter(d[0] for d in r['dropped'])
            l1 = '%s  %d tris (cap %s)' % (name, r['tris'], cap)
            l2 = 'dropped: ' + (', '.join('%s %d' % kv for kv in dr.most_common(4)) if dr else 'nothing')
            l3 = 'checks: %s' % ('all pass' if all(ch['ok'] for ch in r['checks']) else 'FAIL')
        else:
            l1, l2, l3 = name, note, ''
        g.text((x + 10, y + 6), l1, font=F(21), fill=(255, 255, 255))
        g.text((x + 10, y + 36), l2[:52], font=F(17), fill=(200, 200, 200))
        g.text((x + 10, y + 62), l3, font=F(17), fill=(160, 220, 160))
        for k, v in enumerate(('front', 'back', 'close')):
            sheet.paste(Image.open(os.path.join(shots, '%s_%s.png' % (tag, v))).convert('RGB').resize((W, H), Image.LANCZOS), (x, y + LAB + k * H))
    y += LAB + 3 * H
sheet.save(dst); print('SHEET', dst, sheet.size)
