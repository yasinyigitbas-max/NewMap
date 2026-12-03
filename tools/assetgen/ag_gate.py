"""assetgen: the gate of the new kit - what a street front must pass, checked on the glb as it was WRITTEN (read back
from the file), not on what the builder meant. ag_newkit.py runs it on every model; a FAIL fails the run.
Every check says what it can NOT see (CANNOT below; the same words stand in each message and in the README).
The numbers come from the one table, budgets.json."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_budget, ag_mesh

CANNOT = {
 'budget': 'counts triangles; not whether they are spent where the eye is',
 'share': 'a share of the budget, not a judgement of the look',
 'collision': 'the number of boxes; not how closely they follow the mesh (doors are tested by "doors")',
 'module': 'the outer widths; not that every bay inside is on the 3 m grid',
 'party': 'faces lying IN a party plane and looking at the neighbour; not a part that sticks a few cm into the neighbour, and not whether the neighbour really is as high as the spec says',
 'doors': 'that the opening is clear for 0.9 m inward and the leaf is its own node; not that a person can turn in the lobby stub behind it, nor the leaf swinging',
 'marks': 'that marks are there and edges lie on a collision top; not whether a sign or an awning hangs in the way of a grab',
 'heights': 'tops of collision boxes and marked edges; a top half covered by another box is taken as covered',
 'shadow': 'the box as written (10 triangles, closed top, no bottom, inside the walls); not light leaking in the game\'s shadow pass',
 'material': 'the glb names one material and one sheet; the game builds the real material, and the one read is declared, not measured on the phone',
 'old_kit': 'the files this model names; not what a later hand edit of the glb or the game may load',
 'rooms': 'that each window names a room the sheet holds; not how the room looks through it',
 'form': 'triangles against the whole form and the form\'s outline against the whole form\'s; not whether the swap between two forms reads as one building breaking (the picture sheet is for that), nor what the game does with people inside',
}


def _hits(o, d, T, dist):
    """does the ray o + t d (t in 0..dist) meet any triangle of T (n, 3, 3)?"""
    e1 = T[:, 1] - T[:, 0]; e2 = T[:, 2] - T[:, 0]; p = np.cross(d, e2); det = (e1 * p).sum(1); ok = np.abs(det) > 1e-12
    inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0); s = o - T[:, 0]; u = (s * p).sum(1) * inv; q = np.cross(s, e1); v = (q * d).sum(1) * inv; t = (e2 * q).sum(1) * inv
    return bool(np.any(ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 1e-6) & (t < dist)))


def check(glb, spec, rep, f=None):
    """the checks of one written model: a list of (group, name, ok, message); group 'warn' does not fail the run"""
    j, meshes = ag_mesh.read_glb(glb); return check_data(j, meshes, glb, spec, rep, f.L if f is not None else {})


def _heights(T):
    return ', '.join('%.2f' % a['min'] if a['min'] == a['max'] else '%.2f-%.2f' % (a['min'], a['max']) for a in T['heights']['allowed'])


def check_data(j, meshes, glb, spec, rep, L):
    name = rep['name']; out = []; T = ag_budget.table()
    def add(key, ok, msg, group='new'): out.append((group, key, bool(ok), '%s  (cannot see: %s)' % (msg, CANNOT[key])))
    by = {m['name']: m for m in meshes}; main = by[name]; ex = main['node'].get('extras', {}); W, D, top = ex['w'], ex['d'], ex['top']
    P = np.asarray(main['attrs']['POSITION'], np.float64); I = np.asarray(main['index']).reshape(-1, 3); TR = P[I]
    tris = len(I) + sum(len(m['index']) // 3 for m in meshes if m['node'].get('extras', {}).get('leaf'))
    corner = spec.get('kind') == 'corner'; budget, cap, cls = ag_budget.front_budget(ex['front_m'], corner, spec.get('class'))
    if 'budget' in spec: budget = spec['budget']
    form = rep.get('form', 'whole'); wh = rep.get('whole')
    if form != 'whole':   # a damaged form: never more than its whole form, and nothing outside the whole form's outline
        budget = wh['tris']; lo, hi = P.min(0), P.max(0); wlo, whi = np.array(wh['mesh']); wclo, wchi = np.array(wh['col'])        # (measured in the file, not taken from the report)
        cb = np.array([[b['lo'], b['hi']] for b in next(n for n in j['nodes'] if n.get('name') == 'col')['extras']['boxes']], float).reshape(-1, 3); clo, chi = cb.min(0), cb.max(0)
        gp = P[P[:, 1] < 0.05]; gro = [gp.min(0), gp.max(0)] if len(gp) else None; wgr = wh['ground']
        inside = bool(np.all(lo >= wlo - 1e-3) and np.all(hi <= whi + 1e-3)); cin = bool(np.all(clo[[0, 2]] >= wclo[[0, 2]] - 1e-3) and np.all(chi[[0, 2]] <= wchi[[0, 2]] + 1e-3) and chi[1] <= wchi[1] + 1e-3)
        gin = gro is None or bool(np.all(np.array(gro[0])[[0, 2]] >= np.array(wgr[0])[[0, 2]] - 1e-3) and np.all(np.array(gro[1])[[0, 2]] <= np.array(wgr[1])[[0, 2]] + 1e-3))
        add('form', tris <= wh['tris'] and inside and cin and gin and name == rep['whole_form'] + '_' + T['damaged_forms']['names'][form], '%s: %d triangles, the whole form has %d; drawn mesh %s the whole form\'s outline, collision %s, what touches the ground %s' % (form, tris, wh['tris'], 'inside' if inside else 'OUTSIDE', 'inside' if cin else 'OUTSIDE', 'inside' if gin else 'OUTSIDE'))
    add('budget', tris <= budget, '%d of %d triangles (%s, %.0f m of street front, %d a metre)' % (tris, budget, cls, ex['front_m'], T['street_front']['tris_per_metre']))
    share = tris / budget
    if form == 'whole': add('share', share >= T['street_front']['used_share_warn'], '%.0f %% of the budget used (a warning under %.0f %%)' % (100 * share, 100 * T['street_front']['used_share_warn']), 'warn')
    cn = next(n for n in j['nodes'] if n.get('name') == 'col'); boxes = []
    for b in cn['extras']['boxes']:
        lo = np.minimum(b['lo'], b['hi']); hi = np.maximum(b['lo'], b['hi']); boxes.append(dict(lo=lo, hi=hi, base=b.get('base', 0.0), what=b.get('what', '')))
    add('collision', len(boxes) <= cap, '%d collision boxes of %d' % (len(boxes), cap))
    # widths on the module
    mod = T['street_front']['module_m']; onf = np.all(np.abs(TR[:, :, 2]) < 1e-4, 1); fr = TR[onf].reshape(-1, 3); onm = lambda v: abs(v / mod - round(v / mod)) < 1e-6
    okm = onm(W) and (not corner or onm(D)) and len(fr) and abs(fr[:, 0].min()) < 1e-4 and abs(fr[:, 0].max() - W) < 1e-4
    add('module', okm, 'front %.2f m%s on the %.0f m module, the faces of the front wall run 0 .. %.2f' % (W, ', side %.2f m' % D if corner else '', mod, fr[:, 0].max() if len(fr) else -1))
    # no faces on party walls: a face IN the party plane, looking at the neighbour, inside the outline, below the neighbour's top
    NR = np.cross(TR[:, 1] - TR[:, 0], TR[:, 2] - TR[:, 0]); bad = 0; caps = 0; planes = {'left': (0, 0.0, -1), 'right': (0, W, 1), 'back': (2, -D, -1)}
    sf = T['damaged_forms']['side_faces_from_m']
    for side, h in ex.get('party', {}).items():
        if sf is not None: h = min(h, sf)
        ax, val, sg = planes[side]; on = np.all(np.abs(TR[:, :, ax] - val) < 1e-4, 1) & (NR[:, ax] * sg > 0) & (TR[:, :, 1].min(1) < h - 1e-3)
        ins = (TR[:, :, 0].min(1) > -1e-4) & (TR[:, :, 0].max(1) < W + 1e-4) & (TR[:, :, 2].max(1) < 1e-4) & (TR[:, :, 2].min(1) > -D - 1e-4)
        bad += int(np.sum(on & ins)); caps += int(np.sum(on & ~ins))
    add('party', bad == 0, '%d faces on party walls below the neighbour or the first-floor line, whichever is lower (party: %s); %d end faces of parts that stand in front of the building line are kept (a neighbour with a flatter front shows them)' % (bad, ex.get('party', {}), caps))
    # doors: the opening is real, in the mesh and in the collision
    dw, dh = T['sizes']['door_clear_w_m'], T['sizes']['door_clear_h_m']; marks = rep.get('marks', []); doors = [m for m in marks if m['kind'] == 'door' and m.get('opens')]; msgs = []; okd = True
    for m in doors:
        p = np.array(m['pos'], float); n = np.array(m['normal'], float); t = np.cross([0, 1, 0], n); up = np.array([0.0, 1.0, 0.0]); blocked = 0
        for a in np.linspace(-dw / 2 + 0.03, dw / 2 - 0.03, 5):
            for b in np.linspace(0.03, dh - 0.03, 9): blocked += _hits(p + t * a + up * b + n * 0.6, -n, TR, 1.5)
        q0, q1 = p - t * (dw / 2 - 0.02) + n * 0.3, p + t * (dw / 2 - 0.02) + up * (dh - 0.02) - n * 0.9; lo, hi = np.minimum(q0, q1) + [0, 0.02, 0], np.maximum(q0, q1)
        inbox = [b['what'] for b in boxes if np.all(b['lo'] < hi - 1e-3) and np.all(b['hi'] > lo + 1e-3)]
        leaf = m.get('leaf') in by; good = blocked == 0 and not inbox and leaf and m['w'] >= dw - 1e-6 and m['h'] >= dh - 1e-6; okd &= good
        msgs.append('%s %.2f x %.2f: %d of 45 rays blocked, %d collision boxes in the way, leaf %s' % (m['name'], m['w'], m['h'], blocked, len(inbox), 'present' if leaf else 'MISSING'))
    add('doors', okd and (len(doors) >= 1 or form == 'ruin'), '%d opening doors (clear %.1f x %.1f m asked); ' % (len(doors), dw, dh) + '; '.join(msgs))
    # marks: there, and edges on real tops
    cnt = rep.get('marks_count', {}); nodes = {n.get('name') for n in j['nodes']}; missing = [m['name'] for m in marks if m['name'] not in nodes]; off = []
    def on_top(pt):
        pt = np.array(pt, float)
        return any(abs(pt[1] - b['hi'][1]) < 0.02 and b['lo'][0] - 0.02 <= pt[0] <= b['hi'][0] + 0.02 and b['lo'][2] - 0.02 <= pt[2] <= b['hi'][2] + 0.02 for b in boxes)
    for m in marks:
        if m['kind'] == 'edge' and not (on_top(m['pos']) and on_top(m.get('to', m['pos']))): off.append(m['name'])
    kept = T['damaged_forms']['marks_kept']; want = ('door', 'sign', 'people', 'edge') if form == 'whole' else kept['blown' if form.startswith('blown') else form]
    need = all(cnt.get(k, 0) >= 1 for k in want if k != 'lamp' and not (form == 'ruin' and k == 'door')) and all(k in want or k == 'lamp' for k in cnt if k != 'total')
    add('marks', need and not missing and not off, 'marks %s; %d not in the file; %d edges not on a collision top %s' % (cnt, len(missing), len(off), off[:4]))
    # heights of standable / climbable tops
    hs = [(m['name'], m['height']) for m in marks if m['kind'] == 'edge']
    hs += [(m['name'] + ' from the roof', m['from_roof']) for m in marks if m['kind'] == 'edge' and m.get('from_roof', 0) > 0.01]
    for i, b in enumerate(boxes):
        cov = any(k != i and abs(c['lo'][1] - b['hi'][1]) < 0.01 and min(c['hi'][0], b['hi'][0]) - max(c['lo'][0], b['lo'][0]) > 1e-3 and min(c['hi'][2], b['hi'][2]) - max(c['lo'][2], b['lo'][2]) > 1e-3 for k, c in enumerate(boxes))
        if not cov: hs.append(('col %d %s' % (i, b['what']), float(b['hi'][1] - b['base'])))
    badh = [(n_, round(h, 3)) for n_, h in hs if not ag_budget.height_ok(h)[0]]
    add('heights', not badh, '%d tops checked (allowed: %s, or %.2f m and up); off the list: %s' % (len(hs), _heights(T), T['heights']['not_climbable_from'], badh[:6] or 'none'))
    # the shadow box
    sb = by.get('shadow'); oks = False; msg = 'no shadow node'
    if sb is not None:
        sp = np.asarray(sb['attrs']['POSITION'], float); st = sp[np.asarray(sb['index']).reshape(-1, 3)]; ins = T['assets']['shadow_box']['inset_m']
        ntop = int(np.sum(np.all(np.abs(st[:, :, 1] - sp[:, 1].max()) < 1e-5, 1))); nbot = int(np.sum(np.all(np.abs(st[:, :, 1] - sp[:, 1].min()) < 1e-5, 1)))
        inside = sp[:, 0].min() >= ins - 1e-3 and sp[:, 0].max() <= W - ins + 1e-3 and sp[:, 2].max() <= -ins + 1e-3 and sp[:, 2].min() >= -D + ins - 1e-3 and sp[:, 1].max() <= top - ins + 1e-3
        thin = [m for m in meshes if m['name'].startswith('shadow_thin')]; t10 = all(len(m['index']) == 30 for m in thin)
        oks = len(st) == T['assets']['shadow_box']['tris'] and ntop == 2 and nbot == 0 and inside and t10
        msg = '%d triangles (10 asked), top %s, bottom %s, %s the walls by %.2f m, %d thin boxes of 10' % (len(st), 'closed' if ntop == 2 else 'OPEN', 'open' if nbot == 0 else 'closed', 'inside' if inside else 'NOT inside', ins, len(thin))
    add('shadow', oks, msg)
    # one material, one sheet; nothing of the old kit
    mats = j.get('materials', []); imgs = j.get('images', []); used = {p.get('material') for m_ in j['meshes'] for p in m_['primitives'] if 'material' in p}
    add('material', len(mats) == 1 and len(imgs) == 1 and used <= {0} and mats[0].get('extras', {}).get('reads') == T['textures']['reads_per_pixel'], '%d material (%s), %d sheet, %s read a pixel' % (len(mats), mats[0]['name'] if mats else '-', len(imgs), mats[0].get('extras', {}).get('reads') if mats else '-'))
    new = os.path.realpath(os.path.join(os.path.dirname(os.path.dirname(HERE)), 'assets', 'coronado_kit', 'textures_q', 'newkit')); lay, texset = ag_mesh.ATLASES[spec.get('district', 'oldquarter')]
    files = [os.path.realpath(os.path.join(os.path.dirname(glb), i['uri'])) for i in imgs] + [os.path.realpath(lay), os.path.realpath(texset + '_color.png')]
    old = [p for p in files if os.path.dirname(p) != new or not os.path.exists(p)]
    add('old_kit', not old and not spec.get('tint_from') and not spec.get('tints_from'), 'sheet and layout lie in %s; files outside it: %s; tints from an old model: %s' % (os.path.relpath(new, os.path.dirname(os.path.dirname(HERE))), old or 'none', 'yes' if spec.get('tint_from') or spec.get('tints_from') else 'no'))
    # rooms behind windows
    if 'TEXCOORD_1' in main['attrs'] and 'rooms' in L:
        u2 = np.asarray(main['attrs']['TEXCOORD_1'], float); w_ = u2[u2[:, 1] >= 2.0]; rooms = np.floor(w_[:, 0] / 2).astype(int); R = L['rooms']
        okb = form in ('whole', 'burnt1') or all(r in R['upper']['burnt'] for r in rooms if r < 32)
        okr = okb and all((0 <= r < R['upper']['count']) or (R['shops']['first'] <= r < R['shops']['first'] + R['shops']['count']) for r in rooms)
        add('rooms', okr, '%d windows onto rooms (%d shop glass faces, %d upstairs), every room on the sheet: %s' % (len(w_) // 4, int(np.sum(rooms >= 32)) // 4, int(np.sum(rooms < 32)) // 4, 'yes' if okr else 'NO'))
    return out


def selftest(glb, spec_path):
    """break a good model in one way at a time and see that the check meant for it fails (and only then trust a PASS)"""
    import copy
    stem = os.path.splitext(os.path.basename(glb))[0]; spec = json.load(open(spec_path)); sfx = stem[len(spec['name']):]      # ('' for the whole form, '_ruin' ...)
    rep = json.load(open(os.path.join(os.path.dirname(glb), 'report%s.json' % sfx))); L = json.load(open(ag_mesh.ATLASES[spec.get('district', 'oldquarter')][0]))
    def fresh():
        j, ms = ag_mesh.read_glb(glb)
        for m in ms: m['attrs'] = {k: np.array(v, np.float64) for k, v in m['attrs'].items()}; m['index'] = np.array(m['index'])
        return j, ms, copy.deepcopy(spec), copy.deepcopy(rep)
    def tri(m, a, b, c):   # one more triangle in a mesh
        n = len(m['attrs']['POSITION'])
        for k, v in m['attrs'].items():
            add = np.array([a, b, c], float) if k == 'POSITION' else np.repeat(v[:1], 3, 0); m['attrs'][k] = np.vstack([v, add])
        m['index'] = np.concatenate([np.ravel(m['index']), [n, n + 1, n + 2]])
    base = {r[1]: r[2] for r in check_data(*fresh()[:2], glb, spec, rep, L)}; bad = [k for k, v in base.items() if not v and k != 'share']
    name = rep['name']; W = rep_w = None; res = []
    def case(key, what, fn):
        j, ms, sp, rp = fresh(); main = [m for m in ms if m['name'] == name][0]; fn(j, ms, main, sp, rp)
        got = {r[1]: r[2] for r in check_data(j, ms, glb, sp, rp, L)}; res.append((key, what, got.get(key) is False, [k for k, v in got.items() if not v]))
    col = lambda j: next(n for n in j['nodes'] if n.get('name') == 'col')['extras']['boxes']
    def done():
        print('GATE SELFTEST on %s: the unbroken model fails %s' % (name, bad or 'nothing'))
        for key, what, ok, failed in res: print('  %s %-10s %-40s fails: %s' % ('PASS' if ok else 'FAIL', key, what, ', '.join(failed) or 'nothing'))
        good = not bad and all(r[2] for r in res); print('GATE SELFTEST %d breaks, %d caught: %s' % (len(res), sum(r[2] for r in res), 'PASS' if good else 'FAIL')); return good
    if rep.get('form', 'whole') != 'whole':      # a damaged form: the breaks of the checks that are its own
        form = rep['form']; wm = rep['whole']['mesh']
        case('form', 'one triangle more than the whole form', lambda j, ms, m, sp, rp: rp['whole'].__setitem__('tris', len(m['index']) // 3 - 1))
        case('form', 'a face 0.5 m outside the outline, in the air', lambda j, ms, m, sp, rp: tri(m, [wm[0][0] - 0.5, 4, -1], [wm[0][0] - 0.5, 5, -1], [wm[0][0], 4, -1]))
        case('form', 'rubble on the pavement in front', lambda j, ms, m, sp, rp: tri(m, [1, 0.02, wm[1][2] + 1.5], [2, 0.02, wm[1][2] + 1.5], [1, 0.02, wm[1][2]]))
        case('form', 'a collision box behind the building', lambda j, ms, m, sp, rp: col(j).append(dict(lo=[1, 0, wm[0][2] - 1.0], hi=[2, 0.45, wm[0][2] - 0.2], base=0, what='test')))
        case('form', 'a collision box above the whole form', lambda j, ms, m, sp, rp: col(j).append(dict(lo=[1, wm[1][1], -2], hi=[2, wm[1][1] + 0.45, -1], base=wm[1][1], what='test')))
        case('form', 'the wrong file name for its form', lambda j, ms, m, sp, rp: rp.__setitem__('form', 'ruin' if form != 'ruin' else 'blown1'))
        if form != 'burnt1': case('marks', 'a people mark on this form', lambda j, ms, m, sp, rp: rp['marks_count'].__setitem__('people', 1))
        if form != 'burnt1' and np.any(np.asarray(fresh()[1][0]['attrs'].get('TEXCOORD_1', np.zeros((1, 2))))[:, 1] >= 2):
            def unburnt(j, ms, m, sp, rp): u = m['attrs']['TEXCOORD_1']; k = np.where((u[:, 1] >= 2) & (u[:, 0] < 64))[0][:4]; u[k, 0] = u[k, 0] % 2 + 2 * 3
            if np.any((np.asarray([m for m in fresh()[1] if m['name'] == name][0]['attrs']['TEXCOORD_1'])[:, 1] >= 2) & (np.asarray([m for m in fresh()[1] if m['name'] == name][0]['attrs']['TEXCOORD_1'])[:, 0] < 64)): case('rooms', 'a window onto a room that is not burnt', unburnt)
        if form == 'ruin': case('marks', 'a door mark on a ruin', lambda j, ms, m, sp, rp: rp['marks_count'].__setitem__('door', 1))
        return done()
    door = [m for m in rep['marks'] if m['kind'] == 'door' and m.get('opens')][0]; dp = np.array(door['pos'], float)
    case('budget', 'budget one triangle under the count', lambda j, ms, m, sp, rp: sp.__setitem__('budget', len(m['index']) // 3 - 1))
    case('share', 'budget three times the count', lambda j, ms, m, sp, rp: sp.__setitem__('budget', len(m['index'])))
    case('collision', '60 more collision boxes', lambda j, ms, m, sp, rp: col(j).extend([dict(lo=[1, 20, -2], hi=[2, 21, -1], base=0, what='test')] * 60))
    case('module', 'front 12.5 m wide', lambda j, ms, m, sp, rp: m['node']['extras'].__setitem__('w', m['node']['extras']['w'] + 0.5))
    def party(j, ms, m, sp, rp):
        side = sorted(m['node']['extras']['party'])[0]; ex = m['node']['extras']
        if side == 'left': tri(m, [0, 1, -1], [0, 2, -2], [0, 1, -2])
        elif side == 'right': tri(m, [ex['w'], 1, -1], [ex['w'], 1, -2], [ex['w'], 2, -2])
        else: tri(m, [1, 1, -ex['d']], [1, 2, -ex['d']], [2, 1, -ex['d']])
    case('party', 'one face on a party wall', party)
    case('doors', 'a face across the door opening', lambda j, ms, m, sp, rp: tri(m, dp + [-.6, 0, 0] if abs(door['normal'][2]) > .5 else dp + [0, 0, -.6], dp + [.6, 0, 0] if abs(door['normal'][2]) > .5 else dp + [0, 0, .6], dp + [0, 4.4, 0]))
    case('doors', 'a collision box in the door opening', lambda j, ms, m, sp, rp: col(j).append(dict(lo=list(dp - 0.2), hi=list(dp + [0.2, 1.0, 0.2]), base=0, what='test')))
    case('doors', 'the door leaf gone', lambda j, ms, m, sp, rp: ms.remove([x for x in ms if x['name'] == door.get('leaf')][0]))
    case('marks', 'a mark missing from the file', lambda j, ms, m, sp, rp: j['nodes'].remove(next(n for n in j['nodes'] if n.get('name', '').startswith('mark_sign'))))
    def edge_off(j, ms, m, sp, rp): e = [x for x in rp['marks'] if x['kind'] == 'edge'][0]; e['pos'] = [e['pos'][0], e['pos'][1] + 0.3, e['pos'][2]]
    case('marks', 'an edge mark 0.3 m above its top', edge_off)
    case('heights', 'a collision top at 0.70 m', lambda j, ms, m, sp, rp: col(j).append(dict(lo=[1, 0, 3], hi=[2, 0.7, 4], base=0, what='test')))
    def edge_h(j, ms, m, sp, rp): [x for x in rp['marks'] if x['kind'] == 'edge'][0]['height'] = 2.2
    case('heights', 'an edge mark 2.20 m up', edge_h)
    sh = lambda ms: [x for x in ms if x['name'] == 'shadow'][0]
    case('shadow', 'the shadow box with a bottom', lambda j, ms, m, sp, rp: tri(sh(ms), [1, 0, -1], [2, 0, -1], [1, 0, -2]))
    case('shadow', 'the shadow box gone', lambda j, ms, m, sp, rp: ms.remove(sh(ms)))
    def sh_out(j, ms, m, sp, rp): sh(ms)['attrs']['POSITION'][:, 0] -= 0.04
    case('shadow', 'the shadow box 1 cm from a wall', sh_out)
    case('material', 'a second material', lambda j, ms, m, sp, rp: j['materials'].append(dict(name='two')))
    case('material', 'two reads a pixel', lambda j, ms, m, sp, rp: j['materials'][0]['extras'].__setitem__('reads', 2))
    case('old_kit', 'the sheet of the old kit', lambda j, ms, m, sp, rp: j['images'][0].__setitem__('uri', os.path.relpath(os.path.join(HERE, '..', '..', 'assets', 'coronado_kit', 'textures_q', 'bld_q_color.png'), os.path.dirname(glb))))
    case('old_kit', 'tints from an old model', lambda j, ms, m, sp, rp: sp.__setitem__('tints_from', 'bld_shop_a'))
    def room(j, ms, m, sp, rp): u = m['attrs']['TEXCOORD_1']; k = np.where(u[:, 1] >= 2)[0][:4]; u[k, 0] = u[k, 0] % 2 + 2 * 20
    case('rooms', 'a window onto room 20 (not on the sheet)', room)
    return done()


if __name__ == '__main__':
    sys.exit(0 if selftest(sys.argv[1], sys.argv[2]) else 1)
