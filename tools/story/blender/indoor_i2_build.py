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
RAY = {'drinks_fridge': 0.30}       # bake ray reach: the fridge's stock block must see past the front bottles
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
    elif kind == 'goods':                  # packaging: a bright colour per object with a pale label band round its middle
        oi = N.new('ShaderNodeObjectInfo')
        rr = N.new('ShaderNodeValToRGB'); Lk.new(oi.outputs['Random'], rr.inputs['Fac'])
        cols = [(0.55, 0.04, 0.03), (0.04, 0.12, 0.45), (0.06, 0.30, 0.06), (0.75, 0.45, 0.02), (0.70, 0.66, 0.58), (0.03, 0.03, 0.03),
                (0.55, 0.18, 0.02), (0.25, 0.05, 0.35), (0.02, 0.30, 0.35), (0.80, 0.70, 0.05), (0.60, 0.10, 0.25)]
        el = rr.color_ramp.elements; el[0].position = 0.0; el[0].color = (*cols[0], 1); el[1].position = 1.0; el[1].color = (*cols[-1], 1)
        for k, cc in enumerate(cols[1:-1]):
            e = el.new((k + 1) / (len(cols) - 1)); e.color = (*cc, 1)
        rr.color_ramp.interpolation = 'CONSTANT'
        sep = N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Generated'], sep.inputs['Vector'])
        b0 = N.new('ShaderNodeMath'); b0.operation = 'GREATER_THAN'; b0.inputs[1].default_value = 0.35; Lk.new(sep.outputs['Z'], b0.inputs[0])
        b1 = N.new('ShaderNodeMath'); b1.operation = 'LESS_THAN'; b1.inputs[1].default_value = 0.62; Lk.new(sep.outputs['Z'], b1.inputs[0])
        band = N.new('ShaderNodeMath'); band.operation = 'MULTIPLY'; Lk.new(b0.outputs[0], band.inputs[0]); Lk.new(b1.outputs[0], band.inputs[1])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (0.85, 0.82, 0.74, 1)
        f2 = N.new('ShaderNodeMath'); f2.operation = 'MULTIPLY'; f2.inputs[1].default_value = 0.85; Lk.new(band.outputs[0], f2.inputs[0])
        Lk.new(f2.outputs[0], mx.inputs['Factor']); Lk.new(rr.outputs['Color'], mx.inputs[6])
        Lk.new(mx.outputs[2], bs.inputs['Base Color'])
    elif kind == 'leaf':                   # a glossy leaf: a colour per leaf, a pale midrib along the leaf's long axis (local Y)
        oi = N.new('ShaderNodeObjectInfo')
        r = ramp(oi.outputs['Random'], c * 0.7, c * 1.25)
        sep = N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['UV'], sep.inputs['Vector'])
        d = N.new('ShaderNodeMath'); d.operation = 'ABSOLUTE'
        sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = 0.5; Lk.new(sep.outputs['X'], sub.inputs[0]); Lk.new(sub.outputs[0], d.inputs[0])
        rib = N.new('ShaderNodeMath'); rib.operation = 'LESS_THAN'; rib.inputs[1].default_value = 0.03; Lk.new(d.outputs[0], rib.inputs[0])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (*(c * 2.2), 1)
        f2 = N.new('ShaderNodeMath'); f2.operation = 'MULTIPLY'; f2.inputs[1].default_value = 0.6; Lk.new(rib.outputs[0], f2.inputs[0])
        Lk.new(f2.outputs[0], mx.inputs['Factor']); Lk.new(r.outputs['Color'], mx.inputs[6]); Lk.new(mx.outputs[2], bs.inputs['Base Color'])
    elif kind == 'soil':
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 140.0; nz.inputs['Detail'].default_value = 6.0
        Lk.new(mp.outputs['Vector'], nz.inputs['Vector'])
        r = ramp(nz.outputs['Fac'], c * 0.5, c * 1.4); Lk.new(r.outputs['Color'], bs.inputs['Base Color'])
        bump(nz.outputs['Fac'], 0.6, 0.004)
    elif kind == 'wicker':
        br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 60.0; br.inputs['Mortar Size'].default_value = 0.08
        br.inputs['Color1'].default_value = (*(c * 1.1), 1); br.inputs['Color2'].default_value = (*(c * 0.85), 1)
        br.inputs['Mortar'].default_value = (*(c * 0.35), 1)
        Lk.new(mp.outputs['Vector'], br.inputs['Vector']); Lk.new(br.outputs['Color'], bs.inputs['Base Color'])
        bump(br.outputs['Fac'], 0.5, 0.003)
    elif kind == 'screen':                 # a lit point-of-sale screen: rows of coloured buttons on dark blue
        br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 7.0; br.inputs['Mortar Size'].default_value = 0.06
        br.offset = 0.0; br.inputs['Row Height'].default_value = 0.35
        br.inputs['Color1'].default_value = (0.10, 0.35, 0.65, 1); br.inputs['Color2'].default_value = (0.75, 0.75, 0.78, 1)
        br.inputs['Mortar'].default_value = (0.01, 0.02, 0.05, 1)
        Lk.new(tc.outputs['Generated'], br.inputs['Vector']); Lk.new(br.outputs['Color'], bs.inputs['Base Color'])
    else:                                  # plastic, laminate, paint, ceramic, rubber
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
    'navy_fabric': ('fabric', (0.025, 0.04, 0.11), 0.85, 0.0), 'charcoal_fabric': ('fabric', (0.045, 0.045, 0.05), 0.85, 0.0),
    'mesh': ('fabric', (0.02, 0.02, 0.022), 0.7, 0.0), 'plastic_black': ('plastic', (0.018, 0.018, 0.02), 0.5, 0.0),
    'plastic_navy': ('plastic', (0.02, 0.045, 0.13), 0.35, 0.0), 'plastic_grey': ('plastic', (0.30, 0.31, 0.32), 0.45, 0.0),
    'plastic_white': ('plastic', (0.70, 0.70, 0.68), 0.4, 0.0), 'laminate_cream': ('plastic', (0.60, 0.53, 0.42), 0.45, 0.0),
    'laminate_grey': ('plastic', (0.32, 0.31, 0.30), 0.4, 0.0), 'ceramic_teal': ('plastic', (0.02, 0.16, 0.18), 0.12, 0.0),
    'terracotta': ('plastic', (0.36, 0.11, 0.05), 0.85, 0.0), 'soil': ('soil', (0.05, 0.03, 0.02), 0.95, 0.0),
    'leaf': ('leaf', (0.025, 0.09, 0.02), 0.3, 0.0), 'stem': ('wood', (0.10, 0.07, 0.03), 0.7, 0.0),
    'aluminium': ('steel', (0.62, 0.63, 0.65), 0.3, 1.0), 'cast_iron': ('powder', (0.025, 0.025, 0.025), 0.7, 0.5),
    'goods': ('goods', (0.5, 0.5, 0.5), 0.45, 0.0), 'wicker': ('wicker', (0.42, 0.27, 0.11), 0.8, 0.0),
    'screen': ('screen', (0.1, 0.1, 0.1), 0.1, 0.0), 'glass_dark': ('plastic', (0.01, 0.012, 0.015), 0.05, 0.0),
    'paper': ('plastic', (0.75, 0.74, 0.70), 0.8, 0.0), 'acrylic': ('plastic', (0.55, 0.58, 0.60), 0.1, 0.0),
    'cream_fabric': ('fabric', (0.55, 0.48, 0.36), 0.85, 0.0), 'red_paint': ('plastic', (0.45, 0.03, 0.02), 0.4, 0.0),
    'sage_fabric': ('fabric', (0.16, 0.22, 0.13), 0.85, 0.0), 'mustard_fabric': ('fabric', (0.50, 0.32, 0.04), 0.85, 0.0),
    'oxblood_fabric': ('fabric', (0.22, 0.03, 0.03), 0.85, 0.0), 'laminate_white': ('plastic', (0.72, 0.71, 0.68), 0.35, 0.0),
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


def cyl(p0, p1, r0, r1=None, segs=8, mat='steel', caps=True, segs_hi=None):
    """a straight round rod or tapered cone from p0 to p1 (game coords)"""
    r1 = r0 if r1 is None else r1
    sg = (segs_hi or segs * 2) if HI else segs
    a, b = G(*p0), G(*p1)
    t = (b - a).normalized(); u = t.orthogonal().normalized(); w = t.cross(u)
    bm = bmesh.new()
    ra = [bm.verts.new(a + (u * math.cos(2 * math.pi * k / sg) + w * math.sin(2 * math.pi * k / sg)) * r0) for k in range(sg)]
    rb = [bm.verts.new(b + (u * math.cos(2 * math.pi * k / sg) + w * math.sin(2 * math.pi * k / sg)) * r1) for k in range(sg)]
    for k in range(sg):
        k1 = (k + 1) % sg
        bm.faces.new([ra[k], ra[k1], rb[k1], rb[k]])
    if caps:
        bm.faces.new(list(reversed(ra))); bm.faces.new(rb)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if HI and caps:
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.5], offset=min(r0, r1) * 0.25,
                        segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)
    add(bm, mat, 'Z')


def post(pts, w, d, mat, taper=None, bevel=0.003, axis='Y'):
    """a square-section post along a rising polyline (sections stay horizontal: a raked post keeps its faces square to
    x and z); taper = (w, d) at the top end"""
    bm = bmesh.new()
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        f = i / max(n - 1, 1)
        ww = w + ((taper[0] - w) * f if taper else 0); dd = d + ((taper[1] - d) * f if taper else 0)
        rings.append([bm.verts.new(G(p[0] + sx * ww / 2, p[1], p[2] + sz * dd / 2)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for i in range(n - 1):
        for k in range(4):
            k1 = (k + 1) % 4
            bm.faces.new([rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]])
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if HI and bevel > 0:
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > 0.6], offset=bevel, segments=2, profile=0.5,
                        affect='EDGES', clamp_overlap=True)
    add(bm, mat, axis)


def surface(fn, nu, nv, thick, mat, axis='X', closed_u=False):
    """a moulded shell of even thickness: fn(u, v) -> game point for u, v in 0..1; the back face is offset by `thick`
    along the surface normal; edges closed round the rim"""
    if HI:
        nu, nv = nu * 4, nv * 4
    P = [[Vector(G(*fn(i / nu, j / nv))) for j in range(nv + 1)] for i in range(nu + 1)]
    def nrm(i, j):
        a = P[min(i + 1, nu)][j] - P[max(i - 1, 0)][j]; b = P[i][min(j + 1, nv)] - P[i][max(j - 1, 0)]
        return a.cross(b).normalized()
    bm = bmesh.new()
    F = [[bm.verts.new(P[i][j]) for j in range(nv + 1)] for i in range(nu + 1)]
    B = [[bm.verts.new(P[i][j] - nrm(i, j) * thick) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new([F[i][j], F[i + 1][j], F[i + 1][j + 1], F[i][j + 1]])
            bm.faces.new([B[i][j + 1], B[i + 1][j + 1], B[i + 1][j], B[i][j]])
    for i in range(nu):
        bm.faces.new([F[i][0], B[i][0], B[i + 1][0], F[i + 1][0]]); bm.faces.new([F[i + 1][nv], B[i + 1][nv], B[i][nv], F[i][nv]])
    for j in range(nv):
        bm.faces.new([F[0][j + 1], B[0][j + 1], B[0][j], F[0][j]]); bm.faces.new([F[nu][j], B[nu][j], B[nu][j + 1], F[nu][j + 1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    add(bm, mat, axis)


def bowed_board(x0, x1, y0, h, zfront, bow, th, mat, lean=0.0, n_hi=16, n_lo=4):
    """a board across x0..x1 (its ends square), centred at height y0, h tall, th thick, its front face at zfront at the
    ends and bowed back by `bow` in the middle; it leans back by `lean` metres per metre of height"""
    n = n_hi if HI else n_lo
    xs = [x0 + (x1 - x0) * k / n for k in range(n + 1)]
    xm, hw = (x0 + x1) / 2, (x1 - x0) / 2
    zf = lambda x, y: zfront - bow * (1 - ((x - xm) / hw) ** 2) - lean * (y - y0)
    bm = bmesh.new()
    lo = [bm.verts.new(G(x, y0 - h / 2, zf(x, y0 - h / 2))) for x in xs]; hi = [bm.verts.new(G(x, y0 + h / 2, zf(x, y0 + h / 2))) for x in xs]
    lo2 = [bm.verts.new(G(x, y0 - h / 2, zf(x, y0 - h / 2) - th)) for x in xs]; hi2 = [bm.verts.new(G(x, y0 + h / 2, zf(x, y0 + h / 2) - th)) for x in xs]
    for i in range(n):
        bm.faces.new([lo[i], lo[i + 1], hi[i + 1], hi[i]]); bm.faces.new([hi2[i], hi2[i + 1], lo2[i + 1], lo2[i]])
        bm.faces.new([hi[i], hi[i + 1], hi2[i + 1], hi2[i]]); bm.faces.new([lo2[i], lo2[i + 1], lo[i + 1], lo[i]])
    bm.faces.new([lo[0], hi[0], hi2[0], lo2[0]]); bm.faces.new([lo[-1], lo2[-1], hi2[-1], hi[-1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if HI:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(0.003, th * 0.3), segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)
    add(bm, mat, 'X')
    return zf


def leaf_mesh(base, d, length, width, curl, mat='leaf'):
    """a leaf with a midrib fold and a droop, built from base along direction d (game coords); double-sided with its own
    back vertices; UV x across the leaf (0..1, midrib at 0.5) for the midrib stripe"""
    d = Vector(d).normalized()
    side = d.cross(Vector((0, 1, 0)))
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side.normalize(); up = side.cross(d).normalized()
    nl, nw = (8, 4) if HI else (2, 1)
    bm = bmesh.new(); uvs = {}
    def pt(t, s):     # t along 0..1, s across -1..1
        wdt = width * math.sin(math.pi * min(1.0, t * 1.05)) ** 0.8 * (1 - 0.15 * t)
        p = Vector(base) + d * (length * t) + side * (s * wdt / 2) + up * (-curl * t * t * length + 0.25 * wdt * abs(s) * 0.5)
        return p
    rows_f, rows_b = [], []
    for i in range(nl + 1):
        t = i / nl
        rf, rb = [], []
        for j in range(-nw, nw + 1):
            s = j / nw
            p = pt(t, s)
            vf = bm.verts.new(G(*p)); vb = bm.verts.new(G(*(p - up * 0.0012)))
            uvs[vf] = uvs[vb] = ((s + 1) / 2, t)
            rf.append(vf); rb.append(vb)
        rows_f.append(rf); rows_b.append(rb)
    for i in range(nl):
        for j in range(2 * nw):
            bm.faces.new([rows_f[i][j], rows_f[i][j + 1], rows_f[i + 1][j + 1], rows_f[i + 1][j]])
            bm.faces.new([rows_b[i + 1][j], rows_b[i + 1][j + 1], rows_b[i][j + 1], rows_b[i][j]])
    lay = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for l in f.loops:
            l[lay].uv = uvs[l.vert]
    add(bm, mat, 'Y')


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


def side_chair():
    """walnut dining chair: square legs tapering to the floor, the back legs running on up as raked posts; an apron
    under the seat tenoned into the legs, stretchers at shin height, a seat board on the apron with a navy upholstered
    pad on it; a bowed top rail and a lower back rail set between the posts with three turned spindles between them;
    corner blocks screwed under the seat. 0.44 x 0.497 x 0.92, faces +Z"""
    W, D, hs = 0.44, 0.497, 0.45
    L = 0.034                                   # leg section at the top
    xl = W / 2 - L / 2; zf, zb = D / 2 - L / 2, -(D / 2 - L / 2)
    rake = 0.12                                 # the back posts lean back 12 cm per metre above the seat
    yt = 0.92
    back = lambda sx: [(sx * xl, 0.0, zb + 0.012), (sx * xl, hs, zb), (sx * xl, yt, zb - rake * (yt - hs))]
    for sx in (-1, 1):
        post([(sx * xl, 0.0, zf - 0.004), (sx * xl, hs - 0.03, zf)], 0.026, 0.026, 'walnut', taper=(L, L))
        post(back(sx), 0.028, 0.028, 'walnut', taper=(L, L))
    # the apron (top flush with the leg tops) and stretchers, ends meeting the legs' inner faces
    ya = hs - 0.03 - 0.035
    for z in (zf, zb):
        box((0, ya, z), (2 * xl - L + 0.002, 0.07, 0.02), 'walnut', bevel=0.003, segs=0, axis='X')
    for sx in (-1, 1):
        box((sx * xl, ya, 0), (0.02, 0.07, zf - zb - L + 0.002), 'walnut', bevel=0.003, segs=0, axis='Z')
        box((sx * xl, 0.17, 0), (0.018, 0.024, zf - zb - L + 0.002), 'walnut', bevel=0.003, segs=0, axis='Z')
    box((0, 0.17, 0), (2 * (xl - 0.009) + 0.002, 0.022, 0.018), 'walnut', bevel=0.003, segs=0, axis='X')     # the H stretcher
    # the seat board sits on the apron and the front legs, notched round the back posts
    hb = 0.022
    slab(round_rect(-W / 2, W / 2, zb + L / 2, D / 2, 0.02, 0.004, 3 if HI else 1), hs - 0.03, hs - 0.03 + hb, 'walnut', bevel=0.006)
    # the upholstered pad on the board
    cushion((0, hs - 0.008 + 0.0165 + (0.0026 if HI else 0.0), 0.012), (W - 0.05, 0.032, D - 0.10), 'navy_fabric', puff=0.006, round_=0.014)   # the puff sinks 2.6 mm
    if HI:
        for sx in (-1, 1):
            for z in (zf - 0.04, zb + 0.04):      # corner blocks inside the apron, screwed up into the board
                box((sx * (xl - 0.03), hs - 0.03 - 0.02, z), (0.035, 0.04, 0.035), 'walnut', bevel=0.002)
    # the back: rails between the posts' inner faces, leaning with the posts; spindles between the rails
    lean = rake
    xin = xl - 0.014
    z_at = lambda y: zb - rake * (y - hs)
    for y0, h, bow in ((0.86, 0.075, 0.02), (0.63, 0.035, 0.02)):
        bowed_board(-xin, xin, y0, h, z_at(y0) + 0.011, bow, 0.022, 'walnut', lean=lean)
    for x in (-0.08, 0.0, 0.08):
        bw = 0.02 * (1 - (x / xin) ** 2)
        ya_, yb_ = 0.63 + 0.0175, 0.86 - 0.0375
        za, zb_ = z_at(ya_) + 0.011 - bw - 0.011, z_at(yb_) + 0.011 - bw - 0.011
        cyl((x, ya_ - 0.004, za), (x, yb_ + 0.004, zb_), 0.0085, 0.0085, 6, 'walnut', caps=True)


def restaurant_table():
    """solid oak dining table: a 35 mm top with a rounded edge, a walnut base - square legs tapering to the floor with
    black glides, an apron tenoned into the legs, steel corner brackets screwed to the apron and up into the top.
    1.2 x 0.8 x 0.76"""
    W, D, H, tt = 1.2, 0.8, 0.76, 0.035
    yb = H - tt
    xl, zl, L = W / 2 - 0.07, D / 2 - 0.07, 0.055
    slab(round_rect(-W / 2, W / 2, -D / 2, D / 2, 0.02, 0.02, 3 if HI else 1), yb, H, 'oak', bevel=0.01)
    for sx in (-1, 1):
        for sz in (-1, 1):
            post([(sx * xl, 0.012, sz * zl), (sx * xl, yb, sz * zl)], 0.034, 0.034, 'walnut', taper=(L, L))
            cyl((sx * xl, 0.0, sz * zl), (sx * xl, 0.012, sz * zl), 0.016, 0.016, 8, 'plastic_black')
    ya = yb - 0.05
    for sz in (-1, 1):
        box((0, ya, sz * (zl - 0.004)), (2 * xl - L + 0.004, 0.10, 0.022), 'walnut', bevel=0.003, segs=0, axis='X')
    for sx in (-1, 1):
        box((sx * (xl - 0.004), ya, 0), (0.022, 0.10, 2 * zl - L + 0.004), 'walnut', bevel=0.003, segs=0, axis='Z')
    if HI:
        for sx in (-1, 1):
            for sz in (-1, 1):            # a steel corner bracket across each corner, one screw into the top
                cx, cz = sx * (xl - 0.05), sz * (zl - 0.05)          # its two ends sit in grooves in the apron
                box((cx, ya + 0.02, cz), (0.13, 0.04, 0.004), 'steel', rot=(0, 45 * sx * sz, 0))
                screw((cx, yb - 0.0005, cz), 0.004, (0, -1, 0), 'steel')


def cafe_table():
    """bistro table: a round oak top with a rounded edge screwed to a cast-iron spider plate, a moulded cast-iron column
    and four splayed cast feet with levelling glides. 0.76 x 0.75"""
    H, tt, R0 = 0.75, 0.028, 0.38
    lathe([(0.0, H - tt), (R0 - 0.012, H - tt), (R0, H - tt + 0.008), (R0, H - 0.008), (R0 - 0.012, H), (0.0, H)] if HI else
          [(0.0, H - tt), (R0, H - tt), (R0, H), (0.0, H)], 24, 'oak', segs_hi=72)      # the game top: a plain 24-sided disc
    # the spider plate under the top and its four arms, screwed up into the top
    lathe([(0.0, H - tt - 0.012), (0.075, H - tt - 0.012), (0.075, H - tt), (0.0, H - tt)], 10, 'cast_iron', segs_hi=32)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        box((ca * 0.13, H - tt - 0.006, sa * 0.13), (0.13, 0.012, 0.03), 'cast_iron', bevel=0.002, rot=(0, -math.degrees(a), 0))
        if HI:
            screw((ca * 0.18, H - tt - 0.012 - 0.0005, sa * 0.18), 0.0045, (0, -1, 0), 'steel')
    # the column: a moulded lathe from the foot hub up to the plate
    lathe([(0.0, 0.05), (0.055, 0.05), (0.06, 0.07), (0.045, 0.09), (0.03, 0.12), (0.024, 0.30), (0.022, 0.55), (0.026, 0.63),
           (0.04, 0.66), (0.045, H - tt - 0.012), (0.0, H - tt - 0.012)] if HI else
          [(0.0, 0.05), (0.058, 0.06), (0.03, 0.12), (0.022, 0.55), (0.04, 0.66), (0.045, H - tt - 0.012), (0.0, H - tt - 0.012)], 8, 'cast_iron', segs_hi=32)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        tube([(ca * 0.03, 0.075, sa * 0.03), (ca * 0.14, 0.06, sa * 0.14), (ca * 0.255, 0.035, sa * 0.255), (ca * 0.30, 0.03, sa * 0.30)]
             if HI else [(ca * 0.03, 0.075, sa * 0.03), (ca * 0.20, 0.05, sa * 0.20), (ca * 0.30, 0.03, sa * 0.30)], 0.016, 5, 'cast_iron', 12)
        cyl((ca * 0.30, 0.0, sa * 0.30), (ca * 0.30, 0.03, sa * 0.30), 0.02, 0.016, 6, 'plastic_black', caps=HI, segs_hi=16)   # caps hidden: floor, foot


def waiting_bench():
    """beam seating, the kind in every waiting room: a steel box beam on two T-legs with glides, three one-piece
    moulded navy shells (seat curving up into the back) each on a pressed-steel bracket bolted to the beam, four
    armrests on steel uprights bolted to the beam. 1.482 x 0.52 x 0.88, faces +Z"""
    W = 1.482
    yb, bh, bd, zb = 0.36, 0.05, 0.08, -0.03          # beam centre height, height, depth, centre z
    box((0, yb, zb), (W - 0.03, bh, bd), 'steel_black', bevel=0.006, segs=0, axis='X')
    for sx in (-1, 1):
        x = sx * (W / 2 - 0.22)
        box((x, (yb - bh / 2) / 2 + 0.015, zb), (0.06, yb - bh / 2 - 0.03 + 0.002, 0.05), 'steel_black', bevel=0.004, segs=0, axis='Y')
        box((x, 0.022, zb), (0.07, 0.03, 0.50), 'steel_black', bevel=0.006, segs=0, axis='Z')
        for z in (zb - 0.23, zb + 0.23):
            cyl((x, 0.0, z), (x, 0.007, z), 0.02, 0.02, 8, 'plastic_black')
        if HI:
            box((x, yb - bh / 2 - 0.004, zb), (0.10, 0.008, 0.10), 'steel_black', bevel=0.002)      # the leg's top plate
            for dx in (-0.035, 0.035):
                screw((x + dx, yb - bh / 2 - 0.0085, zb), 0.005, (0, -1, 0), 'steel')
    sw = (W - 0.08) / 3
    ys = yb + bh / 2 + 0.035           # the shell's underside over the bracket
    for i in range(3):
        xc = -W / 2 + 0.04 + sw * (i + 0.5)
        hw = (sw - 0.075) / 2
        def shell_pt(u, v, xc=xc, hw=hw):
            x = xc + (u - 0.5) * 2 * hw
            dish = 0.012 * (1 - (2 * u - 1) ** 2)
            if v < 0.55:                               # the seat, front edge rolled down
                t = v / 0.55
                z = 0.20 - t * 0.40
                y = ys + 0.012 * math.sin(math.pi * t) - dish - (0.025 * (1 - t / 0.12) if t < 0.12 else 0)
            else:                                      # round the bend and up the back, leaning back
                t = (v - 0.55) / 0.45
                a = min(1.0, t / 0.25) * math.radians(78)
                r = 0.06
                bz, by = -0.20 - r * math.sin(a), ys + r * (1 - math.cos(a))
                up = max(0.0, (t - 0.25) / 0.75) * 0.40
                z = bz - up * math.sin(math.radians(12)) - dish
                y = by + up * math.cos(math.radians(12))
            return (x, y, z)
        surface(shell_pt, 2, 5, 0.007, 'plastic_navy')
        # the bracket: a pressed-steel saddle from the beam top up to the shell, its top shaped to the shell's underside
        box((xc, (yb + bh / 2 + ys) / 2 + 0.001, -0.02), (0.10, ys - yb - bh / 2 + 0.004, 0.26), 'steel_black', bevel=0.004, segs=0)
        top = yb + bh / 2 + (ys - yb - bh / 2 + 0.004) + 0.001
        for v in PARTS[-1][0].verts:
            x, y, z = v.co.x, v.co.z, -v.co.y
            if y > (yb + bh / 2 + ys) / 2 + 0.001:
                u = (x - xc) / (2 * hw) + 0.5; vv = min(max((0.20 - z) / 0.40, 0.0), 1.0) * 0.55
                under = shell_pt(u, vv)[1] - 0.007
                v.co.z = under - (top - y) + 0.0005
        if HI:
            for dx in (-0.03, 0.03):           # bolt heads up through the shell, under the sitter
                for z in (-0.10, 0.06):
                    vv = (0.20 - z) / 0.40 * 0.55
                    dome((xc + dx, shell_pt((dx) / (2 * hw) + 0.5, vv)[1] - 0.0005, z), (0, 1, 0), 0.0055, 0.0025, 'steel', 12)
    for i in range(4):                                  # armrests in the gaps between the shells
        x = -W / 2 + 0.04 + sw * i
        x = max(min(x, W / 2 - 0.04), -W / 2 + 0.04)
        post([(x, yb + bh / 2 - 0.002, zb), (x, 0.60, zb + 0.02)], 0.024, 0.05, 'steel_black')
        box((x, 0.612, 0.04), (0.05, 0.026, 0.30), 'plastic_black', bevel=0.01, segs=0, axis='Z')


def office_chair():
    """task chair: a five-star aluminium base on twin-wheel castors, a gas lift in a black shroud, a mechanism box
    bolted under a charcoal upholstered seat, a mesh back in a black frame on a spine from the mechanism, two T-arms
    bolted under the seat. 0.61 x 0.617 x 1.019, faces +Z"""
    hub_y = 0.105
    for k in range(5):
        a = 2 * math.pi * k / 5 + math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        ex, ez = ca * 0.275, sa * 0.275
        tube([(ca * 0.03, hub_y, sa * 0.03), (ca * 0.15, hub_y - 0.012, sa * 0.15), (ex, 0.085, ez)], 0.017, 6, 'aluminium', 12)
        cyl((ex, 0.068, ez), (ex, 0.092, ez), 0.019, 0.019, 6, 'aluminium', caps=HI, segs_hi=16)     # the castor socket
        # the castor: a fork hood and two wheels on an axle, the hood hung under the socket
        box((ex - ca * 0.012, 0.052, ez - sa * 0.012), (0.05, 0.034, 0.05), 'plastic_black', bevel=0.012, segs=0, rot=(0, -math.degrees(a), 0))
        for side in (-1, 1):
            wx, wz = ex - ca * 0.02 + (-sa) * side * 0.016, ez - sa * 0.02 + ca * side * 0.016
            cyl((wx - (-sa) * 0.008, 0.026, wz - ca * 0.008), (wx + (-sa) * 0.008, 0.026, wz + ca * 0.008), 0.026, 0.026, 6, 'plastic_black', segs_hi=24)
    lathe([(0.0, hub_y - 0.035), (0.045, hub_y - 0.035), (0.05, hub_y), (0.04, hub_y + 0.03), (0.0, hub_y + 0.03)], 10, 'aluminium', segs_hi=32)
    lathe([(0.0, hub_y + 0.02), (0.03, hub_y + 0.02), (0.028, 0.30), (0.0, 0.30)], 10, 'plastic_black', segs_hi=28)    # the shroud
    cyl((0, 0.29, 0), (0, 0.43, 0), 0.014, 0.014, 8, 'chrome')                                            # the lift's rod, into the mechanism
    ys = 0.42
    box((0, ys + 0.022, 0.0), (0.20, 0.044, 0.24), 'plastic_black', bevel=0.008, segs=1)                # the mechanism
    box((0.14, ys + 0.02, 0.06), (0.10, 0.008, 0.012), 'plastic_black', bevel=0.003) if HI else None     # the lever
    cushion((0, ys + 0.044 + 0.04, 0.03), (0.50, 0.08, 0.47), 'charcoal_fabric', puff=0.01, round_=0.035, lo_segs=1)
    box((0, ys + 0.044 + 0.006, 0.03), (0.46, 0.012, 0.43), 'plastic_black', bevel=0.004, segs=0)       # the seat pan
    # the spine: out of the back of the mechanism, round under the seat and up behind it
    box((0, ys + 0.022, -0.185), (0.07, 0.03, 0.15), 'plastic_black', bevel=0.006, segs=1, axis='Z')
    post([(0, ys + 0.008, -0.26), (0, 0.66, -0.272), (0, 0.70, -0.272)], 0.07, 0.03, 'plastic_black', bevel=0.006)
    # the back: a frame with a mesh panel in it, leaning back 8 degrees, held on the spine
    lean = math.tan(math.radians(8))
    yc, hh, hw = 0.82, 0.40, 0.235
    zc = -0.272 - 0.015 - 0.012
    def bk(u, v):
        x = (u - 0.5) * 2 * hw
        y = yc - hh / 2 + v * hh
        return (x, y, zc - lean * (y - yc) + 0.025 * (2 * u - 1) ** 2)
    surface(lambda u, v: bk(0.03 + u * 0.94, 0.04 + v * 0.92), 2, 3, 0.004, 'mesh')
    for v in (0.0, 1.0):
        pts = [bk(k / (8 if HI else 4), v) for k in range(9 if HI else 5)]
        tube(pts, 0.012, 4, 'plastic_black', 10)
    for u in (0.0, 1.0):
        pts = [bk(u, k / (4 if HI else 2)) for k in range(5 if HI else 3)]
        tube(pts, 0.012, 4, 'plastic_black', 10)
    # T-arms: a bar bolted under the seat pan, rising to a pad
    for sx in (-1, 1):
        box((sx * 0.17, ys + 0.044 - 0.006, 0.0), (0.12, 0.012, 0.06), 'plastic_black', bevel=0.003, segs=0)
        post([(sx * 0.235, ys + 0.038, 0.0), (sx * 0.265, ys + 0.10, 0.0), (sx * 0.265, 0.655, 0.0)], 0.024, 0.05, 'plastic_black', bevel=0.005)
        box((sx * 0.265, 0.668, 0.02), (0.07, 0.026, 0.25), 'plastic_black', bevel=0.01, segs=0, axis='Z')
        if HI:
            for z in (-0.018, 0.018):
                screw((sx * 0.17, ys + 0.044 - 0.0125, z), 0.005, (0, -1, 0), 'steel')


def tilt_axes(t):
    """for a box made with rot=(t, 0, 0): its front (+Z) normal and its up axis, in game coords"""
    r = math.radians(t)
    return Vector((0, -math.sin(r), math.cos(r))), Vector((0, math.cos(r), math.sin(r)))


def cash_register():
    """a modern till on rubber feet: a black cash drawer unit with a key lock, a touch screen turned to the staff (+Z)
    on a hinge block and post, a small customer display on an arm off the same post (facing -Z), a receipt printer with
    a curl of paper, a card reader in a cradle. 0.454 x 0.412 x 0.51"""
    for sx in (-1, 1):
        for sz in (-1, 1):
            cyl((sx * 0.19, 0.0, sz * 0.17), (sx * 0.19, 0.006, sz * 0.17), 0.012, 0.012, 6, 'rubber')
    y0 = 0.006
    box((0, y0 + 0.055, -0.005), (0.44, 0.11, 0.39), 'plastic_black', bevel=0.006, segs=1)
    box((0, y0 + 0.05, 0.1925), (0.42, 0.085, 0.006), 'plastic_black', bevel=0.002, segs=0)              # the drawer front
    if HI:
        box((0, y0 + 0.076, 0.1975), (0.10, 0.012, 0.006), 'steel', bevel=0.002)                          # the lip
        cyl((0.15, y0 + 0.05, 0.1955), (0.15, y0 + 0.05, 0.2005), 0.008, 0.008, 8, 'steel')               # the key lock
    ytop = y0 + 0.11
    # the post and the hinge block
    box((0, ytop + 0.006, -0.06), (0.12, 0.012, 0.10), 'plastic_black', bevel=0.004, segs=1)               # its base plate
    post([(0, ytop + 0.011, -0.06), (0, 0.26, -0.075)], 0.04, 0.03, 'plastic_black', bevel=0.004)
    box((0, 0.27, -0.075), (0.06, 0.035, 0.04), 'plastic_black', bevel=0.004, segs=1)
    # the screen: housing tilted up towards the staff, its back on the hinge block
    t = -20.0
    n, up = tilt_axes(t)
    C = Vector((0, 0.27, -0.075)) + Vector((0, 0, 1)) * 0.02 + n * 0.0125 + up * 0.04
    box(tuple(C), (0.32, 0.21, 0.025), 'plastic_black', bevel=0.006, segs=1, rot=(t, 0, 0))
    box(tuple(C + n * 0.0125), (0.29, 0.175, 0.002), 'screen', segs=0, rot=(t, 0, 0))
    # the customer display: an arm up and back off the hinge block, a small display facing the customer
    post([(0, 0.285, -0.09), (0, 0.40, -0.13)], 0.022, 0.022, 'plastic_black', bevel=0.003)
    t2 = 15.0
    n2, up2 = tilt_axes(t2)            # its front faces -Z: the box's own -Z side
    D = Vector((0, 0.40, -0.13)) + Vector((0, 0, -1)) * 0.011 + Vector((0, 0.0, 0.0))
    D = D + Vector((0, math.sin(math.radians(t2)), -math.cos(math.radians(t2)))) * 0.012
    box(tuple(D), (0.20, 0.075, 0.024), 'plastic_black', bevel=0.004, segs=1, rot=(t2, 0, 0))
    box(tuple(D + Vector((0, math.sin(math.radians(t2)), -math.cos(math.radians(t2)))) * 0.012), (0.17, 0.05, 0.002), 'glass_dark', segs=0, rot=(t2, 0, 0))
    # the receipt printer and its paper
    box((0.145, ytop + 0.045, 0.09), (0.12, 0.09, 0.15), 'plastic_grey', bevel=0.012, segs=1)
    if HI:
        box((0.145, ytop + 0.0905, 0.10), (0.09, 0.002, 0.004), 'plastic_black')                      # the paper slot
    bowed_board(0.145 - 0.04, 0.145 + 0.04, ytop + 0.09 + 0.03, 0.06, 0.104, 0.0, 0.0008, 'paper', lean=-0.4)
    # the card reader in its cradle
    box((-0.155, ytop + 0.01, 0.09), (0.09, 0.02, 0.10), 'plastic_black', bevel=0.004, segs=0)
    t3 = -25.0
    n3, up3 = tilt_axes(t3)
    R = Vector((-0.155, ytop + 0.02, 0.09)) + up3 * 0.06 + n3 * (-0.008)
    box(tuple(R), (0.07, 0.13, 0.022), 'plastic_black', bevel=0.007, segs=1, rot=(t3, 0, 0))
    box(tuple(R + n3 * 0.011 + up3 * 0.025), (0.05, 0.04, 0.002), 'glass_dark', segs=0, rot=(t3, 0, 0))
    if HI:
        for k in range(12):        # the keypad
            kx, ky = (k % 3 - 1) * 0.014, -0.012 - (k // 3) * 0.011
            box(tuple(R + n3 * 0.0115 + up3 * ky + Vector((kx, 0, 0))), (0.01, 0.007, 0.002), 'plastic_grey', rot=(t3, 0, 0))


def shop_counter():
    """a retail counter: a grey laminate top overhanging a slatted oak front (the customer side, +Z, as the old one)
    screwed to a backing panel, cream laminate ends and a middle divider, open shelves on the staff side (-Z, where
    the old one has its drawers) with stock on them, a black kick plinth set back under it all. 1.82 x 0.672, top at
    0.96 (the old one's 1.09 counted a till on top). Built with the customer side at -Z, then turned round."""
    first = len(PARTS)
    _shop_counter_body()
    for bm, _, _ in PARTS[first:]:
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi, 3, 'Z'))


def _shop_counter_body():
    W, D, H = 1.82, 0.672, 0.96
    tt = 0.035
    yt = H - tt
    box((0, H - tt / 2, 0), (W, tt, D), 'laminate_grey', bevel=0.008, segs=1)
    box((0, 0.05, 0.0), (W - 0.10, 0.10, D - 0.12), 'plastic_black', segs=0)                         # the plinth
    for x in (-(W / 2 - 0.03), 0.0, W / 2 - 0.03):
        box((x, (yt + 0.0) / 2 + 0.0, 0.0), (0.036, yt, D - 0.03), 'laminate_cream', bevel=0.003, segs=0, axis='Y')
    zp = -D / 2 + 0.05                                    # the backing panel's front face
    box((0, (yt + 0.10) / 2, zp + 0.009), (W - 0.096, yt - 0.10, 0.018), 'laminate_cream', segs=0)
    n = 18
    sw = (W - 0.10) / n
    for i in range(n):                                    # the slats, on the backing panel's face
        x = -(W - 0.10) / 2 + sw * (i + 0.5)
        box((x, (yt + 0.10) / 2 + 0.0, zp - 0.01), (sw - 0.012, yt - 0.10 - 0.004, 0.02), 'oak', bevel=0.003, segs=0, axis='Y')
        if HI:
            for y in (0.20, yt - 0.10):
                screw((x, y, zp - 0.02 - 0.0005), 0.004, (0, 0, -1), 'steel')
    for y in (0.10, 0.50):                                # shelves between the ends and the divider
        for sx in (-1, 1):
            box((sx * (W / 4 - 0.0075), y + 0.0125, (zp + 0.018 + D / 2 - 0.015) / 2), (W / 2 - 0.03 - 0.018 - 0.018 + 0.002, 0.025,
                D / 2 - 0.015 - zp - 0.018), 'laminate_cream', bevel=0.002, segs=0, axis='X')
    rng = random.Random(7)
    zc = (zp + 0.018 + D / 2) / 2
    for y0 in (0.125, 0.525):
        for sx in (-1, 1):
            x = sx * 0.04 if sx > 0 else -(W / 2 - 0.05)
            xe = W / 2 - 0.05 if sx > 0 else -0.04
            while x < xe - 0.12:
                w = rng.uniform(0.12, 0.26); h = rng.uniform(0.10, 0.24); d = rng.uniform(0.18, 0.30)
                w = min(w, xe - x)
                if HI:
                    box((x + w / 2, y0 + h / 2, zc + rng.uniform(-0.02, 0.04)), (w - 0.01, h, d), 'goods', bevel=0.003)
                else:
                    box((x + w / 2, y0 + h / 2, zc + 0.01), (w - 0.01, h, d), 'goods', segs=0)
                x += w + rng.uniform(0.01, 0.06)


def drinks_fridge():
    """a glass-door drinks cooler: a white cabinet with a red header panel, a black aluminium door frame hung on two
    hinges with a long handle on standoffs (the glass itself left out so the stock reads), five wire shelves on
    brackets with bottles and cans standing on them, levelling feet. 0.785 x 0.762 x 2.0, door +Z"""
    W, D, H = 0.785, 0.762, 2.0
    zb, zf = -D / 2, D / 2 - 0.06                         # the cabinet's back and front (the door sits in front)
    yb0, yb1 = 0.06, H
    for sx in (-1, 1):
        box((sx * (W / 2 - 0.02), (yb0 + yb1) / 2, (zb + zf) / 2), (0.04, yb1 - yb0, zf - zb), 'laminate_white', bevel=0.006, segs=1, axis='Y')
    box((0, yb1 - 0.02, (zb + zf) / 2), (W - 0.08 + 0.002, 0.04, zf - zb), 'laminate_white', segs=0)
    box((0, yb0 + 0.04, (zb + zf) / 2), (W - 0.08 + 0.002, 0.08, zf - zb), 'laminate_white', segs=0)
    box((0, (yb0 + yb1) / 2, zb + 0.015), (W - 0.08 + 0.002, yb1 - yb0 - 0.002, 0.03), 'laminate_white', segs=0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            cyl((sx * (W / 2 - 0.05), 0.0, sz * 0.28 - 0.03), (sx * (W / 2 - 0.05), yb0, sz * 0.28 - 0.03), 0.018, 0.012, 6, 'plastic_black')
    # the header: a red panel across the top of the front, a lighter strip in it
    box((0, H - 0.12, zf + 0.012), (W, 0.20, 0.024), 'red_paint', bevel=0.008, segs=1, axis='X')
    if HI:
        box((0, H - 0.12, zf + 0.0245), (W - 0.12, 0.05, 0.002), 'plastic_white')
    # the door frame, in front of the cabinet under the header
    yd0, yd1 = yb0 + 0.01, H - 0.22
    zd = zf + 0.02
    for sx in (-1, 1):
        box((sx * (W / 2 - 0.03), (yd0 + yd1) / 2, zd), (0.06, yd1 - yd0, 0.04), 'plastic_black', bevel=0.006, segs=1, axis='Y')
    for y in (yd0 + 0.04, yd1 - 0.04):
        box((0, y, zd), (W - 0.12 + 0.002, 0.08, 0.04), 'plastic_black', bevel=0.006, segs=1, axis='X')
    if HI:
        for y in (yd0 + 0.2, yd1 - 0.2):                  # hinges on the left
            cyl((-W / 2 + 0.003, y - 0.04, zd - 0.02), (-W / 2 + 0.003, y + 0.04, zd - 0.02), 0.008, 0.008, 8, 'steel')
    hx = W / 2 - 0.03                                     # the handle on the door frame's right-hand bar
    cyl((hx, 0.70, zd + 0.055), (hx, 1.40, zd + 0.055), 0.012, 0.012, 6, 'steel')
    for y in (0.72, 1.38):
        cyl((hx, y, zd + 0.02), (hx, y, zd + 0.06), 0.009, 0.009, 6, 'steel')
    # inside: shelves on brackets, stock on the shelves
    x_in = W / 2 - 0.04
    rng = random.Random(5)
    zs0, zs1 = zb + 0.03, zf - 0.04
    for i, y in enumerate([0.16 + k * 0.34 for k in range(5)]):
        for sx in (-1, 1):
            box((sx * (x_in - 0.01), y - 0.012, (zs0 + zs1) / 2), (0.02, 0.012, zs1 - zs0 - 0.04), 'steel', segs=0, axis='Z')
        box((0, y, (zs0 + zs1) / 2), (2 * x_in - 0.002, 0.012, zs1 - zs0), 'steel', segs=0, axis='X')
        cans = i == 2
        hgt = 0.125 if cans else 0.26
        if not HI:            # the game version: the front row as one block (the bottles baked onto its front and top)
            box((0, y + 0.006 + hgt / 2, zs1 - 0.06), (2 * x_in - 0.04, hgt, 0.10), 'goods', segs=0)
            box((0, y + 0.006 + hgt / 2 - 0.02, (zs0 + zs1) / 2 - 0.06), (2 * x_in - 0.04, hgt - 0.04, zs1 - zs0 - 0.16), 'goods', segs=0)
            continue
        r = 0.033 if cans else 0.036
        nx = int((2 * x_in - 0.04) / (2 * r + 0.006))
        for row in range(4):
            z = zs1 - 0.06 - row * (2 * r + 0.01)
            if z < zs0 + r:
                break
            for k in range(nx):
                x = -x_in + 0.02 + r + 0.003 + k * (2 * r + 0.006)
                yy = y + 0.006
                if cans:
                    lathe([(0, yy), (r * 0.85, yy), (r, yy + 0.008), (r, yy + hgt - 0.012), (r * 0.85, yy + hgt), (0, yy + hgt)], 8, 'goods',
                          c=(x, 0, z), segs_hi=16)
                else:
                    h = hgt * rng.uniform(0.85, 1.0)
                    lathe([(0, yy), (r, yy), (r, yy + h * 0.62), (r * 0.45, yy + h * 0.82), (r * 0.35, yy + h * 0.94), (r * 0.38, yy + h * 0.95),
                           (r * 0.38, yy + h), (0, yy + h)], 8, 'goods', c=(x, 0, z), segs_hi=16)


def office_desk():
    """an office desk: an oak top on a grey three-drawer pedestal (bar handles on standoffs) and a grey end panel, a
    modesty panel between them, glides under; on it a monitor on a stand turned to the sitter (+Z), its cable down
    through a grommet, a keyboard with keys, a mouse, a mug with a handle and a paper tray with paper.
    1.5 x 0.755, 1.17 tall with the monitor"""
    W, D, H = 1.5, 0.755, 0.74
    tt = 0.03
    yt = H - tt
    slab(round_rect(-W / 2, W / 2, -D / 2, D / 2, 0.01, 0.01, 2 if HI else 1), yt, H, 'oak', bevel=0.006)
    px = W / 2 - 0.23
    box((px, (yt + 0.009) / 2, -0.01), (0.42, yt - 0.009, D - 0.06), 'laminate_grey', bevel=0.004, segs=0, axis='Y')       # on the glides
    box((-W / 2 + 0.04, (yt + 0.009) / 2, -0.01), (0.03, yt - 0.009, D - 0.06), 'laminate_grey', bevel=0.004, segs=0, axis='Y')
    for x, w in ((px, 0.40), (-W / 2 + 0.04, 0.02)):
        for z in (-D / 2 + 0.06, D / 2 - 0.08):
            cyl((x, 0.0, z), (x, 0.009, z), 0.012, 0.012, 6, 'plastic_black')
    xa, xb = -W / 2 + 0.04 + 0.015, px - 0.21                  # the end panel's and the pedestal's inner faces
    box(((xa + xb) / 2, 0.46, -D / 2 + 0.06), (xb - xa + 0.004, 0.48, 0.018), 'laminate_grey', segs=0, axis='X')     # the modesty panel
    zfront = D / 2 - 0.04
    for k in range(3):
        y = 0.04 + k * 0.225
        box((px, y + 0.105, zfront + 0.009), (0.40, 0.205, 0.018), 'laminate_grey', bevel=0.003, segs=0)
        hy = y + 0.17
        cyl((px - 0.06, hy, zfront + 0.034), (px + 0.06, hy, zfront + 0.034), 0.006, 0.006, 6, 'steel')
        for dx in (-0.05, 0.05):
            cyl((px + dx, hy, zfront + 0.018), (px + dx, hy, zfront + 0.034), 0.005, 0.005, 5, 'steel')
    # the monitor, centred towards the back, facing the sitter
    mz = -0.17
    box((0, H + 0.006, mz), (0.24, 0.012, 0.18), 'plastic_black', bevel=0.004, segs=1)
    post([(0, H + 0.011, mz - 0.03), (0, H + 0.24, mz - 0.03)], 0.05, 0.025, 'plastic_black', bevel=0.004)
    box((0, H + 0.25, mz - 0.03 + 0.0125 + 0.012), (0.08, 0.08, 0.024), 'plastic_black', bevel=0.004, segs=0)
    box((0, H + 0.26, mz - 0.03 + 0.0125 + 0.024 + 0.0125), (0.56, 0.34, 0.025), 'plastic_black', bevel=0.006, segs=1)
    box((0, H + 0.27, mz - 0.03 + 0.0125 + 0.024 + 0.025 + 0.001), (0.53, 0.30, 0.002), 'screen', segs=0)
    tube([(0.0, H + 0.10, mz - 0.03 - 0.0125), (0.0, H + 0.02, mz - 0.08), (0.0, H - 0.005, mz - 0.10)], 0.004, 4, 'plastic_black', 6)
    if HI:
        cyl((0.0, H - 0.002, mz - 0.10), (0.0, H + 0.002, mz - 0.10), 0.03, 0.03, 12, 'plastic_black')        # the grommet
    # keyboard, mouse, mug, tray
    kc = (0.0, H + 0.011, 0.06)
    box(kc, (0.44, 0.02, 0.14), 'plastic_grey', bevel=0.005, segs=1, rot=(4, 0, 0))
    if HI:
        for r_ in range(5):
            for c_ in range(16):
                box((-0.195 + c_ * 0.026, H + 0.0225 - r_ * 0.0018, 0.012 + r_ * 0.024), (0.021, 0.006, 0.019), 'plastic_white', bevel=0.0015, rot=(4, 0, 0))
    box((0.30, H + 0.012, 0.08), (0.06, 0.024, 0.10), 'plastic_grey', bevel=0.012, segs=1)
    mug = (-0.42, H, 0.10)
    lathe([(0.0, 0.0), (0.04, 0.0), (0.042, 0.095), (0.036, 0.095), (0.034, 0.012), (0.0, 0.012)], 8, 'ceramic_teal', c=mug, segs_hi=32)
    tube([(mug[0] + 0.040, mug[1] + 0.075, mug[2]), (mug[0] + 0.065, mug[1] + 0.065, mug[2]), (mug[0] + 0.065, mug[1] + 0.03, mug[2]),
          (mug[0] + 0.040, mug[1] + 0.022, mug[2])], 0.006, 4, 'ceramic_teal', 8)
    box((-0.52, H + 0.006, -0.15), (0.26, 0.012, 0.33), 'plastic_black', bevel=0.003, segs=0)
    for sx in (-1, 1):
        box((-0.52 + sx * 0.125, H + 0.035, -0.15), (0.01, 0.07, 0.33), 'plastic_black', bevel=0.002, segs=0)
    box((-0.52, H + 0.012 + 0.012, -0.15), (0.21, 0.024, 0.30), 'paper', bevel=0.001, segs=0)


def brochure_rack():
    """a floor brochure stand: a weighted steel base on glides, two steel uprights leaning back a little, a grey back
    panel clipped between them, eight clear pockets in two columns screwed to the panel with a leaflet in each, a blue
    header sign across the top. 0.52 x 0.42 x 1.55, faces +Z"""
    box((0, 0.015, 0.0), (0.52, 0.024, 0.42), 'steel_black', bevel=0.006, segs=1)
    for sx in (-1, 1):
        for sz in (-1, 1):
            cyl((sx * 0.22, 0.0, sz * 0.18), (sx * 0.22, 0.003, sz * 0.18), 0.015, 0.015, 6, 'plastic_black')
    lean = math.tan(math.radians(8))
    zb0 = -0.06
    zu = lambda y: zb0 - lean * (y - 0.027)
    for sx in (-1, 1):
        cyl((sx * 0.235, 0.025, zu(0.025)), (sx * 0.235, 1.52, zu(1.52)), 0.012, 0.012, 8, 'steel')
    # the back panel between the uprights, its front face on the uprights' axis
    yp0, yp1 = 0.18, 1.40
    surface(lambda u, v: (-0.223 + u * 0.446, yp0 + v * (yp1 - yp0), zu(yp0 + v * (yp1 - yp0))), 1, 1, 0.006, 'plastic_grey', axis='Y')
    if HI:
        for sx in (-1, 1):
            for y in (0.30, 0.80, 1.30):
                box((sx * 0.227, y, zu(y) - 0.003), (0.018, 0.03, 0.02), 'plastic_black', bevel=0.003)
    box((0, 1.47, zu(1.47) + 0.0), (0.46, 0.13, 0.024), 'plastic_navy', bevel=0.008, segs=1, rot=(-math.degrees(math.atan(lean)), 0, 0))
    for sx in (-1, 1):
        box((sx * 0.235, 1.47, zu(1.47)), (0.024, 0.13, 0.03), 'plastic_navy', segs=0)
    for r in range(4):
        y = 0.25 + r * 0.29
        for sx in (-1, 1):
            x = sx * 0.11
            z0 = zu(y)                                # the panel's front face at the pocket's bottom
            # the pocket: a bottom lip and a front plate, standing off the panel
            box((x, y, z0 + 0.025), (0.19, 0.008, 0.05), 'acrylic', bevel=0.002, segs=0)
            surface(lambda u, v, x=x, y=y: (x - 0.095 + u * 0.19, y + 0.004 + v * 0.15, zu(y + v * 0.15) + 0.05), 1, 1, 0.004, 'acrylic', axis='Y')
            for sx2 in ((-1, 1) if HI else ()):         # the thin side walls: detail for the bake only
                surface(lambda u, v, x=x, y=y, sx2=sx2: (x + sx2 * 0.095 - (0.004 if sx2 > 0 else 0), y + 0.004 + v * 0.15,
                                                          zu(y + v * 0.15) + u * 0.05), 1, 1, 0.004, 'acrylic', axis='Y')
            # the leaflet: on the lip, leaning back on the panel, taller than the pocket
            surface(lambda u, v, x=x, y=y: (x - 0.08 + u * 0.16, y + 0.004 + v * 0.22, zu(y + v * 0.22) + 0.006 + 0.02 * (1 - v)), 1, 1, 0.004, 'goods', axis='Y')


def display_table():
    """a shop display table: an oak top and a lower oak shelf on walnut legs and aprons, the shelf on rails tenoned into
    the legs; on top folded knitwear and stacks of books, on the shelf three wicker baskets. 1.36 x 0.771 x 0.94"""
    W, D, H = 1.36, 0.771, 0.78
    tt = 0.035
    yt = H - tt
    slab(round_rect(-W / 2, W / 2, -D / 2, D / 2, 0.012, 0.012, 2 if HI else 1), yt, H, 'oak', bevel=0.008)
    xl, zl, L = W / 2 - 0.05, D / 2 - 0.05, 0.05
    for sx in (-1, 1):
        for sz in (-1, 1):
            post([(sx * xl, 0.0, sz * zl), (sx * xl, yt, sz * zl)], L, L, 'walnut', bevel=0.004)
    ya = yt - 0.04
    for sz in (-1, 1):
        box((0, ya, sz * zl), (2 * xl - L + 0.004, 0.08, 0.022), 'walnut', bevel=0.003, segs=0, axis='X')
    for sx in (-1, 1):
        box((sx * xl, ya, 0), (0.022, 0.08, 2 * zl - L + 0.004), 'walnut', bevel=0.003, segs=0, axis='Z')
    ysh = 0.20
    for sz in (-1, 1):
        box((0, ysh - 0.03, sz * zl), (2 * xl - L + 0.004, 0.04, 0.022), 'walnut', bevel=0.003, segs=0, axis='X')
    box((0, ysh - 0.01 + 0.0125, 0), (2 * xl - L + 0.004, 0.025, 2 * zl + 0.022), 'oak', bevel=0.004, segs=0, axis='X')
    rng = random.Random(3)
    fab = ['navy_fabric', 'cream_fabric', 'sage_fabric', 'mustard_fabric', 'oxblood_fabric', 'charcoal_fabric']
    for i, (x, z) in enumerate(((-0.45, -0.17), (-0.15, -0.17), (0.15, -0.17), (0.45, -0.17), (-0.45, 0.17), (-0.15, 0.17), (0.15, 0.17), (0.45, 0.17))):
        y = H
        if i in (2, 5):                        # a stack of books
            for k in range(rng.randint(3, 5)):
                hh = rng.uniform(0.022, 0.035)
                box((x + rng.uniform(-0.01, 0.01), y + hh / 2, z + rng.uniform(-0.01, 0.01)), (rng.uniform(0.15, 0.20), hh, rng.uniform(0.22, 0.26)),
                    'books', bevel=0.002, segs=0, rot=(0, rng.uniform(-6, 6), 0))
                y += hh
            continue
        mat = fab[i % len(fab)]
        for k in range(rng.randint(2, 4)):     # folded knitwear: soft rounded slabs
            cushion((x + rng.uniform(-0.008, 0.008), y + 0.016, z + rng.uniform(-0.008, 0.008)), (0.26, 0.032, 0.28), mat, puff=0.003, round_=0.012)
            y += 0.032
    for x in (-0.38, 0.0, 0.38):              # wicker baskets on the shelf: open boxes with a rim
        yb = ysh + 0.015
        bw, bh, bd = 0.32, 0.17, 0.42
        for sxz in ((0, -bd / 2 + 0.005, bw, 0.01), (0, bd / 2 - 0.005, bw, 0.01)):
            box((x, yb + bh / 2, sxz[1]), (bw, bh, 0.01), 'wicker', bevel=0.002, segs=0, axis='X')
        for sx in (-1, 1):
            box((x + sx * (bw / 2 - 0.005), yb + bh / 2, 0), (0.01, bh, bd - 0.02 + 0.002), 'wicker', bevel=0.002, segs=0, axis='Z')
        box((x, yb + 0.005, 0), (bw - 0.02 + 0.002, 0.01, bd - 0.02 + 0.002), 'wicker', segs=0)
        if HI:
            for z in (-bd / 2 + 0.005, bd / 2 - 0.005):
                cyl((x - bw / 2, yb + bh, z), (x + bw / 2, yb + bh, z), 0.008, 0.008, 6, 'wicker')
            for sx in (-1, 1):
                cyl((x + sx * (bw / 2 - 0.005), yb + bh, -bd / 2), (x + sx * (bw / 2 - 0.005), yb + bh, bd / 2), 0.008, 0.008, 6, 'wicker')


def potted_plant():
    """a rubber plant in a glazed teal pot standing in a terracotta saucer: soil in the pot, three woody stems, broad
    glossy leaves each on a short leaf stalk off its stem. 0.453 x 0.362 x 0.854"""
    lathe([(0.0, 0.0), (0.16, 0.0), (0.165, 0.025), (0.155, 0.025), (0.15, 0.008), (0.0, 0.008)] if HI else
          [(0.0, 0.0), (0.16, 0.0), (0.165, 0.025), (0.0, 0.025)], 12, 'terracotta', segs_hi=48)          # game version: no hidden floor
    lathe([(0.0, 0.008), (0.115, 0.008), (0.122, 0.02), (0.15, 0.20), (0.162, 0.30), (0.172, 0.305), (0.17, 0.33), (0.155, 0.33),
           (0.15, 0.30), (0.145, 0.285), (0.0, 0.285)] if HI else
          [(0.0, 0.008), (0.118, 0.008), (0.15, 0.20), (0.165, 0.30), (0.172, 0.33), (0.15, 0.33), (0.0, 0.285)], 12, 'ceramic_teal', segs_hi=48)
    lathe([(0.0, 0.285), (0.145, 0.285), (0.144, 0.295), (0.07, 0.302), (0.0, 0.305)], 10, 'soil', segs_hi=40)
    rng = random.Random(4)
    stems = [((0.02, 0.29, 0.01), (0.04, 0.80, 0.02)), ((-0.03, 0.29, -0.02), (-0.12, 0.71, -0.05)), ((0.0, 0.29, 0.03), (0.10, 0.63, 0.07))]
    for (a, b) in stems:
        cyl(a, b, 0.009, 0.005, 5, 'stem', segs_hi=12)
        n = 12
        for i in range(n):
            t = 0.28 + 0.70 * i / (n - 1)
            p = Vector(a) + (Vector(b) - Vector(a)) * t
            ang = rng.uniform(0, 2 * math.pi)
            droop = rng.uniform(-0.30, 0.30)
            d = Vector((math.cos(ang), 0.30 + droop + (0.45 if t > 0.9 else 0.0), math.sin(ang))).normalized()
            ln = rng.uniform(0.14, 0.19) * (0.75 if t > 0.9 else 1.0)
            if HI:
                pe = p + Vector((d.x, 0.15, d.z)).normalized() * 0.025     # the leaf stalk
                cyl(tuple(p), tuple(pe), 0.0035, 0.003, 4, 'stem', segs_hi=8)
                leaf_mesh(pe, d, ln, rng.uniform(0.065, 0.085), rng.uniform(0.05, 0.25))
            else:
                leaf_mesh(p, d, ln + 0.025, rng.uniform(0.065, 0.085), rng.uniform(0.05, 0.25))


def indoor_bin():
    """a pedal bin: a brushed-steel body on a black plastic base ring, a domed steel lid on a hinge at the back (a
    barrel and a bracket), a black pedal on a pivot bracket at the front. 0.304 x 0.357 x 0.542"""
    sx_, sz_ = 0.145 / 0.15, 1.0
    def oval():
        for v in PARTS[-1][0].verts:
            v.co.x *= sx_
    lathe([(0.0, 0.0), (0.14, 0.0), (0.145, 0.02), (0.0, 0.02)], 10, 'plastic_black', segs_hi=40); oval()
    lathe([(0.0, 0.02), (0.146, 0.02), (0.15, 0.06), (0.15, 0.46), (0.147, 0.47), (0.0, 0.47)], 10, 'steel', segs_hi=40); oval()
    lathe([(0.0, 0.47), (0.152, 0.47), (0.152, 0.48), (0.14, 0.51), (0.09, 0.535), (0.0, 0.542)], 10, 'steel', segs_hi=40); oval()
    # the hinge at the back
    box((0, 0.465, -0.148), (0.07, 0.03, 0.02), 'plastic_black', bevel=0.002, segs=0)              # set into the body's rim
    cyl((-0.035, 0.48, -0.162), (0.035, 0.48, -0.162), 0.008, 0.008, 6, 'plastic_black')
    # the pedal at the front
    box((0, 0.035, 0.15), (0.05, 0.03, 0.02), 'plastic_black', bevel=0.002, segs=0)                 # the pivot bracket, into the base
    box((0, 0.035, 0.16 + 0.03 - 0.002), (0.10, 0.014, 0.06), 'plastic_black', bevel=0.004, segs=1, rot=(-8, 0, 0))


PROPS = {'cafe_chair': ('food', cafe_chair, 600), 'booth_bench': ('food', booth_bench, 600), 'bookcase': ('gift', bookcase, 1200),
         'side_chair': ('shared', side_chair, 600), 'restaurant_table': ('food', restaurant_table, 1200), 'cafe_table': ('food', cafe_table, 600),
         'waiting_bench': ('shared', waiting_bench, 600), 'office_chair': ('office', office_chair, 1200),
         'cash_register': ('shared', cash_register, 600), 'shop_counter': ('shared', shop_counter, 1200), 'drinks_fridge': ('shared', drinks_fridge, 1200),
         'office_desk': ('office', office_desk, 1200), 'brochure_rack': ('shared', brochure_rack, 600), 'display_table': ('shared', display_table, 1200),
         'potted_plant': ('shared', potted_plant, 600), 'indoor_bin': ('shared', indoor_bin, 300)}


# ------------------------------------------------------------------ build, unwrap, bake
FLOATING = {}      # prop name: parts not joined to the floor (filled by check_attached)


def check_attached(objs, label, tol=0.0025):
    """CUTS lines: two parts of different materials (fixings smaller than 3.5 cm aside) whose faces cut through each other.
    every part must touch another part (within tol, or cut into it), and the touching parts must make one group
    that stands on the floor (y = 0, Blender z = 0); a part outside that group floats. Returns the floating parts."""
    from mathutils.bvhtree import BVHTree
    trees = [BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()) for o in objs]
    verts = [[v.co.copy() for v in o.data.vertices] for o in objs]
    probes = [vs + [p.center.copy() for p in o.data.polygons] for vs, o in zip(verts, objs)]      # corners and face centres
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
            for v in probes[x]:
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
    common = dict(use_selected_to_active=True, cage_extrusion=0.012, max_ray_distance=RAY.get(name, 0.04), margin=6, use_clear=False)
    def bake(layer, typ, **kw):
        tn.image = imgs[layer]; bm.node_tree.nodes.active = tn
        bpy.ops.object.bake(type=typ, **common, **kw)
    scn.cycles.samples = 1
    # colour: metals have no diffuse colour in Cycles (their base colour would bake black), so metallic is set to 0 for
    # this pass; metalness gets its own layer below
    mets = []
    for o in his:
        for m in o.data.materials:
            if m and m.node_tree and 'Principled BSDF' in m.node_tree.nodes:
                inp = m.node_tree.nodes['Principled BSDF'].inputs['Metallic']
                if inp.default_value > 0 and m.name not in [x[0] for x in mets]:
                    mets.append((m.name, inp.default_value)); inp.default_value = 0.0
    bake('color', 'DIFFUSE', pass_filter={'COLOR'})
    for nm, v in mets:
        bpy.data.materials[nm].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = v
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
        me = lo.data
        print('CHECKED', name, 'tris', sum(len(p.vertices) - 2 for p in me.polygons), 'cap', cap); return None
    lo.name = 'prop_%s_near' % name; lo.data.name = lo.name
    bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.context.view_layer.objects.active = lo
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
    if len(lo.data.polygons) > cap:
        raise SystemExit('BUILD STOPPED: %s has %d triangles, over its cap of %d' % (name, len(lo.data.polygons), cap))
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
