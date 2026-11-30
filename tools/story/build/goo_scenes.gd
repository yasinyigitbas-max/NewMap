## Goo's scenes (art only): goo.tscn (idle by default), goo_small.tscn (goo_low at spoon size), goo_tank_demo.tscn
## (the tank with Goo filling it). Run with a real renderer (xvfb + vulkan).
extends SceneTree

const DIR := "res://assets/story/goo/"

func _goo(root: Node, glb: String, clip: String) -> Node3D:
	var g := (load(DIR + glb) as PackedScene).instantiate() as Node3D
	g.name = "goo"
	root.add_child(g); g.owner = root
	root.set_editable_instance(g, true)
	(g.find_child("AnimationPlayer", true, false) as AnimationPlayer).autoplay = clip
	return g

func _save(root: Node, path: String) -> void:
	var ps := PackedScene.new(); ps.pack(root); ResourceSaver.save(ps, path); root.free()

func _init() -> void:
	var r := Node3D.new(); r.name = "goo_root"
	_goo(r, "goo.glb", "idle")
	_save(r, DIR + "goo.tscn")
	r = Node3D.new(); r.name = "goo_small"
	var g := _goo(r, "goo_low.glb", "idle"); g.scale = Vector3.ONE * 0.15
	_save(r, DIR + "goo_small.tscn")
	r = Node3D.new(); r.name = "goo_tank_demo"
	var t := (load(DIR + "goo_tank.glb") as PackedScene).instantiate() as Node3D
	t.name = "tank"; r.add_child(t); t.owner = r
	_goo(r, "goo.glb", "fill_tank")
	_save(r, DIR + "goo_tank_demo.tscn")
	print("GOO_SCENES done")
	quit()
