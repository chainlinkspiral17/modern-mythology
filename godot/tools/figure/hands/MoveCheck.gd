extends "res://scripts/vn/HandsRoom.gd"
# every move run through at 60 pictures a second: how fast and how suddenly each joint turns, whether the hand is where it was sent, whether anything is under the table
func _ready() -> void:
	super._ready()
	set_process(false)
	get_viewport().disable_3d = true
	_go.call_deferred()
func _go() -> void:
	var list := ["clav_r", "arm_r", "fore_r", "hand_r", "fi_index2_r", "fi_thumb2_r", "arm_l", "fore_l", "hand_l", "chest", "head"]
	for i in (range(MOVES.size()) if OS.get_cmdline_user_args().is_empty() else [int(OS.get_cmdline_user_args()[0])]):
		choose(i)
		for k in 60:
			_measure(); hands.call("step", 1.0 / 60); _heads(1.0 / 60); _portrait.call("_process", 1.0 / 60)
		_start()
		var was := {}
		var v_was := {}
		var worst := {}
		var off := Vector2.ZERO
		var off_t := Vector2.ZERO
		var low := 0.0
		var low_t := 0.0
		var low_b := ""
		var d := 1.0 / 60
		var n := int(_long * 60) - 1
		for f in n:
			_process(d)
			var inv := _holder.global_transform.affine_inverse() * bones.global_transform
			for b: String in list:
				var q := (inv * bones.get_bone_global_pose(bones.find_bone(b))).basis.get_rotation_quaternion()
				if was.has(b):
					var dq := q * (was[b] as Quaternion).inverse()
					if dq.w < 0: dq = -dq
					var v := Vector3(dq.x, dq.y, dq.z) * 2.0 / d
					if v_was.has(b) and f > 8:
						var a := (v - (v_was[b] as Vector3)).length() / d
						var w: Array = worst.get(b, [0.0, 0.0, 0.0])
						if a > w[0]: w = [a, clock, maxf(w[2], v.length())]
						w[2] = maxf(w[2], v.length())
						worst[b] = w
					v_was[b] = v
				was[b] = q
			for s: String in ["l", "r"]:
				var o: Vector2 = hands.call("off", s)
				if f > 30:
					if o.x > off.x: off.x = o.x; off_t.x = clock
					if o.y > off.y: off.y = o.y; off_t.y = clock
				if _table.visible and _sits.visible and clock > 0.5:
					for b: String in ["fi_index4_", "fi_middle4_", "fi_ring4_", "fi_pinky4_", "fi_thumb4_", "fi_pinky2_", "hand_"]:
						var p := (inv * bones.get_bone_global_pose(bones.find_bone(b + s))).origin
						if was.has(b + s + "p"):       # how deep it was in the board, whichever side it came from
							var q0: Vector3 = was[b + s + "p"]
							if p.z > EDGE + 0.005 and p.z < EDGE + 0.71 and absf(p.x) < 0.74 and p.y < TOP - 0.001 and p.y > TOP - 0.036 and TOP - p.y > low:
								low = TOP - p.y; low_t = clock; low_b = b + s + str(p.snapped(Vector3.ONE * 0.001))
						was[b + s + "p"] = p
		var row := "CHECK %-34s off %.0f mm@%.1f %.0f deg@%.1f | under table %.1f mm@%.1f %s|" % [MOVES[i][0], off.x, off_t.x, off.y, off_t.y, low * 1000, low_t, low_b]
		for b: String in list:
			var w: Array = worst.get(b, [0, 0, 0])
			if w[0] > 90.0: row += " %s %.0f@%.2f(v%.1f)" % [b, w[0], w[1], w[2]]
		print(row)
	get_tree().quit()
