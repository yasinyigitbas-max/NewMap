"""Indoor props on page I2 (Yasin 2 Dec: "yes to the texture page, dont use CC0 models"): every prop is built twice in
Blender - a detailed high-poly version (bevels, cushions, stitching, screws, single books and bottles) with procedural
materials (wood grain, vinyl, weave, brushed and powder-coated metal, glazed ceramic) - and a game version under its
triangle cap; the high-poly's colour, normals, AO, roughness and metalness are baked onto the game version's own tile
of page I2. Nothing is downloaded; everything is made here.
Page I2 (assets/coronado_kit/atlases/props_i2_*.png): colour 2048 x 1024, normal 1024 x 512, ORM 512 x 256
(~3.5 MB ASTC 4x4 with mips, streamed with the rooms like page I). Glbs: props/indoor_v2/<group>/prop_<name>_clean_near.glb.
  blender -b --python tools/story/blender/indoor_i2_build.py -- <names,comma,separated> [--samples=N]
Bake layers are kept in <scratch>/i2_layers/*.exr between runs (one prop at a time fills its tile); compose_i2.py
writes the final page from them."""
import bpy, bmesh, sys, os, math, json, struct, random
from mathutils import Vector, Matrix

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OLD = os.path.join(REPO, 'assets/coronado_kit/props/indoor')
NEW = os.path.join(REPO, 'assets/coronado_kit/props/indoor_v2')
LAYERS = os.environ.get('I2_LAYERS', os.path.join(REPO, '..', 'i2_layers'))
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
NAMES = [a for a in ARGS if not a.startswith('--')]
NAMES = NAMES[0].split(',') if NAMES else []
SAMPLES = int(next((a[10:] for a in ARGS if a.startswith('--samples=')), '48'))
CHECK_ONLY = '--check' in ARGS        # build the geometry and run the attachment check; no bake, no export
PW, PH = 2048, 1024

# tiles on page I2 (pixels x, y, w, h): the four big props get 512 x 512, the fridge and the display table 512 x 256,
# the rest 256 x 256
TILES = {
    'booth_bench': (0, 0, 512, 512), 'shop_counter': (512, 0, 512, 512), 'bookcase': (1024, 0, 512, 512), 'office_desk': (1536, 0, 512, 512),
    'drinks_fridge': (0, 512, 512, 256), 'display_table': (512, 512, 512, 256),
    'cafe_chair': (1024, 512, 256, 256), 'side_chair': (1280, 512, 256, 256), 'restaurant_table': (1536, 512, 256, 256), 'cafe_table': (1792, 512, 256, 256),
    'waiting_bench': (0, 768, 256, 256), 'office_chair': (256, 768, 256, 256), 'potted_plant': (512, 768, 256, 256), 'indoor_bin': (768, 768, 256, 256),
    'cash_register': (1024, 768, 256, 256), 'brochure_rack': (1280, 768, 256, 256),
}

# ------------------------------------------------------------------ procedural materials (high-poly only)
def node_mat(name, kind, col, rough=0.5, metal=0.0, axis='Z', scale=1.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; Lk = nt.links
    bs = N['Principled BSDF']
    bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    Lk.new(tc.outputs['Object'], mp.inputs['Vector'])
    if axis == 'X':
        mp.inputs['Rotation'].default_value = (0, math.radians(90), 0)
    elif axis == 'Y':
        mp.inputs['Rotation'].default_value = (math.radians(90), 0, 0)
    c = Vector(col)
    def ramp(fac_out, c0, c1):
        r = N.new('ShaderNodeValToRGB'); Lk.new(fac_out, r.inputs['Fac'])
        r.color_ramp.elements[0].color = (*c0, 1); r.color_ramp.elements[1].color = (*c1, 1)
        return r
    def bump(h_out, strength, dist=0.002):
        b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist
        Lk.new(h_out, b.inputs['Height']); Lk.new(b.outputs['Normal'], bs.inputs['Normal'])
    if kind == 'wood':
        w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'X'      # grain lines run along Z (the long axis)
        w.inputs['Scale'].default_value = 22.0 * scale; w.inputs['Distortion'].default_value = 4.0; w.inputs['Detail'].default_value = 4.0
        w.inputs['Detail Scale'].default_value = 1.5
        mp2 = N.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (1.0, 1.0, 0.08)        # long grain along the axis
        Lk.new(mp.outputs['Vector'], mp2.inputs['Vector']); Lk.new(mp2.outputs['Vector'], w.inputs['Vector'])
        r = ramp(w.outputs['Fac'], c * 0.80, c * 1.06)
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60.0; Lk.new(mp2.outputs['Vector'], nz.inputs['Vector'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.25
        Lk.new(r.outputs['Color'], mx.inputs[6]); Lk.new(nz.outputs['Color'], mx.inputs[7])
        Lk.new(mx.outputs[2], bs.inputs['Base Color'])
        bump(w.outputs['Fac'], 0.05)
    elif kind in ('vinyl', 'leather'):
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900.0; nz.inputs['Detail'].default_value = 2.0
        Lk.new(mp.outputs['Vector'], nz.inputs['Vector'])
        big = N.new('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = 8.0; Lk.new(mp.outputs['Vector'], big.inputs['Vector'])
        r = ramp(big.outputs['Fac'], c * 0.85, c * 1.08); Lk.new(r.outputs['Color'], bs.inputs['Base Color'])
        bump(nz.outputs['Fac'], 0.15, 0.0008)
    elif kind == 'fabric':
        br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 260.0; br.inputs['Mortar Size'].default_value = 0.0
        br.inputs['Color1'].default_value = (*(c * 1.08), 1); br.inputs['Color2'].default_value = (*(c * 0.85), 1)
        Lk.new(mp.outputs['Vector'], br.inputs['Vector']); Lk.new(br.outputs['Color'], bs.inputs['Base Color'])
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 500.0; Lk.new(mp.outputs['Vector'], nz.inputs['Vector'])
        bump(nz.outputs['Fac'], 0.25, 0.0006)
    elif kind in ('steel', 'chrome'):
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 300.0
        mp2 = N.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (1.0, 1.0, 0.02)
        Lk.new(mp.outputs['Vector'], mp2.inputs['Vector']); Lk.new(mp2.outputs['Vector'], nz.inputs['Vector'])
        r = ramp(nz.outputs['Fac'], c * 0.85, c * 1.05); Lk.new(r.outputs['Color'], bs.inputs['Base Color'])
    elif kind == 'powder':                 # powder-coated metal: a fine orange-peel
        bs.inputs['Base Color'].default_value = (*c, 1)
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 400.0; Lk.new(mp.outputs['Vector'], nz.inputs['Vector'])
        bump(nz.outputs['Fac'], 0.1, 0.0005)
    elif kind == 'paper':                  # book covers and spines: a colour per object, lighter bands near the top
        oi = N.new('ShaderNodeObjectInfo')
        rr = N.new('ShaderNodeValToRGB'); Lk.new(oi.outputs['Random'], rr.inputs['Fac'])
        cols = [(0.28, 0.035, 0.03), (0.03, 0.06, 0.20), (0.04, 0.13, 0.06), (0.45, 0.28, 0.05), (0.55, 0.50, 0.40), (0.05, 0.05, 0.06),
                (0.30, 0.09, 0.03), (0.12, 0.04, 0.16), (0.02, 0.10, 0.12), (0.40, 0.08, 0.04)]
        el = rr.color_ramp.elements; el[0].position = 0.0; el[0].color = (*cols[0], 1); el[1].position = 1.0; el[1].color = (*cols[-1], 1)
        for k, cc in enumerate(cols[1:-1]):
            e = el.new((k + 1) / (len(cols) - 1)); e.color = (*cc, 1)
        rr.color_ramp.interpolation = 'CONSTANT'
        wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = 30.0
        Lk.new(tc.outputs['Generated'], wv.inputs['Vector'])
        st = N.new('ShaderNodeMath'); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = 0.96; Lk.new(wv.outputs['Fac'], st.inputs[0])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (0.85, 0.75, 0.40, 1)
        Lk.new(st.outputs[0], mx.inputs['Factor']); Lk.new(rr.outputs['Color'], mx.inputs[6])
        Lk.new(mx.outputs[2], bs.inputs['Base Color'])
    else:                                  # plastic, laminate, paint, ceramic, rubber, screen
        bs.inputs['Base Color'].default_value = (*c, 1)
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 120.0; Lk.new(mp.outputs['Vector'], nz.inputs['Vector'])
        bump(nz.outputs['Fac'], 0.03, 0.001)
    m['metal'] = metal
    return m


MATS = {  # name: (kind, colour (linear), roughness, metallic)
    'oak': ('wood', (0.42, 0.24, 0.11), 0.55, 0.0), 'walnut': ('wood', (0.16, 0.08, 0.04), 0.5, 0.0),
    'steel_black': ('powder', (0.03, 0.03, 0.035), 0.45, 0.6), 'steel': ('steel', (0.55, 0.56, 0.58), 0.35, 1.0),
    'chrome': ('chrome', (0.8, 0.8, 0.82), 0.12, 1.0), 'rubber': ('plastic', (0.02, 0.02, 0.02), 0.8, 0.0),
    'vinyl_oxblood': ('vinyl', (0.22, 0.03, 0.025), 0.38, 0.0), 'brass': ('steel', (0.62, 0.42, 0.14), 0.3, 1.0),
    'books': ('paper', (0.5, 0.5, 0.5), 0.7, 0.0), 'shelf_back': ('wood', (0.12, 0.06, 0.03), 0.6, 0.0),
}


def M_(name):
    k, c, r, mt = MATS[name]
    return node_mat(name, k, c, r, mt)


# ------------------------------------------------------------------ geometry (game coords: x, y up, z forward)
HI = True          # building the high-poly pass?
CUR = ''           # the prop being built
PARTS = []         # (bmesh, material name, wood axis)


def G(x, y, z):
    return Vector((x, -z, y))


def add(bm, mat, axis='Z'):
    PARTS.append((bm, mat, axis))


def box(c, s, mat, bevel=0.0, segs=None, rot=None, axis=None):
    """bevelled box; the high-poly gets 3 bevel segments, the game version `segs` (default 1, 0 = none)"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * s[0], v.co.y * s[2], v.co.z * s[1]))
    sg = 3 if HI else (1 if segs is None else segs)
    bw = bevel if (HI or sg) else 0.0
    if HI and bevel == 0.0:
        bw = min(0.002, min(s) * 0.3); sg = 2            # even hard edges catch a little light in the bake
    if bw > 0 and sg > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=min(bw, min(s) * 0.45), segments=sg, profile=0.5, affect='EDGES')
    if rot:
        R = Matrix.Rotation(math.radians(rot[1]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[0]), 4, 'X') @ Matrix.Rotation(math.radians(-rot[2]), 4, 'Y')
        bmesh.ops.transform(bm, matrix=R, verts=bm.verts)
    bmesh.ops.translate(bm, vec=G(*c), verts=bm.verts)
    ax = axis or ('X' if s[0] >= max(s[1], s[2]) else ('Y' if s[2] >= s[1] else 'Z'))
    add(bm, mat, ax)


def tube(pts, r, segs, mat, segs_hi=None):
    """round tube along a polyline; the high-poly bends its corners round (a few extra points)"""
    sg = (segs_hi or segs * 2) if HI else segs
    P = [G(*p) for p in pts]
    if HI and len(P) > 2:          # round the corners
        Q = [P[0]]
        for i in range(1, len(P) - 1):
            a, b, c = P[i - 1], P[i], P[i + 1]
            for t in (0.0, 0.25, 0.5, 0.75, 1.0):
                p0 = b + (a - b) * min(0.15, 0.06 / max((a - b).length, 1e-6))
                p1 = b + (c - b) * min(0.15, 0.06 / max((c - b).length, 1e-6))
                Q.append((1 - t) ** 2 * p0 + 2 * (1 - t) * t * b + t * t * p1)
        Q.append(P[-1]); P = Q
    bm = bmesh.new()
    rings = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        u = t.orthogonal().normalized(); w = t.cross(u)
        rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / sg) + w * math.sin(2 * math.pi * k / sg)) * r) for k in range(sg)])
    for i in range(len(rings) - 1):
        for k in range(sg):
            k1 = (k + 1) % sg
            bm.faces.new([rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]])
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    add(bm, mat, 'Z')


def lathe(prof, segs, mat, c=(0, 0, 0), segs_hi=None):
    """a solid of revolution round the Y axis at c, prof = [(radius, y)] bottom to top; faces wound outward by
    construction (no normal recalculation: it fails where the profile closes to a point)"""
    sg = (segs_hi or segs * 3) if HI else segs
    bm = bmesh.new()
    rings = []
    for r, y in prof:
        if r < 1e-6:
            rings.append(bm.verts.new(G(c[0], c[1] + y, c[2])))
        else:
            rings.append([bm.verts.new(G(c[0] + r * math.cos(2 * math.pi * k / sg), c[1] + y, c[2] + r * math.sin(2 * math.pi * k / sg))) for k in range(sg)])
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(sg):
            k1 = (k + 1) % sg
            if isinstance(a, list) and isinstance(b, list):
                bm.faces.new([a[k], b[k], b[k1], a[k1]])
            elif isinstance(b, list):                 # from a point up to a ring
                bm.faces.new([a, b[k], b[k1]])
            elif isinstance(a, list):                 # from a ring up to a point
                bm.faces.new([a[k], b, a[k1]])
    if isinstance(rings[0], list):
        bm.faces.new(rings[0])                        # bottom cap (faces down)
    if isinstance(rings[-1], list):
        bm.faces.new(list(reversed(rings[-1])))       # top cap (faces up)
    add(bm, mat, 'Y')


def cushion(c, s, mat, puff=0.012, round_=0.02, lo_segs=1):
    """an upholstered cushion: the high-poly is a subdivided, puffed box with a sewn seam round its edge"""
    if not HI:
        box(c, s, mat, bevel=round_, segs=lo_segs, axis='X'); return
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * s[0], v.co.y * s[2], v.co.z * s[1]))
    bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=min(round_, min(s) * 0.45), segments=3, profile=0.5, affect='EDGES')
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=6, use_grid_fill=True)
    hx, hy, hz = s[0] / 2, s[2] / 2, s[1] / 2
    for v in bm.verts:            # puff: push the middle of each face out
        p = v.co
        fx = max(0.0, 1 - (abs(p.x) / hx) ** 4); fy = max(0.0, 1 - (abs(p.y) / hy) ** 4); fz = max(0.0, 1 - (abs(p.z) / hz) ** 4)
        n = Vector((p.x / hx, p.y / hy, p.z / hz)); n = Vector((0 if abs(n.x) < 0.98 else math.copysign(1, n.x), 0 if abs(n.y) < 0.98 else math.copysign(1, n.y),
                                                                0 if abs(n.z) < 0.98 else math.copysign(1, n.z)))
        v.co += n * puff * (fx * fy * fz) ** 0.5 * 4
    bmesh.ops.translate(bm, vec=G(*c), verts=bm.verts)
    add(bm, mat, 'X')
    # the seam: a thin welt round the top edge
    y = c[1] + s[1] / 2 - round_ * 0.6
    pts = [(c[0] - s[0] / 2 + round_, y, c[2] - s[2] / 2 + round_ * 0.2), (c[0] + s[0] / 2 - round_, y, c[2] - s[2] / 2 + round_ * 0.2),
           (c[0] + s[0] / 2 - round_ * 0.2, y, c[2] + s[2] / 2 - round_), (c[0] - s[0] / 2 + round_ * 0.2, y, c[2] + s[2] / 2 - round_)]
    tube(pts + [pts[0]], 0.003, 4, mat, segs_hi=6)


def screw(c, r=0.004, normal=(0, 0, 1), mat='steel'):
    if HI:
        n = Vector(normal)
        lathe([(0, 0), (r, 0), (r * 0.9, 0.0015), (0, 0.002)], 6, mat, c=c, segs_hi=10) if n.y > 0.5 else \
            cyl_hi(c, n, r, 0.002, mat)


def dome(c, n, r, h, mat, segs):
    """a domed bolt head on a surface at c facing n (game coords); in the game version a low cone, no base"""
    bm = bmesh.new()
    prof = [(r, 0.0)] + ([(r * math.cos(math.radians(a)), h * math.sin(math.radians(a))) for a in (25, 50, 70)] if HI else []) + [(0.0, h)]
    if HI:
        prof = [(0.0, 0.0)] + prof
    rings = []
    for rr, z in prof:
        rings.append(bm.verts.new((0, 0, z)) if rr < 1e-6 else [bm.verts.new((rr * math.cos(2 * math.pi * k / segs), rr * math.sin(2 * math.pi * k / segs), z)) for k in range(segs)])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(segs):
            k1 = (k + 1) % segs
            if isinstance(a_, list) and isinstance(b_, list):
                bm.faces.new([a_[k], a_[k1], b_[k1], b_[k]])
            elif isinstance(b_, list):
                bm.faces.new([a_, b_[k1], b_[k]])
            else:
                bm.faces.new([a_[k], a_[k1], b_])
    q = Vector((0, 0, 1)).rotation_difference(G(*n).normalized())
    bmesh.ops.transform(bm, matrix=q.to_matrix().to_4x4(), verts=bm.verts)
    bmesh.ops.translate(bm, vec=G(*c), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    add(bm, mat, 'Z')


def cyl_hi(c, n, r, h, mat, segs=10):
    a = Vector(c); b = a + Vector(n).normalized() * h
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r * 0.85, depth=h)
    q = Vector((0, 0, 1)).rotation_difference(G(*n).normalized())
    bmesh.ops.transform(bm, matrix=q.to_matrix().to_4x4(), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(G(*a) + G(*b)) / 2, verts=bm.verts)
    add(bm, mat, 'Z')


# ------------------------------------------------------------------ the props
def lerp_path(path, y):
    """the point at height y on a polyline that rises bottom to top"""
    for p, q in zip(path, path[1:]):
        if p[1] <= y <= q[1]:
            t = (y - p[1]) / max(q[1] - p[1], 1e-9)
            return tuple(p[i] + (q[i] - p[i]) * t for i in range(3))
    return path[-1]


def slab(outline, y0, y1, mat, bevel=0.0, axis='X'):
    """a flat plate: the outline (x, z) points counter-clockwise seen from above, from y0 up to y1"""
    bm = bmesh.new()
    lo = [bm.verts.new(G(x, y0, z)) for x, z in outline]; hi = [bm.verts.new(G(x, y1, z)) for x, z in outline]
    bm.faces.new(list(reversed(lo))); bm.faces.new(hi)
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([lo[i], lo[j], hi[j], hi[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if HI and bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=3, profile=0.5, affect='EDGES', clamp_overlap=True)
    add(bm, mat, axis)


def round_rect(x0, x1, z0, z1, rf, rb, n):
    """a rectangle in (x, z) with front corners of radius rf and back corners rb, n points per corner, walking
    front-right, back-right, back-left, front-left (each corner sweeps 90 degrees from the edge before it)"""
    pts = []
    for cx, cz, r, a0 in ((x1 - rf, z1 - rf, rf, 90), (x1 - rb, z0 + rb, rb, 0), (x0 + rb, z0 + rb, rb, -90), (x0 + rf, z1 - rf, rf, -180)):
        for k in range(n + 1):
            a = math.radians(a0 - 90 * k / n)
            pts.append((cx + math.cos(a) * r, cz + math.sin(a) * r))
    return pts


def cafe_chair():
    """bistro chair: black powder-coated steel tube frame, every part joined: four legs into a seat frame under the seat,
    the back legs running on up as the back posts, a stretcher ring at shin height; an oak seat between the posts, two
    curved oak back rails screwed across the front of the posts. 0.44 x 0.44 x 0.908, faces +Z"""
    R = 0.011                                    # leg tube radius
    hs = 0.46; ts = 0.032; yf = hs - ts - 0.008  # seat top, seat thickness, the seat frame's centre line
    front = lambda sx: [(sx * 0.198, 0.0, 0.198), (sx * 0.178, yf, 0.176)]
    back = lambda sx: [(sx * 0.198, 0.0, -0.205), (sx * 0.180, yf, -0.170), (sx * 0.180, hs + 0.02, -0.172),
                       (sx * 0.175, 0.70, -0.192), (sx * 0.170, 0.897, -0.208)]
    for sx in (-1, 1):
        tube(front(sx), R, 6, 'steel_black', 12)
        tube(back(sx), R, 6, 'steel_black', 12)
        if HI:
            cyl_hi((sx * 0.198, 0.0, 0.198), (0, 1, 0), 0.013, 0.012, 'rubber')
            cyl_hi((sx * 0.198, 0.0, -0.205), (0, 1, 0), 0.013, 0.012, 'rubber')
            cyl_hi((sx * 0.170, 0.897, -0.208), (0, 1, 0), R + 0.0005, 0.006, 'rubber')        # post caps
    # the seat frame: a ring through the four leg tops (square corners: the legs are the corners)
    fr = [(0.178, yf, 0.176), (0.180, yf, -0.170), (-0.180, yf, -0.170), (-0.178, yf, 0.176)]
    for a, b in zip(fr, fr[1:] + fr[:1]):
        tube([a, b], 0.008, 5, 'steel_black', 10)
    # the stretcher ring at shin height, from leg to leg
    ys = 0.17
    st = [lerp_path(front(1), ys), lerp_path(back(1), ys), lerp_path(back(-1), ys), lerp_path(front(-1), ys)]
    for a, b in zip(st, st[1:] + st[:1]):
        tube([a, b], 0.007, 5, 'steel_black', 10)
    # the seat: rounded front corners, square back corners that sit against the posts
    slab(round_rect(-0.205, 0.205, -0.170 + R, 0.205, 0.07, 0.012, 6 if HI else 2), hs - ts, hs, 'oak', bevel=0.008)
    # the back rails: bowed back between the posts, leaning with the posts, their flat ends sitting on the posts' front
    # faces (not cut into them), each end held by a domed bolt through rail and post with a nut behind
    th, gap, e = 0.014, 0.0005, 0.016
    for y0, hh in ((0.815, 0.085), (0.665, 0.04)):
        pr = lerp_path(back(1), y0)
        px = abs(pr[0])
        zb = lambda y: lerp_path(back(1), y)[2] + R + gap          # the rail's back face over the post, at height y
        xin = px - R - 0.004                                          # the bow starts inside the post
        xs = [-(px + e), -px, -xin] + [xin * (-1 + 2 * k / (16 if HI else 4)) for k in range(1, 16 if HI else 4)] + [xin, px, px + e]
        bow = lambda x: 0.03 * (1 - (x / xin) ** 2) if abs(x) < xin else 0.0
        bm = bmesh.new()
        lo = [bm.verts.new(G(x, y0 - hh / 2, zb(y0 - hh / 2) - bow(x))) for x in xs]
        hi = [bm.verts.new(G(x, y0 + hh / 2, zb(y0 + hh / 2) - bow(x))) for x in xs]
        lo2 = [bm.verts.new(G(x, y0 - hh / 2, zb(y0 - hh / 2) - bow(x) + th)) for x in xs]
        hi2 = [bm.verts.new(G(x, y0 + hh / 2, zb(y0 + hh / 2) - bow(x) + th)) for x in xs]
        n = len(xs)
        for i in range(n - 1):
            bm.faces.new([lo[i], lo[i + 1], hi[i + 1], hi[i]]); bm.faces.new([hi2[i], hi2[i + 1], lo2[i + 1], lo2[i]])
            bm.faces.new([hi[i], hi[i + 1], hi2[i + 1], hi2[i]]); bm.faces.new([lo2[i], lo2[i + 1], lo[i + 1], lo[i]])
        bm.faces.new([lo[0], hi[0], hi2[0], lo2[0]]); bm.faces.new([lo[-1], lo2[-1], hi2[-1], hi[-1]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if HI:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.003, segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)
        add(bm, 'oak', 'X')
        for sx in (-1, 1):
            pc = lerp_path(back(sx), y0)
            dome((pc[0], y0, zb(y0) + th), (0, 0, 1), 0.0065, 0.004, 'steel', 6 if not HI else 16)
            if HI:
                cyl_hi((pc[0], y0, pc[2] - R + 0.001), (0, 0, -1), 0.0055, 0.005, 'steel', segs=6)      # the nut behind


def booth_bench():
    """diner booth: oxblood vinyl seat cushion and a channel-tufted back with buttons, walnut end panels with a rounded
    top, a finished walnut back with raised rails (seen from the next booth), a black kick plate. 1.3 x 0.636 x 1.05"""
    W, D = 1.3, 0.636
    for sx in (-1, 1):
        box((sx * (W / 2 - 0.025), 0.50, 0), (0.05, 1.0, D), 'walnut', bevel=0.012, segs=1, axis='Y')
        lathe_bar = (sx * (W / 2 - 0.025), 1.0)
        bm = bmesh.new()
        sg = 24 if HI else 8
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sg, radius1=0.025, radius2=0.025, depth=D)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'X'))
        bmesh.ops.translate(bm, vec=G(lathe_bar[0], lathe_bar[1], 0), verts=bm.verts)
        add(bm, 'walnut', 'Z')
    box((0, 0.20, 0.02), (W - 0.1, 0.36, D - 0.06), 'walnut', segs=0)
    box((0, 0.07, D / 2 - 0.035), (W - 0.1, 0.10, 0.02), 'rubber', segs=0)
    cushion((0, 0.43, 0.06), (W - 0.1, 0.12, D - 0.18), 'vinyl_oxblood', puff=0.01, round_=0.04, lo_segs=2)
    box((0, 0.68, -D / 2 + 0.06), (W - 0.1, 0.70, 0.06), 'walnut', segs=0)
    n = 5
    for i in range(n):
        x = -(W - 0.14) / 2 + (W - 0.14) * (i + 0.5) / n
        cushion((x, 0.72, -D / 2 + 0.115), ((W - 0.14) / n - 0.006, 0.56, 0.07), 'vinyl_oxblood', puff=0.008, round_=0.03, lo_segs=1)
        if HI:
            for y in (0.58, 0.86):
                cyl_hi((x, y, -D / 2 + 0.148), (0, 0, 1), 0.009, 0.006, 'vinyl_oxblood')
    box((0, 1.035, -D / 2 + 0.05), (W - 0.1, 0.03, 0.12), 'walnut', bevel=0.01, segs=1, axis='X')
    if HI:         # the finished back: two raised rails and a panel moulding
        for y in (0.42, 0.88):
            box((0, y, -D / 2 + 0.028), (W - 0.16, 0.05, 0.014), 'walnut', bevel=0.004, axis='X')


def bookcase():
    """walnut bookcase: carcass with a crown and a plinth, five oak shelves with lipped fronts, every book its own block
    in the high-poly (heights, leans, a lying stack or two; colours per book), a dark back panel. 1.02 x 0.36 x 2.05"""
    W, D, H = 1.02, 0.36, 2.05
    for sx in (-1, 1):
        box((sx * (W / 2 - 0.02), H / 2 - 0.03, 0), (0.04, H - 0.06, D - 0.02), 'walnut', bevel=0.004, segs=0, axis='Y')
    box((0, H - 0.03, 0.005), (W, 0.06, D), 'walnut', bevel=0.012, segs=1, axis='X')
    if HI:
        box((0, H - 0.07, 0.02), (W - 0.04, 0.025, D - 0.01), 'walnut', bevel=0.008, axis='X')     # crown moulding step
    box((0, 0.05, 0.0), (W - 0.04, 0.10, D - 0.04), 'walnut', bevel=0.004, segs=0, axis='X')
    box((0, H / 2, -D / 2 + 0.012), (W - 0.06, H - 0.1, 0.02), 'shelf_back', segs=0, axis='Y')
    rng = random.Random(11)
    ys = [0.10 + i * 0.385 for i in range(5)]
    for k, y in enumerate(ys):
        box((0, y + 0.012, 0.0), (W - 0.06, 0.024, D - 0.05), 'oak', bevel=0.003, segs=0, axis='X')
        x = -W / 2 + 0.05
        groups = []
        while x < W / 2 - 0.07:
            w = min(rng.uniform(0.16, 0.32), W / 2 - 0.05 - x)
            h = rng.uniform(0.22, 0.29)
            groups.append((x, w, h, rng.random() < 0.15 and w > 0.12))
            x += w + rng.uniform(0.0, 0.03)
        for (gx, gw, gh, lying) in groups:
            if not HI:        # the game version: one block per group (front shows the books baked in)
                if lying:
                    box((gx + gw / 2, y + 0.024 + 0.0375, 0.02), (min(gw, 0.24), 0.075, 0.22), 'books', segs=0)
                else:
                    box((gx + gw / 2, y + 0.024 + gh / 2, -0.005), (gw, gh, 0.24), 'books', segs=0)
                continue
            if lying:
                for s in range(3):
                    box((gx + gw / 2, y + 0.024 + 0.025 * (s + 0.5), 0.02 + rng.uniform(-0.01, 0.01)), (min(gw, 0.24) - s * 0.012, 0.024, 0.22), 'books')
                continue
            bx = gx
            while bx < gx + gw - 0.012:
                t = min(rng.uniform(0.018, 0.045), gx + gw - bx)
                bh = gh * rng.uniform(0.82, 1.0)
                box((bx + t / 2, y + 0.024 + bh / 2, -0.005 + rng.uniform(-0.015, 0.012)), (t - 0.001, bh, rng.uniform(0.17, 0.24)), 'books', bevel=0.0015)
                bx += t


PROPS = {'cafe_chair': ('food', cafe_chair, 600), 'booth_bench': ('food', booth_bench, 600), 'bookcase': ('gift', bookcase, 1200)}


# ------------------------------------------------------------------ build, unwrap, bake
FLOATING = {}      # prop name: parts not joined to the floor (filled by check_attached)


def check_attached(objs, label, tol=0.0025):
    """CUTS lines: two parts of different materials (fixings smaller than 3.5 cm aside) whose faces cut through each other.
    every part must touch another part (within tol, or cut into it), and the touching parts must make one group
    that stands on the floor (y = 0, Blender z = 0); a part outside that group floats. Returns the floating parts."""
    from mathutils.bvhtree import BVHTree
    trees = [BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()) for o in objs]
    verts = [[v.co.copy() for v in o.data.vertices] for o in objs]
    lo = [min(v.z for v in vs) for vs in verts]
    bbs = [(Vector([min(v[i] for v in vs) for i in range(3)]), Vector([max(v[i] for v in vs) for i in range(3)])) for vs in verts]
    par = list(range(len(objs)))
    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    def near(a, b):
        (a0, a1), (b0, b1) = bbs[a], bbs[b]
        if any(a0[i] > b1[i] + tol or b0[i] > a1[i] + tol for i in range(3)):
            return False
        if trees[a].overlap(trees[b]):
            return True
        for x, y in ((a, b), (b, a)):
            for v in verts[x]:
                hit = trees[y].find_nearest(v, tol)
                if hit[0] is not None:
                    return True
        return False
    for a in range(len(objs)):
        for b in range(a + 1, len(objs)):
            if f(a) != f(b) and near(a, b):
                par[f(a)] = f(b)
    for a in range(len(objs)):
        for b in range(a + 1, len(objs)):
            ma, mb = (objs[a].get('mat'), objs[b].get('mat'))
            small = min((bbs[a][1] - bbs[a][0]).length, (bbs[b][1] - bbs[b][0]).length) < 0.035     # fixings seat into surfaces
            if ma and mb and ma != mb and not small and trees[a].overlap(trees[b]):
                print('CUTS', label, objs[a].name, ma, 'x', objs[b].name, mb, len(trees[a].overlap(trees[b])), 'face pairs')
    floor = {f(i) for i in range(len(objs)) if lo[i] < tol}
    bad = [i for i in range(len(objs)) if f(i) not in floor]
    for i in bad:
        c = (bbs[i][0] + bbs[i][1]) / 2
        print('FLOATING', label, objs[i].name, 'centre (game x, y, z) = (%.3f, %.3f, %.3f)' % (c.x, c.z, -c.y))
    print('ATTACHED', label, len(objs) - len(bad), 'of', len(objs), 'parts joined to the floor')
    return bad


def objects_from_parts(coll_name, join):
    coll = bpy.data.collections.new(coll_name); bpy.context.scene.collection.children.link(coll)
    objs = []
    for i, (bm, mat, axis) in enumerate(PARTS):
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        me = bpy.data.meshes.new('%s_%d' % (coll_name, i)); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(me.name, me); coll.objects.link(ob); ob['mat'] = mat
        if HI:
            ob.data.materials.append(node_mat_axis(mat, axis))
            for p in me.polygons:
                p.use_smooth = True
        objs.append(ob)
    PARTS.clear()
    FLOATING.setdefault(CUR, []).extend('%s:%s' % (coll_name, objs[i].name) for i in check_attached(objs, coll_name))
    if not join:
        return objs
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    return [bpy.context.view_layer.objects.active]


def node_mat_axis(name, axis):
    k, c, r, mt = MATS[name]
    return node_mat('%s_%s' % (name, axis), k, c, r, mt, axis=axis)


def unwrap_into_tile(ob, tile):
    x, y, w, h = tile
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    me = ob.data; uv = me.uv_layers.active.data
    asp = w / h
    for d in uv:                                # pre-stretch V so a non-square tile keeps square texels
        d.uv = (d.uv[0], d.uv[1] * asp)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=False, margin=0.012 * 256 / min(w, h) * 0.5)
    bpy.ops.object.mode_set(mode='OBJECT')
    uv = me.uv_layers.active.data
    for d in uv:
        u, v = d.uv
        # Blender UV origin bottom-left; page rows go down from the top
        d.uv = ((x + u * w) / PW, 1.0 - (y + (1.0 - v) * h) / PH)


def bake_layers(lo, his, name):
    os.makedirs(LAYERS, exist_ok=True)
    scn = bpy.context.scene
    scn.render.engine = 'CYCLES'; scn.cycles.device = 'CPU'; scn.cycles.samples = SAMPLES
    scn.render.bake.margin = 6; scn.render.bake.use_clear = False
    scn.world = scn.world or bpy.data.worlds.new('w')
    scn.world.use_nodes = True
    scn.world.node_tree.nodes['Background'].inputs['Color'].default_value = (1, 1, 1, 1)
    scn.world.light_settings.distance = 0.25          # AO reach: contact shading, not the whole room
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, -0.0005)); floor = bpy.context.active_object
    floor.data.materials.append(M_('rubber'))
    for o in [lo]:
        o.visible_diffuse = False; o.visible_glossy = False; o.visible_shadow = False; o.visible_transmission = False; o.visible_volume_scatter = False
    imgs = {}
    for layer, fmt in (('color', 'srgb'), ('normal', 'lin'), ('ao', 'lin'), ('rough', 'lin'), ('metal', 'lin')):
        path = os.path.join(LAYERS, 'i2_%s.png' % layer)
        if os.path.exists(path):
            im = bpy.data.images.load(path)
        else:
            im = bpy.data.images.new('i2_' + layer, PW, PH, alpha=False)
            im.generated_color = (0.5, 0.5, 1.0, 1) if layer == 'normal' else ((1, 1, 1, 1) if layer == 'ao' else (0.5, 0.5, 0.5, 1))
            im.filepath_raw = path; im.file_format = 'PNG'
        im.colorspace_settings.name = 'sRGB' if fmt == 'srgb' else 'Non-Color'
        imgs[layer] = im
    bm = bpy.data.materials.new('bake_target'); bm.use_nodes = True
    tn = bm.node_tree.nodes.new('ShaderNodeTexImage')
    lo.data.materials.clear(); lo.data.materials.append(bm)
    bpy.ops.object.select_all(action='DESELECT')
    for o in his:
        o.select_set(True)
    lo.select_set(True); bpy.context.view_layer.objects.active = lo
    common = dict(use_selected_to_active=True, cage_extrusion=0.012, max_ray_distance=0.04, margin=6, use_clear=False)
    def bake(layer, typ, **kw):
        tn.image = imgs[layer]; bm.node_tree.nodes.active = tn
        bpy.ops.object.bake(type=typ, **common, **kw)
    scn.cycles.samples = 1
    bake('color', 'DIFFUSE', pass_filter={'COLOR'})
    bake('normal', 'NORMAL', normal_space='TANGENT')
    bake('rough', 'ROUGHNESS')
    # metalness: each high-poly material's metallic value as emission
    saved = []
    for o in his:
        for m in o.data.materials:
            if m and m.name not in [s[0] for s in saved]:
                nt = m.node_tree; out = nt.nodes['Material Output']
                em = nt.nodes.new('ShaderNodeEmission'); v = float(m.get('metal', 0.0))
                em.inputs['Color'].default_value = (v, v, v, 1)
                old = out.inputs['Surface'].links[0].from_socket
                nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
                saved.append((m.name, old, em))
    bake('metal', 'EMIT')
    for nm, old, em in saved:
        nt = bpy.data.materials[nm].node_tree
        nt.links.new(old, nt.nodes['Material Output'].inputs['Surface']); nt.nodes.remove(em)
    scn.cycles.samples = SAMPLES
    bake('ao', 'AO')
    for im in imgs.values():
        im.save()
    bpy.data.objects.remove(floor)
    print('BAKED', name)


def export_lo(lo, name, group):
    lo.data.materials.clear(); lo.data.materials.append(bpy.data.materials.new('props_i2_atlas'))
    for a in list(lo.data.color_attributes):
        lo.data.color_attributes.remove(a)
    out_dir = os.path.join(NEW, group); os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, 'prop_%s_clean_near.glb' % name)
    bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_texcoords=True,
                              export_normals=True, export_tangents=True, export_materials='EXPORT', export_image_format='NONE',
                              export_vertex_color='NONE')
    set_material(path)
    return path


def set_material(path):
    """page I2: base colour, normal, ORM (occlusion + metal/roughness) by relative uri, like the kit's page I glbs"""
    d = open(path, 'rb').read()
    L = struct.unpack('<I', d[12:16])[0]
    J = json.loads(d[20:20 + L]); rest = d[20 + L:]
    J['images'] = [{'uri': '../../../atlases/props_i2_color.png'}, {'uri': '../../../atlases/props_i2_normal.png'}, {'uri': '../../../atlases/props_i2_orm.png'}]
    J['samplers'] = [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}]
    J['textures'] = [{'sampler': 0, 'source': 0}, {'sampler': 0, 'source': 1}, {'sampler': 0, 'source': 2}]
    J['materials'] = [{'name': 'props_i2_atlas', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0, 'texCoord': 0}, 'metallicRoughnessTexture': {'index': 2},
                       'metallicFactor': 1.0, 'roughnessFactor': 1.0}, 'normalTexture': {'index': 1}, 'occlusionTexture': {'index': 2, 'strength': 1.0}}]
    for m in J['meshes']:
        for p in m['primitives']:
            p['material'] = 0
    js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * ((4 - len(js) % 4) % 4)
    body = struct.pack('<II', len(js), 0x4E4F534A) + js + rest
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 12 + len(body)) + body)


def build(name):
    global HI
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global CUR
    group, fn, cap = PROPS[name]
    CUR = name
    HI = True; fn(); his = objects_from_parts('HI', False)
    HI = False; fn(); lo = objects_from_parts('LO', True)[0]
    if FLOATING.get(name):
        raise SystemExit('BUILD STOPPED: %s has floating parts: %s' % (name, FLOATING[name]))
    if CHECK_ONLY:
        print('CHECKED', name, 'tris', len(lo.data.polygons) if lo.data.polygons else 0); return None
    lo.name = 'prop_%s_near' % name; lo.data.name = lo.name
    bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.context.view_layer.objects.active = lo
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
    lo.data.set_sharp_from_angle(angle=math.radians(40))
    for p in lo.data.polygons:
        p.use_smooth = True
    unwrap_into_tile(lo, TILES[name])
    tris = len(lo.data.polygons); hi_tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in his)
    bake_layers(lo, his, name)
    path = export_lo(lo, name, group)
    xs = [v.co.x for v in lo.data.vertices]; ys = [v.co.y for v in lo.data.vertices]; zs = [v.co.z for v in lo.data.vertices]
    print('TRIS', name, tris, 'cap', cap, 'high', hi_tris)
    return {'group': group, 'file': os.path.relpath(path, REPO), 'tris': tris, 'cap': cap, 'high_tris': hi_tris, 'tile': TILES[name],
            'size_m': [round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3), round(max(zs) - min(zs), 3)]}


man_path = os.path.join(NEW, 'manifest_indoor_i2.json')
MAN = json.load(open(man_path)) if os.path.exists(man_path) else {}
for nm in NAMES or list(PROPS):
    r = build(nm)
    if r:
        MAN[nm] = r
if not CHECK_ONLY:
    json.dump(MAN, open(man_path, 'w'), indent=1)
print('DONE', list(MAN))
