"""assetgen marks (3 Dec 2026; reports/FOUNDATION PLAN.md section 6: "Every model also carries its marks ... The game
reads the marks; it never searches for them"). What a new-kit model's glb holds beside its drawn mesh, and how:

  node "<name>"            the model: one mesh, one material. extras: kind, class, front_m, w, d, top, storeys, and
                           party {side: the neighbour's height the model was made for}
  node "door_<i>"          the leaf of a door that opens: its own mesh (4 triangles, the model's material); the node's
                           origin is the hinge, the leaf is closed; the game swings it about +y
  node "shadow"            the building's shadow box: 10 triangles (four walls and a top), no material, 5 cm inside the walls
  node "shadow_thin_<i>"   a thin shadow box of an awning, a marquee or the storeys over an arcade: 10 triangles each
  node "col"               the collision: closed boxes as one mesh (12 triangles a box), no material;
                           extras.boxes = [{lo, hi, base, what}] so the game can make box shapes without reading the mesh
  node "mark_<kind>_<i>"   a mark: an EMPTY node at the mark's place; extras hold the rest. Kinds:
     door     normal (the way out to the street), w, h, opens (true: a real opening, leaf = the leaf's node name, hinge),
              use (what is behind it: a hint for the block card)
     sign     normal, w, h, type fascia | blade | plate | marquee | marquee_side | neon, sign (a region of the sign sheet
              that fits, a hint), two_sided
     lamp     normal (the way the light looks), what
     people   type doorway | window | bench | counter | counter_staff | queue; normal (the way the person faces) or dir
              (a queue's direction) and places / seats
     edge     to (the edge's other end), height (metres above the ground), band (the move for that height), what; an edge
              on the roof also has from_roof and band_from_roof
All places and directions are in the glb's own frame: x along the street, y up, z toward the street (the front faces +z);
metres. report.json lists the same marks under "marks"."""
import numpy as np
import ag_mesh, ag_budget


def g(v):
    return [round(float(c), 4) for c in ag_mesh.b2g(tuple(v))]


def pack(f):
    """a built Front -> (meshes for the shadow boxes and the collision, the marks as empty nodes, the report's lines)"""
    main, thin = f.shadow_boxes()
    meshes = []
    P, I = ag_mesh.box_mesh([main], top_only_walls=True)
    slo = [min(a, b) for a, b in zip(g(main[0]), g(main[1]))]; shi = [max(a, b) for a, b in zip(g(main[0]), g(main[1]))]
    meshes.append(dict(name='shadow', P=P, I=I, extras={'shadow_box': True, 'inset_m': ag_budget.asset('shadow_box')['inset_m'], 'lo': slo, 'hi': shi}))
    for i, b in enumerate(thin):
        P, I = ag_mesh.box_mesh([b], top_only_walls=True)
        meshes.append(dict(name='shadow_thin_%d' % i, P=P, I=I, extras={'shadow_box': True, 'thin': True}))
    boxes = [c['box'] for c in f.col]
    P, I = ag_mesh.box_mesh(boxes)
    def glo(c): lo, hi = c['box']; a, b = ag_mesh.b2g(lo), ag_mesh.b2g(hi); return [round(min(a[k], b[k]), 4) for k in range(3)], [round(max(a[k], b[k]), 4) for k in range(3)]
    meshes.append(dict(name='col', P=P, I=I, extras={'collision': True, 'boxes': [dict(lo=glo(c)[0], hi=glo(c)[1], base=round(c['base'], 4), what=c['what']) for c in f.col]}))
    nodes, listed, count = [], [], {}
    for m in f.marks:
        k = m['kind']; i = count.get(k, 0); count[k] = i + 1
        e = {key: (g(v) if key in ('normal', 'to', 'dir', 'hinge') else v) for key, v in m.items() if key != 'pos'}
        nodes.append({'name': 'mark_%s_%d' % (k, i), 'translation': g(m['pos']), 'extras': e})
        listed.append(dict(e, name='mark_%s_%d' % (k, i), pos=g(m['pos'])))
    rep = {'marks_count': dict(count, total=len(f.marks)), 'marks': listed,
           'shadow': {'box_tris': 10, 'thin_boxes': len(thin), 'tris': 10 * (1 + len(thin)), 'lo': slo, 'hi': shi},
           'nodes': ['<name>: the model'] + ['door_%d: a leaf' % i for i in range(len(f.doors))] + ['shadow'] + ['shadow_thin_%d' % i for i in range(len(thin))] + ['col', 'mark_*: %d' % len(f.marks)]}
    return meshes, nodes, rep
