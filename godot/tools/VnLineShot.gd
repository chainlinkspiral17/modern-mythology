extends Node
## VN LINE SHOT (2026-10-27): the visual novel at one line, as the Deck
## shows it — GameEngine started on a scene at a node (the save resume's
## fast-forward: bg, stage, shows, the last shot and mood re-asserted), run
## a moment, captured. For checking a reported frame without playing to it.
##
##   xvfb-run -a -s "-screen 0 1280x720x24" godot --path godot \
##     --rendering-driver opengl3 --resolution 1280x720 res://tools/VnLineShot.tscn -- \
##     --shots vol6_ch12_cosmic:70,vol5_ch6_lovers:12 --out /abs/dir [--wait 90] [--next 0]
##
## Writes <out>/<scene>__<node>.png (and __<node>+<k>.png for --next k: the
## lines after it, advanced as a reader would — auto-play is switched off).
## Not HUD; quits when done.

const ENGINE := preload("res://scenes/game/GameEngine.tscn")
var _args: Dictionary = {}
var _seen := 0


func _ready() -> void:
	var ua: PackedStringArray = OS.get_cmdline_user_args()
	for i in ua.size():
		if ua[i].begins_with("--"):
			_args[ua[i].trim_prefix("--")] = ua[i + 1] if i + 1 < ua.size() and not ua[i + 1].begins_with("--") else ""
	_run.call_deferred()


func _run() -> void:
	# a reader's pace: auto-play off, so the frame is the asked-for line
	Settings.set("auto_play", false)
	var out: String = String(_args.get("out", "/tmp/vnshot"))
	DirAccess.make_dir_recursive_absolute(out)
	var wait: int = int(String(_args.get("wait", "90")))
	var nxt: int = int(String(_args.get("next", "0")))
	for spec: String in String(_args.get("shots", "")).split(",", false):
		var parts: PackedStringArray = spec.split(":")
		var scene_id: String = parts[0]
		var node_i: int = int(parts[1]) if parts.size() > 1 else 0
		var sc: Dictionary = SceneDataDB.get_scene(scene_id)
		if sc.is_empty():
			push_error("no scene %s" % scene_id)
			continue
		var eng: Node = ENGINE.instantiate()
		get_tree().root.add_child(eng)
		await get_tree().process_frame
		_coarse(eng)
		eng.call("start", int(sc.get("vol", 1)), scene_id, -1, max(node_i, 1))
		_coarse(eng)
		var t0 := Time.get_ticks_msec()
		for i in wait:
			await get_tree().process_frame
		print("[VnLineShot] %.0f ms a frame, %d objects, %d draws" % [float(Time.get_ticks_msec() - t0) / wait, Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
		if _args.has("views"):
			for v: Node in get_tree().root.find_children("*", "SubViewport", true, false):
				print("   view ", (v as SubViewport).size, " mode ", (v as SubViewport).render_target_update_mode, " ", v.get_path())
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s__%d.png" % [out, scene_id, node_i])
		print("[VnLineShot] %s:%d" % [scene_id, node_i])
		if _args.has("look"):                # --look 7: J on this line, that many pictures of it, and back
			for i in 240:
				if bool(eng.call("_can_enter_stillness")):
					break
				await get_tree().process_frame
			var keys: Array[int] = [KEY_J]
			for i in maxi(int(String(_args["look"])) - 1, 0):
				keys.append(KEY_RIGHT)
			keys.append(KEY_J)
			for key: int in keys:
				var e := InputEventKey.new()
				e.keycode = key as Key
				e.pressed = true
				Input.parse_input_event(e)
				for i in wait:
					await get_tree().process_frame
				await RenderingServer.frame_post_draw
				_seen += 1
				print("[look] %d on %s" % [_seen, str(eng.get("_still_on"))])
				get_viewport().get_texture().get_image().save_png("%s/%s__%d_look%02d.png" % [out, scene_id, node_i, _seen])
		for k in nxt:
			eng.call("_advance")
			await get_tree().process_frame
			eng.call("_advance")      # the first press finishes the typing, the second turns the line
			for i in wait:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%s__%d+%d.png" % [out, scene_id, node_i, k + 1])
		eng.queue_free()
		for i in 10:
			await get_tree().process_frame
	get_tree().quit(0)


## --coarse .3: a staged scene drawn at that share of its size, for a machine with no graphics card
func _coarse(eng: Node) -> void:
	var v: Variant = eng.get("_stage_view")
	if _args.has("coarse") and v is Node and is_instance_valid(v):
		(v as Node).call("fine", float(String(_args["coarse"])))
		if v.get("stage") != null:
			(v.get("stage") as Node).set("most_step", 1.0)
