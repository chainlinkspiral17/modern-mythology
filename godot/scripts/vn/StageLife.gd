extends Node3D
## StageLife — what moves in a painted place when nobody does (draft 1,
## 2026-12-24). Andy: "the scenes are too static, there needs to be ambient
## light changes, dust motes, things that bring life to the scene." / "the
## jukebox light humming."
## A set file's "life" says what there is:
##   "lights": [{"at", "reach" metres, "colour", "kind": lamp | tube | juke | far | ember, "much" 0..1}]
##       the paint near each one swells and sinks with it, and so does the
##       light on the people (their own lamp nearest to it)
##   "dust":   [{"from", "to", "count"}]     motes in the light, in a box of air
##   "steam":  [[x, y, z], …]
##   "sounds": [{"at", "file", "db", "reach", "dull"}]   louder as the camera nears; dull: heard through a wall, nothing above so many Hz
## A shot turns it up or down with "life": 0 still .. 1 .. 2 restless. All of it
## is small: a room at rest, not a show.

##   "swing":  [{"name", "much" degrees, "light": n}]   what hangs from a wire (painted loose by paint_set.py), and which of the lights goes with it
##   "energy": {"low", "high", "street", "much", "sparks"}   a place that is lit from inside: the model city
const MOST := 10
var mat: ShaderMaterial                    # the painted set, or null while the place is still dots
var level := 1.0
var _lights: Array = []
var glows: Array = []                      # the sheets of one of Andy's paintings (ReliefSet): their paint swells and sinks with the lights
var beam := {}                             # "beam": {"from", "to", "x", "glass": [z0, y0, z1, y1], "colour"}: headlights that go by outside once, when a cue sends them ("life_beam" seconds)
var _beam_t := -1.0
var _beam_s := 4.0
var _t := 0.0
var _now := 1.0
var _lamp_of: Array = []                   # for each light the stage lamp that follows it, and that lamp's own strength
var _seeds: Array[float] = []
var _bulbs: Array = []
var _dust: Array[MultiMeshInstance3D] = []
var _steam: Array[MeshInstance3D] = []

var _spin: Array = []
var _shade: Array = []                     # the pieces of a fan and their doubles that throw its shadow: [[piece, double], …]
var _windy := false
var _sprays: Array[ShaderMaterial] = []
var _swing: Array = []                     # [node, where it hangs, how long, how far, seed, light or -1]
var _energy := 0.0
var _moved := PackedVector4Array()

## sparks that rise off the model city and go out
const SPARK := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float clock = 0.0;
uniform float much = 1.0;
uniform vec3 by = vec3(0.0);
uniform vec3 low;
uniform vec3 span;
varying vec3 tone;
varying vec2 q;
float h(float n) { return fract(sin(n * 91.3458) * 47453.5453); }
void vertex() {
	float i = float(INSTANCE_ID);
	float t = clock * mix(0.07, 0.19, h(i + 3.0)) + h(i + 7.0) * 9.0;
	float age = fract(t);
	float n = floor(t);
	vec2 u = vec2(h(i * 1.7 + n * 3.1), h(i * 2.3 + n * 5.7));
	vec3 p = low + vec3(u.x, 0.0, u.y) * span * vec3(1.0, 0.0, 1.0);
	float up = age * mix(0.12, 1.0, pow(h(i + n), 2.0)) * span.y;
	p += vec3(sin(clock * 0.6 + i) * 0.03 * age, up, cos(clock * 0.5 + i * 2.0) * 0.03 * age);
	float k = smoothstep(0.0, 0.12, age) * pow(1.0 - age, 1.6) * (0.6 + 0.4 * sin(clock * 5.0 + i * 3.0));
	tone = mix(vec3(1.0, 0.60, 0.20), vec3(0.25, 0.80, 1.0), step(0.84, h(i + 19.0))) * k;
	vec3 v = (VIEW_MATRIX * vec4(p + by, 1.0)).xyz;
	float size = max(0.0030, -v.z * 0.0013);
	tone *= pow(0.0042 / size, 0.8) * smoothstep(0.25, 0.7, -v.z);
	q = VERTEX.xy;
	POSITION = PROJECTION_MATRIX * vec4(v + vec3(VERTEX.xy * size, 0.0), 1.0);
}
void fragment() {
	float d = length(q);
	ALBEDO = tone * (exp(-d * d * 9.0) + 0.18 * (1.0 - smoothstep(0.0, 1.0, d))) * much;
}
"""

const MOTE := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float clock = 0.0;
uniform float much = 1.0;
uniform vec3 by = vec3(0.0);          // where this place stands: a batch without places of its own has no MODEL_MATRIX to ask
uniform vec3 low;
uniform vec3 span;
uniform vec3 tone : source_color = vec3(1.0, 0.78, 0.5);
uniform vec4 lamp[10];
uniform int lamps = 0;
varying float glow;
varying vec2 q;
float h(float n) { return fract(sin(n * 91.3458) * 47453.5453); }
void vertex() {
	float i = float(INSTANCE_ID);
	vec3 r = vec3(h(i + 1.0), h(i + 31.0), h(i + 71.0));
	vec3 p = r * span;
	p += vec3(clock * 0.012 * (h(i + 5.0) - 0.35), -clock * 0.010 * (0.3 + h(i + 9.0)), clock * 0.010 * (h(i + 13.0) - 0.5));
	p += vec3(sin(clock * 0.21 + r.x * 40.0), sin(clock * 0.17 + r.y * 40.0), sin(clock * 0.19 + r.z * 40.0)) * 0.07;
	p = low + mod(p, span);
	float near = 0.0;
	for (int k = 0; k < lamps; k++) {
		float d = distance(p, lamp[k].xyz) / lamp[k].w;
		near += exp(-d * d * 3.0);
	}
	vec3 v = (VIEW_MATRIX * vec4(p + by, 1.0)).xyz;
	float size = 0.0016 + 0.0022 * h(i + 17.0);
	size = max(size, -v.z * 0.0009);                     // never thinner than a pixel or so: it would sparkle
	q = VERTEX.xy;
	float turn = 0.45 + 0.55 * sin(clock * (0.5 + h(i + 23.0)) + i);      // it catches the light and loses it
	glow = clamp(near, 0.0, 1.0) * max(turn, 0.0) * smoothstep(0.35, 0.9, -v.z) * (1.0 - smoothstep(5.0, 9.0, -v.z)) * pow(0.0024 / size, 1.2);
	POSITION = PROJECTION_MATRIX * vec4(v + vec3(VERTEX.xy * size, 0.0), 1.0);
}
void fragment() {
	float a = 1.0 - smoothstep(0.2, 1.0, length(q));
	ALBEDO = tone * a * glow * much * 0.55;
}
"""

## rain: a box of it goes with the camera, wrapped, so that a few hundred drops fill a night; none falls under a roof
const RAIN := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float clock = 0.0;
uniform float much = 1.0;
uniform vec3 by = vec3(0.0);          // where this place stands: a batch without places of its own has no MODEL_MATRIX to ask
uniform vec3 span = vec3(16.0, 9.0, 16.0);
uniform vec3 tone : source_color = vec3(0.62, 0.70, 0.86);
uniform vec2 wind = vec2(0.6, 0.25);
uniform vec4 lamp[10];
uniform vec3 lamp_tone[10];
uniform int lamps = 0;
uniform vec3 dry_low[6];
uniform vec3 dry_high[6];
uniform int dries = 0;
uniform float ground = 0.0;
varying vec3 light_;
varying vec2 q;
float h(float n) { return fract(sin(n * 91.3458) * 47453.5453); }
void vertex() {
	float i = float(INSTANCE_ID);
	vec3 r = vec3(h(i + 1.0), h(i + 31.0), h(i + 71.0));
	float fast = 7.4 + 2.2 * h(i + 5.0);
	vec3 eye = INV_VIEW_MATRIX[3].xyz - by;
	vec3 fall = vec3(wind.x, -fast, wind.y);
	vec3 low = eye - span * 0.5;
	vec3 p = low + mod(r * span + fall * clock - low, span);
	float ok = step(ground, p.y);
	for (int k = 0; k < dries; k++) { if (all(greaterThan(p, dry_low[k])) && all(lessThan(p, dry_high[k]))) { ok = 0.0; } }
	light_ = tone * 0.55;
	for (int k = 0; k < lamps; k++) { float d = distance(p, lamp[k].xyz) / (lamp[k].w * 1.6); light_ += lamp_tone[k] * exp(-d * d * 2.0) * 0.85; }
	vec3 v = (VIEW_MATRIX * vec4(p + by, 1.0)).xyz;
	vec3 along = normalize(mat3(VIEW_MATRIX) * fall);
	vec3 side = normalize(cross(along, v));
	float wide = max(0.0014, -v.z * 0.00062);
	light_ *= ok * much * smoothstep(0.5, 1.6, -v.z) * (1.0 - smoothstep(span.x * 0.32, span.x * 0.5, -v.z)) * (0.0021 / wide) * (0.55 + 0.45 * h(i + 9.0));
	q = VERTEX.xy;
	POSITION = PROJECTION_MATRIX * vec4(v + side * VERTEX.x * wide + along * VERTEX.y * fast * 0.013, 1.0);
}
void fragment() {
	ALBEDO = light_ * (1.0 - q.x * q.x) * smoothstep(1.0, 0.2, abs(q.y)) * 1.2;
}
"""

## and where it lands: a ring that opens and is gone, on boards, asphalt and water
const RING := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float clock = 0.0;
uniform float much = 1.0;
uniform vec3 by = vec3(0.0);          // where this place stands: a batch without places of its own has no MODEL_MATRIX to ask
uniform vec4 plot[6];          // x0, z0, x1, z1
uniform vec2 high[6];          // the height at x0 and at x1
uniform int plots = 1;
uniform vec3 tone : source_color = vec3(0.62, 0.70, 0.86);
uniform vec4 lamp[10];
uniform vec3 lamp_tone[10];
uniform int lamps = 0;
varying vec3 light_;
varying float age;
float h(float n) { return fract(sin(n * 91.3458) * 47453.5453); }
void vertex() {
	float i = float(INSTANCE_ID);
	float t = clock * (1.7 + 0.9 * h(i + 3.0)) + h(i + 7.0) * 9.0;
	age = fract(t);
	float n = floor(t);
	int k = int(mod(i, float(plots)));
	vec2 u = vec2(h(i * 1.7 + n * 3.1), h(i * 2.3 + n * 5.7));
	vec3 p = vec3(mix(plot[k].x, plot[k].z, u.x), mix(high[k].x, high[k].y, u.x) + 0.012, mix(plot[k].y, plot[k].w, u.y));
	light_ = tone * 0.45;
	for (int j = 0; j < lamps; j++) { float d = distance(p, lamp[j].xyz) / (lamp[j].w * 1.8); light_ += lamp_tone[j] * exp(-d * d * 2.0) * 0.8; }
	float r = 0.012 + 0.060 * age;
	vec3 w = p + by + vec3(VERTEX.x * r, 0.0, VERTEX.y * r);
	light_ *= much * (1.0 - age) * (1.0 - age) * (1.0 - smoothstep(9.0, 16.0, distance(w, INV_VIEW_MATRIX[3].xyz)));
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}
void fragment() {
	float d = length(UV * 2.0 - 1.0);
	float a = smoothstep(0.62, 0.85, d) * smoothstep(1.0, 0.88, d) + 0.5 * exp(-d * d * 30.0) * step(age, 0.18);
	ALBEDO = light_ * a * 0.55;
}
"""

const WISP := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float clock = 0.0;
uniform float much = 1.0;
uniform float seed = 0.0;
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); vec4 s = fract(sin(vec4(dot(i, vec2(12.7, 311.7)), dot(i + vec2(1, 0), vec2(12.7, 311.7)), dot(i + vec2(0, 1), vec2(12.7, 311.7)), dot(i + vec2(1, 1), vec2(12.7, 311.7)))) * 43758.5); return mix(mix(s.x, s.y, f.x), mix(s.z, s.w, f.x), f.y); }
void vertex() {
	vec3 up = vec3(0.0, 1.0, 0.0);
	vec3 at = MODEL_MATRIX[3].xyz;
	vec3 side = normalize(cross(up, at - INV_VIEW_MATRIX[3].xyz));
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at + side * VERTEX.x + up * (VERTEX.y + 0.5 * 0.34), 1.0);
}
void fragment() {
	float y = 1.0 - UV.y;
	float bend = (n2(vec2(y * 3.0 - clock * 0.55, seed)) - 0.5) * 0.7 * y;
	float w = mix(0.10, 0.34, y);
	float a = exp(-pow((UV.x - 0.5 - bend * 0.5) / w, 2.0) * 3.0) * smoothstep(0.0, 0.12, y) * pow(1.0 - y, 1.3);
	a *= 0.45 + 0.75 * n2(vec2(UV.x * 5.0 + seed, y * 6.0 - clock * 0.9));
	ALBEDO = vec3(1.0, 0.86, 0.68) * a * 0.13 * much;
}
"""


func open(spec: Dictionary, set_mat: ShaderMaterial, lamps: Array, silent: bool) -> void:
	mat = set_mat
	_lights = (spec.get("lights", []) as Array).slice(0, MOST)
	var at := PackedVector4Array()
	var col := PackedVector3Array()
	for l: Dictionary in _lights:
		var p := Vector3(l["at"][0], l["at"][1], l["at"][2])
		at.append(Vector4(p.x, p.y, p.z, float(l.get("reach", 1.6))))
		var c: Array = l.get("colour", [1.0, 0.72, 0.42])
		col.append(Vector3(c[0], c[1], c[2]))
		_seeds.append(randf() * 100.0)
		var best: OmniLight3D = null
		for o: OmniLight3D in lamps:
			if o.position.distance_to(p + position) < 1.8 and (best == null or o.position.distance_to(p + position) < best.position.distance_to(p + position)):
				best = o
		_lamp_of.append([best, best.light_energy if best != null else 0.0])
		if l.has("bulb"):                          # painted dark, and it is on
			var tube := MeshInstance3D.new()
			var bm := BoxMesh.new()
			bm.size = Vector3(l["bulb"][0], l["bulb"][1], l["bulb"][2])
			tube.mesh = bm
			tube.position = p
			var tm := StandardMaterial3D.new()
			tm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			tube.material_override = tm
			add_child(tube)
			_bulbs.append([tube, _seeds.size() - 1, Color(c[0], c[1], c[2])])
	at.resize(MOST)
	_moved = at.duplicate()
	col.resize(MOST)
	if mat != null:
		mat.set_shader_parameter("light_at", at)
		mat.set_shader_parameter("light_colour", col)
		mat.set_shader_parameter("lights", _lights.size())
	for m: ShaderMaterial in glows:
		var many := PackedFloat32Array()
		many.resize(MOST)
		m.set_shader_parameter("glow_at", at)
		m.set_shader_parameter("glow_on", many)
		m.set_shader_parameter("glows", _lights.size())
	beam = spec.get("beam", {})
	if not beam.is_empty():
		for m: ShaderMaterial in glows:
			var gl: Array = beam["glass"]
			m.set_shader_parameter("beam_x", float(beam["x"]))
			m.set_shader_parameter("beam_glass", Vector4(gl[0], gl[1], gl[2], gl[3]))
	for d: Dictionary in spec.get("dust", []):
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_2D
		var quad := QuadMesh.new()
		quad.size = Vector2(2, 2)
		mm.mesh = quad
		mm.instance_count = int(d.get("count", 260))
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = MOTE
		var low := Vector3(d["from"][0], d["from"][1], d["from"][2])
		var span := Vector3(d["to"][0], d["to"][1], d["to"][2]) - low
		m.set_shader_parameter("by", position)
		m.set_shader_parameter("low", low)
		m.set_shader_parameter("span", span)
		m.set_shader_parameter("lamp", at)
		m.set_shader_parameter("lamps", _lights.size())
		m.render_priority = 1
		mi.material_override = m
		mi.custom_aabb = AABB(low, span).grow(0.5)
		add_child(mi)
		_dust.append(mi)
	for s: Array in spec.get("steam", []):
		var w := MeshInstance3D.new()
		var sheet := QuadMesh.new()
		sheet.size = Vector2(0.16, 0.34)
		w.mesh = sheet
		w.position = Vector3(s[0], s[1], s[2])
		var wm := ShaderMaterial.new()
		wm.shader = Shader.new()
		wm.shader.code = WISP
		wm.set_shader_parameter("seed", randf() * 30.0)
		wm.render_priority = 1
		w.material_override = wm
		w.extra_cull_margin = 0.5
		add_child(w)
		_steam.append(w)
	var loose: Dictionary = get_meta("loose", {})
	for d: Dictionary in spec.get("spin", []):           # what turns about where it hangs: {"name", "turns" a second}: a ceiling fan
		if loose.has(String(d["name"])):
			_spin.append([loose[String(d["name"])], float(d.get("turns", 0.6)) * TAU])
			if d.has("shade") and (d["shade"] as Dictionary).has("of") and mat != null:
				_open_shade(d["shade"], loose)
	if mat != null and spec.has("grain"):                 # how much of the brush shows where a camera goes nearer than the paintings did (1)
		mat.set_shader_parameter("grain", float(spec["grain"]))
	if mat != null and spec.has("leaves"):
		_boxes("leaves", "leaf_low", "leaf_high", spec["leaves"]["boxes"], 8)
		mat.set_shader_parameter("leaf_far", float(spec["leaves"].get("far", 0.014)))
	if mat != null and spec.has("sway"):
		_boxes("sways", "sway_low", "sway_high", spec["sway"]["boxes"], 4)
		mat.set_shader_parameter("sway_far", float(spec["sway"].get("far", 0.012)))
	_windy = mat != null and (spec.has("leaves") or spec.has("sway"))
	for d: Dictionary in spec.get("spray", []):
		_open_spray(d)
	for d: Dictionary in spec.get("swing", []):
		if loose.has(String(d["name"])):
			var n: Node3D = loose[String(d["name"])]
			_swing.append([n, n.position, float(d.get("long", 2.4)), float(d.get("much", 1.0)), randf() * 50.0, int(d.get("light", -1))])
	if spec.has("energy") and mat != null:
		_open_energy(spec["energy"])
	if spec.has("rain"):
		_open_rain(spec["rain"], at, col)
	if silent:
		return
	for s: Dictionary in spec.get("sounds", []):
		if not ResourceLoader.exists(String(s["file"])):
			continue
		var a := AudioStreamPlayer3D.new()
		var st: AudioStream = load(String(s["file"]))
		if st is AudioStreamOggVorbis:
			(st as AudioStreamOggVorbis).loop = true
		a.stream = st
		a.position = Vector3(s["at"][0], s["at"][1], s["at"][2])
		a.volume_db = float(s.get("db", -10.0))
		a.pitch_scale = float(s.get("pitch", 1.0))
		a.unit_size = float(s.get("near", 1.6))
		a.max_distance = float(s.get("reach", 9.0))
		a.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
		if s.has("dull"):
			a.attenuation_filter_cutoff_hz = float(s["dull"])
			a.attenuation_filter_db = -60.0
		a.bus = "SFX" if AudioServer.get_bus_index("SFX") >= 0 else "Master"
		add_child(a)
		a.play()


func _open_energy(d: Dictionary) -> void:
	_energy = float(d.get("much", 1.0))
	var low := Vector3(d["low"][0], d["low"][1], d["low"][2])
	var high := Vector3(d["high"][0], d["high"][1], d["high"][2])
	mat.set_shader_parameter("energy_low", low)
	mat.set_shader_parameter("energy_high", high)
	mat.set_shader_parameter("street", float(d.get("street", low.y)))
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_2D
	var quad := QuadMesh.new()
	quad.size = Vector2(2, 2)
	mm.mesh = quad
	mm.instance_count = int(d.get("sparks", 220))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = SPARK
	low.y = float(d.get("street", low.y)) + 0.02
	m.set_shader_parameter("by", position)
	m.set_shader_parameter("low", low + Vector3(0.12, 0, 0.12))
	m.set_shader_parameter("span", Vector3(high.x - low.x - 0.24, float(d.get("rise", 0.7)), high.z - low.z - 0.24))
	m.render_priority = 1
	mi.material_override = m
	mi.custom_aabb = AABB(low, high - low).grow(1.0)
	add_child(mi)
	_dust.append(mi)


## "rain": {"count": 900, "wind": [x, z], "floor": y, "dry": [[x0, y0, z0, x1, y1, z1], …], "plots": [[x0, z0, x1, z1, height at x0, height at x1], …], "tone": [r, g, b]}
func _open_rain(d: Dictionary, at: PackedVector4Array, col: PackedVector3Array) -> void:
	for kind in 2:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_2D
		var quad := QuadMesh.new()
		quad.size = Vector2(2, 2)
		mm.mesh = quad
		mm.instance_count = int(d.get("count", 900)) if kind == 0 else int(d.get("rings", 420))
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = RAIN if kind == 0 else RING
		m.set_shader_parameter("lamp", at)
		m.set_shader_parameter("by", position)
		m.set_shader_parameter("lamp_tone", col)
		m.set_shader_parameter("lamps", _lights.size())
		var tone: Array = d.get("tone", [0.62, 0.70, 0.86])
		m.set_shader_parameter("tone", Color(tone[0], tone[1], tone[2]))
		if kind == 0:
			var w: Array = d.get("wind", [0.6, 0.25])
			m.set_shader_parameter("wind", Vector2(w[0], w[1]))
			m.set_shader_parameter("ground", float(d.get("floor", 0.0)))
			var lo := PackedVector3Array()
			var hi := PackedVector3Array()
			for b: Array in d.get("dry", []):
				lo.append(Vector3(b[0], b[1], b[2]))
				hi.append(Vector3(b[3], b[4], b[5]))
			m.set_shader_parameter("dries", lo.size())
			lo.resize(6)
			hi.resize(6)
			m.set_shader_parameter("dry_low", lo)
			m.set_shader_parameter("dry_high", hi)
		else:
			var plot := PackedVector4Array()
			var high := PackedVector2Array()
			for b: Array in d.get("plots", []):
				plot.append(Vector4(b[0], b[1], b[2], b[3]))
				high.append(Vector2(b[4], b[5]))
			if plot.is_empty():
				continue
			m.set_shader_parameter("plots", plot.size())
			plot.resize(6)
			high.resize(6)
			m.set_shader_parameter("plot", plot)
			m.set_shader_parameter("high", high)
		m.render_priority = 1
		mi.material_override = m
		mi.custom_aabb = AABB(Vector3(-100, -20, -100), Vector3(200, 60, 200))
		add_child(mi)
		_dust.append(mi)


## the scene is in another place for now: nothing here is seen or heard
func away(yes: bool) -> void:
	visible = not yes
	for a: Node in get_children():
		if a is AudioStreamPlayer3D:
			(a as AudioStreamPlayer3D).stream_paused = yes


## the headlights go by, in so many seconds
func pass_by(seconds: float) -> void:
	_beam_t = 0.0
	_beam_s = seconds


func _wave(kind: String, t: float) -> float:
	match kind:
		"flame":                               # a candle in glass: it stands, leans in a breath of air, and stands again
			var air := smoothstep(0.15, 0.95, sin(t * 0.53) * 0.6 + sin(t * 0.29 + 1.7) * 0.5)
			return 0.35 * sin(t * 1.9) + 0.25 * sin(t * 4.3 + 0.8) + air * (0.5 * sin(t * 9.7) + 0.35 * sin(t * 14.9 + 2.0)) - 0.4 * air
		"juke":                                # colour turning behind glass, and a transformer that is never quite steady
			return 0.62 * sin(t * 0.9) + 0.30 * sin(t * 2.3 + 1.0) + 0.10 * sin(t * 13.0) * maxf(0.0, sin(t * 0.7))
		"tube":                                # steady, steady, and then not
			var gate := sin(t * 0.37) + sin(t * 0.83 + 2.0) + sin(t * 0.21 + 4.0)
			return 0.12 * sin(t * 1.1) - (1.6 if gate > 2.25 and sin(t * 31.0) + sin(t * 47.0) > 0.35 else 0.0)
		"far":                                 # lights across water
			return 0.5 * sin(t * 1.7) + 0.5 * sin(t * 2.9 + 1.3)
		"ember":                               # small lights that work at something
			return 0.55 * sin(t * 2.1) + 0.45 * sin(t * 3.7 + 0.6) + 0.3 * sin(t * 0.5)
	return 0.7 * sin(t * 0.43) + 0.3 * sin(t * 1.31 + 2.0)      # a lamp on a long wire


func _process(delta: float) -> void:
	_t += delta
	_now = lerpf(_now, level, 1.0 - exp(-1.5 * delta))
	var on := PackedFloat32Array()
	for i in _lights.size():
		var l: Dictionary = _lights[i]
		var x := _wave(String(l.get("kind", "lamp")), _t + _seeds[i]) * float(l.get("much", 0.10)) * _now
		on.append(x + float(l.get("base", 0.0)))      # base: brighter than it was painted
		var o: OmniLight3D = _lamp_of[i][0]
		if o != null:
			o.light_energy = float(_lamp_of[i][1]) * (1.0 + x * 0.8)
	if not glows.is_empty():
		on.resize(MOST)
	for m: ShaderMaterial in glows:
		m.set_shader_parameter("glow_on", on)
	if _beam_t >= 0.0 and not beam.is_empty():
		_beam_t += delta / _beam_s
		var k := smoothstep(0.0, 0.16, _beam_t) * (1.0 - smoothstep(0.72, 1.0, _beam_t))
		var c: Array = beam.get("colour", [1.0, 0.90, 0.70])
		var from := Vector3(beam["from"][0], beam["from"][1], beam["from"][2])
		var to := Vector3(beam["to"][0], beam["to"][1], beam["to"][2])
		for m: ShaderMaterial in glows:
			m.set_shader_parameter("beam_at", from.lerp(to, minf(_beam_t, 1.0)))
			m.set_shader_parameter("beam_tone", Vector3(c[0], c[1], c[2]) * k)
		if _beam_t > 1.0:
			_beam_t = -1.0
	for w: Array in _spin:
		(w[0] as Node3D).rotation.y = fposmod(_t * float(w[1]), TAU)
	for w: Array in _shade:
		(w[1] as Node3D).transform = (w[0] as Node3D).transform
	if _windy:
		mat.set_shader_parameter("wind", _t)
	for m: ShaderMaterial in _sprays:
		m.set_shader_parameter("clock", _t)
	for w: Array in _swing:                        # a pendulum's own time, two ways at once, and a draught that comes and goes
		var beat := sqrt(9.8 / maxf(0.3, float(w[2])))
		var t := _t + float(w[4])
		var gust := 0.55 + 0.45 * sin(t * 0.13) * sin(t * 0.071 + 1.0)
		var by := deg_to_rad(float(w[3])) * gust * _now
		var turned := Basis.from_euler(Vector3(sin(t * beat) * by, 0, sin(t * beat * 0.97 + 1.3) * by * 0.7))
		(w[0] as Node3D).basis = turned
		if int(w[5]) >= 0:                         # its light goes with it, over the paint and over the people
			var l0: Dictionary = _lights[int(w[5])]
			var at0 := Vector3(l0["at"][0], l0["at"][1], l0["at"][2])
			var off := turned * (at0 - (w[1] as Vector3)) - (at0 - (w[1] as Vector3))
			if mat != null:
				_moved[int(w[5])] = Vector4(at0.x + off.x * 3.0, at0.y + off.y, at0.z + off.z * 3.0, float(l0.get("reach", 1.6)))      # further than it hangs: the pool it throws swings wider
			var o2: OmniLight3D = _lamp_of[int(w[5])][0]
			if o2 != null:
				o2.position = at0 + off + position
	if mat != null and not _swing.is_empty():
		mat.set_shader_parameter("light_at", _moved)
	if mat != null and _energy > 0.0:
		mat.set_shader_parameter("clock", _t)
		mat.set_shader_parameter("energy", _energy * clampf(_now, 0.0, 2.0))
	for b: Array in _bulbs:
		var up := clampf(0.92 + (on[int(b[1])] - float(_lights[int(b[1])].get("base", 0.0))) * 1.2, 0.12, 1.0)
		((b[0] as MeshInstance3D).material_override as StandardMaterial3D).albedo_color = (b[2] as Color).lerp(Color.WHITE, 0.45) * up
	on.resize(MOST)
	if mat != null:
		mat.set_shader_parameter("light_on", on)
	for d: MultiMeshInstance3D in _dust:
		(d.material_override as ShaderMaterial).set_shader_parameter("clock", _t)
		(d.material_override as ShaderMaterial).set_shader_parameter("much", clampf(_now, 0.0, 1.6))
	for w: MeshInstance3D in _steam:
		(w.material_override as ShaderMaterial).set_shader_parameter("clock", _t)
		(w.material_override as ShaderMaterial).set_shader_parameter("much", clampf(_now, 0.0, 1.4))


## a lawn sprinkler that is broken: water thrown from one place to another, in beats, not in a line
const SPRAY := """
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float clock = 0.0;
uniform vec3 by = vec3(0.0);
uniform vec3 from;
uniform vec3 to;
uniform float high = 0.5;
uniform float beat = 1.35;
uniform vec3 tone : source_color = vec3(0.86, 0.90, 0.94);
varying float a;
varying vec2 q;
float h(float n) { return fract(sin(n * 91.3458) * 47453.5453); }
void vertex() {
	float i = float(INSTANCE_ID);
	float fly = 0.62;
	float when = clock - h(i + 3.0) * 3.0;
	float age = fract(when / (fly * 1.7)) * 1.7;              // 0..1 in the air, past 1 it lies on the ground a moment
	float born = when - age * fly;
	float gust = smoothstep(0.05, 0.30, fract(born * beat)) * (1.0 - smoothstep(0.55, 0.80, fract(born * beat)));
	float strong = mix(0.55, 1.0, gust) * mix(0.82, 1.06, h(i + 9.0));
	float u = min(age, 1.0);
	vec3 side = normalize(cross(to - from, vec3(0.0, 1.0, 0.0)));
	vec3 p = mix(from, from + (to - from) * strong, u);
	p.y += 4.0 * high * strong * strong * u * (1.0 - u) + (to.y - from.y) * u * (1.0 - strong);
	p += side * (h(i + 21.0) - 0.5) * 0.34 * u + vec3(0.0, (h(i + 27.0) - 0.5) * 0.10 * u, 0.0);
	if (age > 1.0) { float k = (age - 1.0) / 0.7; p += vec3(h(i + 5.0) - 0.5, 0.5 * k * (1.0 - k), h(i + 6.0) - 0.5) * vec3(0.3, 0.35, 0.3) * k; }
	vec3 v = (VIEW_MATRIX * vec4(p + by, 1.0)).xyz;
	float size = max(0.013, -v.z * 0.0010);
	vec3 way = (VIEW_MATRIX * vec4(to - from + vec3(0.0, 4.0 * high * (1.0 - 2.0 * u), 0.0), 0.0)).xyz;
	vec2 d = normalize(way.xy + vec2(1e-4));
	float len = age > 1.0 ? 1.0 : 2.6;
	q = VERTEX.xy;
	a = mix(0.18, 1.0, gust) * (age > 1.0 ? 1.0 - (age - 1.0) / 0.7 : 1.0) * smoothstep(0.0, 0.08, age);
	POSITION = PROJECTION_MATRIX * vec4(v + vec3(d * VERTEX.y * len + vec2(-d.y, d.x) * VERTEX.x, 0.0) * size, 1.0);
}
void fragment() {
	ALBEDO = tone;
	ALPHA = a * (1.0 - smoothstep(0.2, 1.0, length(q))) * 0.85;
}
"""

func _open_spray(d: Dictionary) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_2D
	var quad := QuadMesh.new()
	quad.size = Vector2(2, 2)
	mm.mesh = quad
	mm.instance_count = int(d.get("count", 420))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = SPRAY
	var a := Vector3(d["from"][0], d["from"][1], d["from"][2])
	var b := Vector3(d["to"][0], d["to"][1], d["to"][2])
	m.set_shader_parameter("by", position)
	m.set_shader_parameter("from", a)
	m.set_shader_parameter("to", b)
	m.set_shader_parameter("high", float(d.get("high", 0.5)))
	if d.has("tone"):
		m.set_shader_parameter("tone", Color(d["tone"][0], d["tone"][1], d["tone"][2]))
	m.render_priority = 1
	mi.material_override = m
	mi.custom_aabb = AABB(a, Vector3.ZERO).expand(b).grow(1.5)
	add_child(mi)
	_sprays.append(m)


func close() -> void:
	for l: Array in _lamp_of:
		if l[0] != null:
			(l[0] as OmniLight3D).light_energy = float(l[1])
	queue_free()


func _boxes(many: String, low: String, high: String, of: Array, most: int) -> void:
	var a := PackedVector3Array()
	var b := PackedVector3Array()
	for x: Array in of.slice(0, most):
		a.append(Vector3(x[0], x[1], x[2]))
		b.append(Vector3(x[3], x[4], x[5]))
	mat.set_shader_parameter(many, a.size())
	a.resize(most)
	b.resize(most)
	mat.set_shader_parameter(low, a)
	mat.set_shader_parameter(high, b)


## A ceiling fan's shadow, thrown up at the ceiling (Andy, 2026-12-25: "the
## shadows just look like the blades, the whole fan unit gets a shadow cast up").
## Its pieces are drawn once more as they would fall on the ceiling from the
## light, all into one picture, and painted_set.gdshader lays that on softly.
##   "shade": {"of": [names of loose pieces], "ceiling": y, "light": [x,y,z] below it, "wide": half the picture in metres, "much", "soft"}
const CAST := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, shadows_disabled, fog_disabled;
uniform vec3 light;
uniform vec4 over;
void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 q = light + (p - light) * (over.w - light.y) / max(p.y - light.y, 0.01);
	POSITION = vec4((q.xz - over.xy) / over.z, 0.5, 1.0);
}
void fragment() { ALBEDO = vec3(1.0); }
"""

func _open_shade(h: Dictionary, loose: Dictionary) -> void:
	var from := Vector3(h["light"][0], h["light"][1], h["light"][2])
	var pieces: Array = []
	for n: String in h["of"]:
		if loose.has(n):
			pieces.append(loose[n])
	if pieces.is_empty():
		return
	var hub: Vector3 = (pieces[0] as Node3D).position
	var c := float(h["ceiling"])
	var mid := from + (hub - from) * (c - from.y) / maxf(hub.y - from.y, 0.01)
	var over := Vector4(mid.x, mid.z, float(h.get("wide", 1.3)), c)
	var v := SubViewport.new()
	v.size = Vector2i(640, 640)
	v.own_world_3d = true
	v.transparent_bg = false
	v.msaa_3d = Viewport.MSAA_4X
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(v)
	var e := WorldEnvironment.new()
	e.environment = Environment.new()
	e.environment.background_mode = Environment.BG_COLOR
	e.environment.background_color = Color.BLACK
	v.add_child(e)
	var eye := Camera3D.new()
	v.add_child(eye)
	eye.current = true
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = CAST
	m.set_shader_parameter("light", from)
	m.set_shader_parameter("over", over)
	for p: Node3D in pieces:
		var twin := Node3D.new()
		v.add_child(twin)
		twin.transform = p.transform
		var those: Array = [p] if p is MeshInstance3D else []
		those.append_array(p.find_children("*", "MeshInstance3D", true, false))
		for g: MeshInstance3D in those:
			var x := MeshInstance3D.new()
			x.mesh = g.mesh
			x.transform = Transform3D.IDENTITY if g == p else g.transform
			x.material_override = m
			x.extra_cull_margin = 16000.0
			twin.add_child(x)
		_shade.append([p, twin])
	mat.set_shader_parameter("fan", float(h.get("much", 0.4)))
	mat.set_shader_parameter("fan_soft", float(h.get("soft", 0.05)))
	mat.set_shader_parameter("fan_over", over)
	mat.set_shader_parameter("fan_cast", v.get_texture())
