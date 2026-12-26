// painted_room_relief.gdshader — a whole painted room on one sheet that knows how far every spot of it is (draft 1, 2026-12-26).
// Andy: "I like depth and motion and using the space." The lens may leave the painter's spot: every pixel goes out along its
// own ray until it meets what was painted there. Behind the edge of a near thing there is a second sheet (what it hides).
// From the painter's own spot it is the painting, pixel for pixel. tools/splat/lay_depth.py makes the sheets.
shader_type spatial;
// it tests depth because OpenGL writes none without the test: people stand behind what is nearer than they are
render_mode unshaded, blend_mix, cull_disabled, depth_draw_always, shadows_disabled, fog_disabled;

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
uniform sampler2D deep_behind : filter_nearest, repeat_disable;      // the same for what near things hide
uniform sampler2D sheet_behind : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D deep_third : filter_nearest, repeat_disable;      // and what those hide: the floor behind a table behind its flowers
uniform sampler2D sheet_third : filter_linear_mipmap_anisotropic, repeat_disable;
uniform bool thirds = false;
uniform sampler2D nearby : filter_nearest, repeat_disable;       // the nearest thing about every little tile: nearer than that there is only air
uniform float nearest = 9.0;            // one over the metres to the nearest thing of all
uniform float focal = 0.0;               // what the lens is set to, metres; 0: no such sheet
uniform float open_wide = 0.0;
varying vec3 at;

void vertex() {
	at = VERTEX;
}

float near_of(sampler2D s, vec2 uv) {
	vec2 q = textureLod(s, clamp(uv, vec2(0.0004), vec2(0.9996)), 0.0).rg;
	return (q.r * 65280.0 + q.g * 255.0) / 65535.0 / 0.3;       // one over metres, along the painter's lens
}

vec2 seen(vec3 from, vec3 way, float z0, float zr, float n, out vec3 p) {        // where a ray is once it is 1/n before the painter
	p = from + way * ((1.0 / n - z0) / zr) - eye;
	return vec2(dot(p, across) * n * 0.5 + 0.5, 0.5 - dot(p, above) * n * 0.5);
}

// where a look from `from` along `way` ends: the spot of the painting, how near it is, and on which sheet (0 what the
// painter saw, 1 what that hides, 2 what that hides again)
void meet(vec3 from, vec3 way, out vec2 uv, out float n, out int on) {
	float zr = max(-dot(way, back), 0.02);
	float z0 = -dot(from - eye, back);
	vec3 p;
	float hi = min(1.0 / max(z0 + 0.12, 0.55), nearest * 1.01 + 0.002);
	float lo = 1.0 / 60.0;
	float was = hi;
	n = hi;
	on = 0;
	uv = seen(from, way, z0, zr, lo, p);
	if (length(from - eye) < 0.002) {
		n = near_of(deep, uv);
		return;
	}
	vec2 u0 = seen(from, way, z0, zr, hi, p);
	int steps = int(clamp(length((u0 - uv) * vec2(1280.0, 720.0)) / 4.0, 8.0, 240.0));
	int under = 0;                           // behind how many things it is on its way
	vec2 last = uv;                          // where it last slipped past an edge: what stands beside the edge, if nothing better comes
	int last_on = 0;
	float last_n = lo;
	for (int i = 1; i <= steps; i++) {
		if (under == 0 && i + 5 <= steps) {      // six steps of air at once
			float to_ = mix(hi, lo, float(i + 5) / float(steps));
			if (near_of(nearby, seen(from, way, z0, zr, 0.5 * (was + to_), p)) < to_) {
				i += 5;
				was = to_;
				continue;
			}
		}
		n = mix(hi, lo, float(i) / float(steps));
		uv = seen(from, way, z0, zr, n, p);
		if (near_of(deep, uv) < n) {
			under = 0;
			was = n;
			continue;
		}
		if (under == 0) {
			float a0 = was;
			float a1 = n;
			for (int k = 0; k < 6; k++) {
				float m = 0.5 * (a0 + a1);
				if (near_of(deep, seen(from, way, z0, zr, m, p)) >= m) { a1 = m; } else { a0 = m; }
			}
			uv = seen(from, way, z0, zr, a1, p);
			if (near_of(deep, uv) - a1 < 0.010 + a1 * 0.03) {
				n = a1;
				return;
			}
			under = 1;
			last = seen(from, way, z0, zr, a0, p);
			last_on = 0;
			last_n = near_of(deep, last);
			was = a0;
			uv = seen(from, way, z0, zr, n, p);
		}
		if (near_of(deep_behind, uv) < n) {
			under = 1;
			was = n;
			continue;
		}
		if (under == 1) {
			float a0 = was;
			float a1 = n;
			for (int k = 0; k < 6; k++) {
				float m = 0.5 * (a0 + a1);
				vec2 w = seen(from, way, z0, zr, m, p);
				if (near_of(deep_behind, w) >= m && near_of(deep, w) >= m) { a1 = m; } else { a0 = m; }
			}
			uv = seen(from, way, z0, zr, a1, p);
			if (near_of(deep_behind, uv) - a1 < 0.010 + a1 * 0.03) {
				n = a1;
				on = 1;
				return;
			}
			under = 2;
			vec2 w = seen(from, way, z0, zr, a0, p);
			if (near_of(deep, w) >= a0) {
				last = w;
				last_on = 1;
				last_n = near_of(deep_behind, w);
			}
			was = a0;
			uv = seen(from, way, z0, zr, n, p);
		}
		if (thirds && near_of(deep_third, uv) >= n) {
			float a0 = was;
			float a1 = n;
			for (int k = 0; k < 6; k++) {
				float m = 0.5 * (a0 + a1);
				if (near_of(deep_third, seen(from, way, z0, zr, m, p)) >= m) { a1 = m; } else { a0 = m; }
			}
			uv = seen(from, way, z0, zr, a1, p);
			if (near_of(deep_third, uv) - a1 < 0.012 + a1 * 0.04) {
				n = a1;
				on = 2;
				return;
			}
		}
		was = n;
	}
	n = max(last_n, lo);
	uv = last;
	on = last_on;
}

// a step into the thing itself, where it ends right beside: a texture's smoothing would mix in what lies next to it
vec2 inward(int on, vec2 uv, float n) {
	vec2 px = 1.0 / vec2(textureSize(sheet, 0));
	vec2 go = vec2(0.0);
	float off = 0.0;
	for (int i = 0; i < 8; i++) {
		float t = float(i) * 0.785398;
		vec2 d = vec2(cos(t), sin(t));
		vec2 w = uv + d * px * 2.6;
		float m = on == 2 ? near_of(deep_third, w) : near_of(deep_behind, w);
		if (abs(m - n) < 0.012 + n * 0.05) { go += d; } else { off += 1.0; }
	}
	return off < 0.5 || dot(go, go) < 0.01 ? uv : uv + normalize(go) * px * 2.6;
}

vec3 paint(int on, vec2 uv, float lod) {
	return on == 2 ? textureLod(sheet_third, uv, max(lod - 1.0, 0.0)).rgb : on == 1 ? textureLod(sheet_behind, uv, lod).rgb : textureLod(sheet, uv, lod).rgb;
}

void fragment() {
	vec3 from = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
	vec3 way = normalize(at - from);
	float zr = max(-dot(way, back), 0.02);
	float z0 = -dot(from - eye, back);
	vec2 uv;
	float n;
	int on;
	meet(from, way, uv, n, on);
	vec3 p;
	p = from + way * ((1.0 / n - z0) / zr);
	vec4 clip = PROJECTION_MATRIX * VIEW_MATRIX * MODEL_MATRIX * vec4(p + way * (0.008 / n + 0.012), 1.0);      // a hair farther: feet stand on the floor, not in it
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	DEPTH = clamp(clip.z / clip.w * 0.5 + 0.5, 0.0, 1.0);
#else
	DEPTH = clamp(clip.z / clip.w, 0.0, 1.0);
#endif
	vec3 flat_ = at - eye;                   // how fast the painting goes by from pixel to pixel, without its jumps
	float fz = max(-dot(flat_, back), 0.01);
	vec2 even = vec2(dot(flat_, across), -dot(flat_, above)) / fz * 0.5;
	vec2 gx = dFdx(even) * 0.8;
	vec2 gy = dFdy(even) * 0.8;
	float a = 1.0;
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
	if (on > 0) {
		uv = inward(on, uv, n);
	}
	float blur = soft;
	if (focal > 0.0 && open_wide > 0.0) {
		blur = clamp(abs(1.0 / focal - n) * open_wide, 0.0, 0.03);
	}
	if (blur > 0.0004) {                     // a slow lens: twelve looks round about, the bright ones count for more, as in a real one
		vec3 sum = vec3(0.0);
		float all = 0.0;
		float lod = max(log2(blur * float(textureSize(sheet, 0).y) * 0.42), 0.0);
		bool edge = false;                   // where something near ends, each look goes its own way past it
		float far_ = blur * 1.1;
		for (int i = 0; i < 6; i++) {
			float t = float(i) * 1.0472 + 0.3;
			vec2 w = uv + vec2(cos(t) * 0.5625, sin(t)) * far_;
			float m = on == 2 ? near_of(deep_third, w) : on == 1 ? near_of(deep_behind, w) : near_of(deep, w);
			edge = edge || abs(m - n) > 0.02 + n * 0.12;
		}
		edge = (edge || on > 0) && length(from - eye) > 0.01;
		float reach = max(-dot(at - eye, back), 0.01) * 2.0;
		for (int i = 0; i < 12; i++) {
			float r = sqrt((float(i) + 0.5) / 12.0) * blur;
			float t = float(i) * 2.39996;
			vec2 o = vec2(cos(t) * 0.5625, sin(t)) * r;
			vec3 q;
			if (edge) {
				vec2 w;
				float m;
				int h;
				meet(from, normalize(at + across / dot(across, across) * o.x * reach - above / dot(above, above) * o.y * reach - from), w, m, h);
				q = paint(h, h > 0 ? inward(h, w, m) : w, h > 0 ? min(lod, 1.5) : lod);
			} else {
				q = paint(on, uv + o, lod);
			}
			float k = 0.35 + dot(q, vec3(0.5));
			sum += q * k;
			all += k;
		}
		c = sum / all;
	} else {
		c = on == 2 ? textureGrad(sheet_third, uv, gx, gy).rgb : on == 1 ? textureGrad(sheet_behind, uv, gx, gy).rgb : textureGrad(sheet, uv, gx, gy).rgb;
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
