"""Primitive shapes for the story props (plain Python on meshkit.M; game coords). Every shape takes a swatch: a pixel
box of the props atlas its UVs stay inside (a solid colour with a little grain and baked edge darkening)."""
import math

SW = 64                          # swatch size in the props atlas (512 = 8 x 8 swatches)


def sw_box(sw):
    """sw = (col, row) of a 64 px swatch, or an (x0, y0, x1, y1) pixel box."""
    if len(sw) == 4:
        return sw
    c, r = sw
    return (c * SW, r * SW, (c + 1) * SW, (r + 1) * SW)


def uvb(sw, u, v):
    x0, y0, x1, y1 = sw_box(sw)
    return x0 + 3 + u * (x1 - x0 - 6), y0 + 3 + v * (y1 - y0 - 6)


def _norm(v):
    L = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / L for c in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _basis(axis):
    a = _norm(axis)
    ref = (0, 1, 0) if abs(a[1]) < 0.9 else (1, 0, 0)
    u = _norm(_cross(ref, a))
    w = _cross(a, u)
    return a, u, w


def lathe(m, p0, axis, prof, segs, sw, w=None, cap0=False, cap1=False):
    """Revolve prof [(radius, distance along axis)] round the axis from p0. Faces point out."""
    a, u, v = _basis(axis)
    w = w or {}
    rows = []
    for r, d in prof:
        row = []
        for j in range(segs):
            t = 2 * math.pi * j / segs
            c, s = math.cos(t), math.sin(t)
            row.append(m.vert(tuple(p0[i] + a[i] * d + (u[i] * c + v[i] * s) * r for i in range(3)), w))
        rows.append(row)
    n = len(prof)
    for k in range(n - 1):
        for j in range(segs):
            j1 = (j + 1) % segs
            q = [rows[k][j], rows[k][j1], rows[k + 1][j1], rows[k + 1][j]]
            m.quad(q, [uvb(sw, j / segs, k / (n - 1)), uvb(sw, (j + 1) / segs, k / (n - 1)), uvb(sw, (j + 1) / segs, (k + 1) / (n - 1)),
                       uvb(sw, j / segs, (k + 1) / (n - 1))])
    for capk, flip in ((0, cap0), (n - 1, cap1)):
        if (capk == 0 and not cap0) or (capk == n - 1 and not cap1):
            continue
        cpt = m.vert(tuple(p0[i] + a[i] * prof[capk][1] for i in range(3)), w)
        for j in range(segs):
            j1 = (j + 1) % segs
            tri = [cpt, rows[capk][j1], rows[capk][j]] if capk == 0 else [cpt, rows[capk][j], rows[capk][j1]]
            m.tri(tri, [uvb(sw, 0.5, 0.5)] * 3)
    return rows


def cyl(m, p0, p1, r0, r1, segs, sw, caps=True, w=None):
    ax = tuple(p1[i] - p0[i] for i in range(3))
    L = math.sqrt(sum(c * c for c in ax))
    return lathe(m, p0, ax, [(r0, 0.0), (r1, L)], segs, sw, w, cap0=caps, cap1=caps)


def sphere(m, c, r, segs, rings, sw, w=None, squash=(1, 1, 1)):
    prof = []
    for k in range(rings + 1):
        t = math.pi * k / rings
        prof.append((max(1e-4, math.sin(t) * r), -math.cos(t) * r))
    rows = lathe(m, c, (0, 1, 0), prof, segs, sw, w)
    if squash != (1, 1, 1):
        for row in rows:
            for i in row:
                p = m.v[i]
                m.v[i] = (c[0] + (p[0] - c[0]) * squash[0], c[1] + (p[1] - c[1]) * squash[1], c[2] + (p[2] - c[2]) * squash[2])
    return rows


def torus(m, c, axis, R, r, segs, tsegs, sw, w=None):
    a, u, v = _basis(axis)
    w = w or {}
    rows = []
    for j in range(segs):
        t = 2 * math.pi * j / segs
        ctr = tuple(c[i] + (u[i] * math.cos(t) + v[i] * math.sin(t)) * R for i in range(3))
        out = tuple(u[i] * math.cos(t) + v[i] * math.sin(t) for i in range(3))
        row = []
        for k in range(tsegs):
            s = 2 * math.pi * k / tsegs
            row.append(m.vert(tuple(ctr[i] + (out[i] * math.cos(s) + a[i] * math.sin(s)) * r for i in range(3)), w))
        rows.append(row)
    for j in range(segs):
        j1 = (j + 1) % segs
        for k in range(tsegs):
            k1 = (k + 1) % tsegs
            m.quad([rows[j][k], rows[j1][k], rows[j1][k1], rows[j][k1]],
                   [uvb(sw, j / segs, k / tsegs), uvb(sw, (j + 1) / segs, k / tsegs), uvb(sw, (j + 1) / segs, (k + 1) / tsegs), uvb(sw, j / segs, (k + 1) / tsegs)])


def rot(yaw=0.0, pitch=0.0, roll=0.0):
    """3x3 rotation (degrees): roll about z, then pitch about x, then yaw about y."""
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    Rz = ((cr, -sr, 0), (sr, cr, 0), (0, 0, 1))
    Rx = ((1, 0, 0), (0, cp, -sp), (0, sp, cp))
    Ry = ((cy, 0, sy), (0, 1, 0), (-sy, 0, cy))
    def mul(A, B):
        return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mul(Ry, mul(Rx, Rz))


def box(m, c, size, sw, R=None, w=None, faces_uv=None):
    """faces_uv: optional dict face -> swatch ('+z', '-z', '+x', '-x', '+y', '-y') for a decal face."""
    a, b, d = size[0] / 2, size[1] / 2, size[2] / 2
    R = R or ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    w = w or {}
    def T(p):
        return tuple(c[i] + R[i][0] * p[0] + R[i][1] * p[1] + R[i][2] * p[2] for i in range(3))
    P = [T(p) for p in ((-a, -b, -d), (a, -b, -d), (a, b, -d), (-a, b, -d), (-a, -b, d), (a, -b, d), (a, b, d), (-a, b, d))]
    I = [m.vert(p, w) for p in P]
    faces = {'-z': (0, 3, 2, 1), '+z': (4, 5, 6, 7), '-x': (0, 4, 7, 3), '+x': (1, 2, 6, 5), '+y': (3, 7, 6, 2), '-y': (0, 1, 5, 4)}
    for f, q in faces.items():
        s = (faces_uv or {}).get(f, sw)
        uv = {'-z': [(1, 1), (1, 0), (0, 0), (0, 1)], '+z': [(0, 1), (1, 1), (1, 0), (0, 0)], '-x': [(0, 1), (1, 1), (1, 0), (0, 0)],
              '+x': [(1, 1), (1, 0), (0, 0), (0, 1)], '+y': [(0, 1), (0, 0), (1, 0), (1, 1)], '-y': [(0, 0), (1, 0), (1, 1), (0, 1)]}[f]
        m.quad([I[i] for i in q], [uvb(s, uu, vv) for uu, vv in uv])


def plate(m, pts, sw, w=None, uv01=None):
    """A flat fan polygon (convex), one face (pair it with a cull-off material or give the back as a second plate)."""
    w = w or {}
    idx = [m.vert(p, w) for p in pts]
    uvs = uv01 or [(0.5, 0.5)] * len(pts)
    for i in range(1, len(pts) - 1):
        m.tri([idx[0], idx[i], idx[i + 1]], [uvb(sw, *uvs[0]), uvb(sw, *uvs[i]), uvb(sw, *uvs[i + 1])])
    return idx
