"""assetgen: the proof sheets for Yasin - (1) the starter kit, each model in seven views with its measured numbers under
it; (2) the new texture pages at full size; (3) the damaged forms of each model side by side, whole to ruin, by day,
three-quarter and at night. It only puts pictures and numbers together; it judges nothing.
   python3 tools/assetgen/ag_proof.py <folder of the renders (ag_render.gd)> <review folder with the built models>"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
S, R = sys.argv[1], sys.argv[2]
names = ['oq_front_a', 'oq_front_b', 'oq_front_c', 'oq_front_d', 'oq_corner_a', 'oq_large_a']
views = [('street', 'across a 14 m street, eye 1.6 m'), ('quarter', 'three-quarter'), ('night', 'street, night'), ('nightq', 'three-quarter, night'), ('open', 'door open'), ('marks', 'marks as dots'), ('walk', 'from the pavement, 2.6 m')]
MARKS = dict(door='red', sign='yellow', people='green', lamp='white', edge='blue')
tw, th = 800, 360; cap = 86; head = 70; pad = 6
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
font = lambda s: ImageFont.truetype(os.path.join(ROOT, 'ui', 'fonts', 'Nunito.ttf'), s)
try: f1, f2, f3 = font(22), font(17), font(30)
except Exception: f1 = f2 = f3 = ImageFont.load_default()
W = pad + len(views) * (tw + pad); H = head + len(names) * (th + cap + pad) + pad
im = Image.new('RGB', (W, H), (24, 24, 26)); d = ImageDraw.Draw(im)
d.text((pad + 4, 6), 'assetgen - starter kit of the old quarter: 4 usual fronts (12 m), 1 corner, 1 large front (24 m).  One material, one 2048 x 2304 sheet, one read a pixel.', font=f3, fill=(235, 235, 235))
for c, (v, lab) in enumerate(views): d.text((pad + c * (tw + pad) + 4, 42), lab, font=f1, fill=(170, 200, 235))
for r, n in enumerate(names):
    rep = json.load(open('%s/%s/report.json' % (R, n))); y = head + r * (th + cap + pad)
    mc = rep['marks_count']; ok = all(c['ok'] for c in rep['checks'] if c['check'] != 'share'); nchk = len(rep['checks'])
    l1 = '%s   %d of %d triangles (%.0f %%)   %d collision boxes of %d   %d marks' % (n, rep['tris'], rep['budget'], 100 * rep['used_share'], rep['col_boxes'], rep['col_cap'], mc['total'])
    l2 = '%.0f m of street front, %d storeys, %.1f triangles a metre, shadow shapes %d triangles' % (rep['front_m'], rep['storeys'], rep['tris_per_m'], rep['shadow']['tris'])
    l3 = 'checks: %d, %s;  left out to fit the budget: %s' % (nchk, 'all pass' if ok else 'FAIL', ', '.join('%s (%d triangles)' % (x[0], x[2]) for x in rep['dropped']) or 'nothing')
    for c, (v, lab) in enumerate(views):
        x = pad + c * (tw + pad); t = Image.open('%s/%s_%s.png' % (S, n, v)).convert('RGB').resize((tw, th), Image.LANCZOS); im.paste(t, (x, y))
        d.text((x + 4, y + th + 4), l1, font=f1, fill=(240, 240, 240))
        if v == 'marks': d.text((x + 4, y + th + 32), 'dots: ' + ', '.join('%d %s (%s)' % (v_, k, MARKS.get(k, '?')) for k, v_ in mc.items() if k != 'total'), font=f2, fill=(180, 180, 180))
        elif c == 0: d.text((x + 4, y + th + 32), l2, font=f2, fill=(180, 180, 180)); d.text((x + 4, y + th + 56), l3, font=f2, fill=(180, 180, 180))
        else: d.text((x + 4, y + th + 32), lab, font=f2, fill=(180, 180, 180))
im.save(R + '/starter_kit_sheet.jpg', quality=93); print(im.size, os.path.getsize(R + '/starter_kit_sheet.jpg') / 1e6)
# the texture pages at full size: the district sheet (2048) and the sign sheet (1024), side by side, nothing scaled
K = os.path.join(ROOT, 'assets', 'coronado_kit', 'textures_q', 'newkit') + os.sep
a = Image.open(K + 'oldquarter_color.png'); b = Image.open(K + 'signs_a1_color.png'); al = a.getchannel('A') if a.mode == 'RGBA' else None
cols = [a.convert('RGB'), b.convert('RGB')] + ([Image.merge('RGB', [al] * 3)] if al is not None else [])
labs = ['district sheet "oldquarter", %d x %d, colour (full size; the rows under 2048 are the damage rows)' % a.size, 'sign sheet "signs_a1", 1024 x 1024 (full size)', 'district sheet, alpha = the night light (full size)']
W2 = sum(c.width for c in cols) + pad * (len(cols) + 1); H2 = max(c.height for c in cols) + 50 + pad; t = Image.new('RGB', (W2, H2), (24, 24, 26)); d = ImageDraw.Draw(t); x = pad
for c, lab in zip(cols, labs): d.text((x + 4, 10), lab, font=f3, fill=(235, 235, 235)); t.paste(c, (x, 50)); x += c.width + pad
t.save(R + '/texture_pages_sheet.png', optimize=True); print(t.size, os.path.getsize(R + '/texture_pages_sheet.png') / 1e6)
# the damaged forms side by side: one block a model, a column a form (whole first), a row a view
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ag_budget
DF = ag_budget.table()['damaged_forms']; forms = [('whole', '')] + [(k, '_' + DF['names'][k]) for k in DF['forms']]
SAY = dict(whole='whole', burnt1='burnt, first stage', burnt2='burnt out', blown1='blown open, first stage', blown2='blown open, second stage', blown3='blown open, third stage', ruin='ruin')
fv = [('street', 'street'), ('quarter', 'three-quarter'), ('nightq', 'night')]; tw, th = 640, 288; cap = 96; head = 70
W = pad + len(forms) * (tw + pad); H = head + len(names) * (len(fv) * (th + 2) + cap + pad) + pad
im = Image.new('RGB', (W, H), (24, 24, 26)); d = ImageDraw.Draw(im)
d.text((pad + 4, 6), 'assetgen - the damaged forms of each building, side by side. Same sheet, same material; never more triangles than the whole form; nothing outside its outline.', font=f3, fill=(235, 235, 235))
for c, (k, sfx) in enumerate(forms): d.text((pad + c * (tw + pad) + 4, 42), '%s   (%s)' % (SAY[k], 'name' if not sfx else 'name' + sfx), font=f1, fill=(170, 200, 235))
for r, n in enumerate(names):
    y0 = head + r * (len(fv) * (th + 2) + cap + pad)
    for c, (k, sfx) in enumerate(forms):
        x = pad + c * (tw + pad); rp = json.load(open('%s/%s/report%s.json' % (R, n, sfx)))
        for i, (v, lab) in enumerate(fv): im.paste(Image.open('%s/%s%s_%s.png' % (S, n, sfx, v)).convert('RGB').resize((tw, th), Image.LANCZOS), (x, y0 + i * (th + 2)))
        mc = rp['marks_count']; ok = all(q['ok'] for q in rp['checks'] if q['check'] != 'share'); yc = y0 + len(fv) * (th + 2) + 2
        d.text((x + 4, yc), '%s%s   %d triangles%s' % (n, sfx, rp['tris'], '' if k == 'whole' else ' (whole: %d)' % rp['whole']['tris']), font=f1, fill=(240, 240, 240))
        d.text((x + 4, yc + 28), '%d collision boxes, shadow %d triangles, %d checks: %s' % (rp['col_boxes'], rp['shadow']['tris'], len(rp['checks']), 'all pass' if ok else 'FAIL'), font=f2, fill=(180, 180, 180))
        d.text((x + 4, yc + 50), 'marks: ' + (', '.join('%d %s' % (v_, k_) for k_, v_ in mc.items() if k_ != 'total') or 'none'), font=f2, fill=(180, 180, 180))
        if k != 'whole': d.text((x + 4, yc + 72), 'windows broken: %s' % rp.get('windows_broken', '-'), font=f2, fill=(180, 180, 180))
im.save(R + '/damaged_forms_sheet.jpg', quality=90); print(im.size, os.path.getsize(R + '/damaged_forms_sheet.jpg') / 1e6)
