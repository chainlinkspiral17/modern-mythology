extends Node3D
## RoomSigns — what the room does to say what it is about to do, and the small things one can take (draft 1, 2027-01-01).
## Every sign is something in the room itself: a tube that ticks, smoke over the grill, fog on a pane, a bell that shivers, headlights
## outside, a wet ring. Hints, not effects over the picture.
##
##   open(stage, room)        after the stage is open
##   show("tube", true)       the sign of an omen comes or goes
##   thing("stick", true)     something that can be taken is there or isn't
##   dip(then)                the lights dip, and somebody is where they now are when they come back

const Props := preload("res://scripts/vn/StageProps.gd")
const SMOKE := """
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float clock = 0.0;
uniform float much = 0.0;
uniform float seed = 0.0;
uniform vec2 size = vec2(0.9, 1.5);
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); vec4 s = fract(sin(vec4(dot(i, vec2(12.7, 311.7)), dot(i + vec2(1, 0), vec2(12.7, 311.7)), dot(i + vec2(0, 1), vec2(12.7, 311.7)), dot(i + vec2(1, 1), vec2(12.7, 311.7)))) * 43758.5); return mix(mix(s.x, s.y, f.x), mix(s.z, s.w, f.x), f.y); }
void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), at - INV_VIEW_MATRIX[3].xyz));
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at + side * VERTEX.x * size.x + vec3(0.0, 1.0, 0.0) * (VERTEX.y + 0.5) * size.y, 1.0);
}
void fragment() {
	float y = 1.0 - UV.y;
	vec2 p = vec2(UV.x * 3.0 + seed, y * 2.6 - clock * 0.42);
	float n = 0.55 * n2(p + n2(p * 1.7 + clock * 0.1) * 0.9) + 0.30 * n2(p * 2.3 - clock * 0.16) + 0.15 * n2(p * 5.1);
	float bend = (n2(vec2(y * 2.0 - clock * 0.3, seed + 3.0)) - 0.5) * 0.5 * y;
	float wide = mix(0.16, 0.44, y);
	float a = exp(-pow((UV.x - 0.5 - bend) / wide, 2.0) * 3.2) * smoothstep(0.0, 0.10, y) * pow(1.0 - y, 1.1);
	ALBEDO = mix(vec3(0.70, 0.58, 0.44), vec3(0.40, 0.36, 0.33), y) * (0.7 + 0.5 * n);
	ALPHA = clamp(a * smoothstep(0.22, 0.66, n) * 1.5, 0.0, 0.86) * much;
}
"""
const FOG := """
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float much = 0.0;
uniform float clock = 0.0;
uniform float clear_ = 0.0;
uniform float rest = 1.0;        // what every pane has on a wet night: thickest low down and at its edges, and the river still shows
uniform float seed = 0.0;
uniform vec2 size = vec2(1.2, 1.0);
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); vec4 s = fract(sin(vec4(dot(i, vec2(12.7, 311.7)), dot(i + vec2(1, 0), vec2(12.7, 311.7)), dot(i + vec2(0, 1), vec2(12.7, 311.7)), dot(i + vec2(1, 1), vec2(12.7, 311.7)))) * 43758.5); return mix(mix(s.x, s.y, f.x), mix(s.z, s.w, f.x), f.y); }
void fragment() {
	vec2 m = UV * size;                                                // metres, so that every pane has the same grain
	vec2 e = min(UV, 1.0 - UV) * size;
	float edge = min(e.x, e.y);
	float n = 0.6 * n2(m * 5.0 + seed) + 0.3 * n2(m * 17.0 + seed) + 0.1 * n2(m * 80.0);
	float low = smoothstep(0.35, 1.05, UV.y + (n - 0.5) * 0.35);
	float still = rest * clamp(0.05 + 0.50 * low * low + 0.40 * exp(-edge * 15.0) * (0.6 + 0.8 * n), 0.0, 0.62) * (0.72 + 0.56 * n);
	float front = much * 0.72 - 0.10 + (n - 0.5) * 0.30;               // and when the river runs the wrong way it grows in from the edges
	float a = smoothstep(edge - 0.10, edge + 0.10, front) * step(0.002, much) * 0.66;
	float run = smoothstep(0.90, 0.99, n2(vec2(m.x * 42.0 + seed, 1.0))) * smoothstep(0.0, 0.08, UV.y * 1.3 - n2(vec2(floor(m.x * 42.0), 9.0 + seed)));
	a = max(a, still) + min(a, still) * 0.35;
	a *= 1.0 - 0.45 * run;
	a *= 1.0 - 0.92 * smoothstep(0.0, 0.6, clear_ * 1.5 - distance(UV, vec2(0.5, 0.45)));
	ALBEDO = mix(vec3(0.27, 0.285, 0.30), vec3(0.40, 0.33, 0.25), 0.35 + 0.3 * (1.0 - UV.y)) * (0.80 + 0.35 * n);      // the lamps of the room in it
	ALPHA = clamp(a, 0.0, 0.80);
}
"""
const GLOW := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float much = 0.0;
uniform vec3 tone = vec3(1.0, 0.90, 0.68);
void vertex() { MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]); }
void fragment() {
	float d = length(UV * 2.0 - 1.0);
	ALBEDO = tone * (exp(-d * d * 60.0) * 2.4 + exp(-d * d * 9.0) * 0.55 + pow(max(0.0, 1.0 - d), 3.0) * 0.16) * much;
}
"""
const DARK := """
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, depth_test_disabled, cull_disabled, shadows_disabled, fog_disabled;
uniform float much = 0.0;
void vertex() { POSITION = vec4(VERTEX.xy * 2.0, 0.0, 1.0); }
void fragment() { ALBEDO = vec3(0.012, 0.007, 0.004); ALPHA = much; }
"""

var stage: Node3D
var room: Dictionary
var _on := {}                       # omen -> how much of it is there, and how much there is to be
var _t := 0.0
var _smoke: Array[ShaderMaterial] = []
var _fog: ShaderMaterial              # the pane one writes on
var _panes: Array[ShaderMaterial] = []   # the others
var _wiped := 0.0
var _lamps: Array[ShaderMaterial] = []
var _bell: Node3D
var _ring: Node3D
var _things := {}
var _dark: ShaderMaterial
var _dip := -1.0
var _then := Callable()
var _tube := {}
var _juke: Array = []
var _song := AudioStreamPlayer3D.new()
var _tick := 0.0
var _far := {}                      # what the lights were, to go back to


func open(s: Node3D, r: Dictionary) -> void:
	stage = s
	room = r
	for o: String in ["tube", "grill", "river", "song", "bell", "lights", "wipe"]:
		_on[o] = [0.0, 0.0]
	var life: Node3D = stage.get("life")
	if life != null:
		for l: Dictionary in life.get("_lights"):
			if String(l.get("kind", "")) == "tube":
				_tube = l
				_far["tube"] = [float(l.get("much", 0.3)), float(l.get("base", 0.9))]
			elif String(l.get("kind", "")) == "juke":
				_juke.append(l)
				_far["juke%d" % _juke.size()] = float(l.get("much", 0.3))
	for i in 4:
		_smoke.append(_sheet(SMOKE, Vector2.ONE, Vector3(-2.35 + 0.42 * i, 1.16, 5.02 + 0.10 * (i % 2)), {"seed": 3.7 * i, "size": Vector2(0.85, 1.35 + 0.2 * (i % 3))}, 2))
	var w: Array = room["at"]["omen:river"]
	for b: Array in room.get("panes", []):              # [from, to along the wall, low, high, and where the wall is]: every window alike (Andy, 2027-01-01: "fog only on one window.")
		var size := Vector2(float(b[1]) - float(b[0]), float(b[3]) - float(b[2]))
		var m := _sheet(FOG, size, Vector3(float(b[4]) if b.size() > 4 else -8.968, (float(b[2]) + float(b[3])) * 0.5, (float(b[0]) + float(b[1])) * 0.5), {"size": size, "seed": 3.1 * _panes.size()}, 2, Vector3(0, PI / 2, 0))
		if _fog == null:
			_fog = m
		else:
			_panes.append(m)
	for z: float in [-3.42, -2.72]:                     # on the glass of the front, where two lamps would glare
		_lamps.append(_sheet(GLOW, Vector2(2.6, 2.6), Vector3(8.80, 1.18, z), {}, 2))
	_bell = Node3D.new()
	_bell.position = Vector3(4.78, 2.20, 3.25)
	add_child(_bell)
	var arm := Node3D.new()                              # its bracket, off the wall over the kitchen door
	add_child(arm)
	Props._box(arm, Vector3(0.14, 0.014, 0.022), Vector3(4.83, 2.206, 3.25), Color(0.20, 0.17, 0.13))
	Props._box(arm, Vector3(0.012, 0.09, 0.05), Vector3(4.893, 2.19, 3.25), Color(0.20, 0.17, 0.13))
	_solid(_bell, [Vector2(0.0, -0.066), Vector2(0.049, -0.074), Vector2(0.052, -0.072), Vector2(0.038, -0.050), Vector2(0.032, -0.018), Vector2(0.018, -0.002), Vector2(0, 0.0)], Color(0.62, 0.46, 0.20))
	_ring = Node3D.new()
	_ring.position = Vector3(-1.32, 1.1035, 3.50)
	add_child(_ring)
	Props._ring(_ring, 0.034, 0.046, Vector3.ZERO, Color(0.10, 0.055, 0.03))
	_ring.rotation.x = -PI / 2
	_ring.visible = false
	_make_things()
	_dark = ShaderMaterial.new()
	_dark.shader = Shader.new()
	_dark.shader.code = DARK
	_dark.render_priority = 100
	var d := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	d.mesh = q
	d.material_override = _dark
	d.extra_cull_margin = 16000.0
	(stage.get("camera") as Camera3D).add_child(d)
	d.position.z = -1.0
	_song.position = Vector3(w[0], 1.0, -5.35)
	_song.position = Vector3(-7.55, 1.0, -5.35)
	_song.unit_size = 2.6
	_song.max_distance = 30.0
	_song.bus = "SFX" if AudioServer.get_bus_index("SFX") >= 0 else "Master"
	add_child(_song)


func _sheet(code: String, size: Vector2, at: Vector3, sets: Dictionary, first: int, turned := Vector3.ZERO) -> ShaderMaterial:
	var mi := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = size
	mi.mesh = q
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = code
	m.render_priority = first
	for k: String in sets:
		m.set_shader_parameter(k, sets[k])
	mi.material_override = m
	mi.position = at
	mi.rotation = turned
	mi.extra_cull_margin = 2.0
	add_child(mi)
	return m


func _solid(to: Node3D, line: Array, c: Color) -> void:
	Props._turned(to, line, c)


## what lies about until it is taken
func _make_things() -> void:
	var stick := Node3D.new()                            # a broom handle, snapped off short: paint worn where hands were, raw wood at the break
	for i in 6:
		Props._round(stick, 0.0135, 0.0135, 0.19, Vector3(0, 0.095 + 0.19 * i, 0), Color(0.42, 0.13, 0.08).lerp(Color(0.50, 0.34, 0.20), [0.1, 0.0, 0.25, 0.7, 0.45, 0.05][i]))
	for k in 5:
		Props._round(stick, 0.0060, 0.0005, 0.055 + 0.022 * ((k * 3) % 4), Vector3(cos(k * 1.256) * 0.0065, 1.155 + 0.011 * ((k * 3) % 4), sin(k * 1.256) * 0.0065), Color(0.74, 0.58, 0.38), Vector3(sin(k * 2.0) * 0.10, 0, cos(k * 1.7) * 0.10))
	Props._round(stick, 0.0155, 0.0155, 0.018, Vector3(0, 0.010, 0), Color(0.48, 0.47, 0.45))
	_place("stick", stick, Vector3(4.58, 0.0, 1.62), Vector3(0.05, 0, -0.235))
	var napkin := Props.make("napkin")
	_place("cloth", napkin, Vector3(-7.66, 0.764, -3.44), Vector3(0, 0.5, 0))
	var tape := Node3D.new()                             # a cassette in its case, on edge
	Props._box(tape, Vector3(0.109, 0.070, 0.016), Vector3.ZERO, Color(0.16, 0.15, 0.15))
	Props._box(tape, Vector3(0.100, 0.060, 0.002), Vector3(0, 0, 0.0085), Color(0.86, 0.80, 0.66))
	Props._box(tape, Vector3(0.088, 0.010, 0.0006), Vector3(0, 0.020, 0.0098), Color(0.62, 0.16, 0.12))
	for i in 3:
		Props._box(tape, Vector3(0.060 - 0.012 * i, 0.0022, 0.0006), Vector3(-0.008, 0.006 - 0.008 * i, 0.0098), Color(0.16, 0.14, 0.18))
	Props._box(tape, Vector3(0.109, 0.014, 0.017), Vector3(0, -0.0285, 0.0002), Color(0.88, 0.84, 0.74))
	_place("cassette", tape, Vector3(-7.31, 1.336, -4.52), Vector3(0, 0.78, 0))
	_place("tape", tape.duplicate() as Node3D, Vector3(-7.57, 0.772, -0.52), Vector3(-PI / 2, 0, -1.2))
	var page := Node3D.new()                             # torn out of a notebook: the room from above, in pencil
	Props._box(page, Vector3(0.148, 0.0012, 0.210), Vector3.ZERO, Color(0.86, 0.81, 0.69))
	for l: Array in [[0.0, -0.085, 0.120, 0.0012], [0.0, 0.085, 0.120, 0.0012], [-0.060, 0.0, 0.0012, 0.170], [0.060, 0.0, 0.0012, 0.170], [0.008, 0.050, 0.086, 0.0012], [0.008, 0.062, 0.086, 0.0012],
			[-0.045, -0.060, 0.024, 0.014], [-0.045, -0.034, 0.024, 0.014], [-0.045, -0.008, 0.024, 0.014], [-0.045, 0.018, 0.024, 0.014], [0.028, -0.046, 0.018, 0.018]]:
		Props._box(page, Vector3(l[2], 0.0006, l[3]), Vector3(l[0], 0.0008, l[1]), Color(0.26, 0.24, 0.26) if minf(l[2], l[3]) < 0.002 else Color(0.60, 0.56, 0.50))
	_place("page", page, Vector3(-1.28, 1.110, 3.44), Vector3(0, 0.45, 0))
	var penny := Node3D.new()
	Props._round(penny, 0.0095, 0.0095, 0.0016, Vector3.ZERO, Color(0.60, 0.30, 0.15))
	var booking := Node3D.new()                          # a stiff little card with a ruled line to write on, folded to stand
	for side: float in [-1.0, 1.0]:
		Props._box(booking, Vector3(0.104, 0.0016, 0.066), Vector3(0, 0.0300, 0.0140 * side), Color(0.90, 0.86, 0.76), Vector3(1.13 * side, 0, 0))
		for l: Array in [[0.018, 0.040, 0.0030, Color(0.45, 0.12, 0.12)], [0.002, 0.078, 0.0010, Color(0.35, 0.30, 0.28)], [-0.013, 0.078, 0.0010, Color(0.35, 0.30, 0.28)], [-0.007, 0.034, 0.0034, Color(0.10, 0.10, 0.22)]]:
			var up := Basis(Vector3.RIGHT, 1.13 * side)
			Props._box(booking, Vector3(l[1], 0.0004, l[2]), Vector3(0, 0.0300, 0.0140 * side) + up * Vector3(0, 0.0010, -float(l[0]) * side), l[3], Vector3(1.13 * side, 0, 0))
	_place("booking", booking, Vector3(-7.76, 0.762, 0.53), Vector3(0, 1.25, 0))
	var pad := Node3D.new()                              # an order pad: green lines, a carbon under it, the stubs of the torn ones along the top
	Props._box(pad, Vector3(0.086, 0.0070, 0.150), Vector3(0, 0.0035, 0), Color(0.34, 0.32, 0.28))
	Props._box(pad, Vector3(0.084, 0.0012, 0.136), Vector3(0, 0.0076, 0.006), Color(0.86, 0.88, 0.78))
	Props._box(pad, Vector3(0.088, 0.0090, 0.014), Vector3(0, 0.0045, -0.069), Color(0.50, 0.13, 0.10))
	for i in 9:
		Props._box(pad, Vector3(0.074, 0.0004, 0.0009), Vector3(0, 0.0084, -0.036 + 0.0115 * i), Color(0.36, 0.52, 0.42))
	Props._box(pad, Vector3(0.0009, 0.0004, 0.100), Vector3(0.018, 0.0084, 0.010), Color(0.62, 0.26, 0.24))
	_place("ticket", pad, Vector3(-1.02, 1.108, 3.46), Vector3(0, 0.35, 0))
	var spoon := _spoon()
	_place("spoon", spoon, Vector3(-0.08, 1.108, 3.28), Vector3(0, 0.5, 0))
	var menu := Node3D.new()                             # a menu folded in three: a column of names, every one of them struck out
	Props._box(menu, Vector3(0.110, 0.0016, 0.165), Vector3(0, 0.0010, 0), Color(0.78, 0.71, 0.56))
	Props._box(menu, Vector3(0.108, 0.0016, 0.163), Vector3(0.001, 0.0060, 0), Color(0.86, 0.79, 0.64), Vector3(0, 0, 0.045))
	Props._box(menu, Vector3(0.060, 0.0006, 0.0090), Vector3(0, 0.0072, -0.062), Color(0.40, 0.09, 0.08), Vector3(0, 0, 0.045))
	for i in 7:
		var y_ := -0.042 + 0.0155 * i
		Props._box(menu, Vector3(0.052 + 0.012 * ((i * 5) % 3), 0.0005, 0.0034), Vector3(-0.006, 0.0069, y_), Color(0.26, 0.21, 0.19), Vector3(0, 0, 0.045))
		if i < 6:
			Props._box(menu, Vector3(0.088, 0.0005, 0.0012), Vector3(0, 0.0075, y_), Color(0.12, 0.13, 0.30), Vector3(0, 0.03 * ((i % 3) - 1), 0.045))
	_place("menu", menu, Vector3(-7.74, 0.762, 0.50), Vector3(0, 1.25, 0))
	_place("penny", penny, Vector3(2.52, 0.7615, -3.16), Vector3.ZERO)
	var till := Node3D.new()                             # folded notes under the edge of the register
	for i in 3:
		Props._box(till, Vector3(0.135, 0.0015, 0.062), Vector3(0.004 * i, 0.002 * i, 0.003 * i), Color(0.50, 0.56, 0.42).darkened(0.07 * i), Vector3(0, 0.05 * i, 0))
	_place("till", till, Vector3(-3.14, 1.105, 3.62), Vector3(0, 0.3, 0))


## a teaspoon lying on its back: the bowl is hollow, the handle rises out of it and comes down again
func _spoon() -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var along := 44
	var across := 10
	for i in along + 1:
		var z := 0.148 * i / along
		var in_bowl := clampf(1.0 - pow((z - 0.0225) / 0.0225, 2.0), 0.0, 1.0)
		var wide := maxf(0.0148 * sqrt(in_bowl), smoothstep(0.030, 0.050, z) * lerpf(0.0021, 0.0050, smoothstep(0.05, 0.146, z)) * (1.0 - 0.55 * smoothstep(0.141, 0.148, z)))
		var high := 0.0052 + 0.0070 * sin(PI * smoothstep(0.036, 0.150, z)) - 0.0040 * smoothstep(0.10, 0.148, z)
		for k in across + 1:
			var x := lerpf(-1.0, 1.0, float(k) / across)
			st.set_smooth_group(0)
			st.add_vertex(Vector3(x * wide, high - 0.0046 * in_bowl * (1.0 - x * x), z))
	for i in along:
		for k in across:
			var a := i * (across + 1) + k
			for q: int in [a, a + 1, a + across + 1, a + 1, a + across + 2, a + across + 1]:
				st.add_index(q)
	st.generate_normals()
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.60, 0.58, 0.55)
	m.metallic = 0.75
	m.roughness = 0.28
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	var n := MeshInstance3D.new()
	n.mesh = st.commit()
	n.material_override = m
	return n


func _place(id: String, n: Node3D, at: Vector3, turned: Vector3) -> void:
	add_child(n)
	n.position = at
	n.rotation = turned
	_things[id] = n


func thing(id: String, there: bool) -> void:
	if _things.has(id):
		(_things[id] as Node3D).visible = there


## these, and nothing of what other nights leave about
func only(ids: Array) -> void:
	for id: String in _things:
		(_things[id] as Node3D).visible = id in ids


## the sign comes ("much" 1) or goes; `fixed` when it was put right, so a pane clears from where it was written on
func sign_(omen: String, yes: bool, fixed := false) -> void:
	if not _on.has(omen):
		return
	_on[omen][1] = 1.0 if yes else 0.0
	if omen == "river":
		_wiped = 0.001 if fixed and not yes else 0.0
	if omen == "wipe":
		_ring.visible = yes or fixed
	_tick = 0.0


func all_quiet() -> void:
	for o: String in _on:
		_on[o] = [0.0, 0.0]
	_wiped = 0.0
	_ring.visible = false


func dip(then: Callable) -> void:
	if _dip >= 0.0 and _then.is_valid():
		_then.call()
	_dip = 0.0
	_then = then


## the song itself: what the machine plays when it plays by itself
func tune(st: AudioStream) -> void:
	_song.stream = st


func _process(delta: float) -> void:
	_t += delta
	for o: String in _on:
		_on[o][0] = move_toward(float(_on[o][0]), float(_on[o][1]), delta * (0.55 if o in ["grill", "river"] else 1.6))
	var k: float = _on["grill"][0]
	for m: ShaderMaterial in _smoke:
		m.set_shader_parameter("clock", _t)
		m.set_shader_parameter("much", k)
	if _wiped > 0.0:                                 # written on: it clears from the middle
		_wiped = minf(_wiped + delta * 0.45, 1.0)
		_fog.set_shader_parameter("clear_", _wiped)
		_fog.set_shader_parameter("much", 1.0)
	else:
		_fog.set_shader_parameter("clear_", 0.0)
		_fog.set_shader_parameter("much", _on["river"][0])
	for m: ShaderMaterial in _panes:                 # they go along with it, a little
		m.set_shader_parameter("much", 0.42 * float(_on["river"][0]))
	var tk: float = _on["tube"][0]
	if not _tube.is_empty():                          # every two seconds: out, half on, on
		var u := fposmod(_t, 2.0)
		var out := 1.0 if u < 0.07 else (0.35 if u < 0.13 else (0.85 if u < 0.17 else 0.0))
		_tube["base"] = lerpf(float(_far["tube"][1]), lerpf(float(_far["tube"][1]) + 0.35, -0.25, out), tk)
		if tk > 0.5 and u < 0.05 and _tick <= 0.0:
			SFXBank.play("vn_light_switch", 0.20)
			_tick = 1.0
	_tick -= delta
	var sg: float = _on["song"][0]
	for i in _juke.size():
		_juke[i]["much"] = lerpf(float(_far["juke%d" % (i + 1)]), 0.95, sg)
		_juke[i]["base"] = sg * 0.35
	if sg > 0.02 and _song.stream != null:
		if not _song.playing:
			_song.play()
		_song.volume_db = linear_to_db(maxf(sg, 0.001)) - 7.0
	elif _song.playing:
		_song.stop()
	var b: float = _on["bell"][0]
	_bell.rotation = Vector3(sin(_t * 31.0) * 0.16, 0, sin(_t * 27.0 + 1.0) * 0.20) * b * (0.35 + 0.65 * maxf(0.0, sin(_t * 1.9)))
	if b > 0.5 and _tick <= 0.0:
		SFXBank.play("vn_shop_bell", 0.07)
		_tick = 3.3
	var h: float = _on["lights"][0]
	for m: ShaderMaterial in _lamps:
		m.set_shader_parameter("much", h * (0.94 + 0.06 * sin(_t * 23.0)))
	if _dip >= 0.0:
		_dip += delta
		var dark := smoothstep(0.0, 0.16, _dip) * (1.0 - smoothstep(0.34, 0.75, _dip))
		if _dip > 0.50 and _dip < 0.56:                # it catches, drops, and catches
			dark = maxf(dark, 0.55)
		_dark.set_shader_parameter("much", dark * 0.97)
		if _dip > 0.20 and _then.is_valid():
			var f := _then
			_then = Callable()
			f.call()
		if _dip > 0.8:
			_dip = -1.0
			_dark.set_shader_parameter("much", 0.0)
