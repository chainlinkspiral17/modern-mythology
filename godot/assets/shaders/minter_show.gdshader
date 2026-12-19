// minter_show.gdshader · THE LIGHT SYNTH · the glass (2026-12-19)
// Shows the visualizer's feedback buffer with a soft bloom: eight taps
// on a ring of `radius` pixels, added back over the sharp picture, so a
// line reads as light rather than as ink. Mesa-safe: no loops.
shader_type canvas_item;
render_mode unshaded;

uniform float glow : hint_range(0.0, 2.0) = 0.7;
uniform float radius = 3.0;
uniform vec2 px = vec2(0.002, 0.004);   // one buffer pixel in uv
varying vec4 v_mod;                      // the node's modulate, carried (a faded card fades the glass)

void vertex() {
	v_mod = COLOR;
}

void fragment() {
	vec3 c = texture(TEXTURE, UV).rgb;
	vec2 r = px * radius;
	vec3 b = texture(TEXTURE, UV + vec2(r.x, 0.0)).rgb
		+ texture(TEXTURE, UV - vec2(r.x, 0.0)).rgb
		+ texture(TEXTURE, UV + vec2(0.0, r.y)).rgb
		+ texture(TEXTURE, UV - vec2(0.0, r.y)).rgb
		+ texture(TEXTURE, UV + r * 0.7071).rgb
		+ texture(TEXTURE, UV - r * 0.7071).rgb
		+ texture(TEXTURE, UV + vec2(r.x, -r.y) * 0.7071).rgb
		+ texture(TEXTURE, UV + vec2(-r.x, r.y) * 0.7071).rgb;
	COLOR = vec4(c + b * (glow / 8.0), 1.0) * v_mod;
}
