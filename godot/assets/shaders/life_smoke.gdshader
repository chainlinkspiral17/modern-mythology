// life_smoke.gdshader — puffs of smoke or steam going up and off with the wind (draft 1, 2026-12-25)
// An instance is one puff; its colour, and in custom: its share of the way, how long it lives, how fast it rises, how thick.
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform float clock = 0.0;
uniform vec3 wind = vec3(0.5, 0.0, 0.2);
uniform vec4 haze = vec4(0.0);
varying vec2 q;
varying vec2 seed;
varying float a_;
varying vec3 c;
varying float old_;

float h1(float n) { return fract(sin(n * 78.233 + 1.7) * 43758.5453); }
float h(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float n(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h(i), h(i + vec2(1.0, 0.0)), f.x), mix(h(i + vec2(0.0, 1.0)), h(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	vec3 at = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float small = length(MODEL_MATRIX[0].xyz);
	float big = length(MODEL_MATRIX[1].xyz);
	float turn = clock / INSTANCE_CUSTOM.y + INSTANCE_CUSTOM.x;
	float u = fract(turn);
	float i = float(INSTANCE_ID) * 1.7 + floor(turn) * 5.3;
	float s = u * INSTANCE_CUSTOM.y;
	at += vec3(0.0, INSTANCE_CUSTOM.z * s * (1.0 - 0.35 * u), 0.0) + wind * s * (0.35 + 0.65 * u);
	at += (vec3(h1(i), h1(i + 1.0), h1(i + 2.0)) - 0.5) * big * 0.42 * u;
	float r = mix(small, big, pow(u, 0.75)) * (0.8 + 0.4 * h1(i + 3.0));
	vec3 v = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	float b = (h1(i + 4.0) - 0.5) * 2.4 + u * (h1(i + 5.0) - 0.5) * 1.2;
	vec2 g = mat2(vec2(cos(b), sin(b)), vec2(-sin(b), cos(b))) * VERTEX.xy;
	POSITION = PROJECTION_MATRIX * vec4(v + vec3(g * r, 0.0), 1.0);
	q = VERTEX.xy;
	seed = vec2(h1(i + 6.0), h1(i + 7.0)) * 40.0;
	a_ = INSTANCE_CUSTOM.w * smoothstep(0.0, 0.10, u) * pow(1.0 - u, 1.25);
	old_ = u;
	c = mix(haze.rgb, COLOR.rgb, exp(-length(v) * haze.w));
}

void fragment() {
	float d = length(q);
	float m = n(q * 1.7 + seed + old_ * 0.9) * 0.55 + n(q * 4.1 + seed * 1.7 - old_ * 1.4) * 0.29 + n(q * 9.0 + seed * 2.3 + old_) * 0.16;
	float a = smoothstep(0.95, 0.35, d + (0.5 - m) * 2.2);
	ALBEDO = c * (0.30 + 1.45 * m);
	ALPHA = a * a_ * smoothstep(1.0, 0.8, d);
}
