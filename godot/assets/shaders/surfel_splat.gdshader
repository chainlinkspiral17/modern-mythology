// surfel_splat.gdshader — flat solid splats for a place the camera walks
// through (draft 1, 2026-12-24). One MultiMesh instance per splat: two flat
// axes and a colour (tools/splat/views_to_splat.py). Solid, so the depth
// buffer sorts them and the camera may go anywhere. `loose` lets the walls
// come apart into their dabs of paint; `focus` / `aperture` as the soft ones.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;

uniform float swell = 1.0;
uniform float loose = 0.0;
uniform float clock = 0.0;
uniform vec3 eye = vec3(0.0);
uniform float form = 1.0;          // 0 dust .. 1 the room, spreading out from the eye
uniform float form_from = 20.0;    // metres it has reached
varying vec2 q;
varying flat vec3 paint;

float hash(float n) { return fract(sin(n * 91.3458) * 47453.5453); }

void vertex() {
    float id = float(INSTANCE_ID);
    paint = COLOR.rgb;
    q = VERTEX.xy;
    vec3 w = MODEL_MATRIX[3].xyz;
    float d = distance(w, eye);
    float there = smoothstep(form_from + 0.8, form_from - 1.2, d + hash(id) * 1.5);
    float out_ = max(loose, (1.0 - there) * (1.0 - form) );
    vec3 h = vec3(hash(id + 3.0), hash(id + 17.0), hash(id + 41.0)) - 0.5;
    w += (h * 1.4 + vec3(sin(clock * 0.4 + h.y * 12.0), sin(clock * 0.31 + h.x * 12.0) + 0.6, 0.0) * 0.25) * out_;
    float size = swell * mix(1.0, 0.35, clamp(out_, 0.0, 1.0));
    vec3 v = w + (MODEL_MATRIX[0].xyz * VERTEX.x + MODEL_MATRIX[1].xyz * VERTEX.y) * size;
    POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(v, 1.0);
}

void fragment() {
    if (dot(q, q) > 1.0) {
        discard;
    }
    ALBEDO = paint;
}
