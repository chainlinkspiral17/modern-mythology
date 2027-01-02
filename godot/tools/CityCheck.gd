extends Node
## CITY CHECK (2027-01-01): can every place on Frasier's model city be seen? It goes to each stop of the reader's look
## (J) at the shape of a 3440 x 1440 screen, counts in the picture itself how much of the place shows that would show
## if nothing stood before it, and says so; a stop under 50 in 100 is a fault, and the program ends with 1.
## Andy, 2027-01-01, before Frog Knows Best: "not positioned behind buildings in the view option, obstructed." The cause
## was a line added to painted_set.gdshader for something else, a week after the city was done: nobody had looked at all
## 25 stops again. So: run this after any change to CityLights.gd, MapSpot.gd, MapStack.gd, painted_set.gdshader, the
## cathedral's set or its file.
##   godot --path godot --fixed-fps 15 res://tools/CityCheck.tscn [-- --scene vol5_ch1_magician --node 17 --out DIR]
## --out: a picture of each stop as well, 3440 x 1440. It needs the chapter's files (tools/splat/chapter_files.py).
const StageView := preload("res://scripts/vn/StageView.gd")
const ENOUGH := 50                       # a place hides up to a third of itself: its own back rooms, a car before its own door
var _args := {"scene": "vol5_ch1_magician", "node": "17"}
var _sub: SubViewport
var _cam: Camera3D
var _made := {}


func _ready() -> void:
	var ua := OS.get_cmdline_user_args()
	for i in ua.size():
		if ua[i].begins_with("--") and i + 1 < ua.size():
			_args[ua[i].trim_prefix("--")] = ua[i + 1]
	_go.call_deferred()


func _go() -> void:
	var view := StageView.new()
	get_tree().root.add_child(view)
	view.soft = false
	if not view.show_plan(StageView.plan(String(_args["scene"]))) or view.stage.get("city") == null:
		print("CITY CHECK: no model city in ", _args["scene"], " (are the chapter's files here?)")
		get_tree().quit(1)
		return
	var city: Node3D = view.stage.get("city")
	RenderingServer.render_loop_enabled = false
	while int(city.get("_task")) >= 0 or not (city.get("_new") as Dictionary).is_empty():
		await get_tree().process_frame
	var bad := 0
	if city.get("_mat") == null:
		print("CITY CHECK: the painted blocks do not give way (see the error above)")
		bad += 1
	var eye: Camera3D = view.stage.get("camera")
	_sub = SubViewport.new()
	_sub.world_3d = eye.get_world_3d()
	_sub.render_target_update_mode = SubViewport.UPDATE_DISABLED
	get_tree().root.add_child(_sub)
	_cam = Camera3D.new()
	_cam.near = 0.02
	_sub.add_child(_cam)
	_cam.current = true
	view.settle(int(_args["node"]))
	view.on_node(int(_args["node"]))
	for i in 20:
		await get_tree().process_frame
	var spots: Dictionary = city.get("spots")
	var down: Array = spots.keys().filter(func(id: String) -> bool: return float(spots[id].get("here")) < 1.0)
	if not down.is_empty():
		print("CITY CHECK: not up after a jump into the chapter: ", down)
		bad += 1
	view.enter_stillness()
	for i in view.stillness_count():
		var l: Dictionary = view.step_stillness(1 if i > 0 else 0)
		for k in 90:                               # six seconds: the camera has come nearer, and what it hides is out
			await get_tree().process_frame
		var hid: Array = eye.get_children().filter(func(n: Node) -> bool: return n is MeshInstance3D and n.visible)
		for n: Node3D in hid:
			n.visible = false
		_cam.global_transform = eye.global_transform
		_cam.fov = eye.fov
		if _args.has("out"):
			DirAccess.make_dir_recursive_absolute(String(_args["out"]))
			(await _draw(Vector2i(3440, 1440))).save_jpg("%s/%02d.jpg" % [_args["out"], i], 0.9)
		if l.has("spot"):
			var s: Node3D = spots[l["spot"]]
			var m: ShaderMaterial = s.get("_mat")
			var was := m.shader
			var first := m.render_priority
			m.shader = _marked(was, false)
			var shows := _count(await _draw(Vector2i(860, 360)))
			m.shader = _marked(was, true)
			m.render_priority = 100
			var all := _count(await _draw(Vector2i(860, 360)))
			m.shader = was
			m.render_priority = first
			var part := 100 * shows / maxi(all, 1)
			bad += int(part < ENOUGH)
			print("CITY CHECK: %3d in 100  %s%s" % [part, l["name"], "" if part >= ENOUGH else "   <-- SOMETHING STANDS BEFORE IT"])
		else:
			print("CITY CHECK:     -       %s (look at its picture: --out)" % l["name"])
		for n: Node3D in hid:
			n.visible = true
	view.exit_stillness()
	print("CITY CHECK: ", "all %d stops are clear" % view.stillness_count() if bad == 0 else "%d FAULTS" % bad)
	get_tree().quit(0 if bad == 0 else 1)


## the place in one flat colour nothing else has; through: also where something stands before it
func _marked(skin: Shader, through: bool) -> Shader:
	if not _made.has(through):
		var code := skin.code.substr(0, skin.code.rfind("ALBEDO = ")) + "ALBEDO = vec3(1.0, 0.0, 1.0);\n}\n"
		if through:
			code = code.replace("render_mode unshaded,", "render_mode unshaded, depth_test_disabled,")
		var sh := Shader.new()
		sh.code = code
		_made[through] = sh
	return _made[through]


func _draw(size_: Vector2i) -> Image:
	_sub.size = size_
	_sub.render_target_update_mode = SubViewport.UPDATE_ONCE
	RenderingServer.render_loop_enabled = true
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	return _sub.get_texture().get_image()


static func _count(im: Image) -> int:
	im.convert(Image.FORMAT_RGB8)
	var d := im.get_data()
	var n := 0
	for i in range(0, d.size(), 3):
		n += int(d[i] > 250 and d[i + 1] < 5 and d[i + 2] > 250)
	return n
