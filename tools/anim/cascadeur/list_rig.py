# The rig's own objects by name (not the joints, not the edge views), each with its position at the current frame and
# its behaviours: what can be keyed to pose him. Writes OUT/anim/list_rig.json.
import json, traceback
import prototypes.prototypes_common.basic as p_pc_b
OUT = r"__ROOT__\OUT\anim"
out = {}
try:
    ds = app.get_scene_manager().current_scene().domain_scene()
    mv = ds.model_viewer(); bv = mv.behaviour_viewer(); dv = mv.data_viewer()
    rows = []
    for o in mv.get_objects():
        n = mv.get_object_name(o)
        if n.startswith("EdgeView") or not bv.get_behaviour_by_name(o, 'Joint').is_null():
            continue
        try:
            p = [round(float(v), 1) for v in p_pc_b.get_global_position(bv, dv, o)]
        except Exception:
            p = None
        behs = []
        for b in bv.get_behaviours(o):
            try:
                behs.append(bv.get_behaviour_name(b))
            except Exception:
                pass
        rows.append([n, p, behs])
    out["rig"] = sorted(rows, key=lambda r: r[0])
except Exception:
    out["error"] = traceback.format_exc()
open(OUT + r"\list_rig.json", "w").write(json.dumps(out, indent=0))
