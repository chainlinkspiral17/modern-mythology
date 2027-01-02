// set_glass.gdshader — cut glass on a set built from its own shapes (SplatScene "glass", draft 1, 2026-12-30): next to nothing where one looks through it,
// light along its rim and its cuts, and the lamps of the room in it.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, blend_add, depth_draw_never;

uniform bool whole = false;       // (painted_set.gdshader)
uniform bool dry = false;         // no rain on the panes: the set says so (SplatStage "dry")
uniform int shines = 0;
uniform vec4 shine_at[12];
uniform vec3 shine_colour[12];
uniform vec3 air = vec3(0.055, 0.032, 0.014);      // what the room throws back at a slant
#include "res://assets/shaders/set_around.gdshaderinc"
varying vec3 at;
varying vec3 faces;
varying vec2 polish;
varying flat float wet;            // a pane with rain on the other side of it (joinery: weave 12)
float g1(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
vec2 g2(vec2 p) { return vec2(g1(p), g1(p + 17.3)); }
// drops that hang in cells of this size, in metres: how much of the night they gather, and a spark low in each
vec2 drops(vec2 p, float cell, float some, float px) {
	vec2 i = floor(p / cell);
	vec2 h = g2(i);
	float live = step(h.x * 0.5 + h.y * 0.5, some);
	vec2 c = (i + 0.25 + 0.5 * g2(i + 5.1)) * cell;
	float r = cell * (0.10 + 0.20 * g1(i + 9.7));
	vec2 q = (p - c) * vec2(1.0, 0.86);
	float d = length(q);
	float soft = max(px, r * 0.15);
	float in_ = 1.0 - smoothstep(r - soft, r + soft, d);
	float rim = in_ * smoothstep(r * 0.35, r, d);
	vec2 at_ = q - vec2(r * 0.25, -r * 0.42);
	float spark = (1.0 - smoothstep(r * 0.16, r * 0.16 + soft, length(at_))) * step(0.45, g1(i + 3.3));
	float fade = clamp(r / (px * 1.2), 0.0, 1.0);
	return vec2(rim * 0.7 + in_ * 0.3 * smoothstep(r, -r, q.y), spark) * live * fade * fade;
}

void vertex() {
	at = VERTEX;
	vec2 o = CUSTOM0.xy * 2.0 - 1.0;
	faces = vec3(o, 1.0 - abs(o.x) - abs(o.y));
	if (faces.z < 0.0) {
		faces.xy = (1.0 - abs(faces.yx)) * vec2(faces.x < 0.0 ? -1.0 : 1.0, faces.y < 0.0 ? -1.0 : 1.0);
	}
	polish = CUSTOM0.zw;
	wet = UV2.x > 11.5 && UV2.x < 13.0 ? 1.0 : 0.0;
}

void fragment() {
	vec3 n = normalize(faces);
	vec3 v = normalize(INV_VIEW_MATRIX[3].xyz - (MODEL_MATRIX * vec4(at, 1.0)).xyz);
	n *= dot(n, v) < 0.0 ? -1.0 : 1.0;
	float slant = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 2.6);
	vec3 r = air * (whole ? 0.05 + 1.1 * slant : 0.10 + 3.2 * slant);
	float tight = mix(9000.0, 1500.0, smoothstep(0.0, 0.002, length(fwidth(n))));      // in a flat pane a lamp is as small as it is, no glow the size of a plate
	for (int k = 0; k < shines; k++) {
		vec3 to = shine_at[k].xyz - at;
		float d2 = dot(to, to);
		vec3 l = to * inversesqrt(d2);
		float nh = clamp(dot(n, normalize(l + v)), 0.0, 1.0);
		float th = clamp(dot(n, normalize(l * 0.35 - v)), 0.0, 1.0);       // and through it, bent
		r += shine_colour[k] * shine_at[k].w * (whole ? 3.2 * pow(nh, tight) + 0.03 * pow(th, 40.0) : 0.5 * pow(nh, 260.0) + 0.10 * pow(th, 40.0)) / (0.35 + d2);
	}
	r *= polish.x * polish.x * 16.0;
	if (rounded) {                                                                    // the room in it, and bent through it
		vec3 back = reflect(-v, n);
		float lod = log2(max(length(fwidth(back)) * 1024.0 / 6.2832, 1.0)) + polish.y * 3.0;
		float nv = clamp(dot(n, v), 0.0, 1.0);
		float pane = 1.0 - smoothstep(0.55, 0.75, polish.x);                       // old window glass keeps only the warmth of the lamps: a sharp chandelier out in the night sky is a flying saucer
		vec3 c = room_at(at, back, max(lod, 4.6 * pane)) * (0.045 + 0.95 * pow(1.0 - nv, 5.0)) * mix(1.0, 0.6, pane);
		vec3 in_ = refract(-v, n, 0.66);
		c += room_at(at, normalize(in_ + 0.25 * (in_ - v)), lod + 1.0) * 0.16 * smoothstep(0.95, 0.35, nv) * smoothstep(0.62, 0.80, polish.x);      // (a pane has nothing of this, a cut glass has)
		r = r * 0.45 * smoothstep(0.58, 0.72, polish.x) + c;                                   // a pane has the room itself in it and needs no lamp drawn on it
	}
	if (wet > 0.5 && !dry) {
		vec2 p = vec2(abs(n.x) > 0.5 ? at.z : at.x, at.y);
		float px = max(length(dFdx(p)), length(dFdy(p)));
		vec2 w = drops(p, 0.011, 0.42, px) + drops(p + 3.7, 0.0062, 0.40, px) * 0.7;
		float lane = floor(p.x / 0.055);                          // now and then one runs down, and leaves a row of beads behind it
		float h = g1(vec2(lane, 3.0));
		float fall = fract(h * 7.0 + TIME * (0.010 + 0.022 * h));
		float x = (lane + 0.5 + 0.28 * sin(p.y * 9.0 + h * 40.0)) * 0.055;
		float head_ = 2.5 - fall * 2.6;
		vec2 q = vec2(p.x - x, p.y - head_);
		float run_ = step(h, 0.55);
		float body = 1.0 - smoothstep(0.0024, 0.0024 + px, length(q * vec2(1.0, 0.55)));
		float trail = (1.0 - smoothstep(0.0009, 0.0009 + px, abs(q.x))) * smoothstep(0.0, 0.03, q.y) * smoothstep(0.55, 0.0, q.y) * step(0.45, fract(p.y * 70.0 + h * 5.0)) * clamp(0.0018 / px, 0.0, 1.0);
		w += vec2(body + trail * 0.7, body * 0.5) * run_;
		r += w.x * vec3(0.040, 0.043, 0.055) + w.y * mix(vec3(0.95, 0.55, 0.22), vec3(0.55, 0.60, 0.75), step(0.6, g1(floor(p / 0.011)))) * 0.55;
	}
	ALBEDO = r;
}
