"""assetgen's own 3D vector (2 Dec 2026): what the tool used of Blender's mathutils.Vector, in plain Python, so the tool
runs with no Blender. Same calls: Vector((x, y, z)), + - * /, dot, cross, length, normalized(), normalize(), lerp, .x .y
.z, indexing. Blender keeps 32-bit numbers and this keeps 64-bit ones, so results differ from Blender's in about the
7th figure (ag_compare.py measures it on whole models).
track_z(n): the rotation Blender's n.to_track_quat('Z', 'Y') gives, as a function that turns a vector; the baked corner
shade spreads its rays with it, so the rays are the ones the Blender tool cast."""
import math


class Vector:
    __slots__ = ('x', 'y', 'z')

    def __init__(self, v=(0.0, 0.0, 0.0)):
        if len(v) == 2:
            self.x, self.y = float(v[0]), float(v[1]); self.z = 0.0
        else:
            self.x, self.y, self.z = float(v[0]), float(v[1]), float(v[2])

    def __len__(self): return 3
    def __iter__(self): yield self.x; yield self.y; yield self.z
    def __getitem__(self, i): return (self.x, self.y, self.z)[i]
    def __repr__(self): return 'Vector((%.6g, %.6g, %.6g))' % (self.x, self.y, self.z)
    def __add__(self, o): return Vector((self.x + o[0], self.y + o[1], self.z + o[2]))
    __radd__ = __add__
    def __sub__(self, o): return Vector((self.x - o[0], self.y - o[1], self.z - o[2]))
    def __rsub__(self, o): return Vector((o[0] - self.x, o[1] - self.y, o[2] - self.z))
    def __neg__(self): return Vector((-self.x, -self.y, -self.z))
    def __mul__(self, s): return Vector((self.x * s, self.y * s, self.z * s))
    __rmul__ = __mul__
    def __truediv__(self, s): return Vector((self.x / s, self.y / s, self.z / s))
    def __eq__(self, o): return tuple(self) == tuple(o)
    def __hash__(self): return hash((self.x, self.y, self.z))
    def dot(self, o): return self.x * o[0] + self.y * o[1] + self.z * o[2]
    def cross(self, o): return Vector((self.y * o[2] - self.z * o[1], self.z * o[0] - self.x * o[2], self.x * o[1] - self.y * o[0]))
    def lerp(self, o, t): return Vector((self.x + (o[0] - self.x) * t, self.y + (o[1] - self.y) * t, self.z + (o[2] - self.z) * t))
    def copy(self): return Vector((self.x, self.y, self.z))

    @property
    def length(self): return math.sqrt(self.x * self.x + self.y * self.y + self.z * self.z)

    def normalized(self):
        d = self.x * self.x + self.y * self.y + self.z * self.z
        if d <= 1e-35: return Vector()
        d = math.sqrt(d); return Vector((self.x / d, self.y / d, self.z / d))

    def normalize(self):
        d = self.x * self.x + self.y * self.y + self.z * self.z
        if d <= 1e-35: self.x = self.y = self.z = 0.0; return
        d = math.sqrt(d); self.x /= d; self.y /= d; self.z /= d


UP = Vector((0, 0, 1))


def _qmul(a, b):
    return (a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3], a[0] * b[1] + a[1] * b[0] + a[2] * b[3] - a[3] * b[2],
            a[0] * b[2] + a[2] * b[0] + a[3] * b[1] - a[1] * b[3], a[0] * b[3] + a[3] * b[0] + a[1] * b[2] - a[2] * b[1])


def _qrot(q, v):
    w, x, y, z = q
    return (v[0] * (1 - 2 * (y * y + z * z)) + v[1] * 2 * (x * y - w * z) + v[2] * 2 * (x * z + w * y),
            v[0] * 2 * (x * y + w * z) + v[1] * (1 - 2 * (x * x + z * z)) + v[2] * 2 * (y * z - w * x),
            v[0] * 2 * (x * z - w * y) + v[1] * 2 * (y * z + w * x) + v[2] * (1 - 2 * (x * x + y * y)))


def track_quat_z(n):
    """Blender's Vector.to_track_quat('Z', 'Y') (its vec_to_quat with the vector turned round, track axis z, up axis y).
    For a level face (the vector straight up or down within 1e-4) Blender's 32-bit sums land on fixed turns, which are
    copied here: down = a half turn about y; up = no turn when the vector's x is a negative zero (or negative), else a
    half turn about z. (The sign of a zero x comes from the face's corner order, and numpy keeps it as Blender does.)"""
    tx, ty, tz = float(n[0]), float(n[1]), float(n[2])
    ln = math.sqrt(tx * tx + ty * ty + tz * tz)
    if ln == 0.0: return (1.0, 0.0, 0.0, 0.0)
    if abs(tx) + abs(ty) < 1e-4:
        if tz < 0: return (0.0, 0.0, -1.0, 0.0)
        return (1.0, 0.0, 0.0, 0.0) if math.copysign(1.0, tx) < 0 else (0.0, 0.0, 0.0, 1.0)
    nx, ny = -ty, tx
    co = max(-1.0, min(1.0, tz / ln)); d = math.sqrt(nx * nx + ny * ny); nx /= d; ny /= d
    a = math.acos(co) / 2; s = math.sin(a); q = (math.cos(a), nx * s, ny * s, 0.0)
    m2 = _qrot(q, (0.0, 0.0, 1.0))   # (the turned z axis; Blender's roll for track z, up y: -0.5 * atan2(-x, -y) of it)
    ang = -0.5 * math.atan2(-m2[0], -m2[1])
    c2 = math.cos(ang); s2 = math.sin(ang) / ln
    return _qmul((c2, tx * s2, ty * s2, tz * s2), q)


def track_z(n):
    q = track_quat_z(n)
    return lambda v: _qrot(q, v)
