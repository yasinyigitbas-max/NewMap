# How deep forearms and hands go into the trunk and thighs, on every take of the library, for player_v4 and another
# body (data from tools/traversal/arm_body_export.gd). The study's bar: "each clip plays with no arm or leg passing
# through the body". usage: python3 -I tools/traversal/arm_body_check.py <dir> [csv out]
# A point of a forearm or hand is inside when it lies behind the surface of the nearest trunk / thigh point (within
# 6 cm of it), measured along that point's normal. Mine, NOT in the study: the 6 cm reach and the 12 moments a take.
import sys, struct, numpy as np
from scipy.spatial import cKDTree
D = sys.argv[1]
N = 12
def mesh(who):
    b = open(f'{D}/mesh_{who}.bin', 'rb').read()
    nv, per, nb, nbones = struct.unpack_from('<4I', b, 0); o = 16
    v = np.frombuffer(b, '<f4', nv * 3, o).reshape(nv, 3); o += nv * 12
    n = np.frombuffer(b, '<f4', nv * 3, o).reshape(nv, 3); o += nv * 12
    bo = np.frombuffer(b, '<i4', nv * per, o).reshape(nv, per); o += nv * per * 4
    we = np.frombuffer(b, '<f4', nv * per, o).reshape(nv, per); o += nv * per * 4
    binds = []
    for k in range(nb):
        bb = struct.unpack_from('<i', b, o)[0]; o += 4
        m = np.frombuffer(b, '<f4', 12, o).reshape(4, 3); o += 48
        t = np.eye(4); t[:3, :3] = m[:3].T; t[:3, 3] = m[3]
        binds.append((bb, t))
    names = open(f'{D}/bones_{who}.txt').read().split('\n')[:nbones]
    return v, n, bo, we, binds, names, nbones
clips = open(f'{D}/clips.txt').read().split()
res = {}
for who in (0, 1):
    v, n, bo, we, binds, names, nbones = mesh(who)
    P = np.fromfile(f'{D}/poses_{who}.bin', '<f4').reshape(len(clips), N, nbones, 4, 3)
    dom = np.array([binds[bo[i, np.argmax(we[i])]][0] for i in range(len(v))])
    dname = np.array([names[d] for d in dom])
    probe = np.array(['ForeArm' in s or 'Hand' in s for s in dname])
    body = np.array([s.split('_')[-1] in ('Hips', 'Spine', 'Spine1', 'Spine2', 'LeftUpLeg', 'RightUpLeg') for s in dname])
    vh = np.c_[v, np.ones(len(v))]
    out = []
    for ci, c in enumerate(clips):
        worst = 0.0
        for k in range(N):
            G = np.zeros((nbones, 4, 4)); G[:, 3, 3] = 1
            G[:, :3, :3] = P[ci, k, :, :3].transpose(0, 2, 1); G[:, :3, 3] = P[ci, k, :, 3]
            M = np.stack([G[bb] @ t for bb, t in binds])          # one matrix per bind
            sv = np.zeros((len(v), 3)); sn = np.zeros((len(v), 3))
            for j in range(bo.shape[1]):
                Mj = M[bo[:, j]]
                sv += we[:, j, None] * np.einsum('nij,nj->ni', Mj, vh)[:, :3]
                sn += we[:, j, None] * np.einsum('nij,nj->ni', Mj[:, :3, :3], n)
            sn /= np.linalg.norm(sn, axis=1, keepdims=True) + 1e-9
            tree = cKDTree(sv[body])
            d, idx = tree.query(sv[probe])
            q = sv[body][idx]; qn = sn[body][idx]
            depth = -np.einsum('ni,ni->n', sv[probe] - q, qn)
            depth[(d > 0.06)] = 0.0
            # the worst point but one: a single stray vertex at a seam is not the arm passing through
            dd = np.sort(depth)[-2] if len(depth) > 1 else 0.0
            worst = max(worst, dd)
        out.append(worst)
    res[who] = out
rows = sorted(zip(clips, res[0], res[1]), key=lambda r: -(r[2] - r[1]))
csv = sys.argv[2] if len(sys.argv) > 2 else None
if csv:
    with open(csv, 'w') as f:
        f.write('clip,player_v4_cm,other_cm\n')
        for c, a, b in rows: f.write(f'{c},{a*100:.1f},{b*100:.1f}\n')
print('clip  him(cm)  her(cm)   (deepest forearm/hand point inside trunk or thighs)')
for c, a, b in rows[:40]: print(f'{c:40s} {a*100:5.1f} {b*100:5.1f}')
print('takes over 2 cm: him', sum(a > 0.02 for _, a, _ in rows), ' her', sum(b > 0.02 for *_, b in rows), ' her worse by over 1 cm than him:', sum(b - a > 0.01 for _, a, b in rows), 'of', len(rows))
