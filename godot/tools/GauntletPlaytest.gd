extends Node
const _FPC = preload("res://scripts/FirstPersonController.gd")
## GAUNTLET PLAY-TEST BOT (2026-12-20): plays every TAROT GAUNTLET
## scenario end to end, the way a player would, and reports what happened.
##
##   godot --headless --path godot res://tools/GauntletPlaytest.tscn -- \
##       [--runs 6] [--only fool/the_leap] [--seed 1] [--json out.json]
##
## Each run instantiates the real TarotGauntletGame, dismisses the title
## card, and plays every turn through the engine's own entry points
## (_on_play_card, _on_space_clicked, _on_advance), answering the modals
## and pickers the game raises. The bot is goal-seeking but loose: it
## walks toward the nearest unconnected visitor or pile, plays the
## connect verbs when it's standing with someone, takes items, BUNDLEs and
## LEAPs when the game lets it, and otherwise plays a random legal card.
## It is a smoke test of the RULES, not a strong player: a 0% win rate
## under the bot with a 100% "shift_over" loss is a signal to look.
##
## Prints one line per scenario (wins / losses by reason / avg turns /
## "unhandled effect" lines / scripts errors seen in the log) and a
## summary. Exit 1 if any run hung (no game end within max_turns + 4).

const GAME := preload("res://scenes/games/TarotGauntletGame.tscn")
const DATA := "res://resources/games/"
const CONNECT_VERBS := ["greet", "listen", "deliver", "sit_with"]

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
			"wins": 0, "losses": {}, "turns": 0, "unhandled": {}, "hung": 0}
		for r in runs:
			var res: Dictionary = await _play_one(sc, base_seed * 1000 + r)
			row.runs.append(res)
			if res.outcome == "win":
				row.wins += 1
			elif res.outcome == "hung":
				row.hung += 1
				_hung += 1
			else:
				row.losses[res.reason] = int(row.losses.get(res.reason, 0)) + 1
			row.turns += int(res.turns)
			for u: String in res.unhandled:
				row.unhandled[u] = int(row.unhandled.get(u, 0)) + 1
		_rows.append(row)
		var loss_s: PackedStringArray = []
		for k in row.losses:
			loss_s.append("%s×%d" % [k, row.losses[k]])
		print("%-52s %-6s win %d/%d  avg %.1f turns  losses[%s]%s%s" % [
			sc.key, sc.difficulty, row.wins, runs, float(row.turns) / max(1, runs),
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
	if _args.has("shots"):
		await _shot(game, "00_title")
	var cap: int = int(sc.max_turns) + 4
	var steps: int = 0
	while not game._game_over and int(game._turn) <= cap and steps < 4000:
		steps += 1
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
		"turns": int(game._turn), "connections": (game._connections_made as Array).size(),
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
				if not live.is_empty():
					(live[randi() % live.size()] as Button).pressed.emit()
				else:
					child.queue_free()
				did = true
		if not did:
			return


func _collect_buttons(n: Node, out: Array) -> void:
	for c in n.get_children():
		if c is Button:
			out.append(c)
		_collect_buttons(c, out)


# Destination pickers list spaces by distance. Prefer one that holds an
# unconnected visitor, then a threshold once the run could win, else random.
func _pick_popup_index(game: Control, pm: PopupMenu) -> int:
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
	if String(game._arcana_id) != "fool" or game._bindle_assembled:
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


func _visitor_here(game: Control) -> bool:
	for vid in game._visitors_state:
		var st: Dictionary = game._visitors_state[vid]
		if st.get("arrived", false) and not st.get("connected", false) and String(st.get("pos", "")) == game._player_pos:
			return true
	return false


func _here_progress(game: Control) -> int:
	var best: int = -1
	for vid in game._visitors_state:
		var st: Dictionary = game._visitors_state[vid]
		if st.get("arrived", false) and not st.get("connected", false) and String(st.get("pos", "")) == game._player_pos:
			var cv: Variant = (game._visitors_def.get(vid, {}) as Dictionary).get("connect_via", null)
			if cv is Dictionary and String((cv as Dictionary).get("kind", "")) == "composite":
				continue
			best = max(best, int(st.get("progress", 0)))
	return max(best, 0)


# PLANNING: spend spare Time on the tableau — the verbs that connect
# people first, then anything affordable.
func _plan(game: Control) -> void:
	for _i in 3:
		var want: Array = []
		for cid: String in game._tableau_stock:
			if int(game._tableau_stock[cid]) <= 0:
				continue
			var card: Dictionary = game._action_cards.get(cid, {})
			if game._buy_price(card) > int(game._time):
				continue
			want.append(cid)
		if want.is_empty():
			return
		var pick: String = ""
		for pri: String in ["sit_with", "call_faith", "pick_up"]:
			if pri in want and (game._hand_cards as Array).count(pri) < 2:
				pick = pri
				break
		if pick == "":
			if randf() < 0.5:
				return
			pick = want[randi() % want.size()]
		game._on_buy_card(pick)


func _act(game: Control) -> void:
	for _i in 14:
		if game._game_over or int(game._phase) != 0:
			return
		_clear_overlays(game)
		var playable: Array = []
		for cid: String in game._hand_cards:
			var card: Dictionary = game._action_cards.get(cid, {})
			if not card.is_empty() and game._can_play_card(card):
				if not (cid in playable):
					playable.append(cid)
		var pick: String = ""
		for pri: String in ["leap", "bundle"]:
			if pri in playable:
				pick = pri
		if pick == "" and game._is_threshold(game._player_pos) and _only_door_missing(game):
			return   # at the door, short of Time: wait here and LEAP next turn
		if pick == "" and "call_faith" in playable and not (game._visitors_state.get("faith", {}) as Dictionary).get("connected", false):
			pick = "call_faith"
		if pick == "" and _visitor_here(game):
			# Walk a visitor's four beats in order; SIT WITH closes it.
			var prog: int = _here_progress(game)
			if "sit_with" in playable and prog >= 3:
				pick = "sit_with"
			elif prog < CONNECT_VERBS.size() and CONNECT_VERBS[prog] in playable:
				pick = CONNECT_VERBS[prog]
		if pick == "" and game._player_pos in _bindle_piles(game):
			for pc: String in ["pick_up", "search"]:
				if pc in playable:
					pick = pc
					break
		if pick == "" and game._player_pos == "order_window" and "order_window" in _goal_spaces(game):
			for pc: String in ["pick_up", "search"]:
				if pc in playable:
					pick = pc
					break
		if pick == "" and int(game._inertia) >= 6 and "short_rest" in playable:
			pick = "short_rest"
		if pick == "":
			# Step toward a goal if one is reachable and we can afford it.
			var step: String = _bfs_step(game, _goal_spaces(game))
			if step != "" and int(game._time) >= 1 and randf() < 0.6:
				var before: String = game._player_pos
				game._on_space_clicked(step)
				if game._player_pos != before:
					continue
		# Random filler, minus CLEAN (it buys Time with Inertia: a
		# player's last resort, and the bot's favourite way to lose).
		var filler: Array = playable.filter(func(c: String) -> bool: return c != "clean")
		if pick == "" and not filler.is_empty() and randf() < 0.75:
			pick = filler[randi() % filler.size()]
		if pick == "":
			return
		var t_before: int = int(game._time)
		var hand_before: int = (game._hand_cards as Array).size()
		game._on_play_card(pick)
		_clear_overlays(game)
		if int(game._time) == t_before and (game._hand_cards as Array).size() == hand_before and not game._game_over:
			return   # nothing moved — don't spin
