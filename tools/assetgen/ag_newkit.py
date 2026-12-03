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


RUBBLE = {'F_brick': '#f2cfc0', 'F_stucco': '#fff4dc', 'F_green': '#dfe9d8', 'F_ochre': '#f8dfae'}     # a heap takes its building's colour


def scorch(P, UV, U2, C, I, f, form):
    """a damaged form's fire, with no new triangle and no second texture read: windows turned to broken, burnt-out rooms
    (their second uv names the room and the pane: kit_one.gdshader), soot in the vertex colours, the night light put out,
    and on a storey strip the flag that makes the shader lay soot over each window. burnt1: about a third of the windows
    and light soot; every later form: all of them."""
    all_ = form != 'burnt1'; share = ag_budget.damaged('burnt1_broken_share'); R = f.L['rooms']['upper']; I3 = np.asarray(I).reshape(-1, 3)
    wv = U2[:, 1] >= 2.0; parent = np.arange(len(P))
    def find(a):
        while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for t in I3[wv[I3].all(1)]:
        for q in t[1:]: parent[find(q)] = find(t[0])
    groups = {}
    for v in np.where(wv)[0]: groups.setdefault(find(v), []).append(v)
    broken = 0
    for k, (_, vs) in enumerate(sorted(groups.items(), key=lambda g: tuple(np.round(P[g[1]].mean(0), 2)))):
        c = P[vs].mean(0); h = int(abs(round(c[0] * 10) * 7 + round(c[1] * 10) * 13 + round(c[2] * 10) * 29) + f.seed) % 100
        if not (all_ or h < share * 100 or k % 3 == 0 and broken == 0): continue
        broken += 1; room = np.floor(U2[vs, 0] / 2); code = np.floor(U2[vs, 1] / 2) - 1
        U2[vs, 0] += 2.0 * (R['burnt'][h % len(R['burnt'])] - room); U2[vs, 1] += 2.0 * ((1 + np.mod(code, 4) + 32 * 7) - code)
        C[vs, :3] = 0.04; C[vs, 3] = 0.0
    nw = ~wv; x, y, z = P[nw, 0], P[nw, 1], P[nw, 2]; n = 0.5 + 0.25 * np.sin(x * 1.3 + y * 2.1 + f.seed) + 0.25 * np.sin(z * 1.7 - y * 0.8 + x * 0.4)
    k = (0.86 + 0.12 * n) if not all_ else (0.50 + 0.34 * n) * (1.0 - 0.10 * np.mod(y, f.sh) / f.sh)     # (soot thickens up each storey)
    g = C[nw, :3].mean(1, keepdims=True); C[nw, :3] = (C[nw, :3] * (0.9 if not all_ else 0.6) + g * (0.1 if not all_ else 0.4)) * k[:, None]
    if all_:
        C[nw, 3] = 0.0                                     # no light at night
        r = f.R[f.fac]; u0, v0, u1, v1 = r['uv']; wall = nw & (UV[:, 1] >= v0 - 1e-5) & (UV[:, 1] <= v1 + 1e-5)
        nwin = max(1, len(r.get('windows', [])))
        U2[wall, 0] = UV[wall, 0] * r['u_period_m'] / f.mod * nwin; U2[wall, 1] = 1.0 + np.clip((UV[wall, 1] - v0) / (v1 - v0), 0, 1) * 0.998
    return broken, len(groups)


def run(spec, spec_path, out_root, quiet=False):
    """the whole form, then its damaged forms (budgets.json damaged_forms.forms; a spec may list its own under "forms",
    [] for none). A 'relief' top or 'wrap' walls have no damaged forms."""
    if spec.get('tint_from'): raise ValueError('a new-kit model takes no tint from an old model (tint_from)')
    ok, whole = one(spec, spec_path, out_root, 'whole', None, quiet)
    forms = spec.get('forms', ag_budget.damaged('forms'))
    if spec.get('top', 'paint') == 'relief' or spec.get('walls', 'tiles') == 'wrap': forms = []
    for fm in forms: ok = one(spec, spec_path, out_root, fm, whole, quiet)[0] and ok
    return ok


def one(spec, spec_path, out_root, form, whole, quiet=False):
    base = spec['name']; name = base if form == 'whole' else base + '_' + ag_budget.damaged('names')[form]
    out = os.path.join(out_root, base); os.makedirs(out, exist_ok=True)
    f = ag_front.Front(spec, form if not form.startswith('burnt') else 'whole', budget=whole['tris'] if whole else None); f.form = form; f.build(); m = f.m
    if form.startswith('burnt'): f.form_marks()
    tint = {k: srgb_to_lin(v) for k, v in spec.get('tints', {}).items()}
    for k in ('D_rubble', 'D_scree'): tint.setdefault(k, srgb_to_lin(RUBBLE.get(f.fac, '#ffffff')))
    ob = m.build(name, tint, ao_dist=spec.get('ao_dist', 2.5), ao_strength=spec.get('ao_strength', 0.6))
    P, N, T, UV, C, U2, I = ag_mesh.corners(ob, lean=True)
    # the big layer of the painting costs nothing: the whole front runs from a dirtier foot to a lighter top in vertex colour
    g0, g1 = spec.get('gradient', [0.84, 1.0]); C = np.array(C, np.float32); C[:, :3] *= (g0 + (g1 - g0) * np.clip(np.asarray(P)[:, 1] / f.Ht, 0, 1))[:, None]
    U2 = np.asarray(U2, np.float32); wv = (U2[:, 1] >= 2.0) if not m.wrap else np.zeros(len(U2), bool)
    if wv.any():   # a window onto a room: its vertex colour is its curtain's colour, its alpha its light at night (kit_one.gdshader)
        code = np.floor(U2[wv, 1] / 2) - 1; pal = np.array([srgb_to_lin(c) for c in ag_front.CURTAINS], np.float32)
        C[wv, :3] = pal[np.floor(code / 32).astype(int) % len(pal)]; C[wv, 3] = np.floor(code / 16) % 2
    burnt = None
    if form != 'whole': P = np.asarray(P, np.float32); UV = np.asarray(UV, np.float32); burnt = scorch(P, UV, U2, C, I, f, form)
    mat = ag_mesh.one_material(m.texset, os.path.join(out, name + '.glb'), wrap=m.wrap)
    party = {side: round(float(spec.get('party', {}).get(side, f.Ht)), 3) for side, *_ in f.other_sides() if not (side == 'back' and not f.corner and 'back' not in spec.get('party', {}))}
    meshes = [dict(name=name, P=P, N=N, UV=UV, C=C, UV2=U2, I=I, material=True,
                   extras={'kind': spec.get('kind'), 'class': f.cls, 'front_m': f.front_m, 'w': f.W, 'd': f.D, 'top': round(f.top_z if form != 'ruin' else float(np.asarray(P)[:, 1].max()), 3), 'storeys': f.n, 'party': party, 'form': form, 'whole_form': base,
                           'street_sides': ['front'] + ([spec.get('side', 'right')] if f.corner else [])})]
    tris = len(I) // 3; verts = len(P)
    for dn, hinge, faces, run_ in f.door_leaves():   # an opening door's leaf: a node of its own, so the game can swing it
        dp, du, di = [], [], []
        for pts, uv in faces:
            b = len(dp); dp += [ag_mesh.b2g(tuple(p)) for p in pts]; du += [tuple(u) for u in uv]; di += [b, b + 1, b + 2, b, b + 2, b + 3]
        nrm = ag_mesh.b2g(tuple(run_.n)); dn_ = [nrm] * 4 + [tuple(-x for x in nrm)] * 4
        meshes.append(dict(name=dn, P=np.array(dp), N=np.array(dn_), UV=np.array(du), C=np.array([(0.85, 0.85, 0.85, 1.0) if form in ('whole', 'burnt1') else (0.30, 0.29, 0.28, 0.0)] * len(dp)), I=np.array(di), material=True,
                           translation=ag_mesh.b2g(tuple(hinge)), extras={'leaf': True, 'swings': 'about +y at its origin (the hinge), inward', 'w': f.dw, 'h': f.dh}))
        tris += len(di) // 3; verts += len(dp)
    extra_meshes, nodes, marks_rep = ag_marks.pack(f)   # the shadow boxes, the collision, the marks
    meshes += extra_meshes
    ag_mesh.write_scene(os.path.join(out, name + '.glb'), meshes, mat, nodes)
    t_tiles, w_tiles = raw_count(spec, 'tiles') if form == 'whole' else (0, 0); t_wrap, w_wrap = raw_count(spec, 'wrap') if form == 'whole' else (0, 0)
    Pg = np.asarray(P, np.float64); cb = np.array([[ag_mesh.b2g(c['box'][0]), ag_mesh.b2g(c['box'][1])] for c in f.col], np.float64).reshape(-1, 3); gr = Pg[Pg[:, 1] < 0.05]
    outline = {'tris': tris, 'mesh': [Pg.min(0).round(4).tolist(), Pg.max(0).round(4).tolist()], 'col': [cb.min(0).round(4).tolist(), cb.max(0).round(4).tolist()],
               'ground': [gr.min(0).round(4).tolist(), gr.max(0).round(4).tolist()] if len(gr) else None}
    rep = {'name': name, 'form': form, 'whole_form': base, 'outline': outline, 'whole': whole, 'kind': spec.get('kind'), 'class': f.cls, 'about': spec.get('about', ''), 'spec': os.path.relpath(os.path.abspath(spec_path), ag_mesh.ROOT).replace(os.sep, '/'),
           'front_m': f.front_m, 'storeys': f.n, 'budget': f.budget, 'tris': tris, 'verts': verts, 'tris_per_m': round(tris / f.front_m, 1), 'used_share': round(tris / f.budget, 3),
           'made_before_fit': f.raw_tris, 'by_part': dict(m.tris_by_part(), door_leaf=4 * len(f.doors)) if f.doors else m.tris_by_part(), 'dropped': m.dropped,
           'col_boxes': len(f.col), 'col_cap': f.col_cap, 'col_tris_if_meshed': 12 * len(f.col),
           'walls': {'mode': 'wrap' if m.wrap else 'tiles', 'before_fit_tiles': t_tiles, 'before_fit_wrap': t_wrap, 'wall_tris_tiles': w_tiles, 'wall_tris_wrap': w_wrap,
                     'note': 'tiles: a quad a storey, plain texture(); wrap: a wall is one polygon, the shader wraps its rows with textureGrad'},
           'material': {'name': mat['materials'][0]['name'], 'sheet': mat['images'][0]['uri'], 'reads_per_pixel': 1}}
    if form != 'whole': rep.pop('walls'); rep['windows_broken'] = '%d of %d' % burnt
    if marks_rep: rep.update(marks_rep)
    if not quiet: print('AG %-22s %5d tris of %d (%.0f %%)  %5.1f a metre  %d collision boxes  (%d features dropped to fit)' % (name, tris, f.budget, 100 * tris / f.budget, tris / f.front_m, len(f.col), len(m.dropped)))
    try:
        import ag_gate; res = ag_gate.check(os.path.join(out, name + '.glb'), spec, rep, f)
    except ImportError:
        res = [('new', 'budget', tris <= f.budget, '%d of %d triangles' % (tris, f.budget))]
    rep['checks'] = [{'check': b, 'ok': c, 'msg': d} for a, b, c, d in res]
    if not quiet:
        for a, b, c, d in res: print('  %-4s %-10s %s' % ('PASS' if c else ('WARN' if a == 'warn' else 'FAIL'), b, d))
    json.dump(rep, open(os.path.join(out, 'report.json' if form == 'whole' else 'report_%s.json' % ag_budget.damaged('names')[form]), 'w'), indent=1)
    return all(c or a == 'warn' for a, _, c, _ in res), outline
