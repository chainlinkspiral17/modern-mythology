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
uniform sampler2D dep : hint_depth_texture, filter_nearest, repeat_disable;
void vertex() { POSITION = vec4(VERTEX.xy, 1.0, 1.0); }
void fragment() {
	float d = texture(dep, SCREEN_UV).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4(vec3(SCREEN_UV, d) * 2.0 - 1.0, 1.0);
	// three digits of 96 steps, kept out of the darks, where the renderer bends them
	float k = clamp(-v.z / v.w, 0.0, 50.0) / 50.0 * 884735.0;
	ALBEDO = (64.0 + 2.0 * vec3(floor(k / 9216.0), floor(mod(k, 9216.0) / 96.0), floor(mod(k, 96.0)))) / 255.0;
}
"""


func _ready() -> void:
	var args := {}
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1]
	add_to_group("trip_local")
	var bg: Control = (load("res://scenes/vn/Background3D.tscn") as PackedScene).instantiate()
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	if not bg.call("load_location", String(args["preset"])):
		get_tree().quit(1)
		return
	bg.call("set_paint", float(args.get("paint", "1")))
	for i in 20:
		await get_tree().process_frame
	var vp: SubViewport = bg.get_node("SubViewport")
	var cam: Camera3D = bg.call("get_camera")
	var plain := Environment.new()
	plain.background_mode = Environment.BG_COLOR
	plain.background_color = Color.BLACK
	var quad := MeshInstance3D.new()
	quad.mesh = QuadMesh.new()
	(quad.mesh as QuadMesh).size = Vector2(2, 2)
	quad.extra_cull_margin = 16000.0
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = DEEP
	m.render_priority = 127
	quad.material_override = m
	quad.visible = false
	cam.add_child(quad)
	quad.position.z = -1.0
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
