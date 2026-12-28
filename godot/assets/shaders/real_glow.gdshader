// real_glow.gdshader: the wet air round a lamp (draft 1, 2026-12-28): a soft light that faces the eye and hides behind what stands before the lamp
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform float lamps = 1.0;
uniform float clay = 0.0;
uniform float hot = 0.0;                  // 1: the lamp itself, for the road's mirror
varying flat vec3 tint;
void vertex() {
	vec3 c = MODEL_MATRIX[3].xyz;
	float r = length(MODEL_MATRIX[0].xyz);
	vec3 to = CAMERA_POSITION_WORLD - c;
	float d = length(to);
	c += to / d * min(0.22, d * 0.3);
	vec3 w = c + (INV_VIEW_MATRIX[0].xyz * VERTEX.x + INV_VIEW_MATRIX[1].xyz * VERTEX.y) * r * (1.0 + d * 0.012) * mix(1.0, r > 1.0 ? 0.45 : 0.85, hot);
	tint = INSTANCE_CUSTOM.rgb * exp(-d * 0.006);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}
void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float r = dot(q, q);
	float a = max(0.0, 1.0 - r);
	if (hot > 0.5) { ALBEDO = clay > 0.5 ? vec3(0.0) : vec3(1.0, 0.62, 0.26) * smoothstep(0.0, 0.35, a) * min(tint.r * 1.6, 1.0); }
	else ALBEDO = clay > 0.5 ? vec3(0.0) : tint * (a * a * a * 0.30 + pow(a, 24.0) * 0.55) * min(lamps, 1.6);
}
