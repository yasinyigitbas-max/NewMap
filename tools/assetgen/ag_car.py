"""assetgen cars: the builder (Blender). A spec {"kind": "car", "car": "<id in ag_carshape.CARS>", "paint": "#rrggbb"}
through ag_run.py, like the buildings. The page must be painted first (python3 tools/assetgen/ag_carpaint.py).

ONE mesh, ONE material (the car's page), so one draw call:
  body    lofted from ag_carshape's sections (quads; the ends capped by fans), each face mapped onto the painted view
          that sees it best (side, top, front, rear; the underside and the wheel wells on a dark swatch)
  wheels  14-sided: the tread, rounded shoulders, the face (the rim's disc, dished in) and the inner face. They stay in
          the same mesh: TEXCOORD_1.x carries the wheel's number (1 front left, 2 front right, 3 rear left, 4 rear right),
          and car_q.gdshader turns those vertices about their hub (spin) and the front ones about the upright (steer):
          no bones, no extra draw call. The hubs are in the report (glTF frame: x right, y up, +z forward).
  mirrors, roof rails (when the car has them)
Vertex colour: rgb = the body colour (the page's alpha says where it goes), alpha = ambient occlusion.
Checks (check()): budget (2000), atlas, faces, size (length, width, height within 1.5 % of the car's published ones),
wheels (on the ground, inside their arches, not out past the body), clearance, collision.
Cannot see: how it LOOKS (the renders), whether a seam between two painted views shows, the likeness itself."""
import json, math, os
from mathutils import Vector
import ag_mesh, ag_carshape as CS

CAR_BUDGET = 2000
NSEG = 14


def texset(spec):
    cid = spec['car']; base = os.path.join(ag_mesh.ROOT, 'assets/cars_q', cid)
    ag_mesh.ATLASES['car_' + cid] = (base + '_layout.json', base)
    return base


class Car:
    def __init__(self, spec):
        self.S = spec; cid = spec['car']; texset(spec)
        self.sh = CS.Shape(cid); self.c = self.sh.c
        self.m = ag_mesh.Mesh('car_' + cid); self.m.ao_alpha = True
        self.m.OCCLUDERS = {'body', 'wheel1', 'wheel2', 'wheel3', 'wheel4', 'mirror'}
        self.lay = json.load(open(ag_mesh.ATLASES['car_' + cid][0]))
        self.L = self.c['L']

    def budget(self):
        return self.S.get('budget', CAR_BUDGET)

    # ------------------------------------------------------------------ the painted views
    def uv(self, view, a, b):
        """a, b in metres on the view (side: s, z; top: s, x; front / rear: x, z) -> the page's uv (v from the top)"""
        L = self.lay; k = L['k']; x0, y0 = L['views'][view]; P = L['page']; H, W = L['H'], L['W']
        if view == 'side': px, py = x0 + a * k, y0 + (H - b) * k
        elif view == 'top': px, py = x0 + a * k, y0 + (W / 2 - b) * k
        else: px, py = x0 + (a + W / 2) * k, y0 + (H - b) * k
        u0, v0, u1, v1 = self.m.R['V_' + view]['uv']
        return (min(max(px / P, u0), u1), min(max(py / P, v0), v1))

    def face_uv(self, pts, role):
        """the view a face is painted on, and its corners' uvs"""
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if len(pts) > 3 and n.length < 1e-9: n = (pts[2] - pts[0]).cross(pts[3] - pts[0])
        n = n.normalized() if n.length > 1e-12 else Vector((0, 0, 1))
        if role in ('under', 'well'):
            return 'C_under', None
        s_ = sum(p.y for p in pts) / len(pts) + self.L / 2
        glass_top = role == 'top' and self.sh.greenhouse(s_)   # (the screen, the roof and the rear glass: always the top view)
        if role == 'cap' or (not glass_top and abs(n.y) > (0.6 if role == 'top' else 0.7)):
            view = 'front' if n.y < 0 else 'rear'
            return 'V_' + view, [self.uv(view, p.x, p.z) for p in pts]
        if role == 'top':
            return 'V_top', [self.uv('top', p.y + self.L / 2, p.x) for p in pts]
        return 'V_side', [self.uv('side', p.y + self.L / 2, p.z) for p in pts]

    def put(self, pts, role, part='body'):
        pts = [Vector(p) for p in pts]
        reg, uvs = self.face_uv(pts, role)
        if uvs is None:
            c = tuple(self.m.R[reg]['uv_center']); uvs = [c] * len(pts)
        self.m.add(pts, uvs, reg, part)

    # ------------------------------------------------------------------ the body
    def body(self):
        sh = self.sh; L = self.L; m = self.m
        m.feature('body', 0)
        rings = [(s, sh.section(s)) for s in sh.stations]
        P = lambda s, y, z, sg: Vector((sg * y, s - L / 2, z))
        for (s0, r0), (s1, r1) in zip(rings, rings[1:]):
            for j in range(len(r0) - 1):
                role = CS.Shape.SEG_ROLE[j]
                for sg in (1, -1):
                    A, B, C, D = P(s0, *r0[j], sg), P(s0, *r0[j + 1], sg), P(s1, *r1[j + 1], sg), P(s1, *r1[j], sg)
                    self.put([A, D, C, B] if sg > 0 else [A, B, C, D], role)
        # the ends: fans of triangles from the middle of each end's section (front faces -y, rear +y)
        for s, r, out in ((rings[0][0], rings[0][1], -1), (rings[-1][0], rings[-1][1], 1)):
            ring = [P(s, y, z, 1) for y, z in r] + [P(s, y, z, -1) for y, z in r[-2:0:-1]]
            cen = sum(ring, Vector()) / len(ring)
            for a, b in zip(ring, ring[1:] + ring[:1]):
                if (a - b).length < 1e-5: continue
                tri = [cen, a, b]
                if ((tri[1] - tri[0]).cross(tri[2] - tri[0])).y * out < 0: tri = [cen, b, a]
                self.put(tri, 'cap')
        # the collision: the body to the belt, the cabin above it
        W = self.c['W'] / 2; bot = min(sh.bot(s) for s in sh.stations)
        m.collide((-W, -L / 2, bot), (W, L / 2, max(sh.belt(s) for s in sh.stations)))
        g0, g1 = self.c['ws'][0], self.c['rw'][1]; ew = max(sh.Ew(s) for s in sh.stations if g0 <= s <= g1)
        m.collide((-ew, g0 - L / 2, max(sh.belt(s) for s in sh.stations) - 0.05), (ew, g1 - L / 2, self.c['H']))

    # ------------------------------------------------------------------ wheels
    def wheel(self, wid, s, x, r):
        m = self.m; L = self.L; tw = self.c['tyre_w']; sg = 1 if x > 0 else -1
        m.feature('wheel', 0)
        part = 'wheel%d' % wid
        xo, xi = x + sg * tw / 2, x - sg * tw / 2; cy = s - L / 2
        ring = lambda xx, rr: [Vector((xx, cy + rr * math.cos(2 * math.pi * i / NSEG - math.pi / 2), r + rr * math.sin(2 * math.pi * i / NSEG - math.pi / 2))) for i in range(NSEG)]
        A, B, C, D = ring(xi, r * 0.93), ring(xi + sg * 0.025, r), ring(xo - sg * 0.025, r), ring(xo, r * 0.93)
        tr = self.m.R['V_tread']['uv']; tu0, tv0, tu1, tv1 = tr
        def band(R0, R1, va, vb):
            for i in range(NSEG):
                j = (i + 1) % NSEG; ua, ub = tu0 + (tu1 - tu0) * i / NSEG, tu0 + (tu1 - tu0) * (i + 1) / NSEG
                q = [R0[i], R0[j], R1[j], R1[i]]; uvs = [(ua, va), (ub, va), (ub, vb), (ua, vb)]
                n = (q[1] - q[0]).cross(q[3] - q[0]); out = (q[0] + q[2]) / 2 - Vector((((q[0] + q[2]) / 2).x, cy, r))
                if n.dot(out) < 0: q = q[::-1]; uvs = uvs[::-1]
                m.add(q, uvs, 'V_tread', part)
        vm = lambda f: tv0 + (tv1 - tv0) * f
        band(A, B, vm(0.0), vm(0.2)); band(B, C, vm(0.2), vm(0.8)); band(C, D, vm(0.8), vm(1.0))
        # the face: the rim's disc (dished in 3.5 cm) and the inner face (dark)
        x0, y0, n = self.lay['views']['rim']; Pg = self.lay['page']
        duv = lambda f, i: ((x0 + n / 2 + n / 2 * 0.97 * f * math.cos((-2 * math.pi * i / NSEG + math.pi / 2) * sg)) / Pg, (y0 + n / 2 - n / 2 * 0.97 * f * math.sin((-2 * math.pi * i / NSEG + math.pi / 2) * sg)) / Pg)
        cen = Vector((xo - sg * 0.035, cy, r)); cuv = ((x0 + n / 2) / Pg, (y0 + n / 2) / Pg)
        for i in range(NSEG):
            j = (i + 1) % NSEG; tri = [cen, D[i], D[j]]; uvs = [cuv, duv(0.93, i), duv(0.93, j)]
            if ((tri[1] - tri[0]).cross(tri[2] - tri[0])).x * sg < 0: tri = [cen, D[j], D[i]]; uvs = [cuv, duv(0.93, j), duv(0.93, i)]
            m.add(tri, uvs, 'V_rim', part)
        ci = Vector((xi, cy, r)); u = tuple(self.m.R['C_under']['uv_center'])
        for i in range(NSEG):
            j = (i + 1) % NSEG; tri = [ci, A[i], A[j]]
            if ((tri[1] - tri[0]).cross(tri[2] - tri[0])).x * sg > 0: tri = [ci, A[j], A[i]]
            m.add(tri, [u] * 3, 'C_under', part)

    # ------------------------------------------------------------------ the small things
    def mirrors(self):
        """on the door's top corner by the A pillar: a black arm out from the belt, the housing in body colour on it,
        its glass facing back"""
        sh = self.sh; L = self.L; m = self.m
        s = self.c['ws'][0] + (0.3 if self.c['style'] != 'fulmine' else 0.38); zb = sh.belt(s)
        xb = sh.W(s) * 0.965
        m.feature('mirror', 1)
        for sg in (1, -1):
            y = s - L / 2 + 0.03
            m.obox((sg * (xb + 0.02), y), (sg, 0, 0), (0, -1, 0), 0.1, 0.05, zb - 0.02, zb + 0.05, 'C_black', 'front back top right', part='mirror')
            c = (sg * (xb + 0.15), y)
            m.obox(c, (sg, 0, 0), (0, -1, 0), 0.17, 0.08, zb + 0.03, zb + 0.13, 'C_paint', 'front top bottom right left', part='mirror')
            m.obox(c, (sg, 0, 0), (0, -1, 0), 0.17, 0.08, zb + 0.03, zb + 0.13, 'C_piano', 'back', part='mirror')

    def rails(self):
        a, b = self.c['rails']; sh = self.sh; L = self.L; m = self.m
        m.feature('rails', 2)
        for sg in (1, -1):
            s0, s1 = a, b; x = sg * sh.Ew((a + b) / 2) * 0.8
            z = lambda s: sh.top(s) - sh.crown(s) * 0.55
            for (sa, sb) in ((s0, s1),):
                zz = max(z(sa), z(sb))
                m.obox((x, (sa + sb) / 2 - L / 2), (0, 1, 0), (sg, 0, 0), sb - sa, 0.035, zz, zz + 0.05, 'C_black', 'front back top left right', part='rails')

    def build(self):
        self.body()
        for wid, s, x, r in self.sh.wheels: self.wheel(wid, s, x, r)
        self.mirrors()
        if self.c.get('rails'): self.rails()
        self.m.fit(self.budget())

    def hubs(self):
        return {str(wid): [x, r, -(s - self.L / 2)] for wid, s, x, r in self.sh.wheels}


def check(h, spec):
    m = h.m; out = []; cap = h.budget(); t = m.tris(); c = h.c
    out.append(('q', 'budget', t <= cap, '%d tris (cap %d)%s' % (t, cap, '; dropped: ' + ', '.join('%s (p%d, %d)' % d for d in m.dropped) if m.dropped else '')))
    bad = []
    for corners, reg, part in m.faces:
        r = m.R[reg]
        for _, (u, v) in corners:
            ok = (abs(u - r['uv_center'][0]) < 1e-6 and abs(v - r['uv_center'][1]) < 1e-6) if r['kind'] == 'swatch' else \
                 (r['uv'][0] - 1e-5 <= u <= r['uv'][2] + 1e-5 and r['uv'][1] - 1e-5 <= v <= r['uv'][3] + 1e-5)
            if not ok: bad.append((reg, part)); break
    out.append(('q', 'atlas', not bad, 'all faces inside their regions' if not bad else '%d faces leave their region, e.g. %s' % (len(bad), bad[:3])))
    degen = low = 0
    for corners, reg, part in m.faces:
        p = [q for q, _ in corners]
        if sum(((p[i] - p[0]).cross(p[i + 1] - p[0])).length / 2 for i in range(1, len(p) - 1)) < 1e-7: degen += 1
        if min(q.z for q in p) < -1e-3: low += 1
    out.append(('q', 'faces', degen == 0 and low == 0, '%d degenerate, %d under the ground' % (degen, low)))
    body = [q for corners, reg, part in m.faces if part == 'body' for q, _ in corners]
    L_ = max(q.y for q in body) - min(q.y for q in body); W_ = max(q.x for q in body) - min(q.x for q in body); H_ = max(q.z for q in body)
    dev = max(abs(L_ / c['L'] - 1), abs(W_ / c['W'] - 1), abs(H_ / c['H'] - 1))
    out.append(('q', 'size', dev <= 0.015, 'L %.3f W %.3f H %.3f m (published %.3f %.3f %.3f; worst %.1f %%)' % (L_, W_, H_, c['L'], c['W'], c['H'], dev * 100)))
    msg = []; ok = True
    for wid, s, x, r in h.sh.wheels:
        wz = min(q.z for corners, reg, part in m.faces if part == 'wheel%d' % wid for q, _ in corners)
        ox = max(abs(q.x) for corners, reg, part in m.faces if part == 'wheel%d' % wid for q, _ in corners)
        a = h.sh.arch(s); gap = a - 2 * r if a else -1
        bw = h.sh.W(s)
        good = abs(wz) < 0.02 and gap > 0.02 and ox <= bw + 0.04
        ok &= good; msg.append('%d: ground %.3f, arch gap %.3f, out %.3f/%.3f' % (wid, wz, gap, ox, bw))
    out.append(('q', 'wheels', ok, '; '.join(msg)))
    clr = min(h.sh.bot(s) for s in h.sh.stations if 0.5 < s < c['L'] - 0.5)
    out.append(('q', 'clearance', clr >= 0.1, 'lowest underbody between the axles %.3f m' % clr))
    cb = m.cols; vol = all((b[1][i] - b[0][i]) > 1e-3 for b in cb for i in range(3))
    out.append(('q', 'collision', 0 < len(cb) <= 6 and vol, '%d boxes' % len(cb)))
    return out
