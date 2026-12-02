"""assetgen texture maker: python3 tools/assetgen/ag_texmaker.py
Paints the materials and detail cards the research brief asks for (tools/assetgen/RESEARCH.md, 2 Dec 2026: "make a
detailed texture maker if need be to dress the models"), procedurally and deterministically, and packs them into the
quarter texture sets:

  city_q   the kit's city page (quarter-sized, as ag_textures.py makes it) EXTENDED by a band under it: 1024 x 1536.
           New tile materials (ribbed metal, insulated panel, tilt-up with reveals, split-face block, fibre-cement panel,
           curtain wall, ribbon glass, precast, membrane roof, sand stucco), swatches, and detail cards (dock door, roll-down
           grille, transom storefront, barred corner-store window, steel door, electrical panel, louvre, breeze block,
           perforated screen, quatrefoil, bell opening, wall pack, mural, hangar windows, painted wall sign, skylight,
           roof hatch).  normal 512 x 768, emissive 256 x 384.
  sign_q   the sign page, its own set for the sign module (ag_signs.py): billboard ads, neon words and shapes, motel
           cabinet, pylon and monument faces, blade signs, plaque; bronze, granite, grating and galvanised tiles.
           1024 x 512, normal 512 x 256, emissive 512 x 256.
  bld_q    as ag_textures.py makes it (unchanged).

Memory (ASTC 4x4 with mips): bld 2.00 MB + city 2.63 MB = 4.63 MB for the two building pages, inside a quarter of
today's 18.66 (4.67). The sign page is new content (1.0 MB); the report says so.

How it paints: every material is painted at twice its page size and filtered down (no aliasing), from wrapped value
noise (seamless in both directions of a tile), with a height field that becomes its normal map, its own roughness
(the colour's alpha), and an emissive layer where glass or neon lights at night. Weathering follows the research:
dirt goes where water runs (streaks under reveals, sills and joints), rust bleeds below fixings, edges wear.
Base colours stay inside real albedo ranges and are light enough to take the spec's tint.

Writes assets/coronado_kit/textures_q/{city_q,sign_q}_{color,normal,emissive}.png and {city_q,sign_q}_layout.json,
plus review/assetgen_textures.png (the pages with their regions named)."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ag_textures

ROOT = ag_textures.ROOT; KIT = os.path.join(ROOT, 'assets/coronado_kit'); OUT = os.path.join(KIT, 'textures_q')
FONTS = {'sans': '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 'sansr': '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
         'serif': '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 'italic': '/usr/share/fonts/truetype/crosextra/Caladea-BoldItalic.ttf',
         'round': os.path.join(ROOT, 'ui/fonts/Nunito.ttf'), 'cond': '/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf',
         'mono': '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 'free': '/usr/share/fonts/truetype/freefont/FreeSansBold.ttf'}
F32 = np.float32


# =================================================================== noise and helpers (all arrays float32, 0..1)
def _interp(g, H, W):
    """bilinear-smoothstep upsampling of a grid, wrapping at both edges (so a tile is seamless)"""
    gh, gw = g.shape
    y = (np.arange(H) + 0.5) / H * gh - 0.5; x = (np.arange(W) + 0.5) / W * gw - 0.5
    y0 = np.floor(y).astype(int); x0 = np.floor(x).astype(int); fy = y - y0; fx = x - x0
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[np.ix_(y0 % gh, x0 % gw)]; b = g[np.ix_(y0 % gh, (x0 + 1) % gw)]
    c = g[np.ix_((y0 + 1) % gh, x0 % gw)]; d = g[np.ix_((y0 + 1) % gh, (x0 + 1) % gw)]
    fx = fx[None, :]; fy = fy[:, None]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(H, W, cx, cy, octaves, seed, gain=0.5):
    """wrapped value-noise fbm: cx x cy cells at the first octave (cy may differ: stretched noise for streaks)"""
    rng = np.random.default_rng(seed); out = np.zeros((H, W), F32); amp, tot = 1.0, 0.0
    for o in range(octaves):
        g = rng.random((max(1, int(round(cy * 2 ** o))), max(1, int(round(cx * 2 ** o))))).astype(F32)
        out += amp * _interp(g, H, W); tot += amp; amp *= gain
    return out / tot


def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


def normal_from(hm, strength):
    dx = (np.roll(hm, -1, 1) - np.roll(hm, 1, 1)) * 0.5; dy = (np.roll(hm, -1, 0) - np.roll(hm, 1, 0)) * 0.5
    n = np.dstack([-dx * strength, dy * strength, np.ones_like(hm)])   # (OpenGL: green up, as Godot reads it)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


def streaks(H, W, src, length, density, seed, strength=1.0):
    """rain streaks hanging under the rows `src` (image rows: a ledge, a reveal, a sill): each column gets its own
    dirt load and run length; the stain fades downward. Returns a 0..1 mask."""
    rng = np.random.default_rng(seed)
    load = fbm(1, W, W / 40, 1, 4, seed)[0]; load = ss(1 - density, 1.0, load) * strength
    run = (0.4 + 0.6 * fbm(1, W, W / 25, 1, 3, seed + 1)[0]) * length
    m = np.zeros((H, W), F32); rows = np.arange(H)[:, None]
    for s in src:
        d = (rows - s) % H   # (rows below the source, wrapping with the tile)
        m = np.maximum(m, load[None, :] * np.exp(-d / np.maximum(run[None, :], 1.0)) * (d < H * 0.95))
    return m * (0.75 + 0.25 * fbm(H, W, W / 6, H / 30 + 1, 3, seed + 2))


class Paint:
    """one painted region: colour (H, W, 3), height (H, W), roughness (H, W), emissive (H, W, 3)"""
    def __init__(self, H, W, base=(0.8, 0.8, 0.8), rough=0.8):
        self.H, self.W = H, W
        self.c = np.ones((H, W, 3), F32) * np.array(base, F32); self.h = np.zeros((H, W), F32)
        self.r = np.ones((H, W), F32) * rough; self.e = np.zeros((H, W, 3), F32)

    def mul(self, m):
        self.c *= m[..., None] if m.ndim == 2 else m

    def rect(self, x0, y0, x1, y1, col=None, h=None, r=None, e=None, feather=0):
        """fill a rectangle (pixel coords, floats ok); feather softens its edge"""
        ys = np.arange(self.H)[:, None] + 0.5; xs = np.arange(self.W)[None, :] + 0.5
        if feather:
            m = ss(x0 - feather, x0 + feather, xs) * (1 - ss(x1 - feather, x1 + feather, xs)) * ss(y0 - feather, y0 + feather, ys) * (1 - ss(y1 - feather, y1 + feather, ys))
        else:
            m = ((xs >= x0) & (xs < x1) & (ys >= y0) & (ys < y1)).astype(F32)
        self.blend(m, col, h, r, e)
        return m

    def blend(self, m, col=None, h=None, r=None, e=None):
        if col is not None: self.c = self.c * (1 - m[..., None]) + np.array(col, F32) * m[..., None] if np.ndim(col) == 1 else self.c * (1 - m[..., None]) + col * m[..., None]
        if h is not None: self.h = self.h * (1 - m) + h * m
        if r is not None: self.r = self.r * (1 - m) + r * m
        if e is not None: self.e = self.e * (1 - m[..., None]) + np.array(e, F32) * m[..., None] if np.ndim(e) == 1 else self.e * (1 - m[..., None]) + e * m[..., None]

    def draw(self, fn, col=None, h=None, r=None, e=None, blur=0):
        """draw with PIL into a mask (fn(draw) paints white), then blend"""
        im = Image.new('L', (self.W, self.H), 0); fn(ImageDraw.Draw(im))
        if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
        m = np.asarray(im, F32) / 255.0; self.blend(m, col, h, r, e); return m

    def text(self, s, xy, size, font='sans', col=(1, 1, 1), h=None, r=None, e=None, anchor='mm', blur=0, stroke=0):
        f = ImageFont.truetype(FONTS[font], int(size))
        return self.draw(lambda d: d.text(xy, s, font=f, fill=255, anchor=anchor, stroke_width=stroke, stroke_fill=255), col, h, r, e, blur)

    def grime(self, amount, seed, scale=6):
        self.mul(1 - amount * fbm(self.H, self.W, scale, max(1, scale * self.H / self.W), 4, seed))


def fit_text(s, w, h, font):
    """the largest size at which s fits in w x h"""
    size = h
    while size > 6:
        f = ImageFont.truetype(FONTS[font], int(size)); b = f.getbbox(s)
        if b[2] - b[0] <= w and b[3] - b[1] <= h: return size
        size *= 0.93
    return 6


# =================================================================== the city band: tile materials (painted at 2x)
# (name, page rows, tile_m, u_period_m, painter, notes) - the page width is the material's u period (8 m)
def p_metal_rib(H, W, seed):
    """PBR-profile ribbed metal panel: a major rib every ~0.31 m (26 in 8 m), two minor ribs in each pan; oil-canning
    in the pans, faint vertical weathering (research §1, metal building)"""
    p = Paint(H, W, (0.80, 0.80, 0.79), 0.42); x = (np.arange(W) % (W / 26)) / (W / 26)
    prof = ss(0.0, 0.03, x) * (1 - ss(0.13, 0.16, x)) + 0.18 * (ss(0.43, 0.45, x) * (1 - ss(0.47, 0.49, x)) + ss(0.69, 0.71, x) * (1 - ss(0.73, 0.75, x)))
    p.h = np.broadcast_to(prof[None, :], (H, W)).astype(F32).copy()
    oil = fbm(H, W, 26, 1, 3, seed); p.h += (1 - prof)[None, :] * (oil - 0.5) * 0.08
    p.mul(0.93 + 0.07 * prof[None, :] + 0.04 * (fbm(H, W, 60, 1, 3, seed + 1) - 0.5))
    p.mul(1 - 0.07 * streaks(H, W, [0], H * 0.9, 0.35, seed + 2))
    return p, 6.0


def p_imp(H, W, seed):
    """insulated metal panel: 1 m panels, a tight tongue-and-groove joint, shallow flutes; very clean"""
    p = Paint(H, W, (0.88, 0.88, 0.87), 0.36); x = (np.arange(W) % (W / 8)) / (W / 8)
    joint = 1 - ss(0.0, 0.006, x) * (1 - ss(0.994, 1.0, x)); flute = 0.25 * (0.5 + 0.5 * np.cos(x * 2 * np.pi * 10))
    p.h = np.broadcast_to((flute - joint * 1.5)[None, :], (H, W)).astype(F32).copy()
    p.mul(1 - 0.35 * joint[None, :]); p.mul(0.98 + 0.03 * fbm(H, W, 16, 1, 3, seed))
    return p, 4.0


def p_tiltup(H, W, seed):
    """painted tilt-up concrete, 4 m tile: an 8 m panel with its joint, a double reveal at 3.0 m, faint trowel mottle,
    rain dirt hanging under the reveal (research §1, §2 tilt-up)"""
    p = Paint(H, W, (0.76, 0.74, 0.70), 0.86); z = lambda m: H - m / 4.0 * H   # (metres above the tile base -> row)
    p.mul(0.96 + 0.06 * fbm(H, W, 10, 3, 5, seed)); p.mul(0.985 + 0.02 * fbm(H, W, 120, 60, 2, seed + 1))
    for zt, zb in ((3.20, 3.15), (3.00, 2.95)):
        p.rect(0, z(zt), W, z(zb), col=(0.55, 0.54, 0.51), h=-1.0, r=0.9, feather=0.6)
    p.rect(0, 0, 4, H, col=(0.45, 0.44, 0.42), h=-1.0); p.rect(W - 4, 0, W, H, col=(0.45, 0.44, 0.42), h=-1.0)
    p.mul(1 - 0.16 * streaks(H, W, [int(z(2.95))], H * 0.22, 0.45, seed + 2))
    p.mul(1 - 0.10 * streaks(H, W, [0], H * 0.12, 0.3, seed + 3))
    return p, 5.0


def p_cmu(H, W, seed):
    """split-face concrete block 0.4 x 0.2 m, running bond, recessed mortar, each unit its own tone and broken face"""
    p = Paint(H, W, (0.64, 0.60, 0.54), 0.92); rows = 4; uh = H / rows; uw = W / 20; rng = np.random.default_rng(seed)
    ys = np.arange(H)[:, None]; xs = np.arange(W)[None, :]
    course = (ys // uh).astype(int); off = (course % 2) * uw / 2; ux = ((xs + off) // uw).astype(int)
    tone = rng.uniform(0.88, 1.08, (rows, 21)).astype(F32); p.mul(tone[course % rows, ux % 21])
    face = fbm(H, W, 120, 24, 4, seed + 1); p.h = face * 0.9; p.mul(0.9 + 0.2 * face)
    fy = (ys % uh) / uh; fx = ((xs + off) % uw) / uw
    mortar = 1 - ss(0.0, 0.07, fy) * (1 - ss(0.93, 1.0, fy)) * ss(0.0, 0.035, fx) * (1 - ss(0.965, 1.0, fx))
    p.blend(mortar.astype(F32), col=(0.70, 0.68, 0.64), h=-0.6, r=0.95)
    p.mul(1 - 0.06 * streaks(H, W, [0], H * 0.6, 0.3, seed + 2))
    return p, 5.0


def p_panel(H, W, seed):
    """fibre-cement rainscreen panels 1.6 x 2.4 m: open reveal joints, a fastener at each corner, slight panel-to-panel
    tone (the colour comes from the tint: colour blocking on bump-outs, research §2 apartments)"""
    p = Paint(H, W, (0.84, 0.83, 0.81), 0.82); pw = W / 5; rng = np.random.default_rng(seed)
    xs = np.arange(W)[None, :]; ys = np.arange(H)[:, None]; k = (xs // pw).astype(int)
    p.mul(np.broadcast_to(rng.uniform(0.95, 1.04, 6).astype(F32)[k % 5], (H, W))); p.mul(0.985 + 0.03 * fbm(H, W, 30, 9, 4, seed + 1))
    fx = (xs % pw) / pw; fy = ys / H
    joint = 1 - ss(0.0, 0.006, fx) * (1 - ss(0.994, 1.0, fx)) * ss(0.0, 0.02, fy) * (1 - ss(0.98, 1.0, fy))
    p.blend(joint.astype(F32), col=(0.18, 0.18, 0.18), h=-1.0)
    for cx in (0.06, 0.94):
        for cy in (0.06, 0.94):
            p.draw(lambda d, cx=cx, cy=cy: [d.ellipse([i * pw + cx * pw - 3, cy * H - 3, i * pw + cx * pw + 3, cy * H + 3], fill=255) for i in range(5)], col=(0.6, 0.6, 0.6), h=0.4)
    p.mul(1 - 0.08 * streaks(H, W, [0, int(H * 0.98)], H * 0.25, 0.3, seed + 2))
    return p, 4.0


def p_curtain(H, W, seed, floors=2):
    """unitised curtain wall, two floors a tile (the builder sets the tile to two storeys so the floors line up):
    mullions every 1.6 m, a spandrel of back-painted glass below each sill (0.9 m), sky reflection with pane-to-pane
    shifts, blinds and dark rooms; at night, a third of the rooms lit (emissive)"""
    p = Paint(H, W, (0.30, 0.38, 0.45), 0.07); rng = np.random.default_rng(seed); fh = H / floors; npn = 5; pw = W / npn
    ys = np.arange(H)[:, None].astype(F32); xs = np.arange(W)[None, :].astype(F32)
    fl = (ys // fh).astype(int); zf = 1 - (ys % fh) / fh   # (0 at the floor's slab, 1 at the next)
    sky = 0.55 + 0.35 * zf - 0.12 * fbm(H, W, 3, floors, 3, seed)
    pane = (xs // pw).astype(int) + npn * fl
    shift = rng.uniform(-0.08, 0.1, (floors * npn + 1,)).astype(F32)[pane]
    p.c = np.dstack([0.25 + 0.30 * (sky + shift), 0.32 + 0.33 * (sky + shift), 0.40 + 0.34 * (sky + shift)]).astype(F32)
    p.c *= (0.96 + 0.08 * fbm(H, W, 40, 6 * floors, 3, seed + 1))[..., None]   # (the warp in the glass)
    vision = zf > 0.25
    blinds = rng.random(floors * npn + 1) < 0.22; dark = rng.random(floors * npn + 1) < 0.15; lit = rng.random(floors * npn + 1) < 0.35
    bl = blinds[pane] & vision & (zf > 0.25 + (1 - rng.uniform(0.2, 0.9, floors * npn + 1)[pane]) * 0.7)
    p.blend((bl & (np.sin(ys * 1.6) > -0.2)).astype(F32), col=(0.70, 0.70, 0.66), r=0.6)
    p.blend((dark[pane] & vision).astype(F32) * 0.6, col=(0.08, 0.10, 0.12))
    spandrel = (zf <= 0.25).astype(F32)
    p.blend(spandrel, col=(0.16, 0.22, 0.27), r=0.2)
    glow = (lit[pane] & vision & ~bl).astype(F32) * (0.6 + 0.4 * fbm(H, W, 10, 4, 2, seed + 3))
    p.e = np.dstack([glow, glow * 0.86, glow * 0.62]).astype(F32)
    fx = (xs % pw) / pw; mull = 1 - ss(0.0, 0.018, fx) * (1 - ss(0.982, 1.0, fx))
    tr = ss(0.23, 0.24, zf) * (1 - ss(0.255, 0.265, zf)) + (1 - ss(0.0, 0.02, zf)) + ss(0.985, 1.0, zf)
    frame = np.clip(np.maximum(mull, tr), 0, 1).astype(F32)
    p.blend(frame, col=(0.20, 0.21, 0.22), h=1.0, r=0.45, e=(0, 0, 0))
    return p, 3.0


def p_ribbon(H, W, seed):
    """a ribbon window band (1980s office park): reflective bronze-grey glass, thin mullions every 1.6 m; the builder
    sets the tile to the band's height"""
    p = Paint(H, W, (0.3, 0.3, 0.3), 0.06); rng = np.random.default_rng(seed); pw = W / 5
    ys = np.arange(H)[:, None].astype(F32); xs = np.arange(W)[None, :].astype(F32); z = 1 - ys / H
    pane = (xs // pw).astype(int); sh = rng.uniform(-0.06, 0.08, 6).astype(F32)[pane]
    s = 0.35 + 0.4 * z + sh - 0.1 * fbm(H, W, 6, 1, 3, seed)
    p.c = np.dstack([0.22 + 0.32 * s, 0.24 + 0.30 * s, 0.25 + 0.30 * s]).astype(F32)
    lit = rng.random(6) < 0.3; g = np.broadcast_to(lit[pane].astype(F32), (H, W)) * (0.5 + 0.3 * z)
    p.e = np.dstack([g, g * 0.86, g * 0.62]).astype(F32)
    fx = (xs % pw) / pw; mull = (1 - ss(0.0, 0.012, fx) * (1 - ss(0.988, 1.0, fx))) * np.ones_like(ys)
    p.blend(mull.astype(F32), col=(0.16, 0.16, 0.16), h=1.0, r=0.4, e=(0, 0, 0))
    return p, 3.0


def p_precast(H, W, seed):
    """light precast concrete, sandblasted: fine exposed-aggregate speckle, a joint each 8 m"""
    p = Paint(H, W, (0.80, 0.78, 0.74), 0.84)
    sp = fbm(H, W, 400, 50, 2, seed); p.mul(0.94 + 0.12 * sp); p.h = sp * 0.5
    p.mul(0.97 + 0.05 * fbm(H, W, 8, 1, 4, seed + 1))
    p.rect(0, 0, 3, H, col=(0.5, 0.49, 0.47), h=-1.0); p.rect(W - 3, 0, W, H, col=(0.5, 0.49, 0.47), h=-1.0)
    p.mul(1 - 0.08 * streaks(H, W, [0], H * 0.8, 0.3, seed + 2))
    return p, 4.0


def p_membrane(H, W, seed):
    """single-ply membrane roof (TPO), 3 m sheets: a heat-welded lap seam, ponding stains, walk-worn dirt"""
    p = Paint(H, W, (0.86, 0.86, 0.84), 0.72)
    p.mul(0.97 + 0.04 * fbm(H, W, 30, 6, 4, seed))
    pond = ss(0.58, 0.72, fbm(H, W, 6, 2, 4, seed + 1)); p.mul(1 - 0.12 * pond)
    p.rect(0, 0, W, 5, col=(0.92, 0.92, 0.9), h=0.6, feather=1); p.rect(0, 5, W, 7, col=(0.62, 0.62, 0.6), h=-0.3)
    p.mul(1 - 0.05 * fbm(H, W, 80, 20, 2, seed + 2))
    return p, 2.0


def p_stucco_sand(H, W, seed):
    """sand-finish stucco (the most common commercial finish): an even fine grain, faint trowel blotches"""
    p = Paint(H, W, (0.88, 0.87, 0.84), 0.92)
    g = fbm(H, W, 500, 60, 2, seed); p.h = g * 0.8; p.mul(0.95 + 0.08 * g)
    p.mul(0.975 + 0.04 * fbm(H, W, 14, 2, 4, seed + 1))
    return p, 3.0


CITY_TILES = [   # name, quarter page rows, tile_m, painter, notes
    ('W_metal_rib', 16, 1.0, p_metal_rib, 'ribbed metal wall panel (PBR profile), tint = paint colour'),
    ('W_imp', 16, 1.0, p_imp, 'insulated metal panel (cold storage, data centres)'),
    ('W_tiltup', 48, 4.0, p_tiltup, 'painted tilt-up concrete: 8 m panels, a double reveal at 3.0 m'),
    ('W_cmu', 32, 0.8, p_cmu, 'split-face concrete block, running bond'),
    ('W_panel', 32, 2.4, p_panel, 'fibre-cement panels 1.6 x 2.4 m (colour blocking by tint)'),
    ('W_curtain', 96, 7.2, p_curtain, 'curtain wall, TWO floors a tile: builders set tile_m = 2 x floor height'),
    ('W_ribbon_glass', 24, 1.0, p_ribbon, 'ribbon window glass band: builders set tile_m = the band height'),
    ('W_precast', 24, 1.0, p_precast, 'sandblasted precast concrete'),
    ('R_membrane', 32, 3.0, p_membrane, 'single-ply membrane roof, 3 m sheets'),
    ('W_sand', 32, 1.0, p_stucco_sand, 'sand-finish stucco'),
]
CITY_SWATCHES = {'S_metal_rib': (0.80, 0.80, 0.79), 'S_imp': (0.88, 0.88, 0.87), 'S_tiltup': (0.75, 0.73, 0.69), 'S_cmu': (0.62, 0.58, 0.53),
                 'S_panel': (0.83, 0.82, 0.80), 'S_precast': (0.79, 0.77, 0.73), 'S_membrane': (0.85, 0.85, 0.83), 'S_mullion': (0.21, 0.22, 0.23),
                 'S_seal': (0.05, 0.05, 0.05), 'S_rubber': (0.09, 0.09, 0.08), 'S_acm': (0.74, 0.75, 0.76), 'S_accent': (0.95, 0.95, 0.95),
                 'S_galv': (0.62, 0.63, 0.63), 'S_sand': (0.87, 0.86, 0.83), 'S_bronze': (0.36, 0.27, 0.17), 'S_glassdk': (0.16, 0.22, 0.27)}


# =================================================================== the city band: detail cards (painted at 2x)
def c_dock(H, W, seed):
    """a dock door 3.0 x 3.0 m in its black vinyl seal (head pad, side pads), two rubber bumpers, a stop-and-go light"""
    p = Paint(H, W, (0.06, 0.06, 0.06), 0.9); s = W / 3.6
    p.rect(0.3 * s, 0.6 * s, 3.3 * s, 3.6 * s, col=(0.86, 0.86, 0.84), h=0.5, r=0.5)
    for k in range(1, 5):   # (sectional panels and their joints)
        y = 0.6 * s + k * 0.6 * s; p.rect(0.3 * s, y - 2, 3.3 * s, y + 1, col=(0.55, 0.55, 0.54), h=0.0)
    for i in range(4):
        x = 0.55 * s + i * 0.72 * s; p.rect(x, 1.55 * s, x + 0.5 * s, 1.8 * s, col=(0.12, 0.15, 0.18), h=0.2, r=0.1)
    p.rect(0.0, 0.0, 3.6 * s, 0.6 * s, col=(0.07, 0.07, 0.07), h=1.0)
    for x in (0.02 * s, 3.36 * s): p.rect(x, 3.1 * s, x + 0.22 * s, 3.6 * s, col=(0.13, 0.12, 0.11), h=1.0, r=0.95)
    p.rect(3.36 * s, 0.75 * s, 3.55 * s, 1.15 * s, col=(0.15, 0.15, 0.15)); p.rect(3.39 * s, 0.79 * s, 3.52 * s, 0.93 * s, col=(0.9, 0.1, 0.1), e=(1.0, 0.1, 0.05))
    p.rect(3.39 * s, 0.97 * s, 3.52 * s, 1.11 * s, col=(0.1, 0.6, 0.2))
    p.grime(0.18, seed, 4)
    return p


def c_grille(H, W, seed):
    """a storefront with its roll-down security grille half down: the hood, perforated slats, a bottom bar"""
    p = Paint(H, W, (0.2, 0.24, 0.28), 0.1); s = W / 2.4; ys = np.arange(H)[:, None]
    p.mul(np.broadcast_to((0.7 + 0.5 * (1 - ys / H)), (H, W)).astype(F32))
    p.rect(0, 0, W, 0.25 * s, col=(0.55, 0.56, 0.57), h=1.0, r=0.4)
    down = 1.7 * s
    for y in np.arange(0.25 * s, down, 0.075 * s):
        p.rect(0, y, W, y + 0.06 * s, col=(0.68, 0.69, 0.7), h=0.6, r=0.35); p.rect(0, y + 0.06 * s, W, y + 0.075 * s, col=(0.25, 0.25, 0.25), h=-0.2)
    p.draw(lambda d: [d.ellipse([x - 1.2, y - 1.2, x + 1.2, y + 1.2], fill=255) for y in np.arange(0.29 * s, down, 0.075 * s) for x in np.arange(4, W, 7)], col=(0.15, 0.15, 0.15))
    p.rect(0, down, W, down + 0.08 * s, col=(0.45, 0.45, 0.45), h=1.0)
    p.rect(0, H - 0.35 * s, W, H, col=(0.5, 0.48, 0.45), h=0.5, r=0.8)
    p.rect(0, 0, 0.06 * s, H, col=(0.55, 0.55, 0.55), h=1); p.rect(W - 0.06 * s, 0, W, H, col=(0.55, 0.55, 0.55), h=1)
    p.grime(0.15, seed, 5)
    return p


def c_store_t(H, W, seed):
    """a storefront bay: aluminium frame, transom lights over a transom bar, two display lites, a tiled kick plate
    (bulkhead); shelves inside, lit at night (research §2: the textbook storefront)"""
    p = Paint(H, W, (0.25, 0.30, 0.34), 0.08); s = W / 2.4; ys = np.arange(H)[:, None]; rng = np.random.default_rng(seed)
    p.mul(np.broadcast_to(0.75 + 0.45 * (1 - ys / H), (H, W)).astype(F32))
    for k in range(4):   # (shelves and goods behind the glass)
        y = 1.6 * s + k * 0.42 * s
        p.rect(0.15 * s, y, 2.25 * s, y + 0.05 * s, col=(0.35, 0.33, 0.3))
        for x in np.arange(0.2 * s, 2.2 * s, 0.09 * s):
            c = rng.uniform(0.2, 0.8, 3); p.rect(x, y - rng.uniform(0.12, 0.3) * s, x + 0.06 * s, y, col=c * 0.6 + 0.1)
    p.e[int(0.8 * s):int(3.1 * s)] = np.array([0.75, 0.68, 0.55], F32) * 0.8
    al = (0.72, 0.73, 0.74)
    for x0, x1 in ((0, 0.07), (1.165, 1.235), (2.33, 2.4)): p.rect(x0 * s, 0, x1 * s, H, col=al, h=1.0, r=0.35, e=(0, 0, 0))
    p.rect(0, 0, W, 0.07 * s, col=al, h=1, r=0.35, e=(0, 0, 0)); p.rect(0, 0.72 * s, W, 0.8 * s, col=al, h=1, r=0.35, e=(0, 0, 0))
    p.rect(0, 3.1 * s, W, 3.16 * s, col=al, h=1, r=0.35, e=(0, 0, 0))
    p.rect(0, 3.16 * s, W, H, col=(0.18, 0.42, 0.42), h=0.6, r=0.3, e=(0, 0, 0))   # (the bulkhead: glazed tile)
    for x in np.arange(0, W, 0.15 * s): p.rect(x, 3.16 * s, x + 1.5, H, col=(0.6, 0.62, 0.6), h=0)
    for y in np.arange(3.16 * s, H, 0.15 * s): p.rect(0, y, W, y + 1.5, col=(0.6, 0.62, 0.6), h=0)
    for x0, x1 in ((0.07, 1.165), (1.235, 2.33)):
        p.rect(x0 * s, 0.07 * s, x1 * s, 0.72 * s, col=(0.42, 0.5, 0.56), r=0.06)   # (transom: prism glass reads pale)
    return p


def c_store_bars(H, W, seed):
    """a corner-store window: security bars, hand-painted bubble lettering, posters, a neon OPEN sign (research §2:
    San Diego vernacular)"""
    p = Paint(H, W, (0.22, 0.25, 0.28), 0.1); s = W / 2.4; rng = np.random.default_rng(seed)
    p.mul(np.broadcast_to(0.8 + 0.4 * (1 - np.arange(H)[:, None] / H), (H, W)).astype(F32))
    for i in range(5):   # (posters taped inside)
        x = rng.uniform(0.1, 1.8) * s; y = rng.uniform(1.2, 2.2) * s; c = rng.choice([(0.9, 0.2, 0.15), (0.95, 0.8, 0.2), (0.2, 0.4, 0.8), (0.95, 0.95, 0.9)])
        p.rect(x, y, x + 0.42 * s, y + 0.55 * s, col=np.array(c) * 0.85)
        p.rect(x + 0.05 * s, y + 0.08 * s, x + 0.37 * s, y + 0.16 * s, col=(0.1, 0.1, 0.1))
    p.text('BEER·WINE', (W / 2, 0.42 * s), 0.34 * s, 'round', col=(0.98, 0.85, 0.15), stroke=3)
    p.text('LOTTO', (W / 2, 0.82 * s), 0.3 * s, 'round', col=(0.95, 0.25, 0.2), stroke=3)
    m = p.draw(lambda d: d.rounded_rectangle([0.7 * s, 1.0 * s, 1.7 * s, 1.35 * s], 8, outline=255, width=4), col=(0.3, 0.5, 1.0), e=(0.2, 0.4, 1.0), blur=1)
    p.text('OPEN', (1.2 * s, 1.18 * s), 0.25 * s, 'sans', col=(1.0, 0.4, 0.3), e=(1.0, 0.15, 0.08), blur=1)
    for x in np.arange(0.06 * s, W, 0.13 * s): p.rect(x, 0, x + 0.035 * s, H, col=(0.12, 0.12, 0.12), h=1.0, r=0.5, e=(0, 0, 0))
    for y in (0.05 * s, 1.5 * s, 2.9 * s): p.rect(0, y, W, y + 0.05 * s, col=(0.12, 0.12, 0.12), h=1.0, e=(0, 0, 0))
    p.grime(0.12, seed, 5)
    return p


def c_hmdoor(H, W, seed):
    """a painted hollow-metal service door: frame, lever, kick plate, scuffs"""
    p = Paint(H, W, (0.6, 0.61, 0.6), 0.55); s = W / 1.0
    p.rect(0, 0, W, 0.06 * s, col=(0.4, 0.4, 0.4), h=1); p.rect(0, 0, 0.06 * s, H, col=(0.4, 0.4, 0.4), h=1); p.rect(W - 0.06 * s, 0, W, H, col=(0.4, 0.4, 0.4), h=1)
    p.rect(0.08 * s, H - 0.3 * s, W - 0.08 * s, H - 0.02 * s, col=(0.7, 0.7, 0.72), h=0.4, r=0.3)
    p.rect(0.72 * s, 1.0 * s, 0.86 * s, 1.06 * s, col=(0.75, 0.75, 0.76), h=1.0, r=0.25)
    p.grime(0.2, seed, 3); p.mul(1 - 0.1 * ss(0.6, 1.0, np.broadcast_to(np.arange(H)[:, None] / H, (H, W))))
    return p


def c_elec(H, W, seed):
    """a meter bank: grey enclosure, round meters, a breaker door, conduit, a yellow warning label"""
    p = Paint(H, W, (0.58, 0.6, 0.6), 0.5); s = W / 1.2
    p.rect(0.05 * s, 0.05 * s, W - 0.05 * s, H - 0.05 * s, col=(0.64, 0.66, 0.66), h=0.6)
    for i in range(3):
        cx = (0.25 + i * 0.35) * s; p.draw(lambda d, cx=cx: d.ellipse([cx - 0.11 * s, 0.25 * s, cx + 0.11 * s, 0.47 * s], fill=255), col=(0.75, 0.8, 0.82), h=1.0, r=0.1)
        p.draw(lambda d, cx=cx: d.ellipse([cx - 0.05 * s, 0.31 * s, cx + 0.05 * s, 0.41 * s], fill=255), col=(0.2, 0.2, 0.2))
    p.rect(0.15 * s, 0.65 * s, 1.05 * s, 1.35 * s, col=(0.6, 0.62, 0.62), h=0.3); p.rect(0.9 * s, 0.95 * s, 0.97 * s, 1.05 * s, col=(0.3, 0.3, 0.3))
    p.rect(0.25 * s, 0.75 * s, 0.6 * s, 0.9 * s, col=(0.95, 0.8, 0.1)); p.text('DANGER', (0.425 * s, 0.825 * s), 0.08 * s, 'sans', col=(0.1, 0.1, 0.1))
    p.grime(0.2, seed, 3)
    return p


def c_louvre(H, W, seed):
    """a drainable louvre: a frame and many angled blades (each lit on top, shadowed beneath)"""
    p = Paint(H, W, (0.55, 0.56, 0.56), 0.45); s = W / 2.4; ys = np.arange(H)[:, None].astype(F32)
    ph = (ys % (0.1 * s)) / (0.1 * s); blade = 0.35 + 0.65 * ph; p.mul(np.broadcast_to(blade, (H, W)).astype(F32)); p.h = np.broadcast_to(ph, (H, W)).astype(F32).copy()
    for a in ((0, 0, W, 0.06 * s), (0, H - 0.06 * s, W, H), (0, 0, 0.06 * s, H), (W - 0.06 * s, 0, W, H)): p.rect(*a, col=(0.6, 0.61, 0.6), h=1.0)
    for x in np.arange(0.8 * s, W - 0.1 * s, 0.8 * s): p.rect(x, 0, x + 0.04 * s, H, col=(0.5, 0.5, 0.5), h=1.0)
    p.grime(0.15, seed, 4)
    return p


def c_breeze(H, W, seed):
    """a mid-century breeze-block screen: 4 x 4 blocks, each a circle in a square with four petals cut through"""
    p = Paint(H, W, (0.86, 0.85, 0.82), 0.9); n = 4; b = W / n
    for i in range(n):
        for j in range(n):
            x, y = i * b, j * b
            p.draw(lambda d, x=x, y=y: [d.pieslice([x + b * 0.1, y + b * 0.1, x + b * 0.9, y + b * 0.9], a, a + 70, fill=255) for a in (10, 100, 190, 280)], col=(0.06, 0.06, 0.07), h=-1.0)
            p.draw(lambda d, x=x, y=y: d.ellipse([x + b * 0.38, y + b * 0.38, x + b * 0.62, y + b * 0.62], fill=255), col=(0.86, 0.85, 0.82), h=0)
            p.rect(x, y, x + b, y + 2, col=(0.7, 0.69, 0.66), h=-0.3); p.rect(x, y, x + 2, y + b, col=(0.7, 0.69, 0.66), h=-0.3)
    p.grime(0.12, seed, 3)
    return p


def c_perf(H, W, seed):
    """a perforated aluminium screen (garages, plant): a hole grid whose holes grow across the panel"""
    p = Paint(H, W, (0.72, 0.73, 0.74), 0.4); step = W / 26
    p.draw(lambda d: [d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=255) for x in np.arange(step / 2, W, step) for y in np.arange(step / 2, H, step)
                      for r_ in [step * (0.12 + 0.3 * (0.5 + 0.5 * math.sin(x / W * 3.1 + y / H * 1.7)))]], col=(0.08, 0.09, 0.1), h=-1.0)
    p.rect(0, 0, W, 3, col=(0.5, 0.5, 0.5), h=1); p.rect(0, H - 3, W, H, col=(0.5, 0.5, 0.5), h=1)
    return p


def c_quatrefoil(H, W, seed):
    """a quatrefoil window (Mission Revival): a stucco surround with the four-lobed opening, leaded glass"""
    p = Paint(H, W, (0.92, 0.9, 0.86), 0.9); c = W / 2; r = W * 0.2
    m = p.draw(lambda d: [d.ellipse([c + dx * r - r, c + dy * r - r, c + dx * r + r, c + dy * r + r], fill=255) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))] + [d.rectangle([c - r, c - r, c + r, c + r], fill=255)],
               col=(0.24, 0.3, 0.36), h=-1.0, r=0.1, e=(0.6, 0.45, 0.3))
    p.draw(lambda d: (d.line([c, c - 2 * r, c, c + 2 * r], fill=255, width=3), d.line([c - 2 * r, c, c + 2 * r, c], fill=255, width=3)), col=(0.15, 0.15, 0.15), e=(0, 0, 0))
    return p


def c_bell(H, W, seed):
    """an arched bell opening (espadaña): dark inside, a bronze bell hanging from its beam"""
    p = Paint(H, W, (0.92, 0.9, 0.86), 0.9)
    p.draw(lambda d: (d.rectangle([W * 0.1, H * 0.35, W * 0.9, H], fill=255), d.ellipse([W * 0.1, H * 0.0 + W * 0.05, W * 0.9, H * 0.35 + W * 0.3], fill=255)), col=(0.07, 0.06, 0.06), h=-1.0)
    p.rect(W * 0.1, H * 0.3, W * 0.9, H * 0.33, col=(0.3, 0.2, 0.1))
    p.draw(lambda d: (d.polygon([(W * 0.5 - W * 0.12, H * 0.38), (W * 0.5 + W * 0.12, H * 0.38), (W * 0.5 + W * 0.25, H * 0.72), (W * 0.5 - W * 0.25, H * 0.72)], fill=255)), col=(0.45, 0.33, 0.16), h=0.8, r=0.35)
    return p


def c_wallpack(H, W, seed):
    """a wall-pack light: a dark bronze housing, the glass lens (emissive)"""
    p = Paint(H, W, (0.2, 0.17, 0.13), 0.5)
    p.rect(W * 0.12, H * 0.35, W * 0.88, H * 0.9, col=(0.85, 0.85, 0.8), h=0.6, r=0.1, e=(1.0, 0.92, 0.75), feather=1)
    p.rect(0, 0, W, H * 0.18, col=(0.14, 0.12, 0.1), h=1.0)
    return p


def c_mural(H, W, seed):
    """a mural (painted side walls of corner stores and taco shops): a retro sunset over the sea, striped sun,
    palms and waves, signed in the corner"""
    p = Paint(H, W, (0.9, 0.5, 0.3), 0.9); ys = np.arange(H)[:, None].astype(F32) / H
    sky = np.dstack([0.98 - 0.2 * ys, 0.45 + 0.35 * ys, 0.55 - 0.1 * ys]); p.c[:] = np.broadcast_to(sky, (H, W, 3))
    p.c[: int(H * 0.25)] = p.c[: int(H * 0.25)] * np.array([0.65, 0.55, 1.0], F32)
    sx, sy, sr = W * 0.55, H * 0.6, H * 0.28
    p.draw(lambda d: d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=255), col=(1.0, 0.85, 0.3))
    for k in range(5):
        y = sy + sr * (0.1 + k * 0.18); p.rect(sx - sr, y, sx + sr, y + sr * 0.06 * (1 + k * 0.4), col=(0.98, 0.55, 0.45))
    p.rect(0, H * 0.66, W, H, col=(0.1, 0.35, 0.55))
    for k in range(6):
        y = H * (0.7 + k * 0.05); p.draw(lambda d, y=y: d.line([(x, y + 3 * math.sin(x / 14 + k)) for x in range(0, W, 4)], fill=255, width=3), col=(0.85, 0.95, 1.0))
    for px_, ht in ((W * 0.12, 0.85), (W * 0.2, 0.7), (W * 0.86, 0.9)):
        p.draw(lambda d, px_=px_, ht=ht: (d.line([(px_, H), (px_ + W * 0.02, H * (1 - ht))], fill=255, width=6),
                                         [d.pieslice([px_ - W * 0.08 + W * 0.02, H * (1 - ht) - H * 0.12, px_ + W * 0.08 + W * 0.02, H * (1 - ht) + H * 0.12], a, a + 28, fill=255) for a in range(180, 360, 30)]),
               col=(0.08, 0.06, 0.1))
    p.rect(0, 0, W, 6, col=(0.2, 0.1, 0.2)); p.rect(0, H - 6, W, H, col=(0.2, 0.1, 0.2)); p.rect(0, 0, 6, H, col=(0.2, 0.1, 0.2)); p.rect(W - 6, 0, W, H, col=(0.2, 0.1, 0.2))
    p.text('Barrio Sol', (W * 0.92, H * 0.94), H * 0.06, 'italic', col=(1, 1, 1), anchor='rm')
    p.grime(0.12, seed, 5); p.h = fbm(H, W, 200, 120, 2, seed) * 0.4
    return p


def c_hangar_win(H, W, seed):
    """the window band across a hangar door leaf: a frame and twelve small dark lites"""
    p = Paint(H, W, (0.62, 0.63, 0.63), 0.45)
    for i in range(12):
        x = W * (0.02 + i * 0.0816); p.rect(x, H * 0.18, x + W * 0.07, H * 0.82, col=(0.17, 0.22, 0.26), h=-0.6, r=0.08)
    return p


def c_ghost(H, W, seed):
    """a painted wall sign on a side wall, sun-faded: 'HOTEL SAN MIGUEL · ROOMS · BATHS'. Tint it to the wall."""
    p = Paint(H, W, (0.9, 0.89, 0.86), 0.9); p.mul(0.96 + 0.06 * fbm(H, W, 30, 10, 4, seed)); p.h = fbm(H, W, 300, 100, 2, seed + 1) * 0.6
    fade = 0.55 + 0.45 * fbm(H, W, 8, 3, 4, seed + 2)
    p.rect(W * 0.03, H * 0.06, W * 0.97, H * 0.94, col=(0.45, 0.17, 0.14))
    p.text('HOTEL SAN MIGUEL', (W / 2, H * 0.38), fit_text('HOTEL SAN MIGUEL', W * 0.88, H * 0.42, 'serif'), 'serif', col=(0.95, 0.9, 0.78))
    p.text('ROOMS · BATHS · BY THE WEEK', (W / 2, H * 0.75), fit_text('ROOMS · BATHS · BY THE WEEK', W * 0.8, H * 0.2, 'sans'), 'sans', col=(0.95, 0.9, 0.78))
    base = np.array([0.9, 0.89, 0.86], F32); p.c = p.c * fade[..., None] + base * (1 - fade[..., None]) * 0.95
    return p


def c_skylight(H, W, seed):
    """a skylight seen from above: a curb, a frame and a milky dome"""
    p = Paint(H, W, (0.5, 0.5, 0.5), 0.6); ys = np.arange(H)[:, None] / H; xs = np.arange(W)[None, :] / W
    d = 1 - np.maximum(np.abs(xs - 0.5) * 2, np.abs(ys - 0.5) * 2)
    p.blend((d > 0.12).astype(F32), col=(0.85, 0.88, 0.88), r=0.15); p.h = np.clip(d * 2, 0, 1).astype(F32)
    p.mul(0.85 + 0.15 * d)
    return p


def c_hatch(H, W, seed):
    """a roof hatch from above: a ribbed galvanised lid on its curb"""
    p = Paint(H, W, (0.6, 0.61, 0.62), 0.45); xs = np.arange(W)[None, :]
    p.h = np.broadcast_to((np.sin(xs / W * 2 * np.pi * 6) * 0.5 + 0.5).astype(F32), (H, W)).copy(); p.mul(0.9 + 0.1 * p.h)
    p.rect(0, 0, W, 4, col=(0.4, 0.4, 0.4), h=1); p.rect(0, H - 4, W, H, col=(0.4, 0.4, 0.4), h=1)
    return p


CITY_CARDS = [   # name, size_m (w, h), painter, glow, notes
    ('O_dock', (3.6, 3.6), c_dock, True, 'dock door in its seal, bumpers, stop/go light: bottom at dock height (1.2 m)'),
    ('O_grille', (2.4, 3.0), c_grille, False, 'storefront with a roll-down grille half down'),
    ('O_store_t', (2.4, 3.6), c_store_t, True, 'storefront bay: transom, two lites, tiled bulkhead, shelves inside'),
    ('O_store_bars', (2.4, 3.0), c_store_bars, True, 'corner-store window: bars, painted lettering, posters, neon OPEN'),
    ('O_hmdoor', (1.0, 2.2), c_hmdoor, False, 'hollow-metal service door'),
    ('O_elec', (1.2, 1.5), c_elec, False, 'electrical meter bank'),
    ('O_louvre', (2.4, 1.2), c_louvre, False, 'drainable louvre (plant rooms, data centres)'),
    ('O_breeze', (1.6, 1.6), c_breeze, False, 'breeze-block screen (4 x 4 blocks)'),
    ('O_perf', (2.0, 2.0), c_perf, False, 'perforated metal screen'),
    ('O_quatrefoil', (1.0, 1.0), c_quatrefoil, True, 'quatrefoil window'),
    ('O_bell', (1.0, 1.4), c_bell, False, 'arched bell opening with its bell'),
    ('O_wallpack', (0.4, 0.3), c_wallpack, True, 'wall-pack light'),
    ('O_mural', (5.0, 3.0), c_mural, False, 'mural: retro sunset, sea, palms'),
    ('O_hangar_win', (4.0, 0.8), c_hangar_win, False, 'hangar door window band'),
    ('O_ghost', (6.0, 2.0), c_ghost, False, 'faded painted wall sign (tint to the wall)'),
    ('O_skylight', (1.2, 2.4), c_skylight, False, 'skylight, seen from above'),
    ('O_hatch', (1.0, 1.0), c_hatch, False, 'roof hatch, seen from above'),
]


# =================================================================== the sign page (ag_signs.py)
def t_bronze(H, W, seed):
    """cast bronze with its patina: brown metal, green verdigris gathering in the low places and in streaks"""
    p = Paint(H, W, (0.38, 0.27, 0.16), 0.45); f = fbm(H, W, 12, 12 * H / W, 5, seed)
    pat = ss(0.45, 0.7, f) * 0.8 + 0.3 * streaks(H, W, [0, H // 2], H * 0.5, 0.5, seed + 1)
    p.blend(np.clip(pat, 0, 1).astype(F32), col=(0.28, 0.48, 0.40), r=0.75); p.h = f
    return p, 2.0


def t_granite(H, W, seed):
    """grey granite, honed: a speckle of dark and light grains"""
    p = Paint(H, W, (0.6, 0.59, 0.58), 0.55); g = fbm(H, W, 300, 300 * H / W, 2, seed)
    p.mul(0.75 + 0.5 * g); p.blend(ss(0.78, 0.82, g).astype(F32), col=(0.15, 0.14, 0.15)); p.h = g * 0.3
    return p, 2.0


def t_grating(H, W, seed):
    """a catwalk's bar grating (seen from above or below)"""
    p = Paint(H, W, (0.05, 0.05, 0.05), 0.6); xs = np.arange(W)[None, :]; ys = np.arange(H)[:, None]
    bars = ((xs % 6) < 2) | ((ys % 24) < 2); p.blend(np.broadcast_to(bars, (H, W)).astype(F32), col=(0.55, 0.56, 0.56), h=1.0, r=0.5)
    return p, 1.0


def t_galv(H, W, seed):
    """galvanised steel: spangle mottle, rust bleeding from the joints"""
    p = Paint(H, W, (0.66, 0.67, 0.67), 0.4); p.mul(0.9 + 0.15 * fbm(H, W, 60, 60 * H / W, 3, seed))
    p.blend(0.5 * streaks(H, W, [0], H * 0.6, 0.25, seed + 1), col=(0.5, 0.3, 0.18))
    return p, 1.0


SIGN_TILES = [('T_bronze', 24, 1.0, t_bronze, 'bronze with patina (statues, plaques)'), ('T_granite', 24, 1.0, t_granite, 'granite (plinths, monument bases)'),
              ('T_grating', 16, 1.0, t_grating, 'catwalk grating'), ('T_galv', 16, 1.0, t_galv, 'galvanised steel (poles, frames)')]
SIGN_SWATCHES = {'S_black': (0.04, 0.04, 0.04), 'S_white': (0.93, 0.93, 0.92), 'S_red': (0.75, 0.12, 0.1), 'S_teal': (0.1, 0.55, 0.55),
                 'S_yellow': (0.95, 0.78, 0.12), 'S_cream': (0.93, 0.88, 0.76), 'S_navy': (0.1, 0.16, 0.35), 'S_galv': (0.64, 0.65, 0.65),
                 'S_bronze': (0.36, 0.27, 0.17), 'S_granite': (0.55, 0.54, 0.53), 'S_pink': (0.95, 0.55, 0.65), 'S_orange': (0.95, 0.5, 0.15)}


def ad(H, W, seed, bg, lines, art=None):
    """a printed billboard face: a background, artwork, big short lines (a billboard is read in seconds)"""
    p = Paint(H, W, bg[0], 0.7); ys = np.arange(H)[:, None] / H
    p.c[:] = np.broadcast_to(np.array(bg[0], F32) * (1 - ys[..., None]) + np.array(bg[1], F32) * ys[..., None], (H, W, 3))
    if art: art(p)
    for s, (x, y), sz, font, col in lines:
        p.text(s, (x * W, y * H), fit_text(s, W * sz[0], H * sz[1], font), font, col=col, stroke=0)
    p.grime(0.08, seed, 6); return p


def a_beer(p):
    W, H = p.W, p.H
    p.draw(lambda d: (d.rounded_rectangle([W * 0.78, H * 0.3, W * 0.86, H * 0.98], 10, fill=255), d.rectangle([W * 0.805, H * 0.08, W * 0.835, H * 0.32], fill=255)), col=(0.35, 0.18, 0.05), r=0.2)
    p.rect(W * 0.785, H * 0.5, W * 0.855, H * 0.75, col=(0.95, 0.85, 0.55))


def a_sun(p):
    W, H = p.W, p.H
    p.draw(lambda d: d.ellipse([W * 0.02, H * 0.25, W * 0.2, H * 1.2], fill=255), col=(1.0, 0.8, 0.3))
    for k in range(4): p.rect(0, H * (0.75 + k * 0.06), W * 0.3, H * (0.77 + k * 0.06), col=(0.15, 0.4, 0.6))


def a_wifi(p):
    W, H = p.W, p.H
    for k in range(3):
        r = H * (0.18 + k * 0.17); p.draw(lambda d, r=r: d.arc([W * 0.85 - r, H * 0.75 - r, W * 0.85 + r, H * 0.75 + r], 225, 315, fill=255, width=int(H * 0.07)), col=(1, 1, 1))


def a_scales(p):
    W, H = p.W, p.H
    p.rect(0, 0, W * 0.3, H, col=(0.08, 0.1, 0.18)); p.text('§', (W * 0.15, H * 0.5), H * 0.8, 'serif', col=(0.85, 0.7, 0.3))


def a_taco(p):
    W, H = p.W, p.H
    p.draw(lambda d: d.chord([W * 0.62, H * 0.15, W * 0.98, H * 1.3], 180, 360, fill=255), col=(0.95, 0.8, 0.35))
    p.draw(lambda d: d.chord([W * 0.66, H * 0.28, W * 0.94, H * 1.1], 190, 350, fill=255), col=(0.3, 0.6, 0.2))


def a_vote(p):
    W, H = p.W, p.H
    for k in range(5): p.rect(0, H * k / 5, W, H * (k + 0.5) / 5, col=(0.8, 0.15, 0.15) if k % 2 == 0 else (0.95, 0.95, 0.95))
    p.rect(0, 0, W * 0.3, H * 0.5, col=(0.1, 0.16, 0.4))


def neon(H, W, seed, draw, cols, back=(0.07, 0.07, 0.08), width=6, glow=6):
    """neon on its backing: each stroke a glass tube (bright core, coloured halo, a raised round section in the
    normal map); the emissive layer carries the glow. draw(d, k) draws stroke group k in white."""
    p = Paint(H, W, back, 0.6)
    for k, col in enumerate(cols):
        col = np.array(col, F32)
        tube = Image.new('L', (W, H), 0); draw(ImageDraw.Draw(tube), k, width)
        t = np.asarray(tube, F32) / 255
        halo = np.asarray(tube.filter(ImageFilter.GaussianBlur(glow)), F32) / 255
        p.c = p.c * (1 - 0.6 * halo[..., None]) + col * 0.6 * halo[..., None]
        p.blend(t, col=0.45 + 0.55 * col, r=0.1); p.h = np.maximum(p.h, np.asarray(tube.filter(ImageFilter.GaussianBlur(1.5)), F32) / 255)
        p.e = np.maximum(p.e, np.clip(col * (t[..., None] * 1.0 + halo[..., None] * 0.9), 0, 1))
    return p


def ntext(s, font, frac=0.78):
    def draw(d, k, w, s=s):
        W, H = d.im.size; f = ImageFont.truetype(FONTS[font], int(fit_text(s, W * 0.9, H * frac, font)))
        d.text((W / 2, H / 2), s, font=f, fill=0, anchor='mm', stroke_width=max(2, w // 2), stroke_fill=255)
    return draw


def n_arrow(d, k, w):
    W, H = d.im.size
    if k == 0:   # (the arrow's outline)
        pts = [(W * 0.05, H * 0.35), (W * 0.7, H * 0.35), (W * 0.7, H * 0.12), (W * 0.96, H * 0.5), (W * 0.7, H * 0.88), (W * 0.7, H * 0.65), (W * 0.05, H * 0.65)]
        d.line(pts + [pts[0]], fill=255, width=w, joint='curve')
    else:        # (the chaser bulbs along its shaft)
        for x in np.arange(W * 0.1, W * 0.68, W * 0.06): d.ellipse([x - w, H * 0.5 - w, x + w, H * 0.5 + w], fill=255)


def n_star(d, k, w):
    W, H = d.im.size; c = (W / 2, H / 2)
    for a in range(0, 360, 30 if k == 0 else 15):
        r = (0.46 if k == 0 else 0.3) * min(W, H); t = math.radians(a + (0 if k == 0 else 7))
        d.line([c, (c[0] + r * math.cos(t), c[1] + r * math.sin(t))], fill=255, width=max(2, w - 2 * k))


def n_palm(d, k, w):
    W, H = d.im.size
    if k == 0: d.line([(W * 0.5, H * 0.98), (W * 0.45, H * 0.55), (W * 0.52, H * 0.3)], fill=255, width=w, joint='curve')
    else:
        for a in (200, 235, 270, 305, 340):
            t = math.radians(a); d.arc([W * 0.52 - W * 0.4, H * 0.3 - H * 0.12, W * 0.52 + W * 0.4, H * 0.3 + H * 0.3], a - 30, a, fill=255, width=w)


def n_border(inner):
    def draw(d, k, w):
        W, H = d.im.size
        if k == 0: d.rounded_rectangle([w * 2, w * 2, W - w * 2, H - w * 2], int(H * 0.15), outline=255, width=w)
        else: inner(d, k - 1, w)
    return draw


def cab_motel(H, W, seed):
    """a 1950s motel cabinet: a trapezoid face of teal and cream, the name in italic script, 'Pool · TV' (research §3)"""
    p = Paint(H, W, (0.07, 0.07, 0.08), 0.6)
    p.draw(lambda d: d.polygon([(W * 0.0, H * 0.05), (W * 1.0, H * 0.15), (W * 0.92, H * 0.95), (W * 0.06, H * 0.88)], fill=255), col=(0.12, 0.58, 0.58), h=0.5)
    p.draw(lambda d: d.polygon([(W * 0.05, H * 0.12), (W * 0.95, H * 0.2), (W * 0.88, H * 0.62), (W * 0.1, H * 0.58)], fill=255), col=(0.95, 0.92, 0.82), h=0.6)
    p.text('Sea Breeze', (W * 0.5, H * 0.38), fit_text('Sea Breeze', W * 0.75, H * 0.36, 'italic'), 'italic', col=(0.85, 0.2, 0.18), e=(1.0, 0.25, 0.2), blur=0)
    p.text('POOL · COLOR TV · AIR COOLED', (W * 0.5, H * 0.75), fit_text('POOL · COLOR TV · AIR COOLED', W * 0.72, H * 0.13, 'sans'), 'sans', col=(1, 1, 1), e=(0.8, 0.9, 1.0))
    p.grime(0.15, seed, 5); return p


def panel_face(H, W, seed, s, bg, fg, font='sans', sub=None):
    """a lit sign cabinet's face (pylon tenant panel, blade, monument): a translucent face that glows at night"""
    # (a light face with dark letters is a routed face: the face opaque at night, the letters lit through it; a dark
    #  face glows through its colour with its light letters)
    routed = sum(bg) / 3 > 0.6; le = np.array((0.95, 0.93, 0.85) if routed else fg, F32)
    p = Paint(H, W, bg, 0.35); p.e[:] = np.array(bg, F32) * (0.04 if routed else 0.55)
    big = fit_text(s, W * 0.86, H * (0.55 if sub else 0.7), font)
    p.text(s, (W / 2, H * (0.42 if sub else 0.5)), big, font, col=fg, e=le)
    if sub: p.text(sub, (W / 2, H * 0.8), fit_text(sub, W * 0.8, H * 0.2, 'sansr'), 'sansr', col=fg, e=le * 0.8)
    p.rect(0, 0, W, 3, col=(0.7, 0.7, 0.7), e=(0, 0, 0)); p.rect(0, H - 3, W, H, col=(0.7, 0.7, 0.7), e=(0, 0, 0))
    p.grime(0.06, seed, 4); return p


def blade_face(H, W, seed, s, bg, fg):
    p = Paint(H, W, bg, 0.35); n = len(s)
    for i, ch in enumerate(s):
        p.text(ch, (W / 2, H * (i + 0.5) / n), min(W * 0.8, H / n * 0.85), 'sans', col=fg, e=np.array(fg, F32))
    p.draw(lambda d: d.rectangle([3, 3, W - 4, H - 4], outline=255, width=3), col=fg, e=np.array(fg, F32) * 0.8)
    return p


def plaque(H, W, seed):
    p = Paint(H, W, (0.36, 0.27, 0.17), 0.4); p.mul(0.9 + 0.2 * fbm(H, W, 20, 10, 3, seed))
    p.draw(lambda d: d.rectangle([4, 4, W - 5, H - 5], outline=255, width=3), col=(0.75, 0.6, 0.35), h=1.0)
    p.text('FOUNDERS', (W / 2, H * 0.35), fit_text('FOUNDERS', W * 0.8, H * 0.3, 'serif'), 'serif', col=(0.8, 0.65, 0.38), h=1.0)
    p.text('MCMXV', (W / 2, H * 0.7), fit_text('MCMXV', W * 0.5, H * 0.22, 'serif'), 'serif', col=(0.8, 0.65, 0.38), h=1.0)
    return p


SIGN_CARDS = [   # name, size_m, painter(H, W, seed), glow, notes
    ('AD_brew', (14.6, 4.3), lambda H, W, s: ad(H, W, s, ((0.95, 0.75, 0.2), (0.85, 0.4, 0.1)), [('CROWN BREW', (0.38, 0.4), (0.68, 0.45), 'sans', (0.15, 0.08, 0.05)), ("San Diego's coldest since 1912", (0.38, 0.8), (0.6, 0.18), 'italic', (0.2, 0.1, 0.05))], a_beer), True, 'bulletin: beer'),
    ('AD_motel', (14.6, 4.3), lambda H, W, s: ad(H, W, s, ((0.25, 0.6, 0.85), (0.95, 0.75, 0.5)), [('SEA BREEZE MOTEL', (0.6, 0.35), (0.7, 0.35), 'sans', (1, 1, 1)), ('POOL · NEXT EXIT →', (0.6, 0.78), (0.6, 0.25), 'sans', (0.1, 0.2, 0.35))], a_sun), True, 'bulletin: motel'),
    ('AD_fiber', (14.6, 4.3), lambda H, W, s: ad(H, W, s, ((0.35, 0.1, 0.55), (0.15, 0.05, 0.3)), [('1 GIG $39', (0.4, 0.38), (0.6, 0.5), 'sans', (1, 0.85, 0.2)), ('SUNSET FIBER', (0.4, 0.82), (0.5, 0.22), 'sans', (1, 1, 1))], a_wifi), True, 'bulletin: internet'),
    ('AD_law', (14.6, 4.3), lambda H, W, s: ad(H, W, s, ((0.98, 0.98, 0.96), (0.9, 0.9, 0.88)), [('HURT? CALL ROSALES', (0.65, 0.35), (0.65, 0.33), 'sans', (0.1, 0.12, 0.3)), ('1-800-555-0144', (0.65, 0.75), (0.55, 0.3), 'sans', (0.75, 0.1, 0.1))], a_scales), True, 'bulletin: injury lawyer'),
    ('AD_taco', (7.5, 3.7), lambda H, W, s: ad(H, W, s, ((0.15, 0.5, 0.25), (0.05, 0.3, 0.15)), [('TACOS EL REY', (0.32, 0.35), (0.6, 0.35), 'round', (1, 0.95, 0.85)), ('2 x $3 · 24 HRS', (0.32, 0.75), (0.55, 0.25), 'sans', (1, 0.8, 0.2))], a_taco), True, 'poster: taco shop'),
    ('AD_vote', (7.5, 3.7), lambda H, W, s: ad(H, W, s, ((0.95, 0.95, 0.95), (0.95, 0.95, 0.95)), [('YES ON C', (0.62, 0.55), (0.6, 0.6), 'sans', (0.1, 0.16, 0.4))], a_vote), False, 'poster: ballot measure'),
    ('NE_motel', (4.0, 1.2), lambda H, W, s: neon(H, W, s, ntext('MOTEL', 'sans'), [(1.0, 0.2, 0.15)]), True, 'neon: MOTEL'),
    ('NE_vacancy', (3.0, 0.8), lambda H, W, s: neon(H, W, s, ntext('VACANCY', 'cond'), [(0.3, 0.6, 1.0)], width=4, glow=4), True, 'neon: VACANCY'),
    ('NE_open', (1.6, 0.8), lambda H, W, s: neon(H, W, s, n_border(ntext('OPEN', 'sans', 0.55)), [(0.3, 0.55, 1.0), (1.0, 0.25, 0.15)], width=4, glow=4), True, 'neon: OPEN in a border'),
    ('NE_tacos', (3.0, 1.0), lambda H, W, s: neon(H, W, s, ntext('Tacos', 'italic'), [(1.0, 0.55, 0.1)]), True, 'neon: Tacos'),
    ('NE_liquor', (3.0, 1.0), lambda H, W, s: neon(H, W, s, ntext('LIQUOR', 'sans'), [(1.0, 0.15, 0.2)]), True, 'neon: LIQUOR'),
    ('NE_donuts', (3.0, 1.0), lambda H, W, s: neon(H, W, s, ntext('DONUTS', 'round'), [(1.0, 0.45, 0.75)]), True, 'neon: DONUTS'),
    ('NE_cocktails', (3.2, 1.0), lambda H, W, s: neon(H, W, s, ntext('Cocktails', 'italic'), [(0.3, 1.0, 0.6)]), True, 'neon: Cocktails'),
    ('NE_diner', (2.6, 1.0), lambda H, W, s: neon(H, W, s, ntext('DINER', 'free'), [(1.0, 0.85, 0.3)]), True, 'neon: DINER'),
    ('NE_arrow', (4.0, 1.8), lambda H, W, s: neon(H, W, s, n_arrow, [(1.0, 0.3, 0.1), (1.0, 0.9, 0.5)]), True, 'neon: arrow with chaser bulbs'),
    ('NE_star', (1.6, 1.6), lambda H, W, s: neon(H, W, s, n_star, [(1.0, 0.85, 0.3), (1.0, 0.4, 0.2)], width=4, glow=4), True, 'neon: starburst'),
    ('NE_palm', (1.4, 2.0), lambda H, W, s: neon(H, W, s, n_palm, [(1.0, 0.55, 0.1), (0.2, 1.0, 0.4)], width=4, glow=4), True, 'neon: palm'),
    ('CB_motel', (4.0, 2.4), cab_motel, True, 'motel cabinet face (trapezoid)'),
    ('PY_market', (3.2, 1.0), lambda H, W, s: panel_face(H, W, s, 'CROWN MARKET', (0.9, 0.12, 0.1), (1, 1, 1)), True, 'pylon tenant panel'),
    ('PY_lav', (3.2, 1.0), lambda H, W, s: panel_face(H, W, s, 'LAVANDERÍA', (0.1, 0.3, 0.7), (1, 1, 1), sub='coin laundry'), True, 'pylon tenant panel'),
    ('PY_nails', (3.2, 1.0), lambda H, W, s: panel_face(H, W, s, 'NAIL SPA', (0.98, 0.9, 0.95), (0.8, 0.2, 0.5)), True, 'pylon tenant panel'),
    ('PY_pho', (3.2, 1.0), lambda H, W, s: panel_face(H, W, s, 'PHO 88', (0.95, 0.8, 0.15), (0.6, 0.05, 0.05), sub='noodles · rice'), True, 'pylon tenant panel'),
    ('PY_plaza', (4.0, 1.6), lambda H, W, s: panel_face(H, W, s, 'PLAZA DEL MAR', (0.08, 0.35, 0.4), (0.98, 0.9, 0.7), 'serif'), True, 'pylon top panel'),
    ('MO_park', (5.0, 1.5), lambda H, W, s: panel_face(H, W, s, 'MESA BUSINESS PARK', (0.92, 0.91, 0.88), (0.15, 0.2, 0.25), 'sansr', sub='9650 - 9700'), False, 'monument face'),
    ('BL_hotel', (0.9, 3.0), lambda H, W, s: blade_face(H, W, s, 'HOTEL', (0.6, 0.08, 0.08), (1.0, 0.9, 0.6)), True, 'blade sign face'),
    ('BL_bar', (0.9, 2.0), lambda H, W, s: blade_face(H, W, s, 'BAR', (0.05, 0.05, 0.06), (0.3, 0.8, 1.0)), True, 'blade sign face'),
    ('PL_plaque', (0.8, 0.45), plaque, False, 'bronze plaque'),
]


# =================================================================== packing and output
def skyline_pack(items, W, H):
    """bottom-left skyline packing of (name, w, h) into W x H; returns {name: (x, y)} or None"""
    sky = np.zeros(W, int); out = {}
    for name, w, h in sorted(items, key=lambda t: (-t[2], -t[1])):
        best = None
        for x in range(0, W - w + 1, 2):
            y = sky[x:x + w].max()
            if y + h <= H and (best is None or y < best[1]): best = (x, y)
        if best is None: return None
        out[name] = best; sky[best[0]:best[0] + w] = best[1] + h + 2
    return out


def paint_band(W, tiles, swatches, cards, band_h, seed0):
    """paints one band (quarter px W x band_h): the tiles full-width with 2-row wrapped padding above and below,
    a row of 8 px swatches, the cards packed under them. Returns quarter-res colour+rough (RGBA), height-normal (at
    half res), emissive (full quarter res), and the regions (px in the band)."""
    S = 2; col = np.zeros((band_h * S, W * S, 3), F32); rgh = np.ones((band_h * S, W * S), F32) * 0.8
    nrm = np.zeros((band_h * S, W * S, 3), F32); nrm[..., 2] = 1; nrm = nrm * 0.5 + 0.5; emi = np.zeros((band_h * S, W * S, 3), F32)
    regions = {}; y = 0
    for i, (name, rows, tile_m, fn, notes) in enumerate(tiles):
        p, ns = fn(rows * S, W * S, seed0 + i)
        n = normal_from(p.h, ns)
        for dst, src in ((col, p.c), (nrm, n), (emi, p.e)):
            dst[(y + 2) * S:(y + 2 + rows) * S] = src
            dst[y * S:(y + 2) * S] = src[-2 * S:]; dst[(y + 2 + rows) * S:(y + 4 + rows) * S] = src[:2 * S]   # (wrapped padding)
        rgh[(y + 2) * S:(y + 2 + rows) * S] = p.r; rgh[y * S:(y + 2) * S] = p.r[-2 * S:]; rgh[(y + 2 + rows) * S:(y + 4 + rows) * S] = p.r[:2 * S]
        regions[name] = {'kind': 'tile', 'qpx': [0, y + 2, W, y + 2 + rows], 'tile_m': tile_m, 'u_period_m': 8.0, 'notes': notes}
        y += rows + 4
    x = 0
    for name, c in swatches.items():
        col[y * S:(y + 8) * S, x * S:(x + 8) * S] = np.array(c, F32); rgh[y * S:(y + 8) * S, x * S:(x + 8) * S] = 0.8
        regions[name] = {'kind': 'swatch', 'qpx_center': [x + 4, y + 4]}; x += 8
    y += 10
    avail = band_h - y; dens = 40.0
    while True:   # (cards: the most px per metre that still fits)
        items = [(n, int(math.ceil(sz[0] * dens)), int(math.ceil(sz[1] * dens))) for n, sz, fn, g, notes in cards]
        if all(w <= W for _, w, _ in items):
            pos = skyline_pack(items, W, avail)
            if pos: break
        dens *= 0.94
    for i, (name, sz, fn, glow, notes) in enumerate(cards):
        w, h = next((a, b) for n, a, b in items if n == name); cx, cy = pos[name]; cy += y
        p = fn(h * S, w * S, seed0 + 100 + i)
        col[cy * S:(cy + h) * S, cx * S:(cx + w) * S] = p.c; rgh[cy * S:(cy + h) * S, cx * S:(cx + w) * S] = p.r
        nrm[cy * S:(cy + h) * S, cx * S:(cx + w) * S] = normal_from(p.h, 3.0); emi[cy * S:(cy + h) * S, cx * S:(cx + w) * S] = p.e
        regions[name] = {'kind': 'opening', 'qpx': [cx, cy, cx + w, cy + h], 'size_m': list(sz), 'glow': glow, 'notes': notes}
    print('  cards at %.1f px/m (quarter page)' % dens)
    to8 = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
    cim = to8(col).resize((W, band_h), Image.LANCZOS); rim = to8(rgh).resize((W, band_h), Image.LANCZOS)
    return Image.merge('RGBA', (*cim.split(), rim)), to8(nrm), to8(emi), regions


def regions_to_uv(regions, page_w, page_h, y0):
    out = {}
    for k, r in regions.items():
        r = dict(r)
        if 'qpx' in r:
            x0, a, x1, b = r.pop('qpx'); r['uv'] = [x0 / page_w, (a + y0) / page_h, x1 / page_w, (b + y0) / page_h]
        if 'qpx_center' in r:
            cx, cy = r.pop('qpx_center'); r['uv_center'] = [cx / page_w, (cy + y0) / page_h]
        out[k] = r
    return out


def page(top_rgba, top_nrm, top_emi, band, W, H, nW, eW):
    """stack a top page (or None) and a band into one page; normal at nW wide, emissive at eW wide"""
    rgba, nrm, emi, _ = band
    col = Image.new('RGBA', (W, H)); y = 0
    if top_rgba: col.paste(top_rgba, (0, 0)); y = top_rgba.size[1]
    col.paste(rgba, (0, y))
    sc = nW / W; nim = Image.new('RGB', (nW, int(H * sc)), (128, 128, 255))
    if top_nrm: nim.paste(top_nrm.resize((nW, int(y * sc)), Image.LANCZOS), (0, 0))
    nim.paste(nrm.resize((nW, int(rgba.size[1] * sc)), Image.LANCZOS), (0, int(y * sc)))
    se = eW / W; eim = Image.new('RGB', (eW, int(H * se)), 0)
    if top_emi: eim.paste(top_emi.resize((eW, int(y * se)), Image.LANCZOS), (0, 0))
    eim.paste(emi.resize((eW, int(rgba.size[1] * se)), Image.LANCZOS), (0, int(y * se)))
    return col, nim, eim


def review(pages, dst):
    """the pages side by side with every region outlined and named"""
    ims = []
    for name, im, layout in pages:
        im = im.convert('RGB'); W, H = im.size; g = ImageDraw.Draw(im); f = ImageFont.truetype(FONTS['sansr'], 11)
        for k, r in layout.items():
            if 'uv' in r:
                u0, v0, u1, v1 = r['uv']; g.rectangle([u0 * W, v0 * H, u1 * W - 1, v1 * H - 1], outline=(255, 0, 0)); g.text((u0 * W + 2, v0 * H + 1), k, fill=(255, 255, 0), font=f)
            elif 'uv_center' in r:
                u, v = r['uv_center']; g.rectangle([u * W - 4, v * H - 4, u * W + 3, v * H + 3], outline=(0, 255, 255))
        ims.append(im)
    out = Image.new('RGB', (sum(i.size[0] for i in ims) + 20 * (len(ims) - 1), max(i.size[1] for i in ims)), (24, 24, 26)); x = 0
    for i in ims: out.paste(i, (x, 0)); x += i.size[0] + 20
    out.save(dst)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); astc = ag_textures.astc; sizes = json.load(open(OUT + '/sizes.json')) if os.path.exists(OUT + '/sizes.json') else {}
    # ---- city_q: the kit page quartered (as ag_textures does) + the band
    SRC = ag_textures.SRC; from PIL import ImageChops
    colk = Image.open(SRC + '/city_color.png').convert('RGB'); orm = Image.open(SRC + '/city_orm.png').convert('RGB')
    rgb = colk.resize((1024, 1024), Image.LANCZOS)
    metal = orm.split()[2].resize((1024, 1024), Image.LANCZOS).point(lambda v: 255 - int(v * 0.5)); rgb = ImageChops.multiply(rgb, Image.merge('RGB', (metal,) * 3))
    top = Image.merge('RGBA', (*rgb.split(), orm.split()[1].resize((1024, 1024), Image.LANCZOS)))
    topn = Image.open(SRC + '/city_normal.png').convert('RGB'); tope = Image.open(SRC + '/city_emissive.png').convert('RGB')
    print('city band'); band = paint_band(1024, CITY_TILES, CITY_SWATCHES, CITY_CARDS, 512, 7100)
    col, nim, eim = page(top, topn, tope, band, 1024, 1536, 512, 256)
    lay = {k: dict(v) for k, v in json.load(open(SRC + '/city_layout.json'))['regions'].items()}
    for k, r in lay.items():   # (the kit's regions keep their place: their v shrinks onto the taller page)
        if 'uv' in r: u0, v0, u1, v1 = r['uv']; r['uv'] = [u0, v0 * 1024 / 1536, u1, v1 * 1024 / 1536]
        if 'uv_center' in r: r['uv_center'] = [r['uv_center'][0], r['uv_center'][1] * 1024 / 1536]
        r.pop('px', None)
    lay.update(regions_to_uv(band[3], 1024, 1536, 1024))
    for nm, im in (('color', col), ('normal', nim), ('emissive', eim)): im.save('%s/city_q_%s.png' % (OUT, nm), optimize=True)
    json.dump({'page': [1024, 1536], 'notes': 'city_q: the kit city page (top 1024 rows) + ag_texmaker band', 'regions': lay}, open(OUT + '/city_q_layout.json', 'w'), indent=1)
    sizes['city'] = {'quarter_mb': round(sum(astc(*im.size) for im in (col, nim, eim)) / 2 ** 20, 2), 'color': list(col.size), 'normal': list(nim.size), 'emissive': list(eim.size), 'today_mb': 9.33}
    # ---- sign_q
    print('sign page'); sband = paint_band(1024, SIGN_TILES, SIGN_SWATCHES, SIGN_CARDS, 512, 7300)
    scol, snim, seim = page(None, None, None, sband, 1024, 512, 512, 512)
    slay = regions_to_uv(sband[3], 1024, 512, 0)
    for nm, im in (('color', scol), ('normal', snim), ('emissive', seim)): im.save('%s/sign_q_%s.png' % (OUT, nm), optimize=True)
    json.dump({'page': [1024, 512], 'notes': 'sign_q: ag_texmaker sign page (ag_signs.py)', 'regions': slay}, open(OUT + '/sign_q_layout.json', 'w'), indent=1)
    sizes['sign'] = {'quarter_mb': round(sum(astc(*im.size) for im in (scol, snim, seim)) / 2 ** 20, 2), 'color': list(scol.size), 'normal': list(snim.size), 'emissive': list(seim.size), 'today_mb': None, 'notes': 'new content'}
    json.dump(sizes, open(OUT + '/sizes.json', 'w'), indent=1)
    review([('city_q', col, lay), ('sign_q', scol, slay)], os.path.join(ROOT, 'review/assetgen_textures.png'))
    print({k: v.get('quarter_mb') for k, v in sizes.items()})
