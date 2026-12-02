"""assetgen runner: python tools/assetgen/ag_run.py <spec.json> [<spec.json> ...] --out <dir>     (no Blender needed)
For each spec (a house, or "kind": "tower"): builds the ONE model at its quarter budget and its collision, checks it,
writes <out>/<name>/<name>.glb (the kit's layout: one mesh, one material on the quarter texture set), <name>_col.glb and
report.json (triangles by part, what was dropped to fit, every check). Exit code 1 if a check fails."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ag_mesh, ag_house, ag_check, ag_budget


def srgb_to_lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def tints_from(near_glb, R):
    """each region's tint on a kit near model: the mean vertex colour of its brightest fifth of corners (the
    unshaded ones: the kit's colours carry its AO)"""
    _, prims = ag_mesh.read_glb(near_glb); pr = prims[0]; A = pr['attrs']
    UV = A['TEXCOORD_0'].astype(np.float64); C = A['COLOR_0'].astype(np.float64)
    if A['COLOR_0'].dtype.kind in 'ui': C = C / np.iinfo(A['COLOR_0'].dtype).max
    acc = {}
    for tri in pr['index'].reshape(-1, 3):
        u = float(UV[tri, 0].mean()) % 1.0; v = float(UV[tri, 1].mean())
        for k, r in R.items():
            if 'uv' in r and r['uv'][1] - 1e-3 <= v <= r['uv'][3] + 1e-3 and (r['kind'] in ('tile', 'stretch') or r['uv'][0] - 1e-3 <= u <= r['uv'][2] + 1e-3):
                break
            if 'uv_center' in r and abs(u - r['uv_center'][0]) < 0.008 and abs(v - r['uv_center'][1]) < 0.008:
                break
        else:
            continue
        for i in tri:
            acc.setdefault(k, []).append((C[i, 0], C[i, 1], C[i, 2]))
    out = {}
    for k, cs in acc.items():
        cs.sort(key=lambda c: -(c[0] + c[1] + c[2])); top = cs[:max(1, len(cs) // 5)]
        out[k] = tuple(sum(c[j] for c in top) / len(top) for j in range(3))
    return out


def budget_of(spec):
    """the OLD path's budget: today's kit class, quartered (Yasin, 2 Dec 2026 "maximum a quarter of what we have now");
    the numbers are in budgets.json, old_quarter_budgets"""
    O = ag_budget.table()['old_quarter_budgets']; c = spec['class']
    if c == 'shop_bays':   # 1200 per 6 m of frontage
        return int(O['shop_bays_per_6m'] * spec['frontage_m'] / 6 / O['divide_by'])
    if c == 'tower':       # 4000 per 10 storeys
        return None   # (ag_tower: 100 a storey)
    return O['classes'][c] // O['divide_by']


def run(spec_path, out_root):
    spec = json.load(open(spec_path)); name = spec['name']
    if spec.get('kind') in ('front', 'corner'):   # the NEW kit: its own runner, nothing of the old kit (ag_newkit.py)
        import ag_newkit; return ag_newkit.run(spec, spec_path, out_root)
    if 'budget' not in spec and 'class' in spec:   # the kit class's near budget, quartered (Yasin, 2 Dec 2026)
        b_ = budget_of(spec)
        if b_: spec['budget'] = b_
    out = os.path.join(out_root, name); os.makedirs(out, exist_ok=True)
    kind = spec.get('kind', 'house')
    layout, texset = ag_mesh.ATLASES[spec.get('atlas', 'bld' if kind == 'house' else 'city')]
    tint = {}
    if spec.get('tint_from'):   # (a kit near model's uvs are on the kit's own layout)
        R = json.load(open(ag_mesh.KIT_LAYOUTS[spec.get('atlas', 'bld')]))['regions']
        tint.update(tints_from(os.path.join(ag_mesh.ROOT, spec['tint_from']), R))
        tint['S_white'] = tint.get('T_white', (1, 1, 1))
    for k, v in spec.get('tints', {}).items():
        tint[k] = srgb_to_lin(v)
    for k in list(tint):   # (a wall's flat swatch takes the wall's own tint)
        if k.startswith('W_') and ('S_' + k[2:]) not in spec.get('tints', {}):
            tint['S_' + k[2:]] = tint[k]
            if k == 'W_concrete' and 'S_wconcrete' not in spec.get('tints', {}): tint['S_wconcrete'] = tint[k]   # (its flat swatch's name)
    if kind == 'tower':
        import ag_tower; h = ag_tower.Tower(spec)
    else:
        h = ag_house.House(spec)
    h.build()
    ob = h.m.build(name, tint, ao_dist=spec.get('ao_dist', 3.0 if kind == 'house' else 8.0))
    t, v = ag_mesh.export(ob, os.path.join(out, '%s.glb' % name), texset, name)
    ag_mesh.export_col(h.m.cols, os.path.join(out, '%s_col.glb' % name))
    rep = {'name': name, 'class': spec.get('class'), 'budget': spec.get('budget') or (h.budget() if kind == 'tower' else 375), 'about': spec.get('about', ''), 'spec': os.path.relpath(os.path.abspath(spec_path), ag_mesh.ROOT), 'tris': t, 'verts': v,
           'by_part': h.m.tris_by_part(), 'dropped': h.m.dropped, 'col_boxes': len(h.m.cols)}
    print('AG %-22s %5d tris %5d verts  (%d features dropped to fit)' % (name, t, v, len(h.m.dropped)))
    res = (ag_tower.check if kind == 'tower' else ag_check.check)(h, spec)
    rep['checks'] = [{'check': b, 'ok': c, 'msg': d} for a, b, c, d in res]
    for a, b, c, d in res:
        print('  %-4s %-10s %s' % ('PASS' if c else 'FAIL', b, d))
    json.dump(rep, open(os.path.join(out, 'report.json'), 'w'), indent=1)
    return all(c for _, _, c, _ in res)


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    out = argv[argv.index('--out') + 1]; specs = [a for a in argv if a.endswith('.json')]
    import traceback
    def safe(s):
        try:
            return run(s, out)
        except Exception:
            print('AG %s CRASHED' % os.path.basename(s)); traceback.print_exc(); print('  FAIL build      crashed'); return False
    ok = all([safe(s) for s in specs])
    print('RESULT', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)
