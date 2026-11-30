"""SOLID CROWNS (30 Nov 2026; docs/TREE_ARTIST_BRIEF.md rule 1, reports/TREE CROWNS.md).

For each broadleaf / pine tree of the kit, from its own near and mid model, a crown model with two parts:
  surface 0  the leaf cards that make the outside of the crown (the same cards, texture and normals as the kit's,
             fewer of them: cards hidden inside the solid crown, and cards that add least to any view, are left out);
  surface 1  OPAQUE: the trunk and branches (moved out of the cut-out surface: their texels are all opaque) and the
             solid inner crown: a closed, lumpy volume made from where that tree's leaves really are (its own
             shape, so every variant keeps its own outline), normals pointing out of the crown. Its vertex colour
             alpha is 0 (bark keeps 1): the runtime shader (rt_foliage, RT_CROWN) draws it in the tree's own leaf
             texture, projected (triplanar, in the tree's rest space, so it does not swim in the wind), with the
             gaps of the leaf texture as darker depth, and the vertex colour as occlusion (darker inside / below).
Nothing of the kit's models changes: the crowns are new files in assets/coronado_kit/foliage/crowns/
(<base>_crown_near.glb, <base>_crown_mid.glb). The bake uses them only with --crowns (bake_runtime.gd).
   python3 -I tools/city/foliage/make_crowns.py [names...] [--report]
"""
import sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crowns_lib as L

OUT = os.path.join(L.FOL, 'crowns')
# the trees that get a solid crown. Palms are left as they are (fronds are cards by nature, the brief; ~100 m2 of
# card each against 1,000-1,900 m2 for a broadleaf crown). The Norfolk pines too: their crown is tiers of branches
# with open gaps between them, which a solid core would fill (and one piece places them).
TREES = ['tree_coral_a', 'tree_coral_b', 'tree_eucalyptus_a', 'tree_eucalyptus_b', 'tree_ficus_a', 'tree_ficus_b',
         'tree_jacaranda_a', 'tree_jacaranda_b', 'tree_magnolia_a', 'tree_magnolia_b']
# (30 Nov) the Torrey pines were tried and left out: their crown is a few open clumps on bare branches, and a solid
# crown filled them into one blob (pictures: review/tree_crowns); they were cheap already (70 cards, 8 layers).
# `python3 -I tools/city/foliage/make_crowns.py tree_torrey_pine_a` still makes one (SPECIES below), for a look.

# per species: how far out the solid crown reaches (the share of the tree's leaves inside it, per direction), how many
# cut-out layers may stand in front of it on average (the thinning stops there), and the worst silhouette change
# allowed in any view (intersection over union against the kit model).
DEFAULT = {'core_q': 0.5, 'top_q': 0.58, 'rim_px': 4, 'under_q': 0.36, 'lift': 0.16, 'lumps': 0.12, 'target_layers': 2.4, 'min_iou': 0.965, 'subdiv': 2, 'smooth': 1, 'max_drop': 0.7}
SPECIES = {
    'tree_torrey_pine': {'core_q': 0.45, 'target_layers': 1.4, 'subdiv': 2, 'max_drop': 0.45},
    'tree_eucalyptus': {'core_q': 0.5},
}


def icosphere(n):
    t = (1.0 + 5 ** 0.5) / 2.0
    V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    V = [np.array(v, float) / np.linalg.norm(v) for v in V]
    for _ in range(n):
        mid = {}; F2 = []

        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                v = V[a] + V[b]; V.append(v / np.linalg.norm(v)); mid[k] = len(V) - 1
            return mid[k]
        for a, b, c in F:
            ab, bc, ca = m(a, b), m(b, c), m(c, a)
            F2 += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        F = F2
    return np.array(V), np.array(F, np.int64)


def split_parts(m):
    """triangles of bark (opaque texels: trunk, branches) and of cards (cut-out), by connected piece"""
    tri = m['idx'].reshape(-1, 3)
    comp = L.components(m['idx'], len(m['P']))
    rgba = L.atlas_rgba(m['images'][0])
    h, w = rgba.shape[:2]
    bark = np.zeros(len(tri), bool)
    for c in range(comp.max() + 1):
        sel = np.where(comp == c)[0]
        # sample the piece's texels at its triangles' corners and centres
        uv = np.concatenate([m['UV'][tri[sel]].reshape(-1, 2), m['UV'][tri[sel]].mean(1)])
        a = rgba[np.clip((uv[:, 1] * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * w).astype(int), 0, w - 1), 3]
        if len(sel) > 4 and a.min() >= 0.5: bark[sel] = True
    return tri, comp, bark


def leaf_points(m, tri, comp, card_mask, density=60.0, seed=1):
    """points on the cards where the texture really has leaves (alpha >= 0.5), and the card each lies on"""
    rng = np.random.default_rng(seed)
    rgba = L.atlas_rgba(m['images'][0]); h, w = rgba.shape[:2]
    area = L.tri_areas(m['P'], tri)
    pts = []; cid = []; col = []
    for ti in np.where(card_mask)[0]:
        k = max(4, int(area[ti] * density))
        r = rng.random((k, 2)); flip = r.sum(1) > 1; r[flip] = 1 - r[flip]
        l = np.column_stack([1 - r.sum(1), r])
        p = l @ m['P'][tri[ti]]; uv = l @ m['UV'][tri[ti]]
        tx = np.clip((uv[:, 0] * w).astype(int), 0, w - 1); ty = np.clip((uv[:, 1] * h).astype(int), 0, h - 1)
        ok = rgba[ty, tx, 3] >= 0.5
        pts.append(p[ok]); cid.append(np.full(ok.sum(), comp[ti])); col.append(rgba[ty[ok], tx[ok], :3])
    return np.concatenate(pts), np.concatenate(cid), np.concatenate(col)


def neighbours(F, nv):
    nb = [set() for _ in range(nv)]
    for a, b, c in F:
        nb[a] |= {b, c}; nb[b] |= {a, c}; nb[c] |= {a, b}
    return [np.array(sorted(s)) for s in nb]


class Core:
    """the solid crown: a star-shaped volume round the crown's centre, in the crown's own ellipsoid frame"""

    def __init__(self, pts, cfg, seed):
        q = cfg['core_q']; subdiv = cfg['subdiv']; smooth = cfg['smooth']
        self.c = np.array([np.median(pts[:, 0]), (np.percentile(pts[:, 1], 5) + np.percentile(pts[:, 1], 95)) / 2.0, np.median(pts[:, 2])])
        d = pts - self.c
        self.s = np.array([np.percentile(np.abs(d[:, 0]), 90), np.percentile(np.abs(d[:, 1]), 90), np.percentile(np.abs(d[:, 2]), 90)]) + 1e-3
        self.s[0] = self.s[2] = max(self.s[0], self.s[2])           # round in plan: the crown's own lumps give the shape
        self.pts = pts
        self.q = q
        self.dirs, self.F = icosphere(subdiv)
        # the underside sits higher and closer in (from below one sees branches and the under-side leaves, and
        # the solid crown only deep in the shade): the share of leaves inside falls to under_q straight down
        down = np.clip(-self.dirs[:, 1], 0.0, 1.0); up = np.clip(self.dirs[:, 1], 0.0, 1.0)
        # ... and the upper half reaches further out (the top is seen from above only; the side outline stays cards)
        self.R = self._radii(self.dirs, q - (q - cfg['under_q']) * down + (cfg.get('top_q', q) - q) * up)
        nb = neighbours(self.F, len(self.dirs))
        for _ in range(smooth):
            self.R = 0.5 * self.R + 0.5 * np.array([self.R[n].mean() for n in nb])
        # and never lower than `lift` of the crown's height above its lowest leaves... (in ellipsoid units: y >= -1 + 2 lift)
        ymin = -1.0 + 2.0 * cfg['lift']
        lowy = self.dirs[:, 1] * self.R
        lim = (self.dirs[:, 1] < -1e-3) & (lowy < ymin)
        self.R[lim] = ymin / self.dirs[lim, 1]
        # lumps: a few soft bumps and dents of its own (leaf masses), so it never reads as a smooth ball
        rng = np.random.default_rng(seed)
        bumps = rng.normal(size=(14, 3)); bumps /= np.linalg.norm(bumps, axis=1)[:, None]
        amp = rng.uniform(-1.0, 1.0, 14) * cfg['lumps']
        self.R *= 1.0 + (np.exp(-(1.0 - self.dirs @ bumps.T) / 0.06) * amp).sum(1)

    def _radii(self, dirs, q):
        u = (self.pts - self.c) / self.s
        r = np.linalg.norm(u, axis=1); un = u / r[:, None]
        R = np.zeros(len(dirs))
        for i, v in enumerate(dirs):
            cs = un @ v
            for cmin in (0.94, 0.85, 0.7, 0.4):
                sel = cs > cmin
                if sel.sum() >= 30: break
            R[i] = np.quantile(r[sel], q[i] if np.ndim(q) else q) if sel.sum() >= 5 else 0.3
        return R

    def radius_at(self, p):
        """the solid crown's radius (ellipsoid units) in the direction of each point, and the point's own radius"""
        u = (p - self.c) / self.s
        r = np.linalg.norm(u, axis=1); un = u / np.maximum(r, 1e-6)[:, None]
        # nearest few directions, weighted (the mesh is a smooth enough star)
        cs = un @ self.dirs.T
        k = np.argsort(-cs, axis=1)[:, :3]
        wgt = np.take_along_axis(cs, k, 1) ** 8
        Rp = (self.R[k] * wgt).sum(1) / wgt.sum(1)
        return Rp, r

    def mesh(self, subdiv=None):
        dirs, F = (self.dirs, self.F) if subdiv is None else icosphere(subdiv)
        if subdiv is None:
            R = self.R
        else:      # a coarser solid crown (the mid tier): the same surface, sampled at fewer directions
            R, _ = self.radius_at(self.c + dirs * self.s)
        P = self.c + dirs * R[:, None] * self.s
        # normals: the surface's own, half bent towards the crown's ellipsoid normal (soft, one round mass)
        fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
        N = np.zeros_like(P)
        for i in range(3): np.add.at(N, F[:, i], fn)
        N /= np.linalg.norm(N, axis=1)[:, None]
        en = dirs / self.s; en /= np.linalg.norm(en, axis=1)[:, None]
        N = 0.5 * N + 0.5 * en; N /= np.linalg.norm(N, axis=1)[:, None]
        # outward winding (glTF: counter-clockwise front)
        if (np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]) * (P[F].mean(1) - self.c)).sum() < 0: F = F[:, ::-1]
        return P, N, F, dirs


def leaf_window(m, tri, bark):
    """the UV square (0.125 of the page) with the densest leaves of this tree's main leaf picture: the solid crown's
    texture. Searched in the upper three quarters of the picture (its foot has the twigs)."""
    rgba = L.atlas_rgba(m['images'][0]); h, w = rgba.shape[:2]
    area = L.tri_areas(m['P'], tri)
    # the main leaf picture: the cards' UV boxes, weighted by card area
    boxes = {}
    for ti in np.where(~bark)[0]:
        uv = m['UV'][tri[ti]]
        k = (round(uv[:, 0].min(), 2), round(uv[:, 1].min(), 2), round(uv[:, 0].max(), 2), round(uv[:, 1].max(), 2))
        boxes[k] = boxes.get(k, 0.0) + area[ti]
    # merge boxes of the same picture (cards cut from one cluster share most of a box)
    u0, v0, u1, v1 = max(boxes.items(), key=lambda kv: kv[1])[0]
    S = 0.125
    best = None
    a = rgba[..., 3]
    for uu in np.arange(u0, max(u0, u1 - S) + 1e-6, 1.0 / 64):
        for vv in np.arange(v0, max(v0, v0 + 0.75 * (v1 - v0) - S) + 1e-6, 1.0 / 64):
            x0, y0 = int(uu * w), int(vv * h)
            cov = a[y0:y0 + int(S * h), x0:x0 + int(S * w)].mean()
            if best is None or cov > best[0]: best = (cov, uu, vv)
    return best[1], best[2], best[0]


def thin_cards(m, tri, comp, bark, cand, core_P, core_F, cfg, res=0.1, log=None):
    """leave out the cards that add least to the tree's views (front-most leaf pixels, solid crown in front of the
    cards behind it), a few at a time, until the cut-out layers in front of the solid crown reach the target, the
    silhouette in some view would change by more than allowed, or max_drop of the cards are gone"""
    rgba = L.atlas_rgba(m['images'][0]); A = rgba[..., 3]
    cards = np.unique(comp[cand])
    keep = set(cards.tolist())
    tri_card = np.where(cand, comp, -1)
    views = [L.view_basis(*v) for v in L.VIEWS]
    allP = np.concatenate([m['P'], core_P])
    frames = []
    for vb in views:
        X = allP @ vb[1]; Y = allP @ vb[2]
        frames.append((X.min() - res, Y.min() - res, X.max() + res, Y.max() + res))
    # every view's card fragments once (the raster does not change, only which cards count)
    frag = []; shapes = []
    orig_cover = []
    for vb, bd in zip(views, frames):
        px, z, ok, tag, shape, _ = L.raster(m['P'], tri[cand], m['UV'], A, vb, res, bd, tri_tag=tri_card[cand])
        bpx, bz, _, _, _, _ = L.raster(m['P'], tri[bark], m['UV'], None, vb, res, bd) if bark.any() else (np.zeros(0, int), np.zeros(0), None, None, None, None)
        cpx, cz, _, _, _, _ = L.raster(core_P, core_F, np.zeros((len(core_P), 2)), None, vb, res, bd)
        n = shape[0] * shape[1]
        solid = np.full(n, np.inf); np.minimum.at(solid, cpx, cz)
        cov = np.zeros(n, bool); cov[px[ok]] = True; cov[bpx] = True
        orig_cover.append(cov)
        frag.append((px, z, ok, tag, n, solid, bpx, bz, cpx)); shapes.append(shape)

    covs = []

    def evaluate(keepset):
        kmask_cache = {}
        vis = {}
        layers = 0; sil = 0; ious = []; covs.clear()
        karr = np.array(sorted(keepset))
        for (px, z, ok, tag, n, solid, bpx, bz, cpx), cov0 in zip(frag, orig_cover):
            km = np.isin(tag, karr)
            front = km & (z < solid[px])
            layers += front.sum()
            # front-most passing card per pixel (its card gets the pixel), if in front of the solid crown and bark
            zb = np.full(n, np.inf); np.minimum.at(zb, bpx, bz)
            sel = km & ok & (z < np.minimum(solid[px], zb[px]))
            order = np.lexsort((z[sel], px[sel]))
            ps = px[sel][order]; ts = tag[sel][order]
            first = np.ones(len(ps), bool); first[1:] = ps[1:] != ps[:-1]
            for t, c in zip(*np.unique(ts[first], return_counts=True)): vis[t] = vis.get(t, 0) + c
            cov = np.zeros(n, bool); cov[px[km & ok]] = True; cov[bpx] = True; cov[cpx] = True
            sil += cov.sum(); covs.append(cov)
            ious.append((cov & cov0).sum() / max((cov | cov0).sum(), 1))
        return layers / max(sil, 1), vis, min(ious)

    lay, vis, iou = evaluate(keep)
    if log is not None: log.append('  silhouette with the solid crown, all cards, against the kit model: IoU %.3f (gaps filled)' % iou)
    # the silhouette is judged against the start (all cards and the solid crown): the solid crown itself fills
    # see-through gaps inside the crown (counted apart in crown_stats.py)
    orig_cover[:] = [c.copy() for c in covs]
    lay, vis, iou = evaluate(keep)
    # the solid crown's rim must never meet the sky: every card that is the front-most leaf over the solid crown
    # within `rim` pixels of the sky (in any view, all cards kept) stays, so the crown's edge is always leaves
    protect = set()
    for (px, z, ok, tag, n, solid, bpx, bz, cpx), cov, shape in zip(frag, covs, shapes):
        sky = ~cov.reshape(shape)
        near = sky.copy()
        for _ in range(cfg.get('rim_px', 4)):
            near = near | np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
        rimpx = near.reshape(-1) & np.isfinite(solid)
        sel = ok & (z < solid[px]) & rimpx[px]
        protect |= set(np.unique(tag[sel]).tolist())
    if log is not None: log.append('  cards over the solid crown\'s rim (kept): %d' % len(protect))
    if log is not None: log.append('  start: %d cards, cut-out layers in front of the solid crown %.2f, silhouette IoU %.3f' % (len(keep), lay, iou))
    n0 = len(keep)
    while lay > cfg['target_layers'] and len(keep) > n0 * (1 - cfg['max_drop']):
        ranked = sorted(keep - protect, key=lambda t: vis.get(t, 0))
        if not ranked: break
        step = max(1, int(len(keep) * 0.06))
        trial = keep - set(ranked[:step])
        l2, v2, i2 = evaluate(trial)
        if i2 < cfg['min_iou']:
            if step == 1: break
            # smaller steps near the limit
            trial = keep - set(ranked[:max(1, step // 4)])
            l2, v2, i2 = evaluate(trial)
            if i2 < cfg['min_iou']: break
        keep, lay, vis, iou = trial, l2, v2, i2
    if log is not None: log.append('  end: %d cards (%.0f %% left out), cut-out layers %.2f, silhouette IoU %.3f' % (len(keep), 100.0 * (1 - len(keep) / n0), lay, iou))
    return keep


def tangents_for(N):
    t = np.cross(N, np.array([0.0, 1.0, 0.0]))
    bad = np.linalg.norm(t, axis=1) < 1e-3
    t[bad] = np.cross(N[bad], np.array([1.0, 0.0, 0.0]))
    t /= np.linalg.norm(t, axis=1)[:, None]
    return np.column_stack([t, np.ones(len(t))])


def core_colour(core, P, dirs, seed):
    """occlusion and a little variety for the solid crown's corners: darker low in the crown and on its underside,
    lighter at the top; colour alpha 0 = the solid crown (the shader's switch)"""
    rng = np.random.default_rng(seed)
    hy = (P[:, 1] - (core.c[1] - core.s[1])) / (2.0 * core.s[1])           # 0 at the crown's foot, 1 at its top
    up = dirs[:, 1]
    ao = 0.46 + 0.26 * np.clip(hy, 0, 1) + 0.12 * np.clip(up, 0, 1) - 0.18 * np.clip(-up, 0, 1)
    ao = np.clip(ao * (1.0 + rng.normal(0, 0.05, len(P))), 0.3, 1.0)
    return np.column_stack([ao, ao, ao, np.zeros(len(P))])


def build(base, report):
    sp = next((v for k, v in SPECIES.items() if base.startswith(k)), {})
    cfg = dict(DEFAULT) | sp
    near = L.read_model(os.path.join(L.FOL, '%s_normal_near.glb' % base))
    tri, comp, bark = split_parts(near)
    pts, pcid, pcol = leaf_points(near, tri, comp, ~bark)
    core = Core(pts, cfg, sum(map(ord, base)))
    cP, cN, cF, cdirs = core.mesh()
    log = ['%s near: %d triangles (%d bark), %d cards, %d leaf samples' % (base, len(tri), bark.sum(), len(np.unique(comp[~bark])), len(pts))]
    # 1. cards that lie (nearly) all inside the solid crown are never seen
    Rp, r = core.radius_at(pts)
    inside = r < Rp * 0.97
    frac = np.bincount(pcid, weights=inside, minlength=comp.max() + 1) / np.maximum(np.bincount(pcid, minlength=comp.max() + 1), 1)
    hidden = {c for c in np.unique(comp[~bark]) if frac[c] >= 0.9}
    log.append('  cards inside the solid crown: %d' % len(hidden))
    keep_tri = ~bark & ~np.isin(comp, list(hidden))
    # 2. thinning by what each card adds to the views
    keep = thin_cards(near, tri, comp, bark, keep_tri, cP, cF, cfg, log=log)
    card_tri = ~bark & np.isin(comp, list(keep))
    win = leaf_window(near, tri, bark)
    log.append('  solid crown: %d triangles, texture square at (%.3f, %.3f), %.0f %% leaf' % (len(cF), win[0], win[1], 100 * win[2]))
    _write(base, 'near', near, tri, card_tri, bark, core, cP, cN, cF, cdirs, win)
    # mid: the kit's mid model's cards, those inside the (coarser) solid crown left out; its bark to the solid part
    midp = os.path.join(L.FOL, '%s_normal_mid.glb' % base)
    if os.path.exists(midp):
        mid = L.read_model(midp)
        mtri, mcomp, mbark = split_parts(mid)
        mP, mN, mF, mdirs = core.mesh(max(cfg['subdiv'] - 1, 1))
        mpts, mpcid, _ = leaf_points(mid, mtri, mcomp, ~mbark)
        Rm, rm = core.radius_at(mpts)
        mins = rm < Rm * 0.97
        mfrac = np.bincount(mpcid, weights=mins, minlength=mcomp.max() + 1) / np.maximum(np.bincount(mpcid, minlength=mcomp.max() + 1), 1)
        mhidden = {c for c in np.unique(mcomp[~mbark]) if mfrac[c] >= 0.85}
        mcard = ~mbark & ~np.isin(mcomp, list(mhidden))
        log.append('  mid: %d triangles, %d cards, %d inside the solid crown left out, solid crown %d triangles' % (len(mtri), len(np.unique(mcomp[~mbark])), len(mhidden), len(mF)))
        _write(base, 'mid', mid, mtri, mcard, mbark, core, mP, mN, mF, mdirs, win)
    if report: print('\n'.join(log), flush=True)
    return log


def _write(base, tier, m, tri, card_tri, bark, core, cP, cN, cF, cdirs, win):
    # surface 0: the cards (the kit's own vertices, unused ones dropped)
    def sub(sel):
        t = tri[sel]; vs, inv = np.unique(t.reshape(-1), return_inverse=True)
        return vs, inv.reshape(-1, 3)
    vs, t0 = sub(card_tri)
    T = m['T'] if m['T'] is not None else tangents_for(m['N'])
    C = m['C'] if m['C'] is not None else np.ones((len(m['P']), 4))
    s0 = {'P': m['P'][vs], 'N': m['N'][vs], 'UV': m['UV'][vs], 'T': T[vs], 'C': C[vs], 'idx': t0, 'material': m['material'], 'images': m['images']}
    # surface 1: bark (colour alpha 1) + the solid crown (colour alpha 0, UV = the corner of its texture square)
    bv, t1 = sub(bark)
    bc = C[bv].copy(); bc[:, 3] = 1.0
    cc = core_colour(core, cP, cdirs, sum(map(ord, base)))
    P1 = np.concatenate([m['P'][bv], cP]); N1 = np.concatenate([m['N'][bv], cN])
    UV1 = np.concatenate([m['UV'][bv], np.tile([win[0], win[1]], (len(cP), 1))])
    T1 = np.concatenate([T[bv], tangents_for(cN)]); C1 = np.concatenate([bc, cc])
    I1 = np.concatenate([t1, cF + len(bv)])
    mat = json.loads(json.dumps(m['material']))
    mat['name'] = mat['name'].replace('_cutout', '') + '_crown_solid'
    mat['alphaMode'] = 'OPAQUE'; mat.pop('alphaCutoff', None)
    s1 = {'P': P1, 'N': N1, 'UV': UV1, 'T': T1, 'C': C1, 'idx': I1, 'material': mat, 'images': m['images']}
    os.makedirs(OUT, exist_ok=True)
    # the images' paths from the crowns folder
    for s in (s0, s1): s['images'] = ['../' + u for u in s['images']]
    L.write_model(os.path.join(OUT, '%s_crown_%s.glb' % (base, tier)), '%s_crown_%s' % (base, tier), [s0, s1])


def main():
    names = [a for a in sys.argv[1:] if not a.startswith('--')] or TREES
    logs = []
    for b in names: logs += build(b, True)
    open(os.path.join(OUT, 'make_crowns.log'), 'w').write('\n'.join(logs) + '\n')


if __name__ == '__main__':
    main()
