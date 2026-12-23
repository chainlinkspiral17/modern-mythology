// voxel_world.gdshader — the same scene as cubes (draft 1, 2026-12-23).
// Opaque and depth-tested: no sorting at all. The picture's own light is
// in the paint; the faces only lean a little so a cube reads as a cube.
shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;

uniform float lean : hint_range(0.0, 0.5) = 0.16;
varying flat vec3 paint;
varying float face;

void vertex() {
    paint = COLOR.rgb;
    face = NORMAL.y * 0.6 + abs(NORMAL.x) * -0.7;   // tops catch the sky, sides fall away
}

void fragment() {
    vec3 c = clamp(paint * (1.0 + lean * face), 0.0, 1.0);
    ALBEDO = c;
}
