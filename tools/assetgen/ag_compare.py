"""assetgen: compare two builds of the same models, vertex by vertex.
    python tools/assetgen/ag_compare.py <dir A> <dir B>
For every <name>/<name>.glb found in both: triangle and vertex counts, surface area, and for each vertex of B the vertex
of A at the same place with the same uv (within 0.2 mm and 0.0002): how far its normal, colour (the baked shade),
tangent and strip differ. Used once to prove the no-Blender build against the Blender build (regress/README.md).
What it cannot see: which way a many-cornered face was cut into triangles (the area is the same either way)."""
import glob, os, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ag_mesh


def load(path):
    _, pr = ag_mesh.read_glb(path); A = pr[0]['attrs']; I = pr[0]['index'].reshape(-1, 3)
    P = A['POSITION'].astype(np.float64); area = 0.5 * np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1).sum()
    return A, I, area


def main(a, b):
    tot = dict(models=0, tris_diff=0, verts_a=0, verts_b=0, unmatched=0, n_bad=0, c_bad=0, t_bad=0, s_bad=0); worst = dict(n=0.0, c=0.0, t=0.0, area=0.0); csum = 0.0; cn = 0
    for ga in sorted(glob.glob(os.path.join(a, '**', '*.glb'), recursive=True)):
        if ga.endswith('_col.glb'): continue
        gb = os.path.join(b, os.path.relpath(ga, a))
        if not os.path.exists(gb): print('only in A:', ga); continue
        A, IA, areaA = load(ga); B, IB, areaB = load(gb); tot['models'] += 1
        tot['tris_diff'] += abs(len(IA) - len(IB)); tot['verts_a'] += len(A['POSITION']); tot['verts_b'] += len(B['POSITION'])
        worst['area'] = max(worst['area'], abs(areaA - areaB) / max(areaA, 1e-9))
        ka = np.hstack([A['POSITION'], A['TEXCOORD_0']]).astype(np.float64); kb = np.hstack([B['POSITION'], B['TEXCOORD_0']]).astype(np.float64)
        near = cKDTree(ka).query_ball_point(kb, 3e-4)
        for i, cand in enumerate(near):
            if not cand: tot['unmatched'] += 1; continue
            cand = np.array(cand)
            d = np.abs(A['NORMAL'][cand] - B['NORMAL'][i]).max(1) + np.abs(A['COLOR_0'][cand] - B['COLOR_0'][i]).max(1) + np.abs(A['TANGENT'][cand] - B['TANGENT'][i]).max(1) * 0.01
            j = cand[int(d.argmin())]
            dn = float(np.abs(A['NORMAL'][j] - B['NORMAL'][i]).max()); dc = float(np.abs(A['COLOR_0'][j] - B['COLOR_0'][i]).max()); dt = float(np.abs(A['TANGENT'][j] - B['TANGENT'][i]).max())
            ds = float(np.abs(A['TEXCOORD_1'][j] - B['TEXCOORD_1'][i]).max()) if 'TEXCOORD_1' in A and 'TEXCOORD_1' in B else 0.0
            tot['n_bad'] += dn > 0.01; tot['c_bad'] += dc > 0.005; tot['t_bad'] += dt > 0.02; tot['s_bad'] += ds > 1e-5
            worst['n'] = max(worst['n'], dn); worst['c'] = max(worst['c'], dc); worst['t'] = max(worst['t'], dt); csum += dc; cn += 1
    print('models %(models)d  triangle count differences %(tris_diff)d  vertices A %(verts_a)d B %(verts_b)d  B vertices with no partner in A %(unmatched)d' % tot)
    print('surface area: worst difference %.6f %%' % (worst['area'] * 100))
    print('normals over 0.01 apart: %d (worst %.4f)   colours over 0.005 apart: %d (worst %.4f, mean %.6f)   tangents over 0.02 apart: %d (worst %.3f)   strips apart: %d'
          % (tot['n_bad'], worst['n'], tot['c_bad'], worst['c'], csum / max(cn, 1), tot['t_bad'], worst['t'], tot['s_bad']))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
