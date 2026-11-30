"""Orla and Zib's ship: the hull in three tiers (near / mid / far), the beam cone, the water curtain that runs off the
hull when it rises out of the bay, and the interior set (a round room with a glass floor, a console, three seats).
One 1024 atlas for hull and interior (ship_atlas.png, paint_ship.py), its alpha = where it glows.
  blender -b --python tools/story/blender/ship_build.py -- <out dir>
Hull: 14.2 m across, 4.4 m tall, origin in the middle of the hull at the rim's height band (y = 0 about 0.8 m under
the rim), front +Z. Interior: origin on the floor in the middle of the room, the console at +Z."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meshkit import M
from blender_util import clean_scene, object_from, export_glb, tri_count, set_vertex_alpha
from ship_shape import SHIP_BOX

OUT = sys.argv[sys.argv.index('--') + 1]
os.makedirs(OUT, exist_ok=True)
clean_scene()


def bx(name, u, v):
    x0, y0, x1, y1 = SHIP_BOX[name]
    return x0 + 1 + u * (x1 - x0 - 2), y0 + 1 + v * (y1 - y0 - 2)


PROFILE = [  # (radius, height, region of the band that STARTS here)
    (0.0, 3.55, 'dome'), (0.9, 3.50, 'dome'), (1.7, 3.30, 'dome'), (2.3, 2.95, 'dome'), (2.55, 2.75, 'hull'),
    (3.2, 2.55, 'hull'), (4.6, 2.15, 'hull'), (5.9, 1.60, 'hull'), (6.75, 1.05, 'rim'), (7.05, 0.80, 'rim'),
    (7.12, 0.50, 'rim'), (7.0, 0.25, 'under'), (6.0, -0.05, 'under'), (4.4, -0.35, 'under'), (2.6, -0.52, 'under'),
    (1.5, -0.58, 'under'), (1.35, -0.72, 'under'), (0.8, -0.78, 'under'), (0.0, -0.80, None)]
SECTORS = {'dome': 4, 'hull': 8, 'rim': 12, 'under': 8}


def revolve(m, prof, segs, keep=None, inward=False, uvmap=None):
    """Revolve a (r, y, region) profile; UVs: u restarts every sector of the region, v runs 0->1 along each region."""
    if keep:
        prof = [p for i, p in enumerate(prof) if i in keep]
    # v per point within its region (arc length)
    vs = []
    i = 0
    while i < len(prof) - 1:
        reg = prof[i][2]
        j = i
        while j < len(prof) - 1 and prof[j][2] == reg:
            j += 1
        L = [0.0]
        for k in range(i, j):
            L.append(L[-1] + math.dist(prof[k][:2], prof[k + 1][:2]))
        for k in range(i, j):
            vs.append((reg, L[k - i] / L[-1], L[k - i + 1] / L[-1]))
        i = j
    rows = []
    for (r, y, _) in prof:
        rows.append([m.vert((math.sin(2 * math.pi * j / segs) * r, y, math.cos(2 * math.pi * j / segs) * r), {}) for j in range(segs)])
    for k in range(len(prof) - 1):
        reg, v0, v1 = vs[k]
        ns = SECTORS.get(reg, 8)
        per = max(1, segs // ns)
        for j in range(segs):
            j1 = (j + 1) % segs
            u0, u1 = (j % per) / per, (j % per + 1) / per
            q = [rows[k][j], rows[k + 1][j], rows[k + 1][j1], rows[k][j1]]
            uv = [bx(reg, u0, v0), bx(reg, u0, v1), bx(reg, u1, v1), bx(reg, u1, v0)]
            if inward:
                q, uv = q[::-1], uv[::-1]
            if prof[k][0] < 1e-6:          # a pole: one triangle
                m.tri([q[0], q[1], q[2]][::1] if not inward else [q[0], q[1], q[2]], uv[:3])
            elif prof[k + 1][0] < 1e-6:
                m.tri([q[0], q[1], q[3]], [uv[0], uv[1], uv[3]])
            else:
                m.quad(q, uv)


def box(m, c, size, region, yaw=0.0):
    x, y, z = c; a, b, d = size[0] / 2, size[1] / 2, size[2] / 2
    cs, sn = math.cos(yaw), math.sin(yaw)
    def T(p):
        return (x + p[0] * cs + p[2] * sn, y + p[1], z - p[0] * sn + p[2] * cs)
    P = [T(p) for p in ((-a, -b, -d), (a, -b, -d), (a, b, -d), (-a, b, -d), (-a, -b, d), (a, -b, d), (a, b, d), (-a, b, d))]
    I = [m.vert(p, {}) for p in P]
    for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5), (3, 7, 6, 2), (0, 1, 5, 4)):
        m.quad([I[i] for i in q], [bx(region, 0, 0), bx(region, 0, 1), bx(region, 1, 1), bx(region, 1, 0)])


# ------------------------------------------------------------------ hull, three tiers
def hull(segs, keep, pods=True):
    m = M(1024)
    revolve(m, PROFILE, segs, keep)
    if pods:      # three landing pods tucked under the hull (retracted)
        for k in range(3):
            a = 2 * math.pi * k / 3 + math.pi / 3
            box(m, (math.sin(a) * 4.0, -0.45, math.cos(a) * 4.0), (0.8, 0.35, 1.1), 'trim', yaw=a)
    return m


tiers = {'near': hull(48, None), 'mid': hull(24, [0, 2, 4, 6, 8, 10, 11, 13, 15, 17, 18]), 'far': hull(12, [0, 3, 4, 8, 10, 11, 14, 18], pods=False)}
objs = {}
for t, m in tiers.items():
    objs[t] = object_from('ship_hull_' + t, m, None, 'ship', smooth=True)
    print('TRIS hull', t, tri_count(objs[t]))
    export_glb(os.path.join(OUT, 'ship_hull_%s.glb' % t), [objs[t]], False)

# ------------------------------------------------------------------ beam (unit length: scale it to the ground)
bm = M(256)
S = 24
top = [bm.vert((math.sin(2 * math.pi * j / S) * 1.05, 0.0, math.cos(2 * math.pi * j / S) * 1.05), {}) for j in range(S)]
bot = [bm.vert((math.sin(2 * math.pi * j / S) * 4.2, -1.0, math.cos(2 * math.pi * j / S) * 4.2), {}) for j in range(S)]
for j in range(S):
    j1 = (j + 1) % S
    u0, u1 = j / S * 255, (j + 1) / S * 255
    bm.quad([top[j], bot[j], bot[j1], top[j1]], [(u0, 0), (u0, 255), (u1, 255), (u1, 0)])
beam = object_from('ship_beam', bm, None, 'ship_beam', smooth=True)
print('TRIS beam', tri_count(beam))
export_glb(os.path.join(OUT, 'ship_beam.glb'), [beam], False)

# ------------------------------------------------------------------ water curtain off the rim (rising out of the bay)
wm = M(256)
S = 32
rows = []
for r, y in ((7.06, 0.45), (6.95, -1.2), (6.85, -3.2)):
    rows.append([wm.vert((math.sin(2 * math.pi * j / S) * r, y, math.cos(2 * math.pi * j / S) * r), {}) for j in range(S)])
for k in range(2):
    for j in range(S):
        j1 = (j + 1) % S
        u0, u1 = 2 + (j % 4) / 4 * 122, 2 + (j % 4 + 1) / 4 * 122
        v0, v1 = k * 128, (k + 1) * 128
        wm.quad([rows[k][j], rows[k + 1][j], rows[k + 1][j1], rows[k][j1]], [(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
water = object_from('ship_water', wm, None, 'ship_water', smooth=True)
set_vertex_alpha(water, lambda p: 0.9 if p[1] > 0.0 else (0.55 if p[1] > -2.0 else 0.0))
print('TRIS water', tri_count(water))
export_glb(os.path.join(OUT, 'ship_water.glb'), [water], False)

# ------------------------------------------------------------------ interior
R, H = 4.0, 3.0
im = M(1024)
WS = 32
# walls (facing in): rows at these heights; v from the top (0) to the floor (1)
wall_rows = []
for y in (0.0, 0.55, 2.45, 2.85, 3.0):
    wall_rows.append([im.vert((math.sin(2 * math.pi * j / WS) * R, y, math.cos(2 * math.pi * j / WS) * R), {}) for j in range(WS)])
ys = (0.0, 0.55, 2.45, 2.85, 3.0)
for k in range(4):
    for j in range(WS):
        j1 = (j + 1) % WS
        u0, u1 = (j % 4) / 4, (j % 4 + 1) / 4
        v0, v1 = 1 - ys[k] / H, 1 - ys[k + 1] / H
        im.quad([wall_rows[k][j], wall_rows[k + 1][j], wall_rows[k + 1][j1], wall_rows[k][j1]],
                [bx('wall', u0, v0), bx('wall', u0, v1), bx('wall', u1, v1), bx('wall', u1, v0)])
# ceiling: a low dome over the room (facing down)
cprof = [(R, 3.0), (3.0, 3.35), (1.6, 3.6), (0.0, 3.7)]
crow = []
for r, y in cprof:
    crow.append([im.vert((math.sin(2 * math.pi * j / WS) * r, y, math.cos(2 * math.pi * j / WS) * r), {}) for j in range(WS)])
cuv = lambda x, z: bx('ceil', x / (2 * R) + 0.5, z / (2 * R) + 0.5)
for k in range(3):
    for j in range(WS):
        j1 = (j + 1) % WS
        q = [crow[k][j], crow[k + 1][j], crow[k + 1][j1], crow[k][j1]]
        uv = [cuv(im.v[i][0], im.v[i][2]) for i in q]
        if k == 2:
            im.tri([q[0], q[1], q[3]], [uv[0], uv[1], uv[3]])
        else:
            im.quad(q, uv)
# floor ring round the glass (facing up), and the glass's raised frame ring
GR = 1.3
fuv = lambda x, z: bx('floor', x / (2 * R) + 0.5, z / (2 * R) + 0.5)
frows = []
for r, y in ((GR + 0.18, 0.0), (2.6, 0.0), (R, 0.0)):
    frows.append([im.vert((math.sin(2 * math.pi * j / WS) * r, y, math.cos(2 * math.pi * j / WS) * r), {}) for j in range(WS)])
for k in range(2):
    for j in range(WS):
        j1 = (j + 1) % WS
        q = [frows[k][j], frows[k + 1][j], frows[k + 1][j1], frows[k][j1]]
        im.quad(q, [fuv(im.v[i][0], im.v[i][2]) for i in q])
ring = []
for r, y in ((GR, 0.0), (GR, 0.03), (GR + 0.18, 0.03), (GR + 0.18, 0.0)):
    ring.append([im.vert((math.sin(2 * math.pi * j / WS) * r, y, math.cos(2 * math.pi * j / WS) * r), {}) for j in range(WS)])
for k in range(3):
    for j in range(WS):
        j1 = (j + 1) % WS
        im.quad([ring[k][j], ring[k + 1][j], ring[k + 1][j1], ring[k][j1]], [bx('frame', 0, 0), bx('frame', 0, 1), bx('frame', 1, 1), bx('frame', 1, 0)])
# the light strip round the top of the wall (glows), 3 cm in from the wall
for j in range(WS):
    j1 = (j + 1) % WS
    a0, a1 = 2 * math.pi * j / WS, 2 * math.pi * j1 / WS
    r = R - 0.03
    q = [im.vert((math.sin(a0) * r, 2.62, math.cos(a0) * r), {}), im.vert((math.sin(a0) * r, 2.70, math.cos(a0) * r), {}),
         im.vert((math.sin(a1) * r, 2.70, math.cos(a1) * r), {}), im.vert((math.sin(a1) * r, 2.62, math.cos(a1) * r), {})]
    im.quad(q, [bx('strip', 0, 1), bx('strip', 0, 0), bx('strip', 1, 0), bx('strip', 1, 1)])
# ribs between the wall panels (8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    box(im, (math.sin(a) * (R - 0.07), 1.5, math.cos(a) * (R - 0.07)), (0.16, 3.0, 0.14), 'trim', yaw=a)
# portholes (4): a sky disc in a frame, on the sides
for a_deg in (55, 125, 235, 305):
    a = math.radians(a_deg)
    cx, cz = math.sin(a) * (R - 0.035), math.cos(a) * (R - 0.035)
    tx, tz = math.cos(a), -math.sin(a)          # along the wall
    c = im.vert((cx, 1.65, cz), {})
    K = 14
    rim_in, rim_out = [], []
    for k in range(K):
        t = 2 * math.pi * k / K
        dx, dy = math.cos(t), math.sin(t)
        rim_in.append(im.vert((cx + tx * dx * 0.42, 1.65 + dy * 0.42, cz + tz * dx * 0.42), {}))
        rim_out.append(im.vert((cx + tx * dx * 0.55 - math.sin(a) * 0.04, 1.65 + dy * 0.55, cz + tz * dx * 0.55 - math.cos(a) * 0.04), {}))
    for k in range(K):
        k1 = (k + 1) % K
        t0, t1 = 2 * math.pi * k / K, 2 * math.pi * k1 / K
        im.tri([c, rim_in[k1], rim_in[k]], [bx('port', 0.5, 0.5), bx('port', 0.5 + 0.5 * math.cos(t1), 0.5 - 0.5 * math.sin(t1)),
                                            bx('port', 0.5 + 0.5 * math.cos(t0), 0.5 - 0.5 * math.sin(t0))])
        im.quad([rim_in[k], rim_in[k1], rim_out[k1], rim_out[k]], [bx('frame', 0, 0), bx('frame', 1, 0), bx('frame', 1, 1), bx('frame', 0, 1)])
# the door at the back (-Z): a frame and a closed sliding panel
box(im, (0, 1.12, -R + 0.08), (1.3, 2.24, 0.06), 'console')
box(im, (-0.72, 1.18, -R + 0.1), (0.14, 2.36, 0.16), 'trim'); box(im, (0.72, 1.18, -R + 0.1), (0.14, 2.36, 0.16), 'trim')
box(im, (0, 2.36, -R + 0.1), (1.58, 0.14, 0.16), 'trim')
box(im, (0.45, 1.2, -R + 0.115), (0.12, 0.12, 0.02), 'strip')          # the door's button glows
# the console: an arc desk at the front, screens on its sloping top
A0, A1, NS = -38, 38, 10
ci, co, top_i, top_o, hgt = 2.45, 3.15, 0.92, 1.05, 0.0
cols = []
for k in range(NS + 1):
    a = math.radians(A0 + (A1 - A0) * k / NS)
    s_, c_ = math.sin(a), math.cos(a)
    cols.append([im.vert((s_ * ci, 0.0, c_ * ci), {}), im.vert((s_ * ci, top_i, c_ * ci), {}), im.vert((s_ * co, top_o, c_ * co), {}),
                 im.vert((s_ * co, 0.0, c_ * co), {})])
for k in range(NS):
    a, b = cols[k], cols[k + 1]
    u0, u1 = k / NS, (k + 1) / NS
    im.quad([a[0], a[1], b[1], b[0]], [bx('console', u0, 1), bx('console', u0, 0), bx('console', u1, 0), bx('console', u1, 1)])   # inner face
    im.quad([a[1], a[2], b[2], b[1]], [bx('screen', u0, 1), bx('screen', u0, 0), bx('screen', u1, 0), bx('screen', u1, 1)])      # the screens
    im.quad([a[2], a[3], b[3], b[2]], [bx('console', u0, 0), bx('console', u0, 1), bx('console', u1, 1), bx('console', u1, 0)])  # outer face
for e, flip in ((cols[0], True), (cols[-1], False)):
    q = [e[0], e[3], e[2], e[1]] if flip else [e[0], e[1], e[2], e[3]]
    im.quad(q, [bx('console', 0, 1), bx('console', 1, 1), bx('console', 1, 0), bx('console', 0, 0)])
# a little stand on the console for Zib's notebook, and two control sticks
box(im, (0.35, 0.99, 2.75), (0.28, 0.03, 0.2), 'dark', yaw=-0.12)
for sx in (-0.35, 0.0):
    box(im, (sx, 1.07, 2.62), (0.04, 0.16, 0.04), 'trim')
    box(im, (sx, 1.16, 2.62), (0.07, 0.05, 0.07), 'strip')


def seat(m, x, z, s):
    """an alien seat (pedestal, shell, padded cushion and back), facing +Z, scaled by s (Zib 0.72, human 1.0, Orla 1.3)"""
    K = 8
    base = [m.vert((x + math.sin(2 * math.pi * k / K) * 0.22 * s, 0.0, z + math.cos(2 * math.pi * k / K) * 0.22 * s), {}) for k in range(K)]
    neck = [m.vert((x + math.sin(2 * math.pi * k / K) * 0.07 * s, 0.38 * s, z + math.cos(2 * math.pi * k / K) * 0.07 * s), {}) for k in range(K)]
    for k in range(K):
        k1 = (k + 1) % K
        m.quad([base[k], neck[k], neck[k1], base[k1]], [bx('trim', 0, 1), bx('trim', 0, 0), bx('trim', 1, 0), bx('trim', 1, 1)])
    box(m, (x, 0.44 * s, z + 0.02 * s), (0.56 * s, 0.10 * s, 0.52 * s), 'console')          # shell
    box(m, (x, 0.52 * s, z + 0.03 * s), (0.50 * s, 0.07 * s, 0.46 * s), 'seat')             # cushion
    box(m, (x, 0.88 * s, z - 0.25 * s), (0.52 * s, 0.70 * s, 0.10 * s), 'console')          # back shell
    box(m, (x, 0.90 * s, z - 0.19 * s), (0.44 * s, 0.58 * s, 0.05 * s), 'seat')             # back cushion
    for sx in (-1, 1):
        box(m, (x + sx * 0.29 * s, 0.62 * s, z + 0.02 * s), (0.06 * s, 0.08 * s, 0.44 * s), 'trim')   # arms


for (sx, sz, s) in ((-1.15, -2.05, 1.3), (0.0, -2.25, 1.0), (1.05, -2.05, 0.72)):      # Orla, the guest, Zib
    seat(im, sx, sz, s)
room = object_from('ship_interior', im, None, 'ship', smooth=False)
# the glass floor (its own material: the far world under it)
gm = M(512)
K = 32
c = gm.vert((0, 0.004, 0), {})
rim = [gm.vert((math.sin(2 * math.pi * k / K) * GR, 0.004, math.cos(2 * math.pi * k / K) * GR), {}) for k in range(K)]
for k in range(K):
    k1 = (k + 1) % K
    gm.tri([c, rim[k], rim[k1]], [(256, 256), (256 + math.sin(2 * math.pi * k / K) * 255, 256 + math.cos(2 * math.pi * k / K) * 255),
                                 (256 + math.sin(2 * math.pi * k1 / K) * 255, 256 + math.cos(2 * math.pi * k1 / K) * 255)])
glassf = object_from('ship_glass_floor', gm, None, 'ship_glass_floor', smooth=False)
print('TRIS interior', tri_count(room), 'glass floor', tri_count(glassf))
export_glb(os.path.join(OUT, 'ship_interior.glb'), [room, glassf], False)
if os.environ.get('BLEND_OUT'):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['BLEND_OUT'])
