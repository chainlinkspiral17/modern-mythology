// life_road.gdshader — a wet road laid through where the set's own lies under the grass: what the cars drive on (draft 1, 2026-12-25)
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform vec4 haze = vec4(0.0);
uniform float dusk = 0.0;                  // as on the paint (laid_paint.gdshader)
uniform float clock = 0.0;
varying vec3 at;
varying vec2 q;                            // metres along it, and across from the middle; the tarmac ends at UV2.x
varying float half_;
varying float ends;

float h1(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	q = UV;
	half_ = UV2.x;
	ends = UV2.y;
	vec3 v = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * vec4(v * (1.0 - min(0.004, 0.10 / max(length(v), 1.0))), 1.0);      // a hand nearer than the ground it lies on
}

void fragment() {
	vec3 to = CAMERA_POSITION_WORLD - at;
	float far = length(to);
	float up = to.y / far;
	float px = fwidth(q.x) + 0.001;        // fine grain goes where a pixel is wider than it
	float fine = exp(-px * 0.7);
	float rough = n2(q * vec2(0.35, 1.6)) * 0.55 + n2(q * vec2(1.7, 4.0) + 9.0) * 0.45 * fine;
	vec3 c = mix(vec3(0.112, 0.068, 0.042), vec3(0.262, 0.168, 0.108), rough);
	float crack = 1.0 - smoothstep(0.0, 0.055, abs(n2(q * vec2(0.22, 0.75) + 3.0) - 0.5));
	c *= 1.0 - 0.55 * crack * fine;
	float pool = smoothstep(0.50, 0.66, n2(q * vec2(0.075, 0.42) + 31.0) + 0.16 * (n2(q * vec2(0.6, 2.4)) - 0.5));
	float low = pow(1.0 - clamp(up, 0.0, 1.0), 7.0);
	float dab = 0.55 + 0.9 * n2(q * vec2(0.5, 5.5) + 70.0);                                            // laid on in strokes, as the paint round it
	c += vec3(0.50, 0.285, 0.140) * low * dab * mix(0.16, 0.92, pool);                                 // what the wet gives back of the sky
	float dash = step(fract(q.x / 12.0), 0.42) * (smoothstep(0.16, 0.08, abs(abs(q.y) - 0.16)));
	c = mix(c, vec3(0.50, 0.31, 0.10), dash * 0.62 * smoothstep(0.15, 0.55, rough) * exp(-far * 0.012));
	float edge = abs(q.y) - half_;
	float ragged = (n2(vec2(q.x * 0.8, sign(q.y) * 7.0)) - 0.5) * 0.7;
	vec3 grass = mix(vec3(0.075, 0.058, 0.026), vec3(0.150, 0.104, 0.046), n2(q * vec2(2.3, 3.1)));
	c = mix(c, grass, smoothstep(-0.25, 0.10, edge + ragged));
	c = mix(c, haze.rgb, 1.0 - exp(-far * haze.a));
	c = mix(c, c * vec3(0.46, 0.52, 0.70), dusk);
	ALBEDO = c;
	ALPHA = (1.0 - smoothstep(0.35, 1.25, edge + ragged)) * smoothstep(0.0, 1.0, ends + (n2(q * 0.7) - 0.5) * 0.4);
}
