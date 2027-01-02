extends Node3D
# SplatScene.gd — draft 1 (2026-12-23)
# ════════════════════════════════════════════════════════════════
# Shows a `.splat.bin` made by tools/splat/image_to_splat.py: one painted
# background as a small 3D scene, as Gaussian splats or as voxels.
#
#   load_splat(path) -> bool      reads the file, builds both MultiMeshes
#   set_look("splat" | "voxel")
#   camera                        the picture's own viewpoint (Camera3D)
#   drift(t)                      the slow VN camera move, t in seconds
#
# Draft 2 targets: a Background3D preset kind ("splat": path), a pad-driven
# lean instead of the timed drift, characters standing at a real depth.
# ════════════════════════════════════════════════════════════════

const SPLAT_SHADER := preload("res://assets/shaders/gauss_splat.gdshader")
const VOXEL_SHADER := preload("res://assets/shaders/voxel_world.gdshader")
const FLOATS := 16                     # 3x4 transform + rgba, MultiMesh's own layout
const HEADER := 28

## metres the camera wanders from the picture's viewpoint, and its period
@export var sway := Vector3(0.32, 0.07, 0.35)
@export var period := 16.0
## how much tighter than the picture the lens is: the margin the sway spends
@export var tighten := 0.90

var camera: Camera3D
var splat_count := 0
var voxel_count := 0
var eye_height := 1.6          # metres from the picture's viewpoint down to its floor
var _splats: MultiMeshInstance3D
var _voxels: MultiMeshInstance3D
var _fov := 40.0
var _reach := 99.0
var _aim := Vector3(0.0, 0.0, -14.0)


func load_splat(path: String) -> bool:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null or f.get_buffer(4).get_string_from_ascii() != "MMSP" or f.get_32() != 1:
		push_warning("SplatScene: cannot read %s" % path)
		return false
	splat_count = f.get_32()
	voxel_count = f.get_32()
	var fov_y := f.get_float()
	var aspect := f.get_float()
	eye_height = f.get_float()
	f.seek(HEADER)
	var stride := FLOATS * 4
	var raw := f.get_buffer(f.get_length() - HEADER).decompress((splat_count + voxel_count) * stride, FileAccess.COMPRESSION_GZIP)
	if raw.size() != (splat_count + voxel_count) * stride:
		push_warning("SplatScene: %s is cut short" % path)
		return false
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	_splats = _batch(raw.slice(0, splat_count * stride), splat_count, quad, SPLAT_SHADER)
	if voxel_count > 0:
		_voxels = _batch(raw.slice(splat_count * stride), voxel_count, BoxMesh.new(), VOXEL_SHADER)
	if camera == null:
		camera = Camera3D.new()
		camera.near = 0.1
		camera.far = 400.0
		add_child(camera)
	_fov = rad_to_deg(2.0 * atan(tan(deg_to_rad(fov_y) * 0.5) * tighten))
	camera.fov = _fov
	set_look("splat")
	var half := tan(deg_to_rad(fov_y) * 0.5)
	fx("lens", Vector2(half * aspect, half))
	_reach = tan(deg_to_rad(_fov) * 0.5) * aspect
	return true


## a uniform of the splat shader (gauss_splat.gdshader lists them)
func fx(key: String, value: Variant) -> void:
	((_set if _set != null else _splats).material_override as ShaderMaterial).set_shader_parameter(key, value)


func voxel_fx(key: String, value: Variant) -> void:
	if _voxels != null:
		(_voxels.material_override as ShaderMaterial).set_shader_parameter(key, value)


## a figure recorded as splats (tools/splat/mesh_to_splat_video.py): the same
## cloud, plus where each splat has moved to in every frame
var clip_frames := 0
var clip_fps := 0.0


func load_clip(path: String) -> bool:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null or f.get_buffer(4).get_string_from_ascii() != "MMSV":
		push_warning("SplatScene: cannot read %s" % path)
		return false
	splat_count = f.get_32()
	clip_frames = f.get_32()
	clip_fps = f.get_float()
	var wide := f.get_32()
	var rows := ceili(float(splat_count) / wide)
	var head := splat_count * FLOATS * 4
	var body := wide * rows * clip_frames * 6
	var raw := f.get_buffer(f.get_length() - f.get_position()).decompress(head + body, FileAccess.COMPRESSION_GZIP)
	if raw.size() != head + body:
		push_warning("SplatScene: %s is cut short" % path)
		return false
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	_splats = _batch(raw.slice(0, head), splat_count, quad, SPLAT_SHADER)
	var img := Image.create_from_data(wide, rows * clip_frames, false, Image.FORMAT_RGBH, raw.slice(head))
	fx("motion", ImageTexture.create_from_image(img))
	fx("motion_size", Vector3i(wide, rows, clip_frames))
	if camera == null:
		camera = Camera3D.new()
		camera.near = 0.05
		add_child(camera)
	return true


## where a place in the picture (fractions of its frame) is in the room
func point_at(pic: Vector2, near := 0.012) -> Vector3:
	var lens: Vector2 = (_splats.material_override as ShaderMaterial).get_shader_parameter("lens")
	var buf := _splats.multimesh.buffer
	var ds: Array[float] = []
	var dir := Vector3((pic.x * 2.0 - 1.0) * lens.x, (1.0 - pic.y * 2.0) * lens.y, -1.0)
	for i in range(0, splat_count, 3):
		var o := i * FLOATS
		var z := -buf[o + 11]
		if z > 0.1 and absf(buf[o + 3] / z - dir.x) < near and absf(buf[o + 7] / z - dir.y) < near:
			ds.append(z)
	if ds.is_empty():
		return dir * 6.0
	ds.sort()
	return dir * ds[ds.size() / 4]            # the near side of what is there


## a place gathered from many pictures (tools/splat/views_to_splat.py): solid
## splats in the game's own metres; the camera may go anywhere
const PACKED_SHADER := preload("res://assets/shaders/surfel_packed.gdshader")
const WALK_SHADER := preload("res://assets/shaders/surfel_splat.gdshader")


const SET_SHADER := preload("res://assets/shaders/painted_set.gdshader")
const GLASS_SHADER := preload("res://assets/shaders/set_glass.gdshader")

## The same paintings laid on the set's own shape instead of gathered as dots
## (tools/splat/paint_set.py, "MMP1"): as fine as they were painted, whole where
## no painting looked, and one look-up a pixel.
func load_set(path: String) -> bool:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null or f.get_buffer(4).get_string_from_ascii() != "MMP1":
		return false
	var h: Variant = JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	if not h is Dictionary:
		return false
	var raw := f.get_buffer(f.get_length() - f.get_position()).decompress(int(h["raw"]), FileAccess.COMPRESSION_GZIP)
	if raw.size() != int(h["raw"]):
		push_warning("SplatScene: %s is cut short" % path)
		return false
	var n := int(h["points"])
	var low := Vector3(h["low"][0], h["low"][1], h["low"][2])
	var span := Vector3(h["span"][0], h["span"][1], h["span"][2])
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var exact := bool(h.get("exact", false))     # a room with its street and sky round it: whole numbers would be a centimetre apart, and papers would flicker through the desk they lie on
	var wide_v := 20 if exact else 10
	if exact:
		v = raw.slice(0, n * 12).to_vector3_array()
		uv = raw.slice(n * 12, n * 20).to_vector2_array()
	else:
		v.resize(n)
		uv.resize(n)
		for i in n:
			var o := i * 10
			v[i] = low + span * Vector3(raw.decode_u16(o), raw.decode_u16(o + 2), raw.decode_u16(o + 4)) / 65535.0
			uv[i] = Vector2(raw.decode_u16(o + 6), raw.decode_u16(o + 8)) / 65535.0
	var tris := int(h["tris"]) * 12
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_TEX_UV] = uv
	var idx := raw.slice(n * wide_v, n * wide_v + tris).to_int32_array()
	var glass := int(h.get("glass", 0)) * 3      # the last so many triangles are glass: a set built from its own shapes (tools/splat/bungalow) has some
	a[Mesh.ARRAY_INDEX] = idx.slice(0, int(h.get("still", idx.size() / 3)) * 3 - glass)
	var mesh := ArrayMesh.new()
	var fmt := 0
	var whole := bool(h.get("whole", false))     # the renderer hands on only the first of four small numbers (RealPlace.gd found it too), so what was polished never shone.
	if h.has("feel"):                            # and says of each corner which way it faces and how it shines: x and y of the way it faces, how much, how dull
		a[Mesh.ARRAY_CUSTOM0] = _felt(raw.slice(int(h["feel"]), int(h["feel"]) + n * 4), whole)
		fmt = (Mesh.ARRAY_CUSTOM_RGBA_FLOAT if whole else Mesh.ARRAY_CUSTOM_RGBA8_UNORM) << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
	if h.has("weave"):                           # what each thing is like close up (tools/splat/bungalow/weave.py): which of the seven, whether its grain lies across, and how many spots of paint it has to a metre
		var w := int(h["weave"])
		var uv_w := PackedVector2Array()
		uv_w.resize(n)
		for i in n:
			uv_w[i] = Vector2(raw.decode_u8(w + i * 4) + 0.5 * raw.decode_u8(w + i * 4 + 1), raw.decode_u16(w + i * 4 + 2) / 8.0)
		a[Mesh.ARRAY_TEX_UV2] = uv_w
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, fmt)
	var img := Image.create_from_data(int(h["wide"]), int(h["tall"]), true, Image.FORMAT_DXT1, raw.slice(n * wide_v + tris, int(h.get("feel", raw.size()))))
	if img == null or img.is_empty():
		return false
	var mat := ShaderMaterial.new()
	mat.shader = SET_SHADER
	mat.set_shader_parameter("paint", ImageTexture.create_from_image(img))
	mat.set_shader_parameter("felt", h.has("feel"))
	mat.set_shader_parameter("whole", whole)
	var weave := _weaves() if h.has("weave") else null
	mat.set_shader_parameter("woven", weave != null)
	mat.set_shader_parameter("weave", weave)
	_set = MeshInstance3D.new()
	_set.mesh = mesh
	_set.material_override = mat
	if glass > 0:
		a[Mesh.ARRAY_INDEX] = idx.slice(idx.size() - glass)
		var clear := ArrayMesh.new()
		clear.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, fmt)
		_glass = MeshInstance3D.new()
		_glass.mesh = clear
		var gm := ShaderMaterial.new()
		gm.shader = GLASS_SHADER
		gm.set_shader_parameter("whole", whole)
		_glass.material_override = gm
		_set.add_child(_glass)
	if h.has("around"):                          # the room seen all round from one place, for what is polished to have in it (set_around.gdshaderinc)
		var o: Dictionary = h["around"]
		var round_ := Image.new()
		if round_.load_png_from_buffer(raw.slice(int(o["from"]), int(o["from"]) + int(o["bytes"]))) == OK:
			round_.generate_mipmaps()
			var tex := ImageTexture.create_from_image(round_)
			for m: ShaderMaterial in [mat, _glass.material_override if _glass != null else null]:
				if m != null:
					m.set_shader_parameter("rounded", true)
					m.set_shader_parameter("around", tex)
					m.set_shader_parameter("around_at", Vector3(o["at"][0], o["at"][1], o["at"][2]))
					var k: Array = o.get("much", [1.0, 1.0, 1.0])
					m.set_shader_parameter("around_much", Vector3(k[0], k[1], k[2]))
					m.set_shader_parameter("around_low", Vector3(o["low"][0], o["low"][1], o["low"][2]))
					m.set_shader_parameter("around_high", Vector3(o["high"][0], o["high"][1], o["high"][2]))
	add_child(_set)
	var things := preload("res://scripts/vn/RealThings.gd").beside(path)      # what stands about in it, as things
	if things != null:
		things.name = "things"
		_set.add_child(things)
	loose.clear()
	for l: Dictionary in h.get("loose", []):      # lamps and hooks that hang from a wire: each its own, turning about where it hangs
		var top := Vector3(l["top"][0], l["top"][1], l["top"][2])
		var v2 := PackedVector3Array()
		var uv2 := PackedVector2Array()
		var felt := PackedByteArray()             # a door shines like the wall it hangs in
		var feel := int(h.get("feel", 0))
		var woof: Variant = a[Mesh.ARRAY_TEX_UV2] if bool(h.get("touch", false)) else null      # a room wearing paintings, its door too (tools/splat/touch.py)
		var woof2 := PackedVector2Array()
		for i in range(int(l["start"]) * 3, (int(l["start"]) + int(l["tris"])) * 3):
			v2.append(v[idx[i]] - top)
			uv2.append(uv[idx[i]])
			if feel > 0:
				felt.append_array(raw.slice(feel + idx[i] * 4, feel + idx[i] * 4 + 4))
			if woof is PackedVector2Array:
				woof2.append((woof as PackedVector2Array)[idx[i]])
		if v2.is_empty():
			continue
		var b := []
		b.resize(Mesh.ARRAY_MAX)
		b[Mesh.ARRAY_VERTEX] = v2
		b[Mesh.ARRAY_TEX_UV] = uv2
		if feel > 0:
			b[Mesh.ARRAY_CUSTOM0] = _felt(felt, whole)
		if woof2.size() == v2.size():
			b[Mesh.ARRAY_TEX_UV2] = woof2
		var one := ArrayMesh.new()
		one.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b, [], {}, fmt)
		var mi := MeshInstance3D.new()
		mi.mesh = one
		mi.material_override = mat.duplicate()
		(mi.material_override as ShaderMaterial).set_shader_parameter("from", top)
		mi.position = top
		mi.extra_cull_margin = 0.5
		add_child(mi)
		loose[String(l["name"])] = mi
	_walk_camera()
	return true


static var _weave: Texture2DArray
## wood, cloth, board, plaster, paper, rug, leather as they are to the touch: seven squares, one under the other, each with its smaller sizes
static func _weaves() -> Texture2DArray:
	const WEAVE := "res://assets/3d/splats/real_weave.png"
	if _weave == null and FileAccess.file_exists(WEAVE):
		var all_ := Image.new()
		if all_.load(WEAVE) != OK:
			return null
		all_.convert(Image.FORMAT_RGB8)
		var side := all_.get_width()
		var each: Array[Image] = []
		for k in all_.get_height() / side:
			var one := all_.get_region(Rect2i(0, k * side, side, side))
			one.generate_mipmaps()
			each.append(one)
		_weave = Texture2DArray.new()
		_weave.create_from_images(each)
	return _weave


## four small numbers a corner, as the renderer takes them whole. A set packed before 2026-12-31 keeps the look it was passed with: its
## lamps never showed in its varnish, and they were set by eye without that.
func _felt(small: PackedByteArray, whole: bool) -> Variant:
	if not whole:
		return small
	var many := small.size() / 4
	var tall := int(ceil(many / 4096.0))
	small.resize(4096 * tall * 4)
	var i := Image.create_from_data(4096, tall, false, Image.FORMAT_RGBA8, small)
	i.convert(Image.FORMAT_RGBAF)
	return i.get_data().slice(0, many * 16).to_float32_array()


var _set: MeshInstance3D
var _glass: MeshInstance3D


## what shines in a set that says how it shines: [{"at": [x, y, z], "colour": [r, g, b], "much": 1.0}], twelve at most
func shine(list: Array) -> void:
	var at := PackedVector4Array()
	var tone := PackedVector3Array()
	for l: Dictionary in list.slice(0, 12):
		at.append(Vector4(l["at"][0], l["at"][1], l["at"][2], float(l.get("much", 1.0))))
		var c: Array = l.get("colour", [1.0, 0.6, 0.25])
		tone.append(Vector3(c[0], c[1], c[2]))
	for m: MeshInstance3D in [_set, _glass] + loose.values():
		if m != null:
			var sm := m.material_override as ShaderMaterial
			sm.set_shader_parameter("shines", at.size())
			sm.set_shader_parameter("shine_at", at)
			sm.set_shader_parameter("shine_colour", tone)


## planks and asphalt under rain: each level of them (from this height, to this height), and the mirror of the place it stands in (RealPlace.gd); the
## world's own heights
func wet(levels: Array, of: Dictionary) -> void:
	var at := PackedVector2Array()
	for l: Array in levels.slice(0, 4):
		at.append(Vector2(l[0], l[1]))
	var sm := _set.material_override as ShaderMaterial
	sm.set_shader_parameter("wets", at.size())
	sm.set_shader_parameter("wet_at", at)
	for k: String in of:
		sm.set_shader_parameter(k, of[k])

var loose: Dictionary = {}                 # name -> what hangs from a wire (StageLife.gd swings it)


## a door of the room turns on its hinge (the piece by that name whose "top" is the hinge), degrees
func swing(what: String, deg: float) -> void:
	if not loose.has(what):
		return
	var m: MeshInstance3D = loose[what]
	m.rotation.y = deg_to_rad(deg)
	(m.material_override as ShaderMaterial).set_shader_parameter("turned", Basis(Vector3.UP, m.rotation.y))


## the same room in another light, where it was lit twice: NAME.eve.bin beside NAME.set.bin (tools/splat/bungalow/comp.py). StageDay.gd brings it in
func load_eve(path: String) -> bool:
	if _set == null or not FileAccess.file_exists(path):
		return false
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null or f.get_buffer(4).get_string_from_ascii() != "MMPE":
		return false
	var h: Variant = JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	if not h is Dictionary:
		return false
	var raw := f.get_buffer(f.get_length() - f.get_position()).decompress(int(h["raw"]), FileAccess.COMPRESSION_GZIP)
	if raw.size() != int(h["raw"]):
		push_warning("SplatScene: %s is cut short" % path)
		return false
	var img := Image.create_from_data(int(h["wide"]), int(h["tall"]), true, Image.FORMAT_DXT1, raw)
	if img == null or img.is_empty():
		return false
	(_set.material_override as ShaderMaterial).set_shader_parameter("paint_eve", ImageTexture.create_from_image(img))
	return true


func set_material() -> ShaderMaterial:
	return null if _set == null else _set.material_override as ShaderMaterial

func load_walk(path: String) -> bool:
	# the one this machine baked from Andy's own paintings (tools/splat/packs/) is newer than the one that came along with the game
	var fine := path.replace(".walk.bin", ".fine.set.bin")
	if OS.get_environment("MM_SPLAT") not in ["dots", "old"] and FileAccess.file_exists(fine) and load_set(fine):
		return true
	if OS.get_environment("MM_SPLAT") != "dots" and load_set(path.replace(".walk.bin", ".set.bin")):
		return true
	var f := FileAccess.open(path, FileAccess.READ)
	var kind := "" if f == null else f.get_buffer(4).get_string_from_ascii()
	if kind == "MMS2":
		return _load_packed(f, path)
	if kind != "MMSW":
		push_warning("SplatScene: cannot read %s" % path)
		return false
	splat_count = f.get_32()
	var raw := f.get_buffer(f.get_length() - f.get_position()).decompress(splat_count * FLOATS * 4, FileAccess.COMPRESSION_GZIP)
	if raw.size() != splat_count * FLOATS * 4:
		push_warning("SplatScene: %s is cut short" % path)
		return false
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	_splats = _batch(raw, splat_count, quad, WALK_SHADER)
	_walk_camera()
	return true


func _walk_camera() -> void:
	if camera == null:
		camera = Camera3D.new()
		camera.near = 0.08
		camera.far = 520.0        # an exterior has its country round it
		add_child(camera)


## the same splats at 12 bytes each, kept on the card as three small pictures
func _load_packed(f: FileAccess, path: String) -> bool:
	splat_count = f.get_32()
	var side := f.get_32()
	var rows := f.get_32()
	var low := Vector3(f.get_float(), f.get_float(), f.get_float())
	var span := Vector3(f.get_float(), f.get_float(), f.get_float())
	var finest := f.get_float()
	var one := side * rows * 4
	var raw := f.get_buffer(f.get_length() - f.get_position()).decompress(one * 3, FileAccess.COMPRESSION_GZIP)
	if raw.size() != one * 3:
		push_warning("SplatScene: %s is cut short" % path)
		return false
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	var mat := ShaderMaterial.new()
	mat.shader = PACKED_SHADER
	var names := ["where_xy", "where_z_facing", "paint_size"]
	for i in 3:
		mat.set_shader_parameter(names[i], ImageTexture.create_from_image(
			Image.create_from_data(side, rows, false, Image.FORMAT_RGBA8, raw.slice(i * one, (i + 1) * one))))
	mat.set_shader_parameter("row", side)
	mat.set_shader_parameter("low", low)
	mat.set_shader_parameter("span", span)
	mat.set_shader_parameter("finest", finest)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_2D
	mm.mesh = quad
	mm.instance_count = splat_count
	_splats = MultiMeshInstance3D.new()
	_splats.multimesh = mm
	_splats.material_override = mat
	_splats.custom_aabb = AABB(low, span).grow(1.0)
	add_child(_splats)
	_walk_camera()
	return true


func set_look(look: String) -> void:
	_splats.visible = look != "voxel" or _voxels == null
	if _voxels != null:
		_voxels.visible = look == "voxel"


## a camera that goes somewhere: `where` along the way to `target` (0 stays,
## 1 arrives), looking at it by `turn`, through a lens `zoom` times longer
func look_at_thing(target: Vector3, where: float, turn: float, zoom: float, wander: Vector3) -> void:
	camera.position = target * where + wander
	var ahead := Vector3(0, 0, -target.length()).lerp(target, turn)
	ahead.y -= ahead.distance_to(camera.position) * 0.055 * turn / zoom      # the thing sits a little high: the words stand under it
	camera.look_at(ahead + wander * 0.4)
	camera.fov = rad_to_deg(2.0 * atan(tan(deg_to_rad(_fov) * 0.5) / zoom))


func drift(t: float) -> void:
	var a := TAU * t / period
	camera.position = Vector3(sin(a) * sway.x, sin(a * 2.0) * sway.y, (cos(a) - 1.0) * 0.5 * sway.z)
	camera.look_at(_aim + Vector3(camera.position.x * 0.35, 0.0, 0.0))


func _batch(data: PackedByteArray, count: int, mesh: Mesh, shader: Shader) -> MultiMeshInstance3D:
	var mat := ShaderMaterial.new()
	mat.shader = shader
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = count
	mm.buffer = data.to_float32_array()
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = mat
	mi.custom_aabb = AABB(Vector3(-300, -300, -300), Vector3(600, 600, 600))
	add_child(mi)
	return mi


## how far to the side the picture goes, as the tangent of the half angle
func reach() -> float:
	return _reach
