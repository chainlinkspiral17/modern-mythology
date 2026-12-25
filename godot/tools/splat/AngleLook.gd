extends Node
## Looks at a finished splat from inside the game's own renderer: a slow walk
## through the camera places of its plan, as pictures the Hero Studio page can
## scrub (draft 1, 2026-12-24).
##   godot --path godot --rendering-driver opengl3 --resolution 1280x720 \
##     res://tools/splat/AngleLook.tscn -- --splat NAME_OR_PATH --plan FILE --out DIR [--frames 24]

const SplatScene := preload("res://scripts/vn/SplatScene.gd")


func _ready() -> void:
	var args := {}
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1]
	add_to_group("trip_local")            # the game's own full-screen looks stay off
	RenderingServer.set_default_clear_color(Color.BLACK)
	var s: Node3D = SplatScene.new()
	add_child(s)
	if not s.call("load_walk", String(args["splat"])):
		get_tree().quit(1)
		return
	var cam: Camera3D = s.get("camera")
	cam.current = true
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(String(args["plan"])))
	var stops: Array = plan["look"]
	var n := int(args.get("frames", "24"))
	for i in n:
		var u := float(i) / n * stops.size()            # round and back to the start
		var a: Array = stops[int(u) % stops.size()]
		var b: Array = stops[(int(u) + 1) % stops.size()]
		var t := smoothstep(0.0, 1.0, u - floorf(u))
		cam.position = Vector3(a[0], a[1], a[2]).lerp(Vector3(b[0], b[1], b[2]), t)
		cam.rotation = Vector3(lerpf(a[3], b[3], t), lerp_angle(a[4], b[4], t), 0)
		cam.fov = lerpf(a[5], b[5], t)
		for f in 2:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("%s/look%03d.jpg" % [args["out"], i], 0.9)
	get_tree().quit(0)
