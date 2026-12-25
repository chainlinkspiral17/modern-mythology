// life_glow.gdshader — a light a long way off: its point, and the wet air round it (draft 1, 2026-12-25)
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform float tall = 720.0;                // the picture's height in pixels
uniform vec4 haze = vec4(0.0);
varying vec2 q;
varying vec3 c;
varying float point_;

void vertex() {
	vec3 at = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float s = length(MODEL_MATRIX[0].xyz);
	vec3 v = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	float px = -v.z * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * tall);
	float r = max(s, px * 12.0);
	v *= 1.0 - min(0.02, 0.35 / max(length(v), 1.0));
	POSITION = PROJECTION_MATRIX * vec4(v + vec3(VERTEX.xy, 0.0) * r, 1.0);
	q = VERTEX.xy;
	point_ = max(0.09, 1.5 * px / r);       // never less than a pixel or two
	c = INSTANCE_CUSTOM.rgb * exp(-length(v) * haze.w) * step(0.1, -v.z);
}

void fragment() {
	float d = length(q);
	float core = exp(-d * d / (point_ * point_) * 1.1);
	float halo = pow(max(0.0, 1.0 - d), 3.0);
	ALBEDO = c * core * 1.3 + vec3(dot(c, vec3(0.34))) * core * core * 0.6 + c * halo * (0.28 + 0.8 * halo);
}
