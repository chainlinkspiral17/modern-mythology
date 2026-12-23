extends Node
## VOICE CHAIN PROBE (2026-12-23, THE SOUND PASS draft 13): each take played
## through the game's own Voice bus — its levels gain, its filters, its
## compressor and limiter — and recorded where the bus ends, so the voice
## chain is measured on real takes, not guessed. Headless is enough: the
## dummy driver mixes.
##
##   godot --headless --path godot res://tools/VoiceChainProbe.tscn -- \
##     --files res://assets/audio/voice/vol6_ch11_kitchen/138.mp3,... --out /abs/dir
##
## Writes <out>/<scene>_<NNN>.wav per take (mono, 44.1 kHz, the bus output).
## Measure them with ffmpeg (ebur128, band filters) against the raw files.

var _rec: AudioEffectRecord = null


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var args: Dictionary = {}
	var ua: PackedStringArray = OS.get_cmdline_user_args()
	for i in ua.size():
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1] if i + 1 < ua.size() and not ua[i + 1].begins_with("--") else ""
	var out: String = String(args.get("out", ""))
	var files: PackedStringArray = String(args.get("files", "")).split(",", false)
	for i in 10:
		await get_tree().process_frame
	var vi: int = AudioServer.get_bus_index("Voice")
	_rec = AudioEffectRecord.new()
	AudioServer.add_bus_effect(vi, _rec)
	var chain: PackedStringArray = PackedStringArray()
	for e in AudioServer.get_bus_effect_count(vi):
		chain.append(AudioServer.get_bus_effect(vi, e).get_class())
	print("[probe] Voice bus: ", " → ".join(chain))
	for f: String in files:
		_rec.set_recording_active(true)
		AudioMgr.play_voice(f)
		var player: AudioStreamPlayer = AudioMgr.get("_voice")
		await get_tree().create_timer(0.1).timeout
		while player != null and player.playing:
			await get_tree().process_frame
		await get_tree().create_timer(0.3).timeout
		_rec.set_recording_active(false)
		var wav: AudioStreamWAV = _rec.get_recording()
		var name: String = f.get_base_dir().get_file() + "_" + f.get_file().get_basename() + ".wav"
		if wav != null:
			wav.save_to_wav(out.path_join(name))
			print("[probe] ", name, " ", wav.get_length(), " s")
	get_tree().quit()
