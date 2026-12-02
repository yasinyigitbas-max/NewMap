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
json.dump(sizes, open(os.path.join(out, 'sizes.json'), 'w'), indent=1)
