extends Node
## Plays a staged scene as a film, or takes stills of its direction, without the
## game around it (draft 2, 2026-12-24: whole scenes by their node numbers).
##   … --write-movie OUT.avi --fixed-fps 24 res://tools/StageFilm.tscn -- --film resources/stages/NAME.json [--only 3,5]
##   … res://tools/StageFilm.tscn -- --scene vol5_ch0_booth6 --stills DIR [--only 4,5]     (no movie: two stills a shot)
## --cap 3: no line longer than that many seconds (a reel).
## --fine 2 draws it finer; --room .1 leaves the words their place; --brush 0.

const SplatStage := preload("res://scripts/vn/SplatStage.gd")
const StageView := preload("res://scripts/vn/StageView.gd")

var st: Node3D
var args := {}


func _ready() -> void:
	get_window().content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND      # the whole width of an ultrawide
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1]
	var only := String(args.get("only", "")).split(",", false)
	var spec: Dictionary
	var reels: Array = []                      # [name, shots, seconds, line]
	if args.has("scene"):
		var id := String(args["scene"])
		var plan: Dictionary = StageView.plan(id)
		spec = plan["set"]
		var nodes: Array = JSON.parse_string(FileAccess.get_file_as_string("res://resources/scenes/%s/%s.json" % [id.get_slice("_", 0), id]))["nodes"]
		for i in nodes.size():
			var shots: Array = plan["beats"].get(str(i), [])
			if shots.is_empty() and not nodes[i].has("text"):
				continue
			var say := String(nodes[i].get("voice", "")).trim_prefix("assets/audio/voice/").trim_suffix(".mp3")
			reels.append([str(i), shots, minf(String(nodes[i].get("text", "")).length() / 15.5 + 0.6, float(args.get("cap", 99.0))), say])
	else:
		spec = JSON.parse_string(FileAccess.get_file_as_string("res://" + String(args["film"])))
		for i in (spec["shots"] as Array).size():
			reels.append([str(i), [spec["shots"][i]], float(spec["shots"][i]["t"]), ""])
	if args.has("brush"):
		spec["brush"] = args["brush"] == "1"
	var view := StageView.new()
	add_child(view)
	if args.has("fine"):                       # drawn this many times finer than shown
		view.fine(float(args["fine"]))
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
	for s: Dictionary in spec.get("sound", []):
		var a := AudioStreamPlayer.new()
		a.stream = load(String(s["src"]))
		a.volume_db = float(s.get("db", 0.0))
		add_child(a)
		a.play()
	for r: Array in reels:
		if not only.is_empty() and not only.has(r[0]):
			st.call("leap", r[1])
		elif args.has("stills"):
			await _stills(r)
		else:
			if not (r[1] as Array).is_empty():
				st.call("run", r[1])
			if r[3] != "":
				st.call("say", r[3])
			var t := 0.0
			var said := "res://assets/audio/voice/%s.mp3" % r[3]
			if r[3] != "" and ResourceLoader.exists(said):      # as long as the voice, and a breath
				r[2] = (load(said) as AudioStream).get_length() + 0.7
			while t < float(r[2]):
				await get_tree().process_frame
				t += get_process_delta_time()
	get_tree().quit(0)


## a third in and near the end of every shot, the time between played without being drawn
func _stills(r: Array) -> void:
	st.set_process(false)
	var shots: Array = r[1]
	for k in shots.size():
		st.call("run", [shots[k]])
		if k == 0 and r[3] != "":
			st.call("say", r[3])
		var long := minf(float(shots[k].get("t", maxf(float(r[2]), 6.0))), 12.0)
		var t := 0.0
		for m in 2:
			while t < long * [0.3, 0.92][m]:
				for who: Dictionary in (st.get("_who") as Dictionary).values():
					if who.has("portrait"):
						(who["portrait"] as Node).call("_process", 1.0 / 15.0)
				st.call("_process", 1.0 / 15.0)
				t += 1.0 / 15.0
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("%s/n%02d_%d%s.jpg" % [args["stills"], int(r[0]), k, "ab"[m]], 0.92)
