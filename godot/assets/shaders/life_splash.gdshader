// life_splash.gdshader — where the rain lands: a ring on the wet, and a few drops
// thrown up (draft 1, 2026-12-25). One instance is one place; it is hit again every
// few seconds, a little to the side. Lit by the colour of the paint round it.
// PlaceLife.gd fills it, tools/splat/place_life.py chose the places.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform float clock = 0.0;
uniform float much = 1.0;                 // how many of the places are hit at all
uniform float bright = 1.0;
uniform float tall = 720.0;                // the picture's height in pixels
uniform vec4 haze = vec4(0.0);            // its colour, and how thick over a metre
varying vec2 q;
varying flat vec4 look;                        // which of the two pictures, seconds since the hit, seed, strength
varying flat vec3 tint;
varying flat vec3 size;                   // half width of the picture, a pixel here, how hard the drop fell

float h(float n) { return fract(sin(n * 78.233 + 1.7) * 43758.5453); }

void vertex() {
	float i = float(INSTANCE_ID);
	float kind = INSTANCE_CUSTOM.w;
	bool river = kind > 1.5;
	float whole = river ? 2.6 + 1.6 * h(i) : 1.0 + 1.1 * h(i);
	float turn = clock / whole + h(i + 3.1);
	float n = floor(turn);
	float t = fract(turn) * whole;
	float hard = 0.55 + 0.75 * h(i * 1.3 + n * 5.7);
	float life = VERTEX.z > 0.5 ? 0.36 : (river ? 1.5 : 0.60);
	vec2 off = (vec2(h(i + n * 7.7), h(i + n * 3.9 + 11.0)) - 0.5) * (river ? 2.4 : (kind > 0.5 ? 0.10 : 0.36));
	vec3 at = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz + vec3(off.x, 0.004, off.y);
	vec3 eye = INV_VIEW_MATRIX[3].xyz;
	float d = distance(at, eye);
	float px = d * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * tall);
	float on = step(t, life) * step(h(i * 2.1 + n), much) * smoothstep(0.35, 0.8, d);
	vec3 p;
	float s;
	if (VERTEX.z > 0.5) {                 // the drops thrown up, facing us
		s = 0.155 * hard + px * 1.5;
		vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), eye - at));
		p = at + side * VERTEX.x * s + vec3(0.0, (VERTEX.y + 0.94) * s, 0.0);
		on *= river ? 0.0 : 1.0;
	} else {                              // the ring, on the ground
		s = (river ? 0.04 + 0.62 * pow(t / life, 0.75) : 0.015 + 0.125 * pow(t / life, 0.65)) * hard + px * 1.5;
		p = at + vec3(VERTEX.x, 0.0, VERTEX.y) * s;
	}
	p += (eye - p) * 0.006;               // clear of the ground it lies on
	POSITION = on > 0.0 ? PROJECTION_MATRIX * (VIEW_MATRIX * vec4(p, 1.0)) : vec4(2.0, 2.0, 2.0, 1.0);
	q = VERTEX.xy;
	look = vec4(VERTEX.z, t, i * 0.37 + n * 1.9, on * (1.0 - t / life));
	size = vec3(s, px, hard);
	tint = (INSTANCE_CUSTOM.rgb * 2.6 + vec3(0.110, 0.095, 0.090)) * exp(-d * haze.w) * bright * 0.74;
}

void fragment() {
	float a = 0.0;
	if (look.x > 0.5) {
		vec2 m = vec2(q.x, q.y + 0.94) * size.x;      // metres, the hit at nothing
		float r = max(0.0028, size.y * 0.60);
		float faint = min(1.0, 0.0030 / r);
		for (int j = 0; j < 8; j++) {
			float k = look.z + float(j) * 4.7;
			float out_ = (h(k) - 0.5) * 0.95 * size.z;
			float up = (0.40 + 1.15 * h(k + 1.0) * h(k + 3.0)) * size.z;
			vec2 c = vec2(out_ * look.y, up * look.y - 4.9 * look.y * look.y);
			if (c.y > 0.0) {
				vec2 way = normalize(vec2(out_, up - 9.8 * look.y) + 1e-4);
				vec2 g = m - c;
				float along = clamp(dot(g, way), -0.005, 0.005);
				a += (1.0 - smoothstep(r * 0.5, r * 1.5, length(g - way * along))) * (0.26 + 0.34 * h(k + 2.0));
			}
		}
		if (look.y < 0.10 && m.y > 0.0) {                      // the crown itself, for a moment
			float w = 0.006 * size.z + size.y * 0.6;
			float o = (length(m * vec2(1.0, 1.5)) - 0.012 * size.z - look.y * 0.22) / w;
			a += exp(-o * o) * (1.0 - look.y / 0.10) * 0.9;
		}
		a = min(a, 1.0) * faint * 0.85;
		vec2 fog = m / vec2(0.030 + 0.16 * look.y, 0.016 + 0.05 * look.y);      // and the finest of it, a breath
		a += 0.16 * exp(-dot(fog, fog)) * step(0.0, m.y);
	} else {
		float d = length(q) * size.x;
		float edge = size.x - size.y * 1.5;
		float thick = max(size.x * 0.10, size.y * 0.7);
		a = (1.0 - smoothstep(0.0, thick, abs(d - edge * 0.88))) * min(1.0, size.x * 0.10 / thick);
		a += 0.45 * (1.0 - smoothstep(0.0, thick, abs(d - edge * 0.45))) * min(1.0, size.x * 0.10 / thick);
		a *= 0.55 + 0.45 * smoothstep(-0.3, 0.9, q.y);        // lit from the far side, as wet things are
		a *= 0.8;
	}
	ALBEDO = tint * a * look.w;
}
