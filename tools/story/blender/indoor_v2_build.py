"""Remakes of the 16 most-placed kit indoor props (Yasin, 2 Dec: "they look very bad"), page I only, no new texture.
What was wrong in the game: flat-shaded round parts (every facet shows), hard unbevelled boxes, the blotchy ti_paint tile
on every white surface, salmon cushions everywhere, weak shapes (a stick plant, a box register, blank backs).
What these do instead: bevelled and smooth-shaded parts (normals by angle), real silhouettes, clean colours from page
I's flat swatch row, the shared trims at 128 px/m, and the shading baked into the vertex colour (the kit shader takes
the vertex colour's hue and half its darkness: tools/.../prop_wear_fix.gdshader), AO baked with a floor under the prop.
Same names, footprints, heights, origins and facing as the old props, so a room can swap them without moving anything.
Output: assets/coronado_kit/props/indoor_v2/<group>/prop_<name>_clean_near.glb (+ manifest_indoor_v2.json).
  blender -b --python tools/story/blender/indoor_v2_build.py -- [names,comma,separated]"""
import bpy, bmesh, sys, os, math, json, struct
from mathutils import Vector, Matrix

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OLD = os.path.join(REPO, 'assets/coronado_kit/props/indoor')
NEW = os.path.join(REPO, 'assets/coronado_kit/props/indoor_v2')
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = ARGS[0].split(',') if ARGS and ARGS[0] else None

# ---- page I regions (pixels, x0 y0 x1 y1): the shared 128 px/m trims, flat swatches, goods strips
TRIM = {'wood': (0, 0, 128, 128), 'laminate': (128, 0, 256, 128), 'metal': (256, 0, 384, 128), 'paint': (384, 0, 512, 128),
        'fabric': (512, 0, 640, 128), 'glass': (640, 0, 768, 128), 'plastic': (768, 0, 896, 128), 'brass': (896, 0, 1024, 128)}
# page I's flat swatches: 32 px of colour on a 40 px pitch (x of each colour box); the shader keeps only the vertex
# colour's hue and half its darkness, so a dark colour needs a dark swatch under it (navy, oxblood, charcoal ...)
SW = {'woodflat': 0, 'walnut_sw': 40, 'cream_sw': 80, 'lightgrey': 120, 'pale': 160, 'grey': 200, 'mustard_sw': 240, 'beige': 280,
      'black': 320, 'navy_sw': 360, 'oxblood_sw': 400, 'warmgrey': 480, 'red_sw': 600, 'green': 640, 'darkbrown': 680,
      'orange_sw': 720, 'blue_sw': 760, 'white': 800, 'charcoal_sw': 840}
GOODS = {'grocery': (0, 160, 1024, 192), 'bottles': (0, 192, 1024, 224), 'spines': (0, 224, 1024, 256)}


def region(name):
    if name in TRIM:
        return TRIM[name], True
    if name in SW:
        x = SW[name]
        return (x + 6, 134, x + 26, 154), False
    return GOODS[name], False


# ---- colour hues (normalised in the build: hue only; the darkness comes from the AO bake)
HUE = {'none': (1, 1, 1), 'teal': (0.20, 0.56, 0.52), 'olive': (0.45, 0.50, 0.28), 'charcoal': (0.42, 0.43, 0.45),
       'terracotta': (0.78, 0.42, 0.28), 'navy': (0.22, 0.30, 0.52), 'oxblood': (0.55, 0.20, 0.18), 'sage': (0.55, 0.65, 0.52),
       'leaf': (0.30, 0.55, 0.22), 'leafdark': (0.18, 0.40, 0.16), 'soil': (0.40, 0.30, 0.22), 'mustard': (0.80, 0.62, 0.22),
       'walnut': (0.62, 0.45, 0.32), 'cream': (0.96, 0.93, 0.85), 'cool': (0.85, 0.90, 0.95), 'red': (0.80, 0.22, 0.18),
       'brandblue': (0.20, 0.42, 0.72)}

PARTS = []


def add(bm, mat='paint', hue='none', smooth=True):
    """bm: a bmesh in prop space (metres, Y up = Blender Z); kept as a part with its region and hue"""
    PARTS.append((bm, mat, HUE[hue] if isinstance(hue, str) else hue, smooth))


def G(x, y, z):
    """game (x, y up, z forward) -> Blender (x, -z, y)"""
    return Vector((x, -z, y))


def box(c, s, mat='paint', hue='none', bevel=0.0, segs=1, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * s[0], v.co.y * s[2], v.co.z * s[1]))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=min(bevel, min(s) * 0.45), segments=segs, profile=0.5, affect='EDGES')
    if rot:
        R = (Matrix.Rotation(math.radians(rot[1]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[0]), 4, 'X') @ Matrix.Rotation(math.radians(-rot[2]), 4, 'Y'))
        bmesh.ops.transform(bm, matrix=R, verts=bm.verts)
    bmesh.ops.translate(bm, vec=G(*c), verts=bm.verts)
    add(bm, mat, hue)


def cyl(p0, p1, r0, r1=None, segs=10, mat='metal', hue='none', caps=True):
    r1 = r0 if r1 is None else r1
    a, b = G(*p0), G(*p1)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=segs, radius1=r0, radius2=r1, depth=d.length)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    bmesh.ops.transform(bm, matrix=q.to_matrix().to_4x4(), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(a + b) / 2, verts=bm.verts)
    add(bm, mat, hue)


def lathe(prof, segs, mat='paint', hue='none', c=(0, 0, 0), cap_top=True):
    """prof: [(radius, y)] bottom to top; a closed solid of revolution round the Y axis at c"""
    bm = bmesh.new()
    rings = []
    for r, y in prof:
        rings.append([bm.verts.new(G(c[0] + r * math.cos(2 * math.pi * k / segs), c[1] + y, c[2] + r * math.sin(2 * math.pi * k / segs))) for k in range(segs)])
    for i in range(len(rings) - 1):
        for k in range(segs):
            k1 = (k + 1) % segs
            bm.faces.new([rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]])
    bm.faces.new(list(reversed(rings[0])))
    if cap_top:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    add(bm, mat, hue)


def tube(pts, r, segs=6, mat='metal', hue='none'):
    """a round tube along a polyline (chair frames)"""
    bm = bmesh.new()
    P = [G(*p) for p in pts]
    rings = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        u = t.orthogonal().normalized(); w = t.cross(u)
        rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / segs) + w * math.sin(2 * math.pi * k / segs)) * r) for k in range(segs)])
    for i in range(len(rings) - 1):
        for k in range(segs):
            k1 = (k + 1) % segs
            bm.faces.new([rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]])
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    add(bm, mat, hue)


def shell(fn, nu, nv, off, mat='navy_sw', hue='none'):
    """a closed thin shell from a surface fn(u in -0.5..0.5, v in 0..1) -> game point, thickened by `off`"""
    bm = bmesh.new()
    T = {(a, b): bm.verts.new(G(*fn(a / nu - 0.5, b / nv))) for a in range(nu + 1) for b in range(nv + 1)}
    B_ = {k: bm.verts.new(T[k].co + G(*off)) for k in T}
    for a in range(nu):
        for b in range(nv):
            bm.faces.new([T[(a, b)], T[(a + 1, b)], T[(a + 1, b + 1)], T[(a, b + 1)]])
            bm.faces.new([B_[(a, b + 1)], B_[(a + 1, b + 1)], B_[(a + 1, b)], B_[(a, b)]])
    for a in range(nu):
        for b0, b1 in ((0, 0), (nv, nv)):
            bm.faces.new([T[(a, b0)], B_[(a, b0)], B_[(a + 1, b0)], T[(a + 1, b0)]])
    for b in range(nv):
        for a0 in (0, nu):
            bm.faces.new([T[(a0, b)], T[(a0, b + 1)], B_[(a0, b + 1)], B_[(a0, b)]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    add(bm, mat, hue)


def leaf(base, direction, length, width, mat='plastic', hue='leaf'):
    """a leaf: a bent diamond, both faces (the kit shader culls back faces)"""
    bm = bmesh.new()
    d = Vector(direction).normalized()
    side = Vector((-d.z, 0, d.x)).normalized() if abs(d.y) < 0.95 else Vector((1, 0, 0))
    up = side.cross(d).normalized()
    b = Vector(base)
    p = [b, b + d * length * 0.45 + side * width * 0.5 + up * 0.012, b + d * length - up * length * 0.12, b + d * length * 0.45 - side * width * 0.5 + up * 0.012,
         b + d * length * 0.5 + up * 0.02]
    vs = [bm.verts.new(G(*q)) for q in p]
    vb = [bm.verts.new(G(*q)) for q in p]          # the back face has its own vertices (bmesh will not take a face twice)
    for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)):
        bm.faces.new([vs[i] for i in f])
        bm.faces.new([vb[i] for i in reversed(f)])
    add(bm, mat, hue)


# ------------------------------------------------------------------ the props
def cafe_chair():
    """a bistro chair: steel tube frame (legs and back in one bent tube a side), a round-fronted wood seat, a curved
    wood back rail; faces +Z (the back is at -Z) like the old one. 0.44 x 0.44 x 0.908"""
    h = 0.46
    for sx in (-1, 1):
        x = sx * 0.185
        tube([(x, 0.0, 0.19), (x * 1.02, h - 0.02, 0.17)], 0.011, 8)                                  # front leg
        tube([(x, 0.0, -0.20), (x * 1.0, h - 0.02, -0.165), (x * 0.95, 0.70, -0.19), (x * 0.9, 0.895, -0.205)], 0.011, 8)   # back leg + post
    tube([(-0.17, 0.16, 0.17), (0.17, 0.16, 0.17)], 0.007, 6); tube([(-0.17, 0.16, -0.17), (0.17, 0.16, -0.17)], 0.007, 6)
    tube([(-0.18, 0.16, -0.17), (-0.18, 0.16, 0.17)], 0.007, 6); tube([(0.18, 0.16, -0.17), (0.18, 0.16, 0.17)], 0.007, 6)
    lathe([(0.0, h - 0.035), (0.205, h - 0.035), (0.215, h - 0.02), (0.212, h - 0.005), (0.0, h)], 16, 'wood', 'none', c=(0, 0, 0.005))
    # the back rail: a curved slat between the posts
    pts = []
    for k in range(7):
        a = math.radians(-50 + 100 * k / 6)
        pts.append((math.sin(a) * 0.19, 0.0, -0.11 - math.cos(a) * 0.09))
    for y0, hh in ((0.80, 0.085), (0.66, 0.035)):
        bm = bmesh.new()
        lo = [bm.verts.new(G(p[0], y0 - hh / 2, p[2])) for p in pts]; hi = [bm.verts.new(G(p[0], y0 + hh / 2, p[2])) for p in pts]
        lo2 = [bm.verts.new(G(p[0], y0 - hh / 2, p[2] - 0.014)) for p in pts]; hi2 = [bm.verts.new(G(p[0], y0 + hh / 2, p[2] - 0.014)) for p in pts]
        for i in range(6):
            bm.faces.new([lo[i], lo[i + 1], hi[i + 1], hi[i]]); bm.faces.new([hi2[i], hi2[i + 1], lo2[i + 1], lo2[i]])
            bm.faces.new([hi[i], hi[i + 1], hi2[i + 1], hi2[i]]); bm.faces.new([lo2[i], lo2[i + 1], lo[i + 1], lo[i]])
        bm.faces.new([lo[0], hi[0], hi2[0], lo2[0]]); bm.faces.new([lo[6], lo2[6], hi2[6], hi[6]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        add(bm, 'wood', 'none')
    for sx in (-1, 1):
        for z in (0.19, -0.20):
            cyl((sx * 0.185, 0.0, z), (sx * 0.185, 0.012, z), 0.013, 0.013, 6, 'black')


def side_chair():
    """a wooden dining chair: tapered square legs, side and front stretchers, a seat with a soft edge, a fabric pad, a
    bent top rail and three spindles. 0.44 x 0.497 x 0.92, faces +Z"""
    W, D, H = 0.44, 0.497, 0.46
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * (W / 2 - 0.025), sz * (D / 2 - 0.03)
            top = H - 0.03 if sz > 0 else 0.92
            box((x, top / 2, z), (0.035, top, 0.035), 'wood', 'walnut', bevel=0.004)
        box((sx * (W / 2 - 0.025), 0.17, 0), (0.022, 0.025, D - 0.07), 'wood', 'walnut')
    box((0, 0.17, 0.0), (W - 0.06, 0.022, 0.022), 'wood', 'walnut')
    box((0, H - 0.015, 0.0), (W, 0.03, D - 0.01), 'wood', 'walnut', bevel=0.010, segs=2)
    box((0, H + 0.012, 0.01), (W - 0.05, 0.025, D - 0.08), 'navy_sw', 'none', bevel=0.010, segs=1)
    zb = -(D / 2 - 0.03)
    box((0, 0.86, zb), (W - 0.02, 0.07, 0.03), 'wood', 'walnut', bevel=0.010, segs=2)
    box((0, 0.62, zb), (W - 0.05, 0.03, 0.025), 'wood', 'walnut', bevel=0.006)
    for x in (-0.09, 0.0, 0.09):
        cyl((x, 0.635, zb), (x, 0.83, zb), 0.011, 0.011, 6, 'wood', 'walnut', caps=False)


def restaurant_table():
    """a solid wood table: a 4 cm top with a rounded edge, an apron, tapered legs with dark feet. 1.2 x 0.8 x 0.76"""
    box((0, 0.74, 0), (1.2, 0.04, 0.8), 'wood', 'none', bevel=0.012, segs=2)
    for sx in (-1, 1):
        box((sx * 0.53, 0.66, 0), (0.025, 0.09, 0.62), 'walnut_sw', 'none', bevel=0.004)
    for sz in (-1, 1):
        box((0, 0.66, sz * 0.33), (0.98, 0.09, 0.025), 'walnut_sw', 'none', bevel=0.004)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 0.53, sz * 0.33
            bm = bmesh.new()      # a tapered square leg
            bot, top = [], []
            for (dx, dz) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                bot.append(bm.verts.new(G(x + dx * 0.018, 0.012, z + dz * 0.018))); top.append(bm.verts.new(G(x + dx * 0.03, 0.72, z + dz * 0.03)))
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new([bot[i], bot[j], top[j], top[i]])
            bm.faces.new(list(reversed(bot))); bm.faces.new(top)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            add(bm, 'walnut_sw', 'none', smooth=False)
            box((x, 0.006, z), (0.04, 0.012, 0.04), 'black')


def cafe_table():
    """a bistro table: a round wood top with a rounded edge, a cast-iron column and a four-foot base. 0.76 x 0.75"""
    lathe([(0.0, 0.715), (0.37, 0.715), (0.38, 0.725), (0.378, 0.742), (0.37, 0.75), (0.0, 0.75)], 24, 'wood', 'none')
    lathe([(0.0, 0.66), (0.09, 0.66), (0.09, 0.715), (0.0, 0.715)], 12, 'black')
    lathe([(0.03, 0.06), (0.025, 0.25), (0.022, 0.6), (0.03, 0.66)], 10, 'black', cap_top=False)
    lathe([(0.0, 0.035), (0.07, 0.035), (0.05, 0.08), (0.0, 0.08)], 10, 'black')
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        tube([(0, 0.05, 0), (math.cos(a) * 0.20, 0.035, math.sin(a) * 0.20), (math.cos(a) * 0.30, 0.012, math.sin(a) * 0.30)], 0.016, 6, 'black')
        cyl((math.cos(a) * 0.30, 0.0, math.sin(a) * 0.30), (math.cos(a) * 0.30, 0.012, math.sin(a) * 0.30), 0.02, 0.02, 6, 'black')


def booth_bench():
    """a diner booth: a deep seat cushion, a channel-tufted back, solid wood ends with rounded tops, a finished wood
    back (it is seen from the next booth). 1.3 x 0.636 x 1.05, faces +Z"""
    W, D = 1.3, 0.636
    for sx in (-1, 1):
        box((sx * (W / 2 - 0.025), 0.50, 0), (0.05, 1.0, D), 'wood', 'walnut', bevel=0.012, segs=1)
        cyl((sx * (W / 2 - 0.025), 1.0, -D / 2), (sx * (W / 2 - 0.025), 1.0, D / 2), 0.025, 0.025, 8, 'wood', 'walnut')
    box((0, 0.20, 0.02), (W - 0.1, 0.36, D - 0.06), 'wood', 'walnut')                                 # plinth
    box((0, 0.43, 0.06), (W - 0.1, 0.12, D - 0.18), 'oxblood_sw', 'none', bevel=0.04, segs=2)           # seat cushion
    box((0, 0.07, D / 2 - 0.035), (W - 0.1, 0.10, 0.02), 'black')                                      # kick strip
    box((0, 0.68, -D / 2 + 0.06), (W - 0.1, 0.70, 0.06), 'wood', 'walnut', bevel=0.006)               # back frame
    n = 5
    for i in range(n):                                                                                  # tufted channels
        x = -(W - 0.14) / 2 + (W - 0.14) * (i + 0.5) / n
        box((x, 0.72, -D / 2 + 0.115), ((W - 0.14) / n - 0.006, 0.56, 0.07), 'oxblood_sw', 'none', bevel=0.03, segs=1)
    box((0, 1.035, -D / 2 + 0.05), (W - 0.1, 0.03, 0.12), 'wood', 'walnut', bevel=0.010, segs=1)         # top cap


def waiting_bench():
    """beam seating (3 seats on a steel beam, the kind in every waiting room): moulded seats, armrests, two T-legs.
    1.482 x 0.52 x 0.88, faces +Z"""
    W = 1.482
    box((0, 0.36, -0.02), (W - 0.04, 0.05, 0.07), 'metal', 'none', bevel=0.012, segs=1)                 # the beam
    for sx in (-1, 1):
        x = sx * (W / 2 - 0.20)
        box((x, 0.18, -0.02), (0.06, 0.34, 0.05), 'metal', 'none')
        box((x, 0.015, -0.02), (0.07, 0.03, 0.50), 'metal', 'none')
    sw = (W - 0.08) / 3
    for i in range(3):
        x = -W / 2 + 0.04 + sw * (i + 0.5)
        # a moulded seat and back: closed shells (both sides seen), navy plastic
        nx = 6
        def seat_pt(u, v):
            return (x + u * (sw - 0.05), 0.43 - 0.022 * (1 - (2 * u) ** 2) * math.sin(math.pi * min(v, 0.95)) + (0.015 if v > 0.92 else 0), -0.21 + v * 0.44)
        def back_pt(u, v):
            return (x + u * (sw - 0.06), 0.47 + v * 0.40, -0.23 - 0.05 * v - 0.03 * (2 * u) ** 2)
        shell(seat_pt, 3, 2, (0, -0.018, 0)); shell(back_pt, 3, 2, (0, 0, -0.018))
        box((x, 0.40, -0.215), (0.08, 0.06, 0.03), 'black')                                            # seat bracket
    for i in range(4):
        x = -W / 2 + 0.04 + sw * i
        tube([(x, 0.385, -0.05), (x, 0.61, -0.04), (x, 0.58, 0.19)], 0.012, 4, 'black')                  # armrests


def office_chair():
    """a task chair: five-star base on castors, a gas lift, a padded seat, a mesh back on a spine, loop arms.
    0.61 x 0.617 x 1.019, faces +Z"""
    for k in range(5):
        a = 2 * math.pi * k / 5 + math.pi / 2
        ex, ez = math.cos(a) * 0.29, math.sin(a) * 0.29
        tube([(0, 0.10, 0), (ex * 0.9, 0.075, ez * 0.9), (ex, 0.07, ez)], 0.02, 6, 'black')
        lathe([(0.0, 0.0), (0.026, 0.01), (0.026, 0.04), (0.0, 0.052)], 6, 'black', c=(ex, 0, ez))
    lathe([(0.0, 0.08), (0.05, 0.08), (0.045, 0.13), (0.0, 0.13)], 10, 'black')
    cyl((0, 0.12, 0), (0, 0.42, 0), 0.022, 0.022, 10, 'metal')
    box((0, 0.43, 0), (0.22, 0.03, 0.22), 'black', bevel=0.01)
    box((0, 0.47, 0.02), (0.50, 0.075, 0.48), 'charcoal_sw', 'none', bevel=0.03, segs=2)
    box((0, 0.45, -0.20), (0.06, 0.03, 0.12), 'black')
    tube([(0, 0.45, -0.24), (0, 0.55, -0.27), (0, 0.66, -0.275)], 0.022, 6, 'black')
    box((0, 0.80, -0.27), (0.46, 0.42, 0.05), 'charcoal_sw', 'none', bevel=0.02, segs=2, rot=(-8, 0, 0))
    box((0, 1.0, -0.29), (0.47, 0.035, 0.06), 'black', bevel=0.012, segs=2, rot=(-8, 0, 0))
    for sx in (-1, 1):
        tube([(sx * 0.2, 0.46, -0.10), (sx * 0.26, 0.55, -0.08), (sx * 0.27, 0.66, -0.02), (sx * 0.27, 0.66, 0.12)], 0.013, 6, 'black')
        box((sx * 0.27, 0.675, 0.04), (0.06, 0.025, 0.24), 'black', bevel=0.01, segs=2)


def potted_plant():
    """a rubber plant in a glazed pot: three stems, ~40 broad leaves (solid, both faces), a pot with a rim on a saucer.
    0.453 x 0.362 x 0.854"""
    lathe([(0.0, 0.0), (0.16, 0.0), (0.16, 0.025), (0.0, 0.025)], 16, 'grey', 'terracotta')                            # saucer
    lathe([(0.0, 0.025), (0.12, 0.025), (0.15, 0.20), (0.165, 0.31), (0.175, 0.315), (0.17, 0.335), (0.15, 0.335), (0.145, 0.30), (0.0, 0.30)],
          16, 'grey', 'teal')
    lathe([(0.0, 0.29), (0.147, 0.29), (0.0, 0.305)], 12, 'fabric', 'soil')
    import random
    rng = random.Random(4)
    stems = [((0.02, 0.30, 0.01), (0.04, 0.78, 0.02)), ((-0.03, 0.30, -0.02), (-0.12, 0.70, -0.04)), ((0.0, 0.30, 0.03), (0.10, 0.62, 0.06))]
    for (a, b) in stems:
        cyl(a, b, 0.008, 0.005, 5, 'darkbrown', 'none', caps=False)
        n = 13
        for i in range(n):
            t = 0.25 + 0.75 * i / (n - 1)
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)
            ang = rng.uniform(0, 2 * math.pi)
            droop = rng.uniform(-0.35, 0.35)
            d = (math.cos(ang), 0.35 + droop + 0.4 * (t > 0.9), math.sin(ang))
            leaf(p, d, rng.uniform(0.14, 0.20) * (0.75 if t > 0.9 else 1.0), rng.uniform(0.065, 0.085), 'green',
                 'none' if i % 3 == 0 else (0.62, 1.0, 0.45))


def indoor_bin():
    """a pedal bin: a softly rounded steel body, a domed lid with a hinge at the back, a black pedal. 0.304 x 0.357 x 0.542"""
    bm = bmesh.new()
    rings = []
    prof = [(0.0, 0.0, 0.94), (0.04, 0.0, 1.0), (0.95, 0.0, 1.0), (0.985, 0.0, 0.97)]
    segs = 12
    for t, _, k in prof:
        y = 0.01 + t * 0.47
        rings.append([bm.verts.new(G(math.cos(2 * math.pi * j / segs) * 0.145 * k, y, math.sin(2 * math.pi * j / segs) * 0.15 * k)) for j in range(segs)])
    for i in range(len(rings) - 1):
        for j in range(segs):
            j1 = (j + 1) % segs
            bm.faces.new([rings[i][j], rings[i][j1], rings[i + 1][j1], rings[i + 1][j]])
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    add(bm, 'metal', 'none')
    lathe([(0.0, 0.48), (0.148, 0.48), (0.12, 0.525), (0.0, 0.542)], 12, 'metal', 'none')
    lathe([(0.0, 0.0), (0.144, 0.0), (0.0, 0.012)], 12, 'black')
    box((0, 0.03, 0.165), (0.10, 0.016, 0.06), 'black', bevel=0.006)
    box((0, 0.49, -0.155), (0.08, 0.02, 0.025), 'black')


def cash_register():
    """a modern till: a black cash drawer, a touch screen on a stand turned to the staff (+Z, as the old one), a small
    customer display at the back (-Z), a receipt printer and a card reader. 0.454 x 0.412 x 0.51"""
    box((0, 0.055, 0), (0.44, 0.11, 0.40), 'black', bevel=0.008, segs=2)
    box((0, 0.055, 0.2005), (0.40, 0.07, 0.003), 'grey')
    box((0.0, 0.07, 0.203), (0.08, 0.012, 0.005), 'metal')                                     # drawer lip
    cyl((0.0, 0.11, -0.02), (0.0, 0.26, -0.06), 0.02, 0.018, 8, 'black')
    box((0.0, 0.33, -0.05), (0.33, 0.22, 0.025), 'black', bevel=0.006, segs=2, rot=(-18, 0, 0))
    box((0.0, 0.332, -0.036), (0.30, 0.19, 0.004), 'navy_sw', rot=(-18, 0, 0))                    # the screen (staff side)
    box((0.15, 0.15, 0.10), (0.11, 0.08, 0.13), 'lightgrey', bevel=0.012, segs=2)                  # receipt printer
    box((0.15, 0.192, 0.08), (0.08, 0.004, 0.05), 'white')
    box((-0.16, 0.125, 0.10), (0.07, 0.03, 0.12), 'black', bevel=0.008, segs=2, rot=(-20, 0, 0))   # card reader
    cyl((0.0, 0.26, -0.07), (0.0, 0.43, -0.18), 0.012, 0.012, 6, 'black')
    box((0.0, 0.47, -0.19), (0.20, 0.07, 0.02), 'black', bevel=0.005)                                # customer display
    box((0.0, 0.47, -0.2015), (0.18, 0.05, 0.003), 'green')


def shop_counter():
    """a retail counter: a laminate top with a rounded overhang, a slatted wood front to the customer (-Z), open
    shelves on the staff side (+Z) with boxes on them, a black kick plinth. 1.82 x 0.672 x 1.09 (the old one's
    height counts the till on top: the top is at 0.96)"""
    W, D, H = 1.82, 0.672, 0.96
    box((0, H - 0.02, 0), (W, 0.04, D), 'laminate', 'none', bevel=0.015, segs=2)
    box((0, 0.05, -0.01), (W - 0.06, 0.10, D - 0.10), 'black')
    box((0, 0.52, -D / 2 + 0.06), (W - 0.04, 0.84, 0.03), 'wood', 'walnut', bevel=0.004)
    n = 18
    for i in range(n):                                                                          # front slats
        x = -(W - 0.08) / 2 + (W - 0.08) * (i + 0.5) / n
        box((x, 0.52, -D / 2 + 0.035), ((W - 0.08) / n - 0.014, 0.82, 0.02), 'wood', 'none')
    for sx in (-1, 1):
        box((sx * (W / 2 - 0.02), 0.52, 0.0), (0.04, 0.84, D - 0.04), 'laminate', 'cream', bevel=0.006)
    box((0, 0.52, 0.0), (0.03, 0.84, D - 0.08), 'laminate', 'cream')
    for y in (0.12, 0.50):
        box((0, y, 0.03), (W - 0.08, 0.025, D - 0.14), 'laminate', 'cream')
    import random
    rng = random.Random(7)
    for y0 in (0.1325, 0.5125):
        x = -W / 2 + 0.08
        while x < W / 2 - 0.2:
            w = rng.uniform(0.12, 0.28); h = rng.uniform(0.10, 0.22)
            if abs(x + w / 2) > 0.06:
                box((x + w / 2, y0 + h / 2, 0.08), (w - 0.02, h, 0.28), 'grocery' if rng.random() < 0.5 else 'paint',
                    rng.choice(['none', 'cream', 'mustard', 'sage']))
            x += w + rng.uniform(0.02, 0.10)


def bookcase():
    """a wood bookcase: carcass with a crown and plinth, five shelves of books (spines from page I's goods strip,
    in leaning groups, some lying flat), a back panel. 1.02 x 0.36 x 2.05, faces +Z"""
    W, D, H = 1.02, 0.36, 2.05
    for sx in (-1, 1):
        box((sx * (W / 2 - 0.02), H / 2 - 0.03, 0), (0.04, H - 0.06, D - 0.02), 'wood', 'walnut', bevel=0.004)
    box((0, H - 0.03, 0.005), (W, 0.06, D), 'wood', 'walnut', bevel=0.01, segs=2)
    box((0, 0.05, 0.0), (W - 0.04, 0.10, D - 0.04), 'wood', 'walnut', bevel=0.004)
    box((0, H / 2, -D / 2 + 0.012), (W - 0.06, H - 0.1, 0.02), 'wood', 'walnut')
    import random
    rng = random.Random(11)
    ys = [0.10 + i * 0.385 for i in range(5)]
    x0, y0, x1, y1 = GOODS['spines']
    for k, y in enumerate(ys):
        box((0, y + 0.012, 0.0), (W - 0.06, 0.024, D - 0.05), 'wood', 'walnut', bevel=0.003)
        # books: three rows of spine strips (each a box whose front face shows a slice of the spines strip)
        x = -W / 2 + 0.05
        while x < W / 2 - 0.07:
            w = rng.uniform(0.16, 0.32)
            w = min(w, W / 2 - 0.05 - x)
            h = rng.uniform(0.22, 0.29)
            if rng.random() < 0.15 and w > 0.12:                    # a lying stack
                for s in range(3):
                    box((x + w / 2, y + 0.024 + 0.025 * (s + 0.5), 0.02), (min(w, 0.24) - s * 0.01, 0.024, 0.22), 'spines',
                        rng.choice(['none', 'navy', 'oxblood', 'sage']))
            else:
                box((x + w / 2, y + 0.024 + h / 2, -0.005), (w, h, 0.24), 'spines', 'none')
            x += w + rng.uniform(0.0, 0.03)



def drinks_fridge():
    """a glass-door drinks cooler: a white body with a coloured header, a framed door with a long handle, five shelves of
    bottles and cans behind it (page I's goods strips), dark interior, feet. 0.785 x 0.762 x 2.0, door +Z"""
    W, D, H = 0.785, 0.762, 2.0
    # an open cabinet (sides, top, bottom, back) so the bottles behind the door frame show
    for sx in (-1, 1):
        box((sx * (W / 2 - 0.02), H / 2 + 0.03, -0.045), (0.04, H - 0.06, D - 0.09), 'laminate', 'cream', bevel=0.008)
    box((0, H - 0.02, -0.045), (W, 0.04, D - 0.09), 'laminate', 'cream', bevel=0.008)
    box((0, 0.05, -0.045), (W, 0.04, D - 0.09), 'laminate', 'cream')
    box((0, H / 2 + 0.03, -D / 2 + 0.02), (W - 0.04, H - 0.06, 0.04), 'laminate', 'cream')
    box((0, H - 0.11, D / 2 - 0.075), (W - 0.02, 0.20, 0.04), 'blue_sw', 'none', bevel=0.01, segs=2)
    for sx in (-1, 1):
        box((sx * (W / 2 - 0.04), 0.94, D / 2 - 0.055), (0.05, 1.74, 0.04), 'black', bevel=0.008)
    for y in (0.085, 1.80):
        box((0, y, D / 2 - 0.055), (W - 0.06, 0.05, 0.04), 'black', bevel=0.008)
    box((0, 0.94, D / 2 - 0.105), (W - 0.12, 1.70, 0.01), 'black')                              # the dark inside
    for i, y in enumerate([0.14 + k * 0.33 for k in range(5)]):
        box((0, y, D / 2 - 0.145), (W - 0.12, 0.012, 0.10), 'metal')
        box((0, y + 0.13, D / 2 - 0.125), (W - 0.13, 0.25, 0.02), 'bottles' if i % 3 != 2 else 'grocery', 'none')
    cyl((W / 2 - 0.09, 0.55, D / 2 - 0.015), (W / 2 - 0.09, 1.45, D / 2 - 0.015), 0.014, 0.014, 8, 'metal')
    for y in (0.55, 1.45):
        box((W / 2 - 0.09, y, D / 2 - 0.033), (0.02, 0.02, 0.04), 'metal')
    for sx in (-1, 1):
        for sz in (-1, 1):
            cyl((sx * (W / 2 - 0.06), 0.0, sz * (D / 2 - 0.125)), (sx * (W / 2 - 0.06), 0.03, sz * (D / 2 - 0.125)), 0.02, 0.02, 6, 'black')


def office_desk():
    """a desk: a wood top with a soft edge, a three-drawer pedestal on the right, a modesty panel, a leg panel on the
    left; on it a monitor turned to the sitter (+Z, as the old one), keyboard, mouse, a mug and a paper tray.
    1.5 x 0.755, 1.17 tall with the monitor"""
    W, D, H = 1.5, 0.755, 0.74
    box((0, H - 0.015, 0), (W, 0.03, D), 'wood', 'none', bevel=0.008, segs=2)
    box((W / 2 - 0.22, (H - 0.03) / 2, -0.02), (0.42, H - 0.03, D - 0.06), 'laminate', 'cream', bevel=0.006)
    for k in range(3):
        y = 0.12 + k * 0.22
        box((W / 2 - 0.22, y + 0.09, D / 2 - 0.045), (0.40, 0.19, 0.02), 'laminate', 'cream', bevel=0.004)
        box((W / 2 - 0.22, y + 0.15, D / 2 - 0.03), (0.12, 0.015, 0.02), 'metal')
    box((-W / 2 + 0.025, (H - 0.03) / 2, -0.02), (0.04, H - 0.03, D - 0.06), 'laminate', 'cream', bevel=0.006)
    box((-0.2, 0.45, -D / 2 + 0.06), (0.95, 0.50, 0.02), 'laminate', 'cream')
    # monitor
    box((0, H + 0.008, -0.17), (0.22, 0.016, 0.16), 'black', bevel=0.005)
    box((0, H + 0.14, -0.20), (0.05, 0.26, 0.025), 'black', bevel=0.005)
    box((0, H + 0.26, -0.18), (0.56, 0.34, 0.025), 'black', bevel=0.006, segs=2)
    box((0, H + 0.27, -0.1665), (0.53, 0.30, 0.002), 'navy_sw')
    box((0, H + 0.01, 0.05), (0.44, 0.02, 0.14), 'lightgrey', bevel=0.006, segs=2, rot=(4, 0, 0))     # keyboard
    box((0.30, H + 0.012, 0.07), (0.06, 0.024, 0.10), 'lightgrey', bevel=0.012, segs=2)               # mouse
    lathe([(0.0, 0.0), (0.04, 0.0), (0.042, 0.10), (0.0, 0.10)], 10, 'white', 'teal', c=(-0.45, H, 0.10))   # mug
    box((-0.52, H + 0.04, -0.15), (0.26, 0.08, 0.33), 'black', bevel=0.004)                            # paper tray
    box((-0.52, H + 0.075, -0.15), (0.21, 0.012, 0.30), 'white')


def brochure_rack():
    """a floor brochure stand: a weighted base, a back panel, eight angled pockets in two columns with leaflets in
    colours, a header. 0.52 x 0.42 x 1.55, faces +Z"""
    box((0, 0.012, 0.0), (0.52, 0.024, 0.42), 'black', bevel=0.006)
    for sx in (-1, 1):
        cyl((sx * 0.22, 0.02, -0.08), (sx * 0.22, 1.50, -0.12), 0.012, 0.012, 8, 'metal')
    box((0, 0.88, -0.11), (0.44, 1.30, 0.012), 'lightgrey', bevel=0.003)
    box((0, 1.49, -0.10), (0.48, 0.12, 0.03), 'blue_sw', 'none', bevel=0.008, segs=2)
    cols = ['red', 'mustard', 'teal', 'navy', 'sage', 'oxblood', 'cream', 'brandblue']
    k = 0
    for r in range(4):
        y = 0.38 + r * 0.27
        for sx in (-1, 1):
            x = sx * 0.11
            box((x, y, -0.06), (0.20, 0.012, 0.08), 'plastic', rot=(30, 0, 0))
            box((x, y + 0.06, -0.035), (0.20, 0.14, 0.004), 'plastic', rot=(-12, 0, 0))
            sw_ = {'red': 'red_sw', 'navy': 'navy_sw', 'oxblood': 'oxblood_sw', 'mustard': 'mustard_sw', 'brandblue': 'blue_sw'}.get(cols[k % len(cols)])
            box((x, y + 0.09, -0.06), (0.17, 0.20, 0.012), sw_ or 'grey', 'none' if sw_ else cols[k % len(cols)], rot=(-14, 0, 0)); k += 1


def display_table():
    """a wood display table with a lower shelf: on top stacks of folded goods and books, below baskets.
    1.36 x 0.771 x 0.94"""
    W, D, H = 1.36, 0.771, 0.78
    box((0, H - 0.02, 0), (W, 0.04, D), 'wood', 'none', bevel=0.012, segs=2)
    box((0, 0.20, 0), (W - 0.12, 0.025, D - 0.12), 'wood', 'none', bevel=0.004)
    for sx in (-1, 1):
        for sz in (-1, 1):
            box((sx * (W / 2 - 0.05), (H - 0.04) / 2, sz * (D / 2 - 0.05)), (0.05, H - 0.04, 0.05), 'walnut_sw', 'none', bevel=0.006)
        box((sx * (W / 2 - 0.05), H - 0.08, 0), (0.03, 0.07, D - 0.1), 'walnut_sw', 'none')
    for sz in (-1, 1):
        box((0, H - 0.08, sz * (D / 2 - 0.05)), (W - 0.1, 0.07, 0.03), 'walnut_sw', 'none')
    import random
    rng = random.Random(3)
    for i, (x, z) in enumerate(((-0.45, -0.17), (-0.15, -0.17), (0.15, -0.17), (0.45, -0.17), (-0.45, 0.17), (-0.15, 0.17), (0.15, 0.17), (0.45, 0.17))):
        n = rng.randint(2, 4)
        col = rng.choice(['navy', 'oxblood', 'sage', 'mustard', 'cream', 'teal', 'charcoal'])
        for s in range(n):
            sw_ = {'navy': 'navy_sw', 'oxblood': 'oxblood_sw', 'mustard': 'mustard_sw', 'cream': 'cream_sw', 'charcoal': 'charcoal_sw'}.get(col)
            box((x + rng.uniform(-0.01, 0.01), H + 0.025 * (s + 0.5), z + rng.uniform(-0.01, 0.01)), (0.24, 0.025, 0.26), sw_ or 'grey', 'none' if sw_ else col,
                bevel=0.008 if s == n - 1 else 0.0)
    for x in (-0.36, 0.0, 0.36):
        box((x, 0.29, 0), (0.30, 0.16, 0.40), 'wood', 'mustard', bevel=0.02, segs=1)


PROPS = {  # name: (group, builder, triangle cap)
    'cafe_chair': ('food', cafe_chair, 600), 'side_chair': ('shared', side_chair, 600), 'restaurant_table': ('food', restaurant_table, 1200),
    'cafe_table': ('food', cafe_table, 600), 'booth_bench': ('food', booth_bench, 600), 'waiting_bench': ('shared', waiting_bench, 600),
    'office_chair': ('office', office_chair, 1200), 'potted_plant': ('shared', potted_plant, 600), 'indoor_bin': ('shared', indoor_bin, 300),
    'cash_register': ('shared', cash_register, 600), 'shop_counter': ('shared', shop_counter, 1200), 'bookcase': ('gift', bookcase, 1200),
    'drinks_fridge': ('shared', drinks_fridge, 1200), 'office_desk': ('office', office_desk, 1200), 'brochure_rack': ('shared', brochure_rack, 600),
    'display_table': ('shared', display_table, 1200),
}


# ------------------------------------------------------------------ assembling one prop
def uv_part(me, mat):
    """box-projected UVs at 128 px/m inside a trim tile (scaled down to fit if the part is bigger than the tile), or
    all on one flat swatch, or along a goods strip"""
    (x0, y0, x1, y1), is_trim = region(mat)
    uvl = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]
    co = [v.co.copy() for v in me.vertices]
    if not co:
        return
    mn = Vector((min(c.x for c in co), min(c.y for c in co), min(c.z for c in co)))
    ext = max(max(c.x for c in co) - mn.x, max(c.y for c in co) - mn.y, max(c.z for c in co) - mn.z, 1e-6)
    px_per_m = 128.0 if is_trim else 0.0
    if is_trim and ext * 128.0 > (x1 - x0 - 4):
        px_per_m = (x1 - x0 - 4) / ext
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co - mn
            if mat in GOODS:
                u = (c.x if ax != 0 else c.y) / 1.2; v = (c.z / 0.3)
                px, py = x0 + 2 + (u % 1.0) * (x1 - x0 - 4), y1 - 2 - min(max(v, 0), 1) * (y1 - y0 - 4)
            elif is_trim:
                a, b = [(c.y, c.z), (c.x, c.z), (c.x, c.y)][ax]
                px, py = x0 + 2 + a * px_per_m, y0 + 2 + b * px_per_m
            else:
                px, py = (x0 + x1) / 2 + (c.x - c.y) * 3.0, (y0 + y1) / 2 + c.z * 3.0
                px = min(max(px, x0), x1); py = min(max(py, y0), y1)
            uvl.data[li].uv = (px / 1024.0, 1.0 - py / 1024.0)


def build(name):
    PARTS.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    group, fn, cap = PROPS[name]
    fn()
    objs = []
    for i, (bm, mat, hue, smooth) in enumerate(PARTS):
        me = bpy.data.meshes.new('p%d' % i)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
        bm.to_mesh(me); bm.free()
        uv_part(me, mat)
        hm = max(hue); h = tuple(c / hm for c in hue)
        ca = me.color_attributes.new('Hue', 'FLOAT_COLOR', 'CORNER')
        for d in ca.data:
            d.color = (h[0], h[1], h[2], 1.0)
        ob = bpy.data.objects.new('p%d' % i, me)
        bpy.context.scene.collection.objects.link(ob)
        for p in me.polygons:
            p.use_smooth = smooth
        objs.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = 'prop_%s_near' % name; ob.data.name = ob.name
    me = ob.data
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
    me.set_sharp_from_angle(angle=math.radians(40))
    # ---- AO into the vertex colour (a floor under it, then removed)
    scn = bpy.context.scene
    scn.render.engine = 'CYCLES'; scn.cycles.samples = 64; scn.cycles.device = 'CPU'
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0)); floor = bpy.context.active_object
    mat = bpy.data.materials.new('ao'); mat.use_nodes = True
    me.materials.append(mat); floor.data.materials.append(mat)
    ao = me.color_attributes.new('AO', 'BYTE_COLOR', 'CORNER')
    me.color_attributes.active_color = ao
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    scn.world = bpy.data.worlds.new('w') if scn.world is None else scn.world
    scn.render.bake.target = 'VERTEX_COLORS'
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    bpy.data.objects.remove(floor)
    hueA = me.color_attributes['Hue']
    col = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
    for i in range(len(col.data)):
        a = ao.data[i].color[0] ** 0.8 * 0.85 + 0.15           # keep a little light in the deepest corners
        h = hueA.data[i].color
        col.data[i].color = (h[0] * a, h[1] * a, h[2] * a, 1.0)
    me.color_attributes.remove(me.color_attributes['AO']); me.color_attributes.remove(me.color_attributes['Hue'])
    me.color_attributes.active_color = me.color_attributes['Col']
    me.color_attributes.render_color_index = 0
    me.materials.clear()
    me.materials.append(bpy.data.materials.new('props_i_atlas'))
    tris = len(me.polygons)
    # ---- check the footprint against the old prop's manifest
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    size = (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))         # x, depth (Blender y), height
    out_dir = os.path.join(NEW, group); os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, 'prop_%s_clean_near.glb' % name)
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_texcoords=True,
                              export_normals=True, export_tangents=True, export_materials='EXPORT', export_image_format='NONE',
                              export_vertex_color='ACTIVE')
    old = os.path.join(OLD, group, 'prop_%s_clean_near.glb' % name)
    copy_material(old, path)
    print('TRIS', name, tris, 'cap', cap, 'size w %.3f d %.3f h %.3f' % size)
    return {'group': group, 'file': os.path.relpath(path, REPO), 'tris': tris, 'cap': cap,
            'size_m': [round(size[0], 3), round(size[1], 3), round(size[2], 3)], 'min_y': round(min(zs), 4)}


def copy_material(old, new):
    """give the new glb exactly the old one's material, textures, images and sampler (page I by relative uri)"""
    def read(p):
        d = open(p, 'rb').read()
        L = struct.unpack('<I', d[12:16])[0]
        J = json.loads(d[20:20 + L]); rest = d[20 + L:]
        return J, rest
    Jo, _ = read(old)
    Jn, rest = read(new)
    for k in ('materials', 'textures', 'images', 'samplers'):
        Jn[k] = Jo[k]
    for m in Jn['meshes']:
        for p in m['primitives']:
            p['material'] = 0
    js = json.dumps(Jn, separators=(',', ':')).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    body = struct.pack('<II', len(js), 0x4E4F534A) + js + rest
    open(new, 'wb').write(struct.pack('<III', 0x46546C67, 2, 12 + len(body)) + body)


man_path = os.path.join(NEW, 'manifest_indoor_v2.json')
MAN = json.load(open(man_path)) if os.path.exists(man_path) else {}
for name in (ONLY or list(PROPS)):
    MAN[name] = build(name)
json.dump(MAN, open(man_path, 'w'), indent=1)
print('DONE', len(MAN))
