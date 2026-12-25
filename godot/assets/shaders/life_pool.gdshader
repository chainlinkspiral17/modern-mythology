// life_pool.gdshader — headlights on the wet road ahead of a car (draft 1, 2026-12-25)
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform vec4 haze = vec4(0.0);
varying vec2 q;
varying vec3 c;
varying vec3 at;

float h(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float n(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h(i), h(i + vec2(1.0, 0.0)), f.x), mix(h(i + vec2(0.0, 1.0)), h(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 v = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * vec4(v * 0.99, 1.0);
	q = VERTEX.xz;                         // z -1 at the bumper, 1 where the light ends
	c = INSTANCE_CUSTOM.rgb * exp(-length(v) * haze.w);
}

void fragment() {
	float u = q.y * 0.5 + 0.5;
	float wide = 0.22 + 0.62 * u;
	float side = exp(-pow(q.x / wide, 2.0) * 2.4);
	float len = smoothstep(0.0, 0.10, u) * pow(1.0 - u, 1.6);
	float wet = 0.55 + 0.75 * n(at.xz * vec2(1.7, 0.8)) * n(at.xz * 4.1 + 3.0);
	ALBEDO = c * side * len * wet * 0.42;
}
