"""The shark's shape and atlas layout, shared by paint_shark.py and shark_build.py. Game coords, metres: the shark
faces +Z, origin at the middle of the body on its centre line. 3.8 m long (a big one: it has to take a swimmer whole).

Atlas 512 x 512 (shark_atlas.png):
  body    x 0-512, y 0-256 : the body tube, x = along (tail end -> snout), y = round (0 back, 64 left, 128 belly)
  dorsal  x 0-128,   y 256-384 : fins painted as (along, up) boxes
  caudal  x 128-256, y 256-384
  pector  x 256-384, y 256-384
  small   x 384-512, y 256-384 (second dorsal, pelvic, anal)
  mouth   x 0-128,   y 384-512 : left half gum / mouth floor (dark pink), right half teeth white
"""
RINGS = [  # z, y centre, half width, half height
    (-1.52, 0.05, 0.055, 0.080),
    (-1.30, 0.03, 0.10, 0.14),
    (-0.95, 0.01, 0.20, 0.25),
    (-0.55, 0.00, 0.30, 0.34),
    (-0.10, 0.00, 0.36, 0.40),
    (0.35, 0.00, 0.37, 0.40),
    (0.80, -0.01, 0.34, 0.36),
    (1.15, -0.02, 0.28, 0.29),
    (1.45, -0.01, 0.20, 0.20),
    (1.68, 0.00, 0.12, 0.12),
    (1.82, 0.01, 0.06, 0.06),
]
TAIL_PT = (-1.60, 0.06)
SNOUT_PT = (1.90, 0.02)
SIDES = 12
SPINE = [(-1.50, 'tail'), (-1.15, 'spine2'), (-0.60, 'spine1'), (0.20, 'spine0'), (1.20, 'head')]

BOX = {
    'body': (0, 0, 512, 256),
    'dorsal': (0, 256, 128, 384),
    'caudal': (128, 256, 256, 384),
    'pector': (256, 256, 384, 384),
    'small': (384, 256, 512, 384),
    'gum': (0, 384, 64, 512),
    'teeth': (64, 384, 128, 512),
}
EYE = (0.930, 0.205)      # (s along the body, a round): the left eye; the right one is at 1 - a
GILLS = (0.735, 0.80)     # s range of the five gill slits


def box_uv(name, u, v):
    """u, v in 0..1 inside the named box -> pixel."""
    x0, y0, x1, y1 = BOX[name]
    return x0 + u * (x1 - x0), y0 + v * (y1 - y0)


def body_uv(s, a):
    return box_uv('body', s, a)
