extends RefCounted
## Pictures from set viewpoints for a before / after pair (rig option --shots=FOLDER). The rig stands at each view
## by day and at night and saves <view>_<day|night>_<before|after>.jpg: "after" with --look=1, "before" with --look=0.
## Run it twice, once each (docs/LOOK_SKY.md has the commands). Pictures are 1640 x 720 (the phone's 720p picture).
## With a time of day (--look=golden) or a list (--presets=morning,noon,golden,dusk,night,overcast) it saves
## <view>_<preset>.jpg instead, every preset at each view (the cells are loaded once per view).
##   --views=name:x,z:yaw[:pitch];...   views of your own instead of the list (yaw 0 looks north (-Z), 90 east (+X))
##   --times=day | night                only one of the two
##   --hold=40                          frames to wait before a picture is taken
##   --hours=6,7.5,12   the running day's look at these hours (look job 2.1): <view>_h0600.jpg ...
##   --savemap                          also save the look's small sky map (look job 5) beside each picture
##   --fullsize                         keep the window's size (e.g. 2460 x 1080 to judge the upscaler) instead of 1640 x 720
##   --dists=10,25,40,80   (30 Nov, building LOD) per view: the facade straight ahead (a ray 6 m up along the view's yaw),
##                         then that facade from each distance (metres, back along the same line, eye 1.6 m over the
##                         ground there, looking at the facade 4 m up): <view>_d<dist>_<time>.jpg. A 5th view field
##                         (name:x,z:yaw:pitch:metres) puts the facade that far ahead instead of the ray (the rig makes
##                         collision only within 100 m)
##   --aim=4               the facade height those shots look at (metres over the ground at the camera)
##   --fov=56              the camera's field of view (the rig's is the driving camera's 74; on foot the game uses 56)
##   --png                 lossless .png instead of .jpg (to measure small differences between two runs)
## With --bldglod=0|1 (the building LOD switch) the file names end in _bldglod0 / _bldglod1.
## With --upscale=1 the file names end in _sgsr, with --glow=0 (and the look) in _glow0, --reflect=0 _refl0, --skylite=1 _lite.
## [name, x, z, yaw, pitch]: street level, eye 1.6 m over the road.
const VIEWS := [
	["centre", -6.0, -560.0, 0.0, 4.0],           # Amber Ave (west lane; the median has palms), looking north through 7th St (0, -600)
	["apartments", 215.0, -600.0, 90.0, 5.0],     # 7th St, looking east through the apartments junction (250, -600)
	["gritty", -600.0, -960.0, 0.0, 3.0],         # the gritty edge, looking north through its junction (-600, -1000)
	["waterfront", 535.0, 200.0, 75.0, 2.0]]      # the waterfront (570, 200)
const SIZE := Vector2i(1640, 720)

static func run(rig: Node, folder: String, args: PackedStringArray) -> void:
	var views: Array = VIEWS; var times: Array = [0.0, 1.0]; var hold := 40; var presets: Array = []; var hours: Array = []; var full := "--fullsize" in args
	var dists: Array = []; var aim := 4.0
	for a in args:
		if a.begins_with("--views="):
			views = []
			for q in a.trim_prefix("--views=").split(";", false):
				var f := q.split(":"); var xz := f[1].split_floats(",")
				views.append([f[0], xz[0], xz[1], float(f[2]) if f.size() > 2 else 0.0, float(f[3]) if f.size() > 3 else 3.0, float(f[4]) if f.size() > 4 else 0.0])
		if a == "--times=day": times = [0.0]
		if a == "--times=night": times = [1.0]
		if a.begins_with("--hold="): hold = int(a.trim_prefix("--hold="))
		if a.begins_with("--presets="): presets = Array(a.trim_prefix("--presets=").split(",", false))
		if a.begins_with("--hours="): hours = Array(a.trim_prefix("--hours=").split_floats(","))
		if a.begins_with("--dists="): dists = Array(a.trim_prefix("--dists=").split_floats(","))
		if a.begins_with("--aim="): aim = float(a.trim_prefix("--aim="))
		if a.begins_with("--fov="): rig.cam.fov = float(a.trim_prefix("--fov="))
	var lk := String(rig.opt.look)
	if presets.is_empty() and not (lk in ["0", "1"]): presets = [lk]
	if (not presets.is_empty() or not hours.is_empty()) and rig.look == null: rig._say("ERROR --presets needs the look (--look=1)"); return
	var dir := ProjectSettings.globalize_path(folder) if folder.begins_with("res://") or folder.begins_with("user://") else folder
	DirAccess.make_dir_recursive_absolute(dir)
	var tag := ("after_bloom" if int(rig.opt.bloom) == 1 else "after") if lk != "0" else "before"
	var conds: Array = []      # [file name part, preset or "", night]
	if not hours.is_empty():      # the running day at these hours (--hours=6,7.5,...): <view>_h0600.jpg
		for hh: float in hours: conds.append(["h%02d%02d" % [int(hh), int(round(fmod(hh, 1.0) * 60.0))], "@%f" % hh, 0.0])
	elif presets.is_empty():
		for n: float in times: conds.append(["%s_%s" % ["night" if n > 0.5 else "day", tag], "", n])
	else:
		for pr: String in presets: conds.append([pr + ("_bloom" if int(rig.opt.bloom) == 1 else ""), pr, 0.0])
	var tree := rig.get_tree()
	rig.hud.visible = false
	for v: Array in views:
		var p := Vector3(float(v[1]), 0.0, float(v[2]))
		var gy: float = await _stand(rig, p)
		var yaw := deg_to_rad(float(v[3])); var pitch := deg_to_rad(float(v[4]))
		var fwd := Vector3(sin(yaw) * cos(pitch), sin(pitch), -cos(yaw) * cos(pitch))
		if dists.is_empty():
			rig.cam.global_position = Vector3(p.x, gy + 1.6, p.z); rig.cam.look_at(rig.cam.global_position + fwd * 50.0)
			await _shoot(rig, conds, String(v[0]), dir, hold, full, lk, args)
			continue
		# the facade straight ahead, then that facade from each distance
		var fh := Vector3(sin(yaw), 0.0, -cos(yaw))
		await tree.physics_frame
		var from := Vector3(p.x, gy + 6.0, p.z)
		var fp := from + fh * float(v[5]) if v.size() > 5 and float(v[5]) > 0.0 else Vector3.ZERO
		if fp == Vector3.ZERO:
			var hit: Dictionary = rig.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + fh * 250.0, 0xFFFFFFEF))
			if not hit.has("position"): rig._say("ERROR no facade ahead of view %s" % v[0]); continue
			fp = hit.position
		rig._say("shot facade %s at (%.1f, %.1f, %.1f), %.1f m from the view" % [v[0], fp.x, fp.y, fp.z, Vector2(fp.x - p.x, fp.z - p.z).length()])
		for d: float in dists:
			var cp := Vector3(fp.x, 0.0, fp.z) - fh * d
			var gy2: float = await _stand(rig, cp)
			rig.cam.global_position = Vector3(cp.x, gy2 + 1.6, cp.z); rig.cam.look_at(Vector3(fp.x, gy2 + aim, fp.z))
			await _shoot(rig, conds, "%s_d%02d" % [v[0], int(d)], dir, hold, full, lk, args)
	rig._say("shots_done %s" % dir)

## stand at p: the cells in and the road under it found (the normal way in, not update_focus(p, true): since the 18 Nov
## streamer rewrite that path adds cells without their collision, docs/look_patches/streamer_now.md); the ground's height
static func _stand(rig: Node, p: Vector3) -> float:
	var tree := rig.get_tree()
	rig._g_hit = false; rig._g_at = p
	var gy := 0.0
	for i in 3000:                                     # until the cells are in and the road can be stood on
		rig.st.update_focus(p, false)
		await tree.physics_frame
		await tree.process_frame
		if rig.st.is_ready(p) and rig._g_hit: gy = rig._g_y; break
	for i in 4: await tree.physics_frame
	if rig._g_hit: gy = rig._g_y
	return gy

## the pictures of one camera place: every time of day asked for
static func _shoot(rig: Node, conds: Array, vname: String, dir: String, hold: int, full: bool, lk: String, args: PackedStringArray) -> void:
	var tree := rig.get_tree(); var vp := rig.get_viewport()
	for c: Array in conds:
		if String(c[1]).begins_with("@"): rig.look.cycle = 0.0; rig.look.preset = ""; rig.look.set_hour(float(String(c[1]).substr(1))); rig.st.set_night(rig.look.lights())
		elif String(c[1]) != "": rig.look.set_preset(String(c[1]))
		if not String(c[1]).begins_with("@"): rig._night(float(c[2]))
		var lit: float = rig.look.lights() if rig.look else float(c[2])
		rig.lights.update_lights(rig.cam.global_position, lit)
		for i in hold: await tree.process_frame
		await RenderingServer.frame_post_draw
		var img := vp.get_texture().get_image()
		if not full and img.get_size() != SIZE: img.resize(SIZE.x, SIZE.y, Image.INTERPOLATE_LANCZOS)
		img.convert(Image.FORMAT_RGB8)
		var sfx := ("_sgsr" if int(rig.opt.upscale) == 1 else "") + ("_glow0" if int(rig.opt.glow) == 0 and lk != "0" else "") + ("_blobs" if int(rig.opt.blobs) == 1 else "") + ("_wet" if float(rig.opt.wet) > 0.0 else "") + ("_sky0" if int(rig.opt.celestial) == 0 else "") + ("_sea0" if int(rig.opt.sea) == 0 and lk != "0" else "") + ("_" + String(rig.opt.weather) if String(rig.opt.weather) != "" else "") + ("_air" if int(rig.opt.air) == 1 else "") + ("_shadow0" if int(rig.opt.shadowtune) == 0 else "") + (("_cars" if int(rig.opt.carenv) == 1 else "_cars_env0") if int(rig.opt.cars) == 1 else "") + ("_refl0" if int(rig.opt.reflect) == 0 else "") + (("_lite" if int(rig.opt.skysheen) != 0 else "_lite_nosheen") if int(rig.opt.skylite) == 1 else "") + ("_bldglod%d" % int(rig.opt.bldglod) if int(rig.opt.bldglod) >= 0 else "")
		var path := dir.path_join("%s_%s%s.%s" % [vname, c[0], sfx, "png" if "--png" in args else "jpg"])
		if "--png" in args: img.save_png(path)
		else: img.save_jpg(path, 0.9)
		if "--savemap" in args and rig.look: rig.look.sky_map.get_texture().get_image().save_png(path.get_basename() + "_skymap.png")
		rig._say("shot %s look=%s draws=%d" % [path.get_file(), lk, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
