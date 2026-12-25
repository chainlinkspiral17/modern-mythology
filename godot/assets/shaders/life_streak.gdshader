// life_streak.gdshader — a light lying in moving water, or on a wet street, towards whoever looks (draft 1, 2026-12-25)
// An instance is the light itself; custom: its colour, and the height of what mirrors it.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform float clock = 0.0;
uniform vec4 haze = vec4(0.0);
varying vec2 q;
varying vec3 c;
varying vec3 at;
varying float t_;
varying flat float mid;
varying flat float street;

void vertex() {
	vec3 l = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float plane = INSTANCE_CUSTOM.w;
	vec3 e = INV_VIEW_MATRIX[3].xyz;
	float up = max(l.y - plane, 0.05);
	float he = max(e.y - plane, 0.05);
	mid = up / (up + he);                  // where a still water would show it, from the light to the eye
	street = step(-1.0, plane);
	float t = mix(mid * 0.30, min(mid + (1.0 - mid) * 0.62, 0.97), VERTEX.y * 0.5 + 0.5);
	vec2 g = mix(l.xz, e.xz, t);
	vec2 along = e.xz - l.xz;
	float far = length(along);
	along /= max(far, 0.01);
	float wide = 0.010 * far * (1.0 - t) + 0.12;
	vec3 p = vec3(g.x - along.y * VERTEX.x * wide, plane + 0.03, g.y + along.x * VERTEX.x * wide);
	at = p;
	t_ = t;
	vec3 v = (VIEW_MATRIX * vec4(p, 1.0)).xyz * 0.988;
	POSITION = PROJECTION_MATRIX * vec4(v, 1.0);
	q = VERTEX.xy;
	c = INSTANCE_CUSTOM.rgb * exp(-far * haze.w) * step(1.0, far);
}

void fragment() {
	float near = length((INV_VIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz - at);
	float k = 9.0 / max(near, 4.0);        // the waves one can still tell apart from here
	float w = sin(dot(at.xz, vec2(1.9, 3.1)) * k + clock * 1.3) + sin(dot(at.xz, vec2(-2.7, 2.2)) * k * 1.37 - clock * 1.7) * 0.8 + sin(dot(at.xz, vec2(4.4, -1.3)) * k * 2.1 + clock * 2.3) * 0.6;
	float broken = mix(smoothstep(-0.2, 1.5, w), 0.55 + 0.15 * w, street * 0.6);
	float x = q.x + 0.35 * sin(w * 1.7 + clock * 0.6) * (1.0 - street);
	float side = exp(-x * x * 3.2);
	float len = exp(-pow(log(max(t_, 0.01) / mid) * (t_ < mid ? 1.7 : 1.35), 2.0) * 1.6);
	ALBEDO = c * side * len * broken * 0.5;
}
