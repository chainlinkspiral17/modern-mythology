extends RefCounted
## Stroll: walking about in a place that is really there (draft 1, 2026-12-30), for PlaceOpening.gd and StageView.gd alike.
##
## Andy, 2026-12-29: "I want to do my own looking in the game", and of the first street one could walk: "it's slick, very nice". W A S D and the mouse, or the two
## sticks; Q and E (the triggers) go down and up; Shift is faster. Not through a wall, and not off the land.
##
##   of(place) -> Dictionary     how far one may go there (resources/stages/real_walks.json), or {}
##   begin(place, camera) -> bool
##   step(delta)                 once a picture; then `at` and `way` are where one stands and looks
##   turn(event)                 the mouse
##   end()
##
## A place's walk: "in": [x0, y0, z0, x1, y1, z1]; "out": [[x, z, turned, from e, to e, from f, to f, how high], …], boxes one can't go into;
## "floor": [[x, y], …] along "by" ("x" or "z"): where the ground falls, how low one may go there.

const WALKS := "res://resources/stages/real_walks.json"
static var _all := {}
var at := Vector3.ZERO
var way := Vector3.ZERO
var lens := 58.0
var _where := {}


static func of(place: String) -> Dictionary:
	if _all.is_empty() and FileAccess.file_exists(WALKS):
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(WALKS))
		_all = d if d is Dictionary else {}
	return _all.get(place, {})


func begin(place: String, cam: Camera3D) -> bool:
	_where = of(place)
	if _where.is_empty():
		return false
	way = Vector3(clampf(cam.global_rotation.x, -1.2, 1.2), cam.global_rotation.y, 0.0)
	at = clear(cam.global_position)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	return true


func end() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


static func hint() -> String:
	if not Input.get_connected_joypads().is_empty():
		return "left stick walks, right stick looks, triggers down and up     Y  back to the story"
	return "W A S D walks, the mouse looks, Q down, E up, Shift faster     J  back to the story"


func turn(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		var by := (event as InputEventMouseMotion).relative * 0.0022
		way = Vector3(clampf(way.x - by.y, -1.4, 1.4), way.y - by.x, 0.0)


func step(d: float) -> void:
	var key := func(k: Key) -> float: return 1.0 if Input.is_physical_key_pressed(k) else 0.0
	var pad := func(a: JoyAxis) -> float:
		var v := Input.get_joy_axis(0, a) if not Input.get_connected_joypads().is_empty() else 0.0
		return signf(v) * maxf(absf(v) - 0.15, 0.0) / 0.85
	way.y -= pad.call(JOY_AXIS_RIGHT_X) * 1.9 * d
	way.x = clampf(way.x - pad.call(JOY_AXIS_RIGHT_Y) * 1.4 * d, -1.4, 1.4)
	var go := Vector3(key.call(KEY_D) - key.call(KEY_A) + pad.call(JOY_AXIS_LEFT_X), 0.0, key.call(KEY_S) - key.call(KEY_W) + pad.call(JOY_AXIS_LEFT_Y)).limit_length(1.0)
	go = go.rotated(Vector3.UP, way.y)
	go.y = (key.call(KEY_E) - key.call(KEY_Q)) * 0.6 + (pad.call(JOY_AXIS_TRIGGER_RIGHT) - pad.call(JOY_AXIS_TRIGGER_LEFT)) * 0.6
	at = clear(at + go * d * (6.5 if Input.is_physical_key_pressed(KEY_SHIFT) else 2.4))


## the nearest place to this one where somebody can be
func clear(to: Vector3) -> Vector3:
	var a: Array = _where["in"]
	to = to.clamp(Vector3(a[0], a[1], a[2]), Vector3(a[3], a[4], a[5]))
	var low: Array = _where.get("floor", [])
	if not low.is_empty():
		var t := to.x if String(_where.get("by", "x")) == "x" else to.z
		var y := float(low[0][1])
		for i in low.size() - 1:
			if t >= float(low[i][0]):
				y = lerpf(float(low[i][1]), float(low[i + 1][1]), clampf((t - float(low[i][0])) / maxf(float(low[i + 1][0]) - float(low[i][0]), 0.01), 0.0, 1.0))
		to.y = maxf(to.y, y + 0.3)
	for i in 3:                                # along the wall rather than stop at it
		for b: Array in _where.get("out", []):
			var about := Basis(Vector3.UP, deg_to_rad(float(b[2])))
			var q := (to - Vector3(b[0], 0.0, b[1])) * about
			if to.y > float(b[7]) or q.x < float(b[3]) or q.x > float(b[4]) or q.z < float(b[5]) or q.z > float(b[6]):
				continue
			var ways := [float(b[3]) - q.x, float(b[4]) - q.x, float(b[5]) - q.z, float(b[6]) - q.z]
			var best := 0
			for j in 4:
				if absf(ways[j]) < absf(ways[best]):
					best = j
			to += about * (Vector3(ways[best], 0, 0) if best < 2 else Vector3(0, 0, ways[best])) * 1.001
	return to
