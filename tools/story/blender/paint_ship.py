"""The ship's 1024 atlas (exterior and interior, one material) and the placeholder picture of the island far below
(the glass floor). Alpha in the atlas = 0 where it glows (lights, screens, the emitter), 1 elsewhere.
  python3 tools/story/blender/paint_ship.py assets/story/ship
Layout (pixels, x0 y0 x1 y1) - shared with ship_build.py through SHIP_BOX."""
import sys, os, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ship_shape import SHIP_BOX  # noqa: E402
rng = np.random.default_rng(21)


def sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1); return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t, np.float32)[..., None]; return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t


def noise(h, w, cell, seed):
    r = np.random.default_rng(seed); g = r.random((h // cell + 3, w // cell + 3)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize(((w // cell + 3) * cell, (h // cell + 3) * cell), Image.BICUBIC)
    return np.asarray(im, np.float32)[:h, :w] / 255.0 - 0.5


def grid(h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return yy, xx


def panels(h, w, cw, ch, base, var, seam, seed, stagger=True):
    yy, xx = grid(h, w)
    row = np.floor(yy / ch)
    xo = xx + (row % 2) * cw * 0.5 * stagger
    col = np.floor(xo / cw)
    r = np.random.default_rng(seed)
    tab = r.random((int(h / ch) + 2, int(w / cw) + 3)).astype(np.float32)
    pv = tab[row.astype(int), (col.astype(int)) % tab.shape[1]]
    c = np.asarray(base, np.float32) * (1 + (pv[..., None] - 0.5) * var)
    fx = xo - col * cw; fy = yy - row * ch
    edge = np.minimum(np.minimum(fx, cw - fx), np.minimum(fy, ch - fy))
    c = c * (1 - seam * sm(2.5, 0.5, edge))[..., None] * (1 - 0.06 * sm(10, 2, edge))[..., None]
    rivet = sm(1.6, 0.6, np.hypot(fx - 5, fy - 5)) + sm(1.6, 0.6, np.hypot(fx - (cw - 5), fy - 5))
    c = c * (1 - 0.25 * np.clip(rivet, 0, 1))[..., None]
    return c


def paint():
    A = np.zeros((1024, 1024, 3), np.float32)
    AL = np.ones((1024, 1024), np.float32)
    def put(name, c, a=None):
        x0, y0, x1, y1 = SHIP_BOX[name]
        A[y0:y1, x0:x1] = np.clip(c, 0, 1)
        if a is not None:
            AL[y0:y1, x0:x1] = np.clip(a, 0, 1)
    # hull top: pearl panels, a teal accent line near the rim end (v -> 1)
    h = panels(512, 512, 128, 112, (0.80, 0.82, 0.80), 0.05, 0.28, 1)
    yy, xx = grid(512, 512)
    h = mix(h, (0.30, 0.62, 0.60), sm(0.86, 0.87, yy / 512) * sm(0.91, 0.90, yy / 512))
    h = h * (1 + noise(512, 512, 32, 2)[..., None] * 0.05) * (1 - 0.12 * sm(0.8, 1.0, yy / 512))[..., None]
    put('hull', h)
    # dome: dark teal glass with a soft streak; a faint glow from inside
    yy, xx = grid(256, 256)
    d = mix((0.06, 0.13, 0.15), (0.20, 0.34, 0.36), sm(0.0, 1.0, 1 - yy / 256) * 0.6)
    d = mix(d, (0.55, 0.70, 0.72), sm(0.06, 0.0, np.abs(xx / 256 - 0.3 - yy / 256 * 0.2)) * 0.5)
    put('dome', d, 0.82 + 0.0 * xx)
    # rim: gunmetal with a light every 64 px
    c = panels(256, 256, 64, 256, (0.20, 0.22, 0.24), 0.05, 0.6, 3, stagger=False)
    fx = xx % 64
    light = sm(13, 9, np.hypot(fx - 32, (yy - 128) * 0.5))
    c = mix(c, (0.45, 1.0, 0.72), light)
    put('rim', c, 1 - light)
    # underside: dark concentric panels, the green emitter at the inner end (v -> 1)
    yy, xx = grid(256, 512)
    c = panels(256, 512, 96, 40, (0.27, 0.29, 0.30), 0.08, 0.5, 4)
    em = sm(0.84, 0.90, yy / 256)
    c = mix(c, (0.40, 1.0, 0.35), em)
    put('under', c, 1 - em)
    # interior walls: off-white tall panels, a dark lower band, a line of small lights
    yy, xx = grid(256, 512)
    c = panels(256, 512, 64, 256, (0.74, 0.75, 0.73), 0.05, 0.5, 5, stagger=False)
    c = mix(c, (0.22, 0.24, 0.26), sm(0.80, 0.81, yy / 256))
    dots = sm(2.2, 1.0, np.hypot((xx % 16) - 8, yy - 40)) * 1.0
    c = mix(c, (0.55, 1.0, 0.75), dots)
    put('wall', c, 1 - dots)
    # floor: dark metal, circles and treads; ceiling: pale with radial seams
    yy, xx = grid(256, 256)
    r = np.hypot(xx - 128, yy - 128)
    f = (0.20, 0.21, 0.23) * (1 + 0.08 * np.sin(r * 0.8))[..., None] * (1 - 0.3 * sm(1.5, 0.3, np.abs((r % 32) - 16)))[..., None]
    put('floor', f * (1 + noise(256, 256, 16, 6)[..., None] * 0.1))
    ang = np.arctan2(yy - 128, xx - 128)
    cl = np.broadcast_to(np.array((0.82, 0.83, 0.82), np.float32), (256, 256, 3)).copy()
    cl = cl * (1 - 0.15 * sm(0.03, 0.0, np.abs(np.sin(ang * 8))))[..., None]
    put('ceil', cl)
    # props
    yy, xx = grid(128, 128)
    q = 0.5 + 0.5 * np.cos(xx / 128 * 2 * math.pi * 4) * np.cos(yy / 128 * 2 * math.pi * 4)
    put('seat', mix((0.20, 0.16, 0.30), (0.34, 0.28, 0.48), q))
    put('console', panels(128, 128, 128, 128, (0.86, 0.87, 0.86), 0.03, 0.12, 7, stagger=False) * (1 + noise(128, 128, 32, 15)[..., None] * 0.04))
    yy, xx = grid(128, 256)
    s = np.broadcast_to(np.array((0.02, 0.10, 0.10), np.float32), (128, 256, 3)).copy()
    glyph = (rng.random((16, 32)) > 0.55).astype(np.float32)
    g = np.kron(glyph, np.ones((8, 8)))[:128, :256] * sm(1.5, 2.5, (xx % 8)) * sm(1.5, 2.5, (yy % 8))
    s = mix(s, (0.35, 1.0, 0.75), g * 0.9)
    s = mix(s, (0.9, 0.8, 0.3), (sm(3, 1, np.abs(yy - 100)) * sm(40, 42, xx) * sm(200, 198, xx)))
    put('screen', s, 0.0 * s[..., 0])
    yy, xx = grid(128, 256)
    put('trim', (0.55, 0.57, 0.60) * (1 + 0.05 * np.sin(yy * 1.7))[..., None])
    yy, xx = grid(32, 256)
    put('strip', mix((0.6, 1.0, 0.8), (1.0, 1.0, 0.95), sm(14, 2, np.abs(yy - 16))), 0.0 * xx)
    yy, xx = grid(256, 256)
    sky = mix((0.62, 0.78, 0.95), (0.20, 0.42, 0.80), yy / 256)
    cloud = sm(0.1, 0.35, noise(256, 256, 48, 8) + 0.1) * sm(0.2, 0.6, yy / 256)
    put('port', mix(sky, (0.95, 0.96, 0.98), cloud * 0.8), 0.0 * xx)
    put('frame', (0.42, 0.44, 0.47) * (1 + noise(256, 256, 8, 9)[..., None] * 0.08))
    put('dark', np.broadcast_to(np.array((0.05, 0.05, 0.06), np.float32), (96, 256, 3)))
    return A, AL


def below():
    """A placeholder of the island seen from ~1.5 km: sea, a sand edge, streets, roofs, parks. Replace it with the
    bake's top-down ground picture (the far world already has it in memory)."""
    N = 512
    yy, xx = grid(N, N)
    u, v = xx / N, yy / N
    n = noise(N, N, 64, 10) * 0.08 + noise(N, N, 16, 11) * 0.02
    d = np.hypot((u - 0.5) * 1.2, (v - 0.52)) + n
    land = sm(0.36, 0.35, d)
    sea = mix((0.10, 0.28, 0.33), (0.05, 0.17, 0.24), sm(0.35, 0.6, d))
    c = sea * (1 + noise(N, N, 8, 12)[..., None] * 0.1)
    sand = sm(0.38, 0.355, d) * (1 - land)
    c = mix(c, (0.75, 0.70, 0.55), sand)
    blk = (0.55, 0.53, 0.50) * (1 + noise(N, N, 6, 13)[..., None] * 0.35)
    roofs = (rng.random((N // 6 + 1, N // 6 + 1)) > 0.35).astype(np.float32)
    rr = np.kron(roofs, np.ones((6, 6)))[:N, :N]
    city = mix((0.30, 0.40, 0.24), blk, rr)
    parks = sm(0.05, 0.0, noise(N, N, 40, 14) + 0.03)
    city = mix(city, (0.22, 0.38, 0.18), parks)
    street = np.maximum(sm(-0.4, 0.4, np.abs((xx % 24) - 12) - 10.5), sm(-0.4, 0.4, np.abs((yy % 24) - 12) - 10.5))
    city = mix(city, (0.22, 0.22, 0.23), street)
    c = mix(c, city, land)
    return np.clip(c, 0, 1)


def main(out):
    os.makedirs(out, exist_ok=True)
    A, AL = paint()
    Image.fromarray((np.dstack([A, AL]) * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(out, 'ship_atlas.png'), optimize=True)
    Image.fromarray((below() * 255 + 0.5).astype(np.uint8), 'RGB').save(os.path.join(out, 'ship_below_placeholder.png'), optimize=True)
    print('PAINTED ship_atlas.png ship_below_placeholder.png')


if __name__ == '__main__':
    main(sys.argv[1])
