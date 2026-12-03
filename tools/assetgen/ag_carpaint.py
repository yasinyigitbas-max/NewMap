"""assetgen cars: the painter. python3 tools/assetgen/ag_carpaint.py [car ...]
Paints one page a car (1024 x 1024: ONE material, one draw call), from the same lines the builder lofts
(ag_carshape.py), so the glass, the pillars, the seams and the lights land where the body has them:
  side   the side seen square on (both sides use it): the glass inside its pillars and trim, the headrests behind it,
         door seams and handles, the light corners, sills, cladding, intakes
  top    the bonnet, the screen, the roof (glass or paint), the rear glass or the engine cover, shut lines, the cowl
  front  the face: lights (lenses, LED strips that glow at night), grilles and intakes, the plate recess (blank)
  rear   tail lights (glow), the tailgate or boot, diffuser, exhausts, reflectors
  rim    the wheel's face: the tyre's sidewall round the rim's spokes (its own design per car), the brake behind
  tread  the tyre's tread
Channels: colour (rgb; ALPHA = PAINT MASK: 1 where the body colour goes, so one page serves every colour), normal
(1024, from a height field: seams, handles, grille mesh, louvres), emissive (512; ALPHA = ROUGHNESS: glass and lenses
smooth, paint glossy, rubber and plastic rough). The body colour itself is in the vertex colour (car_q.gdshader).
Painted at twice the page and filtered down. Writes assets/cars_q/<id>_{color,normal,emissive}.png, <id>_layout.json."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ag_carshape as CS
from ag_texmaker import fbm, normal_from, ROOT

OUT = os.path.join(ROOT, 'assets/cars_q'); PAGE = 1024; X2 = 2; F32 = np.float32


class Canvas:
    """the page at twice its size: colour, paint mask, height, roughness, emissive"""
    def __init__(self, n):
        self.n = n
        self.c = np.ones((n, n, 3), F32) * 0.9; self.k = np.ones((n, n), F32); self.h = np.zeros((n, n), F32)
        self.r = np.ones((n, n), F32) * 0.3; self.e = np.zeros((n, n, 3), F32)

    def apply(self, m, col=None, k=None, h=None, r=None, e=None, hadd=None):
        m = m.astype(F32)
        if col is not None: self.c = self.c * (1 - m[..., None]) + (np.array(col, F32) if np.ndim(col) == 1 else col) * m[..., None]
        if k is not None: self.k = self.k * (1 - m) + k * m
        if h is not None: self.h = self.h * (1 - m) + h * m
        if hadd is not None: self.h += hadd * m
        if r is not None: self.r = self.r * (1 - m) + r * m
        if e is not None: self.e = self.e * (1 - m[..., None]) + np.array(e, F32) * m[..., None]
        return m

    def mask(self, fn, blur=0):
        im = Image.new('L', (self.n, self.n), 0); fn(ImageDraw.Draw(im))
        if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
        return np.asarray(im, F32) / 255.0


class View:
    """one view's mapping from metres to the canvas: (a, b) -> pixels; a along the view's width, b its height (up)"""
    def __init__(self, cv, x0, y0, k, w_m, h_m, a0=0.0, b_top=None):
        self.cv, self.x0, self.y0, self.k, self.w_m, self.h_m, self.a0 = cv, x0, y0, k, w_m, h_m, a0
        self.btop = h_m if b_top is None else b_top

    def P(self, a, b):
        return (X2 * (self.x0 + (a - self.a0) * self.k), X2 * (self.y0 + (self.btop - b) * self.k))

    def px(self, m):
        return X2 * m * self.k

    def clip(self):
        x0, y0 = self.P(self.a0, self.btop); x1, y1 = self.P(self.a0 + self.w_m, self.btop - self.h_m)
        return [x0, y0, x1, y1]

    def poly(self, pts, blur=0, **kw):
        P = [self.P(a, b) for a, b in pts]
        return self.cv.apply(self.cv.mask(lambda d: d.polygon(P, fill=255), blur) * self.box(), **kw)

    def line(self, pts, w_m, blur=0.6, **kw):
        P = [self.P(a, b) for a, b in pts]
        return self.cv.apply(self.cv.mask(lambda d: d.line(P, fill=255, width=max(1, int(round(self.px(w_m)))), joint='curve'), blur) * self.box(), **kw)

    def rect(self, a0, b0, a1, b1, rad=0.0, blur=0, **kw):
        (x0, y1), (x1, y0) = self.P(a0, b0), self.P(a1, b1)
        return self.cv.apply(self.cv.mask(lambda d: d.rounded_rectangle([x0, y0, x1, y1], radius=self.px(rad), fill=255), blur) * self.box(), **kw)

    def ellipse(self, a, b, ra, rb, blur=0, width=0, **kw):
        (x0, y1), (x1, y0) = self.P(a - ra, b - rb), self.P(a + ra, b + rb)
        f = (lambda d: d.ellipse([x0, y0, x1, y1], outline=255, width=int(self.px(width)))) if width else (lambda d: d.ellipse([x0, y0, x1, y1], fill=255))
        return self.cv.apply(self.cv.mask(f, blur) * self.box(), **kw)

    def box(self):
        if not hasattr(self, '_box'):
            c = self.clip(); n = self.cv.n; m = np.zeros((n, n), F32)
            m[int(c[1]) - 6:int(c[3]) + 6, int(c[0]) - 6:int(c[2]) + 6] = 1.0   # (a little bleed past the view's edge)
            self._box = m
        return self._box

    def zone(self):
        c = self.clip(); return (slice(max(0, int(c[1]) - 6), int(c[3]) + 6), slice(max(0, int(c[0]) - 6), int(c[2]) + 6))


# materials (colour, paint mask, roughness, emissive)
BLACK = dict(col=(0.025, 0.025, 0.028), k=0.0, r=0.45)
PIANO = dict(col=(0.02, 0.02, 0.022), k=0.0, r=0.12)
PLAST = dict(col=(0.055, 0.055, 0.058), k=0.0, r=0.78)   # (textured black plastic: cladding, bumpers' lower parts)
CHROME = dict(col=(0.75, 0.76, 0.78), k=0.0, r=0.1)
SILVER = dict(col=(0.55, 0.56, 0.58), k=0.0, r=0.35)
GLASS = dict(col=(0.045, 0.055, 0.065), k=0.0, r=0.04)
LENS = dict(col=(0.62, 0.64, 0.67), k=0.0, r=0.05)
RED = dict(col=(0.55, 0.03, 0.03), k=0.0, r=0.08, e=(0.55, 0.02, 0.01))
AMBER = dict(col=(0.85, 0.45, 0.05), k=0.0, r=0.08, e=(0.6, 0.3, 0.0))
HOUSING = dict(col=(0.16, 0.17, 0.19), k=0.0, r=0.06, e=(0.12, 0.12, 0.14))
LED = dict(col=(0.95, 0.96, 1.0), k=0.0, r=0.05, e=(1.0, 1.0, 1.0))


def glass(v, pts, cv, sh):
    """glass: dark, the sky's reflection near its top, a soft streak"""
    m = v.poly(pts, **GLASS)
    zs = [b for _, b in pts]; z0, z1 = min(zs), max(zs)
    ys = np.arange(cv.n, dtype=F32)[:, None]; (_, py0), (_, py1) = v.P(0, z1), v.P(0, z0)
    t = np.clip((ys - py0) / max(1.0, py1 - py0), 0, 1)
    refl = (0.10 * (1 - t) ** 2 + 0.02) * (0.7 + 0.6 * fbm(cv.n, cv.n, 3, 3, 3, sh))
    cv.c += (m * refl)[..., None] * np.array([0.8, 0.88, 1.0], F32)
    return m


# ====================================================================== the views
def paint_side(v, S, cv):
    c = S.c; L = c['L']; st = c['style']; ss = np.linspace(0, L, 200)
    zb = lambda s: max(S.bot(s), S.arch(s) or 0)
    # the lower body: road dirt and the sill's shade
    v.poly([(0, 0)] + [(s, S.bot(s) + 0.10) for s in ss] + [(L, 0)], blur=v.px(0.06), col=(0.62, 0.6, 0.57), r=0.5)
    # the arches' lips (a dark edge round the opening)
    for _, ws, _, r in S.wheels[::2]:
        R = r + 0.045; arc = [(ws + R * math.cos(t), r + R * math.sin(t)) for t in np.linspace(0, math.pi, 30)]
        v.line(arc, 0.025, col=(0.2, 0.2, 0.21), hadd=-0.3)
        if c.get('cladding'):
            v.line([(ws + (R + 0.04) * math.cos(t), r + (R + 0.04) * math.sin(t)) for t in np.linspace(-0.25, math.pi + 0.25, 30)], 0.09, **PLAST, h=0.5)
    if c.get('cladding'):
        v.poly([(0.0, 0)] + [(s, zb(s) + 0.17) for s in np.linspace(0.0, L, 120)] + [(L, 0)], **PLAST, h=0.4)
        for s in np.linspace(0.3, L - 0.3, 6): pass
    if st == 'fulmine':   # (the side skirt and the big intake behind the door)
        f1, r1 = c['fo'] + c['tyre'][0] / 2 + 0.05, c['fo'] + c['wb'] - c['tyre'][1] / 2 - 0.05
        v.poly([(f1, 0)] + [(s, S.bot(s) + 0.075) for s in np.linspace(f1, r1, 40)] + [(r1, 0)], **BLACK)
        a0, a1 = c['side_intake']
        # (the Huracan's intake sits low in the rear wing, behind the door: a long sloping slot, its top a crease)
        pts = [(a0, 0.74), (a1 - 0.05, 0.84), (a1 + 0.05, 0.62), (a0 + 0.22, 0.46)]
        v.poly(pts, **PLAST, h=-0.6)
        v.line([(a0 - 0.15, 0.70), (a1 + 0.1, 0.86)], 0.01, col=(1, 1, 1), k=1.0, hadd=0.8)
        for i in range(4):   # (its vanes)
            t = (i + 1) / 5; v.line([(a0 + 0.05 + t * 0.22, 0.74 - t * 0.28 + t * 0.1), (a1 - 0.05 + t * 0.1, 0.84 - t * 0.22)], 0.012, col=(0.09, 0.09, 0.1), hadd=0.4)
    # the glasshouse: black trim, the glass, the B pillars
    d = c['dlo']; a0, a1 = d['a']; c0, c1 = d['c']
    edge = lambda s: S.top(s) - S.crown(s)
    top = [(s, edge(s) - 0.035) for s in np.linspace(a1, c1, 40)]
    bot = [(s, S.belt(s) + 0.012) for s in np.linspace(c0, a0, 40)]
    trim = [(a1 - 0.03, edge(a1) - 0.005)] + [(s, edge(s) - 0.005) for s in np.linspace(a1, c1, 40)] + [(c1 + 0.04, edge(c1) - 0.005), (c0 + 0.045, S.belt(c0) - 0.012)] + \
           [(s, S.belt(s) - 0.012) for s in np.linspace(c0, a0, 40)] + [(a0 - 0.045, S.belt(a0) - 0.012)]
    v.poly(trim, **(CHROME if d.get('trim') == 'chrome' else PIANO))
    g = glass(v, top + bot, cv, 11)
    # headrests and the cabin's dark behind the glass
    s_seat = c['ws'][1] + 0.2
    for s0 in (s_seat, s_seat + 0.95) if st != 'fulmine' else (s_seat - 0.05,):
        hb = S.belt(s0)
        m = v.rect(s0, hb + 0.17, s0 + 0.2, hb + 0.36, rad=0.06, blur=v.px(0.03))
        cv.c -= (m * g * 0.03)[..., None]
    for b0, b1 in d['b']:
        v.poly([(b0 - 0.05, S.belt(b0)), (b0 + 0.05, S.belt(b0)), (b1 + 0.045, edge(b1)), (b1 - 0.045, edge(b1))], **PIANO)
    # the doors' shut lines, the bottom seam, handles
    doors = c['doors']
    for s in doors:
        v.line([(s, zb(s) + 0.07), (s - 0.015, S.belt(s) - 0.005)] + ([(s + 0.02, edge(s))] if c['ws'][0] < s < c['rw'][0] and s > a0 else []), 0.006, col=(0.12, 0.12, 0.12), hadd=-1.0, blur=0.8)
    v.line([(s, zb(s) + 0.07) for s in np.linspace(doors[0], doors[-1], 30)], 0.006, col=(0.15, 0.15, 0.15), hadd=-1.0, blur=0.8)
    for s in c['handle']:
        hz = S.belt(s) - 0.075
        if st == 'volta':
            v.rect(s - 0.09, hz - 0.012, s + 0.09, hz + 0.012, rad=0.01, col=(0.08, 0.08, 0.09), k=0.0, r=0.3, h=0.3)
        else:
            v.rect(s - 0.11, hz - 0.03, s + 0.11, hz + 0.0, rad=0.012, col=(0.1, 0.1, 0.1), k=0.0, r=0.5, h=-0.6)
            v.rect(s - 0.1, hz - 0.005, s + 0.1, hz + 0.025, rad=0.012, h=0.8, col=(0.9, 0.9, 0.9), k=1.0)
    if st == 'volta': v.rect(1.55, 0.83, 1.6, 0.845, rad=0.006, **BLACK)   # (the fender's camera)
    if st == 'kaze': v.rect(c['L'] - 0.25, 0.62, c['L'] - 0.15, 0.645, **RED)   # (the bumper's reflector)
    # a little wear: the lower body dusty, swirl in the paint
    cv.c[v.zone()] *= (0.97 + 0.03 * fbm(cv.n, cv.n, 9, 9, 3, 5))[v.zone()][..., None]


def paint_top(v, S, cv):
    c = S.c; L = c['L']; st = c['style']; ws0, ws1 = c['ws']; rw0, rw1 = c['rw']
    E = lambda s: S.Ew(s)
    span = lambda s0, s1, inset, n=30: [(s, E(s) - inset) for s in np.linspace(s0, s1, n)] + [(s, -(E(s) - inset)) for s in np.linspace(s1, s0, n)]
    # the cowl and the screen (a black frit border round it)
    v.poly(span(ws0 - 0.08, ws0 + 0.01, 0.0), **PLAST)
    v.poly(span(ws0, ws1, 0.02), **PIANO)
    glass(v, span(ws0 + 0.05, ws1 - 0.03, 0.08), cv, 21)
    if c.get('roof_glass'):
        v.poly(span(ws1, rw0 + 0.02, 0.02), **PIANO); glass(v, span(ws1 + 0.05, rw0 - 0.03, 0.08), cv, 22)
    if c.get('louvres'):   # (the engine cover: a black louvred deck in a body-colour frame)
        v.poly(span(rw0, rw1, 0.06), **PLAST, h=-0.3)
        for s in np.linspace(rw0 + 0.12, rw1 - 0.08, 11):
            v.line([(s, E(s) - 0.1), (s, -(E(s) - 0.1))], 0.022, col=(0.11, 0.11, 0.12), hadd=0.9, r=0.4)
        v.line([(rw0 + 0.05, 0), (rw1 - 0.03, 0)], 0.03, col=(0.05, 0.05, 0.05), hadd=0.5)
    else:
        v.poly(span(rw0, rw1, 0.02), **PIANO); glass(v, span(rw0 + 0.04, rw1 - 0.04, 0.08), cv, 23)
    # shut lines: the bonnet, the boot
    seam = dict(col=(0.12, 0.12, 0.12), hadd=-1.0)
    h0 = {'volta': 0.12, 'kaze': 0.28, 'fulmine': 0.08}[st]
    v.line([(h0, E(h0) - 0.06), (h0, -(E(h0) - 0.06))], 0.006, **seam)
    for sg in (1, -1):
        v.line([(s, sg * (E(s) - 0.06)) for s in np.linspace(h0, ws0 - 0.09, 20)], 0.006, **seam)
    if st == 'volta':
        b0 = rw1 + 0.02
        v.line([(b0, E(b0) - 0.05), (b0, -(E(b0) - 0.05))], 0.006, **seam)
        for sg in (1, -1): v.line([(s, sg * (E(s) - 0.05)) for s in np.linspace(b0, L - 0.06, 10)], 0.006, **seam)
    if st == 'fulmine':
        for sg in (1, -1):   # (the bonnet's two creases and the front lid's vents)
            v.line([(0.25, sg * 0.3), (ws0 - 0.15, sg * 0.4)], 0.012, col=(0.8, 0.8, 0.8), k=1.0, hadd=0.6)
    if st == 'kaze':
        for sg in (1, -1): v.line([(s, sg * 0.25) for s in np.linspace(0.35, ws0 - 0.12, 10)], 0.01, col=(0.85, 0.85, 0.85), k=1.0, hadd=0.5)
    cv.c[v.zone()] *= (0.97 + 0.03 * fbm(cv.n, cv.n, 9, 9, 3, 6))[v.zone()][..., None]


def paint_front(v, S, cv):
    c = S.c; st = c['style']
    if st == 'volta':   # (smooth nose, slim lights, one wide low intake, no grille)
        v.rect(-0.62, 0.17, 0.62, 0.25, rad=0.03, **PLAST)
        v.rect(-0.46, 0.27, 0.46, 0.37, rad=0.045, **PIANO, h=-0.6)
        for x in np.linspace(-0.42, 0.42, 22): v.line([(x, 0.285), (x, 0.355)], 0.008, col=(0.06, 0.06, 0.07), hadd=0.4)
        for sg in (1, -1):
            pts = [(sg * 0.5, 0.675), (sg * 0.86, 0.66), (sg * 0.86, 0.705), (sg * 0.56, 0.725)]
            v.poly(pts, **LENS); v.poly([(sg * 0.52, 0.685), (sg * 0.84, 0.672), (sg * 0.84, 0.684), (sg * 0.55, 0.697)], **LED)
            v.ellipse(sg * 0.74, 0.693, 0.035, 0.012, col=(0.95, 0.95, 1.0), k=0.0, r=0.05, e=(0.9, 0.9, 1.0))
            v.rect(sg * 0.74 - 0.04, 0.3, sg * 0.74 + 0.04, 0.33, rad=0.012, **PIANO)   # (the sensors)
        v.line([(-0.5, 0.6), (0.5, 0.6)], 0.004, col=(0.75, 0.75, 0.75), k=1.0, hadd=-0.5)   # (the nose's crease)
    elif st == 'kaze':   # (big hexagonal lower grille, slim upper grille, angular lights, skid plate)
        v.poly([(-0.92, 0.28), (0.92, 0.28), (0.92, 0.46), (-0.92, 0.46)], **PLAST)
        g = [(-0.56, 0.72), (0.56, 0.72), (0.66, 0.6), (0.6, 0.44), (-0.6, 0.44), (-0.66, 0.6)]
        v.poly(g, **PIANO)
        m = v.poly([(x * 0.94, z if z > 0.5 else z + 0.02) for x, z in g], **BLACK)
        for z in np.linspace(0.47, 0.70, 8): v.line([(-0.62, z), (0.62, z)], 0.012, col=(0.12, 0.12, 0.13), hadd=0.6)
        for x in np.linspace(-0.6, 0.6, 16): v.line([(x, 0.46), (x + 0.03, 0.71)], 0.01, col=(0.1, 0.1, 0.11), hadd=0.5)
        v.poly([(-0.48, 0.30), (0.48, 0.30), (0.42, 0.37), (-0.42, 0.37)], **SILVER, h=0.3)
        v.poly([(-0.34, 0.79), (0.34, 0.79), (0.36, 0.85), (-0.36, 0.85)], **PIANO)
        for sg in (1, -1):
            pts = [(sg * 0.38, 0.80), (sg * 0.86, 0.84), (sg * 0.88, 0.93), (sg * 0.44, 0.88)]
            v.poly(pts, **LENS); v.line([(sg * 0.42, 0.81), (sg * 0.85, 0.85)], 0.012, **LED)
            v.ellipse(sg * 0.7, 0.875, 0.05, 0.03, col=(0.9, 0.92, 1.0), k=0.0, r=0.05, e=(0.7, 0.7, 0.8))
            v.poly([(sg * 0.7, 0.5), (sg * 0.88, 0.52), (sg * 0.86, 0.6), (sg * 0.7, 0.58)], **PLAST)   # (fog light pod)
            v.ellipse(sg * 0.78, 0.55, 0.035, 0.025, **LENS)
        v.rect(-0.26, 0.48, 0.26, 0.6, rad=0.01, col=(0.05, 0.05, 0.055), k=0.0, r=0.5, h=-0.3)   # (the plate recess, blank)
    else:   # (sharp nose: Y lights, huge side intakes, a centre intake, the splitter)
        v.rect(-0.9, 0.12, 0.9, 0.16, **BLACK)
        for sg in (1, -1):
            v.poly([(sg * 0.38, 0.18), (sg * 0.9, 0.18), (sg * 0.93, 0.44), (sg * 0.6, 0.42)], **PLAST, h=-0.6)
            for z in (0.26, 0.34): v.line([(sg * 0.42, z), (sg * 0.9, z + 0.02)], 0.022, col=(0.12, 0.12, 0.13), hadd=0.8)
            pts = [(sg * 0.45, 0.50), (sg * 0.9, 0.55), (sg * 0.92, 0.61), (sg * 0.55, 0.585)]
            v.poly(pts, **PIANO)
            v.line([(sg * 0.5, 0.53), (sg * 0.72, 0.565), (sg * 0.88, 0.58)], 0.01, **LED)   # (the Y: its stem and arms)
            v.line([(sg * 0.72, 0.565), (sg * 0.8, 0.598)], 0.01, **LED)
            v.ellipse(sg * 0.7, 0.575, 0.05, 0.015, **LENS)
        v.poly([(-0.32, 0.2), (0.32, 0.2), (0.28, 0.3), (-0.28, 0.3)], **PLAST, h=-0.6)


def paint_rear(v, S, cv):
    c = S.c; st = c['style']; rw0, rw1 = c['rw']
    if st == 'volta':
        v.rect(-0.8, 0.12, 0.8, 0.38, rad=0.04, **PLAST)
        for sg in (1, -1):
            v.poly([(sg * 0.52, 0.93), (sg * 0.88, 0.89), (sg * 0.9, 0.94), (sg * 0.86, 0.975), (sg * 0.55, 0.985)], **RED)
            v.line([(sg * 0.56, 0.95), (sg * 0.84, 0.93), (sg * 0.86, 0.905)], 0.01, col=(1.0, 0.2, 0.15), k=0.0, r=0.05, e=(1.0, 0.08, 0.04))
            v.rect(sg * 0.62 - 0.05, 0.4, sg * 0.62 + 0.05, 0.42, **RED)
        v.line([(-0.5, 0.985), (0.5, 0.985)], 0.006, col=(0.12, 0.12, 0.12), hadd=-1.0)   # (the boot lid's edge)
        v.rect(-0.27, 0.48, 0.27, 0.6, rad=0.01, col=(0.05, 0.05, 0.055), k=0.0, r=0.5, h=-0.3)
        for x in (-0.25, 0.25): v.rect(x - 0.05, 0.16, x + 0.05, 0.2, **BLACK)
    elif st == 'kaze':
        v.rect(-0.9, 0.28, 0.9, 0.56, rad=0.03, **PLAST)
        v.poly([(-0.5, 0.3), (0.5, 0.3), (0.45, 0.37), (-0.45, 0.37)], **SILVER)
        E = lambda s: S.Ew(s)
        v.poly([(-0.66, 1.2), (0.66, 1.2), (0.58, 1.58), (-0.58, 1.58)], **PIANO)
        glass(v, [(-0.62, 1.23), (0.62, 1.23), (0.55, 1.55), (-0.55, 1.55)], cv, 31)
        for sg in (1, -1):
            v.poly([(sg * 0.6, 1.03), (sg * 0.9, 1.05), (sg * 0.9, 1.17), (sg * 0.7, 1.16), (sg * 0.58, 1.1)], **RED)
            v.line([(sg * 0.62, 1.06), (sg * 0.88, 1.08)], 0.012, col=(1.0, 0.2, 0.15), k=0.0, r=0.05, e=(1.0, 0.1, 0.05))
            v.line([(sg * 0.7, 0.58), (sg * 0.7, 1.18)], 0.006, col=(0.12, 0.12, 0.12), hadd=-1.0)   # (the tailgate's sides)
            v.rect(sg * 0.8 - 0.05, 0.45, sg * 0.8 + 0.05, 0.48, **RED)
        v.line([(-0.7, 0.6), (0.7, 0.6)], 0.006, col=(0.12, 0.12, 0.12), hadd=-1.0)
        v.rect(-0.27, 0.75, 0.27, 0.88, rad=0.01, col=(0.05, 0.05, 0.055), k=0.0, r=0.5, h=-0.3)
        v.rect(-0.62, 1.6, 0.62, 1.66, rad=0.02, **PIANO)   # (the spoiler's edge, its brake light)
        v.rect(-0.12, 1.62, 0.12, 1.64, **RED)
    else:
        v.poly([(-0.86, 0.42), (0.86, 0.42), (0.9, 0.8), (-0.9, 0.8)], **PLAST, h=-0.4)
        for z in np.linspace(0.45, 0.77, 9): v.line([(-0.84, z), (0.84, z)], 0.008, col=(0.11, 0.11, 0.12), hadd=0.5)
        for x in np.linspace(-0.82, 0.82, 26): v.line([(x, 0.43), (x, 0.79)], 0.006, col=(0.1, 0.1, 0.11), hadd=0.4)
        v.rect(-0.9, 0.12, 0.9, 0.4, **PLAST)
        for x in np.linspace(-0.6, 0.6, 7): v.line([(x, 0.13), (x, 0.36)], 0.02, col=(0.1, 0.1, 0.11), hadd=0.8)
        for sg in (1, -1):
            v.poly([(sg * 0.42, 0.83), (sg * 0.92, 0.84), (sg * 0.92, 0.875), (sg * 0.45, 0.86)], **RED)
            v.line([(sg * 0.5, 0.845), (sg * 0.7, 0.855), (sg * 0.9, 0.86)], 0.01, col=(1.0, 0.2, 0.15), k=0.0, r=0.05, e=(1.0, 0.1, 0.05))
            v.line([(sg * 0.7, 0.855), (sg * 0.78, 0.87)], 0.01, col=(1.0, 0.2, 0.15), k=0.0, r=0.05, e=(1.0, 0.1, 0.05))
            v.ellipse(sg * 0.2, 0.3, 0.075, 0.075, **CHROME); v.ellipse(sg * 0.2, 0.3, 0.06, 0.06, col=(0.02, 0.02, 0.02), k=0.0, r=0.8, h=-1.0)


# the lights as 3D polygons on the body's surface (s along, x across, z up), the right side's (mirrored): painted in
# every view that can see a part of them, so a light on a sloping corner shows whichever view its faces take
LIGHTS = {
    'volta': [('head', [(0.03, 0.80, 0.625), (0.30, 0.875, 0.705), (0.27, 0.52, 0.725), (0.10, 0.50, 0.69)], [(0.05, 0.79, 0.64), (0.12, 0.53, 0.70)]),
              ('tail', [(4.42, 0.89, 0.97), (4.70, 0.78, 0.93), (4.71, 0.50, 0.95), (4.66, 0.50, 1.03), (4.48, 0.87, 1.035)], [(4.5, 0.87, 0.99), (4.69, 0.76, 0.96), (4.7, 0.55, 0.97)])],
    'kaze': [('head', [(0.02, 0.82, 0.83), (0.36, 0.895, 0.93), (0.22, 0.44, 0.985), (0.05, 0.38, 0.86)], [(0.04, 0.8, 0.85), (0.08, 0.42, 0.87)]),
             ('tail', [(4.33, 0.915, 1.05), (4.58, 0.87, 1.03), (4.59, 0.58, 1.09), (4.5, 0.62, 1.18), (4.33, 0.91, 1.19)], [(4.4, 0.91, 1.08), (4.58, 0.84, 1.06)])],
    'fulmine': [('head', [(0.05, 0.86, 0.43), (0.42, 0.935, 0.6), (0.34, 0.48, 0.6), (0.12, 0.44, 0.48)], [(0.08, 0.84, 0.45), (0.25, 0.7, 0.54), (0.36, 0.9, 0.58)]),
                ('tail', [(4.38, 0.95, 0.86), (4.52, 0.86, 0.84), (4.52, 0.45, 0.86), (4.46, 0.45, 0.9), (4.33, 0.93, 0.93)], [(4.45, 0.92, 0.88), (4.52, 0.7, 0.86), (4.52, 0.5, 0.875)])],
}


def paint_lights(side, top, front, rear, S):
    for kind, poly, led in LIGHTS[S.c['style']]:
        lens = LENS if kind == 'head' else RED
        strip = LED if kind == 'head' else dict(col=(1.0, 0.2, 0.15), k=0.0, r=0.05, e=(1.0, 0.08, 0.04))
        face = front if kind == 'head' else rear
        for sg in (1, -1):
            for v, f in ((side, lambda p: (p[0], p[2])), (top, lambda p: (p[0], sg * p[1])), (face, lambda p: (sg * p[1], p[2]))):
                v.poly([f(p) for p in poly], **lens)
                if kind == 'head': v.poly([f(p) for p in poly], **HOUSING)   # (the lamp's dark housing behind the clear lens)
                v.line([f(p) for p in led], 0.014, **strip)


def paint_rim(cv, x0, y0, n, S):
    """the wheel's face: the disc of radius 1 is the tyre's outer radius"""
    c = S.c; st = c['style']; rr = c['rim'] / c['tyre'][0]   # (the rim's share of the face)
    cx, cy, R = X2 * (x0 + n / 2), X2 * (y0 + n / 2), X2 * n / 2 * 0.97
    def E(f, **kw):
        cv.apply(cv.mask(lambda d: d.ellipse([cx - R * f, cy - R * f, cx + R * f, cy + R * f], fill=255)), **kw)
    def spoke(a, w0, w1, r0, r1, **kw):
        ca, sa = math.cos(a), math.sin(a); px_, py_ = -sa, ca
        P = [(cx + ca * R * r0 + px_ * R * w0, cy + sa * R * r0 + py_ * R * w0), (cx + ca * R * r1 + px_ * R * w1, cy + sa * R * r1 + py_ * R * w1),
             (cx + ca * R * r1 - px_ * R * w1, cy + sa * R * r1 - py_ * R * w1), (cx + ca * R * r0 - px_ * R * w0, cy + sa * R * r0 - py_ * R * w0)]
        cv.apply(cv.mask(lambda d: d.polygon(P, fill=255)), **kw)
    E(1.0, col=(0.045, 0.045, 0.048), k=0.0, r=0.85, h=0.0)                       # the tyre's sidewall
    E(0.985, col=(0.06, 0.06, 0.062), k=0.0, r=0.85, h=0.2)
    E(rr + 0.02, col=(0.03, 0.03, 0.03), k=0.0, r=0.8, h=-0.5)                    # the bead
    E(rr, col=(0.02, 0.02, 0.02), k=0.0, r=0.9, h=-1.0)                           # the dark behind the spokes
    E(rr * 0.78, col=(0.13, 0.12, 0.11), k=0.0, r=0.6, h=-0.8)                    # the brake disc
    if st == 'fulmine':
        a = 0.3; P = [(cx + R * rr * 0.75 * math.cos(a + t), cy + R * rr * 0.75 * math.sin(a + t)) for t in np.linspace(-0.45, 0.45, 8)]
        P += [(cx + R * rr * 0.5 * math.cos(a + t), cy + R * rr * 0.5 * math.sin(a + t)) for t in np.linspace(0.4, -0.4, 8)]
        cv.apply(cv.mask(lambda d: d.polygon(P, fill=255)), col=(0.08, 0.08, 0.09), k=0.0, r=0.4)   # (the caliper, black)
    rim = dict(SILVER) if st != 'fulmine' else dict(col=(0.16, 0.16, 0.17), k=0.0, r=0.3)
    if st == 'volta':   # (the aero wheel: a near-closed disc, five curved slots)
        E(rr * 0.98, **rim, h=0.6)
        for i in range(5):
            a = i * 2 * math.pi / 5
            P = [(cx + R * rr * r * math.cos(a + t), cy + R * rr * r * math.sin(a + t)) for r, t in ((0.45, 0.0), (0.8, 0.35), (0.86, 0.75), (0.5, 0.42))]
            cv.apply(cv.mask(lambda d: d.polygon(P, fill=255)), col=(0.03, 0.03, 0.03), k=0.0, r=0.8, h=-0.8)
        E(rr * 0.28, col=(0.75, 0.76, 0.78), k=0.0, r=0.2, h=0.8)
    elif st == 'kaze':   # (five double spokes)
        E(rr * 0.98, col=(0.02, 0.02, 0.02), k=0.0, r=0.9, h=-1.0)
        E(rr * 0.97, col=(0.02, 0.02, 0.02), k=0.0, r=0.9, h=-1.0)
        cv.apply(cv.mask(lambda d: d.ellipse([cx - R * rr, cy - R * rr, cx + R * rr, cy + R * rr], outline=255, width=int(R * rr * 0.09))), **rim, h=0.7)
        for i in range(5):
            for o in (-0.13, 0.13): spoke(i * 2 * math.pi / 5 + o, 0.035, 0.022, 0.2 * rr, 0.95 * rr, **rim, h=0.7)
        E(rr * 0.27, **rim, h=0.8); E(rr * 0.12, col=(0.1, 0.1, 0.1), k=0.0, r=0.4, h=0.9)
    else:   # (ten thin spokes in five Ys, gunmetal)
        cv.apply(cv.mask(lambda d: d.ellipse([cx - R * rr, cy - R * rr, cx + R * rr, cy + R * rr], outline=255, width=int(R * rr * 0.07))), **rim, h=0.7)
        for i in range(5):
            a = i * 2 * math.pi / 5
            spoke(a, 0.04, 0.03, 0.2 * rr, 0.55 * rr, **rim, h=0.7)
            for o in (-0.2, 0.2): spoke(a + o, 0.02, 0.016, 0.5 * rr, 0.96 * rr, **rim, h=0.7)
        E(rr * 0.24, **rim, h=0.8); E(rr * 0.1, col=(0.55, 0.45, 0.1), k=0.0, r=0.3, h=0.9)


def paint_tread(cv, x0, y0, w, h):
    X0, Y0, X1, Y1 = X2 * x0, X2 * y0, X2 * (x0 + w), X2 * (y0 + h)
    m = np.zeros((cv.n, cv.n), F32); m[int(Y0):int(Y1), int(X0):int(X1)] = 1
    cv.apply(m, col=(0.05, 0.05, 0.052), k=0.0, r=0.9, h=0.0)
    for i in range(24):
        x = X0 + (X1 - X0) * (i + 0.5) / 24
        cv.apply(cv.mask(lambda d: d.line([(x - 6, Y0), (x + 6, (Y0 + Y1) / 2), (x - 6, Y1)], fill=255, width=4)), col=(0.02, 0.02, 0.02), h=-1.0)
    for f in (0.3, 0.7):
        y = Y0 + (Y1 - Y0) * f; cv.apply(cv.mask(lambda d: d.line([(X0, y), (X1, y)], fill=255, width=4)), col=(0.02, 0.02, 0.02), h=-1.0)


def make(cid):
    S = CS.Shape(cid); c = S.c; L, W, H = c['L'], c['W'], c['H'] + 0.06
    k = min(1000 / L, 980 / (2 * H + W))
    cv = Canvas(PAGE * X2)
    y = 8.0; side = View(cv, 12, y, k, L, H); y += H * k + 8
    top = View(cv, 12, y, k, L, W, b_top=W / 2); y += W * k + 8   # (top: a along the car, b across: +x up the page)
    front = View(cv, 12, y, k, W, H, a0=-W / 2); rear = View(cv, 12 + W * k + 8, y, k, W, H, a0=-W / 2)
    rx = 12 + 2 * W * k + 16; rn = min(PAGE - 8 - rx, 220, H * k - 52)
    # (the views' ground: the body's paint; the swatches)
    paint_side(side, S, cv); paint_top(top, S, cv); paint_front(front, S, cv); paint_rear(rear, S, cv); paint_lights(side, top, front, rear, S)
    paint_rim(cv, rx, y, rn, S); paint_tread(cv, rx, y + rn + 6, rn, 36)
    sw = {}; sx = rx
    for name, kw in (('C_paint', dict(col=(0.9, 0.9, 0.9), k=1.0, r=0.3)), ('C_black', PLAST), ('C_piano', PIANO), ('C_under', dict(col=(0.03, 0.03, 0.032), k=0.0, r=0.9)),
                     ('C_chrome', CHROME), ('C_glass', GLASS), ('C_lens', LENS), ('C_red', RED)):
        yy = y + rn + 48; m = np.zeros((cv.n, cv.n), F32); m[int(X2 * yy):int(X2 * (yy + 14)), int(X2 * sx):int(X2 * (sx + 14))] = 1
        kw = dict(kw); kw.pop('e', None); cv.apply(m, **kw); cv.h[m > 0] = 0
        if name == 'C_red': cv.e[m > 0] = RED['e']
        sw[name] = [(sx + 7) / PAGE, (yy + 7) / PAGE]; sx += 18
    # the page out
    os.makedirs(OUT, exist_ok=True)
    def down(a, f):   # (each channel on its own: an RGBA resize premultiplies by alpha, and alpha here is a mask, not coverage)
        return np.dstack([np.asarray(Image.fromarray(a[..., i]).resize((PAGE // f, PAGE // f), Image.LANCZOS)) for i in range(a.shape[2])])
    col = np.dstack([np.clip(cv.c, 0, 1), cv.k]); col8 = (col * 255 + 0.5).astype(np.uint8)
    Image.fromarray(down(col8, 1), 'RGBA').save(os.path.join(OUT, cid + '_color.png'))
    hm = cv.h.reshape(PAGE, X2, PAGE, X2).mean((1, 3))   # (the 2x2 mean: the filter down)
    nm = normal_from(hm, 1.6)
    Image.fromarray((nm * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, cid + '_normal.png'))
    em = np.dstack([np.clip(cv.e, 0, 1), np.clip(cv.r, 0, 1)]); em8 = (em * 255 + 0.5).astype(np.uint8)
    Image.fromarray(down(em8, 2), 'RGBA').save(os.path.join(OUT, cid + '_emissive.png'))
    reg = lambda vw: [vw.x0 / PAGE, vw.y0 / PAGE, (vw.x0 + vw.w_m * k) / PAGE, (vw.y0 + vw.h_m * k) / PAGE]
    lay = {'page': PAGE, 'k': k, 'H': H, 'W': W, 'L': L,
           'views': {'side': [side.x0, side.y0], 'top': [top.x0, top.y0], 'front': [front.x0, front.y0], 'rear': [rear.x0, rear.y0],
                     'rim': [rx, y, rn], 'tread': [rx, y + rn + 6, rn, 36]},
           'regions': {**{'V_' + n: {'kind': 'opening', 'uv': reg(vw)} for n, vw in (('side', side), ('top', top), ('front', front), ('rear', rear))},
                       'V_rim': {'kind': 'opening', 'uv': [rx / PAGE, y / PAGE, (rx + rn) / PAGE, (y + rn) / PAGE]},
                       'V_tread': {'kind': 'opening', 'uv': [rx / PAGE, (y + rn + 6) / PAGE, (rx + rn) / PAGE, (y + rn + 42) / PAGE]},
                       **{n: {'kind': 'swatch', 'uv_center': uv, 'uv': [uv[0] - 7 / PAGE, uv[1] - 7 / PAGE, uv[0] + 7 / PAGE, uv[1] + 7 / PAGE]} for n, uv in sw.items()}},
           'notes': 'colour alpha = paint mask; emissive alpha = roughness (car_q.gdshader)'}
    json.dump(lay, open(os.path.join(OUT, cid + '_layout.json'), 'w'), indent=1)
    sz = (PAGE * PAGE * 4 / 3 + 2 * (PAGE // 2) ** 2 * 4 / 3 / 2) / 2 ** 20   # (ASTC 4x4 = 1 byte a pixel with mips)
    print('PAINTED %-8s k %.0f px/m  page %d  ~%.2f MB (ASTC 4x4 + mips: colour %d, normal %d, emissive %d)' % (cid, k, PAGE, (PAGE ** 2 * 2 + (PAGE // 2) ** 2) * 4 / 3 / 2 ** 20, PAGE, PAGE, PAGE // 2))


if __name__ == '__main__':
    for cid in (sys.argv[1:] or list(CS.CARS)):
        make(cid)
