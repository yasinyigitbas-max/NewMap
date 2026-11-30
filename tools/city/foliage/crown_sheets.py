"""Review sheets for the tree crowns (reports/TREE CROWNS.md): crown_shots.gd's pictures, before | after side by side.
   python3 -I tools/city/foliage/crown_sheets.py SHOTS_DIR OUT_DIR
Tiles are 820 x 360: near and under views scaled to half; mid (35 m) cropped round the tree at the game's own pixels
(1:1 of the 1640 x 720 picture); far (120 m) cropped and enlarged 2x (nearest), so single pixels can be judged."""
import os, sys
from PIL import Image, ImageDraw

TW, TH = 820, 360


def tile(path, view):
    im = Image.open(path).convert('RGB'); W, H = im.size
    if view in ('near', 'under', 'row'):
        return im.resize((TW, TH), Image.LANCZOS)
    if view == 'mid':
        return im.crop((W // 2 - TW // 2, H // 2 - TH // 2 - 40, W // 2 + TW // 2, H // 2 + TH // 2 - 40))
    c = im.crop((W // 2 - TW // 4, H // 2 - TH // 4 - 10, W // 2 + TW // 4, H // 2 + TH // 4 - 10))      # far
    return c.resize((TW, TH), Image.NEAREST)


def label(im, text):
    d = ImageDraw.Draw(im); d.rectangle([0, 0, 8 + 6 * len(text), 14], fill=(0, 0, 0)); d.text((4, 2), text, fill=(255, 255, 255))
    return im


def sheet(rows, out):
    s = Image.new('RGB', (TW * 2 + 6, (TH + 6) * len(rows)), (255, 255, 255))
    for i, (a, b, ta, tb) in enumerate(rows):
        s.paste(label(a, ta), (0, i * (TH + 6))); s.paste(label(b, tb), (TW + 6, i * (TH + 6)))
    s.save(out, quality=88)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    names = sorted({f.rsplit('_', 3)[0] for f in os.listdir(src) if f.startswith('tree_') and f.endswith('.jpg')})
    V = {'near': 'near, 8 m', 'under': 'under the crown, looking up', 'mid': 'mid, 35 m (1:1 pixels)', 'far': 'far, 120 m, mid tier (2x)'}
    for n in names:
        for times, tag in ((['day'], 'day'), (['golden', 'night'], 'golden_night')):
            rows = []
            for t in times:
                for v in (('near', 'under', 'mid', 'far') if tag == 'day' else ('near', 'under')):
                    a = os.path.join(src, '%s_%s_%s_before.jpg' % (n, v, t)); b = os.path.join(src, '%s_%s_%s_after.jpg' % (n, v, t))
                    if os.path.exists(a) and os.path.exists(b):
                        rows.append((tile(a, v), tile(b, v), 'BEFORE %s, %s: %s' % (n, t, V[v]), 'AFTER (crown) %s, %s: %s' % (n, t, V[v])))
            if rows: sheet(rows, os.path.join(dst, '%s_%s.jpg' % (n, tag)))
    rows = []
    for t in ('day', 'golden', 'night'):
        a = os.path.join(src, 'row_%s_before.jpg' % t); b = os.path.join(src, 'row_%s_after.jpg' % t)
        if os.path.exists(a) and os.path.exists(b): rows.append((tile(a, 'row'), tile(b, 'row'), 'BEFORE all 12, %s, 45 m' % t, 'AFTER all 12, %s, 45 m' % t))
    if rows: sheet(rows, os.path.join(dst, 'all_trees_row.jpg'))
    print('sheets', len(names), '->', dst)


if __name__ == '__main__':
    main()
