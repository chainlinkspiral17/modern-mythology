extends Node
## Is a room really there? Three proofs of a staged room, without its people (draft 1, 2026-12-28): the bare model, how far everything is, and the picture after a big move.
##   … res://tools/PlaceProof.tscn -- --scene vol6_ch0_prelude --node 16 --out DIR/NAME [--swing 40] [--shot 0]
## Writes NAME_0paint, _0bare, _0far from where the shot stands, and _1… and _2… after the camera has swung that many degrees one way and the other round what it looks at.
## Andy: "that's not 3D, that's still faking it 2D."

const StageView := preload("res://scripts/vn/StageView.gd")
var args := {}


func _ready() -> void:
	get_window().content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND
	add_to_group("wide_ready")
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1]
	var id := String(args["scene"])
	var plan: Dictionary = StageView.plan(id)
	for act: Dictionary in StageView.acts(id):
		if plan.is_empty() or int(act["from"]) <= int(args["node"]):
			plan = StageView.act(act)
	var view := StageView.new()
	add_child(view)
	if not view.raise(plan["set"], false):
		get_tree().quit(1)
		return
	var st: Node3D = view.stage
	var shots: Array = plan["beats"][String(args["node"])]
	st.call("run", [shots[int(args.get("shot", 0))]])
	for i in 6:
		await get_tree().process_frame
	st.set_process(false)
	for w: Dictionary in (st.get("_who") as Dictionary).values():
		(w["node"] as Node3D).visible = false
	var cam: Camera3D = st.get("camera")
	var base := cam.global_transform
	var shot: Dictionary = shots[int(args.get("shot", 0))]
	var far := 2.2
	if shot.get("look") is Array:
		far = clampf(base.origin.distance_to(Vector3(shot["look"][0], shot["look"][1], shot["look"][2])), 1.0, 3.5)
	var pivot := base.origin - base.basis.z * far
	var turn := deg_to_rad(float(args.get("swing", 40.0)))
	for k in 3:                                 # as it stands, swung one way, swung the other
		var g := base
		if k > 0:
			g = Transform3D(Basis(Vector3.UP, turn if k == 1 else -turn), Vector3.ZERO) * Transform3D(base.basis, base.origin - pivot)
			g.origin += pivot
		cam.global_transform = g
		for how in 3:
			_wear(st, how)
			await get_tree().process_frame
			cam.global_transform = g
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("%s_%d%s.jpg" % [args["out"], k, ["paint", "bare", "far"][how]], 0.92)
	get_tree().quit(0)


var _own := {}
var _cloth := {}

## the same meshes, the same cuts: only the last line of every look is another
func _wear(st: Node3D, how: int) -> void:
	for mi: Node in st.find_children("*", "GeometryInstance3D", true, false):
		var all: Array = [(mi as GeometryInstance3D).material_override]
		if mi is MeshInstance3D and (mi as MeshInstance3D).mesh != null:
			for i in (mi as MeshInstance3D).mesh.get_surface_count():
				all.append((mi as MeshInstance3D).mesh.surface_get_material(i))
				all.append((mi as MeshInstance3D).get_surface_override_material(i))
		for m: Material in all:
			if not m is ShaderMaterial:
				continue
			var sm := m as ShaderMaterial
			if not _own.has(sm):
				_own[sm] = sm.shader
			var code: String = (_own[sm] as Shader).code
			if code.find("ALPHA") >= 0 or code.find("blend_") >= 0 or code.find("SCREEN_UV") >= 0:      # air, dust, glows: not part of the model
				if not mi.has_meta("shown"):
					mi.set_meta("shown", (mi as GeometryInstance3D).visible)
				(mi as GeometryInstance3D).visible = how == 0 and bool(mi.get_meta("shown"))
				continue
			if how == 0:
				sm.shader = _own[sm]
				continue
			var key := "%d%s" % [how, code.hash()]
			if not _cloth.has(key):
				var i := code.rfind("ALBEDO")
				var new_ := Shader.new()
				if i < 0:
					new_ = _own[sm]
				else:
					var end := code.find(";", i) + 1
					var last := " { vec3 n_ = normalize(cross(dFdx(VERTEX), dFdy(VERTEX))); n_ = (INV_VIEW_MATRIX * vec4(n_, 0.0)).xyz; ALBEDO = vec3(0.22 + 0.42 * (0.5 + 0.5 * n_.y) + 0.26 * abs(n_.x)); }" if how == 1 else " { ALBEDO = vec3(clamp(1.0 - log2(1.0 + length(VERTEX)) / 3.6, 0.0, 1.0)); }"
					new_.code = code.substr(0, end) + last + code.substr(end)
				_cloth[key] = new_
			sm.shader = _cloth[key]
