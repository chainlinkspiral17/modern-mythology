extends Node3D
## BungalowThings — what lies about in Elicia's bungalow and what it does (draft 1, 2026-12-26): the mirror shard with a dozen
## of her in it, her mother's teacup, the page with the three options, her phone, a watering can, the laptop she slams shut.
## StageProps.make() asks here for every name it doesn't know itself. The pictures some of it wears are made from Andy's own
## things on the Drive (vol5_ch2.*.webp beside the packed rooms, never in the repo); without them a thing is plain.
##
##   BungalowThings.knows("teacup")     BungalowThings.make("teacup") -> Node3D

const WEAR := "res://assets/3d/splats/vol5_ch2.%s.webp"
const TYPE := "res://resources/fonts/SpecialElite-Regular.ttf"
const HAND := "res://resources/fonts/Caveat-Variable.ttf"
const SANS := "res://resources/fonts/Inter-Variable.ttf"
const KNOWN := ["mirror_shard", "mirror_shard_two", "teacup", "teacup_only", "saucer", "script_page", "her_phone", "her_phone_lit", "her_phone_ask", "her_phone_type", "her_phone_sent",
	"watering_can", "watering_can_pours", "laptop", "laptop_shuts", "laptop_shut", "laptop_opens", "laptop_page", "laptop_types", "tarot_box", "tarot_cards", "lens_long", "lens_short", "hard_drive", "wine", "papers", "packing_tape", "monitor", "monitor_wakes", "monitor_off", "peel", "glints", "office_chair"]

const BASIL := Vector3(3.40, 1.1205, -0.215)      # the soil in its pot (tools/splat/bungalow/build.py)

var kind := ""
var _t := 0.0
var _parts := {}


static func knows(id: String) -> bool:
	return id in KNOWN


static func make(id: String) -> Node3D:
	var n: Node3D = load("res://scripts/vn/BungalowThings.gd").new()
	n.set("kind", id)
	n.call("_build")
	return n


static func wear(name_: String, small := true) -> Texture2D:
	var f := WEAR % name_
	var im := Image.new()
	if not FileAccess.file_exists(f) or im.load(f) != OK:
		return null
	if small:
		im.generate_mipmaps()
	return ImageTexture.create_from_image(im)


# ---- pieces
func _mat(color: Color, tex: Texture2D = null, rough := 0.9, gloss := 0.2) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.albedo_texture = tex
	m.roughness = rough
	m.metallic_specular = gloss
	m.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA          # drawn after the place, with the people
	m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_ALWAYS
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	m.render_priority = 3
	return m


func _add(mesh: Mesh, m: Material, at := Vector3.ZERO, turned := Vector3.ZERO, to: Node3D = null) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = m
	mi.position = at
	mi.rotation = turned
	(to if to != null else self).add_child(mi)
	return mi


func _box(size: Vector3, at: Vector3, color: Color, turned := Vector3.ZERO, to: Node3D = null, tex: Texture2D = null) -> MeshInstance3D:
	var b := BoxMesh.new()
	b.size = size
	return _add(b, _mat(color, tex), at, turned, to)


## a cushion: a box with its edges taken round
func _soft(size: Vector3, at: Vector3, color: Color, turned := Vector3.ZERO, to: Node3D = null) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 20
	for face in 6:
		for i in n:
			for k in n:
				for q: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(0, 1)]:
					var u := (float(i + q.x) / n) * 2.0 - 1.0
					var v := (float(k + q.y) / n) * 2.0 - 1.0
					var d: Vector3 = [Vector3(1, v, -u), Vector3(-1, v, u), Vector3(u, 1, -v), Vector3(u, -1, v), Vector3(u, v, 1), Vector3(-u, v, -1)][face]
					var p := Vector3(signf(d.x) * pow(absf(d.x), 0.8), signf(d.y) * pow(absf(d.y), 0.8), signf(d.z) * pow(absf(d.z), 0.8))
					var r := pow(pow(absf(p.x), 6.0) + pow(absf(p.y), 6.0) + pow(absf(p.z), 6.0), 1.0 / 6.0)
					p /= r
					var g := Vector3(signf(p.x) * pow(absf(p.x), 5.0) / size.x, signf(p.y) * pow(absf(p.y), 5.0) / size.y, signf(p.z) * pow(absf(p.z), 5.0) / size.z)
					st.set_normal(g.normalized())
					st.add_vertex(p * size * 0.5)
	var m := _mat(color, null, 0.85, 0.12)
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return _add(st.commit(), m, at, turned, to)


func _rod(low: float, high: float, tall: float, at: Vector3, color: Color, turned := Vector3.ZERO, to: Node3D = null, rough := 0.6, gloss := 0.4) -> MeshInstance3D:
	var c := CylinderMesh.new()
	c.bottom_radius = low
	c.top_radius = high
	c.height = tall
	c.radial_segments = 32
	c.rings = 1
	return _add(c, _mat(color, null, rough, gloss), at, turned, to)


## a flat picture lying on y = 0, its top away from us (-z)
func _sheet(size: Vector2, at: Vector3, color: Color, tex: Texture2D = null, to: Node3D = null, lit := false) -> MeshInstance3D:
	var q := PlaneMesh.new()
	q.size = size
	var m := _mat(color, tex)
	m.render_priority = 4
	if lit:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return _add(q, m, at, Vector3.ZERO, to)


## turned on a wheel: [[radius, height], …], u once round, v from the first ring to the last
## rings drawn from the top down face outward; from the foot up they need `inside`, or one looks through the near wall at the far one (tools/figure/hands/inward.gd finds those)
func _lathe(rings: Array, tex: Texture2D, color: Color, inside := false, gloss := 0.5, sides := 56) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := rings.size()
	for i in n - 1:
		for k in sides:
			var c := []
			for q: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1)]:
				var a := TAU * (k + q.x) / sides
				var r: Array = rings[i + q.y]
				c.append([Vector3(sin(a) * float(r[0]), float(r[1]), cos(a) * float(r[0])), Vector2(float(k + q.x) / sides + 0.5, float(i + q.y) / (n - 1))])
			for j: int in ([0, 2, 1, 0, 3, 2] if inside else [0, 1, 2, 0, 2, 3]):
				st.set_uv(c[j][1])
				st.set_smooth_group(0)
				st.add_vertex(c[j][0])
	st.index()
	st.generate_normals()
	var m := _mat(color, tex, 0.32, gloss)
	return _add(st.commit(), m)


## a round bar along a way
func _tube(way: Array, r0: float, r1: float, color: Color, gloss := 0.5, to: Node3D = null) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var curve := Curve3D.new()
	for i in way.size():
		var p: Vector3 = way[i]
		var d: Vector3 = ((way[mini(i + 1, way.size() - 1)] as Vector3) - (way[maxi(i - 1, 0)] as Vector3)) / 6.0
		curve.add_point(p, -d, d)
	var n := way.size() * 8
	var rows := []
	for i in n + 1:
		var u := float(i) / n
		var at := curve.sample_baked(curve.get_baked_length() * u, true)
		var next := curve.sample_baked(minf(curve.get_baked_length() * (u + 0.01), curve.get_baked_length()), true)
		var back := curve.sample_baked(maxf(curve.get_baked_length() * (u - 0.01), 0.0), true)
		var d := (next - back).normalized()
		var x := d.cross(Vector3(0.02, 0.03, 1)).normalized()
		var y := d.cross(x)
		var row := []
		for k in 13:
			row.append(at + (x * cos(TAU * k / 12.0) + y * sin(TAU * k / 12.0)) * lerpf(r0, r1, u))
		rows.append(row)
	for i in n:
		for k in 12:
			for q: Vector2i in [Vector2i(0, 0), Vector2i(1, 1), Vector2i(1, 0), Vector2i(0, 0), Vector2i(0, 1), Vector2i(1, 1)]:
				st.set_smooth_group(0)
				st.add_vertex(rows[i + q.x][k + q.y])
	st.index()
	st.generate_normals()
	var m := _mat(color, null, 0.4, gloss)
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return _add(st.commit(), m, Vector3.ZERO, Vector3.ZERO, to)


## words on a thing lying flat: at is their left (or middle) upper corner on y = 0, top away from us
func _words(text: String, at: Vector3, tall: float, color: Color, font := TYPE, wide := 0.0, to: Node3D = null, middle := false, lit := true) -> Label3D:
	var l := Label3D.new()
	l.text = text
	l.font = load(font)
	l.font_size = 64
	l.outline_size = 0
	l.pixel_size = tall / 64.0
	l.modulate = color
	l.shaded = not lit
	l.double_sided = false
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER if middle else HORIZONTAL_ALIGNMENT_LEFT
	l.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	if wide > 0.0:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.width = wide / l.pixel_size
		if not middle:
			l.offset.x = 0.0
	l.position = at
	l.rotation = Vector3(-PI * 0.5, 0, 0)
	l.render_priority = 6
	l.outline_render_priority = 5
	l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	(to if to != null else self).add_child(l)
	return l


func _light(at: Vector3, color: Color, much: float, reach: float, to: Node3D = null) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.light_color = color
	l.light_energy = much
	l.omni_range = reach
	l.position = at
	(to if to != null else self).add_child(l)
	return l


## the dark under a thing that stands on something: the light comes low from the windows, so it reaches a little the other way
func _ground(w: float, d: float, much := 0.8) -> void:
	var under := Node3D.new()
	under.name = "stands"
	add_child(under)
	for l: Array in [[1.35, 0.0, much], [2.1, 0.16, much * 0.5]]:
		var g := GradientTexture2D.new()
		g.width = 64
		g.height = 64
		g.fill = GradientTexture2D.FILL_RADIAL
		g.fill_from = Vector2(0.5, 0.5)
		g.fill_to = Vector2(1.0, 0.5)
		g.gradient = Gradient.new()
		g.gradient.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
		g.gradient.colors = PackedColorArray([Color(0.02, 0.008, 0.0, float(l[2])), Color(0.02, 0.008, 0.0, float(l[2]) * 0.6), Color(0.02, 0.008, 0.0, 0.0)])
		var q := PlaneMesh.new()
		q.size = Vector2(w, d) * float(l[0])
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.albedo_texture = g
		m.render_priority = 2
		_add(q, m, Vector3(0, 0.0012 + 0.0004 * float(l[1]), 0), Vector3.ZERO, under)
	_parts["under"] = [under, minf(w, d) * 0.22]


func _build() -> void:
	var feet: Dictionary = {"tarot_box": [0.10, 0.15], "tarot_cards": [0.09, 0.14], "lens_long": [0.085, 0.085], "lens_short": [0.085, 0.085], "hard_drive": [0.10, 0.15], "teacup": [0.15, 0.15], "saucer": [0.15, 0.15], "script_page": [0.23, 0.30],
		"papers": [0.24, 0.33], "wine": [0.09, 0.09], "watering_can": [0.15, 0.15]}
	if feet.has(kind):
		_ground(feet[kind][0], feet[kind][1], 0.45 if kind in ["script_page", "papers"] else 0.8)
	elif kind.begins_with("laptop"):
		_ground(0.36, 0.26)
	elif kind.begins_with("her_phone"):
		_ground(0.09, 0.17, 0.7)
	match kind:
		"mirror_shard", "mirror_shard_two":
			_shard()
		"teacup", "teacup_only", "saucer":
			_teacup(kind != "saucer", kind != "teacup_only")
		"script_page":
			_page()
		"her_phone", "her_phone_lit", "her_phone_ask", "her_phone_type", "her_phone_sent":
			_phone(kind.trim_prefix("her_phone").trim_prefix("_"))
		"watering_can", "watering_can_pours":
			_can(kind == "watering_can_pours")
		"laptop", "laptop_shuts", "laptop_shut", "laptop_opens", "laptop_page", "laptop_types":
			_laptop()
		"monitor", "monitor_wakes", "monitor_off":
			_monitor()
		"peel":
			_peel()
		"glints":                                    # what the shard makes of the last sun: twelve small lights that wander a little and lead nowhere
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			for i in 12:                                # blades of light in the dusty air, from each piece its own way
				var a := TAU * i / 12.0 + 0.35 * sin(i * 2.7)
				var up := 0.55 + 0.35 * sin(i * 1.9 + 0.6)
				var d := Vector3(cos(a) * cos(up), sin(up), sin(a) * cos(up))
				var side := d.cross(Vector3.UP).normalized()
				var from := Vector3(SEEDS[i][0], 0.004, -SEEDS[i][1])
				var far := from + d * (0.55 + 0.25 * sin(i * 4.1))
				for c: Array in [[from - side * 0.004, Vector2(0, 0)], [from + side * 0.004, Vector2(1, 0)], [far + side * 0.030, Vector2(1, 1)], [from - side * 0.004, Vector2(0, 0)], [far + side * 0.030, Vector2(1, 1)], [far - side * 0.030, Vector2(0, 1)]]:
					st.set_uv(c[1])
					st.set_color(Color(float(i) / 12.0, 0, 0))
					st.add_vertex(c[0])
			var m := ShaderMaterial.new()
			m.shader = Shader.new()
			m.shader.code = "shader_type spatial; render_mode unshaded, blend_add, cull_disabled, depth_draw_never; uniform float clock = 0.0; varying float w; void vertex() { w = COLOR.r * 12.0; } void fragment() { float a = smoothstep(0.0, 0.5, UV.x) * smoothstep(1.0, 0.5, UV.x) * pow(1.0 - UV.y, 1.6); float b = 0.35 + 0.65 * smoothstep(-0.2, 1.0, sin(clock * 0.55 + w * 1.7)); ALBEDO = vec3(1.0, 0.72, 0.38) * a * b * 0.34 * smoothstep(0.0, 2.0, clock); }"
			m.render_priority = 6
			_parts["blades"] = m
			_add(st.commit(), m)
		"tarot_box":
			_box(Vector3(0.079, 0.032, 0.128), Vector3(0, 0.016, 0), Color(0.115, 0.10, 0.095))
			_sheet(Vector2(0.0785, 0.1275), Vector3(0, 0.0325, 0), Color(1, 1, 1) if wear("tarot_box") != null else Color(0.12, 0.13, 0.18), wear("tarot_box"))
		"tarot_cards":
			for i in 7:
				_box(Vector3(0.0715, 0.0038, 0.121), Vector3(0.0016 * sin(i * 2.1), 0.002 + 0.0037 * i, 0.0018 * cos(i * 1.7)), Color(0.66, 0.58, 0.45).darkened(0.12 * (i % 2)), Vector3(0, 0.035 * sin(i * 1.9), 0))
			_sheet(Vector2(0.0705, 0.120), Vector3(0, 0.0272, 0), Color(1, 1, 1) if wear("tarot_moon") != null else Color(0.75, 0.68, 0.52), wear("tarot_moon"))
		"lens_long", "lens_short":
			var tall := 0.135 if kind == "lens_long" else 0.066
			var way := [[0.0, tall - 0.004], [0.0315, tall - 0.004], [0.0325, tall], [0.0362, tall], [0.0370, tall - 0.003], [0.0365, tall - 0.012], [0.0338, tall - 0.014]]
			var n := 3 if kind == "lens_long" else 1
			for i in n:                              # rubber rings, turned by somebody's fingers for years
				var y1 := tall * (0.80 - 0.25 * i) - (0.0 if n > 1 else 0.012)
				way.append_array([[0.0336, y1], [0.0353, y1 - 0.001], [0.0353, y1 - 0.013], [0.0336, y1 - 0.014]])
			way.append_array([[0.0332, 0.008], [0.0315, 0.006], [0.0315, 0.0], [0.0, 0.0]])
			_lathe(way, null, Color(0.062, 0.060, 0.064), false, 0.55)
			_lathe([[0.0343, tall * 0.872], [0.0345, tall * 0.866], [0.0343, tall * 0.860]], null, Color(0.62, 0.10, 0.07))
			_eye(0.0305, tall - 0.0032)
		"office_chair":                              # the one the paintings show at her desk, for when she sits in it: black, its arms worn
			var hide := Color(0.013, 0.0105, 0.010)
			_soft(Vector3(0.50, 0.085, 0.48), Vector3(0, 0.485, 0.02), hide)
			_soft(Vector3(0.47, 0.56, 0.075), Vector3(0, 0.86, -0.215), hide.lightened(0.02), Vector3(-0.10, 0, 0))
			_box(Vector3(0.05, 0.30, 0.02), Vector3(0, 0.60, -0.235), Color(0.05, 0.05, 0.05))
			for x: float in [-1.0, 1.0]:
				_soft(Vector3(0.055, 0.035, 0.27), Vector3(x * 0.275, 0.70, 0.0), Color(0.055, 0.045, 0.040))
				_rod(0.012, 0.012, 0.22, Vector3(x * 0.275, 0.59, -0.02), Color(0.06, 0.06, 0.06))
			_rod(0.026, 0.026, 0.36, Vector3(0, 0.27, 0.0), Color(0.07, 0.07, 0.07))
			for i in 5:
				var a := TAU * i / 5.0 + 0.3
				_box(Vector3(0.045, 0.030, 0.30), Vector3(sin(a) * 0.15, 0.085, cos(a) * 0.15), Color(0.05, 0.05, 0.05), Vector3(0.10, a, 0))
				_rod(0.026, 0.026, 0.022, Vector3(sin(a) * 0.29, 0.030, cos(a) * 0.29), Color(0.03, 0.03, 0.03), Vector3(0, a, PI * 0.5))
		"hard_drive":
			_box(Vector3(0.082, 0.021, 0.128), Vector3(0, 0.0105, 0), Color(0.16, 0.165, 0.18))
			_box(Vector3(0.076, 0.002, 0.120), Vector3(0, 0.022, 0), Color(0.24, 0.245, 0.26))
			_box(Vector3(0.050, 0.0006, 0.026), Vector3(0, 0.0233, 0.030), Color(0.86, 0.80, 0.66), Vector3(0, 0.03, 0))
			_words("whispers / s2", Vector3(-0.022, 0.0240, 0.021), 0.0115, Color(0.12, 0.10, 0.18), HAND, 0.0, null, false, false)
			var led := _box(Vector3(0.005, 0.003, 0.002), Vector3(0.030, 0.013, 0.0645), Color(0.35, 0.65, 1.0))
			(led.material_override as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			_parts["led"] = led
			_tube([Vector3(0, 0.010, -0.064), Vector3(0.01, 0.008, -0.10), Vector3(0.06, 0.004, -0.13), Vector3(0.11, 0.004, -0.10), Vector3(0.13, 0.004, -0.03)], 0.0021, 0.0021, Color(0.05, 0.05, 0.055))
		"wine":
			_lathe([[0.0, 0.003], [0.034, 0.004], [0.036, 0.0025], [0.0, 0.0]], null, Color(0.80, 0.84, 0.86, 0.30), false, 0.9)
			_rod(0.0036, 0.0036, 0.078, Vector3(0, 0.043, 0), Color(0.80, 0.84, 0.86, 0.34), Vector3.ZERO, null, 0.1, 0.9)
			_lathe([[0.004, 0.082], [0.024, 0.090], [0.037, 0.108], [0.0385, 0.123], [0.0, 0.124]], null, Color(0.21, 0.012, 0.028, 0.97), true, 0.8)
			_lathe([[0.004, 0.081], [0.0255, 0.089], [0.039, 0.108], [0.0405, 0.128], [0.036, 0.158], [0.031, 0.178]], null, Color(0.85, 0.88, 0.90, 0.17), true, 0.95)
		"papers":
			for i in 5:
				_box(Vector3(0.21, 0.0011, 0.297), Vector3(0.006 * sin(i * 2.3), 0.0008 + 0.0013 * i, 0.008 * cos(i * 1.9)), Color(0.83, 0.77, 0.64).darkened(0.05 * (i % 3)), Vector3(0, 0.09 * sin(i * 1.7), 0))
			var page := Node3D.new()                  # a typed page: her show's name and what stands in it, in the words of the chapter itself
			page.position = Vector3(0.006 * sin(4 * 2.3), 0.0071, 0.008 * cos(4 * 1.9))
			page.rotation.y = 0.09 * sin(4 * 1.7)
			add_child(page)
			var ink := Color(0.17, 0.14, 0.13)
			var y := -0.128
			for l: Array in [["WHISPERS FROM THE LIMINAL", 0.0100, -0.060, 0.016], ["INT. BUNGALOW. DUSK.", 0.0078, -0.084, 0.012], ["Illusion was the real power. Control the perception, control the reality.", 0.0078, -0.084, 0.028],
					["ELICIA", 0.0078, -0.012, 0.0095], ["(to no one)", 0.0078, -0.022, 0.0095], ["Realize free will is an illusion and embrace the comforting void.", 0.0078, -0.052, 0.031],
					["The set starts to collapse around the actors.", 0.0078, -0.084, 0.020], ["ELICIA", 0.0078, -0.012, 0.0095], ["Define okay.", 0.0078, -0.052, 0.015], ["CUT TO:", 0.0078, 0.050, 0.014]]:
				_words(l[0], Vector3(l[2], 0.0008, y), l[1], ink, TYPE, 0.168 if l[2] < -0.055 else 0.118, page, false, false)
				y += l[3] * 1.25
		"packing_tape":
			var t := TorusMesh.new()
			t.inner_radius = 0.038
			t.outer_radius = 0.052
			_add(t, _mat(Color(0.62, 0.45, 0.24), null, 0.35, 0.5), Vector3(0, 0.024, 0)).scale = Vector3(1, 3.2, 1)


## the coated glass of a lens
func _eye(r: float, y: float) -> void:
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = "shader_type spatial; render_mode unshaded, depth_draw_always; void fragment() { vec2 p = UV * 2.0 - 1.0; float r = length(p); vec3 v = normalize(VIEW); float s = clamp(dot(normalize(NORMAL), v), 0.0, 1.0); vec2 q = p - (v.xy) * 0.55; float a = smoothstep(0.34, 0.0, length(q - vec2(0.18, -0.22))); float b = smoothstep(0.22, 0.0, length(q + vec2(0.24, -0.12))); vec3 c = vec3(0.012, 0.010, 0.018) + vec3(0.42, 0.20, 0.55) * a * 0.55 + vec3(0.95, 0.62, 0.25) * b * 0.8 + vec3(0.10, 0.30, 0.22) * smoothstep(0.5, 0.95, r) * (1.0 - s) ; c *= smoothstep(1.0, 0.93, r); c += vec3(0.10) * smoothstep(0.03, 0.0, abs(r - 0.72)) * 0.5; ALBEDO = c; ALPHA = 1.0; }"
	m.render_priority = 4
	var q := PlaneMesh.new()
	q.size = Vector2.ONE * r * 2.0
	_add(q, m, Vector3(0, y, 0))


# ---- her mother's teacup
func _teacup(cup: bool, dish: bool) -> void:
	var y := 0.0
	if dish:
		_lathe([[0.0, 0.003], [0.030, 0.003], [0.050, 0.007], [0.071, 0.0145], [0.0735, 0.0150], [0.0715, 0.0128], [0.050, 0.0045], [0.030, 0.0005], [0.0, 0.0005]], null, Color(0.86, 0.80, 0.69))
		_lathe([[0.0718, 0.0152], [0.0742, 0.0156], [0.0742, 0.0144]], null, Color(0.62, 0.43, 0.16), false, 0.8)
		y = 0.0035
	if not cup:
		return
	var tex := wear("teacup")
	var body := [[0.0478, 0.0665], [0.0455, 0.0555], [0.0415, 0.0465], [0.0375, 0.0385], [0.0320, 0.0285], [0.0245, 0.0185], [0.0200, 0.0130], [0.0205, 0.0085], [0.0248, 0.0010]]
	for r: Array in body:
		r[1] += y
	_lathe(body, tex, Color(1.0, 0.97, 0.92) if tex != null else Color(0.88, 0.82, 0.72))
	_lathe([[0.0470, 0.0662 + y], [0.0440, 0.0550 + y], [0.0360, 0.0390 + y], [0.0240, 0.0230 + y], [0.0, 0.0195 + y]], null, Color(0.80, 0.74, 0.62), true)
	_lathe([[0.0466, 0.0660 + y], [0.0474, 0.0676 + y], [0.0484, 0.0662 + y]], null, Color(0.66, 0.46, 0.17), false, 0.8)
	_tube([Vector3(0.0425, 0.0535 + y, 0), Vector3(0.0530, 0.0625 + y, 0), Vector3(0.0645, 0.0635 + y, 0), Vector3(0.0735, 0.0555 + y, 0), Vector3(0.0735, 0.0435 + y, 0), Vector3(0.0645, 0.0325 + y, 0), Vector3(0.0480, 0.0255 + y, 0), Vector3(0.0255, 0.0205 + y, 0)], 0.0034, 0.0026, Color(0.86, 0.79, 0.66))
	_tube([Vector3(0.0535, 0.0656 + y, 0), Vector3(0.0650, 0.0669 + y, 0), Vector3(0.0766, 0.0568 + y, 0), Vector3(0.0766, 0.0425 + y, 0)], 0.0014, 0.0014, Color(0.66, 0.46, 0.17), 0.8)


# ---- the page from the episode she owes
func _page() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 12 * 16:
		for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
			var uv := (Vector2(i % 12, i / 12) + c) / Vector2(12, 16)
			st.set_uv(uv)
			st.set_smooth_group(0)
			st.add_vertex(Vector3((uv.x - 0.5) * 0.210, 0.0, (uv.y - 0.5) * 0.280))
	st.index()
	st.generate_normals()
	var m := _mat(Color(0.86, 0.80, 0.67))
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	_add(st.commit(), m)
	var ink := Color(0.13, 0.10, 0.10)
	_words("WHISPERS FROM THE LIMINAL", Vector3(-0.088, 0.0008, -0.128), 0.0118, ink, TYPE, 0.0, null, false, false)
	_words("choose your own adventure", Vector3(-0.088, 0.0008, -0.110), 0.0086, ink, TYPE, 0.0, null, false, false)
	var y := -0.082
	for o: Array in [["OPTION A", "Confront the shadow self in the abandoned slaughterhouse."], ["OPTION B", "Attend the interdimensional tea party with the sentient mannequins."], ["OPTION C", "Realize free will is an illusion and embrace the comforting void."]]:
		_words(o[0], Vector3(-0.088, 0.0008, y), 0.0112, ink, TYPE, 0.0, null, false, false)
		_words(o[1], Vector3(-0.088, 0.0008, y + 0.0155), 0.0098, ink, TYPE, 0.172, null, false, false)
		y += 0.062
	for i in 14:                                  # a ring round the last one, in red pencil
		var a := TAU * i / 14.0
		var b := TAU * (i + 1.25) / 14.0
		var p := Vector3(cos(a) * 0.092, 0.0010, 0.066 + sin(a) * 0.027 + 0.002 * sin(a * 3.0))
		var q := Vector3(cos(b) * 0.093, 0.0010, 0.066 + sin(b) * 0.028 + 0.002 * sin(b * 3.0))
		_box(Vector3(p.distance_to(q), 0.0002, 0.0013), (p + q) * 0.5, Color(0.62, 0.13, 0.10), Vector3(0, -atan2(q.z - p.z, q.x - p.x), 0))
	_words("?", Vector3(0.074, 0.0009, 0.088), 0.034, Color(0.62, 0.13, 0.10), HAND, 0.0, null, false, false)
	_box(Vector3(0.0012, 0.0002, 0.262), Vector3(-0.0965, 0.0006, 0), Color(0.62, 0.36, 0.33))


# ---- her phone, face up
func _phone(how: String) -> void:
	_box(Vector3(0.072, 0.0076, 0.150), Vector3(0, 0.0038, 0), Color(0.055, 0.055, 0.065))
	for x: float in [-1.0, 1.0]:
		_rod(0.0038, 0.0038, 0.150, Vector3(x * 0.036, 0.0038, 0), Color(0.12, 0.12, 0.135), Vector3(PI * 0.5, 0, 0))
	var on := how != ""
	_sheet(Vector2(0.0675, 0.1445), Vector3(0, 0.0079, 0), Color(0.055, 0.060, 0.080) if on else Color(0.014, 0.014, 0.018), null, null, on)
	if not on:
		return
	var pale := Color(0.90, 0.92, 0.95)
	var dim := Color(0.52, 0.56, 0.62)
	var glow := _light(Vector3(0, 0.22, 0.04), Color(0.66, 0.78, 1.0), 0.10, 0.75)
	_parts["glow"] = glow
	if how == "lit":
		_words("7:42", Vector3(0, 0.0086, -0.056), 0.026, pale, SANS, 0.066, null, true)
		_sheet(Vector2(0.060, 0.021), Vector3(0, 0.0082, 0.000), Color(0.16, 0.175, 0.22), null, null, true)
		_words("1 new message", Vector3(0, 0.0086, -0.0045), 0.0070, pale, SANS, 0.058, null, true)
		return
	_words("Mackenzie Roberts", Vector3(0, 0.0086, -0.0655), 0.0072, pale, SANS, 0.066, null, true)
	_words("7:42 PM", Vector3(0, 0.0086, -0.046), 0.0056, dim, SANS, 0.066, null, true)
	_bubble(Vector3(-0.0062, 0.0082, -0.0275), Vector2(0.0475, 0.0145), Color(0.21, 0.225, 0.27))
	_words("Are you okay.", Vector3(-0.0275, 0.0087, -0.0316), 0.0070, pale, SANS)
	if how == "ask":
		return
	if how == "sent":
		_bubble(Vector3(0.0095, 0.0082, -0.0085), Vector2(0.0465, 0.0145), Color(0.16, 0.36, 0.60))
		_words("Define okay.", Vector3(-0.0110, 0.0087, -0.0126), 0.0072, pale, SANS)
		_words("Delivered", Vector3(0.0105, 0.0087, 0.0010), 0.0048, dim, SANS)
	_bubble(Vector3(-0.003, 0.0082, 0.0145), Vector2(0.056, 0.0125), Color(0.10, 0.108, 0.135))
	_parts["typed"] = _words("", Vector3(-0.028, 0.0087, 0.0108), 0.0074, pale, SANS)
	for r in 3:
		for i in [10, 9, 7][r]:
			var w := 0.0056
			_sheet(Vector2(w - 0.0008, 0.0082), Vector3((i - ([10, 9, 7][r] - 1) * 0.5) * 0.00655, 0.0082, 0.0305 + r * 0.0105), Color(0.24, 0.25, 0.29), null, null, true)
			_words("QWERTYUIOPASDFGHJKLZXCVBNM"[[0, 10, 19][r] + i], Vector3((i - ([10, 9, 7][r] - 1) * 0.5) * 0.00655, 0.0087, 0.0277 + r * 0.0105), 0.0052, pale, SANS, 0.006, null, true)
	_sheet(Vector2(0.034, 0.0078), Vector3(0, 0.0082, 0.0622), Color(0.24, 0.25, 0.29), null, null, true)


func _bubble(at: Vector3, size: Vector2, color: Color) -> void:
	var q := PlaneMesh.new()
	q.size = size
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = "shader_type spatial; render_mode unshaded; uniform vec3 c; uniform vec2 s; void fragment() { vec2 p = abs(UV - 0.5) * s; float r = 0.0052; vec2 d = p - s * 0.5 + r; float e = length(max(d, 0.0)) - r; ALBEDO = c; ALPHA = 1.0 - smoothstep(-0.0002, 0.0002, e); }"
	m.set_shader_parameter("c", Vector3(color.r, color.g, color.b))
	m.set_shader_parameter("s", size)
	m.render_priority = 5
	_add(q, m, at)


# ---- the watering can: copper gone dull, its handle over the top
func _can(pours: bool) -> void:
	var c := Color(0.40, 0.235, 0.14)
	_lathe([[0.0, 0.0], [0.058, 0.0005], [0.0625, 0.002], [0.0632, 0.005], [0.0622, 0.008], [0.0600, 0.010], [0.0590, 0.030], [0.0575, 0.052], [0.0582, 0.0545], [0.0582, 0.0570], [0.0568, 0.0595], [0.0530, 0.082], [0.0485, 0.098], [0.0470, 0.1025], [0.0480, 0.1040], [0.0478, 0.1062], [0.0455, 0.1070]], null, c, true, 0.75)
	_lathe([[0.0455, 0.1070], [0.0440, 0.1055], [0.0445, 0.098], [0.0520, 0.060], [0.0530, 0.050]], null, Color(0.20, 0.10, 0.05), true, 0.3)
	_lathe([[0.0, 0.068], [0.050, 0.068], [0.0512, 0.0684]], null, Color(0.05, 0.045, 0.04), true, 1.0)      # what is in it
	_lathe([[0.0, 0.0], [0.0001, 0.0]], null, c, true, 0.5)
	_tube([Vector3(0.052, 0.026, 0), Vector3(0.078, 0.040, 0), Vector3(0.102, 0.072, 0), Vector3(0.128, 0.108, 0), Vector3(0.160, 0.133, 0)], 0.0140, 0.0056, c.lightened(0.03), 0.75)
	_tube([Vector3(0.0535, 0.020, 0), Vector3(0.0570, 0.029, 0), Vector3(0.0560, 0.041, 0)], 0.0175, 0.0150, c.darkened(0.18), 0.5)      # where it is soldered on
	_rod(0.0062, 0.0125, 0.013, Vector3(0.1655, 0.1375, 0), c.lightened(0.05), Vector3(0, 0, -0.88), null, 0.35, 0.7)
	_tube([Vector3(0.100, 0.070, 0), Vector3(0.075, 0.090, 0), Vector3(0.047, 0.100, 0)], 0.0022, 0.0022, c.darkened(0.1), 0.7)            # the stay between the spout and the rim
	_tube([Vector3(0.034, 0.104, 0), Vector3(0.033, 0.140, 0), Vector3(0.020, 0.163, 0), Vector3(-0.012, 0.172, 0), Vector3(-0.044, 0.163, 0), Vector3(-0.070, 0.135, 0), Vector3(-0.078, 0.095, 0), Vector3(-0.071, 0.058, 0), Vector3(-0.056, 0.036, 0)], 0.0052, 0.0050, c.darkened(0.10), 0.75)
	for z: float in [-0.0105, 0.0105]:                                                                                                  # rivets
		_rod(0.0024, 0.0018, 0.0016, Vector3(-0.0600, 0.036, z), c.lightened(0.15), Vector3(0, 0, PI * 0.5), null, 0.3, 0.8)
	if pours:                                                                                                                           # into the basil on the sill (Andy: "Elicia watering the window sill, not the plant")
		var lip := Node3D.new()
		lip.position = Vector3(0.1700, 0.1415, 0)
		add_child(lip)
		var p := preload("res://scripts/vn/Pour.gd").new()
		p.mouth = lip
		p.into = BASIL
		p.rim = 0.050
		p.thick = 0.0046
		p.tone = Color(1.0, 0.90, 0.74)
		add_child(p)
		_parts["pour"] = p


# ---- the laptop: its keys toward +z, the lid's hinge at -z. "laptop" plays the cut, "laptop_page" is a page not yet begun
func _laptop() -> void:
	var grey := Color(0.20, 0.205, 0.22)
	_box(Vector3(0.330, 0.014, 0.225), Vector3(0, 0.007, 0), grey)
	_box(Vector3(0.292, 0.0012, 0.108), Vector3(0, 0.0144, -0.036), Color(0.055, 0.055, 0.062))
	for r in 5:
		for i in 14:
			_box(Vector3(0.0178, 0.0022, 0.0176), Vector3(-0.1355 + i * 0.02085, 0.0155, -0.0795 + r * 0.0212), Color(0.095, 0.095, 0.105))
	_box(Vector3(0.105, 0.0006, 0.066), Vector3(0, 0.0143, 0.062), Color(0.165, 0.17, 0.185))
	var lid := Node3D.new()
	lid.position = Vector3(0, 0.015, -0.111)
	add_child(lid)
	_parts["lid"] = lid
	_box(Vector3(0.330, 0.218, 0.0062), Vector3(0, 0.109, -0.0031), grey, Vector3.ZERO, lid)
	_box(Vector3(0.322, 0.210, 0.0010), Vector3(0, 0.109, 0.0004), Color(0.02, 0.02, 0.024), Vector3.ZERO, lid)
	_rod(0.013, 0.013, 0.0006, Vector3(0, 0.112, -0.0064), Color(0.42, 0.43, 0.46), Vector3(PI * 0.5, 0, 0), lid)
	var q := QuadMesh.new()
	q.size = Vector2(0.306, 0.1912)
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = SCREEN
	m.set_shader_parameter("cut", wear("anya_cut"))
	m.set_shader_parameter("page", 1.0 if kind in ["laptop_opens", "laptop_page", "laptop_types"] else 0.0)
	m.render_priority = 5
	_parts["screen"] = _add(q, m, Vector3(0, 0.111, 0.0014), Vector3.ZERO, lid)
	_parts["glow"] = _light(Vector3(0, 0.12, 0.10), Color(0.70, 0.80, 1.0), 0.16, 1.0, lid)
	if kind in ["laptop_opens", "laptop_page", "laptop_types"]:
		var ink := Color(0.16, 0.15, 0.17)
		var l := _words("", Vector3(-0.092, 0.176, 0.0022), 0.0092, ink, TYPE, 0.184, lid)
		l.rotation = Vector3.ZERO
		_parts["typed"] = l
	_swing(0.0)


const SCREEN := "
shader_type spatial;
render_mode unshaded;
uniform sampler2D cut : source_color, filter_linear_mipmap_anisotropic;
uniform float page = 0.0;
uniform float on = 1.0;
uniform float clock = 0.0;
void fragment() {
	vec2 u = UV;
	vec3 c;
	if (page > 0.5) {
		c = mix(vec3(0.16, 0.165, 0.18), vec3(0.83, 0.82, 0.78), step(0.18, u.x) * step(u.x, 0.82) * step(0.085, u.y));
		c = mix(c, vec3(0.22, 0.225, 0.245), step(u.y, 0.055));
	} else {
		vec2 a = vec2(476.0, 40.0) / vec2(1280.0, 800.0), b = vec2(1266.0, 568.0) / vec2(1280.0, 800.0);
		vec2 q = (u - a) / (b - a);
		if (q.x > 0.0 && q.x < 1.0 && q.y > 0.0 && q.y < 1.0) {                // the picture itself runs: it breathes, its grain moves, a line drops through it
			float n = floor(clock * 12.0);
			vec2 j = vec2(sin(n * 12.7), cos(n * 7.9)) * 0.0011;
			vec2 z = (q - vec2(0.42, 0.40)) * (0.965 - 0.02 * sin(clock * 0.23)) + vec2(0.42, 0.40) + j + vec2(0.004 * sin(clock * 0.4), 0.003 * cos(clock * 0.31));
			c = texture(cut, a + z * (b - a)).rgb;
			c *= 1.0 + 0.05 * sin(clock * 9.0 + sin(clock * 3.1) * 3.0) + 0.05 * (fract(sin(dot(floor(q * vec2(300.0, 200.0)) + n, vec2(12.98, 78.2))) * 43758.5) - 0.5);
			c += vec3(0.05) * smoothstep(0.02, 0.0, abs(q.y - fract(clock * 0.13)));
		} else {
			c = texture(cut, u).rgb;
			float at = 0.10 + 0.8 * fract(0.22 + clock * 0.0085);
			c = mix(c, vec3(0.95, 0.30, 0.22), smoothstep(0.0016, 0.0008, abs(u.x - at)) * step(0.73, u.y) * step(u.y, 0.985));
		}
	}
	ALBEDO = c * c * 0.0 + c * on * 0.92;
	ALPHA = 1.0;
}
"


## the big screen over her desk, just before the one that is painted there (Andy's three pictures of it agree to a centimetre)
func _monitor() -> void:
	var c := [Vector3(0, 0.185, -0.332), Vector3(0, 0.185, 0.332), Vector3(0, -0.185, 0.332), Vector3(0, -0.185, -0.332)]      # it stands in the set's own frame (tools/splat/bungalow)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i: int in [0, 1, 2, 0, 2, 3]:
		st.set_uv([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)][i])
		st.set_normal(Vector3(-1, 0, 0))
		st.add_vertex(c[i])
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = SCREEN.replace("render_mode unshaded;", "render_mode unshaded, cull_disabled;")
	m.set_shader_parameter("cut", wear("anya_cut"))
	m.set_shader_parameter("on", 0.0 if kind != "monitor" else 0.86)
	m.render_priority = 2
	_parts["screen"] = _add(st.commit(), m)
	if kind != "monitor_off":
		_parts["glow"] = _light(Vector3(-0.42, 0.02, 0.0), Color(0.70, 0.78, 1.0), 0.0 if kind == "monitor_wakes" else 0.24, 1.7)


## the wallpaper by the bedroom door: it lets go along the seam a little further, and stops. The thing's own spot
## is the seam (the door's casing) at the foot of the loose piece; the paper still holds along a line right of it,
## and what is loose rolls off that line into the room. `go` is how far it has let go
const PEEL_SHAPE := "uniform float go = 0.0; const float TALL = 0.56; float wide(float h) { float low = mix(0.40, 0.03, go); float k = clamp((h - low) / (1.0 - low), 0.0, 1.0); return mix(0.045, 0.105, go) * pow(sin(3.14159 * pow(k, 0.80)), 0.72) * (1.0 + 0.05 * sin(h * 17.0) + 0.025 * sin(h * 39.0 + 1.0)); }"


func _peel() -> void:
	var sheet := PlaneMesh.new()
	sheet.orientation = PlaneMesh.FACE_Z
	sheet.size = Vector2(1.0, 1.0)
	sheet.subdivide_width = 24
	sheet.subdivide_depth = 90
	sheet.center_offset = Vector3(0.5, 0.5, 0)
	sheet.custom_aabb = AABB(Vector3(-0.1, -0.1, -0.1), Vector3(0.4, 0.7, 0.3))
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = "shader_type spatial; render_mode unshaded, cull_disabled; uniform sampler2D skin : source_color, filter_linear_mipmap, repeat_enable; uniform vec3 lit = vec3(0.58, 0.345, 0.150); " + PEEL_SHAPE + " varying float turned; varying float thin; void vertex() { float h = 1.0 - UV.y; float w = wide(h); float s = (1.0 - UV.x) * w - (1.0 - UV.x) * 0.004 * (sin(h * 130.0) * sin(h * 53.0) + 0.6 * sin(h * 310.0 + 2.0)); float r = mix(0.034, 0.026, go) * (0.90 + 0.35 * h); float a = s / r; vec3 v = vec3(w - r * sin(a), h * TALL + 0.010 * (1.0 - cos(a)) * (h - 0.4), 0.0006 + r * (1.0 - cos(a))); turned = a; thin = w; UV = vec2((w - s) / 0.17, 1.0 - h); VERTEX = v; } void fragment() { if (thin < 0.0015) discard; vec3 c; float way = cos(turned); if (FRONT_FACING) { c = texture(skin, UV).rgb * lit * (0.55 + 0.45 * way + 0.25 * sin(turned)); } else { float g = fract(sin(dot(floor(UV * vec2(230.0, 640.0)), vec2(12.9, 78.2))) * 43758.5); c = vec3(0.62, 0.50, 0.36) * lit * (0.86 + 0.16 * g) * (0.62 - 0.55 * way); } ALBEDO = c; }"
	m.set_shader_parameter("skin", wear("peel"))
	var bare := ShaderMaterial.new()          # what comes to light behind it: old brown plaster, dark where the paper shades it
	bare.shader = Shader.new()
	bare.shader.code = "shader_type spatial; render_mode unshaded; uniform vec3 lit = vec3(0.58, 0.345, 0.150); " + PEEL_SHAPE + " varying vec2 at; varying float thin; void vertex() { float h = 1.0 - UV.y; float w = wide(h); at = vec2(UV.x, h); thin = w; VERTEX = vec3(UV.x * w, h * TALL, 0.0003); } float n(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); vec4 q = fract(sin(vec4(dot(i, vec2(12.9, 78.2)), dot(i + vec2(1, 0), vec2(12.9, 78.2)), dot(i + vec2(0, 1), vec2(12.9, 78.2)), dot(i + vec2(1, 1), vec2(12.9, 78.2)))) * 43758.5); return mix(mix(q.x, q.y, f.x), mix(q.z, q.w, f.x), f.y); } void fragment() { if (thin < 0.0015) discard; vec2 p = vec2(at.x * thin, at.y * TALL); float g = 0.5 * n(p * 90.0) + 0.3 * n(p * 240.0) + 0.2 * n(p * 700.0); vec3 c = mix(vec3(0.27, 0.17, 0.10), vec3(0.50, 0.38, 0.26), g); ALBEDO = c * lit * mix(0.95, 0.34, smoothstep(0.35, 1.0, at.x)); }"
	_parts["bare"] = _add(sheet, bare)
	_parts["paper"] = _add(sheet, m)


func _swing(t: float) -> void:
	var lid: Node3D = _parts["lid"]
	var open := 1.0
	match kind:
		"laptop_shut":
			open = 0.0
		"laptop_shuts":
			open = 1.0 - clampf(pow(t / 0.26, 1.7), 0.0, 1.0)
		"laptop_opens":
			open = smoothstep(0.0, 1.0, clampf(t / 1.25, 0.0, 1.0))
	lid.rotation.x = lerpf(PI * 0.5 - 0.004, -0.30, open)
	var bright := smoothstep(0.12, 0.6, open)
	((_parts["screen"] as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("on", bright)
	(_parts["glow"] as OmniLight3D).light_energy = 0.16 * bright


# ---- the mirror shard: a dozen of her, every one a little different. It really looks at her: a small camera sits where the glass is.
const RIM := [[-0.010, 0.118], [0.022, 0.121], [0.052, 0.112], [0.056, 0.060], [0.060, 0.018], [0.041, -0.048], [0.022, -0.092], [0.006, -0.112], [-0.020, -0.098], [-0.047, -0.030], [-0.044, 0.022], [-0.036, 0.062], [-0.020, 0.092]]
const SEEDS := [[-0.012, 0.094], [0.012, 0.098], [0.041, 0.090], [-0.026, 0.044], [0.012, 0.055], [0.044, 0.045], [-0.034, 0.000], [-0.004, 0.010], [0.036, -0.002], [-0.028, -0.055], [0.004, -0.040], [0.009, -0.088]]

func _shard() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := RIM.size()
	for z: float in [0.0018, -0.0018]:            # the glass, and its black back
		for i in n:
			var a := Vector2(RIM[i][0], RIM[i][1])
			var b := Vector2(RIM[(i + 1) % n][0], RIM[(i + 1) % n][1])
			for p: Vector2 in ([Vector2.ZERO, a, b] if z > 0.0 else [Vector2.ZERO, b, a]):
				st.set_normal(Vector3(0, 0, signf(z)))
				st.set_uv(p)
				st.set_color(Color.WHITE if z > 0.0 else Color.BLACK)
				st.add_vertex(Vector3(p.x, p.y, z))
	for i in n:                                    # its edge
		var a := Vector2(RIM[i][0], RIM[i][1])
		var b := Vector2(RIM[(i + 1) % n][0], RIM[(i + 1) % n][1])
		var out := Vector3(a.x + b.x, a.y + b.y, 0).normalized()
		for c: Array in [[a, 1.0], [b, 1.0], [b, -1.0], [a, 1.0], [b, -1.0], [a, -1.0]]:
			st.set_normal(out)
			st.set_uv(c[0])
			st.set_color(Color(0.5, 0.5, 0.5))
			st.add_vertex(Vector3(c[0].x, c[0].y, 0.0018 * c[1]))
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = GLASS
	m.render_priority = 4
	var seeds := PackedVector2Array()
	var broke: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://resources/stages/sets/elicia_mirror.json"))      # how it broke (tools/splat/things/cracks.py)
	for s: Array in (broke["seeds"] if broke is Dictionary else SEEDS):
		seeds.append(Vector2(s[0], s[1]))
	if broke is Dictionary:
		var cracks := wear("cracks", false)
		m.set_shader_parameter("cracks", cracks)
		m.set_shader_parameter("ids", cracks)
		m.set_shader_parameter("whole", cracks == null)
		m.set_shader_parameter("box", Vector4(broke["box"][0], broke["box"][1], broke["box"][2], broke["box"][3]))
		m.set_shader_parameter("hit", Vector2(broke["hit"][0], broke["hit"][1]))
		var laugh := []                            # the three pieces where she laughs: big ones, not beside each other
		for want: Vector2 in [Vector2(0.012, 0.085), Vector2(-0.028, 0.004), Vector2(0.020, -0.035)]:
			var near := 0
			for i in seeds.size():
				if seeds[i].distance_to(want) < seeds[near].distance_to(want) and float(broke["seeds"][i][2]) > 500.0:
					near = i
			laugh.append(near)
		m.set_shader_parameter("laugh", Vector3i(laugh[0], laugh[1], laugh[2]))
	var rim := PackedVector2Array()
	for s: Array in RIM:
		rim.append(Vector2(s[0], s[1]))
	m.set_shader_parameter("seeds", seeds)
	m.set_shader_parameter("rim", rim)
	m.set_shader_parameter("two", 1.0 if kind == "mirror_shard_two" else 0.0)
	_parts["glass"] = m
	_add(st.commit(), m)
	_eyes("her", "elicia")
	if kind == "mirror_shard_two":
		_eyes("other", "elicia_two")


func _eyes(slot: String, who: String) -> void:
	var v := SubViewport.new()
	v.size = Vector2i(1024, 1024)
	v.transparent_bg = true
	v.msaa_3d = Viewport.MSAA_4X
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(v)
	var c := Camera3D.new()
	c.near = 0.03
	c.far = 6.0
	v.add_child(c)
	c.current = true
	_parts["eye_" + slot] = c
	_parts["view_" + slot] = v
	_parts["who_" + slot] = who
	(_parts["glass"] as ShaderMaterial).set_shader_parameter(slot, v.get_texture())


func _look_back() -> void:
	var stage: Node = get_parent()
	while stage != null and not stage.has_method("face_of"):
		stage = stage.get_parent()
	if stage == null:
		return
	var lens: Camera3D = stage.get("camera")
	var seen := lens == null or (lens.is_position_in_frustum(global_position) and lens.global_position.distance_to(global_position) < 40.0 / maxf(lens.fov, 5.0))
	for slot: String in ["her", "other"]:          # what is in it is only drawn for somebody who can see it
		if not _parts.has("eye_" + slot):
			continue
		(_parts["view_" + slot] as SubViewport).render_target_update_mode = SubViewport.UPDATE_ALWAYS if seen else SubViewport.UPDATE_DISABLED
		var cast: Dictionary = stage.get("_who")
		var who := String(_parts["who_" + slot])
		if not cast.has(who):
			continue
		var c: Camera3D = _parts["eye_" + slot]
		c.cull_mask = int(cast[who]["layer"])
		var face: Vector3 = stage.call("face_of", who)
		var at := global_position
		if at.distance_to(face) < 0.12:
			continue
		at = face + (at - face).normalized() * maxf(at.distance_to(face), 0.36)
		c.global_position = at
		c.look_at(face + Vector3(0, 0.012, 0))
		c.fov = clampf(rad_to_deg(2.0 * atan(0.31 / at.distance_to(face))), 3.0, 90.0)


const GLASS := "
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_always;
uniform sampler2D her : source_color, filter_linear, repeat_disable;
uniform sampler2D other : source_color, filter_linear, repeat_disable;
uniform vec2 seeds[32];
uniform sampler2D cracks : filter_linear, repeat_disable;
uniform sampler2D ids : filter_nearest, repeat_disable;
uniform bool whole = false;
uniform vec4 box;
uniform vec2 hit;
uniform ivec3 laugh = ivec3(-1);
uniform vec2 rim[13];
uniform float two = 0.0;
uniform float clock = 0.0;
varying vec3 kind;
float h(float n) { return fract(sin(n * 127.1 + 3.7) * 43758.5453); }
void vertex() { kind = COLOR.rgb; }
void fragment() {
	vec2 p = UV;
	ALPHA = 1.0;
	if (kind.r < 0.25) {
		vec2 g = p * 46.0;                       // the back: old copper paint over the silver, rubbed thin and flaked at the edge
		vec2 f = fract(g);
		f = f * f * (3.0 - 2.0 * f);
		float n = mix(mix(h(floor(g.x) + floor(g.y) * 57.0), h(floor(g.x) + 1.0 + floor(g.y) * 57.0), f.x), mix(h(floor(g.x) + (floor(g.y) + 1.0) * 57.0), h(floor(g.x) + 1.0 + (floor(g.y) + 1.0) * 57.0), f.x), f.y);
		float edge = 9.0;
		for (int i = 0; i < 13; i++) {
			vec2 u = rim[i], v = rim[(i + 1) % 13];
			vec2 d = v - u;
			edge = min(edge, length(p - u - d * clamp(dot(p - u, d) / dot(d, d), 0.0, 1.0)));
		}
		vec3 c = mix(vec3(0.115, 0.058, 0.034), vec3(0.205, 0.108, 0.060), n) * (0.80 + 0.35 * smoothstep(-0.10, 0.10, p.y - p.x));
		c = mix(vec3(0.30, 0.25, 0.19), c, smoothstep(0.0008, 0.0042, edge + 0.0030 * (n - 0.5)));
		c += vec3(0.05, 0.035, 0.022) * smoothstep(0.00035, 0.0, abs(dot(p, vec2(0.83, 0.55)) - 0.011 + 0.002 * n));
		ALBEDO = c;
	} else if (kind.r < 0.75) {
		float g = 0.5 + 0.5 * sin(p.x * 210.0 + p.y * 160.0 + clock * 0.4);
		ALBEDO = mix(vec3(0.16, 0.17, 0.14), vec3(1.0, 0.84, 0.58), pow(g, 3.0) * 0.85);
	} else {
		vec2 m = vec2((p.x - box.x) / (box.z - box.x), (box.w - p.y) / (box.w - box.y));
		vec4 k = texture(cracks, m);                  // blue: how strong a crack; green: how far to it
		vec4 id = texture(ids, m);
		int a = int(id.r * 255.0 / 8.0 + 0.5);
		float far = k.g * 0.0016;
		float strong = k.b;
		float lies = (id.a * 255.0 - 1.0) / 254.0 * 6.2831853;
		vec2 off = vec2(cos(lies), sin(lies));        // from the crack toward here
		if (whole) { a = 0; far = 1.0; strong = 0.0; }
		float n = float(a);
		float turn = (h(n) - 0.5) * 0.50;
		float near = mix(0.052, 0.072, h(n + 20.0));
		float bent = strong * exp(-far / 0.00042);    // at its lip the glass is not flat any more: what is in it there comes from somewhere else
		vec2 q = (p - seeds[a] - (vec2(h(n + 40.0), h(n + 60.0)) - 0.5) * 0.010) / near;
		q += off * bent * 0.55;
		q = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * q;
		vec2 t = vec2(0.5 + q.x * 0.25, 0.5 - q.y * 0.25);                          // a mirror: what is on her left stays on the left
		t.x = 1.0 - t.x;
		bool laughs = two > 0.5 && (a == laugh.x || a == laugh.y || a == laugh.z);
		vec4 c = laughs ? texture(other, t) : texture(her, t);
		c.a *= smoothstep(0.0, 0.03, min(min(t.x, 1.0 - t.x), min(t.y, 1.0 - t.y)));
		vec3 room = mix(vec3(0.050, 0.024, 0.010), vec3(0.24, 0.115, 0.040), smoothstep(-0.10, 0.12, p.y + 0.5 * p.x)) * (0.75 + 0.5 * h(n + 5.0));
		vec3 col = mix(room, c.rgb, c.a);
		col *= mix(0.80, 1.16, h(n + 80.0));
		col *= mix(vec3(1.0), mix(vec3(0.90, 0.98, 1.06), vec3(1.08, 0.98, 0.88), h(n + 90.0)), 0.6);
		col += vec3(1.0, 0.80, 0.52) * 0.16 * smoothstep(0.012, 0.0, abs(dot(p - seeds[a], normalize(vec2(0.8, 0.6))) - (h(n + 7.0) - 0.5) * 0.05 - 0.006 * sin(clock * 0.35 + n)));   // light slides over each piece on its own
		float px = max(length(dFdx(p)), length(dFdy(p)));                         // never thinner than the screen can draw: thinner is fainter
		float gap = mix(0.00004, 0.00016, strong);                                // the crack itself: a dark hair
		float wide = max(gap, px * 0.7);
		col = mix(col, vec3(0.014, 0.010, 0.008), smoothstep(wide * 1.5, wide * 0.4, far) * strong * min(1.0, gap / wide * 1.6 + 0.25));
		float lit = pow(max(dot(off, normalize(vec2(-0.75, 0.62))), 0.0), 1.5);   // the lip that is turned to the window is bright, the other one is not
		float lip = max(0.00016, px * 0.7);
		float ring = smoothstep(lip * 1.6, 0.0, abs(far - wide - lip * 0.8));
		col += vec3(1.0, 0.84, 0.60) * ring * strong * (0.10 + 0.95 * lit) * (0.72 + 0.28 * sin(p.x * 310.0 + n * 2.0) * sin(p.y * 270.0 + n)) * min(1.0, 0.00022 / lip + 0.2);
		float from_hit = length(p - hit);
		float grit = h(floor(p.x * 9000.0) + floor(p.y * 9000.0) * 131.0);         // ground to powder where it was struck
		float white = smoothstep(0.0075, 0.0018, from_hit + 0.0022 * h(floor(atan(p.y - hit.y, p.x - hit.x) * 9.0) + 3.0)) * step(0.52, grit);
		col = mix(col, vec3(0.62, 0.50, 0.36) * (0.5 + 0.6 * h(grit * 91.0)), white * 0.75);
		col *= mix(0.12, 1.0, smoothstep(0.0024, 0.0034, from_hit + 0.0008 * sin(atan(p.y - hit.y, p.x - hit.x) * 5.0)));      // the crumb that fell out
		col += vec3(1.0, 0.86, 0.64) * 0.05 * smoothstep(0.75, 1.0, sin((from_hit * 5200.0) + 1.3 * sin(from_hit * 900.0))) * strong * exp(-far / 0.0006);      // fine ribs where it ran
		float edge = 9.0;
		for (int i = 0; i < 13; i++) {
			vec2 u = rim[i], v = rim[(i + 1) % 13];
			vec2 d = v - u;
			edge = min(edge, length(p - u - d * clamp(dot(p - u, d) / dot(d, d), 0.0, 1.0)));
		}
		col = mix(vec3(0.92, 0.74, 0.48) * (0.45 + 0.55 * h(floor(p.y * 400.0) + n)), col, smoothstep(0.0004, 0.0019, edge));
		ALBEDO = col * 1.28;
	}
}
"


func _process(delta: float) -> void:
	_t += minf(delta, 0.1)
	if _parts.has("under"):                       # whichever way it was turned, away from the window
		var u: Array = _parts["under"]
		(u[0] as Node3D).position = global_transform.basis.orthonormalized().inverse() * (Vector3(0.7, 0, -0.7) * float(u[1]))
	match kind:
		"watering_can_pours":                     # by this thing's own clock: a film's is not the wall's
			(_parts["pour"] as Node).set_process(false)
			(_parts["pour"] as Node).call("tick", delta)
		"mirror_shard", "mirror_shard_two":
			(_parts["glass"] as ShaderMaterial).set_shader_parameter("clock", _t)
			_look_back()
		"monitor", "monitor_wakes":
			var on := 0.86 if kind == "monitor" else 0.86 * clampf(smoothstep(0.7, 1.5, _t) + (0.35 if _t > 0.35 and _t < 0.43 else 0.0), 0.0, 1.0)
			((_parts["screen"] as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("clock", _t)
			((_parts["screen"] as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("on", on)
			(_parts["glow"] as OmniLight3D).light_energy = 0.26 * on * (1.0 + 0.05 * sin(_t * 9.0 + sin(_t * 3.1) * 3.0))
		"glints":
			(_parts["blades"] as ShaderMaterial).set_shader_parameter("clock", _t)
		"peel":
			var go := 0.18 + 0.72 * smoothstep(1.6, 5.4, _t) + 0.03 * smoothstep(5.0, 5.6, _t)
			for k: String in ["paper", "bare"]:
				((_parts[k] as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("go", go)
		"hard_drive":
			(_parts["led"] as Node3D).visible = fposmod(sin(floor(_t * 9.0) * 12.9898) * 43758.5, 1.0) > 0.38
		"laptop", "laptop_shuts", "laptop_opens", "laptop_page", "laptop_types":
			((_parts["screen"] as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("clock", _t)
			_swing(_t)
			if _parts.has("typed"):
				var all := "WHISPERS FROM THE LIMINAL\n\nINT. BUNGALOW. DUSK." if kind == "laptop_types" else ""
				var n := clampi(int((_t - 0.9) * 7.5), 0, all.length())
				var blink := fposmod(_t, 1.06) < 0.55 or (n > 0 and n < all.length())
				(_parts["typed"] as Label3D).text = all.substr(0, n) + ("|" if blink else " ")
				(_parts["typed"] as Label3D).visible = (_parts["lid"] as Node3D).rotation.x < 0.2
		"her_phone_type":
			var all := "Define okay."
			var n := clampi(int((_t - 1.6) * 2.6), 0, all.length())
			(_parts["typed"] as Label3D).text = all.substr(0, n) + ("|" if fposmod(_t, 1.0) < 0.55 else "")
		"her_phone_lit":
			var on := smoothstep(0.0, 0.15, _t)
			(_parts["glow"] as OmniLight3D).light_energy = 0.10 * on
