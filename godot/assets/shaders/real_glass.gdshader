// real_glass.gdshader: a pane one sees through: the sky and the dark line of trees lie on it, more the flatter one looks (RealPlace.gd, a van's windows)
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled, blend_mix;
#include "res://assets/shaders/real_light.gdshaderinc"
uniform sampler2D sky : filter_linear_mipmap, repeat_enable;
varying vec3 at;
varying vec3 facing;
void vertex() { at = VERTEX; facing = NORMAL; }
void fragment() {
	vec3 to = CAMERA_POSITION_WORLD - at;
	float d = length(to);
	to /= d;
	vec3 n = normalize(facing);
	n *= dot(n, to) < 0.0 ? -1.0 : 1.0;
	vec3 r = reflect(-to, n);
	vec3 c = pow(textureLod(sky, vec2(atan(r.x, -r.z) / TAU + 0.5, acos(clamp(max(r.y, 0.03), -1.0, 1.0)) / PI), 1.5).rgb, vec3(2.2));
	float trees = 1.0 - smoothstep(0.055, 0.075, r.y + 0.012 * sin(r.x * 31.0) + 0.008 * sin(r.z * 57.0));
	c = mix(c, vec3(0.030, 0.026, 0.020), trees);
	float f = 0.06 + 0.94 * pow(1.0 - clamp(dot(n, to), 0.0, 1.0), 4.0);
	float a = clamp(0.16 + f, 0.0, 0.92);                       // the glass itself is a little dark
	ALBEDO = clay > 0.5 ? vec3(0.3) : shown(c * dawn * 0.5 * f / a, d);
	ALPHA = a;
}
