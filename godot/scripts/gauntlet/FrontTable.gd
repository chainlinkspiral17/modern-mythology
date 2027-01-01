extends Node3D
## FrontTable — the twenty-two cards laid out on a real table in the room: the gauntlet's front page (draft 1, 2027-01-01).
## Andy: the card games to come "will also use the same settings for the game, played on tables". So the front page is already sat at one.
##
##   lay(where, ids)        where: {"at": [x, y, z] the middle of the cards, "turn": degrees, "card": width in metres}
##   hold(id)               this one is picked: it comes up off the table
##   frame(...)             where an eye has to be for the cards to fill a part of the picture
##   hit(camera, k, point)  which card is under a point of the screen

const Deck := preload("res://scripts/gauntlet/Deck.gd")
const FACE := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
uniform sampler2D front : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float lit = 0.0;          // picked
uniform float open_ = 0.0;        // a night of its own can be played in the room
uniform float yours = 0.0;
uniform float clock = 0.0;
uniform vec3 lamp = vec3(1.0, 0.82, 0.60);
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 uv = UV;
	vec2 m = (0.5 - abs(uv - 0.5)) * vec2(1.0, 1.545);                     // from the edge, in card widths
	vec2 q = vec2(0.055) - m;
	if (q.x > 0.0 && q.y > 0.0 && length(q) > 0.055) discard;                  // round corners
	vec3 c = texture(front, uv).rgb;
	float edge = 1.0 - smoothstep(0.018, 0.026, min(m.x, m.y));
	float sheen = 0.5 + 0.5 * sin(w.x * 9.0 + w.z * 5.0 + 0.6);
	c = c * mix(0.86, 1.10, sheen) * mix(lamp, vec3(1.0), 0.55) + vec3(0.030, 0.021, 0.013) * (0.5 + sheen);      // the lamps of the room, on card
	c *= mix(0.80, 1.16, max(lit, yours * 0.75));
	vec3 gold = vec3(0.93, 0.70, 0.34);
	c = mix(c, gold * (0.34 + 0.46 * lit + open_ * (0.42 + 0.14 * sin(clock * 1.7))), edge * max(max(lit, open_), 0.35));
	ALBEDO = c;
}
"""
const SHADE := """
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled, fog_disabled;
uniform float high = 0.0;
void fragment() {
	vec2 m = (0.5 - abs(UV - 0.5)) * vec2(1.0, 1.44);
	float soft = mix(0.11, 0.24, high);
	ALBEDO = vec3(0.012, 0.007, 0.004);
	ALPHA = smoothstep(0.0, soft, m.x) * smoothstep(0.0, soft, m.y) * mix(0.74, 0.50, high);
}
"""
const TALL := 1.545                  # a card is 11 by 17

var ids: Array[String] = []
var wide := 0.085
var _cards := {}                     # id -> {n, turn (the part that flips), m, shade, sm, home, tilt, up, over}
var _held := ""
var _t := 0.0


## column and row of a card, in card steps from the middle: the Fool by himself, then three rows of seven
static func place(i: int) -> Vector2:
	if i == 0:
		return Vector2(-4.1, 0.0)
	return Vector2(float((i - 1) % 7) - 2.9, float((i - 1) / 7) - 1.0)


func step() -> Vector2:
	return Vector2(wide * 1.14, wide * TALL * 1.09)


func lay(where: Dictionary, order: Array[String]) -> void:
	ids = order
	wide = float(where.get("card", 0.085))
	var at: Array = where["at"]
	position = Vector3(at[0], at[1], at[2])
	rotation.y = deg_to_rad(float(where.get("turn", 0.0)))
	var rng := RandomNumberGenerator.new()
	rng.seed = 22
	for i in ids.size():
		var p := place(i) * step()
		var c := {"home": Vector3(p.x + rng.randf_range(-0.0012, 0.0012), 0.0012 + 0.00006 * i, p.y + rng.randf_range(-0.0012, 0.0012)), "tilt": deg_to_rad(rng.randf_range(-1.1, 1.1)), "up": 0.0, "over": 0.0, "over_to": 0.0}
		var sm := ShaderMaterial.new()
		sm.shader = _shader("shade", SHADE)
		sm.render_priority = 1
		var sh := _quad(Vector2(wide * 1.16, wide * 1.16 * 1.50), sm)
		add_child(sh)
		sh.position = Vector3(c["home"].x + 0.002, 0.0006, c["home"].z + 0.003)
		var n := Node3D.new()
		add_child(n)
		var mi := _quad(Vector2(wide, wide * TALL), _paint(ids[i]))
		n.add_child(mi)
		c["n"] = n
		c["mi"] = mi
		c["sh"] = sh
		c["sm"] = sm
		_cards[ids[i]] = c
	_process(0.0)


static var _made := {}
static func _shader(name: String, code: String) -> Shader:
	if not _made.has(name):
		var s := Shader.new()
		s.code = code
		_made[name] = s
	return _made[name]


func _quad(size: Vector2, m: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = size
	mi.mesh = q
	mi.material_override = m
	return mi


func _paint(id: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = _shader("face", FACE)
	var mine: bool = GauntletState.has_card(id)
	m.set_shader_parameter("front", Deck.face(id, mine))
	m.set_shader_parameter("yours", 1.0 if mine else 0.0)
	m.set_shader_parameter("open_", 1.0 if not Deck.nights(id).is_empty() else 0.0)
	return m


func hold(id: String) -> void:
	_held = id


## a card that was just won: it lies there as it was, and turns over
func turn_up(id: String) -> void:
	var c: Dictionary = _cards[id]
	var mi: MeshInstance3D = c["mi"]
	(mi.material_override as ShaderMaterial).set_shader_parameter("front", Deck.face(id, false))
	(mi.material_override as ShaderMaterial).set_shader_parameter("yours", 0.0)
	c["over"] = 0.0001


func _process(delta: float) -> void:
	_t += delta
	for id: String in _cards:
		var c: Dictionary = _cards[id]
		c["up"] = lerpf(c["up"], 1.0 if id == _held else 0.0, 1.0 - exp(-11.0 * delta))
		var up: float = c["up"]
		var n: Node3D = c["n"]
		var mi: MeshInstance3D = c["mi"]
		var m := mi.material_override as ShaderMaterial
		var flip := 0.0
		if float(c["over"]) > 0.0:
			var was: float = c["over"]
			c["over"] = was + delta
			var u := smoothstep(0.0, 1.0, clampf((float(c["over"]) - 0.7) / 0.9, 0.0, 1.0))
			if u >= 0.5 and smoothstep(0.0, 1.0, clampf((was - 0.7) / 0.9, 0.0, 1.0)) < 0.5:
				m.set_shader_parameter("front", Deck.face(id, true))
				m.set_shader_parameter("yours", 1.0)
				SFXBank.play("card_flip", 0.7)
			flip = PI * u if u < 0.5 else PI * (u - 1.0)
			up = maxf(up, sin(PI * u) * 1.9)
			if u >= 1.0:
				c["over"] = 0.0
		n.position = (c["home"] as Vector3) + Vector3(0, up * 0.020, -up * 0.004)
		n.rotation = Vector3(up * 0.10, float(c["tilt"]) * (1.0 - minf(up, 1.0)), flip)
		n.scale = Vector3.ONE * (1.0 + 0.06 * minf(up, 1.0))
		(c["sm"] as ShaderMaterial).set_shader_parameter("high", minf(up, 1.0))
		(c["sh"] as Node3D).position = Vector3(float(c["home"].x) + 0.002 + up * 0.006, 0.0006, float(c["home"].z) + 0.003 + up * 0.007)
		m.set_shader_parameter("lit", minf(up, 1.0))
		m.set_shader_parameter("clock", _t)


func corners(id: String) -> PackedVector3Array:
	var c: Dictionary = _cards[id]
	var t := (c["n"] as Node3D).global_transform
	var h := Vector2(wide, wide * TALL) * 0.5
	return PackedVector3Array([t * Vector3(-h.x, 0, -h.y), t * Vector3(h.x, 0, -h.y), t * Vector3(h.x, 0, h.y), t * Vector3(-h.x, 0, h.y)])


func hit(cam: Camera3D, k: float, at: Vector2) -> String:
	for id: String in _cards:
		var q := PackedVector2Array()
		for p: Vector3 in corners(id):
			q.append(cam.unproject_position(p) * k)
		if Geometry2D.is_point_in_polygon(at, q):
			return id
	return ""


## the eye from which the cards fill `box` (0 to 1 across and down the picture), looking down at `tip` degrees: [where, way, lens]
func frame(tip: float, lens: float, aspect: float, box: Rect2) -> Array:
	var s := step()
	var a := Vector2(-4.1 * s.x - wide * 0.5, -s.y - wide * TALL * 0.5)
	var b := Vector2(3.1 * s.x + wide * 0.5, s.y + wide * TALL * 0.5)
	var at := global_transform * Vector3((a.x + b.x) * 0.5, 1.0, b.y)
	var turn := Basis(Vector3.UP, rotation.y) * Basis(Vector3.RIGHT, deg_to_rad(tip))
	var tall := tan(deg_to_rad(lens) * 0.5)
	for i in 24:
		var lo := Vector2.INF
		var hi := -Vector2.INF
		for p: Vector2 in [a, b, Vector2(a.x, b.y), Vector2(b.x, a.y)]:
			var v := (global_transform * Vector3(p.x, 0, p.y) - at) * turn
			var o := Vector2(0.5 + v.x / (-v.z * tall * aspect) * 0.5, 0.5 - v.y / (-v.z * tall) * 0.5)
			lo = lo.min(o)
			hi = hi.max(o)
		var far := (global_transform * Vector3((a.x + b.x) * 0.5, 0, 0) - at).length()
		var big := maxf((hi.x - lo.x) / box.size.x, (hi.y - lo.y) / box.size.y)
		var off := (lo + hi) * 0.5 - box.get_center()
		at += turn * Vector3(off.x * 2.0 * tall * aspect * far, -off.y * 2.0 * tall * far, 0) * 0.8
		at += turn * Vector3(0, 0, 1) * far * (big - 1.0) * 0.8
	return [at, Vector3(deg_to_rad(tip), rotation.y, 0), lens]
