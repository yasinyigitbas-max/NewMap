"""assetgen: the NEW kit's colour sheets, painted fresh by the tool (3 Dec 2026, Yasin: "nothing should come here from
that inefficient mess" - no pixel is taken from the old kit's textures, no tint from an old model).
    python tools/assetgen/ag_sheets.py [district] [signs]      (no argument: both)
Writes into assets/coronado_kit/textures_q/newkit/ - the new kit's ONLY texture folder:
    oldquarter_color.png + oldquarter_layout.json   the district sheet, 2048 x 2048, RGBA, ONE material for the district
    signs_a1_color.png   + signs_a1_layout.json     the sign sheet, 1024 x 1024, RGBA, its own material
One colour read a pixel: all relief is painted into the colour. The ALPHA is the night light: 0 = no glow, up to 1 = a
lit window pane or a neon tube (kit_one.gdshader adds glow x alpha at night from the same read).

The district sheet, top to bottom (sizes come from budgets.json: a bay is the 3 m module, a storey 3.3 m):
  F_*   facade storeys: a strip is ONE storey tall and EIGHT bays wide (24 m), every bay painted differently (blinds,
        curtains, lit or dark at night, stains); u wraps, so a whole storey of any front is one quad and a building
        chooses which bays it shows (its u offset). Windows above the ground floor live here, not in geometry.
  P_*   plain walls (party walls that rise above a neighbour, backs): a storey tall, 48 m wide.
  C_*   bands (u wraps): cornices, the sign band, the stall riser, awning canvas, coping, iron.
  G_*   cards for the ground floor, which is geometry: shop windows, door leaves, pier faces, the counter hatch, a lamp.
  S_*   flat swatches.
Each region in the layout json: kind tile | stretch | card | swatch, uv (v from the top), u_period_m, tile_m / h_m, and
for a facade strip the place of its painted windows in a bay (the builder hangs sills and hoods there)."""
import json, math, os, sys, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_budget, ag_fonts
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'assets', 'coronado_kit', 'textures_q', 'newkit')


# =================================================================== the district sheet's layout
SHOPS = ['cafe', 'bakery', 'market', 'books', 'pharmacy', 'barber', 'bar', 'clothes', 'bank', 'lobby']
FLATS = ['living room', 'bedroom', 'kitchen', 'study', 'dining room', 'office', 'stair hall', 'store room', 'music room', 'studio', 'burnt out', 'burnt out, the floor fallen']


def district_layout(name='oldquarter'):
    """where every region sits, from the table's module and storey. Pure arithmetic: no painting."""
    S = ag_budget.tex('district_sheet_px'); SH = ag_budget.tex('district_sheet_h_px'); mod = ag_budget.front('module_m'); st = ag_budget.front('storey_m')
    bay_px = S // 8; ppm = bay_px / mod                    # 8 bays across the sheet: 85.3 texels a metre at 2048
    R = {}; y = 0; G = 4                                    # G: gutter rows above and below every strip
    def strip(key, h_m, kind='stretch', period_bays=8, v_scale=1.0, **meta):
        nonlocal y
        h = int(round(h_m * ppm * v_scale)); y += G
        R[key] = dict(kind=kind, px=[0, y, S, y + h], uv=[0.0, y / SH, 1.0, (y + h) / SH], u_period_m=period_bays * mod, h_m=h_m, **meta)
        if kind == 'tile': R[key]['tile_m'] = h_m
        y += h + G
    win = dict(cx=mod / 2, w=1.15, z0=0.95, z1=2.70)
    strip('F_brick', st, 'tile', windows=[dict(win, head='flat')], about='red brick, sash windows, stone lintels and sills')
    strip('F_stucco', st, 'tile', windows=[dict(win, w=1.05, z1=2.80, head='arch')], about='cream stucco, arched windows with moulded surrounds')
    strip('F_green', st, 'tile', windows=[dict(win, cx=mod / 2 - 0.62, w=0.85, head='flat'), dict(win, cx=mod / 2 + 0.62, w=0.85, head='flat')], about='sage painted brick, paired windows, cream trim')
    strip('F_ochre', st, 'tile', windows=[dict(win, w=1.30, z0=0.85, z1=2.75, head='flat')], about='ochre render with painted pilaster strips, wide windows, shutters')
    strip('P_brick', st, 'tile', period_bays=16, v_scale=0.30, about='plain common brick: party walls and backs')
    strip('P_stucco', st, 'tile', period_bays=16, v_scale=0.30, about='plain patched render with a few small back windows')
    strip('C_cornice', 0.70, about='the top cornice: brackets, dentils, a shadowed soffit')
    strip('C_string', 0.35, about='a string course / the shopfront cornice')
    strip('C_fascia', 0.60, about='the sign band: a painted board with a frame (the words are on the sign sheet)')
    strip('C_riser', 0.50, about='the stall riser under a shop window: panelled wood')
    strip('C_awning', 0.75, period_bays=4, about='awning canvas: stripes run down the slope')
    strip('C_coping', 0.22, about='stone coping, sills, lintels')
    # the rooms behind the shop windows: ten shops in a row, each drawn as its room seen through the glass (kit_one.gdshader
    # moves it as the eye moves: one read, no second texture). A shop's room is chosen by what it sells, so it fits its sign.
    y += G; rooms = dict(far=0.5, shops=dict(origin=[4, y], pitch=[204, 0], tile=[196, 145], cols=10, count=10, half_m=[1.25, 1.325], centre_z=1.325, depth_m=5.0, first=32))
    for k, nm in enumerate(SHOPS):
        x0 = 4 + k * 204; R['I_shop_%d' % k] = dict(kind='room', px=[x0, y, x0 + 196, y + 145], uv=[x0 / S, y / SH, (x0 + 196) / S, (y + 145) / SH], w_m=2.5, h_m=2.65, d_m=5.0, about='the room of a shop: ' + nm)
    y += 145 + G
    # the card rows
    x = 0; y0 = y + G; row_h = 0
    def card(key, w_m, h_m, **meta):
        nonlocal x, y0, row_h
        w, h = int(round(w_m * ppm)), int(round(h_m * ppm))
        if x + w + 2 * G > S: x = 0; y0 += row_h + 2 * G; row_h = 0
        R[key] = dict(kind='card', px=[x + G, y0, x + G + w, y0 + h], uv=[(x + G) / S, y0 / SH, (x + G + w) / S, (y0 + h) / SH], w_m=w_m, h_m=h_m, **meta)
        x += w + 2 * G; row_h = max(row_h, h)
    for k in 'abc': card('G_door_' + k, ag_budget.size('door_clear_w_m'), ag_budget.size('door_clear_h_m'), about='a door leaf')
    for k in 'ab': card('G_pier_' + k, 0.50, 2.65, about='a pier face with its base and capital')
    card('G_hatch', 1.60, 1.25, about='a counter hatch: the serving window of a bakery or kiosk')
    for k in 'ab': card('G_gwin_' + k, 1.20, 1.60, about='a ground-floor house window with bars or a box')
    bx0 = x                                                 # (the small cards, with the swatches in a block under them)
    card('G_transom', 1.00, 0.40, about='the glass over a door')
    card('G_lamp', 0.30, 0.50, about='a wall lantern')
    card('G_plate', 0.40, 0.30, about='a blank plate: house number, bell')
    bx1 = x; by = y0 + int(round(0.50 * ppm)) + 2 * G
    card('R_roof', 1.5, 1.1, about='flat roofing: felt and gravel (stretched over a roof: it is not seen from the street)')
    card('G_rail', 2.10, 0.95, about='a balcony front: cast-iron balusters (no cut-out: the gaps are painted dark)')
    rooms['upper'] = dict(origin=[x + 4, y0], pitch=[128, 113], tile=[120, 105], cols=6, count=12, whole=10, burnt=[10, 11], half_m=[1.45, 1.55], centre_z=1.65, depth_m=3.6, first=0)
    for k, nm in enumerate(FLATS):      # the rooms behind the windows of the floors above: ten whole and two burnt out, two rows of six
        rx, ry = x + 4 + (k % 6) * 128, y0 + (k // 6) * 113
        R['I_room_%d' % k] = dict(kind='room', px=[rx, ry, rx + 120, ry + 105], uv=[rx / S, ry / SH, (rx + 120) / S, (ry + 105) / SH], w_m=2.9, h_m=3.1, d_m=3.6, about='a room upstairs: ' + nm)
    x += 768; row_h = max(row_h, 218); assert x <= S
    sw = ['S_trim', 'S_dark', 'S_iron', 'S_stone', 'S_wood', 'S_lobby', 'S_soffit', 'S_canvas', 'S_brick', 'S_stucco', 'S_green', 'S_ochre', 'S_metal', 'S_pave', 'S_glass', 'S_red']
    w = 28; sx = bx0
    for k in sw:
        if sx + w + 2 * G > bx1: sx = bx0; by += w + 2 * G
        R[k] = dict(kind='swatch', px=[sx + G, by, sx + G + w, by + w], uv_center=[(sx + G + w / 2) / S, (by + w / 2) / SH])
        sx += w + 2 * G; row_h = max(row_h, by + w - y0)
    used = y0 + row_h
    assert used <= S, 'the district sheet is full: %d rows of %d' % (used, S)
    # the damage rows under the 2048 (Yasin, 3 Dec: "add row"): what the damaged forms of every building are made of.
    # A rubble card (stretched over a heap's top) and five bands that do NOT run the whole width, so they do not wrap:
    # a face takes a piece of a band as long as itself (ag_front.uv, kind 'band').
    yb = S; R['D_rubble'] = dict(kind='card', px=[G, yb + G, G + 504, yb + G + 244], uv=[G / S, (yb + G) / SH, (G + 504) / S, (yb + G + 244) / SH], w_m=6.0, h_m=2.9,
                                 about='a rubble heap from above: brick, stone, timber and dust (tinted by the building\'s colour)')
    bx, bx1_ = 520, S - G
    def band(key, x0, x1, y, h_m, len_m, v_scale=1.0, tile=False, **meta):
        h = int(round(h_m * ppm * v_scale)); y += G
        R[key] = dict(kind='band', px=[x0, y, x1, y + h], uv=[x0 / S, y / SH, x1 / S, (y + h) / SH], len_m=len_m, h_m=h_m, **meta)
        if tile: R[key]['tile_m'] = h_m
        return y + h + G
    # the inner wall is what a blown-open building shows most: it has the block's whole width and 163 rows (49 texels a
    # metre upward, 85 along); under it two columns, each 12 m of band in 758 texels (63 a metre along, 85 across)
    y = band('D_inner', bx, bx1_, yb, st, (bx1_ - bx) / ppm, 0.58, tile=True, about='the inside of a wall laid open: plaster, paper, the lines of floors and partitions, soot')
    xm = (bx + bx1_) // 2
    ya = band('D_scree', bx, xm - G, y, 0.60, 12.0, about='the sloping side of a rubble heap')
    ya = band('D_beam', bx, xm - G, ya, 0.20, 12.0, about='charred timber')
    yc = band('D_edge', xm + G, bx1_, y, 0.40, 12.0, about='a broken wall seen in section: brick core, torn edge')
    yc = band('D_slab', xm + G, bx1_, yc, 0.30, 12.0, about='the broken edge of a floor: boards, joist ends, laths')
    y = max(ya, yc)
    assert y <= SH and yb + 252 <= SH, 'the damage rows are full: %d of %d' % (y, SH)
    return dict(name=name, image=name + '_color.png', size=[S, SH], texels_per_m=ppm, bay_px=bay_px, module_m=mod, storey_m=st, rows_used=used,
                alpha='night light: 0 none .. 1 a lit pane or tube', rooms=rooms, regions=R)


def write_layout(L):
    os.makedirs(OUT, exist_ok=True)
    json.dump(L, open(os.path.join(OUT, L['name'] + '_layout.json'), 'w'), indent=1)


# =================================================================== the painter's kit
def hx(s):
    s = s.lstrip('#'); return np.array([int(s[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


def rng_of(key): return np.random.default_rng(zlib.crc32(key.encode()))


def noise(h, w, cell, rng, octaves=3, wrap=True):
    """soft value noise 0..1 (mean 0.5), cell: the size of its largest blobs in pixels; wrap: it repeats across the width"""
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0
    for o in range(octaves):
        c = max(1.5, cell / 2 ** o); gw = max(2, int(round(w / c))); gh = max(2, int(round(h / c)))
        g = rng.random((gh, gw)).astype(np.float32)
        if wrap: g = np.concatenate([g[:, -2:], g, g[:, :2]], 1)
        a = np.asarray(Image.fromarray(g).resize((int(round(w * g.shape[1] / gw)), h), Image.BICUBIC))
        if wrap: off = int(round(2 * w / gw)); a = a[:, off:off + w]
        out += a[:, :w] * amp; tot += amp; amp *= 0.5
    return out / tot


COOL, WARMV = np.array([-0.22, -0.05, 0.20], np.float32), np.array([0.10, 0.03, -0.18], np.float32)


def tint(f):
    """a brightness change as a painter makes it: darker turns cool (toward blue-violet), lighter turns warm"""
    f = np.asarray(f, np.float32)[..., None]
    return np.where(f < 1, f * (1 + (1 - f) * COOL), f * (1 + (f - 1) * WARMV))


class Cv:
    """a region's canvas, worked in METRES (x right, z up from the region's foot), painted at twice the sheet's
    sharpness and shrunk at the end (smooth edges). rgb: the colour; a: the night light."""
    def __init__(s, px_w, px_h, w_m, h_m, ss=2):
        s.W, s.H = px_w * ss, px_h * ss; s.w, s.h = float(w_m), float(h_m); s.kx = s.W / s.w; s.kz = s.H / s.h; s.ss = ss
        s.rgb = np.zeros((s.H, s.W, 3), np.float32); s.a = np.zeros((s.H, s.W), np.float32)

    def win(s, x0, z0, x1, z1):
        j0 = max(0, int(math.floor(x0 * s.kx))); j1 = min(s.W, int(math.ceil(x1 * s.kx)))
        i0 = max(0, int(math.floor((s.h - z1) * s.kz))); i1 = min(s.H, int(math.ceil((s.h - z0) * s.kz)))
        X = (np.arange(j0, j1, dtype=np.float32) + 0.5) / s.kx; Z = s.h - (np.arange(i0, i1, dtype=np.float32) + 0.5) / s.kz
        return (slice(i0, i1), slice(j0, j1)), X[None, :], Z[:, None]

    def _cov(s, X, Z, x0, z0, x1, z1, op, m):
        cov = ((X >= x0) & (X < x1) & (Z >= z0) & (Z < z1)).astype(np.float32) * op
        return cov * m(X, Z) if m is not None else cov

    def put(s, x0, z0, x1, z1, col=None, a=None, op=1.0, m=None):
        """paint a box: col (a colour, or a function of X, Z), a (night light), m (a shape: function of X, Z -> 0..1)"""
        sl, X, Z = s.win(x0, z0, x1, z1)
        if X.size == 0 or Z.size == 0: return
        cov = s._cov(X, Z, x0, z0, x1, z1, op, m)
        if col is not None:
            c = col(X, Z) if callable(col) else np.asarray(col, np.float32)
            s.rgb[sl] += (c - s.rgb[sl]) * cov[..., None]
        if a is not None:
            av = a(X, Z) if callable(a) else a
            s.a[sl] += (av - s.a[sl]) * cov

    def mul(s, x0, z0, x1, z1, f, m=None):
        """darken or lighten a box: f a number or a function of X, Z"""
        sl, X, Z = s.win(x0, z0, x1, z1)
        if X.size == 0 or Z.size == 0: return
        cov = s._cov(X, Z, x0, z0, x1, z1, 1.0, m); fv = f(X, Z) if callable(f) else f
        s.rgb[sl] *= tint(1.0 + (fv - 1.0) * cov)

    def bevel(s, x0, z0, x1, z1, t=0.015, hi=1.14, lo=0.78, sunk=False):
        """a raised (or sunk) block: light on its top and left arris, shade on its bottom and right"""
        if sunk: hi, lo = lo, hi
        s.mul(x0, z1 - t, x1, z1, hi); s.mul(x0, z0, x0 + t, z1, (hi + 1) / 2)
        s.mul(x0, z0, x1, z0 + t, lo); s.mul(x1 - t, z0, x1, z1, (lo + 1) / 2)

    def shade_below(s, x0, x1, z, depth, f=0.62):
        """the cast shadow under a ledge at height z: darkest at the ledge, gone `depth` below"""
        s.mul(x0, z - depth, x1, z, lambda X, Z: f + (1 - f) * np.clip((z - Z) / depth, 0, 1) ** 0.7 + X * 0)

    def streaks(s, rng, x0, x1, z, n, length=(0.3, 1.2), width=(0.03, 0.14), f=(0.80, 0.93)):
        """rain streaks hanging from height z"""
        for _ in range(n):
            c = rng.uniform(x0, x1); w = rng.uniform(*width); ln = rng.uniform(*length); k = rng.uniform(*f)
            s.mul(c - w, z - ln, c + w, z, lambda X, Z, c=c, w=w, ln=ln, k=k: 1 - (1 - k) * np.clip(1 - np.abs(X - c) / w, 0, 1) * np.clip(1 - (z - Z) / ln, 0, 1))

    def tone(s, rng, cell_m, amount, octaves=3):
        s.rgb *= (1 - amount + 2 * amount * noise(s.H, s.W, cell_m * s.kx, rng, octaves))[..., None]

    def grain(s, rng, amount=0.014):
        """a little tooth, two sheet pixels wide (finer grain only flickers when the sheet is seen small)"""
        g = rng.random((s.H // 4 + 1, s.W // 4 + 1), dtype=np.float32).repeat(4, 0).repeat(4, 1)[:s.H, :s.W]
        s.rgb *= (1 + amount * (g * 2 - 1))[..., None]

    def dabs(s, rng, n, size, amount, blur=0.35):
        """the big layer: broad soft brush marks, lighter-warm and darker-cool, that repeat across the width"""
        q = 8; im = Image.new('L', (s.W // q, s.H // q), 128); d = ImageDraw.Draw(im)
        for _ in range(n):
            x, z = rng.uniform(0, s.W / q), rng.uniform(0, s.H / q); rx = rng.uniform(0.4, 1.0) * size * s.kx / q; rz = rx * rng.uniform(0.35, 0.9)
            v = int(128 + rng.choice([-1, 1]) * rng.uniform(40, 127))
            for dx in (-s.W / q, 0, s.W / q): d.ellipse([x + dx - rx, z - rz, x + dx + rx, z + rz], fill=v)
        im = im.filter(ImageFilter.GaussianBlur(blur * size * s.kx / q)).resize((s.W, s.H), Image.BICUBIC)
        s.rgb *= tint(1 + (np.asarray(im, np.float32) / 255 - 0.5) * 2 * amount)

    def chips(s, rng, x0, x1, z, n, up=False):
        """knocks along a stone arris: small dark bites with a light lip"""
        for _ in range(n):
            c = rng.uniform(x0, x1); w = rng.uniform(0.012, 0.04); h = rng.uniform(0.008, 0.02)
            s.mul(c, z - (0 if up else h), c + w, z + (h if up else 0), 0.62); s.mul(c, z - (0 if up else h) - 0.006, c + w, z - (0 if up else h), 1.12)

    def down(s):
        k = s.ss; rgba = np.concatenate([s.rgb, s.a[..., None]], 2).reshape(s.H // k, k, s.W // k, k, 4).mean((1, 3))
        return (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8)


def ell(cx, cz, rx, rz): return lambda X, Z: (((X - cx) / rx) ** 2 + ((Z - cz) / rz) ** 2 < 1).astype(np.float32)


# colours of the old quarter (flat, readable, a little warm)
STONE, STONE_D = hx('d9d1bd'), hx('a39c8d')
BRICKS = [hx('9a4e3b'), hx('8c4433'), hx('a85a42'), hx('7e4034'), hx('a0604a'), hx('8f5140')]
MORTAR = hx('b9ae9a')
STUCCO, SAGE, OCHRE, CREAM = hx('e6d6b0'), hx('9aae92'), hx('d4a456'), hx('eee6d0')
IRON, WOODC, PAINT = hx('23272a'), hx('7a5233'), hx('c9c5b8')
G0, G1 = hx('1c2630'), hx('5d7382')        # glass: its foot, its head (the sky in it)
WARM = hx('ffe6a8')


# =================================================================== walls
def wall_bricks(cv, rng, pal, mortar, bl=0.30, relief=1.0, joint=0.016):
    nc = 2 * int(round(cv.h / 0.103 / 2)); ch = cv.h / nc; nb = int(round(cv.w / bl)); bl = cv.w / nb
    X = (np.arange(cv.W, dtype=np.float32) + 0.5) / cv.kx; Z = cv.h - (np.arange(cv.H, dtype=np.float32) + 0.5) / cv.kz
    j = np.clip(np.floor(Z / ch).astype(int), 0, nc - 1)[:, None]; u = X[None, :] / bl + (j % 2) * 0.5; ui = np.floor(u).astype(int)
    i = ui % nb; fu = u - ui; fz = (Z / ch)[:, None] - j
    idx = rng.integers(0, len(pal), (nc, nb)); t = rng.random((nc, nb)).astype(np.float32)
    cl = noise(nc, nb, 7, rng, 2); t = 0.86 + 0.14 * t + 0.20 * (cl - 0.5)             # whole patches a little darker or lighter
    acc = rng.random((nc, nb)); t = np.where(acc < 0.035, t * 0.70, np.where(acc > 0.975, t * 1.16, t)).astype(np.float32)   # burnt and pale bricks
    col = np.asarray(pal, np.float32)[idx[j, i]] * t[j, i][..., None]
    mu, mz = joint / bl, joint / ch; px = 1.0 / (ch * cv.kz)
    col *= np.where(fz > 1 - 1.3 * px, 1 + 0.12 * relief, 1.0)[..., None]                       # light on each brick's top arris
    col *= np.where((fz >= mz) & (fz < mz + 1.6 * px), 1 - 0.16 * relief, 1.0)[..., None]       # shade at its foot
    mort = (fu < mu) | (fz < mz)
    cv.rgb[:] = np.where(mort[..., None], np.asarray(mortar, np.float32), col)
    return j, i, mort, nc, nb


def wall_render(cv, rng, base, cracks=6, patches=0.10):
    cv.rgb[:] = base; cv.dabs(rng, 46, 2.2, 0.07); cv.dabs(rng, 120, 0.5, 0.03, 0.25)
    for _ in range(int(cv.w / 5)):                           # old repairs: a newer, cleaner patch with a shaded lower edge
        x, z = rng.uniform(0.3, cv.w - 1.6), rng.uniform(0.2, cv.h - 0.9); w, h = rng.uniform(0.5, 1.3), rng.uniform(0.3, 0.7)
        cv.mul(x, z, x + w, z + h, 1 + patches * 0.6); cv.mul(x, z - 0.012, x + w, z, 0.90); cv.mul(x + w, z, x + w + 0.012, z + h, 0.93)
    im = Image.new('L', (cv.W, cv.H), 0); d = ImageDraw.Draw(im)
    for _ in range(cracks):
        x, z = rng.uniform(0, cv.W), rng.uniform(0, cv.H); pts = [(x, z)]
        for _k in range(int(rng.integers(4, 9))): x += rng.uniform(-14, 14); z += rng.uniform(8, 30); pts.append((x, z))
        d.line(pts, fill=255, width=2)
    cv.rgb *= (1 - 0.22 * np.asarray(im.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255.0)[..., None]


def weather(cv, rng, course=STONE, streaks=26, top_shade=0.16):
    """what every storey strip gets: mottling, a painted floor-line course across the seam (it is there even when the
    string course's geometry is dropped), its shadow, rain streaks, grain"""
    cv.dabs(rng, 40, 2.0, 0.06); cv.tone(rng, 0.35, 0.03, 2)
    cv.shade_below(0, cv.w, cv.h - 0.10, top_shade, 0.66)
    cv.streaks(rng, 0, cv.w, cv.h - 0.10, streaks)
    cv.streaks(rng, 0, cv.w, cv.h - 0.10, streaks // 3, (0.2, 0.7), (0.02, 0.07), (1.06, 1.14))      # lime washed out of the joints
    cv.put(0, cv.h - 0.10, cv.w, cv.h, col=course * 0.93); cv.mul(0, cv.h - 0.10, cv.w, cv.h - 0.075, 0.72)
    cv.put(0, 0, cv.w, 0.06, col=course); cv.mul(0, 0.045, cv.w, 0.06, 1.10)
    for x in np.arange(0, cv.w, 1.2): cv.mul(x, cv.h - 0.10, x + 0.012, cv.h, 0.80); cv.mul(x + 0.6, 0, x + 0.612, 0.06, 0.80)
    cv.chips(rng, 0, cv.w, cv.h - 0.10, 40, up=True); cv.chips(rng, 0, cv.w, 0.06, 30)


def rust(cv, rng, x, z, ln, w=0.03):
    cv.put(x - w, z - ln, x + w, z, col=hx('8a4a22'), m=lambda X, Z: 0.55 * np.clip(1 - np.abs(X - x) / w, 0, 1) * np.clip(1 - (z - Z) / ln, 0, 1) ** 1.4)


def flower_box(cv, rng, x0, x1, z):
    cv.put(x0, z, x1, z + 0.17, col=hx('5a4634')); cv.bevel(x0, z, x1, z + 0.17, 0.014); cv.shade_below(x0, x1, z, 0.05, 0.6)
    for _ in range(int((x1 - x0) * 40)): cv.put(x0, z, x1, z + 0.5, col=hx('3f6b3a') * rng.uniform(0.75, 1.3), m=ell(rng.uniform(x0 + 0.03, x1 - 0.03), z + rng.uniform(0.17, 0.30), 0.05, 0.05))
    for _ in range(int((x1 - x0) * 18)): cv.put(x0, z, x1, z + 0.5, col=[hx('c9433a'), hx('e8c84a'), hx('e7e2d8'), hx('d77fa1')][int(rng.integers(0, 4))], m=ell(rng.uniform(x0 + 0.03, x1 - 0.03), z + rng.uniform(0.20, 0.34), 0.022, 0.022))


def wall_things(cv, rng, r, pipe=IRON * 1.5):
    """the middle layer: what a street wall carries besides windows. Each bay gets its own, so no two bays match."""
    mod = cv.w / 8; h = cv.h; wn = r['windows'][0]
    for b in (1, 5):                                          # a rain pipe just inside the bay line, its clips, its shadow
        x = b * mod + 0.13
        cv.mul(x + 0.09, 0, x + 0.125, h, 0.74); cv.put(x, 0, x + 0.09, h, col=pipe); cv.mul(x, 0, x + 0.025, h, 1.35); cv.mul(x + 0.065, 0, x + 0.09, h, 0.70)
        for z in (0.55, 1.65, 2.75): cv.put(x - 0.03, z, x + 0.12, z + 0.045, col=pipe * 0.8); cv.mul(x - 0.03, z - 0.02, x + 0.12, z, 0.7); rust(cv, rng, x + 0.045, z, rng.uniform(0.2, 0.5), 0.05)
    for b in (0, 3, 6):                                       # iron tie plates: the ends of the floor's rods
        for dx in (0.42, mod - 0.42):
            x = b * mod + dx; z = 0.34
            cv.mul(x - 0.08, z - 0.12, x + 0.12, z + 0.08, 0.68, m=ell(x + 0.02, z - 0.02, 0.085, 0.085))            # a round plate, its shadow, its bolt
            cv.put(x - 0.1, z - 0.1, x + 0.1, z + 0.1, col=IRON * 1.4, m=ell(x, z, 0.08, 0.08)); cv.mul(x - 0.1, z - 0.1, x + 0.1, z + 0.1, 1.5, m=ell(x - 0.02, z + 0.025, 0.035, 0.03))
            cv.put(x - 0.1, z - 0.1, x + 0.1, z + 0.1, col=IRON * 0.8, m=ell(x, z, 0.022, 0.022)); rust(cv, rng, x, z - 0.07, rng.uniform(0.15, 0.3))
    b = 4; z = h - 0.34                                       # a cable slung across two bays, a junction box, a wall lamp's old bracket
    for k in range(60):
        x0 = b * mod + 0.25 + k * (2 * mod - 0.5) / 60; x1 = x0 + (2 * mod - 0.5) / 60 + 0.005; sag = 0.10 * math.sin(math.pi * k / 60)
        cv.put(x0, z - sag, x1, z - sag + 0.014, col=IRON); cv.mul(x0, z - sag - 0.02, x1, z - sag - 0.006, 0.80)
    cv.put(b * mod + 0.18, z - 0.10, b * mod + 0.32, z + 0.06, col=hx('8b8f91')); cv.bevel(b * mod + 0.18, z - 0.10, b * mod + 0.32, z + 0.06, 0.012); cv.mul(b * mod + 0.32, z - 0.12, b * mod + 0.345, z + 0.04, 0.7)
    for b in (2, 7):                                          # an air brick low in the wall, soot above it
        x = b * mod + 0.30; z = 0.22
        cv.put(x, z, x + 0.24, z + 0.17, col=hx('3a3632')); cv.bevel(x - 0.015, z - 0.015, x + 0.255, z + 0.185, 0.015, sunk=True)
        for zz in np.arange(z + 0.02, z + 0.16, 0.035): cv.mul(x + 0.01, zz, x + 0.23, zz + 0.014, 1.7)
        cv.mul(x - 0.03, z + 0.17, x + 0.27, z + 0.60, lambda X, Z: 1 - 0.20 * np.clip(1 - (Z - z - 0.17) / 0.43, 0, 1) + X * 0)
    for b in (3, 6):                                          # flowers on two sills
        for w_ in r['windows'][:1]: flower_box(cv, rng, b * mod + w_['cx'] - w_['w'] / 2, b * mod + w_['cx'] + w_['w'] / 2, w_['z0'])


# =================================================================== windows of the upper floors
def pane(cv, rng, x0, z0, x1, z1, inside, lit, m=None, cc=None):
    """the glass of a window and what stands behind it. lit 0..1: how bright it is at night (the sheet's alpha)."""
    w, h = x1 - x0, z1 - z0; cc = CREAM if cc is None else cc
    def sky(X, Z):
        t = np.clip((Z - z0) / h, 0, 1)[..., None]; d = (X - x0) / w - (Z - z0) / h * 0.55
        refl = (np.clip(1 - np.abs(d - 0.18) / 0.07, 0, 1) * 0.10 + np.clip(1 - np.abs(d + 0.22) / 0.03, 0, 1) * 0.06)[..., None]
        return G0 + (G1 - G0) * t ** 1.6 + refl
    cv.put(x0, z0, x1, z1, col=sky, a=0.80 * lit, m=m)
    folds = lambda c, per: (lambda X, Z: c * (0.84 + 0.16 * np.sin(X * 6.283 / per) + Z * 0)[..., None])
    if inside == 'curtains':
        f = rng.uniform(0.20, 0.36)
        for a, b in ((x0, x0 + w * f), (x1 - w * f, x1)): cv.put(a, z0, b, z1, col=folds(cc, 0.075), a=0.58 * lit, m=m)
        cv.mul(x0 + w * f, z0, x0 + w * f + 0.02, z1, 0.75, m=m)
    elif inside == 'blind':
        zb = z1 - h * rng.uniform(0.30, 0.72)
        cv.put(x0, zb, x1, z1, col=cc * 0.97, a=0.95 * lit, m=m); cv.put(x0, zb, x1, zb + 0.025, col=cc * 0.70, a=0.5 * lit, m=m)
        cv.mul(x0, zb - 0.04, x1, zb, 0.72, m=m)
    elif inside == 'venetian':
        slat = lambda X, Z: (np.sin(Z * 6.283 / 0.055) > -0.2).astype(np.float32) + X * 0
        cv.put(x0, z0, x1, z1, col=lambda X, Z: hx('cfcabd') * (0.62 + 0.38 * slat(X, Z))[..., None], a=lambda X, Z: lit * (0.35 + 0.5 * slat(X, Z)), m=m)
    elif inside == 'net':
        cv.put(x0, z0, x1, z1, col=folds(hx('e9e6dc'), 0.05), a=0.88 * lit, op=0.78, m=m)
    elif inside == 'plant':
        c = x0 + w * rng.uniform(0.3, 0.7)
        for _ in range(7):
            cv.put(x0, z0, x1, z1, col=hx('3f6b3a') * rng.uniform(0.8, 1.25), a=0.25 * lit, m=lambda X, Z, e=ell(c + rng.uniform(-0.16, 0.16), z0 + rng.uniform(0.18, 0.42), 0.07, 0.10), m0=m: e(X, Z) * (m0(X, Z) if m0 else 1))
        cv.put(c - 0.08, z0, c + 0.08, z0 + 0.14, col=hx('a8603c'), a=0.2 * lit, m=m)
    elif inside == 'half':
        cv.put(x0, z0, x0 + w * 0.42, z1, col=folds(cc, 0.075), a=0.58 * lit, m=m)
    if lit > 0.5 and inside in ('curtains', 'plant', 'half', 'dark'):   # the room's lamp, seen through the glass
        e = ell(x0 + w * rng.uniform(0.35, 0.65), z1 - h * 0.22, 0.10, 0.07)
        cv.put(x0, z0, x1, z1, col=WARM, a=1.0, m=lambda X, Z: e(X, Z) * (m(X, Z) if m else 1))


def window(cv, rng, cx, w, z0, z1, head, st, inside, lit, cc=None):
    """one painted window with its depth: surround, sill and its shadow, the reveal (dark head and left side, lit
    right side), the sash set back with the head's shadow across it, glass, bars. st: the strip's style."""
    x0, x1 = cx - w / 2, cx + w / 2; wall, stone, sash = st['wall'], st.get('stone', STONE), st['sash']
    arch = head == 'arch'; r = w / 2; zc = z1 - r
    def M(q):
        def f(X, Z):
            a = (X >= x0 + q) & (X < x1 - q) & (Z >= z0 + q)
            if arch: return (a & ((Z < zc) | ((X - cx) ** 2 + (Z - zc) ** 2 < (r - q) ** 2))).astype(np.float32)
            return (a & (Z < z1 - q)).astype(np.float32)
        return f
    sur = st['surround']; B = (x0 - 0.4, z0 - 0.4, x1 + 0.4, z1 + 0.5)
    if sur == 'lintel':       # brick: a stone lintel with a keystone, cut joints
        cv.put(x0 - 0.14, z1, x1 + 0.14, z1 + 0.24, col=stone); cv.bevel(x0 - 0.14, z1, x1 + 0.14, z1 + 0.24)
        for x in np.arange(x0 - 0.14 + 0.2, x1 + 0.12, 0.2): cv.mul(x, z1, x + 0.012, z1 + 0.24, 0.82)
        cv.put(cx - 0.08, z1 - 0.01, cx + 0.08, z1 + 0.27, col=stone * 1.05); cv.bevel(cx - 0.08, z1 - 0.01, cx + 0.08, z1 + 0.27)
        cv.shade_below(x0 - 0.14, x1 + 0.14, z1 + 0.0, 0.0001)
    elif sur == 'mould':      # stucco: a moulded band round the arch, a keystone, impost blocks
        cv.put(*B, col=stone * 1.04, m=lambda X, Z: M(-0.14)(X, Z) * (Z > z0)); cv.put(*B, col=stone * 0.86, m=lambda X, Z: M(-0.05)(X, Z) * (Z > z0))
        cv.mul(*B, 1.10, m=lambda X, Z: (M(-0.14)(X, Z) - M(-0.125)(X, Z)) * (Z > zc) * (X < cx + 0.2))
        for s_ in (-1, 1): cv.put(cx + s_ * (r + 0.07) - 0.11, zc - 0.06, cx + s_ * (r + 0.07) + 0.11, zc + 0.05, col=stone * 1.03); cv.bevel(cx + s_ * (r + 0.07) - 0.11, zc - 0.06, cx + s_ * (r + 0.07) + 0.11, zc + 0.05, 0.012)
        cv.put(cx - 0.09, z1 - 0.03, cx + 0.09, z1 + 0.22, col=stone * 1.06); cv.bevel(cx - 0.09, z1 - 0.03, cx + 0.09, z1 + 0.22)
    elif sur == 'trim':       # painted brick: a flat casing and a small cap
        cv.put(x0 - 0.10, z0 - 0.02, x1 + 0.10, z1 + 0.10, col=stone); cv.bevel(x0 - 0.10, z0 - 0.02, x1 + 0.10, z1 + 0.10, 0.012)
        cv.put(x0 - 0.16, z1 + 0.10, x1 + 0.16, z1 + 0.20, col=stone * 1.04); cv.bevel(x0 - 0.16, z1 + 0.10, x1 + 0.16, z1 + 0.20, 0.012); cv.shade_below(x0 - 0.16, x1 + 0.16, z1 + 0.10, 0.07, 0.70)
    elif sur == 'shutters':   # render: a stone casing and louvred shutters
        cv.put(x0 - 0.09, z0 - 0.02, x1 + 0.09, z1 + 0.14, col=stone); cv.bevel(x0 - 0.09, z0 - 0.02, x1 + 0.09, z1 + 0.14, 0.012)
        sc = st['shutter'] * rng.uniform(0.85, 1.12); sw = 0.46
        for a in (x0 - 0.09 - sw, x1 + 0.09):
            cv.mul(a + 0.03, z0 - 0.03, a + sw + 0.03, z1 - 0.01, 0.80)                                    # its shadow on the wall
            cv.put(a, z0, a + sw, z1, col=lambda X, Z: sc * (0.80 + 0.26 * (np.sin(Z * 6.283 / 0.06) > 0) + X * 0)[..., None])
            cv.put(a, z0, a + sw, z0 + 0.05, col=sc); cv.put(a, z1 - 0.05, a + sw, z1, col=sc); cv.put(a, (z0 + z1) / 2 - 0.03, a + sw, (z0 + z1) / 2 + 0.03, col=sc)
            cv.put(a, z0, a + 0.04, z1, col=sc); cv.put(a + sw - 0.04, z0, a + sw, z1, col=sc); cv.bevel(a, z0, a + sw, z1, 0.012)
    # the sill (stone), the shadow under it, the dirt that runs from its ends
    cv.put(x0 - 0.10, z0 - 0.10, x1 + 0.10, z0, col=stone * 1.02); cv.mul(x0 - 0.10, z0 - 0.022, x1 + 0.10, z0, 1.12); cv.mul(x0 - 0.10, z0 - 0.10, x1 + 0.10, z0 - 0.08, 0.80)
    cv.shade_below(x0 - 0.08, x1 + 0.12, z0 - 0.10, 0.13, 0.66)
    cv.streaks(rng, x0 - 0.10, x1 + 0.10, z0 - 0.10, 5, (0.25, 0.80), (0.02, 0.06), (0.80, 0.92))
    for e in (x0 - 0.09, x1 + 0.09): cv.streaks(rng, e - 0.01, e + 0.01, z0 - 0.10, 1, (0.5, 0.85), (0.03, 0.05), (0.72, 0.80))
    # the reveal: the wall's thickness, dark under the head and on the left, lit on the right and on the inner sill
    cv.put(*B, col=wall * 0.50, m=M(0)); cv.put(x1 - 0.075, z0, x1, z1, col=wall * 0.98, m=M(0)); cv.put(x0, z0, x1, z0 + 0.055, col=stone * 1.06, m=M(0))
    q = 0.075; cv.put(*B, col=sash, m=M(q))
    cv.mul(*B, 0.72, m=lambda X, Z: M(q)(X, Z) - M(q + 0.03)(X, Z) * ((X > x0 + q + 0.03) | (Z < z1 - 0.3)))   # the frame's shaded outer edge
    if not arch: cv.mul(x0 + q, z1 - q - 0.13, x1 - q, z1 - q, lambda X, Z: 0.60 + 0.40 * np.clip((z1 - q - Z) / 0.13, 0, 1) + X * 0)   # the head's shadow on the sash
    else: cv.mul(*B, 0.68, m=lambda X, Z: (M(q)(X, Z) - M(q + 0.09)(X, Z)) * (Z > zc))
    g = q + 0.055; cv.put(*B, col=G0, m=M(g)); pane(cv, rng, x0 + g, z0 + g, x1 - g, z1 - g, inside, lit, M(g), cc)
    if not arch: cv.mul(x0 + g, z1 - g - 0.10, x1 - g, z1 - g, lambda X, Z: 0.55 + 0.45 * np.clip((z1 - g - Z) / 0.10, 0, 1) + X * 0)
    cv.mul(x0 + g, z0 + g, x0 + g + 0.045, z1 - g, 0.72, m=M(g))                                            # the left jamb's shadow on the glass
    # bars
    def bar(a0, b0, a1, b1):
        cv.put(a0, b0, a1, b1, col=sash, a=0.0, m=M(q))
        if a1 - a0 > b1 - b0: cv.mul(a0, b1 - 0.012, a1, b1, 1.08, m=M(q)); cv.mul(a0, b0 - 0.02, a1, b0, 0.66, m=M(g))
        else: cv.mul(a1, b0, a1 + 0.015, b1, 0.74, m=M(g))
    bars = st.get('bars', 'sash'); zm = z0 + (z1 - z0) * 0.48
    if bars in ('sash', 'six'): bar(x0 + q, zm - 0.028, x1 - q, zm + 0.028)
    if bars == 'six':
        for k in (1, 2): bar(x0 + q + (w - 2 * q) * k / 3 - 0.015, z0 + q, x0 + q + (w - 2 * q) * k / 3 + 0.015, z1 - q)
    if bars == 'cross':
        bar(cx - 0.025, z0 + q, cx + 0.025, z1 - q); bar(x0 + q, z1 - q - (z1 - z0) * 0.30, x1 - q, z1 - q - (z1 - z0) * 0.30 + 0.04)
    if bars == 'casement':
        bar(cx - 0.03, z0 + q, cx + 0.03, z1 - q)
        for k in (1, 2, 3): bar(x0 + q, z0 + q + (z1 - z0 - 2 * q) * k / 4 - 0.012, x1 - q, z0 + q + (z1 - z0 - 2 * q) * k / 4 + 0.012)
    if lit > 0:   # the room's light on the sill and the right reveal
        cv.put(x0, z0, x1, z0 + 0.055, a=0.16 * lit, m=M(0)); cv.put(x1 - 0.075, z0, x1, z1, a=0.10 * lit, m=M(0))


INSIDES = [('curtains', 1.0), ('dark', 0.0), ('blind', 0.9), ('net', 0.0), ('plant', 0.0), ('half', 0.75), ('venetian', 0.85), ('dark', 0.3),
           ('net', 0.8), ('curtains', 0.0), ('dark', 0.0), ('blind', 0.0), ('curtains', 0.9), ('venetian', 0.0), ('plant', 0.85), ('half', 0.0)]
CURTAINS = [hx('e8dfc6'), hx('b9524a'), hx('7d9a86'), hx('d8b46a'), hx('8a93b0'), hx('e6e2d6')]


def storey(cv, rng, r, st, shift=0):
    """the eight bays of a storey strip, each window with its own inside and its own night"""
    mod = cv.w / 8; k = 0
    for b in range(8):
        for wn in r['windows']:
            ins, lit = INSIDES[(b * 3 + k + shift) % len(INSIDES)]; k += 1
            window(cv, rng, b * mod + wn['cx'], wn['w'], wn['z0'], wn['z1'], wn['head'], st, ins, lit, CURTAINS[int(rng.integers(0, len(CURTAINS)))])


def F_brick(cv, rng, r):
    wall_bricks(cv, rng, BRICKS, MORTAR); weather(cv, rng)
    storey(cv, rng, r, dict(wall=BRICKS[0], sash=hx('ece9df'), surround='lintel', bars='sash'))
    wall_things(cv, rng, r); cv.grain(rng)


def F_stucco(cv, rng, r):
    wall_render(cv, rng, STUCCO); weather(cv, rng, course=hx('f1e9d2'))
    mod = cv.w / 8
    for b in range(8):   # a faint rusticated joint line each side of the bay: the stucco is ruled like stone
        for z in np.arange(0.06, cv.h - 0.12, 0.44): cv.mul(b * mod, z, b * mod + 0.42, z + 0.014, 0.84); cv.mul((b + 1) * mod - 0.42, z, (b + 1) * mod, z + 0.014, 0.84)
        cv.mul(b * mod + 0.42, 0.06, b * mod + 0.434, cv.h - 0.10, 0.86); cv.mul((b + 1) * mod - 0.434, 0.06, (b + 1) * mod - 0.42, cv.h - 0.10, 0.86)
    storey(cv, rng, r, dict(wall=STUCCO, stone=hx('f3ecd8'), sash=hx('5b4636'), surround='mould', bars='casement'), 5)
    wall_things(cv, rng, r, hx('6b6a60')); cv.grain(rng)


def F_green(cv, rng, r):
    j, i, mort, nc, nb = wall_bricks(cv, rng, [SAGE, SAGE * 0.96, SAGE * 1.04, SAGE * 0.93], SAGE * 0.80, relief=0.8)
    # paint gone brick by brick, in a few worn places: the red brick shows, each chip eaten in from the brick's edges
    gone = (noise(nc, nb, 9, rng, 2) > 0.64) & (rng.random((nc, nb)) < 0.55); eat = noise(cv.H, cv.W, 0.05 * cv.kx, rng, 2) > 0.42
    chip = gone[j, i] & eat & ~mort
    cv.rgb[:] = np.where(chip[..., None], BRICKS[0] * (0.85 + 0.3 * noise(cv.H, cv.W, 0.3 * cv.kx, rng, 1))[..., None], cv.rgb)
    weather(cv, rng, course=CREAM)
    storey(cv, rng, r, dict(wall=SAGE, stone=CREAM, sash=hx('f0ede2'), surround='trim', bars='six'), 9)
    wall_things(cv, rng, r, hx('ded8c4')); cv.grain(rng)


def F_ochre(cv, rng, r):
    wall_render(cv, rng, OCHRE, cracks=9, patches=0.07); weather(cv, rng, course=hx('ead9b0'))
    mod = cv.w / 8
    for b in range(8):   # painted pilaster strips on the bay lines
        cv.put(b * mod - 0.15, 0.06, b * mod + 0.15, cv.h - 0.10, col=hx('ead9b0'), op=0.9); cv.bevel(b * mod - 0.15, 0.06, b * mod + 0.15, cv.h - 0.10, 0.014)
        cv.put(cv.w - 0.15 if b == 0 else 0, 0.06, cv.w if b == 0 else 0, cv.h - 0.10, col=hx('ead9b0'), op=0.9)
    storey(cv, rng, r, dict(wall=OCHRE, stone=hx('efe3c4'), sash=hx('f1eee3'), surround='shutters', shutter=hx('2f6266'), bars='cross'), 2)
    wall_things(cv, rng, r, hx('7a5a3c')); cv.grain(rng)


def P_brick(cv, rng, r):
    wall_bricks(cv, rng, [b * 0.86 for b in BRICKS], MORTAR * 0.9, bl=0.40, relief=0.6, joint=0.024)
    cv.tone(rng, 3.0, 0.10); cv.streaks(rng, 0, cv.w, cv.h, 60, (0.5, 2.5), (0.05, 0.3), (0.82, 0.94))
    for _ in range(5):   # a ghost of an old painted advert, a patch of newer brick
        x = rng.uniform(0, cv.w - 4); cv.mul(x, 0.4, x + rng.uniform(1.5, 3.5), cv.h - 0.5, rng.uniform(0.86, 1.12))
    cv.grain(rng)


def P_stucco(cv, rng, r):
    wall_render(cv, rng, STUCCO * 0.90, cracks=14, patches=0.12)
    cv.streaks(rng, 0, cv.w, cv.h, 70, (0.5, 2.8), (0.05, 0.3), (0.80, 0.93))
    st = dict(wall=STUCCO * 0.9, stone=STONE, sash=hx('d8d4c8'), surround='none', bars='cross')
    for i, x in enumerate(np.arange(4.5, cv.w, 9.0)): window(cv, rng, x, 0.7, 1.3, 2.3, 'flat', st, 'dark' if i % 2 else 'blind', 0.7 if i % 3 == 0 else 0.0)
    cv.grain(rng)


# =================================================================== the damage rows (the damaged forms of a building)
ASH, CHAR, DUST = hx('8d8a84'), hx('2b2622'), hx('b5ab99')


def lumps(cv, rng, n, size, pal, z0=0.0, z1=None, long=1.0):
    """n broken pieces: each a block with a lit top-left lip, a cool shade at its lower right and a contact shadow"""
    z1 = cv.h if z1 is None else z1
    for _ in range(n):
        w = rng.uniform(*size) * rng.uniform(1.0, long); h = rng.uniform(*size) * 0.62; x = rng.uniform(-w, cv.w); z = rng.uniform(z0 - h * 0.3, z1 - h * 0.6)
        c = pal[rng.integers(len(pal))] * rng.uniform(0.82, 1.12)
        cv.mul(x + 0.02, z - 0.035, x + w + 0.035, z + h - 0.02, 0.60)
        cv.put(x, z, x + w, z + h, col=c); cv.mul(x, z + h * 0.72, x + w, z + h, 1.14); cv.mul(x + w * 0.78, z, x + w, z + h * 0.72, 0.80); cv.mul(x, z, x + w, z + h * 0.16, 0.74)


def D_rubble(cv, rng, r):
    cv.rgb[:] = DUST * 0.80; cv.tone(rng, 1.4, 0.22); cv.dabs(rng, 26, 1.2, 0.16)
    mix_ = [STONE * 0.92, DUST, ASH, STONE_D, BRICKS[0] * 1.05, BRICKS[2], ASH * 0.8, STONE]
    lumps(cv, rng, 620, (0.05, 0.11), mix_)
    lumps(cv, rng, 190, (0.13, 0.26), mix_, long=1.6)
    for _ in range(10):   # timbers lying in it
        x = rng.uniform(-0.5, cv.w - 0.5); z = rng.uniform(0.1, cv.h - 0.2); ln = rng.uniform(0.9, 2.2); t = rng.uniform(0.07, 0.12)
        cv.mul(x + 0.02, z - 0.05, x + ln + 0.03, z + t, 0.58); cv.put(x, z, x + ln, z + t, col=WOODC * rng.uniform(0.45, 0.8)); cv.mul(x, z + t * 0.66, x + ln, z + t, 1.2)
    lumps(cv, rng, 34, (0.32, 0.62), [STONE * 0.95, DUST * 1.05, ASH * 1.05, STONE_D], long=1.5)   # big pieces of wall and slab
    lumps(cv, rng, 240, (0.04, 0.08), mix_)
    cv.tone(rng, 0.5, 0.07); cv.grain(rng, 0.03)


def D_scree(cv, rng, r):
    cv.rgb[:] = DUST * 0.74; cv.tone(rng, 1.0, 0.20)
    mix_ = [STONE * 0.9, DUST, ASH, STONE_D, BRICKS[0], BRICKS[3], ASH * 0.8]
    lumps(cv, rng, 1500, (0.04, 0.10), mix_); lumps(cv, rng, 330, (0.12, 0.24), mix_, long=1.5); lumps(cv, rng, 60, (0.25, 0.45), [STONE * 0.95, DUST, ASH], long=1.6)
    cv.mul(0, 0, cv.w, 0.16, lambda X, Z: 0.55 + 0.45 * np.clip(Z / 0.16, 0, 1) + X * 0)     # the foot lies in its own shade
    cv.mul(0, cv.h - 0.08, cv.w, cv.h, 1.10); cv.grain(rng, 0.03)


def D_edge(cv, rng, r):
    """a wall broken off: its core of bricks seen end-on, torn mortar, dust on what lies level"""
    cv.rgb[:] = MORTAR * 0.62; z = 0.0; row = 0
    while z < cv.h:
        h = 0.075; x = -rng.uniform(0, 0.2)
        while x < cv.w:
            w = rng.choice([0.105, 0.105, 0.22]) * rng.uniform(0.9, 1.1)
            if rng.random() < 0.86:
                c = BRICKS[rng.integers(len(BRICKS))] * rng.uniform(0.72, 1.08); cv.put(x + 0.008, z + 0.008, x + w, z + h, col=c); cv.mul(x + 0.008, z + h * 0.7, x + w, z + h, 1.12)
            else: cv.put(x, z, x + w + 0.008, z + h + 0.008, col=CHAR * 1.3)     # a brick gone: a dark pocket
            x += w + 0.008
        z += h + 0.008; row += 1
    cv.tone(rng, 0.6, 0.16)
    for _ in range(90): x = rng.uniform(0, cv.w); cv.mul(x, 0, x + rng.uniform(0.05, 0.3), cv.h, rng.uniform(0.72, 0.9))
    cv.mul(0, cv.h - 0.06, cv.w, cv.h, lambda X, Z: 1.28 + X * 0); cv.put(0, cv.h - 0.035, cv.w, cv.h, col=DUST, op=0.55)   # dust lies on the top
    cv.mul(0, 0, cv.w, 0.05, 0.7); cv.grain(rng, 0.03)


def D_slab(cv, rng, r):
    """the torn edge of a timber floor: boards on top, joist ends, laths and plaster hanging under"""
    cv.rgb[:] = CHAR * 1.5
    cv.put(0, 0.24, cv.w, 0.30, col=WOODC * 0.9)
    for x in np.arange(0, cv.w, 0.14): cv.mul(x, 0.24, x + 0.012, 0.30, 0.6); cv.mul(x + 0.012, 0.24, x + 0.14, 0.30, rng.uniform(0.8, 1.15))
    for x in np.arange(0.1, cv.w, 0.40):     # joist ends
        cv.put(x, 0.06, x + 0.07, 0.24, col=WOODC * rng.uniform(0.5, 0.75)); cv.mul(x, 0.20, x + 0.07, 0.24, 1.2); cv.mul(x + 0.05, 0.06, x + 0.07, 0.20, 0.7)
    cv.put(0, 0.02, cv.w, 0.06, col=STUCCO * 0.8)
    for _ in range(int(cv.w * 2.2)):         # plaster broken away, laths showing
        x = rng.uniform(0, cv.w); w = rng.uniform(0.08, 0.5); cv.put(x, 0.0, x + w, 0.06, col=WOODC * 0.6)
        for q in np.arange(x, x + w, 0.035): cv.mul(q, 0.0, q + 0.01, 0.06, 0.55)
    cv.mul(0, 0.225, cv.w, 0.24, 0.6); cv.tone(rng, 0.8, 0.14); cv.streaks(rng, 0, cv.w, cv.h, 40, (0.05, 0.2), (0.03, 0.2), (0.6, 0.85)); cv.grain(rng, 0.03)


def D_beam(cv, rng, r):
    cv.rgb[:] = CHAR * 1.25; cv.tone(rng, 0.5, 0.25)
    for x in np.arange(0, cv.w, 0.06): cv.mul(x + rng.uniform(-0.01, 0.01), 0, x + 0.012, cv.h, rng.uniform(0.45, 0.8))      # the charred skin is cracked in squares
    for z in np.arange(0.03, cv.h, 0.05): cv.mul(0, z, cv.w, z + 0.008, 0.6)
    for _ in range(60): x = rng.uniform(0, cv.w); cv.put(x, 0, x + rng.uniform(0.1, 0.6), cv.h, col=ASH, op=rng.uniform(0.15, 0.4))
    cv.mul(0, cv.h - 0.04, cv.w, cv.h, 1.3); cv.mul(0, 0, cv.w, 0.03, 0.7); cv.grain(rng, 0.04)


def D_inner(cv, rng, r):
    """what a party wall or a cut-through building shows: each room's paper or paint, the line of its floor and ceiling,
    where the partitions stood, a chimney breast, a door to nowhere, soot rising"""
    papers = [hx('b9a98a'), hx('8fa39a'), hx('c2a27a'), hx('a3899a'), hx('d0c4a8'), hx('7f8f9f'), hx('b8875f'), hx('9aa884')]
    x = 0.0; i = 0
    while x < cv.w:
        w = rng.uniform(2.6, 4.6); c = papers[(i * 3 + 1) % len(papers)] * rng.uniform(0.8, 1.0)
        cv.put(x, 0.0, x + w, cv.h, col=c)
        if i % 2 == 0:   # striped paper
            for q in np.arange(x, x + w, 0.22): cv.mul(q, 0.3, q + 0.09, 2.95, 0.90)
        if i % 3 == 1: cv.put(x, 0.30, x + w, 1.15, col=c * 0.78); cv.mul(x, 1.15, x + w, 1.21, 1.18)          # a dado
        cv.put(x, 0.30, x + w, 0.42, col=CREAM * 0.72)                                                       # skirting
        for _ in range(3):    # where pictures and furniture kept the paper clean
            px_ = rng.uniform(x + 0.3, x + w - 1.0); pz = rng.uniform(1.3, 2.2); cv.mul(px_, pz, px_ + rng.uniform(0.4, 0.9), pz + rng.uniform(0.35, 0.7), 1.16)
        if i % 3 == 0:        # a chimney breast and its grate
            cx = x + w / 2; cv.put(cx - 0.6, 0.30, cx + 0.6, cv.h - 0.3, col=c * 0.90); cv.put(cx - 0.35, 0.30, cx + 0.35, 1.25, col=CHAR); cv.mul(cx - 0.45, 1.25, cx + 0.45, 1.36, 1.25)
            cv.mul(cx - 0.4, 1.36, cx + 0.4, cv.h - 0.3, lambda X, Z: 0.55 + 0.45 * np.clip((Z - 1.36) / 1.4, 0, 1) + X * 0)
        if i % 3 == 2:        # a door that opens on nothing
            dx = x + rng.uniform(0.4, w - 1.4); cv.put(dx - 0.08, 0.30, dx + 0.98, 2.42, col=CREAM * 0.7); cv.put(dx, 0.30, dx + 0.9, 2.34, col=WOODC * 0.62); cv.mul(dx + 0.1, 0.5, dx + 0.8, 2.2, 0.85)
        cv.mul(x + w - 0.07, 0.0, x + w + 0.07, cv.h, 0.42); cv.put(x + w - 0.035, 0.0, x + w + 0.035, cv.h, col=MORTAR * 0.75, op=0.7)    # the scar of a partition
        x += w; i += 1
    cv.put(0, 0.0, cv.w, 0.30, col=CHAR * 1.7)                    # the floor that was: a dark band with joist pockets
    for q in np.arange(0.15, cv.w, 0.40): cv.put(q, 0.08, q + 0.09, 0.24, col=CHAR * 0.7)
    cv.mul(0, 0.26, cv.w, 0.30, 1.5); cv.mul(0, cv.h - 0.12, cv.w, cv.h, 0.7)
    cv.tone(rng, 2.2, 0.16); cv.dabs(rng, 30, 2.0, 0.20)
    for _ in range(11):       # soot going up from where it burnt
        sx = rng.uniform(0, cv.w); sw = rng.uniform(0.5, 1.6)
        cv.mul(sx - sw, 0.3, sx + sw, cv.h, lambda X, Z, sx=sx, sw=sw: 1.0 - 0.45 * np.clip(1 - np.abs(X - sx) / sw, 0, 1) * np.clip((Z - 0.3) / 2.0, 0.15, 1))
    cv.streaks(rng, 0, cv.w, cv.h, 60, (0.4, 2.2), (0.04, 0.25), (0.72, 0.92)); cv.grain(rng, 0.03)


# =================================================================== bands
def band_lines(cv, base, rows):
    """a moulding's profile as rows (z0, z1, brightness or (top, bottom) brightness)"""
    cv.rgb[:] = base
    for z0, z1, f in rows:
        if isinstance(f, tuple): cv.mul(0, z0, cv.w, z1, lambda X, Z, a=f[0], b=f[1], z0=z0, z1=z1: b + (a - b) * (Z - z0) / (z1 - z0) + X * 0)
        else: cv.mul(0, z0, cv.w, z1, f)


def C_cornice(cv, rng, r):
    band_lines(cv, STONE, [(0.62, 0.70, 1.10), (0.50, 0.62, (1.06, 0.84)), (0.45, 0.50, 0.62), (0.34, 0.45, 1.0), (0.20, 0.34, 0.66), (0.16, 0.20, (0.95, 0.80)), (0.0, 0.16, 0.95), (0.0, 0.025, 1.08)])
    for x in np.arange(0.03, cv.w, 0.15):                 # dentils: blocks standing in their own shadow
        cv.put(x, 0.225, x + 0.09, 0.335, col=STONE * 1.03); cv.mul(x, 0.225, x + 0.09, 0.24, 0.80); cv.mul(x + 0.075, 0.225, x + 0.09, 0.335, 0.86)
    for x in np.arange(0.305, cv.w, 0.75):                # painted brackets under the shelf: a lit face, a dark side, a cast shadow
        cv.mul(x + 0.14, 0.03, x + 0.26, 0.42, lambda X, Z, x=x: 0.62 + 0.38 * np.clip((X - x - 0.14) / 0.12, 0, 1) + Z * 0)
        cv.put(x, 0.04, x + 0.14, 0.44, col=STONE * 1.04); cv.put(x + 0.14, 0.04, x + 0.18, 0.44, col=STONE * 0.60)
        cv.mul(x, 0.04, x + 0.14, 0.44, lambda X, Z: 0.80 + 0.26 * np.clip((Z - 0.04) / 0.40, 0, 1) + X * 0); cv.mul(x, 0.04, x + 0.018, 0.44, 1.12)
        cv.put(x - 0.015, 0.0, x + 0.195, 0.05, col=STONE * 0.90); cv.mul(x, 0.16, x + 0.14, 0.175, 0.74); cv.mul(x, 0.30, x + 0.14, 0.315, 0.74)
    for x in np.arange(0.68, cv.w, 1.5):                  # a roundel in the frieze between the brackets
        cv.mul(0, 0, cv.w, 0.16, 0.84, m=ell(x, 0.085, 0.05, 0.05)); cv.mul(0, 0, cv.w, 0.16, 1.22, m=ell(x - 0.006, 0.091, 0.036, 0.036))
    cv.chips(rng, 0, cv.w, 0.62, 50); cv.chips(rng, 0, cv.w, 0.0, 30, up=True)
    cv.tone(rng, 1.5, 0.06); cv.streaks(rng, 0, cv.w, 0.45, 70, (0.1, 0.42), (0.02, 0.08), (0.80, 0.92)); cv.streaks(rng, 0, cv.w, 0.70, 30, (0.05, 0.2), (0.03, 0.2), (0.85, 0.95)); cv.grain(rng)


def C_string(cv, rng, r):
    band_lines(cv, STONE, [(0.27, 0.35, 1.10), (0.10, 0.27, (1.04, 0.80)), (0.04, 0.10, 0.60), (0.0, 0.04, 0.92)])
    cv.tone(rng, 1.2, 0.06); cv.streaks(rng, 0, cv.w, 0.27, 50, (0.08, 0.25), (0.02, 0.10), (0.82, 0.93)); cv.grain(rng)


def C_fascia(cv, rng, r):
    """the sign band: a painted, framed board a bay long (light paint: a spec tints it; the words hang in front of it)"""
    cv.rgb[:] = PAINT; mod = 3.0
    for b in range(8):
        x0, x1 = b * mod + 0.14, (b + 1) * mod - 0.14
        cv.mul(x0, 0.08, x1, 0.52, 0.90); cv.bevel(x0, 0.08, x1, 0.52, 0.016, sunk=True); cv.bevel(x0 + 0.05, 0.13, x1 - 0.05, 0.47, 0.010)
    cv.mul(0, 0.57, cv.w, 0.60, 1.10); cv.mul(0, 0, cv.w, 0.03, 0.78)
    n = noise(cv.H, cv.W, 0.07 * cv.kx, rng, 2) * (noise(cv.H, cv.W, 1.5 * cv.kx, rng, 1) > 0.55); cv.rgb *= tint(np.where(n > 0.60, 0.80, 1.0))   # paint flaked off, in a few worn places
    cv.tone(rng, 1.0, 0.05); cv.streaks(rng, 0, cv.w, 0.56, 60, (0.1, 0.4), (0.02, 0.07), (0.84, 0.94)); cv.grain(rng)


def C_riser(cv, rng, r):
    """the stall riser: painted panels, a kick board, street dirt splashed up it"""
    cv.rgb[:] = PAINT * 0.92
    for x in np.arange(0, cv.w, 0.60):
        cv.mul(x + 0.06, 0.12, x + 0.54, 0.44, 0.88); cv.bevel(x + 0.06, 0.12, x + 0.54, 0.44, 0.014, sunk=True); cv.bevel(x + 0.11, 0.17, x + 0.49, 0.39, 0.010)
    cv.mul(0, 0.47, cv.w, 0.50, 1.10); cv.mul(0, 0, cv.w, 0.09, 0.74); cv.mul(0, 0.08, cv.w, 0.09, 1.2)
    cv.mul(0, 0, cv.w, 0.30, lambda X, Z: 0.72 + 0.28 * np.clip(Z / 0.30, 0, 1) ** 0.6 + X * 0)
    n = noise(cv.H, cv.W, 0.06 * cv.kx, rng, 2) * (noise(cv.H, cv.W, 1.2 * cv.kx, rng, 1) > 0.55); cv.rgb *= tint(np.where(n > 0.58, 0.78, 1.0))
    cv.dabs(rng, 50, 0.8, 0.05); cv.grain(rng)


def C_awning(cv, rng, r):
    """canvas: stripes down the slope; the lowest 28 % is the hanging valance with its hem"""
    X = (np.arange(cv.W, dtype=np.float32) + 0.5) / cv.kx
    s = (np.floor(X / 0.25).astype(int) % 2 == 0)
    cv.rgb[:] = np.where(s[None, :, None], hx('efe7d0'), hx('b5483c'))
    vz = 0.75 * 0.28
    cv.mul(0, vz, cv.w, 0.75, lambda X, Z: 0.80 + 0.20 * np.clip((0.75 - Z) / 0.45, 0, 1) + X * 0)        # darker up under the wall
    cv.mul(0, vz, cv.w, vz + 0.02, 0.72); cv.mul(0, vz - 0.012, cv.w, vz, 1.10)                              # the front bar's fold
    cv.mul(0, 0, cv.w, vz, lambda X, Z: 0.90 + 0.08 * np.sin(X * 6.283 / 0.5) + Z * 0)                       # the valance hangs in soft waves
    cv.mul(0, 0, cv.w, 0.02, 0.70)
    cv.rgb *= (0.90 + 0.20 * noise(cv.H, cv.W, 1.2 * cv.kx, rng, 3))[..., None]                              # sun-bleach and dirt
    for _ in range(14): cv.mul(0, vz, cv.w, 0.75, 0.86, m=ell(rng.uniform(0, cv.w), rng.uniform(vz + 0.1, 0.7), rng.uniform(0.03, 0.10), rng.uniform(0.02, 0.05)))
    cv.grain(rng)


def C_coping(cv, rng, r):
    band_lines(cv, STONE, [(0.18, 0.22, 1.10), (0.03, 0.18, (1.0, 0.92)), (0.0, 0.03, 0.74)])
    for x in np.arange(0, cv.w, 1.2): cv.mul(x, 0, x + 0.012, 0.22, 0.76)
    cv.tone(rng, 0.9, 0.07); cv.streaks(rng, 0, cv.w, 0.20, 60, (0.05, 0.18), (0.02, 0.08), (0.84, 0.94)); cv.grain(rng, 0.04)


def C_iron(cv, rng, r):
    band_lines(cv, hx('2c3531'), [(0.18, 0.22, 1.35), (0.02, 0.18, (1.1, 0.85)), (0.0, 0.02, 0.6)])
    for x in np.arange(0.15, cv.w, 0.30): cv.mul(0, 0, cv.w, 0.22, 1.5, m=ell(x, 0.11, 0.012, 0.012))
    cv.tone(rng, 0.6, 0.10); cv.grain(rng)


# =================================================================== the ground floor's cards
def glass_over(cv, rng, lit=0.85, head=0.35):
    """what the pane adds over a shop's display: the head's shadow, the street in the glass, dirt at the foot"""
    w, h = cv.w, cv.h
    cv.mul(0, h - head, w, h, lambda X, Z: 0.50 + 0.50 * np.clip((h - Z) / head, 0, 1) + X * 0)
    sl, X, Z = cv.win(0, 0, w, h); d = X / w - Z / h * 0.5
    refl = np.clip(1 - np.abs(d - 0.20) / 0.06, 0, 1) * 0.09 + np.clip(1 - np.abs(d - 0.38) / 0.02, 0, 1) * 0.06 + np.clip(1 - np.abs(d + 0.15) / 0.09, 0, 1) * 0.05
    cv.rgb += (refl + 0.05 * np.clip((Z - h * 0.6) / (h * 0.4), 0, 1))[..., None] * hx('bcd2e0')
    cv.mul(0, 0, w, 0.10, lambda X, Z: 0.80 + 0.20 * Z / 0.10 + X * 0)


def shop_back(cv, rng, wallc, lit=0.82):
    cv.put(0, 0, cv.w, cv.h, col=lambda X, Z: wallc * (1.15 - 0.35 * Z / cv.h + X * 0)[..., None], a=lit)
    cv.put(0, 0, cv.w, 0.10, col=hx('8a6e4a'), a=lit * 0.9); cv.mul(0, 0.09, cv.w, 0.10, 0.7)


def goods(cv, rng, x0, x1, z, pal, hmin=0.10, hmax=0.28, a=0.45):
    x = x0
    while x < x1 - 0.06:
        w = rng.uniform(0.06, 0.15); h = rng.uniform(hmin, hmax); c = pal[int(rng.integers(0, len(pal)))] * rng.uniform(0.85, 1.15)
        cv.put(x, z, min(x + w, x1), z + h, col=c, a=a); cv.mul(x, z, x + 0.012, z + h, 1.18); cv.mul(x + w - 0.015, z, x + w, z + h, 0.75)
        if rng.random() < 0.4: cv.put(x + 0.01, z + h * 0.35, x + w - 0.01, z + h * 0.65, col=CREAM, a=a + 0.15)   # a label
        x += w + rng.uniform(0.01, 0.06)


GOODS = [hx('b8722a'), hx('3f6b4a'), hx('a23b32'), hx('d9c27a'), hx('4a5f8a'), hx('e2d8c0'), hx('6b3f2a')]


def G_hatch(cv, rng, r):       # a serving window: loaves on shelves, a menu board, the rolled shutter over it
    shop_back(cv, rng, hx('7a6650'), 0.9)
    for z in (0.35, 0.68): cv.put(0.55, z - 0.02, cv.w - 0.10, z, col=hx('caa878'), a=0.7); cv.mul(0.55, z - 0.06, cv.w - 0.10, z - 0.02, 0.7)
    for z in (0.35, 0.68):
        for x in np.arange(0.62, cv.w - 0.2, 0.17): cv.put(0, 0, cv.w, cv.h, col=hx('c98f4a') * rng.uniform(0.85, 1.15), a=0.6, m=ell(x, z + 0.055, 0.07, 0.055))
    cv.put(0.10, 0.30, 0.48, 0.95, col=hx('2a302c'), a=0.25); cv.bevel(0.10, 0.30, 0.48, 0.95, 0.015)
    for z in np.arange(0.40, 0.88, 0.08): cv.put(0.14, z, 0.14 + rng.uniform(0.15, 0.30), z + 0.02, col=hx('e6e2d6'), a=0.5)
    cv.put(0, 0, cv.w, cv.h, col=WARM, a=1.0, m=ell(0.95, 0.95, 0.10, 0.06))
    cv.put(0, 1.07, cv.w, cv.h, col=lambda X, Z: hx('8d9092') * (0.85 + 0.15 * np.sin(Z * 6.283 / 0.035) + X * 0)[..., None], a=0.0); cv.shade_below(0, cv.w, 1.07, 0.12, 0.55)
    cv.put(0, 0, cv.w, 0.05, col=hx('caa878'), a=0.5)
    for a, b in ((0, 0.04), (cv.w - 0.04, cv.w)): cv.put(a, 0, b, cv.h, col=PAINT * 0.8, a=0.0)


def door_base(cv, col):
    cv.rgb[:] = col; cv.a[:] = 0
    cv.mul(0, 0, cv.w, cv.h, lambda X, Z: 0.90 + 0.10 * Z / cv.h + X * 0)


def G_door_a(cv, rng, r):      # a half-glazed shop door (light paint: a spec tints it)
    door_base(cv, PAINT)
    x0, x1, z0, z1 = 0.13, cv.w - 0.13, 0.92, cv.h - 0.14
    cv.put(x0, z0, x1, z1, col=G0, a=0.75); cv.bevel(x0 - 0.02, z0 - 0.02, x1 + 0.02, z1 + 0.02, 0.02, sunk=True)
    pane(cv, rng, x0, z0, x1, z1, 'dark', 0.75)
    cv.put(x0, z0, x1, z0 + 0.42, col=folds_net(), a=0.68, op=0.7)
    cv.mul(x0, z1 - 0.10, x1, z1, lambda X, Z: 0.55 + 0.45 * (z1 - Z) / 0.10 + X * 0)
    cv.mul(0.13, 0.30, cv.w - 0.13, 0.80, 0.90); cv.bevel(0.13, 0.30, cv.w - 0.13, 0.80, 0.016, sunk=True); cv.bevel(0.19, 0.36, cv.w - 0.19, 0.74, 0.012)
    cv.put(0.02, 0.02, cv.w - 0.02, 0.22, col=hx('b79a52')); cv.bevel(0.02, 0.02, cv.w - 0.02, 0.22, 0.012); cv.mul(0.02, 0.02, cv.w - 0.02, 0.12, 0.85)
    cv.put(cv.w - 0.11, 0.95, cv.w - 0.075, 1.25, col=hx('c9ac5e')); cv.bevel(cv.w - 0.11, 0.95, cv.w - 0.075, 1.25, 0.008); cv.mul(cv.w - 0.075, 0.93, cv.w - 0.06, 1.23, 0.75)
    cv.mul(0, 0, 0.012, cv.h, 0.7); cv.mul(cv.w - 0.012, 0, cv.w, cv.h, 0.7); cv.tone(rng, 0.4, 0.04); cv.grain(rng)


def folds_net(): return lambda X, Z: hx('e9e6dc') * (0.86 + 0.14 * np.sin(X * 6.283 / 0.05) + Z * 0)[..., None]


def G_door_b(cv, rng, r):      # a six-panel house door, varnished, a letter flap and a knob
    door_base(cv, WOODC)
    cv.rgb *= (0.92 + 0.16 * noise(cv.H, cv.W, 0.5 * cv.kx, rng, 2)[:, :1] * 0 + 0.10 * np.sin(np.arange(cv.W)[None, :] / 3.1 + 6 * noise(cv.H, cv.W, 0.3 * cv.kx, rng, 2)))[..., None]
    for z0, z1 in ((0.14, 0.70), (0.82, 1.42), (1.54, 2.06)):
        for x0, x1 in ((0.12, 0.45), (0.55, 0.88)):
            cv.mul(x0, z0, x1, z1, 0.86); cv.bevel(x0, z0, x1, z1, 0.018, sunk=True); cv.bevel(x0 + 0.05, z0 + 0.05, x1 - 0.05, z1 - 0.05, 0.012)
    cv.put(0.36, 1.02, 0.64, 1.09, col=hx('c9ac5e')); cv.bevel(0.36, 1.02, 0.64, 1.09, 0.008)
    cv.put(0, 0, cv.w, cv.h, col=hx('c9ac5e'), m=ell(0.90, 1.0, 0.035, 0.035)); cv.mul(0, 0, cv.w, cv.h, 0.7, m=ell(0.915, 0.985, 0.035, 0.035))
    cv.mul(0, 0, cv.w, 0.25, lambda X, Z: 0.75 + 0.25 * Z / 0.25 + X * 0); cv.mul(0, 0, 0.012, cv.h, 0.7); cv.mul(cv.w - 0.012, 0, cv.w, cv.h, 0.7); cv.grain(rng)


def G_door_c(cv, rng, r):      # a dark metal door with small panes: a bar, a stage door
    door_base(cv, hx('343b3f'))
    for i in range(3):
        for k in range(2):
            x0 = 0.12 + k * 0.40; z0 = 1.05 + i * 0.36
            pane(cv, rng, x0, z0, x0 + 0.36, z0 + 0.32, 'dark', 0.8); cv.put(x0, z0, x0 + 0.36, z0 + 0.32, col=hx('d8b46a'), a=0.8, op=0.25)
            cv.bevel(x0 - 0.012, z0 - 0.012, x0 + 0.372, z0 + 0.332, 0.012, sunk=True)
    cv.mul(0.12, 0.14, 0.88, 0.92, 0.88); cv.bevel(0.12, 0.14, 0.88, 0.92, 0.016, sunk=True)
    for x, z in ((0.06, 0.06), (0.94, 0.06), (0.06, 2.14), (0.94, 2.14), (0.06, 1.0), (0.94, 1.0)): cv.mul(0, 0, cv.w, cv.h, 1.5, m=ell(x, z, 0.014, 0.014))
    cv.put(0.84, 0.95, 0.88, 1.30, col=hx('9aa0a2')); cv.bevel(0.84, 0.95, 0.88, 1.30, 0.008)
    cv.mul(0, 0, cv.w, 0.35, lambda X, Z: 0.70 + 0.30 * Z / 0.35 + X * 0); cv.tone(rng, 0.3, 0.08); cv.grain(rng)


def G_pier_a(cv, rng, r):      # a stone pier: plinth, a sunk panel, a capital
    cv.rgb[:] = STONE * 0.96; w = cv.w
    cv.put(0, 0, w, 0.32, col=STONE * 0.86); cv.mul(0, 0.30, w, 0.32, 1.15); cv.shade_below(0, w, 0.0001 + 0.32 + 0.0, 0.0001)
    cv.mul(0.09, 0.50, w - 0.09, 2.20, 0.90); cv.bevel(0.09, 0.50, w - 0.09, 2.20, 0.018, sunk=True)
    for z0, z1, f in ((2.56, 2.65, 1.10), (2.50, 2.56, 0.70), (2.42, 2.50, (1.05, 0.85)), (2.38, 2.42, 0.72)): 
        cv.mul(0, z0, w, z1, f if not isinstance(f, tuple) else (lambda X, Z, a=f[0], b=f[1], z0=z0, z1=z1: b + (a - b) * (Z - z0) / (z1 - z0) + X * 0))
    cv.shade_below(0, w, 2.38, 0.10, 0.75)
    cv.mul(0, 0, w, 0.9, lambda X, Z: 0.70 + 0.30 * np.clip(Z / 0.9, 0, 1) ** 0.5 + X * 0)
    cv.tone(rng, 0.5, 0.07); cv.streaks(rng, 0, w, 2.38, 6, (0.4, 1.6), (0.02, 0.06), (0.84, 0.93)); cv.grain(rng, 0.035)


def G_pier_b(cv, rng, r):      # a painted pilaster: fluted, a base block, a cap (light paint: a spec tints it)
    cv.rgb[:] = PAINT; w = cv.w
    for x in np.arange(0.085, w - 0.08, 0.085): cv.mul(x, 0.42, x + 0.04, 2.30, lambda X, Z, x=x: 0.72 + 0.40 * np.clip((X - x) / 0.04, 0, 1) + Z * 0)
    cv.put(0, 0, w, 0.36, col=PAINT * 0.90); cv.bevel(0.04, 0.04, w - 0.04, 0.32, 0.016); cv.mul(0, 0.34, w, 0.36, 1.12)
    for z0, z1, f in ((2.57, 2.65, 1.10), (2.50, 2.57, 0.72), (2.40, 2.50, 1.04), (2.36, 2.40, 0.74)): cv.mul(0, z0, w, z1, f)
    cv.mul(0, 0, w, 0.8, lambda X, Z: 0.68 + 0.32 * np.clip(Z / 0.8, 0, 1) ** 0.5 + X * 0)
    n = noise(cv.H, cv.W, 0.05 * cv.kx, rng, 2, wrap=False) * (noise(cv.H, cv.W, 0.5 * cv.kx, rng, 1, wrap=False) > 0.5); cv.rgb *= tint(np.where(n > 0.60, 0.80, 1.0)); cv.grain(rng)


def gwin(cv, rng, inside, lit, extra):
    cv.rgb[:] = STONE; cv.bevel(0, 0, cv.w, cv.h, 0.02)
    st = dict(wall=STONE_D, stone=STONE, sash=hx('efece2'), surround='none', bars='six')
    window(cv, rng, cv.w / 2, 0.86, 0.26, cv.h - 0.16, 'flat', st, inside, lit, CURTAINS[1])
    if extra == 'bars':
        for x in np.arange(0.24, cv.w - 0.2, 0.105): cv.put(x, 0.24, x + 0.022, cv.h - 0.16, col=IRON, a=0.0); cv.mul(x + 0.022, 0.24, x + 0.034, cv.h - 0.16, 0.75)
        for z in (0.55, cv.h - 0.42): cv.put(0.17, z, cv.w - 0.17, z + 0.03, col=IRON, a=0.0)
    else:
        cv.put(0.12, 0.06, cv.w - 0.12, 0.27, col=hx('5a4634')); cv.bevel(0.12, 0.06, cv.w - 0.12, 0.27, 0.014)
        for _ in range(40):
            x = rng.uniform(0.15, cv.w - 0.15); cv.put(0, 0, cv.w, cv.h, col=hx('3f6b3a') * rng.uniform(0.8, 1.3), m=ell(x, rng.uniform(0.27, 0.38), 0.05, 0.05))
        for _ in range(18): cv.put(0, 0, cv.w, cv.h, col=[hx('c9433a'), hx('e8c84a'), hx('e7e2d8')][int(rng.integers(0, 3))], m=ell(rng.uniform(0.15, cv.w - 0.15), rng.uniform(0.30, 0.42), 0.022, 0.022))
    cv.grain(rng)


def G_gwin_a(cv, rng, r): gwin(cv, rng, 'net', 0.8, 'bars')
def G_gwin_b(cv, rng, r): gwin(cv, rng, 'curtains', 0.0, 'box')


def G_transom(cv, rng, r):
    cv.rgb[:] = PAINT * 0.85; pane(cv, rng, 0.04, 0.04, cv.w - 0.04, cv.h - 0.04, 'dark', 0.8)
    cv.mul(0.04, cv.h - 0.12, cv.w - 0.04, cv.h - 0.04, 0.6)
    for x in (cv.w / 3, cv.w * 2 / 3): cv.put(x - 0.012, 0.04, x + 0.012, cv.h - 0.04, col=PAINT * 0.85, a=0.0)
    cv.bevel(0.03, 0.03, cv.w - 0.03, cv.h - 0.03, 0.012, sunk=True)


def G_lamp(cv, rng, r):
    cv.rgb[:] = IRON; w, h = cv.w, cv.h
    cv.put(w * 0.14, h * 0.10, w * 0.86, h * 0.82, col=hx('e9e2c4'), a=1.0)
    cv.put(0, 0, w, h, col=hx('fff3c8'), a=1.0, m=ell(w / 2, h * 0.42, w * 0.20, h * 0.20))
    cv.put(w * 0.47, h * 0.10, w * 0.53, h * 0.82, col=IRON, a=0.2); cv.mul(0, h * 0.82, w, h, 1.3); cv.mul(0, h * 0.90, w, h, 0.8)


def G_plate(cv, rng, r):
    cv.rgb[:] = hx('b79a52'); cv.bevel(0, 0, cv.w, cv.h, 0.02); cv.bevel(0.04, 0.04, cv.w - 0.04, cv.h - 0.04, 0.008, sunk=True); cv.tone(rng, 0.1, 0.08)


def R_roof(cv, rng, r):
    cv.rgb[:] = hx('5c5d5e'); cv.tone(rng, 0.8, 0.10); cv.grain(rng, 0.10)
    for x in np.arange(0, cv.w, 1.0): cv.mul(x, 0, x + 0.02, cv.h, 0.72); cv.mul(x + 0.02, 0, x + 0.035, cv.h, 1.12)
    for _ in range(6): cv.mul(0, 0, cv.w, cv.h, 0.85, m=ell(rng.uniform(0, cv.w), rng.uniform(0, cv.h), rng.uniform(0.15, 0.5), rng.uniform(0.1, 0.3)))
    t = 0.09; w, h = cv.w, cv.h                             # (the card is stretched over the whole roof: this rim reads as the coping)
    cv.mul(t, t, w - t, h - t, 0.62); cv.mul(2 * t, 2 * t, w - 2 * t, h - 2 * t, 1 / 0.62)
    for a in ((0, 0, w, t), (0, h - t, w, h), (0, 0, t, h), (w - t, 0, w, h)): cv.put(*a, col=STONE * 0.95)
    cv.bevel(0, 0, w, h, 0.02)


def G_rail(cv, rng, r):
    """a balcony's cast-iron front. No cut-out (alpha is the night light): the gaps are painted as the shade behind."""
    cv.rgb[:] = hx('3b3a38'); ic = hx('2c3b34'); w, h = cv.w, cv.h
    cv.mul(0, 0, w, h, lambda X, Z: 0.80 + 0.35 * Z / h + X * 0)
    for x in np.arange(0.035, w, 0.105):
        cv.put(x, 0.06, x + 0.028, h - 0.06, col=ic * 1.25); cv.mul(x, 0.06, x + 0.009, h - 0.06, 1.45); cv.mul(x + 0.028, 0.06, x + 0.04, h - 0.06, 0.70)
        cv.put(0, 0, w, h, col=ic * 1.35, m=lambda X, Z, e1=ell(x + 0.014 + 0.0525, h * 0.52, 0.05, 0.085), e2=ell(x + 0.014 + 0.0525, h * 0.52, 0.03, 0.062): e1(X, Z) - e2(X, Z))
    for z0, z1 in ((0, 0.07), (h - 0.07, h), (h * 0.26, h * 0.26 + 0.03), (h * 0.78, h * 0.78 + 0.03)):
        cv.put(0, z0, w, z1, col=ic * 1.3); cv.mul(0, z1 - 0.012, w, z1, 1.5); cv.mul(0, z0 - 0.02, w, z0, 0.7)
    cv.grain(rng, 0.04)


SWATCH = dict(S_trim=PAINT, S_dark=hx('2b2f2e'), S_iron=IRON, S_stone=STONE * 0.97, S_wood=WOODC, S_lobby=hx('4a443d'), S_soffit=hx('a39d90'), S_canvas=hx('c9b99a'),
              S_brick=hx('95503d'), S_stucco=STUCCO * 0.97, S_green=SAGE * 0.98, S_ochre=OCHRE * 0.98, S_metal=hx('8b8f91'), S_pave=hx('9a968c'), S_glass=hx('27323c'), S_red=hx('9e2a24'))


def paint_district(L, only=None):
    """paint every region of the district sheet; returns the RGBA sheet"""
    S, SH = L['size']; out = np.zeros((SH, S, 4), np.uint8); out[..., :3] = 120; G = 4
    for key, r in L['regions'].items():
        if only and key not in only: continue
        x0, y0, x1, y1 = r['px']
        if r['kind'] == 'swatch':
            out[y0 - 2:y1 + 2, x0 - 2:x1 + 2, :3] = (np.clip(SWATCH[key], 0, 1) * 255 + 0.5).astype(np.uint8); out[y0 - 2:y1 + 2, x0 - 2:x1 + 2, 3] = 0; continue
        if r['kind'] == 'room':
            import ag_rooms; cv = ag_rooms.paint(key, x1 - x0, y1 - y0, r, rng_of(L['name'] + key), L['rooms']['far'])
        else:
            cv = Cv(x1 - x0, y1 - y0, r.get('u_period_m') or r.get('len_m') or r['w_m'], r['h_m']); globals()[key](cv, rng_of(L['name'] + key), r)
        t = cv.down(); out[y0:y1, x0:x1] = t
        if r['kind'] == 'tile':      # a storey above is the same strip again: the gutter is the strip's other edge
            out[y0 - G:y0, x0:x1] = t[-G:]; out[y1:y1 + G, x0:x1] = t[:G]
        else:
            out[y0 - G:y0, x0:x1] = t[:1]; out[y1:y1 + G, x0:x1] = t[-1:]
        if r['kind'] in ('card', 'room', 'band'):
            out[y0 - G:y1 + G, x0 - G:x0] = out[y0 - G:y1 + G, x0:x0 + 1]; out[y0 - G:y1 + G, x1:x1 + G] = out[y0 - G:y1 + G, x1 - 1:x1]
    return Image.fromarray(out, 'RGBA')


def size_report(path, with_alpha=True):
    """what a sheet weighs: on disk, and in the phone's memory with mipmaps (ETC2 and ASTC 6x6, the two the game may use)"""
    im = Image.open(path); px = im.size[0] * im.size[1] * 4 / 3
    return dict(file=os.path.basename(path), size=list(im.size), png_mb=round(os.path.getsize(path) / 2 ** 20, 2), raw_rgba_mb=round(px * 4 / 2 ** 20, 2),
                etc2_mb=round(px * (8 if with_alpha else 4) / 8 / 2 ** 20, 2), etc2_no_alpha_mb=round(px * 4 / 8 / 2 ** 20, 2), astc6x6_mb=round(px * 3.56 / 8 / 2 ** 20, 2))


if __name__ == '__main__':
    import time
    what = sys.argv[1:] or ['district', 'signs']
    if 'district' in what:
        t0 = time.time(); L = district_layout(); write_layout(L); p = os.path.join(OUT, L['image'])
        paint_district(L).save(p, optimize=True)
        print('district sheet %s: %d regions, %d of %d rows used, %.1f texels a metre, painted in %.0f s' % (L['name'], len(L['regions']), L['rows_used'], L['size'][1], L['texels_per_m'], time.time() - t0))
        print(json.dumps(size_report(p)))
    if 'signs' in what:
        import ag_signsheet
        ag_signsheet.main()
