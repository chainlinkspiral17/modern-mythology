// laid_paint.gdshader — a set wearing Andy's paintings at their full sharpness (draft 1, 2026-12-24).
// Every small piece points at up to three paintings (one a corner) and looks
// itself up in them where the painter's camera saw it, so nothing is baked
// down. tools/splat/lay_paint.py decides which; PaintedSet.gd loads it.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;

uniform sampler2DArray paints : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 eye[24];                    // the painted angles: where from,
uniform vec3 across[24];                 // the picture's right and up over the half width and height of the lens,
uniform vec3 above[24];
uniform vec3 back[24];                   // and what lies behind the camera
uniform float own = -1.0;                // the layer with the things made anew
uniform float sky_from = 0.27;           // paint lighter than this on a tree's crown is sky, not leaves
uniform float neon = 1.0;                // the sign's strength now: its red on wet boards goes with it
uniform vec3 sign_at = vec3(0.0, -999.0, 0.0);
uniform float clock = 0.0;
uniform float ripple = 1.0;
uniform float breath = 1.0;
uniform float sharp = 0.35;
uniform vec4 haze = vec4(0.052, 0.064, 0.094, 0.0);   // the night air: its colour, and how much of it a metre
uniform float mist = 0.0;                // the same, lying on the river
uniform float cold = 0.0;                // how far the unlit parts turn from brown to blue
uniform float dusk = 0.0;                // how far the evening has gone on since it was painted: lamps stay
uniform float morning = 0.0;             // the sun is up: 1 takes the purple of just before it to gold
uniform float swell = 1.0;               // the river's own movement
uniform float near_soft = 0.0;           // things nearer than this many metres are out of focus
uniform sampler2D mirror : filter_linear_mipmap_anisotropic, repeat_disable;   // the river by direction (tools/splat/water_mirror.py)
uniform vec4 mirror_from = vec4(0.0, 0.0, -2.5, 95.0);   // where it was gathered: x, z, the river's level, how far off its lights are
uniform vec4 mirror_near = vec4(0.0);    // what stands in the water close by: x from, x to, z from, z to
uniform vec2 mirror_turn = vec2(-3.14, 3.14);
uniform float mirrors = 0.0;
varying vec3 at;
varying flat ivec3 which;
varying vec3 share;
varying vec3 gain;
varying vec3 fill;
varying float wet;                       // 0 dry, 1 wet ground, 2 the river
varying float crown;                     // a tree's crown: the sky painted between and round its leaves is let through
varying flat vec3 lens;                  // where we look from, in the set's own measure: a set may stand anywhere in the world

void vertex() {
	at = VERTEX;
	lens = (inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	// which paintings, in one number; how much lighter each has to be here; and as UV the corner, how wet, and a plain colour
	int w = int(CUSTOM0.x + 0.5);
	which = ivec3(w % 256, (w / 256) % 256, w / 65536);
	gain = CUSTOM0.yzw;
	bool anew = which.x == 254;
	int c = anew ? 3 : int(UV.x + 0.5) % 4;
	wet = anew ? 0.0 : floor((UV.x + 0.5) / 4.0);
	crown = wet > 2.5 ? 1.0 : 0.0;
	wet *= 1.0 - crown;
	int f = anew ? 0 : int(UV.y + 0.5);
	fill = vec3(float(f % 256), float((f / 256) % 256), float(f / 65536)) / 255.0;
	share = vec3(c == 1 || c == 2 ? 0.0 : 1.0, c == 1 ? 1.0 : 0.0, c == 2 ? 1.0 : 0.0);
}

vec3 seen(int k, vec3 p, float soft) {
	vec3 d = p - eye[k];
	float z = max(-dot(d, back[k]), 0.01);
	return texture(paints, vec3(dot(d, across[k]) / z * 0.5 + 0.5, 0.5 - dot(d, above[k]) / z * 0.5, float(k)), soft - sharp).rgb;
}

float rise(vec2 p) {                      // small water: a few long waves crossing
	float t = clock;
	return sin(dot(p, vec2(0.9, 2.3)) + t * 0.9) * 0.45 + sin(dot(p, vec2(-2.1, 1.3)) - t * 1.15) * 0.3 + sin(dot(p, vec2(4.3, 3.1)) + t * 1.7) * 0.15 + sin(dot(p, vec2(-5.2, 6.1)) - t * 2.3) * 0.1;
}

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

void fragment() {
	vec3 p = at;
	vec3 c;
	vec3 from = lens;
	float far = length(at - from);
	float soft = clamp(1.0 - far / max(near_soft, 0.01), 0.0, 1.0) * 4.5;
	float glint = 0.0;
	float bare = wet > 0.5 ? 0.30 : mix(0.75, 0.30, smoothstep(6.0, 40.0, far));      // what no painting shows stays a dark shape
	float far_water = 0.0;
	vec2 river = vec2(0.0);
	if (which.x == 254) {
		c = texture(paints, vec3(UV, own), soft - sharp).rgb * gain.x;
	} else {
		if (wet > 0.5) {
			float much = (wet > 1.5 ? 0.085 : 0.006) * ripple * clamp(far * 0.06, 0.35, 2.5);
			p.x += rise(at.xz * 1.1) * much;
			p.z += rise(at.zx * 1.3 + 7.0) * much;
			if (wet > 1.5) {                     // long low swells coming toward the eye: they bend the light that lies on them and make it come and go
				vec2 to = normalize(at.xz - from.xz);
				float w = rise(at.xz * 0.37);
				float crest = sin(51.7 * log(1.0 + 0.06 * far) + clock * 1.25 + w * 2.6);
				float small = rise(at.xz * 2.4 / (1.0 + far * 0.05) + 3.0);
				p.xz += vec2(-to.y, to.x) * (crest * 0.6 + small * 0.5) * much * 0.9 * swell;
				glint = (crest * 0.55 + small * 0.6) * swell;
				if (mirrors > 0.0) {             // a light on water points at whoever looks: by direction from here, unless something close by is what it mirrors
					vec2 dd = to + vec2(1e-5);
					vec2 a = (mirror_near.xz - at.xz) / dd;
					vec2 b = (mirror_near.yw - at.xz) / dd;
					float lo = max(max(min(a.x, b.x), min(a.y, b.y)), 0.0);
					float hi = min(max(a.x, b.x), max(a.y, b.y));
					far_water = mirrors * (1.0 - smoothstep(0.0, 3.0, hi - lo));
					vec2 q = from.xz + to * mirror_from.w - mirror_from.xy;
					float az = atan(-q.x, -q.y);
					az -= az > mirror_turn.y ? TAU : 0.0;
					float up = max(from.y - mirror_from.z, 0.3);
					float r = length(at.xz - from.xz);
					r *= mix(3.6 / up, 1.0, smoothstep(15.0, 70.0, r));
					vec2 bend = vec2(crest * 0.55 + small * 0.75, small * 0.8 - crest * 0.4) * swell / (1.0 + far * 0.03);
					river = vec2((az - mirror_turn.x) / (mirror_turn.y - mirror_turn.x) + bend.x * 0.0021, log(max(r, 3.4) / 1.3) / log(170.0 / 1.3) + bend.y * 0.007);
				}
			} else {
				glint = rise(at.xz * 7.0) * rise(at.zx * 5.3 + clock * 0.4) * 0.5 * ripple;
			}
		}
		c = vec3(0.0);
		for (int j = 0; j < 3; j++) {
			if (share[j] > 0.002) {
				c += share[j] * (which[j] == 255 ? fill * bare : seen(which[j], p, soft) * gain[j]);
			}
		}
		if (crown > 0.5 && which.x != 255 && dot(c, vec3(0.3, 0.5, 0.2)) > sky_from + 0.06 && dot(seen(which.x, p, 3.6), vec3(0.3, 0.5, 0.2)) > sky_from) {      // light among the leaves, but only where it is open sky and no glint inside the crown
			discard;
		}
		if (far_water > 0.0) {
			c = mix(c, texture(mirror, river, soft - sharp).rgb, far_water);
		}
		if (neon < 0.999) {                // the painted red of the sign on boards, asphalt and water
			float red = smoothstep(0.02, 0.16, c.r - 1.75 * max(c.g, c.b)) * exp(-distance(at, sign_at) * 0.028) * (wet > 0.5 ? 1.0 : 0.55 * step(6.3, at.y));
			c = mix(c, vec3(c.r * 0.30, c.g * 0.9, c.b * 0.9), red * (1.0 - neon));
		}
		float warm = smoothstep(0.45, 0.9, c.r) * smoothstep(0.05, 0.3, c.r - c.b);
		c *= 1.0 + warm * breath * 0.035 * (sin(clock * 1.3 + dot(floor(at * 0.45), vec3(3.1, 5.7, 9.2))) + 0.6 * sin(clock * 3.7 + dot(floor(at * 0.45), vec3(7.3, 1.7, 2.9))));
	}
	float lum = dot(c, vec3(0.3, 0.55, 0.15));
	c *= 1.0 + glint * 0.42 * smoothstep(0.04, 0.30, lum);
	// the night: what no lamp reaches is blue, and the air between lies over what is far
	float lit = smoothstep(0.015, 0.17, c.r - c.b);
	c = mix(c, mix(c * vec3(0.74, 0.96, 1.30) + vec3(0.0, 0.002, 0.007), c * 1.04, lit), cold);
	float air = 1.0 - exp(-far * haze.a);
	float low = exp(-max(at.y + 2.5, 0.0) * 0.55) * smoothstep(12.0, 75.0, far);
	float drift = 0.62 + 0.38 * sin(at.x * 0.061 + clock * 0.05 + 1.7 * sin(at.z * 0.047 - clock * 0.031));
	air = 1.0 - (1.0 - air) * (1.0 - mist * low * drift);
	c = mix(c, haze.rgb, air * (1.0 - 0.62 * smoothstep(0.22, 0.75, lum)));
	c = mix(c, c * vec3(0.46, 0.52, 0.70), dusk * (1.0 - smoothstep(0.40, 0.78, dot(c, vec3(0.45, 0.45, 0.1)))));
	c = clamp(c, 0.0, 1.0);
	if (morning > 0.0) {
		c = later(c, morning);
	}
	ALBEDO = c;
}
