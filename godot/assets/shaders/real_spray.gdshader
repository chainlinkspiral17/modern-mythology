// real_spray.gdshader: the water of lawn sprinklers in a real place (2026-12-28), life_spray.gdshader's way of throwing it. There the drops add their light to the picture, and where
// many lie over each other they burn like sparks; here they cover it, in the color of the sky they show, so a thick stream is water and never white fire. Every drop is one small
// streak of water that is where the clock says: thrown by its head some moments ago,
// under its own weight since. A head steps across its arc (chug, chug) and swings back,
// or is jammed and throws one thin arc. Bright where the low sun stands behind it.
// PlaceLife.gd fills it ("sprays" in a place's life file).
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform float clock = 0.0;
uniform float tall = 720.0;
uniform float bright = 1.0;
uniform vec4 haze = vec4(0.0);
uniform vec4 at[32];                      // each head's nozzle, and since when it runs (seconds of this clock; far off: not yet)
uniform vec4 arc[32];                     // from, to (radians, from east round by north), metres a second, how steeply
uniform vec4 land[32];                    // where a jammed head's water comes down: x, y, z, 1; else the ground's height in y and 0
uniform float stop[32];                   // how long after that its water is shut off
uniform vec3 sun = vec3(0.98, 0.05, 0.2); // the way to it
uniform vec3 warm = vec3(1.0, 0.62, 0.36);
uniform vec3 cool = vec3(0.50, 0.47, 0.60);
uniform float risen = 0.0;                   // the sun is up: water shows a pale sky, not the red one
varying vec2 q;
varying flat vec4 look;                        // kind, strength, half a pixel over half a width, seed
varying flat vec3 tint;

float h(float n) { return fract(sin(n * 78.233 + 1.7) * 43758.5453); }

float turned(vec4 a, float t) {           // where the head looks, t seconds after it started
	const float STEP = 0.105;
	const float TICK = 0.16;
	float n = max(1.0, floor((a.y - a.x) / STEP));
	float back = 0.75;
	float u = mod(t, n * TICK + back);
	if (u < n * TICK) {
		float k = floor(u / TICK);
		return a.x + (k + smoothstep(0.0, 0.35, u / TICK - k)) * STEP;
	}
	return mix(a.y, a.x, smoothstep(0.0, 1.0, (u - n * TICK) / back));
}

void vertex() {
	float i = float(INSTANCE_ID);
	int head = int(INSTANCE_CUSTOM.x + 0.5);
	float kind = INSTANCE_CUSTOM.y;       // 0 the jet, 1 what breaks from it near the head, 2 its fine mist, 3 what splashes up where it lands
	vec4 a = arc[head];
	vec4 l = land[head];
	bool jammed = l.w > 0.5;
	float lives = kind > 2.5 ? 0.42 : (jammed ? 0.8 : (kind > 1.5 ? 1.6 : 1.05));
	float r0 = h(i * 1.31);
	float turn = clock / lives + r0;
	float n = floor(turn);
	float s = i * 0.73 + n * 3.17;
	float age = fract(turn) * lives;
	float born = clock - age - at[head].w;
	float full = smoothstep(0.0, 1.1, born);      // the first water comes low and coughs
	float on = step(0.0, born) * (0.35 + 0.65 * full) * (full < 1.0 ? step(0.35, h(floor(born * 9.0) + float(head))) : 1.0);
	float left = stop[head] - born;       // the pressure goes: it coughs twice, then no more is thrown
	on *= step(0.0, left) * (left < 1.5 ? step(0.42, h(floor(born * 7.0) + 3.0)) : 1.0);
	float way = jammed ? a.x : turned(a, born);
	float speed = a.z * mix(0.45, 1.0, full) * mix(0.62, 1.0, smoothstep(0.0, 1.5, left));
	float up = a.w;
	float loose = jammed ? 0.55 : 1.15;
	vec3 p = at[head].xyz;
	vec3 v;
	float g = 9.8;
	float thin = 1.0;
	if (kind < 0.5) {
		speed *= 1.0 - 0.085 * loose * h(s + 1.0) * h(s + 7.0);
		way += (h(s + 2.0) - 0.5) * 0.035 * loose;
		up += (h(s + 3.0) - 0.5) * 0.045 * loose;
	} else if (kind < 1.5) {
		speed *= mix(0.30, 0.95, h(s + 1.0));
		way += (h(s + 2.0) - 0.5) * 0.34 * loose;
		up += (h(s + 3.0) - 0.35) * 0.26 * loose;
		thin = 0.62;
	} else if (kind < 2.5) {
		speed *= mix(0.45, 0.80, h(s + 1.0));
		way += (h(s + 2.0) - 0.5) * 0.20;
		g = 5.2;
	}
	v = vec3(cos(way) * cos(up), sin(up), -sin(way) * cos(up)) * speed;
	if (kind > 2.5) {
		p = l.xyz + vec3(h(s) - 0.5, 0.0, h(s + 4.0) - 0.5) * 0.05;
		v = vec3((h(s + 5.0) - 0.5) * 0.9, 0.5 + 0.9 * h(s + 6.0), (h(s + 8.0) - 0.5) * 0.9);
		v.xz += vec2(cos(a.x), -sin(a.x)) * 0.35;
		thin = 0.6;
		on *= smoothstep(0.3, 0.8, born) * step(0.9, left);
	}
	p += v * age - vec3(0.0, 0.5 * g * age * age, 0.0);
	v.y -= g * age;
	on *= step(-0.5, kind);               // -1: a drop that isn't needed
	on *= step(l.y, p.y) * (kind > 1.5 && kind < 2.5 ? 1.0 - age / lives : 1.0);
	vec3 eye = INV_VIEW_MATRIX[3].xyz;
	float d = distance(p, eye);
	float px = d * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * tall);
	vec3 to = normalize(eye - p);
	float wide;
	float long_;
	if (kind > 1.5 && kind < 2.5) {
		wide = 0.05 + 0.24 * age;
		long_ = wide;
		on *= 0.10 * smoothstep(0.02, 0.12, age);
	} else {
		float real = (0.0026 + 0.0026 * h(s + 9.0)) * thin * (jammed ? 0.45 : 0.55);
		wide = max(real, px * 0.62);
		on *= pow(real / wide, 0.72);
		long_ = max(wide, 0.5 * length(v) / 34.0);
	}
	vec3 ahead = normalize(v);
	vec3 side = cross(ahead, to);
	side = length(side) > 0.02 ? normalize(side) : normalize(cross(vec3(0.0, 1.0, 0.0), to));
	ahead = kind > 1.5 && kind < 2.5 ? cross(to, side) : ahead;
	vec3 w = p + side * VERTEX.x * wide + ahead * VERTEX.y * long_;
	on *= smoothstep(0.12, 0.35, d);
	POSITION = on > 0.0 ? PROJECTION_MATRIX * (VIEW_MATRIX * vec4(w, 1.0)) : vec4(2.0, 2.0, 2.0, 1.0);
	float behind = max(0.0, dot(-to, normalize(sun)));
	float light = 0.55 + 0.55 * h(s + 11.0) + 0.5 * step(0.93, h(s + 12.0));                 // a few drops catch the lamp or the bright east
	tint = min(mix(mix(vec3(0.50, 0.42, 0.52), vec3(0.66, 0.69, 0.66), risen), mix(vec3(0.92, 0.70, 0.62), vec3(0.96, 0.92, 0.82), risen), clamp(0.12 + 0.9 * pow(behind, 4.0), 0.0, 1.0)) * light, vec3(0.93, 0.86, 0.86));
	q = VERTEX.xy;
	look = vec4(kind, on, 0.0, s);
}

void fragment() {
	float a;
	if (look.x > 1.5 && look.x < 2.5) {
		a = max(0.0, 1.0 - dot(q, q));
		a *= a;
	} else {
		a = (1.0 - smoothstep(0.35, 1.0, abs(q.x))) * (1.0 - smoothstep(0.55, 1.0, abs(q.y)));
	}
	ALBEDO = tint;
	ALPHA = clamp(a * look.y * bright, 0.0, 1.0);
}
