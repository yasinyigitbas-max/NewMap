"""Writes a tiny inherited scene (.tscn text) on top of a glb: the root's scale and a few property overrides on nodes
inside it. Packing an instanced glb with editable children from GDScript copies the whole mesh, skin and clips into the
.tscn (~240 KB each, 30 Nov); this writes only what changes, so the scene follows the glb when it is rebuilt.
  python3 tools/story/build/write_inherited.py <out.tscn> <res://...glb> <root name> <scale> ["node/path|prop|value" ...]"""
import sys
out, glb, name, scale = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
lines = ['[gd_scene load_steps=2 format=3]', '', '[ext_resource type="PackedScene" path="%s" id="1"]' % glb, '',
         '[node name="%s" instance=ExtResource("1")]' % name]
if scale != 1.0:
    lines.append('transform = Transform3D(%g, 0, 0, 0, %g, 0, 0, 0, %g, 0, 0, 0)' % (scale, scale, scale))
by_node = {}
for o in sys.argv[5:]:
    path, prop, val = o.split('|')
    by_node.setdefault(path, []).append((prop, val))
for path, props in by_node.items():
    parent, _, node = path.rpartition('/')
    lines += ['', '[node name="%s" parent="%s"]' % (node, parent or '.')]
    lines += ['%s = %s' % (p, v) for p, v in props]
open(out, 'w').write('\n'.join(lines) + '\n')
print('SCENE', out)
