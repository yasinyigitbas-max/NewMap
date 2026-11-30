extends SceneTree
## Prints a saved room's recorded openings, entrances, floors and wall boxes (a helper for hand fixes):
##   godot --headless --path . -s res://tools/city/rooms/room_openings.gd -- --rooms=am_un_nw,ch_v_ne
func _init() -> void:
	for a in OS.get_cmdline_user_args():
		if not a.begins_with("--rooms="): continue
		for nm in a.trim_prefix("--rooms=").split(","):
			var r: Node = (load("res://map_dc/coronado/city_kit/interiors/rooms/%s.scn" % nm) as PackedScene).instantiate()
			print("== %s floors %s" % [nm, str(r.get_meta(&"floors", []))])
			print("   entrances %s" % str(r.get_meta(&"entrances", [])))
			for o: Array in r.get_meta(&"openings", []): print("   opening %s at %.2f  %.2f..%.2f  y %.2f..%.2f  %s" % [o[0], o[1], o[2], o[3], o[4], o[5], o[6]])
			r.free()
	quit()
