// life_blind.gdshader — nothing to see, but what passes behind it is hidden: for a thing that is only in the painting (draft 1, 2026-12-25)
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_always, shadows_disabled, fog_disabled;

void fragment() {
	ALBEDO = vec3(0.0);
	ALPHA = 1.0;
}
