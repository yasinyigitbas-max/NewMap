#!/usr/bin/env python3
"""Ground holes, bare patches, overlaps and the collision under the feet (30 Nov, package D of reports/PLAYTEST_R11.md).
Measures only; changes nothing. Reads the folder tools/city/audit/ground_tris_dump.gd wrote, rasterizes the drawn
ground and the ground collision from straight above (ground_raster.c, 0.25 m grid by default) and reports:
  HOLES     points with no piece ground, enclosed by piece ground on every side within a small patch (<= MAX_HOLE m2):
            the land shows through ("patches with no material", Yasin, shots 24 / 25)
  BARE      points whose top ground triangle has a material with no albedo texture
  OVERLAP   points where two different layout rows both have ground within 0.3 m of the top: two pieces' ground in the
            same place (shot 09, "a park built inside a tennis court") - per pair of pieces, area
  COLGAP    per point: drawn top height minus collision top height (> 2 cm: feet sink; < -2 cm: feet float); points
            with drawn ground and no collision under them at all
Usage: python3 -I tools/city/audit/ground_holes.py <dump dir> <raster binary> [--step=0.25] [--json=out.json]
What it cannot see: buildings, props, rooms (their floors are measured by tests/city_kit/test_room_floors.gd); a hole
under a prop or a building that covers it; ground of pieces that are not in city_grid_layout.json.
"""
import json, os, subprocess, sys
import numpy as np

MAX_HOLE = 400.0      # m2: a bigger opening is a gap between districts (the land on purpose), not a hole


def label(mask):
    """4-connected components of a boolean grid (no scipy here): returns labels (0 = background) and the count."""
    h, w = mask.shape
    lab = np.zeros((h, w), np.int32)
    n = 0
    # run-based union-find over rows
    parent = [0]

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    prev_runs = []
    for j in range(h):
        row = mask[j]
        if not row.any():
            prev_runs = []
            continue
        d = np.diff(np.concatenate(([0], row.view(np.int8), [0])))
        starts = np.nonzero(d == 1)[0]; ends = np.nonzero(d == -1)[0]
        runs = []
        pi = 0
        for s, e in zip(starts, ends):
            ids = []
            while pi < len(prev_runs) and prev_runs[pi][1] <= s:
                pi += 1
            k = pi
            while k < len(prev_runs) and prev_runs[k][0] < e:
                ids.append(prev_runs[k][2]); k += 1
            if ids:
                r0 = find(ids[0])
                for o in ids[1:]:
                    ro = find(o)
                    if ro != r0: parent[ro] = r0
                lid = r0
            else:
                n += 1; parent.append(n); lid = n
            lab[j, s:e] = lid
            runs.append((s, e, lid))
        prev_runs = runs
    roots = np.array([find(i) for i in range(len(parent))], np.int32)
    lab = roots[lab]
    uniq, inv = np.unique(lab, return_inverse=True)
    lab = inv.reshape(lab.shape).astype(np.int32)
    if uniq[0] != 0: lab += 1
    return lab, len(uniq) - (1 if uniq[0] == 0 else 0)


def raster(rbin, d, kind, x0, z0, st, nx, nz):
    pre = os.path.join(d, 'r_' + kind)
    subprocess.run([rbin, os.path.join(d, kind + '.f32'), os.path.join(d, kind + '_meta.i32'), str(x0), str(z0), str(st), str(nx), str(nz), pre], check=True)
    Y = np.fromfile(pre + '_y.f32', np.float32).reshape(nz, nx)
    R = np.fromfile(pre + '_row.i32', np.int32).reshape(nz, nx)
    M = np.fromfile(pre + '_mat.i32', np.int32).reshape(nz, nx)
    R2 = np.fromfile(pre + '_row2.i32', np.int32).reshape(nz, nx)
    return Y, R, M, R2


def main():
    d, rbin = sys.argv[1], sys.argv[2]
    st = 0.25; jout = None
    for a in sys.argv[3:]:
        if a.startswith('--step='): st = float(a[7:])
        if a.startswith('--json='): jout = a[7:]
    pieces = json.load(open(os.path.join(d, 'pieces.json')))
    mats = json.load(open(os.path.join(d, 'mats.json')))
    t = np.fromfile(os.path.join(d, 'draw.f32'), np.float32).reshape(-1, 9)
    x0 = float(np.floor(t[:, 0::3].min())) - 2; x1 = float(np.ceil(t[:, 0::3].max())) + 2
    z0 = float(np.floor(t[:, 2::3].min())) - 2; z1 = float(np.ceil(t[:, 2::3].max())) + 2
    del t
    nx = int((x1 - x0) / st) + 1; nz = int((z1 - z0) / st) + 1
    print('GRID x %.0f..%.0f z %.0f..%.0f step %.2f (%d x %d)' % (x0, x1, z0, z1, st, nx, nz))
    Y, R, M, R2 = raster(rbin, d, 'draw', x0, z0, st, nx, nz)
    CY, CR, _, _ = raster(rbin, d, 'col', x0, z0, st, nx, nz)
    res = {'grid': [x0, z0, st, nx, nz]}
    cell = st * st
    has = ~np.isnan(Y)
    # ---- holes: empty points in small enclosed patches
    lab, n = label(~has)
    sizes = np.bincount(lab.ravel())
    touch = np.zeros(len(sizes), bool)
    for e in (lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]): touch[np.unique(e)] = True
    holes = []
    for k in range(1, len(sizes)):
        a = sizes[k] * cell
        if touch[k] or a > MAX_HOLE: continue
        jj, ii = np.nonzero(lab == k) if a > 50 else (None, None)
        holes.append(k)
    hole_mask = np.isin(lab, holes) if holes else np.zeros_like(has)
    hj, hi = np.nonzero(hole_mask)
    hole_list = []
    if len(hj):
        hl = lab[hj, hi]
        for k in np.unique(hl):
            sel = hl == k
            cx = x0 + hi[sel].mean() * st; cz = z0 + hj[sel].mean() * st
            # the rows round it
            jm, im = int(hj[sel].mean()), int(hi[sel].mean())
            win = R[max(0, jm - 20):jm + 20, max(0, im - 20):im + 20]
            rows = sorted(set(int(r) for r in np.unique(win) if r >= 0))
            hole_list.append({'x': round(cx, 1), 'z': round(cz, 1), 'm2': round(float(sel.sum() * cell), 2), 'around': [pieces[r]['piece'] for r in rows][:6]})
    hole_list.sort(key=lambda h: -h['m2'])
    res['holes'] = hole_list
    print('HOLES %d enclosed patches with no ground, %.1f m2 in all (each <= %.0f m2)' % (len(hole_list), sum(h['m2'] for h in hole_list), MAX_HOLE))
    for h in hole_list[:40]: print('  hole %.2f m2 at (%.1f, %.1f) among %s' % (h['m2'], h['x'], h['z'], ', '.join(h['around'])))
    # ---- bare: top triangle's material has no texture
    bare_ids = [i for i, m in enumerate(mats) if m['tex'] == '']
    bare = has & np.isin(M, bare_ids)
    res['bare_m2'] = float(bare.sum() * cell)
    byrow = {}
    if bare.any():
        rr = R[bare]
        for r, c in zip(*np.unique(rr, return_counts=True)): byrow[pieces[int(r)]['piece']] = byrow.get(pieces[int(r)]['piece'], 0) + float(c * cell)
    res['bare_by_piece'] = byrow
    print('BARE %.1f m2 of ground whose material has no texture; materials with none: %s' % (res['bare_m2'], [mats[i]['key'] for i in bare_ids]))
    for p, a in sorted(byrow.items(), key=lambda x: -x[1])[:20]: print('  bare %.1f m2 in %s' % (a, p))
    # ---- overlaps between two pieces' ground
    ov = has & (R2 >= 0) & (R2 != R)
    pairs = {}
    if ov.any():
        a = R[ov]; b = R2[ov]
        key = np.minimum(a, b).astype(np.int64) * 100000 + np.maximum(a, b)
        for k, c in zip(*np.unique(key, return_counts=True)):
            pa, pb = pieces[int(k // 100000)]['piece'], pieces[int(k % 100000)]['piece']
            if pa == pb: continue
            jj, ii = np.nonzero(ov & (np.minimum(R, R2) == k // 100000) & (np.maximum(R, R2) == k % 100000))
            pairs['%s | %s' % (pa, pb)] = {'m2': round(float(c * cell), 1), 'x': round(float(x0 + ii.mean() * st), 1), 'z': round(float(z0 + jj.mean() * st), 1)}
    res['overlaps'] = pairs
    big = {k: v for k, v in pairs.items() if v['m2'] >= 1.0}
    print('OVERLAP %d pairs of pieces with ground in the same place (>= 1 m2: %d), %.1f m2 in all' % (len(pairs), len(big), sum(v['m2'] for v in pairs.values())))
    for k, v in sorted(big.items(), key=lambda x: -x[1]['m2'])[:40]: print('  overlap %.1f m2 %s near (%.1f, %.1f)' % (v['m2'], k, v['x'], v['z']))
    # ---- collision under the drawn ground
    both = has & ~np.isnan(CY)
    dy = (Y - CY)[both]
    nocol = has & np.isnan(CY)
    res['col'] = {'points': int(both.sum()), 'sink_gt2cm': int((dy > 0.02).sum()), 'float_gt2cm': int((dy < -0.02).sum()),
                  'max_sink': float(dy.max()) if dy.size else 0.0, 'max_float': float(-dy.min()) if dy.size else 0.0,
                  'no_collision_m2': float(nocol.sum() * cell), 'mean_abs_cm': float(np.abs(dy).mean() * 100) if dy.size else 0.0}
    c = res['col']
    print('COLGAP %d points with drawn ground and collision: %d with the collision > 2 cm under the drawn ground (largest %.3f m), %d > 2 cm over it (largest %.3f m), mean |d| %.2f cm; %.1f m2 of drawn ground with no ground collision under it'
          % (c['points'], c['sink_gt2cm'], c['max_sink'], c['float_gt2cm'], c['max_float'], c['mean_abs_cm'], c['no_collision_m2']))
    if c['sink_gt2cm']:
        sel = both & ((Y - CY) > 0.02)
        rr = R[sel]
        byr = {}
        for r, cc in zip(*np.unique(rr, return_counts=True)): byr[pieces[int(r)]['piece']] = byr.get(pieces[int(r)]['piece'], 0) + float(cc * cell)
        res['col']['sink_by_piece'] = byr
        for p, a in sorted(byr.items(), key=lambda x: -x[1])[:20]: print('  collision under the drawn ground: %.1f m2 in %s' % (a, p))
    if nocol.any():
        rr = R[nocol]; byn = {}
        for r, cc in zip(*np.unique(rr, return_counts=True)): byn[pieces[int(r)]['piece']] = byn.get(pieces[int(r)]['piece'], 0) + float(cc * cell)
        res['col']['nocol_by_piece'] = byn
        for p, a in sorted(byn.items(), key=lambda x: -x[1])[:20]: print('  drawn ground with no collision: %.1f m2 in %s' % (a, p))
    if jout: json.dump(res, open(jout, 'w'), indent=1)
    np.save(os.path.join(d, 'holes_mask.npy'), hole_mask)


if __name__ == '__main__':
    main()
