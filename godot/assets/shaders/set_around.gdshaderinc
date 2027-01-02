// set_around.gdshaderinc: the room a set stands in, seen all round from one place (tools/splat/bungalow/cyc.py "around"), for what has it in it: brass, silver, glass, varnish.
// The picture is bent to the walls it was taken within, so a lamp stays where it hangs as one walks by.
uniform bool rounded = false;
uniform sampler2D around : filter_linear_mipmap, repeat_enable;
uniform vec3 around_at = vec3(0.0);
uniform vec3 around_much = vec3(1.0);      // as the room's own light is brought onto the screen
uniform vec3 around_low = vec3(-1.0);
uniform vec3 around_high = vec3(1.0);
vec3 room_at(vec3 p, vec3 d, float lod) {
	vec3 i = 1.0 / (d + vec3(1e-5) * sign(d + vec3(1e-9)));
	p = clamp(p, around_low + 0.01, around_high - 0.01);
	vec3 far = max((around_low - p) * i, (around_high - p) * i);
	vec3 q = normalize(p + d * min(far.x, min(far.y, far.z)) - around_at);
	vec2 uv = vec2(atan(q.x, -q.z) / 6.2831853 + 0.5, acos(clamp(q.y, -1.0, 1.0)) / 3.1415927);
	vec3 c = textureLod(around, uv, lod).rgb;
	return c * c * 4.0 * around_much;
}
