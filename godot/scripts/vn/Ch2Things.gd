extends "res://scripts/vn/Ch1Things.gd"
## Ch2Things — what people handle in Planned Community's second chapter (draft 1, 2027-01-01): the coffees, the twenty, the Powerades, the prints in
## their bag, Labyrinths and its envelope, Maya's bicycle, the doors people go through. StageProps.make() asks here first for the names it lists.

const LIST2 := ["iced_coffee", "twenty", "ten", "three_ones", "powerade", "powerade_half", "powerade_flat", "paper_bag", "print_1", "print_2", "print_3", "prints", "spatula", "patty", "bun_plate",
	"labyrinths", "envelope_plain", "hal_book", "hal_book_shut", "maya_bike", "bindery_door", "bindery_bell", "swing_door", "screen_door", "thermos", "wrist_brace", "apron_over", "pretzels", "snickers", "receipt", "kwik_rag",
	"dinner_plate", "dinner_plate_half", "fork", "spoon_wood", "ben_phone", "ben_phone_print", "sam_ch2_diego", "sam_ch2_maya", "sam_ch2_maya_2", "sam_ch2_maya_3", "sam_ch2_sent", "sam_ch2_graciela", "sam_ch2_typing", "jesse_phone",
	"thinkpad_idle", "thinkpad_night", "thinkpad_night_2", "chief_phone", "crow", "small_press", "love_rockets", "key_ring", "car_keys", "truck_plate", "ben_truck", "maya_map", "convex_mirror", "sam_ch2_sedan", "cooler_glass", "nook_news", "nook_storm", "bean_pan", "sam_ch2_maya_4", "panel_door", "bed_lamp", "bed_lamp_off", "caldwell_photos", "chief_laptop", "chief_laptop_folder", "thermometer", "skip_form", "skip_form_done", "jesse_you_up", "jesse_typing_1", "jesse_typing_2", "jesse_typing_3", "sam_you_up", "long_box", "sam_ch2_maya_2b"]
const WOOD := Color(0.20, 0.105, 0.055)
const BRASS := Color(0.62, 0.46, 0.20)

var _was := Vector3.INF


static func knows(id: String) -> bool:
	return id in LIST2


## what is written on something that stands: its x across, its -z up, its y out towards +z
func _upright(at: Vector3) -> Node3D:
	var n := Node3D.new()
	n.position = at
	n.rotation.x = PI * 0.5
	add_child(n)
	return n


static func make(id: String) -> Node3D:
	var n: Node3D = load("res://scripts/vn/Ch2Things.gd").new()
	n.set("kind", id)
	n.call("_build")
	return n


func _process(delta: float) -> void:
	super(delta)
	if kind == "maya_bike":                    # her wheels turn as far as she goes
		if _was != Vector3.INF:
			var far := (global_position - _was).dot(global_basis.z.normalized())
			for w: String in ["wheel_f", "wheel_r"]:
				(_parts[w] as Node3D).rotate_x(far / 0.33)
			(_parts["crank"] as Node3D).rotate_x(far / 0.33 / 2.4)
		_was = global_position
	elif kind == "convex_mirror":
		var eye: Camera3D = _parts["eye"]
		var seen := get_viewport().get_camera_3d() != null and get_viewport().get_camera_3d().is_position_in_frustum(global_position)
		(eye.get_parent() as SubViewport).render_target_update_mode = SubViewport.UPDATE_ALWAYS if seen else SubViewport.UPDATE_DISABLED      # the shop is drawn twice only where that shows
		eye.global_transform = Transform3D(global_basis.orthonormalized() * Basis(Vector3.UP, PI), global_position + global_basis.z.normalized() * 0.05)
		if eye.environment == null and get_viewport().get_camera_3d() != null:
			eye.environment = get_viewport().get_camera_3d().environment
			eye.attributes = get_viewport().get_camera_3d().attributes
	elif kind == "cooler_glass":
		_look_back()
	elif kind == "crow":
		var t := Time.get_ticks_msec() * 0.001
		for s: float in [-1.0, 1.0]:
			(_parts["wing%d" % int(s)] as Node3D).rotation.z = s * (0.12 + 0.55 * sin(t * 7.5))


func _clear(size: Vector3, at: Vector3, color: Color, to: Node3D = null) -> MeshInstance3D:
	var b := _box(size, at, color, Vector3.ZERO, to)
	var m := b.material_override as StandardMaterial3D
	m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	m.metallic_specular = 0.9
	m.roughness = 0.08
	m.render_priority = 5
	return b


func _picture(size: Vector2, at: Vector3, path: String, to: Node3D = null) -> MeshInstance3D:
	var tex: Texture2D = load(path) if ResourceLoader.exists(path) else null
	return _sheet(size, at, Color(1, 1, 1) if tex != null else Color(0.35, 0.35, 0.36), tex, to)


## blue, twenty ounces; "much" is how full it still is
func _bottle(much: float) -> void:
	_ground(0.066, 0.066, 0.7)
	var hue := Color(0.05, 0.26, 0.72)
	_lathe([[0.0, 0.003], [0.024, 0.0], [0.031, 0.006], [0.0325, 0.016], [0.0325, 0.050]], null, hue if much > 0.1 else Color(0.55, 0.66, 0.78, 0.5), true, 0.8)
	_lathe([[0.0325, 0.050], [0.0290, 0.066], [0.0325, 0.082], [0.0325, 0.104]], null, hue if much > 0.4 else Color(0.55, 0.66, 0.78, 0.5), true, 0.8)
	_lathe([[0.0330, 0.088], [0.0330, 0.150]], null, Color(0.03, 0.07, 0.24), true, 0.6)
	_lathe([[0.0325, 0.150], [0.0300, 0.166], [0.0190, 0.186], [0.0145, 0.192], [0.0145, 0.196]], null, hue if much > 0.9 else Color(0.55, 0.66, 0.78, 0.5), true, 0.8)
	_lathe([[0.0165, 0.194], [0.0170, 0.196], [0.0170, 0.210], [0.0150, 0.213], [0.0, 0.213]], null, Color(0.02, 0.05, 0.20), true, 0.4)
	for a in [0.0, PI]:
		var l := _words("POWERADE", Vector3(sin(a) * 0.0337, 0.127, cos(a) * 0.0337), 0.0135, Color(0.92, 0.95, 1.0), CAPS, 0.0, null, true)
		l.rotation = Vector3(0, a, 0)


func _print(n: int, at := Vector3.ZERO, turn := 0.0) -> void:      # eight by ten, its white edge; it lies, or is held face to +z by "slip"
	var p := Node3D.new()
	p.position = at
	p.rotation.y = turn
	add_child(p)
	_box(Vector3(0.254, 0.0007, 0.203), Vector3.ZERO, Color(0.90, 0.89, 0.86), Vector3.ZERO, p)
	_picture(Vector2(0.238, 0.187), Vector3(0, 0.0006, 0), "res://assets/3d/splats/v6_ch2_print_%d.png" % n, p)


func _leaf(w: float, h: float, thick: float, glass: Array, color: Color, rail := 0.10) -> void:      # a glazed door: 0 its hinge at the floor, it reaches to -x; glass: [[y0, y1], …]
	for x in [-rail * 0.5, -w + rail * 0.5]:
		_box(Vector3(rail, h, thick), Vector3(x, h * 0.5 + 0.01, 0), color)
	var y := 0.0
	for g: Array in glass + [[h, h]]:
		if float(g[0]) - y > 0.004:
			_box(Vector3(w - 2 * rail, float(g[0]) - y, thick * 0.94), Vector3(-w * 0.5, (y + float(g[0])) * 0.5 + 0.01, 0), color.darkened(0.08))
		if g[1] > g[0]:
			_clear(Vector3(w - 2 * rail, float(g[1]) - float(g[0]), 0.006), Vector3(-w * 0.5, (float(g[0]) + float(g[1])) * 0.5 + 0.01, 0), Color(0.75, 0.85, 0.90, 0.10))
			for s in [-1.0, 1.0]:
				_box(Vector3(w - 2 * rail, 0.014, thick * 1.1), Vector3(-w * 0.5, float(g[0]) + 0.017, 0), color.lightened(0.05))
		y = float(g[1])


func _reader(shut: bool) -> void:             # a hardcover in cloth, gilt lines on it, no name of anybody's
	const CLOTH := Color(0.06, 0.16, 0.14)
	if shut:
		_box(Vector3(0.150, 0.004, 0.220), Vector3(0, 0.002, 0), CLOTH)
		_box(Vector3(0.142, 0.026, 0.212), Vector3(0.002, 0.017, 0), Color(0.86, 0.80, 0.68))
		_box(Vector3(0.150, 0.004, 0.220), Vector3(0, 0.032, 0), CLOTH)
		_box(Vector3(0.005, 0.034, 0.220), Vector3(-0.0755, 0.017, 0), CLOTH)
		_sheet(Vector2(0.100, 0.0012), Vector3(0, 0.0345, -0.060), BRASS)
		_sheet(Vector2(0.100, 0.0012), Vector3(0, 0.0345, 0.070), BRASS)
		return
	for s in [-1.0, 1.0]:                      # open, its pages to +z
		var n := Node3D.new()
		n.rotation.y = s * 0.26
		add_child(n)
		_box(Vector3(0.152, 0.224, 0.003), Vector3(s * 0.077, 0, -0.0135), CLOTH, Vector3.ZERO, n)
		for i in 4:
			_box(Vector3(0.143 - 0.002 * i, 0.212, 0.003), Vector3(s * (0.0725 - 0.001 * i), 0, -0.0105 + 0.0031 * i), Color(0.88, 0.83, 0.72).darkened(0.03 * (i % 2)), Vector3.ZERO, n)
		for i in 22:
			var w := 0.108 if i % 7 != 6 else 0.060
			_box(Vector3(w, 0.0016, 0.0002), Vector3(s * 0.073 - (0.108 - w) * 0.5, 0.084 - 0.0078 * i, 0.0009), Color(0.38, 0.34, 0.30), Vector3.ZERO, n)
	_box(Vector3(0.030, 0.224, 0.003), Vector3(0, 0, -0.016), CLOTH)
	for y in [0.080, -0.080]:
		_box(Vector3(0.026, 0.0016, 0.0005), Vector3(0, y, -0.0178), BRASS)


func _wheel(id: String, z: float) -> void:
	var w := Node3D.new()
	w.position = Vector3(0, 0.33, z)
	add_child(w)
	_parts[id] = w
	var t := TorusMesh.new()
	t.inner_radius = 0.300
	t.outer_radius = 0.332
	t.rings = 48
	t.ring_segments = 10
	_add(t, _mat(Color(0.035, 0.035, 0.038)), Vector3.ZERO, Vector3(0, 0, PI * 0.5), w)
	var r := TorusMesh.new()
	r.inner_radius = 0.288
	r.outer_radius = 0.304
	r.rings = 48
	r.ring_segments = 8
	_add(r, _mat(Color(0.60, 0.61, 0.62), null, 0.3, 0.8), Vector3.ZERO, Vector3(0, 0, PI * 0.5), w)
	_rod(0.018, 0.018, 0.070, Vector3.ZERO, Color(0.5, 0.5, 0.52), Vector3(0, 0, PI * 0.5), w, 0.3, 0.8)
	for i in 18:
		var a := TAU * i / 18.0
		_rod(0.0011, 0.0011, 0.290, Vector3(0.010 * (1 if i % 2 == 0 else -1), cos(a) * 0.145, sin(a) * 0.145), Color(0.62, 0.63, 0.65), Vector3(a, 0, 0), w, 0.3, 0.8)


func _bar(a: Vector3, b: Vector3, r: float, color: Color, to: Node3D = null) -> void:
	var m := _rod(r, r, a.distance_to(b), (a + b) * 0.5, color, Vector3.ZERO, to, 0.35, 0.6)
	var y := (b - a).normalized()
	var x := y.cross(Vector3(0.01, 0.02, 1.0)).normalized()
	m.basis = Basis(x, y, x.cross(y))


func _mirror() -> void:
	var v := SubViewport.new()
	v.size = Vector2i(900, 900)
	v.render_target_update_mode = SubViewport.UPDATE_WHEN_PARENT_VISIBLE
	v.msaa_3d = Viewport.MSAA_2X
	add_child(v)
	var c := Camera3D.new()
	c.fov = 96.0
	c.near = 0.12
	c.cull_mask = 0x7FFFF
	v.add_child(c)
	_parts["eye"] = c
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	const R := 0.30
	for i in 14:
		for k in 48:
			for q: Vector2i in [Vector2i(0, 0), Vector2i(1, 1), Vector2i(1, 0), Vector2i(0, 0), Vector2i(0, 1), Vector2i(1, 1)]:
				var f := (i + q.x) / 14.0
				var a := TAU * (k + q.y) / 48.0
				st.set_normal(Vector3(cos(a) * f * 0.5, sin(a) * f * 0.5, 1).normalized())
				var bent := f * (0.72 + 0.28 * f * f)      # what is at the edge is pressed together there
				st.set_uv(Vector2(0.5 - 0.5 * bent * cos(a), 0.5 - 0.5 * bent * sin(a)))      # left for right, as in any mirror
				st.add_vertex(Vector3(cos(a) * f * R, sin(a) * f * R, 0.085 * (1.0 - f * f) + 0.012))
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_texture = v.get_texture()
	m.albedo_color = Color(0.86, 0.88, 0.88)
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	_add(st.commit(), m)
	var ring := TorusMesh.new()
	ring.inner_radius = R - 0.006
	ring.outer_radius = R + 0.014
	_add(ring, _mat(Color(0.08, 0.08, 0.085), null), Vector3(0, 0, 0.010), Vector3(PI * 0.5, 0, 0))
	_rod(R, R, 0.008, Vector3(0, 0, 0.002), Color(0.07, 0.07, 0.075), Vector3(PI * 0.5, 0, 0))
	_bar(Vector3(0, 0.08, 0), Vector3(0, 0.16, -0.20), 0.012, Color(0.5, 0.5, 0.52))


const BACK_GLASS := """shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled;
uniform sampler2D back : source_color, filter_linear;
uniform float much = 0.46;
void fragment() {
	vec3 c = texture(back, vec2(1.0 - SCREEN_UV.x, SCREEN_UV.y)).rgb;
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	ALBEDO = c * (much + 0.4 * edge);
}"""


func _glass(size: Vector2) -> void:              # a real reflection: the same eye, as far behind the glass as it stands before it
	var v := SubViewport.new()
	v.size = Vector2i(1376, 576)
	v.render_target_update_mode = SubViewport.UPDATE_WHEN_PARENT_VISIBLE
	add_child(v)
	var c := Camera3D.new()
	c.cull_mask = 0x7FFFF
	v.add_child(c)
	_parts["eye"] = c
	_parts["view"] = v
	var q := QuadMesh.new()
	q.size = size
	var sh := Shader.new()
	sh.code = BACK_GLASS
	var m := ShaderMaterial.new()
	m.shader = sh
	m.set_shader_parameter("back", v.get_texture())
	var mi := MeshInstance3D.new()
	mi.mesh = q
	mi.material_override = m
	mi.layers = 1 << 18                          # it does not see itself
	c.cull_mask = 0x3FFFF
	add_child(mi)


func _look_back() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var eye: Camera3D = _parts["eye"]
	var n := global_basis.z.normalized()
	var seen := false
	for x in 7:
		seen = seen or cam.is_position_in_frustum(to_global(Vector3(-2.5 + x * 0.83, 0, 0)))
	(_parts["view"] as SubViewport).render_target_update_mode = SubViewport.UPDATE_ALWAYS if seen else SubViewport.UPDATE_DISABLED
	if not seen:
		return
	var b := cam.global_basis
	var over := func(w: Vector3) -> Vector3: return w - 2.0 * w.dot(n) * n
	var d := (cam.global_position - global_position).dot(n)
	eye.global_transform = Transform3D(Basis(-(over.call(b.x) as Vector3), over.call(b.y), over.call(b.z)), cam.global_position - 2.0 * d * n)
	eye.fov = cam.fov
	eye.keep_aspect = cam.keep_aspect
	eye.near = clampf(d * 0.97, 0.05, 20.0)      # nothing of what is behind the glass
	eye.environment = cam.environment
	eye.attributes = cam.attributes
	var s: Vector2 = cam.get_viewport().get_visible_rect().size
	(_parts["view"] as SubViewport).size = Vector2i(1376, int(1376.0 * s.y / maxf(s.x, 1.0)))


func _bike() -> void:                          # green, secondhand, as it stands painted before The Bindery; it goes to +z, 0 on the ground between its wheels
	const GREEN := Color(0.07, 0.22, 0.13)
	_wheel("wheel_r", -0.51)
	_wheel("wheel_f", 0.51)
	var bb := Vector3(0, 0.30, -0.06)
	var seat := Vector3(0, 0.80, -0.20)
	var head := Vector3(0, 0.80, 0.36)
	_bar(bb, seat, 0.016, GREEN)
	_bar(bb, head - Vector3(0, 0.10, 0), 0.018, GREEN)
	_bar(seat - Vector3(0, 0.05, 0), head, 0.015, GREEN)
	_bar(head - Vector3(0, 0.14, -0.03), head + Vector3(0, 0.06, -0.015), 0.019, GREEN)
	for x in [-0.045, 0.045]:
		_bar(bb + Vector3(x * 0.5, 0, 0), Vector3(x, 0.33, -0.51), 0.009, GREEN)
		_bar(seat + Vector3(x * 0.4, -0.05, 0), Vector3(x, 0.33, -0.51), 0.008, GREEN)
		_bar(head + Vector3(x, -0.14, 0.035), Vector3(x, 0.33, 0.51), 0.010, GREEN)
	_bar(seat, seat + Vector3(0, 0.12, -0.02), 0.012, Color(0.6, 0.6, 0.62))
	_soft(Vector3(0.150, 0.050, 0.235), Vector3(0, 0.935, -0.215), Color(0.05, 0.045, 0.045))
	_bar(head + Vector3(0, 0.05, -0.015), Vector3(0, 0.965, 0.37), 0.012, Color(0.6, 0.6, 0.62))
	_tube([Vector3(-0.29, 0.990, 0.30), Vector3(-0.18, 0.985, 0.36), Vector3(0, 0.965, 0.39), Vector3(0.18, 0.985, 0.36), Vector3(0.29, 0.990, 0.30)], 0.011, 0.011, Color(0.6, 0.6, 0.62))
	for s in [-1.0, 1.0]:
		_bar(Vector3(s * 0.20, 0.987, 0.345), Vector3(s * 0.30, 0.990, 0.294), 0.0155, Color(0.05, 0.05, 0.05))
	_tube([Vector3(0.02, 0.97, 0.40), Vector3(0.03, 0.86, 0.47), Vector3(0.02, 0.66, 0.43)], 0.0025, 0.0025, Color(0.05, 0.05, 0.05))
	var c := Node3D.new()
	c.position = bb
	add_child(c)
	_parts["crank"] = c
	_rod(0.085, 0.085, 0.004, Vector3(-0.045, 0, 0), Color(0.45, 0.45, 0.47), Vector3(0, 0, PI * 0.5), c, 0.3, 0.8)
	for s in [-1.0, 1.0]:
		_bar(Vector3(s * 0.055, 0, 0), Vector3(s * 0.065, 0.165 * s, 0), 0.008, Color(0.5, 0.5, 0.52), c)
		_box(Vector3(0.090, 0.018, 0.070), Vector3(s * 0.115, 0.165 * s, 0), Color(0.06, 0.06, 0.06), Vector3.ZERO, c)
	_bar(Vector3(-0.045, 0.385, -0.06), Vector3(-0.045, 0.37, -0.51), 0.003, Color(0.15, 0.15, 0.15))
	_bar(Vector3(-0.045, 0.215, -0.06), Vector3(-0.045, 0.29, -0.51), 0.003, Color(0.15, 0.15, 0.15))
	_bar(Vector3(0.05, 0.28, -0.10), Vector3(0.09, 0.27, -0.38), 0.008, Color(0.3, 0.3, 0.32))


func _laptop_says(from: int, n: int, clock: String) -> void:      # the same machine as in chapter 1, other lines on it
	kind = "thinkpad"
	_thinkpad()
	var page: Node3D = _parts["page"]
	for c in page.get_children():
		if c is Label3D:
			page.remove_child(c)
			c.free()
	_words("F.T.", Vector3(-0.146, 0.0005, -0.0935), 0.0095, Color(0.80, 0.84, 0.88), MONO, 0.0, page, false, false)
	_words(clock, Vector3(0.118, 0.0005, -0.0935), 0.0085, Color(0.50, 0.54, 0.60), MONO, 0.0, page, false, false)
	var z := -0.072
	for i in n:
		var t := _said_in("vol6_ch2_maya_bedroom", from + i)
		_words(t, Vector3(-0.142, 0.0005, z), 0.0084, Color(0.84, 0.86, 0.90), MONO, 0.284, page, false, false)
		z += 0.0118 * ceilf(t.length() / 54.0) + 0.006


func _named(who: String) -> void:             # whose thread it is: _sams writes Diego's
	for l in get_child(2).get_children():
		if l is Label3D and (l as Label3D).text == "Diego":
			(l as Label3D).text = who


func _lathe_in(to: Node3D, rings: Array, color: Color) -> void:
	var m := _lathe(rings, null, color, true, 0.5)
	remove_child(m)
	to.add_child(m)


func _plate(full: bool) -> void:
	_ground(0.26, 0.26, 0.6)
	_lathe([[0.0, 0.004], [0.070, 0.002], [0.082, 0.004], [0.125, 0.017], [0.130, 0.018], [0.127, 0.0205], [0.084, 0.008], [0.0, 0.0065]], null, Color(0.86, 0.84, 0.79), true, 0.6)
	for i in (3 if full else 2):               # meatloaf in slices, one leaning on the next, its glaze round the top edge
		var at := Vector3(-0.034 + 0.005 * i, 0.019 + 0.004 * i, -0.034 + 0.026 * i)
		var lean := Vector3(0.95 - 0.06 * i, 0.16 + 0.1 * i, 0.03)
		_soft(Vector3(0.078, 0.046, 0.017), at, Color(0.27, 0.135, 0.075), lean)
		for k in 9:                            # crumbs and onion in it
			_soft(Vector3(0.010, 0.006, 0.004), at + Basis.from_euler(lean) * Vector3(0.030 * sin(k * 2.3), 0.016 * cos(k * 1.7), 0.0085), Color(0.36, 0.21, 0.12).darkened(0.25 * (k % 3)), Vector3(k, k * 2.0, 0))
		_soft(Vector3(0.080, 0.008, 0.019), at + Basis.from_euler(lean) * Vector3(0, 0.021, 0), Color(0.40, 0.055, 0.03), lean)
	for i in 7:                                # potatoes, as a spoon leaves them, butter run into the middle
		_soft(Vector3(0.040, 0.022 + 0.004 * (i % 3), 0.036), Vector3(0.050 + 0.018 * sin(i * 2.4) * minf(i, 1), 0.019 + 0.003 * (i % 2), -0.036 + 0.018 * cos(i * 2.4) * minf(i, 1)), Color(0.86, 0.79, 0.60).darkened(0.03 * (i % 3)), Vector3(0.2 * sin(i), i * 1.1, 0.2 * cos(i)))
	_soft(Vector3(0.018, 0.006, 0.015), Vector3(0.050, 0.033, -0.036), Color(0.93, 0.76, 0.30), Vector3(0, 0.4, 0.1))
	for i in (34 if full else 15):
		_rod(0.0030, 0.0026, 0.056, Vector3(0.026 + 0.034 * sin(i * 2.1), 0.011 + 0.0030 * (i % 6), 0.050 + 0.018 * cos(i * 1.7)), Color(0.13, 0.26, 0.06).lightened(0.06 * (i % 3)), Vector3(PI * 0.5 + 0.1 * sin(i), i * 1.3, 0.12 * cos(i * 3.0)))


func _build() -> void:
	match kind:
		"iced_coffee":                         # from the Kwik Stop: clear, sweating, a lid with a dome and a straw
			_ground(0.085, 0.085, 0.7)
			_lathe([[0.0, 0.004], [0.030, 0.002], [0.032, 0.006], [0.0415, 0.112]], null, Color(0.34, 0.195, 0.105), true, 0.8)
			_lathe([[0.0418, 0.112], [0.0428, 0.128]], null, Color(0.72, 0.70, 0.66, 0.45), true, 0.9)
			for i in 6:
				_soft(Vector3(0.022, 0.020, 0.022), Vector3(0.022 * sin(i * 2.2), 0.112, 0.022 * cos(i * 2.2)), Color(0.62, 0.50, 0.40), Vector3(i, i * 2.0, 0))
			_lathe([[0.0455, 0.128], [0.0455, 0.133], [0.036, 0.152], [0.014, 0.160], [0.0, 0.160]], null, Color(0.86, 0.90, 0.92, 0.35), true, 0.9)
			_tube([Vector3(0.006, 0.05, 0), Vector3(0.008, 0.15, 0), Vector3(0.016, 0.215, 0.004)], 0.0036, 0.0036, Color(0.72, 0.12, 0.12), 0.5)
			_box(Vector3(0.034, 0.030, 0.0006), Vector3(0, 0.064, 0.0375), Color(0.93, 0.92, 0.88), Vector3(-0.09, 0, 0))
			var k := _words("KWIK STOP", Vector3(0, 0.072, 0.0385), 0.0075, Color(0.70, 0.10, 0.08), CAPS, 0.0, null, true)
			k.rotation = Vector3(-0.09, 0, 0)
		"twenty", "ten":
			_note(0.156, 0.066, Vector3(0, 0.0004, 0), Color(0.60, 0.65, 0.54), 0.0, "20" if kind == "twenty" else "10")
		"three_ones":
			for i in 3:
				_note(0.156, 0.066, Vector3(0.004 * i, 0.0004 + 0.0007 * i, 0.002 * i), Color(0.60, 0.65, 0.54), 0.03 * i, "1" if i == 2 else "")
		"powerade":
			_bottle(1.0)
		"powerade_half":
			_bottle(0.5)
		"powerade_flat":                       # crushed in one hand, its waist gone
			for c: Array in [[Vector3(0.050, 0.046, 0.026), Vector3(0, 0.022, 0.004), 0.25], [Vector3(0.058, 0.050, 0.018), Vector3(0.006, 0.062, -0.004), -0.30], [Vector3(0.050, 0.048, 0.024), Vector3(-0.004, 0.102, 0.004), 0.22], [Vector3(0.030, 0.030, 0.026), Vector3(0.004, 0.136, 0), -0.1]]:
				_soft(c[0], c[1], Color(0.36, 0.50, 0.76, 0.72), Vector3(float(c[2]), 0.3, float(c[2]) * 0.7))
			_box(Vector3(0.050, 0.040, 0.0012), Vector3(0.004, 0.080, 0.014), Color(0.03, 0.07, 0.24), Vector3(-0.15, 0.2, 0.12))
			_rod(0.017, 0.017, 0.017, Vector3(0.006, 0.160, 0), Color(0.02, 0.05, 0.20), Vector3(0.1, 0, -0.2))
		"paper_bag":                           # brown, crumpled at the neck, big enough for eight by ten; 0 its bottom
			_ground(0.28, 0.10, 0.6)
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			var ring := func(i: int, k: int) -> Vector3:
				var u := i / 10.0
				var a := TAU * k / 28.0
				var sq := Vector2(signf(cos(a)) * pow(absf(cos(a)), 0.45), signf(sin(a)) * pow(absf(sin(a)), 0.45))
				var w := lerpf(0.135, 0.115, u) * (1.0 - 0.34 * smoothstep(0.72, 0.90, u) + 0.22 * smoothstep(0.90, 1.0, u))
				var q := 0.0055 * sin(k * 2.7 + i * 3.1) + 0.0045 * sin(k * 5.3 - i * 2.2)
				return Vector3(sq.x * (w + q), 0.345 * u + 0.003 * sin(k * 3.0) * u, sq.y * (lerpf(0.045, 0.030, u) + q) * (1.0 - 0.74 * smoothstep(0.66, 0.90, u)))      # pressed shut at the top, where a hand takes it
			for i in 10:
				for k in 28:
					for q: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(0, 1)]:
						st.add_vertex(ring.call(i + q.x, k + q.y))
			st.generate_normals()
			var bag := _mat(Color(0.44, 0.305, 0.18), null, 0.95, 0.05)
			bag.cull_mode = BaseMaterial3D.CULL_DISABLED
			_add(st.commit(), bag)
		"print_1", "print_2", "print_3":
			_print(int(kind.right(1)))
		"prints":                              # the three of them, squared in a hand, the first on top
			for i in 3:
				_print(3 - i, Vector3(0.003 * i, 0.0008 * i, 0.002 * i), 0.02 * i - 0.02)
		"spatula":                             # its blade to +z, the grip at 0
			_box(Vector3(0.075, 0.0016, 0.100), Vector3(0, -0.020, 0.290), Color(0.55, 0.56, 0.57), Vector3(0.06, 0, 0))
			_tube([Vector3(0, -0.019, 0.240), Vector3(0, -0.002, 0.190), Vector3(0, 0, 0.070)], 0.005, 0.006, Color(0.55, 0.56, 0.57))
			_soft(Vector3(0.024, 0.018, 0.140), Vector3(0, 0, 0.0), Color(0.05, 0.045, 0.045))
		"patty":
			_lathe([[0.0, 0.0], [0.048, 0.0], [0.055, 0.007], [0.050, 0.016], [0.0, 0.0175]], null, Color(0.235, 0.115, 0.062), true, 0.35)
			for i in 5:
				_box(Vector3(0.004, 0.0006, 0.094 - 0.012 * absf(i - 2.0) * 1.6), Vector3(-0.034 + 0.017 * i, 0.0172, 0), Color(0.09, 0.045, 0.03))
		"bun_plate":                           # the bottom half waiting on its plate, the top beside it
			_lathe([[0.0, 0.004], [0.070, 0.002], [0.082, 0.004], [0.118, 0.016], [0.120, 0.019], [0.084, 0.008], [0.0, 0.0065]], null, Color(0.86, 0.84, 0.79), true, 0.6)
			_lathe([[0.0, 0.008], [0.050, 0.008], [0.055, 0.015], [0.050, 0.024], [0.0, 0.024]], null, Color(0.80, 0.56, 0.28), true, 0.3)
			for i in 14:
				_box(Vector3(0.007, 0.007, 0.060), Vector3(0.076 + 0.010 * sin(i * 2.0), 0.014 + 0.003 * (i % 4), 0.018 * sin(i * 3.3)), Color(0.80, 0.55, 0.20), Vector3(0.1 * sin(i), i * 0.7, 0))
		"labyrinths":                          # a paperback, worn white at its edges; it lies, its front up
			_box(Vector3(0.108, 0.0008, 0.180), Vector3(0, 0.0004, 0), Color(0.05, 0.05, 0.055))
			_box(Vector3(0.106, 0.0150, 0.178), Vector3(0.0005, 0.0082, 0), Color(0.80, 0.73, 0.58))
			_box(Vector3(0.108, 0.0008, 0.180), Vector3(0, 0.0161, 0), Color(0.05, 0.05, 0.055))
			_box(Vector3(0.0012, 0.0165, 0.180), Vector3(-0.0540, 0.0082, 0), Color(0.05, 0.05, 0.055))
			_words("LABYRINTHS", Vector3(0, 0.0167, -0.074), 0.0190, Color(0.93, 0.90, 0.82), CAPS, 0.0, null, true)
			_words("BORGES", Vector3(0, 0.0167, 0.066), 0.0130, Color(0.80, 0.34, 0.20), CAPS, 0.0, null, true)
			for i in 5:                         # a maze of his own: squares in squares, each with a way in
				var s := 0.076 - 0.014 * i
				var gap := 0.010
				for e in 4:
					var l := s - (gap if e == i % 4 else 0.0)
					var q := Vector3((gap * 0.5 if e == i % 4 else 0.0), 0.01672, -s * 0.5).rotated(Vector3.UP, PI * 0.5 * e)
					_sheet(Vector2(l, 0.0016), q + Vector3(0, 0, -0.002), Color(0.90, 0.87, 0.78)).rotation.y = PI * 0.5 * e
			var sp := _words("LABYRINTHS", Vector3(-0.0549, 0.0135, 0.0), 0.0090, Color(0.93, 0.90, 0.82), CAPS, 0.0, null, true)
			sp.rotation = Vector3(0, -PI * 0.5, 0)
		"envelope_plain":                      # sealed, nothing written on it; upright, its face to +z
			_box(Vector3(0.165, 0.092, 0.0028), Vector3.ZERO, Color(0.90, 0.88, 0.82))
			for s in [-1.0, 1.0]:
				_box(Vector3(0.092, 0.0007, 0.0004), Vector3(s * 0.041, 0.018, -0.0016), Color(0.74, 0.72, 0.66), Vector3(0, 0, s * 0.58))
		"hal_book", "love_rockets", "small_press":
			if kind == "hal_book":
				_reader(false)
			else:
				kind = "comic"
				super()
		"hal_book_shut":
			_reader(true)
		"maya_bike":
			_bike()
		"bindery_door":
			_leaf(0.88, 2.08, 0.045, [[0.31, 0.93], [1.06, 1.97]], WOOD, 0.105)
			for s in [-1.0, 1.0]:
				_rod(0.024, 0.026, 0.010, Vector3(-0.828, 0.99, s * 0.027), BRASS, Vector3(PI * 0.5, 0, 0), null, 0.3, 0.8)
				_soft(Vector3(0.054, 0.054, 0.044), Vector3(-0.828, 0.99, s * 0.058), BRASS)
				_rod(0.018, 0.018, 0.008, Vector3(-0.828, 1.13, s * 0.026), BRASS, Vector3(PI * 0.5, 0, 0), null, 0.3, 0.8)
			for y in [0.25, 1.05, 1.85]:
				_rod(0.008, 0.008, 0.10, Vector3(0.004, y, 0), BRASS, Vector3.ZERO, null, 0.3, 0.8)
		"bindery_bell":                        # older than the Kwik Stop's, hung from an arm over the door
			_tube([Vector3(0, 0.06, 0.05), Vector3(0, 0.085, 0.01), Vector3(0, 0.060, -0.045), Vector3(0, 0.030, -0.050)], 0.004, 0.003, BRASS)
			var b := Node3D.new()
			b.position = Vector3(0, 0.030, -0.050)
			add_child(b)
			_parts["bell"] = b
			var bell := _lathe([[0.006, 0.0], [0.014, -0.006], [0.019, -0.026], [0.028, -0.050], [0.036, -0.060], [0.033, -0.061], [0.024, -0.048], [0.0, -0.020]], null, BRASS, false, 0.9)
			remove_child(bell)
			b.add_child(bell)
			var clap := _soft(Vector3(0.011, 0.011, 0.011), Vector3(0, -0.060, 0), Color(0.3, 0.22, 0.1), Vector3.ZERO, b)
			clap.name = "clap"
		"swing_door":                          # the kitchen's: painted, kicked, a porthole; 0 its hinge at the floor, it reaches to -x and swings both ways
			_box(Vector3(1.03, 2.06, 0.042), Vector3(-0.525, 1.045, 0), Color(0.55, 0.55, 0.50))
			for s in [-1.0, 1.0]:
				_box(Vector3(0.99, 1.14, 0.002), Vector3(-0.525, 0.60, s * 0.0222), Color(0.56, 0.57, 0.58))
				_box(Vector3(0.11, 0.34, 0.002), Vector3(-0.965, 1.34, s * 0.0222), Color(0.60, 0.61, 0.62))
				var ring := TorusMesh.new()
				ring.inner_radius = 0.155
				ring.outer_radius = 0.190
				ring.rings = 40
				ring.ring_segments = 8
				_add(ring, _mat(Color(0.50, 0.51, 0.52), null, 0.3, 0.8), Vector3(-0.525, 1.56, s * 0.021), Vector3(PI * 0.5, 0, 0))
				_rod(0.156, 0.156, 0.002, Vector3(-0.525, 1.56, s * 0.0218), Color(0.66, 0.60, 0.47), Vector3(PI * 0.5, 0, 0), null, 0.1, 0.9)
				_box(Vector3(0.30, 0.012, 0.004), Vector3(-0.50, 0.30, s * 0.0236), Color(0.34, 0.33, 0.32), Vector3(0, 0, 0.3))
		"screen_door":                         # dark bronze, its mesh bellied where trays hit it; 0 its hinge at the floor, it reaches to -x
			var bronze := Color(0.14, 0.135, 0.13)
			for x in [-0.035, -0.845]:
				_box(Vector3(0.070, 2.02, 0.028), Vector3(x, 1.03, 0), bronze)
			for y in [0.055, 1.02, 2.005]:
				_box(Vector3(0.74, 0.080, 0.028), Vector3(-0.44, y, 0), bronze)
			_box(Vector3(0.74, 0.34, 0.006), Vector3(-0.44, 0.26, 0), bronze.lightened(0.05))
			for y: Array in [[0.43, 0.98], [1.06, 1.965]]:
				var m := _clear(Vector3(0.74, float(y[1]) - float(y[0]), 0.001), Vector3(-0.44, (float(y[0]) + float(y[1])) * 0.5, 0), Color(0.10, 0.10, 0.105, 0.42))
				(m.material_override as StandardMaterial3D).metallic_specular = 0.1
				(m.material_override as StandardMaterial3D).roughness = 0.9
				for i in 18:
					_box(Vector3(0.74, 0.0008, 0.0012), Vector3(-0.44, lerpf(y[0], y[1], (i + 0.5) / 18.0), 0.001), Color(0.05, 0.05, 0.05, 0.35))
			for s in [-1.0, 1.0]:
				_tube([Vector3(-0.845, 1.10, s * 0.016), Vector3(-0.845, 1.10, s * 0.045), Vector3(-0.845, 0.98, s * 0.045), Vector3(-0.845, 0.98, s * 0.016)], 0.006, 0.006, Color(0.5, 0.5, 0.5))
		"thermos":                             # green steel, dented; its cup on top
			_lathe([[0.0, 0.0], [0.040, 0.0], [0.043, 0.006], [0.043, 0.215], [0.038, 0.226]], null, Color(0.06, 0.15, 0.10), true, 0.5)
			_lathe([[0.039, 0.222], [0.041, 0.226], [0.039, 0.290], [0.034, 0.296], [0.0, 0.297]], null, Color(0.62, 0.63, 0.64), true, 0.8)
		"wrist_brace":                         # a black splint, its straps grey; 0 the wrist, the hand to +y, the palm to +z
			_lathe([[0.0470, -0.085], [0.0485, -0.078], [0.0450, -0.030], [0.0420, 0.006]], null, Color(0.040, 0.041, 0.046), false, 0.15)
			var hand_ := _lathe([[0.0370, 0.000], [0.0400, 0.022], [0.0425, 0.050], [0.0420, 0.066], [0.0395, 0.068]], null, Color(0.040, 0.041, 0.046), false, 0.15)
			hand_.scale = Vector3(1.22, 1.15, 1.06)
			for y in [-0.062, -0.026]:
				_lathe([[0.0480, y - 0.010], [0.0490, y - 0.008], [0.0480, y + 0.008], [0.0470, y + 0.010]], null, Color(0.20, 0.205, 0.215), false, 0.2)
			var band := _lathe([[0.0418, 0.024], [0.0432, 0.026], [0.0442, 0.042], [0.0430, 0.044]], null, Color(0.20, 0.205, 0.215), false, 0.2)
			band.scale = hand_.scale
			for c in get_children():                # on a left hand it is drawn mirrored
				if c is MeshInstance3D:
					var cloth: StandardMaterial3D = (c as MeshInstance3D).material_override
					cloth.cull_mode = BaseMaterial3D.CULL_DISABLED
					cloth.roughness = 0.95
					cloth.metallic_specular = 0.15
		"apron_over":                          # his apron, folded long over a shoulder; 0 on top of it
			for z in [-1.0, 1.0]:
				_tube([Vector3(0, 0.012, 0), Vector3(0.004, 0.006, z * 0.060), Vector3(0.006, -0.070, z * 0.100), Vector3(0.004, -0.230 - 0.04 * z, z * 0.108)], 0.030, 0.044, Color(0.70, 0.68, 0.62), 0.05)
		"pretzels":
			_soft(Vector3(0.120, 0.185, 0.045), Vector3.ZERO, Color(0.12, 0.20, 0.42))
			var w := _words("PRETZELS", Vector3(0, 0.030, 0.0236), 0.022, Color(0.94, 0.86, 0.60), CAPS, 0.0, null, true)
			w.rotation = Vector3.ZERO
			_box(Vector3(0.118, 0.012, 0.004), Vector3(0, 0.092, 0), Color(0.16, 0.25, 0.48))
		"snickers":
			_soft(Vector3(0.115, 0.018, 0.032), Vector3(0, 0.009, 0), Color(0.20, 0.10, 0.06))
			_words("SNICKERS", Vector3(0, 0.0185, -0.008), 0.016, Color(0.85, 0.88, 0.95), CAPS, 0.0, null, true)
		"receipt":
			_box(Vector3(0.078, 0.0004, 0.150), Vector3.ZERO, Color(0.94, 0.93, 0.90))
			for i in 9:
				_sheet(Vector2(0.050 if i % 3 != 2 else 0.030, 0.0022), Vector3(-0.006, 0.0005, -0.060 + 0.014 * i), Color(0.45, 0.45, 0.50))
		"kwik_rag":
			_soft(Vector3(0.17, 0.022, 0.12), Vector3(0, 0.010, 0), Color(0.66, 0.70, 0.74))
			_soft(Vector3(0.10, 0.026, 0.08), Vector3(0.02, 0.018, 0.01), Color(0.70, 0.74, 0.78), Vector3(0.1, 0.5, 0.1))
		"dinner_plate", "dinner_plate_half":
			_plate(kind == "dinner_plate")
		"fork":                                # its tines to +z, the grip at 0
			_tube([Vector3(0, 0, -0.060), Vector3(0, 0.003, 0.0), Vector3(0, 0, 0.070), Vector3(0, 0.005, 0.100)], 0.0042, 0.0030, Color(0.66, 0.66, 0.67), 0.9)
			for i in 4:
				_rod(0.0012, 0.0009, 0.042, Vector3(-0.0066 + 0.0044 * i, 0.007, 0.120), Color(0.66, 0.66, 0.67), Vector3(PI * 0.5, 0, 0), null, 0.3, 0.9)
		"spoon_wood":
			_tube([Vector3(0, 0, -0.10), Vector3(0, 0, 0.16)], 0.006, 0.0055, Color(0.50, 0.31, 0.16), 0.1)
			_soft(Vector3(0.050, 0.014, 0.075), Vector3(0, 0, 0.19), Color(0.50, 0.31, 0.16))
		"ben_phone", "ben_phone_print":        # upright, its screen to +z
			_box(Vector3(0.074, 0.150, 0.0092), Vector3.ZERO, Color(0.07, 0.07, 0.075))
			_box(Vector3(0.028, 0.030, 0.003), Vector3(-0.018, 0.056, -0.0056), Color(0.03, 0.03, 0.035))
			var up := Node3D.new()
			up.position = Vector3(0, 0, 0.0049)
			up.rotation.x = PI * 0.5
			add_child(up)
			_sheet(Vector2(0.069, 0.144), Vector3.ZERO, Color(0.02, 0.02, 0.025), null, up, true)
			_sheet(Vector2(0.069, 0.092), Vector3(0, 0.0002, -0.008), Color(0.62, 0.61, 0.58), null, up, true)
			if kind == "ben_phone_print":
				var t: Texture2D = load("res://assets/3d/splats/v6_ch2_print_3.png") if ResourceLoader.exists("res://assets/3d/splats/v6_ch2_print_3.png") else null
				_sheet(Vector2(0.064, 0.0503), Vector3(0, 0.0004, -0.008), Color(0.9, 0.9, 0.9), t, up, true)
			_rod(0.0065, 0.0065, 0.0004, Vector3(0, 0.0004, 0.056), Color(0.95, 0.95, 0.95), Vector3.ZERO, up)
		"sam_ch2_diego":
			_sams([["you up", false], ["always", true], ["bored. u alive?", true, "Delivered"]])
		"sam_ch2_typing":
			_sams([], "hey!! it's sam miller. from bio??")
			_named("Maya D. (bio)")
		"sam_ch2_maya":
			_sams([["hey!! it's sam miller. from bio?? random i know. are you working at cosmic comics tomorrow", true, "Delivered"]])
			_named("Maya D. (bio)")
		"sam_ch2_maya_2":
			_sams([["hey!! it's sam miller. from bio?? random i know. are you working at cosmic comics tomorrow", true], ["I know who you are. Yes. 10 to 5. Do you want to come by.", false]])
			_named("Maya D. (bio)")
		"sam_ch2_maya_2b":
			_sams([["I know who you are. Yes. 10 to 5. Do you want to come by.", false], ["yes!! is 11 ok??", true, "Delivered"]])
			_named("Maya D. (bio)")
		"sam_ch2_maya_3":
			_sams([["I know who you are. Yes. 10 to 5. Do you want to come by.", false], ["yes!! is 11 ok??", true], ["Yes. Sorry. I mean yes, 11 is fine. Come in the back if that's okay? Rear of the strip mall. It's unlocked 10:45 to 11:15 because that's when I take the boxes out. Sorry. That's a lot of logistics.", false]])
			_named("Maya D. (bio)")
		"sam_ch2_sent":
			_sams([["you up", true, "Delivered"]])
			_named("Jesse H.")
		"jesse_phone":
			_sams([["you up", false]], "yeah. are you")
			_named("Sam M.")
		"sam_ch2_graciela":
			_sams([["THE SEDAN CAME BACK. 2 people this time. one of them has a PRESS lanyard?? i think they're watching me. what do i do. what do i do", true], ["Mija. Breathe. Delete this after you read it. They are not watching you. They are watching OUT for you. Don't go to them. Don't hide from them. Be boring. — G.", false]])
			_named("Graciela")
		"convex_mirror":                       # over the back of the shop: what it shows is the shop; 0 its back, its face to +z
			_mirror()
		"sam_ch2_sedan":
			_sams([["THE SEDAN CAME BACK. 2 people this time. one of them has a PRESS lanyard?? i think they're watching me. what do i do. what do i do", true, "Delivered"]])
			_named("Graciela")
		"cooler_glass":                        # the shut doors of the coolers give the shop back, faintly: 0 the middle of them, they face +z
			_glass(Vector2(5.2, 1.66))
		"nook_news", "nook_storm":             # what the small flat screen over the nook is on; 0 its middle, its face to +z
			var path := "res://assets/3d/splats/v6_ch2_tv_%s.png" % kind.trim_prefix("nook_")
			if ResourceLoader.exists(path):
				_sheet(Vector2(0.755, 0.417), Vector3.ZERO, Color(0.92, 0.94, 1.0), load(path), null, true).rotation.x = PI * 0.5
			var l := OmniLight3D.new()
			l.light_color = Color(0.62, 0.74, 1.0)
			l.light_energy = 0.35
			l.omni_range = 2.4
			l.position = Vector3(0, -0.1, 0.35)
			add_child(l)
		"bean_pan":                            # black iron, green beans in it; 0 its foot, the handle to +x
			_lathe([[0.0, 0.0], [0.105, 0.0], [0.118, 0.008], [0.130, 0.046], [0.134, 0.048], [0.127, 0.046], [0.112, 0.010], [0.0, 0.006]], null, Color(0.045, 0.045, 0.048), true, 0.5)
			_tube([Vector3(0.125, 0.040, 0), Vector3(0.20, 0.052, 0), Vector3(0.31, 0.058, 0)], 0.011, 0.012, Color(0.05, 0.05, 0.052), 0.4)
			for i in 60:
				var r := 0.092 * sqrt(fmod(i * 0.618, 1.0))
				_rod(0.0036, 0.0036, 0.062, Vector3(r * cos(i * 2.4), 0.012 + 0.005 * (i % 4), r * sin(i * 2.4)), Color(0.15, 0.30, 0.07).lightened(0.05 * (i % 3)), Vector3(PI * 0.5, i * 1.9, 0.12 * sin(i)))
		"panel_door":                          # the door of the grandmother's room: 0 its hinge at the floor, the leaf along +x; its knob on both sides
			const PAINT := Color(0.34, 0.325, 0.30)
			_box(Vector3(0.100, 2.008, 0.036), Vector3(0.052, 1.016, 0), PAINT)
			_box(Vector3(0.100, 2.008, 0.036), Vector3(0.832, 1.016, 0), PAINT)
			_box(Vector3(0.090, 2.008, 0.0355), Vector3(0.442, 1.016, 0), PAINT)
			for y: Array in [[0.107, 0.190], [0.900, 0.160], [1.640, 0.120], [1.962, 0.116]]:
				_box(Vector3(0.700, y[1], 0.0350), Vector3(0.442, y[0], 0), PAINT)
			for x: float in [0.250, 0.634]:
				for y: Array in [[0.51, 0.62], [1.28, 0.60], [1.80, 0.20]]:
					_box(Vector3(0.30, y[1] + 0.03, 0.014), Vector3(x, y[0], 0), PAINT.darkened(0.12))
					_box(Vector3(0.225, y[1] - 0.055, 0.024), Vector3(x, y[0], 0), PAINT.darkened(0.03))
			for s: float in [-1.0, 1.0]:
				_soft(Vector3(0.058, 0.058, 0.044), Vector3(0.818, 0.98, s * 0.066), Color(0.50, 0.36, 0.14))
				_rod(0.011, 0.011, 0.046, Vector3(0.818, 0.98, s * 0.034), Color(0.42, 0.30, 0.12), Vector3(PI * 0.5, 0, 0))
				_rod(0.027, 0.027, 0.006, Vector3(0.818, 0.98, s * 0.020), Color(0.42, 0.30, 0.12), Vector3(PI * 0.5, 0, 0))
			for y: float in [0.22, 1.02, 1.82]:
				_rod(0.007, 0.007, 0.10, Vector3(0.0, y, 0.016), Color(0.42, 0.30, 0.12))
		"caldwell_photos":                     # Andy's own pictures for the frames over her bed and the one by the radio (assets/art/hero); stands at the room's own 0
			for f: Array in [["wall_photo_2", Vector2(0.24, 0.32), Vector3(0.95, 1.62, -4.861), 0.0, Rect2(0.02, 0.06, 0.96, 1.0)],
					["wall_photo_1", Vector2(0.34, 0.24), Vector3(1.40, 1.72, -4.861), 0.0, Rect2(0.02, 0.02, 0.96, 0.96)],
					["wall_photo_3", Vector2(0.20, 0.28), Vector3(1.85, 1.58, -4.861), 0.0, Rect2(0.03, 0.02, 0.94, 0.94)],
					["wall_photo_4", Vector2(0.16, 0.10), Vector3(1.40, 1.42, -4.861), 0.0, Rect2(0.28, 0.10, 0.40, 0.33)],
					["thomas_photo", Vector2(0.10, 0.14), Vector3(2.080, 0.83, -1.73), -PI * 0.5, Rect2(0.15, 0.06, 0.72, 0.80)]]:
				var art := "res://assets/art/hero/caldwell_radio_room_night_%s.png" % f[0]
				if not ResourceLoader.exists(art):
					continue
				var s := _sheet(f[1], f[2], Color(0.78, 0.76, 0.72), load(art))
				s.rotation = Vector3(PI * 0.5, f[3], 0)
				var m := (s.material_override if s.material_override != null else (s.mesh as PrimitiveMesh).material) as StandardMaterial3D
				m.uv1_offset = Vector3(f[4].position.x, f[4].position.y, 0)
				m.uv1_scale = Vector3(f[4].size.x, minf(f[4].size.y, 1.0 - f[4].position.y), 1)
		"chief_laptop", "chief_laptop_folder":      # what the company's machine tells him, and where he puts it
			var done := kind == "chief_laptop_folder"
			kind = "thinkpad"
			_thinkpad()
			var page: Node3D = _parts["page"]
			for c in page.get_children():
				page.remove_child(c)
				c.free()
			const BLUE := Color(0.10, 0.26, 0.46)
			_sheet(Vector2(0.304, 0.190), Vector3.ZERO, Color(0.84, 0.86, 0.88), null, page, true)
			_sheet(Vector2(0.304, 0.016), Vector3(0, 0.0002, -0.087), BLUE, null, page, true)
			_words("NEXCORP  PRIVATE SECURITY AUTHORITY", Vector3(-0.146, 0.0005, -0.0930), 0.0085, Color(0.94, 0.96, 1.0), CAPS, 0.0, page, false, false)
			_words("09:05", Vector3(0.124, 0.0005, -0.0930), 0.0085, Color(0.94, 0.96, 1.0), CAPS, 0.0, page, false, false)
			if not done:
				_words("WORKFORCE NOTIFICATION", Vector3(-0.140, 0.0005, -0.070), 0.0125, BLUE, CAPS, 0.0, page, false, false)
				var z := -0.048
				for l: Array in [["Employee", "RAMOS, DIEGO"], ["Site", "Gas & Go 0117, Harmony Creek"], ["Status", "Unreachable at scheduled workplace"], ["Contact", "Pending"], ["Filed by", "S. Donnelly, shift supervisor"], ["Filed", "Mon 09:04"]]:
					_words(l[0], Vector3(-0.140, 0.0005, z), 0.0084, Color(0.38, 0.42, 0.48), MONO, 0.0, page, false, false)
					_words(l[1], Vector3(-0.080, 0.0005, z), 0.0084, Color(0.10, 0.12, 0.15), MONO, 0.0, page, false, false)
					_sheet(Vector2(0.28, 0.0006), Vector3(0, 0.0003, z + 0.0130), Color(0.66, 0.70, 0.74), null, page, true)
					z += 0.0165
				_sheet(Vector2(0.060, 0.015), Vector3(-0.110, 0.0003, 0.074), BLUE, null, page, true)
				_words("RESPOND", Vector3(-0.1285, 0.0006, 0.0690), 0.0095, Color(1, 1, 1), CAPS, 0.0, page, false, false)
				_sheet(Vector2(0.060, 0.015), Vector3(-0.040, 0.0003, 0.074), Color(0.60, 0.63, 0.67), null, page, true)
				_words("ARCHIVE", Vector3(-0.0575, 0.0006, 0.0690), 0.0095, Color(1, 1, 1), CAPS, 0.0, page, false, false)
			else:
				_sheet(Vector2(0.040, 0.026), Vector3(-0.120, 0.0003, -0.055), Color(0.86, 0.70, 0.34), null, page, true)
				_sheet(Vector2(0.018, 0.006), Vector3(-0.131, 0.0003, -0.070), Color(0.86, 0.70, 0.34), null, page, true)
				_words("PENDING — R", Vector3(-0.092, 0.0005, -0.064), 0.0165, Color(0.10, 0.12, 0.15), CAPS, 0.0, page, false, false)
				var z := -0.030
				for l: Array in [["Mon 09:04", "RAMOS, D.   unreachable at workplace"], ["2024-03-18", "RAMOS, G.   household contact"], ["2022-08-02", "RAMOS, D.   noise, reported"], ["2021-01-11", "RAMOS, G.   no answer at door"], ["2019-06-24", "RAMOS, G.   inquiry, closed"]]:
					_sheet(Vector2(0.284, 0.0155), Vector3(0, 0.0002, z + 0.0055), Color(0.74, 0.82, 0.92) if z < -0.02 else Color(0.90, 0.91, 0.93), null, page, true)
					_words(l[0], Vector3(-0.136, 0.0005, z), 0.0084, Color(0.34, 0.38, 0.44), MONO, 0.0, page, false, false)
					_words(l[1], Vector3(-0.072, 0.0005, z), 0.0084, Color(0.10, 0.12, 0.15), MONO, 0.0, page, false, false)
					z += 0.0180
			_light(Vector3(0, 0.12, 0.16), Color(0.80, 0.88, 1.0), 0.16, 0.9, _parts["lid"])
		"long_box":                            # a white card box of back issues, each in its bag and board. 0 the middle of its foot, its length along x, whoever goes through it at +x
			_ground(0.76, 0.24, 0.5)
			const CARD := Color(0.80, 0.78, 0.73)
			_box(Vector3(0.740, 0.006, 0.206), Vector3(0, 0.003, 0), CARD)
			for s in [-1, 1]:
				_box(Vector3(0.740, 0.235, 0.005), Vector3(0, 0.1175, 0.1005 * s), CARD)
				_box(Vector3(0.005, 0.235, 0.206), Vector3(0.3675 * s, 0.1175, 0), CARD)
			_box(Vector3(0.0012, 0.022, 0.078), Vector3(0.3703, 0.172, 0), Color(0.10, 0.09, 0.09))
			_words("A to G", Vector3(0.10, 0.0034, -0.126), 0.060, Color(0.14, 0.12, 0.16), HAND, 0.0, _upright(Vector3(0, 0, 0.1004)), true)
			var inks := [Color(0.58, 0.16, 0.13), Color(0.16, 0.27, 0.46), Color(0.72, 0.56, 0.20), Color(0.18, 0.38, 0.28), Color(0.40, 0.20, 0.42), Color(0.74, 0.72, 0.66), Color(0.16, 0.15, 0.18)]
			for i in 82:
				var x := -0.352 + i * 0.0083 + (0.016 if i > 66 else 0.0)
				var tall := 0.255 + 0.004 * sin(i * 2.7)
				if i % 17 == 9:                    # the letters stand up between them
					_box(Vector3(0.0016, 0.286, 0.172), Vector3(x, 0.147, 0), Color(0.86, 0.84, 0.78), Vector3(0, 0, -0.05))
				else:
					_box(Vector3(0.0042, tall, 0.170 + 0.003 * sin(i * 1.3)), Vector3(x, 0.006 + tall * 0.5, 0.004 * sin(i * 3.1)), inks[(i * 5 + i / 3) % 7], Vector3(0, 0, -0.05 + 0.012 * sin(i * 1.9)))
					_box(Vector3(0.0012, tall + 0.003, 0.172), Vector3(x - 0.0030, 0.006 + tall * 0.5, 0.004 * sin(i * 3.1)), Color(0.90, 0.89, 0.86), Vector3(0, 0, -0.05 + 0.012 * sin(i * 1.9)))
		"thermometer":                         # the writing on the tall white one outside the Kwik Stop: its red stands at 97 and has for three summers. 0 the middle of its plate, up +y, to +z
			var face := _upright(Vector3.ZERO)
			for i in 41:                         # his five lines are 120 down to 40: one every two degrees between them
				var deg := 120 - i * 2
				var y := 0.300 - 0.0076 * (120 - deg)
				if deg % 20 != 0:
					_sheet(Vector2(0.034 if deg % 10 == 0 else 0.018, 0.0022), Vector3(0.052 - (0.0 if deg % 10 == 0 else 0.008), y, 0.0), Color(0.16, 0.14, 0.14)).rotation.x = PI * 0.5
				else:
					_words(str(deg), Vector3(-0.092, 0.001, -y - 0.030), 0.060, Color(0.16, 0.14, 0.14), CAPS, 0.0, face, true)
		"skip_form", "skip_form_done":         # the shift screen by the register: one little box. 0 its foot, its face to +z
			_ground(0.20, 0.14, 0.5)
			_box(Vector3(0.13, 0.012, 0.11), Vector3(0, 0.006, -0.01), Color(0.10, 0.10, 0.11))
			_rod(0.014, 0.014, 0.10, Vector3(0, 0.06, -0.02), Color(0.10, 0.10, 0.11), Vector3(0.15, 0, 0))
			var screen := Node3D.new()
			screen.position = Vector3(0, 0.190, 0.0)
			screen.rotation.x = PI * 0.5 - 0.30
			add_child(screen)
			_box(Vector3(0.262, 0.012, 0.184), Vector3(0, -0.007, 0), Color(0.09, 0.09, 0.10), Vector3.ZERO, screen)
			_sheet(Vector2(0.244, 0.166), Vector3(0, 0.0003, 0), Color(0.84, 0.86, 0.88), null, screen, true)
			_sheet(Vector2(0.244, 0.018), Vector3(0, 0.0005, -0.074), Color(0.10, 0.26, 0.46), null, screen, true)
			_words("NEXCORP  SHIFT ROSTER  MON", Vector3(-0.114, 0.0008, -0.0800), 0.0110, Color(0.94, 0.96, 1.0), CAPS, 0.0, screen, false, false)
			_words("RAMOS, D.        06:00 to 14:00", Vector3(-0.108, 0.0008, -0.052), 0.0098, Color(0.10, 0.12, 0.15), MONO, 0.0, screen, false, false)
			var rows := ["Present", "Excused", "Unreachable at workplace"]
			for i in 3:
				var z := -0.022 + 0.026 * i
				_sheet(Vector2(0.0150, 0.0150), Vector3(-0.100, 0.0005, z + 0.005), Color(0.20, 0.22, 0.26), null, screen, true)
				_sheet(Vector2(0.0120, 0.0120), Vector3(-0.100, 0.0007, z + 0.005), Color(0.96, 0.97, 0.98), null, screen, true)
				_words(rows[i], Vector3(-0.084, 0.0008, z), 0.0104, Color(0.10, 0.12, 0.15), MONO, 0.0, screen, false, false)
			if kind == "skip_form_done":
				_sheet(Vector2(0.0024, 0.0060), Vector3(-0.1030, 0.0010, 0.0365), Color(0.70, 0.10, 0.08), null, screen, true).rotation.y = 0.75
				_sheet(Vector2(0.0024, 0.0115), Vector3(-0.0980, 0.0010, 0.0345), Color(0.70, 0.10, 0.08), null, screen, true).rotation.y = -0.62
				_words("contact pending", Vector3(-0.084, 0.0008, 0.052), 0.0092, Color(0.55, 0.14, 0.10), MONO, 0.0, screen, false, false)
			_light(Vector3(0, 0.05, 0.05), Color(0.85, 0.92, 1.0), 0.10, 0.7, screen)
		"jesse_you_up", "jesse_typing_1", "jesse_typing_2", "jesse_typing_3":      # her two words, and what he does not send
			var tries := {"jesse_you_up": "", "jesse_typing_1": "yeah. what's wrong", "jesse_typing_2": "my dad is in the basement again", "jesse_typing_3": "always"}
			_sams([["you up", false]], tries.get(kind, ""))
			_named("Sam Miller")
		"sam_you_up":
			_sams([["you up", true, "Delivered"]])
			_named("Jesse Henderson")
		"bed_lamp", "bed_lamp_off":            # by Maya's bed: a round clay foot, a small paper shade; 0 where it stands
			_ground(0.16, 0.16, 0.5)
			_lathe([[0.0, 0.0], [0.045, 0.0], [0.060, 0.018], [0.064, 0.045], [0.052, 0.080], [0.022, 0.104], [0.012, 0.112], [0.012, 0.150]], null, Color(0.20, 0.34, 0.36), true, 0.5)
			_lathe([[0.090, 0.150], [0.060, 0.275]], null, Color(0.90, 0.80, 0.62), true, 0.9)
			if kind == "bed_lamp":
				var shade := get_child(get_child_count() - 1) as MeshInstance3D
				var glow := StandardMaterial3D.new()
				glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				glow.cull_mode = BaseMaterial3D.CULL_DISABLED
				glow.albedo_color = Color(1.0, 0.80, 0.50)
				shade.material_override = glow
		"sam_ch2_maya_4":
			_sams([["Yes. Sorry. I mean yes, 11 is fine. Come in the back if that's okay? Rear of the strip mall. It's unlocked 10:45 to 11:15 because that's when I take the boxes out. Sorry. That's a lot of logistics.", false], ["lol ok. see u then", true, "Delivered"]])
			_named("Maya D. (bio)")
		"maya_map":                            # a photograph from a number she has never had
			_sams([])
			_named("(979) 555-0148")
			_sheet(Vector2(0.056, 0.0747), Vector3(-0.003, 0.0004, 0.0), Color(1, 1, 1), load("res://assets/3d/splats/v6_ch2_map.png") if ResourceLoader.exists("res://assets/3d/splats/v6_ch2_map.png") else null, get_child(2), true)
		"thinkpad_idle":
			_laptop_says(17, 0, "22:46")
		"thinkpad_night":
			_laptop_says(17, 1, "22:51")
		"thinkpad_night_2":
			_laptop_says(17, 3, "22:52")
		"chief_phone":                         # what he writes nobody else sees: one grey line being typed
			_sams([], "Golf shirt. Sunburn. Kwik")
			_named("—")
		"crow":                                # simply a crow
			const INK := Color(0.018, 0.018, 0.022)
			_soft(Vector3(0.115, 0.105, 0.300), Vector3.ZERO, INK)
			_soft(Vector3(0.075, 0.075, 0.095), Vector3(0, 0.022, 0.170), INK)
			_rod(0.012, 0.002, 0.055, Vector3(0, 0.014, 0.238), Color(0.05, 0.05, 0.05), Vector3(PI * 0.5, 0, 0))
			_box(Vector3(0.130, 0.008, 0.170), Vector3(0, 0.0, -0.200), INK)
			for s: float in [-1.0, 1.0]:
				var wing := Node3D.new()
				wing.position = Vector3(s * 0.045, 0.025, 0.02)
				add_child(wing)
				_parts["wing%d" % int(s)] = wing
				_box(Vector3(0.230, 0.008, 0.190), Vector3(s * 0.110, 0, 0), INK, Vector3.ZERO, wing)
				for i in 6:
					_box(Vector3(0.200, 0.004, 0.032), Vector3(s * (0.290 - 0.012 * i), 0.0, 0.062 - 0.033 * i), INK, Vector3(0, s * (0.10 + 0.11 * i), 0), wing)
		"key_ring", "car_keys":
			var ring := TorusMesh.new()
			ring.inner_radius = 0.012
			ring.outer_radius = 0.0145
			_add(ring, _mat(Color(0.6, 0.6, 0.6), null, 0.3, 0.9), Vector3.ZERO, Vector3(PI * 0.5, 0, 0))
			for i in 3:
				_box(Vector3(0.009, 0.046, 0.002), Vector3(0.006 * (i - 1), -0.036, 0.002 * i), [Color(0.62, 0.50, 0.25), Color(0.6, 0.6, 0.6), Color(0.1, 0.1, 0.1)][i], Vector3(0, 0, 0.25 * (i - 1)))
		"ben_truck":                           # the pickup of chapter 1 in an old blue
			_car("res://assets/3d/splats/ben_truck.car.bin")
		"truck_plate":                         # Louisiana's: the pelican is a smudge, the number is what Ben reads
			_box(Vector3(0.305, 0.152, 0.004), Vector3.ZERO, Color(0.90, 0.90, 0.88))
			for l: Array in [["LOUISIANA", 0.066, 0.026, Color(0.62, 0.10, 0.10)], ["KLR 408", 0.036, 0.072, Color(0.06, 0.10, 0.34)], ["Sportsman's Paradise", -0.046, 0.016, Color(0.62, 0.10, 0.10)]]:
				var q := _words(l[0], Vector3(0, l[1], 0.0026), l[2], l[3], CAPS if l[2] > 0.02 else SERIF, 0.0, null, true)
				q.rotation = Vector3.ZERO
