extends Node
## Two live faces close up on a plain ground, playing recorded lines: for
## judging the acting (FacePlay.gd) without a whole scene around it.
##
##   godot --path godot --rendering-driver opengl3 --resolution 960x540 \
##     --write-movie /abs/out.avi --fixed-fps 24 res://tools/FaceMovie.tscn -- \
##     --cast frasier_temple_live,john_frank_live --lines vol5_ch0_frasier/004,vol5_ch0_frasier/008 [--moods neutral,sad]

const LipSync := preload("res://scripts/vn/LipSync.gd")
const FacePlay := preload("res://scripts/vn/FacePlay.gd")
var _cast: Array[Node] = []
var _names: PackedStringArray
var _lines: PackedStringArray
var _i := -1
var _t := 0.0
var _gap := 0.8
var _track: Dictionary = {}
var _voice := AudioStreamPlayer.new()
var _cloth: MeshInstance3D = null
var _body := ""                    # --body wipe: what the arms do (BodyPlay.gd)


func _ready() -> void:
	var args := {}
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1]
	add_child(_voice)
	add_to_group("trip_local")
	var bg := ColorRect.new()
	bg.color = Color(0.16, 0.15, 0.17)
	bg.size = Vector2(1280, 720)
	add_child(bg)
	_body = String(args.get("body", ""))
	_gap = float(args.get("gap", "0.8"))
	_names = String(args["cast"]).split(",")
	_lines = String(args["lines"]).split(",")
	var moods := String(args.get("moods", "neutral,neutral")).split(",")
	for i in _names.size():
		var p := (load("res://scenes/vn/Portrait3D.tscn") as PackedScene).instantiate() as SubViewportContainer
		add_child(p)
		p.size = Vector2(1280.0 / _names.size(), 720)
		p.position = Vector2(i * p.size.x, 0)
		p.call("load_character", "res://assets/3d/characters/heroes/%s.glb" % _names[i], moods[i % moods.size()])
		p.call("set_shot", String(args.get("shot", "cu")))
		if _body == "wipe":
			_counter(p)
		p.call("set_scene_light", {"key": Color(1.0, 0.86, 0.7), "ambient": Color(0.42, 0.40, 0.46), "level": 0.95})
		_cast.append(p)


func _process(delta: float) -> void:
	_t += delta
	var on := _i >= 0 and _t < float(_track.get("len", 0.0))
	if not on and _t > float(_track.get("len", 0.0)) + _gap:
		_i += 1
		if _i >= _lines.size():
			get_tree().quit(0)
			return
		var src := "assets/audio/voice/%s.mp3" % _lines[_i]
		_track = LipSync.track(src)
		_t = 0.0
		on = true
		_voice.stream = load("res://" + src)
		_voice.play()
	for k in _cast.size():
		var b: RefCounted = _cast[k].get("body")
		if b != null and _body == "wipe":          # at a counter: one hand works, the other leans on it
			_aim(_cast[k])
			b.call("wipe", "r", 0.96)
			b.call("lay", "l", Vector3(0.33, 0.96, 0.30), Vector3(-0.25, 0, 1))
			if _cloth != null:                      # the cloth goes where the fingers push it, a little behind
				var at: Vector3 = (b.call("where", "fing1_r") as Vector3).lerp(b.call("where", "hand_r"), 0.35)
				at.y = 0.968
				_cloth.position = _cloth.position.lerp(at, 1.0 - exp(-22.0 * delta))
				_cloth.rotation.y = lerp_angle(_cloth.rotation.y, (at - _cloth.position).x * 9.0 + 0.4, 1.0 - exp(-5.0 * delta))
		var mine := on and _names[k].begins_with(String(_track.get("who", "?")).to_lower().split(" ")[0])
		var thought := bool(_track.get("thought", false))
		_cast[k].call("set_mouth", LipSync.sample(_track, _t) if mine and not thought else {})
		_cast[k].call("set_talk", (FacePlay.THINK if thought else FacePlay.SPEAK) if mine else (FacePlay.LISTEN if on else FacePlay.IDLE), _track if on else {}, _t, 0.0 if _cast.size() < 2 else (1.0 if k == 0 else -1.0))


# a plain counter in the figure's own metres, and the cloth he wipes it with
func _counter(p: Node) -> void:
	var who: Node3D = p.get("_current_character")
	var top := MeshInstance3D.new()
	top.mesh = BoxMesh.new()
	(top.mesh as BoxMesh).size = Vector3(4.0, 0.06, 0.62)
	top.position = Vector3(0, 0.93, 0.50)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.20, 0.13, 0.09)
	m.roughness = 0.62
	top.material_override = m
	who.add_child(top)
	var front := MeshInstance3D.new()
	front.mesh = BoxMesh.new()
	(front.mesh as BoxMesh).size = Vector3(4.0, 0.9, 0.5)
	front.position = Vector3(0, 0.45, 0.50)
	var m2 := StandardMaterial3D.new()
	m2.albedo_color = Color(0.09, 0.06, 0.05)
	front.material_override = m2
	who.add_child(front)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := FastNoiseLite.new()
	n.frequency = 3.2
	n.seed = 5
	var h := func(i: int, j: int) -> Vector3:
		var u := Vector2(i / 20.0 - 1.0, j / 20.0 - 1.0)
		var r := 0.135 * (1.0 + 0.22 * n.get_noise_2d(u.x * 0.2 + 9.0, u.y * 0.2))
		var a := absf(n.get_noise_2d(u.x * 0.32, u.y * 0.32))
		return Vector3(u.x * r * (1.0 - 0.25 * u.y * u.y), 0.003 + 0.040 * a * (1.0 - 0.5 * u.length()), u.y * r * (1.0 - 0.25 * u.x * u.x))
	for i in 40:
		for j in 40:
			for c: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 0), Vector2i(1, 1), Vector2i(0, 1)]:
				st.add_vertex(h.call(i + c.x, j + c.y))
	st.index()
	st.generate_normals()
	_cloth = MeshInstance3D.new()
	_cloth.mesh = st.commit()
	var m3 := StandardMaterial3D.new()
	m3.albedo_color = Color(0.62, 0.60, 0.55)
	m3.roughness = 1.0
	m3.cull_mode = BaseMaterial3D.CULL_DISABLED
	_cloth.material_override = m3
	_cloth.position = Vector3(-0.1, 0.968, 0.4)
	who.add_child(_cloth)


func _aim(p: Node) -> void:
	var who: Node3D = p.get("_current_character")
	var cam := who.global_transform * Transform3D(Basis.IDENTITY, Vector3(-0.85, 1.62, 2.25)).looking_at(Vector3(0.0, 1.33, 0.1), Vector3.UP)
	p.set("_rest_cam_pos", cam.origin)
	p.set("_rest_cam_rot", cam.basis.orthonormalized().get_euler())
	p.set("_rest_cam_fov", 32.0)
