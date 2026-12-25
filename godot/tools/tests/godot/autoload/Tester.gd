extends Node
# Drives the REAL AudioMgr.gd (copied in by godot_audiomgr.test.js) against fixture audio:
# .wav sibling fallback, stems manifest → AudioStreamSynchronized, intensity layers, fallback to the mix,
# Ogg temps (<base>.temp.ogg + .stems/*.ogg) with the manifest's loop / loop_offset, real audio winning.
var cap: AudioEffectCapture
var out := {}
var finished := 0

func _ready() -> void:
	await get_tree().process_frame
	var bus := AudioServer.get_bus_index("BGM")
	cap = AudioEffectCapture.new()
	cap.buffer_length = 4.0
	AudioServer.add_bus_effect(bus, cap)
	# 1. a catalog .ogg path with only a .wav beside it
	var s: AudioStream = AudioMgr._load_audio("assets/audio/bgm/plain.ogg")
	out["wav_fallback"] = s.get_class() if s else "null"
	# 2. stems
	AudioMgr.play_bgm("assets/audio/bgm/layered.ogg")
	await get_tree().create_timer(1.0).timeout
	out["stream"] = AudioMgr._bgm.stream.get_class()
	out["layers"] = AudioMgr.get_music_layers().size()
	out["length"] = snappedf(AudioMgr.get_stream_length(), 0.1)
	out["rms_full"] = await measure()
	AudioMgr.set_music_intensity(0.0, 0.1)
	await get_tree().create_timer(0.4).timeout
	out["rms_low"] = await measure()
	out["gains_low"] = AudioMgr.get_music_layers().map(func(l): return l.gain)
	AudioMgr.set_music_intensity(1.0, 0.1)
	await get_tree().create_timer(0.4).timeout
	out["rms_back"] = await measure()
	# 3. a manifest naming a missing stem plays the mix instead
	AudioMgr.play_bgm("assets/audio/bgm/broken.ogg")
	await get_tree().create_timer(1.5).timeout
	out["broken_stream"] = AudioMgr._bgm.stream.get_class() if AudioMgr._bgm.stream else "null"
	# 4. Ogg temps: found after the real src and the .wav, exact length, loop from the manifest
	out["tmp_can_play"] = AudioMgr.can_play("assets/audio/bgm/tmp_loop.ogg")
	var t: AudioStream = AudioMgr._load_audio("assets/audio/bgm/tmp_loop.ogg")
	out["tmp_class"] = t.get_class() if t else "null"
	if t is AudioStreamOggVorbis:
		out["tmp_loop"] = t.loop
		out["tmp_offset_frame"] = int(t.loop_offset * 44100.0)
		out["tmp_frames"] = int(round(t.get_length() * 44100.0))
	var r: AudioStream = AudioMgr._load_audio("assets/audio/raw/rawtmp.ogg")
	out["raw_class"] = r.get_class() if r else "null"
	if r is AudioStreamOggVorbis:
		out["raw_loop"] = r.loop
		out["raw_frames"] = int(round(r.get_length() * 44100.0))
	# 5. it loops in game: capture several loop points (1.5 s file, loop 0.5 → 1.5)
	AudioMgr._bgm.finished.connect(_on_finished)
	AudioMgr.play_bgm("assets/audio/bgm/tmp_loop.ogg")
	await get_tree().create_timer(1.6).timeout
	cap.clear_buffer()
	finished = 0
	await get_tree().create_timer(3.2).timeout
	seam(cap.get_buffer(cap.get_frames_available()), 882.0)
	out["seam_finished"] = finished
	# 6. Ogg stems
	AudioMgr.play_bgm("assets/audio/bgm/oggstems.ogg")
	await get_tree().create_timer(1.5).timeout
	var st = AudioMgr._bgm.stream
	out["ostems_class"] = st.get_class() if st else "null"
	out["ostems_layers"] = AudioMgr.get_music_layers().size()
	if st is AudioStreamSynchronized:
		out["ostems_sub"] = st.get_sync_stream(0).get_class()
		out["ostems_sub_loop"] = range(st.stream_count).map(func(i): return st.get_sync_stream(i).loop)
	AudioMgr.set_music_intensity(0.0, 0.1)
	await get_tree().create_timer(0.4).timeout
	out["ostems_gains_low"] = AudioMgr.get_music_layers().map(func(l): return l.gain)
	AudioMgr.set_music_intensity(1.0, 0.1)
	# 7. real audio wins
	AudioMgr.play_bgm("assets/audio/bgm/realwin.ogg")
	await get_tree().create_timer(1.5).timeout
	var rs = AudioMgr._bgm.stream
	out["real_class"] = rs.get_class() if rs else "null"
	out["real_len"] = snappedf(rs.get_length(), 0.01) if rs else 0.0
	out["real_loop"] = rs.loop if rs is AudioStreamOggVorbis else null
	var b: AudioStream = AudioMgr._load_audio("assets/audio/bgm/both.ogg")
	out["both_class"] = b.get_class() if b else "null"
	# a third-party temp (a cover from imported audio): playable while sketching, blocked when the project says so
	out["tp_can_play"] = AudioMgr.can_play("assets/audio/bgm/tpcover.ogg")
	ProjectSettings.set_setting("audio/block_third_party_temps", true)
	out["tp_blocked_can_play"] = AudioMgr.can_play("assets/audio/bgm/tpcover.ogg")
	var tpb = AudioMgr._load_audio("assets/audio/bgm/tpcover.ogg")
	out["tp_blocked_stream"] = tpb.get_class() if tpb else "null"
	out["tp_clean_still_plays"] = AudioMgr.can_play("assets/audio/bgm/tmp_loop.ogg")
	ProjectSettings.set_setting("audio/block_third_party_temps", false)
	# 8. THE SCORE: it holds the music — goes round by itself, keeps the
	# jukebox, the queue and a character's theme out, and lets go when told
	AudioMgr.jukebox_on = true
	out["score_plays"] = AudioMgr.play_score("assets/audio/bgm/realwin.ogg", {"lufs": -20.0, "xfade": 0.5}, 0.3)
	await get_tree().create_timer(3.4).timeout          # a 2 s file: past its own end
	out["score_still"] = [AudioMgr.is_playing(), AudioMgr.get_current_track()]
	out["score_round_at"] = snappedf(AudioMgr.get_playback_position(), 0.1)
	out["score_queue_kept_out"] = AudioMgr.enqueue_music("assets/audio/bgm/plain.wav")
	AudioMgr.request_scene_bgm("assets/audio/bgm/plain.wav")
	out["score_scene_kept_out"] = AudioMgr.get_current_track()
	AudioMgr.play_score("assets/audio/bgm/plain.wav", {"lufs": -20.0}, 0.6)
	await get_tree().create_timer(0.3).timeout
	out["score_both_sound"] = [AudioMgr._bgm.playing, AudioMgr._score_out.playing]
	await get_tree().create_timer(0.5).timeout
	out["score_after_fade"] = [AudioMgr._bgm.playing, AudioMgr._score_out.playing, AudioMgr.get_current_track()]
	# a rest: silence, held — the Music Player must not fill it — and the next cue comes out of it
	AudioMgr.rest_score(0.2)
	await get_tree().create_timer(1.2).timeout
	out["score_rest"] = [AudioMgr.is_scoring(), AudioMgr.is_playing(), AudioMgr.enqueue_music("assets/audio/bgm/plain.wav")]
	AudioMgr.play_score("assets/audio/bgm/realwin.ogg", {"lufs": -20.0}, 0.2)
	await get_tree().create_timer(0.4).timeout
	out["score_after_rest"] = [AudioMgr.is_playing(), AudioMgr.get_current_track()]
	AudioMgr._scene_src = ""
	AudioMgr.end_score(0.2)
	await get_tree().create_timer(0.5).timeout
	out["score_let_go"] = [AudioMgr.is_scoring(), AudioMgr.is_playing()]
	# 9. CHAPTER MUSIC FIRST: a chapter's own tunes turn, one after another; the same tune
	# plays on through a scene cut; a track the player picks is heard out; stop is stop
	const B := "assets/audio/bgm/"
	var list := [{"src": B + "plain.wav", "mix": {"lufs": -20.0, "xfade": 0.5}}, {"src": B + "realwin.ogg", "mix": {"lufs": -20.0, "xfade": 0.5}}]
	AudioMgr._scene_src = B + "layered.ogg"             # what the menu asked for, before the chapter
	out["chap_plays"] = [AudioMgr.play_chapter(list, 0.2), AudioMgr.get_current_track()]
	await get_tree().create_timer(1.5).timeout
	out["chap_cut"] = [AudioMgr.play_chapter([list[1], list[0]], 0.2), AudioMgr.get_current_track(), AudioMgr.get_playback_position() > 1.0]
	await get_tree().create_timer(3.0).timeout          # past the end of the first (4 s)
	out["chap_next"] = AudioMgr.get_current_track()
	await get_tree().create_timer(1.8).timeout          # and of the second (2 s): round to the first
	out["chap_round"] = AudioMgr.get_current_track()
	out["chap_asked"] = [AudioMgr.chapter_track(B + "realwin.ogg", 0.2), AudioMgr.get_current_track(), AudioMgr.chapter_track(B + "layered.ogg", 0.2)]
	AudioMgr.play_bgm(B + "tmp_loop.ogg")               # the player's own pick, in the Music Player
	await get_tree().create_timer(0.3).timeout
	out["chap_hand"] = [AudioMgr.is_scoring(), AudioMgr.play_chapter(list, 0.2)]
	AudioMgr._hand_src = ""
	out["chap_back"] = [AudioMgr.play_chapter(list, 0.2), AudioMgr.get_current_track()]
	out["chap_mode"] = [AudioMgr.music_mode()]
	AudioMgr.next_music_mode()
	out["chap_mode"].append_array([AudioMgr.music_mode(), AudioMgr.play_chapter(list, 0.2)])
	AudioMgr.next_music_mode()
	out["chap_mode"].append_array([AudioMgr.music_mode(), AudioMgr.play_chapter(list, 0.2)])
	AudioMgr.next_music_mode()
	out["chap_mode"].append(AudioMgr.music_mode())
	AudioMgr.play_chapter(list, 0.2)
	AudioMgr.stop_bgm()
	await get_tree().create_timer(3.6).timeout
	out["chap_stop"] = [AudioMgr.is_scoring(), AudioMgr.is_playing()]
	# the silent stub beside an approved take: the take is what plays
	out["stub_len"] = snappedf(AudioMgr._load_track(B + "stubbed.wav").get_length(), 0.1)
	print("RESULT " + JSON.stringify(out))
	get_tree().quit()

func _on_finished() -> void:
	finished += 1


# a looping sine through the bus: the second-order predictor residual x[n] - 2cos(w)x[n-1] + x[n-2] is ~0 for a
# clean sine and jumps at a restart, a gap or a seam
func seam(fr: PackedVector2Array, freq: float) -> void:
	var c2 := 2.0 * cos(2.0 * PI * freq / AudioServer.get_mix_rate())
	var worst := 0.0
	var quiet := 0
	var sum := 0.0
	for i in range(2, fr.size()):
		var e := absf(fr[i].x - c2 * fr[i - 1].x + fr[i - 2].x)
		worst = maxf(worst, e)
		sum += e
		if absf(fr[i].x) < 0.0005 and absf(fr[i - 1].x) < 0.0005 and absf(fr[i - 2].x) < 0.0005:
			quiet += 1
	out["seam_frames"] = fr.size()
	out["seam_worst"] = snappedf(worst, 0.00001)
	out["seam_typical"] = snappedf(sum / maxf(1.0, fr.size() - 2.0), 0.000001)
	out["seam_quiet"] = quiet


func measure() -> float:
	cap.clear_buffer()
	await get_tree().create_timer(0.6).timeout
	var fr := cap.get_buffer(cap.get_frames_available())
	var s := 0.0
	for v in fr:
		s += v.x * v.x + v.y * v.y
	return snappedf(sqrt(s / maxf(1.0, 2.0 * fr.size())), 0.0001)
