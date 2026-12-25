extends Control
# TestSceneView.gd — one experiment of the gallery's Test Scenes, full
# screen (draft 1, 2026-12-23). `spec` is its row in TestScenes.SCENES.
# Emits `done` (back to the page) and `step` (-1 / +1: the next one).

signal done
signal step(dir: int)

const Splat := preload("res://scripts/vn/SplatScene.gd")
const Fx := preload("res://scripts/vn/SplatFx.gd")
const SPLATS := "res://assets/3d/splats/"
const HEROES := "res://assets/3d/characters/heroes/"

var spec: Dictionary = {}
var clock := 0.0            # a tool may set it and hold (`frozen`)
var frozen := false
var _s: Node3D
var _fx: Node3D
var _vp: SubViewport
var _world: Node3D
var _held := false
var _look := "splat"
var _meter: Label
var _bar: Control
var _n := 0
var _dt := 0.0
var _voice: AudioStreamPlayer


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	add_to_group("trip_local")          # the psychedelic layer stays off: these are here to be judged
	var black := ColorRect.new()
	black.color = Color.BLACK
	black.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(black)
	var box := SubViewportContainer.new()
	box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	box.stretch = true
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(box)
	_vp = SubViewport.new()
	_vp.own_world_3d = true
	_vp.size = Vector2i(1280, 720)
	_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	box.add_child(_vp)
	var dark := WorldEnvironment.new()
	dark.environment = Environment.new()
	dark.environment.background_mode = Environment.BG_COLOR
	dark.environment.background_color = Color.BLACK
	_vp.add_child(dark)
	_world = Node3D.new()
	_vp.add_child(_world)
	_s = Splat.new()
	_world.add_child(_s)
	var ok: bool
	if String(spec.get("kind", "")) == "splat_video":
		ok = _s.load_clip(SPLATS + String(spec["clip"]) + ".splatvid.bin")
		_stage_figure()
	elif String(spec.get("kind", "")) == "walk":
		ok = _s.load_walk(SPLATS + String(spec["walk"]) + ".walk.bin")
	else:
		ok = _s.load_splat(SPLATS + String(spec.get("splat", "")) + ".splat.bin")
		if ok and spec.has("stand"):
			_stand(spec["stand"])
	if spec.has("sway"):
		_s.sway *= float(spec["sway"])
	if ok and String(spec.get("kind", "")) != "walk":
		_look = String(spec.get("look", "splat"))
		_s.set_look(_look)
		_fx = Fx.new()
		_world.add_child(_fx)
		_fx.setup(_s, String(spec.get("splat", "")), (spec.get("fx", {}) as Dictionary).duplicate())
	_build_bar(ok)
	tick(0.0)


func _process(delta: float) -> void:
	_n += 1
	_dt += delta
	if _dt >= 0.5:
		if _meter != null:
			_meter.text = "%.1f ms a frame" % (1000.0 * _dt / _n)
		_n = 0
		_dt = 0.0
	if frozen or _held:
		return
	clock += delta
	tick(clock)


func tick(t: float) -> void:
	if _s == null or _s.camera == null:
		return
	if String(spec.get("kind", "")) == "splat_video":
		_play_clip(t)
	elif String(spec.get("kind", "")) == "walk":
		_travel(t)
	elif spec.has("shots"):
		_direct(t)
	else:
		_s.drift(t)
	if _fx != null:
		_fx.tick(t)


# ── a camera that travels ───────────────────────────────────────
## spec.path: [[seconds, where, what it looks at, field of view]], in the
## place's own metres; it glides through all of them, then starts over.

func _travel(t: float) -> void:
	var p: Array = spec["path"]
	var total: float = float(p[-1][0])
	var k := fposmod(t, total + 1.5)
	k = minf(k, total)
	var i := 0
	while i < p.size() - 2 and k >= float(p[i + 1][0]):
		i += 1
	var a: Array = p[maxi(i - 1, 0)]
	var b: Array = p[i]
	var c: Array = p[i + 1]
	var d: Array = p[mini(i + 2, p.size() - 1)]
	var w := (k - float(b[0])) / maxf(float(c[0]) - float(b[0]), 0.001)
	var args := [w, float(c[0]) - float(b[0]), float(a[0]) - float(b[0]), float(d[0]) - float(b[0])]
	var ease_in := func(x: Variant, y: Variant, pre: Variant, post: Variant) -> Variant:
		return x.cubic_interpolate_in_time(y, pre, post, args[0], args[1], args[2] if args[2] != 0.0 else -args[1], args[3] if args[3] != args[1] else args[1] * 2.0)
	var at: Vector3 = ease_in.call(b[1], c[1], a[1] if i > 0 else b[1] * 2.0 - c[1], d[1])
	var to: Vector3 = ease_in.call(b[2], c[2], a[2] if i > 0 else b[2] * 2.0 - c[2], d[2])
	at += Vector3(sin(t * 1.7) * 0.006, sin(t * 2.3) * 0.009, 0.0)          # somebody is carrying it
	_s.camera.position = at
	_s.camera.look_at(to)
	_s.camera.fov = lerpf(float(b[3]), float(c[3]), smoothstep(0.0, 1.0, w))
	_s.fx("clock", t)
	_s.fx("eye", p[0][1])
	_s.fx("form", 0.0 if k < 7.0 else 1.0)
	_s.fx("form_from", k * k * 0.55)          # the room comes together outward from the door


# ── a directed place: the camera goes to things, and lines come with it ──
## spec.shots: [{"t": seconds it starts, "pic": where in the painting (absent:
## the whole), "where", "turn", "zoom", "ease": seconds to get there,
## "aperture"}]; spec.lines: [[from, to, node number]] of spec.scene.

var _targets: Array[Vector3] = []
var _said: Label
var _who: Label
var _box: Control


func _direct(t: float) -> void:
	var shots: Array = spec["shots"]
	if _targets.is_empty():
		for sh: Dictionary in shots:
			_targets.append(_s.point_at(sh["pic"]) if sh.has("pic") else Vector3(0, 0, -7.0))
		if spec.has("lines"):
			_build_words()
	var total: float = float(spec["length"])
	var k := fposmod(t, total)
	var at := {"target": _targets[-1], "where": 0.0, "turn": 0.0, "zoom": 1.0, "aperture": 0.0}
	for i in shots.size():
		var sh: Dictionary = shots[i]
		if k < float(sh["t"]):
			break
		var w := smoothstep(0.0, 1.0, (k - float(sh["t"])) / float(sh.get("ease", 0.001)))
		w = w * w * (3.0 - 2.0 * w) * 0.5 + w * 0.5
		var to := {"target": _targets[i], "where": float(sh.get("where", 0.0)), "turn": float(sh.get("turn", 0.0)), "zoom": float(sh.get("zoom", 1.0)), "aperture": float(sh.get("aperture", 0.0))}
		if i == 0:
			at = to
		for key: String in at:
			at[key] = lerp(at[key], to[key], w)
	var breath := Vector3(sin(t * 0.5) * 0.05, sin(t * 0.37) * 0.025, 0.0) / float(at["zoom"])
	_s.look_at_thing(at["target"], at["where"], at["turn"], at["zoom"], breath)
	_s.fx("focus", (at["target"] as Vector3).distance_to(_s.camera.position))
	_s.fx("aperture", at["aperture"])
	if _said != null:
		var n: Dictionary = {}
		var a := 0.0
		for l: Array in spec["lines"]:
			if k >= float(l[0]) and k < float(l[1]):
				n = _nodes[int(l[2])]
				a = minf(1.0, minf(k - float(l[0]), float(l[1]) - k) / 0.5)
				_said.text = _plain(String(n.get("text", "")), l)
				_who.text = String(n.get("char", "")).to_upper()
				_who.visible = _who.text != ""
		_box.modulate.a = a


var _nodes: Array = []


func _plain(text: String, l: Array) -> String:
	var re := RegEx.create_from_string("\\[[^\\]]*\\]")
	text = re.sub(text, "", true)
	if l.size() > 3:                         # a part of a long line: from these words, to these
		var i := text.find(String(l[3]))
		var j := text.find(String(l[4]), maxi(i, 0)) if l.size() > 4 else -1
		text = text.substr(maxi(i, 0), (j + String(l[4]).length() - maxi(i, 0)) if j >= 0 else -1)
	return text


func _build_words() -> void:
	_nodes = SceneDataDB.get_scene(String(spec["scene"])).get("nodes", [])
	_box = PanelContainer.new()
	var st := StyleBoxFlat.new()
	st.bg_color = Color(0.015, 0.013, 0.02, 0.72)
	st.set_content_margin_all(16)
	st.content_margin_left = 28
	st.content_margin_right = 28
	st.set_corner_radius_all(3)
	_box.add_theme_stylebox_override("panel", st)
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_box.anchor_left = 0.16
	_box.anchor_right = 0.84
	_box.anchor_top = 0.905
	_box.anchor_bottom = 0.905
	_box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	add_child(_box)
	move_child(_box, 2)
	var v := VBoxContainer.new()
	_box.add_child(v)
	_who = _label("", 14, Color(0.88, 0.70, 0.42))
	v.add_child(_who)
	_said = _label("", 21, Color(0.93, 0.90, 0.83))
	_said.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(_said)


# ── a figure standing in the picture ────────────────────────────

func _stand(st: Dictionary) -> void:
	var path := HEROES + String(st["hero"]) + ".glb"
	if not ResourceLoader.exists(path):
		return
	var fig := (load(path) as PackedScene).instantiate() as Node3D
	var at: Vector3 = st["at"]
	fig.position = Vector3(at.x, -_s.eye_height + at.y, at.z)
	fig.rotation.y = float(st["turn"])
	fig.scale = Vector3.ONE * 0.95
	_world.add_child(fig)
	_lights(Color(1.0, 0.62, 0.30), Color(0.30, 0.20, 0.16))
	# the ground knows somebody stands on it
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.no_depth_test = false
	m.render_priority = 5
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(1.0, 0.5)
	g.gradient = Gradient.new()
	g.gradient.colors = PackedColorArray([Color(0, 0, 0, 0.75), Color(0, 0, 0, 0.0)])
	m.albedo_texture = g
	var q := MeshInstance3D.new()
	q.mesh = PlaneMesh.new()
	(q.mesh as PlaneMesh).size = Vector2(1.5, 0.8)
	q.material_override = m
	q.position = fig.position + Vector3(0.18, 0.01, 0.0)
	_world.add_child(q)


func _lights(key: Color, air: Color) -> void:
	var we: Environment = (_vp.get_child(0) as WorldEnvironment).environment
	we.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	we.ambient_light_color = air
	we.ambient_light_energy = 1.0
	for l: Array in [[Vector3(-38, -50, 0), key, 1.15], [Vector3(-20, 150, 0), key, 0.9]]:
		var d := DirectionalLight3D.new()
		d.rotation_degrees = l[0]
		d.light_color = l[1]
		d.light_energy = l[2]
		_world.add_child(d)


# ── a figure recorded as splats ─────────────────────────────────

func _stage_figure() -> void:
	_s.camera.fov = 22.0
	var src := String(spec.get("voice", ""))
	if src != "" and ResourceLoader.exists("res://" + src):
		_voice = AudioStreamPlayer.new()
		_voice.stream = load("res://" + src)
		if AudioServer.get_bus_index("Voice") != -1:
			_voice.bus = "Voice"
		add_child(_voice)


## the clip, then a breath, then the clip again; the camera circles a little
func _play_clip(t: float) -> void:
	if _s.clip_frames <= 0:
		return
	var span: float = _s.clip_frames / _s.clip_fps
	var k := fposmod(t, span + 2.2)
	if _voice != null and not frozen and k < 0.2 and not _voice.playing:
		_voice.play()
	_s.fx("motion_at", clampf(k * _s.clip_fps, 0.0, _s.clip_frames - 1.01))
	var a := sin(t * 0.35) * 0.42
	_s.camera.position = Vector3(sin(a) * 1.75, 0.03, cos(a) * 1.75)
	_s.camera.look_at(Vector3(0, -0.03, 0))
	# it comes together out of points when it starts to speak, and thins when it stops
	_s.fx("clock", t)
	_s.fx("gather", 1.0 if span <= 0.0 else clampf(minf(0.80 + k * 0.5, 0.80 + (span + 2.2 - k) * 0.25), 0.80, 1.0))


# ── the bar under the picture ───────────────────────────────────

func _build_bar(ok: bool) -> void:
	_bar = PanelContainer.new()
	_bar.add_to_group("ui")
	var st := StyleBoxFlat.new()
	st.bg_color = Color(0.02, 0.018, 0.014, 0.78)
	st.content_margin_left = 20
	st.content_margin_right = 20
	st.content_margin_top = 8
	st.content_margin_bottom = 8
	_bar.add_theme_stylebox_override("panel", st)
	_bar.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_bar.grow_vertical = Control.GROW_DIRECTION_BEGIN
	add_child(_bar)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	_bar.add_child(row)
	var words := VBoxContainer.new()
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.add_theme_constant_override("separation", 0)
	row.add_child(words)
	words.add_child(_label(String(spec.get("title", "")), 18, Color(0.88, 0.76, 0.40)))
	words.add_child(_label(String(spec.get("how", "")) if ok else "This scene's file is missing or cannot be read.", 14, Color(0.83, 0.79, 0.69)))
	_meter = _label("", 14, Color(0.62, 0.60, 0.54))
	row.add_child(_meter)
	if _s.voxel_count > 0 and String(spec.get("kind", "")) == "place":
		row.add_child(_button("Splats / blocks", _swap_look))
	row.add_child(_button("Hold", func() -> void: _held = not _held))
	row.add_child(_button("Previous", func() -> void: step.emit(-1)))
	var nxt := _button("Next", func() -> void: step.emit(1))
	row.add_child(nxt)
	row.add_child(_button("Back", func() -> void: done.emit()))
	nxt.grab_focus.call_deferred()


func _swap_look() -> void:
	_look = "splat" if _look == "voxel" else "voxel"
	_s.set_look(_look)


func _label(text: String, size: int, col: Color) -> Label:
	var l := Label.new()
	l.text = text
	if ResourceLoader.exists(SkinDB.F_IMFELL_R):
		l.add_theme_font_override("font", load(SkinDB.F_IMFELL_R) as Font)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return l


func _button(text: String, f: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(0, 36)
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.pressed.connect(f)
	return b


func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("ui_cancel") or (InputMap.has_action("menu_back") and e.is_action_pressed("menu_back")):
		get_viewport().set_input_as_handled()
		done.emit()
	elif e is InputEventKey and e.is_pressed() and not e.is_echo() and (e as InputEventKey).keycode == KEY_V and _s.voxel_count > 0:
		_swap_look()
