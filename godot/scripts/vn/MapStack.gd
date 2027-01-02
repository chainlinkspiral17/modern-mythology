extends RefCounted
## MapStack — what a place on Frasier's model city stands on (draft 1,
## 2027-01-01): a pile of his salvage, servers and heat sinks and an old
## receiver, one on another, so that the place reads over the roofs round it.
## Andy: "Map nodes can be more vertical to actually show up on the map."
## Everything is a box of its own depth: a drive stands out of its server, a
## fin stands beside a fin. All in one batch, a few thousand triangles a pile.
##
##   var pile := MapStack.new()
##   pile.build(24, 17, 7)                   24 cells high, for a board 17 cells to a side; 7: which pile
##   var body := pile.body(material)          0 is the middle of the board; its top is half a cell under that
##
## Kinds: 0 painted metal, 1 a light that blinks, 2 a display with figures on it, 3 the strip round its foot.

const V := 0.0084
enum { METAL, LIGHT, SHOW, STRIP }

const SKIN := """
shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;
uniform mat4 home;
uniform float cell = 0.0084;
uniform float clock = 0.0;
uniform float awake = 1.0;
uniform float wave = 9.0;
uniform float street = 0.0;                // where the street is, in the place's own metres: it goes up as the pile comes
uniform float rise = 1.0;
uniform float tall = 0.2;
uniform float woken = 0.0;
uniform vec3 under = vec3(1.0, 0.50, 0.13);
varying vec3 at;
varying flat vec3 n;
varying flat vec3 tint;
varying flat vec4 what;
varying vec2 on;                           // where on this side of it, in cells
float h(float q) { return fract(sin(q * 91.3458) * 47453.5453); }
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void vertex() {
	vec3 size = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz)) / cell;
	n = normalize(mat3(home) * (mat3(MODEL_MATRIX) * (NORMAL / (size * size))));
	at = (home * MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	on = abs(NORMAL.y) > 0.5 ? UV * size.xz : abs(NORMAL.x) > 0.5 ? UV * size.zy : UV * size.xy;
	float under_ = max(street - 0.004 - at.y, 0.0);      // what is still below the street is not there yet
	VERTEX.y += under_ / (size.y * cell);
	at.y += under_;
	tint = COLOR.rgb;
	what = INSTANCE_CUSTOM;
}
void fragment() {
	float key = max(dot(n, normalize(vec3(-0.45, 0.70, 0.55))), 0.0);
	float up = (at.y - street) / cell;
	float low = exp(-max(up, 0.0) / 9.0) * (1.0 - 0.70 * abs(n.y));
	vec3 light = vec3(0.24, 0.205, 0.20) + vec3(0.78, 0.62, 0.44) * key * key + under * low * 1.25;
	vec2 c = floor(on + 0.001);
	float px = max(fwidth(on.x), fwidth(on.y));
	vec2 e = min(fract(on), 1.0 - fract(on));
	float rim = mix(0.76, 1.0, smoothstep(0.02, 0.02 + max(0.09, px), min(e.x, e.y)));
	rim = mix(rim, 0.94, smoothstep(0.16, 0.45, px));
	float grain = 1.0 + ((mod(c.x + c.y, 2.0) - 0.4) * 0.05 + (h2(c + what.y * 57.0) - 0.5) * 0.15) * (1.0 - smoothstep(0.3, 0.9, px));
	vec3 r = tint * grain * rim * light;
	float there = smoothstep(0.0, 0.3, awake - what.y * 0.5);
	if (what.z > 0.5 && what.z < 1.5) {                    // a light on a drive: it works when there is work
		float busy = step(h(floor(clock * mix(3.0, 11.0, h(what.y * 31.0))) * 0.37 + what.y * 97.0), mix(0.10, 0.62, awake));
		float calm = 0.72 + 0.28 * sin(clock * 0.8 + what.y * 40.0);
		r = tint * mix(0.16, 1.5, (what.w > 0.5 ? busy : calm) * mix(0.35, 1.0, there));
	} else if (what.z > 1.5 && what.z < 2.5) {             // figures that go by
		float go = floor(clock * mix(0.6, 2.2, what.y));
		float lit = step(0.52, h2(vec2(c.x + go, c.y) + what.y * 13.0));
		r = tint * (0.07 + 1.15 * lit * mix(0.30, 1.0, there)) * mix(rim, 1.0, 0.5);
	} else if (what.z > 2.5) {                              // the strip: one light that runs round and round
		float a = atan(at.z, at.x) / 6.28318;
		float run = exp(-fract(a * 2.0 - clock * 0.11 + what.y) * 9.0);
		r = tint * (0.16 + 1.25 * run) * mix(0.40, 1.0, awake);
	}
	float front = exp(-pow((up / max(tall / cell, 1.0) * 0.5 - wave * 0.9) * 7.0, 2.0)) * step(wave, 2.0);      // as the place wakes it goes up the pile first
	r += (vec3(0.10, 0.62, 0.32) + r * 0.9) * front * 0.8;
	r *= mix(0.80, 1.05, awake) * (1.0 + 0.16 * woken);
	float coming = 1.0 - smoothstep(0.80, 1.0, rise);      // on its way up it is dark iron, and only its seams are lit, green
	float seam = 1.0 - smoothstep(0.02, 0.10 + 1.2 * px, min(e.x, e.y));
	r *= 1.0 - 0.45 * coming;
	r += vec3(0.16, 0.95, 0.46) * coming * (0.62 * seam * mix(1.0, 0.45, smoothstep(0.2, 0.7, px)) + 0.03 + 0.5 * exp(-max(up, 0.0) / 1.6) * (1.0 - abs(n.y)));
	ALBEDO = r;
}
"""

const IRON := Color(0.125, 0.120, 0.125)
const DARK := Color(0.050, 0.048, 0.055)
const BRASS := Color(0.50, 0.335, 0.125)
const ALU := Color(0.315, 0.300, 0.285)
const COPPER := Color(0.56, 0.235, 0.095)
const PCB := Color(0.040, 0.150, 0.095)
const WOOD := Color(0.255, 0.120, 0.055)
const GREEN := Color(0.20, 1.0, 0.48)
const AMBER := Color(1.0, 0.60, 0.16)
const RED := Color(1.0, 0.16, 0.10)
const BLUE := Color(0.30, 0.70, 1.0)

static var _skin: Shader
static var _box: ArrayMesh

var high := 0
var count := 0
var _rows := PackedFloat32Array()
var _rng := RandomNumberGenerator.new()
var _mid := Vector3.ZERO                   # the piece that is being built: where its middle is, how it is turned
var _turn := 0.0


## touches nothing but numbers: it may run on another thread
func build(high_: int, half: int, which: int) -> void:
	high = high_
	_rng.seed = hash("pile %d" % which)
	var foot := -0.5 - high
	_piece(0, 0, 0)
	_box_(Vector3(0, foot + 0.5, 0), Vector3(half * 2 + 4, 1.0, half * 2 + 4), BRASS * 0.62)
	for s in [-1, 1]:                          # a strip of light round it, let into the edge
		_box_(Vector3(0, foot + 0.55, s * (half + 2.05)), Vector3(half * 2 + 3.4, 0.5, 0.3), GREEN, STRIP, 0.0, 0.3)
		_box_(Vector3(s * (half + 2.05), foot + 0.55, 0), Vector3(0.3, 0.5, half * 2 + 3.4), GREEN, STRIP, 0.0, 0.3)
	var y := foot + 1.0
	var left := high - 1
	var last := ""
	while left > 0:
		var may: Array = [["server", 6], ["switch", 3], ["sink", 6], ["board", 3], ["power", 7], ["receiver", 6], ["plate", 1], ["drives", 8]].filter(func(k: Array) -> bool: return k[1] <= left and k[0] != last and (left - k[1] == 0 or left - k[1] >= 1))
		if left <= 2:
			may = [["plate", left]]
		var k: Array = may[_rng.randi() % may.size()]
		if k[0] == "plate" and left > 2:
			continue
		var tall: int = k[1]
		var top: bool = left - tall <= 0
		_piece(y, 0.0 if top else _rng.randf_range(-0.05, 0.05), 0.0 if top else 0.8)
		var w := half - (0.4 if top else _rng.randf_range(0.0, 1.9))      # half of its width; the one under the board carries all of it
		match k[0]:
			"server": _server(w, tall, 6, 1)
			"drives": _server(w, tall, 5, 2)
			"switch": _switch(w, tall)
			"sink": _sink(w, tall)
			"board": _board(w, tall)
			"power": _power(w, tall)
			"receiver": _receiver(w, tall)
			"plate": _box_(Vector3(0, tall * 0.5, 0), Vector3(w * 2 + 1, tall, w * 2 + 1), BRASS * 0.75)
		last = k[0]
		y += tall
		left -= tall
	_piece(0, 0, 0)
	for i in 3 if high > 9 else 1:             # cables: out of one piece, down, and away under the street
		_cable(half, foot, _rng.randf_range(0.45, 0.95) * high, i)
	count = _rows.size() / 20


func _piece(y: float, turn: float, off: float) -> void:
	_mid = Vector3(_rng.randf_range(-off, off), y, _rng.randf_range(-off, off))
	_turn = turn


## a box: its middle and its size in cells
func _box_(mid: Vector3, size: Vector3, c: Color, kind := METAL, w := 0.0, seed_ := -1.0) -> void:
	var b := Basis(Vector3.UP, _turn)
	var at := (_mid + b * mid) * V
	b = b * Basis.from_scale(size * V)
	_rows.append_array([b.x.x, b.y.x, b.z.x, at.x, b.x.y, b.y.y, b.z.y, at.y, b.x.z, b.y.z, b.z.z, at.z, c.r, c.g, c.b, 1.0, 0.0, seed_ if seed_ >= 0.0 else _rng.randf(), kind, w])


## louvres along both flanks, and the plugs at the back
func _flanks(w: float, tall: float, c: Color) -> void:
	for s in [-1, 1]:
		_box_(Vector3(s * (w - 0.15), tall * 0.5, -w * 0.02), Vector3(0.7, tall * 0.34, w * 1.7), c * 1.35)      # the rail it slid in on
		for i in 7:
			_box_(Vector3(s * (w - 0.25), tall * 0.5 + tall * 0.30, -w * 0.70 + i * w * 0.2), Vector3(0.5, tall * 0.16, w * 0.09), c * 0.55)
	for i in 4:
		_box_(Vector3(-w * 0.6 + i * w * 0.4, tall * 0.5, -w + 0.1), Vector3(w * 0.22, tall * 0.5, 0.8), c * (0.6 if i % 2 == 0 else 1.5))


func _server(w: float, tall: float, across: int, rows: int) -> void:
	var c := IRON.lerp(BRASS, _rng.randf() * 0.35) * _rng.randf_range(0.85, 1.25)
	_box_(Vector3(0, tall * 0.5, 0), Vector3(w * 2 - 1, tall - 0.25, w * 2 - 1), c)
	_flanks(w, tall, c)
	_box_(Vector3(0, tall * 0.5, w - 0.3), Vector3(w * 2, tall - 0.5, 0.6), c * 0.62)
	for s in [-1, 1]:                          # its handles
		_box_(Vector3(s * (w - 0.7), tall * 0.5, w + 1.0), Vector3(0.6, tall * 0.62, 0.5), BRASS * 1.1)
		for k in [-1, 1]:
			_box_(Vector3(s * (w - 0.7), tall * 0.5 + k * tall * 0.27, w + 0.4), Vector3(0.6, 0.5, 0.9), BRASS * 0.9)
	var room := w * 2 - 3.4
	var one := room / across
	var tint_: Color = [GREEN, AMBER, GREEN, BLUE][_rng.randi() % 4]
	for r in rows:
		for i in across:
			var t := (tall - 1.0) / rows
			var mid := Vector3(-room * 0.5 + one * (i + 0.5), 0.5 + t * (r + 0.5), w + 0.25)
			var out := 1.1 if _rng.randf() < 0.07 else 0.0      # one is half pulled out
			_box_(mid + Vector3(0, 0, out * 0.5), Vector3(one - 0.45, t - 0.45, 0.7 + out), c * _rng.randf_range(1.25, 1.75))
			_box_(mid + Vector3(one * 0.5 - 0.75, 0, 0.45 + out), Vector3(0.45, t * 0.55, 0.4), DARK * 1.4)
			_box_(mid + Vector3(-one * 0.5 + 0.85, t * 0.5 - 0.85, 0.42 + out), Vector3(0.62, 0.62, 0.3), tint_ if _rng.randf() > 0.08 else RED, LIGHT, 1.0)


func _switch(w: float, tall: float) -> void:
	var c := IRON.lerp(BLUE * 0.25, 0.25) * _rng.randf_range(0.9, 1.2)
	_box_(Vector3(0, tall * 0.5, 0), Vector3(w * 2 - 0.6, tall - 0.3, w * 2 - 1), c)
	_box_(Vector3(0, tall * 0.5, w - 0.3), Vector3(w * 2, tall - 0.4, 0.6), c * 1.25)
	var n := int(w * 0.72)
	for i in n:
		var x := -w + 2.4 + i * (w * 2 - 4.8) / (n - 1)
		_box_(Vector3(x, tall * 0.5 - 0.35, w + 0.12), Vector3(1.35, 1.1, 0.4), DARK)
		_box_(Vector3(x - 0.3, tall * 0.5 + 0.62, w + 0.10), Vector3(0.45, 0.45, 0.3), GREEN if i % 3 != 0 else AMBER, LIGHT, 1.0)
		if _rng.randf() < 0.28:                # something is plugged in, and hangs
			var col: Color = [Color(0.10, 0.20, 0.42), Color(0.45, 0.36, 0.08), Color(0.42, 0.07, 0.05)][_rng.randi() % 3]
			_box_(Vector3(x, tall * 0.5 - 0.35, w + 0.75), Vector3(0.8, 0.7, 1.0), col)
			_box_(Vector3(x, tall * 0.5 - 1.2, w + 1.05), Vector3(0.5, 1.6, 0.5), col)
	for s in [-1, 1]:
		_box_(Vector3(s * (w - 0.2), tall * 0.5, 0), Vector3(0.5, tall * 0.4, w * 1.5), c * 0.6)


func _sink(w: float, tall: float) -> void:
	var c := (ALU if _rng.randf() < 0.6 else COPPER * 0.9) * _rng.randf_range(0.85, 1.1)
	_box_(Vector3(0, 0.6, 0), Vector3(w * 2 - 1, 1.2, w * 2 - 1), c * 0.9)
	_box_(Vector3(0, tall - 0.35, 0), Vector3(w * 2 - 1.6, 0.7, w * 2 - 1.6), c * 1.05)
	var n := int(w * 1.05)
	for i in n:
		_box_(Vector3(-w + 1.1 + i * (w * 2 - 2.2) / (n - 1), tall * 0.5 + 0.2, 0), Vector3(0.62, tall - 1.5, w * 2 - 1.8), c * (1.0 if i % 2 == 0 else 0.82))
	for z in [-0.45, 0.15, 0.62]:              # pipes through all of it
		_box_(Vector3(0, tall * 0.5 + 0.3, z * w), Vector3(w * 2 + 0.8, 0.9, 0.9), COPPER * 1.15)


func _board(w: float, tall: float) -> void:
	_box_(Vector3(0, 0.45, 0), Vector3(w * 2 + 1.6, 0.7, w * 2 + 1.6), PCB)
	_box_(Vector3(0, 0.45, w + 0.85), Vector3(w * 1.5, 0.5, 0.35), BRASS * 1.5)      # its gold edge
	for x in [-0.84, 0.0, 0.84]:
		for z in [-0.84, 0.0, 0.84]:
			_box_(Vector3(x * w, 0.8 + (tall - 0.8) * 0.5, z * w), Vector3(1.8, tall - 0.8, 1.8), BRASS)
	for i in 11:
		var tall_ := _rng.randf_range(0.5, tall - 1.1)
		var at := Vector3(_rng.randf_range(-0.72, 0.72) * w, 0.8 + tall_ * 0.5, (1.0 if i % 2 == 0 else -1.0) * _rng.randf_range(0.55, 0.92) * w)
		_box_(at, Vector3(_rng.randf_range(1.2, 3.6), tall_, _rng.randf_range(1.2, 2.2)), [DARK * 1.2, ALU * 0.9, Color(0.10, 0.16, 0.34), COPPER * 0.8][i % 4])
	for i in 5:
		_box_(Vector3(-w * 0.7 + i * w * 0.33, 1.05, w + 0.2), Vector3(0.5, 0.5, 0.5), [GREEN, AMBER, RED][i % 3], LIGHT, float(i % 2))


func _power(w: float, tall: float) -> void:
	for i in int(tall):                        # a transformer's iron, sheet on sheet
		_box_(Vector3(0, i + 0.5, 0), Vector3(w * 1.18 + (0.3 if i % 2 == 0 else 0.0), 0.96, w * 2 - 1.4), IRON * (1.25 if i % 2 == 0 else 0.85))
	for y in [0.5, tall - 0.5]:
		_box_(Vector3(0, y, 0), Vector3(w * 2 - 0.6, 1.0, w * 2 - 0.6), IRON * 1.1)
	for s in [-1, 1]:                          # and its copper
		for i in int(tall - 2.0):
			_box_(Vector3(s * w * 0.76, i + 1.5, 0), Vector3(w * 0.42, 0.8, w * 1.45), COPPER * (1.1 if i % 2 == 0 else 0.86))
	for i in 4:
		_box_(Vector3(-w * 0.45 + i * w * 0.3, tall * 0.62, w - 0.3), Vector3(1.1, 1.1, 1.0), BRASS * 1.3)
	_box_(Vector3(0, tall * 0.30, w - 0.45), Vector3(w * 0.8, 1.3, 0.5), BRASS * 0.8)      # its plate
	_box_(Vector3(w * 0.5, tall * 0.30, w - 0.15), Vector3(0.8, 0.8, 0.5), RED, LIGHT, 0.0)


func _receiver(w: float, tall: float) -> void:
	_box_(Vector3(0, tall * 0.5, 0), Vector3(w * 2 - 2, tall - 0.3, w * 2 - 1.2), IRON * 0.9)
	for s in [-1, 1]:
		_box_(Vector3(s * (w - 0.6), tall * 0.5, 0.1), Vector3(1.2, tall - 0.1, w * 2 - 0.4), WOOD * 1.25)
	_box_(Vector3(0, tall * 0.5, w - 0.4), Vector3(w * 2 - 2.4, tall - 0.7, 0.6), ALU * 0.95)
	_box_(Vector3(-w * 0.24, tall * 0.66, w - 0.02), Vector3(w * 0.95, tall * 0.30, 0.3), [Color(0.25, 0.95, 0.75), Color(1.0, 0.55, 0.14)][_rng.randi() % 2], SHOW)
	for q: Array in [[0.52, 0.60, 2.5], [0.78, 0.60, 1.7]]:      # its knobs, and the mark on each
		_box_(Vector3(w * float(q[0]), tall * float(q[1]), w + 0.45), Vector3(q[2], q[2], 1.2), ALU * 1.25)
		_box_(Vector3(w * float(q[0]), tall * float(q[1]) + float(q[2]) * 0.28, w + 1.1), Vector3(0.35, float(q[2]) * 0.4, 0.25), DARK)
	for i in 9:
		_box_(Vector3(-w * 0.70 + i * w * 0.14, tall * 0.24, w + 0.1), Vector3(w * 0.10, 0.8, 0.6), ALU * (1.4 if i % 3 != 1 else 0.8))
	_box_(Vector3(w * 0.72, tall * 0.24, w + 0.05), Vector3(0.7, 0.7, 0.4), RED, LIGHT, 0.0)
	for i in 8:
		_box_(Vector3(0, tall - 0.1, -w * 0.8 + i * w * 0.2), Vector3(w * 1.3, 0.3, 0.6), DARK * 1.3)


func _cable(half: float, foot: float, from: float, i: int) -> void:
	var c: Color = [Color(0.38, 0.06, 0.045), Color(0.055, 0.055, 0.060), Color(0.42, 0.30, 0.06), Color(0.06, 0.14, 0.34)][_rng.randi() % 4]
	var s := 1.0 if (i % 2 == 0) == (_rng.randf() < 0.6) else -1.0
	var z := _rng.randf_range(-0.5, 0.8) * half
	var x := s * (half + 0.9)
	var y := foot + from
	_box_(Vector3(x - s * 0.9, y, z), Vector3(2.4, 0.8, 0.8), c)
	while y > foot + 1.0:                      # it does not hang straight
		var long_ := minf(_rng.randf_range(2.4, 5.0), y - foot - 0.6)
		_box_(Vector3(x, y - long_ * 0.5 + 0.3, z), Vector3(0.8, long_ + 0.6, 0.8), c)
		y -= long_
		var to := _rng.randf_range(-1.2, 1.2)
		if y > foot + 1.4:
			_box_(Vector3(x, y, z + to * 0.5), Vector3(0.8, 0.8, absf(to) + 0.8), c)
			z += to
	_box_(Vector3(x + s * 1.6, foot + 0.9, z), Vector3(3.6, 0.8, 0.8), c)


func body(mat: ShaderMaterial) -> MultiMeshInstance3D:
	if _skin == null:
		_skin = Shader.new()
		_skin.code = SKIN
		_box = _make_box()
	mat.shader = _skin
	mat.set_shader_parameter("cell", V)
	mat.set_shader_parameter("tall", high * V)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = _box
	mm.instance_count = count
	mm.buffer = _rows
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = mat
	mi.custom_aabb = AABB(Vector3(-0.30, -high * V - 0.03, -0.30), Vector3(0.60, high * V + 0.06, 0.60))
	_rows = PackedFloat32Array()
	return mi


## all six sides, each with its own 0..1
static func _make_box() -> ArrayMesh:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var uv := PackedVector2Array()
	var idx := PackedInt32Array()
	for axis in 3:
		for s in [-1.0, 1.0]:
			var out := Vector3.ZERO
			out[axis] = s
			var a := Vector3(0, 0, 1) if axis == 0 else Vector3(1, 0, 0)
			var b := Vector3(0, 0, 1) if axis == 1 else Vector3(0, 1, 0)
			var o := v.size()
			for q: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
				v.append(out * 0.5 + a * (q.x - 0.5) + b * (q.y - 0.5))
				n.append(out)
				uv.append(q)
			if a.cross(b).dot(out) < 0.0:
				idx.append_array([o, o + 1, o + 2, o, o + 2, o + 3])
			else:
				idx.append_array([o, o + 2, o + 1, o, o + 3, o + 2])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = n
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m
