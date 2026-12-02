# A standing pose copied further on, in the scene as it is (Yasin, 2 Dec 2026, working the long take by hand: "now add
# a standing pose at frame 180"; no re-import, he works in the scene): send.sh stand_ahead.py "0,180,1005" keys every
# track at frame 180 with the pose of frame 0, all of it (every Position moved 1005 cm ahead, +Z; every Rotation as at
# frame 0). Writes OUT/anim/stand_ahead.json; check with read_frames.py "0,180" (every joint 1005 cm on, nothing else).
import json, traceback
OUT = r"__ROOT__\OUT\anim"
ARGS = [float(x) for x in "__ARG__".split(",")]
SRC = int(ARGS[0]); FRAME = int(ARGS[1]); AHEAD = ARGS[2]
out = {"from": SRC, "frame": FRAME, "ahead_cm": AHEAD}
try:
    ds = app.get_scene_manager().current_scene().domain_scene()
    mv = ds.model_viewer(); dv = mv.data_viewer(); lv = ds.layers_viewer(); bv = mv.behaviour_viewer()
    tracks = {}
    controls = 0
    for o in mv.get_objects():
        try:
            lid = lv.layer_id_by_obj_id(o)
        except Exception:
            continue
        if lv.find_layer(lid) is None:
            continue
        t = tracks.setdefault(str(lid), (lid, []))
        names = set()
        for b in bv.get_behaviours(o):
            try:
                names.add(bv.get_behaviour_name(b))
            except Exception:
                pass
        if "Joint" not in names and ("Point" in names or "BoxView" in names):
            t[1].append(o)
            controls += 1
    out["controls"] = controls
    # frame SRC's values read before the edit
    def node_of(update, o, name):
        try:
            return update.get_object_by_id(o).root_group().node_deep(name)
        except Exception:
            return None
    done = {"Position": 0, "Rotation": 0}
    def mod(model, update, scene_updater, session):
        le = model.layers_editor()
        for lid, objs in tracks.values():
            le.set_fixed_interpolation_or_key_if_need(lid, FRAME, True)
        model.fit_animation_size_by_layers()
        ids = set()
        for lid, objs in tracks.values():
            for o in objs:
                for name in ("Position", "Rotation"):
                    node = node_of(update, o, name)
                    if node is None:
                        continue
                    v = dv.union_get_data_value(node.data_id(), SRC)
                    try:
                        v = v.copy()
                    except Exception:
                        pass
                    if name == "Position":
                        v[2] += AHEAD
                    node.set_value(v, FRAME)
                    ids.add(node.data_id())
                    done[name] += 1
        scene_updater.run_update(ids, FRAME)
    ds.modify_update_with_session("Stand %d cm ahead at frame %d (pose of frame %d)" % (AHEAD, FRAME, SRC), mod)
    out["tracks"] = len(tracks)
    out["set"] = done
    first = list(tracks.values())[0][0]
    ks = [int(i) for i in lv.find_layer(first).key_frame_indices()]
    out["keys_one_track"] = ks if len(ks) <= 12 else ks[:3] + ["...%d keys..." % len(ks)] + ks[-4:]
    out["frames"] = ds.model_viewer().data_viewer().get_animation_size()
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\stand_ahead.json", "w").write(json.dumps(out, indent=1))
