// splat_air.gdshader — what hangs or falls in front of a splat scene
// (draft 1, 2026-12-23). One MultiMesh of small quads; `kind` says what
// they are: 0 rain, 1 rings on the wet ground, 2 dust in the light, 3 mist.
// Everything moves in the vertex stage from `clock`; nothing is simulated.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, depth_test_disabled, cull_disabled, shadows_disabled, fog_disabled;

uniform int kind = 0;
uniform float clock = 0.0;
uniform vec4 paint : source_color = vec4(1.0);
uniform vec3 low = vec3(-4.0, -1.6, -14.0);     // the box they live in
uniform vec3 high = vec3(4.0, 3.5, -2.0);
varying float a;
varying float turn;

float hash(float n) { return fract(sin(n * 78.233) * 43758.5453); }

void vertex() {
    float id = float(INSTANCE_ID) + 1.0;
    vec3 h = vec3(hash(id), hash(id * 1.7 + 3.0), hash(id * 2.3 + 9.0));
    vec3 p = mix(low, high, h);
    vec2 size = vec2(0.01);
    a = 1.0;
    turn = h.x * 6.28;
    if (kind == 0) {
        float speed = 8.5 + 2.0 * h.x;
        p.y = low.y + mod(h.y * (high.y - low.y) - clock * speed, high.y - low.y);
        p.x += (p.y - low.y) * 0.05;
        size = vec2(0.0016 * -p.z * 0.6 + 0.0012, 0.17 + 0.10 * h.z);
        a = 0.30 + 0.35 * h.z;
    } else if (kind == 1) {
        float life = fract(clock * (0.9 + 0.5 * h.x) + h.y);
        float n = floor(clock * (0.9 + 0.5 * h.x) + h.y);
        p.x = mix(low.x, high.x, hash(id + n * 7.0));
        p.z = mix(low.z, high.z, pow(hash(id * 3.0 + n * 5.0), 1.4));
        p.y = low.y;
        size = vec2(0.14 * life + 0.01, (0.14 * life + 0.01) * clamp(1.6 / max(-p.z, 0.5), 0.05, 0.8));
        a = (1.0 - life) * 0.55;
    } else if (kind == 2) {
        p += vec3(sin(clock * 0.21 + h.y * 20.0), sin(clock * 0.17 + h.z * 20.0) * 0.7, 0.0) * 0.35;
        size = vec2(0.0042 + 0.0050 * h.x * h.x);
        a = 0.35 + 0.65 * abs(sin(clock * (0.3 + h.x) + h.z * 9.0));
    } else {
        p.x = mix(low.x, high.x, fract(h.x + clock * (0.004 + 0.006 * h.y))) ;
        size = vec2(9.0 + 9.0 * h.z, 1.1 + 1.2 * h.y) * (-p.z / 30.0);
        a = sin(fract(h.x + clock * (0.004 + 0.006 * h.y)) * PI) * (0.5 + 0.5 * h.y);
    }
    vec3 c = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
    c.xy += VERTEX.xy * size;
    POSITION = PROJECTION_MATRIX * vec4(c, 1.0);
}

void fragment() {
    vec2 q = UV * 2.0 - 1.0;
    float m;
    if (kind == 0) {
        m = (1.0 - q.x * q.x) * smoothstep(1.0, -0.6, q.y);
    } else if (kind == 1) {
        float r = length(q);
        m = smoothstep(0.55, 0.85, r) * smoothstep(1.0, 0.88, r);
    } else {
        m = exp(-dot(q, q) * 3.2) * smoothstep(1.0, 0.75, length(q));
    }
    ALBEDO = paint.rgb;
    ALPHA = paint.a * a * m;
}
