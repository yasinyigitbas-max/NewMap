## CPU cost of skinned birds (AnimationPlayer + Skeleton3D each) against the VAT flock (no per-frame CPU work).
## Cloud CPU, headless: animation and skeleton work only (no GPU skinning, no drawing). A relative number, not the
## phone's.   godot --headless --path <project> -s res://tools/story/bench/bird_bench.gd
extends SceneTree

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var ps := load("res://assets/story/birds/bird_pigeon.tscn") as PackedScene
	for n: int in [30, 300]:
		var holder := Node3D.new(); root.add_child(holder)
		var aps: Array[AnimationPlayer] = []
		var sks: Array[Skeleton3D] = []
		for i in n:
			var b := ps.instantiate() as Node3D
			b.position = Vector3(i % 20, 0, i / 20)
			holder.add_child(b)
			var ap := b.find_child("AnimationPlayer", true, false) as AnimationPlayer
			ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
			ap.play(["perch_idle", "peck", "flap", "glide"][i % 4])
			aps.append(ap)
			sks.append(b.find_child("Skeleton3D", true, false) as Skeleton3D)
		await process_frame
		var t0 := Time.get_ticks_usec()
		for f in 300:
			for ap in aps:
				ap.advance(1.0 / 60.0)
			for sk in sks:
				sk.force_update_all_bone_transforms()
		var ms := float(Time.get_ticks_usec() - t0) / 300.0 / 1000.0
		print("BENCH skinned birds=%d anim+skeleton ms/frame=%.3f (%.4f per bird)" % [n, ms, ms / n])
		holder.queue_free()
		await process_frame
	quit()
