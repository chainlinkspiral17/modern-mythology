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
static var _rivers := {}                  # NAME -> its river by direction: {"picture": Texture2D, "is": how to look it up}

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
## how far the evening has gone on since it was painted, 0 to 1
var dusk := 0.0:
	set(v):
		if is_equal_approx(v, dusk):
			return
		dusk = v
		for m: ShaderMaterial in [mat, _sky.material_override if _sky != null else null]:
			if m != null:
				m.set_shader_parameter("dusk", v)
## how the air stands here: {"haze": [r, g, b, a metre], "mist":, "cold":, "swell":, "near_soft":, "ripple":, "breath":}
var air := {}:
	set(v):
		air = v
		for k: String in v:
			var x: Variant = Vector4(v[k][0], v[k][1], v[k][2], v[k][3]) if v[k] is Array else float(v[k])
			for m: ShaderMaterial in [mat, _sky.material_override if _sky != null else null]:
				if m != null:
					m.set_shader_parameter(k, x)
var thing: Node3D                         # what was lifted out of this shot, so that it can move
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


static func _picture(webp: PackedByteArray, small := false) -> Image:
	var im := Image.new()
	im.load_webp_from_buffer(webp)
	if small:
		im.convert(Image.FORMAT_RGB8)
		im.generate_mipmaps()
	return im


static func paints(place: String) -> Texture2DArray:
	if _paints.has(place):
		return _paints[place]
	var h := _read(WHERE + place + ".paints.bin")
	if h.is_empty():
		return null
	var parts: Array = h["parts"]
	var got := []
	got.resize(parts.size())
	var job := WorkerThreadPool.add_group_task(func(i: int) -> void: got[i] = _picture(h[parts[i][0]], true), parts.size(), -1, true)
	WorkerThreadPool.wait_for_group_task_completion(job)
	var all: Array[Image] = []
	for i in parts.size():
		if parts[i][0] == "mirror":
			_rivers[place] = {"picture": ImageTexture.create_from_image(got[i]), "is": h["river"]}
		else:
			all.append(got[i])
	var t := Texture2DArray.new()
	t.create_from_images(all)
	_paints[place] = t
	return t


## when the last scene of a place is over
static func forget(place: String) -> void:
	_paints.erase(place)
	_rivers.erase(place)


static func there(place: String, shot := "all") -> bool:
	return FileAccess.file_exists(WHERE + place + ".paints.bin") and FileAccess.file_exists("%s%s.%s.laid.bin" % [WHERE, place, shot])


## the slow half of load_place, which any thread may do ahead of time: the file unpacked and its pictures read
static func unpack(place: String, shot := "all") -> Dictionary:
	var h := _read("%s%s.%s.laid.bin" % [WHERE, place, shot])
	if h.is_empty():
		return h
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = (h["at"] as PackedByteArray).to_vector3_array()
	a[Mesh.ARRAY_CUSTOM0] = (h["paint"] as PackedByteArray).to_float32_array()      # whole floats: of the smaller kinds this renderer hands a shader only half
	a[Mesh.ARRAY_TEX_UV] = (h["uv"] as PackedByteArray).to_vector2_array()
	a[Mesh.ARRAY_INDEX] = (h["index"] as PackedByteArray).to_int32_array()
	h["shape"] = a
	if h.has("thing_at"):                      # something that can leave its painting (tools/splat/lift.py)
		var t := []
		t.resize(Mesh.ARRAY_MAX)
		t[Mesh.ARRAY_VERTEX] = (h["thing_at"] as PackedByteArray).to_vector3_array()
		t[Mesh.ARRAY_CUSTOM0] = (h["thing_paint"] as PackedByteArray).to_float32_array()
		t[Mesh.ARRAY_CUSTOM1] = (h["thing_was"] as PackedByteArray).to_float32_array()
		t[Mesh.ARRAY_TEX_UV] = (h["thing_uv"] as PackedByteArray).to_vector2_array()
		t[Mesh.ARRAY_INDEX] = (h["thing_index"] as PackedByteArray).to_int32_array()
		h["thing_shape"] = t
		if h.has("under_picture"):
			var u := []
			u.resize(Mesh.ARRAY_MAX)
			u[Mesh.ARRAY_VERTEX] = (h["under_at"] as PackedByteArray).to_vector3_array()
			u[Mesh.ARRAY_CUSTOM0] = (h["under_paint"] as PackedByteArray).to_float32_array()
			u[Mesh.ARRAY_TEX_UV] = (h["under_uv"] as PackedByteArray).to_vector2_array()
			u[Mesh.ARRAY_INDEX] = (h["under_index"] as PackedByteArray).to_int32_array()
			h["under_shape"] = u
	for part: String in ["sky", "light", "under_picture"]:
		if h.has(part):
			h[part] = _picture(h[part])
	return h


func load_place(place: String, shot := "all", h := {}) -> bool:
	if h.is_empty():
		h = unpack(place, shot)
	var pictures := paints(place)
	if h.is_empty() or pictures == null:
		return false
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, h["shape"], [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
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
	if _rivers.has(place):
		var r: Dictionary = _rivers[place]["is"]
		mat.set_shader_parameter("mirror", _rivers[place]["picture"])
		mat.set_shader_parameter("mirror_from", Vector4(r["from"][0], r["from"][1], r["level"], r["reach"]))
		mat.set_shader_parameter("mirror_near", Vector4(r["near"][0], r["near"][1], r["near"][2], r["near"][3]))
		mat.set_shader_parameter("mirror_turn", Vector2(r["turn"][0], r["turn"][1]))
		mat.set_shader_parameter("mirrors", 1.0)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	add_child(mi)
	if h.has("thing_shape"):
		var tm := ArrayMesh.new()
		tm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, h["thing_shape"], [], {}, (Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT))
		var look := mat.duplicate() as ShaderMaterial      # it wears the paint of the place it was painted at, wherever it is now
		look.shader = Shader.new()
		look.shader.code = PAINT.code.replace("at = VERTEX;", "at = CUSTOM1.xyz;")
		var stands := Vector3(h["thing"]["stands"][0], h["thing"]["stands"][1], h["thing"]["stands"][2])
		thing = Node3D.new()
		thing.name = String(h["thing"]["name"])
		thing.position = stands
		thing.set_meta("stands", stands)
		var body := MeshInstance3D.new()
		body.mesh = tm
		body.material_override = look
		body.position = -stands
		thing.add_child(body)
		add_child(thing)
		if h.has("under_shape"):               # the ground it stood on
			var um := ArrayMesh.new()
			um.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, h["under_shape"], [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
			var worn := mat.duplicate() as ShaderMaterial
			worn.shader = Shader.new()
			worn.shader.code = PAINT.code.replace("vec3 seen(int k, vec3 p, float soft) {", "uniform sampler2D clean : filter_linear_mipmap_anisotropic, repeat_disable;\nuniform vec4 part;\nvec4 bare_ground(int k, vec3 p, float soft) {\n	vec3 d = p - eye[k];\n	float z = max(-dot(d, back[k]), 0.01);\n	return texture(clean, (vec2(dot(d, across[k]) / z * 0.5 + 0.5, 0.5 - dot(d, above[k]) / z * 0.5) - part.xy) / part.zw, soft - sharp);\n}\n\nvec3 seen(int k, vec3 p, float soft) {\n	return bare_ground(k, p, soft).rgb;").replace("	ALBEDO = c;", "	ALBEDO = c;\n	ALPHA = bare_ground(which.x, at, 0.0).a;")
			var clean: Image = h["under_picture"]
			clean.generate_mipmaps()
			worn.set_shader_parameter("clean", ImageTexture.create_from_image(clean))
			var part: Array = h["under"]["part"]
			worn.set_shader_parameter("part", Vector4(part[0], part[1], part[2], part[3]))
			worn.render_priority = -10
			var under := MeshInstance3D.new()
			under.mesh = um
			under.material_override = worn
			add_child(under)
	if h.has("sky"):
		_sky = _dome(h["sky"])
		add_child(_sky)
	if h.has("light"):
		_sign = _letters(h["light"], h["sign"])
		add_child(_sign)
	neon = neon
	return true


## put away again, all but the paintings
func empty() -> void:
	for c: Node in get_children():
		c.queue_free()
	_sky = null
	_sign = null
	thing = null
	mat = null


func _process(_d: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if _sky != null and cam != null:           # it stays as far away as it was painted
		_sky.global_position = cam.global_position


func _dome(im: Image) -> MeshInstance3D:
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


func _letters(im: Image, w: Dictionary) -> MeshInstance3D:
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
