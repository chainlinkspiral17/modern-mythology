// real_car.gdshader: a car that comes and goes at a real place by day (draft 1, 2027-01-01): paint, glass, rubber and metal under the same sun and sky as the
// place it stands in (real_light.gdshaderinc). How open each corner lies to the sky was reckoned once (tools/splat/things/cars.py); the sun is turned into the car's own way.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
#include "res://assets/shaders/real_light.gdshaderinc"
uniform sampler2D sky : filter_linear_mipmap, repeat_enable;
uniform bool pane = false;                // the glass: one sees into the cab through it
uniform float shade = 0.0;                // 1: it stands in the shadow of a house
uniform float cabin = 1.0;                // how bright it is inside
varying vec3 at;
varying vec3 facing;
varying vec3 own;
varying flat float kind;
varying float open_;
vec3 skyward(vec3 d, float lod) { vec2 uv = vec2(atan(d.x, -d.z) / TAU + 0.5, acos(clamp(max(d.y, 0.02), -1.0, 1.0)) / PI); return pow(textureLod(sky, uv, lod).rgb, vec3(2.2)); }
void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	own = pow(COLOR.rgb, vec3(2.0));
	kind = floor(COLOR.a * 32.0 + 0.5);
	open_ = UV.x;
	VERTEX = at;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(at, 1.0)).xyz;
}
void fragment() {
	vec3 to = CAMERA_POSITION_WORLD - at;
	float d = length(to);
	to /= d;
	vec3 n = normalize(facing);
	n *= dot(n, to) < -0.05 ? -1.0 : 1.0;
	vec3 s = normalize(sun_way);
	int k = int(kind + 0.5);
	float lit = smoothstep(0.16, 0.50, open_) * (1.0 - shade);
	vec3 up = mix(vec3(0.34, 0.33, 0.31), vec3(0.40, 0.50, 0.66), smoothstep(-0.7, 0.9, n.y));
	vec3 c = own * (up * open_ * dawn * 1.25 * cabin + sun_light * sun * max(dot(n, s), 0.0) * lit);
	if (bulbs > 0) { c += own * bulbs_on(at, n) * (0.25 + 0.75 * open_); }
	vec3 r = reflect(-to, n);
	float f = 0.04 + 0.96 * pow(1.0 - clamp(dot(n, to), 0.0, 1.0), 5.0);
	float line = 0.07 + 0.03 * sin(atan(r.x, -r.z) * 9.0) + 0.02 * sin(atan(r.x, -r.z) * 23.0);
	vec3 env = mix(mix(vec3(0.16, 0.15, 0.14), vec3(0.05, 0.065, 0.03), smoothstep(-0.25, 0.0, r.y)), skyward(r, 2.5), smoothstep(line - 0.02, line + 0.03, r.y));
	float spot = pow(max(dot(r, s), 0.0), 260.0) * 14.0 * lit;
	if (pane) {
		float a = clamp(0.42 + f * 0.6, 0.0, 1.0);
		vec3 g = mix(vec3(0.010, 0.014, 0.014), env, clamp(0.10 + f, 0.0, 1.0)) + spot * 0.4;
		if (!FRONT_FACING) { a = 0.10; g = vec3(0.02, 0.03, 0.03); }
		ALBEDO = clay > 0.5 ? vec3(0.45) : shown(g / max(a, 0.2) * 0.9, d);
		ALPHA = a;
	} else {
		float much = k == 13 ? 0.75 : (k == 14 ? 1.0 : (k == 19 ? 0.7 : 0.10));
		f = k == 14 ? 0.55 : max(f, k == 13 ? 0.055 : 0.03);
		c = c * (1.0 - f * much) + env * f * much * mix(0.25, 1.0, smoothstep(0.1, 0.6, open_)) * dawn + spot * much * sun_light * (k == 8 ? 0.02 : 0.5);
		ALBEDO = clay > 1.5 ? depth_grey(d) : (clay > 0.5 ? vec3(0.62) * (open_ * 0.7 + 0.3 * max(dot(n, s), 0.0)) : shown(c, d));
	}
}
