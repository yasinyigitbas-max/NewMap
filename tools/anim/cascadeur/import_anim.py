# An animation made in Godot on his skeleton (a glTF from tools/anim/*.gd) onto the rigged character in the current
# scene: send.sh import_anim.py NAME reads OUT/anim/NAME.glb (update mode: onto the objects already there, by name),
# then leaves the current frame at the middle of the animation. Writes OUT/anim/import_anim.json: the left knee and
# foot joints and the left knee's rig point at frame 0 and at that middle frame.
import json, traceback
import prototypes.prototypes_common.basic as p_pc_b
OUT = r"__ROOT__\OUT\anim"
NAME = "__ARG__"
out = {"file": NAME}
try:
    vs = app.get_scene_manager().current_scene()
    ds = vs.domain_scene()
    opt = csc.glb.ImportOptions()
    opt.include_animation = True
    opt.include_objects = False
    opt.is_update_mode = True
    opt.throw_exception = True
    opt.scale_factor = 100.0
    opt.fps = 30.0
    csc.glb.process_import(ds, OUT + "\\" + NAME + ".glb", opt)
    mv = ds.model_viewer(); bv = mv.behaviour_viewer(); dv = mv.data_viewer()
    by_name = {}
    for o in mv.get_objects():
        by_name.setdefault(mv.get_object_name(o), o)
    watch = ["mixamorig_LeftLeg", "mixamorig_LeftFoot", "mixamorig_LeftLeg_MainPoint", "mixamorig_Hips"]
    def at(frame):
        def mod(model, update, scene_updater, session):
            session.set_current_frame(frame)
        ds.modify_update_with_session("frame %d" % frame, mod)
        return {w: [round(float(v), 1) for v in p_pc_b.get_global_position(bv, dv, by_name[w])] for w in watch}
    out["frame_0"] = at(0)
    out["frame_30"] = at(30)
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\import_anim.json", "w").write(json.dumps(out, indent=1))
