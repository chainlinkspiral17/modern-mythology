// life_car.gdshader — a car a long way off: as life_shape, but drawn after the road it stands on and after the blinds it goes behind (draft 1, 2026-12-25)
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_always, shadows_disabled, fog_disabled;

uniform vec4 haze = vec4(0.0);
varying vec3 c;

void vertex() { c = mix(haze.rgb, COLOR.rgb, exp(-length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz) * haze.w)); }

void fragment() {
	ALBEDO = c;
	ALPHA = 1.0;
}
