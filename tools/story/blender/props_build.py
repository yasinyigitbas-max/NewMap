"""The story's small things that are not in the kit: the alien kit (six hand weapons and the goo-bomb splat), the
melee props the story names (frying pan, pool cue, wrench, tyre iron), the Navy's net gun, stun rifle and net,
Finch's binoculars and telescope, Zib's notebook, the six feathers, cutscene smalls (tape recorder, stamp, clipboard,
badge) and the sky wall with its ladder and door. One 512 atlas and one material for all of them (story_props_atlas).
Hand-held props follow the kit's weapons: Y up, the business end +Z, origin = the right hand's grip (grip_r).
  blender -b --python tools/story/blender/props_build.py -- <out dir>        (writes <out>/manifest_story_props.json)"""
import bpy, sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meshkit import M
from prims import cyl, sphere, torus, box, plate, lathe, rot, uvb
from props_shape import S, BOX
from blender_util import clean_scene, object_from, export_glb, tri_count

OUT = sys.argv[sys.argv.index('--') + 1]
os.makedirs(OUT, exist_ok=True)
clean_scene()
MANIFEST = {}
Z = (0, 0, 1); Y = (0, 1, 0); X = (1, 0, 0)


def save(name, m, mat='story_props', note='', grips=None, muzzle=None, hold=None, extra=None):
    ob = object_from(name, m, None, mat, smooth=False)
    export_glb(os.path.join(OUT, name + '.glb'), [ob], False)
    xs = [v[0] for v in m.v]; ys = [v[1] for v in m.v]; zs = [v[2] for v in m.v]
    MANIFEST[name] = {'file': name + '.glb', 'tris': tri_count(ob), 'note': note,
                      'size_m': [round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3), round(max(zs) - min(zs), 3)]}
    if grips:
        MANIFEST[name]['grips'] = {'hold': hold, 'points': grips,
                                   'space': 'glTF / Godot local, metres, Y up, business end +Z, origin = grip_r'}
    if muzzle:
        MANIFEST[name]['muzzle'] = muzzle
    if extra:
        MANIFEST[name].update(extra)
    print('TRIS', name, MANIFEST[name]['tris'])
    bpy.data.objects.remove(ob)


def grip(m, sw='black_plastic', h=0.11, rake=18):
    """a pistol grip below the origin, raked back"""
    box(m, (0, -h / 2 + 0.01, -0.01), (0.03, h, 0.045), S(sw), R=rot(pitch=-rake))


# ------------------------------------------------------------------ the alien kit (2.1 ... 4.2)
def stopper():
    m = M(512)
    grip(m, 'alien_teal')
    cyl(m, (0, 0.045, -0.06), (0, 0.045, 0.12), 0.028, 0.024, 10, S('alien_white'))
    torus(m, (0, 0.045, 0.15), Z, 0.042, 0.010, 14, 6, S('alien_white'))
    sphere(m, (0, 0.045, 0.15), 0.022, 10, 6, S('glow_teal'))
    cyl(m, (0, 0.045, 0.12), (0, 0.045, 0.14), 0.012, 0.012, 6, S('gunmetal'))
    box(m, (0, 0.078, 0.03), (0.012, 0.012, 0.09), S('glow_teal'))
    save('alien_stopper', m, note='freezes one person or car; a ring emitter with a teal core', grips={'grip_r': [0, 0, 0]},
         muzzle=[0, 0.045, 0.16], hold='pistol')


def puddler():
    m = M(512)
    grip(m, 'alien_teal')
    lathe(m, (0, 0.05, -0.08), Z, [(0.02, 0), (0.036, 0.03), (0.036, 0.12), (0.024, 0.17), (0.012, 0.22)], 12, S('alien_white'), cap0=True, cap1=True)
    sphere(m, (0, 0.10, 0.02), 0.032, 12, 8, S('glow_green'))
    torus(m, (0, 0.10, 0.02), Y, 0.034, 0.006, 12, 4, S('gunmetal'))
    cyl(m, (0, 0.05, 0.135), (0, 0.05, 0.175), 0.011, 0.017, 8, S('glow_green'))
    save('alien_puddler', m, note='turns a person into a green puddle (the "laser" that is not a laser): a glowing bulb on top',
         grips={'grip_r': [0, 0, 0]}, muzzle=[0, 0.05, 0.175], hold='pistol')


def lifter():
    m = M(512)
    cyl(m, (0, 0, -0.10), (0, 0, 0.10), 0.018, 0.018, 8, S('alien_teal'))                 # handle
    cyl(m, (0, 0, 0.10), (0, 0, 0.16), 0.03, 0.034, 10, S('alien_white'))
    for sx in (-1, 1):
        box(m, (sx * 0.028, 0, 0.24), (0.012, 0.03, 0.16), S('alien_white'), R=rot(yaw=sx * 6))
        sphere(m, (sx * 0.036, 0, 0.32), 0.012, 8, 5, S('glow_teal'))
    box(m, (0, 0, 0.26), (0.03, 0.006, 0.10), S('glow_teal'))
    save('alien_lifter', m, note='lifts a thing and throws it: a two-pronged wand, glow between the prongs',
         grips={'grip_r': [0, 0, 0], 'grip_l': [0, 0, -0.07]}, muzzle=[0, 0, 0.33], hold='wand')


def hummer():
    m = M(512)
    grip(m, 'alien_teal', h=0.12)
    lathe(m, (0, 0.05, -0.05), Z, [(0.025, 0), (0.026, 0.06), (0.03, 0.10), (0.05, 0.15), (0.085, 0.19), (0.09, 0.20)], 14, S('alien_white'), cap0=True)
    lathe(m, (0, 0.05, 0.149), Z, [(0.0, 0.0), (0.08, 0.045)], 14, S('alien_teal'))
    for k in range(3):
        torus(m, (0, 0.05, 0.155 - k * 0.0), Z, 0.04 + k * 0.016, 0.004, 14, 4, S('glow_blue'))
    save('alien_hummer', m, note='a push of sound: a horn that knocks people over and breaks glass; rings glow blue',
         grips={'grip_r': [0, 0, 0]}, muzzle=[0, 0.05, 0.20], hold='pistol')


def shrinker():
    m = M(512)
    grip(m, 'alien_teal')
    cyl(m, (0, 0.04, -0.09), (0, 0.04, 0.22), 0.016, 0.016, 10, S('alien_white'))
    for k in range(4):
        torus(m, (0, 0.04, 0.10 + k * 0.035), Z, 0.026 - k * 0.003, 0.007, 12, 4, S('gunmetal' if k % 2 else 'alien_teal'))
    lathe(m, (0, 0.04, 0.22), Z, [(0.022, 0.0), (0.012, 0.02)], 10, S('glow_teal'), cap1=True)
    save('alien_shrinker', m, note='shrinks a car or a person to toy size: a slim tube with stacked lens rings',
         grips={'grip_r': [0, 0, 0]}, muzzle=[0, 0.04, 0.24], hold='pistol')


def goo_bomb():
    m = M(512)
    sphere(m, (0, 0, 0), 0.04, 12, 8, S('goo_green'))
    for ax in (X, Y, Z):
        torus(m, (0, 0, 0), ax, 0.043, 0.004, 14, 4, S('alien_white'))
    sphere(m, (0, 0.047, 0), 0.008, 8, 4, S('glow_green'))
    save('alien_goo_bomb', m, note='thrown: a green ball in a white cage; where it lands use alien_goo_splat', grips={'grip_r': [0, 0, 0]},
         hold='throw')


def goo_splat():
    m = M(512)
    N = 24
    c = m.vert((0, 0.012, 0), {})
    rim, mid = [], []
    for k in range(N):
        a = 2 * math.pi * k / N
        r = 1.0 * (1 + 0.16 * math.sin(3 * a + 1) + 0.09 * math.sin(7 * a) + 0.05 * math.sin(13 * a))
        mid.append(m.vert((math.sin(a) * r * 0.6, 0.010, math.cos(a) * r * 0.6), {}))
        rim.append(m.vert((math.sin(a) * r, 0.003, math.cos(a) * r), {}))
    for k in range(N):
        k1 = (k + 1) % N
        m.tri([c, mid[k], mid[k1]], [uvb(S('goo_green'), 0.5, 0.5)] * 3)
        m.quad([mid[k], rim[k], rim[k1], mid[k1]], [uvb(S('goo_green'), 0.2, 0.2)] * 4)
    for k in range(10):                                             # a few blobs
        a = 2 * math.pi * k / 10 + 0.3
        r = 1.2 + 0.25 * math.sin(k * 2.3)
        sphere(m, (math.sin(a) * r, 0.0, math.cos(a) * r), 0.07 + 0.03 * math.sin(k), 6, 3, S('goo_green'), squash=(1, 0.35, 1))
    save('alien_goo_splat', m, mat='goo', note='the goo bomb on the road (2.4 m): feet and tyres stick; Goo\'s material (puddle_mat)')


# ------------------------------------------------------------------ melee props the story names
def frying_pan():
    m = M(512)
    lathe(m, (0, 0, 0.30), Y, [(0.0, 0.0), (0.12, 0.0), (0.135, 0.045), (0.128, 0.047), (0.11, 0.008), (0.0, 0.008)], 18, S('iron_dark'))
    cyl(m, (0, 0.03, 0.17), (0, 0.035, -0.03), 0.013, 0.015, 8, S('iron_dark'))
    cyl(m, (0, 0.035, 0.02), (0, 0.035, -0.07), 0.017, 0.016, 8, S('rubber'))
    save('melee_frying_pan', m, note='a cast-iron frying pan (the fuel-dock fight)', grips={'grip_r': [0, 0, 0]}, hold='one_hand_melee')


def pool_cue():
    m = M(512)
    cyl(m, (0, 0, -0.42), (0, 0, -0.05), 0.016, 0.014, 8, S('wood_dark'))
    cyl(m, (0, 0, -0.05), (0, 0, 1.00), 0.014, 0.0065, 8, S('wood_cue'), caps=False)
    cyl(m, (0, 0, 1.00), (0, 0, 1.02), 0.0065, 0.0062, 8, S('paper'))
    cyl(m, (0, 0, 1.02), (0, 0, 1.03), 0.0062, 0.006, 8, S('cue_tip_blue'))
    cyl(m, (0, 0, -0.43), (0, 0, -0.42), 0.016, 0.016, 8, S('rubber'))
    save('melee_pool_cue', m, note='a pool cue, 1.45 m (the bar fight); the kit has the pool table', grips={'grip_r': [0, 0, 0], 'grip_l': [0, 0, 0.45]},
         hold='two_hand_melee')


def wrench():
    m = M(512)
    box(m, (0, 0, 0.10), (0.012, 0.026, 0.30), S('steel'))
    lathe(m, (0, 0, 0.27), X, [(0.0, -0.006), (0.03, -0.006), (0.03, 0.006), (0.0, 0.006)], 12, S('steel'))
    box(m, (0, 0.0, 0.295), (0.013, 0.024, 0.03), S('iron_dark'))                            # the jaw gap (dark)
    lathe(m, (0, 0, -0.06), X, [(0.0, -0.006), (0.022, -0.006), (0.022, 0.006), (0.0, 0.006)], 10, S('steel'))
    save('melee_wrench', m, note='a 35 cm open-end spanner', grips={'grip_r': [0, 0, 0]}, hold='one_hand_melee')


def tyre_iron():
    m = M(512)
    cyl(m, (0, 0, -0.05), (0, 0, 0.42), 0.011, 0.011, 8, S('iron_dark'))
    cyl(m, (0, 0, 0.42), (0, 0, 0.45), 0.018, 0.018, 8, S('steel'))
    cyl(m, (0, 0, -0.05), (0, 0.06, -0.10), 0.011, 0.011, 8, S('iron_dark'))
    lathe(m, (0, 0.06, -0.10), (0, 0.4, -0.6), [(0.010, 0.0), (0.004, 0.04)], 8, S('steel'), cap1=True)
    save('melee_tyre_iron', m, note='a bent tyre iron (lug wrench and pry end)', grips={'grip_r': [0, 0, 0]}, hold='one_hand_melee')


# ------------------------------------------------------------------ the Navy's kit
def net_gun():
    m = M(512)
    grip(m, 'black_plastic', h=0.12)
    cyl(m, (0, 0.05, -0.30), (0, 0.05, 0.10), 0.03, 0.03, 10, S('navy_white'))
    lathe(m, (0, 0.05, 0.10), Z, [(0.03, 0.0), (0.06, 0.08), (0.065, 0.20), (0.06, 0.21)], 12, S('safety_orange'), cap0=False)
    lathe(m, (0, 0.05, 0.299), Z, [(0.0, 0.0), (0.058, 0.0)], 12, S('black_plastic'))
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        sphere(m, (math.cos(a) * 0.048, 0.05 + math.sin(a) * 0.048, 0.30), 0.012, 6, 4, S('steel'))
    box(m, (0, 0.02, -0.38), (0.04, 0.12, 0.16), S('black_plastic'))                          # stock
    box(m, (0, 0.0, -0.20), (0.03, 0.08, 0.04), S('black_plastic'), R=rot(pitch=-10))          # fore grip
    box(m, (0, 0.09, -0.05), (0.02, 0.02, 0.10), S('safety_yellow'))
    save('navy_net_gun', m, note='Navy net launcher: a wide orange mouth with four weights; fires navy_net', grips={'grip_r': [0, 0, 0], 'grip_l': [0, 0.0, -0.20]},
         muzzle=[0, 0.05, 0.31], hold='rifle')


def stun_rifle():
    m = M(512)
    grip(m, 'black_plastic', h=0.11)
    box(m, (0, 0.05, 0.02), (0.05, 0.07, 0.50), S('navy_white'))
    box(m, (0, 0.03, 0.30), (0.045, 0.05, 0.12), S('safety_yellow'))
    cyl(m, (0, 0.06, 0.27), (0, 0.06, 0.44), 0.014, 0.012, 8, S('gunmetal'))
    for k in range(3):
        torus(m, (0, 0.06, 0.38 + k * 0.022), Z, 0.02, 0.005, 10, 4, S('glow_blue'))
    sphere(m, (0, 0.06, 0.445), 0.011, 8, 4, S('glow_blue'))
    box(m, (0, 0.03, -0.30), (0.04, 0.11, 0.16), S('navy_white'))                            # stock
    box(m, (0, 0.10, 0.05), (0.025, 0.03, 0.12), S('black_plastic'))                         # sight
    box(m, (0, 0.0, 0.10), (0.03, 0.06, 0.05), S('black_plastic'))                           # battery
    save('navy_stun_rifle', m, note='Navy stun rifle: white and yellow, blue coil rings at the muzzle', grips={'grip_r': [0, 0, 0], 'grip_l': [0, 0.0, 0.18]},
         muzzle=[0, 0.06, 0.455], hold='rifle')


def net():
    m = M(512)
    N = 7
    pts = [[m.vert((-1.0 + 2.0 * i / (N - 1), 0.0, -1.0 + 2.0 * j / (N - 1)), {}) for j in range(N)] for i in range(N)]
    x0, y0, x1, y1 = BOX['net']
    for i in range(N - 1):
        for j in range(N - 1):
            u0, u1 = x0 + (x1 - x0) * i / (N - 1), x0 + (x1 - x0) * (i + 1) / (N - 1)
            v0, v1 = y0 + (y1 - y0) * j / (N - 1), y0 + (y1 - y0) * (j + 1) / (N - 1)
            m.quad([pts[i][j], pts[i][j + 1], pts[i + 1][j + 1], pts[i + 1][j]], [(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
    for cx, cz in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        sphere(m, (cx, 0.0, cz), 0.03, 6, 4, S('steel'))
    save('navy_net', m, mat='story_net', note='the net (2 x 2 m, a 7 x 7 grid you can bend over a person; cord cut out of the atlas)')


# ------------------------------------------------------------------ Finch, Zib
def binoculars():
    m = M(512)
    for sx in (-1, 1):
        lathe(m, (sx * 0.034, 0, -0.06), Z, [(0.018, 0.0), (0.021, 0.02), (0.021, 0.09), (0.026, 0.11), (0.026, 0.13)], 10, S('olive_drab'), cap0=True)
        lathe(m, (sx * 0.034, 0, 0.069), Z, [(0.0, 0.0), (0.024, 0.0)], 10, S('lens_glass'))
        cyl(m, (sx * 0.034, 0, -0.07), (sx * 0.034, 0, -0.06), 0.014, 0.017, 8, S('black_plastic'), caps=True)
    box(m, (0, 0.012, 0.0), (0.05, 0.012, 0.05), S('black_plastic'))
    cyl(m, (0, 0.02, -0.03), (0, 0.02, 0.03), 0.007, 0.007, 6, S('black_plastic'))
    save('finch_binoculars', m, note="Finch's binoculars (he never lowers them): hold at the face, front +Z", grips={'grip_r': [0.034, 0, 0], 'grip_l': [-0.034, 0, 0]},
         hold='two_hand_face')


def telescope():
    m = M(512)
    for k in range(3):                                                # tripod
        a = 2 * math.pi * k / 3
        cyl(m, (0, 1.05, 0), (math.sin(a) * 0.45, 0.0, math.cos(a) * 0.45), 0.014, 0.012, 6, S('gunmetal'))
    cyl(m, (0, 1.02, 0), (0, 1.12, 0), 0.03, 0.03, 8, S('black_plastic'))
    R = rot(pitch=-24)
    def T(p):
        return (R[0][0] * p[0] + R[0][1] * p[1] + R[0][2] * p[2], 1.18 + R[1][0] * p[0] + R[1][1] * p[1] + R[1][2] * p[2], R[2][0] * p[0] + R[2][1] * p[1] + R[2][2] * p[2])
    lathe(m, T((0, 0, -0.45)), (R[0][2], R[1][2], R[2][2]), [(0.03, 0.0), (0.045, 0.06), (0.045, 0.80), (0.055, 0.82), (0.055, 0.95)], 12, S('brass'), cap0=True)
    lathe(m, T((0, 0, 0.499)), (R[0][2], R[1][2], R[2][2]), [(0.0, 0.0), (0.05, 0.0)], 12, S('lens_glass'))
    cyl(m, T((0, 0.05, -0.1)), T((0, 0.05, 0.12)), 0.012, 0.012, 6, S('black_plastic'))
    save('finch_telescope', m, note="Finch's brass telescope on a tripod (the van at the Crest Lookout); stands on its feet at y = 0")


def notebook():
    m = M(512)
    box(m, (0, 0.004, 0), (0.105, 0.008, 0.15), S('notebook_pages'), faces_uv={'+y': BOX['notebook_cover'], '-y': S('alien_teal')})
    box(m, (-0.054, 0.004, 0), (0.006, 0.010, 0.152), S('alien_teal'))
    cyl(m, (0.03, 0.012, -0.08), (0.03, 0.012, 0.08), 0.004, 0.004, 6, S('glow_teal'))
    save('zib_notebook', m, note="Zib's notebook (everything Zib writes down, slightly wrong) and its glowing pen", grips={'grip_r': [0, 0, 0]}, hold='book')


# ------------------------------------------------------------------ feathers (six kinds; collectibles)
def feathers():
    for k, kind in enumerate(('gull', 'pigeon', 'crow', 'pelican', 'hummingbird', 'green')):
        m = M(512)
        L = 0.18 if kind != 'hummingbird' else 0.065
        Wd = 0.016 if kind != 'hummingbird' else 0.007
        x0, y0, x1, y1 = BOX['feather_%d' % k]
        pts, uvs = [], []
        for t, wfac in ((0.0, 0.0), (0.12, 0.85), (0.4, 1.0), (0.75, 0.75), (0.92, 0.25), (1.0, 0.0)):
            pts.append((0.0, 0.0, -L / 2 + L * (1 - t)))
        # a vane: outline points on both sides, bent a little
        side = []
        for t, wfac in ((0.03, 0.35), (0.12, 0.8), (0.35, 1.0), (0.65, 0.85), (0.86, 0.4)):
            side.append((t, wfac))
        tip = m.vert((0, 0.004, L / 2), {}); end = m.vert((0, 0.0, -L / 2), {})
        U = lambda sx, t: (x0 + (x1 - x0) * (0.5 + sx * 0.5), y0 + (y1 - y0) * t)
        Lv = [m.vert((Wd * wf, 0.006 * math.sin(math.pi * t), L / 2 - L * t), {}) for t, wf in side]
        Rv = [m.vert((-Wd * wf * 0.8, 0.006 * math.sin(math.pi * t), L / 2 - L * t), {}) for t, wf in side]
        mid = [m.vert((0, 0.007 * math.sin(math.pi * t), L / 2 - L * t), {}) for t, wf in side]
        chain_l = [tip] + Lv + [end]; chain_m = [tip] + mid + [end]; chain_r = [tip] + Rv + [end]
        tv = [0.0] + [t for t, _ in side] + [1.0]
        for i in range(len(chain_m) - 1):
            for ch, sx in ((chain_l, 1), (chain_r, -1)):
                a, b, c_, d = chain_m[i], chain_m[i + 1], ch[i + 1], ch[i]
                if a == d:
                    m.tri([a, b, c_], [U(0, tv[i]), U(0, tv[i + 1]), U(sx * 0.9, tv[i + 1])])
                elif b == c_:
                    m.tri([a, b, d], [U(0, tv[i]), U(0, tv[i + 1]), U(sx * 0.9, tv[i])])
                else:
                    m.quad([a, b, c_, d], [U(0, tv[i]), U(0, tv[i + 1]), U(sx * 0.9, tv[i + 1]), U(sx * 0.9, tv[i])])
        save('feather_' + kind, m, note='a collectible feather (%s)%s; lies flat, y up' % (kind, ': glows' if kind == 'green' else ''))


# ------------------------------------------------------------------ cutscene smalls
def tape_recorder():
    m = M(512)
    box(m, (0, 0.03, 0), (0.24, 0.06, 0.15), S('black_plastic'), faces_uv={'+y': BOX['cassette']})
    for k in range(4):
        box(m, (-0.06 + k * 0.04, 0.066, -0.06), (0.03, 0.012, 0.02), S('chrome' if k else 'rubber_red'))
    box(m, (0.08, 0.066, 0.05), (0.05, 0.004, 0.035), S('steel'))
    save('prop_tape_recorder', m, note='the tape recorder in the locked attic (your own voice at night)')


def stamp():
    m = M(512)
    lathe(m, (0, 0, 0), Y, [(0.0, 0.0), (0.03, 0.0), (0.03, 0.012), (0.024, 0.016), (0.008, 0.03), (0.008, 0.075), (0.016, 0.085), (0.018, 0.10), (0.0, 0.11)], 10, S('wood_dark'))
    box(m, (0, 0.004, 0), (0.05, 0.008, 0.05), S('stamp_ink'))
    save('prop_stamp', m, note='a rubber stamp (the release paper gets three)', grips={'grip_r': [0, 0.08, 0]}, hold='small')


def clipboard():
    m = M(512)
    box(m, (0, 0.003, 0), (0.23, 0.006, 0.32), S('clipboard_board'))
    box(m, (0, 0.0075, -0.01), (0.21, 0.003, 0.28), S('paper'), faces_uv={'+y': BOX['form']})
    box(m, (0, 0.012, 0.135), (0.09, 0.012, 0.035), S('chrome'))
    save('prop_clipboard', m, note="the host's forms on a clipboard (the attic studio); Vince's contract uses the same")


def badge():
    m = M(512)
    box(m, (0, 0, 0), (0.054, 0.086, 0.002), S('paper'), faces_uv={'+z': BOX['badge']})
    for sx in (-1, 1):                                    # the lanyard: two 1.5 cm straps up to the neck
        plate(m, [(sx * 0.004, 0.043, 0.0), (sx * 0.019, 0.043, 0.0), (sx * 0.075, 0.40, -0.04), (sx * 0.06, 0.40, -0.04)], S('lanyard_blue'))
    save('prop_badge', m, note='the release badge on a lanyard (worn; Goo steals it in 2.1)')


# ------------------------------------------------------------------ the sky wall (the edge of the world, OPEN_WORLD 10)
def sky_wall():
    """A section of the painted wall at the edge: 40 m wide, 3 m under the water to 22 m up, curved (part of a 600 m
    circle). Its paint is the sky_wall shader (no texture); the ladder, the landing and the door with its wheel and
    sign are on the props atlas (a second material on the same glb)."""
    wm = M(512)
    Rr, W = 600.0, 40.0
    cols = 16
    rows_y = [-3.0, -0.3, 0.6, 3.0, 8.0, 14.0, 22.0]
    grid = []
    for y in rows_y:
        row = []
        for i in range(cols + 1):
            a = (i / cols - 0.5) * W / Rr
            row.append(wm.vert((math.sin(a) * Rr, y, -(Rr - math.cos(a) * Rr)), {}))      # curves round the island (toward -Z)
        grid.append(row)
    for k in range(len(rows_y) - 1):
        for i in range(cols):
            u0, u1 = i / cols, (i + 1) / cols
            v0, v1 = (rows_y[k] + 3) / 25, (rows_y[k + 1] + 3) / 25
            wm.quad([grid[k][i], grid[k + 1][i], grid[k + 1][i + 1], grid[k][i + 1]],
                    [(u0 * 512, 512 - v0 * 512), (u0 * 512, 512 - v1 * 512), (u1 * 512, 512 - v1 * 512), (u1 * 512, 512 - v0 * 512)])
    wall = object_from('sky_wall', wm, None, 'sky_wall', smooth=True)
    # the ladder (from 1.5 m under the water to the landing at 2.6 m), the landing, the door 0.1 m in front of the wall
    pm = M(512)
    zf = -0.12                                                       # the wall's face is z = 0 here (the middle)
    for sx in (-0.22, 0.22):
        cyl(pm, (sx, -1.5, zf - 0.16), (sx, 3.6, zf - 0.16), 0.022, 0.022, 6, S('ladder_steel'))
        for y in (0.0, 2.0):
            box(pm, (sx, y, zf - 0.08), (0.03, 0.03, 0.16), S('rust'))
    for k in range(13):
        y = -1.2 + k * 0.3
        cyl(pm, (-0.22, y, zf - 0.16), (0.22, y, zf - 0.16), 0.014, 0.014, 6, S('ladder_steel'), caps=False)
    box(pm, (0.95, 2.55, zf - 0.55), (2.1, 0.08, 1.1), S('door_grey'))                     # the landing beside the ladder's top
    for x in (0.0, 1.95):
        cyl(pm, (x, 2.59, zf - 1.08), (x, 3.6, zf - 1.08), 0.02, 0.02, 6, S('ladder_steel'))
    cyl(pm, (0.0, 3.6, zf - 1.08), (1.95, 3.6, zf - 1.08), 0.02, 0.02, 6, S('ladder_steel'))
    box(pm, (1.25, 3.66, zf - 0.03), (1.15, 2.22, 0.08), S('door_grey'))                   # frame
    box(pm, (1.25, 3.62, zf - 0.08), (0.95, 2.05, 0.06), S('door_grey'))                   # the door
    torus(pm, (1.25, 3.62, zf - 0.16), Z, 0.20, 0.022, 16, 6, S('rust'))                   # the wheel
    for a in (0, 60, 120):
        box(pm, (1.25, 3.62, zf - 0.16), (0.40, 0.025, 0.025), S('rust'), R=rot(roll=a))
    box(pm, (1.25, 5.05, zf - 0.03), (0.95, 0.62, 0.04), S('door_grey'), faces_uv={'-z': BOX['sign']})
    parts = object_from('sky_wall_parts', pm, None, 'story_props', smooth=False)
    bpy.ops.object.select_all(action='DESELECT')
    wall.select_set(True); parts.select_set(True)
    bpy.context.view_layer.objects.active = wall
    bpy.ops.object.join()
    export_glb(os.path.join(OUT, 'sky_wall.glb'), [wall], False)
    MANIFEST['sky_wall'] = {'file': 'sky_wall.glb', 'tris': tri_count(wall), 'size_m': [40, 25, 1.2],
                            'note': 'the painted horizon at the edge (40 m section, curved), a ladder, a landing and the CREW door with its wheel; '
                                    'two materials: sky_wall (shader paint) and story_props. The water line is y = 0; the face is z = 0 at the middle; '
                                    'the visitor comes from -Z.'}
    print('TRIS sky_wall', tri_count(wall))


# ------------------------------------------------------------------ the bars (ROMANCE.md: darts, karaoke); the kit has the dartboard
def dart():
    m = M(512)
    cyl(m, (0, 0, 0.0), (0, 0, 0.032), 0.0035, 0.0012, 6, S('steel'), caps=False)          # point, +Z
    lathe(m, (0, 0, -0.045), Z, [(0.0, 0.0), (0.004, 0.003), (0.0055, 0.02), (0.006, 0.035), (0.0045, 0.045)], 8, S('brass'))
    cyl(m, (0, 0, -0.075), (0, 0, -0.045), 0.0025, 0.0028, 6, S('black_plastic'), caps=False)
    for a in (0, 90):
        box(m, (0, 0, -0.088), (0.034, 0.0006, 0.032), S('rubber_red'), R=rot(roll=a))    # flights, a cross
    save('bar_dart', m, note='a dart for the kit dartboard (Crown & Anchor, Alley Cat: ROMANCE.md darts); point +Z; set of three = 3 instances',
         grips={'grip_r': [0, 0, -0.02]}, muzzle=[0, 0, 0.032], hold='throw')


def karaoke_mic():
    m = M(512)
    lathe(m, (0, 0, -0.17), Z, [(0.0, 0.0), (0.011, 0.002), (0.013, 0.02), (0.016, 0.13), (0.020, 0.15), (0.024, 0.16)], 10, S('black_plastic'), cap0=True)
    sphere(m, (0, 0, 0.0), 0.027, 10, 6, S('chrome'), squash=(1, 1, 1.05))
    torus(m, (0, 0, -0.012), Z, 0.025, 0.003, 10, 4, S('gunmetal'))
    cyl(m, (0, 0, -0.185), (0, -0.02, -0.30), 0.004, 0.004, 5, S('rubber'), caps=False)   # a stub of cable
    save('bar_karaoke_mic', m, note='a karaoke microphone (Crown & Anchor KARAOKE night: ROMANCE.md); head +Z; mx/Singing',
         grips={'grip_r': [0, 0, -0.09]}, muzzle=[0, 0, 0.027], hold='mic')


# props the story no longer uses (Yasin 30 Nov: "only use the weapons existing in the game"): kept as world props
NOT_IN_STORY = ['alien_stopper', 'alien_puddler', 'alien_lifter', 'alien_hummer', 'alien_shrinker', 'alien_goo_bomb', 'alien_goo_splat',
                'navy_net_gun', 'navy_stun_rifle', 'navy_net', 'melee_frying_pan', 'melee_wrench', 'melee_tyre_iron']
ALL = (stopper, puddler, lifter, hummer, shrinker, goo_bomb, goo_splat, frying_pan, pool_cue, wrench, tyre_iron, net_gun,
       stun_rifle, net, binoculars, telescope, notebook, feathers, tape_recorder, stamp, clipboard, badge, sky_wall, dart, karaoke_mic)
ONLY = [a[7:].split(',') for a in sys.argv if a.startswith('--only=')]
mpath = os.path.join(OUT, 'manifest_story_props.json')
if ONLY:                       # build just these functions, keep the rest of the manifest
    old = json.load(open(mpath))
    for fn in ALL:
        if fn.__name__ in ONLY[0]:
            fn()
    old.update(MANIFEST); MANIFEST = old
else:
    for fn in ALL:
        fn()
for k in NOT_IN_STORY:
    if k in MANIFEST:
        MANIFEST[k]['story_use'] = 'not used by the story; kept as world props'
if 'melee_pool_cue' in MANIFEST:
    MANIFEST['melee_pool_cue']['story_use'] = 'billiards cue (Crown & Anchor, Alley Cat, English Club pool tables); not a weapon'
json.dump(MANIFEST, open(mpath, 'w'), indent=1)
print('PROPS', len(MANIFEST))
