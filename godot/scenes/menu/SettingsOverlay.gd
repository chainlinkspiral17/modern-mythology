extends Control
## Settings overlay — text speed, font size, screen resolution, audio, misc.

signal closed

const C_GOLD   := Color(0.78, 0.66, 0.29)
const C_BG     := Color(0.039, 0.031, 0.020, 0.97)
const C_BORDER := Color(0.70, 0.55, 0.24, 0.35)
const C_TXT    := Color(0.83, 0.79, 0.69)
const C_DIM    := Color(0.50, 0.47, 0.38, 0.7)


func open() -> void:
	_rebuild()
	_rise_over_siblings()
	visible = true

## (2026-11-10, the user: "making choices in the menu still breaks the
## game.") Opened from the pause menu, this panel was drawn UNDER it (the
## pause menu sits 19 layers higher) while, being later in the tree, it took
## every click: SETTINGS looked like it did nothing, the pause menu's buttons
## went dead, and Escape closed the pause menu, un-paused the story and left
## this panel sitting over it. So: it rises over whatever is up when it
## opens, and Escape closes IT, first (see _input).
func _rise_over_siblings() -> void:
	var par: Node = get_parent()
	if par == null:
		return
	var top: int = z_index
	for sib in par.get_children():
		if sib != self and sib is CanvasItem and (sib as CanvasItem).visible:
			top = maxi(top, (sib as CanvasItem).z_index + 1)
	z_index = top


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("menu_back"):
		get_viewport().set_input_as_handled()
		visible = false
		closed.emit()



func _rebuild() -> void:
	for ch in get_children():
		ch.queue_free()

	var backdrop := ColorRect.new()
	backdrop.color = Color(0, 0, 0, 0.65)
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(backdrop)

	# (2026-10-19, the user: "settings menu is busted") The card was exactly
	# the canvas's height (touching top and bottom) and its column's
	# offsets did nothing inside the ScrollContainer, so every row ran flush
	# against the left edge and under the scrollbar. The card now sits 24 px
	# inside the screen and the rows inside a MarginContainer.
	var card := Panel.new()
	card.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	card.offset_left   = -340
	card.offset_right  = 340
	card.offset_top    = -336
	card.offset_bottom = 336
	var st := StyleBoxFlat.new()
	st.bg_color     = C_BG
	st.border_color = C_BORDER
	st.set_border_width_all(1)
	card.add_theme_stylebox_override("panel", st)
	add_child(card)

	# Scrollable content inside the card
	var scroll := ScrollContainer.new()
	scroll.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	scroll.offset_left   = 0
	scroll.offset_right  = 0
	scroll.offset_top    = 0
	scroll.offset_bottom = 0
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	card.add_child(scroll)

	var pad := MarginContainer.new()
	pad.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pad.add_theme_constant_override("margin_left", 32)
	pad.add_theme_constant_override("margin_right", 40)     # room for the scrollbar
	pad.add_theme_constant_override("margin_top", 4)
	pad.add_theme_constant_override("margin_bottom", 4)
	scroll.add_child(pad)

	var vbox := VBoxContainer.new()
	vbox.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vbox.add_theme_constant_override("separation", 14)
	pad.add_child(vbox)

	# Top padding
	var top_pad := Control.new()
	top_pad.custom_minimum_size.y = 24
	vbox.add_child(top_pad)

	# Header row with close button
	var header_row := HBoxContainer.new()
	vbox.add_child(header_row)
	var heading_lbl := _heading("SETTINGS")
	heading_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header_row.add_child(heading_lbl)
	var close_btn_top := Button.new()
	close_btn_top.text = "✕"
	close_btn_top.custom_minimum_size = Vector2(32, 32)
	close_btn_top.pressed.connect(func() -> void: visible = false; closed.emit())
	header_row.add_child(close_btn_top)

	vbox.add_child(_rule())

	# ── TEXT SPEED ────────────────────────────────────────────────────────────
	vbox.add_child(_row_label("TEXT SPEED"))
	vbox.add_child(_button_row(
		["SLOW", "NORMAL", "FAST"],
		Settings.text_speed.to_upper(),
		func(v: String) -> void: Settings.text_speed = v.to_lower()
	))

	vbox.add_child(_rule())

	# ── FONT SIZE ─────────────────────────────────────────────────────────────
	vbox.add_child(_font_size_section())

	vbox.add_child(_rule())

	# ── SCREEN SIZE ───────────────────────────────────────────────────────────
	vbox.add_child(_screen_size_section())

	vbox.add_child(_rule())

	# ── AUDIO ─────────────────────────────────────────────────────────────────
	vbox.add_child(_slider_row("MUSIC VOLUME", Settings.bgm_vol,
		func(v: float) -> void:
			Settings.bgm_vol = v
			AudioMgr.set_bus_volume("BGM", v)
	))
	vbox.add_child(_slider_row("SFX VOLUME", Settings.sfx_vol,
		func(v: float) -> void:
			Settings.sfx_vol = v
			AudioMgr.set_bus_volume("SFX", v)
	))
	vbox.add_child(_slider_row("VOICE VOLUME", Settings.voice_vol,
		func(v: float) -> void:
			Settings.voice_vol = v
			AudioMgr.set_bus_volume("Voice", v)
	))
	vbox.add_child(_slider_row("CONTROLLER RUMBLE", Settings.haptics,
		func(v: float) -> void:
			Settings.haptics = v
			# Sample pulse so the strength is felt while dragging.
			var bank := get_node_or_null("/root/SFXBank")
			if bank != null and bank.has_method("rumble"):
				bank.call("rumble", 0.3, 0.2, 0.12)
	))
	# THE TRIP · the music-synced psychedelic layer (TripSync autoload).
	# 0 = off. Lines and backgrounds only; dialogue text is never touched.
	vbox.add_child(_slider_row("PSYCHEDELIA", Settings.trip_amount,
		func(v: float) -> void:
			Settings.trip_amount = v
	))
	# The mix (draft 3): find the balance on the Deck. FLOW is the one
	# dial that moves pixels — 0 for a perfectly still image.
	vbox.add_child(_slider_row("  · FLOW (the liquid · 0 = still)", Settings.trip_flow,
		func(v: float) -> void:
			Settings.trip_flow = v
	))
	vbox.add_child(_slider_row("  · LINES", Settings.trip_lines,
		func(v: float) -> void:
			Settings.trip_lines = v
	))
	vbox.add_child(_slider_row("  · COLOUR", Settings.trip_colour,
		func(v: float) -> void:
			Settings.trip_colour = v
	))
	vbox.add_child(_slider_row("  · BEAT", Settings.trip_beat,
		func(v: float) -> void:
			Settings.trip_beat = v
	))
	# TRAILS · the feedback buffer (2026-09-11). The light the layer
	# lays down is re-sampled a hair larger each frame and screened
	# back in, so highlights and the aura leave a slow bloom behind
	# them — the Minter light-synth feedback. It trails LIGHT ONLY;
	# the picture itself never moves. 0 = no trail.
	vbox.add_child(_slider_row("  · TRAILS (the feedback)", Settings.trip_trails,
		func(v: float) -> void:
			Settings.trip_trails = v
	))

	vbox.add_child(_rule())

	# ── MISC ──────────────────────────────────────────────────────────────────
	# ("SKIP UNREAD TEXT" removed 2026-07 — no gameplay code ever read
	# Settings.skip_unread; the Settings var stays for save compat.)
	# (2026-11-10) one pause, said plainly: the page turns this long after a
	# line has finished appearing (GameEngine._auto_hold). OFF with AUTO-PLAY
	# on is a reading pace that follows the line's length.
	vbox.add_child(_row_label("AUTO ADVANCE  ·  the pause after each line (off: a reading pace)"))
	var aa_options := ["OFF", "1 SEC", "3 SEC", "5 SEC"]
	var aa_values  := [0, 1000, 3000, 5000]
	var aa_current := "OFF"
	for i in aa_values.size():
		if aa_values[i] == Settings.auto_advance_ms:
			aa_current = aa_options[i]
	vbox.add_child(_button_row(aa_options, aa_current,
		func(v: String) -> void:
			var idx := aa_options.find(v)
			Settings.auto_advance_ms = aa_values[idx] if idx >= 0 else 0
	))

	vbox.add_child(_row_label("AUTO-PLAY  ·  reads each chapter through and picks the choices"))
	vbox.add_child(_button_row(["OFF", "ON"], "ON" if Settings.auto_play else "OFF",
		func(v: String) -> void: Settings.auto_play = v == "ON"
	))

	# (2026-12-17) the pauses between spoken lines are an edit; this scales it
	vbox.add_child(_row_label("AUTO PACE  ·  the pauses between spoken lines in auto-play"))
	var ap_options := ["TIGHT", "AS EDITED", "ROOMY"]
	var ap_values  := ["tight", "edited", "roomy"]
	var ap_current := "AS EDITED"
	for i in ap_values.size():
		if ap_values[i] == Settings.auto_pace:
			ap_current = ap_options[i]
	vbox.add_child(_button_row(ap_options, ap_current,
		func(v: String) -> void:
			var idx := ap_options.find(v)
			Settings.auto_pace = ap_values[idx] if idx >= 0 else "edited"
	))

	vbox.add_child(_row_label("SPOT EFFECTS  ·  the bell, the knock, the phone — sounds the text names"))
	vbox.add_child(_button_row(["OFF", "ON"], "ON" if Settings.spot_sfx else "OFF",
		func(v: String) -> void: Settings.spot_sfx = v == "ON"
	))

	vbox.add_child(_row_label("TOP BAR  ·  auto: shows on an update or at the top edge"))
	vbox.add_child(_button_row(["AUTO", "ALWAYS"], Settings.hud_bar.to_upper(),
		func(v: String) -> void: Settings.hud_bar = v.to_lower()
	))

	# Bottom padding
	var bot_pad := Control.new()
	bot_pad.custom_minimum_size.y = 24
	vbox.add_child(bot_pad)


func _screen_size_section() -> VBoxContainer:
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 8)
	col.add_child(_row_label("SCREEN SIZE"))

	# (2026-11-09) A pick applies AT ONCE, like every other row on this page.
	# It waited for a separate APPLY press: choosing ULTRAWIDE and closing
	# the page changed nothing — one more way "the setting isn't taking".
	var btn_row := _button_row(
		["720p", "900p", "1080p", "1440p", "ULTRAWIDE", "FULLSCREEN"],
		Settings.window_mode.to_upper(),
		func(v: String) -> void: Settings.window_mode = v.to_lower()
	)
	col.add_child(btn_row)

	# WHAT THE SCREEN IS DOING, in words (2026-11-09, the user, three times:
	# "Ultrawide setting isn't taking"): the window's real size and mode, the
	# screen's, and whether the story fills the width — and if not, why.
	var now_lbl := Label.new()
	now_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	if ResourceLoader.exists(SkinDB.F_LITERATA):
		now_lbl.add_theme_font_override("font", load(SkinDB.F_LITERATA) as Font)
	now_lbl.add_theme_font_size_override("font_size", 14)
	now_lbl.add_theme_color_override("font_color", C_TXT)
	col.add_child(now_lbl)
	var sm: Node = get_node_or_null("/root/ScreenMgr")
	if sm != null and sm.has_method("describe"):
		var tell: Callable = func() -> void:
			if is_instance_valid(now_lbl):
				now_lbl.text = String(sm.call("describe")) + "\n" + String(sm.call("build_stamp"))
		tell.call()
		sm.connect("layout_changed", tell)
		now_lbl.tree_exiting.connect(func() -> void:
			if sm.is_connected("layout_changed", tell):
				sm.disconnect("layout_changed", tell))
		# a mode change that the desktop grants late (fullscreen) moves no
		# signal this page hears: re-read twice a second while it is up
		var tick := Timer.new()
		tick.wait_time = 0.5
		tick.autostart = true
		tick.timeout.connect(tell)
		now_lbl.add_child(tick)

	var hint := Label.new()
	hint.text = "720p = 1280×720  ·  900p = 1600×900  ·  1080p = 1920×1080  ·  1440p = 2560×1440  ·  ULTRAWIDE = 3440×1440  ·  FULLSCREEN = the screen's own size"
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	if not Settings.window_sizes_available():
		hint.text = "Playing inside the Godot editor's Game tab: window sizes and fullscreen can't change here (the layout still follows the tab). Turn off \"Embed Game on Next Play\" in the Game tab, or run tools/play.sh."
	if ResourceLoader.exists(SkinDB.F_LITERATA_I):
		hint.add_theme_font_override("font", load(SkinDB.F_LITERATA_I) as Font)
	hint.add_theme_font_size_override("font_size", 14)
	hint.add_theme_color_override("font_color", C_DIM)
	col.add_child(hint)

	var action_row := HBoxContainer.new()
	action_row.add_theme_constant_override("separation", 8)

	var reset_btn := Button.new()
	reset_btn.text = "RESET TO 720p"
	reset_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	reset_btn.custom_minimum_size.y = 32
	_style_toggle_btn(reset_btn, false)
	reset_btn.pressed.connect(func() -> void:
		Settings.window_mode = "720p"
		_rebuild()
	)
	action_row.add_child(reset_btn)
	col.add_child(action_row)

	# 3D DETAIL: the sets' render scale (native = every pixel of the screen)
	col.add_child(_row_label("3D DETAIL"))
	col.add_child(_button_row(
		["NATIVE", "BALANCED", "FAST"],
		Settings.detail_3d.to_upper(),
		func(v: String) -> void: Settings.detail_3d = v.to_lower()
	))

	return col


func _font_size_section() -> VBoxContainer:
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 6)

	# Label + live % display
	var hdr := HBoxContainer.new()
	var lbl := _row_label("FONT SIZE")
	lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(lbl)
	var pct_lbl := Label.new()
	pct_lbl.text = "%d%%" % int(Settings.txt_scale * 100.0)
	if ResourceLoader.exists(SkinDB.F_LITERATA):
		pct_lbl.add_theme_font_override("font", load(SkinDB.F_LITERATA) as Font)
	pct_lbl.add_theme_font_size_override("font_size", 14)
	pct_lbl.add_theme_color_override("font_color", C_TXT)
	pct_lbl.custom_minimum_size.x = 52
	hdr.add_child(pct_lbl)
	col.add_child(hdr)

	# Slider — 50 % … 300 %
	var slider := HSlider.new()
	slider.min_value = 0.5
	slider.max_value = 3.0
	slider.step      = 0.05
	slider.value     = Settings.txt_scale
	slider.custom_minimum_size.y = 24
	slider.value_changed.connect(func(v: float) -> void:
		pct_lbl.text = "%d%%" % int(v * 100.0)
		Settings.txt_scale = v
	)
	col.add_child(slider)

	# Tick labels below slider
	var ticks := HBoxContainer.new()
	for pct: int in [50, 100, 150, 200, 250, 300]:
		var t := Label.new()
		t.text = "%d%%" % pct
		if ResourceLoader.exists(SkinDB.F_LITERATA):
			t.add_theme_font_override("font", load(SkinDB.F_LITERATA) as Font)
		t.add_theme_font_size_override("font_size", 13)
		t.add_theme_color_override("font_color", C_DIM)
		t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		ticks.add_child(t)
	col.add_child(ticks)

	# Reset to 100% shortcut
	var reset_btn := Button.new()
	reset_btn.text = "RESET TO 100%"
	reset_btn.custom_minimum_size.y = 28
	reset_btn.pressed.connect(func() -> void:
		slider.value = 1.0
		pct_lbl.text = "100%"
		Settings.txt_scale = 1.0
	)
	col.add_child(reset_btn)

	return col


func _heading(text: String) -> Label:
	var lbl := Label.new()
	lbl.text = text
	if ResourceLoader.exists(SkinDB.F_CINZEL):
		lbl.add_theme_font_override("font", load(SkinDB.F_CINZEL) as Font)
	lbl.add_theme_font_size_override("font_size", 14)
	lbl.add_theme_color_override("font_color", C_GOLD)
	return lbl


func _rule() -> ColorRect:
	var r := ColorRect.new()
	r.color = C_BORDER
	r.custom_minimum_size.y = 1
	return r


func _row_label(text: String) -> Label:
	var lbl := Label.new()
	lbl.text = text
	if ResourceLoader.exists(SkinDB.F_CINZEL):
		lbl.add_theme_font_override("font", load(SkinDB.F_CINZEL) as Font)
	lbl.add_theme_font_size_override("font_size", 13)
	lbl.add_theme_color_override("font_color", Color(C_GOLD.r, C_GOLD.g, C_GOLD.b, 0.7))
	return lbl


func _button_row(options: Array, current: String, on_pick: Callable) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	for opt: String in options:
		var btn := Button.new()
		btn.text = opt
		btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		btn.custom_minimum_size.y = 32
		var is_active: bool = (opt.to_upper() == current.to_upper())
		_style_toggle_btn(btn, is_active)
		var v: String = opt
		var r: HBoxContainer = row
		var cb: Callable = on_pick
		btn.pressed.connect(func() -> void:
			cb.call(v)
			for child in r.get_children():
				if child is Button:
					_style_toggle_btn(child as Button,
						(child as Button).text.to_upper() == v.to_upper())
		)
		row.add_child(btn)
	return row


func _style_toggle_btn(btn: Button, active: bool) -> void:
	var st := StyleBoxFlat.new()
	st.bg_color     = Color(C_GOLD.r, C_GOLD.g, C_GOLD.b, 0.15) if active else Color(0, 0, 0, 0.3)
	st.border_color = Color(C_GOLD.r, C_GOLD.g, C_GOLD.b, 0.6)  if active else C_BORDER
	st.set_border_width_all(1)
	st.content_margin_top    = 6.0
	st.content_margin_bottom = 6.0
	st.content_margin_left   = 8.0
	st.content_margin_right  = 8.0
	btn.add_theme_stylebox_override("normal",  st)
	btn.add_theme_stylebox_override("hover",   st)
	btn.add_theme_stylebox_override("pressed", st)
	btn.add_theme_stylebox_override("focus",   st)
	btn.add_theme_color_override("font_color",         C_GOLD if active else C_DIM)
	btn.add_theme_color_override("font_hover_color",   C_GOLD)
	btn.add_theme_color_override("font_focus_color",   C_GOLD)
	btn.add_theme_color_override("font_pressed_color", C_GOLD)
	# (pass 89) option buttons in the reading face, a size the Deck can read
	btn.add_theme_font_size_override("font_size", 15)
	if ResourceLoader.exists(SkinDB.F_LITERATA):
		btn.add_theme_font_override("font", load(SkinDB.F_LITERATA) as Font)


func _slider_row(label: String, init_val: float, on_change: Callable) -> VBoxContainer:
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 4)
	var header := HBoxContainer.new()
	var lbl := _row_label(label)
	lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(lbl)
	var val_lbl := Label.new()
	val_lbl.text = "%d%%" % int(init_val * 100)
	if ResourceLoader.exists(SkinDB.F_LITERATA):
		val_lbl.add_theme_font_override("font", load(SkinDB.F_LITERATA) as Font)
	val_lbl.add_theme_font_size_override("font_size", 14)
	val_lbl.add_theme_color_override("font_color", C_TXT)
	header.add_child(val_lbl)
	col.add_child(header)
	var slider := HSlider.new()
	slider.min_value = 0.0
	slider.max_value = 1.0
	slider.step      = 0.01
	slider.value     = init_val
	slider.custom_minimum_size.y = 20
	slider.value_changed.connect(func(v: float) -> void:
		val_lbl.text = "%d%%" % int(v * 100)
		on_change.call(v)
	)
	col.add_child(slider)
	return col
