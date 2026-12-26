extends Node3D
## PaintedRoom — a room shown one of Andy's paintings at a time, each from the
## spot it was painted from, taken apart into standing layers so that the camera
## can move a little (draft 1, 2026-12-25). tools/splat/lay_room.py makes
## assets/3d/splats/PLACE.PICTURE.room.bin from the paintings on this machine;
## nothing of it is in the repo.
##
##   there(place, picture) -> bool
##   load_picture(place, picture) -> bool
##   lens          {"position", "rotation", "fov"}: the painter's own
##   aim(at, close)   the same lens turned to a spot of the painting and drawn nearer
##   clock         seconds; whoever films it may drive it
const SHEET := preload("res://assets/shaders/painted_room.gdshader")
const RELIEF := preload("res://assets/shaders/painted_room_relief.gdshader")
const RAIN := preload("res://assets/shaders/painted_room_rain.gdshader")
const NEAR := preload("res://assets/shaders/painted_room_depth.gdshader")
const DEEP := preload("res://assets/shaders/painted_room_deep.gdshader")
const DUST := preload("res://assets/shaders/painted_dust.gdshader")
const PaintedSet := preload("res://scripts/vn/PaintedSet.gd")
const WHERE := "res://assets/3d/splats/"
const TYPE := ["res://resources/fonts/Literata-Variable.ttf", "res://resources/fonts/Literata-Italic-Variable.ttf"]
const INK := Color(0.055, 0.04, 0.03, 0.88)

var place := ""
var picture := ""
var lens := {}
var move := {}                            # {"by": [right, up, forward] in metres, "secs":}
var close := 1.0                          # how much nearer the lens is drawn, so that the move never sees past the edge
var layers := {}                          # name -> MeshInstance3D
var tint := Vector3.ONE:
	set(v):
		tint = v
		for m in _mats:
			m.set_shader_parameter("tint", v)
var clock := 0.0:
	set(v):
		clock = v
		for m in _mats:
			m.set_shader_parameter("clock", v)
		_waver()
var _mats: Array[ShaderMaterial] = []


static func there(a_place: String, a_picture: String) -> bool:
	return FileAccess.file_exists("%s%s.%s.room.bin" % [WHERE, a_place, a_picture])


## the slow half, which any thread may do ahead of time
static func unpack(a_place: String, a_picture: String) -> Dictionary:
	var h: Dictionary = PaintedSet._read("%s%s.%s.room.bin" % [WHERE, a_place, a_picture])
	if h.is_empty():
		return h
	for i in int(h["sheets"]):
		h["sheet%d" % i] = PaintedSet._picture(h["sheet%d" % i], true)
	for i in int(h["masks"]):
		var im := Image.new()
		im.load_png_from_buffer(h["mask%d" % i])
		im.convert(Image.FORMAT_RGB8)
		im.generate_mipmaps()
		h["mask%d" % i] = im
	if h.has("deep0"):
		var im := Image.new()
		im.load_png_from_buffer(h["deep0"])
		im.convert(Image.FORMAT_RG8)
		h["deep0"] = im
	if h.has("deep1"):
		var im := Image.new()
		im.load_png_from_buffer(h["deep1"])
		im.convert(Image.FORMAT_RG8)
		h["deep1"] = im
	if h.has("nearby"):
		var im := Image.new()
		im.load_png_from_buffer(h["nearby"])
		im.convert(Image.FORMAT_RG8)
		h["nearby"] = im
	if h.has("deep2"):
		var im := Image.new()
		im.load_png_from_buffer(h["deep2"])
		im.convert(Image.FORMAT_RG8)
		h["deep2"] = im
	return h


func load_picture(a_place: String, a_picture: String, h := {}) -> bool:
	if h.is_empty():
		h = unpack(a_place, a_picture)
	if h.is_empty():
		return false
	place = a_place
	picture = a_picture
	var c: Array = h["cam"]
	lens = {"position": Vector3(c[0], c[1], c[2]), "rotation": Vector3(c[3], c[4], c[6]), "fov": float(c[5])}
	move = h["move"] if h.get("move") is Dictionary else {}
	close = float(h.get("close", 1.0))
	var sheets: Array[Texture2D] = []
	for i in int(h["sheets"]):
		sheets.append(ImageTexture.create_from_image(h["sheet%d" % i]))
	var masks: Array[Texture2D] = []
	for i in int(h["masks"]):
		masks.append(ImageTexture.create_from_image(h["mask%d" % i]))
	var turned := Basis.from_euler(lens["rotation"])
	var tall := tan(deg_to_rad(lens["fov"]) * 0.5)
	var wide := tall * float(h["size"][0]) / float(h["size"][1])
	var order := 0
	for l: Dictionary in h["layers"]:
		var relief: bool = h.has("deep1") and String(l["name"]) == "far"
		var m := _material(RELIEF if relief else SHEET, turned, wide, tall, sheets[int(l["sheet"])])
		if relief:
			m.set_shader_parameter("deep_behind", ImageTexture.create_from_image(h["deep1"]))
			m.set_shader_parameter("sheet_behind", sheets[1])
			m.set_shader_parameter("nearest", float(h.get("nearest", 9.0)))
			m.set_shader_parameter("nearby", ImageTexture.create_from_image(h["nearby"]))
			if h.has("deep2"):
				m.set_shader_parameter("deep_third", ImageTexture.create_from_image(h["deep2"]))
				m.set_shader_parameter("sheet_third", sheets[2])
				m.set_shader_parameter("thirds", true)
		if int(l["mask"]) >= 0:
			_channel(m, "mask", "channel", masks, int(l["mask"]))
		if l["name"] == "far" and h.get("river") != null:
			_channel(m, "wet_mask", "wet_channel", masks, int(h["river"][0]))
			m.set_shader_parameter("level", float(h["river"][1]))
		m.render_priority = -100 + order
		order += 1
		layers[l["name"]] = _stand(h["at_" + l["name"]], h["ix_" + l["name"]], m)
		_measure(l["name"], m)
		if l.has("hinge"):
			_hinge[l["name"]] = [_vec(l["hinge"][0]), _vec(l["hinge"][1])]
		if l["name"] == "hall":
			layers["hall"].visible = false
		if l["name"] not in ["far", "room", "deck", "hall"]:
			_solid[l["name"]] = [layers[l["name"]], int(l["mask"]), masks]
		if h.has("deep0"):
			_deep = ImageTexture.create_from_image(h["deep0"])
			m.set_shader_parameter("deep", _deep)
			if relief:                           # it says itself how far it is
				_deep = null
		if (l["name"] == "room" or h.has("deep0")) and h.has("at_glass") and h.get("rain", 0.0) > 0.0:
			var r := _material(RAIN, turned, wide, tall, sheets[int(h["layers"][0]["sheet"])])
			_channel(r, "mask", "channel", masks, int(h["glass"]))
			r.set_shader_parameter("much", float(h["rain"]))
			r.render_priority = -100 + order
			order += 1
			layers["rain"] = _stand(h["at_glass"], h["ix_glass"], r)
	if h.get("print") is Dictionary and layers.has(h["print"]["on"]):
		_printed(h["print"], -100 + order)
	return true


var _hinge := {}                          # a door's leaf -> the two ends of its hinge

func _vec(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


## a door stands so far open, degrees; behind it there is a passage only while it does
func swing(what: String, deg: float) -> void:
	if not _hinge.has(what):
		return
	var a: Vector3 = _hinge[what][0]
	var up := (a - (_hinge[what][1] as Vector3)).normalized()
	(layers[what] as Node3D).transform = Transform3D(Basis.IDENTITY, a) * Transform3D(Basis(up, deg_to_rad(deg)), Vector3.ZERO) * Transform3D(Basis.IDENTITY, -a)
	if layers.has("hall"):
		(layers["hall"] as Node3D).visible = absf(deg) > 0.3


## what is printed on a card, in the game's own type: sharp however near the lens comes
func _printed(p: Dictionary, order: int) -> void:
	var c: Array[Vector3] = []
	for v: Array in p["corners"]:
		c.append(Vector3(v[0], v[1], v[2]))
	var x := ((c[1] - c[0]) + (c[2] - c[3])).normalized()
	var down := ((c[3] - c[0]) + (c[2] - c[1])) * 0.5
	var y := (-down - x * (-down).dot(x)).normalized()
	var tall := (c[0].distance_to(c[1]) + c[3].distance_to(c[2])) * 0.5 * 0.57      # a card's own shape; as the painter drew it, it may be longer one way
	y *= down.length() / tall
	for l: Array in p["lines"]:
		var t := Label3D.new()
		t.text = String(l[0])
		t.font = load(TYPE[int(l[3])]) as Font
		t.font_size = 96
		t.outline_size = 0
		t.pixel_size = tall * float(l[1]) / 96.0
		t.modulate = INK
		t.shaded = false
		t.double_sided = true
		t.no_depth_test = true
		t.render_priority = order
		t.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		t.transform = Transform3D(Basis(x, y, x.cross(y).normalized()), (c[0] + c[1]) * 0.5 + down * float(l[2]))
		(layers[p["on"]] as Node3D).add_child(t)


func _material(shader: Shader, turned: Basis, wide: float, tall: float, sheet: Texture2D) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = shader
	m.set_shader_parameter("sheet", sheet)
	m.set_shader_parameter("eye", lens["position"])
	m.set_shader_parameter("across", turned.x / wide)
	m.set_shader_parameter("above", turned.y / tall)
	m.set_shader_parameter("back", turned.z)
	_mats.append(m)
	return m


func _channel(m: ShaderMaterial, what: String, which: String, masks: Array[Texture2D], i: int) -> void:
	m.set_shader_parameter(what, masks[i / 3])
	m.set_shader_parameter(which, Vector3(float(i % 3 == 0), float(i % 3 == 1), float(i % 3 == 2)))


func _stand(at: PackedByteArray, ix: PackedByteArray, m: ShaderMaterial) -> MeshInstance3D:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = at.to_vector3_array()
	a[Mesh.ARRAY_INDEX] = ix.to_int32_array()
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = m
	mi.extra_cull_margin = 200.0
	add_child(mi)
	return mi


## the painter's lens turned to a spot of the painting (0 to 1 each way) and `near` times nearer: still the painting, only a
## piece of it. Where that would look past the painting's edge it turns back until it does not.
func aim(at := Vector2(0.5, 0.5), near := 1.0) -> Dictionary:
	var tall := tan(deg_to_rad(lens["fov"]) * 0.5)
	var wide := tall * 16.0 / 9.0
	var b := Basis.from_euler(lens["rotation"])
	var turned := b
	for i in 8:
		var to := (b * Vector3((at.x - 0.5) * 2.0 * wide, (0.5 - at.y) * 2.0 * tall, -1.0)).normalized()
		var side := to.cross(b.y).normalized()
		turned = Basis(side, side.cross(to), -to)
		var lo := Vector2.ONE
		var hi := Vector2.ZERO
		for k: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			var d := b.inverse() * (turned * Vector3(k.x * wide / near, k.y * tall / near, -1.0))
			var uv := Vector2(0.5 - d.x / d.z / wide * 0.5, 0.5 + d.y / d.z / tall * 0.5)
			lo = lo.min(uv)
			hi = hi.max(uv)
		var back := Vector2(maxf(0.0, -lo.x) - maxf(0.0, hi.x - 1.0), maxf(0.0, -lo.y) - maxf(0.0, hi.y - 1.0))
		if back.length() < 0.0005 or near < 1.02:
			break
		at += back
	return {"position": lens["position"], "rotation": turned.get_euler(), "fov": rad_to_deg(2.0 * atan(tall / near))}


## somebody else's clock (a stage's, a film's): this one stands
var led := false

func _process(d: float) -> void:
	if visible and not led:
		clock += d
	_sing(d)


# ── people in it (SplatStage.gd) ────────────────────────────────
var _solid := {}                          # layer -> [its card, which mask, the masks]: what a person can stand behind
var _far := {}                            # layer -> [its material, how far from the lens, metres]

func _measure(name_: String, m: ShaderMaterial) -> void:
	var b := Basis.from_euler(lens["rotation"])
	var all: PackedVector3Array = ((layers[name_] as MeshInstance3D).mesh as ArrayMesh).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var d := []
	for i in range(0, all.size(), maxi(1, all.size() / 200)):
		d.append(-(all[i] - (lens["position"] as Vector3)).dot(b.z))
	d.sort()
	_far[name_] = [m, float(d[d.size() * (3 if name_ == "room" else 2) / 4])]


var _deep: Texture2D                      # how far every spot is, where one sheet holds the whole room

## the desk, the lamp, the chair stand in the way of whoever is behind them
func let_people_in() -> void:
	if _deep != null:
		var m := _material(DEEP, Basis.from_euler(lens["rotation"]), tan(deg_to_rad(lens["fov"]) * 0.5) * 16.0 / 9.0, tan(deg_to_rad(lens["fov"]) * 0.5), null)
		m.set_shader_parameter("deep", _deep)
		m.render_priority = 0
		var mi := MeshInstance3D.new()
		mi.mesh = (layers["far"] as MeshInstance3D).mesh
		mi.material_override = m
		mi.extra_cull_margin = 200.0
		(layers["far"] as Node3D).add_child(mi)
		_deep = null
	if _solid.is_empty():
		return
	var b := Basis.from_euler(lens["rotation"])
	var tall := tan(deg_to_rad(lens["fov"]) * 0.5)
	for n: String in _solid:
		var card: MeshInstance3D = _solid[n][0]
		var m := ShaderMaterial.new()
		m.shader = NEAR
		m.set_shader_parameter("eye", lens["position"])
		m.set_shader_parameter("across", b.x / (tall * 16.0 / 9.0))
		m.set_shader_parameter("above", b.y / tall)
		m.set_shader_parameter("back", b.z)
		if int(_solid[n][1]) >= 0:
			_channel(m, "mask", "channel", _solid[n][2], int(_solid[n][1]))
		m.render_priority = 0
		var mi := MeshInstance3D.new()
		mi.mesh = card.mesh
		mi.material_override = m
		mi.extra_cull_margin = 200.0
		card.add_child(mi)
	_solid.clear()


## the lens set to something `far` metres away; `wide`: how open it is (0: everything sharp)
func focus(far: float, wide: float) -> void:
	for n: String in _far:
		if n == "far" and layers.size() <= 2:      # one sheet, true distances
			(_far[n][0] as ShaderMaterial).set_shader_parameter("focal", maxf(far, 0.2))
			(_far[n][0] as ShaderMaterial).set_shader_parameter("open_wide", wide)
			continue
		(_far[n][0] as ShaderMaterial).set_shader_parameter("soft", clampf(absf(1.0 / maxf(far, 0.2) - 1.0 / maxf(float(_far[n][1]), 0.2)) * wide, 0.0, 0.03))


# ── lamps ───────────────────────────────────────────────────────
# Andy, 2026-12-25: "maybe a bit more light hum and flicker, dust motes." An old
# boat's wiring: the desk lamp mostly holds and now and then drops for a moment,
# the shades on the wall breathe, the candles downstairs never stand still. All
# of it by the clock, so a film and the game do the same.
var lamps: Array = []                     # [{"uv": [across, down], "at": [x, y, z], "kind": "desk", "wall" or "dine"}]
var stirred := 1.0                        # 0: they stand still
var _dust_cards: MultiMeshInstance3D
var _hum := AudioStreamPlayer.new()
const WIDE := {"desk": 0.30, "wall": 0.20, "dine": 0.10}


func light_up(all: Array, dust := true) -> void:
	lamps = all
	if dust and not lamps.filter(func(l: Dictionary) -> bool: return l["kind"] != "dine").is_empty():
		_raise_dust()
	if not lamps.is_empty() and _hum.get_parent() == null:
		_hum.stream = hum()
		_hum.volume_db = -80.0
		add_child(_hum)


static func _grain(i: int, k: int) -> float:
	return fposmod(sin(float(i) * 127.1 + float(k) * 311.7) * 43758.5453, 1.0)


## how far lamp number i is from its usual light at this moment: 0 is just as painted
static func wavers(kind: String, i: int, t: float) -> float:
	var slow := sin(t * 0.71 + i * 2.1) * 0.5 + sin(t * 1.93 + i * 4.7) * 0.3 + sin(t * 4.1 + i * 1.3) * 0.2
	if kind == "dine":                     # candle bulbs and candles
		return 0.10 * slow + 0.07 * sin(t * 9.0 + sin(t * 2.3 + i) * 3.0 + i * 5.0) * (0.5 + 0.5 * sin(t * 0.37 + i * 3.0))
	var out := 0.025 * slow
	var every := 6.5 if kind == "desk" else 9.0       # in some of these stretches it drops, in others it doesn't
	var n := int(floor((t + i * 3.7) / every))
	if _grain(n, i + 11) < 0.62:
		var into := fposmod(t + i * 3.7, every) - every * (0.15 + 0.6 * _grain(n, i + 23))
		var deep := lerpf(0.10, 0.30 if kind == "desk" else 0.22, _grain(n, i + 5))
		for k in 1 + int(_grain(n, i + 7) * 2.9):       # once, twice, three times in quick succession, the first the deepest
			var a := into - k * (0.11 + 0.10 * _grain(n + k, i))
			if a > 0.0 and a < 0.5:
				out -= deep / float(k + 1) * exp(-a * 13.0) * minf(a / 0.018, 1.0)
	return out


func _waver() -> void:
	if lamps.is_empty():
		return
	var g: Array[Vector4] = []
	var lit: Array[float] = []
	for i in mini(lamps.size(), 8):
		var l: Dictionary = lamps[i]
		g.append(Vector4(l["uv"][0], l["uv"][1], float(l.get("wide", WIDE[l["kind"]])), wavers(l["kind"], i, clock) * stirred))
		if l["kind"] != "dine" and lit.size() < 4:
			lit.append((1.0 if l["kind"] == "desk" else 0.7) * (1.0 + wavers(l["kind"], i, clock)))
	var n := g.size()
	g.resize(8)
	for m in _mats:
		m.set_shader_parameter("glow", g)
		m.set_shader_parameter("glows", n)
	if _dust_cards != null:
		var dm := _dust_cards.material_override as ShaderMaterial
		lit.resize(4)
		dm.set_shader_parameter("level", lit)
		dm.set_shader_parameter("clock", clock)


func _raise_dust() -> void:
	var low := Vector3.ONE * 1e9
	var high := Vector3.ONE * -1e9
	var at: Array[Vector4] = []
	for l: Dictionary in lamps:
		if l["kind"] == "dine" or at.size() >= 4:
			continue
		var p := Vector3(l["at"][0], l["at"][1], l["at"][2])
		var r := 1.05 if l["kind"] == "desk" else 0.8
		at.append(Vector4(p.x, p.y, p.z, r))
		low = low.min(p - Vector3(r, 0.75, r) * 1.3)
		high = high.max(p + Vector3(r, 0.7, r) * 1.3)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = QuadMesh.new()
	var wide := high - low
	mm.instance_count = clampi(int(wide.x * wide.y * wide.z * 34.0), 120, 900)
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	for i in mm.instance_count:
		mm.set_instance_transform(i, Transform3D())
		mm.set_instance_custom_data(i, Color(dice.randf(), dice.randf(), dice.randf(), dice.randf()))
	_dust_cards = MultiMeshInstance3D.new()
	_dust_cards.multimesh = mm
	var m := ShaderMaterial.new()
	m.shader = DUST
	m.set_shader_parameter("low", low)
	m.set_shader_parameter("high", high)
	m.set_shader_parameter("lamps", at.size())
	at.resize(4)
	m.set_shader_parameter("lamp", at)
	m.render_priority = 1
	_dust_cards.material_override = m
	_dust_cards.extra_cull_margin = 200.0
	add_child(_dust_cards)


## sixty turns a second in old iron: made here, no recording
static var _hum_made: AudioStreamWAV
static func hum() -> AudioStreamWAV:
	if _hum_made != null:
		return _hum_made
	var rate := 11025
	var n := rate * 2                       # every part of it fits two seconds a whole number of times: no seam
	var b := PackedByteArray()
	b.resize(n * 2)
	for i in n:
		var t := float(i) / rate
		var v := 0.0
		for h: Array in [[60.0, 0.30], [120.0, 0.50], [180.0, 0.10], [240.0, 0.17], [360.0, 0.08], [480.0, 0.035], [600.0, 0.02]]:
			v += sin(TAU * float(h[0]) * t + float(h[0])) * float(h[1])
		v *= 0.62 * (1.0 + 0.10 * sin(TAU * 0.5 * t) + 0.06 * sin(TAU * 1.5 * t + 1.0))
		b.encode_s16(i * 2, int(clampf(v, -1.0, 1.0) * 20000.0))
	_hum_made = AudioStreamWAV.new()
	_hum_made.format = AudioStreamWAV.FORMAT_16_BITS
	_hum_made.mix_rate = rate
	_hum_made.data = b
	_hum_made.loop_mode = AudioStreamWAV.LOOP_FORWARD
	_hum_made.loop_end = n
	return _hum_made


## how loud the lamps hum here (decibels), dropping with the lamp
var hum_db := -37.0

func _sing(d: float) -> void:
	if _hum.get_parent() == null:
		return
	var on := is_visible_in_tree()
	if on and not _hum.playing:
		_hum.play(fposmod(clock, 2.0))
	var to := hum_db + (wavers(lamps[0]["kind"], 0, clock) * 14.0) if on else -80.0
	_hum.volume_db = move_toward(_hum.volume_db, to, d * 90.0)
	if not on and _hum.playing and _hum.volume_db < -75.0:
		_hum.stop()
