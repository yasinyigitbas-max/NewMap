"""Builds the shark: body + fins + jaw with teeth (one material), the wake (water foam, one transparent material, stays
at the water line in the fin clips and sinks with the shark otherwise), an 11-bone rig and the clips. Also a far fin
(static, a few triangles) for a fin seen from far away, and the splash for the lunge.
  blender -b --python tools/story/blender/shark_build.py -- <out dir>
The sea is the game's opaque plane at y = 0 (tools/city/look/sea.gdshader, drawn after the city): whatever is under
y = 0 is hidden by it, so the shark is only seen where it breaks the surface. Put the shark node ON the water
surface: in the fin clips the body is 0.55 m down and only the fin (and the wake) is above y = 0."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shark_shape as K
from meshkit import M, loft, hat_weights, ring_point, path_s
from blender_util import (G, clean_scene, set_vertex_alpha, make_armature, object_from, export_glb, set_pose, make_action, merge_poses,
                          mirror_rots, mirror_vec, tri_count)

OUT = sys.argv[sys.argv.index('--') + 1]
os.makedirs(OUT, exist_ok=True)
clean_scene()
bpy.context.scene.render.fps = 30
FIN_DEPTH = 0.55          # in the fin clips the root sits this far under the water line

BONES = [
    ('root', (0, 0, 0), (0, 0.3, 0), None),
    ('spine0', (0, 0, -0.3), (0, 0, 0.55), 'root'),
    ('head', (0, 0, 0.55), (0, 0, 1.5), 'spine0'),
    ('jaw', (0, -0.17, 1.02), (0, -0.22, 1.55), 'head'),
    ('bite', (0, -0.08, 1.50), (0, -0.08, 1.70), 'head'),       # socket: parent the swimmer here (BoneAttachment3D)
    ('spine1', (0, 0, -0.3), (0, 0, -0.9), 'spine0'),
    ('spine2', (0, 0, -0.9), (0, 0.02, -1.4), 'spine1'),
    ('tail', (0, 0.03, -1.4), (0, 0.05, -1.7), 'spine2'),
    ('pec_L', (0.28, -0.20, 0.62), (0.95, -0.48, 0.36), 'spine0'),
    ('pec_R', (-0.28, -0.20, 0.62), (-0.95, -0.48, 0.36), 'spine0'),
    ('wake', (0, FIN_DEPTH, 0.2), (0, FIN_DEPTH, -0.3), 'root'),    # the wake hangs here (water line in the fin clips)
]
arm, REST_Q = make_armature('shark_rig', BONES)


def wz(p):
    return hat_weights(p[2], K.SPINE)


def flat_belly(a):
    """a slightly flattened belly and a rounder back (round-the-tube radius factor)"""
    d = min(a, 1 - a)
    return 1.0 - 0.10 * max(0.0, (d - 0.30) / 0.2)


# ------------------------------------------------------------------ body
m = M(512)
loft(m, K.RINGS, K.SIDES, K.TAIL_PT, K.SNOUT_PT, K.body_uv, wz, squash=flat_belly)


def fin(m, pts, box, w, mirror_x=False, axes=('z', 'y'), thick=0.0):
    """A fin plate; pts in game coords; UVs from the plate's own 2D bounds into the named box (u along the first axis,
    v from root (max of second axis -> 0) to tip). thick > 0: a closed slab (dorsal), else one face, cull off."""
    ai = {'x': 0, 'y': 1, 'z': 2}
    A = [p[ai[axes[0]]] for p in pts]; B_ = [p[ai[axes[1]]] for p in pts]
    a0, a1, b0, b1 = min(A), max(A), min(B_), max(B_)
    uvs = [K.box_uv(box, (a - a0) / (a1 - a0 + 1e-9), (b - b0) / (b1 - b0 + 1e-9)) for a, b in zip(A, B_)]
    if thick <= 0:
        idx = [m.vert(p, w(p) if callable(w) else w) for p in pts]
        for i in range(1, len(pts) - 1):
            m.tri([idx[0], idx[i], idx[i + 1]], [uvs[0], uvs[i], uvs[i + 1]])
        return
    # slab: two faces at +-x, thickness tapering with height (b), joined round the outline
    L, R = [], []
    for p, uv in zip(pts, uvs):
        tt = thick * max(0.0, 1.0 - (p[1] - b0) / (b1 - b0 + 1e-9)) + 0.004
        L.append(m.vert((p[0] + tt, p[1], p[2]), w(p) if callable(w) else w))
        R.append(m.vert((p[0] - tt, p[1], p[2]), w(p) if callable(w) else w))
    n = len(pts)
    for i in range(1, n - 1):
        m.tri([L[0], L[i + 1], L[i]], [uvs[0], uvs[i + 1], uvs[i]])
        m.tri([R[0], R[i], R[i + 1]], [uvs[0], uvs[i], uvs[i + 1]])
    for i in range(n):
        j = (i + 1) % n
        m.quad([L[i], L[j], R[j], R[i]], [uvs[i], uvs[j], uvs[j], uvs[i]])


# dorsal fin (a closed slab, it is what everyone sees): base on the back, tip up and swept back
fin(m, [(0, 0.36, 0.68), (0, 0.62, 0.48), (0, 0.84, 0.22), (0, 0.97, -0.10), (0, 0.80, -0.04), (0, 0.60, -0.02),
        (0, 0.42, 0.02), (0, 0.37, 0.05)], 'dorsal', wz, thick=0.035)
# second dorsal, anal fin, pelvic fins: small single plates
fin(m, [(0, 0.20, -0.86), (0, 0.33, -0.98), (0, 0.18, -1.02)], 'small', wz)
fin(m, [(0, -0.20, -0.88), (0, -0.33, -1.00), (0, -0.17, -1.03)], 'small', wz)
for sg in (1, -1):
    fin(m, [(sg * 0.18, -0.28, -0.42), (sg * 0.36, -0.42, -0.66), (sg * 0.16, -0.26, -0.68)], 'small', wz, axes=('z', 'y'))
    sd = 'L' if sg > 0 else 'R'
    fin(m, [(sg * 0.26, -0.16, 0.82), (sg * 0.62, -0.32, 0.50), (sg * 1.00, -0.50, 0.24), (sg * 0.86, -0.46, 0.18),
            (sg * 0.52, -0.30, 0.30), (sg * 0.26, -0.20, 0.40)], 'pector', {'pec_' + sd: 1.0}, axes=('x', 'z'))
# caudal fin (upper lobe big), a plate on the tail bone
fin(m, [(0, 0.10, -1.48), (0, 0.42, -1.78), (0, 0.82, -2.12), (0, 0.66, -2.06), (0, 0.30, -1.86), (0, 0.06, -1.78),
        (0, -0.24, -1.92), (0, -0.50, -2.00), (0, -0.30, -1.74), (0, -0.02, -1.52)], 'caudal', {'tail': 1.0})

# lower jaw: a wedge under the snout hinged at bone 'jaw'; its top is the mouth floor (gum), sides and bottom white
JW = {'jaw': 1.0}
jaw_pts = {  # (z, half width, top y, bottom y)
    'back': (1.02, 0.22, -0.16, -0.26), 'mid': (1.30, 0.17, -0.15, -0.22), 'front': (1.55, 0.08, -0.12, -0.15)}
rows = []
for k in ('back', 'mid', 'front'):
    z, hw, ty, by = jaw_pts[k]
    rows.append([m.vert((hw, ty, z), JW), m.vert((-hw, ty, z), JW), m.vert((-hw * 0.8, by, z), JW), m.vert((hw * 0.8, by, z), JW)])
gum = lambda u, v: K.box_uv('gum', u, v)
white = lambda u, v: K.body_uv(0.88, 0.5)
for j in range(2):
    a, b = rows[j], rows[j + 1]
    m.quad([a[0], b[0], b[1], a[1]], [gum(0, j / 2), gum(0, (j + 1) / 2), gum(1, (j + 1) / 2), gum(1, j / 2)])   # floor
    m.quad([a[3], a[2], b[2], b[3]], [white(0, 0)] * 4)                       # chin
    m.quad([a[0], a[3], b[3], b[0]], [white(0, 0)] * 4)                       # left side
    m.quad([a[1], b[1], b[2], a[2]], [white(0, 0)] * 4)                       # right side
m.quad([rows[-1][0], rows[-1][3], rows[-1][2], rows[-1][1]], [white(0, 0)] * 4)   # front
# teeth: upper row on the palate edge (head), lower row on the jaw; one triangle each, white, cull off
TW = lambda u, v: K.box_uv('teeth', 0.5, 0.5)
def teeth(n, z0, z1, hw0, hw1, y, down, w):
    for i in range(n):
        t = (i + 0.5) / n
        for sg in (1, -1):
            if i == n - 1 and sg < 0:
                continue
            z = z0 + (z1 - z0) * t; hw = (hw0 + (hw1 - hw0) * t) * sg
            ln = 0.07 if t < 0.85 else 0.05
            a_ = m.vert((hw + 0.018, y, z + 0.015), w); b_ = m.vert((hw - 0.018, y, z - 0.015), w)
            c_ = m.vert((hw, y - ln if down else y + ln, z), w)
            m.tri([a_, b_, c_], [TW(0, 0)] * 3)
teeth(7, 1.06, 1.62, 0.24, 0.05, -0.17, True, {'head': 1.0})
teeth(6, 1.08, 1.52, 0.20, 0.07, -0.155, False, JW)
# a palate plate inside the head so an open mouth is dark red, not the sky through the body
pal = [m.vert(p, {'head': 1.0}) for p in ((0.24, -0.17, 1.04), (-0.24, -0.17, 1.04), (-0.06, -0.12, 1.62), (0.06, -0.12, 1.62))]
m.quad(pal, [gum(0, 0), gum(1, 0), gum(1, 1), gum(0, 1)])
print('TRIS shark body', m.n_tris())
shark = object_from('shark', m, arm, 'shark')

# ------------------------------------------------------------------ wake (water foam), weighted to bone 'wake'
WK = {'wake': 1.0}
wm = M(256)
Y = FIN_DEPTH + 0.02
cols, n_along = 5, 7
grid = []
for j in range(n_along):
    t = j / (n_along - 1)
    z = 0.45 - t * 3.6                 # from just in front of the fin to 3.6 m behind it
    half = 0.18 + t * 1.3              # the V opens behind the fin
    grid.append([wm.vert(((c / (cols - 1) * 2 - 1) * half, Y, z), WK) for c in range(cols)])
for j in range(n_along - 1):
    for c in range(cols - 1):
        u0, u1 = c / (cols - 1) * 126 + 1, (c + 1) / (cols - 1) * 126 + 1
        v0, v1 = j / (n_along - 1) * 255, (j + 1) / (n_along - 1) * 255
        wm.quad([grid[j][c], grid[j + 1][c], grid[j + 1][c + 1], grid[j][c + 1]], [(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
print('TRIS wake', wm.n_tris())
wake = object_from('shark_wake', wm, arm, 'shark_wake', smooth=False)
# the wake's edges and far end fade (vertex colour alpha, read by the wake shader)
cl = wake.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
for poly in wake.data.polygons:
    for li in poly.loop_indices:
        vi = wake.data.loops[li].vertex_index
        x, zz = wm.v[vi][0], wm.v[vi][2]
        t = (0.45 - zz) / 3.6
        half = 0.18 + t * 1.3
        edge = 1.0 - abs(x) / half
        a = min(1.0, edge * 2.5 + 0.25) * (1.0 - t) ** 0.8 * min(1.0, (0.45 - zz) / 0.25 + 0.3)
        cl.data[li].color = (1, 1, 1, max(0.0, min(1.0, a)))

# ------------------------------------------------------------------ poses and clips
def swim(phase, amp=1.0, speed=1.0):
    """The body wave: yaw of the spine bones with a lag down the body."""
    p = {}
    for b, lag, a in (('head', 0.0, -3.0), ('spine0', 0.15, 2.0), ('spine1', 0.35, 6.0), ('spine2', 0.55, 10.0), ('tail', 0.75, 16.0)):
        p[b] = {'r': [('y', a * amp * math.sin(2 * math.pi * (phase - lag)))]}
    return p


def pecs(angle):
    return {'pec_L': {'r': [('z', -angle)]}, 'pec_R': {'r': mirror_rots([('z', -angle)])}}


FIN = {'root': {'t': (0, -FIN_DEPTH, 0)}}
OFF = {'wake': {'s': 0.001}}       # the wake folds away when the shark is not at the fin depth
clips = {}
P = 48  # frames per swim cycle (1.6 s)
clips['fin_circle_loop'] = ([(f, merge_poses(FIN, swim(f / P, 0.8), pecs(4))) for f in range(0, P + 1, 6)], True)
clips['swim_loop'] = ([(f, merge_poses({'root': {'t': (0, -2.5, 0)}}, OFF, swim(f / P, 1.0), pecs(8))) for f in range(0, P + 1, 6)], True)
# goes under: the fin sinks in 1.2 s, nose down
dk = []
for f in range(0, 37, 6):
    t = f / 36.0
    e = t * t * (3 - 2 * t)
    dk.append((f, merge_poses({'root': {'t': (0, -FIN_DEPTH - 1.9 * e, 0.9 * e), 'r': [('x', 14 * math.sin(math.pi * min(t * 1.4, 1)))]}},
                              swim(f / P, 1.0), pecs(4 + 10 * e))))
clips['fin_dive'] = (dk, False)
clips['fin_surface'] = ([(f, merge_poses({'root': {'t': (0, -FIN_DEPTH - 1.9 * (1 - (f / 36) ** 2 * (3 - 2 * f / 36)), 0.9 * (f / 36) ** 2 * (3 - 2 * f / 36)),
                                                   'r': [('x', -12 * math.sin(math.pi * min(f / 36 * 1.3, 1)))]}}, swim(f / P, 1.0), pecs(8)))
                         for f in range(0, 37, 6)], False)
# the lunge from below (2.6 s): 5 m down under the swimmer (who floats at the node's origin), straight up with the
# jaws opening, out of the water to the chest, the jaws shut on the swimmer at frame 36 (1.2 s), it falls back
# sideways and goes down. Root motion on 'root'; the swimmer can be parented to bone 'bite' from frame 36.
JAW = lambda d: {'jaw': {'r': [('x', d)]}, 'head': {'r': [('x', -0.25 * d)]}}
L = []
for f, y, z, pitch, roll, jaw, wv in (
        (0, -6.0, -2.2, -62, 0, 0, 0.0), (8, -4.6, -1.4, -66, 0, 4, 0.2), (16, -3.0, -0.75, -70, 0, 14, 0.4),
        (24, -1.6, -0.35, -74, 0, 30, 0.6), (30, -0.6, -0.15, -78, 0, 38, 0.75), (34, 0.25, -0.05, -80, -6, 40, 0.85),
        (36, 0.55, 0.0, -80, -10, 8, 0.9), (40, 0.70, 0.05, -72, -25, 0, 0.0), (48, 0.20, 0.25, -45, -70, 0, 0.0),
        (56, -0.9, 0.55, -10, -95, 0, 0.0), (66, -2.4, 0.9, 20, -100, 0, 0.3), (78, -4.5, 1.4, 25, -90, 0, 0.6)):
    L.append((f, merge_poses(OFF, {'root': {'t': (0, y, z), 'r': [('x', pitch), ('z', roll)]}}, JAW(jaw), swim(f / 24.0, wv), pecs(20))))
clips['lunge'] = (L, False)
# the open mouth alone (for a close shot): jaws open and shut once (1 s), body still
clips['bite'] = ([(f, merge_poses(OFF, JAW(d))) for f, d in ((0, 0), (8, 40), (18, 42), (22, 0), (30, 0))], False)

for nm, (keys, cyc) in clips.items():
    make_action(arm, nm, keys, REST_Q, cyclic=cyc)
set_pose(arm, {}, REST_Q)
print('CLIPS', sorted(clips))
export_glb(os.path.join(OUT, 'shark.glb'), [arm, shark, wake], True)

# ------------------------------------------------------------------ far fin (static): the dorsal fin + the tail tip
fm = M(512)
fin(fm, [(0, 0.36 - FIN_DEPTH, 0.68), (0, 0.84 - FIN_DEPTH, 0.22), (0, 0.97 - FIN_DEPTH, -0.10), (0, 0.60 - FIN_DEPTH, -0.02),
         (0, 0.37 - FIN_DEPTH, 0.05)], 'dorsal', {}, thick=0.03)
fin(fm, [(0, -0.02, -1.95), (0, 0.32, -2.30), (0, 0.18, -2.30), (0, -0.02, -2.12)], 'caudal', {})
print('TRIS far fin', fm.n_tris())
farfin = object_from('shark_fin_far', fm, None, 'shark', smooth=False)
export_glb(os.path.join(OUT, 'shark_fin_far.glb'), [farfin], False)

# ------------------------------------------------------------------ the splash (static mesh; its scene animates it)
sm_ = M(256)
N = 10
ring = []
for k in range(N):
    a = 2 * math.pi * k / N
    ring.append((math.cos(a), math.sin(a)))
for k in range(N):
    (c0, s0), (c1, s1) = ring[k], ring[(k + 1) % N]
    u0, u1 = 129 + 126 * k / N, 129 + 126 * (k + 1) / N
    q = [sm_.vert((0.55 * c0, 0.0, 0.55 * s0), {}), sm_.vert((1.0 * c0, 1.0, 1.0 * s0), {}),
         sm_.vert((1.0 * c1, 1.0, 1.0 * s1), {}), sm_.vert((0.55 * c1, 0.0, 0.55 * s1), {})]
    sm_.quad(q, [(u0, 255), (u0, 2), (u1, 2), (u1, 255)])
    for r0, r1, v0, v1 in ((0.5, 0.95, 0, 110), (0.95, 1.6, 110, 255)):
        q2 = [sm_.vert((r0 * c0, 0.02, r0 * s0), {}), sm_.vert((r1 * c0, 0.02, r1 * s0), {}),
              sm_.vert((r1 * c1, 0.02, r1 * s1), {}), sm_.vert((r0 * c1, 0.02, r0 * s1), {})]
        sm_.quad(q2, [(2 + 124 * k / N, v0), (2 + 124 * k / N, v1), (2 + 124 * (k + 1) / N, v1), (2 + 124 * (k + 1) / N, v0)])
print('TRIS splash', sm_.n_tris())
splash = object_from('splash', sm_, None, 'splash', smooth=False)
set_vertex_alpha(splash, lambda p: (1.0 - p[1]) ** 1.5 if p[1] > 0.05 else
                 min(1.0, max(0.0, (1.6 - math.hypot(p[0], p[2])) / 0.5)) * min(1.0, max(0.0, (math.hypot(p[0], p[2]) - 0.45) * 6)))
export_glb(os.path.join(OUT, 'splash.glb'), [splash], False)
if os.environ.get('BLEND_OUT'):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['BLEND_OUT'])
