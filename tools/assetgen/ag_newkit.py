"""assetgen, the NEW kit's runner (street fronts and corners; called by ag_run.py for kind "front" / "corner").
Kept apart from the old path on purpose (Yasin, 3 Dec 2026): a new-kit model is built from its spec, budgets.json and the
tool's own sheet layout in assets/coronado_kit/textures_q/newkit/ - no other file of assets/coronado_kit is read, no tint
is taken from an old model (a spec with tint_from is refused).
Writes <out>/<name>/<name>.glb - ONE file: the model (one mesh, one material, one sheet), each opening door's leaf as a
node of its own, the shadow boxes, the collision and the marks (ag_marks.py; README.md 'what is in a model's glb') -
and report.json."""
import json, os
import numpy as np
import ag_mesh, ag_front, ag_budget, ag_marks


def srgb_to_lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def raw_count(spec, walls):
    """the triangles a spec makes before the fit, with its walls made the given way ('tiles' or 'wrap')"""
    f = ag_front.Front(dict(spec, walls=walls, budget=10 ** 9)); f.build()
    return f.raw_tris, sum(len(c) - 2 for c, _, p in f.m.faces if p == 'wall')


def run(spec, spec_path, out_root, quiet=False):
    name = spec['name']
    if spec.get('tint_from'): raise ValueError('a new-kit model takes no tint from an old model (tint_from)')
    out = os.path.join(out_root, name); os.makedirs(out, exist_ok=True)
    f = ag_front.Front(spec); f.build(); m = f.m
    tint = {k: srgb_to_lin(v) for k, v in spec.get('tints', {}).items()}
    ob = m.build(name, tint, ao_dist=spec.get('ao_dist', 2.5), ao_strength=spec.get('ao_strength', 0.6))
    P, N, T, UV, C, U2, I = ag_mesh.corners(ob, lean=True)
    # the big layer of the painting costs nothing: the whole front runs from a dirtier foot to a lighter top in vertex colour
    g0, g1 = spec.get('gradient', [0.84, 1.0]); C = np.array(C, np.float32); C[:, :3] *= (g0 + (g1 - g0) * np.clip(np.asarray(P)[:, 1] / f.Ht, 0, 1))[:, None]
    U2 = np.asarray(U2, np.float32); wv = (U2[:, 1] >= 2.0) if not m.wrap else np.zeros(len(U2), bool)
    if wv.any():   # a window onto a room: its vertex colour is its curtain's colour, its alpha its light at night (kit_one.gdshader)
        code = np.floor(U2[wv, 1] / 2) - 1; pal = np.array([srgb_to_lin(c) for c in ag_front.CURTAINS], np.float32)
        C[wv, :3] = pal[np.floor(code / 32).astype(int) % len(pal)]; C[wv, 3] = np.floor(code / 16) % 2
    mat = ag_mesh.one_material(m.texset, os.path.join(out, name + '.glb'), wrap=m.wrap)
    party = {side: round(float(spec.get('party', {}).get(side, f.Ht)), 3) for side, *_ in f.other_sides() if not (side == 'back' and not f.corner and 'back' not in spec.get('party', {}))}
    meshes = [dict(name=name, P=P, N=N, UV=UV, C=C, UV2=U2, I=I, material=True,
                   extras={'kind': spec.get('kind'), 'class': f.cls, 'front_m': f.front_m, 'w': f.W, 'd': f.D, 'top': round(f.Ht, 3), 'storeys': f.n, 'party': party,
                           'street_sides': ['front'] + ([spec.get('side', 'right')] if f.corner else [])})]
    tris = len(I) // 3; verts = len(P)
    for dn, hinge, faces, run_ in f.door_leaves():   # an opening door's leaf: a node of its own, so the game can swing it
        dp, du, di = [], [], []
        for pts, uv in faces:
            b = len(dp); dp += [ag_mesh.b2g(tuple(p)) for p in pts]; du += [tuple(u) for u in uv]; di += [b, b + 1, b + 2, b, b + 2, b + 3]
        nrm = ag_mesh.b2g(tuple(run_.n)); dn_ = [nrm] * 4 + [tuple(-x for x in nrm)] * 4
        meshes.append(dict(name=dn, P=np.array(dp), N=np.array(dn_), UV=np.array(du), C=np.array([(0.85, 0.85, 0.85, 1.0)] * len(dp)), I=np.array(di), material=True,
                           translation=ag_mesh.b2g(tuple(hinge)), extras={'leaf': True, 'swings': 'about +y at its origin (the hinge), inward', 'w': f.dw, 'h': f.dh}))
        tris += len(di) // 3; verts += len(dp)
    extra_meshes, nodes, marks_rep = ag_marks.pack(f)   # the shadow boxes, the collision, the marks
    meshes += extra_meshes
    ag_mesh.write_scene(os.path.join(out, name + '.glb'), meshes, mat, nodes)
    t_tiles, w_tiles = raw_count(spec, 'tiles'); t_wrap, w_wrap = raw_count(spec, 'wrap')
    rep = {'name': name, 'kind': spec.get('kind'), 'class': f.cls, 'about': spec.get('about', ''), 'spec': os.path.relpath(os.path.abspath(spec_path), ag_mesh.ROOT).replace(os.sep, '/'),
           'front_m': f.front_m, 'storeys': f.n, 'budget': f.budget, 'tris': tris, 'verts': verts, 'tris_per_m': round(tris / f.front_m, 1), 'used_share': round(tris / f.budget, 3),
           'made_before_fit': f.raw_tris, 'by_part': dict(m.tris_by_part(), door_leaf=4 * len(f.doors)) if f.doors else m.tris_by_part(), 'dropped': m.dropped,
           'col_boxes': len(f.col), 'col_cap': f.col_cap, 'col_tris_if_meshed': 12 * len(f.col),
           'walls': {'mode': 'wrap' if m.wrap else 'tiles', 'before_fit_tiles': t_tiles, 'before_fit_wrap': t_wrap, 'wall_tris_tiles': w_tiles, 'wall_tris_wrap': w_wrap,
                     'note': 'tiles: a quad a storey, plain texture(); wrap: a wall is one polygon, the shader wraps its rows with textureGrad'},
           'material': {'name': mat['materials'][0]['name'], 'sheet': mat['images'][0]['uri'], 'reads_per_pixel': 1}}
    if marks_rep: rep.update(marks_rep)
    if not quiet: print('AG %-22s %5d tris of %d (%.0f %%)  %5.1f a metre  %d collision boxes  (%d features dropped to fit)' % (name, tris, f.budget, 100 * tris / f.budget, tris / f.front_m, len(f.col), len(m.dropped)))
    try:
        import ag_gate; res = ag_gate.check(os.path.join(out, name + '.glb'), spec, rep, f)
    except ImportError:
        res = [('new', 'budget', tris <= f.budget, '%d of %d triangles' % (tris, f.budget))]
    rep['checks'] = [{'check': b, 'ok': c, 'msg': d} for a, b, c, d in res]
    if not quiet:
        for a, b, c, d in res: print('  %-4s %-10s %s' % ('PASS' if c else ('WARN' if a == 'warn' else 'FAIL'), b, d))
    json.dump(rep, open(os.path.join(out, 'report.json'), 'w'), indent=1)
    return all(c or a == 'warn' for a, _, c, _ in res)
