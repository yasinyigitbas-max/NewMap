extends SceneTree
## THE MIDDLE TIER OF THE CROWD (29 Nov, Yasin: "triangle people are still there. fix it for good. i just saw them snap
## into near people"). Between the full bodies (TravBody + the Meshy body, the nearest few) and the far figures (one
## table of ~700-triangle vertex-coloured poses, beyond ~25 m) every person is drawn as the SAME Meshy body, cut down by
## its whole mesh near (~5,100 triangles) and Godot's simplified level of ~LOW_TRIS triangles from ~25 m, with its
## OWN picture, and SKINNED on the GPU: the vertex shader (characters/meshy_mid/mid_person.gdshader) takes each corner's
## four bones from a table of the body's skin matrices, baked here for every frame of the walk, the jog and the standing
## loop and for the still poses (sitting, on the ground, lying). Everybody in the middle tier is ONE draw.
## Writes:
##   characters/meshy_mid/mid_people.bin   (zstd) the table: per body its vertices, its corners, its matrices per frame,
##                                          and its feet per walk / jog frame (to find the full body's phase at a hand-off)
##   characters/meshy_mid/tex/mid_albedo.jpg  the bodies' own pictures, MID_TEX px, one layer each (a 2D array)
## The bodies are the far table's, in its order (characters/meshy_far/rb_meta.json): the same walker is the same body
## in every tier. A tool: it measures and writes; nothing here runs in the game.
##   godot --headless --path . -s res://tools/city/traffic/make_people_mid.gd     then  godot --headless --path . --import
## Every number here is mine (not the study's).
const NPC := "res://traversal/npc/"
const LIB := "res://traversal/character/library.res"
const FAR_META := "res://characters/meshy_far/rb_meta.json"
const OUT := "res://characters/meshy_mid/"
const W := 512
const MID_TEX := 512
const LOW_TRIS := 1200
# the frames: [clip, frames, loop]; the still poses are one frame each
const CLIPS := [["KM_Walk", 24, true], ["KM_Run", 16, true], ["Standing_Idle", 16, true], ["Sitting_Idle", 1, false], ["Crouching_Idle", 1, false], ["Standing_Idle", 1, false], ["Standing_Idle", 1, false]]
# (5 and 6: the standing pose laid on its back and on its front, as the far table does: the lying clip is the old figure's)

func _init() -> void: _run.call_deferred()

func _run() -> void:
	var lib: AnimationLibrary = load(LIB)
	if lib == null: print("MID ERROR no clip library at ", LIB); quit(1); return
	for c: Array in CLIPS:
		if not lib.has_animation(String(c[0])): print("MID ERROR the library has no clip ", c[0]); quit(1); return
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FAR_META)).get("donors", {})
	var ids: Array = meta.keys()
	ids.sort_custom(func(a, b): return float(meta[a].layer) < float(meta[b].layer))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT + "tex"))
	var F := 0
	for c: Array in CLIPS: F += int(c[1])
	var bodies: Array = []
	var pics: Array[Image] = []
	for id: String in ids:
		var b := _body(id, lib, meta[id].g == "women")
		if b.is_empty(): print("MID ERROR body ", id, " could not be made: the table must hold every far body"); quit(1); return
		pics.append(b.pic)
		bodies.append(b)
	# the texture: row 0 = one texel per body (corners, first vertex row, first corner row, first matrix row: as half
	# floats, NOT exact past 2048; the shader takes them from its uniform `heads`, set from this file's numbers); then per
	# body its vertices (4 texels each), its corners (2 to a texel), its matrices (one row a frame, 3 texels a bone)
	var rows := 1
	for b: Dictionary in bodies:
		b.row_vert = rows; rows += ceili(b.nv * 4.0 / W)
		b.row_corner = rows; rows += ceili(ceilf(b.nc / 2.0) / W)
		b.row_corner2 = rows; rows += ceili(ceilf(b.nc2 / 2.0) / W)
		b.row_mat = rows; rows += ceili(F * b.nb * 3.0 / W)
		if b.nb * 3 > W: print("MID ERROR ", b.id, " has too many bones"); quit(1); return
	var H := rows
	var px := PackedFloat32Array(); px.resize(W * H * 4); px.fill(0.0)
	var most := 0; var most2 := 0
	for k in bodies.size():
		var b: Dictionary = bodies[k]
		most = maxi(most, int(b.nc)); most2 = maxi(most2, int(b.nc2))
		var o := k * 4
		px[o] = b.nc; px[o + 1] = b.row_vert; px[o + 2] = b.row_corner; px[o + 3] = b.row_mat
		var vt: PackedFloat32Array = b.vtex
		for q in vt.size(): px[b.row_vert * W * 4 + q] = vt[q]
		for pass_i in 2:
			var cr: PackedInt32Array = b.corners if pass_i == 0 else b.low
			var row0: int = int(b.row_corner) if pass_i == 0 else int(b.row_corner2)
			for c in cr.size():
				var t: int = row0 * W * 4 + (c / 2) * 4 + (c % 2) * 2
				px[t] = floorf(cr[c] / 1024.0); px[t + 1] = cr[c] % 1024
		var mt: PackedFloat32Array = b.mats
		for q in mt.size(): px[b.row_mat * W * 4 + q] = mt[q]
	var img := Image.create_from_data(W, H, false, Image.FORMAT_RGBAF, px.to_byte_array())
	img.convert(Image.FORMAT_RGBAH)
	var f := FileAccess.open_compressed(OUT + "mid_people.bin", FileAccess.WRITE, FileAccess.COMPRESSION_ZSTD)
	f.store_32(0x3244494D)      # "MID2": two corner lists a body (near, far)
	f.store_32(W); f.store_32(H); f.store_32(bodies.size()); f.store_32(F); f.store_32(most); f.store_32(most2)
	var at := 0
	for c: Array in CLIPS: f.store_32(at); f.store_32(int(c[1])); at += int(c[1])
	var walk: Animation = lib.get_animation("KM_Walk"); var jog: Animation = lib.get_animation("KM_Run")
	f.store_float(float(bodies[0].walk_m)); f.store_float(walk.length); f.store_float(float(bodies[0].jog_m)); f.store_float(jog.length); f.store_float(lib.get_animation("Standing_Idle").length)
	for b: Dictionary in bodies:
		f.store_pascal_string(String(b.id)); f.store_32(1 if b.female else 0); f.store_float(float(b.height))
		f.store_32(int(b.nv)); f.store_32(int(b.nc)); f.store_32(int(b.nb))
		f.store_32(int(b.row_vert)); f.store_32(int(b.row_corner)); f.store_32(int(b.row_mat))
		f.store_32(int(b.nc2)); f.store_32(int(b.row_corner2))
		var ft: PackedFloat32Array = b.feet
		f.store_32(ft.size())
		for q in ft.size(): f.store_float(ft[q])
	f.store_buffer(img.get_data()); f.close()
	var tall := Image.create(MID_TEX, MID_TEX * pics.size(), false, Image.FORMAT_RGBA8)
	for i in pics.size(): tall.blit_rect(pics[i], Rect2i(0, 0, MID_TEX, MID_TEX), Vector2i(0, MID_TEX * i))
	tall.save_jpg(ProjectSettings.globalize_path(OUT + "tex/mid_albedo.jpg"), 0.9)      # (a PNG of 24 photos is 12 MB in git)
	var imp := FileAccess.open(OUT + "tex/mid_albedo.jpg.import", FileAccess.WRITE)
	imp.store_string('[remap]\n\nimporter="2d_array_texture"\ntype="CompressedTexture2DArray"\n\n[deps]\n\nsource_file="%s"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=false\ncompress/lossy_quality=0.7\ncompress/uastc_level=0\ncompress/rdo_quality_loss=0.0\ncompress/hdr_compression=1\ncompress/channel_pack=0\nmipmaps/generate=true\nmipmaps/limit=-1\nslices/horizontal=1\nslices/vertical=%d\n' % [OUT + "tex/mid_albedo.jpg", pics.size()])
	imp.close()
	var tris := 0; var verts := 0; var tris2 := 0
	for b: Dictionary in bodies: tris += int(b.nc) / 3; verts += int(b.nv); tris2 += int(b.nc2) / 3
	print("MID_PEOPLE far level %d triangles a body on average (the most %d)" % [tris2 / bodies.size(), most2 / 3])
	print("MID_PEOPLE %d bodies, %d frames, %d triangles a body on average (the most %d), %d vertices a body; table %d x %d (%.2f MB as used); pictures %d px x %d" % [bodies.size(), F, tris / bodies.size(), most / 3, verts / bodies.size(), W, H, W * H * 8.0 / 1048576.0, MID_TEX, pics.size()])
	for b: Dictionary in bodies: print("MID_BODY %s %s tris %d far %d (of %d) verts %d bones %d height %.2f" % [b.id, "f" if b.female else "m", int(b.nc) / 3, int(b.nc2) / 3, int(b.tris0), int(b.nv), int(b.nb), float(b.height)])
	quit(0)

## one body: {id, female, height, nv, nc, nb, vtex (nv x 4 texels), corners (vertex per corner), mats (F x nb x 12),
## feet (per walk and jog frame: left foot minus right foot, skeleton space), pic, walk_m, jog_m, tris0}
func _body(id: String, lib: AnimationLibrary, fem: bool) -> Dictionary:
	if not ResourceLoader.exists(NPC + id + ".scn"): print("MID ", id, ": no scene"); return {}
	var root_n: Node3D = (load(NPC + id + ".scn") as PackedScene).instantiate()
	root.add_child(root_n)
	var sk_list := root_n.find_children("*", "Skeleton3D", true, false)
	var mis := root_n.find_children("*", "MeshInstance3D", true, false)
	if sk_list.is_empty() or mis.is_empty(): print("MID ", id, ": no skeleton or mesh"); root_n.queue_free(); return {}
	var skel: Skeleton3D = sk_list[0]
	var mi: MeshInstance3D = mis[0]
	var arr := mi.mesh.surface_get_arrays(0)
	var V: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]; var N: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]; var UV: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV]
	var BN = arr[Mesh.ARRAY_BONES]; var WT: PackedFloat32Array = arr[Mesh.ARRAY_WEIGHTS]
	var I0: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
	if BN == null or WT.is_empty(): print("MID ", id, ": no bones in the mesh"); root_n.queue_free(); return {}
	var per: int = BN.size() / V.size()
	# (29 Nov) the NEAR middle figure is the body's whole mesh (every simplified level tried left dark streaks where its
	# triangles were stretched across the picture's black gaps; seen at 3 m). The FAR middle figure (from about 25 m) is
	# Godot's own simplified level nearest LOW_TRIS: same vertices, same matrices, another list of corners; at that
	# distance a streak is under a pixel.
	var IX := I0
	# the far level: Godot's own simplified level nearest LOW_TRIS (the Meshy meshes are open and cut into many picture
	# islands: no simplifier tried went much under 3,000 without breaking them; 29 Nov)
	var im := ImporterMesh.new()
	var a2 := []; a2.resize(Mesh.ARRAY_MAX)
	a2[Mesh.ARRAY_VERTEX] = V; a2[Mesh.ARRAY_NORMAL] = N; a2[Mesh.ARRAY_TEX_UV] = UV; a2[Mesh.ARRAY_INDEX] = I0
	im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a2)
	im.generate_lods(25.0, 60.0, [])
	var LX := I0
	var lbest := 1 << 30
	for l in im.get_surface_lod_count(0):
		var li: PackedInt32Array = im.get_surface_lod_indices(0, l)
		if li.size() >= 3 and absi(li.size() / 3 - LOW_TRIS) < lbest: lbest = absi(li.size() / 3 - LOW_TRIS); LX = li
	# only the vertices the kept triangles use, numbered anew
	var remap := {}; var order := PackedInt32Array()
	var corners := PackedInt32Array(); corners.resize(IX.size())
	for c in IX.size():
		var v := IX[c]
		if not remap.has(v): remap[v] = order.size(); order.append(v)
		corners[c] = remap[v]
	var low := PackedInt32Array(); low.resize(LX.size())
	for c in LX.size():
		var v := LX[c]
		if not remap.has(v): remap[v] = order.size(); order.append(v)
		low[c] = remap[v]
	var nv := order.size()
	# the skin: bind i -> bone, its bind pose
	var skin: Skin = mi.skin
	var binds: Array = []
	for i in skin.get_bind_count():
		var bb := skin.get_bind_bone(i)
		if bb < 0: bb = skel.find_bone(skin.get_bind_name(i))
		binds.append([bb, skin.get_bind_pose(i)])
	var nb := binds.size()
	# the vertices: position, normal, picture place, four strongest bones and their weights (summing to 1)
	var vtex := PackedFloat32Array(); vtex.resize(nv * 16)
	for n in nv:
		var v := order[n]
		var p := V[v]; var nn := N[v]; var uv := UV[v]
		var pairs: Array = []
		for k in per: if WT[v * per + k] > 0.0: pairs.append([WT[v * per + k], int(BN[v * per + k])])
		pairs.sort_custom(func(x, y): return x[0] > y[0])
		var bi := [0, 0, 0, 0]; var bw := [0.0, 0.0, 0.0, 0.0]; var s := 0.0
		for k in mini(4, pairs.size()): bi[k] = pairs[k][1]; bw[k] = pairs[k][0]; s += bw[k]
		if s <= 0.0: bw[0] = 1.0; s = 1.0
		var o := n * 16
		vtex[o] = p.x; vtex[o + 1] = p.y; vtex[o + 2] = p.z; vtex[o + 3] = uv.x
		vtex[o + 4] = nn.x; vtex[o + 5] = nn.y; vtex[o + 6] = nn.z; vtex[o + 7] = uv.y
		for k in 4: vtex[o + 8 + k] = bi[k]; vtex[o + 12 + k] = bw[k] / s
	var ap := AnimationPlayer.new(); root_n.add_child(ap); ap.add_animation_library("", lib)
	var root_b := skel.find_bone("Root"); var hips := skel.find_bone("mixamorig_Hips")
	var lf := skel.find_bone("mixamorig_LeftFoot"); var rf := skel.find_bone("mixamorig_RightFoot")
	var F := 0
	for c: Array in CLIPS: F += int(c[1])
	var mats := PackedFloat32Array(); mats.resize(F * nb * 12)
	var feet := PackedFloat32Array()
	var height := 1.8
	var walk_m := 1.45; var jog_m := 2.4
	var fi := 0
	for ci in CLIPS.size():
		var clip: String = CLIPS[ci][0]; var nf: int = CLIPS[ci][1]
		var an: Animation = lib.get_animation(clip)
		# the clip's travel (the Root bone's, or the hips' when there is none) is taken out: the crowd moves the figure
		var start := Vector3.ZERO; var travel := Vector3.ZERO
		for j in nf:
			var t := an.length * float(j) / float(nf) if nf > 1 else minf(1.0, an.length * 0.5)
			ap.play(clip); ap.seek(t, true); ap.pause()
			skel.force_update_all_bone_transforms()
			var gb := root_b if root_b >= 0 else hips
			var ro := (skel.transform * skel.get_bone_global_pose(gb)).origin if gb >= 0 else Vector3.ZERO
			var shift := Vector3(-ro.x, 0, -ro.z) if nf > 1 or root_b >= 0 else Vector3.ZERO
			if ci == 0 and j == 0 and root_b >= 0:
				ap.seek(an.length - 0.0001, true); skel.force_update_all_bone_transforms()
				var e := (skel.transform * skel.get_bone_global_pose(root_b)).origin
				ap.seek(0.0, true); skel.force_update_all_bone_transforms()
				walk_m = Vector2(e.x - ro.x, e.z - ro.z).length()
			if ci == 1 and j == 0 and root_b >= 0:
				ap.seek(an.length - 0.0001, true); skel.force_update_all_bone_transforms()
				var e2 := (skel.transform * skel.get_bone_global_pose(root_b)).origin
				ap.seek(0.0, true); skel.force_update_all_bone_transforms()
				jog_m = Vector2(e2.x - ro.x, e2.z - ro.z).length()
			if ci == 0 or ci == 1:
				var d := skel.get_bone_global_pose(lf).origin - skel.get_bone_global_pose(rf).origin
				feet.append(d.x); feet.append(d.y); feet.append(d.z)
			var lie := Transform3D()
			if ci == 5 or ci == 6:      # the standing figure laid on its back (5) or front (6), on the ground
				var s := -1.0 if ci == 5 else 1.0
				lie = Transform3D(Basis(Vector3(1, 0, 0), s * PI * 0.5), Vector3.ZERO)      # (y' = -s z, z' = s y: as the far table)
			var M: Array[Transform3D] = []
			for bd: Array in binds: M.append(lie * Transform3D(Basis(), shift) * skel.transform * skel.get_bone_global_pose(int(bd[0])) * (bd[1] as Transform3D))
			if ci == 5 or ci == 6 or ci == 2:      # the lowest skinned point: lying, set on the ground; standing, the height
				var lo := 1e9; var hi := -1e9
				for n in range(0, nv, 3):
					var p := _skin(vtex, n, M)
					lo = minf(lo, p.y); hi = maxf(hi, p.y)
				if ci == 2 and j == 0: height = hi
				if ci >= 5:
					for b in M.size(): M[b] = Transform3D(Basis(), Vector3(0, 0.02 - lo, 0)) * M[b]
			for b in nb:
				var m: Transform3D = M[b]; var o := (fi * nb + b) * 12
				for r in 3:
					mats[o + r * 4] = m.basis.x[r]; mats[o + r * 4 + 1] = m.basis.y[r]; mats[o + r * 4 + 2] = m.basis.z[r]; mats[o + r * 4 + 3] = m.origin[r]
			fi += 1
	# its picture
	var pic := Image.create(MID_TEX, MID_TEX, false, Image.FORMAT_RGBA8); pic.fill(Color(0.5, 0.5, 0.5))
	var mat := mi.get_active_material(0)
	if mat is BaseMaterial3D and (mat as BaseMaterial3D).albedo_texture:
		var src := (mat as BaseMaterial3D).albedo_texture.get_image()
		if src.is_compressed(): src.decompress()
		src.convert(Image.FORMAT_RGBA8); src.clear_mipmaps(); src.resize(MID_TEX, MID_TEX, Image.INTERPOLATE_LANCZOS); pic = _pad(src, UV, IX)
	else: print("MID ", id, ": no picture on its material (grey)")
	root_n.queue_free()
	return {"id": id, "female": fem, "height": height, "nv": nv, "nc": corners.size(), "nc2": low.size(), "low": low, "nb": nb, "vtex": vtex, "corners": corners, "mats": mats, "feet": feet, "pic": pic, "walk_m": walk_m, "jog_m": jog_m, "tris0": I0.size() / 3}

func _skin(vtex: PackedFloat32Array, n: int, M: Array[Transform3D]) -> Vector3:
	var o := n * 16
	var p := Vector3(vtex[o], vtex[o + 1], vtex[o + 2])
	var r := Vector3.ZERO
	for k in 4:
		var w := vtex[o + 12 + k]
		if w > 0.0: r += (M[int(vtex[o + 8 + k])] * p) * w
	return r

## The picture with its islands grown outwards (8 texels): Meshy's pictures are islands on black, and at this size, with
## mipmaps and the simplified mesh's seams, the black bled in as dark streaks (29 Nov, first pictures). Texels no kept
## triangle covers take the mean of their covered neighbours, ring by ring.
func _pad(img: Image, UV: PackedVector2Array, IX: PackedInt32Array) -> Image:
	var w := img.get_width(); var h := img.get_height()
	var cov := PackedByteArray(); cov.resize(w * h); cov.fill(0)
	for c in range(0, IX.size(), 3):
		var a := UV[IX[c]] * Vector2(w, h); var b := UV[IX[c + 1]] * Vector2(w, h); var d := UV[IX[c + 2]] * Vector2(w, h)
		var x0 := clampi(floori(minf(a.x, minf(b.x, d.x))) - 1, 0, w - 1); var x1 := clampi(ceili(maxf(a.x, maxf(b.x, d.x))) + 1, 0, w - 1)
		var y0 := clampi(floori(minf(a.y, minf(b.y, d.y))) - 1, 0, h - 1); var y1 := clampi(ceili(maxf(a.y, maxf(b.y, d.y))) + 1, 0, h - 1)
		var den := (b.y - d.y) * (a.x - d.x) + (d.x - b.x) * (a.y - d.y)
		if absf(den) < 1e-9: continue
		for y in range(y0, y1 + 1):
			for x in range(x0, x1 + 1):
				var px := Vector2(x + 0.5, y + 0.5)
				var l1 := ((b.y - d.y) * (px.x - d.x) + (d.x - b.x) * (px.y - d.y)) / den
				var l2 := ((d.y - a.y) * (px.x - d.x) + (a.x - d.x) * (px.y - d.y)) / den
				var l3 := 1.0 - l1 - l2
				if l1 >= -0.08 and l2 >= -0.08 and l3 >= -0.08: cov[y * w + x] = 1
	var data := img.get_data()      # RGBA8
	for ring in 8:
		var add := PackedInt32Array()
		var col := PackedInt32Array()
		for y in h:
			for x in w:
				var i := y * w + x
				if cov[i] != 0: continue
				var r := 0; var g := 0; var bb := 0; var n := 0
				for o: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					var xx := x + o.x; var yy := y + o.y
					if xx < 0 or yy < 0 or xx >= w or yy >= h: continue
					var j := yy * w + xx
					if cov[j] == 0: continue
					r += data[j * 4]; g += data[j * 4 + 1]; bb += data[j * 4 + 2]; n += 1
				if n > 0: add.append(i); col.append(r / n); col.append(g / n); col.append(bb / n)
		for q in add.size():
			var i := add[q]
			data[i * 4] = col[q * 3]; data[i * 4 + 1] = col[q * 3 + 1]; data[i * 4 + 2] = col[q * 3 + 2]; data[i * 4 + 3] = 255
			cov[i] = 1
	return Image.create_from_data(w, h, false, Image.FORMAT_RGBA8, data)
