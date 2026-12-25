// beyond_glass.gdshader — what is outside the windows (draft 1, 2026-12-24).
// Andy: "windows are just paintings and the scenes outside don't extend as they
// should as 3D spaces." So outside is a space: a river with a far bank, built
// from where the eye is and which way it looks, every light at its own distance.
// Move the camera and the near bank slides against the far one. Only the window
// panes pay for it. Drawn on the inside of one big ball (StageBeyond.gd).
shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, fog_disabled;

uniform float clock = 0.0;
uniform vec3 centre = vec3(0.0);
uniform float water_y = -2.0;
uniform vec3 shore = vec3(-1.0, 0.0, 9.0);      // water lies where dot(p.xz, shore.xy) > shore.z
uniform vec3 high : source_color = vec3(0.10, 0.11, 0.14);
uniform vec3 low : source_color = vec3(0.27, 0.20, 0.16);
uniform vec3 lamp : source_color = vec3(1.0, 0.66, 0.32);
uniform float bright = 1.0;
uniform vec4 bridge = vec4(0.0);                // metres off, which way (radians), height of the road, 1 there / 0 not
uniform float boat = 0.0;                       // 1: a riverboat passes, slowly
varying vec3 w;

float h1(float n) { return fract(sin(n * 127.1) * 43758.5453); }
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y); }

vec3 sky(vec3 d) {
	float up = clamp(d.y, 0.0, 1.0);
	float s = d.x * 3.1 + d.z * 2.3, cloud = n2(vec2(s + clock * 0.004, d.y * 12.0)) * 0.6 + n2(vec2(s * 3.0 + 9.0, d.y * 34.0)) * 0.4;
	return mix(low, high, smoothstep(0.0, 0.34, up)) * (0.75 + 0.5 * cloud);
}

// a lamp: a hard little middle and air lit round it. px is how wide a pixel is out there
float spot(vec2 d, float r, float px) {
	float a = max(r, px * 0.8);
	float m = dot(d, d);
	return exp(-m / (a * a)) * min(1.0, (r * r) / (a * a) * 2.0) * 1.6 + 0.16 * exp(-m / (r * r * 30.0)) + 0.035 * exp(-m / (r * r * 500.0));
}

// one bank: houses against the sky, their windows, and the lamps along the water
void bank(vec3 ro, vec3 rd, float R, float seed, float tall, float busy, float px, inout vec3 c) {
	vec2 o = ro.xz - centre.xz, d = rd.xz;
	float a = dot(d, d), b = dot(o, d), k = b * b - a * (dot(o, o) - R * R);
	if (k < 0.0) { return; }
	float t = (-b + sqrt(k)) / a;
	vec3 p = ro + rd * t;
	float u = atan(p.z - centre.z, p.x - centre.x) * R + seed * 57.0, v = p.y - water_y;
	float wide = px * R;
	float haze = 1.0 - exp(-R / 160.0);
	vec3 dark = mix(vec3(0.004, 0.004, 0.005), low * 0.55, haze * 0.8);
	// houses, sheds, a stack here and there: two widths over each other, so nothing repeats
	float roof = 0.0;
	for (float q = 0.0; q < 2.0; q += 1.0) {
		float cw = tall * (0.55 + 0.75 * q), i = floor(u / cw + q * 0.37), f = fract(u / cw + q * 0.37), r = h1(i + seed + q * 40.0);
		float high_ = tall * (0.14 + (0.86 - 0.35 * q) * pow(r, 3.0)), lean = 0.08 * tall * (0.5 - abs(f - 0.4)) * step(0.5, h1(i + 3.0));
		roof = max(roof, (high_ + lean) * step(0.05, f) * step(f, 0.45 + 0.5 * h1(i + seed + 9.0)));
		roof = max(roof, tall * (0.55 + 0.4 * r) * step(abs(f - 0.8), 0.018) * step(0.72, h1(i + 21.0)));
	}
	roof = max(roof, tall * 0.11 * (0.6 + 0.8 * n2(vec2(u / tall * 5.0, seed))));
	c = mix(c, dark, smoothstep(wide, -wide, v - roof));
	// windows: a few still up
	vec2 g = vec2(u / 2.6, v / 3.1), gi = floor(g), gf = fract(g) - 0.5;
	if (v < roof - 1.0 && v > 3.0 && h2(gi + seed) < 0.16 * busy) {
		float soft = clamp(1.4 / max(wide, 0.05), 0.0, 1.0);
		float in_ = smoothstep(0.36, 0.22, abs(gf.x)) * smoothstep(0.36, 0.2, abs(gf.y));
		c += lamp * mix(0.12, in_, soft) * (0.25 + 0.75 * h2(gi + seed + 3.0)) * 0.55 * bright * (1.0 - haze * 0.5);
	}
	// lamps by the water: near ones that stand apart, far ones that run together
	float step_ = R * 0.026, j = floor(u / step_);
	for (float q = -1.0; q <= 1.0; q += 1.0) {
		float n = j + q;
		float on = step(h1(n + seed * 3.0), 0.72 * busy + 0.1);
		vec2 at = vec2((n + 0.1 + 0.8 * h1(n + seed)) * step_, 1.4 + tall * 0.24 * pow(h1(n * 1.7 + seed), 2.0));
		float twinkle = 0.85 + 0.15 * sin(clock * (0.6 + h1(n) * 1.8) + n * 5.0);
		vec3 tint = mix(lamp, h1(n + 4.0) > 0.86 ? vec3(1.0, 0.22, 0.10) : vec3(1.0, 0.86, 0.66), h1(n + 7.0) * 0.7);
		c += tint * spot(vec2(u, v) - at, R * 0.0026, wide) * on * twinkle * bright * (0.35 + 2.2 * pow(h1(n + 2.0), 3.0)) * (1.0 - haze * 0.35);
	}
}

// a road over the water, hung from its towers
void span_(vec3 ro, vec3 rd, float px, inout vec3 c) {
	vec2 way = vec2(cos(bridge.y), sin(bridge.y));
	float t = (bridge.x - dot(ro.xz - centre.xz, way)) / dot(rd.xz, way);
	if (t < 0.0) { return; }
	vec3 p = ro + rd * t;
	float u = dot(p.xz - centre.xz, vec2(-way.y, way.x)), v = p.y - water_y, H = bridge.z, S = H * 5.5, wide = px * t;
	float f = fract(u / S) - 0.5, tower = (0.5 - abs(f)) * S;                     // metres to the nearest tower
	vec3 dark = low * 0.22;
	float cable = H * 1.05 + H * 1.6 * pow(abs(f) * 2.0, 2.0);
	c = mix(c, dark, smoothstep(wide, -wide, abs(v - H) - H * 0.05));
	c = mix(c, dark, smoothstep(wide, -wide, tower - H * 0.07) * step(v, H * 2.7));
	c = mix(c, dark, 0.7 * smoothstep(wide, -wide, abs(v - cable) - H * 0.018));
	float g = H * 0.32, i = floor(u / g);
	vec2 at = vec2((i + 0.5) * g, H * 1.12);
	c += lamp * spot(vec2(u, v) - at, H * 0.022, wide) * bright;
	float fi = ((i + 0.5) * g / S); fi = fract(fi) - 0.5;
	at.y = H * 1.05 + H * 1.6 * pow(abs(fi) * 2.0, 2.0);
	c += lamp * spot(vec2(u, v) - at, H * 0.018, wide) * 0.7 * bright;
}

void steamer(vec3 ro, vec3 rd, float px, inout vec3 c) {
	float t = (-78.0 - ro.x) / rd.x;
	if (t < 0.0) { return; }
	vec3 p = ro + rd * t;
	float L = 26.0, at = mod(clock * 0.35 + 34.0, 190.0) - 95.0, u = (p.z - at) / L, v = p.y - water_y, wide = px * t;
	if (abs(u) > 0.62 || v > 12.0 || v < 0.0) { return; }
	vec3 dark = vec3(0.010, 0.009, 0.009);
	float body = v < 1.6 ? 0.5 : (v < 4.2 ? 0.45 : (v < 6.6 ? 0.38 : (v < 8.0 ? 0.08 : 0.0)));
	float stack = (abs(u + 0.22) < 0.012 || abs(u + 0.17) < 0.012) && v < 10.5 ? 1.0 : 0.0;
	c = mix(c, dark, max(stack, smoothstep(wide, -wide, (abs(u) - body) * L)));
	for (float k = 0.0; k < 2.0; k += 1.0) {
		float y = 2.9 + k * 2.4, g = 1.5, i = floor(u * L / g);
		if (abs((i + 0.5) * g / L) < 0.43 - 0.06 * k) {
			c += lamp * spot(vec2(u * L - (i + 0.5) * g, v - y), 0.15, wide) * 0.8 * bright;
		}
	}
	float wheel = length(vec2((u - 0.52) * L, v - 2.0));
	c = mix(c, vec3(0.05, 0.012, 0.008), smoothstep(wide, -wide, abs(wheel - 1.7) - 0.35));
}

vec3 out_there(vec3 ro, vec3 rd, float px) {
	vec3 c = sky(rd);
	bank(ro, rd, 420.0, 11.0, 34.0, 0.9, px, c);
	if (bridge.w > 0.5) { span_(ro, rd, px, c); }
	bank(ro, rd, 190.0, 5.0, 17.0, 0.8, px, c);
	if (boat > 0.5) { steamer(ro, rd, px, c); }
	return c;
}

void vertex() {
	w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 ro = CAMERA_POSITION_WORLD, rd = normalize(w - ro);
	float px = max(length(fwidth(rd)), 0.0004);
	vec3 c;
	float t = rd.y < -0.0005 ? (water_y - ro.y) / rd.y : 1e6;
	vec3 q = ro + rd * t;
	if (t < 420.0 && dot(q.xz, shore.xy) > shore.z && length(q.xz - centre.xz) < 186.0) {
		// the river: it lengthens every light toward the eye
		float far = 1.0 - exp(-t / 60.0);
		vec2 s = q.xz * vec2(0.55, 0.55);
		float a = n2(s * vec2(1.0, 2.2) + clock * vec2(0.22, 0.10)) + 0.5 * n2(s * 3.1 - clock * vec2(0.18, 0.31)) - 0.75;
		float b = n2(s * vec2(2.0, 0.9) - clock * vec2(0.12, 0.21)) - 0.5;
		vec3 up = vec3(rd.x, -rd.y, rd.z);
		c = vec3(0.0);
		for (float k = 0.0; k < 5.0; k += 1.0) {
			vec3 r = up;
			r.y = abs(r.y + (a * 0.07 + (k - 2.0) * 0.030) * (0.5 + far));
			r.x += b * 0.010; r.z += b * 0.010;
			c += out_there(q, normalize(r), px * 2.5);
		}
		c = c / 5.0 * (0.95 + 0.7 * a) + vec3(0.0025, 0.003, 0.004);
		if (boat > 0.5) { steamer(ro, rd, px, c); }
	} else {
		c = out_there(ro, rd, px);
		if (rd.y < 0.0) {
			c = mix(c, vec3(0.006, 0.005, 0.005), smoothstep(0.0, 0.03, -rd.y) * step(dot(q.xz, shore.xy), shore.z));
		}
	}
	ALBEDO = c;
}
