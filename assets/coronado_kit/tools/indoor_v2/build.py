"""blender -b -P build.py -- <set> <out_dir> [name ...] [--compare <old_dir> <png>]
Builds the set's props (shared.py ...) into <out_dir>/prop_<name>_clean_near.glb and prop_<name>_col.glb; prints the
triangles against each one's cap. With --compare: a picture of each old prop (from <old_dir>) beside its new one."""
import bpy, sys, os, importlib, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iv2
importlib.reload(iv2)
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
cmp = None
if '--compare' in argv:
    i = argv.index('--compare'); cmp = (argv[i + 1], argv[i + 2]); argv = argv[:i]
setname, out = argv[0], argv[1]
only = argv[2:]
mod = importlib.import_module(setname)
names = only or list(mod.PROPS)
report = []
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
for nm in names:
    fn, cap, mount = mod.PROPS[nm]
    p = iv2.P(nm, seed=sum(map(ord, nm)))
    fn(p)
    ob = p.finish(wall=(mount == 'wall'))
    me = ob.data; me.calc_loop_triangles()
    t = len(me.loop_triangles)
    iv2.export_near(ob, os.path.join(out, 'prop_%s_clean_near.glb' % nm))
    iv2.export_col(p.col_mesh(), os.path.join(out, 'prop_%s_col.glb' % nm))
    lo = [min((v.co[k] for v in me.vertices)) for k in range(3)]; hi = [max((v.co[k] for v in me.vertices)) for k in range(3)]
    report.append((nm, t, cap))
    print('BUILT %-20s tris %4d / %4d %s  x %.3f..%.3f  y %.3f..%.3f  z %.3f..%.3f' % (nm, t, cap, 'OK' if t <= cap else 'OVER CAP',
          lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    bpy.data.objects.remove(ob)

if cmp:
    old_dir, png = cmp
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'
    sc.render.resolution_x, sc.render.resolution_y = 900, 560
    def setup():
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        sc.world = bpy.data.worlds.get('W') or bpy.data.worlds.new('W'); sc.world.use_nodes = True
        sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.70, 0.73, 0.78, 1); sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.8
        sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 3.0; sun.angle = 0.2
        so = bpy.data.objects.new('s', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(48), 0, math.radians(-32))
    for nm in names:
        setup()
        boxes = []
        for k, f in enumerate((os.path.join(old_dir, 'prop_%s_clean_near.glb' % nm), os.path.join(out, 'prop_%s_clean_near.glb' % nm))):
            before = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=f)
            obs = [o for o in bpy.data.objects if o not in before]
            bpy.context.view_layer.update()
            ms = [o for o in obs if o.type == 'MESH']
            pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
            lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
            boxes.append((obs, lo, hi))
        w = max(b[2].x - b[1].x for b in boxes); gap = max(0.25, 0.25 * w)
        for k, (obs, lo, hi) in enumerate(boxes):
            dx = (-1 if k == 0 else 1) * ((w + gap) / 2) - (lo.x + hi.x) / 2
            for o in obs:
                if o.parent is None:
                    o.location.x += dx
        bpy.context.view_layer.update()
        H = max(b[2].z for b in boxes); D = max(b[2].y - b[1].y for b in boxes)
        bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0)); g = bpy.context.active_object
        gm = bpy.data.materials.get('g') or bpy.data.materials.new('g'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.5, 0.49, 0.47, 1); g.data.materials.append(gm)
        cd = bpy.data.cameras.new('c'); cd.lens = 50
        cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
        span = max(2 * w + gap, H * 1.6, 0.6)
        tgt = Vector((0, 0, H * 0.45))
        d = Vector((0.35, -1.0, 0.55)).normalized()
        cam.location = tgt + d * (span * 1.25 + D); cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(png, 'cmp_%s.png' % nm)
        bpy.ops.render.render(write_still=True)
        print('COMPARE', nm)
