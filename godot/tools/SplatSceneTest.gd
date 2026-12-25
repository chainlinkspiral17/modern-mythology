extends Control
## The splat background check (2026-12-23): a .splat.bin in the game's own
## renderer, with or without the painted pass. Needs a display (xvfb-run):
##
##   godot --path godot --rendering-driver opengl3 res://tools/SplatSceneTest.tscn -- \
##     --splat res://assets/3d/splats/esther_street.splat.bin --out /tmp/s [--look voxel] [--paint 1] \
##     [--times 0,4,12] [--cast left_hero,right_hero] [--moods neutral,happy] [--clip 48]
##
## --clip N writes N frames of one whole sway instead of --times; --moods is
## the right-hand figure's, shared out over it. Without --out it runs live:
## V = splats / voxels, P = painted pass, and the frame time prints once a
## second (vsync off).

const SPLAT_SCENE := preload("res://scripts/vn/SplatScene.gd")

var _s: SPLAT_SCENE
var _t := 0.0
var _live := false
var _look := "splat"
var _rect: ColorRect
var _frames := 0
var _clock := 0.0
var _cast: Array[SubViewportContainer] = []
var _mouths: PackedStringArray = []          # --mouths v_aa,v_oo: one mouth shape after another over the clip


func _ready() -> void:
	var args := {}
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1]
	var box := SubViewportContainer.new()
	box.size = Vector2(1280, 720)
	box.stretch = true
	add_child(box)
	var vp := SubViewport.new()
	vp.size = Vector2i(1280, 720)
	vp.own_world_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	box.add_child(vp)
	_s = SPLAT_SCENE.new()
	vp.add_child(_s)
	if not _s.load_splat(String(args.get("splat", "res://assets/3d/splats/esther_street.splat.bin"))):
		get_tree().quit(1)
		return
	if args.has("sway"):
		_s.sway *= float(String(args["sway"]))
	_look = String(args.get("look", "splat"))
	_s.set_look(_look)
	_add_paint(float(String(args.get("paint", "0"))))
	_add_cast(String(args.get("cast", "")))
	_mouths = String(args.get("mouths", "")).split(",", false)
	print("splats %d  voxels %d" % [_s.splat_count, _s.voxel_count])
	if not args.has("out"):
		_live = true
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		return
	if args.has("clip"):
		await _clip(int(String(args["clip"])), String(args.get("moods", "neutral")).split(","), String(args["out"]))
		get_tree().quit(0)
		return
	for ts: String in String(args.get("times", "0,4,12")).split(","):
		_s.drift(float(ts))
		for i in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s_%s.png" % [args["out"], ts])
	get_tree().quit(0)


func _process(delta: float) -> void:
	if not _live:
		return
	_t += delta
	_s.drift(_t)
	_frames += 1
	_clock += delta
	if _clock >= 1.0:
		print("%s: %.2f ms a frame" % [_look, 1000.0 * _clock / _frames])
		_frames = 0
		_clock = 0.0


func _unhandled_key_input(e: InputEvent) -> void:
	if not e.is_pressed() or e.is_echo():
		return
	match (e as InputEventKey).keycode:
		KEY_V:
			_look = "splat" if _look == "voxel" else "voxel"
			_s.set_look(_look)
		KEY_P:
			_rect.visible = not _rect.visible


func _add_paint(amount: float) -> void:
	var bb := BackBufferCopy.new()
	bb.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
	add_child(bb)
	_rect = ColorRect.new()
	_rect.size = Vector2(1280, 720)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://assets/shaders/painted_scene.gdshader")
	mat.set_shader_parameter("paint", amount if amount > 0.0 else 1.0)
	_rect.material = mat
	_rect.visible = amount > 0.0
	add_child(_rect)


## two heroes in CharLayer's cut-out slots, the left one mirrored
func _add_cast(names: String) -> void:
	var slot := 0
	for hero: String in names.split(",", false):
		var holder := Control.new()
		holder.position = [Vector2(-70, 0), Vector2(570, 0)][slot]
		holder.size = Vector2(780, 900)
		holder.clip_contents = true
		add_child(holder)
		var p := (load("res://scenes/vn/Portrait3D.tscn") as PackedScene).instantiate() as SubViewportContainer
		holder.add_child(p)
		p.size = holder.size
		if slot == 0:
			p.scale = Vector2(-1, 1)
			p.position = Vector2(holder.size.x, 0)
		p.call("load_character", "res://assets/3d/characters/heroes/%s.glb" % hero, "neutral")
		p.call("set_shot", "mcu")
		p.call("set_scene_light", {"key": Color(1.0, 0.82, 0.6), "ambient": Color(0.40, 0.36, 0.42), "level": 0.95})
		_cast.append(p)
		slot += 1


func _clip(count: int, moods: PackedStringArray, out: String) -> void:
	for i in count:
		_s.drift(_s.period * i / count)
		if not _cast.is_empty():
			_cast[-1].call("set_expression", moods[mini(i * moods.size() / count, moods.size() - 1)])
			if not _mouths.is_empty():
				_cast[-1].call("set_mouth", {_mouths[mini(i * _mouths.size() / count, _mouths.size() - 1)]: 1.0})
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s_%03d.png" % [out, i])
