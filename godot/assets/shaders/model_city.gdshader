// model_city.gdshader — what is on Frasier's phone (vol 5 ch 0, draft 1,
// 2026-12-24): "a sequence of geometric shapes pulsed in slow rotation, blue
// and green and a color John had never seen on a screen before, a kind of
// luminous bruise … perhaps, a city seen from above … perhaps, a circuit".
shader_type spatial;
render_mode unshaded, depth_draw_always, cull_back, shadows_disabled, fog_disabled;

float h(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }

void fragment() {
	vec2 p = (UV - 0.5) * vec2(1.0, 2.0);
	float a = TIME * 0.16;
	p = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * p;
	vec3 c = vec3(0.004, 0.010, 0.030);
	for (int k = 0; k < 3; k++) {
		float grid = 5.0 + float(k) * 4.0;
		vec2 g = p * grid + float(k) * 3.7;
		vec2 cell = floor(g);
		vec2 f = abs(fract(g) - 0.5);
		float r = h(cell + float(k) * 9.0);
		float tall = 0.18 + 0.26 * r;
		float d = max(f.x, f.y * mix(1.0, 1.7, step(0.6, r)));
		float wall = smoothstep(0.045, 0.0, abs(d - tall));
		float fill = step(d, tall) * (0.10 + 0.25 * step(0.75, h(cell + 5.0)));
		float run = step(0.46, max(f.x, f.y)) * step(0.55, h(cell.yx + 2.0));          // streets, or traces
		float beat = 0.55 + 0.45 * sin(TIME * (0.7 + r) + r * 40.0);
		vec3 hue = r < 0.45 ? vec3(0.08, 0.40, 1.0) : (r < 0.82 ? vec3(0.05, 0.85, 0.45) : vec3(0.72, 0.16, 0.86));
		c += hue * (wall * 0.8 + fill + run * 0.35) * beat / (1.0 + float(k) * 0.7);
	}
	float ring = smoothstep(0.02, 0.0, abs(length(p) - fract(TIME * 0.12) * 1.2));
	c += vec3(0.62, 0.20, 0.80) * ring * 0.8;
	ALBEDO = c;
	ALPHA = 1.0;
}
