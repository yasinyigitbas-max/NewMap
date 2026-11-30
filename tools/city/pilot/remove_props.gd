extends SceneTree
## Take single props out of a SAVED piece, one named item at a time (30 Nov, package D of reports/PLAYTEST_R11.md; the
## one-prop patch tool the super-builder skill asked for: "load the .scn, change, check that everything else is
## identical, refuse to save otherwise"). NO piece script is re-run. For each request "<batch prefix>@<x>,<z>" (piece
## coordinates) it removes, from every tier (near / mid / far) of the batches whose name begins with the prefix, the one
## instance standing within 0.5 m of that spot, and the PropCol collision shapes within 0.5 m of it. It refuses to save
## when a request finds no instance, more than one in a tier, or when anything else in the file differs: every other
## instance transform (all batches) and every other collision shape is compared before and after.
## A locked piece must be unlocked first (lock.py unlock ... --by=Yasin, with his word quoted); this tool does not check.
## Run (real renderer: MultiMesh data lives in it), repo root:
##   xvfb-run -a godot --path . --rendering-method mobile --rendering-driver vulkan -s res://tools/city/pilot/remove_props.gd -- <piece> <prefix>@<x>,<z> ...
## Prints REMOVE <piece> <prefix> at (x, z): n instances, m shapes; REMOVE_DONE saved / REMOVE_REFUSED <why>.
const DIR := "res://map_dc/coronado/city_kit/pieces/"
const R := 0.5

func _init() -> void: _run.call_deferred()

func _rel(n: Node3D, top: Node) -> Transform3D:
	var t := n.transform; var q := n.get_parent()
	while q and q != top and q is Node3D: t = (q as Node3D).transform * t; q = q.get_parent()
	return t

func _digest(root: Node) -> Dictionary:
	var d := {}
	for c in root.find_children("*", "MultiMeshInstance3D", true, false):
		var mmi := c as MultiMeshInstance3D
		if mmi.multimesh == null: continue
		var base := _rel(mmi, root)
		for i in mmi.multimesh.instance_count:
			var k := "%s|%s" % [String(mmi.name), str(base * mmi.multimesh.get_instance_transform(i))]
			d[k] = int(d.get(k, 0)) + 1
	for b in root.find_children("*", "StaticBody3D", true, false):
		for cs in b.get_children():
			if cs is CollisionShape3D:
				var k2 := "col|%s|%s|%s" % [String(b.name), str(_rel(cs as Node3D, root)), str((cs as CollisionShape3D).shape.get_rid()) if false else (cs as CollisionShape3D).shape.get_class()]
				d[k2] = int(d.get(k2, 0)) + 1
	return d

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var piece := String(args[0])
	var path := DIR + piece + ".scn"
	var root: Node3D = (load(path) as PackedScene).instantiate()
	var before := _digest(root)
	var removed := {}      # digest keys expected gone
	for a in args.slice(1):
		var pre := String(a).get_slice("@", 0)
		var xz := String(a).get_slice("@", 1).split_floats(",")
		var spot := Vector2(xz[0], xz[1])
		var n_inst := 0; var n_col := 0
		for c in root.find_children("*", "MultiMeshInstance3D", true, false):
			var mmi := c as MultiMeshInstance3D
			if not String(mmi.name).begins_with(pre) or mmi.multimesh == null: continue
			var base := _rel(mmi, root)
			var hit := -1; var hits := 0
			for i in mmi.multimesh.instance_count:
				var o := base * mmi.multimesh.get_instance_transform(i).origin
				if Vector2(o.x, o.z).distance_to(spot) < R: hit = i; hits += 1
			if hits > 1: print("REMOVE_REFUSED %s: %d instances of %s within %.1f m of %s" % [piece, hits, mmi.name, R, spot]); quit(1); return
			if hit < 0: continue
			var mm := mmi.multimesh
			var k := "%s|%s" % [String(mmi.name), str(base * mm.get_instance_transform(hit))]
			removed[k] = int(removed.get(k, 0)) + 1
			var nm := MultiMesh.new(); nm.transform_format = mm.transform_format; nm.mesh = mm.mesh
			nm.use_colors = mm.use_colors; nm.use_custom_data = mm.use_custom_data
			nm.instance_count = mm.instance_count - 1
			var j := 0
			for i in mm.instance_count:
				if i == hit: continue
				nm.set_instance_transform(j, mm.get_instance_transform(i))
				if mm.use_colors: nm.set_instance_color(j, mm.get_instance_color(i))
				if mm.use_custom_data: nm.set_instance_custom_data(j, mm.get_instance_custom_data(i))
				j += 1
			nm.custom_aabb = mm.custom_aabb
			mmi.multimesh = nm
			n_inst += 1
		for b in root.find_children("*", "StaticBody3D", true, false):
			if String(b.name) != "PropCol": continue
			for cs in b.get_children():
				if not (cs is CollisionShape3D): continue
				var o2 := _rel(cs as Node3D, root).origin
				if Vector2(o2.x, o2.z).distance_to(spot) < R:
					var k2 := "col|%s|%s|%s" % [String(b.name), str(_rel(cs as Node3D, root)), (cs as CollisionShape3D).shape.get_class()]
					removed[k2] = int(removed.get(k2, 0)) + 1
					b.remove_child(cs); cs.free(); n_col += 1
		print("REMOVE %s %s at (%.1f, %.1f): %d instances, %d shapes" % [piece, pre, spot.x, spot.y, n_inst, n_col])
		if n_inst == 0: print("REMOVE_REFUSED %s: nothing named %s at %s" % [piece, pre, spot]); quit(1); return
	# everything else identical
	var after := _digest(root)
	for k: String in before:
		var want := int(before[k]) - int(removed.get(k, 0))
		if int(after.get(k, 0)) != want: print("REMOVE_REFUSED %s: %s was %d, now %d, wanted %d" % [piece, k, before[k], after.get(k, 0), want]); quit(1); return
	for k: String in after:
		if not before.has(k): print("REMOVE_REFUSED %s: new item %s" % [piece, k]); quit(1); return
	for n in root.find_children("*", "Node", true, false): n.owner = root
	var ps := PackedScene.new(); ps.pack(root)
	var err := ResourceSaver.save(ps, path, ResourceSaver.FLAG_COMPRESS)
	print("REMOVE_DONE %s saved (%s), %d items out" % [piece, error_string(err), removed.size()])
	quit()
