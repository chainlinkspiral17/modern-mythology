extends Node3D
## ReliefSet — one of Andy's paintings, untouched, as a place a camera can move a
## little in (draft 1, 2026-12-26). The sky, what stands before it, and whatever
## is close (a mailbox, a car, a lamp post) each on a sheet of its own depth.
##
##   load_place("v6_meadowlark_circle", "r18") -> bool
##   clock, dusk, neon, air      as PaintedSet has them, so PlaceOpening plays either
##
## The sheets come from assets/3d/splats/NAME.rK.relief.bin (tools/splat/relief_paint.py).
## They are drawn far to near, so the camera has to stay near the painted spot.
## Draft 2 targets: sheets that hide a figure walking behind them.

const PaintedSet := preload("res://scripts/vn/PaintedSet.gd")
const LOOK := preload("res://assets/shaders/relief.gdshader")

static var _kept := {}                    # "NAME.rK" -> {"meshes": [], "mats": []}, while a scene of it is up

var mat: ShaderMaterial                   # the sheet with most of the picture
var mats: Array[ShaderMaterial] = []
var neon := 1.0
var come := 1.0:                          # a print in its tray: 0 is blank paper, 1 is the whole picture (the sheet that "develops")
	set(v):
		come = v
		for m in mats:
			m.set_shader_parameter("come", v)
var air := {}
var clock := 0.0:
	set(v):
		clock = v
		for m in mats:
			m.set_shader_parameter("clock", v)
var dusk := 0.0:
	set(v):
		dusk = v
		for m in mats:
			m.set_shader_parameter("dusk", v)


static func there(place: String, which: String) -> bool:
	return FileAccess.file_exists("%s%s.%s.relief.bin" % [PaintedSet.WHERE, place, which])


static func forget(place: String) -> void:
	for k: String in _kept.keys():
		if k.begins_with(place + "."):
			_kept.erase(k)


## the slow half, which any thread may do ahead of time
static func unpack(place: String, which: String) -> Dictionary:
	if _kept.has(place + "." + which):
		return {"kept": true}
	var h := PaintedSet._read("%s%s.%s.relief.bin" % [PaintedSet.WHERE, place, which])
	for i in (h.get("sheets", []) as Array).size():
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = (h["at%d" % i] as PackedByteArray).to_vector3_array()
		a[Mesh.ARRAY_TEX_UV] = (h["uv%d" % i] as PackedByteArray).to_vector2_array()
		a[Mesh.ARRAY_INDEX] = (h["index%d" % i] as PackedByteArray).to_int32_array()
		h["at%d" % i] = a
		for part: String in ["paint", "what"]:
			if h.has("%s%d" % [part, i]):
				var im := Image.new()
				im.load_webp_from_buffer(h["%s%d" % [part, i]])
				im.generate_mipmaps()
				h["%s%d" % [part, i]] = im
	if h.has("whole"):
		var w := Image.new()
		w.load_webp_from_buffer(h["whole"])
		w.generate_mipmaps()
		h["whole"] = w
	if h.has("solid"):
		var b := []
		b.resize(Mesh.ARRAY_MAX)
		b[Mesh.ARRAY_VERTEX] = (h["at_s"] as PackedByteArray).to_vector3_array()
		b[Mesh.ARRAY_INDEX] = (h["index_s"] as PackedByteArray).to_int32_array()
		h["at_s"] = b
	return h


## the painting for something else to wear: a shader's "paint", "eye", "eye_way" and "eye_wide" (relief.gdshader, thrown)
func throw_on(m: ShaderMaterial) -> void:
	for k: String in ["paint", "eye", "eye_way", "eye_wide"]:
		m.set_shader_parameter(k, mat.get_shader_parameter(k))
	if _whole != null:
		m.set_shader_parameter("paint", _whole)
	if mat.get_shader_parameter("eye") != null:
		m.set_shader_parameter("eye", (mat.get_shader_parameter("eye") as Vector3) + position)


var _whole: Texture2D                     # the painting before anything was cut from it
static var _front: Shader
static var _hides: Shader

func load_place(place: String, which: String, h := {}) -> bool:
	var key := place + "." + which
	if not _kept.has(key):
		if h.is_empty() or h.has("kept"):
			h = unpack(place, which)
		if h.is_empty():
			return false
		var k := {"meshes": [], "skins": []}
		var sheets: Array = h["sheets"]
		for i in sheets.size():
			var mesh := ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, h["at%d" % i])
			var m := ShaderMaterial.new()
			m.shader = LOOK
			m.set_shader_parameter("paint", ImageTexture.create_from_image(h["paint%d" % i]))
			m.set_shader_parameter("clear", 1.0 if sheets[i]["clear"] else 0.0)
			m.set_shader_parameter("sky", 1.0 if i == 0 else 0.0)
			m.set_shader_parameter("outside", 1.0 if sheets[i].get("out", false) else 0.0)
			m.set_shader_parameter("size", Vector2(sheets[i]["size"][0], sheets[i]["size"][1]))
			m.set_shader_parameter("develops", 1.0 if sheets[i].get("develops", false) else 0.0)
			if sheets[i]["what"]:
				m.set_shader_parameter("what", ImageTexture.create_from_image(h["what%d" % i]))
				m.set_shader_parameter("stirs", 1.0)
			m.render_priority = -60 + i
			k["meshes"].append(mesh)
			k["skins"].append(m)
			if sheets[i].get("hides", false):        # once more with the people, by its depth: it hides who is behind it or under it
				if _hides == null:
					_hides = Shader.new()
					_hides.code = LOOK.code.replace("depth_draw_never", "depth_draw_opaque").replace("ALPHA = clear > 0.5 ? c.a : 1.0;", "ALPHA = c.a; ALPHA_SCISSOR_THRESHOLD = 0.6;")
				var o: ShaderMaterial = m.duplicate()
				o.shader = _hides
				o.render_priority = 0
				k["meshes"].append(mesh)
				k["skins"].append(o)
		var e: Array = h.get("eye", [])
		if not e.is_empty():
			var way := Basis(Vector3(e[3], e[6], e[9]), Vector3(e[4], e[7], e[10]), Vector3(e[5], e[8], e[11]))
			for m: ShaderMaterial in k["skins"]:
				m.set_shader_parameter("eye", Vector3(e[0], e[1], e[2]))
				m.set_shader_parameter("eye_way", way)
				m.set_shader_parameter("eye_wide", Vector2(e[12], e[13]))
		if h.has("whole"):
			k["whole"] = ImageTexture.create_from_image(h["whole"])
		if h.has("solid"):                       # drawn with the people, so that it hides what is under it
			if _front == null:
				_front = Shader.new()
				_front.code = LOOK.code.replace("depth_draw_never", "depth_draw_opaque").replace("vec2 uv = UV;", "vec2 uv = thrown(at);").replace("sun_tone.r > 0.001", "false").replace("ALPHA = clear > 0.5 ? c.a : 1.0;", "")
			var mesh := ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, h["at_s"])
			var m: ShaderMaterial = (k["skins"][1] as ShaderMaterial).duplicate()
			m.shader = _front
			m.render_priority = 0
			m.set_shader_parameter("stirs", 0.0)
			k["meshes"].append(mesh)
			k["skins"].append(m)
		_kept[key] = k
	for i in (_kept[key]["meshes"] as Array).size():
		var mi := MeshInstance3D.new()
		mi.mesh = _kept[key]["meshes"][i]
		mi.material_override = _kept[key]["skins"][i]
		mi.extra_cull_margin = 16000.0
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		mats.append(_kept[key]["skins"][i])
	mat = mats[mini(1, mats.size() - 1)]
	_whole = _kept[key].get("whole")
	return true
