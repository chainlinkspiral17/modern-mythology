// life_people.gdshader: somebody behind a curtain (draft 3, 2026-12-25). A sheet over
// each window darkens the lit glass, and only that: it looks the window up in the
// painting that shows it. The outlines are those of the game's own 3D people, who walk
// on the floor inside (PlacePeople.gd). They are looked for a step behind the glass,
// from where the camera is, so the sill and the frame hide of them what they would hide
// of a person; a candle on the sill still stands in front of them. What burns behind
// them does not shine through: where they are, the glass is as dark as their back.
shader_type spatial;
render_mode unshaded, blend_mul, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform sampler2DArray paints : filter_linear_mipmap, repeat_disable;
uniform vec3 eye[24];
uniform vec3 across[24];
uniform vec3 above[24];
uniform vec3 back[24];
uniform sampler2D folk : filter_linear, repeat_disable, hint_default_transparent;
uniform vec4 covers = vec4(0.0, 0.0, 1.0, 1.0);      // along the wall from, up from, how wide, how high
uniform float soft = 0.018;               // the curtain, metres
uniform float inside = 0.7;               // how far behind the glass they are, metres
uniform vec2 glass = vec2(0.20, 0.50);    // paint this bright begins to be lit glass, and is it wholly
uniform float dark = 0.62;
varying vec3 at;
varying flat vec3 pane;                   // which painting shows it, how high its sill is, and how high the candles on it burn

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	pane = INSTANCE_CUSTOM.xyz;
}

float folks(vec2 p) {
	vec2 u = (p - covers.xy) / covers.zw;
	return texture(folk, vec2(u.x, 1.0 - u.y)).a;
}

void fragment() {
	vec3 ray = at - CAMERA_POSITION_WORLD;
	vec3 there_ = at + ray * min(inside / max(ray.x, 0.02), 3.0 * inside / length(ray));
	vec2 p = there_.zy;
	float there = folks(p) * 0.2;
	for (int i = 0; i < 8; i++) {
		float a = float(i) * 0.7854 + 0.3;
		there += folks(p + vec2(cos(a), sin(a)) * soft * (i % 2 == 0 ? 1.0 : 0.55)) * 0.1;
	}
	float lit = 1.0;
	vec3 back_ = vec3(1.0);                  // what is left of the painted light
	int k = int(pane.x + 0.5);
	if (there > 0.002 && pane.x > -0.5) {
		vec3 g = at - eye[k];
		float z = max(-dot(g, back[k]), 0.01);
		vec3 u = vec3(dot(g, across[k]) / z * 0.5 + 0.5, 0.5 - dot(g, above[k]) / z * 0.5, pane.x);
		vec3 c = texture(paints, u).rgb;
		vec3 round_ = textureLod(paints, u, 5.0).rgb;
		back_ = min(round_ * vec3(0.36, 0.30, 0.30) / max(c, vec3(0.004)), vec3(1.0));
		float much = max(c.r, max(c.g, c.b));
		lit = smoothstep(glass.x, glass.y, much);
		lit *= 1.0 - smoothstep(0.03, 0.22, c.g - round_.g) * smoothstep(0.45, 0.75, much) * (1.0 - smoothstep(0.55, 1.0, (at.y - pane.y) / max(pane.z, 0.01)));      // a flame on the sill
	}
	ALBEDO = mix(vec3(1.0), back_, clamp(there * lit * dark * 1.45, 0.0, 1.0));
}
