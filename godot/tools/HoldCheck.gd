extends Node
## Which way does what she holds really stand, once the wrist has turned as far as it can? Runs one shot without drawing it and says, for the held thing, how far from upright it is,
## which way round, and how far from where it was told. A hand's order can be tried round the upright axis: --sweep -120,120,15 turns "fingers" and "palm" together.
##   godot --headless --fixed-fps 30 --path godot res://tools/HoldCheck.tscn -- --scene vol5_ch2_priestess --node 7 --shot 0 --cue 0 --side l --prop teacup_only --at 1.0 [--sweep a,b,step] [--put x,y,z]
const StageView := preload("res://scripts/vn/StageView.gd")
const Fingers := preload("res://scripts/vn/Fingers.gd")
var args := {}


func _ready() -> void:
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1]
	var plan: Dictionary = StageView.plan(String(args["scene"]))
	var view := StageView.new()
	add_child(view)
	view.raise(plan["set"], false)
	var st: Node3D = view.stage
	var shot: Dictionary = plan["beats"][String(args["node"])][int(args.get("shot", 0))]
	if args.has("orders"):                     # --orders FILE.json: [{"name", "hold": [its name, how], "fingers", "palm", "at"}], tried one after the other
		for t: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(String(args["orders"]))):
			if t.has("hold"):
				(Fingers._open()["holds"] as Dictionary)[String(t["hold"][0])] = t["hold"][1]
			var q: Dictionary = shot.duplicate(true)
			var o: Dictionary = q["cues"][int(args.get("cue", 0))][String(args.get("side", "r"))]
			for k: String in ["fingers", "palm", "at"]:
				if t.has(k):
					o[k] = t[k]
			await _try(st, q, String(t["name"]), o)
		get_tree().quit()
		return
	var turns := [0.0]
	if args.has("sweep"):
		var s := String(args["sweep"]).split(",")
		turns = []
		var a := float(s[0])
		while a <= float(s[1]) + 0.01:
			turns.append(a)
			a += float(s[2])
	for a: float in turns:
		var q: Dictionary = shot.duplicate(true)
		var c: Dictionary = q["cues"][int(args.get("cue", 0))]
		var o: Dictionary = c[String(args.get("side", "r"))]
		for k: String in ["fingers", "palm"]:
			var v := Vector3(o[k][0], o[k][1], o[k][2]).rotated(Vector3.UP, deg_to_rad(a))
			o[k] = [snappedf(v.x, 0.001), snappedf(v.y, 0.001), snappedf(v.z, 0.001)]
		if args.has("put"):
			var p := String(args["put"]).split(",")
			o["at"] = [float(p[0]), float(p[1]), float(p[2])]
		await _try(st, q, "%6.1f" % a, o)
	get_tree().quit()


func _try(st: Node3D, q: Dictionary, name_: String, o: Dictionary) -> void:
	st.call("run", [q])
	for i in int(float(args.get("at", "1")) * 30.0):
		await get_tree().process_frame
	var it: Node3D = (st.get("_props") as Dictionary)[String(args["prop"])]
	var b := it.global_transform.basis.orthonormalized()
	print("HOLD %s tilt %5.1f yaw %6.1f at %s  fingers %s palm %s" % [name_, rad_to_deg(b.y.angle_to(Vector3.UP)), rad_to_deg(b.get_euler().y), it.global_position, o["fingers"], o["palm"]])
