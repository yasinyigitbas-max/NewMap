"""Per tree: cut-out cards, card area, triangles and the shaded layers (overdraw estimate), before and after.
   python3 -I tools/city/foliage/crown_stats.py [--res=0.05] [--md=reports/tree_crowns_stats.md] [names...]
   ... --maps=DIR   pictures of the cut-out layers per pixel (side, side 90, from below), before over after
Names are kit bases (tree_coral_a); default: every tree and palm that has a crown model.

How the layers are counted (crowns_lib.raster, orthographic views: 8 sides, 2 from above at 35 deg, 2 from below):
- every fragment of a cut-out triangle is shaded, whether its texel passes the alpha test or not (the shader must run
  to know; a shader that can discard also turns off the GPU's hidden-surface removal for it);
- with a solid crown drawn first (its material's render_priority is higher), a card fragment BEHIND the solid
  crown is rejected by the depth test before shading; the solid crown itself shades one layer (opaque: Mali's
  forward pixel kill / Adreno's LRZ keep only the front one);
- "layers" = shaded fragments / pixels the tree covers (its silhouette), averaged over the views.
This is an estimate of the pixel work, not a GPU measurement: the phone census (hide_plants / plants_opaque) is.
"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crowns_lib as L

CROWNS = os.path.join(L.FOL, 'crowns')


def model_parts(path):
    """[(P, tri, UV, alpha image or None (solid), is_card per triangle)] for each primitive"""
    import struct
    js, bin_ = L.glb_load(path)
    out = []
    for pr in js['meshes'][0]['primitives']:
        at = pr['attributes']
        P = L._acc(js, bin_, at['POSITION']); UV = L._acc(js, bin_, at['TEXCOORD_0']); idx = L._acc(js, bin_, pr['indices']).astype(np.int64)
        C = L._acc(js, bin_, at['COLOR_0']) if 'COLOR_0' in at else None
        mat = js['materials'][pr['material']]
        uri = js['images'][js['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['uri']
        base = os.path.dirname(path)
        img = np.asarray(__import__('PIL.Image', fromlist=['Image']).open(os.path.normpath(os.path.join(base, uri))).convert('RGBA')).astype(np.float32)[..., 3] / 255.0
        cut = mat.get('alphaMode') == 'MASK'
        tri = idx.reshape(-1, 3)
        out.append({'P': P, 'tri': tri, 'UV': UV, 'alpha': img if cut else None, 'cut': cut, 'C': C})
    return out


def card_stats(parts):
    """cards (connected pieces of a cut-out surface whose texels are not all opaque), card area, triangles"""
    n_cards = 0; area = 0.0; tris = 0; cut_tris = 0; solid_tris = 0
    for p in parts:
        tris += len(p['tri'])
        if not p['cut']:
            solid_tris += len(p['tri']); continue
        cut_tris += len(p['tri'])
        comp = L.components(p['tri'].reshape(-1), len(p['P']))
        a = L.tri_areas(p['P'], p['tri'])
        for c in range(comp.max() + 1):
            m = comp == c
            # a card: a piece whose texels are not all opaque (bark tubes are)
            uvc = (p['UV'][p['tri'][m]].mean(1))
            h, w = p['alpha'].shape
            al = p['alpha'][np.clip((uvc[:, 1] * h).astype(int), 0, h - 1), np.clip((uvc[:, 0] * w).astype(int), 0, w - 1)]
            if m.sum() <= 4 or al.min() < 0.5:
                n_cards += 1; area += a[m].sum()
    return {'tris': tris, 'cut_tris': cut_tris, 'solid_tris': solid_tris, 'cards': n_cards, 'card_m2': area}


def layer_stats(parts, res=0.05, views=L.VIEWS):
    allP = np.concatenate([p['P'] for p in parts])
    rows = []
    for v in views:
        vb = L.view_basis(*v)
        X = allP @ vb[1]; Y = allP @ vb[2]
        bounds = (X.min() - res, Y.min() - res, X.max() + res, Y.max() + res)
        cover = None; solid_front = None; frags = []
        for p in parts:
            px, z, ok, tag, shape, _ = L.raster(p['P'], p['tri'], p['UV'], p['alpha'], vb, res, bounds)
            n = shape[0] * shape[1]
            if cover is None:
                cover = np.zeros(n, bool); solid_front = np.full(n, np.inf)
            cover[px[ok]] = True
            if p['cut']:
                frags.append((px, z))
            else:
                np.minimum.at(solid_front, px, z)
        solid_px = np.isfinite(solid_front)
        cut_all = sum(len(f[0]) for f in frags)
        cut_front = sum(int((z < solid_front[px]).sum()) for px, z in frags)
        sil = int(cover.sum())
        cut_px = np.zeros(len(cover), bool)
        for px, z in frags: cut_px[px[z < solid_front[px]]] = True
        layer = np.zeros(len(cover), np.int32)
        for px, z in frags: np.add.at(layer, px[z < solid_front[px]], 1)
        rows.append({'layer': layer, 'solid': solid_px, 'sil_px': sil, 'cut_frags': cut_front, 'cut_frags_unsorted': cut_all, 'solid_px': int(solid_px.sum()),
                     'cut_px': int(cut_px.sum()), 'cover': cover, 'shape': shape})
    sil = sum(r['sil_px'] for r in rows)
    return {
        'layers': (sum(r['cut_frags'] + r['solid_px'] for r in rows)) / max(sil, 1),
        'cut_layers': sum(r['cut_frags'] for r in rows) / max(sil, 1),
        'cut_layers_unsorted': sum(r['cut_frags_unsorted'] for r in rows) / max(sil, 1),
        'cut_share': sum(r['cut_px'] for r in rows) / max(sil, 1),
        'sil_m2': sil * res * res / len(rows),
        'rows': rows,
    }


def outline(cover, shape, k=3):
    """the tree's outline in a view: its coverage closed over k pixels (15 cm) and with its inner holes filled"""
    g = cover.reshape(shape)
    d = g.copy()
    for _ in range(k):
        d = d | np.roll(d, 1, 0) | np.roll(d, -1, 0) | np.roll(d, 1, 1) | np.roll(d, -1, 1)
    e = d.copy()
    for _ in range(k):
        e = e & np.roll(e, 1, 0) & np.roll(e, -1, 0) & np.roll(e, 1, 1) & np.roll(e, -1, 1)
    # outside: flood from the border through what is not covered
    from collections import deque
    H, W = shape; out = np.zeros(shape, bool); q = deque()
    for y in range(H):
        for x in (0, W - 1):
            if not e[y, x] and not out[y, x]: out[y, x] = True; q.append((y, x))
    for x in range(W):
        for y in (0, H - 1):
            if not e[y, x] and not out[y, x]: out[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= yy < H and 0 <= xx < W and not out[yy, xx] and not e[yy, xx]:
                out[yy, xx] = True; q.append((yy, xx))
    return (~out).reshape(-1)


def silhouette_match(a, b):
    """per view: (outline IoU, share of the outline's see-through pixels the after-model covers)"""
    r = []
    for ra, rb in zip(a['rows'], b['rows']):
        oa = outline(ra['cover'], ra['shape']); ob = outline(rb['cover'], rb['shape'])
        iou = float((oa & ob).sum()) / max(float((oa | ob).sum()), 1.0)
        holes = oa & ~ra['cover']
        filled = float((holes & rb['cover']).sum()) / max(float(holes.sum()), 1.0)
        r.append((iou, filled, float(holes.sum()) / max(float(oa.sum()), 1.0)))
    return r


def compare(base, res=0.05):
    tiers = []
    for tier in ('near', 'mid'):
        src = os.path.join(L.FOL, '%s_normal_%s.glb' % (base, tier))
        dst = os.path.join(CROWNS, '%s_crown_%s.glb' % (base, tier))
        if not (os.path.exists(src) and os.path.exists(dst)): continue
        pa = model_parts(src); pb = model_parts(dst)
        # a common frame per view so the two coverages can be compared pixel for pixel
        allP = np.concatenate([p['P'] for p in pa + pb])
        ca = card_stats(pa); cb = card_stats(pb)
        la = layer_stats_common(pa, allP, res); lb = layer_stats_common(pb, allP, res)
        iou = silhouette_match(la, lb)
        tiers.append((tier, ca, cb, la, lb, iou))
    return tiers


def layer_stats_common(parts, allP, res):
    # same as layer_stats, but the frame comes from allP (both models), so silhouettes line up
    saved = [p['P'] for p in parts]
    dummy = {'P': allP, 'tri': np.zeros((0, 3), np.int64), 'UV': np.zeros((len(allP), 2)), 'alpha': None, 'cut': True}
    return layer_stats(parts + [dummy], res)


RAMP = [(0, 0, 0), (40, 90, 200), (40, 170, 220), (60, 200, 120), (170, 220, 60), (250, 210, 40), (250, 140, 30), (230, 60, 30), (200, 20, 90), (150, 0, 150), (70, 0, 70)]


def layer_map(rows, view_i, title):
    """a picture of one view: per pixel the cut-out layers shaded (colour ramp 1, 2, .. 10+), the solid crown and
    bark grey where nothing cut-out is in front of them, the tree's leaves' outline as is"""
    from PIL import Image, ImageDraw
    r = rows[view_i]; H, W = r['shape']
    lay = np.minimum(r['layer'], 10).reshape(H, W)
    img = np.zeros((H, W, 3), np.uint8) + np.array([235, 235, 228], np.uint8)
    ramp = np.array(RAMP, np.uint8)
    m = lay > 0
    img[m] = ramp[lay[m]]
    sol = r['solid'].reshape(H, W) & ~m
    img[sol] = (120, 120, 120)
    im = Image.fromarray(img[::-1])          # y up
    d = ImageDraw.Draw(im); d.text((4, 4), title, fill=(0, 0, 0))
    return im


def legend(w):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (w, 22), (255, 255, 255)); d = ImageDraw.Draw(im)
    x = 4
    for i in range(1, 11):
        d.rectangle([x, 4, x + 18, 18], fill=RAMP[i]); d.text((x + 5, 5), str(i) if i < 10 else '10+', fill=(0, 0, 0)); x += 24
    d.rectangle([x + 6, 4, x + 24, 18], fill=(120, 120, 120)); d.text((x + 28, 5), 'opaque (solid crown, bark): 1 layer', fill=(0, 0, 0))
    x += 250
    d.text((x, 5), 'cut-out layers shaded per pixel (all shaded: alpha test or not)', fill=(0, 0, 0))
    return im


def maps(names, outdir, res=0.05):
    from PIL import Image
    os.makedirs(outdir, exist_ok=True)
    for b in names:
        src = os.path.join(L.FOL, '%s_normal_near.glb' % b); dst = os.path.join(CROWNS, '%s_crown_near.glb' % b)
        pa = model_parts(src); pb = model_parts(dst)
        allP = np.concatenate([p['P'] for p in pa + pb])
        la = layer_stats_common(pa, allP, res); lb = layer_stats_common(pb, allP, res)
        tiles = []
        for vi in (0, 2, 10):
            tiles.append((layer_map(la['rows'], vi, 'before: ' + L.VIEW_NAMES[vi]), layer_map(lb['rows'], vi, 'after: ' + L.VIEW_NAMES[vi])))
        w = sum(max(a.size[0], c.size[0]) for a, c in tiles) + 10 * len(tiles); h = max(a.size[1] for a, c in tiles) * 2 + 10
        sheet = Image.new('RGB', (max(w, 900), h + 22), (255, 255, 255)); x = 0
        for a, c in tiles:
            sheet.paste(a, (x, 0)); sheet.paste(c, (x, a.size[1] + 10)); x += max(a.size[0], c.size[0]) + 10
        sheet.paste(legend(sheet.size[0]), (0, h))
        sheet.save(os.path.join(outdir, '%s_layers.png' % b))
        print('layers map', b, flush=True)


def main():
    res = 0.05; md = None; names = []; mapdir = None
    for a in sys.argv[1:]:
        if a.startswith('--res='): res = float(a[6:])
        elif a.startswith('--md='): md = a[5:]
        elif a.startswith('--maps='): mapdir = a[7:]
        else: names.append(a)
    if not names:
        names = sorted({f.split('_crown_')[0] for f in os.listdir(CROWNS) if f.endswith('.glb')}) if os.path.isdir(CROWNS) else []
    lines = ['| Tree | tier | triangles before / after (cut-out + solid) | cut-out cards | cut-out card area m2 | outline m2 (avg view) | shaded layers | of them cut-out | outline kept (IoU mean / worst view) | see-through gaps: share of outline before / of them filled after |',
             '|---|---|---|---|---|---|---|---|---|---|']
    if mapdir:
        maps(names, mapdir, res); return
    js = {}
    for b in names:
        for tier, ca, cb, la, lb, iou in compare(b, res):
            io = [x[0] for x in iou]; fl = [x[1] for x in iou]; hs = [x[2] for x in iou]
            lines.append('| %s | %s | %d / %d (%d + %d) | %d -> %d | %.0f -> %.0f | %.0f | %.1f -> %.1f | %.1f -> %.1f | %.2f / %.2f | %.0f %% / %.0f %% |' % (
                b, tier, ca['tris'], cb['tris'], cb['cut_tris'], cb['solid_tris'], ca['cards'], cb['cards'], ca['card_m2'], cb['card_m2'],
                la['sil_m2'], la['layers'], lb['layers'], la['cut_layers'], lb['cut_layers'], float(np.mean(io)), float(np.min(io)), 100 * np.mean(hs), 100 * np.mean(fl)))
            js['%s_%s' % (b, tier)] = {'before': {k: v for k, v in ca.items()} | {'layers': la['layers'], 'cut_layers': la['cut_layers']},
                                        'after': {k: v for k, v in cb.items()} | {'layers': lb['layers'], 'cut_layers': lb['cut_layers'], 'cut_layers_unsorted': lb['cut_layers_unsorted']},
                                        'outline_iou_mean': float(np.mean(io)), 'outline_iou_min': float(np.min(io)), 'worst_view': L.VIEW_NAMES[int(np.argmin(io))],
                                        'gaps_share_before': float(np.mean(hs)), 'gaps_filled_after': float(np.mean(fl))}
            print(lines[-1], flush=True)
    if md:
        open(md, 'w').write('\n'.join(lines) + '\n')
        open(md.rsplit('.', 1)[0] + '.json', 'w').write(json.dumps(js, indent=1))


if __name__ == '__main__':
    main()
