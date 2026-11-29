"""cut_doors.py <dump_prefix> <out_dir> <car>: cut an old car's front doors out of its body mesh, for real.

Reads the body mesh dumped by mesh_dump.gd (Godot frame: metres, Y up, front +Z, left +X). For each side, every
triangle of that side's outer skin is clipped exactly against the door's outline (a convex polygon drawn in the side
view, z forward / y up, from the panel gaps in the car's own AO map): the part inside becomes the door, the rest stays
on the body. Every new vertex takes its position, normal, tangent and both UV sets from the edge it was cut on, so the
paint, the gap lines and the car maps carry on across the cut. Then:
  - the door gets a thickness (an inner card 5 cm in, wound the other way) and an edge strip all round;
  - the body gets a jamb all round the opening (6 cm deep), so an open door shows a frame, not a paper edge;
  - the door is moved into its hinge's frame (hinge = its front edge, vertical axis): the game turns it about its origin.
New faces (card, strip, jamb) take one dark trim texel of the car's own trim sheet (a B-pillar texel) and its UV2.
Writes <car>_body, <car>_door_l, <car>_door_r (mesh_dump format) and <car>_doors.json (hinges, outlines, cabin box)."""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import meshio
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

# ------------------------------------------------------------------ per car: the door outline and the cabin box
CARS = {
    'sakura_trimsheet': dict(   # (the old trimmed Sakura of 27 Nov morning; the rebuilt one uses doors_zh.json)
        # left front door, side view (z, y), convex, front edge first; the right door is its mirror
        door=[(0.71, 0.35), (0.71, 0.99), (0.66, 1.02), (0.18, 1.29), (-0.294, 1.34), (-0.224, 0.97), (-0.224, 0.35)],
        skin_x=0.50,        # a triangle belongs to a side's skin when its centre is further out than this
        hinge_z=0.71,
        card=0.05, jamb=0.06,
        dark=(-0.33, 1.15),  # (z, y) of a black B-pillar texel: the new faces take its UVs
        cabin=dict(lo=(-0.74, 0.34, -1.10), hi=(0.74, 1.20, 0.25)),   # the parallax cabin box (Godot frame)
        # the cabin seen through an open door: this side profile (z, y), from under the dash, along the windscreen, to the
        # back of the rear seat, extruded across the cabin's width (it fills the opening right to the hinge)
        hull=[(0.70, 0.34), (0.70, 0.96), (0.20, 1.22), (-1.10, 1.22), (-1.10, 0.34)], hull_x=0.74,
    ),
}

P = 0; NRM = 3; TAN = 6; UV = 10; UV2 = 12
LINER = 0.006   # (29 Nov) the pillars' and roof rails' inner lining, this far in from the skin (m)
FRAME = 0.02    # (29 Nov) the window frame's inner face, this far in from its skin (m)
SAIL = 0.01     # (29 Nov) the card's, the edge strip's and the jamb's depth in the corner ahead of the window (m)


def side_dot(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def clip_half(poly, a, b, keep_left):
    """Sutherland-Hodgman against the line a->b in the (z, y) plane; poly = list of full vertex rows"""
    out = []
    n = len(poly)
    if n == 0:
        return out
    def ins(v):
        s = side_dot(a, b, (v[2], v[1]))
        return s >= 0 if keep_left else s <= 0
    for i in range(n):
        cur, nxt = poly[i], poly[(i + 1) % n]
        ci, ni = ins(cur), ins(nxt)
        if ci:
            out.append(cur)
        if ci != ni:
            sc = side_dot(a, b, (cur[2], cur[1]))
            sn = side_dot(a, b, (nxt[2], nxt[1]))
            t = sc / (sc - sn) if sc != sn else 0.0
            v = cur + (nxt - cur) * t
            for o, k in ((NRM, 3), (TAN, 3)):
                l = np.linalg.norm(v[o:o + k])
                if l > 1e-9:
                    v[o:o + k] /= l
            out.append(v)
    return out


def fan(poly):
    return [(poly[0], poly[i], poly[i + 1]) for i in range(1, len(poly) - 1)]


def main(dump, out_dir, car):
    if car in CARS:
        C = CARS[car]
    else:   # the Zhabotinsky cars: one entry each in doors_zh.json (outline, hinge, cabin box), their own colour map
        allc = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'doors_zh.json')))
        C = dict(allc[car])
        if 'like' in C:      # the same body as another car: its outline, moved by the difference of the front hubs
            base = C.pop('like')
            hub = lambda cid: max(w['center'][2] for w in json.load(open(os.path.join(os.path.dirname(dump), cid + '_info.json')))['wheels'])
            dz = hub(car) - hub(base)
            B = dict(allc[base]); B.update(C); C = B
            C['door'] = [(z + dz, y) for z, y in C['door']]
            C['hinge_z'] = C['hinge_z'] + dz
            print('outline of', base, 'moved %.3f m' % dz)
        C.setdefault('skin_x', 0.5); C.setdefault('card', 0.08); C.setdefault('jamb', 0.06); C.setdefault('dark', (0.0, 0.6))
        C.setdefault('albedo', os.path.join(os.path.dirname(dump), 'tex', car + '_veh_albedo.png'))
        zs = [p[0] for p in C['door']]; ys = [p[1] for p in C['door']]
        # the parallax cabin box: from behind the dash to the back of the rear seat, floor to under the roof
        C.setdefault('cabin', dict(lo=(-0.68, min(ys) - 0.02, min(zs) - 0.95), hi=(0.68, max(ys) - 0.12, max(zs) - 0.35)))
    j, V, I = meshio.read(dump)
    tris = V[I].reshape(-1, 3, V.shape[1])
    outline = C['door']
    # (28 Nov) the crash parts (zh_build.py: <car>_part_<name>, in the body's frame): out of the CityCar body, each written
    # about its pivot - the bonnet and boot lid hinge on their edge by the windows (axis x), a bumper hangs from its left end
    parts = {}
    pkeys = set()
    for nm in ('hood', 'trunk', 'bump_f', 'bump_r'):
        pp = os.path.join(os.path.dirname(dump), '%s_part_%s' % (car, nm))
        if not os.path.exists(pp + '.json'):
            continue
        _, PV, PI = meshio.read(pp)
        PT = PV[PI].reshape(-1, 3, PV.shape[1])
        for t in PT:
            pkeys.add(tuple(np.round(t[:, :3].mean(0), 4)))
        P3 = PT[:, :, :3].reshape(-1, 3)
        lo3, hi3 = P3.min(0), P3.max(0)
        if nm == 'hood':
            piv = np.array([0.0, P3[P3[:, 2] < lo3[2] + 0.06][:, 1].max(), lo3[2]]); axis = [1, 0, 0]
        elif nm == 'trunk':
            piv = np.array([0.0, P3[P3[:, 2] > hi3[2] - 0.06][:, 1].max(), hi3[2]]); axis = [1, 0, 0]
        else:
            piv = np.array([hi3[0], (lo3[1] + hi3[1]) / 2, (lo3[2] + hi3[2]) / 2]); axis = [0, 0, 1]
        D = PT.reshape(-1, PV.shape[1]).copy()
        D[:, 0:3] -= piv
        parts[nm] = {'pivot': piv.round(4).tolist(), 'axis': axis, 'lo': lo3.round(4).tolist(), 'hi': hi3.round(4).tolist(), 'tris': len(PT)}
        meshio.write(os.path.join(out_dir, '%s_part_%s' % (car, nm)), D, np.arange(len(D)), {'metas': {}, 'format': j['format'], 'winding': 'godot'})
        print('part', nm, len(PT), 'tris, pivot', piv.round(3))
    if pkeys:
        keep = np.array([tuple(np.round(t[:, :3].mean(0), 4)) not in pkeys for t in tris])
        print('parts out of the body:', int((~keep).sum()), 'tris')
        tris = tris[keep]
    # winding of the outline (as listed) in the (z, y) plane: inside = left of every edge if counter-clockwise
    area = sum(outline[i][0] * outline[(i + 1) % len(outline)][1] - outline[(i + 1) % len(outline)][0] * outline[i][1] for i in range(len(outline)))
    ccw = area > 0
    # the dark texel for new faces: the triangle nearest the given (z, y) on the left skin
    cz, cy = C['dark']
    cen = tris[:, :, :3].mean(1)
    # black plastic: a trim-sheet texel that is neither paint (alpha > 0.75) nor glass (0.3 .. 0.75) nor a lamp, and dark
    from PIL import Image
    tex = C.get('albedo') or os.path.join(ROOT, 'vehicles/models/cartex/trim_albedo.png')
    trim = np.asarray(Image.open(tex).convert('RGBA')).astype(np.float32) / 255
    th, tw = trim.shape[:2]
    uvc = tris[:, :, UV:UV + 2].mean(1)
    px = trim[np.clip((uvc[:, 1] % 1) * th, 0, th - 1).astype(int), np.clip((uvc[:, 0] % 1) * tw, 0, tw - 1).astype(int)]
    lum = px[:, :3].mean(1)
    ok = (px[:, 3] < 0.05) & (lum < 0.10)
    sel = np.where(ok)[0]
    if len(sel) == 0:
        raise SystemExit('no black trim texel found')
    k = sel[np.argmin((cen[sel, 2] - cz) ** 2 + (cen[sel, 1] - cy) ** 2)]
    print('dark texel: triangle', k, 'rgba', px[k].round(3), 'at', cen[k].round(2))
    dark_uv, dark_uv2 = tris[k, :, UV:UV + 2].mean(0), tris[k, :, UV2:UV2 + 2].mean(0)
    # (28 Nov) with the cabin modelled, |x| > skin_x also caught seat bolsters and the dash's ends, and the flat card went
    # behind the deepest of them: half-metre black slabs on the doors. A door now takes only what lies within 'depth' of
    # the car's outer skin at that point of the side view (its panel, its window, its modelled inner trim)
    GS = 0.04
    outer = {}
    for t in tris:
        pts = list(t[:, :3]) + [t[:, :3].mean(0)] + [(t[i, :3] + t[(i + 1) % 3, :3]) / 2 for i in range(3)]
        for p in pts:
            k = (int(np.floor(p[2] / GS)), int(np.floor(p[1] / GS)), 1 if p[0] > 0 else -1)
            outer[k] = max(outer.get(k, 0.0), abs(p[0]))

    def outer_at(z, y, sgn):
        kz, ky = int(np.floor(z / GS)), int(np.floor(y / GS))
        for r in range(0, 6):       # (the nearest cells that hold a sample)
            best = max((outer.get((kz + a, ky + b, sgn), -1.0) for a in range(-r, r + 1) for b in range(-r, r + 1)), default=-1.0)
            if best > 0:
                return best
        return 9.0
    depth = C.get('depth', 0.20)
    # (29 Nov, Yasin: "make the inner side of the doors cleaner? they look like patch work, also the cabin beam in front of
    # the driver is lost in some of them") The door used to take every triangle inside its outline within 'depth' of the
    # outer skin, clipped: the cabin's own objects that cross the outline (the dash's end, the windscreen pillar's trim, a
    # seat's bolster) were cut into fragments that swung out with the door, a patchwork on its inside and a pillar missing
    # in the car. Now the car is taken as the objects it was modelled from (triangles joined by shared corners):
    #  - an object of the outer skin (it has outward-facing faces that are the outermost at their place) is cut exactly
    #    along the outline, as before;
    #  - an object wholly inside the outline on a side, within 'depth' of the skin (the door's own trim: its armrest, its
    #    handle, its window frame), goes with the door whole;
    #  - every other object stays in the body whole, never cut.
    zh = car not in CARS
    obj = np.arange(len(tris))
    if zh:
        par = list(range(len(tris)))
        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]; a = par[a]
            return a
        first = {}
        for ti, t in enumerate(tris):
            for v in t[:, :3]:
                k = tuple(np.round(v, 4))
                if k in first:
                    ra, rb = find(first[k]), find(ti)
                    if ra != rb: par[ra] = rb
                else:
                    first[k] = ti
        obj = np.array([find(i) for i in range(len(tris))])
        inside_ol = lambda z, y: all((side_dot(outline[i], outline[(i + 1) % len(outline)], (z, y)) >= -0.01 * np.hypot(outline[(i + 1) % len(outline)][0] - outline[i][0], outline[(i + 1) % len(outline)][1] - outline[i][1])) == ccw for i in range(len(outline)))
        def out_by(z, y):
            """how far (z, y) lies outside the outline (m; 0 inside)"""
            d = 0.0
            for i in range(len(outline)):
                a2, b2 = outline[i], outline[(i + 1) % len(outline)]
                L = np.hypot(b2[0] - a2[0], b2[1] - a2[1])
                sd2 = side_dot(a2, b2, (z, y)) / max(L, 1e-9) * (1 if ccw else -1)
                d = max(d, -sd2)
            return d
        cen_all = tris[:, :, :3].mean(1)
        nrm_all = np.cross(tris[:, 1, :3] - tris[:, 0, :3], tris[:, 2, :3] - tris[:, 0, :3])
        nrm_all /= np.maximum(np.linalg.norm(nrm_all, axis=1, keepdims=True), 1e-12)
        nrm_all *= np.sign((nrm_all * tris[:, :, 3:6].mean(1)).sum(1))[:, None]      # (as the vertex normals point)
        # the side window's bottom (the belt): the lowest glass inside the outline on either side; the door's own trim lies
        # under it - an object wholly inside the outline above it is the windscreen pillar's trim (it stays in the car)
        uvc0 = tris[:, :, UV:UV + 2].mean(1)
        al0 = trim[np.clip((uvc0[:, 1] % 1) * th, 0, th - 1).astype(int), np.clip((uvc0[:, 0] % 1) * tw, 0, tw - 1).astype(int), 3]
        gsel = [ti for ti in np.where((al0 > 0.3) & (al0 < 0.7) & (np.abs(cen_all[:, 0]) > C['skin_x']) & (np.abs(nrm_all[:, 0]) > 0.6))[0] if inside_ol(cen_all[ti, 2], cen_all[ti, 1])]      # (side panes only: the windscreen's corners face forward)
        gy0 = tris[gsel, :, 1].reshape(-1) if gsel else np.zeros(0)
        gy0 = gy0[gy0 > gy0.max() - 0.75] if len(gy0) else gy0       # (a side window is no taller: glass-masked texels lower down are not it)
        belt0 = float(np.percentile(gy0, 3)) if len(gy0) else 9.0      # (a stray glass texel aside)
        print('belt (the side windows\' bottom) %.2f m' % belt0)
        gv = tris[gsel, :, :3].reshape(-1, 3) if gsel else np.zeros((0, 3))
        def glass_x(z, y):
            """how far out the side glass is near (z, y) of the side view (the nearest glass corner within 12 cm), or None"""
            if not len(gv):
                return None
            d2 = (gv[:, 2] - z) ** 2 + (gv[:, 1] - y) ** 2
            k = int(np.argmin(d2))
            return float(abs(gv[k, 0])) if d2[k] < 0.12 ** 2 else None
        # the side glass's front edge as a line z = la * y + lb, from the glass over the belt (the most forward glass in each
        # 3 cm band), and the height where the outline's front edge stops being upright (its front-top corner)
        la, lb = 0.0, 9.0
        if len(gv):
            up = gv[gv[:, 1] > belt0 + 0.03]
            if len(up) > 3:
                bands = {}
                for v in up:
                    k = int(v[1] // 0.03)
                    if k not in bands or v[2] > bands[k][0]:
                        bands[k] = (float(v[2]), float(v[1]))
                pts2 = np.array(list(bands.values()))
                if len(pts2) >= 3:
                    la, lb = np.polyfit(pts2[:, 1], pts2[:, 0], 1)
                    if la > 0.0:        # (a front edge leaning forward is no front edge: upright)
                        la = 0.0
                    lb = float((pts2[:, 0] - la * pts2[:, 1]).max())     # (moved forward to touch the glass's most forward point)
        # the side glass's front edge at each height: the most forward glass corner within 4 cm of it (over the glass's top,
        # the top's; under its bottom, the bottom's)
        gys = gv[:, 1] if len(gv) else np.zeros(0)
        def front_at(y):
            if not len(gv):
                return 9.0
            yy = min(max(y, float(gys.min())), float(gys.max()))
            m = np.abs(gys - yy) < 0.04
            return float(gv[m, 2].max()) if m.any() else float(gv[:, 2].max())
        zmax_o = max(o[0] for o in outline)
        ycorner = max(o[1] for o in outline if o[0] > zmax_o - 0.02)
        gxmax = float(np.abs(gv[:, 0]).max()) if len(gv) else 9.0
        print('side glass front edge: z = %.2f y + %.2f; the outline turns at %.2f m' % (la, lb, ycorner))
        def front0(y):
            """the side windows' front edge at height y (the glass's largest z within 5 cm of it)"""
            m = np.abs(gv[:, 1] - y) < 0.05
            return float(gv[m, 2].max()) if m.any() else -9.0
        kind = {}
        for o in np.unique(obj):
            m = np.where(obj == o)[0]
            # a mirror: an object of its own sticking out past the side glass, its middle inside the outline: with the door, whole
            pm = tris[m, :, :3].reshape(-1, 3)
            if len(gv) and np.abs(pm[:, 0]).max() > gxmax + 0.06 and abs(np.sign(pm[:, 0]).sum()) == len(pm) \
                    and out_by(float(pm[:, 2].mean()), float(pm[:, 1].mean())) == 0.0 and np.ptp(pm[:, 2]) < 0.6 and np.ptp(pm[:, 1]) < 0.5:
                kind[o] = 'l' if pm[0, 0] > 0 else 'r'
                continue
            skin = False
            for ti in m:
                c = cen_all[ti]
                sg = 1 if c[0] > 0 else -1
                if nrm_all[ti, 0] * sg > 0.3 and abs(c[0]) > outer_at(c[2], c[1], sg) - 0.05:
                    skin = True; break
            if skin:
                kind[o] = 'skin'; continue
            pts = tris[m, :, :3].reshape(-1, 3)
            sgs = np.sign(pts[:, 0])
            # (most of it, by area: a door panel's corner may poke out of the outline a little)
            ar = np.linalg.norm(np.cross(tris[m, 1, :3] - tris[m, 0, :3], tris[m, 2, :3] - tris[m, 0, :3]), axis=1) / 2 + 1e-9
            inner = np.array([inside_ol(cen_all[ti, 2], cen_all[ti, 1]) and abs(cen_all[ti, 0]) > outer_at(cen_all[ti, 2], cen_all[ti, 1], 1 if cen_all[ti, 0] > 0 else -1) - depth for ti in m])
            if (np.abs(pts[:, 0]) > C['skin_x']).all() and abs(sgs.sum()) == len(sgs) and pts[:, 1].mean() < belt0 and (ar * inner).sum() >= 0.8 * ar.sum() \
                    and all(out_by(p[2], p[1]) < 0.03 for p in pts):      # (and no corner more than 3 cm out of it)
                kind[o] = 'l' if sgs[0] > 0 else 'r'
            else:
                kind[o] = 'body'
        print('objects: %d (skin %d, door trim %d, body %d)' % (len(kind), sum(1 for k in kind.values() if k == 'skin'),
              sum(1 for k in kind.values() if k in ('l', 'r')), sum(1 for k in kind.values() if k == 'body')))
    body, doors, trims = [], {'l': [], 'r': []}, {'l': [], 'r': []}
    for ti, t in enumerate(tris):
        c = t[:, :3].mean(0)
        sd = 'l' if c[0] > C['skin_x'] else ('r' if c[0] < -C['skin_x'] else None)
        if zh:
            k = kind[obj[ti]]
            if k in ('l', 'r'):
                trims[k].append(t); continue
            if k == 'body':
                sd = None
            elif sd is not None and abs(c[0]) < outer_at(c[2], c[1], 1 if c[0] > 0 else -1) - depth:
                sd = None       # (the skin's object, deeper than the door: the cabin side of the shell)
            elif sd is not None and c[1] > ycorner and c[2] > front_at(c[1]) + 0.015 and abs(c[0]) < gxmax + 0.04 and nrm_all[ti, 0] * (1 if c[0] > 0 else -1) < 0.3:
                sd = None       # (over the outline's front corner, ahead of the side glass: the windscreen pillar, which the
                                # outline, drawn along the windscreen's edge, cut in two; the mirror, out past the glass, stays)
            elif sd is not None and nrm_all[ti, 0] * (1 if c[0] > 0 else -1) < 0.3 and c[1] > belt0 and c[2] > front0(c[1]) + 0.01 and abs(c[0]) < gxmax + 0.04:
                sd = None       # (over the belt, ahead of the window, not facing out: the windscreen pillar's trim, however thin)
            elif sd is not None and nrm_all[ti, 0] * (1 if c[0] > 0 else -1) < 0.3 and abs(c[0]) < outer_at(c[2], c[1], 1 if c[0] > 0 else -1) - 0.06:
                sd = None       # (its faces not turned outward, more than 6 cm in: the windscreen pillar's inner trim, the
                                # roof rail's; the door's own inside is its card)
        if sd is None:
            body.append(t); continue
        # the outline of this side (the right door: the same outline, the skin mirrored in x only)
        inside = [v for v in t]
        rest = []
        for i in range(len(outline)):
            a, b = outline[i], outline[(i + 1) % len(outline)]
            outp = clip_half(inside, a, b, keep_left=not ccw)
            if len(outp) >= 3:
                rest.append(outp)
            inside = clip_half(inside, a, b, keep_left=ccw)
            if len(inside) < 3:
                inside = []
                break
        if inside:
            for tri in fan(inside):
                doors[sd].append(np.array(tri))
            for r in rest:
                for tri in fan(r):
                    body.append(np.array(tri))
        else:
            body.append(t)
    meta = {'metas': j['metas'], 'format': j['format']}
    info = {'car': car, 'doors': {}, 'cabin': C.get('cabin'), 'parts': parts}

    def new_vert(p, n):
        v = np.zeros(V.shape[1], np.float32)
        v[0:3] = p; v[3:6] = n
        tdir = np.cross(n, (0, 1, 0)); tl = np.linalg.norm(tdir)
        v[6:9] = tdir / tl if tl > 1e-6 else (1, 0, 0); v[9] = 1.0
        v[UV:UV + 2] = dark_uv; v[UV2:UV2 + 2] = dark_uv2
        return v

    def boundary(trs):
        """outer boundary edges of a triangle soup (positions rounded to 0.1 mm): (p, q) in the soup's winding"""
        cnt = {}
        key = lambda p: tuple(np.round(p, 4))
        for t in trs:
            for i in range(3):
                a, b = key(t[i][:3]), key(t[(i + 1) % 3][:3])
                e = (a, b) if a < b else (b, a)
                cnt.setdefault(e, []).append((t[i][:3], t[(i + 1) % 3][:3]))
        return [v[0] for v in cnt.values() if len(v) == 1]

    def on_outline(p, q, tol=0.006):
        """is the edge p-q on the door outline (side view)? (inner boundaries, round the glass or the mirror, are not)"""
        m = ((p[2] + q[2]) / 2, (p[1] + q[1]) / 2)
        best = 1e9
        for i in range(len(outline)):
            a, b = np.array(outline[i]), np.array(outline[(i + 1) % len(outline)])
            ab = b - a; t = np.clip(np.dot(np.array(m) - a, ab) / np.dot(ab, ab), 0, 1)
            best = min(best, np.linalg.norm(a + ab * t - np.array(m)))
        return best < tol

    def hull2(pts):
        """convex hull of (z, y) points, counter-clockwise"""
        pts = sorted(set((round(float(a), 5), round(float(b), 5)) for a, b in pts))
        if len(pts) < 3:
            return []
        def half(ps):
            h = []
            for p in ps:
                while len(h) >= 2 and side_dot(h[-2], h[-1], p) <= 0:
                    h.pop()
                h.append(p)
            return h
        lo, hi = half(pts), half(pts[::-1])
        return lo[:-1] + hi[:-1]

    def smooth_card(outw, glass, s, cover):
        """(29 Nov, Yasin: the doors' inner side "look like patch work") the door's inside: ONE smooth dark surface, the
        door's outer panel CARD m in (a height grid over the side view, GC m cells, the outermost painted skin at each
        node, a median filter taking out the mirror and the handle, then smoothed), clipped exactly to the door's outline,
        a clean hole where the window is (the convex hull of the door's glass in the side view) and a reveal from the hole's
        edge out to the glass. (It replaced the outer skin pushed in, which carried every fold, lip and the mirror.)"""
        GC = 0.03
        inn = np.array([-s, 0.0, 0.0])
        nrm_in = -s * np.array([1.0, 0, 0])
        zs = [p[0] for p in outline]; ys = [p[1] for p in outline]
        z0, z1, y0, y1 = min(zs) - GC, max(zs) + GC, min(ys) - GC, max(ys) + GC
        nz, ny = int(np.ceil((z1 - z0) / GC)) + 1, int(np.ceil((y1 - y0) / GC)) + 1
        H = np.full((nz, ny), np.nan)
        Hin = np.full((nz, ny), np.nan)      # (the innermost outward face: under the mirror, the door's own skin)
        tri2 = [(t[:, 2], t[:, 1], t[:, 0]) for t in outw]
        def covered(z, y):      # (any of the door's skin there, glass aside, whichever way it faces)
            for t in cover:
                tz, ty = t[:, 2], t[:, 1]
                if z < tz.min() - 1e-6 or z > tz.max() + 1e-6 or y < ty.min() - 1e-6 or y > ty.max() + 1e-6:
                    continue
                d = (ty[1] - ty[2]) * (tz[0] - tz[2]) + (tz[2] - tz[1]) * (ty[0] - ty[2])
                if abs(d) < 1e-12:
                    continue
                l0 = ((ty[1] - ty[2]) * (z - tz[2]) + (tz[2] - tz[1]) * (y - ty[2])) / d
                l1 = ((ty[2] - ty[0]) * (z - tz[2]) + (tz[0] - tz[2]) * (y - ty[2])) / d
                if min(l0, l1, 1 - l0 - l1) >= -0.05:
                    return True
            return False
        for a in range(nz):
            for b in range(ny):
                z, y = z0 + a * GC, y0 + b * GC
                best = None
                inner = None
                for tz, ty, tx in tri2:
                    if z < tz.min() - 1e-6 or z > tz.max() + 1e-6 or y < ty.min() - 1e-6 or y > ty.max() + 1e-6:
                        continue
                    d = (ty[1] - ty[2]) * (tz[0] - tz[2]) + (tz[2] - tz[1]) * (ty[0] - ty[2])
                    if abs(d) < 1e-12:
                        continue
                    l0 = ((ty[1] - ty[2]) * (z - tz[2]) + (tz[2] - tz[1]) * (y - ty[2])) / d
                    l1 = ((ty[2] - ty[0]) * (z - tz[2]) + (tz[0] - tz[2]) * (y - ty[2])) / d
                    l2 = 1 - l0 - l1
                    if min(l0, l1, l2) < -1e-6:
                        continue
                    x = l0 * tx[0] + l1 * tx[1] + l2 * tx[2]
                    if best is None or x * s > best * s:
                        best = x
                    if inner is None or x * s < inner * s:
                        inner = x
                if best is not None:
                    H[a, b] = best
                    Hin[a, b] = inner
        if np.isnan(H).all():
            return []
        # fill the holes (the window, beyond the skin) from the nearest filled nodes, then the median and the smoothing
        filled = ~np.isnan(H)
        had = np.array([[covered(z0 + a * GC, y0 + b * GC) for b in range(ny)] for a in range(nz)])      # (where the door has a skin: the card goes nowhere else)
        idx = np.array(np.where(filled)).T
        for a, b in np.array(np.where(~filled)).T:
            k = np.argmin(((idx - (a, b)) ** 2).sum(1))
            H[a, b] = H[idx[k, 0], idx[k, 1]]
        M = H.copy()
        for a in range(nz):
            for b in range(ny):
                M[a, b] = np.median(H[max(a - 2, 0):a + 3, max(b - 2, 0):b + 3])
        S2 = M.copy()
        for a in range(nz):
            for b in range(ny):
                S2[a, b] = M[max(a - 1, 0):a + 2, max(b - 1, 0):b + 2].mean()
        if glass:      # (the window: its panes, not a stray glass texel low on the panel, nor one facing forward)
            gtop = max(float(t[:, 1].max()) for t in glass)
            glass = [t for t in glass if float(t[:, 1].mean()) > gtop - 0.75 and abs(float(t[:, 3].mean())) > 0.5]
        win = hull2([(v[2], v[1]) for t in glass for v in t[:, :3]]) if glass else []
        wy0 = min(w[1] for w in win) if win else 0.0
        def front_z(y):
            """the window's front edge at height y (the hull's largest z there)"""
            zs2 = []
            for i in range(len(win)):
                (za2, ya2), (zb2, yb2) = win[i], win[(i + 1) % len(win)]
                if (ya2 - y) * (yb2 - y) <= 0 and ya2 != yb2:
                    zs2.append(za2 + (zb2 - za2) * (y - ya2) / (yb2 - ya2))
            return max(zs2) if zs2 else max(w[0] for w in win)
        # (the corner ahead of the window, under the mirror: the windscreen pillar's trim runs down past it inside the car;
        # the card there is only SAIL m behind the skin - a deeper one stood in front of the pillar from the driver's seat,
        # none at all left the door see-through there once open)
        def sail(z, y):
            return bool(win) and y > wy0 - 0.08 and z > front_z(max(y, wy0)) + 0.01
        Dn = np.array([[SAIL if sail(z0 + a * GC, y0 + b * GC) else C['card'] for b in range(ny)] for a in range(nz)])
        X = S2 - s * Dn
        for a in range(nz):        # (in the sail: just behind the skin itself, never the smoothed one: it stood out of it)
            for b in range(ny):
                if Dn[a, b] == SAIL and not np.isnan(Hin[a, b]):
                    X[a, b] = Hin[a, b] - s * SAIL
        def x_at(z, y):
            fa, fb = np.clip((z - z0) / GC, 0, nz - 1.001), np.clip((y - y0) / GC, 0, ny - 1.001)
            a, b = int(fa), int(fb); u, v = fa - a, fb - b
            return (X[a, b] * (1 - u) * (1 - v) + X[a + 1, b] * u * (1 - v) + X[a, b + 1] * (1 - u) * v + X[a + 1, b + 1] * u * v)
        wccw = True
        out = []
        def emit(poly):
            if len(poly) < 3:
                return
            for tri in fan(poly):
                vs = [new_vert(np.array([x_at(r[2], r[1]), r[1], r[2]]), nrm_in) for r in tri]
                if np.dot(np.cross(vs[1][:3] - vs[0][:3], vs[2][:3] - vs[0][:3]), nrm_in) > 0:      # (Godot's front face: clockwise)
                    vs = [vs[0], vs[2], vs[1]]
                out.append(np.array(vs))
        row = lambda z, y: np.array([0.0, y, z] + [0.0] * (V.shape[1] - 3), np.float32)
        for a in range(nz - 1):
            for b in range(ny - 1):
                if not covered(z0 + (a + 0.5) * GC, y0 + (b + 0.5) * GC):
                    continue        # (the square's middle on the door's skin: a corner alone made steps past its edge)
                if win and y0 + b * GC >= wy0:
                    continue        # (over the window's bottom: the frame, a copy of its own skin, below)
                za, yb = z0 + a * GC, y0 + b * GC
                cell = [row(za, yb), row(za + GC, yb), row(za + GC, yb + GC), row(za, yb + GC)]
                for i in range(len(outline)):
                    cell = clip_half(cell, outline[i], outline[(i + 1) % len(outline)], keep_left=ccw)
                    if len(cell) < 3:
                        break
                if len(cell) >= 3 and win:
                    cell = clip_half(cell, (1.0, wy0), (0.0, wy0), keep_left=True)      # (under the belt line only)
                if len(cell) < 3:
                    continue
                if not win:
                    emit(cell); continue
                # the cell less the window (convex): the piece outside edge i and inside the edges before it
                rest = cell
                for i in range(len(win)):
                    a2, b2 = win[i], win[(i + 1) % len(win)]
                    emit(clip_half(rest, a2, b2, keep_left=not wccw))
                    rest = clip_half(rest, a2, b2, keep_left=wccw)
                    if len(rest) < 3:
                        break
        # the reveal: from the hole's edge (on the card) out to the glass, facing into the hole
        for i in range(len(win)):
            (za, ya), (zb, yb) = win[i], win[(i + 1) % len(win)]
            if sail((za + zb) / 2 + 0.03, (ya + yb) / 2) or (ya + yb) / 2 > wy0 + 0.06:
                continue        # (only the window's bottom: elsewhere the frame's copy is shallow, the glass in it)
            pa_in, pb_in = np.array([x_at(za, ya), ya, za]), np.array([x_at(zb, yb), yb, zb])
            pa_out, pb_out = pa_in - inn * C['card'], pb_in - inn * C['card']
            e = np.array([0.0, yb - ya, zb - za])
            cz, cy = np.mean([w[0] for w in win]), np.mean([w[1] for w in win])
            n = np.array([0.0, cy - (ya + yb) / 2, cz - (za + zb) / 2]); n = n - e * np.dot(n, e) / max(np.dot(e, e), 1e-12)
            nl = np.linalg.norm(n); n = n / nl if nl > 1e-9 else nrm_in
            for tri in ((pa_in, pb_in, pb_out), (pa_in, pb_out, pa_out)):
                vs = [new_vert(p, n) for p in tri]
                if np.dot(np.cross(vs[1][:3] - vs[0][:3], vs[2][:3] - vs[0][:3]), n) > 0:      # (Godot's front face: clockwise)
                    vs = [vs[0], vs[2], vs[1]]
                out.append(np.array(vs))
        # the edges (the door's strip, the body's jamb): shallow ahead of the window and all round it above its bottom
        # (there the opening's frame is the windscreen pillar and the roof rail themselves: a 6 cm jamb stood in front of
        # the pillar's trim)
        # the frame over the belt: its own outward skin, FRAME m in (the sail's SAIL), facing in: exactly its shape
        if win:
            for t in outw:
                if float(t[:, 1].mean()) < wy0:
                    continue
                c = t[:, :3].mean(0)
                d = SAIL if sail(c[2], c[1]) else FRAME
                out.append(np.array([new_vert(v[:3] + inn * d, nrm_in) for v in (t[0], t[2], t[1])]))
        return out, (lambda z, y: sail(z, y) or (bool(win) and y > wy0 - 0.02))

    for sd, s in (('l', 1.0), ('r', -1.0)):
        skin = doors[sd]
        if not skin:
            raise SystemExit('no door triangles on side ' + sd)
        inn = np.array([-s, 0.0, 0.0])
        # inner card: the skin pushed in, wound the other way, facing in
        if car not in CARS:
            # the card: the door's outward-facing skin pushed in (behind its own modelled trim, which hides it), facing in
            # (29 Nov: not behind the window: the see-through glass showed this card, the front windows read black)
            def is_glass(t):
                u = t[:, UV:UV + 2].mean(0)
                a = trim[int(np.clip((u[1] % 1) * th, 0, th - 1)), int(np.clip((u[0] % 1) * tw, 0, tw - 1)), 3]
                return 0.3 < a < 0.7
            outw = [t for t in skin if t[:, NRM].mean() * s > 0.3 and not is_glass(t)]
            glass = [t for t in skin if is_glass(t)]
            card, sail_of = smooth_card(outw, glass, s, [t for t in skin if not is_glass(t)])
        elif C.get('flat_card', False):
            # a flat card across the outline, just inside the skin's innermost point (a handful of triangles; the edge
            # strip closes the gap to the curved skin)
            sk = np.array([t[:, :3] for t in skin]).reshape(-1, 3)
            xin = (np.abs(sk[:, 0]).min() - C['card']) * s
            poly = [np.array([xin, y, z]) for z, y in outline]
            nrm = -s * np.array([1.0, 0, 0])
            card = []
            for k in range(1, len(poly) - 1):
                tri = [new_vert(poly[0], nrm), new_vert(poly[k], nrm), new_vert(poly[k + 1], nrm)]
                if np.dot(np.cross(tri[1][:3] - tri[0][:3], tri[2][:3] - tri[0][:3]), nrm) < 0:
                    tri = [tri[0], tri[2], tri[1]]
                card.append(np.array(tri))
        else:
            card = [np.array([new_vert(v[:3] + inn * C['card'], -s * np.array([1.0, 0, 0])) for v in (t[0], t[2], t[1])]) for t in skin]
        strip = []
        rim = [(p, q) for p, q in boundary(skin) if on_outline(p, q)]
        # (29 Nov) the strip and the jamb were wound one way whatever their edge: half of them were back faces, unseen (the
        # body's frame round an open door had holes). Each now faces its own way, Godot's front (clockwise)
        ocen = np.array([0.0, np.mean([o[1] for o in outline]), np.mean([o[0] for o in outline])])
        def front(tri, n):
            if np.dot(np.cross(tri[1][:3] - tri[0][:3], tri[2][:3] - tri[0][:3]), n) > 0:
                tri = tri[[0, 2, 1]]
            return tri
        flat = car in CARS and C.get('flat_card', False)
        if car in CARS:
            sail_of = lambda z, y: False
        dep = lambda p, q, d: SAIL if sail_of((p[2] + q[2]) / 2, (p[1] + q[1]) / 2) else d     # (the edge's depth: the sail's, or as asked)
        for p, q in rim:
            if flat:
                p2, q2 = p.copy(), q.copy(); p2[0] = xin; q2[0] = xin
            else:
                p2, q2 = p + inn * dep(p, q, C['card']), q + inn * dep(p, q, C['card'])
            e = q - p
            n = np.cross(e, inn); nl = np.linalg.norm(n); n = n / nl if nl > 1e-9 else inn
            if np.dot(n, (p + q) / 2 - ocen) < 0:
                n = -n          # (29 Nov) the strip faces out of the door's edge, into the gap
            strip.append(front(np.array([new_vert(x, n) for x in (p, q, q2)]), n))
            strip.append(front(np.array([new_vert(x, n) for x in (p, q2, p2)]), n))
        allf = skin + trims[sd] + card + strip
        # the jamb on the body: round the opening, pushed in, facing into the opening
        for p, q in rim:
            p2, q2 = p + inn * dep(p, q, C['jamb']), q + inn * dep(p, q, C['jamb'])
            e = q - p
            n = -np.cross(e, inn); nl = np.linalg.norm(n); n = n / nl if nl > 1e-9 else -inn
            if np.dot(n, (p + q) / 2 - ocen) > 0:
                n = -n          # (29 Nov) the jamb faces into the opening
            body.append(front(np.array([new_vert(x, n) for x in (q, p, p2)]), n))
            body.append(front(np.array([new_vert(x, n) for x in (q, p2, q2)]), n))
        # hinge frame: front edge (largest z), the skin's outer x there, mid height of the outline
        pts = np.array([t[:, :3] for t in skin]).reshape(-1, 3)
        zmax = pts[:, 2].max()
        front = pts[pts[:, 2] > zmax - 0.03]
        hinge = np.array([front[:, 0].max() if s > 0 else front[:, 0].min(), (pts[:, 1].min() + pts[:, 1].max()) / 2, zmax])
        D = np.array(allf).reshape(-1, V.shape[1]).copy()
        D[:, 0:3] -= hinge
        meshio.write(os.path.join(out_dir, '%s_door_%s' % (car, sd)), D, np.arange(len(D)), meta)
        info['doors'][sd] = {'hinge': hinge.round(4).tolist(), 'axis': [0, 1, 0], 'opens': 'out', 'max_angle_deg': 68,
                             'tris': len(allf), 'skin_tris': len(skin), 'trim_tris': len(trims[sd]), 'rim_edges': len(rim)}
        print('door', sd, 'skin', len(skin), 'trim', len(trims[sd]), 'rim edges', len(rim), 'all', len(allf), 'hinge', hinge.round(3))
    # the cabin hull: the profile extruded across x, faces outward (cabin_box.gdshader draws its inside: cull_front)
    hp = C.get('hull'); hx = C.get('hull_x', 0.7)
    if not hp:                       # (a car with a modelled cabin needs no hull)
        hp = None
    hull = []
    n = len(hp) if hp else 0
    area_h = sum(hp[i][0] * hp[(i + 1) % n][1] - hp[(i + 1) % n][0] * hp[i][1] for i in range(n)) if n else 0
    for i in range(n):
        (z0, y0), (z1, y1) = hp[i], hp[(i + 1) % n]
        e = np.array([0.0, y1 - y0, z1 - z0]); nn = np.cross(e, [1.0, 0, 0]) * (-1 if area_h > 0 else 1)
        nn = nn / np.linalg.norm(nn)
        a, b, c2, d = (hx, y0, z0), (hx, y1, z1), (-hx, y1, z1), (-hx, y0, z0)
        for tri in ((a, b, c2), (a, c2, d)):
            v = [new_vert(np.array(p), nn) for p in tri]
            if np.dot(np.cross(v[1][:3] - v[0][:3], v[2][:3] - v[0][:3]), nn) < 0:
                v = [v[0], v[2], v[1]]
            hull.append(np.array(v))
    for sx in ((1.0, -1.0) if n else ()):
        cap = [(sx * hx, y, z) for z, y in hp]
        for k in range(1, n - 1):
            v = [new_vert(np.array(p), np.array([sx, 0, 0])) for p in (cap[0], cap[k], cap[k + 1])]
            if np.dot(np.cross(v[1][:3] - v[0][:3], v[2][:3] - v[0][:3]), [sx, 0, 0]) < 0:
                v = [v[0], v[2], v[1]]
            hull.append(np.array(v))
    if hull:
        H = np.array(hull).reshape(-1, V.shape[1])
        meshio.write(os.path.join(out_dir, '%s_cabin' % car), H, np.arange(len(H)), {'metas': {}, 'format': j['format']})
    if car not in CARS:
        # (29 Nov, Yasin: "the cabin beam in front of the driver is lost in some of them") the windscreen pillars and the
        # roof rails are the car's outer skin alone, drawn from outside only: from the driver's seat one looked through
        # them. Above the side windows' bottom, every outward face of the body that is not glass gets a lining: its copy
        # LINER m in, facing the cabin, in the dark trim texel.
        def alpha_of(t):
            u = t[:, UV:UV + 2].mean(0)
            return trim[int(np.clip((u[1] % 1) * th, 0, th - 1)), int(np.clip((u[0] % 1) * tw, 0, tw - 1)), 3]
        gl = [t for sd in ('l', 'r') for t in doors[sd] if 0.3 < alpha_of(t) < 0.7]
        gly = np.array([t[:, 1] for t in gl]).reshape(-1) if gl else np.zeros(0)
        gly = gly[gly > gly.max() - 0.75] if len(gly) else gly
        belt = float(np.percentile(gly, 3)) if len(gly) else None
        cb = C['cabin']
        ccen = (np.array(cb['lo']) + np.array(cb['hi'])) / 2
        liner = []
        if belt is not None:
            for t in body:
                uv = t[:, UV:UV2 + 2]
                if np.abs(uv - uv[:1]).max() < 1e-6:
                    continue        # (the cut's own faces)
                c = t[:, :3].mean(0)
                if c[1] < belt or abs(c[0]) > cb['hi'][0] + 0.35 or c[2] < cb['lo'][2] - 0.3 or c[2] > cb['hi'][2] + 0.6:
                    continue
                if abs(c[0]) < cb['hi'][0] - 0.3 and c[1] < cb['hi'][1] - 0.1:
                    continue        # (the shell's sides and roof only: not a wiper or a bonnet's edge seen through the windscreen)
                a = alpha_of(t)
                if 0.3 < a < 0.7:
                    continue        # (glass: see-through from both sides already)
                n = t[:, 3:6].mean(0)
                nl = np.linalg.norm(n)
                if nl < 1e-6:
                    continue
                n = n / nl
                away = c - ccen
                if np.dot(n, away / max(np.linalg.norm(away), 1e-6)) < 0.25:
                    continue
                liner.append(np.array([new_vert(v[:3] - n * LINER, -n) for v in (t[0], t[2], t[1])]))
        body.extend(liner)
        info['liner_tris'] = len(liner)
        print('liner', len(liner), 'tris over the belt at %.2f m' % (belt if belt is not None else -1))
    B = np.array(body).reshape(-1, V.shape[1])
    meshio.write(os.path.join(out_dir, '%s_body' % car), B, np.arange(len(B)), meta)
    info['body_tris'] = len(body)
    info['outline_left'] = outline
    json.dump(info, open(os.path.join(out_dir, '%s_doors.json' % car), 'w'), indent=1)
    print('body tris', len(body), '(was', len(I) // 3, ')')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
