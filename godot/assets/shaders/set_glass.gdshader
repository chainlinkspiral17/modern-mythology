// set_glass.gdshader — cut glass on a set built from its own shapes (SplatScene "glass", draft 1, 2026-12-30): next to nothing where one looks through it,
// light along its rim and its cuts, and the lamps of the room in it.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, blend_add, depth_draw_never;

uniform bool whole = false;       // (painted_set.gdshader)
uniform int shines = 0;
uniform vec4 shine_at[12];
uniform vec3 shine_colour[12];
uniform vec3 air = vec3(0.055, 0.032, 0.014);      // what the room throws back at a slant
varying vec3 at;
varying vec3 faces;
varying vec2 polish;

void vertex() {
	at = VERTEX;
	vec2 o = CUSTOM0.xy * 2.0 - 1.0;
	faces = vec3(o, 1.0 - abs(o.x) - abs(o.y));
	if (faces.z < 0.0) {
		faces.xy = (1.0 - abs(faces.yx)) * vec2(faces.x < 0.0 ? -1.0 : 1.0, faces.y < 0.0 ? -1.0 : 1.0);
	}
	polish = CUSTOM0.zw;
}

void fragment() {
	vec3 n = normalize(faces);
	vec3 v = normalize(INV_VIEW_MATRIX[3].xyz - (MODEL_MATRIX * vec4(at, 1.0)).xyz);
	n *= dot(n, v) < 0.0 ? -1.0 : 1.0;
	float slant = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 2.6);
	vec3 r = air * (whole ? 0.05 + 1.1 * slant : 0.10 + 3.2 * slant);
	for (int k = 0; k < shines; k++) {
		vec3 to = shine_at[k].xyz - at;
		float d2 = dot(to, to);
		vec3 l = to * inversesqrt(d2);
		float nh = clamp(dot(n, normalize(l + v)), 0.0, 1.0);
		float th = clamp(dot(n, normalize(l * 0.35 - v)), 0.0, 1.0);       // and through it, bent
		r += shine_colour[k] * shine_at[k].w * (whole ? 3.2 * pow(nh, 1500.0) + 0.03 * pow(th, 40.0) : 0.5 * pow(nh, 260.0) + 0.10 * pow(th, 40.0)) / (0.35 + d2);
	}
	ALBEDO = r * polish.x * polish.x * 16.0;
}
