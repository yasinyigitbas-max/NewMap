"""recut_doors.py <id> [<id> ...] [--also=<lod_id>:<id>]: cut a car's doors again from its INSTALLED meshes (29 Nov).

The car's build sources (zh_build.py's Blender output) are not in the repository; the installed CityCar meshes hold all of
them but the crash parts: the cut body (vehicles/models/lod/<id>_q_body_cut.res) and the two doors (<id>_q_door_l/r.res,
each in its hinge's frame). The faces cut_doors.py added (the door's inner card and edge strip, the body's jamb) all carry
one dark texel (the same UV and UV2 on every corner): they are dropped, the doors moved back by their hinges, and the
result is the body cut_doors.py once read, less the crash parts (already apart, installed as they were). Then:
cut_doors.py on it (its rules of today), the windows split out as install_car.py does (glass_last), and mesh_pack.gd
writes the three meshes back with the metas they had (wheels, vtex, parts; doors and cabin from the new cut).

  python3 tools/vehicles_doors/recut_doors.py volt_x sakura --also=stern_g:volt_x
Needs: godot on the PATH (headless), PIL, numpy. The work files go to OUT/recut/<id>/ (not kept)."""
import sys, os, json, re, shutil, subprocess
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import meshio
import cut_doors
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
LOD = os.path.join(ROOT, 'vehicles/models/lod')
CTX = os.path.join(ROOT, 'vehicles/models/cartex')
GODOT = os.environ.get('GODOT', 'godot')
UV, UV2 = 10, 12


def godot(*args):
    r = subprocess.run([GODOT, '--headless', '--path', ROOT, '-s', *args], capture_output=True, text=True, timeout=600)
    out = r.stdout + r.stderr
    if 'DUMPED' not in out and 'PACKED' not in out:
        raise SystemExit('godot failed: %s\n%s' % (' '.join(args), out[-1500:]))
    return [l for l in out.split('\n') if 'DUMPED' in l or 'PACKED' in l][0]


def dump(res, prefix):
    return godot('res://tools/vehicles_doors/mesh_dump_all.gd', '--', res, prefix)


def vec3s(s):
    return [[float(x) for x in m.split(',')] for m in re.findall(r'Vector3\(([^)]*)\)', s)]


def glass_last(prefix, alb):
    """install_car.py's: the windows last (surface 1), an inner pane straight behind another dropped"""
    j2, V2, I2 = meshio.read(prefix)
    T = V2[I2].reshape(-1, 3, V2.shape[1])
    uv = T[:, :, 10:12].mean(1)
    h, w = alb.shape
    a = alb[np.clip((uv[:, 1] % 1) * h, 0, h - 1).astype(int), np.clip((uv[:, 0] % 1) * w, 0, w - 1).astype(int)]
    g = (a > 0.3) & (a < 0.7)
    gi = np.where(g)[0]
    C = T[gi, :, 0:3].mean(1)
    N = np.cross(T[gi, 1, 0:3] - T[gi, 0, 0:3], T[gi, 2, 0:3] - T[gi, 0, 0:3])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    N *= np.sign((N * T[gi, :, 3:6].mean(1)).sum(1))[:, None]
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


def recut(cid):
    W = os.path.join(ROOT, 'OUT', 'recut', cid)
    shutil.rmtree(W, ignore_errors=True)
    os.makedirs(os.path.join(W, 'cut')); os.makedirs(os.path.join(W, 'tex'))
    for k in ('body_cut', 'door_l', 'door_r'):
        print(' ', dump('res://vehicles/models/lod/%s_q_%s.res' % (cid, k), os.path.join(W, 'in_' + k)))
    jb, VB, IB = meshio.read(os.path.join(W, 'in_body_cut'))
    hinges = {}
    m = re.search(r'"l":\s*\{\s*"hinge":\s*Vector3\(([^)]*)\)', jb['metas']['doors'])
    hinges['l'] = [float(x) for x in m.group(1).split(',')]
    m = re.search(r'"r":\s*\{\s*"hinge":\s*Vector3\(([^)]*)\)', jb['metas']['doors'])
    hinges['r'] = [float(x) for x in m.group(1).split(',')]
    rows = []
    dropped = 0
    for k, h in (('body_cut', None), ('door_l', hinges['l']), ('door_r', hinges['r'])):
        j, V, I = meshio.read(os.path.join(W, 'in_' + k))
        T = V[I].reshape(-1, 3, V.shape[1]).copy()
        uv = T[:, :, UV:UV2 + 2]
        added = np.abs(uv - uv[:, :1]).max(axis=(1, 2)) < 1e-6      # (cut_doors.py's own faces: one texel on every corner)
        dropped += int(added.sum())
        T = T[~added]
        if h is not None:
            T[:, :, 0:3] += np.array(h, np.float32)
        rows.append(T)
    S = np.concatenate(rows)
    metas = {k: v for k, v in jb['metas'].items() if k in ('vtex', 'wheels', 'parts')}
    meshio.write(os.path.join(W, cid + '_body'), S.reshape(-1, S.shape[2]), np.arange(len(S) * 3), {'metas': metas, 'format': jb['format']})
    # the front hubs, for an outline borrowed from another car ('like' in doors_zh.json)
    allc = json.load(open(os.path.join(HERE, 'doors_zh.json')))
    for other in set([cid] + [allc[cid].get('like')] if 'like' in allc.get(cid, {}) else [cid]):
        jo = json.load(open(os.path.join(W, 'in_body_cut.json'))) if other == cid else None
        if jo is None:
            od = os.path.join(W, 'other_' + other)
            dump('res://vehicles/models/lod/%s_q_body_cut.res' % other, od)
            jo = json.load(open(od + '.json'))
        wheels = []
        for wm in re.finditer(r'"center":\s*Vector3\(([^)]*)\),\s*"radius":\s*([0-9.eE+-]+)', jo['metas']['wheels']):
            wheels.append({'center': [float(x) for x in wm.group(1).split(',')], 'radius': float(wm.group(2))})
        json.dump({'wheels': wheels}, open(os.path.join(W, other + '_info.json'), 'w'))
    shutil.copy(os.path.join(CTX, cid + '_veh_albedo.png'), os.path.join(W, 'tex', cid + '_veh_albedo.png'))
    print('  put back together: %d triangles (the cut\'s own %d faces dropped)' % (len(S), dropped))
    cut_doors.main(os.path.join(W, cid + '_body'), os.path.join(W, 'cut'), cid)
    alb = np.asarray(Image.open(os.path.join(CTX, cid + '_veh_albedo.png')).convert('RGBA'))[..., 3].astype(np.float32) / 255
    cut = os.path.join(W, 'cut')
    for src, dst, extra in ((cid + '_body', cid + '_q_body_cut', [os.path.join(cut, cid + '_doors.json')]),
                            (cid + '_door_l', cid + '_q_door_l', []), (cid + '_door_r', cid + '_q_door_r', [])):
        if 'door' in src:      # (a door keeps no metas but its glass surface, as installed)
            jd = json.load(open(os.path.join(cut, src + '.json'))); jd['metas'] = {}; json.dump(jd, open(os.path.join(cut, src + '.json'), 'w'))
        p2, k, ng = glass_last(os.path.join(cut, src), alb)
        print(' ', godot('res://tools/vehicles_doors/mesh_pack.gd', '--', p2, 'res://vehicles/models/lod/%s.res' % dst, *extra,
                         *(['--glass_from=%d' % k] if ng else []), '--tangents')[:150])


if __name__ == '__main__':
    also = [a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--also=')]
    for cid in [a for a in sys.argv[1:] if not a.startswith('--')]:
        print('==', cid)
        recut(cid)
    for pair in also:
        lid, cid = pair.split(':')
        for k in ('q_body_cut', 'q_door_l', 'q_door_r'):
            shutil.copy(os.path.join(LOD, '%s_%s.res' % (cid, k)), os.path.join(LOD, '%s_%s.res' % (lid, k)))
        print('== %s: a copy of %s' % (lid, cid))
