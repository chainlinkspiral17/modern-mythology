extends Node
## VN AUTO TRACE (2026-12-17, THE SOUND PASS draft 1): a chapter played in
## AUTO-PLAY, hands-free, with the clock written down — when each line's
## voice starts and ends, when the page turns, when the room changes. The
## edit decision list of the chapter as a listener would hear it, so the
## pauses between lines are MEASURED (tools/auto_trace_report.py reads it).
##
##   godot --headless --path godot res://tools/VnAutoTrace.tscn -- \
##     --scene vol5_ch1_magician [--from 1] [--lines 60] [--speed 4] [--pace tight|edited|roomy] --out /abs/trace.tsv
##
## --nudge: a page AUTO cannot leave by itself is written down ("stalled")
## and pressed on after 12 s, so a whole scene can be traced.
##
## Run it --headless: a software renderer on a heavy set draws slower than
## Godot's longest frame step (133 ms), so the GAME clock falls behind the
## audio clock and every voice seems to stop early. With no renderer the
## frames are quick and the two clocks agree.
##
## --speed runs the game clock and the audio clock together at that rate
## (Engine.time_scale + AudioServer.playback_speed_scale); the times
## written are GAME seconds, what a player at speed 1 would hear.
## Rows: t <tab> node <tab> event <tab> detail
##   line      a text node's page came up (detail: kind|chars|voiced|speaker)
##   v_start   the voice player began a stream (detail: its length, s)
##   v_end     the voice player stopped
##   bg        the room changed (detail: the preset)
##   sfx       a spot effect started (detail: its SFXBank preset)
##   air       the weather changed (detail: layer|where — "rain|in", "clear")
##   lvl       (--levels) once a second, the loudest peak on each bus, dB:
##             Voice | BGM | Ambient | Weather | SFX — which one is the bed
##   music     another track came up, or the same one went round again
##             (detail: file|where in it, s|the music bus, dB)
##   hitch     a frame that took over 80 ms of REAL time (detail: ms) — a
##             load on the line; the picture froze and the voice came late
##   card      a title card
## THE MIX, MEASURED (draft 11): run it with a renderer and Godot's movie
## writer and the audio track is the game's own mixdown, on the trace's clock:
##   godot --path . --write-movie /tmp/mix.avi --fixed-fps 20 \
##       res://tools/VnAutoTrace.tscn -- --scene … --speed 1 --out /tmp/mix.tsv
## and again with --bed for the same passage without the voices. The voice's
## level in the first, less the bed's in the second, is the balance.
## Not HUD; quits when done.

const ENGINE := preload("res://scenes/game/GameEngine.tscn")
var _args: Dictionary = {}
var _eng: Node = null
var _t: float = 0.0
var _rows: PackedStringArray = PackedStringArray()
var _last_idx: int = -1
var _was_voice: bool = false
var _last_stream: AudioStream = null
var _lines: int = 0
var _max_lines: int = 60
var _nodes: Array = []
var _running: bool = false
var _idle_t: float = 0.0
var _sfx_seen: Dictionary = {}      # pool player id -> [stream, last position]
var _last_air: String = ""          # "layer|where" last written
var _music_was: String = ""         # the track last written, and where it was
var _music_at: float = 0.0
var _lvl_t: float = 0.0             # --levels: time since the last `lvl` row
var _lvl_peak: Dictionary = {}      # bus -> the loudest peak since then (dB)
const LVL_BUSES: Array[String] = ["Voice", "BGM", "Ambient", "Weather", "SFX"]
var _last_usec: int = 0
var _restore_pace: String = "edited"
var _frames: int = 0
var _worst_dt: float = 0.0
var _nudge_t: float = 0.0


func _ready() -> void:
	var ua: PackedStringArray = OS.get_cmdline_user_args()
	for i in ua.size():
		if ua[i].begins_with("--"):
			_args[ua[i].trim_prefix("--")] = ua[i + 1] if i + 1 < ua.size() and not ua[i + 1].begins_with("--") else ""
	_run.call_deferred()


func _run() -> void:
	var speed: float = float(String(_args.get("speed", "4")))
	_max_lines = int(String(_args.get("lines", "60")))
	var scene_id: String = String(_args.get("scene", ""))
	var sc: Dictionary = SceneDataDB.get_scene(scene_id)
	if sc.is_empty():
		push_error("no scene %s" % scene_id)
		get_tree().quit(1)
		return
	var raw: Variant = sc.get("nodes", [])
	if raw is Array:
		_nodes = raw
	Settings.set("auto_play", true)
	Settings.set("auto_advance_ms", 0)
	var pace_was: String = String(Settings.get("auto_pace"))
	Settings.set("auto_pace", String(_args.get("pace", "edited")))      # --pace tight | edited | roomy
	_restore_pace = pace_was
	_eng = ENGINE.instantiate()
	get_tree().root.add_child(_eng)
	await get_tree().process_frame
	# --bed: the Voice bus muted, for a mixdown (--write-movie) of everything
	# BUT the voices: the bed's own level, line by line. The bus only; the
	# player's voice-volume setting is not touched.
	if _args.has("bed"):
		var vb: int = AudioServer.get_bus_index("Voice")
		if vb != -1:
			AudioServer.set_bus_mute(vb, true)
	var from: int = maxi(int(String(_args.get("from", "1"))), 1)
	_eng.call("start", int(sc.get("vol", 1)), scene_id, -1, from)
	if from > 1:
		_last_idx = from - 1       # the lines before it are fast-forwarded, not played
	Engine.time_scale = speed
	AudioServer.playback_speed_scale = speed
	_running = true


var _was_typing: bool = false


func _row(ev: String, detail: String, idx: int) -> void:
	_rows.append("%.3f\t%d\t%s\t%s" % [_t, idx, ev, detail])


func _process(delta: float) -> void:
	if not _running or _eng == null:
		return
	_t += delta
	var now_usec: int = Time.get_ticks_usec()
	if _last_usec > 0 and now_usec - _last_usec > 80000:
		_row("hitch", "%d" % int((now_usec - _last_usec) / 1000.0), int(_eng.get("_node_idx")) - 1)
	_last_usec = now_usec
	_frames += 1
	_worst_dt = maxf(_worst_dt, delta)
	var idx: int = int(_eng.get("_node_idx")) - 1      # the node now on the page
	var player: AudioStreamPlayer = AudioMgr.get("_voice")
	var playing: bool = player != null and player.playing
	var stream: AudioStream = player.stream if player != null else null
	# a new stream is a new line even when the player never fell silent
	if playing and (not _was_voice or stream != _last_stream):
		if _was_voice:
			_row("v_end", "cut", _last_idx)
		_row("v_start", "%.3f" % (stream.get_length() if stream != null else 0.0), idx)
	elif _was_voice and not playing:
		_row("v_end", "", _last_idx)
	_was_voice = playing
	_last_stream = stream if playing else null
	# (2026-12-18) when the page's letters are all out: the text follows the
	# voice (GameEngine._pace_page_to_voice), so "typed" lands near the voice's
	# end, not a third of the way in
	var dlg: Node = _eng.get("_dlg")
	var typing: bool = dlg != null and dlg.visible and bool(dlg.call("is_typing"))
	if typing and not _was_typing:
		_row("type_start", "", idx)
	elif _was_typing and not typing:
		_row("typed", "", idx)
	_was_typing = typing
	_watch_sfx(idx)
	if _args.has("levels"):
		# which bus is carrying the bed: the loudest peak on each, once a second
		for b: String in LVL_BUSES:
			var bi: int = AudioServer.get_bus_index(b)
			if bi != -1:
				var pk: float = maxf(AudioServer.get_bus_peak_volume_left_db(bi, 0), AudioServer.get_bus_peak_volume_right_db(bi, 0))
				_lvl_peak[b] = maxf(float(_lvl_peak.get(b, -200.0)), pk)
		_lvl_t += delta
		if _lvl_t >= 1.0:
			var parts: PackedStringArray = PackedStringArray()
			for b: String in LVL_BUSES:
				parts.append("%s %.0f" % [b, maxf(float(_lvl_peak.get(b, -200.0)), -99.0)])
			_row("lvl", " | ".join(parts), idx)
			_lvl_t = 0.0
			_lvl_peak.clear()
	var air_now: String = String(AudioMgr.weather())
	air_now = "clear" if air_now == "" else air_now + "|" + String(AudioMgr.weather_where())
	if air_now != _last_air and not (_last_air == "" and air_now == "clear"):
		_row("air", air_now, idx)
	_last_air = air_now
	var tune: String = String(AudioMgr.get_current_track()) if AudioMgr.is_playing() else ""
	var tune_at: float = float(AudioMgr.get_playback_position()) if tune != "" else 0.0
	if tune != _music_was or tune_at < _music_at - 1.0:
		_row("music", "%s|%.1f|%.1f" % [tune.get_file(), tune_at, AudioServer.get_bus_volume_db(maxi(AudioServer.get_bus_index("BGM"), 0))], idx)
	_music_was = tune
	_music_at = tune_at
	if idx != _last_idx:
		_idle_t = 0.0
		_nudge_t = 0.0
		for j in range(max(_last_idx + 1, 0), idx + 1):
			if j < 0 or j >= _nodes.size() or not (_nodes[j] is Dictionary):
				continue
			var n: Dictionary = _nodes[j]
			var kind: String = String(n.get("t", ""))
			match kind:
				"narrate", "say", "think":
					var txt: String = String(n.get("text", ""))
					_row("line", "%s|%d|%s|%s" % [kind, txt.length(), "v" if String(n.get("voice", "")) != "" else "-", String(n.get("char", ""))], j)
					_lines += 1
				"bg":
					_row("bg", String(n.get("src", "")), j)
				"interlude":
					_row("card", String(n.get("text", "")), j)
				"end", "jump":
					_row(kind, "", j)
		_last_idx = idx
	else:
		_idle_t += delta
		# --nudge: a page AUTO cannot leave by itself (a phone text hides the
		# dialogue box it watches) is written down and pressed on, as a reader would
		if _args.has("nudge") and _idle_t > 12.0 and _idle_t - _nudge_t > 6.0 and bool(_eng.get("_waiting")):
			_nudge_t = _idle_t
			_row("stalled", "", idx)
			_eng.call("_advance")
	# done: the asked-for lines played, the scene ended, or nothing has moved
	# for two game minutes (a choice auto-play cannot leave, a stalled page)
	if _lines > _max_lines or idx >= _nodes.size() - 1 or _idle_t > 120.0:
		_finish()


## A pool player that has a new stream, or has started its stream over, has
## just been played.
func _watch_sfx(idx: int) -> void:
	var pool: Variant = SFXBank.get("_pool")
	var cache: Variant = SFXBank.get("_cache")
	if not (pool is Array) or not (cache is Dictionary):
		return
	for pv: Variant in (pool as Array):
		var p: AudioStreamPlayer = pv as AudioStreamPlayer
		if p == null:
			continue
		var key: int = p.get_instance_id()
		var pos: float = p.get_playback_position() if p.playing else -1.0
		var was: Array = _sfx_seen.get(key, [null, -1.0])
		if p.playing and (p.stream != was[0] or float(was[1]) < 0.0 or pos < float(was[1]) - 0.01):
			var preset: String = "?"
			for k: Variant in (cache as Dictionary):
				if (cache as Dictionary)[k] == p.stream:
					preset = String(k)
					break
			_row("sfx", preset, idx)
		_sfx_seen[key] = [p.stream, pos]


func _finish() -> void:
	_running = false
	Engine.time_scale = 1.0
	AudioServer.playback_speed_scale = 1.0
	Settings.set("auto_pace", _restore_pace)        # the tool leaves the player's setting as it found it
	var out: String = String(_args.get("out", "/tmp/auto_trace.tsv"))
	var f: FileAccess = FileAccess.open(out, FileAccess.WRITE)
	if f != null:
		f.store_string("\n".join(_rows) + "\n")
		f.close()
	print("[VnAutoTrace] %d rows → %s (lines %d · node %d of %d · idle %.1f s · %d frames, %.0f ms a frame of game time, worst %.0f ms)" % [_rows.size(), out, _lines, _last_idx, _nodes.size(), _idle_t, _frames, 1000.0 * _t / maxf(float(_frames), 1.0), 1000.0 * _worst_dt])
	get_tree().quit(0)
