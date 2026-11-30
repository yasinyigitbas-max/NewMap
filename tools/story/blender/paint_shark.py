"""Paints the shark's atlas (512, RGB, AO baked in) and the shared water foam texture (256, RGBA: left half wake
streaks, right half spray) used by the shark's wake and the splash.
  python3 tools/story/blender/paint_shark.py assets/story/shark"""
import sys, os, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import shark_shape as K

rng = np.random.default_rng(11)


def sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t, np.float32)[..., None]
    return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t


def noise(h, w, cell, seed=None):
    r = np.random.default_rng(seed) if seed is not None else rng
    g = r.random((h // cell + 3, w // cell + 3)).astype(np.float32)
    img = Image.fromarray((g * 255).astype(np.uint8)).resize(((w // cell + 3) * cell, (h // cell + 3) * cell), Image.BICUBIC)
    return np.asarray(img, np.float32)[:h, :w] / 255.0 - 0.5


def body():
    x0, y0, x1, y1 = K.BOX['body']
    H, W = y1 - y0, x1 - x0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    s = (xx + 0.5) / W
    a = (yy + 0.5) / H
    d = np.minimum(a, 1 - a)
    n1 = noise(H, W, 16) ; n2 = noise(H, W, 4)
    top = np.array((0.34, 0.38, 0.42)); belly = np.array((0.86, 0.86, 0.84))
    line = 0.27 + 0.035 * np.sin(s * 23.0) + 0.05 * n1 + 0.02 * (1 - s)     # ragged countershading line
    c = mix(top * (1 + n2[..., None] * 0.10 + n1[..., None] * 0.15), belly * (1 + n2[..., None] * 0.04), sm(line - 0.012, line + 0.012, d))
    c = mix(c, top * 0.82, sm(0.12, 0.0, d) * 0.6)                                         # darker along the spine
    # gills: five slits on each side
    for k in range(5):
        gs = K.GILLS[0] + (K.GILLS[1] - K.GILLS[0]) * k / 4
        ga = np.abs(s - gs) * W
        slit = sm(2.2, 0.6, ga) * sm(0.13, 0.17, d) * sm(0.36, 0.31, d)
        c = mix(c, (0.13, 0.12, 0.13), slit * 0.9)
    # eyes (black, a little shine), and the mouth crease under the snout
    for ea in (K.EYE[1], 1 - K.EYE[1]):
        de = np.hypot((s - K.EYE[0]) * W * 1.0, (a - ea) * H * 1.6)
        c = mix(c, (0.03, 0.03, 0.035), sm(5.0, 3.2, de))
        c = mix(c, (0.6, 0.6, 0.62), sm(1.4, 0.4, np.hypot((s - K.EYE[0]) * W - 1.3, (a - ea) * H * 1.6 + 1.2)))
    crease = sm(0.05, 0.0, np.abs(d - 0.42 - 0.04 * (s - 0.88) / 0.08)) * sm(0.86, 0.88, s) * sm(0.975, 0.955, s)
    c = mix(c, (0.25, 0.18, 0.19), crease * 0.8)
    palate = sm(0.885, 0.895, s) * sm(0.955, 0.945, s) * sm(0.44, 0.47, d)
    c = mix(c, (0.42, 0.20, 0.22), palate)
    # scars and the snout's pores
    for _ in range(14):
        ss, aa = rng.uniform(0.2, 0.8), rng.uniform(0.05, 0.3) * rng.choice([1, -1]) % 1.0
        ln = np.abs((s - ss) * W * 0.4 + (a - aa) * H * 0.9 * rng.uniform(-1, 1))
        sc = sm(1.0, 0.0, np.hypot((s - ss) * W / rng.uniform(10, 26), (a - aa) * H / 1.2)) * 0.25
        c = mix(c, (0.62, 0.62, 0.62), sc)
    pores = (rng.random((H, W)) > 0.985) * sm(0.9, 0.95, s) * sm(0.0, 0.3, d)
    c = mix(c, (0.16, 0.17, 0.19), pores * 0.7)
    ao = 1 - 0.18 * sm(0.38, 0.5, d) - 0.10 * sm(0.12, 0.0, s)
    return np.clip(c * ao[..., None], 0, 1)


def fin_box(name, kind):
    x0, y0, x1, y1 = K.BOX[name]
    H, W = y1 - y0, x1 - x0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = (xx + 0.5) / W, (yy + 0.5) / H          # u along the fin's chord / length, v 0 = root, 1 = tip
    n = noise(H, W, 8)
    top = np.array((0.33, 0.37, 0.41))
    c = top * (1 + n[..., None] * 0.18)[...]
    c = np.broadcast_to(c, (H, W, 3)).copy()
    c = mix(c, (0.18, 0.20, 0.23), sm(0.75, 0.98, v) * 0.7)            # darker tips
    c = mix(c, (0.46, 0.48, 0.50), sm(0.06, 0.0, np.minimum(u, 1 - u)) * 0.5)      # paler edges
    if kind == 'pector':
        c = mix(c, (0.80, 0.80, 0.78), sm(0.5, 0.9, u) * 0.25)
    return np.clip(c * (1 - 0.15 * sm(0.15, 0.0, v))[..., None], 0, 1)


def mouth():
    out = np.zeros((128, 128, 3), np.float32)
    n = noise(128, 64, 6)
    out[:, :64] = mix((0.38, 0.14, 0.16), (0.55, 0.26, 0.27), 0.5 + n)
    out[:, 64:] = (0.93, 0.92, 0.86)
    return out


def foam():
    """256 x 256 RGBA. Left half: wake streaks (u across the wake, v along it, tiling in v); right half: spray blobs."""
    img = np.zeros((256, 256, 4), np.float32)
    yy, xx = np.mgrid[0:256, 0:128].astype(np.float32)
    n = noise(256, 128, 4, 3) + noise(256, 128, 16, 4) * 1.5
    streak = 0.5 + 0.5 * np.sin(xx / 128 * 2 * math.pi * 9 + n[:, :] * 3)
    a = sm(0.15, 0.9, streak * (0.6 + n)) * sm(0.0, 0.2, xx / 128) * sm(1.0, 0.8, xx / 128)
    a = np.roll(a, 0, axis=0)
    a = (a + np.roll(a, 128, axis=0)) * 0.5        # tiles along v
    img[:, :128, :3] = 0.95
    img[:, :128, 3] = np.clip(a * 1.3, 0, 1)
    yy, xx = np.mgrid[0:256, 0:128].astype(np.float32)
    d = np.zeros((256, 128), np.float32)
    for _ in range(260):
        cx, cy, r = rng.uniform(4, 124), rng.uniform(4, 252), rng.uniform(2, 11)
        d = np.maximum(d, sm(r, r * 0.3, np.hypot(xx - cx, yy - cy)) * rng.uniform(0.5, 1.0))
    trails = sm(0.55, 0.95, 0.5 + 0.5 * np.sin(xx * 0.9 + noise(256, 128, 16, 7) * 9)) * sm(0.2, 0.9, yy / 256)
    mist = 0.55 * trails * (0.5 + noise(256, 128, 6, 6))
    img[:, 128:, :3] = 0.97
    img[:, 128:, 3] = np.clip(np.maximum(d, mist) * (0.75 + noise(256, 128, 8, 5)), 0, 1)
    return img


def main(out):
    os.makedirs(out, exist_ok=True)
    A = np.zeros((512, 512, 3), np.float32)
    A[0:256, :] = body()
    for nm in ('dorsal', 'caudal', 'pector', 'small'):
        x0, y0, x1, y1 = K.BOX[nm]
        A[y0:y1, x0:x1] = fin_box(nm, nm)
    A[384:512, 0:128] = mouth()
    A[384:512, 128:] = A[383:384, 128:]
    Image.fromarray((A * 255 + 0.5).astype(np.uint8), 'RGB').save(os.path.join(out, 'shark_atlas.png'), optimize=True)
    F = foam()
    Image.fromarray((F * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(out, 'water_foam.png'), optimize=True)
    print('PAINTED shark_atlas.png water_foam.png')


if __name__ == '__main__':
    main(sys.argv[1])
