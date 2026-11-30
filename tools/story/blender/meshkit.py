"""Mesh building blocks for the story-art builders (plain Python; game coordinates: x left, y up, z forward).
M collects vertices (with bone weights), triangles and per-corner UVs in PIXELS of an atlas of size `px`."""
import math


class M:
    def __init__(self, px=512):
        self.v, self.w, self.f, self.uv, self.px = [], [], [], [], px

    def vert(self, p, w):
        self.v.append(tuple(float(c) for c in p)); self.w.append(dict(w)); return len(self.v) - 1

    def tri(self, idx, uvs):
        self.f.append(tuple(idx)); self.uv.append([(u / self.px, v / self.px) for u, v in uvs])

    def quad(self, q, uvs):
        self.tri(q[:3], uvs[:3]); self.tri([q[0], q[2], q[3]], [uvs[0], uvs[2], uvs[3]])

    def n_tris(self):
        return len(self.f)


def ring_frame(rings, i):
    """rings: list of (z, yc, rx, ry). Centre, up vector, tangent (game coords) of ring i."""
    z, y = rings[i][0], rings[i][1]
    a, b = rings[max(i - 1, 0)], rings[min(i + 1, len(rings) - 1)]
    tz, ty = b[0] - a[0], b[1] - a[1]
    n = math.hypot(tz, ty); tz, ty = tz / n, ty / n
    return (0.0, y, z), (0.0, tz, -ty), (0.0, ty, tz)


def ring_point(rings, i, a, squash=None):
    """a: 0 = top, 0.25 = left (+x), 0.5 = bottom. squash(a) -> radius factor (flat bellies, keels)."""
    c, up, _ = ring_frame(rings, i)
    rx, ry = rings[i][2], rings[i][3]
    k = squash(a) if squash else 1.0
    ca, sa = math.cos(2 * math.pi * a), math.sin(2 * math.pi * a)
    return (c[0] + rx * sa * k, c[1] + up[1] * ry * ca * k, c[2] + up[2] * ry * ca * k)


def path_s(points):
    d = [0.0]
    for i in range(1, len(points)):
        d.append(d[-1] + math.dist(points[i], points[i - 1]))
    return [x / d[-1] for x in d], d[-1]


def loft(m, rings, sides, start_pt, end_pt, uv_of, weight_of, squash=None):
    """A closed tube: start point (z, y) -> rings -> end point. uv_of(s, a) -> pixel; weight_of(p) -> {bone: w}.
    Returns the ring vertex rows."""
    pts = [start_pt] + [(r[0], r[1]) for r in rings] + [end_pt]
    S, _ = path_s(pts)
    rows = []
    for i in range(len(rings)):
        row = []
        for k in range(sides):
            p = ring_point(rings, i, k / sides, squash)
            row.append(m.vert(p, weight_of(p)))
        rows.append(row)
    for j in range(len(rings) - 1):
        s0, s1 = S[j + 1], S[j + 2]
        for k in range(sides):
            k1 = (k + 1) % sides
            a0, a1 = k / sides, (k + 1) / sides
            m.quad([rows[j][k], rows[j + 1][k], rows[j + 1][k1], rows[j][k1]],
                   [uv_of(s0, a0), uv_of(s1, a0), uv_of(s1, a1), uv_of(s0, a1)])
    sp = (0.0, start_pt[1], start_pt[0]); ep = (0.0, end_pt[1], end_pt[0])
    ts = m.vert(sp, weight_of(sp)); te = m.vert(ep, weight_of(ep))
    for k in range(sides):
        k1 = (k + 1) % sides
        a0, a1, am = k / sides, (k + 1) / sides, (k + 0.5) / sides
        m.tri([ts, rows[0][k1], rows[0][k]], [uv_of(0.0, am), uv_of(S[1], a1), uv_of(S[1], a0)])
        m.tri([te, rows[-1][k], rows[-1][k1]], [uv_of(1.0, am), uv_of(S[-2], a0), uv_of(S[-2], a1)])
    return rows


def hat_weights(z, centres):
    """Linear blend between bones placed along z: centres = [(z, bone), ...] sorted by z."""
    if z <= centres[0][0]:
        return {centres[0][1]: 1.0}
    if z >= centres[-1][0]:
        return {centres[-1][1]: 1.0}
    for (z0, b0), (z1, b1) in zip(centres, centres[1:]):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            return {b0: 1 - t, b1: t} if b0 != b1 else {b0: 1.0}


def plate(m, pts, uvs, w, two_layer=0.0, normal=(1, 0, 0)):
    """A flat polygon (convex fan from pts[0]); two_layer > 0 makes it a closed slab of that half thickness at the
    root (pts[0], pts[-1] side) thinning to 0 at the far points (used for the dorsal fin)."""
    idx = [m.vert(p, w) for p in pts]
    for i in range(1, len(pts) - 1):
        m.tri([idx[0], idx[i], idx[i + 1]], [uvs[0], uvs[i], uvs[i + 1]])
    return idx
