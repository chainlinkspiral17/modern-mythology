extends Node3D
## StageCovers — the covers of a bed somebody lies in (draft 1, 2026-12-25).
## Andy, of the first cut: "Sam not under covers right." A set's bed is made:
## a body laid on it lies on top. This is a cover of the bed's own painted cloth
## (tools/splat/covers.py) that goes over whoever does "lie": from the chest down
## to where the set's own cover takes over. It follows the body, breath and all,
## and slides into the lap as they sit up. All of it is worked out in the shader.
##   "covers": {"picture", "box": [x0,z0,x1,z1] and "high": [low, high] as covers.py had them, "on": who,
##              "chest": x of its hem when they lie, "lap": when they sit, "join": where it goes under the set's own, "sheet": [x, z] a clean bit of sheet, "arms": ["l"] under it}
## The bed's head is toward -x.

const SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D picture : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 box;
uniform vec2 high;
uniform float hem;                 // where its edge is where nobody pulls at it
uniform vec3 lap;                  // and how far down it is in somebody's lap; where across the bed they are; how wide
uniform float join;
uniform float sat = 0.0;           // 0 lying .. 1 sitting up: it is in the lap then
uniform float most = 1.0;          // how high a body lifts it over the bed
uniform vec2 sheet;
uniform int parts = 0;
uniform vec4 a[14];                // one end of a part of the body, and how thick it is there
uniform vec4 b[14];
uniform int arms = 0;              // what lies on top of it presses it down
uniform vec4 c[8];
uniform vec4 d[8];
uniform float dayed = 0.0;
uniform vec4 glass = vec4(-0.8, 0.8, 0.8, 2.3);
uniform float glass_z = -1000.0;
uniform vec3 sun_way = vec3(0.0, 0.0, 1.0);
uniform vec3 sun_tone = vec3(0.0);
uniform vec3 in_gain = vec3(1.0);
uniform float in_sat = 1.0;
uniform float worn = 0.0;          // 1: it wears the painting the room stands in (ReliefSet.throw_on), so it goes on from the painted bed
uniform sampler2D paint : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 eye;
uniform mat3 eye_way;
uniform vec2 eye_wide;
varying vec3 at;
varying vec3 up;
varying vec2 own;

float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y); }
float more(float p, float q, float k) { float h = clamp(0.5 + 0.5 * (p - q) / k, 0.0, 1.0); return mix(q, p, h) + k * h * (1.0 - h); }
float bed(vec2 p) {
	vec2 q = (p - box.xy) / (box.zw - box.xy);
	float s = 0.0;
	for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) s += textureLod(picture, q + vec2(float(i), float(j)) * 0.018, 3.0).a;
	float mid = textureLod(picture, q, 2.0).a;
	float rim = smoothstep(0.0, 0.07, min(p.y - box.y - 0.02, box.w - 0.02 - p.y));
	return mix(high.x, high.y, mix(mid, s / 9.0, rim));
}
float body(vec2 p) {
	float h = -9.0;
	for (int i = 0; i < parts; i++) {
		vec2 e = b[i].xz - a[i].xz;
		float t = clamp(dot(p - a[i].xz, e) / max(dot(e, e), 1e-5), 0.0, 1.0);
		vec4 m = mix(a[i], b[i], t);
		float o = length(p - m.xz);
		float r = m.w;
		float y = o < r * 0.8 ? m.y + sqrt(r * r - o * o) : m.y + 0.6 * r - (o - 0.8 * r) * 1.333;      // round on top, then it hangs from there to the bed
		h = i == 0 ? y : more(h, y, 0.035);
	}
	return h;
}
float pressed(vec2 p, float h) {
	for (int i = 0; i < arms; i++) {
		vec2 e = d[i].xz - c[i].xz;
		float t = clamp(dot(p - c[i].xz, e) / max(dot(e, e), 1e-5), 0.0, 1.0);
		vec4 q = mix(c[i], d[i], t);
		float o = length(p - q.xz) / (q.w * 1.7);
		if (o < 1.0) {
			h = min(h, mix(q.y - q.w * 0.75, h, o * o * o));
		}
	}
	return h;
}
float lie(vec2 p, float in_) {
	float f = bed(p) + 0.016;
	float g = min(body(p) + 0.024, f + most);
	float h = more(f, g, 0.06);
	float over = smoothstep(0.0, 0.05, h - f);
	float rug = n2(p * vec2(9.0, 5.0) + 3.1) - 0.5 + 0.5 * (n2(p * vec2(21.0, 11.0) + 8.7) - 0.5);
	h += rug * (0.012 + 0.030 * sat);
	h += sat * 0.030 * exp(-(in_ - 0.10) * (in_ - 0.10) / 0.010) * (0.4 + 1.0 * n2(vec2(p.y * 7.0, 2.0)));                  // what slid down lies in a roll
	h += 0.016 * smoothstep(0.0, 0.035, in_) * (1.0 - smoothstep(0.11, 0.16, in_));                        // the sheet turned over the edge
	h -= 0.020 * (1.0 - smoothstep(0.0, 0.022, in_));                                                      // and the hem lies on
	h = max(pressed(p, h), f - 0.010);
	return mix(h, f - 0.055, smoothstep(join - 0.20, join, p.x));
}
void vertex() {
	float z = mix(box.y + 0.022, box.w - 0.022, UV.y);
	float wave = (n2(vec2(UV.y * 9.0, 1.7)) - 0.5) * (0.035 + 0.05 * sat);
	float edge = mix(hem - 0.085 * smoothstep(0.20, 0.42, abs(z - lap.y)), lap.x, sat * (1.0 - smoothstep(lap.z * 0.55, lap.z * 1.7, abs(z - lap.y)))) + wave;
	float x = mix(edge, join, UV.x * UV.x * 0.45 + UV.x * 0.55);
	float in_ = x - edge;
	vec2 p = vec2(x, z);
	const float STEP = 0.006;
	float h = lie(p, in_), hx = lie(p + vec2(STEP, 0.0), in_ + STEP), hz = lie(p + vec2(0.0, STEP), in_);
	up = normalize(vec3(h - hx, STEP, h - hz));
	at = vec3(x, h, z);
	own = vec2(in_, z);
	VERTEX = at;
}
void fragment() {
	// its paint goes on from the set's own at the join, turned about; the turned edge is sheet
	vec2 p = vec2(join + (join - at.x) * 0.62, own.y);
	vec3 cloth = texture(picture, (p - box.xy) / (box.zw - box.xy)).rgb;
	float to = own.y / 0.5;
	vec2 s = sheet + vec2(own.x - 0.07, (abs(fract(to * 0.5) * 2.0 - 1.0) - 0.5) * 0.5);
	vec3 white = textureGrad(picture, (s - box.xy) / (box.zw - box.xy), dFdx(own) / (box.zw - box.xy), dFdy(own) / (box.zw - box.xy)).rgb;
	float fold = 1.0 - smoothstep(0.128, 0.136, own.x + 0.012 * (n2(own.yy * 14.0) - 0.5));
	vec3 r = mix(cloth, white * 0.80, fold);
	r *= r;
	if (worn > 0.5) {
		vec3 q = (at - eye) * eye_way;
		vec2 t = vec2(q.x, -q.y) / (max(-q.z, 0.01) * eye_wide) * 0.5 + 0.5;
		r = mix(texture(paint, t).rgb, textureLod(paint, t, 4.5).rgb, 0.5 * (1.0 - smoothstep(join - 0.25, join - 0.05, at.x))) * mix(0.86, 1.0, smoothstep(join - 0.25, join - 0.05, at.x));      // where it lies over her it is one calm cloth, no sun of its own
	}
	vec3 n = normalize(up);
	n *= sign(dot(n, (INV_VIEW_MATRIX[3].xyz - at)));
	float day_ = 0.70 + 0.42 * max(dot(n, normalize(vec3(0.35, 0.62, -0.70))), 0.0) + 0.16 * n.y;
	r *= mix(day_, 1.0, smoothstep(join - 0.32, join - 0.08, at.x));
	r *= 1.0 - 0.45 * smoothstep(0.128, 0.140, own.x) * (1.0 - smoothstep(0.140, 0.175, own.x));       // the turned edge's own shade
	r *= mix(0.72, 1.0, smoothstep(0.0, 0.016, own.x));
	if (dayed > 0.5) {
		float grey = dot(r, vec3(0.30, 0.59, 0.11));
		vec3 bare = r;
		r = mix(vec3(grey), r, in_sat) * in_gain;
		if (worn < 0.5 && sun_tone.r > 0.001 && sun_way.z > 0.05) {
			float t = (at.z - glass_z) / sun_way.z;
			vec2 h = at.xy - sun_way.xy * t;
			float soft = 0.012 + 0.022 * t;
			vec2 q = smoothstep(glass.xy - soft, glass.xy + soft, h) * smoothstep(glass.zw + soft, glass.zw - soft, h);
			vec2 mid = abs(h - (glass.xy + glass.zw) * 0.5);
			float bars = smoothstep(0.02, 0.02 + soft * 1.6, mid.x) * smoothstep(0.02, 0.02 + soft * 1.6, mid.y);
			r += (min(bare, vec3(0.13)) + 0.012) * sun_tone * q.x * q.y * bars * max(dot(n, -sun_way), 0.0);
		}
	}
	ALBEDO = max(r, vec3(0.0));
}
"""
var mat := ShaderMaterial.new()
var spec := {}
var _in := false                   ## somebody is in the bed
var _k := 0.0


func open(d: Dictionary) -> bool:
	var img := Image.load_from_file(ProjectSettings.globalize_path(String(d["picture"])))
	if img == null:
		return false
	spec = d
	img.generate_mipmaps()
	mat.shader = Shader.new()
	mat.shader.code = SHADER
	mat.set_shader_parameter("picture", ImageTexture.create_from_image(img))
	mat.set_shader_parameter("box", Vector4(d["box"][0], d["box"][1], d["box"][2], d["box"][3]))
	mat.set_shader_parameter("high", Vector2(d["high"][0], d["high"][1]))
	mat.set_shader_parameter("sheet", Vector2(d["sheet"][0], d["sheet"][1]))
	mat.set_shader_parameter("join", float(d["join"]))
	mat.set_shader_parameter("hem", float(d["chest"]))
	mat.set_shader_parameter("lap", Vector3(float(d["lap"]), float(d["across"]), float(d.get("pulls", 0.42))))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nx := 72
	var nz := 120
	for j in nz + 1:
		for i in nx + 1:
			var w := float(j) / nz
			w = lerpf(w, 0.5 - 0.5 * cos(w * PI), 0.55)      # closer together where it goes over the side
			st.set_uv(Vector2(float(i) / nx, w))
			st.add_vertex(Vector3(float(i) / nx, 0, w))
	for j in nz:
		for i in nx:
			var q := j * (nx + 1) + i
			for o: int in [q, q + 1, q + nx + 1, q + 1, q + nx + 2, q + nx + 1]:
				st.add_index(o)
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = mat
	mi.custom_aabb = AABB(Vector3(-50, -5, -50), Vector3(100, 20, 100))
	add_child(mi)
	return true


## where the body is now. `sk` and `play` are the sleeper's bones and BodyPlay; `lies` whether that is what they do
func follow(sk: Skeleton3D, play: Object, lies: bool) -> void:
	if lies:
		_in = true
		_k = smoothstep(0.10, 0.72, float(play.get("_sat")))
	elif _in:
		_k = 1.0
	mat.set_shader_parameter("sat", _k)
	mat.set_shader_parameter("most", lerpf(0.60, 0.05, _k))
	var a := PackedVector4Array()
	var b := PackedVector4Array()
	if lies:
		var pt := func(n: String, off := Vector3.ZERO) -> Vector3:
			return sk.global_transform * (sk.get_bone_global_pose(sk.find_bone(n)) * off)
		var put := func(p: Vector3, r: float, q: Vector3, s: float) -> void:
			a.append(Vector4(p.x, p.y, p.z, r))
			b.append(Vector4(q.x, q.y, q.z, s))
		var w := float(spec.get("wide", 1.0))
		for x: float in [-0.075, 0.075]:
			put.call(pt.call("hips", Vector3(x, 0, 0)), 0.125 * w, pt.call("chest", Vector3(x, 0.02, 0.03)), 0.140 * w)
			put.call(pt.call("chest", Vector3(x, 0.02, 0.03)), 0.140 * w, pt.call("neck", Vector3(x * 1.3, -0.06, 0.0)), 0.095 * w)
		for s: String in ["l", "r"]:
			put.call(pt.call("thigh_" + s), 0.09 * w, pt.call("shin_" + s), 0.065 * w)
			put.call(pt.call("shin_" + s), 0.065 * w, pt.call("foot_" + s), 0.06 * w)
		for s: String in spec.get("arms", []):
			put.call(pt.call("arm_" + s), 0.055 * w, pt.call("fore_" + s), 0.048 * w)
			put.call(pt.call("fore_" + s), 0.050 * w, pt.call("hand_" + s), 0.045 * w)
			put.call(pt.call("hand_" + s), 0.045 * w, pt.call("fing2_" + s, Vector3(0, 0.05, 0)), 0.045 * w)
	var c := PackedVector4Array()
	var d := PackedVector4Array()
	if lies:
		for s: String in ["l", "r"]:
			if s in (spec.get("arms", []) as Array):
				continue
			var q: Array = ["arm_" + s, "fore_" + s, "hand_" + s].map(func(n: String) -> Vector3: return sk.global_transform * sk.get_bone_global_pose(sk.find_bone(n)).origin)
			q.append(sk.global_transform * (sk.get_bone_global_pose(sk.find_bone("fing2_" + s)) * Vector3(0, 0.05, 0)))
			var thick := [0.055, 0.047, 0.036, 0.030, 0.026]
			for i in 3:
				c.append(Vector4(q[i].x, q[i].y, q[i].z, thick[i]))
				d.append(Vector4(q[i + 1].x, q[i + 1].y, q[i + 1].z, thick[i + 1]))
	mat.set_shader_parameter("arms", c.size())
	c.resize(8)
	d.resize(8)
	mat.set_shader_parameter("c", c)
	mat.set_shader_parameter("d", d)
	var n := a.size()
	a.resize(14)
	b.resize(14)
	mat.set_shader_parameter("parts", n)
	mat.set_shader_parameter("a", a)
	mat.set_shader_parameter("b", b)
