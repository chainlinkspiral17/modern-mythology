// surfel_packed.gdshader — the flat solid splats of surfel_splat.gdshader read
// from three small pictures instead of 64 bytes a splat (draft 1, 2026-12-24):
// place 16 bits an axis, facing 2 bytes, size 1, colour 3 = 12 bytes.
// Written by tools/splat/views_to_splat.py, loaded by SplatScene.load_walk.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;

uniform sampler2D where_xy : filter_nearest, repeat_disable;
uniform sampler2D where_z_facing : filter_nearest, repeat_disable;
uniform sampler2D paint_size : filter_nearest, repeat_disable;
uniform int row = 2048;
uniform vec3 low = vec3(0.0);
uniform vec3 span = vec3(1.0);
uniform float finest = 0.004;
uniform float swell = 1.0;
uniform float loose = 0.0;
uniform float clock = 0.0;
uniform vec3 eye = vec3(0.0);
uniform float form = 1.0;
uniform float form_from = 20.0;
uniform int clears = 0;                  // boxes nothing is painted in: a loose bit where somebody stands
uniform vec3 clear_low[6];
uniform vec3 clear_high[6];
varying vec2 q;
varying flat vec3 paint;

float hash(float n) { return fract(sin(n * 91.3458) * 47453.5453); }
float two(vec2 b) { return (floor(b.x * 255.0 + 0.5) * 256.0 + floor(b.y * 255.0 + 0.5)) / 65535.0; }

void vertex() {
	int i = INSTANCE_ID;
	float id = float(i);
	ivec2 at = ivec2(i % row, i / row);
	vec4 a = texelFetch(where_xy, at, 0);
	vec4 b = texelFetch(where_z_facing, at, 0);
	vec4 c = texelFetch(paint_size, at, 0);
	vec3 w = low + span * vec3(two(a.rg), two(a.ba), two(b.rg));
	vec2 o = b.ba * 2.0 - 1.0;
	vec3 n = vec3(o, 1.0 - abs(o.x) - abs(o.y));
	if (n.z < 0.0) {
		n.xy = (1.0 - abs(n.yx)) * vec2(n.x >= 0.0 ? 1.0 : -1.0, n.y >= 0.0 ? 1.0 : -1.0);
	}
	n = normalize(n);
	vec3 t = normalize(cross(n, abs(n.y) > 0.9 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 1.0, 0.0)));
	bool gone = false;
	for (int k = 0; k < clears; k++) {
		gone = gone || (all(greaterThan(w, clear_low[k])) && all(lessThan(w, clear_high[k])));
	}
	float size = finest * exp2(floor(c.a * 255.0 + 0.5) * 0.25);
	paint = c.rgb;
	q = VERTEX.xy;
	float d = distance(w, eye);
	float there = smoothstep(form_from + 0.8, form_from - 1.2, d + hash(id) * 1.5);
	float out_ = max(loose, (1.0 - there) * (1.0 - form));
	vec3 h = vec3(hash(id + 3.0), hash(id + 17.0), hash(id + 41.0)) - 0.5;
	w += (h * 1.4 + vec3(sin(clock * 0.4 + h.y * 12.0), sin(clock * 0.31 + h.x * 12.0) + 0.6, 0.0) * 0.25) * out_;
	size *= swell * mix(1.0, 0.35, clamp(out_, 0.0, 1.0));
	size = gone ? 0.0 : size;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w + (t * VERTEX.x + cross(n, t) * VERTEX.y) * size, 1.0);
}

void fragment() {
	if (dot(q, q) > 1.0) {
		discard;
	}
	ALBEDO = paint;
}
