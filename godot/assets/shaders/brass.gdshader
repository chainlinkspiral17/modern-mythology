shader_type spatial;
// a small thing of worn brass (or steel): it mirrors a made-up room, dark below, lamps along the walls, so it turns bright and dark as the hand moves
render_mode specular_schlick_ggx, diffuse_lambert_wrap, depth_draw_always, cull_back;
uniform vec3 metal = vec3(0.92, 0.57, 0.18);
uniform float room = 1.0;      // how bright the room is that it mirrors
uniform float holes = 0.0;     // 1: the wind guard of a lighter, with its rows of holes
varying vec3 at;
void vertex() { at = VERTEX; }
float n2(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	vec4 h = fract(sin(vec4(dot(i, vec2(12.99, 78.23)), dot(i + vec2(1, 0), vec2(12.99, 78.23)), dot(i + vec2(0, 1), vec2(12.99, 78.23)), dot(i + vec2(1, 1), vec2(12.99, 78.23)))) * 43758.5);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y); }
void fragment() {
	float worn = n2(at.zy * 900.0) * 0.5 + n2(at.zy * vec2(260.0, 2400.0)) * 0.5;
	vec3 n = normalize(NORMAL + vec3(0.022, 0.012, 0.0) * (worn - 0.5));
	vec3 r = normalize((INV_VIEW_MATRIX * vec4(reflect(-VIEW, n), 0.0)).xyz);
	float a = atan(r.z, r.x);
	float lamps = pow(max(cos(a * 3.0 + 0.7), 0.0), 14.0) * exp(-pow((r.y - 0.10) / 0.34, 2.0));
	vec3 see = mix(vec3(0.10, 0.052, 0.026), vec3(0.62, 0.36, 0.19), smoothstep(-0.7, 0.6, r.y)) + vec3(1.0, 0.68, 0.38) * lamps * 2.4;
	float edge = pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 4.0);
	vec3 m = mix(metal, vec3(1.0), edge * 0.5) * mix(0.95, 1.03, worn);
	float hole = 0.0;
	if (holes > 0.5 && abs(at.z) < 0.0075) {
		vec2 g = vec2(fract(at.z / 0.0042 + 0.5) - 0.5, fract(at.y / 0.0042 + 0.5) - 0.5) * 4.2;
		hole = 1.0 - smoothstep(0.85, 1.15, length(g));
	}
	ALBEDO = m * 0.55 * (1.0 - hole * 0.9);
	ROUGHNESS = 0.34;
	SPECULAR = 0.5;
	ALPHA = 1.0;                  // see-through by name only: so it is drawn after the brush, with the people
	EMISSION = m * see * 0.62 * room * (1.0 - hole * 0.92);
}
