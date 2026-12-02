# Empty the current scene (ONE scene only: Yasin, "never have more than 1 scene open, the app crashes"): every object
# deleted, the empty tracks and folders removed. send.sh clear_scene.py. Writes OUT/anim/clear_scene.json: objects
# before and after, whether the edit went through, and any error raised inside it (the first version deleted nothing:
# an error inside the edit undoes the whole edit, silently).
import json, traceback
OUT = r"__ROOT__\OUT\anim"
out = {}
try:
    ds = app.get_scene_manager().current_scene().domain_scene()
    mv = ds.model_viewer()
    objs = list(mv.get_objects())
    out["before"] = len(objs)
    errors = []
    lv = ds.layers_viewer()
    layer_ids = list(lv.all_layer_ids())
    out["tracks"] = len(layer_ids)
    def clear(model, update, scene):
        # the tracks first (objects deleted under their tracks leave "empty storage", and Cascadeur undoes the edit)
        le = model.layers_editor()
        for lid in layer_ids:
            try:
                le.delete_layer(lid)
            except Exception:
                errors.append("delete_layer: " + traceback.format_exc()[-200:])
        try:
            le.delete_empty_folders()
        except Exception:
            errors.append("delete_empty_folders: " + traceback.format_exc()[-200:])
        try:
            model.delete_objects(set(objs))
        except Exception:
            errors.append("delete_objects: " + traceback.format_exc()[-400:])
    out["edit_ok"] = str(ds.modify("Clear the scene", clear))
    out["errors"] = errors
    out["after"] = len(list(ds.model_viewer().get_objects()))
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\clear_scene.json", "w").write(json.dumps(out, indent=1))
