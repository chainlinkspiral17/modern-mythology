// real_light_far.gdshader: lamps across the water, and cars that go along a street (draft 1, 2027-01-02). Each faces the eye: a hard small core and the air lit round it, never smaller than a dot of the
// screen can show. For the river's mirror ("mirror_" 1) it is drawn out tall: a light on moving water is a streak, which real_water.gdshader then breaks up.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform float night = 1.0;
uniform float clock = 0.0;
uniform float mirror_ = 0.0;
uniform float moves = 0.0;                 // 1: the instance's own axes are its way: its first column goes from where it starts to where it ends
uniform float clay = 0.0;
uniform float neon = 1.0;                  // a sign that flickers: what is red in this box
uniform vec3 neon_low = vec3(1.0);
uniform vec3 neon_high = vec3(0.0);
varying flat vec3 tint;
varying flat float core;
varying flat float tube;                   // a bent tube of light is no row of bulbs: only its glow in the air
void vertex() {
	vec3 c = MODEL_MATRIX[3].xyz;
	float r = INSTANCE_CUSTOM.a;
	vec3 t = INSTANCE_CUSTOM.rgb;
	if (moves > 0.5) {
		float p = fract(MODEL_MATRIX[1].y + clock * MODEL_MATRIX[1].x);
		c += MODEL_MATRIX[0].xyz * p;
		t *= smoothstep(0.0, 0.02, p) * smoothstep(1.0, 0.98, p);
	}
	if (all(greaterThan(c, neon_low)) && all(lessThan(c, neon_high)) && t.g < t.r * 0.25) { t *= neon; tube = 1.0; } else { tube = 0.0; }
	vec3 to = CAMERA_POSITION_WORLD - c;
	float d = length(to);
	float dot_ = d * 0.5 * (2.0 / PROJECTION_MATRIX[1][1]) / VIEWPORT_SIZE.y;      // half a dot of the screen, there
	float wide = max(r * 3.4, dot_ * 5.0);
	core = clamp(max(r * 0.30, dot_ * 0.9) / wide, 0.02, 0.9);
	t *= mix(1.0, clamp(r * 0.55 / max(dot_, 1e-4), 0.12, 1.0), 0.6);
	c += to / d * 0.5;
	vec2 v = VERTEX.xy;
	if (mirror_ > 0.5) { v *= vec2(0.42, 1.0); v.y = v.y * 7.5 * (0.7 + 0.5 * fract(c.x * 7.3)); }
	tint = t * night * exp(-d * 0.0011);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(c + (INV_VIEW_MATRIX[0].xyz * v.x + INV_VIEW_MATRIX[1].xyz * v.y) * wide, 1.0);
}
void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float r = length(q);
	vec3 o;
	if (mirror_ > 0.5) { o = tint * exp(-q.x * q.x * 7.0) * pow(max(1.0 - abs(q.y), 0.0), 1.4) * 0.95; }
	else { float a = max(1.0 - r, 0.0); o = tint * (0.14 * a * a * a + 0.11 * a * a * a * a * a * a * a * a) + mix(tint, vec3(1.0, 0.93, 0.80) * length(tint), 0.45) * smoothstep(core * 1.25, core * 0.55, r) * 1.1 * (1.0 - tube); }
	ALBEDO = clay > 0.5 ? vec3(0.0) : o;
}
