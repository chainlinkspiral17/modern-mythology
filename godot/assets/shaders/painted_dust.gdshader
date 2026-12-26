// painted_dust.gdshader — dust in the lamplight of a painted room (draft 1, 2026-12-26).
// Andy: "maybe a bit more light hum and flicker, dust motes." Each speck is a small
// card that faces the lens, sinks and rises on the room's slow air, and shows only
// where a lamp's light falls on it.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform float clock = 0.0;
uniform vec3 low;
uniform vec3 high;
uniform vec4 lamp[4];                    // where (metres), how far its light reaches
uniform float level[4];
uniform int lamps = 0;
uniform vec3 warm = vec3(1.0, 0.72, 0.42);
uniform float much = 1.0;
varying float seen;

void vertex() {
	vec4 r = INSTANCE_CUSTOM;             // four numbers of its own
	vec3 wide = high - low;
	vec3 p = vec3(r.x, r.y, r.z) * wide;
	float t = clock * (0.6 + 0.8 * r.w);
	p += vec3(sin(t * 0.13 + r.z * 40.0) * 0.16 + t * 0.006 * (r.y - 0.4), sin(t * 0.21 + r.x * 50.0) * 0.07 - t * (0.004 + 0.006 * r.w), cos(t * 0.11 + r.y * 30.0) * 0.15);
	p = low + mod(p, wide);
	vec3 edge = smoothstep(vec3(0.0), vec3(0.12), (p - low) / wide) * smoothstep(vec3(0.0), vec3(0.12), (high - p) / wide);
	float lit = 0.0;
	for (int i = 0; i < lamps; i++) {
		float far = distance(p, lamp[i].xyz) / lamp[i].w;
		lit += level[i] * exp(-far * far * 2.2);
	}
	float turns = 0.55 + 0.45 * sin(t * (0.5 + r.x * 0.9) + r.y * 60.0);      // a flat speck, now edge on, now not
	seen = lit * turns * edge.x * edge.y * edge.z * (0.35 + 0.65 * r.w * r.w);
	vec4 c = VIEW_MATRIX * MODEL_MATRIX * vec4(p, 1.0);
	float size = mix(0.0011, 0.0030, r.w * r.w);
	seen *= smoothstep(0.35, 0.8, -c.z);
	size = max(size, -c.z * 0.00055);     // never finer than a dot of the picture
	c.xy += VERTEX.xy * size;
	POSITION = PROJECTION_MATRIX * c;
}

void fragment() {
	float d = length(UV - 0.5) * 2.0;
	ALBEDO = warm;
	ALPHA = seen * much * smoothstep(1.0, 0.1, d);
}
