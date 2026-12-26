extends Node3D
## PaintedRooms — the painted pictures of one locale, and which of its shots
## shows which (draft 1, 2026-12-25). Background3D asks it for a shot's marker
## before the set's own; where this machine has not made the pictures yet
## (tools/splat/lay_room.py) nothing changes and the built set plays as before.
##
## resources/stages/painted_rooms.json:
##   PRESET: {"place":, "first": a shot, "order": [pictures, for reading ahead],
##            "bright": how much lighter than painted, "light": {"key", "ambient", "level"} for the people before it,
##            "shots": {"shot_TYPE_ID": {"see": picture, "at": [across, down], "close": times nearer,
##                      "with": [props always in it], "still": true}},
##            "props": [layers that are only there once a line brings them: [stage:prop card]]}
const PaintedRoom := preload("res://scripts/vn/PaintedRoom.gd")
const RULES := "res://resources/stages/painted_rooms.json"
const KEPT := 4                           # pictures held ready at a time

static var _rules := {}

var rule := {}
var showing := ""                         # the shot on screen, "" while the built set is
var _marks := {}                          # shot -> Marker3D
var _rooms := {}                          # picture -> PaintedRoom
var _used: Array[String] = []             # latest last
var _coming := {}                         # picture -> {"job":, "box":}
var _camera: Camera3D
var _calm: Environment
var _since := 0.0
var _here := {}                           # which of rule["props"] the story has brought in
var _place_in := 0                        # how far along rule["order"] the story is


static func of(preset: String) -> Dictionary:
	if _rules.is_empty() and FileAccess.file_exists(RULES):
		var got: Variant = JSON.parse_string(FileAccess.get_file_as_string(RULES))
		_rules = got if got is Dictionary else {}
	var r: Dictionary = _rules.get(preset, {})
	if r.is_empty() or OS.get_environment("MM_NO_PAINTED") == "1":
		return {}
	for shot: String in r["shots"]:
		if not PaintedRoom.there(r["place"], r["shots"][shot]["see"]):
			return {}
	return r


func open(r: Dictionary, camera: Camera3D) -> void:
	rule = r
	_camera = camera
	_calm = Environment.new()             # the painting's own light and nothing else
	_calm.background_mode = Environment.BG_COLOR
	_calm.background_color = Color.BLACK
	_calm.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	_calm.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	for shot: String in rule["shots"]:
		var m := Marker3D.new()
		m.name = shot
		m.set_meta("painted", shot)
		add_child(m)
		_marks[shot] = m
	_room(rule["shots"][rule["first"]]["see"])


## a shot's camera, exactly where its painting was painted from; null: not one of these
func marker(shot: String) -> Node3D:
	if not _marks.has(shot):
		return null
	var m: Marker3D = _marks[shot]
	if not m.has_meta("fov"):
		var s: Dictionary = rule["shots"][shot]
		var room := _room(s["see"])
		if room == null:
			return null
		var at: Array = s.get("at", [0.5, 0.5])
		var a: Dictionary = room.aim(Vector2(at[0], at[1]), maxf(float(s.get("close", 1.0)), room.close))
		m.position = a["position"]
		m.rotation = a["rotation"]
		m.set_meta("fov", a["fov"])
	return m


## the painted room's light, for whoever stands before it (Background3D.get_scene_light's form)
func light() -> Dictionary:
	var l: Dictionary = rule.get("light", {})
	if l.is_empty():
		return {}
	return {"key": Color(l["key"][0], l["key"][1], l["key"][2]), "ambient": Color(l["ambient"][0], l["ambient"][1], l["ambient"][2]), "level": float(l["level"])}


func first() -> Node3D:
	return marker(rule["first"])


## what the director cut to: one of these, or something of the built set
func cut_to(m: Node3D) -> bool:
	showing = String(m.get_meta("painted")) if m != null and m.has_meta("painted") and _marks.has(String(m.get_meta("painted"))) else ""
	for p: String in _rooms:
		(_rooms[p] as Node3D).visible = false
	if showing == "":
		_camera.environment = null
		return false
	var s: Dictionary = rule["shots"][showing]
	var room := _room(s["see"])
	room.visible = true
	room.tint = Vector3.ONE * float(rule.get("bright", 1.0))
	_lay_out()
	_camera.environment = _calm
	_since = 0.0
	_ahead(s["see"])
	return true


## a thing comes into the room, or goes
func bring(what: String, here: bool) -> void:
	_here[what] = here
	if showing != "":
		_lay_out()


func _lay_out() -> void:
	var s: Dictionary = rule["shots"][showing]
	var room: PaintedRoom = _rooms.get(s["see"])
	if room == null:
		return
	var always: Array = s.get("with", [])
	for l: String in rule.get("props", []):
		if room.layers.has(l):
			(room.layers[l] as Node3D).visible = bool(_here.get(l, false)) or always.has(l)


func _room(picture: String) -> PaintedRoom:
	_used.erase(picture)
	_used.append(picture)
	if not _rooms.has(picture):
		var h := {}
		if _coming.has(picture):
			WorkerThreadPool.wait_for_task_completion(_coming[picture]["job"])
			h = _coming[picture]["box"]["h"]
			_coming.erase(picture)
		var room := PaintedRoom.new()
		room.visible = false
		add_child(room)
		if not room.load_picture(rule["place"], picture, h):
			room.queue_free()
			_used.erase(picture)
			return null
		_rooms[picture] = room
		room.light_up((rule.get("lamps", {}) as Dictionary).get(picture, []))
	while _used.size() > KEPT:
		var old: String = _used[0]
		if _rooms.has(old) and (_rooms[old] as Node3D).visible:
			break
		_used.remove_at(0)
		if _rooms.has(old):
			(_rooms[old] as Node3D).queue_free()
			_rooms.erase(old)
	return _rooms[picture]


## the next picture of the story is unpacked while this one is read
func _ahead(picture: String) -> void:
	var order: Array = rule.get("order", [])
	var i := order.find(picture, _place_in)
	if i < 0:
		i = order.find(picture)
	if i < 0:
		return
	_place_in = i
	var next := ""
	for k in range(i + 1, mini(i + 3, order.size())):
		if not _rooms.has(order[k]) and not _coming.has(order[k]):
			next = order[k]
			break
	if next == "":
		return
	var box := {"h": {}}
	_coming[next] = {"box": box, "job": WorkerThreadPool.add_task(func() -> void: box["h"] = PaintedRoom.unpack(rule["place"], next))}


func _exit_tree() -> void:
	for p: String in _coming:
		WorkerThreadPool.wait_for_task_completion(_coming[p]["job"])
	_coming.clear()
	if _camera != null and is_instance_valid(_camera) and _camera.environment == _calm:
		_camera.environment = null


## the camera is never quite still: half of the way to one side, and slowly over to the other
func _process(d: float) -> void:
	if showing == "" or _camera == null:
		return
	_since += d
	var s: Dictionary = rule["shots"][showing]
	var room: PaintedRoom = _rooms.get(s["see"])
	if room == null or room.move.is_empty() or bool(s.get("still", false)):
		return
	var by: Array = room.move["by"]
	var t := sin(clampf(_since / float(room.move["secs"]), 0.0, 1.0) * PI - PI * 0.5) * 0.5
	if _since > float(room.move["secs"]):
		t = cos((_since / float(room.move["secs"]) - 1.0) * PI) * 0.5
	var m: Marker3D = _marks[showing]
	_camera.global_position = m.global_position + Basis.from_euler(room.lens["rotation"]) * Vector3(by[0], by[1], -float(by[2])) * t
