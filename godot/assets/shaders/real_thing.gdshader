// real_thing.gdshader — things that are really there in a room (RealThings.gd): each corner brings the light that was reckoned for it, the sheet its drawing;
// what hangs loose moves a little in the air of the fan.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D sheet : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float top = 1.0;
uniform vec3 gain = vec3(1.0);
uniform float air = 1.0;
uniform vec3 taken_from = vec3(0.0);        // what somebody has in their hand just now is not where it stood: the corners of its box
uniform vec3 taken_to = vec3(0.0);
varying vec3 lit;

void vertex() {
	lit = COLOR.rgb * COLOR.rgb * top;
	float s = COLOR.a * air;
	float p = dot(VERTEX, vec3(2.1, 1.3, 1.7));
	VERTEX += vec3(sin(TIME * 0.9 + p), 0.25 * sin(TIME * 1.3 + p * 2.0), cos(TIME * 0.7 + p * 1.4)) * s * 0.010;
	if (all(greaterThan(VERTEX, taken_from)) && all(lessThan(VERTEX, taken_to))) VERTEX = taken_from;
}

void fragment() {
	ALBEDO = texture(sheet, UV).rgb * lit * gain;
}
