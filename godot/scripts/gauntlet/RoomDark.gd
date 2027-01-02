extends Node3D
## RoomDark — the diner with the power out (draft 1, 2027-01-01). The paint has its lamps in it, so the dark is laid over the whole picture:
## for every point that is seen it asks how much of the lights that are still there reaches it, and takes the rest away. The room stays the
## painted 3D room; nothing is a picture of a dark one.
##
##   open(stage)                      over that stage's camera; nothing shows until `much` is above 0
##   much                             0 the room as painted .. 1 the power out
##   light(id, at, reach, colour)     a flame, a flashlight, a phone; light(id) takes it away. The one called "hand" goes where the eye goes

const DARK := """
shader_type spatial;
render_mode unshaded, blend_mul, depth_draw_never, depth_test_disabled, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform float much = 0.0;
uniform vec3 base = vec3(0.070, 0.086, 0.126);       // what is left when nothing is lit
uniform vec4 at[10];                                 // a light: where (in the world), how far it reaches
uniform vec4 tone[10];                               // its colour, and how hard its edge is: 0 a flame, 1 a flashlight
uniform vec4 aim[10];                                // a flashlight: which way, and the cosine of its half angle
uniform int many = 0;
uniform vec4 glow[80];                                // the painted lamps: where, and how far they are bright; out with the power
uniform int glows = 0;
uniform vec4 pane[6];                                // the windows: z from and to, low and high; what comes in off the river
uniform int panes = 0;
uniform float night = 0.34;
uniform float flash = 0.0;                           // headlights, lightning: through the windows, all at once
uniform vec3 flash_at = vec3(8.0, 1.2, -3.0);
uniform vec3 flash_tone = vec3(1.0, 0.95, 0.82);

void vertex() { POSITION = vec4(VERTEX.xy * 2.0, 0.0, 1.0); }

vec3 spot(vec2 uv, mat4 ip, mat4 iv) {
	float d = textureLod(depth_tex, uv, 0.0).r;
	vec4 v = ip * vec4(vec3(uv, d) * 2.0 - 1.0, 1.0);
	return (iv * vec4(v.xyz / v.w, 1.0)).xyz;
}

void fragment() {
	vec2 px = 1.0 / VIEWPORT_SIZE;
	mat4 ip = INV_PROJECTION_MATRIX;
	mat4 iv = INV_VIEW_MATRIX;
	vec3 p = spot(SCREEN_UV, ip, iv);
	vec3 dx = spot(SCREEN_UV + vec2(px.x, 0.0), ip, iv) - p;
	vec3 dx2 = p - spot(SCREEN_UV - vec2(px.x, 0.0), ip, iv);
	vec3 dy = spot(SCREEN_UV + vec2(0.0, px.y), ip, iv) - p;
	vec3 dy2 = p - spot(SCREEN_UV - vec2(0.0, px.y), ip, iv);
	dx = dot(dx, dx) < dot(dx2, dx2) ? dx : dx2;      // at an edge: the side that belongs to the same thing
	dy = dot(dy, dy) < dot(dy2, dy2) ? dy : dy2;
	vec3 n = normalize(cross(dx, dy));
	vec3 eye = INV_VIEW_MATRIX[3].xyz;
	n = dot(n, eye - p) < 0.0 ? -n : n;
	vec3 l = base;
	for (int i = 0; i < many; i++) {
		vec3 to = at[i].xyz - p;
		float far = length(to);
		to /= max(far, 0.001);
		float k = clamp(1.0 - pow(far / at[i].w, 2.0), 0.0, 1.0);
		k = k * k * mix(1.45, 0.62, tone[i].w) / (0.35 + far * far * mix(0.42, 0.022, tone[i].w));
		k *= 0.30 + 0.70 * clamp(dot(n, to) * 0.85 + 0.25, 0.0, 1.0);
		if (aim[i].w > 0.0) {
			float c = dot(-to, aim[i].xyz);
			k *= smoothstep(aim[i].w - 0.10, aim[i].w + 0.06, c) * 0.93 + 0.07;
		}
		l += tone[i].rgb * min(k, 1.25);
	}
	for (int i = 0; i < panes; i++) {                 // a little blue on what faces the river
		vec3 c = vec3(-8.97, clamp(p.y, pane[i].z, pane[i].w), clamp(p.z, pane[i].x, pane[i].y));
		vec3 to = c - p;
		float far = length(to);
		l += vec3(0.52, 0.66, 1.0) * night * clamp(dot(n, to / max(far, 0.01)) * 0.8 + 0.25, 0.0, 1.0) / (0.35 + 0.5 * far * far);
	}
	if (p.x < -8.90) l = max(l, vec3(0.20, 0.25, 0.36));   // the river itself keeps the light the sky gives it
	if (flash > 0.0) {
		vec3 to = flash_at - p;
		float far = length(to);
		l += flash_tone * flash * clamp(dot(n, to / far) * 0.9 + 0.12, 0.0, 1.0) * clamp(1.6 - far * 0.085, 0.0, 1.2);
	}
	float lamp = 1.0;
	for (int i = 0; i < glows; i++) {
		float k = distance(p, glow[i].xyz) / glow[i].w;
		lamp = min(lamp, mix(0.16, 1.0, smoothstep(0.55, 1.15, k)));
	}
	ALBEDO = mix(vec3(1.0), min(l * lamp, vec3(1.0)), much);
}
"""
const FLAME := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float clock = 0.0;
uniform float much = 1.0;
void vertex() { MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4(normalize(cross(vec3(0.0, 1.0, 0.0), INV_VIEW_MATRIX[2].xyz)), 0.0), vec4(0.0, 1.0, 0.0, 0.0), vec4(INV_VIEW_MATRIX[2].xyz, 0.0), MODEL_MATRIX[3]); }
void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	p.x += sin(clock * 5.1 + p.y * 4.0) * 0.05 * p.y + sin(clock * 11.0) * 0.02 * p.y;
	float w = 0.34 * sqrt(clamp(p.y * 5.0, 0.0, 1.0)) * pow(clamp(1.0 - p.y, 0.0, 1.0), 0.75);
	float a = smoothstep(1.0, 0.25, abs(p.x) / max(w, 0.001)) * step(0.0, p.y);
	vec3 c = mix(vec3(0.20, 0.30, 0.85), vec3(1.0, 0.74, 0.30), smoothstep(0.02, 0.22, p.y));
	c = mix(c, vec3(1.0, 0.94, 0.74), smoothstep(0.9, 0.0, abs(p.x) / max(w, 0.001)) * smoothstep(0.10, 0.3, p.y));
	ALBEDO = c * a * 1.2 * much;
}
"""
const HALO := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float much = 0.0;
uniform vec3 tone = vec3(1.0, 0.72, 0.36);
void vertex() { MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]); }
void fragment() { float d = length(UV * 2.0 - 1.0); ALBEDO = tone * (exp(-d * d * 30.0) * 0.5 + pow(max(0.0, 1.0 - d), 3.0) * 0.16) * much; }
"""
const MOST := 10

var much := 0.0
var flash := 0.0
var lights := {}                         ## id -> {at, reach, colour, hard, aim, wide, breathes}
var _m := ShaderMaterial.new()
var _t := 0.0
var _flames := {}
var _inner := Shader.new()
var _inners: Array = []
var _was := 0.0


func open(stage: Node3D, room: Dictionary) -> void:
	_inner.code = "shader_type spatial; render_mode unshaded, shadows_disabled, fog_disabled; uniform float inset = 0.004; void vertex() { VERTEX -= NORMAL * inset; } void fragment() { ALBEDO = vec3(0.01); }"
	_m.shader = Shader.new()
	_m.shader.code = DARK
	_m.render_priority = 90                                 # over everything the room has, under the dip of the lights
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	var mi := MeshInstance3D.new()
	mi.mesh = q
	mi.material_override = _m
	mi.extra_cull_margin = 16000.0
	(stage.get("camera") as Camera3D).add_child(mi)
	mi.position.z = -1.0
	var w: Array[Vector4] = []
	for b: Array in room.get("panes", []):
		w.append(Vector4(b[0], b[1], b[2], b[3]))
	_m.set_shader_parameter("panes", mini(w.size(), 6))
	while w.size() < 6:
		w.append(Vector4.ZERO)
	_m.set_shader_parameter("pane", w.slice(0, 6))
	var g: Array[Vector4] = []
	for b: Array in (room.get("play", {}) as Dictionary).get("glows", []):
		g.append(Vector4(b[0], b[1], b[2], b[3]))
	_m.set_shader_parameter("glows", mini(g.size(), 80))
	while g.size() < 80:
		g.append(Vector4.ZERO)
	_m.set_shader_parameter("glow", g.slice(0, 80))
	_process(0.0)


func light(id: String, at: Variant = null, reach := 3.0, colour := Color(1.0, 0.72, 0.40), more := {}) -> void:
	if at == null:
		lights.erase(id)
		return
	var l := {"at": at, "reach": reach, "colour": colour, "seed": float(id.hash() % 97)}
	l.merge(more, true)
	lights[id] = l


## people and plates are drawn after the paint, and the depth this reads is from before it: without this the dark would take a person for the
## wall behind them. So each gets a plain body a hair's breadth inside its own, which is drawn first and never seen
func solid(n: Node3D, inset := 0.004) -> void:
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null or mi.mesh is QuadMesh or mi.mesh is PlaneMesh or mi.has_meta("inner") or not mi.visible:
			continue
		mi.set_meta("inner", true)
		var c := MeshInstance3D.new()
		c.set_meta("inner", true)
		c.mesh = mi.mesh
		c.skin = mi.skin
		var m := ShaderMaterial.new()
		m.shader = _inner
		m.set_shader_parameter("inset", inset)
		c.material_override = m
		c.layers = mi.layers
		c.visible = much > 0.0
		c.extra_cull_margin = mi.extra_cull_margin
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if mi.skin != null:
			mi.get_parent().add_child(c)
			c.transform = mi.transform
			c.skeleton = mi.skeleton
		else:
			mi.add_child(c)
		_inners.append(c)


## how far the night is over, for whoever sat it out
func dawn(k: float) -> void:
	_m.set_shader_parameter("base", Vector3(0.070, 0.086, 0.126).lerp(Vector3(0.36, 0.40, 0.47), k))


func all_out() -> void:
	lights = {}


## a flame that can be seen: on a candle that stands somewhere
func flame(id: String, at: Variant) -> void:
	if at == null:
		if _flames.has(id):
			(_flames[id] as Node3D).queue_free()
			_flames.erase(id)
		return
	if _flames.has(id):
		(_flames[id] as Node3D).position = at
		return
	var n := Node3D.new()
	add_child(n)
	n.position = at
	for s: Array in [[FLAME, Vector2(0.040, 0.060), Vector3(0, 0.029, 0), 95], [HALO, Vector2(0.55, 0.55), Vector3(0, 0.02, 0), 94]]:
		var mi := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = s[1]
		mi.mesh = q
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = s[0]
		m.render_priority = s[3]
		mi.material_override = m
		mi.position = s[2]
		mi.extra_cull_margin = 1.0
		n.add_child(mi)
	_flames[id] = n


func _process(delta: float) -> void:
	_t += delta
	_m.set_shader_parameter("much", much)
	if (much > 0.0) != (_was > 0.0):
		_inners = _inners.filter(func(c: Variant) -> bool: return is_instance_valid(c))
		for c: MeshInstance3D in _inners:
			c.visible = much > 0.0
	_was = much
	if much <= 0.0:
		return
	var eye: Vector3 = get_viewport().get_camera_3d().global_position if get_viewport() != null and get_viewport().get_camera_3d() != null else Vector3.ZERO
	var ids := lights.keys()
	if ids.size() > MOST:                                    # the nearest
		ids.sort_custom(func(a: String, b: String) -> bool: return eye.distance_squared_to(lights[a]["at"]) < eye.distance_squared_to(lights[b]["at"]))
		ids = ids.slice(0, MOST)
	var at: Array[Vector4] = []
	var tone: Array[Vector4] = []
	var aim: Array[Vector4] = []
	for id: String in ids:
		var l: Dictionary = lights[id]
		var s := float(l["seed"])
		var b := float(l.get("breathes", 0.10))
		var k := 1.0 + b * (0.6 * sin(_t * 7.3 + s) * sin(_t * 2.1 + s * 1.7) + 0.4 * sin(_t * 13.7 + s * 0.3))
		var p: Vector3 = l["at"]
		p += Vector3(sin(_t * 5.0 + s), sin(_t * 6.1 + s * 2.0), cos(_t * 4.3 + s)) * 0.012 * b * 10.0
		var c: Color = l["colour"]
		var e := float(l.get("energy", 1.0)) * k
		at.append(Vector4(p.x, p.y, p.z, float(l["reach"])))
		tone.append(Vector4(c.r * e, c.g * e, c.b * e, float(l.get("hard", 0.0))))
		var a: Vector3 = l.get("aim", Vector3.ZERO)
		aim.append(Vector4(a.x, a.y, a.z, cos(deg_to_rad(float(l.get("wide", 24.0)))) if a != Vector3.ZERO else 0.0))
	_m.set_shader_parameter("many", at.size())
	while at.size() < MOST:
		at.append(Vector4.ZERO)
		tone.append(Vector4.ZERO)
		aim.append(Vector4.ZERO)
	_m.set_shader_parameter("at", at)
	_m.set_shader_parameter("tone", tone)
	_m.set_shader_parameter("aim", aim)
	_m.set_shader_parameter("flash", flash)
	for id: String in _flames:
		for mi: Node in (_flames[id] as Node3D).get_children():
			((mi as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("clock", _t + float(id.hash() % 31))
			((mi as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("much", much)
