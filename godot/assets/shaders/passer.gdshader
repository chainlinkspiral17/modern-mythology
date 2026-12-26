shader_type spatial;
// somebody going by on the far side of a frosted pane (StagePasser.gd): a soft
// dark shape, head to waist, broken up by the pattern of the glass
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
uniform vec4 pane;                      // x0, y0, x1, y1 in the room
uniform float where = 0.0;              // how far along x their middle is
uniform float bob = 0.0;
uniform float tall = 1.70;
uniform float soft = 0.045;
uniform float dark = 0.80;
uniform vec3 tint = vec3(0.10, 0.008, 0.004);
varying vec3 at;
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float grain(vec2 p) { return fract(sin(dot(floor(p), vec2(127.1, 311.7))) * 43758.5453); }
float waves(vec2 p) {
	vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(grain(p), grain(p + vec2(1, 0)), f.x), mix(grain(p + vec2(0, 1)), grain(p + vec2(1, 1)), f.x), f.y);
}
float ball(vec2 p, vec2 r) { return (length(p / r) - 1.0) * min(r.x, r.y); }
void fragment() {
	vec2 p = at.xy + 0.022 * (vec2(waves(at.xy * 46.0), waves(at.xy * 46.0 + 19.0)) - 0.5) + 0.010 * (vec2(waves(at.xy * 130.0), waves(at.xy * 130.0 + 7.0)) - 0.5);
	vec2 q = p - vec2(where, tall + bob);
	float d = ball(q - vec2(0.012, -0.12), vec2(0.082, 0.118));                 // the head, seen from the side
	d = min(d, ball(q - vec2(0.0, -0.27), vec2(0.055, 0.09)));
	d = min(d, ball(q - vec2(-0.005, -0.56), vec2(0.135, 0.26)));               // shoulder and chest
	d = min(d, ball(q - vec2(-0.01, -0.95), vec2(0.125, 0.40)));
	float in_it = 1.0 - smoothstep(-soft, soft, d);
	float edge = smoothstep(pane.x, pane.x + 0.012, at.x) * smoothstep(pane.z, pane.z - 0.012, at.x) * smoothstep(pane.y, pane.y + 0.012, at.y) * smoothstep(pane.w, pane.w - 0.012, at.y);
	ALBEDO = tint;
	ALPHA = in_it * edge * dark;
}
