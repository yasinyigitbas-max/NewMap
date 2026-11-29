"""install_car.py <game_dir> <id> [<lod_id> ...]: a car built by zh_build.py (+ zh_post.py, cut_doors.py, cabin_cube.py)
into the game's files, through Godot (mesh_pack.gd). Writes, in vehicles/models/:
  lod/<id>_q_body.res        the body with its cabin (metas: wheels, vtex)          - traffic near, CityCar
  lod/<id>_q.res             body and wheels in one mesh                            - traffic light tier
  lod/<id>_q_w0..3.res       the wheels, each about its hub
  lod/<id>_q_body_cut.res    the body with the door openings (metas: + doors, cabin) - CityCar with real doors
  lod/<id>_q_door_l/r.res    the doors, each in its hinge frame
  cartex/<id>_veh_albedo / _normal / _orm.png, cartex/<id>_cabin.png
More lod ids after the first get copies of the meshes (stern_g drives the volt_x model; the maps stay volt_x's)."""
import sys, os, json, shutil, subprocess, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import meshio
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
GODOT = os.environ.get('GODOT', '/opt/godot/Godot_v4.7.2-stable_linux.x86_64')
G, ID = sys.argv[1], sys.argv[2]
ALSO = sys.argv[3:]
info = json.load(open(os.path.join(G, ID + '_info.json')))
LOD = os.path.join(ROOT, 'vehicles/models/lod')
CTX = os.path.join(ROOT, 'vehicles/models/cartex')
# a throw-away Godot project to run mesh_pack.gd in
P = tempfile.mkdtemp()
open(os.path.join(P, 'project.godot'), 'w').write('config_version=5\n[application]\nconfig/name="pack"\n')
shutil.copy(os.path.join(HERE, 'mesh_pack.gd'), P)
os.makedirs(os.path.join(P, 'o'))
meta = {'vtex': True, 'wheels': info['wheels']}
mp = os.path.join(G, ID + '_meta.json')
json.dump(meta, open(mp, 'w'))


def pack(src, name, extra=()):
    r = subprocess.run([GODOT, '--headless', '--path', P, '-s', 'mesh_pack.gd', '--', src, 'res://o/' + name + '.res', *extra, '--tangents'],
                       capture_output=True, text=True, timeout=240)
    line = [l for l in r.stdout.split('\n') if 'PACKED' in l]
    if not line:
        raise SystemExit('pack failed: %s\n%s' % (name, r.stdout[-800:] + r.stderr[-800:]))
    print(line[0][:140])


# body + wheels merged (the light tier): wheels moved to their hubs
j, B, I = meshio.read(os.path.join(G, ID + '_body'))
rows = [B]
for k, w in enumerate(info['wheels']):
    lo = os.path.join(G, '%s_w%d_lo' % (ID, k))     # (the light tier: the ~120-triangle wheels when the build made them)
    _, W, _ = meshio.read(lo if os.path.exists(lo + '.json') else os.path.join(G, '%s_w%d' % (ID, k)))
    W = W.copy(); W[:, 0:3] += np.array(w['center'], np.float32)
    W[:, 12] = 10.0 + k; W[:, 13] = 0.0     # (UV2.x = 10 + wheel: traffic_car.gdshader spins it about its hub at 22-85 m)
    rows.append(W)
Q = np.concatenate(rows)
meshio.write(os.path.join(G, ID + '_q'), Q, np.arange(len(Q)), {'metas': {}, 'format': 0})
pack(os.path.join(G, ID + '_body'), ID + '_q_body', ['--meta=' + mp])
pack(os.path.join(G, ID + '_q'), ID + '_q', ['--meta=' + mp])
for k in range(len(info['wheels'])):
    pack(os.path.join(G, '%s_w%d' % (ID, k)), '%s_q_w%d' % (ID, k))
cut = os.path.join(G, 'cut')
# (29 Nov) the windows of the CityCar meshes as their own surface (see-through on the car the player drives): a triangle is
# glass when its colour map's alpha there is the glass mask (0.5); they go last, mesh_pack's --glass_from makes them surface 1
from PIL import Image
ALB = np.asarray(Image.open(os.path.join(G, 'tex', ID + '_veh_albedo.png')).convert('RGBA'))[..., 3].astype(np.float32) / 255
def glass_last(prefix):
    j2, V2, I2 = meshio.read(prefix)
    T = V2[I2].reshape(-1, 3, V2.shape[1])
    uv = T[:, :, 10:12].mean(1)
    h, w = ALB.shape
    a = ALB[np.clip((uv[:, 1] % 1) * h, 0, h - 1).astype(int), np.clip((uv[:, 0] % 1) * w, 0, w - 1).astype(int)]
    g = (a > 0.3) & (a < 0.7)
    # (a window pane with another one straight in front of it, a pane inside the door: two layers of glass read near black
    # once glass is see-through) the inner layer is dropped
    gi = np.where(g)[0]
    C = T[gi, :, 0:3].mean(1)
    N = np.cross(T[gi, 1, 0:3] - T[gi, 0, 0:3], T[gi, 2, 0:3] - T[gi, 0, 0:3])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    N *= np.sign((N * T[gi, :, 3:6].mean(1)).sum(1))[:, None]          # (outwards: as the vertex normals point)
    drop = np.zeros(len(gi), bool)
    for k in range(len(gi)):
        d = C - C[k]
        along = d @ N[k]
        side = np.linalg.norm(d - np.outer(along, N[k]), axis=1)
        drop[k] = np.any((along > 0.02) & (along < 0.4) & (side < 0.2) & ((N @ N[k]) > 0.7))
    keep = np.ones(len(T), bool); keep[gi[drop]] = False
    g = g & keep
    T = np.concatenate([T[~g & keep], T[g]])
    out = prefix + '_gl'
    meshio.write(out, T.reshape(-1, V2.shape[1]), np.arange(len(T) * 3), j2)
    return out, int((~g & keep).sum()) * 3, int(g.sum())
if os.path.exists(os.path.join(cut, ID + '_doors.json')):
    for src, dst, extra in ((ID + '_body', ID + '_q_body_cut', [os.path.join(cut, ID + '_doors.json'), '--meta=' + mp]),
                            (ID + '_door_l', ID + '_q_door_l', []), (ID + '_door_r', ID + '_q_door_r', [])):
        p2, k, ng = glass_last(os.path.join(cut, src))
        pack(p2, dst, extra + (['--glass_from=%d' % k] if ng else []))
        print('  ', dst, 'glass triangles', ng)
    for nm in json.load(open(os.path.join(cut, ID + '_doors.json'))).get('parts', {}):   # (the crash parts, about their pivots)
        pack(os.path.join(cut, '%s_part_%s' % (ID, nm)), '%s_q_part_%s' % (ID, nm))
for lid in [ID] + ALSO:
    for f in os.listdir(os.path.join(P, 'o')):
        shutil.copy(os.path.join(P, 'o', f), os.path.join(LOD, f.replace(ID + '_', lid + '_', 1)))
for k in ('albedo', 'normal', 'orm'):
    shutil.copy(os.path.join(G, 'tex', '%s_veh_%s.png' % (ID, k)), os.path.join(CTX, '%s_veh_%s.png' % (ID, k)))
# (29 Nov, Yasin: "white patches on the red cars") the colour map's alpha is the paint mask, not transparency: Godot's
# default import (process/fix_alpha_border) painted every alpha-0 texel - the black trim beside the paint - with the
# paint's grey. Its import keeps the texels as they are
imp = os.path.join(CTX, '%s_veh_albedo.png.import' % ID)
if os.path.exists(imp):
    t = open(imp).read().replace('process/fix_alpha_border=true', 'process/fix_alpha_border=false')
    if 'process/fix_alpha_border=false' not in t:
        t = t.rstrip('\n') + '\nprocess/fix_alpha_border=false\n'
else:   # (the trim sheet's own import, which has it already: VRAM-compressed, mipmaps)
    tp = open(os.path.join(CTX, 'trim_albedo.png.import')).read()
    t = '[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\nmetadata={\n"vram_texture": true\n}\n\n' + tp[tp.index('[params]'):]
open(imp, 'w').write(t)
shutil.rmtree(P)
print('INSTALLED', ID, ALSO)
