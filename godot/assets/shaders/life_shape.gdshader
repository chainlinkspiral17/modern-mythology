// life_shape.gdshader — dark things that move a long way off: a barge, a car (draft 1, 2026-12-25)
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;

uniform vec4 haze = vec4(0.0);
varying vec3 c;

void vertex() {
	c = mix(haze.rgb, COLOR.rgb, exp(-length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz) * haze.w));
}

void fragment() { ALBEDO = c; }
