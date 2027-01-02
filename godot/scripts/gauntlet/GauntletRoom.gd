extends Control
## GauntletRoom — the tarot gauntlet played from inside the room (draft 1, 2027-01-01).
##
## Andy, 2027-01-01: "a rebuilt tarot gauntlet starting with the diner and using the newest assets … a streamlined and playable version of
## the game with a FPS view, able to look around the fixed perspectives depending on the locale, with clear and minimal UI to allow for
## choices. Easy first scenario should be a guided tutorial showing how the systems work for a few turns, then letting the players finish
## it. Any subsequent restarts will start fresh without the tutorial unless selected."
##
## The rules are RoomNight.gd, the words resources/scenes/gauntlet/<script>.json, the room the same painted diner and the same people the
## novel's chapter 0 has (StageView, SplatStage). This puts an eye in it, shows what the rules say happened, and asks what next.
## The old gauntlet (scenes/games/TarotGauntletGame) stands beside it, unchanged.
##
## Andy, after playing it: "tutorial zipping by, it should remain visible for players", "all the controls should be available with a mouse or
## joystick." So a step of the guide stays until it is done, an arrow points at what is wanted, and nothing needs a key:
##   mouse    look: move it · do: click · which of several: wheel · cards, the room's turn, a rest: right click
##   gamepad  look: right stick · next thing: left stick or the cross · do: A · cards and the rest: X · the room's turn: Y · a rest: Start
##   keys     as extras: A D, Space, C, R, Tab, Esc

signal game_ended(outcome: String, summary: Dictionary)
signal older_wanted(scenario: Dictionary)          ## one of the older gauntlet's scenarios was picked on the front page

const StageView := preload("res://scripts/vn/StageView.gd")
const LipSync := preload("res://scripts/vn/LipSync.gd")
const Night := preload("res://scripts/gauntlet/RoomNight.gd")
const Hud := preload("res://scripts/gauntlet/RoomHud.gd")
const Signs := preload("res://scripts/gauntlet/RoomSigns.gd")
const Dog := preload("res://scripts/gauntlet/FaithDog.gd")
const Front := preload("res://scripts/gauntlet/RoomFront.gd")
const Table := preload("res://scripts/gauntlet/FrontTable.gd")
const Deck := preload("res://scripts/gauntlet/Deck.gd")
const KEPT := "user://gauntlet_room.json"
const HERE := "res://resources/games/gauntlet_room/"
const SONG := "res://assets/audio/bgm/vol5_cicadas_dusk.ogg"
const NAMES := {"till": "The register", "coffee": "Coffee", "rag": "The counter", "faith": "Faith", "penny": "A scratched penny", "pass": "Order up"}

const KITCHEN: Array[String] = ["frasier", "nicola"]         ## who comes and goes by the kitchen door

var scenario_id := "the_leap"
var room_id := "diner"
var d := {}
var room := {}
var lines := {}                          ## key -> the line's node
var night: RefCounted
var view: SubViewportContainer
var stage: Node3D
var hud: Control
var signs: Node3D
var dog: Node3D
var front: Control                       ## the front page: all the cards, and what each has
var table: Node3D
var card := "fool"                       ## whose night this is: the card a win collects, and the one the front page opens on
var mode := "front"                      ## front, play, rest (paused), end
var busy := false                        ## something is happening that the player waits for
var at := Vector3(0, 1.5, 0)
var way := Vector3.ZERO                  ## tip, turn
var lens := 50.0
var _aim: Variant = null                 ## where the eye is being turned to, in the room
var _hurry := 1.0
var _clock := 0.0
var _range: Array = []
var _voice := AudioStreamPlayer.new()
var _say := 0                            ## which telling this is: a newer one ends the older
var _skip := false
var _track := {}
var _said := 0.0
var _mute_len := 0.0
var _places := {}                        ## on -> Vector3
var _talked_to := ""
var _mouse_look := Vector2.ZERO
var _sitting := {}                       ## who has a seat
var _dog_at := "counter"
var _run := 0                            ## this night: whatever was still going on from the last one stops
var _tune := ""                         ## what played before the room, to go back to
var _forced := {}                        ## tests: {"guide": bool, "seed": int}
var kept := {}
var _plate_there := false
var _plates := 0                         ## how many were taken tonight: the line is said once
var _new_card := ""                      ## collected tonight, and not seen on the front page yet
var _pads := {}                          ## every gamepad that was touched: Steam can hand over a second, virtual one
var _wanted: Variant = null              ## where the thing that is wanted next stands: the guide's, or what puts the room right
var _wanted_on := ""
var _glance := false                     ## something is going on, and one may look about meanwhile


class Eye extends RefCounted:
	var at := Vector3.ZERO
	var way := Vector3.ZERO
	var lens := 50.0
	var of: Control
	func step(delta: float) -> void:
		of.call("_eye", delta)
	func turn(_event: InputEvent) -> void:
		pass
	func end() -> void:
		pass

var eye := Eye.new()


## true where this machine has everything the room needs
static func there(id := "diner") -> bool:
	if not FileAccess.file_exists(HERE + "room_%s.json" % id) or not Dog.there():
		return false
	var spec: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://resources/stages/sets/%s.json" % id))
	if not spec is Dictionary or not FileAccess.file_exists(String(spec["splat"]).replace(".walk.bin", ".set.bin")):
		return false
	for who: String in spec["cast"]:
		if not ResourceLoader.exists(StageView.SplatStage.figure(String(spec["cast"][who]["model"]))):
			return false
	return true


## true where this machine has everybody a night brings
static func there_for(id: String, where := "diner") -> bool:
	if not there(where):
		return false
	var night_: Variant = JSON.parse_string(FileAccess.get_file_as_string(HERE + id + ".json"))
	var guests: Dictionary = (JSON.parse_string(FileAccess.get_file_as_string(HERE + "room_%s.json" % where)) as Dictionary).get("guests", {})
	if not night_ is Dictionary:
		return false
	for who: String in (night_["people"] as Dictionary).keys() + night_.get("crew", []):
		if guests.has(who) and not ResourceLoader.exists(StageView.SplatStage.figure(String(guests[who]["model"]))):
			return false
	return true


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	for g: String in ["ui", "game_surface", "trip_local", "looks_itself"]:
		add_to_group(g)
	var screen := get_node_or_null("/root/ScreenMgr")
	if screen != null:
		screen.call("request_wide", self)
	_scenario(scenario_id)
	room_id = String(d["set"])
	room = JSON.parse_string(FileAccess.get_file_as_string(HERE + "room_%s.json" % room_id))
	if FileAccess.file_exists(KEPT):
		var k: Variant = JSON.parse_string(FileAccess.get_file_as_string(KEPT))
		kept = k if k is Dictionary else {}
	for p: String in room["at"]:
		_places[p] = _v(room["at"][p])
	var back := ColorRect.new()
	back.color = Color.BLACK
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(back)
	_voice.bus = "Voice" if AudioServer.get_bus_index("Voice") >= 0 else "Master"
	add_child(_voice)
	var layer := CanvasLayer.new()
	layer.layer = 60
	add_child(layer)
	hud = _hud()
	hud.room = self
	layer.add_child(hud)
	front = Front.new()
	front.set("room", self)
	front.visible = false
	layer.add_child(front)
	front.connect("play", _play)
	front.connect("older", func(s: Dictionary) -> void:
		_run += 1
		older_wanted.emit(s))
	front.connect("left", _leave)
	visibility_changed.connect(func() -> void: layer.visible = visible)
	_tune = String(AudioMgr.get("_current_src"))
	AudioMgr.call("stop_bgm")
	_raise()


## what lies over the room, and the rules of a night: a night that is a play has its own (RoomPlay.gd)
func _hud() -> Control:
	return Hud.new()


func _rules() -> RefCounted:
	return Night.new()


func _exit_tree() -> void:
	if _tune != "":
		AudioMgr.call("play_bgm", _tune)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _scenario(id: String) -> void:
	scenario_id = id
	d = JSON.parse_string(FileAccess.get_file_as_string(HERE + id + ".json"))
	lines = {}
	var also: Variant = d.get("also", [])
	for f: String in (also if also is Array else [also]) + [d["script"]]:      # what several nights say is said once
		var script: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://resources/scenes/gauntlet/%s.json" % f))
		for n: Dictionary in script["nodes"]:
			lines[String(n["key"])] = n


## how somebody comes, sits and goes tonight: the same person can have another seat on another night
func _seat(who: String) -> Dictionary:
	return room["people"][_seat_id(who)]


func _seat_id(who: String) -> String:
	return String((d["people"][who] as Dictionary).get("place", who))


## the light that goes with somebody, as much of it as their seat needs: under the counter's own lamps less than in a booth
func _lamp(who: String, much: float) -> void:
	for l: OmniLight3D in (stage.get("_who")[who]["node"] as Node3D).find_children("*", "OmniLight3D", false, false):
		if not l.has_meta("full"):
			l.set_meta("full", l.light_energy)
		l.light_energy = float(l.get_meta("full")) * much


## whoever is only here on some nights is fetched the first time they are wanted
func _fetch() -> void:
	var guests: Dictionary = room.get("guests", {})
	for who: String in (d["people"] as Dictionary).keys() + d.get("crew", []):
		if guests.has(who) and not (stage.get("_who") as Dictionary).has(who):
			stage.call("_bring", who, guests[who])
			stage.call("here", who, false)


static func _v(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


# ── the room ──

func _raise() -> void:
	if not there(room_id):                       # the front page still opens, with the cards on black: the older scenarios play anywhere
		front.set("here", false)
		_front()
		return
	var spec: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://resources/stages/sets/%s.json" % room_id))
	(spec["cast"] as Dictionary).merge((room.get("cast", {}) as Dictionary).duplicate(), true)
	(spec["cast"] as Dictionary).erase("_note")
	if view != null:
		view.queue_free()
	view = StageView.new()
	view.soft = false
	view.tune = room.get("people_look", {})
	add_child(view)
	move_child(view, 1)
	if not bool(view.call("raise", spec, true)):
		push_warning("[GauntletRoom] no such room on this machine: %s" % room_id)
		view.queue_free()
		view = null
		front.set("here", false)
		_front()
		return
	stage = view.stage
	stage.set("talk_room", 0.0)
	eye.of = self
	stage.set("stroll", eye)
	signs = Signs.new()
	stage.add_child(signs)
	signs.call("open", stage, room)
	if ResourceLoader.exists(SONG):
		signs.call("tune", load(SONG))
	dog = Dog.new()
	stage.add_child(dog)
	dog.call("wake")
	table = Table.new()
	stage.add_child(table)
	table.call("lay", room["table"], Deck.ORDER)
	front.set("table", table)
	_fit()
	get_viewport().size_changed.connect(_fit)
	_front()


## the room is drawn at the screen's own pixels: a view inside a scaled canvas would be 720 lines blown up
func _fit() -> void:
	if view == null:
		return
	var area := get_viewport_rect().size
	var k := maxf(get_viewport().get_screen_transform().get_scale().y, 0.1)
	view.set_anchors_preset(Control.PRESET_TOP_LEFT)
	view.scale = Vector2.ONE / k
	view.size = (area * k).round()
	view.position = Vector2.ZERO
	var st := get_node_or_null("/root/Settings")
	if st != null and st.has_method("get_3d_scale"):
		view.call("fine", float(st.call("get_3d_scale")))


func cue(list: Array) -> void:
	for c: Dictionary in list:
		stage.call("_do", c, false)


## everybody as they are when a night begins
func _set_out() -> void:
	signs.call("all_quiet")
	for p: String in ["bills", "paperback", "mandala_notebook", "cup#mine", "rag", "coffee_pot", "plate#up", "tape_recorder"]:
		cue([{"prop": p, "gone": true}])
	for who: String in stage.get("_who"):
		cue([{"prop": "cup#" + who, "gone": true}, {"prop": "plate#" + who, "gone": true}, {"prop": "plate#up_" + who, "gone": true}])
		if who != "john":
			stage.call("here", who, false)
	_sitting = {}
	signs.call("only", (d["things"] as Dictionary).keys().filter(func(t: String) -> bool: return not (d["things"][t] as Dictionary).has("gift")))
	cue([{"prop": "coffee_pot", "at": [0.10, 1.108, 3.76], "yaw": 115}, {"prop": "rag", "at": [-0.72, 1.112, 3.70], "yaw": 18}])
	for who: String in d["people"]:
		_lamp(who, float(_seat(who).get("lamp", 1.0)))
		if int(d["people"][who]["comes"]) <= 1:
			cue(_seat(who)["start" if _seat(who).has("start") else "sit"])
			_sitting[who] = true
	var s: Dictionary = room["spots"]["counter"]
	dog.call("put", _v(s["dog"]), deg_to_rad(float(s["dog_yaw"])), "lie")
	dog.set("look", null)
	dog.set("wag", 0.05)
	_dog_at = "counter"


## the front page, seen from a seat at the counter. `won` is a card that was just collected: it turns over there
func _front(won := "") -> void:
	mode = "front"
	_run += 1
	busy = false
	_hush()
	night = null
	hud.night = null
	hud.menu = []
	hud.menu_card = ""
	hud.guide = {}
	hud.talk = []
	if view != null:
		_inside()
		_set_out()
		cue([{"prop": "rag", "gone": true}, {"prop": "coffee_pot", "gone": true}])
		table.visible = true
		for who: String in stage.get("_who"):          # nobody's elbows on the cards
			stage.call("here", who, false)
		dog.visible = false
		_range = []
		_aim = null
	front.call("open", card, won)
	_mouse(false)


func _play(n: Dictionary, guided: bool) -> void:
	if String(n["id"]) != scenario_id:
		_scenario(String(n["id"]))
	card = String(front.get("card"))
	begin(guided)


func _leave() -> void:
	_run += 1
	_hush()
	_mouse(false)
	game_ended.emit("none", {"scenario": scenario_id})


func begin(guided: bool) -> void:
	_run += 1
	var run := _run
	mode = "play"
	busy = true
	front.visible = false
	hud.menu = []
	hud.menu_card = ""
	hud.talk = []
	hud.hand_open = false
	hud.guide = {}
	hud.omens = []
	hud.point = {}
	hud.big = ["", 0.0]
	_hush()
	_mouse(true)
	if guided:                                 # from now on a fresh start goes without, unless it is asked for
		var g: Dictionary = kept.get("guided", {})
		g[scenario_id] = true
		kept["guided"] = g
		_keep()
	night = _rules()
	var ev: Array = night.call("begin", d, int(_forced.get("seed", randi())), guided)
	signs.call("dip", func() -> void:
		_inside()
		_fetch()
		table.visible = false
		dog.visible = true
		stage.call("here", "john", false)
		_set_out()
		_plates = 0
		_plate_there = false
		_plate_up()
		hud.night = night
		hud.heat = 0.0
		_stand(String(d["start"])))
	await _wait(1.0)
	if run != _run:
		return
	_tell(d.get("open", ["open_1", "open_2"]) if not guided else d.get("open_guided", ["open_2"]))
	await _wait(0.6)
	if run != _run:
		return
	await _show(ev)
	if run == _run:
		busy = false


func _inside() -> void:
	if String(stage.get("_wing")) != "":
		stage.call("_to_wing", "")


func _keep() -> void:
	var f := FileAccess.open(KEPT, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(kept, " "))


func _stand(spot: String) -> void:
	var s: Dictionary = room["spots"][spot]
	at = _v(s["eye"])
	way = Vector3(deg_to_rad(float(s["look"][1])), deg_to_rad(float(s["look"][0])), 0)
	_range = s.get("range", [])
	_aim = null


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds and is_inside_tree():
		await get_tree().process_frame
		t += get_process_delta_time() * _hurry


# ── the eye ──

func _toward(p: Vector3) -> Vector3:
	var v := (p - at).normalized()
	return Vector3(asin(clampf(v.y, -1.0, 1.0)), atan2(-v.x, -v.z), 0)


func _eye(delta: float) -> void:
	_clock += delta
	if mode == "play" and (not busy or _glance) and hud.talk.is_empty() and not hud.hand_open:
		var stick := Vector2.ZERO
		for p: int in Input.get_connected_joypads() + _pads.keys():
			var v := Vector2(Input.get_joy_axis(p, JOY_AXIS_RIGHT_X), Input.get_joy_axis(p, JOY_AXIS_RIGHT_Y))
			if v.length() > stick.length():
				stick = v
		stick = stick.normalized() * pow(clampf((stick.length() - 0.16) / 0.84, 0.0, 1.0), 1.6)
		if stick.length() > 0.01:
			hud.using = "pad"
			_aim = null
			way.y -= stick.x * 2.5 * delta
			way.x -= stick.y * 1.7 * delta
		if _mouse_look.length() > 0.0:
			_aim = null
			way.y -= _mouse_look.x
			way.x -= _mouse_look.y
	_mouse_look = Vector2.ZERO
	if _aim != null:
		var to := _toward(_aim)
		var k := 1.0 - exp(-7.5 * delta)
		way.y += wrapf(to.y - way.y, -PI, PI) * k
		way.x += (to.x - way.x) * k
		if absf(wrapf(to.y - way.y, -PI, PI)) < 0.002 and absf(to.x - way.x) < 0.002 and not busy:
			_aim = null
	way.x = clampf(way.x, -1.20, 0.75)
	if _range.size() == 2 and not busy:
		var mid := deg_to_rad((float(_range[0]) + float(_range[1])) * 0.5)
		var half := deg_to_rad((float(_range[1]) - float(_range[0])) * 0.5)
		way.y = mid + clampf(wrapf(way.y - mid, -PI, PI), -half, half)
	# somebody breathing, not a tripod
	eye.at = at + Vector3(sin(_clock * 0.43) * 0.004, sin(_clock * 1.25) * 0.0045, 0)
	eye.way = way + Vector3(sin(_clock * 0.61) * 0.0016, sin(_clock * 0.37) * 0.0020, 0)
	eye.lens = lens
	if mode == "front" and table.visible:
		var f: Array = table.call("frame", float(room["table"].get("tip", -60)), float(room["table"].get("lens", 30)), view.size.aspect(), front.call("box"))
		at = f[0]
		way = f[1]
		eye.at = at + Vector3(sin(_clock * 0.23) * 0.006, sin(_clock * 0.41) * 0.004, 0)
		eye.way = way
		eye.lens = f[2]


func _toward_from(from: Vector3, p: Vector3) -> Vector3:
	var v := (p - from).normalized()
	return Vector3(asin(clampf(v.y, -1.0, 1.0)), atan2(-v.x, -v.z), 0)


# ── what there is to turn to ──

## every mark in the room just now: {on, at, kind: thing | person | omen | spot | exit, name, tag}
func marks() -> Array:
	var out: Array = []
	if night == null or String(night.get("over")) != "":
		return out
	var spot: String = night.get("spot")
	var got := {}
	for o: Dictionary in night.call("offers", spot):
		var on: String = o["on"]
		if got.has(on):
			continue
		got[on] = true
		if on == "omen":
			var om: Dictionary = (night.call("open_omens", spot) as Array)[0]
			out.append({"on": on, "at": _places["omen:" + String(om["id"])], "kind": "omen", "name": String(om["name"]), "tag": ""})
		elif (d["people"] as Dictionary).has(on):
			var p: Dictionary = night.get("people")[on]
			if not _sitting.has(on):
				continue
			out.append({"on": on, "at": _places[_seat_id(on)], "kind": "person", "name": String(d["people"][on]["name"]), "tag": _person_says(on, p)})
		elif on.begins_with("exit:"):
			out.append({"on": on, "at": _places[on], "kind": "exit", "name": String(d["doors"][on.get_slice(":", 1)]["name"]), "tag": "It wants " + ", ".join(night.call("wants")) if not bool(night.call("ready_to_leap")) else "Everything it wants, you have"})
		elif _places.has(on):
			out.append({"on": on, "at": _places[on], "kind": "thing", "name": NAMES.get(on, String((d["things"].get(on, {}) as Dictionary).get("name", on))), "tag": _thing_says(on)})
	for s: String in room["spots"]:
		if s == spot:
			continue
		var tag := ""
		var hot := false
		var oms: Array = night.call("open_omens", s)
		if not oms.is_empty() and String(night.call("minder", s)) == "":
			tag = String(oms[0]["name"])
			hot = true
		var there_ := PackedStringArray()
		if bool(d.get("minds", false)):                # a full room: who is waiting over there, and for what
			for w: String in night.call("waiting", s):
				there_.append(_wants_short(w))
			if d.has("orders"):
				if s == String(d["plates"]) and _up_says() != "":
					there_.append(_up_says())
			elif s == String(d.get("plates", "")) and not bool(night.get("plate")):
				there_.append("A plate is up")
		out.append({"on": "spot:" + s, "at": _v(room["spots"][s]["sign"]), "kind": "spot", "name": String(room["spots"][s]["name"]), "tag": tag, "more": ", ".join(there_), "hot": hot})
	if String(night.call("want")) == "look:clock":
		out.append({"on": "clock", "at": _places["clock"], "kind": "thing", "name": "The clock", "tag": "3:47. It said that before."})
	if String(night.call("want")) != "":           # while the guide asks for one thing, that is the only thing marked
		out = out.filter(func(m: Dictionary) -> bool: return String(m["on"]) == _guide_on())
	return out


func _person_says(who: String, p: Dictionary) -> String:
	var wish: String = night.call("wish", who)
	if d.has("words"):
		return _word_says(who, p)
	if d.has("orders") and wish == "plate":
		return _order_says(who, p)
	if not bool(d.get("minds", false)):
		return "Wants a coffee" if p["talked"] and not p["coffee"] else ("Has a coffee. Hasn't seen you." if p["coffee"] and not p["talked"] else "Hasn't seen you")
	var out := "Has a %s. Hasn't talked to you" % wish
	if not p["coffee"]:
		out = "Wants a %s" % wish + (", and then you're seen" if p["talked"] else "")
	return out + (". Leaves after this turn" if int(p["goes"]) <= int(night.get("turn")) else "")


## on a night with orders: where this one's plate is
func _order_says(who: String, p: Dictionary) -> String:
	var out := "Ready to order"
	if p["seen"]:
		return "Has seen you"
	if p["talked"]:
		out = "Waiting for a plate. " + ("You have it" if bool(night.call("has_for", who)) else ("It's up" if (night.get("up") as Array).any(func(q: Dictionary) -> bool: return q["who"] == who) else "It's cooking"))
	return out + (". Leaves after this turn" if int(p["goes"]) <= int(night.get("turn")) else "")


## on a night when one carries what people say: what this one waits for, and how long
func _word_says(who: String, p: Dictionary) -> String:
	if p["seen"]:
		return "Has seen you"
	var out := "You have word for %s" % d["people"][who]["name"]
	if not bool(night.call("word_for", who)):
		var from: Array = (night.call("hears", who) as Array).map(func(w: String) -> String: return String(d["people"][w]["name"]))
		out = "Wants a word carried to somebody" if not bool(night.call("asked", who)) else "Waiting to hear from " + _and(PackedStringArray(from))
	if int(p["goes"]) <= int(night.get("turn")):
		out += ". Leaves after this turn" + ("" if p["coffee"] else ", unless there's coffee")
	return out


func _wants_short(who: String) -> String:
	var p: Dictionary = night.get("people")[who]
	if d.has("words"):
		return "%s (%s%s)" % [d["people"][who]["name"], "you have word" if bool(night.call("word_for", who)) else ("waiting" if bool(night.call("asked", who)) else "wants a word"), ", leaving" if int(p["goes"]) <= int(night.get("turn")) else ""]
	if d.has("orders") and night.call("wish", who) == "plate":
		return "%s (%s%s)" % [d["people"][who]["name"], "waiting" if p["talked"] else "to order", ", leaving" if int(p["goes"]) <= int(night.get("turn")) else ""]
	return "%s (%s%s)" % [d["people"][who]["name"], night.call("wish", who) if not p["coffee"] else "talk", ", leaving" if int(p["goes"]) <= int(night.get("turn")) else ""]


## the guide's step as the scenario has it, and what in the room it is about
func _guide_step() -> Dictionary:
	var g: Array = d["guide"]
	var i: int = night.get("step")
	return g[i] if bool(night.get("guided")) and i < g.size() else {}


func _guide_on() -> String:
	return String(_guide_step().get("on", ""))


func _thing_says(on: String) -> String:
	match on:
		"till", "cassette", "penny", "page", "tape":
			return "Something small: one of three" if not bool(d.get("minds", false)) else "One small thing to carry. The choice is yours."
		"pass":
			return "Somebody will want this" if not d.has("orders") else _up_says()
		"stick":
			return "Something to carry it on"
		"cloth":
			return "Something to carry it in"
		"faith":
			return "Under the counter" if int(night.get("faith")) == 0 else "Listening"
		"rag":
			return "The same spot"
	return ""


## in plain words: where it is, how to put it right, and what happens if nobody does
func _omen_says(om: Dictionary) -> String:
	var h: Dictionary = om.get("hit", {})
	var out: Array[String] = []
	if h.has("breath"):
		out.append("costs you a breath next turn")
	if h.has("dog"):
		out.append("sends Faith back under the counter" if int(night.get("faith")) >= 2 else "raises inertia by one")
	if h.has("back"):
		out.append("puts you back at the counter")
	if h.has("forget") and not (night.get("words") as Array).is_empty():
		out.append("takes the last thing you were told")
	if h.has("burn") and not (night.get("up") as Array).is_empty():
		out.append("sends back every plate that is up")
	if h.has("cold"):
		out.append("turns your coffee cold")
	if h.has("sooner"):
		out.append("makes somebody leave sooner")
	if h.has("inertia"):
		out.append("raises inertia by %s" % ["", "one", "two", "three"][int(h["inertia"])])
	var where := String(om.get("where", ""))
	var by: String = night.call("minder", String(om["at"]))
	if by != "":                                     # somebody at that table has seen you
		return "%s: %s will see to it" % [where.left(1).to_upper() + where.substr(1), String(d["people"][by]["name"]).replace("The ", "the ")]
	return "%s: %s, or it %s" % [where.left(1).to_upper() + where.substr(1), String(om["fix"]).left(1).to_lower() + String(om["fix"]).substr(1), " and ".join(out)]


## there is always one more plate up, until your hands are full of it
func _plate_up() -> void:
	if d.has("orders"):                          # each with its own place, so that nothing slides along when one is taken
		var there_ := {}
		for p: Dictionary in night.get("up"):
			there_[String(p["who"])] = true
		for who: String in d["people"]:
			if night.call("wish", who) == "plate":
				var at_: Array = room["pass_row"][_pass_place(who)]
				cue([{"prop": "plate#up_" + who, "at": at_, "yaw": 20 + 47 * _pass_place(who)} if there_.has(who) else {"prop": "plate#up_" + who, "gone": true}])
		return
	var yes: bool = d.has("plates") and not bool(night.get("plate"))
	if yes != _plate_there:
		_plate_there = yes
		cue([{"prop": "plate#up", "at": room["pass"], "yaw": 20} if yes else {"prop": "plate#up", "gone": true}])


## whose plate stands where on the counter's end
func _pass_place(who: String) -> int:
	var k := 0
	for w: String in d["people"]:
		if w == who:
			break
		k += int(night.call("wish", w) == "plate")
	return k % (room["pass_row"] as Array).size()


## what is up, as it is told from across the room
func _up_says() -> String:
	var out := PackedStringArray()
	for p: Dictionary in night.get("up"):
		out.append("%s plate%s" % [night.call("whose", p["who"]), " (cold after this turn)" if int(p["hot"]) <= 1 else ""])
	return "" if out.is_empty() else "Up: " + ", ".join(out)


func _process(delta: float) -> void:
	if view == null or stage == null:
		return
	_said += delta
	if night == null or mode != "play":
		return
	var cam: Camera3D = stage.get("camera")
	var k := view.scale.x
	var best := ""
	var near_best := 0.0
	var list: Array = []
	var fwd := -cam.global_transform.basis.z
	var free: bool = not busy and hud.talk.is_empty() and not hud.hand_open
	_find_wanted()
	for m: Dictionary in marks():
		var p: Vector3 = m["at"]
		var ang := rad_to_deg(fwd.angle_to(p - cam.global_position))
		var seen := not cam.is_position_behind(p)
		var hunted: bool = m["on"] == _wanted_on
		var near := clampf(1.0 - (ang - 2.0) / (26.0 if hunted else (20.0 if m["kind"] != "spot" else 16.0)), 0.0, 1.0)
		var px := cam.unproject_position(p) * k if seen else Vector2.ZERO
		if not Rect2(Vector2(8, 8), hud.size - Vector2(16, 16)).has_point(px):
			seen = false
		m["pos"] = px
		m["seen"] = seen and free
		m["near"] = near
		m["wanted"] = hunted
		list.append(m)
		var pull := near + (0.06 if m["on"] == hud.focus else 0.0) - (0.10 if m["kind"] == "spot" else 0.0)
		if m["kind"] == "spot" and int(night.get("breaths")) <= 0 and not bool(night.get("free_walk")) and not bool(night.get("roam")):
			continue                                # nowhere to go without a breath: the room's turn is the next thing
		if seen and near > 0.25 and pull > near_best:
			near_best = pull
			best = m["on"]
	hud.spots = list
	hud.faces.clear()
	for who: String in _sitting:
		var f: Vector3 = stage.call("face_of", who)
		if not cam.is_position_behind(f) and f.distance_to(cam.global_position) < 4.0:
			hud.faces.append(cam.unproject_position(f) * k)
	if not free:
		best = ""
	if best != hud.focus:
		hud.focus = best
		hud.pick = 0
		if best != "" and hud.menu.is_empty():
			SFXBank.play("button_hover", 0.35)
	hud.offers = _offers_on(best) if best != "" else []
	hud.pick = clampi(hud.pick, 0, maxi(hud.offers.size() - 1, 0)) if hud.talk.is_empty() and hud.menu.is_empty() else hud.pick
	hud.asks_wait = free and bool(night.call("allowed", "wait")) and (int(night.get("breaths")) <= 0 or String(night.call("want")) == "wait")
	hud.can_click = hud.focus != "" and not hud.offers.is_empty() and String(hud.offers[hud.pick]["why"]) == ""
	# where the thing that is wanted is, when it isn't in the picture: which way to turn, up and down as well
	hud.point = {}
	if free and _wanted != null and not hud.asks_wait:
		var p: Vector3 = _wanted
		var px := cam.unproject_position(p) * k
		if cam.is_position_behind(p) or not Rect2(Vector2(50, hud.top + 6.0), Vector2(hud.size.x - 100, hud.size.y - hud.top - 40)).has_point(px):
			var to := _toward(p)
			var turn := wrapf(way.y - to.y, -PI, PI)
			if _range.size() == 2:                   # not through the wall behind: the way round that the spot allows
				var mid := deg_to_rad((float(_range[0]) + float(_range[1])) * 0.5)
				turn = wrapf(way.y - mid, -PI, PI) - wrapf(to.y - mid, -PI, PI)
			hud.point = {"way": Vector2(turn, way.x - to.x), "hot": not bool(night.get("guided")) or _wanted_on == "omen"}
	var g := _guide_step()
	hud.guide_done = not hud.guide.is_empty() and int(hud.guide["step"]) != int(night.get("step")) and bool(night.get("guided"))
	if not hud.guide.is_empty() and g.has("again") and not hud.guide_done:
		hud.guide["how"] = String(g["how"]) if not hud.talk.is_empty() or busy else String(g["again"])
	# a dog at heel looks up at you now and then
	if int(night.get("faith")) >= 1 and hud.talk.is_empty():
		dog.set("look", cam.global_position if fposmod(_clock, 9.0) < 5.5 or hud.focus == "faith" else null)
	if String(night.call("want")) == "look:clock" and free and hud.focus == "clock" and near_best > 0.72:
		_do("look:clock")


func _find_wanted() -> void:
	_wanted = null
	_wanted_on = ""
	var om := {}
	for o: Dictionary in night.call("open_omens"):            # here first, and not what somebody else will see to
		if String(night.call("minder", String(o["at"]))) == "" and (om.is_empty() or String(o["at"]) == String(night.get("spot"))):
			om = o
	if String(night.call("want")) != "":
		_wanted_on = _guide_on()
	elif not om.is_empty() and not hud.omens.is_empty():
		_wanted_on = "omen" if String(om["at"]) == String(night.get("spot")) else "spot:" + String(om["at"])
	if _wanted_on == "omen":
		_wanted = _places["omen:" + String(om["id"])] if not om.is_empty() else null
	elif _wanted_on.begins_with("spot:"):
		_wanted = _v(room["spots"][_wanted_on.get_slice(":", 1)]["sign"])
	elif _places.has(_wanted_on):
		_wanted = _places[_wanted_on]


func _offers_on(on: String) -> Array:
	var out: Array = []
	if on == "clock":
		return out
	if on.begins_with("spot:"):
		out = night.call("offers", on.get_slice(":", 1))
	else:
		for o: Dictionary in night.call("offers"):
			if String(o["on"]) == on:
				out.append(o)
	return out.filter(func(o: Dictionary) -> bool: return bool(night.call("allowed", o["id"])))


# ── hands on it ──

func _mouse(look: bool) -> void:
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if look and (not _forced.has("seed") or _forced.has("mouse")) else Input.MOUSE_MODE_VISIBLE


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if event is InputEventJoypadButton or event is InputEventJoypadMotion:
		_pads[event.device] = true
	if mode == "front":
		front.call("take", event)
		hud.using = front.get("using")
		return
	if view == null:
		return
	if not hud.visible and event.is_pressed() and not event is InputEventMouseMotion and not (event is InputEventKey and (event as InputEventKey).keycode == KEY_F4) \
			and not (event is InputEventJoypadButton and (event as InputEventJoypadButton).button_index == JOY_BUTTON_BACK):
		hud.visible = true                          # hidden for a picture: the next thing touched brings it back
	if event is InputEventMouseMotion:
		var mm := event as InputEventMouseMotion
		if mm.device == 97:
			return
		if mm.relative.length() > 1.5:
			hud.using = "mouse"
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			_mouse_look += mm.screen_relative * 0.0016
		else:
			_hover(mm.position)
		return
	if event is InputEventMouseButton and (event as InputEventMouseButton).pressed:
		var mb := event as InputEventMouseButton
		if mb.device != 97:
			hud.using = "mouse"
		get_viewport().set_input_as_handled()
		match mb.button_index:
			MOUSE_BUTTON_WHEEL_UP:
				_move(-1)
			MOUSE_BUTTON_WHEEL_DOWN:
				_move(1)
			MOUSE_BUTTON_LEFT:
				if hud.menu.is_empty() and hud.talk.is_empty() and not hud.hand_open:
					_yes()
				elif _hover(mb.position):
					if hud.hand_on != "":
						_button(hud.hand_on)
					else:
						_yes()
				elif hud.hand_open:
					_no()
				else:
					_hush_line()
			MOUSE_BUTTON_RIGHT:
				if hud.hand_open or mode == "rest":
					_no()
				else:
					_hand()
		return
	if event is InputEventJoypadButton:
		var jb := event as InputEventJoypadButton
		if jb.button_index in [JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_RIGHT]:
			hud.using = "pad"
			return                                  # GamepadMgr makes arrows of these
		get_viewport().set_input_as_handled()
		if not jb.pressed:
			return
		hud.using = "pad"
		match jb.button_index:
			JOY_BUTTON_A:
				_yes()
			JOY_BUTTON_B:
				_no()
			JOY_BUTTON_X:
				_hand()
			JOY_BUTTON_Y:
				_let_go()
			JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER:
				hud.show_wants = 5.0
			JOY_BUTTON_START:
				_rest()
			JOY_BUTTON_BACK:
				hud.visible = not hud.visible
		return
	if event is InputEventKey:
		var ke := event as InputEventKey
		if ke.device != 97 and ke.pressed:
			hud.using = "keys"
		if ke.keycode in [KEY_F11, KEY_F12, KEY_PRINT] or ke.ctrl_pressed or ke.alt_pressed or ke.meta_pressed:
			return
		get_viewport().set_input_as_handled()
		if not ke.pressed:
			return
		var code := ke.physical_keycode if ke.physical_keycode != 0 else ke.keycode
		match code:
			KEY_UP, KEY_W:
				_move(-1)
			KEY_DOWN, KEY_S:
				_move(1)
			KEY_LEFT, KEY_A:
				_turn_to_next(1)
			KEY_RIGHT, KEY_D:
				_turn_to_next(-1)
			KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_E:
				if not ke.echo:
					_yes()
			KEY_ESCAPE, KEY_BACKSPACE:
				if not ke.echo and ke.device != 97:      # B comes by itself, above
					_no()
			KEY_C:
				_hand()
			KEY_R:
				if not ke.echo:
					_let_go()
			KEY_TAB:
				hud.show_wants = 5.0
			KEY_F4:
				hud.visible = not hud.visible


func _hover(p: Vector2) -> bool:
	hud.hand_on = ""
	for b: Dictionary in hud.boxes:
		if (b["r"] as Rect2).has_point(p):
			if b.has("pick"):
				hud.pick = int(b["pick"])
			if b.has("card") and hud.hand_open:
				hud.hand_pick = int(b["card"])
			if b.has("button"):
				hud.hand_on = String(b["button"])
			return true
	return false


## what stands under the cards: everything a mouse has no button for
func _button(id: String) -> void:
	match id:
		"wait":
			if (night.call("can") as Array).has("wait"):
				_no()
				_let_go()
			else:
				SFXBank.play("button_click", 0.3)
		"rest":
			_no()
			_rest()
		"back":
			_no()


func _move(by: int) -> void:
	if hud.hand_open:
		_hand_to(by)
		return
	var n: int = hud.menu.size() if not hud.menu.is_empty() else (hud.talk.size() if not hud.talk.is_empty() else hud.offers.size())
	if n > 1:
		hud.pick = posmod(hud.pick + by, n)
		SFXBank.play("button_hover", 0.5)
	elif mode == "play" and not busy and hud.talk.is_empty():
		_aim = null
		way.x = clampf(way.x - by * 0.16, -1.2, 0.75)


func _hand_to(by: int) -> void:
	hud.hand_pick = posmod(hud.hand_pick + by, maxi((night.get("cards") as Array).size(), 1))
	SFXBank.play("button_hover", 0.5)


## the nearest thing to the left (1) or the right (-1) of where one looks
func _turn_to_next(side: int) -> void:
	if hud.hand_open:
		_hand_to(-side)
		return
	if not hud.menu.is_empty() or not hud.talk.is_empty():
		return
	if mode != "play" or busy:
		return
	var from := way.y if _aim == null else _toward(_aim).y
	var best := INF
	var to: Variant = null
	for m: Dictionary in marks():
		var t := _toward(m["at"])
		if _range.size() == 2:
			var mid := deg_to_rad((float(_range[0]) + float(_range[1])) * 0.5)
			if absf(wrapf(t.y - mid, -PI, PI)) > deg_to_rad((float(_range[1]) - float(_range[0])) * 0.5) + 0.25:
				continue
		var off := wrapf((t.y - from) * side, 0.0, TAU)
		if m["on"] == hud.focus or off < 0.012:
			continue
		if off < best:
			best = off
			to = m["at"]
	if to != null:
		_aim = to


func _yes() -> void:
	if not hud.menu.is_empty():
		_choose(String(hud.menu[hud.pick]["id"]))
		return
	if night == null:
		return
	if hud.hand_open:
		var c: Array = night.get("cards")
		if not c.is_empty():
			var id := "card:" + String(c[hud.hand_pick])
			if not (night.call("can") as Array).has(id):
				SFXBank.play("button_click", 0.3)
				return
			hud.hand_open = false
			_mouse(true)
			_do(id)
		return
	if not hud.talk.is_empty():
		var i: int = hud.pick
		hud.talk = []
		_mouse(true)
		_do("reply:%d" % i)
		return
	if busy:
		_skip = true
		_hurry = 3.0
		return
	if hud.can_click:
		_do(hud.offers[clampi(hud.pick, 0, hud.offers.size() - 1)]["id"])
		return
	if hud.asks_wait:
		_let_go()
		return
	if String(night.call("want")) != "" and _wanted != null:      # the guide's own thing isn't looked at yet: the head turns to it
		_aim = _wanted
		return
	if hud.focus != "" and not hud.offers.is_empty():
		var o: Dictionary = hud.offers[clampi(hud.pick, 0, hud.offers.size() - 1)]
		if String(o["why"]) != "":
			SFXBank.play("button_click", 0.3)
			if String(o["id"]).begins_with("leap:"):
				hud.show_wants = 5.0
				if (night.get("held") as Dictionary).is_empty():
					_tell(["door_not"])
		return
	_hush_line()


func _no() -> void:
	if hud.hand_open:
		hud.hand_open = false
		_mouse(true)
	elif mode == "rest":
		_choose("on")
	elif mode == "play" and hud.talk.is_empty():
		_rest()


func _hand() -> void:
	if night == null or busy or mode != "play" or not hud.talk.is_empty():
		return
	hud.hand_open = not hud.hand_open
	hud.hand_pick = clampi(hud.hand_pick, 0, maxi((night.get("cards") as Array).size() - 1, 0))
	hud.hand_on = ""
	SFXBank.play("hand_deal", 0.4)
	_mouse(not hud.hand_open)


func _let_go() -> void:
	if night != null and not busy and mode == "play" and hud.talk.is_empty() and not hud.hand_open and (night.call("can") as Array).has("wait"):
		_do("wait")


func _rest() -> void:
	if mode != "play" or busy:
		return
	mode = "rest"
	hud.menu_head = ["TURN %d" % int(night.get("turn")), "A moment", "The clock doesn't mind."]
	hud.menu_card = ""
	hud.menu = [{"id": "on", "label": "Go on"}, {"id": "begin", "label": "Start the night again"}] + _guide_row("Start again with the guide", "the first turns, shown") + [{"id": "leave", "label": "Leave the diner", "note": "this night isn't kept"}]
	hud.pick = 0
	_mouse(false)


func _guide_row(label: String, note := "") -> Array:
	return [] if (d["guide"] as Array).is_empty() else [{"id": "guide", "label": label, "note": note}]


func _choose(id: String) -> void:
	SFXBank.play("button_click", 0.5)
	match id:
		"begin":
			begin(false)
		"guide":
			begin(true)
		"on":
			hud.menu = []
			mode = "play"
			_mouse(true)
		"leave":
			var new := _new_card
			_new_card = ""
			_front(new)


# ── doing it, and showing what came of it ──

func _do(id: String) -> void:
	var run := _run
	var ev: Array = night.call("act", id)
	if ev.is_empty() and id != "look:clock":
		return
	busy = true
	_hurry = 1.0
	_skip = false
	if not hud.guide.is_empty() and bool(hud.guide.get("last", false)):
		hud.guide = {}
	var to := id.get_slice(":", 1)
	if id.begins_with("again:"):
		to = String(d["words"][to]["from"])
	if (id.begins_with("give:") or id.begins_with("talk:") or id.begins_with("again:")) and night.get("people").has(to) and not _sitting.has(to):
		_sit(to)                         # still on the way over: the lights dip, and they have got there
		await _wait(0.7)
		if run != _run:
			return
	await _show(ev)
	if run == _run:
		busy = false
		_hurry = 1.0
		_plate_up()


func _show(ev: Array) -> void:
	var run := _run
	for e: Dictionary in ev:
		if run != _run or not is_inside_tree():
			return
		await _one(e)


func _one(e: Dictionary) -> void:
	var run := _run
	var line := String(e.get("line", ""))
	match String(e["ev"]):
		"turn":
			hud.flash["breath"] = 1.0
		"guide":
			var g: Dictionary = d["guide"][int(e["step"])]
			hud.guide = {"step": int(e["step"]), "of": (d["guide"] as Array).size() - 1, "do": String(g["do"]), "how": String(g["how"]), "last": String(g["want"]) == ""}
			if line != "":
				_tell([line])
		"guide_over":
			var left: PackedStringArray = night.call("wants")
			hud.guide["how"] = String(hud.guide["how"]).replace("{wants}", "A door still wants %s." % _and(left))
		"walk":
			if bool(e.get("pulled", false)):
				signs.call("dip", func() -> void: _stand(String(e["to"])))
				_dog_to(String(e["to"]), true)
				await _wait(0.9)
			else:
				await _walk(String(e["from"]), String(e["to"]))
		"pour":
			SFXBank.play("vn_pour", 0.5)
			_aim = Vector3(0.0, 1.16, 3.72)
			cue([{"prop": "cup#mine", "at": [-0.12, 1.108, 3.66], "yaw": 200}])
			_tell([line])
			await _wait(1.5)
			cue([{"prop": "cup#mine", "gone": true}])
		"give":
			var w := _seat(e["who"])
			var what: String = {"plate": "plate"}.get(String(e.get("what", "")), "cup")
			var c: Array = w[what]
			_aim = (_v(c) + _places[_seat_id(e["who"])]) * 0.5
			await _wait(0.35)
			cue([{"prop": what + "#" + String(e["who"]), "at": c, "yaw": float(w.get("cup_yaw", 0.0))}])
			SFXBank.play("vn_cup_down", 0.5)
			cue([{"who": e["who"], "look": c}])
			_tell([line])
			await _wait(1.5)
			_settle(String(e["who"]))
		"plate":
			_aim = _places["pass"] if not d.has("orders") else _v(room["pass_row"][_pass_place(String(e["who"]))])
			await _wait(0.35)
			if d.has("orders"):
				_plate_up()
				hud.flash["plate"] = 1.0
			else:
				cue([{"prop": "plate#up", "gone": true}])
			SFXBank.play("vn_cup_down", 0.4)
			_tell([line], false, _plates > 0)
			_plates += 1
			await _wait(1.2)
		"talk":
			_talked_to = e["who"]
			_look_at(_talked_to, true)
			_aim = _face(_talked_to)
			await _wait(0.6)
			_aim = _face(_talked_to)                     # they may only just have sat down
			await _tell([line], true)
			if run != _run:
				return
			var rs: Array = []
			for r: Dictionary in night.call("replies"):
				rs.append({"say": r["say"], "text": _bare(String(lines[r["say"]]["text"])), "hides": bool(r.get("hides", false))})
			hud.talk = rs
			hud.pick = 0
			_mouse(false)
		"reply":
			_aim = _face(_talked_to)
			await _tell([line], true)
			if run != _run:
				return
			await _tell([e["back"]], true)
			if run != _run:
				return
			_settle(_talked_to)
		"seen":
			SFXBank.play("lore_token_reveal", 0.5)
			hud.flash["eye%d" % (int(night.call("seen")) - 1)] = 1.0
			stage.call("act", e["who"], {"mood": "happy"})
			for g: String in d["things"]:                    # and leaves something for you
				if String((d["things"][g] as Dictionary).get("gift", "")) == String(e["who"]):
					signs.call("thing", g, true)
			await _wait(0.5)
		"dealt":
			SFXBank.play("card_flip", 0.6)
			hud.big = [String(e["card"]), 2.6]
			await _wait(2.3)
		"take":
			var what := String(e["what"])
			if _places.has(what):
				_aim = _places[what]
			await _wait(0.35)
			SFXBank.play("vn_paper" if what in ["cloth", "till"] else "card_place", 0.5)
			signs.call("thing", what, false)
			if String(e.get("back", "")) != "":
				signs.call("thing", e["back"], true)
			hud.flash[String(d["things"][what]["one_of"])] = 1.0
			_tell([line])
			await _wait(1.2)
		"bundle":
			await _tell([line], true)
			for k: String in ["stick", "cloth", "small"]:
				hud.flash[k] = 1.0
			SFXBank.play("scenario_unlock", 0.4)
		"faith":
			var to := int(e["to"])
			if line != "":
				_aim = _places["faith"]
				await _wait(0.5)
				dog.set("look", at)
				dog.set("wag", 0.55)
				_tell([line])
				await _wait(1.4)
			if to == 2:
				hud.flash["paw"] = 1.0
				dog.set("wag", 0.8)
				_dog_to(String(night.get("spot")))
				await _wait(1.2)
			elif line == "":                          # back where it is dark
				dog.set("wag", 0.0)
				_dog_to("counter", false, true)
		"wipe":
			_aim = _places["rag"]
			SFXBank.play("vn_paper", 0.25)
			hud.flash["breath"] = 1.0
			_rag_round()
			_tell([line])
			await _wait(1.3)
		"settled":
			_aim = _places["omen:" + String(e["omen"])]
			await _wait(0.45)
			signs.call("sign_", e["omen"], false, true)
			SFXBank.play("vn_light_switch" if e["omen"] == "tube" else "button_click", 0.4)
			_omens_now()
			_tell([line])
			await _wait(1.3)
		"card":
			SFXBank.play("card_place", 0.7)
			hud.big = [String(e["card"]), 1.4]
			hud.flash["breath"] = 1.0
			await _wait(1.1)
		"inertia":
			hud.flash["inertia"] = 1.0
			if line != "":
				_tell([line], false, true)
		"room":
			hud.omens = []
			hud.guide = {}
			await _wait(0.25)
		"landed":
			signs.call("sign_", e["omen"], false)
			SFXBank.play("vn_door_close", 0.25)
			if line != "":
				await _tell([line], true)
		"minded":
			signs.call("sign_", e["omen"], false, true)
			if _close(String(e["who"])):
				_aim = _places["omen:" + String(e["omen"])]
			if line != "":
				await _tell([line], true)
		"two":
			_tell([line], false, true)
		"cold":
			pass
		"up", "pass", "ticket":
			_plate_up()
			if e["ev"] == "up":
				SFXBank.play("vn_cup_down", 0.25)
			_omens_now()
		"sent_back":
			_plate_up()
			if line != "":
				await _tell([line], true)
		"word", "forgot":
			hud.flash["word"] = 1.0
			_omens_now()
		"said":
			_omens_now()
		"again":
			_look_at(String(e["who"]), true)
			_aim = _face(String(e["who"]))
			await _wait(0.4)
			await _tell([line], true)
			if run != _run:
				return
			_settle(String(e["who"]))
		"goes":
			var who := String(e["who"])
			_sitting.erase(who)
			if String(e.get("says", "")) != "":
				if _close(who):
					_look_at(who, true)
				await _tell([e["says"]], true)
				if run != _run:
					return
			signs.call("dip", func() -> void: cue(_seat(who)["go"]))
			SFXBank.play("vn_shop_bell" if not who in KITCHEN else "vn_door_close", 0.18)
			if line != "":
				_tell([line], false, true)
			_gone_after(who, float(_seat(who)["go_for"]))
			await _wait(1.2)
		"comes":
			var who := String(e["who"])
			SFXBank.play("vn_shop_bell", 0.5 if not who in KITCHEN else 0.35)
			cue(_seat(who)["come"])
			_seat_after(who, float(_seat(who)["come_for"]))
			if line != "":
				await _tell([line], true)
		"omen":
			signs.call("sign_", e["omen"], true)
			_omens_now()
			hud.flash["breath"] = 1.0
			_tell([line], false, true)
			await _wait(0.4)
		"leap":
			await _leap(e)
		"lost":
			await _lost(e)


## what the room is about to do, as it is now
func _omens_now() -> void:
	hud.omens = (night.call("open_omens") as Array).map(func(o: Dictionary) -> Array: return [String(o["name"]), _omen_says(o), String(night.call("minder", String(o["at"]))) != ""])


static func _and(list: PackedStringArray) -> String:
	if list.size() < 2:
		return "".join(list)
	return ", ".join(list.slice(0, -1)) + " and " + list[-1]


func _close(who: String) -> bool:
	return String(d["people"][who]["at"]) == String(night.get("spot"))


func _face(who: String) -> Vector3:
	return stage.call("face_of", who)


func _look_at(who: String, yes: bool) -> void:
	stage.call("act", who, {"look": [at.x, at.y - 0.04, at.z] if yes else _seat(who).get(night.call("wish", who), _seat(who).get("cup", _seat(who).get("plate")))})


## back to what they were doing: once they have seen you, they look up at you
func _settle(who: String) -> void:
	if bool(night.get("people")[who]["seen"]):
		_look_at(who, true)
	else:
		_look_at(who, false)


func _gone_after(who: String, seconds: float) -> void:
	var run := _run
	await _slow(seconds)
	if run == _run and not _sitting.has(who):
		stage.call("here", who, false)


## they have walked to their place: the lights dip, and they are sitting
func _seat_after(who: String, seconds: float) -> void:
	var run := _run
	await _slow(seconds)
	if run != _run or _sitting.has(who) or not bool(night.get("people")[who]["here"]):
		return
	_sit(who)


func _sit(who: String) -> void:
	_sitting[who] = true
	signs.call("dip", func() -> void: cue(_seat(who)["sit"]))


## seconds of the room's own time: a skip doesn't hurry people along
func _slow(seconds: float) -> void:
	var t := 0.0
	while t < seconds and is_inside_tree():
		await get_tree().process_frame
		if mode != "rest":
			t += minf(get_process_delta_time(), 0.1)


func _rag_round() -> void:
	var run := _run
	var t := 0.0
	while t < 1.3 and run == _run and is_inside_tree():
		var k := sin(PI * t / 1.3)
		cue([{"prop": "rag", "at": [-0.72 + 0.16 * k * cos(t * 7.0), 1.112, 3.66 - 0.10 * k * sin(t * 7.0)], "yaw": 18 + 20 * k}])
		await get_tree().process_frame
		t += get_process_delta_time()


# ── walking ──

func _way(from: String, to: String) -> Array:
	var ways: Dictionary = room["ways"]
	if ways.has(from + "-" + to):
		return (ways[from + "-" + to] as Array).duplicate()
	var b: Array = (ways.get(to + "-" + from, []) as Array).duplicate()
	b.reverse()
	return b


func _walk(from: String, to: String) -> void:
	var run := _run
	_aim = null
	var s: Dictionary = room["spots"][to]
	var end := _v(s["eye"])
	var c := Curve3D.new()
	c.bake_interval = 0.05
	var pts: Array = [at]
	for p: Array in _way(from, to):
		pts.append(Vector3(p[0], 1.60, p[1]))
	pts.append(end)
	for i in pts.size():                       # corners taken as people take them
		var before: Vector3 = pts[maxi(i - 1, 0)]
		var after: Vector3 = pts[mini(i + 1, pts.size() - 1)]
		var p: Vector3 = pts[i]
		var along := (after - before).normalized()
		var reach := minf(p.distance_to(before), p.distance_to(after)) * 0.38 if i > 0 and i < pts.size() - 1 else 0.0
		c.add_point(p, -along * reach, along * reach)
	var long := c.get_baked_length()
	var secs := clampf(long / 2.7, 0.9, 4.6)
	_dog_to(to)
	var u := 0.0
	var way0 := way
	var steps := 0.0
	var oms: Array = night.call("open_omens", to)
	var look := Vector3(deg_to_rad(float(s["look"][1])), deg_to_rad(float(s["look"][0])), 0)
	if not oms.is_empty() and to != "booth" and String(night.call("minder", to)) == "":
		look = _toward_from(end, _places["omen:" + String(oms[0]["id"])])
	elif String(d.get("plates", "")) == to and not bool(night.get("plate")):
		look = _toward_from(end, _places["pass"])
	var foot := 0
	while u < 1.0 and run == _run and is_inside_tree():
		await get_tree().process_frame
		u = minf(u + get_process_delta_time() * _hurry / secs, 1.0)
		var k := u * u * (3.0 - 2.0 * u)
		var far := k * long
		var p := c.sample_baked(far, true)
		steps = far / 0.74
		var gait := sin(PI * u)
		at = p + Vector3(0, absf(sin(PI * steps)) * 0.020 * gait - 0.008 * gait, 0)
		if int(steps) != foot and gait > 0.3:
			foot = int(steps)
			_step_sound()
		var ahead := c.sample_baked(minf(far + 1.5, long), true)
		var go := (ahead - p)
		var along := Vector3(-0.10, atan2(-go.x, -go.z), 0) if go.length() > 0.2 else look
		var a := smoothstep(0.0, 0.22, u)
		var b := smoothstep(0.62, 0.98, u)
		var turned := way0.y + wrapf(along.y - way0.y, -PI, PI) * a
		way.y = lerp_angle(way.y, turned + wrapf(look.y - turned, -PI, PI) * b, 1.0 - exp(-9.0 * get_process_delta_time() * _hurry))
		way.x = lerpf(way.x, lerpf(lerpf(way0.x, along.x, a), look.x, b), 1.0 - exp(-9.0 * get_process_delta_time() * _hurry))
	if run != _run:
		return
	at = end
	_range = s.get("range", [])
	_aim = end + Basis.from_euler(Vector3(look.x, look.y, 0)) * Vector3(0, 0, -4)
	await _wait(0.25)


var _foot := AudioStreamPlayer.new()

## a shoe on old tile: made here, there is no such sound yet
func _step_sound() -> void:
	if _foot.get_parent() == null:
		var w := AudioStreamWAV.new()
		w.format = AudioStreamWAV.FORMAT_16_BITS
		w.mix_rate = 22050
		var b := PackedByteArray()
		b.resize(22050 / 5 * 2)
		var low := 0.0
		for i in 22050 / 5:
			var s := i / 22050.0
			var n := randf() * 2.0 - 1.0
			low = lerpf(low, n, 0.16)
			var v := low * exp(-s * 46.0) * 0.9 + sin(TAU * 88.0 * s) * exp(-s * 38.0) * 0.5 + n * exp(-absf(s - 0.055) * 190.0) * 0.07
			b.encode_s16(i * 2, int(clampf(v, -1.0, 1.0) * 15000.0))
		w.data = b
		_foot.stream = w
		_foot.bus = "SFX" if AudioServer.get_bus_index("SFX") >= 0 else "Master"
		add_child(_foot)
	_foot.volume_db = -19.0 + randf() * 2.5
	_foot.pitch_scale = 0.9 + randf() * 0.2
	_foot.play()


func _dog_to(spot: String, at_once := false, lie := false) -> void:
	if int(night.get("faith")) < 2 and not lie:
		return
	var s: Dictionary = room["spots"][spot]
	var to := _v(s["dog"])
	var yaw := deg_to_rad(float(s["dog_yaw"]))
	if at_once:
		dog.call("put", to, yaw, "sit")
		_dog_at = spot
		return
	var pts: Array = []
	for p: Array in _way(_dog_at, spot):
		pts.append(Vector3(p[0], to.y if p[1] > 3.9 and p[0] < 3.1 else 0.0, p[1]))
	pts.append(to)
	dog.call("go", pts, "lie" if lie else "sit", yaw)
	_dog_at = spot


# ── words ──

static func _bare(s: String) -> String:
	var out := RegEx.create_from_string("\\[[^\\]]*\\]").sub(s, "", true).strip_edges()
	return out.trim_prefix("\"").trim_suffix("\"").replace(" Joneses.", " Joneses.")


## say these, one after another. `hold`: whoever asked waits for them. `after`: when what is being said is over
var _queue: Array = []
var _telling := false

func _tell(keys: Array, hold := false, after := false) -> void:
	if not after:
		_say += 1
		_queue = []
		_hush_line()
	for k: String in keys:
		if k != "" and lines.has(k):
			_queue.append(k)
	if hold:
		await _speak(_say)
	elif not _telling or not after:
		_speak(_say)


func _speak(mine: int) -> void:
	_telling = true
	while mine == _say and not _queue.is_empty() and is_inside_tree():
		var n: Dictionary = lines[_queue.pop_front()]
		var kind := String(n["t"])
		hud.who = String(n.get("char", "")) if kind == "say" else ""
		hud.words = _bare(String(n["text"]))
		hud.words_old = false
		var long := _sound(n)
		_skip = false
		var t := 0.0
		while t < long and mine == _say and not _skip and is_inside_tree():
			await get_tree().process_frame
			if mode != "rest":
				t += get_process_delta_time()
		if mine == _say:
			_voice.stop()
			_track = {}
			stage.call("hear", {}, "", Callable())
			_skip = false
			_hurry = 1.0
	if mine == _say:
		_telling = false
		_linger(mine)


## the last thing said stays to be read, a little dimmer, until something else happens
func _linger(mine: int) -> void:
	hud.words_old = true
	var t := 0.0
	while t < 9.0 and mine == _say and not _telling and not _skip and is_inside_tree():
		await get_tree().process_frame
		if mode != "rest" and hud.talk.is_empty():
			t += get_process_delta_time()
	if mine == _say and not _telling:
		hud.words = ""
		hud.who = ""
		hud.words_old = false


## the take, when there is one, with the mouth that goes with it; else as long as it takes to read, and a mouth that says it quietly
func _sound(n: Dictionary) -> float:
	var src := String(n.get("voice", ""))
	var text := _bare(String(n["text"]))
	var part: Dictionary = n.get("voice_part", {})
	var who := String(n.get("char", "")) if String(n["t"]) == "say" else ""
	_said = 0.0
	if src != "" and ResourceLoader.exists("res://" + src):
		_voice.stream = load("res://" + src)
		_voice.play(float(part.get("from", 0.0)))
		_track = LipSync.track(src)
		var long := _voice.stream.get_length()
		if part.has("to"):
			long = float(part["to"])
		long -= float(part.get("from", 0.0))
		if who != "" and who != "John":
			stage.call("hear", _track, who, func() -> float: return _voice.get_playback_position() if _voice.playing else 999.0)
		return long + 0.35
	var secs := clampf(1.2 + text.length() * 0.055, 2.4, 13.0)
	if who != "" and who != "John":
		_track = _quiet_mouth(text, secs - 0.5)
		stage.call("hear", _track, who, func() -> float: return _said)
	return secs


static func _quiet_mouth(text: String, secs: float) -> Dictionary:
	var names := ["v_aa", "v_eh", "v_ee", "v_oh", "v_oo", "v_ll", "v_ss"]
	var many := int(secs * 30.0) + 2
	var curves := {}
	for k: String in names:
		var c: Array = []
		c.resize(many)
		c.fill(0.0)
		curves[k] = c
	var low := text.to_lower()
	for i in low.length():
		var shape: String = {"a": "v_aa", "e": "v_eh", "i": "v_ee", "y": "v_ee", "o": "v_oh", "u": "v_oo", "w": "v_oo", "l": "v_ll", "t": "v_ll", "d": "v_ll", "s": "v_ss", "c": "v_ss"}.get(low[i], "")
		if shape == "":
			continue
		var mid := float(i) / low.length() * secs * 30.0
		var c: Array = curves[shape]
		for f in range(maxi(0, int(mid) - 4), mini(many, int(mid) + 5)):
			c[f] = maxf(float(c[f]), 42.0 * exp(-pow((f - mid) / 2.2, 2.0)))
	return {"len": secs, "fps": 30, "curves": curves, "who": ""}


func _hush_line() -> void:
	_skip = true


func _hush() -> void:
	_say += 1
	_queue = []
	_telling = false
	_voice.stop()
	hud.words = ""
	hud.who = ""
	hud.guide = {}
	if stage != null:
		stage.call("hear", {}, "", Callable())


# ── how it ends ──

func _leap(e: Dictionary) -> void:
	var run := _run
	var by := String(e["by"])
	hud.omens = []
	hud.guide = {}
	SFXBank.play("threshold_cross", 0.6)
	var pts: Array = [at]
	for p: Array in room["leave"][by]:
		pts.append(Vector3(p[0], 1.60, p[1]))
	var c := Curve3D.new()
	c.bake_interval = 0.05
	for i in pts.size():
		var along: Vector3 = ((pts[mini(i + 1, pts.size() - 1)] as Vector3) - pts[maxi(i - 1, 0)]).normalized()
		c.add_point(pts[i], -along * 0.5 if i > 0 else Vector3.ZERO, along * 0.5 if i < pts.size() - 1 else Vector3.ZERO)
	var dp: Array = pts.slice(1).map(func(q: Vector3) -> Vector3: return Vector3(q.x + 0.35, 0.0, q.z + 0.2))
	dog.call("go", dp, "stand", dog.get("rotation").y)
	dog.set("wag", 1.0)
	_tell([e["line"], "end_faith"])
	var long := c.get_baked_length()
	var secs := minf(long / 0.95, 2.6 if by == "door" else 4.2)                       # not all the way: the lights dip, and one is outside
	var t := 0.0
	await _wait(0.5)
	while t < secs and run == _run and is_inside_tree():
		await get_tree().process_frame
		t += minf(get_process_delta_time(), 0.1)
		var far := minf(0.95 * (t - 0.6 * (1.0 - exp(-t / 0.6))), long)
		var p := c.sample_baked(far, true)
		at = p + Vector3(0, absf(sin(PI * far / 0.74)) * 0.018, 0)
		var go := c.sample_baked(minf(far + 1.2, long), true) - p
		if go.length() > 0.25:
			way.y = lerp_angle(way.y, atan2(-go.x, -go.z), 1.0 - exp(-2.6 * get_process_delta_time()))
		way.x = lerpf(way.x, -0.09, 1.0 - exp(-2.0 * get_process_delta_time()))
	if run != _run:
		return
	SFXBank.play("vn_shop_bell" if by == "door" else "vn_door_open", 0.5)
	await _outside(by, run)
	if run != _run:
		return
	SFXBank.play("win_chord", 0.5)
	kept["wins"] = int(kept.get("wins", 0)) + 1
	var key := "ends" if scenario_id == "the_leap" else "ends_" + scenario_id
	var ends: Dictionary = kept.get(key, {})
	ends[by + ":" + String(e["end"])] = true
	kept[key] = ends
	var out: Dictionary = kept.get("won", {})
	out[scenario_id] = true
	kept["won"] = out
	_keep()
	if GauntletState.collect_card(card):
		_new_card = card
	_end("THE FOOL, UPRIGHT", "You leapt", ends, String(e["end"]))
	_tell([e["end"]] + d.get("end_then", ["end_last"]))


## down the steps, in the rain, looking back at it once: the same boat chapter 0 sees the stranger leave. Where this machine hasn't got it
## painted, the walk ends in the dark of the doorway.
func _outside(by: String, run: int) -> void:
	var o: Dictionary = room.get("outside", {})
	if o.is_empty() or not (stage.get("_wings") as Dictionary).has(String(o["wing"])):
		await _wait(1.5)
		return
	var w: Dictionary = o[by]
	var from := _v(w["from"])
	var to := _v(w["to"])
	signs.call("dip", func() -> void:
		stage.call("_to_wing", String(o["wing"]))
		at = from
		_aim = null
		_range = []
		dog.call("put", _v(w["dog"][0]), -PI / 2, "stand")
		dog.call("go", (w["dog_to"] as Array).map(func(q: Array) -> Vector3: return _v(q)), "sit", float(w["dog_yaw"]))
		way = _toward(dog.call("face")))
	await _wait(0.5)
	var t := 0.0
	var secs := 10.5
	while t < secs and run == _run and is_inside_tree():
		await get_tree().process_frame
		t += minf(get_process_delta_time(), 0.1)
		var u := t / secs
		var k := u * u * (3.0 - 2.0 * u)
		at = from.lerp(to, k) + Vector3(0, absf(sin(PI * k * from.distance_to(to) / 0.74)) * 0.014 * sin(PI * u), 0)
		var up := smoothstep(0.06, 0.44, u)                   # her first, then the boat over her
		way = _toward((dog.call("face") as Vector3).lerp(_v(w["look"]), up))
		if u > 0.45 and (hud.words == "" or hud.words_old):
			break


func _lost(e: Dictionary) -> void:
	var run := _run
	hud.omens = []
	hud.guide = {}
	signs.call("all_quiet")
	SFXBank.play("loss_thud", 0.6)
	_hush()
	signs.call("dip", func() -> void:
		if String(night.get("spot")) != "counter" or String(e["why"]) == "inertia":
			_stand("counter")
		way = Vector3(-0.52, 0.02, 0)
		_aim = null)
	await _wait(1.1)
	if run != _run:
		return
	_wipe_for_ever(run)
	await _tell([e["line"], String(d.get("lose_last", "lose_last"))], true)
	if run != _run:
		return
	kept["losses"] = int(kept.get("losses", 0)) + 1
	_keep()
	_end("THE FOOL, REVERSED", "You stayed", {}, String(e["why"]))


func _wipe_for_ever(run: int) -> void:
	var t := 0.0
	while run == _run and is_inside_tree():
		var k := minf(t * 0.6, 1.0)
		cue([{"prop": "rag", "at": [-0.80 + 0.15 * k * cos(t * 2.6), 1.112, 3.64 + 0.09 * k * sin(t * 2.6)], "yaw": 18 + 12 * sin(t * 2.6)}])
		await get_tree().process_frame
		t += get_process_delta_time()


func _end(small: String, large: String, ends: Dictionary, how: String) -> void:
	mode = "end"
	var said := ""
	match how:
		"inertia":
			said = "Inertia filled the clock on turn %d. Next time, put right what the room is doing before your breaths run out." % int(night.get("turn"))
		"empty":
			said = "There weren't enough people left who could have seen you. %s of them have to, before they go." % ["", "One", "Two", "Three", "Four", "Five", "Six"][int(d["need_seen"])]
		_:
			said = "Out on turn %d, by %s. %s" % [int(night.get("turn")), "the front door" if String(night.get("left_by")) == "door" else "the river side", "There are %d other ways to leave." % (6 - ends.size()) if ends.size() < 6 else "That is every way there is to leave."]
			if _new_card != "":
				said += " %s is yours to keep." % Deck.title(_new_card)
	hud.menu_head = [small, large, said]
	hud.menu_card = "fool"
	hud.menu = [{"id": "begin", "label": "Another night"}] + _guide_row("Another night, with the guide") + [{"id": "leave", "label": "To the cards"}]
	hud.pick = 0
	_mouse(false)
