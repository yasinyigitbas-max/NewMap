## The same small room built twice, with the old kit indoor props and with the remakes (props/indoor_v2), shot from the
## same places. The rooms' prop shader at wear 0.2, a ceiling light, cream walls, no shadows (cloud renderer).
##   xvfb-run -a godot --path <project> --rendering-method mobile --rendering-driver vulkan --resolution 640x400 \
##     -s res://tools/story/preview/indoor_room_compare.gd -- --out=<png>
extends SceneTree

const L := preload("res://tools/story/preview/sheet_lib.gd")
const SH := preload("res://tools/story/preview/indoor_props_sheet.gd")
const OLD := "res://assets/coronado_kit/props/indoor/"
const NEW := "res://assets/coronado_kit/props/indoor_v2/"
var S
var sheet

# a café corner and a shop / office corner in one 8 x 6 m room: (prop, x, z, yaw); the room's door side is +Z
const LAYOUT := [
	["booth_bench", -3.2, -2.35, 0.0], ["restaurant_table", -3.2, -1.45, 0.0], ["booth_bench", -3.2, -0.55, 180.0],
	["booth_bench", -1.7, -2.35, 0.0], ["restaurant_table", -1.7, -1.45, 0.0], ["booth_bench", -1.7, -0.55, 180.0],
	["cafe_table", -2.6, 1.0, 0.0], ["cafe_chair", -2.6, 1.5, 180.0], ["cafe_chair", -2.6, 0.5, 0.0],
	["cafe_table", -1.2, 1.2, 0.0], ["cafe_chair", -1.2, 1.7, 180.0], ["side_chair", -1.7, 1.2, 90.0],
	["potted_plant", -3.6, 2.5, 0.0], ["indoor_bin", -0.3, 2.6, 0.0],
	["shop_counter", 1.6, -1.6, 180.0], ["cash_register", 1.3, -1.75, 0.0], ["drinks_fridge", 3.5, -2.55, 0.0],
	["bookcase", 2.4, -2.75, 0.0], ["display_table", 1.9, 0.6, 0.0], ["brochure_rack", 3.6, 1.6, -90.0],
	["waiting_bench", 2.3, 2.4, 180.0], ["office_desk", 0.2, -2.3, 0.0], ["office_chair", 0.2, -1.6, 180.0],
	["potted_plant", 3.6, 2.6, 0.0], ["side_chair", 0.9, 2.5, 180.0],
]

func _initialize() -> void:
	_run.call_deferred()

func room(origin: Vector3, root_dir: String) -> int:
	var tris := 0
	var wm := StandardMaterial3D.new(); wm.albedo_color = Color(0.86, 0.82, 0.74)
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.48, 0.42, 0.36)
	for b: Array in [[Vector3(0, -0.01, 0), Vector3(8.2, 0.02, 6.2), fm], [Vector3(0, 1.5, -3.05), Vector3(8.2, 3.0, 0.1), wm],
			[Vector3(-4.05, 1.5, 0), Vector3(0.1, 3.0, 6.2), wm], [Vector3(4.05, 1.5, 0), Vector3(0.1, 3.0, 6.2), wm]]:
		var mi := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = b[1]; mi.mesh = bm; mi.position = origin + b[0]
		mi.material_override = b[2]; S.root.add_child(mi)
	for l: Array in [[Vector3(-2, 2.8, 0), 1.6], [Vector3(2, 2.8, 0), 1.6]]:
		var o := OmniLight3D.new(); o.position = origin + l[0]; o.omni_range = 7.0; o.light_energy = l[1]; o.light_color = Color(1.0, 0.94, 0.84)
		S.root.add_child(o)
	for p: Array in LAYOUT:
		var f: String = SH.find_glb(root_dir, p[0])
		if f == "":
			f = SH.find_glb(OLD, p[0])
		var inst := (load(f) as PackedScene).instantiate() as Node3D
		S.root.add_child(inst); inst.position = origin + Vector3(p[1], 0, p[2]); inst.rotation_degrees.y = p[3]
		for mi: MeshInstance3D in inst.find_children("*", "MeshInstance3D", true, false):
			mi.material_override = sheet.room_mat(mi.mesh.surface_get_material(0))
			tris += (mi.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
	return tris

func _run() -> void:
	S = L.new(self, Color(0.2, 0.2, 0.22))
	sheet = SH.new()
	S.sun.light_energy = 0.25
	S.env.ambient_light_color = Color(0.9, 0.86, 0.80); S.env.ambient_light_energy = 0.6
	S.cam.fov = 62
	var t_old := room(Vector3(-20, 0, 0), OLD)
	var t_new := room(Vector3(20, 0, 0), NEW)
	for v: Array in [[Vector3(0.5, 1.65, 2.9), Vector3(-2.4, 0.7, -1.2), "café side"], [Vector3(-0.5, 1.65, 2.9), Vector3(2.0, 0.8, -1.5), "shop / office side"],
			[Vector3(-3.6, 1.2, 2.4), Vector3(-2.2, 0.6, -0.8), "booths, low"]]:
		for side: Array in [[-20.0, "old", t_old], [20.0, "new", t_new]]:
			S.look(v[0] + Vector3(side[0], 0, 0), v[1] + Vector3(side[0], 0, 0))
			await S.shoot("%s: %s props (%d tris in the room's props)" % [v[2], side[1], side[2]])
	S.save_sheet(L.arg("out", "res://room_compare.png"), 2)
	quit()
