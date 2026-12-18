extends Control
## THE LOOK AT A PICTURE, MEASURED (2026-12-18). The user: "lighting is a
## mess, especially on 'look' washed out imagery." A generated picture under
## its room's lights burnt out when the camera went to it (the Missing
## Link's menu: a white card). This walks a room's pictures, puts the camera
## square in front of each as a look does, and measures the picture's own
## pixels: how much of it is BURNT (at white) and how bright it sits.
##
##   godot --path godot --rendering-driver opengl3 res://tools/VnArtLookProbe.tscn -- \
##       --presets missing_link_interior,kwik_stop_interior [--out /tmp/looks] [--max 12]
##       [--inspect 1 : only the pieces the player's LOOK steps through] [--raw 1 : the room's post off]
##   ART_EXPO_OFF=1 … the same without ArtExposure (the before)
##
## One line a picture: `[ArtLook] preset slug burnt% bright-end mean lit-share`,
## and a total. Needs a renderer (pixels are read). Not HUD; quits when done.

const BG_SCENE := preload("res://scenes/vn/Background3D.tscn")
const HeroArtScript := preload("res://scripts/vn/HeroArt.gd")


func _ready() -> void:
	var args: Dictionary = {}
	var ua: PackedStringArray = OS.get_cmdline_user_args()
	for i in ua.size():
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1] if i + 1 < ua.size() else ""
	var out_dir: String = String(args.get("out", ""))
	if out_dir != "":
		DirAccess.make_dir_recursive_absolute(out_dir)
	var cap: int = int(String(args.get("max", "12")))
	var total: int = 0
	var burnt_n: int = 0
	for preset: String in String(args.get("presets", "missing_link_interior")).split(",", false):
		var bg: SubViewportContainer = BG_SCENE.instantiate() as SubViewportContainer
		add_child(bg)
		bg.position = Vector2.ZERO
		bg.size = Vector2(640, 360)
		if not bool(bg.call("load_location", preset)):
			print("[ArtLook] %s did not load" % preset)
			bg.queue_free()
			continue
		for i in 8:
			await get_tree().process_frame
		# --raw 1: the room's own post-process off (the light alone, for
		# checking ArtExposure's sums against the renderer)
		if String(args.get("raw", "0")) == "1":
			for n: Node in bg.find_children("*", "CanvasLayer", true, false):
				(n as CanvasLayer).visible = false
		var cam: Camera3D = bg.get_node("SubViewport/Camera3D") as Camera3D
		var vp: SubViewport = bg.get_node("SubViewport") as SubViewport
		var arts: Array = HeroArtScript.placed_art.duplicate()
		arts.sort_custom(func(a: Variant, b: Variant) -> bool:
			var sa: Vector2 = (a as Dictionary).get("size", Vector2.ONE)
			var sb: Vector2 = (b as Dictionary).get("size", Vector2.ONE)
			return sa.x * sa.y > sb.x * sb.y)
		var done: int = 0
		for av: Variant in arts:
			if done >= cap:
				break
			var a: Dictionary = av
			var quad: MeshInstance3D = a.get("quad") as MeshInstance3D
			var cat: String = String(a.get("cat", ""))
			if quad == null or not quad.is_visible_in_tree() or cat == "WINDOW" or cat == "BACKLOT":
				continue
			# --inspect 1: only the pieces the player's LOOK steps through
			if String(args.get("inspect", "0")) == "1" and not bool(a.get("inspect", false)):
				continue
			# --slugs a,b: only these pictures
			if String(args.get("slugs", "")) != "" and not (String(args.get("slugs", "")).split(",") as PackedStringArray).has(String(a.get("slug", ""))):
				continue
			var sz: Vector2 = a.get("size", Vector2.ONE)
			if maxf(sz.x, sz.y) > 6.0:
				continue
			done += 1
			# square on, the picture 70 % of the frame's height (or width)
			var n: Vector3 = quad.global_transform.basis.z.normalized()
			cam.fov = 40.0
			var half_h: float = maxf(sz.y, sz.x * 9.0 / 16.0) * 0.5 / 0.70
			var dist: float = half_h / tan(deg_to_rad(cam.fov * 0.5))
			var up: Vector3 = quad.global_transform.basis.y.normalized()
			cam.global_position = quad.global_position + n * dist
			cam.look_at(quad.global_position, up)
			# (2026-12-18) as the LOOK does (VnDirector._art_near_on): nothing between
			# the lens and the picture is drawn (Elicia's lamp stood across her posters)
			cam.near = maxf(0.05, dist - maxf(sz.x, sz.y) * 0.5 * 0.2 - 0.18)
			for i in 26:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var img: Image = vp.get_texture().get_image()
			var w: int = img.get_width()
			var h: int = img.get_height()
			# the picture's own rectangle in the frame
			var fh: float = sz.y / (2.0 * half_h)
			var fw: float = (sz.x / (2.0 * half_h)) * (float(h) / float(w))
			var x0: int = int((0.5 - fw * 0.5 * 0.92) * w)
			var x1: int = int((0.5 + fw * 0.5 * 0.92) * w)
			var y0: int = int((0.5 - fh * 0.5 * 0.92) * h)
			var y1: int = int((0.5 + fh * 0.5 * 0.92) * h)
			var burnt: int = 0
			var cnt: int = 0
			var sum: float = 0.0
			var vals: Array[float] = []
			for y in range(maxi(y0, 0), mini(y1, h), 3):
				for x in range(maxi(x0, 0), mini(x1, w), 3):
					var px: Color = img.get_pixel(x, y)
					var m: float = maxf(px.r, maxf(px.g, px.b))
					cnt += 1
					sum += m
					vals.append(m)
					if m >= 0.97:
						burnt += 1
			vals.sort()
			var hi: float = vals[int(float(vals.size()) * 0.9)] if not vals.is_empty() else 0.0
			var frac: float = float(burnt) / float(maxi(cnt, 1))
			var mat: StandardMaterial3D = (quad.mesh as QuadMesh).material as StandardMaterial3D
			total += 1
			if frac > 0.05:
				burnt_n += 1
			print("[ArtLook] %-28s %-46s burnt %3d%% · bright end %.2f · mean %.2f · lit share %.2f"
				% [preset, String(a.get("slug", "")), int(frac * 100.0), hi, sum / float(maxi(cnt, 1)), mat.albedo_color.srgb_to_linear().r if mat != null else 1.0])
			if out_dir != "":
				# a slug laid in several places (one picture in five frames) keeps each
				var shot_path: String = "%s/%s__%s.png" % [out_dir, preset, String(a.get("slug", ""))]
				var k: int = 1
				while FileAccess.file_exists(shot_path):
					k += 1
					shot_path = "%s/%s__%s_%d.png" % [out_dir, preset, String(a.get("slug", "")), k]
				img.save_png(shot_path)
		bg.queue_free()
		for i in 6:
			await get_tree().process_frame
	print("[ArtLook] %d picture(s) looked at · %d burnt over 5%% of themselves" % [total, burnt_n])
	get_tree().quit(0)
