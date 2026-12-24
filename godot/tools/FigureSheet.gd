extends Node3D
## A made figure on a plain ground: full length, face, profile, and each
## morph in close-up (tools/figure/make_figure.py). Needs a display:
##
##   godot --path godot --rendering-driver opengl3 res://tools/FigureSheet.tscn -- \
##     --glb /abs/figure.glb --out /tmp/sheet.png

const TILE := Vector2i(480, 600)


func _ready() -> void:
	var args := {}
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1]
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	if doc.append_from_file(String(args.get("glb", "")), st) != OK:
		get_tree().quit(1)
		return
	var fig := doc.generate_scene(st)
	var vp := SubViewport.new()
	vp.size = TILE
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	vp.add_child(fig)
	var mi: MeshInstance3D = null
	var top := 0.0
	for n: MeshInstance3D in fig.find_children("*", "MeshInstance3D", true, false):
		top = maxf(top, n.get_aabb().end.y)
		if n.get_blend_shape_count() > 0:
			mi = n
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.30, 0.31, 0.34)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.55, 0.60, 0.72)
	env.environment.ambient_light_energy = 0.55
	vp.add_child(env)
	for l: Array in [[Vector3(-25, 35, 0), Color(1.0, 0.93, 0.84), 1.25], [Vector3(-10, -60, 0), Color(0.6, 0.7, 1.0), 0.35], [Vector3(-30, 170, 0), Color(1.0, 0.85, 0.7), 0.8]]:
		var d := DirectionalLight3D.new()
		d.rotation_degrees = l[0]
		d.light_color = l[1]
		d.light_energy = l[2]
		vp.add_child(d)
	var cam := Camera3D.new()
	vp.add_child(cam)
	if mi == null:                 # a hero with no morphs: stand it on the floor at 1.8 m
		var low := INF
		for n: MeshInstance3D in fig.find_children("*", "MeshInstance3D", true, false):
			low = minf(low, n.get_aabb().position.y)
			mi = n
		var k := 1.8 / (top - low)
		(fig as Node3D).scale = Vector3.ONE * k
		(fig as Node3D).position.y = -low * k
		top = 1.8
	var shots: Array = [["full", 0.0, top * 0.5, 4.2, 27.0, ""], ["full", 35.0, top * 0.5, 4.2, 27.0, ""],
		["face", 0.0, top - 0.16, 1.3, 18.0, ""], ["face", 38.0, top - 0.16, 1.3, 18.0, ""], ["face", 90.0, top - 0.16, 1.3, 18.0, ""]]
	for m: String in ["blink", "smile", "sad", "angry", "surprised"]:
		shots.append(["face", 14.0, top - 0.16, 1.3, 18.0, m])
	if args.has("shapes"):        # one close-up per morph, "none" for the face at rest; --turn DEG, --zoom FOV
		shots.clear()
		for m: String in String(args["shapes"]).split(","):
			shots.append(["face", float(args.get("turn", "0")), top - float(args.get("down", "0.22")), 1.3, float(args.get("zoom", "9")), m])
	var sheet := Image.create(TILE.x * 5, TILE.y * ceili(shots.size() / 5.0), false, Image.FORMAT_RGB8)
	for i in shots.size():
		var s: Array = shots[i]
		for k in mi.get_blend_shape_count():
			var want := String(s[5]).split(":")        # "blink:0.5" is half a blink
			mi.set_blend_shape_value(k, (float(want[1]) if want.size() > 1 else 1.0) if mi.mesh.get_blend_shape_name(k) == StringName(want[0]) else 0.0)
		var a := deg_to_rad(float(s[1]))
		cam.fov = s[4]
		cam.position = Vector3(sin(a) * float(s[3]), float(s[2]) + 0.02, cos(a) * float(s[3]))
		cam.look_at(Vector3(0, s[2], 0.02))
		for f in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im := vp.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		sheet.blit_rect(im, Rect2i(Vector2i.ZERO, TILE), Vector2i((i % 5) * TILE.x, (i / 5) * TILE.y))
	sheet.save_png(String(args.get("out", "/tmp/sheet.png")))
	get_tree().quit(0)
