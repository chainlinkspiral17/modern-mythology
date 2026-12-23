extends PanelContainer
## THE COACH (2026-12-20) · the first-night tutorial for TAROT GAUNTLET.
##
## A small panel above the LOG (bottom left) that walks a new player through the
## loop one tip at a time, watching the run rather than pausing it: each
## tip closes by itself when the player has done the thing it describes
## (walked, searched, greeted someone, ended the action phase …), or on
## "Got it". The tips live in the scenario's setup JSON under
## `"tutorial": {"steps": [...]}`, so the words are data, not code:
##
##   {"id": "move", "title": "Walk", "text": "…",
##    "done_when": {"moved": true},        # closes the tip
##    "show_when": {"phase": "planning"},  # optional: wait until true
##    "point_at": "advance"}               # optional: pulse this control
##
## Conditions (all keys in one dict must hold): moved, inventory_any,
## visitor_progress_any, connections_at_least, phase, turn_at_least,
## bought_any, flag, faith_connected, card_in_hand, bindle_assembled,
## game_over. "dismiss" = only "Got it" closes it.
##
## HUD rules (CLAUDE.md): joins "ui" and starts at the F4 state. Pad: Y
## (GamepadMgr synthesizes J) = next tip; the buttons take the cursor.

signal finished

const C_PANEL := Color(0.10, 0.085, 0.06, 0.94)
const C_ACCENT := Color(0.95, 0.78, 0.40)
const C_TEXT := Color(0.90, 0.85, 0.72)
const C_GOOD := Color(0.49, 1.0, 0.69)
const _FPC := preload("res://scripts/FirstPersonController.gd")

var game: Control = null
var steps: Array = []
var idx: int = 0
var _start_pos: String = ""
var _stock0: int = 0
var _title: Label
var _body: Label
var _count: Label
var _next_btn: Button
var _pulse_t: float = 0.0
var _closing: bool = false


func setup(g: Control, step_list: Array) -> void:
	game = g
	steps = step_list
	_start_pos = String(g._player_pos)
	_stock0 = _stock_total()


func _stock_total() -> int:
	var n: int = 0
	for cid in game._tableau_stock:
		n += int(game._tableau_stock[cid])
	return n


func _ready() -> void:
	name = "GauntletCoach"
	add_to_group("ui")
	visible = bool(_FPC.hud_visible)
	z_index = 95   # over the board and banners (90), under modals (100+)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var st := StyleBoxFlat.new()
	st.bg_color = C_PANEL
	st.border_color = C_ACCENT
	st.set_border_width_all(2)
	st.set_corner_radius_all(6)
	st.content_margin_left = 14
	st.content_margin_right = 14
	st.content_margin_top = 10
	st.content_margin_bottom = 10
	add_theme_stylebox_override("panel", st)
	custom_minimum_size = Vector2(392, 0)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 6)
	add_child(vb)
	var head := HBoxContainer.new()
	vb.add_child(head)
	_title = Label.new()
	_title.add_theme_color_override("font_color", C_ACCENT)
	_title.add_theme_font_size_override("font_size", 16)
	_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(_title)
	_count = Label.new()
	_count.add_theme_color_override("font_color", Color(C_TEXT, 0.6))
	_count.add_theme_font_size_override("font_size", 12)
	head.add_child(_count)
	_body = Label.new()
	_body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_body.add_theme_color_override("font_color", C_TEXT)
	_body.add_theme_font_size_override("font_size", 14)
	_body.custom_minimum_size = Vector2(364, 0)
	vb.add_child(_body)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	vb.add_child(row)
	var hide_btn := Button.new()
	hide_btn.text = "Hide tips"
	hide_btn.add_theme_font_size_override("font_size", 12)
	hide_btn.focus_mode = Control.FOCUS_NONE
	hide_btn.pressed.connect(close)
	row.add_child(hide_btn)
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(sp)
	_next_btn = Button.new()
	_next_btn.text = "Got it  (Y)"
	_next_btn.add_theme_font_size_override("font_size", 13)
	_next_btn.add_theme_color_override("font_color", C_ACCENT)
	_next_btn.focus_mode = Control.FOCUS_NONE
	_next_btn.pressed.connect(next_tip)
	row.add_child(_next_btn)
	_show_current()


func _process(delta: float) -> void:
	# Round 6 (screen review): bottom-left, standing on the LOG column
	# just above the dock, next to the hand and End Action it talks
	# about. Centred under the top bar it hid the TURN / PLANNING
	# banner, pushed the toasts down over the room, and sat across the
	# middle of the picture where the visitors stand. It follows the
	# dock when PLANNING raises it.
	var view: Vector2 = get_viewport_rect().size
	reset_size()
	var dock_top: float = view.y - 200.0
	if game != null and game._bottom_strip != null and is_instance_valid(game._bottom_strip):
		dock_top = (game._bottom_strip as Control).get_global_rect().position.y
	global_position = Vector2(8.0, maxf(52.0, dock_top - size.y - 8.0))
	_pulse_t += delta
	var target: Control = _pointed_control()
	if target != null:
		var a: float = 0.55 + 0.45 * sin(_pulse_t * 5.0)
		target.self_modulate = Color(1.0, 1.0, 1.0).lerp(Color(1.4, 1.2, 0.6), a)


func _pointed_control() -> Control:
	if idx >= steps.size() or game == null:
		return null
	match String((steps[idx] as Dictionary).get("point_at", "")):
		"advance": return game._advance_btn
		"goal": return game._goal_label
		"inertia": return game._inertia_label
		"time": return game._time_label
		"hand": return game._hand_box
	return null


func _clear_pointer() -> void:
	var t: Control = _pointed_control()
	if t != null:
		t.self_modulate = Color(1, 1, 1)


func _show_current() -> void:
	# Skip tips whose job is already done (a player who searched
	# before the SEARCH tip came up doesn't need it).
	while idx < steps.size() and _holds((steps[idx] as Dictionary).get("done_when", {})) \
			and not (steps[idx] as Dictionary).get("done_when", {}).has("dismiss"):
		idx += 1
	if idx >= steps.size():
		close()
		return
	var s: Dictionary = steps[idx]
	var waiting: bool = s.has("show_when") and not _holds(s.get("show_when", {}))
	visible = bool(_FPC.hud_visible) and not waiting
	_title.text = String(s.get("title", ""))
	_body.text = String(s.get("text", ""))
	_count.text = "tip %d of %d" % [idx + 1, steps.size()]
	_pulse_t = 0.0


func next_tip() -> void:
	if _closing:
		return
	_clear_pointer()
	idx += 1
	_show_current()


# Called by the game after every render.
func refresh() -> void:
	if _closing or idx >= steps.size() or game == null:
		return
	var s: Dictionary = steps[idx]
	if s.has("show_when") and not _holds(s.get("show_when", {})):
		visible = false
		return
	visible = bool(_FPC.hud_visible)
	var dw: Dictionary = s.get("done_when", {})
	if not dw.has("dismiss") and _holds(dw):
		_flash_done()


func _flash_done() -> void:
	_clear_pointer()
	_title.text = "✓ " + _title.text
	_title.add_theme_color_override("font_color", C_GOOD)
	var done_idx: int = idx
	var t := create_tween()
	t.tween_interval(0.6)
	t.tween_callback(func() -> void:
		if idx == done_idx and not _closing:
			_title.add_theme_color_override("font_color", C_ACCENT)
			next_tip())


func close() -> void:
	if _closing:
		return
	_closing = true
	_clear_pointer()
	finished.emit()
	var t := create_tween()
	t.tween_property(self, "modulate:a", 0.0, 0.2)
	t.tween_callback(queue_free)


func _holds(cond: Dictionary) -> bool:
	if cond.is_empty():
		return true
	for k: String in cond:
		var v: Variant = cond[k]
		match k:
			"dismiss":
				return false
			"moved":
				if (String(game._player_pos) != _start_pos) != bool(v): return false
			"inventory_any":
				if ((game._inventory as Array).size() > 0) != bool(v): return false
			"visitor_progress_any":
				var any_p: bool = (game._connections_made as Array).size() > 0
				for vid in game._visitors_state:
					if int((game._visitors_state[vid] as Dictionary).get("progress", 0)) > 0:
						any_p = true
				if any_p != bool(v): return false
			"connections_at_least":
				if (game._connections_made as Array).size() < int(v): return false
			"phase":
				var names := ["action", "planning", "shadow", "drift", "upkeep"]
				if names[int(game._phase)] != String(v): return false
			"turn_at_least":
				if int(game._turn) < int(v): return false
			"bought_any":
				if (_stock_total() < _stock0) != bool(v): return false
			"flag":
				if not game._flag_or_meta_true(String(v)): return false
			"faith_connected":
				var fs: Dictionary = game._visitors_state.get("faith", {})
				if bool(fs.get("connected", false)) != bool(v): return false
			"card_in_hand":
				if not (String(v) in (game._hand_cards as Array)): return false
			"bindle_assembled":
				if bool(game._bindle_assembled) != bool(v): return false
			"game_over":
				if bool(game._game_over) != bool(v): return false
	return true
