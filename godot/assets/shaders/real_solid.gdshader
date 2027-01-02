// real_solid.gdshader: walls, roofs, cars, ground of a real place (draft 1, 2026-12-28). The light of the dawn and of the lamps was reckoned once in the
// real shape and stands in the corners; grain, joints and slopes come from the surfaces' own pictures; wet and shining things show the place itself.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
#include "res://assets/shaders/real_light.gdshaderinc"
uniform sampler2DArray surf : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray slope : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sky : filter_linear_mipmap, repeat_enable;
uniform sampler2D mirror : filter_linear, repeat_disable;        // the same place seen from under the road
uniform sampler2D mirror_soft : filter_linear, repeat_disable;   // and drawn out up and down
uniform sampler2DArray panes : filter_linear_mipmap_anisotropic, repeat_disable;     // his lit rooms, behind the real frames
uniform sampler2D tones : filter_nearest, repeat_disable;                             // his bricks, slates and boards: 64 of each, dark to light
uniform sampler2D band : source_color, filter_linear_mipmap_anisotropic, repeat_disable;  // the tower's lettering and creek
uniform float wet = 1.0;
uniform bool is_ground = false;
uniform float road = -0.02;
uniform vec4 tower = vec4(46.0, 38.0, 15.86, 19.36);   // where its water tower stands (x, z) and between what heights the tank's side is painted
uniform vec3 bright = vec3(0.35, 0.45, 0.0);         // which side of things the sky lights most: east, up, south
uniform bool along_z = false;                        // the road runs north and south
uniform float clock = 0.0;
uniform float lift = 0.0;                            // a door that has gone up so far, and is out of sight above this height
uniform float cut = 1.0e6;
uniform float old_paint = 0.0;                            // old paint on boards, seen close: it has come off along their edges and the grey wood shows ("air": {"old_paint": 1})
uniform float blow = 0.0;                            // the wind in the green screen
uniform vec4 etched = vec4(0.0);                        // from x, z to x, z: where a cracked sprinkler has worn a pale stripe into the walk, two summers long
uniform vec3 cut_low[10];                          // boxes of the place that are not there this time: cut along their sides, not along the triangles
uniform vec3 cut_high[10];
uniform int cuts = 0;
varying vec3 at;
varying vec3 facing;
varying vec3 own;
varying float joint;                                 // where a walk's concrete meets a drive's: 0.5 on the line, a quarter for every meter off it
varying flat float kind;
varying vec3 from_sky;
varying vec3 from_lamp;
varying float reach;                                 // how much of the risen sun comes here
varying vec3 lamp_way;

float hash2(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float soft2(vec2 p) { vec2 i = floor(p); vec2 f = p - i; f = f * f * (3.0 - 2.0 * f); return mix(mix(hash2(i), hash2(i + vec2(1.0, 0.0)), f.x), mix(hash2(i + vec2(0.0, 1.0)), hash2(i + vec2(1.0)), f.x), f.y); }
vec3 tone(float row, float id) { return pow(textureLod(tones, vec2((floor(fract(id) * 64.0) + 0.5) / 64.0, (row + 0.5) / 3.0), 0.0).rgb, vec3(2.2)); }
vec3 skyward(vec3 d, float lod) { vec2 uv = vec2(atan(d.x, -d.z) / TAU + 0.5, acos(clamp(max(d.y, 0.02), -1.0, 1.0)) / PI); return pow(textureLod(sky, uv, lod).rgb, vec3(2.2)); }

void vertex() {
	VERTEX.y += lift;
	at = VERTEX;
	facing = NORMAL;
	own = pow(CUSTOM0.rgb, vec3(2.0));
	kind = floor(CUSTOM0.a * 255.0 + 0.5);
	from_sky = CUSTOM1.rgb;
	joint = CUSTOM1.a;
	from_lamp = CUSTOM2.rgb;
	reach = CUSTOM2.a;
	if (kind == 21.0) {                                // the green screen on a fence: it is tied above and below, and the wind fills it between
		float slack = blow * sin(CUSTOM1.a * PI);
		float puff = sin(VERTEX.x * 1.1 + clock * 1.7) * 0.6 + sin(VERTEX.x * 2.7 - clock * 2.9 + VERTEX.z) * 0.3 + sin(clock * 0.61 + VERTEX.x * 0.23) * 0.7;
		VERTEX += NORMAL * puff * 0.045 * slack;
		at = VERTEX;
	}
	vec3 n = vec3(UV2, 1.0 - abs(UV2.x) - abs(UV2.y));
	if (n.z < 0.0) { n.xy = (1.0 - abs(n.yx)) * vec2(n.x >= 0.0 ? 1.0 : -1.0, n.y >= 0.0 ? 1.0 : -1.0); }
	lamp_way = normalize(n);
}

// stones, drops: one to a cell, `per` cells to a meter up close; farther off fewer and larger, so that none is ever smaller than the eye can hold still
// (a point smaller than a dot of the screen comes and goes as the camera moves). x: how near the middle of one, y: its wet top, z: which one
vec3 grains_at(vec2 p, float tall, vec2 lean) {
	vec2 c = floor(p);
	vec2 o = fract(p) - 0.5 - (vec2(hash2(c + 3.0), hash2(c + 9.0)) - 0.5) * 0.5;
	float r = mix(0.16, 0.40, hash2(c + 5.0)) * tall;
	return vec3(smoothstep(0.55, 0.1, length(o)), smoothstep(r, r * 0.30, length(o + lean)), hash2(c));
}
vec3 grains(vec2 spot, float per, float foot, float tall, vec2 lean) {
	float l = max(log2(max(foot * per * 4.0, 0.001)), 0.0);
	float s0 = per / exp2(floor(l));
	vec3 a = grains_at(spot * s0, tall, lean);
	vec3 b = grains_at(spot * s0 * 0.5 + 0.37, tall, lean);
	a.y *= step(0.60, a.z);
	b.y *= step(0.60, b.z);
	return mix(a, b, smoothstep(0.0, 1.0, fract(l)));
}
void fragment() {
	if (at.y > cut) { discard; }
	for (int k = 0; k < cuts; k++) { if (all(greaterThan(at, cut_low[k])) && all(lessThan(at, cut_high[k]))) { discard; } }
	vec3 eye = CAMERA_POSITION_WORLD;
	vec3 to = eye - at;
	float d = length(to);
	to /= d;
	vec3 n = normalize(facing);
	n *= dot(n, to) < -0.05 ? -1.0 : 1.0;
	int k = int(kind + 0.5);
	vec3 base = own;
	vec3 sl = calm(from_sky * from_sky * 2.0);
	vec3 ll = from_lamp * from_lamp * 8.0;
	vec3 u = vec3(1.0, 0.0, 0.0);
	vec3 v = vec3(0.0, 0.0, -1.0);
	if (abs(n.y) < 0.97) {
		u = normalize(vec3(n.z, 0.0, -n.x));
		u *= abs(u.x) > abs(u.z) ? sign(u.x) : sign(u.z);
		v = cross(n, u);
		v *= sign(v.y + 1e-6);
	}
	vec2 uv = UV / 1.632;
	int layer = k < 8 ? k : (k == 20 ? 5 : k == 12 ? 7 : (k == 17 ? 4 : (k == 22 ? 8 : (k == 23 ? 9 : 2))));      // 22, 23: a place's own stone, in courses and without joints (NAME.more.png)
	bool grained = k < 8 || k == 12 || k == 17 || k == 20 || k == 22 || k == 23;
	if (k > 21) { uv *= 0.5; }
	float h = 0.5;
	vec3 m = n;
	if (grained) {
		vec2 st = vec2(uv.x, -uv.y);
		if (k == 0 || k == 1) {                       // joints and laps have depth: the eye's ray goes in until it meets the brick
			float deep = (k == 0 ? 0.013 : 0.018) / 1.632;
			vec3 e = vec3(dot(to, u), dot(to, v), max(dot(to, n), 0.18));
			vec2 go = vec2(-e.x, e.y) / e.z * deep * smoothstep(14.0, 7.0, d);
			vec2 gx = dFdx(st);
			vec2 gy = dFdy(st);
			float lay = 0.0;
			float hh = textureGrad(surf, vec3(st, float(layer)), gx, gy).a;
			vec2 q = st;
			for (int i = 0; i < 8 && d < 14.0; i++) {
				if (1.0 - lay <= hh) { break; }
				lay += 0.125;
				q += go * 0.125;
				hh = textureGrad(surf, vec3(q, float(layer)), gx, gy).a;
			}
			st = q;
		}
		vec4 t = texture(surf, vec3(st, float(layer)));
		h = t.a;
		vec3 q = t.rgb * 2.0;
		if (k == 3 || k == 4 || k == 17) {
			vec4 t2 = texture(surf, vec3(st * 0.31 + 0.37, float(layer)));
			q *= mix(vec3(1.0), t2.rgb * 2.0, 0.8);
			if (k != 3 && wet < 0.5) {                 // dry, the asphalt's own picture would show itself again and again: another look at it, turned and larger, lies over it
				vec2 tn = mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * st;
				vec3 t3 = texture(surf, vec3(tn * 0.63 + 0.21, float(layer))).rgb * 2.0;
				vec3 t4 = texture(surf, vec3(tn * 1.37 + 0.53, float(layer))).rgb * 2.0;
				q = mix(vec3(1.0), (t.rgb * 2.0 + t3 + t4) / 3.0, 0.62) * (0.80 + 0.40 * soft2(at.xz * 0.7 + 5.0)) * (0.86 + 0.28 * soft2(at.xz * 3.1));
				h = mix(0.5, h, 0.5);
			}
		}
		base *= q;
		vec4 sq = texture(slope, vec3(st, float(layer)), is_ground ? 1.5 : 0.35);      // a grain finer than the screen's own dots would crawl
		vec2 s = (sq.rg - 0.5) / 0.4;
		if (k == 0 || k == 1 || k == 5) {
			float far_ = smoothstep(18.0, 46.0, d);
			float id = k == 5 ? (abs(own.b - 0.07) < 0.008 ? own.g : own.g * 17.0 + hash2(floor(vec2(UV.x / 0.142, 0.0)))) : sq.b + hash2(floor(st)) + hash2(floor(st) + 7.0);
			vec3 mine = mix(tone(float(k == 5 ? 2 : k), id), tone(float(k == 5 ? 2 : k), 0.52), far_ * 0.8);
			if (k == 0) {
				float worn = soft2(UV * vec2(0.7, 0.9)) * 0.6 + soft2(UV * vec2(2.7, 2.1)) * 0.4;
				mine = mix(vec3(0.40, 0.345, 0.30) * mix(0.62, 1.0, worn), mine * mix(0.72, 1.12, worn), smoothstep(0.35, 0.75, sq.a));
				mine *= mix(0.62, 1.0, smoothstep(0.0, 0.55, at.y + 0.25 * worn));       // the wet foot of the wall
			}
			base = mine * q;
		}
		if (k == 2) {                                  // weather: runs under the eaves, dirt that settles low
			float run = soft2(vec2(UV.x * 5.5, UV.y * 0.45)) * 0.6 + soft2(vec2(UV.x * 17.0, UV.y * 0.9)) * 0.4;
			float blot = soft2(UV * 1.3 + 4.0);
			base *= mix(vec3(0.80, 0.75, 0.68), vec3(1.14), smoothstep(0.16, 0.62, run * 0.65 + blot * 0.45)) * mix(vec3(0.55, 0.48, 0.40), vec3(1.0), smoothstep(0.02, 0.5, at.y));
			if (old_paint > 0.0 && d < 16.0) {
				float near_ = old_paint * smoothstep(16.0, 9.0, d);
				vec3 g = texture(surf, vec3(st * vec2(1.7, 2.6), 5.0)).rgb * 2.0;
				float c1 = soft2(UV * vec2(3.1, 12.0) + 9.0) * 0.45 + soft2(UV * vec2(11.0, 43.0)) * 0.35 + soft2(UV * vec2(31.0, 83.0)) * 0.2 + 0.16 * (soft2(UV * 0.9 + 2.0) - 0.5);
				float bare = smoothstep(0.745, 0.765, c1);
				float lip = smoothstep(0.725, 0.745, c1) - bare;
				vec3 wood = vec3(0.235, 0.180, 0.130) * mix(vec3(1.0), g, 0.9);
				base = mix(base * mix(vec3(1.0), g, 0.22), wood, bare * 0.85 * near_) * (1.0 - 0.35 * lip * near_);
				h = mix(h, 0.3, bare * near_);
			}
		}
		m = normalize(n - u * s.x - v * s.y);
	}
	if (bulbs > 0) { ll = bulbs_on(at, n); }
	// the slopes turn toward or away from the lamp and the bright east
	float turned = clamp(max(dot(m, lamp_way), 0.0) + 0.06, 0.0, 1.0) / clamp(max(dot(n, lamp_way), 0.0) + 0.06, 0.12, 1.0);
	ll *= mix(1.0, clamp(turned, 0.0, 2.2), 0.85);
	sl *= clamp((1.0 + dot(m, bright)) / (1.0 + dot(n, bright)), 0.4, 1.8);
	float near_ground = is_ground ? 0.0 : smoothstep(0.7, 0.0, at.y);
	float shine = 0.0;
	float dull = 0.0;
	vec3 metal = vec3(0.04);
	if (k == 13) { shine = 1.0; dull = 0.0; base *= 0.72; }
	else if (k == 19) { shine = 1.0; dull = 0.5; base *= 0.55 + 0.45 * smoothstep(-0.2, 0.6, sin(at.y * 420.0)); }
	else if (k == 9) { shine = 1.0; dull = 0.0; base *= 0.25; }
	else if (k == 14) { shine = 0.75; dull = 1.5; metal = own * 0.75; }
	else if (k == 8) { shine = 0.30; dull = 4.0; }
	else if (k == 18) { shine = 0.35; dull = 5.0; }
	else if (k == 1) { shine = 0.62 * wet; dull = 3.2; base = mix(base, vec3(dot(base, vec3(0.33))) * vec3(0.98, 1.0, 1.05), 0.65 * wet) * mix(1.0, 0.68, wet); }      // grey slate
	else if (k == 2 || k == 5 || k == 0) { shine = 0.16 * wet; dull = 6.0; }
	float crack = 0.0;
	float foot_ = max(length(dFdx(at)), length(dFdy(at)));      // how much of the ground one dot of the screen covers
	if (k == 4) {                                      // joints across the road, and the cracks that wander between them
		float j = abs(fract((along_z ? at.z : at.x) / 6.1 + 0.012 * sin((along_z ? at.x : at.z) * 1.3)) - 0.5) * 6.1;
		float cr = abs(soft2(at.xz * 0.42 + 3.0) + 0.35 * soft2(at.xz * 1.9) + 0.10 * soft2(at.xz * 7.0) + 0.05 * soft2(at.xz * 19.0) - 0.755);
		float fw = foot_ * 1.2;
		float fc = fwidth(cr) * 1.4;
		float line = max((1.0 - smoothstep(0.006, 0.022 + fw, abs(j - 0.02))) * 0.022 / (0.022 + fw * 0.6), (1.0 - smoothstep(0.003, 0.012 + fc, cr)) * 0.012 / (0.012 + fc * 0.6) * smoothstep(0.42, 0.52, soft2(at.xz * 0.21 + 11.0)));
		float cr2 = abs(soft2(at.xz * 0.9 + 31.0) + 0.45 * soft2(at.xz * 3.7 + 5.0) + 0.10 * soft2(at.xz * 13.0) - 0.79);       // finer ones that branch off them
		float fd = fwidth(cr2) * 1.4;
		line = max(line, (1.0 - smoothstep(0.002, 0.012 + fd, cr2)) * 0.012 / (0.012 + fd * 0.6) * smoothstep(0.56, 0.64, soft2(at.xz * 0.33 + 41.0)) * 0.6);
		crack = line;
		float patch_ = soft2(at.xz * 0.23 + 61.0) * 0.6 + soft2(at.xz * 0.9 + 17.0) * 0.4;           // tar put down at other times: lighter, darker
		base *= mix(0.72, 1.35, smoothstep(0.34, 0.66, patch_));
		base *= mix(1.0, 0.15, line);
		h -= line * 0.4;
	}
	float seam = 0.0;
	if (k == 3 && is_ground && n.y > 0.5 && at.y > 0.015 && at.y < 0.10) {      // (0.015: down through the cut in the curb)
		vec2 way = UV;                                   // along the street, and out from its middle: round the bulb both turn with it
		vec2 g = vec2(way.x / 1.5, way.y);                 // the walk: a tooled joint each step and a half; a drive: slabs of three meters
		float jx = abs(fract(g.x + 0.5) - 0.5) * 1.5;
		float side_ = abs(abs(way.y) - 5.0);
		if (abs(way.y) > 5.02) {
			jx = min(abs(fract((abs(way.y) - 5.0) / 2.6 + 0.5) - 0.5) * 2.6, side_);
			jx = min(jx, abs(own.b - 0.5) < 0.0 ? 9.0 : 9.0);
		} else { jx = min(jx, side_); }
		if (joint > 0.01) { jx = min(jx, abs(joint - 0.5) * 4.0); }
		float aa = fwidth(jx) + 0.0015;
		seam = 1.0 - smoothstep(0.006, 0.010 + aa, jx);
		float lip = smoothstep(0.012, 0.03, jx) * (1.0 - smoothstep(0.045, 0.075, jx));
		float stain = soft2(at.xz * 0.8) * 0.5 + soft2(at.xz * 2.9 + 5.0) * 0.3 + soft2(at.xz * 9.0) * 0.2;
		base *= mix(vec3(0.50, 0.44, 0.38), vec3(1.0, 0.97, 0.92), smoothstep(0.25, 0.68, stain)) * (1.0 + 0.10 * lip) * (0.93 + 0.14 * hash2(floor(vec2(g.x + 0.5, step(5.02, abs(way.y)) * floor((abs(way.y) - 5.0) / 2.6 + 0.5)))));
		base *= mix(0.42, 1.0, smoothstep(0.0, 0.10, abs(abs(way.y) - 5.02) + 0.06 * soft2(at.xz * 7.0) - 0.02 + step(5.05, abs(way.y))));   // soil against the lawn
		base *= mix(1.0, 0.10, seam);
		h -= seam * 0.6;
		if (etched != vec4(0.0)) {
			vec2 way_ = etched.zw - etched.xy;
			float along_ = dot(at.xz - etched.xy, way_) / dot(way_, way_);
			float off_ = distance(at.xz, etched.xy + way_ * clamp(along_, 0.0, 1.0));
			float worn = (1.0 - smoothstep(0.012, 0.050, off_ + 0.022 * (soft2(at.xz * 19.0) - 0.5))) * smoothstep(-0.05, 0.10, along_) * (1.0 - smoothstep(0.55, 1.05, along_));
			base = mix(base, vec3(0.62, 0.62, 0.63), 0.62 * worn * (0.7 + 0.5 * soft2(at.xz * 31.0)));
		}
	}
	if (k == 18) {                                     // the tank: his lettering and creek round its side, twice; plates, seams and rust elsewhere
		vec2 o = at.xz - tower.xy;
		float a = -(atan(o.y, o.x) + 2.56);
		float weather = soft2(vec2(a * 9.0, at.y * 0.25)) * 0.6 + soft2(vec2(a * 30.0, at.y * 0.5)) * 0.4;
		base = vec3(0.70, 0.71, 0.70) * mix(vec3(0.70, 0.60, 0.50), vec3(1.0), smoothstep(0.10, 0.45, weather));
		if (tower.w <= tower.z) { base = own * mix(vec3(0.74, 0.64, 0.54), vec3(1.0), smoothstep(0.10, 0.45, weather)); }      // a tank that has its letters as pieces of its own
		else if (abs(length(o) - 5.0) < 0.12 && at.y > tower.z && at.y < tower.w) { base = texture(band, vec2(fract(a / PI + 0.5), 1.0 - (at.y - tower.z) / (tower.w - tower.z))).rgb * 0.82; }
	}
	if (k == 17) { base = vec3(0.95, 0.50, 0.07) * (0.55 + 0.75 * soft2(at.xz * 6.0)) * step(0.22, soft2(at.xz * 11.0) + h * 0.3); base = max(base, vec3(0.045, 0.043, 0.045)); }
	if (k == 12) { base = own; }
	vec3 c = base * (sl * dawn + ll * lamps + sunned(m, at, from_sky * from_sky * 2.0, reach));
	if (k == 21) {                                     // woven: a fine net that lets a little of the sun through from behind
		vec2 w_ = abs(fract(vec2(dot(at, u), at.y) * 140.0) - 0.5);
		float net = mix(0.75 + 0.5 * step(0.25, w_.x) * step(0.25, w_.y), 1.0, smoothstep(0.0015, 0.005, max(length(dFdx(at)), length(dFdy(at)))));
		float fade_ = 0.8 + 0.5 * soft2(vec2(dot(at, u) * 0.6, at.y * 1.4));
		vec3 hue = mix(base, vec3(dot(base, vec3(0.33))), 0.10) * fade_;
		c = hue * (sl * dawn + ll * lamps + sunned(m, at, vec3(0.0), reach) + sun_light * sun * risen * (0.16 * max(dot(-m, normalize(sun_way)), 0.0) + 0.02)) * net;
	}
	if (k == 24) { c = own * 0.25 + own * (0.55 + 0.9 * soft2(UV * 7.0)) * mix(0.55, 1.6, step(0.0, dot(normalize(facing), to))) * min(lamps, 1.0); }      // church glass: the light behind it is stronger than the light on it
	float open_ = clamp(dot(sl, vec3(0.33)) * 5.0, 0.0, 1.0);
	if (clay > 0.5 && clay < 1.5) {
		c = vec3(0.62) * (sl * dawn * 1.6 + vec3(dot(ll, vec3(0.33))) * lamps * 0.7);
		c = vec3(dot(c, vec3(0.33)));
	} else if ((k == 0 || k == 2) && dot(normalize(facing), to) < -0.02 && at.y > 0.15 && at.y < 3.0) {
		// the inside of a house wall, through its window: plaster under a lamp that stands lower than the ceiling, darker into the corners
		float lamp_ = exp(-pow((at.y - 1.25) / 1.15, 2.0)) * (0.62 + 0.55 * soft2(at.xz * 0.55 + 3.0));
		c = mix(vec3(0.95, 0.62, 0.36), vec3(1.0, 0.52, 0.20), lamp_) * (0.030 + 0.105 * lamp_) * min(lamps, 1.0);
	} else if (k == 10 || k == 11 || k == 15) {        // lit from within
		vec3 glow = vec3(1.0, 0.50, 0.15) * 2.4;
		if (k == 10) {
			// the room stands a step behind the glass: it shifts against the frame as one goes by
			vec2 slip = vec2(-dot(to, u), dot(to, v)) / max(dot(to, n), 0.35) * 0.45 / max(own.g * 4.0, 0.6) * vec2(sign(dFdx(UV.x) * dFdx(dot(at, u)) + dFdy(UV.x) * dFdy(dot(at, u))), 0.5);
			glow = pow(texture(panes, vec3(clamp(0.5 + (UV - 0.5) * 0.78 + slip, vec2(0.02), vec2(0.98)), floor(own.r * 4.0 + 0.001))).rgb, vec3(2.2)) * 1.15;
		} else if (k == 11) {
			float pleat = 0.5 + 0.5 * sin(UV.x * 52.0 + 2.6 * soft2(UV * vec2(5.0, 0.6)) + 0.5 * soft2(UV * vec2(14.0, 1.7)));
			glow = vec3(1.0, 0.46, 0.13) * 0.34 * mix(0.42, 1.25, pleat * pleat * 0.6 + pleat * 0.4) * (0.75 + 0.5 * soft2(UV * vec2(3.0, 1.1)));
		}
		c = glow * min(lamps, 1.0);
	} else if (is_ground && n.y > 0.5 && (k == 3 || k == 4 || k == 17)) {
		// wet: the stones under a skin of water that lies smooth in the hollows and is torn by the grain elsewhere
		float pool = (k == 3 ? 0.80 : 0.85) * smoothstep(k == 3 ? 0.46 : 0.54, 0.74, soft2(at.xz * 0.55) * 0.55 + soft2(at.xz * 1.7 + 7.0) * 0.30 + soft2(at.xz * 5.1) * 0.15 + (0.5 - h) * 0.30);
		float w = wet * (k == 3 ? 0.80 : 1.0);
		c *= mix(vec3(1.0), k == 3 ? vec3(0.66, 0.58, 0.52) : (k == 17 ? vec3(0.9) : vec3(0.27, 0.215, 0.275)), w);
		vec2 grain = m.xz - n.xz;
		vec2 fine = (texture(slope, vec3(at.xz * 1.9, 4.0), 1.5).rg - 0.5) * vec2(2.5, -2.5);
		vec2 bent = (grain * 2.2 + fine * 1.1) * mix(1.0, 0.14, pool) * (k == 3 ? 0.55 : 1.0);
		vec2 fwd = normalize(-to.xz);
		float low = clamp(to.y, 0.02, 1.0);
		float along = dot(bent, fwd);
		float side = dot(bent, vec2(-fwd.y, fwd.x));
		vec2 s = vec2(SCREEN_UV.x, 1.0 - SCREEN_UV.y);
		if (at.y > road + 0.01) {                      // a drive lies higher than the road the mirror is laid for: what stands on it meets its own image
			vec4 q0 = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at, 1.0);
			vec4 q1 = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at.x, 2.0 * road - at.y, at.z, 1.0);
			s += (q1.xy / q1.w - q0.xy / q0.w) * 0.5;
		}
		float up = PROJECTION_MATRIX[1][1] * 0.5;
		vec2 o = vec2(-side * 2.0 * low * PROJECTION_MATRIX[0][0] * 0.5, along * 2.0 * up * 0.55);
		vec3 clear_ = pow(texture(mirror, clamp(s + o, vec2(0.002), vec2(0.998))).rgb, vec3(2.2));
		vec3 drawn = pow(texture(mirror_soft, clamp(s + o * vec2(1.0, 0.4), vec2(0.002), vec2(0.998))).rgb, vec3(2.2)) * 14.0;
		float grit = clamp(0.5 + (along * 1.6 + side * 0.6) * mix(1.6, 0.5, smoothstep(4.0, 30.0, d)), 0.0, 1.0);
		// the surface breaks the streaks: water stands in some of it, stones stand out of the rest
		float brk = soft2(at.xz * vec2(1.7, 2.6)) * 0.34 + mix(soft2(at.xz * vec2(5.3, 8.1) + 9.0), 0.5, smoothstep(0.03, 0.09, foot_)) * 0.36 + mix(soft2(at.xz * 23.0), 0.5, smoothstep(0.012, 0.035, foot_)) * 0.30;
		brk = mix(smoothstep(0.34, 0.64, brk), 0.62, smoothstep(26.0, 60.0, d));
		drawn *= k == 3 ? mix(0.45, 1.35, brk) : mix(0.26, 1.7, brk);
		drawn *= mix(0.14, 6.6, pow(grit, 2.6) * 1.45) * (k == 3 ? 1.15 : 1.0);
		vec3 seen = mix(drawn, clear_, mix(0.18, 0.80, pool));
		seen *= 1.25 + 1.9 * smoothstep(0.22, 0.8, dot(seen, vec3(0.33)));    // lamps are brighter than the screen can say
		seen /= 1.0 + 0.85 * max(max(seen.r, seen.g), seen.b);                 // bright, and still gold
		vec3 mm = normalize(vec3(bent.x * 1.3, 1.0, bent.y * 1.3));
		float f = (k == 4 ? 0.12 : 0.05) + 0.85 * pow(1.0 - clamp(dot(mm, to), 0.0, 1.0), 4.0) * (1.0 - 0.8 * seam) + 0.12 * pool + (k == 3 ? 0.17 : 0.0);
		seen = mix(seen, vec3(dot(seen, vec3(0.3, 0.55, 0.15))) * vec3(1.06, 0.93, 1.03), 0.42 * (1.0 - smoothstep(0.10, 0.5, seen.r - seen.b)));   // the sky in it goes to violet grey, the lamps stay gold
		if (k == 3) { seen *= mix(0.10, 1.0, smoothstep(0.02, 0.30, open_)); }       // under a parked car the wet is dark too
		if (k == 3) { seen = mix(seen, vec3(dot(seen, vec3(0.3, 0.55, 0.15))) * vec3(1.05, 0.97, 0.98), 0.22); }      // concrete takes less of it, and paler
		if (k == 4) {                                  // stones the size of a fingernail, each with its own wet top
			vec3 g = grains(wet < 0.9 ? mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * at.xz + 0.012 * vec2(soft2(at.zx * 21.0), soft2(at.xz * 19.0)) : at.xz, 62.0, foot_, 1.0, fwd * 0.10);      // (dry, their rows would show: they lie askew and stand out less)
			float near_ = smoothstep(45.0, 6.0, d);
			c *= mix(1.0, mix(0.62, 1.50, g.x * (0.4 + 0.6 * g.z)), near_ * (1.0 - pool) * mix(0.28, 1.0, smoothstep(0.0, 1.0, wet)));
			c += g.y * near_ * (1.0 - 0.7 * pool) * (drawn * 0.22 + clear_ * 0.30 + vec3(0.040, 0.028, 0.040) * dawn * 0.35) * wet;
		}
		if (k == 3) {                                  // damp concrete: darker where the wet has soaked in, and a fine glitter of drops on its grain
			float soak = smoothstep(0.34, 0.66, soft2(at.xz * 1.15 + 21.0) * 0.55 + soft2(at.xz * 3.7) * 0.30 + soft2(at.xz * 11.0) * 0.15);
			c *= mix(1.12, 0.60, soak);
			vec3 g = grains(at.xz + 5.0, 95.0, foot_, 0.8, vec2(0.0));
			float drop = g.y * step(0.35, g.z) * smoothstep(16.0, 4.0, d) * (0.4 + 0.6 * soak);
			c += drop * (drawn * 0.30 + vec3(0.075, 0.050, 0.060) * dawn * 0.5) * wet;
		}
		c = c * (1.0 - f * w * 0.8) + seen * f * w * mix(0.80, 1.0, pool) * (1.0 - 0.75 * crack);
		c *= 1.0 - 0.55 * crack;
	} else if (shine > 0.0) {
		float bead = 0.0;
		if ((k == 13 || k == 9 || k == 2) && d < 16.0) {
			vec3 g = grains(abs(n.y) > 0.6 ? at.xz : vec2(dot(at, u), at.y), 85.0, foot_, 0.8, vec2(0.0));
			bead = g.y * smoothstep(16.0, 6.0, d) * (0.4 + g.z);
		}
		vec3 r = reflect(-to, m);
		float f = metal.r + (1.0 - metal.r) * pow(1.0 - clamp(dot(m, to), 0.0, 1.0), 5.0);
		if (k == 13 || k == 9) { f = max(f, 0.075); }
		if (k == 14) { f = mix(clamp(dot(own, vec3(0.33)) * 1.5, 0.04, 0.6), 1.0, pow(1.0 - clamp(dot(m, to), 0.0, 1.0), 5.0)); }
		vec3 env = r.y > 0.0 ? (k == 1 ? mix(calm(skyward(r, dull)), vec3(dot(skyward(r, dull), vec3(0.33))) * vec3(0.92, 0.98, 1.08), 0.6) * 0.9 : skyward(r, max(dull, (k == 13 || k == 9) ? 1.6 : 0.0))) : mix(skyward(vec3(r.x, 0.03, r.z), 4.0) * 0.35, vec3(0.02, 0.018, 0.022), smoothstep(0.0, -0.5, r.y));
		if (k == 13 || k == 9 || k == 19 || k == 14) {     // what a car shows is the street: a dark line of roofs and trees, lit windows in it, wet road under it
			float az = atan(r.x, -r.z);
			float line = 0.07 + 0.05 * soft2(vec2(az * 3.0, 1.0)) + 0.035 * soft2(vec2(az * 13.0, 4.0));
			float below = 1.0 - smoothstep(line - 0.012, line + 0.012, r.y);
			vec3 street_ = vec3(0.018, 0.014, 0.018) + vec3(1.0, 0.48, 0.13) * 0.16 * step(0.62, hash2(floor(vec2(az * 5.0, 3.0)))) * smoothstep(0.5, 0.0, abs(fract(az * 5.0) - 0.5)) * smoothstep(0.034, 0.0, abs(r.y - 0.026));
			vec3 floor_ = mix(vec3(0.075, 0.050, 0.070), vec3(0.020, 0.016, 0.020), smoothstep(0.0, 0.7, -r.y));
			env = mix(env, r.y > -0.004 ? street_ : floor_, below);
		}
		vec3 half_ = normalize(lamp_way + to);
		float power = mix(420.0, 24.0, clamp(dull / 6.0, 0.0, 1.0));
		vec3 spot = ll * pow(max(dot(m, half_), 0.0), power) * (power + 8.0) * 0.022;
		c = c * (1.0 - f * shine) + (env * dawn * mix(open_, 1.0, 0.35) * f * (k == 13 ? 0.78 : 1.0) + spot * mix(0.35, 1.0, f)) * shine;
		c += bead * 0.42 * (vec3(0.05, 0.035, 0.045) * dawn * open_ + ll * vec3(1.0, 0.8, 0.6) * 0.9);
	}
	if (clay > 1.5) { ALBEDO = depth_grey(d); }
	else { ALBEDO = shown(c, k == 18 ? d * 0.45 : d); }
}
