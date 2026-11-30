extends SceneTree
## ONE-SIDED PROPS (30 Nov 2026, package C of reports/PLAYTEST_R11.md; Yasin, build R11, shots 20 / 21: "most props are
## visible from only one side, from the other side they are completely transparent").
## The game draws the rooms' furniture merged (tools/city/rooms/room_merge.gd) with the city's prop material, which culls
## back faces, except for the props whose kit material is two-sided (prop_wear_fix_2s: they go in a second, two-sided
## mesh). A kit model built of single sheets (a seat back, a shelf's side, a screen) then shows its sheets from one side
## only: from the other you look through them.
## This renders every kit prop the rooms use, alone, from 8 sides and 2 heights (eye height and from above), twice:
## as the game draws it (back faces culled unless its material is two-sided) and with both sides drawn. Where the
## second covers a pixel the first leaves empty, the prop is see-through from that side. A prop is ONE-SIDED when, from
## its worst side, more than 2 % of what it covers is see-through.
## It also reports a prop placed mirrored (a transform with a negative determinant): its faces wind the wrong way once
## merged, and it shows its inside.
## Writes interiors/rooms/two_sided_props.json: {"props": {base: worst see-through fraction}} for the ONE-SIDED ones,
## which room_lib.gd (the rooms' preview scenes) and room_merge.gd (the game's merged rooms) then draw two-sided.
##   xvfb-run -a godot --path . --rendering-method mobile --rendering-driver vulkan -s res://tools/city/rooms/room_sides.gd [-- --check]
##   --check: write nothing; RESULT FAIL if a prop the rooms use is one-sided and not in the list (the after-proof)
## Output: "SIDES <base>: worst x % see-through from <side> (game material: one-sided|two-sided)" and a RESULT line.
const ROOMS := "res://map_dc/coronado/city_kit/interiors/rooms/"
const LIST := "res://map_dc/coronado/city_kit/interiors/rooms/two_sided_props.json"
const LIMIT := 0.02
const PX := 160
var vp: SubViewport
var cam: Camera3D
var vp2: SubViewport
var cam2: Camera3D

func _init() -> void: _run.call_deferred()

func _run() -> void:
	var check := OS.get_cmdline_user_args().has("--check")
	var listed := {}
	if FileAccess.file_exists(LIST):
		var lv: Variant = JSON.parse_string(FileAccess.get_file_as_string(LIST))
		if lv is Dictionary: listed = (lv as Dictionary).get("props", {})
	# every prop the rooms use: its mesh, whether its room material is two-sided, any mirrored placement
	var props := {}      # base -> {mesh, two, mirrored, rooms}
	# --check: the rooms the game opens (interiors/assignment_chains.json); the list is measured over every room
	var open := {}
	var ch: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://map_dc/coronado/city_kit/interiors/assignment_chains.json"))
	for r0: Dictionary in ((ch as Dictionary).get("rooms", []) if ch is Dictionary else []): open[String(r0.get("built", r0.id))] = true
	for f in DirAccess.get_files_at(ROOMS):
		if not f.ends_with(".scn"): continue
		if check and not open.has(f.get_basename()): print("SIDES %s: not a place the game opens, not checked" % f.get_basename()); continue
		var rn: Node = (load(ROOMS + f) as PackedScene).instantiate()
		for grp in ["Props", "Goods"]:
			var pn := rn.get_node_or_null(grp)
			if pn == null: continue
			for mmi in pn.get_children():
				if not (mmi is MultiMeshInstance3D) or (mmi as MultiMeshInstance3D).multimesh == null or (mmi as MultiMeshInstance3D).multimesh.mesh == null: continue
				var mm := (mmi as MultiMeshInstance3D).multimesh
				var base := String(mmi.name)
				var mt: Material = (mmi as MultiMeshInstance3D).material_override if (mmi as MultiMeshInstance3D).material_override else mm.mesh.surface_get_material(0)
				var two := false
				if mt is ShaderMaterial and (mt as ShaderMaterial).shader: two = String((mt as ShaderMaterial).shader.resource_path).ends_with("_2s.gdshader")
				elif mt is BaseMaterial3D: two = (mt as BaseMaterial3D).cull_mode == BaseMaterial3D.CULL_DISABLED
				var mir := 0
				for i in mm.instance_count: if mm.get_instance_transform(i).basis.determinant() < 0.0: mir += 1
				if not props.has(base): props[base] = {"mesh": mm.mesh, "two": two, "mirrored": 0, "rooms": []}
				props[base].mirrored = int(props[base].mirrored) + mir
				(props[base].rooms as Array).append(f.get_basename())
		rn.free()
	print("SIDES %d kit props in the rooms" % props.size())
	# the stage: two transparent viewports drawn in the same frames (the software renderer's picture can lag the camera:
	# both lag alike), an orthographic camera fitted to each prop; A as the game draws it, B both sides
	var mk := func() -> Array:
		var v := SubViewport.new(); v.size = Vector2i(PX, PX); v.transparent_bg = true; v.own_world_3d = true
		v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(v)
		var c := Camera3D.new(); c.projection = Camera3D.PROJECTION_ORTHOGONAL; v.add_child(c); c.current = true
		var m := MeshInstance3D.new(); v.add_child(m)
		return [v, c, m]
	var A: Array = mk.call(); var B: Array = mk.call()
	vp = A[0]; cam = A[1]; vp2 = B[0]; cam2 = B[1]
	var mi: MeshInstance3D = A[2]; var mi2: MeshInstance3D = B[2]
	var m_back := StandardMaterial3D.new(); m_back.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m_back.cull_mode = BaseMaterial3D.CULL_BACK
	var m_both := StandardMaterial3D.new(); m_both.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m_both.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi2.material_override = m_both
	var out := {}
	var bad := 0; var unlisted := 0
	var keys := props.keys(); keys.sort()
	for base: String in keys:
		var p: Dictionary = props[base]
		var mesh: Mesh = p.mesh
		mi.mesh = mesh; mi2.mesh = mesh
		mi.material_override = m_both if bool(p.two) else m_back
		var ab := mesh.get_aabb()
		var c := ab.get_center(); var rad := maxf(ab.size.length() * 0.5, 0.05)
		for cc: Camera3D in [cam, cam2]: cc.size = rad * 2.1; cc.near = 0.01; cc.far = rad * 6.0
		var worst := 0.0; var worst_side := ""
		for el: float in [8.0, 50.0]:
			for k in 8:
				var yaw := deg_to_rad(45.0 * k); var pitch := deg_to_rad(el)
				var dir := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch))
				for cc: Camera3D in [cam, cam2]:
					cc.global_position = c + dir * rad * 3.0
					cc.look_at(c, Vector3.UP)
				for _i in 3: await RenderingServer.frame_post_draw
				var a := vp.get_texture().get_image(); var b := vp2.get_texture().get_image()
				var cov := 0; var hole := 0
				for y in PX:
					for x in PX:
						var ib := b.get_pixel(x, y).a > 0.5
						if not ib: continue
						cov += 1
						if a.get_pixel(x, y).a <= 0.5: hole += 1
				var fr := float(hole) / maxf(1.0, float(cov))
				if fr > worst: worst = fr; worst_side = "%s, %d deg up" % [["+Z (front)", "+Z+X", "+X", "-Z+X", "-Z (back)", "-Z-X", "-X", "+Z-X"][k], int(el)]
		var one := worst > LIMIT
		var mirrored := int(p.mirrored)
		print("SIDES %-44s worst %5.1f %% see-through from %-22s (game material: %s)%s%s" % [base, worst * 100.0, worst_side, "two-sided" if bool(p.two) else "one-sided",
			"  ONE-SIDED" if one else "", ("  MIRRORED x%d" % mirrored) if mirrored > 0 else ""])
		if one: out[base] = snappedf(worst, 0.001); bad += 1
		if (one and not listed.has(base)) or mirrored > 0: unlisted += 1
	if check:
		print("SIDES %d one-sided as the rooms draw them; %d not in the two-sided list or mirrored" % [bad, unlisted])
		# after the fix the rooms draw the listed ones two-sided: then their "game material" above reads two-sided, 0 %
		print("RESULT %s" % ("PASS" if bad == 0 else "FAIL"))
		quit(0 if bad == 0 else 1); return
	var f2 := FileAccess.open(LIST, FileAccess.WRITE)
	f2.store_string(JSON.stringify({"note": "made by tools/city/rooms/room_sides.gd: kit props built of single sheets, drawn two-sided in the rooms (PLAYTEST_R11 problem 18)", "limit": LIMIT, "props": out}, " "))
	f2.close()
	print("SIDES %d of %d props are one-sided as the game draws them: written to %s" % [bad, props.size(), LIST])
	quit()

