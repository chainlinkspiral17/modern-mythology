extends Node3D
## MapSpot — a place on Frasier's model city, made of blocks of light the way
## Imp is (draft 1, 2026-12-24). Andy: "Can we do something like the imp for
## some of the locations on the map of interest … as 3D pixelarts with
## animations and such? I want the map to feel alive and always have something
## interesting to look at and discover."
## One file a place in scripts/vn/spots/: it paints cells with put(), box() and
## glyphs(), and moves its loose parts in _alive(). Everything is drawn in one
## go: a batch of cubes, plus a second small one for the glow round its lamps.
##
##   var s := preload("res://scripts/vn/spots/SpotCasino.gd").new()
##   add_child(s); s.position = …          its street is y 0, its front is +z
##   s.come(true)                          up out of the table; false: back into it
##   s.look(true)                          somebody is looking at it: it is a little brighter, and in a moment it shows what it hides
##   s.discover()                          shows it now
##   s.lift = 24; s.from_y = 0.702         before it is added: it stands on a pile of salvage so many cells high (MapStack.gd)
##   s.every = 40.0                        how rarely it does so by itself (seconds); 0: never
##
## Kinds that go by a lamp name it in w: lamps[0..7] are the place's own to set.
## Cells are Imp's size. No files: every place is built here when it is asked for.

const V := 0.0084
const Pile := preload("res://scripts/vn/MapStack.gd")
enum { STONE, WINDOW, NEON, CHASE, LAMP, WHEEL, SCREEN, GLASS, LEAF, SMOKE, BURST, NOTE, TRACE, GLINT, FOAM, EYE, STATIC, MOTE, CODE, ROW, FILL, TINY, TYPE, SPARK }
const RIGS := 16
const LAMPS := 8

const SKIN := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
uniform mat4 home;                         // from the world into the place's own metres
uniform mat4 rig[16];                      // its loose parts
uniform float lamp[8];
uniform float cell = 0.0084;
uniform float tall = 0.4;
uniform float clock = 0.0;
uniform float here = 1.0;                  // how much of it has come up
uniform float torn = 0.0;
uniform float apart = 0.0;                 // its blocks lose hold of each other
uniform vec2 weak = vec2(0.0, 15.0);       // the parts that can
uniform float neon = 1.0;
uniform vec3 neon_tone = vec3(1.0, 0.2, 0.3);
uniform float burst = 99.0;                // seconds since it last showed what it hides
uniform float turn = 0.0;                  // a wheel of colours, in turns
uniform float quick = 0.0;                 // 0..1: the running lights run
uniform float woken = 0.0;
uniform float awake = 1.0;                 // 0: it dozes, 1: it is up and about
uniform float wave = 9.0;                  // seconds since it began to wake
uniform vec3 under = vec3(1.0, 0.50, 0.13);      // the light that comes up from the streets round it
uniform vec3 glass = vec3(0.0);            // and from a monitor it stands on, whose glass is this many cells up
uniform float glass_at = 0.0;
uniform float wind = 1.0;
uniform float air = 1.0;                   // 0: nothing drifts over it
uniform vec4 wash_at = vec4(0.0, 0.0, 0.0, 1.0);  // one light of its own that moves or flares: where, and how far it reaches
uniform vec3 wash = vec3(0.0);
varying flat vec3 tint;
varying flat float line;
varying flat float hot;
float h(float n) { return fract(sin(n * 91.3458) * 47453.5453); }
vec3 h3(float n) { return vec3(h(n), h(n + 17.0), h(n + 43.0)); }
void vertex() {
	int part = int(INSTANCE_CUSTOM.x + 0.5);
	float seed = INSTANCE_CUSTOM.y;
	int kind = int(INSTANCE_CUSTOM.z + 0.5);
	float w = INSTANCE_CUSTOM.w;
	vec3 was = (home * MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec3 p = was;
	float big = 1.0;
	float fade = 1.0;
	vec3 c = COLOR.rgb;
	float row = was.y / cell;
	hot = 0.0;
	float high = clamp(was.y / tall, 0.0, 1.0);
	float lit = smoothstep(0.0, 0.24, awake - (seed * 0.46 + high * 0.30));      // its lights come on from the ground up, and go out one at a time
	if (kind == 8) {                                       // leaves and moss: w is how far they go
		p.x += sin(clock * 0.9 + was.y * 40.0 + was.x * 25.0) * w * cell * wind;
		p.z += cos(clock * 0.7 + was.x * 30.0) * w * cell * 0.6 * wind;
	}
	if (kind == 9) {                                       // smoke: a puff shares a seed; w is how high it goes, in cells
		float age = fract(clock * 0.085 + seed);
		float lean = age * age;
		p.y += age * w * cell;
		p.x += (lean * 9.0 + sin(clock * 0.6 + seed * 20.0 + age * 5.0) * 1.4 * age) * cell;
		p += (h3(float(INSTANCE_ID)) - 0.5) * cell * 5.0 * age;
		big = smoothstep(0.0, 0.10, age) * (0.75 + 0.5 * age) * (1.0 - smoothstep(0.45, 1.0, age)) * mix(0.55, 1.0, awake);
	}
	if (kind == 10) {                                      // confetti: thrown once, flutters, falls
		float t = burst - seed * 0.45;
		vec3 v = (h3(float(INSTANCE_ID) * 0.37 + 5.0) - vec3(0.5, 0.0, 0.35)) * vec3(52.0, 44.0, 34.0) + vec3(0.0, 16.0, 6.0);
		float drag = (1.0 - exp(-1.5 * t)) / 1.5;
		p += (v * drag + vec3(sin(t * 5.0 + seed * 40.0) * 1.6, -5.4 * t * t * 0.55 * (0.7 + 0.6 * seed), cos(t * 4.0 + seed * 30.0) * 1.6)) * cell;
		big = step(0.0, t) * smoothstep(0.0, 0.08, t) * (1.0 - smoothstep(3.0, 4.2, t + seed * 0.5)) * 0.85;
		fade = 0.72 + 0.55 * abs(sin(t * 7.0 + seed * 50.0));
	}
	if (kind == 11) {                                      // a note of music drifts out of a door: its blocks share a seed; w is the lane
		float age = fract(clock * mix(0.060, 0.082, seed) + seed * 3.0);
		p += vec3(sin(age * 6.0 + seed * 9.0) * 2.0 + (w - 0.5) * 2.0 * (6.0 + 24.0 * pow(age, 0.8)), age * 27.0, 3.0 + 6.0 * age) * cell;
		big = smoothstep(0.0, 0.10, age) * (1.0 - smoothstep(0.62, 0.95, age)) * 0.92 * lit;
		hot = 1.0;
	}
	if (kind == 14) {                                      // water a paddle throws; w: how much of it there is just now goes by lamp[7]
		float age = fract(clock * 0.8 + seed);
		p += vec3(-age * (3.0 + 6.0 * w), age * (5.0 + 4.0 * w) - 11.0 * age * age, (w - 0.5) * 4.0 * age) * cell;
		big = (1.0 - age) * lamp[7] * 0.8;
	}
	if (kind == 17) {                                      // dust, moths, noise: it wanders w cells round its place, and lamp[7] calls it to it
		vec3 q = h3(seed * 713.0 + 3.0) * 2.0 - 1.0;
		q += 0.45 * vec3(sin(clock * (0.5 + seed) + seed * 50.0), sin(clock * (0.4 + 0.7 * seed) + seed * 90.0), cos(clock * (0.6 + 0.5 * seed) + seed * 70.0));
		p += q * w * cell * (1.0 - lamp[7]);
		big = 0.34 + 0.30 * h(seed * 17.0) + 0.16 * max(lamp[7], 0.0);
		fade = 0.74 + 0.34 * sin(clock * (1.0 + 3.0 * seed) + seed * 60.0) + 0.6 * max(lamp[7], 0.0);
		hot = 1.0;
	}
	if (kind == 9 || kind == 10 || kind == 11 || kind == 17) { big *= air; }
	if (kind == 19) { big = mix(0.30, 1.0, smoothstep(0.9 + w * 4.2, 1.15 + w * 4.2, burst) * (1.0 - smoothstep(7.4 + w * 2.6, 7.9 + w * 2.6, burst))); }
	if (kind == 23) {                                      // as it wakes, light runs up out of the streets round it
		float t = (wave - seed * 0.8) / mix(1.1, 1.9, h(seed * 31.0));
		p.xz *= 1.0 - 0.42 * t;
		p.x += sin(t * 7.0 + seed * 40.0) * cell * 1.2;
		p.y += tall * (0.45 + 0.85 * h(seed * 77.0)) * pow(max(t, 0.0), 0.75);
		big = 0.62 * smoothstep(0.0, 0.10, t) * (1.0 - smoothstep(0.55, 1.0, t));
		hot = 1.0;
	} else if (kind >= 21) { big = (kind == 21 ? 0.5 : seed) * (w < 1.5 ? 1.0 : smoothstep(0.0, 0.06, lamp[int(w - 1.5)])); }      // small things and lettering: half a block, or as large as the seed says; with a lamp that is out, it is not there
	float front = (part == 0 && kind < 9) ? exp(-pow((high - (wave - 0.15) * 0.85) * 8.0, 2.0)) : 0.0;      // the wave that goes up it as it wakes
	big *= 1.0 + 0.24 * front;
	mat3 turned = mat3(rig[part]);
	vec3 mid = (rig[part] * vec4(p, 1.0)).xyz;
	// a block shows three sides at most, so three is all it has: it turns them to whoever looks
	vec3 eye = (home * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz - mid;
	vec3 side = (eye * turned);
	side = vec3(side.x < 0.0 ? -1.0 : 1.0, side.y < 0.0 ? -1.0 : 1.0, side.z < 0.0 ? -1.0 : 1.0);
	vec3 n = normalize(turned * (NORMAL * side) + vec3(0.0, 1e-9, 0.0));
	bool held = kind == 4 && w < 0.5;                      // lamp 0 never lets go: whatever else comes apart, it stays where it is
	held = held || float(part) < weak.x || float(part) > weak.y;
	float loose = held ? 0.0 : apart * smoothstep(seed * 0.5, seed * 0.5 + 0.5, apart);
	vec3 where_ = h3(seed * 311.0 + float(part)) - vec3(0.5, 0.35, 0.5);
	mid += (where_ * vec3(17.0, 15.0, 15.0) + vec3(sin(clock * 0.9 + seed * 60.0), cos(clock * 0.7 + seed * 40.0), sin(clock * 0.8 + seed * 90.0)) * 1.5) * cell * loose;
	big *= 1.0 - mix(0.45, 0.80, h(seed * 91.0)) * loose;
	// it comes up out of the streets from the ground to the top, and is green light before it is anything else
	float order = clamp(was.y / tall, 0.0, 1.0) * 0.62 + seed * 0.20;
	float come = kind == 4 && w < 0.5 ? smoothstep(0.0, 0.1, here) : smoothstep(order, order + 0.16, here);
	big *= come;
	mid.y -= (1.0 - come) * cell * 7.0;
	float beat = floor(clock * 11.0);
	float tear = held ? 0.0 : step(1.0 - 0.16 * torn - 0.0006, h(floor(mid.y / cell) * 3.1 + beat)) * (h(row + beat * 1.7) - 0.5);
	mid.x += tear * cell * (2.5 + 10.0 * torn);
	vec3 v = VERTEX * side * big;
	if (kind == 13) {                                      // it lies flat
		v *= vec3(1.5, 0.25, 1.0);
	}
	if (kind == 15) { v *= 0.42; }                         // an eye: smaller than a block, and there when its lamp is
	VERTEX = mid + turned * v - was;

	float key = max(dot(n, normalize(vec3(-0.45, 0.70, 0.55))), 0.0);
	float low = exp(-max(mid.y / cell, 0.0) / 11.0) * (1.0 - 0.70 * abs(n.y));
	vec3 light = vec3(0.24, 0.205, 0.20) + vec3(0.78, 0.62, 0.44) * key * key + under * low * 1.15;
	light += glass * exp(-max(row - glass_at, 0.0) / 4.0) * step(glass_at + 0.5, row) * (1.0 - 0.5 * abs(n.y));
	vec3 to = wash_at.xyz - mid;
	light += wash * exp(-dot(to, to) / (wash_at.w * wash_at.w) * 2.0) * (0.30 + 0.70 * max(dot(n, normalize(to)), 0.0));
	if (kind == 0) {
		c = c * light + under * low * low * 0.05 + neon_tone * COLOR.a * neon * 0.70;
	} else if (kind == 8) {
		c = c * (light * 1.2 + 0.15);
	} else if (kind == 1) {                                // a window: w is how likely somebody is in
		float t = clock * 0.055 + seed * 9.0;
		float a = step(h(floor(t) * 1.7 + seed * 71.0), w);
		float b = step(h(floor(t + 1.0) * 1.7 + seed * 71.0), w);
		float on = mix(a, b, smoothstep(0.96, 1.0, fract(t)));
		on *= mix(step(h(seed * 37.0), 0.45), 1.0, lit);
		c = mix(vec3(0.035, 0.035, 0.050), c * (1.30 + 0.07 * sin(clock * 1.3 + seed * 50.0)), on);
		hot = on;
	} else if (kind == 2) {
		if (abs(w) > 0.5) {                                  // letters that read from one side only: w +1 in front, -1 behind
			VERTEX = mix(-was + mid, VERTEX, smoothstep(-0.02, 0.06, dot(normalize(eye), turned * vec3(0.0, 0.0, sign(w)))));
		}
		float a = neon * mix(0.36, 1.0, lit);
		c *= mix(0.13, 1.30, a);
		hot = a;
	} else if (kind == 3) {                                // bulbs that run after each other; w is the place in the row
		float k = pow(0.5 + 0.5 * cos(6.28318 * (w - clock * mix(0.33, 1.5, quick))), 5.0);
		k *= mix(0.12, 1.0, lit);
		c *= mix(0.20, 1.35, max(k, quick * 0.35));
		hot = k;
	} else if (kind == 4 || kind == 15) {
		float a = lamp[int(w + 0.5)] * (w < 0.5 ? 1.0 : mix(0.42, 1.0, lit));      // but never lamp 0
		c *= a;
		hot = min(a, 1.0);
	} else if (kind == 5) {                                // a roulette wheel: w its angle in turns, COLOR.a how far out
		float seg = floor(fract(w - turn) * 20.0);
		vec3 red = vec3(0.95, 0.09, 0.13);
		vec3 dark = vec3(0.075, 0.055, 0.075);
		c = seg < 0.5 ? vec3(1.0, 0.80, 0.24) : (mod(seg, 2.0) < 0.5 ? dark : red);
		c *= mix(0.60, 1.05, smoothstep(0.3, 0.9, COLOR.a));
	} else if (kind == 6) {                                // glass of an old monitor
		float roll = fract(was.z / cell * 0.031 - clock * 0.13);
		c *= 0.55 + 0.25 * step(0.5, fract(was.z / cell * 0.5)) + 0.55 * exp(-roll * 9.0) + 0.10 * sin(clock * 9.0);
		hot = 0.5;
	} else if (kind == 7) {                                // stained glass: a light behind it that somebody carries; w which lamp it goes by
		c *= (0.62 + 0.38 * sin(clock * 0.5 + was.x * 55.0 + was.y * 70.0 + seed * 1.2)) * (0.35 + 0.95 * lamp[int(w + 0.5)]);
		hot = 0.8;
	} else if (kind == 9) {
		c = c * (light * 0.8 + 0.1);
	} else if (kind == 12) {                               // the board it stands on: current goes along its traces
		float run = exp(-fract(w - clock * 0.10) * 16.0);
		run += quick * exp(-fract(w * 2.0 - clock * 0.9) * 5.0);
		c = c * light + vec3(0.30, 1.0, 0.55) * run * 0.75;
	} else if (kind == 13) {                               // crushed blue glass with a light under it
		float s = 0.5 + 0.5 * sin(clock * (0.6 + seed) + seed * 40.0);
		c *= 0.05 + 1.1 * pow(s, 9.0) * step(0.35, h(seed * 7.0));
	} else if (kind == 14) {
		c *= 0.9;
	} else if (kind == 16) {                               // a screen full of noise; w says which of three signs this block belongs to (1, 2, 4): lamp[6] how plain it is, lamp[7] which
		float t = floor(clock * 13.0);
		float q = h(seed * 977.0 + t * 0.731);
		float band = exp(-fract(was.y / cell * 0.045 + clock * 0.21) * 7.0);
		vec3 grey = vec3(0.70, 0.74, 0.66) * (0.10 + 0.62 * q * q + 0.22 * band);
		float mine = mod(floor(w / exp2(floor(lamp[7] + 0.5))), 2.0);
		grey *= mix(0.34, 1.0, lit);
		c = mix(grey, mix(grey * 0.22, vec3(1.0, 0.97, 0.84) * (1.08 + 0.12 * q), mine), lamp[6]);
		hot = 0.6;
	} else if (kind == 17) {
		c *= 1.15;
	} else if (kind == 18) {                               // a window that for a moment runs with code: lamp[6]
		float fall = fract(was.y / cell * 0.31 + h(floor(was.x / cell) * 3.7 + floor(was.z / cell) * 1.3) * 7.0 + clock * 1.3);
		vec3 code = vec3(0.10, 1.0, 0.46) * (0.26 + 1.25 * fall * fall * fall) + vec3(0.45) * step(0.90, fall);
		c = mix(c * (1.15 + 0.06 * sin(clock * 1.1)), code, lamp[6]);
		hot = 1.0;
	} else if (kind == 19) {                               // lights that come on along a row, one after another, and go the same way; w: the place in it
		float a = smoothstep(0.9 + w * 4.2, 1.15 + w * 4.2, burst) * (1.0 - smoothstep(7.4 + w * 2.6, 7.9 + w * 2.6, burst));
		c *= 0.05 + a * (1.12 + 0.16 * sin(clock * 9.0 + seed * 40.0) * sin(clock * 5.3 + seed * 9.0));
		hot = a;
	} else if (kind == 20) {                               // what is in a glass: 0..1 how high in the one (lamp[6] full), 1..2 in the other (lamp[7])
		float a = w < 1.0 ? smoothstep(-0.02, 0.05, lamp[6] - w) : smoothstep(-0.02, 0.05, lamp[7] - (w - 1.0));
		c *= mix(0.055, 1.25 + 0.10 * sin(clock * 3.0 + was.x * 90.0), a);
		hot = a;
	} else if (kind == 23) {
		c *= 1.25;
	} else if (kind >= 21) {                               // 0 painted, 1 lit with the neon, 2 and up: with a lamp (0 first)
		if (w < 0.5) { c = c * light; }
		else { float a = (w < 1.5 ? neon : lamp[int(w - 1.5)]) * (w > 1.5 && w < 2.5 ? 1.0 : mix(0.30, 1.0, lit)); c *= mix(0.12, 1.30, min(a, 1.0)) * max(a, 1.0); hot = min(a, 1.0); }
	}
	c *= mix(0.78, 1.06, smoothstep(0.0, 1.0, awake));
	c += (vec3(0.10, 0.62, 0.32) + c * 0.9) * front * 0.75;
	c = mix(vec3(0.26, 0.95, 0.50), c, smoothstep(0.55, 1.0, come));          // Imp's green
	c = mix(c, c * 0.35 + vec3(0.03, 0.17, 0.09), loose * 0.8);
	tint = c * fade * (1.0 + 0.16 * woken);
	line = row;
}
void fragment() {
	vec2 e = min(UV, 1.0 - UV);
	float px = max(fwidth(UV.x), fwidth(UV.y));
	float rim = smoothstep(0.02, 0.02 + max(0.09, px), min(e.x, e.y));
	float grid = mix(0.74, 1.0, rim);
	grid = mix(grid, 0.93, smoothstep(0.16, 0.45, px));       // far off the seams melt into the block: no shimmer
	float scan = 0.975 + 0.025 * sin(line * 2.2 - clock * 7.0);
	ALBEDO = tint * mix(grid, 1.0, hot * 0.45) * scan;
}
"""

const HALO := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform mat4 home;
uniform mat4 away;
uniform mat4 rig[16];
uniform float lamp[8];
uniform float neon = 1.0;
uniform float here = 1.0;
uniform float apart = 0.0;
uniform float burst = 99.0;
uniform float awake = 1.0;
varying flat vec3 tone;
varying flat float beam;
void vertex() {
	int part = int(INSTANCE_CUSTOM.x + 0.5);
	int kind = int(INSTANCE_CUSTOM.y + 0.5);
	beam = kind >= 8 ? 1.0 : 0.0;
	bool lies = kind % 8 >= 4;
	kind = kind % 4;
	vec3 was = (home * MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec3 mid = (away * rig[part] * vec4(was, 1.0)).xyz;
	float k = 1.0;
	if (kind == 1) { k = neon; }
	if (kind == 2) { k = lamp[int(INSTANCE_CUSTOM.w + 0.5)]; }
	if (kind == 3) { k = smoothstep(0.9 + INSTANCE_CUSTOM.w * 4.2, 1.15 + INSTANCE_CUSTOM.w * 4.2, burst) * (1.0 - smoothstep(7.4 + INSTANCE_CUSTOM.w * 2.6, 7.9 + INSTANCE_CUSTOM.w * 2.6, burst)); }
	k *= smoothstep(0.7, 1.0, here) * (kind == 2 && INSTANCE_CUSTOM.w < 0.5 ? 1.0 : 1.0 - 0.8 * apart);
	if (!(kind == 2 && INSTANCE_CUSTOM.w < 0.5)) { k *= mix(0.34, 1.0, smoothstep(0.15, 0.95, awake)); }
	tone = COLOR.rgb * k;
	if (lies) { mid += mat3(away) * vec3(VERTEX.x * COLOR.a, 0.0, VERTEX.y) * INSTANCE_CUSTOM.z; }
	if (beam > 0.5) {                                      // light thrown along its part's own x: as long as it reaches, wider the farther
		vec3 along = normalize(mat3(away) * (mat3(rig[part]) * vec3(1.0, 0.0, 0.0)));
		vec3 across = normalize(cross(along, CAMERA_POSITION_WORLD - mid));
		float u = VERTEX.x * 0.5 + 0.5;
		mid += (along * u + across * VERTEX.y * COLOR.a * (0.10 + 0.90 * u)) * INSTANCE_CUSTOM.z;
		lies = true;
	}
	vec3 v = (VIEW_MATRIX * vec4(mid, 1.0)).xyz;
	if (!lies) {
		v += vec3(VERTEX.xy, 0.0) * INSTANCE_CUSTOM.z * vec3(COLOR.a, 1.0, 1.0);
		v.z += 0.02;
	}
	POSITION = PROJECTION_MATRIX * vec4(v, 1.0);
}
void fragment() {
	float d = length(UV * 2.0 - 1.0);
	float a = max(0.0, 1.0 - d);
	a = a * a * (0.35 + 0.65 * a);
	if (beam > 0.5) {
		float over = UV.y * 2.0 - 1.0;
		a = pow(max(0.0, 1.0 - over * over), 2.0) * (1.0 - UV.x) * (1.0 - 0.5 * UV.x);
	}
	ALBEDO = tone * a;
}
"""

static var _skin: Shader
static var _halo: Shader
static var _cube: ArrayMesh

var every := 40.0
var lift := 0                              # how high the pile under it is, in cells
var from_y := 0.0                          # and where the street is that the pile comes up out of
var here := 0.0
var going := false
var aside := false                         # it is there, but not for this camera
var air := 1.0                             # 0: nothing drifts over it, no smoke, no fireflies
var clock := 0.0
var neon := 1.0
var torn := 0.0
var apart := 0.0
var burst := 99.0
var turn := 0.0
var quick := 0.0
var wind := 1.0
var awake := 1.0                           # how far up it is just now; what it is told goes into up
var up := true                             # left alone it is always up: CityLights says when it dozes
var level := 1.0                           # how bright and quick it is at most: less while somebody talks
var wash := Color(0, 0, 0)
var wash_at := Vector3.ZERO                 # in cells
var wash_far := 20.0
var lamps := PackedFloat32Array([1, 1, 1, 1, 1, 1, 1, 1])
var rigs: Array[Transform3D] = []
var count := 0                             # how many blocks it takes
var rng := RandomNumberGenerator.new()     # its own: a film of it is the same twice
var _pen := 0                              # which loose part is being painted
var _cells: Array[Dictionary] = []         # for each part: place -> [colour, kind, w, seed]
var _more: Array = []                      # blocks that may share a place: [part, place, colour, kind, w, seed]
var _glow: Array = []
var _mat: ShaderMaterial
var _halo_mat: ShaderMaterial
var _woken := 0.0
var _wave := 9.0
var _looked := false
var _looked_for := 0.0
var _next := 0.0
var _tone := Color(1.0, 0.2, 0.3)          # its neon, on what is round it
var _glass := Color(0, 0, 0)
var _glass_at := 0.0
var _weak := Vector2(0, 15)
var _tall := 40.0
var _built := false
var _data := PackedFloat32Array()
var _glows := PackedFloat32Array()
var _pile: RefCounted
var _pile_mat: ShaderMaterial


func _init() -> void:
	set_meta("alive", true)
	rng.seed = hash((get_script() as Script).resource_path)      # each its own
	for i in RIGS:
		rigs.append(Transform3D.IDENTITY)
		_cells.append({})


## paints and works out its blocks; touches nothing outside itself, so it may run on another thread before it is added
func build() -> void:
	if not _built:
		_built = true
		_paint()
		part(0)
		if lift > 0:
			_pile = Pile.new()
			var wide := 0
			for at: Vector3i in _cells[0]:
				wide = maxi(wide, maxi(absi(at.x), absi(at.z)))
			_pile.build(lift, wide, hash((get_script() as Script).resource_path) % 9973)
		var half := 0
		for at: Vector3i in _cells[0]:
			half = maxi(half, maxi(absi(at.x), absi(at.z)))
		for i in 34:
			var a := i * TAU / 34.0 + h(i) * 0.15
			var to := Vector2(cos(a), sin(a)) / maxf(absf(cos(a)), absf(sin(a))) * (half - 0.5)
			loose(Vector3(to.x, 1.0, to.y), Color(0.30, 0.98, 0.56) if i % 3 != 0 else Color(1.0, 0.72, 0.30), SPARK, 0.0, h(i * 3.1 + half))
		_bake()


func _ready() -> void:
	build()
	_mount()
	_next = every * rng.randf_range(0.35, 0.7)
	clock = rng.randf() * 40.0             # no two places keep the same time
	_push()


# ── what a place says for itself ────────────────────────────────────────

## paints its cells
func _paint() -> void:
	pass


## moves what moves
func _alive(_delta: float) -> void:
	pass


## what it hides begins
func _found() -> void:
	pass


# ── what others may ask of it ───────────────────────────────────────────

func come(yes := true) -> void:
	going = not yes


## up and about, or dozing: its lights, its pace and all that comes out of it
func wake(yes := true) -> void:
	if yes and not up:
		_wave = 0.0
	up = yes


func look(yes: bool) -> void:
	if yes and not _looked:
		_looked_for = 0.0
	_looked = yes


func discover() -> void:
	if burst > 6.0:
		wake()
		burst = 0.0
		_next = every * rng.randf_range(0.8, 1.3)
		_found()


# ── painting ────────────────────────────────────────────────────────────

static func h(n: float) -> float:
	return fposmod(sin(n * 91.3458 + 1.7) * 47453.5453, 1.0)


func part(n: int) -> void:
	_pen = n


func put(x: int, y: int, z: int, c: Color, kind := STONE, w := 0.0, seed_ := -1.0) -> void:
	_cells[_pen][Vector3i(x, y, z)] = [c, kind, w, seed_]


func cut(x0: int, y0: int, z0: int, x1: int, y1: int, z1: int) -> void:
	for x in range(x0, x1 + 1):
		for y in range(y0, y1 + 1):
			for z in range(z0, z1 + 1):
				_cells[_pen].erase(Vector3i(x, y, z))


func box(x0: int, y0: int, z0: int, x1: int, y1: int, z1: int, c: Color, kind := STONE, w := 0.0, seed_ := -1.0) -> void:
	var d := _cells[_pen]
	for x in range(x0, x1 + 1):
		for y in range(y0, y1 + 1):
			for z in range(z0, z1 + 1):
				if (x == x0 or x == x1 or y == y0 or y == y1 or z == z0 or z == z1):
					d[Vector3i(x, y, z)] = [c, kind, w, seed_]


## a block that may share its place with others: smoke, confetti, notes
func loose(at: Vector3, c: Color, kind: int, w: float, seed_: float) -> void:
	_more.append([_pen, at, c, kind, w, seed_])


## rows of text, "#" a block; the first row is the top one. across: +1 reads from the front, -1 from behind
func glyphs(rows: Array, x: int, top: int, z: int, c: Color, kind := NEON, across := 1, w := 0.0) -> void:
	for r in rows.size():
		var s := String(rows[r])
		for i in s.length():
			if s[i] == "#":
				put(x + across * i, top - r, z, c, kind, w)


## the light round a lamp: kind 0 always, 1 with the neon, 2 with a lamp; + 4: it lies on the ground instead of standing in the air
func glow(at: Vector3, r: float, c: Color, kind := 0, w := 0.0, wide := 1.0) -> void:
	_glow.append([_pen, at, r, c, kind, w, wide])


static func grain(c: Color, x: int, y: int, z: int, much := 0.07) -> Color:
	var k := 1.0 + ((1.0 if (x + y * 3 + z) % 2 == 0 else -0.6) * 0.5 + (h(x * 13.0 + y * 57.0 + z * 101.0) - 0.5) * 1.6) * much
	return Color(c.r * k, c.g * k, c.b * k, c.a)


# ── from cells to one batch ─────────────────────────────────────────────

const SIDES: Array[Vector3i] = [Vector3i(1, 0, 0), Vector3i(-1, 0, 0), Vector3i(0, 1, 0), Vector3i(0, -1, 0), Vector3i(0, 0, 1), Vector3i(0, 0, -1)]

func _bake() -> void:
	var rows: Array = []                   # [place, colour, part, seed, kind, w]
	var top := 1.0
	for p in RIGS:
		var d := _cells[p]
		if d.is_empty():
			continue
		# light that lies on what is next to a lit thing
		var warm := {}
		var red := {}
		for at: Vector3i in d:
			var c: Array = d[at]
			var kind: int = c[1]
			if kind != WINDOW and kind != NEON and kind != CHASE and kind != GLASS and kind != LAMP and kind != SCREEN:
				continue
			var reach := 4 if kind == NEON else 3
			for x in range(-reach, reach + 1):
				for y in range(-reach, reach + 1):
					for z in range(-reach, reach + 1):
						var far := x * x + y * y + z * z
						if far == 0 or far > reach * reach:
							continue
						var q := at + Vector3i(x, y, z)
						if not d.has(q) or int(d[q][1]) != STONE:
							continue
						if kind == NEON:
							red[q] = float(red.get(q, 0.0)) + 0.30 / far
						else:
							var cc: Color = c[0]
							warm[q] = (warm.get(q, Vector3.ZERO) as Vector3) + Vector3(cc.r, cc.g, cc.b) * ((0.16 if kind == CHASE else 0.22) / far)
		for at: Vector3i in d:
			var open := 0
			for s: Vector3i in SIDES:
				if not d.has(at + s):
					open += 1
			if open == 0:
				continue
			var c: Array = d[at]
			var col: Color = c[0]
			if int(c[1]) == STONE:
				var shut := 0              # corners are darker
				for x in range(-1, 2):
					for z in range(-1, 2):
						if d.has(at + Vector3i(x, 1, z)):
							shut += 1
						if d.has(at + Vector3i(x, 0, z)):
							shut += 1
				var dim := 1.0 - 0.045 * maxf(0.0, shut - 5.0)
				col = grain(col, at.x, at.y, at.z)
				var k := (warm.get(at, Vector3.ZERO) as Vector3).limit_length(0.85)
				col = Color(col.r * dim * (1.0 + k.x) + k.x * 0.10, col.g * dim * (1.0 + k.y) + k.y * 0.10, col.b * dim * (1.0 + k.z) + k.z * 0.10, minf(float(red.get(at, 0.0)), 1.0))
			rows.append([Vector3(at) * V, col, p, float(c[3]) if float(c[3]) >= 0.0 else h(at.x * 3.0 + at.y * 7.0 + at.z * 13.0 + 11.0), c[1], c[2]])
			top = maxf(top, at.y)
	for m: Array in _more:
		rows.append([(m[1] as Vector3) * V, m[2], m[0], m[5], m[3], m[4]])
	_tall = top
	count = rows.size()
	var data := PackedFloat32Array()
	data.resize(count * 20)
	for i in count:
		var r: Array = rows[i]
		var at: Vector3 = r[0]
		var c: Color = r[1]
		var o := i * 20
		data[o] = 1.0
		data[o + 3] = at.x
		data[o + 5] = 1.0
		data[o + 7] = at.y
		data[o + 10] = 1.0
		data[o + 11] = at.z
		data[o + 12] = c.r
		data[o + 13] = c.g
		data[o + 14] = c.b
		data[o + 15] = c.a
		data[o + 16] = r[2]
		data[o + 17] = r[3]
		data[o + 18] = r[4]
		data[o + 19] = r[5]
	_data = data
	for m: Array in _glow:
		var at: Vector3 = m[1] * V
		var c: Color = m[3]
		_glows.append_array([1, 0, 0, at.x, 0, 1, 0, at.y, 0, 0, 1, at.z, c.r, c.g, c.b, m[6], m[0], m[4], float(m[2]) * V, m[5]])
	_cells.clear()
	_more.clear()
	_glow.clear()


func _mount() -> void:
	if _skin == null:
		_skin = Shader.new()
		_skin.code = SKIN
		_halo = Shader.new()
		_halo.code = HALO
		_cube = _make_cube()
	_mat = ShaderMaterial.new()
	_mat.shader = _skin
	_mat.set_shader_parameter("cell", V)
	_mat.set_shader_parameter("tall", _tall * V)
	_mat.set_shader_parameter("neon_tone", Vector3(_tone.r, _tone.g, _tone.b))
	_mat.set_shader_parameter("glass", Vector3(_glass.r, _glass.g, _glass.b))
	_mat.set_shader_parameter("glass_at", _glass_at)
	_mat.set_shader_parameter("weak", _weak)
	_mat.render_priority = 1
	_batch(_data, count, _cube, _mat)
	if not _glows.is_empty():
		_halo_mat = ShaderMaterial.new()
		_halo_mat.shader = _halo
		_halo_mat.render_priority = 2
		var quad := QuadMesh.new()
		quad.size = Vector2(2, 2)
		_batch(_glows, _glows.size() / 20, quad, _halo_mat)
	_data = PackedFloat32Array()
	_glows = PackedFloat32Array()
	if _pile != null:
		_pile_mat = ShaderMaterial.new()
		add_child(_pile.body(_pile_mat))
		_pile = null


func _batch(data: PackedFloat32Array, n: int, mesh: Mesh, mat: ShaderMaterial) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = mesh
	mm.instance_count = n
	mm.buffer = data
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = mat
	mi.custom_aabb = AABB(Vector3(-0.36, -0.06, -0.36), Vector3(0.72, 0.80, 0.72))
	add_child(mi)


## the three sides of a block that anybody sees at once, each with its own corners 0..1
static func _make_cube() -> ArrayMesh:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var uv := PackedVector2Array()
	var idx := PackedInt32Array()
	for s: Vector3i in [Vector3i(1, 0, 0), Vector3i(0, 1, 0), Vector3i(0, 0, 1)]:
		var out := Vector3(s)
		var a := Vector3(out.y, out.z, out.x)
		var b := out.cross(a)
		var o := v.size()
		for q: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			v.append((out + a * q.x + b * q.y) * V * 0.5)
			n.append(out)
			uv.append(q * 0.5 + Vector2(0.5, 0.5))
		idx.append_array([o, o + 2, o + 1, o, o + 3, o + 2])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = n
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m


# ── every frame ─────────────────────────────────────────────────────────

func _process(delta: float) -> void:
	var real := delta
	var showing := burst < 13.0
	burst += delta
	_wave += delta
	awake = move_toward(awake, level if up or showing else 0.0, delta * (0.42 if up or showing else 0.20))
	delta *= 1.0 if showing else lerpf(0.30, 1.0, smoothstep(0.0, 1.0, awake))      # it does not stop when it dozes: it goes slowly
	clock += delta
	here = clampf(here + real * (-0.55 if going else (0.34 if lift == 0 else 0.26)), 0.0, 1.0)
	visible = here > 0.002 and not aside
	if not visible:
		return
	_woken = lerpf(_woken, 1.0 if _looked else 0.0, 1.0 - exp(-3.0 * real))
	if here >= 1.0:
		if _looked:                            # not at once: whoever stays a moment sees it
			_looked_for += real
			if _looked_for > 1.4 and _looked_for - real <= 1.4:
				discover()
		if every > 0.0:
			_next -= real
			if _next <= 0.0:
				discover()
	_alive(delta)
	_push()


## how far the pile has come up, and how far what stands on it: the pile first
func _ups() -> Vector2:
	return Vector2(1.0 if lift == 0 else smoothstep(0.0, 0.55, here), here if lift == 0 else clampf((here - 0.35) / 0.65, 0.0, 1.0))


func _push() -> void:
	var ups := _ups()
	if lift > 0:
		position.y = from_y + (lift + 0.5) * V * ups.x
	var in_ := global_transform.affine_inverse()
	if _pile_mat != null:
		for q: Array in [["home", in_], ["clock", clock], ["awake", awake], ["wave", _wave], ["woken", _woken], ["rise", ups.x], ["street", -(lift + 0.5) * V * ups.x]]:
			_pile_mat.set_shader_parameter(q[0], q[1])
	for m: ShaderMaterial in [_mat, _halo_mat]:
		if m == null:
			continue
		m.set_shader_parameter("home", in_)
		m.set_shader_parameter("rig", rigs)
		m.set_shader_parameter("lamp", lamps)
		m.set_shader_parameter("neon", neon)
		m.set_shader_parameter("here", ups.y)
		m.set_shader_parameter("apart", apart)
		m.set_shader_parameter("awake", awake)
	_mat.set_shader_parameter("clock", clock)
	_mat.set_shader_parameter("torn", torn + (1.0 - ups.y) * 0.5)
	_mat.set_shader_parameter("burst", burst)
	_mat.set_shader_parameter("wave", _wave - (0.0 if lift == 0 else 0.45))      # the light goes up the pile before it goes up the place
	_mat.set_shader_parameter("wind", wind * lerpf(0.5, 1.15, awake))
	_mat.set_shader_parameter("wash", Vector3(wash.r, wash.g, wash.b))
	_mat.set_shader_parameter("wash_at", Vector4(wash_at.x * V, wash_at.y * V, wash_at.z * V, wash_far * V))
	_mat.set_shader_parameter("turn", turn)
	_mat.set_shader_parameter("quick", quick)
	_mat.set_shader_parameter("woken", _woken)
	_mat.set_shader_parameter("air", air)
	if _halo_mat != null:
		_halo_mat.set_shader_parameter("away", global_transform)
		_halo_mat.set_shader_parameter("burst", burst)


## places inside a place are given in cells
static func at_(x: float, y: float, z: float) -> Transform3D:
	return Transform3D(Basis.IDENTITY, Vector3(x, y, z) * V)


## turned about a point of its own
static func about(p: Vector3, b: Basis, by := Vector3.ZERO) -> Transform3D:
	return Transform3D(b, (p - b * p + by) * V)


## a sign with a bad heart: on, mostly
static func sputter(t: float, seed_: float) -> float:
	var gate := sin(t * 0.37 + seed_) + sin(t * 0.83 + 2.0 + seed_) + sin(t * 0.21 + 4.0)
	var pulse := 0.92 + 0.08 * sin(t * 2.2 + seed_)
	if gate > 1.9 and sin(t * 31.0) + sin(t * 47.0) > 0.2:
		return 0.12
	return pulse


## the board every place stands on: a corner of a motherboard, its traces gone gold
func board(x0: int, z0: int, x1: int, z1: int, c := Color(0.035, 0.095, 0.070)) -> void:
	for x in range(x0, x1 + 1):
		for z in range(z0, z1 + 1):
			if (x == x0 or x == x1) and (z == z0 or z == z1):
				continue
			var lane := h(floorf(z / 4.0) * 3.3 + x0)
			var trace := (posmod(z, 4) == 1 and h(floorf(x / 7.0) * 5.1 + floorf(z / 4.0)) > 0.45) or (posmod(x, 7) == 3 and h(floorf(z / 6.0) * 2.7 + floorf(x / 7.0)) > 0.62)
			if trace:
				put(x, 0, z, Color(0.52, 0.37, 0.13), TRACE, fposmod((x + z) * 0.021 + lane, 1.0))
			else:
				var rim := clampf(1.0 - minf(minf(x - x0, x1 - x), minf(z - z0, z1 - z)) / 7.0, 0.0, 1.0)      # the streets shine in over its edge
				put(x, 0, z, c.lerp(Color(0.62, 0.32, 0.07), rim * rim * (0.35 + 0.5 * h(floorf(x / 2.0) * 3.1 + floorf(z / 2.0) * 7.7))))
