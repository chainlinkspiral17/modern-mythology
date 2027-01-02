// real_light.gdshaderinc: what every surface of a real place shares (draft 1, 2026-12-28). RealPlace.gd sets these.
uniform float dawn = 1.0;                 // how bright the sky's light is
uniform float lamps = 1.0;                // and the lamps'
uniform float exposure = 1.0;
uniform vec3 hour = vec3(1.0);             // later than it was lit: the whole of it is brought down (StageDay.gd)
uniform vec4 haze = vec4(0.200, 0.085, 0.095, 0.0010);   // the morning air: colour, and how thick a metre of it is
uniform float clay = 0.0;                 // 1: the bare model, no paint; 2: how far everything is from the camera
uniform float far_white = 90.0;
vec3 shown(vec3 c, float d) {             // light to screen: soft in the bright end, a little air
	c = mix(c * exposure, haze.rgb, 1.0 - exp(-max(d - 6.0, 0.0) * haze.a)) * hour;
	c = c * (1.0 + c / 9.0) / (1.0 + c * 0.62);
	c = min(pow(max(c, vec3(0.0)), vec3(1.0 / 2.2)), vec3(1.0));
	return mix(c, c * c * (3.0 - 2.0 * c), 0.42);
}
vec3 depth_grey(float d) { return vec3(1.0 - clamp(log2(max(d, 0.6) / 0.6) / log2(far_white / 0.6), 0.0, 1.0)); }
// the dawn's colour on things: his walls and lawns keep their own greys and browns under a violet sky
uniform float calmer = 0.55;
vec3 calm(vec3 s) { float l = dot(s, vec3(0.30, 0.55, 0.15)); return mix(s, vec3(l) * vec3(1.10, 0.96, 1.00), calmer); }
// the sun, just clear of the roofs in the southeast: it reaches what stands high, and what stands open
uniform vec3 sun_way = vec3(0.790, 0.112, 0.603);
uniform vec3 sun_light = vec3(1.0, 0.40, 0.11);
uniform float sun = 0.55;
// lamps put up for a night in a place that was built by day (RealPlace.gd bulbs): where and how far each reaches, its color
uniform vec4 bulb_at[12];
uniform vec4 bulb_light[12];
uniform int bulbs = 0;
vec3 bulbs_on(vec3 p, vec3 n) {
	vec3 all_ = vec3(0.0);
	for (int i = 0; i < bulbs; i++) {
		vec3 to_ = bulb_at[i].xyz - p;
		float r = length(to_);
		float w = bulb_at[i].w;
		float fade = clamp(1.0 - pow(r / w, 4.0), 0.0, 1.0);
		all_ += bulb_light[i].rgb * fade * fade / (1.0 + r * r * 0.06) * (0.22 + 0.78 * max(dot(n, to_ / max(r, 0.01)), 0.0));
	}
	return all_;
}
uniform float risen = 0.0;                // 1: the sun is up; how much of it reaches a corner was reckoned (reach) and need not be guessed
vec3 sunned(vec3 n, vec3 p, vec3 open_, float reach) { return risen > 0.5 ? sun_light * sun * max(dot(n, normalize(sun_way)), 0.0) * reach : sun_light * sun * max(dot(n, sun_way), 0.0) * smoothstep(1.2, 5.0, p.y) * smoothstep(0.03, 0.22, open_.r); }
