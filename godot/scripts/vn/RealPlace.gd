extends Node3D
## RealPlace: a place outside that is really there (draft 1, 2026-12-28).
##
## Andy, on the street of the prologue: "that's not 3D, that's still faking it 2D. … You have the mostly built set in 3D. Why isn't that being dressed up with splats
## and the art?" So: the set itself, every wall of it with a surface of its own, lit by the dawn and the lamps where they stand; leaves, bushes and grass as splats;
## a wet road that mirrors the place. No painting is thrown at anything from a camera: go where you like in it. The sky alone is a picture.
##
##   load_place("v6_meadowlark_circle") -> bool
##   unpack(place) the slow part of loading, for a thread; hand it to load_place
##   clock        seconds; whoever films it may drive it
##   look(cam)    once a picture, after the camera has moved: the road's mirror follows it
##   show_as(k)   0 as it is, 1 the bare model, 2 how far everything is
##   fullness, mirror_share   for slower machines: fewer splats, a smaller mirror
##   count()      what is drawn: {"triangles":, "splats":}
##
## Files: assets/3d/splats/NAME.real.bin (tools/splat/real/pack.py), assets/3d/splats/NAME.sky.png, real_surf.png, real_slope.png.
## Draft 2 targets: cars and lamps that move; the other outdoor places.

const WHERE := "res://assets/3d/splats/"
const SHADERS := "res://assets/shaders/"
const BARE := ["v5_river_city", "v5_river_wharf", "v5_river_front", "v5_works_yard"]             # places with no ground near by: a city over water needs none of the street's pictures
const GROUND_LAYER := 2                    # what the mirror must not see: the ground it lies on
const GRASS_LAYER := 4
const FAR_LIGHTS := 16                     # lamps over the water: the mirror has its own of them, drawn out
const MIRROR_LAYER := 8                    # what only the wet road sees: its lamps, bright as they are and not as a screen can show them

var head := {}
var mats: Array[ShaderMaterial] = []
var clock := 0.0:
	set(v):
		clock = v
		for m in mats:
			m.set_shader_parameter("clock", v)
var dusk := 0.0
var air := {}
var mat: ShaderMaterial
var road := -0.02                          # how high the water lies
var mirror_y := NAN                        # where the mirror lies, if not there: on a quay in the rain it is the stones one walks on
var _mirror: SubViewport
var _mirror_cam: Camera3D
var _part: SubViewport
var _soft: SubViewport
var _sky: MeshInstance3D
var _drawn := 0
var _splats := 0
var _spray: ShaderMaterial
var _crowds: Array[Array] = []             # [crowd, its look, its box]
## how many of the splats are drawn, 0.2 to 1: for a slower machine
var fullness := 1.0
## up to here (meters) a block of leaves or grass is drawn in full; farther off it thins out
var full_until := 13.0
var fine_until := 5.5                      # and up to here every blade and leaf has all its corners
var near := 1.0                            # a place's own share of those two distances
var roadless := false                       # nothing of the road is in the picture: its mirror isn't drawn
var lawn := 1.0                            # and how much of its grass is drawn: the blades that are left stand broader
var mirror_share := 0.5                    # the mirror's size against the screen's


static func _picture(path: String, mip := true) -> Image:
	var im: Image = null                       # the file as it was made: an imported copy has its see-through dots filled in with other colors
	if FileAccess.file_exists(path):
		im = Image.new()
		if im.load_png_from_buffer(FileAccess.get_file_as_bytes(path)) != OK:
			im = null
	if im == null:
		im = (load(path) as Texture2D).get_image()
	if im.is_compressed():
		im.decompress()
	if mip:
		im.generate_mipmaps()
	return im


static func _layers(path: String) -> Array[Image]:
	var im := _picture(path, false)
	im.convert(Image.FORMAT_RGBA8)
	var all: Array[Image] = []
	var w := im.get_width()
	for i in im.get_height() / w:
		var one := im.get_region(Rect2i(0, i * w, w, w))
		one.generate_mipmaps()
		all.append(one)
	return all


static func _array(all: Array[Image]) -> Texture2DArray:
	var t := Texture2DArray.new()
	t.create_from_images(all)
	return t


static func there(place: String, where := WHERE) -> bool:
	if FileAccess.file_exists(where + place + ".real.bin") and FileAccess.file_exists(where + place + ".sky.png") and place in BARE:
		return true
	for what in [place + ".real.bin", place + ".sky.png", "real_surf.png", "real_slope.png", "real_panes.png", "real_tones.png", "real_band.png"]:
		if not FileAccess.file_exists(where + what):
			return false
	return true


## the slow part, which may run behind the picture: {"head":, "body":, and its pictures} for load_place, or {}
static func unpack(place: String, where := WHERE) -> Dictionary:
	var f := FileAccess.open(where + place + ".real.bin", FileAccess.READ)
	if f == null or f.get_buffer(4).get_string_from_ascii() != "MMR1":
		push_warning("RealPlace: cannot read %s" % place)
		return {}
	var n := f.get_32()
	var full := f.get_32()
	var small := f.get_32()
	var h: Dictionary = JSON.parse_string(f.get_buffer(n).get_string_from_utf8())
	var body := f.get_buffer(small).decompress(full, FileAccess.COMPRESSION_GZIP)
	if body.size() != full:
		push_warning("RealPlace: %s is cut short" % place)
		return {}
	if h.has("city") and not (h["parts"] as Dictionary).has("solid.v"):
		return {"head": h, "body": body, "sky": _picture(where + place + ".sky.png")}
	var surf := _layers(where + "real_surf.png")
	var slope := _layers(where + "real_slope.png")
	if FileAccess.file_exists(where + place + ".more.png"):      # surfaces that only this place has, such as its own stone (tools/splat/real/old_town/stone.py)
		surf.append_array(_layers(where + place + ".more.png"))
		slope.append_array(_layers(where + place + ".more_slope.png"))
	return {"head": h, "body": body, "sky": _picture(where + place + ".sky.png"), "surf": surf, "slope": slope, "panes": _layers(where + "real_panes.png"), "tones": _picture(where + (place + ".tones.png" if FileAccess.file_exists(where + place + ".tones.png") else "real_tones.png"), false), "band": _picture(where + "real_band.png")}


func load_place(place: String, where := WHERE, h := {}) -> bool:
	if h.is_empty():
		h = unpack(place, where)
	if h.is_empty():
		return false
	head = h["head"]
	var body: PackedByteArray = h["body"]
	var sky := ImageTexture.create_from_image(h["sky"])
	if h.has("surf"):
		_near_by(h, body, sky)
	if head.has("city"):
		_city(body)
	if head.has("water"):                      # a river: its own skin over the bottom, and the place upside down in it
		var w: Dictionary = head["water"]
		road = float(w["level"])
		var wm := _mat("real_water")
		wm.set_shader_parameter("sky", sky)
		wm.render_priority = -20
		if w.has("flow"):
			wm.set_shader_parameter("flow", Vector2(w["flow"][0], w["flow"][1]))
		var off_shore := _slice(body, "water.d").to_float32_array()
		var uv := PackedVector2Array()
		uv.resize(off_shore.size())
		for i in off_shore.size():
			uv[i] = Vector2(off_shore[i], 0.0)
		var wa := []
		wa.resize(Mesh.ARRAY_MAX)
		wa[Mesh.ARRAY_VERTEX] = _slice(body, "water.v").to_vector3_array()
		wa[Mesh.ARRAY_TEX_UV] = uv
		var wq := ArrayMesh.new()
		wq.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, wa)
		var wi := MeshInstance3D.new()
		wi.mesh = wq
		wi.material_override = wm
		wi.layers = GROUND_LAYER
		wi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(wi)
	_glows()
	_sky = MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = 1500.0
	ball.height = 3000.0
	ball.radial_segments = 48
	ball.rings = 24
	_sky.mesh = ball
	var sm := _mat("real_sky")
	sm.set_shader_parameter("sky", sky)
	sm.render_priority = -100
	_sky.material_override = sm
	_sky.custom_aabb = AABB(Vector3(-2000, -2000, -2000), Vector3(4000, 4000, 4000))
	add_child(_sky)
	_as_it_is()
	return true


## what stands near: ground, houses, wood, leaves, grass, each with a surface of its own
func _near_by(h: Dictionary, body: PackedByteArray, sky: ImageTexture) -> void:
	var surf := _array(h["surf"])
	var slope := _array(h["slope"])
	var panes := _array(h["panes"])
	var tones := ImageTexture.create_from_image(h["tones"])
	var band := ImageTexture.create_from_image(h["band"])
	var parts: Array = ["ground", "solid", "wood"]
	for o: Array in head.get("doors", []):
		parts.append(o[0])
	for part: String in parts:
		var m := _mat("real_solid")
		m.set_shader_parameter("surf", surf)
		m.set_shader_parameter("slope", slope)
		m.set_shader_parameter("sky", sky)
		m.set_shader_parameter("panes", panes)
		m.set_shader_parameter("tones", tones)
		m.set_shader_parameter("band", band)
		m.set_shader_parameter("is_ground", part == "ground")
		_boxes(m)
		_solid(part, body, m, GROUND_LAYER if part == "ground" else 1)
		for o: Array in head.get("doors", []):
			if o[0] == part:
				m.set_shader_parameter("cut", float(o[2]))
				_doors[o[1]] = [m, float(o[2])]
	var whole := _leaf(true)
	var plain := _leaf(false)
	_leafs("leaf", body, "real_leaf", [[whole, plain, plain], [plain, plain, plain], [plain, plain, plain], [whole, plain, plain]], 1)
	var near_ := _tuft(6, 2)
	var mid_ := _tuft(4, 1)
	var far_ := _tuft(3, 1)
	_leafs("grass", body, "real_grass", [[near_, mid_, far_], [near_, mid_, far_], [far_, far_, far_]], GRASS_LAYER)
	if (head["parts"] as Dictionary).has("glass.v") and not _slice(body, "glass.v").is_empty():      # panes one sees through
		var gm := _mat("real_glass")
		gm.set_shader_parameter("sky", sky)
		gm.render_priority = 0                 # before SplatStage marks the place: what is drawn after that is taken for a person and gets their pencil lines
		var ga := []
		ga.resize(Mesh.ARRAY_MAX)
		ga[Mesh.ARRAY_VERTEX] = _slice(body, "glass.v").to_vector3_array()
		ga[Mesh.ARRAY_NORMAL] = _slice(body, "glass.n").to_vector3_array()
		var gq := ArrayMesh.new()
		gq.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ga)
		var gi := MeshInstance3D.new()
		gi.mesh = gq
		gi.material_override = gm
		gi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(gi)


## a city over the water (tools/splat/real/river_city): its houses in blocks, its lamps, the cars on its bridge
func _city(body: PackedByteArray) -> void:
	var m := _mat("real_city")
	var wet: Array = head.get("wet", [])
	var lit := PackedVector3Array()
	for w: Array in wet:
		lit.append(Vector3(w[0], w[1], w[2]))
	m.set_shader_parameter("lamps_", lit.size())
	if not lit.is_empty():
		lit.resize(16)
		m.set_shader_parameter("lamp_at", lit)
	var v := _slice(body, "city.v").to_vector3_array()
	var n := _slice(body, "city.n").to_vector3_array()
	var c := _slice(body, "city.c").to_color_array()
	var u := _slice(body, "city.u").to_vector2_array()
	var o := _slice(body, "city.o").to_vector2_array()
	var f := _slice(body, "city.i").to_int32_array()
	for b: Array in head["city"]:
		var v0 := int(b[0])
		var v1 := v0 + int(b[1])
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = v.slice(v0, v1)
		a[Mesh.ARRAY_NORMAL] = n.slice(v0, v1)
		a[Mesh.ARRAY_COLOR] = c.slice(v0, v1)
		a[Mesh.ARRAY_TEX_UV] = u.slice(v0, v1)
		a[Mesh.ARRAY_TEX_UV2] = o.slice(v0, v1)
		a[Mesh.ARRAY_INDEX] = f.slice(int(b[2]), int(b[2]) + int(b[3]))
		var q := ArrayMesh.new()
		q.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		var mi := MeshInstance3D.new()
		mi.mesh = q
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		_drawn += int(b[3]) / 3
	var still: Array = []
	for l: Array in head.get("lights", []):      # x, y, z, how wide, how bright, its colour, how much of a streak it has in the water
		still.append([Transform3D(Basis.IDENTITY, Vector3(l[0], l[1], l[2])), Color(l[5] * l[4], l[6] * l[4], l[7] * l[4], l[3]), float(l[8])])
	var going: Array = []
	for l: Array in head.get("cars", []):        # from, to, how far along it is, how fast, how wide, how bright, its colour
		var a_ := Vector3(l[0], l[1], l[2])
		going.append([Transform3D(Basis(Vector3(l[3], l[4], l[5]) - a_, Vector3(l[7], l[6], 0.0), Vector3(0, 0, 1)), a_), Color(l[10] * l[9], l[11] * l[9], l[12] * l[9], l[8]), 0.6])
	if not going.is_empty():                     # and the cars themselves, wheels on the road: a body and a cabin
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for b: Array in [[2.15, 0.22, 0.86, 2.10, 0.88], [1.15, 0.86, 1.42, 0.80, 0.74]]:      # half as long below, its foot, its top, half as long above, half as wide
			var lo := [Vector3(-b[0], b[1], -b[4]), Vector3(b[0], b[1], -b[4]), Vector3(b[0], b[1], b[4]), Vector3(-b[0], b[1], b[4])]
			var hi := [Vector3(-b[3], b[2], -b[4]), Vector3(b[3], b[2], -b[4]), Vector3(b[3], b[2], b[4]), Vector3(-b[3], b[2], b[4])]
			for f_: Array in [[lo[1], lo[0], hi[0], hi[1]], [lo[3], lo[2], hi[2], hi[3]], [lo[2], lo[1], hi[1], hi[2]], [lo[0], lo[3], hi[3], hi[0]], [hi[0], hi[3], hi[2], hi[1]]]:
				st.set_normal(-(f_[1] - f_[0]).cross(f_[2] - f_[0]).normalized())
				for k: int in [0, 2, 1, 0, 3, 2]:
					st.add_vertex(f_[k])
		var fleet := MultiMesh.new()
		fleet.transform_format = MultiMesh.TRANSFORM_3D
		fleet.mesh = st.commit()
		fleet.instance_count = going.size()
		for i in going.size():
			fleet.set_instance_transform(i, going[i][0])
		var cars := MultiMeshInstance3D.new()
		cars.multimesh = fleet
		cars.material_override = _mat("real_car_far")
		cars.custom_aabb = AABB(Vector3(-900, -80, -900), Vector3(1800, 300, 1800))
		cars.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(cars)
	for what: Array in [[still, 0.0, false], [going, 1.0, false], [still, 0.0, true], [going, 1.0, true]]:
		var list: Array = what[0]
		if list.is_empty():
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		var q := QuadMesh.new()
		q.size = Vector2(2.0, 2.0)
		mm.mesh = q
		mm.instance_count = list.size()
		for i in list.size():
			var c_: Color = list[i][1]
			if what[2]:
				var k := float(list[i][2])
				c_ = Color(c_.r * k, c_.g * k, c_.b * k, c_.a)
			mm.set_instance_transform(i, list[i][0])
			mm.set_instance_custom_data(i, c_)
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		var lm := _mat("real_light_far")
		lm.set_shader_parameter("moves", what[1])
		lm.set_shader_parameter("mirror_", 1.0 if what[2] else 0.0)
		lm.render_priority = 1                 # under the people and their look
		mi.material_override = lm
		mi.layers = MIRROR_LAYER if what[2] else FAR_LIGHTS
		mi.custom_aabb = AABB(Vector3(-900, -80, -900), Vector3(1800, 300, 1800))
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)


## what the place itself says of its morning: the sun, if it is up, the air, how wet it is (pack.py puts it in the file); whoever films it may say otherwise after
func _as_it_is() -> void:
	set_all("neon_low", _neon_box[0])
	set_all("neon_high", _neon_box[1])
	if head.has("tower"):
		set_all("tower", Vector4(head["tower"][0], head["tower"][1], head["tower"][2], head["tower"][3]))
	if head.has("sun"):
		var s: Dictionary = head["sun"]
		set_all("sun_way", Vector3(s["way"][0], s["way"][1], s["way"][2]).normalized())
		set_all("sun_light", Vector3(s["light"][0], s["light"][1], s["light"][2]))
		set_all("sun", float(s["strength"]))
		set_all("risen", 1.0)
	for k: String in head.get("air", {}):
		var v: Variant = head["air"][k]
		if v is Array:
			set_all(k, Vector4(v[0], v[1], v[2], v[3]) if (v as Array).size() == 4 else Vector3(v[0], v[1], v[2]))
		else:
			set_all(k, v)


func _mat(look: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(SHADERS + look + ".gdshader")
	mats.append(m)
	return m


var _risen := 0.0                         # the sun is up: told to the water too, which comes after the looks
func set_all(what: String, v: Variant) -> void:
	if what == "risen":
		_risen = float(v)
	for m in mats:
		m.set_shader_parameter(what, v)


## a place built by day, late: {"sky": whose sky, "bulbs": [[x, y, z, how far it reaches, r, g, b], …], "glow": [[x, y, z, how wide, how bright], …]}. Its "look" says the rest.
func night(d: Dictionary) -> void:
	if d.has("sky") and FileAccess.file_exists(WHERE + String(d["sky"]) + ".sky.png"):
		set_all("sky", ImageTexture.create_from_image(_picture(WHERE + String(d["sky"]) + ".sky.png")))
	if d.has("bulbs"):
		var b := bulbs_of(d)
		for k: String in b:
			set_all(k, b[k])
	for i in (d.get("glow", []) as Array).size():
		var g: Array = d["glow"][i]
		flash("bulb%d" % i, [[g[0], g[1], g[2]]], float(g[3]), float(g[4]))


static func bulbs_of(d: Dictionary) -> Dictionary:
	var at := PackedVector4Array()
	var of := PackedVector4Array()
	for b: Array in d.get("bulbs", []):
		at.append(Vector4(b[0], b[1], b[2], b[3]))
		of.append(Vector4(b[4], b[5], b[6], 1.0))
	var n := mini(at.size(), 12)
	at.resize(12)
	of.resize(12)
	return {"bulb_at": at, "bulb_light": of, "bulbs": n}


func show_as(k: int) -> void:
	set_all("clay", float(k))


func _slice(body: PackedByteArray, key: String) -> PackedByteArray:
	var p: Array = head["parts"][key]
	return body.slice(int(p[0]), int(p[0]) + int(p[1]))


func _solid(part: String, body: PackedByteArray, m: ShaderMaterial, layer: int) -> void:
	var v := _slice(body, part + ".v").to_vector3_array()
	var n := _slice(body, part + ".n").to_vector3_array()
	var u := _slice(body, part + ".u").to_vector2_array()
	var o := _slice(body, part + ".o").to_vector2_array()
	var c0 := _slice(body, part + ".a").to_float32_array()
	var c1 := _slice(body, part + ".s").to_float32_array()
	var c2 := _slice(body, part + ".l").to_float32_array()
	var f: Array[PackedInt32Array] = []
	for i in 3:
		f.append(_slice(body, "%s.f%d" % [part, i]).to_int32_array())
	for b: Array in head["cells"][part]:       # by blocks of the street: what is behind the camera is not drawn
		var v0 := int(b[0])
		var v1 := v0 + int(b[1])
		_block(v.slice(v0, v1), n.slice(v0, v1), u.slice(v0, v1), o.slice(v0, v1), c0.slice(v0 * 4, v1 * 4), c1.slice(v0 * 4, v1 * 4), c2.slice(v0 * 4, v1 * 4), f[0].slice(int(b[2]), int(b[2]) + int(b[3])), {0.014: f[1].slice(int(b[4]), int(b[4]) + int(b[5])), 0.06: f[2].slice(int(b[6]), int(b[6]) + int(b[7]))}, m, layer)


## boxes of the street that are not there this time, because a room of its own stands in them: [[x0, y0, z0, x1, y1, z1], …], told before load_place
var cut: Array = []
const CUTS := 10                           # real_splat.gdshaderinc


func _boxes(m: ShaderMaterial) -> void:
	if cut.is_empty():
		return
	var lo_ := PackedVector3Array()
	var hi_ := PackedVector3Array()
	for c: Array in cut:
		lo_.append(Vector3(c[0], c[1], c[2]))
		hi_.append(Vector3(c[3], c[4], c[5]))
	lo_.resize(CUTS)
	hi_.resize(CUTS)
	m.set_shader_parameter("cut_low", lo_)
	m.set_shader_parameter("cut_high", hi_)
	m.set_shader_parameter("cuts", mini(cut.size(), CUTS))


func _cut_out(v: PackedVector3Array, f: PackedInt32Array, boxes: Array[AABB]) -> PackedInt32Array:
	var gone := PackedByteArray()
	gone.resize(v.size())
	for i in v.size():
		for b in boxes:
			if b.has_point(v[i]):
				gone[i] = 1
				break
	var out := PackedInt32Array()
	for i in range(0, f.size(), 3):
		if gone[f[i]] + gone[f[i + 1]] + gone[f[i + 2]] < 3:
			out.append(f[i])
			out.append(f[i + 1])
			out.append(f[i + 2])
	return out


func _block(v: PackedVector3Array, n: PackedVector3Array, u: PackedVector2Array, o: PackedVector2Array, c0: PackedFloat32Array, c1: PackedFloat32Array, c2: PackedFloat32Array, f: PackedInt32Array, far_: Dictionary, m: ShaderMaterial, layer: int) -> void:
	if not cut.is_empty() and v.size() > 0:
		var mine := AABB(v[0], Vector3.ZERO)
		for q in v:
			mine = mine.expand(q)
		var near_: Array[AABB] = []
		for c: Array in cut:
			var b := AABB(Vector3(c[0], c[1], c[2]), Vector3(c[3] - c[0], c[4] - c[1], c[5] - c[2]))
			if b.intersects(mine):
				near_.append(b)
		if not near_.is_empty():
			f = _cut_out(v, f, near_)
			for k in far_.keys():
				far_[k] = _cut_out(v, far_[k], near_)
			if f.is_empty():
				return
	for k in far_.keys():      # a lighter version only counts when it is lighter
		if far_[k].size() < 3 or far_[k].size() >= f.size():
			far_.erase(k)
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_NORMAL] = n
	a[Mesh.ARRAY_TEX_UV] = u
	a[Mesh.ARRAY_TEX_UV2] = o
	a[Mesh.ARRAY_CUSTOM0] = c0
	a[Mesh.ARRAY_CUSTOM1] = c1
	a[Mesh.ARRAY_CUSTOM2] = c2
	a[Mesh.ARRAY_INDEX] = f
	var mesh := ArrayMesh.new()
	var bytes := Mesh.ARRAY_CUSTOM_RGBA_FLOAT       # (the Deck's renderer hands on only half of the smaller kinds)
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], far_, (bytes << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (bytes << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT) | (bytes << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT))
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = m
	mi.layers = layer
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	_drawn += (a[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3


static func _mesh(v: PackedVector3Array, ix: PackedInt32Array, uv := PackedVector2Array(), uv2 := PackedVector2Array()) -> ArrayMesh:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	if not uv.is_empty():
		a[Mesh.ARRAY_TEX_UV] = uv
	if not uv2.is_empty():
		a[Mesh.ARRAY_TEX_UV2] = uv2
	a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m


## a leaf's dab, folded along its rib: six corners near by, four farther off
static func _leaf(fine: bool) -> ArrayMesh:
	if fine:
		return _mesh(PackedVector3Array([Vector3(-1, 0, 0), Vector3(-0.35, 0.46, 0.16), Vector3(0.38, 0.40, 0.14), Vector3(1.05, 0, -0.1), Vector3(0.38, -0.40, 0.14), Vector3(-0.35, -0.46, 0.16)]), PackedInt32Array([0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5]))
	return _mesh(PackedVector3Array([Vector3(-1, 0, 0), Vector3(0, 0.62, 0.18), Vector3(1, 0, 0), Vector3(0, -0.62, 0.18)]), PackedInt32Array([0, 1, 2, 0, 2, 3]))


## a tuft: blades that lean out of one foot and bend; UV.y how far up, UV.x which blade
static func _tuft(blades: int, joints: int) -> ArrayMesh:
	var luck := RandomNumberGenerator.new()
	luck.seed = 5 + blades
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var ix := PackedInt32Array()
	for b in blades:
		var way := TAU * b / blades + luck.randf_range(-0.4, 0.4)
		var out := Vector3(cos(way), 0, sin(way))
		var wide := Vector3(-sin(way), 0, cos(way)) * luck.randf_range(0.030, 0.058) * (1.0 if joints > 1 else 2.6) * (1.0 if joints > 2 else 1.5)
		var foot := out * luck.randf_range(0.05, 0.75)
		var tall := luck.randf_range(0.45, 1.45)
		var lean := luck.randf_range(0.10, 0.95)
		var at := v.size()
		for j in joints:
			var t := float(j) / joints
			var p := foot + out * lean * t * t + Vector3(0, tall * (t - 0.25 * lean * t * t), 0)
			v.append(p - wide * (1.0 - 0.35 * t))
			v.append(p + wide * (1.0 - 0.35 * t))
			uv.append(Vector2(float(b) / blades, t))
			uv.append(Vector2(float(b) / blades, t))
			if j > 0:
				ix.append_array([at + j * 2 - 2, at + j * 2 - 1, at + j * 2, at + j * 2 - 1, at + j * 2 + 1, at + j * 2])
		v.append(foot + out * lean + Vector3(0, tall * (1.0 - 0.25 * lean), 0))
		uv.append(Vector2(float(b) / blades, 1.0))
		ix.append_array([at + joints * 2 - 2, at + joints * 2 - 1, at + joints * 2])
	var uv2 := PackedVector2Array()
	uv2.resize(v.size())
	for b in (2 if joints > 1 else 1):         # dew: a drop on three of the blades
		var at := v.size()
		var foot := v[(joints * 2 + 1) * (b * 2) + joints * 2]
		for o: Vector2 in [Vector2(-1, 0), Vector2(0, 1), Vector2(1, 0), Vector2(0, -1)]:
			v.append(foot * Vector3(0.9, 0.86, 0.9))
			uv.append(Vector2(float(b) / 3.0, 2.0))
			uv2.append(o)
		ix.append_array([at, at + 1, at + 2, at, at + 2, at + 3])
	return _mesh(v, ix, uv, uv2)


func _leafs(what: String, body: PackedByteArray, look: String, shapes: Array, layer: int) -> void:
	var h: Dictionary = head[what]
	var pics := []
	for i in 4:
		pics.append(ImageTexture.create_from_image(Image.create_from_data(2048, int(h["rows"]), false, Image.FORMAT_RGBA8, _slice(body, "%s.%d" % [what, i]))))
	for b: Array in h["blocks"]:
		var m := _mat(look)
		for i in 4:
			m.set_shader_parameter("s%d" % i, pics[i])
		m.set_shader_parameter("first", int(b[0]))
		_boxes(m)
		m.set_shader_parameter("low", Vector3(h["low"][0], h["low"][1], h["low"][2]))
		m.set_shader_parameter("span", Vector3(h["span"][0], h["span"][1], h["span"][2]))
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = shapes[int(b[4])][0]
		mm.instance_count = int(b[1])
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = m
		mi.layers = GRASS_LAYER if int(b[4]) == 3 else layer      # leaves that lie on the road are not in its mirror
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var lo := Vector3(b[2][0], b[2][1], b[2][2]) - Vector3(0.4, 0.4, 0.4)
		mi.custom_aabb = AABB(lo, Vector3(b[3][0], b[3][1], b[3][2]) + Vector3(0.4, 0.4, 0.4) - lo)
		add_child(mi)
		m.set_shader_parameter("many", float(b[1]))
		_crowds.append([mm, m, mi.custom_aabb, mm.mesh.surface_get_array_index_len(0) / 3, [0.14, 0.5, 0.85, 0.14][int(b[4])] if what == "leaf" else 0.14, shapes[int(b[4])], what])
		_splats += int(b[1])
		_drawn += int(b[1]) * (mm.mesh.surface_get_array_index_len(0) / 3)


## the glow round every lamp that is lit
func _glows() -> void:
	var all: Array = head.get("lamps", [])
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	var q := QuadMesh.new()
	q.size = Vector2(2.0, 2.0)
	mm.mesh = q
	mm.instance_count = all.size()
	for i in all.size():
		var l: Array = all[i]                 # x, y, z, how far it glows, how strong
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * float(l[3])), Vector3(l[0], l[1], l[2])))
		mm.set_instance_custom_data(i, Color(1.0 * l[4], 0.52 * l[4], 0.17 * l[4], 1.0))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = _mat("real_glow")
	(mi.material_override as ShaderMaterial).render_priority = 1
	mi.custom_aabb = AABB(Vector3(-400, -50, -400), Vector3(800, 200, 800))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	var hot := MultiMeshInstance3D.new()
	var lit: Array = all + (head.get("panes", []) as Array)
	var mh := MultiMesh.new()
	mh.transform_format = MultiMesh.TRANSFORM_3D
	mh.use_custom_data = true
	mh.mesh = q
	mh.instance_count = lit.size()
	for i in lit.size():
		var l: Array = lit[i]
		mh.set_instance_transform(i, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * float(l[3])), Vector3(l[0], l[1], l[2])))
		mh.set_instance_custom_data(i, Color(float(l[4]), 0, 0, 1.0))
	hot.multimesh = mh
	hot.material_override = _mat("real_glow")
	(hot.material_override as ShaderMaterial).set_shader_parameter("hot", 1.0)
	hot.layers = MIRROR_LAYER
	hot.custom_aabb = mi.custom_aabb
	hot.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(hot)


## lawn sprinklers: {the head's name in the set: when it comes on, by the clock}. The water starts at that head's own nozzle, as the set has it: no head, no water.
## cracked: {a head's name: [x, y, z]}: that one is jammed and throws one thin arc, which comes down there.
var _heads: Array[String] = []
var _doors := {}                          # whose garage: [its look, how high it goes]
var _flash := {}                          # a name: the lights that go on and off by it
## lights that blink, a car's when its alarm chirps: at [[x, y, z], …], so large, this bright now (0: out)
func flash(name_: String, at: Array, size: float, much: float) -> void:
	if not _flash.has(name_):
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		var q := QuadMesh.new()
		q.size = Vector2(2.0, 2.0)
		mm.mesh = q
		mm.instance_count = at.size()
		for i in at.size():
			mm.set_instance_transform(i, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * size), Vector3(at[i][0], at[i][1], at[i][2])))
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = _mat("real_glow")
		(mi.material_override as ShaderMaterial).set_shader_parameter("lamps", 1.6)
		(mi.material_override as ShaderMaterial).render_priority = 1
		mi.custom_aabb = AABB(Vector3(-400, -50, -400), Vector3(800, 200, 800))
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		_flash[name_] = mi
	var it: MultiMeshInstance3D = _flash[name_]
	it.visible = much > 0.01
	for i in it.multimesh.instance_count:
		it.multimesh.set_instance_custom_data(i, Color(1.6 * much, 0.62 * much, 0.10 * much, 1.0))


## a garage door that is a piece of its own: 0 shut, 1 all the way up
func door(whose: String, u: float) -> void:
	if _doors.has(whose):
		(_doors[whose][0] as ShaderMaterial).set_shader_parameter("lift", u * float(_doors[whose][1]))


func sprinklers(on: Dictionary, cracked := {}) -> void:
	var at := PackedVector4Array()
	var arcs := PackedVector4Array()
	var lands := PackedVector4Array()
	var stops := PackedFloat32Array()
	var all := 0
	for name_: String in on:
		if not head["heads"].has(name_):
			push_warning("RealPlace: no such sprinkler head: %s" % name_)
			continue
		var h: Dictionary = head["heads"][name_]
		at.append(Vector4(h["nozzle"][0], h["nozzle"][1], h["nozzle"][2], float(on[name_])))
		_heads.append(name_)
		stops.append(1.0e6)
		all += 1
		if cracked.has(name_):
			var to := Vector3(cracked[name_][0], cracked[name_][1], cracked[name_][2])
			var from := Vector3(h["nozzle"][0], h["nozzle"][1], h["nozzle"][2])
			var far := Vector2(to.x - from.x, to.z - from.z).length()
			var up := deg_to_rad(float(cracked[name_][3]))
			var fast := far * sqrt(9.8 / (2.0 * cos(up) * cos(up) * (far * tan(up) + from.y - to.y)))      # as hard as it takes to come down there
			arcs.append(Vector4(atan2(from.z - to.z, to.x - from.x), 0.0, fast, up))
			lands.append(Vector4(to.x, to.y, to.z, 1.0))
			continue
		arcs.append(Vector4(deg_to_rad(float(h["arc"][0]) + 8.0), deg_to_rad(float(h["arc"][1]) - 8.0), 7.4, deg_to_rad(25.0)))
		lands.append(Vector4(0.0, 0.03, 0.0, 0.0))
	if all == 0:
		return
	var m := _mat("real_spray")
	m.set_shader_parameter("risen", _risen)
	m.set_shader_parameter("at", at)
	m.set_shader_parameter("arc", arcs)
	m.set_shader_parameter("land", lands)
	m.set_shader_parameter("stop", stops)
	m.set_shader_parameter("bright", 0.55)
	m.render_priority = 25
	_spray = m
	const EACH := 2600
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = _mesh(PackedVector3Array([Vector3(-1, -1, 0), Vector3(1, -1, 0), Vector3(1, 1, 0), Vector3(-1, 1, 0)]), PackedInt32Array([0, 1, 2, 0, 2, 3]))
	mm.instance_count = all * EACH
	for i in all * EACH:
		var u := float(i % EACH) / EACH
		var kind := 0.0 if u < 0.52 else (1.0 if u < 0.95 else 2.0)
		if cracked.has(_heads[i / EACH]):      # a thin clean arc, and what splashes up where it lands
			kind = 0.0 if u < 0.42 else (3.0 if u > 0.94 else -1.0)
		mm.set_instance_custom_data(i, Color(i / EACH, kind, 0, 0))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = m
	mi.custom_aabb = AABB(Vector3(-400, -50, -400), Vector3(800, 200, 800))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	_splats += all * EACH
	_drawn += all * EACH * 2


## one head's water: since when it runs, by the clock, and how long after that it is shut off
func water(name_: String, since: float, stop: float) -> void:
	var i := _heads.find(name_)
	if i < 0 or _spray == null:
		return
	var at: PackedVector4Array = _spray.get_shader_parameter("at")
	var stops: PackedFloat32Array = _spray.get_shader_parameter("stop")
	at[i].w = since
	stops[i] = stop
	_spray.set_shader_parameter("at", at)
	_spray.set_shader_parameter("stop", stops)


## 0 as it is filmed, 1 lighter, 2 light (tools/StreetSpeed.gd measures the three)
const LIGHTER := [[1.0, 0.5, 13.0, 5.5], [0.75, 0.4, 9.0, 4.5], [0.5, 0.33, 6.0, 3.0]]      # fullness, mirror_share, full_until, fine_until
func lighter(k: int) -> void:
	fullness = LIGHTER[k][0]
	mirror_share = LIGHTER[k][1]
	full_until = LIGHTER[k][2] * near
	fine_until = LIGHTER[k][3] * near


func count() -> Dictionary:
	var now := _drawn
	var dots := _splats
	for c: Array in _crowds:
		var mm := c[0] as MultiMesh
		if mm.visible_instance_count >= 0:
			now += mm.visible_instance_count * (mm.mesh.surface_get_array_index_len(0) / 3) - mm.instance_count * int(c[3])
			dots -= mm.instance_count - mm.visible_instance_count
	return {"triangles": _drawn, "splats": _splats, "triangles_from_here": now, "splats_from_here": dots}


## each block's share of its splats, by how far it is
func _thin(eye: Vector3) -> void:
	for c: Array in _crowds:
		var box: AABB = c[2]
		var d := eye.distance_to(eye.clamp(box.position, box.end))
		var share := clampf(pow(full_until / maxf(d, full_until), 1.2), float(c[4]), 1.0) * fullness * (lawn if c[6] == "grass" else 1.0)
		var mm := c[0] as MultiMesh
		var shape: Mesh = c[5][0 if d < fine_until else (1 if d < fine_until * 2.2 else 2)]      # fewer corners to a tuft or a leaf farther off
		if mm.mesh != shape:
			mm.mesh = shape
		(c[1] as ShaderMaterial).set_shader_parameter("share", share)
		mm.visible_instance_count = mini(int(ceilf(share * 1.12 * mm.instance_count)), mm.instance_count)


## for whoever tunes a place: what is drawn of it just now, by kind, for the eye and for the mirror
func weigh() -> Dictionary:
	var out := {}
	for b: Array in _bits:
		var g := b[0] as GeometryInstance3D
		var n := 0
		var what := "solid"
		if g is MultiMeshInstance3D:
			var mm := (g as MultiMeshInstance3D).multimesh
			n = (mm.instance_count if mm.visible_instance_count < 0 else mm.visible_instance_count) * (mm.mesh.get_faces().size() / 3)
			for c: Array in _crowds:
				if c[0] == mm:
					what = c[6] + " " + str(_crowds.size() if c[6] == "" else "")
		elif g is MeshInstance3D and (g as MeshInstance3D).mesh is ArrayMesh:
			for k in (g as MeshInstance3D).mesh.get_surface_count():
				n += ((g as MeshInstance3D).mesh as ArrayMesh).surface_get_array_index_len(k) / 3
		for k: int in [0, 1]:
			if g.layers & (MIRROR_LAYER if k == 1 else ~MIRROR_LAYER):
				var key := what + (" mirror" if k == 1 else "")
				out[key] = int(out.get(key, 0)) + n
	return out


func _pass(from: Texture2D, tail: bool) -> SubViewport:
	var v := SubViewport.new()
	v.disable_3d = true
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var r := ColorRect.new()
	var m := ShaderMaterial.new()
	m.shader = load(SHADERS + "real_soften.gdshader")
	m.set_shader_parameter("from", from)
	m.set_shader_parameter("tail", tail)
	r.material = m
	v.add_child(r)
	return v


## Seen from indoors only what lies behind a window is drawn, and only that lies in the water: panes are boxes round the glass,
## [x0, y0, z0, x1, y1, z1]. And the room one stands in is no business of the river's mirror.
var panes: Array = []
var _bits: Array = []                      # [what is drawn, its middle, how big it is round that, the layers it was given]
var _bits_from := Vector3.INF
var _bits_next := 0
func _through(eye: Vector3) -> void:
	if _bits.is_empty():
		for c: Node in find_children("*", "GeometryInstance3D", true, false):
			var g := c as GeometryInstance3D
			if g == _sky or g.layers & ~MIRROR_LAYER == 0 or g.layers == FAR_LIGHTS:
				continue
			var b := g.global_transform * (g.custom_aabb if g.custom_aabb.has_volume() else g.get_aabb())      # (a crowd of leaves says itself how far it reaches)
			_bits.append([g, b.get_center(), b.size.length() * 0.5, g.layers])
		_sky.layers |= MIRROR_LAYER
	var looks: Array = []                  # through each pane, the four sides of what can be seen there
	for p: Array in panes:
		var lo := Vector3(p[0], p[1], p[2])
		var hi := Vector3(p[3], p[4], p[5])
		var thin := (hi - lo).min_axis_index()
		if eye.x > lo.x - 0.35 and eye.y > lo.y - 0.35 and eye.z > lo.z - 0.35 and eye.x < hi.x + 0.35 and eye.y < hi.y + 0.35 and eye.z < hi.z + 0.35:
			looks = [[]]                   # one stands in it
			break
		var mid := (lo + hi) * 0.5
		var u := Vector3.ZERO
		var v := Vector3.ZERO
		u[(thin + 1) % 3] = (hi - lo)[(thin + 1) % 3] * 0.5 + 0.10
		v[(thin + 2) % 3] = (hi - lo)[(thin + 2) % 3] * 0.5 + 0.10
		var at := [mid - u - v, mid + u - v, mid + u + v, mid - u + v]
		var sides: Array = []
		for k in 4:
			var n: Vector3 = ((at[k] as Vector3) - eye).cross((at[(k + 1) % 4] as Vector3) - eye).normalized()
			sides.append(n if n.dot(mid - eye) < 0.0 else -n)      # away from the pane
		looks.append(sides)
	var cut := _bits_from.distance_to(eye) > 0.25
	_bits_from = eye if cut else _bits_from.lerp(eye, 0.2)
	var many := _bits.size() if cut else ceili(_bits.size() / 6.0)      # a few at a time while the camera glides; all at once after a cut
	for i in many:
		var b: Array = _bits[_bits_next]
		_bits_next = (_bits_next + 1) % _bits.size()
		var g := b[0] as GeometryInstance3D
		if g == null:
			continue
		var is_ := int(b[3])
		var to: Vector3 = (b[1] as Vector3) - eye
		var down: Vector3 = Vector3(b[1].x, 2.0 * road - b[1].y, b[1].z) - eye
		var here := false
		var there := false
		for sides: Array in looks:
			var a := true
			var c := true
			for n: Vector3 in sides:
				a = a and n.dot(to) < float(b[2])
				c = c and n.dot(down) < float(b[2])
			here = here or a
			there = there or c
		g.layers = (is_ if here else 0) | (MIRROR_LAYER if there and is_ & 1 else 0)


## A building of it that was made by itself, finer than the street it stands in (before load_place): {"splat", "cut": [the boxes of the street's own one],
## "shine", "tone": [r, g, b], "wet": [[from this height, to this height]…], what of it lies under the rain}
var _made: Array = []                      # [what was made by itself, how it is wet]
var neon := 1.0:                           # a sign with a mind of its own: "neon": [low, high], the box it hangs in
	set(v):
		neon = v
		set_all("neon", v)
		for m: Array in _made:
			(m[0].call("set_material") as ShaderMaterial).set_shader_parameter("neon", v)
var _neon_box := [Vector3.ONE, Vector3.ZERO]
func stand_in(all: Array) -> void:
	for b: Dictionary in all:
		var path := String(b["splat"])
		if not FileAccess.file_exists(path):
			continue                              # not on this machine: the street's own one stays
		var own: Node3D = load("res://scripts/vn/SplatScene.gd").new()
		add_child(own)
		if not own.load_set(path):
			own.queue_free()
			continue
		own.camera.current = false
		own.shine(b.get("shine", []))
		if b.has("tone"):                     # the same building at another hour than it was lit for
			own.set_material().set_shader_parameter("in_gain", Vector3(b["tone"][0], b["tone"][1], b["tone"][2]))
		if b.has("neon"):
			for k in 2:
				own.set_material().set_shader_parameter(["neon_low", "neon_high"][k], Vector3(b["neon"][k][0], b["neon"][k][1], b["neon"][k][2]))
				_neon_box[k] = Vector3(b["neon"][k][0], b["neon"][k][1], b["neon"][k][2])
		cut.append_array(b.get("cut", []))
		_made.append([own, b.get("wet", [])])


## the road's mirror: the same place from as far under the water as the camera is above it
func look(cam: Camera3D) -> void:
	if not panes.is_empty():
		_through(cam.global_position)
	if head.get("dry", false):                 # nothing here lies wet enough to show the place upside down: that picture is saved
		cam.far = maxf(cam.far, 4000.0)
		cam.cull_mask &= ~MIRROR_LAYER
		_thin(cam.global_position)
		_sky.global_position = Vector3(cam.global_position.x, 0.0, cam.global_position.z)
		return
	var size := cam.get_viewport().get_visible_rect().size if cam.is_inside_tree() else Vector2(1280, 720)
	if _mirror != null and _mirror.world_3d != cam.get_world_3d():
		_mirror.world_3d = cam.get_world_3d()
	if _mirror == null:
		_mirror = SubViewport.new()
		_mirror.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		_mirror.msaa_3d = Viewport.MSAA_2X
		_mirror.mesh_lod_threshold = 3.0
		_mirror.world_3d = cam.get_world_3d()
		_mirror_cam = Camera3D.new()
		_mirror_cam.cull_mask = 1 | MIRROR_LAYER
		_mirror.add_child(_mirror_cam)
		_part = _pass(_mirror.get_texture(), false)
		_soft = _pass(_part.get_texture(), true)
		add_child(_soft)                       # one inside the other: what lies deeper is drawn first, so the road has this picture's mirror and not the last one's
		_soft.add_child(_part)
		_part.add_child(_mirror)
		set_all("mirror", _mirror.get_texture())
		set_all("mirror_soft", _soft.get_texture())
		for m: Array in _made:
			if not (m[1] as Array).is_empty():
				(m[0] as Node).call("wet", m[1], {"mirror": _mirror.get_texture(), "mirror_soft": _soft.get_texture()})
	for v: SubViewport in [_mirror, _part, _soft]:
		v.render_target_update_mode = SubViewport.UPDATE_DISABLED if roadless else SubViewport.UPDATE_ALWAYS
	var want := Vector2i(size * mirror_share)
	if _mirror.size != want:
		_mirror.size = want
		for v: SubViewport in [_part, _soft]:
			v.size = Vector2i(size * mirror_share * 0.5)
			(v.get_child(0) as Control).size = Vector2(v.size)
	if _spray != null:
		_spray.set_shader_parameter("tall", size.y)
	_mirror_cam.current = true
	_mirror_cam.fov = cam.fov
	_mirror_cam.cull_mask = MIRROR_LAYER if not panes.is_empty() else 1 | MIRROR_LAYER
	_mirror_cam.near = cam.near
	_mirror_cam.far = maxf(cam.far, 4000.0)
	cam.far = maxf(cam.far, 4000.0)            # its sky is that far off
	cam.cull_mask &= ~MIRROR_LAYER
	var p := cam.global_position
	var r := cam.global_rotation
	_thin(p)
	var lies := road if is_nan(mirror_y) else mirror_y
	if not _made.is_empty():
		set_all("mirror_at", lies)
		for m: Array in _made:
			if not (m[1] as Array).is_empty():
				(m[0].call("set_material") as ShaderMaterial).set_shader_parameter("mirror_at", lies)
	_mirror_cam.global_position = Vector3(p.x, 2.0 * lies - p.y, p.z)
	_mirror_cam.global_rotation = Vector3(-r.x, r.y, 0.0)
	_sky.global_position = Vector3(p.x, 0.0, p.z)
