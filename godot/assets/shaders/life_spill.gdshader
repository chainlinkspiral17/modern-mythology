// life_spill.gdshader — light that comes out onto wet ground when a door opens (draft 1, 2026-12-26)
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform float open = 0.0;
uniform float clock = 0.0;
uniform vec3 tone = vec3(0.42, 0.25, 0.10);

void fragment() {
	float far = UV.y / max(open, 0.001);
	float a = smoothstep(1.0, 0.0, far) * smoothstep(0.0, 0.16, UV.x) * smoothstep(1.0, 0.84, UV.x);
	a *= 0.72 + 0.28 * sin(UV.x * 37.0 + sin(UV.y * 23.0 + clock * 1.3) * 1.7);
	ALBEDO = tone * a * open;
}
