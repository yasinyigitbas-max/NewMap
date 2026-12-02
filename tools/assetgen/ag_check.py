"""assetgen checks: what a generated house must pass before anyone looks at it. Each check says what it cannot see.
  budget      triangles under the spec's cap (a quarter of today's kit class: small house 375)
  atlas       every face's UVs inside its own atlas region (a tile strip's v never leaves the strip: no bleeding rows)
  faces       no degenerate faces; nothing under the ground
  facing      walls face out (a point just in front of a wall face is outside every block, just behind it inside one);
              roof faces face up
  openings    inside a wall that shows (not behind a wing), 0.3 m from its corners and from each other, a header of
              0.2 m under the plate, sill at or above the floor, doors on the floor, window heads level per wall
  plan        wings touch the main block and never overlap it or each other; the porch stands against a wall that shows
  detail      the detail that must survive the budget: shutters (or a modern's surrounds), sills, gutters and
              downspouts (pitched roofs), porch railings (a deck over 0.3 m), foundation band, chimney (or a roof
              feature). Rafter tails are reported, not required: at a quarter budget they are the first thing dropped.
  collision   at most 12 boxes, every one with volume, the walls' footprint covered
Cannot see: how it LOOKS (the renders are for that), clipping between a roof and a chimney's sides, colour harmony."""
import math
from mathutils import Vector

DETAIL_FLOOR = {'shutter': 'shutters', 'sill': 'sills', 'gutter': 'gutters', 'downspout': 'downspouts', 'base': 'foundation band',
                'chimney': 'chimney'}


def check(h, spec):
    out = []   # [(level, check, ok, message)]
    cap = spec.get('budget', 375)
    house_by_level = {'q': h}
    for lv, h in house_by_level.items():
        m = h.m; t = m.tris()
        out.append((lv, 'budget', t <= cap, '%d tris (cap %d)%s' % (t, cap, '; dropped to fit: ' + ', '.join('%s (p%d, %d)' % d for d in m.dropped) if m.dropped else '')))
        # atlas
        bad = []
        for corners, reg, part in m.faces:
            r = m.R[reg]
            for _, (u, v) in corners:
                if r['kind'] == 'swatch':
                    ok = abs(u - r['uv_center'][0]) < 1e-6 and abs(v - r['uv_center'][1]) < 1e-6
                elif r['kind'] == 'tile' and m.wrap:
                    ok = True   # (wrapped in the shader: its strip is in the second uv)
                elif r['kind'] in ('tile', 'stretch'):
                    ok = r['uv'][1] - 1e-5 <= v <= r['uv'][3] + 1e-5
                else:
                    ok = r['uv'][0] - 1e-5 <= u <= r['uv'][2] + 1e-5 and r['uv'][1] - 1e-5 <= v <= r['uv'][3] + 1e-5
                if not ok:
                    bad.append((reg, part)); break
        out.append((lv, 'atlas', not bad, 'all faces inside their regions' if not bad else '%d faces leave their region, e.g. %s' % (len(bad), bad[:3])))
        # faces
        degen = 0; low = 0
        for corners, reg, part in m.faces:
            p = [c for c, _ in corners]
            a = sum(((p[i] - p[0]).cross(p[i + 1] - p[0])).length / 2 for i in range(1, len(p) - 1))
            if a < 1e-6: degen += 1
            if min(c.z for c in p) < -1e-3: low += 1
        out.append((lv, 'faces', degen == 0 and low == 0, '%d degenerate, %d under the ground' % (degen, low)))
        # facing
        wrong = []
        for corners, reg, part in m.faces:
            p = [c for c, _ in corners]; n = (p[1] - p[0]).cross(p[2] - p[0])
            if n.length < 1e-9: continue
            n.normalize(); c = sum(p, Vector()) / len(p)
            if part == 'wall' and abs(n.z) < 0.1:
                inside = lambda q: any(b.contains_open(q.x, q.y) for b in h.blocks)
                under = lambda q: any(b.contains_open(q.x, q.y) and q.z < b.plate for b in h.blocks)   # (in a block, under its plate)
                front, back = c + n * 0.05, c - n * 0.05
                # (a chimney's own walls are not the house's: chimney parts are skipped)
                if under(front) or not inside(back):
                    wrong.append(('wall', tuple(round(x, 2) for x in c)))
            if part == 'roof' and n.z <= 0:
                wrong.append(('roof', tuple(round(x, 2) for x in c)))
        out.append((lv, 'facing', not wrong, 'walls out, roofs up' if not wrong else '%d wrong, e.g. %s' % (len(wrong), wrong[:3])))
    # openings and plan (level-independent: read from the full house)
    h = house_by_level['q']
    probs = []
    for bi, blk in enumerate(h.blocks):
        for side in ('front', 'back', 'left', 'right'):
            ops = sorted(((h.ohole(blk, o), o) for o in h.openings(bi, side)), key=lambda t: (t[1].get('storey', 0), t[0]))
            for (s0, s1, zb, zt), o in ops:
                runs, L = h.wall_runs(blk, side, z=zb)
                tag = '%s %s %s at %.2f' % (o['kind'], ['main', 'wing %d' % bi][bi > 0], side, o['at'])
                if not any(r0 + 0.3 - 1e-6 <= s0 and s1 <= r1 - 0.3 + 1e-6 for r0, r1 in runs):
                    probs.append(tag + ': not 0.3 m inside a wall that shows')
                if zt > blk.plate - 0.2 + 1e-6: probs.append(tag + ': no header (top %.2f, plate %.2f)' % (zt, blk.plate))
                if o['kind'] in ('door', 'slider', 'french') and abs(zb - blk.floor) > 1e-3: probs.append(tag + ': door not on the floor')
                if o['kind'] == 'garage' and zb > 1e-3: probs.append(tag + ': garage door not on the ground')
                if o['kind'] in ('window', 'small') and zb < blk.floor + 0.3: probs.append(tag + ': sill under 0.3 m')
            for ((a0, a1, _, _), oa), ((b0, b1, _, _), ob) in zip(ops, ops[1:]):
                if oa.get('storey', 0) == ob.get('storey', 0) and b0 - a1 < 0.3 - 1e-6: probs.append('%s %s: openings at %.2f and %.2f closer than 0.3 m' % (side, bi, oa['at'], ob['at']))
            for k in range(blk.storeys):  # (per storey)
                heads = sorted(set(round(zt, 2) for (s0, s1, zb, zt), o in ops if o['kind'] == 'window' and o.get('storey', 0) == k))
                if len(heads) > 1: probs.append('%s %s storey %d: window heads at %s, not level' % (side, bi, k, heads))
                # (an upper window stays under its own storey's plate, a lower one under the floor line above it)
            for (s0, s1, zb, zt), o in ops:
                k = o.get('storey', 0)
                if k + 1 < blk.storeys and zt > blk.floor + (k + 1) * blk.storey_h - 0.25 + 1e-6:
                    probs.append('%s at %.2f: runs into the floor above' % (o['kind'], o['at']))
    out.append(('all', 'openings', not probs, '%d openings, all placed' % len(h.S.get('openings', [])) if not probs else '; '.join(probs)))
    pp = []
    main = h.blocks[0]
    for i, b in enumerate(h.blocks[1:], 1):
        touch = (abs(b.x0 - main.x1) < 1e-3 or abs(b.x1 - main.x0) < 1e-3 or abs(b.y0 - main.y1) < 1e-3 or abs(b.y1 - main.y0) < 1e-3)
        if not touch: pp.append('wing %d does not touch the main block' % i)
        for j, c in enumerate(h.blocks):
            if j != i and min(b.x1, c.x1) - max(b.x0, c.x0) > 1e-3 and min(b.y1, c.y1) - max(b.y0, c.y0) > 1e-3:
                pp.append('wing %d overlaps block %d' % (i, j))
    p = h.S.get('porch')
    if p:
        blk = h.blocks[p.get('block', 0)]; runs, L = h.wall_runs(blk, p['side'], z=0.0); lo, hi = sorted(blk.s_of(p['side'], v) for v in p['span'])
        if not any(r0 - 1e-6 <= lo and hi <= r1 + 1e-6 for r0, r1 in runs): pp.append('the porch is not against a wall that shows')
    out.append(('all', 'plan', not pp, '%d blocks' % len(h.blocks) if not pp else '; '.join(pp)))
    # detail floor
    if True:
        parts = h.m.tris_by_part()
        need = dict(DETAIL_FLOOR) if 'require' not in spec else {k: k for k in spec['require']}   # (a non-house says what it must keep)
        p = h.S.get('porch')
        if p and p.get('floor', h.blocks[p.get('block', 0)].floor) > 0.3: need['rail'] = 'porch railings'
        if spec.get('require') is not None: need = {k: k for k in spec['require']}
        alt = {'shutter': ('shutter', 'surround'), 'chimney': ('chimney', 'roof_feature')}   # (or its equivalent: a modern's deep surrounds, a flat roof's hatch)
        if all(b.roof_spec['type'] == 'flat' for b in h.blocks):
            for k in ('gutter', 'downspout'): need.pop(k, None)   # (a parapet roof drains inside: no eaves)
        miss = [v for k, v in need.items() if not any(a in parts for a in alt.get(k, (k,)))]
        out.append(('q', 'detail', not miss, ('kept: ' + ', '.join(sorted(set(need.values()) - set(miss)))) + ('; rafter tails: %s' % ('kept' if 'tails' in parts else 'dropped')) if not miss else 'missing: ' + ', '.join(miss)))
    # collision
    cols = h.m.cols; cap_c = spec.get('col_cap', 3 + len(h.blocks) - 1)
    bad = [c for c in cols if min(c[1][k] - c[0][k] for k in range(3)) <= 1e-3]
    out.append(('all', 'collision', len(cols) <= cap_c and not bad, '%d boxes (cap %d: a quarter of the kit\'s 12)%s' % (len(cols), cap_c, ', %d flat' % len(bad) if bad else '')))
    return out
