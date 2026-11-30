#!/usr/bin/env python3
"""Where the land shows through the city's ground (30 Nov, package D of reports/PLAYTEST_R11.md, problem 24: Yasin, "there
are patches with no material like those connections between kerbs and zebra crossings", shots 24 / 25).
Measures only. Reads what ground_holes.py left in the dump folder (r_draw_*: the top piece ground every 0.25 m,
holes_mask.npy) and the buildings' outlines (ground_tris_dump.gd --bld: bld.json), and the land
(zoning/terrain_grid.npz, 4 m nodes, read bilinearly as tools/city/audit/ground_check.py reads it). Reports:
  HOLE   enclosed patches with no piece ground (<= 400 m2), not under a building: the land shows there
  POKE   piece ground with the land more than 2 cm OVER it (sea cells skipped, not under a building): the land's
         untextured-looking surface covers the street there (a straight-edged dark patch)
Each as patches (4-connected, 0.25 m points) with their area, the middle and the pieces round it.
Usage: python3 -I tools/city/audit/ground_poke.py <dump dir> <bld dump dir> [--json=out.json] [--min=0.25]
Cannot see: the game's own land mesh (its triangles' diagonals differ from a bilinear read by up to a few cm on
slopes), props and decals that cover a patch, the far ground (only seen past 220 m).
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ground_holes import label   # noqa: E402

def main():
    d, db = sys.argv[1], sys.argv[2]
    jout = None; amin = 0.25
    for a in sys.argv[3:]:
        if a.startswith('--json='): jout = a[7:]
        if a.startswith('--min='): amin = float(a[6:])
    rep = json.load(open(os.path.join(d, 'report.json')))
    x0, z0, st, nx, nz = rep['grid']
    pieces = json.load(open(os.path.join(d, 'pieces.json')))
    Y = np.fromfile(os.path.join(d, 'r_draw_y.f32'), np.float32).reshape(nz, nx)
    R = np.fromfile(os.path.join(d, 'r_draw_row.i32'), np.int32).reshape(nz, nx)
    holes = np.load(os.path.join(d, 'holes_mask.npy'))
    # buildings
    bmask = np.zeros((nz, nx), bool)
    for b in json.load(open(os.path.join(db, 'bld.json'))):
        i0 = max(0, int((b[1] - x0) / st)); i1 = min(nx, int((b[3] - x0) / st) + 1)
        j0 = max(0, int((b[2] - z0) / st)); j1 = min(nz, int((b[4] - z0) / st) + 1)
        bmask[j0:j1, i0:i1] = True
    # land
    t = np.load('map_dc/coronado/city_kit/zoning/terrain_grid.npz')
    TH = t['heights'].astype(np.float32); SEA = t['sea'].astype(bool); tu0 = float(t['u0']); tv0 = float(t['v0']); ts = float(t['step'])
    res = {}
    out = {}
    for kind in ('HOLE', 'POKE'):
        if kind == 'HOLE':
            m = holes & ~bmask
        else:
            m = np.zeros((nz, nx), bool)
            xs = x0 + np.arange(nx) * st
            fx = (xs - tu0) / ts
            i = np.clip(np.floor(fx).astype(int), 0, TH.shape[1] - 2); ax = np.clip(fx - i, 0, 1)
            for j in range(nz):      # row by row (memory)
                row = Y[j]
                ok = ~np.isnan(row)
                if not ok.any(): continue
                fz = (z0 + j * st - tv0) / ts
                jj = int(np.clip(np.floor(fz), 0, TH.shape[0] - 2)); az = float(np.clip(fz - jj, 0, 1))
                h = (TH[jj, i] * (1 - ax) + TH[jj, i + 1] * ax) * (1 - az) + (TH[jj + 1, i] * (1 - ax) + TH[jj + 1, i + 1] * ax) * az
                sea = SEA[int(np.clip(round(fz), 0, SEA.shape[0] - 1)), np.clip(np.round(fx).astype(int), 0, SEA.shape[1] - 1)]
                m[j] = ok & ~sea & (h - row > 0.02)
            m &= ~bmask
        lab, n = label(m)
        jj, ii = np.nonzero(lab)
        lst = []
        if len(jj):
            hl = lab[jj, ii]
            cnt = np.bincount(hl); sx = np.bincount(hl, ii); sz = np.bincount(hl, jj)
            for k in np.nonzero(cnt)[0]:
                a = float(cnt[k] * st * st)
                if a < amin: continue
                im, jm = int(sx[k] / cnt[k]), int(sz[k] / cnt[k])
                win = R[max(0, jm - 12):jm + 12, max(0, im - 12):im + 12]
                rows = sorted(set(int(r) for r in np.unique(win) if r >= 0))
                lst.append({'x': round(x0 + im * st, 1), 'z': round(z0 + jm * st, 1), 'm2': round(a, 2), 'around': [pieces[r]['piece'] for r in rows][:6]})
        lst.sort(key=lambda h: -h['m2'])
        out[kind] = lst
        tot = float(m.sum() * st * st)
        print('%s %d patches of %.2f m2 or more, %.1f m2 in all (all sizes: %.1f m2)' % (kind, len(lst), amin, sum(h['m2'] for h in lst), tot))
        for h in lst[:60]: print('  %s %.2f m2 at (%.1f, %.1f) among %s' % (kind.lower(), h['m2'], h['x'], h['z'], ', '.join(h['around'])))
        res[kind] = {'patches': len(lst), 'm2': tot}
    if jout: json.dump(out, open(jout, 'w'), indent=1)

if __name__ == '__main__':
    main()
