// painted_set.gdshader — the set wearing its paint (draft 1, 2026-12-24).
// One look-up a pixel into the picture tools/splat/paint_set.py laid over the
// room's own shape. The picture holds square roots, so the darks do not band.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;

uniform sampler2D paint : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float sharp = 0.45;              // how far it leans to the finer size: paint may be crisp, it is not a screen door
uniform int clears = 0;                  // boxes nothing is painted in: a loose bit where somebody stands, the glass of a window (StageBeyond.gd is behind it)
uniform vec3 clear_low[14];
uniform vec3 clear_high[14];
uniform int lights = 0;                  // what breathes in the room (StageLife.gd): place and reach, colour, how far above or below itself just now
uniform vec4 light_at[10];
uniform vec3 light_colour[10];
uniform float light_on[10];
varying vec3 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	for (int k = 0; k < clears; k++) {
		if (all(greaterThan(at, clear_low[k])) && all(lessThan(at, clear_high[k]))) {
			discard;
		}
	}
	vec3 r = texture(paint, UV, -sharp).rgb;
	r *= r;
	for (int k = 0; k < lights; k++) {
		vec3 to = at - light_at[k].xyz;
		float near = exp(-dot(to, to) / (light_at[k].w * light_at[k].w) * 2.0) * light_on[k];
		r += r * mix(vec3(1.0), light_colour[k], 0.5) * near + light_colour[k] * max(near, 0.0) * 0.018;
	}
	ALBEDO = max(r, vec3(0.0));
}
