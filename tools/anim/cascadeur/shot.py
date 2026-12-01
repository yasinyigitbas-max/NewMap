# A picture of Cascadeur's viewport as it is now (its RenderToFile tool): OUT/anim/<NAME>.png, 960 x 540.
#   bash tools/anim/cascadeur/send.sh tools/anim/cascadeur/shot.py NAME
import json, traceback
OUT = r"__ROOT__\OUT\anim"
out = {}
try:
    vs = app.get_scene_manager().current_scene()
    rp = csc.tools.RenderParameters()
    rp.width = 960; rp.height = 540; rp.samples = 1
    rt = [t for t in app.get_tools_manager().tools() if isinstance(t, csc.tools.RenderToFile)][0]
    rt.take_image(vs, rp, OUT + r"\__ARG__.png")
    out["img"] = OUT + r"\__ARG__.png"
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\shot.json", "w").write(json.dumps(out, indent=1))
