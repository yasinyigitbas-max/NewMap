"""Tree crowns (30 Nov 2026, branch claude/loving-dirac-jq9k3m; docs/TREE_ARTIST_BRIEF.md, reports/TREE CROWNS.md).

Shared by make_crowns.py (builds the solid-crown models) and crown_stats.py (counts cards, layers and triangles).
Reads and writes the kit's .glb files (one mesh, one primitive, like every kit plant) and rasterizes a model
on the CPU (orthographic, with the atlas page's real alpha) to count how many cut-out layers a view shades.
Plain numpy + Pillow; run with python3 -I from the repo root.
"""
import json, struct, os
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
FOL = os.path.join(ROOT, 'assets', 'coronado_kit', 'foliage')
ATLAS = os.path.join(ROOT, 'assets', 'coronado_kit', 'atlases')

# ---------------------------------------------------------------- glb in / out
_CT = {5126: ('f', 4), 5123: ('H', 2), 5125: ('I', 4), 5121: ('B', 1)}
_NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def glb_load(path):
    b = open(path, 'rb').read()
    assert b[:4] == b'glTF', path
    off = 12; js = None; bin_ = None
    while off < len(b):
        ln, ty = struct.unpack_from('<II', b, off); off += 8
        ch = b[off:off + ln]; off += ln
        if ty == 0x4E4F534A: js = json.loads(ch)
        elif ty == 0x004E4942: bin_ = ch
    return js, bin_


def _acc(js, bin_, i):
    a = js['accessors'][i]; bv = js['bufferViews'][a['bufferView']]
    fmt, sz = _CT[a['componentType']]; n = _NC[a['type']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = bv.get('byteStride', sz * n)
    dt = np.dtype('<' + fmt)
    if stride == sz * n:
        out = np.frombuffer(bin_, dtype=dt, count=a['count'] * n, offset=o).reshape(a['count'], n)
    else:
        out = np.stack([np.frombuffer(bin_, dtype=dt, count=n, offset=o + k * stride) for k in range(a['count'])])
    out = out.astype(np.float64 if fmt == 'f' else np.int64)
    if a.get('normalized') and fmt != 'f':
        out = out / float((1 << (8 * sz)) - 1)
    return out if n > 1 else out[:, 0]


def read_model(path):
    """The model's one primitive: dict of numpy arrays P N UV T C idx, plus the material and image uris."""
    js, bin_ = glb_load(path)
    assert len(js['meshes']) == 1 and len(js['meshes'][0]['primitives']) == 1, path
    pr = js['meshes'][0]['primitives'][0]; at = pr['attributes']
    m = {'P': _acc(js, bin_, at['POSITION']), 'N': _acc(js, bin_, at['NORMAL']), 'UV': _acc(js, bin_, at['TEXCOORD_0'])}
    m['T'] = _acc(js, bin_, at['TANGENT']) if 'TANGENT' in at else None
    m['C'] = _acc(js, bin_, at['COLOR_0']) if 'COLOR_0' in at else None
    m['idx'] = _acc(js, bin_, pr['indices']).astype(np.int64)
    m['material'] = js['materials'][pr['material']]
    m['images'] = [i.get('uri') for i in js.get('images', [])]
    m['name'] = js['nodes'][0].get('name', '')
    return m


def write_model(path, node_name, prims):
    """prims: list of dicts {P, N, UV, T (or None), C (or None), idx, material (glTF material dict), images}.
    Textures are referenced by the same relative uris as the source (one image list for the file)."""
    images = []
    for pr in prims:
        for u in pr['images']:
            if u not in images: images.append(u)
    blob = bytearray(); views = []; accs = []

    def add(arr, ctype, typ, target=None, minmax=False):
        arr = np.ascontiguousarray(arr)
        data = arr.astype('<f4' if ctype == 5126 else '<u4').tobytes()
        while len(blob) % 4: blob.append(0)
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(data)} | ({'target': target} if target else {}))
        blob.extend(data)
        a = {'bufferView': len(views) - 1, 'componentType': ctype, 'count': int(arr.shape[0]), 'type': typ}
        if minmax:
            a['min'] = [float(x) for x in arr.min(0)]; a['max'] = [float(x) for x in arr.max(0)]
        accs.append(a)
        return len(accs) - 1

    gl_prims = []; mats = []
    for pr in prims:
        at = {'POSITION': add(pr['P'], 5126, 'VEC3', 34962, True), 'NORMAL': add(pr['N'], 5126, 'VEC3', 34962), 'TEXCOORD_0': add(pr['UV'], 5126, 'VEC2', 34962)}
        if pr.get('T') is not None: at['TANGENT'] = add(pr['T'], 5126, 'VEC4', 34962)
        if pr.get('C') is not None: at['COLOR_0'] = add(pr['C'], 5126, 'VEC4', 34962)
        ind = add(np.asarray(pr['idx']).reshape(-1), 5125, 'SCALAR', 34963)
        mat = json.loads(json.dumps(pr['material']))
        remap = {i: images.index(u) for i, u in enumerate(pr['images'])}
        for k in ('baseColorTexture',):
            if k in mat.get('pbrMetallicRoughness', {}): mat['pbrMetallicRoughness'][k]['index'] = remap[mat['pbrMetallicRoughness'][k]['index']]
        if 'normalTexture' in mat: mat['normalTexture']['index'] = remap[mat['normalTexture']['index']]
        mats.append(mat)
        gl_prims.append({'attributes': at, 'indices': ind, 'material': len(mats) - 1})
    js = {'asset': {'version': '2.0', 'generator': 'coronado make_crowns.py'}, 'scene': 0, 'scenes': [{'nodes': [0]}],
          'nodes': [{'name': node_name, 'mesh': 0}], 'meshes': [{'name': node_name, 'primitives': gl_prims}],
          'materials': mats, 'images': [{'uri': u} for u in images],
          'textures': [{'source': i} for i in range(len(images))],
          'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    jb = json.dumps(js, separators=(',', ':')).encode()
    while len(jb) % 4: jb += b' '
    while len(blob) % 4: blob.append(0)
    out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(jb) + 8 + len(blob))
    out += struct.pack('<II', len(jb), 0x4E4F534A) + jb + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob)
    open(path, 'wb').write(out)


# ---------------------------------------------------------------- atlas
_alpha_cache = {}


def atlas_rgba(uri_from_foliage):
    p = os.path.normpath(os.path.join(FOL, uri_from_foliage))
    if p not in _alpha_cache:
        _alpha_cache[p] = np.asarray(Image.open(p).convert('RGBA')).astype(np.float32) / 255.0
    return _alpha_cache[p]


def components(idx, nv):
    """connected pieces of a mesh (a leaf card, a branch, the trunk): component id per triangle"""
    par = np.arange(nv)

    def f(x):
        r = x
        while par[r] != r: r = par[r]
        while par[x] != r:
            par[x], x = r, par[x]
        return r
    for t in idx.reshape(-1, 3):
        a = f(t[0])
        for v in t[1:]:
            b = f(v)
            if b != a: par[b] = a
    roots = np.array([f(i) for i in range(nv)])
    tri = idx.reshape(-1, 3)
    _, comp = np.unique(roots[tri[:, 0]], return_inverse=True)
    return comp


def tri_areas(P, tri):
    return 0.5 * np.linalg.norm(np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]), axis=1)


# ---------------------------------------------------------------- the CPU rasterizer
def view_basis(az_deg, el_deg):
    """orthographic view: direction the camera looks along (d), screen right (r) and up (u)"""
    az = np.radians(az_deg); el = np.radians(el_deg)
    d = np.array([np.sin(az) * np.cos(el), -np.sin(el), -np.cos(az) * np.cos(el)])     # el > 0: looking down
    wup = np.array([0.0, 1.0, 0.0]) if abs(el_deg) < 89 else np.array([0.0, 0.0, -1.0])
    r = np.cross(d, wup); r /= np.linalg.norm(r)
    u = np.cross(r, d)
    return d, r, u


def raster(P, tri, UV, alpha_img, view, res=0.05, bounds=None, tri_tag=None):
    """Rasterize triangles orthographically. Returns per fragment: pixel index, depth, alpha pass (bool), tag;
    and the grid shape. alpha_img None: every fragment passes (solid)."""
    d, r, u = view
    X = P @ r; Y = P @ u; Z = P @ d
    if bounds is None:
        bounds = (X.min() - res, Y.min() - res, X.max() + res, Y.max() + res)
    x0, y0, x1, y1 = bounds
    W = int(np.ceil((x1 - x0) / res)); H = int(np.ceil((y1 - y0) / res))
    pix = []; dep = []; ok = []; tag = []
    if alpha_img is not None:
        ah, aw = alpha_img.shape[:2]
    for ti, t in enumerate(tri):
        xs = (X[t] - x0) / res; ys = (Y[t] - y0) / res
        ix0 = max(int(np.floor(xs.min())), 0); ix1 = min(int(np.ceil(xs.max())), W - 1)
        iy0 = max(int(np.floor(ys.min())), 0); iy1 = min(int(np.ceil(ys.max())), H - 1)
        if ix1 < ix0 or iy1 < iy0: continue
        gx, gy = np.meshgrid(np.arange(ix0, ix1 + 1) + 0.5, np.arange(iy0, iy1 + 1) + 0.5)
        gx = gx.ravel(); gy = gy.ravel()
        den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(den) < 1e-12: continue
        l0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
        l1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
        l2 = 1.0 - l0 - l1
        m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        if not m.any(): continue
        l0 = l0[m]; l1 = l1[m]; l2 = l2[m]
        px = (gy[m].astype(np.int64)) * W + gx[m].astype(np.int64)
        z = l0 * Z[t[0]] + l1 * Z[t[1]] + l2 * Z[t[2]]
        if alpha_img is not None:
            uv = np.outer(l0, UV[t[0]]) + np.outer(l1, UV[t[1]]) + np.outer(l2, UV[t[2]])
            tx = np.clip((uv[:, 0] * aw).astype(np.int64), 0, aw - 1); ty = np.clip((uv[:, 1] * ah).astype(np.int64), 0, ah - 1)
            a = alpha_img[ty, tx] >= 0.5
        else:
            a = np.ones(len(px), bool)
        pix.append(px); dep.append(z); ok.append(a); tag.append(np.full(len(px), ti if tri_tag is None else tri_tag[ti]))
    if not pix:
        e = np.zeros(0)
        return e.astype(np.int64), e, e.astype(bool), e.astype(np.int64), (H, W), bounds
    return np.concatenate(pix), np.concatenate(dep), np.concatenate(ok), np.concatenate(tag), (H, W), bounds


VIEWS = [(a, 0.0) for a in range(0, 360, 45)] + [(20.0, 35.0), (200.0, 35.0), (0.0, -70.0), (130.0, -55.0)]
VIEW_NAMES = ['side %d' % a for a in range(0, 360, 45)] + ['above 35 a', 'above 35 b', 'below 70', 'below 55']
