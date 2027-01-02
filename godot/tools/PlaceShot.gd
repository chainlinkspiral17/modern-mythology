extends Node3D
## PlaceShot — pictures of a real place outside (RealPlace.gd) from anywhere, full size, without a scene round it (draft 1, 2027-01-02).
##   … --resolution 3440x1440 res://tools/PlaceShot.tscn -- --place v5_bayou --out DIR --cams "x,y,z,lx,ly,lz,fov;…" [--clay 1|2] [--set v5_bungalow: the room it is seen from] [--clock 3] [--dress FILE.json]
func _ready() -> void:
	var a := {}
	var u := OS.get_cmdline_user_args()
	for i in u.size() - 1:
		if u[i].begins_with("--"):
			a[u[i].trim_prefix("--")] = u[i + 1]
	get_window().content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND
	add_to_group("wide_ready")
	for i in 8:
		await get_tree().process_frame
	var view := SubViewport.new()               # a world of its own: nothing the menus put over the picture
	view.own_world_3d = true
	view.size = Vector2i(3440, 1440)
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(view)
	var p: Node3D = load("res://scripts/vn/RealPlace.gd").new()
	view.add_child(p)
	if a.has("with"):                           # a file with "within": [what was made by itself and stands in it]
		p.call("stand_in", JSON.parse_string(FileAccess.get_file_as_string(a["with"]))["within"])
	p.set("mirror_y", float(a.get("mirror", "nan")) if a.has("mirror") else NAN)
	if not p.call("load_place", String(a["place"])):
		get_tree().quit(1)
		return
	if a.has("dress"):                          # as a set's "outside" has it: {"night": {"sky": …}, "look": {…}}
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(a["dress"]))
		if d.has("night"):
			p.call("night", d["night"])
		for k: String in d.get("look", {}):
			var w: Variant = d["look"][k]
			p.call("set_all", k, (Vector3(w[0], w[1], w[2]) if w.size() == 3 else Vector4(w[0], w[1], w[2], w[3])) if w is Array else float(w))
	p.set("near", float(a.get("near", "1")))
	p.call("lighter", int(a.get("lighter", "0")))
	p.call("show_as", int(a.get("clay", "0")))
	p.set("clock", float(a.get("clock", "3")))
	if a.has("set"):
		var s: Node3D = load("res://scripts/vn/SplatScene.gd").new()
		view.add_child(s)
		s.call("load_set", "res://assets/3d/splats/%s.set.bin" % a["set"])
		(s.get("camera") as Camera3D).current = false
	var cam := Camera3D.new()
	view.add_child(cam)
	cam.current = true
	cam.near = 0.05
	print("[place] ", p.call("count"))
	var n := 0
	for c: String in String(a["cams"]).split(";", false):
		var v := c.split_floats(",")
		cam.position = Vector3(v[0], v[1], v[2])
		cam.look_at(Vector3(v[3], v[4], v[5]))
		cam.fov = v[6]
		for i in 4:
			p.call("look", cam)
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		print("[from here] %.2f M triangles drawn, in %d calls; %s" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), p.call("count")])
		view.get_texture().get_image().save_jpg("%s/p%02d.jpg" % [a["out"], n], 0.92)
		n += 1
	get_tree().quit()
