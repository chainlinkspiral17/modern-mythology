// real_city.gdshader: a city seen over water, by night or by day (draft 1, 2027-01-02). Every house is there (tools/splat/real/river_city); its windows, floors and brick are drawn here, each window its own:
// lit or dark, a curtain, a lamp farther in. Street lamps throw their light up the walls. RealPlace.gd gives it its corners: COLOR.a what it is, UV metres along and up, UV2.x whose wall.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
uniform float night = 1.0;
uniform vec3 sky_light = vec3(0.030, 0.034, 0.050);        // what comes down from above
uniform vec3 street_light = vec3(1.0, 0.54, 0.22);
uniform float street_much = 1.0;
uniform float street_at = -3.3;                            // how high the streets lie
uniform vec3 sun_way = vec3(0.35, 0.55, 0.75);
uniform vec3 sun_light = vec3(0.0);
uniform vec4 haze = vec4(0.040, 0.034, 0.038, 0.0016);
uniform float exposure = 1.0;
uniform float clock = 0.0;
uniform float clay = 0.0;
uniform float rust = 0.0;                                  // over 0: this place's iron is old sheet: streaks that run down it, blooms of rust
uniform int lamps_ = 0;                                    // the lanterns that lie in the wet pavement near by
uniform vec3 lamp_at[16];
uniform sampler2D mirror : filter_linear, repeat_disable;
uniform sampler2D mirror_soft : filter_linear, repeat_disable;
uniform float mirrored = 0.0;                              // the wet ground of this place has the place's own mirror in it, and not only its nearest lanterns
#include "res://assets/shaders/real_mirror.gdshaderinc"
varying vec3 at;
varying vec3 way;
varying flat float whose;
varying flat vec3 stand;
float h1(float n) { return fract(sin(n * 91.3458) * 47453.5453); }
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y); }
float box_(vec2 p, vec2 b, vec2 w) { vec2 d = b - abs(p); return clamp(d.x / w.x + 0.5, 0.0, 1.0) * clamp(d.y / w.y + 0.5, 0.0, 1.0); }
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; way = NORMAL; whose = UV2.x; stand = MODEL_MATRIX[3].xyz; }
void fragment() {
	float kind = floor(COLOR.a * 8.0 + 0.5);
	vec3 n = normalize(way);
	if (mirrored > 0.5 && CAMERA_POSITION_WORLD.y < mirror_at && (at.y < mirror_at - 0.03 || (abs(n.y) > 0.8 && (kind > 7.5 || (kind > 1.5 && kind < 2.5))))) { discard; }      // the mirror's own look: from under the ground one would see its back
	vec3 to = CAMERA_POSITION_WORLD - at;
	float d = length(to);
	vec3 c = COLOR.rgb;
	vec3 glow = vec3(0.0);
	bool wall = kind < 0.5 || (kind > 6.5 && kind < 7.5);
	vec3 wet = vec3(0.0);
	if (wall) {
		vec2 m = UV;
		vec2 w = vec2(mix(2.3, 3.3, h1(whose)), mix(3.1, 3.7, h1(whose + 3.0)));
		vec2 cell = floor(m / w);
		vec2 p = (fract(m / w) - 0.5) * w;
		vec2 f = max(fwidth(m), vec2(1e-4)) * 1.1;
		vec2 half_ = vec2(mix(0.46, 0.78, h1(whose + 5.0)), mix(0.72, 1.0, h1(whose + 7.0)));
		bool shop = cell.y < 0.5 && h1(whose + 11.0) < 0.6;
		if (shop) { half_ = vec2(w.x * 0.42, 1.15); p.y += 0.25; }
		float soft = smoothstep(1.2, 2.6, max(f.x / w.x, f.y / w.y) * 4.0);
		float pane = mix(box_(p, half_, f), half_.x * half_.y * 4.0 / (w.x * w.y), soft);
		float frame = mix(box_(p, half_ + 0.14, f), 0.0, soft) - pane;
		float bars = mix(1.0 - box_(vec2(p.x, fract(p.y + 0.5) - 0.5), vec2(half_.x, 0.045), f) * 0.8, 0.8, soft) * mix(1.0 - box_(p, vec2(0.04, half_.y), f) * 0.8, 0.9, soft);
		float luck = h2(cell + whose * 7.0);
		float on_ = step(luck, (kind > 6.5 ? 0.42 : 0.30) * (shop ? 2.0 : 1.0));
		float floor_ = h2(vec2(cell.y, whose));
		if (kind > 6.5 && floor_ > 0.86) on_ = step(luck, 0.92);                                       // a floor where they still clean
		vec3 tone = mix(vec3(0.95, 0.36, 0.08), vec3(0.95, 0.60, 0.24), h1(luck * 31.0));
		tone = luck * 97.0 - floor(luck * 97.0) > 0.94 ? vec3(0.50, 0.66, 0.85) : tone;
		float in_ = 0.35 + 0.65 * smoothstep(-half_.y, half_.y * 0.8, p.y + 0.3 * sin(luck * 40.0));
		in_ *= mix(1.0, smoothstep(0.1, 0.5, abs(p.x) / half_.x), step(0.5, h1(luck * 77.0)) * 0.6);          // curtains half drawn
		float seen = n2(cell * 3.1 + p * 1.7 + whose);
		glow = tone * on_ * pane * bars * in_ * (0.45 + 0.8 * seen) * mix(0.16, 0.95, h1(luck * 13.0)) * night;
		vec3 glass = mix(vec3(0.012, 0.013, 0.018), vec3(0.34, 0.38, 0.42) * (0.5 + 0.5 * h1(luck * 3.0)), 1.0 - night);
		float course = 0.5 + 0.5 * sin(m.y * 41.0);
		c *= mix(0.92 + 0.16 * course * smoothstep(0.06, 0.02, f.y), 1.0, 0.3) * (0.84 + 0.32 * n2(m * 0.45 + whose * 3.0));
		c *= 1.0 - 0.25 * smoothstep(0.0, 1.0, n2(vec2(m.x * 1.3 + whose, m.y * 0.12)));                         // rain has run down it
		c = mix(c, c * 1.5 + 0.02, frame);
		c = mix(c, glass, pane * bars * (1.0 - on_ * night));
		c = mix(c, c * 0.2, pane * on_ * night);
	} else if (kind > 4.5 && kind < 5.5) {
		vec2 m = abs(n.y) > 0.6 ? at.xz : vec2(abs(n.x) > abs(n.z) ? at.z : at.x, at.y);                            // ashlar, dark with wet at the foot
		float row = floor(m.y / 0.62);
		vec2 q = vec2(fract(m.x / 1.35 + 0.5 * mod(row, 2.0)) * 1.35, fract(m.y / 0.62) * 0.62);
		vec2 f = max(fwidth(m), vec2(1e-4));
		float joint = (1.0 - smoothstep(0.03, 0.03 + f.y, min(q.y, 0.62 - q.y)) * smoothstep(0.03, 0.03 + f.x, min(q.x, 1.35 - q.x))) * smoothstep(0.35, 0.10, f.y);
		c *= (0.72 + 0.56 * h2(vec2(floor(m.x / 1.35 + 0.5 * mod(row, 2.0)), row))) * (0.75 + 0.5 * n2(m * 0.8)) * (1.0 - 0.45 * joint) * mix(0.42, 1.0, smoothstep(-6.4, -4.6, at.y + 0.4 * n2(at.xz)));
	} else if (kind > 1.5 && kind < 2.5) {
		c *= 0.8 + 0.4 * n2(at.xz * 0.4);
	} else if (kind > 7.5) {                                                                         // wet pavement: each lantern stands in it upside down, drawn out long
		float big = n2(at.xz * 0.35);
		vec2 tip = (vec2(n2(at.xz * 2.1), n2(at.xz * 2.1 + 31.0)) - 0.5) * 0.10 + (vec2(n2(at.xz * 9.0), n2(at.xz * 9.0 + 11.0)) - 0.5) * 0.10 * smoothstep(60.0, 15.0, d);
		vec3 v = to / d;
		vec3 back = reflect(-v, normalize(vec3(tip.x, 1.0, tip.y)));
		float puddle = smoothstep(0.35, 0.65, big);
		c *= mix(1.0, 0.55, puddle);
		if (mirrored > 0.5) {
			back = reflect(-v, normalize(vec3(tip.x * mix(0.8, 0.10, puddle), 1.0, tip.y * mix(0.8, 0.10, puddle))));
			back.y = max(back.y, 0.01);
			vec2 s = upside(at, back, lamps_off(back.y), VIEW_MATRIX, PROJECTION_MATRIX);
			vec3 clear_ = pow(texture(mirror, s).rgb, vec3(2.2));
			vec3 drawn = pow(texture(mirror_soft, s).rgb, vec3(2.2)) * 14.0;
			float brk = n2(at.xz * vec2(1.7, 2.6)) * 0.34 + n2(at.xz * vec2(5.3, 8.1) + 9.0) * 0.36 + n2(at.xz * 23.0) * 0.30;
			drawn *= mix(0.22, 1.7, mix(smoothstep(0.34, 0.66, brk), 0.55, smoothstep(26.0, 60.0, d)));
			vec3 seen = mix(drawn, clear_, mix(0.14, 0.80, puddle));
			seen *= 1.25 + 1.9 * smoothstep(0.22, 0.8, dot(seen, vec3(0.33)));
			seen /= 1.0 + 0.7 * max(max(seen.r, seen.g), seen.b);
			wet += seen * (0.05 + 0.85 * pow(1.0 - clamp(v.y, 0.0, 1.0), 4.0) + 0.14 * puddle);
		}
		for (int i = 0; i < (mirrored > 0.5 ? 0 : lamps_); i++) {
			vec3 l = lamp_at[i] + stand - at;
			float far = length(l);
			l /= far;
			vec2 a = normalize(l.xz + 1e-5);
			vec2 b = normalize(back.xz + 1e-5);
			float side = a.x * b.y - a.y * b.x;
			float up = l.y - back.y;
			float fresnel = 0.05 + 0.95 * pow(1.0 - clamp(v.y, 0.0, 1.0), 5.0);
			wet += street_light * step(0.0, dot(a, b)) * exp(-side * side * mix(260.0, 900.0, puddle)) * exp(-up * up * mix(5.0, 14.0, puddle)) * fresnel * 2.6 / (1.0 + far * 0.06);
			wet += street_light * c * 9.0 * l.y / (4.0 + far * far);
		}
		wet += (sky_light * 0.55) * (0.03 + 0.97 * pow(1.0 - clamp(v.y, 0.0, 1.0), 5.0)) * (0.5 + 0.5 * puddle);
		c *= 0.8 + 0.4 * n2(at.xz * 3.0);
	} else if (kind > 2.5 && kind < 3.5) {
		c *= 0.55 + 0.9 * n2(at.xz * 2.3 + at.y * 1.7);
	} else if (kind > 3.5 && kind < 4.5 && rust > 0.0) {
		float side = abs(n.x) > abs(n.z) ? at.z : at.x;
		float near_ = smoothstep(120.0, 20.0, d);
		float run = n2(vec2(side * 7.0, at.y * 0.45)) * 0.6 + n2(vec2(side * 23.0 + 5.0, at.y * 0.9)) * 0.4;
		float bloom = n2(vec2(side * 1.3 + 3.0, at.y * 1.1 + at.x * 0.3)) * 0.55 + n2(at.xz * 3.7 + at.y * 4.1) * 0.45;
		c *= mix(1.0, (0.62 + 0.76 * run) * (0.80 + 0.40 * n2(at.xz * 11.0 + at.y * 17.0)), rust * mix(0.5, 1.0, near_));
		c = mix(c, vec3(0.115, 0.046, 0.020) * (0.5 + run), rust * 0.75 * smoothstep(0.52, 0.72, bloom));
	} else if (kind > 5.5 && kind < 6.5) {
		glow = vec3(1.0, 0.72, 0.36) * 0.9 * night;
	}
	vec3 face = n * (dot(n, to) < 0.0 ? -1.0 : 1.0);
	vec3 up = sky_light * (0.55 + 0.45 * face.y);
	float high = max(at.y - street_at, 0.0);
	float pool = 0.35 + 0.95 * n2(at.xz * 0.055) * n2(at.xz * 0.021 + 7.0) * 2.0;                               // brighter here and there along a street
	vec3 low = street_light * street_much * night * pool * exp(-high / 5.5) * (0.55 + 0.45 * (1.0 - abs(face.y))) * 0.34;
	vec3 lit = up + low + sun_light * max(dot(face, normalize(sun_way)), 0.0) * (0.75 + 0.25 * n2(at.xz * 0.01));
	vec3 o = (c * lit * 1.9 + glow + wet * night) * exposure;
	o = mix(o, haze.rgb, 1.0 - exp(-max(d - 40.0, 0.0) * haze.a * mix(1.0, 0.55, smoothstep(0.0, 50.0, high))));
	o = o / (1.0 + max(o.r, max(o.g, o.b)) * 0.25);
	ALBEDO = clay > 1.5 ? vec3(exp(-d * 0.004)) : (clay > 0.5 ? vec3(0.2 + 0.6 * max(dot(face, normalize(vec3(0.4, 0.7, 0.5))), 0.0)) : pow(max(o, vec3(0.0)), vec3(1.0 / 2.2)));
}
