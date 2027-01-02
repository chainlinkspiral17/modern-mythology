extends "res://scripts/vn/HandsRoom.gd"
# --move i --times a,b,c --views "yaw,pitch,far,focus;..." --out dir/
func _arg(x: String, d: String) -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(x)
	return a[i + 1] if i >= 0 else d
func _ready() -> void:
	super._ready()
	_ui.visible = false
	set_process(false)
	choose(int(_arg("--move", "0")))
	var pn := _arg("--pan", "0,0,0").split(",")
	_pan = Vector3(float(pn[0]), float(pn[1]), float(pn[2]))
	_go.call_deferred()
func _go() -> void:
	var vp := get_viewport()
	var out := _arg("--out", "/home/claude/w/g/")
	var q := 0
	for i in 40:                              # it is settled before the clock starts
		_measure()
		hands.call("step", 0.033)
		_heads(0.033)
		_portrait.call("_process", 0.033)
	_start()
	if _arg("--say", "") != "":
		_say()
	vp.disable_3d = true
	for ts: String in _arg("--times", "1").split(","):
		while clock < float(ts) - 0.001:
			_process(minf(1.0 / 60.0, float(ts) - clock))
		if _arg("--say", "") != "":
			_say()
		for v: String in _arg("--views", "0.5,-0.1,1,r").split(";"):
			var p := v.split(",")
			yaw = float(p[0]); pitch = float(p[1]); far = float(p[2]); focus = p[3]
			_follow(0.0, true)
			vp.disable_3d = false
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			vp.get_texture().get_image().save_png("%sm%03d.png" % [out, q])
			q += 1
			vp.disable_3d = true
	get_tree().quit()

func _say() -> void:
	var t := _holder.global_transform.affine_inverse() * bones.global_transform
	for s: String in ["l", "r"]:
		var row := s + " %.2f tips over the table mm:" % clock
		for f: String in ["thumb", "index", "middle", "ring", "pinky"]:
			row += " %.1f" % (((t * bones.get_bone_global_pose(bones.find_bone("fi_%s4_%s" % [f, s]))).origin.y - TOP) * 1000.0)
		var h: Transform3D = hands.call("now", s)
		var m: Dictionary = (hands.get("_s") as Dictionary)[s]
		if m.has("hand"):
			var w: Transform3D = m["hand"]
			row += " | wrist off %.1f mm, %.1f deg" % [w.origin.distance_to(h.origin) * 1000.0, rad_to_deg(w.basis.get_rotation_quaternion().angle_to(h.basis.get_rotation_quaternion()))]
		row += " wrist y %.1f asks %s" % [(h.origin.y - TOP) * 1000.0, str((body.get("asks") as Dictionary).get(s))]
		print("SAY ", row)
	print("SAY back far %.3f act %.2f turn %.3f lean %s raised %s elbow %s swing %s" % [hands.get("_far"), (hands.get("_act") as Dictionary)["by"], body.get("turn"), str(body.get("lean")), str(hands.get("_raised")), str(hands.get("_elbow")), str(body.get("_swing"))])

# focus can be a bone's name too
func _follow(d: float, at_once := false) -> void:
	var was := focus
	var i := bones.find_bone(focus) if focus not in ["r", "l", "both", "body", "stand"] else -1
	if i >= 0:
		focus = "stand"
		_pan = (_holder.global_transform.affine_inverse() * bones.global_transform * bones.get_bone_global_pose(i)).origin - Vector3(0, 0.98, 0.05)
	else:
		_pan = Vector3.ZERO
	super._follow(d, at_once)
	focus = was
