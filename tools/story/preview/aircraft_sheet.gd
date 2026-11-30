## The aircraft's preview pictures: each zeppelin from both sides (the ad reads on both), the tiers, the jet.
extends SceneTree

const L := preload("res://tools/story/preview/sheet_lib.gd")
const DIR := "res://assets/story/aircraft/"
var S

func _initialize() -> void:
	_run.call_deferred()

var placed: Array[Node3D] = []

func _put(file: String, pos: Vector3) -> Node3D:
	var n := (load(DIR + file) as PackedScene).instantiate() as Node3D
	S.root.add_child(n); n.position = pos
	placed.append(n)
	return n

func _clear() -> void:
	for n in placed:
		if is_instance_valid(n):
			n.queue_free()
	placed.clear()
	await process_frame

func _run() -> void:
	S = L.new(self, Color(0.58, 0.72, 0.88))
	S.cam.far = 6000
	var out := L.arg("out", DIR + "preview")
	var a := _put("zeppelin_starducks_near.glb", Vector3.ZERO)
	for v: Array in [[100.0, 8.0, "Starducks, left side (1,244 tris)"], [-80.0, -12.0, "Starducks, right side, from below"], [200.0, 25.0, "from behind and above"]]:
		S.orbit(Vector3(0, 0, 0), 95.0, v[0], v[1])
		await S.shoot(v[2])
	a.queue_free()
	var b := _put("zeppelin_burgerkong_near.glb", Vector3.ZERO)
	for v: Array in [[75.0, -8.0, "Burger Kong, from the street (below)"], [-100.0, 5.0, "Burger Kong, right side"]]:
		S.orbit(Vector3(0, 0, 0), 95.0, v[0], v[1])
		await S.shoot(v[2])
	b.queue_free()
	var y := 26.0
	for t: String in ["near", "mid", "far"]:
		_put("zeppelin_burgerkong_%s.glb" % t, Vector3(0, y, 0)); y -= 26.0
	S.orbit(Vector3(0, 0, 0), 170.0, 90.0, 4.0)
	await S.shoot("near / mid (564) / far (264)")
	await _clear()
	var j := _put("jet_navy_near.glb", Vector3.ZERO)
	for v: Array in [[60.0, 18.0, "Navy jet (620 tris), 3/4 front"], [-120.0, 25.0, "from behind: the burners"], [90.0, -30.0, "from below, NAVY on the side"]]:
		S.orbit(Vector3(0, 0, -0.5), 24.0, v[0], v[1])
		await S.shoot(v[2])
	await _clear()
	var x := -15.0
	for t: String in ["near", "mid", "far"]:
		_put("jet_navy_%s.glb" % t, Vector3(x, 0, 0)); x += 15.0
	S.orbit(Vector3(0, 0, 0), 62.0, 0.0, 70.0)
	await S.shoot("jet near / mid (470) / far (294)")
	S.save_sheet(out + "/aircraft.png", 3)
	quit()
