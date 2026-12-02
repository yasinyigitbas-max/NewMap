"""assetgen signs: the lively street furniture of RESEARCH.md §3, on the sign page (sign_q: ag_texmaker.py).
A spec with "kind": "sign" and "type" one of:
  billboard  a bulletin (14.6 x 4.3) or poster (7.5 x 3.7) on a monopole; "v": two faces in a V; "back": the second face
             (an ad) or galvanised; the catwalk (grating, rail), the light arms over the face
  pylon      a strip-mall pylon: a plinth, two columns, the top panel and stacked tenant panels, both sides
  monument   a low monument sign: a granite base, a cabinet with its face both sides
  blade      a projecting blade sign: the bracket at the wall (y = 0, the wall's face; the sign stands out to -y)
  neon       a neon word on a raceway (a skeleton) or a backing cabinet; "words" stack
  motel      the 1950s roadside motel sign: two poles, the trapezoid cabinet, the arrow with chaser bulbs, the star, VACANCY
  donut      a rooftop novelty: a giant donut on a frame, its neon under
  statue     a bronze figure on a stepped granite plinth with its plaque
Faces are both-sided where a sign is seen from both ways. The model's front is -y (as the houses').
Budgets: there is no kit class for signs. A sign is a prop; these are this tool's own caps, quarter-style (a sign the
street reads from far stays small): see SIGN_BUDGET.
Checks (check()): budget, atlas, faces (degenerate, under the ground), clearance (a blade's or a billboard's lowest edge
over the pavement: 2.6 m, 8.5 ft, the sign codes' walking clearance; a billboard 4.5 m), glow (a neon, a lit cabinet:
some of its faces on the emissive), collision (at most 6 boxes, with volume).
Cannot see: how it LOOKS (the renders, day and night), whether the ad reads at speed, where it stands in the city."""
import math
from mathutils import Vector
import ag_mesh

UP = Vector((0, 0, 1))
SIGN_BUDGET = {'billboard': 200, 'pylon': 160, 'monument': 60, 'blade': 60, 'neon': 60, 'motel': 220, 'donut': 260, 'statue': 320}
FRONT = Vector((0, -1, 0)); RIGHT = Vector((1, 0, 0))


def rot(v, a):
    c, s = math.cos(a), math.sin(a); return Vector((v.x * c - v.y * s, v.x * s + v.y * c, v.z))


class Sign:
    def __init__(self, spec):
        self.S = spec; self.m = ag_mesh.Mesh('sign'); self.T = spec['type']; self.low = []   # (lowest edges over the pavement: (what, z, need))

    def budget(self):
        return self.S.get('budget', SIGN_BUDGET[self.T])

    # ------------------------------------------------------------------ pieces
    def pole(self, x, y, r, z0, z1, reg='T_galv', n=6, part='pole'):
        """an n-sided prism standing at (x, y)"""
        m = self.m; c = Vector((x, y, 0))
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p0 = c + Vector((math.cos(a0), math.sin(a0), 0)) * r; p1 = c + Vector((math.cos(a1), math.sin(a1), 0)) * r
            m.quad(p0 + UP * z0, p1 + UP * z0, p1 + UP * z1, p0 + UP * z1, reg, part=part)
        self.m.collide((x - r, y - r, z0), (x + r, y + r, z1))

    def box(self, c, rt, w, d, z0, z1, reg, sides='front back left right top', part='frame'):
        fw = UP.cross(Vector(rt)) * -1   # (rt x up: the side that faces -y when rt is +x)
        self.m.obox(c, rt, fw, w, d, z0, z1, reg, sides, part)

    def face(self, c, rt, w, h, reg, both=True, off=0.0, back=None, part='face'):
        """a sign face (an opening card) centred at c, its width along rt, facing rt x up (-y for rt +x); both: the
        other way too (back: another region there)"""
        rt = Vector(rt).normalized(); n = Vector((rt.y, -rt.x, 0))
        self.m.card(Vector(c), n, w, h, reg, off=off, part=part)
        if both:
            self.m.card(Vector(c), -n, w, h, back or reg, off=off, part=part)

    # ------------------------------------------------------------------ types
    def billboard(self):
        S = self.S; m = self.m; big = S.get('size', 'bulletin') == 'bulletin'
        w, h = (14.6, 4.3) if big else (7.5, 3.7); zb = S.get('height', 9.0 if big else 6.0); zt = zb + h
        ads = S.get('ads', ['AD_brew']); v = S.get('v', 0)   # (v: the V's half angle, degrees)
        m.feature('pole', 0); self.pole(0, 0, 0.5 if big else 0.32, 0, zb - 0.15, n=8)   # (up to the head's frame)
        # the heads: one face square to the road, or two in a V (the apex at the pole, the faces opening back, each read
        # by one direction of traffic)
        if v:
            va = math.radians(v); L_ = Vector((math.cos(va), -math.sin(va), 0)); R_ = Vector((math.cos(va), math.sin(va), 0))
            heads = [(L_, -L_ * w / 2), (R_, R_ * w / 2)]
        else:
            heads = [(RIGHT, Vector((0, 0, 0)))]
        for i, (rt, c0) in enumerate(heads):
            m.feature('frame', 0)
            d = 0.5; fwd = Vector((rt.y, -rt.x, 0)); c = c0 - fwd * (d / 2 if v else 0)
            self.box((c.x, c.y), rt, w + 0.2, d, zb - 0.15, zt + 0.15, 'S_galv', 'top left right')
            m.feature('face', 0)
            m.card(Vector((c.x, c.y, (zb + zt) / 2)) + fwd * d / 2, fwd, w, h, ads[i % len(ads)], off=0.01, part='face')
            back = S.get('back', 'galv')
            if not v:
                if back == 'galv':
                    m.quad(*[Vector((c.x, c.y, 0)) - fwd * d / 2 + rt * sx * (w + 0.2) / 2 * -1 + UP * z for sx, z in ((1, zb - 0.15), (-1, zb - 0.15), (-1, zt + 0.15), (1, zt + 0.15))], 'T_galv', part='face')
                else:
                    m.card(Vector((c.x, c.y, (zb + zt) / 2)) - fwd * d / 2, -fwd, w, h, back, off=0.01, part='face')
            else:
                m.quad(*[Vector((c.x, c.y, 0)) - fwd * d / 2 + rt * sx * (w + 0.2) / 2 * -1 + UP * z for sx, z in ((1, zb - 0.15), (-1, zb - 0.15), (-1, zt + 0.15), (1, zt + 0.15))], 'T_galv', part='face')
            # the catwalk: grating under the face, a rail at its edge
            m.feature('catwalk', 1)
            cw = fwd * (d / 2 + 0.5)
            P = lambda s, o, z: Vector((c.x, c.y, z)) + rt * s + fwd * (d / 2 + o)
            m.face([P(-w / 2, 0, zb - 0.6), P(w / 2, 0, zb - 0.6), P(w / 2, 1.0, zb - 0.6), P(-w / 2, 1.0, zb - 0.6)], UP, 'T_grating', part='catwalk')
            m.face([P(-w / 2, 0, zb - 0.6), P(w / 2, 0, zb - 0.6), P(w / 2, 1.0, zb - 0.6), P(-w / 2, 1.0, zb - 0.6)], -UP, 'T_grating', part='catwalk')
            m.feature('rail', 2)
            m.quad(P(-w / 2, 1.0, zb - 0.6), P(w / 2, 1.0, zb - 0.6), P(w / 2, 1.0, zb + 0.45), P(-w / 2, 1.0, zb + 0.45), 'T_grating', part='rail')
            # the light arms: an arm out over the catwalk and a lamp head looking up at the face
            m.feature('lights', 2)
            for s in ([-w / 3, 0, w / 3] if big else [-w / 4, w / 4]):
                a0, a1 = P(s - 0.05, 0, zb - 0.55), P(s + 0.05, 1.6, zb - 0.45)
                self.box(((a0 + a1) / 2).xy, rt, 0.1, 1.6, zb - 0.55, zb - 0.45, 'S_black', 'top left right', part='lights')
                lc = P(s, 1.7, 0)
                m.obox(lc.xy, rt, fwd, 0.6, 0.35, zb - 0.6, zb - 0.3, 'S_black', 'front left right top bottom', part='lights')
        self.low.append(('face', zb - 0.6, 4.5))

    def pylon(self):
        S = self.S; m = self.m; w = S.get('w', 3.4); panels = S.get('panels', ['PY_market', 'PY_lav', 'PY_nails', 'PY_pho']); top = S.get('top', 'PY_plaza')
        base = 1.2; ph = 1.0; gap = 0.12; tw, th = 4.2, 1.8
        z = base + 0.2
        m.feature('base', 0); self.box((0, 0), RIGHT, w + 1.4, 1.1, 0, base, 'T_granite')
        self.m.collide((-(w + 1.4) / 2, -0.55, 0), ((w + 1.4) / 2, 0.55, base))
        zp = base + 0.2 + len(panels) * (ph + gap)
        m.feature('columns', 0)
        for sx in (-1, 1):
            self.box((sx * (w / 2 + 0.2), 0), RIGHT, 0.4, 0.6, base, zp + th + 0.3, S.get('col', 'S_cream'))
        m.feature('panels', 0)
        self.box((0, 0), RIGHT, w, 0.4, base, zp + 0.05, 'S_black', 'top')
        for i, p in enumerate(reversed(panels)):
            zc = z + i * (ph + gap) + ph / 2
            self.face((0, -0.0, zc), RIGHT, w, ph, p, off=0.2)
        m.feature('top', 0)
        self.box((0, 0), RIGHT, tw + 0.2, 0.55, zp, zp + th + 0.2, S.get('col', 'S_cream'))
        self.face((0, 0, zp + 0.1 + th / 2), RIGHT, tw, th, top, off=0.28)
        m.feature('cap', 1)
        self.box((0, 0), RIGHT, tw + 0.6, 0.8, zp + th + 0.2, zp + th + 0.45, S.get('cap', 'S_teal'), 'front back left right top bottom')
        self.m.collide((-(w / 2 + 0.4), -0.3, base), (w / 2 + 0.4, 0.3, zp + th + 0.45))

    def monument(self):
        S = self.S; m = self.m; w, h = 5.0, 1.5
        m.feature('base', 0); self.box((0, 0), RIGHT, w + 0.8, 1.0, 0, 0.6, 'T_granite')
        m.feature('cabinet', 0); self.box((0, 0), RIGHT, w + 0.3, 0.6, 0.6, 0.6 + h + 0.3, S.get('col', 'S_cream'), 'left right top')
        self.face((0, 0, 0.6 + 0.15 + h / 2), RIGHT, w, h, S.get('face', 'MO_park'), off=0.3)
        m.feature('cap', 1); self.box((0, 0), RIGHT, w + 0.6, 0.8, 0.6 + h + 0.3, 0.6 + h + 0.45, 'T_granite', 'front back left right top')
        self.m.collide((-(w + 0.8) / 2, -0.5, 0), ((w + 0.8) / 2, 0.5, 0.6 + h + 0.45))

    def blade(self):
        """a projecting sign: the wall at y = 0 (the face the sign hangs off), the sign stands out along -y, its faces
        read up and down the street (+-x)"""
        S = self.S; m = self.m; face = S.get('face', 'BL_hotel'); w, h = (0.9, 3.0) if face == 'BL_hotel' else (0.9, 2.0)
        z0 = S.get('z', 3.2); out = 0.45
        m.feature('bracket', 0)
        for zz in (z0 + 0.2, z0 + h - 0.2):
            self.box((0, -(out) / 2), Vector((0, -1, 0)), out, 0.08, zz - 0.04, zz + 0.04, 'S_black', 'front back top left right', part='bracket')
        m.feature('cabinet', 0)
        c = Vector((0, -out - w / 2, 0)); rt = Vector((0, -1, 0))
        self.box((c.x, c.y), rt, w + 0.1, 0.3, z0 - 0.05, z0 + h + 0.05, S.get('col', 'S_navy'), 'left right top bottom')
        self.face((c.x, c.y, z0 + h / 2), rt, w, h, face, off=0.15)
        if S.get('neon_border', True):
            m.feature('cap', 1); self.box((c.x, c.y), rt, w + 0.25, 0.4, z0 + h + 0.05, z0 + h + 0.2, 'S_red', 'front back left right top')
        self.low.append(('blade', z0 - 0.05, 2.6))
        self.m.collide((-0.2, -out - w - 0.05, z0), (0.2, 0, z0 + h))

    def neon(self):
        """neon words on a raceway: a black bar behind each word (skeleton neon), or a cabinet behind them all"""
        S = self.S; m = self.m; words = S.get('words', ['NE_open']); cab = S.get('cabinet', False)
        R = m.R; sizes = [R[wd]['size_m'] if 'size_m' in R[wd] else [2, 1] for wd in words]
        z = S.get('z', 0.3); W = max(s[0] for s in sizes); Ht = sum(s[1] for s in sizes) + 0.1 * (len(sizes) - 1)
        if cab:
            m.feature('cabinet', 0); self.box((0, 0.2), RIGHT, W + 0.4, 0.3, z - 0.2, z + Ht + 0.2, S.get('col', 'S_black'), 'front left right top bottom')
        zz = z + Ht
        for wd, (sw, sh) in zip(words, sizes):
            zz -= sh
            if not cab:
                m.feature('raceway', 0); self.box((0, 0.12), RIGHT, sw * 0.8, 0.12, zz + sh * 0.4, zz + sh * 0.6, 'S_black', 'front left right top bottom', part='raceway')
            m.feature('neon', 0); m.card(Vector((0, 0.03, zz + sh / 2)), FRONT, sw, sh, wd, off=0.0, part='neon')
            zz -= 0.1
        self.m.collide((-W / 2, 0, z), (W / 2, 0.35, z + Ht))

    def motel(self):
        S = self.S; m = self.m
        zc = S.get('height', 5.5); cw, ch = 4.0, 2.4
        m.feature('poles', 0)
        for sx in (-1.2, 1.2): self.pole(sx, 0.15, 0.14, 0, zc + ch, n=6)
        # the cabinet: the painted trapezoid's own shape (ag_texmaker.cab_motel), both faces and its edge band
        r = m.R['CB_motel']; u0, v0, u1, v1 = r['uv']
        Q = [(0.0, 0.05), (1.0, 0.15), (0.92, 0.95), (0.06, 0.88)]   # (u, v) of its corners on the face, v down
        P = lambda q, y: Vector((-cw / 2 + q[0] * cw, y, zc + ch - q[1] * ch))
        UV = lambda q: (u0 + (u1 - u0) * q[0], v0 + (v1 - v0) * q[1])
        m.feature('cabinet', 0)
        for y, n in ((-0.2, FRONT), (0.2, -FRONT)):
            m.face([P(q, y) for q in Q], n, 'CB_motel', part='cabinet', uvs=[UV(q) for q in Q] if n.y < 0 else [UV((1 - q[0], q[1])) for q in Q])
        for i in range(4):
            a, b = Q[i], Q[(i + 1) % 4]; e0, e1 = P(a, -0.2), P(b, -0.2); out = (e1 - e0).cross(Vector((0, 1, 0))).normalized()
            m.face([e0, e1, P(b, 0.2), P(a, 0.2)], out, 'S_teal', part='cabinet')
        # the arrow under it, pointing at the office; the star on top; VACANCY under the arrow
        m.feature('arrow', 0)
        self.box((0.2, 0.15), RIGHT, 4.2, 0.25, zc - 2.05, zc - 0.15, 'S_black', 'left right top bottom', part='arrow')
        self.face((0.2, 0.15, zc - 1.1), RIGHT, 4.0, 1.8, 'NE_arrow', off=0.13)
        m.feature('star', 1)
        self.face((1.3, 0.0, zc + ch + 0.75), RIGHT, 1.6, 1.6, 'NE_star', off=0.02)
        self.pole(1.3, 0.0, 0.05, zc + ch * 0.85, zc + ch + 0.1, n=4)
        m.feature('vacancy', 1)
        self.box((0, 0.15), RIGHT, 3.2, 0.2, zc - 3.05, zc - 2.15, 'S_black', 'left right top bottom', part='vacancy')
        self.face((0, 0.15, zc - 2.6), RIGHT, 3.0, 0.8, 'NE_vacancy', off=0.11)
        self.low.append(('vacancy', zc - 3.05, 2.6))

    def donut(self):
        """a giant donut on the roof (the roof at z = 0 here): a frame of two posts, the torus standing up, facing the street"""
        S = self.S; m = self.m; R, r = S.get('R', 3.0), S.get('r', 1.2); nu, nv = S.get('segs', (14, 7)); zc = r + R + 1.0
        m.feature('frame', 0)
        for sx in (-1.6, 1.6): self.box((sx, 0), RIGHT, 0.25, 0.25, 0, zc - R + 0.5, 'S_black', 'front back left right top', part='frame')
        self.box((0, 0), RIGHT, 3.6, 0.3, 0, 0.3, 'S_black', 'front back left right top', part='frame')
        m.feature('donut', 0)
        C = Vector((0, 0, zc))
        def P(i, j):
            a = 2 * math.pi * i / nu; b = 2 * math.pi * j / nv
            ring = Vector((math.cos(a), 0, math.sin(a)))
            return C + ring * (R + r * math.cos(b)) + Vector((0, -1, 0)) * (r * math.sin(b))
        for i in range(nu):
            for j in range(nv):
                q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
                b = 2 * math.pi * (j + 0.5) / nv
                reg = 'S_pink' if math.sin(b) > 0.25 else 'S_orange'   # (the icing on the street side)
                cen = sum(q, Vector()) / 4; a = 2 * math.pi * (i + 0.5) / nu
                n = cen - (C + Vector((math.cos(a), 0, math.sin(a))) * R)
                m.face(q, n, reg, part='donut')
        m.feature('sign', 1)
        self.face((0, -0.4, 0.75), RIGHT, 3.0, 1.0, S.get('word', 'NE_donuts'), off=0.0, both=False)
        self.m.collide((-R - r, -r, zc - R - r), (R + r, r, zc + R + r))

    def statue(self):
        """a standing figure in bronze (a founder with an arm raised to the bay) on a three-step granite plinth"""
        S = self.S; m = self.m; s = S.get('scale', 1.0)
        steps = [(3.2, 0.0, 0.4), (2.6, 0.4, 0.8), (1.8, 0.8, 2.6)]
        m.feature('plinth', 0)
        for w, z0, z1 in steps:
            self.box((0, 0), RIGHT, w, w, z0, z1, 'T_granite')
        m.feature('cornice', 1); self.box((0, 0), RIGHT, 2.1, 2.1, 2.6, 2.8, 'T_granite', 'front back left right top bottom')
        m.feature('plaque', 1); m.card(Vector((0, -0.9, 1.7)), FRONT, 0.8, 0.45, 'PL_plaque', off=0.01, part='plaque')
        zf = 2.8; B = 'T_bronze'
        def limb(a, b, r0, r1, n=5, cap=True):
            a, b = Vector(a), Vector(b); ax = (b - a).normalized()
            t = ax.orthogonal().normalized(); u = ax.cross(t)
            ring = lambda c, r: [c + (t * math.cos(2 * math.pi * k / n) + u * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
            A, Bq = ring(a, r0), ring(b, r1)
            for k in range(n):
                q = [A[k], A[(k + 1) % n], Bq[(k + 1) % n], Bq[k]]; cen = sum(q, Vector()) / 4
                m.face(q, cen - (a + b) / 2 - ax * ax.dot(cen - (a + b) / 2), B, part='figure')
            if cap:   # (a fan of triangles: the export's tangents take tris and quads only)
                cc = b + ax * 0.02
                for k in range(n):
                    tri = [cc, Bq[k], Bq[(k + 1) % n]]
                    if ((tri[1] - tri[0]).cross(tri[2] - tri[0])).dot(ax) < 0: tri = [cc, Bq[(k + 1) % n], Bq[k]]
                    m.tri(*tri, B, part='figure')
        m.feature('figure', 0)
        S_ = lambda x, y, z: (x * s, y * s, zf + z * s)
        limb(S_(-0.14, 0, 0.0), S_(-0.13, 0, 0.9), 0.1, 0.09, cap=False)          # legs
        limb(S_(0.14, 0.05, 0.0), S_(0.13, 0, 0.9), 0.1, 0.09, cap=False)
        limb(S_(0, 0, 0.85), S_(0, 0, 1.55), 0.24, 0.28, n=6)                       # the coat and the chest
        limb(S_(0, 0, 1.55), S_(0, 0, 1.68), 0.08, 0.08, cap=False)                 # neck
        limb(S_(0, 0, 1.66), S_(0, -0.02, 1.92), 0.12, 0.11, n=6)                   # head
        limb(S_(-0.3, 0, 1.5), S_(-0.38, -0.1, 0.95), 0.07, 0.06)                   # the left arm at the side
        limb(S_(0.3, 0, 1.5), S_(0.55, -0.35, 2.05), 0.07, 0.06)                    # the right arm raised, pointing out
        limb(S_(0, 0, 0.0), S_(0, 0, 0.75), 0.32, 0.22, n=6, cap=False)             # the coat's skirt
        m.feature('hat', 1); limb(S_(0, -0.02, 1.9), S_(0, -0.02, 2.02), 0.2, 0.18, n=6)
        self.m.collide((-1.6, -1.6, 0), (1.6, 1.6, 2.8)); self.m.collide((-0.4 * s, -0.4 * s, 2.8), (0.4 * s, 0.4 * s, 2.8 + 2.0 * s))

    def build(self):
        getattr(self, self.T)()
        self.m.fit(self.budget())


def check(h, spec):
    m = h.m; out = []; cap = h.budget(); t = m.tris()
    out.append(('q', 'budget', t <= cap, '%d tris (cap %d, a sign\'s own cap: ag_signs.SIGN_BUDGET)%s' % (t, cap, '; dropped: ' + ', '.join('%s (p%d, %d)' % d for d in m.dropped) if m.dropped else '')))
    bad = []
    for corners, reg, part in m.faces:
        r = m.R[reg]
        for _, (u, v) in corners:
            if r['kind'] == 'swatch': ok = abs(u - r['uv_center'][0]) < 1e-6 and abs(v - r['uv_center'][1]) < 1e-6
            elif r['kind'] == 'tile': ok = True
            else: ok = r['uv'][0] - 1e-5 <= u <= r['uv'][2] + 1e-5 and r['uv'][1] - 1e-5 <= v <= r['uv'][3] + 1e-5
            if not ok: bad.append((reg, part)); break
    out.append(('q', 'atlas', not bad, 'all faces inside their regions' if not bad else '%d faces leave their region, e.g. %s' % (len(bad), bad[:3])))
    degen = low = 0
    for corners, reg, part in m.faces:
        p = [c for c, _ in corners]
        if sum(((p[i] - p[0]).cross(p[i + 1] - p[0])).length / 2 for i in range(1, len(p) - 1)) < 1e-6: degen += 1
        if min(c.z for c in p) < -1e-3: low += 1
    out.append(('q', 'faces', degen == 0 and low == 0, '%d degenerate, %d under the ground' % (degen, low)))
    if h.low:
        okc = all(z >= need - 1e-3 for _, z, need in h.low)
        out.append(('q', 'clearance', okc, ', '.join('%s %.2f m (need %.1f)' % x for x in h.low)))
    glow = sum(1 for _, reg, _ in m.faces if reg[:3] in ('NE_', 'PY_', 'CB_', 'BL_', 'MO_', 'AD_'))
    if h.T not in ('statue',):
        out.append(('q', 'glow', glow > 0, '%d faces on a lit face (neon, cabinet, ad)' % glow))
    cb = m.cols; vol = all((b[1][i] - b[0][i]) > 1e-3 for b in cb for i in range(3))
    out.append(('q', 'collision', 0 < len(cb) <= 6 and vol, '%d boxes%s' % (len(cb), '' if vol else ', one without volume')))
    return out
