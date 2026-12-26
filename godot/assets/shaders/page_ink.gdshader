shader_type spatial;
// A page of a notebook: ruled lines, and writing that is there as far as the pen has got.
// ink: r how much ink, g which row (tens of 255). done: every row up to it is written.
render_mode diffuse_lambert_wrap, cull_disabled, depth_draw_always;
uniform sampler2D ink : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D rows : filter_nearest, repeat_disable;
uniform vec4 paper : source_color = vec4(.80, .77, .71, 1.0);
uniform vec4 pen : source_color = vec4(.055, .06, .17, 1.0);
uniform float rule;
uniform float top;
uniform float done = 0.0;
uniform float now = -1.0;                 // the row being written
uniform float upto = 0.0;                 // how far along it, in the page's width
void fragment() {
	vec4 t = texture(ink, UV);
	float row = floor(texture(rows, UV).g * 25.5 + 0.5);
	float there = row <= done + 0.5 ? 1.0 : (abs(row - now) < 0.5 ? smoothstep(upto + 0.002, upto - 0.002, UV.x) : 0.0);
	vec3 c = paper.rgb * (0.985 + 0.015 * sin(UV.y * 41.0 + UV.x * 7.0));
	float line = (UV.y - top) / rule;
	float w = fwidth(line);
	float on = step(-0.5, line) * (1.0 - smoothstep(0.012 + w * 0.5, 0.022 + w * 1.2, abs(line - round(line)))) * min(1.0, 0.045 / max(w, 0.045));
	c = mix(c, vec3(.42, .55, .68), on * 0.55);
	float m = 1.0 - smoothstep(0.0015, 0.0015 + fwidth(UV.x) * 1.5, abs(UV.x - 0.115));
	c = mix(c, vec3(.78, .32, .34), m * 0.55);
	c = mix(c, pen.rgb, clamp(t.r * 1.15, 0.0, 1.0) * there);
	ALBEDO = c;
	ROUGHNESS = 0.92;
	SPECULAR = 0.15;
	ALPHA = 1.0;
}
