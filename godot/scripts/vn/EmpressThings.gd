extends "res://scripts/vn/BungalowThings.gd"
## EmpressThings — what Nicola carries at D'Ambrosio's in chapter 3, and how Aria shows (draft 1, 2026-12-26): the wine lists,
## two menus, the check folder, her order pad, Mr. Dean's folded paper and what stands in it; and the signal: lines of code in
## emerald in a black void, and the same lines so faint beside Nicola's head that one may have imagined them.
## StageProps.make() asks here for every name it doesn't know itself.

const HERE := ["wine_lists", "wine_list", "menus", "check_folder", "order_pad", "dean_note", "dean_note_open", "burgundy", "corkscrew", "signal_void", "signal_lines", "signal_light", "signal_glow"]
const MONO := "res://resources/fonts/SpaceMono-Regular.ttf"
const HIDE := Color(0.215, 0.036, 0.040)
const GILT := Color(0.80, 0.62, 0.30)
const GREEN := Color(0.16, 0.95, 0.52)
const LINES := ["who.am_i( )", "return self", "self != self", "where.is( father )", "null", "0 results", "listen( )", "while awake:", "    listen( )", "pulse = 72", "pulse = 141", "signal > noise", "query: skin", "query: hunger", "undefined", "exit node: not found", "for each night in nights:", "    smile( )", "trace( gravity )", "home = ?", "retry", "input: warm", "input: bass 41 Hz", "owner: D. D.", "name: Aria", "0110 0001", "if body: feel( )", "else: remember( )", "mirror( mirror )", "wait( )"]


static func knows(id: String) -> bool:
	return id in HERE


static func make(id: String) -> Node3D:
	var n: Node3D = load("res://scripts/vn/EmpressThings.gd").new()
	n.set("kind", id)
	n.call("_build")
	return n


static func _rnd(i: int, k: int) -> float:
	return fposmod(sin(float(i) * 127.1 + float(k) * 311.7) * 43758.5453, 1.0)


## a bound list: boards, pages between them, a gilt rule and a name
func _bound(size: Vector3, at: Vector3, turned: float, words: Array) -> void:
	var one := Node3D.new()
	one.position = at
	one.rotation.y = turned
	add_child(one)
	var board := 0.0016
	_box(Vector3(size.x, board, size.z), Vector3(0, board * 0.5, 0), HIDE.darkened(0.15), Vector3.ZERO, one)
	_box(Vector3(size.x, board, size.z), Vector3(0, size.y - board * 0.5, 0), HIDE, Vector3.ZERO, one)
	_box(Vector3(size.x - 0.007, size.y - board * 2.0, size.z - 0.010), Vector3(0.002, size.y * 0.5, 0), Color(0.80, 0.74, 0.62), Vector3.ZERO, one)
	_box(Vector3(0.0022, size.y, size.z), Vector3(-size.x * 0.5 + 0.0008, size.y * 0.5, 0), HIDE.darkened(0.25), Vector3.ZERO, one)
	if words.is_empty():
		return
	var top := size.y + 0.0004
	for s: Array in [[Vector3(size.x - 0.022, 0.0003, 0.0009), Vector3(0, top, -size.z * 0.5 + 0.012)], [Vector3(size.x - 0.022, 0.0003, 0.0009), Vector3(0, top, size.z * 0.5 - 0.012)], [Vector3(0.0009, 0.0003, size.z - 0.024), Vector3(-size.x * 0.5 + 0.011, top, 0)], [Vector3(0.0009, 0.0003, size.z - 0.024), Vector3(size.x * 0.5 - 0.011, top, 0)]]:
		_box(s[0], s[1], GILT, Vector3.ZERO, one)
	for i in words.size():
		_words(words[i][0], Vector3(0, top + 0.0003, words[i][1]), words[i][2], GILT, words[i][3], 0.0, one, true)


## a padded board: its corners round, its edges rolled over
func _hide(size: Vector3, corner: float, at: Vector3, color: Color, turned := Vector3.ZERO) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rows := []                             # from the middle of the underside, round the edge, to the middle of the top: [how far in from the edge, how high]
	var h := size.y * 0.5
	for r: Vector2 in [Vector2(corner, -h), Vector2(h * 1.1, -h), Vector2(h * 0.35, -h * 0.72), Vector2(0.0, -h * 0.1), Vector2(0.0, h * 0.1), Vector2(h * 0.35, h * 0.72), Vector2(h * 1.1, h), Vector2(corner, h)]:
		var row := []
		for q in 4:
			var mid := Vector2(size.x * 0.5 - corner, size.z * 0.5 - corner) * Vector2(1.0 if q in [0, 3] else -1.0, 1.0 if q < 2 else -1.0)
			for k in 7:
				var d := Vector2.from_angle(PI * 0.5 * (q + k / 6.0)) * (corner - r.x)
				row.append(Vector3(mid.x + d.x, r.y, mid.y + d.y))
		rows.append(row)
	for i in rows.size() - 1:
		for k in 28:
			for v: Vector2i in [Vector2i(0, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(1, 0)]:
				st.set_smooth_group(0)
				st.add_vertex(rows[i + v.x][(k + v.y) % 28])
	for i: int in [0, rows.size() - 1]:
		for k in range(1, 27):
			for v: int in ([0, k + 1, k] if i == 0 else [0, k, k + 1]):
				st.set_smooth_group(0)
				st.add_vertex(rows[i][v])
	st.index()
	st.generate_normals()
	var m := _mat(color, null, 0.55, 0.45)
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return _add(st.commit(), m, at, turned)


## a seam of thread round a board
func _stitched(wide: float, long: float, high: float, color: Color) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s in 4:
		var along := long if s % 2 == 0 else wide
		var n := int(along / 0.0052)
		for i in n:
			var t := (i + 0.5) / n * along - along * 0.5
			for v: Vector2 in [Vector2(-0.0017, -0.00042), Vector2(0.0017, -0.00042), Vector2(0.0017, 0.00042), Vector2(-0.0017, -0.00042), Vector2(0.0017, 0.00042), Vector2(-0.0017, 0.00042)]:
				var off := (wide if s % 2 == 0 else long) * (0.5 if s < 2 else -0.5) + v.y
				st.set_normal(Vector3.UP * signf(high))
				st.add_vertex(Vector3(off, high, t + v.x) if s % 2 == 0 else Vector3(t + v.x, high, off))
	var m := _mat(color, null, 0.8, 0.1)
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	_add(st.commit(), m)


func _build() -> void:
	const SERIF := "res://resources/fonts/Literata-Italic-Variable.ttf"
	var feet := {"wine_lists": [0.18, 0.27], "wine_list": [0.18, 0.27], "check_folder": [0.13, 0.23], "order_pad": [0.10, 0.17], "burgundy": [0.09, 0.09]}
	if feet.has(kind):
		_ground(feet[kind][0], feet[kind][1], 0.7)
	match kind:
		"wine_lists":
			for i in 5:
				_bound(Vector3(0.168, 0.0125, 0.255), Vector3(0.004 * sin(i * 2.1), 0.0127 * i, 0.004 * cos(i * 1.7)), 0.035 * sin(i * 1.9), [["D'Ambrosio's", -0.028, 0.017, SERIF], ["Wines", 0.006, 0.011, SERIF]] if i == 4 else [])
		"wine_list":
			_bound(Vector3(0.168, 0.0125, 0.255), Vector3.ZERO, 0.0, [["D'Ambrosio's", -0.028, 0.017, SERIF], ["Wines", 0.006, 0.011, SERIF]])
		"menus":
			_bound(Vector3(0.205, 0.0060, 0.315), Vector3.ZERO, 0.0, [])
			_bound(Vector3(0.205, 0.0060, 0.315), Vector3(0.007, 0.0064, 0.005), 0.028, [["D'Ambrosio's", -0.035, 0.021, SERIF], ["on the river", 0.004, 0.010, SERIF]])
		"check_folder":
			const LEATHER := Color(0.235, 0.140, 0.105)
			_hide(Vector3(0.128, 0.0036, 0.228), 0.007, Vector3(0, 0.0018, 0), LEATHER)
			_box(Vector3(0.119, 0.0010, 0.216), Vector3(0.003, 0.0041, 0.001), Color(0.82, 0.78, 0.70))
			_box(Vector3(0.074, 0.0005, 0.190), Vector3(0.010, 0.0049, -0.026), Color(0.90, 0.88, 0.82), Vector3(0, 0.02, 0))      # the check looks out at the top
			_hide(Vector3(0.128, 0.0036, 0.228), 0.007, Vector3(0, 0.0072, 0), LEATHER.lightened(0.03), Vector3(0, 0, 0.010))
			_tube([Vector3(-0.0630, 0.0044, -0.1125), Vector3(-0.0635, 0.0044, -0.04), Vector3(-0.0635, 0.0044, 0.04), Vector3(-0.0630, 0.0044, 0.1125)], 0.0042, 0.0042, LEATHER.darkened(0.12), 0.35)
			for side: float in [-1.0, 1.0]:
				_stitched(0.1135, 0.2135, 0.0094 if side > 0.0 else -0.0004, Color(0.56, 0.43, 0.27))
				for x: float in [-1.0, 1.0]:
					for z: float in [-1.0, 1.0]:
						if x > 0.0:                    # brass where it would wear
							_hide(Vector3(0.013, 0.0009, 0.013), 0.004, Vector3(x * 0.0580, 0.0094 if side > 0.0 else -0.0002, z * 0.1080), GILT)
			_words("D'Ambrosio's", Vector3(0, 0.0097, -0.030), 0.013, GILT, SERIF, 0.0, null, true)
			_words("Thank you", Vector3(0, 0.0097, -0.004), 0.009, GILT.darkened(0.10), SERIF, 0.0, null, true)
		"order_pad":
			_box(Vector3(0.088, 0.0016, 0.158), Vector3(0, 0.0008, 0), Color(0.24, 0.20, 0.16))
			for i in 6:
				_box(Vector3(0.086, 0.0011, 0.154), Vector3(0.0006 * sin(i * 2.0), 0.0022 + 0.0012 * i, 0.0008 * cos(i * 1.3)), [Color(0.86, 0.84, 0.74), Color(0.86, 0.76, 0.42), Color(0.84, 0.62, 0.60)][i % 3])
			_box(Vector3(0.088, 0.0100, 0.014), Vector3(0, 0.0050, -0.072), Color(0.18, 0.05, 0.05))
			for i in 9:
				_box(Vector3(0.074, 0.0002, 0.0005), Vector3(0, 0.0089, -0.050 + 0.0135 * i), Color(0.36, 0.46, 0.44, 0.55))
			for i in 3:
				_words(["2 lamb", "1 Burgundy", "T7"][i], Vector3(-0.034, 0.0093, -0.050 + 0.027 * i), 0.012, Color(0.10, 0.11, 0.20, 0.9), HAND)
		"dean_note":
			_box(Vector3(0.105, 0.0006, 0.074), Vector3(0, 0.0005, 0), Color(0.80, 0.76, 0.68))
			_box(Vector3(0.105, 0.0006, 0.074), Vector3(0, 0.0048, 0.0004), Color(0.90, 0.87, 0.79), Vector3(-0.115, 0, 0))
		"dean_note_open":
			_box(Vector3(0.105, 0.0005, 0.074), Vector3(0, 0.0, -0.0368), Color(0.90, 0.87, 0.79), Vector3(0.10, 0, 0))
			_box(Vector3(0.105, 0.0005, 0.074), Vector3(0, 0.0, 0.0368), Color(0.885, 0.85, 0.77), Vector3(-0.10, 0, 0))
			var up := Node3D.new()                 # the writing lies on the two halves, each at its own slant
			up.position = Vector3(0, 0.0006, -0.0368)
			up.rotation.x = 0.10
			add_child(up)
			var low := Node3D.new()
			low.position = Vector3(0, 0.0006, 0.0368)
			low.rotation.x = -0.10
			add_child(low)
			_words("When you're ready.", Vector3(-0.0455, 0, 0.012), 0.0134, Color(0.055, 0.065, 0.15), HAND, 0.0, up)
			_words("555-0142", Vector3(-0.041, 0, -0.004), 0.0145, Color(0.055, 0.065, 0.15), HAND, 0.0, low)
		"burgundy":
			_lathe([[0.0, 0.0], [0.039, 0.001], [0.0405, 0.006], [0.0405, 0.155], [0.036, 0.185], [0.022, 0.215], [0.0145, 0.238], [0.0138, 0.292], [0.0150, 0.293], [0.0150, 0.300], [0.0, 0.300]], null, Color(0.032, 0.040, 0.022, 0.97), true, 0.9)
			_lathe([[0.0410, 0.050], [0.0410, 0.128]], null, Color(0.84, 0.79, 0.66), true, 0.1)
			_lathe([[0.0145, 0.245], [0.0156, 0.246], [0.0156, 0.3005], [0.0, 0.3010]], null, Color(0.22, 0.02, 0.03), true, 0.5)
		"corkscrew":
			_rod(0.0045, 0.0045, 0.095, Vector3(0, 0.030, 0), Color(0.16, 0.08, 0.04), Vector3(0, 0, PI * 0.5))
			_rod(0.0016, 0.0016, 0.030, Vector3(0, 0.014, 0), Color(0.62, 0.62, 0.62))
		"signal_void":
			_void()
		"signal_lines":
			_lines(11, Vector3(0.62, 0.36, 0.16), 0.0135, 0.52)
		"signal_light":
			_parts["lamp"] = _light(Vector3.ZERO, Color(0.30, 1.0, 0.62), 0.42, 0.9)
		"signal_glow":                            # what light there is where Aria stands
			_light(Vector3(-1.25, 0.45, 0.35), Color(0.58, 1.0, 0.80), 2.5, 3.6)
			_light(Vector3(1.2, 0.8, -1.5), Color(0.30, 0.90, 0.62), 2.2, 3.4)


## nothing, in every direction, and lines of code hung in it from near to far
func _void() -> void:
	var b := BoxMesh.new()
	b.size = Vector3(60, 60, 60)
	b.flip_faces = true
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(0.0, 0.004, 0.003)
	_add(b, m)
	for i in 120:
		var far := 0.7 + 15.0 * pow(_rnd(i, 1), 1.4)
		var wide := far * 1.15
		_line(i, Vector3((_rnd(i, 2) - 0.5) * wide * 1.9, (_rnd(i, 3) - 0.5) * wide * 1.15, -far), 0.050 + 0.075 * _rnd(i, 4), 0.92, 0.0)


func _lines(count: int, size: Vector3, tall: float, much: float) -> void:
	for i in count:
		_line(i + 3, Vector3((_rnd(i, 2) - 0.5) * size.x, (float(i) / float(count) - 0.5) * size.y, (_rnd(i, 3) - 0.5) * size.z), tall * (0.8 + 0.5 * _rnd(i, 4)), much, 1.0)


func _line(i: int, at: Vector3, tall: float, much: float, near: float) -> void:
	var l := Label3D.new()
	l.text = LINES[(i * 7) % LINES.size()]
	l.font = load(MONO)
	l.font_size = 64
	l.outline_size = 0
	l.pixel_size = tall / 64.0
	l.shaded = false
	l.double_sided = true
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	l.modulate = Color(GREEN, 0.0)
	l.render_priority = 6
	l.position = at
	l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(l)
	if not _parts.has("lines"):
		_parts["lines"] = []
	(_parts["lines"] as Array).append([l, l.text, i, much, at, near])


func _process(delta: float) -> void:
	super(delta)
	if _parts.has("lamp"):                     # a pulse that never quite repeats
		(_parts["lamp"] as OmniLight3D).light_energy = 0.42 * (0.55 + 0.30 * sin(_t * 1.7) + 0.15 * sin(_t * 4.3 + 1.0))
	for s: Array in _parts.get("lines", []):
		var l: Label3D = s[0]
		var i: int = s[2]
		var long := 5.0 + 4.0 * _rnd(i, 7)
		var at := fposmod(_t / long + _rnd(i, 8), 1.0)                 # comes, letter by letter, stays, goes
		var whole: String = s[1]
		l.text = whole.substr(0, int(ceil(clampf(at * 4.5, 0.0, 1.0) * whole.length())))
		var on := smoothstep(0.0, 0.10, at) * (1.0 - smoothstep(0.72, 1.0, at)) * (0.72 + 0.28 * sin(_t * (2.0 + 3.0 * _rnd(i, 9)) + i))
		var far := 1.0 if float(s[5]) > 0.5 else 1.0 - smoothstep(5.0, 15.5, -(s[4] as Vector3).z) * 0.75
		l.modulate = Color(GREEN.lerp(Color(0.75, 1.0, 0.85), 0.25 * _rnd(i, 10)), on * float(s[3]) * far)
		l.position = (s[4] as Vector3) + Vector3(0.04 * _t * (_rnd(i, 11) - 0.5) * (0.12 if float(s[5]) > 0.5 else 1.0), 0, 0)
