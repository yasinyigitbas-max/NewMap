"""assetgen houses: a house described in a spec (json) -> ONE model at a quarter of today's budget (Yasin, 2 Dec 2026:
"our new full size is the quarter of the originals we have now, tris and textures and everything can be maximum a
quarter of what we have now. Make it expert at making that").

How it spends a quarter budget (small house: 375 tris, today's class 1500):
 - the silhouette is real geometry: walls, roof with its overhangs, eaves, porch, steps, posts, chimney;
 - everything flat is a card on the atlas (windows, doors, shutters, vents, lamp, number): its frame, recess and
   glazing are painted, 2 triangles each;
 - small solids show only the faces a person sees (a sill: its front and top; a downspout: its three outer faces;
   nothing that faces a wall or the ground);
 - every feature carries a priority by how much it is seen: 0 the shell, 1 the street front, 2 the sides, 3 the back
   and the small things, 4+ the luxuries (rafter tails). The model is built whole, then fit() drops features from the
   least seen until it is under budget, and the report names what was dropped.
The kit's tile rule still holds: a tiled wall or roof is cut into 0.5 m rows (its v stays in its atlas strip).

Spec (metres, Blender frame: x right, -y front (the street), z up) - see specs/*.json:
  name, atlas ("bld"), budget (tris; default 375), tint_from (a kit near glb to copy wall tints from), tints {region: "#rrggbb"}
  style: wall, roof, trim, soffit, window, door, small, garage, shutters, corner_boards, eave_tails, surround
  blocks: [{x0, y0, x1, y1, floor, plate, storeys, wall, roof: {type gable|hip|shed|flat, ridge x|y, rise, overhang, rake,
           parapet, extend {start|end: metres the roof runs on into the block it abuts}}}]   block 0 = main; wings touch it
  openings: [{block, side front|back|left|right, at (x on front/back, y on left/right), kind window|door|garage|small|
             slider|french, storey, w, h, sill, style, shutters, surround}]
  porch: {block, side, span [a, b], depth, floor, posts [..], steps_at [a, b]}
  chimney: {x0, y0, x1, y1, top, through roof|side, region}
  extras: {meter [side, at], ac [side, at], lamp_by_door, number, gable_vents}"""
import math
from mathutils import Vector
from ag_mesh import Mesh, UP

SW = lambda reg: 'S_' + reg.split('_', 1)[1]          # a tile region's flat swatch (W_stucco -> S_stucco)
NRM = {'front': Vector((0, -1, 0)), 'back': Vector((0, 1, 0)), 'left': Vector((-1, 0, 0)), 'right': Vector((1, 0, 0))}
KEEP = {'downspout': 2, 'base': 1, 'gutter': 1, 'rail': 99, 'roof_feature': 1, 'shutter': 2, 'surround': 2, 'sill': 2}   # (fit() keeps these)
SIDE_PRIO = {'front': 1, 'left': 2, 'right': 2, 'back': 3}   # (how much a side is seen: the street is in front)


class Block:
    def __init__(self, b, style):
        self.__dict__.update(b)
        self.wall_reg = b.get('wall', style['wall'])
        self.roof_spec = dict(b.get('roof', {'type': 'gable', 'rise': 1.8}))
        self.storeys = b.get('storeys', 1)
        self.storey_h = b.get('storey_h', (b['plate'] - b['floor']) / self.storeys)

    def side(self, s):
        """the ends (a, b) of a side's wall: a is its left end seen from outside"""
        x0, y0, x1, y1 = self.x0, self.y0, self.x1, self.y1
        return {'front': ((x0, y0), (x1, y0)), 'back': ((x1, y1), (x0, y1)),
                'left': ((x0, y1), (x0, y0)), 'right': ((x1, y0), (x1, y1))}[s]

    def s_of(self, side, at):   # (a coordinate along the wall -> distance from its left end)
        return {'front': at - self.x0, 'back': self.x1 - at, 'left': self.y1 - at, 'right': at - self.y0}[side]

    def contains(self, x, y, eps=1e-4):
        return self.x0 - eps < x < self.x1 + eps and self.y0 - eps < y < self.y1 + eps

    def contains_open(self, x, y):
        return self.x0 < x < self.x1 and self.y0 < y < self.y1


class House:
    def __init__(self, spec):
        self.S = spec; self.st = spec['style']
        self.blocks = [Block(b, self.st) for b in spec['blocks']]
        self.m = Mesh(spec.get('atlas', 'bld'))
        self.trim = self.st.get('trim', 'S_white'); self.soffit = self.st.get('soffit', 'S_soffit')

    # ------------------------------------------------------------------ geometry helpers
    def P(self, blk, side, s, z, out=0.0):
        a, b = blk.side(side); a = Vector((*a, 0)); b = Vector((*b, 0)); d = (b - a).normalized()
        return a + d * s + UP * z + NRM[side] * out

    def axis(self, blk, side):
        a, b = blk.side(side); return (Vector((*b, 0)) - Vector((*a, 0))).normalized()

    def side_of(self, n):
        n = Vector(n); return max(NRM, key=lambda k: NRM[k].dot(n))

    def cover_top(self, blk, side, s):
        """how high another block hides this wall at s (0: not at all)"""
        a, b = blk.side(side); a = Vector((*a, 0)); b = Vector((*b, 0)); d = (b - a).normalized()
        p = a + d * s + NRM[side] * 0.05
        return max([o.plate for o in self.blocks if o is not blk and o.contains(p.x, p.y)] + [0.0])

    def wall_runs(self, blk, side, z=None):
        """the stretches of a wall that show: [(s0, s1, z_from)] - from z_from up it is open to the air (a lower wing
        hides the wall below its own plate). With z: the stretches that show at that height, [(s0, s1)]."""
        a, b = blk.side(side); L = (Vector((*b, 0)) - Vector((*a, 0))).length; N = 240
        tops = [self.cover_top(blk, side, (i + 0.5) / N * L) for i in range(N)]
        runs, i = [], 0
        while i < N:
            j = i
            while j + 1 < N and tops[j + 1] == tops[i]: j += 1
            if tops[i] < blk.plate - 1e-6: runs.append((i / N * L, (j + 1) / N * L, tops[i]))
            i = j + 1
        if z is None: return runs, L
        out = []
        for s0, s1, zf in runs:
            if zf <= z + 1e-6:
                if out and abs(out[-1][1] - s0) < 1e-6: out[-1] = (out[-1][0], s1)
                else: out.append((s0, s1))
        return out, L

    def openings(self, blk_i=None, side=None):
        return [o for o in self.S.get('openings', []) if (blk_i is None or o.get('block', 0) == blk_i) and (side is None or o['side'] == side)]

    def odims(self, o):
        k = o['kind']; st = self.st
        dflt = {'window': (1.0, 1.5, 0.9, st['window']), 'door': (1.0, 2.1, 0.0, st['door']),
                'garage': (2.4, 2.2, 0.0, st.get('garage', 'O_garage_panel')), 'small': (0.75, 0.75, 1.6, st.get('small', 'O_small_white')),
                'slider': (1.8, 2.1, 0.0, 'O_door_slider'), 'french': (1.6, 2.1, 0.0, 'O_door_french')}[k]
        return o.get('w', dflt[0]), o.get('h', dflt[1]), o.get('sill', dflt[2]), o.get('style', dflt[3])

    def ohole(self, blk, o):
        """an opening's rectangle on its wall: (s0, s1, zb, zt)"""
        w, h, sill, _ = self.odims(o); s = blk.s_of(o['side'], o['at'])
        zb = (0.0 if o['kind'] == 'garage' else blk.floor + o.get('storey', 0) * blk.storey_h) + sill
        return s - w / 2, s + w / 2, zb, zb + h

    def fbox(self, c, rt, fw, w, d, z0, z1, reg, sides):
        """a small solid showing only the named faces (front = toward fw)"""
        self.m.obox(c, rt, fw, w, d, z0, z1, reg, sides)

    # ------------------------------------------------------------------ the shell
    def walls(self):
        m = self.m
        for bi, blk in enumerate(self.blocks):
            for side in ('front', 'back', 'left', 'right'):
                runs, L = self.wall_runs(blk, side)
                a, b = blk.side(side); a = Vector((*a, 0)); b = Vector((*b, 0)); d = (b - a) / L
                for s0, s1, zf in runs:
                    m.feature('wall', 0); m.wall(a + d * s0, a + d * s1, zf, blk.plate, blk.wall_reg)

    def roofs(self):
        for bi, blk in enumerate(self.blocks):
            getattr(self, 'roof_' + blk.roof_spec['type'])(bi, blk, blk.roof_spec)

    def eave(self, t0, t1, line, zs, ze, n, A, o, prio_side, gutter=True, tails=True):
        """a straight eave: fascia and soffit (the shell), its gutter, its rafter tails"""
        m = self.m; n = Vector(n); A = Vector(A)
        pt = lambda t, off, z: A * t + n * (line + off) + UP * z
        m.feature('eave', 0)
        m.face([pt(t0, 0, zs), pt(t1, 0, zs), pt(t1, 0, ze), pt(t0, 0, ze)], n, self.trim)
        m.face([pt(t0, 0, zs), pt(t1, 0, zs), pt(t1, -o, zs), pt(t0, -o, zs)], -UP, self.soffit)
        if gutter:
            m.feature('gutter', prio_side); g = 0.12; gz0, gz1 = ze - 0.14, ze - 0.02
            m.face([pt(t0, g, gz0), pt(t1, g, gz0), pt(t1, g, gz1), pt(t0, g, gz1)], n, self.trim)
            m.face([pt(t0, 0, gz0), pt(t1, 0, gz0), pt(t1, g, gz0), pt(t0, g, gz0)], -UP, self.trim)
        if tails and self.st.get('eave_tails', True):
            # exposed rafter tails under the soffit: the two faces a person below sees (underside, cut end)
            span = t1 - t0; k = max(2, int(abs(span) / 1.5))
            for i in range(k + 1):
                m.feature('tails', prio_side + 3)
                t = t0 + span * (0.04 + 0.92 * i / k); w = 0.045
                lo = lambda s_: pt(t + s_ * w, -o, zs - 0.13); hi = lambda s_: pt(t + s_ * w, -0.05, zs - 0.05)
                m.face([lo(-1), lo(1), hi(1), hi(-1)], -UP + n * 0.4, self.trim)
                m.face([hi(-1), hi(1), hi(1) + UP * 0.05, hi(-1) + UP * 0.05], n, self.trim)

    def roof_gable(self, bi, blk, r):
        m = self.m
        o, rk, rise = r.get('overhang', 0.45), r.get('rake', 0.3), r['rise']
        zs = blk.plate; ze = zs + 0.18; rz = ze + rise; reg = r.get('region', self.st['roof'])
        if r.get('ridge', 'x') == 'x':
            u0, u1, v0, v1, U, V = blk.x0, blk.x1, blk.y0, blk.y1, Vector((1, 0, 0)), Vector((0, 1, 0))
        else:
            u0, u1, v0, v1, U, V = blk.y0, blk.y1, blk.x0, blk.x1, Vector((0, 1, 0)), Vector((1, 0, 0))
        vc = (v0 + v1) / 2; hv = (v1 - v0) / 2 + o
        ext = r.get('extend', {})
        ua = u0 - ext['start'] if 'start' in ext else u0 - rk
        ub = u1 + ext['end'] if 'end' in ext else u1 + rk
        Pt = lambda u, v, z: U * u + V * v + UP * z
        m.feature('roof', 0)
        for s in (-1, 1):   # (each slope; its winding follows its outward side whichever way the ridge runs)
            e0, e1 = Pt(ua, vc + s * hv, ze), Pt(ub, vc + s * hv, ze); t0, t1 = Pt(ua, vc, rz), Pt(ub, vc, rz)
            if (e1 - e0).cross(t0 - e0).z < 0: e0, e1, t0, t1 = e1, e0, t1, t0
            m.roof(e0, e1, t0, t1, reg)
        m.feature('ridge', 2); cap = SW(reg) if SW(reg) in m.R else 'S_dark'
        for s in (-1, 1):
            m.face([Pt(ua, vc + s * 0.16, rz - 0.05), Pt(ub, vc + s * 0.16, rz - 0.05), Pt(ub, vc, rz + 0.05), Pt(ua, vc, rz + 0.05)], UP + V * s, cap)
        for s in (-1, 1):
            self.eave(ua, ub, vc * s + hv, zs, ze, V * s, U, o, SIDE_PRIO[self.side_of(V * s)])
        for u, open_, s in ((u0, 'start' not in ext, -1), (u1, 'end' not in ext, 1)):
            if not open_: continue
            n = U * s; side = self.side_of(n)
            a = U * u + V * (vc - hv); b = U * u + V * (vc + hv)
            if (b - a).cross(UP).dot(n) < 0: a, b = b, a   # (wall(): a is the left end seen from outside)
            m.feature('wall', 0); m.wall(a, b, zs, zs, blk.wall_reg, peak=rz - 0.16)
            ue = u + s * rk
            m.feature('eave', 0)
            for va, vb in ((vc - hv, vc), (vc, vc + hv)):
                za = ze + (hv - abs(va - vc)) * rise / hv; zb = ze + (hv - abs(vb - vc)) * rise / hv
                m.face([Pt(ue, va, za - 0.18), Pt(ue, vb, zb - 0.18), Pt(ue, vb, zb), Pt(ue, va, za)], n, self.trim)
                m.face([Pt(ue, va, za - 0.18), Pt(ue, vb, zb - 0.18), Pt(u, vb, zb - 0.18), Pt(u, va, za - 0.18)], -UP, self.soffit)
            if self.S.get('extras', {}).get('gable_vents', True):
                m.feature('vent', SIDE_PRIO[side] + 1)
                m.card(U * u + V * vc + UP * (zs + (rz - zs) * 0.42), n, 0.6, 0.4, 'O_vent', off=0.015, part='vent')

    def roof_hip(self, bi, blk, r):
        m = self.m
        o, rise = r.get('overhang', 0.45), r['rise']
        zs = blk.plate; ze = zs + 0.18; rz = ze + rise; reg = r.get('region', self.st['roof'])
        X0, X1, Y0, Y1 = blk.x0 - o, blk.x1 + o, blk.y0 - o, blk.y1 + o
        hx, hy = (X1 - X0) / 2, (Y1 - Y0) / 2; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; h = min(hx, hy)
        r0, r1 = (Vector((X0 + h, cy, rz)), Vector((X1 - h, cy, rz))) if hx >= hy else (Vector((cx, Y0 + h, rz)), Vector((cx, Y1 - h, rz)))
        E = lambda x, y: Vector((x, y, ze))
        cs = (E(X0, Y0), E(X1, Y0), E(X1, Y1), E(X0, Y1))
        near = lambda c: r0 if (c - r0).length <= (c - r1).length else r1
        m.feature('roof', 0)
        for a, b in zip(cs, cs[1:] + cs[:1]):   # (counter-clockwise from above: each plane faces out)
            m.roof(a, b, near(a), near(b), reg)
        m.feature('ridge', 2); cap = SW(reg) if SW(reg) in m.R else 'S_dark'
        for c in cs:
            t = near(c); sd = (c - t).normalized().cross(UP).normalized() * 0.08
            for s in (-1, 1):
                m.face([t + sd * s, c + sd * s, c + UP * 0.04, t + UP * 0.05], UP + sd * s * 3, cap)
        if (r1 - r0).length > 1e-3:
            sd = (r1 - r0).normalized().cross(UP) * 0.12
            for s in (-1, 1):
                m.face([r0 + sd * s - UP * 0.03, r1 + sd * s - UP * 0.03, r1 + UP * 0.05, r0 + UP * 0.05], UP + sd * s, cap)
        for n, A, t0, t1, line in ((Vector((0, -1, 0)), Vector((1, 0, 0)), X0, X1, -Y0), (Vector((0, 1, 0)), Vector((-1, 0, 0)), -X1, -X0, Y1),
                                   (Vector((-1, 0, 0)), Vector((0, -1, 0)), -Y1, -Y0, -X0), (Vector((1, 0, 0)), Vector((0, 1, 0)), Y0, Y1, X1)):
            self.eave(t0, t1, line, zs, ze, n, A, o, SIDE_PRIO[self.side_of(n)])

    def roof_shed(self, bi, blk, r):
        """one slope rising to the back"""
        m = self.m
        o, rise = r.get('overhang', 0.35), r['rise']; zs = blk.plate; ze = zs + 0.18; reg = r.get('region', self.st['roof'])
        X0, X1, Y0, Y1 = blk.x0 - o, blk.x1 + o, blk.y0 - o, blk.y1 + o
        zat = lambda y: ze + (y - Y0) / (Y1 - Y0) * rise
        m.feature('roof', 0); m.roof((X0, Y0, ze), (X1, Y0, ze), (X0, Y1, ze + rise), (X1, Y1, ze + rise), reg)
        self.eave(X0, X1, -Y0, zs, ze, (0, -1, 0), (1, 0, 0), o, 1)
        self.eave(-X1, -X0, Y1, zs + rise, ze + rise, (0, 1, 0), (-1, 0, 0), o, 3, gutter=False, tails=False)
        m.feature('wall', 0)   # (the high wall carried up from the plate to the raised eave, in the wall's flat colour)
        m.face([(blk.x0, blk.y1, zs), (blk.x1, blk.y1, zs), (blk.x1, blk.y1, zs + rise), (blk.x0, blk.y1, zs + rise)], NRM['back'], SW(blk.wall_reg))
        for x, side in ((blk.x0, 'left'), (blk.x1, 'right')):
            n = NRM[side]; xe = x + n.x * o
            m.feature('wall', 0)   # (the wall's sloped top over the plate, in the wall's flat colour)
            m.face([(x, blk.y0, zs), (x, blk.y1, zs), (x, blk.y1, zat(blk.y1) - 0.16)], n, SW(blk.wall_reg))
            m.face([(x, blk.y0, zs), (x, blk.y0, zat(blk.y0) - 0.16), (x, blk.y1, zat(blk.y1) - 0.16)], n, SW(blk.wall_reg))
            m.feature('eave', 0)
            m.face([(xe, Y0, ze - 0.18), (xe, Y1, ze + rise - 0.18), (xe, Y1, ze + rise), (xe, Y0, ze)], n, self.trim)
            m.face([(xe, Y0, ze - 0.18), (xe, Y1, ze + rise - 0.18), (x, Y1, ze + rise - 0.18), (x, Y0, ze - 0.18)], -UP, self.soffit)

    def roof_flat(self, bi, blk, r):
        m = self.m; reg = r.get('region', 'R_flat'); ph = r.get('parapet', 0.6); zs = blk.plate
        cap = self.st.get('parapet_cap', 'S_concrete')
        m.feature('roof', 0)
        m.face([(blk.x0, blk.y0, zs + 0.05), (blk.x1, blk.y0, zs + 0.05), (blk.x1, blk.y1, zs + 0.05), (blk.x0, blk.y1, zs + 0.05)], UP, SW(reg) if SW(reg) in m.R else 'S_flat')
        for side in ('front', 'back', 'left', 'right'):
            runs, L = self.wall_runs(blk, side, z=zs)
            a, b = blk.side(side); a = Vector((*a, 0)); b = Vector((*b, 0)); d = (b - a) / L; n = NRM[side]
            for s0, s1 in runs:
                A, B = a + d * s0, a + d * s1
                m.feature('wall', 0); m.wall(A, B, zs, zs + ph, blk.wall_reg)
                m.feature('parapet', 0)
                m.face([A + UP * (zs + ph) + n * 0.05, B + UP * (zs + ph) + n * 0.05, B + UP * (zs + ph + 0.05) - n * 0.22, A + UP * (zs + ph + 0.05) - n * 0.22], UP, cap)
                m.feature('parapet', 3)   # (its inner face: seen only from above)
                m.face([A + UP * (zs + 0.05) - n * 0.22, B + UP * (zs + 0.05) - n * 0.22, B + UP * (zs + ph + 0.05) - n * 0.22, A + UP * (zs + ph + 0.05) - n * 0.22], -n, SW(blk.wall_reg))
        m.feature('roof_feature', 3)   # (a roof hatch: the flat roof's tell)
        m.box((blk.x0 + 1.0, blk.y1 - 2.0, zs + 0.05), (blk.x0 + 1.9, blk.y1 - 1.1, zs + 0.4), 'S_metal', '+x -x +y -y +z')

    # ------------------------------------------------------------------ openings
    def opening(self, bi, blk, o):
        m = self.m; st = self.st; side = o['side']; n = NRM[side]; d = self.axis(blk, side); ps = SIDE_PRIO[side]
        w, h, sill, reg = self.odims(o); s0, s1, zb, zt = self.ohole(blk, o); sm = (s0 + s1) / 2; kind = o['kind']
        is_win = kind in ('window', 'small')
        m.feature('opening', 0)
        m.card(self.P(blk, side, sm, (zb + zt) / 2), n, w, h, reg, off=0.012)
        c = self.P(blk, side, sm, 0)
        if is_win:   # the sill: its front and top
            m.feature('sill', ps)
            self.fbox((c.x + n.x * 0.035, c.y + n.y * 0.035), d, n, w + 0.16, 0.07, zb - 0.06, zb, self.trim, 'front top')
        if is_win and o.get('surround', st.get('surround', False)):   # a modern's deep frame: front and outer faces
            m.feature('surround', ps); dp = 0.22; fw_ = 0.1; rs = st.get('surround_region', 'S_dark')
            P = lambda s, z, out=0.0: self.P(blk, side, s, z, out)
            for a0, a1, z0, z1 in ((s0 - fw_, s1 + fw_, zt, zt + fw_), (s0 - fw_, s0, zb, zt), (s1, s1 + fw_, zb, zt)):
                m.face([P(a0, z0, dp), P(a1, z0, dp), P(a1, z1, dp), P(a0, z1, dp)], n, rs)
            m.face([P(s0 - fw_, zt + fw_, 0), P(s1 + fw_, zt + fw_, 0), P(s1 + fw_, zt + fw_, dp), P(s0 - fw_, zt + fw_, dp)], UP, rs)
            m.face([P(s0, zt, 0), P(s1, zt, 0), P(s1, zt, dp), P(s0, zt, dp)], -UP, rs)
            m.face([P(s0 - fw_, zb, 0), P(s0 - fw_, zt + fw_, 0), P(s0 - fw_, zt + fw_, dp), P(s0 - fw_, zb, dp)], -d, rs)
            m.face([P(s1 + fw_, zb, 0), P(s1 + fw_, zt + fw_, 0), P(s1 + fw_, zt + fw_, dp), P(s1 + fw_, zb, dp)], d, rs)
        if kind == 'window' and o.get('shutters', st.get('shutters', False)):
            m.feature('shutter', ps)
            for sc, flip in ((s0 - 0.04 - 0.225, False), (s1 + 0.04 + 0.225, True)):
                m.card(self.P(blk, side, sc, (zb + zt) / 2), n, 0.45, h, 'O_shutter', off=0.03, flip=flip, part='shutter')
        if kind in ('door', 'slider', 'french') and zb > 0.1 and not self.porch_under(bi, side, sm, blk):
            self.steps(c, d, n, w + 0.6, zb, 0.0, ps)

    def steps(self, c, d, n, width, top, depth0, ps):
        """steps from a threshold `top` high to the ground, starting `depth0` out from the wall (0: a landing at the
        threshold first; a porch's deck is its own landing). Each step: front and top; the flight's sides; a handrail on
        each side from three steps (SPEC 7: rails terminate - their posts stand on the landing and the ground)."""
        m = self.m; ns = max(1, int(math.ceil(top / 0.18))); rise = top / ns; run = 0.3
        heights = [top - k * rise for k in range(0 if depth0 == 0 else 1, ns)]
        E = lambda sg, out, z: c + d * sg * width / 2 + n * out + UP * z
        m.feature('steps', 0)
        for j, hgt in enumerate(heights):
            a0, a1 = depth0 + j * run, depth0 + (j + 1) * run
            m.face([E(-1, a1, 0), E(1, a1, 0), E(1, a1, hgt), E(-1, a1, hgt)], n, 'S_concrete')
            m.face([E(-1, a0, hgt), E(1, a0, hgt), E(1, a1, hgt), E(-1, a1, hgt)], UP, 'S_concrete')
        m.feature('steps', ps + 1)
        for sg in (-1, 1):
            for j, hgt in enumerate(heights):
                a0, a1 = depth0 + j * run, depth0 + (j + 1) * run
                m.face([E(sg, a0, 0), E(sg, a1, 0), E(sg, a1, hgt), E(sg, a0, hgt)], d * sg, 'S_concrete')
        if len(heights) >= 3:   # (one handrail: a residential stair under 1.2 m wide needs one; a wider one gets both)
            m.feature('rail', ps)
            far = depth0 + len(heights) * run
            for sg in ((1,) if width < 1.2 else (-1, 1)):
                ra = E(sg, depth0 + 0.1, 0) - d * sg * 0.08; rb = E(sg, far - 0.1, 0) - d * sg * 0.08
                za, zb = heights[0] + 0.9, heights[-1] + 0.9
                for p, z0, z1 in ((ra, heights[0], za), (rb, 0.0, zb)):
                    m.box((p.x - 0.025, p.y - 0.025, z0), (p.x + 0.025, p.y + 0.025, z1), 'S_metal', '+x -x +y -y')
                A, B = ra + UP * za, rb + UP * zb; sd = d * 0.025
                m.face([A - sd, B - sd, B + sd, A + sd], UP, 'S_metal')
                m.face([A - sd - UP * 0.05, B - sd - UP * 0.05, B - sd, A - sd], -d, 'S_metal')
                m.face([A + sd - UP * 0.05, B + sd - UP * 0.05, B + sd, A + sd], d, 'S_metal')

    def porch_under(self, bi, side, s, blk):
        p = self.S.get('porch')
        if not p or p.get('block', 0) != bi or p['side'] != side: return False
        a, b = sorted(blk.s_of(side, v) for v in p['span']); return a - 0.01 <= s <= b + 0.01

    # ------------------------------------------------------------------ base, belts, corners, downspouts
    def base_band(self):
        m = self.m
        for bi, blk in enumerate(self.blocks):
            hb = max(0.3, blk.floor + 0.05) if blk.floor > 0.05 else 0.25
            for side in ('front', 'back', 'left', 'right'):
                runs, L = self.wall_runs(blk, side, z=0.0)
                a, b = blk.side(side); a = Vector((*a, 0)); b = Vector((*b, 0)); d = (b - a) / L; n = NRM[side]
                gaps = sorted((h[0], h[1]) for h in (self.ohole(blk, o) for o in self.openings(bi, side)) if h[2] < hb + 0.01)
                for s0, s1 in runs:
                    e0 = -0.03 if s0 < 1e-3 else 0; e1 = 0.03 if s1 > L - 1e-3 else 0
                    pieces, cur = [], s0 + e0
                    for g0, g1 in gaps:
                        if g1 <= s0 or g0 >= s1: continue
                        pieces.append((cur, g0)); cur = g1
                    pieces.append((cur, s1 + e1))
                    m.feature('base', SIDE_PRIO[side] + 1)
                    for p0, p1 in pieces:
                        if p1 - p0 < 0.02: continue
                        A, B = a + d * p0 + n * 0.03, a + d * p1 + n * 0.03
                        m.face([A, B, B + UP * hb, A + UP * hb], n, 'S_concrete')

    def belts(self):
        m = self.m
        for blk in self.blocks:
            for k in range(1, blk.storeys):
                z = blk.floor + k * blk.storey_h - 0.12
                for side in ('front', 'back', 'left', 'right'):
                    runs, L = self.wall_runs(blk, side, z=z)
                    a, b = blk.side(side); a = Vector((*a, 0)); b = Vector((*b, 0)); d = (b - a) / L; n = NRM[side]
                    m.feature('belt', SIDE_PRIO[side])
                    for s0, s1 in runs:
                        e0 = -0.05 if s0 < 1e-3 else 0; e1 = 0.05 if s1 > L - 1e-3 else 0
                        A, B = a + d * (s0 + e0) + n * 0.05, a + d * (s1 + e1) + n * 0.05
                        m.face([A + UP * z, B + UP * z, B + UP * (z + 0.18), A + UP * (z + 0.18)], n, self.trim)

    def corners(self):
        if not self.st.get('corner_boards', False): return
        m = self.m
        for blk in self.blocks:
            for x, y, nx, ny in ((blk.x0, blk.y0, -1, -1), (blk.x1, blk.y0, 1, -1), (blk.x0, blk.y1, -1, 1), (blk.x1, blk.y1, 1, 1)):
                if any(o is not blk and (o.contains(x + nx * 0.05, y + ny * 0.05) or o.contains(x - nx * 0.05, y + ny * 0.05) or o.contains(x + nx * 0.05, y - ny * 0.05)) for o in self.blocks):
                    continue
                m.feature('corner', 1 if ny < 0 else 3)
                t, w = 0.025, 0.14; X = Vector((nx, 0, 0)); Y = Vector((0, ny, 0)); c = Vector((x, y, 0)); z1 = blk.plate
                m.face([c + X * t + Y * t, c + X * t - Y * w, c + X * t - Y * w + UP * z1, c + X * t + Y * t + UP * z1], X, self.trim)
                m.face([c + Y * t + X * t, c + Y * t - X * w, c + Y * t - X * w + UP * z1, c + Y * t + X * t + UP * z1], Y, self.trim)

    def downspouts(self):
        """one at each end of every guttered eave: the faces away from the wall, and a kick-out at the foot"""
        m = self.m
        for blk in self.blocks:
            r = blk.roof_spec; t = r['type']
            if t == 'flat': continue
            ze = blk.plate + 0.18
            ridge_x = t in ('hip', 'shed') or r.get('ridge', 'x') == 'x'
            eaves = (('front', 'back') if t != 'shed' else ('front',)) if ridge_x else ('left', 'right')
            for side in eaves:
                n = NRM[side]; d = self.axis(blk, side); a, b = blk.side(side); L = (Vector((*b, 0)) - Vector((*a, 0))).length
                for s in (0.3, L - 0.3):
                    p = self.P(blk, side, s, 0, 0.06); q = p + n * 0.3
                    if any(o is not blk and (o.contains(q.x, q.y) or o.contains(p.x, p.y)) for o in self.blocks): continue
                    if self.S.get('porch') and self.in_porch(q): continue
                    m.feature('downspout', SIDE_PRIO[side] + (0 if side == 'front' else 1))
                    c = p + n * 0.04
                    self.fbox((c.x, c.y), d, n, 0.08, 0.08, 0.0, ze - 0.12, self.trim, 'front left right')
                    k = c + n * 0.18
                    self.fbox((k.x, k.y), d, n, 0.08, 0.28, 0.0, 0.1, self.trim, 'front top')

    def in_porch(self, q):
        p = self.S['porch']; blk = self.blocks[p.get('block', 0)]; side = p['side']
        lo, hi = sorted(blk.s_of(side, v) for v in p['span'])
        A = self.P(blk, side, lo, 0); B = self.P(blk, side, hi, 0, p['depth'] + 0.4)
        return min(A.x, B.x) - 0.1 <= q.x <= max(A.x, B.x) + 0.1 and min(A.y, B.y) - 0.1 <= q.y <= max(A.y, B.y) + 0.1

    # ------------------------------------------------------------------ porch, chimney, fixtures
    def porch(self):
        p = self.S.get('porch')
        if not p: return
        m = self.m; blk = self.blocks[p.get('block', 0)]; side = p['side']; n = NRM[side]; d = self.axis(blk, side)
        s0, s1 = sorted(blk.s_of(side, v) for v in p['span'])
        D = p['depth']; fz = p.get('floor', blk.floor); ps = SIDE_PRIO[side]
        P = lambda s, out, z: self.P(blk, side, s, z, out)
        m.feature('porch', 0)
        m.face([P(s0, 0, fz), P(s1, 0, fz), P(s1, D, fz), P(s0, D, fz)], UP, p.get('deck', 'S_deck'))
        if fz > 0.02:
            m.face([P(s0, D, 0), P(s1, D, 0), P(s1, D, fz), P(s0, D, fz)], n, 'S_concrete')
            m.face([P(s0, 0, 0), P(s0, D, 0), P(s0, D, fz), P(s0, 0, fz)], -d, 'S_concrete')
            m.face([P(s1, 0, 0), P(s1, D, 0), P(s1, D, fz), P(s1, 0, fz)], d, 'S_concrete')
        st0, st1 = sorted(blk.s_of(side, v) for v in p.get('steps_at', [p['span'][0] + 0.6, p['span'][1] - 0.6]))
        if fz > 0.05:
            self.steps(P((st0 + st1) / 2, 0, 0), d, n, st1 - st0, fz, D, ps)
        posts = sorted(blk.s_of(side, v) for v in p.get('posts', [p['span'][0] + 0.15, p['span'][1] - 0.15]))
        ph = p.get('post_h', blk.plate - 0.4 - fz)
        m.feature('porch_post', 0)
        for s in posts:   # (a square post on a wider base; the beam is its cap)
            c = P(s, D - 0.18, 0)
            self.fbox((c.x, c.y), d, n, 0.24, 0.24, fz, fz + 0.32, self.trim, 'front left right top')
            self.fbox((c.x, c.y), d, n, 0.15, 0.15, fz + 0.32, fz + ph, self.trim, 'front back left right')
        bz0, bz1 = fz + ph, fz + ph + 0.2
        c = P((s0 + s1) / 2, D - 0.18, 0)
        self.fbox((c.x, c.y), d, n, s1 - s0 + 0.1, 0.2, bz0, bz1, self.trim, 'front bottom')
        zr0 = bz1; zr1 = min(blk.plate - 0.06, zr0 + (D + 0.3) * 0.18); o = 0.25
        m.feature('porch_roof', 0); reg = p.get('roof_region', self.st['roof'])
        m.roof(P(s0 - o, D + o, zr0), P(s1 + o, D + o, zr0), P(s0 - o, 0, zr1), P(s1 + o, 0, zr1), reg)
        m.face([P(s0 - o, D + o, zr0 - 0.16), P(s1 + o, D + o, zr0 - 0.16), P(s1 + o, D + o, zr0), P(s0 - o, D + o, zr0)], n, self.trim)
        for s, sg in ((s0 - o, -1), (s1 + o, 1)):
            m.face([P(s, D + o, zr0 - 0.16), P(s, 0, zr1 - 0.16), P(s, 0, zr1), P(s, D + o, zr0)], d * sg, self.trim)
        m.face([P(s0 - o, 0, zr1 - 0.16), P(s1 + o, 0, zr1 - 0.16), P(s1 + o, D + o, zr0 - 0.16), P(s0 - o, D + o, zr0 - 0.16)], -UP, self.soffit)
        if fz > 0.3:   # rails (a deck over 0.3 m): the front either side of the steps, both ends back into the wall
            m.feature('rail', ps)
            rz0, rz1 = fz, fz + 0.95; pe0, pe1 = posts[0], posts[-1]
            def run(sa, oa, sb, ob):
                A = P(sa, oa, 0); B = P(sb, ob, 0); m.strip((A.x, A.y), (B.x, B.y), rz0, rz1, 'T_rail')
                sd = (B - A).normalized().cross(UP) * 0.045
                m.face([A + sd + UP * rz1, B + sd + UP * rz1, B - sd + UP * rz1, A - sd + UP * rz1], UP, self.trim)
            run(pe0, D - 0.18, pe0, 0.0); run(pe1, 0.0, pe1, D - 0.18)
            if st0 - pe0 > 0.2: run(pe0 + 0.08, D - 0.18, st0, D - 0.18)
            if pe1 - st1 > 0.2: run(st1, D - 0.18, pe1 - 0.08, D - 0.18)
            for s in (st0, st1):   # (a front rail that stops at the steps stops on a newel)
                if min(abs(s - q) for q in posts) > 0.2:
                    cc = P(s, D - 0.18, 0); self.fbox((cc.x, cc.y), d, n, 0.1, 0.1, fz, fz + 1.05, self.trim, 'front back left right top')

    def chimney_base(self, c):
        return c.get('from', 0.0 if c.get('through') == 'side' else self.roof_z((c['x0'] + c['x1']) / 2, (c['y0'] + c['y1']) / 2) - 0.5)

    def chimney(self):
        c = self.S.get('chimney')
        if not c: return
        m = self.m; x0, y0, x1, y1, top = c['x0'], c['y0'], c['x1'], c['y1'], c['top']
        z0 = self.chimney_base(c); reg = c.get('region', 'W_brick'); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        # (a side chimney: up to the eaves the stack is the brick's flat colour; the rows go where it stands against the sky)
        zt = max(z0, min(top - 0.5, self.blocks[0].plate)) if c.get('through') == 'side' else z0
        m.feature('chimney', 0)
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            mid = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)); nn = (Vector((*b, 0)) - Vector((*a, 0))).cross(UP).normalized()
            if c.get('through') == 'side' and any(bl.contains(mid.x + nn.x * 0.3, mid.y + nn.y * 0.3) for bl in self.blocks):
                continue   # (the face against the house)
            if zt > z0 + 0.01:
                m.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], zt), (a[0], a[1], zt)], nn, SW(reg) if SW(reg) in m.R else reg, part='chimney')
            m.wall(a, b, zt, top, reg, part='chimney')
        if c.get('cap') == 'pyramid':   # a bell tower: a pyramid roof and a belfry opening on each face
            ph = c.get('cap_h', (x1 - x0) * 0.9); apex = Vector((cx, cy, top + ph)); o = 0.15
            cs = [Vector((x0 - o, y0 - o, top)), Vector((x1 + o, y0 - o, top)), Vector((x1 + o, y1 + o, top)), Vector((x0 - o, y1 + o, top))]
            for a_, b_ in zip(cs, cs[1:] + cs[:1]):
                m.face([a_, b_, apex], (b_ - a_).cross(apex - a_), c.get('cap_region', 'S_clay'), part='chimney')
            if c.get('belfry'):
                m.feature('belfry', 1)
                for nn, cc in (((0, -1, 0), (cx, y0, top - 1.3)), ((0, 1, 0), (cx, y1, top - 1.3)), ((-1, 0, 0), (x0, cy, top - 1.3)), ((1, 0, 0), (x1, cy, top - 1.3))):
                    m.card(cc, nn, (x1 - x0) * 0.45, 1.6, c['belfry'], off=0.015, part='belfry')
            return
        m.box((x0 - 0.05, y0 - 0.05, top), (x1 + 0.05, y1 + 0.05, top + 0.16), 'S_concrete', '+x -x +y -y +z', part='chimney')
        m.feature('chimney_flue', 3)
        m.box((cx - 0.1, cy - 0.1, top + 0.16), (cx + 0.1, cy + 0.1, top + 0.42), 'S_dark', '+x -x +y -y +z')

    def roof_z(self, x, y):
        """the top of the roof over (x, y)"""
        best = 0.0
        for blk in self.blocks:
            r = blk.roof_spec; o = r.get('overhang', 0.45)
            if not (blk.x0 - o <= x <= blk.x1 + o and blk.y0 - o <= y <= blk.y1 + o): continue
            ze = blk.plate + 0.18
            if r['type'] == 'gable':
                hv, v = ((blk.y1 - blk.y0) / 2 + o, abs(y - (blk.y0 + blk.y1) / 2)) if r.get('ridge', 'x') == 'x' else ((blk.x1 - blk.x0) / 2 + o, abs(x - (blk.x0 + blk.x1) / 2))
                best = max(best, ze + (hv - v) / hv * r['rise'])
            elif r['type'] == 'hip':
                hx = (blk.x1 - blk.x0) / 2 + o; hy = (blk.y1 - blk.y0) / 2 + o; h = min(hx, hy)
                best = max(best, ze + min(hx - abs(x - (blk.x0 + blk.x1) / 2), hy - abs(y - (blk.y0 + blk.y1) / 2), h) / h * r['rise'])
            elif r['type'] == 'shed':
                best = max(best, ze + (y - blk.y0 + o) / (blk.y1 - blk.y0 + 2 * o) * r['rise'])
            else:
                best = max(best, blk.plate + r.get('parapet', 0.6))
        return best

    def fixtures(self):
        m = self.m; ex = self.S.get('extras', {}); main = self.blocks[0]
        for o in self.openings():
            if o['kind'] not in ('door', 'french') or o['side'] != 'front': continue
            blk = self.blocks[o.get('block', 0)]; s0, s1, zb, zt = self.ohole(blk, o); n = NRM['front']
            if ex.get('lamp_by_door', True):
                m.feature('lamp', 2); m.card(self.P(blk, 'front', s1 + 0.35, zt - 0.35), n, 0.25, 0.4, 'O_lamp', off=0.06, part='lamp')
            if ex.get('number', True):
                m.feature('number', 2); m.card(self.P(blk, 'front', s0 - 0.45, zt - 0.1), n, 0.4, 0.15, 'O_number', off=0.02, part='number')
        if 'meter' in ex:   # the meter box and its conduit up the wall
            side, at = ex['meter']; n = NRM[side]; d = self.axis(main, side); c = self.P(main, side, main.s_of(side, at), 0)
            m.feature('meter', SIDE_PRIO[side] + 1)
            self.fbox((c.x + n.x * 0.07, c.y + n.y * 0.07), d, n, 0.32, 0.14, 1.2, 1.7, 'S_metal', 'front left right top')
            self.fbox((c.x + n.x * 0.025, c.y + n.y * 0.025), d, n, 0.05, 0.05, 1.7, main.plate, 'S_metal', 'front left right')
        if 'ac' in ex:   # the AC unit on its pad, its fan grille on top
            side, at = ex['ac']; n = NRM[side]; d = self.axis(main, side); c = self.P(main, side, main.s_of(side, at), 0, 0.75)
            m.feature('ac', SIDE_PRIO[side] + 1)
            self.fbox((c.x, c.y), d, n, 1.1, 1.1, 0, 0.08, 'S_concrete', 'front left right top')
            self.fbox((c.x, c.y), d, n, 0.85, 0.85, 0.08, 0.85, 'S_metal', 'front back left right')
            m.card(c + UP * 0.86, UP, 0.75, 0.75, 'O_vent', off=0.0, part='ac')

    # ------------------------------------------------------------------ collision: a quarter of today's too
    def collision(self):
        """what the player meets: each block's body up to half its roof, the porch deck"""
        cols = []
        for blk in self.blocks:
            top = self.roof_z((blk.x0 + blk.x1) / 2, (blk.y0 + blk.y1) / 2)
            cols.append(((blk.x0, blk.y0, 0), (blk.x1, blk.y1, top if blk.roof_spec['type'] == 'flat' else blk.plate + (top - blk.plate) * 0.5)))
        p = self.S.get('porch')
        if p:
            blk = self.blocks[p.get('block', 0)]; side = p['side']; lo, hi = sorted(blk.s_of(side, v) for v in p['span'])
            a = self.P(blk, side, lo, 0); b = self.P(blk, side, hi, p.get('floor', blk.floor), p['depth'])
            cols.append((tuple(min(a[k], b[k]) for k in range(3)), tuple(max(a[k], b[k]) for k in range(3))))
        return cols

    def build(self):
        self.walls(); self.roofs()
        for bi, blk in enumerate(self.blocks):
            for o in self.openings(bi):
                self.opening(bi, blk, o)
        self.porch(); self.chimney()
        self.base_band(); self.belts(); self.corners(); self.downspouts(); self.fixtures()
        import ag_dress; ag_dress.dress_house(self)   # (the research's details: sheds, churches - spec 'dress')
        self.m.cols = self.collision()
        keep = KEEP if 'require' not in self.S else {k: v for k, v in KEEP.items() if k in self.S['require'] or k == 'rail'}
        self.m.fit(self.S.get('budget', 375), keep=keep)   # (a spec's own detail list says what must survive the fit)
        return self.m
