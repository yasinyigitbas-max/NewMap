"""assetgen mesh core (Yasin, 2 Dec 2026: "make a hell of an asset generator"). Geometry on the kit's shared atlases, the
way the kit's rules want it (assets/coronado_kit/SPEC.md, textures/atlas_layout.json):
 - tile strips (walls W_*, roofs R_*, decks T_deck...): u wraps freely along the surface (u_period_m), v must stay in the
   strip, so surfaces are cut into rows every tile_m metres, rows aligned to the world grid (walls) or to the eave (roofs);
 - openings (O_*): one card, the whole region on it;
 - swatches (S_*): flat colour, every corner on the swatch's centre;
 - stretch trims (T_white, T_rail...): v across the region, u along the length.
AO: rays from every corner against the model and the ground (the kit's vertex AO), multiplied into the region's tint
(the kit tints its neutral walls by vertex colour). Frame while building: Blender's (x right, -y front, z up, metres);
the glb is glTF's (x, z, -y).
Every face carries a part tag (wall, roof, opening, trim, porch, ...) so checks and reports can count by part."""
import bpy, bmesh, json, math, os, random, struct
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

UP = Vector((0, 0, 1))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KIT = os.path.join(ROOT, 'assets/coronado_kit')
ATLASES = {   # name -> its layout, its quarter texture set (ag_textures.py; city and sign: ag_texmaker.py)
    'bld': (KIT + '/textures/atlas_layout.json', KIT + '/textures_q/bld_q'),
    'city': (KIT + '/textures_q/city_q_layout.json', KIT + '/textures_q/city_q'),   # (the kit city page + the texture maker's band)
    'sign': (KIT + '/textures_q/sign_q_layout.json', KIT + '/textures_q/sign_q'),   # (signs, billboards, neon, statues: ag_signs.py)
}
KIT_LAYOUTS = {'bld': KIT + '/textures/atlas_layout.json', 'city': KIT + '/textures/city_layout.json'}   # (the kit's own: tints_from reads near models by them)


class Mesh:
    def __init__(self, atlas):
        layout, self.texset = ATLASES[atlas]; self.atlas = atlas
        self.R = json.load(open(layout))['regions']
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
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); cl = bm.loops.layers.float_color.new('Col')
        stl = bm.loops.layers.uv.new('Strip')   # (a tiled face's strip (v0, v1) for the shader's wrap; (0, 0) = none)
        vmap = {}
        def vert(co):
            k = tuple(round(c, 4) for c in co)
            if k not in vmap: vmap[k] = bm.verts.new(co)
            return vmap[k]
        made = []
        for corners, reg, part in self.faces:
            vs = [vert(c) for c, _ in corners]
            if len(set(vs)) < 3: continue
            try:
                f = bm.faces.new(vs)
            except ValueError:   # (the same face twice, e.g. both faces of a strip: its own vertices)
                f = bm.faces.new([bm.verts.new(c) for c, _ in corners])
            rr = self.R[reg]; strip = (rr['uv'][1], rr['uv'][3]) if (self.wrap and rr['kind'] == 'tile') else (0.0, 0.0)
            if part.startswith('wheel') and part[5:].isdigit(): strip = (float(part[5:]), 0.0)   # (a car's wheel: its number, for the shader's spin)
            for l, (_, uv) in zip(f.loops, corners):
                l[uvl].uv = (uv[0], 1.0 - uv[1])   # (atlas v from the top; Blender's from the bottom)
                l[stl].uv = strip
            made.append((f, reg))
        bm.normal_update()
        ov, op = [], []
        for corners, reg, part in self.faces:
            if part in self.OCCLUDERS:
                op.append(list(range(len(ov), len(ov) + len(corners)))); ov += [tuple(c) for c, _ in corners]
        tree = BVHTree.FromPolygons(ov, op)
        rnd = random.Random(7); dirs = []
        while len(dirs) < ao_rays:
            a_, b_ = rnd.random(), rnd.random(); rr = math.sqrt(a_); t = 2 * math.pi * b_
            dirs.append(Vector((rr * math.cos(t), rr * math.sin(t), math.sqrt(1 - a_))))
        cache = {}
        for f, reg in made:
            n = f.normal; q = n.to_track_quat('Z', 'Y'); cen = f.calc_center_median()
            for l in f.loops:
                k = (tuple(round(c, 3) for c in l.vert.co), tuple(round(c, 2) for c in n))
                if k not in cache:
                    o = l.vert.co + n * 0.02 + (cen - l.vert.co).normalized() * 0.02
                    hit = 0
                    for dd in dirs:
                        w = q @ dd
                        if w.z < -1e-4 and o.z / -w.z < ao_dist: hit += 1; continue   # (the ground)
                        if tree.ray_cast(o, w, ao_dist)[0] is not None: hit += 1
                    cache[k] = 1.0 - ao_strength * hit / len(dirs)
                t = tint.get(reg, tint.get('*', (1, 1, 1))); ao = cache[k]
                l[cl] = (t[0], t[1], t[2], ao) if getattr(self, 'ao_alpha', False) else (t[0] * ao, t[1] * ao, t[2] * ao, 1.0)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        me.set_sharp_from_angle(angle=math.radians(35))
        return ob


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


def _write(path, P, N=None, T=None, UV=None, C=None, I=None, mat=None, name='mesh', UV2=None):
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
    blob = b''.join(bufs); blob += b'\0' * ((-len(blob)) % 4)
    j['buffers'] = [{'byteLength': len(blob)}]
    js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * ((-len(js)) % 4)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<I4s', len(js), b'JSON') + js +
                           struct.pack('<I4s', len(blob), b'BIN\0') + blob)


def b2g(v):
    return (v[0], v[2], -v[1])


def export(ob, path, texset, name):
    """a built object -> the kit's glb: POSITION, NORMAL, TANGENT, TEXCOORD_0, TEXCOORD_1 (a tiled face's strip), COLOR_0,
    the quarter set's material"""
    me = ob.data; me.calc_tangents(uvmap='UVMap'); me.calc_loop_triangles()
    uv = me.uv_layers['UVMap'].data; col = me.color_attributes['Col'].data; cn = me.corner_normals
    stp = me.uv_layers['Strip'].data if 'Strip' in me.uv_layers else None
    verts = {}; Pl, Nl, Tl, Ul, Cl, Il, U2 = [], [], [], [], [], [], []
    for t in me.loop_triangles:
        tri = []
        for li in t.loops:
            l = me.loops[li]
            p = b2g(me.vertices[l.vertex_index].co); n = b2g(cn[li].vector); tg = b2g(l.tangent)
            u = (uv[li].uv.x, 1.0 - uv[li].uv.y); c = tuple(col[li].color); u2 = tuple(stp[li].uv) if stp else (0.0, 0.0)
            k = (tuple(round(x, 5) for x in p), tuple(round(x, 3) for x in n), tuple(round(x, 5) for x in u), tuple(round(x, 3) for x in c), tuple(round(x, 6) for x in u2))
            if k not in verts:
                verts[k] = len(Pl); Pl.append(p); Nl.append(n); Tl.append((*tg, l.bitangent_sign)); Ul.append(u); Cl.append(c); U2.append(u2)
            tri.append(verts[k])
        Il += tri
    _write(path, np.array(Pl), np.array(Nl), np.array(Tl), np.array(Ul), np.array(Cl), np.array(Il), quarter_material(texset, path), name, UV2=np.array(U2))
    return len(Il) // 3, len(Pl)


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
