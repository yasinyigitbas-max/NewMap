"""assetgen: the rooms behind the new kit's windows (2 Dec 2026, Yasin: "can we automate it to produce parallax effect
indoors and put much more effort into whats being drawn on those parts ... store fronts need this treatment too").
A room is ONE small picture on the district sheet: the room as a box seen straight through its window, its back wall
in the middle half of the picture, floor, ceiling and side walls running out to the picture's edges. kit_one.gdshader
finds, for each pixel of a window, where the eye's ray meets that box and reads the picture there: the room moves as
the eye moves, with ONE texture read and no second texture. Furniture is painted on the walls it stands against (with
its shade on the floor); nothing stands free in the room.
Painted in METRES on a named surface: back (x, y), left / right (z from the window, y), floor / ceil (x, z).
ALPHA = how bright the room is at night when its light is on (a window's own vertex alpha switches it on or off)."""
import math
import numpy as np


def hx(s): s = s.lstrip('#'); return np.array([int(s[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


COOL, WARMV = np.array([-0.22, -0.05, 0.20], np.float32), np.array([0.10, 0.03, -0.18], np.float32)
def tint(f):
    f = np.asarray(f, np.float32)[..., None]; return np.where(f < 1, f * (1 + (1 - f) * COOL), f * (1 + (f - 1) * WARMV))


WALLS = ('left', 'right', 'back'); WARM = hx('ffe9b0'); CREAM = hx('efe9da'); WOOD = hx('6b4a30'); BRASS = hx('c9ac5e'); DAY = hx('bcd6e6')
BOOKS = [hx(c) for c in ('8c3b33', '2f6266', 'd9a93c', '3f5f86', 'e6dcc0', '4a2a3a', '6b8a4a', 'b5683c')]
GOODS = [hx(c) for c in ('b8722a', '3f6b4a', 'a23b32', 'd9c27a', '4a5f8a', 'e2d8c0', '6b3f2a', 'd77fa1')]
FRUIT = [hx(c) for c in ('d9822b', 'b53a2e', '8aa63c', 'e2c744', '7a3f6a', 'c9b23a')]
BREAD = [hx(c) for c in ('c98f4a', 'b5763a', 'e0b870', '9a5f2e')]
PILLS = [hx(c) for c in ('f4f2ec', '4f9a78', '5f8fc0', 'd95a4a', 'f0d86a')]
CLOTH = [hx(c) for c in ('b5483c', '3f5f86', 'e6dcc0', '2b2620', '7d9a86', 'd9a93c', 'd77fa1')]
BOTTLE = [hx(c) for c in ('b8722a', '3f6b4a', 'd9e3e6', '8c3b33', 'e2c744')]


class Room:
    def __init__(s, pw, ph, w, h, d, far, ss=2):
        s.W, s.H, s.ss = pw * ss, ph * ss, ss; s.w, s.h, s.d = float(w), float(h), float(d); D = 1 / far - 1
        px = np.broadcast_to(((np.arange(s.W) + .5) / s.W * 2 - 1)[None, :], (s.H, s.W)); py = np.broadcast_to((1 - (np.arange(s.H) + .5) / s.H * 2)[:, None], (s.H, s.W))
        ax, ay = np.maximum(np.abs(px), 1e-6), np.maximum(np.abs(py), 1e-6); back = np.maximum(ax, ay) <= far; sd = ~back & (ax >= ay); fc = ~back & (ax < ay)
        X = lambda v: (v + 1) / 2 * s.w; Y = lambda v: (v + 1) / 2 * s.h; zs = (1 / ax - 1) / D * s.d; zf = (1 / ay - 1) / D * s.d
        s.S = dict(back=(back, X(px / far), Y(py / far)), left=(sd & (px < 0), zs, Y(py / ax)), right=(sd & (px > 0), zs, Y(py / ax)),
                   floor=(fc & (py < 0), X(px / ay), zf), ceil=(fc & (py > 0), X(px / ay), zf))
        s.rgb = np.zeros((s.H, s.W, 3), np.float32); s.a = np.full((s.H, s.W), -1.0, np.float32)

    def _m(s, surf, a0, b0, a1, b1):
        mk, A, B = s.S[surf]; return mk & (A >= a0) & (A < a1) & (B >= b0) & (B < b1), A, B

    def put(s, surf, a0, b0, a1, b1, col, a=None, op=1.0):
        m, A, B = s._m(surf, a0, b0, a1, b1); c = col(A, B) if callable(col) else np.asarray(col, np.float32)
        s.rgb[m] = (c[m] if c.ndim == 3 else c) * op + s.rgb[m] * (1 - op)
        if a is not None: s.a[m] = a

    def mul(s, surf, a0, b0, a1, b1, f):
        m, A, B = s._m(surf, a0, b0, a1, b1); s.rgb[m] *= tint((f(A, B) if callable(f) else np.full(A.shape, f, np.float32))[m])

    def down(s):
        k = s.ss; rgba = np.concatenate([s.rgb, s.a[..., None]], 2).reshape(s.H // k, k, s.W // k, k, 4).mean((1, 3))
        return (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8)


def base(r, wall, floor, ceil=CREAM, dado=None, paper=None, boards=True, tiles=None, skirt=CREAM):
    for sn in WALLS:
        r.put(sn, -9, -9, 99, 99, wall)
        if paper is not None: r.put(sn, -9, -9, 99, 99, lambda A, B: np.where((((A + 0.03) / paper[1]) % 1 < 0.5)[..., None], wall, paper[0]))
        if dado is not None: r.put(sn, -9, -9, 99, dado[0], dado[1]); r.put(sn, -9, dado[0], 99, dado[0] + 0.06, dado[1] * 1.25)
        r.put(sn, -9, -9, 99, 0.11, skirt)
    r.put('floor', -9, -9, 99, 99, floor); r.put('ceil', -9, -9, 99, 99, ceil)
    if tiles is not None: r.put('floor', -9, -9, 99, 99, lambda A, B: np.where(((np.floor(A / tiles[1]) + np.floor(B / tiles[1])) % 2 < 1)[..., None], floor, tiles[0]))
    elif boards: r.mul('floor', -9, -9, 99, 99, lambda A, B: np.where((A / 0.16) % 1 < 0.10, 0.78, 1.0) * (0.94 + 0.06 * np.sin(np.floor(A / 0.16) * 7.3)))


def light(r, level=0.66):
    """the room's own light: dimmer with depth, each surface its share, the corners in shade (cool); and the night light"""
    for sn, k in (('back', 0.94), ('left', 0.80), ('right', 1.0), ('floor', 0.92), ('ceil', 0.86)):
        mk, A, B = r.S[sn]
        if sn in ('left', 'right'): z = A; e = np.minimum(B, r.h - B)
        elif sn == 'back': z = r.d + 0 * A; e = np.minimum(np.minimum(A, r.w - A), np.minimum(B, r.h - B))
        else: z = B; e = np.minimum(A, r.w - A)
        f = k * (1 - 0.28 * np.clip(z / r.d, 0, 1)) * (0.70 + 0.30 * np.clip(e / 0.35, 0, 1))
        r.rgb[mk] *= tint(f[mk]); r.a[mk] = np.where(r.a[mk] < 0, level * f[mk], r.a[mk])


def pic(r, sn, a, b, w, h, col, frame=hx('3a2c20')):
    r.put(sn, a - 0.05, b - 0.05, a + w + 0.05, b + h + 0.05, frame); r.put(sn, a, b, a + w, b + h, col); r.put(sn, a + w * .15, b + h * .15, a + w * .85, b + h * .5, col * 0.72)
    r.put(sn, a + w * .55, b + h * .55, a + w * .8, b + h * .8, col * 1.25)


def shelves(r, sn, a0, b0, a1, b1, rows, pal, rng, wood=WOOD, iw=(0.05, 0.12), a=None):
    r.put(sn, a0, b0, a1, b1, wood * 0.5, a=a); hgt = (b1 - b0) / rows
    for i in range(rows):
        zb = b0 + i * hgt; r.put(sn, a0, zb, a1, zb + 0.04, wood * 1.1); x = a0 + 0.05
        while x < a1 - 0.08:
            w = rng.uniform(*iw); h = (hgt - 0.06) * rng.uniform(0.5, 0.95); r.put(sn, x, zb + 0.04, min(x + w, a1 - 0.05), zb + 0.04 + h, pal[int(rng.integers(len(pal)))] * rng.uniform(0.8, 1.15), a=a); x += w + rng.uniform(0.0, 0.03)
    r.put(sn, a0, b0, a0 + 0.05, b1, wood); r.put(sn, a1 - 0.05, b0, a1, b1, wood); r.put(sn, a0, b1 - 0.05, a1, b1, wood)


def door(r, sn, a, col=hx('7a5233'), w=0.85, h=2.05):
    r.put(sn, a - 0.07, 0, a + w + 0.07, h + 0.07, col * 0.6); r.put(sn, a, 0, a + w, h, col)
    for pa, pb, pc, pd in ((.12, .15, .88, .95), (.12, 1.1, .88, 1.9)): r.put(sn, a + w * pa, pb, a + w * pc, pd, col * 0.80)
    r.put(sn, a + w * .84, 0.98, a + w * .93, 1.06, BRASS)


def block(r, sn, a0, a1, hgt, col, b0=0.0, top=None):
    """a piece of furniture against a wall: its front, the light on its top edge, its shade on the floor"""
    r.put(sn, a0, b0, a1, hgt, col); r.put(sn, a0, hgt - 0.06, a1, hgt, col * 1.3 if top is None else top)
    if b0 > 0.05: return
    if sn == 'back': r.mul('floor', a0 - 0.05, r.d - 0.8, a1 + 0.05, 99, 0.58)
    elif sn == 'left': r.mul('floor', -9, a0, 0.65, a1, 0.58)
    else: r.mul('floor', r.w - 0.65, a0, 99, a1, 0.58)


def lamp(r, x, z, s=0.20): r.mul('ceil', x - s * 3.5, z - s * 3.5, x + s * 3.5, z + s * 3.5, 1.18); r.put('ceil', x - s, z - s, x + s, z + s, WARM, a=1.0)
def rug(r, x0, z0, x1, z1, col): r.put('floor', x0, z0, x1, z1, col * 0.72); r.put('floor', x0 + .12, z0 + .12, x1 - .12, z1 - .12, col); r.put('floor', x0 + .3, z0 + .3, x1 - .3, z1 - .3, col * 1.15)
def win(r, sn, a, b, w, h): r.put(sn, a - .06, b - .06, a + w + .06, b + h + .06, CREAM); r.put(sn, a, b, a + w, b + h, DAY, a=0.9); r.put(sn, a + w / 2 - .02, b, a + w / 2 + .02, b + h, CREAM); r.put(sn, a, b + h * .55, a + w, b + h * .55 + .04, CREAM)
def stairs(r, sn, a0, n, col, step=0.28, rise=0.19, up=1):
    for i in range(n): x = a0 + up * i * step; r.put(sn, min(x, x + up * step), 0, max(x, x + up * step), (i + 1) * rise, col * (0.85 + 0.03 * (i % 2))); r.put(sn, min(x, x + up * step), (i + 1) * rise - 0.04, max(x, x + up * step), (i + 1) * rise, col * 1.3)
def plant(r, sn, a, rng, h=1.2):
    r.put(sn, a - .14, 0, a + .14, .32, hx('a8603c'))
    for _ in range(14): x = a + rng.uniform(-.3, .3); z = rng.uniform(.3, h); r.put(sn, x - .09, z - .12, x + .09, z + .12, hx('3f6b3a') * rng.uniform(.75, 1.3))


# ------------------------------------------------------------------ ten rooms upstairs (2.9 wide, 3.1 high, 3.6 deep)
def flat0(r, g):   # living room
    base(r, hx('c9b89a'), hx('8a6a48'), paper=(hx('bfae90'), 0.24)); rug(r, 0.5, 1.0, 2.4, 3.2, hx('8c3b33'))
    block(r, 'back', 0.45, 2.25, 0.85, hx('2f6266')); r.put('back', 0.45, 0.42, 2.25, 0.48, hx('245055'))
    for x in (0.6, 1.2, 1.75): r.put('back', x, 0.5, x + 0.4, 0.82, hx('d9a93c') if x == 1.2 else hx('3a7378'))
    pic(r, 'back', 0.6, 1.5, 0.7, 0.5, hx('7d9a86')); pic(r, 'back', 1.6, 1.4, 0.5, 0.7, hx('d9c27a'))
    r.put('back', 2.52, 0, 2.58, 1.5, hx('2b2620')); r.put('back', 2.38, 1.5, 2.72, 1.85, WARM, a=1.0)
    shelves(r, 'left', 1.5, 0, 3.3, 2.1, 5, BOOKS, g); door(r, 'right', 1.3); pic(r, 'right', 0.3, 1.5, 0.6, 0.45, hx('b5683c')); lamp(r, 1.45, 1.8)


def flat1(r, g):   # bedroom
    base(r, hx('a9b7c6'), hx('b5a48c'), boards=False, dado=(1.0, hx('93a3b4')))
    block(r, 'back', 0.55, 2.35, 1.25, hx('5a4030')); block(r, 'back', 0.6, 2.3, 0.62, hx('e9e4d6')); r.put('back', 0.6, 0.0, 2.3, 0.4, hx('7f8fae'))
    for x in (0.75, 1.55): r.put('back', x, 0.62, x + 0.6, 0.86, hx('f4f2ec'))
    block(r, 'back', 0.1, 0.5, 0.6, hx('6b4a30')); r.put('back', 0.2, 0.6, 0.4, 0.95, WARM, a=1.0)
    block(r, 'right', 1.4, 3.3, 2.25, hx('7a5a3c')); r.put('right', 2.33, 0.1, 2.37, 2.2, hx('4a3524')); pic(r, 'back', 1.1, 1.75, 0.7, 0.5, hx('d77fa1'))
    win(r, 'left', 1.2, 1.0, 1.1, 1.4); lamp(r, 1.45, 1.8, 0.16)


def flat2(r, g):   # kitchen
    base(r, hx('e6e0cf'), hx('d9d4c4'), tiles=(hx('6f7f86'), 0.45))
    r.put('back', 0, 0.9, 2.9, 1.5, lambda A, B: np.where((((A / 0.15) % 1 < 0.08) | ((B / 0.15) % 1 < 0.08))[..., None], hx('c9c2b0'), hx('f1eee4')))
    block(r, 'back', 0.0, 2.2, 0.9, hx('7d9a86'), top=hx('e9e4d6'))
    for x in np.arange(0.05, 2.15, 0.55): r.put('back', x, 0.08, x + 0.5, 0.8, hx('8aa893')); r.put('back', x + 0.42, 0.42, x + 0.46, 0.5, BRASS)
    for x in np.arange(0.0, 2.2, 0.55): r.put('back', x + 0.02, 1.55, x + 0.53, 2.3, hx('7d9a86')); r.put('back', x + 0.05, 1.58, x + 0.5, 2.27, hx('8aa893'))
    block(r, 'back', 2.25, 2.85, 1.85, hx('f1eee4')); r.put('back', 2.25, 1.15, 2.85, 1.18, hx('b9bdc0')); r.put('back', 2.3, 0.5, 2.33, 1.0, hx('9aa0a2'))
    for x, c in ((0.3, 'b53a2e'), (0.7, 'd9c27a'), (1.5, 'b9bdc0')): r.put('back', x, 0.9, x + 0.22, 1.12, hx(c))
    block(r, 'left', 1.2, 2.6, 0.78, hx('caa878')); shelves(r, 'right', 0.8, 1.2, 2.6, 2.2, 2, GOODS, g, wood=hx('caa878')); lamp(r, 1.45, 1.6)


def flat3(r, g):   # study
    base(r, hx('6f8a78'), hx('7a5233')); shelves(r, 'back', 0.15, 0, 2.75, 2.7, 7, BOOKS, g); rug(r, 0.6, 0.9, 2.3, 2.9, hx('d9a93c'))
    block(r, 'right', 1.0, 2.5, 0.78, hx('5a4030')); r.put('right', 1.4, 0.78, 1.55, 1.2, hx('2b2620')); r.put('right', 1.3, 1.2, 1.65, 1.4, hx('7dff9a') * 0.9, a=1.0)
    r.put('right', 2.0, 0.78, 2.35, 1.1, hx('4a5f8a')); pic(r, 'left', 0.8, 1.4, 0.9, 0.7, hx('d9c27a')); block(r, 'left', 2.2, 3.2, 1.0, hx('8c3b33')); lamp(r, 1.45, 1.8)


def flat4(r, g):   # dining room
    base(r, hx('a8544a'), hx('6b4a30'), dado=(0.95, CREAM)); block(r, 'back', 0.5, 2.4, 0.92, hx('4a3524')); pic(r, 'back', 0.9, 1.35, 1.1, 0.85, DAY * 0.9, frame=BRASS)
    for x in (0.7, 1.9): r.put('back', x, 0.92, x + 0.1, 1.25, BRASS); r.put('back', x - 0.02, 1.25, x + 0.12, 1.4, WARM, a=1.0)
    rug(r, 0.5, 0.8, 2.4, 3.0, hx('3f5f86')); r.put('floor', 0.8, 1.2, 2.1, 2.6, hx('e9e4d6')); r.mul('floor', 0.75, 2.6, 2.15, 2.75, 0.6)
    for z in (1.3, 2.1): block(r, 'left', z, z + 0.45, 0.95, hx('4a3524')); block(r, 'right', z, z + 0.45, 0.95, hx('4a3524'))
    door(r, 'right', 2.9 - 2.3, hx('efe9da'), 0.01); lamp(r, 1.45, 1.9, 0.3)


def flat5(r, g):   # office
    base(r, hx('b9bdc0'), hx('5f6a70'), boards=False, tiles=(hx('566066'), 0.6))
    for x in (0.15, 0.75): block(r, 'back', x, x + 0.55, 1.35, hx('8b9396')); [r.put('back', x + 0.04, b, x + 0.51, b + 0.26, hx('9aa3a6')) for b in (0.08, 0.4, 0.72, 1.04)]
    r.put('back', 1.6, 1.5, 2.6, 2.3, hx('b08a56')); [r.put('back', 1.65 + i * 0.3, 1.6 + (i % 2) * 0.3, 1.9 + i * 0.3, 1.85 + (i % 2) * 0.3, [CREAM, hx('e2c744'), hx('d77fa1')][i]) for i in range(3)]
    r.put('back', 0.5, 2.0, 0.85, 2.35, CREAM); r.put('back', 0.66, 2.16, 0.69, 2.3, hx('2b2620'))
    block(r, 'right', 1.0, 2.6, 0.76, hx('caa878')); r.put('right', 1.5, 0.76, 2.1, 1.25, hx('2b2620')); r.put('right', 1.55, 0.82, 2.05, 1.2, hx('7fb0e0'), a=0.95)
    block(r, 'left', 1.2, 2.0, 1.0, hx('2b2620')); plant(r, 'back', 2.6, g, 1.3); r.put('ceil', 0.9, 1.0, 2.0, 1.25, WARM, a=1.0); r.put('ceil', 0.9, 2.3, 2.0, 2.55, WARM, a=1.0)


def flat6(r, g):   # stair hall
    base(r, hx('d9cfa9'), hx('c9c2b0'), tiles=(hx('8c3b33'), 0.4), dado=(1.1, hx('8a9a7a'))); stairs(r, 'back', 0.3, 9, hx('7a5233'))
    r.put('back', 0.3, 0, 0.36, 2.9, hx('4a3524')); door(r, 'left', 1.4, hx('4a6a56')); door(r, 'right', 1.0, hx('4a6a56')); pic(r, 'right', 2.3, 1.5, 0.5, 0.6, hx('d9c27a'))
    for i in range(4): r.put('left', 0.4 + i * 0.18, 1.6, 0.46 + i * 0.18, 1.72, BRASS)
    r.put('left', 0.45, 0.9, 0.7, 1.62, hx('3f5f86')); lamp(r, 1.45, 1.6, 0.14)


def flat7(r, g):   # store room
    base(r, hx('b0a898'), hx('8f8b84'), boards=False, ceil=hx('c9c4b8'), skirt=hx('9a968c'))
    for x, w, h in ((0.1, 0.8, 0.7), (0.15, 0.6, 1.25), (0.95, 0.7, 0.55), (1.7, 0.9, 0.9), (1.8, 0.6, 1.5), (1.0, 0.6, 1.05)):
        block(r, 'back', x, x + w, h, hx('b08a56') * g.uniform(0.85, 1.1), b0=0.0 if h < 1.0 else h - 0.55); r.put('back', x + w * .3, h - 0.3, x + w * .7, h - 0.2, CREAM)
    shelves(r, 'left', 0.8, 0, 3.2, 2.2, 4, GOODS, g, wood=hx('8b8f91'), iw=(0.15, 0.35)); block(r, 'right', 1.0, 1.9, 1.3, hx('5f6a70')); r.put('right', 2.3, 0, 2.5, 1.9, hx('6b4a30'))
    lamp(r, 1.45, 1.8, 0.09)


def flat8(r, g):   # music room
    base(r, hx('d4b46a'), hx('6b4a30'), dado=(0.9, hx('b8964e'))); rug(r, 0.5, 0.9, 2.4, 3.0, hx('8c3b33'))
    block(r, 'back', 0.6, 2.15, 1.28, hx('2a2220')); r.put('back', 0.68, 0.72, 2.07, 0.80, hx('f4f2ec'))
    for x in np.arange(0.72, 2.05, 0.11): r.put('back', x, 0.76, x + 0.05, 0.80, hx('1a1614'))
    r.put('back', 1.0, 0.95, 1.75, 1.2, hx('efe9da')); block(r, 'back', 1.1, 1.65, 0.5, hx('8c3b33'))
    pic(r, 'back', 0.2, 1.7, 0.5, 0.65, hx('7d9a86')); pic(r, 'back', 2.2, 1.7, 0.5, 0.65, hx('3f5f86')); plant(r, 'left', 2.8, g, 1.5); block(r, 'right', 1.3, 2.6, 0.85, hx('3f5f86'))
    win(r, 'left', 0.9, 1.0, 1.0, 1.4); lamp(r, 1.45, 1.8, 0.24)


def flat9(r, g):   # studio
    base(r, hx('e9e6dc'), hx('caa878'))
    for _ in range(40): x, z = g.uniform(0.2, 2.7), g.uniform(0.5, 3.5); r.put('floor', x, z, x + g.uniform(.04, .14), z + g.uniform(.05, .2), GOODS[int(g.integers(len(GOODS)))])
    r.put('back', 1.05, 0, 1.11, 2.0, WOOD); r.put('back', 1.75, 0, 1.81, 2.0, WOOD); pic(r, 'back', 0.95, 0.9, 0.95, 1.1, hx('e2c744'), frame=CREAM)
    r.put('back', 1.1, 1.0, 1.5, 1.5, hx('b53a2e')); r.put('back', 1.4, 1.3, 1.8, 1.9, hx('3f5f86'))
    for i, c in enumerate(('7d9a86', 'd77fa1', '4a5f8a')): pic(r, 'back', 0.1 + (i % 2) * 0.35, 0.2 + i * 0.75, 0.5, 0.6, hx(c), frame=CREAM)
    shelves(r, 'right', 0.8, 0.9, 3.0, 2.0, 3, GOODS, g, wood=hx('caa878')); block(r, 'right', 0.8, 3.0, 0.85, hx('caa878')); win(r, 'left', 0.7, 0.8, 2.0, 1.8); plant(r, 'back', 2.5, g, 1.4); lamp(r, 1.45, 1.8)


# ------------------------------------------------------------------ ten shops (2.5 wide, 2.65 high, 5.0 deep)
def burnt(r, g, fallen):
    """a room after a fire: black walls with the plaster off in places, ash on the floor, a hole in the ceiling"""
    base(r, hx('3a322c'), hx('5d5a55'), boards=False, ceil=hx('1e1a17'), skirt=hx('2a2420'))
    for sn in WALLS:
        for _ in range(7):   # plaster fallen: the brick behind
            a = g.uniform(-0.3, 3.2); b = g.uniform(0.2, 2.6); r.put(sn, a, b, a + g.uniform(0.3, 0.9), b + g.uniform(0.25, 0.7), hx('6e4a3c') * g.uniform(0.6, 0.95))
        r.mul(sn, -9, -9, 99, 99, lambda A, B: 0.55 + 0.45 * np.clip(1.25 - B / 2.4, 0, 1))                 # soot thickens toward the ceiling
        r.mul(sn, -9, -9, 99, 99, lambda A, B: 0.82 + 0.18 * np.sin(A * 5.1 + B * 3.3) * np.sin(A * 1.7 - B * 2.9))
    for _ in range(40):      # ash and fallen bits on the floor
        a = g.uniform(0, r.w); b = g.uniform(0, r.d); q = g.uniform(0.08, 0.3); r.put('floor', a, b, a + q, b + q * 0.8, hx('8d8a84') * g.uniform(0.5, 1.1))
    for k in range(3 if fallen else 2):      # charred joists come down across the back wall
        a0 = g.uniform(0.2, r.w - 0.6); sl = g.uniform(-0.9, 0.9)
        r.mul('back', -9, -9, 99, 99, lambda A, B, a0=a0, sl=sl: np.where(np.abs(A - a0 - sl * B) < 0.07, 0.22, 1.0))
    hx0 = 0.5 if fallen else 1.0; r.put('ceil', hx0, 0.5, hx0 + (1.9 if fallen else 1.0), 2.3 if fallen else 1.6, hx('6f7b88'))      # the sky through the ceiling
    r.mul('floor', hx0 - 0.2, 0.3, hx0 + 2.2, 2.6, 1.35)
    if fallen:
        r.put('floor', 0.3, 0.6, r.w - 0.3, 2.9, hx('14110f')); r.put('floor', 0.3, 0.5, r.w - 0.3, 0.62, hx('5a4634')); block(r, 'back', 0.2, 1.3, 0.55, hx('4a433d'))
    else:
        block(r, 'back', 1.5, 2.6, 0.8, hx('1c1815')); block(r, 'left', 0.8, 1.9, 0.5, hx('26211d'))


def flat10(r, g): burnt(r, g, False)
def flat11(r, g): burnt(r, g, True)


def lamps3(r, n=3, s=0.16):
    for i in range(n): lamp(r, r.w / 2, 0.8 + i * (r.d - 1.4) / max(1, n - 1), s)


def shop0(r, g):   # cafe
    base(r, hx('c9a981'), hx('e6dcc0'), tiles=(hx('3a2c20'), 0.5), dado=(1.0, hx('5a4030')))
    r.put('back', 0.25, 1.45, 1.5, 2.25, hx('2a302c')); [r.put('back', 0.33, b, 0.33 + g.uniform(0.4, 1.0), b + 0.05, CREAM) for b in np.arange(1.55, 2.15, 0.13)]
    shelves(r, 'back', 1.6, 1.25, 2.35, 2.25, 3, BOTTLE, g, iw=(0.05, 0.09)); block(r, 'back', 0.15, 2.35, 1.05, WOOD, top=hx('caa878'))
    r.put('back', 1.65, 1.05, 2.15, 1.42, hx('b9bdc0')); r.put('back', 1.72, 1.1, 2.08, 1.25, hx('2b2620')); r.put('back', 0.4, 1.05, 0.9, 1.3, hx('d9e3e6')); [r.put('back', 0.45 + i * 0.15, 1.08, 0.55 + i * 0.15, 1.18, BREAD[i]) for i in range(3)]
    for z in (0.9, 2.2, 3.5):
        block(r, 'left', z, z + 0.7, 0.76, hx('7a5a3c'), top=hx('efe9da')); block(r, 'left', z - 0.25, z - 0.05, 0.9, hx('8c3b33')); block(r, 'left', z + 0.75, z + 0.95, 0.9, hx('8c3b33'))
        pic(r, 'left', z + 0.1, 1.45, 0.5, 0.4, hx('d9c27a')); pic(r, 'right', z + 0.2, 1.5, 0.45, 0.55, hx('7d9a86'))
    block(r, 'right', 0.6, 4.4, 0.5, hx('8c3b33')); r.put('right', 0.6, 0.5, 4.4, 1.0, hx('9c443a')); lamps3(r)


def shop1(r, g):   # bakery
    base(r, hx('efe2bd'), hx('caa878')); shelves(r, 'back', 0.15, 1.2, 2.35, 2.4, 3, BREAD, g, wood=hx('b08a56'), iw=(0.14, 0.26))
    block(r, 'back', 0.15, 2.35, 1.05, hx('d9e3e6'), top=hx('efe9da')); r.put('back', 0.15, 0, 2.35, 0.3, hx('b5683c'))
    for b in (0.4, 0.72): [r.put('back', x, b, x + 0.2, b + 0.14, BREAD[int(g.integers(4))]) for x in np.arange(0.25, 2.2, 0.26)]; r.put('back', 0.15, b - 0.04, 2.35, b, hx('9aa0a2'))
    shelves(r, 'left', 0.7, 0.9, 4.4, 2.2, 3, BREAD, g, wood=hx('b08a56'), iw=(0.18, 0.3)); block(r, 'left', 0.7, 4.4, 0.9, hx('b5683c'))
    for z in (0.8, 2.0, 3.2): block(r, 'right', z, z + 0.9, 1.0, hx('caa878')); [r.put('right', z + 0.08 + i * 0.27, 1.0, z + 0.3 + i * 0.27, 1.16, BREAD[i]) for i in range(3)]; pic(r, 'right', z + 0.15, 1.5, 0.6, 0.45, hx('e0b870'))
    lamps3(r)


def shop2(r, g):   # market
    base(r, hx('d9cfa9'), hx('b9b4a6'), tiles=(hx('8f8b84'), 0.5))
    for sn in ('left', 'right'):
        for i, (b, hgt) in enumerate(((0.0, 0.5), (0.5, 0.95), (0.95, 1.4))):
            r.put(sn, 0.5, b, 4.6, hgt, hx('b08a56') * (0.9 + 0.08 * i)); z = 0.55
            while z < 4.5:
                c = FRUIT[int(g.integers(len(FRUIT)))]; r.put(sn, z, b + 0.2, z + 0.42, hgt - 0.02, c * g.uniform(0.85, 1.1)); [r.put(sn, z + 0.03 + k * 0.1, hgt - 0.14, z + 0.1 + k * 0.1, hgt - 0.05, c * 1.25) for k in range(4)]; z += 0.47
        r.mul('floor', -9 if sn == 'left' else r.w - 0.7, 0.5, 0.7 if sn == 'left' else 99, 4.6, 0.6)
    shelves(r, 'back', 0.15, 1.1, 2.35, 2.35, 4, GOODS, g, iw=(0.07, 0.13)); block(r, 'back', 0.3, 2.2, 1.0, hx('7d9a86'), top=hx('efe9da')); r.put('back', 1.5, 1.0, 1.9, 1.3, hx('b9bdc0'))
    r.put('back', 0.5, 1.0, 0.9, 1.22, FRUIT[0]); lamps3(r)


def shop3(r, g):   # books
    base(r, hx('5f7a6a'), hx('7a5233')); rug(r, 0.5, 0.8, 2.0, 4.4, hx('8c3b33'))
    shelves(r, 'left', 0.4, 0, 4.8, 2.3, 6, BOOKS, g); shelves(r, 'right', 0.4, 0, 4.8, 2.3, 6, BOOKS, g); shelves(r, 'back', 0.1, 0, 1.4, 2.3, 6, BOOKS, g)
    door(r, 'back', 1.55, hx('4a3524')); block(r, 'back', 0.4, 1.3, 0.8, hx('5a4030'))
    for x in (0.45, 0.75, 1.0): r.put('back', x, 0.8, x + 0.24, 0.8 + g.uniform(0.08, 0.2), BOOKS[int(g.integers(8))])
    lamps3(r)


def shop4(r, g):   # pharmacy
    base(r, hx('e3efe9'), hx('f1f1ec'), tiles=(hx('b9c9c2'), 0.5), skirt=hx('4f9a78'))
    for sn in ('left', 'right'): shelves(r, sn, 0.5, 0.3, 4.7, 2.2, 5, PILLS, g, wood=hx('f4f2ec'), iw=(0.06, 0.12)); r.put(sn, 0.5, 0, 4.7, 0.3, hx('4f9a78'))
    shelves(r, 'back', 0.15, 1.15, 2.35, 2.3, 5, PILLS, g, wood=hx('f4f2ec'), iw=(0.05, 0.09)); block(r, 'back', 0.15, 2.35, 1.0, hx('f4f2ec')); r.put('back', 0.15, 0.55, 2.35, 0.75, hx('4f9a78'))
    r.put('back', 1.0, 2.33, 1.5, 2.55, hx('4f9a78'), a=1.0); r.put('back', 1.6, 1.0, 1.95, 1.3, hx('b9bdc0')); lamps3(r, 3, 0.2)


def shop5(r, g):   # barber
    base(r, hx('cfd8dc'), hx('f1f1ec'), tiles=(hx('2b2620'), 0.4), dado=(1.0, hx('24364f')))
    for z in (0.8, 2.1, 3.4):
        pic(r, 'left', z, 1.15, 0.8, 0.95, DAY, frame=hx('f4f2ec')); r.put('left', z - 0.05, 1.0, z + 0.85, 1.08, hx('caa878')); block(r, 'left', z + 0.15, z + 0.65, 1.05, hx('8c3b33')); r.put('left', z + 0.2, 0, z + 0.6, 0.35, hx('9aa0a2'))
        [r.put('left', z + 0.05 + i * 0.12, 1.08, z + 0.12 + i * 0.12, 1.22, PILLS[i + 1]) for i in range(3)]
    block(r, 'right', 0.7, 3.0, 0.48, hx('24364f')); r.put('right', 0.7, 0.48, 3.0, 0.95, hx('2f4a6a')); pic(r, 'right', 1.0, 1.45, 0.6, 0.75, hx('d9c27a')); pic(r, 'right', 2.1, 1.45, 0.6, 0.75, hx('b5483c')); block(r, 'right', 3.5, 4.5, 1.9, hx('f4f2ec'))
    door(r, 'back', 0.3, hx('f4f2ec')); r.put('back', 1.7, 0.9, 1.95, 2.0, lambda A, B: np.where((((A + B) / 0.18) % 1 < 0.33)[..., None], hx('b5483c'), np.where((((A + B) / 0.18) % 1 < 0.66)[..., None], hx('f4f2ec'), hx('3f5f86'))), a=0.9)
    lamps3(r)


def shop6(r, g):   # bar
    base(r, hx('3a2a2a'), hx('4a3524'), ceil=hx('5a4a44'), dado=(1.1, hx('2a1c1a')), skirt=hx('2a1c1a'))
    shelves(r, 'back', 0.15, 1.2, 2.35, 2.4, 4, BOTTLE, g, wood=hx('2a1c1a'), iw=(0.05, 0.08), a=0.95); r.put('back', 0.15, 1.14, 2.35, 1.2, hx('ffb060'), a=1.0)
    block(r, 'back', 0.1, 2.4, 1.1, hx('5a3324'), top=BRASS); [r.put('back', x, 0.12, x + 0.5, 0.95, hx('6b3f2c')) for x in np.arange(0.2, 2.3, 0.56)]
    for z in (0.8, 2.3): block(r, 'left', z, z + 1.2, 1.25, hx('7a2a26')); r.put('left', z + 0.1, 0.45, z + 1.1, 0.55, hx('5a1c1a')); r.put('left', z + 0.2, 1.6, z + 1.0, 1.75, hx('ffb060'), a=0.9)
    r.put('right', 1.0, 1.5, 2.6, 1.95, hx('ff5f8a'), a=1.0); r.put('right', 1.06, 1.56, 2.54, 1.89, hx('3a2a2a')); r.put('right', 1.2, 1.64, 2.4, 1.81, hx('ff8ab0'), a=1.0)
    for z in (0.9, 1.7, 2.5, 3.3): block(r, 'right', z, z + 0.3, 0.75, hx('2b2620'), top=hx('8c3b33'))
    pic(r, 'right', 3.4, 1.4, 0.7, 0.6, hx('d9a93c'), frame=BRASS); lamps3(r, 2, 0.11)


def shop7(r, g):   # clothes
    base(r, hx('e6dcd0'), hx('d9c8a8'))
    for sn in ('left', 'right'):
        r.put(sn, 0.6, 1.92, 4.5, 1.97, hx('9aa0a2')); z = 0.7
        while z < 4.4: w = g.uniform(0.12, 0.22); c = CLOTH[int(g.integers(len(CLOTH)))] * g.uniform(0.85, 1.1); r.put(sn, z, 1.92 - g.uniform(0.8, 1.2), z + w, 1.9, c); r.put(sn, z + w * .35, 1.9, z + w * .65, 1.96, hx('2b2620')); z += w + 0.03
        shelves(r, sn, 0.6, 2.05, 4.5, 2.45, 1, CLOTH, g, wood=hx('f4f2ec'), iw=(0.2, 0.35)); block(r, sn, 0.6, 4.5, 0.4, hx('f4f2ec'))
        for z in np.arange(0.8, 4.3, 0.5): r.put(sn, z, 0.4, z + 0.3, 0.52, hx('2b2620') if int(z * 2) % 2 else hx('8c3b33'))
    r.put('back', 0.2, 0, 1.2, 2.2, lambda A, B: hx('9c443a') * (0.85 + 0.15 * np.sin(A * 6.283 / 0.14))[..., None]); r.put('back', 0.15, 2.2, 1.25, 2.28, BRASS)
    pic(r, 'back', 1.5, 0.3, 0.75, 1.8, DAY, frame=BRASS); block(r, 'back', 1.45, 2.35, 0.0, hx('f4f2ec'))
    r.put('floor', 0.8, 2.6, 1.7, 3.6, hx('f4f2ec')); r.mul('floor', 0.75, 3.6, 1.75, 3.75, 0.6); [r.put('floor', 0.85 + i * 0.28, 2.7, 1.08 + i * 0.28, 3.5, CLOTH[i]) for i in range(3)]
    lamps3(r)


def shop8(r, g):   # bank
    base(r, hx('d9d1bd'), hx('e6e0cf'), tiles=(hx('5a6a5f'), 0.6), dado=(1.15, hx('b9b4a6')))
    block(r, 'back', 0.1, 2.4, 1.15, hx('23423a'), top=BRASS); [r.put('back', x, 0.15, x + 0.62, 1.0, hx('2f5a4e')) for x in np.arange(0.2, 2.3, 0.75)]
    for x in np.arange(0.2, 2.3, 0.75): r.put('back', x, 1.15, x + 0.62, 1.85, hx('cfe0e6'), a=0.85); r.put('back', x, 1.85, x + 0.62, 1.92, BRASS); r.put('back', x + 0.22, 1.15, x + 0.4, 1.3, hx('23423a'))
    r.put('back', 1.05, 2.05, 1.45, 2.45, CREAM); r.put('back', 1.23, 2.25, 1.27, 2.4, hx('2b2620')); r.put('back', 1.25, 2.23, 1.38, 2.27, hx('2b2620'))
    block(r, 'left', 1.0, 2.6, 1.0, hx('5a4030'), top=hx('23423a')); pic(r, 'left', 1.2, 1.5, 1.0, 0.6, hx('d9c27a'), frame=BRASS); pic(r, 'left', 3.2, 1.4, 0.7, 0.8, hx('7d9a86'), frame=BRASS)
    door(r, 'right', 3.4, hx('4a3524')); block(r, 'right', 0.8, 2.6, 0.48, hx('23423a')); r.put('right', 0.8, 0.48, 2.6, 0.9, hx('2f5a4e')); plant(r, 'right', 3.0, g, 1.4); lamp(r, 1.25, 2.4, 0.34)


def shop9(r, g):   # a hotel's or a theatre's lobby
    base(r, hx('8c3b33'), hx('5a2420'), boards=False, dado=(1.0, hx('5a4030')), paper=(hx('963f37'), 0.3)); rug(r, 0.3, 0.4, 2.2, 4.8, hx('b5483c'))
    block(r, 'back', 0.15, 1.5, 1.1, hx('5a4030'), top=BRASS); shelves(r, 'back', 0.2, 1.35, 1.45, 2.2, 4, [BRASS, hx('e6dcc0'), hx('8c3b33')], g, wood=hx('3a2c20'), iw=(0.06, 0.09)); r.put('back', 0.5, 1.1, 0.62, 1.35, BRASS); r.put('back', 0.42, 1.35, 0.7, 1.5, WARM, a=1.0)
    door(r, 'back', 1.6, hx('3a2c20'), 0.75); stairs(r, 'left', 4.6, 9, hx('7a5233'), up=-1); r.put('left', 2.0, 0, 4.6, 0.02, BRASS)
    block(r, 'right', 0.8, 2.4, 0.5, hx('2f6266')); r.put('right', 0.8, 0.5, 2.4, 1.0, hx('3a7378')); plant(r, 'right', 2.9, g, 1.5)
    for z in (1.0, 2.2, 3.6): pic(r, 'right', z, 1.5, 0.6, 0.7, [hx('d9c27a'), hx('7d9a86'), hx('3f5f86')][int(z) % 3], frame=BRASS)
    lamp(r, 1.25, 2.5, 0.36); lamp(r, 1.25, 0.9, 0.12); lamp(r, 1.25, 4.2, 0.12)


def paint(key, pw, ph, reg, rng, far):
    r = Room(pw, ph, reg['w_m'], reg['h_m'], reg['d_m'], far)
    globals()[('shop' if 'shop' in key else 'flat') + key.rsplit('_', 1)[1]](r, rng); light(r)
    return r
