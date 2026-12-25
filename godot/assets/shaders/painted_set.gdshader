// painted_set.gdshader — the set wearing its paint (draft 1, 2026-12-24).
// One look-up a pixel into the picture tools/splat/paint_set.py laid over the
// room's own shape. The picture holds square roots, so the darks do not band.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;

uniform sampler2D paint : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float sharp = 0.45;              // how far it leans to the finer size: paint may be crisp, it is not a screen door
uniform float grain = 1.0;
uniform int clears = 0;                  // boxes nothing is painted in: a loose bit where somebody stands, the glass of a window (StageBeyond.gd is behind it)
uniform vec3 clear_low[14];
uniform vec3 clear_high[14];
uniform int lights = 0;                  // what breathes in the room (StageLife.gd): place and reach, colour, how far above or below itself just now
uniform vec4 light_at[10];
uniform vec3 light_colour[10];
uniform float light_on[10];
uniform vec3 from = vec3(0.0);           // a loose piece: where in the room its own middle is
uniform float energy = 0.0;              // a place that is alive by itself: Frasier's model city (Andy: "lit up with particle effects or a shader to make it feel alive with energy and light")
uniform vec3 energy_low;
uniform vec3 energy_high;
uniform float street = 0.72;             // how high its streets are
uniform float clock = 0.0;
uniform float streams = 0.0;             // what only he can see ("overlaid now with streams of pulsing data"): a shot's fx "streams"
varying vec3 at;

float h1(float n) { return fract(sin(n * 91.3458) * 47453.5453); }
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y); }
// a light that runs down one street: a bright head and a tail
float run(float along, float line, float t) {
	float a = 0.0;
	for (int k = 0; k < 2; k++) {
		float s = h1(line * 7.31 + float(k) * 3.7);
		float fast = mix(0.16, 0.42, h1(line + float(k) * 11.0)) * (s > 0.5 ? 1.0 : -1.0);
		float x = fract((along - fast * t) * 0.42 + s * 5.0);
		x = fast > 0.0 ? 1.0 - x : x;
		a += exp(-x * 26.0) + 0.16 * exp(-x * 5.0);
	}
	return a;
}

void vertex() {
	at = VERTEX + from;
}

void fragment() {
	for (int k = 0; k < clears; k++) {
		if (all(greaterThan(at, clear_low[k])) && all(lessThan(at, clear_high[k]))) {
			discard;
		}
	}
	// where the camera comes closer than the paintings were fine, the paint would melt: there it goes on as paint does, in small strokes and a tooth
	vec2 grid = vec2(textureSize(paint, 0));
	float per = max(length(dFdx(UV) * grid), length(dFdy(UV) * grid));       // spots of paint to a pixel of the screen
	float close = grain * smoothstep(0.62, 0.16, per);
	vec2 uv = UV;
	float tooth = 0.0;
	if (close > 0.01) {
		vec3 up = abs(normalize(cross(dFdx(at), dFdy(at))));
		vec2 p = up.y > max(up.x, up.z) ? at.xz : up.x > up.z ? at.zy : at.xy;
		float wide = max(length(dFdx(p)), length(dFdy(p)));                  // a pixel, in metres: nothing finer than that
		vec2 turn = vec2(n2(p * 23.0), n2(p * 23.0 + 31.7)) - 0.5;
		vec2 q = mat2(vec2(0.96, 0.28), vec2(-0.28, 0.96)) * p + turn * 0.012;
		float s1 = n2(q * vec2(150.0, 620.0));                                // strokes: longer than they are wide
		float s2 = n2(q * vec2(980.0, 410.0) + 9.3);
		vec2 off = (vec2(s1, n2(q * vec2(150.0, 620.0) + 57.1)) - 0.5) * 2.1 + (vec2(s2, s1) - 0.5) * 0.9;
		off *= min(1.0, 0.004 * per / max(wide, 1e-5));                          // coarse paint would grow fur: a stroke is never longer than some millimetres
		uv += off / grid * close * smoothstep(1.0 / 350.0, 1.0 / 1100.0, wide);
		tooth = ((s1 - 0.5) * smoothstep(1.0 / 500.0, 1.0 / 1300.0, wide) + (s2 - 0.5) * 0.8 * smoothstep(1.0 / 700.0, 1.0 / 2000.0, wide)) * close;
	}
	vec3 r = texture(paint, uv, -sharp).rgb;
	r *= 1.0 + 0.20 * tooth;
	r *= r;
	for (int k = 0; k < lights; k++) {
		vec3 to = at - light_at[k].xyz;
		float near = exp(-dot(to, to) / (light_at[k].w * light_at[k].w) * 2.0) * light_on[k];
		r += r * mix(vec3(1.0), light_colour[k], 0.5) * near + light_colour[k] * max(near, 0.0) * 0.018;
	}
	if (energy > 0.0 && all(greaterThan(at, energy_low)) && all(lessThan(at, energy_high))) {
		vec3 up = normalize(cross(dFdx(at), dFdy(at)));
		vec2 e = min(at.xz - energy_low.xz, energy_high.xz - at.xz);
		float in_ = smoothstep(0.0, 0.10, min(e.x, e.y)) * energy;
		float lum = dot(r, vec3(0.3, 0.6, 0.1));
		// what is painted lit swells as a slow wave goes over the town, block by block
		float d = length(at.xz - (energy_low.xz + energy_high.xz) * 0.5);
		float wave = 0.5 + 0.5 * sin(d * 4.2 - clock * 0.9 + n2(at.xz * 2.2 + clock * 0.05) * 5.0);
		float block = h2(floor(at.xz * 6.5) + floor(at.y * 9.0) * 17.0);
		float blink = smoothstep(0.35, 1.0, sin(clock * mix(0.25, 1.1, block) + block * 40.0));
		r += r * smoothstep(0.05, 0.32, lum) * in_ * (0.15 + 1.0 * wave * wave + 0.9 * blink);
		if (streams > 0.0 && abs(up.y) < 0.5) {                    // and up the houses: thin lines that climb, one here, one there
			float wall = abs(up.x) > abs(up.z) ? at.z : at.x;
			float col = floor(wall / 0.021);
			float on_ = step(0.80, h1(col * 1.7 + block * 13.0));
			float x = fract(wall / 0.021) - 0.5;
			float fw = max(fwidth(wall) / 0.021 * 0.8, 0.10);
			float climb = fract(at.y * 2.4 - clock * mix(0.25, 0.7, h1(col + 4.0)) + h1(col) * 7.0);
			r += vec3(0.20, 0.95, 0.72) * on_ * exp(-x * x / (fw * fw)) * pow(climb, 5.0) * streams * in_ * 1.1 * min(1.0, 0.10 / fw + 0.3);
		}
		// and current runs down the streets: a city that is a circuit
		if (abs(up.y) > 0.8 && at.y < street + 0.035) {
			const float S = 0.13;
			vec2 g = at.xz / S;
			vec2 line = floor(g);
			vec2 off = (fract(g) - 0.5) * S;
			vec2 fine = fwidth(at.xz) * 0.7 + 0.0022;
			float a = step(0.30, h1(line.y + 3.0)) * exp(-off.y * off.y / (fine.y * fine.y)) * run(at.x, line.y, clock);
			float b = step(0.45, h1(line.x + 57.0)) * exp(-off.x * off.x / (fine.x * fine.x)) * run(at.z, line.x + 40.0, clock);
			float thin = 0.0022 / max(fine.x, fine.y);
			vec3 tone = mix(vec3(1.0, 0.62, 0.22), vec3(0.30, 0.85, 1.0), step(0.80, h1(line.x * 0.0 + line.y + 9.0)));
			r += (tone * a + vec3(1.0, 0.55, 0.18) * b) * in_ * (0.35 + 0.65 * thin) * 0.75;
			if (streams > 0.0) {                                    // every street, both ways at once, green and cold as a tube
				float c = exp(-off.y * off.y / (fine.y * fine.y * 2.2)) * (0.10 + run(at.x * 1.7 + 0.3, line.y + 90.0, clock * 1.5)) + exp(-off.x * off.x / (fine.x * fine.x * 2.2)) * (0.10 + run(at.z * 1.7, line.x + 140.0, clock * 1.5));
				float beat = 0.6 + 0.4 * sin(clock * 1.7 - d * 5.0);
				r += mix(vec3(0.16, 0.95, 0.62), vec3(0.30, 0.80, 1.0), n2(at.xz * 1.6)) * c * beat * streams * in_ * (0.35 + 0.65 * thin) * 1.5;
			}
		}
	}
	ALBEDO = max(r, vec3(0.0));
}
