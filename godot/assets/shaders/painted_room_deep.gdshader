// painted_room_deep.gdshader — how far every spot of a painting is, and nothing of its paint (draft 1, 2026-12-26):
// whoever stands in it is behind what is nearer than they are (tools/splat/lay_depth.py).
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_always, shadows_disabled, fog_disabled;

uniform sampler2D deep : filter_nearest, repeat_disable;
uniform vec3 eye;
uniform vec3 across;
uniform vec3 above;
uniform vec3 back;
varying vec3 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec3 d = at - eye;
	d /= max(-dot(d, back), 0.01);
	vec2 uv = vec2(dot(d, across) * 0.5 + 0.5, 0.5 - dot(d, above) * 0.5);
	vec2 q = textureLod(deep, uv, 0.0).rg;
	float z = 0.3 / max((q.r * 65280.0 + q.g * 255.0) / 65535.0, 0.0001) * 1.008 + 0.012;      // a hair farther: feet stand on the floor, not in it
	vec4 c = PROJECTION_MATRIX * VIEW_MATRIX * MODEL_MATRIX * vec4(eye + d * z, 1.0);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	DEPTH = clamp(c.z / c.w * 0.5 + 0.5, 0.0, 1.0);
#else
	DEPTH = clamp(c.z / c.w, 0.0, 1.0);
#endif
	ALBEDO = vec3(0.0);
	ALPHA = 0.004;
}
