# Which frames hold keys in the current scene: per layer (track) that has keys, its name and its key frames.
# Writes OUT/anim/keys_info.json. (A take imported with only a start and a finish pose should have keys at 0 and the end.)
import json, traceback
OUT = r"__ROOT__\OUT\anim"
out = {}
try:
    ds = app.get_scene_manager().current_scene().domain_scene()
    mv = ds.model_viewer()
    lv = ds.layers_viewer()
    seen = {}
    for o in mv.get_objects():
        try:
            lid = lv.layer_id_by_obj_id(o)
        except Exception:
            continue
        key = str(lid)
        if key in seen:
            continue
        layer = lv.find_layer(lid)
        if layer is None:
            continue
        try:
            ks = [int(i) for i in layer.key_frame_indices()]
        except Exception as e:
            ks = "err " + str(e)[:60]
        seen[key] = {"example_object": mv.get_object_name(o), "keys": ks if isinstance(ks, str) else (ks if len(ks) <= 20 else ks[:10] + ["...%d keys..." % len(ks)] + ks[-3:])}
    out["layers"] = list(seen.values())
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\keys_info.json", "w").write(json.dumps(out, indent=1))
