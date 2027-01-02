extends Node
## Plays a staged scene through without drawing it and writes down where everybody was: for finding hands that jerk, people who
## walk through one another, a hand that isn't where its thing is (tools/figure/hands/stagejolt.py, tools/figure/passes.py).
##   … --headless res://tools/StageMoves.tscn -- --film resources/stages/NAME.json --out FILE [--fps 30]
const StageView := preload("res://scripts/vn/StageView.gd")
const BONES := ["hips", "chest", "head", "arm_l", "arm_r", "fore_l", "fore_r", "hand_l", "hand_r", "foot_l", "foot_r"]


func _ready() -> void:
	var args := {}
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1]
	var spec: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://" + String(args["film"])))
	var view := StageView.new()
	add_child(view)
	if not view.raise(spec, false):
		get_tree().quit(1)
		return
	get_viewport().disable_3d = true
	for v: Node in view.find_children("*", "SubViewport", true, false):
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	var st: Node3D = view.stage
	st.set_process(false)
	st.set("most_step", 1.0)
	var out := FileAccess.open(String(args["out"]), FileAccess.WRITE)
	var fps := float(args.get("fps", 30.0))
	var ids := {}
	var shots: Array = spec["shots"]
	var part := String(args.get("part", "0/1")).split("/")      # --part 1/4: the second quarter of them
	var first := shots.size() * int(part[0]) / int(part[1])
	if first > 0:
		st.call("leap", shots.slice(0, first))
	for i in range(first, shots.size() * (int(part[0]) + 1) / int(part[1])):
		st.call("run", [shots[i]])
		var n := int(minf(float(shots[i].get("t", 6.0)), 12.0) * fps)
		for f in n:
			for w: Dictionary in (st.get("_who") as Dictionary).values():
				if w.has("portrait") and (w["node"] as Node3D).visible:
					(w["portrait"] as Node).call("_process", 1.0 / fps)
			st.set("_ear", Callable())
			st.call("_process", 1.0 / fps)
			var row := [i, snappedf(f / fps, 0.001)]
			for id: String in (st.get("_who") as Dictionary):
				var w: Dictionary = st.get("_who")[id]
				var node: Node3D = w["node"]
				if not node.visible or w["bones"] == null:
					continue
				var sk: Skeleton3D = w["bones"]
				if not ids.has(id):
					ids[id] = BONES.map(func(b: String) -> int: return sk.find_bone(b))
				var p := [id, String((w["act"] as Dictionary).get("do", ""))]
				for b: int in ids[id]:
					var at := sk.global_transform * (sk.get_bone_global_pose(b).origin if b >= 0 else Vector3.ZERO)
					p.append_array([snappedf(at.x, 0.0001), snappedf(at.y, 0.0001), snappedf(at.z, 0.0001)])
				row.append(p)
			for id: String in (st.get("_props") as Dictionary):      # and the small things: ["#", which, whose hand it is in, where]
				var t: Node3D = st.get("_props")[id]
				if t.visible and f % 3 == 0:
					var h: Dictionary = t.get_meta("held", {})
					row.append(["#", id, String(h.get("by", "")), snappedf(t.global_position.x, 0.001), snappedf(t.global_position.y, 0.001), snappedf(t.global_position.z, 0.001)])
			out.store_line(JSON.stringify(row))
			if args.has("arms") and (st.get("_who") as Dictionary).has(args["arms"]):      # --arms nicola: what each of her hands is at, frame by frame
				var say := "ARMS %d %.2f" % [i, f / fps]
				for h: String in ["l", "r"]:
					var m: Dictionary = ((st.get("_who")[args["arms"]]["arms"] as RefCounted).get("_s") as Dictionary)[h]
					say += " | %s %s" % [h, "free" if m.is_empty() else "%.2f/%.2f hand %s goal %s from %s %s" % [m["t"], m["takes"], (m["hand"] as Transform3D).origin.snapped(Vector3.ONE * 0.001), (m["goal"] as Transform3D).origin.snapped(Vector3.ONE * 0.001), (m["from"] as Transform3D).origin.snapped(Vector3.ONE * 0.001), ["rec", "via", "under", "slip", "home", "touches", "off_it", "held"].filter(func(k: String) -> bool: return m.has(k))]]
				print(say)
		if i % 10 == 9:
			await get_tree().process_frame
	out.close()
	print("moves written: %d shots" % shots.size())
	get_tree().quit()
