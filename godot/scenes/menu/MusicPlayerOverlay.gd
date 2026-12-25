extends Control
## Music player overlay — full catalog list, heard/unheard, play controls.
## Works from main menu and in-game HUD menu.
##
## Skinnable: SKINS holds N palette+font definitions. Each skin has an
## `unlock` clause (key/heard/none). The active skin is read from
## Settings.music_skin at open(); a `[SKIN ▾]` dropdown in the header
## lets the user switch among unlocked skins.
##
## THE LINER NOTES (draft 1 · 2026-12-19). The user: "we can probably
## expand the music player, show the track info, the artist, original
## title as well. drop some lore and visual art to go with each one."
## The card is two columns now: the light synth (MusicVisualizer, FULL
## puts it on the whole screen), a sleeve, and the notes on the left —
## the game's title, the recording's ORIGINAL title and artist, its
## licence status, the scene note it was placed by, one line of the
## text from a scene it plays in, and where it plays — and the track
## list on the right, each row with its artist. Hover or focus a row to
## read its notes; the playing track's come back when you leave the
## list. The notes are generated (tools/music_liner_notes.py →
## resources/music/liner_notes.json); the sleeve is the first picture of
## the notes' `art` list that is on this machine, or one drawn here.

signal closed

# When TRUE, every catalog track + every skin is visible regardless of
# unlock state — useful for studio testing. In ship mode this is FALSE.
# For the time being ALL TRACKS are open — the player asked for the
# whole bank in the player while the jukebox mode beds in.
const UNLOCK_ALL_TRACKS := true
const UNLOCK_ALL_SKINS  := false

# ── Skin definitions ─────────────────────────────────────────────────
# Each skin is a palette + font swap for the music overlay. The first
# entry is the default and is always unlocked. `unlock` is one of:
#   {}                                — always unlocked
#   {type: "key",   key: "..."}        — SaveSystem.is_unlocked(key)
#   {type: "heard", src: "..."}        — AudioMgr.is_heard(src)
const SKINS := [
	{
		"id": "diner_booth",
		"name": "Diner Booth",
		"unlock": {},
		"bg":     Color(0.024, 0.020, 0.014, 0.97),
		"border": Color(0.70, 0.55, 0.24, 0.35),
		"accent": Color(0.78, 0.66, 0.29),
		"txt":    Color(0.83, 0.79, 0.69),
		"dim":    Color(0.45, 0.43, 0.36, 0.6),
		"title_font": "res://resources/fonts/Cinzel-Regular.ttf",
		"title_size": 13,
		"label_font": "res://resources/fonts/Cinzel-Regular.ttf",
		"label_size": 9,
		"track_font": "res://resources/fonts/IMFellEnglish-Regular.ttf",
		"track_size": 13,
	},
	{
		"id": "cathedral",
		"name": "Cathedral of Rust",
		"unlock": {"type": "key", "key": "milestone:gauntlet_win"},
		"bg":     Color(0.043, 0.027, 0.020, 0.97),
		"border": Color(0.62, 0.38, 0.22, 0.40),
		"accent": Color(0.85, 0.45, 0.22),
		"txt":    Color(0.82, 0.72, 0.60),
		"dim":    Color(0.45, 0.36, 0.27, 0.6),
		"title_font": "res://resources/fonts/Cinzel-Regular.ttf",
		"title_size": 13,
		"label_font": "res://resources/fonts/SpaceMono-Regular.ttf",
		"label_size": 9,
		"track_font": "res://resources/fonts/IMFellEnglish-Regular.ttf",
		"track_size": 13,
	},
	{
		"id": "tape_reel",
		"name": "Tape Reel",
		"unlock": {"type": "heard", "src": "assets/audio/bgm/vol5_elicia_theme_solo.wav"},
		"bg":     Color(0.087, 0.067, 0.043, 0.97),
		"border": Color(0.65, 0.52, 0.31, 0.40),
		"accent": Color(0.92, 0.83, 0.55),
		"txt":    Color(0.92, 0.87, 0.74),
		"dim":    Color(0.62, 0.55, 0.38, 0.6),
		"title_font": "res://resources/fonts/SpecialElite-Regular.ttf",
		"title_size": 13,
		"label_font": "res://resources/fonts/SpecialElite-Regular.ttf",
		"label_size": 9,
		"track_font": "res://resources/fonts/SpecialElite-Regular.ttf",
		"track_size": 13,
	},
	{
		"id": "riverboat",
		"name": "Riverboat",
		"unlock": {"type": "heard", "src": "assets/audio/bgm/vol5_riverboat_drone.ogg"},
		"bg":     Color(0.012, 0.043, 0.027, 0.97),
		"border": Color(0.40, 0.62, 0.30, 0.40),
		"accent": Color(0.85, 0.71, 0.27),
		"txt":    Color(0.78, 0.85, 0.71),
		"dim":    Color(0.40, 0.45, 0.36, 0.6),
		"title_font": "res://resources/fonts/Cinzel-Regular.ttf",
		"title_size": 13,
		"label_font": "res://resources/fonts/Cinzel-Regular.ttf",
		"label_size": 9,
		"track_font": "res://resources/fonts/IMFellEnglish-Regular.ttf",
		"track_size": 13,
	},
	{
		"id": "twenty_four_hour_diner",
		"name": "24-Hour Diner",
		"unlock": {"type": "key", "key": "milestone:gauntlet_loss"},
		"bg":     Color(0.020, 0.020, 0.024, 0.97),
		"border": Color(0.92, 0.38, 0.55, 0.45),
		"accent": Color(0.20, 0.95, 0.85),
		"txt":    Color(0.85, 0.88, 0.92),
		"dim":    Color(0.45, 0.48, 0.52, 0.6),
		"title_font": "res://resources/fonts/BebasNeue-Regular.ttf",
		"title_size": 14,
		"label_font": "res://resources/fonts/BebasNeue-Regular.ttf",
		"label_size": 10,
		"track_font": "res://resources/fonts/CourierPrime-Regular.ttf",
		"track_size": 13,
	},
	{
		"id": "full_moon",
		"name": "Full Moon",
		"unlock": {"type": "key", "key": "milestone:candles_lit"},
		"bg":     Color(0.027, 0.024, 0.043, 0.97),
		"border": Color(0.62, 0.55, 0.85, 0.40),
		"accent": Color(0.85, 0.82, 0.92),
		"txt":    Color(0.85, 0.82, 0.92),
		"dim":    Color(0.50, 0.48, 0.60, 0.6),
		"title_font": "res://resources/fonts/Cinzel-Regular.ttf",
		"title_size": 13,
		"label_font": "res://resources/fonts/Cinzel-Regular.ttf",
		"label_size": 9,
		"track_font": "res://resources/fonts/IMFellEnglish-Regular.ttf",
		"track_size": 13,
	},
]

var _skin:          Dictionary = {}
var _track_buttons: Dictionary = {}
var _now_lbl:       Label  = null
var _play_btn:      Button = null
var _juke_btn:      Button = null
var _skin_menu_btn: MenuButton = null
var _viz_menu_btn:  MenuButton = null
var _viz_host:      Control = null
var _viz:           Control = null
var _catalog:       Array  = []
var _built:         bool   = false

# the liner notes
const NOTES_PATH := "res://resources/music/liner_notes.json"
const SLEEVE_PX := 168
const PLAYS_SHOWN := 5
var _notes:         Dictionary = {}
var _notes_loaded:  bool = false
var _preview_src:   String = ""
var _art_cache:     Dictionary = {}     # res path → Texture2D (or null when missing)
var _kicker_lbl:    Label = null
var _title_lbl:     Label = null
var _credit_lbl:    Label = null
var _status_lbl:    Label = null
var _lore_lbl:      Label = null
var _quote_lbl:     Label = null
var _plays_lbl:     Label = null
var _time_lbl:      Label = null
var _progress:      ColorRect = null
var _progress_fill: ColorRect = null
var _sleeve_tex:    TextureRect = null
# (2026-12-21, the user: "images also cut off in the music player for the
# album art" / "have an option to view the whole image") the sleeve shows the
# whole picture, and a click (or ui_accept on the focused sleeve) opens it
# full-size over the card; Escape or another click closes it
var _art_view:      Control = null
var _sleeve_draw:   SleeveArt = null
var _full_btn:      Button = null
var _full_layer:    Control = null
var _full_title:    Label = null
var _left_col:      VBoxContainer = null


## The sleeve drawn here when no picture of the track is on the machine:
## a rose of light in the track's own hue, its title's first letter.
class SleeveArt extends Control:
	var hue: float = 0.5
	var sat: float = 0.85
	var spread: float = 1.0       # 1 = the rings walk the wheel; small = one mood
	var title: String = ""
	var font: Font = null
	var ink: Color = Color(0.9, 0.9, 0.9)

	func _draw() -> void:
		var s: Vector2 = size
		draw_rect(Rect2(Vector2.ZERO, s), Color.from_hsv(hue, minf(0.55, sat), 0.08))
		var c: Vector2 = s * 0.5
		for ring in range(5):
			var k: float = 3.0 + float(ring)
			var r0: float = minf(s.x, s.y) * (0.44 - float(ring) * 0.07)
			var pts := PackedVector2Array()
			for i in range(181):
				var th: float = TAU * float(i) / 180.0
				var r: float = r0 * (0.55 + 0.45 * cos(k * th))
				pts.append(c + Vector2(cos(th), sin(th)) * r)
			var rh: float = hue + (float(ring) * 0.13 if spread > 0.5 else spread * sin(float(ring) * 1.3))
			draw_polyline(pts, Color.from_hsv(fposmod(rh, 1.0), sat, 0.55 + 0.4 * minf(spread, 1.0), 0.75), 1.5, true)
		if font != null and title != "":
			var letter: String = title.substr(0, 1).to_upper()
			var fs: int = int(minf(s.x, s.y) * 0.34)
			var w: float = font.get_string_size(letter, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
			draw_string(font, Vector2(c.x - w * 0.5, c.y + float(fs) * 0.36), letter,
				HORIZONTAL_ALIGNMENT_LEFT, -1, fs, ink)


const TITLE_PATCH := preload("res://scripts/vn/TitlePatch.gd")
const _VizScene  := preload("res://scenes/menu/MusicVisualizer.gd")
const _SynthScene := preload("res://scenes/menu/DinerPulseSynth.gd")

# Visualizer-host modes — most are passive viz routed through
# MusicVisualizer, but "diner_pulse_synth" is interactive and gets
# its own Control class. It's listed alongside the others so the
# [VIZ ▾] dropdown shows it; the resolver routes it specially.
const _SYNTH_ID := "diner_pulse_synth"
# (2026-12-21, the user: "music player is nice. needs a random that changes
# every song.") Settings.music_viz = "random": a new (unlocked, passive)
# visualizer each time the track changes
const _RANDOM_ID := "random"
const _RANDOM_MENU_ID := 9001
const _SYNTH_ENTRY := {
	"id": _SYNTH_ID,
	"name": "Diner Pulse Synth",
	"unlock": {"type": "heard_count", "min": 3},
}


## (2026-11-10, the user: "making choices in the menu still breaks the
## game.") Opened from the pause menu, this panel (and the options, the same way) was drawn UNDER it (the
## pause menu sits 19 layers higher) while, being later in the tree, it took
## every click: SETTINGS looked like it did nothing, the pause menu's buttons
## went dead, and Escape closed the pause menu, un-paused the story and left
## this panel (and the options, the same way) sitting over it. So: it rises over whatever is up when it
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
		if _art_view != null and is_instance_valid(_art_view) and _art_view.visible:
			_art_view.visible = false
			return
		if _full_layer != null and _full_layer.visible:
			_set_full(false)
			return
		visible = false
		closed.emit()


func open() -> void:
	_rise_over_siblings()
	# Always rebuild — cheap and avoids stale-cache bugs after
	# unlock changes or hot-reload of the catalog.
	for ch in get_children():
		ch.queue_free()
	_track_buttons.clear()
	_built = false
	_full_layer = null
	_art_view = null
	_viz = null          # the old one is queued for free with the old card
	_preview_src = ""
	_skin = _resolve_active_skin()
	_build()
	_built = true
	_refresh()
	visible = true


# ── Skin resolution ──────────────────────────────────────────────────
# Pick the skin the user selected via Settings.music_skin, if it's
# unlocked. Otherwise fall back to the first unlocked skin (default
# diner_booth is always unlocked).
func _resolve_active_skin() -> Dictionary:
	var want: String = Settings.music_skin
	for s: Dictionary in SKINS:
		if s["id"] == want and _skin_unlocked(s):
			return s
	return SKINS[0]


func _skin_unlocked(s: Dictionary) -> bool:
	if UNLOCK_ALL_SKINS:
		return true
	var u: Dictionary = s.get("unlock", {})
	var t: String = String(u.get("type", ""))
	if t == "":
		return true
	if t == "key":
		return SaveSystem.is_unlocked(String(u.get("key", "")))
	if t == "heard":
		return AudioMgr.is_heard(String(u.get("src", "")))
	return false


func _build() -> void:
	var backdrop := ColorRect.new()
	backdrop.color = Color(0, 0, 0, 0.7)
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(backdrop)

	var card := Panel.new()
	card.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	card.offset_left   = -610
	card.offset_right  = 610
	card.offset_top    = -342
	card.offset_bottom = 342
	var st := StyleBoxFlat.new()
	st.bg_color     = _skin["bg"]
	st.border_color = _skin["border"]
	st.set_border_width_all(1)
	card.add_theme_stylebox_override("panel", st)
	add_child(card)

	var outer := VBoxContainer.new()
	outer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	outer.offset_left   = 24
	outer.offset_right  = -24
	outer.offset_top    = 16
	outer.offset_bottom = -16
	outer.add_theme_constant_override("separation", 10)
	card.add_child(outer)

	# Header row
	var header_row := HBoxContainer.new()
	outer.add_child(header_row)
	var title_lbl := Label.new()
	title_lbl.text = "MUSIC PLAYER · " + String(_skin["name"]).to_upper()
	_apply_font(title_lbl, _skin["title_font"], _skin["title_size"], _skin["accent"])
	title_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header_row.add_child(title_lbl)

	# Skin dropdown — lists unlocked skins, lets the user switch live.
	_skin_menu_btn = MenuButton.new()
	_skin_menu_btn.text = "SKIN ▾"
	_skin_menu_btn.custom_minimum_size = Vector2(80, 32)
	_apply_font_btn(_skin_menu_btn, _skin["label_font"], maxi(12, int(_skin["label_size"])), _skin["accent"])
	_style_menu_btn(_skin_menu_btn)
	_style_popup_menu(_skin_menu_btn.get_popup())
	_populate_skin_menu()
	header_row.add_child(_skin_menu_btn)

	# Visualizer dropdown — same shape as skin, scoped to viz modes.
	_viz_menu_btn = MenuButton.new()
	_viz_menu_btn.text = "VIZ ▾"
	_viz_menu_btn.custom_minimum_size = Vector2(72, 32)
	_apply_font_btn(_viz_menu_btn, _skin["label_font"], maxi(12, int(_skin["label_size"])), _skin["accent"])
	_style_menu_btn(_viz_menu_btn)
	_style_popup_menu(_viz_menu_btn.get_popup())
	_populate_viz_menu()
	header_row.add_child(_viz_menu_btn)

	var close_btn := Button.new()
	close_btn.text = "✕"
	close_btn.custom_minimum_size = Vector2(32, 32)
	close_btn.pressed.connect(func() -> void: visible = false; closed.emit())
	header_row.add_child(close_btn)

	outer.add_child(_rule())

	# Two columns: the light synth, the sleeve and the notes | the list.
	var cols := HBoxContainer.new()
	cols.size_flags_vertical = Control.SIZE_EXPAND_FILL
	cols.add_theme_constant_override("separation", 18)
	outer.add_child(cols)

	_left_col = VBoxContainer.new()
	_left_col.custom_minimum_size.x = 610
	_left_col.add_theme_constant_override("separation", 8)
	cols.add_child(_left_col)

	# The light synth (MusicVisualizer) — Settings.music_viz picks the mode.
	_viz_host = Control.new()
	_viz_host.custom_minimum_size = Vector2(0, 204)
	_viz_host.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_viz_host.clip_contents = true
	_left_col.add_child(_viz_host)
	_mount_viz(_resolve_active_viz_id())
	_full_btn = Button.new()
	_full_btn.text = "FULL"
	_full_btn.tooltip_text = "The light synth on the whole screen (Esc returns)."
	_full_btn.custom_minimum_size = Vector2(56, 26)
	_apply_font_btn(_full_btn, _skin["label_font"], 12, _skin["accent"])
	_style_menu_btn(_full_btn)
	_full_btn.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_full_btn.offset_left = -62
	_full_btn.offset_right = -6
	_full_btn.offset_top = 6
	_full_btn.offset_bottom = 32
	_full_btn.pressed.connect(func() -> void: _set_full(true))
	_viz_host.add_child(_full_btn)

	# The sleeve and the notes beside it.
	var notes_row := HBoxContainer.new()
	notes_row.add_theme_constant_override("separation", 14)
	_left_col.add_child(notes_row)
	var sleeve := Panel.new()
	sleeve.custom_minimum_size = Vector2(SLEEVE_PX, SLEEVE_PX)
	sleeve.clip_contents = true
	var sst := StyleBoxFlat.new()
	sst.bg_color = Color(0, 0, 0, 1)
	sst.border_color = Color(_skin["accent"].r, _skin["accent"].g, _skin["accent"].b, 0.55)
	sst.set_border_width_all(1)
	sleeve.add_theme_stylebox_override("panel", sst)
	notes_row.add_child(sleeve)
	_sleeve_draw = SleeveArt.new()
	_sleeve_draw.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_sleeve_draw.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if ResourceLoader.exists(String(_skin["title_font"])):
		_sleeve_draw.font = load(String(_skin["title_font"])) as Font
	_sleeve_draw.ink = _skin["txt"]
	sleeve.add_child(_sleeve_draw)
	_sleeve_tex = TextureRect.new()
	_sleeve_tex.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_sleeve_tex.offset_left = 1
	_sleeve_tex.offset_top = 1
	_sleeve_tex.offset_right = -1
	_sleeve_tex.offset_bottom = -1
	_sleeve_tex.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_sleeve_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_sleeve_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	sleeve.add_child(_sleeve_tex)
	sleeve.mouse_filter = Control.MOUSE_FILTER_STOP
	sleeve.focus_mode = Control.FOCUS_ALL
	sleeve.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	sleeve.tooltip_text = "the whole picture"
	sleeve.gui_input.connect(func(ev: InputEvent) -> void:
		var click: bool = ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed \
			and (ev as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT
		if click or ev.is_action_pressed("ui_accept"):
			_open_art_view()
			sleeve.accept_event())

	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.add_theme_constant_override("separation", 3)
	notes_row.add_child(info)
	_kicker_lbl = _note_label(_skin["label_font"], 12, _skin["dim"], false)
	info.add_child(_kicker_lbl)
	_title_lbl = _note_label(_skin["track_font"], 22, _skin["accent"], false)
	_title_lbl.clip_text = true
	_title_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	info.add_child(_title_lbl)
	_credit_lbl = _note_label(_skin["track_font"], 15, _skin["txt"], true)
	info.add_child(_credit_lbl)
	_status_lbl = _note_label(_skin["label_font"], 12, Color(_skin["accent"].r, _skin["accent"].g, _skin["accent"].b, 0.75), true)
	info.add_child(_status_lbl)
	_lore_lbl = _note_label(_skin["track_font"], 13, _skin["txt"], true)
	_lore_lbl.max_lines_visible = 4
	info.add_child(_lore_lbl)

	_quote_lbl = _note_label(_skin["track_font"], 14, Color(_skin["txt"].r, _skin["txt"].g, _skin["txt"].b, 0.92), true)
	_quote_lbl.max_lines_visible = 3
	_left_col.add_child(_quote_lbl)
	_plays_lbl = _note_label(_skin["label_font"], 12, _skin["dim"], true)
	_plays_lbl.max_lines_visible = 3
	_left_col.add_child(_plays_lbl)

	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_left_col.add_child(spacer)

	# The playhead: a hairline and the time.
	var prog_row := HBoxContainer.new()
	prog_row.add_theme_constant_override("separation", 10)
	_left_col.add_child(prog_row)
	_progress = ColorRect.new()
	_progress.color = Color(_skin["dim"].r, _skin["dim"].g, _skin["dim"].b, 0.35)
	_progress.custom_minimum_size = Vector2(0, 3)
	_progress.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_progress.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	prog_row.add_child(_progress)
	_progress_fill = ColorRect.new()
	_progress_fill.color = _skin["accent"]
	_progress_fill.position = Vector2.ZERO
	_progress_fill.size = Vector2(0, 3)
	_progress.add_child(_progress_fill)
	_time_lbl = _note_label(_skin["label_font"], 12, _skin["dim"], false)
	_time_lbl.custom_minimum_size.x = 96
	_time_lbl.size_flags_horizontal = Control.SIZE_SHRINK_END
	_time_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	prog_row.add_child(_time_lbl)

	# Now Playing row (kept for the old readers of _now_lbl; it names the track)
	var np_row := HBoxContainer.new()
	np_row.add_theme_constant_override("separation", 6)
	np_row.visible = false
	_left_col.add_child(np_row)
	_now_lbl = Label.new()
	_now_lbl.text = "—"
	np_row.add_child(_now_lbl)

	# Transport controls
	var ctrl_row := HBoxContainer.new()
	ctrl_row.add_theme_constant_override("separation", 8)
	ctrl_row.alignment = BoxContainer.ALIGNMENT_CENTER
	_left_col.add_child(ctrl_row)

	var prev_btn := _ctrl_btn("◀◀")
	prev_btn.pressed.connect(func() -> void: AudioMgr.play_prev(); _refresh())
	ctrl_row.add_child(prev_btn)

	_play_btn = _ctrl_btn("▶")
	_play_btn.custom_minimum_size.x = 60
	_play_btn.pressed.connect(_on_play_pause)
	ctrl_row.add_child(_play_btn)

	var stop_btn := _ctrl_btn("■")
	stop_btn.pressed.connect(func() -> void: AudioMgr.stop_bgm(); _refresh())
	ctrl_row.add_child(stop_btn)

	var next_btn := _ctrl_btn("▶▶")
	next_btn.pressed.connect(func() -> void: AudioMgr.play_next(); _refresh())
	ctrl_row.add_child(next_btn)

	# Who picks the music (AudioMgr.music_mode): a chapter its own tunes and
	# the jukebox the rest; the jukebox everywhere; or no jukebox at all.
	_juke_btn = _ctrl_btn("")
	_juke_btn.custom_minimum_size.x = 170
	_juke_btn.tooltip_text = "CHAPTER MUSIC: a chapter plays its own tunes, the jukebox plays everywhere else.\nJUKEBOX: every track in turn, in the chapters too.\nSCENE MUSIC: no jukebox. Chapters and games play their own."
	_juke_btn.pressed.connect(func() -> void:
		AudioMgr.next_music_mode()
		_refresh()
	)
	ctrl_row.add_child(_juke_btn)

	var rule_v := ColorRect.new()
	rule_v.color = _skin["border"]
	rule_v.custom_minimum_size.x = 1
	cols.add_child(rule_v)

	# Track list
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true      # a pad walking the list keeps its row on screen
	cols.add_child(scroll)

	var track_vbox := VBoxContainer.new()
	track_vbox.add_theme_constant_override("separation", 2)
	track_vbox.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(track_vbox)

	_build_full_layer()
	_load_notes()

	_catalog = SceneDataDB.get_music_catalog()
	print("[MusicPlayer] catalog size: ", _catalog.size(),
		" · UNLOCK_ALL_TRACKS=", UNLOCK_ALL_TRACKS,
		" · skin=", _skin["id"])
	var cur_group := ""
	var _added := 0
	# One heading per group: the Drive beds were appended to the catalog
	# after the slowstick banks, so VOL. 1 came round twice. Group in
	# first-seen order, catalog order inside a group.
	var group_order: Array[String] = []
	var grouped: Dictionary = {}
	for e0: Dictionary in _catalog:
		var g0: String = _group_of(e0)
		if not grouped.has(g0):
			grouped[g0] = []
			group_order.append(g0)
		(grouped[g0] as Array).append(e0)
	var ordered: Array = []
	for g1 in group_order:
		ordered.append_array(grouped[g1] as Array)
	for entry: Dictionary in ordered:
		var unlock: Dictionary = entry.get("unlock", {})
		var unlock_type: String = String(unlock.get("type", ""))
		var src_for_gate: String = String(entry.get("src", ""))
		if not UNLOCK_ALL_TRACKS:
			if unlock_type == "key":
				if not SaveSystem.is_unlocked(String(unlock.get("key", ""))):
					continue
			elif unlock_type == "heard":
				if not AudioMgr.is_heard(src_for_gate):
					continue

		# Group label: entries may carry a `section` string (slowstick
		# banks); otherwise fall back to the volume number.
		var group: String = _group_of(entry)
		if group != cur_group:
			cur_group = group
			var vol_lbl := Label.new()
			vol_lbl.text = "  " + group
			var dimmed_accent: Color = Color(_skin["accent"].r, _skin["accent"].g, _skin["accent"].b, 0.55)
			_apply_font(vol_lbl, _skin["label_font"], maxi(12, int(_skin["label_size"])), dimmed_accent)
			vol_lbl.custom_minimum_size.y = 22
			track_vbox.add_child(vol_lbl)

		var src: String = entry.get("src", "")
		var track_title: String = entry.get("title", src)

		var t_btn := Button.new()
		t_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		t_btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		_style_track_btn(t_btn, false)
		t_btn.custom_minimum_size.y = 36

		var s: String = src
		t_btn.pressed.connect(func() -> void:
			AudioMgr.play_bgm(s)
			_refresh()
		)

		var t_hbox := HBoxContainer.new()
		t_hbox.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		t_hbox.mouse_filter = Control.MOUSE_FILTER_IGNORE
		t_hbox.add_theme_constant_override("separation", 8)

		var dot_lbl := Label.new()
		dot_lbl.text = "●" if AudioMgr.is_heard(src) else "○"
		dot_lbl.add_theme_font_size_override("font_size", 12)
		dot_lbl.add_theme_color_override("font_color",
			Color(_skin["accent"].r, _skin["accent"].g, _skin["accent"].b, 0.8) if AudioMgr.is_heard(src) else _skin["dim"])
		dot_lbl.custom_minimum_size.x = 16
		t_hbox.add_child(dot_lbl)

		var name_lbl := Label.new()
		name_lbl.text = track_title
		_apply_font(name_lbl, _skin["track_font"], _skin["track_size"], _skin["txt"])
		name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		name_lbl.clip_text = true
		name_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		t_hbox.add_child(name_lbl)

		var artist_lbl := Label.new()
		artist_lbl.text = _artist_of(entry)
		_apply_font(artist_lbl, _skin["label_font"], 12, _skin["dim"])
		artist_lbl.custom_minimum_size.x = 150
		artist_lbl.clip_text = true
		artist_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		artist_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		t_hbox.add_child(artist_lbl)

		t_btn.mouse_entered.connect(func() -> void: _preview(s))
		t_btn.focus_entered.connect(func() -> void: _preview(s))
		t_btn.mouse_exited.connect(func() -> void: _unpreview(s))
		t_btn.focus_exited.connect(func() -> void: _unpreview(s))

		t_btn.add_child(t_hbox)
		# a Button does not lay out its children: without anchors the row
		# shrank to its minimum and the clipped title took no width at all
		t_hbox.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		t_hbox.offset_left = 8
		t_hbox.offset_right = -8
		track_vbox.add_child(t_btn)
		_track_buttons[src] = {"btn": t_btn, "dot": dot_lbl, "name": name_lbl}
		_added += 1
	print("[MusicPlayer] added ", _added, " track buttons")

	if not AudioMgr.track_changed.is_connected(_on_track_changed):
		AudioMgr.track_changed.connect(_on_track_changed)


# ── Skin dropdown ────────────────────────────────────────────────────
func _populate_skin_menu() -> void:
	var pop: PopupMenu = _skin_menu_btn.get_popup()
	pop.clear()
	# Two passes — unlocked skins first, then a separator, then each
	# locked skin as a disabled item with an unlock-hint tooltip so
	# the player can see what they're chasing without leaving the
	# overlay.
	for i in SKINS.size():
		var s: Dictionary = SKINS[i]
		if not _skin_unlocked(s):
			continue
		var marker: String = "• " if s["id"] == _skin["id"] else "  "
		pop.add_item(marker + String(s["name"]), i)
	var any_locked: bool = false
	for j in SKINS.size():
		var s2: Dictionary = SKINS[j]
		if _skin_unlocked(s2):
			continue
		if not any_locked:
			pop.add_separator()
			any_locked = true
		var label: String = "  " + String(s2["name"]) + "  (locked)"
		pop.add_item(label, j)
		var locked_idx: int = pop.item_count - 1
		pop.set_item_disabled(locked_idx, true)
		pop.set_item_tooltip(locked_idx, _unlock_hint(s2.get("unlock", {})))
	if not pop.id_pressed.is_connected(_on_skin_picked):
		pop.id_pressed.connect(_on_skin_picked)


# Human-readable hint for an unlock clause. Used for the locked-item
# tooltips in both skin and visualizer dropdowns.
func _unlock_hint(u: Dictionary) -> String:
	var t: String = String(u.get("type", ""))
	if t == "":
		return ""
	if t == "key":
		var k: String = String(u.get("key", ""))
		match k:
			"milestone:gauntlet_win":  return "Win any Tarot Gauntlet scenario."
			"milestone:gauntlet_loss": return "Lose any Tarot Gauntlet scenario."
			"milestone:candles_lit":   return "Light the candles in BLOW OUT THE CANDLES."
			"milestone:bindle_assembled": return "Assemble the BUNDLE in THE LEAP."
			_:
				var pretty: String = k.replace("milestone:", "").replace("_", " ")
				return "Reach the %s milestone." % pretty
	if t == "heard":
		var src: String = String(u.get("src", ""))
		var nice: String = src.get_file().get_basename().replace("vol5_", "").replace("_", " ")
		return "Hear: %s" % nice
	if t == "heard_count":
		return "Hear %d tracks in the music player." % int(u.get("min", 0))
	return "Locked."


func _on_skin_picked(id: int) -> void:
	if id < 0 or id >= SKINS.size():
		return
	var picked: Dictionary = SKINS[id]
	if not _skin_unlocked(picked):
		return
	Settings.music_skin = String(picked["id"])
	open()  # rebuild with the new skin


# ── Visualizer dropdown + resolution ─────────────────────────────────
# The available visualizers and their unlock criteria live on the
# MusicVisualizer class itself, so the dropdown stays in sync with
# whatever modes the visualizer knows how to draw.
func _resolve_active_viz_id() -> String:
	var want: String = Settings.music_viz
	if want == _RANDOM_ID:
		return _random_viz_id()
	# Synth lives outside MusicVisualizer.VIZ — handle it explicitly.
	if want == _SYNTH_ID and _viz_entry_unlocked(_SYNTH_ENTRY):
		return _SYNTH_ID
	for v: Dictionary in _VizScene.VIZ:
		if v["id"] == want and _VizScene.viz_unlocked(v):
			return String(v["id"])
	return String((_VizScene.VIZ[0] as Dictionary)["id"])


func _populate_viz_menu() -> void:
	var pop: PopupMenu = _viz_menu_btn.get_popup()
	pop.clear()
	var active: String = _current_viz_id()
	var rmark: String = "• " if Settings.music_viz == _RANDOM_ID else "  "
	pop.add_item(rmark + "Random  (a new one every song)", _RANDOM_MENU_ID)
	if Settings.music_viz == _RANDOM_ID:
		active = ""                        # the • is on Random, not on today's pick
	for i in _VizScene.VIZ.size():
		var v: Dictionary = _VizScene.VIZ[i]
		if not _VizScene.viz_unlocked(v):
			continue
		var marker: String = "• " if v["id"] == active else "  "
		pop.add_item(marker + String(v["name"]), i)
	# Append the Diner Pulse Synth as an interactive entry below the
	# passive viz options if it's unlocked.
	if _viz_entry_unlocked(_SYNTH_ENTRY):
		var smark: String = "• " if active == _SYNTH_ID else "  "
		pop.add_item(smark + String(_SYNTH_ENTRY["name"]) + "  (toy)", _SYNTH_MENU_ID)
	# Locked section.
	var any_locked: bool = false
	for j in _VizScene.VIZ.size():
		var v2: Dictionary = _VizScene.VIZ[j]
		if _VizScene.viz_unlocked(v2):
			continue
		if not any_locked:
			pop.add_separator()
			any_locked = true
		var label: String = "  " + String(v2["name"]) + "  (locked)"
		pop.add_item(label, j)
		var locked_idx: int = pop.item_count - 1
		pop.set_item_disabled(locked_idx, true)
		pop.set_item_tooltip(locked_idx, _unlock_hint(v2.get("unlock", {})))
	if not _viz_entry_unlocked(_SYNTH_ENTRY):
		if not any_locked:
			pop.add_separator()
			any_locked = true
		var label: String = "  " + String(_SYNTH_ENTRY["name"]) + "  (locked)"
		pop.add_item(label, _SYNTH_MENU_ID)
		var locked_idx: int = pop.item_count - 1
		pop.set_item_disabled(locked_idx, true)
		pop.set_item_tooltip(locked_idx, _unlock_hint(_SYNTH_ENTRY.get("unlock", {})))
	if not pop.id_pressed.is_connected(_on_viz_picked):
		pop.id_pressed.connect(_on_viz_picked)


# Read the currently-mounted Control's mode/id. Synth has no `mode`
# property; we detect it by its instance type.
func _current_viz_id() -> String:
	if _viz == null:
		return _resolve_active_viz_id()
	if _viz.has_method("_make_tone_stream"):
		return _SYNTH_ID
	return String(_viz.mode)


func _on_viz_picked(id: int) -> void:
	# id can index into MusicVisualizer.VIZ OR be _SYNTH_MENU_ID for
	# the DinerPulseSynth entry — the populate fn assigns the synth
	# entry a sentinel id past the regular range.
	var picked_id: String = ""
	if id == _RANDOM_MENU_ID:
		Settings.music_viz = _RANDOM_ID
		_mount_viz(_random_viz_id())
		_populate_viz_menu()
		return
	if id == _SYNTH_MENU_ID:
		if not _viz_entry_unlocked(_SYNTH_ENTRY):
			return
		picked_id = _SYNTH_ID
	else:
		if id < 0 or id >= _VizScene.VIZ.size():
			return
		var picked: Dictionary = _VizScene.VIZ[id]
		if not _VizScene.viz_unlocked(picked):
			return
		picked_id = String(picked["id"])
	Settings.music_viz = picked_id
	_mount_viz(picked_id)
	_populate_viz_menu()  # refresh the • marker


# Mount the appropriate Control in _viz_host based on the chosen id.
# Swaps between the passive MusicVisualizer and the interactive
# DinerPulseSynth toy. Reuses the existing _viz child if it's already
# the right type; otherwise tears down and replaces.
const _SYNTH_MENU_ID := 9000

func _mount_viz(id: String) -> void:
	if _viz_host == null:
		return
	var want_synth: bool = (id == _SYNTH_ID)
	# Distinguish synth from passive viz by a method only the synth
	# has, so we can swap when the wrong type is mounted.
	if _viz != null and is_instance_valid(_viz):
		var is_currently_synth: bool = _viz.has_method("_make_tone_stream")
		if is_currently_synth != want_synth:
			_viz.queue_free()
			_viz = null
	if _viz == null:
		_viz = (_SynthScene.new() if want_synth else _VizScene.new())
		_viz.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_viz_host.add_child(_viz)
	if want_synth:
		_viz.set_colors(_skin["accent"], _skin["dim"], _skin["bg"])
	else:
		_viz.set_colors(_skin["accent"], _skin["dim"], _skin["txt"])
		_viz.set_mode(id)
		_apply_mood(AudioMgr.get_current_track(), true)


## The light synth takes the PLAYING track's mood (never a hovered row's);
## `instant` on a fresh mount, so the card does not open in another mood.
func _apply_mood(src: String, instant: bool = false) -> void:
	if _viz == null or not is_instance_valid(_viz) or not _viz.has_method("set_mood"):
		return
	var mood: Variant = _note_for(src).get("mood", {})
	_viz.call("set_mood", mood if mood is Dictionary else {}, instant)
	# ALBUM IN DEPTH stands up the PLAYING track's cover (draft 4)
	if _viz.has_method("set_art"):
		var cover: Texture2D = null
		var art_v: Variant = _note_for(src).get("art", [])
		if art_v is Array:
			for pv in (art_v as Array):
				cover = _art_texture(String(pv))
				if cover != null:
					break
		_viz.call("set_art", cover)


# Unified unlock check that handles both MusicVisualizer.VIZ entries
# and the local _SYNTH_ENTRY.
func _viz_entry_unlocked(v: Dictionary) -> bool:
	var u: Dictionary = v.get("unlock", {})
	var t: String = String(u.get("type", ""))
	if t == "":
		return true
	if t == "key":
		return SaveSystem.is_unlocked(String(u.get("key", "")))
	if t == "heard":
		return AudioMgr.is_heard(String(u.get("src", "")))
	if t == "heard_count":
		return AudioMgr.get_heard_set().size() >= int(u.get("min", 0))
	return false


func _refresh() -> void:
	var cur: String = AudioMgr.get_current_track()
	var entry := SceneDataDB.get_music_entry(cur)
	_now_lbl.text = entry.get("title", cur) if cur != "" else "—"
	_show_notes(_preview_src if _preview_src != "" else cur, _preview_src != "" and _preview_src != cur)
	_apply_mood(cur)
	_play_btn.text = "II" if AudioMgr.is_playing() else "▶"
	if _juke_btn != null:
		_juke_btn.text = {"chapters": "CHAPTER MUSIC", "all": "JUKEBOX · ALL TRACKS", "scenes": "SCENE MUSIC"}[AudioMgr.music_mode()]
	for src in _track_buttons:
		var d: Dictionary = _track_buttons[src]
		var is_current: bool = (src == cur)
		_style_track_btn(d["btn"] as Button, is_current)
		(d["dot"] as Label).text = "●" if AudioMgr.is_heard(src) else "○"
		(d["dot"] as Label).add_theme_color_override("font_color",
			_skin["accent"] if is_current else (Color(_skin["accent"].r, _skin["accent"].g, _skin["accent"].b, 0.6) if AudioMgr.is_heard(src) else _skin["dim"]))
		(d["name"] as Label).add_theme_color_override("font_color",
			_skin["accent"] if is_current else _skin["txt"])


# ── The liner notes ──────────────────────────────────────────────────
func _load_notes() -> void:
	if _notes_loaded:
		return
	_notes_loaded = true
	if not FileAccess.file_exists(NOTES_PATH):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(NOTES_PATH))
	if parsed is Dictionary:
		var tracks: Variant = (parsed as Dictionary).get("tracks", {})
		if tracks is Dictionary:
			_notes = tracks


func _note_for(src: String) -> Dictionary:
	var entry := SceneDataDB.get_music_entry(src)
	var id: String = String(entry.get("id", ""))
	var n: Variant = _notes.get(id, {})
	return n if n is Dictionary else {}


func _artist_of(entry: Dictionary) -> String:
	var n: Variant = _notes.get(String(entry.get("id", "")), {})
	if n is Dictionary and String((n as Dictionary).get("artist", "")) != "":
		return String((n as Dictionary)["artist"])
	var comp: String = String(entry.get("composer", ""))
	return "" if comp == "—" else comp


func _group_of(entry: Dictionary) -> String:
	var group: String = String(entry.get("section", ""))
	if group == "":
		var vol: int = int(entry.get("vol", 0))
		group = "MENU" if vol == 0 else "VOL. %d" % vol
	return group


func _note_label(font_path: String, fsize: int, col: Color, wrap: bool) -> Label:
	var l := Label.new()
	_apply_font(l, font_path, fsize, col)
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


func _preview(src: String) -> void:
	if _preview_src == src:
		return
	_preview_src = src
	_refresh_notes_only()


func _unpreview(src: String) -> void:
	if _preview_src != src:
		return
	_preview_src = ""
	_refresh_notes_only()


func _refresh_notes_only() -> void:
	var cur: String = AudioMgr.get_current_track()
	_show_notes(_preview_src if _preview_src != "" else cur, _preview_src != "" and _preview_src != cur)


func _show_notes(src: String, is_preview: bool) -> void:
	if _title_lbl == null:
		return
	var entry := SceneDataDB.get_music_entry(src)
	var n: Dictionary = _note_for(src)
	if src == "" or entry.is_empty():
		_kicker_lbl.text = "NOTHING PLAYING"
		_title_lbl.text = "—"
		_credit_lbl.text = "Pick a track from the list."
		_status_lbl.text = ""
		_lore_lbl.text = ""
		_quote_lbl.text = ""
		_plays_lbl.text = ""
		_set_sleeve([], 0.6, "", 0.2, 0.05)
		return
	var title: String = String(n.get("title", entry.get("title", src)))
	_kicker_lbl.text = "IN THE LIST" if is_preview else ("NOW PLAYING" if AudioMgr.is_playing() else "LOADED")
	_title_lbl.text = title
	var artist: String = String(n.get("artist", ""))
	var orig: String = String(n.get("original_title", ""))
	var credit: String = ""
	if orig != "" and artist != "":
		credit = "“%s” — %s" % [orig, artist]
	elif artist != "":
		credit = artist
	elif orig != "":
		credit = "“%s”" % orig
	else:
		credit = "Modern Mythology · original score"
	var theme: Array = n.get("theme_of", [])
	if not theme.is_empty():
		var names: PackedStringArray = PackedStringArray()
		for c in theme:
			names.append(String(c).replace("_", " ").capitalize())
		credit += "   ·   theme of " + ", ".join(names)
	_credit_lbl.text = credit
	var status: String = String(n.get("status", ""))
	var lic: String = String(n.get("licence", ""))
	if lic != "" and status.find(lic) == -1:
		status += "  (" + lic + ")"
	_status_lbl.text = status.to_upper()
	_lore_lbl.text = String(n.get("lore", entry.get("desc", "")))
	var q: Variant = n.get("quote", null)
	if q is Dictionary:
		var qd: Dictionary = q
		var who: String = String(qd.get("who", ""))
		var where: String = String(qd.get("scene_title", ""))
		var tail: String = ""
		if who != "":
			tail = "  — " + who.replace("_", " ").capitalize()
			if where != "":
				tail += ", " + where
		elif where != "":
			tail = "  — " + where
		_quote_lbl.text = "“" + String(qd.get("text", "")) + "”" + tail
	else:
		_quote_lbl.text = ""
	var plays: Array = n.get("plays_in", [])
	if plays.is_empty():
		var heard: String = String(n.get("heard_in", ""))
		_plays_lbl.text = ("HEARD IN   " + heard) if heard != "" else ""
	else:
		var seen: PackedStringArray = PackedStringArray()
		var shown: int = 0
		for pv in plays:
			if not (pv is Dictionary):
				continue
			var pd: Dictionary = pv
			var label: String = "Vol %d · %s" % [int(pd.get("vol", 0)), String(pd.get("title", ""))]
			if not seen.has(label):
				if seen.size() >= PLAYS_SHOWN:
					shown += 1
					continue
				seen.append(label)
		var more: int = int(n.get("plays_in_more", 0)) + shown
		_plays_lbl.text = "PLAYS IN   " + "  ·  ".join(seen) + ("  ·  and %d more" % more if more > 0 else "")
	var mood_v: Variant = n.get("mood", {})
	var pal_name: String = String((mood_v as Dictionary).get("palette", "")) if mood_v is Dictionary else ""
	var pal: Dictionary = _VizScene.PALETTES.get(pal_name, {})
	_set_sleeve(n.get("art", []), float(pal.get("hue", n.get("hue", 0.5))), title,
		float(pal.get("sat", 0.85)), float(pal.get("spread", 1.0)))
	if _full_title != null:
		_full_title.text = title + ("   ·   " + credit if credit != "" else "")


func _set_sleeve(art: Array, hue: float, title: String, sat: float = 0.85, spread: float = 1.0) -> void:
	var tex: Texture2D = null
	for pv in art:
		tex = _art_texture(String(pv))
		if tex != null:
			break
	_sleeve_tex.texture = tex
	_sleeve_tex.visible = tex != null
	_sleeve_draw.hue = hue
	_sleeve_draw.sat = sat
	_sleeve_draw.spread = spread
	_sleeve_draw.title = title
	_sleeve_draw.visible = tex == null
	_sleeve_draw.queue_redraw()


## A picture the export carries as its import (ResourceLoader), or — the
## user's freshly pulled hero art, not imported yet — as the file itself.
func _art_texture(path: String) -> Texture2D:
	if path == "":
		return null
	if _art_cache.has(path):
		return _art_cache[path] as Texture2D
	var tex: Texture2D = TITLE_PATCH.texture(path)
	if tex == null and ResourceLoader.exists(path):
		tex = load(path) as Texture2D
	elif tex == null and FileAccess.file_exists(path):
		var img := Image.load_from_file(ProjectSettings.globalize_path(path))
		if img != null and not img.is_empty():
			tex = ImageTexture.create_from_image(img)
	_art_cache[path] = tex
	return tex


func _process(_dt: float) -> void:
	if not visible or _progress == null:
		return
	var pos: float = AudioMgr.get_playback_position()
	var length: float = AudioMgr.get_stream_length()
	var f: float = clampf(pos / length, 0.0, 1.0) if length > 0.5 else 0.0
	_progress_fill.size = Vector2(_progress.size.x * f, _progress.size.y)
	_time_lbl.text = ("%s / %s" % [_clock(pos), _clock(length)]) if length > 0.5 else ""


func _clock(t: float) -> String:
	var secs: int = int(t)
	return "%d:%02d" % [int(floorf(float(secs) / 60.0)), secs % 60]


# ── The light synth on the whole screen ──────────────────────────────
func _build_full_layer() -> void:
	_full_layer = Control.new()
	_full_layer.name = "LightSynthFull"
	_full_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_full_layer.mouse_filter = Control.MOUSE_FILTER_STOP
	_full_layer.focus_mode = Control.FOCUS_ALL
	_full_layer.visible = false
	var black := ColorRect.new()
	black.color = Color(0, 0, 0, 1)
	black.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	black.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_full_layer.add_child(black)
	_full_title = Label.new()
	_apply_font(_full_title, _skin["track_font"], 18, Color(1, 1, 1, 0.8))
	_full_title.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	_full_title.add_theme_constant_override("outline_size", 4)
	_full_title.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_full_title.offset_left = 28
	_full_title.offset_right = -28
	_full_title.offset_top = -56
	_full_title.offset_bottom = -24
	_full_title.z_index = 2
	_full_title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_full_layer.add_child(_full_title)
	_full_layer.gui_input.connect(func(ev: InputEvent) -> void:
		if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed:
			_set_full(false)
	)
	add_child(_full_layer)


func _set_full(on: bool) -> void:
	if _full_layer == null or _viz == null or not is_instance_valid(_viz):
		return
	_full_layer.visible = on
	var host: Control = _full_layer if on else _viz_host
	if _viz.get_parent() != host:
		_viz.reparent(host, false)
	_viz.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if on:
		host.move_child(_viz, 1)    # over the black, under the title
		_full_layer.grab_focus()
	elif _full_btn != null:
		_viz_host.move_child(_full_btn, _viz_host.get_child_count() - 1)
		_full_btn.grab_focus()


func _on_play_pause() -> void:
	if AudioMgr.is_playing():
		AudioMgr.pause_bgm()
	elif AudioMgr.is_paused():
		AudioMgr.resume_bgm()
	elif AudioMgr.get_current_track() != "":
		AudioMgr.play_bgm(AudioMgr.get_current_track())
	_refresh()


func _on_track_changed(_src: String) -> void:
	if Settings.music_viz == _RANDOM_ID and _viz != null and is_instance_valid(_viz) \
			and not _viz.has_method("_make_tone_stream"):
		_mount_viz(_random_viz_id())
	if visible:
		_refresh()


## An unlocked passive visualizer, never the one up now (when there is a
## choice) — "random" moves on with every song.
func _random_viz_id() -> String:
	var now: String = ""
	if _viz != null and is_instance_valid(_viz) and not _viz.has_method("_make_tone_stream"):
		now = String(_viz.mode)
	var pool: Array[String] = []
	for v: Dictionary in _VizScene.VIZ:
		if _VizScene.viz_unlocked(v) and String(v["id"]) != now:
			pool.append(String(v["id"]))
	if pool.is_empty():
		return now if now != "" else String((_VizScene.VIZ[0] as Dictionary)["id"])
	return pool[randi() % pool.size()]


## The sleeve's picture, whole and as large as the card allows, over the card.
func _open_art_view() -> void:
	if _sleeve_tex == null or _sleeve_tex.texture == null:
		return
	if _art_view == null or not is_instance_valid(_art_view):
		_art_view = Control.new()
		_art_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_art_view.mouse_filter = Control.MOUSE_FILTER_STOP
		_art_view.focus_mode = Control.FOCUS_ALL
		_art_view.z_index = 50
		var shade := ColorRect.new()
		shade.color = Color(0, 0, 0, 0.92)
		shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_art_view.add_child(shade)
		var pic := TextureRect.new()
		pic.name = "Pic"
		pic.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		pic.offset_left = 24
		pic.offset_top = 24
		pic.offset_right = -24
		pic.offset_bottom = -48
		pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_art_view.add_child(pic)
		var hint := Label.new()
		hint.text = "click or Esc to close"
		hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
		hint.offset_top = -36
		hint.offset_bottom = -12
		hint.add_theme_color_override("font_color", Color(1, 1, 1, 0.6))
		hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_art_view.add_child(hint)
		_art_view.gui_input.connect(func(ev: InputEvent) -> void:
			var press: bool = ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed
			if press or ev.is_action_pressed("ui_accept"):
				_art_view.visible = false
				_art_view.accept_event())
		add_child(_art_view)
	(_art_view.get_node("Pic") as TextureRect).texture = _sleeve_tex.texture
	_art_view.visible = true
	_art_view.grab_focus()


func _style_track_btn(btn: Button, active: bool) -> void:
	var accent: Color = _skin["accent"]
	var st := StyleBoxFlat.new()
	st.bg_color     = Color(accent.r, accent.g, accent.b, 0.08) if active else Color(0, 0, 0, 0)
	st.border_color = Color(accent.r, accent.g, accent.b, 0.4)  if active else Color(0, 0, 0, 0)
	st.set_border_width_all(1 if active else 0)
	st.content_margin_left   = 8.0
	st.content_margin_right  = 8.0
	st.content_margin_top    = 4.0
	st.content_margin_bottom = 4.0
	btn.add_theme_stylebox_override("normal",  st)
	var hover_st := st.duplicate() as StyleBoxFlat
	hover_st.bg_color     = Color(accent.r, accent.g, accent.b, 0.12)
	hover_st.border_color = Color(accent.r, accent.g, accent.b, 0.5)
	hover_st.set_border_width_all(1)
	btn.add_theme_stylebox_override("hover",  hover_st)
	btn.add_theme_stylebox_override("focus",  hover_st)
	btn.add_theme_stylebox_override("pressed", hover_st)


func _ctrl_btn(text: String) -> Button:
	var btn := Button.new()
	btn.text = text
	btn.custom_minimum_size = Vector2(44, 36)
	return btn


func _rule() -> ColorRect:
	var r := ColorRect.new()
	r.color = _skin["border"]
	r.custom_minimum_size.y = 1
	return r


func _apply_font(node: Label, path: String, size: int, col: Color) -> void:
	if ResourceLoader.exists(path):
		node.add_theme_font_override("font", load(path) as Font)
	node.add_theme_font_size_override("font_size", size)
	node.add_theme_color_override("font_color", col)


func _apply_font_btn(node: Button, path: String, size: int, col: Color) -> void:
	if ResourceLoader.exists(path):
		node.add_theme_font_override("font", load(path) as Font)
	node.add_theme_font_size_override("font_size", size)
	node.add_theme_color_override("font_color", col)


# Match the SKIN / VIZ MenuButton chrome to the player card so the
# dropdowns don't render as bare OS-grey buttons.
func _style_menu_btn(btn: Button) -> void:
	var accent: Color = _skin["accent"]
	var bg: Color = _skin["bg"]
	var st := StyleBoxFlat.new()
	st.bg_color     = Color(bg.r, bg.g, bg.b, 0.4)
	st.border_color = Color(accent.r, accent.g, accent.b, 0.35)
	st.set_border_width_all(1)
	st.set_corner_radius_all(2)
	st.content_margin_left   = 8
	st.content_margin_right  = 8
	st.content_margin_top    = 4
	st.content_margin_bottom = 4
	btn.add_theme_stylebox_override("normal", st)
	var hover_st := st.duplicate() as StyleBoxFlat
	hover_st.bg_color     = Color(accent.r, accent.g, accent.b, 0.12)
	hover_st.border_color = Color(accent.r, accent.g, accent.b, 0.55)
	btn.add_theme_stylebox_override("hover",   hover_st)
	btn.add_theme_stylebox_override("focus",   hover_st)
	btn.add_theme_stylebox_override("pressed", hover_st)
	btn.add_theme_color_override("font_hover_color",  _skin["txt"])
	btn.add_theme_color_override("font_pressed_color", _skin["txt"])


# Style the underlying PopupMenu so opened dropdowns match too.
func _style_popup_menu(pop: PopupMenu) -> void:
	if pop == null:
		return
	var accent: Color = _skin["accent"]
	var bg: Color = _skin["bg"]
	var panel := StyleBoxFlat.new()
	panel.bg_color     = Color(bg.r, bg.g, bg.b, 0.97)
	panel.border_color = Color(accent.r, accent.g, accent.b, 0.45)
	panel.set_border_width_all(1)
	panel.content_margin_left   = 6
	panel.content_margin_right  = 6
	panel.content_margin_top    = 4
	panel.content_margin_bottom = 4
	pop.add_theme_stylebox_override("panel", panel)
	var hover := StyleBoxFlat.new()
	hover.bg_color = Color(accent.r, accent.g, accent.b, 0.18)
	hover.content_margin_left   = 6
	hover.content_margin_right  = 6
	hover.content_margin_top    = 2
	hover.content_margin_bottom = 2
	pop.add_theme_stylebox_override("hover", hover)
	var sep := StyleBoxFlat.new()
	sep.bg_color = Color(accent.r, accent.g, accent.b, 0.25)
	sep.content_margin_top = 1
	sep.content_margin_bottom = 1
	pop.add_theme_stylebox_override("separator", sep)
	pop.add_theme_color_override("font_color",            _skin["txt"])
	pop.add_theme_color_override("font_hover_color",      _skin["accent"])
	pop.add_theme_color_override("font_disabled_color",   _skin["dim"])
	pop.add_theme_color_override("font_separator_color",  _skin["dim"])
	# Match the body font so the dropdown reads consistent with the
	# track list rather than the OS default.
	if ResourceLoader.exists(String(_skin["track_font"])):
		pop.add_theme_font_override("font", load(String(_skin["track_font"])) as Font)
	pop.add_theme_font_size_override("font_size", int(_skin["track_size"]))
