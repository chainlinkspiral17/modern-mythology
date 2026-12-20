## LocaleWater — the water moves (2026-12-19).
##
## The user: "keep going, add the water ripple next." By area the biggest bare
## surface left after the surface kit's draft 6 was water: Graustark's bayou
## and drainage canal, the rivers and creeks, the sea at the coast, the ponds,
## tide pools, puddles and swimming pools. Each was one flat colour, still.
##
## When a set loads (Background3D, after the glass, void and rain passes) every
## water part keeps the builder's colour and transparency and gains:
##   · RIPPLES: a normal map of a few crossing wave trains, so the sky and the
##     lights glint off it (the roughness drops to wet)
##   · SWELL: the same wave field as a soft light-and-dark pattern, multiplied
##     in through the detail slot at a larger scale
## Both are drawn here in code from one tileable wave field (whole-number wave
## vectors, so a tile repeats without a seam), on StandardMaterial3D with
## world triplanar UVs: no per-mesh shader (the locale rule). A helper's
## _process drifts the two layers in different directions, so their
## interference moves like water; while the scene is raining
## (AudioMgr.weather_asked()) it runs faster and choppier.
## The tile is sized to each body of water (a tenth of its long side, 2-32 m),
## so its waves stay a few pixels tall at the range it is seen from; at a fixed
## 4 m the sea's came out under a pixel and the painter erased them.
## The reflection carries the ripple: a lake reflects a smooth sky, so slopes
## alone barely show, and the swell's albedo is outshone by that reflection. A
## roughness map from the same waves (glossy crests, matte troughs) breaks the
## reflection into moving bands; that is what reads as water.
## While it rains, puddles, pools, ponds and creeks (tiles up to 8 m) show rain
## RINGS: eight baked normal frames (godot/tools/water_rings_bake.py) cycled in
## the detail slot. MM_WATER=0 turns it off (A/B); MM_WATER_DEBUG=1 prints each
## dressed part; MM_WATER_RAIN=1 forces the rain state.
class_name LocaleWater
extends RefCounted

const WORDS: Array[String] = ["water", "river", "bayou", "canal", "sea", "ocean", "lake", "pond", "creek",
	"stream", "swamp", "marsh", "tide", "tidepool", "puddle", "surf", "harbor", "harbour", "inlet",
	"estuary", "lagoon", "slough", "brook", "reservoir"]
const NOT: Array[String] = ["glass", "bottle", "jug", "cooler", "heater", "tower", "tank", "bowl", "case",
	"cup", "mug", "kettle", "pitcher", "sign", "label", "text", "credit", "tables", "vitals", "stack",
	"floor", "bed", "bank", "bottom", "sun", "gleam", "glint", "rock", "stone", "bird", "boat", "dock",
	"pier", "bridge", "post", "pipe", "meter", "hose", "bucket", "can", "fountain", "photo", "print",
	"poster", "mural", "card", "lamp", "light", "rail", "ring", "leg", "footing", "riser", "catwalk",
	"brace", "rod", "strut", "finial", "shore", "beach", "sand", "grass", "reed", "plant", "tree",
	# the river's road, window, skiff and cattails; the pond's bench, duck and path;
	# a glass of water by the bed, a dispenser, a dog's bowl, a painting of water
	"road", "rd", "asphalt", "dash", "sidewalk", "window", "frame", "mullion", "mullionh", "mullionv",
	"skiff", "hull", "oar", "bench", "cattail", "head", "stem", "driftwood", "fallen", "log", "root",
	"lily", "pad", "quay", "fender", "wall", "cap", "state", "plate", "line", "underglow", "wharf",
	"riprap", "beacon", "seat", "back", "bush", "duck", "path", "reeds", "fence", "pole", "top",
	"bluff", "star", "haze", "trail", "drip", "endcap", "bedside", "nightstand", "stock", "dispenser",
	"spout", "air", "valve", "body", "header", "coffee", "pot", "mill", "wheel", "dog", "squeegee",
	"streak", "canvas", "glow", "moon", "moonpath", "sky", "husk", "sink", "fall", "piling", "rv",
	"cypress", "farcypress", "crown", "pine", "cedar", "oak", "palm", "willow", "sitka"]
const TILE_M := 4.0             # the default ripple tile; _tile_for sizes it to each body (2-32 m)
const SWELL_X := 1.0            # the swell layer's tile, as a multiple of the ripples'

static var _normal_tex: ImageTexture = null
static var _swell_tex: ImageTexture = null
static var _rough_tex: ImageTexture = null    # glossy crests, matte troughs: the ripple in the reflection
static var _ring_frames: Array[Texture2D] = []   # rain rings (godot/tools/water_rings_bake.py), loaded on first rain
const RINGS_DIR := "res://assets/textures/water/"
const RING_FPS := 12.0
const RING_TILE_MAX := 8.0      # rings on puddles, pools, ponds, creeks; the sea and the bayou keep their waves


static func apply(root: Node) -> int:
	if root == null or OS.get_environment("MM_WATER") == "0":
		return 0
	var mats: Array[StandardMaterial3D] = []
	var cache: Dictionary = {}           # what the source LOOKS like -> water material
	var n: int = 0
	for c: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = c as MeshInstance3D
		if mi == null or mi.mesh == null or not _is_water(String(mi.name)):
			continue
		var did: bool = false
		for si in mi.mesh.get_surface_count():
			var src: Material = mi.get_active_material(si)
			var sm: StandardMaterial3D = src as StandardMaterial3D
			if src != null and sm == null:
				continue                  # a shader material is somebody's on purpose
			if sm != null and (sm.albedo_texture != null or sm.emission_enabled
					or sm.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED):
				continue                  # a glint, a picture, a void
			# keyed on the look, not the instance: the glTF importer gives every part
			# its own copy of the same material (Grunion's 172 surf strips were 172)
			var has_color: bool = (mi.mesh.surface_get_format(si) & Mesh.ARRAY_FORMAT_COLOR) != 0
			# the waves are sized to the water: a puddle's 2 m tile, a bay's or the
			# sea's up to 32 m (a 4 m tile on the sea came out under a pixel at
			# range and the painter erased it)
			var tile: float = _tile_for(mi)
			var key: String = "%s|%s|%.0f" % [_look_key(sm), has_color, tile]
			var wm: StandardMaterial3D = cache.get(key) as StandardMaterial3D
			if wm == null:
				wm = _water_material(sm, has_color, tile)
				cache[key] = wm
				mats.append(wm)
			mi.set_surface_override_material(si, wm)
			did = true
		if did:
			mi.add_to_group("no_surface_kit")   # SurfaceKit runs after: water stays water
			if OS.get_environment("MM_WATER_DEBUG") == "1":
				print("[LocaleWater] dressed %s (surfaces %d)" % [mi.name, mi.mesh.get_surface_count()])
				_debug_later(mi)
		if did:
			n += 1
	if mats.is_empty():
		return 0
	var helper := WaterHelper.new()
	helper.name = "WaterRipple"
	root.add_child(helper)
	helper.setup(mats)
	print("[LocaleWater] %s: %d water part(s), %d material(s)" % [root.name, n, mats.size()])
	return n


static func _debug_later(mi: MeshInstance3D) -> void:
	var t := Timer.new()
	t.wait_time = 2.0
	t.one_shot = true
	t.autostart = true
	mi.add_child(t)
	t.timeout.connect(func() -> void:
		var am: Material = mi.get_active_material(0)
		var sm: StandardMaterial3D = am as StandardMaterial3D
		print("[LocaleWater] 2s later %s visible=%s in_tree=%s mat=%s normal=%s detail=%s merged_hidden=%s" % [mi.name,
			mi.visible, mi.is_inside_tree(), am, sm.normal_enabled if sm else "-", sm.detail_enabled if sm else "-",
			not mi.is_visible_in_tree()]))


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


static func _is_water(nm: String) -> bool:
	var w: PackedStringArray = _words(nm)
	var hit: bool = false
	for k: String in WORDS:
		if k in w:
			hit = true
			break
	# a pool is water only when it says so ("Pool_Water", "Kiddie_Pool_Water"):
	# a pool table, a car pool, a pool of light are not
	if not hit:
		return false
	for k: String in NOT:
		if k in w:
			return false
	return true


static func _look_key(sm: StandardMaterial3D) -> String:
	if sm == null:
		return "none"
	# (pass 807) the albedo by value: to_html() clamps to 8 bits, and a preset's
	# recolour past 1.0 (the beach's day sea, x3.2-4.9) keyed as the night sea
	var a: Color = sm.albedo_color
	return "%.4f,%.4f,%.4f,%.4f|%s%s|%.3f|%.3f|%d|%d|%d" % [a.r, a.g, a.b, a.a, sm.vertex_color_use_as_albedo,
		sm.vertex_color_is_srgb, sm.roughness, sm.metallic, sm.transparency, sm.cull_mode, sm.blend_mode]


## The ripple tile for a body of water: about a tenth of its long side, as a
## power of two between 2 and 32 m (so bodies of a size share a material).
static func _tile_for(mi: MeshInstance3D) -> float:
	var sz: Vector3 = mi.mesh.get_aabb().size * mi.scale.abs()
	var span: float = maxf(sz.x, maxf(sz.y, sz.z))
	var t: float = clampf(span / 10.0, 2.0, 32.0)
	return pow(2.0, roundf(log(t) / log(2.0)))


static func _water_material(src: StandardMaterial3D, has_color: bool, tile: float = TILE_M) -> StandardMaterial3D:
	_make_textures()
	var m: StandardMaterial3D = (src.duplicate() as StandardMaterial3D) if src != null else StandardMaterial3D.new()
	if has_color:
		m.vertex_color_use_as_albedo = true
	# the swell is stored at half its value (it reaches 2.0): the colour twice in
	# linear light keeps the builder's colour as the mean
	var base: Color = m.albedo_color.srgb_to_linear()
	m.albedo_color = Color(base.r * 2.0, base.g * 2.0, base.b * 2.0, m.albedo_color.a).linear_to_srgb()
	# the reflection carries the ripple: the sky off a lake is smooth, so a slope
	# alone barely shows (2026-12-19, the lake dock); the roughness varies with
	# the wave, glossy on the crests and matte in the troughs
	m.roughness = 0.55
	m.roughness_texture = _rough_tex
	m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
	m.metallic_specular = maxf(m.metallic_specular, 0.6)
	m.normal_enabled = true
	m.normal_texture = _normal_tex
	m.normal_scale = 0.25  # the detail slot's normals are the ones drawn: 1.1 made a sunrise lake an ocean swell, 0.6 a windy chop
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_triplanar_sharpness = 6.0
	var s: float = 1.0 / tile
	m.uv1_scale = Vector3(s, s, s)
	m.detail_enabled = true
	m.detail_albedo = _swell_tex
	# the detail layer replaces the normal map with its own (an empty slot is
	# flat): the waves go in it too, at the swell's scale; rain swaps in rings
	if OS.get_environment("MM_DETAIL_NRM") != "0":
		m.detail_normal = _normal_tex
	m.detail_blend_mode = BaseMaterial3D.BLEND_MODE_MUL
	m.detail_uv_layer = BaseMaterial3D.DETAIL_UV_2
	m.uv2_triplanar = true
	m.uv2_world_triplanar = true
	m.uv2_triplanar_sharpness = 6.0
	var s2: float = 1.0 / (tile * SWELL_X)
	m.uv2_scale = Vector3(s2, s2, s2)
	m.set_meta("water_tile", tile)
	m.set_meta("water_uv2", m.uv2_scale)
	return m


## The waves' normal map (the detail slot's, when the rain stops).
static func wave_normal() -> Texture2D:
	return _normal_tex


## The rain-ring frames: the imported copies first (what an export ships), the
## raw PNGs when the editor has not imported them yet (pass 768's lesson).
static func ring_frames() -> Array[Texture2D]:
	if not _ring_frames.is_empty():
		return _ring_frames
	for i in 8:
		var path: String = RINGS_DIR + "rain_rings_%d.png" % i
		var img: Image = null
		if ResourceLoader.exists(path):
			var t: Texture2D = load(path) as Texture2D
			if t != null:
				img = t.get_image()
				if img != null and img.is_compressed():
					img.decompress()
		if (img == null or img.is_empty()) and FileAccess.file_exists(path):
			img = Image.load_from_file(ProjectSettings.globalize_path(path))
		if img == null or img.is_empty():
			_ring_frames.clear()
			return _ring_frames            # no rings installed: the rain just roughens the waves
		if img.has_mipmaps():
			img.clear_mipmaps()
		img.generate_mipmaps()
		_ring_frames.append(ImageTexture.create_from_image(img))
	return _ring_frames


## One tileable wave field (whole-number wave vectors on the tile), drawn once:
## its slope as an OpenGL normal map, its height as a luminance swell.
static func _make_textures() -> void:
	if _normal_tex != null:
		return
	const N := 256
	# (kx, ky, amplitude, phase): wavelengths TILE_M / |k| = 0.45 .. 1.3 m
	var waves: Array = [[3, 1, 1.0, 0.3], [-2, 4, 0.8, 1.7], [5, -2, 0.55, 4.1], [1, 6, 0.45, 2.6],
		[-6, -3, 0.35, 0.9], [7, 4, 0.25, 5.3], [-4, 7, 0.2, 3.3]]
	var h := PackedFloat32Array()
	h.resize(N * N)
	var lo: float = 1e9
	var hi: float = -1e9
	for y in N:
		for x in N:
			var u: float = float(x) / N
			var v: float = float(y) / N
			var z: float = 0.0
			for wv: Array in waves:
				z += float(wv[2]) * sin(TAU * (float(wv[0]) * u + float(wv[1]) * v) + float(wv[3]))
			h[y * N + x] = z
			lo = minf(lo, z)
			hi = maxf(hi, z)
	var nimg := Image.create(N, N, false, Image.FORMAT_RGB8)
	var simg := Image.create(N, N, false, Image.FORMAT_RGB8)
	var rimg := Image.create(N, N, false, Image.FORMAT_RGB8)
	var span: float = maxf(hi - lo, 1e-4)
	for y in N:
		for x in N:
			var hx: float = h[y * N + (x + 1) % N] - h[y * N + (x + N - 1) % N]
			var hy: float = h[((y + 1) % N) * N + x] - h[((y + N - 1) % N) * N + x]
			var nrm := Vector3(-hx * 4.0, hy * 4.0, 1.0).normalized()   # OpenGL: green up
			nimg.set_pixel(x, y, Color(nrm.x * 0.5 + 0.5, nrm.y * 0.5 + 0.5, nrm.z * 0.5 + 0.5))
			# the swell: crests a little lighter, troughs darker, around 1.0, stored halved
			var t: float = (h[y * N + x] - lo) / span * 2.0 - 1.0
			var d: float = clampf(1.0 + 0.32 * t, 0.4, 1.6) * 0.5
			var srgb: float = d * 12.92 if d <= 0.0031308 else 1.055 * pow(d, 1.0 / 2.4) - 0.055
			simg.set_pixel(x, y, Color(srgb, srgb, srgb))
			var r: float = lerpf(0.25, 1.0, smoothstep(-0.6, 0.7, -t))   # x 0.55: 0.14 crest .. 0.55 trough (0.07 blew a low sun out to white)
			rimg.set_pixel(x, y, Color(r, r, r))
	nimg.generate_mipmaps()
	simg.generate_mipmaps()
	rimg.generate_mipmaps()
	_rough_tex = ImageTexture.create_from_image(rimg)
	_normal_tex = ImageTexture.create_from_image(nimg)
	_swell_tex = ImageTexture.create_from_image(simg)


## The motion: the ripples drift one way, the swell another; rain makes it choppy.
class WaterHelper extends Node:
	var _mats: Array[StandardMaterial3D] = []
	var _poll: float = 0.0
	var _rain: float = 0.0           # 0 dry .. 1 raining, eased
	var _rain_target: float = 0.0
	var _base_scale: Array[float] = []
	var _clock: float = 0.0
	var _ringing: bool = false
	const _SELF := preload("res://scripts/LocaleWater.gd")

	func setup(mats: Array[StandardMaterial3D]) -> void:
		_mats = mats
		for m: StandardMaterial3D in mats:
			_base_scale.append(m.normal_scale)

	func _process(delta: float) -> void:
		_poll -= delta
		if _poll <= 0.0:
			_poll = 0.5
			var am: Node = get_node_or_null("/root/AudioMgr")
			var air: String = String(am.call("weather_asked")) if am != null and am.has_method("weather_asked") else ""
			_rain_target = 1.0 if air != "" else 0.0
			if OS.get_environment("MM_WATER_RAIN") == "1":
				_rain_target = 1.0
		_rain = move_toward(_rain, _rain_target, delta * 0.4)
		var speed: float = 1.0 + 0.8 * _rain
		_clock += delta
		_rings(_rain > 0.35)
		for i in _mats.size():
			var m: StandardMaterial3D = _mats[i]
			m.uv1_offset = Vector3(fposmod(m.uv1_offset.x + 0.020 * speed * delta, 1.0),
				fposmod(m.uv1_offset.y + 0.013 * speed * delta, 1.0),
				fposmod(m.uv1_offset.z - 0.009 * speed * delta, 1.0))
			m.uv2_offset = Vector3(fposmod(m.uv2_offset.x - 0.007 * speed * delta, 1.0),
				fposmod(m.uv2_offset.y + 0.005 * speed * delta, 1.0),
				fposmod(m.uv2_offset.z + 0.011 * speed * delta, 1.0))
			m.normal_scale = _base_scale[i] * (1.0 + 0.5 * _rain)

	## RAIN RINGS: while it rains, the small water's detail normal (the one drawn)
	## cycles the ring frames on a 1 m tile; when it stops, the waves come back.
	func _rings(on: bool) -> void:
		if not on and not _ringing:
			return
		var frames: Array[Texture2D] = _SELF.ring_frames()
		if frames.is_empty():
			return
		var f: int = int(_clock * RING_FPS) % frames.size()
		for m: StandardMaterial3D in _mats:
			if float(m.get_meta("water_tile", 99.0)) > RING_TILE_MAX and OS.get_environment("MM_RINGS_ALL") != "1":
				continue
			if on:
				m.detail_normal = frames[f]
				m.uv2_scale = Vector3.ONE
			else:
				m.detail_normal = _SELF.wave_normal()
				m.uv2_scale = m.get_meta("water_uv2", Vector3.ONE)
		if on != _ringing and OS.get_environment("MM_WATER_DEBUG") == "1":
			print("[LocaleWater] rain rings %s (%d frame(s))" % ["on" if on else "off", frames.size()])
		_ringing = on
