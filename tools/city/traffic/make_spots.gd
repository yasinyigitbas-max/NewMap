extends SceneTree
## (30 Nov) Makes the work spots of the people with a day's round: map_dc/coronado/city_kit/traffic/spots.bin (in front
## of litter bins, trash carts and dumpsters; street performers' spots on wide busy pavements). The same C++ as the
## places (native/src/people_places.cpp, PeoplePlaces.build) reads the layout, the pieces and streets.bin; this saves
## only spots.bin, never places.bin. Read by CityCrowd when the people's street life is on (--localpeds).
##   godot --headless --path . -s res://tools/city/traffic/make_spots.gd
const OUT := "res://map_dc/coronado/city_kit/traffic/"

func _init() -> void:
	if not ClassDB.class_exists(&"PeoplePlaces"):
		print("SPOTS ERROR the native module is not built: run  bash native/build.sh"); quit(1); return
	var p: Object = ClassDB.instantiate(&"PeoplePlaces")
	var rep: PackedStringArray = p.build(OUT + "streets.bin", "res://map_dc/coronado/city_kit/city_grid_layout.json", "res://map_dc/coronado/city_kit/pieces/", "res://map_dc/coronado/city_kit/interiors/assignment_all.json")
	var keep: PackedStringArray = []
	for l in rep:
		print(l)
		if l.contains("work spots") or l.contains("read "): keep.append(l)
	if not p.save_spots(OUT + "spots.bin"): print("SPOTS ERROR cannot write spots.bin"); quit(1); return
	var f := FileAccess.open(OUT + "spots_report.txt", FileAccess.WRITE)
	f.store_string("\n".join(keep) + "\n"); f.close()
	quit(0)
