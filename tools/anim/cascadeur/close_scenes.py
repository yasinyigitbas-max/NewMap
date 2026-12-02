# Close scenes by name and make another one current (Cascadeur crashed once with several scenes open):
# send.sh close_scenes.py "Cascy.casc|untitled.casc" closes those; the first scene left becomes current.
# Writes OUT/anim/close_scenes.json: what was closed, what is open, which is current.
import json, traceback
OUT = r"__ROOT__\OUT\anim"
NAMES = [n for n in "__ARG__".split("|") if n]
out = {"asked": NAMES, "closed": []}
try:
    sm = app.get_scene_manager()
    for s in list(sm.scenes()):
        if s.name() in NAMES:
            out["closed"].append(s.name())
            sm.remove_application_scene(s)
    left = list(sm.scenes())
    if left:
        sm.set_current_scene(left[0])
    out["open"] = [s.name() for s in sm.scenes()]
    out["current"] = sm.current_scene().name() if left else None
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\close_scenes.json", "w").write(json.dumps(out, indent=1))
