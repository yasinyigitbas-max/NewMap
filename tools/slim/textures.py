"""Slim pilot textures: python3 tools/slim/textures.py <out_dir>
Each texture set at full, half and quarter size (per side). From half on there is no ORM map (Yasin, 2 Dec 2026):
 - kit atlases (buildings bld / city, props page B): AO is already in the colour (and vertex colour); the colour gets an
   alpha channel = roughness (ORM green). ASTC 4x4 costs 8 bits a pixel with or without alpha, so roughness is free.
   Metallic (ORM blue) is dropped: metal areas are darkened in the colour instead.
 - the car: its colour's alpha is the paint / glass mask, so roughness comes from the mask in the shader (as it does with
   no maps); its AO (ORM red) is multiplied into the colour.
Writes <set>_<k>_{color,normal[,orm][,emissive]}.png and sizes.json (pixels and ASTC 4x4 memory with mipmaps)."""
import sys, os, json
from PIL import Image, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
K = os.path.join(ROOT, 'assets/coronado_kit')
SETS = {
    'house': dict(color=K + '/textures/bld_color.png', normal=K + '/textures/bld_normal.png', orm=K + '/textures/bld_orm.png', emissive=K + '/textures/bld_emissive.png'),
    'tower': dict(color=K + '/textures/city_color.png', normal=K + '/textures/city_normal.png', orm=K + '/textures/city_orm.png', emissive=K + '/textures/city_emissive.png'),
    'shelter': dict(color=K + '/atlases/props_b_color_clean.png', normal=K + '/atlases/props_b_normal.png', orm=K + '/atlases/props_b_orm.png'),
    'car': dict(color=ROOT + '/vehicles/models/cartex/stern_e_veh_albedo.png', normal=ROOT + '/vehicles/models/cartex/stern_e_veh_normal.png', orm=ROOT + '/vehicles/models/cartex/stern_e_veh_orm.png', car=True),
}
out = sys.argv[1]
os.makedirs(out, exist_ok=True)


def astc(w, h):
    return int(((w + 3) // 4) * ((h + 3) // 4) * 16 * 4 / 3)   # (ASTC 4x4: 16 bytes a block; mipmaps add a third)


def half(im, n, nearest=False):
    w, h = im.size
    return im if n == 1 else im.resize((max(1, w // n), max(1, h // n)), Image.NEAREST if nearest else Image.LANCZOS)


sizes = {}
for nm, s in SETS.items():
    sizes[nm] = {}
    col = Image.open(s['color']); nrm = Image.open(s['normal']).convert('RGB'); orm = Image.open(s['orm']).convert('RGB')
    for k, n in (('full', 1), ('half', 2), ('quarter', 4)):
        files = {}
        if k == 'full':
            files['color'] = half(col, 1); files['normal'] = nrm; files['orm'] = orm
        else:
            w, h = col.size[0] // n, col.size[1] // n
            if s.get('car'):
                rgb = col.convert('RGB').resize((w, h), Image.LANCZOS)
                ao = orm.split()[0].resize((w, h), Image.LANCZOS)
                rgb = ImageChops.multiply(rgb, Image.merge('RGB', (ao, ao, ao)))
                a = col.convert('RGBA').split()[3].resize((w, h), Image.NEAREST)   # (the mask: no blending of its levels)
                files['color'] = Image.merge('RGBA', (*rgb.split(), a))
            else:
                rgb = col.convert('RGB').resize((w, h), Image.LANCZOS)
                rough = orm.split()[1].resize((w, h), Image.LANCZOS)
                # (no metallic any more: a metal's colour is its reflection, which reads about half as bright as the
                # colour itself - darken the metal areas so a steel roof stays steel grey, not white)
                metal = orm.split()[2].resize((w, h), Image.LANCZOS).point(lambda v: 255 - int(v * 0.5))
                rgb = ImageChops.multiply(rgb, Image.merge('RGB', (metal, metal, metal)))
                files['color'] = Image.merge('RGBA', (*rgb.split(), rough))
            files['normal'] = half(nrm, n)
        if 'emissive' in s:
            files['emissive'] = half(Image.open(s['emissive']).convert('RGB'), n)
        mem = 0
        sizes[nm][k] = {}
        for role, im in files.items():
            im.save(os.path.join(out, '%s_%s_%s.png' % (nm, k, role)))
            sizes[nm][k][role] = list(im.size)
            mem += astc(*im.size)
        sizes[nm][k]['astc_bytes'] = mem
        print('TEX %-8s %-8s %s  %.2f MB' % (nm, k, ' '.join('%s %dx%d' % (r, *sizes[nm][k][r]) for r in files), mem / 2 ** 20))

# ---- the stylised test (Yasin, 2 Dec: "a stylized look instead of chasing realism"): one small colour map per set, no
# normal map, no ORM. Painted from the same atlas: a Kuwahara filter (each pixel takes the mean of its calmest neighbouring
# quarter: flat patches of colour with crisp edges, like brushwork), a little more colour. The AO stays
# in the vertex colours (kit) or is painted in (the car). Its alpha: the car's mask, else a flat roughness.
import numpy as np


def kuwahara(a, r):
    H, W, _ = a.shape
    p = np.pad(a, ((r, r), (r, r), (0, 0)), mode='edge')
    lum = p @ np.array([0.299, 0.587, 0.114])
    def integ(x):
        return np.pad(x.cumsum(0).cumsum(1), ((1, 0), (1, 0)) + ((0, 0),) * (x.ndim - 2))
    S, S2, SC = integ(lum), integ(lum * lum), integ(p)
    n = (r + 1) ** 2
    best_v = np.full((H, W), np.inf); out = np.zeros_like(a)
    ys, xs = np.mgrid[0:H, 0:W]
    for dy in (0, r):
        for dx in (0, r):
            y0, x0 = ys + dy, xs + dx; y1, x1 = y0 + r + 1, x0 + r + 1
            box = lambda I: I[y1, x1] - I[y0, x1] - I[y1, x0] + I[y0, x0]
            m = box(S) / n; v = box(S2) / n - m * m
            c = box(SC) / n
            take = v < best_v
            best_v = np.where(take, v, best_v); out[take] = c[take]
    return out


def paint(im, size, r):
    a = np.asarray(im.convert('RGB').resize((size, size), Image.LANCZOS), dtype=np.float64) / 255.0
    a = kuwahara(a, r)
    g = a.mean(2, keepdims=True); a = np.clip(g + (a - g) * 1.35, 0, 1)      # (more colour)
    a = np.clip((a - 0.5) * 1.05 + 0.52, 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8))


STYLE = {'house': 512, 'tower': 512, 'shelter': 256, 'car': 256}
for nm, s in SETS.items():
    col = Image.open(s['color']); orm = Image.open(s['orm']).convert('RGB'); size = STYLE[nm]
    if s.get('car'):
        ao = orm.split()[0].resize(col.size, Image.LANCZOS)
        base = ImageChops.multiply(col.convert('RGB'), Image.merge('RGB', (ao, ao, ao)))
        rgb = paint(base, size, 2)
        a = col.convert('RGBA').split()[3].resize((size, size), Image.NEAREST)
    else:
        metal = orm.split()[2].resize(col.size, Image.LANCZOS).point(lambda v: 255 - int(v * 0.5))
        rgb = paint(ImageChops.multiply(col.convert('RGB'), Image.merge('RGB', (metal, metal, metal))), size, 3)
        a = Image.new('L', (size, size), 220)
    Image.merge('RGBA', (*rgb.split(), a)).save(os.path.join(out, '%s_style_color.png' % nm))
    sizes[nm]['style'] = {'color': [size, size], 'astc_bytes': astc(size, size)}
    print('TEX %-8s style    color %dx%d  %.2f MB' % (nm, size, size, astc(size, size) / 2 ** 20))
json.dump(sizes, open(os.path.join(out, 'sizes.json'), 'w'), indent=1)
