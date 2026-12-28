extends SceneTree
## RealFilm: pictures of a move through a real place, 24 a second (draft 1, 2026-12-28).
##   godot --path godot -s res://tools/RealFilm.gd --resolution 3440x1440 -- OUTDIR KIND FROM TO STEP WORKDIR [OUTDIR2]
## KIND 0 the picture, 1 the bare model (with OUTDIR2 how far everything is goes there, from the same spot). WORKDIR holds street.real.bin and move.json.
const P := preload("res://scripts/vn/RealPlace.gd")
var mv: Dictionary
func at(t: float) -> Array:                # a smooth way through the keys (Catmull-Rom over uneven times)
	var k: Array = mv["keys"]
	var i := 0
	while i < k.size() - 2 and t > float(k[i + 1][0]): i += 1
	var a: Array = k[i]; var b: Array = k[i + 1]
	var h := float(b[0]) - float(a[0]); var u := clampf((t - float(a[0])) / h, 0.0, 1.0)
	var out := []
	for j in range(1, 6):
		var ma := 0.0 if i == 0 else (float(b[j]) - float(k[i - 1][j])) / (float(b[0]) - float(k[i - 1][0]))
		var mb := 0.0 if i + 2 >= k.size() else (float(k[i + 2][j]) - float(a[j])) / (float(k[i + 2][0]) - float(a[0]))
		if i == 0: ma = 0.6 * (float(b[j]) - float(a[j])) / h
		if i + 2 >= k.size(): mb = 0.35 * (float(b[j]) - float(a[j])) / h
		out.append((2*u*u*u-3*u*u+1)*float(a[j]) + (u*u*u-2*u*u+u)*h*ma + (-2*u*u*u+3*u*u)*float(b[j]) + (u*u*u-u*u)*h*mb)
	return out
func _initialize():
	var a := OS.get_cmdline_user_args()
	mv = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[5] + "/move.json"))
	root.msaa_3d = Viewport.MSAA_4X
	await process_frame
	var place := P.new(); root.add_child(place)
	if not place.load_place("street", a[5] + "/"): quit(1)
	place.show_as(int(a[1])); place.set_all("dawn", 3.6); place.set_all("lamps", 12.0); place.set_all("exposure", 1.12)
	place.sprinklers(mv["heads"])
	var c := Camera3D.new(); root.add_child(c); c.current = true; c.near = 0.08; c.far = 4000.0; c.fov = float(mv["fov"])
	var n := int(a[2]); var last := int(a[3]); var step := int(a[4]); var warm := true; var both := a.size() > 6
	while n <= last:
		var name_ := "%s/%05d.jpg" % [a[0], n]
		if not FileAccess.file_exists(name_):
			var t := n / 24.0; var q := at(t)
			c.position = Vector3(q[0], q[1], q[2]); c.rotation = Vector3(q[4], q[3], 0)
			place.clock = t; place.look(c)
			if int(a[1]) > 0: place._mirror.render_target_update_mode = SubViewport.UPDATE_DISABLED
			for i in (3 if warm else int(OS.get_environment("DRAWS")) if OS.has_environment("DRAWS") else 1): await RenderingServer.frame_post_draw
			if warm: print(place.count())
			warm = false
			root.get_texture().get_image().save_jpg(name_, 0.97)
			if both:                           # the bare model is out; now how far everything is, from the same spot
				place.show_as(2)
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_jpg("%s/%05d.jpg" % [a[6], n], 0.97)
				place.show_as(1)
		n += step
	quit()
