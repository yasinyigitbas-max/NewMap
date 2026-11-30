"""The story props' atlas (512, RGBA: alpha 0 = glows, except the net's box where alpha is the cut-out) and the
swatch table shared with props_build.py (props_shape.py).
  python3 tools/story/blender/paint_props.py assets/story/props"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props_shape import SWATCH, BOX, GLOW  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
rng = np.random.default_rng(31)


def sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1); return t * t * (3 - 2 * t)


def grain(h, w, amp, cell=4, seed=None):
    r = np.random.default_rng(seed)
    g = r.random((h // cell + 2, w // cell + 2)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize(((w // cell + 2) * cell, (h // cell + 2) * cell), Image.BICUBIC)
    return (np.asarray(im, np.float32)[:h, :w] / 255.0 - 0.5) * 2 * amp


def main(out):
    os.makedirs(out, exist_ok=True)
    A = np.zeros((512, 512, 4), np.float32); A[..., 3] = 1
    yy, xx = np.mgrid[0:64, 0:64].astype(np.float32)
    edge = np.minimum(np.minimum(xx, 63 - xx), np.minimum(yy, 63 - yy))
    for k, (name, (c, r, col)) in enumerate(SWATCH.items()):
        rgb = np.array(col, np.float32)
        g = grain(64, 64, 0.06 if 'wood' not in name else 0.0, 4, k)
        px = np.broadcast_to(rgb, (64, 64, 3)) * (1 + g[..., None])
        if 'wood' in name:
            px = px * (1 + 0.12 * np.sin(yy * 0.9 + grain(64, 64, 2.5, 8, k)))[..., None]
        px = px * (1 - 0.10 * sm(4, 0, edge))[..., None]
        if name in GLOW:
            px = np.broadcast_to(rgb, (64, 64, 3)) * (1 + 0.25 * sm(30, 0, np.hypot(xx - 32, yy - 32)))[..., None]
        A[r * 64:(r + 1) * 64, c * 64:(c + 1) * 64, :3] = np.clip(px, 0, 1)
        if name in GLOW:
            A[r * 64:(r + 1) * 64, c * 64:(c + 1) * 64, 3] = 0
    img = Image.fromarray((A * 255 + 0.5).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(os.path.join(REPO, 'ui/fonts/Overpass.ttf'), 34)
    small = ImageFont.truetype(os.path.join(REPO, 'ui/fonts/Overpass.ttf'), 9)
    # the door sign: Zib's writing over CREW (white on grey-blue)
    x0, y0, x1, y1 = BOX['sign']
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=(52, 64, 72, 255))
    gl = np.random.default_rng(4)
    gx = x0 + 14
    for i in range(6):                       # alien glyphs: arcs and bars
        cx = gx + i * 17
        d.arc([cx, y0 + 12, cx + 13, y0 + 34], start=int(gl.integers(0, 180)), end=int(gl.integers(200, 360)), fill=(230, 235, 235, 255), width=3)
        if gl.random() < 0.6:
            d.line([cx + 6, y0 + 8, cx + 6, y0 + 38], fill=(230, 235, 235, 255), width=2)
    d.text(((x0 + x1) // 2, y0 + 82), 'CREW', font=font, fill=(240, 240, 236, 255), anchor='mm')
    # forms on the clipboard: lines of text-like marks, a stamp box
    x0, y0, x1, y1 = BOX['form']
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=(236, 234, 226, 255))
    for i in range(9):
        L = int(gl.integers(20, 52))
        d.line([x0 + 5, y0 + 8 + i * 6, x0 + 5 + L, y0 + 8 + i * 6], fill=(70, 70, 80, 255), width=1)
    d.rectangle([x0 + 36, y0 + 44, x1 - 6, y1 - 6], outline=(150, 40, 40, 255), width=2)
    # the badge: a photo square, a name bar, RELEASE in small letters
    x0, y0, x1, y1 = BOX['badge']
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=(244, 244, 240, 255))
    d.rectangle([x0 + 4, y0 + 8, x0 + 26, y0 + 34], fill=(120, 130, 140, 255))
    d.rectangle([x0, y0, x1 - 1, y0 + 5], fill=(40, 70, 130, 255))
    for i in range(3):
        d.line([x0 + 30, y0 + 12 + i * 7, x1 - 6, y0 + 12 + i * 7], fill=(60, 60, 70, 255), width=2)
    d.text((x0 + 6, y1 - 14), 'RELEASE', font=small, fill=(150, 30, 30, 255))
    # Zib's notebook cover: a glyph in a circle
    x0, y0, x1, y1 = BOX['notebook_cover']
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=(88, 52, 120, 255))
    d.ellipse([x0 + 14, y0 + 14, x1 - 15, y1 - 15], outline=(160, 240, 170, 255), width=3)
    d.arc([x0 + 22, y0 + 20, x1 - 22, y1 - 26], 20, 300, fill=(160, 240, 170, 255), width=3)
    # the cassette: label and two reels
    x0, y0, x1, y1 = BOX['cassette']
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=(30, 30, 32, 255))
    d.rectangle([x0 + 6, y0 + 10, x1 - 7, y1 - 10], fill=(225, 210, 170, 255))
    for cx in (x0 + 20, x1 - 21):
        d.ellipse([cx - 8, (y0 + y1) // 2 - 8, cx + 8, (y0 + y1) // 2 + 8], fill=(40, 40, 40, 255))
        d.ellipse([cx - 3, (y0 + y1) // 2 - 3, cx + 3, (y0 + y1) // 2 + 3], fill=(230, 230, 230, 255))
    A = np.asarray(img, np.float32) / 255.0
    # feathers: six 64 x 128 tiles, quill down the middle, the vane coloured by kind
    for k, (name, base, tip, glow) in enumerate((('gull', (0.78, 0.80, 0.82), (0.95, 0.95, 0.95), 0), ('pigeon', (0.55, 0.58, 0.64), (0.22, 0.23, 0.27), 0),
                                                 ('crow', (0.06, 0.06, 0.08), (0.12, 0.14, 0.22), 0), ('pelican', (0.55, 0.48, 0.40), (0.30, 0.26, 0.22), 0),
                                                 ('hummingbird', (0.10, 0.55, 0.30), (0.40, 0.85, 0.35), 0), ('green', (0.10, 0.45, 0.12), (0.45, 1.0, 0.40), 1))):
        x0, y0, x1, y1 = BOX['feather_%d' % k]
        fy, fx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float32)
        t = fy / (y1 - y0)               # 0 tip -> 1 quill end
        side = np.abs(fx - (x1 - x0) / 2) / ((x1 - x0) / 2)
        col = np.array(base, np.float32) * (1 - t[..., None]) * 0 + np.array(base, np.float32)
        col = col * (1 - sm(0.35, 0.0, t))[..., None] + np.array(tip, np.float32) * sm(0.35, 0.0, t)[..., None]
        barbs = 0.5 + 0.5 * np.sin((fy + side * 18) * 1.3)
        col = col * (1 + (barbs[..., None] - 0.5) * 0.12)
        col = col * (1 - 0.25 * sm(0.8, 1.0, side))[..., None]
        quill = sm(2.0, 0.8, np.abs(fx - (x1 - x0) / 2))
        col = col * (1 - quill[..., None]) + np.array((0.92, 0.90, 0.84)) * quill[..., None]
        A[y0:y1, x0:x1, :3] = np.clip(col, 0, 1)
        A[y0:y1, x0:x1, 3] = 0.0 if glow else 1.0
    # the net: dark cord in a 10 px grid, alpha = cord (the net material cuts out the rest)
    x0, y0, x1, y1 = BOX['net']
    ny, nx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float32)
    cord = np.maximum(sm(1.6, 0.6, np.abs((nx % 10) - 5) - 3.2 + 3.2), sm(1.6, 0.6, np.abs((ny % 10) - 5) - 3.2 + 3.2))
    cord = np.maximum(sm(1.4, 0.4, np.minimum(nx % 10, 10 - nx % 10)), sm(1.4, 0.4, np.minimum(ny % 10, 10 - ny % 10)))
    A[y0:y1, x0:x1, :3] = np.array((0.20, 0.22, 0.20))
    A[y0:y1, x0:x1, 3] = cord
    Image.fromarray((np.clip(A, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(out, 'story_props_atlas.png'), optimize=True)
    print('PAINTED story_props_atlas.png')


if __name__ == '__main__':
    main(sys.argv[1])
