extends Node
## Plays a staged scene as a film, or takes stills of its direction, without the
## game around it (draft 2, 2026-12-24: whole scenes by their node numbers).
##   … --write-movie OUT.avi --fixed-fps 24 res://tools/StageFilm.tscn -- --film resources/stages/NAME.json [--only 3,5]
##   … res://tools/StageFilm.tscn -- --scene vol5_ch0_booth6 --stills DIR [--only 4,5]     (no movie: two stills a shot)
## --screen ultrawide --full OUT.mkv --write-movie SOUND.avi: a clip at the full size of the screen. --every 3: only one picture in three is drawn, at the same pace (to look through a long chapter at full size).
## --shots up,out: only those shots of the lines asked for. --cap 3: no line longer than that many seconds (a reel).
## --fine 2 draws it finer (--rough 1: quickly, to watch how things move); --room .1 leaves the words their place; --brush 0.

const SplatStage := preload("res://scripts/vn/SplatStage.gd")
const StageView := preload("res://scripts/vn/StageView.gd")

var st: Node3D
var args := {}
var _now_node := ""


func _ready() -> void:
	get_window().content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND      # the whole width of an ultrawide
	add_to_group("wide_ready")                  # ScreenMgr.gd puts the bars back twice a second for whoever isn't in it
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1]
	if args.has("dry"):                        # nothing is drawn: then nothing needs to be
		RenderingServer.render_loop_enabled = false
	if args.has("screen"):                     # --screen ultrawide (Settings.gd): the size comes a few frames later
		for i in 8:
			await get_tree().process_frame
	var only := String(args.get("only", "")).split(",", false)
	var spec: Dictionary
	var reels: Array = []                      # [name, shots, seconds, line]
	if args.has("scene"):
		var id := String(args["scene"])
		var plan: Dictionary = StageView.plan(id)
		for act: Dictionary in StageView.acts(id):          # a scene in acts: the place that holds the first node asked for
			if plan.is_empty() or int(act["from"]) <= int(only[0] if not only.is_empty() else "0"):
				plan = StageView.act(act)
		spec = plan["set"]
		var nodes: Array = JSON.parse_string(FileAccess.get_file_as_string("res://resources/scenes/%s/%s.json" % [id.get_slice("_", 0), id]))["nodes"]
		for i in nodes.size():
			var shots: Array = plan["beats"].get(str(i), [])
			if shots.is_empty() and not nodes[i].has("text"):
				continue
			if args.has("shots") and only.has(str(i)):      # --shots up,out: only these shots of the lines asked for
				shots = shots.filter(func(q: Dictionary) -> bool: return String(args["shots"]).split(",").has(String(q.get("id", ""))))
			var say := String(nodes[i].get("voice", "")).trim_prefix("assets/audio/voice/").trim_suffix(".mp3").trim_suffix(".ogg")
			reels.append([str(i), shots, minf(String(nodes[i].get("text", "")).length() / 15.5 + 0.6, float(args.get("cap", 99.0))), say, nodes[i].get("voice_part", {})])
	else:
		spec = JSON.parse_string(FileAccess.get_file_as_string("res://" + String(args["film"])))
		for i in (spec["shots"] as Array).size():
			reels.append([str(i), [spec["shots"][i]], float(spec["shots"][i]["t"]), "", {}])
	if args.has("brush"):
		spec["brush"] = args["brush"] == "1"
	for f: String in String(args.get("flags", "")).split(",", false):      # --flags a,b: as for a reader who did that
		StageView.SplatStage.told[f] = true
	var view := StageView.new()
	add_child(view)
	view.soft = not args.has("stills")
	if args.has("fine"):                       # drawn this many times finer than shown
		view.fine(float(args["fine"]))
	if args.has("rough"):                      # --rough 1: edges as they come, for watching how things move
		view.get("_view").set("msaa_3d", Viewport.MSAA_DISABLED)
	view.people_level = float(args.get("people", 1.0))
	for kv: String in String(args.get("set", "")).split(",", false):
		view.tune[kv.get_slice("=", 0)] = float(kv.get_slice("=", 1))
	if args.has("mask"):
		view.people.set_shader_parameter("show_mask", 1.0)
	if not view.raise(spec, false):
		get_tree().quit(1)
		return
	st = view.stage
	st.set("talk_room", float(args.get("room", 0.0)))
	st.set("most_step", 1.0)                  # the stage slows down under 20 pictures a second so that nobody jumps; a film made with fewer has to keep the true pace
	for s: Dictionary in spec.get("sound", []):
		var a := AudioStreamPlayer.new()
		a.stream = load(String(s["src"]))
		a.volume_db = float(s.get("db", 0.0))
		add_child(a)
		a.play()
	if args.has("trace"):
		_log = FileAccess.open(String(args["trace"]), FileAccess.WRITE)
	if args.has("joins"):
		_joins = FileAccess.open(String(args["joins"]), FileAccess.WRITE)
	if args.has("poses"):
		_poses = FileAccess.open(String(args["poses"]), FileAccess.WRITE)
	if args.has("full"):
		_full(String(args["full"]))
	for r: Array in reels:
		if not only.is_empty() and not only.has(r[0]):
			st.call("leap", r[1])
		elif args.has("stills"):
			await _stills(r)
		else:
			_now_node = String(r[0])
			if not (r[1] as Array).is_empty():
				st.call("run", r[1])
			if r[3] != "":
				st.call("say", r[3], r[4])
			var t := 0.0
			var said := "res://assets/audio/voice/" + String(r[3]) + ("" if String(r[3]).get_extension() == "ogg" else ".mp3")
			if not ResourceLoader.exists(said):
				said = said.trim_suffix(".mp3") + ".ogg"
			var part: Dictionary = r[4] if r.size() > 4 and r[4] is Dictionary else {}
			if r[3] != "" and ResourceLoader.exists(said):      # as long as the voice, or as much of it as is the line's own, and a breath
				r[2] = maxf(minf((load(said) as AudioStream).get_length(), float(part.get("to", 99.0))) - float(part.get("from", 0.0)) + 0.7, float(args.get("least", 2.1)))      # a one-word line still gets its picture and its pause
			if String(r[0]) == (String(reels[-1][0]) if only.is_empty() else String(only[-1])):      # the last picture may stay a while
				r[2] = float(r[2]) + float(args.get("tail", 0.0))
			var last := float(part.get("to", 0.0)) - float(part.get("from", 0.0))
			while t < float(r[2]):
				await get_tree().process_frame
				if last > 0.0 and t >= last and st.get("_voice").playing:
					st.get("_voice").stop()
				t += get_process_delta_time()
	if _pipe:
		(_pipe["stdio"] as FileAccess).close()
		while OS.is_process_running(int(_pipe["pid"])):
			await get_tree().process_frame
	get_tree().quit(0)


## --full OUT.mkv (with --write-movie, which writes 1280 x 720 whatever the window is, and is only wanted for its sound then): every picture as large as the window, straight to ffmpeg.
## [full] from N: how many frames of the movie came before it
var _pipe := {}
func _full(out: String) -> void:
	var n := 0
	while true:
		await RenderingServer.frame_post_draw
		if not _pipe.is_empty() and not (_pipe["stdio"] as FileAccess).is_open():
			return
		var img := get_viewport().get_texture().get_image()
		img.convert(Image.FORMAT_RGB8)
		if _pipe.is_empty():
			print("[full] from %d, %s" % [Engine.get_frames_drawn(), img.get_size()])
			_pipe = OS.execute_with_pipe("ffmpeg", ["-y", "-loglevel", "quiet", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % [img.get_width(), img.get_height()], "-r", str(args.get("fps", 24)), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", out])
			if _pipe.is_empty():
				push_error("--full: no ffmpeg")
				return
		(_pipe["stdio"] as FileAccess).store_buffer(img.get_data())
		n += 1


## a third in and near the end of every shot, the time between played without being drawn
func _stills(r: Array) -> void:
	st.set_process(false)
	_now_node = String(r[0])
	var at_: Array = [0.3, 0.92]
	if args.has("at"):                         # --at .02,.98: the first and the last of every shot, for the joins
		at_ = Array(String(args["at"]).split(",")).map(func(x: String) -> float: return float(x))
	var shots: Array = r[1]
	for k in shots.size():
		st.call("run", [shots[k]])
		if k == 0 and r[3] != "":
			st.call("say", r[3])
		var long := minf(float(shots[k].get("t", maxf(float(r[2]), 6.0))), 12.0)
		var t := 0.0
		for m in at_.size():
			while t < long * float(at_[m]):
				for who: Dictionary in (st.get("_who") as Dictionary).values():
					if who.has("portrait"):
						(who["portrait"] as Node).call("_process", 1.0 / 15.0)
				st.set("_ear", Callable())               # the voice goes by the pictures' clock, not the wall's
				st.call("_process", 1.0 / 15.0)
				for q: Node in (st.get("_props") as Dictionary).values():      # what moves by itself (a lid, a bell) goes by the same clock
					if q.has_method("_process"):
						q.set_process(false)
						q.call("_process", 1.0 / 15.0)
				t += 1.0 / 15.0
				if _poses != null and int(t * 15.0) % 3 == 0:
					_pose_row()
				if _joins != null:
					_join_row(k, t)
			for who: Dictionary in (st.get("_who") as Dictionary).values():      # drawing takes long here: nobody may move on meanwhile by the wall's clock
				if who.has("portrait"):
					(who["portrait"] as Node).set_process(false)
			if args.has("dry"):                    # --dry 1: nothing is drawn, only --poses and --joins are written
				continue
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			if args.has("tell"):                   # --tell 1: how much is drawn in each
				print("[drawn] n%s_%d%s %.2f M triangles, %d calls" % [r[0], k, "abcdefghijklmnop"[m], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
				if st.get("_outside") != null:
					print("          outside: ", (st.get("_outside") as Node).call("weigh"))
			get_viewport().get_texture().get_image().save_jpg("%s/n%02d_%d%s.jpg" % [args["stills"], int(r[0]), k, "abcdefghijklmnop"[m]], 0.92)
			if args.has("near"):                   # --near 1.5: twice more with the camera turned by so many pixels and nobody moving: what flips between them flickers (tools/splat/flicker.py)
				var eye: Camera3D = st.get("camera")
				for h in 2:
					eye.rotate_object_local(Vector3(0.6, 0.8, 0.0), float(args["near"]) * deg_to_rad(eye.fov) / get_viewport().get_texture().get_size().y)
					await get_tree().process_frame
					await RenderingServer.frame_post_draw
					get_viewport().get_texture().get_image().save_png("%s/n%02d_%d%s_near%d.png" % [args["stills"], int(r[0]), k, "abcdefghijklmnop"[m], h])


# --trace FILE: where everybody's joints and the camera are, frame by frame (tools/figure/shake.py reads it)
var _log: FileAccess

## --poses FILE: every bone of everybody who is seen, four times a second (tools/figure/joints.py reads it)
var _poses: FileAccess
var _tick := 0

func _pose_row() -> void:
	var row := {"node": _now_node, "shot": st.get("_shot").get("id", ""), "wing": st.get("_wing"), "t": snappedf(float(st.get("_shot_t")), 0.01), "who": {}, "props": {}}
	var cam: Camera3D = st.get("camera")
	row["cam"] = [cam.position.x, cam.position.y, cam.position.z, -cam.basis.z.x, -cam.basis.z.y, -cam.basis.z.z, cam.fov]
	for id: String in st.get("_props"):        # every piece of every thing: a box of its own size, and where it is
		var pieces := []
		for m: MeshInstance3D in (st.get("_props")[id] as Node3D).find_children("*", "MeshInstance3D", true, false):
			if m.mesh is QuadMesh or m.mesh is ArrayMesh:
				continue
			var g := m.global_transform
			var half := m.mesh.get_aabb().size * 0.5
			var mid := g * m.mesh.get_aabb().get_center()
			pieces.append([mid.x, mid.y, mid.z, g.basis.x.x, g.basis.x.y, g.basis.x.z, g.basis.y.x, g.basis.y.y, g.basis.y.z, g.basis.z.x, g.basis.z.y, g.basis.z.z, half.x, half.y, half.z, 1 if m.mesh is CylinderMesh else 0])
		row["props"][id] = pieces
	for id: String in st.get("_who"):
		var w: Dictionary = st.get("_who")[id]
		if not (w["node"] as Node3D).visible:
			continue
		var sk: Skeleton3D = w["bones"]
		var o := {}
		var by := sk.global_transform
		o["_at"] = [by.basis.x.x, by.basis.x.y, by.basis.x.z, by.basis.y.x, by.basis.y.y, by.basis.y.z, by.basis.z.x, by.basis.z.y, by.basis.z.z, by.origin.x, by.origin.y, by.origin.z]
		for i in sk.get_bone_count():
			var t := sk.get_bone_global_pose(i)
			var q := t.basis.get_rotation_quaternion()
			o[sk.get_bone_name(i)] = [t.origin.x, t.origin.y, t.origin.z, q.x, q.y, q.z, q.w]
		row["who"][id] = o
		for sd: String in w["body"].asks:
			var v: Vector2 = w["body"].asks[sd]
			o["ask_" + sd] = [v.x, v.y]
	_poses.store_line(JSON.stringify(row))


## --joins FILE (with --stills): what is in the picture and where, every step (tools/figure/continuity.py reads it)
var _joins: FileAccess

func _join_row(k: int, t: float) -> void:
	var cam: Camera3D = st.get("camera")
	var shot: Dictionary = st.get("_shot")
	var wide := get_viewport().get_visible_rect().size
	var view: SubViewport = cam.get_viewport()
	var size := Vector2(view.size)
	var seen := func(p: Vector3) -> Array:
		if cam.is_position_behind(p):
			return [-9, -9, 0]
		var q := cam.unproject_position(p) / size
		return [snappedf(q.x, 0.001), snappedf(q.y, 0.001), snappedf(cam.position.distance_to(p), 0.01)]
	var row := {"node": _now_node, "shot": k, "t": snappedf(t, 0.01), "id": shot.get("id", ""), "fov": snappedf(cam.fov, 0.1), "wide": wide.x / wide.y, "who": {}, "props": {}}
	for id: String in st.get("_who"):
		var w: Dictionary = st.get("_who")[id]
		var n: Node3D = w["node"]
		if not n.visible:
			continue
		var sk: Skeleton3D = w["bones"]
		var o := {"at": [n.global_position.x, n.global_position.y, n.global_position.z], "yaw": n.rotation.y, "do": String((w["act"] as Dictionary).get("do", ""))}
		for b: String in ["head", "hand_l", "hand_r"]:
			var p := sk.global_transform * sk.get_bone_global_pose(sk.find_bone(b)).origin
			o[b] = [snappedf(p.x, 0.001), snappedf(p.y, 0.001), snappedf(p.z, 0.001)]
			o["see_" + b] = seen.call(p)
		row["who"][id] = o
	for id: String in st.get("_props"):
		var p: Node3D = st.get("_props")[id]
		var g := p.global_position
		row["props"][id] = {"at": [snappedf(g.x, 0.001), snappedf(g.y, 0.001), snappedf(g.z, 0.001)], "see": seen.call(g), "held": p.has_meta("held") or p.has_meta("grip") or p is BoneAttachment3D}
	_joins.store_line(JSON.stringify(row))


func _process(_d: float) -> void:
	_tick += 1
	if args.has("every"):
		RenderingServer.render_loop_enabled = _tick % int(args["every"]) == 0
	if _poses != null and st != null and is_instance_valid(st) and _tick % 8 == 0:
		_pose_row()
	if _log == null or st == null or not is_instance_valid(st):
		return
	var cam: Camera3D = st.get("camera")
	var row := {"cam": [cam.position.x, cam.position.y, cam.position.z, -cam.basis.z.x, -cam.basis.z.y, -cam.basis.z.z, cam.fov], "who": {}, "shot": var_to_str((st.get("_shot") as Dictionary).get("from")), "node": _now_node}
	for id: String in st.get("_who"):
		var w: Dictionary = st.get("_who")[id]
		if not (w["node"] as Node3D).visible:
			continue
		var sk: Skeleton3D = w["bones"]
		var o := {}
		for b: String in ["hips", "chest", "head", "hand_l", "hand_r", "fore_l", "fore_r", "foot_l", "foot_r"]:
			var t := sk.global_transform * sk.get_bone_global_pose(sk.find_bone(b))
			var f := t * Vector3(0, 0.0, 0.12)
			o[b] = [t.origin.x, t.origin.y, t.origin.z, f.x, f.y, f.z]
		row["who"][id] = o
	_log.store_line(JSON.stringify(row))
