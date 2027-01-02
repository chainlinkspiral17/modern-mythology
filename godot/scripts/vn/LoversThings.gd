extends "res://scripts/vn/Ch1Things.gd"
## LoversThings — what people handle in chapter 6 of Major Arcana (draft 1, 2027-01-01): Philip's pipe wrench and the drop that falls whatever he does,
## the World's Okayest Weaver mug, the coffee pot, the casserole nobody discusses, a piece of driftwood, the envelope and the photograph with its two
## faces (hands in his pockets; waving), the screen door, and the station wagon whose back door opens.
## StageProps.make() asks here for every name it doesn't know itself. Pictures and the wagon are on the Drive, never in the repo.
##
## The photograph is one card: "polaroid" has the brother's hands in his pockets, "polaroid_waves" has him waving, and both say "He waved." on the back.

const SINK_FLOOR := 0.785      ## what she tips out lands on it
const HER_MUG := Vector3(0.60, 1.020, -6.58)      ## where the coffee in it stands, by the stove
const NAMES := ["pipe_wrench", "drip", "drip_fast", "weaver_mug", "weaver_mug_full", "weaver_mug_half", "weaver_mug_empties", "percolator", "percolator_pours", "casserole", "driftwood", "towel", "old_tap", "door_light", "hall_coats", "back_coats",
	"envelope_bunched", "envelope_hers", "envelope_open", "polaroid", "polaroid_waves", "roberts_screen", "roberts_screen_opens", "roberts_screen_open", "roberts_screen_shuts", "brown_bird"]
const WAGONS := ["roberts_wagon", "roberts_wagon_opens", "roberts_wagon_open", "roberts_wagon_shuts"]
const PIC := "res://assets/3d/splats/%s.webp"
const SCRIPT_ := "res://resources/fonts/Caveat-Variable.ttf"
## kitchen foil: creased into hundreds of little mirrors, and each one shows a piece of the porch: the dark roof, the bright yard, the boards
const FOIL := """shader_type spatial; render_mode cull_disabled, depth_draw_always, blend_mix;
varying vec3 at;
void vertex() { at = VERTEX; }
vec3 h3(vec2 p) { return fract(sin(vec3(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)), dot(p, vec2(419.2, 371.9)))) * 43758.5453); }
vec3 facet(vec2 p) { vec2 i = floor(p), f = fract(p); float a = 9.0, b = 9.0; vec3 w = vec3(0.0); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(float(x), float(y)); vec3 h = h3(i + g); float d = length(g + h.xy - f); if (d < a) { b = a; a = d; w = h; } else if (d < b) { b = d; } } return vec3(w.xy * 2.0 - 1.0 + (w.z - 0.5) * 0.4, b - a); }
void fragment() {
	vec2 p = at.xz + vec2(at.y * 0.7, at.y * 0.5);
	vec3 big = facet(p * 26.0); vec3 small = facet(p * 71.0 + 4.0);
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz + vec3(big.x * 0.20 + small.x * 0.11, 0.0, big.y * 0.20 + small.y * 0.11));
	vec3 v = normalize((INV_VIEW_MATRIX * vec4(-VIEW, 0.0)).xyz);
	vec3 r = reflect(v, n);
	float yard = smoothstep(0.05, 0.40, r.z) * smoothstep(0.80, 0.30, r.y);
	vec3 c = mix(vec3(0.33, 0.30, 0.27), vec3(0.50, 0.475, 0.445), smoothstep(0.3, 1.0, r.y + big.x * 0.2));
	c = mix(c, vec3(0.82, 0.83, 0.82), yard * (0.55 + 0.45 * smoothstep(-0.5, 0.6, small.x)));
	c = mix(c, vec3(0.40, 0.28, 0.20), 0.7 * smoothstep(0.02, -0.25, r.y));
	c += vec3(1.0, 0.93, 0.80) * pow(max(dot(r, normalize(vec3(0.66, 0.46, 0.60))), 0.0), 60.0) * 0.9;
	c *= 0.86 + 0.14 * smoothstep(0.0, 0.10, big.z);
	ALBEDO = vec3(0.0); SPECULAR = 0.0; ROUGHNESS = 1.0;
	EMISSION = c;
	ALPHA = 1.0;
}"""
const DOOR_S := 0.85
const DROP_S := 2.3
const SHUT_AT := 0.0
const HINGE := Vector3(-0.90, 0.0, 0.07)          # the wagon's back door on the curb's side: where it hangs, as the file has it

static func knows(id: String) -> bool:
	return id in NAMES or (id in WAGONS and FileAccess.file_exists("res://assets/3d/splats/wagon.car.bin"))


## what never moves by itself is made once and then only set down again: a coat is thirty thousand corners
const STILL := ["pipe_wrench", "old_tap", "casserole", "driftwood", "towel", "hall_coats", "back_coats", "envelope_hers", "envelope_open", "envelope_bunched", "polaroid", "polaroid_waves"]
static var _once := {}

static func make(id: String) -> Node3D:
	if _once.has(id):
		return (_once[id] as PackedScene).instantiate() as Node3D
	var n: Node3D = load("res://scripts/vn/LoversThings.gd").new()
	n.set("kind", id)
	n.call("_build")
	if id in STILL:
		var plain := Node3D.new()
		for c: Node in n.get_children():
			n.remove_child(c)
			plain.add_child(c)
		n.free()
		var all := plain.find_children("*", "", true, false)
		for c: Node in all:
			c.owner = plain
		var kept := PackedScene.new()
		if kept.pack(plain) == OK:
			_once[id] = kept
		return plain
	return n


func _pic(name_: String) -> Texture2D:
	var im := Image.new()
	if not FileAccess.file_exists(PIC % name_) or im.load(PIC % name_) != OK:
		return null
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)


func _build() -> void:
	match kind:
		"pipe_wrench":                         # upright: its jaws to +y, its flat sides to ±z; 0 where a hand has it
			var iron := Color(0.27, 0.12, 0.085)
			var steel := Color(0.34, 0.33, 0.32)
			_soft(Vector3(0.026, 0.215, 0.013), Vector3(0, -0.022, 0), iron)
			_soft(Vector3(0.013, 0.170, 0.018), Vector3(0, -0.020, 0), iron.darkened(0.25))
			_rod(0.0055, 0.0055, 0.0145, Vector3(0, -0.113, 0), Color(0.05, 0.04, 0.04), Vector3(PI * 0.5, 0, 0))
			_soft(Vector3(0.042, 0.050, 0.020), Vector3(0.002, 0.100, 0), iron)
			_box(Vector3(0.014, 0.085, 0.012), Vector3(-0.010, 0.140, 0), steel)
			_soft(Vector3(0.048, 0.020, 0.018), Vector3(0.010, 0.181, 0), steel)
			_soft(Vector3(0.018, 0.026, 0.017), Vector3(0.029, 0.170, 0), steel)
			_soft(Vector3(0.036, 0.014, 0.018), Vector3(0.012, 0.126, 0), steel.lightened(0.08))
			for i in 5:
				_box(Vector3(0.003, 0.003, 0.0165), Vector3(0.002 + i * 0.0062, 0.1335, 0), steel.darkened(0.35), Vector3(0, 0, PI * 0.25))
				_box(Vector3(0.003, 0.003, 0.0165), Vector3(0.000 + i * 0.0062, 0.1705, 0), steel.darkened(0.35), Vector3(0, 0, PI * 0.25))
			_rod(0.0125, 0.0125, 0.014, Vector3(-0.010, 0.112, 0), steel.darkened(0.2), Vector3.ZERO, null, 0.4, 0.7)
			for i in 10:
				var a := TAU * i / 10.0
				_box(Vector3(0.0022, 0.014, 0.0022), Vector3(-0.010 + cos(a) * 0.0125, 0.112, sin(a) * 0.0125), steel.darkened(0.4))
		"old_tap":                             # the kitchen tap of 1973: 0 is the sink's back ledge under its spout, the spout comes out to +z, the drop leaves it at [0, .159, .185]
			_old_tap()
		"hall_coats":                          # what hangs by the front door: 0 is on the wall under the middle hook, they face -x
			for c: Array in [[-0.44, "olive", 0.80, 0.95, 1], [0.02, "plaid", 0.70, 0.90, 2], [0.45, "oat", 0.66, 0.84, 3]]:
				_garment(Vector3(-0.075, 0.0, c[0]), -PI * 0.5, c[1], c[2], c[3], c[4])
		"back_coats":                          # and by the garden door: these face +x
			for c: Array in [[-0.44, "rust", 0.72, 0.90, 4], [0.0, "moss", 0.78, 0.94, 5], [0.45, "denim", 0.62, 0.86, 6]]:
				_garment(Vector3(0.075, 0.0, c[0]), PI * 0.5, c[1], c[2], c[3], c[4])
		"door_light":                          # the morning through the screen door, a soft grid on the floor: 0 is the sill, it falls into the house (-z) and a little west
			var lit := ShaderMaterial.new()
			lit.shader = Shader.new()
			lit.shader.code = "shader_type spatial; render_mode unshaded, blend_add, depth_draw_never, shadows_disabled;\nvoid fragment() { vec2 q = UV; float e = smoothstep(0.0, 0.05, q.x) * smoothstep(1.0, 0.95, q.x) * smoothstep(0.0, 0.03, q.y) * smoothstep(1.0, 0.72, q.y); float far = 0.52 + 1.35 * q.y; float rail = smoothstep(0.018, 0.030 + 0.02 * q.y, abs(q.y - 0.36)); vec2 m = q * vec2(26.0, 58.0); vec2 f = abs(fract(m) - 0.5); vec2 w = fwidth(m); vec2 g = smoothstep(vec2(0.30) - w, vec2(0.42) + w, f); float mesh = mix(1.0, 1.0 - 0.55 * max(g.x, g.y), clamp(1.2 - 2.0 * max(w.x, w.y), 0.0, 1.0)); ALBEDO = vec3(1.0, 0.76, 0.44) * 0.30 * e * rail * mesh / far; }"
			var at := PackedVector3Array([Vector3(-0.37, 0, 0), Vector3(0.37, 0, 0), Vector3(-0.72, 0, -2.3), Vector3(0.12, 0, -2.3)])
			var uv := PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(0, 1), Vector2(1, 1)])
			var a := []
			a.resize(Mesh.ARRAY_MAX)
			a[Mesh.ARRAY_VERTEX] = at
			a[Mesh.ARRAY_TEX_UV] = uv
			a[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 1, 3, 2, 0, 2, 1, 1, 2, 3])
			var mesh := ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
			var n := MeshInstance3D.new()
			n.mesh = mesh
			n.material_override = lit
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(n)
		"drip", "drip_fast":                   # 0 is the lip of the tap; it gathers, hangs, lets go, and rings in the basin .34 below
			var b := SphereMesh.new()
			b.radius = 0.5
			b.height = 1.0
			b.radial_segments = 20
			b.rings = 12
			var drop := _add(b, _clear(Color(0.86, 0.90, 0.92, 0.62), 0.95, 6), Vector3.ZERO)
			_parts["drop"] = drop
			var ring := TorusMesh.new()
			ring.inner_radius = 0.92
			ring.outer_radius = 1.0
			ring.rings = 40
			ring.ring_segments = 6
			_parts["ring"] = _add(ring, _clear(Color(0.94, 0.96, 0.96, 0.5), 0.8, 6), Vector3(0, -0.34, 0))
			_drop(0.0)
		"weaver_mug", "weaver_mug_full", "weaver_mug_half", "weaver_mug_empties":        # standing on y = 0, its ear to +x, the words to ±z
			_ground(0.090, 0.090, 0.5)
			var glaze := _pic("v5_weaver_mug")
			var skin := _mat(Color.WHITE if glaze != null else Color(0.84, 0.80, 0.72), glaze, 0.28, 0.55)
			_surface(64, 12, func(u: float, v: float) -> Vector3:
				var a := u * TAU
				var r := 0.0420 + 0.0010 * (1.0 - v) - 0.0035 * pow(v, 6.0)
				return Vector3(-cos(a) * r, 0.1005 * (1.0 - v), sin(a) * r), skin)
			_lathe([[0.0430, 0.1005], [0.0418, 0.1025], [0.0398, 0.1005], [0.0385, 0.050], [0.0370, 0.006], [0.0, 0.006]], null, Color(0.80, 0.76, 0.68), true, 0.5)
			_tube([Vector3(0.0405, 0.083, 0), Vector3(0.060, 0.084, 0), Vector3(0.073, 0.068, 0), Vector3(0.073, 0.046, 0), Vector3(0.061, 0.028, 0), Vector3(0.0405, 0.024, 0)], 0.0062, 0.0055, Color(0.82, 0.78, 0.70), 0.5)
			if kind == "weaver_mug_empties":      # tipped over the basin: what was cold in it goes down the sink
				_parts["brim"] = Node3D.new()
				add_child(_parts["brim"])
			elif kind != "weaver_mug":
				var up := 0.090 if kind == "weaver_mug_full" else 0.055
				_rod(0.0388, 0.0388, 0.0012, Vector3(0, up, 0), Color(0.085, 0.040, 0.020), Vector3.ZERO, null, 0.08, 0.7)
				load("res://scripts/vn/StageProps.gd")._steam(self, Vector3(0, 0.165, 0), Vector2(0.085, 0.13), 0.40)
		"percolator", "percolator_pours":      # the steel pot from beside the stove, standing on y = 0: its handle to +x, its spout to -x
			_ground(0.13, 0.13, 0.6)
			var tin := Color(0.46, 0.43, 0.39)
			for m: MeshInstance3D in [_lathe([[0.0, 0.0], [0.060, 0.0], [0.063, 0.006], [0.060, 0.060], [0.054, 0.120], [0.047, 0.168], [0.049, 0.172]], null, tin, false, 0.9), _lathe([[0.050, 0.172], [0.049, 0.180], [0.034, 0.196], [0.015, 0.203], [0.0, 0.204]], null, tin, false, 0.9)]:
				(m.material_override as StandardMaterial3D).metallic = 0.55
				(m.material_override as StandardMaterial3D).roughness = 0.30
			_soft(Vector3(0.020, 0.022, 0.020), Vector3(0, 0.214, 0), Color(0.05, 0.04, 0.035))
			_tube([Vector3(-0.053, 0.060, 0), Vector3(-0.078, 0.082, 0), Vector3(-0.088, 0.120, 0), Vector3(-0.104, 0.158, 0)], 0.0125, 0.0070, tin, 0.9)
			_tube([Vector3(0.050, 0.160, 0), Vector3(0.080, 0.168, 0), Vector3(0.100, 0.150, 0), Vector3(0.102, 0.096, 0), Vector3(0.094, 0.052, 0)], 0.0095, 0.0080, Color(0.055, 0.045, 0.04), 0.35)
			if kind == "percolator_pours":         # into her mug by the stove, wherever the hand has the pot
				var lip := Node3D.new()
				lip.position = Vector3(-0.106, 0.162, 0)
				add_child(lip)
				_pour(lip, HER_MUG, 0.0040, 0.034)
		"casserole":                           # foil over it, pressed back down by somebody's fingers
			_ground(0.34, 0.25, 0.7)
			_lathe_box(0.160, 0.112, 0.072, Color(0.40, 0.235, 0.165))
			for s in [-1.0, 1.0]:
				_soft(Vector3(0.040, 0.016, 0.100), Vector3(s * 0.172, 0.056, 0), Color(0.38, 0.225, 0.16))
			_foil()
		"driftwood":                           # a hand long, smooth, with a knot; lies along x, 0 its middle
			_wood()
		"towel":
			_dishtowel()
		"envelope_bunched", "envelope_hers", "envelope_open":      # upright, its face to +z
			_envelope(kind)
		"polaroid", "polaroid_waves":
			_photograph("v5_polaroid" if kind == "polaroid" else "v5_polaroid_waves")
		"roberts_screen", "roberts_screen_opens", "roberts_screen_open", "roberts_screen_shuts":      # the porch door as he painted it: 0 its hinge at the floor, shut it reaches to +x; it opens onto the porch
			var leaf := Node3D.new()
			add_child(leaf)
			_parts["leaf"] = leaf
			var green := Color(0.215, 0.245, 0.185)
			for x: float in [0.047, 0.773]:
				_box(Vector3(0.094, 2.02, 0.030), Vector3(x, 1.02, 0), green, Vector3.ZERO, leaf)
			for y: Array in [[0.085, 0.15], [0.885, 0.11], [1.985, 0.09]]:
				_box(Vector3(0.632, float(y[1]), 0.030), Vector3(0.41, float(y[0]), 0), green, Vector3.ZERO, leaf)
			for s: float in [-1.0, 1.0]:
				_box(Vector3(0.892, 0.062, 0.020), Vector3(0.41, 0.495, s * 0.0035), green.darkened(0.06), Vector3(0, 0, s * 0.785), leaf)
			var net := _clear(Color(0.16, 0.155, 0.14, 0.34), 0.1, 5)
			net.roughness = 0.95
			for y: Array in [[0.16, 0.83], [0.94, 1.94]]:
				var q := QuadMesh.new()
				q.size = Vector2(0.632, float(y[1]) - float(y[0]))
				_add(q, net, Vector3(0.41, (float(y[0]) + float(y[1])) * 0.5, -0.004), Vector3.ZERO, leaf)
			for s: float in [-1.0, 1.0]:
				_tube([Vector3(0.775, 1.07, s * 0.014), Vector3(0.775, 1.065, s * 0.050), Vector3(0.775, 0.955, s * 0.050), Vector3(0.775, 0.950, s * 0.014)], 0.0065, 0.0065, Color(0.10, 0.09, 0.08), 0.5, leaf)
			for y: float in [0.25, 1.05, 1.80]:
				_rod(0.008, 0.008, 0.085, Vector3(-0.004, y, 0.014), Color(0.13, 0.12, 0.11), Vector3.ZERO, leaf)
			leaf.rotation.y = SCREEN_WIDE if kind in ["roberts_screen_open", "roberts_screen_shuts"] else 0.0
		"brown_bird":                          # nobody can say what kind
			_bird_small()
		"roberts_wagon", "roberts_wagon_opens", "roberts_wagon_open", "roberts_wagon_shuts":
			var how := kind
			kind = "wagon"
			_car("res://assets/3d/splats/wagon.car.bin")
			var door: Node3D = load("res://scripts/vn/LoversThings.gd").new()
			door.set("kind", "wagon")
			door.call("_car_door")
			door.position = HINGE
			add_child(door)
			_parts["door"] = door
			for m: ShaderMaterial in _coat + (door.get("_coat") as Array):
				m.set_shader_parameter("sun_light", Vector3(1.0, 0.86, 0.64))
				m.set_shader_parameter("haze", Vector4(0.95, 0.84, 0.62, 0.0012))
			_parts["how"] = how
			door.rotation.y = 1.08 if how in ["roberts_wagon_open", "roberts_wagon_shuts"] else 0.0

const SCREEN_WIDE := 1.30

func _car_door() -> void:
	_car("res://assets/3d/splats/wagon_door.car.bin")
	for n: Node in get_children():            # its shadows are the car's
		if n is MeshInstance3D and (n as MeshInstance3D).mesh is PlaneMesh:
			n.queue_free()
			_parts.erase("thrown")
		elif n is Node3D:
			(n as Node3D).position = -HINGE


func _clear(color: Color, gloss := 0.6, ahead := 5) -> StandardMaterial3D:
	var m := _mat(color, null, 0.08, gloss)
	m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.render_priority = ahead
	return m


## a dish with round corners, open above
func _lathe_box(w: float, d: float, tall: float, color: Color) -> void:
	_surface(40, 7, func(u: float, v: float) -> Vector3:
		var a := u * TAU
		var k := pow(pow(absf(cos(a)), 5.0) + pow(absf(sin(a)), 5.0), -0.2)
		var r := lerpf(0.86, 1.0, pow(v, 0.6))
		return Vector3(cos(a) * k * w * r, v * tall, sin(a) * k * d * r), _mat(color, null, 0.35, 0.6), true)


## any bent sheet: f(u, v) says where each spot of it is
func _surface(nu: int, nv: int, f: Callable, m: Material, round_ := false, at := Vector3.ZERO) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in nu:
		for k in nv:
			for q: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(0, 1)]:
				var u := float((i + q.x) % nu if round_ else i + q.x) / nu
				var v := float(k + q.y) / nv
				st.set_uv(Vector2(float(i + q.x) / nu, v))
				st.set_smooth_group(0)
				st.add_vertex(f.call(u, v))
	st.index()
	st.generate_normals()
	if m is StandardMaterial3D:
		(m as StandardMaterial3D).cull_mode = BaseMaterial3D.CULL_DISABLED
	return _add(st.commit(), m, at)


## the foil: down over the rim, and in rows the dents of the fingers that pressed it back
func _foil() -> void:
	var dents: Array[Vector3] = []
	for s: float in [-1.0, 1.0]:
		for i in 4:
			dents.append(Vector3(-0.118 + i * 0.023 + (0.145 if s > 0 else 0.0), s * (0.088 - 0.004 * absf(i - 1.5)), 0.0105))
		dents.append(Vector3(-0.145 if s < 0 else 0.132, s * 0.060, 0.013))
	var tall := 0.074
	var skin := func(u: float, v: float) -> Vector3:
		var x := (u * 2.0 - 1.0)
		var z := (v * 2.0 - 1.0)
		var m := maxf(absf(x), absf(z))
		var p := Vector2(x, z)
		if m > 0.0:
			p = p * m / pow(pow(absf(x), 6.0) + pow(absf(z), 6.0), 1.0 / 6.0)
		var q := Vector2(p.x * 0.178, p.y * 0.130)
		var over := maxf(absf(q.x) / 0.164, absf(q.y) / 0.116)
		var y := tall + 0.003 * sin(q.x * 90.0 + sin(q.y * 70.0) * 2.0) * sin(q.y * 84.0 + q.x * 31.0) + 0.0022 * sin(q.x * 31.0) * cos(q.y * 43.0) - 0.008 * (1.0 - smoothstep(0.0, 1.0, over))
		for d in dents:
			var g := Vector2(q.x - d.x, (q.y - d.y) * 0.72).length() / 0.0105
			y -= d.z * exp(-g * g) - 0.0022 * exp(-(g - 1.7) * (g - 1.7) * 3.0)
		if over > 1.0:
			var t := clampf((over - 1.0) / 0.12, 0.0, 1.0)
			y -= t * 0.026 + 0.003 * sin((q.x - q.y) * 260.0) * t
			q = q * (1.0 - 0.055 * t)
		return Vector3(q.x, y, q.y)
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = FOIL
	m.render_priority = 3
	_surface(150, 110, skin, m)


## cloth in the hand: its threads, its checks, and a little wear
## old bronze: brown where hands never go, bright on the edges, a little green in the joints
func _bronze(much := 1.0) -> StandardMaterial3D:
	var rough := FastNoiseLite.new()
	rough.seed = 73
	rough.frequency = 0.021
	rough.fractal_octaves = 4
	var spots := FastNoiseLite.new()
	spots.seed = 11
	spots.frequency = 0.045
	var im := Image.create(192, 192, true, Image.FORMAT_RGB8)
	for y in 192:
		for x in 192:
			var a := rough.get_noise_2d(x, y) * 0.5 + 0.5
			var g := smoothstep(0.30, 0.52, spots.get_noise_2d(x * 0.7, y * 0.7))
			var c := Color(0.145, 0.088, 0.055).lerp(Color(0.34, 0.205, 0.11), smoothstep(0.36, 0.80, a))
			im.set_pixel(x, y, c.lerp(Color(0.27, 0.33, 0.25), g * 0.40))
	im.generate_mipmaps()
	var m := _mat(Color(much, much, much), ImageTexture.create_from_image(im), 0.40, 0.55)
	m.metallic = 0.25
	m.uv1_triplanar = true
	m.uv1_scale = Vector3.ONE * 9.0
	return m


## coffee, from a lip to a spot in the room (Pour.gd)
func _pour(from: Node3D, to: Vector3, thick: float, rim: float) -> Node3D:
	var p := preload("res://scripts/vn/Pour.gd").new()
	p.mouth = from
	p.into = to
	p.rim = rim
	p.thick = thick
	p.tone = Color(0.20, 0.095, 0.045)
	p.body = 0.86
	p.soaks = false
	add_child(p)
	return p


## it goes over whichever side of the brim is lowest, once the mug is tipped enough for half a cup to reach it, and it is soon all out
func _empty(delta: float) -> void:
	var down := global_basis.orthonormalized().inverse() * Vector3.DOWN
	var side := Vector3(down.x, 0, down.z).normalized()
	var brim: Node3D = _parts["brim"]
	if OS.has_environment("POUR_SAY"):
		print("[mug] ", down.y)
	brim.position = side * 0.0415 + Vector3(0, 0.1020, 0)
	if not _parts.has("pour"):
		if down.y > -0.64:
			_parts["pour"] = _pour(brim, Vector3.ZERO, 0.0056, 0.05)
			_t = 0.0
		else:
			return
	_t += delta
	var out := global_basis.orthonormalized() * side
	var land := brim.global_position + Vector3(out.x, 0, out.z) * 0.07
	_parts["pour"].set("into", Vector3(land.x, SINK_FLOOR, land.z))
	if _t > 1.25:
		_parts["pour"].call("stop")


func _old_tap() -> void:
	_ground(0.30, 0.09, 0.45)
	var old := _bronze(1.25)
	var bright := _mat(Color(0.56, 0.36, 0.19), old.albedo_texture, 0.30, 0.7)      # where the wrench has been
	bright.uv1_triplanar = true
	bright.uv1_scale = Vector3.ONE * 5.0
	bright.albedo_color = Color(2.3, 2.0, 1.7)
	var tape := _mat(Color(0.86, 0.83, 0.76), null, 0.7, 0.2)
	var turned := func(rings: Array, at: Vector3, m: Material, sides := 48) -> void:
		var one := _lathe(rings, null, Color.WHITE, false, 0.5, sides)
		one.material_override = m
		one.position = at
	for side: float in [-1.0, 1.0]:
		var at := Vector3(0.10 * side, 0.0, 0.0)
		turned.call([[0.0305, 0.0], [0.0315, 0.0025], [0.0305, 0.0055], [0.0250, 0.0095], [0.0205, 0.0125], [0.0185, 0.0170], [0.0150, 0.0230], [0.0135, 0.0420], [0.0138, 0.0680], [0.0165, 0.0740], [0.0172, 0.0790], [0.0190, 0.0850], [0.0200, 0.0960], [0.0192, 0.1080], [0.0165, 0.1140], [0.0158, 0.1165]], at, old)
		turned.call([[0.0, 0.1160], [0.0185, 0.1160], [0.0195, 0.1175], [0.0195, 0.1270], [0.0183, 0.1290], [0.0, 0.1290]], at, bright if side < 0.0 else old, 6)
		turned.call([[0.0125, 0.1290], [0.0120, 0.1330], [0.0085, 0.1370], [0.0072, 0.1400], [0.0072, 0.1500], [0.0098, 0.1530], [0.0112, 0.1580], [0.0108, 0.1660], [0.0092, 0.1700], [0.0070, 0.1715], [0.0, 0.1720]], at, old)
		if side < 0.0:                         # plumber's tape, coming out from under the nut
			turned.call([[0.0172, 0.1120], [0.0181, 0.1130], [0.0183, 0.1152], [0.0178, 0.1168]], at, tape)
			_surface(10, 2, func(u: float, v: float) -> Vector3:
				var a := 0.5 + u * 0.9
				return Vector3(sin(a) * (0.0186 + 0.004 * u * u), 0.1160 - 0.006 * v - 0.007 * u * u, cos(a) * (0.0186 + 0.004 * u * u)), tape, false, at)
		var lean := 0.35 if side < 0.0 else -0.22       # no two taps stop at the same place
		for k in 4:
			var a := lean + TAU * k / 4.0
			var d := Vector3(cos(a), 0, sin(a))
			var arm := _surface(20, 18, func(u: float, v: float) -> Vector3:
				var r := 0.0042 + 0.0010 * u + 0.0026 * exp(-pow((u - 0.90) / 0.075, 2.0))
				r *= sqrt(maxf(1.0 - pow(maxf(u - 0.93, 0.0) / 0.07, 2.0), 0.0))
				var up := Vector3.UP
				return d * (0.008 + 0.030 * u) + (up * cos(v * TAU) + d.cross(up) * sin(v * TAU)) * r, old, false, at + Vector3(0, 0.1620, 0))
			(arm.material_override as StandardMaterial3D).cull_mode = BaseMaterial3D.CULL_DISABLED
		turned.call([[0.0064, 0.1712], [0.0064, 0.1735], [0.0054, 0.1748], [0.0, 0.1752]], at, _mat(Color(0.83, 0.77, 0.66), null, 0.25, 0.6))
	# the bridge, with a ring at each end and the body in the middle
	_surface(60, 24, func(u: float, v: float) -> Vector3:
		var x := lerpf(-0.088, 0.088, u)
		var q := absf(x)
		var r := 0.0098 + 0.0030 * smoothstep(0.070, 0.074, q) + 0.0022 * smoothstep(0.030, 0.026, q)
		return Vector3(x, 0.0960 + cos(v * TAU) * r, sin(v * TAU) * r), old)
	turned.call([[0.0, 0.0720], [0.0070, 0.0725], [0.0100, 0.0760], [0.0135, 0.0800], [0.0195, 0.0850], [0.0212, 0.0960], [0.0198, 0.1080], [0.0165, 0.1140], [0.0150, 0.1180]], Vector3.ZERO, old)
	turned.call([[0.0150, 0.1175], [0.0162, 0.1185], [0.0163, 0.1206], [0.0158, 0.1215]], Vector3.ZERO, tape)
	turned.call([[0.0, 0.1210], [0.0172, 0.1210], [0.0182, 0.1225], [0.0182, 0.1325], [0.0170, 0.1345], [0.0, 0.1345]], Vector3.ZERO, bright, 6)
	turned.call([[0.0138, 0.1345], [0.0132, 0.1385], [0.0112, 0.1410]], Vector3.ZERO, old)
	# the spout: up, over and down to the lip
	var high := 0.290
	var lip := Vector3(0, 0.1590, 0.185)
	var big := 0.0925
	_surface(110, 28, func(u: float, v: float) -> Vector3:
		var up := high - 0.138
		var over := PI * big
		var down := high - lip.y
		var s := u * (up + over + down)
		var c: Vector3
		var t: Vector3
		if s < up:
			c = Vector3(0, 0.138 + s, 0)
			t = Vector3.UP
		elif s < up + over:
			var a := (s - up) / big
			c = Vector3(0, high + sin(a) * big, big - cos(a) * big)
			t = Vector3(0, cos(a), sin(a))
		else:
			c = Vector3(0, high - (s - up - over), 2.0 * big)
			t = Vector3.DOWN
		var left := up + over + down - s
		var r := 0.0106 + 0.0016 * smoothstep(0.040, 0.037, left) + 0.0016 * smoothstep(0.009, 0.006, left) - 0.0020 * smoothstep(0.002, 0.0, left) + 0.0016 * exp(-pow((s - 0.02) / 0.004, 2.0))
		return c + (Vector3.RIGHT * cos(v * TAU) + Vector3.RIGHT.cross(t) * sin(v * TAU)) * r, old)
	turned.call([[0.0, 0.0030], [0.0085, 0.0028], [0.0112, 0.0004], [0.0118, 0.0030]], lip, _mat(Color(0.66, 0.68, 0.60), null, 0.9, 0.1))      # fifty years of hard water round the lip


static var _bolts := {}
func _bolt(name_: String) -> StandardMaterial3D:
	if not _bolts.has(name_):
		var base: Color = {"olive": Color(0.235, 0.225, 0.135), "plaid": Color(0.36, 0.13, 0.095), "oat": Color(0.60, 0.50, 0.37), "rust": Color(0.43, 0.20, 0.15), "moss": Color(0.22, 0.225, 0.14), "denim": Color(0.165, 0.20, 0.27), "towel": Color(0.62, 0.56, 0.45)}[name_]
		var im := Image.create(256, 256, true, Image.FORMAT_RGB8)
		var no := FastNoiseLite.new()
		no.seed = name_.hash() % 1000
		no.frequency = 0.02
		for y in 256:
			for x in 256:
				var c := base
				if name_ == "plaid":
					var fx := fposmod(x / 64.0, 1.0)
					var fy := fposmod(y / 64.0, 1.0)
					var dx := 1.0 if fx < 0.42 else 0.0
					var dy := 1.0 if fy < 0.42 else 0.0
					c = base.lerp(Color(0.055, 0.05, 0.055), 0.42 * dx + 0.42 * dy)
					if absf(fx - 0.72) < 0.022 or absf(fy - 0.72) < 0.022:
						c = c.lerp(Color(0.72, 0.62, 0.42), 0.55)
				if name_ == "towel" and ((y > 196 and y < 212) or (y > 220 and y < 226) or (y > 30 and y < 36)):
					c = Color(0.42, 0.14, 0.11)
				var weave := (0.5 + 0.5 * sin(x * PI * 0.5 + (y % 2) * PI)) * 0.07 if name_ != "denim" else 0.10 * absf(sin((x + y) * PI * 0.25))
				c = c * (0.92 + weave + 0.14 * no.get_noise_2d(x, y))
				im.set_pixel(x, y, c)
		im.generate_mipmaps()
		_bolts[name_] = ImageTexture.create_from_image(im)
	var m := _mat(Color.WHITE, _bolts[name_], 0.95, 0.08)
	return m


## the dishtowel in a fist: gathered where it is held (0), its two ends fallen apart under it
func _dishtowel() -> void:
	var m := _bolt("towel")
	for e: Array in [[0.0, 0.235, 0.10, 0.3], [1.9, 0.175, -0.16, 2.1]]:
		var turn: float = e[0]
		var tall: float = e[1]
		var lean: float = e[2]
		var ph: float = e[3]
		_surface(54, 16, func(u: float, v: float) -> Vector3:
			var a := (u - 0.5) * 2.0
			var open := smoothstep(0.0, 1.0, v)
			var wide := lerpf(0.020, 0.082, open) * (1.0 + 0.10 * sin(v * 5.0 + ph))
			var fold := sin(a * 11.0 + ph + v * 0.9) * lerpf(0.016, 0.020, open) + sin(a * 5.0 - ph) * 0.010 * open
			var p := Vector3(a * wide, 0.022 * (1.0 - v) - tall * v * (1.0 - 0.10 * absf(sin(a * 2.3 + ph))), fold + 0.012 * sin(v * 4.0 + ph))
			p.x += lean * v * v * 0.35
			return p.rotated(Vector3.UP, turn), m)
	_soft(Vector3(0.058, 0.050, 0.050), Vector3(0, 0.012, 0), Color(0.58, 0.52, 0.42))


## a coat on a hook: it hangs from its collar, its shoulders fallen, its cloth in long folds, its sleeves beside it
func _garment(at: Vector3, yaw: float, cloth: String, tall: float, wide: float, seed_: int) -> void:
	var root := Node3D.new()
	root.position = at
	root.rotation.y = yaw
	add_child(root)
	var put := func(mi: MeshInstance3D, size: float) -> void:
		mi.get_parent().remove_child(mi)
		root.add_child(mi)
		(mi.material_override as StandardMaterial3D).uv1_scale = Vector3(size, size * 1.4, 1)
	var ph := seed_ * 1.7
	var half := func(v: float) -> float: return (0.050 + 0.150 * pow(smoothstep(0.0, 0.34, v), 0.75) + 0.028 * v) * wide
	var body := func(u: float, v: float) -> Vector3:
		var a := u * TAU
		var w: float = half.call(v)
		var d := lerpf(0.030, 0.062, smoothstep(0.0, 0.35, v))
		var loose := smoothstep(0.12, 1.0, v)
		var f := 0.020 * sin(a * 6.0 + ph + 1.3 * sin(a * 2.0 + ph)) + 0.010 * sin(a * 11.0 - ph * 2.0 + v * 2.5) + 0.005 * sin(a * 19.0 + v * 6.0)
		var x := cos(a) * (w + f * loose * 0.5)
		var z := sin(a) * d + f * loose * (0.9 if sin(a) > 0 else 0.3)
		if sin(a) > 0.0:                       # where it is done up
			z += 0.010 * exp(-pow((x - 0.012) / 0.016, 2.0)) - 0.014 * exp(-pow((x + 0.010) / 0.006, 2.0))
		z += 0.012 * sin(v * 9.0 + x * 20.0 + ph) * (1.0 - v) * smoothstep(0.05, 0.3, v)
		return Vector3(x + 0.012 * sin(v * 3.0 + ph), -v * tall - 0.010 * sin(a * 3.0 + ph) * v + 0.035, maxf(z, -0.050))
	put.call(_surface(120, 44, body, _bolt(cloth), true), 5.0)
	for s: float in [-1.0, 1.0]:
		var long := tall * (0.80 + 0.03 * sin(ph + s))
		var sleeve := func(u: float, v: float) -> Vector3:
			var a := u * TAU
			var r := lerpf(0.060, 0.042, v) * wide * (1.0 + 0.10 * sin(v * 30.0 + a * 2.0 + ph) * smoothstep(0.1, 0.5, v) * 0.7 + 0.07 * sin(a * 4.0 + ph + v * 5.0))
			var c := Vector3(s * ((half.call(0.30) as float) * 0.86 + 0.055 * smoothstep(0.0, 0.6, v) + 0.006 * sin(v * 5.0 + ph)), -0.16 * tall - v * long * 0.94, 0.018 + 0.028 * v)
			return c + Vector3(cos(a) * r * 0.72, sin(a) * r * 0.20 * (1.0 - v), sin(a) * r)
		put.call(_surface(28, 40, sleeve, _bolt(cloth), true), 2.2)
		var cuff := func(u: float, v: float) -> Vector3:
			var a := u * TAU
			var r := 0.0455 * wide * (1.0 + 0.05 * sin(a * 4.0 + ph))
			return Vector3(s * ((half.call(0.30) as float) * 0.86 + 0.055 + 0.006 * sin(5.0 + ph)), -0.16 * tall - long * 0.94 * (0.94 + 0.065 * v), 0.046) + Vector3(cos(a) * r * 0.76, 0, sin(a) * r)
		put.call(_surface(28, 3, cuff, _bolt(cloth), true), 2.2)
	var collar := func(u: float, v: float) -> Vector3:
		var a := u * TAU
		var out := 0.046 + 0.030 * v
		return Vector3(cos(a) * out * 1.25 * wide, 0.048 - 0.052 * v * (1.0 - 0.35 * sin(a)) + 0.012 * (1.0 - absf(sin(a))), sin(a) * out * 0.72 + 0.006)
	put.call(_surface(48, 6, collar, _bolt(cloth), true), 3.0)
	if cloth in ["olive", "moss"]:              # its hood, fallen back and flat
		put.call(_surface(40, 16, func(u: float, v: float) -> Vector3:
			var a := u * TAU
			var r := sin(v * PI * 0.5)
			return Vector3(cos(a) * 0.105 * r, -0.050 - 0.085 * sin(a) * r, 0.052 + 0.030 * cos(v * PI * 0.5) + 0.006 * sin(a * 5.0) * r), _bolt(cloth), true), 2.0)
	for i in 5:
		var v := 0.18 + i * 0.155
		var b := _rod(0.0062, 0.0062, 0.004, Vector3(0.014 + 0.012 * sin(v * 3.0 + ph), -v * tall + 0.035, (body.call(0.25, v) as Vector3).z + 0.010), Color(0.16, 0.11, 0.08) if cloth != "denim" else Color(0.55, 0.36, 0.2), Vector3(PI * 0.5, 0, 0))
		b.get_parent().remove_child(b)
		root.add_child(b)
	for s: float in [-1.0, 1.0]:                # its pockets
		put.call(_surface(10, 4, func(u: float, v: float) -> Vector3:
			var x := s * 0.105 * wide + (u - 0.5) * 0.105
			var q: Vector3 = body.call(0.25 - asin(clampf(x / ((half.call(0.66) as float) + 0.02), -1.0, 1.0)) / TAU, 0.66 + v * 0.055)
			return Vector3(x, q.y, q.z + 0.007), _bolt(cloth)), 1.2)


func _wood() -> void:
	var tone := Color(0.50, 0.435, 0.355)
	_surface(40, 46, func(u: float, v: float) -> Vector3:
		var a := u * TAU
		var x := (v - 0.5) * 0.215
		var r := 0.0185 * pow(maxf(sin(PI * clampf(v, 0.0, 1.0)), 0.0), 0.42) * (1.0 + 0.24 * sin(v * 9.0 + 1.0) + 0.55 * exp(-pow((v - 0.66) / 0.085, 2.0)) * maxf(0.0, cos(a - 0.9)))
		r *= 1.0 + 0.05 * sin(a * 3.0 + v * 7.0) + 0.018 * sin(a * 11.0 + v * 2.0)
		return Vector3(x, 0.020 * sin(v * 3.6 - 0.7) + cos(a) * r * 0.86, sin(a) * r + 0.010 * sin(v * 5.0)), _mat(tone, null, 0.75, 0.25), true)
	for i in 5:                                 # the grain it wore down to
		var a := 0.5 + i * 0.5
		var way := []
		for k in 6:
			var v := 0.16 + k * 0.135
			var r := 0.0185 * pow(sin(PI * v), 0.42) * (1.0 + 0.24 * sin(v * 9.0 + 1.0) + 0.55 * exp(-pow((v - 0.66) / 0.085, 2.0)) * maxf(0.0, cos(a - 0.9))) * (1.0 + 0.05 * sin(a * 3.0 + v * 7.0))
			way.append(Vector3((v - 0.5) * 0.215, 0.020 * sin(v * 3.6 - 0.7) + cos(a) * r * 0.86, sin(a) * r + 0.010 * sin(v * 5.0)))
		_tube(way, 0.0009, 0.0006, tone.darkened(0.38), 0.1)


## crumpled paper: the envelope he brought, held too tightly for too long
func _envelope(how: String) -> void:
	var bunched := how == "envelope_bunched"
	var w := 0.150
	var h := 0.108
	var paper := Color(0.80, 0.745, 0.63)
	var fold := func(x: float, y: float) -> float:
		var c := 0.0016 * sin(x * 170.0 + sin(y * 120.0) * 1.7) * sin(y * 150.0 + x * 60.0) + 0.0022 * absf(sin(x * 47.0 + y * 61.0)) + 0.0017 * absf(sin(x * 71.0 - y * 39.0 + 1.0))
		return c * (1.0 if not bunched else 1.5)
	var bow := func(x: float, y: float) -> Vector3:
		if not bunched:
			return Vector3(x, y, fold.call(x, y))
		var s := x / (w * 0.5)                  # bunched in the middle by two fists
		var p := exp(-pow(y / 0.040, 2.0)) * 0.30
		return Vector3(x * (0.86 - p * (1.0 - absf(s)) * 0.4), y * (0.90 - 0.10 * absf(s)), fold.call(x, y) * 2.0 + 0.010 * s * s + 0.005 * sin(x * 88.0) * p * 3.0)
	_surface(46, 34, func(u: float, v: float) -> Vector3: return bow.call((u - 0.5) * w, (v - 0.5) * h) + Vector3(0, 0, 0.0016), _mat(paper, null, 0.92, 0.1))
	_surface(46, 34, func(u: float, v: float) -> Vector3: return bow.call((u - 0.5) * w, (v - 0.5) * h) - Vector3(0, 0, 0.0016), _mat(paper.darkened(0.06), null, 0.92, 0.1))
	var name_ := _words("Philip Roberts", Vector3(0, 0.014, 0.0062 if not bunched else 0.0115), 0.019, Color(0.20, 0.19, 0.22), SCRIPT_, 0.0, null, true)
	name_.rotation = Vector3.ZERO
	name_.visible = not bunched
	var open := how == "envelope_open"          # its flap: glued down behind, or torn up
	_surface(14, 10, func(u: float, v: float) -> Vector3:
		var x := (u - 0.5) * w * (1.0 - v * 0.92)
		var y := v * h * 0.60
		if open:
			return Vector3(x, h * 0.5 + y * 0.93, -0.0016 - y * 0.35 + 0.0012 * sin(x * 150.0 + v * 9.0))
		return Vector3(x, h * 0.5 - y, -0.0034 + (fold.call(x, h * 0.5 - y) as float) * (0.9 if not bunched else 2.0)), _mat(paper.darkened(0.03 if open else 0.12), null, 0.92, 0.1))


## the photograph, a little bowed: its picture to +z, two words in pencil behind
func _photograph(front: String) -> void:
	var w := 0.1080
	var h := 0.0864
	var bend := func(u: float, v: float, z: float) -> Vector3: return Vector3((u - 0.5) * w, (0.5 - v) * h, z + 0.0032 * pow(absf(u - 0.5) * 2.0, 2.0) + 0.0012 * pow((v - 0.5) * 2.0, 2.0))
	var f := _mat(Color.WHITE, _pic(front), 0.34, 0.45)
	var b := _mat(Color.WHITE, _pic("v5_polaroid_back"), 0.85, 0.15)
	if f.albedo_texture == null:
		f.albedo_color = Color(0.86, 0.83, 0.77)
	var one := _surface(20, 8, func(u: float, v: float) -> Vector3: return bend.call(u, v, 0.0006), f)
	var two := _surface(20, 8, func(u: float, v: float) -> Vector3: return bend.call(1.0 - u, v, -0.0006), b)
	for m: MeshInstance3D in [one, two]:
		(m.material_override as StandardMaterial3D).cull_mode = BaseMaterial3D.CULL_BACK
	_parts["sides"] = [one, two]
	for s: float in [-1.0, 1.0]:
		_box(Vector3(w, 0.0010, 0.0012), Vector3(0, s * h * 0.5, 0.0016), Color(0.80, 0.78, 0.73))


## feathers: u once round (0.5 is the belly), v from the tail to the beak. what: "body", "head" or "wing"
func _feathers(what: String) -> StandardMaterial3D:
	var n := FastNoiseLite.new()
	n.seed = 6
	n.frequency = 0.05
	var im := Image.create(160, 160, true, Image.FORMAT_RGB8)
	for y in 160:
		for x in 160:
			var u := x / 159.0
			var v := y / 159.0
			var t := absf(u - 0.5) * 2.0
			var streak := n.get_noise_2d(u * 620.0, v * 110.0)
			var back := Color(0.255, 0.170, 0.105).lerp(Color(0.130, 0.085, 0.055), smoothstep(-0.05, 0.32, streak))
			var pale := Color(0.62, 0.52, 0.40).lerp(Color(0.36, 0.26, 0.18), smoothstep(0.10, 0.36, streak) * 0.8)
			var c := pale.lerp(back, smoothstep(0.40, 0.62, t + 0.12 * n.get_noise_2d(u * 90.0, v * 90.0)))
			if what == "head":
				c = Color(0.64, 0.55, 0.43).lerp(back.lerp(Color(0.25, 0.15, 0.09), 0.5), smoothstep(0.44, 0.54, t))
				c = c.lerp(Color(0.60, 0.50, 0.38), smoothstep(0.62, 0.66, t) * smoothstep(0.78, 0.73, t) * smoothstep(0.25, 0.45, v) * smoothstep(0.95, 0.85, v))      # the pale brow
				c = c.lerp(Color(0.10, 0.065, 0.045), smoothstep(0.53, 0.56, t) * smoothstep(0.62, 0.59, t) * smoothstep(0.10, 0.35, v) * smoothstep(0.93, 0.80, v))        # and the dark line through the eye
			elif what == "wing":
				var row := fposmod(v * 7.0 + 0.9 * absf(u - 0.5), 1.0)
				c = Color(0.215, 0.140, 0.088).lerp(Color(0.095, 0.062, 0.042), smoothstep(0.15, 0.75, row)).lerp(Color(0.50, 0.38, 0.26), smoothstep(0.90, 0.97, row) * 0.8)
			im.set_pixel(x, y, c)
	im.generate_mipmaps()
	return _mat(Color.WHITE, ImageTexture.create_from_image(im), 0.9, 0.15)


## a small brown bird nobody can name: 0 is under its feet, it looks to +z
func _bird_small() -> void:
	var body := Node3D.new()
	add_child(body)
	_parts["bird"] = body
	var into := func(mi: MeshInstance3D, to: Node3D) -> void:
		remove_child(mi)
		to.add_child(mi)
	var spine: Array[Vector3] = [Vector3(0, 0.043, -0.046), Vector3(0, 0.047, -0.026), Vector3(0, 0.054, -0.004), Vector3(0, 0.064, 0.014), Vector3(0, 0.080, 0.024), Vector3(0, 0.090, 0.027)]
	var wide := [0.0020, 0.0170, 0.0262, 0.0252, 0.0178, 0.0135]
	var along := func(v: float) -> Array:
		var x := v * 5.0
		var i := mini(int(x), 4)
		var f := x - i
		var p0: Vector3 = spine[maxi(i - 1, 0)]
		var p3: Vector3 = spine[mini(i + 2, 5)]
		return [spine[i].cubic_interpolate(spine[i + 1], p0, p3, f), cubic_interpolate(wide[i], wide[i + 1], wide[maxi(i - 1, 0)], wide[mini(i + 2, 5)], f)]
	into.call(_surface(36, 30, func(u: float, v: float) -> Vector3:
		var q: Array = along.call(v)
		var d := ((along.call(minf(v + 0.02, 1.0))[0] as Vector3) - (along.call(maxf(v - 0.02, 0.0))[0] as Vector3)).normalized()
		var a := u * TAU
		return (q[0] as Vector3) + (d.cross(Vector3.RIGHT) * cos(a) + Vector3.RIGHT * sin(a) * 0.94) * absf(float(q[1])), _feathers("body")), body)
	var head := Node3D.new()
	head.position = Vector3(0, 0.094, 0.030)
	body.add_child(head)
	_parts["head"] = head
	into.call(_surface(36, 24, func(u: float, v: float) -> Vector3:
		var a := u * TAU
		var r := sin(clampf(v, 0.0, 1.0) * PI)
		return Vector3(sin(a) * r * 0.0150, cos(a) * r * 0.0150 - 0.001 + 0.0015 * sin(v * PI), -cos(v * PI) * 0.0180 + 0.002 * r), _feathers("head")), head)
	_rod(0.0044, 0.0005, 0.0125, Vector3(0, -0.0004, 0.0225), Color(0.17, 0.13, 0.10), Vector3(PI * 0.5 + 0.10, 0, 0), head, 0.4, 0.4)
	_rod(0.0036, 0.0005, 0.0105, Vector3(0, -0.0022, 0.0210), Color(0.40, 0.30, 0.20), Vector3(PI * 0.5 + 0.02, 0, 0), head, 0.4, 0.4)
	for side: float in [-1.0, 1.0]:
		var eye := SphereMesh.new()
		eye.radius = 0.0025
		eye.height = 0.0050
		_add(eye, _mat(Color(0.012, 0.010, 0.010), null, 0.05, 0.9), Vector3(side * 0.0124, 0.0026, 0.0088), Vector3.ZERO, head)
		into.call(_surface(14, 22, func(u: float, v: float) -> Vector3:
			var bow := sin(u * PI)
			var low := 0.031 * (1.0 - 0.62 * pow(v, 1.4)) * smoothstep(-0.10, 0.22, v)
			return Vector3(side * (0.0225 + 0.0055 * bow) * (1.0 - 0.52 * v * v), 0.0745 - 0.0285 * v - u * low, 0.016 - 0.074 * v - 0.004 * bow), _feathers("wing")), body)
		_rod(0.0011, 0.0013, 0.026, Vector3(side * 0.0095, 0.0155, 0.002), Color(0.36, 0.24, 0.18), Vector3(0.12, 0, side * -0.05), body)
		for toe: float in [-0.5, 0.0, 0.5, PI]:
			_rod(0.0009, 0.0011, 0.013, Vector3(side * 0.0095 + sin(toe) * 0.0065, 0.0015, 0.0035 + cos(toe) * 0.0065), Color(0.36, 0.24, 0.18), Vector3(PI * 0.5, toe, 0), body)
	for k in 3:
		_soft(Vector3(0.0085, 0.0016, 0.046), Vector3((k - 1) * 0.0042, 0.0365 - absf(k - 1.0) * 0.001, -0.066), Color(0.165, 0.108, 0.070), Vector3(-0.22, (k - 1) * -0.09, 0), body)


func _drop(t: float) -> void:
	var every := DROP_S if kind == "drip" else 1.1
	var s := fposmod(t, every)
	var hang := every - 0.264                   # .34 metres of falling take .264 seconds
	var drop: MeshInstance3D = _parts["drop"]
	var ring: MeshInstance3D = _parts["ring"]
	if s < hang:
		var g := pow(s / hang, 0.55)
		var stretch := 1.0 + 0.7 * smoothstep(0.75, 1.0, s / hang)
		drop.scale = Vector3(0.0062 * g, 0.0070 * g * stretch, 0.0062 * g)
		drop.position = Vector3(0, -0.0030 * g * stretch, 0)
	else:
		var f := s - hang
		drop.scale = Vector3(0.0058, 0.0082, 0.0058)
		drop.position = Vector3(0, -0.006 - 4.9 * f * f, 0)
	var since := s / 0.55
	ring.visible = since < 1.0 and t > every
	ring.scale = Vector3.ONE * lerpf(0.004, 0.034, clampf(since, 0.0, 1.0)) * Vector3(1, 0.10, 1)
	(ring.material_override as StandardMaterial3D).albedo_color.a = 0.5 * (1.0 - clampf(since, 0.0, 1.0))


func _process(delta: float) -> void:
	super(delta)
	if _parts.has("drop"):
		_t += delta
		_drop(_t)
	elif _parts.has("brim"):
		_empty(delta)
	elif _parts.has("bird"):                    # it says something, turns its head, says it again
		_t += delta
		var b := fposmod(_t, 3.1)
		var sings := 1.0 if b < 1.1 else 0.0
		(_parts["head"] as Node3D).rotation = Vector3(-0.35 * sings * absf(sin(_t * 17.0)), 0.9 * sin(floorf(_t / 1.55) * 2.4), 0)
		(_parts["bird"] as Node3D).position.y = 0.004 * absf(sin(_t * 9.0)) * (1.0 if fposmod(_t, 4.3) < 0.35 else 0.0)
	elif _parts.has("leaf") and (kind.ends_with("opens") or kind.ends_with("shuts")):
		_t += delta
		var u := smoothstep(0.0, 1.0, clampf(_t / (1.0 if kind.ends_with("opens") else 1.5), 0.0, 1.0))
		(_parts["leaf"] as Node3D).rotation.y = SCREEN_WIDE * (u if kind.ends_with("opens") else 1.0 - u)
	elif _parts.has("door") and String(_parts["how"]) in ["roberts_wagon_opens", "roberts_wagon_shuts"]:
		_t += delta
		var u := smoothstep(0.0, 1.0, clampf(_t / DOOR_S, 0.0, 1.0))
		(_parts["door"] as Node3D).rotation.y = 1.08 * (u if String(_parts["how"]).ends_with("opens") else 1.0 - u * u)
