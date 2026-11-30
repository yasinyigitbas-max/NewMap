extends SceneTree
## Every file the exported app will need is in it (30 Nov; build R8: the export left out interiors/rooms/door_swing.gd
## through the filter interiors/*.gd, and no walk-in room loaded on the phone). For every scene and resource the export
## keeps (export_presets.cfg: all resources but its exclude filters), each of its dependencies must not be excluded.
##   godot --headless --path . -s res://tests/city/check_export_deps.gd
## Prints EXPORTDEPS lines and "RESULT PASS" or "RESULT FAIL n" (n = files the app would miss).
const EXT := ["tscn", "scn", "tres", "res", "gdshader", "gd"]

var ex: PackedStringArray = []

func _excluded(p: String) -> bool:
	var q := p.trim_prefix("res://")
	for pat in ex: if q.matchn(pat): return true
	return false

func _walk(dir: String, out: Array) -> void:
	for f in DirAccess.get_files_at(dir):
		if f.get_extension() in EXT: out.append(dir.path_join(f))
	for d in DirAccess.get_directories_at(dir):
		if d.begins_with(".") or d in ["OUT", "addons"]: continue
		var sub := dir.path_join(d)
		if FileAccess.file_exists(sub.path_join(".gdignore")): continue
		_walk(sub, out)

func _initialize() -> void:
	var cfg := ConfigFile.new(); cfg.load("res://export_presets.cfg")
	ex = String(cfg.get_value("preset.0", "exclude_filter", "")).split(",", false)
	var files: Array = []
	_walk("res://", files)
	var kept := 0; var missing := {}
	for p: String in files:
		if _excluded(p): continue
		kept += 1
		for d: String in ResourceLoader.get_dependencies(p):
			var dp := d.get_slice("::", 2) if "::" in d else d
			if dp.begins_with("uid://"): dp = ResourceUID.get_id_path(ResourceUID.text_to_id(dp))
			if dp == "": continue
			if _excluded(dp): missing[dp] = p
	print("EXPORTDEPS %d files kept by the export, %d dependencies of theirs excluded" % [kept, missing.size()])
	for m in missing: print("EXPORTDEPS missing in the app: %s  (needed by %s)" % [m, missing[m]])
	print("RESULT %s" % ("PASS" if missing.is_empty() else "FAIL %d" % missing.size()))
	quit(0 if missing.is_empty() else 1)
