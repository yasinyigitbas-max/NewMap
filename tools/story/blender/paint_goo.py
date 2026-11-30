"""Goo's two small textures: goo_color.png (256 RGBA: the jelly's greens with two eyes at the front; alpha = 1 jelly,
0 eye, so the glow skips the eyes) and goo_noise.png (128, tiling: R bubbles, G soft cloud) for the fake inside.
UVs are spherical: u round from the back (0) through the front (0.5); v top (0) to bottom (1).
  python3 tools/story/blender/paint_goo.py assets/story/goo"""
import sys, os, math
import numpy as np
from PIL import Image

rng = np.random.default_rng(5)
def sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t):
    t = np.asarray(t, np.float32)[..., None]; return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t
def tnoise(n, cell, seed):
    r = np.random.default_rng(seed); g = r.random((n // cell, n // cell)).astype(np.float32)
    g = np.tile(g, (3, 3))
    img = Image.fromarray((g * 255).astype(np.uint8)).resize((n * 3, n * 3), Image.BICUBIC)
    return np.asarray(img, np.float32)[n:2 * n, n:2 * n] / 255.0

out = sys.argv[1]
N = 256
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
u, v = (xx + 0.5) / N, (yy + 0.5) / N
c = mix((0.16, 0.62, 0.16), (0.30, 0.82, 0.22), tnoise(N, 32, 1))
c = mix(c, (0.10, 0.42, 0.10), sm(0.55, 1.0, v) * 0.6)          # darker underneath
c = mix(c, (0.55, 0.95, 0.45), sm(0.25, 0.0, v) * 0.35)         # paler top
alpha = np.ones((N, N), np.float32)
for eu in (0.5 - 0.058, 0.5 + 0.058):
    d = np.hypot((u - eu) * 1.0, (v - 0.37) * 0.62)
    eye = sm(0.034, 0.028, d)
    c = mix(c, (0.02, 0.05, 0.02), eye)
    alpha = np.minimum(alpha, 1 - eye)
    hl = sm(0.011, 0.005, np.hypot(u - eu + 0.010, (v - 0.37 + 0.012) * 0.62))
    c = mix(c, (0.95, 1.0, 0.95), hl)
img = np.dstack([np.clip(c, 0, 1), alpha])
Image.fromarray((img * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(out, 'goo_color.png'), optimize=True)
M = 128
yy, xx = np.mgrid[0:M, 0:M].astype(np.float32)
b = np.zeros((M, M), np.float32)
for _ in range(36):
    cx, cy, r = rng.uniform(0, M), rng.uniform(0, M), rng.uniform(1.5, 6)
    for ox in (-M, 0, M):
        for oy in (-M, 0, M):
            d = np.hypot(xx - cx - ox, yy - cy - oy)
            ring = sm(r, r * 0.7, d) - 0.6 * sm(r * 0.7, r * 0.3, d)          # a bubble: bright rim, darker middle
            b = np.maximum(b, ring * rng.uniform(0.5, 1.0))
cl = tnoise(M, 16, 2)
img = np.dstack([b, cl, np.zeros_like(b)])
Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB').save(os.path.join(out, 'goo_noise.png'), optimize=True)
print('PAINTED goo_color.png goo_noise.png')
