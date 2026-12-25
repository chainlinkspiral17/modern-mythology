// album_splat.gdshader
// ════════════════════════════════════════════════════════════════
// ALBUM IN DEPTH — the playing track's cover as a cloud of soft splats
// (music player light synth, draft 4 · 2026-12-25). Andy: "a splat of the
// album art might be neat as a visualizer."
//
// One MultiMesh instance per cover pixel (MusicVisualizer._album_build):
// its colour is the paint, INSTANCE_CUSTOM = (depth 0..1, a random,
// distance from the cover's centre 0..~1.4, brightness). The vertex stage
// stands each splat at its depth (the bright forward of the dark, so a face
// or a lamp leaves the cover), lifts each ring of the cover by its own band
// of the spectrum (the low ones at the centre, the highs at the rim), and
// turns the quad to the camera. The beat never moves anything: it lights a
// ring that runs out from the centre at a constant rate (the psychedelic
// bible's rule 0); the highs make single splats twinkle.
// ════════════════════════════════════════════════════════════════
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

uniform float clock = 0.0;                         // seconds
uniform float relief : hint_range(0.0, 1.5) = 0.42; // how far the brightest stands from the darkest, in cover half-widths
uniform float low_e = 0.0;
uniform float mid_e = 0.0;
uniform float high_e = 0.0;
uniform float pulse = 0.0;
uniform float bands[16];
uniform float ring = 9.0;                          // the beat's ring, in cover half-widths from the centre
uniform float swell : hint_range(0.5, 3.0) = 2.1;  // splat size against its cell (2.1: the cover reads as a picture, still made of splats)
uniform float hold = 1.0;                          // 1 the cover's own colours … less in a dark mood
uniform vec3 tint = vec3(1.0);

varying vec4 paint;
varying vec2 q;

void vertex() {
    vec4 cd = INSTANCE_CUSTOM;
    float r = cd.z;
    // the band for this ring, blended with the next so the surface stays whole (a step left seams)
    float fb = clamp(r / 1.45 * 15.0, 0.0, 15.0);
    int bi = int(floor(fb));
    float band = mix(bands[bi], bands[min(bi + 1, 15)], fb - float(bi));
    vec3 seat = MODEL_MATRIX[3].xyz;
    float cell = length(MODEL_MATRIX[0].xyz);
    // depth: the picture's own relief, deepened a little by the bass; each ring lifted by its band
    float z = (cd.x - 0.5) * relief * (1.0 + 0.5 * low_e) + band * 0.16 * (1.0 - 0.35 * r);
    // every splat breathes round its seat at its own slow constant rate
    float ph = cd.y * 6.2831;
    vec3 wander = vec3(sin(clock * 0.31 + ph), cos(clock * 0.27 + ph * 1.7), 0.0) * cell * 0.22;
    vec3 centre = seat + wander + vec3(0.0, 0.0, z);
    // highs: a few splats at a time flare
    float tw = step(0.93, fract(cd.y * 13.0 + clock * 0.9)) * high_e;
    float size = cell * swell * (1.0 + 0.9 * tw);
    vec3 right = INV_VIEW_MATRIX[0].xyz;
    vec3 up = INV_VIEW_MATRIX[1].xyz;
    vec3 world = centre + (right * VERTEX.x + up * VERTEX.y) * size;
    POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(world, 1.0);
    q = VERTEX.xy * 2.0;
    float d = r - ring;
    float lit = 1.0 + 1.1 * exp(-d * d * 55.0) * step(-0.02, ring) + 0.25 * band + 1.4 * tw;
    vec3 c = COLOR.rgb;
    float grey = dot(c, vec3(0.3, 0.59, 0.11));
    c = mix(vec3(grey), c, hold) * tint;
    paint = vec4(c * lit, COLOR.a);
}

void fragment() {
    float a = exp(-dot(q, q) * 2.6) * paint.a;
    if (a < 0.01) {
        discard;
    }
    ALBEDO = clamp(paint.rgb, vec3(0.0), vec3(1.0));
    ALPHA = a;
}
