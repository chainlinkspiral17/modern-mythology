extends Node
## a hero's body in a few poses, from two sides, for checking the bones (draft 1)
##   godot --path godot --rendering-driver opengl3 --resolution 1600x900 res://tools/figure/BodyShot.tscn -- --glb PATH --out FILE.png

const BodyPlay := preload("res://scripts/vn/BodyPlay.gd")


func _ready() -> void:
	add_to_group("trip_local")
	var args := {}
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1]
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.35, 0.37, 0.4)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.6, 0.63, 0.7)
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-35, 30, 0)
	add_child(sun)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 4.3
	cam.position = Vector3(0, 0.95 - 1.05, 8)
	add_child(cam)
	cam.current = true
	var ground := {"palm": Vector3.DOWN, "curl": 0.1}
	var poses: Array = [
		[{}, {}, Vector2.ZERO, 0.0, 0.0],
		[{"at": Vector3(0.30, 1.04, 0.33), "fingers": Vector3(-0.2, -0.05, 1), "palm": Vector3.DOWN, "curl": 0.1}, {"at": Vector3(-0.30, 1.04, 0.33), "fingers": Vector3(0.2, -0.05, 1), "palm": Vector3.DOWN, "curl": 0.1}, Vector2(0, 0.14), 0.0, 0.0],
		[{}, {"at": Vector3(-0.12, 1.03, 0.40), "fingers": Vector3(0.75, -0.05, 0.7), "palm": Vector3.DOWN, "curl": 0.12}, Vector2(0, 0.08), 0.25, 0.0],
		[{}, {}, Vector2.ZERO, 0.0, 1.0],
		[{"at": Vector3(0.10, 1.12, 0.26), "fingers": Vector3(-0.9, 0.2, 0.3), "palm": Vector3(0, -0.2, -1), "curl": 0.55}, {"at": Vector3(-0.12, 1.08, 0.27), "fingers": Vector3(0.9, 0.25, 0.3), "palm": Vector3(0, 0.3, -1), "curl": 0.6}, Vector2.ZERO, 0.0, 0.0],
		[{"at": Vector3(0.16, 1.60, 0.16), "fingers": Vector3(-0.5, 0.8, 0.1), "palm": Vector3(-0.8, -0.2, -0.6), "curl": 0.5}, {}, Vector2(-0.03, 0), -0.1, 0.0]]
	var more: Array = [{}, {"seat": 0.77, "knees": 0.16, "feet_up": 0.18, "feet_out": 0.22}, {"seat": 0.45}, {"walk": 0.1}, {"walk": 0.35}, {"walk": 0.8}]
	if args.has("move"):
		for i in poses.size():
			poses[i] = [{}, {}, Vector2.ZERO, 0.0, 0.0]
	var doc := GLTFDocument.new()
	for i in poses.size():
		for v in 2:
			var st := GLTFState.new()
			doc.append_from_file(ProjectSettings.globalize_path(String(args["glb"])), st)
			var who: Node3D = doc.generate_scene(st)
			add_child(who)
			who.position = Vector3((i - 2.5) * 1.18, -2.1 * v, 0)
			who.rotation.y = [0.35, -1.25][v]
			var sk: Skeleton3D = who.find_children("*", "Skeleton3D", true, false)[0]
			var b := BodyPlay.new()
			if not b.wear(sk):
				print("no body bones")
			b.hold = String(args.get("hold", ""))
			b.hand("l", poses[i][0])
			b.hand("r", poses[i][1])
			b.lean = poses[i][2]
			b.turn = poses[i][3]
			b.talking = poses[i][4]
			if args.has("move"):
				for k: String in more[i]:
					if k != "walk":
						b.set(k, more[i][k])
					else:
						b.pace = 1.15
			for f in 240:
				b.step(1.0 / 60.0)
			if args.has("move") and more[i].has("walk"):
				b._phase = float(more[i]["walk"])
				b.step(0.0001)
			sk.set_bone_pose_rotation(sk.find_bone("neck"), b.level().get_rotation_quaternion())
	for f in 6:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(String(args["out"]))
	get_tree().quit(0)
