extends Node3D
## SplatStudio — walk through a painted place and mark what it needs (draft 1,
## 2026-12-24). Andy: "A splat studio tool seems like a good idea. Someplace to
## plan and start building and addressing issues as they first appear." / "A
## place to flag where lights and set extensions beyond windows would go, and
## plug holes."
##   bash godot/tools/studio.sh [diner|cathedral]
## A window, a light, a cover over a hole and a thing taken away show at once,
## here and in the game: SplatStage.gd reads the same file. "Wrong paint" and
## the baking-in of the rest wait for the next build (tools/splat/paint_set.py).
## Marks save as they are made: assets/concept/scenes/angles/PLACE/marks.json, which SAVE
## in the Hero Tool takes to the Drive.

const SplatStage := preload("res://scripts/vn/SplatStage.gd")
const SETS := "res://resources/stages/sets/"
const TOOLS := [
	["hole", "Hole", "two corners: covers it", Color(1.0, 0.35, 0.3)],
	["wrong", "Wrong paint", "two corners: grown again at the next build", Color(1.0, 0.75, 0.2)],
	["hovering", "Take away", "two corners: everything in the box goes", Color(1.0, 0.4, 0.9)],
	["window", "Window", "two corners: cut open onto the outside", Color(0.35, 0.8, 1.0)],
	["light", "Light", "one press: a light that lives", Color(1.0, 0.95, 0.5)],
	["note", "Note", "one press: something to look at", Color(0.6, 1.0, 0.6)],
]
const KINDS := ["lamp", "tube", "juke", "far", "ember"]
const DEEP := {"hole": 0.02, "wrong": 0.08, "hovering": 0.06, "window": 0.16}      # how far a box reaches to each side of its flat way

var place := ""
var stage: Node3D
var cam: Camera3D
var _places: Array[String] = []
var _tool := 0
var _first: Variant = null
var _pick := -1
var _yaw := 0.0
var _pitch := 0.0
var _hit: Dictionary = {}
var _shots: Array = []
var _shot_i := -1
var _boxes := MeshInstance3D.new()
var _lines := ImmediateMesh.new()
var _names: Array[Label3D] = []
var _hud := Label.new()
var _line := Label.new()
var _cross := Label.new()
var _said := ""
var _said_for := 0.0
var _hide := false
var _args: Dictionary = {}
var _slow := 0.0


func _ready() -> void:
	var ua := OS.get_cmdline_user_args()
	for i in ua.size():
		if ua[i].begins_with("--"):
			_args[ua[i].trim_prefix("--")] = ua[i + 1] if i + 1 < ua.size() and not ua[i + 1].begins_with("--") else ""
	for f: String in DirAccess.get_files_at(SETS):
		if f.ends_with(".json"):
			_places.append(f.trim_suffix(".json"))
	var layer := CanvasLayer.new()
	layer.layer = 20
	add_child(layer)
	for l: Label in [_hud, _line, _cross]:
		l.add_theme_font_size_override("font_size", 18)
		l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
		l.add_theme_constant_override("outline_size", 6)
		layer.add_child(l)
	_hud.position = Vector2(18, 14)
	_line.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_line.offset_left = 18
	_line.offset_top = -158
	_line.offset_right = 1500
	_cross.text = "+"
	_cross.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_boxes.mesh = _lines
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	m.no_depth_test = true
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.render_priority = 100
	_boxes.material_override = m
	_boxes.extra_cull_margin = 1000.0
	add_child(_boxes)
	if not _args.has("test"):
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	_open(String(_args.get("place", _places[0] if not _places.is_empty() else "")))


func _open(name_: String) -> void:
	if stage != null:
		remove_child(stage)
		stage.queue_free()
	place = name_
	_first = null
	_pick = -1
	var spec: Variant = JSON.parse_string(FileAccess.get_file_as_string(SETS + place + ".json"))
	if not spec is Dictionary:
		_say("No place called %s" % place)
		return
	(spec as Dictionary)["cast"] = {}
	(spec as Dictionary)["dress"] = []
	stage = SplatStage.new()
	add_child(stage)
	if not bool(stage.call("open", spec)):
		_say("%s has not been built yet" % place)
		return
	cam = stage.get("camera")
	# something to point at
	for mi: Node in stage.find_children("*", "MeshInstance3D", true, false):
		var am := (mi as MeshInstance3D).mesh
		if am is ArrayMesh and am.get_surface_count() > 0 and (am as ArrayMesh).surface_get_array_index_len(0) > 30000:
			var body := StaticBody3D.new()
			var col := CollisionShape3D.new()
			var sh := am.create_trimesh_shape()
			(sh as ConcavePolygonShape3D).backface_collision = true
			col.shape = sh
			body.add_child(col)
			mi.add_child(body)
	_shots.clear()
	_shot_i = -1
	for f: String in DirAccess.get_files_at("res://resources/stages/"):
		if f.begins_with("_") or not f.ends_with(".json"):
			continue
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://resources/stages/" + f))
		if not d is Dictionary or not d.has("beats") or String(d["set"]) != place:
			continue
		var keys: Array = (d["beats"] as Dictionary).keys()
		keys.sort_custom(func(a: String, b: String) -> bool: return int(a) < int(b))
		for k: String in keys:
			for s: Dictionary in d["beats"][k]:
				if s.has("from"):
					_shots.append([f.trim_suffix(".json"), int(k), s])
	if _args.has("test"):
		_try.call_deferred(String(_args["test"]))
	if _shots.is_empty():
		_stand(Vector3(0, 1.6, 0), Vector3(0, 1.4, -3), 50.0)
	else:
		_go(1)
	_say("%s: %d marks" % [place, (stage.get("marks") as Array).size()])


func _stand(from: Vector3, look: Vector3, fov: float) -> void:
	cam.position = from
	var d := (look - from).normalized()
	_yaw = atan2(-d.x, -d.z)
	_pitch = asin(clampf(d.y, -1.0, 1.0))
	cam.fov = fov


func _p(v: Variant) -> Vector3:
	if v is Array and v.size() >= 3 and not v[0] is String:
		return Vector3(v[0], v[1], v[2])
	if v is Array and v.size() >= 4:                 # somebody's face: about where a face would be
		return cam.position + Vector3(0, 0, -2.0)
	return Vector3(0, 1.3, 0)


## the camera of the next shot of the chapters played here
func _go(step: int) -> void:
	if _shots.is_empty():
		return
	for k in _shots.size():
		_shot_i = wrapi(_shot_i + step, 0, _shots.size())
		if _shots[_shot_i][2]["look"] is Array and not _shots[_shot_i][2]["look"][0] is String:
			break
	var s: Dictionary = _shots[_shot_i][2]
	_stand(_p(s["from"]), _p(s["look"]), float((s.get("fov", [45.0]) as Array)[0]))
	var line := ""
	var db := get_node_or_null("/root/SceneDataDB")
	if db != null:
		var nodes: Array = (db.call("get_scene", _shots[_shot_i][0]) as Dictionary).get("nodes", [])
		if int(_shots[_shot_i][1]) < nodes.size():
			var rx := RegEx.create_from_string("\\[[^\\]]*\\]")
			line = rx.sub(String(nodes[int(_shots[_shot_i][1])].get("text", "")), "", true).left(110)
	_say("%s, line %d   %s" % [_shots[_shot_i][0], _shots[_shot_i][1], line], 6.0)


func _say(t: String, long := 3.0) -> void:
	_said = t
	_said_for = long


func _marks() -> Array:
	return stage.get("marks") if stage != null else []


func _save() -> void:
	var f := String(SplatStage.marks_file(String((stage.get("_spec") as Dictionary)["splat"])))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(f.get_base_dir()))
	var out := FileAccess.open(f, FileAccess.WRITE)
	if out == null:
		_say("Could not save the marks", 6.0)
		return
	out.store_string(JSON.stringify({"_note": "Marked in the splat studio (tools/SplatStudio.gd). Read by SplatStage.gd at once and by tools/splat/paint_set.py at the next build.", "marks": _marks()}, " "))
	out.close()


func _r(v: Vector3) -> Array:
	return [snappedf(v.x, 0.001), snappedf(v.y, 0.001), snappedf(v.z, 0.001)]


## the box between two corners; its thinnest way is the wall it lies on
func _box(kind: String, a: Vector3, b: Vector3) -> Array:
	var lo := a.min(b)
	var hi := a.max(b)
	var s := hi - lo
	var thin := s.min_axis_index()
	var deep := float(DEEP.get(kind, 0.05))
	if kind != "hovering" or s[thin] < 0.1:
		lo[thin] -= deep
		hi[thin] += deep
	return _r(lo) + _r(hi)


func press() -> void:
	if _hit.is_empty():
		_say("Nothing there to mark: point at something")
		return
	var kind := String(TOOLS[_tool][0])
	var at: Vector3 = _hit["position"]
	if kind in DEEP:
		if _first == null:
			_first = at
			_say("Now the opposite corner")
			return
		var m := {"kind": kind, "box": _box(kind, _first, at), "from": _r(cam.position)}
		if kind == "hole":
			m["colour"] = _colour()
		_first = null
		_marks().append(m)
	elif kind == "light":
		_marks().append({"kind": kind, "at": _r(at + (cam.position - at).normalized() * 0.12), "size": 1.5, "light": KINDS[0], "much": 0.25, "from": _r(cam.position)})
	else:
		_marks().append({"kind": kind, "at": _r(at), "from": _r(cam.position)})
	_pick = _marks().size() - 1
	_changed(kind)
	_say("%s marked and saved" % String(TOOLS[_tool][1]))


## the colour round the crosshair, for covering a hole
func _colour() -> Array:
	var im := get_viewport().get_texture().get_image()
	if im == null or im.is_empty():
		return [0.05, 0.035, 0.025]
	var c := Color(0, 0, 0)
	var n := 0
	for a in 24:
		var q := Vector2i(im.get_size() / 2) + Vector2i(Vector2.from_angle(a * TAU / 24.0) * im.get_height() * 0.05)
		c += im.get_pixelv(q.clamp(Vector2i.ZERO, im.get_size() - Vector2i.ONE))
		n += 1
	c = (c / float(n)).srgb_to_linear().linear_to_srgb()
	return [snappedf(c.r, 0.001), snappedf(c.g, 0.001), snappedf(c.b, 0.001)]


func _changed(kind: String) -> void:
	_save()
	if kind == "light":
		stage.call("relight")
	else:
		stage.call("recut")


func _drop() -> void:
	if _pick < 0 or _pick >= _marks().size():
		_say("Point at a mark first")
		return
	var kind := String(_marks()[_pick]["kind"])
	_marks().remove_at(_pick)
	_pick = -1
	_changed(kind)
	_say("Mark taken off")


func _resize(by: float) -> void:
	if _pick < 0 or _pick >= _marks().size():
		return
	var m: Dictionary = _marks()[_pick]
	if m.has("size"):
		m["size"] = clampf(float(m["size"]) * (1.0 + 0.12 * by), 0.2, 12.0)
	elif m.has("box"):
		var b: Array = m["box"]
		var s := Vector3(b[3] - b[0], b[4] - b[1], b[5] - b[2])
		var thin := s.min_axis_index()
		for k in 3:
			if k != thin:
				b[k] = snappedf(float(b[k]) - 0.02 * by, 0.001)
				b[k + 3] = snappedf(float(b[k + 3]) + 0.02 * by, 0.001)
	_changed(String(m["kind"]))


func _next_kind() -> void:
	if _pick < 0 or String(_marks()[_pick]["kind"]) != "light":
		_say("Point at a light first")
		return
	var m: Dictionary = _marks()[_pick]
	m["light"] = KINDS[(KINDS.find(String(m["light"])) + 1) % KINDS.size()]
	_changed("light")
	_say("Light: %s" % {"lamp": "a lamp, slow", "tube": "a tube that now and then stutters", "juke": "the jukebox", "far": "lights over water", "ember": "small and busy"}[String(m["light"])])


func _tool_to(i: int) -> void:
	_tool = wrapi(i, 0, TOOLS.size())
	_first = null


func _input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_yaw -= e.relative.x * 0.0022
		_pitch = clampf(_pitch - e.relative.y * 0.0022, -1.5, 1.5)
	elif e is InputEventMouseButton and e.pressed:
		match (e as InputEventMouseButton).button_index:
			MOUSE_BUTTON_LEFT:
				if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
					Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
				else:
					press()
			MOUSE_BUTTON_RIGHT: _first = null
			MOUSE_BUTTON_WHEEL_UP: _resize(1.0)
			MOUSE_BUTTON_WHEEL_DOWN: _resize(-1.0)
	elif e is InputEventKey and e.pressed and not e.echo:
		var k := (e as InputEventKey).keycode
		if k >= KEY_1 and k < KEY_1 + TOOLS.size():
			_tool_to(k - KEY_1)
		match k:
			KEY_ENTER: press()
			KEY_X, KEY_DELETE, KEY_BACKSPACE: _drop()
			KEY_L: _next_kind()
			KEY_H: _hide = not _hide
			KEY_PERIOD: _go(1)
			KEY_COMMA: _go(-1)
			KEY_TAB: _open(_places[(_places.find(place) + 1) % _places.size()])
			KEY_ESCAPE:
				if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
					Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
				else:
					get_tree().quit()
	elif e is InputEventJoypadButton and e.pressed:
		match (e as InputEventJoypadButton).button_index:
			JOY_BUTTON_A: press()
			JOY_BUTTON_B: _first = null
			JOY_BUTTON_X: _drop()
			JOY_BUTTON_Y: _next_kind()
			JOY_BUTTON_LEFT_SHOULDER: _tool_to(_tool - 1)
			JOY_BUTTON_RIGHT_SHOULDER: _tool_to(_tool + 1)
			JOY_BUTTON_DPAD_RIGHT: _go(1)
			JOY_BUTTON_DPAD_LEFT: _go(-1)
			JOY_BUTTON_DPAD_UP: _resize(1.0)
			JOY_BUTTON_DPAD_DOWN: _resize(-1.0)
			JOY_BUTTON_START: _open(_places[(_places.find(place) + 1) % _places.size()])
			JOY_BUTTON_BACK: _hide = not _hide


func _stick(a: JoyAxis) -> float:
	var v := Input.get_joy_axis(0, a)
	return 0.0 if absf(v) < 0.16 else v


func _process(delta: float) -> void:
	if cam == null:
		return
	_slow = lerpf(_slow, delta, 0.05) if _slow > 0.0 else delta
	_yaw -= _stick(JOY_AXIS_RIGHT_X) * 1.9 * delta
	_pitch = clampf(_pitch - _stick(JOY_AXIS_RIGHT_Y) * 1.5 * delta, -1.5, 1.5)
	cam.basis = Basis.from_euler(Vector3(_pitch, _yaw, 0))
	var go := Vector3(_stick(JOY_AXIS_LEFT_X), _stick(JOY_AXIS_TRIGGER_RIGHT) - _stick(JOY_AXIS_TRIGGER_LEFT), _stick(JOY_AXIS_LEFT_Y))
	go += Vector3(float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)), float(Input.is_physical_key_pressed(KEY_E)) - float(Input.is_physical_key_pressed(KEY_Q)), float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W)))
	var flat := Basis(Vector3.UP, _yaw)
	cam.position += (flat * Vector3(go.x, 0, go.z) + Vector3(0, go.y, 0)) * delta * (4.5 if Input.is_physical_key_pressed(KEY_SHIFT) else 1.7)
	_said_for -= delta
	_draw_marks()
	_words()


func _physics_process(_delta: float) -> void:
	if cam == null:
		return
	var fwd := -cam.global_basis.z
	var q := PhysicsRayQueryParameters3D.create(cam.global_position, cam.global_position + fwd * 70.0)
	q.hit_back_faces = true
	_hit = get_world_3d().direct_space_state.intersect_ray(q)
	# the mark nearest the crosshair is the one the wheel and X work on
	var best := 0.05
	var found := -1
	for i in _marks().size():
		var d := (_middle(_marks()[i]) - cam.global_position)
		var off := d.normalized().distance_to(fwd)
		if off < best:
			best = off
			found = i
	if found >= 0:
		_pick = found


func _middle(m: Dictionary) -> Vector3:
	if m.has("box"):
		var b: Array = m["box"]
		return Vector3(b[0] + b[3], b[1] + b[4], b[2] + b[5]) * 0.5
	return Vector3(m["at"][0], m["at"][1], m["at"][2])


func _tone(kind: String) -> Color:
	for t: Array in TOOLS:
		if t[0] == kind:
			return t[3]
	return Color.WHITE


func _wire(b: Array, c: Color) -> void:
	var lo := Vector3(b[0], b[1], b[2])
	var hi := Vector3(b[3], b[4], b[5])
	for e: Array in [[0, 1], [1, 3], [3, 2], [2, 0], [4, 5], [5, 7], [7, 6], [6, 4], [0, 4], [1, 5], [2, 6], [3, 7]]:
		for k: int in e:
			_lines.surface_set_color(c)
			_lines.surface_add_vertex(Vector3(hi.x if k & 1 else lo.x, hi.y if k & 2 else lo.y, hi.z if k & 4 else lo.z))


func _draw_marks() -> void:
	_lines.clear_surfaces()
	for l: Label3D in _names:
		l.visible = false
	_cross.visible = not _hide
	if _hide:
		return
	_lines.surface_begin(Mesh.PRIMITIVE_LINES)
	for a: Vector3 in [Vector3.RIGHT, Vector3.UP, Vector3.BACK]:           # where it points now
		if not _hit.is_empty():
			for s: float in [-0.03, 0.03]:
				_lines.surface_set_color(_tone(String(TOOLS[_tool][0])))
				_lines.surface_add_vertex((_hit["position"] as Vector3) + a * s)
	for a: Vector3 in [Vector3.ZERO, Vector3.ZERO]:
		_lines.surface_set_color(Color(1, 1, 1, 0))
		_lines.surface_add_vertex(a)
	var i := 0
	for m: Dictionary in _marks():
		var c := _tone(String(m["kind"]))
		c.a = 1.0 if i == _pick else 0.55
		var mid := _middle(m)
		if m.has("box"):
			_wire(m["box"], c)
		else:
			_wire(_r(mid - Vector3.ONE * 0.05) + _r(mid + Vector3.ONE * 0.05), c)
			if m.has("size") and i == _pick:
				for k in 48:
					for e in 2:
						var t := (k + e) * TAU / 48.0
						_lines.surface_set_color(Color(c, 0.4))
						_lines.surface_add_vertex(mid + Vector3(cos(t), 0, sin(t)) * float(m["size"]))
		if i >= _names.size():
			var n := Label3D.new()
			n.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			n.no_depth_test = true
			n.fixed_size = true
			n.pixel_size = 0.0011
			n.render_priority = 110
			n.outline_render_priority = 109
			add_child(n)
			_names.append(n)
		_names[i].text = "%d" % (i + 1)
		_names[i].modulate = c
		_names[i].position = mid
		_names[i].visible = true
		i += 1
	if _first != null and not _hit.is_empty():
		_wire(_box(String(TOOLS[_tool][0]), _first, _hit["position"]), Color(_tone(String(TOOLS[_tool][0])), 0.9))
	_lines.surface_end()


func _words() -> void:
	_hud.visible = not _hide
	_line.visible = not _hide
	if _hide:
		return
	var t := "%s    %.0f frames a second    at %.2f, %.2f, %.2f\n" % [place.capitalize(), 1.0 / maxf(_slow, 0.0001), cam.position.x, cam.position.y, cam.position.z]
	for i in TOOLS.size():
		t += ("\n> %d  %s: %s" if i == _tool else "\n   %d  %s%s") % [i + 1, TOOLS[i][1], TOOLS[i][2] if i == _tool else ""]
	t += "\n"
	var i := 0
	for m: Dictionary in _marks():
		if i > 17:
			t += "\n   and %d more" % (_marks().size() - i)
			break
		t += "\n%s %d  %s" % [">" if i == _pick else "  ", i + 1, String(m["kind"]).capitalize() if m["kind"] != "hovering" else "Take away"]
		i += 1
	_hud.text = t
	_line.text = (_said if _said_for > 0.0 else "") + "\n\nMouse or right stick: look    WASD, Q, E or left stick, triggers: move    Click or A: mark    1 to 6 or LB, RB: tool" \
		+ "\nWheel or up, down: size    X: take the mark off    L or Y: kind of light" \
		+ "\n, and . or left, right: the chapters' cameras    Tab or Start: other place    H or Select: hide    Esc twice: leave"


## --test DIR: what a hand would do, with pictures of it
func _try(out: String) -> void:
	DirAccess.make_dir_recursive_absolute(out)
	var snap := func(name_: String) -> void:
		for i in 6:
			await get_tree().physics_frame
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, name_])
	await snap.call("0_first")
	_go(12)
	await snap.call("1_shot")
	for k: Array in [[3, Vector3(-6.0, 1.7, 2.0), Vector3(-9, 2.1, 2.7), Vector3(-9, 1.3, 1.8)], [0, Vector3(-6.0, 1.5, -2.0), Vector3(-9, 1.0, -2.6), Vector3(-9, 0.6, -1.9)], [4, Vector3(-6.0, 1.5, -2.0), Vector3(-8, 0.76, -2.2)], [2, Vector3(-6.0, 1.5, 0.5), Vector3(-7.7, 0.76, 0.6), Vector3(-7.95, 0.95, 0.9)]]:
		_tool_to(k[0])
		for c: Vector3 in k.slice(2):
			_stand(k[1], c, 60.0)
			for i in 4:
				await get_tree().physics_frame
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			press()
		await snap.call("2_%s" % TOOLS[k[0]][0])
	print("[studio] ", JSON.stringify(_marks()))
	while not _marks().is_empty():
		_pick = 0
		_drop()
	await snap.call("3_after")
	get_tree().quit()
