"""python3 paint_slots.py <page_png>: new art into the slots the rebuilt props own on page I (in place: the old props'
own slots). menu_board (896..1024 x 256..384): two chalkboard menus, a heading and priced lines in chalk."""
import sys, random
from PIL import Image, ImageDraw
path = sys.argv[1]
im = Image.open(path).convert('RGBA')
d = ImageDraw.Draw(im)
rnd = random.Random(5)
for x0 in (898, 962):   # two boards, 60 x 124 px each (0.77 x 0.81 m: about 75 px a metre across)
    d.rectangle((x0, 258, x0 + 59, 381), fill=(28, 34, 30, 255))
    for k in range(400):   # chalk dust
        x, y = rnd.randint(x0, x0 + 59), rnd.randint(258, 381)
        c = rnd.randint(34, 46); d.point((x, y), fill=(c, c + 4, c + 2, 255))
    d.rectangle((x0 + 8, 264, x0 + 51, 270), fill=(236, 214, 120, 255))   # heading
    y = 280
    while y < 372:
        if rnd.random() < 0.18:   # a section heading
            d.rectangle((x0 + 5, y, x0 + 30, y + 3), fill=(230, 160, 150, 255)); y += 9; continue
        w = rnd.randint(22, 38)
        d.rectangle((x0 + 5, y, x0 + 5 + w, y + 2), fill=(225, 225, 215, 255))   # item
        d.rectangle((x0 + 46, y, x0 + 54, y + 2), fill=(225, 225, 215, 255))     # price
        y += 7
im.save(path)
print('painted menu_board slot')
