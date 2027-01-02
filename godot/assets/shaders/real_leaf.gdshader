// real_leaf.gdshader: leaves as splats (draft 1, 2026-12-28): each a small painted dab standing in the crown, folded a little, stirring in the air. Solid, so that near ones hide far ones.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
#include "res://assets/shaders/real_light.gdshaderinc"
#include "res://assets/shaders/real_splat.gdshaderinc"
varying flat vec3 paint;
varying flat float glint;
uniform float sprig = 0.0;                 // 1: what is near is not one dab but a twig of five leaves, cut out of it; farther off it closes to the dab again
varying vec2 lay;
varying flat float near_;
varying flat float own_;
void vertex() {
	int i = INSTANCE_ID + first;
	ivec2 t = ivec2(i % 2048, i / 2048);
	vec4 a = texelFetch(s0, t, 0);
	vec4 b = texelFetch(s1, t, 0);
	vec4 c = texelFetch(s2, t, 0);
	vec4 e = texelFetch(s3, t, 0);
	vec3 p = low + span * vec3(two(a.rg), two(a.ba), two(b.rg));
	vec3 n = unfold(b.ba);
	float size = 0.004 * exp2(floor(c.a * 255.0 + 0.5) / 32.0) * grown(INSTANCE_ID) * stays(p);
	int sort = int(e.a * 255.0 + 0.5);                                 // 3: fallen leaves; 8 and more: petals
	bool fallen = sort == 3;
	bool petal = sort > 7;
	bool strand = sort == 4;                                           // moss, reeds: long and narrow
	if (fallen) { size *= 0.66; }
	lay = VERTEX.xy;
	own_ = e.b;
	near_ = 0.0;
	if (sprig > 0.0 && !fallen && !petal && !strand) {
		near_ = sprig * smoothstep(9.0, 26.0, size * PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y / max(distance(p, CAMERA_POSITION_WORLD), 0.1));
		size *= 1.0 + 0.42 * near_;
	}
	float turn = e.r * TAU;
	float gust = sin(clock * 0.9 + p.x * 0.35 + p.z * 0.22) * 0.5 + sin(clock * 2.1 + p.x * 1.1 - p.y * 0.8) * 0.3;
	p += vec3(0.030, 0.008, 0.018) * gust * breeze * smoothstep(1.5, 5.0, p.y);
	if (strand) { p += vec3(0.05, 0.0, 0.03) * sin(clock * 0.7 + p.x * 1.3 + p.z * 0.9 + p.y * 0.35) * breeze; }
	turn += sin(clock * (2.0 + 3.0 * e.b) + e.b * 40.0) * 0.16 * breeze;
	vec3 s = normalize(cross(n, abs(n.y) > 0.95 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 1.0, 0.0)));
	vec3 l = cross(n, s);
	vec3 along = s * cos(turn) + l * sin(turn);
	vec3 across = cross(n, along);
	vec3 w = p + (along * VERTEX.x + across * VERTEX.y * (strand ? 0.30 : 1.0) + n * VERTEX.z) * size;
	float d = distance(w, CAMERA_POSITION_WORLD);
	vec3 sky_ = calm(c.rgb * c.rgb * 0.6);
	vec3 to = normalize(CAMERA_POSITION_WORLD - w);
	float edge = pow(1.0 - abs(dot(n, to)), 3.0);
	float open_ = clamp(dot(c.rgb * c.rgb, vec3(0.33)) * 26.0, 0.0, 1.0);
	float through = pow(max(dot(-to, sun_way), 0.0), 3.0);              // the low sun behind a leaf shines through it, in front of one glances off
	float high = smoothstep(1.6, 5.5, p.y);
	vec3 lamp_ = e.g * e.g * 0.8 * vec3(1.0, 0.60, 0.20) * lamps;
	vec3 lit = sky_ * dawn * mix(1.5, 3.4, e.b * e.b) * mix(vec3(0.74, 1.10, 1.02), vec3(1.10, 1.02, 0.80), step(0.70, e.b)) + lamp_ * 2.1;
	lit += sun_light * vec3(0.80, 1.0, 0.62) * sun * (risen > 0.5 ? 0.085 : 1.0) * high * open_ * (0.42 * max(dot(n, sun_way), 0.0) * step(0.30, e.b) + 0.55 * through * step(0.45, e.b) + 0.09 * step(0.86, e.b)) * 0.8;
	lit += vec3(0.30, 0.24, 0.30) * dawn * open_ * (0.22 * step(0.72, e.b) + 0.05) * edge;
	lit += vec3(1.0, 0.55, 0.18) * e.g * e.g * lamps * smoothstep(0.55, 0.9, e.b) * 1.5;
	if (bulbs > 0) { lit += bulbs_on(p, n) * vec3(0.075, 0.120, 0.045) * mix(0.6, 1.6, e.b); }
	if (petal) {                                                       // a petal keeps its own color, by daylight and by lamplight; it does not shine through or turn green
		vec3 hue = c.rgb * c.rgb / max(dot(c.rgb * c.rgb, vec3(0.3, 0.6, 0.1)), 1e-4);
		vec3 own = c.rgb * c.rgb * 0.6;
		own = mix(vec3(dot(own, vec3(0.3, 0.6, 0.1))), own, 0.80);         // dawn takes some of the color
		hue = mix(vec3(1.0), hue, 0.80);
		lit = own * dawn * mix(1.1, 2.1, e.b) + e.g * e.g * 0.8 * vec3(1.0, 0.66, 0.36) * min(hue, vec3(3.0)) * lamps * 1.5;
	}
	if (fallen) { lit = (sky_ * dawn * 1.5 + lamp_) * vec3(0.92, 0.62, 0.42) * mix(0.35, 1.3, e.b); }      // fallen: brown, wet, no light through them
	paint = clay > 1.5 ? depth_grey(d) : (clay > 0.5 ? vec3(pow(dot(c.rgb * c.rgb * 0.6, vec3(0.33)) * 9.0 * dawn + e.g * e.g * 2.0, 0.4545)) : shown(lit, d));
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}
// a leaf of the twig: where it is joined, which way it goes, how long: over 0 inside it, 1 along its middle
vec2 blade(vec2 p, vec2 from, float way, float l, float w) {
	vec2 d = vec2(cos(way), sin(way));
	vec2 q = vec2(dot(p - from, d), dot(p - from, vec2(-d.y, d.x)));
	float t = q.x / l;
	float half_ = w * sqrt(max(t, 0.0)) * (1.0 - t) * 2.6;
	return vec2(t > 0.0 && t < 1.0 ? half_ - abs(q.y) : -1.0, abs(q.y) / max(half_, 0.001));
}
void fragment() {
	vec3 c = paint;
	if (near_ > 0.01) {
		float best = -1.0;
		float tone = 1.0;
		float j = (own_ - 0.5) * 0.5;
		for (int k = 0; k < 5; k++) {
			float f = float(k);
			vec2 b = k == 4 ? blade(lay, vec2(0.10, 0.0), j * 0.3, 0.86, 0.20) : blade(lay, vec2(-0.86 + 0.30 * f, 0.0), (k % 2 == 0 ? 1.0 : -1.0) * (0.72 - 0.06 * f) + j, 0.56 + 0.05 * f, 0.155);
			if (b.x > best) {
				best = b.x;
				tone = (0.72 + 0.56 * fract(own_ * 37.0 + f * 0.618)) * mix(1.22, 0.94, smoothstep(0.0, 0.22, b.y));
			}
		}
		best = max(best, (0.022 - abs(lay.y)) * step(lay.x, 0.2));
		if (best < -0.55 * (1.0 - near_)) { discard; }
		c = clamp(c * mix(1.0, tone, near_), 0.0, 1.0);
	}
	ALBEDO = c;
}
