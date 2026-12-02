# Open one of Cascadeur's own sample scenes (C:\Program Files\Cascadeur\samples\NAME.casc) as a new scene:
# send.sh open_sample.py Cascy. Writes OUT/anim/open_sample.json: the scene, its joints (name, position cm), its key
# frames on one track, its length.
import json, traceback
import prototypes.prototypes_common.basic as p_pc_b
OUT = r"__ROOT__\OUT\anim"
NAME = "__ARG__"
out = {"sample": NAME}
try:
    ok = app.get_data_source_manager().load_scene(r"C:\Program Files\Cascadeur\samples" + "\\" + NAME + ".casc")
    out["loaded"] = bool(ok)
    vs = app.get_scene_manager().current_scene()
    out["scene"] = vs.name()
    ds = vs.domain_scene()
    mv = ds.model_viewer(); bv = mv.behaviour_viewer(); dv = mv.data_viewer(); lv = ds.layers_viewer()
    joints = []
    for o in mv.get_objects():
        if not bv.get_behaviour_by_name(o, 'Joint').is_null():
            p = [round(float(v), 1) for v in p_pc_b.get_global_position(bv, dv, o)]
            joints.append([mv.get_object_name(o), p])
    out["joints"] = joints
    out["rig_info"] = len(bv.get_behaviours('RigInfo'))
    for o in mv.get_objects():
        try:
            layer = lv.find_layer(lv.layer_id_by_obj_id(o))
            if layer is not None:
                out["keys_one_track"] = [int(i) for i in layer.key_frame_indices()][:40]
                break
        except Exception:
            pass
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\open_sample.json", "w").write(json.dumps(out, indent=1))
