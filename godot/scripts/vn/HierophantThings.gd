extends "res://scripts/vn/BungalowThings.gd"
## HierophantThings — what people handle in chapter 5 of Major Arcana, and the two birds (draft 1, 2027-01-01): Quentin Paul's telephone that snaps shut,
## Antonio's with who is on the line, the lemonade that sweats, the basket of bread, the water jug, two plates of eggs, the bourbon out of the second drawer;
## the crow on the bandstand and the pigeon that wanted bread (NAME.bird.bin, tools/splat/things/birds.py, on the Drive).
## StageProps.make() asks here for every name it doesn't know itself.
##
## A bird does by itself what its way asks: it flies while it goes fast, walks with its head going while it goes slowly, and looks about when it stands.

const LIST := ["flip_open", "flip_lit", "flip_shut", "flip_shuts", "ant_phone", "ant_phone_dead", "ant_phone_dark", "ant_phone_jimmy", "ant_phone_ends", "lemonade", "lemonade_traces", "lemonade_low", "lemonade_last", "lemonade_empty",
	"bread_basket", "water_jug", "water_stream", "water_glass", "water_low", "mimosa", "eggs_plate", "black_coffee", "coffee_cup", "coffee_saucer", "bourbon", "bourbon_shut", "bourbon_cork", "bourbon_stream", "drawer_dark", "heat", "church_sill"]
const BIRDS := ["crow", "crow_follows", "crow_left", "pigeon", "pigeon_affronted"]
const SERIF := "res://resources/fonts/Literata-Variable.ttf"
## where her finger goes on the cold cup: [seconds, round the cup, height]; the stage file moves her hand by the same table
const TRACE := [[0.6, 0.02, 0.082], [1.5, 0.55, 0.076], [2.4, 0.62, 0.06], [3.3, 0.08, 0.056], [4.2, 0.05, 0.066], [5.1, 0.42, 0.07]]

## hot air over the asphalt: what stands behind it swims a little, more the nearer the ground. A sheet across the road, 12 by .9 metres, its foot on y = 0
const HEAT := """
shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D seen : hint_screen_texture, filter_linear, repeat_disable;
uniform float much = 1.0;
varying vec2 q;
float n(vec2 p) { return sin(p.x * 3.1 + sin(p.y * 2.3 + p.x)) * 0.5 + sin(p.x * 7.7 - p.y * 5.1) * 0.3 + sin(p.y * 11.0 + p.x * 2.0) * 0.2; }
void vertex() { q = vec2(VERTEX.x, UV.y); }
void fragment() {
	float up = 1.0 - q.y;
	float w = smoothstep(0.0, 0.06, up) * pow(1.0 - up, 1.7) * smoothstep(6.0, 4.0, abs(q.x));
	vec2 p = vec2(q.x * 3.2, up * 9.0 - TIME * 2.1);
	vec2 off = vec2(n(p), 0.6 * n(p.yx + 3.7)) * w * 0.0042 * much;
	vec3 c = textureLod(seen, SCREEN_UV + off, 0.0).rgb;
	ALBEDO = c * (1.0 + 0.05 * w * n(p * 0.6));
	ALPHA = smoothstep(0.0, 0.1, w) * step(0.004, c.r + c.g + c.b);      // the sky is no part of what this picture holds: there it stays clear
}
"""

const BIRD := """
shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_schlick_ggx;
uniform vec3 neck; uniform vec3 hips;
uniform vec3 head;            // nod, turn, cock
uniform float reach = 0.0;    // the head thrust forward
uniform float stride = 0.0;
uniform float open_ = 0.0;    // wings
uniform float beat = 0.0;
uniform float lean = 0.0;
uniform float sheen = 0.5;
varying vec3 own;
mat3 rx(float a) { return mat3(vec3(1, 0, 0), vec3(0, cos(a), sin(a)), vec3(0, -sin(a), cos(a))); }
mat3 ry(float a) { return mat3(vec3(cos(a), 0, -sin(a)), vec3(0, 1, 0), vec3(sin(a), 0, cos(a))); }
mat3 rz(float a) { return mat3(vec3(cos(a), sin(a), 0), vec3(-sin(a), cos(a), 0), vec3(0, 0, 1)); }
void vertex() {
	own = pow(COLOR.rgb, vec3(2.0));
	float p = COLOR.a;
	if (p < 0.45) {
		float w = clamp(p / 0.4, 0.0, 1.0);
		mat3 m = ry(head.y * w) * rx(head.x * w) * rz(head.z * w);
		VERTEX = neck + m * (VERTEX - neck) + vec3(0.0, 0.0, reach * w);
		NORMAL = m * NORMAL;
	} else if (p < 0.55 || (p > 0.55 && p < 0.7)) {
		float side = p < 0.55 ? 1.0 : -1.0;
		float a = mix(stride * side, 0.9, open_);
		vec3 h = vec3(VERTEX.x, hips.y, hips.z);
		VERTEX = h + rx(-a * clamp((h.y - VERTEX.y) / max(h.y, 0.01) * 1.6, 0.0, 1.0)) * (VERTEX - h);
	} else {
		float side = p < 0.85 ? 1.0 : -1.0;
		if (open_ < 0.05) { VERTEX = hips; }
		else {
			float out_ = abs(VERTEX.x);
			vec3 h = vec3(0.030 * sign(VERTEX.x), VERTEX.y, VERTEX.z);
			VERTEX = h + rz(sign(VERTEX.x) * beat * (0.6 + out_ * 1.6)) * (VERTEX - h) * open_;
		}
	}
	if (lean != 0.0) { VERTEX = hips + rx(-lean) * (VERTEX - hips); }
}
void fragment() {
	ALBEDO = own;
	ROUGHNESS = 0.55;
	SPECULAR = sheen;
}
"""

var _at := Vector3.INF
var _gone := 0.0
var _still := 0.0
var _head := Vector3.ZERO
var _want := Vector3.ZERO
var _next := 0.4
var _wing := 0.0
var _dice := RandomNumberGenerator.new()


static func knows(id: String) -> bool:
	return id in LIST or (id in BIRDS and FileAccess.file_exists("res://assets/3d/splats/%s.bird.bin" % id.get_slice("_", 0)))


static func make(id: String) -> Node3D:
	var n: Node3D = load("res://scripts/vn/HierophantThings.gd").new()
	n.set("kind", id)
	n.call("_build")
	return n


static var _birds := {}


func _bird(path: String) -> void:
	_dice.seed = hash(kind)
	if not _birds.has(path):
		var f := FileAccess.open(path, FileAccess.READ)
		if f == null or f.get_buffer(4).get_string_from_ascii() != "MMD1":
			return
		var h: Dictionary = JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
		var raw := f.get_buffer(f.get_length() - f.get_position()).decompress(int(h["raw"]), FileAccess.COMPRESSION_GZIP)
		var n := int(h["points"])
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = raw.slice(0, n * 12).to_vector3_array()
		a[Mesh.ARRAY_NORMAL] = raw.slice(n * 12, n * 24).to_vector3_array()
		a[Mesh.ARRAY_COLOR] = raw.slice(n * 24, n * 40).to_color_array()
		a[Mesh.ARRAY_INDEX] = raw.slice(n * 40).to_int32_array()
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		_birds[path] = [mesh, h]
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = BIRD
	for k: String in ["neck", "hips"]:
		var v: Array = _birds[path][1][k]
		m.set_shader_parameter(k, Vector3(v[0], v[1], v[2]))
	var mi := _add(_birds[path][0], m)
	mi.extra_cull_margin = 0.5
	_parts["bird"] = m
	if kind.begins_with("crow"):
		_head = Vector3(0.0, 0.75 if kind == "crow_follows" else 0.0, 0.0)
		_want = _head


## [turn, nod, cock] one after another: a bird looks with one eye and then with the other
func _looks() -> void:
	match kind:
		"crow_follows":                             # somebody goes home past the church, and it goes along with its eye
			_want = Vector3(0.05, maxf(_want.y - 0.26, -0.55), _dice.randf_range(-0.12, 0.12))
			_next = _dice.randf_range(0.7, 1.3)
		"pigeon_affronted":                         # one eye, the other, and the first again
			_want = Vector3(-0.12, [1.05, 0.55, 1.15, 0.8][int(_still * 1.4) % 4], [0.22, -0.10, 0.30, 0.0][int(_still * 1.4) % 4])
			_next = _dice.randf_range(0.35, 0.75)
		"crow_left":
			_want = Vector3(_dice.randf_range(-0.05, 0.15), _dice.randf_range(0.5, 1.0), _dice.randf_range(-0.2, 0.2))
			_next = _dice.randf_range(0.6, 1.9)
		_:
			_want = Vector3(_dice.randf_range(-0.1, 0.25), _dice.randf_range(-0.8, 0.8), _dice.randf_range(-0.2, 0.2))
			_next = _dice.randf_range(0.5, 1.6)


func _process(delta: float) -> void:
	super(delta)
	if _parts.has("bird"):
		var m: ShaderMaterial = _parts["bird"]
		var v := 0.0
		var up := 0.0
		if _at != Vector3.INF and delta > 0.0 and _at.distance_to(global_position) < 0.6:
			var d := global_position - _at
			up = d.y / delta
			v = Vector2(d.x, d.z).length() / delta
		_at = global_position
		var flies := v > 0.75 or absf(up) > 0.25
		_wing = move_toward(_wing, 1.0 if flies else 0.0, delta * (9.0 if flies else 4.5))
		m.set_shader_parameter("open_", _wing)
		m.set_shader_parameter("beat", sin(_t * 34.0) * 0.85 + 0.15)
		m.set_shader_parameter("lean", -0.55 * _wing if up < 0.0 else 0.25 * _wing)
		if v > 0.02 and not flies:                  # a step every seven centimetres; the head stays where it is, then goes ahead
			_gone += v * delta
			var p := fposmod(_gone / 0.085, 1.0)
			m.set_shader_parameter("stride", sin(_gone / 0.17 * TAU) * 0.62)
			m.set_shader_parameter("reach", lerpf(0.016, -0.012, clampf(p / 0.75, 0.0, 1.0)) if p < 0.75 else lerpf(-0.012, 0.016, (p - 0.75) / 0.25))
			_want = Vector3(0.05, 0, 0)
			_still = 0.0
		else:
			m.set_shader_parameter("stride", 0.0)
			m.set_shader_parameter("reach", 0.0)
			_still += delta
			_next -= delta
			if _next <= 0.0 and not flies:
				_looks()
		_head = _head.lerp(_want, 1.0 - exp(-delta * 26.0))      # quick, and then quite still
		m.set_shader_parameter("head", _head + Vector3(sin(_t * 2.1) * 0.008, 0, 0))
	if kind == "flip_shuts":
		(_parts["lid"] as Node3D).rotation.x = lerpf(LID, PI - 0.03, pow(clampf(_t / 0.17, 0.0, 1.0), 1.6))
		(_parts["face"] as Node3D).visible = _t < 0.12
	if kind == "lemonade_traces":
		for i in get_node("trace").get_child_count():
			(get_node("trace").get_child(i) as Node3D).visible = (get_node("trace").get_child(i) as Node3D).get_meta("when") <= _t


const LID := 0.34             # how far short of flat it stands open


## a telephone that folds, as the hand holds it by its lower half: that half upright, its keys to +z, the hinge at y = .046, the lid above it leaning forward
func _flip(how: String) -> void:
	var dark := Color(0.055, 0.057, 0.064)
	_soft(Vector3(0.049, 0.092, 0.0105), Vector3(0, 0, 0), dark)
	_box(Vector3(0.040, 0.080, 0.0008), Vector3(0, -0.002, 0.0050), Color(0.085, 0.088, 0.098))
	for r in 5:
		for c in 3:
			var k := _box(Vector3(0.0105, 0.0070 if r > 0 else 0.0050, 0.0012), Vector3((c - 1) * 0.0127, 0.0175 - r * 0.0112, 0.0056), Color(0.16, 0.165, 0.18))
			if how != "shut" and r > 0:
				(k.material_override as StandardMaterial3D).emission_enabled = true
				(k.material_override as StandardMaterial3D).emission = Color(0.20, 0.30, 0.42)
				(k.material_override as StandardMaterial3D).emission_energy_multiplier = 0.35
	_rod(0.0088, 0.0088, 0.0016, Vector3(0, 0.0315, 0.0055), Color(0.42, 0.43, 0.46), Vector3(PI * 0.5, 0, 0))
	_rod(0.0055, 0.0055, 0.047, Vector3(0, 0.0475, 0.0035), Color(0.10, 0.102, 0.11), Vector3(0, 0, PI * 0.5))
	var lid := Node3D.new()
	lid.position = Vector3(0, 0.0475, 0.0045)
	lid.rotation.x = LID if how != "shut" else PI - 0.03
	add_child(lid)
	_parts["lid"] = lid
	_soft(Vector3(0.049, 0.088, 0.0080), Vector3(0, 0.046, -0.0030), dark, Vector3.ZERO, lid)
	_box(Vector3(0.022, 0.014, 0.0006), Vector3(0, 0.058, -0.0071), Color(0.02, 0.03, 0.04), Vector3.ZERO, lid)
	_rod(0.0042, 0.0042, 0.0010, Vector3(0, 0.074, -0.0071), Color(0.30, 0.31, 0.33), Vector3(PI * 0.5, 0, 0), lid)
	_box(Vector3(0.040, 0.054, 0.0006), Vector3(0, 0.046, 0.0012), Color(0.012, 0.014, 0.018), Vector3.ZERO, lid)
	for i in 3:
		_box(Vector3(0.0035, 0.0012, 0.0006), Vector3((i - 1) * 0.0052, 0.080, 0.0012), Color(0.02, 0.02, 0.02), Vector3.ZERO, lid)
	var face := Node3D.new()
	face.position = Vector3(0, 0.046, 0.0018)
	face.rotation.x = PI * 0.5
	lid.add_child(face)
	_parts["face"] = face
	if how != "shut":
		_sheet(Vector2(0.034, 0.046), Vector3.ZERO, Color(0.42, 0.56, 0.72), null, face, true)
		_sheet(Vector2(0.034, 0.008), Vector3(0, 0.0003, -0.019), Color(0.14, 0.20, 0.32), null, face, true)
		_words("10:04", Vector3(0, 0.0006, -0.0095), 0.0095, Color(0.03, 0.05, 0.10), SANS, 0.0, face, true, false)
		_light(Vector3(0, 0.03, 0.05), Color(0.70, 0.84, 1.0), 0.10, 0.5, lid)


## Antonio's, flat and black as it lies painted on his desk; upright, its screen to +z
func _slab(name_: String, under: String, tone: Color) -> void:
	_box(Vector3(0.0665, 0.1500, 0.0080), Vector3.ZERO, Color(0.030, 0.030, 0.034))
	_box(Vector3(0.0735, 0.1430, 0.0080), Vector3.ZERO, Color(0.030, 0.030, 0.034))
	for x: float in [-1.0, 1.0]:
		for y: float in [-1.0, 1.0]:
			_rod(0.0036, 0.0036, 0.0080, Vector3(x * 0.03315, y * 0.0714, 0), Color(0.030, 0.030, 0.034), Vector3(PI * 0.5, 0, 0))
	_box(Vector3(0.024, 0.024, 0.0022), Vector3(-0.020, 0.054, -0.0048), Color(0.018, 0.018, 0.022))
	for y: float in [0.059, 0.048]:
		_rod(0.0043, 0.0043, 0.0028, Vector3(-0.021, y, -0.0062), Color(0.03, 0.035, 0.06), Vector3(PI * 0.5, 0, 0))
	var up := Node3D.new()
	up.position = Vector3(0, 0, 0.0044)
	up.rotation.x = PI * 0.5
	add_child(up)
	_sheet(Vector2(0.068, 0.142), Vector3.ZERO, tone, null, up, true)
	if name_ == "":
		return
	_rod(0.0125, 0.0125, 0.0003, Vector3(0, 0.0003, -0.040), Color(0.30, 0.27, 0.24), Vector3.ZERO, up)
	_words(name_.left(1), Vector3(0, 0.0007, -0.049), 0.016, Color(0.88, 0.84, 0.78), SANS, 0.0, up, true, false)
	_words(name_, Vector3(0, 0.0005, -0.022), 0.0092, Color(0.94, 0.94, 0.95), SANS, 0.0, up, true, false)
	_words(under, Vector3(0, 0.0005, -0.0085), 0.0060, Color(0.62, 0.64, 0.68), SANS, 0.0, up, true, false)
	for r in 2:
		for c in 3:
			_rod(0.0068, 0.0068, 0.0002, Vector3((c - 1) * 0.0195, 0.0003, 0.011 + r * 0.0185), Color(0.20, 0.21, 0.235), Vector3.ZERO, up)
	_rod(0.0076, 0.0076, 0.0003, Vector3(0, 0.0003, 0.0545), Color(0.82, 0.12, 0.10), Vector3.ZERO, up)
	for c: Node in up.get_children():
		if c is MeshInstance3D and (c as MeshInstance3D).mesh is CylinderMesh:
			((c as MeshInstance3D).material_override as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			((c as MeshInstance3D).material_override as StandardMaterial3D).render_priority = 5
	_light(Vector3(0, 0, 0.10), Color(0.80, 0.86, 1.0), 0.16, 0.7)


## something without corners: an egg, a roll, a bead of sauce
func _oval(size: Vector3, at: Vector3, color: Color, turned := Vector3.ZERO) -> MeshInstance3D:
	var b := SphereMesh.new()
	b.radius = 0.5
	b.height = 1.0
	b.radial_segments = 32
	b.rings = 16
	var mi := _add(b, _mat(color, null, 0.7, 0.25), at, turned)
	mi.scale = size
	return mi


func _clear(color: Color, gloss := 0.6, ahead := 5) -> StandardMaterial3D:
	var m := _mat(color, null, 0.08, gloss)
	m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.render_priority = ahead
	m.rim_enabled = true
	m.rim = 0.35
	m.rim_tint = 0.2
	return m


func _turned(rings: Array, m: Material, sides := 48) -> MeshInstance3D:
	var mi := _lathe(rings, null, Color.WHITE, false, 0.5, sides)
	mi.material_override = m
	return mi


func _beads(n: int, low: float, high: float, r0: float, r1: float, tall: float, seed_: int, free := Vector4.ZERO) -> void:
	_dice.seed = seed_
	var b := SphereMesh.new()
	b.radius = 1.0
	b.height = 2.0
	b.radial_segments = 8
	b.rings = 5
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = b
	mm.instance_count = n
	for i in n:
		var y := lerpf(low, high, _dice.randf())
		var a := _dice.randf() * TAU
		var r := lerpf(r0, r1, y / tall)
		var s := 0.00045 + 0.0011 * pow(_dice.randf(), 2.5)
		mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, a).scaled_local(Vector3(s, s * _dice.randf_range(1.0, 1.9), s * 0.55)), Vector3(sin(a) * r, y, cos(a) * r)))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	var m := _clear(Color(0.97, 0.98, 0.97, 0.55), 0.9, 6)
	mi.material_override = m
	add_child(mi)


## a cup of lemonade-flavoured water, standing on y = 0: clear plastic, pale, and wet all over
func _lemonade(full: float) -> void:
	const R0 := 0.0270
	const R1 := 0.0365
	const TALL := 0.102
	_ground(0.056, 0.056, 0.45)
	if full > 0.0:
		var top := TALL * full
		_turned([[0.0, 0.0025], [R0 - 0.0016, 0.0025], [lerpf(R0, R1, full) - 0.0014, top], [0.0, top]], _clear(Color(0.90, 0.76, 0.24, 0.80), 0.5, 4))
		for i in (3 if full > 0.5 else 1):
			_box(Vector3.ONE * 0.018, Vector3(0.011 * sin(i * 2.3), top - 0.006, 0.011 * cos(i * 2.3)), Color(0.97, 0.98, 1.0, 0.30), Vector3(0.4 * i, 0.9 * i, 0.3))
	_turned([[0.0, 0.0], [R0, 0.0], [R0 + 0.0004, 0.004], [R1, TALL - 0.003], [R1 + 0.0016, TALL - 0.0016], [R1 + 0.0010, TALL], [R1 - 0.0006, TALL - 0.0010]], _clear(Color(0.80, 0.86, 0.88, 0.22), 0.8, 5))
	_turned([[R1 - 0.0006, TALL - 0.0026], [R1 + 0.0018, TALL - 0.0016], [R1 + 0.0010, TALL + 0.0002], [R1 - 0.0008, TALL - 0.0008]], _clear(Color(0.78, 0.86, 0.90, 0.85), 0.9, 6))
	if full > 0.0:                                  # a bloom of cold on it, and drops
		_turned([[R0 + 0.0007, 0.004], [lerpf(R0, R1, minf(full + 0.02, 1.0)) + 0.0006, TALL * minf(full + 0.02, 0.97)]], _clear(Color(0.90, 0.93, 0.94, 0.16), 0.25, 6))
		_beads(int(340 * full), 0.004, TALL * full, R0 + 0.0006, R1 + 0.0006, TALL, 5)
	if kind == "lemonade_traces":
		var line := Node3D.new()
		line.name = "trace"
		add_child(line)
		var m := _clear(Color(0.62, 0.52, 0.16, 0.80), 0.9, 7)
		for i in TRACE.size() - 1:
			for k in 26:
				var u := k / 26.0
				var p := _way(i + u)
				var r := lerpf(R0, R1, p.y / TALL) + 0.0010
				var s := SphereMesh.new()
				s.radius = 0.0021
				s.height = 0.0042
				s.radial_segments = 8
				s.rings = 4
				var d := _add(s, m, Vector3(sin(p.x) * r, p.y, cos(p.x) * r), Vector3(0, p.x, 0), line)
				d.scale = Vector3(1, 1, 0.25)
				d.set_meta("when", lerpf(TRACE[i][0], TRACE[i + 1][0], u))


## along the trace: x round the cup, y its height
static func _way(u: float) -> Vector2:
	var i := clampi(int(u), 0, TRACE.size() - 2)
	var p := func(k: int) -> Vector2:
		var q: Array = TRACE[clampi(k, 0, TRACE.size() - 1)]
		return Vector2(q[1], q[2])
	return (p.call(i) as Vector2).cubic_interpolate(p.call(i + 1), p.call(i - 1), p.call(i + 2), u - i)


func _bourbon(corked: bool) -> void:
	_ground(0.078, 0.078, 0.6)
	_turned([[0.0, 0.004], [0.0355, 0.004], [0.0362, 0.100], [0.0, 0.100]], _clear(Color(0.27, 0.080, 0.012, 0.90), 0.6, 4))
	_turned([[0.0, 0.0], [0.0375, 0.001], [0.0385, 0.006], [0.0385, 0.158], [0.0350, 0.176], [0.0200, 0.192], [0.0150, 0.204], [0.0145, 0.246], [0.0165, 0.248], [0.0165, 0.256], [0.0130, 0.257]], _clear(Color(0.90, 0.86, 0.76, 0.07), 0.9, 5))
	var label := SurfaceTool.new()                  # round the front of it, as a label goes
	label.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 20:
		for q: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(0, 1)]:
			var a := lerpf(-1.15, 1.15, (i + q.x) / 20.0)
			label.set_normal(Vector3(sin(a), 0, cos(a)))
			label.add_vertex(Vector3(sin(a) * 0.0389, 0.042 + 0.078 * q.y, cos(a) * 0.0389))
	var m := _mat(Color(0.74, 0.66, 0.49), null, 0.9, 0.1)
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.render_priority = 6
	_add(label.commit(), m)
	var words := Node3D.new()
	words.rotation.x = PI * 0.5
	words.position = Vector3(0, 0.082, 0.0392)
	add_child(words)
	_words("OLD LEVEE", Vector3(0, 0.0, -0.026), 0.0098, Color(0.16, 0.08, 0.05), SERIF, 0.0, words, true)
	_words("straight bourbon", Vector3(0, 0.0, -0.010), 0.0062, Color(0.26, 0.15, 0.09), SERIF, 0.0, words, true)
	_words("New Orleans", Vector3(0, 0.0, 0.020), 0.0055, Color(0.26, 0.15, 0.09), SERIF, 0.0, words, true)
	_box(Vector3(0.034, 0.0006, 0.0008), Vector3(0, 0.0, 0.006), Color(0.45, 0.13, 0.08), Vector3.ZERO, words)
	if corked:
		_cork(Vector3(0, 0.257, 0))


func _cork(at: Vector3) -> void:
	_rod(0.0120, 0.0125, 0.016, at + Vector3(0, -0.006, 0), Color(0.62, 0.45, 0.28))
	_rod(0.0185, 0.0180, 0.013, at + Vector3(0, 0.0075, 0), Color(0.10, 0.065, 0.045))


func _build() -> void:
	if kind in BIRDS:
		_bird("res://assets/3d/splats/%s.bird.bin" % kind.get_slice("_", 0))
		return
	match kind:
		"flip_open", "flip_lit", "flip_shuts":
			_flip("open")
		"flip_shut":
			_flip("shut")
		"ant_phone":
			_slab("Quentin Paul", "12:47", Color(0.055, 0.055, 0.062))
		"ant_phone_ends":
			_slab("Quentin Paul", "call ended", Color(0.055, 0.055, 0.062))
		"ant_phone_jimmy":
			_slab("Jimmy D.", "calling...", Color(0.055, 0.055, 0.062))
		"ant_phone_dead", "ant_phone_dark":
			_slab("", "", Color(0.010, 0.010, 0.013))
		"lemonade", "lemonade_traces":
			_lemonade(0.78)
		"lemonade_low":
			_lemonade(0.34)
		"lemonade_last":
			_lemonade(0.10)
		"lemonade_empty":
			_lemonade(0.0)
		"bread_basket":                             # an oval of split willow, a white napkin in it, four rolls and the end of a loaf
			_ground(0.25, 0.17, 0.6)
			for r in 9:
				var y := 0.005 + 0.0068 * r
				var k := 1.0 + 0.022 * r
				var way := []
				for i in 25:
					var a := TAU * i / 24.0
					way.append(Vector3(cos(a) * 0.105 * k, y + 0.0014 * sin(a * 12.0 + PI * r), sin(a) * 0.068 * k))
				_tube(way, 0.0042, 0.0042, [Color(0.50, 0.33, 0.17), Color(0.58, 0.40, 0.21), Color(0.44, 0.28, 0.14)][r % 3], 0.15)
			_soft(Vector3(0.200, 0.008, 0.128), Vector3(0, 0.006, 0), Color(0.42, 0.28, 0.15))
			_soft(Vector3(0.212, 0.050, 0.138), Vector3(0, 0.034, 0), Color(0.90, 0.88, 0.83))
			for c: Array in [[0.11, 0.3], [-0.10, -0.2], [0.03, 1.5], [-0.02, -1.55]]:      # its corners hang over
				_soft(Vector3(0.070, 0.006, 0.060), Vector3(float(c[0]) if absf(c[1]) < 1.0 else 0.02, 0.064, 0.0 if absf(c[1]) < 1.0 else 0.066 * signf(c[1])), Color(0.92, 0.90, 0.85), Vector3(0.35 * signf(c[1]) if absf(c[1]) > 1.0 else 0.0, 0.4, -0.35 * signf(c[0]) if absf(c[1]) < 1.0 else 0.0))
			for q: Array in [[-0.056, 0.008, 0.2, 0.078], [0.006, -0.024, 1.1, 0.074], [0.052, 0.018, 2.0, 0.076], [-0.004, 0.032, 2.8, 0.070]]:
				_oval(Vector3(float(q[3]) * 1.12, 0.056, 0.070), Vector3(q[0], 0.066, q[1]), Color(0.66, 0.40, 0.17), Vector3(0.1, q[2], 0.06))
				_oval(Vector3(float(q[3]) * 0.62, 0.007, 0.009), Vector3(q[0], 0.0925, q[1]), Color(0.86, 0.68, 0.42), Vector3(0.1, q[2], 0.06))
		"water_jug":                                # steel, beaded with cold, as the floor carries them round; its handle to +x
			var steel := _mat(Color(0.60, 0.59, 0.56), null, 0.28, 0.9)
			steel.metallic = 0.55
			steel.cull_mode = BaseMaterial3D.CULL_DISABLED
			_turned([[0.0, 0.0], [0.052, 0.0], [0.060, 0.012], [0.064, 0.055], [0.058, 0.110], [0.046, 0.150], [0.045, 0.165], [0.052, 0.188], [0.0505, 0.188], [0.0435, 0.165]], steel, 64)
			_turned([[0.0, 0.158], [0.0445, 0.158]], _clear(Color(0.70, 0.76, 0.78, 0.5), 0.9, 4))
			for i in 4:
				_box(Vector3(0.016, 0.014, 0.015), Vector3(0.022 * sin(i * 1.7), 0.157, 0.022 * cos(i * 1.7)), Color(0.94, 0.97, 1.0, 0.5), Vector3(0.3 * i, i, 0.2))
			_soft(Vector3(0.030, 0.012, 0.034), Vector3(-0.058, 0.184, 0), Color(0.60, 0.59, 0.56), Vector3(0, 0, -0.45))
			_tube([Vector3(0.046, 0.168, 0), Vector3(0.088, 0.160, 0), Vector3(0.108, 0.118, 0), Vector3(0.104, 0.074, 0), Vector3(0.062, 0.040, 0)], 0.0080, 0.0080, Color(0.56, 0.55, 0.52), 0.9)
			_beads(260, 0.014, 0.105, 0.0618, 0.0618, 0.11, 9)
		"water_stream", "bourbon_stream":
			var c := Color(0.86, 0.92, 0.94, 0.42) if kind == "water_stream" else Color(0.55, 0.22, 0.05, 0.75)
			_turned([[0.0032, 0.0], [0.0036, 0.05], [0.0048, 0.115]], _clear(c, 0.9, 6), 14)
		"water_glass", "water_low", "mimosa":
			_ground(0.062, 0.062, 0.4)
			var full: float = {"water_glass": 0.118, "water_low": 0.045, "mimosa": 0.100}[kind]
			_turned([[0.0, 0.010], [0.0285, 0.010], [lerpf(0.0285, 0.0345, full / 0.14), full], [0.0, full]], _clear(Color(0.95, 0.60, 0.10, 0.80) if kind == "mimosa" else Color(0.80, 0.87, 0.88, 0.26), 0.7, 4))
			_turned([[0.0, 0.0], [0.0300, 0.0], [0.0310, 0.008], [0.0360, 0.140], [0.0348, 0.140], [0.0296, 0.010]], _clear(Color(0.92, 0.94, 0.94, 0.07), 0.95, 5))
			if kind != "mimosa":
				for i in 3:
					_box(Vector3.ONE * 0.020, Vector3(0.012 * sin(i * 2.2), full - 0.008, 0.012 * cos(i * 2.2)), Color(0.96, 0.98, 1.0, 0.32), Vector3(0.5 * i, i, 0.2))
			else:
				_soft(Vector3(0.030, 0.030, 0.006), Vector3(0.033, 0.142, 0), Color(0.93, 0.47, 0.07), Vector3(0, 1.57, 0))
		"eggs_plate":                               # two eggs Florentine, the hollandaise still whole
			_ground(0.20, 0.20, 0.5)
			_lathe([[0.0, 0.003], [0.070, 0.003], [0.078, 0.005], [0.126, 0.018], [0.128, 0.020], [0.126, 0.021], [0.078, 0.008], [0.0, 0.006]], null, Color(0.90, 0.88, 0.84), true, 0.6)
			_lathe([[0.1180, 0.0188], [0.1215, 0.0196]], null, Color(0.52, 0.36, 0.15), true, 0.6)
			for s: float in [-1.0, 1.0]:
				_oval(Vector3(0.084, 0.018, 0.084), Vector3(0.036 * s, 0.014, -0.012 * s), Color(0.74, 0.52, 0.27))
				_oval(Vector3(0.092, 0.016, 0.086), Vector3(0.036 * s, 0.024, -0.012 * s), Color(0.095, 0.17, 0.055), Vector3(0, 0.6 * s, 0.05))
				_oval(Vector3(0.066, 0.036, 0.062), Vector3(0.036 * s, 0.038, -0.012 * s), Color(0.94, 0.92, 0.87))
				_oval(Vector3(0.070, 0.026, 0.066), Vector3(0.036 * s, 0.047, -0.012 * s), Color(0.93, 0.74, 0.22), Vector3(0.05, 0.8, 0.04 * s))
				_oval(Vector3(0.036, 0.012, 0.024), Vector3(0.058 * s, 0.034, 0.012 - 0.012 * s), Color(0.93, 0.74, 0.22), Vector3(0, 0, -0.9 * s))
				for i in 5:
					_box(Vector3(0.0022, 0.0009, 0.0022), Vector3(0.036 * s + 0.018 * sin(i * 2.4), 0.0592, -0.012 * s + 0.016 * cos(i * 2.4)), Color(0.42, 0.10, 0.05), Vector3(0, i, 0))
			for i in 6:
				_soft(Vector3(0.026, 0.020, 0.024), Vector3(-0.030 + 0.022 * (i % 3), 0.017, 0.062 - 0.017 * (i / 3)), Color(0.72, 0.47, 0.18), Vector3(0.3 * i, i, 0.2))
			for i in 3:
				_soft(Vector3(0.020, 0.006, 0.014), Vector3(0.026 + 0.010 * i, 0.016 + 0.003 * i, 0.072 - 0.008 * i), Color(0.16, 0.33, 0.09), Vector3(0.3, 1.2 * i, 0.3))
		"black_coffee", "coffee_cup", "coffee_saucer":                             # white cup on its saucer, nothing in it but coffee; the ear to +x
			if kind != "coffee_cup":
				_ground(0.15, 0.15, 0.5)
				_lathe([[0.0, 0.002], [0.045, 0.002], [0.072, 0.013], [0.073, 0.0145], [0.045, 0.006], [0.0, 0.005]], null, Color(0.90, 0.88, 0.84), true, 0.6)
			if kind == "coffee_saucer":
				return
			var cup := Node3D.new()
			cup.name = "cup"
			add_child(cup)
			var china := _lathe([[0.0, 0.0040], [0.0165, 0.0040], [0.0200, 0.0047], [0.0234, 0.0070], [0.0268, 0.0112], [0.0300, 0.0168], [0.0326, 0.0230], [0.0350, 0.0300], [0.0370, 0.0390], [0.0385, 0.0500], [0.0397, 0.0600], [0.0406, 0.0655], [0.0408, 0.0668], [0.0404, 0.0676], [0.0396, 0.0674], [0.0389, 0.0655], [0.0379, 0.0600], [0.0367, 0.0500], [0.0345, 0.0350], [0.0290, 0.0200], [0.0, 0.0140]], null, Color(0.91, 0.89, 0.85), true, 0.6, 96)      # drawn from the foot up, so `inside` is what turns it outward: the other way one looks through the near wall at the far one
			(china.material_override as StandardMaterial3D).roughness = 0.62      # a soft glaze: a hard one mirrored the tablecloth in a jagged patch
			(china.material_override as StandardMaterial3D).metallic_specular = 0.30
			var black := _mat(Color(0.050, 0.022, 0.011), null, 0.35, 0.25)
			black.metallic_specular = 0.12
			var top := CylinderMesh.new()            # flat, so that it is lit from above and stays black
			top.top_radius = 0.0366
			top.bottom_radius = 0.0366
			top.height = 0.001
			top.radial_segments = 48
			var full := MeshInstance3D.new()
			full.mesh = top
			full.material_override = black
			full.position.y = 0.0562
			cup.add_child(full)
			_tube([Vector3(0.0375, 0.0560, 0), Vector3(0.0475, 0.0598, 0), Vector3(0.0585, 0.0580, 0), Vector3(0.0652, 0.0500, 0), Vector3(0.0648, 0.0400, 0), Vector3(0.0578, 0.0308, 0), Vector3(0.0470, 0.0250, 0), Vector3(0.0335, 0.0270, 0)], 0.0036, 0.0032, Color(0.91, 0.89, 0.85))
		"bourbon":
			_bourbon(false)
		"bourbon_shut":
			_bourbon(true)
		"church_sill":                              # worn boards between the porch and the nave
			for i in 7:
				_box(Vector3(2.30, 0.03, 0.146), Vector3(0, -0.015, -0.45 + 0.15 * i), Color(0.155, 0.098, 0.060).darkened(0.12 * fposmod(i * 0.37, 1.0)))
		"heat":
			var q := QuadMesh.new()
			q.size = Vector2(12.0, 0.9)
			var m := ShaderMaterial.new()
			m.shader = Shader.new()
			m.shader.code = HEAT
			m.render_priority = 1
			_add(q, m, Vector3(0, 0.45, 0))
		"bourbon_cork":
			_cork(Vector3(0, 0.014, 0))
		"drawer_dark":                              # the second drawer of his cabinet, pulled out: a box with a lip, its front the cabinet's own green; its front to -x
			var green := Color(0.105, 0.125, 0.085)
			_box(Vector3(0.022, 0.285, 0.400), Vector3(-0.011, 0, 0), green)
			for w: Array in [[Vector3(0.022, 0.285, 0.004), 0.198], [Vector3(0.022, 0.285, 0.004), -0.198]]:
				_box(w[0], Vector3(-0.0125, 0, w[1]), green.darkened(0.4))
			for s: float in [-1.0, 1.0]:
				_box(Vector3(0.42, 0.190, 0.004), Vector3(0.21, -0.035, 0.186 * s), green.darkened(0.2))
			_box(Vector3(0.42, 0.004, 0.372), Vector3(0.21, -0.128, 0), green.darkened(0.5))
			_box(Vector3(0.018, 0.016, 0.110), Vector3(-0.034, 0.055, 0), Color(0.42, 0.34, 0.19))
			_box(Vector3(0.004, 0.052, 0.092), Vector3(-0.024, 0.100, 0), Color(0.42, 0.34, 0.19))
			_box(Vector3(0.002, 0.040, 0.080), Vector3(-0.0265, 0.100, 0), Color(0.74, 0.68, 0.53))
			for i in 9:                             # folders, and room for a bottle in front of them
				_box(Vector3(0.006, 0.200 + 0.012 * (i % 3), 0.340), Vector3(0.20 + 0.022 * i, -0.022, 0.006 * (i % 2)), [Color(0.72, 0.58, 0.35), Color(0.66, 0.52, 0.31), Color(0.76, 0.64, 0.42)][i % 3], Vector3(0, 0, -0.10))
