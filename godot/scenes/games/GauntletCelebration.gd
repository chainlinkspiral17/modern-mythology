extends Control
## GAUNTLET CELEBRATION (round 5, 2026-12-22): the centred beat when you
## connect with someone (and the bigger one when the run is won).
##
## A face, a name, one warm word, held ~1.5 s and gone. Any key, click
## or pad button skips it, and the press still reaches the game (the
## beat never costs the player an input). Mouse passes straight through.
## HUD, not world: the game skips it entirely while F4 hides the HUD.

var hold_sec: float = 1.5
var _closing: bool = false


## face: Texture2D or null. accent: the warm colour of the beat.
func setup(face: Texture2D, title: String, subtitle: String, accent: Color, big: bool = false) -> void:
	name = "connect_celebration"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_level = true
	z_index = 150
	var view: Vector2 = get_viewport_rect().size if is_inside_tree() else Vector2(1280, 720)
	position = Vector2.ZERO
	size = view
	var panel := PanelContainer.new()
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.07, 0.05, 0.04, 0.88)
	sb.border_color = accent
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(10)
	sb.content_margin_left = 26
	sb.content_margin_right = 26
	sb.content_margin_top = 18
	sb.content_margin_bottom = 18
	sb.shadow_color = Color(accent.r, accent.g, accent.b, 0.35)
	sb.shadow_size = 18 if big else 10
	panel.add_theme_stylebox_override("panel", sb)
	add_child(panel)
	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 6)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(vb)
	if face != null:
		var tr := TextureRect.new()
		tr.texture = face
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		tr.custom_minimum_size = Vector2(150, 150) if big else Vector2(112, 112)
		tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		vb.add_child(tr)
	var t := Label.new()
	t.text = title
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t.add_theme_font_size_override("font_size", 30 if big else 22)
	t.add_theme_color_override("font_color", Color(0.96, 0.92, 0.84))
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(t)
	var s := Label.new()
	s.text = subtitle
	s.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	s.add_theme_font_size_override("font_size", 17 if big else 15)
	s.add_theme_color_override("font_color", accent)
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(s)
	# Centre once laid out, then ease in with a small rise.
	panel.modulate = Color(1, 1, 1, 0)
	await get_tree().process_frame
	if not is_instance_valid(panel):
		return
	panel.position = (size - panel.size) * 0.5 + Vector2(0, -40)
	panel.pivot_offset = panel.size * 0.5
	panel.scale = Vector2(0.92, 0.92)
	var tw := create_tween().set_parallel(true)
	tw.tween_property(panel, "modulate:a", 1.0, 0.22).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tw.tween_property(panel, "scale", Vector2.ONE, 0.32).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(panel, "position:y", panel.position.y + 10.0, 0.32).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	var tw2 := create_tween()
	tw2.tween_interval(0.32 + hold_sec)
	tw2.tween_callback(close)


func close() -> void:
	if _closing or not is_inside_tree():
		return
	_closing = true
	var tw := create_tween()
	tw.tween_property(self, "modulate:a", 0.0, 0.25).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	tw.tween_callback(queue_free)


func _input(ev: InputEvent) -> void:
	# Skip on any press; never mark it handled, so the press still acts.
	if (ev is InputEventKey and (ev as InputEventKey).pressed and not (ev as InputEventKey).echo) \
			or (ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed) \
			or (ev is InputEventJoypadButton and (ev as InputEventJoypadButton).pressed):
		close()
