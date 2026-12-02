# The player into Cascadeur: send.sh import_character.py [NAME] reads OUT/anim/NAME.glb (default player_v4) with its
# animation if it has one (an animation made in Godot comes in on his joints; rigging him afterwards, rig_character.py,
# carries it onto the rig).
# ONE SCENE ONLY (Yasin, 2 Dec 2026: "never have more than 1 scene open, the app crashes"): every other scene is closed,
# the current one is emptied (all its objects deleted, its empty tracks and folders removed) and he comes into it.
# Cascadeur's rig tools work in centimetres: at the game's metres the rig's checks failed ("Main hinge point projection
# is equal to hinge additional point position": a 0.1 unit tolerance), so he comes in at 100x.
# Writes OUT/anim/import_character.json: the scene's name, its object count (67: 65 joints, the mesh, the root), and
# how many scenes are open after (must be 1).
import json, traceback
OUT = r"__ROOT__\OUT\anim"
NAME = "__ARG__" or "player_v4"
out = {"file": NAME}
try:
    sm = app.get_scene_manager()
    vs = sm.current_scene()
    for s in list(sm.scenes()):
        if s.name() != vs.name():
            sm.remove_application_scene(s)
    ds = vs.domain_scene()
    objs = set(ds.model_viewer().get_objects())
    out["cleared"] = len(objs)
    if objs:
        # (only the objects: tidying the emptied tracks after it made Cascadeur undo the whole edit, "Interpolation
        # layers error: Invariant check failed: empty storage", and the old character stayed: clear_scene.py)
        def clear(model, update, scene):
            model.layers_editor().delete_empty_folders()
            model.delete_objects(objs)
        out["clear_ok"] = str(ds.modify("Clear the scene for the next import", clear))
    opt = csc.glb.ImportOptions()
    opt.include_animation = True
    opt.include_objects = True
    opt.throw_exception = True
    opt.scale_factor = 100.0
    opt.fps = 30.0
    csc.glb.process_import(ds, OUT + "\\" + NAME + ".glb", opt)
    out["scene"] = vs.name()
    out["objects"] = len(ds.model_viewer().get_objects())
    out["scenes_open"] = len(list(sm.scenes()))
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\import_character.json", "w").write(json.dumps(out, indent=1))
