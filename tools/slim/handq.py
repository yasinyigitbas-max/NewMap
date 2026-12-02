"""Hand-built quarter models (Yasin, 2 Dec 2026: "do the quarter at existing assets hand corrected too - the first quarter
cut distorted shapes too much"). A building at a quarter of its triangles, made the way a modeller would make it, on the
same atlas as its near model: solid walls (no holes), windows, doors, shutters and vents as flat cards on them, the roof
and the porch kept in full shape, small trims kept only where they read (corner boards, sills, gutters, downspouts).
  blender -b -P tools/slim/handq.py -- <out_dir> <name> [...]       (names: house, tower)
Writes <out_dir>/<name>_quarter.bin/.json (slim.py's format) and .glb; the wall colours come from the near model's
vertex colours, region by region (the kit tints its neutral walls that way); the AO is cast like the kit's (rays against
the model and the ground) and multiplied in.
Frame: Blender's (x right, -y front, z up), as the near model imports. Each builder's numbers were read off its near model
(tools/slim region read-out: every face's atlas region and where it sits)."""
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slim

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
K = os.path.join(ROOT, 'assets/coronado_kit')
UP = Vector((0, 0, 1))


class Q:
    def __init__(self, layout):
        self.R = json.load(open(layout))['regions']
        self.faces = []   # (corners [(co, uv)], region)

    # ---- UVs (glTF v: rows from the top; strips: the top of a row is v0, its bottom v1) ----
    def uv_rect(self, reg):
        return self.R[reg]['uv']

    def uv_swatch(self, reg):
        c = self.R[reg]['uv_center']; return (c[0], c[1])

    def add(self, pts, uvs, reg):
        self.faces.append(([(Vector(p), uv) for p, uv in zip(pts, uvs)], reg))

    def quad(self, bl, br, tr, tl, reg, uvs=None):
        """corners counter-clockwise seen from outside; uvs default: the swatch, or the card's rectangle"""
        r = self.R[reg]
        if uvs is None:
            if r['kind'] == 'swatch':
                uvs = [self.uv_swatch(reg)] * 4
            else:
                u0, v0, u1, v1 = r['uv']; uvs = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
        self.add([bl, br, tr, tl], uvs, reg)

    # ---- pieces ----
    def card(self, c, n, w, h, reg, off=0.012, flip_u=False):
        """a flat opening card (window, door, shutter, vent) centred at c on a wall facing n"""
        n = Vector(n).normalized(); rt = UP.cross(n).normalized(); c = Vector(c) + n * off
        bl = c - rt * w / 2 - UP * h / 2; br = c + rt * w / 2 - UP * h / 2
        u0, v0, u1, v1 = self.uv_rect(reg)
        if flip_u: u0, u1 = u1, u0
        self.quad(bl, br, br + UP * h, bl + UP * h, reg, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)])

    def strip_card(self, a, b, z0, z1, reg, both=True):
        """a stretch trim (porch rail) as a card from a to b, seen from both sides"""
        a = Vector(a); b = Vector(b); L = (b - a).length
        r = self.R[reg]; u1 = L / r.get('u_period_m', 8.0)
        _, v0, _, v1 = r['uv']
        A0 = Vector((a.x, a.y, z0)); B0 = Vector((b.x, b.y, z0))
        self.quad(A0, B0, B0 + UP * (z1 - z0), A0 + UP * (z1 - z0), reg, [(0, v1), (u1, v1), (u1, v0), (0, v0)])
        if both:
            self.quad(B0, A0, A0 + UP * (z1 - z0), B0 + UP * (z1 - z0), reg, [(u1, v1), (0, v1), (0, v0), (u1, v0)])

    def wall(self, a, b, z0, z1, reg, peak=None):
        """a tiled wall from a to b (seen from outside: a left, b right), cut into the strip's rows; peak = a gable's apex
        height over the middle (the top then runs from z1 at the ends up to it)"""
        a = Vector((a[0], a[1], 0)); b = Vector((b[0], b[1], 0))
        r = self.R[reg]; tm = r['tile_m']; per = r['u_period_m']; _, v0, _, v1 = r['uv']
        d = (b - a); L = d.length; d.normalize()
        top = peak if peak else z1
        def half_w(z):   # (how far each side of the middle the wall reaches at height z)
            if not peak or z <= z1: return L / 2
            return L / 2 * max(0.0, (peak - z) / (peak - z1))
        mid = (a + b) / 2
        z = z0
        while z < top - 1e-4:
            zn = min(top, (math.floor(z / tm + 1e-6) + 1) * tm)
            if peak and z < z1 < zn: zn = z1
            fa = (z - math.floor(z / tm + 1e-6) * tm) / tm; fb = fa + (zn - z) / tm
            wa, wb = half_w(z), half_w(zn)
            pa = [mid - d * wa + UP * z, mid + d * wa + UP * z]; pb = [mid + d * wb + UP * zn, mid - d * wb + UP * zn]
            uv = lambda p, f: (p.dot(d) / per, v1 - f * (v1 - v0))
            if wb < 1e-4:
                self.add([pa[0], pa[1], pb[0]], [uv(pa[0], fa), uv(pa[1], fa), uv(pb[0], fb)], reg)
            else:
                self.add([pa[0], pa[1], pb[0], pb[1]], [uv(pa[0], fa), uv(pa[1], fa), uv(pb[0], fb), uv(pb[1], fb)], reg)
            z = zn

    def roof(self, bl, br, tl, tr, reg):
        """a tiled roof plane from its eave (bl, br) up to its ridge (tl, tr), cut into rows along the slope"""
        bl, br, tl, tr = map(Vector, (bl, br, tl, tr))
        r = self.R[reg]; tm = r['tile_m']; per = r['u_period_m']; _, v0, _, v1 = r['uv']
        S = (tl - bl).length; n = max(1, math.ceil(S / tm - 1e-6))
        ax = (br - bl).normalized()
        s = 0.0
        while s < S - 1e-4:
            sn = min(S, s + tm); fa, fb = 0.0, (sn - s) / tm
            p = lambda t, k: bl.lerp(tl, t / S) if k == 0 else br.lerp(tr, t / S)
            A, B, C, D = p(s, 0), p(s, 1), p(sn, 1), p(sn, 0)
            uv = lambda q, f: (q.dot(ax) / per, v1 - f * (v1 - v0))
            self.add([A, B, C, D], [uv(A, fa), uv(B, fa), uv(C, fb), uv(D, fb)], reg)
            s = sn

    def box(self, lo, hi, reg, sides='+x -x +y -y +z'):
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        V = lambda x, y, z: Vector((x, y, z))
        F = {'-y': (V(x0, y0, z0), V(x1, y0, z0), V(x1, y0, z1), V(x0, y0, z1)),
             '+y': (V(x1, y1, z0), V(x0, y1, z0), V(x0, y1, z1), V(x1, y1, z1)),
             '+x': (V(x1, y0, z0), V(x1, y1, z0), V(x1, y1, z1), V(x1, y0, z1)),
             '-x': (V(x0, y1, z0), V(x0, y0, z0), V(x0, y0, z1), V(x0, y1, z1)),
             '+z': (V(x0, y0, z1), V(x1, y0, z1), V(x1, y1, z1), V(x0, y1, z1)),
             '-z': (V(x0, y1, z0), V(x1, y1, z0), V(x1, y0, z0), V(x0, y0, z0))}
        for s in sides.split():
            self.quad(*F[s], reg)

    # ---- the finished mesh ----
    def build(self, name, tint, ao_rays=48, ao_dist=3.0):
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UV'); cl = bm.loops.layers.float_color.new('Color')
        vmap = {}
        def vert(co):
            k = tuple(round(c, 4) for c in co)
            if k not in vmap: vmap[k] = bm.verts.new(co)
            return vmap[k]
        made = []
        for corners, reg in self.faces:
            vs = [vert(c) for c, _ in corners]
            if len(set(vs)) < 3: continue
            try:
                f = bm.faces.new(vs)
            except ValueError:   # (the same face twice: a card on both sides)
                f = bm.faces.new([bm.verts.new(c) for c, _ in corners])
            for l, (_, uv) in zip(f.loops, corners):
                l[uvl].uv = (uv[0], 1.0 - uv[1])   # (glTF v down; Blender v up)
            made.append((f, reg))
        bm.normal_update()
        tree = BVHTree.FromBMesh(bm)
        rnd = random.Random(7); dirs = []
        while len(dirs) < ao_rays:   # (cosine-weighted directions about +z, turned to each face's normal)
            a, b = rnd.random(), rnd.random(); r = math.sqrt(a); t = 2 * math.pi * b
            dirs.append(Vector((r * math.cos(t), r * math.sin(t), math.sqrt(1 - a))))
        cache = {}
        for f, reg in made:
            n = f.normal; q = n.to_track_quat('Z', 'Y')
            for l in f.loops:
                k = (tuple(round(c, 3) for c in l.vert.co), tuple(round(c, 2) for c in n))
                if k not in cache:
                    o = l.vert.co + n * 0.03 + (f.calc_center_median() - l.vert.co).normalized() * 0.03
                    hit = 0
                    for d in dirs:
                        w = q @ d
                        if w.z < -1e-4 and o.z / -w.z < ao_dist: hit += 1; continue   # (the ground)
                        if tree.ray_cast(o, w, ao_dist)[0] is not None: hit += 1
                    cache[k] = 1.0 - 0.8 * hit / len(dirs)
                ao = cache[k]; t = tint.get(reg, (1, 1, 1))
                l[cl] = (t[0] * ao, t[1] * ao, t[2] * ao, 1.0)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        me.set_sharp_from_angle(angle=math.radians(35))
        return ob


def tints(near_glb, layout):
    """each region's average vertex colour on the near model (its wall tint, under its AO)"""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=near_glb)
    ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]
    R = json.load(open(layout))['regions']
    me = ob.data
    ca = me.color_attributes[0]   # (.color: linear, as slim.write reads it and the game gets it)
    uvs = me.uv_layers[0].data
    acc = {}
    for poly in me.polygons:
        li = list(poly.loop_indices)
        u = sum(uvs[i].uv.x for i in li) / len(li) % 1.0; v = 1 - sum(uvs[i].uv.y for i in li) / len(li)
        for k, r in R.items():
            if 'uv' in r and r['uv'][1] - 1e-3 <= v <= r['uv'][3] + 1e-3 and (r['kind'] in ('tile', 'stretch') or r['uv'][0] - 1e-3 <= u <= r['uv'][2] + 1e-3):
                break
            if 'uv_center' in r and abs(u - r['uv_center'][0]) < 0.008 and abs(v - r['uv_center'][1]) < 0.008:
                break
        else:
            continue
        for i in li:
            c = ca.data[i if ca.domain == 'CORNER' else me.loops[i].vertex_index].color
            acc.setdefault(k, []).append((c[0], c[1], c[2]))
    # (the colours hold the near model's AO too: its tint is what its least shaded corners carry - the brightest fifth)
    out = {}
    for k, cs in acc.items():
        cs.sort(key=lambda c: -(c[0] + c[1] + c[2])); top = cs[:max(1, len(cs) // 5)]
        out[k] = tuple(sum(c[j] for c in top) / len(top) for j in range(3))
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    return out


# ---------------------------------------------------------------- the ranch house (ranch_peach)
def house(q):
    W = 'W_stucco'
    # walls: 11 x 8 m, 3.5 m to the plate; the floor and the porch deck at 0.5 m
    q.wall((-5.5, -4.0), (5.5, -4.0), 0, 3.5, W)        # front
    q.wall((5.5, 4.0), (-5.5, 4.0), 0, 3.5, W)          # back
    q.wall((-5.5, 4.0), (-5.5, -4.0), 0, 3.5, W)        # left
    q.wall((5.5, -4.0), (5.5, 4.0), 0, 3.5, W)          # right
    # gable ends (the ridge runs along x): from the plate to just under the roof's apex
    q.wall((-5.5, 4.45), (-5.5, -4.45), 3.5, 3.5, W, peak=5.52)
    q.wall((5.5, -4.45), (5.5, 4.45), 3.5, 3.5, W, peak=5.52)
    # roof: eaves at y +-4.45, 3.68 m; ridge 5.68 m; 0.3 m past the gables
    q.roof((-5.8, -4.45, 3.68), (5.8, -4.45, 3.68), (-5.8, 0, 5.68), (5.8, 0, 5.68), 'R_comp')
    q.roof((5.8, 4.45, 3.68), (-5.8, 4.45, 3.68), (5.8, 0, 5.68), (-5.8, 0, 5.68), 'R_comp')
    # fascia (eaves), rakes (gable edges), soffits under the overhangs
    q.quad((-5.8, -4.45, 3.5), (5.8, -4.45, 3.5), (5.8, -4.45, 3.68), (-5.8, -4.45, 3.68), 'S_white')
    q.quad((5.8, 4.45, 3.5), (-5.8, 4.45, 3.5), (-5.8, 4.45, 3.68), (5.8, 4.45, 3.68), 'S_white')
    for x, s in ((-5.8, -1), (5.8, 1)):
        for y0, y1 in ((-4.45, 0.0), (0.0, 4.45)):
            a, b = (y0, y1) if s > 0 else (y1, y0)
            za = 3.68 + (4.45 - abs(a)) * 2 / 4.45; zb = 3.68 + (4.45 - abs(b)) * 2 / 4.45
            q.quad((x, a, za - 0.18), (x, b, zb - 0.18), (x, b, zb), (x, a, za), 'S_white')
            q.quad((x - s * 0.3, b, zb - 0.18), (x - s * 0.3, a, za - 0.18), (x, a, za - 0.18), (x, b, zb - 0.18), 'S_soffit')
    q.quad((-5.5, -4.0, 3.5), (5.5, -4.0, 3.5), (5.5, -4.45, 3.5), (-5.5, -4.45, 3.5), 'S_soffit')
    q.quad((5.5, 4.0, 3.5), (-5.5, 4.0, 3.5), (-5.5, 4.45, 3.5), (5.5, 4.45, 3.5), 'S_soffit')
    # gutters along both eaves, downspouts at the front corners
    q.box((-5.8, -4.57, 3.54), (5.8, -4.45, 3.66), 'S_white', '-y -z')
    q.box((-5.8, 4.45, 3.54), (5.8, 4.57, 3.66), 'S_white', '+y -z')
    for x in (-5.38, 5.38):
        q.box((x - 0.04, -4.55, 0.0), (x + 0.04, -4.47, 3.55), 'S_white', '-y +x -x')
    # corner boards
    for x, y, nx, ny in ((-5.5, -4.0, -1, -1), (5.5, -4.0, 1, -1), (-5.5, 4.0, -1, 1), (5.5, 4.0, 1, 1)):
        q.quad((x, y + ny * 0.01, 0), (x - nx * 0.14, y + ny * 0.01, 0), (x - nx * 0.14, y + ny * 0.01, 3.5), (x, y + ny * 0.01, 3.5), 'S_white') if nx * ny > 0 else \
            q.quad((x - nx * 0.14, y + ny * 0.01, 0), (x, y + ny * 0.01, 0), (x, y + ny * 0.01, 3.5), (x - nx * 0.14, y + ny * 0.01, 3.5), 'S_white')
        q.quad((x + nx * 0.01, y - ny * 0.14, 0), (x + nx * 0.01, y, 0), (x + nx * 0.01, y, 3.5), (x + nx * 0.01, y - ny * 0.14, 3.5), 'S_white') if nx * ny > 0 else \
            q.quad((x + nx * 0.01, y, 0), (x + nx * 0.01, y - ny * 0.14, 0), (x + nx * 0.01, y - ny * 0.14, 3.5), (x + nx * 0.01, y, 3.5), 'S_white')
    # windows (1 x 1.5 m, sill at 1.4 m) with sills; shutters beside the two front ones
    WIN = [((-4.0, -4.0), (0, -1)), ((4.0, -4.0), (0, -1)), ((-5.5, -1.8), (-1, 0)), ((-5.5, 1.8), (-1, 0)),
           ((5.5, 0.0), (1, 0)), ((-3.0, 4.0), (0, 1)), ((0.3, 4.0), (0, 1))]
    for (x, y), n in WIN:
        q.card((x, y, 2.15), (n[0], n[1], 0), 1.0, 1.5, 'O_win_dh_white')
        n3 = Vector((n[0], n[1], 0)); rt = UP.cross(n3)
        c = Vector((x, y, 1.365)) + n3 * 0.045
        lo = c - rt * 0.55 - n3 * 0.045 - UP * 0.035; hi = c + rt * 0.55 + n3 * 0.045 + UP * 0.035
        q.box(tuple(min(lo[k], hi[k]) for k in range(3)), tuple(max(lo[k], hi[k]) for k in range(3)), 'S_white',
              {(0, -1): '-y +z', (0, 1): '+y +z', (-1, 0): '-x +z', (1, 0): '+x +z'}[n])
    for x in (-4.765, -3.235, 3.235, 4.765):
        q.card((x, -4.0, 2.15), (0, -1, 0), 0.45, 1.5, 'O_shutter', off=0.03)
    q.card((3.0, 4.0, 2.475), (0, 1, 0), 0.76, 0.75, 'O_small_white')
    q.card((1.4, -4.0, 1.55), (0, -1, 0), 1.0, 2.1, 'O_door_white')
    q.card((2.25, -4.0, 2.25), (0, -1, 0), 0.26, 0.4, 'O_lamp', off=0.05)
    q.card((0.55, -4.0, 2.025), (0, -1, 0), 0.4, 0.15, 'O_number', off=0.02)
    q.card((-5.5, 0.0, 4.05), (-1, 0, 0), 0.6, 0.4, 'O_vent'); q.card((5.5, 0.0, 4.05), (1, 0, 0), 0.6, 0.4, 'O_vent')
    q.card((-5.5, 0.0, 0.28), (-1, 0, 0), 0.4, 0.2, 'O_vent')
    # porch: deck, two steps, two posts, side and front rails, its own gable roof
    q.box((0.2, -5.8, 0.0), (2.6, -4.0, 0.5), 'S_concrete', '-y +x -x'); q.quad((0.2, -5.8, 0.5), (2.6, -5.8, 0.5), (2.6, -4.0, 0.5), (0.2, -4.0, 0.5), 'S_deck')
    q.box((0.8, -6.4, 0.0), (2.0, -5.8, 0.17), 'S_concrete', '-y +x -x +z')
    q.box((0.8, -6.1, 0.17), (2.0, -5.8, 0.34), 'S_concrete', '-y +x -x +z')
    for x in (0.35, 2.45):
        q.box((x - 0.09, -5.74, 0.5), (x + 0.09, -5.56, 3.1), 'S_white', '-y +y +x -x')
    q.strip_card((0.35, -5.56, 0), (0.35, -4.02, 0), 0.5, 1.45, 'T_rail')
    q.strip_card((2.45, -4.02, 0), (2.45, -5.56, 0), 0.5, 1.45, 'T_rail')
    q.strip_card((0.44, -5.6, 0), (0.75, -5.6, 0), 0.5, 1.45, 'T_rail'); q.strip_card((2.05, -5.6, 0), (2.36, -5.6, 0), 0.5, 1.45, 'T_rail')
    # its roof: a low shed from the wall out over the posts, fascia round its three open edges, the soffit under it
    q.roof((0.05, -6.05, 3.12), (2.75, -6.05, 3.12), (0.05, -4.0, 3.36), (2.75, -4.0, 3.36), 'R_comp')
    q.box((0.05, -6.05, 2.96), (2.75, -4.0, 3.12), 'S_white', '-y +x -x')
    q.quad((0.05, -4.0, 2.96), (2.75, -4.0, 2.96), (2.75, -6.05, 2.96), (0.05, -6.05, 2.96), 'S_soffit')
    # chimney: brick from the roof up, a concrete cap
    for a, b in (((2.95, 0.85), (3.65, 0.85)), ((3.65, 0.85), (3.65, 1.55)), ((3.65, 1.55), (2.95, 1.55)), ((2.95, 1.55), (2.95, 0.85))):
        q.wall(a, b, 4.95, 6.0, 'W_brick')
    q.box((2.9, 0.8, 6.0), (3.7, 1.6, 6.18), 'S_concrete')


# ---------------------------------------------------------------- the glass tower (twr_glass)
def tower(q):
    H = 12.0   # (half the footprint: 24 x 24 m; the roof at 54.3 m)
    D = 0.08   # (the glass sits this far into the wall)
    for n in ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)):
        n = Vector(n); rt = UP.cross(n); c = n * H
        P = lambda s, z, d=0.0: c + rt * s + UP * z + n * d
        Q4 = lambda a, b, cc, dd, reg: q.quad(a, b, cc, dd, reg)
        # ground floor (0 - 3.55 m): the tiled stucco, seen close up; glass panels and doors on it as cards
        q.wall(tuple(P(-H, 0)[:2]), tuple(P(H, 0)[:2]), 0.0, 3.55, 'W_stucco')
        if n.y != 0:
            for s0, s1 in ((-11.0, -3.0), (3.0, 11.0)):
                q.card(P((s0 + s1) / 2, 1.875), n, s1 - s0, 2.75, 'O_glass_plain')
        else:
            q.card(P(0, 1.875), n, 18.0, 2.75, 'O_glass_plain')
        # upper floors: piers either side, a spandrel over each glass band, the bands set in with their reveals
        Q4(P(-H, 3.55), P(-10, 3.55), P(-10, 54.3), P(-H, 54.3), 'S_stucco')
        Q4(P(10, 3.55), P(H, 3.55), P(H, 54.3), P(10, 54.3), 'S_stucco')
        for k in range(17):
            z0 = 3.55 + 3 * k; z1 = z0 + 2.55; z2 = z1 + 0.45 if k < 16 else 54.3
            Q4(P(-10, z1), P(10, z1), P(10, z2), P(-10, z2), 'S_stucco')
            q.quad(P(-10, z0, -D), P(10, z0, -D), P(10, z1, -D), P(-10, z1, -D), 'O_glass_plain')
            Q4(P(-10, z1, -D), P(10, z1, -D), P(10, z1, 0), P(-10, z1, 0), 'S_stucco')     # (head, facing down)
            Q4(P(-10, z0, 0), P(10, z0, 0), P(10, z0, -D), P(-10, z0, -D), 'S_stucco')     # (sill, facing up)
            Q4(P(-10, z0, 0), P(-10, z0, -D), P(-10, z1, -D), P(-10, z1, 0), 'S_stucco')   # (jambs)
            Q4(P(10, z0, -D), P(10, z0, 0), P(10, z1, 0), P(10, z1, -D), 'S_stucco')
        # mullions in the glass bands; corner trims; the parapet's metal cap
        for s in (-5.0, 0.0, 5.0):   # (thin grey mullions, set back in the glass bands' plane)
            Q4(P(s - 0.04, 3.55, -D + 0.01), P(s + 0.04, 3.55, -D + 0.01), P(s + 0.04, 54.3, -D + 0.01), P(s - 0.04, 54.3, -D + 0.01), 'S_metal')
        Q4(P(-H, 0, 0.09), P(-H + 0.24, 0, 0.09), P(-H + 0.24, 54.25, 0.09), P(-H, 54.25, 0.09), 'S_white')
        Q4(P(H - 0.24, 0, 0.09), P(H, 0, 0.09), P(H, 54.25, 0.09), P(H - 0.24, 54.25, 0.09), 'S_white')
        Q4(P(-H - 0.12, 54.22, 0.12), P(H + 0.12, 54.22, 0.12), P(H + 0.12, 54.3, 0.12), P(-H - 0.12, 54.3, 0.12), 'S_metal')
        # penthouse walls with a louvre each
        pc = n * 5.0
        PP = lambda s, z, d=0.0: pc + rt * s + UP * z + n * d
        Q4(PP(-5, 54.3), PP(5, 54.3), PP(5, 58.8), PP(-5, 58.8), 'S_stucco')
        q.card(PP(0, 56.3), n, 0.9, 0.8, 'O_louver')
    q.quad((-H, -H, 54.3), (H, -H, 54.3), (H, H, 54.3), (-H, H, 54.3), 'S_flat')
    q.quad((-5, -5, 58.8), (5, -5, 58.8), (5, 5, 58.8), (-5, 5, 58.8), 'S_flat')
    # rooftop AC unit (louvred sides, dark top)
    for n, c, w in (((0, -1, 0), (-7.0, 6.45, 54.9), 1.6), ((0, 1, 0), (-7.0, 7.55, 54.9), 1.6), ((-1, 0, 0), (-7.8, 7.0, 54.9), 1.1), ((1, 0, 0), (-6.2, 7.0, 54.9), 1.1)):
        q.card(c, n, w, 0.9, 'O_louver', off=0.0)
    q.quad((-7.8, 6.45, 55.35), (-6.2, 6.45, 55.35), (-6.2, 7.55, 55.35), (-7.8, 7.55, 55.35), 'S_black')
    # front entrance: shop door, canopy, two steps, handrails
    q.card((0, -H, 1.8), (0, -1, 0), 2.0, 3.0, 'O_shopdoor')
    q.box((-3.5, -14.0, 3.3), (3.5, -12.0, 3.42), 'T_dark' if 'T_dark' in q.R else 'S_black', '-y +x -x')
    q.quad((-3.5, -14.0, 3.42), (3.5, -14.0, 3.42), (3.5, -12.0, 3.62), (-3.5, -12.0, 3.62), 'S_flat')
    q.quad((-3.5, -12.0, 3.3), (3.5, -12.0, 3.3), (3.5, -14.0, 3.3), (-3.5, -14.0, 3.3), 'S_soffit')
    q.box((-3.0, -14.4, 0.0), (3.0, -12.0, 0.3), 'S_concrete', '-y +x -x +z')
    q.box((-2.9, -14.7, 0.0), (2.9, -14.4, 0.15), 'S_concrete', '-y +x -x +z')
    for x in (-2.86, 2.86):
        q.box((x - 0.025, -14.58, 1.16), (x + 0.025, -12.0, 1.21), 'S_black', '+x -x +z -z')
        q.box((x - 0.025, -14.6, 0.15), (x + 0.025, -14.55, 1.16), 'S_black', '+x -x -y +y')
    # back door, its lamp and steps
    q.card((0, H, 1.4), (0, 1, 0), 1.0, 2.2, 'O_apt_door')
    q.card((0.8, H, 2.7), (0, 1, 0), 0.25, 0.4, 'O_lamp', off=0.05)
    q.box((-0.8, 12.0, 0.0), (0.8, 13.2, 0.3), 'S_concrete', '+y +x -x +z')
    q.box((-0.7, 13.2, 0.0), (0.7, 13.5, 0.15), 'S_concrete', '+y +x -x +z')


BUILDERS = {'tower': (tower, K + '/buildings/urban/twr_glass/tower_twr_glass_near.glb', K + '/textures/city_layout.json'),
            'house': (house, K + '/buildings/houses/ranch_peach/house_ranch_peach_near.glb', K + '/textures/atlas_layout.json')}

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:]
    out = argv[0]; os.makedirs(out, exist_ok=True)
    rep_p = os.path.join(out, 'report.json'); rep = json.load(open(rep_p)) if os.path.exists(rep_p) else {}
    for name in argv[1:]:
        fn, near, layout = BUILDERS[name]
        tint = tints(near, layout)
        tint['S_white'] = tint.get('T_white', (1, 1, 1))   # (the near's S_white faces are mostly the blue shutters' edges)
        q = Q(layout); fn(q)
        ob = q.build(name, tint)
        t, v = slim.write(ob, os.path.join(out, '%s_quarter' % name))
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, '%s_quarter.glb' % name), use_selection=True,
                                  export_tangents=True, export_vertex_color='ACTIVE', export_materials='NONE')
        rep.setdefault(name, {})['quarter'] = {'tris': t, 'verts': v, 'how': 'hand-built'}
        print('HANDQ %-8s tris %d verts %d' % (name, t, v))
        print('TINTS', {k: tuple(round(c, 2) for c in tv) for k, tv in tint.items()})
    json.dump(rep, open(rep_p, 'w'), indent=1)
