extends SceneTree
## Every building of every piece (29 Nov 2026, for the walk-in map: tools/city/rooms/walkin_map.py): piece, label, kit,
## position and yaw in the piece's frame -> interiors/city_buildings.json.
##   godot --headless --path . -s res://tools/city/rooms/list_city_buildings.gd
func _init() -> void:
	var out := []
	var D := "res://map_dc/coronado/city_kit/pieces/"
	for f in DirAccess.get_files_at(D):
		if not f.ends_with(".scn"): continue
		var ps := load(D + f) as PackedScene
		if ps == null: continue
		var n: Node = ps.instantiate()
		var b := n.get_node_or_null("Buildings")
		if b:
			for c in b.get_children():
				var k := String(c.get_meta("kit", ""))
				if true:
					var g: Vector3 = (n as Node3D).transform * (c as Node3D).position if n is Node3D else (c as Node3D).position
					out.append({"piece": f.get_basename(), "label": String(c.name), "kit": k, "pos": [(c as Node3D).position.x, (c as Node3D).position.y, (c as Node3D).position.z], "yaw": rad_to_deg((c as Node3D).rotation.y)})
		n.free()
	var fa := FileAccess.open(ProjectSettings.globalize_path("res://map_dc/coronado/city_kit/interiors/city_buildings.json"), FileAccess.WRITE)
	fa.store_string(JSON.stringify(out, " "))
	print("BUILDINGS ", out.size())
	quit()
