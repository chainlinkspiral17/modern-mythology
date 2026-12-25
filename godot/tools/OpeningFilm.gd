extends Node
## Films a slow opening, or takes stills of it (draft 1, 2026-12-24):
##   godot --path godot --rendering-driver opengl3 --resolution 1280x720 [--write-movie OUT.avi --fixed-fps 24] res://tools/OpeningFilm.tscn -- [--plan vol5_open_riverboat] [--from 0 --to 20] [--stills DIR --at 1,8,12] [--fine 1.5]

const PlaceOpening := preload("res://scripts/vn/PlaceOpening.gd")


func _ready() -> void:
	get_window().content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND
	var args := {}
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1]
	var o: Control = PlaceOpening.new()
	o.fine = float(args.get("fine", "1"))
	if args.has("smooth"):
		o.smooth = int(args["smooth"]) as Viewport.MSAA
	o.exact = args.has("frames") or args.has("stills")
	add_child(o)
	if not o.raise("res://resources/stages/%s.json" % args.get("plan", "vol5_open_riverboat")):
		push_error("OpeningFilm: it did not load")
		get_tree().quit(1)
		return
	o.line.connect(func(_n: int, voice: String) -> void:
		if voice != "" and ResourceLoader.exists(voice):
			var a := AudioStreamPlayer.new()
			a.stream = load(voice)
			a.volume_db = -3.0
			add_child(a)
			a.play())
	if args.has("frames"):                     # every picture from one moment to another, by its number: --frames DIR --from 12 --to 14
		for n in range(int(ceilf(float(args.get("from", "0")) * 24.0)), int(float(args.get("to", "1")) * 24.0)):
			o.clock = n / 24.0
			o.call("_step", 0.0)
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/f%05d.png" % [args["frames"], n])
		get_tree().quit(0)
		return
	if args.has("stills"):
		for t: String in String(args["at"]).split(","):
			o.clock = float(t)
			o.call("_step", 0.0)
			for f in 3:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("%s/t%05.1f.jpg" % [args["stills"], float(t)], 0.93)
		get_tree().quit(0)
		return
	o.play()
	o.clock = float(args.get("from", "0"))
	var end := float(args.get("to", "9999"))
	o.done.connect(func() -> void: get_tree().quit(0))
	while o.clock < end:
		await get_tree().process_frame
	get_tree().quit(0)
