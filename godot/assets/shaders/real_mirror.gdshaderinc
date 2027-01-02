// real_mirror.gdshaderinc: what lies in the wet, where the wet lies higher or lower than the mirror of the place was laid for (RealPlace.gd look()).
uniform float mirror_at = -1000.0;         // how high that mirror lies
// where in its picture the thing is that a ray from p meets as far off as this. On the mirror's own height any distance gives the same
vec2 upside(vec3 p, vec3 r, float far, mat4 view, mat4 proj) {
	vec3 x = p + r * far;
	vec4 q = proj * view * vec4(x.x, 2.0 * mirror_at - x.y, x.z, 1.0);
	q.y *= sign(proj[1][1]);                 // this renderer may hand over its projection upside down already
	return clamp(q.xy / max(q.w, 0.01) * 0.5 + 0.5, vec2(0.002), vec2(0.998));
}
// lamps hang some six metres over the street: about where the ray comes by them
float lamps_off(float up) { return clamp(5.5 / max(up, 0.02), 3.0, 160.0); }
