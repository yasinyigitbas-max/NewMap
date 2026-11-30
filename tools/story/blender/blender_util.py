"""Small helpers shared by the story-art Blender builders (run inside Blender 5.3, background mode).
Game coordinates (x left/right, y up, z forward = the kit's +Z front) are converted to Blender's (x, -z, y) here, so
the glTF exporter (+Y up) writes them back as game coordinates."""
import bpy, bmesh, math
from mathutils import Vector, Quaternion, Matrix


def G(p):
    """game (x, y, z) -> Blender (x, -z, y)"""
    return Vector((p[0], -p[2], p[1]))


def GQ(axis, deg):
    """A rotation about a game axis ('x', 'y', 'z' or a game vector), as a Blender quaternion."""
    a = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis] if isinstance(axis, str) else axis
    return Quaternion(G(a).normalized(), math.radians(deg))


def chain(*rots):
    """Compose rotations given as (axis, deg) pairs, applied first to last."""
    q = Quaternion()
    for ax, d in rots:
        q = GQ(ax, d) @ q
    return q


def mirror_rots(rots):
    """The same rotations for the other side (mirror across x = 0)."""
    return [(ax, d if ax == 'x' else -d) for ax, d in rots]


def mirror_vec(v):
    return (-v[0], v[1], v[2])


def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def new_mesh_object(name, verts, faces, uvs=None, uv2=None):
    """verts in game coords; faces = index tuples; uvs = per face list of (u, v) in IMAGE convention (v down)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([G(v) for v in verts], [], faces)
    me.validate()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if uvs is not None:
        uvl = me.uv_layers.new(name='UVMap')
        for poly, fuv in zip(me.polygons, uvs):
            for li, uv in zip(poly.loop_indices, fuv):
                uvl.data[li].uv = (uv[0], 1.0 - uv[1])
    if uv2 is not None:
        uvl2 = me.uv_layers.new(name='UV2')
        for poly, fuv in zip(me.polygons, uv2):
            for li, uv in zip(poly.loop_indices, fuv):
                uvl2.data[li].uv = (uv[0], 1.0 - uv[1])
    return ob


def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def set_pose(arm, pose, rest_q):
    """pose = {bone: {'r': [(axis, deg), ...] relative to the parent in game axes, 't': game vector (in the bone's
    rest frame, i.e. game axes at rest), 's': scale}}. Bones not named go back to rest."""
    for pb in arm.pose.bones:
        spec = pose.get(pb.name, {})
        R = rest_q[pb.name]
        L = chain(*spec.get('r', []))
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = R.inverted() @ L @ R
        t = spec.get('t', (0, 0, 0))
        pb.location = R.inverted() @ G(t)
        s = spec.get('s', 1.0)
        pb.scale = (s, s, s) if not isinstance(s, tuple) else s


def key_pose(arm, frame):
    for pb in arm.pose.bones:
        pb.keyframe_insert('rotation_quaternion', frame=frame)
        pb.keyframe_insert('location', frame=frame)
        pb.keyframe_insert('scale', frame=frame)


def lerp_pose(p0, p1, t):
    """Blend two poses (only for building in-between keys by hand where needed)."""
    out = {}
    for b in set(p0) | set(p1):
        a, c = p0.get(b, {}), p1.get(b, {})
        qa, qc = chain(*a.get('r', [])), chain(*c.get('r', []))
        q = qa.slerp(qc, t)
        ax, ang = q.to_axis_angle()
        gax = (ax.x, ax.z, -ax.y)
        ta, tc = Vector(a.get('t', (0, 0, 0))), Vector(c.get('t', (0, 0, 0)))
        out[b] = {'r': [(gax, math.degrees(ang))] if ang > 1e-6 else [], 't': tuple(ta.lerp(tc, t))}
    return out


def make_action(arm, name, keys, rest_q, cyclic=False):
    """keys = [(frame, pose dict)], frames at the scene rate (30). Creates the action, pushes it to its own NLA track."""
    ad = arm.animation_data or arm.animation_data_create()
    act = bpy.data.actions.new(name)
    ad.action = act
    for f, pose in keys:
        set_pose(arm, pose, rest_q)
        key_pose(arm, f)
    fcurves = []
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    fcurves.extend(bag.fcurves)
    except AttributeError:
        fcurves = list(act.fcurves)
    for fc in fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'
            kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
        if cyclic:
            m = fc.modifiers.new('CYCLES')
        fc.update()
    act.use_frame_range = True
    act.frame_range = (keys[0][0], keys[-1][0])
    track = ad.nla_tracks.new()
    track.name = name
    st = track.strips.new(name, int(keys[0][0]), act)
    track.mute = True
    ad.action = None
    return act
