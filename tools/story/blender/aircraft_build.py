"""Zeppelins with ads (Starducks, Burger Kong) and a Navy fighter jet, each in three tiers, on one 1024 atlas and one
material (aircraft_atlas.png; the ship's shader: glow from the atlas alpha).
  blender -b --python tools/story/blender/aircraft_build.py -- <out dir>
Zeppelin: 70 m long, 16.4 m across, origin in the middle of the envelope, nose +Z; the ads are panels 8 cm off both
sides (readable from either side). Jet: 17 m long, 12 m span, origin on the fuselage's middle, nose +Z, gear up."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meshkit import M
from prims import lathe, box, cyl, sphere, uvb
from aircraft_shape import BOX
from blender_util import clean_scene, object_from, export_glb, tri_count

OUT = sys.argv[sys.argv.index('--') + 1]
os.makedirs(OUT, exist_ok=True)
clean_scene()
PX = 1024


def B(name):
    return BOX[name]


# ------------------------------------------------------------------ zeppelin
ENV = [(35.0, 0.0), (34.2, 3.2), (32.5, 5.4), (29.0, 7.2), (24.0, 8.0), (15.0, 8.2), (5.0, 8.2), (-5.0, 7.8), (-15.0, 6.8),
       (-24.0, 5.0), (-30.0, 3.2), (-33.5, 1.6), (-35.0, 0.0)]


def env_r(z):
    for (z0, r0), (z1, r1) in zip(ENV, ENV[1:]):
        if z1 <= z <= z0:
            t = (z0 - z) / (z0 - z1)
            return r0 + (r1 - r0) * t
    return 0.0


def _orient(m, k, want):
    a, b, c = (m.v[i] for i in m.f[k])
    n = ((b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]), (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]),
         (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
    if n[0] * want[0] + n[1] * want[1] + n[2] * want[2] < 0:
        f = m.f[k]; m.f[k] = (f[0], f[2], f[1])
        u = m.uv[k]; m.uv[k] = [u[0], u[2], u[1]]


def slab(m, pts2d, frame, thick, sw):
    """a fin / wing: a convex 2D outline (a = along, b = out) placed by frame(a, b, t) -> 3D (t = across the
    thickness); the two faces and the edge are each turned to face out. thick at the root (b = 0), a third at the tip."""
    bmax = max(b for a, b in pts2d) or 1.0
    th = lambda b: thick * (1 - 0.66 * b / bmax)
    S = [m.vert(frame(a, b, +th(b)), {}) for a, b in pts2d]
    T = [m.vert(frame(a, b, -th(b)), {}) for a, b in pts2d]
    n = len(pts2d)
    amin, amax = min(a for a, _ in pts2d), max(a for a, _ in pts2d)
    uv = [uvb(sw, (a - amin) / (amax - amin + 1e-9), 1 - b / bmax) for a, b in pts2d]
    ca = sum(a for a, _ in pts2d) / n; cb = sum(b for _, b in pts2d) / n
    def d3(a0, b0, a1, b1, t0=0.0, t1=0.0):
        p, q = frame(a0, b0, t0), frame(a1, b1, t1)
        return tuple(q[i] - p[i] for i in range(3))
    for i in range(1, n - 1):
        m.tri([S[0], S[i], S[i + 1]], [uv[0], uv[i], uv[i + 1]]); _orient(m, len(m.f) - 1, d3(ca, cb, ca, cb, 0, 1))
        m.tri([T[0], T[i + 1], T[i]], [uv[0], uv[i + 1], uv[i]]); _orient(m, len(m.f) - 1, d3(ca, cb, ca, cb, 0, -1))
    for i in range(n):
        j = (i + 1) % n
        (a0, b0), (a1, b1) = pts2d[i], pts2d[j]
        am, bm = (a0 + a1) / 2, (b0 + b1) / 2
        m.quad([S[i], T[i], T[j], S[j]], [uv[i], uv[i], uv[j], uv[j]])
        for k in (len(m.f) - 2, len(m.f) - 1):
            _orient(m, k, d3(ca, cb, am + (am - ca) * 0.01, bm + (bm - cb) * 0.01))


def fix_winding(m, start, outward):
    """make every triangle added since `start` face along outward(p) (a function of the triangle's centre)"""
    for k in range(start, len(m.f)):
        a, b, c = (m.v[i] for i in m.f[k])
        n = ((b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]), (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]),
             (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
        ctr = tuple((a[i] + b[i] + c[i]) / 3 for i in range(3))
        o = outward(ctr)
        if n[0] * o[0] + n[1] * o[1] + n[2] * o[2] < 0:
            f = m.f[k]; m.f[k] = (f[0], f[2], f[1])
            u = m.uv[k]; m.uv[k] = [u[0], u[2], u[1]]


def zeppelin(ad, segs, ad_cols, ad_rows, detail):
    m = M(PX)
    prof = [(r, 35.0 - z) for z, r in ENV]
    lathe(m, (0, 0, 35.0), (0, 0, -1), prof, segs, B('hull'))
    # the ads: a curved panel on each side, 8 cm off the envelope, from z = -13 to 21, +-30 degrees round the side
    z0, z1, a0, a1 = -13.0, 21.0, -30.0, 30.0
    for side in (1, -1):
        st = len(m.f)
        grid = []
        for i in range(ad_cols + 1):
            z = z1 - (z1 - z0) * i / ad_cols                 # i = 0 at the nose end
            row = []
            for j in range(ad_rows + 1):
                ang = math.radians(a1 - (a1 - a0) * j / ad_rows)   # j = 0 at the top
                r = (env_r(z) + 0.08) / math.cos(math.radians((a1 - a0) / ad_rows / 2))     # chord middles on the skin
                row.append(m.vert((side * r * math.cos(ang), r * math.sin(ang), z), {}))
            grid.append(row)
        x0, y0, x1, y1 = B(ad)
        for i in range(ad_cols):
            for j in range(ad_rows):
                # +X side: read from the nose end to the tail (left to right); -X side: from the tail to the nose
                u0, u1 = (i / ad_cols, (i + 1) / ad_cols) if side > 0 else (1 - i / ad_cols, 1 - (i + 1) / ad_cols)
                v0, v1 = j / ad_rows, (j + 1) / ad_rows
                q = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
                m.quad(q, [(x0 + 2 + u0 * (x1 - x0 - 4), y0 + 2 + v0 * (y1 - y0 - 4)), (x0 + 2 + u1 * (x1 - x0 - 4), y0 + 2 + v0 * (y1 - y0 - 4)),
                           (x0 + 2 + u1 * (x1 - x0 - 4), y0 + 2 + v1 * (y1 - y0 - 4)), (x0 + 2 + u0 * (x1 - x0 - 4), y0 + 2 + v1 * (y1 - y0 - 4))])
        fix_winding(m, st, lambda p: (p[0], p[1], 0.0))
    # four tail fins (+): along the hull from z = -33 to -21, 7 m out, swept back
    outline = [(-21.0, 0.0), (-26.5, 6.8), (-31.5, 7.2), (-33.6, 0.0)]
    for k in range(4):
        ang = math.pi / 2 * k
        ca, sa = math.cos(ang), math.sin(ang)
        def frame(a, b, t, ca=ca, sa=sa):
            r = env_r(a) * 0.92 + b
            return (r * sa + t * ca, r * ca - t * sa, a)
        slab(m, outline, frame, 0.18 if detail else 0.12, B('fin'))
    # the gondola under the front, two engine pods, nav lights
    if detail >= 1:
        box(m, (0, -8.6, 10.5), (3.0, 2.2, 11.0), B('gondola'))
        box(m, (0, -7.6, 10.5), (2.2, 0.8, 9.0), B('white'))
        if detail >= 2:
            for sx in (-1, 1):
                cyl(m, (sx * 2.6, -8.9, 8.6), (sx * 2.6, -8.9, 5.6), 0.55, 0.40, 10, B('engine'))
                box(m, (sx * 2.0, -8.9, 7.3), (1.0, 0.18, 0.6), B('engine'))
                for a in (0, 120, 240):
                    t = math.radians(a)
                    box(m, (sx * 2.6 + math.cos(t) * 0.55, -8.9 + math.sin(t) * 0.55, 5.45), (1.1, 0.12, 0.05), B('dark'))
        box(m, (7.2, 0.0, -31.5), (0.25, 0.25, 0.25), B('nav_red'))
        box(m, (-7.2, 0.0, -31.5), (0.25, 0.25, 0.25), B('nav_green'))
        box(m, (0.0, 7.4, -31.5), (0.25, 0.25, 0.25), B('nav_white'))
    return m


# ------------------------------------------------------------------ fighter jet (an original twin-tail design)
FUS = [(8.6, 0.0), (7.9, 0.28), (6.6, 0.62), (4.8, 0.90), (2.8, 1.04), (0.0, 1.10), (-3.0, 1.12), (-6.0, 1.00), (-7.8, 0.88)]


def jet(segs, detail):
    m = M(PX)
    prof = [(r, 8.6 - z) for z, r in FUS]
    rows = lathe(m, (0, 0, 8.6), (0, 0, -1), prof, segs, B('jet_skin'), cap1=True)
    for row in rows:                                   # a flatter, wider body
        for i in row:
            x, y, z = m.v[i]
            m.v[i] = (x * 1.08, y * (0.80 if y < 0 else 0.92), z)
    # canopy
    sphere(m, (0, 0.62, 4.2), 1.0, 10 if detail else 6, 6 if detail else 4, B('canopy'), squash=(0.48, 0.42, 1.75))
    # intakes
    for sx in (-1, 1):
        box(m, (sx * 1.32, -0.18, 2.4), (0.62, 0.86, 3.6), B('jet_skin'), faces_uv={'+z': B('dark')})
    # wings, tailplanes (slabs, horizontal), tails (canted)
    def hframe(sx):
        return lambda a, b, t: (sx * (1.0 + b), -0.12 + t, a)
    for sx in (-1, 1):
        slab(m, [(1.8, 0.0), (-3.1, 5.2), (-4.6, 5.2), (-5.6, 0.0)], hframe(sx), 0.11, B('jet_skin'))
        slab(m, [(-5.8, 0.0), (-7.7, 2.5), (-8.6, 2.5), (-8.4, 0.0)], hframe(sx), 0.07, B('jet_skin'))
        cant = math.radians(20)
        def vframe(a, b, t, sx=sx):
            return (sx * (0.85 + b * math.sin(cant)) + t * math.cos(cant), 0.75 + b * math.cos(cant) - sx * t * math.sin(cant), a)
        slab(m, [(-4.4, 0.0), (-6.7, 2.9), (-7.9, 2.9), (-7.9, 0.0)], vframe, 0.09, B('jet_skin'))
        # nozzles with the burner glow inside
        cyl(m, (sx * 0.56, -0.05, -7.2), (sx * 0.56, -0.05, -8.4), 0.52, 0.47, segs, B('engine'), caps=False)
        st = len(m.f)
        lathe(m, (sx * 0.56, -0.05, -8.05), (0, 0, -1), [(0.0, 0.0), (0.45, 0.0)], segs, B('nozzle_glow'))
        fix_winding(m, st, lambda p: (0, 0, -1))
    if detail >= 1:                                    # markings: NAVY on both sides, 100 on the outside of both tails
        for sx in (-1, 1):
            st = len(m.f)
            x0, y0, x1, y1 = B('decal_navy')
            zz = (-1.6, -4.4)
            q = [m.vert((sx * 1.25, 0.35, zz[0]), {}), m.vert((sx * 1.25, 0.35, zz[1]), {}), m.vert((sx * 1.25, -0.30, zz[1]), {}), m.vert((sx * 1.25, -0.30, zz[0]), {})]
            uu = (0, 1) if sx > 0 else (1, 0)
            m.quad(q, [(x0 + uu[0] * (x1 - x0), y0), (x0 + uu[1] * (x1 - x0), y0), (x0 + uu[1] * (x1 - x0), y1), (x0 + uu[0] * (x1 - x0), y1)])
            fix_winding(m, st, lambda p, sx=sx: (sx, 0, 0))
    return m


for nm, fn in (('zeppelin_starducks', lambda d: zeppelin('ad_starducks', *d)), ('zeppelin_burgerkong', lambda d: zeppelin('ad_burgerkong', *d))):
    for tier, args in (('near', (32, 12, 4, 2)), ('mid', (16, 6, 3, 1)), ('far', (8, 3, 2, 0))):
        m = fn(args)
        ob = object_from('%s_%s' % (nm, tier), m, None, 'aircraft', smooth=True)
        print('TRIS', nm, tier, tri_count(ob))
        export_glb(os.path.join(OUT, '%s_%s.glb' % (nm, tier)), [ob], False)
        bpy.data.objects.remove(ob)
for tier, args in (('near', (16, 1)), ('mid', (10, 1)), ('far', (6, 0))):
    m = jet(*args)
    ob = object_from('jet_navy_' + tier, m, None, 'aircraft', smooth=True)
    print('TRIS jet', tier, tri_count(ob))
    export_glb(os.path.join(OUT, 'jet_navy_%s.glb' % tier), [ob], False)
    bpy.data.objects.remove(ob)

# ------------------------------------------------------------------ the airliner (an original twin-engine narrow-body)
FUS_A = [(19.0, 0.0, 0.0), (18.6, 0.75, -0.25), (17.8, 1.35, -0.12), (16.5, 1.80, -0.04), (14.5, 2.00, 0.0), (10.0, 2.02, 0.0),
         (0.0, 2.02, 0.0), (-8.0, 2.02, 0.0), (-11.5, 1.92, 0.12), (-14.0, 1.55, 0.45), (-16.5, 1.05, 0.85), (-18.4, 0.50, 1.15),
         (-19.2, 0.0, 1.25)]          # (z, radius, centre y: the tail sweeps up)


def airliner(segs, keep, detail):
    m = M(PX)
    prof = [p for i, p in enumerate(FUS_A) if keep is None or i in keep]
    x0, y0, x1, y1 = B('airliner')
    L = FUS_A[0][0] - FUS_A[-1][0]
    rows = []
    for z, r, yc in prof:
        rows.append([m.vert((r * math.sin(2 * math.pi * j / segs), yc + r * math.cos(2 * math.pi * j / segs), z), {}) for j in range(segs)])
    st = len(m.f)
    for k in range(len(prof) - 1):
        for j in range(segs):
            j1 = (j + 1) % segs
            th = 2 * math.pi * (j + 0.5) / segs
            plus = th < math.pi                                       # the +X side reads nose -> tail, the -X side tail -> nose
            def UV(zz, jj):
                t = 2 * math.pi * jj / segs
                if plus:
                    u = (FUS_A[0][0] - zz) / L; v = min(t, math.pi) / math.pi
                else:
                    u = (zz - FUS_A[-1][0]) / L
                    v = 0.0 if jj % segs == 0 else (2 * math.pi - t) / math.pi      # 0 at the top, 1 at the belly
                return (x0 + 2 + u * (x1 - x0 - 4), y0 + 2 + min(max(v, 0.0), 1.0) * (y1 - y0 - 4))
            za, zb = prof[k][0], prof[k + 1][0]
            m.quad([rows[k][j], rows[k][j1], rows[k + 1][j1], rows[k + 1][j]], [UV(za, j), UV(za, j1), UV(zb, j1), UV(zb, j)])
    yc_of = lambda z: min(prof, key=lambda p: abs(p[0] - z))[2]
    fix_winding(m, st, lambda p: (p[0], p[1] - yc_of(p[2]), p[2] * 0.02))
    dih = math.tan(math.radians(6))
    for sx in (-1, 1):
        slab(m, [(3.0, 0.0), (-7.2, 16.5), (-9.0, 16.5), (-3.6, 0.0)], lambda a, b, t, sx=sx: (sx * (1.9 + b), -1.25 + b * dih + t, a), 0.22, B('white'))
        slab(m, [(-13.4, 0.0), (-18.3, 6.2), (-19.5, 6.2), (-16.9, 0.0)], lambda a, b, t, sx=sx: (sx * (0.9 + b), 0.95 + t, a), 0.10, B('white'))
        if detail >= 1:
            slab(m, [(-7.2, 0.0), (-8.5, 2.1), (-9.3, 2.1), (-9.0, 0.0)], lambda a, b, t, sx=sx: (sx * (18.4 + t), -1.25 + 16.5 * dih + b, a), 0.06, B('tail_logo'))
        # an engine under each wing, 6.2 m out
        ex, ey = sx * 8.1, -1.25 + 6.2 * dih - 1.35
        lathe(m, (ex, ey, 4.6), (0, 0, -1), [(0.92, 0.0), (1.05, 0.5), (1.02, 2.6), (0.62, 4.1)], max(8, segs // 2 + 2), B('white'), cap1=True)
        st = len(m.f)
        lathe(m, (ex, ey, 4.55), (0, 0, 1), [(0.0, 0.0), (0.9, 0.0)], max(8, segs // 2 + 2), B('dark'))
        fix_winding(m, st, lambda p: (0, 0, 1))
        box(m, (ex, ey + 1.0, 1.6), (0.35, 0.9, 3.2), B('white'))
        if detail >= 1:
            box(m, (sx * 18.45, -1.25 + 16.5 * dih, -8.3), (0.18, 0.18, 0.3), B('nav_red' if sx > 0 else 'nav_green'))
    slab(m, [(-12.2, 0.0), (-17.6, 0.0), (-20.2, 7.4), (-18.2, 7.4)], lambda a, b, t: (t, 1.55 + b, a), 0.18, B('tail_logo'))
    if detail >= 1:
        box(m, (0, 0.6, -19.15), (0.2, 0.2, 0.2), B('nav_white'))
    return m


for tier, args in (('near', (20, None, 1)), ('mid', (12, [0, 2, 3, 4, 7, 8, 9, 10, 11, 12], 1)), ('far', (8, [0, 2, 4, 7, 9, 11, 12], 0))):
    m = airliner(*args)
    ob = object_from('airliner_' + tier, m, None, 'aircraft', smooth=True)
    print('TRIS airliner', tier, tri_count(ob))
    export_glb(os.path.join(OUT, 'airliner_%s.glb' % tier), [ob], False)
    bpy.data.objects.remove(ob)


# ------------------------------------------------------------------ the afterburner (its own glb: additive, toggled by the game)
# Two nested open cones per nozzle: a long outer flame (UV u 0-0.5) and a short hot core (u 0.5-1); v runs 0 at the
# nozzle to 1 at the tail of the flame. Put it on the jet at the same transform (its origin is the jet's origin).
fm = M(1)
for sx in (-1, 1):
    for (r0, r1, L, u0, u1, segs) in ((0.47, 0.06, 5.8, 0.0, 0.5, 10), (0.30, 0.02, 2.0, 0.5, 1.0, 8)):
        z0 = -8.35
        rows = []
        for k, (r, d) in enumerate(((r0, 0.0), (r0 * 0.78 + r1 * 0.22, L * 0.35), (r1, L))):
            rows.append([fm.vert((sx * 0.56 + math.cos(2 * math.pi * j / segs) * r, -0.05 + math.sin(2 * math.pi * j / segs) * r, z0 - d), {})
                         for j in range(segs)])
        vs = (0.0, 0.35, 1.0)
        for k in range(2):
            for j in range(segs):
                j1 = (j + 1) % segs
                a, b = u0 + (u1 - u0) * j / segs, u0 + (u1 - u0) * (j + 1) / segs
                fm.quad([rows[k][j], rows[k + 1][j], rows[k + 1][j1], rows[k][j1]], [(a, vs[k]), (a, vs[k + 1]), (b, vs[k + 1]), (b, vs[k])])
ob = object_from('jet_afterburner', fm, None, 'afterburner', smooth=True)
print('TRIS afterburner', tri_count(ob))
export_glb(os.path.join(OUT, 'jet_afterburner.glb'), [ob], False)
