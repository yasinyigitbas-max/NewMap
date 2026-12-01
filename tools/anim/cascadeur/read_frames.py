# Where some joints are at some frames of the current scene: send.sh read_frames.py "0,15,30" (cm, Cascadeur's
# space). (The data viewer reads frame 0 unless it is given the frame: union_get_data_value(id, frame).)
# Writes OUT/anim/read_frames.json.
import json, traceback
OUT = r"__ROOT__\OUT\anim"
FRAMES = [int(f) for f in "__ARG__".split(",") if f.strip()]
WATCH = ["mixamorig_Hips", "mixamorig_LeftUpLeg", "mixamorig_LeftLeg", "mixamorig_LeftFoot", "mixamorig_LeftToeBase",
         "mixamorig_RightLeg", "mixamorig_RightFoot", "mixamorig_LeftHand", "mixamorig_Head"]
out = {}
try:
    ds = app.get_scene_manager().current_scene().domain_scene()
    mv = ds.model_viewer(); bv = mv.behaviour_viewer(); dv = mv.data_viewer()
    by_name = {}
    for o in mv.get_objects():
        by_name.setdefault(mv.get_object_name(o), o)
    def pos(o, f):
        b = bv.get_behaviour_by_name(o, 'Transform')
        return [round(float(v), 1) for v in dv.union_get_data_value(bv.get_behaviour_data(b, 'global_position'), f)]
    for f in FRAMES:
        out[str(f)] = {w: pos(by_name[w], f) for w in WATCH}
    try:
        out["frames_in_scene"] = dv.get_animation_size()
    except Exception:
        pass
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\read_frames.json", "w").write(json.dumps(out, indent=1))
