// real_splat.gdshaderinc: one splat out of four small pictures, 16 bytes: place 16 bits an axis, facing, light it stands in, size, turn, lamp light, luck
uniform sampler2D s0 : filter_nearest, repeat_disable;
uniform sampler2D s1 : filter_nearest, repeat_disable;
uniform sampler2D s2 : filter_nearest, repeat_disable;
uniform sampler2D s3 : filter_nearest, repeat_disable;
uniform int first = 0;
uniform vec3 low = vec3(0.0);
uniform vec3 span = vec3(1.0);
uniform float clock = 0.0;
uniform float breeze = 1.0;
float two(vec2 b) { return (floor(b.x * 255.0 + 0.5) * 256.0 + floor(b.y * 255.0 + 0.5)) / 65535.0; }
vec3 unfold(vec2 o) { o = o * 2.0 - 1.0; vec3 n = vec3(o, 1.0 - abs(o.x) - abs(o.y)); if (n.z < 0.0) { n.xy = (1.0 - abs(n.yx)) * vec2(n.x >= 0.0 ? 1.0 : -1.0, n.y >= 0.0 ? 1.0 : -1.0); } return normalize(n); }
// far off a block shows a part of its splats, each a little larger: the share falls evenly with the way to it, the ones that leave shrink away first, so nothing blinks
uniform float share = 1.0;
uniform float many = 1.0;
float grown(int nth) { return smoothstep(0.0, 0.12, share * 1.12 - (float(nth) + 0.5) / many) / sqrt(share); }
// a room of its own stands here this time: nothing grows through its floor
uniform vec3 cut_low[10];
uniform vec3 cut_high[10];
uniform int cuts = 0;
float stays(vec3 p) {
	for (int k = 0; k < cuts; k++) { if (all(greaterThan(p, cut_low[k])) && all(lessThan(p, cut_high[k]))) { return 0.0; } }
	return 1.0;
}
