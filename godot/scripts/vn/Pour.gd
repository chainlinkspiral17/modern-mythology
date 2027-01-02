extends Node3D
## Pour — something poured out of one thing into another (draft 1, 2027-01-01). Andy: "Elicia watering the window sill, not the plant."
## A stream leaves the mouth it is given, falls as water falls and lands where it is told to, whatever the hand does meanwhile: how fast
## it leaves follows from how far it has to go. Where it lands it darkens what it lands in, a little further each second, and a few
## drops jump. It stops at the mouth first and the last of it still comes down.
##
##   var p := preload("res://scripts/vn/Pour.gd").new()
##   p.mouth = spout                     # a Node3D at the lip
##   p.into = Vector3(3.40, 1.12, -0.215)    # where in the room it goes
##   p.rim = 0.05                        # how wide that is: nothing of it goes further
##   add_child(p)

var mouth: Node3D
var into := Vector3.ZERO
var rim := 0.05
var thick := 0.0042                      ## metres, at the lip
var tone := Color(0.93, 0.95, 0.98)
var body := 0.20                         ## how much of it one sees when nothing shines in it
var soaks := true                        ## it goes in, and leaves a dark spot (soil); otherwise it lies on top
var on := true
var ring := 0.0                          ## the lip is a ring this wide round `mouth` (a bottle's neck): it runs over whichever side hangs lowest
var glass: Node3D                        ## a glass it goes into, which fills: `into` is then its middle, and the level climbs from and to these, metres from that middle
var levels := Vector2(-0.040, 0.004)
var secs := 2.0
var _full := 0.0
var _t := 0.0
var _off := -1.0
var _wet := 0.0
var _mesh := ImmediateMesh.new()
var _shown: MeshInstance3D
var _spot: MeshInstance3D
var _drops: MultiMeshInstance3D
var _seed: Array[Vector4] = []
const RINGS := 18
const ROUND := 8
const G := 9.8

const STREAM := "
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 tone = vec3(1.0);
uniform float body = 0.2;
uniform float clock = 0.0;
varying vec3 n;
varying vec3 w;
void vertex() { n = NORMAL; w = VERTEX; }
void fragment() {
	vec3 v = normalize(INV_VIEW_MATRIX[3].xyz - w);
	float side = 1.0 - abs(dot(normalize(n), v));
	float run = sin(UV.y * 70.0 - clock * 34.0 + sin(UV.y * 23.0 - clock * 11.0) * 1.7);
	float streak = smoothstep(0.55, 0.95, 1.0 - abs(UV.x - 0.30 - 0.05 * run) * 5.0);
	float rim_ = smoothstep(0.55, 1.0, side);
	ALBEDO = tone * (0.42 + 1.0 * streak + 0.55 * rim_);
	ALPHA = clamp(body + 0.62 * streak + 0.45 * rim_ + 0.06 * run, 0.0, 0.92);
}
"
const SPOT := "
shader_type spatial;
render_mode unshaded, blend_mul, cull_disabled, shadows_disabled, depth_draw_never;
uniform float wet = 0.0;
uniform vec3 stain = vec3(0.34, 0.30, 0.27);
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y); }
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p) + 0.22 * (n2(p * 5.0) - 0.5) + 0.10 * (n2(p * 17.0) - 0.5);
	float in_ = smoothstep(wet, wet - 0.22, r) * step(length(p), 0.98);
	ALBEDO = mix(vec3(1.0), stain, in_);
}
"


func _ready() -> void:
	top_level = true
	global_transform = Transform3D.IDENTITY
	_shown = MeshInstance3D.new()
	_shown.mesh = _mesh
	_shown.material_override = _stuff(STREAM, 6)
	(_shown.material_override as ShaderMaterial).set_shader_parameter("tone", Vector3(tone.r, tone.g, tone.b))
	(_shown.material_override as ShaderMaterial).set_shader_parameter("body", body)
	add_child(_shown)
	if soaks:
		_spot = MeshInstance3D.new()
		var q := PlaneMesh.new()
		q.size = Vector2(rim, rim) * 2.0
		_spot.mesh = q
		_spot.material_override = _stuff(SPOT, 1)
		_spot.position = into + Vector3(0, 0.003, 0)
		add_child(_spot)
	_drops = MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	var s := SphereMesh.new()
	s.radius = 0.0011
	s.height = 0.0026
	s.radial_segments = 8
	s.rings = 4
	mm.mesh = s
	mm.instance_count = 16
	_drops.multimesh = mm
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(tone.r * 0.8, tone.g * 0.8, tone.b * 0.8, 0.7)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.render_priority = 6
	_drops.material_override = m
	add_child(_drops)
	var r := RandomNumberGenerator.new()
	r.seed = 7
	for i in mm.instance_count:
		_seed.append(Vector4(r.randf(), r.randf() * TAU, r.randf_range(0.10, 0.34), r.randf_range(0.25, 0.60)))


func _stuff(code: String, first: int) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = code
	m.render_priority = first
	return m


func stop() -> void:
	if on:
		on = false
		_off = _t


func _process(delta: float) -> void:
	tick(delta)


func tick(delta: float) -> void:
	_t += minf(delta, 0.1)
	_mesh.clear_surfaces()
	if mouth == null or not mouth.is_inside_tree():
		return
	var from := mouth.global_position
	if ring > 0.0:
		var axis := mouth.global_basis.y.normalized()
		var low := Vector3.DOWN - axis * Vector3.DOWN.dot(axis)
		if low.length() > 0.02:
			from += low.normalized() * ring
	if glass != null and is_instance_valid(glass) and glass.is_inside_tree():
		into = glass.global_position + Vector3(0, lerpf(levels.x, levels.y, _full), 0)
	var down := from.y - into.y
	var flat := Vector3(into.x - from.x, 0, into.z - from.z)
	var fine := down > 0.015 and is_visible_in_tree()
	var vy := 0.18                                            # it tips over the lip, and falls
	var far := (-vy + sqrt(vy * vy + 2.0 * G * maxf(down, 0.0))) / G
	if fine and flat.length() / maxf(far, 0.02) > 1.5:         # nobody pours that far: then the hand is wrong, and no water is better than water in the air
		fine = false
	if OS.has_environment("POUR_SAY") and int(_t * 15.0) % 15 == 0:
		print("[pour] lip %s, %.3f above, %.3f off, flat %s %s" % [from, down, flat.length(), mouth.global_basis.x.normalized(), "runs" if fine else "holds back"])
	(_shown.material_override as ShaderMaterial).set_shader_parameter("clock", _t)
	var head := minf(_t / maxf(far, 0.02), 1.0)
	var tail := 0.0 if on else minf((_t - _off) / maxf(far, 0.02), 1.0)
	var lands := fine and head >= 1.0 and tail < 1.0
	if fine and tail < head:
		_draw(from, flat / far, vy, far, tail, head)
	if lands and glass != null and is_instance_valid(glass):
		_full = minf(_full + minf(delta, 0.1) / maxf(secs, 0.05), 1.0)
		for c: Node in glass.get_children():
			if c is MeshInstance3D and (c as MeshInstance3D).material_override is ShaderMaterial:
				((c as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("level", lerpf(levels.x, levels.y, _full))
	if lands:
		_wet = minf(_wet + delta * 0.16 * (1.25 - _wet), 1.15)
	if _spot != null:
		(_spot.material_override as ShaderMaterial).set_shader_parameter("wet", _wet)
		_spot.visible = _wet > 0.01
	for i in _seed.size():
		var k := _seed[i]
		var age := fposmod(_t * 3.4 + k.x, 1.0) * 0.16
		var go := Vector3(cos(k.y + floorf(_t * 3.4 + k.x) * 2.4), 0, sin(k.y + floorf(_t * 3.4 + k.x) * 2.4)) * k.z
		var p := into + go * age + Vector3(0, k.w * age - 0.5 * G * age * age + 0.002, 0)
		var show := lands and p.y > into.y and Vector2(p.x - into.x, p.z - into.z).length() < rim
		_drops.multimesh.set_instance_transform(i, Transform3D(Basis() if show else Basis().scaled(Vector3.ONE * 0.0001), p))


func _draw(from: Vector3, push: Vector3, vy: float, far: float, a: float, b: float) -> void:
	_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	var was: Array[Vector3] = []
	var was_n: Array[Vector3] = []
	var was_y := 0.0
	for i in RINGS + 1:
		var k := lerpf(a, b, float(i) / RINGS)
		var t := k * far
		var at := from + push * t - Vector3(0, vy * t + 0.5 * G * t * t, 0)
		var way := (push - Vector3(0, vy + G * t, 0)).normalized()
		var speed := (push - Vector3(0, vy + G * t, 0)).length()
		var u := way.cross(Vector3.RIGHT if absf(way.x) < 0.8 else Vector3.UP).normalized()
		var w := way.cross(u)
		# the same water each second, so it thins as it falls; it necks and swells a little on the way
		var r := thick * sqrt(maxf(push.length() + vy, 0.25) / maxf(speed, 0.25)) * (1.0 + 0.10 * sin(t * 90.0 - _t * 30.0) * k)
		at += (u * sin(t * 41.0 - _t * 13.0) + w * sin(t * 33.0 - _t * 17.0)) * 0.0008 * k
		var now: Array[Vector3] = []
		var now_n: Array[Vector3] = []
		for j in ROUND + 1:
			var q := TAU * j / ROUND
			var n := u * cos(q) + w * sin(q)
			now.append(at + n * r)
			now_n.append(n)
		if i > 0:
			for j in ROUND:
				for c: Array in [[was, was_n, j, was_y], [now, now_n, j, t], [now, now_n, j + 1, t], [was, was_n, j, was_y], [now, now_n, j + 1, t], [was, was_n, j + 1, was_y]]:
					_mesh.surface_set_normal(c[1][c[2]])
					_mesh.surface_set_uv(Vector2(float(c[2]) / ROUND, c[3]))
					_mesh.surface_add_vertex(c[0][c[2]])
		was = now
		was_n = now_n
		was_y = t
	_mesh.surface_end()
