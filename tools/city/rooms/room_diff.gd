extends SceneTree
## A rebuilt room against its committed copy (30 Nov, package C): per kit prop, the instances that moved, came or went;
## the meta lists that changed (walls, openings, floors ...). Proves a rebuild changed only what a fix meant to change.
##   godot --headless --path . -s res://tools/city/rooms/room_diff.gd -- --old=DIR [--only=a,b]
func _props(n: Node) -> Dictionary:
	var out := {}
	for grp in ["Props", "Goods"]:
		var pn := n.get_node_or_null(grp)
		if pn == null: continue
		for m in pn.get_children():
			if not (m is MultiMeshInstance3D) or (m as MultiMeshInstance3D).multimesh == null: continue
			var mm := (m as MultiMeshInstance3D).multimesh; var a: Array = []
			for i in mm.instance_count: var t := mm.get_instance_transform(i); a.append("%.2f,%.2f,%.2f/%.0f" % [t.origin.x, t.origin.y, t.origin.z, rad_to_deg(atan2(t.basis.z.x, t.basis.z.z))])
			a.sort(); out[String(m.name)] = a
	return out
func _init() -> void:
	var old := ""; var only := PackedStringArray()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--old="): old = a.trim_prefix("--old=")
		if a.begins_with("--only="): only = a.trim_prefix("--only=").split(",")
	var D := "res://map_dc/coronado/city_kit/interiors/rooms/"
	for f in DirAccess.get_files_at(D):
		if not f.ends_with(".scn") or (not only.is_empty() and not only.has(f.get_basename())): continue
		if not FileAccess.file_exists(old.path_join(f)): print("DIFF %s: new room" % f); continue
		var a: Node = (ResourceLoader.load(old.path_join(f), "", ResourceLoader.CACHE_MODE_IGNORE) as PackedScene).instantiate()
		var b: Node = (load(D + f) as PackedScene).instantiate()
		var pa := _props(a); var pb := _props(b); var lines: Array = []
		for k in pa.keys() + pb.keys():
			if lines.has(k): continue
			var x: Array = pa.get(k, []); var y: Array = pb.get(k, [])
			if x == y: continue
			var gone := x.filter(func(e: String) -> bool: return not y.has(e)); var came := y.filter(func(e: String) -> bool: return not x.has(e))
			lines.append(k); print("DIFF %s %s: %s -> %s" % [f.get_basename(), k, str(gone), str(came)])
		for mk in ["floors", "solids", "entrances", "walk_boxes", "openings", "cut"]:
			if str(a.get_meta(mk, [])) != str(b.get_meta(mk, [])): print("DIFF %s meta %s changed" % [f.get_basename(), mk])
		a.free(); b.free()
	quit()
