// painted_room.gdshader — one standing layer of a painting taken apart (draft 1, 2026-12-25).
// Every layer looks itself up in the painting from the spot it was painted from, so
// nothing is baked down: seen from there it is the painting, pixel for pixel; from a
// little beside it, what stands near moves against what is far. tools/splat/lay_room.py
// makes the layers, PaintedRoom.gd stands them up, the farthest first.
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, depth_test_disabled, shadows_disabled, fog_disabled;

uniform sampler2D sheet : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D mask : filter_linear_mipmap, repeat_disable;
uniform vec3 channel = vec3(0.0);        // which part of the mask is this layer's outline; none: the whole sheet
uniform sampler2D wet_mask : filter_linear, repeat_disable;
uniform vec3 wet_channel = vec3(0.0);    // where the river is
uniform float level = 0.5;               // the far shore's line, 0 top to 1 bottom
uniform vec3 eye;                        // the painter's lens
uniform vec3 across;
uniform vec3 above;
uniform vec3 back;
uniform float clock = 0.0;
uniform float ripple = 1.0;
uniform float breath = 1.0;
uniform vec3 tint = vec3(1.0);
uniform vec4 glow[8];                    // the lamps in this picture: where (0 to 1 across and down), how wide, and how far from its usual light it is just now
uniform int glows = 0;
uniform float soft = 0.0;                // out of the lens's focus: how wide a point spreads, as a share of the picture's height
uniform sampler2D deep : filter_nearest, repeat_disable;      // how far every spot is, where one sheet holds the whole room (lay_depth.py)
uniform float focal = 0.0;               // what the lens is set to, metres; 0: no such sheet
uniform float open_wide = 0.0;
varying vec3 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec3 d = at - eye;
	float z = max(-dot(d, back), 0.01);
	vec2 uv = vec2(dot(d, across) / z * 0.5 + 0.5, 0.5 - dot(d, above) / z * 0.5);
	float a = dot(channel, vec3(1.0)) > 0.5 ? dot(texture(mask, uv).rgb, channel) : 1.0;
	float glint = 0.0;
	if (dot(wet_channel, vec3(1.0)) > 0.5) {
		float wet = dot(texture(wet_mask, uv).rgb, wet_channel);
		float down = max(uv.y - level, 0.0);
		if (wet > 0.01 && down > 0.0) {      // small water: finer and slower toward the far shore
			float far = log(down + 0.006);
			float w = sin(far * 31.0 + clock * 1.5 + sin(uv.x * 21.0 + clock * 0.31) * 1.4) * 0.55 + sin(far * 67.0 + clock * 2.3 + uv.x * 47.0) * 0.3 + sin(far * 113.0 + clock * 3.1 - uv.x * 90.0) * 0.15;
			uv.x += w * wet * ripple * min(0.0004 + down * 0.012, 0.0032);
			uv.y += w * wet * ripple * min(0.0001 + down * 0.003, 0.0010);
			glint = wet * ripple * (0.6 * w + 0.4 * sin(far * 43.0 - clock * 1.1 + uv.x * 160.0));
		}
	}
	vec3 c;
	float blur = soft;
	if (focal > 0.0 && open_wide > 0.0) {
		vec2 q = textureLod(deep, uv, 0.0).rg;
		blur = clamp(abs(1.0 / focal - (q.r * 65280.0 + q.g * 255.0) / 65535.0 / 0.3) * open_wide, 0.0, 0.03);
	}
	if (blur > 0.0004) {                     // a slow lens: twelve looks round about, the bright ones count for more, as in a real one
		vec3 sum = vec3(0.0);
		float all = 0.0;
		float lod = max(log2(blur * float(textureSize(sheet, 0).y) * 0.42), 0.0);
		for (int i = 0; i < 12; i++) {
			float r = sqrt((float(i) + 0.5) / 12.0) * blur;
			float t = float(i) * 2.39996;
			vec3 q = textureLod(sheet, uv + vec2(cos(t) * 0.5625, sin(t)) * r, lod).rgb;
			float k = 0.35 + dot(q, vec3(0.5));
			sum += q * k;
			all += k;
		}
		c = sum / all;
	} else {
		c = textureGrad(sheet, uv, dFdx(uv) * 0.8, dFdy(uv) * 0.8).rgb;
	}
	float lum = dot(c, vec3(0.3, 0.55, 0.15));
	c *= 1.0 + glint * 0.5 * smoothstep(0.06, 0.4, lum);
	float warm = smoothstep(0.45, 0.9, c.r) * smoothstep(0.05, 0.3, c.r - c.b);      // lamps are never quite still
	c *= 1.0 + warm * breath * 0.022 * (sin(clock * 1.3 + dot(floor(uv * 9.0), vec2(3.1, 5.7))) + 0.6 * sin(clock * 3.7 + dot(floor(uv * 9.0), vec2(7.3, 1.7))));
	float lit = 0.0;
	for (int i = 0; i < glows; i++) {        // what a lamp lights goes with it: all of it near, a little of it far
		vec2 off = (uv - glow[i].xy) * vec2(1.7778, 1.0);
		float near = dot(off, off) / (glow[i].z * glow[i].z);
		lit += glow[i].w * (exp(-near) + 0.25 * exp(-near * 0.10));
	}
	c *= 1.0 + lit * breath * smoothstep(0.02, 0.35, lum);
	ALBEDO = clamp(c * tint, 0.0, 1.0);
	ALPHA = a;
}
