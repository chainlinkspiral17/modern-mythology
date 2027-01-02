extends RefCounted
## StageProps — the small things people hold in a staged scene, made here
## rather than modelled (draft 1, 2026-12-24): Frasier's phone with the city
## that is a circuit, John's notebook, the folded napkin, the paperback, a
## cup, the rag. SplatStage.gd puts them in a hand or on the counter.
## Draft 2 targets: covers painted from the concept art, steam off the cup.

const BungalowThings := preload("res://scripts/vn/BungalowThings.gd")
const EmpressThings := preload("res://scripts/vn/EmpressThings.gd")
const Ch1Things := preload("res://scripts/vn/Ch1Things.gd")
const Ch2Things := preload("res://scripts/vn/Ch2Things.gd")
const HierophantThings := preload("res://scripts/vn/HierophantThings.gd")
const LoversThings := preload("res://scripts/vn/LoversThings.gd")
const CITY := preload("res://assets/shaders/model_city.gdshader")


## two thin threads of steam that rise, lean and come apart. `pace` is how fast: a scene that holds its breath can slow it
const STEAM := """
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 tone : source_color = vec3(0.86, 0.80, 0.72);
uniform float much = 1.4;
uniform float pace = 1.0;
varying vec2 q;
float thread(vec2 p, float seed, float t) {
	float up = p.y;
	float x = p.x - (sin(up * 5.0 - t * 1.1 + seed) * 0.13 + sin(up * 11.0 - t * 1.9 + seed * 2.3) * 0.05) * up - 0.16 * up * sin(t * 0.23 + seed);
	float wide = mix(0.035, 0.17, up);
	float body = exp(-x * x / (wide * wide));
	float torn = 0.55 + 0.45 * sin(up * 7.0 - t * 1.6 + seed * 3.1 + x * 6.0);
	return body * torn * smoothstep(0.0, 0.14, up) * pow(1.0 - up, 1.6);
}
void vertex() {
	q = vec2(VERTEX.x * 2.0 / 0.13, UV.y);
	vec3 at = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;       // it stands up and faces us, whichever way the cup is turned
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), INV_VIEW_MATRIX[3].xyz - at));
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at + side * VERTEX.x + vec3(0.0, VERTEX.y, 0.0), 1.0);
}
void fragment() {
	float t = TIME * pace;
	vec2 p = vec2(q.x * 0.5, 1.0 - UV.y);
	float all = much * (thread(p - vec2(0.05, 0.0), 0.7, t) + 0.8 * thread(p + vec2(0.07, 0.0), 4.1, t * 0.87)) * smoothstep(1.0, 0.7, abs(q.x));
	if (all < 0.012) { discard; }                    // the sheet it is drawn on covers nothing: the ink round the things would find its edge
	ALBEDO = tone;                                   // a veil over what is behind it, never a light: added to a lit table it burnt yellow
	ALPHA = 0.42 * (1.0 - exp(-1.3 * all));
}
"""


static func _steam(to: Node3D, at: Vector3, size: Vector2, much := 1.4) -> void:
	var mi := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = size
	mi.mesh = quad
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = STEAM
	m.set_shader_parameter("much", much)
	m.render_priority = 4
	mi.material_override = m
	mi.position = at
	mi.extra_cull_margin = 0.3
	to.add_child(mi)


## Sam's two texts to Diego ("Two texts, both delivered, neither read"), as her phone shows them
static func _texts() -> SubViewport:
	var v := SubViewport.new()
	v.size = Vector2i(528, 1104)
	v.disable_3d = true
	v.render_target_update_mode = SubViewport.UPDATE_ONCE
	var put := func(at: Rect2, tone: Color, round_: int) -> void:
		var p := Panel.new()
		var b := StyleBoxFlat.new()
		b.bg_color = tone
		b.set_corner_radius_all(round_)
		p.add_theme_stylebox_override("panel", b)
		p.position = at.position
		p.size = at.size
		v.add_child(p)
	var word := func(t: String, at: Rect2, size: int, tone: Color, side: int) -> void:
		var l := Label.new()
		l.text = t
		l.position = at.position
		l.size = at.size
		l.horizontal_alignment = side as HorizontalAlignment
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l.add_theme_font_size_override("font_size", size)
		l.add_theme_color_override("font_color", tone)
		var f := SystemFont.new()
		f.font_names = PackedStringArray(["Inter", "Noto Sans", "DejaVu Sans", "sans-serif"])
		l.add_theme_font_override("font", f)
		v.add_child(l)
	put.call(Rect2(0, 0, 528, 1104), Color(0.045, 0.055, 0.075), 0)
	put.call(Rect2(0, 0, 528, 150), Color(0.085, 0.10, 0.13), 0)
	put.call(Rect2(36, 58, 68, 68), Color(0.30, 0.42, 0.55), 34)
	word.call("D", Rect2(36, 58, 68, 68), 36, Color(0.92, 0.95, 1.0), 1)
	word.call("Diego", Rect2(124, 58, 340, 68), 42, Color(0.90, 0.93, 0.98), 0)
	put.call(Rect2(210, 420, 282, 92), Color(0.20, 0.42, 0.72), 40)
	word.call("you alive?", Rect2(210, 420, 282, 92), 44, Color(0.97, 0.98, 1.0), 1)
	word.call("Delivered", Rect2(292, 514, 200, 44), 26, Color(0.55, 0.60, 0.68), 2)
	put.call(Rect2(284, 640, 208, 92), Color(0.20, 0.42, 0.72), 40)
	word.call("DIEGO", Rect2(284, 640, 208, 92), 44, Color(0.97, 0.98, 1.0), 1)
	word.call("Delivered", Rect2(292, 734, 200, 44), 26, Color(0.55, 0.60, 0.68), 2)
	put.call(Rect2(28, 1000, 472, 74), Color(0.10, 0.12, 0.155), 37)
	word.call("Message", Rect2(60, 1000, 300, 74), 30, Color(0.42, 0.46, 0.54), 0)
	return v


## the words on the Chief's phone: what Carla Reyes sent, and how far his answer is (0 none, 1 typed, 2 sent)
static func _carla(answer: int) -> SubViewport:
	var v := SubViewport.new()
	v.size = Vector2i(528, 1104)
	v.disable_3d = true
	v.render_target_update_mode = SubViewport.UPDATE_ONCE
	v.ready.connect(func() -> void:            # drawn once, and once more: in the first picture the later keys can still be missing
		for i in 3:
			if is_instance_valid(v) and v.is_inside_tree():
				await v.get_tree().process_frame
		if is_instance_valid(v):
			v.render_target_update_mode = SubViewport.UPDATE_ONCE)
	var put := func(at: Rect2, tone: Color, round_: int) -> void:
		var p := Panel.new()
		var b := StyleBoxFlat.new()
		b.bg_color = tone
		b.set_corner_radius_all(round_)
		p.add_theme_stylebox_override("panel", b)
		p.position = at.position
		p.size = at.size
		v.add_child(p)
	var word := func(t: String, at: Rect2, size: int, tone: Color, side: int) -> void:
		var l := Label.new()
		l.autowrap_mode = TextServer.AUTOWRAP_WORD
		l.clip_text = true
		l.text = t
		l.horizontal_alignment = side as HorizontalAlignment
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l.add_theme_constant_override("line_spacing", 1)
		l.add_theme_font_size_override("font_size", size)
		l.add_theme_color_override("font_color", tone)
		var f := SystemFont.new()
		f.font_names = PackedStringArray(["Inter", "Noto Sans", "DejaVu Sans", "sans-serif"])
		l.add_theme_font_override("font", f)
		v.add_child(l)
		l.position = at.position
		l.size = at.size
	var dark := Color(0.10, 0.11, 0.13)
	put.call(Rect2(0, 0, 528, 1104), Color(0.90, 0.91, 0.93), 0)
	put.call(Rect2(0, 0, 528, 112), Color(0.80, 0.82, 0.85), 0)
	word.call("Unknown number", Rect2(30, 34, 468, 64), 34, dark, 1)
	var y: float = [128.0, 26.0, 78.0][answer]          # each time where his thumb leaves the words free
	for m: Array in [["Chief — this is Carla Reyes at the Statesman. I know it's early. I've been working on something I think you need to know about before it goes to print.", 236.0], ["It involves NexCorp and a series of property acquisitions in your town going back to January. I have documentation. I'd like to talk to you before we publish. This is a courtesy call, not a request for comment.", 336.0], ["Please call me back.", 70.0]]:
		if answer == 1 and (m[0] as String).begins_with("Chief"):      # by the time he answers, her first words have gone up out of sight
			continue
		put.call(Rect2(22, y, 440, m[1]), Color(0.99, 0.99, 1.0), 26)
		word.call(m[0], Rect2(42, y + 6, 404, float(m[1]) - 12), 26, dark, 0)
		y += float(m[1]) + 14.0
	if answer > 0:
		put.call(Rect2(0, 0, 528, 112), Color(0.80, 0.82, 0.85), 0)
		word.call("Unknown number", Rect2(30, 34, 468, 64), 34, dark, 1)
	if answer == 2:
		put.call(Rect2(96, y + 6, 410, 104), Color(0.60, 0.76, 0.98), 26)
		word.call("Understood. Give me the week.", Rect2(116, y + 12, 372, 92), 30, dark, 0)
	var low := y + 40.0 if answer == 1 else 984.0          # with the keys up, what he types stands right over them
	put.call(Rect2(0, low, 528, 1104.0 - low), Color(0.80, 0.82, 0.85), 0)
	put.call(Rect2(22, low + 18.0, 484, 82), Color(0.99, 0.99, 1.0), 38)
	word.call("Understood. Give me the week." if answer == 1 else "Message", Rect2(44, low + 18.0, 440, 82), 28, dark if answer == 1 else Color(0.55, 0.57, 0.61), 0)
	if answer == 1:
		for r: int in 4:
			for c: int in [10, 9, 9, 3][r]:
				var wide: float = [46.0, 46.0, 46.0, 160.0][r]
				put.call(Rect2(14.0 + (0.0 if r % 3 == 0 else 24.0) + c * (wide + 5.0), low + 122.0 + r * 104.0, wide, 90), Color(0.97, 0.97, 0.98), 9)
	return v


static func make(id: String) -> Node3D:
	if BungalowThings.knows(id):               # chapter 2
		return BungalowThings.make(id)
	if EmpressThings.knows(id):                # chapter 3
		return EmpressThings.make(id)
	if Ch2Things.knows(id):                    # Planned Community, chapter 2
		return Ch2Things.make(id)
	if Ch1Things.knows(id):                    # Planned Community, chapter 1
		return Ch1Things.make(id)
	if HierophantThings.knows(id):             # Major Arcana, chapter 5
		return HierophantThings.make(id)
	if LoversThings.knows(id):                 # Major Arcana, chapter 6
		return LoversThings.make(id)
	var n := Node3D.new()
	match id:
		"phone":                          # chipped, wires out, a screen that lights the face over it
			# its back is what a scene sees most: a case that has been opened and closed too often
			_box(n, Vector3(0.082, 0.149, 0.014), Vector3.ZERO, Color(0.13, 0.115, 0.10))
			_box(n, Vector3(0.066, 0.165, 0.014), Vector3.ZERO, Color(0.13, 0.115, 0.10))
			for cx in [-1.0, 1.0]:
				for cy in [-1.0, 1.0]:
					_round(n, 0.008, 0.008, 0.014, Vector3(cx * 0.033, cy * 0.0745, 0), Color(0.13, 0.115, 0.10), Vector3(PI / 2, 0, 0))
					_round(n, 0.0026, 0.0026, 0.003, Vector3(cx * 0.031, cy * 0.071, -0.0075), Color(0.45, 0.42, 0.37), Vector3(PI / 2, 0, 0))
			_box(n, Vector3(0.070, 0.150, 0.0015), Vector3(0, 0, -0.0077), Color(0.21, 0.185, 0.155))
			_box(n, Vector3(0.026, 0.034, 0.005), Vector3(-0.020, 0.052, -0.0095), Color(0.10, 0.095, 0.09))
			for cy in [0.060, 0.045]:
				_round(n, 0.0062, 0.0062, 0.004, Vector3(-0.022, cy, -0.0125), Color(0.40, 0.38, 0.34), Vector3(PI / 2, 0, 0))
				_round(n, 0.0044, 0.0044, 0.005, Vector3(-0.022, cy, -0.0128), Color(0.03, 0.05, 0.09), Vector3(PI / 2, 0, 0))
			_box(n, Vector3(0.0835, 0.017, 0.0168), Vector3(0, -0.030, -0.0006), Color(0.52, 0.47, 0.36), Vector3(0, 0, 0.05))      # tape
			_box(n, Vector3(0.036, 0.024, 0.001), Vector3(0.010, 0.012, -0.0088), Color(0.62, 0.55, 0.40), Vector3(0, 0, -0.09))
			for i in 3:
				_box(n, Vector3(0.026 - 0.006 * i, 0.0016, 0.0006), Vector3(0.008, 0.018 - 0.006 * i, -0.0095), Color(0.16, 0.12, 0.10), Vector3(0, 0, -0.09))
			_box(n, Vector3(0.022, 0.05, 0.005), Vector3(0.040, 0.050, -0.0095), Color(0.09, 0.24, 0.14))      # the board he has put on it
			for i in 4:
				_box(n, Vector3(0.0022, 0.0022, 0.0015), Vector3(0.033 + 0.0045 * i, 0.072, -0.0125), Color(0.78, 0.62, 0.30))
			_box(n, Vector3(0.010, 0.010, 0.003), Vector3(0.041, 0.056, -0.013), Color(0.05, 0.05, 0.055))
			_glow(n, Vector3(0.003, 0.003, 0.002), Vector3(0.036, 0.038, -0.0125), Color(0.35, 1.0, 0.55))
			for i in 3:
				_box(n, Vector3(0.003, 0.055 + 0.012 * i, 0.003), Vector3(-0.044 + 0.004 * i, 0.075, -0.006 - 0.003 * i), [Color(0.6, 0.12, 0.08), Color(0.75, 0.55, 0.1), Color(0.1, 0.25, 0.5)][i], Vector3(0, 0, 0.3 - 0.25 * i))
			var face := MeshInstance3D.new()
			var q := QuadMesh.new()
			q.size = Vector2(0.070, 0.142)
			face.mesh = q
			face.position.z = 0.0086
			var m := ShaderMaterial.new()
			m.shader = CITY
			m.render_priority = 4
			face.material_override = m
			n.add_child(face)
			var glow := OmniLight3D.new()
			glow.light_color = Color(0.62, 0.78, 1.0)
			glow.light_energy = 0.20
			glow.omni_range = 0.8
			glow.position.z = 0.14
			n.add_child(glow)
		"sams_phone", "sams_phone_dark":      # whole, a plain case; two texts on it that nobody has read, or asleep
			for part: Array in [[Vector3(0.066, 0.146, 0.0095), Vector3.ZERO], [Vector3(0.072, 0.134, 0.0095), Vector3.ZERO]]:
				_box(n, part[0], part[1], Color(0.10, 0.13, 0.17))
			for cx in [-1.0, 1.0]:
				for cy in [-1.0, 1.0]:
					_round(n, 0.006, 0.006, 0.0095, Vector3(cx * 0.030, cy * 0.067, 0), Color(0.10, 0.13, 0.17), Vector3(PI / 2, 0, 0))
			_box(n, Vector3(0.026, 0.028, 0.003), Vector3(-0.017, 0.054, -0.0058), Color(0.06, 0.07, 0.09))
			for c_: Vector2 in [Vector2(-0.023, 0.060), Vector2(-0.011, 0.048)]:
				_round(n, 0.0048, 0.0048, 0.003, Vector3(c_.x, c_.y, -0.0078), Color(0.02, 0.03, 0.05), Vector3(PI / 2, 0, 0))
			var lit := id == "sams_phone"
			var pane_ := MeshInstance3D.new()
			var pq := QuadMesh.new()
			pq.size = Vector2(0.066, 0.138)
			pane_.mesh = pq
			pane_.position.z = 0.0050
			var pm := StandardMaterial3D.new()
			pm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			pm.render_priority = 4
			if lit:
				var page := _texts()
				n.add_child(page)
				pm.albedo_texture = page.get_texture()
				var shine := OmniLight3D.new()
				shine.light_color = Color(0.84, 0.90, 1.0)
				shine.light_energy = 0.20
				shine.omni_range = 0.9
				shine.position.z = 0.12
				n.add_child(shine)
			else:
				pm.albedo_color = Color(0.012, 0.014, 0.02)
			pane_.material_override = pm
			n.add_child(pane_)
		"chief_phone", "chief_phone_typed", "chief_phone_sent":      # Chief Miller's: silver edge, light screen, the reporter's words on it
			_box(n, Vector3(0.076, 0.158, 0.0088), Vector3.ZERO, Color(0.52, 0.51, 0.50))
			_box(n, Vector3(0.072, 0.154, 0.0094), Vector3.ZERO, Color(0.10, 0.10, 0.11))
			_box(n, Vector3(0.026, 0.030, 0.0024), Vector3(-0.020, 0.055, -0.0054), Color(0.05, 0.05, 0.055))
			for cy in [0.062, 0.048]:
				_round(n, 0.0048, 0.0048, 0.003, Vector3(-0.022, cy, -0.0070), Color(0.03, 0.04, 0.07), Vector3(PI / 2, 0, 0))
			var words := _carla(0 if id == "chief_phone" else (1 if id == "chief_phone_typed" else 2))
			n.add_child(words)
			var pane := MeshInstance3D.new()
			var pq := QuadMesh.new()
			pq.size = Vector2(0.070, 0.1464)
			pane.mesh = pq
			pane.position.z = 0.0049
			var pm := StandardMaterial3D.new()
			pm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			pm.albedo_texture = words.get_texture()
			pm.albedo_color = Color(0.92, 0.93, 0.95)
			pm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
			pane.material_override = pm
			n.add_child(pane)
			var on_face := OmniLight3D.new()
			on_face.light_color = Color(0.88, 0.92, 1.0)
			on_face.light_energy = 0.15
			on_face.omni_range = 0.8
			on_face.position.z = 0.12
			n.add_child(on_face)
		"chief_mug", "chief_mug_full":    # his blue stoneware mug, as it is painted by the coffee maker
			var blue := Color(0.20, 0.27, 0.37)
			_round(n, 0.040, 0.043, 0.100, Vector3(0, 0.050, 0), blue)
			_round(n, 0.0385, 0.0385, 0.002, Vector3(0, 0.1005, 0), Color(0.12, 0.16, 0.22) if id == "chief_mug" else Color(0.07, 0.035, 0.02))
			_ring(n, 0.017, 0.027, Vector3(0.050, 0.052, 0), blue)
			if id == "chief_mug_full":
				_steam(n, Vector3(0, 0.165, 0), Vector2(0.085, 0.13), 0.45)
		"coffee_stream":                  # what runs from the pot into the mug
			_round(n, 0.0030, 0.0046, 0.146, Vector3(0, 0.073, 0), Color(0.10, 0.05, 0.028))
		"coffee_pot":                     # the glass pot out of the machine, the same one that stands on its plate (tools/splat/things/kitchen.py)
			_turned(n, [Vector2(0, 0), Vector2(0.060, 0), Vector2(0.074, 0.026), Vector2(0.078, 0.056), Vector2(0.070, 0.091), Vector2(0.052, 0.116), Vector2(0.050, 0.124)], Color(0.085, 0.050, 0.036))
			_turned(n, [Vector2(0.0745, 0.022), Vector2(0.0785, 0.030), Vector2(0.0785, 0.038), Vector2(0.077, 0.042)], Color(0.42, 0.40, 0.38))
			_turned(n, [Vector2(0.056, 0.114), Vector2(0.061, 0.120), Vector2(0.061, 0.136), Vector2(0.052, 0.142), Vector2(0, 0.144)], Color(0.04, 0.04, 0.045))
			_box(n, Vector3(0.020, 0.008, 0.026), Vector3(-0.064, 0.126, 0), Color(0.04, 0.04, 0.045))      # its lip
			for i in 16:      # the handle, both ends of it inside the pot
				var a_ := lerpf(-1.4, 1.85, (i + 0.5) / 16.0)
				_round(n, 0.0085, 0.0085, 0.0135, Vector3(0.062 + cos(a_) * 0.046, 0.078 + sin(a_) * 0.052, 0), Color(0.04, 0.04, 0.045), Vector3(0, 0, a_))
		"work_phone":                     # Ackerly's: black, flat, somebody's messages on it, too small to read
			_box(n, Vector3(0.066, 0.150, 0.0085), Vector3.ZERO, Color(0.035, 0.036, 0.04))
			_box(n, Vector3(0.074, 0.142, 0.0085), Vector3.ZERO, Color(0.035, 0.036, 0.04))
			for cx in [-1.0, 1.0]:
				for cy in [-1.0, 1.0]:
					_round(n, 0.004, 0.004, 0.0085, Vector3(cx * 0.033, cy * 0.071, 0), Color(0.035, 0.036, 0.04), Vector3(PI / 2, 0, 0))
			_box(n, Vector3(0.026, 0.026, 0.0024), Vector3(-0.020, 0.054, -0.0052), Color(0.02, 0.02, 0.024))
			for c_: Vector2 in [Vector2(-0.026, 0.060), Vector2(-0.014, 0.048)]:
				_round(n, 0.0046, 0.0046, 0.003, Vector3(c_.x, c_.y, -0.0068), Color(0.03, 0.04, 0.07), Vector3(PI / 2, 0, 0))
			_glow(n, Vector3(0.069, 0.144, 0.0004), Vector3(0, 0, 0.0044), Color(0.62, 0.68, 0.76))
			for m_: Array in [[-0.012, 0.050, 0.040, 0.012, 0], [-0.010, 0.030, 0.044, 0.020, 0], [0.010, 0.006, 0.042, 0.018, 1], [-0.014, -0.014, 0.036, 0.012, 0]]:
				_glow(n, Vector3(m_[2], m_[3], 0.0003), Vector3(m_[0], m_[1], 0.0047), Color(0.20, 0.42, 0.78) if m_[4] == 1 else Color(0.80, 0.83, 0.87))
				for i in int(m_[3] / 0.006):
					_glow(n, Vector3(m_[2] * (0.80 if i % 2 == 0 else 0.55), 0.0014, 0.0002), Vector3(m_[0] - m_[2] * (0.02 if i % 2 == 0 else 0.14), m_[1] + m_[3] * 0.5 - 0.0042 - 0.0056 * i, 0.0049), Color(0.86, 0.91, 1.0) if m_[4] == 1 else Color(0.30, 0.32, 0.36))
			_glow(n, Vector3(0.069, 0.040, 0.0003), Vector3(0, -0.052, 0.0047), Color(0.44, 0.48, 0.55))
			for r_ in 4:
				for k_ in 9:
					_glow(n, Vector3(0.0058, 0.0072, 0.0002), Vector3(-0.0296 + 0.0074 * k_, -0.0385 - 0.0090 * r_, 0.0049), Color(0.74, 0.77, 0.82))
			var face := OmniLight3D.new()
			face.light_color = Color(0.80, 0.88, 1.0)
			face.light_energy = 0.34
			face.omni_range = 0.85
			face.position.z = 0.12
			n.add_child(face)
		"bbs":                            # the back of the old machine on the bench: vents, sockets, a row of lamps that have never stopped blinking
			_box(n, Vector3(0.44, 0.34, 0.004), Vector3.ZERO, Color(0.35, 0.315, 0.235))
			_box(n, Vector3(0.425, 0.325, 0.004), Vector3(0, 0, 0.002), Color(0.41, 0.37, 0.275))
			for i in 9:
				_box(n, Vector3(0.19, 0.0055, 0.004), Vector3(-0.095, 0.125 - 0.017 * i, 0.0035), Color(0.045, 0.040, 0.035))
				_box(n, Vector3(0.19, 0.0035, 0.007), Vector3(-0.095, 0.1305 - 0.017 * i, 0.0055), Color(0.47, 0.42, 0.31), Vector3(0.5, 0, 0))
			for cx in [-1.0, 1.0]:
				for cy in [-1.0, 1.0]:
					_round(n, 0.0045, 0.0045, 0.003, Vector3(cx * 0.203, cy * 0.152, 0.005), Color(0.50, 0.46, 0.38), Vector3(PI / 2, 0, 0))
			_box(n, Vector3(0.150, 0.062, 0.002), Vector3(0.108, 0.098, 0.0045), Color(0.70, 0.62, 0.44), Vector3(0, 0, 0.025))      # its name, on paper
			_box(n, Vector3(0.118, 0.013, 0.001), Vector3(0.106, 0.110, 0.006), Color(0.17, 0.12, 0.10), Vector3(0, 0, 0.025))
			for i in 2:
				_box(n, Vector3(0.095 - 0.03 * i, 0.003, 0.001), Vector3(0.100 - 0.012 * i, 0.091 - 0.010 * i, 0.006), Color(0.30, 0.22, 0.17), Vector3(0, 0, 0.025))
			for i in 3:                         # sockets, two with a lead in them
				_box(n, Vector3(0.052, 0.018, 0.007), Vector3(-0.150 + 0.072 * i, -0.075, 0.006), Color(0.56, 0.53, 0.46))
				_box(n, Vector3(0.043, 0.011, 0.004), Vector3(-0.150 + 0.072 * i, -0.075, 0.0095), Color(0.04, 0.04, 0.045))
				if i != 1:
					_box(n, Vector3(0.048, 0.022, 0.034), Vector3(-0.150 + 0.072 * i, -0.075, 0.024), Color(0.12, 0.11, 0.10))
					_box(n, Vector3(0.011, 0.095, 0.011), Vector3(-0.150 + 0.072 * i, -0.125, 0.036), Color(0.10, 0.09, 0.085), Vector3(0.12, 0, 0.08 * (i - 1)))
			_box(n, Vector3(0.172, 0.022, 0.003), Vector3(0.108, 0.030, 0.0045), Color(0.05, 0.045, 0.045))
			for i in 8:
				_lamp(n, Vector3(0.036 + 0.0205 * i, 0.030, 0.008), [Color(0.30, 1.0, 0.45), Color(1.0, 0.62, 0.16), Color(0.30, 1.0, 0.45), Color(0.30, 1.0, 0.45), Color(1.0, 0.20, 0.12), Color(0.30, 1.0, 0.45), Color(1.0, 0.62, 0.16), Color(0.30, 1.0, 0.45)][i], i)
			_round(n, 0.030, 0.030, 0.004, Vector3(0.140, -0.075, 0.005), Color(0.10, 0.095, 0.085), Vector3(PI / 2, 0, 0))      # the fan
			for i in 4:
				_box(n, Vector3(0.056, 0.0022, 0.003), Vector3(0.140, -0.075, 0.0085), Color(0.45, 0.41, 0.33), Vector3(0, 0, i * PI / 4))
		"notebook":                       # open, John's hand all over it
			for side in [-1.0, 1.0]:
				_box(n, Vector3(0.150, 0.004, 0.215), Vector3(side * 0.077, 0.002, 0), Color(0.16, 0.10, 0.07))
				_box(n, Vector3(0.142, 0.008, 0.205), Vector3(side * 0.073, 0.008, 0), Color(0.80, 0.70, 0.52))
				for i in 9:
					var long := 0.055 + 0.05 * absf(sin(i * 2.3 + side))
					_box(n, Vector3(long, 0.0006, 0.0022), Vector3(side * 0.073 - 0.052 + long * 0.5, 0.0125, -0.082 + i * 0.019), Color(0.13, 0.11, 0.16))
		"closed_notebook":
			_box(n, Vector3(0.150, 0.022, 0.215), Vector3.ZERO, Color(0.16, 0.10, 0.07))
			_box(n, Vector3(0.144, 0.016, 0.209), Vector3(0.004, 0, 0.001), Color(0.80, 0.70, 0.52))
		"kept_notebook":                  # shut on the napkin: it lies between the pages, its folds out past the edge
			_box(n, Vector3(0.150, 0.0035, 0.215), Vector3(0, -0.0100, 0), Color(0.16, 0.10, 0.07))
			_box(n, Vector3(0.144, 0.0080, 0.209), Vector3(0.004, -0.0045, 0.001), Color(0.80, 0.70, 0.52))
			_box(n, Vector3(0.144, 0.0075, 0.209), Vector3(0.004, 0.0050, 0.001), Color(0.78, 0.68, 0.50), Vector3(0, 0, 0.012))
			_box(n, Vector3(0.150, 0.0035, 0.215), Vector3(0, 0.0108, 0), Color(0.17, 0.105, 0.075), Vector3(0, 0, 0.012))
			_box(n, Vector3(0.010, 0.022, 0.215), Vector3(-0.073, 0.0003, 0), Color(0.13, 0.08, 0.055))      # its spine
			for i in 5:
				_petal(n, 0.042, 0.088, 0.10, Vector3(0.040, 0.0004 + 0.0007 * (i % 3), -0.028), Color(0.93, 0.90, 0.83).darkened(0.05 * (i % 2)), Vector3(-0.05 + 0.05 * (i % 2), 1.57 + (i - 2) * 0.30, 0))
		"selection_card":                 # the jukebox's, lit from behind: a decade out of date, A7 crossed out in ballpoint and written back in
			var cards := []
			var lines := []
			var type := []
			var names := []
			var rows := RandomNumberGenerator.new()
			rows.seed = 47
			for r in 2:
				for c in 8:
					var at := Vector3((c - 3.5) * 0.0655, 0.034 - 0.068 * r, 0.005)
					cards.append(Transform3D(Basis.IDENTITY.scaled(Vector3(0.0615, 0.061, 0.0012)), at))
					for e in [-1.0, 1.0]:
						lines.append(Transform3D(Basis.IDENTITY.scaled(Vector3(0.0575, 0.0011, 0.0006)), at + Vector3(0, 0.0275 * e, 0.0008)))
					lines.append(Transform3D(Basis.IDENTITY.scaled(Vector3(0.0575, 0.0007, 0.0006)), at + Vector3(0, -0.002, 0.0008)))
					names.append(["AB"[r] + str(c + 1), at + Vector3(-0.0205, 0.0165, 0.0009)])
					for l: Array in [[0.0185, -0.010, 0.026], [0.0095, -0.010, 0.026], [-0.0105, -0.026, 0.026], [-0.0195, -0.020, 0.018]]:      # a title, who sang it: typed, and too faded to read
						var x: float = l[1]
						var most: float = l[2] - rows.randf() * 0.012
						while x < most:
							var w := 0.0045 + rows.randf() * 0.0085
							var left := x
							while left < minf(x + w, most):
								var tall := 0.0026 + 0.0012 * float(rows.randf() > 0.7)
								type.append(Transform3D(Basis.IDENTITY.scaled(Vector3(0.00115, tall, 0.0005)), at + Vector3(left, float(l[0]) + tall * 0.5, 0.0008)))
								left += 0.00185
							x += w + 0.0022
			_box(n, Vector3(0.548, 0.150, 0.008), Vector3.ZERO, Color(0.17, 0.115, 0.075))
			for e in [-1.0, 1.0]:
				_round(n, 0.0045, 0.0045, 0.552, Vector3(0, 0.0755 * e, 0.004), Color(0.66, 0.56, 0.40), Vector3(0, 0, PI / 2))
				_round(n, 0.0045, 0.0045, 0.154, Vector3(0.274 * e, 0, 0.004), Color(0.66, 0.56, 0.40))
			for r in 4:                        # two tubes behind it, and one of them older
				_heap(n, cards.slice(r * 4, r * 4 + 4), [Color(0.90, 0.71, 0.42), Color(0.95, 0.79, 0.50), Color(0.86, 0.66, 0.37), Color(0.92, 0.74, 0.45)][r], true)
			_heap(n, lines, Color(0.70, 0.17, 0.10), true)
			_heap(n, type, Color(0.36, 0.25, 0.16), true)
			for t: Array in names:
				var tm := TextMesh.new()
				tm.text = t[0]
				tm.font_size = 16
				tm.pixel_size = 0.00068
				tm.depth = 0.0006
				_piece(n, tm, t[1], Color(0.52, 0.11, 0.07), Vector3.ZERO)
				((n.get_child(n.get_child_count() - 1) as MeshInstance3D).material_override as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			var pen := []
			var a7 := Vector3(2.5 * 0.0655, 0.034, 0.0068)
			for k in 5:                        # gone over and over
				var p0 := a7 + Vector3(-0.0115 + 0.0015 * sin(k * 2.1), 0.0185 + 0.0021 * sin(k * 1.7), 0)
				var p1 := a7 + Vector3(0.0265 + 0.0014 * sin(k * 3.3), 0.0195 + 0.0024 * sin(k * 2.9 + 1.0), 0)
				_stroke(pen, p0, p1, 0.00062)
			var was := Vector3.ZERO
			for k in 74:                       # and the same title again, by hand
				var u := k / 73.0
				var gap := fposmod(u * 3.0, 1.0) > 0.88
				var now := a7 + Vector3(-0.010 + 0.037 * u, 0.0115 + 0.0016 * sin(k * 1.35) + 0.0011 * sin(k * 0.61 + 1.0) - 0.0018 * u, 0.0002)
				if k > 0 and not gap:
					_stroke(pen, was, now, 0.00058)
				was = now
			_heap(n, pen, Color(0.07, 0.10, 0.36), true)
		"mandala_notebook":               # Frasier's: circuit boards woven into mandalas, in gold and copper pen
			_box(n, Vector3(0.158, 0.022, 0.215), Vector3.ZERO, Color(0.085, 0.105, 0.095))
			_box(n, Vector3(0.150, 0.016, 0.209), Vector3(0.005, 0, 0), Color(0.74, 0.66, 0.50))
			_box(n, Vector3(0.156, 0.001, 0.213), Vector3(0, 0.0111, 0), Color(0.10, 0.13, 0.115))
			for k in 4:
				var r := 0.014 + 0.0165 * k
				var many: int = [6, 8, 12, 16][k]
				for i in many:
					var a0 := (i + 0.5 * (k % 2)) * TAU / many
					var ink: Color = [Color(0.78, 0.55, 0.22), Color(0.45, 0.66, 0.50), Color(0.80, 0.42, 0.20), Color(0.72, 0.60, 0.32)][k]
					_box(n, Vector3(r * TAU / many * 0.66, 0.0007, 0.0013), Vector3(sin(a0) * r, 0.0119, cos(a0) * r), ink, Vector3(0, a0, 0))
					if i % 2 == 0:
						_box(n, Vector3(0.0012, 0.0007, 0.0145), Vector3(sin(a0) * (r + 0.008), 0.0119, cos(a0) * (r + 0.008)), ink.darkened(0.15), Vector3(0, a0, 0))
						_box(n, Vector3(0.0040, 0.0010, 0.0040), Vector3(sin(a0) * (r + 0.0155), 0.0120, cos(a0) * (r + 0.0155)), ink, Vector3(0, a0 + 0.785, 0))
			for cx in [-1.0, 1.0]:             # leads out to the corners
				for cz in [-1.0, 1.0]:
					for i in 3:
						_box(n, Vector3(0.0011, 0.0007, 0.030 - 0.006 * i), Vector3(cx * (0.052 + 0.007 * i), 0.0119, cz * 0.086), Color(0.62, 0.50, 0.27))
		"paperback":
			_box(n, Vector3(0.105, 0.17, 0.004), Vector3(-0.047, 0, 0.012), Color(0.36, 0.12, 0.08), Vector3(0, 0.45, 0))
			_box(n, Vector3(0.105, 0.17, 0.004), Vector3(0.047, 0, 0.012), Color(0.36, 0.12, 0.08), Vector3(0, -0.45, 0))
			_box(n, Vector3(0.100, 0.163, 0.008), Vector3(-0.046, 0, 0.018), Color(0.74, 0.65, 0.48), Vector3(0, 0.45, 0))
			_box(n, Vector3(0.100, 0.163, 0.008), Vector3(0.046, 0, 0.018), Color(0.74, 0.65, 0.48), Vector3(0, -0.45, 0))
		"flower":                         # not quite anything; generously, a flower
			for i in 9:                        # paper folded four times and let spring open: cupped, not stiff
				var a := i * TAU / 9.0 + 0.25 * sin(i * 3.1)
				var inner := i % 3 == 0
				_petal(n, 0.036 if not inner else 0.026, 0.052 if not inner else 0.034, 0.55, Vector3(sin(a) * 0.004, 0.003 + 0.0015 * (i % 3), cos(a) * 0.004), Color(0.93, 0.90, 0.83).darkened(0.04 * (i % 4)), Vector3(-0.25 - 0.45 * float(inner) - 0.12 * (i % 2), a, 0.10 * sin(i * 2.0)))
			_petal(n, 0.022, 0.020, 0.9, Vector3(0, 0.008, -0.006), Color(0.86, 0.82, 0.74), Vector3(-0.9, 0.7, 0))
		"napkin":
			_box(n, Vector3(0.125, 0.004, 0.125), Vector3.ZERO, Color(0.88, 0.84, 0.76), Vector3(0, 0.2, 0))
			_box(n, Vector3(0.115, 0.003, 0.066), Vector3(0.004, 0.006, 0.020), Color(0.92, 0.88, 0.80), Vector3(0.12, 0.23, 0))
		"cup":
			_round(n, 0.075, 0.078, 0.008, Vector3(0, 0.004, 0), Color(0.80, 0.75, 0.66))
			_round(n, 0.032, 0.042, 0.082, Vector3(0, 0.048, 0), Color(0.86, 0.81, 0.72))
			_round(n, 0.0375, 0.0375, 0.002, Vector3(0, 0.0895, 0), Color(0.09, 0.045, 0.025))
			_ring(n, 0.013, 0.021, Vector3(0.050, 0.051, 0), Color(0.86, 0.81, 0.72))
			_steam(n, Vector3(0, 0.205, 0), Vector2(0.13, 0.24))
		"plate":                          # two eggs and toast, on the thick white china a diner buys once
			_turned(n, [Vector2(0.0, 0.006), Vector2(0.060, 0.006), Vector2(0.064, 0.0), Vector2(0.070, 0.0), Vector2(0.074, 0.007), Vector2(0.098, 0.016), Vector2(0.113, 0.022), Vector2(0.115, 0.025), Vector2(0.112, 0.027), Vector2(0.096, 0.021), Vector2(0.076, 0.013), Vector2(0.0, 0.012)], Color(0.70, 0.66, 0.59))
			for e: Array in [[Vector3(-0.030, 0.0125, 0.026), 0.0], [Vector3(-0.022, 0.0125, -0.034), 1.9]]:
				var egg := Node3D.new()
				egg.position = e[0]
				egg.rotation.y = e[1]
				egg.scale = Vector3(1.0, 1.0, 0.82)
				n.add_child(egg)
				_turned(egg, [Vector2(0.041, 0.0), Vector2(0.040, 0.003), Vector2(0.034, 0.0048), Vector2(0.020, 0.0062), Vector2(0.0, 0.0064)], Color(0.80, 0.77, 0.69))
				_turned(egg, [Vector2(0.0155, 0.0055), Vector2(0.0150, 0.0095), Vector2(0.0115, 0.0130), Vector2(0.006, 0.0148), Vector2(0.0, 0.0153)], Color(0.86, 0.46, 0.08))
			for i in 2:
				var turn := Vector3(0.10 - 0.05 * i, 0.35 + 0.5 * i, -0.10)
				var at := Vector3(0.052 + 0.006 * i, 0.021 + 0.012 * i, 0.004 - 0.016 * i)
				_box(n, Vector3(0.080, 0.011, 0.082), at, Color(0.36, 0.19, 0.08), turn)
				_box(n, Vector3(0.070, 0.0122, 0.072), at, Color(0.66, 0.43, 0.20), turn)
			_steam(n, Vector3(0, 0.13, 0), Vector2(0.16, 0.20), 0.8)
		"rag":                            # a bar towel, pressed flat under the hand and gathered round it
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			var spot := func(u: float, v: float) -> Vector3:
				var x := (u - 0.5) * 2.0
				var z := (v - 0.5) * 2.0
				var far := clampf(sqrt(x * x + z * z), 0.0, 1.3)
				var a := atan2(z, x)
				var gather := smoothstep(0.42, 0.95, far)
				var fold := pow(0.5 + 0.5 * sin(a * 7.0 + 1.3 * sin(a * 2.0) + far * 2.0), 1.6) * 0.020 + pow(0.5 + 0.5 * sin(x * 9.0 - z * 6.0 + 2.0), 2.0) * 0.007
				var edge := smoothstep(1.0, 1.28, far)
				return Vector3(x * 0.112 * (1.0 - 0.10 * sin(a * 3.0 + 0.6)) + 0.010 * sin(z * 4.0), 0.0025 + fold * gather * (1.0 - 0.75 * edge), z * 0.086 * (1.0 + 0.12 * sin(a * 2.0 + 2.0)) + 0.008 * sin(x * 5.0))
			for i in 34 * 26:
				for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
					var uv := (Vector2(i % 34, i / 34) + c) / Vector2(34, 26)
					var at: Vector3 = spot.call(uv.x, uv.y)
					var line := 1.0 if absf(uv.x - 0.13) < 0.022 or absf(uv.x - 0.20) < 0.010 or absf(uv.x - 0.87) < 0.022 else 0.0
					st.set_color(Color(0.80, 0.76, 0.68).lerp(Color(0.50, 0.17, 0.12), line * 0.8).darkened(0.25 * (1.0 - smoothstep(0.002, 0.014, at.y)) * smoothstep(0.4, 0.8, Vector2(uv.x - 0.5, uv.y - 0.5).length() * 2.0)))
					st.set_smooth_group(0)
					st.add_vertex(at)
			st.index()
			st.generate_normals()
			_piece(n, st.commit(), Vector3.ZERO, Color.WHITE, Vector3.ZERO)
			var cloth := (n.get_child(0) as MeshInstance3D).material_override as StandardMaterial3D
			cloth.vertex_color_use_as_albedo = true
			cloth.cull_mode = BaseMaterial3D.CULL_DISABLED
		"riverboat":                      # D'Ambrosio's, small enough for a palm
			_box(n, Vector3(0.150, 0.014, 0.046), Vector3(0, 0.007, 0), Color(0.13, 0.045, 0.035))
			for k in 3:
				_box(n, Vector3(0.138 - 0.020 * k, 0.003, 0.046 - 0.003 * k), Vector3(-0.004 * k, 0.016 + 0.017 * k, 0), Color(0.42, 0.38, 0.31))
				_box(n, Vector3(0.112 - 0.022 * k, 0.014, 0.030 - 0.003 * k), Vector3(-0.004 * k, 0.0245 + 0.017 * k, 0), Color(0.34, 0.31, 0.25))
				for i in 6 - k:
					for side in [-1.0, 1.0]:
						_glow(n, Vector3(0.006, 0.006, 0.001), Vector3(-0.044 + 0.017 * i, 0.0245 + 0.017 * k, side * (0.0154 - 0.0015 * k)), Color(0.85, 0.46, 0.14))
			_box(n, Vector3(0.018, 0.013, 0.016), Vector3(0.012, 0.073, 0), Color(0.40, 0.36, 0.29))
			for side in [-1.0, 1.0]:
				_round(n, 0.0028, 0.0034, 0.052, Vector3(0.036, 0.074, side * 0.009), Color(0.07, 0.06, 0.06))
			for i in 8:
				_box(n, Vector3(0.002, 0.034, 0.030), Vector3(-0.082, 0.020, 0), Color(0.22, 0.06, 0.045), Vector3(0, 0, i * PI / 8.0))
		"iron":                           # a soldering iron, lit: a slim handle held like a pen, a collar, the hot end
			_round(n, 0.0062, 0.0078, 0.034, Vector3(0, -0.046, 0), Color(0.09, 0.17, 0.20))
			_round(n, 0.0078, 0.0070, 0.075, Vector3(0, 0.0085, 0), Color(0.10, 0.20, 0.24))
			for i in 4:
				_round(n, 0.0082, 0.0082, 0.0022, Vector3(0, -0.034 + 0.006 * i, 0), Color(0.06, 0.11, 0.13))
			_round(n, 0.0078, 0.0078, 0.004, Vector3(0, -0.065, 0), Color(0.40, 0.37, 0.33))
			_round(n, 0.0030, 0.0035, 0.054, Vector3(0, -0.094, 0), Color(0.42, 0.40, 0.38))
			_round(n, 0.0007, 0.0024, 0.018, Vector3(0, -0.130, 0), Color(1.0, 0.42, 0.10))
			((n.get_child(n.get_child_count() - 1) as MeshInstance3D).material_override as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			for i in 7:                    # its lead, over the back of the hand and down
				var u := i / 7.0
				_round(n, 0.0022, 0.0022, 0.017, Vector3(0, 0.052 + 0.045 * sin(u * 2.2), 0.055 * u * u + 0.004 * i), Color(0.05, 0.05, 0.05), Vector3(0.25 + 1.75 * u, 0, 0))
			var hot := OmniLight3D.new()
			hot.light_color = Color(1.0, 0.55, 0.22)
			hot.light_energy = 0.7
			hot.omni_range = 0.7
			hot.position = Vector3(0, -0.13, 0)
			n.add_child(hot)
		"board":
			_box(n, Vector3(0.16, 0.004, 0.11), Vector3.ZERO, Color(0.06, 0.20, 0.11))
			for i in 9:
				_box(n, Vector3(0.012 + 0.010 * (i % 3), 0.008, 0.012), Vector3(-0.06 + 0.045 * (i % 4), 0.006, -0.035 + 0.034 * (i / 4)), Color(0.05, 0.05, 0.06))
		"plan":                           # the drafting sheet on the bench, one corner up
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			for i in 24 * 16:
				for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
					var uv := (Vector2(i % 24, i / 24) + c) / Vector2(24, 16)
					var up := 0.10 * pow(maxf(0.0, uv.x + 1.0 - uv.y - 1.45), 2.0) + 0.0025 * sin(uv.x * 9.0 + uv.y * 4.0) + 0.0025
					st.set_uv(uv)
					st.set_smooth_group(0)
					st.add_vertex(Vector3((uv.x - 0.5) * 0.88, up, (uv.y - 0.5) * 0.41))
			st.generate_normals()
			_piece(n, st.commit(), Vector3.ZERO, Color(0.80, 0.70, 0.50), Vector3.ZERO)
			var sheet := (n.get_child(0) as MeshInstance3D).material_override as StandardMaterial3D
			sheet.albedo_texture = load("res://assets/3d/props/bench_plan.jpg")
			sheet.cull_mode = BaseMaterial3D.CULL_DISABLED
		"tumbler", "tumbler_low", "tumbler_empty":      # a heavy cut glass, two fingers of bourbon in it (cut_glass.gdshader)
			_glass(n, [[0.0310, -0.048], [0.0335, -0.045], [0.0350, 0.0], [0.0385, 0.052]], {"tumbler": 0.004, "tumbler_low": -0.010, "tumbler_empty": -0.060}[id.get_slice("#", 0)], 9.0, 40)
			_stands(n, -0.048, 0.031, Color(0.55, 0.26, 0.07, 0.0 if id.begins_with("tumbler_empty") else 0.32))
		"decanter", "decanter_open":                     # square shoulders, a round neck; its stopper stands on the cabinet while it pours
			_glass(n, [[0.040, -0.082], [0.0435, -0.078], [0.0435, 0.030], [0.040, 0.036]], 0.004, 8.0, 4)
			_glass(n, [[0.040, 0.036], [0.016, 0.054], [0.0140, 0.060], [0.0140, 0.074], [0.021, 0.077], [0.021, 0.080]], -1.0, 8.0, 24)
			if id.get_slice("#", 0) == "decanter":
				_glass(n, [[0.010, 0.080], [0.0155, 0.086], [0.018, 0.112], [0.017, 0.114]], -1.0, 6.0, 12)
		"stopper":
			_glass(n, [[0.010, -0.017], [0.0155, -0.011], [0.018, 0.015], [0.017, 0.017]], -1.0, 6.0, 12)
		"glass_upturned":                                # its fellows on the tray, mouth down until somebody comes to drink
			_glass(n, [[0.0385, 0.0], [0.0350, 0.052], [0.0335, 0.097], [0.0310, 0.100], [0.0, 0.1002]], -1.0, 9.0, 40)
			_glass(n, [[0.0320, 0.0885], [0.0, 0.0880]], -1.0, 9.0, 40)      # its foot is thick, and closed
			_stands(n, 0.0, 0.036, Color(0, 0, 0, 0))
		"brass_tray":                                    # what the decanter stands on: a floor, a rim turned up, two ears
			const BRASS := Color(0.50, 0.335, 0.125)
			_box(n, Vector3(0.40, 0.003, 0.36), Vector3(0, 0.0085, 0), BRASS)
			for r: Array in [[Vector3(0.40, 0.022, 0.004), Vector3(0, 0.013, 0.18)], [Vector3(0.40, 0.022, 0.004), Vector3(0, 0.013, -0.18)], [Vector3(0.004, 0.022, 0.36), Vector3(0.20, 0.013, 0)], [Vector3(0.004, 0.022, 0.36), Vector3(-0.20, 0.013, 0)]]:
				_box(n, r[0], r[1], BRASS)
				_round(n, 0.0032, 0.0032, maxf(r[0].x, r[0].z) + 0.004, r[1] + Vector3(0, 0.011, 0), BRASS.lightened(0.12), Vector3(0, 0, PI * 0.5) if r[0].x > 0.1 else Vector3(PI * 0.5, 0, 0))
			for x: float in [-0.19, 0.19]:
				for z: float in [-0.17, 0.17]:
					_round(n, 0.007, 0.005, 0.007, Vector3(x, 0.0035, z), BRASS)
			for c: Node in n.get_children():
				var m := (c as MeshInstance3D).material_override as StandardMaterial3D
				m.roughness = 0.30
				m.metallic = 0.35
				m.metallic_specular = 0.9
		"matchbox":                                      # by the ashtray
			_box(n, Vector3(0.056, 0.0145, 0.036), Vector3.ZERO, Color(0.52, 0.40, 0.24))
			_box(n, Vector3(0.0562, 0.010, 0.0362), Vector3(0.0012, 0, 0), Color(0.80, 0.74, 0.60))
			_box(n, Vector3(0.050, 0.0149, 0.030), Vector3.ZERO, Color(0.34, 0.075, 0.05))
			_box(n, Vector3(0.056, 0.009, 0.0364), Vector3.ZERO, Color(0.13, 0.08, 0.06))
			_stands(n, -0.0073, 0.030, Color(0, 0, 0, 0))
		"pour":                                          # the thread of bourbon from neck to glass
			_round(n, 0.0016, 0.0032, 0.10, Vector3(0, -0.05, 0), Color(0.86, 0.42, 0.10, 0.92))
		"smear":                                         # what the new brass leaves on a palm
			_box(n, Vector3(0.030, 0.0004, 0.012), Vector3.ZERO, Color(0.24, 0.20, 0.10, 0.5))
		"note":                                          # plain paper, folded once, a corner lifting
			_box(n, Vector3(0.105, 0.0006, 0.074), Vector3(0, 0.0005, 0), Color(0.80, 0.76, 0.68))
			_box(n, Vector3(0.105, 0.0006, 0.074), Vector3(0, 0.0060, 0.0004), Color(0.90, 0.87, 0.79), Vector3(-0.145, 0, 0))
		"hundred":                                       # Mr. Dean's hundred-dollar bill, from Andy's own picture (tools/splat/rooms: "print")
			_bill(n)
		"calling_card", "calling_card_back":                 # Mr. D. Dean. Plain stock, nothing embossed
			_box(n, Vector3(0.089, 0.051, 0.0007), Vector3.ZERO, Color(0.90, 0.87, 0.80))
			for l: Array in [] if id.begins_with("calling_card_b") else [["Mr. D. Dean", 0.0082, 0.0105, 0], ["555-0142", 0.0048, -0.0005, 0], ["Consulting. Dispute resolution", 0.0040, -0.0095, 1], ["and legacy planning.", 0.0040, -0.0147, 1]]:
				var t := Label3D.new()
				t.text = l[0]
				t.font = load(["res://resources/fonts/Literata-Variable.ttf", "res://resources/fonts/Literata-Italic-Variable.ttf"][l[3]])
				t.font_size = 96
				t.outline_size = 0
				t.pixel_size = float(l[1]) / 96.0
				t.modulate = Color(0.09, 0.07, 0.06)
				t.position = Vector3(-0.0045, l[2], 0.0006)      # a little left: whoever reads it has a thumb on the right
				t.double_sided = false
				t.render_priority = 5
				t.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				n.add_child(t)
		"lighter", "lighter_lit":         # brass, its lid shut, or thrown back and burning
			_case(n, Vector3(0.0125, 0.038, 0.037), 0.0022, Transform3D(Basis.IDENTITY, Vector3(0, -0.008, 0)))
			_round(n, 0.0013, 0.0013, 0.026, Vector3(0, 0.0112, 0.0190), Color(0.50, 0.35, 0.15), Vector3(0, 0, PI / 2))      # its hinge
			(n.get_child(n.get_child_count() - 1) as Node3D).scale = Vector3(1, 0.44, 1)
			var lid := Transform3D(Basis.IDENTITY, Vector3(0, 0.0112, 0.0190))
			if id.get_slice("#", 0) == "lighter":
				_case(n, Vector3(0.0125, 0.0175, 0.037), 0.0022, Transform3D(Basis.IDENTITY, Vector3(0, 0.0200, 0)))
			else:
				lid.basis = Basis(Vector3(1, 0, 0), 2.05)                    # thrown back on it, and hollow
				_case(n, Vector3(0.0125, 0.0175, 0.037), 0.0022, lid * Transform3D(Basis.IDENTITY, Vector3(0, 0.0088, -0.0190)))
				_box(n, Vector3(0.0102, 0.0006, 0.0340), lid * Vector3(0, -0.0001, -0.0190), Color(0.035, 0.022, 0.012), Vector3(2.05, 0, 0))
				_case(n, Vector3(0.0088, 0.0150, 0.0170), 0.0030, Transform3D(Basis.IDENTITY, Vector3(0, 0.0165, 0.004)), Vector3(0.62, 0.60, 0.56), 1.0)      # the wind guard
				_box(n, Vector3(0.0056, 0.0006, 0.0125), Vector3(0, 0.0240, 0.004), Color(0.03, 0.025, 0.02))
				_round(n, 0.0038, 0.0038, 0.0052, Vector3(0, 0.0165, -0.0098), Color(0.30, 0.28, 0.26), Vector3(0, 0, PI / 2))      # the wheel
				var f := MeshInstance3D.new()      # the flame: a small leaf of light that always faces the lens
				var q := QuadMesh.new()
				q.size = Vector2(0.030, 0.068)
				q.center_offset = Vector3(0, 0.034, 0)
				f.mesh = q
				var fm := ShaderMaterial.new()
				fm.shader = load("res://assets/shaders/lighter_flame.gdshader")
				fm.render_priority = 6
				f.material_override = fm
				f.position = Vector3(0, 0.0225, 0.004)
				n.add_child(f)
				var glow := OmniLight3D.new()
				glow.light_color = Color(1.0, 0.62, 0.26)
				glow.light_energy = 0.16
				glow.omni_range = 0.7
				glow.position = Vector3(0, 0.045, 0.004)
				n.add_child(glow)
		"car_lamps":                     # what a car shows of itself in the rain at night; ahead is -z
			for x: float in [-0.70, 0.70]:
				_shine(n, Vector3(x, 0.66, 2.12), Color(1.0, 0.10, 0.045), 0.55)
				_shine(n, Vector3(x, 0.66, 2.13), Color(1.0, 0.12, 0.05), 0.95).set_meta("brake", true)
				_shine(n, Vector3(x * 0.70, 0.62, 2.13), Color(0.95, 0.93, 0.86), 0.42).set_meta("back", true)
				_shine(n, Vector3(x * 0.95, 0.66, -2.14), Color(1.0, 0.90, 0.66), 1.1)
			var dark := _pool(n, Vector3(0, 0.022, 0), Vector2(3.0, 5.6), Color(0, 0, 0, 0.9))      # its own shadow goes with it
			var dm := dark.material_override as StandardMaterial3D
			dm.blend_mode = BaseMaterial3D.BLEND_MODE_MIX
			dm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			dm.render_priority = 1
			(dm.albedo_texture as GradientTexture2D).gradient.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.9), Color(1, 1, 1, 0.55), Color(1, 1, 1, 0)])
			_pool(n, Vector3(0, 0.03, 3.5), Vector2(3.2, 3.6), Color(0.42, 0.035, 0.015))
			_pool(n, Vector3(0, 0.032, 3.2), Vector2(2.6, 2.8), Color(0.20, 0.19, 0.17)).set_meta("back", true)
			_pool(n, Vector3(0, 0.034, -5.6), Vector2(4.6, 8.0), Color(0.50, 0.40, 0.25))
		"light":                         # a little of the lamp for what is held near the lens
			var l := OmniLight3D.new()
			l.light_color = Color(1.0, 0.74, 0.46)
			l.light_energy = 0.9
			l.omni_range = 1.1
			n.add_child(l)
		"sams_picture":                   # the print from the Walgreens on Fifth, in the corner of Diego's mirror
			_picture(n, "res://assets/art/hero/sam_photo_diego_brown.png", Vector2(0.087, 0.140), 0.0035, Color(0.60, 0.50, 0.41), 0.93)
		"diegos_calendar":                # Diego's calendar: crossed off up to the day he stopped
			_picture(n, "res://assets/art/hero/calendar_diego.png", Vector2(0.405, 0.720), 0.0, Color(0.56, 0.45, 0.36), 1.0)
		"diegos_glass":                   # a real glass, a finger of water in it, Andy's painted one half seen over it
			_painted_glass(n, "res://assets/art/hero/glass_diego.png", 0.0270, 0.0345, 0.108, 0.030)
		"paper":                          # a sheet of photographic paper, nothing on it yet
			_sheet(n, Vector2(0.254, 0.203), null, Color(0.47, 0.19, 0.155))
		"first_print":                    # what came up on it: Andy's picture of the print in the tray, taken out of the picture and laid flat
			_sheet(n, Vector2(0.254, 0.203), "res://assets/art/hero/darkroom_print.png", Color(1.35, 1.30, 1.25))
		"clothespin":
			for side: float in [-1.0, 1.0]:
				_box(n, Vector3(0.0085, 0.058, 0.0052), Vector3(0, 0, 0.0036 * side), Color(0.62, 0.42, 0.24), Vector3(0.05 * side, 0, 0))
			_round(n, 0.0036, 0.0036, 0.0105, Vector3(0, 0.004, 0), Color(0.45, 0.43, 0.42), Vector3(0, 0, PI * 0.5))
		"pen":
			_round(n, 0.0037, 0.004, 0.121, Vector3(0, 0.007, 0), Color(0.07, 0.07, 0.10))
			_round(n, 0.0006, 0.0036, 0.014, Vector3(0, -0.0605, 0), Color(0.30, 0.29, 0.30))      # its point
		"tape_recorder":                  # Elicia's: a flat portable, a cassette turning under its window, one red lamp
			_box(n, Vector3(0.132, 0.036, 0.236), Vector3(0, 0.018, 0), Color(0.075, 0.073, 0.078))
			_box(n, Vector3(0.124, 0.004, 0.228), Vector3(0, 0.037, 0), Color(0.33, 0.325, 0.31))
			for i in 11:                       # the grille its small speaker looks out of
				_box(n, Vector3(0.088, 0.0016, 0.0030), Vector3(-0.010, 0.0396, -0.100 + 0.0068 * i), Color(0.05, 0.05, 0.055))
			_box(n, Vector3(0.110, 0.0020, 0.074), Vector3(0, 0.0396, 0.022), Color(0.055, 0.052, 0.055))      # the lid, and what is under its window
			_box(n, Vector3(0.096, 0.0012, 0.052), Vector3(0, 0.0410, 0.022), Color(0.80, 0.74, 0.60))
			_box(n, Vector3(0.060, 0.0010, 0.016), Vector3(0, 0.0420, 0.022), Color(0.10, 0.065, 0.05))
			for side: float in [-1.0, 1.0]:
				_round(n, 0.0068, 0.0068, 0.0012, Vector3(0.0205 * side, 0.0426, 0.022), Color(0.88, 0.85, 0.78))
				_round(n, 0.0030, 0.0030, 0.0014, Vector3(0.0205 * side, 0.0429, 0.022), Color(0.10, 0.09, 0.09))
			for i in 5:                        # its keys, one of them down
				_box(n, Vector3(0.0195, 0.009 if i != 3 else 0.005, 0.021), Vector3(-0.0460 + 0.0225 * i, 0.0420 if i != 3 else 0.0395, 0.092), Color(0.60, 0.16, 0.12) if i == 0 else Color(0.62, 0.61, 0.58))
			_lamp(n, Vector3(0.052, 0.0405, -0.066), Color(1.0, 0.16, 0.10), 2)
		"bills":                                         # his two hundreds, one pushed half under the other, each with its own curl
			for b: Array in [[Vector3(0, 0, 0), 0.34], [Vector3(0.026, 0.0035, 0.016), 0.10]]:
				var bill := Node3D.new()
				bill.position = b[0]
				bill.rotation.y = b[1]
				n.add_child(bill)
				_bill(bill)
	return n


const GLASS := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform sampler2D behind : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform sampler2D paint : source_color, filter_linear_mipmap, repeat_disable;
uniform float tall;
uniform float water;
uniform float much = 0.62;                     // of the painted glass, over what is seen through it
varying float up;
void vertex() { up = VERTEX.y; }
void fragment() {
	vec3 n = normalize(NORMAL);
	if (!FRONT_FACING) n = -n;
	float edge = pow(1.0 - abs(n.z), 2.2);
	float wet = smoothstep(water + 0.0006, water - 0.0006, up);
	float size = 0.5 * PROJECTION_MATRIX[1][1] * 0.034 / max(-VERTEX.z, 0.05);        // its half width on the screen
	vec2 by = vec2(n.x * VIEWPORT_SIZE.y / VIEWPORT_SIZE.x, -n.y) * size;
	vec2 look = SCREEN_UV - by * mix(0.16 + 0.5 * edge, 1.35, wet);                     // water in a round glass turns what is behind it about
	vec3 r = textureLod(behind, clamp(look, 0.001, 0.999), 0.0).rgb;
	r *= mix(vec3(0.97, 0.98, 0.96), vec3(0.62, 0.60, 0.55), edge * 0.8);
	vec3 art = texture(paint, vec2(n.x * 0.49 + 0.5, 1.0 - clamp(up / tall, 0.0, 1.0))).rgb;
	float line = exp(-pow((up - water) / 0.0011, 2.0)) * 0.35;
	r = mix(r, art, much * (0.75 + 0.25 * edge));
	r += vec3(1.0, 0.86, 0.66) * (line + 0.16 * edge * smoothstep(0.1, 0.8, n.x) + 0.22 * exp(-pow((n.x + 0.62) / 0.07, 2.0)) * (0.5 + 0.5 * wet));
	ALBEDO = r;
	ALPHA = 1.0;
}
"""


## a tumbler that is seen through: "low" and "high" its half widths, how tall, how high the water stands
static func _painted_glass(n: Node3D, art: String, low: float, high: float, tall: float, water: float) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ring := 40
	var rise := 14
	for k in rise:
		for i in ring:
			for c: Vector2i in [Vector2i(0, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(1, 0)]:
				var a := TAU * float(i + c.x) / ring
				var h := tall * float(k + c.y) / rise
				var wide := lerpf(low, high, h / tall)
				st.set_normal(Vector3(cos(a), -(high - low) / tall, sin(a)).normalized())
				st.add_vertex(Vector3(cos(a) * wide, h, sin(a) * wide))
	var look := ShaderMaterial.new()
	look.shader = Shader.new()
	look.shader.code = GLASS
	look.set_shader_parameter("tall", tall)
	look.set_shader_parameter("water", water)
	if has_art(art):
		look.set_shader_parameter("paint", with_mips(art))
	else:
		look.set_shader_parameter("much", 0.0)
	look.render_priority = 3
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = look
	n.add_child(m)
	var rim := TorusMesh.new()                         # the lip and the thick foot catch the light
	rim.inner_radius = high - 0.0011
	rim.outer_radius = high + 0.0004
	rim.rings = 48
	rim.ring_segments = 6
	var lit := StandardMaterial3D.new()
	lit.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	lit.albedo_color = Color(0.93, 0.82, 0.68, 0.55)
	lit.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	lit.render_priority = 4
	for y: float in [tall, water]:
		var t := MeshInstance3D.new()
		t.mesh = rim
		t.material_override = lit
		t.position.y = y
		var s := 1.0 if y == tall else lerpf(low, high, y / tall) / high * 0.97
		t.scale = Vector3(s, 0.6, s)
		n.add_child(t)

## one of Andy's own pictures as a flat thing in the room, in the room's light ("tint"); nothing at all on a machine that doesn't have the picture. It faces +z; "edge" is its paper border, "of" how much of the picture's width shows
static func _picture(n: Node3D, art: String, size: Vector2, edge: float, tint: Color, of: float) -> void:
	if not has_art(art): return
	var face := QuadMesh.new(); face.size = size
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.albedo_texture = with_mips(art); look.albedo_color = tint
	look.uv1_scale = Vector3(of, 1, 1); look.uv1_offset = Vector3((1 - of) / 2, 0, 0)
	look.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var m := MeshInstance3D.new(); m.mesh = face; m.material_override = look; n.add_child(m)
	if edge > 0: _box(n, Vector3(size.x + edge * 2, size.y + edge * 2, 0.0006), Vector3(0, 0, -0.0006), tint * 0.72)


static func _box(to: Node3D, size: Vector3, at: Vector3, color: Color, turned := Vector3.ZERO) -> void:
	var b := BoxMesh.new()
	b.size = size
	_piece(to, b, at, color, turned)


## a small case with its edges rounded off, of a metal that mirrors the room (brass.gdshader)
static func _case(to: Node3D, size: Vector3, soft: float, at: Transform3D, metal := Vector3(0.92, 0.57, 0.18), holes := 0.0) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rows := []
	for i in 5: rows.append([-PI / 2 + PI / 8 * i, -size.y / 2 + soft])
	for i in 5: rows.append([PI / 8 * i, size.y / 2 - soft])
	var spot := func(i: int, k: int) -> void:
		var a := (floorf(k / 5.0) + (k % 5) / 4.0) * PI / 2
		var up: float = rows[i][0]
		var n := Vector3(cos(a) * cos(up), sin(up), sin(a) * cos(up))
		var q := int(k / 5.0) % 4
		var c := Vector3((size.x / 2 - soft) * (1.0 if q == 0 or q == 3 else -1.0), rows[i][1], (size.z / 2 - soft) * (1.0 if q < 2 else -1.0))
		st.set_normal(n)
		st.add_vertex(c + n * soft)
	for i in rows.size() - 1:
		for k in 20:
			for c: Vector2i in [Vector2i(0, 0), Vector2i(1, 1), Vector2i(0, 1), Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1)]:
				spot.call(i + c.x, (k + c.y) % 20)
	for i: int in [0, rows.size() - 1]:
		for k in range(1, 19):
			for c: int in ([0, k, k + 1] if i == 0 else [0, k + 1, k]):
				spot.call(i, c)
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/brass.gdshader")
	look.set_shader_parameter("metal", metal)
	look.set_shader_parameter("holes", holes)
	look.render_priority = 3
	m.material_override = look
	m.transform = at
	to.add_child(m)


## many small boxes of one color, as one thing to draw: each a place with its size in it
static func _heap(to: Node3D, boxes: Array, color: Color, lit := false) -> void:
	var one := BoxMesh.new()
	var st := SurfaceTool.new()
	for t: Transform3D in boxes:
		st.append_from(one, 0, t)
	_piece(to, st.commit(), Vector3.ZERO, color, Vector3.ZERO)
	if lit:
		((to.get_child(to.get_child_count() - 1) as MeshInstance3D).material_override as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED


# a line of a pen, for _heap
static func _stroke(to: Array, a: Vector3, b: Vector3, wide: float) -> void:
	var turned := Basis(Vector3(0, 0, 1), atan2(b.y - a.y, b.x - a.x))
	to.append(Transform3D(turned * Basis.IDENTITY.scaled(Vector3(a.distance_to(b) + wide * 0.6, wide, 0.0004)), (a + b) * 0.5))


## a thing that gives its own light
static func _glow(to: Node3D, size: Vector3, at: Vector3, color: Color) -> void:
	_box(to, size, at, color)
	var m := (to.get_child(to.get_child_count() - 1) as MeshInstance3D).material_override as StandardMaterial3D
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED


## a small lamp that blinks in its own time
static func _lamp(to: Node3D, at: Vector3, color: Color, i: int) -> void:
	_box(to, Vector3(0.0085, 0.0085, 0.004), at, color)
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = "shader_type spatial; render_mode unshaded, fog_disabled; uniform vec3 c; uniform float i; float h(float n) { return fract(sin(n * 91.3) * 4745.3); } void fragment() { float s = step(0.42, h(floor(TIME * (1.1 + 2.3 * h(i + 3.0)) + i * 5.0) + i * 17.0)); ALBEDO = c * mix(0.10, 1.15, s); }"
	m.set_shader_parameter("c", Vector3(color.r, color.g, color.b))
	m.set_shader_parameter("i", float(i))
	(to.get_child(to.get_child_count() - 1) as MeshInstance3D).material_override = m


static func _round(to: Node3D, low: float, high: float, tall: float, at: Vector3, color: Color, turned := Vector3.ZERO) -> void:
	var c := CylinderMesh.new()
	c.bottom_radius = low
	c.top_radius = high
	c.height = tall
	c.radial_segments = 28
	c.rings = 1
	_piece(to, c, at, color, turned)


## a thing turned on a wheel: its outline from the foot up, as (how far out, how high)
static func _turned(to: Node3D, line: Array, color: Color) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	for i in line.size() - 1:
		for k in 32:
			var a: Vector2 = line[i]
			var b: Vector2 = line[i + 1]
			var c := Vector2.from_angle(TAU * k / 32.0)
			var d := Vector2.from_angle(TAU * (k + 1) / 32.0)
			for q: Array in [[a, c], [b, d], [b, c], [a, c], [a, d], [b, d]]:
				st.add_vertex(Vector3(q[1].x * q[0].x, q[0].y, q[1].y * q[0].x))
	st.generate_normals()
	_piece(to, st.commit(), Vector3.ZERO, color, Vector3.ZERO)


## a fold of paper: narrow where it starts, round and turned up where it ends, with the crease it was given down its middle
static func _petal(to: Node3D, wide: float, long: float, cup: float, at: Vector3, color: Color, turned: Vector3) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var spot := func(u: float, v: float) -> Vector3:
		var w := wide * (0.30 + 0.70 * sin(minf(v * 1.25, 1.0) * PI * 0.5)) * sqrt(maxf(0.0, 1.0 - pow(maxf(0.0, v - 0.72) / 0.30, 2.0)))
		return Vector3((u - 0.5) * w, long * (cup * 0.55 * v * v + 0.10 * absf(u - 0.5)), v * long * (1.0 - 0.22 * cup * v))
	for i in 6:
		for j in 8:
			for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
				st.add_vertex(spot.call((i + c.x) / 6.0, (j + c.y) / 8.0))
	st.generate_normals()
	_piece(to, st.commit(), at, color, turned)
	((to.get_child(to.get_child_count() - 1) as MeshInstance3D).material_override as StandardMaterial3D).cull_mode = BaseMaterial3D.CULL_DISABLED


## the ear of a cup
## blown and cut: a turned shape from its rings ([radius, height]), see-through (cut_glass.gdshader)
static func _glass(to: Node3D, rings: Array, level: float, cuts: float, sides: int) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var square := sides == 4
	var round_ := 48 if square else sides
	var spot := func(i: int, k: int) -> Vector3:
		var a := TAU * i / round_
		var r := float(rings[k][0])
		if square:                                   # a square with its corners taken off
			var c := cos(a)
			var s := sin(a)
			r *= pow(pow(absf(c), 7.0) + pow(absf(s), 7.0), -1.0 / 7.0)
			return Vector3(c * r, float(rings[k][1]), s * r)
		return Vector3(cos(a) * r, float(rings[k][1]), sin(a) * r)
	for k in rings.size() - 1:
		st.set_smooth_group(k if square else 0)
		for i in round_:
			for c: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(0, 1)]:
				st.add_vertex(spot.call(i + c.x, k + c.y))
	st.generate_normals()
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var m := ShaderMaterial.new()
	m.shader = load("res://assets/shaders/cut_glass.gdshader")
	m.set_shader_parameter("level", level)
	m.set_shader_parameter("low", float(rings[0][1]))
	m.set_shader_parameter("high", float(rings[-1][1]))
	m.set_shader_parameter("cuts", cuts)
	m.set_shader_parameter("wide", float(rings[1][0]))
	m.set_shader_parameter("brim", float(rings[-2][1]) if sides == 4 else float(rings[-1][1]))
	m.render_priority = 7
	mi.material_override = m
	to.add_child(mi)
	var behind := MeshInstance3D.new()                # the far wall, seen through the near one
	behind.mesh = mi.mesh
	var m2 := m.duplicate() as ShaderMaterial
	m2.shader = Shader.new()
	m2.shader.code = m.shader.code.replace("cull_back, depth_draw_always", "cull_front, depth_draw_never")
	m2.render_priority = 6
	behind.material_override = m2
	to.add_child(behind)


## the dark a small thing leaves right under it on a table, and the light a drink throws beside it; only while it stands there
static func _stands(to: Node3D, low: float, wide: float, glow: Color) -> void:
	var under := Node3D.new()
	under.name = "stands"
	to.add_child(under)
	for l: Array in [[Color(0, 0, 0, 0.85), wide * 4.0, Vector3.ZERO, 4], [glow, wide * 3.0, Vector3(wide * 0.9, 0.0005, wide * 0.55), 5]]:
		var g := GradientTexture2D.new()
		g.width = 64
		g.height = 64
		g.fill = GradientTexture2D.FILL_RADIAL
		g.fill_from = Vector2(0.5, 0.5)
		g.fill_to = Vector2(1.0, 0.5)
		g.gradient = Gradient.new()
		var c: Color = l[0]
		g.gradient.offsets = PackedFloat32Array([0.0, 0.62, 1.0])
		g.gradient.colors = PackedColorArray([c, Color(c.r, c.g, c.b, c.a * 0.55), Color(c.r, c.g, c.b, 0.0)])
		var q := PlaneMesh.new()
		q.size = Vector2(l[1], l[1])
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.albedo_texture = g
		m.render_priority = l[3]
		m.no_depth_test = false
		if l[3] == 5:
			m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		var mi := MeshInstance3D.new()
		mi.mesh = q
		mi.material_override = m
		mi.position = Vector3(0, low + 0.002, 0) + (l[2] as Vector3)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		under.add_child(mi)


static func _ring(to: Node3D, inner: float, outer: float, at: Vector3, color: Color) -> void:
	var t := TorusMesh.new()
	t.inner_radius = inner
	t.outer_radius = outer
	t.rings = 20
	t.ring_segments = 8
	_piece(to, t, at, color, Vector3(PI * 0.5, 0, 0))


static func _piece(to: Node3D, mesh: Mesh, at: Vector3, color: Color, turned: Vector3) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = 0.9
	m.metallic_specular = 0.2
	m.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA          # drawn after the brush, with the people
	m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_ALWAYS
	m.render_priority = 3
	mi.material_override = m
	mi.position = at
	mi.rotation = turned
	to.add_child(mi)


## a lamp seen from where the light goes: a soft round glare
static func _shine(to: Node3D, at: Vector3, color: Color, wide: float) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2.ONE * wide
	mi.mesh = q
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	m.albedo_color = color
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(1.0, 0.5)
	g.gradient = Gradient.new()
	g.gradient.offsets = PackedFloat32Array([0.0, 0.16, 0.45, 1.0])
	g.gradient.colors = PackedColorArray([Color(1, 1, 1, 1), Color(0.8, 0.8, 0.8, 1), Color(0.14, 0.14, 0.14, 1), Color(0, 0, 0, 1)])
	m.albedo_texture = g
	m.render_priority = 5
	mi.material_override = m
	mi.position = at
	to.add_child(mi)
	return mi


## light lying on wet ground
static func _pool(to: Node3D, at: Vector3, wide: Vector2, color: Color) -> MeshInstance3D:
	var mi := _shine(to, at, color, 1.0)
	(mi.mesh as QuadMesh).size = wide
	(mi.material_override as StandardMaterial3D).billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED
	(mi.material_override as StandardMaterial3D).cull_mode = BaseMaterial3D.CULL_DISABLED
	((mi.material_override as StandardMaterial3D).albedo_texture as GradientTexture2D).gradient.colors = PackedColorArray([Color(1, 1, 1, 1), Color(0.75, 0.75, 0.75, 1), Color(0.25, 0.25, 0.25, 1), Color(0, 0, 0, 1)])
	mi.rotation.x = -PI * 0.5
	return mi


## the bill lies a little curled; without its picture (it never goes into the repo) it is a green note like any other
static func _bill(n: Node3D) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 24 * 8:
		for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
			var uv := (Vector2(i % 24, i / 24) + c) / Vector2(24, 8)
			st.set_uv(uv)
			st.set_smooth_group(0)
			st.add_vertex(Vector3((uv.x - 0.5) * 0.156, 0.0006 + 0.010 * pow(absf(uv.x - 0.5) * 2.0, 2.6) + 0.0012 * sin(uv.x * 7.0 + uv.y * 2.0), (uv.y - 0.5) * 0.0663))
	st.generate_normals()
	_piece(n, st.commit(), Vector3.ZERO, Color(0.42, 0.48, 0.36), Vector3.ZERO)
	var paper := (n.get_child(0) as MeshInstance3D).material_override as StandardMaterial3D
	paper.cull_mode = BaseMaterial3D.CULL_DISABLED
	var pic := Image.new()
	if FileAccess.file_exists("res://assets/3d/splats/hundred_dollar_bill.webp") and pic.load("res://assets/3d/splats/hundred_dollar_bill.webp") == OK:
		pic.generate_mipmaps()
		paper.albedo_texture = ImageTexture.create_from_image(pic)
		paper.albedo_color = Color(0.92, 0.88, 0.80)
		paper.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC


## a sheet of paper that isn't quite flat, its face to +z; with a picture, the four corners of it there (clockwise from the top left)
static func _sheet(n: Node3D, size: Vector2, picture: Variant, tone: Color, corners: Array = [], whole := Vector2.ONE) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var h := _corner_map(corners, whole) if not corners.is_empty() else []
	const NX := 14
	const NY := 10
	for i in NX * NY:
		for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
			var uv := (Vector2(i % NX, i / NX) + c) / Vector2(NX, NY)
			var bend := 0.006 * sin(uv.x * PI) + 0.010 * pow(uv.y, 3.0) * (uv.x - 0.35)
			var w := 1.0
			var at := uv
			if not h.is_empty():
				w = h[6] * uv.x + h[7] * uv.y + 1.0
				at = Vector2(h[0] * uv.x + h[1] * uv.y + h[2], h[3] * uv.x + h[4] * uv.y + h[5]) / w
			st.set_uv(at)
			st.set_smooth_group(0)
			st.add_vertex(Vector3((uv.x - 0.5) * size.x, (0.5 - uv.y) * size.y, bend))
	st.generate_normals()
	_piece(n, st.commit(), Vector3.ZERO, tone, Vector3.ZERO)
	var m := (n.get_child(n.get_child_count() - 1) as MeshInstance3D).material_override as StandardMaterial3D
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED          # both are the color of paper in the red light already
	if picture != null and ResourceLoader.exists(String(picture)):
		m.albedo_texture = load(String(picture))


## a flat thing that stands in the room as it is painted: a table's top, a keyboard. {"size": [wide, high, deep], "paint": its top from over it, "tone", "soft": how far out of focus}
const SLAB := """
shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;
uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 tone : source_color = vec3(1.0);
uniform float soft = 0.0;
uniform vec3 size;
varying vec3 at;
varying vec3 way;
void vertex() { at = VERTEX / size + 0.5; way = NORMAL; }
void fragment() {
	vec3 c = soft > 0.0 ? textureLod(paint, at.xz, soft).rgb : texture(paint, at.xz).rgb;
	ALBEDO = c * tone * (way.y > 0.5 ? 1.0 : 0.42);
}
"""


const LIT := """
shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled, cull_disabled;
uniform vec3 tone = vec3(1.0);
varying vec3 at;
float knot(vec3 p) { return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
float blot(vec3 p) {
	vec3 i = floor(p);
	vec3 f = smoothstep(0.0, 1.0, fract(p));
	return mix(mix(mix(knot(i), knot(i + vec3(1, 0, 0)), f.x), mix(knot(i + vec3(0, 1, 0)), knot(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(knot(i + vec3(0, 0, 1)), knot(i + vec3(1, 0, 1)), f.x), mix(knot(i + vec3(0, 1, 1)), knot(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() { at = VERTEX; }
void fragment() {
	float worn = blot(at * vec3(60.0, 90.0, 60.0)) * 0.6 + blot(at * vec3(170.0, 210.0, 170.0)) * 0.4;
	ALBEDO = COLOR.rgb * (0.93 + 0.14 * worn) * tone;
}
"""


static func slab(c: Dictionary) -> Node3D:
	var n := Node3D.new()
	if c.has("model"):                          # a thing made whole, its light already in its color (the front of a van)
		if ResourceLoader.exists(String(c["model"])):
			var whole := (load(String(c["model"])) as PackedScene).instantiate() as Node3D
			var lit := ShaderMaterial.new()
			lit.shader = Shader.new()
			lit.shader.code = LIT
			var tint: Array = c.get("tone", [1, 1, 1])
			lit.set_shader_parameter("tone", Vector3(tint[0], tint[1], tint[2]))
			for m_: Node in whole.find_children("*", "MeshInstance3D", true, false):
				(m_ as MeshInstance3D).material_override = lit
			n.add_child(whole)
		return n
	var mi := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(c["size"][0], c["size"][1], c["size"][2])
	mi.mesh = box
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = SLAB
	m.set_shader_parameter("size", box.size)
	m.set_shader_parameter("soft", float(c.get("soft", 0.0)))
	var t: Array = c.get("tone", [1, 1, 1])
	m.set_shader_parameter("tone", Color(t[0], t[1], t[2]))
	if ResourceLoader.exists(String(c["paint"])):
		m.set_shader_parameter("paint", with_mips(String(c["paint"])))
	else:
		n.visible = false
	mi.material_override = m
	n.add_child(mi)
	return n


## a picture with its smaller copies, whatever way this machine's Godot read it in: a soft or a far one shimmers without them
static func with_mips(path: String) -> Texture2D:
	var t: Texture2D = load(path) as Texture2D if ResourceLoader.exists(path) else null
	var pic: Image = t.get_image() if t != null else (Image.load_from_file(path) if FileAccess.file_exists(path) else null)
	if pic == null or (t != null and pic.has_mipmaps()): return t
	if pic.is_compressed(): pic.decompress()
	pic.generate_mipmaps()
	return ImageTexture.create_from_image(pic)


## is it here? A picture that came from the Drive since the game was last opened in the editor is, though it has not been taken in yet
static func has_art(path: String) -> bool:
	return ResourceLoader.exists(path) or FileAccess.file_exists(path)


## the plane that takes the unit square to four points of a picture
static func _corner_map(p: Array, whole: Vector2) -> Array:
	var a: Vector2 = p[0] / whole
	var b: Vector2 = p[1] / whole
	var c: Vector2 = p[2] / whole
	var d: Vector2 = p[3] / whole
	var s := a - b + c - d
	var u := b - c
	var v := d - c
	var k := u.x * v.y - v.x * u.y
	var g := (s.x * v.y - v.x * s.y) / k
	var h := (u.x * s.y - s.x * u.y) / k
	return [b.x - a.x + g * b.x, d.x - a.x + h * d.x, a.x, b.y - a.y + g * b.y, d.y - a.y + h * d.y, a.y, g, h]
