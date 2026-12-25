extends Node3D
## StageImp — one of Frasier's Demons, out of his phone (draft 1, 2026-12-24).
## Andy: "Imp missing in Ch1, should be visible talking to FT on the phone."
## Canon: "humorous electronic imps", "a digital familiar perched on his wrist";
## its portrait (assets/gallery/portrait_the_demon_*) signs itself
## daemon::imp_07: a round green phosphor head built of screen characters, a
## barcode of a crest, two pink slits, teeth. Here the characters are blocks of
## light that stand over the glass, on a thread of them that comes up from it.
##   {"prop": "imp", "on": "phone"}               it comes out
##   {"prop": "imp", "on": "phone", "to": "frasier"}     whom it faces when it speaks
##   {"prop": "imp", "go": true}                  back into the glass
## SplatStage.gd carries it and hands it the voice; the mouth goes by LipSync.

const V := 0.0084                          # one character
const SKIN := """
shader_type spatial;
render_mode unshaded, depth_draw_always, cull_back, shadows_disabled, fog_disabled;
uniform float mouth = 0.0;
uniform float wide = 0.0;                  // lips: 1 stretched, -1 round
uniform float blink = 0.0;
uniform float here = 1.0;                  // how much of it has arrived
uniform float torn = 0.0;
uniform float clock = 0.0;
uniform float cell = 0.0084;
varying vec3 tint;
varying float lit;
varying float line;
varying float hot;
float h(float n) { return fract(sin(n * 91.3458) * 47453.5453); }
void vertex() {
	float part = floor(INSTANCE_CUSTOM.x + 0.5);           // 0 head, 1 upper teeth, 2 jaw, 3 lower teeth, 4 eye, 5 crest, 6 thread, 7 the dark of the mouth
	float seed = INSTANCE_CUSTOM.y;
	float row = INSTANCE_CUSTOM.z;
	float come = smoothstep(seed * 0.75, seed * 0.75 + 0.25, here);
	vec3 p = VERTEX * mix(0.0, 1.0, come);
	vec3 go = vec3(0.0);
	if (part == 2.0 || part == 3.0) { go.y -= mouth * cell * 3.4; go.z -= mouth * cell * 0.7; }
	if (part == 7.0) { p.y *= 0.2 + mouth * 3.6; go.y -= mouth * cell * 1.7; p *= step(0.04, mouth); }
	if (part == 1.0 || part == 3.0) { p.x *= 1.0 - 0.35 * max(-wide, 0.0) * mouth; }
	if (part == 4.0) { p.y *= mix(1.0, 0.16, blink); }
	if (part == 6.0) { go.x += sin(clock * 2.1 + row * 0.8) * cell * 0.9; go.z += cos(clock * 1.7 + row * 0.7) * cell * 0.9; p *= 0.55 + 0.45 * sin(clock * 6.0 - row * 1.3 + seed * 6.0); }
	if (part == 5.0) { go.y += cell * 0.6 * sin(clock * 3.0 + row * 1.9) * step(0.5, h(row + 3.0)); }
	float beat = floor(clock * 11.0);
	float tear = step(1.0 - 0.10 * torn - 0.004, h(row * 3.1 + beat)) * (h(row + beat * 1.7) - 0.5);
	go.x += tear * cell * 9.0 * (0.3 + torn);
	go += (1.0 - come) * vec3((seed - 0.5) * 0.06, -0.10, 0.0);
	VERTEX = p + go;
	tint = COLOR.rgb;
	lit = 0.72 + 0.28 * dot(NORMAL, normalize(vec3(-0.45, 0.7, 0.55)));
	line = row;
	hot = part == 4.0 ? 1.0 : 0.0;
}
void fragment() {
	float scan = 0.90 + 0.10 * sin(line * 2.2 - clock * 9.0);
	float hum = 0.94 + 0.06 * sin(clock * 37.0) * sin(clock * 2.3);
	ALBEDO = tint * mix(lit * scan * hum, 1.25, hot);
	ALPHA = 1.0;
}
"""

var mouth := {}                            # what LipSync gives, 0..1 a shape
var speaks := false
var here := 0.0
var going := false
var _mat: ShaderMaterial
var _t := 0.0
var _open := 0.0
var _wide := 0.0
var _blink := 0.0
var _next := 1.5
var _yaw: Variant = null
var _tilt := 0.0
var _torn := 1.0
var _light: OmniLight3D
var _head: MultiMeshInstance3D
var _at: Variant = null


func _init() -> void:
	set_meta("alive", true)
	var cells: Array = []                    # [place in characters, part, colour]
	var bright := Color(0.70, 1.0, 0.78)
	var mid := Color(0.26, 0.78, 0.45)
	var dark := Color(0.035, 0.24, 0.13)
	var seen := {}
	for y in range(-6, 7):
		for x in range(-8, 9):
			for z in range(-6, 7):
				var e := Vector3(x / 7.6, y / 6.2, z / 5.6)
				var r := e.length()
				if r > 1.0 or r < 0.80:
					continue
				var f := _h(x * 13 + y * 57 + z * 101)
				var light := clampf(0.55 + 0.75 * e.normalized().dot(Vector3(-0.55, 0.62, 0.55).normalized()), 0.0, 1.0)
				if light < 0.42 and f > 0.35 + light * 1.4:      # it thins out where the light ends, as the portrait does
					continue
				light = clampf(light + (0.10 if (x + y * 3 + z) % 2 == 0 else -0.05), 0.0, 1.0)      # dither
				var c := dark.lerp(mid, light * 1.7) if light < 0.58 else mid.lerp(bright, (light - 0.58) * 2.3)
				var front := z > 1 and absf(x) <= 4
				if front and y == -2:                             # where the mouth is, the skin stops
					continue
				if z > 1 and y >= 0 and y <= 2 and absi(x) >= 1 and absi(x) <= 5:      # and where the eyes sit
					continue
				cells.append([Vector3(x, y, z), 2 if y < -2 else 0, c])
				seen[Vector3i(x, y, z)] = true
	for x in range(-4, 5):                    # teeth
		cells.append([Vector3(x, -1.75, 5.0 - absf(x) * 0.28), 1, Color(0.96, 1.0, 0.86)])
		if absi(x) % 2 == 0:
			cells.append([Vector3(x, -2.6, 5.0 - absf(x) * 0.28), 1, Color(0.90, 1.0, 0.80)])
		elif absi(x) < 4:
			cells.append([Vector3(x, -2.9, 4.7 - absf(x) * 0.28), 3, Color(0.80, 0.98, 0.72)])
	for x in range(-3, 4):
		cells.append([Vector3(x, -2.2, 3.2), 7, Color(0.015, 0.05, 0.03)])
	for side in [-1, 1]:                      # hollows, and in them two slits that rise outward: one a little wider than the other
		for k in 5:
			for y in 3:
				cells.append([Vector3(side * (1.0 + k), y, 2.6 - 0.22 * k), 8, Color(0.02, 0.07, 0.045)])
		for k in 4:
			var hot := Color(1.0, 0.86, 0.90) if k == 1 or k == 2 else Color(1.0, 0.22, 0.46)
			cells.append([Vector3(side * (1.5 + k), 0.55 + 0.32 * k, 4.6 - 0.32 * k), 4, hot])
			if side == 1 or k in [1, 2]:
				cells.append([Vector3(side * (1.5 + k), 1.45 + 0.32 * k, 4.4 - 0.32 * k), 4, hot.lerp(Color(1.0, 0.22, 0.46), 0.5)])
	for x in range(-6, 8):                    # the crest: a barcode, with two amber lamps in it
		if x == 0 or x == -1:
			continue
		var tall := 3 + int(_h(x * 7 + 3) * 4.0)
		for y in tall:
			var gap := (y + absi(x)) % 3 == 2 and absi(x) % 2 == 1
			if gap:
				continue
			var amber := (x == 7 and y == tall - 1) or (x == -5 and y == 0)
			cells.append([Vector3(x * 0.92, 6.3 - absf(x) * 0.32 + y, -0.6), 5, Color(1.0, 0.62, 0.20) if amber else bright.lerp(mid, 0.55 if absi(x) % 2 == 1 else 0.05)])
	for k in 26:                              # the thread it hangs on
		cells.append([Vector3((_h(k) - 0.5) * 3.0 * (1.0 - k / 30.0), -6.5 - k * 0.5, (_h(k + 40) - 0.5) * 2.4 * (1.0 - k / 30.0)), 6, mid.lerp(dark, k / 26.0)])
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	var box := BoxMesh.new()
	box.size = Vector3.ONE * V * 0.93
	mm.mesh = box
	mm.instance_count = cells.size()
	for i in cells.size():
		var p: Vector3 = cells[i][0]
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, p * V))
		mm.set_instance_color(i, cells[i][2])
		mm.set_instance_custom_data(i, Color(float(cells[i][1]), _h(i * 3 + 11), p.y + 20.0, 0.0))
	_head = MultiMeshInstance3D.new()
	_head.multimesh = mm
	_mat = ShaderMaterial.new()
	_mat.shader = Shader.new()
	_mat.shader.code = SKIN
	_mat.set_shader_parameter("cell", V)
	_mat.render_priority = 4
	_head.material_override = _mat
	_head.custom_aabb = AABB(Vector3(-0.15, -0.25, -0.15), Vector3(0.3, 0.45, 0.3))
	add_child(_head)
	_light = OmniLight3D.new()
	_light.light_color = Color(0.40, 1.0, 0.60)
	_light.omni_range = 0.6
	_light.light_energy = 0.0
	_light.position = Vector3(0, 0.01, 0.05)
	add_child(_light)


static func _h(n: float) -> float:
	return fposmod(sin(n * 91.3458 + 1.7) * 47453.5453, 1.0)


## from: where the glass is; at: whom it talks to; cam: who is looking on (it keeps a little open to them, as an actor would)
func live(delta: float, glass: Transform3D, at: Vector3, cam: Vector3) -> void:
	_t += delta
	here = clampf(here + delta * (-1.5 if going else 0.8), 0.0, 1.0)
	visible = here > 0.01
	var up := (glass.basis.y.normalized() * 0.35 + glass.basis.z.normalized() * 0.55 * smoothstep(0.75, 0.95, glass.basis.z.normalized().y) + Vector3.UP * 0.8).normalized()      # above a phone that lies, not in the face of whoever holds one
	var home := glass.origin + up * (0.160 + 0.004 * sin(_t * 1.3)) + Vector3(sin(_t * 0.7) * 0.004, 0, 0)
	_at = home if _at == null else (_at as Vector3).lerp(home, 1.0 - exp(-9.0 * delta))      # it comes along a moment late
	global_position = _at
	var a := at - home
	var c := cam - home
	var want := atan2(a.x, a.z)
	want += clampf(wrapf(atan2(c.x, c.z) - want, -PI, PI), -2.2, 2.2) * (0.66 if speaks else 0.72)
	_yaw = want if _yaw == null else lerp_angle(float(_yaw), want, 1.0 - exp(-3.0 * delta))
	var o := 0.0
	for k: String in mouth:
		o += float(mouth[k]) * float({"v_aa": 1.0, "v_eh": 0.62, "v_ee": 0.36, "v_oh": 0.80, "v_oo": 0.45, "v_ff": 0.12, "v_ll": 0.30, "v_ss": 0.14, "v_mm": -0.6}.get(k, 0.3))
	_open = lerpf(_open, clampf(o * 1.15, 0.0, 1.0), 1.0 - exp(-32.0 * delta))
	_wide = lerpf(_wide, float(mouth.get("v_ee", 0.0)) - float(mouth.get("v_oo", 0.0)) - float(mouth.get("v_oh", 0.0)) * 0.6, 1.0 - exp(-20.0 * delta))
	_tilt = lerpf(_tilt, (0.16 * sin(_t * 1.9) + _open * 0.10) if speaks else 0.05 * sin(_t * 0.8), 1.0 - exp(-4.0 * delta))
	global_basis = Basis.from_euler(Vector3(-0.10 + _open * 0.10, _yaw, _tilt))
	_next -= delta
	if _next < 0.0:
		_next = 1.2 + randf() * 3.4
		_blink = 1.0
	_blink = maxf(0.0, _blink - delta * 5.5)
	_torn = lerpf(_torn, 0.55 if speaks else 0.15, 1.0 - exp(-2.0 * delta))
	var slit := 0.30 - 0.30 * _open if speaks else 0.45      # slits; wide when it has something to say
	_mat.set_shader_parameter("mouth", _open)
	_mat.set_shader_parameter("wide", _wide)
	_mat.set_shader_parameter("blink", maxf(slit, sin(clampf(_blink, 0.0, 1.0) * PI)))
	_mat.set_shader_parameter("here", here)
	_mat.set_shader_parameter("torn", _torn + (1.0 - here))
	_mat.set_shader_parameter("clock", _t)
	_light.light_energy = here * (0.08 + 0.09 * _open)
