"""Sets a glb's Godot import options for the story art: external material(s), no auto LODs / tangents / shadow meshes,
Per-clip import settings are NOT written: Godot then expands them into ~1 MB of defaults per glb. Godot's glTF
import drops position keys that move less than ~5 mm whatever the optimizer says (seen 30 Nov on the bird's blink), so
small moves are made with bone scale or rotation in the builders instead.
  python3 tools/story/blender/set_glb_import.py <file.glb.import> <material name>=<res path> [...]"""
import sys, re, json
fn = sys.argv[1]
mats, clips = {}, []
for a in sys.argv[2:]:
    if a.startswith('--clips='):
        clips = [c for c in a[8:].split(',') if c]
    else:
        k, v = a.split('=', 1); mats[k] = v
s = open(fn).read()
def setp(k, v):
    global s
    s, n = re.subn(r'^%s=.*$' % re.escape(k), '%s=%s' % (k, v), s, flags=re.M)
    assert n == 1, k
# animation/remove_immutable_tracks=false: a track that does not change in a clip (the bird's folded wings in perch_idle,
# the puddle's size in puddle_loop) must stay in the clip; without it the AnimationMixer fills the bone from its cache
# of the first clip it played (seen 30 Nov: the puddle showed melt's first frame while playing puddle_loop).
for k, v in (('meshes/generate_lods', 'false'), ('meshes/ensure_tangents', 'false'), ('meshes/create_shadow_meshes', 'false'),
             ('animation/remove_immutable_tracks', 'false')):
    setp(k, v)
sub = {}
if mats:
    sub['materials'] = {k: {'use_external/enabled': True, 'use_external/path': v} for k, v in mats.items()}
if clips:
    an = {}
    for c in clips:
        for nm in {c, re.sub(r'[-_](loop|cycle)$', '', c)}:
            an[nm] = {'optimizer/enabled': False, 'compression/enabled': False}
    sub['animations'] = an
setp('_subresources', json.dumps(sub))
open(fn, 'w').write(s)
print('IMPORT set', fn, list(mats), len(clips), 'clips')
