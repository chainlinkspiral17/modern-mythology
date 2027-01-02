extends "res://scripts/gauntlet/RoomHud.gd"
## RoomFront — the gauntlet's front page (draft 1, 2027-01-01). Andy: "design a better layout for the tarot gauntlet splash screen/jump off
## menu", and, for what it has to hold one day: "Collecting tarot cards across the gauntlet, one in each game, will unlock another game".
##
## All twenty-two cards lie on the counter of the diner (FrontTable.gd). On the left is the one that is picked: the nights it has, the older
## scenarios, and the card game it is to open, which is locked: none of those exist yet, so none is named here.
##   mouse    click a card, click a night
##   gamepad  left and right go over to the cards and back, A takes what is lit, B goes back
##   keys     the same with the arrows, Space and Esc

signal play(night: Dictionary, guided: bool)
signal older(scenario: Dictionary)
signal left

const Deck := preload("res://scripts/gauntlet/Deck.gd")
const LEVELS := {"easy": "Easy", "medium": "Medium", "hard": "Hard"}

var table: Node3D                         ## null where this machine hasn't got the room: the cards are drawn flat on black then
var card := "fool"
var rows: Array = []                      ## [{kind, label, note, ...}]; "head" can't be picked
var row := 0
var side := "rows"                        ## rows or cards: what the arrows move in
var over := ""                            ## the card the mouse is on
var here := true                          ## the room can be played on this machine
var fresh := ""                           ## a card that was just won
var _on := 0.0


func open(id: String, new_card := "") -> void:
	fresh = new_card
	side = "rows"
	over = ""
	_on = 0.0
	visible = true
	_pick(id)
	if new_card != "" and table != null:
		table.call("turn_up", new_card)


## old: the scenarios as they were before the card had nights of its own. They share the list, so that either of them has room
func _pick(id: String, old := false) -> void:
	card = id
	if table != null:
		table.call("hold", id)
	rows = []
	var guided: Dictionary = (room.get("kept") as Dictionary).get("guided", {})
	var won: Dictionary = (room.get("kept") as Dictionary).get("won", {})
	for n: Dictionary in ([] if old else Deck.nights(id)):
		var note := "%s, %s" % [n["when"], n["level"]] + (". " + String(n.get("won", "You got out")) if won.has(n["id"]) else "")
		var can: bool = here and bool(room.call("there_for", String(n["id"])))
		if not can:
			note = "its room isn't on this machine yet" if not here else "its people aren't on this machine yet"
		var first: bool = bool(n.get("guide", false)) and not guided.has(n["id"]) and not won.has(n["id"])
		if first and here:
			note += ", guided"
		rows.append({"kind": "night", "label": String(n["title"]), "note": note, "night": n, "guided": first, "off": not can, "about": String(n.get("about", ""))})
		if bool(n.get("guide", false)) and here:
			rows.append({"kind": "night", "label": "Without the guide" if first else "With the guide", "note": "straight in" if first else "the first turns, shown", "night": n, "guided": not first, "small": true, "about": String(n.get("about", ""))})
	var was: Array = Deck.older(id)
	var nights := not Deck.nights(id).is_empty()
	if nights and not old and not was.is_empty():
		rows.append({"kind": "more", "label": "Older versions", "note": "%d, as they were" % was.size(), "old": true})
	else:
		rows.append({"kind": "head", "label": "THE OLDER VERSION" if nights else "THE OLDER VERSION, UNTIL ITS NIGHT IS REBUILT"})
		var guests := false
		for s: Dictionary in was:
			if bool(s["guest"]) and not guests:
				guests = true
				rows.append({"kind": "head", "label": "WITH A GUEST"})
			rows.append({"kind": "older", "label": String(s["title"]), "note": String(LEVELS.get(s["level"], "")), "of": s})
		if nights:
			rows.append({"kind": "more", "label": "Its nights", "old": false})
	rows.append({"kind": "leave", "label": "Back to the gallery"})
	row = 0
	if String(rows[0]["kind"]) == "head":
		row = 1


func _process(delta: float) -> void:
	super(delta)
	_on = move_toward(_on, 1.0, delta * 2.2)


# ── hands on it ──

func take(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		if event.device != 97:
			if (event as InputEventMouseMotion).relative.length() > 1.5:
				using = "mouse"
			_point_at((event as InputEventMouseMotion).position)
		return
	if event is InputEventMouseButton and event.is_pressed():
		get_viewport().set_input_as_handled()
		var mb := event as InputEventMouseButton
		if mb.device != 97:
			using = "mouse"
		match mb.button_index:
			MOUSE_BUTTON_WHEEL_UP:
				_step(-1)
			MOUSE_BUTTON_WHEEL_DOWN:
				_step(1)
			MOUSE_BUTTON_LEFT:
				var what := _point_at(mb.position)
				if what == "card":
					if over != card:
						SFXBank.play("button_click", 0.4)
						_pick(over)
					side = "rows"
				elif what == "row":
					_go()
		return
	if event is InputEventJoypadButton:
		using = "pad"
		var b := (event as InputEventJoypadButton).button_index
		if b in [JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_RIGHT]:
			return                                  # GamepadMgr makes arrows of these
		get_viewport().set_input_as_handled()
		if event.is_pressed():
			match b:
				JOY_BUTTON_A, JOY_BUTTON_START:
					_go()
				JOY_BUTTON_B:
					_back()
				JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER:
					_pick(Deck.ORDER[posmod(Deck.ORDER.find(card) + (1 if b == JOY_BUTTON_RIGHT_SHOULDER else -1), Deck.ORDER.size())])
					SFXBank.play("button_hover", 0.5)
		return
	if event is InputEventKey:
		var k := event as InputEventKey
		if k.keycode in [KEY_F4, KEY_F11, KEY_F12, KEY_PRINT] or k.ctrl_pressed or k.alt_pressed or k.meta_pressed:
			return
		if k.device != 97 and k.pressed:
			using = "keys"
		get_viewport().set_input_as_handled()
		if not k.pressed:
			return
		match (k.physical_keycode if k.physical_keycode != 0 else k.keycode):
			KEY_UP, KEY_W:
				_arrow(Vector2i.UP)
			KEY_DOWN, KEY_S:
				_arrow(Vector2i.DOWN)
			KEY_LEFT, KEY_A:
				_arrow(Vector2i.LEFT)
			KEY_RIGHT, KEY_D:
				_arrow(Vector2i.RIGHT)
			KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_E:
				if not k.echo:
					_go()
			KEY_ESCAPE, KEY_BACKSPACE:
				if not k.echo and k.device != 97:
					_back()


func _point_at(p: Vector2) -> String:
	for b: Dictionary in boxes:
		if (b["r"] as Rect2).has_point(p):
			if b.has("row"):
				over = ""
				row = int(b["row"])
				side = "rows"
				return "row"
			over = String(b["card"])
			return "card"
	over = String(table.call("hit", (room.get("stage") as Node3D).get("camera"), (room.get("view") as Control).scale.x, p)) if table != null else ""
	return "card" if over != "" else ""


func _step(by: int) -> void:
	for i in rows.size():
		row = posmod(row + by, rows.size())
		if String(rows[row]["kind"]) != "head":
			break
	SFXBank.play("button_hover", 0.5)


func _arrow(d: Vector2i) -> void:
	if side == "rows":
		if d.y != 0:
			_step(d.y)
		elif d.x > 0:
			side = "cards"
			SFXBank.play("button_hover", 0.5)
		return
	var i := Deck.ORDER.find(card)
	if i == 0:
		if d.x < 0:
			side = "rows"
		elif d.x > 0:
			_pick(Deck.ORDER[8])
	elif d.x < 0 and (i - 1) % 7 == 0:
		_pick("fool")
	elif d.x != 0:
		if (i - 1) % 7 + d.x < 7:
			_pick(Deck.ORDER[i + d.x])
	elif i - 1 + d.y * 7 >= 0 and i - 1 + d.y * 7 < 21:
		_pick(Deck.ORDER[i + d.y * 7])
	SFXBank.play("button_hover", 0.5)


func _go() -> void:
	if side == "cards":
		side = "rows"
		SFXBank.play("button_click", 0.4)
		return
	var r: Dictionary = rows[row]
	if bool(r.get("off", false)):
		SFXBank.play("button_click", 0.25)
		return
	SFXBank.play("button_click", 0.5)
	match String(r["kind"]):
		"night":
			play.emit(r["night"], bool(r["guided"]))
		"older":
			older.emit(r["of"])
		"more":
			_pick(card, bool(r["old"]))
		"leave":
			left.emit()


func _back() -> void:
	if side == "cards":
		side = "rows"
		SFXBank.play("button_click", 0.4)
	elif rows.any(func(r: Dictionary) -> bool: return r["kind"] == "more" and not bool(r["old"])):
		SFXBank.play("button_click", 0.4)
		_pick(card)
	else:
		left.emit()


# ── the picture ──

func _tall(r: Dictionary) -> float:
	match String(r["kind"]):
		"head":
			return 33.0
		"night":
			return 40.0 if r.has("small") else 46.0
		"older":
			return 31.0
	return 34.0


## how much air over a row
func _gap(r: Dictionary, i: int) -> float:
	match String(r["kind"]):
		"head":
			return 10.0
		"more":
			return 20.0
		"leave":
			return 14.0
		"night":
			return 12.0 if i > 0 and not r.has("small") else 0.0
	return 0.0


func edge() -> float:
	return maxf(size.x * 0.5 - 750.0, 64.0)


## where the cards are to lie in the picture, 0 to 1
func box() -> Rect2:
	var x := edge() + 545.0
	return Rect2(x / size.x, 0.125, (size.x - maxf(edge() * 0.8, 36.0) - x) / size.x, 0.765)


func _draw() -> void:
	boxes = []
	var a := smoothstep(0.0, 1.0, _on)
	var x := edge()
	var wide := 490.0
	if table == null:
		_draw_flat(a)
	else:
		var deep := Color(INK, 0.90 * a)
		draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(x + wide * 0.78, 0), Vector2(x + wide * 0.78, size.y), Vector2(0, size.y)]), PackedColorArray([deep, Color(INK, 0.80 * a), Color(INK, 0.80 * a), deep]))
		draw_polygon(PackedVector2Array([Vector2(x + wide * 0.78, 0), Vector2(x + wide * 1.22, 0), Vector2(x + wide * 1.22, size.y), Vector2(x + wide * 0.78, size.y)]), PackedColorArray([Color(INK, 0.80 * a), Color(INK, 0.0), Color(INK, 0.0), Color(INK, 0.80 * a)]))
	_txt(caps, "TAROT GAUNTLET", Vector2(x, 82), 18, Color(GOLD, a))
	_txt(caps, Deck.number(card), Vector2(x, 136), 24, Color(GOLD, 0.9 * a))
	var y := 180.0
	_txt(caps, Deck.title(card), Vector2(x - 2, y), 47, Color(PALE, a), 0, wide)
	var about := String(rows[row].get("about", "")) if row < rows.size() else ""
	if about == "" and not Deck.nights(card).is_empty():
		about = String((Deck.nights(card)[0] as Dictionary).get("about", ""))
	var deep: int = _lines(fell_i, about, 22, wide - 20).size()   # as many lines as the longest of them: the list stays put under the mouse
	for r: Dictionary in rows:
		deep = maxi(deep, _lines(fell_i, String(r.get("about", "")), 22, wide - 20).size())
	var first := y
	for l: String in _lines(fell_i, about, 22, wide - 20):
		first += 28
		_txt(fell_i, l, Vector2(x, first + 8), 22, Color(PALE, 0.80 * a))
	y += deep * 28.0 + (60.0 if deep > 0 else 40.0)
	var need := 0.0                                       # and closer together where there is more of it than room
	for i in rows.size():
		need += _tall(rows[i]) + _gap(rows[i], i)
	var close := minf(1.0, (size.y - 110.0 - y) / maxf(need - _tall(rows[-1]), 1.0))
	for i in rows.size():
		var r: Dictionary = rows[i]
		var on := i == row and side == "rows"
		var kind := String(r["kind"])
		match kind:
			"head":
				y += _gap(r, i) * close
				_txt(caps, String(r["label"]), Vector2(x, y), 14, Color(GOLD, 0.72 * a))
				y += _tall(r) * close
			_:
				y += _gap(r, i) * close
				var big := kind == "night" and not r.has("small")
				var f: Font = fell if kind != "older" else caps
				var px := 33 if big else (27 if kind == "night" else (17 if kind == "older" else 22))
				var c := Color(GOLD, a) if on else Color(PALE, (0.92 if big else 0.74) * a)
				if bool(r.get("off", false)):
					c = Color(PALE, 0.34 * a)
				if on:
					_diamond(Vector2(x + 7, y - px * 0.31), 6.5, Color(GOLD, a), true)
				var w := _txt(f, String(r["label"]), Vector2(x + 26, y), px, c, 0, wide - 90)
				if String(r.get("note", "")) != "":
					_txt(plain, String(r["note"]), Vector2(x + 26 + w + 16, y - 1), 17 if kind != "older" else 15, Color(PALE, (0.82 if on else 0.55) * a))
				var tall := _tall(r) * close
				boxes.append({"r": Rect2(x - 12, y - px * 0.31 - tall * 0.5, wide, tall), "row": i})
				y += tall
	_draw_lock(Vector2(x, size.y - 74), a)
	# under the cards: how many are yours, and how to get over there
	var b := box()
	var mid := (b.position.x + b.size.x * 0.5) * size.x
	var many := Deck.ORDER.filter(func(c: String) -> bool: return GauntletState.has_card(c)).size()
	var says := "%d of 22 cards collected" % many
	if fresh != "":
		says = "%s is yours. %s" % [Deck.title(fresh), says]
	_shade(Rect2(mid - 330, size.y - 64, 660, 46), 0.55 * a)
	_txt(plain, says, Vector2(mid, size.y - 35), 19, Color(GOLD if fresh != "" else PALE, 0.9 * a), 1)
	if using != "mouse":
		var s := "Right: the cards" if side == "rows" else ""
		if s != "":
			_txt(plain, s, Vector2((b.position.x + b.size.x) * size.x, size.y - 35), 17, Color(PALE, 0.65 * a), 2)
		else:
			var right := (b.position.x + b.size.x) * size.x
			var w := plain.get_string_size("Back", HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
			_txt(plain, "Back", Vector2(right, size.y - 35), 17, Color(PALE, 0.65 * a), 2)
			right -= w + 8 + _key_wide("back")
			_key(Vector2(right, size.y - 41), "back", 0.8 * a)
			right -= 22
			_txt(plain, "Its nights", Vector2(right, size.y - 35), 17, Color(PALE, 0.65 * a), 2)
			right -= plain.get_string_size("Its nights", HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x + 8 + _key_wide("do")
			_key(Vector2(right, size.y - 41), "do", 0.8 * a)
	_draw_ring(card, side == "cards", a)
	if over != "" and over != card:
		_draw_ring(over, false, a * 0.7)


func _outline(id: String) -> PackedVector2Array:
	var q := PackedVector2Array()
	if table != null:
		var cam: Camera3D = (room.get("stage") as Node3D).get("camera")
		for p: Vector3 in table.call("corners", id):
			if cam.is_position_behind(p):
				return PackedVector2Array()
			q.append(cam.unproject_position(p) * (room.get("view") as Control).scale.x)
	else:
		var r := _flat(Deck.ORDER.find(id))
		q = PackedVector2Array([r.position, r.position + Vector2(r.size.x, 0), r.end, r.position + Vector2(0, r.size.y)])
	return q


## the card the arrows are on, or the mouse: a line just outside it
func _draw_ring(id: String, strong: bool, a: float) -> void:
	var q := _outline(id)
	if q.size() != 4:
		return
	var mid := (q[0] + q[1] + q[2] + q[3]) * 0.25
	for i in 4:
		q[i] = q[i] + (q[i] - mid).normalized() * 7.0
	q.append(q[0])
	if strong:
		draw_polyline(q, Color(PALE, a * (0.85 + 0.15 * sin(t * 4.0))), 2.6, true)
	else:
		draw_polyline(q, Color(GOLD, 0.55 * a), 1.4, true)


## the card game this card is to open
func _draw_lock(at: Vector2, a: float) -> void:
	var mine: bool = GauntletState.has_card(card)
	var c := Color(GOLD if mine else PALE, (0.85 if mine else 0.55) * a)
	draw_rect(Rect2(at + Vector2(0, -7), Vector2(17, 13)), c)
	draw_arc(at + Vector2(8.5, -7), 5.5, PI, TAU, 16, c, 2.2, true)
	draw_circle(at + Vector2(8.5, -1), 2.0, Color(INK, a))
	_txt(plain, "You have this card. The card game it opens is locked." if mine else "Win here to collect this card. It opens a card game.", at + Vector2(28, 6), 17, Color(PALE, (0.85 if mine else 0.66) * a))


# ── without the room ──

func _flat(i: int) -> Rect2:
	var b := Rect2(box().position * size, box().size * size)
	var w := minf(b.size.x / (7.2 * 1.14 + 1.0), b.size.y / (2.0 * 1.545 * 1.09 + 1.545))
	var p: Vector2 = (load("res://scripts/gauntlet/FrontTable.gd") as GDScript).call("place", i)
	var mid := b.get_center() + Vector2((p.x + 0.5) * w * 1.14, p.y * w * 1.545 * 1.09)
	return Rect2(mid - Vector2(w, w * 1.545) * 0.5, Vector2(w, w * 1.545))


func _draw_flat(a: float) -> void:
	for i in Deck.ORDER.size():
		var id := Deck.ORDER[i]
		var r := _flat(i)
		draw_texture_rect(Deck.face(id, GauntletState.has_card(id)), r, false, Color(1, 1, 1, a))
		boxes.append({"r": r, "card": id})
