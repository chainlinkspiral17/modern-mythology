// minter_feedback.gdshader · THE LIGHT SYNTH · the trail (2026-12-19)
// ════════════════════════════════════════════════════════════════
// The music player's visualizer (scenes/menu/MusicVisualizer.gd) runs
// two SubViewports ping-pong, the way TripSync's feedback does. Each
// frame the write buffer draws this full-rect pass first — the last
// frame RE-PROJECTED (scaled about `center`, spun, drifted, warped),
// hue-rotated a step and decayed — and then the pen draws the new
// light over it. Light leaves a coloured wake: the Minter register.
//
// The motion rule (_PSYCHEDELIC_DESIGN_BIBLE rule 0) holds here too:
// every rate is per-second × delta in the script and none of them is
// touched by the beat. The beat makes new light; it never moves the
// frame. Mesa-safe: one sampler, floats, no loops.
// ════════════════════════════════════════════════════════════════
shader_type canvas_item;
render_mode blend_disabled, unshaded;

uniform sampler2D prev : filter_linear, repeat_disable;
uniform float decay : hint_range(0.0, 1.0) = 0.95;   // per-frame survival
uniform vec2 zoom = vec2(0.0);       // per-frame; + = the trail grows outward
uniform float spin = 0.0;            // radians per frame
uniform vec2 drift = vec2(0.0);      // uv per frame (the trail moves BY this)
uniform vec2 center = vec2(0.5);     // uv the trail grows from and spins about
uniform float aspect = 2.5;
uniform float hue_step = 0.0;        // radians of hue per frame
uniform float warp = 0.0;            // heat shimmer, uv per frame
uniform float warp_t = 0.0;
uniform float fold = 0.0;            // 1 = the trail folds left onto right (bilateral)
uniform float desat = 0.0;           // per frame: the trail greys as it ages (a ghost, not a rainbow)

vec3 hue_rot(vec3 c, float a) {
	const vec3 k = vec3(0.57735);
	float ca = cos(a);
	return c * ca + cross(k, c) * sin(a) + k * dot(k, c) * (1.0 - ca);
}

void fragment() {
	vec2 p = UV - center;
	p.x *= aspect;
	float c = cos(spin);
	float s = sin(spin);
	p = vec2(c * p.x + s * p.y, -s * p.x + c * p.y);
	p /= (vec2(1.0) + zoom);
	p += warp * vec2(sin(p.y * 11.0 + warp_t), cos(p.x * 9.0 - warp_t * 1.3));
	p.x /= aspect;
	vec2 uv = p + center - drift;
	if (fold > 0.5) {
		uv.x = 0.5 - abs(uv.x - 0.5);
	}
	vec3 col = vec3(0.0);
	if (uv.x >= 0.0 && uv.x <= 1.0 && uv.y >= 0.0 && uv.y <= 1.0) {
		col = texture(prev, uv).rgb;
	}
	col = max(hue_rot(col, hue_step), vec3(0.0)) * decay;
	col = mix(col, vec3(dot(col, vec3(0.299, 0.587, 0.114))), clamp(desat, 0.0, 1.0));
	COLOR = vec4(col, 1.0);
}
