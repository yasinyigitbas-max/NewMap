"""assetgen dressing: the facade and roof details the research brief found on these buildings (RESEARCH.md §2), made as
real geometry on the texture maker's materials and cards (ag_texmaker.py). Every piece is a feature with a priority, a
whole row of pieces is ONE feature (a budget drops a facade's sills or downspouts together, never a random scatter),
and fit() still holds the quarter budget.

Tier keys (ag_tower, box buildings) - all optional:
  cornice {h, out, region}      a projecting cornice at the parapet top (EIFS / sheet metal / corbel)        prio 2
  belts true|region             a belt course at every floor line (punched, shop)                             prio 3
  sills true                    a sill under and a lintel over each punched window                            prio 3
  pilasters n                   pilasters at the corners and every n bays (punched, shop)                     prio 2
  sign_band {h, region}         the fascia over the storefronts that carries the sign (raceway)               prio 1
  canopy {depth, z, posts}      a flat metal canopy over the walk on the shop sides                           prio 1
  tower_el {side, at, w, d, h, cap pyramid|hip|flat, region, sign}   the strip mall's tower element           prio 1
  parapet_steps [[side, at, w, h]]   the parapet raised over an entry bay                                     prio 1
  hoods true                    a hood over each roll-up, a small canopy over each man door                   prio 2
  wallpacks true                a wall-pack light over each service door, and along blank walls               prio 3
  downspouts true               downspouts on the back and sides (low buildings)                              prio 3
  meter [side, at]              a meter bank and its conduit                                                  prio 3
  docks [[side, at], ...]       dock doors in their seals, a canopy over the row                              prio 1-2
  louvres [[side, at, z], ...]  louvre panels (plant rooms, data centres)                                     prio 2
  mural [side, at]              a mural on a blank wall                                                       prio 1
  ghost [side, at, z]           a faded painted wall sign                                                     prio 2
  screens [[side, at, w, z0, z1], ...]   perforated metal screens (garages, plant)                            prio 1
  portal {side, at, w, h, d, region}     an entrance portal frame (dealerships, tilt-up entries)              prio 1
  wainscot {h, region}          a different-coloured band at the base (metal buildings)                       prio 2
  bands [[z, h, region], ...]   accent paint bands (tilt-up)                                                  prio 2
  bays [[side, at, w, depth, region], ...]   bump-outs with their own windows (5-over-1 apartments)           prio 1
  stair_tower {side, at, w, d, extra}         a glazed stair tower (parking structures)                       prio 0
  fire_escape {side, at, w}     landings, rails, stairs and a drop ladder (brick hotels)                      prio 1
Roof keys (spec 'roof'): ac n|'auto', skylights bool, hatch bool, vents n, screen bool  - rows of rooftop units,
  skylights in a grid, a hatch, vent stacks, a louvred screen round the plant                                 prio 3-4
  canopy_sides [side, ...]      the canopy on non-shop sides too (a covered walkway)
House keys (spec 'dress', ag_house: sheds, churches): wainscot, hoods, ridge_vent, wallpacks, docks, louvres, bands, hangar
  {side, h, leaves}, espadana {h, w, bells}, buttresses {sides, n}, quatrefoil [side, z], mural [side, at], rtu n."""
import math, random
from mathutils import Vector
from ag_mesh import UP

SIDES = ('front', 'right', 'back', 'left')
SIDE_PRIO = {'front': 0, 'left': 1, 'right': 1, 'back': 2}


def rng_of(spec):
    return random.Random(sum(ord(c) * (i + 1) for i, c in enumerate(spec.get('name', 'x'))))


class Face:
    """one face of a box building: P(s, z, out) = a + d*s + UP*z + n*out, length L"""
    def __init__(self, a, d, n, L, side):
        self.a, self.d, self.n, self.L, self.side = Vector(a), Vector(d), Vector(n), L, side

    def P(self, s, z, out=0.0):
        return self.a + self.d * s + UP * z + self.n * out

    def c2(self, s, out=0.0):
        p = self.P(s, 0, out); return (p.x, p.y)


def quad(m, F, s0, s1, z0, z1, out, reg, n=None):
    m.face([F.P(s0, z0, out), F.P(s1, z0, out), F.P(s1, z1, out), F.P(s0, z1, out)], n if n is not None else F.n, reg)


def ledge(m, F, s0, s1, z0, z1, out, reg, top=True, bottom=True):
    """a projecting band: its front, its underside, its top"""
    quad(m, F, s0, s1, z0, z1, out, reg)
    if bottom: m.face([F.P(s0, z0, 0), F.P(s1, z0, 0), F.P(s1, z0, out), F.P(s0, z0, out)], -UP, reg)
    if top: m.face([F.P(s0, z1, 0), F.P(s1, z1, 0), F.P(s1, z1, out), F.P(s0, z1, out)], UP, reg)


def blk(m, F, s, w, d, z0, z1, reg, sides='front left right top', out0=0.0):
    """a box standing on the face at s, w across, d out from the wall (starting out0 out)"""
    m.obox(F.c2(s, out0 + d / 2), F.d, F.n, w, d, z0, z1, reg, sides)


def card(m, F, s, z, w, h, reg, off=0.02):
    m.card(F.P(s, z), F.n, w, h, reg, off=off)


# =================================================================== box buildings (ag_tower tiers)
def tower_faces(tw, t):
    for side in SIDES:
        a, d, n, L = tw.frame(t, side); yield side, Face(a, d, n, L, side)


def dress_tier(tw, t, top_tier, ph):
    """the tier's dressing; ph: its parapet height (0 if the tier above hides it)"""
    m = tw.m; g = t.__dict__.get; kind = t.facade; low = t.z1 < 16.0
    flat = tw.flat_of(t)
    faces = dict(tower_faces(tw, t))
    pw = g('pier_w', 0.6)
    for side, F in faces.items():
        sp = SIDE_PRIO[side]; L = F.L; blank = side in (g('blank') or [])
        shop = kind == 'shop' and side in g('shop_sides', ['front'])
        # ---- cornice at the parapet top
        if g('cornice') and ph > 0:
            c = g('cornice'); c = c if isinstance(c, dict) else {}
            ch, co = c.get('h', 0.45), c.get('out', 0.35)
            m.feature('cornice', 2 + (sp > 0))
            ledge(m, F, -co, L + co, t.z1 + ph - ch, t.z1 + ph, co, c.get('region', flat))
        # ---- belt courses at the floor lines
        if g('belts') and kind in ('punched', 'shop', 'ribbon') and t.floors > 1:
            m.feature('belt', 3 + (sp > 0)); reg = g('belts') if isinstance(g('belts'), str) else flat
            for k in range(1, t.floors):
                z = t.z0 + k * t.fh; ledge(m, F, 0, L, z - 0.12, z + 0.08, 0.08, reg, top=True, bottom=True)
        # ---- pilasters
        if g('pilasters') and kind in ('punched', 'shop'):
            every = int(g('pilasters')); nb = max(1, round((L - 2 * pw) / g('bay', 3.0))); bw = (L - 2 * pw) / nb
            m.feature('pilaster', 2 + (sp > 0))
            for i in range(0, nb + 1, every):
                s = pw + bw * i if 0 < i < nb else (pw / 2 if i == 0 else L - pw / 2)
                blk(m, F, s, pw * 0.9, 0.18, t.z0, t.z1 + ph * 0.6, flat, 'front left right')
        # ---- the sign band (fascia and raceway) over the storefronts
        if shop and g('sign_band'):
            b = g('sign_band'); b = b if isinstance(b, dict) else {}
            z0 = b.get('z', 3.45); h = b.get('h', 0.9); m.feature('sign_band', 1 + (sp > 0))
            ledge(m, F, 0.1, L - 0.1, z0, z0 + h, 0.2, b.get('region', 'S_accent'))
        # ---- a flat canopy over the walk
        if (shop or side in g('canopy_sides', [])) and g('canopy'):   # (a shop front's canopy, or a covered walkway)
            c = g('canopy'); c = c if isinstance(c, dict) else {}
            dep, zc = c.get('depth', 2.4), c.get('z', 3.35); m.feature('canopy', 1 + (sp > 0)); reg = c.get('region', 'S_metal')
            blk(m, F, L / 2, L - 0.2, dep, zc, zc + 0.3, reg, 'front left right top bottom')
            if c.get('posts', True):
                nb = max(1, round(L / 6.0))
                for i in range(nb + 1):
                    s = 0.3 + (L - 0.6) * i / nb; blk(m, F, s, 0.16, 0.16, 0, zc, reg, 'front left right back', out0=dep - 0.3)
        # ---- door hoods and canopies, wall packs
        if t.z0 < 0.5:
            doors = [dd for dd in g('doors', []) if dd[0] == side]
            if g('hoods') and doors:
                m.feature('hood', 2 + (sp > 0))
                for dd in doors:
                    w_, h_ = m.R[dd[2]]['size_m']; s = tw.s_at(t, side, dd[1])
                    if 'rollup' in dd[2] or 'dock' in dd[2]: blk(m, F, s, w_ + 0.4, 0.45, h_ + 0.05, h_ + 0.5, 'S_metal', 'front left right top bottom')
                    else: blk(m, F, s, w_ + 0.6, 1.0, h_ + 0.25, h_ + 0.37, 'S_metal', 'front left right top bottom')
            if g('wallpacks'):
                m.feature('wallpack', 3 + (sp > 0)); spots = [tw.s_at(t, side, dd[1]) for dd in doors]
                if (blank or side == 'back') and t.z1 > 5:
                    spots += [L * (i + 0.5) / max(1, round(L / 14)) for i in range(max(1, round(L / 14)))]
                for s in spots:
                    card(m, F, s, min(t.z1 - 0.6, 4.6 if t.z1 > 6 else t.z1 - 0.6), 0.4, 0.3, 'O_wallpack', off=0.08)
        # ---- downspouts (low buildings: back and sides)
        if g('downspouts', low) and low and side != 'front':
            m.feature('downspout', 3 + (sp > 0)); n_ = max(1, round(L / 14))
            for i in range(n_ + 1):
                s = 0.45 + (L - 0.9) * i / n_
                blk(m, F, s, 0.14, 0.1, 0, t.z1 + min(ph, 0.3), 'S_metal', 'front left right')
        # ---- meter bank
        if g('meter') and g('meter')[0] == side:
            s = tw.s_at(t, side, g('meter')[1]); m.feature('meter', 3)
            card(m, F, s, 1.4, 1.2, 1.5, 'O_elec', off=0.06); blk(m, F, s + 0.3, 0.08, 0.06, 2.15, t.z1, 'S_metal', 'front left right')
        # ---- docks
        dk = [dd for dd in g('docks', []) if dd[0] == side]
        if dk:
            m.feature('dock', 1 + (sp > 0)); ss_ = [tw.s_at(t, side, dd[1]) for dd in dk]
            for s in ss_: card(m, F, s, 1.8, 3.6, 3.6, 'O_dock', off=0.04)
            m.feature('dock_canopy', 2 + (sp > 0))
            blk(m, F, (min(ss_) + max(ss_)) / 2, max(ss_) - min(ss_) + 5.0, 2.2, 4.3, 4.55, 'S_metal', 'front left right top bottom')
        # ---- louvres, mural, painted sign, screens
        for lv in g('louvres', []):
            if lv[0] == side: m.feature('louvre', 2 + (sp > 0)); card(m, F, tw.s_at(t, side, lv[1]), lv[2], 2.4, 1.2, 'O_louvre', off=0.03)
        if g('mural') and g('mural')[0] == side:
            m.feature('mural', 1); card(m, F, tw.s_at(t, side, g('mural')[1]), 2.8, 5.0, 3.0, 'O_mural', off=0.02)
        if g('ghost') and g('ghost')[0] == side:
            gs = g('ghost'); m.feature('ghost', 2); card(m, F, tw.s_at(t, side, gs[1]), gs[2], 6.0, 2.0, 'O_ghost', off=0.015)
        for sc in g('screens', []):
            if sc[0] == side:
                m.feature('screen', 1 + (sp > 0)); s = tw.s_at(t, side, sc[1])
                card(m, F, s, (sc[3] + sc[4]) / 2, sc[2], sc[4] - sc[3], 'O_perf', off=0.3)
        # ---- wainscot and accent bands
        if g('wainscot'):
            w_ = g('wainscot'); m.feature('wainscot', 2 + (sp > 0))
            ledge(m, F, 0, L, 0, w_.get('h', 1.2), 0.03, w_.get('region', 'S_accent'), bottom=False)
        if g('bands'):
            m.feature('band', 2 + (sp > 0))
            for z, h, reg in g('bands'): ledge(m, F, 0, L, z, z + h, 0.04, reg, bottom=False)
    # ---- the things that belong to one face each
    if g('portal'):
        p = g('portal'); F = faces[p.get('side', 'front')]; s = tw.s_at(t, F.side, p.get('at', 0)); w, h, d = p.get('w', 6), p.get('h', 7), p.get('d', 2.0)
        reg = p.get('region', 'S_acm'); m.feature('portal', 1)
        for sg in (-1, 1): blk(m, F, s + sg * (w / 2 - 0.35), 0.7, d, 0, h, reg, 'front left right top')
        blk(m, F, s, w, d, h - 1.2, h, reg, 'front left right top bottom')
    for side, at, w, h in g('parapet_steps', []):
        F = faces[side]; s = tw.s_at(t, side, at); m.feature('parapet_step', 1)
        blk(m, F, s, w, 0.35, t.z1, t.z1 + ph + h, flat, 'front left right top back', out0=-0.35)
    if g('tower_el'):
        te = g('tower_el'); F = faces[te.get('side', 'front')]; s = tw.s_at(t, F.side, te.get('at', 0))
        w, d, h = te.get('w', 5.0), te.get('d', 5.0), te.get('h', 4.0); top = t.z1 + ph + h; reg = te.get('region', flat)
        m.feature('tower_el', 1); blk(m, F, s, w, d, 0, top, reg, 'front left right back', out0=-d * 0.6)
        c = F.P(s, 0, d * 0.4 - d * 0.6 + 0.0); cx, cy = (F.P(s, 0, -d * 0.6 + d / 2)).x, (F.P(s, 0, -d * 0.6 + d / 2)).y
        ledge(m, F, s - w / 2 - 0.25, s + w / 2 + 0.25, top - 0.45, top, d * 0.4 + 0.25, flat)
        cap = te.get('cap', 'pyramid'); o = 0.4
        cs = [F.P(s - w / 2 - o, top, d * 0.4 + o), F.P(s + w / 2 + o, top, d * 0.4 + o), F.P(s + w / 2 + o, top, -d * 0.6 - o), F.P(s - w / 2 - o, top, -d * 0.6 - o)]
        if cap in ('pyramid', 'hip'):
            apex = Vector((cx, cy, top + te.get('cap_h', 2.4)))
            for a_, b_ in zip(cs, cs[1:] + cs[:1]):
                m.face([a_, b_, apex], (b_ - a_).cross(apex - a_), te.get('cap_region', 'S_clay'))
        else:
            m.face(cs, UP, 'S_flat')
        if te.get('sign'):
            sw, sh = m.R[te['sign']]['size_m']; m.card(F.P(s, top - 1.4, d * 0.4), F.n, min(w - 0.6, sw * 1.6), sh * 1.6, te['sign'], off=0.03)
    for side, at, w, dep, reg in g('bays', []):
        F = faces[side]; s = tw.s_at(t, side, at); m.feature('bay', 1 + (SIDE_PRIO[side] > 0))
        z0 = t.z0 + t.fh * (1 if t.floors > 1 else 0) - 0.3
        blk(m, F, s, w, dep, z0, t.z1 + ph + 0.4, reg, 'front left right top bottom')
        win = g('window', 'O_apt_slider'); ww, wh = m.R[win]['size_m']
        for k in range(1 if t.floors > 1 else 0, t.floors):
            m.card(F.P(s, t.z0 + k * t.fh + g('sill', 0.9) + wh / 2, dep), F.n, min(ww * 1.3, w - 0.6), wh, win, off=0.02)
    if g('stair_tower'):
        st = g('stair_tower'); F = faces[st.get('side', 'front')]; s = tw.s_at(t, F.side, st.get('at', 0)); w, d = st.get('w', 5.0), st.get('d', 5.0)
        top = t.z1 + ph + st.get('extra', 2.5); m.feature('stair_tower', 0)
        m.tiled(2 * 3.6, 0.0, blk, m, F, s, w, d, 0, top, 'W_curtain', 'front left right', out0=-0.2)
        blk(m, F, s, w + 0.3, d + 0.3, top, top + 0.6, 'S_wconcrete', 'front left right top', out0=-0.35)
    if g('fire_escape'):
        fe = g('fire_escape'); F = faces[fe.get('side', 'front')]; s = tw.s_at(t, F.side, fe.get('at', 0)); w = fe.get('w', 3.6); dep = 1.2
        m.feature('fire_escape', 1 if F.side == 'front' else 2)
        ks = range(1, t.floors) if t.z0 > 0.5 else range(1, t.floors)
        zs = [t.z0 + k * t.fh for k in ks] if t.z0 < 0.5 else [t.z0 + k * t.fh for k in range(0, t.floors)]
        for i, z in enumerate(zs):
            blk(m, F, s, w, dep, z - 0.08, z, 'S_black', 'top bottom front')
            A, B = F.P(s - w / 2, 0, dep), F.P(s + w / 2, 0, dep); m.strip((A.x, A.y), (B.x, B.y), z, z + 1.0, 'T_rail')
            if i + 1 < len(zs):   # (the stair to the next landing, alternating)
                sg = 1 if i % 2 == 0 else -1; z2 = zs[i + 1]; x0, x1 = s - sg * w * 0.4, s + sg * w * 0.4
                m.face([F.P(x0, z, dep * 0.15), F.P(x1, z2, dep * 0.15), F.P(x1, z2, dep * 0.7), F.P(x0, z, dep * 0.7)], UP + F.n * 0.01, 'S_black')
        if zs:   # (the drop ladder under the lowest landing)
            A, B = F.P(s + w / 2 - 0.6, 0, dep - 0.05), F.P(s + w / 2 - 0.1, 0, dep - 0.05); m.strip((A.x, A.y), (B.x, B.y), max(2.4, zs[0] - 2.6), zs[0], 'T_rail')


def behind_bay(t, side, s, s_of):
    for bside, at, w, dep, reg in t.__dict__.get('bays', []):
        if bside == side and abs(s - s_of(t, side, at)) < w / 2 + 0.3: return True
    return False


def roof_plant(tw, t, keep_out=None):
    """rows of rooftop units on a low roof, skylights in a grid, a hatch, vent stacks, a louvred screen round the plant
    (research §2: the roof is what a hill or a tower sees). keep_out: a rectangle (penthouse) to keep clear."""
    m = tw.m; r = tw.S.get('roof', {}); R = rng_of(tw.S); z = t.z1
    area = (t.x1 - t.x0) * (t.y1 - t.y0); ins = 2.0
    n_ac = r.get('ac', 'auto'); n_ac = max(1, min(12, int(area / 180))) if n_ac == 'auto' else int(n_ac)
    cells = []
    for x in range(int((t.x1 - t.x0 - 2 * ins) // 3.6)):
        for y in range(int((t.y1 - t.y0 - 2 * ins) // 3.2)):
            cx, cy = t.x0 + ins + 1.8 + x * 3.6, t.y0 + ins + 1.6 + y * 3.2
            if keep_out and keep_out[0] - 2 < cx < keep_out[2] + 2 and keep_out[1] - 2 < cy < keep_out[3] + 2: continue
            cells.append((cx, cy))
    R.shuffle(cells); cells.sort(key=lambda c: -c[1] + R.random() * 6)   # (plant toward the back, loosely)
    used = cells[:n_ac]
    if used:
        m.feature('ac', 3)
        for cx, cy in used:
            w_, d_, h_ = R.choice(((2.4, 1.5, 1.3), (1.8, 1.2, 1.1), (3.0, 1.8, 1.5)))
            m.box((cx - w_ / 2, cy - d_ / 2, z), (cx + w_ / 2, cy + d_ / 2, z + h_), 'S_metal', '+x -x +y -y +z', regs={'+z': 'O_vent'})
        if r.get('screen'):
            xs = [c[0] for c in used]; ys = [c[1] for c in used]; x0, x1, y0, y1 = min(xs) - 2.2, max(xs) + 2.2, min(ys) - 1.8, max(ys) + 1.8
            m.feature('plant_screen', 3)
            for a, b, n in (((x0, y0), (x1, y0), (0, -1, 0)), ((x1, y1), (x0, y1), (0, 1, 0)), ((x0, y1), (x0, y0), (-1, 0, 0)), ((x1, y0), (x1, y1), (1, 0, 0))):
                c = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z + 1.0)); L = (Vector(b) - Vector(a)).length
                m.card(c, n, L, 2.0, 'O_louvre', off=0.0)
    if r.get('skylights'):
        m.feature('skylight', 4)
        for x in range(int((t.x1 - t.x0 - 6) // 8)):
            for y in range(int((t.y1 - t.y0 - 6) // 8)):
                cx, cy = t.x0 + 5 + x * 8, t.y0 + 5 + y * 8
                if any(abs(cx - u[0]) < 2.8 and abs(cy - u[1]) < 2.2 for u in used): continue
                m.box((cx - 0.6, cy - 1.2, z), (cx + 0.6, cy + 1.2, z + 0.3), 'S_metal', '+x -x +y -y +z', regs={'+z': 'O_skylight'})
    if r.get('hatch', True) and (t.x1 - t.x0) > 8:
        m.feature('hatch', 4); cx, cy = t.x0 + 3.0, t.y1 - 3.0
        m.box((cx - 0.5, cy - 0.5, z), (cx + 0.5, cy + 0.5, z + 0.6), 'S_metal', '+x -x +y -y +z', regs={'+z': 'O_hatch'})
    if r.get('vents', 2):
        m.feature('vent_stack', 4)
        for i in range(int(r.get('vents', 2))):
            cx, cy = t.x0 + ins + R.random() * (t.x1 - t.x0 - 2 * ins), t.y0 + ins + R.random() * (t.y1 - t.y0 - 2 * ins)
            m.box((cx - 0.1, cy - 0.1, z), (cx + 0.1, cy + 0.1, z + 0.9), 'S_metal', '+x -x +y -y')
    if r.get('tank'): pass   # (ag_tower's crown makes the timber water tank)


# =================================================================== houses, sheds and churches (ag_house)
def house_face(h, blk_, side):
    a, b = blk_.side(side); a = Vector((*a, 0)); b = Vector((*b, 0)); L = (b - a).length
    from ag_house import NRM
    return Face(a, (b - a) / L, NRM[side], L, side)


def dress_house(h):
    """the shed / church / clubhouse dressing (spec 'dress')"""
    D = h.S.get('dress', {}); m = h.m
    if not D: return
    main = h.blocks[0]
    if D.get('wainscot'):
        w_ = D['wainscot']; m.feature('wainscot', 2)
        for bi, b in enumerate(h.blocks):
            for side in SIDES:
                F = house_face(h, b, side); runs, L = h.wall_runs(b, side)
                for s0, s1, zf in runs:
                    if zf > 0.05: continue
                    ledge(m, F, s0, s1, 0, w_.get('h', 1.2), 0.03, w_.get('region', 'S_accent'), bottom=False)
    for o in h.openings():
        b = h.blocks[o.get('block', 0)]; F = house_face(h, b, o['side']); s0, s1, zb, zt = h.ohole(b, o); s = (s0 + s1) / 2
        if D.get('hoods') and o['kind'] == 'garage':
            m.feature('hood', 2 + (SIDE_PRIO[o['side']] > 0)); blk(m, F, s, s1 - s0 + 0.4, 0.45, zt + 0.05, zt + 0.5, 'S_metal', 'front left right top bottom')
        if D.get('hoods') and o['kind'] == 'door':
            m.feature('hood', 2 + (SIDE_PRIO[o['side']] > 0)); blk(m, F, s, s1 - s0 + 0.6, 1.0, zt + 0.25, zt + 0.37, 'S_metal', 'front left right top bottom')
        if D.get('wallpacks') and o['kind'] in ('door', 'garage'):
            m.feature('wallpack', 3 + (SIDE_PRIO[o['side']] > 0)); card(m, F, s, min(b.plate - 0.5, zt + 0.9), 0.4, 0.3, 'O_wallpack', off=0.08)
    for lv in D.get('louvres', []):
        F = house_face(h, main, lv[0]); m.feature('louvre', 2 + (SIDE_PRIO[lv[0]] > 0)); card(m, F, main.s_of(lv[0], lv[1]), lv[2], 2.4, 1.2, 'O_louvre', off=0.03)
    if D.get('bands'):
        m.feature('band', 2)
        for side in SIDES:
            F = house_face(h, main, side)
            for z, hh, reg in D['bands']: ledge(m, F, 0, F.L, z, z + hh, 0.04, reg, bottom=False)
    if D.get('ridge_vent') and main.roof_spec['type'] == 'gable':
        r = main.roof_spec; top = h.roof_z((main.x0 + main.x1) / 2, (main.y0 + main.y1) / 2); m.feature('ridge_vent', 3)
        if r.get('ridge', 'x') == 'x':
            cy = (main.y0 + main.y1) / 2; m.box((main.x0 + 1.5, cy - 0.3, top - 0.05), (main.x1 - 1.5, cy + 0.3, top + 0.28), 'S_metal', '+x -x +y -y +z')
        else:
            cx = (main.x0 + main.x1) / 2; m.box((cx - 0.3, main.y0 + 1.5, top - 0.05), (cx + 0.3, main.y1 - 1.5, top + 0.28), 'S_metal', '+x -x +y -y +z')
    for dd in D.get('docks', []):
        F = house_face(h, main, dd[0]); s = main.s_of(dd[0], dd[1]); m.feature('dock', 1 + (SIDE_PRIO[dd[0]] > 0))
        card(m, F, s, 1.8, 3.6, 3.6, 'O_dock', off=0.04)
    if D.get('hangar'):
        hg = D['hangar']; side = hg.get('side', 'front'); F = house_face(h, main, side); L = F.L; hh = hg.get('h', main.plate - 1.0)
        pk = hg.get('pocket', 1.4); n_ = hg.get('leaves', 4); lw = (L - 2 * pk) / n_; m.feature('hangar', 0)
        for i in range(n_):
            s0 = pk + i * lw
            quad(m, F, s0 + 0.03, s0 + lw - 0.03, 0.05, hh, 0.25, hg.get('region', 'W_metal_rib'))
            m.face([F.P(s0, hh, 0), F.P(s0 + lw, hh, 0), F.P(s0 + lw, hh, 0.25), F.P(s0, hh, 0.25)], UP, 'S_metal')
            card(m, F, s0 + lw / 2, hh * 0.72, min(4.0, lw - 0.4), 0.8, 'O_hangar_win', off=0.27)
        m.feature('hangar', 1)
        blk(m, F, L / 2, L, 0.6, 0.0, 0.12, 'S_metal', 'front top')   # (the bottom rail)
        for s in (pk / 2, L - pk / 2): blk(m, F, s, pk, 1.6, 0, hh + 0.6, h.blocks[0].wall_reg, 'front left right top')
    if D.get('espadana'):
        e = D['espadana']; side = e.get('side', 'front'); F = house_face(h, main, side); L = F.L
        pk = h.roof_z((main.x0 + main.x1) / 2, (main.y0 + main.y1) / 2); w = e.get('w', L * 0.55); top = pk + e.get('h', 3.0)
        s = L / 2; z0 = main.plate; m.feature('espadana', 0); reg = main.wall_reg
        pts = [F.P(s - w / 2, z0, 0.02), F.P(s + w / 2, z0, 0.02), F.P(s + w / 2, top - 1.0, 0.02), F.P(s + w * 0.25, top - 0.4, 0.02), F.P(s, top, 0.02), F.P(s - w * 0.25, top - 0.4, 0.02), F.P(s - w / 2, top - 1.0, 0.02)]
        m.face(pts, F.n, 'S_' + reg[2:] if reg.startswith('W_') else reg)
        m.face([p - F.n * 0.7 for p in pts], -F.n, 'S_' + reg[2:] if reg.startswith('W_') else reg)
        for a_, b_ in zip(pts[1:], pts[2:] + pts[:1]):
            if (b_ - a_).length > 1e-4:
                nn = (b_ - a_).cross(F.n) * -1 if (b_ - a_).cross(F.n).z < 0 else (b_ - a_).cross(F.n)
                m.face([a_, b_, b_ - F.n * 0.7, a_ - F.n * 0.7], nn, 'S_white')
        nb = e.get('bells', 2)
        for i in range(nb):
            bs = s - w / 2 + w * (i + 0.5) / nb; card(m, F, bs, (z0 + top - 1.0) / 2 + 0.6, min(1.0, w / nb - 0.4), 1.4, 'O_bell', off=0.04)
    if D.get('buttresses'):
        bt = D['buttresses']; m.feature('buttress', 1)
        for side in bt.get('sides', ['left', 'right']):
            F = house_face(h, main, side); L = F.L; n_ = bt.get('n', 4)
            for i in range(n_):
                s = L * (i + 0.5) / n_ if bt.get('between') else 0.6 + (L - 1.2) * i / max(1, n_ - 1)
                zt = main.plate - 0.6; w, d = 0.7, 0.9
                for sg, nn in ((-1, -F.d), (1, F.d)):
                    m.face([F.P(s + sg * w / 2, 0, 0), F.P(s + sg * w / 2, 0, d), F.P(s + sg * w / 2, zt - 1.2, d), F.P(s + sg * w / 2, zt, 0)], nn, 'S_' + main.wall_reg[2:])
                m.face([F.P(s - w / 2, 0, d), F.P(s + w / 2, 0, d), F.P(s + w / 2, zt - 1.2, d), F.P(s - w / 2, zt - 1.2, d)], F.n, 'S_' + main.wall_reg[2:])
                m.face([F.P(s - w / 2, zt - 1.2, d), F.P(s + w / 2, zt - 1.2, d), F.P(s + w / 2, zt, 0), F.P(s - w / 2, zt, 0)], F.n + UP, 'S_clay')
    if D.get('quatrefoil'):
        side, z = D['quatrefoil']; F = house_face(h, main, side); m.feature('quatrefoil', 1); card(m, F, F.L / 2, z, 1.2, 1.2, 'O_quatrefoil', off=0.03)
    if D.get('mural'):
        side, at = D['mural']; F = house_face(h, main, side); m.feature('mural', 1); card(m, F, main.s_of(side, at), 2.8, 5.0, 3.0, 'O_mural', off=0.02)
    if D.get('rtu') and main.roof_spec['type'] == 'flat':
        R = rng_of(h.S); m.feature('ac', 3); z = main.plate
        for i in range(int(D['rtu'])):
            cx = main.x0 + 3 + R.random() * (main.x1 - main.x0 - 6); cy = main.y0 + 3 + R.random() * (main.y1 - main.y0 - 6)
            m.box((cx - 1.1, cy - 0.7, z), (cx + 1.1, cy + 0.7, z + 1.2), 'S_metal', '+x -x +y -y +z', regs={'+z': 'O_vent'})
