extends Node
## Photographs a 3D place of the game from many spots along a walk, each with
## its distances, for tools/splat/views_to_splat.py to turn into splats the
## camera can travel through (draft 1, 2026-12-24):
##
##   MM_NO_POST=1 godot --path godot --rendering-driver opengl3 --resolution 1280x720 \
##     res://tools/splat/PlaceCapture.tscn -- --preset diner_interior --walk "7,1.6,1;-4,1.5,-1" --out DIR [--part 0/2]

const DEEP := """
shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float reach = 50.0;      // how far the distances go: 50 m in a room, hundreds outdoors
uniform sampler2D dep : hint_depth_texture, filter_nearest, repeat_disable;
void vertex() { POSITION = vec4(VERTEX.xy, 1.0, 1.0); }
void fragment() {
	float d = texture(dep, SCREEN_UV).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4(vec3(SCREEN_UV, d) * 2.0 - 1.0, 1.0);
	// three digits of 96 steps, kept out of the darks, where the renderer bends them
	float k = clamp(-v.z / v.w, 0.0, reach) / reach * 884735.0;
	ALBEDO = (64.0 + 2.0 * vec3(floor(k / 9216.0), floor(mod(k, 9216.0) / 96.0), floor(mod(k, 96.0)))) / 255.0;
}
"""


var _reach := 50.0


func _ready() -> void:
	var args := {}
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1]
	_reach = float(args.get("reach", "50"))
	add_to_group("trip_local")
	if args.has("stage"):
		await _stage(args)
		return
	var bg: Control = (load("res://scenes/vn/Background3D.tscn") as PackedScene).instantiate()
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	if not bg.call("load_location", String(args["preset"])):
		get_tree().quit(1)
		return
	bg.call("set_paint", float(args.get("paint", "1")))
	for who: Node in bg.find_children("Hero*", "Node3D", true, false):     # places only; the people stand in it live
		if not String(who.name).begins_with("HeroArt_"):       # HeroArt_ is Andy's own artwork laid on signs and posters: that belongs to the place
			(who as Node3D).visible = false
	for pat: String in ["*_NPC_*", "StJude_Daddy*", "StJude_Mother*", "StJude_Boy*", "StJude_Man_*", "StJude_Lady_*", "StJude_Couple_*", "*CrowBird*", "*_Cat_*", "*_Dog_*"]:
		for who: Node in bg.find_children(pat, "Node3D", true, false):
			(who as Node3D).visible = false
	for i in 20:
		await get_tree().process_frame
	var vp: SubViewport = bg.get_node("SubViewport")
	if args.has("add"):                       # things the set lacks and the painting has
		_shapes(String(args["add"]), vp)
	var cam: Camera3D = bg.call("get_camera")
	cam.far = maxf(cam.far, _reach * 1.25)
	cam.cull_mask &= ~(1 << 19)                # the white twins of that artwork (HeroArt.ART_LAYER) are for the game's own mask
	if args.has("light"):                     # a room too dark or too red to show its shapes: plain daylight while it is photographed
		_work_light(vp, cam)
	if args.has("drop"):                      # things of the set that this place is painted without
		for pat: String in String(args["drop"]).split(",", false):
			for it: Node in vp.find_children(pat, "Node3D", true, false):
				(it as Node3D).visible = false
	var plain := Environment.new()
	plain.background_mode = Environment.BG_COLOR
	plain.background_color = Color.BLACK
	var quad := _deep_quad(cam)
	if args.has("mesh"):                      # the set's own shape, for paint_set.py
		_dump(vp, String(args["mesh"]))
		get_tree().quit(0)
		return
	if args.has("at"):                        # named angles instead of a walk: "x,y,z,pitch,yaw,fov; …"
		if args.has("size"):                   # the picture is this big whatever the window is
			(vp.get_parent() as SubViewportContainer).stretch = false
			vp.size = Vector2i(int(String(args["size"]).get_slice("x", 0)), int(String(args["size"]).get_slice("x", 1)))
		await _angles(String(args["at"]), String(args["out"]), func(p: Vector3, r: Vector3, f: float) -> void: bg.call("set_camera_vantage", p, r, f), vp, cam, quad, plain)
		get_tree().quit(0)
		return
	# the walk, a stop every `step` metres
	var curve := Curve3D.new()
	for p: String in String(args["walk"]).split(";"):
		var c := p.split_floats(",")
		curve.add_point(Vector3(c[0], c[1], c[2]))
	var step := float(args.get("step", "1.1"))
	var n := int(curve.get_baked_length() / step) + 1
	var part := String(args.get("part", "0/1")).split("/")
	var views: Array = []
	var fov := float(args.get("fov", "78"))
	var k := -1
	for i in n:
		var at := curve.sample_baked(i * step)
		var ahead := curve.sample_baked(minf((i + 1) * step, curve.get_baked_length())) - curve.sample_baked(maxf((i - 1) * step, 0.0))
		var yaw0 := atan2(-ahead.x, -ahead.z)
		for r: Vector2 in [Vector2(0, -0.12), Vector2(1.25, -0.10), Vector2(-1.25, -0.10), Vector2(2.5, -0.1), Vector2(0.6, -0.75), Vector2(-0.6, 0.45)]:
			k += 1
			if k % int(part[1]) != int(part[0]):
				continue
			var rot := Vector3(r.y, yaw0 + r.x, 0)
			var pos := at + Vector3(0, [0.0, -0.45, 0.35][k % 3], 0)
			bg.call("set_camera_vantage", pos, rot, fov)
			for f in 2:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			vp.get_texture().get_image().save_png("%s/v%03d.png" % [args["out"], k])
			quad.visible = true
			cam.environment = plain
			for l: Node in vp.find_children("*", "CanvasLayer", true, false):
				(l as CanvasLayer).visible = false
			for f in 2:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			vp.get_texture().get_image().save_png("%s/d%03d.png" % [args["out"], k])
			quad.visible = false
			cam.environment = null
			(vp.get_node("PaintedPass") as CanvasLayer).visible = true
			views.append({"k": k, "pos": [pos.x, pos.y, pos.z], "rot": [rot.x, rot.y], "fov": cam.fov, "keep": cam.keep_aspect})
			var f := FileAccess.open("%s/views%s.json" % [args["out"], part[0]], FileAccess.WRITE)
			f.store_string(JSON.stringify(views))
			f.close()
	get_tree().quit(0)


# every asked-for angle: the picture (v###.png) and its distances (d###.png)
func _angles(list: String, out: String, aim: Callable, vp: SubViewport, cam: Camera3D, quad: MeshInstance3D, plain: Environment) -> void:
	var views: Array = []
	for one: String in list.split(";", false):
		var c := one.split_floats(",")
		var k := views.size()
		var fov: float = c[5] if c.size() > 5 else 60.0
		aim.call(Vector3(c[0], c[1], c[2]), Vector3(c[3], c[4], 0), fov)
		for f in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		vp.get_texture().get_image().save_png("%s/v%03d.png" % [out, k])
		quad.visible = true
		var was: Environment = cam.environment
		cam.environment = plain
		var shown: Array = []
		for l: Node in vp.find_children("*", "CanvasLayer", true, false):
			if (l as CanvasLayer).visible:
				shown.append(l)
			(l as CanvasLayer).visible = false
		for f in 2:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		vp.get_texture().get_image().save_png("%s/d%03d.png" % [out, k])
		var glass := _solid_glass(vp)            # once more with the glass solid: what is seen through a pane is marked so
		if not glass.is_empty():
			for f in 2:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			vp.get_texture().get_image().save_png("%s/g%03d.png" % [out, k])
			for back: Callable in glass:
				back.call()
		quad.visible = false
		cam.environment = was
		for l: CanvasLayer in shown:
			l.visible = true
		views.append({"k": k, "pos": [c[0], c[1], c[2]], "rot": [c[3], c[4]], "fov": cam.fov, "keep": cam.keep_aspect})
	var file := FileAccess.open(out + "/views.json", FileAccess.WRITE)
	file.store_string(JSON.stringify(views))
	file.close()


## makes every pane solid for one picture; returns what puts them back
func _solid_glass(vp: Node) -> Array:
	var back: Array = []
	for mi: MeshInstance3D in vp.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null or not mi.is_visible_in_tree():
			continue
		for i in mi.mesh.get_surface_count():
			var m := mi.get_active_material(i) as BaseMaterial3D
			if m == null or m.transparency != BaseMaterial3D.TRANSPARENCY_ALPHA or m.blend_mode != BaseMaterial3D.BLEND_MODE_MIX:
				continue
			var solid := StandardMaterial3D.new()
			solid.cull_mode = m.cull_mode
			if mi.material_override != null:
				var was_all := mi.material_override
				mi.material_override = solid
				back.append(func() -> void: mi.material_override = was_all)
				break
			var was := mi.get_surface_override_material(i)
			mi.set_surface_override_material(i, solid)
			back.append(func() -> void: mi.set_surface_override_material(i, was))
	return back


## The painter only takes shapes from these pictures, so a darkroom may be photographed with the lights on.
func _work_light(vp: Node, cam: Camera3D) -> void:
	for l: Node in vp.find_children("*", "Light3D", true, false):
		(l as Light3D).visible = false
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.7, 0.72, 0.76)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.86, 0.88, 0.94)
	env.ambient_light_energy = 0.6
	cam.environment = env
	for turn: Vector3 in [Vector3(-58, 34, 0), Vector3(-20, -140, 0)]:
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = turn
		sun.light_energy = 0.55 if turn.x < -30.0 else 0.25
		vp.add_child(sun)


func _deep_quad(cam: Camera3D) -> MeshInstance3D:
	var quad := MeshInstance3D.new()
	quad.mesh = QuadMesh.new()
	(quad.mesh as QuadMesh).size = Vector2(2, 2)
	quad.extra_cull_margin = 16000.0
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = DEEP
	m.set_shader_parameter("reach", _reach)
	m.render_priority = 127
	quad.material_override = m
	quad.visible = false
	cam.add_child(quad)
	quad.position.z = -1.0
	return quad


# a plain blocking from tools/splat/stages.py: shapes that say where things stand
func _stage(args: Dictionary) -> void:
	var size := String(args.get("size", "1536x864"))
	var vp := SubViewport.new()
	vp.size = Vector2i(int(size.get_slice("x", 0)), int(size.get_slice("x", 1)))
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var cam := Camera3D.new()
	cam.near = 0.05
	cam.far = maxf(400.0, _reach * 1.25)
	vp.add_child(cam)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.7, 0.72, 0.76)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.8, 0.84, 0.92)
	env.environment.ambient_light_energy = 0.55
	vp.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-52, 34, 0)
	sun.light_energy = 0.75
	vp.add_child(sun)
	_shapes(String(args["stage"]), vp)
	for pat: String in String(args.get("drop", "")).split(",", false):
		for it: Node in vp.find_children(pat, "Node3D", true, false):
			(it as Node3D).visible = false
	if args.has("add"):                       # the country round it (land.py)
		_shapes(String(args["add"]), vp)
	cam.current = true
	if args.has("mesh"):
		for i in 5:
			await get_tree().process_frame
		_dump(vp, String(args["mesh"]))
		get_tree().quit(0)
		return
	var plain := Environment.new()
	plain.background_mode = Environment.BG_COLOR
	plain.background_color = Color.BLACK
	await _angles(String(args["at"]), String(args["out"]), func(p: Vector3, r: Vector3, f: float) -> void:
		cam.position = p
		cam.rotation = r
		cam.fov = f, vp, cam, _deep_quad(cam), plain)
	get_tree().quit(0)


func _shapes(path: String, into: Node) -> void:
	if path.ends_with(".glb"):                  # a built set that no room of the game uses yet
		var doc := GLTFDocument.new()
		var state := GLTFState.new()
		if doc.append_from_file(path, state) != OK:
			push_error("PlaceCapture: no model " + path)
			get_tree().quit(1)
			return
		var root := doc.generate_scene(state)
		into.add_child(root)
		(load("res://scripts/VertexColorGuard.gd") as GDScript).call("apply", root)
		(load("res://scripts/LocaleGlass.gd") as GDScript).call("apply", root)
		return
	for it: Array in JSON.parse_string(FileAccess.get_file_as_string(path)):
		var mi := MeshInstance3D.new()
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(String(it[10]))
		mat.roughness = 1.0
		var s := Vector3(it[4], it[5], it[6])
		match String(it[0]):
			"cyl", "cone":
				var c := CylinderMesh.new()
				c.top_radius = 0.5 if it[0] == "cyl" else 0.0
				c.bottom_radius = 0.5
				c.height = 1.0
				c.radial_segments = 28
				mi.mesh = c
			"ball", "dome":
				var b := SphereMesh.new()
				b.radius = 0.5
				b.height = 1.0
				mi.mesh = b
				if it[0] == "dome":
					mat.cull_mode = BaseMaterial3D.CULL_FRONT
					mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			_:
				mi.mesh = BoxMesh.new()
				if it[0] == "pane":
					mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
					mat.albedo_color.a = 0.28
		mi.material_override = mat
		mi.transform = Transform3D(Basis.from_euler(Vector3(deg_to_rad(it[8]), deg_to_rad(it[7]), deg_to_rad(it[9]))).scaled_local(s), Vector3(it[1], it[2], it[3]))
		into.add_child(mi)


## Every solid triangle of the set where it stands, and its glass apart. FILE.json says what they are
## (name, triangles, colour, "glass", "both" sides seen), FILE.bin holds nine f32 a triangle.
func _dump(root: Node, path: String) -> void:
	var what: Array = []
	var out := FileAccess.open(path + ".bin", FileAccess.WRITE)
	for n: Node in root.find_children("*", "GeometryInstance3D", true, false):
		var g := n as GeometryInstance3D
		if not g.is_visible_in_tree() or g.transparency > 0.95 or String(g.get_parent().name).begins_with("HeroArt_"):      # an artwork's white twin and its back lie in the plane of the artwork itself
			continue
		var mesh: Mesh = null
		var places: Array[Transform3D] = []
		if g is MeshInstance3D:
			mesh = (g as MeshInstance3D).mesh
			places = [g.global_transform]
		elif g is MultiMeshInstance3D and (g as MultiMeshInstance3D).multimesh != null:
			var mm := (g as MultiMeshInstance3D).multimesh
			mesh = mm.mesh
			for i in (mm.instance_count if mm.visible_instance_count < 0 else mm.visible_instance_count):
				places.append(g.global_transform * mm.get_instance_transform(i))
		if mesh == null or g.extra_cull_margin > 10000.0:
			continue
		for i in mesh.get_surface_count():
			var m: Material = g.material_override
			if m == null and g is MeshInstance3D:
				m = (g as MeshInstance3D).get_active_material(i)
			elif m == null:
				m = mesh.surface_get_material(i)
			var kind := "solid"
			var col := Color(0.5, 0.5, 0.5)
			var both := false
			if m is BaseMaterial3D:
				var b := m as BaseMaterial3D
				col = b.albedo_color
				both = b.cull_mode == BaseMaterial3D.CULL_DISABLED
				if b.blend_mode != BaseMaterial3D.BLEND_MODE_MIX or b.no_depth_test:
					continue
				if b.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA:
					kind = "glass"
			elif m is ShaderMaterial and (m as ShaderMaterial).shader != null:
				var code := (m as ShaderMaterial).shader.code
				both = code.contains("cull_disabled")
				if code.contains("blend_add") or code.contains("depth_draw_never") or code.contains("depth_test_disabled") or code.contains("POSITION ="):
					continue
				if code.contains("ALPHA =") and not code.contains("ALPHA_SCISSOR") and not code.contains("discard"):
					kind = "glass"
			var a := mesh.surface_get_arrays(i)
			if a.is_empty() or a[Mesh.ARRAY_VERTEX] == null or (mesh is ArrayMesh and (mesh as ArrayMesh).surface_get_primitive_type(i) != Mesh.PRIMITIVE_TRIANGLES):
				continue
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(v.size()))
			for t: Transform3D in places:
				var w := t * v
				var f := PackedVector3Array()
				f.resize(ix.size())
				var turned := t.basis.determinant() < 0.0
				for k in ix.size():
					f[k] = w[ix[k]]
				if turned:
					for k in range(0, ix.size() - 2, 3):
						var h := f[k + 1]
						f[k + 1] = f[k + 2]
						f[k + 2] = h
				out.store_buffer(f.to_byte_array())
				what.append({"name": String(root.get_path_to(g)), "tris": ix.size() / 3, "colour": [col.r, col.g, col.b], "kind": kind, "both": both})
	out.close()
	var j := FileAccess.open(path + ".json", FileAccess.WRITE)
	j.store_string(JSON.stringify(what))
	j.close()
	# the pictures hanging there, for the look (J): where, how big, which way they face
	var art: Array = []
	for pv: Variant in (load("res://scripts/vn/HeroArt.gd") as GDScript).call("placements"):
		var pic: Dictionary = pv
		var t := (pic["quad"] as Node3D).global_transform
		var b := t.basis.orthonormalized().get_rotation_quaternion()
		var size: Vector2 = pic.get("size", Vector2.ONE)
		art.append({"slug": pic.get("slug", ""), "stem": pic.get("stem", ""), "name": pic.get("name", ""), "inspect": pic.get("inspect", false), "at": [t.origin.x, t.origin.y, t.origin.z], "turn": [b.x, b.y, b.z, b.w], "size": [size.x, size.y]})
	var h := FileAccess.open(path + ".art.json", FileAccess.WRITE)
	h.store_string(JSON.stringify(art, "	"))
	h.close()
	print("[PlaceCapture] %d things" % what.size())
