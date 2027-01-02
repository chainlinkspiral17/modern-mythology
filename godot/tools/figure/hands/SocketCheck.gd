extends SceneTree
## Every face against bright magenta, from nine sides: where magenta shows inside a
## face, the background shows through a socket, a lid or the hair.
##   godot --path . --script res://tools/figure/hands/SocketCheck.gd -- OUT_DIR PATH.glb …

const S := 560
const WAYS := [[0, 0], [25, 0], [-25, 0], [50, 0], [-50, 0], [0, 20], [0, -20], [78, 5], [-78, 5]]


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0]
	var v := SubViewport.new()
	v.size = Vector2i(S, S)
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	v.own_world_3d = true
	v.msaa_3d = Viewport.MSAA_DISABLED
	root.add_child(v)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(1, 0, 1)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color.WHITE
	env.environment.ambient_light_energy = 0.9
	v.add_child(env)
	var cam := Camera3D.new()
	cam.fov = 20
	cam.near = 0.02
	v.add_child(cam)
	for p: String in args.slice(1):
		var n := (load(p) as PackedScene).instantiate() as Node3D
		v.add_child(n)
		var sk := n.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
		load("res://scripts/vn/Sockets.gd").behind(n)
		var eye := Vector3.ZERO
		for m: MeshInstance3D in n.find_children("Face*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				var mt := m.mesh.surface_get_material(i)
				if mt != null and mt.resource_name == "eyes":
					var a := m.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX] as PackedVector3Array
					var c := Vector3.ZERO
					for q in a:
						c += q
					eye += c / a.size() * 0.5
		if eye == Vector3.ZERO:
			eye = sk.get_bone_global_rest(sk.find_bone("head")).origin + Vector3(0, 0.09, 0.08)
		eye = n.global_transform * eye
		var strip := Image.create(S * WAYS.size(), S, false, Image.FORMAT_RGB8)
		for k in WAYS.size():
			var d := Vector3(0, 0, 1).rotated(Vector3.RIGHT, -deg_to_rad(WAYS[k][1])).rotated(Vector3.UP, deg_to_rad(WAYS[k][0]))
			cam.look_at_from_position(eye + d * 0.62, eye)
			for f in 3:
				await process_frame
			await RenderingServer.frame_post_draw
			var im := v.get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			strip.blit_rect(im, Rect2i(0, 0, S, S), Vector2i(S * k, 0))
		strip.save_png("%s/%s.png" % [out, p.get_file().get_basename()])
		print("[sockets] ", p.get_file())
		n.queue_free()
	quit()
