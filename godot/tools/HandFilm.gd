extends "res://tools/StageFilm.gd"
## Every hand that holds something in a staged scene, close up from three sides:
## used like StageFilm (--stills DIR), one strip a hand, n<line>_<shot><moment>_<who>_<side>_<thing>.jpg
## --holes 1 dresses everybody in flat colours first, insides in magenta (HoleFilm.gd).

const SIDE := 420


func _stills(r: Array) -> void:
	st.set_process(false)
	_now_node = String(r[0])
	var sky := DirectionalLight3D.new()
	sky.light_energy = 0.9
	add_child(sky)
	var shots: Array = r[1]
	var done := {}
	for k in shots.size():
		st.call("run", [shots[k]])
		var long := minf(float(shots[k].get("t", maxf(float(r[2]), 6.0))), 12.0)
		var t := 0.0
		for m in 3:
			while t < long * float([0.3, 0.6, 0.92][m]):
				for who: Dictionary in (st.get("_who") as Dictionary).values():
					if who.has("portrait"):
						(who["portrait"] as Node).call("_process", 1.0 / 15.0)
				st.set("_ear", Callable())
				st.call("_process", 1.0 / 15.0)
				t += 1.0 / 15.0
			for who: Dictionary in (st.get("_who") as Dictionary).values():
				if who.has("portrait"):
					(who["portrait"] as Node).set_process(false)
			for p: Node3D in (st.get("_props") as Dictionary).values():
				if not p.has_meta("held") or not (p.get_meta("held") as Dictionary).has("as"):
					continue
				var h: Dictionary = p.get_meta("held")
				var id := String(h["by"])
				var side := String(h.get("side", "r"))
				var w: Dictionary = (st.get("_who") as Dictionary)[id]
				if not (w["node"] as Node3D).visible:
					continue
				var b: RefCounted = w["body"]
				var to: Transform3D = (w["node"] as Node3D).global_transform * (st.call("_bones_to", id) as Transform3D)
				var hand: Vector3 = to * (b.call("where", "hand_" + side) as Vector3)
				var key := "%s %s %s %s" % [id, side, h["as"], ((w["node"] as Node3D).global_transform.affine_inverse() * hand).snapped(Vector3.ONE * 0.06)]
				if done.has(key):
					continue
				done[key] = true
				var eye: Camera3D = st.get("camera")
				var was := eye.global_transform
				var fov := eye.fov
				var mid := hand.lerp(p.global_position, 0.35)
				var fwd := (w["node"] as Node3D).global_basis.z.normalized()
				var out_ := (w["node"] as Node3D).global_basis.x.normalized() * (1.0 if side == "l" else -1.0)
				var strip := Image.create(SIDE * 3, SIDE, false, Image.FORMAT_RGB8)
				for a in 3:
					var d: Vector3 = [fwd + Vector3.UP * 0.35 + out_ * 0.3, out_ + Vector3.UP * 0.3, -out_ * 0.8 + fwd * 0.7 + Vector3.UP * 0.7][a]
					eye.look_at_from_position(mid + d.normalized() * 0.95, mid)
					eye.fov = 30.0
					sky.global_transform = eye.global_transform
					await get_tree().process_frame
					await RenderingServer.frame_post_draw
					var im := get_viewport().get_texture().get_image()
					im.convert(Image.FORMAT_RGB8)
					var q := mini(im.get_width(), im.get_height())
					im = im.get_region(Rect2i((im.get_width() - q) / 2, (im.get_height() - q) / 2, q, q))
					im.resize(SIDE, SIDE)
					strip.blit_rect(im, Rect2i(0, 0, SIDE, SIDE), Vector2i(SIDE * a, 0))
				eye.global_transform = was
				eye.fov = fov
				strip.save_jpg("%s/n%03d_%d%s_%s_%s_%s.jpg" % [args["stills"], int(r[0]), k, "abc"[m], id, side, h["as"]], 0.9)
	sky.queue_free()
