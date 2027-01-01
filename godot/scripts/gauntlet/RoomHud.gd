extends Control
## RoomHud — the little that lies over the room (draft 1, 2027-01-01). Andy: "clear and minimal UI to allow for choices."
##
## Bottom left: the clock that fills with inertia, and the breaths. Bottom middle: what was said. Bottom right: the cards in hand. Under the
## breaths, six marks: what a door still waits for. Everything else is in the room: a mark on each thing one can turn to, and what it offers
## only while one looks at it. Drawn by hand, in one place, at 720 lines: the room's own view fills the real screen.

const GOLD := Color(0.93, 0.76, 0.42)
const PALE := Color(0.97, 0.92, 0.82)
const DIM := Color(0.97, 0.92, 0.82, 0.58)
const EMBER := Color(0.98, 0.45, 0.22)
const INK := Color(0.035, 0.022, 0.016)

var night: RefCounted
var room: Node                            ## GauntletRoom: what it is pointing at, what is being said
var using := "mouse"                      ## mouse, pad or keys: the last thing touched, and so the buttons that are shown
var t := 0.0
var words := ""                           ## what is being said
var who := ""
var words_on := 0.0
var spots: Array = []                     ## [{on, pos: Vector2, seen: bool, near: 0..1, kind, name, tag}]
var focus := ""
var offers: Array = []
var pick := 0
var boxes: Array = []                     ## where each choice was drawn, for the mouse
var guide := {}                           ## the guide's step: {step, of, do, how, last}. It stays until it is done
var guide_done := false
var point := {}                           ## what is wanted isn't in the picture: {way: Vector2 to the right and down, hot}
var top := 0.0                            ## how far down the guide and the sign of what is coming reach
var can_click := false                    ## a click does something to what one looks at
var hand_on := ""                         ## what the mouse is on, under the cards
var words_old := false                    ## what was said last, still there to be read
var menu: Array = []                      ## [{id, label, note}]
var menu_head := ["", "", ""]
var menu_card := ""
var menu_on := 0.0
var talk: Array = []                      ## replies: [{say, text, hides}]
var hand_open := false
var faces: Array[Vector2] = []            ## where somebody's face is in the picture
var hand_pick := 0
var show_wants := 0.0
var omen_line := ["", ""]                 ## name; where it is, how to put it right, and what it does if nobody does
var omen_on := 0.0
var flash := {}                           ## mark -> how lit it is
var big := ["", 0.0]                      ## a card that was just dealt or played: id, seconds left
var heat := 0.0                           ## inertia as it is drawn: it runs after the number
var breaths := 0.0
var asks_wait := false
var fell := preload("res://resources/fonts/IMFellEnglish-Regular.ttf")
var fell_i := preload("res://resources/fonts/IMFellEnglish-Italic.ttf")
var caps := preload("res://resources/fonts/Cinzel-Regular.ttf")
var plain := preload("res://resources/fonts/Inter-Variable.ttf")


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(delta: float) -> void:
	t += delta
	for k: String in flash.keys():
		flash[k] = maxf(0.0, float(flash[k]) - delta * 0.8)
	big[1] = maxf(0.0, float(big[1]) - delta)
	words_on = move_toward(words_on, 1.0 if words != "" else 0.0, delta * 5.0)
	menu_on = move_toward(menu_on, 1.0 if not menu.is_empty() else 0.0, delta * 2.4)
	omen_on = move_toward(omen_on, 1.0 if omen_line[0] != "" else 0.0, delta * 2.0)
	show_wants = maxf(0.0, show_wants - delta)
	if night != null:
		heat = lerpf(heat, float(night.get("inertia")), 1.0 - exp(-5.0 * delta))
		breaths = lerpf(breaths, float(night.get("breaths")), 1.0 - exp(-9.0 * delta))
	queue_redraw()


# ── small tools ──

func _txt(f: Font, s: String, at: Vector2, px: int, c: Color, align := 0, wide := -1.0, soft := 1.0) -> float:
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var x := at.x - (w * 0.5 if align == 1 else (w if align == 2 else 0.0))
	if wide > 0.0 and w > wide:
		px = int(px * wide / w)
		w = f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
		x = at.x - (w * 0.5 if align == 1 else (w if align == 2 else 0.0))
	draw_string_outline(f, Vector2(x, at.y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, px, 7, Color(INK, 0.55 * c.a * soft))
	draw_string_outline(f, Vector2(x, at.y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, px, 3, Color(INK, 0.80 * c.a * soft))
	draw_string(f, Vector2(x, at.y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, px, c)
	return w


func _lines(f: Font, s: String, px: int, wide: float) -> PackedStringArray:
	var out := PackedStringArray()
	var line := ""
	for w: String in s.split(" ", false):
		var more := w if line == "" else line + " " + w
		if f.get_string_size(more, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > wide and line != "":
			out.append(line)
			line = w
		else:
			line = more
	if line != "":
		out.append(line)
	return out


## a shade behind words, soft at its ends
func _shade(r: Rect2, a: float) -> void:
	var c := Color(INK, a)
	var n := Color(INK, 0.0)
	var e := minf(r.size.x * 0.30, 130.0)
	draw_polygon(PackedVector2Array([r.position, r.position + Vector2(e, 0), r.position + Vector2(e, r.size.y), r.position + Vector2(0, r.size.y)]), PackedColorArray([n, c, c, n]))
	draw_rect(Rect2(r.position + Vector2(e, 0), r.size - Vector2(e * 2, 0)), c)
	draw_polygon(PackedVector2Array([r.position + Vector2(r.size.x - e, 0), r.position + Vector2(r.size.x, 0), r.end, r.position + Vector2(r.size.x - e, r.size.y)]), PackedColorArray([c, n, n, c]))


func _diamond(at: Vector2, r: float, c: Color, full: bool) -> void:
	var p := PackedVector2Array([at + Vector2(0, -r), at + Vector2(r, 0), at + Vector2(0, r), at + Vector2(-r, 0)])
	if full:
		draw_colored_polygon(p, c)
	p.append(p[0])
	draw_polyline(p, c, 1.8, true)


const KEYS := {
	"do": {"mouse": "Click", "pad": "A", "keys": "Space"},
	"more": {"mouse": "Right click", "pad": "X", "keys": "C"},
	"wait": {"mouse": "Click", "pad": "Y", "keys": "R"},
	"pick": {"mouse": "Wheel", "pad": "Up / Down", "keys": "Up / Down"},
	"back": {"mouse": "Right click", "pad": "B", "keys": "Esc"},
	"rest": {"mouse": "Click", "pad": "Start", "keys": "Esc"},
}
const WAYS := {
	"look": {"mouse": "Move the mouse", "pad": "Move the right stick", "keys": "Press A or D"},
	"pick": {"mouse": "Point at one", "pad": "Up or down to choose", "keys": "Up or down to choose"},
}


## what the button for this is called on what is being played with
func key_of(what: String) -> String:
	if what == "wait" and using == "mouse" and can_click:
		return "Right click"                       # a click would do the thing one is looking at
	return String(KEYS[what][using])


## a button: a ring with a letter for the gamepad, a key for the rest
func _key(at: Vector2, what: String, a := 1.0) -> float:
	var s := key_of(what)
	var w := _key_wide(what)
	var r := Rect2(at + Vector2(0, -13), Vector2(w, 26))
	var c := Color(PALE, 0.92 * a)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(INK, 0.72 * a)
	sb.border_color = c
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(13 if using == "pad" else 4)
	sb.anti_aliasing = true
	draw_style_box(sb, r)
	draw_string(plain, Vector2(at.x + w * 0.5 - plain.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x * 0.5, at.y + 6), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, c)
	return w


func _key_wide(what: String) -> float:
	return maxf(26.0, plain.get_string_size(key_of(what), HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 14.0)


## a sentence with buttons in it ("Look at the pot, then {do}."), in the middle, over as many lines as it needs; gives its height
func _rich(s: String, mid: Vector2, px: int, c: Color, wide: float, draw := true) -> Vector2:
	s = s.replace("{look}", String(WAYS["look"][using])).replace("{pick}", String(WAYS["pick"][using])).strip_edges()
	var gap := plain.get_string_size(" ", HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var rows: Array = [[]]
	var long: Array[float] = [0.0]
	for w: String in s.split(" ", false):
		var b := ""
		var rest := w
		if w.begins_with("{"):
			b = w.substr(1, w.find("}") - 1)
			rest = w.substr(w.find("}") + 1)
		var l := (_key_wide(b) + 2.0 if b != "" else 0.0) + plain.get_string_size(rest, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
		if long[-1] > 0.0 and long[-1] + gap + l > wide:
			rows.append([])
			long.append(0.0)
		rows[-1].append([b, rest, l])
		long[-1] += l + (gap if long[-1] > 0.0 else 0.0)
	var most := 0.0
	for i in rows.size():
		most = maxf(most, long[i])
		if not draw:
			continue
		var x := mid.x - long[i] * 0.5
		var y := mid.y + i * (px + 10)
		for w: Array in rows[i]:
			var at := x
			if w[0] != "":
				at += _key(Vector2(x, y - px * 0.34), w[0], c.a) + 2.0
			_txt(plain, w[1], Vector2(at, y), px, c)
			x += float(w[2]) + gap
	return Vector2(most, rows.size() * (px + 10))


func _breath_dots(at: Vector2, many: int, c: Color) -> float:
	for i in many:
		_diamond(at + Vector2(7 + i * 16, 0), 5.5, c, true)
	return many * 16.0


# ── the picture ──

func _draw() -> void:
	boxes = []
	if menu_on > 0.0:
		_draw_menu(menu_on)
	if night == null or not menu.is_empty():
		if room.get("mode") != "rest":
			_draw_words()
		_draw_big()
		return
	var a := 1.0 - menu_on
	if talk.is_empty() and not hand_open:
		_draw_spots(a)
	if String(night.get("over")) == "":              # on the way out nothing is counted any more
		_draw_corner(a)
		_draw_hand(a)
		top = 0.0
		_draw_guide(a)
		_draw_omen(a)
		_draw_point(a)
	_draw_words()
	if not talk.is_empty():
		_draw_talk()
	_draw_big()
	if asks_wait and talk.is_empty() and not hand_open:
		var y := size.y - 196.0
		var s := "Let the room move"
		var w := fell.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x
		var beat := 0.88 + 0.12 * sin(t * 3.0)
		var k := _key_wide("wait") + 12.0
		_shade(Rect2(size.x * 0.5 - (w + k) * 0.5 - 110, y - 24, w + k + 220, 48), 0.55)
		_key(Vector2(size.x * 0.5 - (w + k) * 0.5, y), "wait", beat)
		_txt(fell, s, Vector2(size.x * 0.5 - (w + k) * 0.5 + k, y + 8), 26, Color(GOLD, beat))


func _draw_spots(a: float) -> void:
	for s: Dictionary in spots:
		if not bool(s["seen"]) or String(s["on"]) == focus:
			continue
		var near: float = s["near"]
		if bool(s.get("wanted", false)):                 # what is wanted: a ring that breathes, and its name
			var hot: bool = s["kind"] == "omen" or bool(s.get("hot", false))
			var w := Color(EMBER if hot else GOLD, a)
			var beat := 0.5 + 0.5 * sin(t * 3.6)
			_diamond(s["pos"], 8.0, w, true)
			_diamond(s["pos"], 16.0 + 5.0 * beat, Color(w, a * (0.95 - 0.45 * beat)), false)
			_txt(fell, String(s["name"]) if s["kind"] != "spot" or not hot else "%s, at %s" % [s["tag"], String(s["name"]).left(1).to_lower() + String(s["name"]).substr(1)], s["pos"] + Vector2(0, 46), 24, Color(PALE, a * 0.95), 1)
			continue
		var c := Color(EMBER if s["kind"] == "omen" else (PALE if s["kind"] == "spot" else GOLD), a * lerpf(0.30, 0.95, near))
		var r := lerpf(3.5, 6.0, near) + (1.2 * sin(t * 4.0) if s["kind"] == "omen" else 0.0)
		_diamond(s["pos"], r, c, s["kind"] != "spot")
		if s["kind"] == "omen":
			_diamond(s["pos"], r + 6.0 + 2.0 * sin(t * 4.0), Color(c, c.a * 0.6), false)
		if near > 0.35 and s["kind"] == "spot":
			_txt(plain, String(s["name"]), s["pos"] + Vector2(0, -16), 19, Color(PALE, a * smoothstep(0.35, 0.7, near) * 0.8), 1)
	if focus == "":
		return
	for s: Dictionary in spots:
		if String(s["on"]) != focus:
			continue
		var at: Vector2 = s["pos"]
		_diamond(at, 8.0, Color(GOLD if s["kind"] != "omen" else EMBER, a), true)
		_diamond(at, 14.0, Color(PALE, a * 0.8), false)
		var wide := fell.get_string_size(String(s["name"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
		for o: Dictionary in offers:
			wide = maxf(wide, maxf(_key_wide("do"), _key_wide("pick") if offers.size() > 1 else 0.0) + 20.0 + plain.get_string_size(_offer_text(o), HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x + int(o["cost"]) * 16.0)
		var tall := 46.0 + 35.0 * offers.size()
		var tag: String = s.get("tag", "")
		if tag != "":
			tall += 24.0
			wide = maxf(wide, plain.get_string_size(tag, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x + 10)
		var box := Rect2(at + Vector2(96 if s["kind"] == "person" else 30, -26), Vector2(wide + 44, tall))
		var over := box.end.x > size.x - 40
		if s["kind"] != "person":                              # never across somebody's face
			for f: Vector2 in faces:
				over = over or box.grow_individual(50, 60, 30, 60).has_point(f)
		if over and at.x - 30 - box.size.x > 40:
			box.position.x = at.x - 30 - box.size.x
		box.position.y = clampf(box.position.y, 90.0, size.y - 250.0 - tall + 60.0)
		_shade(box.grow_individual(50, 8, 50, 8), 0.72 * a)
		var y := box.position.y + 24
		_txt(fell, String(s["name"]), Vector2(box.position.x + 10, y), 30, Color(PALE, a))
		if tag != "":
			y += 24
			_txt(plain, tag, Vector2(box.position.x + 10, y), 19, Color(EMBER if s["kind"] == "omen" or s.get("hot", false) else DIM, a))
		for i in offers.size():
			y += 35
			_offer_row(offers[i], Vector2(box.position.x + 10, y), i == pick, a)
			boxes.append({"r": Rect2(box.position.x, y - 25, box.size.x, 34), "pick": i})
		return


func _offer_text(o: Dictionary) -> String:
	if String(o.get("why", "")) != "":
		return "%s: %s" % [o["label"], String(o["why"]).to_lower()] if not String(o["label"]).begins_with("LEAP") else String(o["why"])
	return String(o["label"]) + ("  (%s)" % o["gives"] if o.has("gives") else "")


func _offer_row(o: Dictionary, at: Vector2, on: bool, a: float) -> void:
	var off := String(o.get("why", "")) != ""
	var c := Color(DIM, DIM.a * a) if off or not on else Color(GOLD, a)
	var x := at.x
	if on and not off:
		x += _key(Vector2(x, at.y - 6), "do", a) + 10
	elif offers.size() > 1 or off:
		if not on and offers.find(o) == (pick + 1) % offers.size():       # how to get to the other one
			_key(Vector2(x, at.y - 6), "pick", a * 0.55)
		x += maxf(_key_wide("do"), _key_wide("pick") if offers.size() > 1 else 0.0) + 10
	x += _txt(plain, _offer_text(o), Vector2(x, at.y), 22, c) + 10
	if not off and int(o["cost"]) > 0:
		_breath_dots(Vector2(x, at.y - 6), int(o["cost"]), c)


## the clock, the breaths, and what a door waits for
func _draw_corner(a: float) -> void:
	var c := Vector2(86, size.y - 92)
	var full := float(night.get("d")["inertia_full"])
	_shade(Rect2(-60, size.y - 148, 480, 148), 0.50 * a)
	draw_circle(c, 47, Color(INK, 0.55 * a))
	draw_arc(c, 40, 0, TAU, 64, Color(PALE, 0.22 * a), 6.0, true)
	var u := clampf(heat / full, 0.0, 1.0)
	var hot := GOLD.lerp(EMBER, smoothstep(0.35, 0.85, u))
	if u > 0.004:
		draw_arc(c, 40, -PI / 2, -PI / 2 + TAU * u, 64, Color(hot, a), 6.0, true)
	for i in int(full):
		var d := Vector2.from_angle(-PI / 2 + TAU * i / full)
		draw_line(c + d * 35.5, c + d * 44.5, Color(INK, 0.9 * a), 2.0)
	if float(flash.get("inertia", 0.0)) > 0.0:
		draw_arc(c, 40 + 14 * (1.0 - float(flash["inertia"])), 0, TAU, 64, Color(hot, a * float(flash["inertia"])), 3.0, true)
	var shake := sin(t * 9.0) * 0.02 * smoothstep(0.6, 1.0, u)
	var h := Vector2.from_angle(-PI / 2 + TAU * ((3.0 + 47.0 / 60.0) / 12.0) + shake)      # it says what it always says
	var m := Vector2.from_angle(-PI / 2 + TAU * 47.0 / 60.0 + shake)
	draw_line(c - h * 4, c + h * 16, Color(PALE, a), 3.4, true)
	draw_line(c - m * 5, c + m * 26, Color(PALE, a), 2.2, true)
	draw_circle(c, 3.0, Color(PALE, a))
	_txt(plain, "INERTIA", c + Vector2(0, 68), 16, Color(PALE, 0.85 * a), 1)
	var x := 158.0
	var y := size.y - 108.0
	var base := int(night.get("d")["breaths"])
	var now := int(night.get("breaths"))
	for i in maxi(base, now):
		var on := i < now
		var p := Vector2(x + 12 + i * 32, y)
		var r := 11.0
		if float(flash.get("breath", 0.0)) > 0.0 and i == now:
			r += 8.0 * float(flash["breath"])
		_diamond(p, r, Color(GOLD if on else PALE, (1.0 if on else 0.30) * a), on)
	_txt(plain, "BREATHS" if now != 1 else "BREATH", Vector2(x + 8 + maxi(base, now) * 32, y + 6), 16, Color(PALE, 0.85 * a))
	# what a door still waits for
	var held: Dictionary = night.get("held")
	var seen := int(night.call("seen"))
	var need := int(night.get("d")["need_seen"])
	var marks: Array = [["stick", held.has("stick")], ["cloth", held.has("cloth")], ["small", held.has("small")]]
	for i in need:
		marks.append(["eye%d" % i, i < seen])
	marks.append(["paw", int(night.get("faith")) >= 2])
	y = size.y - 66.0
	for i in marks.size():
		var p := Vector2(x + 12 + i * 34, y)
		var on: bool = marks[i][1]
		var f := float(flash.get(marks[i][0], 0.0))
		var col := Color(GOLD if on else PALE, (1.0 if on else 0.34 + 0.4 * clampf(show_wants, 0.0, 1.0)) * a)
		if f > 0.0:
			draw_circle(p, 22 * (1.4 - f * 0.4), Color(GOLD, 0.28 * f * a))
		_mark(String(marks[i][0]), p, col, on)
	if coffee_shown():
		_cup(Vector2(x + 126 + maxi(base, now) * 32, y - 42), Color(PALE, a))
		_txt(plain, "coffee", Vector2(x + 146 + maxi(base, now) * 32, y - 35), 19, Color(PALE, 0.9 * a))
	if show_wants > 0.0:
		var w: PackedStringArray = night.call("wants")
		var s := "A door is ready for you." if w.is_empty() else "A door still wants " + ", ".join(w) + "."
		var lit := a * clampf(show_wants, 0.0, 1.0)
		var wide := fell.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x
		_shade(Rect2(0, size.y - 222, 40 + wide + 120, 48), 0.6 * lit)
		_txt(fell, s, Vector2(40, size.y - 190), 26, Color(PALE, lit))


func coffee_shown() -> bool:
	return bool(night.get("coffee"))


func _mark(what: String, p: Vector2, c: Color, on: bool) -> void:
	match what:
		"stick":
			draw_line(p + Vector2(-8, 9), p + Vector2(8, -9), c, 3.2, true)
			draw_line(p + Vector2(8, -9), p + Vector2(10.5, -8), c, 1.4, true)
			draw_line(p + Vector2(8, -9), p + Vector2(8.5, -12), c, 1.4, true)
		"cloth":
			_diamond(p, 10.0, c, false)
			draw_line(p + Vector2(-5, -5), p + Vector2(5, 5), c, 1.4, true)
		"small":
			draw_arc(p, 6.0, 0, TAU, 24, c, 2.0, true)
			draw_circle(p, 2.4 if on else 1.4, c)
		"paw":
			draw_circle(p + Vector2(0, 4), 5.4, c)
			for q: Vector2 in [Vector2(-7.5, -2), Vector2(-3, -7), Vector2(3, -7), Vector2(7.5, -2)]:
				draw_circle(p + q, 2.7, c)
		_:
			if what.begins_with("eye"):
				var up := PackedVector2Array()
				var dn := PackedVector2Array()
				for i in 13:
					var k := i / 12.0
					var open := 7.0 if on else 1.6
					up.append(p + Vector2(lerpf(-10.5, 10.5, k), -sin(PI * k) * open))
					dn.append(p + Vector2(lerpf(-10.5, 10.5, k), sin(PI * k) * (open if on else 4.5)))
				draw_polyline(up, c, 1.8, true)
				draw_polyline(dn, c, 1.8, true)
				if on:
					draw_circle(p, 3.6, c)


func _cup(p: Vector2, c: Color) -> void:
	draw_polyline(PackedVector2Array([p + Vector2(-7, -5), p + Vector2(-5.5, 7), p + Vector2(5.5, 7), p + Vector2(7, -5), p + Vector2(-7, -5)]), c, 1.8, true)
	draw_arc(p + Vector2(8, 0), 3.4, -PI / 2, PI / 2, 10, c, 1.6, true)
	for i in 2:
		var x := -3.0 + 6.0 * i
		draw_polyline(PackedVector2Array([p + Vector2(x, -8), p + Vector2(x + 2 * sin(t * 2.0 + i), -12), p + Vector2(x - sin(t * 2.0 + i), -16)]), Color(c, c.a * 0.6), 1.3, true)


# ── the cards ──

func _card_rect(i: int, n: int) -> Rect2:
	if hand_open:
		var w := 158.0
		var gap := 26.0
		var all := n * w + (n - 1) * gap
		return Rect2(size.x * 0.5 - all * 0.5 + i * (w + gap), size.y * 0.5 - 150 - (12 if i == hand_pick else 0), w, 250)
	return Rect2(size.x - 48 - (n - i) * 66.0, size.y - 128, 58, 92)


func _draw_hand(a: float) -> void:
	var cards: Array = night.get("cards")
	var info: Dictionary = night.get("d")["cards"]
	if not hand_open:
		for i in cards.size():
			_card(String(cards[i]), _card_rect(i, cards.size()), a)
		if talk.is_empty() and room.get("mode") == "play":
			var s := "Cards and more" if not cards.is_empty() else "More"
			var w := plain.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
			var x := size.x - 48 - w - _key_wide("more") - 8
			_key(Vector2(x, size.y - 20), "more", a * 0.8)
			_txt(plain, s, Vector2(size.x - 48, size.y - 14), 17, Color(PALE, 0.75 * a), 2)
		return
	draw_rect(Rect2(Vector2.ZERO, size), Color(INK, 0.55))
	for i in cards.size():
		var r := _card_rect(i, cards.size())
		_card(String(cards[i]), r, a, i == hand_pick)
		boxes.append({"r": r, "card": i})
	var y := size.y * 0.5 + 146
	if cards.is_empty():
		y = size.y * 0.5 - 20
		_txt(fell, "No cards yet. Somebody who has seen you leaves you one.", Vector2(size.x * 0.5, y), 27, Color(PALE, 0.85), 1)
	else:
		var id := String(cards[clampi(hand_pick, 0, cards.size() - 1)])
		_txt(fell, String(info[id]["does"]), Vector2(size.x * 0.5, y), 29, PALE, 1)
		if bool(night.call("card_helps", id)) and bool(night.call("allowed", "card:" + id)):
			_rich("{do} plays it", Vector2(size.x * 0.5, y + 36), 19, GOLD, 600)
		else:
			_txt(plain, "Nothing for it to do just now", Vector2(size.x * 0.5, y + 36), 19, DIM, 1)
	# everything there is a button for, to be clicked as well
	var all: Array = [["wait", "Let the room move", bool(night.call("allowed", "wait"))], ["rest", "Pause", true], ["back", "Back", true]]
	var wide := 0.0
	for b: Array in all:
		wide += plain.get_string_size(b[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x + (0.0 if using == "mouse" else _key_wide(b[0]) + 8.0) + 56.0
	var x := size.x * 0.5 - wide * 0.5 + 28.0
	y += 92
	_shade(Rect2(x - 110, y - 28, wide + 164, 84), 0.55)
	for b: Array in all:
		var on: bool = hand_on == b[0] and using == "mouse" and b[2]
		var from := x
		if using != "mouse":
			x += _key(Vector2(x, y - 7), b[0], 1.0 if b[2] else 0.4) + 8.0
		x += _txt(plain, b[1], Vector2(x, y), 21, GOLD if on else Color(PALE, 0.88 if b[2] else 0.35))
		boxes.append({"r": Rect2(from - 22, y - 28, x - from + 44, 44), "button": b[0]})
		x += 56.0
	var w: PackedStringArray = night.call("wants")
	_txt(plain, "A door is ready for you." if w.is_empty() else "A door still wants " + room.call("_and", w) + ".", Vector2(size.x * 0.5, y + 36), 18, Color(PALE, 0.75), 1)


## a card: a dark ground, a gold line, its number, its sign. The same card has the same face everywhere.
func _card(id: String, r: Rect2, a: float, lit := false) -> void:
	var k := r.size.x / 158.0
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.075, 0.050, 0.040, 0.96 * a)
	sb.border_color = Color(GOLD, (1.0 if lit else 0.75) * a)
	sb.set_border_width_all(maxi(1, int(2.0 * k + (1.0 if lit else 0.0))))
	sb.set_corner_radius_all(int(7 * k) + 2)
	sb.shadow_color = Color(0, 0, 0, 0.5 * a)
	sb.shadow_size = int(10 * k) + 2
	draw_style_box(sb, r)
	draw_rect(r.grow(-7.0 * k), Color(GOLD, 0.38 * a), false, 1.0)
	var d: Dictionary = night.get("d")["cards"] if night != null else {}
	var c: Dictionary = d.get(id, {"name": "The Fool", "num": "0"})
	var mid := r.get_center() + Vector2(0, -6 * k)
	_sign(id, mid, k, Color(GOLD, a))
	_txt(caps, String(c["num"]), Vector2(r.get_center().x, r.position.y + 29 * k), maxi(9, int(17 * k)), Color(PALE, a), 1, -1, 0.0)
	if k > 0.6:
		_txt(caps, String(c["name"]).to_upper(), Vector2(r.get_center().x, r.end.y - 20 * k), int(14 * k), Color(PALE, a), 1, r.size.x - 22 * k, 0.0)


func _sign(id: String, p: Vector2, k: float, c: Color) -> void:
	var w := maxf(1.2, 2.2 * k)
	match id:
		"magician":                              # as above, so below
			var q := PackedVector2Array()
			for i in 49:
				var u := TAU * i / 48.0
				q.append(p + Vector2(sin(u) * 34, sin(u * 2.0) * 13 - 34) * k)
			draw_polyline(q, c, w, true)
			draw_line(p + Vector2(0, -12) * k, p + Vector2(0, 46) * k, c, w, true)
			draw_line(p + Vector2(-26, 46) * k, p + Vector2(26, 46) * k, c, w, true)
			for s in [-1.0, 1.0]:
				draw_line(p + Vector2(0, -12) * k, p + Vector2(s * 7, -3) * k, c, w, true)
		"hermit":                                # a lamp in the dark
			draw_polyline(PackedVector2Array([p + Vector2(-17, -18) * k, p + Vector2(0, -36) * k, p + Vector2(17, -18) * k, p + Vector2(17, 24) * k, p + Vector2(-17, 24) * k, p + Vector2(-17, -18) * k, p + Vector2(17, -18) * k]), c, w, true)
			draw_arc(p + Vector2(0, -42) * k, 6 * k, 0, TAU, 20, c, w, true)
			_star(p + Vector2(0, 4) * k, 12 * k, 6, c, w)
			for i in 5:
				var u := lerpf(0.25, PI - 0.25, i / 4.0)
				draw_line(p + Vector2(cos(u) * 30, 20 + sin(u) * 18) * k, p + Vector2(cos(u) * 42, 20 + sin(u) * 30) * k, Color(c, c.a * 0.6), w * 0.7, true)
		"moon":
			draw_arc(p, 34 * k, 0.55, TAU - 0.55, 40, c, w, true)
			var q := p + Vector2(20, 0) * k
			draw_arc(q, 20.5 * k, 1.05, TAU - 1.05, 30, c, w, true)
			for i in 3:
				draw_line(p + Vector2(-16 + i * 16, 48) * k, p + Vector2(-16 + i * 16, 58) * k, Color(c, c.a * 0.6), w, true)
		"star":
			_star(p, 38 * k, 8, c, w)
			_star(p, 16 * k, 8, Color(c, c.a * 0.6), w * 0.7)
		"justice":
			draw_line(p + Vector2(0, -40) * k, p + Vector2(0, 44) * k, c, w, true)
			draw_line(p + Vector2(-34, -26) * k, p + Vector2(34, -26) * k, c, w, true)
			for s in [-1.0, 1.0]:
				draw_line(p + Vector2(s * 34, -26) * k, p + Vector2(s * 46, 8) * k, Color(c, c.a * 0.7), w * 0.7, true)
				draw_line(p + Vector2(s * 34, -26) * k, p + Vector2(s * 22, 8) * k, Color(c, c.a * 0.7), w * 0.7, true)
				draw_arc(p + Vector2(s * 34, 8) * k, 13 * k, 0, PI, 16, c, w, true)
			draw_line(p + Vector2(-16, 44) * k, p + Vector2(16, 44) * k, c, w, true)
		"strength":                              # the one who comes when her name is said
			draw_circle(p + Vector2(0, 14) * k, 17 * k, c)
			for q: Vector2 in [Vector2(-26, -4), Vector2(-10, -20), Vector2(10, -20), Vector2(26, -4)]:
				draw_circle(p + q * k, 8 * k, c)
		_:                                       # the Fool: a step off the edge, a bundle, a small dog
			draw_polyline(PackedVector2Array([p + Vector2(-58, 44) * k, p + Vector2(6, 44) * k, p + Vector2(14, 58) * k, p + Vector2(10, 74) * k]), c, w, true)
			draw_line(p + Vector2(-20, 6) * k, p + Vector2(34, -44) * k, c, w * 1.2, true)
			_diamond(p + Vector2(38, -36) * k, 12 * k, c, false)
			draw_circle(p + Vector2(-4, -30) * k, 9 * k, c)
			draw_line(p + Vector2(-5, -20) * k, p + Vector2(-9, 14) * k, c, w * 2.0, true)
			draw_line(p + Vector2(-9, 14) * k, p + Vector2(-20, 43) * k, c, w * 1.6, true)
			draw_line(p + Vector2(-9, 14) * k, p + Vector2(14, 32) * k, c, w * 1.6, true)
			draw_line(p + Vector2(-50, 34) * k, p + Vector2(-34, 32) * k, c, w * 2.2, true)
			draw_line(p + Vector2(-34, 32) * k, p + Vector2(-29, 26) * k, c, w * 2.0, true)
			for x: float in [-48.0, -37.0]:
				draw_line(p + Vector2(x, 34) * k, p + Vector2(x, 43) * k, c, w, true)
			draw_line(p + Vector2(-50, 34) * k, p + Vector2(-56, 25) * k, c, w, true)
			draw_arc(p + Vector2(30, -70) * k, 11 * k, 0, TAU, 24, Color(c, c.a * 0.7), w, true)


func _star(p: Vector2, r: float, n: int, c: Color, w: float) -> void:
	var q := PackedVector2Array()
	for i in n * 2 + 1:
		q.append(p + Vector2.from_angle(-PI / 2 + PI * i / n) * (r if i % 2 == 0 else r * 0.36))
	draw_polyline(q, c, w, true)


## the card that was just dealt, for a moment in the middle of it all
func _draw_big() -> void:
	if float(big[1]) <= 0.0 or night == null:
		return
	var left: float = big[1]
	var a := smoothstep(0.0, 0.35, left) * (1.0 - smoothstep(2.35, 2.6, left))
	var r := Rect2(size.x * 0.5 - 94, size.y * 0.5 - 205 + 18 * (1.0 - a), 188, 298)
	_card(String(big[0]), r, a, true)
	var c: Dictionary = (night.get("d")["cards"] as Dictionary).get(String(big[0]), {})
	if not c.is_empty():
		_shade(Rect2(size.x * 0.5 - 330, r.end.y + 14, 660, 42), 0.6 * a)
		_txt(fell, String(c["does"]), Vector2(size.x * 0.5, r.end.y + 43), 27, Color(PALE, a), 1)


# ── what the room is about to do ──

## the guide: what to do now, and with what. It doesn't go until it is done
func _draw_guide(a: float) -> void:
	if guide.is_empty() or hand_open and not String(guide.get("do", "")).begins_with("Play"):
		return
	var k := a * (0.45 if guide_done else 1.0)
	var wide := minf(size.x - 160.0, 900.0)
	var how := _rich(String(guide["how"]), Vector2.ZERO, 21, PALE, wide, false)
	var w := maxf(fell.get_string_size(String(guide["do"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x + 60.0, how.x)
	top = 80.0 + how.y
	_shade(Rect2(size.x * 0.5 - w * 0.5 - 120, 0, w + 240, top), 0.66 * k)
	if not bool(guide.get("last", false)):
		_txt(plain, "GUIDE  %d OF %d" % [int(guide["step"]) + 1, int(guide["of"])], Vector2(size.x * 0.5, 28), 15, Color(GOLD, 0.9 * k), 1)
	var tw := _txt(fell, String(guide["do"]), Vector2(size.x * 0.5, 61), 34, Color(GOLD, k), 1)
	if guide_done:
		var p := Vector2(size.x * 0.5 + tw * 0.5 + 24, 50)
		draw_polyline(PackedVector2Array([p + Vector2(-8, 0), p + Vector2(-2, 7), p + Vector2(10, -9)]), Color(GOLD, a), 3.0, true)
	_rich(String(guide["how"]), Vector2(size.x * 0.5, 91), 21, Color(PALE, k), wide)


func _draw_omen(a: float) -> void:
	if omen_on <= 0.0 or not talk.is_empty() or hand_open or omen_line[0] == "":
		return
	if not guide.is_empty() and not guide_done and not bool(guide.get("last", false)):      # one thing at a time
		return
	a *= omen_on
	var y := top + 40.0
	var wide := minf(size.x - 160.0, 1100.0)
	var ls := _lines(plain, String(omen_line[1]), 20, wide)
	var w := fell.get_string_size(String(omen_line[0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 28).x
	for l: String in ls:
		w = maxf(w, plain.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x)
	_shade(Rect2(size.x * 0.5 - w * 0.5 - 120, y - 32, w + 240, 46 + ls.size() * 26), 0.58 * a)
	_txt(fell, String(omen_line[0]), Vector2(size.x * 0.5, y), 28, Color(EMBER.lerp(PALE, 0.25), a), 1)
	for i in ls.size():
		_txt(plain, ls[i], Vector2(size.x * 0.5, y + 27 + i * 26), 20, Color(PALE, 0.88 * a), 1)
	top = y + 14 + ls.size() * 26


## an arrow at the edge of the picture: turn this way, or look up, or down
func _draw_point(a: float) -> void:
	if point.is_empty() or not talk.is_empty() or hand_open:
		return
	var d: Vector2 = point["way"]
	var turn := rad_to_deg(d.x)
	var tip := rad_to_deg(d.y)                                          # below 0: it is higher up
	var go := Vector2(turn, tip).normalized()
	if absf(turn) > 55.0:                                               # far round: turn first
		go = Vector2(signf(turn), clampf(tip / 60.0, -0.35, 0.35)).normalized()
	var mid := Vector2(size.x * 0.5, size.y * 0.5 + 10)
	var room_ := Vector2(size.x * 0.5 - 110, 0)
	room_.y = (mid.y - top - 56.0) if go.y < 0 else (size.y - 240.0 - mid.y)
	var far := minf(room_.x / maxf(absf(go.x), 0.001), room_.y / maxf(absf(go.y), 0.001))
	var p := mid + go * minf(far, size.y * 0.42 if absf(go.x) < 0.75 else far)
	var c := EMBER if bool(point["hot"]) else GOLD
	var beat := 7.0 * (0.5 + 0.5 * sin(t * 4.0))
	var side := go.orthogonal()
	draw_circle(p, 44, Color(INK, 0.42 * a))
	for i in 2:
		var q := p + go * (beat + 4.0 - 15.0 * i)
		draw_polyline(PackedVector2Array([q - go * 13 + side * 19, q, q - go * 13 - side * 19]), Color(c, a * (1.0 - 0.45 * i)), 4.0, true)
	var words_ := PackedStringArray()
	if absf(turn) > 14.0:
		words_.append("turn right" if turn > 0 else "turn left")
	if absf(tip) > 11.0 and absf(turn) < 75.0:
		words_.append("look down" if tip > 0 else "look up")
	if words_.is_empty():
		words_.append("this way")
	var s := " and ".join(words_)
	_txt(plain, s.left(1).to_upper() + s.substr(1), p + (Vector2(0, 66) if go.y <= 0.5 else Vector2(0, -52)), 20, Color(PALE, a), 1)


# ── words ──

func _draw_words() -> void:
	if words_on <= 0.0 or words == "" or hand_open:
		return
	var a := words_on * (0.62 if words_old and talk.is_empty() else 1.0)
	var px := 27
	var f: Font = fell if who != "" else fell_i
	var wide := minf(size.x - 760.0, 860.0) if menu.is_empty() else 860.0
	wide = maxf(wide, 560.0)
	var ls := _lines(f, words, px, wide)
	var tall := ls.size() * 34.0
	var y := size.y - 52.0 - tall
	if not talk.is_empty():                       # what one is answering stays over the answers
		y = size.y - 74.0 - talk.size() * 46.0 - 50.0 - tall
	_shade(Rect2(size.x * 0.5 - wide * 0.5 - 90, y - 16 - (24 if who != "" else 0), wide + 180, tall + 32 + (24 if who != "" else 0)), 0.60 * a)
	if who != "":
		_txt(caps, who.to_upper(), Vector2(size.x * 0.5, y), 16, Color(GOLD, a), 1)
	for i in ls.size():
		_txt(f, ls[i], Vector2(size.x * 0.5, y + 26 + i * 34), px, Color(PALE, a), 1)


## three things to say: two that are true, and the job
func _draw_talk() -> void:
	var wide := 0.0
	for r: Dictionary in talk:
		wide = maxf(wide, fell.get_string_size(String(r["text"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 27).x + (330.0 if bool(r["hides"]) else 0.0))
	wide = minf(wide + 110, size.x - 200)
	var x := size.x * 0.5 - wide * 0.5
	var y := size.y - 74.0 - talk.size() * 46.0
	_shade(Rect2(x - 110, y - 20, wide + 220, talk.size() * 46 + 34), 0.66)
	for i in talk.size():
		var r: Dictionary = talk[i]
		var on := i == pick
		var at := Vector2(x + 44, y + 22 + i * 46)
		if on:
			_key(Vector2(x + 34 - _key_wide("do"), at.y - 9), "do")
		var w := _txt(fell if not bool(r["hides"]) else fell_i, String(r["text"]), at, 27, (GOLD if on else Color(PALE, 0.78)))
		if bool(r["hides"]):
			_txt(plain, "back to work: no breath, one inertia", at + Vector2(w + 16, -1), 19, Color(PALE, 0.8 if on else 0.55))
		boxes.append({"r": Rect2(x - 30, at.y - 30, wide + 60, 44), "pick": i})


# ── the title, a rest, and the end ──

func _draw_menu(a: float) -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(INK, 0.30 * a))
	var x := maxf(size.x * 0.5 - 690.0, 90.0)
	var deep := PackedColorArray([Color(INK, 0.86 * a), Color(INK, 0.0), Color(INK, 0.0), Color(INK, 0.86 * a)])
	draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(x + 900, 0), Vector2(x + 900, size.y), Vector2(0, size.y)]), deep)
	var y := size.y * 0.5 - 150.0
	if menu_card != "":
		_card(menu_card, Rect2(minf(size.x * 0.5 + 420.0, size.x - 330.0), size.y * 0.5 - 214, 270, 427), a, true)
	if menu.is_empty():
		return
	_txt(caps, String(menu_head[0]), Vector2(x, y), 17, Color(GOLD, a))
	_txt(caps, String(menu_head[1]), Vector2(x - 2, y + 58), 54, Color(PALE, a))
	var ls := _lines(fell_i, String(menu_head[2]), 24, 590.0)
	for i in ls.size():
		_txt(fell_i, ls[i], Vector2(x, y + 98 + i * 30), 24, Color(PALE, 0.82 * a))
	y += 138 + ls.size() * 30
	for i in menu.size():
		var m: Dictionary = menu[i]
		var on := i == pick
		if on:
			_diamond(Vector2(x + 8, y - 9), 7, Color(GOLD, a), true)
		var w := _txt(fell, String(m["label"]), Vector2(x + 30, y), 31, Color(GOLD if on else PALE, (1.0 if on else 0.72) * a))
		if String(m.get("note", "")) != "":
			_txt(plain, String(m["note"]), Vector2(x + 30 + w + 18, y - 2), 19, Color(PALE, (0.8 if on else 0.5) * a))
		boxes.append({"r": Rect2(x - 10, y - 32, 640, 44), "pick": i})
		y += 46
