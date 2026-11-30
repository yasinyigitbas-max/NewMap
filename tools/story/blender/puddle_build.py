"""The puddle (the Puddler's victim): a flat green puddle that grows as a person melts into it, ripples while they
are a puddle (20 s in the story), and draws back into a mound as they reform; bone 'hat' carries the person's hat on
top. Two hats for the gag (a cap and a fedora). Material: Goo's (assets/story/goo/goo_mat.tres) with the ripple on.
  blender -b --python tools/story/blender/puddle_build.py -- <out dir>"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meshkit import M
from blender_util import (clean_scene, make_armature, object_from, export_glb, set_pose, make_action, merge_poses,
                          tri_count, set_vertex_alpha)

OUT = sys.argv[sys.argv.index('--') + 1]
os.makedirs(OUT, exist_ok=True)
clean_scene()
bpy.context.scene.render.fps = 30
RAD = 0.70
SEG = 28
LOBES = 6
BONES = [('root', (0, 0, 0), (0, 0.1, 0), None), ('centre', (0, 0, 0), (0, 0.1, 0), 'root'),
         ('hat', (0, 0.045, 0), (0, 0.15, 0), 'root')]
for k in range(LOBES):
    a = 2 * math.pi * k / LOBES
    BONES.append(('lobe_%d' % k, (math.sin(a) * 0.3, 0, math.cos(a) * 0.3), (math.sin(a) * 0.5, 0, math.cos(a) * 0.5), 'centre'))
arm, REST_Q = make_armature('puddle_rig', BONES)


def outline(a):
    """an uneven edge: a few lobes and a smaller wiggle"""
    return RAD * (1.0 + 0.10 * math.sin(3 * a + 0.7) + 0.06 * math.sin(5 * a + 2.1) + 0.03 * math.sin(11 * a))


def weights(x, z):
    r = math.hypot(x, z) / RAD
    w = {'centre': max(0.0, 1.0 - r * 1.2)}
    a = math.atan2(x, z)
    for k in range(LOBES):
        ak = 2 * math.pi * k / LOBES
        d = math.atan2(math.sin(a - ak), math.cos(a - ak))
        lw = max(0.0, 1.0 - abs(d) / (2 * math.pi / LOBES)) * min(1.0, r * 1.3)
        if lw > 0:
            w['lobe_%d' % k] = lw
    s = sum(w.values())
    return {k: v / s for k, v in w.items()}


m = M(256)
RINGS = [0.0, 0.18, 0.40, 0.62, 0.82, 0.94, 1.0]
HEIGHT = lambda t: 0.045 * (1 - t * t) ** 1.2 + 0.004       # a low dome, 4.9 cm in the middle, 4 mm at the edge
uv = lambda x, z: (8 + (x / (RAD * 1.3) * 0.5 + 0.5) * 70, 140 + (z / (RAD * 1.3) * 0.5 + 0.5) * 100)   # a part of Goo's texture without eyes
c = m.vert((0, HEIGHT(0), 0), weights(0, 0))
rows = []
for t in RINGS[1:]:
    row = []
    for j in range(SEG):
        a = 2 * math.pi * j / SEG
        r = outline(a) * t
        x, z = math.sin(a) * r, math.cos(a) * r
        y = HEIGHT(t) if t < 1.0 else 0.003
        row.append(m.vert((x, y, z), weights(x, z)))
    rows.append(row)
P = lambda i: (m.v[i][0], m.v[i][2])
for j in range(SEG):
    j1 = (j + 1) % SEG
    m.tri([c, rows[0][j], rows[0][j1]], [uv(*P(c)), uv(*P(rows[0][j])), uv(*P(rows[0][j1]))])
    for i in range(len(rows) - 1):
        q = [rows[i][j], rows[i + 1][j], rows[i + 1][j1], rows[i][j1]]
        m.quad(q, [uv(*P(k)) for k in q])
puddle = object_from('puddle', m, arm, 'goo')
print('TRIS puddle', tri_count(puddle))

# ---- clips ----
def size(s, mound=0.0, hat_y=0.0):
    p = {'centre': {'s': (max(s, 0.001), 1.0 + mound, max(s, 0.001))}, 'hat': {'t': (0, hat_y, 0)}}
    return p


def lobes(ph, amp):
    p = {}
    for k in range(LOBES):
        ak = 2 * math.pi * k / LOBES
        d = (math.sin(ak), 0, math.cos(ak))
        e = amp * math.sin(2 * math.pi * ph + k * 1.7)
        p['lobe_%d' % k] = {'t': tuple(c * 0.04 * e for c in d)}
    return p


clips = {}
# melt: the person goes down into it over 1.5 s (their own KM_Melt clip); the puddle spreads from their feet out
clips['melt'] = ([(0, size(0.05, 3.0, 0.9)), (10, size(0.35, 2.0, 0.6)), (24, size(0.8, 0.6, 0.15)),
                  (36, merge_poses(size(1.08, 0.1, 0.0), lobes(0.2, 1.0))), (45, merge_poses(size(1.0, 0.0, 0.0), lobes(0.4, 0.5)))], False)
# the puddle while the person is gone: the edge creeps, the hat rocks on the ripples (4 s loop)
idle = []
for f in range(0, 121, 10):
    ph = f / 120
    p = merge_poses(size(1.0), lobes(ph, 0.6))
    p['hat'] = {'t': (0.01 * math.sin(2 * math.pi * ph * 2), 0.008 * math.sin(2 * math.pi * ph * 3), 0),
                'r': [('x', 6 * math.sin(2 * math.pi * ph * 2 + 0.5)), ('z', 5 * math.sin(2 * math.pi * ph * 3))]}
    idle.append((f, p))
clips['puddle_idle_loop'] = (idle, True)
# reform: the puddle draws in and heaps up into a mound (the person comes up out of it: their KM_Reform), then is gone
clips['reform'] = ([(0, size(1.0)), (12, merge_poses(size(0.75, 0.8, 0.05), lobes(0.6, 0.8))), (26, size(0.4, 2.5, 0.5)),
                    (38, size(0.15, 3.5, 0.95)), (45, size(0.001, 0.0, 1.0))], False)
for nm, (keys, cyc) in clips.items():
    make_action(arm, nm, keys, REST_Q, cyclic=cyc)
set_pose(arm, {}, REST_Q)
print('CLIPS', sorted(clips))
export_glb(os.path.join(OUT, 'puddle.glb'), [arm, puddle], True)


# ---- two hats (props, one 128 px texture between them): origin at the head's crown, front +Z ----
def hat_mesh(kind):
    hm = M(128)
    # hat.png: the cap's colours on the top row, the fedora's on the bottom row (one material for both hats)
    row = 24 if kind == 'cap' else 88
    col = {'crown': (16, row), 'brim': (48, row), 'band': (80, row), 'button': (112, row)}
    if kind == 'cap':
        crown_r, crown_h, segs = 0.095, 0.085, 14
        rows = []
        for i, (t, s) in enumerate(((0.0, 1.0), (0.45, 0.97), (0.8, 0.78), (1.0, 0.35))):
            rows.append([hm.vert((math.sin(2 * math.pi * j / segs) * crown_r * s, crown_h * t,
                                  math.cos(2 * math.pi * j / segs) * crown_r * s * 1.12), {}) for j in range(segs)])
        top = hm.vert((0, crown_h * 1.04, 0), {})
        for i in range(3):
            for j in range(segs):
                j1 = (j + 1) % segs
                hm.quad([rows[i][j], rows[i][j1], rows[i + 1][j1], rows[i + 1][j]], [col['crown']] * 4)
        for j in range(segs):
            hm.tri([top, rows[3][j], rows[3][(j + 1) % segs]], [col['crown']] * 3)
        # the peak: a flat curved plate at the front
        pk = []
        for k in range(7):
            a = -1.1 + 2.2 * k / 6
            pk.append((hm.vert((math.sin(a) * crown_r * 0.98, 0.004, math.cos(a) * crown_r * 1.1), {}),
                       hm.vert((math.sin(a) * crown_r * 1.05, 0.0 - 0.012 * math.cos(a), math.cos(a) * crown_r * 1.1 + 0.075 * math.cos(a) ** 0.5), {})))
        for k in range(6):
            hm.quad([pk[k][0], pk[k][1], pk[k + 1][1], pk[k + 1][0]], [col['brim']] * 4)
    else:  # fedora
        segs = 16
        prof = [(0.0, 0.098, 'band'), (0.035, 0.095, 'band'), (0.036, 0.094, 'crown'), (0.10, 0.082, 'crown'), (0.115, 0.06, 'crown')]
        rows = []
        for y, r, _ in prof:
            rows.append([hm.vert((math.sin(2 * math.pi * j / segs) * r, y, math.cos(2 * math.pi * j / segs) * r * 1.12), {}) for j in range(segs)])
        top = hm.vert((0, 0.105, 0), {})          # the pinch: the top dips
        for i in range(len(rows) - 1):
            for j in range(segs):
                j1 = (j + 1) % segs
                hm.quad([rows[i][j], rows[i][j1], rows[i + 1][j1], rows[i + 1][j]], [col[prof[i + 1][2]]] * 4)
        for j in range(segs):
            hm.tri([top, rows[-1][j], rows[-1][(j + 1) % segs]], [col['crown']] * 3)
        brim_i = [hm.vert((math.sin(2 * math.pi * j / segs) * 0.098, 0.0, math.cos(2 * math.pi * j / segs) * 0.098 * 1.12), {}) for j in range(segs)]
        brim_o = [hm.vert((math.sin(2 * math.pi * j / segs) * 0.165, 0.008 + 0.012 * abs(math.sin(2 * math.pi * j / segs)),
                           math.cos(2 * math.pi * j / segs) * 0.165 * 1.08), {}) for j in range(segs)]
        for j in range(segs):
            j1 = (j + 1) % segs
            hm.quad([brim_i[j], brim_o[j], brim_o[j1], brim_i[j1]], [col['brim']] * 4)
    return hm


for kind in ('cap', 'fedora'):
    hm = hat_mesh(kind)
    ob = object_from('hat_' + kind, hm, None, 'hat', smooth=True)
    print('TRIS hat', kind, tri_count(ob))
    export_glb(os.path.join(OUT, 'hat_%s.glb' % kind), [ob], False)
if os.environ.get('BLEND_OUT'):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['BLEND_OUT'])
