// laid_paint.gdshader — a set wearing Andy's paintings at their full sharpness (draft 1, 2026-12-24).
// Every small piece points at up to three paintings (one a corner) and looks
// itself up in them where the painter's camera saw it, so nothing is baked
// down. tools/splat/lay_paint.py decides which; PaintedSet.gd loads it.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;

uniform sampler2DArray paints : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 eye[20];                    // the painted angles: where from,
uniform vec3 across[20];                 // the picture's right and up over the half width and height of the lens,
uniform vec3 above[20];
uniform vec3 back[20];                   // and what lies behind the camera
uniform float own = -1.0;                // the layer with the things made anew
uniform float neon = 1.0;                // the sign's strength now: its red on wet boards goes with it
uniform vec3 sign_at = vec3(0.0, -999.0, 0.0);
uniform float clock = 0.0;
uniform float ripple = 1.0;
uniform float breath = 1.0;
uniform float sharp = 0.35;
varying vec3 at;
varying flat ivec3 which;
varying vec3 share;
varying vec3 gain;
varying vec3 fill;
varying float wet;                       // 0 dry, 1 wet ground, 2 the river

void vertex() {
	at = VERTEX;
	// which paintings, in one number; how much lighter each has to be here; and as UV the corner, how wet, and a plain colour
	int w = int(CUSTOM0.x + 0.5);
	which = ivec3(w % 256, (w / 256) % 256, w / 65536);
	gain = CUSTOM0.yzw;
	bool anew = which.x == 254;
	int c = anew ? 3 : int(UV.x + 0.5) % 4;
	wet = anew ? 0.0 : floor((UV.x + 0.5) / 4.0);
	int f = anew ? 0 : int(UV.y + 0.5);
	fill = vec3(float(f % 256), float((f / 256) % 256), float(f / 65536)) / 255.0;
	share = vec3(c == 1 || c == 2 ? 0.0 : 1.0, c == 1 ? 1.0 : 0.0, c == 2 ? 1.0 : 0.0);
}

vec3 seen(int k, vec3 p) {
	vec3 d = p - eye[k];
	float z = max(-dot(d, back[k]), 0.01);
	return texture(paints, vec3(dot(d, across[k]) / z * 0.5 + 0.5, 0.5 - dot(d, above[k]) / z * 0.5, float(k)), -sharp).rgb;
}

float rise(vec2 p) {                      // small water: a few long waves crossing
	float t = clock;
	return sin(dot(p, vec2(0.9, 2.3)) + t * 0.9) * 0.45 + sin(dot(p, vec2(-2.1, 1.3)) - t * 1.15) * 0.3 + sin(dot(p, vec2(4.3, 3.1)) + t * 1.7) * 0.15 + sin(dot(p, vec2(-5.2, 6.1)) - t * 2.3) * 0.1;
}

void fragment() {
	vec3 p = at;
	vec3 c;
	if (which.x == 254) {
		c = texture(paints, vec3(UV, own), -sharp).rgb * gain.x;
	} else {
		if (wet > 0.5) {
			float far = length(at - (INV_VIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz);
			float much = (wet > 1.5 ? 0.085 : 0.006) * ripple * clamp(far * 0.06, 0.35, 2.5);
			p.x += rise(at.xz * 1.1) * much;
			p.z += rise(at.zx * 1.3 + 7.0) * much;
		}
		c = vec3(0.0);
		for (int j = 0; j < 3; j++) {
			if (share[j] > 0.002) {
				c += share[j] * (which[j] == 255 ? fill : seen(which[j], p) * gain[j]);
			}
		}
		if (neon < 0.999) {                // the painted red of the sign on boards, asphalt and water
			float red = smoothstep(0.02, 0.16, c.r - 1.75 * max(c.g, c.b)) * exp(-distance(at, sign_at) * 0.028) * (wet > 0.5 ? 1.0 : 0.55 * step(6.3, at.y));
			c = mix(c, vec3(c.r * 0.30, c.g * 0.9, c.b * 0.9), red * (1.0 - neon));
		}
		float warm = smoothstep(0.45, 0.9, c.r) * smoothstep(0.05, 0.3, c.r - c.b);
		c *= 1.0 + warm * breath * 0.035 * (sin(clock * 1.3 + dot(floor(at * 0.45), vec3(3.1, 5.7, 9.2))) + 0.6 * sin(clock * 3.7 + dot(floor(at * 0.45), vec3(7.3, 1.7, 2.9))));
	}
	c = clamp(c, 0.0, 1.0);
	ALBEDO = c;
}
