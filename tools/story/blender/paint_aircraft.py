"""The aircraft atlas (1024 RGBA; alpha 0 = glows): the zeppelins' envelope, their two ads, gondola and fins, and the
Navy fighter jet's livery. The ads are drawn by the city's own brand script (tools/city/rooms/brands/brand_art.py:
the same Starducks and Burger Kong art as the shop signs), so the sky matches the street.
  python3 tools/story/blender/paint_aircraft.py assets/story/aircraft"""
import sys, os, math, importlib.util, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aircraft_shape import BOX  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
spec = importlib.util.spec_from_file_location('brand_art', os.path.join(REPO, 'tools/city/rooms/brands/brand_art.py'))
BA = importlib.util.module_from_spec(spec); spec.loader.exec_module(BA)
rng = np.random.default_rng(41)


def sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1); return t * t * (3 - 2 * t)


def noise(h, w, cell, seed):
    r = np.random.default_rng(seed); g = r.random((h // cell + 3, w // cell + 3)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize(((w // cell + 3) * cell, (h // cell + 3) * cell), Image.BICUBIC)
    return np.asarray(im, np.float32)[:h, :w] / 255.0 - 0.5


def bk_blimp(path, w, h):
    """Burger Kong for a blimp's side: the shop band's colours and logo, the name as big as the panel allows"""
    im, d = BA.canvas(w, h, BA.BK_RED)
    W, H = w * BA.SS, h * BA.SS
    d.rectangle([0, H * 0.88, W, H], fill=BA.BK_BUN)
    lg = Image.open(os.path.join(BA.OUT, 'burgerkong/logo.png')).resize((int(H * 0.80), int(H * 0.80)), Image.LANCZOS)
    im.alpha_composite(lg, (int(H * 0.08), int(H * 0.04)))
    x0, x1 = H * 0.98, W - H * 0.12
    f = BA.text_fit(d, 'BURGER KONG', 'Black', x1 - x0, int(H * 0.52))
    BA.text_c(d, ((x0 + x1) / 2, H * 0.38), 'BURGER KONG', f, BA.BK_CREAM)
    sub = 'EAT LIKE A KING. EAT LIKE A KONG.'
    fs = BA.text_fit(d, sub, 'Bold', x1 - x0, int(H * 0.17))
    BA.text_c(d, ((x0 + x1) / 2, H * 0.72), sub, fs, BA.BK_GOLD)
    BA.done(im, path, w, h, rgb=True)


AIRLINE = 'PELICAN PACIFIC'     # an invented airline (rename freely)


def airliner(img):
    """The airliner's fuselage strip (u = along the fuselage, nose at u = 0; v = round it, 0 = the top, 1 = the
    belly) and its tail logo: white top, a row of windows and doors, a blue and gold cheatline, the name, a grey
    belly, the cockpit windows at the nose."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = BOX['airliner']
    W, H = x1 - x0, y1 - y0
    BLUE, GOLD, WHITE, GREY = (22, 62, 120, 255), (232, 176, 52, 255), (244, 245, 246, 255), (176, 180, 186, 255)
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=WHITE)
    d.rectangle([x0, y0 + int(H * 0.62), x1 - 1, y1 - 1], fill=GREY)
    d.rectangle([x0, y0 + int(H * 0.47), x1 - 1, y0 + int(H * 0.53)], fill=BLUE)
    d.rectangle([x0, y0 + int(H * 0.54), x1 - 1, y0 + int(H * 0.565)], fill=GOLD)
    wy0, wy1 = y0 + int(H * 0.36), y0 + int(H * 0.42)
    for k in range(int(W * 0.10), int(W * 0.86), 11):             # windows, skipping the wing doors
        if abs(k - W * 0.47) < 14:
            continue
        d.rounded_rectangle([x0 + k, wy0, x0 + k + 5, wy1], radius=2, fill=(40, 48, 60, 255))
    for k in (W * 0.085, W * 0.47, W * 0.88):                     # doors
        d.rounded_rectangle([x0 + int(k), y0 + int(H * 0.30), x0 + int(k) + 10, y0 + int(H * 0.56)], radius=3, outline=(150, 156, 164, 255), width=2)
    d.polygon([(x0 + 4, y0 + int(H * 0.30)), (x0 + 34, y0 + int(H * 0.30)), (x0 + 40, y0 + int(H * 0.38)), (x0 + 4, y0 + int(H * 0.40))], fill=(30, 36, 46, 255))
    f = ImageFont.truetype(os.path.join(REPO, 'ui/fonts/Overpass.ttf'), 30)
    try:
        f.set_variation_by_name('Black')
    except Exception:
        pass
    d.text((x0 + int(W * 0.40), y0 + int(H * 0.22)), AIRLINE, font=f, fill=BLUE, anchor='mm')
    # tail logo: a gold sun behind a white pelican in flight on blue (both sides of the fin use it)
    x0, y0, x1, y1 = BOX['tail_logo']
    W, H = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=BLUE)
    d.ellipse([x0 + W * 0.30, y0 + H * 0.12, x0 + W * 0.70, y0 + H * 0.72], fill=GOLD)
    cx, cy = x0 + W * 0.5, y0 + H * 0.50
    d.polygon([(cx - W * 0.36, cy - H * 0.10), (cx - W * 0.05, cy + H * 0.02), (cx + W * 0.04, cy - H * 0.02), (cx + W * 0.36, cy - H * 0.14),
               (cx + W * 0.10, cy + H * 0.10), (cx - W * 0.10, cy + H * 0.10)], fill=WHITE)
    d.polygon([(cx + W * 0.04, cy - H * 0.02), (cx + W * 0.16, cy - H * 0.06), (cx + W * 0.30, cy + H * 0.02), (cx + W * 0.12, cy + H * 0.02)], fill=GOLD)


def main(out):
    os.makedirs(out, exist_ok=True)
    A = np.zeros((1024, 1024, 4), np.float32); A[..., 3] = 1

    def put(name, rgb, a=None):
        x0, y0, x1, y1 = BOX[name]
        A[y0:y1, x0:x1, :3] = np.clip(rgb, 0, 1)
        if a is not None:
            A[y0:y1, x0:x1, 3] = a

    def grid(name):
        x0, y0, x1, y1 = BOX[name]
        yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float32)
        return yy, xx, y1 - y0, x1 - x0
    # envelope: silver-grey fabric, the gores (24 round the hull: u), soft rings along it (v), weathering underneath
    yy, xx, H, W = grid('hull')
    c = np.broadcast_to(np.array((0.80, 0.81, 0.80), np.float32), (H, W, 3)).copy()
    gore = sm(1.6, 0.3, np.abs((xx % (W / 24)) - W / 48) - W / 48 + 1.5)
    c *= (1 - 0.08 * gore)[..., None]
    ring = sm(1.2, 0.2, np.abs((yy % 32) - 16) - 15)
    c *= (1 - 0.05 * ring)[..., None]
    under = sm(0.15, 0.0, np.abs(xx / W - 0.75)) * 0.12                         # the bottom (u 0.75) is dirtier
    c *= ((1 - under) * (1 + noise(H, W, 32, 1) * 0.04))[..., None]
    put('hull', c)
    # the two ads, from the brand script
    tmp = tempfile.mkdtemp()
    BA.sd_board(os.path.join(tmp, 'sd.png'), 1024, 256, word='STARDUCKS', sub='COFFEE')
    bk_blimp(os.path.join(tmp, 'bk.png'), 1024, 256)
    for nm, f in (('ad_starducks', 'sd.png'), ('ad_burgerkong', 'bk.png')):
        put(nm, np.asarray(Image.open(os.path.join(tmp, f)).convert('RGB'), np.float32) / 255.0)
    # gondola: cream with a row of windows (they glow a little at night: alpha 0.6)
    yy, xx, H, W = grid('gondola')
    c = np.broadcast_to(np.array((0.88, 0.86, 0.80), np.float32), (H, W, 3)).copy()
    win = sm(1.0, 0.0, np.abs((xx % 16) - 8) - 5.0) * sm(1.0, 0.0, np.abs(yy - H * 0.4) - H * 0.15)
    c = c * (1 - win[..., None]) + np.array((0.20, 0.30, 0.38)) * win[..., None]
    put('gondola', c, 1 - 0.4 * win)
    yy, xx, H, W = grid('fin')
    c = np.broadcast_to(np.array((0.80, 0.81, 0.80), np.float32), (H, W, 3)).copy()
    c = c * (1 - sm(0.70, 0.72, yy / H)[..., None]) + np.array((0.12, 0.30, 0.55)) * sm(0.70, 0.72, yy / H)[..., None]
    put('fin', c)
    put('engine', np.broadcast_to(np.array((0.24, 0.25, 0.27), np.float32), (128, 128, 3)) * (1 + noise(128, 128, 16, 2)[..., None] * 0.1))
    put('dark', np.broadcast_to(np.array((0.06, 0.06, 0.07), np.float32), (128, 128, 3)))
    put('metal', np.broadcast_to(np.array((0.62, 0.64, 0.66), np.float32), (128, 128, 3)))
    put('white', np.broadcast_to(np.array((0.94, 0.94, 0.93), np.float32), (128, 128, 3)))
    for nm, col in (('nav_red', (1.0, 0.15, 0.1)), ('nav_green', (0.2, 1.0, 0.3)), ('nav_white', (1.0, 1.0, 0.95)), ('nozzle_glow', (1.0, 0.55, 0.20))):
        yy, xx, H, W = grid(nm)
        put(nm, np.broadcast_to(np.array(col, np.float32), (H, W, 3)), np.zeros((H, W), np.float32))
    # the jet: navy grey with panel lines and a few darker panels
    yy, xx, H, W = grid('jet_skin')
    c = np.broadcast_to(np.array((0.50, 0.54, 0.58), np.float32), (H, W, 3)).copy()
    pl = np.maximum(sm(1.0, 0.2, np.abs((xx % 48) - 24) - 23), sm(1.0, 0.2, np.abs((yy % 40) - 20) - 19))
    c *= (1 - 0.18 * pl)[..., None]
    cells = rng.random((H // 40 + 1, W // 48 + 1)) < 0.18
    c *= (1 - 0.06 * np.kron(cells, np.ones((40, 48)))[:H, :W])[..., None]
    c *= (1 + noise(H, W, 16, 3) * 0.05)[..., None]
    put('jet_skin', c)
    yy, xx, H, W = grid('canopy')
    c = np.broadcast_to(np.array((0.10, 0.14, 0.18), np.float32), (H, W, 3)).copy()
    c = c + 0.35 * sm(0.08, 0.0, np.abs(xx / W - 0.35 - yy / H * 0.2))[..., None]
    put('canopy', c)
    # decals: NAVY for the fuselage sides, 100 for the tails (dark grey on the skin colour; low-visibility markings)
    img = Image.fromarray((np.clip(A, 0, 1) * 255).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(img)
    f1 = ImageFont.truetype(os.path.join(REPO, 'ui/fonts/Overpass.ttf'), 92)
    f2 = ImageFont.truetype(os.path.join(REPO, 'ui/fonts/Overpass.ttf'), 96)
    for nm, text, fnt in (('decal_navy', 'NAVY', f1),):
        x0, y0, x1, y1 = BOX[nm]
        d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=(128, 138, 148, 255))
        try:
            fnt.set_variation_by_name('Black')
        except Exception:
            pass
        d.text(((x0 + x1) // 2, (y0 + y1) // 2), text, font=fnt, fill=(62, 66, 72, 255), anchor='mm')
    airliner(img)
    img.save(os.path.join(out, 'aircraft_atlas.png'), optimize=True)
    print('PAINTED aircraft_atlas.png')


if __name__ == '__main__':
    main(sys.argv[1])
