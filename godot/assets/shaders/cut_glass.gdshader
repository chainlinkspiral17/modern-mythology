shader_type spatial;
// a tumbler or a decanter the way Andy's paintings have them: dark clear walls, a bright rim and edges, two long lights
// down the side, and the bourbon glowing from below with its cuts catching the lamp
render_mode unshaded, cull_back, depth_draw_always, shadows_disabled;
uniform float level = -0.004;     // how high the bourbon stands, metres from the middle
uniform float low = -0.046;       // where the glass begins
uniform float high = 0.046;
uniform float foot = 0.009;       // the thick bottom
uniform float cuts = 9.0;         // how many round it
uniform float slant = 26.0;
uniform float lit = 1.0;
uniform float wide = 0.036;       // how far its wall is from the middle
uniform float brim = 0.046;       // how high it can be filled: a decanter's neck stays empty
varying vec3 at;
varying flat vec4 lies;           // which way is up for it just now, and how high the drink stands that way: it lies level however the glass is tipped
void vertex() {
	at = VERTEX;
	vec3 up_ = normalize((vec4(0.0, 1.0, 0.0, 0.0) * MODEL_MATRIX).xyz);
	float half_ = (brim - low) * 0.5;
	float full = clamp((level - (low + half_)) / half_, -1.2, 1.0);
	lies = vec4(up_, full * (half_ * abs(up_.y) + wide * sqrt(max(1.0 - up_.y * up_.y, 0.0))));
}
float line(float x, float w) { float d = abs(fract(x) - 0.5) * 2.0; float f = fwidth(x) * 2.0; return smoothstep(1.0 - w - f, 1.0 - w * 0.3, d); }
void fragment() {
	vec3 n = normalize(NORMAL);
	float facing = abs(dot(n, normalize(VIEW)));
	float rim = pow(1.0 - facing, 3.0);
	float side = n.x;
	float streak = exp(-pow((side + 0.62) / 0.05, 2.0)) + 0.55 * exp(-pow((side - 0.44) / 0.035, 2.0));
	float turn = atan(at.x, at.z) / TAU * cuts;
	float v = (at.y - low) / (high - low);
	float stands = dot(at - vec3(0.0, (brim + low) * 0.5, 0.0), lies.xyz) - lies.w;      // above the drink, or below it
	float in_body = 1.0 - smoothstep(brim, brim + 0.002, at.y);
	float p = turn + at.y * slant;
	float q = turn - at.y * slant;
	float near = 1.0 - smoothstep(0.10, 0.34, max(fwidth(p), fwidth(q)));      // cuts are only seen from near; from afar they would be a net
	float zone = smoothstep(0.02, 0.10, v) * (1.0 - smoothstep(0.004, 0.012, stands)) * near;
	float cut = max(line(p, 0.05), line(q, 0.05)) * zone;
	float facet = ((fract(p + 0.5) - 0.5) - (fract(q + 0.5) - 0.5)) * zone;       // each diamond lighter on one side, darker on the other
	vec3 clear = vec3(0.86, 0.66, 0.46);
	float inside = (1.0 - smoothstep(-0.0006, 0.0006, stands)) * in_body * step(low, level);
	inside *= smoothstep(low + foot * 0.7, low + foot, at.y);
	float edge = exp(-pow(stands / 0.0011, 2.0)) * in_body;
	float deep = max(lies.w + (brim - low) * 0.5, 0.004);
	float glow = smoothstep(0.0, 0.9, -stands / deep);
	vec3 amber = mix(vec3(0.20, 0.050, 0.010), vec3(0.60, 0.215, 0.040), glow * 0.75 + 0.25 * (1.0 - facing));
	amber *= 1.0 + 0.55 * facet;
	amber += vec3(0.62, 0.27, 0.07) * cut * (0.10 + 0.22 * glow) + vec3(0.9, 0.5, 0.18) * (streak * 0.42 + rim * 0.34);
	vec3 bare = clear * (0.17 + 1.05 * rim + 0.85 * streak + 0.12 * cut);
	float base = 1.0 - smoothstep(low + foot * 0.6, low + foot, at.y);
	vec3 bottom = vec3(0.80, 0.52, 0.24) * (0.18 + 0.7 * rim + 0.8 * streak + 0.35 * pow(abs(sin(turn * 3.1)), 6.0));
	float top = smoothstep(high - 0.0040, high - 0.0012, at.y) * smoothstep(0.66, 0.84, length(at.xz) / wide);      // the edge of it, not a closed foot
	vec3 c = mix(bare, amber, inside);
	c = mix(c, bottom, base);
	c += vec3(0.85, 0.50, 0.20) * edge * step(low + foot, level) * 0.30 + clear * top * 0.8;
	ALBEDO = c * lit;
	ALPHA = clamp(mix(0.24 + 0.85 * rim + 0.85 * streak + 0.10 * cut + 0.7 * top, 0.93, max(inside, base * 0.75)), 0.0, 1.0);
}
