"""Indoor props, second version (Yasin, 1 Dec 2026: "overhaul all of them ... many look low quality"; Blender by hand,
indoor first, replaced in place, same budgets). Runs inside Blender 4.5.

Each prop is modelled by hand in its own builder (shared.py ...) with this library: bevelled boxes, lathed and swept
shapes, profiles. It replaces the old generator (tools/indoor/builders: boxes with flat panels). Same page I atlas, same
triangle caps, same footprint and origin as the old prop, so the rooms that place it need no change.

Frame while modelling: Blender, Z up, the prop's front towards -Y, origin at the footprint centre on the floor.
Written out as glTF: Y up, front +Z (x, z, -y), as the old files.

Materials are keys on page I (assets/coronado_kit/atlases/props_atlas.json):
  trims  'ti_wood' 'ti_laminate' 'ti_metal' 'ti_paint' 'ti_fabric' 'ti_glass' 'ti_plastic' 'ti_brass'
         (128 px tiles, 0.875 m each: texture continuous across a panel, an island scaled down only past one tile)
  swatches (32 px, 0.25 m): 'oak' 'walnut' 'lam' 'steel' 'chrome' 'alum' 'i_brass' 'paint_cream' 'i_paint_black'
         'i_paint_navy' 'i_fabric' 'glass' 'plastic' 'i_plastic_black' 'rubber' 'ceramic' 'leaf' 'soil' 'badge'
         'screen' 'label' 'keypad' 'goods' 'menu' 'mirror'
  goods strips (whole face fitted to a window of the strip): 'goods_pack' 'goods_bottles' 'goods_books'
  'px:x0,y0,x1,y1' any pixel rectangle of the page, the face fitted to it
Vertex colour (COLOR_0, multiplied into the colour by the importer): ambient occlusion from the prop itself and the floor
(and a wall behind, for wall pieces)."""
import bpy, bmesh, math, json, os, struct, random
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

KIT = os.environ.get('KIT', os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
ATL = json.load(open(os.path.join(KIT, 'atlases', 'props_atlas.json')))
REG = {k.rsplit('.', 1)[0]: v for k, v in ATL['regions'].items() if isinstance(v, dict) and v.get('page') == 'i' and k.endswith('.clean')}
PAGE = 1024
GOODS = {'goods_pack': (0, 160, 1024, 192), 'goods_bottles': (0, 192, 1024, 224), 'goods_books': (0, 224, 1024, 256)}
GOODS_PPM = 107.0   # (a goods strip is 32 px tall for about 0.30 m of shelf: about 107 px a metre)


def rect_px(key):
    """the key's rectangle on the page, pixels (x0, y0, x1, y1), and the metres one tile of it spans (None: fitted)"""
    if key.startswith('px:'):
        x0, y0, x1, y1 = (float(t) for t in key[3:].split(','))
        return (x0, y0, x1, y1), None
    if key in GOODS:
        return GOODS[key], None
    r = REG[key]
    x, y, w, h = r['px']
    if key.startswith('ti_'):   # (the tile's inner 112 px: 8 px wrap pad round it)
        return (x + 8, y + 8, x + w - 8, y + h - 8), r['m'][0]
    return (x + 3, y + 3, x + w - 3, y + h - 3), r['m'][0]   # (a swatch: 3 px in from its edges, no bleed at mips)


class P:
    """one prop being modelled: a bmesh with per-face material keys"""
    def __init__(self, name, seed=1):
        self.name = name
        self.bm = bmesh.new()
        self.key = self.bm.faces.layers.int.new('key')
        self.keys = []
        self.rnd = random.Random(seed)
        self.col = []          # collision boxes (lo, hi), Blender frame

    def _k(self, key):
        if key not in self.keys:
            self.keys.append(key)
        return self.keys.index(key)

    def _tag(self, faces, key):
        k = self._k(key)
        for f in faces:
            f[self.key] = k
        return faces

    # ------------------------------------------------------------------ primitives
    def box(self, lo, hi, key, bevel=0.0, seg=1, keys=None):
        """axis box from lo to hi; bevel: its edges chamfered (m); keys: {'+z': key, '-y': key ...} per side"""
        lo, hi = Vector(lo), Vector(hi)
        res = bmesh.ops.create_cube(self.bm, size=1.0)
        vs = res['verts']
        for v in vs:
            v.co = Vector(((lo.x + hi.x) / 2 + v.co.x * (hi.x - lo.x), (lo.y + hi.y) / 2 + v.co.y * (hi.y - lo.y), (lo.z + hi.z) / 2 + v.co.z * (hi.z - lo.z)))
        faces = list({f for v in vs for f in v.link_faces})
        self._tag(faces, key)
        if keys:
            for f in faces:
                n = f.normal
                ax = max(range(3), key=lambda i: abs(n[i]))
                nm = ('+' if n[ax] > 0 else '-') + 'xyz'[ax]
                if nm in keys:
                    f[self.key] = self._k(keys[nm])
        if bevel > 0:
            edges = list({e for f in faces for e in f.edges})
            r = bmesh.ops.bevel(self.bm, geom=edges, offset=min(bevel, 0.45 * min(hi - lo)), segments=seg, affect='EDGES', profile=0.5)
            for f in r['faces']:
                f[self.key] = self._k(key)
        return faces

    def lathe(self, prof, key, seg=12, at=(0, 0, 0), cap_top=True, cap_bot=True, keys=None, angle=2 * math.pi, rot=0.0):
        """a turned shape: prof = [(radius, z), ...] bottom to top, about the vertical axis through at"""
        at = Vector(at)
        rings = []
        full = abs(angle - 2 * math.pi) < 1e-6
        n = seg if full else seg + 1
        for r, z in prof:
            ring = []
            for i in range(n):
                a = rot + angle * i / seg
                ring.append(self.bm.verts.new(at + Vector((r * math.cos(a), r * math.sin(a), z))))
            rings.append(ring)
        faces = []
        for j in range(len(rings) - 1):
            for i in range(seg):
                a, b = rings[j][i], rings[j][(i + 1) % n]
                c, d = rings[j + 1][(i + 1) % n], rings[j + 1][i]
                if (a.co - b.co).length < 1e-7 and (c.co - d.co).length < 1e-7:
                    continue
                try:
                    if (a.co - b.co).length < 1e-7:
                        f = self.bm.faces.new((a, c, d))
                    elif (c.co - d.co).length < 1e-7:
                        f = self.bm.faces.new((a, b, c))
                    else:
                        f = self.bm.faces.new((a, b, c, d))
                    faces.append(f)
                    if keys and j in keys:
                        f[self.key] = self._k(keys[j])
                        continue
                    f[self.key] = self._k(key)
                except ValueError:
                    pass
        if full and cap_bot and prof[0][0] > 1e-6:
            f = self.bm.faces.new(list(reversed(rings[0])))
            f[self.key] = self._k(keys.get('bot', key) if keys else key); faces.append(f)
        if full and cap_top and prof[-1][0] > 1e-6:
            f = self.bm.faces.new(rings[-1])
            f[self.key] = self._k(keys.get('top', key) if keys else key); faces.append(f)
        return faces

    def cyl(self, a, b, r, key, seg=8, caps=True):
        """a round bar from a to b (any direction)"""
        a, b = Vector(a), Vector(b)
        d = b - a
        L = d.length
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        vs0, vs1 = [], []
        for i in range(seg):
            t = 2 * math.pi * i / seg
            o = q @ Vector((r * math.cos(t), r * math.sin(t), 0))
            vs0.append(self.bm.verts.new(a + o)); vs1.append(self.bm.verts.new(b + o))
        faces = []
        for i in range(seg):
            j = (i + 1) % seg
            faces.append(self.bm.faces.new((vs0[i], vs0[j], vs1[j], vs1[i])))
        if caps:
            faces.append(self.bm.faces.new(list(reversed(vs0))))
            faces.append(self.bm.faces.new(vs1))
        return self._tag(faces, key)

    def tube(self, pts, r, key, seg=6, closed=False, caps=True):
        """a round bar along a path of points (frame tubes, rails, handles), mitred at the corners"""
        pts = [Vector(p) for p in pts]
        n = len(pts)
        rings = []
        for i in range(n):
            if closed:
                t = (pts[(i + 1) % n] - pts[i]).normalized() + (pts[i] - pts[i - 1]).normalized()
            else:
                t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
            t.normalize()
            up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            u = t.cross(up).normalized(); w = t.cross(u).normalized()
            k = 1.0
            if 0 < i < n - 1 or closed:   # (mitre: the ring a little larger at a bend)
                a = (pts[(i + 1) % n] - pts[i]).normalized(); b = (pts[i] - pts[i - 1]).normalized()
                k = 1.0 / max(math.cos(a.angle(b) / 2), 0.5)
            rings.append([self.bm.verts.new(pts[i] + (u * math.cos(2 * math.pi * s / seg) + w * math.sin(2 * math.pi * s / seg)) * r * (k if True else 1)) for s in range(seg)])
        faces = []
        m = n if closed else n - 1
        for i in range(m):
            A, Bv = rings[i], rings[(i + 1) % n]
            for s in range(seg):
                faces.append(self.bm.faces.new((A[s], A[(s + 1) % seg], Bv[(s + 1) % seg], Bv[s])))
        if caps and not closed:
            faces.append(self.bm.faces.new(list(reversed(rings[0]))))
            faces.append(self.bm.faces.new(rings[-1]))
        return self._tag(faces, key)

    def slab(self, poly, y0, y1, key, keys=None, bevel=0.0):
        """a flat shape: poly = [(x, z), ...] (counter-clockwise seen from the front, -y) extruded from y0 to y1"""
        f0 = [self.bm.verts.new((x, y0, z)) for x, z in poly]
        f1 = [self.bm.verts.new((x, y1, z)) for x, z in poly]
        faces = [self.bm.faces.new(f0), self.bm.faces.new(list(reversed(f1)))]
        n = len(poly)
        for i in range(n):
            j = (i + 1) % n
            faces.append(self.bm.faces.new((f0[j], f0[i], f1[i], f1[j])))
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        self._tag(faces, key)
        if keys:
            faces[0][self.key] = self._k(keys.get('front', key)); faces[1][self.key] = self._k(keys.get('back', key))
        if bevel > 0:
            r = bmesh.ops.bevel(self.bm, geom=list({e for f in faces for e in f.edges}), offset=bevel, segments=1, affect='EDGES')
            self._tag(r['faces'], key)
        return faces

    def quad(self, a, b, c, d, key):
        vs = [self.bm.verts.new(Vector(p)) for p in (a, b, c, d)]
        return self._tag([self.bm.faces.new(vs)], key)

    def collide(self, lo, hi):
        self.col.append((Vector(lo), Vector(hi)))

    # ------------------------------------------------------------------ finishing
    def tris(self):
        return sum(len(f.verts) - 2 for f in self.bm.faces)

    def finish(self, smooth_deg=35.0, ao=True, wall=False, ao_rays=40):
        """triangulate, UVs by key, smoothing, vertex AO; returns the Blender object"""
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        uvl = bm.loops.layers.uv.new('UVMap')
        self._uv(bm, uvl)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(smooth_deg))
        if ao:
            self._ao(ob, wall, ao_rays)
        return ob

    def _uv(self, bm, uvl):
        """per key: trims and swatches tile in metres (one projection per island of faces facing the same way),
        fitted keys (goods, px:) take the whole rectangle"""
        groups = {}
        for f in bm.faces:
            n = f.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            groups.setdefault((f[self.key], ax, n[ax] > 0), []).append(f)
        for (ki, ax, pos), fs in groups.items():
            key = self.keys[ki]
            (x0, y0, x1, y1), tile = rect_px(key)
            # the projection: on the plane across the dominant axis, u along the other horizontal one, v up
            ua, va = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[ax]
            # islands: faces of this group joined by edges
            todo = set(fs)
            while todo:
                f0 = todo.pop(); isl = [f0]; st = [f0]
                while st:
                    f = st.pop()
                    for e in f.edges:
                        for g in e.link_faces:
                            if g in todo:
                                todo.discard(g); isl.append(g); st.append(g)
                pts = [(l.vert.co[ua], l.vert.co[va]) for f in isl for l in f.loops]
                umin = min(p[0] for p in pts); vmin = min(p[1] for p in pts)
                umax = max(p[0] for p in pts); vmax = max(p[1] for p in pts)
                if tile is None:      # fitted: the island fills the rectangle (goods: a window of the strip in scale)
                    if key in GOODS:
                        L = (umax - umin) * GOODS_PPM
                        w = min(L, x1 - x0); off = self.rnd.uniform(0, max(0.0, (x1 - x0) - w))
                        fu = lambda u: x0 + off + (u - umin) / max(umax - umin, 1e-6) * w
                    else:
                        fu = lambda u: x0 + (u - umin) / max(umax - umin, 1e-6) * (x1 - x0)
                    fv = lambda v: y1 - (v - vmin) / max(vmax - vmin, 1e-6) * (y1 - y0)
                else:
                    s = min(1.0, tile / max(umax - umin, vmax - vmin, 1e-6))   # (past one tile: scaled down)
                    pw = (x1 - x0) / tile
                    ou = self.rnd.uniform(0, max(0.0, tile - (umax - umin) * s)); ov = self.rnd.uniform(0, max(0.0, tile - (vmax - vmin) * s))
                    fu = lambda u: x0 + (ou + (u - umin) * s) * pw
                    fv = lambda v: y1 - (ov + (v - vmin) * s) * pw
                flip = (ax == 1 and pos) or (ax == 0 and not pos)   # (seen from outside: u runs left to right)
                for f in isl:
                    for l in f.loops:
                        u, v = l.vert.co[ua], l.vert.co[va]
                        if flip:
                            u = umax - (u - umin)
                        l[uvl].uv = (fu(u) / PAGE, 1.0 - fv(v) / PAGE)

    def _ao(self, ob, wall, rays):
        me = ob.data
        bm = bmesh.new(); bm.from_mesh(me)
        # the floor (and a wall behind) as occluders
        g = bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6.0)
        for v in g['verts']:
            v.co.z = -0.001
        if wall:
            ymax = max(v.co.y for v in bm.verts)
            w = bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6.0)
            for v in w['verts']:
                v.co = Vector((v.co.x, ymax + 0.002, v.co.y + 3.0))
        tree = BVHTree.FromBMesh(bm)
        bm.free()
        rng = random.Random(7)
        dirs = []
        for i in range(rays):   # (cosine-weighted hemisphere)
            u, v = rng.random(), rng.random()
            r = math.sqrt(u); t = 2 * math.pi * v
            dirs.append(Vector((r * math.cos(t), r * math.sin(t), math.sqrt(1 - u))))
        cache = {}
        col = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        me.calc_loop_triangles()
        cn = me.corner_normals
        for li, l in enumerate(me.loops):
            p = me.vertices[l.vertex_index].co
            n = Vector(cn[li].vector)
            k = (tuple(round(c, 4) for c in p), tuple(round(c, 2) for c in n))
            if k not in cache:
                q = n.to_track_quat('Z', 'Y')
                hit = 0
                for d in dirs:
                    dw = q @ d
                    loc, *_ = tree.ray_cast(p + n * 0.002, dw, 0.6)
                    if loc is not None:
                        hit += 1
                occ = hit / len(dirs)
                cache[k] = 1.0 - 0.75 * occ
            a = cache[k]
            col.data[li].color = (a, a, a, 1.0)

    def col_mesh(self):
        """the collision mesh: its boxes, position only"""
        bm = bmesh.new()
        for lo, hi in self.col:
            r = bmesh.ops.create_cube(bm, size=1.0)
            for v in r['verts']:
                v.co = Vector(((lo.x + hi.x) / 2 + v.co.x * (hi.x - lo.x), (lo.y + hi.y) / 2 + v.co.y * (hi.y - lo.y), (lo.z + hi.z) / 2 + v.co.z * (hi.z - lo.z)))
        bmesh.ops.triangulate(bm, faces=bm.faces)
        me = bpy.data.meshes.new(self.name + '_col'); bm.to_mesh(me); bm.free()
        return me


# ---------------------------------------------------------------------- the glb (as the old files: one mesh, one material)
MAT_TEMPLATE = None


def _template():
    """the old files' material, textures, samplers and images (page I), copied as they are"""
    global MAT_TEMPLATE
    if MAT_TEMPLATE is None:
        f = os.path.join(KIT, 'props', 'indoor', 'shared', 'prop_shop_counter_clean_near.glb')
        b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n])
        MAT_TEMPLATE = {k: j[k] for k in ('materials', 'textures', 'samplers', 'images') if k in j}
    return MAT_TEMPLATE


def _b2g(v):
    return (v[0], v[2], -v[1])


def write_glb(path, P_, N_=None, T_=None, UV_=None, C_=None, I_=None, material=True, name='mesh'):
    bufs = []; acc = []; views = []
    def add(arr, comp, typ, target=None, minmax=False):
        a = np.ascontiguousarray(arr)
        off = sum(len(x) for x in bufs)
        pad = (-off) % 4
        if pad:
            bufs.append(b'\0' * pad); off += pad
        raw = a.tobytes(); bufs.append(raw)
        v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)}
        if target:
            v['target'] = target
        views.append(v)
        d = {'bufferView': len(views) - 1, 'componentType': comp, 'count': int(len(a)), 'type': typ}
        if minmax:
            d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        acc.append(d)
        return len(acc) - 1
    attrs = {'POSITION': add(P_.astype(np.float32), 5126, 'VEC3', 34962, True)}
    if N_ is not None:
        attrs['NORMAL'] = add(N_.astype(np.float32), 5126, 'VEC3', 34962)
    if UV_ is not None:
        attrs['TEXCOORD_0'] = add(UV_.astype(np.float32), 5126, 'VEC2', 34962)
    if T_ is not None:
        attrs['TANGENT'] = add(T_.astype(np.float32), 5126, 'VEC4', 34962)
    if C_ is not None:
        attrs['COLOR_0'] = add(C_.astype(np.float32), 5126, 'VEC4', 34962)
    idx = add(I_.astype(np.uint32 if len(P_) > 65535 else np.uint16), 5125 if len(P_) > 65535 else 5123, 'SCALAR', 34963)
    prim = {'attributes': attrs, 'indices': idx, 'mode': 4}
    j = {'asset': {'version': '2.0', 'generator': 'coronado indoor_v2'}, 'scene': 0, 'scenes': [{'nodes': [0]}],
         'nodes': [{'mesh': 0, 'name': name}], 'meshes': [{'name': name, 'primitives': [prim]}],
         'accessors': acc, 'bufferViews': views}
    if material:
        j.update(json.loads(json.dumps(_template())))
        prim['material'] = 0
    blob = b''.join(bufs); blob += b'\0' * ((-len(blob)) % 4)
    j['buffers'] = [{'byteLength': len(blob)}]
    js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * ((-len(js)) % 4)
    out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(blob), b'BIN\0') + blob
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(out)


def export_near(ob, path):
    me = ob.data
    me.calc_tangents(uvmap='UVMap')
    uv = me.uv_layers['UVMap'].data
    col = me.color_attributes['Col'].data if 'Col' in me.color_attributes else None
    cn = me.corner_normals
    verts = {}; Pl, Nl, Tl, Ul, Cl, Il = [], [], [], [], [], []
    for t in me.loop_triangles:
        tri = []
        for li in (t.loops[0], t.loops[1], t.loops[2]):
            l = me.loops[li]
            p = _b2g(me.vertices[l.vertex_index].co); n = _b2g(cn[li].vector); tg = _b2g(l.tangent)
            u = (uv[li].uv.x, 1.0 - uv[li].uv.y)
            c = tuple(col[li].color) if col else (1, 1, 1, 1)
            k = (tuple(round(x, 5) for x in p), tuple(round(x, 3) for x in n), tuple(round(x, 5) for x in u), round(c[0], 3))
            if k not in verts:
                verts[k] = len(Pl)
                Pl.append(p); Nl.append(n); Tl.append((*tg, l.bitangent_sign)); Ul.append(u); Cl.append(c)
            tri.append(verts[k])
        Il.extend(tri)
    write_glb(path, np.array(Pl), np.array(Nl), np.array(Tl), np.array(Ul), np.array(Cl), np.array(Il), True, ob.name)
    return len(Il) // 3


def export_col(me, path):
    me.calc_loop_triangles()
    Pl = [_b2g(v.co) for v in me.vertices]
    Il = [i for t in me.loop_triangles for i in t.vertices]
    write_glb(path, np.array(Pl), None, None, None, None, np.array(Il), False, 'col')
