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
		var mine := on and _names[k].begins_with(String(_track.get("who", "?")).to_lower().split(" ")[0])
		var thought := bool(_track.get("thought", false))
		_cast[k].call("set_mouth", LipSync.sample(_track, _t) if mine and not thought else {})
		_cast[k].call("set_talk", (FacePlay.THINK if thought else FacePlay.SPEAK) if mine else (FacePlay.LISTEN if on else FacePlay.IDLE), _track if on else {}, _t, 0.0 if _cast.size() < 2 else (1.0 if k == 0 else -1.0))
