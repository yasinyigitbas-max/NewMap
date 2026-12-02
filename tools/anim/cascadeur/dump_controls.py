# Every frame of the rig's controls in the scene as it is, to a file (Yasin, 2 Dec 2026, walk run walk: "Write mix
# into scene": the mix of two clips is made in Cascadeur, from the clips as the scene holds them). send.sh
# dump_controls.py NAME writes OUT/anim/ctl_NAME.json: for each control (objects with a Point or BoxView behaviour, not
# a Joint: the rig's points and boxes, the only things stand_ahead.py had to set to pose him exactly) its Position and
# Rotation at every frame, in Cascadeur's centimetres. Reads only (the values are read inside an edit session, which
# is where the nodes' data ids can be had; nothing is set). Writes OUT/anim/dump_controls.json (counts, value types).
import json, traceback
OUT = r"__ROOT__\OUT\anim"
NAME = "__ARG__"
out = {"name": NAME}
try:
    ds = app.get_scene_manager().current_scene().domain_scene()
    mv = ds.model_viewer(); dv = mv.data_viewer(); bv = mv.behaviour_viewer()
    controls = []
    for o in mv.get_objects():
        names = set()
        for b in bv.get_behaviours(o):
            try:
                names.add(bv.get_behaviour_name(b))
            except Exception:
                pass
        if "Joint" not in names and ("Point" in names or "BoxView" in names):
            controls.append(o)
    size = dv.get_animation_size()
    out["frames"] = size
    out["controls"] = len(controls)
    data = {}
    kinds = {}
    def read(model, update, scene_updater, session):
        for o in controls:
            row = {}
            for name in ("Position", "Rotation"):
                try:
                    node = update.get_object_by_id(o).root_group().node_deep(name)
                except Exception:
                    node = None
                if node is None:
                    continue
                vals = []
                for f in range(size):
                    v = dv.union_get_data_value(node.data_id(), f)
                    kinds.setdefault(name, type(v).__name__)
                    if name == "Rotation":
                        # (a csc.math.Rotation: kept as its quaternion, w x y z)
                        q = v.to_quaternion()
                        vals.append([float(c() if callable(c) else c) for c in (q.w, q.x, q.y, q.z)])
                    else:
                        vals.append([float(x) for x in v])
                row[name] = vals
            data[mv.get_object_name(o)] = row
    ds.modify_update_with_session("Read the controls (nothing changed)", read)
    out["kinds"] = kinds
    out["named"] = len(data)
    open(OUT + "\\ctl_" + NAME + ".json", "w").write(json.dumps({"frames": size, "controls": data}))
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\dump_controls.json", "w").write(json.dumps(out, indent=1))
