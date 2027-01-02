// real_car_far.gdshader: the bodies of the cars whose lights real_light_far.gdshader draws, on the same road at the same moment (draft 1, 2027-01-02). Seen from 100 m and more: a body, a darker cabin.
shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;
uniform float night = 1.0;
uniform float clock = 0.0;
uniform vec3 sky_light = vec3(0.030, 0.034, 0.050);
uniform vec3 sun_light = vec3(0.0);
uniform vec3 sun_way = vec3(0.35, 0.55, 0.75);
uniform vec4 haze = vec4(0.040, 0.034, 0.038, 0.0016);
uniform float exposure = 1.0;
uniform float clay = 0.0;
varying vec3 at;
varying vec3 way;
varying vec3 self;
varying flat vec3 coat;
float h1(float n) { return fract(sin(n * 91.3458) * 47453.5453); }
void vertex() {
	vec3 along = MODEL_MATRIX[0].xyz;
	float p = fract(MODEL_MATRIX[1].y + clock * MODEL_MATRIX[1].x);
	vec3 f = normalize(along);
	vec3 s = normalize(cross(f, vec3(0.0, 1.0, 0.0)));
	float who = h1(MODEL_MATRIX[1].y * 37.0 + MODEL_MATRIX[3].x);
	vec3 v = VERTEX;
	v.y *= who > 0.85 ? 1.5 : 1.0;                                   // now and then a van
	self = v;
	at = MODEL_MATRIX[3].xyz + along * p + f * v.x + vec3(0.0, v.y - 0.80, 0.0) + s * v.z;
	way = f * NORMAL.x + vec3(0.0, NORMAL.y, 0.0) + s * NORMAL.z;
	coat = who < 0.3 ? vec3(0.03) : who < 0.55 ? vec3(0.55, 0.55, 0.53) : who < 0.7 ? vec3(0.20, 0.22, 0.25) : who < 0.85 ? vec3(0.28, 0.05, 0.04) : vec3(0.62, 0.60, 0.55);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at, 1.0);
}
void fragment() {
	vec3 n = normalize(way);
	vec3 c = mix(coat, vec3(0.02, 0.025, 0.03), smoothstep(0.86, 0.90, self.y) * (1.0 - smoothstep(1.28, 1.32, self.y)) * step(abs(n.y), 0.7));
	c *= 0.25 + 0.75 * smoothstep(0.0, 0.35, self.y);
	vec3 o = c * (sky_light * (0.6 + 0.4 * n.y) + sun_light * max(dot(n, normalize(sun_way)), 0.0) + vec3(1.0, 0.55, 0.22) * 0.12 * night) * 1.9 * exposure;
	o = mix(o, haze.rgb, 1.0 - exp(-max(length(CAMERA_POSITION_WORLD - at) - 40.0, 0.0) * haze.a));
	ALBEDO = clay > 0.5 ? vec3(0.5) : pow(max(o, vec3(0.0)), vec3(1.0 / 2.2));
}
