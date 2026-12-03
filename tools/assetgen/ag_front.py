"""assetgen street fronts (3 Dec 2026): the building kinds of the final rebuild (reports/FOUNDATION PLAN.md 4.3, 5, 6).
A front is a building that stands IN a closed street wall: its width is a whole number of 3 m bays, it touches its
neighbours, so its party walls have no faces (only the part that rises above a neighbour), its back is plain.

Where the triangles go (budget from budgets.json: the smaller of the class's and 40 a metre of street front):
 - every storey above the ground floor is ONE quad on a facade strip of the district sheet: the windows, their reveals,
   frames, sills and grime are painted there (ag_sheets.py). A front picks which of the strip's eight bays it shows.
 - the ground floor is geometry, because that is where the player looks: piers, shop windows set back between them,
   REAL door openings (a hole in the wall and in the collision, a dark lobby stub behind, the leaf a node of its own so
   the game can swing it), a counter hatch, a seat ledge, the sign band, awnings, wall lamps, or a whole arcade.
 - what is left goes into relief, least seen last: cornice, string courses, sills, hoods, brackets, balconies.
 fit() (ag_mesh) drops features from the highest priority number down; ground-floor detail has lower numbers than the
 relief of the upper floors, so a tight budget empties the upper floors first and a loose one is spent at eye level.

Frame while building: x along the street (0 .. width), y into the building (0 = the plot line on the street, the front
faces -y), z up. A corner has a second street face on its right or left side.

Spec (json), kind "front" or "corner" - see specs/fronts/*.json and README.md:
  name, kind, district ("oldquarter"), bays, storeys (2..4), depth (m), facade (F_*), u_bay (0..7), back (P_*),
  ground [bay kinds: shop | door | shopdoor | doorc | hatch | wall | ledge], uses [what each bay sells: sign hints],
  awnings [bays], lamps [bays], balconies [[storey, bay]], arcade (true: the ground floor stands back behind piers),
  parapet (0.45 or 0.9), crown (flat | pediment), top ("paint": the roofline is paint, relief up to the third floor | "relief"), party {left, right, back: the neighbour's height in metres},
  corner: side ("right" | "left"), side_bays, side_ground, side_uses, side_awnings
  tints {region: "#rrggbb"}, walls ("tiles" | "wrap"), budget (overrides the table: say why in "about")."""
import math
from ag_vec import Vector, UP
from ag_mesh import Mesh
import ag_budget

PRIO = dict(shell=0, ground=1, cornice=1, awning=2, lamp=2, ledge=2, caps=3, pier_detail=3, console=3, mullion=3, bracket_sign=3,
            balcony=3, string=4, sill=5, hood=6, cornice_bracket=7, parapet_in=9, quoin=10)
PIER_W, RECESS, WALL_T = 0.50, 0.20, 0.50
SHOP_ROOM = dict(cafe=0, bakery=1, market=2, books=3, pharmacy=4, barber=5, bar=6, shop=7, bank=8, hotel=9, theatre=9, tickets=9)
CURTAINS = ['#e8dfc6', '#b9524a', '#7d9a86', '#d8b46a', '#8a93b0', '#e6e2d6']        # pier width, how far the shopfront sits behind the piers, wall thickness at a door
FASCIA_Z0, FASCIA_P = 2.65, 0.08                 # the sign band: from here to the string course, standing 8 cm proud
STRING_H, STRING_P = 0.12, 0.20
CORNICE_H = 0.70
LOBBY_D, LOBBY_H = 2.0, 2.4
ARCADE_D, STEP = 2.4, 0.15


class Run:
    """one street face: s runs along it from its left end (seen from the street), 'inn' is metres into the building
    (negative = out over the pavement), z up"""
    def __init__(self, name, o, d, n, L, bays, ground, uses, awnings, lamps, u_bay, full_ends=(False, False)):
        self.name = name; self.o = Vector(o); self.d = Vector(d); self.n = Vector(n); self.L = L
        self.bays = bays; self.ground = ground; self.uses = uses; self.awnings = set(awnings); self.lamps = set(lamps)
        self.u_bay = u_bay; self.full_ends = full_ends

    def P(self, s, inn, z):
        return self.o + self.d * s - self.n * inn + UP * z

    def box(self, s0, s1, i0, i1, z0, z1):
        """a run-local block as a world box (lo, hi)"""
        a = self.P(s0, i0, z0); b = self.P(s1, i1, z1)
        return (tuple(min(a[k], b[k]) for k in range(3)), tuple(max(a[k], b[k]) for k in range(3)))


class Front:
    def __init__(self, spec, form='whole', budget=None):
        self.S = spec; T = ag_budget; self.form = form; self.bite = None; self.k0 = 99; self.level = 0
        self.side_from = ag_budget.damaged('side_faces_from_m')
        self.mod = T.front('module_m'); self.sh = T.front('storey_m')
        self.dw = T.size('door_clear_w_m'); self.dh = T.size('door_clear_h_m'); self.corr = T.size('corridor_m')
        self.n = int(spec['storeys']); self.W = spec['bays'] * self.mod
        self.corner = spec.get('kind') == 'corner'
        self.D = spec['side_bays'] * self.mod if self.corner else float(spec.get('depth', 12.0))
        self.Hs = self.n * self.sh; self.par = float(spec.get('parapet', 0.9)); self.Ht = self.Hs + self.par
        self.top = spec.get('top', 'paint')   # the roofline: 'paint' (2 Dec, Yasin: tops and roofs as few triangles as can be, their detail in the sheet) | 'relief'
        self.arcade = bool(spec.get('arcade', False))
        self.m = Mesh('oldquarter' if spec.get('district', 'oldquarter') == 'oldquarter' else spec['district'])
        self.m.wrap = spec.get('walls', 'tiles') == 'wrap'
        self.m.OCCLUDERS = {'wall', 'roof', 'pier', 'fascia', 'cornice', 'awning', 'slab', 'stub', 'infill', 'string', 'balcony', 'bite', 'screen', 'rubble'}
        self.L = self.m.layout; self.R = self.m.R
        self.fac = spec.get('facade', 'F_brick'); self.back = spec.get('back', 'P_brick')
        self.fsw = {'F_brick': 'S_brick', 'F_stucco': 'S_stucco', 'F_green': 'S_green', 'F_ochre': 'S_ochre'}.get(self.fac, 'S_stucco')
        gs = spec.get('ground_style', {})
        self.gs = dict(pier=gs.get('pier', 'G_pier_a'), door=gs.get('door', 'G_door_a'),
                       trim=gs.get('trim', 'S_trim'), frame=gs.get('frame', 'S_dark'), awning=gs.get('awning', 'C_awning'))
        g = list(spec['ground']); u = list(spec.get('uses', [])) + [None] * len(g)
        self.runs = [Run('front', (0, 0, 0), (1, 0, 0), (0, -1, 0), self.W, spec['bays'], g, u, spec.get('awnings', []), spec.get('lamps', []), int(spec.get('u_bay', 0)),
                         (self.corner and spec.get('side') == 'left', self.corner and spec.get('side', 'right') == 'right'))]
        if self.corner:
            sg = list(spec['side_ground']); su = list(spec.get('side_uses', [])) + [None] * len(sg); sb = spec['side_bays']
            if spec.get('side', 'right') == 'right':
                self.runs.append(Run('side', (self.W, 0, 0), (0, 1, 0), (1, 0, 0), self.D, sb, sg, su, spec.get('side_awnings', []), spec.get('side_lamps', []), int(spec.get('u_bay', 0)) + spec['bays'], (True, False)))
            else:
                self.runs.append(Run('side', (0, self.D, 0), (0, -1, 0), (-1, 0, 0), self.D, sb, sg, su, spec.get('side_awnings', []), spec.get('side_lamps', []), int(spec.get('u_bay', 0)) + spec['bays'], (False, True)))
        self.front_m = sum(r.L for r in self.runs)
        self.budget, self.col_cap, self.cls = T.front_budget(self.front_m, self.corner, spec.get('class'))
        if 'budget' in spec: self.budget = int(spec['budget'])
        self.marks = []; self.voids = []; self.col = []; self.doors = []; self.shadow_thin = []
        self.seed = sum(ord(c) * (i + 1) for i, c in enumerate(spec['name']))
        if budget is not None: self.budget = int(budget)       # (a damaged form: never more triangles than its whole form)
        self.top_z = self.Ht
        if form.startswith('blown'): self.set_bite(int(form[5:]))
        elif form == 'ruin' and T.damaged('ruin_walls') == 'ground_floor': self.set_bite(4)

    # ------------------------------------------------------------------ faces, in a run's own frame
    def uv(self, reg, s0=0.0, s1=1.0, z0=0.0, z1=1.0, uoff=0.0, f=(0, 1, 0, 1), zbase=None):
        """the four uvs (bottom-left, bottom-right, top-right, top-left) of a face s0..s1 wide and z0..z1 tall on a region.
        swatch: its centre. card: the part f = (u from, u to, v from the bottom, v to) of it. band (stretch): u in metres along
        the run, v across the band. storey strip (tile): u in metres, v by the height inside the storey that starts at zbase."""
        r = self.R[reg]; k = r['kind']
        if k == 'swatch':
            c = tuple(r['uv_center']); return [c, c, c, c]
        u0, v0, u1, v1 = r['uv']
        if k in ('card', 'room'):
            a, b = u0 + (u1 - u0) * f[0], u0 + (u1 - u0) * f[1]; lo, hi = v1 - (v1 - v0) * f[2], v1 - (v1 - v0) * f[3]
            return [(a, lo), (b, lo), (b, hi), (a, hi)]
        if k == 'band':   # a band that does not run the whole sheet: the face takes a piece as long as itself (a longer face is stretched)
            ln = r['len_m']; w = abs(s1 - s0); st_ = (abs(uoff + s0) * 0.37) % (ln - w) if ln - w > 1e-6 else 0.0
            a, b = (u0 + (u1 - u0) * st_ / ln, u0 + (u1 - u0) * (st_ + w) / ln) if w < ln else (u0, u1)
            if 'tile_m' in r:
                tm = r['tile_m']; zb = z0 if zbase is None else zbase; lo, hi = v1 - (v1 - v0) * (z0 - zb) / tm, v1 - (v1 - v0) * (z1 - zb) / tm
            else: lo, hi = v1 - (v1 - v0) * f[2], v1 - (v1 - v0) * f[3]
            return [(a, lo), (b, lo), (b, hi), (a, hi)]
        per = r['u_period_m']; a, b = (uoff + s0) / per, (uoff + s1) / per
        if k == 'stretch':
            lo, hi = v1 - (v1 - v0) * f[2], v1 - (v1 - v0) * f[3]; return [(a, lo), (b, lo), (b, hi), (a, hi)]
        tm = r['tile_m']; zb = z0 if zbase is None else zbase
        if self.m.wrap:   # (rows counted up from the strip's base; the shader wraps them inside the strip)
            return [(a, -(z0 - zb) / tm), (b, -(z0 - zb) / tm), (b, -(z1 - zb) / tm), (a, -(z1 - zb) / tm)]
        lo, hi = v1 - (v1 - v0) * (z0 - zb) / tm, v1 - (v1 - v0) * (z1 - zb) / tm
        return [(a, lo), (b, lo), (b, hi), (a, hi)]

    def F(self, pts, uv, reg, part, normal):
        """add a face that must look toward `normal`: its corners (and their uvs) are turned round if they do not"""
        pts = [Vector(p) for p in pts]
        if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(Vector(normal)) < 0: pts = pts[::-1]; uv = list(uv)[::-1]
        self.m.add(pts, uv, reg, part)

    def vface(self, run, s0, s1, inn, z0, z1, reg, part=None, inward=False, **kw):
        """a standing face along the run at depth inn, facing the street (or, inward=True, the building)"""
        uv = self.uv(reg, s0, s1, z0, z1, **kw)
        if inward: uv = [uv[1], uv[0], uv[3], uv[2]]   # (read from the other side, left and right swap)
        self.F([run.P(s0, inn, z0), run.P(s1, inn, z0), run.P(s1, inn, z1), run.P(s0, inn, z1)], uv, reg, part, -run.n if inward else run.n)

    def sface(self, run, s, i0, i1, z0, z1, reg, toward=1, part=None, **kw):
        """a standing face across the run at s, from depth i0 to i1, facing along the run (toward=1) or against it (-1)"""
        lo, hi = min(i0, i1), max(i0, i1); uv = self.uv(reg, 0.0, hi - lo, z0, z1, **kw)
        self.F([run.P(s, lo, z0), run.P(s, hi, z0), run.P(s, hi, z1), run.P(s, lo, z1)], uv, reg, part, run.d * toward)

    def hface(self, run, s0, s1, i0, i1, z, reg, up=True, part=None, **kw):
        """a level face at height z (up=True: seen from above)"""
        lo, hi = min(i0, i1), max(i0, i1); uv = self.uv(reg, s0, s1, 0.0, hi - lo, **kw)
        self.F([run.P(s0, lo, z), run.P(s1, lo, z), run.P(s1, hi, z), run.P(s0, hi, z)], uv, reg, part, UP if up else -UP)

    def band(self, run, s0, s1, proj, z0, z1, reg, part, top='S_stone', soffit=None, ends=(False, False), inn=0.0, top_face=True, uoff=0.0):
        """a projecting band (fascia, cornice, string, sill): its front, its underside, its top, and the ends asked for"""
        self.vface(run, s0, s1, inn - proj, z0, z1, reg, part, uoff=uoff)
        self.hface(run, s0, s1, inn - proj, inn, z0, soffit or top, up=False, part=part)
        if top_face: self.hface(run, s0, s1, inn - proj, inn, z1, top, up=True, part=part)
        if ends[0]: self.sface(run, s0, inn - proj, inn, z0, z1, top, toward=-1, part=part)
        if ends[1]: self.sface(run, s1, inn - proj, inn, z0, z1, top, toward=1, part=part)

    def mark(self, kind, pos, **kw):
        m = dict(kind=kind, pos=[round(float(c), 4) for c in pos]); m.update(kw)
        for k in ('normal', 'to', 'dir'):
            if k in m: m[k] = [round(float(c), 4) for c in m[k]]
        self.marks.append(m)

    # ------------------------------------------------------------------ the shell
    def shell(self):
        m = self.m; sh = self.sh
        for run in self.runs:
            for k in range(1, self.n):   # each upper storey of a street face: one quad on the facade strip
                for a, b in self.keep(run, k): m.feature('wall', 0); self.storeys(run, a, b, 0.0, k * sh, (k + 1) * sh, self.fac, run.u_bay * self.mod)
            ptop = self.Ht if self.top == 'relief' else self.Ht - CORNICE_H     # (the painted cornice covers the top of it)
            if ptop > self.Hs + 1e-6:
                for a, b in self.keep(run, self.n): m.feature('wall', 0); self.vface(run, a, b, 0.0, self.Hs, ptop, self.fsw, 'wall')   # (the parapet's face)
        # the other sides: a party wall shows only above its neighbour; a back is plain and whole
        party = self.S.get('party', {})
        for side, o, d, n, L in self.other_sides():
            role = 'back' if (side == 'back' and not self.corner) else 'party'
            z_from = 0.0 if role == 'back' and 'back' not in party else float(party.get(side, self.Ht))
            if self.side_from is not None: z_from = min(z_from, self.side_from)     # (plain above the first-floor line: a neighbour's ruin uncovers it)
            if z_from >= self.Ht - 1e-6: continue
            run = Run(side, o, d, n, L, 0, [], [], [], [], (self.seed + len(side)) % 16)
            zb = self.bite[4] if self.bite else self.Ht
            if z_from < zb - 1e-6: m.feature('wall', 0); self.storeys(run, 0.0, L, 0.0, z_from, zb, self.back, run.u_bay * self.mod)
            for a, b in (self.kept(o, d, L) if self.bite else []):
                if max(z_from, zb) < self.Ht - 1e-6: m.feature('wall', 0); self.storeys(run, a, b, 0.0, max(z_from, zb), self.Ht, self.back, run.u_bay * self.mod)
        m.feature('roof', 0)
        zr = self.Hs if self.top == 'relief' else self.Ht      # ('paint': the roof is a lid at the parapet's top; its rim is painted on the roof card)
        for x0, x1, y0, y1 in self.roof_rects():
            self.F([Vector((x0, y0, zr)), Vector((x1, y0, zr)), Vector((x1, y1, zr)), Vector((x0, y1, zr))], self.uv('R_roof', f=(x0 / self.W, x1 / self.W, y0 / self.D, y1 / self.D)), 'R_roof', 'roof', UP)
        if self.bite: self.bite_faces()
        # the parapet's thickness: its inner face and its coping (seen from roofs only; 'relief' tops only)
        t = 0.25
        for side, o, d, n, L in (self.all_sides() if self.top == 'relief' else []):
            run = Run(side, o, d, n, L, 0, [], [], [], [], 0)
            m.feature('parapet', PRIO['parapet_in'], 'parapet inner face and coping')
            self.vface(run, t, L - t, t, self.Hs, self.Ht, 'S_stucco', 'parapet', inward=True)
            self.hface(run, 0.0, L, 0.0, t, self.Ht, 'C_coping', up=True, part='parapet')

    def storeys(self, run, s0, s1, inn, z0, z1, reg, uoff, part='wall', inward=False):
        """a wall on a storey strip from z0 to z1: one quad a storey (walls 'tiles'), or one polygon whose rows the shader
        wraps (walls 'wrap': kit_one_wrap.gdshader)"""
        sh = self.sh
        if self.m.wrap:
            self.vface(run, s0, s1, inn, z0, z1, reg, part, uoff=uoff, zbase=0.0); return
        z = z0
        while z < z1 - 1e-6:
            zb = math.floor(z / sh + 1e-6) * sh; zn = min(z1, zb + sh)
            self.vface(run, s0, s1, inn, z, zn, reg, part, inward=inward, uoff=uoff, zbase=zb); z = zn

    def sstoreys(self, run, s, i0, i1, z0, z1, reg, toward=1, part='wall'):
        """the same across the run: a standing face at s, from depth i0 to i1, a quad a storey"""
        sh = self.sh; z = z0
        while z < z1 - 1e-6:
            zb = math.floor(z / sh + 1e-6) * sh; zn = min(z1, zb + sh)
            self.sface(run, s, i0, i1, z, zn, reg, toward=toward, part=part, uoff=s * 1.7 + 0.3, zbase=zb); z = zn

    def all_sides(self):
        W, D = self.W, self.D
        return [('front', (0, 0, 0), (1, 0, 0), (0, -1, 0), W), ('right', (W, 0, 0), (0, 1, 0), (1, 0, 0), D),
                ('back', (W, D, 0), (-1, 0, 0), (0, 1, 0), W), ('left', (0, D, 0), (0, -1, 0), (-1, 0, 0), D)]

    def other_sides(self):
        street = {'front'} | ({self.S.get('side', 'right')} if self.corner else set())
        return [s for s in self.all_sides() if s[0] not in street]

    def lobbies(self, run):
        """the space behind each opening door of the OTHER street faces (a corner building), as boxes; none where the form's
        doors are stove in"""
        if self.level == 4 and ag_budget.damaged('ruin_doors') == 'blocked': return []
        out = []
        for r2 in self.runs:
            if r2 is run: continue
            ps = self.piers(r2)
            for b2, k2 in enumerate(r2.ground):
                if k2 not in ('door', 'shopdoor'): continue
                s0, s1 = ps[b2][1], ps[b2 + 1][0]; dc = (s0 + s1) / 2 if k2 == 'door' else s1 - 0.18 - self.dw / 2
                out.append(r2.box(dc - self.dw / 2 - 0.1, dc + self.dw / 2 + 0.1, 0.0, 1.5, 0.0, 3.0))
        return out

    # ------------------------------------------------------------------ the ground floor
    def piers(self, run):
        """[(s0, s1)] of the piers on a run: one on every bay line, half ones at the ends (a neighbour brings the other
        half), whole ones at a corner"""
        out = []
        for i in range(run.bays + 1):
            c = i * self.mod
            if i == 0: out.append((0.0, PIER_W if run.full_ends[0] else PIER_W / 2))
            elif i == run.bays: out.append((run.L - (PIER_W if run.full_ends[1] else PIER_W / 2), run.L))
            else: out.append((c - PIER_W / 2, c + PIER_W / 2))
        return out

    def ground(self, run):
        m = self.m; piers = self.piers(run); ar = self.arcade
        wall_in = ARCADE_D if ar else 0.0            # where the ground-floor wall stands
        fl = STEP if ar else 0.0                     # its floor (an arcade is a step up: the kerb band)
        ztop = FASCIA_Z0
        # piers
        for i, (p0, p1) in enumerate(piers):
            m.feature('pier', 0)
            half = (p1 - p0) < PIER_W - 1e-6; fu = (0, 1, 0, 1)
            if half: fu = (0.5, 1, 0, 1) if i == 0 else (0, 0.5, 0, 1)
            self.vface(run, p0, p1, 0.0, 0.0, ztop, self.gs['pier'], 'pier', f=fu)
            dp = PIER_W if ar else RECESS
            if p0 > 1e-6: self.sface(run, p0, 0.0, dp, 0.0, ztop, 'S_stone', toward=-1, part='pier')
            if p1 < run.L - 1e-6: self.sface(run, p1, 0.0, dp, 0.0, ztop, 'S_stone', toward=1, part='pier')
            if ar: self.vface(run, p0, p1, dp, fl, ztop, 'S_stone', 'pier', inward=True)
            m.feature('pier_detail', PRIO['pier_detail'], 'pier base and capital')
            for z0, z1, pr in ((0.0, 0.22, 0.05), (ztop - 0.20, ztop, 0.05)):
                e0, e1 = p0 > 1e-6, p1 < run.L - 1e-6
                self.band(run, p0 - (pr if e0 else 0), p1 + (pr if e1 else 0), pr, z0, z1, 'C_coping', 'pier_detail', top='S_stone', ends=(e0, e1), top_face=z0 < 1.0)
        # the sign band and the string course over it, the whole width
        e = (run.full_ends[0], run.full_ends[1])   # (at a corner the bands run on to meet the other street's)
        m.feature('fascia', 0); self.band(run, -FASCIA_P if e[0] else 0.0, run.L + (FASCIA_P if e[1] else 0.0), FASCIA_P, FASCIA_Z0, self.sh - STRING_H, 'C_fascia', 'fascia', top='S_trim', soffit='S_dark', top_face=False, uoff=run.u_bay * self.mod)
        m.feature('string', PRIO['cornice'], 'shopfront cornice'); self.band(run, -STRING_P if e[0] else 0.0, run.L + (STRING_P if e[1] else 0.0), STRING_P, self.sh - STRING_H, self.sh, 'C_string', 'string', top='S_stone', soffit='S_stone')
        m.feature('caps', PRIO['caps'], 'band ends')
        for end, s in ((0, 0.0), (1, run.L)):
            if not e[end]:
                self.sface(run, s, -FASCIA_P, 0.0, FASCIA_Z0, self.sh - STRING_H, 'S_trim', toward=1 if end else -1, part='fascia')
                self.sface(run, s, -STRING_P, 0.0, self.sh - STRING_H, self.sh, 'S_stone', toward=1 if end else -1, part='string')
        if ar:   # the arcade: its ceiling, the beam's inner face, its floor (a step up), its end walls
            m.feature('wall', 0)
            self.hface(run, 0.0, run.L, 0.0, ARCADE_D, ztop, 'S_soffit', up=False, part='wall')
            self.hface(run, 0.0, run.L, 0.0, ARCADE_D, fl, 'S_pave', up=True, part='slab')
            self.vface(run, 0.0, run.L, 0.0, 0.0, fl, 'S_stone', 'slab')
            if 'left' not in self.S.get('arcade_open', []) and not run.full_ends[0]: self.sface(run, 0.0, 0.0, ARCADE_D, fl, ztop, 'S_stucco', toward=1, part='wall')
            if 'right' not in self.S.get('arcade_open', []) and not run.full_ends[1]: self.sface(run, run.L, 0.0, ARCADE_D, fl, ztop, 'S_stucco', toward=-1, part='wall')
            self.voids.append((run.box(0.0, run.L, PIER_W, ARCADE_D, fl, ztop), 'walk', 0.0))
            for (a0, a1), (b0, b1) in zip(piers[:-1], piers[1:]): self.voids.append((run.box(a1, b0, 0.0, PIER_W, fl, ztop), 'walk', 0.0))
            self.shadow_thin.append(run.box(0.0, run.L, 0.0, ARCADE_D, ztop, self.Ht))
            self.mark('edge', run.P(0.0, 0.0, fl), to=run.P(run.L, 0.0, fl), height=fl, band=ag_budget.band(fl), what='arcade step')
            for (a0, a1), (b0, b1) in zip(piers[:-1], piers[1:]):
                self.mark('lamp', run.P((a1 + b0) / 2, ARCADE_D / 2, ztop - 0.05), normal=(0, 0, -1), what='arcade ceiling lamp')
        # the bays between the piers
        for b in range(run.bays):
            s0, s1 = piers[b][1], piers[b + 1][0]; kind = run.ground[b]; use = run.uses[b]
            hit = self.level >= 2 and not self.stands(run, (s0 + s1) / 2, self.n)       # (a blown form: what fell came down on this bay)
            blocked = self.level == 4 and ag_budget.damaged('ruin_doors') == 'blocked'      # (a ruin: every opening stove in, behind an arcade too)
            if hit and ((not ar and kind in ('shop', 'ledge', 'hatch', 'wall')) or blocked):
                kind = 'rubble'; inn_ = wall_in + (0.0 if ar else RECESS); self.rub_dp = 2.2      # what fell must not lie in the lobby behind a door of the other street face
                def crosses(dp):
                    lo, hi = run.box(s0, s1, inn_, inn_ + dp, 0.0, 3.0)
                    return any(all(lo[k] < h2[k] - 1e-6 and hi[k] > l2[k] + 1e-6 for k in (0, 1)) for l2, h2 in self.lobbies(run))
                while self.rub_dp > 0.45 and crosses(self.rub_dp): self.rub_dp -= 0.25
                if crosses(self.rub_dp): kind = run.ground[b]
            self.bay(run, b, kind, use, s0, s1, wall_in + (0.0 if ar else RECESS), fl, ztop)
            if b in run.awnings and not ar and not hit: self.awning(run, s0 - 0.05, s1 + 0.05)
            if kind != 'wall' and use:   # the sign band over a shop
                self.mark('sign', run.P((s0 + s1) / 2, -FASCIA_P - 0.01, (FASCIA_Z0 + self.sh - STRING_H) / 2), normal=run.n, w=min(2.4, s1 - s0 - 0.1), h=self.sh - STRING_H - FASCIA_Z0 - 0.10,
                          type='fascia', sign='W_' + use, use=use, on=run.name)
        cn = self.S.get('canopy' if run.name == 'front' else 'side_canopy')
        if cn and not ar and not (self.level >= 2 and any(not self.stands(run, (q + 0.5) * self.mod, self.n) for q in range(int(cn[0]), int(cn[1]) + 1))): self.canopy(run, int(cn[0]), int(cn[1]))
        # wall lamps and hanging signs on the piers
        for i, (p0, p1) in enumerate(piers):
            c = (p0 + p1) / 2
            if (i in run.lamps or (i - 1) in run.lamps) and not ar and 0 < i < run.bays: self.lamp(run, c, 2.25)
            if 0 < i < run.bays:
                left_use = run.uses[i - 1]
                if left_use and run.ground[i - 1] != 'wall' and self.stands(run, c, 1):
                    z = self.sh + 0.75; pr = 0.85
                    m.feature('sign_bracket', PRIO['bracket_sign'], 'hanging sign bracket')
                    for t_ in (1, -1): self.F([run.P(c, -pr, z + 0.36), run.P(c, 0.0, z + 0.36), run.P(c, 0.0, z + 0.42), run.P(c, -pr, z + 0.42)], self.uv('S_iron'), 'S_iron', 'sign_bracket', run.d * t_)
                    self.mark('sign', run.P(c, -pr / 2 - 0.05, z), normal=run.d, w=0.7, h=0.7, type='blade', sign='B_' + left_use, use=left_use, two_sided=True, on=run.name)

    def glass(self, run, s0, s1, inn, z0, z1, card, f, part='infill'):
        self.vface(run, s0, s1, inn, z0, z1, card, part, f=f)

    def room_face(self, run, s0, s1, inn, z0, z1, room, cx, zc, bars=0, cur=0, lit=1, colour=0, part='infill'):
        """a window onto a room (kit_one.gdshader): the face's uv runs 0..1 across the window, its second uv says where it
        lies on the room's front (cx: the room's middle along the run, zc: the room's middle height) and carries, in whole
        numbers, the room's number and the window's bars / curtain / light / curtain colour"""
        K = self.L['rooms']['shops' if room >= 32 else 'upper']; hw, hh = K['half_m']
        if self.m.wrap:   # (the whole-wall-one-polygon comparison has no rooms: the room's picture lies flat in the window)
            fr = lambda v: min(1.0, max(0.0, v * 0.5 + 0.5))
            self.vface(run, s0, s1, inn, z0, z1, 'I_shop_%d' % (room - 32) if room >= 32 else 'I_room_%d' % room, part, f=(fr((s0 - cx) / hw), fr((s1 - cx) / hw), fr((z0 - zc) / hh), fr((z1 - zc) / hh))); return
        code = 1 + bars + 4 * cur + 16 * lit + 32 * colour
        e = lambda v, n: (min(1.0, max(-1.0, v)) * 0.5 + 0.5) * 0.96 + 0.02 + 2.0 * n
        u2 = lambda s, z: (e((s - cx) / hw, room), e((z - zc) / hh, code))
        reg = 'I_shop_%d' % (room - 32) if room >= 32 else 'I_room_%d' % room
        self.F([run.P(s0, inn, z0), run.P(s1, inn, z0), run.P(s1, inn, z1), run.P(s0, inn, z1)],
               [(0.0, 1.0) + u2(s0, z0), (1.0, 1.0) + u2(s1, z0), (1.0, 0.0) + u2(s1, z1), (0.0, 0.0) + u2(s0, z1)], reg, part, run.n)

    def bay(self, run, b, kind, use, s0, s1, inn, fl, ztop):
        """the infill of one bay between two piers, standing at depth inn"""
        m = self.m; w = s1 - s0; trim = self.gs['trim']
        shop = 32 + SHOP_ROOM.get(use, (b + self.seed) % 10)       # the room behind this bay's glass: the one that fits what the bay sells
        bc = (s0 + s1) / 2; zc = fl + self.L['rooms']['shops']['centre_z']; open_ = 0 if (self.seed * 3 + b) % 7 == 0 else 1   # (one shop in seven is shut: dark at night)
        rz = fl + 0.50; hz = ztop - 0.15                      # stall riser top, glass head
        def window(a0, a1, riser=True, card=shop, fu=None):
            """riser + glass + head from a0 to a1; the glass shows the matching part of the shop card"""
            fu = fu or ((a0 - s0) / w, (a1 - s0) / w)
            if riser: self.vface(run, a0, a1, inn, fl, rz, 'C_riser', 'infill', uoff=b * 0.7)
            self.room_face(run, a0, a1, inn, rz if riser else fl, hz, shop, bc, zc, lit=open_)
        def head(a0, a1):
            self.vface(run, a0, a1, inn, hz, ztop, trim, 'infill')
        def post(c, z0=None, z1=None):
            self.vface(run, c - 0.04, c + 0.04, inn - 0.03, fl if z0 is None else z0, hz if z1 is None else z1, self.gs['frame'], 'infill')
        m.feature('infill', 0)
        if kind in ('shop', 'ledge'):
            deep = 0.60 if kind == 'ledge' else 0.0; base = inn; inn_ = inn + deep
            if kind == 'ledge':   # a masonry seat between the piers, the window set back behind it
                sz = fl + 0.45
                self.vface(run, s0, s1, base - RECESS if not self.arcade else base, fl, sz, 'C_riser', 'slab', uoff=b * 0.7)
                self.hface(run, s0, s1, base - RECESS if not self.arcade else base, inn_, sz, 'S_stone', up=True, part='slab')
                self.sface(run, s0, base, inn_, sz, ztop, 'S_stone', toward=1, part='infill'); self.sface(run, s1, base, inn_, sz, ztop, 'S_stone', toward=-1, part='infill')
                self.hface(run, s0, s1, base, inn_, ztop, 'S_soffit', up=False, part='infill')
                self.room_face(run, s0, s1, inn_, sz, hz, shop, bc, zc, lit=open_); self.vface(run, s0, s1, inn_, hz, ztop, trim, 'infill')
                o0 = base - RECESS if not self.arcade else base
                self.voids.append((run.box(s0, s1, o0, inn_, sz, ztop), 'niche', fl))
                self.mark('edge', run.P(s0, o0, sz), to=run.P(s1, o0, sz), height=round(sz - fl, 3), band=ag_budget.band(sz - fl), what='seat ledge')
                self.mark('people', run.P((s0 + s1) / 2, o0 + 0.25, sz), normal=run.n, type='bench', seats=max(1, int(w / 0.8)))
            else:
                window(s0, s1); head(s0, s1)
                m.feature('ledge', PRIO['ledge'], 'shop window sill'); self.band(run, s0, s1, 0.06, rz - 0.05, rz, 'C_coping', 'sill', top='S_stone', inn=inn)
                m.feature('mullion', PRIO['mullion'], 'shop window mullions')
                for k in (1, 2): post(s0 + w * k / 3, rz)
                self.vface(run, s0, s1, inn - 0.03, hz - 0.46, hz - 0.40, self.gs['frame'], 'infill')   # the transom bar
            self.mark('people', run.P((s0 + s1) / 2, (-0.9 if not self.arcade else ARCADE_D / 2), fl if self.arcade else 0.0), normal=-run.n, type='window', use=use)
        elif kind in ('door', 'shopdoor', 'doorc'):
            dc = (s0 + s1) / 2 if kind != 'shopdoor' else s1 - 0.08 - self.dw / 2 - 0.10
            d0, d1 = dc - self.dw / 2, dc + self.dw / 2; real = kind != 'doorc'
            if d0 - 0.08 - s0 > 0.05: window(s0, d0 - 0.08)
            if s1 - d1 - 0.08 > 0.05: window(d1 + 0.08, s1)
            head(s0, s1) if hz < ztop else None
            dz = fl + self.dh
            for c in (d0 - 0.04, d1 + 0.04): post(c, fl, hz)                                   # the door frame's posts
            self.vface(run, d0, d1, inn - 0.03, dz, dz + 0.08, self.gs['frame'], 'infill')     # its head
            if hz - dz - 0.08 > 0.02: self.glass(run, d0, d1, inn, dz + 0.08, hz, 'G_transom', (0, 1, 0, 1))
            if real:
                wi = inn + WALL_T - RECESS                                # the wall's inner face
                m.feature('stub', 0, 'door reveal and lobby stub')
                self.sface(run, d0, inn, wi, fl, dz, 'S_trim', toward=1, part='stub'); self.sface(run, d1, inn, wi, fl, dz, 'S_trim', toward=-1, part='stub')
                self.hface(run, d0, d1, inn, wi, dz, 'S_trim', up=False, part='stub')
                l0, l1 = dc - self.corr / 2, dc + self.corr / 2; lb = wi + LOBBY_D; lh = fl + LOBBY_H
                self.hface(run, l0, l1, inn, lb, fl + 0.004, 'S_lobby', up=True, part='stub')       # floor (through the opening too)
                self.hface(run, l0, l1, wi, lb, lh, 'S_lobby', up=False, part='stub')
                self.sface(run, l0, wi, lb, fl, lh, 'S_lobby', toward=1, part='stub'); self.sface(run, l1, wi, lb, fl, lh, 'S_lobby', toward=-1, part='stub')
                self.vface(run, l0, l1, lb, fl, lh, 'S_lobby', 'stub')
                self.vface(run, l0, d0, wi, fl, lh, 'S_lobby', 'stub', inward=True); self.vface(run, d1, l1, wi, fl, lh, 'S_lobby', 'stub', inward=True)
                self.vface(run, d0, d1, wi, dz, lh, 'S_lobby', 'stub', inward=True)
                self.voids.append((run.box(d0, d1, -0.5, wi, fl, dz), 'door', 0.0))
                self.voids.append((run.box(l0, l1, wi, lb, fl, lh), 'lobby', 0.0))
                hinge = run.P(d0, inn + 0.05, fl)
                self.doors.append(dict(run=run, hinge=hinge, w=self.dw, h=self.dh, card=self.gs['door'], inn=inn + 0.05, s0=d0, fl=fl))
                self.mark('door', run.P(dc, inn, fl), normal=run.n, w=self.dw, h=self.dh, opens=True, leaf='door_%d' % (len(self.doors) - 1), hinge=[round(float(c), 4) for c in hinge], use=use, on=run.name)
                self.mark('people', run.P(dc, -0.8 if not self.arcade else ARCADE_D * 0.4, 0.0 if not self.arcade else fl), normal=run.n, type='doorway', use=use)
            else:
                self.vface(run, d0, d1, inn + 0.02, fl, dz, self.gs['door'], 'infill')
                self.mark('door', run.P(dc, inn, fl), normal=run.n, w=self.dw, h=self.dh, opens=False, use=use, on=run.name)
            if use: self.mark('sign', run.P(d1 + 0.08 + min(0.3, max(0.0, (s1 - d1 - 0.08) / 2)), inn - 0.012, fl + 1.45), normal=run.n, w=0.42, h=0.21, type='plate', sign='T_open', use=use, on=run.name)
        elif kind == 'hatch':
            cz = fl + 0.95; hw = min(1.6, w - 0.5); c = (s0 + s1) / 2; h0, h1 = c - hw / 2, c + hw / 2
            self.vface(run, s0, s1, inn, fl, cz, 'C_riser', 'infill', uoff=b * 0.7, f=(0, 1, 0, 1))
            self.vface(run, s0, h0, inn, cz, ztop, trim, 'infill'); self.vface(run, h1, s1, inn, cz, ztop, trim, 'infill')
            self.vface(run, h0, h1, inn, cz + 1.25, ztop, trim, 'infill'); self.glass(run, h0, h1, inn, cz, cz + 1.25, 'G_hatch', (0, 1, 0, 1))
            m.feature('slab', 0, 'counter')
            out = inn - RECESS - 0.25 if not self.arcade else inn - 0.35
            self.band(run, h0 - 0.1, h1 + 0.1, inn - out, cz - 0.08, cz, 'C_coping', 'slab', top='S_wood', soffit='S_dark', ends=(True, True), inn=inn)
            self.col.append(dict(box=run.box(h0 - 0.1, h1 + 0.1, out, inn, cz - 0.08, cz), base=fl, what='counter'))
            self.mark('edge', run.P(h0 - 0.1, out, cz), to=run.P(h1 + 0.1, out, cz), height=round(cz - fl, 3), band=ag_budget.band(cz - fl), what='counter')
            self.mark('people', run.P(c, out - 0.45, fl), normal=-run.n, type='counter', use=use)
            self.mark('people', run.P(c, inn + 0.6, fl), normal=run.n, type='counter_staff', use=use)
            self.mark('people', run.P(h1 + 0.5, out - 0.45, fl), dir=run.d, type='queue', places=4, use=use)
        elif kind == 'rubble':   # (a blown form) the shopfront stove in: what fell lies in the opening, inside the building's line
            dp = self.rub_dp; fa = ((b * 37 + self.seed) % 50) / 100.0
            self.vface(run, s0, s1, inn, fl, fl + 0.45, 'C_riser', 'infill', uoff=b * 0.7, f=(0, 1, 0, 0.9)); head(s0, s1)
            self.F([run.P(s0, inn, fl + 0.45), run.P(s1, inn, fl + 0.45), run.P(s1, inn + dp, hz - 0.25), run.P(s0, inn + dp, hz - 0.25)], self.uv('D_rubble', f=(fa, fa + 0.42, 0, 1)), 'D_rubble', 'infill', UP - run.n)
            self.sface(run, s0, inn, inn + dp, fl + 0.45, hz, 'S_dark', toward=1, part='infill'); self.sface(run, s1, inn, inn + dp, fl + 0.45, hz, 'S_dark', toward=-1, part='infill')
            self.hface(run, s0, s1, inn, inn + dp, hz, 'S_dark', up=False, part='infill')
        else:   # 'wall': a house wall with a ground-floor window
            self.vface(run, s0, s1, inn, fl, ztop, self.fsw, 'infill')
            gw = 'G_gwin_a' if (b + self.seed) % 2 == 0 else 'G_gwin_b'; c = (s0 + s1) / 2
            m.feature('opening', PRIO['ground'], 'ground-floor window'); self.vface(run, c - 0.6, c + 0.6, inn - 0.015, fl + 0.85, fl + 2.45, gw, 'opening', f=(0, 1, 0, 1))

    def awning(self, run, s0, s1):
        m = self.m; za, zb, pr, val = 2.62, 2.42, 1.20, 0.20; reg = self.gs['awning']; r = self.R[reg]; uo = s0
        m.feature('awning', PRIO['awning'], 'awning')
        a0, a1 = run.P(s0, 0.0, za), run.P(s1, 0.0, za); b0, b1 = run.P(s0, -pr, zb), run.P(s1, -pr, zb)
        per = r['u_period_m']; u0, v0, u1, v1 = r['uv']; ua, ub = (uo + s0) / per, (uo + s1) / per
        self.F([b0, b1, a1, a0], [(ua, v1), (ub, v1), (ub, v0), (ua, v0)], reg, 'awning', UP)                                  # the slope
        vm = v0 + (v1 - v0) * 0.72
        self.F([b0 - UP * val, b1 - UP * val, b1, b0], [(ua, v1), (ub, v1), (ub, vm), (ua, vm)], reg, 'awning', run.n)            # the valance
        self.F([run.P(s0, 0.0, za), run.P(s0, -pr, zb), run.P(s0, 0.0, zb)], [tuple(self.R['S_canvas']['uv_center'])] * 3, 'S_canvas', 'awning', -run.d)
        self.F([run.P(s1, -pr, zb), run.P(s1, 0.0, za), run.P(s1, 0.0, zb)], [tuple(self.R['S_canvas']['uv_center'])] * 3, 'S_canvas', 'awning', run.d)
        m.feature('awning_arm', PRIO['mullion'], 'awning stays')
        for s_ in (s0 + 0.04, s1 - 0.04):   # an iron stay at each end, from the wall down to the front bar
            for t_ in (1, -1): self.F([run.P(s_, 0.0, 1.78), run.P(s_, -pr, zb - 0.07), run.P(s_, -pr, zb - 0.02), run.P(s_, 0.0, 1.83)], self.uv('S_iron'), 'S_iron', 'awning', run.d * t_)
        m.feature('awning_under', PRIO['awning'] + 1, 'awning underside')
        self.F([a0, a1, b1, b0], [tuple(self.R['S_canvas']['uv_center'])] * 4, 'S_canvas', 'awning', -UP)
        self.shadow_thin.append(run.box(s0, s1, -pr, 0.0, zb - val, za))

    def canopy(self, run, b0, b1):
        """a marquee over bays b0..b1 (a theatre, a hotel): a deep box above the doors with sign places on its three faces
        and lamp places under it; it casts through a thin shadow box of its own"""
        m = self.m; s0, s1 = b0 * self.mod + 0.1, (b1 + 1) * self.mod - 0.1; pr = 2.0; z0, z1 = self.sh - 0.05, self.sh + 0.65
        m.feature('canopy', PRIO['awning'], 'marquee')
        self.vface(run, s0, s1, -pr, z0, z1, 'C_fascia', 'canopy', uoff=s0)
        self.sface(run, s0, -pr, 0.0, z0, z1, 'C_fascia', toward=-1, part='canopy'); self.sface(run, s1, -pr, 0.0, z0, z1, 'C_fascia', toward=1, part='canopy')
        self.hface(run, s0, s1, -pr, 0.0, z0, 'S_soffit', up=False, part='canopy'); self.hface(run, s0, s1, -pr, 0.0, z1, 'S_metal', up=True, part='canopy')
        self.shadow_thin.append(run.box(s0, s1, -pr, 0.0, z0, z1))
        use = run.uses[b0] or 'theatre'; c = (s0 + s1) / 2; zc = (z0 + z1) / 2
        self.mark('sign', run.P(c, -pr - 0.01, zc), normal=run.n, w=min(4.8, s1 - s0 - 0.4), h=z1 - z0 - 0.12, type='marquee', sign='M_' + use, use=use, on=run.name)
        self.mark('sign', run.P(s0 - 0.01, -pr / 2, zc), normal=-run.d, w=pr - 0.3, h=z1 - z0 - 0.12, type='marquee_side', sign='W_' + use, use=use, on=run.name)
        self.mark('sign', run.P(s1 + 0.01, -pr / 2, zc), normal=run.d, w=pr - 0.3, h=z1 - z0 - 0.12, type='marquee_side', sign='W_' + use, use=use, on=run.name)
        n = max(2, int((s1 - s0) / 1.5))
        for i in range(n): self.mark('lamp', run.P(s0 + (s1 - s0) * (i + 0.5) / n, -pr / 2, z0 - 0.02), normal=(0, 0, -1), what='marquee lamp', on=run.name)
        z = self.sh + 1.2; h = min(2 * self.sh - 0.6, self.Hs - self.sh - 0.9)   # a tall neon blade over it
        self.mark('sign', run.P(c, -0.55, z + h / 2), normal=run.d, w=0.9, h=h, type='neon', sign='N_' + use, use=use, two_sided=True, on=run.name)

    def lamp(self, run, c, z):
        """a wall lantern on a pier: an iron arm and a four-sided lantern (its glass glows at night)"""
        m = self.m; pr, w, h = 0.34, 0.16, 0.30
        m.feature('lamp', PRIO['lamp'], 'wall lamp')
        for t_ in (1, -1): self.F([run.P(c, -pr, z + h + 0.02), run.P(c, 0.0, z + h + 0.02), run.P(c, 0.0, z + h + 0.07), run.P(c, -pr, z + h + 0.07)], self.uv('S_iron'), 'S_iron', 'lamp', run.d * t_)
        cx = -pr
        self.vface(run, c - w / 2, c + w / 2, cx - w / 2, z, z + h, 'G_lamp', 'lamp'); self.vface(run, c - w / 2, c + w / 2, cx + w / 2, z, z + h, 'G_lamp', 'lamp', inward=True)
        self.sface(run, c - w / 2, cx - w / 2, cx + w / 2, z, z + h, 'G_lamp', toward=-1, part='lamp', f=(0, 1, 0, 1))
        self.sface(run, c + w / 2, cx - w / 2, cx + w / 2, z, z + h, 'G_lamp', toward=1, part='lamp', f=(0, 1, 0, 1))
        self.hface(run, c - w / 2, c + w / 2, cx - w / 2, cx + w / 2, z, 'S_iron', up=False, part='lamp')
        self.mark('lamp', run.P(c, cx, z + h / 2), normal=run.n, what='wall lantern', on=run.name)

    # ------------------------------------------------------------------ the relief of the upper floors
    def relief(self, run):
        m = self.m; sh = self.sh; S = self.S; mod = self.mod
        e = (run.full_ends[0], run.full_ends[1])
        # the top cornice: the silhouette against the sky
        cp = 0.38; z0, z1 = self.Hs - 0.50, self.Hs + 0.20
        paint = self.top != 'relief'; top_k = 2 if paint else 99     # ('paint': relief only up to the third floor)
        if paint:   # the cornice is ONE flat quad at the very top: shelf, dentils, brackets and their shadows are painted
            for a, b in self.keep(run, self.n):
                m.feature('cornice', 0, 'top cornice (painted)')
                self.vface(run, a, b, -0.02, self.Ht - CORNICE_H, self.Ht, 'C_cornice', 'cornice', uoff=run.u_bay * mod)
        else:
            m.feature('cornice', PRIO['cornice'], 'top cornice')
            self.band(run, -cp if e[0] else 0.0, run.L + (cp if e[1] else 0.0), cp, z0, z1, 'C_cornice', 'cornice', top='S_stone', soffit='S_soffit', uoff=run.u_bay * mod)
            m.feature('caps', PRIO['caps'], 'cornice ends')
            if not e[0]: self.sface(run, 0.0, -cp, 0.0, z0, z1, 'S_stone', toward=-1, part='cornice')
            if not e[1]: self.sface(run, run.L, -cp, 0.0, z0, z1, 'S_stone', toward=1, part='cornice')
        if S.get('crown', 'flat') == 'pediment' and run.name == 'front' and self.stands(run, run.L / 2 - min(3.0, run.L / 4), self.n) and self.stands(run, run.L / 2 + min(3.0, run.L / 4), self.n):   # a raised panel over the middle with a low gable
            c = run.L / 2; hw = min(3.0, run.L / 4); zb = self.Ht; zt = zb + 0.9
            m.feature('pediment', PRIO['cornice'], 'pediment')
            self.vface(run, c - hw, c + hw, 0.0, zb, zb + 0.35, self.fsw, 'wall')
            self.F([run.P(c - hw, 0.0, zb + 0.35), run.P(c + hw, 0.0, zb + 0.35), run.P(c, 0.0, zt)], [tuple(self.R[self.fsw]['uv_center'])] * 3, self.fsw, 'wall', run.n)
            m.feature('pediment_trim', PRIO['string'], 'pediment coping')
            for a, bb in ((c - hw, c), (c, c + hw)):
                za, zb_ = (zb + 0.35, zt) if a < c else (zt, zb + 0.35)
                self.F([run.P(a, -0.10, za), run.P(bb, -0.10, zb_), run.P(bb, -0.10, zb_ + 0.12), run.P(a, -0.10, za + 0.12)], self.uv('C_coping', a, bb), 'C_coping', 'cornice', run.n)
                self.F([run.P(a, -0.10, za + 0.12), run.P(a, 0.0, za + 0.12), run.P(bb, 0.0, zb_ + 0.12), run.P(bb, -0.10, zb_ + 0.12)], self.uv('S_stone'), 'S_stone', 'cornice', UP)
        # string courses on the floor lines between upper storeys
        for k in range(2, min(self.n, top_k + 1)):
            for a, b in self.keep(run, k):
                m.feature('string', PRIO['string'], 'string course')
                self.band(run, a - (0.10 if e[0] and a < 1e-6 else 0.0), b + (0.10 if e[1] and b > run.L - 1e-6 else 0.0), 0.10, k * sh - 0.10, k * sh + 0.06, 'C_string', 'string', top='S_stone', soffit='S_stone', uoff=3.0 * k)
        wins = self.R[self.fac].get('windows', []); BARS = {'F_brick': 1, 'F_stucco': 2, 'F_green': 3, 'F_ochre': 2}.get(self.fac, 1)
        if not self.m.wrap and self.S.get('rooms', True):   # the rooms behind the windows of the second and third floors (the lower floor first)
            for k in range(1, min(self.n, top_k + 1)):
                m.feature('room_window', 1 + k, 'windows onto rooms, storey %d' % (k + 1))
                for b in range(run.bays):
                    if not self.stands(run, b * mod + mod / 2, k): continue
                    hsh = (self.seed * 7 + k * 13 + (b + run.u_bay) * 5 + len(run.name)) % 97
                    for w_ in wins:
                        c = b * mod + w_['cx']; q = 0.075; top = w_['z1'] - q if w_.get('head') != 'arch' else w_['z1'] - w_['w'] / 2
                        self.room_face(run, c - w_['w'] / 2 + q, c + w_['w'] / 2 - q, -0.012, k * sh + w_['z0'] + q, k * sh + top, hsh % 10, b * mod + mod / 2,
                                       k * sh + self.L['rooms']['upper']['centre_z'], bars=BARS, cur=(hsh // 3) % 4, lit=1 if hsh % 5 < 2 else 0, colour=hsh % 6, part='room_window')
        balc = {(int(a), int(b)) for a, b in (S.get('balconies', []) if run.name == 'front' else S.get('side_balconies', []))}
        for k in range(1, min(self.n, top_k + 1)):   # (the lower a storey, the sooner it gets its relief: the fitter drops the higher ones first)
            zf = k * sh
            for kind_, pr_, dz0, dz1, pj in (('sill', PRIO['sill'], -0.10, 0.0, 0.10), ('hood', PRIO['hood'], 0.10, 0.20, 0.12)):
                m.feature(kind_, pr_ + 2 * (k - 1), 'window %ss, storey %d' % (kind_, k + 1))
                for b in range(run.bays):
                    if not self.stands(run, b * mod + mod / 2, k): continue
                    if (k, b) in balc and kind_ == 'sill': continue
                    for w_ in wins:
                        if kind_ == 'hood' and w_.get('head') == 'arch': continue
                        c = b * mod + w_['cx']; hw = w_['w'] / 2 + 0.10
                        zz = zf + (w_['z0'] if kind_ == 'sill' else w_['z1'])
                        self.vface(run, c - hw, c + hw, -pj, zz + dz0, zz + dz1, 'C_coping', kind_, uoff=c)
                        self.hface(run, c - hw, c + hw, -pj, 0.0, zz + dz0, 'S_stone', up=False, part=kind_)
            for b in range(run.bays):
                if (k, b) not in balc or not self.stands(run, b * mod + mod / 2, k): continue
                c = b * mod + mod / 2; hw = 1.05; pj = 0.80; zb = zf + 0.30
                m.feature('balcony', PRIO['balcony'], 'balcony')
                self.band(run, c - hw, c + hw, pj, zb - 0.12, zb, 'C_coping', 'balcony', top='S_stone', soffit='S_soffit', ends=(True, True))
                for inward in (False, True): self.vface(run, c - hw, c + hw, -pj + 0.02, zb, zb + 0.95, 'G_rail', 'balcony', inward=inward)
                for s_, tw in ((c - hw, -1), (c + hw, 1)):
                    for t_ in (1, -1): self.sface(run, s_, -pj + 0.02, 0.0, zb, zb + 0.95, 'G_rail', toward=t_, part='balcony', f=(0, 0.37, 0, 1))
        # brackets under the cornice, two a bay
        for half in ((0, 1) if not paint else ()):   # (two features: a tight budget keeps one a bay)
          m.feature('cornice_bracket', PRIO['cornice_bracket'] + half, 'cornice brackets, %s' % ('one a bay' if half == 0 else 'the second a bay'))
          for b in range(run.bays):
            for c in ((b * mod + 0.75,) if half == 0 else (b * mod + 2.25,)):
                bw, bp, bz0, bz1 = 0.14, 0.26, z0 - 0.34, z0
                self.vface(run, c - bw / 2, c + bw / 2, -bp, bz0 + 0.12, bz1, 'S_stone', 'bracket')
                self.F([run.P(c - bw / 2, 0.0, bz0), run.P(c + bw / 2, 0.0, bz0), run.P(c + bw / 2, -bp, bz0 + 0.12), run.P(c - bw / 2, -bp, bz0 + 0.12)], self.uv('S_stone'), 'S_stone', 'bracket', run.n * 0.4 - UP)
                for s_, t_ in ((c - bw / 2, -1), (c + bw / 2, 1)): self.sface(run, s_, -bp, 0.0, bz0 + 0.12, bz1, 'S_stone', toward=t_, part='bracket')
        # consoles at the ends of the sign band, over the piers
        m.feature('console', PRIO['console'], 'fascia consoles')
        for i, (p0, p1) in enumerate(self.piers(run)):
            if i in (0, run.bays) and not e[0 if i == 0 else 1]: continue
            c = (p0 + p1) / 2; cw = 0.22; cz0, cz1 = FASCIA_Z0 - 0.02, sh - STRING_H
            self.vface(run, c - cw / 2, c + cw / 2, -0.16, cz0, cz1, 'C_coping', 'console', uoff=c)
            for s_, t_ in ((c - cw / 2, -1), (c + cw / 2, 1)): self.sface(run, s_, -0.16, -FASCIA_P, cz0, cz1, 'S_stone', toward=t_, part='console')
            self.hface(run, c - cw / 2, c + cw / 2, -0.16, -FASCIA_P, cz0, 'S_stone', up=False, part='console')

    # ------------------------------------------------------------------ collision: the solid minus its voids
    def collision(self):
        """boxes: the building's block minus its voids (door openings, lobby stubs, an arcade's walk, a seat ledge's
        niche), cut into level slabs at every void's floor and ceiling, each slab into rectangles, equal rectangles of
        slabs that follow each other joined again; then the parapet (four low walls on the roof) and what stands out (a
        counter). Each box carries 'base': the level a person stands on to reach its top (for the height bands)."""
        H = self.Hs if self.top == 'relief' else self.Ht; W, D = self.W, self.D
        if self.bite: self.voids.append((((self.bite[0], self.bite[2], self.bite[4]), (self.bite[1], self.bite[3], H + 1.0)), 'bite', 0.0))
        V = [((max(lo[0], 0.0), max(lo[1], 0.0), max(lo[2], 0.0)), (min(hi[0], W), min(hi[1], D), min(hi[2], H)), reach) for (lo, hi), tag, reach in self.voids]
        cut = lambda vals: [v for i, v in enumerate(sorted(set(round(x, 4) for x in vals))) if True]
        xs = cut([0.0, W] + [v[0][0] for v in V] + [v[1][0] for v in V]); ys = cut([0.0, D] + [v[0][1] for v in V] + [v[1][1] for v in V])
        zs = cut([0.0, H] + [v[0][2] for v in V] + [v[1][2] for v in V])
        nx, ny = len(xs) - 1, len(ys) - 1; open_ = {}; done = []
        for k in range(len(zs) - 1):
            zc = (zs[k] + zs[k + 1]) / 2
            solid = [[not any(lo[0] < (xs[i] + xs[i + 1]) / 2 < hi[0] and lo[1] < (ys[j] + ys[j + 1]) / 2 < hi[1] and lo[2] < zc < hi[2] for lo, hi, _ in V) for i in range(nx)] for j in range(ny)]
            used = [[False] * nx for _ in range(ny)]; rects = []
            for j in range(ny):
                for i in range(nx):
                    if used[j][i] or not solid[j][i]: continue
                    i1 = i
                    while i1 + 1 < nx and not used[j][i1 + 1] and solid[j][i1 + 1]: i1 += 1
                    j1 = j
                    while j1 + 1 < ny and all(not used[j1 + 1][q] and solid[j1 + 1][q] for q in range(i, i1 + 1)): j1 += 1
                    for jj in range(j, j1 + 1):
                        for q in range(i, i1 + 1): used[jj][q] = True
                    rects.append((xs[i], ys[j], xs[i1 + 1], ys[j1 + 1]))
            nxt = {}
            for r in rects: nxt[r] = open_.pop(r, zs[k])            # (the same rectangle as in the slab below: one box goes on)
            for r, z0 in open_.items(): done.append((r, z0, zs[k]))
            open_ = nxt
        for r, z0 in open_.items(): done.append((r, z0, H))
        boxes = []
        for (x0, y0, x1, y1), z0, z1 in sorted(done, key=lambda t: (t[1], t[0])):
            above = [reach for lo, hi, reach in V if abs(lo[2] - z1) < 1e-4 and lo[0] < x1 - 1e-4 and hi[0] > x0 + 1e-4 and lo[1] < y1 - 1e-4 and hi[1] > y0 + 1e-4]
            boxes.append(dict(box=((x0, y0, z0), (x1, y1, z1)), base=min(above) if above else 0.0, what='block'))
        t = 0.25
        for side, o, d, n, L in self.all_sides():   # the parapet: low walls on the roof
            run = Run(side, o, d, n, L, 0, [], [], [], [], 0)
            if self.top == 'relief': boxes.append(dict(box=run.box(0.0 if side in ('front', 'back') else t, L if side in ('front', 'back') else L - t, 0.0, t, H, self.Ht), base=H, what='parapet'))
            for a, b in self.kept(o, d, L):
                self.mark('edge', run.P(a, 0.0, self.Ht), to=run.P(b, 0.0, self.Ht), height=round(self.Ht, 3), band=ag_budget.band(self.Ht), from_roof=round(self.Ht - H, 3), band_from_roof=ag_budget.band(self.Ht - H), what='parapet' if self.top == 'relief' else 'roof edge')
        if self.bite:   # the edges a bite made: the roof's broken edges and the edge of the floor laid open
            x0, x1, y0, y1, zb = self.bite; xi = x0 if self.bite_right else x1; xo = x1 if self.bite_right else x0; e = 1e-6
            if e < xi < W - e and H > zb + e: self.mark('edge', (xi, y0, self.Ht), to=(xi, y1, self.Ht), height=round(self.Ht, 3), band=ag_budget.band(self.Ht), from_roof=0.0, band_from_roof=ag_budget.band(0.0), what='broken roof edge')
            if y1 < D - e and x1 - x0 < W - e: self.mark('edge', (x0, y1, self.Ht), to=(x1, y1, self.Ht), height=round(self.Ht, 3), band=ag_budget.band(self.Ht), from_roof=0.0, band_from_roof=ag_budget.band(0.0), what='broken roof edge')
            self.mark('edge', (x0, y0, zb), to=(x1, y0, zb), height=round(zb, 3), band=ag_budget.band(zb), what='edge of the floor laid open')
            if self.corner: self.mark('edge', (xo, y0, zb), to=(xo, y1, zb), height=round(zb, 3), band=ag_budget.band(zb), what='edge of the floor laid open')
        self.col = boxes + self.col
        self.m.cols = [c['box'] for c in self.col]

    def shadow_boxes(self):
        """the building's shadow box: four walls and a top, set inside the walls by the table's inset. With an arcade the
        box is the part that stands on the ground; the storeys over the walk are a thin box of their own."""
        ins = ag_budget.asset('shadow_box')['inset_m']; lo = [ins, ins, 0.0]; hi = [self.W - ins, self.D - ins, self.Ht - ins]
        if self.form == 'ruin' and not self.bite: return self.ruin_shadow
        if self.bite: hi[2] = self.bite[4] - ins          # (a blown form: the box is what stands under the bite; what stands beside it has boxes of its own)
        if self.arcade:
            for run in self.runs:
                if run.name == 'front': lo[1] = ARCADE_D + ins
                elif self.S.get('side', 'right') == 'right': hi[0] = self.W - ARCADE_D - ins
                else: lo[0] = ARCADE_D + ins
        thin = []
        for b in self.shadow_thin:
            l, h = b; l = [l[0], l[1], l[2]]; h = [h[0], h[1], h[2]]
            for k in range(2):   # (kept inside the plot's walls too)
                if l[k] >= -1e-6 and h[k] <= (self.W, self.D)[k] + 1e-6: l[k] = max(l[k], ins); h[k] = min(h[k], (self.W, self.D)[k] - ins)
            if h[2] >= self.Ht - 1e-6: h[2] = self.Ht - ins
            thin.append((tuple(l), tuple(h)))
        if self.bite:
            for x0, x1, y0, y1 in self.roof_rects(): thin.append(((x0 + ins, y0 + ins, self.bite[4] - ins), (x1 - ins, y1 - ins, self.Ht - ins)))
        return (tuple(lo), tuple(hi)), thin

    # ------------------------------------------------------------------ all of it
    def build(self):
        if self.form == 'ruin' and not self.bite: self.build_ruin(); return
        self.shell()
        for run in self.runs: self.ground(run)
        for run in self.runs: self.relief(run)
        if self.bite:
            for run in self.runs: self.teeth(run)
            self.bite_pile()
        self.collision()
        self.raw_tris = self.m.tris() + 4 * len(self.doors)
        self.m.fit(self.budget - 4 * len(self.doors), keep={})
        self.form_marks()

    # ------------------------------------------------------------------ the damaged forms (3 Dec 2026)
    # Yasin: "i want destruction in real sense ... staged destruction", "there should be several layers to the destruction,
    # buildings shouldnt switch suddenly from fine to ruined". The forms, each a further stage of the one before:
    #   burnt1, burnt2   the SAME mesh as the whole form; ag_newkit turns windows to broken, burnt-out rooms and lays soot
    #   blown1..blown3   a box-shaped bite out of the upper storeys that grows wider and lower; the inside laid open
    #   ruin             low stubs of the outer walls and a heap of rubble in steps (budgets.json damaged_forms.ruin_walls)
    # Nothing of a damaged form lies outside the whole form's outline: what fell lies INSIDE the walls.
    def h01(self, i):
        return ((self.seed * 31 + i * 17) % 97) / 96.0

    def set_bite(self, level):
        """the bite of a blown form, from one end of the street face (a corner: from the street corner). 1: a bay of the top
        storey; 2: wider and a storey lower; 3: all but one end, down to the shopfronts; 4: every upper storey (the ruin
        whose ground floor stays whole)"""
        n, bays, mod = self.n, self.S['bays'], self.mod; q = max(1, bays // 4)
        k0 = (n - 1, max(1, n - 2), 1, 1)[level - 1]; bw = (q, max(2, bays // 2), bays - q, bays)[level - 1]
        if self.corner:
            sb = self.S['side_bays']; qs = max(1, sb // 4); y1 = (qs, max(2, sb // 2), sb - qs, sb)[level - 1] * mod
            right = self.S.get('side', 'right') == 'right'
        else:
            right = self.seed % 2 == 1; y1 = self.D if level >= 3 else min(self.D / 2, 6.0)
        x0, x1 = (self.W - bw * mod, self.W) if right else (0.0, bw * mod)
        self.bite = (x0, x1, 0.0, y1, k0 * self.sh); self.k0 = k0; self.bite_right = right; self.level = level

    def kept(self, o, d, L, k=None):
        """the stretches [(a, b)] of a wall line (from o along d, L long) that still stand above the bite's floor"""
        if self.bite is None or (k is not None and k < self.k0): return [(0.0, L)]
        x0, x1, y0, y1, zb = self.bite; o = Vector(o); d = Vector(d); e = 1e-6
        ins = lambda s: x0 - e <= (o + d * s)[0] <= x1 + e and y0 - e <= (o + d * s)[1] <= y1 + e
        cs = [(v - o[0]) / d[0] for v in (x0, x1)] if abs(d[0]) > 0.5 else [(v - o[1]) / d[1] for v in (y0, y1)]
        cuts = sorted({0.0, float(L)} | {round(c, 6) for c in cs if e < c < L - e})
        return [(a, b) for a, b in zip(cuts[:-1], cuts[1:]) if not ins((a + b) / 2)]

    def keep(self, run, k):
        return self.kept(run.o, run.d, run.L, k)

    def stands(self, run, s, k):
        return any(a - 1e-6 <= s <= b + 1e-6 for a, b in self.keep(run, k))

    def roof_rects(self):
        W, D = self.W, self.D; e = 1e-6
        if not self.bite: return [(0.0, W, 0.0, D)]
        x0, x1, y0, y1, zb = self.bite; out = []
        if x0 > e: out.append((0.0, x0, 0.0, D))
        if x1 < W - e: out.append((x1, W, 0.0, D))
        if y1 < D - e: out.append((x0, x1, y1, D))
        return out

    def bite_faces(self):
        """what a bite lays open: the floor under what fell, the cut through the building, and a neighbour's wall where the
        bite reaches a party line (the neighbour has no faces there: this form brings them, looking inward)"""
        m = self.m; x0, x1, y0, y1, zb = self.bite; fr = self.runs[0]; W, D = self.W, self.D; e = 1e-6
        m.feature('bite', 0, 'the inside laid open')
        self.hface(fr, x0, x1, y0, y1, zb + 0.01, 'D_rubble', up=True, part='bite')
        xi = x0 if self.bite_right else x1
        if e < xi < W - e: self.sstoreys(fr, xi, y0, y1, zb, self.Ht, 'D_inner', toward=1 if self.bite_right else -1, part='bite')
        if y1 < D - e: self.storeys(fr, x0, x1, y1, zb, self.Ht, 'D_inner', x0 * 0.7 + 1.0, part='bite')
        party = self.S.get('party', {}); street = {'front'} | ({self.S.get('side', 'right')} if self.corner else set())
        if self.side_from is not None: return      # (every building has its own side walls above the first-floor line)
        for side, xp, tw in (('right', W, -1), ('left', 0.0, 1)):
            if side in street or not (x0 - e <= xp <= x1 + e): continue
            ph = min(float(party.get(side, self.Ht)), self.Ht)
            if ph > zb + e: m.feature('screen', 0, 'the neighbour\'s wall laid bare'); self.sstoreys(fr, xp, y0, y1, zb, ph, 'D_inner', toward=tw, part='screen')
        if y1 >= D - e and (self.corner or 'back' in party):
            ph = min(float(party.get('back', self.Ht)), self.Ht)
            if ph > zb + e: m.feature('screen', 0, 'the neighbour\'s wall laid bare'); self.storeys(fr, x0, x1, D, zb, ph, 'D_inner', 2.0, part='screen')

    def puv(self, reg, s, z, uoff, zbase):
        r = self.R[reg]; u0, v0, u1, v1 = r['uv']; return ((uoff + s) / r['u_period_m'], v1 - (v1 - v0) * (z - zbase) / r['tile_m'])

    def teeth(self, run):
        """the torn edges of a street face round a bite: teeth of wall standing on the line where the storeys broke off, and
        teeth reaching out from the cut end of each storey that still stands"""
        m = self.m; zb = self.bite[4]; sh = self.sh; uo = run.u_bay * self.mod; fac = self.fac; kp = self.keep(run, self.k0); hh = len(run.name) * 5
        gone = [(0.0, run.L)] if not kp else ([(kp[0][1], run.L)] if kp[0][0] < 1e-6 else [(0.0, kp[0][0])])
        g0, g1 = gone[0]
        if g1 - g0 < 0.3: return
        m.feature('teeth', 2, 'torn wall edges'); s = g0; i = 0
        while s < g1 - 0.3:
            w = min(g1 - s, 0.7 + 0.9 * self.h01(i + hh)); hg = 0.22 + 0.62 * self.h01(i + hh + 7); ap = s + w * (0.2 + 0.6 * self.h01(i + hh + 3))
            self.F([run.P(s, 0, zb), run.P(s + w, 0, zb), run.P(ap, 0, zb + hg)], [self.puv(fac, s, zb, uo, zb), self.puv(fac, s + w, zb, uo, zb), self.puv(fac, ap, zb + hg, uo, zb)], fac, 'teeth', run.n)
            s += w; i += 1
        if kp:
            cut, dr = (kp[0][1], 1) if kp[0][0] < 1e-6 else (kp[0][0], -1)
            m.feature('teeth', 3, 'torn wall ends')
            for k in range(self.k0, self.n):
                for j in range(2):
                    z0 = k * sh + 0.15 + j * 1.6; z1 = z0 + 0.9 + 0.5 * self.h01(k * 5 + j + hh); zm = z0 + (z1 - z0) * (0.3 + 0.4 * self.h01(k + j * 3 + hh)); rc = 0.28 + 0.42 * self.h01(k * 3 + j + 11 + hh)
                    self.F([run.P(cut, 0, z0), run.P(cut, 0, z1), run.P(cut + dr * rc, 0, zm)], [self.puv(fac, cut, z0, uo, k * sh), self.puv(fac, cut, z1, uo, k * sh), self.puv(fac, cut + dr * rc, zm, uo, k * sh)], fac, 'teeth', run.n)

    def terrace(self, x0, x1, y0, y1, z, rise, open_, f=(0, 1, 0, 1), part='rubble', mark=True, run_m=0.40):
        """one step of a rubble heap: a level top at z and a sloping side on each side named in open_ ('-y', '+y', '-x',
        '+x'); its collision is a box with its top at z, so the top is a height the player can use (budgets.json heights)"""
        fr = self.runs[0]; zl = z - rise
        self.hface(fr, x0, x1, y0, y1, z, 'D_rubble', up=True, part=part, f=f)
        for sd in open_:
            if sd == '-y': a, b, c, d, n, ln = (x0, y0 - run_m, zl), (x1, y0 - run_m, zl), (x1, y0, z), (x0, y0, z), Vector((0, -1, 1)), (x0, x1)
            elif sd == '+y': a, b, c, d, n, ln = (x1, y1 + run_m, zl), (x0, y1 + run_m, zl), (x0, y1, z), (x1, y1, z), Vector((0, 1, 1)), (x0, x1)
            elif sd == '-x': a, b, c, d, n, ln = (x0 - run_m, y1, zl), (x0 - run_m, y0, zl), (x0, y0, z), (x0, y1, z), Vector((-1, 0, 1)), (y0, y1)
            else: a, b, c, d, n, ln = (x1 + run_m, y0, zl), (x1 + run_m, y1, zl), (x1, y1, z), (x1, y0, z), Vector((1, 0, 1)), (y0, y1)
            self.F([a, b, c, d], self.uv('D_scree', ln[0], ln[1], uoff=z * 5.0 + len(sd)), 'D_scree', part, n)
        self.col.append(dict(box=((x0, y0, zl), (x1, y1, z)), base=zl, what='rubble'))
        if mark and '-y' in open_: self.mark('edge', (x0, y0, z), to=(x1, y0, z), height=round(rise, 3), base=round(zl, 3), band=ag_budget.band(rise), what='rubble step')

    def bite_pile(self):
        """what fell lies on the floor the bite laid open: one step of rubble in the inner corner"""
        x0, x1, y0, y1, zb = self.bite; w = min(3.0, (x1 - x0) * 0.55); d = min(3.2, (y1 - y0) * 0.5); W, D = self.W, self.D
        if self.level == 4:   # the ruin whose ground floor stands: the heap climbs in three steps into the corner away from the street(s), and one piece of wall still stands
            party = self.S.get('party', {}); own_back = not self.corner and 'back' not in party
            left = (self.S.get('side', 'right') == 'right') if self.corner else (self.seed % 2 == 0)
            yb = D - (0.45 if own_back else 0.0); yf = 1.5; xa, xb = 0.0, W
            if self.corner: xa, xb = (0.0, W - 1.7) if left else (1.7, W)
            self.m.feature('rubble', 0, 'the heap')
            for j, (share, back_) in enumerate(((1.0, 0.0), (0.55, 1.9), (0.30, 3.8))):
                wd = max(1.6, (xb - xa) * share); ya = yf + back_
                if ya > yb - 1.2: break
                a, b = (xa, min(xb, xa + wd)) if left else (max(xa, xb - wd), xb)
                op = ['-y'] + (['+y'] if own_back else []) + ((['+x'] if b < W - 1e-6 else []) if left else (['-x'] if a > 1e-6 else []))
                self.terrace(a, b, ya, yb, zb + 0.45 * (j + 1), 0.45, op, f=((0, 1, 0, 1), (0.1, 0.9, 0.1, 1), (0.3, 1, 0, 0.8))[j])
            run = self.runs[0]; fac = self.fac; uo = run.u_bay * self.mod; a, b = (0.0, 2.0) if left else (run.L - 2.0, run.L); zt = zb + 2.3; dr = 1 if left else -1
            self.m.feature('teeth', 1, 'a piece of wall still standing')
            self.storeys(run, a, b, 0.0, zb, zt, fac, uo, part='teeth'); self.storeys(run, a, b, 0.35, zb, zt, 'D_inner', 0.5, part='teeth', inward=True)
            for c0, c1, ap, hg in ((a, a + 0.9, a + 0.3, 0.7), (a + 0.9, b, a + 1.5, 0.45)):
                self.F([run.P(c0, 0, zt), run.P(c1, 0, zt), run.P(ap, 0, zt + hg)], [self.puv(fac, c0, zt, uo, zb), self.puv(fac, c1, zt, uo, zb), self.puv(fac, ap, zt + hg, uo, zb)], fac, 'teeth', run.n)
            cut = b if left else a
            self.F([run.P(cut, 0, zb + 0.84), run.P(cut, 0, zb + 1.9), run.P(cut + dr * 0.5, 0, zb + 1.2)], [self.puv(fac, cut, zb + 0.84, uo, zb), self.puv(fac, cut, zb + 1.9, uo, zb), self.puv(fac, cut + dr * 0.5, zb + 1.2, uo, zb)], fac, 'teeth', run.n)
            return
        if w < 1.2 or d < 1.2: return
        self.m.feature('rubble', 2, 'rubble on the floor laid open')
        xa, xb, op = (x0, x0 + w, '+x') if self.bite_right else (x1 - w, x1, '-x')
        if not (1e-6 < (x0 if self.bite_right else x1) < self.W - 1e-6): xa, xb, op = (x0 + 0.6, x0 + 0.6 + w, '+x')     # (the bite takes the whole width: the heap lies free)
        self.terrace(xa, xb, y1 - d, y1, zb + 0.45, 0.45, ['-y', op] + (['-x'] if xa > x0 + 0.1 and op == '+x' else []), f=(0.2, 0.9, 0.1, 0.9))

    def form_marks(self):
        """which marks a damaged form carries (budgets.json damaged_forms.marks_kept); a burnt lamp or sign is dead"""
        if self.form == 'whole': return
        key = 'blown' if self.form.startswith('blown') else self.form
        if self.form == 'ruin': key = 'ruin'
        kept = set(ag_budget.damaged('marks_kept')[key])
        self.marks = [m for m in self.marks if m['kind'] in kept and not (self.form == 'ruin' and m['kind'] == 'door')]
        if self.form != 'burnt1':
            for m in self.marks:
                if m['kind'] in ('sign', 'lamp'): m['dead'] = True

    def rface(self, run, s, i0, i1, z0, z1, reg, toward, part='stub'):
        """a standing face across the run whose band runs UP it: the section of a broken wall"""
        r = self.R[reg]; u0, v0, u1, v1 = r['uv']; ln = r['len_m']; hg = z1 - z0; st_ = (z0 * 3.1 + s * 0.7) % max(ln - hg, 1e-6)
        a, b = u0 + (u1 - u0) * st_ / ln, u0 + (u1 - u0) * min(st_ + hg, ln) / ln; lo, hi = min(i0, i1), max(i0, i1)
        self.F([run.P(s, lo, z0), run.P(s, hi, z0), run.P(s, hi, z1), run.P(s, lo, z1)], [(a, v1), (a, v0), (b, v0), (b, v1)], reg, part, run.d * toward)

    def stub_row(self, run, segs, T, back, top_ok=lambda i: True):
        """a row of wall stubs along a run. segs: [(s0, s1, height, front depth, paint)] where paint(s0, s1, h) makes the
        street face. Each stub: its street face, its inner face, its broken top, the broken section where its neighbour is
        lower; a collision box; a climb edge if its top can be reached; a thin shadow box if it is tall."""
        m = self.m
        for i, (s0, s1, h, inn, paint) in enumerate(segs):
            if h <= 1e-6: continue
            m.feature('stub', 0, 'wall stub'); paint(s0, s1, h)
            self.storeys(run, s0, s1, T, 0.0, h, back, s0 * 0.9 + 0.4, part='stub', inward=True)
            if top_ok(i):
                self.hface(run, s0, s1, inn, T, h, 'D_edge', up=True, part='stub', uoff=s0 * 2.3)
                self.col.append(dict(box=run.box(s0, s1, inn, T, 0.0, h), base=0.0, what='stub'))
                if h < ag_budget.table()['heights']['not_climbable_from'] - 1e-6:
                    self.mark('edge', run.P(s0, inn, h), to=run.P(s1, inn, h), height=round(h, 3), band=ag_budget.band(h), what='wall stub')
                if h >= 1.8: self.ruin_tall.append(run.box(s0, s1, inn, T, 0.0, h))
            for j, sd, tw in ((i - 1, s0, -1), (i + 1, s1, 1)):
                if not (0 <= j < len(segs)): continue
                hj, innj = segs[j][2], segs[j][3]
                if h > hj + 1e-6:
                    if hj > 1e-6: self.rface(run, sd, inn, T, hj, h, 'D_edge', tw)
                    else: self.sface(run, sd, inn, T, 0.0, h, 'S_stone', toward=tw, part='stub')
                if hj > 1e-6 and innj > inn + 1e-6: self.sface(run, sd, inn, innj, 0.0, min(h, hj), 'S_stone', toward=tw, part='stub')
            self.top_z = max(self.top_z, h)

    def build_ruin(self):
        """the last form: low stubs of the outer walls, the neighbours' walls laid bare, and what fell as a heap in steps
        inside the walls. Every top is one of the table's heights; the heap's steps rise 0.45 m each."""
        m = self.m; W, D = self.W, self.D; fr = self.runs[0]; T = WALL_T; S = self.S; party = S.get('party', {})
        HS = [1.9, 0.95, 2.8, 1.3, 2.4, 0.95, 1.9]; gaps = ag_budget.damaged('ruin_doors') == 'open'
        self.top_z = 0.0; self.ruin_tall = []; self.doors = []
        m.feature('ground', 0, 'the floor under the ruin'); self.hface(fr, 0.0, W, 0.0, D, 0.02, 'D_rubble', up=True, part='ground', f=(0, 1, 0, 1))
        for ri, run in enumerate(self.runs):       # the street faces: piers and what stood between them
            piers = self.piers(run); segs = []; hq = (self.seed * 13 + ri * 7) % 101; tall_i = 0 if hq % 2 == 0 else run.bays
            for i, (p0, p1) in enumerate(piers):
                full = (i == 0 and run.full_ends[0]) or (i == run.bays and run.full_ends[1])
                h = 3.6 if full else (3.3 + 0.3 * (hq % 4) if i == tall_i else HS[(hq + i * 3) % len(HS)])
                half = (p1 - p0) < PIER_W - 1e-6; fu = ((0.5, 1) if i == 0 else (0, 0.5)) if half else (0, 1)
                def pier_face(s0, s1, h, fu=fu, run=run):
                    self.vface(run, s0, s1, 0.0, 0.0, min(h, FASCIA_Z0), self.gs['pier'], 'stub', f=(fu[0], fu[1], 0, min(h, FASCIA_Z0) / FASCIA_Z0))
                    if h > FASCIA_Z0 + 1e-6: self.vface(run, s0, s1, 0.0, FASCIA_Z0, h, self.fsw, 'stub')
                segs.append((p0, p1, h, 0.0, pier_face))
                if i < run.bays:
                    kind = run.ground[i]; b0, b1 = p1, piers[i + 1][0]
                    if kind in ('door', 'shopdoor', 'doorc'): hb = 0.0 if gaps else 0.45
                    elif kind == 'wall': hb = (0.95, 1.3)[(hq + i) % 2]
                    else: hb = 0.45
                    def bay_face(s0, s1, h, i=i, kind=kind, run=run):
                        if kind == 'wall': self.vface(run, s0, s1, RECESS, 0.0, h, self.fsw, 'stub')
                        else: self.vface(run, s0, s1, RECESS, 0.0, h, 'C_riser', 'stub', uoff=i * 0.7, f=(0, 1, 0, 0.9))
                    segs.append((b0, b1, hb, RECESS, bay_face))
            skip = {0} if (ri > 0 and run.full_ends[0]) else ({len(segs) - 1} if (ri > 0 and run.full_ends[1]) else set())   # (a corner pier is one block: the first street face makes its top)
            self.stub_row(run, segs, T, 'D_inner', top_ok=lambda i, skip=skip: i not in skip)
        own_back = False
        for side, o, d, n, L in self.other_sides():
            run = Run(side, o, d, n, L, 0, [], [], [], [], (self.seed + len(side)) % 16)
            if side == 'back' and not self.corner and 'back' not in party:      # the building's own back wall: three stubs
                own_back = True; hb = [2.8, 1.9, 3.6]; r0 = self.seed % 3; segs = []
                for j in range(3):
                    def back_face(s0, s1, h, run=run): self.storeys(run, s0, s1, 0.0, 0.0, h, self.back, run.u_bay * self.mod, part='stub')
                    segs.append((L * j / 3, L * (j + 1) / 3, hb[(j + r0) % 3], 0.0, back_face))
                self.stub_row(run, segs, 0.35, 'D_inner')
            else:                                                                 # a neighbour's wall laid bare, looking inward
                ph = min(float(party.get(side, self.Ht)), self.Ht)
                m.feature('screen', 0, 'the neighbour\'s wall laid bare'); self.storeys(run, 0.0, L, 0.0, 0.0, ph, 'D_inner', run.u_bay * 1.3, part='screen', inward=True)
        # the heap: four steps of 0.45 m, climbing into the corner away from the street(s)
        left = (S.get('side', 'right') == 'right') if self.corner else (self.seed % 2 == 0)       # the heap's corner: left (x = 0) or right
        yb = D - (0.35 if own_back else 0.0); yf = T + 1.2; xa, xb = 0.0, W
        if self.corner: xa, xb = (0.0, W - T - 1.2) if left else (T + 1.2, W)
        span = xb - xa; m.feature('rubble', 0, 'the heap')
        for j, (share, back_) in enumerate(((1.0, 0.0), (0.62, 1.7), (0.38, 3.5), (0.20, 5.2))):
            w = max(1.6, span * share); ya = yf + back_
            if ya > yb - 1.2: break
            a, b = (xa, min(xb, xa + w)) if left else (max(xa, xb - w), xb)
            op = ['-y'] + ((['+x'] if b < W - 1e-6 else []) if left else (['-x'] if a > 1e-6 else []))
            self.terrace(a, b, ya, yb, 0.45 * (j + 1), 0.45, op, f=((0, 1, 0, 1), (0.1, 0.9, 0.1, 1), (0.3, 1, 0, 0.8), (0, 0.6, 0.2, 1))[j])
            if j == 0: t1 = (a, b, ya, yb)
        m.feature('beam', 3, 'fallen timbers')
        for j in range(3):       # charred joists leaning out of the heap (drawn only: nothing to stand on)
            bx = xa + span * (0.25 + 0.25 * j) + self.h01(j) - 0.5; by = yf + 1.0 + 1.5 * self.h01(j + 4); tx = bx + (1.5 if left else -1.5) * (self.h01(j + 9) - 0.2); ty = min(yb - 0.3, by + 3.4); tz = 1.9 + 0.9 * self.h01(j + 2); w = 0.11
            pts = [(bx - w, by, 0.4), (bx + w, by, 0.4), (tx + w, ty, tz), (tx - w, ty, tz)]; ln = math.sqrt((tx - bx) ** 2 + (ty - by) ** 2 + (tz - 0.4) ** 2)
            for nrm in (Vector((0, -1, 1)), Vector((0, 1, -1))): self.F(pts, self.uv('D_beam', 0.0, ln, uoff=j * 3.0), 'D_beam', 'beam', nrm)
        ins = ag_budget.asset('shadow_box')['inset_m']
        self.ruin_shadow = (((t1[0] + ins, t1[2] + ins, 0.0), (t1[1] - ins, t1[3] - ins, 0.45 - ins)), sorted(self.ruin_tall, key=lambda b: -(b[1][2]))[:4])
        self.top_z = max(self.top_z, max((p[2] for c, _, _ in m.faces for p, _ in c), default=0.0))
        self.m.cols = [c['box'] for c in self.col]
        self.raw_tris = m.tris(); m.fit(self.budget, keep={}); self.form_marks()

    def door_leaves(self):
        """each opening door's leaf as its own little mesh: [(name, hinge (the node's origin), faces)] - a card seen from
        both sides, hung on its left post, closed"""
        out = []
        for i, d in enumerate(self.doors):
            run = d['run']; uv = self.uv(d['card'])
            p = lambda s, z: run.P(d['s0'] + s, d['inn'], d['fl'] + z) - d['hinge']
            front = [p(0, 0), p(d['w'], 0), p(d['w'], d['h']), p(0, d['h'])]
            out.append(('door_%d' % i, d['hinge'], [(front, uv), ([front[1], front[0], front[3], front[2]], [uv[1], uv[0], uv[3], uv[2]])], run))
        return out
