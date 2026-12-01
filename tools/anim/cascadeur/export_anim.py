# The current scene's character and its whole animation out as glTF, back in the game's metres:
# send.sh export_anim.py NAME -> OUT/anim/NAME.glb (Cascadeur's centimetres scaled by 0.01). Writes OUT/anim/export_anim.json.
import json, traceback
OUT = r"__ROOT__\OUT\anim"
NAME = "__ARG__"
out = {"file": NAME}
try:
    ds = app.get_scene_manager().current_scene().domain_scene()
    opt = csc.glb.ExportOptions()
    opt.include_animation = True
    opt.for_selected_objects = False
    opt.for_selected_interval = False
    opt.fps = 30.0
    opt.scale_factor = 0.01
    opt.throw_exception = True
    csc.glb.process_export(ds, OUT + "\\" + NAME + ".glb", opt)
    out["ok"] = True
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\export_anim.json", "w").write(json.dumps(out, indent=1))
