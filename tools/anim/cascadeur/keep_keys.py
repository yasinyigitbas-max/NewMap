# Keep only some key frames on every track of the current scene: send.sh keep_keys.py "0,110". (A take imported from a
# glTF comes in with a key on every frame, which leaves Cascadeur's AI inbetweening no gap to fill.) The layers editor's
# unset_section(frame, track) removes the key at that frame. Writes OUT/anim/keep_keys.json: tracks touched, keys removed,
# and the keys one track has after.
import json, traceback
OUT = r"__ROOT__\OUT\anim"
KEEP = set(int(f) for f in "__ARG__".split(",") if f.strip())
out = {"keep": sorted(KEEP)}
try:
    ds = app.get_scene_manager().current_scene().domain_scene()
    mv = ds.model_viewer()
    lv = ds.layers_viewer()
    tracks = {}
    for o in mv.get_objects():
        try:
            lid = lv.layer_id_by_obj_id(o)
        except Exception:
            continue
        if str(lid) not in tracks and lv.find_layer(lid) is not None:
            tracks[str(lid)] = lid
    removed = [0]
    def mod(model, update, scene):
        le = model.layers_editor()
        for lid in tracks.values():
            layer = lv.find_layer(lid)
            for f in [int(i) for i in layer.key_frame_indices()]:
                if f not in KEEP:
                    le.unset_section(f, lid)
                    removed[0] += 1
    ds.modify("Keep only the key frames " + "__ARG__", mod)
    out["tracks"] = len(tracks)
    out["removed"] = removed[0]
    first = list(tracks.values())[0]
    out["keys_after_one_track"] = [int(i) for i in lv.find_layer(first).key_frame_indices()]
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\keep_keys.json", "w").write(json.dumps(out, indent=1))
