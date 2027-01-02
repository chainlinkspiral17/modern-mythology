// real_grass.gdshader: grass as splats (draft 1, 2026-12-28): a tuft of blades each, dark at the foot, the dew on some tips.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
#include "res://assets/shaders/real_light.gdshaderinc"
#include "res://assets/shaders/real_splat.gdshaderinc"
uniform float dew = 1.0;                  // none of an evening
uniform float tall = 1.0;                 // below 1 the lawn has been mown
uniform vec3 blade = vec3(1.0);           // and its green, where the place wants another
varying vec3 paint;
void vertex() {
	int i = INSTANCE_ID + first;
	ivec2 t = ivec2(i % 2048, i / 2048);
	vec4 a = texelFetch(s0, t, 0);
	vec4 b = texelFetch(s1, t, 0);
	vec4 c = texelFetch(s2, t, 0);
	vec4 e = texelFetch(s3, t, 0);
	vec3 p = low + span * vec3(two(a.rg), two(a.ba), two(b.rg));
	float size = 0.004 * exp2(floor(c.a * 255.0 + 0.5) / 32.0) * grown(INSTANCE_ID) * stays(p);
	float turn = e.r * TAU;
	float cs = cos(turn);
	float sn = sin(turn);
	float up = UV.y;                           // 0 at the foot, 1 at the tip
	vec3 q = vec3(VERTEX.x * cs - VERTEX.z * sn, VERTEX.y, VERTEX.x * sn + VERTEX.z * cs) * size;
	q.y *= tall;
	bool drop = UV.y > 1.5;                    // a drop of dew, never smaller than the eye can find it
	float d0 = distance(p, CAMERA_POSITION_WORLD);
	float gust = sin(clock * 1.3 + p.x * 0.8 + p.z * 0.5) + 0.5 * sin(clock * 2.7 + p.x * 2.1);
	q.xz += vec2(0.10, 0.05) * gust * breeze * up * up * size;
	vec3 w = p + q;
	if (drop) {
		up = 1.0;
		float few = min(1.0, pow(8.0 / max(d0, 0.1), 1.3));             // farther off fewer show, each of them large enough to hold still; they shrink away, none goes out at once
		vec2 o = dew * UV2 * max(size * 0.036, d0 * 0.00085) * smoothstep(0.0, 0.10, few - 0.95 * fract(e.b * 53.7 + UV.x * 1.7)) * smoothstep(32.0, 20.0, d0);
		w += INV_VIEW_MATRIX[0].xyz * o.x + INV_VIEW_MATRIX[1].xyz * o.y;
	}
	float d = distance(w, CAMERA_POSITION_WORLD);
	float luck = fract(e.b * 7.3 + UV.x * 5.17);
	vec3 lit = (calm(c.rgb * c.rgb * 0.6) * dawn + e.g * e.g * 0.8 * vec3(0.62, 0.42, 0.13) * lamps) * mix(0.07, 1.35, up * up * 0.5 + up * 0.5) * mix(0.6, 3.4, luck * luck) * vec3(1.34, 1.42, 0.80);
	if (bulbs > 0) { lit += bulbs_on(w, vec3(0.0, 1.0, 0.0)) * vec3(0.105, 0.125, 0.050) * mix(0.15, 1.2, up) * mix(0.6, 1.8, luck); }
	lit *= blade;
	if (drop) {
		float shine_ = step(0.70, fract(e.b * 13.7 + UV.x * 3.1));
		lit = shine_ * mix(0.5, 2.3, fract(e.b * 31.1)) * (vec3(0.34, 0.28, 0.27) * (0.3 + 2.0 * dot(c.rgb * c.rgb * 0.6 * dawn, vec3(4.0))) + vec3(1.0, 0.60, 0.22) * e.g * e.g * 7.0 * lamps) + lit;
	}
	paint = clay > 1.5 ? depth_grey(d) : (clay > 0.5 ? vec3(pow(dot(c.rgb * c.rgb * 0.6, vec3(0.33)) * 9.0 * mix(0.3, 1.2, up) * dawn + e.g * e.g * 1.5, 0.4545)) : shown(lit, d));
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}
void fragment() { ALBEDO = paint; }
