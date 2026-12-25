extends Node
## A scene played by the live faces, start to finish on auto-play, for a
## movie file (Godot's --write-movie records the picture and the sound):
##
##   godot --path godot --rendering-driver opengl3 --resolution 960x540 \
##     --write-movie /abs/out.avi --fixed-fps 24 res://tools/LiveSceneMovie.tscn -- \
##     --scene vol5_ch0_frasier [--from 1] [--talk 1] [--seconds 40]
##
## --talk 1 plays only the spoken lines. Nothing is saved. Quits when done.

const ENGINE := preload("res://scenes/game/GameEngine.tscn")
const CharLayer := preload("res://scenes/game/CharLayer.gd")
var _left := 60.0


func _ready() -> void:
	var args := {}
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1]
	_left = float(args.get("seconds", "60"))
	Settings.set("auto_play", true)
	CharLayer.live_faces = true
	var eng: Node = ENGINE.instantiate()
	eng.set("test_run", true)
	eng.set("test_talk_only", String(args.get("talk", "0")) == "1")
	if args.has("test"):                     # a row of the gallery's Test Scenes, as the page plays it
		for s: Dictionary in (load("res://scenes/menu/TestScenes.gd") as GDScript).get_script_constant_map()["SCENES"]:
			if String(s["id"]) == String(args["test"]):
				args["scene"] = s["scene"]
				args["from"] = str(s.get("from", 1))
				eng.set("test_cut", (s.get("cut", []) as Array).duplicate())
				eng.set("test_talk_only", bool(s.get("talk", false)))
	get_tree().root.add_child.call_deferred(eng)
	await get_tree().process_frame
	await get_tree().process_frame
	eng.connect("game_ended", func() -> void: get_tree().quit(0))
	var sc: Dictionary = SceneDataDB.get_scene(String(args.get("scene", "vol5_ch0_frasier")))
	eng.call("start", int(sc.get("vol", 5)), String(sc.get("id", "")), -1, int(args.get("from", "1")))


func _process(delta: float) -> void:
	_left -= delta
	if _left <= 0.0:
		get_tree().quit(0)
