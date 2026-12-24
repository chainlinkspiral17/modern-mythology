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

// ── effects (draft 2, 2026-12-23): each is off at 0 and costs a compare ──
// Regions are boxes in the PICTURE: (left, top, right, bottom) as fractions of
// its frame, so they are read straight off the painting.
uniform vec2 lens = vec2(1.0);                        // half width / height of the picture at distance 1
uniform float clock = 0.0;                            // seconds
uniform float wind = 0.0;                             // metres at the free end
uniform vec4 wind_box[6];
uniform float water = 0.0;
uniform vec4 water_box = vec4(0.0);
uniform float flick = 1.0;                            // brightness inside flick_box
uniform vec4 flick_box = vec4(0.0);
uniform float gather = 1.0;                           // 0 dust … 1 the room
uniform vec3 tint = vec3(1.0);                        // a relight: multiplied in
uniform vec3 fog_paint = vec3(0.0);
uniform float fog = 0.0;                              // per metre
uniform float glow_keep = 0.0;                        // how much the picture's own lamps resist the tint
// splat video, the picture's kind: an atlas of small frames, seen from the picture's viewpoint
uniform sampler2D film : filter_linear, repeat_disable;
uniform ivec2 film_grid = ivec2(0);
uniform float film_at = 0.0;                          // frame, with a fraction
uniform vec4 film_box = vec4(0.0);
// splat video, the figure's kind: where each splat has moved to, frame by frame
uniform sampler2D motion : filter_nearest, repeat_disable;
uniform ivec3 motion_size = ivec3(0);                 // width, rows a frame, frames
uniform float motion_at = 0.0;

// a lens that can look at one thing: what is not at `focus` metres softens
uniform float focus = 4.0;
uniform float aperture = 0.0;                         // metres across; 0 = everything sharp

varying vec2 q;
varying flat vec4 paint;

vec3 to_linear(vec3 c) {
    return mix(pow((c + 0.055) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045)));
}

float hash(float n) { return fract(sin(n * 91.3458) * 47453.5453); }

float inside(vec4 b, vec2 p, float soft) {
    vec2 a = smoothstep(b.xy - soft, b.xy + soft, p) * (1.0 - smoothstep(b.zw - soft, b.zw + soft, p));
    return a.x * a.y;
}

vec3 film_frame(int k, vec2 p) {
    k = k % (film_grid.x * film_grid.y);
    vec2 cell = vec2(float(k % film_grid.x), float(k / film_grid.x));
    return textureLod(film, (cell + clamp(p, 0.004, 0.996)) / vec2(film_grid), 0.0).rgb;
}

void vertex() {
    vec3 w = MODEL_MATRIX[3].xyz;
    paint = COLOR;
    float grow = swell;
    vec3 seed = MODEL_MATRIX[3].xyz;
    vec2 pic = vec2(0.5 + 0.5 * seed.x / max(-seed.z, 0.05) / lens.x, 0.5 - 0.5 * seed.y / max(-seed.z, 0.05) / lens.y);
    if (motion_size.x > 0) {
        int f0 = int(motion_at) % motion_size.z;
        int f1 = (f0 + 1) % motion_size.z;
        ivec2 at = ivec2(INSTANCE_ID % motion_size.x, INSTANCE_ID / motion_size.x);
        vec3 m0 = texelFetch(motion, at + ivec2(0, f0 * motion_size.y), 0).xyz;
        vec3 m1 = texelFetch(motion, at + ivec2(0, f1 * motion_size.y), 0).xyz;
        w += mix(m0, m1, fract(motion_at));
    }
    if (wind > 0.0) {
        float k = 0.0;
        for (int i = 0; i < 6; i++) {
            k = max(k, inside(wind_box[i], pic, 0.02));
        }
        float gust = 0.6 + 0.4 * sin(clock * 0.43 + seed.x * 0.5);
        vec2 s = vec2(sin(clock * 1.9 + seed.y * 5.0 + seed.x * 2.0), 0.35 * sin(clock * 2.7 + seed.x * 6.0));
        w.xy += s * wind * k * gust * (0.5 + 0.5 * hash(floor(seed.x * 9.0) + floor(seed.y * 9.0) * 7.0));
    }
    if (water > 0.0) {
        float k = inside(water_box, pic, 0.015);
        float d = -seed.z;
        float wave = sin(seed.x * 1.7 + d * 0.9 - clock * 1.1) * 0.6 + sin(seed.x * -0.8 + d * 2.3 - clock * 1.7) * 0.4;
        w.y += wave * water * k * (0.5 + d * 0.02);
        w.x += sin(clock * 0.6 + d * 1.3) * water * k * (1.0 + d * 0.06);
        paint.rgb *= 1.0 + k * wave * 0.22;
    }
    if (film_grid.x > 0) {
        int k0 = int(film_at);
        vec3 now = mix(film_frame(k0, pic), film_frame(k0 + 1, pic), fract(film_at));
        vec3 was = film_frame(0, pic);
        paint.rgb = clamp(paint.rgb + (now - was) * inside(film_box, pic, 0.02), 0.0, 1.0);
    }
    paint.rgb *= mix(1.0, flick, inside(flick_box, pic, 0.03));
    float lamp = smoothstep(0.55, 0.9, max(paint.r, paint.g)) * glow_keep;
    paint.rgb *= mix(tint, vec3(1.0), lamp);
    paint.rgb = mix(paint.rgb, fog_paint, (1.0 - exp(-fog * max(-seed.z, 0.0))) * (1.0 - 0.6 * lamp));
    if (gather < 1.0) {
        float id = float(INSTANCE_ID);
        vec3 h = vec3(hash(id), hash(id + 17.0), hash(id + 41.0)) - 0.5;
        float g = smoothstep(0.0, 1.0, clamp(gather * 1.9 - 0.9 * (0.65 * length(seed.xy) / (3.0 - seed.z * 0.4) + 0.35 * hash(id + 5.0)), 0.0, 1.0));
        float far = 1.0 - g;
        w += h * far * (2.2 - seed.z * 0.16) + vec3(sin(clock * 0.3 + h.y * 9.0), sin(clock * 0.23 + h.x * 9.0), 0.0) * far * 0.5;
        grow *= mix(0.32, 1.0, g);
        paint.a *= mix(0.55, 1.0, g);
    }
    vec3 c = (VIEW_MATRIX * vec4(w, 1.0)).xyz;
    mat3 A = mat3(VIEW_MATRIX) * mat3(MODEL_MATRIX) * grow;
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
    if (aperture > 0.0) {
        float coc = min(aperture * abs(iz - 1.0 / focus), 0.05);
        float was = max(xx * yy - xy * xy, 1e-16);
        xx += coc * coc;
        yy += coc * coc;
        paint.a *= clamp(pow(was / max(xx * yy - xy * xy, 1e-16), 0.16), 0.22, 1.0);     // the same paint, spread thinner
        paint.a *= smoothstep(0.30, 0.62, -c.z / focus);                    // and what stands in the way steps aside
    }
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
}

void fragment() {
    float r2 = dot(q, q);
    if (r2 > reach * reach) {
        discard;
    }
    ALBEDO = linear_paint ? to_linear(paint.rgb) : paint.rgb;
    ALPHA = paint.a * exp(-0.5 * r2);
}
