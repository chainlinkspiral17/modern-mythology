// life_door.gdshader — a painted garage door that goes up (draft 1, 2026-12-26). The door is
// the painting's own, cut out and slid behind its lintel; under it lies what stands inside.
// PlaceLife.gd fills it ("doors" in a place's life file).
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform sampler2D door : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D inside : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float open = 0.0;
uniform float morning = 0.0;             // as relief.gdshader has it
uniform float lit = 0.0;                 // the lamp inside, which comes on as it starts

// the sun is up: a street that was painted just before it, a little later (1: the purple gone to gold)
vec3 later(vec3 c, float k) {
	float m = max(0.0, min(c.r, c.b) - c.g);
	c += m * k * vec3(0.10, 0.82, -0.30);
	c.g += max(0.0, c.r - c.g) * 0.13 * k;
	c *= 1.0 + k * vec3(0.42, 0.34, 0.10);
	c.b -= 0.55 * k * max(0.0, c.b - max(c.r, c.g));
	c = pow(max(c, vec3(0.0)), vec3(1.0 - 0.16 * k));
	return min(c, vec3(0.82)) + 0.18 * (1.0 - exp(-max(c - 0.82, vec3(0.0)) / 0.18));
}

void fragment() {
	float rim = 0.006;
	float foot = 1.0 - open;             // where the door's lower edge is
	vec3 d = texture(door, vec2(UV.x, clamp(UV.y + open, 0.0, 1.0))).rgb;
	d *= mix(1.0, 0.62, smoothstep(0.0, 1.0, open) * smoothstep(0.35, 0.0, UV.y));
	d = later(d, morning);
	vec3 i = texture(inside, UV).rgb * lit;
	i *= mix(0.35, 1.0, smoothstep(foot, foot + 0.10, UV.y));          // the door's own shade on what is behind it
	float under = smoothstep(foot - rim, foot + rim, UV.y);
	vec3 c = mix(d, i, under * step(0.001, open));
	c *= 1.0 - 0.55 * step(0.001, open) * smoothstep(0.018, 0.0, abs(UV.y - foot));       // its rubber lip
	vec2 e = min(UV, 1.0 - UV);
	ALBEDO = c;
	ALPHA = smoothstep(0.0, 0.012, min(e.x, e.y)) * step(0.001, open);
}
