"""Builds the bird: one 16-bone rig, one mesh (gull / pigeon / crow = three tiles of one atlas), the clips, the far
(flock) mesh and its vertex-animation texture. Run:
  blender -b --python tools/story/blender/bird_build.py -- <out dir>
Writes bird_near.glb (skinned, every clip), bird_far.glb (static, UV2 = the VAT column), bird_vat.png + bird_vat.json.
Shape and UVs: bird_shape.py. Atlas: paint_bird_atlas.py."""
import bpy, sys, os, math, json
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bird_shape as B
from blender_util import G, GQ, chain, mirror_rots, mirror_vec, clean_scene, new_mesh_object, tri_count, set_pose, make_action

OUT = sys.argv[sys.argv.index('--') + 1]
os.makedirs(OUT, exist_ok=True)
clean_scene()
scn = bpy.context.scene
scn.render.fps = 30
S = B.ring_s()
VAT_W = 128          # VAT columns (>= far mesh vertices); the flock shader's vat_w

# ------------------------------------------------------------------ rig
BONES = [  # name, head, tail, parent
    ('root', (0, 0, 0), (0, 0.05, 0), None),
    ('body', (0, 0.145, -0.03), (0, 0.16, 0.05), 'root'),
    ('neck', (0, 0.175, 0.062), (0, 0.236, 0.086), 'body'),
    ('head', (0, 0.236, 0.086), (0, 0.262, 0.125), 'neck'),
    ('tail', (0, 0.141, -0.09), (0, 0.132, -0.20), 'body'),
    ('wing_L', (0.034, 0.166, 0.0), (B.WRIST_X, 0.169, -0.004), 'body'),
    ('wing2_L', (B.WRIST_X, 0.169, -0.004), (0.285, 0.172, -0.03), 'wing_L'),
    ('leg_L', B.HIP, B.ANKLE, 'body'),
]
# Lids and green eyes: the bone sits in the middle of the head, its patch just inside the head's skin; scaling the
# bone up pushes the patch out through the skin (a blink, the green eye). Scale, not translation: Godot's import drops
# position keys under ~5 mm.
HEAD_C = (0.0, B.RINGS[B.EYE_RING][1], B.RINGS[B.EYE_RING][0])
for side, sg in (('L', 1), ('R', -1)):
    e, n = B.eye(sg)
    BONES.append(('lid_' + side, HEAD_C, tuple(HEAD_C[i] + n[i] * 0.02 for i in range(3)), 'head'))
    BONES.append(('eyefx_' + side, HEAD_C, tuple(HEAD_C[i] + n[i] * 0.02 for i in range(3)), 'head'))
for nm, h, t, p in list(BONES):
    if nm.endswith('_L') and nm.split('_')[0] in ('wing', 'wing2', 'leg'):
        BONES.append((nm[:-1] + 'R', mirror_vec(h), mirror_vec(t), p[:-1] + 'R' if p.endswith('_L') else p))

arm_data = bpy.data.armatures.new('bird_rig')
arm = bpy.data.objects.new('bird_rig', arm_data)
scn.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for nm, h, t, p in BONES:
    eb = arm_data.edit_bones.new(nm)
    eb.head, eb.tail = G(h), G(t)
    eb.roll = 0
    if p:
        eb.parent = arm_data.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
REST_Q = {b.name: b.matrix_local.to_quaternion() for b in arm_data.bones}


# ------------------------------------------------------------------ mesh
class M:
    def __init__(self):
        self.v, self.w, self.f, self.uv = [], [], [], []

    def vert(self, p, w):
        self.v.append(tuple(p)); self.w.append(w); return len(self.v) - 1

    def face(self, idx, uvs):
        self.f.append(tuple(idx)); self.uv.append([(u / 512.0, v / 512.0) for u, v in uvs])


RING_W = [{'body': .5, 'tail': .5}, {'body': .8, 'tail': .2}, {'body': 1}, {'body': 1}, {'body': 1},
          {'body': .6, 'neck': .4}, {'neck': 1}, {'neck': .5, 'head': .5}, {'head': 1}, {'head': 1}, {'head': 1}]


def build_tube(m, ring_ids, sides):
    rows = []
    for ri in ring_ids:
        row = []
        for k in range(sides):
            p, _ = B.ring_point(ri, k / sides)
            row.append(m.vert(p, RING_W[ri]))
        rows.append(row)
    s_of = [S[ri + 1] for ri in ring_ids]
    for j in range(len(ring_ids) - 1):
        for k in range(sides):
            k1 = (k + 1) % sides
            a0, a1 = k / sides, (k + 1) / sides
            q = [rows[j][k], rows[j + 1][k], rows[j + 1][k1], rows[j][k1]]
            uv = [B.loft_px(s_of[j], a0), B.loft_px(s_of[j + 1], a0), B.loft_px(s_of[j + 1], a1), B.loft_px(s_of[j], a1)]
            m.face(q[:3], uv[:3]); m.face([q[0], q[2], q[3]], [uv[0], uv[2], uv[3]])
    # caps: tail point and beak tip (the beak is the last ring -> tip cone)
    tp = m.vert((0, B.TAIL_POINT[1], B.TAIL_POINT[0]), {'tail': 1})
    bt = m.vert((0, B.BEAK_TIP[1], B.BEAK_TIP[0]), {'head': 1})
    for k in range(sides):
        k1 = (k + 1) % sides
        a0, a1, am = k / sides, (k + 1) / sides, (k + 0.5) / sides
        m.face([tp, rows[0][k1], rows[0][k]], [B.loft_px(0.0, am), B.loft_px(s_of[0], a1), B.loft_px(s_of[0], a0)])
        m.face([bt, rows[-1][k], rows[-1][k1]], [B.loft_px(1.0, am), B.loft_px(s_of[-1], a0), B.loft_px(s_of[-1], a1)])


def wing_px(c, t):
    x0, y0, x1, y1 = B.WING_BOX
    return x0 + c * (x1 - x0), y0 + t * (y1 - y0)


def build_wing(m, sg, stations):
    lead = [B.WING_LEAD[i] for i in stations]
    trail = [B.WING_TRAIL[i] for i in stations]
    def wgt(x):
        if x < B.WRIST_X - 0.01: return {'wing_' + sd: 1}
        if x > B.WRIST_X + 0.01: return {'wing2_' + sd: 1}
        return {'wing_' + sd: .5, 'wing2_' + sd: .5}
    sd = 'L' if sg > 0 else 'R'
    span = B.WING_LEAD[-1][0] - B.WING_LEAD[0][0]
    L, Tr = [], []
    for (lx, lz), (tx, tz) in zip(lead, trail):
        L.append(m.vert((sg * lx, B.WING_Y0 + B.WING_DY * (lx - 0.034) / span + 0.004, lz), wgt(lx)))
        Tr.append(m.vert((sg * tx, B.WING_Y0 + B.WING_DY * (tx - 0.034) / span, tz), wgt(tx)))
    for i in range(len(L) - 1):
        t0 = (lead[i][0] - 0.034) / span; t1 = (lead[i + 1][0] - 0.034) / span
        tt0 = (trail[i][0] - 0.034) / span; tt1 = (trail[i + 1][0] - 0.034) / span
        q = [L[i], L[i + 1], Tr[i + 1], Tr[i]]
        uv = [wing_px(0, t0), wing_px(0, t1), wing_px(1, min(tt1, 1)), wing_px(1, tt0)]
        if sg < 0:
            q = q[::-1]; uv = uv[::-1]
        m.face(q[:3], uv[:3]); m.face([q[0], q[2], q[3]], [uv[0], uv[2], uv[3]])


def build_tail(m, full=True):
    x0, y0, x1, y1 = B.TAIL_BOX
    def px(p, base):
        return x0 + (p[0] + 0.045) / 0.09 * (x1 - x0), (y0 if base else y1)
    b = [m.vert(p, {'tail': .6, 'body': .4}) for p in B.TAIL_BASE]
    e = [m.vert(p, {'tail': 1}) for p in B.TAIL_END]
    if full:
        m.face([b[0], e[1], e[0]], [px(B.TAIL_BASE[0], 1), px(B.TAIL_END[1], 0), px(B.TAIL_END[0], 0)])
        m.face([b[0], b[1], e[1]], [px(B.TAIL_BASE[0], 1), px(B.TAIL_BASE[1], 1), px(B.TAIL_END[1], 0)])
        m.face([b[1], e[2], e[1]], [px(B.TAIL_BASE[1], 1), px(B.TAIL_END[2], 0), px(B.TAIL_END[1], 0)])
    else:
        m.face([b[0], b[1], e[1]], [px(B.TAIL_BASE[0], 1), px(B.TAIL_BASE[1], 1), px(B.TAIL_END[1], 0)])


def build_leg(m, sg):
    sd = 'L' if sg > 0 else 'R'
    w = {'leg_' + sd: 1}
    x0, y0, x1, y1 = B.LEG_BOX
    uvc = ((x0 + x1) / 2, (y0 + y1) / 2)
    hx, hy, hz = B.HIP; ax_, ay, az = B.ANKLE
    top, bot = [], []
    for k in range(3):
        a = 2 * math.pi * k / 3
        dx, dz = 0.0045 * math.cos(a), 0.0045 * math.sin(a)
        top.append(m.vert((sg * hx + dx, 0.078, hz + dz), w))
        bot.append(m.vert((sg * ax_ + dx * 0.8, ay, az + dz * 0.8), w))
    for k in range(3):
        k1 = (k + 1) % 3
        q = [top[k], top[k1], bot[k1], bot[k]]
        if sg < 0: q = q[::-1]
        m.face(q[:3], [uvc] * 3); m.face([q[0], q[2], q[3]], [uvc] * 3)
    base = (sg * ax_, 0.004, az)
    for tip in ((0.020, 0.032), (0.0, 0.040), (-0.016, 0.030), (0.0, -0.022)):
        t = (base[0] + sg * tip[0], 0.003, base[2] + tip[1])
        dxz = Vector((tip[1], 0, -tip[0])).normalized() * 0.0028 if tip[1] > 0 else Vector((0.0028, 0, 0))
        a_ = m.vert((base[0] + dxz.x, 0.005, base[2] + dxz.z), w)
        b_ = m.vert((base[0] - dxz.x, 0.005, base[2] - dxz.z), w)
        c_ = m.vert(t, w)
        m.face([a_, b_, c_], [uvc] * 3)


def build_eye_patch(m, sg, bone, radius, inset, uv_fn):
    e, n = B.eye(sg)
    n = Vector(n)
    # the patch lies on the line from the head centre through the eye, `inset` inside the skin
    hc = Vector(HEAD_C); ev = Vector(e)
    n = (ev - hc).normalized()
    e = hc + n * ((ev - hc).length)
    up = Vector((0, 1, 0)); up = (up - n * up.dot(n)).normalized()
    side = n.cross(up).normalized()
    c = Vector(e) - n * inset
    ci = m.vert(c, {bone: 1})
    rim = []
    K = 8
    for k in range(K):
        a = 2 * math.pi * (k + 0.5) / K
        p = c + (up * math.cos(a) + side * math.sin(a)) * radius
        rim.append((m.vert(p, {bone: 1}), math.cos(a), math.sin(a)))
    for k in range(K):
        r0, r1 = rim[k], rim[(k + 1) % K]
        f = [ci, r0[0], r1[0]]
        uvs = [uv_fn(0, 0), uv_fn(r0[1], r0[2]), uv_fn(r1[1], r1[2])]
        # face must point along +n
        p0, p1, p2 = (Vector(m.v[i]) for i in f)
        if (p1 - p0).cross(p2 - p0).dot(n) < 0:
            f = [f[0], f[2], f[1]]; uvs = [uvs[0], uvs[2], uvs[1]]
        m.face(f, uvs)


def lid_uv(sg):
    a = (B.EYE_A - 0.07) if sg > 0 else (1 - B.EYE_A + 0.07)
    p = B.loft_px(S[B.EYE_RING + 1], a)
    return lambda cu, cs: p


def fx_uv(cu, cs):
    return (384 - cs * 98.0, 384 - cu * 98.0)


def make_near():
    m = M()
    build_tube(m, list(range(len(B.RINGS))), B.SIDES)
    for sg in (1, -1):
        build_wing(m, sg, range(len(B.WING_LEAD)))
        build_leg(m, sg)
        sd = 'L' if sg > 0 else 'R'
        build_eye_patch(m, sg, 'lid_' + sd, 0.0072, 0.0050, lid_uv(sg))
        build_eye_patch(m, sg, 'eyefx_' + sd, 0.0052, 0.0052, lambda cu, cs, sg=sg: fx_uv(cu, cs * sg))
    build_tail(m)
    return m


def build_far_leg(m, sg):
    """Two crossed cards per leg (4 triangles): a line from far away, and it tucks with the leg bone in flight."""
    sd = 'L' if sg > 0 else 'R'
    w = {'leg_' + sd: 1}
    x0, y0, x1, y1 = B.LEG_BOX
    uvc = ((x0 + x1) / 2, (y0 + y1) / 2)
    hx, hy, hz = B.HIP; ax_, ay, az = B.ANKLE
    for d in ((0.004, 0.0), (0.0, 0.004)):
        q = [m.vert((sg * hx - d[0], 0.085, hz - d[1]), w), m.vert((sg * hx + d[0], 0.085, hz + d[1]), w),
             m.vert((sg * ax_ + d[0], 0.0, az + d[1] + 0.01), w), m.vert((sg * ax_ - d[0], 0.0, az - d[1] + 0.01), w)]
        m.face(q[:3], [uvc] * 3); m.face([q[0], q[2], q[3]], [uvc] * 3)


def make_far():
    m = M()
    build_tube(m, [0, 2, 4, 6, 8, 10], 6)
    for sg in (1, -1):
        build_wing(m, sg, [0, 2, 4])
        build_far_leg(m, sg)
    build_tail(m, full=False)
    return m


def to_object(name, m, uv2=False):
    uv2s = None
    if uv2:
        W = VAT_W
        uv2s = [[((i + 0.5) / W, 0.5) for i in f] for f in m.f]
    ob = new_mesh_object(name, m.v, m.f, m.uv, uv2s)
    for i, w in enumerate(m.w):
        for bn, val in w.items():
            vg = ob.vertex_groups.get(bn) or ob.vertex_groups.new(name=bn)
            vg.add([i], val, 'REPLACE')
    mod = ob.modifiers.new('arm', 'ARMATURE'); mod.object = arm
    ob.parent = arm
    mat = bpy.data.materials.get('bird') or bpy.data.materials.new('bird')
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


near_m = make_near()
far_m = make_far()
near = to_object('bird', near_m)
far = to_object('bird_far', far_m, uv2=True)
print('TRIS near', tri_count(near), 'far', tri_count(far), 'verts far', len(far_m.v))

# ------------------------------------------------------------------ poses
def both(pose_l):
    """pose for _L bones -> adds the mirrored _R entries."""
    out = dict(pose_l)
    for b, spec in pose_l.items():
        if b.endswith('_L'):
            out[b[:-1] + 'R'] = {'r': mirror_rots(spec.get('r', [])), 't': mirror_vec(spec.get('t', (0, 0, 0)))}
    return out


def merge(*ps):
    out = {}
    for p in ps:
        for b, spec in p.items():
            if b in out:
                o = dict(out[b]); o['r'] = list(o.get('r', [])) + list(spec.get('r', []))
                ta, tb = o.get('t', (0, 0, 0)), spec.get('t', (0, 0, 0))
                o['t'] = tuple(ta[i] + tb[i] for i in range(3)); out[b] = o
            else:
                out[b] = spec
    return out


FOLD = both({'wing_L': {'r': [('x', -88), ('y', 93), ('z', 30), ('x', 6)], 't': (0.012, 0.008, 0.004), 's': (0.5, 0.78, 1.0)},
             'wing2_L': {'r': [('y', -6)]}})
TUCK = both({'leg_L': {'r': [('x', 78)]}})


def stroke(th, sweep=0.0, hand=0.0):
    return both({'wing_L': {'r': [('z', th)]}, 'wing2_L': {'r': [('y', sweep), ('z', hand)]}})


def look(yaw=0.0, pitch=0.0):
    return {'neck': {'r': [('y', yaw * 0.35), ('x', pitch * 0.4)]}, 'head': {'r': [('y', yaw * 0.65), ('x', pitch * 0.6)]}}


def lids(on):
    e = {}
    for sg, sd in ((1, 'L'), (-1, 'R')):
        n = B.eye(sg)[1]
        e['lid_' + sd] = {'s': LID_S} if on else {}
    return e


def green(on):
    e = {}
    for sg, sd in ((1, 'L'), (-1, 'R')):
        n = B.eye(sg)[1]
        e['eyefx_' + sd] = {'s': FX_S} if on else {}
    return e


_D = (Vector(B.eye(1)[0]) - Vector(HEAD_C)).length
LID_S = (_D + 0.0030) / (_D - 0.0050)      # the lid comes 3 mm out of the skin (and grows by the same factor)
FX_S = (_D + 0.0022) / (_D - 0.0052)
PERCH = FOLD
clips = {}

# perch idle with blinks (4 s)
k = []
# a blink holds shut for 3 frames (0.1 s): Godot's import drops a one-frame spike (seen 30 Nov)
for f, yaw, blink, tail in ((0, 0, 0, 0), (20, 0, 0, 0), (28, 28, 0, 0), (40, 28, 0, 0), (41, 28, 1, 0), (43, 28, 1, 0), (44, 28, 0, 0),
                            (62, 28, 0, 0), (70, -18, 0, 0), (76, -18, 0, 8), (80, -18, 0, 0), (88, -18, 0, 0), (89, -18, 1, 0),
                            (91, -18, 1, 0), (92, -18, 0, 0), (104, -18, 0, 0), (112, 0, 0, 0), (120, 0, 0, 0)):
    breathe = 1.2 * math.sin(f / 120 * 2 * math.pi * 3)
    k.append((f, merge(PERCH, look(yaw), lids(blink), {'body': {'r': [('x', breathe)]}, 'tail': {'r': [('x', -tail)]}})))
clips['perch_idle_loop'] = (k, True)

# head-turn poses (one frame each, for an additive blend or a BlendSpace2D); the head bone can also be driven
for nm, yaw, pitch in (('look_left', 70, 0), ('look_right', -70, 0), ('look_up', 0, -35), ('look_down', 0, 40)):
    p = merge(PERCH, look(yaw, pitch))
    clips[nm] = ([(0, p), (1, p)], False)

# peck (1.2 s)
DOWN = {'body': {'r': [('x', 20)]}, 'neck': {'r': [('x', 36)]}, 'head': {'r': [('x', 26)]}, 'tail': {'r': [('x', -10)]}}
DOWN2 = {'body': {'r': [('x', 23)]}, 'neck': {'r': [('x', 42)]}, 'head': {'r': [('x', 31)]}, 'tail': {'r': [('x', -12)]}}
clips['peck'] = ([(0, PERCH), (8, merge(PERCH, DOWN)), (10, merge(PERCH, DOWN2)), (13, merge(PERCH, DOWN)),
                  (16, merge(PERCH, DOWN2)), (19, merge(PERCH, DOWN)), (28, PERCH), (36, PERCH)], False)

# hop forward 0.12 m (root motion on 'root')
CROUCH = {'root': {'t': (0, -0.012, 0)}, 'body': {'r': [('x', 10)]}}
clips['hop'] = ([(0, PERCH), (4, merge(PERCH, CROUCH)), (8, merge(PERCH, {'root': {'t': (0, 0.05, 0.06)}, 'body': {'r': [('x', -6)]}},
                 both({'wing_L': {'r': [('z', 14)]}}))), (12, merge(PERCH, {'root': {'t': (0, -0.008, 0.12)}, 'body': {'r': [('x', 6)]}})),
                 (18, merge(PERCH, {'root': {'t': (0, 0, 0.12)}}))], False)

# fly: flap loop (0.3 s) and glide loop (2 s); the bird's origin stays where it is (the game moves it)
UP = merge(TUCK, stroke(52, 28, 14), {'body': {'r': [('x', -4)]}})
DN = merge(TUCK, stroke(-42, 0, -10), {'body': {'r': [('x', 3)]}, 'tail': {'r': [('x', 4)]}})
MID = merge(TUCK, stroke(5, 10, 0))
clips['flap_loop'] = ([(0, UP), (5, DN), (9, UP)], True)
gk = []
for f in range(0, 61, 10):
    roll = 5 * math.sin(f / 60 * 2 * math.pi)
    gk.append((f, merge(TUCK, stroke(4 + 2 * math.cos(f / 60 * 4 * math.pi), 4, -3), {'body': {'r': [('z', roll)]}, 'tail': {'r': [('y', -roll * 1.5)]}})))
clips['glide_loop'] = (gk, True)

# take off: from the perch to the first upstroke (0.8 s), rising 0.55 m and 0.55 m forward
clips['takeoff'] = ([(0, PERCH), (5, merge(PERCH, {'root': {'t': (0, -0.014, 0)}, 'body': {'r': [('x', 18)]}})),
                     (9, merge(stroke(60, 30, 20), {'root': {'t': (0, 0.07, 0.05)}, 'body': {'r': [('x', -10)]}})),
                     (12, merge(DN, {'root': {'t': (0, 0.16, 0.12)}})), (15, merge(UP, {'root': {'t': (0, 0.24, 0.2)}})),
                     (18, merge(DN, {'root': {'t': (0, 0.33, 0.3)}})), (21, merge(UP, {'root': {'t': (0, 0.43, 0.42)}})),
                     (24, merge(UP, {'root': {'t': (0, 0.55, 0.55)}}))], False)

# land: from a glide 0.45 m up and 0.6 m back onto the perch (0.9 s)
FLARE = merge(stroke(35, -10, 18), {'body': {'r': [('x', -28)]}, 'tail': {'r': [('x', 22)]}})
clips['land'] = ([(0, merge(TUCK, stroke(4, 4, -3), {'root': {'t': (0, 0.45, -0.6)}})),
                  (8, merge(FLARE, both({'leg_L': {'r': [('x', 40)]}}), {'root': {'t': (0, 0.22, -0.26)}})),
                  (12, merge(stroke(-20, 0, -8), {'body': {'r': [('x', -18)]}, 'root': {'t': (0, 0.08, -0.08)}})),
                  (16, merge(stroke(30, 10, 10), {'body': {'r': [('x', -8)]}, 'root': {'t': (0, -0.01, 0)}})),
                  (22, merge(PERCH, {'body': {'r': [('x', 6)]}})), (27, PERCH)], False)

# the story clip: the head turns right round, the eye goes green, no blink (1.6 s), then holds (loop)
def turned(a, g, up=0.0):
    return merge(PERCH, {'head': {'r': [('y', a)]}, 'neck': {'t': (0, up, 0)}}, green(g))
clips['watch_turn'] = ([(0, PERCH), (5, turned(18, 0)), (11, turned(22, 0, 0.004)), (17, turned(96, 0, 0.006)),
                        (22, turned(102, 0, 0.006)), (29, turned(170, 0, 0.006)), (32, turned(178, 1, 0.006)),
                        (40, turned(180, 1, 0.006)), (48, turned(180, 1, 0.006))], False)
hk = []
for f, j in ((0, 0), (9, 1.5), (17, -1.0), (31, 2.0), (39, -1.5), (48, 0)):
    hk.append((f, merge(turned(180 + j, 1, 0.006), {'body': {'r': [('x', j * 0.3)]}})))
clips['watch_hold_loop'] = (hk, True)
clips['watch_return'] = ([(0, turned(180, 1, 0.006)), (6, turned(176, 0, 0.006)), (20, turned(-8, 0)), (26, PERCH)], False)

for nm, (keys, cyc) in clips.items():
    make_action(arm, nm, keys, REST_Q, cyclic=cyc)
set_pose(arm, {}, REST_Q)
print('CLIPS', len(clips), sorted(clips))

# ------------------------------------------------------------------ export near
def export(path, objs, anim):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_texcoords=True,
              export_normals=True, export_materials='EXPORT', export_image_format='NONE', export_apply=False)
    if anim:
        kw.update(export_animations=True, export_animation_mode='ACTIONS', export_skins=True, export_force_sampling=True,
                  export_frame_step=1, export_anim_single_armature=True)
    else:
        kw.update(export_animations=False, export_skins=False)
    bpy.ops.export_scene.gltf(**kw)
    print('WROTE', path)


export(os.path.join(OUT, 'bird_near.glb'), [arm, near], True)

# ------------------------------------------------------------------ VAT for the far / flock mesh
VAT_CLIPS = ['flap_loop', 'glide_loop', 'perch_idle_loop', 'peck']
dg = bpy.context.evaluated_depsgraph_get()
frames, table = [], {}
for nm in VAT_CLIPS:
    act = bpy.data.actions[nm]
    arm.animation_data.action = act
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    loop = nm.endswith('_loop')
    last = f1 if not loop else f1 - 1
    table[nm] = [len(frames), last - f0 + 1, 30.0]
    for f in range(f0, last + 1):
        scn.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = far.evaluated_get(dg)
        me = ev.to_mesh()
        frames.append([(v.co.x, v.co.z, -v.co.y) for v in me.vertices])
        ev.to_mesh_clear()
arm.animation_data.action = None
import numpy as np
A = np.array(frames, np.float64)      # rows, verts, 3
lo, hi = A.reshape(-1, 3).min(0) - 1e-4, A.reshape(-1, 3).max(0) + 1e-4
W, H = VAT_W, 1
assert A.shape[1] <= W, 'more far vertices than VAT columns'
while H < len(frames): H *= 2
img = np.zeros((H, W, 4), np.float32); img[..., 3] = 1
img[:len(frames), :A.shape[1], :3] = (A - lo) / (hi - lo)
im = bpy.data.images.new('vat', W, H, alpha=True, float_buffer=False)
im.colorspace_settings.name = 'Non-Color'
im.pixels.foreach_set(img[::-1].reshape(-1).tolist())         # Blender images are stored bottom row first
im.filepath_raw = os.path.join(OUT, 'bird_vat.png'); im.file_format = 'PNG'; im.save()
json.dump({'width': W, 'height': H, 'verts': int(A.shape[1]), 'min': lo.tolist(), 'max': hi.tolist(), 'clips': table,
           'rows_used': len(frames), 'fps': 30}, open(os.path.join(OUT, 'bird_vat.json'), 'w'), indent=1)
print('VAT', W, H, 'rows', len(frames), 'verts', A.shape[1], 'range', (hi - lo).round(3).tolist())

# the far mesh as a static glb (no skin; UV2 = its VAT column)
far.modifiers.clear(); far.parent = None; far.vertex_groups.clear()
export(os.path.join(OUT, 'bird_far.glb'), [far], False)
if os.environ.get('BLEND_OUT'):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['BLEND_OUT'])
