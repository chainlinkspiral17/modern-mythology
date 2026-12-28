// real_leaf.gdshader: leaves as splats (draft 1, 2026-12-28): each a small painted dab standing in the crown, folded a little, stirring in the air. Solid, so that near ones hide far ones.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
#include "res://assets/shaders/real_light.gdshaderinc"
#include "res://assets/shaders/real_splat.gdshaderinc"
varying flat vec3 paint;
varying flat float glint;
void vertex() {
	int i = INSTANCE_ID + first;
	ivec2 t = ivec2(i % 2048, i / 2048);
	vec4 a = texelFetch(s0, t, 0);
	vec4 b = texelFetch(s1, t, 0);
	vec4 c = texelFetch(s2, t, 0);
	vec4 e = texelFetch(s3, t, 0);
	vec3 p = low + span * vec3(two(a.rg), two(a.ba), two(b.rg));
	vec3 n = unfold(b.ba);
	float size = 0.004 * exp2(floor(c.a * 255.0 + 0.5) / 32.0) * grown(INSTANCE_ID);
	float turn = e.r * TAU;
	float gust = sin(clock * 0.9 + p.x * 0.35 + p.z * 0.22) * 0.5 + sin(clock * 2.1 + p.x * 1.1 - p.y * 0.8) * 0.3;
	p += vec3(0.030, 0.008, 0.018) * gust * breeze * smoothstep(1.5, 5.0, p.y);
	turn += sin(clock * (2.0 + 3.0 * e.b) + e.b * 40.0) * 0.16 * breeze;
	vec3 s = normalize(cross(n, abs(n.y) > 0.95 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 1.0, 0.0)));
	vec3 l = cross(n, s);
	vec3 along = s * cos(turn) + l * sin(turn);
	vec3 across = cross(n, along);
	vec3 w = p + (along * VERTEX.x + across * VERTEX.y + n * VERTEX.z) * size;
	float d = distance(w, CAMERA_POSITION_WORLD);
	vec3 lit = c.rgb * c.rgb * 0.6 * dawn + e.g * e.g * 0.8 * vec3(1.0, 0.60, 0.20) * lamps;
	vec3 to = normalize(CAMERA_POSITION_WORLD - w);
	float edge = pow(1.0 - abs(dot(n, to)), 3.0);
	lit += (vec3(0.30, 0.14, 0.17) * dawn * (0.35 * step(0.80, e.b) + 0.10) * edge + vec3(1.0, 0.55, 0.18) * e.g * e.g * lamps * step(0.86, e.b) * 0.6) * 0.35;
	paint = clay > 1.5 ? depth_grey(d) : (clay > 0.5 ? vec3(pow(dot(c.rgb * c.rgb * 0.6, vec3(0.33)) * 9.0 * dawn + e.g * e.g * 2.0, 0.4545)) : shown(lit, d));
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}
void fragment() { ALBEDO = paint; }
