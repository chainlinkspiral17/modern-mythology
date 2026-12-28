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
			float hot = smoothstep(0.42, 0.80, c.g) * smoothstep(0.02, 0.25, c.r - c.b);   // the lamps and lit rooms, not the red of the sky
			c = mix(vec3(dot(c, vec3(0.3, 0.55, 0.15))) * vec3(1.05, 0.90, 1.05), c, 0.35 + 0.65 * hot) * 0.75 + vec3(1.0, 0.36, 0.085) * 62.0 * hot;      // a lamp is far brighter than the screen can say
			sum += c * w;
			all += w;
		}
		COLOR = vec4(pow(min(sum / all / 30.0, vec3(1.0)), vec3(1.0 / 2.2)), 1.0);
	} else {
		for (int i = -20; i <= 20; i++) {
			float t = float(i) / 20.0;
			float gap = 0.15 + 1.7 * abs(t);
			t = t * (0.15 + 0.85 * abs(t));
			float w = gap / (1.0 + t * t * 16.0);
			sum += pow(texture(from, vec2(UV.x + 0.0006 * sin(float(i) * 2.4), clamp(UV.y + t * 0.62, 0.002, 0.998))).rgb, vec3(2.2)) * w;
			all += w;
		}
		COLOR = vec4(pow(min(sum / all, vec3(1.0)), vec3(1.0 / 2.2)), 1.0);       // what comes out is a quarter of the light
	}
}
