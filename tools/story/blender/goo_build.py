"""Builds Goo, the green jelly: one skinned blob (+ five small Goos hidden inside it for the split), soft body by bones
and two shape keys (for the tank), the clips; a low version (same rig and clips) for small or far Goo; the tank.
  blender -b --python tools/story/blender/goo_build.py -- <out dir>
Unit Goo is cat-sized (0.42 m wide, 0.34 m tall); spoon-sized Goo is the same scene scaled down (use goo_low).
Origin on the ground under the middle, facing +Z (the eyes)."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meshkit import M
from blender_util import (G, clean_scene, make_armature, object_from, export_glb, set_pose, make_action, merge_poses,
                          tri_count)

OUT = sys.argv[sys.argv.index('--') + 1]
os.makedirs(OUT, exist_ok=True)
clean_scene()
bpy.context.scene.render.fps = 30
R = 0.21                       # blob radius
CY = 0.135                     # blob centre height (the bottom is flattened onto the ground)
TANK = (0.50, 0.30, 0.32)      # the tank's inside (x width, y height, z depth), floor at y = 0.012
MINI = [(math.cos(a) * 0.30, math.sin(a) * 0.30) for a in [math.radians(90 + 72 * k) for k in range(5)]]

BONES = [('root', (0, 0, 0), (0, 0.1, 0), None),
         ('body', (0, CY, 0), (0, CY + 0.1, 0), 'root'),
         ('top', (0, CY + 0.08, 0), (0, CY + 0.2, 0), 'body'),
         ('front', (0, CY, 0.05), (0, CY, 0.15), 'body'),
         ('back', (0, CY, -0.05), (0, CY, -0.15), 'body'),
         ('left', (0.05, CY, 0), (0.15, CY, 0), 'body'),
         ('right', (-0.05, CY, 0), (-0.15, CY, 0), 'body')]
for k in range(5):
    BONES.append(('mini_%d' % (k + 1), (0, 0.05, 0), (0, 0.12, 0), 'root'))
arm, REST_Q = make_armature('goo_rig', BONES)


def blob_point(th, ph, r=R, cy=CY):
    """th 0 = top .. pi = bottom; ph round (0 = front, +Z). A drop: a little peak on top, a flat wide bottom."""
    st, ct = math.sin(th), math.cos(th)
    y = ct * r * (1.0 if ct > 0 else 0.62) + (0.02 * max(0.0, ct) ** 6 if r == R else 0.0)
    rr = st * r * (1.0 + 0.10 * max(0.0, -ct))
    p = (rr * math.sin(ph), cy + y, rr * math.cos(ph))
    return p


def blob(m, rings, segs, r, cy, weight_fn, uv_tile=(0, 0, 256, 256), center=(0, 0)):
    """A UV sphere (poles at top and bottom); UV = spherical (u round from the back, v top -> bottom) in a pixel box."""
    x0, y0, x1, y1 = uv_tile
    uv = lambda u, v: (x0 + u * (x1 - x0), y0 + v * (y1 - y0))
    top = m.vert((center[0], cy + r * 1.0 + (0.02 if r == R else 0), center[1]), weight_fn((0, cy + r, 0)))
    bot = m.vert((center[0], cy - r * 0.62, center[1]), weight_fn((0, cy - r, 0)))
    rows = []
    for i in range(1, rings):
        th = math.pi * i / rings
        row = []
        for j in range(segs):
            ph = 2 * math.pi * j / segs - math.pi      # j = 0 at the back, segs/2 at the front
            p = blob_point(th, ph, r, cy)
            p = (p[0] + center[0], p[1], p[2] + center[1])
            row.append(m.vert(p, weight_fn((p[0] - center[0], p[1], p[2] - center[1]))))
        rows.append(row)
    for j in range(segs):
        j1 = (j + 1) % segs
        u0, u1 = j / segs, (j + 1) / segs
        # wound so the faces point out (j -> j1 turns counter-clockwise seen from above)
        m.tri([top, rows[0][j], rows[0][j1]], [uv((u0 + u1) / 2, 0), uv(u0, 1 / rings), uv(u1, 1 / rings)])
        m.tri([bot, rows[-1][j1], rows[-1][j]], [uv((u0 + u1) / 2, 1), uv(u1, (rings - 1) / rings), uv(u0, (rings - 1) / rings)])
        for i in range(len(rows) - 1):
            m.quad([rows[i][j], rows[i + 1][j], rows[i + 1][j1], rows[i][j1]],
                   [uv(u0, (i + 1) / rings), uv(u0, (i + 2) / rings), uv(u1, (i + 2) / rings), uv(u1, (i + 1) / rings)])
    return top, bot, rows


def main_weights(p):
    x, y, z = p[0], p[1] - CY, p[2]
    L = math.sqrt(x * x + y * y + z * z) + 1e-9
    w = {'body': 0.55}
    up = max(0.0, y / L)
    w['top'] = 0.45 * up ** 1.5
    for b, val in (('front', z / L), ('back', -z / L), ('left', x / L), ('right', -x / L)):
        if val > 0:
            w[b] = 0.45 * val ** 2
    s = sum(w.values())
    return {k: v / s for k, v in w.items()}


def build(rings, segs, mini_rs, mini_segs):
    m = M(256)
    blob(m, rings, segs, R, CY, main_weights)
    for k, (mx, mz) in enumerate(MINI):
        # the small Goos sit hidden in the middle of the big one until the split moves them out (bone mini_k)
        blob(m, mini_rs, mini_segs, 0.075, 0.05, lambda p, k=k: {'mini_%d' % (k + 1): 1.0}, center=(0, 0))
    return m


near_m = build(12, 20, 5, 8)
low_m = build(7, 12, 3, 6)
near = object_from('goo', near_m, arm, 'goo')
low = object_from('goo_low', low_m, arm, 'goo')
print('TRIS goo near', tri_count(near), 'low', tri_count(low))


# ---- shape keys for the tank: 'tank_low' (a 3 cm layer on the tank floor) and 'tank_full' (the tank's inside) ----
def to_box(p, height):
    """Push a blob vertex (game coords) onto the tank's inside, by its direction from the blob's middle."""
    hx, hz = TANK[0] / 2 - 0.004, TANK[2] / 2 - 0.004
    cx, cy, cz = 0.0, 0.012 + height / 2, 0.0
    d = (p[0], p[1] - CY, p[2])
    L = math.sqrt(sum(c * c for c in d)) + 1e-9
    d = [c / L for c in d]
    k = 1.0 if height > 0.1 else 0.22     # a thin layer: most of the blob goes to the sides (the eyes squash to nothing)
    t = min(hx / (abs(d[0]) + 1e-9), (height / 2) / (abs(d[1]) * k + 1e-9), hz / (abs(d[2]) + 1e-9))
    return (cx + d[0] * t, cy + d[1] * k * t, cz + d[2] * t)


for ob in (near, low):
    ob.shape_key_add(name='Basis')
    mv = ob.data.vertices
    for nm, h in (('tank_low', 0.03), ('tank_full', TANK[1] - 0.01)):
        sk = ob.shape_key_add(name=nm)
        for i, v in enumerate(mv):
            gp = (v.co.x, v.co.z, -v.co.y)
            wts = {ob.vertex_groups[g.group].name for g in v.groups}
            if any(n.startswith('mini') for n in wts):
                continue          # the small Goos stay where they are (hidden)
            sk.data[i].co = G(to_box(gp, h))


# ---- poses and clips ----
HIDE = {'mini_%d' % (k + 1): {'s': 0.001} for k in range(5)}


BOTTOM = R * 0.62               # the blob's bottom is this far under the body bone


def sq(sx, sy, sz=None, t=None):
    """squash / stretch about the body bone; the bottom stays on the ground"""
    if t is None:
        t = (0, BOTTOM * (sy - 1.0), 0)
    return {'body': {'s': (sx, sy, sz if sz is not None else sx), 't': t}}


def wob(ph, amp):
    """the jelly wobble: the four side bones push in and out in turn, the top sways"""
    p = {}
    for b, d, off in (('front', (0, 0, 1), 0.0), ('back', (0, 0, -1), 0.5), ('left', (1, 0, 0), 0.25), ('right', (-1, 0, 0), 0.75)):
        k = amp * math.sin(2 * math.pi * (ph + off))
        p[b] = {'t': tuple(c * 0.018 * k for c in d)}
    p['top'] = {'t': (0.012 * amp * math.sin(2 * math.pi * ph * 2), 0.01 * amp * math.sin(2 * math.pi * (ph + 0.3)), 0)}
    return p


clips = {}
clips['idle_loop'] = ([(f, merge_poses(HIDE, wob(f / 60, 1.0), sq(1 + 0.03 * math.sin(f / 60 * 4 * math.pi), 1 - 0.04 * math.sin(f / 60 * 4 * math.pi))))
                       for f in range(0, 61, 5)], True)
clips['squash_stretch'] = ([(0, merge_poses(HIDE, sq(1, 1))), (6, merge_poses(HIDE, sq(1.32, 0.62))), (12, merge_poses(HIDE, sq(0.80, 1.45))),
                            (17, merge_poses(HIDE, sq(1.15, 0.85))), (22, merge_poses(HIDE, sq(0.95, 1.08))), (28, merge_poses(HIDE, sq(1, 1)))], False)
clips['hop'] = ([(0, merge_poses(HIDE, sq(1, 1))), (5, merge_poses(HIDE, sq(1.3, 0.65))),
                 (9, merge_poses(HIDE, sq(0.82, 1.35), {'root': {'t': (0, 0.10, 0.10)}})),
                 (13, merge_poses(HIDE, sq(0.9, 1.15), {'root': {'t': (0, 0.20, 0.22)}})),
                 (17, merge_poses(HIDE, sq(1.0, 1.0), {'root': {'t': (0, 0.10, 0.34)}})),
                 (20, merge_poses(HIDE, sq(1.35, 0.6), {'root': {'t': (0, 0.0, 0.40)}})),
                 (25, merge_poses(HIDE, sq(0.92, 1.12), {'root': {'t': (0, 0.0, 0.40)}})),
                 (32, merge_poses(HIDE, sq(1.0, 1.0), wob(0.2, 0.6), {'root': {'t': (0, 0.0, 0.40)}}))], False)
# split into five: the big Goo shrinks away while five small ones come out round it (2 s); merge = the other way
def split_pose(t):
    p = merge_poses(sq(max(0.001, 1 - t), max(0.001, 1 - t)), wob(t * 2, 1.0 - t))
    for k, (mx, mz) in enumerate(MINI):
        e = min(1.0, max(0.0, (t - 0.1 * k / 5) / 0.8))
        hop = math.sin(math.pi * e) * 0.12
        p['mini_%d' % (k + 1)] = {'t': (mx * e, hop, mz * e), 's': max(0.001, min(1.0, e * 1.4))}
    return p
clips['split'] = ([(f, split_pose(f / 60)) for f in range(0, 61, 4)], False)
clips['merge'] = ([(f, split_pose(1 - f / 60)) for f in range(0, 61, 4)], False)
clips['small_five_loop'] = ([(f, merge_poses(split_pose(1.0), {'mini_%d' % (k + 1): {'s': (1 + 0.08 * math.sin(2 * math.pi * (f / 30 + k / 5)), 1 - 0.08 * math.sin(2 * math.pi * (f / 30 + k / 5)), 1 + 0.08 * math.sin(2 * math.pi * (f / 30 + k / 5)))} for k in range(5)}))
                             for f in range(0, 31, 5)], True)
# flow under a door: flat as a sheet, the front runs 1.1 m forward under the gap (a 2 cm slot), the rest follows (3 s)
FLAT = 0.06
door = []
for f, fl, fr, rt in ((0, 1.0, 0.0, 0.0), (10, 0.35, 0.05, 0.0), (18, FLAT, 0.25, 0.0), (34, FLAT, 0.95, 0.0), (46, FLAT, 1.05, 0.45),
                      (60, FLAT, 0.55, 0.95), (68, FLAT, 0.2, 1.10), (78, 0.6, 0.05, 1.12), (86, 1.2, 0.0, 1.12), (92, 0.95, 0.0, 1.12), (100, 1.0, 0.0, 1.12)):
    spread = 1.0 + (1.0 - fl) * 0.9
    door.append((f, merge_poses(HIDE, {'body': {'s': (spread, fl, spread), 't': (0, -CY * (1 - fl) * 0.92, 0)}},
                                {'front': {'t': (0, 0, fr / spread)}, 'back': {'t': (0, 0, -fr * 0.15 / spread)}, 'root': {'t': (0, 0, rt)}},
                                wob(f / 30, 0.4 if fl > 0.5 else 0.0))))
clips['flow_under_door'] = (door, False)
# fill the tank: Goo drops in from above the rim, spreads on the tank floor, then rises to fill it (shape keys) (3 s)
clips['fill_tank'] = ([(0, merge_poses(HIDE, {'root': {'t': (0, 0.42, 0)}}, sq(0.9, 1.1))),
                       (8, merge_poses(HIDE, {'root': {'t': (0, 0.10, 0)}}, sq(0.8, 1.3))),
                       (12, merge_poses(HIDE, {'root': {'t': (0, 0.0, 0)}}, sq(1.2, 0.7))),
                       (16, merge_poses(HIDE, sq(1.0, 1.0))), (90, merge_poses(HIDE, sq(1.0, 1.0)))], False)
for nm, (keys, cyc) in clips.items():
    make_action(arm, nm, keys, REST_Q, cyclic=cyc)
set_pose(arm, {}, REST_Q)


# shape-key animation for fill_tank: on each mesh, an action on its shape keys, named like the armature's clip so the
# exporter merges them into one glTF animation "fill_tank"
def key_action(ob):
    kd = ob.data.shape_keys
    kd.animation_data_create()
    act = bpy.data.actions.new('fill_tank')
    kd.animation_data.action = act
    for f, lo, full in ((0, 0, 0), (12, 0, 0), (18, 1, 0), (30, 1, 0), (88, 0, 1), (90, 0, 1)):
        kd.key_blocks['tank_low'].value = lo; kd.key_blocks['tank_full'].value = full
        kd.key_blocks['tank_low'].keyframe_insert('value', frame=f)
        kd.key_blocks['tank_full'].keyframe_insert('value', frame=f)
    tr = kd.animation_data.nla_tracks.new(); tr.name = 'fill_tank'; tr.strips.new('fill_tank', 0, act); tr.mute = True
    kd.animation_data.action = None
    kd.key_blocks['tank_low'].value = 0; kd.key_blocks['tank_full'].value = 0


for ob in (near, low):
    key_action(ob)
print('CLIPS', sorted(clips))
export_glb(os.path.join(OUT, 'goo.glb'), [arm, near], True, export_merge_animation='NLA_TRACK')
export_glb(os.path.join(OUT, 'goo_low.glb'), [arm, low], True, export_merge_animation='NLA_TRACK')

# ---- the tank: an opaque frame (one material) and the glass (one alpha-blended material) ----
fm = M(256)
W, H, D = TANK[0] + 0.02, TANK[1] + 0.03, TANK[2] + 0.02
def box(m, c, s, uvp):
    x, y, z = c; a, b, d = s[0] / 2, s[1] / 2, s[2] / 2
    P = [(x - a, y - b, z - d), (x + a, y - b, z - d), (x + a, y + b, z - d), (x - a, y + b, z - d),
         (x - a, y - b, z + d), (x + a, y - b, z + d), (x + a, y + b, z + d), (x - a, y + b, z + d)]
    I = [m.vert(p, {}) for p in P]
    for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5), (3, 7, 6, 2), (0, 1, 5, 4)):
        m.quad([I[i] for i in q], [uvp] * 4)
fr = 0.018
dark = (40, 40)
box(fm, (0, 0.006, 0), (W, 0.012, D), dark)                                  # floor
for sx in (-1, 1):                                                         # corner posts
    for sz in (-1, 1):
        box(fm, (sx * (W / 2 - fr / 2), H / 2, sz * (D / 2 - fr / 2)), (fr, H, fr), dark)
box(fm, (0, H - 0.008, D / 2 - fr / 2), (W, 0.016, fr), dark); box(fm, (0, H - 0.008, -D / 2 + fr / 2), (W, 0.016, fr), dark)
box(fm, (W / 2 - fr / 2, H - 0.008, 0), (fr, 0.016, D), dark); box(fm, (-W / 2 + fr / 2, H - 0.008, 0), (fr, 0.016, D), dark)
box(fm, (0, 0.02, D / 2 - fr / 2), (W, 0.016, fr), dark); box(fm, (0, 0.02, -D / 2 + fr / 2), (W, 0.016, fr), dark)
frame = object_from('tank_frame', fm, None, 'tank_frame', smooth=False)
gm = M(256)
g = (128, 128)
P = [(-W / 2 + 0.002, 0.012, -D / 2 + 0.002), (W / 2 - 0.002, 0.012, -D / 2 + 0.002), (W / 2 - 0.002, H, -D / 2 + 0.002), (-W / 2 + 0.002, H, -D / 2 + 0.002),
     (-W / 2 + 0.002, 0.012, D / 2 - 0.002), (W / 2 - 0.002, 0.012, D / 2 - 0.002), (W / 2 - 0.002, H, D / 2 - 0.002), (-W / 2 + 0.002, H, D / 2 - 0.002)]
I = [gm.vert(p, {}) for p in P]
for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5)):
    gm.quad([I[i] for i in q], [g] * 4)
glass = object_from('tank_glass', gm, None, 'tank_glass', smooth=False)
print('TRIS tank frame', tri_count(frame), 'glass', tri_count(glass))
export_glb(os.path.join(OUT, 'goo_tank.glb'), [frame, glass], False)
if os.environ.get('BLEND_OUT'):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['BLEND_OUT'])
