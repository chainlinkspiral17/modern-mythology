// life_bird.gdshader — birds going over, far off and dark against the sky (draft 1, 2026-12-25).
// One instance is one bird: its place in the flock; the clock carries it along and beats its wings.
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform float clock = 0.0;
uniform float tall = 720.0;
uniform vec4 haze = vec4(0.0);
uniform vec3 dark = vec3(0.085, 0.060, 0.085);
varying vec2 q;
varying flat vec4 look;                        // the wings: how high, how folded; a pixel across half the picture; strength

float h(float n) { return fract(sin(n * 78.233 + 1.7) * 43758.5453); }

void vertex() {
	float i = float(INSTANCE_ID);
	vec3 fly = INSTANCE_CUSTOM.xyz;       // metres a second
	float first = INSTANCE_CUSTOM.w;      // the clock when the flock is where the file says
	vec3 at = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz + fly * (clock - first);
	float s = length((MODEL_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz);
	at += vec3(sin(clock * 0.7 + i * 2.1), 0.6 * sin(clock * 0.9 + i * 1.3), sin(clock * 0.6 + i * 3.7)) * 0.8;
	vec3 eye = INV_VIEW_MATRIX[3].xyz;
	float d = distance(at, eye);
	float px = d * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * tall);
	float beat = clock * (5.2 + 1.3 * h(i)) + i * 1.9;
	float glide = smoothstep(0.62, 0.72, sin(clock * 0.55 + i * 2.7));      // now and then it holds them still
	float up = mix(sin(beat * 2.0), 0.35, glide);
	vec3 side = normalize(INV_VIEW_MATRIX[0].xyz);
	vec3 top = normalize(INV_VIEW_MATRIX[1].xyz);
	POSITION = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(at + side * VERTEX.x * s + top * VERTEX.y * s, 1.0));
	q = VERTEX.xy;
	look = vec4(up, 0.75 + 0.25 * up, px / s, 1.0);
}

void fragment() {
	float x = abs(q.x);
	float bend = look.x * 0.62;
	float y = q.y + 0.05 - (bend * (x - 0.42 * x * x * x) - 0.16 * smoothstep(0.35, 1.0, x));
	float thick = 0.10 * (1.0 - x * 0.75) + 0.10 * exp(-x * x * 70.0);
	float soft = max(look.z * 1.2, 0.03);
	float a = (1.0 - smoothstep(thick - soft * 0.5, thick + soft, abs(y))) * (1.0 - smoothstep(0.86 - soft, 0.92, x));
	ALBEDO = dark;
	ALPHA = a * 0.86;
}
