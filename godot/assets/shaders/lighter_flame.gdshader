shader_type spatial;
// a lighter's flame: blue at the foot, yellow above, never the same twice; it stands upright whatever the hand does
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
void vertex() {
	vec3 up = vec3(0.0, 1.0, 0.0);
	vec3 to = normalize(INV_VIEW_MATRIX[3].xyz - MODEL_MATRIX[3].xyz);
	vec3 side = normalize(cross(up, to));
	mat4 stand = mat4(vec4(side, 0.0), vec4(up, 0.0), vec4(cross(side, up), 0.0), MODEL_MATRIX[3]);
	MODELVIEW_MATRIX = VIEW_MATRIX * stand;
}
void fragment() {
	float v = 1.0 - UV.y;
	float t = TIME;
	float lean = (sin(t * 5.1) * 0.10 + sin(t * 12.7 + 1.0) * 0.05) * v * v;
	float x = (UV.x - 0.5) * 2.0 - lean * 2.0;
	float tall = 0.90 + 0.06 * sin(t * 9.0) + 0.04 * sin(t * 23.0);
	float w = 1.15 * pow(max(v, 0.0), 0.45) * pow(max(1.0 - v / tall, 0.0), 0.95) + 0.001;
	float body = 1.0 - smoothstep(w * 0.45, w, abs(x));
	body *= step(v, tall);
	float heart = exp(-pow(abs(x) / (w * 0.6), 2.0));
	vec3 c = mix(vec3(0.10, 0.22, 0.75), vec3(1.0, 0.62, 0.18), smoothstep(0.08, 0.36, v));
	c = mix(c, vec3(1.0, 0.90, 0.62), heart * smoothstep(0.2, 0.5, v) * (1.0 - smoothstep(0.6, 0.95, v)));
	ALBEDO = c;
	ALPHA = body * mix(0.35, 0.95, smoothstep(0.02, 0.35, v));
}
