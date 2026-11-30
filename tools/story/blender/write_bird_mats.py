"""Writes the birds' two ShaderMaterials from bird_vat.json (the VAT box and clip rows change with every build).
  python3 tools/story/blender/write_bird_mats.py assets/story/birds"""
import json, sys, os
D = sys.argv[1]
R = 'res://assets/story/birds/'
v = json.load(open(os.path.join(D, 'bird_vat.json')))
order = ['flap_loop', 'glide_loop', 'perch_idle_loop', 'peck']
st = [float(v['clips'][k][0]) for k in order]
ln = [float(v['clips'][k][1]) for k in order]
f = lambda xs: ', '.join('%.6f' % x for x in xs)
open(os.path.join(D, 'bird_mat.tres'), 'w').write(f'''[gd_resource type="ShaderMaterial" load_steps=3 format=3]

[ext_resource type="Shader" path="{R}bird.gdshader" id="1"]
[ext_resource type="Texture2D" path="{R}bird_atlas.png" id="2"]

[resource]
shader = ExtResource("1")
shader_parameter/atlas = ExtResource("2")
shader_parameter/glow = 2.5
''')
open(os.path.join(D, 'bird_flock_mat.tres'), 'w').write(f'''[gd_resource type="ShaderMaterial" load_steps=4 format=3]

[ext_resource type="Shader" path="{R}bird_flock.gdshader" id="1"]
[ext_resource type="Texture2D" path="{R}bird_atlas.png" id="2"]
[ext_resource type="Texture2D" path="{R}bird_vat.png" id="3"]

[resource]
shader = ExtResource("1")
shader_parameter/atlas = ExtResource("2")
shader_parameter/vat = ExtResource("3")
shader_parameter/vat_min = Vector3({f(v['min'])})
shader_parameter/vat_max = Vector3({f(v['max'])})
shader_parameter/clip_start = Vector4({f(st)})
shader_parameter/clip_len = Vector4({f(ln)})
shader_parameter/fps = 30.0
shader_parameter/vat_w = {float(v['width'])}
shader_parameter/orbit_radius = 8.0
shader_parameter/flap_glide_period = 7.0
''')
print('MATS written', st, ln)
