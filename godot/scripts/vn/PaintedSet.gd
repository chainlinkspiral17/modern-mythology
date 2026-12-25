extends Node3D
## PaintedSet — a place built from Andy's painted angles (draft 1, 2026-12-24).
##
##   load_place("v5_riverfront", "wide") -> bool     one shot's shape, or "all" for the whole place
##   neon      0..1  the sign and its red on the wet ground
##   clock     seconds; whoever films it may drive it
##
## The shape comes from assets/3d/splats/NAME.SHOT.laid.bin, the paintings from
## NAME.paints.bin, which every shot of the place shares (tools/splat/lay_paint.py,
## pack_place.py). Made for the renderer the game uses on the Deck: no light, no
## shadow, three look-ups a pixel.
## Draft 2 targets: SplatStage takes it in place of a splat file; the river mirrors.

const PAINT := preload("res://assets/shaders/laid_paint.gdshader")
const SKY := preload("res://assets/shaders/laid_sky.gdshader")
const WHERE := "res://assets/3d/splats/"
const NEON := """
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform sampler2D light : filter_linear_mipmap, repeat_disable;
uniform float neon = 1.0;
void fragment() {
	vec3 c = texture(light, UV).rgb + textureLod(light, UV, 4.0).rgb * 0.35;
	ALBEDO = c * c * neon * 1.1;
}
"""

static var _paints := {}                  # NAME -> Texture2DArray, kept while a scene of it is up

var mat: ShaderMaterial
var neon := 1.0:
	set(v):
		neon = v
		if mat != null:
			mat.set_shader_parameter("neon", v)
		if _sign != null:
			(_sign.material_override as ShaderMaterial).set_shader_parameter("neon", v)
var clock := 0.0:
	set(v):
		clock = v
		if mat != null:
			mat.set_shader_parameter("clock", v)
		if _sky != null:
			(_sky.material_override as ShaderMaterial).set_shader_parameter("clock", v)
var _sign: MeshInstance3D
var _sky: MeshInstance3D


## a file's header and its parts, unpacked
static func _read(path: String) -> Dictionary:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null or f.get_buffer(4).get_string_from_ascii() != "MML1":
		push_warning("PaintedSet: cannot read %s" % path)
		return {}
	var head: Dictionary = JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	for p: Array in head["parts"]:
		var raw := f.get_buffer(int(p[1]))
		head[p[0]] = raw if int(p[2]) == 0 else raw.decompress(int(p[2]), FileAccess.COMPRESSION_GZIP)
	return head


static func paints(place: String) -> Texture2DArray:
	if _paints.has(place):
		return _paints[place]
	var h := _read(WHERE + place + ".paints.bin")
	if h.is_empty():
		return null
	var all: Array[Image] = []
	for p: Array in h["parts"]:
		var im := Image.new()
		im.load_webp_from_buffer(h[p[0]])
		im.convert(Image.FORMAT_RGB8)
		im.generate_mipmaps()
		all.append(im)
	var t := Texture2DArray.new()
	t.create_from_images(all)
	_paints[place] = t
	return t


## when the last scene of a place is over
static func forget(place: String) -> void:
	_paints.erase(place)


func load_place(place: String, shot := "all") -> bool:
	var h := _read("%s%s.%s.laid.bin" % [WHERE, place, shot])
	var pictures := paints(place)
	if h.is_empty() or pictures == null:
		return false
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = (h["at"] as PackedByteArray).to_vector3_array()
	a[Mesh.ARRAY_CUSTOM0] = (h["paint"] as PackedByteArray).to_float32_array()      # whole floats: of the smaller kinds this renderer hands a shader only half
	a[Mesh.ARRAY_TEX_UV] = (h["uv"] as PackedByteArray).to_vector2_array()
	a[Mesh.ARRAY_INDEX] = (h["index"] as PackedByteArray).to_int32_array()
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	mat = ShaderMaterial.new()
	mat.shader = PAINT
	mat.set_shader_parameter("paints", pictures)
	var eye := PackedVector3Array()
	var across := PackedVector3Array()
	var above := PackedVector3Array()
	var back := PackedVector3Array()
	for c: Array in h["cams"]:
		eye.append(Vector3(c[0], c[1], c[2]))
		across.append(Vector3(c[3], c[6], c[9]) / float(c[12]))
		above.append(Vector3(c[4], c[7], c[10]) / float(c[13]))
		back.append(Vector3(c[5], c[8], c[11]))
	mat.set_shader_parameter("eye", eye)
	mat.set_shader_parameter("across", across)
	mat.set_shader_parameter("above", above)
	mat.set_shader_parameter("back", back)
	mat.set_shader_parameter("own", float(pictures.get_layers() - 1))
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	add_child(mi)
	if h.has("sky"):
		_sky = _dome(h["sky"])
		add_child(_sky)
	if h.has("light"):
		_sign = _letters(h["light"], h["sign"])
		add_child(_sign)
	neon = neon
	return true


func _process(_d: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if _sky != null and cam != null:           # it stays as far away as it was painted
		_sky.global_position = cam.global_position


func _dome(webp: PackedByteArray) -> MeshInstance3D:
	var im := Image.new()
	im.load_webp_from_buffer(webp)
	var ball := SphereMesh.new()
	ball.radius = 480.0
	ball.height = 960.0
	ball.radial_segments = 96
	ball.rings = 48
	var m := ShaderMaterial.new()
	m.shader = SKY
	m.set_shader_parameter("sky", ImageTexture.create_from_image(im))
	m.render_priority = -100
	var mi := MeshInstance3D.new()
	mi.mesh = ball
	mi.material_override = m
	mi.extra_cull_margin = 16000.0
	return mi


func _letters(webp: PackedByteArray, w: Dictionary) -> MeshInstance3D:
	var im := Image.new()
	im.load_webp_from_buffer(webp)
	im.generate_mipmaps()
	var o := Vector3(w["corner"][0], w["corner"][1], w["corner"][2])
	var r := Vector3(w["across"][0], w["across"][1], w["across"][2])
	var d := Vector3(w["down"][0], w["down"][1], w["down"][2])
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = PackedVector3Array([o, o + r, o + r + d, o + d])
	a[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])
	a[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = NEON
	m.set_shader_parameter("light", ImageTexture.create_from_image(im))
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = m
	mat.set_shader_parameter("sign_at", o + (r + d) * 0.5)
	return mi
