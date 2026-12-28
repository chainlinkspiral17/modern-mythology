// real_soften.gdshader: the road's mirror, drawn out up and down as wet asphalt does it (draft 1, 2026-12-28). Twice: a little, evenly; then far, with a long thin tail.
shader_type canvas_item;
uniform sampler2D from : filter_linear, repeat_disable;
uniform bool tail = false;
void fragment() {
	vec3 sum = vec3(0.0);
	float all = 0.0;
	if (!tail) {
		for (int i = -10; i <= 10; i++) {
			float t = float(i) / 10.0;
			float w = 1.0 - 0.6 * t * t;
			vec3 c = pow(texture(from, vec2(UV.x, clamp(UV.y + t * 0.045, 0.002, 0.998))).rgb, vec3(2.2));
			c *= 1.0 + 26.0 * smoothstep(0.62, 1.0, max(c.r, c.g));      // a lamp is far brighter than the screen can say
			sum += c * w;
			all += w;
		}
		COLOR = vec4(pow(min(sum / all / 8.0, vec3(1.0)), vec3(1.0 / 2.2)), 1.0);
	} else {
		for (int i = -20; i <= 20; i++) {
			float t = float(i) / 20.0;
			float gap = 0.15 + 1.7 * abs(t);
			t = t * (0.15 + 0.85 * abs(t));
			float w = gap / (1.0 + t * t * 26.0);
			sum += pow(texture(from, vec2(UV.x + 0.0006 * sin(float(i) * 2.4), clamp(UV.y + t * 0.62, 0.002, 0.998))).rgb, vec3(2.2)) * w;
			all += w;
		}
		COLOR = vec4(pow(min(sum / all * 2.0, vec3(1.0)), vec3(1.0 / 2.2)), 1.0);       // what comes out is a quarter of the light
	}
}
