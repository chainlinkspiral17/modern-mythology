extends "res://scripts/vn/HandsRoom.gd"
# a move drawn picture by picture, as the room shows it: --move n --fps f --out dir/ [--view yaw,pitch,far,focus] [--from t --to t]
func _ready() -> void:
	super._ready()
	set_process(false)
	_film.call_deferred()
func _film() -> void:
	var a := OS.get_cmdline_user_args()
	var of := func(k: String, d: String) -> String: return a[a.find(k) + 1] if a.has(k) else d
	choose(int(of.call("--move", "0")))
	for i in 40: _go_on(0.033)
	_start()
	var v: String = of.call("--view", "")
	if v != "":
		var p := v.split(",")
		yaw = float(p[0]); pitch = float(p[1]); far = float(p[2]); focus = p[3]
	var fps := float(of.call("--fps", "12"))
	var end := float(of.call("--to", "99"))
	var n := 0
	get_viewport().disable_3d = true
	var steps := int(round(60.0 / fps))
	for shot in int((minf(_long, end) - 0.1) * fps):
		for i in steps: _process(1.0 / 60.0)
		if clock < float(of.call("--from", "0")): continue
		get_viewport().disable_3d = false
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("%s%04d.jpg" % [of.call("--out", ""), n], 0.92)
		n += 1
	get_tree().quit()
