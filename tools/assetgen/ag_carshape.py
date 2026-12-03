"""assetgen cars: the shape of a car, shared by the painter (ag_carpaint.py, plain python) and the builder (ag_car.py,
Blender). A car is described the way a designer draws it: published dimensions (length, width, height, wheelbase,
track, tyre), the side profile's lines (the top line over the bonnet, glass and boot; the bottom line; the belt line
under the side glass), the plan's half width, the width of the top (the roof's and the bonnet's edges: tumblehome),
and where the glass is (windscreen, roof, rear glass, the side window's pillars).

The body is lofted: at each station s along the car (s = 0 at the front bumper, metres), a half section of 10 points
from the bottom centre round to the top centre:
  p0 (0, bottom)            bottom centre
  pa (Wi, bottom)           the inner wall of a wheel well (pa = pb away from the wheels: the faces between drop)
  pb (Wi, zb)               zb: the bottom raised over a wheel (the arch)
  p1 (W tuck, zb)           the sill's lower edge
  p2 (W 0.985, ...)         the rocker
  p3 (W, ...)               the shoulder (the widest line)
  p4 (W 0.965, belt)        the belt line (the side glass's lower edge)
  p5 (Ew, top - crown)      the top's edge (the roof rail over the glass; the bonnet's edge in front of it)
  p6 (Ew 0.55, ...)         the crown
  p7 (0, top)               the top centre
mirrored for the other side. Every station has the same points, so the loft is quads; the ends are capped.

The cars here are LOOK-ALIKES (Yasin, 3 Dec 2026: "1 Tesla 1 Toyota and 1 Lambo look alike"): the proportions and the
design cues of the real car from its published dimensions, an invented name, no badge, logo, emblem or plate text
(vehicles/CAR_CREDITS.md's rule). Coordinates out: Blender, x across (right +), y along (front at -y), z up."""
import math

# ---------------------------------------------------------------------------------------------------- the cars
CARS = {
    # Tesla Model 3 (2024 "Highland"): 4720 L, 1850 W (no mirrors), 1441 H, 2875 wheelbase, 1584 track, 235/45 R18,
    # 140 mm clearance. A low smooth nose with no grille, slim headlights, a steeply raked screen, a glass roof, a
    # fastback glass over a short boot with a ducktail lip, C-shaped wraparound tail lights.
    'volta3': dict(
        name='Volta 3', look='Tesla Model 3 (2024)', body='fastback saloon', paint=(0.80, 0.08, 0.07),
        L=4.72, W=1.85, H=1.441, wb=2.875, fo=0.86, track=1.584, tyre=(0.682, 0.682), tyre_w=0.235, rim=0.457,
        top=[(0, 0.56), (0.06, 0.645), (0.18, 0.70), (0.45, 0.745), (0.9, 0.795), (1.3, 0.865), (1.62, 0.95), (1.85, 1.12), (2.1, 1.30), (2.4, 1.415), (2.75, 1.441), (3.1, 1.42), (3.45, 1.33), (3.8, 1.19), (4.12, 1.075), (4.25, 1.05), (4.6, 1.035), (4.68, 1.0), (4.72, 0.9)],
        bottom=[(0, 0.36), (0.06, 0.26), (0.2, 0.195), (0.55, 0.155), (4.1, 0.155), (4.45, 0.21), (4.64, 0.32), (4.72, 0.44)],
        belt=[(0, 0.62), (1.62, 0.95), (2.6, 0.975), (3.7, 1.0), (4.72, 1.0)],
        half=[(0, 0.55), (0.04, 0.70), (0.12, 0.80), (0.3, 0.87), (0.7, 0.91), (1.3, 0.925), (3.6, 0.925), (4.35, 0.905), (4.58, 0.86), (4.67, 0.78), (4.72, 0.66)],
        edge=[(0, 0.42), (0.12, 0.6), (0.4, 0.70), (1.0, 0.77), (1.62, 0.79), (2.0, 0.66), (2.5, 0.6), (3.3, 0.6), (3.9, 0.66), (4.3, 0.76), (4.6, 0.72), (4.72, 0.56)],
        crown=[(0, 0.02), (1.62, 0.05), (2.4, 0.07), (3.4, 0.07), (4.1, 0.04), (4.72, 0.02)],
        tuck=0.9, shoulder=0.6,
        ws=(1.62, 2.4), rw=(3.2, 4.2), roof_glass=True,
        dlo=dict(a=(1.92, 2.42), c=(3.98, 3.42), b=[(2.98, 2.92)], trim='black'),   # (side glass: A pillar at the belt, at the top; C; B)
        doors=[1.74, 2.96, 3.9], handle=[2.72, 3.66],
        style='volta'),
    # Toyota RAV4 (XA50, 2019-): 4600 L, 1855 W, 1685 H, 2690 wheelbase, 1600 track, 225/65 R17, 200 mm clearance.
    # Upright and square: a big hexagonal lower grille and a slim upper one, angular headlights, black cladding round
    # the arches and the sills, a near-vertical tailgate, roof rails, a rising rear belt line.
    'kaze': dict(
        name='Kaze Trek', look='Toyota RAV4 (2019-)', body='compact SUV', paint=(0.36, 0.42, 0.44),
        L=4.60, W=1.855, H=1.685, wb=2.69, fo=0.93, track=1.60, tyre=(0.726, 0.726), tyre_w=0.225, rim=0.432,
        top=[(0, 0.80), (0.06, 0.92), (0.3, 0.99), (0.8, 1.05), (1.22, 1.13), (1.5, 1.38), (1.75, 1.56), (2.0, 1.655),
             (2.5, 1.685), (3.8, 1.675), (4.28, 1.64), (4.36, 1.55), (4.5, 1.25), (4.56, 1.08), (4.6, 0.98)],
        bottom=[(0, 0.44), (0.12, 0.34), (0.45, 0.27), (0.7, 0.205), (4.0, 0.205), (4.3, 0.28), (4.6, 0.46)],
        belt=[(0, 0.80), (1.22, 1.10), (2.5, 1.12), (3.6, 1.15), (4.15, 1.22), (4.6, 1.22)],
        half=[(0, 0.64), (0.05, 0.78), (0.15, 0.86), (0.4, 0.91), (1.0, 0.9275), (3.8, 0.9275), (4.4, 0.915), (4.52, 0.88), (4.6, 0.78)],
        edge=[(0, 0.56), (0.15, 0.7), (0.4, 0.78), (1.22, 0.82), (1.6, 0.76), (2.1, 0.73), (4.2, 0.73), (4.4, 0.76), (4.6, 0.70)],
        crown=[(0, 0.02), (1.22, 0.04), (2.1, 0.05), (4.2, 0.05), (4.6, 0.02)],
        tuck=0.93, shoulder=0.62,
        ws=(1.22, 2.0), rw=(4.3, 4.56), roof_glass=False,
        dlo=dict(a=(1.5, 2.04), c=(4.18, 4.08), b=[(2.62, 2.58), (3.62, 3.6)], trim='black'),
        doors=[1.34, 2.6, 3.62], handle=[2.4, 3.42],
        cladding=True, rails=(2.15, 4.05),
        style='kaze'),
    # Lamborghini Huracan EVO: 4520 L, 1933 W, 1165 H, 2620 wheelbase, 1668/1620 track, 245/30 R20 front and
    # 305/30 R20 rear, 125 mm clearance. A low wedge: a sharp nose, Y-shaped lights, huge black intakes, a cab-forward
    # glasshouse with a long louvred engine cover, wide hips, big side intakes behind the doors, a black mesh tail.
    'fulmine': dict(
        name='Fulmine V10', look='Lamborghini Huracan (2019-)', body='mid-engine supercar', paint=(0.92, 0.70, 0.05),
        L=4.52, W=1.933, H=1.165, wb=2.62, fo=1.01, track=1.64, tyre=(0.653, 0.682), tyre_w=0.27, rim=0.508,
        top=[(0, 0.36), (0.05, 0.45), (0.25, 0.54), (0.8, 0.68), (1.32, 0.80), (1.65, 0.98), (2.0, 1.135), (2.3, 1.165), (2.55, 1.15), (2.8, 1.10), (3.4, 1.03), (4.15, 0.99), (4.42, 0.975), (4.48, 0.93), (4.52, 0.84)],
        bottom=[(0, 0.22), (0.05, 0.15), (0.2, 0.125), (4.2, 0.125), (4.4, 0.2), (4.52, 0.32)],
        belt=[(0, 0.40), (1.32, 0.78), (2.2, 0.83), (2.9, 0.92), (3.4, 0.96), (4.52, 0.96)],
        half=[(0, 0.52), (0.05, 0.74), (0.15, 0.86), (0.4, 0.92), (1.1, 0.95), (2.0, 0.93), (2.9, 0.95), (3.4, 0.9665), (4.2, 0.96), (4.42, 0.94), (4.52, 0.86)],
        edge=[(0, 0.42), (0.15, 0.6), (0.5, 0.70), (1.32, 0.72), (1.7, 0.6), (2.2, 0.54), (2.6, 0.55), (3.0, 0.68), (3.6, 0.74), (4.4, 0.78), (4.52, 0.72)],
        crown=[(0, 0.015), (1.32, 0.035), (2.2, 0.05), (2.8, 0.04), (4.52, 0.02)],
        tuck=0.92, shoulder=0.55,
        ws=(1.32, 2.18), rw=(2.62, 4.3), roof_glass=False, louvres=True,
        dlo=dict(a=(1.6, 2.2), c=(2.95, 2.55), b=[], trim='black'),
        doors=[1.5, 2.88], handle=[],
        side_intake=(2.95, 3.55), style='fulmine'),
}


def lerp_poly(P, s):
    """the polyline P [(s, v)] at s (held at its ends)"""
    if s <= P[0][0]: return P[0][1]
    for (s0, v0), (s1, v1) in zip(P, P[1:]):
        if s <= s1:
            t = (s - s0) / (s1 - s0) if s1 > s0 else 0.0
            t = t * t * (3 - 2 * t) * 0.35 + t * 0.65   # (a little easing: the lines are drawn, not ruled)
            return v0 + (v1 - v0) * t
    return P[-1][1]


class Shape:
    def __init__(self, cid):
        self.id = cid; self.c = c = CARS[cid]; self.L = c['L']
        f = lambda k: (lambda s: lerp_poly(c[k], s))
        self.top, self.bot, self.belt0, self.W, self.Ew, self.crown = f('top'), f('bottom'), f('belt'), f('half'), f('edge'), f('crown')
        ra, rr = c['tyre'][0] / 2, c['tyre'][1] / 2
        self.wheels = [  # (id, s, x, radius): 1 front left, 2 front right, 3 rear left, 4 rear right
            (1, c['fo'], -c['track'] / 2, ra), (2, c['fo'], c['track'] / 2, ra),
            (3, c['fo'] + c['wb'], -c['track'] / 2, rr), (4, c['fo'] + c['wb'], c['track'] / 2, rr)]
        self.stations = self._stations()

    def arch(self, s):
        """the arch's height at s (None away from the wheels): the tyre's radius plus 4 cm of air"""
        z = None
        for _, ws, _, r in self.wheels[::2]:
            R = r + 0.045
            if abs(s - ws) < R:
                zz = r + math.sqrt(R * R - (s - ws) ** 2); z = zz if z is None else max(z, zz)
        return z

    def belt(self, s):
        return min(self.belt0(s), self.top(s) - self.crown(s) - 0.002)

    def _stations(self):
        L = self.L; S = set()
        n = int(L / 0.26)
        for i in range(n + 1): S.add(round(L * i / n, 4))
        for v in (0.025, 0.07, 0.14, L - 0.025, L - 0.07, L - 0.14): S.add(round(v, 4))
        for _, ws, _, r in self.wheels[::2]:
            R = r + 0.045
            for k in range(-4, 5): S.add(round(ws + R * math.sin(k / 4 * math.pi / 2), 4))
        for k in ('ws', 'rw'):
            for v in self.c[k]: S.add(round(v, 4))
        out = []
        for s in sorted(S):
            if not out or s - out[-1] > 0.035: out.append(s)
            elif s in (L,): out[-1] = s
        return out

    def section(self, s):
        """the half section at s: 10 points (y across >= 0, z), bottom centre to top centre"""
        c = self.c; W = self.W(s); top = self.top(s); bot = self.bot(s); cr = self.crown(s); belt = self.belt(s)
        a = self.arch(s); zb = max(bot, a) if a is not None else bot
        tw = max(c['tyre_w'] + 0.07, 0.3)
        Wi = (c['track'] / 2 - tw / 2 - 0.02) if a is not None else W * c['tuck'] - 0.3
        Wi = min(Wi, W * c['tuck'] - 0.05)
        zsh = zb + c['shoulder'] * (belt - zb); z2 = zb + 0.3 * (belt - zb)
        Ew = min(self.Ew(s), W * 0.96)
        pts = [(0.0, bot), (Wi, bot), (Wi, zb), (W * c['tuck'], zb), (W * 0.985, z2), (W, zsh), (W * 0.965, belt),
               (Ew, top - cr), (Ew * 0.55, top - cr * 0.3), (0.0, top)]
        return pts

    # rows (segments between the section's points) and their roles: which painted view a face uses
    SEG_ROLE = ['under', 'well', 'under', 'side', 'side', 'side', 'side', 'top', 'top']

    def greenhouse(self, s):
        return self.c['ws'][0] <= s <= self.c['rw'][1]

    def size(self):
        """the page's pixels a metre and its views: side (L x H), top (L x W), front and rear (W x H), the wheel's disc"""
        c = self.c; L, W, H = c['L'], c['W'], c['H'] + 0.06
        k = min(1000 / L, 1010 / (2 * H + W))
        return k
