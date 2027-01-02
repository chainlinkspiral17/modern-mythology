// life_folk.gdshader: somebody in a lit room, seen from the dark outside through glass and lace (draft 1, 2027-01-02): dark against the lamps, warm where the lamps behind and over them reach round.
// PlacePeople.gd "folk" wears it: real bodies that stand on the real floor.
shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;
uniform vec3 dark : source_color = vec3(0.16, 0.09, 0.05);
uniform vec3 lamp : source_color = vec3(1.0, 0.62, 0.30);
uniform float much = 0.30;
varying vec3 n;
varying vec3 at;
void vertex() { n = MODEL_NORMAL_MATRIX * NORMAL; at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 w = normalize(n);
	vec3 v = normalize(CAMERA_POSITION_WORLD - at);
	float rim = pow(1.0 - abs(dot(w, v)), 2.5);
	vec3 o = dark * 0.35 + lamp * much * (0.28 * max(w.y, 0.0) + 0.9 * rim * (0.4 + 0.6 * max(w.y + 0.3, 0.0)));
	ALBEDO = o;
}
