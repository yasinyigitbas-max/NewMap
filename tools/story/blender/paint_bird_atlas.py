"""Paints the birds' 512 x 512 colour atlas (gull, pigeon, crow, the green-eye tile). Plain Python + numpy + PIL.
  python3 tools/story/blender/paint_bird_atlas.py assets/story/birds/bird_atlas.png
Layout: bird_shape.py. AO is baked into the colour (kit rule). No alpha (the material is opaque)."""
import sys, os, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import bird_shape as B

T = 256
rng = np.random.default_rng(7)
S = B.ring_s()                       # S[0] tail point, S[1..11] rings, S[12] beak tip
S_RING = S[1:-1]
s_neck0, s_neck1 = S_RING[5], S_RING[7]
s_head = S_RING[7]
s_eye = S_RING[B.EYE_RING]
s_beak = S_RING[10]


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t)[..., None]
    return np.asarray(a) * (1 - t) + np.asarray(b) * t


def noise(shape, scale, amp):
    h, w = shape
    g = rng.random((h // scale + 2, w // scale + 2))
    img = Image.fromarray((g * 255).astype(np.uint8)).resize((w + scale * 2, h + scale * 2), Image.BICUBIC)
    a = np.asarray(img, np.float32)[:h, :w] / 255.0
    return (a - 0.5) * 2 * amp


def feathers(sx, sy, along, across, amp):
    """Overlapping feather scallops: rows along the tube, lighter centres, dark edges."""
    u = sx / along
    v = sy / across + 0.5 * np.floor(u)
    fu = u - np.floor(u)
    fv = v - np.floor(v)
    edge = np.clip(1.0 - (np.abs(fv - 0.5) * 2) ** 2 - fu ** 2 * 0.6, 0, 1)
    return (edge - 0.6) * amp


def eye_disk(img, s_e, a_e, iris, ring_col, r_iris=0.0036, r_pupil=0.0017, r_ring=0.0047):
    """Radii in metres: the distance is measured on the bird, so the eye is round whatever the texel spacing."""
    yy, xx = np.mgrid[0:T, 0:B.LOFT_X[1]].astype(np.float32)
    s = B.px_to_s(xx + 0.5); a = (yy + 0.5) / T
    circ = 2 * math.pi * 0.0305
    d = np.hypot((s - s_e) * B.path_length(), (a - a_e) * circ)
    aa = 0.0006
    out = img[:, :B.LOFT_X[1]]
    out[:] = mix(out, ring_col, smooth(r_ring + aa, r_ring - aa, d))
    out[:] = mix(out, iris, smooth(r_iris + aa, r_iris - aa, d))
    out[:] = mix(out, (0.02, 0.02, 0.02), smooth(r_pupil + aa, r_pupil - aa, d))
    hl = np.hypot((s - s_e) * B.path_length() - 0.0008, (a - a_e) * circ + 0.0010 * (1 if a_e < 0.5 else -1))
    out[:] = mix(out, (0.95, 0.95, 0.92), smooth(0.0009, 0.0003, hl) * 0.9)


def paint_skin(kind):
    tile = np.zeros((T, T, 3), np.float32)
    # ---- the tube ----
    W = B.LOFT_X[1]
    yy, xx = np.mgrid[0:T, 0:W].astype(np.float32)
    s = B.px_to_s(xx)
    a = yy / T
    d = np.minimum(a, 1 - a)                     # 0 back, 0.25 side, 0.5 belly
    fe = feathers(xx, yy, 7.0, 9.0, 1.0)
    nz = noise((T, W), 6, 1.0)
    if kind == 'gull':
        white = np.array((0.93, 0.93, 0.91))
        mantle = np.array((0.60, 0.65, 0.70))
        c = np.broadcast_to(white, (T, W, 3)).copy()
        body = smooth(S_RING[0], S_RING[1], s) * (1 - smooth(S_RING[4], S_RING[5], s))
        c = mix(c, mantle, body * smooth(0.20, 0.13, d))
        c = mix(c, (0.80, 0.80, 0.80), smooth(0.07, 0.0, s) * 0.5)
        head = smooth(s_head, s_eye, s) * (1 - smooth(s_beak - 0.01, s_beak, s))
        c = mix(c, (0.78, 0.78, 0.78), head * np.clip(nz * 0.5 + 0.2, 0, 1) * 0.5)     # winter streaks
        c = c * (1 + fe[..., None] * 0.035 + nz[..., None] * 0.03)
        beak = smooth(s_beak - 0.004, s_beak + 0.004, s)
        bcol = mix((0.92, 0.76, 0.22), (0.86, 0.20, 0.12), smooth(0.86, 0.9, s) * smooth(0.33, 0.40, d))
        c = mix(c, bcol, beak)
        eye_iris, eye_ring = (0.92, 0.86, 0.45), (0.85, 0.45, 0.15)
    elif kind == 'pigeon':
        base = np.array((0.53, 0.56, 0.63))
        c = np.broadcast_to(base, (T, W, 3)).copy()
        c = mix(c, (0.62, 0.65, 0.72), smooth(0.2, 0.05, d) * (1 - smooth(S_RING[4], S_RING[6], s)))
        c = mix(c, (0.72, 0.74, 0.78), smooth(0.14, 0.04, d) * smooth(S_RING[0], S_RING[1], s) * (1 - smooth(S_RING[1], S_RING[2], s)))
        neck = smooth(s_neck0 - 0.03, s_neck0 + 0.02, s) * (1 - smooth(s_neck1, s_neck1 + 0.04, s))
        irid = mix((0.28, 0.52, 0.40), (0.48, 0.32, 0.55), smooth(0.2, 0.42, d) + 0.25 * np.sin(xx * 0.45 + yy * 0.2))
        c = mix(c, irid, neck * 0.9)
        head = smooth(s_neck1 - 0.01, s_neck1 + 0.03, s)
        c = mix(c, (0.43, 0.45, 0.52), head)
        c = mix(c, (0.20, 0.21, 0.25), smooth(0.08, 0.0, s))         # dark tail band where the tube ends
        c = c * (1 + fe[..., None] * 0.06 + nz[..., None] * 0.035)
        beak = smooth(s_beak - 0.004, s_beak + 0.004, s)
        bcol = mix((0.26, 0.24, 0.25), (0.88, 0.86, 0.84), smooth(s_beak + 0.035, s_beak, s) * smooth(0.22, 0.12, d))
        c = mix(c, bcol, beak)
        eye_iris, eye_ring = (0.92, 0.48, 0.12), (0.55, 0.52, 0.55)
    else:  # crow
        base = np.array((0.075, 0.075, 0.09))
        c = np.broadcast_to(base, (T, W, 3)).copy()
        c = mix(c, (0.12, 0.13, 0.19), smooth(0.22, 0.05, d) * 0.8)       # blue sheen on the back
        c = c * (1 + fe[..., None] * 0.25 + nz[..., None] * 0.12)
        beak = smooth(s_beak - 0.004, s_beak + 0.004, s)
        c = mix(c, mix((0.05, 0.05, 0.055), (0.20, 0.20, 0.22), smooth(0.1, 0.0, d)), beak)
        eye_iris, eye_ring = (0.22, 0.13, 0.06), (0.06, 0.06, 0.07)
    # baked AO: underside, the neck crease, the tail end
    ao = 1 - 0.18 * smooth(0.30, 0.5, d) - 0.10 * smooth(0.06, 0.0, np.abs(s - S_RING[5])) * smooth(0.25, 0.45, d)
    ao = ao - 0.12 * smooth(0.05, 0.0, s)
    c = c * ao[..., None]
    tile[:, :W] = c
    for a_eye in (B.EYE_A, 1 - B.EYE_A):
        eye_disk(tile, s_eye, a_eye, eye_iris, eye_ring)
    # ---- the wings ----
    x0, y0, x1, y1 = B.WING_BOX
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    ch = (xx - x0) / (x1 - x0)                     # 0 leading edge -> 1 trailing edge
    sp = (yy - y0) / (y1 - y0)                     # 0 shoulder -> 1 tip
    quill = 0.5 + 0.5 * np.cos((sp * 14 + ch * 2.0) * math.pi * 2)            # primaries / secondaries
    cov = 0.5 + 0.5 * np.cos(ch * 9 * math.pi * 2 + sp * 7)                    # coverts
    nzw = noise((y1 - y0, x1 - x0), 5, 1.0)
    if kind == 'gull':
        c = np.broadcast_to(np.array((0.60, 0.65, 0.70)), ch.shape + (3,)).copy()
        c = mix(c, (0.92, 0.92, 0.90), smooth(0.80, 0.9, ch) * (1 - smooth(0.7, 0.8, sp)))
        c = mix(c, (0.92, 0.92, 0.90), smooth(0.07, 0.02, ch))
        tips = smooth(0.70, 0.78, sp)
        c = mix(c, (0.07, 0.07, 0.08), tips)
        spot = smooth(0.06, 0.02, np.hypot((sp - 0.93) * 1.6, ch - 0.55))
        c = mix(c, (0.93, 0.93, 0.92), spot)
        c = c * (1 + (quill[..., None] - 0.5) * 0.06 * smooth(0.5, 0.7, ch)[..., None] + nzw[..., None] * 0.025)
    elif kind == 'pigeon':
        c = np.broadcast_to(np.array((0.60, 0.63, 0.70)), ch.shape + (3,)).copy()
        bars = (smooth(0.50, 0.53, ch) * (1 - smooth(0.60, 0.63, ch)) + smooth(0.72, 0.75, ch) * (1 - smooth(0.82, 0.85, ch)))
        c = mix(c, (0.10, 0.10, 0.12), bars * (1 - smooth(0.42, 0.5, sp)))
        c = mix(c, (0.34, 0.36, 0.41), smooth(0.58, 0.75, sp))
        c = mix(c, (0.30, 0.31, 0.36), smooth(0.88, 0.98, ch) * 0.8)
        c = c * (1 + (quill[..., None] - 0.5) * 0.10 * smooth(0.45, 0.65, ch)[..., None] + (cov[..., None] - 0.5) * 0.05 * (1 - smooth(0.4, 0.6, ch))[..., None] + nzw[..., None] * 0.03)
    else:
        c = np.broadcast_to(np.array((0.07, 0.07, 0.085)), ch.shape + (3,)).copy()
        c = mix(c, (0.11, 0.12, 0.17), smooth(0.5, 0.1, ch) * 0.7)
        c = c * (1 + (quill[..., None] - 0.5) * 0.45 * smooth(0.4, 0.6, ch)[..., None] + nzw[..., None] * 0.15)
    c = c * (1 - 0.22 * smooth(0.12, 0.0, sp))[..., None]       # AO at the root (inside the body)
    tile[y0:y1, x0:x1] = c
    # ---- tail ----
    x0, y0, x1, y1 = B.TAIL_BOX
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    ln = (yy - y0) / (y1 - y0)
    ac = (xx - x0) / (x1 - x0)
    fea = 0.5 + 0.5 * np.cos(ac * 12 * math.pi * 2)
    if kind == 'gull':
        c = mix((0.90, 0.90, 0.88), (0.95, 0.95, 0.94), ln)
    elif kind == 'pigeon':
        c = mix((0.52, 0.55, 0.62), (0.12, 0.12, 0.15), smooth(0.70, 0.8, ln))
    else:
        c = mix((0.07, 0.07, 0.085), (0.10, 0.11, 0.15), ln * 0.6)
    c = c * (1 + (fea[..., None] - 0.5) * (0.25 if kind == 'crow' else 0.06)) * (1 - 0.2 * smooth(0.2, 0.0, ln))[..., None]
    tile[y0:y1, x0:x1] = c
    # ---- legs ----
    x0, y0, x1, y1 = B.LEG_BOX
    lc = {'gull': (0.86, 0.66, 0.62), 'pigeon': (0.78, 0.30, 0.28), 'crow': (0.07, 0.07, 0.08)}[kind]
    tile[y0:y1, x0:x1] = lc
    # gaps between boxes: the nearest box colour bleeds there (mip safety)
    tile[:, 160:164] = tile[:, 159:160]
    tile[188:192, 164:] = tile[187:188, 164:]
    tile[228:232, 164:] = tile[227:228, 164:]
    tile[252:, 164:] = tile[251:252, 164:]
    tile[:, 252:] = tile[:, 251:252]
    return np.clip(tile, 0, 1)


def paint_fx():
    """Tile 3: the green eye (emissive in the shader), a vertical slit pupil."""
    yy, xx = np.mgrid[0:T, 0:T].astype(np.float32)
    d = np.hypot(xx - 128, yy - 128) / 100.0
    c = mix((0.25, 1.0, 0.30), (0.75, 1.0, 0.55), smooth(0.7, 0.0, d))
    c = mix(c, (0.05, 0.35, 0.08), smooth(0.78, 1.0, d))
    slit = smooth(0.11, 0.06, np.abs(xx - 128) / 100.0 / np.maximum(0.05, np.sqrt(np.clip(1 - ((yy - 128) / 92.0) ** 2, 0, 1))))
    c = mix(c, (0.0, 0.05, 0.0), slit * smooth(0.95, 0.85, d))
    return np.clip(c, 0, 1)


def main(out):
    img = np.zeros((512, 512, 3), np.float32)
    img[0:256, 0:256] = paint_skin('gull')
    img[0:256, 256:512] = paint_skin('pigeon')
    img[256:512, 0:256] = paint_skin('crow')
    img[256:512, 256:512] = paint_fx()
    Image.fromarray((img * 255 + 0.5).astype(np.uint8), 'RGB').save(out, optimize=True)
    print('ATLAS', out)


if __name__ == '__main__':
    main(sys.argv[1])
