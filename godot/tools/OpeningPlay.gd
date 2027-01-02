extends Node
## OPENING PLAY (2027-01-01): the real Main scene, a chapter begun from its first page as the menu begins it, the title and
## the opening included (PlayThrough.gd starts at page 1 and never sees them). A picture of the whole screen every so many
## seconds of GAME time, and what the engine is doing at each.
##   godot --path godot --fixed-fps 10 res://tools/OpeningPlay.tscn -- --scene vol5_ch2_priestess --out DIR [--every 2.0] [--to 40]
##     [--press 3.0:mouse,9:pad,12:key]   presses at those moments
##     [--from SCENE]                     arrives there from the last page of the scene before it, as a reader does
##     [--through 0.6]                    a press every so often, to the end of the scene: does anything stop the reader?
##     [--at 14]                          begins at that page     [--auto 1]                         AUTO-PLAY on     [--size ultrawide|1080p]     [--blind 1] no pictures, only the log
const MAIN := preload("res://scenes/Main.tscn")
var _args: Dictionary = {}
var _eng: Node = null
var _t := 0.0
var _next := 0.0
var _busy := false
var _presses: Array = []
var _was := ""
var _again := 0.0
var _at_node := -9
var _in_scene := ""
var _still := 0


func _ready() -> void:
	var ua := OS.get_cmdline_user_args()
	for i in ua.size():
		if ua[i].begins_with("--"):
			_args[ua[i].trim_prefix("--")] = ua[i + 1] if i + 1 < ua.size() and not ua[i + 1].begins_with("--") else ""
	for p: String in String(_args.get("press", "")).split(",", false):
		_presses.append([float(p.get_slice(":", 0)), p.get_slice(":", 1)])
	_go.call_deferred()


func _go() -> void:
	Settings.set("auto_play", false)
	var main: Node = MAIN.instantiate()
	get_tree().root.add_child(main)
	for i in 10:
		await get_tree().process_frame
	Settings.window_mode = String(_args.get("size", "ultrawide"))
	Settings.set("auto_play", _args.has("auto"))
	for i in 10:
		await get_tree().process_frame
	var id: String = String(_args.get("scene", ""))
	var before: String = String(_args.get("from", ""))
	var start_: String = before if before != "" else id
	var sc: Dictionary = SceneDataDB.get_scene(start_)
	main.call("_on_play_requested", int(sc.get("vol", 1)), start_, maxi(0, (sc.get("nodes", []) as Array).size() - 2) if before != "" else int(String(_args.get("at", "0"))))
	for n in 30:
		await get_tree().process_frame
		_eng = main.get("_engine")
		if _eng != null:
			break
	print("[open] engine %s screen %s" % [_eng, get_tree().root.size])


func _press(how: String) -> void:
	for down: bool in [true, false]:
		var e: InputEvent
		match how:
			"pad":
				e = InputEventJoypadButton.new()
				(e as InputEventJoypadButton).button_index = JOY_BUTTON_A
				(e as InputEventJoypadButton).pressed = down
			"key":
				e = InputEventKey.new()
				(e as InputEventKey).physical_keycode = KEY_SPACE
				(e as InputEventKey).keycode = KEY_SPACE
				(e as InputEventKey).pressed = down
			_:
				e = InputEventMouseButton.new()
				(e as InputEventMouseButton).button_index = MOUSE_BUTTON_LEFT
				(e as InputEventMouseButton).pressed = down
				(e as InputEventMouseButton).position = Vector2(get_tree().root.size) * 0.5
				(e as InputEventMouseButton).global_position = (e as InputEventMouseButton).position
		Input.parse_input_event(e)


func _process(dt: float) -> void:
	if _eng == null or not is_instance_valid(_eng):
		return
	_t += dt
	var dlg: Control = _eng.get("_dlg")
	var title: Variant = _eng.get("_title_over")
	var place: Variant = _eng.get("_caption_over")
	var view: Variant = _eng.get("_stage_view")
	var shot: String = ""
	if view != null and is_instance_valid(view) and (view as Node).get("stage") != null:
		shot = String(((view as Node).get("stage").get("_shot") as Dictionary).get("id", ""))
	var now: String = "%s node %d shot %s%s%s%s" % [_eng.get("_scene_id"), int(_eng.get("_node_idx")) - 1, shot,
		" TITLE" if title != null and is_instance_valid(title) else "", " PLACE" if place != null and is_instance_valid(place) else "", " words" if dlg != null and dlg.visible else ""]
	if now != _was:
		print("[open] %6.1f %s" % [_t, now])
		_was = now
	if _args.has("through") and _t >= _again:
		_again = _t + float(String(_args["through"]))
		if int(_eng.get("_node_idx")) != _at_node or String(_eng.get("_scene_id")) != _in_scene:
			_at_node = int(_eng.get("_node_idx"))
			_in_scene = String(_eng.get("_scene_id"))
			_still = 0
		_still += 1
		if _still == 60:
			print("[open] %6.1f STUCK at %s node %d" % [_t, _in_scene, _at_node - 1])
		if _still > 60 or (_args.has("scene") and _in_scene != String(_args["scene"]) and not _args.has("from")):
			print("[open] %6.1f left at %s" % [_t, _in_scene])
			get_tree().quit()
			return
		_press("mouse" if _still % 2 == 1 else "key")
	while not _presses.is_empty() and _t >= float(_presses[0][0]):
		var p: Array = _presses.pop_front()
		print("[open] %6.1f press %s" % [_t, p[1]])
		_press(String(p[1]))
	if _t > float(String(_args.get("to", "40"))):
		get_tree().quit()
		return
	if _busy:
		return
	RenderingServer.render_loop_enabled = false
	RenderingServer.frame_post_draw.emit()      # the engine waits for a drawn frame here and there, and hardly any is drawn
	if _args.has("blind"):
		return
	if _t >= _next:
		_next = _t + float(String(_args.get("every", "2.0")))
		_busy = true
		RenderingServer.render_loop_enabled = true
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.save_jpg("%s/%06.1f_n%02d.jpg" % [_args.get("out", "/tmp"), _t, int(_eng.get("_node_idx")) - 1], 0.9)
		_busy = false
