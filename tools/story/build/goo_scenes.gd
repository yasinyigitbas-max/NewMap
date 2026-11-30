## Goo's scenes (art only): goo_tank_demo.tscn (the tank, Goo in it, an AnimationPlayer that starts fill_tank).
## goo_small.tscn is written by write_inherited.py (run_goo.sh). Run with a real renderer (xvfb + vulkan).
extends SceneTree

const DIR := "res://assets/story/goo/"

func _init() -> void:
	var r := Node3D.new(); r.name = "goo_tank_demo"
	var t := (load(DIR + "goo_tank.glb") as PackedScene).instantiate() as Node3D
	t.name = "tank"; r.add_child(t); t.owner = r
	var g := (load(DIR + "goo.glb") as PackedScene).instantiate() as Node3D
	g.name = "goo"; r.add_child(g); g.owner = r
	var ap := AnimationPlayer.new(); ap.name = "start"; r.add_child(ap); ap.owner = r
	var lib := AnimationLibrary.new(); var a := Animation.new(); a.length = 3.0
	var k := a.add_track(Animation.TYPE_ANIMATION); a.track_set_path(k, NodePath("goo/AnimationPlayer"))
	a.animation_track_insert_key(k, 0.0, "fill_tank")
	lib.add_animation("fill_tank", a); ap.add_animation_library("", lib); ap.autoplay = "fill_tank"
	var ps := PackedScene.new(); ps.pack(r); ResourceSaver.save(ps, DIR + "goo_tank_demo.tscn"); r.free()
	print("GOO_SCENES done")
	quit()
