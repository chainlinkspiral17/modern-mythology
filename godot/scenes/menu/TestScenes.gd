extends Control
# TestScenes.gd — draft 1 (2026-12-23)
# ════════════════════════════════════════════════════════════════
# The gallery's TEST SCENES page: one tile per experiment, and the viewer
# a tile opens. An experiment is a row in SCENES: which splat place, which
# effects run on it, who stands in it, or which book scene plays with the
# live faces. Adding a row adds a tile.
#
#   open from GalleryOverlay (_open_test_scenes); emits `closed`
#   viewer keys: left / right = other scenes, V = splats or voxels,
#   space = hold the camera, back = the page. The ms-a-frame reading is
#   for judging a technique on the Deck; F4 hides it with the rest.
#
# Draft 2 targets: a pad-driven lean instead of the timed drift, a second
# picture per place, sound beds under the places.
# ════════════════════════════════════════════════════════════════

signal closed

const Splat := preload("res://scripts/vn/SplatScene.gd")
const Fx := preload("res://scripts/vn/SplatFx.gd")
const LipSync := preload("res://scripts/vn/LipSync.gd")
const CharLayer := preload("res://scenes/game/CharLayer.gd")
const ENGINE := "res://scenes/game/GameEngine.tscn"
const HEROES := "res://assets/3d/characters/heroes/"
const SPLATS := "res://assets/3d/splats/"
const THUMBS := "res://assets/gallery/test_scenes/"
const C_GOLD := Color(0.78, 0.66, 0.29)
const C_TXT := Color(0.83, 0.79, 0.69)
const C_BG := Color(0.024, 0.020, 0.014, 0.98)

## kind: "place" (a splat scene), "book" (a scene of the book, live faces),
## "figure" (one character on a turntable), "splat_video"
const SCENES := [
	{"id": "diner_talk", "kind": "book", "title": "The diner", "how": "Live faces, lip-synced to the recordings",
		"scene": "vol5_ch0_frasier", "from": 1, "talk": true},
	{"id": "diner_full", "kind": "book", "title": "The diner, whole scene", "how": "The chapter as written, with the live faces",
		"scene": "vol5_ch0_frasier", "from": 1, "talk": false},
	{"id": "cathedral_talk", "kind": "book", "title": "The Magician, in the cathedral", "how": "Frasier and the imp: a live face among the servers, chapter I",
		"scene": "vol5_ch1_magician", "from": 6, "cut": [6, 18, 25, 33, 34, 35, 37, 38, 39, 40, 41]},
	{"id": "sam_opening", "kind": "book", "title": "Planned Community, the opening", "how": "Sam awake before dawn: her thoughts, then her answer down the stairs",
		"scene": "vol6_ch0_prelude", "from": 12, "cut": [12, 13, 14, 16, 18, 20, 23, 24, 121, 122, 123, 125, 126]},
	{"id": "scumm_look", "kind": "place", "title": "SCUMM, the Missing Link", "how": "A LOOK in splats: the lens leaves the room for the neon in the window",
		"splat": "missing_link", "fx": {"neon": Vector4(0.325, 0.12, 0.43, 0.33), "window_rain": true}, "scene": "vol8_ch1_seventeenth_year", "length": 34.0,
		"shots": [{"t": 0.0, "where": 0.0}, {"t": 6.0, "ease": 4.5, "pic": Vector2(0.377, 0.225), "where": 0.40, "turn": 1.0, "zoom": 2.0, "aperture": 0.16},
			{"t": 21.0, "ease": 4.0, "pic": Vector2(0.716, 0.507), "where": 0.30, "turn": 0.9, "zoom": 1.7, "aperture": 0.10}, {"t": 29.5, "ease": 4.0, "where": 0.0}],
		"lines": [[1.5, 5.2, 35], [8.5, 20.0, 36], [22.5, 28.5, 37]]},
	{"id": "porvenir_stand", "kind": "place", "title": "Por Puesto, the stand", "how": "One painting, four looks: the camera goes to what the words name",
		"splat": "the_stand", "fx": {"steam": true, "candles": Vector4(0.86, 0.02, 1.0, 0.34)}, "scene": "vol9_ch1_seat_paid", "length": 50.0,
		"shots": [{"t": 0.0, "where": 0.0}, {"t": 9.5, "ease": 5.0, "pic": Vector2(0.49, 0.83), "where": 0.35, "turn": 0.9, "zoom": 1.5, "aperture": 0.08},
			{"t": 19.5, "ease": 5.0, "pic": Vector2(0.60, 0.745), "where": 0.42, "turn": 1.0, "zoom": 2.0, "aperture": 0.14},
			{"t": 31.5, "ease": 5.0, "pic": Vector2(0.60, 0.47), "where": 0.30, "turn": 0.9, "zoom": 1.5, "aperture": 0.10}, {"t": 44.0, "ease": 5.0, "where": 0.0}],
		"lines": [[1.5, 9.0, 7, "We tell it like this", "agreed to anything."], [11.5, 19.0, 11, "and on the curb", "one to eleven"], [21.0, 31.0, 14], [34.0, 43.5, 15]]},
	{"id": "diner_walk", "kind": "walk", "title": "A walk through the diner", "how": "The whole diner in splats: one long shot, counter to booth 6",
		"walk": "diner", "path": [
			[0.0, Vector3(3.2, 1.55, 0.3), Vector3(-3.0, 1.3, 1.2), 62.0], [5.0, Vector3(1.6, 1.45, 0.9), Vector3(-2.5, 1.15, 2.2), 58.0],
			[9.0, Vector3(-0.4, 1.25, 1.2), Vector3(-2.4, 1.0, 2.9), 52.0], [13.0, Vector3(-2.6, 1.40, 0.9), Vector3(-4.5, 1.1, 1.5), 56.0],
			[17.0, Vector3(-4.4, 1.50, -0.9), Vector3(-7.4, 1.0, -3.0), 56.0], [21.5, Vector3(-5.6, 1.45, -2.9), Vector3(-8.0, 0.95, -4.0), 52.0],
			[27.0, Vector3(-6.7, 1.25, -3.6), Vector3(-8.4, 0.85, -3.9), 46.0]]},
	{"id": "esther_splats", "kind": "place", "title": "Esther's street", "how": "One painting as Gaussian splats",
		"splat": "esther_street"},
	{"id": "esther_voxels", "kind": "place", "title": "Esther's street, in blocks", "how": "The same street as voxels, building itself",
		"splat": "esther_street", "look": "voxel", "fx": {"rise": true}},
	{"id": "autumn_room", "kind": "place", "title": "The autumn room", "how": "Splats that move: leaves, curtain, dust in the light",
		"splat": "autumn_room", "fx": {"wind": true, "motes": true}},
	{"id": "cold_water", "kind": "place", "title": "Cold water", "how": "Splats as water, with drifting mist",
		"splat": "cold_water", "fx": {"water": true, "mist": true}},
	{"id": "gas_station_rain", "kind": "place", "title": "Milk and honey, in the rain", "how": "Rain through a splat scene, neon that stutters",
		"splat": "milk_and_honey", "fx": {"rain": true, "flicker": true}},
	{"id": "ghost_town_dusk", "kind": "place", "title": "Ghost town, day into night", "how": "One painting relit: day, dusk, fog, night",
		"splat": "ghost_town", "sway": 0.45, "fx": {"dusk": true}},
	{"id": "steamship_gather", "kind": "place", "title": "The gallery remembers", "how": "A room gathering out of drifting points",
		"splat": "steamship_gallery", "fx": {"gather": true}},
	{"id": "sidewalk_walkin", "kind": "place", "title": "John on the sidewalk", "how": "A 3D figure standing inside a splat street",
		"splat": "brick_wall", "fx": {}, "stand": {"hero": "john_frank_live", "at": Vector3(-0.50, 0.16, -4.2), "turn": 0.35}},
	{"id": "beach_video", "kind": "place", "title": "Blue sand beach", "how": "Splat video: every splat changes colour, frame by frame",
		"splat": "blue_sand", "fx": {"video": "blue_sand"}},
	{"id": "frasier_splats", "kind": "splat_video", "title": "Frasier, in splats", "how": "Splat video: a speaking figure made of 45,000 splats",
		"clip": "frasier_speaks", "voice": "assets/audio/voice/vol5_ch0_frasier/012.mp3"},
]

var _view: Control = null
var _was_auto := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	add_to_group("trip_local")               # the psychedelic layer steps aside: these are here to be judged
	_build_page()


func _build_page() -> void:
	for ch in get_children():
		ch.queue_free()
	_view = null
	var bg := ColorRect.new()
	bg.color = C_BG
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.add_to_group("ui")
	add_child(bg)
	var col := VBoxContainer.new()
	col.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	col.add_to_group("ui")                   # F4 clears the page and the viewer's bar, never the scene
	col.offset_left = 48
	col.offset_right = -48
	col.offset_top = 28
	col.offset_bottom = -24
	col.add_theme_constant_override("separation", 12)
	add_child(col)
	var head := HBoxContainer.new()
	col.add_child(head)
	var title := _label("TEST SCENES", 18, C_GOLD, SkinDB.F_CINZEL)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	var back := Button.new()
	back.text = "Gallery"
	back.custom_minimum_size = Vector2(110, 34)
	back.pressed.connect(_leave)
	head.add_child(back)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	col.add_child(scroll)
	var grid := GridContainer.new()
	grid.columns = 4
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.add_theme_constant_override("h_separation", 14)
	grid.add_theme_constant_override("v_separation", 14)
	scroll.add_child(grid)
	for i in SCENES.size():
		grid.add_child(_tile(i))
	GamepadMgr.focus_first.call_deferred(self)


func _tile(i: int) -> Control:
	var s: Dictionary = SCENES[i]
	var b := Button.new()
	b.custom_minimum_size = Vector2(0, 226)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.clip_contents = true
	for state: String in ["normal", "hover", "focus", "pressed"]:
		var st := StyleBoxFlat.new()
		st.bg_color = Color(0.05, 0.045, 0.035)
		st.border_color = Color(C_GOLD, 0.30 if state == "normal" else 0.95)
		st.set_border_width_all(1 if state == "normal" else 2)
		b.add_theme_stylebox_override(state, st)
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	v.offset_left = 3
	v.offset_right = -3
	v.offset_top = 3
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(v)
	var pic := TextureRect.new()
	pic.custom_minimum_size = Vector2(0, 146)
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	pic.clip_contents = true
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tp := THUMBS + String(s["id"]) + ".jpg"
	if ResourceLoader.exists(tp):
		pic.texture = load(tp)
	v.add_child(pic)
	var words := MarginContainer.new()
	words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for m: String in ["margin_left", "margin_right"]:
		words.add_theme_constant_override(m, 8)
	v.add_child(words)
	var wv := VBoxContainer.new()
	wv.mouse_filter = Control.MOUSE_FILTER_IGNORE
	wv.add_theme_constant_override("separation", 2)
	words.add_child(wv)
	wv.add_child(_label(String(s["title"]), 15, C_GOLD, SkinDB.F_IMFELL_R))
	var how := _label(String(s["how"]), 13, C_TXT, SkinDB.F_IMFELL_R)
	how.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	wv.add_child(how)
	b.pressed.connect(show_scene.bind(i))
	return b


func _label(text: String, size: int, col: Color, font: String) -> Label:
	var l := Label.new()
	l.text = text
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if ResourceLoader.exists(font):
		l.add_theme_font_override("font", load(font) as Font)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	return l


func show_scene(i: int) -> void:
	i = posmod(i, SCENES.size())
	if _view != null and is_instance_valid(_view):
		_view.queue_free()
	var s: Dictionary = SCENES[i]
	if String(s["kind"]) == "book":
		_play_book(s)
		return
	_view = (load("res://scenes/menu/TestSceneView.gd") as GDScript).new()
	_view.set("spec", s)
	add_child(_view)
	_view.connect("done", _build_page)
	_view.connect("step", func(d: int) -> void: show_scene(_next_place(i, d)))


## the viewer's left / right skips the book scenes: they play, they are not looked at
func _next_place(i: int, d: int) -> int:
	var j := posmod(i + d, SCENES.size())
	while String(SCENES[j]["kind"]) == "book":
		j = posmod(j + d, SCENES.size())
	return j


func _play_book(s: Dictionary) -> void:
	CharLayer.live_faces = true
	var eng: Control = (load(ENGINE) as PackedScene).instantiate()
	eng.set("test_run", true)
	eng.set("test_talk_only", bool(s.get("talk", false)))
	eng.set("test_cut", (s.get("cut", []) as Array).duplicate())
	eng.z_index = 30
	add_child(eng)
	_view = eng
	_was_auto = bool(Settings.get("auto_play"))
	Settings.set("auto_play", true)          # the lines run on by themselves, as a film would
	eng.connect("game_ended", func() -> void:
		_end_book()
		_build_page())
	var sc: Dictionary = SceneDataDB.get_scene(String(s["scene"]))
	eng.call("start", int(sc.get("vol", 5)), String(s["scene"]), -1, int(s.get("from", 1)))


func _end_book() -> void:
	if CharLayer.live_faces:
		Settings.set("auto_play", _was_auto)
		CharLayer.live_faces = false


func _exit_tree() -> void:                # left through the game's own menu
	_end_book()


func _leave() -> void:
	closed.emit()
	queue_free()


func _unhandled_input(e: InputEvent) -> void:
	if _view == null and (e.is_action_pressed("ui_cancel") or (InputMap.has_action("menu_back") and e.is_action_pressed("menu_back"))):
		get_viewport().set_input_as_handled()
		_leave()
