# The player into a new Cascadeur scene (run by send.sh after tools/anim/export_character.gd has written
# OUT/anim/player_v4.glb). Cascadeur's rig tools work in centimetres: at the game's metres the rig's checks failed
# ("Main hinge point projection is equal to hinge additional point position": a 0.1 unit tolerance), so he comes in
# at 100x. Writes OUT/anim/import_character.json: the scene's name and its object count (67: 65 joints, the mesh).
import json, traceback
OUT = r"__ROOT__\OUT\anim"
out = {}
try:
    sm = app.get_scene_manager()
    # a scene this script made before (it holds his mesh, "player_v4_mixamo") is closed first; nothing else is
    prev = sm.current_scene()
    pmv = prev.domain_scene().model_viewer()
    if any(pmv.get_object_name(o) == "player_v4_mixamo" for o in pmv.get_objects()):
        out["closed"] = prev.name()
        sm.remove_application_scene(prev)
    vs = sm.create_application_scene()
    sm.set_current_scene(vs)
    ds = vs.domain_scene()
    opt = csc.glb.ImportOptions()
    opt.include_animation = False
    opt.include_objects = True
    opt.throw_exception = True
    opt.scale_factor = 100.0
    csc.glb.process_import(ds, OUT + r"\player_v4.glb", opt)
    out["scene"] = vs.name()
    out["objects"] = len(ds.model_viewer().get_objects())
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\import_character.json", "w").write(json.dumps(out, indent=1))
