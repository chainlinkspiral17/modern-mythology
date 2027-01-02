extends Node3D
## Pictures of a built set from given places, with nobody in it (draft 1, 2027-01-01): a set beside the painting it was made from.
##   … --resolution 2048x1152 res://tools/SetShot.tscn -- --set res://assets/3d/splats/NAME.set.bin --at "x,y,z,pitch,yaw,fov;…" --out DIR
func _ready() -> void:
	var a := {}
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			a[ua[i].trim_prefix("--")] = ua[i + 1]
	var s: Node3D = preload("res://scripts/vn/SplatScene.gd").new()
	add_child(s)
	if not s.load_set(ProjectSettings.globalize_path(a["set"])):
		get_tree().quit(1)
		return
	var c := Camera3D.new()
	c.near = 0.03
	c.far = 2000.0
	add_child(c)
	c.make_current()
	var k := 0
	for l: String in String(a["at"]).split(";", false):
		var v := l.split_floats(",")
		c.position = Vector3(v[0], v[1], v[2])
		c.rotation = Vector3(v[3], v[4], 0.0)
		c.fov = v[5]
		for i in 3:
			await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/s%03d.png" % [a["out"], k])
		k += 1
	get_tree().quit()
