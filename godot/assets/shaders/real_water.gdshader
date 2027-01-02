// real_water.gdshader: a river (draft 1, 2027-01-02). Three sizes of ripple run over it with the stream, the sky and the place lie in it upside down, broken by them; where it is
// shallow the bottom shows brown; toward the sun every ripple carries a spark. RealPlace.gd gives it its skin (how far off the shore each corner lies) and the mirror.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
#include "res://assets/shaders/real_light.gdshaderinc"
uniform sampler2D sky : filter_linear_mipmap, repeat_enable;
uniform sampler2D mirror : filter_linear, repeat_disable;
#include "res://assets/shaders/real_mirror.gdshaderinc"
uniform float clock = 0.0;
uniform vec2 flow = vec2(0.10, 0.0);          // meters a second
uniform vec3 deep = vec3(0.022, 0.016, 0.009);  // tea-brown, as bayou water is
uniform vec3 mud = vec3(0.115, 0.075, 0.042);
uniform float rough = 1.0;
uniform float night = 0.0;                     // over 0: no sun on it, a city's lamps (real_light_far.gdshader) broken by its waves
uniform vec3 by_night = vec3(0.010, 0.011, 0.016);
uniform vec3 tint_ = vec3(1.20, 0.94, 0.70);   // what the water does to a colour it shows
varying vec3 at;
varying float out_;
float hash2(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float soft2(vec2 p) { vec2 i = floor(p); vec2 f = p - i; f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0); return mix(mix(hash2(i), hash2(i + vec2(1.0, 0.0)), f.x), mix(hash2(i + vec2(0.0, 1.0)), hash2(i + vec2(1.0)), f.x), f.y); }
// slope of a field of soft bumps
vec2 tilt(vec2 p) { const float e = 0.06; float a = soft2(p); return vec2(soft2(p + vec2(e, 0.0)) - a, soft2(p + vec2(0.0, e)) - a) / e; }
vec2 turned(vec2 p, float a) { float c = cos(a); float s = sin(a); return vec2(c * p.x - s * p.y, s * p.x + c * p.y); }
vec2 waves(vec2 p, float foot, out float lost) {
	vec2 r = vec2(0.0);
	lost = 0.0;
	float per[5] = { 0.22, 0.60, 1.7, 4.3, 11.0 };
	float tall[5] = { 0.030, 0.030, 0.030, 0.024, 0.016 };
	float fast[5] = { 1.0, 1.5, 2.1, 3.0, 4.2 };
	for (int i = 0; i < 5; i++) {
		float show = smoothstep(0.55, 0.16, foot * per[i]);          // a ripple smaller than the screen's own dots is light only, not shape
		float a = float(i) * 1.9 + 0.4;
		vec2 q = turned((p - flow * clock * fast[i]) * vec2(per[i], per[i] * 1.9), a * 0.22);
		vec2 g = tilt(q + vec2(clock * 0.13 * fast[i], float(i) * 7.3)) + 0.7 * tilt(turned(q * 1.3, 1.1) - vec2(clock * 0.17 * fast[i], 3.1));
		r += g * tall[i] * show;
		lost += tall[i] * (1.0 - show);
	}
	return r * rough;
}
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; out_ = UV.x; }
vec3 skyward(vec3 d, float lod) { vec2 uv = vec2(atan(d.x, -d.z) / TAU + 0.5, acos(clamp(max(d.y, 0.02), -1.0, 1.0)) / PI); return pow(textureLod(sky, uv, lod).rgb, vec3(2.2)); }
void fragment() {
	vec3 to = CAMERA_POSITION_WORLD - at;
	float d = length(to);
	to /= d;
	float foot = max(length(dFdx(at.xz)), length(dFdy(at.xz)));
	float lost;
	vec2 w = waves(at.xz, foot, lost);
	float gust = smoothstep(0.35 - 0.3 * night, 0.75, soft2(at.xz * 0.045 + clock * 0.02) * 0.7 + soft2(at.xz * 0.16 - clock * 0.03) * 0.3);   // smooth lanes and ruffled ones
	w *= mix(0.35, 1.25, gust) * smoothstep(-0.2, 1.5, out_);
	vec3 n = normalize(vec3(-w.x, 1.0, -w.y));
	vec3 r = reflect(-to, n);
	r.y = abs(r.y);
	float f = 0.06 + 0.94 * pow(1.0 - clamp(dot(n, to), 0.0, 1.0), 3.4);      // (a painter's river: a little more of the sky in it than there would be)
	f = mix(f, 0.42, smoothstep(0.0, 0.10, lost) * 0.35 * smoothstep(0.5, 0.0, to.y));
	// what stands on the shore, upside down: pushed about by the ripples, more so up and down
	vec2 s = vec2(SCREEN_UV.x, 1.0 - SCREEN_UV.y);
	if (mirror_at > -999.0 && abs(at.y - mirror_at) > 0.05) {        // the mirror lies on the quay's wet stones just now, not on the river
		vec3 even = vec3(-to.x, to.y, -to.z);
		s = upside(at, even, lamps_off(even.y), VIEW_MATRIX, PROJECTION_MATRIX);
	}
	vec2 push = vec2(w.x * 0.55, w.y * 0.9 + w.x * 0.2) * mix(1.0, 0.35, smoothstep(10.0, 90.0, d));
	if (night > 0.0) push = vec2(w.x * 0.30, w.y * 1.25 + w.x * 0.3) * mix(1.0, 0.40, smoothstep(12.0, 140.0, d));
	vec3 place = vec3(0.0);
	float all_ = 0.0;
	for (int i = -2; i <= 2; i++) {                 // far ripples draw the picture out into streaks
		float k = float(i);
		float g = exp(-k * k * 0.35);
		place += pow(texture(mirror, clamp(s + push + vec2(0.0, k * (0.004 + lost * 0.10)), vec2(0.002), vec2(0.998))).rgb, vec3(2.2)) * g;
		all_ += g;
	}
	place /= all_;
	vec3 body = deep * (0.35 + 0.9 * max(sun_way.y, 0.0)) * (sun_light * 2.2 + vec3(0.4));
	float shallow = exp(-max(out_, 0.0) * 1.35);
	body = mix(body, mud * (sun_light * 0.55 + vec3(0.10)) * (0.75 + 0.5 * soft2(at.xz * 3.0)), shallow * 0.75);
	if (night > 0.0) body = mix(body, by_night, night);
	vec3 c = body * (1.0 - f) + place * tint_ * f * 1.35;
	if (night > 0.0) {                                 // each wave turns a lamp to the eye or away from it: dashes, one under the other, longer near by
		float per = mix(3.2, 0.9, smoothstep(15.0, 130.0, d));
		vec2 q = vec2(at.x * 0.35 + at.z * 0.1, at.z * 0.35) * per;
		vec3 away = normalize(vec3(to.x, 0.0, to.z));
		float lane = dot(at, away) * per * 1.15;
		float across = dot(at, vec3(away.z, 0.0, -away.x)) * per * 0.34;
		float wave = soft2(vec2(across + clock * 0.10, lane - clock * 0.55)) * 0.65 + soft2(vec2(across * 2.3 - clock * 0.16, lane * 2.1 - clock * 0.8) + 5.0) * 0.35;
		float show = smoothstep(0.9, 0.25, foot * per);
		float flash = mix(0.5, smoothstep(0.42, 0.68, wave), show);
		float hot = smoothstep(0.10, 0.36, max(place.r, max(place.g, place.b)));
		c = mix(c, body * (1.0 - f) + place * tint_ * mix(f * 1.1, 1.25 * (0.12 + 1.7 * flash), hot), night);
	}
	float spark = night > 0.5 ? 0.0 : pow(max(dot(normalize(r), normalize(sun_way)), 0.0), mix(900.0, 90.0, smoothstep(0.0, 0.08, lost)));
	c += sun_light * vec3(1.0, 0.86, 0.66) * spark * mix(7.0, 1.3, smoothstep(0.0, 0.08, lost)) * risen;
	float rim = smoothstep(0.16, 0.02, abs(out_ - 0.05 - 0.05 * sin(at.x * 5.0 + clock * 0.9) - 0.03 * sin(clock * 1.3 + at.z * 3.0)));   // the wet edge where it laps
	c = mix(c, c * 1.25 + vec3(0.05, 0.035, 0.02) * sun_light, rim * 0.5);
	c = mix(c, haze.rgb, (1.0 - exp(-max(d - 6.0, 0.0) * haze.a)) * 0.9);
	vec3 o = c * (1.0 + c / 9.0) / (1.0 + c * 0.30);
	ALBEDO = clay > 1.5 ? depth_grey(d) : (clay > 0.5 ? vec3(0.25, 0.3, 0.35) : min(pow(max(o, vec3(0.0)), vec3(1.0 / 2.2)), vec3(1.0)));
	ALPHA = smoothstep(-0.10, 0.12, out_);
}
