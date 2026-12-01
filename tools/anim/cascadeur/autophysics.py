# AutoPhysics on the current scene's rigged character (its own switch, the action "AutoPhysics.Using", as the button
# in Cascadeur's AutoPhysics panel). send.sh autophysics.py on|off. Writes OUT/anim/autophysics.json: Cascadeur's
# messages, and the AutoPhysics settings on the centre of mass (frame weight, rotation blending, jerks) at frame 0.
import json, traceback
OUT = r"__ROOT__\OUT\anim"
WANT = "__ARG__"
out = {"asked": WANT}
try:
    ds = app.get_scene_manager().current_scene().domain_scene()
    mv = ds.model_viewer(); bv = mv.behaviour_viewer(); dv = mv.data_viewer()
    cm = [o for o in mv.get_objects() if mv.get_object_name(o) == "Center of mass"]
    out["centre_of_mass"] = len(cm)
    if WANT in ("on", "off"):
        app.get_action_manager().call_action("AutoPhysics.Using")
        out["called"] = "AutoPhysics.Using"
    if cm:
        b = bv.get_behaviour_by_name(cm[0], 'AutoPhysics')
        vals = {}
        for name in bv.get_behaviour_property_names(b):
            try:
                d = bv.get_behaviour_data(b, name)
                vals[name] = str(dv.get_data_value(d, 0))[:60] if not d.is_null() else "-"
            except Exception as e:
                vals[name] = "err " + str(e)[:40]
        out["settings"] = vals
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\autophysics.json", "w").write(json.dumps(out, indent=1))
