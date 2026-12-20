## LocaleRain — rain on the windows when the scene is raining (2026-12-18).
##
## The Deck: "there needs to be some noise on the rainy windows, simulated
## particle effect rain running down or just a shader effect."
##
## The weather is already authored: `[air:rain]` on a line (resources/audio/
## weather.json) puts rain over every room of the scene, and AudioMgr knows
## which layer the scene asked for (weather_asked()). This gives each window
## pane of a freshly instanced locale (Background3D, after the glass and void
## passes) two quads on the pane's OUTSIDE face, the side away from the room:
##   · BEADS: drops standing on the glass, a bright cap and a dark lower rim
##   · RUNNERS: trails with a drop at the head, scrolling down the pane
## Both are textures drawn here in code (no picture files) on StandardMaterial3D:
## no per-mesh shader (the locale rule). The motion is a small helper's
## _process, like LocaleVoid's shimmer. The helper follows the weather: no
## rain, nothing drawn; rain_light about half; rain most; rain_heavy and
## storm all of it, the runners faster. It fades over two seconds.
## MM_WINDOW_RAIN=0 turns it off (A/B); =1 forces it on in any weather.
##
## A pane: a MeshInstance3D whose name has window / win / pane / glass /
## windshield in it (split at _ and CamelCase) and none of the interior
## glass's words, transparent after LocaleGlass, standing upright, at least
## 0.15 m². The face toward the room's floor centre is the room's side.
class_name LocaleRain
extends RefCounted

const MIN_AREA := 0.15
const TILE_W := 1.5            # metres of glass one texture tile covers: drops 1-3 cm,
const TILE_H := 3.0            # big enough to come through the painter (0.5 m: 1-2 px, erased)
const WORDS: Array[String] = ["window", "win", "pane", "glass", "windshield", "storefront"]
const NOT: Array[String] = ["cabinet", "case", "jug", "cooler", "bottle", "jar", "mirror", "frame",
	"glint", "mull", "mullion", "sill", "trim", "casing", "curtain", "sheer", "blind", "shade", "rod",
	"cup", "mug", "lamp", "light", "bulb", "globe", "vase", "aquarium", "tank", "screen", "tv", "monitor",
	"clock", "display", "counter", "fridge", "oven", "microwave", "partition", "interior", "bath", "shower"]
const LEVELS := {"rain_light": 0.55, "rain": 0.85, "rain_heavy": 1.0, "storm": 1.0}

static var _beads_tex: ImageTexture = null
static var _runs_tex: ImageTexture = null


## Returns the number of panes given rain (drawn only while it rains).
static func apply(root: Node) -> int:
	if root == null or OS.get_environment("MM_WINDOW_RAIN") == "0":
		return 0
	var panes: Array[MeshInstance3D] = []
	for n: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi != null and mi.mesh != null and _is_pane(root, mi):
			panes.append(mi)
	if panes.is_empty():
		return 0
	_make_textures()
	var inside: Vector3 = _room_centre(root)
	var made: int = 0
	var quads: Array[MeshInstance3D] = []
	for mi: MeshInstance3D in panes:
		quads.append_array(_dress(root, mi, inside))
		made += 1
	if quads.is_empty():
		return 0
	var helper := RainHelper.new()
	helper.name = "WindowRain"
	root.add_child(helper)
	helper.setup(quads)
	print("[LocaleRain] %s: %d pane(s)" % [root.name, made])
	return made


static func _words(nm_full: String) -> PackedStringArray:
	# A variant tag ("Ball__school_field_evening", "Old_Buick_Body__cab_tpc")
	# names the scene the prop belongs to, not what it is made of: read
	# only the part before "__" (pass 778: "cab" made a Buick wood).
	var nm: String = nm_full
	var cut: int = nm_full.find("__")
	if cut > 0:
		nm = nm_full.substr(0, cut)
	var out := PackedStringArray()
	var cur: String = ""
	var prev_lower: bool = false
	for i in nm.length():
		var ch: String = nm[i]
		var is_alpha: bool = (ch >= "a" and ch <= "z") or (ch >= "A" and ch <= "Z")
		var is_upper: bool = ch >= "A" and ch <= "Z"
		if not is_alpha:
			if cur != "":
				out.append(cur.to_lower())
			cur = ""
			prev_lower = false
			continue
		if is_upper and prev_lower and cur != "":
			out.append(cur.to_lower())
			cur = ""
		cur += ch
		prev_lower = not is_upper
	if cur != "":
		out.append(cur.to_lower())
	return out


static func _is_pane(root: Node, mi: MeshInstance3D) -> bool:
	var w: PackedStringArray = _words(String(mi.name))
	var hit: bool = false
	for k: String in WORDS:
		if k in w:
			hit = true
			break
	if not hit:
		return false
	for k: String in NOT:
		if k in w:
			return false
	# transparent (LocaleGlass made it so) — an opaque "window" is a frame or a wall
	var transparent: bool = false
	for s in mi.mesh.get_surface_count():
		var bm: BaseMaterial3D = mi.get_active_material(s) as BaseMaterial3D
		if bm != null and bm.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
			transparent = true
	if not transparent:
		return false
	var sz: Vector3 = mi.mesh.get_aabb().size
	var ax: int = _thin_axis(sz)
	var area: float = sz[(ax + 1) % 3] * sz[(ax + 2) % 3]
	if area < MIN_AREA:
		return false
	# upright: the pane's normal lies near the horizontal (a skylight is not a window)
	var normal: Vector3 = Vector3.ZERO
	normal[ax] = 1.0
	var wn: Vector3 = (_xform_to_root(root, mi).basis * normal).normalized()
	return absf(wn.y) < 0.5


static func _thin_axis(sz: Vector3) -> int:
	var ax: int = 0
	if sz.y < sz[ax]:
		ax = 1
	if sz.z < sz[ax]:
		ax = 2
	return ax


## `mi`'s transform in the set root's space (works before the set is in the tree).
static func _xform_to_root(root: Node, mi: Node3D) -> Transform3D:
	var xf: Transform3D = mi.transform
	var p: Node = mi.get_parent()
	while p != null and p != root:
		var p3: Node3D = p as Node3D
		if p3 != null:
			xf = p3.transform * xf
		p = p.get_parent()
	return xf


## Two quads on the pane's outside face: beads (still) and runners (moving).
## Where the room is: the middle of the set's floor parts (a set's origin can
## sit on a wall line: the cabin's is on its south wall, so "away from the
## origin" put the south windows' rain on the room side). The origin when a
## set has no floor part.
static func _room_centre(root: Node) -> Vector3:
	var sum := Vector3.ZERO
	var n: int = 0
	for c: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = c as MeshInstance3D
		if mi == null or mi.mesh == null:
			continue
		var w: PackedStringArray = _words(String(mi.name))
		if not ("floor" in w) or ("far" in w) or ("porch" in w) or ("loft" in w):
			continue
		sum += _xform_to_root(root, mi) * mi.mesh.get_aabb().get_center()
		n += 1
	return sum / float(n) if n > 0 else Vector3.ZERO


static func _dress(root: Node, mi: MeshInstance3D, inside: Vector3 = Vector3.ZERO) -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	var aabb: AABB = mi.mesh.get_aabb()
	var sz: Vector3 = aabb.size
	var ax: int = _thin_axis(sz)
	# v runs along whichever of the face's axes is nearest world-up
	var a1: int = (ax + 1) % 3
	var a2: int = (ax + 2) % 3
	var to_root: Basis = _xform_to_root(root, mi).basis
	var e1: Vector3 = Vector3.ZERO
	e1[a1] = 1.0
	var e2: Vector3 = Vector3.ZERO
	e2[a2] = 1.0
	var v_ax: int = a1 if absf((to_root * e1).normalized().y) >= absf((to_root * e2).normalized().y) else a2
	var u_ax: int = a2 if v_ax == a1 else a1
	var centre: Vector3 = aabb.get_center()
	var normal: Vector3 = Vector3.ZERO
	normal[ax] = 1.0
	# the room's side faces the room's centre: the rain goes on the other face
	var origin_local: Vector3 = _xform_to_root(root, mi).affine_inverse() * inside
	if (origin_local - centre)[ax] > 0.0:
		normal[ax] = -1.0       # outward is away from the origin
	var x := Vector3.ZERO
	x[u_ax] = 1.0
	var y := Vector3.ZERO
	y[v_ax] = 1.0
	if (to_root * y).y < 0.0:
		y = -y                  # the texture's top at the top of the window
	var basis := Basis(x, y, normal)
	var w: float = sz[u_ax]
	var h: float = sz[v_ax]
	for layer in 2:
		var q := QuadMesh.new()
		q.size = Vector2(w, h)
		var qi := MeshInstance3D.new()
		qi.name = "WindowRain_%s_%s" % [String(mi.name), "Beads" if layer == 0 else "Runs"]
		qi.mesh = q
		qi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		qi.add_to_group("no_surface_kit")
		qi.transform = Transform3D(basis, centre + normal * (sz[ax] * 0.5 + 0.004 + 0.002 * layer))
		var m := StandardMaterial3D.new()
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.albedo_texture = _beads_tex if layer == 0 else _runs_tex
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		m.uv1_scale = Vector3(maxf(w / TILE_W, 0.2), maxf(h / TILE_H, 0.2), 1.0)
		# each pane its own drops: the tile starts somewhere else on every window
		var rng := RandomNumberGenerator.new()
		rng.seed = hash(String(mi.name)) + layer
		m.uv1_offset = Vector3(rng.randf(), rng.randf(), 0.0)
		m.albedo_color = Color(1, 1, 1, 0.0)        # the helper fades it in
		qi.material_override = m
		qi.visible = false
		mi.add_child(qi)
		if OS.get_environment("MM_RAIN_DEBUG") == "1":
			print("[LocaleRain] %s: pane %s size %.2fx%.2f normal %s at %s" % [qi.name, String(mi.name), w, h,
				str(_xform_to_root(root, mi).basis * normal), str(_xform_to_root(root, mi) * qi.transform.origin)])
		out.append(qi)
	return out


## The drops, drawn once: RGBA, the colour a cool grey-white, the alpha the drop.
static func _make_textures() -> void:
	if _beads_tex != null:
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 7311
	# BEADS: drops standing on the glass, 2-7 px radius on a 256 x 512 tile
	var b := Image.create(256, 512, false, Image.FORMAT_RGBA8)
	b.fill(Color(0, 0, 0, 0))
	for i in 520:
		var r: float = lerpf(1.6, 5.5, pow(rng.randf(), 2.4))
		_drop(b, rng.randf() * 256.0, rng.randf() * 512.0, r, r * lerpf(1.0, 1.35, rng.randf()))
	b.generate_mipmaps()
	_beads_tex = ImageTexture.create_from_image(b)
	# RUNNERS: a drop at the head and a thinning, wandering trail above it
	var t := Image.create(256, 512, false, Image.FORMAT_RGBA8)
	t.fill(Color(0, 0, 0, 0))
	# THE FILM: at a distance wet glass reads as a faint sheen run with vertical
	# streaks; the drops are the near detail
	for x in 256:
		var col_a: float = 0.05 + 0.07 * pow(rng.randf(), 3.0)
		for y in 512:
			_blend(t, x, y, Color(0.82, 0.88, 0.95, col_a * (0.7 + 0.3 * sin(y * 0.02 + x))))
	for i in 26:
		var x0: float = rng.randf() * 256.0
		var head_y: float = rng.randf() * 512.0
		var length: float = lerpf(90.0, 300.0, rng.randf())
		var wob: float = rng.randf() * 6.28
		var width: float = lerpf(1.0, 1.9, rng.randf())
		var y: float = 0.0
		while y < length:
			var yy: float = head_y - y
			var xx: float = x0 + sin(wob + y * 0.045) * 3.0 + sin(wob * 2.0 + y * 0.13) * 1.2
			var fade: float = 1.0 - y / length
			_dab(t, xx, yy, width * (0.55 + 0.45 * fade), 0.30 * fade + 0.06)
			y += 1.0
		_drop(t, x0 + sin(wob) * 3.0, head_y + 2.0, width * 2.4, width * 2.9)
	t.generate_mipmaps()
	_runs_tex = ImageTexture.create_from_image(t)


## One drop: a dark lower rim (the glass refracting the darker ground) and a
## bright cap where it catches the sky, its body nearly clear.
static func _drop(img: Image, cx: float, cy: float, rx: float, ry: float) -> void:
	for dy in range(int(-ry) - 1, int(ry) + 2):
		for dx in range(int(-rx) - 1, int(rx) + 2):
			var nx: float = dx / rx
			var ny: float = dy / ry
			var d: float = nx * nx + ny * ny
			if d > 1.0:
				continue
			var edge: float = smoothstep(0.45, 1.0, d)
			var lit: float = clampf(-ny * 0.9 + 0.1, 0.0, 1.0)
			var shade: float = lerpf(0.30, 1.0, lit)
			var a: float = 0.12 + 0.48 * edge
			if ny < -0.35 and absf(nx) < 0.45:
				shade = 1.0
				a = maxf(a, 0.85 * (1.0 - d))      # the highlight
			_blend(img, int(cx) + dx, int(cy) + dy, Color(0.78 * shade + 0.1, 0.84 * shade + 0.1, 0.92 * shade + 0.08, a))


## A soft round dab of trail.
static func _dab(img: Image, cx: float, cy: float, r: float, a: float) -> void:
	for dy in range(int(-r) - 1, int(r) + 2):
		for dx in range(int(-r) - 1, int(r) + 2):
			var d: float = sqrt(float(dx * dx + dy * dy)) / r
			if d > 1.0:
				continue
			var k: float = a * (1.0 - d * d)
			_blend(img, int(cx) + dx, int(cy) + dy, Color(0.80, 0.86, 0.94, k))


## Alpha-over, wrapping at the tile's edges so it repeats without seams.
static func _blend(img: Image, x: int, y: int, c: Color) -> void:
	var px: int = posmod(x, img.get_width())
	var py: int = posmod(y, img.get_height())
	var o: Color = img.get_pixel(px, py)
	var a: float = c.a + o.a * (1.0 - c.a)
	if a <= 0.0001:
		return
	var rgb: Color = (Color(c.r, c.g, c.b) * c.a + Color(o.r, o.g, o.b) * o.a * (1.0 - c.a)) / a
	img.set_pixel(px, py, Color(rgb.r, rgb.g, rgb.b, a))


## The motion and the weather: the runners scroll down, everything fades with
## the rain the scene asked for.
class RainHelper extends Node:
	var _quads: Array[MeshInstance3D] = []
	var _level: float = 0.0
	var _target: float = 0.0
	var _speed: float = 0.10
	var _poll: float = 0.0
	var _first: bool = true

	func setup(quads: Array[MeshInstance3D]) -> void:
		_quads = quads
		_apply()

	func _read_weather() -> void:
		var force: String = OS.get_environment("MM_WINDOW_RAIN")
		if force == "1":
			_target = 0.85
			_speed = 0.10
			return
		var am: Node = get_node_or_null("/root/AudioMgr")
		var air: String = ""
		if am != null and am.has_method("weather_asked"):
			air = String(am.call("weather_asked"))
		_target = float(LEVELS.get(air, 0.0))
		_speed = 0.16 if (air == "rain_heavy" or air == "storm") else (0.06 if air == "rain_light" else 0.10)

	func _process(delta: float) -> void:
		_poll -= delta
		if _poll <= 0.0:
			_poll = 0.5
			_read_weather()
			if _first:
				_first = false
				_level = _target    # a scene that opens in the rain opens with it on the glass
		_level = move_toward(_level, _target, delta * 0.5)   # two seconds, end to end
		_apply()
		if _level <= 0.0:
			return
		for qi: MeshInstance3D in _quads:
			if not is_instance_valid(qi) or not qi.name.ends_with("_Runs"):
				continue
			var m: StandardMaterial3D = qi.material_override as StandardMaterial3D
			if m != null:
				m.uv1_offset.y = fposmod(m.uv1_offset.y - _speed * delta, 1.0)

	func _apply() -> void:
		for qi: MeshInstance3D in _quads:
			if not is_instance_valid(qi):
				continue
			qi.visible = _level > 0.001
			var m: StandardMaterial3D = qi.material_override as StandardMaterial3D
			if m != null:
				m.albedo_color.a = _level
