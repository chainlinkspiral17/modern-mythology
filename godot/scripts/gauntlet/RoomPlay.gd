extends "res://scripts/gauntlet/GauntletRoom.gd"
## RoomPlay — the room on a night that is a play (draft 1, 2027-01-01): Hector at the grill, plates and bills, the dark, and people who talk to
## each other. The rules are PlayNight.gd, the things PlayThings.gd, the dark RoomDark.gd, what lies over it PlayHud.gd. Every other night
## goes through GauntletRoom.gd as it did.
##
## Andy, 2027-01-01: "I want each to feel like a living one act play."
##
## What the room does by itself never stops you: while people talk you can look at them, walk away, or stand still and hear the end of it.

const Play := preload("res://scripts/gauntlet/PlayNight.gd")
const PlayHud := preload("res://scripts/gauntlet/PlayHud.gd")
const Things := preload("res://scripts/gauntlet/PlayThings.gd")
const Dark := preload("res://scripts/gauntlet/RoomDark.gd")
const PropKit := preload("res://scripts/vn/StageProps.gd")
const WHO := {"Stranger": "stranger", "Frasier": "frasier", "Patron": "patron", "Man on the phone": "caller", "Nicola": "nicola", "Elicia": "elicia", "Hector": "hector"}

var pl := {}                             ## the room's own places for a play
var dark: Node3D
var _set := {}                           ## what stands about: id -> node
var _cover := 0.0                        ## a hand over the flashlight
var _cover_to := 0.0
var _among: Array = []                   ## who is talking to whom just now
var _coming: Array = []                                      # cooked, and not set down yet
var _carried: Node3D = null
var _hk := {"does": "", "t": 0.0}        ## what Hector is doing
var _spat: Node3D
var _hints := false
var _hint := 0
var _gas := 1.0
var _flash_to := 0.0
var _mute: Array = []                    ## the jukebox's hum and the tube's: they stop with the power
var _sat := false


func _hud() -> Control:
	return PlayHud.new()


func _rules() -> RefCounted:
	return Play.new() if playing() else Night.new()


func playing() -> bool:
	return String(d.get("rules", "")) == "play"


func _raise() -> void:
	super()
	if stage == null:
		return
	pl = room.get("play", {})
	dark = Dark.new()
	stage.add_child(dark)
	dark.call("open", stage, room)


func _fetch() -> void:
	super()
	if playing():
		for who: String in (d["people"] as Dictionary).keys() + d["crew"]:
			dark.call("solid", stage.get("_who")[who]["node"])


func _set_out() -> void:
	super()
	for id: String in _set:
		(_set[id] as Node3D).queue_free()
	_set = {}
	if dark != null:
		dark.call("all_out")
		for who: String in ["stranger", "frasier", "patron", "caller", "nicola", "elicia"]:
			dark.call("flame", "candle#" + who, null)
		dark.set("much", 0.0)
		dark.set("flash", 0.0)
	_hush_machines(false)
	_flash_to = 0.0
	_cover = 0.0
	_cover_to = 0.0
	_among = []
	_sat = false
	_glance = false
	if not playing() or night == null or mode == "front":
		return
	for who: String in night.get("people"):
		if not night.get("people")[who]["here"] and _sitting.has(who):
			_sitting.erase(who)
			stage.call("here", who, false)
	var c: Dictionary = pl["cook"]
	_put_down("griddle", Things.griddle(), c["griddle"])
	_put_down("breaker", Things.breaker(), pl["breaker"]["at"], float(pl["breaker"]["turn"]))
	(_set["breaker"].get_node("door") as Node3D).rotation.y = 0.0
	cue([{"who": "hector", "here": true, "at": c["at"], "yaw": c["yaw"], "now": true, "do": "stand"}])
	_cooks()


## the people of this night, where base looks at "comes": a play says it in its rules, not in its file
func begin(guided: bool) -> void:
	if playing():
		for who: String in d["people"]:
			d["people"][who]["comes"] = 99
	_hints = guided and playing()
	_hint = 0
	if playing():
		dark.call("dawn", 0.0)
	_coming = []
	if is_instance_valid(_carried):
		_carried.queue_free()
	_carried = null
	await super(guided)


func _stand(spot: String) -> void:
	super(spot)
	if playing() and night != null:                      # the rules have drawn who is here: they sit down in the same dip of the lights
		for who: String in night.get("people"):
			if night.get("people")[who]["here"] and not _sitting.has(who):
				_lamp(who, float(_seat(who).get("lamp", 1.0)))
				cue(_seat(who)["start" if _seat(who).has("start") else "sit"])
				_sitting[who] = true


# ── things on tables ──

func _put_down(id: String, n: Node3D, where: Array, yaw := 0.0) -> void:
	_take_away(id)
	stage.add_child(n)
	n.position = _v(where)
	n.rotation.y = deg_to_rad(yaw)
	_set[id] = n
	dark.call("solid", n, 0.0012)


func _take_away(id: String) -> void:
	if _set.has(id):
		(_set[id] as Node3D).queue_free()
		_set.erase(id)


func _table(who: String) -> Dictionary:
	return pl["tables"][_seat_id(who)]


func _serve(who: String, item: String) -> void:
	var t := _table(who)
	if item == "coffee":
		_put_down("cup#" + who, PropKit.make("cup"), t["cup"], float(_seat(who).get("cup_yaw", 30.0)))
	else:
		_put_down("plate#" + who, Things.dish(String(d["menu"][item]["look"])), t["plate"], 24.0 * sin(hash(who + item) * 0.01))
		_set["plate#" + who].set_meta("item", item)


func _eaten(who: String) -> void:
	var id := "plate#" + who
	if _set.has(id) and _set[id].has_meta("item"):
		var what := String(d["menu"][_set[id].get_meta("item")]["look"])
		_put_down(id, Things.dish(what, true), _table(who)["plate"], 40.0)


## what is on the fire and what stands ready, as the rules have it
func _kitchen() -> void:
	var want := {}
	var k := 0
	for q: Dictionary in night.get("cook"):
		want["pan%d" % k] = String(d["menu"][q["item"]]["look"])
		k += 1
	for i in 2:
		var id := "pan%d" % i
		if not want.has(id):
			_take_away(id)
		elif not _set.has(id) or _set[id].get_meta("look") != want[id]:
			_put_down(id, Things.pan(want[id]), pl["cook"]["pans"][i], 8.0 - 20.0 * i)
			_set[id].set_meta("look", want[id])
	var slots: Array = pl["pass"]
	var full := {}
	for q: Dictionary in night.get("up"):
		if q.has("slot"):
			full[int(q["slot"])] = q
	for q: Dictionary in night.get("up"):
		if not q.has("slot") and not _coming.has(q):
			for i in slots.size():
				if not full.has(i):
					q["slot"] = i
					full[i] = q
					break
	for i in slots.size():
		var id := "pass%d" % i
		if not full.has(i):
			_take_away(id)
		elif not _set.has(id) or _set[id].get_meta("item") != full[i]["item"]:
			_put_down(id, Things.dish(String(d["menu"][full[i]["item"]]["look"])), slots[i], 30.0 * i)
			_set[id].set_meta("item", full[i]["item"])


func _candle(who: String, yes: bool) -> void:
	var id := "candle#" + who
	var at_ := _v(_table(who)["candle"])
	if yes:
		_put_down(id, Things.candle(), _table(who)["candle"])
		dark.call("flame", id, at_ + Vector3(0, 0.108, 0))
		dark.call("light", id, at_ + Vector3(0, 0.18, 0), 3.6, Color(1.0, 0.72, 0.40), {"energy": 1.1})
		SFXBank.play("vn_light_switch", 0.15)
	else:
		_take_away(id)
		dark.call("flame", id, null)
		dark.call("light", id)


# ── Hector ──

func _hk_do(what: String, seconds := 0.0) -> void:
	_hk = {"does": what, "t": seconds}


## he stands over his grill, a hand with the spatula going, the other on the edge of the plate
func _cooks() -> void:
	var c: Dictionary = pl["cook"]
	_hk_do("cook", 5.0 + 4.0 * randf())
	var at_: Array = c["at"]
	var side := randf() < 0.5
	cue([{"who": "hector", "do": "stand", "yaw": float(c["yaw"]) + (0.10 if side else -0.08), "lean": 0.12, "bow": 0.34, "look": [at_[0] + (0.15 if side else -0.25), 1.22, 4.85],
		"r": {"at": [-0.20 if side else -0.06, 1.30, 0.40], "fingers": [0.30, -0.45, 0.85], "palm": [0.55, -0.75, -0.25], "pose": "easy", "jig": [0.035, 0.030, 0.030, 0.55], "elbow": [-0.8, -0.5, -0.2]},
		"l": {"at": [0.30, 1.235, 0.30], "fingers": [-0.35, -0.10, 0.9], "palm": [0, -1, 0], "pose": "easy"}}])


func _hector(delta: float) -> void:
	_hk_holds()
	if not _hk.has("t") or String(_hk["does"]) == "":
		return
	_hk["t"] = float(_hk["t"]) - delta
	if float(_hk["t"]) > 0.0:
		return
	match String(_hk["does"]):
		"cook":
			if randf() < 0.22 and (night.get("cook") as Array).is_empty():       # nothing on: he turns round and looks at the floor
				_hk_do("looks", 4.0)
				cue([{"who": "hector", "do": "stand", "yaw": 2.5, "look": [at.x, at.y, at.z] if randf() < 0.5 else [-4.0, 1.3, -1.0], "r": {"at": [-0.28, 1.15, 0.20], "fingers": [0.2, -0.2, 0.9], "palm": [0, -1, 0], "pose": "easy"}}])
			else:
				_cooks()
		"talks":
			_cooks()
		_:
			_cooks()


## from the grill to where it can be taken: the plate goes in his hand, and along the steel to its place
func _plates_up() -> void:
	for q: Dictionary in night.get("up"):
		if not q.has("slot") and not _coming.has(q):
			_coming.append(q)
	if String(_hk["does"]) == "carries" or _coming.is_empty():
		return                                                # he's on his way: what came up meanwhile goes with it, or after it
	var run := _run
	var c: Dictionary = pl["cook"]
	_hk_do("carries", 99.0)
	var carried: Node3D = Things.dish(String(d["menu"][_coming[0]["item"]]["look"]))
	(stage.get("_who")["hector"]["node"] as Node3D).add_child(carried)
	_carried = carried
	_hk_holds()
	cue([{"who": "hector", "do": "walk", "to": c["pass_at"], "speed": 0.95, "l": {"at": [0.20, 1.26, 0.27], "fingers": [-0.35, 0.0, 0.9], "palm": [-0.1, 1.0, 0.0], "pose": "easy", "elbow": [0.8, -0.6, -0.1]}, "then": {"do": "stand", "yaw": 0.55, "look": [-1.3, 1.15, 4.84]}}])
	await _slow(1.2)
	if run != _run:
		return
	cue([{"who": "hector", "do": "stand", "yaw": 0.55, "lean": 0.16, "look": [-1.3, 1.15, 4.84], "l": {"at": [0.10, 1.18, 0.50], "fingers": [-0.35, 0.0, 0.9], "palm": [-0.1, 1.0, 0.0], "pose": "easy", "elbow": [0.8, -0.6, -0.1]}}])
	await _slow(0.7)
	if run != _run:
		return
	var from: Vector3 = carried.global_position if is_instance_valid(carried) else _v(pl["pass"][0])
	_carried = null
	if is_instance_valid(carried):
		carried.queue_free()
	var before := _set.keys()
	_coming = []
	_kitchen()
	var k := 0
	for i in (pl["pass"] as Array).size():
		var id := "pass%d" % i
		if _set.has(id) and not before.has(id):
			var n: Node3D = _set[id]
			var to := n.position
			n.position = Vector3(minf(from.x, to.x), to.y, to.z)
			var t := n.create_tween()
			t.tween_interval(0.05 + 0.22 * k)
			t.tween_property(n, "position", to, 0.18 + 0.28 * absf(to.x - n.position.x)).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
			k += 1
	SFXBank.play("vn_cup_down", 0.45)
	await _slow(0.5)
	if run != _run:
		return
	cue([{"who": "hector", "do": "walk", "to": c["at"], "speed": 0.95, "then": {"do": "stand", "yaw": c["yaw"]}}])
	_hk_do("back", 1.6)
	if not _coming.is_empty():
		await _slow(1.5)
		if run == _run and String(_hk["does"]) != "carries":
			_plates_up()


## the plate stays level on his open hand
func _hk_holds() -> void:
	if not is_instance_valid(_carried):
		return
	var g: Transform3D = stage.get("_who")["hector"]["body"].call("grip", "l")
	_carried.transform = Transform3D(Basis(Vector3.UP, 0.4), (stage.call("_bones_to", "hector") as Transform3D) * (g * Vector3(0, 0.10, 0.02)) + Vector3(0, 0.012, 0))


func _hk_faces() -> void:
	if String(_hk["does"]) == "carries":
		return
	_hk_do("talks", 6.0)
	cue([{"who": "hector", "do": "stand", "yaw": 1.45 if String(night.get("spot")) == "counter" else 2.6, "look": [at.x, at.y, at.z], "l": {"at": [0.30, 1.15, 0.16], "fingers": [-0.3, -0.3, 0.9], "palm": [0, -1, 0], "pose": "easy"}}])


# ── what there is to turn to ──

func _place(on: String) -> Variant:
	if (d["people"] as Dictionary).has(on):
		return _places[_seat_id(on)] if _sitting.has(on) else null
	return _v(pl["marks"][on]) if (pl["marks"] as Dictionary).has(on) else null


func marks() -> Array:
	if not playing():
		return super()
	var out: Array = []
	if night == null or String(night.get("over")) != "" or _sat:
		return out
	var spot: String = night.get("spot")
	var got := {}
	for o: Dictionary in night.call("offers"):
		var on: String = o["on"]
		if got.has(on):
			continue
		got[on] = true
		var p: Variant = _place(on)
		if p == null:
			continue
		var who: bool = (d["people"] as Dictionary).has(on)
		out.append({"on": on, "at": p, "kind": "person" if who else "thing", "name": String(d["people"][on]["name"]) if who else String({"hector": "Hector", "pass": "Ready", "coffee": "Coffee", "till": "The register", "light": "Under the counter", "faith": "Faith", "stool": "An empty stool", "panel": "The breaker box", "glass": "The front glass"}[on]),
			"tag": _how(on) if who else ""})
	for who: String in night.call("at", spot):                   # and whoever wants nothing
		if not got.has(who) and _sitting.has(who):
			out.append({"on": who, "at": _places[_seat_id(who)], "kind": "person", "name": String(d["people"][who]["name"]), "tag": _how(who)})
	for s: String in d["spots"]:
		if s != spot:
			var wants := PackedStringArray()
			for who: String in night.call("at", s):
				if _sitting.has(who) and _calls(who) != "":
					wants.append(_calls(who))
			if s == "counter" and not (night.get("up") as Array).is_empty():
				wants.append("Hector has %s up" % _and(PackedStringArray((night.get("up") as Array).map(func(q: Dictionary) -> String: return "the " + String(d["menu"][q["item"]]["short"])))))
			out.append({"on": "spot:" + s, "at": _v(room["spots"][s]["sign"]), "kind": "spot", "name": String(d["spots"][s]), "tag": ". ".join(wants), "hot": s == "door" and int(night.get("part")) == 3})
	return out


## what can be seen of how somebody is doing
func _how(who: String) -> String:
	var p: Dictionary = night.get("people")[who]
	match String(p["stage"]):
		"new":
			return "Hasn't ordered"
		"more":
			return "Looking round for you"
		"done":
			return "Finished" + (", and paid" if p["billed"] else "")
	if (p["due"] as Array).is_empty():
		return "Eating"
	return "Waiting for the " + _and(PackedStringArray((p["due"] as Array).map(func(i: String) -> String: return String(d["menu"][i]["short"]))))


## the same, across the room: only what would make you go there
func _calls(who: String) -> String:
	var p: Dictionary = night.get("people")[who]
	var n := String(d["people"][who]["name"])
	if p["stage"] == "new":
		return n + " hasn't ordered"
	if p["stage"] == "more":
		return n + " is looking round for you"
	for h: Dictionary in night.get("hands"):
		if h["item"] in p["due"]:
			return n + " is waiting for the " + String(d["menu"][h["item"]]["short"])
	return ""


func _offers_on(on: String) -> Array:
	if not playing():
		return super(on)
	if on.begins_with("spot:"):
		return [{"id": "walk:" + on.get_slice(":", 1), "label": "Walk over", "cost": 0, "why": ""}]
	return (night.call("offers") as Array).filter(func(o: Dictionary) -> bool: return String(o["on"]) == on)


func _plate_up() -> void:
	if not playing():
		super()


func _find_wanted() -> void:
	if not playing():
		super()
		return
	_wanted = null
	_wanted_on = ""
	if not hud.guide.is_empty() and not hud.guide_done and _hints:
		var s := String(night.get("spot"))
		match _hint:
			0:
				for who: String in night.call("present"):
					if night.get("people")[who]["stage"] == "new" and String(d["people"][who]["at"]) == s:
						_wanted_on = who
			1:
				_wanted_on = "hector" if s == "counter" else "spot:counter"
			4:
				_wanted_on = "light" if s == "counter" else "spot:counter"
	if _wanted_on.begins_with("spot:"):
		_wanted = _v(room["spots"][_wanted_on.get_slice(":", 1)]["sign"])
	elif _wanted_on != "":
		_wanted = _place(_wanted_on)


## the guide: one thing at a time, and it stays until it is done. Nothing is locked meanwhile
func _hint_done(i: int) -> bool:
	match i:
		0:
			return not (night.get("pad") as Array).is_empty() or int(night.get("served")) > 0 or not (night.get("rail") as Array).is_empty() or not (night.get("cook") as Array).is_empty()
		1:
			return (night.get("pad") as Array).is_empty() and (not (night.get("cook") as Array).is_empty() or not (night.get("up") as Array).is_empty() or int(night.get("served")) > 0)
		2:
			return int(night.get("served")) >= 2
		3:
			return (night.get("people") as Dictionary).values().any(func(p: Dictionary) -> bool: return p["billed"]) or int(night.get("part")) >= 2
		4:
			return bool(night.get("light"))
		5:
			return (night.get("people") as Dictionary).values().any(func(p: Dictionary) -> bool: return (p["said"] as Dictionary).has("dark"))
		_:
			return bool(night.get("known")) or int(night.get("part")) >= 3


func _guide_now() -> void:
	if not _hints or busy and hud.guide.is_empty():
		return
	var all: Array = d["guide"]
	if not hud.guide.is_empty() and not hud.guide_done and _hint_done(_hint):
		hud.guide_done = true
		hud.guide["left"] = 2.0
		SFXBank.play("lore_token_reveal", 0.3)
	if hud.guide_done:
		hud.guide["left"] = float(hud.guide["left"]) - get_process_delta_time()
		if float(hud.guide["left"]) > 0.0:
			return
		hud.guide = {}
		hud.guide_done = false
		_hint += 1
	if hud.guide.is_empty():
		while _hint < all.size() and _hint_done(_hint):
			_hint += 1
		if _hint >= all.size():
			_hints = false
			_shown()
			return
		if _hint == 4 and int(night.get("part")) < 2 or _hint == 3 and not (night.get("people") as Dictionary).values().any(func(p: Dictionary) -> bool: return p["stage"] in ["done", "more"]):
			return                                            # not yet: nothing is asked for that can't be done
		hud.guide = {"step": _hint, "of": all.size(), "do": String(all[_hint]["do"]), "how": String(all[_hint]["how"]), "last": false}


## it has been shown once: from now on this night starts without
func _shown() -> void:
	var g: Dictionary = kept.get("guided", {})
	g[scenario_id] = true
	kept["guided"] = g
	_keep()


func _process(delta: float) -> void:
	if not playing() or night == null or mode == "front" or stage == null:
		super(delta)
		return
	var g: Dictionary = hud.guide
	var was: bool = hud.guide_done
	super(delta)
	hud.guide = g
	hud.guide_done = was
	if mode != "play" and mode != "end":
		return
	_guide_now()
	_hector(delta)
	_lights(delta)
	if mode == "play" and not busy and not hud.talk.is_empty():
		_glance = false
	if _telling and not _among.is_empty():
		pass
	elif not _among.is_empty():                               # they have said it: back to their plates
		for who: String in _among:
			if _sitting.has(who):
				_look_at(who, false)
		_among = []


func _lights(delta: float) -> void:
	_cover = move_toward(_cover, _cover_to, delta * 3.0)
	dark.set("flash", move_toward(float(dark.get("flash")), _flash_to, delta * (1.1 if _flash_to > 0.0 else 0.6)))
	if float(dark.get("much")) <= 0.0:
		return
	var cam: Camera3D = stage.get("camera")
	var b := cam.global_transform.basis
	if bool(night.get("light")) and not _sat:
		var e := 1.0 - _cover
		dark.call("light", "hand", cam.global_position + b * Vector3(0.20, -0.22, 0.0), 13.0, Color(1.0, 0.94, 0.82), {"energy": 1.9 * e, "hard": 1.0, "aim": (-b.z + b.x * 0.01 - b.y * 0.02).normalized(), "wide": 21.0, "breathes": 0.01})
		dark.call("light", "spill", cam.global_position + b * Vector3(0.16, -0.30, -0.35), 3.4, Color(1.0, 0.86, 0.66).lerp(Color(1.0, 0.16, 0.06), _cover), {"energy": lerpf(0.42, 0.24, _cover), "breathes": 0.02})
	else:
		dark.call("light", "hand")
		dark.call("light", "spill")
	var g := _v(pl["cook"]["griddle"])
	_gas = move_toward(_gas, 1.0, delta * 0.12)
	dark.call("light", "gas", g + Vector3(0, 0.02, -0.42), 2.2 + 0.8 * _gas, Color(0.34, 0.46, 1.0).lerp(Color(0.9, 0.7, 0.5), 0.35), {"energy": 0.55 * _gas, "breathes": 0.16})
	dark.call("light", "gas2", g + Vector3(0, 0.45, 0.0), 1.9, Color(0.50, 0.52, 0.9), {"energy": 0.35 * _gas, "breathes": 0.2})


func _hush_machines(yes: bool) -> void:
	if stage == null:
		return
	var life: Node3D = stage.get("life")
	if life == null:
		return
	if _mute.is_empty():
		for p: Node in life.find_children("*", "AudioStreamPlayer3D", true, false):
			var s: AudioStream = (p as AudioStreamPlayer3D).stream
			if s != null and ("jukebox" in s.resource_path or "tube" in s.resource_path):
				_mute.append([p, (p as AudioStreamPlayer3D).volume_db])
		for l: Dictionary in life.get("_lights"):
			_mute.append([l, float(l.get("much", 0.0)), float(l.get("base", 0.0))])
	for m: Array in _mute:
		if m[0] is Dictionary:
			m[0]["much"] = 0.0 if yes else m[1]
			m[0]["base"] = 0.0 if yes else m[2]
		else:
			(m[0] as AudioStreamPlayer3D).volume_db = -80.0 if yes else m[1]


# ── showing it ──

func _hand() -> void:
	super()


func _rest() -> void:
	super()
	if playing() and mode == "rest":
		hud.menu_head = ["THE BLACKOUT", "A moment", "The clock doesn't mind."]


func _sound(n: Dictionary) -> float:
	var long := super(n)
	if playing() and String(n["t"]) == "say":
		var who := String(WHO.get(String(n.get("char", "")), ""))
		if who in _among:                                      # the one who talks looks at the other, and the other looks back
			for w: String in _among:
				var to: String = _among[1] if w == _among[0] else _among[0]
				if w == "hector":
					_hk_do("talks", long + 1.5)
					cue([{"who": w, "do": "stand", "yaw": 2.9, "look": to}])
				elif _sitting.has(w) and (to == "hector" or _sitting.has(to)):
					stage.call("act", w, {"look": to})
	return long


func _look_at(who: String, yes: bool) -> void:
	if not playing():
		super(who, yes)
		return
	if who == "hector" or not _sitting.has(who):
		return
	stage.call("act", who, {"look": [at.x, at.y - 0.04, at.z] if yes else _table(who)["plate"]})


func _settle(who: String) -> void:
	if playing():
		_look_at(who, false)
	else:
		super(who)


func _close(who: String) -> bool:
	return super(who) if who != "hector" else String(night.get("spot")) == "counter"


func _one(e: Dictionary) -> void:
	if not playing():
		await super(e)
		return
	var run := _run
	var line := String(e.get("line", ""))
	var who := String(e.get("who", "")) if e.get("who", "") is String else ""
	match String(e["ev"]):
		"walk":
			_cover_to = 0.0
			await _walk(String(e["from"]), String(e["to"]))
		"wait":
			_glance = true
			_tell([line])
			await _wait(1.2)
			_glance = false
		"says":
			if line == "":
				return
			if who == "hector":
				_hk_faces()
				if String(night.get("spot")) == "counter":
					_aim = _v(pl["cook"]["face"])
				await _tell([line], true)
			elif who == "" or who == "john" or not _sitting.has(who):
				await _tell([line], true)
			else:
				_look_at(who, true)
				if not bool(e.get("aside", false)) and _close(who):
					_aim = _face(who)
				await _tell([line], true)
				if run == _run and not bool(e.get("aside", false)) and night.get("talking") == "":
					_settle(who)
		"ask":
			var rs: Array = []
			for r: Dictionary in night.get("rows"):
				rs.append({"say": String(r.get("say", "")), "text": _bare(String(lines[r["say"]]["text"])) if r.has("say") else String(r["text"]), "hides": false})
			if String(e["of"]) == "till":
				_aim = _v(pl["marks"]["till"])
			elif _sitting.has(String(e["of"])):
				_look_at(String(e["of"]), true)
				_aim = _face(String(e["of"]))
			hud.talk = rs
			hud.pick = 0
			_mouse(false)
		"left":
			pass
		"order":
			_look_at(who, true)
			_aim = _face(who)
			await _wait(0.4)
			SFXBank.play("vn_paper", 0.3)
			await _tell([line], true)
			if run == _run:
				_settle(who)
		"rail":
			_aim = _v(pl["marks"]["hector"])
			_hk_faces()
			SFXBank.play("vn_paper", 0.5)
			_kitchen()
			_tell([line])
			await _wait(0.9)
		"up":
			_plates_up()
			if line != "":
				_tell([line], false, true)
		"take":
			_aim = _v(pl["marks"]["pass"])
			await _wait(0.3)
			_kitchen()
			_coming = _coming.filter(func(q: Dictionary) -> bool: return (night.get("up") as Array).any(func(u: Dictionary) -> bool: return is_same(u, q)))
			if _coming.is_empty() and is_instance_valid(_carried):   # taken out of his very hand
				_carried.queue_free()
				_carried = null
			SFXBank.play("vn_cup_down", 0.35)
			hud.flash["hands"] = 1.0
			await _wait(0.3)
		"back":
			SFXBank.play("vn_cup_down", 0.25)
		"pour":
			_aim = Vector3(0.0, 1.16, 3.72)
			SFXBank.play("vn_pour", 0.5)
			_put_down("cup#mine", PropKit.make("cup"), [-0.12, 1.108, 3.66], 200)
			_tell([line])
			await _wait(1.3)
			_take_away("cup#mine")
			hud.flash["hands"] = 1.0
		"put":
			_aim = (_v(_table(who)["plate"]) + _places[_seat_id(who)]) * 0.5
			await _wait(0.35)
			_serve(who, String(e["item"]))
			SFXBank.play("vn_cup_down", 0.5)
			_look_at(who, false)
			_tell([line])
			await _wait(1.0)
		"slip":
			SFXBank.play("vn_paper", 0.6)
			hud.flash["slip"] = 1.0
			_tell([line])
			await _wait(0.5)
		"bill":
			_aim = _face(who)
			_put_down("slip#" + who, Things.slip(3), _table(who)["slip"], 20)
			SFXBank.play("vn_paper", 0.5)
			cue([{"who": who, "look": _table(who)["slip"]}])
			await _wait(0.8)
			if run != _run:
				return
			_look_at(who, true)
			await _tell([line], true)
			if run != _run:
				return
			if String(e["how"]) == "old" or String(e["how"]) == "wrong" and who != "elicia":
				_take_away("slip#" + who)
			_settle(who)
		"wave":
			_eaten(who)
			_tell([line, String(e.get("says", ""))], false, true)
		"more", "done":
			_eaten(who)
		"among":
			_among = e["who"]
			_glance = true
			_tell((e["lines"] as Array).map(func(l: Array) -> String: return l[1]), false, true)
			_glance = false
		"happens":
			await _happened(e)
		"gets_up":
			_sitting.erase(who)
			signs.call("dip", func() -> void: cue(_seat(who)["go"]))
			_gone_after(who, 9.0)
			await _wait(0.6)
		"comes":
			SFXBank.play("vn_shop_bell" if not who in KITCHEN else "vn_door_close", 0.45)
			_lamp(who, float(_seat(who).get("lamp", 1.0)))
			cue(_seat(who)["come"])
			_seat_after(who, float(_seat(who)["come_for"]))
			_tell([line], false, true)
		"goes":
			await _leaves(e)
		"click":
			await _goes_dark(e)
		"light":
			_aim = _v(pl["marks"]["light"])
			await _wait(0.6)
			SFXBank.play("vn_light_switch", 0.5)
			_tell([line])
			_aim = null
			await _wait(1.2)
		"cover":
			_aim = _face(who)
			await _wait(0.4)
			if bool(e["candle"]):
				_candle(who, false)
			_cover_to = 1.0
			if line != "":
				await _tell([line], true)
			else:
				await _wait(0.5)
		"uncover":
			_cover_to = 0.0
			if bool(e["candle"]):
				_candle(who, true)
			_settle(who)
		"candle":
			if _close(who):
				_aim = _v(_table(who)["candle"])
				await _wait(0.4)
			_candle(who, bool(e["on"]))
			_tell([line])
			await _wait(0.9)
		"note":
			hud.flash["note"] = 1.0
			hud.noted = [note_says(String(e["k"])), 5.0]
		"inertia":
			hud.flash["inertia"] = 1.0
		"pet":
			_aim = _places["faith"]
			dog.set("look", at)
			dog.set("wag", 0.7)
			_tell([line])
			await _wait(1.8)
			dog.set("wag", 0.05)
		"voice":
			if String(night.get("spot")) == "door":
				_aim = _v(pl["marks"]["glass"])
			await _tell([line], true)
		"headlights":
			_hush_line()
			signs.call("sign_", "lights", true)
			_flash_to = 0.85
			_glance = true
			if _range.is_empty():
				_aim = _v(pl["marks"]["glass"])
			for w: String in _sitting:
				if w != "hector":
					stage.call("act", w, {"look": pl["marks"]["glass"]})
			await _tell(e["lines"], true)
			_glance = false
			SFXBank.play("vn_door_close", 0.25)
		"knocks":
			SFXBank.play("vn_door_close", 0.3)
			hud.noted = ["They knock again", 4.0]
		"drives_off":
			_flash_to = 0.0
			signs.call("sign_", "lights", false)
			for w: String in _sitting:
				_look_at(w, false)
			if line != "":
				await _tell([line], true)
		"panel":
			_aim = _v(pl["marks"]["panel"])
			await _wait(0.5)
			if _set.has("breaker"):
				create_tween().tween_property(_set["breaker"].get_node("door"), "rotation:y", -1.9, 0.7)
			SFXBank.play("vn_door_open", 0.25)
			await _tell([line], true)
		"lights_on":
			await _comes_back(line)
		"sit":
			await _sits(line)
		"ends":
			await _ends(e)


func note_says(k: String) -> String:
	return String(d["notes"][k]).format({"culprit": String(d["people"][night.get("culprit")]["name"]), "sought": String(d["people"][night.get("sought")]["name"])})


## what the room does by itself
func _happened(e: Dictionary) -> void:
	var line := String(e["line"])
	match String(e["what"]):
		"flash":
			_flash_to = 1.0
			dark.set("flash", 1.0)
			_glance = true
			_tell([line], false, true)
			await _wait(0.35)
			_flash_to = 0.0
			dark.set("flash", 0.25)
			await _wait(0.25)
			dark.set("flash", 0.8)
			_glance = false
			return
		"flame":
			_gas = 2.2
		"burn":
			signs.call("sign_", "grill", true)
			_gone_quiet("grill", 7.0)
		"glass", "pan":
			SFXBank.play("vn_cup_down", 0.6)
		"extra":
			_kitchen()
	_tell([line], false, true)


func _gone_quiet(sign_: String, seconds: float) -> void:
	var run := _run
	await _slow(seconds)
	if run == _run:
		signs.call("sign_", sign_, false)


func _leaves(e: Dictionary) -> void:
	var run := _run
	var who := String(e["who"])
	var how := String(e["how"])
	if String(e.get("says", "")) != "":
		if _close(who):
			_look_at(who, true)
		await _tell([e["says"]], true)
		if run != _run:
			return
	if how in ["met", "taken"] and String(e["line"]) != "":
		_tell([e["line"]])
	_sitting.erase(who)
	_candle(who, false)
	signs.call("dip", func() -> void:
		cue(_seat(who)["go"])
		if who == "stranger" or how == "paid":
			_take_away("slip#" + who)
			_put_down("cash#" + who, PropKit.make("bills"), _table(who)["slip"]))
	SFXBank.play("vn_shop_bell" if not who in KITCHEN else "vn_door_close", 0.25)
	_gone_after(who, float(_seat(who)["go_for"]))
	if not how in ["met", "taken"] and String(e["line"]) != "":
		_tell([e["line"]], false, true)
	# nobody is just gone: you watch them to the door, and then see what they left
	var was := way
	await _wait(0.45)
	await _watch(who, 2.8)
	if run != _run:
		return
	if _set.has("cash#" + who) and String(night.get("spot")) == String(d["people"][who]["at"]):
		_aim = _v(_table(who)["slip"])
		await _wait(1.1)
	elif run == _run:
		_aim = at - Basis.from_euler(Vector3(was.x, was.y, 0)).z * 4.0
		await _wait(0.4)


## the eye goes along with somebody who walks
func _watch(who: String, seconds: float) -> void:
	var run := _run
	var t := 0.0
	while t < seconds and run == _run:
		_aim = stage.call("face_of", who)
		await get_tree().process_frame
		t += get_process_delta_time()


## all of it, at once
func _goes_dark(e: Dictionary) -> void:
	var run := _run
	_hush_line()
	_say += 1
	_queue = []
	hud.words = ""
	hud.guide = {} if _hint < 4 else hud.guide
	_hint = maxi(_hint, 4)
	SFXBank.play("vn_light_switch", 0.9)
	dark.set("much", 1.0)
	_hush_machines(true)
	signs.call("all_quiet")
	for who: String in night.get("people"):                   # whoever was up is back where they were, before anybody can see
		if night.get("people")[who]["here"] and not _sitting.has(who):
			_sitting[who] = true
			stage.call("here", who, true)
			cue(_seat(who)["start" if _seat(who).has("start") else "sit"])
	_glance = true
	await _wait(1.6)
	if run != _run:
		return
	await _tell(e["lines"], true)
	_glance = false


func _comes_back(line: String) -> void:
	_cover_to = 0.0
	_hush_machines(false)
	for who: String in d["people"]:
		if _set.has("candle#" + who):
			dark.call("flame", "candle#" + who, null)
	for s: Array in [[0.55, 0.07], [1.0, 0.10], [0.35, 0.06], [0.8, 0.09], [0.0, 0.0]]:          # it catches, drops, and catches
		dark.set("much", s[0])
		SFXBank.play("vn_light_switch", 0.25)
		await _wait(s[1])
	dark.set("much", 0.0)
	for who: String in _sitting:
		var other: Array = _sitting.keys().filter(func(w: String) -> bool: return w != who)
		if not other.is_empty() and who != "hector":
			stage.call("act", who, {"look": other[hash(who) % other.size()]})
	_glance = true
	await _tell([line], true)
	_glance = false


## on the customers' side, until the windows go grey
func _sits(line: String) -> void:
	var run := _run
	var s: Dictionary = pl["sit"]
	signs.call("dip", func() -> void:
		at = _v(s["eye"])
		way = Vector3(deg_to_rad(float(s["look"][1])), deg_to_rad(float(s["look"][0])), 0)
		_range = []
		_aim = null
		_sat = true)
	await _wait(0.8)
	_glance = true
	await _tell([line], true)
	for w: String in d["people"]:                              # the candles go, one at a time
		if run == _run and _set.has("candle#" + w):
			_candle(w, false)
			await _wait(0.7)
	if run == _run:
		_cover_to = 1.0
		var t := create_tween()                              # and the windows turn grey
		t.tween_method(func(k: float) -> void: dark.call("dawn", k), 0.0, 1.0, 7.0)
		_glance = false


func _ends(e: Dictionary) -> void:
	var run := _run
	var how := String(e["how"])
	hud.guide = {}
	_hints = false
	_glance = true
	if how == "dark":
		for who: String in d["people"]:
			if _set.has("candle#" + who):
				_candle(who, false)
				await _wait(1.0)
	if how in ["empty", "furniture"]:
		SFXBank.play("loss_thud", 0.5)
	for k: String in night.get("end_lines"):
		if run != _run:
			return
		for who: String in d["people"]:                       # it is about somebody: they are looked at
			if k == "bo_%s_ep_stay" % d["people"][who]["short"] and _sitting.has(who):
				_aim = _face(who)
		if k == "bo_ep_hector":
			_cooks()
			_aim = _v(pl["cook"]["face"])
		await _tell([k], true)
	if run != _run:
		return
	_glance = false
	if _hints:
		_hints = false
		hud.guide = {}
		_shown()
	var won: int = night.get("won")
	SFXBank.play("win_chord" if won > 0 else "loss_thud", 0.5)
	kept["wins" if won > 0 else "losses"] = int(kept.get("wins" if won > 0 else "losses", 0)) + 1
	var key := "ends_" + scenario_id
	var ends: Dictionary = kept.get(key, {})
	ends[how] = true
	kept[key] = ends
	if won > 0:
		var out: Dictionary = kept.get("won", {})
		out[scenario_id] = true
		kept["won"] = out
		if GauntletState.collect_card(card):
			_new_card = card
	_keep()
	mode = "end"
	var of: Array = d["ends"][how]
	var names := {}
	for k: String in ["culprit", "sought"]:
		names[k] = String(d["people"][night.get(k)]["name"]).replace("The ", "the ")
	var said := String(of[2]).format(names)
	var then := String(d["coda"].get(String(night.get("hl_end")), "")).format(names)
	for s: String in [then, "Tips: $%.2f." % float(night.get("tips"))]:
		if s != "":
			said += " " + s.left(1).to_upper() + s.substr(1)
	if _new_card != "":
		said += " %s is yours to keep." % Deck.title(_new_card)
	hud.menu_head = [String(of[0]), String(of[1]), said.left(1).to_upper() + said.substr(1)]
	hud.menu_card = "fool"
	hud.menu = [{"id": "begin", "label": "Another evening", "note": "somebody else did it"}] + _guide_row("Another evening, with the guide") + [{"id": "leave", "label": "To the cards"}]
	hud.pick = 0
	_mouse(false)
