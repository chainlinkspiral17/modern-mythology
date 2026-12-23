extends Node
const _FPC = preload("res://scripts/FirstPersonController.gd")
## GAUNTLET PLAY-TEST BOT (2026-12-20): plays every TAROT GAUNTLET
## scenario end to end, the way a player would, and reports what happened.
##
##   godot --headless --path godot res://tools/GauntletPlaytest.tscn -- \
##       [--runs 6] [--only fool/the_leap] [--seed 1] [--json out.json]
##       [--difficulty-report]   (also list the never-won scenarios per difficulty)
##
## Each run instantiates the real TarotGauntletGame, dismisses the title
## card, and plays every turn through the engine's own entry points
## (_on_play_card, _on_space_clicked, _on_advance), answering the modals
## and pickers the game raises. Since round 6 it plays to win from the
## data, not from card ids: it values each card by what its effects do
## on a given space (see THE BOT'S BRAIN below), walks to where a card in
## hand is worth most, plays the exit when only the door is left, and
## never picks a `choose` option that ends the run. It pays every cost.
## Win rate by difficulty is its gauge; "peak" is how close a run came
## to a loss stat's max. The hand routes stay the proof of a scenario.
##
## Prints one line per scenario (wins / avg turns of max / peak
## pressure / losses by reason / "unhandled effect" lines), a summary,
## and the win rate by difficulty. Exit 1 if any run hung (no game end within max_turns + 4).

const GAME := preload("res://scenes/games/TarotGauntletGame.tscn")
const DATA := "res://resources/games/"

var _args: Dictionary = {}
var _rows: Array = []
var _hung: int = 0


func _ready() -> void:
	var ua: PackedStringArray = OS.get_cmdline_user_args()
	for i in ua.size():
		if ua[i].begins_with("--"):
			_args[ua[i].trim_prefix("--")] = ua[i + 1] if i + 1 < ua.size() and not ua[i + 1].begins_with("--") else ""
	_run_all.call_deferred()


func _scenarios() -> Array:
	var out: Array = []
	var only: String = String(_args.get("only", ""))
	var d := DirAccess.open(DATA)
	var arcs: PackedStringArray = d.get_directories()
	arcs.sort()
	for arc: String in arcs:
		var ad := DirAccess.open(DATA + arc)
		if ad == null:
			continue
		var files: PackedStringArray = ad.get_files()
		files.sort()
		for f: String in files:
			if not (f.begins_with("setup_") and f.ends_with(".json")):
				continue
			var sid: String = f.trim_prefix("setup_").trim_suffix(".json")
			var key: String = arc + "/" + sid
			if only != "" and not key.begins_with(only):
				continue
			var setup: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA + arc + "/" + f))
			if bool(setup.get("hidden", false)) and only != key:
				continue
			out.append({"arcana": arc, "id": sid, "key": key,
				"location": String(setup.get("location", "")),
				"hand": String(setup.get("hand", "")),
				"max_turns": int(setup.get("max_turns", 14)),
				"difficulty": String(setup.get("difficulty", "?"))})
	return out


func _run_all() -> void:
	if _args.has("resume-check"):
		await _resume_check()
		return
	if _args.has("pad-check"):
		await _pad_check()
		return
	if _args.has("camera-tour"):
		await _camera_tour(String(_args["camera-tour"]))
		return
	if _args.has("script"):
		await _scripted(String(_args["script"]))
		return
	var runs: int = int(_args.get("runs", "6"))
	var base_seed: int = int(_args.get("seed", "1"))
	var scens: Array = _scenarios()
	print("GAUNTLET PLAYTEST · %d scenarios × %d runs" % [scens.size(), runs])
	for sc: Dictionary in scens:
		var row: Dictionary = {"key": sc.key, "difficulty": sc.difficulty, "runs": [],
			"wins": 0, "losses": {}, "turns": 0, "peak": 0.0, "held": 0, "max_turns": sc.max_turns, "unhandled": {}, "hung": 0}
		for r in runs:
			var res: Dictionary = await _play_one(sc, base_seed * 1000 + r)
			row.runs.append(res)
			if res.outcome == "win":
				row.wins += 1
				if String(res.reason) == "shift_end":
					row.held += 1
			elif res.outcome == "hung":
				row.hung += 1
				_hung += 1
			else:
				row.losses[res.reason] = int(row.losses.get(res.reason, 0)) + 1
			row.turns += int(res.turns)
			row.peak += float(res.peak)
			for u: String in res.unhandled:
				row.unhandled[u] = int(row.unhandled.get(u, 0)) + 1
		_rows.append(row)
		var loss_s: PackedStringArray = []
		for k in row.losses:
			loss_s.append("%s×%d" % [k, row.losses[k]])
		print("%-52s %-6s win %d/%d%s  avg %.1f/%d turns  peak %d%%  losses[%s]%s%s" % [
			sc.key, sc.difficulty, row.wins, runs, (" (%d held out)" % row.held) if row.held > 0 else "",
			float(row.turns) / max(1, runs), sc.max_turns,
			roundi(100.0 * row.peak / max(1, runs)),
			", ".join(loss_s),
			("  HUNG×%d" % row.hung) if row.hung > 0 else "",
			("  unhandled:" + str(row.unhandled.keys())) if not row.unhandled.is_empty() else ""])
	var tot_runs: int = 0
	var tot_wins: int = 0
	var never: Array = []
	for row: Dictionary in _rows:
		tot_runs += row.runs.size()
		tot_wins += int(row.wins)
		if int(row.wins) == 0:
			never.append(row.key)
	print("SUMMARY · %d runs · %d wins · %d hung · %d/%d scenarios never won by the bot" % [
		tot_runs, tot_wins, _hung, never.size(), _rows.size()])
	# Win rate by difficulty: the bot as a difficulty gauge (easy should
	# win most, hard least). --difficulty-report also lists the never-won.
	var by_diff: Dictionary = {}
	for row: Dictionary in _rows:
		var dk: String = String(row.difficulty)
		if not by_diff.has(dk):
			by_diff[dk] = [0, 0, 0, 0, 0.0]   # wins, runs, scenarios won at least once, scenarios, peak sum
		by_diff[dk][0] += int(row.wins)
		by_diff[dk][1] += row.runs.size()
		by_diff[dk][2] += 1 if int(row.wins) > 0 else 0
		by_diff[dk][3] += 1
		by_diff[dk][4] += float(row.peak)
	var parts: PackedStringArray = []
	var order: Array = ["easy", "medium", "hard"]
	for dk2: String in by_diff:
		if not (dk2 in order):
			order.append(dk2)
	for dk: String in order:
		if by_diff.has(dk):
			var bd: Array = by_diff[dk]
			parts.append("%s %d/%d runs (%d%%), %d/%d scenarios, peak %d%%" % [dk, bd[0], bd[1], roundi(100.0 * bd[0] / maxf(1.0, bd[1])), bd[2], bd[3], roundi(100.0 * bd[4] / maxf(1.0, bd[1]))])
	print("BY DIFFICULTY · " + " · ".join(parts))
	if _args.has("difficulty-report"):
		for dk: String in order:
			var nv: PackedStringArray = []
			for row: Dictionary in _rows:
				if String(row.difficulty) == dk and int(row.wins) == 0:
					nv.append(String(row.key))
			print("  never won · %s: %s" % [dk, ", ".join(nv) if not nv.is_empty() else "-"])
	if _args.has("json"):
		var f := FileAccess.open(String(_args["json"]), FileAccess.WRITE)
		f.store_string(JSON.stringify(_rows, " "))
	get_tree().quit(1 if _hung > 0 else 0)


# --resume-check: play THE LEAP until someone is connected, quit to the
# save, start it again, and compare what came back.
func _resume_check() -> void:
	var sc: Dictionary = {"arcana": "fool", "id": "the_leap", "location": "dambrosios", "hand": "john_frank", "max_turns": 14}
	var game: Control = GAME.instantiate()
	game.start_scenario("fool", "dambrosios", "john_frank", "the_leap", false)
	var sp: String = game._gauntlet_save_path()
	if FileAccess.file_exists(sp):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(sp))
	game._view_mode = "map"
	add_child(game)
	await get_tree().process_frame
	seed(7)
	_brain = {}
	while not game._game_over and (game._connections_made as Array).is_empty() and int(game._turn) < 12:
		_clear_overlays(game)
		if int(game._phase) == 0:
			_act(game)
		elif int(game._phase) == 1:
			_plan(game)
		_clear_overlays(game)
		if not (game._connections_made as Array).is_empty():
			break
		game._on_advance()
		await get_tree().process_frame
	game._write_gauntlet_save()
	var want := {"turn": game._turn, "connections": (game._connections_made as Array).duplicate(),
		"inventory": (game._inventory as Array).duplicate(), "bindle": game._bindle_assembled,
		"faith_calls": game._call_faith_count}
	game._game_over = true   # leave without the exit path clearing the save
	game.queue_free()
	await get_tree().process_frame
	var g2: Control = GAME.instantiate()
	g2.start_scenario("fool", "dambrosios", "john_frank", "the_leap", false)
	g2._view_mode = "map"
	add_child(g2)
	await get_tree().process_frame
	var got := {"turn": g2._turn, "connections": g2._connections_made, "inventory": g2._inventory,
		"bindle": g2._bindle_assembled, "faith_calls": g2._call_faith_count}
	var ok: bool = str(want) == str(got)
	print("RESUME CHECK %s\n  saved:   %s\n  resumed: %s" % ["✓" if ok else "✗", str(want), str(got)])
	g2._clear_gauntlet_save()
	get_tree().quit(0 if ok else 1)


# --pad-check: a turn of THE LEAP on a pad alone, through real joypad
# events (GamepadMgr turns X into E, B into Esc). Exit 1 on any ✗.
func _pad(button: int) -> void:
	for down: bool in [true, false]:
		var ev := InputEventJoypadButton.new()
		ev.device = 0
		ev.button_index = button
		ev.pressed = down
		Input.parse_input_event(ev)
		await get_tree().process_frame
	for _f in 3:
		await get_tree().process_frame


# --camera-tour arcana/scenario [--spaces a,b] [--shots DIR] [--hud off]
# Stands the player on each space of the scenario's board in turn and
# screenshots the first-person view: one picture per space, for framing
# the 3D cameras (location JSON "fp_cameras"). Needs a real renderer
# (xvfb-run ... --rendering-driver opengl3), not --headless.
func _camera_tour(key: String) -> void:
	var sc: Dictionary = {}
	for s: Dictionary in _scenarios():
		if String(s.key) == key:
			sc = s
	if sc.is_empty():
		print("no scenario %s" % key)
		get_tree().quit(1)
		return
	var game: Control = GAME.instantiate()
	game.start_scenario(sc.arcana, sc.location, sc.hand, sc.id, false)
	SaveSystem.set_record("gauntlet_tutorial:%s:%s" % [sc.arcana, sc.id], {"seen": true})
	add_child(game)
	for _f in 10:
		await get_tree().process_frame
	game._dismiss_title_card()
	var dir: String = String(_args.get("shots", "/tmp/camera_tour"))
	DirAccess.make_dir_recursive_absolute(dir)
	if String(_args.get("hud", "on")) == "off":
		_FPC.hud_visible = false
	var only: PackedStringArray = String(_args.get("spaces", "")).split(",", false)
	for sp: Dictionary in (game._location.get("spaces", []) as Array):
		var sid: String = String(sp.get("id", ""))
		if not only.is_empty() and not (sid in only):
			continue
		game._player_pos = sid
		game._render()
		for _f in 30:
			await get_tree().process_frame
		await get_tree().create_timer(0.6).timeout
		var img: Image = get_viewport().get_texture().get_image()
		var out: String = "%s/%s_%s.png" % [dir, String(sc.location), sid]
		img.save_png(out)
		var spec: Dictionary = game._camera_spec_for_space(sid)
		print("TOUR %s · %s · fp=%s · cam=%s" % [sc.location, sid, str(game._fp_backdrop), str(spec.get("origin", "-"))])
	_FPC.hud_visible = true
	game.queue_free()
	get_tree().quit(0)


func _pad_check() -> void:
	var bad: int = 0
	var game: Control = GAME.instantiate()
	game.start_scenario("fool", "dambrosios", "john_frank", "the_leap", false)
	var sp: String = game._gauntlet_save_path()
	if FileAccess.file_exists(sp):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(sp))
	SaveSystem.set_record("gauntlet_tutorial:fool:the_leap", {"seen": true})
	game._view_mode = "map"
	add_child(game)
	for _f in 6:
		await get_tree().process_frame
	var checks: Array = []
	await _pad(JOY_BUTTON_A)
	checks.append(["A closes the title card", game._title_overlay == null])
	var fo: Control = get_viewport().gui_get_focus_owner()
	checks.append(["a hand card has focus", fo != null and String(fo.get_meta("pad_key", "")).begins_with("hand:")])
	var k0: String = String(fo.get_meta("pad_key", "")) if fo != null else ""
	await _pad(JOY_BUTTON_DPAD_RIGHT)
	fo = get_viewport().gui_get_focus_owner()
	var k1: String = String(fo.get_meta("pad_key", "")) if fo != null else ""
	checks.append(["d-pad right moves to the next card (%s → %s)" % [k0, k1], k1 != "" and k1 != k0])
	# Focus the first playable card, open it with A, play it with A.
	game._pad_focus_key = ""
	game._pad_restore_focus()
	await get_tree().process_frame
	fo = get_viewport().gui_get_focus_owner()
	var t0: int = int(game._time)
	var h0: String = String(fo.get_meta("pad_key", "")) if fo != null else ""
	await _pad(JOY_BUTTON_A)
	var modal: Node = game._pad_modal()
	fo = get_viewport().gui_get_focus_owner()
	checks.append(["A opens the card view with its play button focused", modal != null and fo != null and fo.has_meta("pad_default")])
	await _pad(JOY_BUTTON_A)
	for _f in 12:
		await get_tree().process_frame
	checks.append(["A plays %s" % h0, int(game._time) < t0 or game._log_buffer[-1].find("played") >= 0 or (game._log_buffer as Array).slice(-8).any(func(l: String) -> bool: return l.find("played") >= 0)])
	var pm: PopupMenu = null
	for ch in game.get_children():
		if ch is PopupMenu and (ch as PopupMenu).visible:
			pm = ch
	if h0 == "hand:walk":
		checks.append(["WALK opens the destination picker", pm != null])
		if pm != null:
			var pos0: String = game._player_pos
			await _pad(JOY_BUTTON_A)   # ui_accept on the popup's focused item
			for _f in 4:
				await get_tree().process_frame
			checks.append(["A picks a destination (%s → %s)" % [pos0, game._player_pos], game._player_pos != pos0])
	game._pad_restore_focus()
	await get_tree().process_frame
	fo = get_viewport().gui_get_focus_owner()
	checks.append(["focus comes back to the hand after the play", fo != null and String(fo.get_meta("pad_key", "")).begins_with("hand:")])
	await _pad(JOY_BUTTON_A)
	await _pad(JOY_BUTTON_B)
	checks.append(["B closes a card view", game._pad_modal() == null])
	var ph0: int = int(game._phase)
	await _pad(JOY_BUTTON_X)
	checks.append(["X ends the action phase", int(game._phase) != ph0])
	for c: Array in checks:
		print("  %s %s" % ["✓" if c[1] else "✗", c[0]])
		if not c[1]:
			bad += 1
	print("PAD CHECK · %d of %d" % [checks.size() - bad, checks.size()])
	game._clear_gauntlet_save()
	get_tree().quit(1 if bad > 0 else 0)


# --script FILE [--only arcana/scenario] [--seed N]: play a run by hand.
# One command a line, # for comments:
#   go SPACE        walk one step (costs 1 Time)
#   play CARD       play a card from the hand (answers its pickers with
#                   the first option; "play walk >booth_6" picks that row)
#   buy CARD        buy from the tableau (PLANNING)
#   pick N          answer an open chooser / modal with button N
#   end             End the current phase
#   until action    End phases until the next ACTION
# Prints the state after every line and the log lines it caused.
func _state_line(g: Control) -> String:
	var vis: PackedStringArray = []
	for vid in g._visitors_state:
		var st: Dictionary = g._visitors_state[vid]
		if st.get("arrived", false) and not st.get("consumed", false):
			vis.append("%s@%s:%s%s" % [vid, st.get("pos", "?"), int(st.get("progress", 0)), "✓" if st.get("connected", false) else ""])
	var extra: String = ""
	if int(g._stagnation_per_turn) > 0 or int(g._stagnation) > 0:
		extra = " stagnation=%d/%d" % [g._stagnation, int(g._setup.get("loss_conditions", {}).get("stagnation_max", 12))]
	return "T%d %s time=%d inertia=%d%s sanity=%d at=%s conn=%d bindle=%s inv=%s hand=%s | %s" % [
		g._turn, ["ACTION", "PLANNING", "SHADOW", "DRIFT", "UPKEEP"][int(g._phase)], g._time, g._inertia, extra, g._sanity,
		g._player_pos, (g._connections_made as Array).size(), g._bindle_assembled, str(g._inventory),
		",".join(PackedStringArray(g._hand_cards)), " ".join(vis)]


func _scripted(path: String) -> void:
	var key: String = String(_args.get("only", "fool/the_leap"))
	var arc: String = key.get_slice("/", 0)
	var sid: String = key.get_slice("/", 1)
	var setup: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA + arc + "/setup_" + sid + ".json"))
	var g: Control = GAME.instantiate()
	g.start_scenario(arc, String(setup.get("location", "")), String(setup.get("hand", "")), sid, false)
	var sp: String = g._gauntlet_save_path()
	if FileAccess.file_exists(sp):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(sp))
	SaveSystem.set_record("gauntlet_tutorial:%s:%s" % [arc, sid], {"seen": true})
	g._view_mode = "map"
	g.rng_seed = int(_args.get("seed", "1"))
	add_child(g)
	await get_tree().process_frame
	g._dismiss_title_card()
	var lines: PackedStringArray = FileAccess.get_file_as_string(path).split("\n")
	print("   " + _state_line(g))
	for raw: String in lines:
		var ln: String = raw.get_slice("#", 0).strip_edges()
		if ln == "" or g._game_over:
			continue
		var logn: int = (g._log_buffer as PackedStringArray).size()
		var w: PackedStringArray = ln.split(" ", false)
		match w[0]:
			"go":
				g._on_space_clicked(w[1])
			"play":
				if w[1] in g._hand_cards:
					g._on_play_card(w[1])
				else:
					print("     (not in hand: %s)" % w[1])
			"buy":
				g._on_buy_card(w[1])
			"pick":
				_press_nth(g, int(w[1]))
			"end":
				g._on_advance()
			"until":
				for _i in 8:
					if g._game_over or (int(g._phase) == 0 and _i > 0):
						break
					g._on_advance()
					await get_tree().process_frame
					_drain(g)
		await get_tree().process_frame
		# A destination picker: ">space" picks that row, else the first.
		for ch in g.get_children():
			if ch is PopupMenu and not ch.is_queued_for_deletion():
				var want: String = w[w.size() - 1].trim_prefix(">") if w[w.size() - 1].begins_with(">") else ""
				var idx: int = 0
				for i in (ch as PopupMenu).item_count:
					if want != "" and (ch as PopupMenu).get_item_text(i).to_lower().find(_label_of(g, want).to_lower()) >= 0:
						idx = i
				(ch as PopupMenu).id_pressed.emit(idx)
		await get_tree().process_frame
		var rx := RegEx.new()
		rx.compile("\\[/?[a-z]+[^\\]]*\\]")
		var buf: PackedStringArray = g._log_buffer
		print("> " + ln)
		for i in range(logn, buf.size()):
			var t: String = rx.sub(buf[i], "", true).strip_edges()
			if t != "" and not t.begins_with("» popping"):
				print("     " + t.left(150))
		var modal: Node = g._pad_modal()
		if modal != null and String(modal.name) == "drawn_card_modal":
			_drain(g)
		elif modal != null:
			var bl: Array = []
			_collect_buttons(modal, bl)
			print("     [modal open · pick N: %s]" % ", ".join(PackedStringArray(bl.map(func(b: Button) -> String: return (b.text.strip_edges() if b.text.strip_edges() != "" else b.tooltip_text.get_slice("\n", 0)).left(30)))))
		print("   " + _state_line(g))
	print("RESULT · %s · turn %d" % [String(g._last_outcome) if g._game_over else "still playing", g._turn])
	get_tree().quit(0)


func _drain(g: Control) -> void:
	for _i in 6:
		var m: Node = g.get_node_or_null("drawn_card_modal")
		if m == null:
			return
		m.queue_free()
		m.name = "drawn_card_gone"


func _press_nth(g: Control, n: int) -> void:
	var modal: Node = g._pad_modal()
	if modal == null:
		return
	var bl: Array = []
	_collect_buttons(modal, bl)
	if n < bl.size():
		(bl[n] as Button).pressed.emit()


func _play_one(sc: Dictionary, run_seed: int) -> Dictionary:
	var game: Control = GAME.instantiate()
	game.start_scenario(sc.arcana, sc.location, sc.hand, sc.id, false)
	# Never resume a mid-run save left by an earlier run.
	var sp: String = game._gauntlet_save_path()
	if FileAccess.file_exists(sp):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(sp))
	# Every run plays as a first run: the tutorial tips show.
	SaveSystem.set_record("gauntlet_tutorial:%s:%s" % [sc.arcana, sc.id], {})
	if not _args.has("fp"):
		# The first-person 3D view builds a whole locale per render; the
		# rules don't need it. --fp plays with it on.
		game._view_mode = "map"
	var t0: int = Time.get_ticks_msec()
	game.rng_seed = run_seed
	if _args.has("vantage"):
		game.fp_vantage_style = String(_args["vantage"])
	add_child(game)
	await get_tree().process_frame
	await get_tree().process_frame
	seed(run_seed)
	_bot_target = ""
	_brain = {}
	_brain_init(game)
	if _args.has("shots"):
		await _shot(game, "00_title")
	var cap: int = int(sc.max_turns) + 4
	var steps: int = 0
	var peak: float = 0.0
	while not game._game_over and int(game._turn) <= cap and steps < 4000:
		steps += 1
		peak = maxf(peak, _pressure_peak(game))
		_clear_overlays(game)
		await _coach_step(game)
		if int(game._phase) == 0:   # ACTION
			if _args.has("shots") and int(game._turn) <= 3:
				_clear_overlays(game)
				await _shot(game, "t%d_start" % int(game._turn))
			_act(game)
			if _args.has("shots") and int(game._turn) <= 3:
				await _shot(game, "t%d_played" % int(game._turn))
			await _coach_step(game)
			_clear_overlays(game)
		elif int(game._phase) == 1:   # PLANNING
			await _coach_step(game)
			_plan(game)
			await _coach_step(game)
		if game._game_over:
			break
		game._on_advance()
		# DRIFT/UPKEEP auto-advance on a timer; we advance by hand, and
		# the timer's serial/phase guard turns its own call into a no-op.
		await get_tree().process_frame
	if _args.has("shots"):
		await _shot(game, "99_end")
	var outcome: String = "hung"
	var reason: String = ""
	if game._game_over:
		outcome = "win" if String(game._last_outcome) == "won" else "loss"
		var sm: Dictionary = game._last_summary
		reason = String(sm.get("reason", sm.get("finale_id", sm.get("threshold", ""))))
	var unhandled: Array = []
	for line: String in game._log_buffer:
		var i: int = line.find("(unhandled effect: ")
		if i >= 0:
			var k: String = line.substr(i + 19).get_slice(")", 0)
			if not (k in unhandled):
				unhandled.append(k)
	var res := {"ms": Time.get_ticks_msec() - t0, "seed": run_seed, "outcome": outcome, "reason": reason,
		"turns": int(game._turn), "peak": maxf(peak, _pressure_peak(game)), "connections": (game._connections_made as Array).size(),
		"bindle": bool(game._bindle_assembled), "inertia": int(game._inertia),
		"faith": bool((game._visitors_state.get("faith", {}) as Dictionary).get("connected", false)),
		"unhandled": unhandled, "log_tail": (game._log_buffer as Array).slice(-6)}
	if _args.has("dumplog"):
		var rx := RegEx.new()
		rx.compile("\\[/?[a-z]+[^\\]]*\\]")
		for line: String in game._log_buffer:
			print("   | " + rx.sub(line, "", true))
	if _args.has("verbose"):
		print("   run %d → %s %s t%d c%d bindle=%s faith=%s inertia=%d  %d ms" % [run_seed, outcome, reason, res.turns, res.connections, res.bindle, res.faith, res.inertia, res.ms])
	var save_path: String = game._gauntlet_save_path()
	game.queue_free()
	await get_tree().process_frame
	if FileAccess.file_exists(save_path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(save_path))
	return res


# Title card, drawn-card popups, visitor arrivals, choosers, pickers:
# answer them the way a player clicking through would.
# --shots DIR (needs a real renderer, e.g. xvfb-run, not --headless):
# PNGs of the board as the player sees it, named <scenario>_<tag>.png.
func _shot(game: Control, tag: String) -> void:
	if not _args.has("shots"):
		return
	for _f in 8:
		await get_tree().process_frame
	var dir: String = String(_args["shots"])
	DirAccess.make_dir_recursive_absolute(dir)
	var img: Image = get_viewport().get_texture().get_image()
	img.save_png("%s/%s_%s.png" % [dir, String(game._arcana_id) + "-" + String(game._scenario_id), tag])


# A tip that only "Got it" closes: picture it (--shots), then press it,
# the way a player reads it and moves on.
func _coach_step(game: Control) -> void:
	for _i in 4:
		var c: Control = game._coach
		if c == null or not is_instance_valid(c) or c._closing or c.idx >= c.steps.size():
			return
		var st: Dictionary = c.steps[c.idx]
		if _args.has("shots"):
			var tag: String = "tip%02d_%s" % [c.idx + 1, String(st.get("id", ""))]
			if not _shot_tags.has(tag) and c.visible:
				_shot_tags[tag] = true
				await _shot(game, tag)
		if not (st.get("done_when", {}) as Dictionary).has("dismiss") or not c.visible:
			return
		c.next_tip()


var _shot_tags: Dictionary = {}


func _clear_overlays(game: Control) -> void:
	for _guard in 12:
		var did: bool = false
		if game._dismiss_title_card():
			did = true
		for child: Node in game.get_children():
			if child.is_queued_for_deletion():
				continue
			if child is PopupMenu:
				var pm: PopupMenu = child
				if pm.item_count > 0:
					pm.id_pressed.emit(_pick_popup_index(game, pm))
				else:
					pm.queue_free()
				did = true
			elif child.name.begins_with("drawn_card_modal") or child.name.begins_with("pane_modal_dim"):
				var btns: Array = []
				_collect_buttons(child, btns)
				var live: Array = btns.filter(func(b: Button) -> bool: return b.visible and not b.disabled)
				if live.is_empty() or not _answer_modal(game, live):
					child.queue_free()
				did = true
		if not did:
			return


# A modal the room raised: a "Choose one" (score each option by what
# its effects do, never the red one that ends the run), a discard
# picker (let go of the least useful cards), or a plain popup.
func _answer_modal(game: Control, live: Array) -> bool:
	var toggles: Array = live.filter(func(b: Button) -> bool: return b.toggle_mode)
	if not toggles.is_empty():
		return _answer_discard(game, live, toggles)
	# Red options (the engine marks those whose effects can set a named
	# loss) are scored by what they would do right now; without an index
	# for the label, leave them alone.
	var safe: Array = live.filter(func(b: Button) -> bool: return b.tooltip_text != "Choosing this ends the run.")
	if safe.is_empty():
		safe = live
	if _brain.is_empty():
		(safe[randi() % safe.size()] as Button).pressed.emit()
		return true
	_pot_memo.clear()
	var best: Button = null
	var best_v: float = -INF
	for b: Button in live:
		var readings: Array = (_brain.choose as Dictionary).get(b.text.strip_edges(), [])
		var v: float = randf() * 0.5
		if not readings.is_empty():
			var worst: float = INF
			for opt: Array in readings:
				worst = minf(worst, _eval(game, opt, String(game._player_pos), _new_ctx(), 0))
			v += worst
		elif not (b in safe):
			v += _LOSS_VALUE
		if v > best_v:
			best_v = v
			best = b
	best.pressed.emit()
	return true


func _answer_discard(game: Control, live: Array, toggles: Array) -> bool:
	var confirm: Button = null
	for b: Button in live:
		if not b.toggle_mode and b.text.begins_with("Discard"):
			confirm = b
	if confirm == null:
		return false
	var want: int = 1
	var rx := RegEx.new()
	rx.compile("/ *(\\d+)")
	var m: RegExMatch = rx.search(confirm.text)
	if m != null:
		want = int(m.get_string(1))
	_pot_memo.clear()
	var scored: Array = []
	for b: Button in toggles:
		var cid: String = ""
		for c: String in game._hand_cards:
			if String((game._action_cards.get(c, {}) as Dictionary).get("title", c)) == b.text:
				cid = c
		scored.append([_best_value_anywhere(game, cid) if cid != "" else 0.0, b])
	scored.sort_custom(func(a: Array, b2: Array) -> bool: return float(a[0]) < float(b2[0]))
	for i in mini(want, scored.size()):
		(scored[i][1] as Button).button_pressed = true
	confirm.pressed.emit()
	return true


func _collect_buttons(n: Node, out: Array) -> void:
	for c in n.get_children():
		if c is Button:
			out.append(c)
		_collect_buttons(c, out)


# Destination pickers list spaces by distance. Aim at the bot's
# current target (the space nearest it), else the old goal tiers.
func _pick_popup_index(game: Control, pm: PopupMenu) -> int:
	if _bot_target != "":
		var dist: Dictionary = _bfs_dist(game, _bot_target)
		var best_i: int = -1
		var best_d: int = 9999
		for i in pm.item_count:
			var lab: String = pm.get_item_text(i).trim_prefix("→ ").get_slice("   (", 0).strip_edges()
			for s: Dictionary in (game._location.get("spaces", []) as Array):
				if String(s.get("label", s.get("id", ""))) == lab:
					var d: int = int(dist.get(String(s.get("id", "")), 9999))
					if d < best_d:
						best_d = d
						best_i = i
		if best_i >= 0:
			return best_i
	var targets: Array = _goal_spaces(game)
	for i in pm.item_count:
		var t: String = pm.get_item_text(i).to_lower()
		for sid: String in targets:
			if t.find(String(_label_of(game, sid)).to_lower()) >= 0:
				return i
	return randi() % pm.item_count


func _label_of(game: Control, sid: String) -> String:
	for s: Dictionary in (game._location.get("spaces", []) as Array):
		if String(s.get("id", "")) == sid:
			return String(s.get("label", sid))
	return sid


# Where to walk next, by tier: a door once the run can win; a ready
# order to fetch; someone whose order we carry; someone to meet; a pile.
func _goal_spaces(game: Control) -> Array:
	var tiers: Array = [[], [], [], [], [], [], []]
	var spaces: Array = game._location.get("spaces", [])
	if game._win_conditions_met() or _only_door_missing(game):
		for s: Dictionary in spaces:
			if String(s.get("kind", "")) == "threshold":
				tiers[0].append(String(s.get("id", "")))
	for iid in (game._pile_state.get("order_window", []) as Array):
		if not game._order_pending.get(iid, false) and not (iid in game._inventory):
			tiers[1].append("order_window")
	tiers[5] = _bindle_piles(game)
	for vid in game._visitors_state:
		var st: Dictionary = game._visitors_state[vid]
		if not st.get("arrived", false) or st.get("connected", false) or st.get("consumed", false):
			continue
		var ord: String = String((game._visitors_def.get(vid, {}) as Dictionary).get("order_item", ""))
		var cvv: Variant = (game._visitors_def.get(vid, {}) as Dictionary).get("connect_via", null)
		if cvv is Dictionary and not (cvv as Dictionary).is_empty():
			continue   # they connect their own way; walking to them does nothing
		if ord != "" and ord in game._inventory:
			tiers[2].append(String(st.get("pos", "")))
		elif int(st.get("progress", 0)) == 0:
			tiers[6].append(String(st.get("pos", "")))   # greet before they walk out
		else:
			tiers[3].append(String(st.get("pos", "")))
	for pid in game._pile_state:
		if pid != "order_window" and not (game._pile_state[pid] as Array).is_empty():
			tiers[4].append(String(pid))
	var order: Array = [0, 1, 2, 6, 5, 3, 4]
	if (game._connections_made as Array).size() >= 2 or int(game._turn) >= 10:
		order = [0, 5, 1, 2, 6, 3, 4]   # nearly there: finish the bundle first
	for ti in order:
		if not (tiers[ti] as Array).is_empty():
			return tiers[ti]
	return []


# Everything on the GOAL checklist is done except standing at a door.
# _win_conditions_met() includes the door, so without this the bot
# never set off for one (0 LEAP wins in 60 runs).
func _only_door_missing(game: Control) -> bool:
	var items: Array = game._goal_items()
	if items.is_empty():
		return false
	for it: Dictionary in items:
		if String(it.get("label", "")).begins_with("at a door"):
			continue
		if not bool(it.get("done", false)):
			return false
	return true


# The Fool's bundle: the pile that still holds a piece we lack.
func _bindle_piles(game: Control) -> Array:
	if String(game._arcana_id) != "fool" or game._bindle_assembled \
			or not bool((game._setup.get("win_conditions", {}) as Dictionary).get("require_bindle_assembled", true)):
		return []
	var out: Array = []
	var need_contents: bool = not game._has_contents()
	for pid in game._pile_state:
		var pile: Array = game._pile_state[pid]
		if pile.is_empty():
			continue
		if not ("stick" in game._inventory) and "stick" in pile:
			out.append(String(pid))
		elif not ("cloth" in game._inventory) and "cloth" in pile:
			out.append(String(pid))
		elif need_contents and bool((game._piles_def.get(pid, {}) as Dictionary).get("draw_one_keep_or_putback", false)):
			out.append(String(pid))
	return out


func _bfs_step(game: Control, targets: Array) -> String:
	var adj: Dictionary = game._location.get("adjacency", {})
	var start: String = game._player_pos
	var prev: Dictionary = {start: ""}
	var q: Array = [start]
	while not q.is_empty():
		var cur: String = q.pop_front()
		if cur != start and cur in targets:
			var step: String = cur
			while String(prev[step]) != start:
				step = String(prev[step])
			return step
		for n: String in adj.get(cur, []):
			if not prev.has(n):
				prev[n] = cur
				q.append(n)
	return ""


# ══ THE BOT'S BRAIN (2026-12-22, round 6) ═══════════════════════════
# The bot used to know four card ids (GREET LISTEN DELIVER SIT WITH),
# so it never connected anyone in a Wave-2 or major-arcana room and won
# 1 scenario of 88. Now it reads what each card DOES from the data and
# plays to win, the same way for every scenario:
#   · a card's worth is the sum of its effects as they would resolve on
#     a given space right now (conditions evaluated, `choose` options
#     scored, a loss option never taken);
#   · an effect is worth something when it moves an unmet win condition
#     (a named flag or counter, a connection, a goal stat), heads off a
#     named loss clock (`scenario_deadlines.unless`), feeds a card or
#     branch that does (flags and counters other cards test), or brings
#     a pressure stat (Inertia / Stagnation / Doubt) down as it nears
#     its max;
#   · each ACTION step it plays the best card here, or walks toward the
#     space where a card in hand is worth most (BFS on the adjacency),
#     or toward a door once only the door is left, and plays the exit;
#   · PLANNING buys tableau cards worth their Time.
# It plays through the engine's own entry points and pays every cost.
# The hand routes stay the proof of the intended win; the bot is the
# regression net and the difficulty gauge.

var _brain: Dictionary = {}       # per-run index built from the scenario's data
var _bot_target: String = ""      # the space the bot is walking toward (pickers aim here)
var _pot_memo: Dictionary = {}    # cleared at every decision

const _MAJORS := ["magician", "chariot", "lovers", "hierophant", "emperor", "empress", "priestess"]
const _GOAL_STATS := ["miles", "bloom", "ledger", "signal", "sync", "harvest", "authority", "doctrine",
	"verb", "fuel", "inspiration", "insight"]
const _LOSS_VALUE := -1000000.0


# The highest a loss stat got, as a share of its max (Inertia,
# Stagnation, Doubt where the scenario ends on them): how close the
# run came to losing, the difficulty gauge for a run the bot wins.
func _pressure_peak(game: Control) -> float:
	var lc: Dictionary = game._setup.get("loss_conditions", {})
	var p: float = float(game._inertia) / float(maxi(1, int(lc.get("inertia_max", 12))))
	if lc.has("stagnation_max") or int(game._stagnation_per_turn) > 0:
		p = maxf(p, float(game._stagnation) / float(maxi(1, int(lc.get("stagnation_max", 12)))))
	if lc.has("doubt_max"):
		p = maxf(p, float(game._doubt) / float(maxi(1, int(lc.get("doubt_max", game._doubt_max)))))
	return clampf(p, 0.0, 1.0)


func _brain_init(game: Control) -> void:
	var wc: Dictionary = game._setup.get("win_conditions", {})
	var lc: Dictionary = game._setup.get("loss_conditions", {})
	_brain = {"wins": {}, "losses": {}, "unless": {}, "gates": {}, "stat_gates": {}, "choose": {},
		"need_hard": int(wc.get("require_hard_mood_connections_min", 0)) if String(game._arcana_id) in _MAJORS else 0,
		"setters": {},
		"need_conn": int(wc.get("require_visitors_connected_min",
			3 if (game._arcana_id == "fool" or game._arcana_id in _MAJORS) else 0))}
	for k in wc:
		var nc: Array = game._named_condition(String(k), wc[k])
		if not nc.is_empty():
			_brain.wins[String(nc[0])] = nc[1]
	for k in lc:
		if lc[k] is bool:
			_brain.losses[String(k)] = bool(lc[k])
			var nc2: Array = game._named_condition(String(k), lc[k])
			if not nc2.is_empty():
				_brain.losses[String(nc2[0])] = bool(nc2[1])
	for d in (game._setup.get("scenario_deadlines", []) as Array):
		if d is Dictionary and lc.has(String(d.get("key", ""))) and String(d.get("unless", "")) != "":
			_brain.unless[String(d.get("unless", ""))] = int(d.get("by_turn", 99))
	for cid: String in game._action_cards:
		var card: Dictionary = game._action_cards[cid]
		var effs: Variant = card.get("effects", [])
		var reqs: Variant = card.get("requires", [])
		if reqs is Array:
			for r in reqs:
				if not (r is Dictionary):
					continue
				var rk: String = String(r.get("kind", ""))
				match rk:
					"flag_set":
						_add_gate(String(r.get("key", "")), 1, effs)
					"any_flag_set":
						for kk in (r.get("keys", []) as Array):
							_add_gate(String(kk), 1, effs)
					"meta_at_least":
						_add_gate(String(r.get("key", "")), int(r.get("value", r.get("n", 1))), effs)
					"visitor_connected":
						_add_gate("connected:" + String(r.get("visitor", "")), 1, effs)
					_:
						if rk.begins_with("has_") and rk.ends_with("_at_least"):
							var st: String = rk.trim_prefix("has_").trim_suffix("_at_least")
							if not _brain.stat_gates.has(st):
								_brain.stat_gates[st] = []
							_brain.stat_gates[st].append({"n": int(r.get("n", 1)), "then": effs})
		_index_effects(effs)
	_index_choose(game._gravity_deck_def)
	_index_choose(game._visitors_def)
	_index_choose(game._items_def)
	_index_choose(game._setup)


func _add_gate(key: String, n: int, then: Variant) -> void:
	if key == "":
		return
	if not _brain.gates.has(key):
		_brain.gates[key] = []
	_brain.gates[key].append({"n": maxi(1, n), "then": then})


# Gates inside effects: if_flag_set / if_meta_at_least branches, and
# every choose option by its label (for answering the modal later).
func _index_effects(effs: Variant) -> void:
	if not (effs is Array):
		return
	for e in effs:
		if not (e is Dictionary):
			continue
		var k: String = String(e.get("kind", ""))
		if k in ["set_flag", "set_meta", "increment_meta"] and String(e.get("key", "")) != "":
			_brain.setters[String(e.get("key", ""))] = true
		elif k.begins_with("tick_") or k.begins_with("gain_"):
			_brain.setters["stat:" + k.trim_prefix("tick_").trim_prefix("gain_")] = true
		if k == "if_flag_set":
			_add_gate(String(e.get("key", "")), 1, e.get("then", []))
		elif k == "if_meta_at_least":
			_add_gate(String(e.get("key", "")), int(e.get("value", e.get("n", 0))), e.get("then", []))
		elif k == "choose":
			for o in (e.get("options", []) as Array):
				if o is Dictionary:
					_index_option(o)
					_index_effects(o.get("effects", []))
		for sub in ["then", "else", "effects"]:
			_index_effects(e.get(sub, null))


# label → every effects list that label stands for (two cards can share
# a label; the modal is then scored by the worse reading).
func _index_option(o: Dictionary) -> void:
	var lab: String = String(o.get("label", "")).strip_edges()
	if not _brain.choose.has(lab):
		_brain.choose[lab] = []
	var effs: Variant = o.get("effects", [])
	if effs is Array and not ((_brain.choose[lab] as Array).has(effs)):
		_brain.choose[lab].append(effs)


func _index_choose(v: Variant) -> void:
	if v is Dictionary:
		if String(v.get("kind", "")) == "choose":
			for o in (v.get("options", []) as Array):
				if o is Dictionary:
					_index_option(o)
		for kk in v:
			_index_choose(v[kk])
	elif v is Array:
		for x in v:
			_index_choose(x)


# ── state reads, through a per-evaluation overlay so a card that bumps a
# counter and then tests it reads its own bump ────────────────────────
func _new_ctx() -> Dictionary:
	return {"kv": {}, "conn": {}, "prog": {}, "stat": {}, "vpos": {}}


func _truthy(v: Variant) -> bool:
	if v is bool:
		return v
	if v is int or v is float:
		return float(v) != 0.0
	return v != null and String(v) != ""


func _sv_flag(game: Control, ctx: Dictionary, key: String) -> bool:
	if (ctx.kv as Dictionary).has(key):
		return _truthy(ctx.kv[key])
	return game._flag_or_meta_true(key)


func _sv_meta(game: Control, ctx: Dictionary, key: String) -> int:
	if (ctx.kv as Dictionary).has(key):
		var v: Variant = ctx.kv[key]
		if v is bool:
			return 1 if v else 0
		return int(v) if (v is int or v is float) else 0
	return game._meta_value(key)


func _vst(game: Control, vid: String) -> Dictionary:
	return game._visitors_state.get(vid, {})


func _is_conn(game: Control, ctx: Dictionary, vid: String) -> bool:
	return (ctx.conn as Dictionary).has(vid) or bool(_vst(game, vid).get("connected", false))


func _vis_prog(game: Control, ctx: Dictionary, vid: String) -> int:
	return int((ctx.prog as Dictionary).get(vid, _vst(game, vid).get("progress", 0)))


func _vpos(game: Control, ctx: Dictionary, vid: String) -> String:
	if ctx.has("vpos") and (ctx.vpos as Dictionary).has(vid):
		return String(ctx.vpos[vid])
	return String(_vst(game, vid).get("pos", ""))


func _live_at(game: Control, ctx: Dictionary, vid: String, pos: String) -> bool:
	var st: Dictionary = _vst(game, vid)
	return st.get("arrived", false) and not st.get("consumed", false) and not _is_conn(game, ctx, vid) \
		and _vpos(game, ctx, vid) == pos


func _stat_now(game: Control, ctx: Dictionary, stat: String) -> int:
	var base: int = 0
	match stat:
		"inertia": base = int(game._inertia)
		"stagnation": base = int(game._stagnation)
		"doubt": base = int(game._doubt)
		"sanity": base = int(game._sanity)
		_:
			var v: Variant = game.get("_" + stat)
			base = int(v) if (v is int or v is float) else 0
	return base + int((ctx.stat as Dictionary).get(stat, 0))


func _norm_kind(game: Control, kind: String) -> String:
	var tstat: String = String((game._setup.get("starting_state", {}) as Dictionary).get("tension_stat", ""))
	if kind == "lose_indecision" and tstat != "indecision":
		return "lose_inertia"
	if tstat != "" and tstat != "inertia":
		if kind == "lose_" + tstat:
			return "lose_inertia"
		if kind == "gain_" + tstat:
			return "gain_inertia"
	match kind:
		"drain_sanity": return "lose_sanity"
		"spend_time": return "lose_time"
		"if_at_pos": return "if_at"
		"auto_connect_visitor": return "mark_connection"
	return kind


# ── what the run still needs ─────────────────────────────────────────
func _conns_now(game: Control, ctx: Dictionary) -> int:
	return (game._connections_made as Array).size() + (ctx.conn as Dictionary).size()


func _conn_value(game: Control, ctx: Dictionary, vid: String) -> float:
	if vid == "" or not game._visitors_state.has(vid) or _is_conn(game, ctx, vid) \
			or bool(_vst(game, vid).get("consumed", false)):
		return 0.0
	var v: float = 110.0 if _conns_now(game, ctx) < int(_brain.need_conn) else 25.0
	if _is_hard_mood(game, vid) and _hard_conns(game, ctx) < int(_brain.need_hard):
		v += 90.0
	ctx.conn[vid] = true
	# A connection some other card or branch waits on.
	v += _gate_value(game, ctx, "connected:" + vid, 0, 1, 1)
	return v


# require_hard_mood_connections_min: the engine counts connections
# whose mood is one of its arcana's hard moods.
func _is_hard_mood(game: Control, vid: String) -> bool:
	var mood: String = String((game._visitors_def.get(vid, {}) as Dictionary).get("mood", ""))
	match String(game._arcana_id):
		"magician": return mood in ["gruff", "preoccupied", "left_alone"]
		"empress": return mood in ["preoccupied", "lonely", "left_alone"]
	return mood in ["intense", "lonely", "preoccupied"]


func _hard_conns(game: Control, ctx: Dictionary) -> int:
	var n: int = 0
	for vid in game._connections_made:
		if _is_hard_mood(game, String(vid)):
			n += 1
	for vid2: String in (ctx.conn as Dictionary):
		if _is_hard_mood(game, vid2):
			n += 1
	return n


# The pressure stats: worth more the closer they are to their max.
func _pressure(game: Control, stat: String) -> Array:   # [max, win_below]
	var lc: Dictionary = game._setup.get("loss_conditions", {})
	var wc: Dictionary = game._setup.get("win_conditions", {})
	match stat:
		"inertia":
			return [int(lc.get("inertia_max", 12)), int(wc.get("require_inertia_below", 7 if game._arcana_id == "fool" else 99))]
		"stagnation":
			return [int(lc.get("stagnation_max", 12)), int(wc.get("require_stagnation_below", 99))]
		"doubt":
			return [int(lc.get("doubt_max", game._doubt_max)), int(wc.get("require_doubt_below", 99))]
	return [12, 99]


func _pressure_value(game: Control, ctx: Dictionary, stat: String, delta: int) -> float:
	var cur: int = _stat_now(game, ctx, stat)
	var pm: Array = _pressure(game, stat)
	var mx: float = float(maxi(1, int(pm[0])))
	var below: int = int(pm[1])
	var v: float = 0.0
	if delta < 0:
		var pts: int = mini(-delta, cur)
		for i in pts:
			var p: int = cur - i          # the point being taken off
			v += 2.0 + 40.0 * pow(float(p) / mx, 2.0) + (35.0 if p >= below else 0.0)
		ctx.stat[stat] = int((ctx.stat as Dictionary).get(stat, 0)) - pts
	elif delta > 0:
		for i in delta:
			var p2: int = cur + i + 1
			v -= 2.0 + 40.0 * pow(float(p2) / mx, 2.0) + (35.0 if p2 >= below else 0.0)
		if cur + delta >= int(pm[0]):
			v += _LOSS_VALUE
		ctx.stat[stat] = int((ctx.stat as Dictionary).get(stat, 0)) + delta
	return v


# A flag or counter that another card or branch tests: worth part of
# what the gated effects are worth, as far as this step gets it there.
func _gate_value(game: Control, ctx: Dictionary, key: String, cur: int, nv: int, depth: int) -> float:
	if depth > 2 or not _brain.gates.has(key):
		return 0.0
	var v: float = 0.0
	for g: Dictionary in _brain.gates[key]:
		var n: int = int(g.n)
		if cur >= n or nv <= cur:
			continue
		var frac: float = float(mini(nv, n) - cur) / float(n)
		v += 0.8 * frac * maxf(0.0, _potential(game, g.then, depth + 1))
	return v


# What a branch could be worth, conditions aside (both arms, best
# option): the size of the prize a gate holds back.
func _potential(game: Control, effs: Variant, depth: int) -> float:
	if not (effs is Array) or depth > 3:
		return 0.0
	var h: int = (effs as Array).hash() + depth
	if _pot_memo.has(h):
		return float(_pot_memo[h])
	_pot_memo[h] = 0.0   # guard against cycles
	var ctx: Dictionary = _new_ctx()
	ctx["static"] = true
	var v: float = _eval(game, effs, String(game._player_pos), ctx, depth)
	_pot_memo[h] = v
	return v


func _eval(game: Control, effs: Variant, pos: String, ctx: Dictionary, depth: int) -> float:
	if not (effs is Array):
		return 0.0
	var stat: bool = bool(ctx.get("static", false))
	var tot: float = 0.0
	for e in effs:
		if not (e is Dictionary):
			continue
		var ed: Dictionary = e
		var k: String = _norm_kind(game, String(ed.get("kind", "")))
		if k == "choose":
			var best: float = 0.0
			var first: bool = true
			for o in (ed.get("options", []) as Array):
				if not (o is Dictionary):
					continue
				# A loss inside an option counts where it would fire now (an
				# option the engine draws red can be the right call later:
				# CALL SHARP once the edge is true).
				var oe: Array = (o as Dictionary).get("effects", [])
				var c2: Dictionary = ctx.duplicate(true)
				var ov: float = _eval(game, oe, pos, c2, depth)
				if first or ov > best:
					best = ov
					first = false
			tot += best
			continue
		if ed.has("then") or ed.has("else"):
			var cond: int = -1 if stat else _cond(game, ed, k, pos, ctx)
			if cond == 1:
				tot += _eval(game, ed.get("then", []), pos, ctx, depth)
			elif cond == 0:
				tot += _eval(game, ed.get("else", []), pos, ctx, depth)
			else:
				var ca: Dictionary = ctx.duplicate(true)
				var cb: Dictionary = ctx.duplicate(true)
				tot += maxf(_eval(game, ed.get("then", []), pos, ca, depth), _eval(game, ed.get("else", []), pos, cb, depth))
			continue
		tot += _leaf(game, ed, k, pos, ctx, depth)
	return tot


# 1 = then, 0 = else, -1 = can't tell (take the better arm).
func _cond(game: Control, e: Dictionary, k: String, pos: String, ctx: Dictionary) -> int:
	match k:
		"if_at":
			return 1 if pos == String(e.get("pos", "")) else 0
		"if_flag_set":
			return 1 if _sv_flag(game, ctx, String(e.get("key", ""))) else 0
		"if_meta_at_least":
			return 1 if _sv_meta(game, ctx, String(e.get("key", ""))) >= int(e.get("value", e.get("n", 0))) else 0
		"if_visitor_present":
			return 1 if bool(_vst(game, String(e.get("visitor", ""))).get("arrived", false)) else 0
		"if_visitor_unconnected", "if_visitor_not_connected":
			return 0 if _is_conn(game, ctx, String(e.get("visitor", ""))) else 1
		"if_visitor_at_pos":
			var vp: String = String(e.get("pos", pos))
			for vid: String in game._visitors_state:
				if not bool(e.get("visitor_any", false)) and vid != String(e.get("visitor", "")):
					continue
				var st: Dictionary = game._visitors_state[vid]
				if st.get("arrived", false) and _vpos(game, ctx, vid) == vp:
					return 1
			return 0
		"if_visitor_adjacent":
			var st2: Dictionary = _vst(game, String(e.get("visitor", "")))
			return 1 if (st2.get("arrived", false) and _vpos(game, ctx, String(e.get("visitor", ""))) == pos
				and pos == String(e.get("and_player_at", pos))) else 0
		"if_played_this_turn":
			return 1 if String(e.get("card", "")) in game._played_this_turn else 0
		"if_contents_is":
			return 1 if game._inventory.has(String(e.get("contents", ""))) else 0
		"if_both_tones_rung":
			return 1 if int(game._bell_tones_rung) >= 2 else 0
		"if_at_pos_and_visitor_arrived_this_turn":
			var st3: Dictionary = _vst(game, String(e.get("visitor", "")))
			return 1 if (pos == String(e.get("pos", "")) and int(st3.get("scheduled_turn", 99)) == int(game._turn)) else 0
	return -1


func _set_value(game: Control, ctx: Dictionary, key: String, value: Variant, depth: int) -> float:
	if key == "":
		return 0.0
	if not (value is bool) and (value is int or value is float):
		var cur_n: int = _sv_meta(game, ctx, key)
		return _counter_value(game, ctx, key, cur_n, int(value), depth)
	var cur: bool = _sv_flag(game, ctx, key)
	var want: bool = _truthy(value)
	var v: float = 0.0
	if (_brain.losses as Dictionary).has(key) and bool(_brain.losses[key]) == want and cur != want:
		v += _LOSS_VALUE
	if (_brain.wins as Dictionary).has(key) and _brain.wins[key] is bool:
		var w: bool = bool(_brain.wins[key])
		if cur != w and want == w:
			v += 160.0
		elif cur == w and want != w:
			v -= 5000.0
	if want and not cur:
		if (_brain.unless as Dictionary).has(key):
			v += 120.0 + (80.0 if int(game._turn) >= int(_brain.unless[key]) - 1 else 0.0)
		v += _gate_value(game, ctx, key, 0, 1, depth)
	ctx.kv[key] = value
	return v


func _counter_value(game: Control, ctx: Dictionary, key: String, cur: int, nv: int, depth: int) -> float:
	var v: float = 0.0
	if (_brain.wins as Dictionary).has(key):
		var w: Variant = _brain.wins[key]
		if w is bool:
			if bool(w) and cur == 0 and nv != 0:
				v += 160.0
		else:
			var n: int = maxi(1, int(w))
			if cur < n and nv > cur:
				v += 160.0 * float(mini(nv, n) - cur) / float(n) + (60.0 if nv >= n else 0.0)
	if (_brain.losses as Dictionary).has(key) and bool(_brain.losses[key]) and cur == 0 and nv != 0:
		v += _LOSS_VALUE
	if (_brain.unless as Dictionary).has(key) and cur == 0 and nv != 0:
		v += 120.0 + (80.0 if int(game._turn) >= int(_brain.unless[key]) - 1 else 0.0)
	v += _gate_value(game, ctx, key, cur, nv, depth)
	ctx.kv[key] = nv
	return v


func _goal_stat_value(game: Control, ctx: Dictionary, stat: String, amt: int, depth: int) -> float:
	var wc: Dictionary = game._setup.get("win_conditions", {})
	var cur: int = _stat_now(game, ctx, stat)
	var v: float = 0.0
	var need: int = int(wc.get("require_%s_at_least" % stat, 0))
	if need > cur:
		v += 60.0 * float(mini(amt, need - cur)) + (40.0 if cur + amt >= need else 0.0)
	for g: Dictionary in (_brain.stat_gates.get(stat, []) as Array):
		if cur < int(g.n) and depth <= 2:
			v += 0.7 * float(mini(amt, int(g.n) - cur)) / float(int(g.n)) * maxf(0.0, _potential(game, g.then, depth + 1))
	if v == 0.0:
		v = 1.0 * amt
	ctx.stat[stat] = int((ctx.stat as Dictionary).get(stat, 0)) + amt
	return v


func _leaf(game: Control, e: Dictionary, k: String, pos: String, ctx: Dictionary, depth: int) -> float:
	var amt: int = int(e.get("amount", e.get("by", 1)))
	match k:
		"trigger_win":
			return 1000.0
		"mark_connection":
			return _conn_value(game, ctx, String(e.get("visitor", "")))
		"force_connect_visitor_at_my_pos":
			for vid: String in game._visitors_state:
				if _live_at(game, ctx, vid, pos):
					return _conn_value(game, ctx, vid)
			return 0.0
		"connect_visitor_at_my_pos":
			for vid2: String in game._visitors_state:
				var cv: Variant = (game._visitors_def.get(vid2, {}) as Dictionary).get("connect_via", null)
				if _live_at(game, ctx, vid2, pos) and not (cv is Dictionary and not (cv as Dictionary).is_empty()) \
						and _vis_prog(game, ctx, vid2) >= 3:
					return _conn_value(game, ctx, vid2)
			return 0.0
		"advance_visitor_step":
			return _step_value(game, e, pos, ctx)
		"set_flag", "set_meta":
			return _set_value(game, ctx, String(e.get("key", "")), e.get("value", true), depth)
		"increment_meta":
			var key: String = String(e.get("key", ""))
			if key == "":
				return 0.0
			var cur: int = _sv_meta(game, ctx, key)
			return _counter_value(game, ctx, key, cur, cur + int(e.get("by", e.get("amount", 1))), depth)
		"lose_inertia": return _pressure_value(game, ctx, "inertia", -int(e.get("amount", 0)))
		"gain_inertia": return _pressure_value(game, ctx, "inertia", int(e.get("amount", 0)))
		"lose_stagnation": return _pressure_value(game, ctx, "stagnation", -amt)
		"gain_stagnation": return _pressure_value(game, ctx, "stagnation", amt)
		"lose_doubt": return _pressure_value(game, ctx, "doubt", -amt)
		"gain_doubt": return _pressure_value(game, ctx, "doubt", amt)
		"gain_time": return 3.0 * int(e.get("amount", 0))
		"lose_time": return -3.0 * int(e.get("amount", 0))
		"lose_sanity":
			var san: int = _stat_now(game, ctx, "sanity")
			ctx.stat["sanity"] = int((ctx.stat as Dictionary).get("sanity", 0)) - amt
			return _LOSS_VALUE if san - amt <= 0 else -3.0 * amt * (4.0 if san - amt <= 2 else 1.0)
		"recover_sanity":
			var san2: int = _stat_now(game, ctx, "sanity")
			var gain: int = mini(amt, int(game._sanity_max) - san2)
			return float(maxi(0, gain)) * (8.0 if san2 <= 2 else 1.5)
		"tick_miles", "tick_bloom", "tick_ledger", "tick_signal", "gain_harvest", "gain_authority", "gain_doctrine", "gain_verb", "gain_fuel", "gain_inspiration", "gain_insight":
			var st: String = k.trim_prefix("tick_").trim_prefix("gain_")
			return _goal_stat_value(game, ctx, st, amt, depth)
		"tick_sync_if_partner_here":
			if _vpos(game, ctx, String(game._lovers_partner_id)) != pos:
				return 0.0
			return _goal_stat_value(game, ctx, "sync", amt, depth)
		"spend_inspiration", "spend_insight", "spend_bloom", "spend_harvest", "spend_authority", "spend_doctrine", "spend_verb", "spend_fuel", "lose_inspiration":
			return -2.0 * amt
		"advance_piece_at_my_pos":
			var wc: Dictionary = game._setup.get("win_conditions", {})
			var thr: int = int(game._piece_threshold)
			var prog: int = int((game._piece_progress as Dictionary).get(pos, 0))
			if prog >= thr:
				return -30.0   # a finished piece: the beat is wasted
			if int(game._pieces_completed) >= int(wc.get("require_pieces_completed_min", 0)):
				return 1.0
			return 150.0 * float(mini(amt, thr - prog)) / float(thr) + (60.0 if prog + amt >= thr else 0.0)
		"tick_master_reel":
			return -40.0 if (game._setup.get("win_conditions", {}) as Dictionary).has("require_master_reel_below") else 0.0
		"untick_master_reel":
			return 30.0 if int(game._master_reel) > 0 else 0.0
		"advance_steamboat":
			var swc: Dictionary = game._setup.get("win_conditions", {})
			return -40.0 * amt if bool(swc.get("require_steamboat_unfinished", false)) else 5.0
		"take_item_at_pos":
			return _take_value(game, pos)
		"move_to_threshold":
			return 200.0 if _all_but_door(game) else 0.0
		"end_action_phase":
			return 0.0 if bool(e.get("only_if_connected", false)) else -8.0
		"claim_closest_unconnected_visitor":
			return -40.0
		"summon_demon", "summon_random_demon":
			return -15.0
		"disperse_visitors_here":
			return -4.0
		"advance_visitor_arrival", "advance_next_visitor_arrival":
			return 6.0 if _conns_now(game, ctx) < int(_brain.need_conn) else 0.0
		"cancel_next_gravity":
			return 6.0
		"move_visitor":
			return _move_visitor_value(game, e, pos, ctx, depth)
		"assemble_bindle":
			return 300.0 if bool((game._setup.get("win_conditions", {}) as Dictionary).get("require_bindle_assembled", true)) else 0.0
		"light_the_candles":   # BLOW OUT THE CANDLES: cake_lit, at the workbench
			if pos != "magician" or bool(game._flags.get("cake_lit", false)):
				return 0.0
			return 160.0 + _pressure_value(game, ctx, "stagnation", -2) + _pressure_value(game, ctx, "doubt", -1) \
				+ _goal_stat_value(game, ctx, "inspiration", 3, depth)
		"place_pending_order_for_visitor":
			for vid3: String in game._visitors_state:
				if _live_at(game, ctx, vid3, pos) and String((game._visitors_def.get(vid3, {}) as Dictionary).get("order_item", "")) != "":
					return 25.0
			return 0.0
		"consume_order_for_visitor_at_my_pos":
			for vid4: String in game._visitors_state:
				var ord4: String = String((game._visitors_def.get(vid4, {}) as Dictionary).get("order_item", ""))
				if _live_at(game, ctx, vid4, pos) and ord4 != "" and game._inventory.has(ord4):
					return 60.0 + (90.0 if _orders_needed(game) > 0 else 0.0)
			return 0.0
		"ready_oldest_order":
			for iid in (game._pile_state.get("order_window", []) as Array):
				if game._order_pending.get(iid, false):
					return 15.0 + (25.0 if _orders_needed(game) > 0 else 0.0)
			return 0.0
	return 0.0


# GREET / LISTEN / DELIVER (named steps) or {"target", "amount"} beats.
func _step_value(game: Control, e: Dictionary, pos: String, ctx: Dictionary) -> float:
	var step: String = String(e.get("step", ""))
	if step == "" and e.has("target"):
		var tgt: String = String(e.get("target", ""))
		if not game._visitors_state.has(tgt):
			tgt = ""
			for vid: String in game._visitors_state:
				if _live_at(game, ctx, vid, pos):
					tgt = vid
					break
		if tgt == "":
			return 0.0
		var st: Dictionary = _vst(game, tgt)
		if not st.get("arrived", false) or st.get("consumed", false) or _is_conn(game, ctx, tgt):
			return 0.0
		var p: int = _vis_prog(game, ctx, tgt)
		var np: int = mini(4, p + int(e.get("amount", 1)))
		ctx.prog[tgt] = np
		var v: float = 22.0 * float(np - p)
		if np >= 4:
			v += _conn_value(game, ctx, tgt)
		return v
	# Named steps land on the visitor here whose next step this is.
	for vid2: String in game._visitors_state:
		if not _live_at(game, ctx, vid2, pos):
			continue
		var idx: int = game._step_index_for(vid2, step) if game.has_method("_step_index_for") else game._step_index(step)
		var p2: int = _vis_prog(game, ctx, vid2)
		if idx > 0 and idx == p2 + 1:
			ctx.prog[vid2] = idx
			var v2: float = 28.0 + (8.0 if idx >= 3 else 0.0)
			if idx >= 4 and game.has_method("_connects_through_steps") and game._connects_through_steps(vid2):
				v2 += _conn_value(game, ctx, vid2)
			return v2
	return 0.0


func _orders_needed(game: Control) -> int:
	return int((game._setup.get("win_conditions", {}) as Dictionary).get("require_orders_delivered_min", 0)) \
		- int(game._flags.get("orders_delivered", 0))


func _take_value(game: Control, pos: String) -> float:
	var pid: String = game._pile_at_pos(pos)
	if pid == "":
		return 0.0
	var pile: Array = game._pile_state.get(pid, [])
	if pile.is_empty():
		return 0.0
	if pid == "order_window":
		for iid in pile:
			if not game._order_pending.get(iid, false):
				return 55.0 + (45.0 if _orders_needed(game) > 0 else 0.0)
		return 0.0
	if pid in _bindle_piles(game):
		return 80.0
	for vid: String in game._visitors_def:
		var cv: Variant = (game._visitors_def[vid] as Dictionary).get("connect_via", null)
		if cv is Dictionary and String((cv as Dictionary).get("kind", "")) == "composite" and not bool(_vst(game, vid).get("connected", false)):
			for sub in ((cv as Dictionary).get("all_of", []) as Array):
				if sub is Dictionary and String(sub.get("kind", "")) == "took_item" and String(sub.get("item", "")) in pile \
						and not game._inventory.has(String(sub.get("item", ""))):
					return 60.0
	return 3.0


# ── cards ────────────────────────────────────────────────────────────
func _is_exit(game: Control, cid: String) -> bool:
	return cid == "leap" or cid == "step_through" or game._effects_find(
		(game._action_cards.get(cid, {}) as Dictionary).get("effects", []),
		func(e: Dictionary) -> bool: return String(e.get("kind", "")) == "trigger_win")


# Everything on the win list is done except standing at a door.
func _all_but_door(game: Control) -> bool:
	if game._arcana_id != "fool" and not (game._arcana_id in _MAJORS):
		return game._wave2_ready_but_door()
	if _hard_conns(game, _new_ctx()) < int(_brain.get("need_hard", 0)):
		return false
	for it: Dictionary in game._goal_items():
		var lab: String = String(it.get("label", ""))
		if lab.begins_with("at a door") or lab.begins_with("or hold out") or lab.begins_with("Faith with you"):
			continue
		if not bool(it.get("done", false)):
			return false
	return true


func _req_at(game: Control, req: Dictionary, pos: String, ctx: Dictionary = {}) -> bool:
	var moved: bool = ctx.has("vpos") and not (ctx.vpos as Dictionary).is_empty()
	if pos == String(game._player_pos) and not moved and String(req.get("kind", "")) != "win_conditions_met":
		return game._check_requirement(req)
	var c: Dictionary = ctx if ctx.has("conn") else _new_ctx()
	match String(req.get("kind", "")):
		"at_pos":
			return pos == String(req.get("pos", ""))
		"at_any_pos":
			return pos in (req.get("any_of", req.get("positions", [])) as Array)
		"at_or_adjacent_to_pos":
			var aap: String = String(req.get("pos", ""))
			return pos == aap or aap in ((game._location.get("adjacency", {}) as Dictionary).get(pos, []) as Array)
		"visitor_at_pos":
			var vid0: String = String(req.get("visitor", ""))
			return _vst(game, vid0).get("arrived", false) and _vpos(game, c, vid0) == String(req.get("pos", pos))
		"item_at_pos":
			var pid: String = game._pile_at_pos(pos)
			return pid != "" and not (game._pile_state.get(pid, []) as Array).is_empty()
		"at_threshold":
			return game._is_threshold(pos)
		"win_conditions_met":
			return _all_but_door(game) and game._is_threshold(pos) and _partner_ok(game, pos, c)
		"visitor_at_my_pos":
			for vid: String in game._visitors_state:
				if _live_at(game, c, vid, pos):
					return true
			return false
		"visitor_at_my_pos_progress_at_least":
			for vid2: String in game._visitors_state:
				if _live_at(game, c, vid2, pos) and int(_vst(game, vid2).get("progress", 0)) >= int(req.get("n", 1)):
					return true
			return false
		"inventory_has_order_for_visitor_at_my_pos":
			for vid3: String in game._visitors_state:
				var ord: String = String((game._visitors_def.get(vid3, {}) as Dictionary).get("order_item", ""))
				if _live_at(game, c, vid3, pos) and ord != "" and game._inventory.has(ord):
					return true
			return false
		"partner_at_my_pos":
			return String(game._lovers_partner_id) != "" and _vpos(game, c, String(game._lovers_partner_id)) == pos
	return game._check_requirement(req)


# An unmet requirement the run's own play can still meet: a flag or
# counter some card sets, a stat some card raises, a visitor who can
# walk in or be called over. A space requirement isn't one (that's
# what walking is for), and neither is a flag_not_set.
func _req_soft(game: Control, req: Dictionary) -> bool:
	var rk: String = String(req.get("kind", ""))
	match rk:
		"flag_set", "meta_at_least":
			return (_brain.setters as Dictionary).has(String(req.get("key", "")))
		"any_flag_set":
			for kk in (req.get("keys", []) as Array):
				if (_brain.setters as Dictionary).has(String(kk)):
					return true
			return false
		"partner_at_my_pos", "visitor_at_pos", "visitor_at_my_pos", "visitor_at_my_pos_progress_at_least", "visitor_connected":
			return true
	if rk.begins_with("has_") and rk.ends_with("_at_least"):
		return (_brain.setters as Dictionary).has("stat:" + rk.trim_prefix("has_").trim_suffix("_at_least"))
	return false


func _partner_ok(game: Control, pos: String, ctx: Dictionary = {}) -> bool:
	var wc: Dictionary = game._setup.get("win_conditions", {})
	if not bool(wc.get("require_partner_at_my_pos_at_leap", false)):
		return true
	var c: Dictionary = ctx if ctx.has("vpos") else _new_ctx()
	return String(game._lovers_partner_id) != "" and _vpos(game, c, String(game._lovers_partner_id)) == pos


# A card in hand that calls the partner to you (SAY HIS NAME).
func _can_call_partner(game: Control) -> bool:
	var pid: String = String(game._lovers_partner_id)
	if pid == "":
		return false
	for cid: String in _uniq_hand(game):
		if game._effects_find((game._action_cards[cid] as Dictionary).get("effects", []), func(e: Dictionary) -> bool:
				return String(e.get("kind", "")) == "move_visitor" and String(e.get("visitor", "")) == pid and String(e.get("to", "")) == "player_pos"):
			return true
	return false


# -1: can't be played on `pos` this run as things stand; otherwise the
# number of requirements still unmet that the run's play can meet
# (0 = playable there now, Time aside). relaxed=false counts any unmet
# requirement as a block.
func _card_reqs(game: Control, cid: String, pos: String, relaxed: bool, ctx: Dictionary = {}) -> int:
	var card: Dictionary = game._action_cards.get(cid, {})
	if card.is_empty():
		return -1
	if cid == "leap":
		return 0 if (_all_but_door(game) and game._is_threshold(pos) and _partner_ok(game, pos, ctx)) else -1
	if cid == "bundle":
		return 0 if (game._inventory.has("stick") and game._inventory.has("cloth") and game._has_contents() and not game._bindle_assembled) else -1
	var soft: int = 0
	var reqs: Variant = card.get("requires", [])
	if reqs is Array:
		for r in reqs:
			if not (r is Dictionary) or _req_at(game, r, pos, ctx):
				continue
			if relaxed and _req_soft(game, r):
				soft += 1
			else:
				return -1
	return soft


func _card_ok_at(game: Control, cid: String, pos: String) -> bool:
	return _card_reqs(game, cid, pos, false) == 0


# A card that calls a visitor over (SAY HIS NAME) is worth part of
# what it lets the hand play on this space.
func _move_visitor_value(game: Control, e: Dictionary, pos: String, ctx: Dictionary, depth: int) -> float:
	var vid: String = String(e.get("visitor", ""))
	if String(e.get("to", "")) != "player_pos" or vid == "" or depth > 1 or _vpos(game, ctx, vid) == pos:
		if String(e.get("to", "")) != "player_pos":
			ctx.vpos[vid] = String(e.get("to", ""))
		return 0.0
	var before: Dictionary = {}
	for cid: String in _uniq_hand(game):
		before[cid] = _card_reqs(game, cid, pos, false, ctx)
	ctx.vpos[vid] = pos
	var v: float = 0.0
	for cid2: String in before:
		if int(before[cid2]) == 0 or _is_exit(game, cid2) and not _all_but_door(game):
			continue
		if _card_reqs(game, cid2, pos, false, ctx) == 0:
			var c2: Dictionary = ctx.duplicate(true)
			v = maxf(v, 0.7 * _eval(game, (game._action_cards[cid2] as Dictionary).get("effects", []), pos, c2, depth + 1))
	return v


func _card_value(game: Control, cid: String, pos: String) -> float:
	var card: Dictionary = game._action_cards.get(cid, {})
	if card.is_empty():
		return -INF
	var ctx: Dictionary = _new_ctx()
	var v: float = _eval(game, card.get("effects", []), pos, ctx, 0)
	if _is_exit(game, cid):
		v = maxf(v, 1000.0)
	# Visitors who connect when this card is played on a space.
	for vid: String in game._visitors_def:
		var cvv: Variant = (game._visitors_def[vid] as Dictionary).get("connect_via", null)
		if not (cvv is Dictionary):
			continue
		var cv: Dictionary = cvv
		var ck: String = String(cv.get("kind", ""))
		if (ck == "card_at_pos" or ck == "card_at_pos_on_arrival_turn") and String(cv.get("card", "")) == cid:
			var st: Dictionary = _vst(game, vid)
			var wp: String = String(cv.get("player_pos", ""))
			if st.get("arrived", false) and not _is_conn(game, ctx, vid) and (wp == "" or wp == pos) \
					and (ck == "card_at_pos" or int(st.get("arrived_turn", -1)) == int(game._turn)):
				v += _conn_value(game, ctx, vid)
		elif ck == "card_played_n_times" and String(cv.get("card", "")) == cid and not _is_conn(game, ctx, vid):
			v += _conn_value(game, ctx, vid) / maxf(1.0, float(cv.get("times", 1)))
	# The framework's dice cards: only a few are worth playing for their own sake.
	match cid:
		"short_rest", "long_rest":
			v += 2.0 if int(game._sanity) < int(game._sanity_max) - 1 else 0.0
		"search":
			v += _take_value(game, pos) * 0.5
		"call_faith":
			if not bool(_vst(game, "faith").get("connected", false)):
				v += 60.0
	return v - 3.0 * float(int(card.get("time_cost", 1)))


func _best_value_anywhere(game: Control, cid: String) -> float:
	var best: float = -INF
	var dist: Dictionary = _bfs_dist(game, String(game._player_pos))
	for s: Dictionary in (game._location.get("spaces", []) as Array):
		var p: String = String(s.get("id", ""))
		if not dist.has(p):
			continue
		var soft: int = _card_reqs(game, cid, p, true)
		if soft < 0:
			continue
		best = maxf(best, _card_value(game, cid, p) * pow(0.85, float(int(dist[p]))) * pow(0.45, float(soft)))
	return best


func _bfs_dist(game: Control, start: String) -> Dictionary:
	var adj: Dictionary = game._location.get("adjacency", {})
	var dist: Dictionary = {start: 0}
	var q: Array = [start]
	while not q.is_empty():
		var cur: String = q.pop_front()
		for n: String in adj.get(cur, []):
			if dist.has(n):
				continue
			if n == "precipice_door" and not game._flags.get("precipice_revealed", false):
				continue
			dist[n] = int(dist[cur]) + 1
			q.append(n)
	return dist


func _uniq_hand(game: Control) -> Array:
	var out: Array = []
	for cid: String in game._hand_cards:
		if not (cid in out) and game._action_cards.has(cid):
			out.append(cid)
	return out


# Where in the room a card in hand is worth playing, scored by worth
# and distance; plus the doors once only a door is left, and the spaces
# a composite visitor wants stood on.
func _best_target(game: Control, blocked: Dictionary = {}) -> Dictionary:
	var here: String = String(game._player_pos)
	var dist: Dictionary = _bfs_dist(game, here)
	var best: Dictionary = {}
	var best_s: float = 0.0
	var time: int = int(game._time)
	var cands: Array = []
	for cid: String in _uniq_hand(game):
		var cost: int = int((game._action_cards[cid] as Dictionary).get("time_cost", 1))
		for p: String in dist:
			if p == here:
				continue
			# Walk only to where the card will play once there (the
			# partner can be called over; nothing else is waited for, or
			# the bot chases cards it can't play from space to space).
			var soft: int = _card_reqs(game, cid, p, false)
			if soft < 0 and _can_call_partner(game):
				var cc: Dictionary = _new_ctx()
				cc.vpos[String(game._lovers_partner_id)] = p
				soft = 1 if _card_reqs(game, cid, p, false, cc) == 0 else -1
			if soft < 0:
				continue
			var v: float = _card_value(game, cid, p) * pow(0.7, float(soft))
			if v > 8.0:
				cands.append({"pos": p, "val": v, "cost": cost, "cid": cid})
	if _all_but_door(game):
		for p2: String in dist:
			if p2 != here and game._is_threshold(p2) and (_partner_ok(game, p2) or _can_call_partner(game)):
				cands.append({"pos": p2, "val": 900.0, "cost": 2, "cid": "(door)"})
	for vid: String in game._visitors_def:
		var cvv: Variant = (game._visitors_def[vid] as Dictionary).get("connect_via", null)
		if not (cvv is Dictionary) or String((cvv as Dictionary).get("kind", "")) != "composite" \
				or bool(_vst(game, vid).get("connected", false)):
			continue
		for sub in ((cvv as Dictionary).get("all_of", []) as Array):
			if not (sub is Dictionary):
				continue
			var sp: String = String(sub.get("pos", ""))
			if String(sub.get("kind", "")) == "stood_on" and sp != here and not game._places_visited.has(sp) and dist.has(sp):
				cands.append({"pos": sp, "val": 50.0, "cost": 0, "cid": "(stand)"})
	# A to-go order in hand goes to its own space (the lot).
	for iid in game._inventory:
		var dpos: String = String((game._items_def.get(String(iid), {}) as Dictionary).get("deliver_to_pos", ""))
		if dpos != "" and dpos != here and dist.has(dpos):
			cands.append({"pos": dpos, "val": 40.0 + (110.0 if _orders_needed(game) > 0 else 0.0), "cost": 0, "cid": "(to-go)"})
	if game._arcana_id == "fool":
		for sid: String in _goal_spaces(game):
			if sid != here and dist.has(sid):
				cands.append({"pos": sid, "val": 30.0, "cost": 1, "cid": "(goal)"})
	for c: Dictionary in cands:
		if blocked.has(String(c.pos)):
			continue
		var d: int = int(dist[c.pos])
		var s: float = float(c.val) * pow(0.85, float(d))
		if time < d + int(c.cost):
			s *= 0.6
		if String(c.pos) == _bot_target:
			s *= 1.25   # keep heading where it was heading: no back-and-forth across turns
		if s > best_s:
			best_s = s
			best = c.duplicate()
			best["score"] = s
			best["dist"] = d
	return best


# PLANNING: buy the tableau cards worth their Time. Time spent here
# comes out of next turn's ACTION, so keep some to walk with.
func _plan(game: Control) -> void:
	if _brain.is_empty():
		_brain_init(game)
	# Keep about half of next turn's Time for walking and playing.
	var reserve: int = maxi(1, int((game._setup.get("starting_state", {}) as Dictionary).get("time_per_turn", 6)) / 2)
	for _i in 3:
		_pot_memo.clear()
		var best: String = ""
		var best_v: float = 0.0
		for cid: String in game._tableau_stock:
			if int(game._tableau_stock[cid]) <= 0 or not game._action_cards.has(cid):
				continue
			var card: Dictionary = game._action_cards[cid]
			var price: int = game._buy_price(card)
			if price > int(game._time):
				continue
			if cid in game._hand_cards:
				continue   # one copy does the job; a second just eats Time
			var v: float = _best_value_anywhere(game, cid)
			var left: int = int(game._time) - price
			if left < reserve and v < 150.0:
				continue
			if v > best_v:
				best_v = v
				best = cid
		if best == "" or best_v < 20.0:
			return
		game._on_buy_card(best)


func _act(game: Control) -> void:
	if _brain.is_empty():
		_brain_init(game)
	var blocked: Dictionary = {}
	var reached: String = ""   # the target the last step arrived at
	for _i in 40:
		if game._game_over or int(game._phase) != 0:
			return
		_clear_overlays(game)
		if game._game_over or int(game._phase) != 0:
			return
		_pot_memo.clear()
		var here: String = String(game._player_pos)
		var pick: String = ""
		var pick_v: float = -INF
		for cid: String in _uniq_hand(game):
			var card: Dictionary = game._action_cards[cid]
			if not game._can_play_card(card):
				continue
			var v: float = _card_value(game, cid, here)
			if _is_exit(game, cid):
				v = 5000.0
			if v > pick_v:
				pick_v = v
				pick = cid
		if pick != "" and pick_v >= 5000.0:
			_play(game, pick)
			return
		var tgt: Dictionary = _best_target(game, blocked)
		# At the door with everything done but short of Time for the
		# exit: wait here, leave next turn.
		if game._is_threshold(here) and _all_but_door(game) and _partner_ok(game, here):
			if pick == "" or pick_v < 20.0:
				return
		var walk: bool = false
		if not tgt.is_empty() and int(game._time) >= 1:
			walk = pick == "" or pick_v < 10.0 or float(tgt.score) > pick_v * 1.1
		if walk:
			if reached == here:
				blocked[here] = true   # got there, found nothing to play: don't come back this turn
				if blocked.has(String(tgt.pos)):
					continue
			_bot_target = String(tgt.pos)
			var step: String = _bfs_step(game, [String(tgt.pos)])
			var before: String = here
			if step != "":
				game._on_space_clicked(step)
			if String(game._player_pos) == before:
				blocked[String(tgt.pos)] = true
			reached = String(game._player_pos) if String(game._player_pos) == String(tgt.pos) else ""
			continue
		if pick == "" or pick_v <= 1.0:
			return
		var t_before: int = int(game._time)
		var hand_before: int = (game._hand_cards as Array).size()
		_play(game, pick)
		if int(game._time) == t_before and (game._hand_cards as Array).size() == hand_before and not game._game_over:
			return   # nothing moved — don't spin


func _play(game: Control, cid: String) -> void:
	game._on_play_card(cid)
	_clear_overlays(game)
