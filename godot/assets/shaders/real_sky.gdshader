// real_sky.gdshader: Andy's painted sky, round the place (draft 1, 2026-12-28). The one thing here that is a picture.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform sampler2D sky : filter_linear_mipmap, repeat_enable;
uniform float clay = 0.0;
uniform vec3 sun_way = vec3(0.790, 0.112, 0.603);
uniform vec3 hour = vec3(1.0);             // later than it was painted: the whole of it is brought down (StageDay.gd)
varying vec3 d;
void vertex() { d = VERTEX; }
void fragment() {
	vec3 n = normalize(d);
	vec2 uv = vec2(atan(n.x, -n.z) / TAU + 0.5, acos(clamp(max(n.y, 0.035), -1.0, 1.0)) / PI);
	vec3 c = textureLod(sky, uv, 0.0).rgb;
	float a = max(dot(n, normalize(sun_way)), 0.0);
	vec3 l = pow(c, vec3(2.2));
	l += vec3(1.0, 0.42, 0.08) * (0.30 * pow(a, 60.0) + 0.55 * pow(a, 700.0)) + vec3(1.0, 0.80, 0.42) * 2.2 * exp(-pow(acos(clamp(a, -1.0, 1.0)) / 0.0062, 2.0));
	vec3 sw = normalize(sun_way);                       // his star of light: a white disc, a gold bloom, eight thin points
	vec3 sx = normalize(cross(vec3(0.0, 1.0, 0.0), sw));
	vec2 sp = vec2(dot(n, sx), dot(n, cross(sw, sx)));
	float sr = length(sp);
	float ray = pow(abs(cos(atan(sp.y, sp.x) * 4.0 + 0.35)), 60.0) * smoothstep(0.042, 0.004, sr) * step(0.0, dot(n, sw));
	l += vec3(1.0, 0.70, 0.30) * (0.9 * ray + 0.35 * exp(-sr * 60.0)) * step(0.0, dot(n, sw));
	c = pow(min(l * hour, vec3(1.0)), vec3(1.0 / 2.2));
	ALBEDO = clay > 1.5 ? vec3(0.0) : (clay > 0.5 ? vec3(0.42, 0.44, 0.50) : c);
}
