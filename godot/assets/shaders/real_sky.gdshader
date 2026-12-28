// real_sky.gdshader: Andy's painted sky, round the place (draft 1, 2026-12-28). The one thing here that is a picture.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform sampler2D sky : filter_linear_mipmap, repeat_enable;
uniform float clay = 0.0;
varying vec3 d;
void vertex() { d = VERTEX; }
void fragment() {
	vec3 n = normalize(d);
	vec2 uv = vec2(atan(n.x, -n.z) / TAU + 0.5, acos(clamp(max(n.y, 0.035), -1.0, 1.0)) / PI);
	vec3 c = textureLod(sky, uv, 0.0).rgb;
	ALBEDO = clay > 1.5 ? vec3(0.0) : (clay > 0.5 ? vec3(0.42, 0.44, 0.50) : c);
}
