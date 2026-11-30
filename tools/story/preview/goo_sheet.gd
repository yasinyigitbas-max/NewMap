## Goo's preview pictures: the clips as a frame sheet (with a door stand-in for flow_under_door and the tank for
## fill_tank), the low version and spoon size.
##   xvfb-run -a godot --path <project> --rendering-method mobile --rendering-driver vulkan --resolution 320x320 \
##     -s res://tools/story/preview/goo_sheet.gd -- --out=res://assets/story/goo/preview
extends SceneTree

const L := preload("res://tools/story/preview/sheet_lib.gd")
const DIR := "res://assets/story/goo/"
var S

func _initialize() -> void:
	_run.call_deferred()

func at(n: Node, clip: String, t: float) -> void:
	var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
	ap.play(clip); ap.seek(maxf(t, 0.001), true); ap.pause()     # a seek to 0 right after play() does not update

func box(size: Vector3, pos: Vector3, col: Color) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = size; mi.mesh = bm; mi.position = pos
	var m := StandardMaterial3D.new(); m.albedo_color = col; mi.material_override = m
	S.root.add_child(mi)
	return mi

func _run() -> void:
	S = L.new(self, Color(0.66, 0.70, 0.74))
	var out := L.arg("out", DIR + "preview")
	var floor_ := box(Vector3(8, 0.02, 8), Vector3(0, -0.01, 0), Color(0.55, 0.52, 0.48))
	var g := (load(DIR + "goo.glb") as PackedScene).instantiate() as Node3D
	S.root.add_child(g)
	var shots := [["idle", 0.0, 0.0, "idle (wobbles)"], ["idle", 0.9, 35.0, "idle, 3/4"], ["squash_stretch", 0.2, 20.0, "squash"],
		["squash_stretch", 0.4, 20.0, "stretch"], ["hop", 0.38, 80.0, "hop (0.4 m root motion)"], ["split", 0.6, 25.0, "split 0.6 s"],
		["split", 2.0, 25.0, "split: five small Goos"], ["small_five", 0.3, 60.0, "five small Goos (loop)"]]
	for s: Array in shots:
		at(g, s[0], s[1])
		var far := 1.25 if String(s[0]).begins_with("split") or s[0] == "small_five" else 0.95
		var sk := g.find_child("Skeleton3D", true, false) as Skeleton3D
		sk.force_update_all_bone_transforms()
		var c := sk.global_transform * sk.get_bone_global_pose(sk.find_bone("root")).origin
		S.orbit(Vector3(c.x, 0.15 + c.y * 0.5, c.z), far, s[2], 18.0)
		await S.shoot("%s  %.1fs" % [s[3], s[1]])
	# the door: a slab with a 2 cm gap at the bottom, 0.55 m in front of Goo
	var door := box(Vector3(0.9, 2.05, 0.04), Vector3(0, 0.02 + 1.025, 0.55), Color(0.42, 0.30, 0.22))
	for t: float in [0.6, 1.3, 1.8, 2.4, 3.2]:
		at(g, "flow_under_door", t)
		S.orbit(Vector3(0, 0.1, 0.55), 2.1, 70.0, 22.0)
		await S.shoot("flow_under_door %.1fs (2 cm gap)" % t)
	door.queue_free()
	g.queue_free()
	var td := (load(DIR + "goo_tank_demo.tscn") as PackedScene).instantiate() as Node3D
	S.root.add_child(td)
	var table := box(Vector3(0.8, 0.04, 0.5), Vector3(0, -0.02, 0), Color(0.75, 0.76, 0.78))
	for t: float in [0.15, 0.45, 1.2, 3.0]:
		at(td.get_node("goo"), "fill_tank", t)
		S.orbit(Vector3(0, 0.15, 0), 1.0, 25.0, 20.0)
		await S.shoot("fill_tank %.2fs" % t)
	td.queue_free(); table.queue_free()
	var lo := (load(DIR + "goo_low.glb") as PackedScene).instantiate() as Node3D
	S.root.add_child(lo)
	at(lo, "idle", 0.0)
	S.orbit(Vector3(0, 0.15, 0), 0.95, 0.0, 18.0)
	await S.shoot("goo_low (264 tris)")
	lo.scale = Vector3.ONE * 0.15
	var spoon := box(Vector3(0.035, 0.004, 0.16), Vector3(0.0, 0.002, 0.0), Color(0.8, 0.8, 0.82))
	lo.position = Vector3(0, 0.004, -0.04)
	S.orbit(Vector3(0, 0.02, 0), 0.22, 30.0, 30.0)
	await S.shoot("spoon size (x0.15) on a spoon")
	S.save_sheet(out + "/goo_clips.png", 4)
	quit()
