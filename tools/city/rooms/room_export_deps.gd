extends SceneTree
## EXPORT DEPENDENCIES OF THE ROOMS (30 Nov 2026, package C of reports/PLAYTEST_R11.md). On 29 Nov
## interiors/rooms/door_swing.gd was left out of the export by export_presets.cfg and no room loaded on the phone. This
## reads the export's filters from export_presets.cfg (every preset) and follows every dependency of every room the game
## can load: the merged rooms the bake / room merge write (runtime/rooms/*.scn: what CityRooms loads) and the rooms as
## built (interiors/rooms/*.scn: CityRooms' fallback when no merged copy exists), with their dependencies' dependencies.
## A dependency is MISSING from the export when an exclude filter matches its path (Godot's own matching: String.matchn,
## * crosses folders) and no include filter brings it back, or when the file is not there at all.
##   godot --headless --path . -s res://tools/city/rooms/room_export_deps.gd
## Output: "DEPS MISSING <room>: <path> (<why>)" per missing file, then "RESULT PASS|FAIL".
const PRESETS := "res://export_presets.cfg"
var excl: PackedStringArray = []
var incl: PackedStringArray = []
var seen := {}
var missing := 0

func _init() -> void:
	var cf := ConfigFile.new()
	if cf.load(PRESETS) != OK: print("DEPS no export_presets.cfg"); quit(2); return
	for sec in cf.get_sections():
		if not sec.begins_with("preset.") or sec.contains(".options"): continue
		print("DEPS preset %s: %s" % [sec, cf.get_value(sec, "name", "")])
		for f in String(cf.get_value(sec, "exclude_filter", "")).split(",", false): excl.append(f.strip_edges())
		for f in String(cf.get_value(sec, "include_filter", "")).split(",", false): incl.append(f.strip_edges())
	var scenes: Array = []
	for dir: String in ["res://map_dc/coronado/city_kit/runtime/rooms/", "res://map_dc/coronado/city_kit/interiors/rooms/"]:
		if not DirAccess.dir_exists_absolute(dir): print("DEPS %s: not there (no bake here)" % dir); continue
		for f in DirAccess.get_files_at(dir):
			if f.ends_with(".scn"): scenes.append(dir + f)
	for sp: String in scenes:
		_follow(sp, sp.get_file())
	print("DEPS %d room scenes, %d files followed, %d missing from the export" % [scenes.size(), seen.size(), missing])
	print("RESULT %s" % ("PASS" if missing == 0 else "FAIL"))
	quit(0 if missing == 0 else 1)

func _excluded(path: String) -> String:
	var p := path.trim_prefix("res://")
	for f in incl: if f != "" and p.matchn(f): return ""
	for f in excl: if f != "" and p.matchn(f): return f
	return ""

func _follow(path: String, room: String) -> void:
	if seen.has(path): return
	seen[path] = true
	var why := _excluded(path)
	if why != "": missing += 1; print("DEPS MISSING %s: %s (the export leaves out '%s')" % [room, path, why]); return
	if not ResourceLoader.exists(path) and not FileAccess.file_exists(path): missing += 1; print("DEPS MISSING %s: %s (no such file)" % [room, path]); return
	for d: String in ResourceLoader.get_dependencies(path):
		var dp := d.get_slice("::", 2) if d.contains("::") else d
		if dp.begins_with("uid://"): dp = ResourceUID.get_id_path(ResourceUID.text_to_id(dp))
		if dp == "": continue
		_follow(dp, room)
