// painted_room_depth.gdshader — how near a layer of a painted room is, and nothing of
// its paint (draft 1, 2026-12-26). The layers are drawn one over another without a
// depth of their own; a person among them needs to know that the desk is before their knees.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_always, shadows_disabled, fog_disabled;

uniform sampler2D mask : filter_linear_mipmap, repeat_disable;
uniform vec3 channel = vec3(0.0);
uniform vec3 eye;
uniform vec3 across;
uniform vec3 above;
uniform vec3 back;
varying vec3 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec3 d = at - eye;
	float z = max(-dot(d, back), 0.01);
	vec2 uv = vec2(dot(d, across) / z * 0.5 + 0.5, 0.5 - dot(d, above) / z * 0.5);
	if (dot(channel, vec3(1.0)) > 0.5 && dot(texture(mask, uv).rgb, channel) < 0.5) {
		discard;
	}
	ALBEDO = vec3(0.0);
	ALPHA = 0.004;
}
