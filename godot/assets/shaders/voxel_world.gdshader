// voxel_world.gdshader — the same scene as cubes (draft 1, 2026-12-23).
// Opaque and depth-tested: no sorting at all. The picture's own light is
// in the paint; the faces only lean a little so a cube reads as a cube.
shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;

uniform float lean : hint_range(0.0, 0.5) = 0.16;
uniform float rise = 1.0;                              // 0 nothing … 1 the whole street, built from near to far
varying flat vec3 paint;
varying float face;

void vertex() {
    paint = COLOR.rgb;
    if (rise < 1.0) {
        vec3 p = MODEL_MATRIX[3].xyz;
        float order = clamp(-p.z / 60.0, 0.0, 1.0) * 0.55 + clamp((p.y + 1.6) / 9.0, 0.0, 1.0) * 0.35 + 0.10 * fract(sin(dot(p.xz, vec2(12.99, 78.23))) * 43758.5);
        float g = clamp((rise * 1.12 - order) * 9.0, 0.0, 1.0);
        float bump = g * (1.0 + 0.9 * (1.0 - g) * g);
        VERTEX *= bump;
        VERTEX.y -= (1.0 - g) * 1.5 / max(length(MODEL_MATRIX[1].xyz), 0.001);
        paint = mix(vec3(1.0, 0.86, 0.55), paint, g);
    }
    face = NORMAL.y * 0.6 + abs(NORMAL.x) * -0.7;   // tops catch the sky, sides fall away
}

void fragment() {
    vec3 c = clamp(paint * (1.0 + lean * face), 0.0, 1.0);
    ALBEDO = c;
}
