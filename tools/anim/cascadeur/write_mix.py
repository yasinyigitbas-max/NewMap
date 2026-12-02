# Walk, run, walk, stop: the mix of the two approved clips written into the scene's rig, in Cascadeur (Yasin, 2 Dec
# 2026: "Write mix into scene"; the crossfade he preferred, now made in Cascadeur, with a run-to-walk before the stop:
# "we need a run to walk added to its end before stopping"). Reads OUT/anim/ctl_<clip>.json (dump_controls.py, every
# frame of each clip's controls as Cascadeur held them) and keys every frame of the take on the rig's controls only
# (points and boxes, as stand_ahead.py: never the joints or the mesh).
#   send.sh write_mix.py "walk:44:74,run:45:65:76:101,walk:28:60,25,28,0.55"
# = the walk as it is to 44; its stride 44-74 (left foot under him at both ends) and the run's 45-65 played together over
# 25 frames, the mix sliding walk to run; the run as it is 66-76; its stride 76-101 (right foot) and the walk's 28-60
# together over 28 frames, the mix sliding run to walk and done by 0.55 of the stride (done over the whole stride, the
# run's left foot, already lifting, dragged the walk's planted one 21 cm: measured on the same mix made in Godot); the
# walk as it is 61 to its stop. Both strides of a mix are played by one stride fraction whose rate eases from the first
# clip's own to the second's (no speed jump at either seam). A control's place is mixed relative to the hips (the hips'
# height and sideways place mixed, their forward travel the mix of the two clips' travel frame by frame), its turn by
# slerp. Writes OUT/anim/write_mix.json: the frames written, the part each frame comes from, a check read back.
import json, math, traceback
OUT = r"__ROOT__\OUT\anim"
P = "__ARG__".split(",")
HIPS = "mixamorig_Hips_MainPoint"
out = {"arg": "__ARG__"}

def clip(s):
    p = s.split(":")
    return p[0], [float(x) for x in p[1:]]

def lerp(a, b, t):
    return a + (b - a) * t

def vlerp(a, b, t):
    return [lerp(a[i], b[i], t) for i in range(len(a))]

def slerp(a, b, t):
    d = sum(a[i] * b[i] for i in range(4))
    if d < 0.0:
        b = [-x for x in b]; d = -d
    if d > 0.9995:
        r = vlerp(a, b, t)
    else:
        th = math.acos(min(1.0, d)); s = math.sin(th)
        wa = math.sin((1.0 - t) * th) / s; wb = math.sin(t * th) / s
        r = [wa * a[i] + wb * b[i] for i in range(4)]
    m = math.sqrt(sum(x * x for x in r))
    return [x / m for x in r]

try:
    an, (a0, a1) = clip(P[0])
    bn, (b0, b1, b2, b3) = clip(P[1])
    cn, (c0, c1) = clip(P[2])
    n = int(P[3]); n2 = int(P[4]); q2 = float(P[5])
    D = {}
    for nm in (an, bn, cn):
        if nm not in D:
            D[nm] = json.load(open(OUT + "\\ctl_" + nm + ".json"))["controls"]
    last = {nm: len(D[nm][HIPS]["Position"]) - 1 for nm in D}
    names = sorted(D[an].keys())

    def pos(c, name, f):
        v = D[c][name]["Position"]; f = min(max(f, 0.0), float(last[c])); i = int(math.floor(f)); j = min(i + 1, last[c])
        return vlerp(v[i], v[j], f - i)

    def rot(c, name, f):
        v = D[c][name]["Rotation"]; f = min(max(f, 0.0), float(last[c])); i = int(math.floor(f)); j = min(i + 1, last[c])
        return slerp(v[i], v[j], f - i)

    frames = []   # each: ("as", clip, source frame, z shift) or ("mix", X, tx, Y, ty, w, hips)

    def mix(X, x0, x1, Y, y0, y1, k, z, q):
        rx = 1.0 / (x1 - x0); ry = 1.0 / (y1 - y0)
        ps = [0.0]; c = 1.0
        for it in range(40):
            ps = [0.0]; p = 0.0
            for t in range(k):
                e = p * p * (3.0 - 2.0 * p)
                p += c * lerp(rx, ry, e)
                ps.append(p)
            c *= 1.0 / p
        px = x0; py = y0
        for t in range(1, k + 1):
            s = min(ps[t], 1.0); u = min(s / q, 1.0); w = u * u * (3.0 - 2.0 * u)
            tx = x0 + (x1 - x0) * s; ty = y0 + (y1 - y0) * s
            z += lerp(pos(X, HIPS, tx)[2] - pos(X, HIPS, px)[2], pos(Y, HIPS, ty)[2] - pos(Y, HIPS, py)[2], w)
            px = tx; py = ty
            hx = pos(X, HIPS, tx); hy = pos(Y, HIPS, ty)
            frames.append(("mix", X, tx, Y, ty, w, [lerp(hx[0], hy[0], w), lerp(hx[1], hy[1], w), z]))
        return z

    for sf in range(int(a0) + 1):
        frames.append(("as", an, float(sf), 0.0))
    z = mix(an, a0, a1, bn, b0, b1, n, pos(an, HIPS, a0)[2], 1.0)
    sb = z - pos(bn, HIPS, b1)[2]
    for sf in range(int(b1) + 1, int(b2) + 1):
        frames.append(("as", bn, float(sf), sb))
    z = mix(bn, b2, b3, cn, c0, c1, n2, pos(bn, HIPS, b2)[2] + sb, q2)
    sc = z - pos(cn, HIPS, c1)[2]
    for sf in range(int(c1) + 1, last[cn] + 1):
        frames.append(("as", cn, float(sf), sc))
    F = len(frames)
    out["frames"] = F
    out["parts"] = "%s 0-%d | mix %d | %s %d-%d | mix %d (done by %.2f) | %s %d-%d" % (
        an, int(a0), n, bn, int(b1) + 1, int(b2), n2, q2, cn, int(c1) + 1, last[cn])

    def value(fr, name, kind):
        if fr[0] == "as":
            c, sf, sh = fr[1], fr[2], fr[3]
            if kind == "Rotation":
                return rot(c, name, sf)
            p = pos(c, name, sf)
            return [p[0], p[1], p[2] + sh]
        X, tx, Y, ty, w, h = fr[1], fr[2], fr[3], fr[4], fr[5], fr[6]
        if kind == "Rotation":
            return slerp(rot(X, name, tx), rot(Y, name, ty), w)
        hx = pos(X, HIPS, tx); hy = pos(Y, HIPS, ty)
        px = pos(X, name, tx); py = pos(Y, name, ty)
        return [h[i] + lerp(px[i] - hx[i], py[i] - hy[i], w) for i in range(3)]

    ds = app.get_scene_manager().current_scene().domain_scene()
    mv = ds.model_viewer(); dv = mv.data_viewer(); lv = ds.layers_viewer()
    by = {}
    for o in mv.get_objects():
        by.setdefault(mv.get_object_name(o), o)
    missing = [nm for nm in names if nm not in by]
    if missing:
        raise Exception("controls not in the scene: %s" % missing[:5])
    tracks = {}
    for nm in names:
        lid = lv.layer_id_by_obj_id(by[nm])
        if lv.find_layer(lid) is not None:
            tracks[str(lid)] = lid
    out["tracks"] = len(tracks)

    def make_rot(q):
        return csc.math.Rotation.from_quaternion(csc.math.Quaternion(q[0], q[1], q[2], q[3]))

    def as_list(r):
        qq = r.to_quaternion()
        return [float(c() if callable(c) else c) for c in (qq.w, qq.x, qq.y, qq.z)]

    # the quaternion's order (w x y z) checked by a round trip before anything is written
    tq = slerp([1.0, 0.0, 0.0, 0.0], [0.0, 0.6, 0.0, 0.8], 0.3)
    back = as_list(make_rot(tq))
    out["quat_check"] = [round(x, 4) for x in tq] + ["->"] + [round(x, 4) for x in back]
    if max(abs(abs(sum(tq[i] * back[i] for i in range(4))) - 1.0), 0.0) > 1e-4:
        raise Exception("quaternion order wrong: %s" % out["quat_check"])

    done = {"Position": 0, "Rotation": 0}
    def mod(model, update, scene_updater, session):
        le = model.layers_editor()
        for lid in tracks.values():
            for f in range(F):
                le.set_fixed_interpolation_or_key_if_need(lid, f, True)
        model.fit_animation_size_by_layers()
        nodes = []
        for nm in names:
            root = update.get_object_by_id(by[nm]).root_group()
            for kind in ("Position", "Rotation"):
                if kind not in D[an][nm]:
                    continue
                node = root.node_deep(kind)
                if node is None:
                    continue
                tpl = dv.union_get_data_value(node.data_id(), 0)
                nodes.append((nm, kind, node, tpl))
        ids = set(node.data_id() for nm, kind, node, tpl in nodes)
        for f in range(F):
            fr = frames[f]
            for nm, kind, node, tpl in nodes:
                v = value(fr, nm, kind)
                if kind == "Rotation":
                    node.set_value(make_rot(v), f)
                else:
                    t = tpl.copy(); t[0] = v[0]; t[1] = v[1]; t[2] = v[2]
                    node.set_value(t, f)
                done[kind] += 1
            scene_updater.run_update(ids, f)
    ds.modify_update_with_session("Walk run walk: the mix written on the rig (%d frames)" % F, mod)
    out["set"] = done
    out["scene_frames"] = dv.get_animation_size()
    # read back: the hips control where the plan put it
    hid = None
    def rd(model, update, su, session):
        global hid
        hid = update.get_object_by_id(by[HIPS]).root_group().node_deep("Position").data_id()
    ds.modify_update_with_session("Read the hips (nothing changed)", rd)
    chk = {}
    for f in (0, 44, 57, 69, 80, 94, 108, F - 1):
        want = value(frames[f], HIPS, "Position")
        got = [float(x) for x in dv.union_get_data_value(hid, f)]
        chk[str(f)] = [[round(x, 1) for x in want], [round(x, 1) for x in got]]
    out["hips_want_got"] = chk
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\write_mix.json", "w").write(json.dumps(out, indent=1))
