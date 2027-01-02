extends "res://scripts/gauntlet/RoomHud.gd"
## PlayHud — what lies over the room on a night that is a play (draft 1, 2027-01-01). Andy: "clear and minimal UI to allow for choices."
## Bottom left: inertia, and what is in your hands. Everything you would have to remember is on your pad (right click, X): who ordered what,
## the bills in your apron as they were printed, and what you have found out. On the other nights it is RoomHud as it was.

var noted := ["", 0.0]                   ## something found out, said once in the corner


func _process(delta: float) -> void:
	super(delta)
	noted[1] = maxf(0.0, float(noted[1]) - delta)


func _is_play() -> bool:
	return night != null and night.get("play") != null


func _name(item: String) -> String:
	return String(night.get("d")["menu"][item]["short"])


func _draw_corner(a: float) -> void:
	if not _is_play():
		super(a)
		return
	_shade(Rect2(-60, size.y - 148, 480, 148), 0.50 * a)
	_draw_clock(a)
	var x := 162.0
	var held: Array = []
	for h: Dictionary in night.get("hands"):
		held.append(["cup" if h["item"] == "coffee" else "dish", _name(h["item"])])
	var slips: Array = night.get("slips")
	if not slips.is_empty():
		held.append(["slip", "1 bill" if slips.size() == 1 else "%d bills" % slips.size()])
	if int(night.get("candles")) > 0 and int(night.get("part")) >= 2:
		held.append(["candle", "1 candle" if int(night.get("candles")) == 1 else "%d candles" % int(night.get("candles"))])
	var pad: Array = night.get("pad")
	if not pad.is_empty():
		held.append(["slip", "an order for Hector" if pad.size() == 1 else "%d orders for Hector" % pad.size()])
	var y := size.y - 44.0 - 29.0 * (held.size() - 1)
	if held.is_empty():
		_txt(plain, "Empty hands", Vector2(x, size.y - 38), 18, Color(PALE, 0.5 * a))
	elif held.size() > 4:
		_shade(Rect2(60, y - 24, 360, size.y - 148 - y + 24), 0.42 * a)
	for h: Array in held:
		var c := Color(PALE.lerp(GOLD, float(flash.get("slip" if h[0] == "slip" else "hands", 0.0))), a)
		var p := Vector2(x + 10, y)
		match String(h[0]):
			"cup":
				_cup(p, c)
			"dish":
				_dish(p, c)
			"candle":
				draw_rect(Rect2(p + Vector2(-3, -3), Vector2(6, 12)), c, false, 1.6)
				draw_line(p + Vector2(0, -4), p + Vector2(0, -9), Color(GOLD, a), 2.0, true)
			_:
				draw_rect(Rect2(p + Vector2(-5, -9), Vector2(10, 17)), c, false, 1.6)
				for i in 3:
					draw_line(p + Vector2(-2.5, -5 + 4 * i), p + Vector2(2.5, -5 + 4 * i), Color(c, c.a * 0.7), 1.2)
		_txt(plain, String(h[1]), Vector2(x + 34, y + 6), 19, c)
		y += 29.0
	if float(noted[1]) > 0.0 and not hand_open:
		var k := a * clampf(float(noted[1]), 0.0, 1.0)
		var w := fell_i.get_string_size(String(noted[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 23).x
		_shade(Rect2(size.x - 48 - w - 110, size.y - 82, w + 200, 40), 0.55 * k)
		_txt(fell_i, String(noted[0]), Vector2(size.x - 48, size.y - 54), 23, Color(GOLD, k), 2)


func _draw_talk() -> void:
	super()


## the pad: three columns, read at a glance
func _draw_hand(a: float) -> void:
	if not _is_play():
		super(a)
		return
	if not hand_open:
		if talk.is_empty() and room.get("mode") == "play":
			var w := plain.get_string_size("Your pad", HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
			_key(Vector2(size.x - 48 - w - _key_wide("more") - 8, size.y - 20), "more", a * 0.8)
			_txt(plain, "Your pad", Vector2(size.x - 48, size.y - 14), 17, Color(PALE, 0.75 * a), 2)
		return
	draw_rect(Rect2(Vector2.ZERO, size), Color(INK, 0.62))
	var nd: Dictionary = night.get("d")
	var wide := minf(size.x - 120.0, 1180.0)
	var x0 := size.x * 0.5 - wide * 0.5
	var col := [x0, x0 + wide * 0.40, x0 + wide * 0.70]
	var y0 := 92.0
	_txt(caps, "ORDERS", Vector2(col[0], y0), 17, GOLD)
	_txt(caps, "BILLS IN YOUR APRON", Vector2(col[1], y0), 17, GOLD)
	_txt(caps, "WHAT YOU KNOW", Vector2(col[2], y0), 17, GOLD)
	var y := y0 + 36.0
	var any := false
	for who: String in night.get("people"):
		var p: Dictionary = night.get("people")[who]
		if (p["tab"] as Array).is_empty() or not p["here"]:
			continue
		any = true
		_txt(fell, String(nd["people"][who]["name"]), Vector2(col[0], y), 24, PALE)
		y += 25.0
		var had := PackedStringArray()
		var still := PackedStringArray()
		var due: Array = (p["due"] as Array).duplicate()
		for i: String in p["due"]:
			still.append(_name(i))
		for k in range(int(p["wave"]) + 1, (p["waves"] as Array).size()):
			for i: String in p["waves"][k]:
				due.append(i)
				had.append(_name(i))
		var s := "Waiting for " + ", ".join(still) if not still.is_empty() else ("Eating" if p["stage"] == "eating" else ("Wants something else" if p["stage"] == "more" else "Finished"))
		if not had.is_empty():
			s += ". Then " + ", ".join(had)
		if p["billed"]:
			s += ". Has the bill"
		for l: String in _lines(plain, s, 18, wide * 0.37):
			_txt(plain, l, Vector2(col[0], y), 18, DIM)
			y += 23.0
		y += 11.0
	if not any:
		_txt(plain, "Nobody has ordered yet.", Vector2(col[0], y), 18, DIM)
	y = y0 + 20.0
	for s: Dictionary in night.get("slips"):
		y = _slip(s, Vector2(col[1], y), nd) + 14.0
	if (night.get("slips") as Array).is_empty():
		_txt(plain, "None. The register prints them.", Vector2(col[1], y0 + 36), 18, DIM)
	y = y0 + 36.0
	for k: String in night.get("notes"):
		for l: String in _lines(fell_i, String(room.call("note_says", k)), 22, wide * 0.30):
			_txt(fell_i, l, Vector2(col[2], y), 22, PALE)
			y += 26.0
		y += 9.0
	if (night.get("notes") as Array).is_empty():
		_txt(plain, "Nothing yet." if int(night.get("part")) < 2 else "Not who, and not why.", Vector2(col[2], y), 18, DIM)
	# the buttons, for whoever has only a mouse
	var all: Array = [["wait", "Stand still and listen"], ["rest", "Pause"], ["back", "Back"]]
	var w := 0.0
	for b: Array in all:
		w += plain.get_string_size(b[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x + (0.0 if using == "mouse" else _key_wide(b[0]) + 8.0) + 56.0
	var x := size.x * 0.5 - w * 0.5 + 28.0
	y = size.y - 44.0
	_shade(Rect2(x - 110, y - 30, w + 164, 46), 0.6)
	for b: Array in all:
		var from := x
		if using != "mouse":
			x += _key(Vector2(x, y - 7), b[0]) + 8.0
		x += _txt(plain, b[1], Vector2(x, y), 21, GOLD if hand_on == b[0] and using == "mouse" else Color(PALE, 0.88))
		boxes.append({"r": Rect2(from - 22, y - 28, x - from + 44, 44), "button": b[0]})
		x += 56.0


## a bill, as it came out of the register: what was on it then
func _slip(s: Dictionary, p: Vector2, nd: Dictionary) -> float:
	var many := {}
	for i: String in s["items"]:
		many[i] = int(many.get(i, 0)) + 1
	var tall := 58.0 + 21.0 * many.size()
	var r := Rect2(p, Vector2(250, tall))
	draw_rect(Rect2(r.position + Vector2(4, 5), r.size), Color(0, 0, 0, 0.45))
	draw_rect(r, Color(0.90, 0.88, 0.81))
	var ink := Color(0.16, 0.12, 0.22)
	var y := p.y + 22.0
	draw_string(plain, Vector2(p.x + 14, y), String(nd["people"][s["who"]]["name"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(ink, 0.75))
	for i: String in many:
		y += 21.0
		var price := "%.2f" % (float(nd["menu"][i]["price"]) * many[i])
		draw_string(plain, Vector2(p.x + 14, y), _name(i) + ("" if many[i] == 1 else "  x%d" % many[i]), HORIZONTAL_ALIGNMENT_LEFT, -1, 17, ink)
		draw_string(plain, Vector2(r.end.x - 14 - plain.get_string_size(price, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x, y), price, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, ink)
	y += 24.0
	draw_line(Vector2(p.x + 14, y - 17), Vector2(r.end.x - 14, y - 17), Color(ink, 0.5), 1.0)
	var t := "$%.2f" % float(s["total"])
	draw_string(plain, Vector2(r.end.x - 14 - plain.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x, y + 2), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 19, ink)
	return r.end.y
