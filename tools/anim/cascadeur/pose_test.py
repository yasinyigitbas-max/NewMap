# Can a script set a key pose? (phase 0, step 2) Keys the hips' rig point at frame 0 where it is and at frame 10 ten
# centimetres lower, leaves the current frame at 10, and writes what the joints did to OUT/anim/pose_test.json:
# the hips, knee and foot joints at both frames (they should follow: hips down, knees forward, feet where they were).
import json, traceback
import prototypes.prototypes_common.basic as p_pc_b
OUT = r"__ROOT__\OUT\anim"
out = {}
try:
    vs = app.get_scene_manager().current_scene()
    ds = vs.domain_scene()
    mv = ds.model_viewer(); bv = mv.behaviour_viewer(); dv = mv.data_viewer(); lv = ds.layers_viewer()
    by_name = {}
    for o in mv.get_objects():
        by_name.setdefault(mv.get_object_name(o), o)
    hip_pt = by_name["mixamorig_Hips_MainPoint"]
    rest = p_pc_b.get_global_position(bv, dv, hip_pt)
    out["hip_point_rest"] = [round(float(v), 1) for v in rest]
    def mod(model, update, scene_updater, session):
        le = model.layers_editor()
        layer = lv.layer_id_by_obj_id(hip_pt)
        node = update.get_object_by_id(hip_pt).root_group().node_deep("Position")
        for frame in (0, 10):
            le.set_fixed_interpolation_or_key_if_need(layer, frame, True)
        model.fit_animation_size_by_layers()     # (a new scene is one frame long: its length follows the keys)
        for frame, dy in ((0, 0.0), (10, -10.0)):
            v = rest.copy(); v[1] += dy
            node.set_value(v, frame)
            scene_updater.run_update({node.data_id()}, frame)
        session.set_current_frame(10)
    ds.modify_update_with_session("pose test: hips down 10 cm at frame 10", mod)
    watch = ["mixamorig_Hips", "mixamorig_LeftLeg", "mixamorig_LeftFoot", "mixamorig_Hips_MainPoint"]
    out["at_frame_10"] = {w: [round(float(v), 1) for v in p_pc_b.get_global_position(bv, dv, by_name[w])] for w in watch}
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\pose_test.json", "w").write(json.dumps(out, indent=1))
