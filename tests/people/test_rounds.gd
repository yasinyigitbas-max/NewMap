extends SceneTree
## The rounds (30 Nov; C++: Crowd::JOBS in native/src/ped_goals.cpp, CityCrowd::clip_of A_WORK / A_PERFORM), headless:
##   godot --headless --fixed-fps 60 --path . -s res://tests/people/test_rounds.gd
## Yasin, 30 Nov: "make sure ... those npcs play animations of their actions". With the street life on (local_peds) and
## the work spots of spots.bin, one person of each round is set down at work at the spot of his round nearest the centre
## (CityCrowd.place_round), the camera goes to him, and his animated body is watched for six seconds: it must be his, and
## play the clips of his work (every clip asked for must be one the crowd's library has: a missing clip leaves the old
## one playing, so a wrong or missing name shows here). Also printed: which body the cast gave him.
## Needs res://traversal/ (bash tools/traversal/sync_to_game.sh) and map_dc/coronado/city_kit/traffic/spots.bin.

const ROUNDS := {
	"hobo": ["Chest_Open", "Interact", "Idle_LookAround_Loop", "PickUp_Kneeling"],
	"sweeper": ["Chest_Open", "PickUp_Table", "Interact"],
	"dancer": ["Dance_Loop", "BackFlip", "KipUp", "Celebration"],
	"mime": ["Surprise", "Counter_Show", "Idle_Rock", "Idle_Paper", "Idle_Scissors", "Idle_No_Loop"],
	"courier": ["Interact"],
	"postman": ["Interact"],
	"lifeguard": ["Idle_Rail_Loop", "Idle_Rail_Call", "Idle_LookAround_Loop"],
	"gardener": ["Farm_Watering"],
	"parent": ["Idle_FoldArms_Loop", "Idle_LookAround_Loop", "Idle_Loop"],
	"mechanic": ["Fixing_Kneeling", "PickUp_Kneeling", "Interact", "x/wait_smoke"],
	"worker": ["PickUp_Table", "Interact"],
	"vendor": ["x/seller", "Counter_Idle_Loop", "Counter_Show", "Counter_Give"],
	"guard": ["Idle_FoldArms_Loop", "Idle_LookAround_Loop", "Idle_Loop"],
	"attendant": ["Interact", "Idle_FoldArms_Loop", "Idle_LookAround_Loop"],
	"tourist": ["Idle_Lantern_Loop", "x/g_point", "Idle_LookAround_Loop"],
	"beggar": ["GroundSit_Idle_Loop", "GroundSit_Ask_Loop", "GroundSit_Thanks_Loop", "GroundSit_Enter"],
	"lineman": ["Idle_LookAround_Loop", "Fixing_Kneeling", "Interact", "Idle_Rail_Call", "PickUp_Kneeling"],
	"sewer": ["Fixing_Kneeling", "PickUp_Kneeling", "Crouch_Idle_Loop"],
	"painter": ["Fixing_Kneeling", "PickUp_Kneeling"],
	"grounds": ["Farm_Watering", "Farm_PlantSeed", "Farm_Harvest", "Farm_ScatteringSeeds"],
	"ranter": ["Counter_Angry", "x/g_angry", "x/g_point", "Idle_No_Loop", "Idle_Talking_Loop"],
	"windows": ["Interact", "Idle_LookAround_Loop"],
	"smoker": ["x/wait_smoke", "x/wait_bored"],
	"flyer": ["Counter_Give", "Counter_Show", "x/seller"],
	"missionary": ["Idle_Talking_Loop", "x/g_ask", "Counter_Show", "x/g_point"],
	"patrol": ["Idle_LookAround_Loop", "Idle_FoldArms_Loop", "Idle_Loop"],
}
# (30 Nov night, Yasin: "match the correct routines with the correct looks") the cast's tag each round's body must carry
# (characters/meshy_far/npc_roles.json, made by tools/city/traffic/make_npc_roles.py)
const LOOK := { "hobo": "job_hobo", "beggar": "job_beggar", "sweeper": "job_sweeper", "windows": "job_sweeper", "dancer": "job_dancer",
	"mime": "job_mime", "courier": "job_courier", "postman": "job_courier", "lifeguard": "job_lifeguard", "gardener": "job_elderly",
	"parent": "job_parent", "mechanic": "job_mechanic", "attendant": "job_mechanic", "worker": "job_worker", "lineman": "job_worker",
	"sewer": "job_worker", "painter": "job_worker", "grounds": "job_worker", "vendor": "job_vendor", "guard": "job_guard",
	"tourist": "job_tourist", "ranter": "job_rough", "smoker": "job_staff", "flyer": "job_student", "missionary": "job_office",
	"patrol": "police" }
var roles := {}
const HOUR := { "gardener": 8.5, "windows": 9.0, "lineman": 11.5 }      # (his hours: 7-10 and 17-20; everybody else is at work at 11:30 on a Wednesday)

var crowd: Node
var cam: Camera3D
var floor_: StaticBody3D
var names: Array = []
var k := -1
var who := -1
var at := Vector3.ZERO
var t := 0.0
var t0 := 0.0
var fails := 0
var played := {}
var drawn := {}      # (30 Nov night) the body models drawn for him: they must be his cast's body (Yasin: "match the correct routines with the correct looks")

func _initialize() -> void:
	if not ClassDB.class_exists(&"CityCrowd"):
		print("ROUNDS ERROR the native module is not built: run  bash native/build.sh"); print("RESULT FAIL"); quit(1); return
	crowd = ClassDB.instantiate(&"CityCrowd")
	crowd.set(&"max_people", 120); crowd.set(&"hour", 11.5); crowd.set(&"near_max", 8)
	crowd.set_meta(&"local_peds", true)
	if crowd.has_method(&"set_weekday"): crowd.call(&"set_weekday", 2)
	root.add_child(crowd)
	if ResourceLoader.exists("res://traversal/character/library.res"): crowd.call(&"set_trav_people", true)      # (the new bodies, as in the game)
	cam = Camera3D.new(); cam.position = Vector3(0, 40, -620); cam.rotation_degrees = Vector3(-90, 0, 0); root.add_child(cam); cam.current = true
	floor_ = StaticBody3D.new(); var cs := CollisionShape3D.new(); var sh := BoxShape3D.new()
	sh.size = Vector3(400, 2, 400); cs.shape = sh; floor_.add_child(cs); root.add_child(floor_)
	names = ROUNDS.keys()
	roles = JSON.parse_string(FileAccess.get_file_as_string("res://characters/meshy_far/npc_roles.json"))

func _check(ok: bool, what: String) -> void:
	if not ok: fails += 1
	print("ROUNDS %s: %s" % ["ok" if ok else "FAIL", what])

func _physics_process(delta: float) -> bool:
	if crowd == null: return true
	t += delta
	if k < 0:
		if t < 3.0: return false
		k = 0; who = -1
	if k >= names.size():
		print("RESULT %s" % ("PASS" if fails == 0 else "FAIL (%d)" % fails))
		quit(0 if fails == 0 else 1); return true
	var nm: String = names[k]
	if who < 0:
		crowd.set(&"hour", float(HOUR.get(nm, 11.5)))
		var d: Dictionary = crowd.call(&"place_round", Vector3(0, 0, -600), nm)
		if d.is_empty(): _check(false, "%s: no spot of his round with room" % nm); k += 1; return false
		who = int(d.id); at = d.at; t0 = t; played = {}; drawn = {}
		# (the camera a few metres off him, looking at him; the floor under him for the bodies' feet)
		cam.position = at + Vector3(0, 3.0, 7.0); cam.look_at(at + Vector3(0, 1.0, 0)); floor_.position = Vector3(at.x, at.y - 1.0, at.z)
		return false
	for nb: Dictionary in crowd.call(&"near_bodies"):
		if int(nb.walker) != who: continue
		var c := String(nb.clip).trim_prefix("ual/")
		if c != "": played[c] = int(played.get(c, 0)) + 1
		var m := String(nb.get("model", ""))
		if m != "": drawn[m] = int(drawn.get(m, 0)) + 1
	if t - t0 < 6.0: return false
	var want: Array = ROUNDS[nm]
	var good := 0
	var bad := PackedStringArray()
	for c: String in played:
		if c in want: good += int(played[c])
		else: bad.append(c)
	var cast := String(crowd.call(&"get_cast_of", who)) if crowd.has_method(&"get_cast_of") else "?"
	_check(good > 0, "%s at (%.0f, %.0f), body %s, played %s%s" % [nm, at.x, at.z, cast, str(played.keys()), ("; not his: " + ", ".join(bad)) if not bad.is_empty() else ""])
	# his body as drawn: the cast's, and nobody else's, after the first second (a body set down may show the place's own for a moment)
	var wrong := PackedStringArray()
	for m: String in drawn:
		if m != cast: wrong.append("%s x%d" % [m, int(drawn[m])])
	_check(drawn.has(cast) and wrong.is_empty(), "%s is drawn in his round's body %s (drawn: %s)" % [nm, cast, str(drawn)])
	var role: Dictionary = roles.get(cast, {})
	_check(String(LOOK.get(nm, "")) in Array(role.get("where", [])), "%s has a body of his round: %s (%s)" % [nm, String(role.get("role", "?")), cast])
	crowd.call(&"remove_walker", who)
	who = -1; k += 1
	return false
