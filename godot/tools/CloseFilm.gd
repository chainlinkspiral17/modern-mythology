extends "res://tools/StageFilm.gd"
## Every hand that holds something in a staged scene, close up at full size, in its own room and its own light:
## (with --every 1 also every empty hand of whoever is in the shot)
## used like StageFilm (--stills DIR --resolution 3440x1440). What HandFilm's small strips hide shows here
## (a plate stood on edge while it was taken up), so look at these before anybody else does.

const SIDE := 420


func _stills(r: Array) -> void:
	st.set_process(false)
	_now_node = String(r[0])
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
			var all := []
			for p: Node3D in (st.get("_props") as Dictionary).values():
				if p.has_meta("held"):
					all.append([p, p.get_meta("held")])
			if args.has("every"):
				for i: String in (st.get("_who") as Dictionary):
					for s: String in ["l", "r"]:
						if not all.any(func(q: Array) -> bool: return String(q[1].get("by", "")) == i and String(q[1].get("side", "r")) == s):
							all.append([null, {"by": i, "side": s, "as": "empty"}])
			for pair: Array in all:
				var p: Node3D = pair[0]
				var h: Dictionary = pair[1]
				var id := String(h.get("by", ""))
				var side := String(h.get("side", "r"))
				if not (st.get("_who") as Dictionary).has(id):
					continue
				var w: Dictionary = (st.get("_who") as Dictionary)[id]
				if not (w["node"] as Node3D).visible:
					continue
				var b: RefCounted = w["body"]
				var to: Transform3D = (w["node"] as Node3D).global_transform * (st.call("_bones_to", id) as Transform3D)
				var hand: Vector3 = to * (b.call("where", "hand_" + side) as Vector3)
				var key := "%s %s %s %s" % [id, side, h.get("as", p.name if p else &""), ((w["node"] as Node3D).global_transform.affine_inverse() * hand).snapped(Vector3.ONE * 0.06)]
				if done.has(key):
					continue
				done[key] = true
				if p:
					print("UP %s %d%s %s %s tilt %.0f" % [id, k, "abc"[m], side, p.name, rad_to_deg(p.global_basis.y.normalized().angle_to(Vector3.UP))])
				var eye: Camera3D = st.get("camera")
				var was := eye.global_transform
				var fov := eye.fov
				var mid := hand.lerp(p.global_position, 0.35) if p else hand
				var fwd := (w["node"] as Node3D).global_basis.z.normalized()
				var out_ := (w["node"] as Node3D).global_basis.x.normalized() * (1.0 if side == "l" else -1.0)
				for a in 2:
					var d: Vector3 = [fwd + Vector3.UP * 0.30 + out_ * 0.45, out_ + Vector3.UP * 0.35 + fwd * 0.35][a]
					eye.look_at_from_position(mid + d.normalized() * 0.80, mid)
					eye.fov = 30.0
					await get_tree().process_frame
					await RenderingServer.frame_post_draw
					var im := get_viewport().get_texture().get_image()
					im.convert(Image.FORMAT_RGB8)
					im.save_jpg("%s/n%03d_%d%s_%s_%s_%s_%d.jpg" % [args["stills"], int(r[0]), k, "abc"[m], id, side, h.get("as", p.name if p else &""), a], 0.93)
				eye.global_transform = was
				eye.fov = fov
