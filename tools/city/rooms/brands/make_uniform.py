#!/usr/bin/env python3
"""Chain uniforms for the shop clerks (29 Nov 2026, Yasin: "We are supposed to have one or more shop clerk models,
change their aprons and accessories to match the chain stores designs").
The clerks are the Meshy cast's shop clerks: npc_09 (a woman: red polo, dark green apron, black trousers) and npc_10
(a man: light green polo, black apron, khaki trousers). Their bodies, skeletons and movement are the traversal lab's
and are NOT touched here: a uniform is a new picture for the same body, made from the body's own picture:
  1. where each texel sits on the body: every triangle of the Meshy mesh (rigged_meshy_mixamo.glb, rest pose, facing
     +Z, feet at y 0) is drawn in its UV space, so each texel knows its 3D point;
  2. the polo and the apron are found by place (torso and arms / waist to knee) AND by colour (near the garment's own
     median colour there), and turned to the chain's colours keeping their shading (the cloth's folds stay);
  3. the chain's badge is printed on the apron's front and a name badge pinned on the chest: both projected straight
     onto the body from the front, so they sit where a print would.
Writes assets/people/uniforms/<chain>/<npc>_basecolor.jpg (1024, like the lab's) and a preview picture.
  python3 -I tools/city/rooms/brands/make_uniform.py starducks [npc_09 npc_10]
"""
import json, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
MESHY = os.path.join(ROOT, "assets/people/meshy")
LABTEX = os.path.join(ROOT, "traversal_lab/traversal/npc")
OUT = os.path.join(ROOT, "assets/people/uniforms")
BRANDS = os.path.join(ROOT, "map_dc/coronado/city_kit/interiors/brands")
FONT = os.path.join(ROOT, "ui/fonts/Overpass.ttf")

# per clerk: the garments as they are (the colour to find) and the body's zones (fractions of the height)
CLERKS = {
    "npc_09": {"shirt": (200, 30, 40), "apron": (40, 90, 60), "apron_y": (0.34, 0.62), "shirt_y": (0.60, 0.88)},
    "npc_10": {"shirt": (150, 200, 140), "apron": (25, 25, 25), "apron_y": (0.31, 0.60), "shirt_y": (0.58, 0.88)},
}
# per chain: polo, apron, badge picture, name-badge colours, the name on the badge
CHAINS = {
    "starducks": {"shirt": (24, 26, 25), "apron": (19, 107, 69), "logo": "starducks/apron_print.png",
                  "tag": ((244, 237, 225), (19, 107, 69)), "names": {"npc_09": "MIA", "npc_10": "RAJ"}},
}
# (29 Nov, Yasin: "do all of the uniforms and put them behind the counters") every kept place with a counter: polo,
# apron (a vest, a smock or the trousers' colour where the job has no apron), the place's badge, two name tags.
# The police and the hospital are not here: an officer and a nurse are other bodies, not a shop clerk re-dressed.
def _c(shirt, apron, tag_bg, tag_fg, n9, n10, logo=None):
    return {"shirt": shirt, "apron": apron, "tag": (tag_bg, tag_fg), "names": {"npc_09": n9, "npc_10": n10}, "logo": logo}
CHAINS.update({
    "6seven": _c((240, 190, 40), (28, 46, 110), (255, 255, 255), (28, 46, 110), "ANA", "LEO"),
    "burgerkong": _c((200, 38, 27), (74, 42, 22), (255, 244, 220), (200, 38, 27), "KIM", "JOE"),
    "bigbang": _c((200, 16, 46), (23, 24, 26), (242, 242, 240), (23, 24, 26), "TESS", "HANK"),
    "kfp": _c((240, 240, 238), (181, 18, 27), (255, 255, 255), (181, 18, 27), "ROSA", "AL"),
    "pizzahurt": _c((33, 26, 23), (200, 16, 46), (255, 246, 229), (200, 16, 46), "GINA", "TONY"),
    "wallgreeds": _c((236, 239, 243), (210, 35, 42), (255, 255, 255), (210, 35, 42), "SUE", "DEV"),
    "wellscargo": _c((247, 240, 222), (58, 39, 23), (247, 240, 222), (179, 27, 27), "MAE", "BEN"),
    "iffylube": _c((29, 60, 120), (213, 43, 30), (255, 199, 44), (29, 60, 120), "JO", "RAY"),
    "motel5": _c((31, 78, 156), (26, 34, 56), (255, 255, 255), (215, 38, 30), "DOT", "GUS"),
    "grateclips": _c((11, 95, 165), (29, 43, 58), (255, 255, 255), (11, 95, 165), "LIZ", "SAL"),
    "traderjoses": _c((200, 16, 46), (201, 169, 122), (251, 243, 226), (200, 16, 46), "PAZ", "NED"),
    "oldgravy": _c((0, 42, 92), (40, 40, 46), (255, 210, 63), (0, 42, 92), "AMY", "TOM"),
    "planetfitless": _c((92, 45, 145), (34, 27, 46), (255, 209, 0), (92, 45, 145), "BRI", "MAX"),
    "english_school": _c((31, 111, 178), (35, 48, 59), (251, 247, 238), (31, 111, 178), "MS LEE", "MR ADE"),
    "library": _c((30, 91, 58), (34, 48, 42), (250, 244, 228), (30, 91, 58), "NORA", "ELI"),
    "englishclub": _c((242, 140, 40), (35, 48, 59), (255, 248, 236), (31, 111, 178), "SAM", "OMAR"),
    "drivingschool": _c((198, 40, 40), (30, 30, 36), (255, 255, 255), (198, 40, 40), "PAT", "VIC"),
    # the one-off places (29 Nov): the pawnbroker in a green vest, the tattooist in black, the pub's barman in white with
    # a green apron, the dive bar's in black, the inn's receptionist in a navy waistcoat
    "pawn": _c((246, 240, 220), (30, 58, 42), (224, 176, 48), (30, 58, 42), "DOLLY", "STAN"),
    "tattoo": _c((22, 22, 22), (45, 45, 45), (242, 232, 213), (194, 31, 43), "INK", "DEX"),
    "pub": _c((240, 240, 236), (27, 67, 50), (244, 236, 214), (27, 67, 50), "MAEVE", "CONOR"),
    "divebar": _c((22, 20, 24), (70, 22, 50), (255, 63, 164), (18, 16, 20), "ROXY", "BUCK"),
    "hotel": _c((250, 241, 224), (30, 53, 87), (250, 241, 224), (192, 87, 58), "LUCIA", "PABLO"),
    "shoal": _c((221, 29, 33), (255, 210, 0), (255, 255, 255), (221, 29, 33), "JANE", "OTIS"),
    "drunkin": _c((255, 103, 31), (224, 21, 127), (255, 244, 232), (224, 21, 127), "BETH", "SAM"),
    "tacohell": _c((106, 27, 154), (30, 18, 48), (255, 196, 0), (106, 27, 154), "LUPE", "RICO"),
    # the hero places (29 Nov: "indoors of hero locations too"): the usher in theatre red, the ferry's crew in sea blue,
    # the museums' guides in navy and in black, City Hall's clerk in green, the court clerk in brown, the campus in navy
    "theatre": _c((122, 14, 22), (40, 12, 16), (232, 184, 58), (122, 14, 22), "VERA", "LOU"),
    "ferry": _c((13, 92, 140), (24, 40, 60), (255, 255, 255), (13, 92, 140), "SKYE", "FINN"),
    "museum": _c((27, 42, 58), (184, 137, 59), (244, 235, 216), (27, 42, 58), "IRIS", "HAL"),
    "cityhall": _c((35, 82, 58), (40, 44, 48), (255, 255, 255), (35, 82, 58), "JUNE", "WES"),
    "court": _c((240, 236, 228), (59, 36, 22), (247, 238, 220), (59, 36, 22), "RUTH", "SOL"),
    "university": _c((28, 45, 90), (40, 44, 60), (224, 177, 59), (28, 45, 90), "KATE", "ARUN"),
    "artmuseum": _c((20, 20, 20), (60, 60, 60), (255, 255, 255), (210, 48, 44), "NINA", "THEO"),
})


def glb(path):
    f = open(path, "rb").read()
    n = struct.unpack("<I", f[12:16])[0]
    js = json.loads(f[20:20 + n])
    bin_off = 20 + n + 8
    def acc(i):
        a = js["accessors"][i]; bv = js["bufferViews"][a["bufferView"]]
        comp = {5126: ("f", 4), 5125: ("I", 4), 5123: ("H", 2), 5121: ("B", 1)}[a["componentType"]]
        cnt = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        off = bin_off + bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = bv.get("byteStride", comp[1] * cnt)
        dt = np.dtype("<" + comp[0])
        if stride == comp[1] * cnt:
            return np.frombuffer(f, dt, a["count"] * cnt, off).reshape(a["count"], cnt)
        out = np.empty((a["count"], cnt), dt)
        for k in range(a["count"]):
            out[k] = np.frombuffer(f, dt, cnt, off + k * stride)
        return out
    p = js["meshes"][0]["primitives"][0]
    return acc(p["attributes"]["POSITION"]).astype(np.float64), acc(p["attributes"]["TEXCOORD_0"]).astype(np.float64), \
        acc(p["indices"]).reshape(-1, 3).astype(np.int64), acc(p["attributes"]["NORMAL"]).astype(np.float64)


def texel_positions(pos, uv, tri, nrm, size):
    """for each texel: the 3D point and normal it paints (NaN where no triangle covers it)"""
    P = np.full((size, size, 3), np.nan); N = np.zeros((size, size, 3))
    U = uv * size - 0.5
    for t in tri:
        a, b, c = U[t[0]], U[t[1]], U[t[2]]
        x0 = int(max(0, np.floor(min(a[0], b[0], c[0])))); x1 = int(min(size - 1, np.ceil(max(a[0], b[0], c[0]))))
        y0 = int(max(0, np.floor(min(a[1], b[1], c[1])))); y1 = int(min(size - 1, np.ceil(max(a[1], b[1], c[1]))))
        if x1 < x0 or y1 < y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        v0 = b - a; v1 = c - a
        den = v0[0] * v1[1] - v1[0] * v0[1]
        if abs(den) < 1e-12: continue
        px = xs - a[0]; py = ys - a[1]
        l1 = (px * v1[1] - v1[0] * py) / den; l2 = (v0[0] * py - px * v0[1]) / den; l0 = 1 - l1 - l2
        m = (l0 >= -0.02) & (l1 >= -0.02) & (l2 >= -0.02)
        if not m.any(): continue
        w = np.stack([l0[m], l1[m], l2[m]], -1)
        P[ys[m], xs[m]] = w @ pos[t]
        N[ys[m], xs[m]] = w @ nrm[t]
    return P, N


def recolour(img, mask, target):
    """the masked texels to the target colour, keeping their light and shade relative to their median"""
    a = img.astype(np.float64)
    lum = a @ np.array([0.299, 0.587, 0.114])
    ref = np.median(lum[mask]) if mask.any() else 128.0
    k = np.clip(lum / max(ref, 8.0), 0.35, 1.8)
    tgt = np.array(target, np.float64)
    out = a.copy()
    out[mask] = np.clip(tgt[None, :] * k[mask][:, None], 0, 255)
    return out.astype(np.uint8)


def project(img, P, N, mask_zone, pic, cx, cy, w, h, front=0.25):
    """a picture projected from the front (+Z) onto the texels whose point lies in the rectangle (x, y) and faces front"""
    x = P[..., 0]; y = P[..., 1]
    u = (x - (cx - w / 2)) / w; v = 1.0 - (y - (cy - h / 2)) / h
    m = mask_zone & (u >= 0) & (u < 1) & (v >= 0) & (v < 1) & (N[..., 2] > front)
    if not m.any(): return img
    pa = np.asarray(pic.convert("RGBA")).astype(np.float64)
    ph, pw = pa.shape[:2]
    iu = np.clip((u[m] * pw).astype(int), 0, pw - 1); iv = np.clip((v[m] * ph).astype(int), 0, ph - 1)
    src = pa[iv, iu]
    al = src[:, 3:4] / 255.0
    out = img.astype(np.float64)
    out[m] = out[m] * (1 - al) + src[:, :3] * al
    return out.astype(np.uint8)


def name_tag(name, bg, fg):
    im = Image.new("RGBA", (360, 120), bg + (255,))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 359, 26], fill=fg + (255,))
    f = ImageFont.truetype(FONT, 64)
    try: f.set_variation_by_name("Black")
    except Exception: pass
    d.text((180, 74), name, font=f, fill=fg + (255,), anchor="mm")
    return im


_CACHE = {}
def make(chain, npc):
    C = CLERKS[npc]; B = CHAINS[chain]
    if npc not in _CACHE:      # (the texel map is the slow part: once per body, not once per chain)
        pos, uv, tri, nrm = glb(os.path.join(MESHY, npc, "rigged_meshy_mixamo.glb"))
        base0 = np.asarray(Image.open(os.path.join(LABTEX, npc + "_basecolor.jpg")).convert("RGB"))
        _CACHE[npc] = (pos[:, 1].max(), base0) + texel_positions(pos, uv, tri, nrm, base0.shape[0])
    H, base, P, N = _CACHE[npc]
    size = base.shape[0]
    have = ~np.isnan(P[..., 0])
    yy = np.where(have, P[..., 1] / H, -1.0)
    col = base.astype(np.float64)
    def near(c, tol):
        return np.linalg.norm(col - np.array(c, np.float64), axis=-1) < tol
    # the garments: zone AND colour (the garment's own colour, a generous tolerance for its shading)
    az = have & (yy >= C["apron_y"][0]) & (yy <= C["apron_y"][1]) & (np.abs(P[..., 0]) < 0.24)
    sz = have & (yy >= C["shirt_y"][0]) & (yy <= C["shirt_y"][1])
    apron = az & near(C["apron"], 70)
    shirt = sz & near(C["shirt"], 90) & ~apron
    # the seams: texels just outside every triangle (the picture's bleed round each UV island) belong to the garment
    # next to them when they have its colour - without this the old colour shows as hairlines along the seams
    def grow(m, c, tol, steps=6):
        for _ in range(steps):
            g = m.copy()
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                g |= np.roll(np.roll(m, dy, 0), dx, 1)
            m = m | (g & ~have & near(c, tol))
        return m
    apron = grow(apron, C["apron"], 70)
    shirt = grow(shirt, C["shirt"], 90) & ~apron
    out = recolour(base, shirt, B["shirt"])
    out = recolour(out, apron, B["apron"])
    # the badge on the apron's front (13 cm, a hand under the waist), the name tag on the chest (left of his heart:
    # the wearer's left is -X when he faces +Z)
    logo = Image.open(os.path.join(BRANDS, B.get("logo") or (chain + "/logo.png")))
    ay = H * (C["apron_y"][0] + (C["apron_y"][1] - C["apron_y"][0]) * 0.62)
    out = project(out, P, N, apron, logo, 0.0, ay, 0.15, 0.15)
    tag = name_tag(B["names"][npc], B["tag"][0], B["tag"][1])
    ty = H * (C["shirt_y"][0] + (C["shirt_y"][1] - C["shirt_y"][0]) * 0.72)
    out = project(out, P, N, shirt, tag, 0.085, ty, 0.075, 0.025)
    od = os.path.join(OUT, chain); os.makedirs(od, exist_ok=True)
    Image.fromarray(out).save(os.path.join(od, npc + "_basecolor.jpg"), quality=92)
    print("UNIFORM", chain, npc, "shirt texels", int(shirt.sum()), "apron texels", int(apron.sum()))


if __name__ == "__main__":
    # make_uniform.py [chain|all] [npc ...]
    chain = sys.argv[1] if len(sys.argv) > 1 else "starducks"
    for ch in (list(CHAINS) if chain == "all" else [chain]):
        for npc in (sys.argv[2:] or list(CLERKS)):
            make(ch, npc)
