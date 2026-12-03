"""assetgen runner: blender -b -P tools/assetgen/ag_run.py -- <spec.json> [<spec.json> ...] --out <dir>
For each spec (a house, or "kind": "tower"): builds the ONE model at its quarter budget and its collision, checks it,
writes <out>/<name>/<name>.glb (the kit's layout: one mesh, one material on the quarter texture set), <name>_col.glb and
report.json (triangles by part, what was dropped to fit, every check). Exit code 1 if a check fails."""
import bpy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ag_mesh, ag_house, ag_check


def srgb_to_lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def tints_from(near_glb, R):
    """each region's tint on a kit near model: the mean vertex colour of its brightest fifth of corners (the
    unshaded ones: the kit's colours carry its AO)"""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=near_glb)
    ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]; me = ob.data
    ca = me.color_attributes[0]; uvs = me.uv_layers[0].data; acc = {}
    for poly in me.polygons:
        li = list(poly.loop_indices)
        u = sum(uvs[i].uv.x for i in li) / len(li) % 1.0; v = 1 - sum(uvs[i].uv.y for i in li) / len(li)
        for k, r in R.items():
            if 'uv' in r and r['uv'][1] - 1e-3 <= v <= r['uv'][3] + 1e-3 and (r['kind'] in ('tile', 'stretch') or r['uv'][0] - 1e-3 <= u <= r['uv'][2] + 1e-3):
                break
            if 'uv_center' in r and abs(u - r['uv_center'][0]) < 0.008 and abs(v - r['uv_center'][1]) < 0.008:
                break
        else:
            continue
        for i in li:
            c = ca.data[i if ca.domain == 'CORNER' else me.loops[i].vertex_index].color
            acc.setdefault(k, []).append((c[0], c[1], c[2]))
    out = {}
    for k, cs in acc.items():
        cs.sort(key=lambda c: -(c[0] + c[1] + c[2])); top = cs[:max(1, len(cs) // 5)]
        out[k] = tuple(sum(c[j] for c in top) / len(top) for j in range(3))
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    return out


# the kit's near budgets (SPEC.md section 6), quartered: Yasin, 2 Dec 2026 "maximum a quarter of what we have now"
CLASSES = {'adu': 300, 'house': 1500, 'house_large': 2500, 'apartment': 3500, 'apartment_large': 5000, 'corner_shop': 2500,
           'civic': 5000, 'warehouse': 2000}


def budget_of(spec):
    c = spec['class']
    if c == 'shop_bays':   # 1200 per 6 m of frontage
        return int(1200 * spec['frontage_m'] / 6 / 4)
    if c == 'tower':       # 4000 per 10 storeys
        return None   # (ag_tower: 100 a storey)
    return CLASSES[c] // 4


def run(spec_path, out_root):
    spec = json.load(open(spec_path)); name = spec['name']
    if 'budget' not in spec and 'class' in spec:   # the kit class's near budget, quartered (Yasin, 2 Dec 2026)
        b_ = budget_of(spec)
        if b_: spec['budget'] = b_
    out = os.path.join(out_root, name); os.makedirs(out, exist_ok=True)
    kind = spec.get('kind', 'house')
    if kind == 'car':
        import ag_car; texset = ag_car.texset(spec)
    else:
        layout, texset = ag_mesh.ATLASES[spec.get('atlas', {'house': 'bld', 'sign': 'sign'}.get(kind, 'city'))]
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
    elif kind == 'sign':
        import ag_signs; h = ag_signs.Sign(spec)
    elif kind == 'car':
        h = ag_car.Car(spec); tint['*'] = srgb_to_lin(spec.get('paint', '#%02x%02x%02x' % tuple(int(v * 255) for v in h.c['paint'])))
    else:
        h = ag_house.House(spec)
    h.build()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    ob = h.m.build(name, tint, ao_dist=spec.get('ao_dist', {'house': 3.0, 'sign': 1.5, 'car': 0.7}.get(kind, 8.0)))
    t, v = ag_mesh.export(ob, os.path.join(out, '%s.glb' % name), texset, name)
    ag_mesh.export_col(h.m.cols, os.path.join(out, '%s_col.glb' % name))
    rep = {'name': name, 'class': spec.get('class'), 'budget': spec.get('budget') or (h.budget() if kind in ('tower', 'sign', 'car') else 375), 'about': spec.get('about', ''), 'spec': os.path.relpath(os.path.abspath(spec_path), ag_mesh.ROOT), 'tris': t, 'verts': v,
           'by_part': h.m.tris_by_part(), 'dropped': h.m.dropped, 'col_boxes': len(h.m.cols)}
    print('AG %-22s %5d tris %5d verts  (%d features dropped to fit)' % (name, t, v, len(h.m.dropped)))
    res = (ag_tower.check if kind == 'tower' else ag_signs.check if kind == 'sign' else ag_car.check if kind == 'car' else ag_check.check)(h, spec)
    if kind == 'car': rep['hubs'] = h.hubs(); rep['look'] = h.c['look']; rep['car_name'] = h.c['name']
    rep['checks'] = [{'check': b, 'ok': c, 'msg': d} for a, b, c, d in res]
    for a, b, c, d in res:
        print('  %-4s %-10s %s' % ('PASS' if c else 'FAIL', b, d))
    json.dump(rep, open(os.path.join(out, 'report.json'), 'w'), indent=1)
    return all(c for _, _, c, _ in res)


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:]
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
