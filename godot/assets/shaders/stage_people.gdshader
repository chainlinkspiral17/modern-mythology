// stage_people.gdshader — the drawn look of the portraits, on people standing
// in a splat (draft 1, 2026-12-24). Andy: "Characters should also have the
// graphic novel filter as they do in the visual novel."
//
// The same painted hero as portrait_demon_static.gdshader's `look` path: washes,
// pigment, paper, pencil, a light hatch. There a figure has a picture to
// itself; here it stands behind counters in a picture that is painted already.
// SplatStage marks its pixels in the alpha (0 the place, 1 a person or what
// they hold), and only those are gone over. The place passes through.
shader_type canvas_item;

#include "res://assets/shaders/watercolor.gdshaderinc"

uniform float look : hint_range(0.0, 1.0) = 0.7;
uniform float reach : hint_range(0.2, 3.0) = 1.0;       // the brush, in pixels of a face as big as a portrait's: a small face gets a finer one
uniform float look_contrast = 1.06;
uniform float look_sat = 1.10;
uniform float look_temp = 0.0;
uniform float look_wash = 0.55;
uniform float look_cel = 0.10;
uniform float look_bands = 6.0;
uniform float look_matte = 0.85;
uniform float look_ink = 0.20;
uniform float look_ink_thr = 0.34;
uniform float look_hatch = 0.06;
uniform float look_paper = 0.80;
uniform float look_bleed = 0.30;
uniform float look_wobble = 0.6;
uniform float look_crush = 0.25;
uniform float look_pigment = 0.30;
uniform vec4 look_shadow : source_color = vec4(0.10, 0.09, 0.14, 1.0);
uniform float show_mask = 0.0;
uniform float over = 1.0;                                  // the picture before a cut, going

void fragment() {
	vec2 px = TEXTURE_PIXEL_SIZE * reach;
	vec4 plain = texture(TEXTURE, UV);
	float amax = plain.a;
	float amin = plain.a;
	for (int i = 0; i < 8; i++) {
		float ang = float(i) * 0.785398;
		float sa = texture(TEXTURE, UV + vec2(cos(ang), sin(ang)) * px * 2.5).a;
		amax = max(amax, sa);
		amin = min(amin, sa);
	}
	if (show_mask > 0.5) {
		COLOR = vec4(vec3(plain.a), 1.0);
	} else if (amax < 0.02 || look < 0.001) {
		COLOR = vec4(plain.rgb, 1.0);
	} else {
		vec2 U = UV * vec2(TEXTURE_PIXEL_SIZE.y / TEXTURE_PIXEL_SIZE.x, 1.0);      // square, so the paper's tooth is
		vec2 P = UV / px;
		vec2 wob = (vec2(wc_vnoise(U * 40.0), wc_vnoise(U * 39.0 + 7.3)) - 0.5) * px * 3.0 * look_wobble * look;
		vec2 uv = UV + wob;
		vec4 base = texture(TEXTURE, uv);
		float e = wc_edge(TEXTURE, uv, px * 1.6) * 0.55 / (0.12 + wc_luma(wc_ring(TEXTURE, uv, px, 7.0)));
		float border = smoothstep(0.08, 0.5, e);
		vec2 drift = (vec2(wc_fbm(U * 72.0), wc_fbm(U * 72.0 + 9.0)) - 0.5) * px * 10.0 * look_bleed * border * look;
		vec4 k = wc_kuwahara(TEXTURE, uv + drift, px, mix(2.0, 6.5, look_wash));
		vec3 col = mix(base.a > 0.5 ? base.rgb : k.rgb, k.rgb, look_wash * look);
		float lum = wc_luma(col);
		col *= mix(1.0, (lum - max(lum - 0.60, 0.0) * 0.75) / max(lum, 1e-3), look_matte * look);
		lum = wc_luma(col);
		float bl = sqrt(lum) * look_bands;          // even steps to the eye: a dark face doesn't break at one hard edge
		float q = (floor(bl) + smoothstep(0.12, 0.88, fract(bl))) / look_bands;
		col *= mix(1.0, q * q / max(lum, 1e-3), look_cel * look);
		col.r += look_temp * 0.10 * look;
		col.b -= look_temp * 0.10 * look;
		lum = wc_luma(col);
		col = mix(vec3(lum), col, mix(1.0, look_sat, look));
		col = (col - 0.5) * mix(1.0, look_contrast, look) + 0.5;
		col = mix(col, col * 0.6 + look_shadow.rgb * 0.4, (1.0 - smoothstep(0.0, 0.35, lum)) * 0.5 * look_crush * look);
		float g_blotch = wc_fbm(U * 9.0 + 1.3);
		float g_tooth = wc_fbm(U * 112.0 + 2.0);
		col = wc_pigment(col, 1.0 + (g_blotch - 0.5) * 0.7 * look_pigment * look + (g_tooth - 0.5) * 0.45 * look_paper * look);
		float sil = smoothstep(0.15, 0.6, amax - amin);
		float rim_w = max(smoothstep(0.06, 0.45, e), sil * 0.8) * (0.7 + 0.6 * g_tooth);
		col = wc_pigment(col, 1.0 + 0.5 * rim_w * look_pigment * look);
		float hi = smoothstep(0.70, 0.95, wc_luma(base.rgb));
		col = mix(col, vec3(0.96, 0.94, 0.90), hi * smoothstep(0.30, 0.70, g_tooth) * 0.10 * look);
		col *= mix(1.0, 0.93 + 0.12 * g_tooth, look_paper * look);
		// the pencil: thin and broken, over the folds and round the figure
		float line = smoothstep(look_ink_thr, look_ink_thr + 0.25, e);
		line = max(line, sil * 0.7);
		line *= 0.35 + 0.9 * smoothstep(0.30, 0.65, wc_vnoise(P * 0.07));
		vec3 graphite = mix(col * 0.5, look_shadow.rgb * 0.6 + vec3(0.04), 0.5);
		col = mix(col, graphite, clamp(line, 0.0, 1.0) * look_ink * look);
		float h1 = smoothstep(0.80, 0.97, abs(fract((P.x + P.y) / 7.0) - 0.5) * 2.0);
		float hatch = h1 * (1.0 - smoothstep(0.16, 0.34, wc_luma(col))) * smoothstep(0.3, 0.6, wc_vnoise(P * 0.03 + 11.0));
		col = mix(col, graphite, hatch * 0.45 * look_hatch * look);
		// the edge of the figure goes a little ragged into the painted room
		float edge = clamp((1.0 - amin) * amax, 0.0, 1.0);
		float a = clamp(texture(TEXTURE, uv).a + (g_tooth - 0.5) * 1.2 * look_bleed * look * edge, 0.0, 1.0);
		COLOR = vec4(mix(plain.a > 0.5 ? k.rgb : plain.rgb, clamp(col, 0.0, 1.0), a), 1.0);
	}
	COLOR.a = over;
}
