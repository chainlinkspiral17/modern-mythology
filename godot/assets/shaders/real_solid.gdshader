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
uniform float wet = 1.0;
uniform bool is_ground = false;
uniform float road = -0.02;
varying vec3 at;
varying vec3 facing;
varying vec3 own;
varying flat float kind;
varying vec3 from_sky;
varying vec3 from_lamp;
varying vec3 lamp_way;

float hash2(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float soft2(vec2 p) { vec2 i = floor(p); vec2 f = p - i; f = f * f * (3.0 - 2.0 * f); return mix(mix(hash2(i), hash2(i + vec2(1.0, 0.0)), f.x), mix(hash2(i + vec2(0.0, 1.0)), hash2(i + vec2(1.0)), f.x), f.y); }
vec3 skyward(vec3 d, float lod) { vec2 uv = vec2(atan(d.x, -d.z) / TAU + 0.5, acos(clamp(max(d.y, 0.02), -1.0, 1.0)) / PI); return pow(textureLod(sky, uv, lod).rgb, vec3(2.2)); }

void vertex() {
	at = VERTEX;
	facing = NORMAL;
	own = pow(CUSTOM0.rgb, vec3(2.0));
	kind = floor(CUSTOM0.a * 255.0 + 0.5);
	from_sky = CUSTOM1.rgb;
	from_lamp = CUSTOM2.rgb;
	vec3 n = vec3(UV2, 1.0 - abs(UV2.x) - abs(UV2.y));
	if (n.z < 0.0) { n.xy = (1.0 - abs(n.yx)) * vec2(n.x >= 0.0 ? 1.0 : -1.0, n.y >= 0.0 ? 1.0 : -1.0); }
	lamp_way = normalize(n);
}

void fragment() {
	vec3 eye = CAMERA_POSITION_WORLD;
	vec3 to = eye - at;
	float d = length(to);
	to /= d;
	vec3 n = normalize(facing);
	n *= dot(n, to) < -0.05 ? -1.0 : 1.0;
	int k = int(kind + 0.5);
	vec3 base = own;
	vec3 sl = from_sky * from_sky * 2.0;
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
	int layer = k < 8 ? k : (k == 12 ? 7 : (k == 17 ? 4 : 2));
	bool grained = k < 8 || k == 12 || k == 17;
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
		}
		base *= q;
		vec2 s = (texture(slope, vec3(st, float(layer))).rg - 0.5) / 0.4;
		m = normalize(n - u * s.x - v * s.y);
	}
	// the slopes turn toward or away from the lamp and the bright east
	float turned = clamp(max(dot(m, lamp_way), 0.0) + 0.06, 0.0, 1.0) / clamp(max(dot(n, lamp_way), 0.0) + 0.06, 0.12, 1.0);
	ll *= mix(1.0, clamp(turned, 0.0, 2.2), 0.85);
	sl *= clamp((1.0 + 0.45 * m.y + 0.35 * m.x) / (1.0 + 0.45 * n.y + 0.35 * n.x), 0.4, 1.8);
	float near_ground = is_ground ? 0.0 : smoothstep(0.7, 0.0, at.y);
	float shine = 0.0;
	float dull = 0.0;
	vec3 metal = vec3(0.04);
	if (k == 13) { shine = 1.0; dull = 0.0; }
	else if (k == 9) { shine = 1.0; dull = 0.0; base *= 0.25; }
	else if (k == 14) { shine = 0.45; dull = 2.0; }
	else if (k == 8) { shine = 0.30; dull = 4.0; }
	else if (k == 18) { shine = 0.35; dull = 5.0; }
	else if (k == 1) { shine = 0.22 * wet; dull = 4.5; base *= mix(1.0, 0.42, wet); }
	else if (k == 2 || k == 5 || k == 0) { shine = 0.16 * wet; dull = 6.0; }
	if (k == 0) { base *= vec3(1.10, 0.86, 0.72); }
	if (k == 4) {                                      // joints across the road, and the cracks that wander between them
		float j = abs(fract(at.x / 6.1 + 0.012 * sin(at.z * 1.3)) - 0.5) * 6.1;
		float cr = abs(soft2(at.xz * 0.42 + 3.0) + 0.35 * soft2(at.xz * 1.9) - 0.68);
		float line = max(1.0 - smoothstep(0.006, 0.022, abs(j - 0.02)), (1.0 - smoothstep(0.002, 0.009, cr)) * step(0.5, soft2(at.xz * 0.21 + 11.0)));
		base *= mix(1.0, 0.15, line);
		h -= line * 0.4;
	}
	if (k == 12) { base = vec3(0.012, 0.016, 0.006); }
	vec3 c = base * (sl * dawn + ll * lamps);
	float open_ = clamp(dot(sl, vec3(0.33)) * 5.0, 0.0, 1.0);
	if (clay > 0.5 && clay < 1.5) {
		c = vec3(0.62) * (sl * dawn * 1.6 + vec3(dot(ll, vec3(0.33))) * lamps * 0.7);
		c = vec3(dot(c, vec3(0.33)));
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
		float pool = (k == 3 ? 0.55 : 0.85) * smoothstep(0.54, 0.74, soft2(at.xz * 0.55) * 0.55 + soft2(at.xz * 1.7 + 7.0) * 0.30 + soft2(at.xz * 5.1) * 0.15 + (0.5 - h) * 0.30);
		float w = wet * (k == 3 ? 0.80 : 1.0);
		c *= mix(vec3(1.0), k == 3 ? vec3(0.34, 0.29, 0.25) : vec3(0.26, 0.25, 0.26), w);
		vec2 grain = m.xz - n.xz;
		vec2 fine = (texture(slope, vec3(at.xz * 1.9, 4.0)).rg - 0.5) * vec2(2.5, -2.5);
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
		vec3 drawn = pow(texture(mirror_soft, clamp(s + o * vec2(1.0, 0.4), vec2(0.002), vec2(0.998))).rgb, vec3(2.2)) * 4.0;
		float grit = clamp(0.5 + (along * 1.6 + side * 0.6) * mix(1.6, 0.5, smoothstep(4.0, 30.0, d)), 0.0, 1.0);
		drawn *= mix(0.12, 3.0, grit * grit * grit * 1.4) * (k == 3 ? 0.8 : 1.0);
		vec3 seen = mix(drawn, clear_, mix(0.18, 0.80, pool));
		seen *= 1.35 + 1.6 * smoothstep(0.30, 0.9, dot(seen, vec3(0.33)));    // lamps are brighter than the screen can say
		vec3 mm = normalize(vec3(bent.x * 0.6, 1.0, bent.y * 0.6));
		float f = 0.10 + 0.90 * pow(1.0 - clamp(dot(mm, to), 0.0, 1.0), 3.0);
		c = c * (1.0 - f * w * 0.8) + seen * f * w * mix(0.80, 1.0, pool);
	} else if (shine > 0.0) {
		vec3 r = reflect(-to, m);
		float f = metal.r + (1.0 - metal.r) * pow(1.0 - clamp(dot(m, to), 0.0, 1.0), 5.0);
		if (k == 13) { f = max(f, 0.07); }
		vec3 env = r.y > 0.0 ? skyward(r, dull) : mix(skyward(vec3(r.x, 0.03, r.z), 4.0) * 0.35, vec3(0.02, 0.018, 0.022), smoothstep(0.0, -0.5, r.y));
		vec3 half_ = normalize(lamp_way + to);
		float power = mix(420.0, 24.0, clamp(dull / 6.0, 0.0, 1.0));
		vec3 spot = ll * pow(max(dot(m, half_), 0.0), power) * (power + 8.0) * 0.022;
		c = c * (1.0 - f * shine) + (env * dawn * open_ * f + spot * mix(0.35, 1.0, f)) * shine;
	}
	if (clay > 1.5) { ALBEDO = depth_grey(d); }
	else { ALBEDO = shown(c, d); }
}
