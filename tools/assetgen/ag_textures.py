"""assetgen's quarter texture sets: python3 tools/assetgen/ag_textures.py
From the kit's building atlases (bld, city) to assets/coronado_kit/textures_q/<atlas>_q_{color,normal,emissive}.png,
at a quarter of today's memory or less (Yasin, 2 Dec 2026: "tris and textures and everything can be maximum a quarter"):
  colour   2048 -> 1024 RGBA: alpha = roughness (ORM green). ASTC 4x4 costs the same with or without alpha.
           Metal areas (ORM blue) are darkened in the colour instead of a metallic channel.
  normal   1024 -> 512;  emissive (the night window glow) 1024 -> 512;  ORM: dropped (its AO is in the vertex colours).
Today 2048 + 3 x 1024 = 9.33 MB (ASTC 4x4 with mips); quarter set 1024 + 2 x 512 = 2.00 MB (21 %).
The layouts' uv coordinates are fractions of the page, so atlas_layout.json / city_layout.json hold unchanged."""
import os, json
from PIL import Image, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'assets/coronado_kit/textures'); OUT = os.path.join(ROOT, 'assets/coronado_kit/textures_q')
astc = lambda w, h: ((w + 3) // 4) * ((h + 3) // 4) * 16 * 4 / 3

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); sizes = {}
    for a in ('bld', 'city'):
        col = Image.open('%s/%s_color.png' % (SRC, a)).convert('RGB'); orm = Image.open('%s/%s_orm.png' % (SRC, a)).convert('RGB')
        w, h = col.size[0] // 2, col.size[1] // 2
        rgb = col.resize((w, h), Image.LANCZOS)
        metal = orm.split()[2].resize((w, h), Image.LANCZOS).point(lambda v: 255 - int(v * 0.5))
        rgb = ImageChops.multiply(rgb, Image.merge('RGB', (metal,) * 3))
        rough = orm.split()[1].resize((w, h), Image.LANCZOS)
        files = {'color': Image.merge('RGBA', (*rgb.split(), rough))}
        for r in ('normal', 'emissive'):
            im = Image.open('%s/%s_%s.png' % (SRC, a, r)).convert('RGB'); files[r] = im.resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS)
        old = sum(astc(*Image.open('%s/%s_%s.png' % (SRC, a, r)).size) for r in ('color', 'normal', 'orm', 'emissive'))
        new = 0
        for r, im in files.items():
            im.save('%s/%s_q_%s.png' % (OUT, a, r), optimize=True); new += astc(*im.size)
        sizes[a] = {'today_mb': round(old / 2 ** 20, 2), 'quarter_mb': round(new / 2 ** 20, 2), **{r: list(im.size) for r, im in files.items()}}
        print(a, sizes[a])
    json.dump(sizes, open(OUT + '/sizes.json', 'w'), indent=1)
