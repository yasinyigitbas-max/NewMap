#!/usr/bin/env python3
"""The holes fx_holes left (30 Nov, package D of reports/PLAYTEST_R11.md, problem 24: Yasin, "there are patches with no
material like those connections between kerbs and zebra crossings", shots 24 / 25).
fx_holes (28 Nov, tools/city/fill/fill_holes.py) filled the holes on a 0.5 m grid; ground_holes.py on a 0.25 m grid
still finds 267 enclosed patches with no piece ground (139.8 m2): thin wedges where a kerb return meets a block's or a
crossing's ground, seams between streets and blocks. This writes, for every such patch not under a building and not
within 3 m of the sea, the plan of its fill: its 0.25 m cells (as runs along x), the height of each run (the
neighbours' ground carried in, then 1 cm under it, so where the fill reaches under a neighbour that neighbour is the
one seen) and its material (the commonest ground round it; paint, kerbs, walls and tactile strips never). It decides
nothing else; tools/city/pilot/pieces/fx_holes_d.gd builds it.
Usage: python3 -I tools/city/audit/holes_fill_plan.py <dump dir> <bld dump dir> <out json> <ground_raster binary>
"""
import json, os, sys
import numpy as np

NO_COPY = ('g_white', 'g_yellow', 'g_tactile', 'g_curb', 'g_wall')


def main():
    d, db, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    rep = json.load(open(os.path.join(d, 'report.json')))
    x0, z0, st, nx, nz = rep['grid']
    mats = json.load(open(os.path.join(d, 'mats.json')))
    Y = np.fromfile(os.path.join(d, 'r_draw_y.f32'), np.float32).reshape(nz, nx)
    M = np.fromfile(os.path.join(d, 'r_draw_mat.i32'), np.int32).reshape(nz, nx)
    holes = np.load(os.path.join(d, 'holes_mask.npy'))
    bmask = np.zeros((nz, nx), bool)
    for b in json.load(open(os.path.join(db, 'bld.json'))):
        i0 = max(0, int((b[1] - x0) / st)); i1 = min(nx, int((b[3] - x0) / st) + 1)
        j0 = max(0, int((b[2] - z0) / st)); j1 = min(nz, int((b[4] - z0) / st) + 1)
        bmask[j0:j1, i0:i1] = True
    t = np.load('map_dc/coronado/city_kit/zoning/terrain_grid.npz')
    SEA = t['sea'].astype(bool); tu0 = float(t['u0']); tv0 = float(t['v0']); ts = float(t['step'])
    jj, ii = np.nonzero(holes)
    keep = ~bmask[jj, ii]
    # 3 m from the sea: the sea node nearest each cell, and the ring round it
    fx = np.round((x0 + ii * st - tu0) / ts).astype(int); fz = np.round((z0 + jj * st - tv0) / ts).astype(int)
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            keep &= ~SEA[np.clip(fz + dz, 0, SEA.shape[0] - 1), np.clip(fx + dx, 0, SEA.shape[1] - 1)]
    jj, ii = jj[keep], ii[keep]
    if len(jj) == 0:
        json.dump({'grid': [x0, z0, st], 'runs': []}, open(outp, 'w')); print('PLAN 0 cells'); return
    # (the 0.25 m points miss a wedge's thin tail: each patch is measured again on a FINE grid, in a window round it, from
    # the triangles there, and every enclosed empty point of the window is filled)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from ground_holes import label
    allowed = np.array([not any(m['key'].endswith(n + '.tres') for n in NO_COPY) for m in mats] + [False])
    import subprocess, tempfile
    FINE = 0.05
    T = np.fromfile(os.path.join(d, 'draw.f32'), np.float32).reshape(-1, 9)
    TM = np.fromfile(os.path.join(d, 'draw_meta.i32'), np.int32).reshape(-1, 2)
    tx0 = T[:, 0::3].min(1); tx1 = T[:, 0::3].max(1); tz0 = T[:, 2::3].min(1); tz1 = T[:, 2::3].max(1)
    lab, _ = label(holes & ~bmask)
    comps = {}
    for j, i in zip(jj.tolist(), ii.tolist()): comps.setdefault(int(lab[j, i]), []).append((j, i))
    rbin = sys.argv[4] if len(sys.argv) > 4 else 'ground_raster'      # (the built ground_raster.c)
    tmp = tempfile.mkdtemp()
    hy = {}; hm = {}; done = set()
    for k, cl in comps.items():
        cj = np.array([c[0] for c in cl]); ci = np.array([c[1] for c in cl])
        wx0 = x0 + ci.min() * st - 6.0; wx1 = x0 + ci.max() * st + 6.0; wz0 = z0 + cj.min() * st - 6.0; wz1 = z0 + cj.max() * st + 6.0
        if (round(wx0, 1), round(wz0, 1)) in done: continue
        sel = (tx1 > wx0) & (tx0 < wx1) & (tz1 > wz0) & (tz0 < wz1)
        T[sel].tofile(os.path.join(tmp, 't.f32')); TM[sel].tofile(os.path.join(tmp, 'm.i32'))
        fnx = int((wx1 - wx0) / FINE) + 1; fnz = int((wz1 - wz0) / FINE) + 1
        subprocess.run([rbin, os.path.join(tmp, 't.f32'), os.path.join(tmp, 'm.i32'), str(wx0), str(wz0), str(FINE), str(fnx), str(fnz), os.path.join(tmp, 'w')], check=True, stdout=subprocess.DEVNULL)
        fy = np.fromfile(os.path.join(tmp, 'w_y.f32'), np.float32).reshape(fnz, fnx)
        fm = np.fromfile(os.path.join(tmp, 'w_mat.i32'), np.int32).reshape(fnz, fnx)
        flab, _ = label(np.isnan(fy))
        border = set(np.unique(np.concatenate([flab[0], flab[-1], flab[:, 0], flab[:, -1]])).tolist())
        # the fine patches that hold one of this coarse patch's points
        want = set()
        for (j, i) in cl:
            fj = int(round((z0 + j * st - wz0) / FINE)); fi = int(round((x0 + i * st - wx0) / FINE))
            for dj in (-1, 0, 1):
                for di in (-1, 0, 1):
                    q = flab[min(max(fj + dj, 0), fnz - 1), min(max(fi + di, 0), fnx - 1)]
                    if q: want.add(int(q))
        if not want: continue
        hole = np.isin(flab, list(want))
        # (a crack on the fine grid can join the patch to the open land at the window's edge: only the patch's own
        # box, 1 m round it, is filled then)
        bz0 = int((z0 + cj.min() * st - 1.0 - wz0) / FINE); bz1 = int((z0 + cj.max() * st + 1.0 - wz0) / FINE) + 1
        bx0 = int((x0 + ci.min() * st - 1.0 - wx0) / FINE); bx1 = int((x0 + ci.max() * st + 1.0 - wx0) / FINE) + 1
        box = np.zeros_like(hole); box[max(0, bz0):bz1, max(0, bx0):bx1] = True
        hole &= box
        todo = set(zip(*[a.tolist() for a in np.nonzero(hole)]))
        wy = {}; wm = {}
        while todo:
            newy = {}; newm = {}
            for (j, i) in todo:
                ys = []; ms = []
                for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                    q = (j + dj, i + di)
                    if q in wy: ys.append(wy[q]); ms.append(wm[q])
                    elif q not in todo and 0 <= q[0] < fnz and 0 <= q[1] < fnx and not np.isnan(fy[q]):
                        ys.append(float(fy[q])); m = int(fm[q]); ms.append(m if allowed[m] else -1)
                if ys:
                    newy[(j, i)] = min(ys)
                    good = [m for m in ms if m >= 0]
                    newm[(j, i)] = max(set(good), key=good.count) if good else -1
            if not newy: break
            for q in newy: wy[q] = newy[q]; wm[q] = newm[q]; todo.discard(q)
        for (j, i), y in wy.items():
            key = (round(wz0 + j * FINE, 3), round(wx0 + i * FINE, 3))
            hy[key] = y; hm[key] = wm[(j, i)]
        done.add((round(wx0, 1), round(wz0, 1)))
    for k in list(hm):
        if hm[k] < 0:
            near = [hm[q] for q in hm if hm[q] >= 0 and abs(q[0] - k[0]) <= 0.5 and abs(q[1] - k[1]) <= 0.5]
            hm[k] = max(set(near), key=near.count) if near else 4      # (concrete)
    st = FINE; todo = set()
    # runs along x with the same height (to 5 mm) and material
    runs = []
    for (z, x) in sorted(hy):
        y = round(hy[(z, x)] - 0.01, 3); m = mats[hm[(z, x)]]['key']
        if runs and runs[-1][0] == z and abs(runs[-1][2] - x) < 1e-6 and runs[-1][3] == y and runs[-1][4] == m:
            runs[-1][2] = round(x + st, 3)
        else:
            runs.append([z, x, round(x + st, 3), y, m])
    out = {'step': st, 'note': 'runs [z, x from, x to, y, material]: points of a 0.05 m grid, each run one step deep (z - step/2 .. z + step/2)', 'runs': runs}
    json.dump(out, open(outp, 'w'))
    by = {}
    for r in runs: by[r[4].split('/')[-1]] = by.get(r[4].split('/')[-1], 0) + (r[2] - r[1]) * st
    print('PLAN %d cells (%.1f m2) in %d runs; by material %s; %d cells not reached' % (len(hy), len(hy) * st * st, len(runs), {k: round(v, 1) for k, v in by.items()}, len(todo)))


if __name__ == '__main__':
    main()
