"""Slim pilot (Yasin, 2 Dec 2026: "every asset needs to be reduced to half or quarter size ... drop ORM"):
blender -b -P tools/slim/slim.py -- <out_dir> <name>=<src> [...]
<src> is a kit .glb or a mesh_dump.gd prefix (a car .res dumped by tools/vehicles_doors/mesh_dump.gd, given as dump:<prefix>).
For each asset writes <out_dir>/<name>_<k>.bin/.json for k = full, half, quarter (the triangles at 100, 50, 25 %), in the
Godot frame: per vertex position xyz, normal xyz, uv xy, uv2 xy, colour rgba (14 float32), then int32 indices. Kit assets
also get <name>_<k>.glb (UV, vertex colour AO; the materials are made by the game, so the glb carries none).
How a mesh is halved: coplanar faces are merged first (flat walls lose nothing), then edge collapse takes it down to the
target; the normals come back from a 35 degree smoothing angle, so hard corners stay hard."""
import bpy, bmesh, sys, os, json, math
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
out = argv[0]
os.makedirs(out, exist_ok=True)
STEPS = (('full', 1.0), ('half', 0.5), ('quarter', 0.25))


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)


def load(src):
    clear()
    if src.startswith('dump:'):
        pre = src[5:]
        j = json.load(open(pre + '.json'))
        raw = open(pre + '.bin', 'rb').read()
        nv, ni = j['verts'], j['indices']
        V = np.frombuffer(raw, dtype=np.float32, count=nv * 14).reshape(nv, 14)
        I = np.frombuffer(raw, dtype=np.int32, count=ni, offset=nv * 56).reshape(-1, 3)
        P = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)
        me = bpy.data.meshes.new('m')
        me.from_pydata(P.tolist(), [], I[:, [0, 2, 1]].tolist())   # (Godot winds clockwise)
        uv = me.uv_layers.new(name='UV'); uv2 = me.uv_layers.new(name='UV2')
        li = np.array([l.vertex_index for l in me.loops])
        uv.data.foreach_set('uv', np.stack([V[li, 10], 1.0 - V[li, 11]], 1).ravel())     # (glTF / Godot v down; Blender up)
        uv2.data.foreach_set('uv', np.stack([V[li, 12], 1.0 - V[li, 13]], 1).ravel())
        N = np.stack([V[li, 3], -V[li, 5], V[li, 4]], 1)
        me.normals_split_custom_set(N.tolist())
        ob = bpy.data.objects.new('a', me); bpy.context.scene.collection.objects.link(ob)
        return ob
    bpy.ops.import_scene.gltf(filepath=src)
    ms = [o for o in bpy.data.objects if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in list(bpy.data.objects):
        if o != ob:
            bpy.data.objects.remove(o)
    return ob


def tris(ob):
    me = ob.data; me.calc_loop_triangles(); return len(me.loop_triangles)


def reduce(src_ob, ratio):
    ob = src_ob.copy(); ob.data = src_ob.data.copy(); bpy.context.scene.collection.objects.link(ob)
    if ratio >= 1.0:
        return ob
    target = tris(src_ob) * ratio
    bpy.context.view_layer.objects.active = ob
    # (0) weld: the glTF and the dumps come split at every UV seam, so each UV island is a loose piece and collapsing would
    # shrink each piece on its own (holes, panels turned to slivers). Welded, the seams are inside one surface and the
    # UVs stay per corner; the seams are marked so the planar step keeps them.
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(ob.data); bm.free()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.seams_from_islands(mark_seams=True, mark_sharp=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    # (1) merge coplanar faces that share UV islands and material: a flat wall of many triangles becomes few
    m = ob.modifiers.new('p', 'DECIMATE'); m.decimate_type = 'DISSOLVE'; m.angle_limit = math.radians(1.0)
    m.delimit = {'UV', 'MATERIAL', 'SEAM'}
    bpy.ops.object.modifier_apply(modifier='p')
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    have = tris(ob)
    if have > target:
        base = ob.data.copy()
        lo, hi, best = 0.0, 1.0, None
        for _ in range(14):   # (bisect the collapse ratio to land on the target)
            r = (lo + hi) / 2
            ob.data = base.copy()
            m = ob.modifiers.new('c', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = r; m.use_collapse_triangulate = True
            bpy.ops.object.modifier_apply(modifier='c')
            t = tris(ob)
            if t <= target:
                best = (r, ob.data.copy()); lo = r
            else:
                hi = r
            if t <= target and t > target * 0.97:
                break
        if best:
            ob.data = best[1]
    me = ob.data
    if me.has_custom_normals:
        bpy.context.view_layer.objects.active = ob
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    me.set_sharp_from_angle(angle=math.radians(35))
    return ob


def write(ob, path):
    me = ob.data
    me.calc_loop_triangles()
    lt = me.loop_triangles
    L = np.zeros(len(lt) * 3, dtype=np.int64); lt.foreach_get('loops', L)
    vi = np.array([me.loops[i].vertex_index for i in range(len(me.loops))])
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    cn = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)
    uvs = []
    for k in range(2):
        a = np.zeros(len(me.loops) * 2)
        if k < len(me.uv_layers):
            me.uv_layers[k].data.foreach_get('uv', a)
        uvs.append(a.reshape(-1, 2))
    col = np.ones((len(me.loops), 4))
    if me.color_attributes:
        ca = me.color_attributes[0]
        c = np.zeros(len(ca.data) * 4); ca.data.foreach_get('color', c); c = c.reshape(-1, 4)
        col = c[vi] if ca.domain == 'POINT' else c
    p = co[vi]
    rows = np.concatenate([
        np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1),
        np.stack([cn[:, 0], cn[:, 2], -cn[:, 1]], 1),
        np.stack([uvs[0][:, 0], 1.0 - uvs[0][:, 1]], 1),
        np.stack([uvs[1][:, 0], 1.0 - uvs[1][:, 1]], 1),
        col], 1).astype(np.float32)
    R = rows[L]
    key = np.round(R * 1e5).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    V = R[first]; I = inv.reshape(-1).astype(np.int32)
    # (Blender winds counter-clockwise seen from outside; Godot's front faces are clockwise)
    I = I.reshape(-1, 3)[:, [0, 2, 1]].ravel()
    open(path + '.bin', 'wb').write(V.tobytes() + I.tobytes())
    json.dump({'verts': int(len(V)), 'indices': int(len(I)), 'tris': int(len(I) // 3)}, open(path + '.json', 'w'))
    return len(I) // 3, len(V)


report = {}
for job in argv[1:]:
    name, src = job.split('=', 1)
    base = load(src)
    report[name] = {}
    for k, r in STEPS:
        ob = reduce(base, r)
        t, v = write(ob, os.path.join(out, '%s_%s' % (name, k)))
        if not src.startswith('dump:'):
            bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
            bpy.ops.export_scene.gltf(filepath=os.path.join(out, '%s_%s.glb' % (name, k)), use_selection=True,
                                      export_tangents=True, export_vertex_color='ACTIVE', export_materials='NONE')
        report[name][k] = {'tris': t, 'verts': v}
        print('SLIM %-12s %-8s tris %5d verts %5d' % (name, k, t, v))
        bpy.data.objects.remove(ob)
json.dump(report, open(os.path.join(out, 'report.json'), 'w'), indent=1)
