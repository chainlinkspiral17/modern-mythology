// relief.gdshader — one sheet of a painting that stands in depth (draft 1, 2026-12-26).
// The paint is shown as it was painted: no light, no haze, no colour of ours.
// Only the water on the ground trembles and the leaves stir, a pixel or two.
// tools/splat/relief_paint.py cuts the sheets; ReliefSet.gd stands them up, far to near.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform sampler2D paint : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D what : filter_linear_mipmap, repeat_disable, hint_default_black;     // g: leaves, b: wet ground
uniform vec2 size = vec2(2048.0, 1152.0);
uniform float clock = 0.0;
uniform float stirs = 0.0;               // 1 on the sheet that has leaves and wet ground
uniform float clear = 0.0;               // 1: has edges of its own
uniform float sky = 0.0;                 // 1: the sky, which breathes where it is
uniform float sharp = 0.4;
uniform float dusk = 0.0;
uniform float morning = 0.0;            // the sun is up: 1 takes the purple of just before it to gold
uniform float curve = 2.2;               // and how much deeper its darks are
uniform float outside = 0.0;             // 1: what lies past a window's glass
uniform float dayed = 0.0;               // the hour in a room (StageDay.gd), as painted_set.gdshader has it
uniform vec4 glass = vec4(-0.8, 0.8, 0.8, 2.3);
uniform float glass_z = -1000.0;
uniform vec3 sun_way = vec3(0.0, 0.0, 1.0);
uniform vec3 sun_tone = vec3(0.0);
uniform vec3 in_gain = vec3(1.0);
uniform float in_sat = 1.0;
uniform vec3 out_gain = vec3(1.0);
uniform float out_sat = 1.0;
uniform vec3 out_lift = vec3(0.0);
uniform vec4 glow_at[10];                // what burns in the place (StageLife.gd): the paint round it swells and sinks with it; w: how far
uniform float glow_on[10];
uniform int glows = 0;
uniform float develops = 0.0;            // blank paper over a print: what: b says how late each place comes up
uniform float come = 1.0;
uniform float sway = 0.0;                // the leaves of `what` are cloth: how many pixels it stirs
uniform vec3 beam_at = vec3(0.0);        // a lamp that goes by outside, and the window its light comes in by: x, then z and y from and to
uniform vec3 beam_tone = vec3(0.0);
uniform float beam_x = 0.0;
uniform vec4 beam_glass = vec4(0.0);
varying vec3 at;
varying float glowing;
uniform vec3 eye;                        // for what wears the painting without being cut from it (the bed itself): where it was painted from
uniform mat3 eye_way;
uniform vec2 eye_wide;
vec2 thrown(vec3 p) { vec3 q = (p - eye) * eye_way; return vec2(q.x, -q.y) / (max(-q.z, 0.01) * eye_wide) * 0.5 + 0.5; }

float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y); }
void vertex() {
	at = VERTEX;
	glowing = 1.0;                       // the sheets are fine enough for this to be told corner by corner
	for (int i = 0; i < glows; i++) { vec3 d = at - glow_at[i].xyz; glowing += glow_on[i] * exp(-dot(d, d) / (glow_at[i].w * glow_at[i].w)); }
	glowing = max(glowing, 0.0);
}

// the sun is up: a street that was painted just before it, a little later (1: the purple gone to gold)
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
	vec2 uv = UV;
	float glint = 0.0;
	float stir = 0.0;
	if (stirs > 0.5 && dayed > 0.5) {
		stir = texture(what, UV).g;               // indoors only the light through the leaves moves, never the wall it falls on
	} else if (stirs > 0.5) {
		vec3 w = texture(what, UV).rgb;
		float t = clock;
		vec2 leaf = vec2(sin(t * 1.10 + uv.x * 61.0 + uv.y * 23.0) + 0.6 * sin(t * 2.3 + uv.x * 131.0 - uv.y * 97.0), 0.6 * sin(t * 1.35 + uv.y * 71.0 + uv.x * 37.0));
		leaf *= 0.55 + 0.45 * sin(t * 0.43 + uv.x * 7.0);
		float far = length(at - INV_VIEW_MATRIX[3].xyz);
		vec2 g = at.xz;
		vec2 wave = vec2(sin(dot(g, vec2(5.1, 7.3)) + t * 1.3) + sin(dot(g, vec2(-8.7, 4.9)) - t * 1.7), 0.5 * sin(dot(g, vec2(11.0, 3.7)) + t * 2.1));
		uv += (leaf * w.g * (sway > 0.0 ? 0.0 : 1.15) + wave * w.b * 0.9 * smoothstep(1.0, 5.0, far)) / size;
		if (sway > 0.0) {
			float gust = 0.35 + 0.65 * n2(vec2(t * 0.21, 1.7));
			uv += w.g * sway * gust * vec2(sin(t * 0.83 + at.y * 1.9 + at.z * 0.8) + 0.45 * sin(t * 1.61 + at.y * 3.1 + at.z * 9.0), 0.22 * sin(t * 1.07 + at.z * 6.0)) / size;
		}
		glint = w.b * sin(dot(g, vec2(17.0, 13.0)) + t * 1.9) * sin(dot(g, vec2(-11.0, 19.0)) - t * 1.4);
	}
	if (sky > 0.5) {
		uv += vec2(sin(uv.x * 9.0 + clock * 0.05), sin(uv.x * 7.0 + clock * 0.04)) * 0.0006 * (1.0 - uv.y);
	}
	vec4 c = texture(paint, uv, -sharp);
	if (stir > 0.02) {
		vec2 p = uv * vec2(9.0, 5.0);
		float gust = 0.35 + 0.65 * smoothstep(0.25, 0.75, n2(vec2(clock * 0.16, 3.7)));
		vec2 away = vec2(n2(p * 3.0 + vec2(clock * 0.55, 0.0)), n2(p * 3.0 + vec2(41.3, clock * 0.47))) - 0.5 + 0.6 * vec2(sin(clock * 0.45), 0.4 * sin(clock * 0.62));
		away *= 7.0 * gust * stir / size;
		vec3 now = textureLod(paint, uv + away, 3.4).rgb;
		vec3 was = textureLod(paint, uv, 3.4).rgb;
		c.rgb *= clamp((now + 0.02) / (was + 0.02), vec3(0.6), vec3(1.6));
	}
	if (outside < 0.5) {
		vec3 bare = c.rgb;
		c.rgb *= glowing;
		if (beam_tone.r > 0.001 && at.x > beam_x) {
			float k = (beam_x - beam_at.x) / (at.x - beam_at.x);
			vec2 h = mix(beam_at, at, k).zy;
			float soft = 0.02 + 0.05 * clamp(at.x - beam_x, 0.0, 3.0);
			vec2 a = smoothstep(beam_glass.xy - soft, beam_glass.xy + soft, h) * smoothstep(beam_glass.zw + soft, beam_glass.zw - soft, h);
			vec2 mid = abs(vec2(mod(h.x - beam_glass.x, (beam_glass.z - beam_glass.x) / 3.0) - (beam_glass.z - beam_glass.x) / 6.0, h.y - (beam_glass.y + beam_glass.w) * 0.5));
			float half_ = (beam_glass.z - beam_glass.x) / 6.0;
			float bars = (1.0 - smoothstep(half_ - 0.02 - soft, half_, mid.x)) * smoothstep(0.01, 0.03 + soft, mid.y);
			c.rgb += (bare * 1.0 + 0.010) * mix(0.12, 1.0, smoothstep(0.10, 0.32, bare.b)) * beam_tone * a.x * a.y * mix(1.0, bars, clamp((at.x - beam_x) * 3.0, 0.0, 1.0));
		}
	}
	float lum = dot(c.rgb, vec3(0.3, 0.55, 0.15));
	c.rgb *= 1.0 + glint * 0.16 * smoothstep(0.12, 0.5, lum);
	c.rgb = mix(c.rgb, c.rgb * vec3(0.46, 0.52, 0.70), dusk * (1.0 - smoothstep(0.40, 0.78, lum)));
	if (morning > 0.0) {
		c.rgb = later(c.rgb, morning);
	}
	if (dayed > 0.5) {
		float grey = dot(c.rgb, vec3(0.30, 0.59, 0.11));
		if (outside > 0.5) {
			c.rgb = pow(c.rgb, vec3(curve));
			grey = dot(c.rgb, vec3(0.30, 0.59, 0.11));
			c.rgb = mix(vec3(grey), c.rgb, out_sat) * out_gain + out_lift;
		} else {
			vec3 bare = c.rgb;
			c.rgb = mix(vec3(grey), c.rgb, in_sat) * in_gain;
			if (sun_tone.r > 0.001 && sun_way.z > 0.05) {          // the first sun, in the shape of the window it came through
				vec3 face = normalize(cross(dFdx(at), dFdy(at)));
				face *= sign(dot(face, (INV_VIEW_MATRIX[3].xyz - at)));
				float t = (at.z - glass_z) / sun_way.z;
				vec2 h = at.xy - sun_way.xy * t;
				float soft = 0.012 + 0.022 * t;
				vec2 a = smoothstep(glass.xy - soft, glass.xy + soft, h) * smoothstep(glass.zw + soft, glass.zw - soft, h);
				vec2 mid = abs(h - (glass.xy + glass.zw) * 0.5);
				float bars = smoothstep(0.02, 0.02 + soft * 1.6, mid.x) * smoothstep(0.02, 0.02 + soft * 1.6, mid.y);
				float leaf = 0.72 + 0.28 * smoothstep(0.3, 0.6, n2(h * 5.0 + vec2(TIME * 0.05, 0.0)));
				c.rgb += (bare + 0.012) * sun_tone * a.x * a.y * bars * leaf * max(dot(face, -sun_way), 0.0) * smoothstep(0.25, 0.7, t) * texture(what, UV).r;                // only on what is flat wall there (what: r)
			}
		}
		c.rgb = max(c.rgb, vec3(0.0));
	}
	if (develops > 0.5) {
		float late = texture(what, UV).b;
		c.a *= 1.0 - smoothstep(late * 0.52, late * 0.52 + 0.46, come);
	}
	ALBEDO = c.rgb;
	ALPHA = clear > 0.5 ? c.a : 1.0;
}
