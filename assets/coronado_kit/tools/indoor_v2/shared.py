"""The 13 shared shop fixtures (props/indoor/shared), modelled by hand (iv2.py). Blender frame: Z up, front -Y, origin at
the footprint centre on the floor. Footprints, heights and collision boxes are the old props' (replaced in place).
Each entry: name -> (builder, class cap, collision boxes, mount)."""
import math
from mathutils import Vector


def _goods_row(p, x0, x1, y0, y1, z0, h, strip, top='i_paint_black'):
    """a row of goods standing on a shelf: one block, its front face a window of a goods strip"""
    p.box((x0, y0, z0), (x1, y1, z0 + h), top, keys={'-y': strip})


def shop_counter(p):
    W, D0, D1, H = 0.91, -0.334, 0.338, 0.96
    # kick plinth, set back (dark)
    p.box((-W + 0.04, D0 + 0.05, 0), (W - 0.04, D1 - 0.03, 0.09), 'i_paint_black')
    # body: the customer's side in laminate panels with a raised frame, ends painted
    p.box((-W + 0.02, D0 + 0.03, 0.09), (W - 0.02, D1 - 0.02, H - 0.04), 'ti_laminate', bevel=0.006,
          keys={'+y': 'i_paint_black'})
    for x0, x1 in ((-W + 0.07, -0.33), (-0.28, 0.28), (0.33, W - 0.07)):   # three framed panels on the front
        p.box((x0, D0 + 0.015, 0.16), (x1, D0 + 0.03, H - 0.12), 'ti_wood', bevel=0.004)
    p.box((-W + 0.02, D0 + 0.012, H - 0.10), (W - 0.02, D0 + 0.03, H - 0.07), 'i_brass', bevel=0.003)   # brass rail
    # worktop: thick, overhanging, bevelled
    p.box((-W, D0, H - 0.04), (W, D1, H), 'ti_wood', bevel=0.008, seg=2)
    # the staff side: two open shelves (dark interior)
    for z in (0.32, 0.58):
        p.box((-W + 0.05, D1 - 0.30, z), (W - 0.05, D1 - 0.021, z + 0.02), 'ti_laminate')
    # card terminal on its stand
    p.box((0.42, -0.08, H), (0.52, 0.02, H + 0.015), 'i_plastic_black', bevel=0.003)
    p.box((0.44, -0.06, H + 0.015), (0.50, 0.0, H + 0.13), 'i_plastic_black', bevel=0.004, keys={'-y': 'keypad'})
    p.collide((-0.91, -0.34, 0), (0.91, 0.34, 0.96))


def cash_register(p):
    # cash drawer base, keyboard deck sloping up to the back, printer, customer display on a pole
    p.box((-0.20, -0.20, 0), (0.23, 0.19, 0.10), 'i_plastic_black', bevel=0.008, keys={'-y': 'ti_metal'})
    p.box((-0.18, -0.205, 0.035), (0.21, -0.19, 0.065), 'chrome', bevel=0.003)   # drawer handle strip
    p.slab([(-0.19, 0.10), (0.22, 0.10), (0.22, 0.17), (-0.19, 0.22)], -0.20, 0.03, 'plastic', bevel=0.006)
    # the keypad on the slope
    v = [(-0.15, -0.17, 0.106), (0.12, -0.17, 0.106), (0.12, 0.0, 0.181), (-0.15, 0.0, 0.181)]
    p.quad(*[(x, y, z + 0.002) for x, y, z in v], 'px:66,294,144,348')
    # cashier's screen on a short neck
    p.box((-0.12, 0.05, 0.22), (0.14, 0.17, 0.24), 'plastic', bevel=0.004)
    p.cyl((0.01, 0.12, 0.24), (0.01, 0.13, 0.30), 0.018, 'i_plastic_black', seg=8)
    p.box((-0.11, 0.07, 0.29), (0.13, 0.11, 0.44), 'i_plastic_black', bevel=0.006, keys={'-y': 'screen'})
    # receipt printer and its paper
    p.box((0.15, 0.04, 0.10), (0.235, 0.17, 0.18), 'plastic', bevel=0.006)
    p.box((0.165, 0.03, 0.175), (0.22, 0.06, 0.21), 'paint_cream')
    # customer display pole at the back
    p.cyl((-0.17, 0.17, 0.10), (-0.17, 0.17, 0.46), 0.012, 'chrome', seg=6)
    p.box((-0.205, 0.15, 0.45), (-0.10, 0.185, 0.51), 'i_plastic_black', bevel=0.004, keys={'+y': 'screen'})
    p.collide((-0.23, -0.20, 0), (0.23, 0.20, 0.52))


def wall_shelf(p):
    W, D0, D1, H = 0.5, -0.16, 0.17, 2.0
    t = 0.022
    for x in (-W, W - t):   # sides with a rounded front edge
        p.box((x, D0, 0), (x + t, D1, H), 'ti_wood', bevel=0.005)
    p.box((-W + t, D1 - 0.012, 0.08), (W - t, D1, H - 0.02), 'ti_laminate')   # back panel
    p.box((-W, D0, H - 0.03), (W, D1, H), 'ti_wood', bevel=0.006)   # top
    p.box((-W + t, D0 + 0.01, 0), (W - t, D1 - 0.012, 0.08), 'i_paint_black')   # plinth
    strips = ['goods_pack', 'goods_bottles', 'goods_pack', 'goods_books', 'goods_bottles']
    zs = [0.08, 0.44, 0.80, 1.16, 1.52]
    for i, z in enumerate(zs):
        p.box((-W + t, D0 + 0.01, z), (W - t, D1 - 0.012, z + 0.022), 'ti_wood', bevel=0.004)
        p.box((-W + t, D0 + 0.005, z + 0.022), (W - t, D0 + 0.012, z + 0.05), 'i_paint_black')   # price rail
        hgt = 0.26 if i < 4 else 0.22
        _goods_row(p, -W + t + 0.01, W - t - 0.01, D0 + 0.03, D1 - 0.03, z + 0.022, hgt, strips[i])
    p.collide((-0.5, -0.16, 0), (0.5, 0.16, 2.0))


def gondola_aisle(p):
    W, D, H = 0.611, 0.27, 1.82
    p.box((-W, -D, 0), (W, D, 0.10), 'i_paint_black', bevel=0.005)   # base deck
    p.box((-W + 0.03, -0.012, 0.10), (W - 0.03, 0.012, H - 0.06), 'ti_metal')   # central back panel
    for x in (-W, W - 0.04):   # uprights
        p.box((x, -0.03, 0), (x + 0.04, 0.03, H), 'ti_paint', bevel=0.006)
    p.box((-W, -0.035, H - 0.10), (W, 0.035, H), 'i_paint_navy', bevel=0.006, keys={'-y': 'badge', '+y': 'badge'})   # header
    strips = ['goods_pack', 'goods_bottles', 'goods_pack', 'goods_books']
    for s in (-1, 1):
        for i, z in enumerate((0.10, 0.48, 0.86, 1.24)):
            y0, y1 = (-D, -0.015) if s < 0 else (0.015, D)
            if i > 0:
                p.box((-W + 0.04, y0 + (0.03 if s < 0 else 0), z), (W - 0.04, y1 - (0 if s < 0 else 0.03), z + 0.02), 'ti_paint', bevel=0.004)
            fy0, fy1 = (y0 + (0.03 if s < 0 else 0.0), y1) if s < 0 else (y0, y1 - 0.03)
            blk = (-W + 0.05, fy0 + (0.02 if s < 0 else 0.01), z + (0.02 if i > 0 else 0.0)), (W - 0.05, fy1 - (0.01 if s < 0 else 0.02), z + 0.30)
            p.box(blk[0], blk[1], 'i_paint_black', keys={('-y' if s < 0 else '+y'): strips[(i + (s > 0)) % 4]})
    p.collide((-0.61, -0.27, 0), (0.61, 0.27, 1.82))


def display_table(p):
    W, D0, D1, H = 0.68, -0.38, 0.38, 0.78
    p.box((-W, D0, H - 0.035), (W, D1, H), 'ti_wood', bevel=0.007, seg=2)   # top
    p.box((-W + 0.06, D0 + 0.06, H - 0.11), (W - 0.06, D1 - 0.06, H - 0.035), 'ti_wood')   # apron
    for x in (-W + 0.05, W - 0.05):   # turned legs
        for y in (D0 + 0.05, D1 - 0.05):
            p.lathe([(0.034, 0), (0.038, 0.03), (0.030, 0.10), (0.034, 0.30), (0.028, 0.55), (0.036, 0.63), (0.036, H - 0.035)], 'ti_wood', seg=8,
                    at=(x, y, 0), cap_bot=False, cap_top=False)
    p.box((-0.22, D0 + 0.055, H - 0.10), (0.22, D0 + 0.065, H - 0.045), 'walnut', bevel=0.003)   # drawer front
    p.box((-0.03, D0 + 0.045, H - 0.08), (0.03, D0 + 0.055, H - 0.065), 'i_brass', bevel=0.002)   # its pull
    p.box((-W + 0.06, D0 + 0.08, 0.16), (W - 0.06, D1 - 0.08, 0.185), 'ti_wood', bevel=0.004)   # lower shelf
    # folded stacks on the top and the shelf
    rnd = p.rnd
    for x in (-0.48, -0.16, 0.16, 0.48):
        h = rnd.uniform(0.09, 0.16)
        p.box((x - 0.12, -0.16, H), (x + 0.12, 0.16, H + h), 'i_fabric', bevel=0.012, keys={'-y': 'goods_books', '+z': 'i_fabric'})
    for x in (-0.35, 0.0, 0.35):
        p.box((x - 0.14, -0.14, 0.185), (x + 0.14, 0.14, 0.30), 'i_fabric', bevel=0.010, keys={'-y': 'goods_pack'})
    p.collide((-0.68, -0.38, 0), (0.68, 0.38, 0.78))


def glass_display_case(p):
    W, D0, D1, H = 0.62, -0.29, 0.298, 1.1
    p.box((-W + 0.02, D0 + 0.03, 0), (W - 0.02, D1 - 0.02, 0.08), 'i_paint_black')   # kick
    p.box((-W, D0, 0.08), (W, D1, 0.62), 'ti_laminate', bevel=0.006, keys={'-y': 'ti_wood'})   # cabinet
    p.box((-W, D0 - 0.005, 0.62), (W, D1, 0.65), 'alum', bevel=0.004)   # frame base
    # the glass box: aluminium frame posts, glass panes, a shelf of goods showing through (kit glass is opaque)
    for x in (-W, W - 0.025):
        for y in (D0, D1 - 0.025):
            p.box((x, y, 0.65), (x + 0.025, y + 0.025, H - 0.02), 'alum')
    p.box((-W, D0, H - 0.025), (W, D1, H), 'alum', bevel=0.004)
    p.box((-W + 0.025, D0 + 0.004, 0.65), (W - 0.025, D0 + 0.010, H - 0.025), 'i_paint_black')   # front pane: the dark inside
    p.box((-W + 0.04, D0 + 0.001, 0.66), (W - 0.04, D0 + 0.004, 0.84), 'i_paint_black', keys={'-y': 'goods_pack'})   # goods on the floor of the case
    p.box((-W + 0.04, D0 + 0.001, 0.87), (W - 0.04, D0 + 0.004, 1.05), 'i_paint_black', keys={'-y': 'goods_books'})   # and on the glass shelf
    p.box((-W + 0.025, D1 - 0.010, 0.65), (W - 0.025, D1 - 0.004, H - 0.025), 'ti_glass')
    for x in (-W + 0.004, W - 0.010):
        p.box((x, D0 + 0.025, 0.65), (x + 0.006, D1 - 0.025, H - 0.025), 'ti_glass')
    p.box((-W + 0.03, D0 + 0.02, 0.85), (W - 0.03, D1 - 0.02, 0.86), 'ti_glass')   # inner shelf
    p.box((-W + 0.03, D0 + 0.02, H - 0.03), (W - 0.03, D1 - 0.02, H - 0.025), 'ti_glass')
    p.collide((-0.62, -0.29, 0), (0.62, 0.29, 1.1))


def waiting_bench(p):
    W, D0, D1 = 0.741, -0.255, 0.265
    # steel frame ends (legs and armrest in one loop), padded seat and back
    for x in (-W + 0.015, W - 0.015):
        p.tube([(x, D0 + 0.03, 0.0), (x, D0 + 0.03, 0.62), (x, D1 - 0.10, 0.62), (x, D1 - 0.03, 0.0)], 0.015, 'steel', seg=6)
        p.box((x - 0.025, D0 + 0.01, 0.60), (x + 0.025, D1 - 0.08, 0.63), 'ti_wood', bevel=0.006)   # arm pad
    p.tube([(-W + 0.015, 0.0, 0.10), (W - 0.015, 0.0, 0.10)], 0.012, 'steel', seg=6)   # stretcher
    p.box((-W + 0.04, D0 + 0.04, 0.40), (W - 0.04, D1 - 0.06, 0.46), 'i_fabric', bevel=0.02, seg=1)   # seat
    p.box((-W + 0.04, D1 - 0.11, 0.48), (W - 0.04, D1 - 0.05, 0.86), 'i_fabric', bevel=0.02, seg=1)   # back
    for x in (-0.25, 0.25):
        p.box((x - 0.005, D0 + 0.035, 0.40), (x + 0.005, D1 - 0.06, 0.465), 'i_plastic_black')   # seat divisions
    p.box((-W + 0.04, D1 - 0.06, 0.40), (W - 0.04, D1 - 0.045, 0.48), 'steel')   # rail under the back
    p.collide((-0.76, -0.28, 0), (0.76, 0.28, 0.88))


def side_chair(p):
    D0, D1 = -0.224, 0.273
    for x in (-0.20, 0.17):   # front legs, tapered
        p.slab([(x, 0), (x + 0.03, 0), (x + 0.035, 0.45), (x - 0.005, 0.45)], D0 + 0.01, D0 + 0.045, 'ti_wood')
    for x in (-0.205, 0.17):   # back legs rising into the back posts, raked
        p.slab([(x, 0), (x + 0.035, 0), (x + 0.035, 0.92), (x, 0.92)], D1 - 0.045, D1 - 0.005, 'ti_wood')
    p.box((-0.21, D0, 0.42), (0.21, D1 - 0.01, 0.45), 'ti_wood', bevel=0.006)   # seat board
    p.box((-0.19, D0 + 0.02, 0.45), (0.19, D1 - 0.05, 0.49), 'i_fabric', bevel=0.015)   # cushion
    for z in (0.62, 0.86):
        p.box((-0.18, D1 - 0.04, z), (0.18, D1 - 0.015, z + (0.06 if z > 0.8 else 0.035)), 'ti_wood', bevel=0.005)   # back rails
    for x in (-0.09, 0.0, 0.09):
        p.box((x - 0.012, D1 - 0.035, 0.49), (x + 0.012, D1 - 0.02, 0.86), 'ti_wood')   # spindles
    for y in (D0 + 0.03, D1 - 0.03):
        p.box((-0.18, y - 0.01, 0.15), (0.18, y + 0.01, 0.17), 'ti_wood')   # stretchers
    p.collide((-0.24, -0.26, 0), (0.24, 0.26, 0.92))


def potted_plant(p):
    # terracotta pot with a rolled rim, soil, a fig of leaf cards on stems
    p.lathe([(0.12, 0.0), (0.14, 0.02), (0.165, 0.22), (0.175, 0.225), (0.178, 0.27), (0.16, 0.275), (0.155, 0.26)], 'ceramic', seg=12, cap_top=False,
            at=(0.02, 0, 0))
    p.lathe([(0.155, 0.255), (0.0, 0.255)], 'soil', seg=12, at=(0.02, 0, 0), cap_top=False, cap_bot=False)
    rnd = p.rnd
    base = (0.02, 0.0, 0.255)
    for i in range(7):
        a = 2 * math.pi * i / 7 + rnd.uniform(-0.3, 0.3)
        h = rnd.uniform(0.35, 0.58)
        tip = Vector(base) + Vector((math.cos(a) * 0.10, math.sin(a) * 0.09, h))
        p.cyl(base, tip, 0.006, 'leaf', seg=3, caps=False)
        for k in range(2):   # two leaves on each stem, a bent card each (both sides)
            t = 0.55 + 0.4 * k
            at = Vector(base).lerp(tip, t)
            d = Vector((math.cos(a + k * 0.9), math.sin(a + k * 0.9), 0.35)).normalized()
            side = d.cross(Vector((0, 0, 1))).normalized() * 0.045
            L = 0.16
            a0, a1, a2, a3 = at, at + d * L * 0.5 + side, at + d * L, at + d * L * 0.5 - side
            mid = at + d * L * 0.5 + Vector((0, 0, 0.02))
            for q in ((a0, a1, mid), (a1, a2, mid), (a2, a3, mid), (a3, a0, mid)):
                p._tag([p.bm.faces.new([p.bm.verts.new(v) for v in q])], 'leaf')
                p._tag([p.bm.faces.new([p.bm.verts.new(v) for v in reversed(q)])], 'leaf')
    p.collide((-0.17, -0.17, 0), (0.17, 0.17, 0.28))


def indoor_bin(p):
    # a pedal bin: brushed steel body, black lid ring, domed lid, pedal at the front
    p.lathe([(0.115, 0.0), (0.13, 0.015), (0.142, 0.46), (0.145, 0.47)], 'ti_metal', seg=12, cap_top=False)
    p.lathe([(0.147, 0.468), (0.150, 0.49), (0.14, 0.505), (0.09, 0.535), (0.0, 0.542)], 'i_plastic_black', seg=12, cap_bot=False, cap_top=False)
    p.box((-0.06, -0.197, 0.0), (0.06, -0.12, 0.035), 'i_plastic_black', bevel=0.008)   # pedal
    p.collide((-0.17, -0.17, 0), (0.17, 0.17, 0.54))


def drinks_fridge(p):
    W0, W1, D0, D1, H = -0.39, 0.395, -0.402, 0.36, 2.0
    p.box((W0, D0 + 0.04, 0.0), (W1, D1, H - 0.22), 'ti_paint', bevel=0.012, keys={'+y': 'i_paint_black'})   # cabinet
    p.box((W0 + 0.02, D0 + 0.07, 0.0), (W1 - 0.02, D0 + 0.10, 0.10), 'i_paint_black')   # vent grille band
    p.box((W0, D0 + 0.04, H - 0.22), (W1, D1, H), 'i_paint_navy', bevel=0.012, keys={'-y': 'badge'})   # lit header
    # the glass door: a frame, the window (bottles behind the opaque kit glass), a long handle
    p.box((W0 + 0.01, D0, 0.10), (W1 - 0.01, D0 + 0.04, H - 0.23), 'alum', bevel=0.008)
    p.box((W0 + 0.06, D0 - 0.003, 0.16), (W1 - 0.06, D0 + 0.005, H - 0.29), 'i_paint_black')   # the dark inside
    zs = [0.17, 0.53, 0.89, 1.25]
    for i, z in enumerate(zs):   # four shelves of bottles behind the glass, each a row of the strip in scale
        p.box((W0 + 0.07, D0 - 0.006, z + 0.03), (W1 - 0.07, D0 - 0.003, z + 0.33), 'i_paint_black', keys={'-y': 'goods_bottles' if i % 2 == 0 else 'goods_pack'})
        p.box((W0 + 0.06, D0 - 0.009, z), (W1 - 0.06, D0 - 0.003, z + 0.03), 'steel')   # shelf edge
    p.box((W1 - 0.06, D0 - 0.045, 0.75), (W1 - 0.035, D0 - 0.025, 1.35), 'chrome', bevel=0.006)   # handle
    for z in (0.76, 1.34):
        p.box((W1 - 0.055, D0 - 0.03, z - 0.01), (W1 - 0.04, D0 + 0.0, z), 'chrome')
    p.collide((-0.39, -0.38, 0), (0.39, 0.38, 2.0))


def brochure_rack(p):
    W, D, H = 0.26, 0.21, 1.55
    p.box((-W, -D, 0), (W, D, 0.02), 'i_plastic_black', bevel=0.008)   # floor plate
    for x in (-0.22, 0.22):
        p.cyl((x, 0.05, 0.02), (x, 0.08, H), 0.014, 'chrome', seg=8)   # two posts, leaning back
    p.box((-0.24, 0.03, H - 0.20), (0.24, 0.10, H), 'i_paint_navy', bevel=0.006, keys={'-y': 'badge'})   # header sign
    for i, z in enumerate((0.25, 0.55, 0.85, 1.15)):   # four pockets, tilted, with leaflets
        y0 = -0.17 + 0.02 * i
        p.slab([(-0.22, z), (0.22, z), (0.22, z + 0.06), (-0.22, z + 0.06)], y0, y0 + 0.012, 'i_plastic_black')   # pocket front lip
        p.slab([(-0.21, z + 0.01), (0.21, z + 0.01), (0.21, z + 0.24), (-0.21, z + 0.24)], y0 + 0.02, y0 + 0.03, 'goods_books')
    p.collide((-0.26, -0.21, 0), (0.26, 0.21, 1.55))


def menu_board(p):
    W, D0, D1, H = 0.85, -0.035, 0.045, 0.93
    p.box((-W, D0 + 0.02, 0), (W, D1, H), 'i_paint_black', bevel=0.004)   # backboard
    for (x0, z0, x1, z1) in ((-W, 0, W, 0.05), (-W, H - 0.05, W, H), (-W, 0, -W + 0.05, H), (W - 0.05, 0, W, H)):
        p.box((x0, D0, z0), (x1, D0 + 0.025, z1), 'ti_wood', bevel=0.006)   # frame
    p.box((-W + 0.06, D0 + 0.012, 0.06), (-0.02, D0 + 0.02, H - 0.06), 'i_paint_black', keys={'-y': 'px:898,258,958,382'})   # two menus (its slot, painted by paint_slots.py)
    p.box((0.02, D0 + 0.012, 0.06), (W - 0.06, D0 + 0.02, H - 0.06), 'i_paint_black', keys={'-y': 'px:962,258,1022,382'})
    p.box((-0.015, D0 + 0.01, 0.06), (0.015, D0 + 0.025, H - 0.06), 'ti_wood')   # centre bar
    p.collide((-0.85, -0.045, 0), (0.85, 0.045, 0.92))


PROPS = {
    'shop_counter': (shop_counter, 1200, 'ground'), 'cash_register': (cash_register, 600, 'ground'),
    'wall_shelf': (wall_shelf, 1200, 'ground'), 'gondola_aisle': (gondola_aisle, 1200, 'ground'),
    'display_table': (display_table, 1100, 'ground'), 'glass_display_case': (glass_display_case, 1200, 'ground'),
    'waiting_bench': (waiting_bench, 500, 'ground'), 'side_chair': (side_chair, 550, 'ground'),
    'potted_plant': (potted_plant, 400, 'ground'), 'indoor_bin': (indoor_bin, 250, 'ground'),
    'drinks_fridge': (drinks_fridge, 1200, 'ground'), 'brochure_rack': (brochure_rack, 400, 'ground'),
    'menu_board': (menu_board, 400, 'wall'),
}
