extends Node
## PLAY THROUGH (2027-01-01): the real Main scene at 3440 x 1440, a chapter's scene started as the menu starts it and
## read hands-free (AUTO-PLAY) to its end; a picture of the whole screen every so many seconds of GAME time. Only the
## pictures that are kept are drawn, so a slow machine can play a long chapter at full size. --write-movie keeps the
## voices on the game's clock.
##   godot --path godot --write-movie /tmp/a.avi --fixed-fps 10 res://tools/PlayThrough.tscn -- --scene vol6_ch1_stranger --out DIR [--every 2.0] [--node 1] [--blind] [--on 1: goes on into the next scenes]
const MAIN := preload("res://scenes/Main.tscn")
var _args: Dictionary = {}
var _eng: Node = null
var _t := 0.0
var _next := 0.0
var _last := -1
var _first := ""
var _still := 0.0
var _busy := false


func _ready() -> void:
	var ua := OS.get_cmdline_user_args()
	for i in ua.size():
		if ua[i].begins_with("--"):
			_args[ua[i].trim_prefix("--")] = ua[i + 1] if i + 1 < ua.size() and not ua[i + 1].begins_with("--") else ""
	_go.call_deferred()


func _go() -> void:
	Settings.set("auto_play", false)
	var main: Node = MAIN.instantiate()
	get_tree().root.add_child(main)
	for i in 10:
		await get_tree().process_frame
	if not _args.has("blind"):
		Settings.window_mode = "ultrawide"
	Settings.set("auto_play", true)
	Settings.set("auto_advance_ms", 0)
	Settings.set("auto_pace", "edited")
	for i in 10:
		await get_tree().process_frame
	_first = String(_args.get("scene", ""))
	var sc: Dictionary = SceneDataDB.get_scene(_first)
	main.call("_on_play_requested", int(sc.get("vol", 1)), _first, maxi(1, int(String(_args.get("node", "1")))))
	for n in 30:
		await get_tree().process_frame
		_eng = main.get("_engine")
		if _eng != null:
			break
	print("[play] engine %s screen %s" % [_eng, get_tree().root.size])


func _process(dt: float) -> void:
	if _eng == null:
		return
	if not is_instance_valid(_eng) or not _eng.is_inside_tree():
		print("[play] %.1f the chapter is over" % _t)
		get_tree().quit()
		_eng = null
		return
	_t += dt
	var at := String(_eng.get("_scene_id"))
	var idx := int(_eng.get("_node_idx")) - 1
	if at != _first:
		print("[play] %.1f goes on to %s" % [_t, at])
		_first = at
		_last = -1
		if not _args.has("on"):
			get_tree().quit()
			return
	if idx != _last:
		print("[play] %.1f node %d" % [_t, idx])
		_last = idx
		_still = 0.0
	_still += dt
	if _still > 45.0:
		print("[play] STUCK at node %d" % idx)
		get_tree().quit(1)
		return
	if _args.has("blind") or _busy:
		return
	RenderingServer.render_loop_enabled = false
	if _t >= _next:
		_next = _t + float(String(_args.get("every", "2.0")))
		_busy = true
		RenderingServer.render_loop_enabled = true
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.save_jpg("%s/%s_%06.1f_n%02d.jpg" % [_args.get("out", "/tmp"), at, _t, idx], 0.9)
		print("[tri] %.1f node %d %.2f M in %d" % [_t, idx, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
		_busy = false
