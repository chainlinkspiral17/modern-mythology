extends Node
## MusicPlayerShot — pictures of the music player for a reader who cannot
## hear it (2026-12-19, THE LINER NOTES draft 1). Opens the overlay, plays
## a track, runs the light synth on its demo signal and saves PNGs:
##   <out>/mode_<id>.png   the card with each visualizer mode
##   <out>/full_<id>.png   the first mode on the whole screen
##   <out>/notes_<n>.png   the notes of each --preview track (hover reading)
##   <out>/mood_<id>.png   FOLLOW THE MUSIC in each --moods track's mood
##                         (catalog ids; its notes shown beside it)
##
##   godot --path . --rendering-driver opengl3 --resolution 1280x720 \
##     res://tools/MusicPlayerShot.tscn -- --out /tmp/mp \
##     [--track assets/audio/bgm/x.mp3] [--modes neon_rose,night_signal] \
##     [--preview src1,src2] [--moods id1,id2] [--frames 90]

var _out: String = "/tmp/music_player_shot"
var _track: String = ""
var _modes: PackedStringArray = PackedStringArray()
var _previews: PackedStringArray = PackedStringArray()
var _moods: PackedStringArray = PackedStringArray()
var _frames: int = 90
var _ov: Control = null
var _art_path: String = ""     # --art: a picture ALBUM IN DEPTH stands up instead of the track's cover


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var i: int = 0
	while i < args.size():
		var a: String = args[i]
		var v: String = args[i + 1] if i + 1 < args.size() else ""
		match a:
			"--out": _out = v
			"--track": _track = v
			"--modes": _modes = v.split(",", false)
			"--preview": _previews = v.split(",", false)
			"--moods": _moods = v.split(",", false)
			"--frames": _frames = int(v)
			"--art": _art_path = v
		i += 2 if a.begins_with("--") else 1
	DirAccess.make_dir_recursive_absolute(_out)
	if _modes.is_empty():
		var viz_script: GDScript = load("res://scenes/menu/MusicVisualizer.gd")
		var table: Array = viz_script.get("VIZ")
		for e in table:
			_modes.append(String((e as Dictionary)["id"]))
	var ps: PackedScene = load("res://scenes/menu/MusicPlayerOverlay.tscn")
	_ov = ps.instantiate() as Control
	# over THE TRIP's layers (60/61), as the menus and the VN hold it
	var layer := CanvasLayer.new()
	layer.layer = 100
	add_child(layer)
	layer.add_child(_ov)
	_ov.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if _track == "":
		var cat: Array = SceneDataDB.get_music_catalog()
		for e in cat:
			if bool((e as Dictionary).get("pd_bed", false)):
				_track = String((e as Dictionary)["src"])
				break
	_ov.call("open")
	if _track != "":
		AudioMgr.play_bgm(_track)
	_run.call_deferred()


func _run() -> void:
	for id in _modes:
		_ov.call("_mount_viz", id)
		var viz: Variant = _ov.get("_viz")
		if viz is Object and (viz as Object).get("demo") != null:
			(viz as Object).set("demo", true)
		_ov.call("_refresh")
		# after the refresh, which hands the visualizer the playing track's own cover
		if _art_path != "" and viz is Object and (viz as Object).has_method("set_art"):
			var pic := Image.load_from_file(_art_path if _art_path.begins_with("/") else ProjectSettings.globalize_path(_art_path))
			if pic != null and not pic.is_empty():
				(viz as Object).call("set_art", ImageTexture.create_from_image(pic))
		await _wait(_frames)
		await _save("mode_%s" % id)
	if not _modes.is_empty():
		_ov.call("_mount_viz", _modes[0])
		var viz2: Variant = _ov.get("_viz")
		if viz2 is Object and (viz2 as Object).get("demo") != null:
			(viz2 as Object).set("demo", true)
		_ov.call("_set_full", true)
		await _wait(_frames)
		await _save("full_%s" % _modes[0])
		_ov.call("_set_full", false)
	for mid in _moods:
		var notes: Dictionary = _ov.get("_notes")
		var note: Dictionary = notes.get(mid, {})
		var src_m: String = ""
		for e in SceneDataDB.get_music_catalog():
			if String((e as Dictionary).get("id", "")) == mid:
				src_m = String((e as Dictionary)["src"])
		_ov.call("_mount_viz", "peak_meter")
		var vz: Variant = _ov.get("_viz")
		if vz is Object and (vz as Object).has_method("set_mood"):
			(vz as Object).set("demo", true)
			(vz as Object).call("set_mood", note.get("mood", {}), true)
		if src_m != "":
			_ov.call("_preview", src_m)
		await _wait(_frames)
		await _save("mood_%s" % mid)
	var n: int = 0
	for src in _previews:
		# focus the row (the list scrolls to it), which previews its notes
		var rows: Dictionary = _ov.get("_track_buttons")
		if rows.has(src):
			var row: Dictionary = rows[src]
			(row["btn"] as Control).grab_focus()
		_ov.call("_preview", src)
		await _wait(8)
		await _save("notes_%d" % n)
		n += 1
	get_tree().quit()


func _wait(n: int) -> void:
	for _k in n:
		await get_tree().process_frame


func _save(name: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = get_viewport().get_texture().get_image()
	var p: String = _out.path_join(name + ".png")
	img.save_png(p)
	print("[MusicPlayerShot] ", p)
