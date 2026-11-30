## The puddle's preview: melt (a capsule stands in for the person going down), the puddle with the cap riding it,
## reform, and the two hats.
extends SceneTree

const L := preload("res://tools/story/preview/sheet_lib.gd")
const DIR := "res://assets/story/puddle/"
var S

func _initialize() -> void:
	_run.call_deferred()

func at(n: Node, clip: String, t: float) -> void:
	var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
	ap.play(clip); ap.seek(maxf(t, 0.001), true); ap.pause()     # a seek to 0 right after play() does not update

func _run() -> void:
	S = L.new(self, Color(0.66, 0.70, 0.74))
	var out := L.arg("out", DIR + "preview")
	var fl := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(6, 0.02, 6); fl.mesh = bm; fl.position.y = -0.01
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.45, 0.44, 0.42); fl.material_override = fm; S.root.add_child(fl)
	var d := (load(DIR + "puddle_hat_demo.tscn") as PackedScene).instantiate() as Node3D
	S.root.add_child(d)
	var pud := d.get_node("puddle")
	var person := MeshInstance3D.new(); var cap := CapsuleMesh.new(); cap.radius = 0.2; cap.height = 1.75; person.mesh = cap
	var pm := StandardMaterial3D.new(); pm.albedo_color = Color(0.3, 0.45, 0.25); person.material_override = pm
	S.root.add_child(person)
	for t: float in [0.15, 0.5, 0.9, 1.5]:
		at(pud, "melt", t)
		var k := clampf(1.0 - t / 1.2, 0.0, 1.0)
		person.visible = k > 0.02
		person.scale = Vector3(1.0 + (1.0 - k) * 0.5, maxf(k, 0.02), 1.0 + (1.0 - k) * 0.5)
		person.position.y = 0.875 * person.scale.y
		S.orbit(Vector3(0, 0.3, 0), 3.0, 30.0, 25.0)
		await S.shoot("melt %.2fs (capsule = the person)" % t)
	person.visible = false
	for t: float in [0.0, 1.3, 2.6]:
		at(pud, "puddle_idle", t)
		S.orbit(Vector3(0, 0.05, 0), 1.9, 20.0 + t * 30.0, 32.0)
		await S.shoot("puddle_idle %.1fs, the hat rides it" % t)
	d.get_node("hat_socket").visible = false
	for t: float in [0.5, 1.0, 1.35]:
		at(pud, "reform", t)
		S.orbit(Vector3(0, 0.15, 0), 2.2, 30.0, 20.0)
		await S.shoot("reform %.2fs" % t)
	d.queue_free()
	for h: String in ["cap", "fedora"]:
		var hat := (load(DIR + "hat_%s.glb" % h) as PackedScene).instantiate() as Node3D
		S.root.add_child(hat)
		S.orbit(Vector3(0, 0.05, 0), 0.6, 35.0, 25.0)
		await S.shoot("hat_%s" % h)
		hat.queue_free()
	S.save_sheet(out + "/puddle.png", 4)
	quit()
