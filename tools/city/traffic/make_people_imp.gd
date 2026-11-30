extends SceneTree
## THE FAR CROWD AS PICTURE CARDS (29 Nov; Yasin: "there are still triangle people in every pic", "make the tiers from
## scratch if necessary and make the triangle people disappear"). The old far figure (a ~700-triangle cut of each body,
## one colour a corner) is gone. Beyond the middle tier (~27 m: a person there is 20-40 px tall on the phone) every
## person is a CARD: a picture of his own Meshy body, rendered here from 8 directions round him in 8 frames of the walk,
## standing, sitting and crouching, and from above lying on his back and on his front. The crowd's shader
## (characters/meshy_imp/imp_person.gdshader) turns the card to the camera and picks the direction and the frame.
## Writes characters/meshy_imp/imp_albedo.png: one layer a body (the far table's bodies, in its order), CELL_W x CELL_H
## cells, COLS across: cell = pose * 8 + direction (poses 0-7 the walk, 8 standing, 9 sitting, 10 crouching), then the
## two lying cards (11, 12: one cell each, seen from above). A cell covers 1 m across and 2 m up from the feet (lying:
## 1 m across, 2 m along the body).
## Windowed (it renders):  xvfb-run -a godot --path . --rendering-method mobile -s res://tools/city/traffic/make_people_imp.gd
## then godot --headless --path . --import. Every number here is mine.
## (30 Nov, Yasin: "color variations in their clothes") with -- --mask it renders the same cards from the bodies' clothes
## masks instead (characters/meshy_clothes/<id>_clothes.png, tools/people/make_clothes_masks.py: G the top, B the
## bottoms) into characters/meshy_imp/imp_mask.png (imp_albedo.png is not touched); the crowd re-dyes the cards with it.
const NPC := "res://traversal/npc/"
const LIB := "res://traversal/character/library.res"
const FAR_META := "res://characters/meshy_far/rb_meta.json"
const OUT := "res://characters/meshy_imp/"
const CELL_W := 32
const CELL_H := 64
const COLS := 10
const DIRS := 8
const SS := 4      # rendered at 4x and shrunk (soft edges)

func _init() -> void: _run.call_deferred()

func _run() -> void:
	var mask_mode := "--mask" in OS.get_cmdline_user_args()
	var lib: AnimationLibrary = load(LIB)
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FAR_META)).get("donors", {})
	var ids: Array = meta.keys()
	ids.sort_custom(func(a, b): return float(meta[a].layer) < float(meta[b].layer))
	var cells := 11 * DIRS + 2
	var rows := ceili(float(cells) / COLS)
	var LW := COLS * CELL_W; var LH := rows * CELL_H
	# 8 viewports, one per direction, all looking at the same body; a 9th from above
	var world := World3D.new()
	var env := Environment.new(); env.background_mode = Environment.BG_CLEAR_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(1, 1, 1); env.ambient_light_energy = 1.0
	world.environment = env
	var vps: Array[SubViewport] = []
	for d in DIRS + 1:
		var vp := SubViewport.new(); vp.size = Vector2i(CELL_W * SS, CELL_H * SS); vp.transparent_bg = true
		vp.own_world_3d = false; vp.world_3d = world; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		root.add_child(vp)
		var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = 2.0; cam.near = 0.05; cam.far = 20.0
		vp.add_child(cam)
		if d < DIRS:
			var a := TAU * float(d) / DIRS
			cam.position = Vector3(sin(a) * 6.0, 1.0, cos(a) * 6.0)
			cam.look_at_from_position(cam.position, Vector3(0, 1.0, 0), Vector3.UP)
		else:      # from above, the card's up along the body's +z (head) ... lying cards
			cam.position = Vector3(0, 6.0, 0); cam.look_at_from_position(cam.position, Vector3.ZERO, Vector3(0, 0, -1))
		cam.current = true
		vps.append(vp)
	var holder := Node3D.new(); vps[0].add_child(holder)
	var stack: Array[Image] = []
	for id: String in ids:
		var layer := Image.create(LW, LH, false, Image.FORMAT_RGBA8); layer.fill(Color(0, 0, 0, 0))
		var body: Node3D = (load(NPC + id + ".scn") as PackedScene).instantiate()
		holder.add_child(body)
		# unlit: the card holds the picture's own colours; the game's shader lights it
		for mi: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
			var m := mi.get_active_material(0)
			if mask_mode:      # (the clothes mask as the picture, unlit: the card holds the mask's own values)
				var cm := Image.load_from_file(ProjectSettings.globalize_path("res://characters/meshy_clothes/%s_clothes.png" % id)) if FileAccess.file_exists("res://characters/meshy_clothes/%s_clothes.png" % id) else Image.create(8, 8, false, Image.FORMAT_RGB8)
				var u := StandardMaterial3D.new()
				u.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				u.albedo_texture = ImageTexture.create_from_image(cm)
				mi.material_override = u
				continue
			if m is BaseMaterial3D:
				var u := (m as BaseMaterial3D).duplicate() as BaseMaterial3D
				u.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				mi.material_override = u
		var skel: Skeleton3D = body.find_children("*", "Skeleton3D", true, false)[0]
		var ap := AnimationPlayer.new(); body.add_child(ap); ap.add_animation_library("", lib)
		var root_b := skel.find_bone("Root"); var hips := skel.find_bone("mixamorig_Hips")
		for pose in 13:
			var clip: String = "KM_Walk" if pose < 8 else ["Standing_Idle", "Sitting_Idle", "Crouching_Idle", "Standing_Idle", "Standing_Idle"][pose - 8]
			var an: Animation = lib.get_animation(clip)
			var t := an.length * float(pose) / 8.0 if pose < 8 else minf(1.0, an.length * 0.5)
			ap.play(clip); ap.seek(t, true); ap.pause()
			skel.force_update_all_bone_transforms()
			var gb := root_b if root_b >= 0 else hips
			var ro := (skel.transform * skel.get_bone_global_pose(gb)).origin
			body.position = Vector3(-ro.x, 0, -ro.z)
			body.rotation = Vector3.ZERO
			if pose >= 11:      # lying: on the back (11, face up) or front (12), seen from above, the head at the card's top
				var s := -1.0 if pose == 11 else 1.0
				body.rotation = Vector3(s * PI * 0.5, 0, 0)      # (back: the head goes to -z; front: to +z)
				body.position = Vector3(-ro.x, 0.2, 0.88 if pose == 11 else -0.88)
				var tc: Camera3D = vps[DIRS].get_child(0)
				tc.look_at_from_position(Vector3(0, 6.0, 0), Vector3.ZERO, Vector3(0, 0, -1) if pose == 11 else Vector3(0, 0, 1))
			await process_frame; await process_frame; await process_frame
			if pose < 11:
				for d in DIRS: _blit(layer, vps[d].get_texture().get_image(), pose * DIRS + d, LW)
			else:
				_blit(layer, vps[DIRS].get_texture().get_image(), 11 * DIRS + (pose - 11), LW)
		body.queue_free()
		await process_frame
		stack.append(layer)
		print("IMP ", id, " done")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	if mask_mode:      # (RGB, compressed without alpha: half the memory of the pictures)
		var tm := Image.create(LW, LH * stack.size(), false, Image.FORMAT_RGB8)
		for i in stack.size():
			var l := stack[i]; l.convert(Image.FORMAT_RGB8)
			tm.blit_rect(l, Rect2i(0, 0, LW, LH), Vector2i(0, LH * i))
		tm.save_png(ProjectSettings.globalize_path(OUT + "imp_mask.png"))
		var mi2 := FileAccess.open(OUT + "imp_mask.png.import", FileAccess.WRITE)
		mi2.store_string('[remap]\n\nimporter="2d_array_texture"\ntype="CompressedTexture2DArray"\n\n[deps]\n\nsource_file="%s"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=false\ncompress/lossy_quality=0.7\ncompress/uastc_level=0\ncompress/rdo_quality_loss=0.0\ncompress/hdr_compression=1\ncompress/channel_pack=0\nmipmaps/generate=true\nmipmaps/limit=-1\nslices/horizontal=1\nslices/vertical=%d\n' % [OUT + "imp_mask.png", stack.size()])
		mi2.close()
		print("IMP_MASK %d bodies -> %simp_mask.png" % [stack.size(), OUT])
		quit(0); return
	var tall := Image.create(LW, LH * stack.size(), false, Image.FORMAT_RGBA8)
	for i in stack.size(): tall.blit_rect(stack[i], Rect2i(0, 0, LW, LH), Vector2i(0, LH * i))
	tall.save_png(ProjectSettings.globalize_path(OUT + "imp_albedo.png"))
	var imp := FileAccess.open(OUT + "imp_albedo.png.import", FileAccess.WRITE)
	imp.store_string('[remap]\n\nimporter="2d_array_texture"\ntype="CompressedTexture2DArray"\n\n[deps]\n\nsource_file="%s"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=false\ncompress/lossy_quality=0.7\ncompress/uastc_level=0\ncompress/rdo_quality_loss=0.0\ncompress/hdr_compression=1\ncompress/channel_pack=0\nmipmaps/generate=true\nmipmaps/limit=-1\nslices/horizontal=1\nslices/vertical=%d\n' % [OUT + "imp_albedo.png", stack.size()])
	imp.close()
	var mf := FileAccess.open(OUT + "imp_meta.json", FileAccess.WRITE)
	mf.store_string(JSON.stringify({"bodies": ids, "cell": [CELL_W, CELL_H], "cols": COLS, "dirs": DIRS, "layer": [LW, LH]}, "\t")); mf.close()
	print("IMP_PEOPLE %d bodies, cards %dx%d px, %d a body, layers %dx%d" % [stack.size(), CELL_W, CELL_H, cells, LW, LH])
	quit(0)

func _blit(layer: Image, src: Image, cell: int, lw: int) -> void:
	src.convert(Image.FORMAT_RGBA8)
	src.resize(CELL_W, CELL_H, Image.INTERPOLATE_LANCZOS)
	var cx := (cell % COLS) * CELL_W; var cy := (cell / COLS) * CELL_H
	layer.blit_rect(src, Rect2i(0, 0, CELL_W, CELL_H), Vector2i(cx, cy))
