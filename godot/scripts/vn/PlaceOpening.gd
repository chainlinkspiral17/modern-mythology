extends Control
## PlaceOpening — a painted place shown slowly, before a scene begins (draft 2,
## 2026-12-25). Plays a list of long shots of a PaintedSet, one melting into the
## next, with the rain, the river, the people in it and a neon that has its own mind.
##
##   raise("res://resources/stages/vol5_open_riverboat.json") -> bool     loads all of it
## For a film, by its own clock:
##   play()                                starts; done is sent at the end
##   line(node, voice)                     sent when a line of the scene is due
## In the game, at the reader's pace (quiet: the game plays voices and music):
##   begin(node)                           starts, and never runs ahead of the reader
##   await due(node)                       the quiet before a line; comes back when the line may start
##   on_node(node)                         the line starts: its picture comes, if it was not there yet
##   hurry()                               a press while it is quiet: on, gently
## The scene's own words stay in its scene file: this only says when.

signal done
signal line(node: int, voice: String)

const PaintedSet := preload("res://scripts/vn/PaintedSet.gd")
const ReliefSet := preload("res://scripts/vn/ReliefSet.gd")      # a shot that stands in one painting: "relief": "r18"
const RealPlace := preload("res://scripts/vn/RealPlace.gd")      # a shot in a place that is really there: "real": true (one move, no dissolve inside the same place)
const PlaceLife := preload("res://scripts/vn/PlaceLife.gd")
const PlacePeople := preload("res://scripts/vn/PlacePeople.gd")

var plan := {}
var clock := 0.0
var running := false
var quiet := false                        # the game has the sound
var _life := 0.0                          # rain and water go on whatever the camera does
var _read := -1                           # the line the reader is at; -1: nobody waits for a reader
var _rush := false
var _left := -1                           # a shot left early, melting away: it, the moment it was left, and how far gone
var _left_at := 0.0
var _left_u := 1.0
var _push: Array = []                     # or, in the same place, the camera goes there: from this view, so far gone
var _push_u := 1.0
var fine := 1.0                           # drawn this many times finer than shown
var smooth := Viewport.MSAA_4X
var _coming := {}                         # name -> a shot that is being unpacked: {box, job}
var _sets := {}                           # name -> PaintedSet
var _lives := {}                          # name -> what moves in it, PlaceLife
var exact := false                        # a film taken in pieces: the people walk every step from the start
var _folk: Node = null                    # who is behind the windows, once for all the shots
var _eyes: Array = []                     # two views, so that one shot can melt into the next: {box, view, cam, holder}
var _now := -1
var _ends: PackedFloat32Array = []
var _said := {}
var _noise: Array = []
var _black: ColorRect


func raise(path: String) -> bool:
	var p: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not p is Dictionary:
		return false
	plan = p
	add_to_group("trip_local")             # the game's own full-screen looks stay off
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for s: Dictionary in plan["shots"]:
		if s.has("real"):
			if not RealPlace.there(s.get("place", plan["place"])):
				return false
			continue
		if s.has("relief") and not ReliefSet.there(s.get("place", plan["place"]), s["relief"]):
			return false
		if not s.has("relief") and not PaintedSet.there(s.get("place", plan["place"]), s["set"]):
			return false
	for s: Dictionary in plan["shots"]:
		var what: String = s["set"]
		if not _coming.has(what):              # unpacked behind the picture, one shot ahead of the reader
			var box := {}
			if s.has("real"):
				_coming[what] = {"box": box, "relief": "", "place": s.get("place", plan["place"]), "job": WorkerThreadPool.add_task(func() -> void: box["h"] = RealPlace.unpack(s.get("place", plan["place"]))), "real": s}
				_ends.append((0.0 if _ends.is_empty() else _ends[-1]) + float(s["t"]))
				continue
			_coming[what] = {"box": box, "relief": s.get("relief", ""), "place": s.get("place", plan["place"]), "job": WorkerThreadPool.add_task(func() -> void: box["h"] = ReliefSet.unpack(s.get("place", plan["place"]), s["relief"]) if s.has("relief") else PaintedSet.unpack(s.get("place", plan["place"]), what))}
		_ends.append((0.0 if _ends.is_empty() else _ends[-1]) + float(s["t"]))
	if plan.has("life"):
		var said: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://resources/stages/%s.json" % plan["life"]))
		_folk = PlacePeople.new()
		add_child(_folk)
		_folk.exact = exact
		if not (said is Dictionary and _folk.raise(said)):
			_folk.queue_free()
			_folk = null
	for i in 2:
		var box := SubViewportContainer.new()
		box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		box.stretch = true
		box.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var view := SubViewport.new()
		view.own_world_3d = true
		view.msaa_3d = smooth
		view.scaling_3d_scale = fine
		view.render_target_update_mode = SubViewport.UPDATE_DISABLED
		box.add_child(view)
		var cam := Camera3D.new()
		cam.near = 0.08
		cam.far = 900.0
		view.add_child(cam)
		add_child(box)
		_eyes.append({"box": box, "view": view, "cam": cam, "holds": ""})
	_black = ColorRect.new()
	_black.color = Color.BLACK
	_black.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_black.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_black)
	for s: Dictionary in plan.get("sounds", []):
		if quiet and s.has("music"):
			continue                          # the scene's own music is the game's to play
		var heard := _heard(String(s["src"]), s.has("once"))
		if heard != null:
			var a := AudioStreamPlayer.new()
			a.stream = heard
			a.volume_db = -80.0
			add_child(a)
			_noise.append({"player": a, "of": s, "on": false})
	return true


## what the plan says of the air, or of how much of a thing there is, and what a shot has of its own
func _for_shot(what: String, key: String) -> Dictionary:
	var all: Dictionary = (plan.get(key, {}) as Dictionary).duplicate()
	for s: Dictionary in plan["shots"]:
		if s["set"] == what:
			all.merge(s.get(key, {}), true)
	return all


## the set of a shot, with what moves in it; waits for it where it isn't unpacked yet
func _set_of(what: String) -> Node3D:
	if _sets.has(what):
		return _sets[what]
	var c: Dictionary = _coming[what]
	if int(c["job"]) >= 0:
		WorkerThreadPool.wait_for_task_completion(c["job"])
		c["job"] = -1
	if c.has("real"):
		var there_ := RealPlace.new()
		there_.load_place(c["place"], RealPlace.WHERE, c["box"].get("h", {}))
		(c["box"] as Dictionary).clear()
		there_.sprinklers(c["real"].get("sprinklers", {}))
		for k: String in c["real"].get("look", {}):
			there_.set_all(k, float(c["real"]["look"][k]))
		_sets[what] = there_
		return there_
	var one: Node3D = PaintedSet.new() if c["relief"] == "" else ReliefSet.new()
	one.load_place(c["place"], what if c["relief"] == "" else c["relief"], c["box"].get("h", {}))
	(c["box"] as Dictionary).clear()
	_sets[what] = one
	var stir_ := _for_shot(what, "sway")       # cloth in the wind: "sway": {"by": pixels}
	if stir_.has("by") and one is ReliefSet:
		for m: ShaderMaterial in one.mats:
			m.set_shader_parameter("sway", float(stir_["by"]))
	var sun_up := _for_shot(what, "morning")   # a street painted before sunrise, after it: "morning": {"by": 0 to 1}
	if sun_up.has("by") and one is ReliefSet:
		for m: ShaderMaterial in one.mats:
			m.set_shader_parameter("morning", float(sun_up["by"]))
	var air := _for_shot(what, "air")
	if sun_up.has("by") and one is PaintedSet:
		air["morning"] = float(sun_up["by"])
	one.air = air
	if plan.has("life"):
		var stir := PlaceLife.new()
		if stir.raise("res://resources/stages/%s.json" % plan["life"], one, what):
			one.add_child(stir)
			if air.has("haze"):
				var h: Array = air["haze"]
				stir.haze = Vector4(h[0], h[1], h[2], h[3])
			var much := _for_shot(what, "much")
			for w: String in much:
				stir.part(w, float(much[w]))
			if _folk != null:
				stir.people(_folk.picture(), _folk.covers)
			_lives[what] = stir
		else:
			stir.free()
	return one


## the next shot is put together while this one still plays, and one that is over goes
func _ahead(k: int) -> void:
	if k + 1 < _ends.size() and clock > _ends[k] - float(plan["shots"][k]["t"]) + 1.5:
		var next: String = plan["shots"][k + 1]["set"]
		if not _sets.has(next) and (int(_coming[next]["job"]) < 0 or WorkerThreadPool.is_task_completed(_coming[next]["job"])):
			_set_of(next)


func _let_go(what: String, from: int) -> void:
	for i in range(from, _ends.size()):
		if plan["shots"][i]["set"] == what:
			return
	(_sets[what] as Node).free()
	_sets.erase(what)
	_lives.erase(what)


## a sound of the game's, or one made on this machine that was never imported
func _heard(src: String, once: bool) -> AudioStream:
	var a: AudioStream = null
	if ResourceLoader.exists(src):
		a = load(src)
	elif FileAccess.file_exists(src):
		if src.ends_with(".ogg"):
			a = AudioStreamOggVorbis.load_from_file(src)
		elif src.ends_with(".mp3"):
			a = AudioStreamMP3.new()
			(a as AudioStreamMP3).data = FileAccess.get_file_as_bytes(src)
		else:                                  # .wav, or .sound.bin (tools/splat/city_sounds.py)
			a = AudioStreamWAV.load_from_buffer(FileAccess.get_file_as_bytes(src))
	if not once and a is AudioStreamOggVorbis:
		(a as AudioStreamOggVorbis).loop = true
	elif not once and a is AudioStreamMP3:
		(a as AudioStreamMP3).loop = true
	elif not once and a is AudioStreamWAV:
		var w := a as AudioStreamWAV
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD
		w.loop_end = int(w.get_length() * w.mix_rate)
	return a


func play() -> void:
	clock = 0.0
	running = true
	_step(0.0)


## a press moves on: the next shot comes in as softly as it would have
func hurry() -> void:
	if not running or _now < 0:
		return
	if _read >= 0:
		_rush = true
	else:
		clock = maxf(clock, _ends[_now] - float(plan["dissolve"]) * 0.5)


## at the reader's pace from here on; node: where the reader comes in
func begin(node: int = 0) -> void:
	play()
	_read = node
	if node > 0:                               # back from a save: no long quiet again
		clock = maxf(0.0, _at(node))


## how long the picture still has to itself before this line
func quiet_before(node: int) -> float:
	return _at(node) - clock if running else 0.0


## its place goes, with everything it kept
func over() -> void:
	running = false
	for c: Dictionary in _coming.values():
		if int(c["job"]) >= 0:
			WorkerThreadPool.wait_for_task_completion(c["job"])
			c["job"] = -1
	for s: Node in _sets.values():
		if s.get_parent() == null:
			s.free()
	_sets.clear()
	PaintedSet.forget(String(plan.get("place", "")))
	ReliefSet.forget(String(plan.get("place", "")))
	for s: Dictionary in plan.get("shots", []):
		if s.has("place"):                     # a shot of another place: "place"
			ReliefSet.forget(String(s["place"]))


## the last of it: to black, and out of the black whatever stands behind it by then
func leave() -> void:
	running = false
	var t := create_tween()
	t.tween_property(_black, "color:a", 1.0, 0.3)
	t.tween_callback(func() -> void:
		for e: Dictionary in _eyes:
			(e["box"] as Control).visible = false
			(e["view"] as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED)
	t.tween_interval(0.5)
	t.tween_property(self, "modulate:a", 0.0, 0.5)
	t.tween_callback(queue_free)
	for n: Dictionary in _noise:
		if n["on"]:
			create_tween().tween_property(n["player"], "volume_db", -60.0, 1.2)


func _at(node: int) -> float:
	for l: Dictionary in plan.get("lines", []):
		if int(l["node"]) == node:
			return float(l["at"])
	return -1.0


## the picture alone, for as long as it was given before this line
func due(node: int) -> void:
	var at := _at(node)
	_rush = false
	_read = node
	while running and clock < at - 0.05 and not _rush and is_inside_tree():
		await get_tree().process_frame


## this line starts now; one read faster than it was planned leaves its shot early
func on_node(node: int) -> void:
	_read = node
	var at := _at(node)
	if at < 0.0 or clock >= at:
		return
	var to := 0
	while to < _ends.size() - 1 and at >= _ends[to]:
		to += 1
	if to != _now:
		if plan["shots"][to]["set"] == plan["shots"][_now]["set"]:
			_push = _view_of(_now, clock)
			_push_u = 0.0
		else:
			_left = _now
			_left_at = clock
			_left_u = 0.0
		clock = maxf(clock, _ends[to - 1] + float(plan["dissolve"]) * 0.5)


## the clock may not reach the next line before the reader does: it slows down, and drifts
func _pace(d: float) -> float:
	if _read < 0:
		return d
	for l: Dictionary in plan.get("lines", []):       # past its last line it runs out by itself
		if int(l["node"]) == _read and l.has("out"):
			return d
	var stop: float = _ends[-1] - float(plan["fade_out"]) - 0.5
	for l: Dictionary in plan.get("lines", []):
		if int(l["node"]) > _read:
			stop = minf(stop, float(l["at"]))
	for e: float in _ends:                     # and stays in the shot it is in, rather than hang in the middle of a dissolve
		if stop > e - float(plan["dissolve"]) and stop < e + float(plan["dissolve"]):
			stop = e - float(plan["dissolve"]) * 0.5
	return d * clampf((stop - clock) / 5.0, 0.0, 1.0)


func _process(d: float) -> void:
	if running:
		_step(d)


func _step(d: float) -> void:
	_life = clock + d if _read < 0 else _life + d
	if _folk != null:
		_folk.tick(_life)
	_push_u = minf(1.0, _push_u + d / 3.0)
	clock += _pace(d)
	var n := _ends.size()
	var k := 0
	while k < n - 1 and clock >= _ends[k]:
		k += 1
	_now = k
	var soft := float(plan["dissolve"])
	# the dissolve lies across the join: half before it, half after
	var under := -1
	var much := 1.0
	var then := clock
	if k < n - 1 and clock > _ends[k] - soft * 0.5:
		under = k
		k += 1
		much = (clock - _ends[under] + soft * 0.5) / soft
	elif k > 0 and clock < _ends[k - 1] + soft * 0.5:
		under = k - 1
		much = (clock - _ends[under] + soft * 0.5) / soft
	if _left >= 0:                             # left early: that shot goes, the one that is due comes
		_left_u += d / maxf(soft, 0.1)
		if _left_u >= 1.0 or _left == k:
			_left = -1
		else:
			under = _left
			much = _left_u
			_left_at += d * (1.0 - _left_u)
			then = _left_at
	var top := _eye_of(k, under)
	if under >= 0:
		_show(1 - top, under, 1.0, then)
	else:
		_rest(1 - top)
	_show(top, k, smoothstep(0.0, 1.0, much) if under >= 0 else 1.0, clock)
	move_child(_eyes[top]["box"], 1)           # whichever is coming in lies on top
	_ahead(k)
	var glow := _neon(clock)
	for i in _sets.size():
		var one: String = _sets.keys()[i]
		var lit := glow
		if under >= 0 and one == String(plan["shots"][under]["set"]):      # never two signs in one picture: the one goes out before the other comes on
			lit *= 1.0 - smoothstep(0.0, 0.42, much)
		elif under >= 0 and one == String(plan["shots"][k]["set"]):
			lit *= smoothstep(0.58, 1.0, much)
		_sets[one].set("clock", _life)
		_sets[one].set("neon", lit)
		_sets[one].set("dusk", _dusk(clock))
		if _lives.has(one):
			_lives[one].evening(_dusk(clock))
	var end: float = _ends[-1]
	_black.color.a = maxf(1.0 - smoothstep(0.0, float(plan["fade_in"]), clock), smoothstep(end - float(plan["fade_out"]), end, clock))
	_sound(d, glow, end)
	for l: Dictionary in ([] if _read >= 0 else plan.get("lines", [])):
		if clock >= float(l["at"]) and not _said.has(l["node"]) and not l.has("out"):
			_said[l["node"]] = true
			line.emit(int(l["node"]), String(l.get("voice", "")))
	if clock >= end:
		running = false
		done.emit()


## where the camera of a shot is at a moment: one even drift from before the shot comes in until after it has
## gone, so that it never starts or stops in sight
func _view_of(k: int, then: float) -> Array:
	var s: Dictionary = plan["shots"][k]
	var soft := float(plan["dissolve"]) * 0.5
	var u := (then - (_ends[k] - float(s["t"])) + soft) / (float(s["t"]) + 2.0 * soft)
	var way: Array = s.get("path", [s["from"], s["to"]] if s.has("from") else [])
	var v := []
	var x := u * (way.size() - 1)
	var i := clampi(int(floorf(x)), 0, way.size() - 2)
	x -= i
	for j in 6:
		var a := float(way[i][j])
		var b := float(way[i + 1][j])
		var before := float(way[i - 1][j]) if i > 0 else 2.0 * a - b          # as even as a crane: a curve through the places it is given
		var after := float(way[i + 2][j]) if i + 2 < way.size() else 2.0 * b - a
		v.append(a + 0.5 * x * (b - before + x * (2.0 * before - 5.0 * a + 4.0 * b - after + x * (3.0 * (a - b) + after - before))))
	return v


## the view that shows this shot already, or the one that is free for it
func _eye_of(k: int, other: int) -> int:
	for i in 2:
		if int(_eyes[i].get("shot", -1)) == k and not (other >= 0 and int(_eyes[1 - i].get("shot", -1)) == k):
			return i
	for i in 2:
		if other >= 0 and int(_eyes[i].get("shot", -1)) == other:
			return 1 - i
	return k % 2


func _show(i: int, k: int, much: float, then: float) -> void:
	var e: Dictionary = _eyes[i]
	var s: Dictionary = plan["shots"][k]
	e["shot"] = k
	var view: SubViewport = e["view"]
	var it := _set_of(s["set"])
	if it.get_parent() != view:
		if _sets.has(e["holds"]) and (_sets[e["holds"]] as Node).get_parent() == view:
			view.remove_child(_sets[e["holds"]])
			_let_go(e["holds"], k)
		if it.get_parent() != null:
			it.get_parent().remove_child(it)
		view.add_child(it)
		e["holds"] = s["set"]
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	(e["box"] as Control).visible = true
	(e["box"] as Control).modulate.a = much
	var v := _view_of(k, then)
	if _push_u < 1.0 and then == clock:
		for j in 6:
			v[j] = lerpf(float(_push[j]), float(v[j]), smoothstep(0.0, 1.0, _push_u))
	var cam: Camera3D = e["cam"]
	cam.position = Vector3(v[0], v[1], v[2]) + Vector3(sin(_life * 0.31), sin(_life * 0.23 + 1.0), sin(_life * 0.27 + 2.0)) * Vector3(0.012, 0.008, 0.012)
	var w: Dictionary = s.get("wide", {})       # "wide": {"turn": radians, "lens": a share of its lens}: on an ultrawide a shot sees past the edge of its paintings; full from 21:9 on, nothing at 16:9
	var how := clampf((size.x / maxf(size.y, 1.0) - 16.0 / 9.0) / 0.55, 0.0, 1.0) if not w.is_empty() else 0.0
	cam.rotation = Vector3(float(v[3]) + sin(_life * 0.29) * 0.0012, float(v[4]) + float(w.get("turn", 0.0)) * how + sin(_life * 0.21 + 2.0) * 0.0014, 0.0)
	cam.fov = float(v[5]) * lerpf(1.0, float(w.get("lens", 1.0)), how)
	cam.current = true
	if it is RealPlace:
		(it as RealPlace).look(cam)
		return
	if s.has("near_soft") or it.air.has("near_soft"):
		it.mat.set_shader_parameter("near_soft", float(s.get("near_soft", it.air.get("near_soft", 0.0))))
	if _lives.has(s["set"]):
		_lives[s["set"]].said = clock
		_lives[s["set"]].tick(_life, cam)


func _rest(i: int) -> void:
	(_eyes[i]["box"] as Control).visible = false
	(_eyes[i]["view"] as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED


## the light goes while the picture plays: "dusk": [[second, how far], ...]
func _dusk(t: float) -> float:
	var keys: Array = plan.get("dusk", [])
	for i in range(keys.size() - 1, -1, -1):
		if t >= float(keys[i][0]):
			if i == keys.size() - 1:
				return float(keys[i][1])
			return lerpf(float(keys[i][1]), float(keys[i + 1][1]), smoothstep(float(keys[i][0]), float(keys[i + 1][0]), t))
	return 0.0


func _neon(t: float) -> float:
	return _between(plan.get("neon", [[0, 1]]), t) * (0.965 + 0.035 * sin(t * 41.0) * sin(t * 7.3))


## a value that is given at some moments, at any other
func _between(keys: Array, t: float) -> float:
	var v := float(keys[0][1])
	for i in keys.size():
		if t < float(keys[i][0]):
			break
		v = float(keys[i][1])
		if i + 1 < keys.size():
			v = lerpf(v, float(keys[i + 1][1]), clampf((t - float(keys[i][0])) / maxf(float(keys[i + 1][0]) - float(keys[i][0]), 0.001), 0.0, 1.0))
	return v


func _sound(d: float, glow: float, end: float) -> void:
	for n: Dictionary in _noise:
		var of: Dictionary = n["of"]
		var a: AudioStreamPlayer = n["player"]
		if not n["on"] and clock >= float(of["at"]):
			n["on"] = true
			a.play()
		if not n["on"]:
			continue
		if not a.playing and not of.has("once"):
			a.play()
		var up := clampf((clock - float(of["at"])) / float(of.get("rise", 0.05 if of.has("once") else 2.5)), 0.0, 1.0)
		up *= 1.0 - smoothstep(end - float(plan["fade_out"]) - 0.6, end, clock)
		if of.has("neon"):
			up *= clampf(glow, 0.02, 1.0)
		a.volume_db = _between(of["keys"], clock) + linear_to_db(maxf(up, 0.0001)) if of.has("keys") else float(of["db"]) + linear_to_db(maxf(up, 0.0001))


func _exit_tree() -> void:
	over()
