// life_rain.gdshader — rain falling at three depths, bright where it crosses a lamp (draft 1, 2026-12-25)
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform float clock = 0.0;
uniform float much = 1.0;
uniform vec3 wind = vec3(0.5, 0.0, 0.2);
uniform float tall = 720.0;                // the picture's height in pixels
uniform vec4 haze = vec4(0.0);
uniform vec4 lamp[14];                    // where, and how far its light carries
uniform vec3 glow[14];
uniform int lamps = 0;
uniform vec3 dry_lo = vec3(999.0);        // no rain in here
uniform vec3 dry_hi = vec3(-999.0);
uniform float river = -2.5;
varying vec2 q;
varying vec3 light_;

float h(float n) { return fract(sin(n * 91.3458) * 47453.5453); }

void vertex() {
	float i = float(INSTANCE_ID);
	float deep = INSTANCE_CUSTOM.x;       // 0 near, 1 between, 2 far
	vec3 span = deep < 0.5 ? vec3(15.0, 8.0, 15.0) : (deep < 1.5 ? vec3(44.0, 15.0, 44.0) : vec3(120.0, 30.0, 120.0));
	vec3 fall = vec3(wind.x, -7.4 - 1.8 * h(i + 5.0), wind.z);
	vec3 eye = INV_VIEW_MATRIX[3].xyz;
	vec3 low = eye - span * 0.5;
	vec3 p = low + mod(vec3(h(i + 1.0), h(i + 31.0), h(i + 71.0)) * span + fall * clock - low, span);
	vec3 v = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
	float far = -v.z;
	float px = far * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * tall);
	vec3 along = normalize(mat3(VIEW_MATRIX) * fall);
	vec3 side = normalize(cross(along, v));
	float wide = max(0.0014, px * 0.72);
	float from_ = deep < 0.5 ? 1.0 : (deep < 1.5 ? 6.0 : 18.0);
	float to_ = deep < 0.5 ? 7.4 : (deep < 1.5 ? 22.0 : 58.0);
	float on = smoothstep(from_, from_ * 1.7, far) * (1.0 - smoothstep(to_ * 0.7, to_, far)) * step(h(i + 13.0), much);
	bool in_dry = all(greaterThan(p, dry_lo)) && all(lessThan(p, dry_hi));
	on *= in_dry || p.y < river ? 0.0 : 1.0;
	vec3 lit = vec3(0.46, 0.43, 0.44);
	for (int j = 0; j < lamps; j++) {
		vec3 g = p - lamp[j].xyz;
		float r2 = dot(g, g) / (lamp[j].w * lamp[j].w);
		lit += glow[j] * 1.15 / (0.10 + 6.0 * r2) * exp(-r2 * 0.55);
	}
	light_ = lit * on * min(1.0, 0.0011 / wide * (deep < 0.5 ? 1.5 : 2.6)) * (0.35 + 0.65 * h(i + 9.0)) * exp(-far * haze.w);
	q = VERTEX.xy;
	float long_ = deep < 0.5 ? 0.075 : (deep < 1.5 ? 0.11 : 0.20);
	POSITION = on > 0.0 ? PROJECTION_MATRIX * vec4(v + side * VERTEX.x * wide + along * VERTEX.y * long_, 1.0) : vec4(2.0, 2.0, 2.0, 1.0);
}

void fragment() {
	ALBEDO = min(light_, vec3(1.6)) * (1.0 - q.x * q.x) * smoothstep(1.0, 0.1, abs(q.y)) * 0.75;
}
