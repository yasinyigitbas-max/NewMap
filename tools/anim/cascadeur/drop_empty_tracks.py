# Delete the tracks no object is on any more (an import into the reused scene deletes the old character, not its
# tracks, and their keys stay on the timeline's Scene row and keep the old length): send.sh drop_empty_tracks.py.
# Writes OUT/anim/drop_empty_tracks.json: tracks before, the empty ones, tracks after, the scene's length.
import json, traceback
OUT = r"__ROOT__\OUT\anim"
out = {}
try:
    ds = app.get_scene_manager().current_scene().domain_scene()
    mv = ds.model_viewer(); lv = ds.layers_viewer()
    used = set()
    for o in mv.get_objects():
        try:
            used.add(str(lv.layer_id_by_obj_id(o)))
        except Exception:
            pass
    all_ids = list(lv.all_layer_ids())
    out["tracks_before"] = len(all_ids)
    out["used"] = len(used)
    empty = []
    for lid in all_ids:
        layer = lv.find_layer(lid)
        if str(lid) in used or layer is None:
            continue
        try:
            ks = [int(i) for i in layer.key_frame_indices()]
        except Exception:
            continue   # a folder, not a track
        empty.append((lid, ks))
    out["empty"] = [{"keys": len(ks), "first": ks[:3], "last": ks[-2:]} for lid, ks in empty]
    errors = []
    def mod(model, update, scene):
        le = model.layers_editor()
        for lid, ks in empty:
            try:
                le.delete_layer(lid)
            except Exception:
                errors.append(traceback.format_exc()[-300:])
        # their folders go too, in the same edit (left empty, Cascadeur undid the edit: "Invariant check failed:
        # empty dir")
        le.delete_empty_folders()
    out["edit_ok"] = str(ds.modify("Drop the empty tracks", mod))
    out["errors"] = errors
    out["tracks_after"] = len(list(ds.layers_viewer().all_layer_ids()))
    out["frames"] = ds.model_viewer().data_viewer().get_animation_size()
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\drop_empty_tracks.json", "w").write(json.dumps(out, indent=1))
