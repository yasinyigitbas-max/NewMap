"""assetgen mesh core (Yasin, 2 Dec 2026: "make a hell of an asset generator"). Geometry on the kit's shared atlases, the
way the kit's rules want it (assets/coronado_kit/SPEC.md, textures/atlas_layout.json):
 - tile strips (walls W_*, roofs R_*, decks T_deck...): u wraps freely along the surface (u_period_m), v must stay in the
   strip, so surfaces are cut into rows every tile_m metres, rows aligned to the world grid (walls) or to the eave (roofs);
 - openings (O_*): one card, the whole region on it;
 - swatches (S_*): flat colour, every corner on the swatch's centre;
 - stretch trims (T_white, T_rail...): v across the region, u along the length.
AO: rays from every corner against the model and the ground (the kit's vertex AO), multiplied into the region's tint
(the kit tints its neutral walls by vertex colour). Frame while building: Blender's (x right, -y front, z up, metres);
the glb is glTF's (x, z, -y). No Blender is needed: vectors are ag_vec's, the ray casts and the mesh assembly are numpy
(build, RayCaster), the glb is written and read here (export, read_glb).
Every face carries a part tag (wall, roof, opening, trim, porch, ...) so checks and reports can count by part."""
import json, math, os, random, struct
import numpy as np
from ag_vec import Vector, UP, track_z

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KIT = os.path.join(ROOT, 'assets/coronado_kit')
ATLASES = {   # name -> its layout, its quarter texture set (ag_textures.py; city and sign: ag_texmaker.py)
    'bld': (KIT + '/textures/atlas_layout.json', KIT + '/textures_q/bld_q'),
    'city': (KIT + '/textures_q/city_q_layout.json', KIT + '/textures_q/city_q'),   # (the kit city page + the texture maker's band)
    'sign': (KIT + '/textures_q/sign_q_layout.json', KIT + '/textures_q/sign_q'),   # (signs, billboards, neon, statues: ag_signs.py)
    # the NEW kit (ag_sheets.py paints it; nothing of the old kit is read): one sheet, one colour read
    'oldquarter': (KIT + '/textures_q/newkit/oldquarter_layout.json', KIT + '/textures_q/newkit/oldquarter'),
    'signs_a1': (KIT + '/textures_q/newkit/signs_a1_layout.json', KIT + '/textures_q/newkit/signs_a1'),
}
NEW_KIT = ('oldquarter', 'signs_a1')
KIT_LAYOUTS = {'bld': KIT + '/textures/atlas_layout.json', 'city': KIT + '/textures/city_layout.json'}   # (the kit's own: tints_from reads near models by them)


class Mesh:
    def __init__(self, atlas):
        layout, self.texset = ATLASES[atlas]; self.atlas = atlas
        self.layout = json.load(open(layout)); self.R = self.layout['regions']
        self.faces = []   # [corners [(Vector, (u, v))], region, part]
        self.part = 'misc'
        self.cols = []    # collision boxes (lo, hi)
        self.feats = []   # per face: (priority, feature number) - see feature() and fit()
        self.prio, self.seq = 0, 0
        self.dropped = []
        self.wrap = True   # (tile strips wrap in the shader: kit_q.gdshader; False = the old 0.5 m rows)
        self.tile_over = None   # (tile_m, z_base): faces made while set count their tile rows from z_base, tile_m a row
                                # (a curtain wall's two floors a tile, a ribbon band's height): see tiled()

    # ------------------------------------------------------------------ basics
    def add(self, pts, uvs, reg, part=None):
        pts = [Vector(p) for p in pts]
        keep = []
        for i, p in enumerate(pts):   # (drop repeated corners: a roof row that ends in a point is a triangle)
            if all((p - pts[j]).length > 1e-5 for j in keep):
                keep.append(i)
        if len(keep) < 3:
            return
        self.faces.append(([(pts[i], uvs[i]) for i in keep], reg, part or self.part)); self.feats.append((self.prio, self.seq))

    def feature(self, part, prio=0, what=None):
        """start a feature: the faces that follow belong to it. prio 0 = the shell (never dropped); 1 = what the street
        sees first; higher = seen less (the sides, the back, the small things). fit() drops whole features, highest
        priority number first and the last-made first, until the model is under its budget."""
        self.part = part; self.prio = prio; self.seq += 1; self.what = what or part

    def fit(self, cap, keep=None):
        """drop features, least seen first, until under cap. keep {part: n}: the n most-seen features of that part are
        never dropped (a required detail keeps its best instances: e.g. the two downspouts the street sees)"""
        if self.tris() <= cap: return []
        cost, name = {}, {}
        for (c, _, p), f in zip(self.faces, self.feats):
            cost[f] = cost.get(f, 0) + len(c) - 2; name[f] = p
        safe = set()
        for part, n in (keep or {}).items():
            safe |= set(sorted((f for f in cost if name[f] == part and f[0] > 0), key=lambda f: f)[:n])
        total = self.tris(); drop = set()
        for f in sorted(cost, key=lambda f: (-f[0], -f[1])):
            if total <= cap or f[0] == 0: break
            if f in safe: continue
            drop.add(f); total -= cost[f]; self.dropped.append((name[f], f[0], cost[f]))
        keep = [i for i, f in enumerate(self.feats) if f not in drop]
        self.faces = [self.faces[i] for i in keep]; self.feats = [self.feats[i] for i in keep]
        return self.dropped

    def region(self, reg):
        if reg not in self.R:
            raise KeyError('atlas has no region %s' % reg)
        return self.R[reg]

    def quad(self, bl, br, tr, tl, reg, uvs=None, part=None):
        """corners counter-clockwise seen from the front of the face"""
        r = self.region(reg)
        if uvs is None:
            if r['kind'] == 'swatch':
                c = tuple(r['uv_center']); uvs = [c] * 4
            elif r['kind'] in ('stretch', 'tile'):
                bl_, br_ = Vector(bl), Vector(br); L = (br_ - bl_).length; per = r.get('u_period_m', 8.0)
                _, v0, _, v1 = r['uv']
                if r['kind'] == 'tile' and self.wrap:
                    h = (Vector(tl) - Vector(bl)).length / (self.tile_over[0] if self.tile_over else r['tile_m']); uvs = [(0, 0), (L / per, 0), (L / per, -h), (0, -h)]
                else:
                    if r['kind'] == 'tile':   # (a short tile piece: v from its height, inside one row)
                        h = (Vector(tl) - Vector(bl)).length; v0 = v1 - (v1 - v0) * min(1.0, h / r['tile_m'])
                    uvs = [(0, v1), (L / per, v1), (L / per, v0), (0, v0)]
            else:
                u0, v0, u1, v1 = r['uv']; uvs = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
        self.add([bl, br, tr, tl], uvs, reg, part)

    def face(self, pts, n, reg, part=None, uvs=None):
        """a flat polygon that must face n: its corners are put in the right order whatever order they came in"""
        pts = [Vector(p) for p in pts]
        if ((pts[1] - pts[0]).cross(pts[2] - pts[0])).dot(Vector(n)) < 0:
            pts = pts[::-1]; uvs = uvs[::-1] if uvs else None
        if len(pts) == 4:
            self.quad(*pts, reg, uvs, part)
        else:
            r = self.region(reg); uv = tuple(r['uv_center']) if r['kind'] == 'swatch' else (r['uv'][0], r['uv'][3])
            self.add(pts, uvs or [uv] * len(pts), reg, part)

    def tri(self, a, b, c, reg, part=None):
        r = self.region(reg); uv = tuple(r['uv_center']) if r['kind'] == 'swatch' else (r['uv'][0], r['uv'][3])
        self.add([a, b, c], [uv] * 3, reg, part)

    def box(self, lo, hi, reg, sides='+x -x +y -y +z -z', part=None, regs=None):
        """an axis box; regs = {side: region} overrides per side"""
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        V = lambda x, y, z: Vector((x, y, z))
        F = {'-y': (V(x0, y0, z0), V(x1, y0, z0), V(x1, y0, z1), V(x0, y0, z1)),
             '+y': (V(x1, y1, z0), V(x0, y1, z0), V(x0, y1, z1), V(x1, y1, z1)),
             '+x': (V(x1, y0, z0), V(x1, y1, z0), V(x1, y1, z1), V(x1, y0, z1)),
             '-x': (V(x0, y1, z0), V(x0, y0, z0), V(x0, y0, z1), V(x0, y1, z1)),
             '+z': (V(x0, y0, z1), V(x1, y0, z1), V(x1, y1, z1), V(x0, y1, z1)),
             '-z': (V(x0, y1, z0), V(x1, y1, z0), V(x1, y0, z0), V(x0, y0, z0))}
        for s in sides.split():
            self.quad(*F[s], (regs or {}).get(s, reg), part=part)

    def obox(self, c, rt, fw, w, d, z0, z1, reg, sides='front back left right top', part=None):
        """an oriented box: centre c (x, y), rt = its right (horizontal unit), fw = its outward, w across, d deep"""
        c = Vector((c[0], c[1], 0)); rt = Vector(rt).normalized(); fw = Vector(fw).normalized()
        P = lambda a, b, z: c + rt * a + fw * b + UP * z
        F = {'front': (P(-w / 2, d / 2, z0), P(w / 2, d / 2, z0), P(w / 2, d / 2, z1), P(-w / 2, d / 2, z1)),
             'back': (P(w / 2, -d / 2, z0), P(-w / 2, -d / 2, z0), P(-w / 2, -d / 2, z1), P(w / 2, -d / 2, z1)),
             'right': (P(w / 2, d / 2, z0), P(w / 2, -d / 2, z0), P(w / 2, -d / 2, z1), P(w / 2, d / 2, z1)),
             'left': (P(-w / 2, -d / 2, z0), P(-w / 2, d / 2, z0), P(-w / 2, d / 2, z1), P(-w / 2, -d / 2, z1)),
             'top': (P(-w / 2, d / 2, z1), P(w / 2, d / 2, z1), P(w / 2, -d / 2, z1), P(-w / 2, -d / 2, z1)),
             'bottom': (P(-w / 2, -d / 2, z0), P(w / 2, -d / 2, z0), P(w / 2, d / 2, z0), P(-w / 2, d / 2, z0))}
        for s in sides.split():
            self.quad(*F[s], reg, part=part)

    def collide(self, lo, hi):
        self.cols.append((tuple(lo), tuple(hi)))

    # ------------------------------------------------------------------ surfaces on the atlas rules
    def card(self, c, n, w, h, reg, off=0.012, part='opening', flip=False):
        """an opening card (window, door, shutter, vent, sign) centred at c, facing n"""
        n = Vector(n).normalized(); rt = UP.cross(n).normalized(); c = Vector(c) + n * off
        bl = c - rt * w / 2 - UP * h / 2; br = c + rt * w / 2 - UP * h / 2
        u0, v0, u1, v1 = self.region(reg)['uv']
        if flip:
            u0, u1 = u1, u0
        self.quad(bl, br, br + UP * h, bl + UP * h, reg, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], part)

    def strip(self, a, b, z0, z1, reg, both=True, part='trim'):
        """a stretch strip standing from a to b (a porch rail with its balusters painted in), both faces"""
        a = Vector((a[0], a[1], 0)); b = Vector((b[0], b[1], 0)); L = (b - a).length
        r = self.region(reg); u1 = L / r.get('u_period_m', 8.0); _, v0, _, v1 = r['uv']
        A, B = a + UP * z0, b + UP * z0; h = UP * (z1 - z0)
        self.quad(A, B, B + h, A + h, reg, [(0, v1), (u1, v1), (u1, v0), (0, v0)], part)
        if both:
            self.quad(B, A, A + h, B + h, reg, [(u1, v1), (0, v1), (0, v0), (u1, v0)], part)

    def tiled(self, tile_m, z_base, fn, *a, **k):
        """make faces with a tile row of tile_m metres counted from z_base (then back to the region's own)"""
        self.tile_over = (tile_m, z_base)
        try:
            return fn(*a, **k)
        finally:
            self.tile_over = None

    def wall(self, a, b, z0, z1, reg, holes=(), peak=None, part='wall'):
        """a tiled wall from a to b (seen from outside a is left, b right), z0 to z1; peak: a gable - over z1 it narrows to
        a point at that height over its middle. With strip wrapping (self.wrap, the default) it is ONE polygon: its uv.y
        counts tile rows down from 0 (-z / tile_m) and the shader wraps it inside the strip (see kit_q.gdshader)."""
        if self.wrap and not holes:
            a = Vector((a[0], a[1], 0)); b = Vector((b[0], b[1], 0)); r = self.region(reg)
            d = b - a; L = d.length; d = d / L; mid = (a + b) / 2
            if r['kind'] == 'tile':
                tm, per = r['tile_m'], r['u_period_m']; u0 = a.dot(d) / per; zb = 0.0
                if self.tile_over: tm, zb = self.tile_over
                uv = lambda p, z: (u0 + (p - a).dot(d) / per, -(z - zb) / tm)
            else:
                c = tuple(r['uv_center']); uv = lambda p, z: c
            if peak and z1 - z0 < 1e-6:
                pts = [(a, z1), (b, z1), (mid, peak)]
            elif peak:
                pts = [(a, z0), (b, z0), (b, z1), (mid, peak), (a, z1)]
            else:
                pts = [(a, z0), (b, z0), (b, z1), (a, z1)]
            self.add([p + UP * z for p, z in pts], [uv(p, z) for p, z in pts], reg, part); return
        self._wall_rows(a, b, z0, z1, reg, holes, peak, part)

    def _wall_rows(self, a, b, z0, z1, reg, holes=(), peak=None, part='wall'):
        """a tiled wall from a to b (seen from outside a is left, b right), z0 to z1, cut into the strip's rows and around
        the holes [(s0, s1, zb, zt)] (s from a, metres). peak: a gable - above z1 the wall narrows to a point at that
        height over its middle."""
        a = Vector((a[0], a[1], 0)); b = Vector((b[0], b[1], 0))
        r = self.region(reg)
        d = b - a; L = d.length; d.normalize()
        top = peak if peak else z1
        if r['kind'] == 'swatch':
            tm, per, v0, v1 = 1e9, 8.0, None, None
        else:
            tm, per = r['tile_m'], r['u_period_m']; _, v0, _, v1 = r['uv']
        cuts = {z0, top, z1}
        z = (math.floor(z0 / tm) + 1) * tm if tm < 1e8 else top
        while z < top - 1e-6:
            cuts.add(round(z, 6)); z += tm
        for h in holes:
            cuts.add(h[2]); cuts.add(h[3])
        cuts = sorted(c for c in cuts if z0 - 1e-6 <= c <= top + 1e-6)
        def span(zz):   # (the wall's extent along d at height zz)
            if not peak or zz <= z1 + 1e-9: return 0.0, L
            k = max(0.0, (peak - zz) / (peak - z1)); return L / 2 * (1 - k), L / 2 * (1 + k)
        def uv(p, zz):
            if v0 is None: return tuple(r['uv_center'])
            f = (zz - math.floor(zz / tm + 1e-6) * tm) / tm
            return ((p - a).dot(d) / per + a.dot(d) / per, v1 - f * (v1 - v0))
        for za, zb in zip(cuts[:-1], cuts[1:]):
            if zb - za < 1e-5: continue
            # (the row's v: its bottom on the strip's bottom unless the row starts mid-tile)
            fa = (za - math.floor(za / tm + 1e-6) * tm) / tm if v0 is not None else 0
            fb = fa + (zb - za) / tm if v0 is not None else 0
            sa0, sa1 = span(za); sb0, sb1 = span(zb)
            # the solid pieces of this row: the full span minus the holes it crosses
            blocked = sorted((h[0], h[1]) for h in holes if h[2] < zb - 1e-6 and h[3] > za + 1e-6)
            pieces = []; s = -1e9
            for h0, h1 in blocked + [(1e9, 1e9)]:
                pieces.append((s, h0)); s = max(s, h1)
            for p0, p1 in pieces:
                A0, A1 = max(p0, sa0), min(p1, sa1); B0, B1 = max(p0, sb0), min(p1, sb1)
                if A1 - A0 < 1e-5 and B1 - B0 < 1e-5: continue
                Pa0, Pa1 = a + d * A0 + UP * za, a + d * A1 + UP * za
                Pb1, Pb0 = a + d * B1 + UP * zb, a + d * B0 + UP * zb
                if v0 is None:
                    c = tuple(r['uv_center']); uvs = [c] * 4
                else:
                    g = lambda p, f: ((p - a).dot(d) / per + a.dot(d) / per, v1 - f * (v1 - v0))
                    uvs = [g(Pa0, fa), g(Pa1, fa), g(Pb1, fb), g(Pb0, fb)]
                self.add([Pa0, Pa1, Pb1, Pb0], uvs, reg, part)

    def roof(self, bl, br, tl, tr, reg, part='roof'):
        """a tiled roof plane from its eave (bl, br) up to its top edge (tl, tr; one point for a hip end), in rows along
        the slope from the eave"""
        bl, br, tl, tr = map(Vector, (bl, br, tl, tr))
        r = self.region(reg)
        ax = (br - bl).normalized()
        mid_b, mid_t = (bl + br) / 2, (tl + tr) / 2
        S = (mid_t - mid_b).length
        if self.wrap and r['kind'] == 'tile':   # (one polygon; uv.y = -rows up the slope from the eave)
            sd = mid_t - mid_b; sd = sd - ax * sd.dot(ax); sd.normalize()
            g = lambda q: (q.dot(ax) / r['u_period_m'], -(q - bl).dot(sd) / r['tile_m'])
            self.add([bl, br, tr, tl], [g(bl), g(br), g(tr), g(tl)], reg, part); return
        if r['kind'] == 'swatch':
            self.add([bl, br, tr, tl], [tuple(r['uv_center'])] * 4, reg, part); return
        tm, per = r['tile_m'], r['u_period_m']; _, v0, _, v1 = r['uv']
        s = 0.0
        while s < S - 1e-5:
            sn = min(S, s + tm); fa, fb = 0.0, (sn - s) / tm
            A, B = bl.lerp(tl, s / S), br.lerp(tr, s / S); C, D = br.lerp(tr, sn / S), bl.lerp(tl, sn / S)
            g = lambda q, f: (q.dot(ax) / per, v1 - f * (v1 - v0))
            self.add([A, B, C, D], [g(A, fa), g(B, fa), g(C, fb), g(D, fb)], reg, part)
            s = sn

    # ------------------------------------------------------------------ finishing
    def tris(self):
        return sum(len(c) - 2 for c, _, _ in self.faces)

    def tris_by_part(self):
        out = {}
        for c, _, p in self.faces:
            out[p] = out.get(p, 0) + len(c) - 2
        return dict(sorted(out.items(), key=lambda kv: -kv[1]))

    # parts that cast the vertex AO: the big shapes only. Small details (casings, sills, reveals, the base band) would
    # darken every wall corner beside them, and a wall face is shaded only at its corners, so the shade would spread
    # across the whole face (their own shading is in the atlas's baked AO).
    OCCLUDERS = {'wall', 'roof', 'eave', 'porch', 'porch_roof', 'porch_post', 'chimney', 'steps', 'misc'}

    def build(self, name, tint, ao_rays=40, ao_dist=3.0, ao_strength=0.8):
        """assemble the faces into one mesh and bake the corner shade into vertex colour. No Blender: the same steps the
        Blender tool took (weld corners at 0.1 mm; a face made twice or with a repeated corner gets corners of its own;
        40 rays from every corner against the big shapes and the ground; smooth only across edges under 35 degrees)."""
        verts, vmap, polys, seen = [], {}, [], set()
        def vert(co, weld=True):
            k = tuple(round(c, 4) for c in co)
            if weld and k in vmap: return vmap[k]
            verts.append(tuple(float(x) for x in np.asarray(tuple(co), np.float32)))   # (32-bit, as a mesh keeps them)
            if weld: vmap[k] = len(verts) - 1
            return len(verts) - 1
        for corners, reg, part in self.faces:
            vs = [vert(c) for c, _ in corners]
            if len(set(vs)) < 3: continue
            if len(set(vs)) < len(vs) or frozenset(vs) in seen:   # (the same face twice, e.g. both faces of a strip)
                vs = [vert(c, False) for c, _ in corners]
            seen.add(frozenset(vs))
            rr = self.R[reg]; strip = (rr['uv'][1], rr['uv'][3]) if (self.wrap and rr['kind'] == 'tile') else (0.0, 0.0)
            polys.append({'v': vs, 'uv': [(float(uv[0]), float(uv[1])) for _, uv in corners], 'strip': strip, 'reg': reg, 'part': part,
                          'uv2': [(float(uv[2]), float(uv[3])) if len(uv) > 2 else None for _, uv in corners]})   # (a corner given as (u, v, u2, v2): the new kit's window faces)
        V = np.array(verts, np.float64).reshape(-1, 3)
        for p in polys:
            p['n'] = _poly_normal(V[p['v']]); p['cen'] = V[p['v']].mean(0)
        # the corner shade: rays against the big shapes and the ground
        tri = []
        for corners, reg, part in self.faces:
            if part in self.OCCLUDERS:
                c = [tuple(q) for q, _ in corners]
                tri += [(c[0], c[i], c[i + 1]) for i in range(1, len(c) - 1)]
        caster = RayCaster(np.array(tri, np.float64).reshape(-1, 3, 3))
        rnd = random.Random(7); dirs = []
        while len(dirs) < ao_rays:
            a_, b_ = rnd.random(), rnd.random(); rr = math.sqrt(a_); t = 2 * math.pi * b_
            dirs.append((rr * math.cos(t), rr * math.sin(t), math.sqrt(1 - a_)))
        dirs = np.array(dirs); cache, order = {}, []
        for p in polys:
            n = p['n']; kn = tuple(round(float(c), 2) for c in np.asarray(n, np.float32))
            p['aok'] = []
            for vi in p['v']:
                k = (tuple(round(c, 3) for c in verts[vi]), kn); p['aok'].append(k)
                if k not in cache:
                    d = p['cen'] - V[vi]; ln = math.sqrt(float(d.dot(d)))
                    cache[k] = len(order); order.append((V[vi] + n * 0.02 + (d / ln if ln > 1e-17 else d) * 0.02, n))
        hits = np.zeros(len(order))
        for i, (o, n) in enumerate(order):
            f = track_z(n); w = np.array([f(d) for d in dirs])
            ground = (w[:, 2] < -1e-4) & (o[2] / -np.where(w[:, 2] < -1e-4, w[:, 2], -1.0) < ao_dist)
            hits[i] = ground.sum() + caster.count(o, w[~ground], ao_dist)
        ao = 1.0 - ao_strength * hits / len(dirs)
        for p in polys:
            t = tint.get(p['reg'], tint.get('*', (1, 1, 1)))
            p['col'] = [(t[0] * ao[cache[k]], t[1] * ao[cache[k]], t[2] * ao[cache[k]], 1.0) for k in p['aok']]
        _corner_normals(V, polys, math.radians(35))
        return {'name': name, 'verts': V, 'polys': polys}


def _poly_normal(P):
    """a polygon's normal the way Blender takes it: a triangle's cross product, a quad's crossed diagonals, Newell's sum
    for more corners"""
    if len(P) == 3: n = np.cross(P[1] - P[0], P[2] - P[0])
    elif len(P) == 4: n = np.cross(P[0] - P[2], P[1] - P[3])
    else:
        Q = np.roll(P, -1, 0); n = np.array([((P[:, 1] - Q[:, 1]) * (P[:, 2] + Q[:, 2])).sum(), ((P[:, 2] - Q[:, 2]) * (P[:, 0] + Q[:, 0])).sum(), ((P[:, 0] - Q[:, 0]) * (P[:, 1] + Q[:, 1])).sum()])
    ln = math.sqrt(float(n.dot(n)))
    return n / ln if ln > 1e-17 else np.array([0.0, 0.0, 1.0])


def _corner_normals(V, polys, angle):
    """each corner's normal: its face's own, blended (weighted by the corner's angle) with the faces it meets across
    edges bent less than `angle`. An edge with one face, three or more, or two faces wound against each other is sharp."""
    edges = {}
    for fi, p in enumerate(polys):
        vs = p['v']
        for i in range(len(vs)):
            a, b = vs[i], vs[(i + 1) % len(vs)]
            edges.setdefault((min(a, b), max(a, b)), []).append((fi, a < b))
    cosa = math.cos(angle); smooth = set()
    for e, fs in edges.items():
        if len(fs) == 2 and fs[0][1] != fs[1][1] and fs[0][0] != fs[1][0] and float(polys[fs[0][0]]['n'].dot(polys[fs[1][0]]['n'])) >= cosa:
            smooth.add(e)
    at = {}   # vertex -> [(face, corner number)]
    for fi, p in enumerate(polys):
        p['cn'] = [p['n']] * len(p['v'])
        for ci, v in enumerate(p['v']): at.setdefault(v, []).append((fi, ci))
    for v, cs in at.items():
        if len(cs) < 2: continue
        par = list(range(len(cs)))
        def find(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        link = {}
        for k, (fi, ci) in enumerate(cs):
            vs = polys[fi]['v']
            for w in (vs[ci - 1], vs[(ci + 1) % len(vs)]):
                e = (min(v, w), max(v, w))
                if e in smooth:
                    if e in link: par[find(k)] = find(link[e])
                    else: link[e] = k
        groups = {}
        for k in range(len(cs)): groups.setdefault(find(k), []).append(k)
        for g in groups.values():
            if len(g) < 2: continue
            acc = np.zeros(3)
            for k in g:
                fi, ci = cs[k]; vs = polys[fi]['v']
                a = V[vs[ci - 1]] - V[v]; b = V[vs[(ci + 1) % len(vs)]] - V[v]
                la, lb = math.sqrt(float(a.dot(a))), math.sqrt(float(b.dot(b)))
                if la < 1e-12 or lb < 1e-12: continue
                acc += polys[fi]['n'] * math.acos(max(-1.0, min(1.0, float(a.dot(b)) / (la * lb))))
            ln = math.sqrt(float(acc.dot(acc)))
            if ln < 1e-12: continue
            for k in g:
                fi, ci = cs[k]; polys[fi]['cn'][ci] = acc / ln


class RayCaster:
    """ray casts against a set of triangles, in numpy (what Blender's BVHTree did for the baked shade). count(o, dirs,
    dist): how many of the unit directions from o hit a triangle within dist. Both sides of a triangle stop a ray.
    Triangles farther from o than dist are left out before the test, so a tall tower costs no more than a house."""
    def __init__(self, T):
        self.T = T
        if len(T):
            self.lo = T.min(1); self.hi = T.max(1)
            self.e1 = T[:, 1] - T[:, 0]; self.e2 = T[:, 2] - T[:, 0]

    def count(self, o, D, dist):
        if not len(self.T) or not len(D): return 0
        gap = np.maximum(np.maximum(self.lo - o, o - self.hi), 0.0)
        near = (gap * gap).sum(1) <= dist * dist
        if not near.any(): return 0
        v0, e1, e2 = self.T[near, 0], self.e1[near], self.e2[near]
        P = np.cross(D[:, None, :], e2[None, :, :])            # rays x triangles x 3
        det = (P * e1[None]).sum(2)
        ok = np.abs(det) > 1e-12
        inv = 1.0 / np.where(ok, det, 1.0)
        tv = (o - v0)[None]
        u = (P * tv).sum(2) * inv
        Q = np.cross(tv, e1[None])
        v = (Q * D[:, None, :]).sum(2) * inv
        t = (Q * e2[None]).sum(2) * inv
        hit = ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t >= -1e-9) & (t <= dist)   # (a ray that starts on a triangle is stopped by it, as in Blender)
        return int(hit.any(1).sum())


# ---------------------------------------------------------------------- glb out (the kit's layout: one mesh, one material)
def quarter_material(texset, out_path):
    """the quarter set's material: colour (its alpha is roughness - the game's material reads it; glTF ignores it in
    OPAQUE mode), normal, emissive (night glow, raised at night as the kit's emissiveFactor note says); no ORM"""
    rel = lambda r: os.path.relpath('%s_%s.png' % (texset, r), os.path.dirname(os.path.abspath(out_path)))
    return {'materials': [{'name': os.path.basename(texset), 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0.0, 'roughnessFactor': 0.85},
                           'normalTexture': {'index': 1}, 'emissiveTexture': {'index': 2}, 'emissiveFactor': [0, 0, 0], 'alphaMode': 'OPAQUE',
                           'extras': {'roughness': 'colour alpha', 'ao': 'vertex colour (COLOR_0) x region tint', 'night_glow': 'emissiveTexture'}}],
            'textures': [{'sampler': 0, 'source': i} for i in range(3)],
            'images': [{'uri': rel(r), 'mimeType': 'image/png'} for r in ('color', 'normal', 'emissive')],
            'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}]}


def one_material(texset, out_path, wrap=False):
    """the NEW kit's material: ONE colour read (kit_one.gdshader; with wrap the textureGrad variant kit_one_wrap.gdshader).
    The colour's alpha is the night light (glTF ignores it in OPAQUE mode). Vertex colour = tint x baked shade."""
    rel = os.path.relpath(texset + '_color.png', os.path.dirname(os.path.abspath(out_path))).replace(os.sep, '/')
    return {'materials': [{'name': 'nk_' + os.path.basename(texset) + ('_wrap' if wrap else ''), 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0.0, 'roughnessFactor': 1.0},
                           'alphaMode': 'OPAQUE', 'extras': {'shader': 'kit_one_wrap.gdshader' if wrap else 'kit_one.gdshader', 'reads': 1, 'night_light': 'colour alpha', 'shade': 'vertex colour (COLOR_0)'}}],
            'textures': [{'sampler': 0, 'source': 0}], 'images': [{'uri': rel, 'mimeType': 'image/png'}],
            'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}]}


def _template_material(glb, out_path=None):
    """the kit glb's material, its image paths made relative to where the new glb goes"""
    b = open(glb, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n])
    mat = {k: j[k] for k in ('materials', 'textures', 'images', 'samplers') if k in j}
    if out_path:
        for im in mat.get('images', []):
            if 'uri' in im:
                src = os.path.normpath(os.path.join(os.path.dirname(glb), im['uri']))
                im['uri'] = os.path.relpath(src, os.path.dirname(os.path.abspath(out_path)))
    return mat


def _write(path, P, N=None, T=None, UV=None, C=None, I=None, mat=None, name='mesh', UV2=None, extras=None, nodes=None):
    """extras: a dict written as the mesh node's glTF extras; nodes: more nodes [{'name', 'translation', 'extras'...}] put
    in the scene beside the mesh (the marks: see ag_marks.py)"""
    bufs, acc, views = [], [], []
    def add(arr, comp, typ, target=None, minmax=False):
        a = np.ascontiguousarray(arr); off = sum(len(x) for x in bufs); pad = (-off) % 4
        if pad: bufs.append(b'\0' * pad); off += pad
        raw = a.tobytes(); bufs.append(raw)
        v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)}
        if target: v['target'] = target
        views.append(v)
        d = {'bufferView': len(views) - 1, 'componentType': comp, 'count': int(len(a)), 'type': typ}
        if minmax: d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        acc.append(d); return len(acc) - 1
    attrs = {'POSITION': add(P.astype(np.float32), 5126, 'VEC3', 34962, True)}
    if N is not None: attrs['NORMAL'] = add(N.astype(np.float32), 5126, 'VEC3', 34962)
    if T is not None: attrs['TANGENT'] = add(T.astype(np.float32), 5126, 'VEC4', 34962)
    if UV is not None: attrs['TEXCOORD_0'] = add(UV.astype(np.float32), 5126, 'VEC2', 34962)
    if UV2 is not None and len(UV2): attrs['TEXCOORD_1'] = add(UV2.astype(np.float32), 5126, 'VEC2', 34962)
    if C is not None: attrs['COLOR_0'] = add(C.astype(np.float32), 5126, 'VEC4', 34962)
    big = len(P) > 65535
    idx = add(I.astype(np.uint32 if big else np.uint16), 5125 if big else 5123, 'SCALAR', 34963)
    prim = {'attributes': attrs, 'indices': idx, 'mode': 4}
    j = {'asset': {'version': '2.0', 'generator': 'coronado assetgen'}, 'scene': 0, 'scenes': [{'nodes': [0]}],
         'nodes': [{'mesh': 0, 'name': name}], 'meshes': [{'name': name, 'primitives': [prim]}], 'accessors': acc, 'bufferViews': views}
    if mat:
        j.update(json.loads(json.dumps(mat))); prim['material'] = 0
    if extras: j['nodes'][0]['extras'] = extras
    for nd in nodes or []:
        j['nodes'].append(nd); j['scenes'][0]['nodes'].append(len(j['nodes']) - 1)
    blob = b''.join(bufs); blob += b'\0' * ((-len(blob)) % 4)
    j['buffers'] = [{'byteLength': len(blob)}]
    js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * ((-len(js)) % 4)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<I4s', len(js), b'JSON') + js +
                           struct.pack('<I4s', len(blob), b'BIN\0') + blob)


def b2g(v):
    return (v[0], v[2], -v[1])


def triangulate(P):
    """a planar polygon's triangles (corner numbers): a triangle as it is, a quad on its 0-2 diagonal unless that
    diagonal lies outside it, more corners by cutting ears"""
    n = len(P)
    if n == 3: return [(0, 1, 2)]
    nrm = _poly_normal(P)
    if n == 4:
        if float(np.cross(P[1] - P[0], P[2] - P[0]).dot(nrm)) < -1e-12 or float(np.cross(P[2] - P[0], P[3] - P[0]).dot(nrm)) < -1e-12:
            return [(0, 1, 3), (1, 2, 3)]
        return [(0, 1, 2), (0, 2, 3)]
    idx = list(range(n)); out = []
    def inside(a, b, c, q):
        return all(float(np.cross(y - x, q - x).dot(nrm)) > 1e-12 for x, y in ((a, b), (b, c), (c, a)))
    while len(idx) > 3:
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            if float(np.cross(P[i1] - P[i0], P[i2] - P[i1]).dot(nrm)) <= 1e-12: continue   # (a reflex or straight corner)
            if any(inside(P[i0], P[i1], P[i2], P[j]) for j in idx if j not in (i0, i1, i2)): continue
            out.append((i0, i1, i2)); idx.pop(k); break
        else:   # (nothing to cut: a degenerate polygon - fan what is left)
            out += [(idx[0], idx[i], idx[i + 1]) for i in range(1, len(idx) - 1)]; idx = idx[:3]; return out
    out.append(tuple(idx)); return out


def _tangent(P, UV, tris):
    """a face's tangent (the direction u grows along it) and the sign of its uv's winding, from its first triangle whose
    uv has an area; a face on one uv point (a swatch) gets (1, 0, 0), -1, as the Blender tool gave"""
    for a, b, c in tris:
        d1, d2 = P[b] - P[a], P[c] - P[a]; s1, t1 = UV[b][0] - UV[a][0], UV[b][1] - UV[a][1]; s2, t2 = UV[c][0] - UV[a][0], UV[c][1] - UV[a][1]
        area = s1 * t2 - s2 * t1
        if abs(area) > 1e-12 and float(np.cross(d1, d2).dot(np.cross(d1, d2))) > 1e-20:
            return (d1 * t2 - d2 * t1) * (1.0 if area > 0 else -1.0), (1.0 if area > 0 else -1.0)
    return None, -1.0


def corners(ob, lean=False):
    """a built model -> its vertex arrays (P, N, T, UV, C, UV2, I), corners welded where all of them agree. lean (the new
    kit): no tangent in the key (there is no normal map)."""
    V = ob['verts']; verts = {}; Pl, Nl, Tl, Ul, Cl, Il, U2 = [], [], [], [], [], [], []
    for p in ob['polys']:
        P = V[p['v']]; tris = triangulate(P)
        uvb = [(u, 1.0 - v) for u, v in p['uv']]   # (the tangent is taken with v upward, as Blender's uv map had it)
        tg, sign = (None, -1.0) if lean else _tangent(P, uvb, tris)
        for t in tris:
            tri = []
            for ci in t:
                n = p['cn'][ci]
                if tg is None: tc = (1.0, 0.0, 0.0)
                else:
                    tc = tg - n * float(n.dot(tg)); ln = math.sqrt(float(tc.dot(tc))); tc = tuple(tc / ln) if ln > 1e-12 else (1.0, 0.0, 0.0)
                pp = b2g(tuple(P[ci])); nn = b2g(tuple(n)); tt = b2g(tc)
                u = (float(np.float32(p['uv'][ci][0])), float(np.float32(p['uv'][ci][1]))); c = tuple(float(x) for x in np.asarray(p['col'][ci], np.float32)); u2 = tuple(float(x) for x in np.asarray(p['uv2'][ci] if p.get('uv2') and p['uv2'][ci] is not None else p['strip'], np.float32))
                k = (tuple(round(x, 5) for x in pp), tuple(round(float(x), 3) for x in np.asarray(nn, np.float32)), tuple(round(x, 5) for x in u), tuple(round(x, 3) for x in c), tuple(round(x, 6) for x in u2))
                if k not in verts:
                    verts[k] = len(Pl); Pl.append(pp); Nl.append(nn); Tl.append((*tt, sign)); Ul.append(u); Cl.append(c); U2.append(u2)
                tri.append(verts[k])
            Il += tri
    return np.array(Pl), np.array(Nl), np.array(Tl), np.array(Ul), np.array(Cl), np.array(U2), np.array(Il)


def export(ob, path, texset, name, material=None, extras=None, nodes=None):
    """a built model (Mesh.build) -> the kit's glb: POSITION, NORMAL, TANGENT, TEXCOORD_0, TEXCOORD_1 (a tiled face's
    strip), COLOR_0, the quarter set's material (or `material`). extras / nodes: see _write."""
    P, N, T, UV, C, U2, I = corners(ob)
    _write(path, P, N, T, UV, C, I, material or quarter_material(texset, path), name, UV2=U2, extras=extras, nodes=nodes)
    return len(I) // 3, len(P)


def write_scene(path, meshes, mat=None, nodes=None):
    """a glb of several meshes and empty nodes (the new kit: the model, its door leaves, its shadow boxes, its collision,
    its marks). meshes: [{'name', 'P', 'I', and any of 'N', 'UV', 'C', 'UV2'; 'material': True to use `mat`;
    'translation'; 'extras'}]; nodes: [{'name', 'translation', 'extras'}] with no mesh."""
    bufs, acc, views = [], [], []
    def add(arr, comp, typ, target=None, minmax=False):
        a = np.ascontiguousarray(arr); off = sum(len(x) for x in bufs); pad = (-off) % 4
        if pad: bufs.append(b'\0' * pad); off += pad
        raw = a.tobytes(); bufs.append(raw)
        v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)}
        if target: v['target'] = target
        views.append(v)
        d = {'bufferView': len(views) - 1, 'componentType': comp, 'count': int(len(a)), 'type': typ}
        if minmax: d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        acc.append(d); return len(acc) - 1
    j = {'asset': {'version': '2.0', 'generator': 'coronado assetgen'}, 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': []}
    for me in meshes:
        P = np.asarray(me['P'], np.float32).reshape(-1, 3); attrs = {'POSITION': add(P, 5126, 'VEC3', 34962, True)}
        for key, sem, typ in (('N', 'NORMAL', 'VEC3'), ('UV', 'TEXCOORD_0', 'VEC2'), ('UV2', 'TEXCOORD_1', 'VEC2'), ('C', 'COLOR_0', 'VEC4')):
            if me.get(key) is not None and len(me[key]): attrs[sem] = add(np.asarray(me[key], np.float32), 5126, typ, 34962)
        big = len(P) > 65535; I = np.asarray(me['I']).ravel()
        prim = {'attributes': attrs, 'indices': add(I.astype(np.uint32 if big else np.uint16), 5125 if big else 5123, 'SCALAR', 34963), 'mode': 4}
        if me.get('material') and mat: prim['material'] = 0
        j['meshes'].append({'name': me['name'], 'primitives': [prim]})
        nd = {'name': me['name'], 'mesh': len(j['meshes']) - 1}
        if me.get('translation') is not None: nd['translation'] = [float(x) for x in me['translation']]
        if me.get('extras'): nd['extras'] = me['extras']
        j['nodes'].append(nd); j['scenes'][0]['nodes'].append(len(j['nodes']) - 1)
    for nd in nodes or []:
        j['nodes'].append(nd); j['scenes'][0]['nodes'].append(len(j['nodes']) - 1)
    j['accessors'] = acc; j['bufferViews'] = views
    if mat: j.update(json.loads(json.dumps(mat)))
    blob = b''.join(bufs); blob += b'\0' * ((-len(blob)) % 4)
    j['buffers'] = [{'byteLength': len(blob)}]
    js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * ((-len(js)) % 4)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<I4s', len(js), b'JSON') + js +
                           struct.pack('<I4s', len(blob), b'BIN\0') + blob)


def box_mesh(boxes, top_only_walls=False):
    """closed boxes as one triangle mesh (P, I) in the glb's frame. top_only_walls: four walls and a top, no bottom (a
    shadow box: 10 triangles)"""
    P, I = [], []
    for lo, hi in boxes:
        (x0, y0, z0), (x1, y1, z1) = lo, hi; base = len(P)
        for z in (z0, z1):
            for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)): P.append(b2g((x, y, z)))
        F = ((4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7))
        if not top_only_walls: F = ((0, 2, 1), (0, 3, 2)) + F
        for f in F: I += [base + f[0], base + f[1], base + f[2]]
    return np.array(P, np.float32).reshape(-1, 3), np.array(I)


_CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
_NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def read_glb(path):
    """a glb -> (its json, [{'name', 'attrs': {POSITION...: array}, 'index': array, 'node': the node's json}] for each
    mesh primitive). Reads what this tool and the kit write: one binary chunk, plain accessors."""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bin_ = b[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = _NC[a['type']]; dt = np.dtype(_CT[a['componentType']])
        off = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0)
        if st and st != k * dt.itemsize:
            raw = np.frombuffer(bin_, np.uint8, st * (a['count'] - 1) + k * dt.itemsize, off)
            arr = np.stack([np.frombuffer(raw[i * st:i * st + k * dt.itemsize].tobytes(), dt) for i in range(a['count'])])
        else:
            arr = np.frombuffer(bin_, dt, a['count'] * k, off).reshape(-1, k)
        if a.get('normalized') and dt.kind in 'ui': arr = arr.astype(np.float64) / np.iinfo(dt).max
        return arr
    out = []
    for nd in j.get('nodes', []):
        if 'mesh' not in nd: continue
        me = j['meshes'][nd['mesh']]
        for pr in me['primitives']:
            out.append({'name': nd.get('name', me.get('name', '')), 'node': nd, 'attrs': {k: acc(i) for k, i in pr['attributes'].items()},
                        'index': acc(pr['indices']).ravel() if 'indices' in pr else None})
    return j, out


def export_col(boxes, path, name='col'):
    """collision: the kit's layout - a mesh named col of closed boxes"""
    P, I = [], []
    for lo, hi in boxes:
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        base = len(P)
        for z in (z0, z1):
            for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                P.append(b2g((x, y, z)))
        for f in ((0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)):
            I += [base + f[0], base + f[1], base + f[2]]
    _write(path, np.array(P, dtype=np.float32), I=np.array(I), name=name)
