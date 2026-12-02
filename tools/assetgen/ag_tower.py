"""assetgen towers: a high-rise described in a spec -> ONE model at a quarter of today's budget (SPEC class: high-rise
4000 tris per 10 storeys; quarter: 1000 per 10 storeys, i.e. 100 a storey), on the city atlas and its quarter set.

What makes a tower cheap and still a tower:
 - the shader wraps tile strips (kit_q.gdshader): a whole concrete or stucco face is ONE quad at any height;
 - the facade's rhythm is real geometry only where it changes the outline or throws a shadow: piers and fins run
   the FULL height of a tier in one piece (6 tris each whatever the floor count); a floor costs only its spandrel or
   its floor line; glass is one plane per face behind them;
 - the street sees a real podium: storefront cards, an entrance with a canopy, a plinth;
 - the skyline sees a real crown: setbacks with terraces, parapets, a mechanical penthouse, a spire, mast or fins;
 - every feature has a priority (0 shell; 1 the facade's rhythm and the street front; 2 the crown's details; 3 roof
   clutter) and fit() drops the least seen first if a spec asks for more than its budget.

Spec (metres; Blender frame x right, -y front (the street), z up) - see specs/tower_*.json:
  kind "tower", name, atlas "city", budget (default 100 x storeys), tints {region: "#rrggbb"}
  floor_h (3.6), podium: {h, wall, storefronts (bool), entrance {side, at, w}, canopy (bool)}
  tiers: [{x0, y0, x1, y1, floors, facade grid|curtain|ribbon|punched, bay (m), wall, window (punched: a card region),
           balconies (punched: bool), pier_w, recess}]   bottom to top; each sits inside the one below (a setback)
  crown: {type parapet|penthouse|spire|mast|fins, h, parapet}   roof: {ac: n, tank: bool}"""
import math
from mathutils import Vector
from ag_mesh import Mesh, UP
import ag_dress

SIDES = ('front', 'right', 'back', 'left')
NRM = {'front': Vector((0, -1, 0)), 'back': Vector((0, 1, 0)), 'left': Vector((-1, 0, 0)), 'right': Vector((1, 0, 0))}


class Tier:
    def __init__(self, t, z0, fh):
        self.__dict__.update(t); self.z0 = z0; self.fh = t.get('floor_h', fh); self.z1 = z0 + self.floors * self.fh

    def side(self, s):
        x0, y0, x1, y1 = self.x0, self.y0, self.x1, self.y1
        return {'front': ((x0, y0), (x1, y0)), 'back': ((x1, y1), (x0, y1)), 'left': ((x0, y1), (x0, y0)), 'right': ((x1, y0), (x1, y1))}[s]


class Tower:
    def __init__(self, spec):
        self.S = spec; self.m = Mesh(spec.get('atlas', 'city')); self.fh = spec.get('floor_h', 3.6)
        pod = spec.get('podium'); self.ph = pod['h'] if pod else 0.0
        z = self.ph; self.tiers = []
        for t in spec['tiers']:
            self.tiers.append(Tier(t, z, self.fh)); z = self.tiers[-1].z1
        self.storeys = (1 if pod else 0) + sum(t.floors for t in self.tiers)
        self.groups = {}
        self.top = z

    def frame(self, t, side):
        a, b = t.side(side); a = Vector((*a, 0)); b = Vector((*b, 0)); L = (b - a).length; d = (b - a) / L
        return a, d, NRM[side], L

    # ------------------------------------------------------------------ facades
    def facade(self, t, above=None):
        """above: the tier standing on this one; on the same footprint it hides this tier's parapet and roof"""
        m = self.m; kind = t.facade
        same = above is not None and (above.x0, above.y0, above.x1, above.y1) == (t.x0, t.y0, t.x1, t.y1)
        glass = t.__dict__.get('glass', 'W_curtain'); mat = t.__dict__.get('wall', 'W_concrete'); flat = self.flat_of(t)
        rec = t.__dict__.get('recess', 0.3); pw = t.__dict__.get('pier_w', 0.6); bay = t.__dict__.get('bay', 3.0)
        for side in SIDES:
            a, d, n, L = self.frame(t, side)
            P = lambda s, z, out=0.0: a + d * s + UP * z + n * out
            Q = lambda s0, s1, z0, z1, out, reg, nn=n: m.face([P(s0, z0, out), P(s1, z0, out), P(s1, z1, out), P(s0, z1, out)], nn, reg)
            nb = max(1, round((L - 2 * pw) / bay)); bw = (L - 2 * pw) / nb
            inner = [pw + bw * i for i in range(1, nb)]
            if kind in ('grid', 'curtain'):   # (the curtain wall material: two floors a tile, counted from the tier's base)
                m.feature('glass', 0)
                m.tiled(2 * t.fh, t.z0, Q, 0 if kind == 'curtain' else pw, L if kind == 'curtain' else L - pw, t.z0, t.z1, -rec if kind == 'grid' else 0.0, glass)
            if kind == 'grid':
                # corner piers, the full height: front face and the face into the recess
                m.feature('pier', 0)
                for s0, s1, inner_side in ((0, pw, pw), (L - pw, L, L - pw)):
                    Q(s0, s1, t.z0, t.z1, 0.0, flat)
                    sg = 1 if inner_side == pw else -1
                    m.face([P(inner_side, t.z0, 0), P(inner_side, t.z0, -rec), P(inner_side, t.z1, -rec), P(inner_side, t.z1, 0)], d * sg, flat)
                m.feature('pier', 1)
                for s in inner:   # (the bay piers: front and both sides, one piece up the whole tier)
                    w = pw * 0.6
                    Q(s - w / 2, s + w / 2, t.z0, t.z1, 0.0, flat)
                    for sg in (-1, 1):
                        e = s + sg * w / 2
                        m.face([P(e, t.z0, 0), P(e, t.z0, -rec), P(e, t.z1, -rec), P(e, t.z1, 0)], d * sg, flat)
                for k in range(t.floors):   # the spandrels: a solid band over each floor's glass, front, sill and head
                    z0 = t.z0 + k * t.fh; zs = z0 + t.fh - 1.0
                    m.feature('spandrel', 1)
                    Q(pw, L - pw, zs, z0 + t.fh, 0.0, t.__dict__.get('spandrel', flat))
                    m.face([P(pw, zs, 0), P(L - pw, zs, 0), P(L - pw, zs, -rec), P(pw, zs, -rec)], -UP, flat)
                    m.face([P(pw, z0 + t.fh, 0), P(L - pw, z0 + t.fh, 0), P(L - pw, z0 + t.fh, -rec), P(pw, z0 + t.fh, -rec)], UP, flat)
            elif kind == 'curtain':
                m.feature('fin', 1)
                for s in [pw / 2] + inner + [L - pw / 2]:   # (mullion fins standing off the glass, full height)
                    w = 0.12; f = t.__dict__.get('fin', 0.45); reg = t.__dict__.get('fin_region', 'S_metal')
                    Q(s - w / 2, s + w / 2, t.z0, t.z1, f, reg)
                    for sg in (-1, 1):
                        e = s + sg * w / 2
                        m.face([P(e, t.z0, 0), P(e, t.z0, f), P(e, t.z1, f), P(e, t.z1, 0)], d * sg, reg)
                for k in range(1, t.floors):   # (floor lines: the slab edge behind the glass)
                    m.feature('floorline', 2)
                    z = t.z0 + k * t.fh
                    Q(0, L, z - 0.12, z + 0.12, 0.02, t.__dict__.get('line_region', 'S_metal'))
            elif kind in ('ribbon', 'punched', 'shop'):
                m.feature('wall', 0); m.wall(P(0, 0), P(L, 0), t.z0, t.z1, mat)   # (one quad: the shader wraps its rows)
                for k in range(t.floors):
                    z0 = t.z0 + k * t.fh
                    if kind == 'ribbon':   # a glass band each floor on the wall (the wall is one solid quad, so the band
                        # is a card on its face, never set behind it), a drip head over it and a sill ledge under it
                        m.feature('window', 0); zb, zt = z0 + 0.9, z0 + t.fh - 0.5
                        # (the band: the ribbon glass material, its tile the band's height; a card for an older spec)
                        wr = t.__dict__.get('window', 'W_ribbon_glass')
                        if m.R[wr]['kind'] == 'tile': m.tiled(zt - zb, zb, Q, pw, L - pw, zb, zt, 0.015, wr)
                        else: m.card(P(L / 2, (zb + zt) / 2), n, L - 2 * pw, zt - zb, wr)
                        m.feature('reveal', 1)
                        m.face([P(pw, zt, 0), P(L - pw, zt, 0), P(L - pw, zt, 0.12), P(pw, zt, 0.12)], -UP, flat)
                        m.face([P(pw, zb, 0), P(L - pw, zb, 0), P(L - pw, zb, 0.12), P(pw, zb, 0.12)], UP, flat)
                    elif kind == 'shop' and k == 0 and side in t.__dict__.get('shop_sides', ('front',)):
                        self.shopfront(t, side, P, n, d, L, nb, bw, pw)
                    else:   # punched windows on the bays (cards); balconies on the long faces
                        win = t.__dict__.get('window', 'O_apt_slider'); ww, wh = m.R[win]['size_m']
                        if k == 0 and t.__dict__.get('ground_window'): win = t.ground_window; ww, wh = m.R[win]['size_m']
                        for i in range(nb):
                            if k == 0 and any(dd[0] == side and abs(pw + bw * (i + 0.5) - self.s_at(t, side, dd[1])) < bw / 2 for dd in t.__dict__.get('doors', [])):
                                continue   # (a door's bay)
                            if t.__dict__.get('blank') and side in t.blank: continue
                            s = pw + bw * (i + 0.5)
                            if ag_dress.behind_bay(t, side, s, self.s_at): continue   # (a bump-out has its own windows)
                            # (onto a balcony: a patio door from the floor; elsewhere the window on its sill)
                            onto = t.__dict__.get('balconies') and side in ('front', 'back') and i % 2 == 0 and k > 0
                            wr = t.__dict__.get('balcony_door', 'O_patio') if onto else win; w2, h2 = m.R[wr]['size_m']
                            sill = 0.05 if onto else t.__dict__.get('sill', 0.9)
                            m.feature('window', 0); m.card(P(s, z0 + sill + h2 / 2), n, min(w2 * 1.2, bw - 0.6), h2, wr)
                            if t.__dict__.get('sills') and not onto:   # (a face's sills and lintels: one feature)
                                key = ('sill', id(t), side)
                                if key not in self.groups:
                                    m.feature('sill', 3 + (side != 'front')); self.groups[key] = (m.prio, m.seq)
                                m.prio, m.seq = self.groups[key]; m.part = 'sill'; ww_ = min(w2 * 1.2, bw - 0.6)
                                cc = P(s, 0, 0.05)
                                m.obox((cc.x, cc.y), d, n, ww_ + 0.2, 0.1, z0 + sill - 0.1, z0 + sill, flat, 'front top')
                                m.face([P(s - ww_ / 2 - 0.1, z0 + sill + h2, 0.04), P(s + ww_ / 2 + 0.1, z0 + sill + h2, 0.04), P(s + ww_ / 2 + 0.1, z0 + sill + h2 + 0.22, 0.04), P(s - ww_ / 2 - 0.1, z0 + sill + h2 + 0.22, 0.04)], n, flat)
                            if t.__dict__.get('balconies') and side in ('front', 'back') and i % 2 == 0 and k > 0:
                                # (all of a face's balconies are ONE feature: a budget drops a whole face's pattern, never a
                                # random scatter of them)
                                key = ('balcony', id(t), side)
                                if key not in self.groups:
                                    m.feature('balcony', 1 if side == 'front' else 2); self.groups[key] = (m.prio, m.seq)
                                m.prio, m.seq = self.groups[key]; m.part = 'balcony'
                                bw2 = min(bw * 0.8, 3.0); dep = 1.2
                                c = P(s, 0, dep / 2)
                                m.obox((c.x, c.y), d, n, bw2, dep, z0 - 0.18, z0, 'S_wconcrete', 'front left right top bottom')
                                A, B = P(s - bw2 / 2, 0, dep), P(s + bw2 / 2, 0, dep)
                                m.strip((A.x, A.y), (B.x, B.y), z0, z0 + 1.05, 'T_rail')
            # service doors, rollups, gates on the ground floor (doors: [[side, at, region], ...])
            if t.z0 < 0.5:
                for dd in t.__dict__.get('doors', []):
                    if dd[0] != side: continue
                    w_, h_ = m.R[dd[2]]['size_m']; m.feature('door', 0)
                    m.card(P(self.s_at(t, side, dd[1]), h_ / 2 + 0.02), n, w_, h_, dd[2])
            if same: continue
            # the parapet over the tier: the facade's plane carried up, its cap
            ph = t.__dict__.get('parapet', 1.1)
            m.feature('parapet', 0)
            if kind in ('ribbon', 'punched'):
                m.wall(P(0, 0), P(L, 0), t.z1, t.z1 + ph, mat)
            else:
                Q(0, L, t.z1, t.z1 + ph, 0.0, flat)
            m.face([P(0, t.z1 + ph, 0.05), P(L, t.z1 + ph, 0.05), P(L, t.z1 + ph, -0.35), P(0, t.z1 + ph, -0.35)], UP, 'S_metal')
            m.feature('parapet', 3)
            m.face([P(0, t.z1, -0.35), P(L, t.z1, -0.35), P(L, t.z1 + ph, -0.35), P(0, t.z1 + ph, -0.35)], -n, flat)
        if same: return
        m.feature('roof', 0)   # (the tier's roof, or the terrace the next tier stands on: a membrane roof)
        m.face([(t.x0, t.y0, t.z1), (t.x1, t.y0, t.z1), (t.x1, t.y1, t.z1), (t.x0, t.y1, t.z1)], UP, self.S.get('roof_region', 'R_membrane'))

    def flat_of(self, t):
        """a tier's wall material's flat swatch (for piers, ledges, cornices)"""
        mat = t.__dict__.get('wall', 'W_concrete'); flat = 'S_' + mat[2:] if mat.startswith('W_') else mat
        return flat if flat in self.m.R else 'S_wconcrete'

    def s_at(self, t, side, at):
        return {'front': at - t.x0, 'back': t.x1 - at, 'left': t.y1 - at, 'right': at - t.y0}[side]

    def shopfront(self, t, side, P, n, d, L, nb, bw, pw):
        """a ground floor of shops: a storefront in each bay, the entrance bay's door, an awning over each front bay
        (one feature for the row: dropped whole), a sign over the entrance, a kick plinth"""
        m = self.m; ent = t.__dict__.get('entrance_bay', nb // 2) if side == 'front' else None
        sf = t.__dict__.get('storefront', 'O_storefront'); aw = t.__dict__.get('awning')
        for i in range(nb):
            s = pw + bw * (i + 0.5)
            m.feature('storefront', 0)
            if i == ent:
                dr = t.__dict__.get('shopdoor', 'O_shopdoor'); w_, h_ = m.R[dr]['size_m']; m.card(P(s, 0.05 + h_ / 2), n, w_, h_, dr)
                if t.__dict__.get('sign'):
                    m.feature('sign', 1); sw_, sh_ = m.R[t.sign]['size_m']; sb = t.__dict__.get('sign_band')
                    if sb:   # (on the sign band's face: channel letters on their raceway)
                        sb = sb if isinstance(sb, dict) else {}; zc = sb.get('z', 3.45) + sb.get('h', 0.9) / 2; k_ = sb.get('h', 0.9) * 0.85 / sh_
                        m.card(P(s, zc), n, min(sw_ * k_, bw * 1.6), sh_ * k_, t.sign, off=0.23)
                    else:
                        m.card(P(s, 3.35 + sh_ * 0.75), n, sw_ * 1.5, sh_ * 1.5, t.sign, off=0.05)
            else:
                w_, h_ = m.R[sf]['size_m']; m.card(P(s, 0.4 + h_ / 2), n, min(w_, bw - 0.4), h_, sf)
        if aw and side in t.__dict__.get('awning_sides', ('front',)):
            m.feature('awning', 1 if side == 'front' else 2)
            for i in range(nb):
                if i == ent and t.__dict__.get('sign'): continue
                s = pw + bw * (i + 0.5); w_ = bw - 0.3; z_ = 3.55
                A, B = P(s - w_ / 2, z_, 0.02), P(s + w_ / 2, z_, 0.02); C, D = P(s + w_ / 2, z_ - 0.7, 1.1), P(s - w_ / 2, z_ - 0.7, 1.1)
                r = m.R[aw]; u0, v0, u1, v1 = r['uv']
                m.face([D, C, B, A], n + UP, aw, uvs=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
        m.feature('plinth', 1)
        m.face([P(0, 0, 0.04), P(L, 0, 0.04), P(L, 0.4, 0.04), P(0, 0.4, 0.04)], n, 'S_concrete')

    # ------------------------------------------------------------------ podium (the street's view)
    def podium(self):
        p = self.S.get('podium')
        if not p: return
        m = self.m; b = self.tiers[0]; h = p['h']; mat = p.get('wall', 'W_concrete')
        x0, y0, x1, y1 = p.get('x0', b.x0), p.get('y0', b.y0), p.get('x1', b.x1), p.get('y1', b.y1)
        pt = Tier({'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 'floors': 1}, 0.0, h)
        ent = p.get('entrance', {'side': 'front', 'at': (x0 + x1) / 2, 'w': 2.0})
        for side in SIDES:
            a, d, n, L = self.frame(pt, side)
            P = lambda s, z, out=0.0: a + d * s + UP * z + n * out
            m.feature('wall', 0); m.wall(P(0, 0), P(L, 0), 0.0, h, mat)
            m.feature('plinth', 1 if side == 'front' else 2)
            m.face([P(-0.05, 0, 0.05), P(L + 0.05, 0, 0.05), P(L + 0.05, 0.45, 0.05), P(-0.05, 0.45, 0.05)], n, 'S_concrete')
            # (the entrance's place along this side, in s)
            es = None
            if ent['side'] == side:
                es = {'front': ent['at'] - x0, 'back': x1 - ent['at'], 'left': y1 - ent['at'], 'right': ent['at'] - y0}[side]
            if p.get('storefronts', True) and side != 'back':
                nb = max(1, int(L // 3.4)); bw = L / nb
                for i in range(nb):
                    s = bw * (i + 0.5)
                    if es is not None and abs(s - es) < bw * 0.75: continue
                    m.feature('storefront', 0 if side == 'front' else 1)
                    m.card(P(s, 0.45 + 1.5), n, min(2.4, bw - 0.5), 3.0, 'O_storefront')
            if es is not None:
                w = ent.get('w', 2.0); dz = 3.0
                m.feature('entrance', 0); m.card(P(es, dz / 2), n, w, dz, ent.get('door', 'O_civic_door' if w > 1.7 else 'O_shopdoor'))
                if p.get('canopy', True):   # a canopy over the entrance: its slab and fascia; two steps up
                    cw, cd = w + 3.0, 2.5; zc = min(h - 0.4, dz + 0.6)
                    m.feature('canopy', 1); c = P(es, 0, cd / 2)
                    m.obox((c.x, c.y), d, n, cw, cd, zc, zc + 0.25, 'S_metal', 'front left right top bottom')
            m.feature('cornice', 1)   # (the podium's cornice where the tower's shaft sets back from it, or meets it)
            m.face([P(-0.1, h - 0.3, 0.25), P(L + 0.1, h - 0.3, 0.25), P(L + 0.1, h, 0.25), P(-0.1, h, 0.25)], n, 'S_wconcrete')
            m.face([P(-0.1, h - 0.3, 0), P(L + 0.1, h - 0.3, 0), P(L + 0.1, h - 0.3, 0.25), P(-0.1, h - 0.3, 0.25)], -UP, 'S_wconcrete')
        if (x0, y0, x1, y1) != (b.x0, b.y0, b.x1, b.y1):
            m.feature('roof', 0); m.face([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], UP, 'R_membrane')

    # ------------------------------------------------------------------ crown and roof
    def crown(self):
        m = self.m; c = self.S.get('crown', {'type': 'penthouse'}); t = self.tiers[-1]; z = t.z1
        cx, cy = (t.x0 + t.x1) / 2, (t.y0 + t.y1) / 2; hw, hd = (t.x1 - t.x0) / 2, (t.y1 - t.y0) / 2
        typ = c['type']
        if typ in ('penthouse', 'spire', 'mast'):   # a mechanical penthouse, louvres on each face
            pw_, pd_, ph_ = hw * 0.55, hd * 0.55, c.get('h', 5.0) if typ == 'penthouse' else 4.5
            m.feature('penthouse', 0)
            pen = Tier({'x0': cx - pw_, 'y0': cy - pd_, 'x1': cx + pw_, 'y1': cy + pd_, 'floors': 1}, z, ph_)
            for side in SIDES:
                a, d, n, L = self.frame(pen, side)
                m.wall(a, a + d * L, z, z + ph_, 'W_concrete')
                m.feature('louvre', 2); m.card(a + d * (L / 2) + UP * (z + ph_ * 0.55), n, min(L * 0.6, 3.6), 1.6, 'O_louver')
                m.feature('penthouse', 0)
            m.face([(cx - pw_, cy - pd_, z + ph_), (cx + pw_, cy - pd_, z + ph_), (cx + pw_, cy + pd_, z + ph_), (cx - pw_, cy + pd_, z + ph_)], UP, 'R_membrane')
            z += ph_; hw, hd = pw_, pd_
        if typ == 'spire':   # a four-sided spire off the penthouse, and its finial
            sh = c.get('h', 18.0); m.feature('spire', 0)
            apex = Vector((cx, cy, z + sh))
            cs = [Vector((cx - hw, cy - hd, z)), Vector((cx + hw, cy - hd, z)), Vector((cx + hw, cy + hd, z)), Vector((cx - hw, cy + hd, z))]
            for a_, b_ in zip(cs, cs[1:] + cs[:1]):
                nn = (b_ - a_).cross(apex - a_)
                m.face([a_, b_, apex], nn, c.get('region', 'S_metal'))
            m.feature('finial', 2); m.box((cx - 0.12, cy - 0.12, z + sh), (cx + 0.12, cy + 0.12, z + sh + 6), 'S_metal', '+x -x +y -y +z')
        elif typ == 'mast':   # a lattice-read mast: a thin square shaft, a platform, a red beacon tip
            mh = c.get('h', 25.0); m.feature('mast', 0)
            m.box((cx - 0.4, cy - 0.4, z), (cx + 0.4, cy + 0.4, z + mh), 'S_metal', '+x -x +y -y')
            m.feature('mast', 2); m.box((cx - 1.2, cy - 1.2, z + mh * 0.4), (cx + 1.2, cy + 1.2, z + mh * 0.4 + 0.3), 'S_metal', '+x -x +y -y +z -z')
            m.box((cx - 0.15, cy - 0.15, z + mh), (cx + 0.15, cy + 0.15, z + mh + 4), 'S_metal', '+x -x +y -y +z')
        elif typ == 'fins':   # the corner piers carried up past the roof as a crown of fins
            fh = c.get('h', 8.0); m.feature('crown_fins', 0)
            for side in SIDES:
                a, d, n, L = self.frame(t, side)
                nb = max(2, int(L // 4));
                for i in range(nb + 1):
                    s = L * i / nb; w = 0.5
                    c0 = a + d * s
                    m.obox((c0.x, c0.y), d, n, w, 0.8, t.z1, t.z1 + fh * (1.0 if i in (0, nb) else 0.7), 'S_wconcrete', 'front left right top')
        # roof clutter: AC units, a water tank (the skyline's small tells)
        r = self.S.get('roof', {})
        pen = None
        if typ in ('penthouse', 'spire', 'mast'): pen = (cx - (t.x1 - t.x0) * 0.275, cy - (t.y1 - t.y0) * 0.275, cx + (t.x1 - t.x0) * 0.275, cy + (t.y1 - t.y0) * 0.275)
        ag_dress.roof_plant(self, t, pen)
        if r.get('tank'):   # a timber water tank on legs, eight sides and a cone
            m.feature('tank', 2); tx, ty, rr, zt = t.x1 - 3.0, t.y1 - 3.0, 1.6, t.z1 + 2.0
            m.box((tx - 1.2, ty - 1.2, t.z1), (tx + 1.2, ty + 1.2, zt), 'S_metal', '+x -x +y -y')
            ring = [Vector((tx + rr * math.cos(k * math.pi / 4), ty + rr * math.sin(k * math.pi / 4), 0)) for k in range(8)]
            for a_, b_ in zip(ring, ring[1:] + ring[:1]):
                nn = (a_ + b_) / 2 - Vector((tx, ty, 0))
                m.face([a_ + UP * zt, b_ + UP * zt, b_ + UP * (zt + 3.2), a_ + UP * (zt + 3.2)], nn, 'S_wconcrete')
            for a_, b_ in zip(ring, ring[1:] + ring[:1]):
                m.face([a_ + UP * (zt + 3.2), b_ + UP * (zt + 3.2), Vector((tx, ty, zt + 4.4))], UP, 'S_metal')

    # ------------------------------------------------------------------ collision: a box per tier, the podium
    def collision(self):
        cols = []
        p = self.S.get('podium')
        if p:
            b = self.tiers[0]
            cols.append(((p.get('x0', b.x0), p.get('y0', b.y0), 0), (p.get('x1', b.x1), p.get('y1', b.y1), p['h'])))
        for t in self.tiers:
            cols.append(((t.x0, t.y0, t.z0), (t.x1, t.y1, t.z1 + 1.1)))
        return cols

    def build(self):
        self.podium()
        for i, t in enumerate(self.tiers): self.facade(t, self.tiers[i + 1] if i + 1 < len(self.tiers) else None)
        for i, t in enumerate(self.tiers):   # (the research's details: ag_dress)
            above = self.tiers[i + 1] if i + 1 < len(self.tiers) else None
            same = above is not None and (above.x0, above.y0, above.x1, above.y1) == (t.x0, t.y0, t.x1, t.y1)
            ag_dress.dress_tier(self, t, above is None, 0.0 if same else t.__dict__.get('parapet', 1.1))
        self.crown()
        self.m.cols = self.collision()
        self.m.fit(self.budget(), keep={'spandrel': 999, 'pier': 999, 'fin': 999})
        return self.m

    def budget(self):
        return self.S.get('budget', 100 * self.storeys)


def check(tw, spec):
    """budget; atlas regions; no degenerate faces; walls face out of their tier; each tier stands inside the one under
    it; collision boxes. Cannot see: how the skyline reads (the renders), wind or structure."""
    m = tw.m; out = []
    cap = tw.budget(); t_ = m.tris()
    out.append(('t', 'budget', t_ <= cap, '%d tris (cap %d = 100 x %d storeys: a quarter of the kit\'s 400 a storey)%s' % (
        t_, cap, tw.storeys, '; dropped: %d features' % len(m.dropped) if m.dropped else '')))
    bad = 0; degen = 0; wrong = 0
    for corners, reg, part in m.faces:
        r = m.R[reg]
        for _, (u, v) in corners:
            if r['kind'] == 'swatch' and (abs(u - r['uv_center'][0]) > 1e-6 or abs(v - r['uv_center'][1]) > 1e-6): bad += 1; break
            if r['kind'] in ('opening', 'sign') and not (r['uv'][0] - 1e-5 <= u <= r['uv'][2] + 1e-5 and r['uv'][1] - 1e-5 <= v <= r['uv'][3] + 1e-5): bad += 1; break
        p = [c for c, _ in corners]; n = (p[1] - p[0]).cross(p[2] - p[0])
        if n.length < 1e-7: degen += 1; continue
        n.normalize(); c = sum(p, Vector()) / len(p)
        if part in ('wall', 'glass') and abs(n.z) < 0.1:
            for t in tw.tiers + ([] if not spec.get('podium') else [Tier({'x0': tw.tiers[0].x0, 'y0': tw.tiers[0].y0, 'x1': tw.tiers[0].x1, 'y1': tw.tiers[0].y1, 'floors': 1}, 0, spec['podium']['h'])]):
                if t.z0 - 1e-3 <= c.z <= t.z1 + 1.2 and t.x0 - 0.5 <= c.x <= t.x1 + 0.5 and t.y0 - 0.5 <= c.y <= t.y1 + 0.5:
                    q = c + n * 1.0
                    if t.x0 + 0.5 < q.x < t.x1 - 0.5 and t.y0 + 0.5 < q.y < t.y1 - 0.5: wrong += 1
                    break
    out.append(('t', 'atlas', bad == 0, '%d faces outside their regions' % bad))
    out.append(('t', 'faces', degen == 0, '%d degenerate' % degen))
    out.append(('t', 'facing', wrong == 0, '%d walls facing in' % wrong))
    st = []
    for a, b in zip(tw.tiers, tw.tiers[1:]):
        if not (b.x0 >= a.x0 - 1e-6 and b.x1 <= a.x1 + 1e-6 and b.y0 >= a.y0 - 1e-6 and b.y1 <= a.y1 + 1e-6): st.append('a tier overhangs the one below')
    out.append(('t', 'stacking', not st, '%d tiers, %.1f m to the roof' % (len(tw.tiers), tw.top) if not st else '; '.join(st)))
    out.append(('t', 'collision', len(m.cols) <= 4, '%d boxes (cap 4)' % len(m.cols)))
    return out
