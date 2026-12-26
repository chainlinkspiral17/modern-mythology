// painted_room_rain.gdshader — the few drops that run while the painted ones stand (draft 1, 2026-12-25).
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, depth_test_disabled, shadows_disabled, fog_disabled;
uniform sampler2D mask : filter_linear_mipmap, repeat_disable;
uniform vec3 channel = vec3(1.0, 0.0, 0.0);
uniform sampler2D sheet : filter_linear_mipmap, repeat_disable;
uniform vec3 eye;
uniform vec3 across;
uniform vec3 above;
uniform vec3 back;
uniform float clock = 0.0;
uniform float much = 1.0;
varying vec3 at;

void vertex() {
	at = VERTEX;
}

float chance(vec2 p) {
	return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453);
}

float runs(vec2 p, float size, float speed) {      // p in metres on the pane
	float col = floor(p.x / size);
	float r = chance(vec2(col, 3.0));
	float long = 1.4 + r * 1.7;
	float t = clock * speed * (0.5 + r) + r * 37.0;
	float n = floor((p.y + t) / long);
	float g = chance(vec2(col, n));
	float y = fract((p.y + t) / long) * long;      // 0 at the drop, rising along its trail
	float stop = y;
	float x = (fract(p.x / size) - 0.5) * size - (g - 0.5) * size * 0.6 - sin(p.y * 17.0 + g * 40.0) * 0.0035;
	float head = smoothstep(0.0055, 0.0015, length(vec2(x, (stop - 0.02) * 0.55)));
	float trail = smoothstep(0.0024, 0.0006, abs(x)) * smoothstep(0.02, 0.05, stop) * smoothstep(0.42, 0.05, stop) * (0.45 + 0.55 * chance(vec2(col, floor(p.y * 90.0))));
	return (head + trail * 0.45) * step(0.52, g);
}

void fragment() {
	vec3 d = at - eye;
	float z = max(-dot(d, back), 0.01);
	vec2 uv = vec2(dot(d, across) / z * 0.5 + 0.5, 0.5 - dot(d, above) / z * 0.5);
	float a = dot(texture(mask, uv).rgb, channel);
	float drop = runs(at.xy, 0.071, 0.33) + runs(at.xy + 3.7, 0.113, 0.21) * 0.8;
	vec3 behind = textureLod(sheet, uv + vec2(0.0, -0.02), 4.5).rgb;      // a drop holds the light of what lies behind it
	ALBEDO = (behind * 1.3 + vec3(0.035, 0.042, 0.055)) * drop * a * much;
}
