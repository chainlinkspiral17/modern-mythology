// gauss_splat.gdshader
// ════════════════════════════════════════════════════════════════
// A real 3D Gaussian splat in the Compatibility renderer — draft 1
// (2026-12-23). One MultiMesh instance per splat: the instance's basis
// columns are the Gaussian's three axes in metres (one sigma each), its
// colour is the paint. The vertex stage projects the 3D covariance to
// the screen (Kerbl et al. 2023), the fragment stage is one exp().
//
// No compute shader and no per-frame sort, so it runs where the plugins
// need Forward+: image_to_splat.py bakes the instances far-to-near for
// the picture's own viewpoint, and a VN camera only drifts.
// ════════════════════════════════════════════════════════════════
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

uniform float reach : hint_range(1.0, 4.0) = 2.6;    // quad half-width in sigmas
uniform float soften : hint_range(0.0, 1.5) = 0.35;  // px: never thinner than this (no shimmer)
uniform bool linear_paint = false;                    // true if the output is linear (Forward+)
uniform float swell : hint_range(0.5, 2.0) = 1.0;    // all splats bigger / smaller

varying vec2 q;
varying flat vec4 paint;

vec3 to_linear(vec3 c) {
    return mix(pow((c + 0.055) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045)));
}

void vertex() {
    vec3 c = (VIEW_MATRIX * MODEL_MATRIX[3]).xyz;
    mat3 A = mat3(VIEW_MATRIX) * mat3(MODEL_MATRIX) * swell;
    float iz = 1.0 / max(-c.z, 0.05);
    // the three axes seen on the picture plane at distance 1
    vec2 a = A[0].xy * iz + c.xy * A[0].z * iz * iz;
    vec2 b = A[1].xy * iz + c.xy * A[1].z * iz * iz;
    vec2 d = A[2].xy * iz + c.xy * A[2].z * iz * iz;
    float px = 2.0 / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
    float s = soften * px;
    float xx = a.x * a.x + b.x * b.x + d.x * d.x + s * s;
    float yy = a.y * a.y + b.y * b.y + d.y * d.y + s * s;
    float xy = a.x * a.y + b.x * b.y + d.x * d.y;
    float mid = 0.5 * (xx + yy);
    float dif = sqrt(max(0.25 * (xx - yy) * (xx - yy) + xy * xy, 0.0));
    vec2 e1 = abs(xy) > 1e-14 ? normalize(vec2(mid + dif - yy, xy)) : (xx >= yy ? vec2(1.0, 0.0) : vec2(0.0, 1.0));
    vec2 e2 = vec2(-e1.y, e1.x);
    q = VERTEX.xy * reach;
    vec2 off = e1 * sqrt(mid + dif) * q.x + e2 * sqrt(max(mid - dif, 0.0)) * q.y;
    POSITION = PROJECTION_MATRIX * vec4(c.xy + off * -c.z, c.z, 1.0);
    if (-c.z < 0.1) {
        POSITION = vec4(2.0, 2.0, 2.0, 1.0);
    }
    paint = COLOR;
}

void fragment() {
    float r2 = dot(q, q);
    if (r2 > reach * reach) {
        discard;
    }
    ALBEDO = linear_paint ? to_linear(paint.rgb) : paint.rgb;
    ALPHA = paint.a * exp(-0.5 * r2);
}
