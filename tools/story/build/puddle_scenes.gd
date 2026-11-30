## The puddle's demo (art only): puddle_hat_demo.tscn: the puddle, the cap riding it on bone 'hat' (a BoneAttachment3D
## using the puddle's skeleton from outside, so no editable children are packed), an AnimationPlayer that starts
## puddle_idle. The ripple and the low glow are in puddle_mat.tres. Run with a real renderer (xvfb + vulkan).
extends SceneTree

const DIR := "res://assets/story/puddle/"

func _init() -> void:
	var r := Node3D.new(); r.name = "puddle_hat_demo"
	var p := (load(DIR + "puddle.glb") as PackedScene).instantiate() as Node3D
	p.name = "puddle"; r.add_child(p); p.owner = r
	var ba := BoneAttachment3D.new(); ba.name = "hat_socket"
	r.add_child(ba); ba.owner = r
	ba.use_external_skeleton = true
	ba.external_skeleton = NodePath("../puddle/puddle_rig/Skeleton3D")
	ba.bone_name = "hat"
	var hat := (load(DIR + "hat_cap.glb") as PackedScene).instantiate() as Node3D
	hat.name = "hat"; ba.add_child(hat); hat.owner = r
	var ap := AnimationPlayer.new(); ap.name = "start"; r.add_child(ap); ap.owner = r
	var lib := AnimationLibrary.new(); var a := Animation.new(); a.length = 0.1
	var k := a.add_track(Animation.TYPE_ANIMATION); a.track_set_path(k, NodePath("puddle/AnimationPlayer"))
	a.animation_track_insert_key(k, 0.0, "puddle_idle")
	lib.add_animation("puddle_idle", a); ap.add_animation_library("", lib); ap.autoplay = "puddle_idle"
	var ps := PackedScene.new(); ps.pack(r); ResourceSaver.save(ps, DIR + "puddle_hat_demo.tscn"); r.free()
	print("PUDDLE_SCENES done")
	quit()
