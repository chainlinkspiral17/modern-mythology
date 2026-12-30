extends MeshInstance3D
## RealThings — what stands about in a room, as things (draft 1, 2026-12-30): books one by one, pots, pillows, plants leaf by leaf, plates and jars.
##
## Andy: "Never do this: fake a 3D set in Modern Mythology with flat 2D pictures." A shelf of books that is one block wearing a painting of books smears as soon as
## the camera passes it. These are built after his paintings (tools/splat/things) and lie beside the room's own pack: NAME.things.bin next to NAME.set.bin, on the Drive.
##
##   RealThings.beside("res://assets/3d/splats/v6_maya_bedroom.set.bin") -> the node, or null

const LOOK := preload("res://assets/shaders/real_thing.gdshader")


static func beside(pack: String) -> MeshInstance3D:
	var path := pack.replace(".fine.set.bin", ".things.bin").replace(".set.bin", ".things.bin")
	if path == pack or not FileAccess.file_exists(path):
		return null
	var n: MeshInstance3D = load("res://scripts/vn/RealThings.gd").new()
	if n.call("_read", path):
		return n
	n.free()
	return null


func _read(path: String) -> bool:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null or f.get_buffer(4).get_string_from_ascii() != "MTH1":
		return false
	var h: Variant = JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	if not h is Dictionary:
		return false
	var raw := f.get_buffer(int(h["packed"])).decompress(int(h["raw"]), FileAccess.COMPRESSION_GZIP)
	var img := Image.new()
	if raw.size() != int(h["raw"]) or img.load_webp_from_buffer(f.get_buffer(f.get_length() - f.get_position())) != OK:
		push_warning("RealThings: %s is cut short" % path)
		return false
	img.generate_mipmaps()
	var n := int(h["points"])
	var low := Vector3(h["low"][0], h["low"][1], h["low"][2])
	var span := Vector3(h["span"][0], h["span"][1], h["span"][2]) / 65535.0
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var c := PackedColorArray()
	v.resize(n)
	uv.resize(n)
	c.resize(n)
	for i in n:
		v[i] = low + span * Vector3(raw.decode_u16(i * 6), raw.decode_u16(i * 6 + 2), raw.decode_u16(i * 6 + 4))
		uv[i] = Vector2(raw.decode_u16(n * 6 + i * 4), raw.decode_u16(n * 6 + i * 4 + 2)) / 65535.0
		c[i] = Color8(raw[n * 10 + i * 4], raw[n * 10 + i * 4 + 1], raw[n * 10 + i * 4 + 2], raw[n * 10 + i * 4 + 3])
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_COLOR] = c
	a[Mesh.ARRAY_INDEX] = raw.slice(n * 14).to_int32_array()
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	mesh = m
	var mat := ShaderMaterial.new()
	mat.shader = LOOK
	mat.set_shader_parameter("sheet", ImageTexture.create_from_image(img))
	mat.set_shader_parameter("top", float(h["top"]))
	material_override = mat
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = 0.2
	return true
