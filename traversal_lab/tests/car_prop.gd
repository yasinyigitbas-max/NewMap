extends Node3D
## A test car for the car-life tests (28 Nov 2026): one car id's marks from vehicles/car_marks.json (the game's data,
## read from the game's folder beside the lab), drawn as a few boxes, with its two front doors hinged where the marks
## put them. It answers what TravCar asks of a car: set_door / set_door_right (0..1), break_window, get_linear_velocity.
## A test prop, not game code (the game's car is CityCar). Car frame: +z forward, +x the car's left.

var model_id := "sakura"
var velocity := Vector3.ZERO
var door := [0.0, 0.0]
var door_most := [0.0, 0.0]      # the most each door was open (tests)
var windows_broken := 0
var _pivot: Array[Node3D] = []
var _marks := {}


func _init(id := "sakura") -> void:
	model_id = id


func _ready() -> void:
	var path := ProjectSettings.globalize_path("res://").path_join("../vehicles/car_marks.json")
	var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	_marks = all[model_id]
	set_meta(&"car_marks", _marks)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.25, 0.35, 0.55)
	var glass := StandardMaterial3D.new()
	glass.albedo_color = Color(0.6, 0.75, 0.85, 0.35)
	glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var dl: Dictionary = _marks["door_l"]
	var h: Array = dl["hinge"]
	var hw := float(h[0])
	var roof := float(_marks["roof"])
	# the body: a lower box to the door's bottom edge... a floor, a roof, a dash, the seats, the wheel (enough to see
	# where he is; the real car is the game's)
	var seat: Array = _marks["seat_hips"]
	var top := float(_marks["seat_top"])
	_box(Vector3(hw * 2.0, 0.25, 4.0), Vector3(0, float(_marks["floor"]) - 0.12, 0), mat)
	_box(Vector3(hw * 2.0, 0.06, 1.6), Vector3(0, roof, float(h[2]) - 0.9), mat)
	_box(Vector3(hw * 2.0, 0.35, 0.5), Vector3(0, float(seat[1]) + 0.25, float(h[2]) + 0.15), mat)
	for s in [1.0, -1.0]:
		_box(Vector3(0.5, top - float(_marks["floor"]), 0.5), Vector3(float(seat[0]) * s, (top + float(_marks["floor"])) * 0.5, float(seat[2])), mat)
		_box(Vector3(0.5, 0.6, 0.1), Vector3(float(seat[0]) * s, top + 0.3, float(_marks["seat_back_z"])), mat)
	var w: Array = _marks["wheel"]
	var ring := MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = float(_marks["wheel_r"]) - 0.02
	tm.outer_radius = float(_marks["wheel_r"])
	ring.mesh = tm
	ring.material_override = mat
	ring.position = Vector3(float(w[0]), float(w[1]), float(w[2]))
	ring.rotation_degrees = Vector3(70, 0, 0)
	add_child(ring)
	for s in 2:
		var d: Dictionary = _marks["door_l" if s == 0 else "door_r"]
		var hp: Array = d["hinge"]
		var pv := Node3D.new()
		pv.position = Vector3(float(hp[0]), float(hp[1]), float(hp[2]))
		add_child(pv)
		var panel := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.05, float(d["height"]), float(d["len"]))
		panel.mesh = bm
		panel.position = Vector3(0, 0, -float(d["len"]) * 0.5)
		panel.material_override = mat
		pv.add_child(panel)
		_pivot.append(pv)


func _box(size: Vector3, at: Vector3, m: Material) -> void:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.position = at
	mi.material_override = m
	add_child(mi)


func _swing(s: int, open: float) -> void:
	door[s] = open
	door_most[s] = maxf(door_most[s], open)
	if _pivot.size() > s:
		var most := float((_marks["door_l" if s == 0 else "door_r"] as Dictionary)["max_deg"])
		_pivot[s].rotation_degrees = Vector3(0, (-most if s == 0 else most) * open, 0)


func set_door(open: float) -> void:
	_swing(0, open)


func set_door_right(open: float) -> void:
	_swing(1, open)


func break_window(_side: int) -> void:
	windows_broken += 1


func get_linear_velocity() -> Vector3:
	return velocity


func _physics_process(dt: float) -> void:
	global_position += velocity * dt
