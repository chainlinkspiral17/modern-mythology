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
uniform mat3 turned = mat3(1.0);         // and how far it has turned (a door on its hinge)
uniform float energy = 0.0;              // a place that is alive by itself: Frasier's model city (Andy: "lit up with particle effects or a shader to make it feel alive with energy and light")
uniform vec3 energy_low;
uniform vec3 energy_high;
uniform float street = 0.72;             // how high its streets are
uniform float clock = 0.0;
uniform float streams = 0.0;             // what only he can see ("overlaid now with streams of pulsing data"): a shot's fx "streams"
uniform sampler2D paint_eve : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float eve = 0.0;                  // how far the evening has come in, where a room was lit twice (NAME.eve.bin beside NAME.set.bin; StageDay.gd)
uniform float dayed = 0.0;               // the hour in the room (StageDay.gd): the paint has one light in it, this is another
uniform vec4 glass = vec4(-0.8, 0.8, 0.8, 2.3);
uniform float glass_z = -1000.0;
uniform vec3 sun_way = vec3(0.0, 0.0, 1.0);
uniform vec3 sun_tone = vec3(0.0);
uniform vec3 in_gain = vec3(1.0);
uniform float in_sat = 1.0;
uniform vec3 out_gain = vec3(1.0);
uniform float out_sat = 1.0;
uniform vec3 out_lift = vec3(0.0);
uniform bool evened = false;             // a room painted by day, in the evening (a set's "evening"): outdoors goes dark, and the sun is off its floor
uniform vec3 home_low;                   // the room itself: whatever lies out of this box is outdoors
uniform vec3 home_high;
uniform vec3 dusk = vec3(0.1, 0.13, 0.28);
uniform float floor_top = 0.05;          // below this it is floor
uniform float sun_cap = 0.12;            // no spot of it is brighter than this
uniform vec3 floor_tone = vec3(1.0, 0.62, 0.42);
uniform bool all_over = false;           // the sun lies on the walls too: every spot of the room is held under the cap
uniform int lamps_on = 0;                     // and its lamps light the paint again: place and reach, tone (times how far it is turned up)
uniform vec4 lamp_at[6];
uniform vec3 lamp_tone[6];
uniform vec3 gloom = vec3(1.0);          // what is left without a lamp
uniform float fan = 0.0;                 // how dark the shadow of a ceiling fan is on the ceiling (StageLife "spin", its "shade")
uniform sampler2D fan_cast : filter_linear, repeat_disable;      // the whole of it, blades, arms, housing and rod, thrown up from below (StageLife draws it each frame)
uniform vec4 fan_over;                   // where on the ceiling that picture lies: middle x and z, half its width, how high the ceiling is
uniform float fan_soft = 0.05;
uniform int leaves = 0;                  // painted shadows of leaves that stir a little (StageLife "leaves"): boxes round them; the wall's own grain stays where it is
uniform vec3 leaf_low[8];
uniform vec3 leaf_high[8];
uniform float leaf_far = 0.014;          // metres
uniform int sways = 0;                   // curtains: they hang from the top of their box and stir at the hem
uniform vec3 sway_low[4];
uniform vec3 sway_high[4];
uniform float sway_far = 0.012;
uniform float wind = 0.0;                // its own clock
uniform bool felt = false;               // a set that says which way each corner faces and how it shines (SplatScene "feel")
uniform bool whole = false;              // packed since 2026-12-31: all it says of its shine arrives (SplatScene _felt). An older set keeps the look it was passed with
uniform int shines = 0;                  // the lamps and windows that show in what is polished
uniform vec4 shine_at[12];               // where, how much
uniform vec3 shine_colour[12];
uniform bool woven = false;              // a set that says what each thing is like close up (tools/splat/bungalow/weave.py, SplatScene "weave")
uniform sampler2DArray weave : filter_linear_mipmap_anisotropic, repeat_enable;
#include "res://assets/shaders/set_around.gdshaderinc"
const float WIDE[8] = {1.0, 0.30, 0.062, 0.21, 0.42, 0.11, 0.105, 0.085};      // how many metres a square of it is: none, wood, cloth, board, plaster, paper, rug, leather
const float TELLS[8] = {0.0, 0.70, 0.70, 0.55, 0.65, 1.0, 0.85, 0.8};            // how much its light and dark shows
const float LEANS[8] = {0.0, 0.34, 0.36, 0.16, 0.20, 0.40, 0.55, 0.45};        // how much its slopes do
varying flat vec2 woof;
varying vec3 at;
varying vec3 faces;
varying vec2 polish;                     // how much it shines, how dull it is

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

// The lines that begin with //@city are places where scripts/vn/CityLights.gd puts a few lines of its own, for Frasier's model city.
// Leave each where it is: the end of vertex(), the start of fragment(), after in_, before ALBEDO. tools/CityCheck.tscn says when one is gone.
uniform float neon = 1.0;                 // a sign that flickers: what glows red in this box
uniform vec3 neon_low = vec3(1.0);
uniform vec3 neon_high = vec3(0.0);
uniform int wets = 0;                    // planks and asphalt under rain, out of doors: [from this height, to this height] of each level. The river's own mirror (RealPlace.gd) lies in them too
uniform vec2 wet_at[4];
uniform sampler2D mirror : filter_linear, repeat_disable;
uniform sampler2D mirror_soft : filter_linear, repeat_disable;
#include "res://assets/shaders/real_mirror.gdshaderinc"
//@city head
void vertex() {
	at = VERTEX + from;
	if (felt) {
		vec2 o = CUSTOM0.xy * 2.0 - 1.0;
		faces = vec3(o, 1.0 - abs(o.x) - abs(o.y));
		if (faces.z < 0.0) {
			faces.xy = (1.0 - abs(faces.yx)) * vec2(faces.x < 0.0 ? -1.0 : 1.0, faces.y < 0.0 ? -1.0 : 1.0);
		}
		polish = CUSTOM0.zw;
	}
	woof = UV2;
	for (int k = 0; k < sways; k++) {
		if (all(greaterThan(at, sway_low[k])) && all(lessThan(at, sway_high[k]))) {
			float hang = (sway_high[k].y - at.y) / (sway_high[k].y - sway_low[k].y);
			float blow = 0.55 + 0.45 * sin(wind * 0.31 + float(k) * 1.9);
			VERTEX.z += sway_far * hang * hang * blow * (sin(wind * 0.83 + at.x * 3.1 + float(k)) + 0.4 * sin(wind * 1.37 + at.x * 8.0));
			VERTEX.x += sway_far * 0.35 * hang * hang * blow * sin(wind * 0.67 + at.x * 5.0);
		}
	}
	//@city vertex
}

void fragment() {
	//@city fragment
	bool under = false;                                                      // this is the mirror's own look at it
	float soaked = 0.0;
	vec3 world = vec3(0.0);
	if (wets > 0) {
		world = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
		under = INV_VIEW_MATRIX[3].y < mirror_at;
		if (under && world.y < mirror_at - 0.03) { discard; }               // what lies lower than the mirror is not over it
		for (int k = 0; k < wets; k++) { soaked = max(soaked, step(wet_at[k].x, world.y) * step(world.y, wet_at[k].y)); }
		if (under && soaked > 0.5) { discard; }                             // from under the water one would see the boards' backs and not the lamps over them
		soaked *= smoothstep(0.90, 0.97, abs(normalize(faces).y)) * smoothstep(0.30, 0.55, polish.x);
	}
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
	int stuff = woven ? int(woof.x + 0.01) : 0;
	float bare = stuff > 15 ? 0.24 : 1.0;                                      // painted over, glazed: the wood or the clay under it only hints (tools/splat/touch.py adds 16)
	stuff = stuff % 16;
	int metal_ = stuff > 7 ? stuff - 7 : 0;                                  // 1 brass, 2 silver, 3 gilt and bronze (weave.py's list ends before them)
	float fine_ = 1.0;                                                       // 11: cloth, but fine linen
	if (stuff == 11) {
		metal_ = 0;
		stuff = 2;
		fine_ = 0.42;
	} else if (stuff > 7) {
		stuff = 0;
	}
	if (close > 0.01 && stuff == 0 && metal_ == 0) {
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
	tooth *= 1.0 - smoothstep(0.90, 0.985, max(r.r, max(r.g, r.b)));       // a lamp has no grain
	if (eve > 0.0) {                                             // the same things in the evening's light
		r = mix(r, texture(paint_eve, uv, -sharp).rgb, eve);
	}
	r *= 1.0 + 0.20 * tooth;
	r *= r;
	vec3 leans = vec3(0.0);                                                  // how the thing's own grain turns its face here
	float streak = 1.0;                                                      // old varnish over wood: a lamp lies in it in strokes along the grain, as in his paintings, not as a smooth spot
	bool waxed = rounded && stuff == 1;
	if (waxed && polish.x > 0.004) {
		vec2 m = UV * grid / woof.y;
		m = fract(woof.x) > 0.25 ? m.yx : m;
		vec2 wide = fwidth(m);
		float a_ = n2(m * vec2(46.0, 2.2) + 3.1);
		float b_ = n2(m * vec2(170.0, 6.0) + 17.0);
		float c_ = n2(m * vec2(520.0, 17.0) + 41.0);
		streak += (a_ - 0.5) * 0.7 * smoothstep(0.020, 0.008, wide.x) + (b_ - 0.5) * 1.1 * smoothstep(0.0055, 0.0022, wide.x) + (c_ - 0.5) * 0.8 * smoothstep(0.0018, 0.0007, wide.x);
		streak = max(streak, 0.06);
	}
	if (stuff > 0) {
		float in_ = smoothstep(1.5, 0.55, per) * bare;
		if (in_ > 0.01) {
			vec2 m = UV * grid / woof.y;
			bool across = fract(woof.x) > 0.25;
			vec3 t = texture(weave, vec3((across ? m.yx : m) / (WIDE[stuff] * fine_), float(stuff - 1))).rgb * 2.0 - 1.0;
			r *= max(1.0 + TELLS[stuff] * in_ * mix(0.35, 1.0, step(1.0, fine_)) * t.r, 0.12);
			vec2 s = (across ? t.bg : t.gb) * LEANS[stuff] * in_;
			vec3 px = dFdx(at);
			vec3 py = dFdy(at);
			vec3 nn = normalize(cross(py, px));
			vec2 ux = dFdx(m);
			vec2 uy = dFdy(m);
			vec3 a_ = cross(py, nn);
			vec3 b_ = cross(nn, px);
			vec3 tu = a_ * ux.x + b_ * uy.x;
			vec3 tv = a_ * ux.y + b_ * uy.y;
			float big = inversesqrt(max(max(dot(tu, tu), dot(tv, tv)), 1e-20));
			leans = -(tu * s.x + tv * s.y) * big * 2.2;
			if (felt && shines > 0) {                                        // and the lamps and windows of the room lie across it
				vec3 here = from + turned * (at - from);
				vec3 n = normalize(turned * faces);
				n *= dot(n, INV_VIEW_MATRIX[3].xyz - (MODEL_MATRIX * vec4(at - from, 1.0)).xyz) < 0.0 ? -1.0 : 1.0;
				vec3 n2_ = normalize(n + turned * leans);
				float flat_ = 0.10;
				float bumped = 0.10;
				for (int k = 0; k < shines; k++) {
					vec3 to = shine_at[k].xyz - here;
					float d2 = dot(to, to);
					float much = shine_at[k].w * dot(shine_colour[k], vec3(0.3, 0.6, 0.1)) * inversesqrt(d2) / (0.3 + d2);
					flat_ += much * max(dot(n, to) + 0.15, 0.0);
					bumped += much * max(dot(n2_, to) + 0.15, 0.0);
				}
				r *= clamp(bumped / flat_, 0.45, 1.7);
			}
		}
	}
	for (int k = 0; k < lights; k++) {
		vec3 to = at - light_at[k].xyz;
		float near = exp(-dot(to, to) / (light_at[k].w * light_at[k].w) * 2.0) * light_on[k];
		r += r * mix(vec3(1.0), light_colour[k], 0.5) * near + light_colour[k] * max(near, 0.0) * 0.018;
	}
	if (felt && polish.x > 0.004 && shines > 0) {              // varnish, brass, glass over a picture: the lamps show in it, and go along as one walks by
		vec3 here = from + turned * (at - from);
		vec3 n = normalize(turned * (faces + leans * 0.35));
		vec3 v = normalize((INV_VIEW_MATRIX[3].xyz) - (MODEL_MATRIX * vec4(at - from, 1.0)).xyz);
		n *= dot(n, v) < 0.0 ? -1.0 : 1.0;
		float dull = mix(0.05, 0.55, polish.y);
		dull += 0.10 * (texture(paint, uv, 2.0).g - 0.35);         // where the wood is worn it is duller
		float a2 = pow(clamp(dull, 0.04, 0.8), 4.0);
		vec3 bent = fwidth(n);
		a2 = whole ? min(a2 + min(dot(bent, bent) * 0.25, 0.25), 0.5) : a2;        // a thin bead turns within a pixel: its glint would break into dots
		float edge = 0.05 + 0.95 * pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 5.0);
		vec3 lit = vec3(0.0);
		float metal = whole ? smoothstep(0.90, 0.99, polish.x) : 0.0;             // brass has the lamps in it wherever it is turned, and in its own colour
		vec3 round_ = vec3(0.0);
		vec3 back = reflect(-v, n);
		bool wall = whole && abs(n.y) < 0.5 && metal < 0.5;                  // a board stands on end: the lamp runs up and down its grain
		vec3 along = wall ? normalize(vec3(0.0, 1.0, 0.0) - n * n.y) : vec3(0.0);
		float worn = whole ? clamp(texture(paint, uv).g / max(texture(paint, uv, 3.5).g, 0.02), 0.45, 1.5) : 1.0;
		for (int k = 0; k < shines; k++) {
			vec3 to = shine_at[k].xyz - here;
			float d2 = dot(to, to);
			vec3 l = to * inversesqrt(d2);
			vec3 h = normalize(l + v);
			float nh = clamp(dot(n, h), 0.0, 1.0);
			float d = nh * nh * (a2 - 1.0) + 1.0;
			float soft = a2 + 0.0016 / max(d2, 0.02);              // a lamp has a size
			d = nh * nh * (soft - 1.0) + 1.0;
			if (wall) {
				float up_ = dot(h, along);
				float side_ = dot(h, cross(n, along));
				d = nh * nh * soft + up_ * up_ * (waxed ? 0.15 : 0.30) + side_ * side_ * (waxed ? 1.5 : 2.6);
			}
			lit += shine_colour[k] * shine_at[k].w * soft / (d * d) * clamp(dot(n, l), 0.0, 1.0) / (0.35 + d2);
			if (metal > 0.0) {
				round_ += shine_colour[k] * shine_at[k].w * (pow(max(dot(back, l), 0.0), 5.0) + 0.22) / (0.9 + d2);
			}
		}
		edge = mix(edge, 0.34, metal);
		float brushed = metal_ == 2 && polish.y > 0.235 ? 1.0 : 0.0;      // steel shows its lamps with the rest of the room, below, drawn out
		round_ *= 1.0 - 0.88 * brushed;
		lit *= 1.0 - 0.80 * brushed;
		vec3 gleam = lit * mix(worn, 1.0, metal) * polish.x * polish.x * 16.0 * edge * 1.6 + round_ * metal * vec3(1.0, 0.80, 0.52) * 0.55;
		if (woven) {                                            // varnish takes the lamp up softly, it is no mirror; and an edge that turns within a pixel or two would show it as a row of dots
			gleam /= 1.0 + 30.0 * dot(bent, bent) * (1.0 - metal);
			gleam /= 1.0 + dot(gleam, vec3(0.3, 0.6, 0.1)) * mix(waxed ? 5.0 : 3.4, 1.2, metal);
			gleam *= mix(streak, 1.0, metal);
		}
		r += gleam;
	}
	if (rounded && polish.x > 0.10) {                          // the room itself in what is polished: wholly in metal, along the edge in varnish and china
		vec3 here = from + turned * (at - from);
		vec3 n = normalize(turned * (faces + leans * (metal_ > 0 ? 0.0 : 0.25)));
		vec3 v = normalize((INV_VIEW_MATRIX[3].xyz) - (MODEL_MATRIX * vec4(at - from, 1.0)).xyz);
		n *= dot(n, v) < 0.0 ? -1.0 : 1.0;
		vec3 back = reflect(-v, n);
		vec3 turns = fwidth(back);
		float lod = max(polish.y * 9.0 * (1.0 - 0.35 * polish.y), log2(max(length(turns) * 1024.0 / 6.2832, 1.0)));       // dull: a wide patch of it; small and round: the whole room in a dot
		vec3 c = room_at(here, back, lod);
		if (metal_ == 2 && polish.y > 0.235) {                    // brushed steel: a lamp lies in it drawn out long, across the grain, and worn where hands and pans have been
			vec3 way = abs(n.y) > 0.5 ? vec3(-v.x, 0.0, -v.z) : vec3(0.0, 1.0, 0.0) - n * n.y;
			way *= inversesqrt(max(dot(way, way), 1e-4));
			float worn_ = clamp(texture(paint, uv).g / max(texture(paint, uv, 4.0).g, 0.02), 0.5, 1.5);
			vec3 sum = c * 0.5;
			float all_ = 0.5;
			for (int k = 1; k < 5; k++) {
				float t = float(k) * 0.075;
				float w = exp(-float(k * k) * 0.13);
				sum += w * (room_at(here, reflect(-v, normalize(n + way * t)), max(lod - 0.8, 0.0)) + room_at(here, reflect(-v, normalize(n - way * t)), max(lod - 0.8, 0.0)));
				all_ += 2.0 * w;
			}
			c = sum / all_;
			c *= worn_ * worn_ * min(0.34 + dot(c, vec3(0.3, 0.6, 0.1)) * 0.9, 1.15);      // old steel: dark, and bright where a lamp is
		}
		float nv = clamp(dot(n, v), 0.0, 1.0);
		if (metal_ > 0) {
			vec3 tint = metal_ == 1 ? vec3(1.0, 0.84, 0.50) : (metal_ == 2 ? vec3(0.90, 0.87, 0.82) : vec3(0.80, 0.62, 0.34));
			vec3 body = r;
			r = mix(tint, vec3(1.0), pow(1.0 - nv, 5.0) * 0.7) * c * 1.15 + body * (metal_ == 3 ? 0.55 : 0.28 + 0.22 * smoothstep(0.30, 1.20, dot(body, vec3(0.3, 0.6, 0.1))));      // right under a lamp it glows
		} else {
			r += c * (0.045 + 0.75 * pow(1.0 - nv, 5.0)) * smoothstep(0.10, 0.40, polish.x);
		}
	}
	if (all(greaterThan(at, neon_low)) && all(lessThan(at, neon_high))) { r *= mix(1.0, neon, smoothstep(0.55, 0.85, 1.0 - r.g / max(r.r, 1e-3))); }
	if (soaked > 0.01) {
		vec3 to = normalize(INV_VIEW_MATRIX[3].xyz - world);
		float d = length(INV_VIEW_MATRIX[3].xyz - world);
		float foot = max(length(dFdx(world.xz)), length(dFdy(world.xz)));
		vec2 p = world.xz;
		float pool = polish.y < 0.06 ? 1.0 : 0.85 * smoothstep(0.50, 0.72, n2(p * 0.55) * 0.55 + n2(p * 1.7 + 7.0) * 0.30 + n2(p * 5.1) * 0.15);
		float e = 0.02;
		float a0 = n2(p * 9.0) + 0.5 * n2(p * 31.0);
		vec2 bent = vec2(n2((p + vec2(e, 0.0)) * 9.0) + 0.5 * n2((p + vec2(e, 0.0)) * 31.0) - a0, n2((p + vec2(0.0, e)) * 9.0) + 0.5 * n2((p + vec2(0.0, e)) * 31.0) - a0) * mix(0.34, 0.02, pool) * smoothstep(0.05, 0.012, foot);
		vec3 back = reflect(-to, normalize(vec3(bent.x, 1.0, bent.y)));
		back.y = max(back.y, 0.01);
		vec2 s = upside(world, back, lamps_off(back.y), VIEW_MATRIX, PROJECTION_MATRIX);
		vec3 clear_ = pow(texture(mirror, s).rgb, vec3(2.2));
		vec3 drawn = pow(texture(mirror_soft, s).rgb, vec3(2.2)) * 14.0;
		float brk = n2(p * vec2(1.7, 2.6)) * 0.30 + n2(p * vec2(5.3, 8.1) + 9.0) * 0.34 + mix(n2(p * 23.0), 0.5, smoothstep(0.012, 0.035, foot)) * 0.36;      // the grain breaks the streaks
		drawn *= mix(0.22, 1.7, mix(smoothstep(0.34, 0.66, brk), 0.55, smoothstep(26.0, 60.0, d)));
		drawn *= mix(0.30, 1.0, smoothstep(0.12, 0.75, max(drawn.r, max(drawn.g, drawn.b))));      // lamps draw streaks in wet stone; the sky only dims it
		clear_ *= 0.80 + 0.20 * smoothstep(0.35, 0.65, n2(p * 1.3 + 3.0));
		vec3 seen = mix(drawn, clear_, mix(0.12, 0.985, pool));
		seen *= mix(1.25, 0.95, pool) + 1.9 * smoothstep(0.22, 0.8, dot(seen, vec3(0.33)));
		seen /= 1.0 + 0.7 * max(max(seen.r, seen.g), seen.b);
		float f = 0.06 + 0.86 * pow(1.0 - clamp(to.y, 0.0, 1.0), 4.0) + 0.05 * pool;
		f = mix(f, 0.30 + 0.66 * pow(1.0 - clamp(to.y, 0.0, 1.0), 2.5), pool);                 // standing water shows what is over it, plainly
		vec3 dark_ = pow(r, vec3(2.2)) * mix(1.0, 0.45, pool);                       // light is added to light, not to what the screen makes of it
		r = pow(mix(dark_, seen, clamp(f, 0.0, 1.0) * soaked * (polish.y < 0.06 ? 1.0 : min(length(texture(paint, uv, 2.0).rgb) * 24.0, 1.0))), vec3(1.0 / 2.2));     // a joint or a hole shines with nothing; standing water always does, black as it is
	}
	if (leaves > 0) {
		vec3 face_ = abs(normalize(cross(dFdx(at), dFdy(at))));
		vec2 p = face_.x > 0.8 ? at.zy : face_.z > 0.8 ? at.xy : at.xz;
		float in_ = 0.0;
		for (int k = 0; k < leaves; k++) {
			vec3 e = min(at - leaf_low[k], leaf_high[k] - at) / max(min(leaf_high[k] - leaf_low[k], vec3(0.16)) * 0.5, vec3(1e-4));
			in_ = max(in_, clamp(min(e.x, min(e.y, e.z)), 0.0, 1.0));
		}
		if (in_ > 0.0) {
			float gust = 0.35 + 0.65 * smoothstep(0.25, 0.75, n2(vec2(wind * 0.16, 3.7)));
			vec2 away = vec2(n2(p * 6.0 + vec2(wind * 0.55, 0.0)), n2(p * 6.0 + vec2(41.3, wind * 0.47))) - 0.5;      // one twig against the next
			away += 0.8 * (vec2(n2(p * 15.0 + vec2(0.0, wind * 1.15)), n2(p * 15.0 + vec2(wind * 1.05, 17.9))) - 0.5);          // and leaf against leaf
			away += 0.5 * vec2(sin(wind * 0.45), 0.4 * sin(wind * 0.62));                                                       // and the bough they hang on
			away *= leaf_far * 1.6 * gust * in_;
			mat2 pic = mat2(dFdx(UV), dFdy(UV));
			mat2 room = mat2(dFdx(p), dFdy(p));
			if (abs(determinant(room)) > 1e-12) {
				vec2 to = pic * inverse(room) * away;
				float fine = length(to * grid) / max(length(away), 1e-5);          // spots of paint to a metre
				float lod = log2(max(fine * 0.012, 1.0));
				vec3 now = textureLod(paint, UV + to, lod).rgb;
				vec3 was = textureLod(paint, UV, lod).rgb;
				r *= clamp((now * now + 0.002) / (was * was + 0.002), vec3(0.3), vec3(3.2));
			}
		}
	}
	if (fan > 0.0 && abs(at.y - fan_over.w) < 0.03) {
		vec2 p = (at.xz - fan_over.xy) / fan_over.z;
		if (max(abs(p.x), abs(p.y)) < 0.98) {
			float turn = h2(floor(FRAGCOORD.xy)) * 6.2831853;
			float dark = 0.0;
			for (int k = 0; k < 28; k++) {
				float far = sqrt((float(k) + 0.5) / 28.0) * fan_soft / fan_over.z;
				float a = float(k) * 2.3999632 + turn;
				vec2 q = p + far * vec2(cos(a), sin(a));
				dark += texture(fan_cast, q * 0.5 + 0.5).r;
			}
			r *= 1.0 - fan * dark / 28.0;
		}
	}
	if (evened) {
		float lum = dot(r, vec3(0.30, 0.59, 0.11));
		if (any(lessThan(at, home_low)) || any(greaterThan(at, home_high))) {
			r = mix(vec3(lum), r, 0.6) * dusk;
		} else {
			float cap = sun_cap * (at.y < floor_top ? 1.0 : all_over ? 1.35 : 1000.0);
			if (cap < 100.0) {
				float keep = cap * (1.0 - exp(-lum / cap));
				vec3 wood = at.y < floor_top ? floor_tone / dot(floor_tone, vec3(0.30, 0.59, 0.11)) * keep : vec3(keep);
				r = mix(r * keep / max(lum, 1e-4), wood, at.y < floor_top ? smoothstep(0.35, 1.3, lum / cap) * 0.75 : smoothstep(0.9, 2.4, lum / cap) * 0.30);
			}
			if (lamps_on > 0) {
				vec3 face = normalize(cross(dFdx(at), dFdy(at)));
				face *= sign(dot(face, (INV_VIEW_MATRIX[3].xyz - at)));
				vec3 sum = gloom;
				for (int k = 0; k < lamps_on; k++) {
					vec3 to = lamp_at[k].xyz - at;
					float far2 = dot(to, to) / (lamp_at[k].w * lamp_at[k].w);
					float turn_ = 0.35 + 0.65 * max(dot(face, to) * inversesqrt(max(dot(to, to), 1e-4)), 0.0);
					sum += lamp_tone[k] * turn_ / (0.06 + far2 * 4.0) * exp(-far2 * 1.2);
				}
				r *= sum;
			}
		}
	}
	if (dayed > 0.5) {
		float grey = dot(r, vec3(0.30, 0.59, 0.11));
		if (at.z < glass_z) {
			r = mix(vec3(grey), r, out_sat) * out_gain + out_lift;
		} else {
			vec3 bare = r;
			r = mix(vec3(grey), r, in_sat) * in_gain;
			if (sun_tone.r > 0.001 && sun_way.z > 0.05) {          // the first sun, in the shape of the window it came through
				vec3 face = normalize(cross(dFdx(at), dFdy(at)));
				face *= sign(dot(face, (INV_VIEW_MATRIX[3].xyz - at)));
				float t = (at.z - glass_z) / sun_way.z;
				vec2 h = at.xy - sun_way.xy * t;
				float soft = 0.012 + 0.022 * t;
				vec2 a = smoothstep(glass.xy - soft, glass.xy + soft, h) * smoothstep(glass.zw + soft, glass.zw - soft, h);
				vec2 mid = abs(h - (glass.xy + glass.zw) * 0.5);
				float bars = smoothstep(0.02, 0.02 + soft * 1.6, mid.x) * smoothstep(0.02, 0.02 + soft * 1.6, mid.y);
				float leaf = 0.72 + 0.28 * smoothstep(0.3, 0.6, n2(h * 5.0 + vec2(TIME * 0.05, 0.0)));     // a tree stands before it
				r += (bare + 0.012) * sun_tone * a.x * a.y * bars * leaf * max(dot(face, -sun_way), 0.0);
			}
		}
	}
	if (energy > 0.0 && all(greaterThan(at, energy_low)) && all(lessThan(at, energy_high))) {
		vec3 up = normalize(cross(dFdx(at), dFdy(at)));
		vec2 e = min(at.xz - energy_low.xz, energy_high.xz - at.xz);
		float in_ = smoothstep(0.0, 0.10, min(e.x, e.y)) * energy;
		//@city energy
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
	//@city paint
	ALBEDO = max(r, vec3(0.0));
}
