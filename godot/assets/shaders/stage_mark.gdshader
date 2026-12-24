// stage_mark.gdshader — takes the alpha of everything drawn so far to 0 and
// leaves its colour alone, so what is drawn after it (the people) can be told
// from the place in the finished picture (stage_people.gdshader).
shader_type spatial;
render_mode unshaded, blend_mul, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

void fragment() {
	ALBEDO = vec3(1.0);
	ALPHA = 0.0;
}
