"""The story props atlas (512 px): 64 px colour swatches (col, row, linear-ish sRGB colour), named boxes for decals,
the feathers and the net. GLOW swatches glow (alpha 0)."""
SWATCH = {
    'alien_white': (0, 0, (0.86, 0.88, 0.86)), 'alien_teal': (1, 0, (0.22, 0.52, 0.52)), 'glow_green': (2, 0, (0.45, 1.0, 0.40)),
    'glow_teal': (3, 0, (0.40, 1.0, 0.85)), 'gunmetal': (4, 0, (0.20, 0.22, 0.24)), 'black_plastic': (5, 0, (0.07, 0.07, 0.08)),
    'rubber': (6, 0, (0.12, 0.12, 0.12)), 'steel': (7, 0, (0.62, 0.64, 0.66)),
    'navy_white': (0, 1, (0.90, 0.90, 0.88)), 'safety_orange': (1, 1, (0.95, 0.42, 0.08)), 'safety_yellow': (2, 1, (0.95, 0.80, 0.12)),
    'glow_blue': (3, 1, (0.45, 0.75, 1.0)), 'wood_cue': (4, 1, (0.72, 0.52, 0.30)), 'wood_dark': (5, 1, (0.30, 0.18, 0.10)),
    'cue_tip_blue': (6, 1, (0.20, 0.35, 0.70)), 'iron_dark': (7, 1, (0.16, 0.16, 0.17)),
    'lens_glass': (0, 2, (0.10, 0.16, 0.24)), 'brass': (1, 2, (0.72, 0.58, 0.28)), 'leather_brown': (2, 2, (0.36, 0.22, 0.14)),
    'olive_drab': (3, 2, (0.30, 0.32, 0.20)), 'paper': (4, 2, (0.93, 0.92, 0.88)), 'cardboard': (5, 2, (0.62, 0.48, 0.32)),
    'notebook_pages': (6, 2, (0.94, 0.92, 0.84)), 'chrome': (7, 2, (0.78, 0.80, 0.84)),
    'cassette_black': (0, 3, (0.10, 0.10, 0.11)), 'rubber_red': (1, 3, (0.62, 0.10, 0.10)), 'stamp_ink': (2, 3, (0.45, 0.08, 0.10)),
    'clipboard_board': (3, 3, (0.55, 0.40, 0.25)), 'lanyard_blue': (4, 3, (0.15, 0.30, 0.65)), 'door_grey': (5, 3, (0.46, 0.49, 0.52)),
    'ladder_steel': (6, 3, (0.55, 0.57, 0.58)), 'rust': (7, 3, (0.45, 0.25, 0.14)),
    'goo_green': (6, 6, (0.18, 0.62, 0.16)), 'concrete': (7, 6, (0.55, 0.55, 0.53)),
}
GLOW = {'glow_green', 'glow_teal', 'glow_blue'}
BOX = {
    'sign': (384, 256, 512, 384),           # door sign: Zib's writing over CREW
    'form': (0, 384, 64, 448), 'badge': (64, 384, 128, 448), 'notebook_cover': (128, 384, 192, 448), 'cassette': (192, 384, 256, 448),
    'net': (256, 384, 384, 512),
}
for _k in range(6):                       # feathers: 64 x 128 tiles, rows 4-5, columns 0-5
    BOX['feather_%d' % _k] = (_k * 64, 256, (_k + 1) * 64, 384)


def S(name):
    """swatch name -> (col, row) for prims.py"""
    c, r, _ = SWATCH[name]
    return (c, r)
