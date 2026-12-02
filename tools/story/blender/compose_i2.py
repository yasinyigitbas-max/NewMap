"""Writes page I2 from the bake layers (indoor_i2_build.py): colour 2048 x 1024 with the AO baked in (kit rule),
normal 1024 x 512, ORM 512 x 256 (R = AO, G = roughness, B = metallic), and their .import files (page I's settings).
  python3 tools/story/blender/compose_i2.py <layers dir>"""
import sys, os, re
import numpy as np
from PIL import Image
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
A = os.path.join(REPO, 'assets/coronado_kit/atlases')
L = sys.argv[1]
ld = lambda n: np.asarray(Image.open(os.path.join(L, 'i2_%s.png' % n)).convert('RGB'), np.float32) / 255.0
col, nrm, ao, rgh, met = ld('color'), ld('normal'), ld('ao')[..., 0], ld('rough')[..., 0], ld('metal')[..., 0]
c = col * (0.30 + 0.70 * ao[..., None] ** 0.9)
Image.fromarray((np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(A, 'props_i2_color.png'), optimize=True)
Image.fromarray((nrm * 255 + 0.5).astype(np.uint8)).resize((1024, 512), Image.LANCZOS).save(os.path.join(A, 'props_i2_normal.png'), optimize=True)
orm = np.dstack([ao, rgh, met])
Image.fromarray((np.clip(orm, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((512, 256), Image.LANCZOS).save(os.path.join(A, 'props_i2_orm.png'), optimize=True)
for src, dst in (('props_i_color_clean', 'props_i2_color'), ('props_i_normal', 'props_i2_normal'), ('props_i_orm', 'props_i2_orm')):
    t = open(os.path.join(A, src + '.png.import')).read()
    t = re.sub(r'^uid=.*\n', '', t, flags=re.M)
    t = t.replace(src + '.png', dst + '.png')
    t = re.sub(r'(path|dest_files)=(.*)%s\.png-[0-9a-f]+' % dst, lambda m: m.group(0), t)
    t = re.sub(r'res://\.godot/imported/%s\.png-[0-9a-f]+\.' % dst, 'res://.godot/imported/%s.png-0.' % dst, t)
    open(os.path.join(A, dst + '.png.import'), 'w').write(t)
print('PAGE I2 written')
