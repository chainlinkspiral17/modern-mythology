extends Control
## TitleOver: a chapter's title, or the name of a place, lettered over the
## living picture (draft 1, 2027-01-01). Andy: "let's lose the title cards, put
## the title text over the opening. some chapters need more room to breathe at
## the begining, like high priestess."
##
## GameEngine puts one up over a staged scene (StageView, PlaceOpening) in
## place of ChapterCard and InterludePanel, which stay for the chapters that
## have no staged picture to letter.
##
##   big({"kicker", "title", "sub", "place"}, side, high)   a chapter opens; side: "center" | "left" | "right";
##                   high: where the middle of the words is, from the top of the screen (0.4)
##   small(text, sub)                                 where we are now, top left, while the picture goes on
##   come(after)     comes in, `after` seconds from now
##   hurry()         a press before it has been seen: it comes at once
##   seen()          for how many seconds it has stood there in full
##   leave(over)     goes, softly, and frees itself
## It never takes a click or a key: the engine asks it, so mouse, keys and pad
## are one path.

const C_TITLE := Color(0.965, 0.935, 0.865)
const C_KICKER := Color(0.97, 0.87, 0.64)
const C_SUB := Color(0.93, 0.89, 0.80)
const IN_S := 1.3

var _box: VBoxContainer
var _shade: TextureRect
var _wait := -1.0
var _in := 0.0
var _seen := 0.0
var _rushed := false
var _leaving := false


func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	modulate.a = 0.0


func big(words: Dictionary, side: String = "center", high: float = 0.40) -> void:
	var at: float = {"left": 0.0, "right": 1.0}.get(side, 0.5)
	_lay(at, high, 0.62)
	_box.add_theme_constant_override("separation", 10)
	var how: int = HORIZONTAL_ALIGNMENT_CENTER
	if side == "left":
		how = HORIZONTAL_ALIGNMENT_LEFT
	elif side == "right":
		how = HORIZONTAL_ALIGNMENT_RIGHT
	_line(String(words.get("kicker", "")), SkinDB.F_CINZEL, 24, C_KICKER, how, 4, 0.7)
	_line(String(words.get("title", "")), SkinDB.F_IMFELL_R, 74, C_TITLE, how, 1)
	_line(String(words.get("sub", "")), SkinDB.F_IMFELL_I, 32, C_SUB, how, 0)
	_line(String(words.get("place", "")), SkinDB.F_LITERATA_I, 25, C_SUB, how, 0, 0.35)


func small(text: String, sub: String) -> void:
	_lay(0.0, 0.17, 0.46)
	_box.add_theme_constant_override("separation", 2)
	_line(text, SkinDB.F_IMFELL_R, 42, C_TITLE, HORIZONTAL_ALIGNMENT_LEFT, 0)
	_line(sub, SkinDB.F_LITERATA_I, 23, C_SUB, HORIZONTAL_ALIGNMENT_LEFT, 0)


## the words in one column, and a soft dark behind them, so that they read over
## a bright wall as over a dark one without a plate of their own
func _lay(at: float, high: float, wide: float) -> void:
	_shade = TextureRect.new()
	var soft := GradientTexture2D.new()
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
	g.colors = PackedColorArray([Color(0.02, 0.012, 0.008, 0.66), Color(0.02, 0.012, 0.008, 0.40), Color(0.02, 0.012, 0.008, 0.0)])
	soft.gradient = g
	soft.fill = GradientTexture2D.FILL_RADIAL
	soft.fill_from = Vector2(0.5, 0.5)
	soft.fill_to = Vector2(1.0, 0.5)
	soft.width = 256
	soft.height = 256
	_shade.texture = soft
	_shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_shade)
	_box = VBoxContainer.new()
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_box.alignment = BoxContainer.ALIGNMENT_CENTER
	var edge := 0.055
	_box.anchor_left = lerpf(edge, 1.0 - edge - wide, at)
	_box.anchor_right = _box.anchor_left + wide
	_box.anchor_top = high
	_box.anchor_bottom = high
	_box.grow_vertical = Control.GROW_DIRECTION_BOTH
	add_child(_box)
	_box.resized.connect(_fit)


## the dark is as big as the words are, not as their column
func _fit() -> void:
	var r := Rect2()
	for l: Node in _box.get_children():
		var t := l as Label
		if t == null:
			continue
		var w: float = minf(t.get_theme_font("font").get_multiline_string_size(t.text, HORIZONTAL_ALIGNMENT_LEFT, _box.size.x, t.get_theme_font_size("font_size")).x, _box.size.x)   # the longest line, of a title that breaks
		var x: float = 0.0
		if t.horizontal_alignment == HORIZONTAL_ALIGNMENT_CENTER:
			x = (_box.size.x - w) * 0.5
		elif t.horizontal_alignment == HORIZONTAL_ALIGNMENT_RIGHT:
			x = _box.size.x - w
		var q := Rect2(_box.position + Vector2(x, t.position.y), Vector2(w, t.size.y))
		r = q if r.size == Vector2.ZERO else r.merge(q)
	var more := Vector2(r.size.x * 0.30 + 90.0, r.size.y * 0.55 + 60.0)
	_shade.position = r.position - more
	_shade.size = r.size + more * 2.0


func _line(text: String, face: String, tall: int, colour: Color, how: int, apart: int, bold: float = 0.0) -> void:
	if text.strip_edges() == "":
		return
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = how as HorizontalAlignment
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if ResourceLoader.exists(face):
		var f := FontVariation.new()
		f.base_font = load(face) as Font
		f.spacing_glyph = apart
		f.variation_embolden = bold
		l.add_theme_font_override("font", f)
	l.add_theme_font_size_override("font_size", tall)
	l.add_theme_color_override("font_color", colour)
	l.add_theme_color_override("font_shadow_color", Color(0.0, 0.0, 0.0, 0.72))
	l.add_theme_constant_override("shadow_offset_x", 0)
	l.add_theme_constant_override("shadow_offset_y", 2)
	l.add_theme_constant_override("shadow_outline_size", 7)
	_box.add_child(l)


func come(after: float = 0.0) -> void:
	_wait = maxf(after, 0.0)


func hurry() -> void:
	_wait = 0.0
	_rushed = true


func seen() -> float:
	return _seen


func leave(over: float = 0.9) -> void:
	if _leaving:
		return
	_leaving = true
	var tw := create_tween()
	tw.tween_property(self, "modulate:a", 0.0, over).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_callback(queue_free)


func _process(delta: float) -> void:
	if _leaving or _wait < 0.0:
		return
	var d: float = minf(delta, 0.1)            # a hitch while a room loads is not time the reader had
	if _wait > 0.0:
		_wait = maxf(_wait - d, 0.0)
		return
	_in = minf(_in + d / (IN_S * (0.3 if _rushed else 1.0)), 1.0)
	modulate.a = smoothstep(0.0, 1.0, _in)
	if _in >= 1.0:
		_seen += d
