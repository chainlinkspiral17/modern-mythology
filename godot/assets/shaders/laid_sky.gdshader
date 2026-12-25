// laid_sky.gdshader — all the painted skies as one, by direction (draft 1, 2026-12-24). PaintedSet.gd carries it with the camera.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform sampler2D sky : filter_linear_mipmap, repeat_enable;
uniform float clock = 0.0;
uniform float drift = 1.0;
varying vec3 d;
void vertex() { d = VERTEX; }
void fragment() {
	vec3 n = normalize(d);
	float up = smoothstep(0.10, 0.45, n.y);
	// the clouds breathe where they are: no slide, the moon stays put
	vec2 sway = vec2(sin(n.x * 9.0 + clock * 0.05) + sin(n.z * 14.0 - clock * 0.037), sin(n.z * 11.0 + clock * 0.043)) * 0.0011 * up * drift;
	vec2 uv = vec2(atan(n.x, -n.z) / TAU + 0.5, acos(clamp(n.y, -1.0, 1.0)) / PI) + sway;
	vec3 c = textureLod(sky, uv, 0.0).rgb;
	ALBEDO = c;
}
