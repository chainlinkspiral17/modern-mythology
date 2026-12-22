extends Node
## model_probe — what the GAME paints a character model with (2026-12-22).
##
## The user, of Graciela and Sam on the Steam Machine: "Still white" after the
## maps were made the models' own (pass 823). This answers it on the machine
## itself, three ways for each model, and prints one short block per model:
##   FILE    the GLB read straight from disk (Godot's runtime glTF reader):
##           what the model CARRIES — its colour map's size and mean colour;
##   IMPORT  the GLB as the game loads it (the editor's import): the colour
##           map the game uses, its file, size and mean colour;
##   PORTRAIT the model loaded into the VN's Portrait3D: the material the
##           portrait actually draws with, and its colour map.
## A white model is then WHITE IN THE FILE, LOST IN THE IMPORT, or LOST IN
## THE PORTRAIT, and the block says which.
##
##   bash godot/tools/model_probe.sh graciela_ramos sam_miller alberto

const HEROES := "res://assets/3d/characters/heroes/"
const PORTRAIT_SCENE := "res://scenes/vn/Portrait3D.tscn"


func _ready() -> void:
	var slugs: PackedStringArray = PackedStringArray()
	for a: String in OS.get_cmdline_user_args():
		if not a.begins_with("-"):
			slugs.append(a)
	if slugs.is_empty():
		slugs = PackedStringArray(["graciela_ramos", "sam_miller", "alberto"])
	print("MODEL_PROBE · Godot %s · %s" % [Engine.get_version_info().get("string", "?"), RenderingServer.get_video_adapter_name()])
	for slug: String in slugs:
		await _probe(slug)
	print("MODEL_PROBE · done")
	get_tree().quit()


func _probe(slug: String) -> void:
	var path: String = HEROES + slug + ".glb"
	print("── %s" % slug)
	if not FileAccess.file_exists(path):
		print("   no file %s" % path)
		return
	print("   FILE     " + _file_report(path))
	print("   IMPORT   " + _import_report(path))
	print("   PORTRAIT " + await _portrait_report(path))


func _file_report(path: String) -> String:
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	var err: int = doc.append_from_file(ProjectSettings.globalize_path(path), st)
	if err != OK:
		return "the glTF reader refused the file (error %d)" % err
	var root: Node = doc.generate_scene(st)
	if root == null:
		return "no scene in the file"
	var out: String = _materials_report(root, false)
	root.free()
	return "%d picture(s) in the file · %s" % [st.get_images().size(), out]


func _import_report(path: String) -> String:
	var ps: PackedScene = ResourceLoader.load(path, "", ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
	if ps == null:
		return "the game cannot load it (not imported?)"
	var root: Node = ps.instantiate()
	var out: String = _materials_report(root, false)
	root.free()
	return out


func _portrait_report(path: String) -> String:
	var packed: PackedScene = load(PORTRAIT_SCENE) as PackedScene
	if packed == null:
		return "no Portrait3D scene"
	var p3d: Node = packed.instantiate()
	add_child(p3d)
	await get_tree().process_frame
	var ok: bool = bool(p3d.call("load_character", path))
	await get_tree().process_frame
	var out: String = "load_character failed"
	var cur: Variant = p3d.get("_current_character")
	if ok and cur is Node:
		out = _materials_report(cur as Node, true)
	p3d.queue_free()
	await get_tree().process_frame
	return out


func _materials_report(root: Node, overrides: bool) -> String:
	var parts: PackedStringArray = PackedStringArray()
	var stack: Array[Node] = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for c: Node in n.get_children():
			stack.append(c)
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi == null or mi.mesh == null:
			continue
		for si: int in range(mi.mesh.get_surface_count()):
			var m: Material = mi.get_surface_override_material(si) if overrides else null
			if m == null:
				m = mi.mesh.surface_get_material(si)
			parts.append(_material_line(m))
	if parts.is_empty():
		return "NO MESH"
	return " | ".join(parts)


func _material_line(m: Material) -> String:
	if m == null:
		return "NO MATERIAL (draws white)"
	var tex: Texture2D = null
	var kind: String = m.get_class()
	var colour: Color = Color.WHITE
	if m is BaseMaterial3D:
		var bm: BaseMaterial3D = m
		tex = bm.albedo_texture
		colour = bm.albedo_color
	elif m is ShaderMaterial:
		var sm: ShaderMaterial = m
		var v: Variant = sm.get_shader_parameter("albedo_tex")
		tex = v as Texture2D
		kind = "ShaderMaterial(%s)" % (sm.shader.resource_path.get_file() if sm.shader != null else "?")
	if tex == null:
		return "%s · NO COLOUR MAP (draws its flat colour %s)" % [kind, colour.to_html(false)]
	return "%s · colour map %s %dx%d · mean %s" % [kind, tex.resource_path.get_file() if tex.resource_path != "" else "(embedded)",
		tex.get_width(), tex.get_height(), _mean(tex)]


func _mean(tex: Texture2D) -> String:
	var img: Image = tex.get_image()
	if img == null:
		return "unreadable"
	if img.is_compressed():
		img.decompress()
	img.resize(24, 24)
	var r: float = 0.0
	var g: float = 0.0
	var b: float = 0.0
	for y: int in range(24):
		for x: int in range(24):
			var c: Color = img.get_pixel(x, y)
			r += c.r
			g += c.g
			b += c.b
	var n: float = 576.0
	var mean := Color(r / n, g / n, b / n)
	var verdict: String = "  (near WHITE)" if mean.v > 0.85 and mean.s < 0.12 else ""
	return "#%s%s" % [mean.to_html(false), verdict]
