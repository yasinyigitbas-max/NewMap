# The finish pose for the start-and-finish test on a rigged character already in the scene (Cascadeur's own Cascy):
# send.sh finish_ahead.py "110,400" keys every track at frame 110 with the frame-0 pose moved 400 cm ahead (+Z), so the
# scene is: standing at 0, the same standing 4 m ahead at 110, nothing between. Every object on an animated track that
# has a Position gets frame 0's position + the offset at the new frame. Writes OUT/anim/finish_ahead.json.
import json, traceback
OUT = r"__ROOT__\OUT\anim"
ARGS = [float(x) for x in "__ARG__".split(",")]
FRAME = int(ARGS[0]); AHEAD = ARGS[1]
out = {"frame": FRAME, "ahead_cm": AHEAD}
try:
    ds = app.get_scene_manager().current_scene().domain_scene()
    mv = ds.model_viewer(); dv = mv.data_viewer(); lv = ds.layers_viewer()
    tracks = {}
    for o in mv.get_objects():
        try:
            lid = lv.layer_id_by_obj_id(o)
        except Exception:
            continue
        if lv.find_layer(lid) is not None:
            tracks.setdefault(str(lid), (lid, []))[1].append(o)
    moved = [0]
    def mod(model, update, scene_updater, session):
        le = model.layers_editor()
        for lid, objs in tracks.values():
            le.set_fixed_interpolation_or_key_if_need(lid, FRAME, True)
        model.fit_animation_size_by_layers()
        ids = set()
        for lid, objs in tracks.values():
            for o in objs:
                try:
                    node = update.get_object_by_id(o).root_group().node_deep("Position")
                except Exception:
                    node = None
                if node is None:
                    continue
                v = dv.get_data_value(node.data_id(), 0).copy()
                v[2] += AHEAD
                node.set_value(v, FRAME)
                ids.add(node.data_id())
                moved[0] += 1
        scene_updater.run_update(ids, FRAME)
    ds.modify_update_with_session("Finish pose %d cm ahead at frame %d" % (AHEAD, FRAME), mod)
    out["tracks"] = len(tracks)
    out["moved"] = moved[0]
    first = list(tracks.values())[0][0]
    out["keys_one_track"] = [int(i) for i in lv.find_layer(first).key_frame_indices()]
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\finish_ahead.json", "w").write(json.dumps(out, indent=1))
