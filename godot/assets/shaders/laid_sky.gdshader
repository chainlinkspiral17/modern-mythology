// laid_sky.gdshader — all the painted skies as one, by direction (draft 1, 2026-12-24). PaintedSet.gd carries it with the camera.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform sampler2D sky : filter_linear_mipmap, repeat_enable;
uniform float clock = 0.0;
uniform float drift = 1.0;
uniform vec4 haze = vec4(0.052, 0.064, 0.094, 0.0);
uniform float cold = 0.0;
uniform float dusk = 0.0;                // how far the evening has gone on since it was painted
uniform vec4 built = vec4(0.0);          // a house that only the sky's picture has: from, to, its top there and there (shares of the picture)
uniform float morning = 0.0;
varying vec3 d;

// the sun is up: a street that was painted just before it, a little later (as relief.gdshader has it)
vec3 later(vec3 c, float k) {
	float m = max(0.0, min(c.r, c.b) - c.g);
	c += m * k * vec3(0.10, 0.82, -0.30);
	c.g += max(0.0, c.r - c.g) * 0.13 * k;
	c *= 1.0 + k * vec3(0.42, 0.34, 0.10);
	c.b -= 0.55 * k * max(0.0, c.b - max(c.r, c.g));
	c = pow(max(c, vec3(0.0)), vec3(1.0 - 0.16 * k));
	return min(c, vec3(0.82)) + 0.18 * (1.0 - exp(-max(c - 0.82, vec3(0.0)) / 0.18));
}

void vertex() { d = VERTEX; }
void fragment() {
	vec3 n = normalize(d);
	float up = smoothstep(0.10, 0.45, n.y);
	// the clouds breathe where they are: no slide, the moon stays put
	vec2 sway = vec2(sin(n.x * 9.0 + clock * 0.05) + sin(n.z * 14.0 - clock * 0.037), sin(n.z * 11.0 + clock * 0.043)) * 0.0011 * up * drift;
	vec2 uv = vec2(atan(n.x, -n.z) / TAU + 0.5, acos(clamp(n.y, -1.0, 1.0)) / PI) + sway;
	vec3 c = textureLod(sky, uv, 0.0).rgb;
	float lit = smoothstep(0.015, 0.17, c.r - c.b);
	c = mix(c, mix(c * vec3(0.74, 0.96, 1.30) + vec3(0.0, 0.002, 0.007), c * 1.04, lit), cold);
	c = mix(c, haze.rgb, (1.0 - exp(-haze.a * 190.0)) * exp(-abs(n.y) * 11.0) * (1.0 - 0.62 * smoothstep(0.3, 0.8, dot(c, vec3(0.33)))));
	if (dusk > 0.0) {
		float lamp = smoothstep(0.62, 0.90, dot(c, vec3(0.45, 0.45, 0.1)));
		vec3 night = vec3(0.115, 0.125, 0.165) * (0.25 + dot(c, vec3(0.75, 1.15, 0.6)));
		if (built.y > built.x) {
			float house = smoothstep(0.0, 0.0004, uv.x - built.x) * step(uv.x, built.y) * smoothstep(0.0, 0.0008, uv.y - mix(built.z, built.w, (uv.x - built.x) / (built.y - built.x)));
			night = mix(night, c * vec3(0.50, 0.54, 0.66), house);
			lamp = mix(lamp, smoothstep(0.30, 0.60, dot(c, vec3(0.45, 0.45, 0.1))), house);
		}
		c = mix(c, night, dusk * (1.0 - lamp));
	}
	if (morning > 0.0) {
		c = later(c, morning);
	}
	ALBEDO = c;
}
