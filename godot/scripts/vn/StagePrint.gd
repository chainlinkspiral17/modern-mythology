extends Node3D
## StagePrint.gd: a print coming up in its tray (Volume 6's darkroom, 2026-12-28).
## A real sheet in the set's own tray: blank paper first, the darks come before
## the lights ("come", 0 to 1), the developer moving under and over it. It took
## the place of a close-up that was one painting cut into sheets.
##   {"prop": "print_coming", "at": [..], "yaw": 90, "develop": [0, 1, 10.2]}
## The paint is Andy's picture of the print, laid flat: its alpha says how late
## each place comes up (assets/art/hero, on the Drive's list, not in git).

const PRINT := "res://assets/art/hero/darkroom_print.png"
const BLANK := "res://assets/art/hero/darkroom_blank.png"
const NOISE := """
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y); }
float lines(vec2 p) {                      // where light gathers on moving liquid: thin, bent, never the same
	vec2 q = p + 0.8 * vec2(n2(p * 0.7 + TIME * 0.21), n2(p * 0.7 + 9.0 - TIME * 0.17));
	float a = 1.0 - abs(2.0 * n2(q * 1.6 + vec2(TIME * 0.12, 0.0)) - 1.0), b = 1.0 - abs(2.0 * n2(q * 2.1 - vec2(0.0, TIME * 0.15)) - 1.0);
	return pow(a * b, 5.0); }
"""
const PAPER := """
shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled, cull_disabled;
uniform sampler2D print : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D blank : source_color, filter_linear_mipmap, repeat_disable;
uniform float come = 0.0;
%s
void fragment() {
	vec2 u = UV + 0.0016 * (1.0 - come * 0.5) * vec2(n2(UV * 7.0 + TIME * 0.4) - 0.5, n2(UV * 7.0 + 5.0 - TIME * 0.35) - 0.5);
	vec4 p = texture(print, u);
	vec3 c = mix(texture(blank, u).rgb, p.rgb, smoothstep(p.a * 0.52, p.a * 0.52 + 0.46, come));
	ALBEDO = c + vec3(0.85, 0.22, 0.12) * lines(UV * vec2(4.0, 3.2)) * 0.17;
}
"""
const BATH := """
shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;
%s
void fragment() {
	vec2 e = smoothstep(vec2(0.0), vec2(0.03), UV) * smoothstep(vec2(0.0), vec2(0.03), 1.0 - UV);
	ALBEDO = vec3(0.085, 0.006, 0.004) * (0.75 + 0.5 * n2(UV * 3.0 + TIME * 0.05)) + vec3(0.8, 0.13, 0.07) * lines(UV * vec2(6.0, 4.2)) * 0.2;
	ALPHA = 0.93 * e.x * e.y;
}
"""
var _paper: ShaderMaterial
var come := 0.0:
	set(v):
		come = v
		if _paper != null:
			_paper.set_shader_parameter("come", v)


func _init() -> void:
	_paper = _flat(Vector2(0.254, 0.203), Vector3.ZERO, PAPER % NOISE)
	for k: Array in [["print", PRINT], ["blank", BLANK]]:
		if StageProps.has_art(k[1]):
			_paper.set_shader_parameter(k[0], StageProps.with_mips(k[1]))


## the liquid around it: the inside of the set's tray, seen from the paper's middle
func bath(size: Vector2, off: Vector3) -> void:
	_flat(size, off, BATH % NOISE)


func _flat(size: Vector2, at: Vector3, code: String) -> ShaderMaterial:
	var m := MeshInstance3D.new()
	var pl := PlaneMesh.new()
	pl.size = size
	m.mesh = pl
	m.position = at
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var s := Shader.new()
	s.code = code
	var mat := ShaderMaterial.new()
	mat.shader = s
	m.material_override = mat
	add_child(m)
	return mat


const StageProps := preload("res://scripts/vn/StageProps.gd")
