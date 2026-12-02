# Turn frames into keys on every track of the current scene: send.sh key_frames.py "1-74". Cascadeur's AI inbetweening
# fills a stretch without keys (only the two ends stay keys: checked 2 Dec 2026, keys_info.py after a Walk pass gave
# [0, 110]); to keep part of what it made while the rest is redone (Yasin's long take: stand, walk, run, walk, stand,
# each part started from the AI's own last frames), those frames are made keys first. The layers editor's
# set_fixed_interpolation_or_key_if_need(track, frame, True) keys the frame as it is now. Writes
# OUT/anim/key_frames.json: tracks touched and the keys one track has after. Check by exporting: the frames must not move.
import json, traceback
OUT = r"__ROOT__\OUT\anim"
A, B = [int(x) for x in "__ARG__".split("-")]
out = {"frames": [A, B]}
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
    def mod(model, update, scene):
        le = model.layers_editor()
        for lid in tracks.values():
            for f in range(A, B + 1):
                le.set_fixed_interpolation_or_key_if_need(lid, f, True)
    out["edit_ok"] = str(ds.modify("Key frames " + "__ARG__", mod))
    out["tracks"] = len(tracks)
    first = list(tracks.values())[0]
    ks = [int(i) for i in lv.find_layer(first).key_frame_indices()]
    out["keys_after_one_track"] = ks if len(ks) <= 12 else ks[:5] + ["...%d keys..." % len(ks)] + ks[-5:]
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\key_frames.json", "w").write(json.dumps(out, indent=1))
