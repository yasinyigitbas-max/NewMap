"""The bird's shape, shared by the atlas painter (paint_bird_atlas.py, plain Python) and the Blender builder
(bird_build.py). Game coordinates: metres, x = the bird's left, y = up, z = forward (the kit's +Z front), origin on
the ground between the feet. The unit bird is pigeon-sized (0.33 m beak to tail); the scene scales it per skin.

UV layout of the 512 x 512 atlas: four 256 px tiles, tile 0 gull (top left), 1 pigeon (top right), 2 crow (bottom
left), 3 effects (bottom right: the green eye). The mesh's UVs sit in tile 0; the shader moves them to the skin's
tile. Inside a skin tile (pixels 0-256):
  loft  x 0-160   : the body / neck / head tube, x = along the tube (tail end -> beak tip), y = round the tube
                    (0 = the back, 64 = the left side, 128 = the belly, 192 = the right side, 256 = the back again)
  wing  x 164-252 : x = chord (leading edge -> trailing edge), y 4-188 = span (shoulder -> tip); both wings
  tail  x 164-252 : y 192-228, x = across, y = base -> end
  legs  x 164-252 : y 232-252
"""
import math

# Tube rings: (z, y, half width, half height), tail end first. The beak tip and the tail point close the tube.
RINGS = [
    (-0.112, 0.141, 0.012, 0.010),
    (-0.082, 0.141, 0.034, 0.030),
    (-0.042, 0.142, 0.051, 0.050),
    (0.000, 0.149, 0.056, 0.057),
    (0.038, 0.163, 0.052, 0.055),
    (0.066, 0.186, 0.040, 0.043),
    (0.079, 0.212, 0.027, 0.029),
    (0.085, 0.237, 0.028, 0.029),
    (0.097, 0.260, 0.031, 0.030),
    (0.113, 0.267, 0.024, 0.024),
    (0.126, 0.262, 0.012, 0.011),
]
TAIL_POINT = (-0.120, 0.141)
BEAK_TIP = (0.162, 0.254)
SIDES = 10              # around the tube
EYE_RING = 8            # the eye sits on this ring
EYE_A = 0.235           # round the tube (0.25 = straight out to the left)

# The left wing, spread (rest pose): leading edge and trailing edge, (x, z); y = 0.166 + 0.018 * span.
WING_LEAD = [(0.034, 0.046), (0.100, 0.054), (0.165, 0.046), (0.230, 0.022), (0.290, -0.012)]
WING_TRAIL = [(0.034, -0.048), (0.100, -0.066), (0.165, -0.072), (0.215, -0.076), (0.262, -0.064)]
WING_Y0, WING_DY = 0.166, 0.018
WRIST_X = 0.165

TAIL_BASE = [(0.030, 0.141, -0.088), (-0.030, 0.141, -0.088)]
TAIL_END = [(0.042, 0.132, -0.205), (0.0, 0.131, -0.212), (-0.042, 0.132, -0.205)]

HIP = (0.022, 0.100, 0.002)
ANKLE = (0.022, 0.012, 0.012)

# Pixel boxes inside a skin tile.
LOFT_X = (0, 160)
WING_BOX = (164, 4, 252, 188)
TAIL_BOX = (164, 192, 252, 228)
LEG_BOX = (164, 232, 252, 252)


def ring_s():
    """Normalised length along the tube for each ring, with the tail point at 0 and the beak tip at 1."""
    pts = [TAIL_POINT] + [(r[0], r[1]) for r in RINGS] + [BEAK_TIP]
    d = [0.0]
    for i in range(1, len(pts)):
        d.append(d[-1] + math.dist(pts[i], pts[i - 1]))
    return [v / d[-1] for v in d]          # len = len(RINGS) + 2


def ring_frame(i):
    """Centre, up and tangent of ring i (game coords)."""
    z, y, _, _ = RINGS[i]
    a = RINGS[max(i - 1, 0)]
    b = RINGS[min(i + 1, len(RINGS) - 1)]
    tz, ty = b[0] - a[0], b[1] - a[1]
    n = math.hypot(tz, ty)
    tz, ty = tz / n, ty / n
    up = (0.0, tz, -ty)
    return (0.0, y, z), up, (0.0, ty, tz)


def ring_point(i, a):
    """The point at round-the-tube parameter a (0 = back, 0.25 = left) on ring i, and its outward normal."""
    c, up, _ = ring_frame(i)
    rx, ry = RINGS[i][2], RINGS[i][3]
    ca, sa = math.cos(2 * math.pi * a), math.sin(2 * math.pi * a)
    p = (c[0] + rx * sa, c[1] + up[1] * ry * ca, c[2] + up[2] * ry * ca)
    nx, nu = sa / rx, ca / ry
    nrm = (nx, up[1] * nu, up[2] * nu)
    L = math.sqrt(sum(v * v for v in nrm))
    return p, tuple(v / L for v in nrm)


def eye(side=1):
    """Eye centre and outward normal; side 1 = left (+x), -1 = right."""
    a = EYE_A if side > 0 else 1.0 - EYE_A
    return ring_point(EYE_RING, a)


# The head gets more texels than the body (the eye must be sharp): s is remapped piecewise before it becomes a pixel.
S_KNOTS = None      # filled lazily: (s values, pixel x values)


def _knots():
    global S_KNOTS
    if S_KNOTS is None:
        rs = ring_s()
        s_head = rs[1 + 6]                  # ring 6: the neck, where the head's texels start
        S_KNOTS = ([0.0, s_head, 1.0], [LOFT_X[0], LOFT_X[0] + 64.0, LOFT_X[1]])
    return S_KNOTS


def s_to_px(s):
    ks, kp = _knots()
    for i in range(len(ks) - 1):
        if s <= ks[i + 1] or i == len(ks) - 2:
            t = (s - ks[i]) / (ks[i + 1] - ks[i])
            return kp[i] + t * (kp[i + 1] - kp[i])


def px_to_s(x):
    """numpy-friendly inverse of s_to_px."""
    import numpy as np
    ks, kp = _knots()
    return np.interp(x, kp, ks)


def path_length():
    pts = [TAIL_POINT] + [(r[0], r[1]) for r in RINGS] + [BEAK_TIP]
    return sum(math.dist(pts[i], pts[i - 1]) for i in range(1, len(pts)))


def loft_px(s, a):
    """Tile pixel of tube point (s along, a round)."""
    return s_to_px(s), a * 256.0
