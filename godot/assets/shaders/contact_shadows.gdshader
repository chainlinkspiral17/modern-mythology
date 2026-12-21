// contact_shadows.gdshader — screen-space ambient occlusion for the VN's 3D
// view (pass 813). The Compatibility renderer has no SSAO and the builders'
// boxes are four vertices a wall, so nothing darkened corners, floor-to-wall
// joins or the feet of furniture: the main source of "it's all flat".
//
// A full-screen quad parented to the camera reads the depth buffer, rebuilds
// each pixel's view-space position and normal (from depth derivatives), and
// counts how much nearby geometry rises above that pixel's tangent plane
// within `radius` metres, and lays black over the pixel at that alpha, before the painter
// (a canvas pass) brushes the frame — so the shadow is painted like the rest.
// Background3D adds it (MM_CONTACT_AO=0 turns it off for an A/B).
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, depth_test_disabled, shadows_disabled, fog_disabled;

uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform float radius = 0.6;           // metres around the point that can occlude it
uniform float strength = 0.4;         // how dark a fully enclosed crease goes (0..1)
uniform float bias = 0.03;            // metres: a plane does not shadow itself
uniform float max_distance = 40.0;    // metres: beyond, fade out (far scenery stays clean)
uniform float power = 1.0;            // shapes the falloff from crease to open wall
uniform float gain = 4.0;             // occlusion sum -> 0..1
uniform bool debug_view = false;      // MM_CONTACT_AO_DEBUG=1: the occlusion alone, white = open

const int SAMPLES = 12;

void vertex() {
	// a 2x2 QuadMesh drawn straight to clip space: the whole screen, every frame
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

vec3 view_pos(vec2 uv, mat4 inv_proj) {
	float d = texture(depth_tex, uv).r;
	vec3 ndc = vec3(uv, d) * 2.0 - 1.0;   // Compatibility: depth is 0..1, NDC z -1..1
	vec4 v = inv_proj * vec4(ndc, 1.0);
	return v.xyz / v.w;
}

void fragment() {
	float d = texture(depth_tex, SCREEN_UV).r;
	float ao = 0.0;
	if (d < 0.99999) {
		vec3 p = view_pos(SCREEN_UV, INV_PROJECTION_MATRIX);
		float dist = -p.z;
		vec3 n = normalize(cross(dFdx(p), dFdy(p)));
		if (dot(n, p) > 0.0) { n = -n; }   // face the camera
		// the radius on screen: metres -> uv at this depth
		float r_uv = radius * PROJECTION_MATRIX[1][1] * 0.5 / max(dist, 0.05);
		r_uv = min(r_uv, 0.18);
		float occ = 0.0;
		// (pass 814) per-pixel jitter of BOTH the spin and the sample radii
		// (interleaved gradient noise): a fixed 4x4 spin stepped the shading in
		// bands as samples crossed off the ceiling one by one — the user's "line
		// running across the center of the screen". Noise the painter smooths
		// replaces the bands.
		float ign = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
		float ign2 = fract(ign * 1.61803399 + 0.5);
		float rot = ign * 6.2831853;
		for (int i = 0; i < SAMPLES; i++) {
			float t = (float(i) + ign2) / float(SAMPLES);
			float a = rot + float(i) * 2.39996323;          // golden-angle spiral
			vec2 o = vec2(cos(a), sin(a)) * r_uv * t;
			o.x *= VIEWPORT_SIZE.y / VIEWPORT_SIZE.x;       // round on screen
			vec3 s = view_pos(SCREEN_UV + o, INV_PROJECTION_MATRIX);
			vec3 v = s - p;
			float len = length(v);
			float facing = max(dot(n, v / max(len, 1e-4)) - 0.1, 0.0);
			// a smooth falloff to the radius (no in/out step)
			float range = clamp(1.0 - len / radius, 0.0, 1.0);
			occ += (len > bias ? facing * range * range : 0.0);
		}
		ao = pow(clamp(occ / float(SAMPLES) * gain, 0.0, 1.0), power);
		ao *= 1.0 - smoothstep(max_distance * 0.6, max_distance, dist);
	}
	// black at the occlusion's alpha over whatever is drawn: no screen copy, so
	// glass, decals and glows drawn before it survive (a copy of the opaque
	// pass painted back over the frame erased the Kwik Stop's pastry case)
	ALBEDO = debug_view ? vec3(1.0 - ao) : vec3(0.0);
	ALPHA = debug_view ? 1.0 : ao * strength;
}
