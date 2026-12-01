# Cascadeur's control rig on the player, from Cascadeur's own Mixamo template (resources/autorig_templates), in three
# runs, as its menus do it (send.sh rig_character.py on, then qrt, then off):
#   on   rig mode on for all his joints (rig_mode.on.run_after_import without its "launch the quick rigging tool?" dialog)
#   qrt  the quick rigging template, its "mixamorig:" names made the game's "mixamorig_", auto-posing on
#   off  rig mode off: the rig is built (one RigInfo, no AnimationInfo left)
# The template rests his arms down at his sides (the joints stay in the T-pose until the rig drives them; lengths kept).
# The 13 end bones (finger tips, toe ends, head top) have no rig element: Cascadeur says so, harmless.
# Writes OUT/anim/rig_character.json.
import json, traceback
OUT = r"__ROOT__\OUT\anim"
TPL = r"C:\Program Files\Cascadeur\resources\autorig_templates\Mixamo_Namespace_Template_New.qrigcasc"
STEP = "__ARG__"
out = {"step": STEP}
try:
    vs = app.get_scene_manager().current_scene()
    out["scene"] = vs.name()
    ds = vs.domain_scene()
    mv = ds.model_viewer()
    bv = mv.behaviour_viewer()
    if STEP == "on":
        import rig_mode.on as rmo
        joints = [o for o in mv.get_objects() if not bv.get_behaviour_by_name(o, 'Joint').is_null()]
        out["joints"] = len(joints)
        undo_c = rmo.cc.Camera_context(); redo_c = rmo.cc.Camera_context()
        def mod(model, update, sc_updater, session):
            be = model.behaviour_editor()
            o_id = update.root().create_object("Rig info").object_id()
            rig_info_id = be.add_behaviour(o_id, 'RigInfo')
            be.set_behaviour_model_objects_to_range(rig_info_id, 'related_joints', joints)
            sc_updater.generate_update()
            session.take_selector().select({o_id}, o_id)
            rmo.on(model, update, sc_updater, session, None, None, o_id, undo_c, redo_c)
        ds.modify_update_with_session("Rig mode on", mod)
    elif STEP == "qrt":
        content = open(TPL, encoding="utf-8").read().replace("mixamorig:", "mixamorig_")
        tool = app.get_tools_manager().get_tool("RiggingToolWindowTool").editor(vs)
        tool.set_is_create_autoposing(True)
        tool.create_from_qrt_by_content(content)
    elif STEP == "off":
        import rig_mode.off as rmf
        rmf.run(ds, True)     # (True: the rig's functions on, so its points drive the joints; False left them inert)
    else:
        raise Exception("say on, qrt or off")
    out["anim_info"] = len(bv.get_behaviours('AnimationInfo'))
    out["rig_info"] = len(bv.get_behaviours('RigInfo'))
    out["objects"] = len(mv.get_objects())
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\rig_character.json", "w").write(json.dumps(out, indent=1))
