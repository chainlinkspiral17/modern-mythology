extends "res://scripts/vn/BungalowThings.gd"

const RealPlace := preload("res://scripts/vn/RealPlace.gd")
## Ch1Things — what people handle in Planned Community's first chapter, and the cars that come and go (draft 1, 2027-01-01): the tallboy and the five,
## the manila envelope, the driver's index cards, the cash drawer, Rick's telephone and his sign, Graciela's telephone and her conchas.
## StageProps.make() asks here for every name it doesn't know itself. The cars are NAME.car.bin (tools/splat/things/cars.py), on the Drive.

const LIST := ["tallboy", "five", "change", "envelope", "envelope_folded", "index_cards", "index_card", "index_fan", "rubber_band", "glove_shut", "cash_drawer", "ones", "twenties", "coins", "count_slip", "handset", "handset_cord", "open_sign", "comic", "service_door",
	"cordless", "conchas", "concha", "plate_small", "sam_text_typed", "sam_text_none", "sam_text_bored", "sam_text_sent", "sam_text_asleep", "sam_home", "sam_home_typed", "sam_heart", "sam_heart_back", "maya_buzz", "mural", "sam_door", "sam_hall", "boot_a", "boot_b", "thinkpad", "thinkpad_shuts", "thinkpad_shut", "chat_1", "chat_2", "chat_3", "chat_4", "mailbox_mark", "vape", "skip_phone", "vape_cloud", "elbow_mat", "cooler_door", "shop_bell", "apron_hook", "black_cat"]
const CARS := ["pickup", "pickup_pane", "van", "sedan", "corolla", "limo", "limo_dusk"]
const OTHER_LIGHT := {"wagon": ["v5_roberts_street", Vector3(0.66, 0.46, 0.60), 1.05], "limo": ["v5_st_jude", Vector3(0.62, 0.40, 0.68), 0.80], "limo_dusk": ["v5_armory_park", Vector3(0.74, 0.36, 0.58), 0.60]}      # cars of another place: whose sky they show, where its sun stands, how bright its light is
const MONO := "res://resources/fonts/SpaceMono-Regular.ttf"
const SERIF := "res://resources/fonts/Literata-Variable.ttf"
const CAPS := "res://resources/fonts/BebasNeue-Regular.ttf"
const DOOR_TONE := Color(1.0, 1.0, 1.0)
const SUN_IS := {"sun_way": Vector3(-0.42, 0.74, 0.52), "sun_light": Vector3(1.0, 0.93, 0.80), "sun": 3.2, "risen": 1.0, "dawn": 1.5, "exposure": 1.15, "haze": Vector4(0.52, 0.64, 0.80, 0.0011)}


static func knows(id: String) -> bool:
	return id in LIST or (id in CARS and FileAccess.file_exists("res://assets/3d/splats/%s.car.bin" % id.trim_suffix("_dusk")))


static func make(id: String) -> Node3D:
	var n: Node3D = load("res://scripts/vn/Ch1Things.gd").new()
	n.set("kind", id)
	n.call("_build")
	return n


static var _paints := {}

## a shader that says ALPHA anywhere is drawn without depth: the body gets one that doesn't
static func _paint(glass: bool) -> Shader:
	if not _paints.has(glass):
		var code: String = (load("res://assets/shaders/real_car.gdshader") as Shader).code
		var s := Shader.new()
		s.code = code.replace("render_mode unshaded,", "render_mode unshaded, depth_draw_never, blend_mix,") if glass else code.replace("ALPHA = a;", "")
		_paints[glass] = s
	return _paints[glass]


## a car out of its file: front to +z
func _car(path: String) -> void:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null or f.get_buffer(4).get_string_from_ascii() != "MMC1":
		return
	var h: Dictionary = JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	var raw := f.get_buffer(f.get_length() - f.get_position()).decompress(int(h["raw"]), FileAccess.COMPRESSION_GZIP)
	var n := int(h["points"])
	var v := raw.slice(0, n * 12).to_vector3_array()
	var nn := raw.slice(n * 12, n * 24).to_vector3_array()
	var c := raw.slice(n * 24, n * 40).to_color_array()
	var o := raw.slice(n * 40, n * 44).to_float32_array()
	var ix := raw.slice(n * 44).to_int32_array()
	var uv := PackedVector2Array()
	uv.resize(n)
	for i in n:
		uv[i] = Vector2(o[i], 0)
	var solid := int(h["solid"]) * 3
	for part: Array in [[ix.slice(0, solid), false], [ix.slice(solid), true]]:
		if (part[0] as PackedInt32Array).is_empty():
			continue
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = v
		a[Mesh.ARRAY_NORMAL] = nn
		a[Mesh.ARRAY_COLOR] = c
		a[Mesh.ARRAY_TEX_UV] = uv
		a[Mesh.ARRAY_INDEX] = part[0]
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		var mat := ShaderMaterial.new()
		mat.shader = _paint(bool(part[1]))
		if part[1]:
			mat.render_priority = 6
		for k: String in SUN_IS:
			mat.set_shader_parameter(k, SUN_IS[k])
		var sky_ := "kwik_stop_lot"
		if OTHER_LIGHT.has(kind):
			sky_ = OTHER_LIGHT[kind][0]
			mat.set_shader_parameter("sun_way", (OTHER_LIGHT[kind][1] as Vector3).normalized())
			mat.set_shader_parameter("sun_light", Vector3(1.0, 0.70, 0.40))
			mat.set_shader_parameter("exposure", OTHER_LIGHT[kind][2])
			mat.set_shader_parameter("haze", Vector4(0.86, 0.58, 0.34, 0.0014))
		mat.set_shader_parameter("pane", part[1])
		if FileAccess.file_exists("res://assets/3d/splats/%s.sky.png" % sky_):
			mat.set_shader_parameter("sky", ImageTexture.create_from_image(RealPlace._picture("res://assets/3d/splats/%s.sky.png" % sky_)))
		_coat.append(mat)
		var mi := MeshInstance3D.new()
		mi.mesh = m
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.extra_cull_margin = 2.0
		add_child(mi)
	_under(float(h["long"]), float(h["wide"]))


var _coat: Array[ShaderMaterial] = []
var _air_now := "day"
## the air of the place it stands in, late: {"look": {…}, "night": {…}} as the set's wing says them (SplatStage.gd); {} by day
func air(d: Dictionary) -> void:
	var is_ := JSON.stringify(d) if not d.is_empty() else "day"
	if _coat.is_empty() or is_ == _air_now:
		return
	_air_now = is_
	var n: Dictionary = d.get("night", {})
	var say := SUN_IS.duplicate()
	for k: String in d.get("look", {}):
		var v: Variant = d["look"][k]
		say[k] = (Vector3(v[0], v[1], v[2]) if v.size() == 3 else Vector4(v[0], v[1], v[2], v[3])) if v is Array else float(v)
	say.merge(RealPlace.bulbs_of(n), true)
	var sky := RealPlace.WHERE + String(n.get("sky", "kwik_stop_lot")) + ".sky.png"
	if FileAccess.file_exists(sky):
		say["sky"] = ImageTexture.create_from_image(RealPlace._picture(sky))
	for m in _coat:
		for k: String in say:
			m.set_shader_parameter(k, say[k])


## its shadow: the dark under it, and what the high sun throws beside it
func _under(l: float, w: float) -> void:
	for q: Array in [[Vector2(w * 2.0 + 0.5, l + 0.5), Vector3(0, 0.022, 0), 0.72, 0.16], [Vector2(w * 2.0 + 1.5, l + 1.1), Vector3.ZERO, 0.46, 0.22]]:
		var g := GradientTexture2D.new()
		g.width = 96
		g.height = 96
		g.fill = GradientTexture2D.FILL_SQUARE
		g.fill_from = Vector2(0.5, 0.5)
		g.fill_to = Vector2(1.0, 0.5)
		g.gradient = Gradient.new()
		g.gradient.offsets = PackedFloat32Array([0.0, 1.0 - float(q[3]), 1.0])
		g.gradient.colors = PackedColorArray([Color(0.02, 0.022, 0.03, float(q[2])), Color(0.02, 0.022, 0.03, float(q[2])), Color(0.02, 0.022, 0.03, 0.0)])
		var p := PlaneMesh.new()
		p.size = q[0]
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.albedo_texture = g
		m.render_priority = -20
		var mi := _add(p, m, q[1])
		if q[1] == Vector3.ZERO:
			_parts["thrown"] = mi


const LID_S := 6.0                                  # how long it takes


func _process(delta: float) -> void:
	super(delta)
	if _parts.has("thrown"):                        # whichever way it turns, the sun stays where it is
		var s: Vector3 = SUN_IS["sun_way"] if not OTHER_LIGHT.has(kind) else OTHER_LIGHT[kind][1]
		(_parts["thrown"] as Node3D).global_position = global_position + Vector3(-s.x, 0, -s.z) / s.y * 0.62 + Vector3(0, 0.018, 0)
	if kind == "thinkpad_shuts":                    # the lid comes down by itself, as slowly as the hands that bring it
		_t += delta
		(_parts["lid"] as Node3D).rotation.x = lerpf(-0.30, PI * 0.5 + 0.02, smoothstep(0.0, LID_S, _t))
	if _parts.has("bell"):
		_t += delta
		var h: Node3D = _parts["bell"]
		h.rotation = Vector3(0.55 * sin(_t * 27.0), 0.0, 0.30 * sin(_t * 21.0 + 1.0)) * exp(-_t * 1.5)
		(h.get_node("clap") as Node3D).position.x = 0.012 * sin(_t * 31.0) * exp(-_t * 1.4)


func _bound_cards(n: int, wide: float, deep: float, color: Color) -> void:
	for i in n:
		_box(Vector3(wide, 0.0006, deep), Vector3(0.0009 * sin(i * 2.3), 0.0005 + 0.00075 * i, 0.0011 * cos(i * 1.7)), color.darkened(0.05 * (i % 3)), Vector3(0, 0.012 * sin(i * 1.9), 0))


## a phone as a hand holds it: upright, its screen to +z, with what stands on it
func _sams(lines: Array, typed := "", awake := true, heart := "") -> void:
	_box(Vector3(0.071, 0.145, 0.0088), Vector3.ZERO, Color(0.10, 0.13, 0.17))
	_box(Vector3(0.026, 0.028, 0.003), Vector3(-0.017, 0.054, -0.0052), Color(0.06, 0.07, 0.09))
	var up := Node3D.new()
	up.position = Vector3(0, 0, 0.0047)
	up.rotation.x = PI * 0.5
	add_child(up)
	var glass := _sheet(Vector2(0.066, 0.139), Vector3.ZERO, Color(0.95, 0.955, 0.965) if awake else Color(0.012, 0.014, 0.02), null, up, true)
	glass.rotation.x = 0
	if not awake:
		return
	_sheet(Vector2(0.066, 0.015), Vector3(0, 0.0002, -0.062), Color(0.88, 0.89, 0.91), null, up, true)
	_words(("15:22" if kind == "maya_buzz" else "Diego") if heart == "" else "Graciela", Vector3(0, 0.0005, -0.0655), 0.0062, Color(0.10, 0.11, 0.13), SANS, 0.0, up, true, false)
	var z := -0.047
	for l: Array in lines:
		var t := String(l[0])
		var w := minf(0.050, 0.010 + 0.00195 * t.length())
		var type_: Font = load(SANS)
		var one: float = type_.get_height(64)
		var rows := maxi(roundi(type_.get_multiline_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, (w - 0.003) / (0.0045 / 64.0), 64).y / one), 1)      # as many rows as the words really take
		var hgt := 0.0036 + one * (0.0045 / 64.0) * rows
		var mine := bool(l[1])
		_sheet(Vector2(w, hgt), Vector3((0.031 - w * 0.5) * (1.0 if mine else -1.0), 0.0003, z + hgt * 0.5), Color(0.16, 0.45, 0.90) if mine else Color(0.82, 0.83, 0.86), null, up, true)
		_words(t, Vector3((0.031 - w) if mine else -0.031, 0.0006, z + 0.0016) + Vector3(0.0025, 0, 0), 0.0045, Color(1, 1, 1) if mine else Color(0.08, 0.08, 0.1), SANS, w - 0.003, up, false, false)
		z += hgt + 0.0026
		if l.size() > 2:
			_words(String(l[2]), Vector3(0.012 if mine else -0.030, 0.0006, z - 0.001), 0.0036, Color(0.45, 0.46, 0.5), SANS, 0.0, up, false, false)
			z += 0.0062
	_sheet(Vector2(0.060, 0.0095), Vector3(0, 0.0003, 0.0605), Color(1, 1, 1), null, up, true)
	if typed != "":
		var said := typed
		if typed.length() > 21 and " " in typed.substr(0, 21):          # what does not fit goes to a line of its own
			var cut := typed.rfind(" ", 21)
			_words(typed.substr(0, cut), Vector3(-0.027, 0.0006, 0.0515), 0.0048, Color(0.08, 0.08, 0.1), SANS, 0.0, up, false, false)
			said = typed.substr(cut + 1)
		_words(said, Vector3(-0.027, 0.0006, 0.0575), 0.0048, Color(0.08, 0.08, 0.1), SANS, 0.0, up, false, false)
	if heart == "on":
		_heart(Vector3(-0.0245, 0.0006, 0.0608), 0.0040, up)
	_light(Vector3(0, 0, 0.12), Color(0.84, 0.90, 1.0), 0.16, 0.8)


func _heart(at: Vector3, s: float, to: Node3D) -> void:
	for x in [-0.5, 0.5]:
		var q := _rod(s * 0.62, s * 0.62, 0.0001, at + Vector3(x * s, 0, -s * 0.2), Color(0.86, 0.10, 0.16), Vector3.ZERO, to)
		(q.material_override as StandardMaterial3D).render_priority = 7
		(q.material_override as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var b := _box(Vector3(s * 1.22, 0.0001, s * 1.22), at + Vector3(0, 0, s * 0.22), Color(0.86, 0.10, 0.16), Vector3(0, PI * 0.25, 0), to)
	(b.material_override as StandardMaterial3D).render_priority = 7
	(b.material_override as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED


func _note(w: float, h: float, at: Vector3, color: Color, turn := 0.0, worth := "") -> void:
	var n := Node3D.new()
	n.position = at
	n.rotation.y = turn
	add_child(n)
	_box(Vector3(w, 0.0004, h), Vector3.ZERO, color, Vector3.ZERO, n)
	_sheet(Vector2(w * 0.90, h * 0.80), Vector3(0, 0.0004, 0), color.darkened(0.18), null, n)
	_sheet(Vector2(w * 0.84, h * 0.70), Vector3(0, 0.0006, 0), color.lightened(0.06), null, n)
	_rod(h * 0.30, h * 0.30, 0.0002, Vector3(0, 0.0008, 0), color.darkened(0.30), Vector3.ZERO, n)
	if worth != "":
		for x in [-1.0, 1.0]:
			_words(worth, Vector3(x * w * 0.37, 0.0012, -h * 0.34), 0.014, color.darkened(0.6), SERIF, 0.0, n, true)


## Gary's relatives: a bun with a shell of sugar cut in curves
func _bun(at: Vector3, color: Color, to: Node3D = null, turn := 0.0) -> void:
	var n := Node3D.new()
	n.position = at
	n.rotation.y = turn
	(to if to != null else self).add_child(n)
	const SHAPE := [[0.0, 0.0], [0.036, 0.0005], [0.0455, 0.008], [0.0475, 0.018], [0.0445, 0.030], [0.036, 0.040], [0.022, 0.0465], [0.010, 0.0485], [0.0, 0.0488]]
	var bread := _lathe(SHAPE, null, Color(0.62, 0.36, 0.14), true, 0.2)
	var sugar := _lathe([[0.0466, 0.0235], [0.0463, 0.0262], [0.0452, 0.0312], [0.0368, 0.0417], [0.0225, 0.0483], [0.010, 0.0504], [0.0, 0.0507]], null, color, true, 0.06)
	for m: Node3D in [bread, sugar]:
		m.get_parent().remove_child(m)
		n.add_child(m)
	var tall := func(r: float) -> float:
		for k in range(3, SHAPE.size() - 1):
			if r <= SHAPE[k][0] and r >= SHAPE[k + 1][0]:
				return lerpf(SHAPE[k + 1][1], SHAPE[k][1], (r - SHAPE[k + 1][0]) / maxf(SHAPE[k][0] - SHAPE[k + 1][0], 0.0001))
		return 0.018
	for k in 7:                                # the shell: cuts that fan out from one side of it
		var a := (k - 3) * 0.30
		var way := []
		for i in 9:
			var q := Vector2(0, -0.040) + Vector2(sin(a + 0.35 * a * i / 8.0), cos(a + 0.35 * a * i / 8.0)) * (0.006 + 0.0098 * i)
			if q.length() < 0.0442:
				way.append(Vector3(q.x, float(tall.call(q.length())) + 0.0014, q.y))
		if way.size() > 2:
			_tube(way, 0.0012, 0.0012, color.darkened(0.45), 0.1, n)


func _build() -> void:
	if kind in CARS:
		_car("res://assets/3d/splats/%s.car.bin" % kind.trim_suffix("_dusk"))
		return
	var feet := {"tallboy": [0.066, 0.066], "cash_drawer": [0.40, 0.36], "cordless": [0.10, 0.12], "conchas": [0.24, 0.24], "concha": [0.09, 0.09], "plate_small": [0.16, 0.16]}
	if feet.has(kind):
		_ground(feet[kind][0], feet[kind][1], 0.75)
	match kind:
		"tallboy":                       # sixteen ounces, a dollar twenty-nine
			_lathe([[0.0, 0.002], [0.026, 0.0], [0.033, 0.006], [0.0332, 0.010]], null, Color(0.72, 0.73, 0.74), true, 0.9)
			_lathe([[0.0332, 0.010], [0.0332, 0.150]], null, Color(0.80, 0.66, 0.24), true, 0.7)
			_lathe([[0.0334, 0.045], [0.0334, 0.115]], null, Color(0.55, 0.10, 0.09), true, 0.6)
			_lathe([[0.0332, 0.150], [0.027, 0.157], [0.0262, 0.1585], [0.0245, 0.1565], [0.0, 0.1560]], null, Color(0.74, 0.75, 0.76), true, 0.9)
			_box(Vector3(0.010, 0.0008, 0.020), Vector3(0, 0.1572, 0.004), Color(0.70, 0.71, 0.72))
			for a in [0.0, PI]:
				var l := _words("HIGH MESA", Vector3(sin(a) * 0.0340, 0.096, cos(a) * 0.0340), 0.013, Color(0.94, 0.88, 0.70), CAPS, 0.0, null, true)
				l.rotation = Vector3(0, a, 0)
				var q := _words("LAGER", Vector3(sin(a) * 0.0340, 0.078, cos(a) * 0.0340), 0.010, Color(0.94, 0.88, 0.70), CAPS, 0.0, null, true)
				q.rotation = Vector3(0, a, 0)
		"five":
			_note(0.156, 0.066, Vector3(0, 0.0004, 0), Color(0.62, 0.66, 0.55), 0.0, "5")
		"change":                        # three ones and the coins on them
			for i in 3:
				_note(0.156, 0.066, Vector3(0.003 * i, 0.0004 + 0.0006 * i, 0.002 * i), Color(0.60, 0.65, 0.54), 0.03 * i, "1" if i == 2 else "")
			for c: Array in [[0.0121, Vector3(0.018, 0.0032, 0.004)], [0.0121, Vector3(0.033, 0.0032, 0.014)], [0.0090, Vector3(0.026, 0.0045, 0.002)], [0.0095, Vector3(0.010, 0.0032, 0.016)]]:
				_rod(c[0], c[0], 0.0016, c[1], Color(0.66, 0.66, 0.66), Vector3.ZERO, null, 0.3, 0.9)
		"envelope":                      # small, manila, its flap up and nothing to hold it shut; upright in the hand, face to +z
			_box(Vector3(0.108, 0.150, 0.004), Vector3.ZERO, Color(0.80, 0.63, 0.38))
			_box(Vector3(0.100, 0.034, 0.0008), Vector3(0, 0.088, -0.006), Color(0.76, 0.59, 0.35), Vector3(-0.35, 0, 0))
			_box(Vector3(0.096, 0.010, 0.0024), Vector3(0, 0.0735, 0.0), Color(0.93, 0.92, 0.88))
		"envelope_folded":
			_box(Vector3(0.108, 0.078, 0.009), Vector3.ZERO, Color(0.78, 0.61, 0.36))
		"index_cards":                   # a rubber band round them; they lie flat, the top one to be read
			_bound_cards(16, 0.127, 0.076, Color(0.93, 0.91, 0.84))
			_sheet(Vector2(0.127, 0.076), Vector3(0, 0.0130, 0), Color(0.94, 0.92, 0.85))
			_words("1416 Meadowlark Cir.", Vector3(-0.050, 0.0134, -0.014), 0.012, Color(0.10, 0.12, 0.30), HAND)
			for s in [-1.0, 1.0]:
				_box(Vector3(0.0022, 0.0006, 0.080), Vector3(0.020, 0.0066 + s * 0.0072, 0), Color(0.62, 0.34, 0.20))
				_box(Vector3(0.0022, 0.0150, 0.0006), Vector3(0.020, 0.0066, s * 0.0395), Color(0.62, 0.34, 0.20))
		"index_fan":                     # the band is off and they are spread in the hand
			for i in 7:
				var n := Node3D.new()
				n.rotation.y = 0.16 * (i - 3)
				n.position = Vector3(0.018 * (i - 3), 0.0008 * i, 0.0016 * absf(i - 3.0))
				add_child(n)
				_box(Vector3(0.127, 0.0006, 0.076), Vector3.ZERO, Color(0.93, 0.91, 0.84).darkened(0.03 * (i % 2)), Vector3.ZERO, n)
				_words(["1131 Gallatin", "1420 Meadowlark", "77 Fifth, rear", "892 Ashberry Dr.", "1408 Meadowlark", "1416 Meadowlark", "31 Lark Ct."][i], Vector3(-0.055, 0.0007, -0.030), 0.011, Color(0.10, 0.12, 0.30), HAND, 0.0, n)
		"index_card":
			_box(Vector3(0.127, 0.0006, 0.076), Vector3(0, 0.0003, 0), Color(0.94, 0.92, 0.85))
			for i in 5:
				_box(Vector3(0.122, 0.0002, 0.0005), Vector3(0, 0.0007, -0.018 + 0.011 * i), Color(0.62, 0.72, 0.84))
			_words("892 Ashberry Drive", Vector3(-0.056, 0.0010, -0.022), 0.0165, Color(0.10, 0.12, 0.30), HAND)
			_words("D. Ramos", Vector3(-0.056, 0.0010, 0.002), 0.0165, Color(0.10, 0.12, 0.30), HAND)
		"rubber_band":
			_tube([Vector3(0.02, 0.001, 0), Vector3(0.006, 0.001, 0.016), Vector3(-0.016, 0.001, 0.010), Vector3(-0.014, 0.001, -0.012), Vector3(0.008, 0.001, -0.014), Vector3(0.02, 0.001, 0)], 0.0011, 0.0011, Color(0.62, 0.34, 0.20), 0.2)
		"cash_drawer":                   # the till out of the register, on the counter; whoever counts stands on its +z side
			_box(Vector3(0.400, 0.006, 0.340), Vector3(0, 0.003, 0), Color(0.055, 0.055, 0.06))
			for w: Array in [[Vector3(0.400, 0.060, 0.008), Vector3(0, 0.030, 0.166)], [Vector3(0.400, 0.060, 0.008), Vector3(0, 0.030, -0.166)], [Vector3(0.008, 0.060, 0.340), Vector3(0.196, 0.030, 0)], [Vector3(0.008, 0.060, 0.340), Vector3(-0.196, 0.030, 0)], [Vector3(0.392, 0.052, 0.006), Vector3(0, 0.026, 0.056)]]:
				_box(w[0], w[1], Color(0.075, 0.075, 0.08))
			for i in 4:
				_box(Vector3(0.006, 0.050, 0.222), Vector3(-0.118 + 0.0785 * i, 0.025, -0.055), Color(0.075, 0.075, 0.08))
				_box(Vector3(0.006, 0.040, 0.105), Vector3(-0.118 + 0.0785 * i, 0.020, 0.111), Color(0.075, 0.075, 0.08))
			for i in 5:
				for k in [3, 8, 5, 10, 2][i]:
					_note(0.066, 0.156, Vector3(-0.157 + 0.0785 * i, 0.007 + 0.0009 * k, -0.055 + 0.002 * sin(k * 2.0)), Color(0.60, 0.65, 0.54), 0.02 * sin(k * 1.3), "")
				_box(Vector3(0.010, 0.004, 0.120), Vector3(-0.157 + 0.0785 * i, 0.024, -0.090), Color(0.35, 0.35, 0.36), Vector3(0.10, 0, 0))
				for k in 16:
					_rod(0.0105, 0.0105, 0.0017, Vector3(-0.157 + 0.0785 * i + 0.020 * sin(k * 2.4), 0.008 + 0.0011 * k, 0.111 + 0.028 * cos(k * 3.1)), [Color(0.50, 0.27, 0.16), Color(0.66, 0.66, 0.67), Color(0.68, 0.68, 0.69), Color(0.70, 0.70, 0.71), Color(0.66, 0.66, 0.67)][i], Vector3(0.14 * sin(k), 0, 0.14 * cos(k * 1.7)), null, 0.3, 0.8)
		"ones", "twenties":              # a sheaf squared in the hand, its long way along x
			for i in 14:
				_note(0.156, 0.066, Vector3(0.0012 * sin(i * 2.0), 0.0004 + 0.00045 * i, 0.001 * cos(i * 1.4)), Color(0.60, 0.65, 0.54), 0.006 * sin(i * 1.9), ("1" if kind == "ones" else "20") if i == 13 else "")
		"coins":
			for k in 9:
				_rod(0.0121, 0.0121, 0.0017, Vector3(0.018 * sin(k * 2.4), 0.0009 + 0.0007 * k, 0.016 * cos(k * 2.4)), Color(0.68, 0.68, 0.69), Vector3.ZERO, null, 0.3, 0.8)
		"count_slip":
			_box(Vector3(0.090, 0.0005, 0.200), Vector3(0, 0.0003, 0), Color(0.93, 0.91, 0.86))
			for i in 9:
				_words(["20s  x 7", "10s  x 9", "5s   x 14", "1s   x 46", "25c  38", "10c  51", "5c   22", "1c   ...", ""][i], Vector3(-0.034, 0.0007, -0.085 + 0.018 * i), 0.012, Color(0.12, 0.14, 0.34), HAND)
		"handset":                       # Rick's: beige, older than the shop; held, its ear end up, its inside to +z
			_soft(Vector3(0.052, 0.060, 0.034), Vector3(0, 0.082, 0.010), Color(0.66, 0.59, 0.47))
			_soft(Vector3(0.052, 0.060, 0.034), Vector3(0, -0.082, 0.010), Color(0.66, 0.59, 0.47))
			_soft(Vector3(0.036, 0.190, 0.026), Vector3(0, 0, -0.012), Color(0.68, 0.61, 0.49))
			for y in [0.082, -0.082]:
				_rod(0.018, 0.018, 0.002, Vector3(0, y, 0.0275), Color(0.20, 0.18, 0.15), Vector3(PI * 0.5, 0, 0))
		"handset_cord":
			var way := []
			for i in 41:
				var u := i / 40.0
				way.append(Vector3(0.26 * u + 0.006 * sin(u * 90.0), 0.02 + 0.30 * u * u + 0.006 * cos(u * 90.0) - 0.05 * sin(u * PI), 0.02 * sin(u * PI)))
			_tube(way, 0.0024, 0.0024, Color(0.60, 0.53, 0.42), 0.2)
		"open_sign":                     # OPEN to +z, CLOSED behind: it hangs from a nail by its cord
			_box(Vector3(0.300, 0.140, 0.008), Vector3(0, -0.10, 0), Color(0.34, 0.19, 0.10))
			for s in [1.0, -1.0]:
				_box(Vector3(0.276, 0.116, 0.0006), Vector3(0, -0.10, s * 0.0044), Color(0.42, 0.25, 0.14))
				var l := _words("OPEN" if s > 0 else "CLOSED", Vector3(0, -0.055, s * 0.0056), 0.085 if s > 0 else 0.070, Color(0.90, 0.80, 0.58), CAPS, 0.0, null, true)
				l.rotation = Vector3(0, 0.0 if s > 0 else PI, 0)
				_tube([Vector3(s * 0.12, -0.032, 0), Vector3(s * 0.06, 0.016, 0), Vector3(0, 0.060, 0)], 0.0016, 0.0016, Color(0.55, 0.47, 0.34), 0.1)
			_rod(0.004, 0.004, 0.020, Vector3(0, 0.060, 0.004), Color(0.5, 0.48, 0.42), Vector3(PI * 0.5, 0, 0))
		"comic":                         # what he is reading, open in the hand: its pages to +z
			for s in [-1.0, 1.0]:
				var n := Node3D.new()
				n.rotation.y = s * 0.28
				add_child(n)
				_box(Vector3(0.166, 0.256, 0.0016), Vector3(s * 0.083, 0, 0), Color(0.92, 0.88, 0.78), Vector3.ZERO, n)
				_box(Vector3(0.169, 0.259, 0.0006), Vector3(s * 0.0845, 0, -0.0013), Color(0.55, 0.14, 0.12), Vector3.ZERO, n)
				for i in 5:
					var c: Color = [Color(0.72, 0.30, 0.18), Color(0.20, 0.40, 0.58), Color(0.80, 0.62, 0.25), Color(0.28, 0.20, 0.40), Color(0.24, 0.45, 0.34)][(i * 2 + int(s > 0)) % 5]
					_box(Vector3([0.148, 0.072, 0.072, 0.095, 0.049][i], [0.074, 0.078, 0.078, 0.070, 0.070][i], 0.0003), Vector3(s * 0.083 + [0.0, -0.038, 0.038, -0.0265, 0.0495][i], [0.080, 0.0, 0.0, -0.078, -0.078][i], 0.0010), c, Vector3.ZERO, n)
					_box(Vector3(0.030, 0.014, 0.0002), Vector3(s * 0.083 + [0.04, -0.05, 0.03, -0.045, 0.045][i], [0.105, 0.026, 0.026, -0.055, -0.055][i], 0.0013), Color(0.95, 0.93, 0.86), Vector3.ZERO, n)
		"service_door":                  # steel, painted so often its edges are round; 0 is the foot of it in the middle, its room is on +z
			_box(Vector3(2.60, 2.70, 0.10), Vector3(0, 1.35, -0.12), Color(0.30, 0.26, 0.34))
			for x in [-0.56, 0.56]:
				_soft(Vector3(0.10, 2.14, 0.10), Vector3(x, 1.06, -0.03), Color(0.22, 0.21, 0.22))
			_soft(Vector3(1.22, 0.10, 0.10), Vector3(0, 2.11, -0.03), Color(0.22, 0.21, 0.22))
			_box(Vector3(1.02, 2.05, 0.045), Vector3(0, 1.03, -0.035), Color(0.33, 0.32, 0.31))
			_box(Vector3(0.94, 0.24, 0.004), Vector3(0, 0.17, -0.011), Color(0.45, 0.45, 0.44))
			_rod(0.030, 0.030, 0.012, Vector3(0.43, 1.00, -0.008), Color(0.58, 0.52, 0.38), Vector3(PI * 0.5, 0, 0), null, 0.3, 0.8)
			_rod(0.012, 0.012, 0.050, Vector3(0.43, 1.00, 0.018), Color(0.58, 0.52, 0.38), Vector3(PI * 0.5, 0, 0), null, 0.3, 0.8)
			_soft(Vector3(0.060, 0.060, 0.050), Vector3(0.43, 1.00, 0.060), Color(0.62, 0.55, 0.38))
			_rod(0.032, 0.034, 0.016, Vector3(0.43, 1.19, -0.006), Color(0.58, 0.52, 0.38), Vector3(PI * 0.5, 0, 0), null, 0.3, 0.8)
			_soft(Vector3(0.016, 0.048, 0.022), Vector3(0.43, 1.19, 0.013), Color(0.66, 0.58, 0.40))
			_box(Vector3(0.10, 0.09, 0.006), Vector3(0.40, 1.47, -0.010), Color(0.42, 0.42, 0.42))
			_rod(0.009, 0.009, 0.16, Vector3(0.44, 1.47, 0.004), Color(0.66, 0.66, 0.66), Vector3(0, 0, PI * 0.5), null, 0.3, 0.9)
			_rod(0.005, 0.005, 0.034, Vector3(0.40, 1.463, 0.020), Color(0.66, 0.66, 0.66), Vector3(PI * 0.5, 0, 0), null, 0.3, 0.9)
			_sheet(Vector2(2.6, 1.6), Vector3(0, 0.004, 0.72), Color(0.20, 0.18, 0.19))
			for b: Array in [[Vector3(0.40, 0.30, 0.42), Vector3(-1.02, 0.15, 0.20), 0.06], [Vector3(0.38, 0.28, 0.40), Vector3(-1.00, 0.44, 0.20), -0.05], [Vector3(0.40, 0.30, 0.40), Vector3(-0.99, 0.73, 0.20), 0.03]]:
				_box(b[0], b[1], Color(0.52, 0.38, 0.25), Vector3(0, b[2], 0))
				_box(Vector3((b[0] as Vector3).x + 0.008, 0.05, (b[0] as Vector3).z + 0.008), (b[1] as Vector3) + Vector3(0, 0.125, 0), Color(0.56, 0.41, 0.27), Vector3(0, b[2], 0))
		"cordless":                      # Graciela's: in its cradle, a green light that says it is full
			_soft(Vector3(0.088, 0.036, 0.105), Vector3(0, 0.017, 0.006), Color(0.74, 0.72, 0.67))
			_soft(Vector3(0.050, 0.172, 0.030), Vector3(0, 0.108, -0.012), Color(0.80, 0.78, 0.73), Vector3(-0.16, 0, 0))
			_box(Vector3(0.030, 0.022, 0.002), Vector3(0, 0.150, 0.0015), Color(0.40, 0.50, 0.42), Vector3(-0.16, 0, 0))
			for i in 12:
				_soft(Vector3(0.0085, 0.0065, 0.004), Vector3(-0.0115 + 0.0115 * (i % 3), 0.124 - 0.0115 * floorf(i / 3.0), 0.0030 - 0.0018 * floorf(i / 3.0)), Color(0.56, 0.55, 0.52))
			_rod(0.005, 0.004, 0.046, Vector3(-0.017, 0.212, -0.034), Color(0.30, 0.30, 0.30), Vector3(-0.16, 0, 0))
			var dot := _soft(Vector3(0.006, 0.004, 0.006), Vector3(0.028, 0.035, 0.040), Color(0.25, 1.0, 0.40))
			(dot.material_override as StandardMaterial3D).shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			_light(Vector3(0.028, 0.055, 0.055), Color(0.3, 1.0, 0.45), 0.03, 0.10)
		"conchas", "plate_small":
			_lathe([[0.0, 0.004], [0.052, 0.004], [0.058, 0.0], [0.062, 0.004], [0.108, 0.016], [0.112, 0.019], [0.106, 0.0195], [0.062, 0.0095], [0.0, 0.0085]] if kind == "conchas" else [[0.0, 0.004], [0.036, 0.004], [0.040, 0.0], [0.044, 0.004], [0.076, 0.012], [0.079, 0.0145], [0.075, 0.015], [0.044, 0.0085], [0.0, 0.0080]], null, Color(0.86, 0.83, 0.76), false, 0.6)
			if kind == "conchas":
				_bun(Vector3(-0.040, 0.009, 0.026), Color(0.90, 0.62, 0.62), null, 0.4)
				_bun(Vector3(0.046, 0.009, 0.020), Color(0.92, 0.84, 0.62), null, -0.7)
				_bun(Vector3(0.002, 0.009, -0.050), Color(0.50, 0.30, 0.18), null, 1.3)
				_bun(Vector3(0.004, 0.058, 0.000), Color(0.92, 0.86, 0.72), null, 0.1)
		"concha":
			_bun(Vector3.ZERO, Color(0.90, 0.62, 0.62))
		"sam_text_asleep":
			_sams([], "", false)
		"sam_text_typed":
			_sams([["you up", false], ["always", true]], "hey where r u")
		"sam_text_none":
			_sams([["you up", false], ["always", true]])
		"sam_text_bored":
			_sams([["you up", false], ["always", true]], "bored. u alive?")
		"sam_text_sent":
			_sams([["you up", false], ["always", true], ["bored. u alive?", true, "Delivered"]])
		"sam_heart", "sam_heart_back":
			_sams([["You made it home?", false], ["yes. talking to him tomorrow. please sleep.", true, "Delivered"]], "", true, "on" if kind == "sam_heart" else "off")
		"sam_home":
			_sams([["You made it home?", false]], "", true, "off")
		"sam_home_typed":
			_sams([["You made it home?", false]], "yes. talking to", true, "off")
		"maya_buzz":                     # what the browser on the old machine at home sends her
			_sams([], "", true)
			var up := get_child(2) as Node3D
			_sheet(Vector2(0.061, 0.022), Vector3(0, 0.0003, -0.040), Color(0.84, 0.86, 0.90), null, up, true)
			_words("ThinkPad", Vector3(-0.0280, 0.0006, -0.0490), 0.0040, Color(0.42, 0.44, 0.50), SANS, 0.0, up, false, false)
			_words("new message from F.T.", Vector3(-0.0280, 0.0006, -0.0420), 0.0052, Color(0.06, 0.06, 0.09), SANS, 0.0, up, false, false)
		"thinkpad", "thinkpad_shuts", "thinkpad_shut", "chat_1", "chat_2", "chat_3", "chat_4":
			_thinkpad()
		"boot_a", "boot_b":              # black canvas to the ankle, a thick rubber sole, purple laces; its toe toward +z, 0 under the middle of the sole
			var side := 1.0 if kind == "boot_a" else -1.0
			const CLOTH := Color(0.030, 0.029, 0.033)
			const SOLE := Color(0.62, 0.60, 0.55)
			_ground(0.11, 0.27, 0.6)
			for q: Array in [[0.045, 0.036, 0.062], [0.0, 0.034, 0.060], [-0.055, 0.032, 0.058], [-0.092, 0.030, 0.050]]:
				_soft(Vector3(q[1] * 2.3, 0.034, q[2] * 2.3), Vector3(side * 0.003, 0.016, q[0]), SOLE)
			_soft(Vector3(0.090, 0.034, 0.110), Vector3(side * 0.005, 0.016, 0.082), SOLE)
			_soft(Vector3(0.084, 0.070, 0.118), Vector3(side * 0.005, 0.040, 0.076), CLOTH)
			_soft(Vector3(0.080, 0.100, 0.150), Vector3(side * 0.002, 0.058, 0.010), CLOTH)
			_soft(Vector3(0.078, 0.110, 0.110), Vector3(0, 0.070, -0.066), CLOTH)
			var leg := _lathe([[0.037, 0.06], [0.039, 0.10], [0.040, 0.15], [0.042, 0.185], [0.043, 0.190], [0.039, 0.190], [0.036, 0.15], [0.034, 0.09]], null, CLOTH, true, 0.15)
			leg.position = Vector3(0, 0, -0.058)
			leg.scale = Vector3(0.92, 1.0, 1.22)
			for i in 6:
				var k := i / 5.0
				_tube([Vector3(-0.022, 0.092 + 0.082 * k, 0.040 - 0.048 * k), Vector3(0, 0.101 + 0.082 * k, 0.047 - 0.048 * k), Vector3(0.022, 0.092 + 0.082 * k, 0.040 - 0.048 * k)], 0.0030, 0.0030, Color(0.30, 0.16, 0.42), 0.1)
			_soft(Vector3(0.050, 0.020, 0.020), Vector3(0, 0.184, 0.000), Color(0.30, 0.16, 0.42))
		"elbow_mat":                     # black rubber with round holes, on the counter where the clerks lean
			_box(Vector3(0.46, 0.008, 0.70), Vector3(0, 0.004, 0), Color(0.055, 0.055, 0.058))
			for i in 9:
				for k in 14:
					_rod(0.011, 0.011, 0.0006, Vector3(-0.19 + 0.0475 * i, 0.0082, -0.31 + 0.0477 * k), Color(0.02, 0.02, 0.021))
		"shop_bell":                     # brass, on a curled spring over the door; it has just been knocked
			_box(Vector3(0.05, 0.05, 0.012), Vector3(0, 0, 0.006), Color(0.45, 0.33, 0.14))
			var way: Array = []
			for i in 60:
				var a := TAU * i / 20.0
				way.append(Vector3(0.016 * cos(a), 0.016 * sin(a), -0.01 - 0.0022 * i))
			_tube(way, 0.0022, 0.0022, Color(0.60, 0.46, 0.20))
			var hung := Node3D.new()
			hung.position = Vector3(0, -0.012, -0.145)
			add_child(hung)
			var cup := _lathe([[0.0, 0.0], [0.014, -0.002], [0.022, -0.016], [0.026, -0.042], [0.040, -0.058], [0.041, -0.061], [0.038, -0.060], [0.022, -0.042], [0.0, -0.006]], null, Color(0.80, 0.60, 0.25), false, 0.9)
			cup.reparent(hung, false)
			var clap := _rod(0.007, 0.007, 0.012, Vector3(0, -0.060, 0), Color(0.45, 0.33, 0.14), Vector3.ZERO, hung)
			clap.name = "clap"
			_parts["bell"] = hung
		"cooler_door":                   # the beer's: its hinge at the point, its face to +z, 1.07 wide
			for q: Array in [[0.06, 1.94, 0.03, 0.97], [0.06, 1.94, 1.04, 0.97], [0.95, 0.06, 0.535, 0.03], [0.95, 0.06, 0.535, 1.91]]:
				_box(Vector3(q[0], q[1], 0.045), Vector3(q[2], q[3], 0.0), Color(0.045, 0.046, 0.050))
			var pane := MeshInstance3D.new()
			var face := QuadMesh.new()
			face.size = Vector2(0.95, 1.82)
			pane.mesh = face
			pane.position = Vector3(0.535, 0.97, 0.0)
			var look := StandardMaterial3D.new()
			look.albedo_color = Color(0.72, 0.84, 0.90, 0.13)
			look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			look.cull_mode = BaseMaterial3D.CULL_DISABLED
			pane.material_override = look
			add_child(pane)
			for y in [0.73, 1.23]:
				_rod(0.011, 0.011, 0.045, Vector3(0.985, y, 0.045), Color(0.62, 0.63, 0.64), Vector3(PI / 2, 0, 0))
			_rod(0.012, 0.012, 0.54, Vector3(0.985, 0.98, 0.070), Color(0.66, 0.67, 0.68))
		"sam_door":                      # the leaf of Sam's bedroom door, off its own painted front; 0 is its hinge at the floor, it opens into the room (yaw 0 is shut, -80 open)
			var w_ := 0.872
			var h_ := 2.322
			_box(Vector3(w_, h_, 0.036), Vector3(-w_ * 0.5, h_ * 0.5 + 0.012, 0.0), Color(0.62, 0.52, 0.44))
			for side in [-1.0, 1.0]:
				var front := QuadMesh.new()
				front.size = Vector2(w_, h_)
				var fm := StandardMaterial3D.new()
				fm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				fm.albedo_texture = load("res://assets/3d/splats/v6_sam_door.png")
				fm.albedo_color = DOOR_TONE if side < 0.0 else Color(DOOR_TONE.r * 0.55, DOOR_TONE.g * 0.55, DOOR_TONE.b * 0.62)
				if side > 0.0:
					fm.uv1_scale = Vector3(-1, 1, 1)
				var leaf_ := MeshInstance3D.new()
				leaf_.mesh = front
				leaf_.material_override = fm
				leaf_.position = Vector3(-w_ * 0.5, h_ * 0.5 + 0.012, side * 0.0185)
				leaf_.rotation.y = PI if side < 0.0 else 0.0
				add_child(leaf_)
				_rod(0.030, 0.030, 0.010, Vector3(-0.822, 0.975, side * 0.022), Color(0.20, 0.15, 0.10), Vector3(PI * 0.5, 0, 0), null, 0.3, 0.8)
				_soft(Vector3(0.056, 0.056, 0.046), Vector3(-0.822, 0.975, side * 0.062), Color(0.22, 0.17, 0.11))
		"sam_hall":                      # what is past that door: a landing with no lamp lit; 0 is the middle of the sill, it goes on to +z
			_box(Vector3(2.6, 0.02, 1.9), Vector3(0, -0.005, 1.0), Color(0.20, 0.15, 0.12))
			_box(Vector3(2.6, 2.6, 0.04), Vector3(0, 1.3, 1.9), Color(0.23, 0.22, 0.26))
			_box(Vector3(0.04, 2.6, 1.9), Vector3(-1.2, 1.3, 1.0), Color(0.19, 0.18, 0.22))
			_box(Vector3(0.04, 2.6, 1.9), Vector3(1.2, 1.3, 1.0), Color(0.21, 0.20, 0.24))
			_box(Vector3(2.6, 0.04, 1.9), Vector3(0, 2.5, 1.0), Color(0.16, 0.15, 0.17))
		"mural":                         # what is painted on the comic shop's window, off Andy's own picture of it (v006), as large as its boards; its middle at 0, its face to +z
			var glass_ := QuadMesh.new()
			glass_.size = Vector2(2.5, 1.54)
			var gm := StandardMaterial3D.new()
			gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			gm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			gm.albedo_texture = load("res://assets/3d/splats/v6_cosmic_mural.png")
			gm.albedo_color = Color(0.86, 0.85, 0.88)
			var gi := MeshInstance3D.new()
			gi.mesh = glass_
			gi.material_override = gm
			add_child(gi)
		"mailbox_mark":                  # NexCorp's ring and dot, small and flat, to +z
			for i in 40:
				if i >= 4 and i < 9:
					continue
				var a := TAU * i / 40.0
				_box(Vector3(0.0042, 0.0042, 0.0006), Vector3(cos(a) * 0.016, sin(a) * 0.016, 0), Color(0.10, 0.17, 0.36), Vector3(0, 0, a))
			_rod(0.006, 0.006, 0.0006, Vector3.ZERO, Color(0.10, 0.17, 0.36), Vector3(PI * 0.5, 0, 0))
		"vape":                          # a thumb of navy plastic, its mouthpiece up
			_soft(Vector3(0.023, 0.082, 0.013), Vector3(0, 0, 0), Color(0.07, 0.10, 0.22))
			_soft(Vector3(0.013, 0.020, 0.009), Vector3(0, 0.049, 0), Color(0.05, 0.05, 0.06))
			_box(Vector3(0.006, 0.006, 0.0008), Vector3(0, -0.022, 0.0068), Color(0.45, 0.80, 0.95))
		"skip_phone":                    # a feed that never ends, in a cracked rubber case
			_soft(Vector3(0.078, 0.158, 0.011), Vector3(0, 0, -0.001), Color(0.05, 0.07, 0.05))
			_box(Vector3(0.028, 0.030, 0.003), Vector3(-0.017, 0.058, -0.0072), Color(0.03, 0.03, 0.03))
			var up := Node3D.new()
			up.position = Vector3(0, 0, 0.0052)
			up.rotation.x = PI * 0.5
			add_child(up)
			_sheet(Vector2(0.068, 0.146), Vector3.ZERO, Color(0.93, 0.93, 0.94), null, up, true)
			for i in 4:
				var z := -0.060 + 0.036 * i
				_sheet(Vector2(0.060, 0.020), Vector3(0, 0.0003, z + 0.006), [Color(0.36, 0.47, 0.60), Color(0.62, 0.42, 0.30), Color(0.34, 0.50, 0.34), Color(0.55, 0.52, 0.44)][i], null, up, true)
				for k in 2:
					_sheet(Vector2(0.052 - 0.016 * k, 0.0022), Vector3(-0.004 - 0.008 * k, 0.0003, z + 0.0195 + 0.0044 * k), Color(0.45, 0.46, 0.48), null, up, true)
			_light(Vector3(0, 0, 0.12), Color(0.84, 0.90, 1.0), 0.14, 0.7)
		"vape_cloud":
			var cloud := GPUParticles3D.new()
			cloud.amount = 26
			cloud.lifetime = 2.6
			cloud.one_shot = true
			cloud.explosiveness = 0.55
			var pm := ParticleProcessMaterial.new()
			pm.direction = Vector3(0, 0.25, 1)
			pm.spread = 16.0
			pm.initial_velocity_min = 0.25
			pm.initial_velocity_max = 0.55
			pm.damping_min = 0.25
			pm.damping_max = 0.4
			pm.gravity = Vector3(0, 0.05, 0)
			pm.scale_min = 0.7
			pm.scale_max = 1.6
			var grow := Curve.new()
			grow.add_point(Vector2(0, 0.15))
			grow.add_point(Vector2(1, 1))
			var gt := CurveTexture.new()
			gt.curve = grow
			pm.scale_curve = gt
			var fade := Gradient.new()
			fade.offsets = PackedFloat32Array([0.0, 0.15, 1.0])
			fade.colors = PackedColorArray([Color(1, 1, 1, 0.0), Color(1, 1, 1, 0.20), Color(1, 1, 1, 0.0)])
			var ft := GradientTexture1D.new()
			ft.gradient = fade
			pm.color_ramp = ft
			cloud.process_material = pm
			var q := QuadMesh.new()
			q.size = Vector2(0.20, 0.20)
			var puff := GradientTexture2D.new()
			puff.fill = GradientTexture2D.FILL_RADIAL
			puff.fill_from = Vector2(0.5, 0.5)
			puff.fill_to = Vector2(1.0, 0.5)
			puff.gradient = Gradient.new()
			puff.gradient.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
			puff.gradient.colors = PackedColorArray([Color(0.92, 0.94, 0.96, 1), Color(0.92, 0.94, 0.96, 0.45), Color(0.92, 0.94, 0.96, 0)])
			var m := StandardMaterial3D.new()
			m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
			m.vertex_color_use_as_albedo = true
			m.albedo_texture = puff
			m.render_priority = 9
			q.material = m
			cloud.draw_pass_1 = q
			cloud.emitting = true
			add_child(cloud)
		"black_cat":
			_cat()


## the machine on Maya's desk: matt black, a red dot among its keys; 0 is the middle of its foot, its hinge toward -z
func _thinkpad() -> void:
	const INK := Color(0.045, 0.045, 0.048)
	_ground(0.34, 0.24, 0.7)
	_box(Vector3(0.336, 0.020, 0.232), Vector3(0, 0.012, 0), INK)
	for i in 5:
		for k in 14:
			_box(Vector3(0.0175, 0.0026, 0.0160), Vector3(-0.136 + 0.0209 * k + 0.004 * (i % 2), 0.0232, -0.078 + 0.0195 * i), Color(0.075, 0.075, 0.08))
	_soft(Vector3(0.0085, 0.0070, 0.0085), Vector3(-0.006, 0.0262, -0.0295), Color(0.72, 0.08, 0.07))
	_box(Vector3(0.092, 0.0012, 0.046), Vector3(0, 0.0225, 0.072), Color(0.085, 0.085, 0.09))
	var lid := Node3D.new()
	lid.position = Vector3(0, 0.024, -0.112)
	add_child(lid)
	_parts["lid"] = lid
	_box(Vector3(0.336, 0.226, 0.009), Vector3(0, 0.113, -0.0045), INK, Vector3.ZERO, lid)
	var page := Node3D.new()
	page.position = Vector3(0, 0.116, 0.0008)
	page.rotation.x = PI * 0.5
	lid.add_child(page)
	_parts["page"] = page
	if kind != "thinkpad_shut":
		_sheet(Vector2(0.304, 0.190), Vector3.ZERO, Color(0.115, 0.125, 0.150), null, page, true).rotation.x = 0
		_sheet(Vector2(0.304, 0.014), Vector3(0, 0.0002, -0.088), Color(0.17, 0.185, 0.22), null, page, true)
		_words("F.T.", Vector3(-0.146, 0.0005, -0.0935), 0.0095, Color(0.80, 0.84, 0.88), MONO, 0.0, page, false, false)
		_words("15:22", Vector3(0.118, 0.0005, -0.0935), 0.0085, Color(0.50, 0.54, 0.60), MONO, 0.0, page, false, false)
		var first: int = {"chat_2": 6, "chat_3": 8, "chat_4": 10}.get(kind, 4)
		var z := -0.072
		for i in 2:
			var t := _said_in("vol6_ch1_maya_bedroom", first + i)
			_words(t, Vector3(-0.142, 0.0005, z), 0.0084, Color(0.84, 0.86, 0.90), MONO, 0.284, page, false, false)
			z += 0.0118 * ceilf(t.length() / 54.0) + 0.006
		_light(Vector3(0, 0.12, 0.16), Color(0.70, 0.80, 1.0), 0.14, 0.9, lid)
	lid.rotation.x = -0.30 if kind != "thinkpad_shut" else PI * 0.5 + 0.02


## what a line of the story says, its stage marks taken off: the screen shows the very words that are being read
func _said_in(scene: String, i: int) -> String:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://resources/scenes/vol6/%s.json" % scene))
	if not d is Dictionary or i >= (d["nodes"] as Array).size():
		return ""
	var r := RegEx.create_from_string("\\[/?[a-z_]+[^\\]]*\\]")
	return r.sub(String(d["nodes"][i].get("text", "")), "", true).trim_prefix("\"").trim_suffix("\"")


## a cat the size of a cat, seen from a window
func _cat() -> void:
	const FUR := Color(0.022, 0.021, 0.024)
	_soft(Vector3(0.14, 0.15, 0.36), Vector3(0, 0.215, 0), FUR)
	_soft(Vector3(0.11, 0.12, 0.13), Vector3(0, 0.285, 0.21), FUR)
	for x in [-0.03, 0.03]:
		_rod(0.020, 0.002, 0.05, Vector3(x, 0.355, 0.20), FUR)
		for z in [-0.13, 0.12]:
			var leg := Node3D.new()
			leg.position = Vector3(x * 1.3, 0.18, z)
			add_child(leg)
			_rod(0.014, 0.022, 0.18, Vector3(0, -0.09, 0), FUR, Vector3.ZERO, leg)
			_parts["leg%d%d" % [int(x > 0), int(z > 0)]] = leg
	_tube([Vector3(0, 0.25, -0.17), Vector3(0, 0.33, -0.27), Vector3(0, 0.44, -0.30), Vector3(0, 0.50, -0.27)], 0.017, 0.010, FUR, 0.1)
