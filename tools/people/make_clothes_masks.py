"""The new bodies' clothes masks (30 Nov; Yasin: "Make sure the npcs other than who need to wear uniforms have color
variations in their clothes to avoid being repetitive").

Every Meshy body (assets/people/meshy/npc_XX/rigged_meshy_mixamo.glb, T-pose) wears its clothes painted into one
picture (traversal/npc/npc_XX_basecolor.jpg). This finds, in that picture, which texels are the top and which the
bottoms, so the crowd can re-dye them per person (the old figures' way: rb_person.gdshader, the photo's own light and
folds kept, the colour from a palette):
  1. each triangle is drawn into picture space with its body place (height / body height, side), so every texel knows
     where on the body it sits;
  2. the top's colour is the median of the chest and belly, the bottoms' of the thighs and shins, the skin's of the
     hands and face, the hair's of the crown;
  3. a texel between the knees' height and the neck is the top's or the bottoms' if its colour is near that garment's
     and nearer to it than to the skin or the hair (Lab, the lightness half weighted: folds and shade are not a colour);
     one garment (a dress, overalls) when top and bottoms are of one colour: all of it is the top.
The feet (shoes), the head, the hands and anything else (belts, prints, bags) keep their own colours.
Writes characters/meshy_clothes/:
  <id>_clothes.png   256 x 256 RGB, G = top, B = bottoms (0..255), R = 0
  clothes.json       per body: top_lum, bot_lum (sRGB mean of each garment, for the dye's light ratio), shares of the
                     picture, one_piece, uniform (the roles that keep their own clothes: never re-dyed), kept (a
                     garment kept for who they are), formal (dyed from the suits' colours)
Then the far table again (its corners carry the masks): godot --headless --path . -s res://tools/city/traffic/make_people_new.gd
  reports/crowd_behaviour/clothes_sheet.png  every body's picture with its mask over it (green top, blue bottoms), for a look
    python3 -I tools/people/make_clothes_masks.py
"""
import json
import os
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'assets', 'people', 'meshy')
PIC = os.path.join(ROOT, 'traversal', 'npc')
OUT = os.path.join(ROOT, 'characters', 'meshy_clothes')
ROLES = os.path.join(ROOT, 'characters', 'meshy_far', 'npc_roles.json')
N = 512          # the work size (the mask is written at 256)
OUTN = 256

# the roles that wear a uniform or a costume of their trade: their clothes are never re-dyed (police, medics, shop and
# bar staff, trades in their work clothes, the mime's costume, the hobo's and the beggar's rags)
UNIFORM = {
    'police_officer_man', 'police_officer_woman', 'shop_clerk_woman', 'shop_clerk_man', 'construction_worker',
    'nurse', 'paramedic', 'firefighter', 'courier', 'cook', 'waitress', 'bartender', 'mechanic', 'street_sweeper',
    'security_guard', 'lifeguard', 'navy_sailor', 'mime', 'hobo', 'beggar', 'taxi_driver',
}
# the office people: dyed from the suits' colours (one colour top and bottoms), the businessman's white shirt kept
FORMAL = {'businessman', 'businesswoman'}
# the everyday people whose clothes are who they are (kept whole), or one garment kept (a print, tights over the legs)
KEEP = {'businessman': 'top', 'biker': 'all', 'punk': 'all', 'street_sex_worker': 'all', 'femme_fatale': 'bottoms', 'hipster': 'top', 'tourist': 'top'}


def glb(path):
    b = open(path, 'rb').read()
    n = struct.unpack_from('<I', b, 12)[0]
    js = json.loads(b[20:20 + n])
    bin0 = 20 + n + 8
    ct = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
    nc = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

    def acc(i):
        a = js['accessors'][i]
        v = js['bufferViews'][a['bufferView']]
        off = bin0 + v.get('byteOffset', 0) + a.get('byteOffset', 0)
        dt = np.dtype(ct[a['componentType']])
        k = nc[a['type']]
        st = v.get('byteStride', 0)
        if st and st != dt.itemsize * k:
            raw = np.frombuffer(b, np.uint8, a['count'] * st, off).reshape(a['count'], st)
            return raw[:, :dt.itemsize * k].copy().view(dt).reshape(a['count'], k)
        return np.frombuffer(b, dt, a['count'] * k, off).reshape(a['count'], k)
    pr = js['meshes'][0]['primitives'][0]
    return (acc(pr['attributes']['POSITION']).astype(np.float64), acc(pr['attributes']['TEXCOORD_0']).astype(np.float64),
            acc(pr['indices']).ravel().astype(np.int64))


def place_map(P, UV, I):
    """Per texel: (height / H, |x| / arm span, z sign, covered)."""
    y0, y1 = P[:, 1].min(), P[:, 1].max()
    H = y1 - y0
    xs = np.abs(P[:, 0]).max()
    hy = np.zeros((N, N)); ax = np.zeros((N, N)); zz = np.zeros((N, N)); cov = np.zeros((N, N), bool)
    T = I.reshape(-1, 3)
    for t in T:
        u = UV[t, 0] * N - 0.5
        v = UV[t, 1] * N - 0.5
        x0, x1 = int(np.floor(u.min())), int(np.ceil(u.max()))
        v0, v1 = int(np.floor(v.min())), int(np.ceil(v.max()))
        x0, v0 = max(x0, 0), max(v0, 0)
        x1, v1 = min(x1, N - 1), min(v1, N - 1)
        if x1 < x0 or v1 < v0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(v0, v1 + 1))
        d = (v[1] - v[2]) * (u[0] - u[2]) + (u[2] - u[1]) * (v[0] - v[2])
        if abs(d) < 1e-12:
            continue
        l0 = ((v[1] - v[2]) * (gx - u[2]) + (u[2] - u[1]) * (gy - v[2])) / d
        l1 = ((v[2] - v[0]) * (gx - u[2]) + (u[0] - u[2]) * (gy - v[2])) / d
        l2 = 1.0 - l0 - l1
        e = -0.6 / max(np.ptp(u), np.ptp(v), 1.0)      # (a little over the edge: the texels a triangle's border touches)
        m = (l0 >= e) & (l1 >= e) & (l2 >= e)
        if not m.any():
            continue
        p = P[t]
        py = (l0 * p[0, 1] + l1 * p[1, 1] + l2 * p[2, 1] - y0) / H
        px = np.abs(l0 * p[0, 0] + l1 * p[1, 0] + l2 * p[2, 0]) / xs
        pz = l0 * p[0, 2] + l1 * p[1, 2] + l2 * p[2, 2]
        X, Y = gx[m], gy[m]
        hy[Y, X] = py[m]; ax[Y, X] = px[m]; zz[Y, X] = pz[m]; cov[Y, X] = True
    return hy, ax, zz, cov


def lab(rgb):
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def dist(a, ref):
    d = a - ref
    return np.sqrt((0.5 * d[..., 0]) ** 2 + d[..., 1] ** 2 + d[..., 2] ** 2)


def ref_of(L, sel):
    return np.median(L[sel], 0) if sel.sum() > 30 else None


def one(id_, role):
    P, UV, I = glb(os.path.join(SRC, id_, 'rigged_meshy_mixamo.glb'))
    hy, ax, zz, cov = place_map(P, UV, I)
    img = Image.open(os.path.join(PIC, id_ + '_basecolor.jpg')).convert('RGB').resize((N, N), Image.LANCZOS)
    rgb = np.asarray(img).astype(np.float64)
    L = lab(rgb)
    arm = ax > 0.26      # (T-pose: the arms stand out sideways at shoulder height)
    torso = cov & ~arm & (hy > 0.58) & (hy < 0.70)      # (chest and belly: above it long hair and arms held down)
    legs = cov & ~arm & (hy > 0.43) & (hy < 0.49)      # (the hips: in every pair of bottoms, shorts too; bare legs are skin)
    hands = cov & (ax > 0.80)
    face = cov & ~arm & (hy > 0.89) & (hy < 0.935) & (zz > np.median(zz[cov & (hy > 0.89)]))
    crown = cov & (hy > 0.975)
    rt, rb, rs, rh = ref_of(L, torso), ref_of(L, legs), ref_of(L, hands | face), ref_of(L, crown)
    if rt is None or rb is None:
        raise SystemExit('CLOTHES ERROR %s: no torso or legs found in its picture' % id_)
    one_piece = bool(dist(rt, rb) < 8.0)
    if KEEP.get(role) == 'bottoms': one_piece = False      # (a dress over tights: the dress is the top, the tights kept)
    band = cov & (hy > 0.06) & (hy < 0.865) & ~(ax > 0.74)
    dt, db = dist(L, rt), dist(L, rb)
    near = 22.0
    others = [r for r in (rs, rh) if r is not None and dist(r, rt) > 12.0 and dist(r, rb) > 12.0]
    dmin_o = np.min([dist(L, r) for r in others], 0) if others else np.full(dt.shape, 1e9)
    if one_piece:
        wt = band & (np.minimum(dt, db) < near) & (np.minimum(dt, db) < dmin_o)
        wb = np.zeros_like(wt)
    else:
        wt = band & (dt < near) & (dt <= db) & (dt < dmin_o) & ((hy > 0.40) | arm)
        wb = band & (db < near) & (db < dt) & (db < dmin_o) & (hy < 0.66) & ~arm
        if KEEP.get(role) == 'bottoms':
            wt = band & (dt < near) & (dt < dmin_o) & ((hy > 0.40) | arm)
            wb = np.zeros_like(wt)
    # soft: a texel's weight falls off near the limit (shade at the fold's bottom, a print's edge)
    def soft(w, d):
        return np.where(w, np.clip((near - d) / 6.0, 0.0, 1.0), 0.0)
    gt, gb = soft(wt, np.minimum(dt, db) if one_piece else dt), soft(wb, db)
    # grow 2 texels past the islands' borders (the picture's mip levels and filtering read over them)
    def grow(g, k=2):
        out = g.copy()
        for _ in range(k):
            sh = [np.roll(out, s, a) for s in (-1, 1) for a in (0, 1)]
            o2 = np.max(sh, 0)
            out = np.where(cov, out, np.maximum(out, o2))
        return out
    # a garment found on under 60 % of its own region is a print or a pattern (plaid, flowers): kept as it is
    keep = KEEP.get(role, '')
    if keep in ('all', 'top') or gt[torso].mean() < 0.6: gt[:] = 0.0
    if keep in ('all', 'bottoms') or (not one_piece and gb[legs].mean() < 0.6): gb[:] = 0.0
    gt, gb = grow(gt), grow(gb)
    lum = rgb.mean(-1) / 255.0
    tl = float((lum * gt).sum() / max(gt.sum(), 1.0))
    bl = float((lum * gb).sum() / max(gb.sum(), 1.0)) if gb.sum() > 0 else tl
    m = np.zeros((N, N, 3), np.uint8)      # (RGB: an RGBA with alpha 0 is premultiplied away when resized)
    m[..., 1] = np.clip(gt * 255, 0, 255)
    m[..., 2] = np.clip(gb * 255, 0, 255)
    mi = Image.fromarray(m, 'RGB').resize((OUTN, OUTN), Image.BILINEAR)
    mi.save(os.path.join(OUT, id_ + '_clothes.png'))
    # the look: the picture, the garments tinted over it
    a = rgb.copy()
    a = a * (1 - 0.6 * gt[..., None]) + np.array([40, 230, 60]) * 0.6 * gt[..., None]
    a = a * (1 - 0.6 * gb[..., None]) + np.array([40, 90, 255]) * 0.6 * gb[..., None]
    look = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((256, 256))
    pic = img.resize((256, 256))
    info = {'role': role, 'top_lum': round(tl, 4), 'bot_lum': round(bl, 4), 'top_share': round(float(gt.mean()), 4),
            'bot_share': round(float(gb.mean()), 4), 'one_piece': one_piece, 'uniform': role in UNIFORM, 'kept': keep,
            'formal': role in FORMAL}
    return info, pic, look


def main():
    os.makedirs(OUT, exist_ok=True)
    roles = json.load(open(ROLES))
    ids = sorted(k for k in roles if os.path.exists(os.path.join(SRC, k, 'rigged_meshy_mixamo.glb')))
    meta = {}
    tiles = []
    for id_ in ids:
        info, pic, look = one(id_, roles[id_]['role'])
        meta[id_] = info
        tiles.append((id_, info, pic, look))
        print('CLOTHES %s %-22s top %.2f %s bottoms %.2f%s%s' % (id_, info['role'], info['top_share'], ' (one piece)' if info['one_piece'] else '',
              info['bot_share'], '  uniform: kept' if info['uniform'] else '', '  LITTLE' if info['top_share'] + info['bot_share'] < 0.08 else ''))
    json.dump(meta, open(os.path.join(OUT, 'clothes.json'), 'w'), indent=1, sort_keys=True)
    cols = 6
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * 520, rows * 280), (30, 30, 30))
    d = ImageDraw.Draw(sheet)
    for k, (id_, info, pic, look) in enumerate(tiles):
        x, y = (k % cols) * 520, (k // cols) * 280
        sheet.paste(pic, (x, y + 20)); sheet.paste(look, (x + 258, y + 20))
        d.text((x + 4, y + 3), '%s %s%s' % (id_, info['role'], ' (uniform)' if info['uniform'] else ''), fill=(255, 255, 255))
    sheet.save(os.path.join(ROOT, 'reports', 'crowd_behaviour', 'clothes_sheet.png'))
    print('CLOTHES %d bodies -> %s' % (len(ids), os.path.relpath(OUT, ROOT)))


if __name__ == '__main__':
    main()
