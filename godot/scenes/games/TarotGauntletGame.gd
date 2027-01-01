extends Control
## Tarot Gauntlet — main controller for one arcana scenario.
## Walks the 5-phase loop: Action → Planning → Shadow → Drift → Upkeep.
## Loads data from godot/resources/games/.

# Inner class — draws faint amber adjacency lines between board nodes.
# Used by _render_board to give the map a visible path structure.
class BoardLinesLayer extends Control:
	var adj_pairs: Array = []  # Array of [Vector2, Vector2]
	func _draw() -> void:
		for p in adj_pairs:
			draw_line(p[0], p[1], Color(0.78, 0.65, 0.42, 0.30), 2.0, true)


signal game_ended(outcome: String, summary: Dictionary)


# Outcome capture · the value emitted to game_ended when the player
# dismisses the end screen via _on_leave. Defaults to "leave" with
# no summary if the run was abandoned before win/loss was recorded.
# Set by record_win / record_loss paths so the host scripts get a
# real payload instead of "leave", {}.
var _last_outcome: String = "leave"
var _last_summary: Dictionary = {}

# ── Data file paths ──────────────────────────────────────────────────
const DATA_ROOT := "res://resources/games/"
const FRAMEWORK_CORE := DATA_ROOT + "framework/action_tableau_core.json"
const FRAMEWORK_DRAFT_POOLS := DATA_ROOT + "framework/draft_pools.json"


# Doctrine accrued by Paul's rooms compounds Nicola's doubt on the
# next Empress run started — capped so a long Hierophant streak can't
# start an Empress run already lost.
const DOCTRINE_DOUBT_CAP := 3

var _run_ledger: Dictionary = {}

# Run Ledger (Wave 2) — token entries earned THIS run, buffered with
# their earn-moment metadata and committed to user:// at run end.
var _ledger_pending_tokens: Array = []       # [{token, kind, scenario_id, arcana, source_visitor_id, timestamp, moment}]

var _draft_pools_def: Dictionary = {}    # framework/draft_pools.json (Wave-2 hand drafting)

var _draft_used_this_run: bool = false       # a pre-run draft happened (doubt penalty applied once)

var _draft_btn: Button = null            # opens the pre-run Hand / draft panel

# Scenario selection — set by start_scenario() before _ready
var _arcana_id: String = "fool"
var _location_id: String = "dambrosios"
var _hand_id: String = "john_frank"

# ── Loaded data ──────────────────────────────────────────────────────
var _setup: Dictionary = {}
var _campaign_seed: Dictionary = {}   # Major-Arcana thread edge (empty in free play)
var _action_cards: Dictionary = {}       # id → card def (merged Fool + core)
var _gravity_deck_def: Dictionary = {}
var _finale_def: Dictionary = {}
var _visitors_def: Dictionary = {}       # id → visitor def
var _step_defaults_by_mood: Dictionary = {}  # mood → {step → fallback line}
# Live-queue at ORDER WINDOW: order_item_id → bool (true = pending,
# waiting for bell; false = ready to be picked up). LISTEN spawns
# pending; ADDRESS THE BELL marks oldest pending → ready; PICK UP at
# order_window only takes ready items.
var _order_pending: Dictionary = {}
var _items_def: Dictionary = {}          # id → item def
var _piles_def: Dictionary = {}          # pile_id → {label, items[]}
var _location: Dictionary = {}
var _hand: Dictionary = {}
var _die: Dictionary = {}

# ── Runtime state ────────────────────────────────────────────────────
enum Phase {ACTION, PLANNING, SHADOW, DRIFT, UPKEEP}
var _phase: int = Phase.ACTION
var _turn: int = 1
var _time: int = 6
var _next_time_reset: int = 6   # set by Gravity/Event cards mid-turn
var _inertia: int = 0
var _sanity: int = 5
var _sanity_max: int = 5
# ── Magician-arcana state ─────────────────────────────────────────
# These mirror the Fool's Inertia + Sanity pattern but with the
# Magician's maker-loop semantics:
#   · _stagnation : rises bad, max kills. The room insisting.
#   · _doubt      : rises bad, max kills. The maker's internal fight.
#   · _inspiration: positive currency. Spent by BURN / BUILD /
#                   TRANSMIT / HUSK; gained from RECORD, NICOLA
#                   WROTE AGAIN, etc.
# Engine reads them defensively — if the scenario's setup doesn't
# declare them, they stay at 0 and never trigger.
var _stagnation: int = 0
var _stagnation_per_turn: int = 1
var _doubt: int = 0
var _doubt_max: int = 7
var _inspiration: int = 0
# Magician-specific tracked state. piece progress per space (each
# inner-cluster station has a hidden "piece" the player advances);
# WIP-model progress for the outer-cluster sandbox arcanas; the
# steamboat as its own track; sealed-arcana set.
var _piece_progress: Dictionary = {}        # space_id → int
var _piece_threshold: int = 3               # default beats per piece
var _pieces_completed: int = 0
var _wip_progress: Dictionary = {}          # wip_id → int (max from location.wip_models)
var _wips_completed_this_run: Dictionary = {}
var _steamboat_progress: int = 0
var _steamboat_threshold: int = 6
# Priestess (II) state — the master reel is Elicia's equivalent of
# the steamboat doom-clock. Each RECORD action ticks the reel by 1;
# at threshold the reel is full (loss in some scenarios, lockout in
# others). Insight is the spendable currency parallel to Frasier's
# Inspiration. Default zero / inert for non-Priestess runs.
var _master_reel: int = 0
var _master_reel_threshold: int = 6
var _insight: int = 0
# Pomegranate Hour episode states (Priestess only). The six episode
# spaces each carry a state on the ladder TITLE_CARD_ONLY → PAPER_ONLY
# → FOOTAGE_ONLY → ASSEMBLY → PICTURE_LOCK_NO_SOUND → LOCKED. Episodes
# can be advanced one state at a time during a run. The count of
# advances is the win-condition counter for require_episodes_advanced_min.
var _episode_states: Dictionary = {}        # space_id → state_id (String)
var _episode_state_ladder: Array = [
	"TITLE_CARD_ONLY", "PAPER_ONLY", "FOOTAGE_ONLY",
	"ASSEMBLY", "PICTURE_LOCK_NO_SOUND", "LOCKED"
]
var _episodes_advanced_this_run: int = 0
# Count of completed sit_with steps with cast/crew (kind == "cast_crew")
# visitors during this run. Required by Pomegranate win conditions to
# distinguish a sit_with with a friend from a lock with a subject of
# the art.
var _cast_crew_sit_with_count: int = 0
# Empress (III) state — Bloom is the POSITIVE doom-clock: rises good,
# opposite of Stagnation. Harvest is the spendable currency (countable
# crops in the pantry). Both default zero/inert for non-empress runs.
var _bloom: int = 0
var _bloom_threshold: int = 6
var _harvest: int = 0
# Emperor (IV) state — Authority is the spendable currency (parallel
# to Inspiration/Insight/Harvest). Ledger is the positive doom-clock,
# rises good — each STAMP/WITNESS enters a ruling. Default zero/inert
# for non-emperor runs.
var _authority: int = 0
var _ledger: int = 0
var _ledger_threshold: int = 6
# Hierophant (V) state — Doctrine is the currency, Signal is the
# positive doom-clock. Same shape as previous arcanas (rises good,
# capped at threshold, optional loss when full).
var _doctrine: int = 0
var _signal: int = 0
var _signal_threshold: int = 6
# Lovers (VI) state — SYNC is the positive doom-clock; VERB is the
# spendable currency. Default zero/inert for non-lovers runs. The
# "partner" is the visitor flagged is_lovers_partner; their position
# (from _visitors_state) drives the partner_at_my_pos predicate.
var _sync: int = 0
var _sync_threshold: int = 6
var _verb: int = 0
var _lovers_partner_id: String = ""
# Chariot (VII) state — MILES is the positive doom-clock (must reach
# threshold to leap at destination); FUEL is the spendable currency.
var _miles: int = 0
var _miles_threshold: int = 6
var _fuel: int = 0
# Patience-freeze counter (THE LONG QUIET ability + freeze_patience
# effect): while > 0, _tick_visitor_patience does nothing on Upkeep.
# Decrements once per turn at Upkeep.
var _patience_frozen_turns: int = 0
# Patched-space pairs — while present, the two named spaces are
# treated as one for visitor proximity / connection (lets a visitor
# in the booth be "addressable" from the lounge). Decay turns at
# Upkeep; entries with turns<=0 are cleaned up.
var _patched_pairs: Array = []   # [{a, b, turns}, ...]
var _sealed_arcanas: Dictionary = {}        # space_id → true while sealed
var _next_gravity_canceled: bool = false
var _active_demons: Dictionary = {}         # demon_id → turns_left
var _player_pos: String = "counter"
var _hand_cards: Array = []     # array of card ids currently in hand
# THE SPREAD · carryover from the previous card of a three-card
# spread. Set by SpreadHost between instantiate and add_child; empty
# for normal single-scenario runs. Keys: sanity (int), inertia
# (int), held_card (String, core-deck id). Applied in _init_run.
var spread_carry: Dictionary = {}
# Per-card stock counts for tableau buys. Each non-starter card
# carries a finite stock that decrements on purchase. When stock
# hits 0 the card disappears from the tableau. Default stock comes
# from the card's `stock` field (JSON), or 2 if unspecified. The
# tile renders the remaining stock so the player always knows.
var _tableau_stock: Dictionary = {}  # cid → int
var _gravity_draw_pile: Array = []
var _gravity_discard_pile: Array = []
var _gravity_last_drawn: Dictionary = {}
var _visitors_state: Dictionary = {}  # id → {pos, arrived, connected, claimed_turn}
var _pile_state: Dictionary = {}      # pile_id → remaining items
var _inventory: Array = []
var _bindle_assembled: bool = false
var _bell_tones_rung: int = 0
var _counter_haunted: bool = false
var _flags: Dictionary = {}
# Named counters and values the scenario data keeps (`increment_meta`,
# `set_meta`, `if_meta_at_least`, `meta_at_least`) · sit_in_sun_count,
# tanks_fed_count, juke_dedication_active and the like. Before
# 2026-12-20 only call_faith_count was stored; every other key was
# dropped on the floor, so the counters 14 arcana are built on never
# counted.
# The four basic cards come back to the hand, but a card used on one
# turn rests through the next (Andy, 2026-12-22: "those 4 should come
# back but not every turn, used cards can't be used two turns in a
# row"). cid → the turn it was played.
const BASIC_RESTING := ["walk", "focus", "search", "short_rest"]
var _basic_played_on: Dictionary = {}
# Set by connect_visitor_at_my_pos; read by end_action_phase.only_if_connected.
var _sat_and_connected: bool = false
var _end_action_pending: bool = false
# The visitor the last GREET / LISTEN / DELIVER / SIT WITH step landed
# on, so the card's follow-on effects (place the order, take it, sit)
# act on the same person on a crowded space.
var _last_step_vid: String = ""
var _meta: Dictionary = {}
# Every flag / meta key this run's cards and Gravity deck can set. A
# NAMED win or loss condition (require_tab_settled, sat_on_the_stool)
# is only enforced when its key is in here; one that nothing can set
# would make the scenario unwinnable, so it stays advisory until a
# card is authored for it (see lore/_GAUNTLET_DESIGN_PLAYBOOK.md).
var _settable_keys: Dictionary = {}
var _played_this_turn: Array = []
var _connections_made: Array = []
# Per-run achievement tracking — populated as the run progresses,
# read by _evaluate_achievements at win/loss to decide which entries
# in resources/achievements.json have newly fired.
var _cards_played_this_run: Dictionary = {}   # card_id → count
var _claimed_visitors_count: int = 0
var _last_finale_id: String = ""              # populated by _trigger_loss
# Cross-arcana world state — populated at run start from
# resources/world_state.json, filtered to states whose save_key is
# unlocked. Active ambient_lines are merged into the run's pool;
# active gravity_extras are appended to the deck before shuffle.
var _world_state_ambient_lines: Array = []
var _world_state_active_ids: Array = []        # for log + diagnostics
var _lore_tokens_collected: Array = []
var _twelve_years_used: bool = false
var _call_faith_count: int = 0
var _game_over: bool = false

# ── UI refs (built in _build_ui) ─────────────────────────────────────
var _bg: ColorRect = null
var _inv_summary_label: RichTextLabel = null
var _phase_label: Label = null
var _turn_label: Label = null
var _time_label: Label = null
var _inertia_label: Label = null
var _sanity_label: Label = null
var _stagnation_label: Label = null
var _doubt_label: Label = null
var _inspiration_label: Label = null
var _pieces_label: Label = null
var _player_pos_label: Label = null
var _bindle_label: Label = null
# Chrome panels captured at build time so board-fullscreen can hide
# them — invisible-but-clickable controls were eating clicks over the
# fullscreen map (a player could play cards blind).
var _top_bar_panel: PanelContainer = null
var _fp_backdrop: bool = false          # the board is showing 1st-person art / 3D
var _board_frame: PanelContainer = null # the board's own panel (hidden behind FP)
var _board_header_panel: PanelContainer = null
var _hud_shade: Control = null          # gradients under the docks
var _log_panel_box: PanelContainer = null
var _cards_panel_box: PanelContainer = null
var _tableau_title: Label = null
var _tableau_peek: bool = false         # tableau shown outside PLANNING
var _tableau_peek_btn: Button = null
var _fp_debug_mat: ShaderMaterial = null
var _right_column: VBoxContainer = null
var _bottom_strip: PanelContainer = null
# Live goal readout in the VISITORS pane header area, rebuilt on _render.
var _goal_label: RichTextLabel = null

# Live BGM mood manipulator — attaches LowPass + Distortion to the
# BGM bus and is fed by _stagnation / _doubt every _render(). Magician
# only; for the Fool the manipulator is created (so the bus is in a
# known state) but stays at neutral (no muffle, no distortion).
const TarotAudioManipulatorScene := preload("res://scenes/games/TarotAudioManipulator.gd")
const CARD_FACE := preload("res://scenes/games/GauntletCardFace.gd")
var _audio_manipulator: Node = null
var _visitors_box: VBoxContainer = null
var _hand_box: HBoxContainer = null
var _tableau_box: HBoxContainer = null
var _tableau_scroll: ScrollContainer = null
var _log: RichTextLabel = null
var _advance_btn: Button = null
var _board_root: Control = null
var _board_content: Control = null
var _board_expand_btn: Button = null
var _board_bg_btn: Button = null
# Default OFF — the painted board art (when present) is loose-fit
# atmospheric texture and tends to compete with the engine-drawn
# markers + labels. Player can toggle it back on via the MAP header.
var _board_bg_visible: bool = true
var _board_fullscreen_exit_btn: Button = null   # viewport-level overlay
# Computed each _render_board: scales markers/meeples/labels to fit
# the actual board content size (normal vs fullscreen).
var _board_ui_scale: float = 1.0
var _board_visitor_stack_offset: float = 14.0
var _board_fullscreen: bool = false
# View mode: "fp" (1st-person at current space, default) or "map"
# (top-down board with all markers + meeples). Fullscreen toggle
# also flips into "map". Hit the same button to return to FP.
var _view_mode: String = "fp"
# Last-rendered stat values, used by _render to flash labels on change
var _last_rendered_time: int = -1
var _last_rendered_inertia: int = -1
var _last_rendered_sanity: int = -1
var _last_rendered_stagnation: int = -1
var _last_rendered_doubt: int = -1
# The per-arcana third-slot currency (Inspiration / Insight / Harvest
# / Authority / Doctrine / Verb / Fuel) — tracked so _inspiration_label
# pulses on change like the Fool's stats do.
var _last_rendered_arcana_stat: int = -1
# Every space the player has stood on at least once. Used by composite
# connect_via conditions (e.g. stranger requires stood_on:card_wall).
var _places_visited: Dictionary = {}
# Full log buffer — RichTextLabel.append_text doesn't update .text,
# so .text on the live _log returns nothing useful. We keep our own
# copy so the LOG modal can show the complete history.
var _log_buffer: PackedStringArray = []
# Unread count + per-pane title labels — feeds the "(N new)" badge
# that appears next to the LOG title when the user hasn't opened
# the modal since new lines arrived.
var _log_unread_count: int = 0
var _pane_title_labels: Dictionary = {}   # modal_key → Label
# Per-turn cost bump from Gravity effects (e.g. THE FLUORESCENT TICK).
# Reset at the start of each ACTION phase.
var _this_turn_cost_bump_min: int = 99
var _this_turn_cost_bump_amt: int = 0
# Framework-card buffs that apply to the NEXT framework dice roll:
# FOCUS grants bonus dice, CLOSE CALL grants reroll behavior, both
# consumed by the next _resolve_framework_card call.
var _next_roll_bonus_dice: int = 0
var _next_roll_close_call: String = ""   # "" | "double_take_best" | "extra_die"
# IMPROVISE replays the last-played card. Track its id so the
# IMPROVISE card itself can find it.
var _last_played_cid: String = ""
var _board_meeple: Control = null
var _board_visitor_nodes: Dictionary = {}   # visitor_id → Control (Label or TextureRect)
var _board_space_nodes: Dictionary = {}     # space_id → Label
var _board_marker_pos: Dictionary = {}      # space_id → Vector2 (marker center)
# Threats — spawned by Gravity cards, occupy a space, tick during UPKEEP
# until cleaned. Each entry: {id, def_id, pos}. Rendered as small icons
# right of the marker, same coordinate system as visitor meeples.
var _threats_def: Dictionary = {}           # def_id → def dict
var _threats_active: Array = []             # array of {id, def_id, pos}
var _threats_next_serial: int = 1
var _board_threat_nodes: Dictionary = {}    # threat instance id → Control
# FP-view scan-pan state. Held as members (not lambda captures) so
# we can null/replace cleanly on every render and never invoke a
# tween_callback against a freed bg node.
var _fp_bg: TextureRect = null
var _fp_scan_tween: Tween = null
# ── Lore / atmosphere tracking ────────────────────────────────────
# `_last_logged_pos` tracks the space we last surfaced an arrival
# beat for, so we don't spam the log on rapid renders. `_ambient_
# turn_offset` is randomised at run start so the ambient-pool
# cycle doesn't always fall on the same turns. `_last_steamboat_
# beat` keeps the steamboat ladder lines from re-firing on
# already-logged states.
var _last_logged_pos: String = ""
var _ambient_turn_offset: int = 0
var _last_steamboat_beat: int = -1
var _last_stagnation_tier: int = -1
var _last_doubt_tier: int = -1
# Pending visitor-arrival popups. When a turn brings 2+ visitors at
# once we show them sequentially — each modal's Acknowledge button
# pops the next from the queue.
var _visitor_arrival_queue: Array = []
var _gravity_card_label: RichTextLabel = null
var _end_overlay: Control = null
# Scenario id picked from the gallery, e.g. "the_leap", "lunch_rush",
# "evening_service". Names the setup_<id>.json file the engine
# loads, and optionally a gravity_deck_<id>.json variant.
var _scenario_id: String = "the_leap"
# Reversed mode — set by GalleryOverlay when the player picks the
# REVERSED tile for an arcana (only available after winning all 3
# of that arcana's difficulties). Applied as a stacking modifier on
# top of the underlying hard setup: +2 starting doubt, +2 stagnation,
# -1 starting time, -1 max_turns, tighter visitors_claimed_max.
var _reversed_mode: bool = false
# Escalation: every time the gravity deck recycles, the room
# "learns you." This bumps the per-turn Inertia tick by 1 and is
# announced in the log. THE LEAP rarely sees a reshuffle; longer
# scenarios see one or two.
var _room_attention: int = 0
# Counts deck recycles (incremented in _reshuffle_gravity_discard)
# so the log can name which wave the player is in.
var _gravity_recycle_count: int = 0

const C_BG: Color    = Color(0.045, 0.040, 0.030)
const C_PANEL: Color = Color(0.085, 0.070, 0.050, 1.0)
const C_BORDER: Color = Color(0.70, 0.55, 0.24, 0.45)
const C_TEXT: Color  = Color(0.86, 0.80, 0.66)
const C_DIM: Color   = Color(0.55, 0.50, 0.40)
const C_ACCENT: Color = Color(0.95, 0.78, 0.40)
const C_GOOD: Color  = Color(0.55, 0.95, 0.65)
const C_BAD: Color   = Color(0.95, 0.45, 0.45)

# How many turns a visitor will sit at progress 0 (no GREET yet)
# before they stand up and leave. The room's mood-shaped clock.
# Helpers and Faith are exempt. Per-visitor overrides via the
# `patience` field on the visitor def.
const PATIENCE_BY_MOOD := {
	"jovial":      8,
	"preoccupied": 6,
	"gruff":       5,
	"left_alone":  4,
}


# ── Entry point ──────────────────────────────────────────────────────

func start_scenario(arcana: String = "fool",
					location: String = "dambrosios",
					hand: String = "john_frank",
					scenario_id: String = "the_leap",
					reversed: bool = false,
					campaign_seed: Dictionary = {}) -> void:
	# campaign_seed carries an optional Major-Arcana thread edge
	# ({"edge": "breath"|"calm"|"time", "label": "..."}) applied as an
	# ADDITIVE boon to starting_state below. Empty in free play.
	_campaign_seed = campaign_seed
	# Hosts have historically passed mixed-convention arcana ids:
	#   · bare         — "fool", "strength", "wheel_of_fortune"
	#   · numbered     — "0_fool", "8_strength"
	#   · roman        — "vi_lovers", "ii_priestess"
	# The data dirs under res://resources/games/ are bare names.
	# Strip any leading "<digits>_" or "<roman>_" so all three
	# conventions resolve to the same dir.
	_arcana_id = _normalize_arcana_id(arcana)
	_location_id = location
	_hand_id = hand
	_scenario_id = scenario_id
	_reversed_mode = reversed
	# New arcana → new bookend card (the tex cache is per-arcana).
	_arcana_card_cache = null


# Strip a leading numeric or Roman-numeral index prefix from an
# arcana id ("0_fool" → "fool", "vi_lovers" → "lovers"). Inputs
# without a prefix pass through unchanged.
static func _normalize_arcana_id(raw: String) -> String:
	if raw == "":
		return raw
	var us: int = raw.find("_")
	if us <= 0:
		return raw
	var prefix: String = raw.substr(0, us)
	# Numeric prefix?
	if prefix.is_valid_int():
		return raw.substr(us + 1)
	# Roman numeral prefix? (lowercase or uppercase letters i v x l)
	var lower: String = prefix.to_lower()
	var is_roman: bool = (lower.length() > 0)
	for ch in lower:
		if ch not in "ivxl":
			is_roman = false
			break
	if is_roman:
		return raw.substr(us + 1)
	return raw


func _ready() -> void:
	add_to_group("ui")   # F4 master-toggle sweep (CLAUDE.md hard rule)
	# The gauntlet IS a game surface: F4 must not hide the room. It
	# hides the HUD panels on top of it instead (_sync_f4_hud).
	add_to_group("game_surface")
	# THE TRIP register for this pillar; pops when the game leaves the tree.
	var trip_reg: Node = get_node_or_null("/root/TripSync")
	if trip_reg != null and trip_reg.has_method("push_register"):
		trip_reg.call("push_register", "arcana", self)
	AlmanacState.evaluate_unlocks()   # cross-pillar unlocks fire on entry
	set_process_unhandled_key_input(true)
	_load_data()
	# Run Ledger (Wave 2) — load the cross-run record before _init_run
	# so requires_token gates and the doctrine carry can read it.
	_load_run_ledger()
	_build_ui()
	_init_run()
	# Mid-run save state · attempt to resume a save for this exact
	# arcana+scenario. If a save exists, _apply_run_state overrides
	# the freshly-initialized state from _init_run. Audit Tier 2 fix.
	if _try_load_gauntlet_save():
		_log_line("[color=#a8c0a8][i]Resumed save · turn %d.[/i][/color]" % _turn)
	_audio_play_bgm()
	# Spawn the VnPortraitDebugOverlay here too. It's portrait-keyed
	# by default (will show "no portraits active" in gauntlet
	# context) BUT its LOCALE BG-3D + PERSISTENCE sections work
	# generically — letting the user open Shift+F12 and tweak the
	# gauntlet's bg-3D mood/lighting/style without exiting the run.
	# New GAUNTLET CAMERA section (added inside the overlay) targets
	# the current SubViewport's fp_camera so position / rotation /
	# FOV can be dialled live to find the right vantage per space.
	var overlay_script = load("res://scripts/vn/VnPortraitDebugOverlay.gd")
	if overlay_script != null:
		var ov = overlay_script.new()
		ov.name = "VnPortraitDebugOverlay"
		add_child(ov)
	# Attach the BGM mood manipulator. _render() will push live
	# stagnation/doubt values into it on every refresh.
	_audio_manipulator = TarotAudioManipulatorScene.new()
	_audio_manipulator.name = "TarotAudioManipulator"
	add_child(_audio_manipulator)
	# Force an extra board render after layout settles so the map is
	# visible on the very first frame (not just after the user expands
	# or interacts with something).
	call_deferred("_render_board")
	call_deferred("_render")
	# Surface data-load failures in the in-game log so the user doesn't
	# have to dig through Godot's Output panel to see why nothing's
	# happening. If any of these are missing, the run is unplayable.
	if _setup.is_empty() or _action_cards.is_empty() or _location.is_empty():
		_log_line("[color=#ff6464][b]DATA LOAD FAILED[/b][/color]")
		_log_line("Missing data files at: [code]%s[/code]" % DATA_ROOT)
		_log_line("  setup_%s.json: %s" % [_scenario_id, ("OK" if not _setup.is_empty() else "[color=#ff6464]MISSING[/color]")])
		_log_line("  action_cards.json: %s (%d cards merged)" % [
			"OK" if not _action_cards.is_empty() else "[color=#ff6464]MISSING[/color]",
			_action_cards.size()])
		_log_line("  locations/%s.json: %s" % [_location_id,
			"OK" if not _location.is_empty() else "[color=#ff6464]MISSING[/color]"])
		_log_line("[i]Check Godot's Output panel for the full diagnostic.[/i]")
		_log_line("")
	_log_line("[color=#c8a268][b]%s[/b][/color] — %s" %
			[_setup.get("title", "THE LEAP"), _setup.get("subtitle", "")])
	_log_line("[i]%s[/i]" % _setup.get("epigraph_upright", ""))
	_log_line("")
	# Scene-setting + opening narration straight into the log,
	# right after the title — atmospheric prose first, then a few
	# short lines, then the practical "Hand:" + phase prompt.
	var scene_text: String = String(_setup.get("scene_description", ""))
	if scene_text != "":
		_log_line("[color=#c8a268]%s[/color]" % scene_text)
		_log_line("")
	for line: String in _setup.get("opening_log_lines", []):
		_log_line("[color=#7c8398]" + line + "[/color]")
	# Subtle direction hint — italicised, dimmer
	var hint: String = String(_setup.get("direction_hint", ""))
	if hint != "":
		_log_line("")
		_log_line("[color=#6e6258][i]%s[/i][/color]" % hint)
	_log_line("")
	# The hand is on screen under the log; listing it here as well
	# only pushed the scene's opening lines out of the pane.
	# Arcana bookend title card over the opening log — click to begin.
	call_deferred("_show_arcana_title_card")
	call_deferred("_coach_start_if_due")
	_log_line("[color=#7c8398]Play cards from your hand, then End Action →[/color]")
	_log_line("")
	_render()
	# The FULL LOG modal (title + scene + direction hint full-screen)
	# opens from the title card's dismiss handler — NOT here. Opening
	# both in the same frame stacked the log modal's dim above the
	# title card in input order, so the player's first click closed a
	# modal they never saw. See _show_arcana_title_card.


func _dismiss_title_card() -> bool:
	if _title_overlay == null or not is_instance_valid(_title_overlay):
		return false
	SFXBank.play("card_place", 0.7)
	_title_overlay.queue_free()
	_title_overlay = null
	_coach_start_if_due()
	return true


# The A button on a pad. The title card said "click to begin" and only
# a mouse click closed it, so a pad player sat at the card until the
# virtual cursor found it (CONTROLLER playbook, W2 deferral).
func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventJoypadButton and event.is_action_pressed("menu_select"):
		if _dismiss_title_card():
			get_viewport().set_input_as_handled()
			return
		# A on a focused button is ui_accept: project.godot adds the
		# pad's A to it (Godot 4.6's default has keys only).


func _unhandled_key_input(event: InputEvent) -> void:
	# Enter / Space / Esc begin from the title card (Esc is the pad's B).
	if event is InputEventKey and (event as InputEventKey).pressed and not (event as InputEventKey).echo:
		var kc: int = (event as InputEventKey).keycode
		if kc in [KEY_ENTER, KEY_KP_ENTER, KEY_SPACE, KEY_ESCAPE] and _dismiss_title_card():
			get_viewport().set_input_as_handled()
			return
		# E is the pad's X (GamepadMgr synth): end the current phase,
		# the button a turn presses most. Not over a modal or the title.
		if kc == KEY_E and not _game_over and _pad_modal() == null \
				and (_title_overlay == null or not is_instance_valid(_title_overlay)):
			_pulse_button(_advance_btn)
			_on_advance()
			get_viewport().set_input_as_handled()
			return
		# J is the pad's Y (GamepadMgr synth): next tutorial tip.
		if kc == KEY_J and _coach != null and is_instance_valid(_coach) and _coach.visible:
			_coach.next_tip()
			get_viewport().set_input_as_handled()
			return
	# Esc closes the topmost modal layer:
	#   1) drawn-card popup (gravity / item / etc.)
	#   2) pane modal (inventory / log / visitor card / etc.)
	#   3) board fullscreen
	if event is InputEventKey and (event as InputEventKey).pressed:
		var key: InputEventKey = event
		if key.keycode == KEY_ESCAPE:
			var drawn: Node = get_node_or_null("drawn_card_modal")
			if drawn != null and is_instance_valid(drawn):
				drawn.queue_free()
				get_viewport().set_input_as_handled()
				return
			var dim: Node = get_node_or_null("pane_modal_dim")
			if dim != null and is_instance_valid(dim):
				_close_pane_modal(dim as ColorRect)
				get_viewport().set_input_as_handled()
				return
			if _board_fullscreen:
				_toggle_board_fullscreen()
				get_viewport().set_input_as_handled()


# ── Audio ───────────────────────────────────────────────────────────
# Wire into the existing AudioMgr autoload. BGM defaults to the vol5
# ambient drone (the diner being the diner — matches the Fool scene).
# SFX paths are conventions; missing files fall through silently in
# AudioMgr.play_sfx (no exceptions, no spam).

const _BGM_BY_LOCATION := {
	# Wave-1
	"dambrosios":                 "res://assets/audio/bgm/vol5_ambient.ogg",
	"cathedral":                  "res://assets/audio/bgm/vol5_warehouse_drone.ogg",
	"riverboat_interior":         "res://assets/audio/bgm/vol5_riverboat_drone.ogg",  # id is riverboat_interior (was dead key "riverboat")
	"elicia_bungalow":            "res://assets/audio/bgm/vol5_ambient.ogg",          # id is elicia_bungalow (was dead key "anya_bungalow")
	"roberts_house":              "res://assets/audio/bgm/vol5_ambient.ogg",
	"ember_ash_office":           "res://assets/audio/bgm/vol5_ambient.ogg",
	"lacombe_service_garage":     "res://assets/audio/bgm/vol5_warehouse_drone.ogg",
	"the_hierophant_circuit":     "res://assets/audio/bgm/vol5_cicadas_dusk.ogg",   # id carries the "the_" (was dead key "hierophant_circuit")
	"roadside_chapel":            "res://assets/audio/bgm/vol5_cicadas_dusk.ogg",
	# Wave-2 · reuses the four available Vol5 tracks by tonal fit.
	# Later polish can source per-location tracks; these are honest
	# starting points that beat silence.
	"carnival_lot":               "res://assets/audio/bgm/vol5_cicadas_dusk.ogg",
	"asylum_ward_c":              "res://assets/audio/bgm/vol5_warehouse_drone.ogg",
	"wgur_transmitter_shack":     "res://assets/audio/bgm/vol5_warehouse_drone.ogg",
	"bayou_lighthouse":           "res://assets/audio/bgm/vol5_cicadas_dusk.ogg",
	"courthouse_chamber":         "res://assets/audio/bgm/vol5_warehouse_drone.ogg",
	"mixing_glass":               "res://assets/audio/bgm/vol5_ambient.ogg",
	"le_roulant_casino":          "res://assets/audio/bgm/vol5_ambient.ogg",
	"simon_apartment":            "res://assets/audio/bgm/vol5_ambient.ogg",
	"daigles_roadhouse":          "res://assets/audio/bgm/vol5_ambient.ogg",
	"christian_ice_co":           "res://assets/audio/bgm/vol5_warehouse_drone.ogg",
	"static_drive_in":            "res://assets/audio/bgm/vol5_cicadas_dusk.ogg",
	"solenade_garden":            "res://assets/audio/bgm/vol5_cicadas_dusk.ogg",
	"parish_cemetery":            "res://assets/audio/bgm/vol5_cicadas_dusk.ogg",
	"frog_knows_best":            "res://assets/audio/bgm/vol5_riverboat_drone.ogg",
}
# The twelve `gauntlet_*.ogg` fallback paths that used to live here
# were deleted 2026-09-11: not one of them ever existed on disk, and
# every key below is covered by an SFXBank preset that does, so the
# table was unreachable code pointing at twelve phantom files. If a
# key ever loses its bank preset the right fix is to author the
# preset, not to re-add a path to a file nobody made.

# The scenario's OWN bed, by arcana × difficulty (2026-09-11). The
# catalog has carried these fifteen since the music-slot pass —
# "Tarot Gauntlet · Empress · hard-mode B-side. 11:14 PM, late
# February. The river has ice in it for the first time in a decade" —
# with no files and no caller, so every board played the location
# drone instead. Difficulty here is a TIME OF DAY: easy is afternoon
# light, medium the working evening, hard the small hours. Falls
# through to _BGM_BY_LOCATION for the other seventeen arcana.
const _BGM_BY_SCENARIO := {
	"magician:easy":     "res://assets/audio/bgm/vol5_sinking_feeling.wav",
	"magician:medium":   "res://assets/audio/bgm/vol5_watch_party.wav",
	"magician:hard":     "res://assets/audio/bgm/vol5_blow_out_the_candles.wav",
	"priestess:easy":    "res://assets/audio/bgm/vol5_cicada_session.wav",
	"priestess:medium":  "res://assets/audio/bgm/vol5_long_quiet.wav",
	"priestess:hard":    "res://assets/audio/bgm/vol5_tape_witness.wav",
	"empress:easy":      "res://assets/audio/bgm/vol5_static_bloom.wav",
	"empress:medium":    "res://assets/audio/bgm/vol5_harvest_dinner.wav",
	"empress:hard":      "res://assets/audio/bgm/vol5_ice_in_the_river.wav",
	"emperor:easy":      "res://assets/audio/bgm/vol5_docket.wav",
	"emperor:medium":    "res://assets/audio/bgm/vol5_first_session.wav",
	"emperor:hard":      "res://assets/audio/bgm/vol5_appeal.wav",
	"hierophant:easy":   "res://assets/audio/bgm/vol5_green_phosphor.wav",
	"hierophant:medium": "res://assets/audio/bgm/vol5_long_signal.wav",
	"hierophant:hard":   "res://assets/audio/bgm/vol5_broadcast_night.wav",
}


# The ending stings (2026-09-11). A run ends on a win screen or on a
# named Finale and neither played anything but a one-shot SFX, even
# though the catalog had carried "THE LEAP (won)", "TWENTY-FOUR HOURS
# (reversed)" and thirteen named finale stingers since the music-slot
# pass. `_FINALE_STING` is keyed by the finale ids that are actually in
# `<arcana>/finale.json`; anything unmapped falls back to the shared
# loss sting, so all 22 arcana end on music.
const _STING_WIN  := "res://assets/audio/bgm/vol5_gauntlet_win.wav"
const _STING_LOSS := "res://assets/audio/bgm/vol5_gauntlet_loss.wav"
const _FINALE_STING := {
	# magician/finale.json
	"the_steamboat_sails":        "res://assets/audio/bgm/vol5_finale_steamboat_sails.wav",
	"the_river_takes_the_bank":   "res://assets/audio/bgm/vol5_finale_river_takes_bank.wav",
	"the_maker_breaks":           "res://assets/audio/bgm/vol5_finale_maker_breaks.wav",
	"the_maker_forgets_the_make": "res://assets/audio/bgm/vol5_finale_maker_forgets.wav",
	"the_room_walked_out":        "res://assets/audio/bgm/vol5_finale_room_walked_out.wav",
	"shift_ends_behind":          "res://assets/audio/bgm/vol5_finale_shift_ends.wav",
	"inertia_max":                "res://assets/audio/bgm/vol5_finale_inertia_fallback.wav",
	# priestess/finale.json
	"the_choose_your_own_didnt_render":
		"res://assets/audio/bgm/vol5_priestess_finale_session_empty.wav",
	"the_pomegranate_hour_returned":
		"res://assets/audio/bgm/vol5_priestess_finale_listener_breaks.wav",
	"the_audience_stopped_waiting":
		"res://assets/audio/bgm/vol5_priestess_finale_walked_out.wav",
	"the_night_ran_out":
		"res://assets/audio/bgm/vol5_priestess_finale_shift_ends.wav",
}


func _audio_ending(finale_id: String, won: bool) -> void:
	if Engine.get_main_loop() == null:
		return
	var path: String = _STING_WIN if won else _STING_LOSS
	if not won:
		path = String(_FINALE_STING.get(finale_id, _STING_LOSS))
	# Hard, non-looping: the ending screen owns the room, and the
	# chapter/jukebox rotation picks up again when the sting ends.
	AudioMgr.request_scene_bgm(path, false)


func _audio_play_bgm() -> void:
	var difficulty: String = String(_setup.get("difficulty", ""))
	var scen_key: String = _arcana_id + ":" + difficulty
	var bgm: String = String(_BGM_BY_SCENARIO.get(scen_key, ""))
	if bgm == "":
		bgm = String(_BGM_BY_LOCATION.get(_location_id, ""))
	if bgm != "" and Engine.get_main_loop() != null:
		AudioMgr.request_scene_bgm(bgm)

# Preferred SFXBank preset for each _audio_sfx key. If the preset
# is present in SFXBank.PRESET_MAP the bank plays it (overlapping,
# pooled, respects Settings.sfx_vol). This is now the ONLY path —
# the twelve-entry file fallback it used to fall through to pointed
# at twelve .ogg files that were never made. Every key here must
# name a preset SFXBank actually has; audio_reference_audit.py
# checks that.
const _SFX_BANK_KEYS := {
	"card_play":       "card_place",
	"visitor_arrive":  "visitor_arrive",
	"visitor_claimed": "lore_token_reveal",
	"item_pickup":     "pickup",
	"gravity_draw":    "card_flip",
	"win":             "win_chord",
	"loss":            "loss_thud",
	"lore_token":      "lore_token_reveal",
	"bundle":          "hand_deal",
	"visitor_connect": "visitor_arrive",
	# dice_roll and bell_tone had NO bank mapping and their .ogg
	# fallbacks never existed — "ring the BELL" (a player verb)
	# played silence. Mapped to authored presets.
	"dice_roll":       "hand_deal",
	"bell_tone":       "harbor_bell",
}


func _audio_sfx(key: String) -> void:
	var bank := get_node_or_null("/root/SFXBank")
	if bank and _SFX_BANK_KEYS.has(key):
		var preset: String = String(_SFX_BANK_KEYS[key])
		if bank.has_preset(preset):
			bank.play(preset, 0.75)
			return
	# No file fallback any more — see the note above _SFX_BANK_KEYS.
	push_warning("[gauntlet] no SFXBank preset for '%s'" % key)


# ── Animation + game-feel helpers ────────────────────────────────────
# Small reusable polish primitives so every state change gets visible
# audio + visual feedback. Cheap to call; safe if a target is null.

# Pulse a label's color toward `flash` and back. Used on stat changes
# (time / inertia / sanity) so the player SEES what a card did, not
# just reads it in the log.
func _pulse_label(lbl: Label, flash: Color, dur: float = 0.55) -> void:
	if lbl == null:
		return
	# Sample the effective color BEFORE applying the flash override.
	# get_theme_color returns the resolved color (override or theme),
	# avoiding the get_theme_color_override API which doesn't exist in
	# all Godot 4.x versions.
	var original: Color = lbl.get_theme_color("font_color", "Label")
	lbl.add_theme_color_override("font_color", flash)
	var t := create_tween()
	t.tween_property(lbl, "theme_override_colors/font_color", original, dur).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


# Tween a Control's position. No-op if already at the target.
func _tween_node_to(node: Control, target: Vector2, dur: float = 0.30) -> void:
	if node == null:
		return
	if node.position.distance_to(target) < 0.5:
		node.position = target
		return
	var t := create_tween()
	t.tween_property(node, "position", target, dur).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)


# Brief overlay toast near the top of the screen — fades in then out.
# Used for milestone awards (BUNDLE in hand, LEAP unlocked, visitor
# connected, lore token gained, item picked up).
var _toast_live: int = 0


func _show_toast(text: String, accent_hex: String = "#c8a268") -> void:
	if not bool(_FPC_SCRIPT.hud_visible):
		return   # F4 is hiding the HUD for a clean picture
	var view: Vector2 = get_viewport_rect().size
	var pop := PanelContainer.new()
	pop.add_theme_stylebox_override("panel", _make_panel_style())
	pop.z_index = 200
	pop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(pop)
	var rt := RichTextLabel.new()
	rt.bbcode_enabled = true
	rt.fit_content = true
	# No wrapping: inside a PanelContainer nobody sized, a wrapping
	# RichTextLabel collapsed to zero width and every toast in the game
	# drew as a one-letter-wide column down the middle of the screen
	# (the stray vertical line in the 2026-12-20 play-test shots).
	rt.autowrap_mode = TextServer.AUTOWRAP_OFF
	rt.scroll_active = false
	rt.add_theme_color_override("default_color", Color(0.92, 0.88, 0.78))
	rt.add_theme_font_size_override("normal_font_size", 14)
	rt.text = "[color=%s]✦[/color]  %s" % [accent_hex, text]
	pop.add_child(rt)
	# Toasts that land together stack downward instead of drawing over
	# each other, and sit below the tutorial tip when it's up.
	var slot: int = _toast_live
	_toast_live += 1
	pop.tree_exiting.connect(func() -> void: _toast_live = maxi(0, _toast_live - 1))
	await get_tree().process_frame
	if not is_instance_valid(pop):
		return
	# Under the phase banner (y 50); the coach lives bottom-left now,
	# so the lane is always clear.
	var top_y: float = 88.0
	pop.position = Vector2((view.x - pop.size.x) * 0.5, top_y + float(slot % 4) * (pop.size.y + 6.0))
	pop.modulate = Color(1, 1, 1, 0)
	var t := create_tween()
	t.tween_property(pop, "modulate:a", 1.0, 0.18).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	t.tween_interval(2.0)
	t.tween_property(pop, "modulate:a", 0.0, 0.45).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	t.tween_callback(pop.queue_free)


# Brief scale pulse — pump a button up to 1.10x and back. Used on
# card play so the click registers visually.
func _pulse_button(btn: BaseButton) -> void:
	if btn == null:
		return
	btn.pivot_offset = btn.size * 0.5
	var t := create_tween()
	t.tween_property(btn, "scale", Vector2(1.10, 1.10), 0.08).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	t.tween_property(btn, "scale", Vector2(1.0, 1.0), 0.16).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)


# Hover scale — bound to a button's mouse_entered/exited signals so
# hand and tableau cards lift slightly under the cursor.
func _hover_scale(btn: BaseButton, up: bool) -> void:
	if btn == null:
		return
	btn.pivot_offset = btn.size * 0.5
	var t := create_tween()
	t.tween_property(btn, "scale", Vector2(1.06, 1.06) if up else Vector2(1.0, 1.0), 0.10).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


# ── Art loading helpers ─────────────────────────────────────────────
# All gauntlet art lives under res://assets/gallery/... at the paths
# the gauntlet_studio.html tool writes. _load_texture_silent returns
# null if the file isn't there (so missing art doesn't crash or spam
# red errors — the renderer falls back to text).

func _load_texture_silent(path: String) -> Texture2D:
	if path == "":
		return null
	if not path.begins_with("res://"):
		path = "res://" + path
	if not ResourceLoader.exists(path):
		return null
	var t := ResourceLoader.load(path) as Texture2D
	return t

func _art_path_card(cid: String) -> String:
	# Framework cards (shared across every arcana) live at
	#   assets/gallery/cards/framework_<id>.png
	# Arcana-unique cards at:
	#   assets/gallery/cards/<arcana>_<id>.png
	# Framework cards in _action_cards always have a "double_success"
	# field; arcana cards use the "effects" key instead.
	var card: Dictionary = _action_cards.get(cid, {})
	if card.has("double_success") or card.has("passive_effect"):
		return "res://assets/gallery/cards/framework_" + cid + ".png"
	return "res://assets/gallery/cards/" + _arcana_id + "_" + cid + ".png"

func _art_path_gravity(cid: String) -> String:
	return "res://assets/gallery/cards/" + _arcana_id + "_gravity_" + cid + ".png"

func _art_path_item(item_id: String) -> String:
	return "res://assets/gallery/items/" + _arcana_id + "_" + item_id + ".png"

func _art_path_visitor_face(vid: String) -> String:
	return "res://assets/gallery/" + vid + "_face.png"

# Every arcana visitor gets a face. A hand-painted PNG override
# (assets/gallery/<vid>_face.png) wins; otherwise a DETERMINISTIC
# procedural bust keyed on the visitor's authored accent + mood, so
# all ~131 visitors read as people, not "(no portrait art yet)".
# Deterministic by vid → the same visitor always wears the same face.
const _VISITOR_BUST := preload("res://scripts/vn/VnBustPortrait.gd")
func _visitor_face_texture(vid: String) -> Texture2D:
	var vdef: Dictionary = _visitors_def.get(vid, {})
	var png: Texture2D = _load_texture_silent(_art_path_visitor_face(vid))
	if png != null:
		# the VN's order: a character's 3D model comes before any 2D art
		# (CharLayer PRIORITY 1); the painted face shows until it renders
		if not bool(vdef.get("stationary", false)):
			var p3png: Texture2D = _portraits().texture_for(vid, vdef, png)
			if p3png != null:
				return p3png
		return png
	var accent: Color = Color(String(vdef.get("accent", "#c8a268")))
	# A thing (a letter, a dish, a phone on the bar) wears a card face,
	# not a human bust.
	if bool(vdef.get("stationary", false)):
		return _object_card_icon(vid, accent)
	var mood: String = String(vdef.get("mood", "neutral"))
	var bust: Texture2D = _VISITOR_BUST.texture(vid, mood, accent, "open", _derive_visitor_look(vid, vdef))
	# (2026-12-23) the visual novel's 3D face when the character has a
	# model: the VN's Portrait3D renders it once, into this same texture
	var p3: Texture2D = _portraits().texture_for(vid, vdef, bust)
	return p3 if p3 != null else bust


const _PORTRAITS_SCRIPT := preload("res://scenes/games/GauntletPortraits.gd")
const _SLOTS_SCRIPT := preload("res://scenes/games/GauntletCastSlots.gd")
var _fp_slots: Control = null
func _fp_slots_node() -> Control:
	if _fp_slots == null or not is_instance_valid(_fp_slots) or _fp_slots.get_parent() != _board_content:
		_fp_slots = _SLOTS_SCRIPT.new()
		_fp_slots.name = "fp_cast_slots"
		_board_content.add_child(_fp_slots)
	return _fp_slots
var _portraits_node: Node = null
func _portraits() -> Node:
	if _portraits_node == null or not is_instance_valid(_portraits_node):
		_portraits_node = _PORTRAITS_SCRIPT.new()
		_portraits_node.name = "gauntlet_portraits"
		add_child(_portraits_node)
	return _portraits_node


# A small upright card in the visitor's accent colour with a diamond pip:
# the icon for stationary visitors in the visitor list, the arrival
# popup and the card view.
var _object_icon_cache: Dictionary = {}
func _object_card_icon(vid: String, accent: Color) -> Texture2D:
	if _object_icon_cache.has(vid):
		return _object_icon_cache[vid]
	var n: int = 96
	var img := Image.create(n, n, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var w: int = 62
	var h: int = 88
	var x0: int = (n - w) / 2
	var y0: int = (n - h) / 2
	var face := Color(0.09, 0.08, 0.10)
	var inner := accent.darkened(0.55)
	for y in range(y0, y0 + h):
		for x in range(x0, x0 + w):
			var dx: int = mini(x - x0, x0 + w - 1 - x)
			var dy: int = mini(y - y0, y0 + h - 1 - y)
			# Rounded corners: skip the outer pixels of each corner.
			if dx + dy < 3:
				continue
			var c: Color = face
			if dx < 3 or dy < 3:
				c = accent
			elif dx == 6 or dy == 6:
				c = inner
			img.set_pixel(x, y, c)
	# The pip: a filled diamond in the middle.
	var cx: int = n / 2
	var cy: int = n / 2
	var r: int = 16
	for y in range(cy - r, cy + r + 1):
		for x in range(cx - r, cx + r + 1):
			var d: int = absi(x - cx) + absi(y - cy)
			if d <= r:
				img.set_pixel(x, y, accent if d < r - 2 else accent.lightened(0.35))
	var tex := ImageTexture.create_from_image(img)
	_object_icon_cache[vid] = tex
	return tex


# Curated bespoke faces for the marquee RECURRING cast (the D'Ambrosio
# riverboat crew, the Houston office, Ward C, the Roberts orbit, and
# the cross-Oneironautics regulars). Grounded in each character's canon
# — age, role, and stated background. Keyed by visitor id; character
# variants across scenarios share a look so a face stays the same
# person from arcana to arcana. Palette: skin_tone 0 dark→6 fair,
# hair_color 0 black·5 grey·7 blond, hair_style per VnBustPortrait.
const _VISITOR_LOOKS := {
	# ── D'Ambrosio riverboat (Graustark) ──
	"dante_phone":         {"age": "elder", "hair_style": 11, "hair_color": 5, "skin_tone": 4, "collar": "shirt"},
	"dante_at_the_helm":   {"age": "elder", "hair_style": 11, "hair_color": 5, "skin_tone": 4, "collar": "shirt"},
	"sammy_at_the_bar":    {"age": "elder", "hair_style": 0, "hair_color": 5, "skin_tone": 3, "collar": "shirt"},
	"sammy_for_dante":     {"age": "elder", "hair_style": 0, "hair_color": 5, "skin_tone": 3, "collar": "shirt"},
	"sammy_phone":         {"age": "elder", "hair_style": 0, "hair_color": 5, "skin_tone": 3, "collar": "shirt"},
	"hector_at_the_pass":  {"hair_style": 0, "hair_color": 0, "skin_tone": 2, "beard": true, "collar": "tee"},
	"hector_for_dante":    {"hair_style": 0, "hair_color": 0, "skin_tone": 2, "beard": true, "collar": "tee"},
	"hector_the_cook":     {"hair_style": 0, "hair_color": 0, "skin_tone": 2, "beard": true, "collar": "tee"},
	"gloria_at_the_floor": {"hair_style": 10, "hair_color": 1, "skin_tone": 3, "earrings": true, "collar": "shirt"},
	"gloria_reyes":        {"hair_style": 10, "hair_color": 1, "skin_tone": 3, "earrings": true, "collar": "shirt"},
	"nicola_for_dante":    {"hair_style": 6, "hair_color": 2, "skin_tone": 5, "earrings": true, "collar": "shirt"},
	"nicola":              {"hair_style": 6, "hair_color": 2, "skin_tone": 5, "earrings": true, "collar": "shirt"},
	"alberto_phone":            {"hair_style": 1, "hair_color": 1, "skin_tone": 3, "collar": "shirt"},
	"alberto_for_dante":        {"hair_style": 1, "hair_color": 1, "skin_tone": 3, "collar": "shirt"},
	"alberto_passing_through":  {"hair_style": 1, "hair_color": 1, "skin_tone": 3, "collar": "shirt"},
	"alberto":                  {"hair_style": 1, "hair_color": 1, "skin_tone": 3, "collar": "shirt"},
	"the_bus_kid":         {"hair_style": 0, "hair_color": 0, "skin_tone": 2, "collar": "tee"},
	"bus_kid":             {"hair_style": 0, "hair_color": 0, "skin_tone": 2, "collar": "tee"},
	"dean_at_table_14_for_dante": {"hair_style": 11, "hair_color": 1, "skin_tone": 4, "glasses": "regular", "collar": "shirt"},
	"q_paul":                   {"hair_style": 11, "hair_color": 1, "skin_tone": 4, "collar": "shirt"},
	"paul_at_table_17_for_dante": {"hair_style": 11, "hair_color": 1, "skin_tone": 4, "collar": "shirt"},
	"the_driver":          {"age": "elder", "hair_style": 0, "hair_color": 5, "skin_tone": 3, "glasses": "regular", "collar": "shirt"},
	# ── Houston office / Ember & Ash ──
	"jimmy_daigle":        {"hair_style": 5, "hair_color": 2, "skin_tone": 3, "beard": true, "collar": "tee"},
	"jimmy_at_the_steps":  {"hair_style": 5, "hair_color": 2, "skin_tone": 3, "beard": true, "collar": "tee"},
	"the_foreman":         {"hair_style": 5, "hair_color": 4, "skin_tone": 4, "beard": true, "collar": "tee"},
	"lila_bao":            {"hair_style": 7, "hair_color": 0, "skin_tone": 4, "collar": "tee"},
	"the_older_man_in_charcoal": {"age": "elder", "hair_style": 11, "hair_color": 5, "skin_tone": 4, "collar": "shirt"},
	# ── Ward C (Death) ──
	"pearl_at_the_station":    {"hair_style": 10, "hair_color": 2, "skin_tone": 3, "collar": "shirt"},
	"the_attending_dr_savoy":  {"age": "elder", "hair_style": 0, "hair_color": 5, "skin_tone": 4, "beard": true, "glasses": "regular", "collar": "shirt"},
	"the_family_in_the_hall":  {"hair_style": 6, "hair_color": 1, "skin_tone": 4, "collar": "v"},
	# ── Roberts orbit (Lovers) ──
	"philip_roberts":          {"hair_style": 0, "hair_color": 2, "skin_tone": 4, "beard": true, "collar": "tee"},
	"philip_phone_priestess":  {"hair_style": 0, "hair_color": 2, "skin_tone": 4, "beard": true, "collar": "tee"},
	"the_boy_with_the_envelope": {"hair_style": 0, "hair_color": 3, "skin_tone": 5, "beard": false, "freckles": true},
	"mrs_theriot":             {"age": "elder", "hair_style": 10, "hair_color": 5, "skin_tone": 5, "glasses": "regular", "earrings": true},
	"mackenzies_sister":       {"hair_style": 2, "hair_color": 2, "skin_tone": 4, "collar": "v"},
	# ── cross-Oneironautics regulars ──
	"frasier":             {"hair_style": 3, "hair_color": 0, "skin_tone": 1, "beard": false},
	"frasier_as_regular":  {"hair_style": 3, "hair_color": 0, "skin_tone": 1, "beard": false},
	"ft_veil_comment":     {"hair_style": 3, "hair_color": 0, "skin_tone": 1, "beard": false},
	"john_email":          {"hair_style": 1, "hair_color": 0, "skin_tone": 5, "beard": false, "collar": "shirt"},
	"anya_on_screen":      {"hair_style": 6, "hair_color": 1, "skin_tone": 5, "earrings": true},
	"anya_text":           {"hair_style": 6, "hair_color": 1, "skin_tone": 5, "earrings": true},
	"anya_recording":      {"hair_style": 6, "hair_color": 1, "skin_tone": 5, "earrings": true},
	"mackenzie":               {"hair_style": 2, "hair_color": 3, "skin_tone": 5, "glasses": "regular"},
	"mackenzie_in_person":     {"hair_style": 2, "hair_color": 3, "skin_tone": 5, "glasses": "regular"},
	"mackenzie_remote":        {"hair_style": 2, "hair_color": 3, "skin_tone": 5, "glasses": "regular"},
	"mackenzie_texts_priestess": {"hair_style": 2, "hair_color": 3, "skin_tone": 5, "glasses": "regular"},
	"the_superfan":        {"hair_style": 6, "hair_color": 2, "skin_tone": 4, "glasses": "round", "freckles": true},
	"the_critic":          {"hair_style": 1, "hair_color": 4, "skin_tone": 5, "glasses": "regular", "collar": "shirt"},
	"elicia":              {"hair_style": 6, "hair_color": 1, "skin_tone": 4, "earrings": true},
	"elicia_phone":        {"hair_style": 2, "hair_color": 6, "skin_tone": 5, "earrings": true},
	"maya_kid":            {"hair_style": 6, "hair_color": 3, "skin_tone": 5, "beard": false, "freckles": true},
	"maya_age_7":          {"hair_style": 6, "hair_color": 3, "skin_tone": 5, "beard": false, "freckles": true},
	"john_as_regular":     {"hair_style": 1, "hair_color": 0, "skin_tone": 5, "beard": false, "collar": "shirt"},
	"john_frank":          {"hair_style": 1, "hair_color": 0, "skin_tone": 5, "beard": false, "collar": "shirt"},
	# ── Antonio D'Ambrosio (the younger son / heir) ──
	"antonio_first_sunday":  {"hair_style": 1, "hair_color": 1, "skin_tone": 4, "collar": "shirt"},
	"antonio_phone_brief":   {"hair_style": 1, "hair_color": 1, "skin_tone": 4, "collar": "shirt"},
	"antonio_phone_for_paul":{"hair_style": 1, "hair_color": 1, "skin_tone": 4, "collar": "shirt"},
	"dean_at_table_14":      {"hair_style": 11, "hair_color": 1, "skin_tone": 4, "glasses": "regular", "collar": "shirt"},
	"quentin_paul_phone":    {"hair_style": 11, "hair_color": 1, "skin_tone": 4, "collar": "shirt"},
	"mrs_karras":            {"age": "elder", "hair_style": 10, "hair_color": 5, "skin_tone": 4, "glasses": "regular", "earrings": true},
	# ── Daigle's roadhouse (Devil) ──
	"lou_behind_the_bar":    {"age": "elder", "hair_style": 0, "hair_color": 5, "skin_tone": 4, "beard": true, "collar": "shirt"},
	"the_one_who_got_out":   {"hair_style": 6, "hair_color": 3, "skin_tone": 5},
	# ── Simon's apartment (Hanged Man) ──
	"the_landlord":          {"age": "elder", "hair_style": 4, "hair_color": 5, "skin_tone": 5, "collar": "shirt"},
	"the_neighbor_below":    {"age": "elder", "hair_style": 10, "hair_color": 5, "skin_tone": 4, "earrings": true},
	# ── Bayou lighthouse (Hermit) ──
	"the_predecessor":       {"age": "elder", "hair_style": 4, "hair_color": 5, "skin_tone": 4, "beard": true, "collar": "shirt"},
	"jules_in_a_skiff":      {"age": "elder", "hair_style": 5, "hair_color": 5, "skin_tone": 3, "beard": true, "collar": "tee"},
	# ── Parish cemetery (Judgement) ──
	"sister_beatrice_at_the_lectern": {"hair_style": 10, "hair_color": 1, "skin_tone": 4, "collar": "shirt"},
	"the_caretaker_with_lantern":     {"age": "elder", "hair_style": 0, "hair_color": 5, "skin_tone": 3, "beard": true, "collar": "tee"},
	"the_widow_at_the_mausoleum":     {"age": "elder", "hair_style": 10, "hair_color": 5, "skin_tone": 3, "glasses": "regular", "earrings": true},
	"the_child_with_a_rosary":        {"hair_style": 6, "hair_color": 1, "skin_tone": 4, "freckles": true},
	# ── Courthouse (Justice) ──
	"erica_on_the_bench":    {"hair_style": 10, "hair_color": 1, "skin_tone": 4, "collar": "shirt"},
	"tessier_counsel":       {"hair_style": 11, "hair_color": 2, "skin_tone": 5, "glasses": "regular", "collar": "shirt"},
	"the_court_clerk":       {"age": "elder", "hair_style": 0, "hair_color": 5, "skin_tone": 4, "glasses": "regular", "collar": "shirt"},
	"the_witness_avant":     {"age": "elder", "hair_style": 0, "hair_color": 5, "skin_tone": 4, "collar": "tee"},
	# ── Static Drive-In (Moon) ──
	"the_projectionist_at_the_booth": {"hair_style": 2, "hair_color": 2, "skin_tone": 4, "beard": true, "collar": "tee"},
	"the_kid_alone_in_row_three":     {"hair_style": 0, "hair_color": 1, "skin_tone": 4, "freckles": true},
	# ── Christian Ice (Star) ──
	"the_other_shift_leaving":        {"age": "elder", "hair_style": 0, "hair_color": 5, "skin_tone": 3, "beard": true, "collar": "tee"},
	"mr_couvillon_at_six_fourteen":   {"age": "elder", "hair_style": 4, "hair_color": 5, "skin_tone": 4, "collar": "shirt"},
	"the_kid_at_the_glass":           {"hair_style": 0, "hair_color": 3, "skin_tone": 5, "freckles": true},
	# ── the diner (Fool) — line staff ──
	"dawn_cook":            {"hair_style": 0, "hair_color": 2, "skin_tone": 4, "collar": "tee"},
	"line_cook":            {"hair_style": 8, "hair_color": 1, "skin_tone": 3, "collar": "tee"},
	# ── Elicia's party (Magician) ──
	"the_drifter":          {"hair_style": 2, "hair_color": 1, "skin_tone": 4, "beard": true, "collar": "tee"},
	"the_birdwatcher":      {"hair_style": 7, "hair_color": 2, "skin_tone": 4, "glasses": "regular"},
	"the_college_friend":   {"hair_style": 1, "hair_color": 2, "skin_tone": 5, "collar": "shirt"},
	"drunk_uncle":          {"age": "elder", "hair_style": 4, "hair_color": 5, "skin_tone": 5, "beard": true, "collar": "v"},
	# ── the carnival lot (Strength) ──
	"the_auctioneer":       {"hair_style": 11, "hair_color": 2, "skin_tone": 4, "collar": "shirt"},
	"miss_lavergne_kid":    {"hair_style": 0, "hair_color": 3, "skin_tone": 4, "freckles": true},
	"old_pell":             {"age": "elder", "hair_style": 4, "hair_color": 5, "skin_tone": 4, "beard": true, "collar": "v"},
	# ── Solenade garden (Sun) ──
	"a_grandfather_with_a_newspaper": {"age": "elder", "hair_style": 4, "hair_color": 5, "skin_tone": 4, "glasses": "regular", "collar": "shirt"},
	"the_groundskeeper_mr_bouchon":   {"hair_style": 0, "hair_color": 2, "skin_tone": 3, "beard": true, "collar": "tee"},
	# ── the Mixing Glass (Temperance) ──
	"maddie_behind_the_stick":  {"hair_style": 7, "hair_color": 2, "skin_tone": 4, "collar": "tee"},
	"the_regular_at_the_w_stool":{"hair_style": 0, "hair_color": 4, "skin_tone": 5, "collar": "shirt"},
	"the_owner_closing_out":    {"hair_style": 1, "hair_color": 2, "skin_tone": 4, "collar": "shirt"},
	# ── WGUR tower (Tower) ──
	"jules_the_intern_asleep":  {"hair_style": 0, "hair_color": 2, "skin_tone": 5, "freckles": true},
	"the_other_engineer_rashid":{"hair_style": 8, "hair_color": 0, "skin_tone": 1, "beard": true, "collar": "shirt"},
	# ── Le Roulant casino (Wheel) ──
	"maddox_in_the_pit":    {"hair_style": 11, "hair_color": 1, "skin_tone": 4, "collar": "shirt"},
	"the_regular_at_the_table": {"age": "elder", "hair_style": 4, "hair_color": 5, "skin_tone": 5, "glasses": "regular", "collar": "shirt"},
	"the_inspector":        {"hair_style": 0, "hair_color": 2, "skin_tone": 5, "glasses": "regular", "collar": "shirt"},
	"your_brother_calling": {"hair_style": 1, "hair_color": 2, "skin_tone": 4, "collar": "shirt"},
	# ── Frog Knows Best (World) ──
	"the_morning_customer": {"age": "elder", "hair_style": 5, "hair_color": 5, "skin_tone": 4, "beard": true, "collar": "tee"},
	"lily_with_the_jar":    {"hair_style": 6, "hair_color": 3, "skin_tone": 4, "freckles": true},
	"uncle_em_on_the_phone":{"age": "elder", "hair_style": 4, "hair_color": 5, "skin_tone": 4, "collar": "v"},
}


# Turn a visitor's authored name + lore into portrait features the bust
# can draw, so the face matches the fiction (an "older man" goes grey,
# a "Dr" wears a collar) instead of a pure hash roll. Reads only
# EXPLICIT appearance/role words — no identity guessing. An authored
# `look` dict on the def wins over every derived hint.
func _derive_visitor_look(vid: String, vdef: Dictionary) -> Dictionary:
	var look: Dictionary = {}
	var nm: String = String(vdef.get("name", "")).to_lower()
	var t: String = (nm + " " + String(vdef.get("lore_text", ""))).to_lower()
	# AGE from the NAME only (the subject's own descriptor) with a youth
	# guard — lore often describes OTHER people (a child's grandmother),
	# which would wrongly age the subject.
	# youth OR a relative-age phrase ("older brother" = relative, not old)
	var youth: bool = ("child" in nm) or ("boy" in nm) or ("girl" in nm) \
			or (" kid" in nm) or ("young" in nm) or ("teen" in nm) \
			or ("daughter" in nm) or (" son" in nm) or ("baby" in nm) or ("infant" in nm) \
			or ("older brother" in nm) or ("older sister" in nm) or ("older sibling" in nm)
	if not youth and (("older" in nm) or ("elderly" in nm) or ("old man" in nm) \
			or ("old woman" in nm) or ("grandmother" in nm) or ("grandfather" in nm) \
			or ("grandpa" in nm) or ("grandma" in nm) or ("patriarch" in nm) \
			or ("matriarch" in nm) or ("the widow" in nm)):
		look["age"] = "elder"
	if ("beard" in t) or ("bearded" in t) or ("goatee" in t) or ("mustache" in t) \
			or ("moustache" in t) or ("whiskers" in t) or ("stubble" in t):
		look["beard"] = true
	if ("round glasses" in t) or ("round spectacles" in t):
		look["glasses"] = "round"
	elif ("glasses" in t) or ("spectacles" in t) or ("bifocals" in t):
		look["glasses"] = "regular"
	if ("lawyer" in t) or ("suit" in t) or ("attorney" in t) or ("banker" in t) \
			or ("attending" in t) or ("dr " in t) or ("doctor" in t) or ("reverend" in t) \
			or ("detective" in t) or (" rn" in t) or ("nurse" in t) or ("officer" in t):
		look["collar"] = "shirt"
	# Curated bespoke face for the marquee cast wins over derivation.
	var curated: Dictionary = _VISITOR_LOOKS.get(vid, {})
	for ck in curated:
		look[String(ck)] = curated[ck]
	# An authored `look` on the def itself wins over everything.
	var authored: Variant = vdef.get("look", null)
	if authored is Dictionary:
		for k in authored:
			look[String(k)] = (authored as Dictionary)[k]
	return look

func _art_path_board() -> String:
	return "res://assets/gallery/locations/" + _location_id + "_gauntlet_board.png"

# 1st-person view art for a single space, e.g.
# `assets/gallery/locations/dambrosios_fp_counter.png`. Used by
# `_render_fp` when the player is at that space in normal (non-
# fullscreen) mode. Fullscreen toggles to the top-down map.
func _art_path_fp(space_id: String) -> String:
	return "res://assets/gallery/locations/" + _location_id + "_fp_" + space_id + ".png"

func _art_path_meeple(id: String) -> String:
	return "res://assets/gallery/meeples/" + id + ".png"


# ── Data loading ─────────────────────────────────────────────────────

func _load_json(path: String, optional: bool = false) -> Dictionary:
	if not FileAccess.file_exists(path):
		# An optional file (threats.json: most arcana have none) is
		# simply absent; only a required one is an error.
		if not optional:
			push_error("Gauntlet: missing data file: " + path)
		return {}
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return {}
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		push_error("Gauntlet: bad JSON shape in " + path)
		return {}
	return parsed


func _load_data() -> void:
	var arc_root := DATA_ROOT + _arcana_id + "/"
	print("[Gauntlet] loading data from %s (scenario %s)" % [arc_root, _scenario_id])
	# Per-scenario setup file: setup_<scenario_id>.json
	_setup           = _load_json(arc_root + ("" if _scenario_id.begins_with("cameo_") else "setup_") + _scenario_id + ".json")
	# Per-scenario gravity deck if present, else the default deck.
	# Scenario-specific decks carry their own atmospheric cards
	# (lunch chaos, evening fullness) on top of the shared base.
	var scenario_deck_path: String = arc_root + "gravity_deck_" + _scenario_id + ".json"
	if ResourceLoader.exists(scenario_deck_path):
		_gravity_deck_def = _load_json(scenario_deck_path)
	else:
		_gravity_deck_def = _load_json(arc_root + "gravity_deck.json")
	_finale_def      = _load_json(arc_root + "finale.json")
	_die             = _load_json(arc_root + "die.json")
	# Merge core + arcana-unique action cards into a flat dict by id
	var core_deck := _load_json(FRAMEWORK_CORE)
	var arc_deck  := _load_json(arc_root + "action_cards.json")
	# Player cards are UNIVERSAL by default. They travel with the
	# HAND from location to location. Cards that need specific
	# spaces (CLEAN works anywhere; ADDRESS THE BBS needs the
	# "register") self-gate via their `requires` clause —
	# they're loaded everywhere but only playable where the named
	# space exists.
	#
	# Exception: a card may declare `available_in_locations: [...]`
	# to be loaded ONLY at those locations. Use sparingly — only
	# for cards that genuinely don't translate to other rooms
	# (e.g. a future Hierophant card whose verb is meaningless
	# outside a church). Most cards shouldn't need this.
	for c: Dictionary in core_deck.get("cards", []):
		_action_cards[c["id"]] = c
	for c: Dictionary in arc_deck.get("cards", []):
		var locs: Array = c.get("available_in_locations", [])
		if not locs.is_empty() and not (_location_id in locs):
			continue
		_action_cards[c["id"]] = c
	# Scenario-local action cards: a cameo (or any scenario) can
	# declare unique cards in its setup JSON under `scenario_action_cards`.
	# These ride the same shape as cards in action_cards.json. They are
	# merged AFTER the arcana deck so a scenario card can override a
	# universal card of the same id for this run only.
	for c: Dictionary in _setup.get("scenario_action_cards", []):
		_action_cards[c["id"]] = c
	# Wave-2 arcana had no card that ends a run at a door, so they won
	# only at the end of the shift. STEP THROUGH is that card; it joins
	# the hand once the win conditions short of the door are met.
	if not (_arcana_id in ["fool", "magician", "chariot", "lovers", "hierophant", "emperor", "empress", "priestess"]) \
			and not _action_cards.has("step_through"):
		_action_cards["step_through"] = {
			"id": "step_through", "title": String(_setup.get("exit_card_title", "STEP THROUGH")),
			"time_cost": 2, "starter": false,
			"flavor": String(_setup.get("exit_card_flavor", "The night has what it needed from you. Go through.")),
			"requires": [{"kind": "at_threshold"}, {"kind": "win_conditions_met"}],
			"effects": [{"kind": "trigger_win", "from_threshold": "player_pos"}]}
	# Hand-drafting pools (Wave 2). Universal + per-hand add-card ids;
	# eligibility against the merged _action_cards happens at draft time.
	_draft_pools_def = _load_json(FRAMEWORK_DRAFT_POOLS)
	# Seed the tableau stock counts. Non-starters, non-leap, non-
	# bundle cards get a stock count (from the card's `stock` field
	# or default 2 if unspecified). Each purchase decrements; at 0
	# the card vanishes from the tableau.
	for cid: String in _action_cards.keys():
		var c: Dictionary = _action_cards[cid]
		if c.get("starter", false): continue
		if cid == "leap" or cid == "bundle" or cid == "step_through": continue
		_tableau_stock[cid] = int(c.get("stock", 2))
	# Visitors → id-keyed dict, plus the mood→step fallback table.
	var v_def := _load_json(arc_root + "visitors.json")
	for v: Dictionary in v_def.get("visitors", []):
		_visitors_def[v["id"]] = v
	_step_defaults_by_mood = v_def.get("default_step_lines_by_mood", {})
	# Scenario-local visitors: a cameo can introduce a visitor that
	# only exists when this specific scenario is being played (e.g. a
	# courier who only shows up on the night Antonio comes home).
	# Same schema as the entries in visitors.json.
	for v: Dictionary in _setup.get("scenario_visitors", []):
		_visitors_def[v["id"]] = v
	# Player-as-visitor swap. If the scenario would put the player's
	# arcana character on the board as a visitor (e.g. Frasier hand
	# vs. Frasier walking in for lunch), replace the visitor entry
	# with the matching `*_as_regular` stand-in so the player never
	# meets themselves at the counter.
	_apply_player_visitor_swap()
	# Items + piles
	var i_def := _load_json(arc_root + "items.json")
	_piles_def = i_def.get("piles", {})
	_items_def = i_def.get("items", {})
	# Threats (optional file)
	var t_def := _load_json(arc_root + "threats.json", true)
	_threats_def = t_def.get("threats", {})
	# Location + hand
	_location = _load_json(DATA_ROOT + "locations/" + _location_id + ".json")
	_hand     = _load_json(DATA_ROOT + "hands/"     + _hand_id     + ".json")
	# Hand fallback: if the host names a hand that has no JSON yet
	# (the new arcana hosts pass placeholders like "frank" / "natalie"
	# / "tbd_devil" that aren't authored yet), fall back to the
	# universal _placeholder.json so the engine has something to
	# read for stats / starting_hand / ultimate.
	if _hand.is_empty():
		_hand = _load_json(DATA_ROOT + "hands/_placeholder.json")
	# Scenario-local map additions: a cameo can unlock spaces/edges
	# that aren't on the host's baseline floor plan (a back stair the
	# guest knows, a courier's side path). Spaces in
	# `scenario_spaces_additions` are appended to _location.spaces;
	# pairs in `scenario_adjacency_additions` are appended to
	# _location.adjacency. Same schema as the entries in the location
	# file.
	var extra_spaces: Array = _setup.get("scenario_spaces_additions", [])
	if not extra_spaces.is_empty():
		var loc_spaces: Array = (_location.get("spaces", []) as Array).duplicate()
		for sp: Dictionary in extra_spaces:
			loc_spaces.append(sp)
		_location["spaces"] = loc_spaces
	# Every location stores adjacency as {space: [neighbours]}; the old
	# code cast it `as Array` (null) and stopped _load_data with an error
	# whenever a scenario added an edge. Additions are [a, b] pairs, or
	# a {space: [neighbours]} dict; both directions are added.
	var extra_adj: Variant = _setup.get("scenario_adjacency_additions", [])
	var adj_pairs: Array = []
	if extra_adj is Array:
		for pair in (extra_adj as Array):
			if pair is Array and (pair as Array).size() >= 2:
				adj_pairs.append([String(pair[0]), String(pair[1])])
	elif extra_adj is Dictionary:
		for a in (extra_adj as Dictionary):
			for b in ((extra_adj as Dictionary)[a] as Array):
				adj_pairs.append([String(a), String(b)])
	if not adj_pairs.is_empty():
		var loc_adj: Dictionary = (_location.get("adjacency", {}) as Dictionary).duplicate(true)
		for pr: Array in adj_pairs:
			for dir in [[pr[0], pr[1]], [pr[1], pr[0]]]:
				var lst: Array = loc_adj.get(dir[0], [])
				if not (dir[1] in lst):
					lst.append(dir[1])
				loc_adj[dir[0]] = lst
		_location["adjacency"] = loc_adj
	# A space a scenario adds with no edge to anything (the 2026-07-02
	# pass retro-fitted 46 of them at pos_xy [0,0] as placeholders) was
	# an island: a visitor arriving there could never be reached, and
	# six scenarios STARTED the player on one, unable to take a step.
	# Until each gets its real edges, tie it to the room's start space
	# so every scenario is playable; tools/audit_gauntlet_rules.py lists
	# them under orphan_space.
	var adj_now: Dictionary = (_location.get("adjacency", {}) as Dictionary).duplicate(true)
	var hub: String = ""
	for sp_h: Dictionary in (_location.get("spaces", []) as Array):
		if bool(sp_h.get("is_start", false)):
			hub = String(sp_h.get("id", ""))
			break
	if hub == "":
		# Rooms without an is_start space: the first space the room itself
		# defines (never one of the scenario's own additions).
		var base_spaces: Array = _location.get("spaces", [])
		if base_spaces.size() > extra_spaces.size():
			hub = String((base_spaces[0] as Dictionary).get("id", ""))
	var linked: PackedStringArray = []
	for sp_o: Dictionary in extra_spaces:
		var oid: String = String(sp_o.get("id", ""))
		var has_edge: bool = not (adj_now.get(oid, []) as Array).is_empty()
		if not has_edge:
			for k in adj_now:
				if oid in (adj_now[k] as Array):
					has_edge = true
					break
		if not has_edge and hub != "" and oid != hub:
			adj_now[oid] = [hub]
			var hl: Array = adj_now.get(hub, [])
			hl.append(oid)
			adj_now[hub] = hl
			linked.append(oid)
	if not linked.is_empty():
		_location["adjacency"] = adj_now
		push_warning("Gauntlet: %s spaces with no edges linked to %s: %s" % [_scenario_id, hub, ", ".join(linked)])
	# Diagnostic summary — surfaces in Godot's Output console.
	print("[Gauntlet] loaded:")
	print("    setup: %s starting_hand=%s" % [
		"OK" if not _setup.is_empty() else "MISSING",
		str((_setup.get("starting_state", {}) as Dictionary).get("starting_hand", [])),
	])
	print("    action cards: %d (core+arcana, ids: %s)" %
		[_action_cards.size(), str(_action_cards.keys())])
	print("    gravity cards: %d" % (_gravity_deck_def.get("cards", []) as Array).size())
	print("    visitors: %d" % _visitors_def.size())
	print("    piles: %s" % str(_piles_def.keys()))
	print("    location spaces: %d" % (_location.get("spaces", []) as Array).size())
	print("    hand: %s" % _hand.get("name", "MISSING"))
	print("    die faces: %d" % ((_die.get("die", {}) as Dictionary).get("faces", []) as Array).size())
	_settable_keys.clear()
	for sk_c: String in _action_cards:
		_collect_settable_keys((_action_cards[sk_c] as Dictionary).get("effects", []))
	for sk_g in (_gravity_deck_def.get("cards", []) as Array):
		_collect_settable_keys((sk_g as Dictionary).get("effects", []))
	for sk_d in (_setup.get("scenario_deadlines", []) as Array):
		if sk_d is Dictionary and String((sk_d as Dictionary).get("key", "")) != "":
			_settable_keys[String((sk_d as Dictionary).get("key", ""))] = true


# ── Run initialization ──────────────────────────────────────────────

# Build a (vid → swap_target_vid) map for the current hand, then
# rewrite the scenario's visitor lists. A visitor with
# `as_hand_id == _hand_id` is the player walking into their own
# scene; we substitute the matching `swap_target_for_hand` entry.
func _apply_player_visitor_swap() -> void:
	if _setup.is_empty():
		return
	# Resolve the stand-in vid for the current hand, if any.
	var swap_target_vid: String = ""
	for vid in _visitors_def:
		var v: Dictionary = _visitors_def[vid]
		if str(v.get("swap_target_for_hand", "")) == _hand_id:
			swap_target_vid = vid
			break
	if swap_target_vid == "":
		return
	# Build the swap map: any vid whose `as_hand_id` matches my hand.
	var to_swap: Dictionary = {}
	for vid in _visitors_def:
		var v: Dictionary = _visitors_def[vid]
		# str(), not String(): the data writes "as_hand_id": null for
		# visitors no hand plays, and String(null) is a script error that
		# stopped this swap before it rewrote a single visitor.
		if str(v.get("as_hand_id", "")) == _hand_id:
			to_swap[vid] = swap_target_vid
	if to_swap.is_empty():
		return
	# Rewrite visitors_present_at_start
	var start_arr: Array = _setup.get("visitors_present_at_start", []).duplicate()
	for i in start_arr.size():
		if to_swap.has(start_arr[i]):
			start_arr[i] = to_swap[start_arr[i]]
	_setup["visitors_present_at_start"] = start_arr
	# Rewrite visitor_schedule entries
	var sched: Array = _setup.get("visitor_schedule", []).duplicate()
	for entry: Dictionary in sched:
		if to_swap.has(entry.get("visitor", "")):
			entry["visitor"] = to_swap[entry["visitor"]]
	_setup["visitor_schedule"] = sched
	print("[Gauntlet] player-as-visitor swap applied: %s" % str(to_swap))


# -1 = a fresh shuffle every run (play). Tools set it to replay a run.
var rng_seed: int = -1


func _init_run() -> void:
	# Reseed the global RNG with a time-based value so the gravity
	# deck (and every other shuffle this run uses) is genuinely
	# random per session. Without this, Godot's default seed at
	# engine start would deterministically reproduce the same draw
	# order across runs from the same launch.
	# tools/GauntletPlaytest sets rng_seed so a run can be replayed.
	if rng_seed >= 0:
		seed(rng_seed)
	else:
		randomize()
	# Apply the reversed-mode modifier on top of the scenario's
	# starting_state. _reversed_mode is set by start_scenario when
	# the player picked the REVERSED tile for this arcana.
	var start: Dictionary = (_setup.get("starting_state", {}) as Dictionary).duplicate()
	if _reversed_mode:
		start["doubt"]      = int(start.get("doubt", 0)) + 2
		start["stagnation"] = int(start.get("stagnation", 0)) + 2
		start["time"]       = max(2, int(start.get("time", 4)) - 1)
		start["sanity"]     = max(2, int(start.get("sanity", 5)) - 1)
		# Tighter loss-conditions
		var lc: Dictionary = (_setup.get("loss_conditions", {}) as Dictionary).duplicate()
		lc["visitors_claimed_max"] = max(1, int(lc.get("visitors_claimed_max", 3)) - 1)
		_setup["loss_conditions"] = lc
		# Tighter max_turns
		_setup["max_turns"] = max(4, int(_setup.get("max_turns", 8)) - 1)
		_log_line("[color=#c8333c][b]REVERSED.[/b] the room is harder to hold.[/color]")
	# THE QUERENT'S THREAD · a spent-thread edge from the Major Arcana
	# campaign · ADDITIVE only (stacks on top of reversed if both apply).
	var edge := String(_campaign_seed.get("edge", ""))
	if edge != "":
		match edge:
			"breath":
				_setup["max_turns"] = int(_setup.get("max_turns", 8)) + 2
			"calm":
				start["doubt"]      = max(0, int(start.get("doubt", 0)) - 2)
				start["stagnation"] = max(0, int(start.get("stagnation", 0)) - 2)
			"time":
				start["time"]       = int(start.get("time", 4)) + 2
		_log_line("[color=#7fd77f][b]THE THREAD.[/b] %s[/color]" % String(_campaign_seed.get("label", "the reading remembers you")))
	_player_pos = start.get("player_pos", "counter")
	_places_visited[_player_pos] = true
	_time       = int(start.get("time", 4))
	_next_time_reset = int(start.get("time_per_turn", _time))
	_inertia    = int(start.get("inertia", 0))
	_sanity     = int(start.get("sanity", start.get("health", 5)))
	_sanity_max = int(start.get("sanity_max", max(_sanity, 5)))
	# Magician-arcana stats (default zero / inert if not declared)
	_stagnation = int(start.get("stagnation", 0))
	_stagnation_per_turn = int(start.get("stagnation_per_turn", 0))
	_doubt = int(start.get("doubt", 0))
	_doubt_max = int(start.get("doubt_max", 7))
	_inspiration = int(start.get("inspiration", 0))
	_piece_threshold = int(start.get("piece_threshold", 3))
	# Seal the arcanas the scenario lists at start. BUILD at the
	# Magician station spends Inspiration to unseal one.
	_sealed_arcanas.clear()
	for sid in _setup.get("sealed_arcanas_at_start", []):
		_sealed_arcanas[String(sid)] = true
	# Per-run achievement trackers — reset on every fresh run.
	_cards_played_this_run.clear()
	_claimed_visitors_count = 0
	_last_finale_id = ""
	# Load cross-arcana world state — sinkhole open, first_septenary
	# completed, candles_lit, etc. Active states append ambient lines
	# to the pool and gravity-extras to the deck.
	_load_world_state()
	# Steamboat threshold + WIP thresholds come from the location def.
	var sb_def: Dictionary = _location.get("steamboat", {})
	_steamboat_threshold = int(sb_def.get("completion_threshold", 6))
	_steamboat_progress = 0
	# Priestess master reel — pulled from location.master_reel.
	# Default 6 if not declared. Starting progress lets a scenario
	# pre-load the reel (e.g. tape_witness starts at 3/6).
	var mr_def: Dictionary = _location.get("master_reel", {})
	_master_reel_threshold = int(mr_def.get("completion_threshold", 6))
	_master_reel = int(start.get("starting_master_reel", 0))
	_insight = int(start.get("insight", 0))
	# Pomegranate Hour episode states. Default per-space from the location
	# JSON (each episode-space carries `episode_state`). The scenario can
	# override with `starting_episode_states: { space_id: STATE_ID }`.
	_episode_states.clear()
	_episodes_advanced_this_run = 0
	_cast_crew_sit_with_count = 0
	for sdef in (_location.get("spaces", []) as Array):
		var sd: Dictionary = sdef as Dictionary
		var st: String = String(sd.get("episode_state", ""))
		if st != "":
			_episode_states[String(sd.get("id", ""))] = st
	var ep_override: Dictionary = start.get("starting_episode_states", {}) as Dictionary
	for k_eo in ep_override.keys():
		_episode_states[String(k_eo)] = String(ep_override[k_eo])
	_patience_frozen_turns = 0
	_patched_pairs.clear()
	# Empress bloom track — pulled from location.bloom_track. Bloom
	# rises GOOD (opposite of stagnation); harvest is the spendable
	# crop currency.
	var bt_def: Dictionary = _location.get("bloom_track", {})
	_bloom_threshold = int(bt_def.get("completion_threshold", 6))
	_bloom = int(start.get("bloom", 0))
	_harvest = int(start.get("harvest", 0))
	# Emperor ledger track — same shape as Bloom but for Dante's office.
	var lt_def: Dictionary = _location.get("ledger_track", {})
	_ledger_threshold = int(lt_def.get("completion_threshold", 6))
	_ledger = int(start.get("ledger", 0))
	_authority = int(start.get("authority", 0))
	# Hierophant signal track — same shape, for the BBS room.
	var sg_def: Dictionary = _location.get("signal_track", {})
	_signal_threshold = int(sg_def.get("completion_threshold", 6))
	_signal = int(start.get("signal", 0))
	_doctrine = int(start.get("doctrine", 0))
	# Lovers sync track — same shape, for the apartment-above-the-diner.
	var sy_def: Dictionary = _location.get("sync_track", {})
	_sync_threshold = int(sy_def.get("completion_threshold", 6))
	_sync = int(start.get("starting_sync", start.get("sync", 0)))
	_verb = int(start.get("verb", 0))
	# Chariot miles track — pulled from location.miles_track.
	var ml_def: Dictionary = _location.get("miles_track", {})
	_miles_threshold = int(ml_def.get("completion_threshold", 6))
	_miles = int(start.get("starting_miles", start.get("miles", 0)))
	_fuel = int(start.get("fuel", 0))
	# Resolve the partner visitor id once (scanned from _visitors_def
	# at run start — the visitor flagged is_lovers_partner: true).
	_lovers_partner_id = ""
	for vid_lp in _visitors_def:
		if bool((_visitors_def[vid_lp] as Dictionary).get("is_lovers_partner", false)):
			_lovers_partner_id = vid_lp
			break
	_piece_progress.clear()
	_wip_progress.clear()
	_pieces_completed = 0
	_next_gravity_canceled = false
	_active_demons.clear()
	# Atmosphere bookkeeping
	_last_logged_pos = ""
	_last_steamboat_beat = -1
	_last_stagnation_tier = -1
	_last_doubt_tier = -1
	_ambient_turn_offset = randi() % 3
	# Apply starting_demons_active if the setup declares any (BLOW
	# OUT THE CANDLES leans on this to start in chaos mode).
	for d_decl in _setup.get("starting_demons_active", []):
		var dd: Dictionary = d_decl
		var did: String = String(dd.get("id", ""))
		var dur: int = int(dd.get("duration_turns", 3))
		if did != "":
			_active_demons[did] = dur
	# Honor starting_steamboat_progress for the hard scenario.
	_steamboat_progress = int(_setup.get("starting_steamboat_progress", _steamboat_progress))
	_hand_cards = []
	for shc in (start.get("starting_hand", []) as Array):
		# A starting card that didn't load here (its
		# available_in_locations leaves this room out) would sit in the
		# hand as a blank, unplayable tile. Leave it out and say so.
		if _action_cards.has(String(shc)):
			_hand_cards.append(String(shc))
		else:
			push_warning("Gauntlet: starting_hand card '%s' isn't available at %s" % [shc, _location_id])
	# THE SPREAD · apply carryover from the previous card of a
	# three-card spread (design: _GAUNTLET_DESIGN_PLAYBOOK.md "THE
	# SPREAD"). Sanity carries only DOWN from this setup's start
	# (endurance, not a snowball), floored at 2 so the third card
	# stays winnable. Inertia carries only UP, capped at 3. A held
	# core-deck card joins the opening hand.
	if not spread_carry.is_empty():
		if spread_carry.has("sanity"):
			_sanity = clampi(int(spread_carry["sanity"]), 2, _sanity)
		if spread_carry.has("inertia"):
			_inertia = maxi(_inertia, clampi(int(spread_carry["inertia"]), 0, 3))
		var held: String = String(spread_carry.get("held_card", ""))
		if held != "" and not (held in _hand_cards):
			_hand_cards.append(held)
		_log_line("[color=#c8a842][b]THE SPREAD.[/b] you carry the last room in with you · sanity %d · inertia %d%s[/color]" % [
			_sanity, _inertia,
			(" · held: %s" % held.to_upper()) if held != "" else ""])

	# Visitors: the scenario's `visitors_present_at_start` and
	# `visitor_schedule` lists are the source of truth — they let the
	# easy / medium / hard scenarios stagger different visitor counts
	# from a shared visitors.json. Each visitor's intrinsic
	# arrival.kind is treated as a default only; the scenario lists
	# take precedence. Conditional visitors (anya_recording) remain
	# opt-in via their own predicate regardless of scenario.
	var scenario_starters: Array = _setup.get("visitors_present_at_start", [])
	var scenario_schedule: Array = _setup.get("visitor_schedule", [])
	# Place starters
	for vid_v in scenario_starters:
		var vid: String = String(vid_v)
		var v: Dictionary = _visitors_def.get(vid, {})
		if v.is_empty():
			push_warning("Gauntlet: scenario lists unknown visitor in visitors_present_at_start: %s" % vid)
			continue
		var arr: Dictionary = v.get("arrival", {})
		# Resolve starting pos: prefer arrival.pos, fall back to
		# arrival.to (some visitor schemas use "to" rather than "pos"
		# for the starting position).
		var start_pos: String = String(arr.get("pos", arr.get("to", "counter")))
		_visitors_state[vid] = {
			"pos": start_pos,
			"arrived": true,
			"arrived_turn": 1,
			"connected": false,
			"claimed_turn": -1,
			"progress": 0,
		}
	# Queue scheduled visitors. arrival_turn + arrival_space are the
	# canonical scenario field names; fall back to turn + to (the
	# visitor-def shape) so older formats still work.
	for entry_v in scenario_schedule:
		var entry: Dictionary = entry_v
		var vid2: String = String(entry.get("visitor", ""))
		if vid2 == "" or _visitors_state.has(vid2):
			continue
		var v2: Dictionary = _visitors_def.get(vid2, {})
		if v2.is_empty():
			push_warning("Gauntlet: scenario lists unknown visitor in visitor_schedule: %s" % vid2)
			continue
		_visitors_state[vid2] = {
			"pos": "",
			"arrived": false,
			"scheduled_turn": int(entry.get("arrival_turn", entry.get("turn", 99))),
			"arrival_pos": String(entry.get("arrival_space", entry.get("to", "counter"))),
			"connected": false,
			"claimed_turn": -1,
			"progress": 0,
		}
		# Turn 1 means present on turn 1. Arrivals run at the start of
		# each turn from turn 2 on, so before this a turn-1 entry walked
		# in on turn 2, the same as a turn-2 one.
		if int(_visitors_state[vid2]["scheduled_turn"]) <= 1:
			_visitors_state[vid2]["arrived"] = true
			_visitors_state[vid2]["arrived_turn"] = 1
			_visitors_state[vid2]["pos"] = _visitors_state[vid2]["arrival_pos"]
	# Conditional visitors — their arrival is triggered by an in-game
	# event, not by scenario placement. Register them so the trigger
	# can flip them to arrived later, but don't surface them yet.
	for vid in _visitors_def:
		if _visitors_state.has(vid):
			continue
		var vd: Dictionary = _visitors_def[vid]
		var ard: Dictionary = vd.get("arrival", {})
		if ard.get("kind", "") == "conditional":
			_visitors_state[vid] = {
				"pos": "",
				"arrived": false,
				"connected": false,
				"claimed_turn": -1,
				"condition": ard,
				"progress": 0,
			}

	# Item piles: copy the items[] array so we can pop from it.
	# Contents pile (items_contents_pool + draw_one_keep_or_putback)
	# initialises with the full pool shuffled — every search draws
	# the front, player chooses KEEP or PUT BACK, putback shuffles.
	# Items that declare a `scenarios` array on their def are filtered
	# out when the current scenario isn't in the list (e.g. lunch-only
	# jukebox tracks don't appear at 3:47 AM).
	for pid in _piles_def:
		var p_def: Dictionary = _piles_def[pid]
		var raw_items: Array = []
		if p_def.has("items_contents_pool"):
			raw_items = (p_def["items_contents_pool"] as Array).duplicate()
		else:
			raw_items = (p_def.get("items", []) as Array).duplicate()
		var filtered: Array = []
		for iid in raw_items:
			var idef: Dictionary = _items_def.get(String(iid), {})
			var item_scenarios: Array = idef.get("scenarios", [])
			if not item_scenarios.is_empty() and not (_scenario_id in item_scenarios):
				continue
			filtered.append(iid)
		_pile_state[pid] = filtered
		if p_def.has("items_contents_pool"):
			_pile_state[pid].shuffle()

	# Shuffle Gravity deck — Final Girl style:
	# Endgame cards (flagged with endgame:true in the deck JSON)
	# get shuffled SEPARATELY and placed at the BOTTOM of the pile
	# (front of the Array, since pop_back draws). The rest of the
	# deck shuffles normally on top. Guarantees the heaviest
	# threats come late in the run.
	var normal_ids: Array = []
	var endgame_ids: Array = []
	for c: Dictionary in _gravity_deck_def.get("cards", []):
		if c.get("endgame", false):
			endgame_ids.append(c["id"])
		else:
			normal_ids.append(c["id"])
	normal_ids.shuffle()
	endgame_ids.shuffle()
	_gravity_draw_pile = []
	for cid: String in endgame_ids:
		_gravity_draw_pile.append(cid)
	for cid: String in normal_ids:
		_gravity_draw_pile.append(cid)
	print("[Gauntlet] gravity deck shuffled: %d normal + %d endgame (drawn last)" %
		[normal_ids.size(), endgame_ids.size()])


# ── UI build ─────────────────────────────────────────────────────────

# ── Layout budget (720p canvas) ──────────────────────────────────
# The middle band (board + right column) ends where the bottom strip
# begins. The strip must hold TWO full card rows (108px art + 34px
# title) plus their header rows and horizontal-scrollbar clearance
# without spilling past the window edge — size the strip from that
# content and give the board whatever is left, never the reverse.
const MID_BOTTOM := -384     # board + right column offset_bottom
const STRIP_TOP := -380      # bottom strip offset_top
const CARD_ROW_H := 128      # tableau/hand scroll min height (118 tile + scrollbar)
const CARD_TILE := 88        # card art square in the hand / tableau
const HUD_RIGHT_W := 372     # right column width
const HUD_LOG_W := 392       # log panel width (bottom-left)
# Round 3 (Andy, 2026-12-22): "The art and 3D background should be
# featured with the UI elements on top but still legible." The 3D
# room (or the painted space) fills the screen; the HUD sits on it in
# translucent panels with outlined text, and a soft shade under the
# docks keeps the type readable over bright walls.
const HUD_ALPHA := 0.70

func _build_ui() -> void:
	_bg = ColorRect.new()
	_bg.color = C_BG
	_bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_bg)

	# ── Top tracks bar ───────────────────────────────────────────────
	var top := PanelContainer.new()
	_top_bar_panel = top
	top.set_anchors_preset(Control.PRESET_TOP_WIDE)
	top.offset_top = 6
	top.offset_left = 8
	top.offset_right = -8
	top.offset_bottom = 42
	top.add_theme_stylebox_override("panel", _make_hud_style())
	add_child(top)
	var top_hb := HBoxContainer.new()
	top_hb.add_theme_constant_override("separation", 24)
	top.add_child(top_hb)
	_turn_label     = _make_track_label("Turn 1")
	_time_label     = _make_track_label("Time 6 / 6")
	_inertia_label  = _make_track_label("Inertia 0 / 12")
	_sanity_label   = _make_track_label("Sanity 5")
	_stagnation_label   = _make_track_label("Stagnation 0")
	_doubt_label        = _make_track_label("Doubt 0")
	_inspiration_label  = _make_track_label("Inspiration 0")
	_pieces_label       = _make_track_label("Pieces 0")
	_phase_label    = _make_track_label("PHASE: ACTION")
	# Click the phase label → open How to Play modal. Tooltip updated
	# every render to describe what to do in the current phase.
	_phase_label.mouse_filter = Control.MOUSE_FILTER_STOP
	_phase_label.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	_phase_label.tooltip_text = _phase_what_now(_phase) + "\n\n(Click for full rules.)"
	_phase_label.gui_input.connect(func(ev: InputEvent) -> void:
		if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed and (ev as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
			_open_pane_modal("How to Play — Phases", _build_phase_help_modal_body))
	_player_pos_label = _make_track_label("at: counter")
	_bindle_label   = _make_track_label("Bindle: —")
	for lbl in [_phase_label, _turn_label, _time_label, _inertia_label, _sanity_label, _stagnation_label, _doubt_label, _inspiration_label, _pieces_label, _player_pos_label, _bindle_label]:
		top_hb.add_child(lbl)
	# Hide the Magician-only labels by default. _render_stats decides
	# which to show based on the loaded scenario.
	_stagnation_label.visible = false
	_doubt_label.visible = false
	_inspiration_label.visible = false
	_pieces_label.visible = false
	# Bindle chrome is Fool-only — the other arcanas have no bindle.
	_bindle_label.visible = (_arcana_id == "fool")
	# Push the Leave button to the far right of the top bar so it
	# isn't sitting next to MOVE / ADVANCE where it gets misclicked.
	var top_spacer := Control.new()
	top_spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top_hb.add_child(top_spacer)
	var top_leave_btn := Button.new()
	top_leave_btn.text = "← Back to Gallery"
	var leave_room: String = "diner"
	if _arcana_id == "magician":   leave_room = "cathedral"
	if _arcana_id == "priestess":  leave_room = "bungalow"
	if _arcana_id == "empress":    leave_room = "riverboat"
	if _arcana_id == "emperor":    leave_room = "helm"
	if _arcana_id == "hierophant": leave_room = "sunday circuit"
	if _arcana_id == "lovers":     leave_room = "Roberts' house"
	if _arcana_id == "chariot":    leave_room = "hot office"
	top_leave_btn.tooltip_text = "Leave the %s and return to the gallery (this ends the run)." % leave_room
	top_leave_btn.add_theme_font_size_override("font_size", 12)
	top_leave_btn.custom_minimum_size = Vector2(132, 24)
	top_leave_btn.pressed.connect(_on_leave)
	top_hb.add_child(top_leave_btn)

	# ── Left/center: location board ──────────────────────────────────
	# PRESET_FULL_RECT anchors right edge to parent's right (anchor=1),
	# so offset_right=-440 leaves a 440px gutter for the right column.
	# (Was PRESET_LEFT_WIDE, which anchors BOTH edges to the parent's
	# LEFT edge — offset_right=-440 then put the right edge at x=-440,
	# giving a negative-width rect that rendered as nothing. That's
	# why fullscreen worked (uses FULL_RECT) but normal mode was black.)
	_board_root = Control.new()
	_board_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	# Outer panel + stylebox so the board reads as its own window
	# (in map mode; behind the 1st-person view it hides).
	var board_panel := PanelContainer.new()
	_board_frame = board_panel
	board_panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	board_panel.add_theme_stylebox_override("panel", _make_panel_style())
	board_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_board_root.add_child(board_panel)
	add_child(_board_root)
	# The board is the picture: draw it first, under every HUD panel.
	move_child(_board_root, 1)
	# Shade under the docks (bottom) and the right column, so light
	# walls don't wash out the type. Plain gradients, no shader.
	_hud_shade = Control.new()
	_hud_shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_hud_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for side in ["bottom", "right", "top"]:
		var g := Gradient.new()
		g.set_color(0, Color(0, 0, 0, 0.0))
		g.set_color(1, Color(0, 0, 0, 0.62 if side != "top" else 0.45))
		var gt := GradientTexture2D.new()
		gt.gradient = g
		gt.width = 64
		gt.height = 64
		var tr := TextureRect.new()
		tr.texture = gt
		tr.stretch_mode = TextureRect.STRETCH_SCALE
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		match side:
			"bottom":
				gt.fill_from = Vector2(0, 0)
				gt.fill_to = Vector2(0, 1)
				tr.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
				tr.offset_top = -340
			"right":
				gt.fill_from = Vector2(0, 0)
				gt.fill_to = Vector2(1, 0)
				tr.set_anchors_preset(Control.PRESET_RIGHT_WIDE)
				tr.offset_left = -470
			"top":
				gt.fill_from = Vector2(0, 1)
				gt.fill_to = Vector2(0, 0)
				tr.set_anchors_preset(Control.PRESET_TOP_WIDE)
				tr.offset_bottom = 90
		_hud_shade.add_child(tr)
	add_child(_hud_shade)
	move_child(_hud_shade, 2)
	# Header bar — title + fullscreen toggle. Pinned to the top of
	# the board area so the board has its own visible "window" with
	# a label, like every other panel in the layout.
	var board_header := PanelContainer.new()
	_board_header_panel = board_header
	board_header.set_anchors_preset(Control.PRESET_TOP_WIDE)
	board_header.offset_top = 0
	board_header.offset_left = 0
	board_header.offset_right = 0
	board_header.offset_bottom = 26
	board_header.add_theme_stylebox_override("panel", _make_hud_style())
	board_header.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# Lift the header above the content layer so its buttons always
	# win the click test even if content drifts up via clip overflow
	# or z_index changes in fullscreen mode.
	board_header.z_index = 5
	_board_root.add_child(board_header)
	var header_hb := HBoxContainer.new()
	header_hb.add_theme_constant_override("separation", 6)
	header_hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	board_header.add_child(header_hb)
	var board_title := Label.new()
	board_title.text = "  MAP — " + String(_location.get("title", _location_id))
	board_title.add_theme_color_override("font_color", C_ACCENT)
	board_title.add_theme_font_size_override("font_size", 12)
	board_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header_hb.add_child(board_title)
	# Background-art toggle — flips the painted board image on/off
	# so the engine-drawn markers + lines + labels read cleanly when
	# the art is misaligned or competing for attention.
	_board_bg_btn = Button.new()
	_board_bg_btn.text = "BG OFF" if not _board_bg_visible else "BG ON"
	_board_bg_btn.tooltip_text = "Show the painted board beneath the markers. Bare wood by default; the paint is there when you want it."
	_board_bg_btn.toggle_mode = true
	_board_bg_btn.button_pressed = _board_bg_visible
	_board_bg_btn.add_theme_font_size_override("font_size", 12)
	_board_bg_btn.custom_minimum_size = Vector2(54, 20)
	_board_bg_btn.toggled.connect(func(p: bool) -> void:
		_board_bg_visible = p
		_board_bg_btn.text = "BG ON" if p else "BG OFF"
		# Belt and suspenders: even if the next render misses it,
		# free any lingering bg TextureRect right now.
		if not p:
			for c in _board_content.get_children():
				if c.name == "board_bg":
					c.queue_free()
		_log_line("[color=#7c8398][i]map background %s[/i][/color]" % ("on" if p else "off"))
		_render_board())
	header_hb.add_child(_board_bg_btn)
	# Fullscreen toggle — bulletproofed: z_index so nothing sneaks
	# above it; explicit STOP mouse filter; focus mode that lets
	# Esc / Enter activate it too.
	_board_expand_btn = Button.new()
	_board_expand_btn.text = "⛶"
	_board_expand_btn.tooltip_text = "Open the top-down MAP (fullscreen). 1st-person of the current space is the default normal view."
	_board_expand_btn.add_theme_font_size_override("font_size", 12)
	_board_expand_btn.custom_minimum_size = Vector2(28, 20)
	_board_expand_btn.mouse_filter = Control.MOUSE_FILTER_STOP
	_board_expand_btn.focus_mode = Control.FOCUS_ALL
	_board_expand_btn.z_index = 5
	_board_expand_btn.pressed.connect(_toggle_board_fullscreen)
	header_hb.add_child(_board_expand_btn)
	# Content area BELOW the header — board image, markers, labels,
	# meeples all live here so they don't draw over the title bar.
	# Re-renders on resize so layout-time size is correct (initial
	# _render_board() in _build_ui runs before layout, when size=0).
	_board_content = Control.new()
	_board_content.set_anchors_preset(Control.PRESET_FULL_RECT)
	_board_content.offset_top = 28
	_board_content.offset_left = 4
	_board_content.offset_right = -4
	_board_content.offset_bottom = -4
	_board_content.clip_contents = true
	_board_content.resized.connect(_render_board)
	_board_root.add_child(_board_content)

	# Bulletproof fullscreen-exit overlay — lives at the top of the
	# whole viewport (not inside _board_root), z=200 so nothing can
	# eat its click. Only visible when fullscreen is on. The in-
	# header ⛶ button still works too; this is a fallback for when
	# layout shifts make that one unreachable.
	_board_fullscreen_exit_btn = Button.new()
	_board_fullscreen_exit_btn.text = "✕  Exit Fullscreen Map  (Esc)"
	_board_fullscreen_exit_btn.add_theme_font_size_override("font_size", 14)
	_board_fullscreen_exit_btn.custom_minimum_size = Vector2(220, 32)
	_board_fullscreen_exit_btn.mouse_filter = Control.MOUSE_FILTER_STOP
	_board_fullscreen_exit_btn.focus_mode = Control.FOCUS_ALL
	_board_fullscreen_exit_btn.z_index = 200
	_board_fullscreen_exit_btn.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_board_fullscreen_exit_btn.offset_left = -240
	_board_fullscreen_exit_btn.offset_right = -10
	_board_fullscreen_exit_btn.offset_top = 10
	_board_fullscreen_exit_btn.offset_bottom = 42
	_board_fullscreen_exit_btn.visible = false
	_board_fullscreen_exit_btn.pressed.connect(_toggle_board_fullscreen)
	add_child(_board_fullscreen_exit_btn)

	# ── Right column: codex card + gravity card + visitor states + log
	var right := VBoxContainer.new()
	_right_column = right
	right.set_anchors_preset(Control.PRESET_RIGHT_WIDE)
	right.offset_top = 50
	right.offset_right = -8
	right.offset_left = -HUD_RIGHT_W - 8
	right.offset_bottom = MID_BOTTOM
	right.add_theme_constant_override("separation", 6)
	add_child(right)

	# Codex card (the gallery image, pinned) — fixed size, NOT expand_fill
	# Right column (top → bottom):
	#   1. VISITORS  — dominant pane, expand_fill, the game IS them
	#   2. GRAVITY   — slim summary bar, click ⛶ for full deck
	#   3. INVENTORY — slim summary bar, click ⛶ for full inventory
	# Slim bars keep the column legible; full detail lives in modals.

	# VISITORS — dominant
	var v_panel := PanelContainer.new()
	v_panel.add_theme_stylebox_override("panel", _make_hud_style())
	v_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var v_vb := VBoxContainer.new()
	v_panel.add_child(v_vb)
	v_vb.add_child(_make_pane_header("VISITORS", "visitors"))
	# Live goal readout — one clamped line, rebuilt every _render from
	# the setup's honored win keys vs live state.
	_goal_label = RichTextLabel.new()
	_goal_label.bbcode_enabled = true
	# Wraps onto a second line rather than clipping: the checklist is
	# the one thing on the board that says what a win needs.
	_goal_label.fit_content = true
	_goal_label.scroll_active = false
	_goal_label.clip_contents = false
	_goal_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_goal_label.custom_minimum_size = Vector2(0, 18)
	_goal_label.add_theme_color_override("default_color", C_TEXT)
	_rt_sizes(_goal_label, 12)
	v_vb.add_child(_goal_label)
	var v_scroll := ScrollContainer.new()
	v_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v_vb.add_child(v_scroll)
	_visitors_box = VBoxContainer.new()
	_visitors_box.add_theme_constant_override("separation", 3)
	_visitors_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v_scroll.add_child(_visitors_box)
	right.add_child(v_panel)

	# GRAVITY — slim summary bar
	var grav_panel := PanelContainer.new()
	grav_panel.add_theme_stylebox_override("panel", _make_hud_style())
	grav_panel.custom_minimum_size = Vector2(HUD_RIGHT_W, 46)
	var grav_vb := VBoxContainer.new()
	grav_vb.add_theme_constant_override("separation", 2)
	grav_panel.add_child(grav_vb)
	grav_vb.add_child(_make_pane_header("GRAVITY", "gravity"))
	_gravity_card_label = RichTextLabel.new()
	_gravity_card_label.bbcode_enabled = true
	# Clamped to a single line — fit_content let this bar grow and
	# steal height from the VISITORS pane above it.
	_gravity_card_label.fit_content = false
	_gravity_card_label.scroll_active = false
	_gravity_card_label.clip_contents = true
	_gravity_card_label.autowrap_mode = TextServer.AUTOWRAP_OFF
	_gravity_card_label.custom_minimum_size = Vector2(0, 20)
	_gravity_card_label.add_theme_color_override("default_color", C_TEXT)
	_rt_sizes(_gravity_card_label, 12)
	_gravity_card_label.text = "[color=#7c8398]Deck — 12 remaining · click ⛶ for details[/color]"
	grav_vb.add_child(_gravity_card_label)
	right.add_child(grav_panel)

	# INVENTORY / BINDLE — slim summary bar (full list in the ⛶ modal)
	var inv_panel := PanelContainer.new()
	inv_panel.add_theme_stylebox_override("panel", _make_hud_style())
	inv_panel.custom_minimum_size = Vector2(HUD_RIGHT_W, 46)
	var inv_vb := VBoxContainer.new()
	inv_vb.add_theme_constant_override("separation", 2)
	inv_panel.add_child(inv_vb)
	inv_vb.add_child(_make_pane_header("INVENTORY / BINDLE" if _arcana_id == "fool" else "INVENTORY", "inventory"))
	_inv_summary_label = RichTextLabel.new()
	_inv_summary_label.bbcode_enabled = true
	# Clamped to a single line (see gravity bar note above).
	_inv_summary_label.fit_content = false
	_inv_summary_label.scroll_active = false
	_inv_summary_label.clip_contents = true
	_inv_summary_label.autowrap_mode = TextServer.AUTOWRAP_OFF
	_inv_summary_label.custom_minimum_size = Vector2(0, 20)
	_inv_summary_label.add_theme_color_override("default_color", C_TEXT)
	_rt_sizes(_inv_summary_label, 12)
	_inv_summary_label.text = "[color=#7c8398](nothing yet — search a pile)[/color]"
	inv_vb.add_child(_inv_summary_label)
	right.add_child(inv_panel)

	# Log moved OUT of the right column — it now lives in the bottom
	# strip alongside the hand. See bottom panel below.

	# ── Bottom strip: LOG (left, wide) + cards stack (right) ──────
	# Layout request: log on top of the bottom area, hand runs flush
	# into it on the right. So the bottom is one HBox — log fills
	# most of the width, the card stack (tableau row above hand row)
	# sits flush against its right edge.
	var bottom := PanelContainer.new()
	_bottom_strip = bottom
	bottom.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	bottom.offset_top = STRIP_TOP
	bottom.offset_left = 8
	bottom.offset_right = -8
	bottom.offset_bottom = -6
	# The strip itself is clear; the log and the cards each get their
	# own translucent panel so the room shows between them.
	bottom.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	bottom.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bottom)
	var bottom_hb := HBoxContainer.new()
	bottom_hb.add_theme_constant_override("separation", 8)
	bottom_hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bottom.add_child(bottom_hb)

	# Left: log
	var log_box := PanelContainer.new()
	_log_panel_box = log_box
	log_box.add_theme_stylebox_override("panel", _make_hud_style())
	log_box.custom_minimum_size = Vector2(HUD_LOG_W, 0)
	log_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	bottom_hb.add_child(log_box)
	var log_vb := VBoxContainer.new()
	log_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	log_vb.size_flags_vertical = Control.SIZE_EXPAND_FILL
	log_box.add_child(log_vb)
	log_vb.add_child(_make_pane_header("LOG", "log"))
	_log = RichTextLabel.new()
	_log.bbcode_enabled = true
	_log.scroll_following = true
	_log.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_log.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_log.add_theme_color_override("default_color", C_TEXT)
	_log.add_theme_font_size_override("normal_font_size", 13)
	_log.add_theme_font_size_override("italics_font_size", 13)
	_log.add_theme_font_size_override("bold_font_size", 13)
	log_vb.add_child(_log)

	# Right: tableau (top) + hand (bottom)
	var cards_box := PanelContainer.new()
	_cards_panel_box = cards_box
	cards_box.add_theme_stylebox_override("panel", _make_hud_style())
	cards_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cards_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	bottom_hb.add_child(cards_box)
	var cards_vb := VBoxContainer.new()
	cards_vb.add_theme_constant_override("separation", 3)
	cards_vb.custom_minimum_size = Vector2(480, 0)
	cards_vb.size_flags_vertical = Control.SIZE_EXPAND_FILL
	cards_box.add_child(cards_vb)

	# Tableau row (shop)
	var tableau_title_hb := HBoxContainer.new()
	cards_vb.add_child(tableau_title_hb)
	var tableau_label := Label.new()
	_tableau_title = tableau_label
	tableau_label.text = "  TABLEAU  · click to buy in planning"
	tableau_label.add_theme_color_override("font_color", C_ACCENT)
	tableau_label.add_theme_font_size_override("font_size", 12)
	tableau_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tableau_title_hb.add_child(tableau_label)
	# The shop row folds away during ACTION so the room can show; it
	# opens itself in PLANNING, and this button peeks at it any time.
	_tableau_peek_btn = Button.new()
	_tableau_peek_btn.text = "Show"
	_tableau_peek_btn.add_theme_font_size_override("font_size", 11)
	_tableau_peek_btn.tooltip_text = "Show or hide the tableau (it opens by itself in PLANNING)."
	_tableau_peek_btn.pressed.connect(func() -> void:
		_tableau_peek = not _tableau_peek
		_relayout_hud())
	tableau_title_hb.add_child(_tableau_peek_btn)
	_tableau_scroll = ScrollContainer.new()
	_tableau_scroll.custom_minimum_size = Vector2(480, CARD_ROW_H)
	_tableau_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	_tableau_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_tableau_scroll.follow_focus = true
	cards_vb.add_child(_tableau_scroll)
	_tableau_box = HBoxContainer.new()
	_tableau_box.add_theme_constant_override("separation", 4)
	_tableau_scroll.add_child(_tableau_box)

	# Hand row
	var hand_title_hb := HBoxContainer.new()
	cards_vb.add_child(hand_title_hb)
	var hand_label := Label.new()
	hand_label.text = "  HAND"
	hand_label.add_theme_color_override("font_color", C_ACCENT)
	hand_label.add_theme_font_size_override("font_size", 12)
	hand_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hand_title_hb.add_child(hand_label)
	# Hand drafting (Wave 2) — opens the pre-run HAND panel. Editable
	# only during the pre-run window (turn 1, before any card is
	# played); read-only afterward. Label + accent updated by
	# _update_draft_button on every render.
	_draft_btn = Button.new()
	_draft_btn.text = "Deck ✦"
	_draft_btn.add_theme_font_size_override("font_size", 11)
	_draft_btn.tooltip_text = "The deck this hand brings. With banked Insight (won runs) you can draft one card in — or cut one — before you act on turn 1."
	_draft_btn.pressed.connect(_open_draft_panel)
	hand_title_hb.add_child(_draft_btn)
	var move_btn := Button.new()
	move_btn.text = "Move ↪"
	move_btn.add_theme_font_size_override("font_size", 12)
	move_btn.tooltip_text = "Pick an adjacent space to walk to (costs 1 Time, action phase only)."
	move_btn.pressed.connect(_show_move_popup)
	hand_title_hb.add_child(move_btn)
	_advance_btn = Button.new()
	_advance_btn.text = "Advance →"
	_advance_btn.add_theme_font_size_override("font_size", 12)
	# The primary loop-driver — accent it so the eye finds "what do I
	# click to keep the game moving" from anywhere on the screen.
	_advance_btn.add_theme_color_override("font_color", C_ACCENT)
	_advance_btn.add_theme_color_override("font_hover_color", C_ACCENT.lightened(0.3))
	_advance_btn.custom_minimum_size = Vector2(120, 24)
	_advance_btn.pressed.connect(_on_advance)
	_advance_btn.tooltip_text = "End this phase (E · X on a pad)."
	hand_title_hb.add_child(_advance_btn)
	# (Leave moved to the top bar so it isn't adjacent to ADVANCE.)
	var hand_scroll := ScrollContainer.new()
	hand_scroll.custom_minimum_size = Vector2(480, CARD_ROW_H)
	hand_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	hand_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	# A long hand scrolls to whichever card the pad (or Tab) focuses, so
	# the cards past the right edge are reachable without the mouse.
	hand_scroll.follow_focus = true
	cards_vb.add_child(hand_scroll)
	_hand_box = HBoxContainer.new()
	_hand_box.add_theme_constant_override("separation", 4)
	hand_scroll.add_child(_hand_box)
	_apply_legible_theme()
	_relayout_hud()


# One type size for a HUD RichTextLabel. Overriding only
# normal_font_size left [b] and [i] at the 16 px default, so every
# bold card name ("through HEAR THE STORIES", "next GREET") and every
# italic arrival hint in the VISITORS pane drew a third larger than
# the line around it and wrapped the row (round 6 screen review).
func _rt_sizes(rt: RichTextLabel, n: int) -> void:
	rt.add_theme_font_size_override("normal_font_size", n)
	rt.add_theme_font_size_override("bold_font_size", n)
	rt.add_theme_font_size_override("italics_font_size", n)
	rt.add_theme_font_size_override("bold_italics_font_size", n)


func _make_panel_style() -> StyleBoxFlat:
	var st := StyleBoxFlat.new()
	st.bg_color = C_PANEL
	st.border_color = C_BORDER
	st.set_border_width_all(1)
	st.set_corner_radius_all(3)
	st.content_margin_left = 8
	st.content_margin_right = 8
	st.content_margin_top = 4
	st.content_margin_bottom = 4
	return st


# A locale .tscn whose model (.glb, built by the Blender scripts and
# kept out of git) isn't on this machine loads as an empty sky. Treat
# it as missing so the board falls back to the painted space or the map.
var _locale_ready_cache: Dictionary = {}

func _locale_scene_ready(path: String) -> bool:
	if _locale_ready_cache.has(path):
		return bool(_locale_ready_cache[path])
	var ok: bool = ResourceLoader.exists(path)
	if ok:
		for dep: String in ResourceLoader.get_dependencies(path):
			var dp: String = ""
			for part: String in dep.split("::"):
				if part.ends_with(".glb"):
					dp = part
			if dp != "" and not ResourceLoader.exists(dp):
				push_warning("[Gauntlet FP] %s needs %s, which isn't built; using the map" % [path, dp])
				ok = false
				break
	_locale_ready_cache[path] = ok
	return ok


# HUD panels over the room: see-through dark glass with a soft shadow,
# so the 3D view reads through and the panel still lifts off it.
func _make_hud_style() -> StyleBoxFlat:
	var st := _make_panel_style()
	st.bg_color = Color(C_PANEL.r * 0.6, C_PANEL.g * 0.6, C_PANEL.b * 0.6, HUD_ALPHA)
	st.border_color = Color(C_BORDER.r, C_BORDER.g, C_BORDER.b, 0.55)
	st.set_corner_radius_all(6)
	st.shadow_color = Color(0, 0, 0, 0.35)
	st.shadow_size = 6
	return st


# Dark outlines on every label, rich text and button in the gauntlet,
# so type stays readable wherever it lands on the picture.
func _apply_legible_theme() -> void:
	var th: Theme = theme.duplicate() if theme != null else Theme.new()
	var outline := Color(0.02, 0.015, 0.01, 0.92)
	for cls in ["Label", "Button", "RichTextLabel", "LinkButton", "CheckBox"]:
		th.set_color("font_outline_color", cls, outline)
		th.set_constant("outline_size", cls, 4)
	theme = th


# Places the HUD over the board. The 1st-person room fills the screen
# behind translucent panels; the top-down map keeps its own window in
# the space the panels leave free. The bottom dock grows in PLANNING
# (or when the tableau is peeked) and the right column follows it.
func _relayout_hud() -> void:
	if _bottom_strip == null or _right_column == null or _board_root == null:
		return
	var show_tableau: bool = _phase == Phase.PLANNING or _tableau_peek
	if _tableau_scroll != null:
		_tableau_scroll.visible = show_tableau
	if _tableau_peek_btn != null:
		_tableau_peek_btn.visible = _phase != Phase.PLANNING
		_tableau_peek_btn.text = "Hide" if _tableau_peek else "Show"
	if _tableau_title != null:
		_tableau_title.text = "  TABLEAU  · buy in planning" if _phase != Phase.PLANNING else "  TABLEAU  · click a card to buy it"
	var dock_h: int = 22 + 26 + CARD_ROW_H + 14 + (CARD_ROW_H + 4 if show_tableau else 0)
	_bottom_strip.offset_top = -dock_h - 6
	_right_column.offset_bottom = -dock_h - 14
	if _board_fullscreen:
		return
	if _fp_backdrop:
		_board_root.offset_top = 0
		_board_root.offset_left = 0
		_board_root.offset_right = 0
		_board_root.offset_bottom = 0
		if _board_frame != null:
			_board_frame.visible = false
		if _board_content != null:
			_board_content.offset_top = 0
			_board_content.offset_left = 0
			_board_content.offset_right = 0
			_board_content.offset_bottom = 0
		if _board_header_panel != null:
			# A small tab under the top bar, not a full-width title bar.
			_board_header_panel.set_anchors_preset(Control.PRESET_TOP_LEFT)
			_board_header_panel.offset_left = 8
			_board_header_panel.offset_top = 48
			_board_header_panel.offset_right = 8 + 360
			_board_header_panel.offset_bottom = 48 + 26
	else:
		_board_root.offset_top = 50
		_board_root.offset_left = 8
		_board_root.offset_right = -HUD_RIGHT_W - 16
		_board_root.offset_bottom = -dock_h - 14
		if _board_frame != null:
			_board_frame.visible = true
		if _board_content != null:
			_board_content.offset_top = 28
			_board_content.offset_left = 4
			_board_content.offset_right = -4
			_board_content.offset_bottom = -4
		if _board_header_panel != null:
			_board_header_panel.set_anchors_preset(Control.PRESET_TOP_WIDE)
			_board_header_panel.offset_left = 0
			_board_header_panel.offset_top = 0
			_board_header_panel.offset_right = 0
			_board_header_panel.offset_bottom = 26
	if _hud_shade != null:
		_hud_shade.visible = _fp_backdrop and bool(_FPC_SCRIPT.hud_visible)


# Header row with a title label + a small ⛶ expand button. Used at
# the top of every right-column pane so clicking the button opens a
# detailed modal of that pane's contents.
func _make_pane_header(title: String, modal_key: String) -> Control:
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 4)
	var lbl := Label.new()
	lbl.text = "  " + title
	lbl.add_theme_color_override("font_color", C_ACCENT)
	lbl.add_theme_font_size_override("font_size", 12)
	lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hb.add_child(lbl)
	# Remember the title label so unread badges (e.g. log "(3 new)")
	# can be set later.
	_pane_title_labels[modal_key] = lbl
	var btn := Button.new()
	btn.text = "⛶"
	btn.tooltip_text = "Expand " + title + " (Esc to close)"
	btn.add_theme_font_size_override("font_size", 12)
	btn.custom_minimum_size = Vector2(26, 18)
	# bind(modal_key) wraps the String into a Callable arg — avoids any
	# closure-capture weirdness from inline lambdas inside add_child().
	btn.pressed.connect(_open_pane_modal_by_key.bind(modal_key))
	hb.add_child(btn)
	return hb


# Dispatch a pane-expand request to the correct title + body builder.
# Used as the connect target from _make_pane_header so the closure is
# the well-known bind() form, not an inline multi-line lambda.
func _open_pane_modal_by_key(key: String) -> void:
	match key:
		"log":
			_open_pane_modal("Full Log", _build_log_modal_body)
		"inventory":
			_open_pane_modal("Inventory & Bindle", _build_inventory_modal_body)
		"gravity":
			_open_pane_modal("Gravity Deck", _build_gravity_modal_body)
		"visitors":
			_open_pane_modal("Visitors", _build_visitors_modal_body)


# Generic pane modal — dim background, centered panel with a header
# (title + ✕ close) and a scrollable body built by the caller.
# Click outside the panel or the ✕ button to dismiss.
func _close_pane_modal(dim: ColorRect) -> void:
	if dim == null or not is_instance_valid(dim):
		return
	# A modal that has been answered is finished: it fades for 0.14s,
	# but nothing in it may resolve a second time while it does. Before
	# this, a second click (or a second A press) during the fade took a
	# second item from SEARCH, ran a CHOOSE option twice, and so on — the
	# play-test bot took 60 items with one SEARCH. Rename it too, so the
	# next modal's get_node_or_null("pane_modal_dim") never finds the
	# dying one.
	dim.name = "pane_modal_closing"
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_disable_buttons_in(dim)
	var t := create_tween()
	t.tween_property(dim, "modulate:a", 0.0, 0.14).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	t.tween_callback(dim.queue_free)


func _disable_buttons_in(n: Node) -> void:
	for c in n.get_children():
		if c is BaseButton:
			(c as BaseButton).disabled = true
			(c as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
		if c is Control:
			(c as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
		_disable_buttons_in(c)


func _open_pane_modal(title: String, body_builder: Callable) -> void:
	# Tear down any existing modal first so stacked opens can't trap input.
	var existing: Node = get_node_or_null("pane_modal_dim")
	if existing != null and is_instance_valid(existing):
		existing.queue_free()
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.75)
	dim.top_level = true
	dim.position = Vector2.ZERO
	dim.size = get_viewport_rect().size
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.z_index = 100
	dim.name = "pane_modal_dim"
	dim.modulate = Color(1, 1, 1, 0)
	dim.gui_input.connect(_on_modal_dim_input.bind(dim))
	add_child(dim)
	var fade_in := create_tween()
	fade_in.tween_property(dim, "modulate:a", 1.0, 0.14).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	var view: Vector2 = get_viewport_rect().size
	var pop := PanelContainer.new()
	pop.add_theme_stylebox_override("panel", _make_panel_style())
	pop.size = Vector2(view.x * 0.72, view.y * 0.72)
	pop.position = (view - pop.size) * 0.5
	pop.mouse_filter = Control.MOUSE_FILTER_STOP
	pop.name = "pane_modal_panel"
	dim.add_child(pop)
	var pop_vb := VBoxContainer.new()
	pop_vb.add_theme_constant_override("separation", 6)
	pop.add_child(pop_vb)
	var header := HBoxContainer.new()
	var title_lbl := Label.new()
	title_lbl.text = "  " + title
	title_lbl.add_theme_color_override("font_color", C_ACCENT)
	title_lbl.add_theme_font_size_override("font_size", 16)
	title_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(title_lbl)
	# Prominent close button — explicit ✕ Close text + ESC hint.
	var close := Button.new()
	close.text = "✕  Close  (Esc)"
	close.add_theme_font_size_override("font_size", 13)
	close.custom_minimum_size = Vector2(140, 28)
	close.pressed.connect(_close_pane_modal.bind(dim))
	header.add_child(close)
	pop_vb.add_child(header)
	pop_vb.add_child(HSeparator.new())
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pop_vb.add_child(scroll)
	var body: Control = body_builder.call() as Control
	if body != null:
		body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		scroll.add_child(body)


# Dim background click handler — closes the modal when clicking
# outside the centered panel.
func _on_modal_dim_input(ev: InputEvent, dim: ColorRect) -> void:
	if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed:
		_close_pane_modal(dim)


# ── Card view modal ─────────────────────────────────────────────────
# Clicking a hand or tableau card opens this fullscreen-ish view:
# big art on the left, title + cost + flavor + effect summary on the
# right, with a prominent action button (▶ Play or ✦ Buy) and Cancel.
# Closes via the button, ✕, Esc, or click outside.
# Generic "card drawn / item taken" popup. Centered, with art on
# the left and title + flavor + body on the right. Click outside,
# Esc, or the Acknowledge button to dismiss. Stacks above the
# pane modal layer (z=110) so it doesn't trample any chooser.

# Visitor arrival popup. Pulls the next vid from
# `_visitor_arrival_queue` and shows a portrait + flavor modal so
# the arrival is visible regardless of what panel the player was
# looking at. Stacks above the gauntlet UI (z=110), dismissible via
# Esc, click-outside, the Acknowledge button, or the Minimize "—"
# button. Minimize closes without chaining; the player can re-click
# the visitor row to view their card. Acknowledge advances to the
# next queued arrival (if any).
# SIGNATURES (2026-09-12). The catalog's character themes name the
# gauntlet's visitor cast — the Drifter, the Twins, Drunk Uncle, the
# Bus Kid — and a visitor is never a `show` node; the board is the
# only place they appear. Their arrival card is the cue. Visitor ids
# carry a board-local suffix (john_frank, mackenzie_remote, maya_age_7)
# that the catalog's `chars` do not; the alias collapses them. The
# volume scope is lifted: the board runs under a vol 5 chapter and
# the Stranger's theme is vol 1's, Nicola's and Dante's vol 4's.
const _VISITOR_SIGNATURE_ALIAS := {
	"john_frank": "john", "john_as_regular": "john", "john_email": "john",
	"frasier_as_regular": "frasier",
	"mackenzie_remote": "mackenzie", "mackenzie_in_person": "mackenzie",
	"mackenzie_texts_priestess": "mackenzie",
	"the_bus_kid": "bus_kid", "maya_age_7": "maya_kid",
	"elicia_phone": "elicia",
	"dante_phone": "dante", "dante_at_the_helm": "dante",
	"alberto_phone": "alberto", "alberto_passing_through": "alberto",
	"alberto_for_dante": "alberto", "nicola_for_dante": "nicola",
	"antonio_first_sunday": "antonio", "antonio_phone_brief": "antonio",
	"antonio_phone_for_paul": "antonio",
	"anya_on_screen": "anya_recording", "anya_text": "anya_recording",
}


func _cue_visitor_signature(vid: String) -> void:
	if not AudioMgr.has_method("cue_signature"):
		return
	var key: String = String(_VISITOR_SIGNATURE_ALIAS.get(vid, vid))
	AudioMgr.cue_signature(key, true)


func _show_next_visitor_arrival() -> void:
	if _visitor_arrival_queue.is_empty():
		return
	var vid: String = String(_visitor_arrival_queue.pop_front())
	var v: Dictionary = _visitors_def.get(vid, {})
	var st: Dictionary = _visitors_state.get(vid, {})
	var name_s: String = String(v.get("name", vid))
	var pos_s: String = String(st.get("pos", "")).replace("_", " ")
	var hints: Array = v.get("pre_arrival_hints", [])
	# A thing ("stationary") doesn't walk in; it's just there now.
	var walk_in: String = "%s is here." if bool(v.get("stationary", false)) else "%s walks in."
	var flavor: String = String(hints[hints.size() - 1]) if not hints.is_empty() else walk_in % name_s
	var accent_hex: String = String(v.get("accent", "#c8a268"))
	# (Round 5: a debug line, "» popping arrival modal for …", was
	# going to the player's LOG; it reads as noise there.)
	print("[Gauntlet] arrival modal · %s" % name_s)
	_cue_visitor_signature(vid)
	# Tear down any prior drawn-card popup so this one stacks cleanly.
	var existing: Node = get_node_or_null("drawn_card_modal")
	if existing != null and is_instance_valid(existing):
		existing.queue_free()
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.78)
	# Force the dim to fill the viewport explicitly. Anchors relative
	# to the parent Control had been short-circuiting in some launch
	# paths, leaving the dim sized 0,0 and the modal visible without
	# its darkening backdrop. Top-level + explicit size = bulletproof.
	dim.top_level = true
	dim.position = Vector2.ZERO
	dim.size = get_viewport_rect().size
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.z_index = 110
	dim.name = "drawn_card_modal"
	dim.modulate = Color(1, 1, 1, 0)
	add_child(dim)
	var fade := create_tween()
	fade.tween_property(dim, "modulate:a", 1.0, 0.14).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	var view: Vector2 = get_viewport_rect().size
	var pop := PanelContainer.new()
	pop.add_theme_stylebox_override("panel", _make_panel_style())
	pop.size = Vector2(min(view.x * 0.66, 820.0), min(view.y * 0.74, 560.0))
	pop.position = (view - pop.size) * 0.5
	pop.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.add_child(pop)
	var root := HBoxContainer.new()
	root.add_theme_constant_override("separation", 16)
	pop.add_child(root)
	# Portrait
	var art_panel := PanelContainer.new()
	art_panel.add_theme_stylebox_override("panel", _make_panel_style())
	art_panel.custom_minimum_size = Vector2(320, 448)
	root.add_child(art_panel)
	var face_tex: Texture2D = _visitor_face_texture(vid)
	if face_tex:
		var img := TextureRect.new()
		img.texture = face_tex
		img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		img.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		img.size_flags_vertical = Control.SIZE_EXPAND_FILL
		art_panel.add_child(img)
	else:
		var ph := Label.new()
		ph.text = "(this card is still unpainted)"
		ph.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		ph.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		ph.add_theme_color_override("font_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.40))
		ph.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ph.size_flags_vertical = Control.SIZE_EXPAND_FILL
		art_panel.add_child(ph)
	# Info column
	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.size_flags_vertical = Control.SIZE_EXPAND_FILL
	info.add_theme_constant_override("separation", 10)
	root.add_child(info)
	var header_row := HBoxContainer.new()
	info.add_child(header_row)
	var arrived_lbl := Label.new()
	arrived_lbl.text = "✦  arrived"
	arrived_lbl.add_theme_color_override("font_color", Color(0.49, 1.0, 0.69))
	arrived_lbl.add_theme_font_size_override("font_size", 12)
	header_row.add_child(arrived_lbl)
	var min_btn := Button.new()
	min_btn.text = "—"
	min_btn.tooltip_text = "Minimize (the visitor stays on the board; reopen by clicking their row)"
	min_btn.add_theme_font_size_override("font_size", 14)
	min_btn.custom_minimum_size = Vector2(28, 22)
	min_btn.size_flags_horizontal = Control.SIZE_SHRINK_END
	header_row.add_child(min_btn)
	var title_lbl := Label.new()
	title_lbl.text = name_s
	title_lbl.add_theme_color_override("font_color", Color(accent_hex))
	title_lbl.add_theme_font_size_override("font_size", 24)
	title_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	info.add_child(title_lbl)
	var pos_lbl := Label.new()
	pos_lbl.text = "at " + pos_s.to_upper()
	pos_lbl.add_theme_color_override("font_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.6))
	pos_lbl.add_theme_font_size_override("font_size", 12)
	info.add_child(pos_lbl)
	if flavor != "":
		var flavor_rt := RichTextLabel.new()
		flavor_rt.bbcode_enabled = true
		flavor_rt.fit_content = true
		flavor_rt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		flavor_rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		flavor_rt.add_theme_color_override("default_color", Color(0.86, 0.82, 0.74))
		_rt_sizes(flavor_rt, 15)
		flavor_rt.text = "[i]" + flavor + "[/i]"
		info.add_child(flavor_rt)
	if v.has("mood"):
		var mood_lbl := Label.new()
		mood_lbl.text = "mood: " + String(v.get("mood", ""))
		mood_lbl.add_theme_color_override("font_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.55))
		mood_lbl.add_theme_font_size_override("font_size", 12)
		info.add_child(mood_lbl)
	if v.has("order_item"):
		var hint_rt := RichTextLabel.new()
		hint_rt.bbcode_enabled = true
		hint_rt.fit_content = true
		hint_rt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		hint_rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		hint_rt.add_theme_color_override("default_color", C_TEXT)
		hint_rt.add_theme_font_size_override("normal_font_size", 12)
		hint_rt.text = "[color=#7c8398][i]they'll have something for you when you LISTEN.[/i][/color]"
		info.add_child(hint_rt)
	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	info.add_child(spacer)
	var ack := Button.new()
	if _visitor_arrival_queue.is_empty():
		ack.text = "Acknowledge  (Esc / click outside)"
	else:
		ack.text = "Next →  (%d more arriving)" % _visitor_arrival_queue.size()
	ack.add_theme_font_size_override("font_size", 12)
	info.add_child(ack)
	# Acknowledge → fade out, insert-cut to where the visitor now
	# stands (the comic beat: read the arrival, look over, look
	# back), then chain to next arrival.
	var arrive_pos: String = String(st.get("pos", ""))
	var close_and_chain := func() -> void:
		var t := create_tween()
		t.tween_property(dim, "modulate:a", 0.0, 0.14).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		t.tween_callback(dim.queue_free)
		t.tween_callback(func() -> void: _insert_cut_to_space(arrive_pos, 1.7))
		t.tween_callback(_show_next_visitor_arrival)
	ack.pressed.connect(close_and_chain)
	# Click on dim (outside the panel) also acknowledges and chains.
	dim.gui_input.connect(func(ev: InputEvent) -> void:
		if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed:
			close_and_chain.call())
	# Minimize → close WITHOUT chaining; player can re-open via visitor row.
	# Also requeues nothing — the popped vid is just gone; remaining
	# queued arrivals carry on after the next user action that calls
	# _show_next_visitor_arrival (currently only at arrival time).
	min_btn.pressed.connect(func() -> void:
		var t := create_tween()
		t.tween_property(dim, "modulate:a", 0.0, 0.14).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		t.tween_callback(dim.queue_free))



func _show_drawn_card_popup(art_path: String, title: String, flavor: String, body: String, accent_hex: String) -> void:
	# Tear down any prior drawn-card popup (rapid-fire draws stack
	# cleanly).
	var existing: Node = get_node_or_null("drawn_card_modal")
	if existing != null and is_instance_valid(existing):
		existing.queue_free()
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.75)
	# Top-level + explicit viewport size — anchors-against-parent
	# was sometimes leaving the dim sized 0,0 and the popup floating
	# without its dark backdrop.
	dim.top_level = true
	dim.position = Vector2.ZERO
	dim.size = get_viewport_rect().size
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.z_index = 110
	dim.name = "drawn_card_modal"
	dim.modulate = Color(1, 1, 1, 0)
	add_child(dim)
	var fade := create_tween()
	fade.tween_property(dim, "modulate:a", 1.0, 0.14).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	var view: Vector2 = get_viewport_rect().size
	var pop := PanelContainer.new()
	pop.add_theme_stylebox_override("panel", _make_panel_style())
	# Unpainted cards (most Gravity cards) get no art panel: it was half
	# the popup, an empty box that read "(unpainted)" every turn.
	var tex: Texture2D = _load_texture_silent(art_path)
	if tex:
		pop.size = Vector2(min(view.x * 0.66, 820.0), min(view.y * 0.74, 560.0))
	else:
		pop.size = Vector2(min(view.x * 0.5, 560.0), min(view.y * 0.5, 320.0))
	pop.position = (view - pop.size) * 0.5
	pop.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.add_child(pop)
	var root := HBoxContainer.new()
	root.add_theme_constant_override("separation", 16)
	pop.add_child(root)
	if tex:
		# Card art
		var art_panel := PanelContainer.new()
		art_panel.add_theme_stylebox_override("panel", _make_panel_style())
		art_panel.custom_minimum_size = Vector2(320, 448)
		root.add_child(art_panel)
		var img := TextureRect.new()
		img.texture = tex
		img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		img.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		img.size_flags_vertical = Control.SIZE_EXPAND_FILL
		art_panel.add_child(img)
	# Info column
	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.size_flags_vertical = Control.SIZE_EXPAND_FILL
	info.add_theme_constant_override("separation", 10)
	root.add_child(info)
	var title_lbl := Label.new()
	title_lbl.text = title
	title_lbl.add_theme_color_override("font_color", Color(accent_hex))
	title_lbl.add_theme_font_size_override("font_size", 22)
	title_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	info.add_child(title_lbl)
	if flavor != "":
		var flavor_rt := RichTextLabel.new()
		flavor_rt.bbcode_enabled = true
		flavor_rt.fit_content = true
		flavor_rt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		flavor_rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		flavor_rt.add_theme_color_override("default_color", Color(0.86, 0.82, 0.74))
		flavor_rt.add_theme_font_size_override("normal_font_size", 13)
		flavor_rt.text = "[i]" + flavor + "[/i]"
		info.add_child(flavor_rt)
	if body != "":
		info.add_child(HSeparator.new())
		var body_rt := RichTextLabel.new()
		body_rt.bbcode_enabled = true
		body_rt.fit_content = true
		body_rt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		body_rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		body_rt.add_theme_color_override("default_color", C_TEXT)
		_rt_sizes(body_rt, 13)
		body_rt.text = body
		info.add_child(body_rt)
	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	info.add_child(spacer)
	var ack := Button.new()
	ack.text = "Acknowledge  (Esc / click outside)"
	ack.add_theme_font_size_override("font_size", 12)
	ack.pressed.connect(func() -> void:
		var t := create_tween()
		t.tween_property(dim, "modulate:a", 0.0, 0.14).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		t.tween_callback(dim.queue_free))
	info.add_child(ack)
	dim.gui_input.connect(func(ev: InputEvent) -> void:
		if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed:
			ack.emit_signal("pressed"))


func _open_visitor_view(vid: String) -> void:
	# Click-a-portrait card view for a single visitor — big art on
	# the left, name + bio + status + per-step beats on the right.
	var v: Dictionary = _visitors_def.get(vid, {})
	if v.is_empty():
		return
	var st: Dictionary = _visitors_state.get(vid, {})
	# Tear down any existing modal
	var existing: Node = get_node_or_null("pane_modal_dim")
	if existing != null and is_instance_valid(existing):
		existing.queue_free()
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.82)
	# Top-level + explicit viewport size so the dim is guaranteed to
	# cover the gauntlet UI regardless of parent rect.
	dim.top_level = true
	dim.position = Vector2.ZERO
	dim.size = get_viewport_rect().size
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.z_index = 100
	dim.name = "pane_modal_dim"
	dim.modulate = Color(1, 1, 1, 0)
	dim.gui_input.connect(_on_modal_dim_input.bind(dim))
	add_child(dim)
	var t_fade := create_tween()
	t_fade.tween_property(dim, "modulate:a", 1.0, 0.14).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	var view: Vector2 = get_viewport_rect().size
	var pop := PanelContainer.new()
	pop.add_theme_stylebox_override("panel", _make_panel_style())
	pop.size = Vector2(min(view.x * 0.78, 940.0), min(view.y * 0.82, 640.0))
	pop.position = (view - pop.size) * 0.5
	pop.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.add_child(pop)
	var root := HBoxContainer.new()
	root.add_theme_constant_override("separation", 18)
	pop.add_child(root)
	# Left: big face portrait
	var art_panel := PanelContainer.new()
	art_panel.add_theme_stylebox_override("panel", _make_panel_style())
	art_panel.custom_minimum_size = Vector2(360, 480)
	root.add_child(art_panel)
	var arrived: bool = st.get("arrived", false)
	var face_tex: Texture2D = _visitor_face_texture(vid) if arrived else null
	if face_tex:
		var img := TextureRect.new()
		img.texture = face_tex
		img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		img.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		img.size_flags_vertical = Control.SIZE_EXPAND_FILL
		art_panel.add_child(img)
	else:
		var ph := Label.new()
		if not arrived:
			ph.text = "(not yet arrived)"
		else:
			ph.text = "(this card is still unpainted)"
		ph.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		ph.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		ph.add_theme_color_override("font_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.4))
		ph.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ph.size_flags_vertical = Control.SIZE_EXPAND_FILL
		art_panel.add_child(ph)
	# Right: bio + status + per-step beats. The content can exceed the
	# fixed panel height (long sequences + order block), so it lives
	# in a ScrollContainer — same pattern as _open_pane_modal — with
	# the close button pinned below the scroll so it's always visible.
	var info_col := VBoxContainer.new()
	info_col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info_col.size_flags_vertical = Control.SIZE_EXPAND_FILL
	info_col.add_theme_constant_override("separation", 10)
	root.add_child(info_col)
	var info_scroll := ScrollContainer.new()
	info_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	info_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	info_col.add_child(info_scroll)
	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.add_theme_constant_override("separation", 10)
	info_scroll.add_child(info)
	# Name + mood
	var name_lbl := Label.new()
	name_lbl.text = String(v.get("name", vid)) if arrived else String(v.get("placeholder_name", "someone"))
	name_lbl.add_theme_color_override("font_color", Color(v.get("accent", "#c8a268")))
	name_lbl.add_theme_font_size_override("font_size", 26)
	info.add_child(name_lbl)
	if v.has("mood") and arrived:
		var mood_lbl := Label.new()
		mood_lbl.text = "mood: " + String(v.get("mood", ""))
		mood_lbl.add_theme_color_override("font_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.55))
		mood_lbl.add_theme_font_size_override("font_size", 12)
		info.add_child(mood_lbl)
	# Status line
	var status_rt := RichTextLabel.new()
	status_rt.bbcode_enabled = true
	status_rt.fit_content = true
	status_rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	status_rt.add_theme_color_override("default_color", C_TEXT)
	status_rt.add_theme_font_size_override("normal_font_size", 12)
	if st.get("connected", false):
		status_rt.text = "[color=#7cffb0]✓ connected[/color]"
	elif st.get("claimed_turn", -1) >= 0:
		var remaining: int = int(_setup.get("claim_turns_to_consume", 2)) - (_turn - int(st["claimed_turn"]))
		status_rt.text = "[color=#ff8060]✕ claimed — %d turn(s) until consumed[/color]" % max(0, remaining)
	elif arrived:
		var p_now: int = int(st.get("progress", 0))
		var labels: PackedStringArray = ["GREET", "LISTEN", "DELIVER", "SIT WITH"]
		var marks: PackedStringArray = []
		for i in labels.size():
			var prefix: String = "[color=#7cffb0]✓[/color] " if p_now > i else ("[color=#ffd07a]→[/color] " if p_now == i else "[color=#7c8398]·[/color] ")
			marks.append(prefix + labels[i])
		status_rt.text = "at [b]%s[/b]\n[color=#7c8398]Sequence:[/color] %s" % [String(st.get("pos", "?")).replace("_", " "), "  ".join(marks)]
	elif st.has("scheduled_turn"):
		var diff: int = int(st["scheduled_turn"]) - _turn
		status_rt.text = "[color=#7c8398]arrives in ~%d turns[/color]" % max(0, diff)
	info.add_child(status_rt)
	# Lore text (the visitor's defining truth) — shown if connected,
	# else the pre-arrival hint or a "?" line.
	var lore_rt := RichTextLabel.new()
	lore_rt.bbcode_enabled = true
	lore_rt.fit_content = true
	lore_rt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	lore_rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lore_rt.add_theme_color_override("default_color", Color(0.86, 0.82, 0.74))
	lore_rt.add_theme_font_size_override("normal_font_size", 13)
	if st.get("connected", false) and v.has("lore_text"):
		lore_rt.text = "[i]" + String(v["lore_text"]) + "[/i]"
	elif not arrived and v.has("pre_arrival_hints"):
		var hints: Array = v.get("pre_arrival_hints", [])
		if not hints.is_empty():
			var diff: int = int(st.get("scheduled_turn", 99)) - _turn
			var idx: int = clamp(hints.size() - 1 - max(0, diff), 0, hints.size() - 1)
			lore_rt.text = "[i]" + String(hints[idx]) + "[/i]"
	else:
		lore_rt.text = ""
	if lore_rt.text != "":
		info.add_child(lore_rt)
	info.add_child(HSeparator.new())
	# Per-step beats
	var beats_header := Label.new()
	beats_header.text = "  THE SEQUENCE"
	beats_header.add_theme_color_override("font_color", C_ACCENT)
	beats_header.add_theme_font_size_override("font_size", 12)
	info.add_child(beats_header)
	var steps_dict: Dictionary = v.get("steps", {})
	var verb_labels: Dictionary = v.get("verb_labels", {}) as Dictionary
	var cur_progress: int = int(st.get("progress", 0))
	for step_name in ["greet", "listen", "deliver", "sit_with"]:
		# Pomegranate Hour subjects override the step label
		# (greet → see, listen → voice, deliver → cut, sit_with → lock).
		# The internal step_name stays the same so engine accounting is
		# unaffected; only the displayed label changes.
		var display_label: String = String(verb_labels.get(step_name, step_name))
		# verb_labels may also be keyed by the new verb (e.g. lookup the
		# step's flavor under "lock" instead of "sit_with"). Try that as
		# a fallback when steps_dict doesn't have the standard key.
		var step_line: String = String(steps_dict.get(step_name, ""))
		if step_line == "" and display_label != step_name:
			step_line = String(steps_dict.get(display_label, ""))
		if step_line == "":
			var defaults: Dictionary = _step_defaults_by_mood.get(String(v.get("mood", "preoccupied")), {})
			step_line = String(defaults.get(step_name, ""))
		var step_idx: int = _step_index(step_name)
		var step_done: bool = cur_progress >= step_idx
		var bullet: String = "[color=#7cffb0]✓[/color]" if step_done else "[color=#7c8398]·[/color]"
		var step_rt := RichTextLabel.new()
		step_rt.bbcode_enabled = true
		step_rt.fit_content = true
		step_rt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		step_rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		step_rt.add_theme_color_override("default_color", C_TEXT)
		step_rt.add_theme_font_size_override("normal_font_size", 12)
		# Reveal only what's happened. Completed steps show flavor.
		# Next-up step shows only its label (vague). Steps beyond that
		# are even vaguer — no name, just a placeholder.
		if step_done:
			step_rt.text = "  %s [b]%s[/b]  [color=#7c8398][i]%s[/i][/color]" % [bullet, display_label.to_upper(), step_line]
		elif step_idx == cur_progress + 1:
			step_rt.text = "  %s [color=#c8a268]%s[/color]" % [bullet, display_label.to_upper()]
		else:
			step_rt.text = "  %s [color=#5e5650]· · ·[/color]" % bullet
		info.add_child(step_rt)
	# Order they want — kept hidden until they've actually ordered
	# (LISTEN done, progress >= 2). Until then it reads as "?".
	if arrived and v.has("order_item"):
		info.add_child(HSeparator.new())
		var order_rt := RichTextLabel.new()
		order_rt.bbcode_enabled = true
		order_rt.fit_content = true
		order_rt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		order_rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		order_rt.add_theme_color_override("default_color", C_TEXT)
		order_rt.add_theme_font_size_override("normal_font_size", 12)
		if cur_progress < 2:
			order_rt.text = "[b]ORDER:[/b]  [color=#7c8398][i]they haven't said yet.[/i][/color]"
		else:
			var ord_id: String = String(v["order_item"])
			var ord_item: Dictionary = _items_def.get(ord_id, {})
			if not ord_item.is_empty():
				order_rt.text = "[b]ORDER:[/b]  %s\n[color=#7c8398][i]%s[/i][/color]" % [ord_item.get("title", ord_id), ord_item.get("flavor", "")]
		info.add_child(order_rt)
	# Close button — outside the scroll (in info_col) so it stays
	# visible however long the scrolled content gets.
	var close := Button.new()
	close.text = "✕  Close  (Esc)"
	close.add_theme_font_size_override("font_size", 13)
	close.custom_minimum_size = Vector2(140, 32)
	close.pressed.connect(_close_pane_modal.bind(dim))
	info_col.add_child(close)


func _open_card_view(cid: String, mode: String) -> void:
	var card: Dictionary = _action_cards.get(cid, {})
	if card.is_empty():
		return
	# Tear down any existing modal so stacked opens can't trap input
	var existing: Node = get_node_or_null("pane_modal_dim")
	if existing != null and is_instance_valid(existing):
		existing.queue_free()
	# Dim background
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.82)
	dim.top_level = true
	dim.position = Vector2.ZERO
	dim.size = get_viewport_rect().size
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.z_index = 100
	dim.name = "pane_modal_dim"
	dim.modulate = Color(1, 1, 1, 0)
	dim.gui_input.connect(_on_modal_dim_input.bind(dim))
	add_child(dim)
	var fade_in := create_tween()
	fade_in.tween_property(dim, "modulate:a", 1.0, 0.14).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)

	# Centered horizontal panel
	var view: Vector2 = get_viewport_rect().size
	var pop := PanelContainer.new()
	pop.add_theme_stylebox_override("panel", _make_panel_style())
	pop.size = Vector2(min(view.x * 0.78, 940.0), min(view.y * 0.82, 640.0))
	pop.position = (view - pop.size) * 0.5
	pop.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.add_child(pop)

	var root := HBoxContainer.new()
	root.add_theme_constant_override("separation", 18)
	pop.add_child(root)

	# Left column: card art panel (5:7 framing)
	var art_panel := PanelContainer.new()
	art_panel.add_theme_stylebox_override("panel", _make_panel_style())
	art_panel.custom_minimum_size = Vector2(380, 532)
	root.add_child(art_panel)
	var art_tex: Texture2D = _load_texture_silent(_art_path_card(cid))
	if art_tex == null:
		art_tex = CARD_FACE.face(cid, _action_cards.get(cid, {}), _arcana_id)
	if art_tex:
		var img := TextureRect.new()
		img.texture = art_tex
		img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		img.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		img.size_flags_vertical = Control.SIZE_EXPAND_FILL
		# Procedural faces are chunky pixels — keep them crisp when
		# the view scales them up.
		img.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		art_panel.add_child(img)
	else:
		var ph := Label.new()
		ph.text = "(the painter has not gotten to this one)"
		ph.add_theme_color_override("font_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.4))
		ph.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		ph.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		ph.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		art_panel.add_child(ph)

	# Right column: info (scrollable — long effect summaries can exceed
	# the fixed panel height; same pattern as _open_pane_modal) with
	# the action row pinned below the scroll, always visible.
	var info_col := VBoxContainer.new()
	info_col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info_col.size_flags_vertical = Control.SIZE_EXPAND_FILL
	info_col.add_theme_constant_override("separation", 10)
	root.add_child(info_col)
	var info_scroll := ScrollContainer.new()
	info_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	info_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	info_col.add_child(info_scroll)
	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.add_theme_constant_override("separation", 10)
	info_scroll.add_child(info)

	var title := Label.new()
	title.text = card.get("title", cid)
	title.add_theme_color_override("font_color", C_ACCENT)
	title.add_theme_font_size_override("font_size", 26)
	info.add_child(title)

	var cost: int = int(card.get("time_cost", 1))
	var price: int = _buy_price(card) if mode == "buy" else cost
	var cost_line := RichTextLabel.new()
	cost_line.bbcode_enabled = true
	cost_line.fit_content = true
	cost_line.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cost_line.add_theme_color_override("default_color", C_TEXT)
	cost_line.add_theme_font_size_override("normal_font_size", 13)
	if mode == "buy":
		cost_line.text = "[b]Buy:[/b] %d Time     [b]Plays for:[/b] %d Time" % [price, cost]
	else:
		cost_line.text = "[b]Cost:[/b] %d Time" % cost
	info.add_child(cost_line)

	# Why-blocked line — when the Play button below is disabled, say
	# why right here instead of leaving the player to hover-hunt.
	if mode == "play":
		var why_blocked_view: String = _why_blocked_play(card)
		if why_blocked_view != "":
			var blocked_rt := RichTextLabel.new()
			blocked_rt.bbcode_enabled = true
			blocked_rt.fit_content = true
			blocked_rt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			blocked_rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			blocked_rt.add_theme_color_override("default_color", Color(1.0, 0.50, 0.39))
			blocked_rt.add_theme_font_size_override("normal_font_size", 12)
			blocked_rt.text = "[b]Can't play:[/b] %s" % why_blocked_view
			info.add_child(blocked_rt)

	var flavor_label: String = String(card.get("flavor", ""))
	if flavor_label != "":
		var flavor := RichTextLabel.new()
		flavor.bbcode_enabled = true
		flavor.fit_content = true
		flavor.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		flavor.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		flavor.add_theme_color_override("default_color", Color(0.86, 0.82, 0.74))
		flavor.add_theme_font_size_override("normal_font_size", 13)
		flavor.text = "[i]" + flavor_label + "[/i]"
		info.add_child(flavor)

	info.add_child(HSeparator.new())

	var eff_title := Label.new()
	eff_title.text = "  EFFECT"
	eff_title.add_theme_color_override("font_color", C_ACCENT)
	eff_title.add_theme_font_size_override("font_size", 12)
	info.add_child(eff_title)
	var effects := RichTextLabel.new()
	effects.bbcode_enabled = true
	effects.fit_content = true
	effects.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	effects.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	effects.add_theme_color_override("default_color", C_TEXT)
	effects.add_theme_font_size_override("normal_font_size", 12)
	var summary: String = _card_summary(card)
	if summary == "":
		summary = "(no mechanical effect — flavor-only)"
	effects.text = summary
	info.add_child(effects)

	# Action row — outside the scroll (in info_col) so Play / Buy /
	# Cancel stay reachable however long the scrolled content gets.
	var actions := HBoxContainer.new()
	actions.add_theme_constant_override("separation", 10)
	info_col.add_child(actions)
	var cancel := Button.new()
	cancel.text = "✕  Cancel  (Esc)"
	cancel.add_theme_font_size_override("font_size", 13)
	cancel.custom_minimum_size = Vector2(130, 36)
	cancel.pressed.connect(_close_pane_modal.bind(dim))
	actions.add_child(cancel)
	var spacer2 := Control.new()
	spacer2.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	actions.add_child(spacer2)

	var can_act: bool = false
	var act_label: String = ""
	if mode == "play":
		can_act = _can_play_card(card) and (_phase == Phase.ACTION) and (_time >= cost) and not _game_over
		act_label = "▶  Play  (%d Time)" % cost
	else:
		can_act = (_phase == Phase.PLANNING) and (_time >= price) and not _game_over
		act_label = "✦  Buy  (%d Time)" % price
	var act_btn := Button.new()
	act_btn.text = act_label
	act_btn.add_theme_font_size_override("font_size", 14)
	act_btn.custom_minimum_size = Vector2(180, 36)
	act_btn.disabled = not can_act
	# Modal owns the play/buy — close modal first, then resolve the
	# card so the player sees their stat pulses + meeple tween
	# happen in the now-clean main view.
	act_btn.pressed.connect(func() -> void:
		_close_pane_modal(dim)
		if mode == "play":
			_on_play_card(cid)
		else:
			_on_buy_card(cid))
	act_btn.set_meta("pad_default", true)
	actions.add_child(act_btn)


func _make_track_label(text: String) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_color_override("font_color", C_TEXT)
	l.add_theme_font_size_override("font_size", 12)
	l.mouse_filter = Control.MOUSE_FILTER_STOP
	return l


# Inertia mood — based on the setup JSON's inertia_thresholds, which
# is the canonical "what does this level feel like" ladder. Falls
# back to a generic line if no thresholds defined.
func _inertia_mood(level: int) -> String:
	var thresholds: Array = _setup.get("inertia_thresholds", [])
	if thresholds.is_empty():
		return "%s %d / %d — the room's hold on you. At %d the run ends." % [_inertia_name(), level, _inertia_cap(), _inertia_cap()]
	var matched: Dictionary = {}
	for t: Dictionary in thresholds:
		if int(t.get("level", 0)) <= level:
			matched = t
	var label: String = String(matched.get("label", "")) if not matched.is_empty() else ""
	# Rich tooltip — current label + a sense of the next step
	var out: PackedStringArray = []
	out.append("%s %d / %d" % [_inertia_name(), level, _inertia_cap()])
	if label != "":
		out.append("\"" + label + "\"")
	# What's coming
	var next_t: Dictionary = {}
	for t: Dictionary in thresholds:
		if int(t.get("level", 0)) > level:
			next_t = t
			break
	if not next_t.is_empty():
		var diff: int = int(next_t.get("level", 12)) - level
		out.append("In %d more tick%s: %s" % [diff, "" if diff == 1 else "s", String(next_t.get("label", ""))])
	out.append("")
	if _arcana_id == "fool":
		out.append("Inertia is the room's hold on you. At %d the loop closes — the 24-hour diner of the soul." % _inertia_cap())
	else:
		out.append("%s is the room's hold on you. At %d the run ends." % [_inertia_name(), _inertia_cap()])
	return "\n".join(out)


# Sanity mood — invented tier descriptions since the setup JSON
# doesn't enumerate them. Max 5.
func _sanity_mood(h: int) -> String:
	var line: String = ""
	if h >= 5:
		line = "Steady. Cloth in hand, feet on the floor."
	elif h == 4:
		line = "A little thin. The fluorescent above the booth flickers when you do."
	elif h == 3:
		line = "Tired enough you almost don't notice the time."
	elif h == 2:
		line = "Wrong already, like a missed step on a familiar stair."
	elif h == 1:
		line = "A breath from the loop closing. Find somewhere to settle."
	else:
		line = "Gone. Faith hasn't moved."
	return "Sanity %d / %d\n\"%s\"\n\nA Short Rest steadies you. The room — fluorescents, looping clocks, voices you almost recognize — wears it down." % [h, _sanity_max, line]


# ── Board rendering ──────────────────────────────────────────────────

func _render_board() -> void:
	# Top of the rendering pipeline. Routes to FP or top-down map
	# depending on _view_mode + fullscreen state. Fullscreen always
	# goes to the top-down map; normal mode prefers FP if art exists,
	# otherwise falls back to the top-down map.
	if _board_content == null:
		return
	# Atmosphere hooks — fire once per actual movement / stat shift.
	_log_arrival_beat_if_changed()
	_log_pressure_tier_crossings()
	var was_backdrop: bool = _fp_backdrop
	_fp_backdrop = not (_board_fullscreen or _view_mode == "map")
	if _fp_backdrop:
		var has_3d: bool = false
		var host_b: Node = _find_gauntlet_host()
		if host_b != null and host_b.has_method("get_fp_camera_for_space"):
			has_3d = true
		else:
			var sc_b: String = _LOCATION_SCENE_PATHS.get(_location_id, "")
			has_3d = sc_b != "" and _locale_scene_ready(sc_b) and not _standalone_fp_camera_for_space(_player_pos).is_empty()
		_fp_backdrop = has_3d or ResourceLoader.exists(_art_path_fp(_player_pos))
	if was_backdrop != _fp_backdrop:
		_relayout_hud()
	if _board_fullscreen or _view_mode == "map":
		_render_topdown_map()
		return
	# FP mode — four-tier fallback:
	#   1. HOST 3D — if the GauntletHost is in the tree (gauntlet
	#      launched from inside its walkable locale), render LIVE
	#      from the host's World3D via a shared-world SubViewport.
	#   2. STANDALONE 3D — gauntlet launched from Gallery / menu
	#      (no host loaded). Load the location's locale .tscn into
	#      the SubViewport's OWN World3D and position a camera per
	#      the embedded SPACE_VANTAGES table below. Same visual
	#      result as the host path — just costs a one-time locale
	#      load on gauntlet start.
	#   3. Painted PNG fallback.
	#   4. Top-down map.
	var host: Node = _find_gauntlet_host()
	if host != null and host.has_method("get_fp_camera_for_space"):
		var cam_spec: Dictionary = _data_fp_camera(_player_pos)
		if cam_spec.is_empty():
			cam_spec = host.get_fp_camera_for_space(_player_pos)
		if not cam_spec.is_empty():
			_render_fp_3d(cam_spec, null)
			return
	# Standalone — fetch coords from embedded table, load locale.
	var standalone_spec: Dictionary = _standalone_fp_camera_for_space(_player_pos)
	var standalone_scene: String = _LOCATION_SCENE_PATHS.get(_location_id, "")
	if not standalone_spec.is_empty() and standalone_scene != "" and _locale_scene_ready(standalone_scene):
		_render_fp_3d(standalone_spec, standalone_scene)
		return
	if ResourceLoader.exists(_art_path_fp(_player_pos)):
		_render_fp()
	else:
		_render_topdown_map()


# Embedded per-location SPACE → (blender_x, blender_y, yaw_deg)
# tables. Mirrors each GauntletHost's SPACE_MAP so the gauntlet can
# render in 3D when launched standalone (no host loaded). When you
# update a host's SPACE_MAP, copy the change here too — single
# source of truth would be nicer but the host has scene-tree
# specifics (player NodePath etc.) that don't make sense in a
# shared resource. tools/audit/space_map_audit.py holds the three
# copies (this, the host, the location JSON) to each other and is a
# suite gate — the instruction above is no longer on trust.
#
# THREE locations are known-divergent and declared in that audit:
# ember_ash_office, roberts_house and the_hierophant_circuit have host
# SPACE_MAPs describing an EARLIER staging of the same place. The game
# tries the host first and falls back here, so those boards run on this
# table; do not "sync" them without deciding which staging is live.
const _LOCATION_SCENE_PATHS := {
	"dambrosios":          "res://scenes/locales/diner.tscn",
	# The Magician board loaded the LEGACY SHELL (locales/cathedral,
	# 30 nodes, no markers, dead GLB path) while the model-chapter
	# set lived at scenes/cathedral.tscn — the roberts/ember class.
	"cathedral":           "res://scenes/cathedral.tscn",       # Magician
	"elicia_bungalow":     "res://scenes/locales/bungalow.tscn",        # Priestess
	"riverboat_interior":  "res://scenes/locales/riverboat_interior.tscn", # Empress / Emperor / Hierophant
	# roberts_kitchen.tscn is a commercial kitchen — the Wheel's
	# board walks the whole HOUSE (loom, tapestry, garden).
	"roberts_house":       "res://scenes/locales/roberts_house.tscn",
	# houston_office.tscn is John's Houston cubicle office; the
	# Chariot's board is the EMBER & ASH renovation (back stair,
	# cypress beam, corner window) — its own locale.
	"ember_ash_office":    "res://scenes/locales/ember_ash_office.tscn",
	"the_hierophant_circuit": "res://scenes/locales/hierophant_circuit.tscn", # V Hierophant · id carries the "the_"
	# 2026-06-21 Major-Arcana sweep — every reversed-card scenario
	# now lands in its own interior.
	"roadside_chapel":         "res://scenes/locales/roadside_chapel.tscn",        # VI Lovers
	"lacombe_service_garage":  "res://scenes/locales/lacombe_service_garage.tscn", # VII Chariot
	"carnival_lot":            "res://scenes/locales/carnival_lot.tscn",           # VIII Strength
	"bayou_lighthouse":        "res://scenes/locales/bayou_lighthouse.tscn",       # IX Hermit
	"le_roulant_casino":       "res://scenes/locales/le_roulant_casino.tscn",      # X Wheel
	"courthouse_chamber":      "res://scenes/locales/courthouse_chamber.tscn",     # XI Justice
	"simon_apartment":         "res://scenes/locales/simon_apartment.tscn",        # XII Hanged Man
	"asylum_ward_c":           "res://scenes/locales/asylum_ward_c.tscn",          # XIII Death
	"mixing_glass":            "res://scenes/locales/mixing_glass.tscn",           # XIV Temperance
	"daigles_roadhouse":       "res://scenes/locales/daigles_roadhouse.tscn",      # XV Devil
	"wgur_transmitter_shack":  "res://scenes/locales/wgur_transmitter_shack.tscn", # XVI Tower
	"christian_ice_co":        "res://scenes/locales/christian_ice_co.tscn",       # XVII Star
	"static_drive_in":         "res://scenes/locales/static_drive_in.tscn",        # XVIII Moon
	"solenade_garden":         "res://scenes/locales/solenade_garden.tscn",        # XIX Sun
	"parish_cemetery":         "res://scenes/locales/parish_cemetery.tscn",        # XX Judgement
	"frog_knows_best":         "res://scenes/locales/frog_knows_best.tscn",        # XXI World
}

const _STANDALONE_SPACE_VANTAGES := {
	# ── 2026-08-19 · the three top-down-only locations get FP ──
	# Computed from recorded builder geometry (stand backed off
	# toward the room's mass center, yaw facing the station).
	# floor_z = -0.75 trims the +2.30 eye constant to ~1.55m for
	# house-scale rooms. Spaces with NO geometry (ember's warehouse
	# floor / alley / salvage, the circuit's D'Ambrosio's + armory
	# + riverfront, robertses' driveway oil spot aside) keep the
	# top-down fallback DELIBERATELY until their sets are built.
	"roberts_house": {
		"kitchen_faucet": [2.11, 4.88, -0.75, 42.1],
		"kitchen_window": [1.95, 4.93, -0.75, 45.6],
		"kitchen_table": [1.03, 2.84, -0.75, -23.5],
		"front_hallway": [0.30, 2.20, -0.75, -86.4],
		"front_door": [0.84, 1.65, -0.75, -68.5],
		"driveway": [-0.68, -4.27, -0.75, -97.0],
		"living_room": [-0.38, 3.01, -0.75, -164.0],
		"the_loom": [0.25, 3.63, -0.75, 88.3],
		"back_hallway": [-1.45, 3.61, -0.75, 165.8],
		"the_tapestry": [-3.33, 4.46, -0.75, 160.3],
		"back_door": [-0.95, 4.69, -0.75, 128.3],
		"garden": [0.16, 5.00, -0.75, 92.3],
	},
	"ember_ash_office": {
		# Office level (mezzanine floor z=0; -0.75 trims the eye)
		"leaded_window": [-0.28, 1.82, -0.75, -81.1],
		"desk": [-0.22, 1.52, -0.75, 99.3],
		"office_door": [0.69, 1.41, -0.75, -46.5],
		"back_stair": [-1.07, 1.86, -0.75, -134.4],
		"cypress_beam": [-1.98, 2.35, -0.75, 7.2],
		# Warehouse + street level (floor z=-4.5; draft 2 build) —
		# interior stands eye ~1.55, street stands eye 2.30.
		"warehouse_floor": [0.0, 8.5, -5.25, -90.0],
		"salvage_piles": [-3.65, 8.23, -5.25, 141.0],
		"kitchen_rough_in": [4.33, 10.35, -5.25, 48.0],
		"front_stair": [1.72, 5.64, -5.25, 7.7],
		"back_alley": [0.5, 15.8, -5.25, -43.0],
		"sidewalk": [2.5, -3.4, -4.50, 152.0],
		"corner_across": [-8.24, -3.76, -4.50, -131.6],
	},
	"the_hierophant_circuit": {
		"church_steps": [-0.25, -2.01, 0.0, -85.2],
		"the_black_car": [-2.18, -7.22, 0.0, -96.5],
		"park_bandstand": [-0.22, 14.51, 0.0, 86.5],
		# Draft-2 stations (2026-08-19): nave, armory, riverfront,
		# and D'Ambrosio's riverboat. Boat-deck entries use
		# floor_z=0.67 (main deck at z~1.42 minus the 0.75 trim).
		"church_interior": [0.0, -1.5, -0.75, 90.0],
		"old_armory": [-10.28, 9.48, 0.0, -171.9],
		"riverfront": [1.97, 29.91, 0.0, 85.2],
		"dambrosios_curb": [-1.03, 31.93, 0.0, 93.8],
		"dambrosios_dining_room": [2.65, 34.60, 0.67, 84.5],
		"table_17": [10.0, 35.0, 0.67, -2.0],
		"dambrosios_kitchen": [7.5, 36.3, 0.67, 51.0],
		"back_corridor": [10.98, 36.71, 0.67, 67.6],
	},
	"dambrosios": {
		"parking_lot":    [+12.0,  +0.0, 180.0],
		"hostess_stand":  [+7.0,   -0.7, 180.0],   # podium centered in the entry post-playtest
		"back_door":      [-7.5,   -5.5,  90.0],
		"bar":            [-12.0,  +4.5, 270.0],
		# 2026-09-11 drift fix: booths are numbered SOUTH→NORTH in
		# build_diner.py (Booth_1 at by −3.75, Booth_6 at +3.75). This
		# mirror had 1 and 6 swapped, so a standalone board walked the
		# player to the wrong end of the alcove row.
		"booth_1":        [-7.95,  -3.75, 0.0],
		"kitchen_alcove": [-6.0,   -5.0,  90.0],
		"grill":          [-4.75,  -5.55, 90.0],
		"dish_station":   [+4.0,   -5.55, 90.0],
		"order_window":   [-5.5,   -3.95, 90.0],
		"booth_4":        [-7.95,  +0.75,  0.0],
		"booth_6":        [-7.95,  +3.75,  0.0],
		"counter":        [-0.85,  -4.1, 159.0],   # John behind counter, gaze NE
		                                            # across the dining floor.
		                                            # User-captured 2026-06-21.
		"bar_stools":     [-10.5,  +3.5, 270.0],
		"under_counter":  [+0.0,   -3.5,  90.0],
		"jukebox":        [-7.55,  +4.2,  90.0],   # (pass 391) with the jukebox, the main room's NW corner
		"bell":           [-4.5,   -3.5,  90.0],
		"pay_phone":      [+2.32,  +7.27, 180.0],
		"cig_machine":    [+2.32,  +7.5,  180.0],
		"register":       [-3.6,   -3.5,  90.0],
		"bathroom":       [+7.0,   -4.7,  90.0],
		"card_wall":      [+0.0,   +8.28, 270.0],
		"river_window":   [-15.0,  +0.0,   0.0],
		"precipice_door": [+1.20,  +8.4,  90.0],   # hidden door at the back of the hallway
	},
	# Cathedral (Magician) — mirrors CathedralGauntletHost.SPACE_MAP
	"cathedral": {
		"warehouse_bay":  [+0.0,  +9.0, 270.0],
		"river_window":   [-11.5, +0.0,   0.0],
		"roof_hatch":     [+0.0,  +0.0,  90.0],
		"magician":       [+0.0,  -3.0,  90.0],   # WORKBENCH — scenario start
		"fool":           [-4.0,  +5.5, 270.0],
		"priestess":      [-7.0,  +5.5, 270.0],
		"empress":        [-6.0,  +7.5, 270.0],
		"emperor":        [-3.0,  +7.0, 270.0],
		"hierophant":     [-10.5, +3.0,   0.0],
		"lovers":         [+4.0,  +5.5, 270.0],
		"chariot":        [+5.0,  +2.0, 180.0],
		"strength":       [-4.0,  +4.0,  90.0],
		"hermit":         [+0.6,  -3.4,  90.0],
		"wheel":          [-6.0,  -2.0,  90.0],
		"justice":        [-8.5,  -1.5,   0.0],
		"hanged_man":     [-3.0,  -2.0,  90.0],
		"death":          [-7.5,  -7.0,  90.0],
		"temperance":     [+5.0,  -3.0, 180.0],
		"devil":          [+8.0,  -5.0, 180.0],
		"tower":          [+6.0,  -2.0,  90.0],
		# 2026-09-11 drift fix: the last five arcana stations existed in
		# CathedralGauntletHost but never reached this mirror, so a
		# standalone Magician board had no vantage for them.
		"star":           [-5.0,  -3.0,  90.0],   # cold LED rig
		"moon":           [-4.0,  -6.0,  90.0],   # reflecting pool, facing north
		"sun":            [+2.0,  -7.0,  90.0],   # sodium-vapor lamp + chair
		"judgement":      [-1.5,  -7.0,  90.0],   # blank stage
		"world":          [+10.0, +0.0, 180.0],   # wireframe globe armature
	},
	# Elicia's bungalow (Priestess) — mirrors BungalowGauntletHost.SPACE_MAP
	"elicia_bungalow": {
		"living_room":        [-0.5,  +1.6,  90.0],
		"the_studio":         [+2.8,  +2.4, 180.0],
		"the_editing_desk":   [+3.7,  +1.3,  90.0],   # scenario start
		"the_bookshelf":      [+0.6,  +2.6,   0.0],
		"the_kitchen":        [+2.5,  +4.2,  90.0],
		"the_bedroom":        [-3.0,  +4.0,  90.0],
		"the_bathroom":       [-3.4,  +0.8, 180.0],
		"the_storage_closet": [+0.4,  +1.6,  90.0],
		"the_porch":          [+0.0,  -1.2, 270.0],
		"the_back_yard":      [+0.0,  +8.0,  90.0],
		"front_door":         [+0.0,  -0.6,  90.0],
		"back_gate":          [-4.4,  +9.4,  90.0],
		"roof":               [+1.0,  +2.0,  90.0],
	},
	# Riverboat (Empress / Emperor) — mirrors RiverboatGauntletHost.SPACE_MAP.
	# 4-element entries: [x, y, floor_z, yaw]. Three decks.
	"riverboat_interior": {
		# UPPER DECK (Z=5.10 — RiverboatGauntletHost.UPPER_FLOOR_Z)
		"helm":               [+0.0, -2.4,  5.10,  90.0],
		"office_staircase":   [+3.0, -3.0,  5.10, 270.0],
		# MAIN DECK (Z=2.50)
		"maitre_d_stand":     [+0.0, -8.5,  2.50,  90.0],
		"main_dining_room":   [-1.0, -3.0,  2.50,  90.0],
		"private_dining":     [-4.0, +3.0,  2.50,  90.0],
		"table_17":           [-4.5, -0.7,  2.50, 180.0],
		"sammys_bar":         [+3.5,  0.0,  2.50,   0.0],
		"the_pass":           [+1.5, +5.0,  2.50,  90.0],
		"kitchen":            [+0.0, +8.0,  2.50,  90.0],
		"side_door":          [+5.6, -3.0,  2.50,   0.0],
		"gangway":            [+0.0, -11.0, 2.50, 270.0],
		# LOWER DECK (Z=0.00)
		"back_corridor":      [+0.0, +6.0,  0.00, 270.0],
		"catering_office":    [-4.5, -1.5,  0.00,   0.0],
		"the_card_room":      [-1.0, -1.0,  0.00,  90.0],
		"the_back_room":      [+2.5, -1.0,  0.00,  90.0],
		"staff_locker_room":  [+4.5, -1.0,  0.00,   0.0],
		"staff_exit":         [+5.0, -5.0,  0.00, 270.0],
	},
	# 2026-06-21 — mirrors of the 16 new arcana hosts' SPACE_MAPs.
	# Entries are 3-element [x, y, yaw] (single-floor locales).
	# Authoritative source: scripts/*GauntletHost.gd SPACE_MAP.
	"roadside_chapel": {
		"altar":        [+0.00, +5.80, 270.0],
		"pew_front":    [+0.00, +2.00,  90.0],
		"pew_rear":     [+0.00, +3.80,  90.0],
		"votive_rack":  [+1.40, +5.60, 180.0],
		"statue_niche": [+2.20, +3.40, 180.0],
		"bell_pull":    [-2.10, +0.60,   0.0],
		"narthex":      [+0.00, +0.40,  90.0],
	},
	"le_roulant_casino": {
		"roulette_table": [+0.00, +4.50,  90.0],
		"slot_bank":      [-4.50, +3.20,   0.0],
		"cashier_cage":   [+3.50, +8.50,  90.0],
		"neon_sign":      [+0.00, +3.00,  90.0],
		"plaza_center":   [+0.00, +6.00,  90.0],
		"front_door":     [+0.00, +0.40,  90.0],
	},
	"mixing_glass": {
		"bar_stool_mid": [+1.05, +5.60,   0.0],
		"bar_stool_w":   [-1.05, +5.60, 180.0],
		"backbar":       [+0.00, +8.40, 270.0],
		"booth_1":       [-1.60, +1.20,   0.0],
		"booth_2":       [-1.60, +3.00,   0.0],
		"booth_3":       [-1.60, +4.80,   0.0],
		"booth_4":       [-1.60, +6.60,   0.0],
		"neon_open":     [-1.40, +7.80, 270.0],
		"alley_door":    [+0.00, +0.40,  90.0],
	},
	"daigles_roadhouse": {
		"bar":           [+0.00, +5.40,  90.0],
		"bar_stool":     [+0.00, +5.60, 270.0],
		"pool_table":    [+1.50, +3.20,  90.0],
		"jukebox":       [-4.10, +4.20,   0.0],
		"gator_head":    [+2.30, +6.80,  90.0],
		"schlitz_neon":  [+0.00, +6.80,  90.0],
		"front_door":    [+0.00, +0.40,  90.0],
	},
	"static_drive_in": {
		"counter":        [-1.60, +3.20, 270.0],
		"popcorn":        [+1.00, +3.20, 270.0],
		"soda_fountain":  [-0.80, +3.10, 270.0],
		"candy_case":     [+0.20, +3.20, 270.0],
		"picture_window": [+0.00, +4.60,  90.0],
		"lot_porch":      [+0.00, +0.40,  90.0],
	},
	"lacombe_service_garage": {
		"bay_lift":     [-2.50, +4.50,   0.0],
		"tow_truck":    [+2.50, +4.50, 180.0],
		"pegboard":     [+0.00, +7.80, 270.0],
		"toolbox":      [-1.40, +8.20, 270.0],
		"pump_island":  [+0.00, -1.20,  90.0],
		"vending":      [+4.30, +1.00,   0.0],
	},
	"carnival_lot": {
		"merry_go_round": [+6.00, +0.00,   0.0],
		"big_top":        [-6.00, +0.00,   0.0],
		"ticket_booth":   [+0.00, +7.00, 270.0],
		"lion_cage":      [-1.50, -5.50,  90.0],
		"banner_posts":   [-3.50, -7.00,  90.0],
		"front_gate":     [+0.00, -9.00,  90.0],
	},
	"bayou_lighthouse": {
		"writing_desk":  [+1.60, -0.20, 180.0],
		"bunk":          [+0.00, -1.60,  90.0],
		"spiral_stair":  [-0.60, -0.60,   0.0],
		"n_window":      [+0.00, +2.30,  90.0],
		"lens_hatch":    [+0.00, +0.80,  90.0],
		"door":          [+0.00, -2.30,  90.0],
	},
	"courthouse_chamber": {
		"judge_bench":      [+0.00,  +9.80, 270.0],
		"witness_stand":    [+2.40,  +9.60, 180.0],
		"jury_box":         [-3.70,  +6.00,   0.0],
		"plaintiff_table":  [-1.50,  +5.50,  90.0],
		"defense_table":    [+1.50,  +5.50,  90.0],
		"pew_front":        [+0.00,  +1.50,  90.0],
		"bar_rail":         [+0.00,  +4.20,  90.0],
		"flag_us":          [+3.20, +11.40, 180.0],
		"flag_state":       [-3.20, +11.40,   0.0],
		"rear_door":        [+0.00,  +0.40,  90.0],
	},
	"simon_apartment": {
		"armchair":      [+0.50, +2.40, 180.0],
		"bed":           [+1.40, +5.70, 180.0],
		"kitchenette":   [-1.80, +2.40,   0.0],
		"tv":            [-0.50, +2.20,   0.0],
		"tipped_chair":  [-1.20, +3.20,  90.0],
		"hanging_boot":  [-2.30, +5.50,   0.0],
		"front_window":  [+0.00, +0.80, 270.0],
		"front_door":    [+1.80, +0.40,  90.0],
	},
	"asylum_ward_c": {
		"nurses_station": [+0.00,  +7.00,  90.0],
		"ward_1":         [-2.40,  +1.40,   0.0],
		"ward_2":         [-2.40,  +3.80,   0.0],
		"ward_3":         [-2.40,  +6.20,   0.0],
		"ward_4":         [-2.40,  +8.60,   0.0],
		"ward_5":         [-2.40, +11.00,   0.0],
		"gurney":         [+0.40, +11.00, 180.0],
		"wheelchair":     [-1.20,  +1.50,  90.0],
		"cupola_below":   [+0.00, +13.20,  90.0],
		"corridor_s":     [+0.00,  +0.40,  90.0],
	},
	"wgur_transmitter_shack": {
		"operator_desk": [-0.40, +1.40,  90.0],
		"rack_a":        [-2.20, +1.20,   0.0],
		"rack_b":        [-2.20, +2.00,   0.0],
		"rack_c":        [-2.20, +2.80,   0.0],
		"patch_panel":   [+2.20, +2.20, 180.0],
		"mic_stand":     [-0.70, +1.40,  90.0],
		"n_window":      [+0.00, +3.80,  90.0],
		"door":          [+0.00, +0.40,  90.0],
	},
	"christian_ice_co": {
		"retail_counter":   [+0.00,  +2.40, 270.0],
		"block_freezer":    [+0.00,  +3.80,  90.0],
		"chest_freezer_a": [-3.90,  +4.50,   0.0],
		"chest_freezer_b": [-3.90,  +6.30,   0.0],
		"chest_freezer_c": [-3.90,  +8.10,   0.0],
		"compressor_1":     [+1.80,  +6.50, 180.0],
		"brine_tank":       [+1.80,  +8.50, 180.0],
		"dock_door":        [+0.00, +10.60, 270.0],
		"storefront":       [+0.00,  +0.40,  90.0],
	},
	"solenade_garden": {
		"central_oak":    [+0.00, +0.00,  90.0],
		"sundial":        [+0.00, -3.40,  90.0],
		"bench_n":        [+0.00, +7.40, 270.0],
		"bench_s":        [+0.00, -7.40,  90.0],
		"bench_e":        [+7.40, +0.00, 180.0],
		"bench_w":        [-7.40, +0.00,   0.0],
		"pergola_arch":   [+0.00, +7.80, 270.0],
		"flowerbed_ne":   [+3.00, +3.00,   0.0],
		"flowerbed_nw":   [-3.00, +3.00,   0.0],
		"gate":           [+0.00, -7.80,  90.0],
	},
	"parish_cemetery": {
		"central_mausoleum": [+0.00,  +0.00, 270.0],
		"path_spine_n":      [+0.00,  +5.00, 270.0],
		"path_spine_s":      [+0.00,  -5.00,  90.0],
		"vault_row_w":       [-7.00,  +0.00,   0.0],
		"vault_row_e":       [+7.00,  +0.00, 180.0],
		"vault_row_n":       [+0.00,  +7.00, 270.0],
		"lamp_central":      [+1.20,  +0.00, 180.0],
		"oak_sw":            [-8.50,  -8.00,   0.0],
		"gate":              [+0.00,  -9.00,  90.0],
	},
	"frog_knows_best": {
		"retail_counter": [+0.00, +2.20, 270.0],
		"minnow_tank":    [-1.70, +6.50,  90.0],
		"catfish_tank":   [+0.00, +6.50,  90.0],
		"frog_tank":      [+1.70, +6.50,  90.0],
		"nightcrawler":   [+2.40, +2.20, 180.0],
		"pegboard_w":     [-2.90, +3.50,   0.0],
		"pegboard_e":     [+2.90, +3.50, 180.0],
		"porch":          [+0.00, -1.60,  90.0],
		"front_door":     [+0.00, +0.40,  90.0],
	},
}


# "table": stand at the space and face the table's yaw. "room": stand
# a quarter of the way out from the room's middle and look at the
# space, so the camera is inside the room and the space is in frame.
var fp_vantage_style: String = "table"


# A camera framed for the board, stored in the location's JSON:
#   "fp_cameras": {"<space>": {"pos": [x, y, z], "look_at": [x, y, z], "fov": 60}}
# in Blender coordinates (Z up, metres), the frame the locale builders
# use. This is the camera only; where a player stands in the walkable
# locale stays in the hosts' SPACE_MAPs. Wins over the host and the table.
func _data_fp_camera(space_id: String) -> Dictionary:
	var cams: Variant = _location.get("fp_cameras", null)
	if not (cams is Dictionary) or not (cams as Dictionary).has(space_id):
		return {}
	var c: Dictionary = (cams as Dictionary)[space_id]
	var p: Array = c.get("pos", [])
	var l: Array = c.get("look_at", [])
	if p.size() < 3 or l.size() < 3:
		return {}
	var origin := Vector3(float(p[0]), float(p[2]), -float(p[1]))
	var target := Vector3(float(l[0]), float(l[2]), -float(l[1]))
	var dir: Vector3 = target - origin
	if dir.length() < 0.01:
		return {}
	dir = dir.normalized()
	var yaw: float = atan2(-dir.x, -dir.z)
	var pitch: float = asin(clampf(dir.y, -1.0, 1.0))
	return {"origin": origin, "rotation": Vector3(pitch, yaw, 0.0), "fov": float(c.get("fov", 62.0))}


func _standalone_fp_camera_for_space(space_id: String, _borrow: bool = true) -> Dictionary:
	var data_cam: Dictionary = _data_fp_camera(space_id)
	if not data_cam.is_empty():
		return data_cam
	var loc_table: Dictionary = _STANDALONE_SPACE_VANTAGES.get(_location_id, {})
	var entry: Variant = loc_table.get(space_id, null)
	if entry == null:
		# A space a setup added with no camera of its own (THE LAST
		# SUNDAY's parking lot): look from the room space it joins
		# instead of dropping the whole 3D room for the top-down map
		# for that one step (round 6 screen review). Logged, so a
		# camera tour still shows the gap.
		if _borrow:
			for nb in ((_location.get("adjacency", {}) as Dictionary).get(space_id, []) as Array):
				var nb_cam: Dictionary = _standalone_fp_camera_for_space(String(nb), false)
				if not nb_cam.is_empty():
					if not _borrowed_cam_logged.has(space_id):
						_borrowed_cam_logged[space_id] = true
						print("[Gauntlet FP] no camera for %s · looking from %s" % [space_id, nb])
					return nb_cam
		return {}
	if fp_vantage_style == "room":
		var rv: Dictionary = _room_vantage(loc_table, entry)
		if not rv.is_empty():
			return rv
	var b_x: float = entry[0]
	var b_y: float = entry[1]
	# Riverboat uses 4-element entries (multi-deck): [x, y, floor_z, yaw].
	# Every other location uses 3-element: [x, y, yaw]. Detect by length.
	var floor_z: float = 0.0
	var yaw_deg: float = 0.0
	if entry.size() >= 4:
		floor_z = entry[2]
		yaw_deg = entry[3]
	else:
		yaw_deg = entry[2]
	# Camera yaw = blender_yaw - 90 (Camera3D forward -Z, see
	# DinerGauntletHost.get_fp_camera_for_space for full table).
	var godot_yaw_deg: float = yaw_deg - 90.0
	return {
		"origin":   Vector3(b_x, floor_z + 2.30, -b_y),
		"rotation": Vector3(-0.05, deg_to_rad(godot_yaw_deg), 0.0),
		"fov":      62.0,
		"floor_y":  floor_z,
	}


var _borrowed_cam_logged: Dictionary = {}


func _room_vantage(loc_table: Dictionary, entry: Array) -> Dictionary:
	var c := Vector2.ZERO
	var n: int = 0
	for k in loc_table:
		var e: Array = loc_table[k]
		c += Vector2(float(e[0]), float(e[1]))
		n += 1
	if n == 0:
		return {}
	c /= float(n)
	var x := Vector2(float(entry[0]), float(entry[1]))
	var floor_z: float = float(entry[2]) if entry.size() >= 4 else 0.0
	var d: Vector2 = x - c
	if d.length() < 0.8:
		return {}
	var cam: Vector2 = c + d * 0.25
	# Blender (x, y) → Godot (x, -y); look along d.
	var dir := Vector3(d.x, 0.0, -d.y).normalized()
	var yaw: float = atan2(-dir.x, -dir.z)
	return {
		"origin":   Vector3(cam.x, floor_z + 1.75, -cam.y),
		"rotation": Vector3(-0.12, yaw, 0.0),
		"fov":      66.0,
		"floor_y":  floor_z,
	}


# Walks /root looking for a node with a get_fp_camera_for_space
# method (DinerGauntletHost / CathedralGauntletHost / etc.). Returns
# the first match. Cached after first lookup for the gauntlet's
# lifetime.
var _cached_gauntlet_host: Node = null
func _find_gauntlet_host() -> Node:
	if _cached_gauntlet_host != null and is_instance_valid(_cached_gauntlet_host):
		return _cached_gauntlet_host
	_cached_gauntlet_host = _walk_for_host(get_tree().root)
	return _cached_gauntlet_host


func _walk_for_host(node: Node) -> Node:
	if node.has_method("get_fp_camera_for_space"):
		return node
	for child in node.get_children():
		var hit := _walk_for_host(child)
		if hit != null:
			return hit
	return null


# Pre-add cleanup for STANDALONE locale instances. Mirrors what
# Background3D._suppress_interactive_nodes does for VN scenes:
# strip the Player + the HUD CanvasLayer so they don't fight the
# gauntlet for input / overlap our panel. PostProcess stays — we
# WANT the shader treatment on the gauntlet's 3D view.
func _strip_locale_runtime_nodes(root: Node) -> void:
	# Pre-add cleanup. Remove the locale's:
	#   · Player CharacterBody3D — would compete for input
	#   · HUD/Debug CanvasLayers — would draw on top of the gauntlet UI
	# KEEP (with neutering) the locale's PostProcess CanvasLayer
	# (MoodCycler). The MoodCycler controls lights, environment, mood
	# strata, blend modes, and style packs — all of which the user
	# drives via F3/F9/F10/F11/F12 in the debug overlay. Previously
	# we queue_free'd it (because its default 'dambrosios_3am' style
	# pack dimmed every light to near-zero), but that broke the F-key
	# debug controls in the gauntlet. New approach: keep it alive, but
	# clear `default_style_pack` BEFORE its _ready fires so no dimming
	# auto-applies; user starts at the locale's native lighting and
	# can cycle from there. Visibility OFF — the gauntlet's shader
	# stack lives on the SubViewportContainer, not on this canvas
	# layer's screen-space shaders (which break in SubViewports under
	# the Compatibility renderer anyway).
	var to_remove: Array[Node] = []
	for n in _walk_tree(root):
		if n is CharacterBody3D and n.is_in_group("player"):
			to_remove.append(n)
		elif n is CanvasLayer:
			# Is this the locale's MoodCycler? Detected by the
			# `default_style_pack` property the MoodCycler script
			# exports — robust against renames of the CanvasLayer
			# node itself.
			if "default_style_pack" in n:
				n.set("default_style_pack", "")
				(n as CanvasLayer).visible = false
				continue
			to_remove.append(n)
	for n in to_remove:
		var parent: Node = n.get_parent()
		if parent != null:
			parent.remove_child(n)
		n.queue_free()


# Public accessor — the VN debug overlay finds the gauntlet's
# in-SubViewport MoodCycler through this. Returns null if no
# locale is loaded (PNG fallback or top-down map mode).
func get_fp_mood_cycler() -> Node:
	if _cached_fp_vp == null or not is_instance_valid(_cached_fp_vp):
		return null
	return _walk_for_mood_cycler(_cached_fp_vp)


func _walk_for_mood_cycler(node: Node) -> Node:
	if node is CanvasLayer and ("default_style_pack" in node):
		return node
	for child in node.get_children():
		var hit: Node = _walk_for_mood_cycler(child)
		if hit != null:
			return hit
	return null


func _walk_tree(node: Node, out: Array[Node] = []) -> Array[Node]:
	out.append(node)
	for child in node.get_children():
		_walk_tree(child, out)
	return out


func _count_descendants(root: Node) -> int:
	var n: int = 0
	for _c in _walk_tree(root):
		n += 1
	return n


# If the loaded locale instance didn't bring a WorldEnvironment that
# auto-attached to this SubViewport's World3D, install a sane default
# so the gauntlet's standalone-3D view isn't rendering against the
# engine's gray fallback sky.
func _ensure_subviewport_environment(vp: SubViewport, locale_root: Node) -> void:
	# Already a WorldEnvironment in the loaded tree? Trust it.
	for n in _walk_tree(locale_root):
		if n is WorldEnvironment:
			print("[Gauntlet FP] using locale's WorldEnvironment: %s" % n.name)
			return
	# Nothing found — install a default warm-interior env.
	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.04, 0.05, 0.07, 1.0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.78, 0.74, 0.66, 1.0)
	env.ambient_light_energy = 0.85
	env.fog_enabled = true
	env.fog_light_color = Color(0.62, 0.58, 0.52, 1.0)
	env.fog_light_energy = 0.4
	env.fog_density = 0.004
	we.environment = env
	vp.add_child(we)
	print("[Gauntlet FP] spawned fallback WorldEnvironment in SubViewport")


const _BACKGROUND_3D_SCENE = preload("res://scenes/vn/Background3D.tscn")
const _BG3D_SCENE := preload("res://scenes/vn/Background3D.tscn")
# Gauntlet location → the visual novel's Background3D preset for the same
# set (its env, lights and markers). A location not listed loads its own
# scene through the same Background3D passes (load_spec).
const _LOCATION_VN_PRESET := {
	"dambrosios":         "diner_interior",
	"cathedral":          "cathedral_interior",
	"elicia_bungalow":    "bungalow_interior",
	"riverboat_interior": "riverboat_interior",
	"roadside_chapel":    "chapel_exterior",
	"carnival_lot":       "carnival_lot",
	"courthouse_chamber": "courthouse_chamber",
	"parish_cemetery":    "parish_cemetery",
	"simon_apartment":    "simon_apartment",
}
var _gauntlet_bg3d: Node = null   # cached Background3D instance


# Live-3D FP render. Two modes:
#   · standalone_scene == null → HOST mode. SubViewport with
#     own_world_3d=false, sharing the host locale's World3D.
#   · standalone_scene == "res://…/locale.tscn" → STANDALONE
#     mode. NEW: use Background3D.tscn (proven in VN bg-3D)
#     instead of building a SubViewport from scratch. Only
#     creates the bg3d ONCE per gauntlet session; subsequent
#     space changes just call set_camera_vantage() to retarget.
var _cached_fp_vc: SubViewportContainer = null
var _cached_fp_vp: SubViewport = null
var _cached_fp_cam: Camera3D = null
# Round 5 (2026-12-22): the visitors in the room, standing in the 3D
# view (hero GLB when one matches, else a billboard of their face).
const _CAST_SCRIPT := preload("res://scenes/games/GauntletCast3D.gd")
var _fp_cast: Node3D = null
var _fp_cast_faces: Dictionary = {}   # vid → Texture2D
var _cached_fp_standalone_loaded: bool = false


func _render_fp_3d(cam_spec: Dictionary, standalone_scene) -> void:
	if _board_content == null:
		return
	# Kill any FP-PNG scan tween + clear stale meeple positions
	if _fp_scan_tween != null and _fp_scan_tween.is_valid():
		_fp_scan_tween.kill()
	_fp_scan_tween = null
	_fp_bg = null
	_board_space_nodes.clear()
	_board_marker_pos.clear()

	# Build the SubViewport pipeline ONCE per gauntlet session.
	# Subsequent space changes only retarget the camera — that
	# avoids the locale-reload + LocaleSetup-material-commit race
	# that produced the grey-first-frame (and gray-after-rebuild
	# cascade from the redraw kick).
	if not _is_fp_cache_valid():
		_build_fp_cache(cam_spec, standalone_scene)
	else:
		# Clear stale board contents EXCEPT the cached FP nodes +
		# persistent meeple overlays.
		for c in _board_content.get_children():
			var cnm: String = c.name
			if cnm == "player_meeple" or cnm.begins_with("visitor_") or cnm.begins_with("threat_"):
				continue
			if c == _cached_fp_vc or c == _fp_slots:
				continue
			c.queue_free()

	# Per-space camera retarget — runs regardless of cache hit.
	if _cached_fp_cam != null and is_instance_valid(_cached_fp_cam):
		_cached_fp_cam.position = cam_spec.get("origin", Vector3.ZERO)
		_cached_fp_cam.rotation = cam_spec.get("rotation", Vector3.ZERO)
		_cached_fp_cam.fov = float(cam_spec.get("fov", 62.0))
		_cached_fp_cam.current = true
	_update_fp_cast(cam_spec)
	# Re-pin persistent meeple overlays above the cached SubViewport
	_restore_persistent_meeples_overlay()
	print("[Gauntlet FP] retargeted → space=%s cam=%s" %
		[_player_pos, cam_spec.get("origin", Vector3.ZERO)])


# The visitors standing at the player's space, as figures in the 3D
# view. Things ("stationary": true) get none; consumed and not-yet-
# arrived visitors are hidden. Cheap: figures are cached per visitor.
func _update_fp_cast(cam_spec: Dictionary) -> void:
	if _fp_cast == null or not is_instance_valid(_fp_cast):
		return
	# (2026-12-23) the visual novel's way: the room is the set, and the
	# people stand over it as Portrait3D busts (GauntletCastSlots); no
	# bodies in the 3D room. The cast node keeps only the held prop.
	var slot_entries: Array = []
	for vid: String in _visitors_state:
		var st: Dictionary = _visitors_state[vid]
		if not st.get("arrived", false) or st.get("consumed", false):
			continue
		if String(st.get("pos", "")) != _player_pos:
			continue
		var vd: Dictionary = _visitors_def.get(vid, {})
		if bool(vd.get("stationary", false)):
			continue
		if not _fp_cast_faces.has(vid):
			_fp_cast_faces[vid] = _visitor_face_texture(vid)
		slot_entries.append({
			"vid": vid,
			"glb": _PORTRAITS_SCRIPT.glb_for(vid, vd),
			"face": _fp_cast_faces[vid],
			"connected": bool(st.get("connected", false)),
			"remote": _CAST_SCRIPT.is_remote(vid, vd),
		})
	# unconnected first: the person the turn is about
	slot_entries.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		return (not bool(a["connected"])) and bool(b["connected"]))
	_fp_slots_node().sync(slot_entries)
	var fh: float = NAN
	if cam_spec.has("floor_y"):
		fh = float(cam_spec["floor_y"])
	_fp_cast.sync(_cached_fp_cam, [], fh)
	_fp_cast.sync_held_prop(_cached_fp_cam, _held_prop_path())


# A Hero Studio prop to carry in view: the Fool's bindle once tied,
# else the first inventory item with a model (assets/3d/props/
# <arcana>_<item>.glb or <item>.glb). "" when none exists — the GLBs
# come from the Drive and are usually absent here.
const _PROPS_DIR := "res://assets/3d/props/"
var _prop_exists_cache: Dictionary = {}
func _prop_glb(base: String) -> String:
	var path: String = _PROPS_DIR + base + ".glb"
	if not _prop_exists_cache.has(path):
		_prop_exists_cache[path] = ResourceLoader.exists(path)
	return path if bool(_prop_exists_cache[path]) else ""


func _held_prop_path() -> String:
	if _arcana_id == "fool" and _bindle_assembled:
		return _prop_glb("fool_bindle")
	for it in _inventory:
		var item: String = String(it)
		for base in [_arcana_id + "_" + item, item]:
			var p: String = _prop_glb(base)
			if p != "":
				return p
	return ""


# ── Direction pass · comic insert cuts on the FP camera ─────────
# The gauntlet grammar from lore/_VN_DIRECTION_PLAYBOOK.md, adapted
# to first person: when a beat happens at a knowable space (a
# visitor arrives, the jukebox drops a B-side), HARD-CUT the FP
# camera to that space's vantage, hold a beat, hard-cut back to the
# player's vantage. Reuses the per-space vantage tables — no new
# framing authoring. FOV tightens slightly on the insert so the cut
# reads as a look, not a teleport. No-ops cleanly in PNG-fallback /
# top-down modes (no cached cam) and for unknown spaces.
var _insert_cut_active: bool = false

func _camera_spec_for_space(space_id: String) -> Dictionary:
	if space_id == "":
		return {}
	var host: Node = _find_gauntlet_host()
	if host != null and host.has_method("get_fp_camera_for_space"):
		var spec: Dictionary = _data_fp_camera(space_id)
		if spec.is_empty():
			spec = host.get_fp_camera_for_space(space_id)
		if not spec.is_empty():
			return spec
	return _standalone_fp_camera_for_space(space_id)


func _insert_cut_to_space(space_id: String, hold_sec: float = 1.7) -> void:
	if _insert_cut_active:
		return
	if _cached_fp_cam == null or not is_instance_valid(_cached_fp_cam):
		return
	if space_id == _player_pos:
		return
	var spec: Dictionary = _camera_spec_for_space(space_id)
	if spec.is_empty():
		return
	_insert_cut_active = true
	_cached_fp_cam.position = spec.get("origin", Vector3.ZERO)
	_cached_fp_cam.rotation = spec.get("rotation", Vector3.ZERO)
	_cached_fp_cam.fov = maxf(34.0, float(spec.get("fov", 62.0)) - 12.0)
	print("[Gauntlet FP] insert cut → %s (hold %.1fs)" % [space_id, hold_sec])
	NodeDelay.after(self, hold_sec, _insert_cut_return)


func _insert_cut_return() -> void:
	_insert_cut_active = false
	if _cached_fp_cam == null or not is_instance_valid(_cached_fp_cam):
		return
	var spec: Dictionary = _camera_spec_for_space(_player_pos)
	if spec.is_empty():
		return
	_cached_fp_cam.position = spec.get("origin", Vector3.ZERO)
	_cached_fp_cam.rotation = spec.get("rotation", Vector3.ZERO)
	_cached_fp_cam.fov = float(spec.get("fov", 62.0))


# Public accessor for the gauntlet FP SubViewportContainer's
# ShaderMaterial. The VN debug overlay's GAUNTLET SHADER section
# writes per-effect uniforms through this. Returns null if the
# cache hasn't been built (e.g. PNG-fallback or top-down map mode).
func get_fp_shader_material() -> ShaderMaterial:
	if _cached_fp_vc == null or not is_instance_valid(_cached_fp_vc):
		return null
	# The debug overlay takes the view: swap the trip's material out
	# for the debug stack it dials (strength 0 = pass-through).
	if _fp_debug_mat != null and _cached_fp_vc.material != _fp_debug_mat:
		var trip_d: Node = get_node_or_null("/root/TripSync")
		if trip_d != null and trip_d.has_method("detach"):
			trip_d.call("detach", _cached_fp_vc)
		_cached_fp_vc.material = _fp_debug_mat
	return _cached_fp_vc.material as ShaderMaterial


func _is_fp_cache_valid() -> bool:
	if _cached_fp_vc == null or not is_instance_valid(_cached_fp_vc):
		return false
	if _cached_fp_vp == null or not is_instance_valid(_cached_fp_vp):
		return false
	if _cached_fp_cam == null or not is_instance_valid(_cached_fp_cam):
		return false
	# Container must still be a child of board_content (board may
	# have been wholesale rebuilt by other code paths)
	if _cached_fp_vc.get_parent() != _board_content:
		return false
	return true


func _build_fp_cache(cam_spec: Dictionary, standalone_scene) -> void:
	# Tear down any stale board contents (PNG bg, old map, etc.) but
	# keep persistent meeples.
	for c in _board_content.get_children():
		var cnm: String = c.name
		if cnm == "player_meeple" or cnm.begins_with("visitor_") or cnm.begins_with("threat_"):
			continue
		c.queue_free()
	# Black floor under everything
	var floor_rect := ColorRect.new()
	floor_rect.name = "board_floor"
	floor_rect.color = Color(0, 0, 0, 1)
	floor_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	floor_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_board_content.add_child(floor_rect)
	var vc: SubViewportContainer = null
	var vp: SubViewport = null
	var cam: Camera3D = null
	# (2026-12-23, Andy: "Use the most up to date versions of scenes and
	# backgrounds from the visual novel") STANDALONE rooms load through the
	# VN's own Background3D: the VN's preset for the place where it has one
	# (its env, lights, hero art, surface kit, glass, water, rain, the
	# locale's PostProcess mood), else the room's scene through the same
	# passes. One pipeline, one look.
	if standalone_scene != null and standalone_scene != "":
		var bg: SubViewportContainer = _BG3D_SCENE.instantiate() as SubViewportContainer
		bg.name = "fp_3d_container"
		bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_board_content.add_child(bg)
		bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var ok: bool = false
		var preset: String = String(_LOCATION_VN_PRESET.get(_location_id, ""))
		if preset != "":
			ok = bool(bg.call("load_location", preset))
		if not ok:
			ok = bool(bg.call("load_spec", "gauntlet_" + _location_id,
				{"scene": standalone_scene, "suppress_input": true}))
		if not ok:
			push_warning("[Gauntlet FP] Failed to load %s — falling back to top-down map" % standalone_scene)
			bg.queue_free()
			_render_topdown_map()
			return
		vc = bg
		vp = bg.get_node("SubViewport") as SubViewport
		cam = bg.call("get_camera") as Camera3D
		bg.call("set_camera_vantage", cam_spec.get("origin", Vector3.ZERO),
			cam_spec.get("rotation", Vector3.ZERO), float(cam_spec.get("fov", 62.0)))
		cam.near = 0.05
		_gauntlet_bg3d = bg
		_cached_fp_standalone_loaded = true
		print("[Gauntlet FP] cache built — %s via the VN's Background3D (%s)" %
			[standalone_scene, preset if preset != "" else "own scene"])
	else:
		# HOST mode: a SubViewport sharing the walkable locale's World3D.
		vc = SubViewportContainer.new()
		vc.name = "fp_3d_container"
		vc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		vc.stretch = true
		vc.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_board_content.add_child(vc)
		vp = SubViewport.new()
		vp.name = "fp_viewport"
		vp.own_world_3d = false
		# Fixed 1280×720 internal render size (a 0×0 first layout gave a
		# grey first frame).
		vp.size = Vector2i(1280, 720)
		vp.handle_input_locally = true
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		vc.add_child(vp)
		vc.stretch_shrink = 1
		cam = Camera3D.new()
		cam.name = "fp_camera"
		cam.position = cam_spec.get("origin", Vector3.ZERO)
		cam.rotation = cam_spec.get("rotation", Vector3.ZERO)
		cam.fov = float(cam_spec.get("fov", 62.0))
		cam.near = 0.05
		cam.far = 200.0
		cam.current = true
		vp.add_child(cam)
	# The cast — figures for the visitors at the player's space.
	var cast: Node3D = _CAST_SCRIPT.new()
	cast.name = "fp_cast"
	if standalone_scene != null and standalone_scene != "":
		cast.probe_root = vp
	else:
		cast.probe_root = _find_gauntlet_host()
	vp.add_child(cast)
	_fp_cast = cast
	# Cache
	_cached_fp_vc = vc
	_cached_fp_vp = vp
	_cached_fp_cam = cam
	# THE TRIP's feedback (2026-09-12): the board's 3D renders into
	# this SubViewport, which is a UI-free texture — the same source
	# the VN uses. The show rect sits one z above the container and
	# under the board header (5), so the wake lands on the room and
	# never on a card. Torn down with the rest of the board contents.
	var trip_fb: Node = get_node_or_null("/root/TripSync")
	if trip_fb != null and trip_fb.has_method("attach_feedback"):
		var fb_v: Variant = trip_fb.call("attach_feedback", vc)
		if fb_v is Control:
			var fb: Control = fb_v as Control
			fb.z_index = 1
			_board_content.add_child(fb)
	# Post-process shader on the SubViewportContainer. Same pattern
	# as VN portraits: a canvas_item shader sampling TEXTURE (the
	# SubViewport's render target). Lives here instead of as a
	# locale PostProcess CanvasLayer because BackBufferCopy /
	# SCREEN_TEXTURE reads don't work inside SubViewports under the
	# Compatibility renderer. Master strength=0 by default → pure
	# pass-through; the VN debug panel's GAUNTLET SHADER section
	# dials in per-effect strengths.
	var sm := ShaderMaterial.new()
	var shader: Shader = load("res://assets/shaders/portrait_demon_static.gdshader") as Shader
	if shader != null:
		sm.shader = shader
		# Initialise EVERY uniform the debug overlay reads. Without
		# this, get_shader_parameter() returns null for any uniform
		# not explicitly set, and the overlay's `float(...)` calls
		# crash with "Nonexistent 'float' constructor".
		sm.set_shader_parameter("strength", 0.0)
		for u in ["aberration_str", "tear_str", "noise_str",
		          "dropband_str", "hue_shift", "vignette_str",
		          "invert_str", "bloom_str", "film_grain_str",
		          "emboss_str", "duotone_str", "ascii_str"]:
			sm.set_shader_parameter(u, 0.0)
		sm.set_shader_parameter("pixelate_size", 1.0)
		sm.set_shader_parameter("posterize_lvl", 32.0)
		sm.set_shader_parameter("temp_shift", 0.0)
		vc.material = sm
		_fp_debug_mat = sm
	# THE TRIP runs on the room, not on the cards: the gauntlet is a
	# trip_local surface (like the VN), so TripSync's screen layer
	# steps aside and the trip paints this 3D view only. Its screen
	# pass was washing every label in the HUD green.
	var trip_l: Node = get_node_or_null("/root/TripSync")
	if trip_l != null and trip_l.has_method("attach"):
		add_to_group("trip_local")
		var tm_v: Variant = trip_l.call("attach", vc)
		# the VN's treatment of its 3D set: the trip paints under the
		# painted pass and steps back over pictures (GameEngine._apply_bg_3d)
		if tm_v is ShaderMaterial and "TRIP_PAINT_UNDER" in vc:
			var tm: ShaderMaterial = tm_v as ShaderMaterial
			tm.set_shader_parameter("paint_under", float(vc.get("TRIP_PAINT_UNDER")))
			tm.set_shader_parameter("art_aware", true)
	print("[Gauntlet FP] cache built — vp=%s container=%s" % [vp.size, vc.size])
	# Warm the cache. First render after a cold build is reliably
	# grey (locale _ready cascade still committing materials + light
	# state). User report: "moving had a clear view every single
	# time, initial load always gray." The cache is stable from the
	# FIRST space-change retarget — so we synthesise that retarget
	# now via a Timer (no lambda capture, self-frees on timeout).
	_schedule_fp_warmup(0.30)


# Warmup-retarget the cached camera after a delay. Mimics what a
# space-change retarget does, which empirically lands clean. Timer
# is a child node so its lifetime is tied to the gauntlet.
func _schedule_fp_warmup(delay: float) -> void:
	var t := Timer.new()
	t.one_shot = true
	t.wait_time = delay
	t.autostart = true
	add_child(t)
	t.timeout.connect(_warmup_fp_cam)
	t.timeout.connect(t.queue_free)


func _warmup_fp_cam() -> void:
	if not _is_fp_cache_valid():
		return
	# Empirical: an INITIAL render after cache build is grey, but
	# the FIRST space-change retarget renders clean. The retarget
	# moves the camera position; nothing else changes. So forge a
	# fake "movement" by nudging the camera by 1cm, then back. This
	# mimics what walking to a new space does. Combined with the
	# 300ms delay (post locale _ready settle), the SubViewport
	# wakes up and starts producing the lit texture.
	var cam_spec: Dictionary = {}
	var host: Node = _find_gauntlet_host()
	if host != null and host.has_method("get_fp_camera_for_space"):
		cam_spec = _data_fp_camera(_player_pos)
		if cam_spec.is_empty():
			cam_spec = host.get_fp_camera_for_space(_player_pos)
	if cam_spec.is_empty():
		cam_spec = _standalone_fp_camera_for_space(_player_pos)
	if cam_spec.is_empty():
		return
	var target_pos: Vector3 = cam_spec.get("origin", Vector3.ZERO)
	var target_rot: Vector3 = cam_spec.get("rotation", Vector3.ZERO)
	var target_fov: float = float(cam_spec.get("fov", 62.0))
	# Nudge — move 1cm to the side, then back
	_cached_fp_cam.position = target_pos + Vector3(0.01, 0, 0)
	_cached_fp_cam.rotation = target_rot
	_cached_fp_cam.fov = target_fov
	_cached_fp_cam.current = false
	_cached_fp_cam.current = true
	# Defer the actual position restore so the SubViewport has a
	# frame to pick up the change
	_cached_fp_cam.position = target_pos
	_cached_fp_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	print("[Gauntlet FP] cache warmed — pulsed cam to wake SubViewport")
	# Belt-and-suspenders: a second pulse at +200ms in case the
	# first one was still too early.
	_schedule_fp_warmup_2(0.20)


func _schedule_fp_warmup_2(delay: float) -> void:
	var t := Timer.new()
	t.one_shot = true
	t.wait_time = delay
	t.autostart = true
	add_child(t)
	t.timeout.connect(_pulse_fp_cam_again)
	t.timeout.connect(t.queue_free)


func _pulse_fp_cam_again() -> void:
	if not _is_fp_cache_valid():
		return
	var p: Vector3 = _cached_fp_cam.position
	_cached_fp_cam.position = p + Vector3(0.01, 0, 0)
	_cached_fp_cam.current = false
	_cached_fp_cam.current = true
	_cached_fp_cam.position = p
	print("[Gauntlet FP] second pulse fired")


func _finish_fp_3d_setup(cam: Camera3D, vp: SubViewport) -> void:
	# Single-pass settle. By now (one deferred frame after the
	# SubViewport was built) the container has been laid out, the
	# locale's _ready cascade has run, lights are live, and the
	# WorldEnvironment is attached. Flip the camera current and
	# turn rendering on. No timer chain — that was emitting
	# "Lambda capture freed" errors when _draw_board re-fired
	# before the timer ticked, since the lambda outlived its
	# captured vp.
	if not is_instance_valid(cam) or not is_instance_valid(vp):
		return
	var container := vp.get_parent()
	if container is SubViewportContainer:
		var sz: Vector2 = (container as SubViewportContainer).size
		if sz.x > 0 and sz.y > 0:
			vp.size = Vector2i(int(sz.x), int(sz.y))
	cam.current = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	print("[Gauntlet FP] settled — subviewport %s UPDATE_ALWAYS" % vp.size)
	# Re-overlay the persistent meeples last
	_restore_persistent_meeples_overlay()


# After _render_fp_3d / _render_fp swaps the bg, walk the existing
# meeple/visitor/threat nodes and lift them above the new bg so
# the player can still see them. Idempotent — safe to call multiple
# times per render.
func _restore_persistent_meeples_overlay() -> void:
	if _board_content == null:
		return
	for c in _board_content.get_children():
		var cnm: String = c.name
		if cnm == "player_meeple" or cnm.begins_with("visitor_") or cnm.begins_with("threat_"):
			_board_content.move_child(c, -1)


func _render_topdown_map() -> void:
	if _board_content == null:
		return
	# Coming out of FP mode — kill the scan tween so it doesn't
	# tick against a node we're about to free.
	if _fp_scan_tween != null and _fp_scan_tween.is_valid():
		_fp_scan_tween.kill()
	_fp_scan_tween = null
	_fp_bg = null
	# Coming back from FP mode? Reveal the meeples we hid.
	if _board_meeple != null and is_instance_valid(_board_meeple):
		_board_meeple.visible = true
	for vid in _board_visitor_nodes.keys():
		var vn: Control = _board_visitor_nodes[vid]
		if is_instance_valid(vn):
			vn.visible = true
	for tid in _board_threat_nodes.keys():
		var tn: Control = _board_threat_nodes[tid]
		if is_instance_valid(tn):
			tn.visible = true
	# Static layout (bg, adjacency lines, markers, labels) is torn
	# down every render so highlight/chevron can follow the player.
	# MEEPLES are persistent — recreating them each render produced
	# a visible judder as freshly-spawned nodes snapped from (0,0)
	# to their target. We keep player_meeple + visitor_* across
	# renders and only re-add/remove on actual state changes.
	_board_space_nodes.clear()
	_board_marker_pos.clear()
	for c in _board_content.get_children():
		var cnm: String = c.name
		if cnm == "player_meeple" or cnm.begins_with("visitor_") or cnm.begins_with("threat_"):
			continue
		c.queue_free()
	# Opaque black floor under the board — kills any bleed-through
	# from whatever rendered behind the gauntlet (codex card art,
	# visualizer canvas, etc.). The optional painted bg image is
	# drawn ON TOP of this; engine-drawn markers, labels, meeples,
	# threats all stack above. The floor is named so the cleanup
	# loop above doesn't double-free it across renders.
	var floor_rect := ColorRect.new()
	floor_rect.name = "board_floor"
	floor_rect.color = Color(0, 0, 0, 1)
	floor_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	floor_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_board_content.add_child(floor_rect)
	# Background image layer (rendered first so labels draw on top).
	# If the location-specific board art is missing, fall back to the
	# bare grid we used to render.
	var bg_tex: Texture2D = _load_texture_silent(_art_path_board()) if _board_bg_visible else null
	if bg_tex:
		var bg := TextureRect.new()
		bg.name = "board_bg"
		bg.texture = bg_tex
		bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		# STRETCH_SCALE (not KEEP_ASPECT) so the image fills the panel
		# exactly — labels are positioned in the same panel rect, so
		# they only align with the painted stations when the image
		# covers the same rect.
		bg.stretch_mode = TextureRect.STRETCH_SCALE
		# Atmospheric under-layer only — the engine-drawn markers +
		# adjacency lines are the authoritative board.
		# The 2026-07 floor plates are pure material + light (no
		# painted stations), so nothing can misalign with pos_xy —
		# they can afford real presence under the engine-drawn map.
		bg.modulate = Color(1, 1, 1, 0.42)
		bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_board_content.add_child(bg)
	# Draw spaces as labels positioned per the JSON's pos_xy.
	# Coordinates are in the JSON's coordinate space; we scale to fit
	# the board panel's actual size.
	var spaces: Array = _location.get("spaces", [])
	# Find bounds
	var bx_min := INF
	var bx_max := -INF
	var by_min := INF
	var by_max := -INF
	for s: Dictionary in spaces:
		var xy: Array = s.get("pos_xy", [0, 0])
		bx_min = minf(bx_min, float(xy[0]))
		bx_max = maxf(bx_max, float(xy[0]))
		by_min = minf(by_min, float(xy[1]))
		by_max = maxf(by_max, float(xy[1]))
	var panel_size: Vector2 = _board_content.size
	if panel_size.x <= 0:
		panel_size = Vector2(700, 480)
	# Margins: ~50px left + ~160px right give the longest label
	# (UNDER COUNTER, JUKEBOX, etc.) room to extend past its marker
	# without clipping the right edge. Bottom margin extra for the
	# meeple stack hanging under the last row.
	var pad_left: float = 50.0
	var pad_right: float = 160.0
	var pad_top: float = 28.0
	var pad_bottom: float = 80.0
	var sx: float = (panel_size.x - pad_left - pad_right) / maxf(1.0, bx_max - bx_min)
	var sy: float = (panel_size.y - pad_top - pad_bottom) / maxf(1.0, by_max - by_min)
	# Meeple / marker / line scale — sized so the board reads at any
	# viewport. Reference size is the fullscreen board (~1200x600);
	# normal-mode board is much smaller, so we scale markers/meeples
	# down proportionally. Clamped so things never get unreadable.
	var ui_scale: float = clamp(min(panel_size.x / 1100.0, panel_size.y / 560.0), 0.50, 1.20)
	var marker_size: float = 12.0 * ui_scale
	var player_meeple_size: float = 28.0 * ui_scale
	var visitor_meeple_size: float = 22.0 * ui_scale
	var meeple_stack_offset: float = 14.0 * ui_scale
	var label_offset: float = 10.0 * ui_scale
	_board_ui_scale = ui_scale
	_board_visitor_stack_offset = meeple_stack_offset
	# Compute every station's screen position upfront so we can draw
	# adjacency lines below them.
	var pos_by_id: Dictionary = {}
	var visible_ids: Dictionary = {}
	for s: Dictionary in spaces:
		var sid_p: String = s.get("id", "")
		if not s.get("always_visible", true) and sid_p != "precipice_door":
			continue
		if sid_p == "precipice_door" and not _flags.get("precipice_revealed", false):
			continue
		var xy_p: Array = s.get("pos_xy", [0, 0])
		var px: float = (float(xy_p[0]) - bx_min) * sx + pad_left
		var py: float = (float(xy_p[1]) - by_min) * sy + pad_top
		pos_by_id[sid_p] = Vector2(px, py)
		visible_ids[sid_p] = true
	# Adjacency lines layer — drawn FIRST so markers + labels sit on top.
	var lines := BoardLinesLayer.new()
	lines.name = "adj_lines"
	lines.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	lines.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var adj_map: Dictionary = _location.get("adjacency", {})
	var seen_edges: Dictionary = {}
	for from_id: String in adj_map.keys():
		if not pos_by_id.has(from_id):
			continue
		for to_id: String in adj_map[from_id]:
			if not pos_by_id.has(to_id):
				continue
			var a: String = from_id
			var b: String = to_id
			if b < a:
				var t: String = a; a = b; b = t
			var key: String = a + "|" + b
			if seen_edges.has(key):
				continue
			seen_edges[key] = true
			lines.adj_pairs.append([pos_by_id[from_id], pos_by_id[to_id]])
	_board_content.add_child(lines)
	for s: Dictionary in spaces:
		var sid: String = s.get("id", "")
		if not visible_ids.has(sid):
			continue
		var nx: float = pos_by_id[sid].x
		var ny: float = pos_by_id[sid].y
		# Node marker: small filled disc/diamond at each station so
		# the board reads as a board even without/with the bg image.
		var marker := Panel.new()
		marker.name = "marker_" + sid
		marker.mouse_filter = Control.MOUSE_FILTER_STOP
		marker.tooltip_text = _tooltip_for_space(s)
		marker.custom_minimum_size = Vector2(marker_size, marker_size)
		marker.size = Vector2(marker_size, marker_size)
		marker.position = Vector2(nx - marker_size * 0.5, ny - marker_size * 0.5)
		_board_marker_pos[sid] = Vector2(nx, ny)
		var mst := StyleBoxFlat.new()
		var kind: String = s.get("kind", "named")
		match kind:
			"threshold": mst.bg_color = Color(0.55, 0.95, 0.65, 0.9)
			"search":    mst.bg_color = Color(0.95, 0.78, 0.40, 0.9)
			_:           mst.bg_color = Color(0.82, 0.78, 0.70, 0.8)
		mst.border_color = Color(0, 0, 0, 0.8)
		mst.set_border_width_all(1)
		mst.set_corner_radius_all(marker_size * 0.5)
		marker.add_theme_stylebox_override("panel", mst)
		_board_content.add_child(marker)
		var node := _make_space_label(s)
		node.position = Vector2(nx + label_offset, ny - 8.0 * ui_scale)
		node.name = "space_" + sid
		_board_content.add_child(node)
		_board_space_nodes[sid] = node
	# Player meeple — persistent across renders. Create on first
	# render, resize to current ui_scale otherwise.
	if _board_meeple == null or not is_instance_valid(_board_meeple):
		var player_art: Texture2D = _load_texture_silent(_art_path_meeple("john"))
		if player_art:
			var mp := TextureRect.new()
			mp.texture = player_art
			mp.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			mp.name = "player_meeple"
			_board_meeple = mp
		else:
			var lbl_m := Label.new()
			lbl_m.text = "★"
			lbl_m.add_theme_color_override("font_color", C_ACCENT)
			lbl_m.add_theme_color_override("font_outline_color", Color(0, 0, 0, 1))
			lbl_m.name = "player_meeple"
			_board_meeple = lbl_m
		_board_meeple.mouse_filter = Control.MOUSE_FILTER_STOP
		# Place it on the marker immediately so the very first frame
		# doesn't show a (0,0) ghost.
		if _board_marker_pos.has(_player_pos):
			var pms: Vector2 = Vector2(player_meeple_size, player_meeple_size)
			_board_meeple.position = _board_marker_pos[_player_pos] - pms * 0.5
		_board_content.add_child(_board_meeple)
	_board_meeple.custom_minimum_size = Vector2(player_meeple_size, player_meeple_size)
	_board_meeple.size = Vector2(player_meeple_size, player_meeple_size)
	if _board_meeple is Label:
		(_board_meeple as Label).add_theme_constant_override("outline_size", int(max(2, 4.0 * ui_scale)))
		(_board_meeple as Label).add_theme_font_size_override("font_size", int(max(11, 18.0 * ui_scale)))
	_board_meeple.tooltip_text = _tooltip_for_player()
	# Visitor meeples — persistent. Drop nodes for visitors who left
	# or haven't arrived; add nodes for newly-arrived visitors.
	var present_vids: Dictionary = {}
	for vid in _visitors_state:
		if _visitors_state[vid].get("arrived", false):
			present_vids[vid] = true
	for vid in _board_visitor_nodes.keys():
		if not present_vids.has(vid):
			var stale: Control = _board_visitor_nodes[vid]
			if is_instance_valid(stale):
				stale.queue_free()
			_board_visitor_nodes.erase(vid)
	for vid in present_vids.keys():
		var vdef: Dictionary = _visitors_def[vid]
		var vnode: Control
		if _board_visitor_nodes.has(vid) and is_instance_valid(_board_visitor_nodes[vid]):
			vnode = _board_visitor_nodes[vid]
		else:
			var vis_art: Texture2D = _load_texture_silent(_art_path_meeple(vid))
			if vis_art:
				var vm := TextureRect.new()
				vm.texture = vis_art
				vm.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
				vnode = vm
			else:
				var dot := Label.new()
				dot.text = "●"
				dot.add_theme_color_override("font_color", Color(vdef.get("accent", "#c8a268")))
				dot.add_theme_color_override("font_outline_color", Color(0, 0, 0, 1))
				vnode = dot
			vnode.name = "visitor_" + vid
			vnode.mouse_filter = Control.MOUSE_FILTER_STOP
			# Spawn at the marker so it doesn't slide from (0,0).
			var vp: String = String(_visitors_state[vid].get("pos", ""))
			if _board_marker_pos.has(vp):
				var vms: Vector2 = Vector2(visitor_meeple_size, visitor_meeple_size)
				vnode.position = _board_marker_pos[vp] - vms * 0.5
			_board_content.add_child(vnode)
			_board_visitor_nodes[vid] = vnode
		vnode.custom_minimum_size = Vector2(visitor_meeple_size, visitor_meeple_size)
		vnode.size = Vector2(visitor_meeple_size, visitor_meeple_size)
		if vnode is Label:
			(vnode as Label).add_theme_constant_override("outline_size", int(max(2, 3.0 * ui_scale)))
			(vnode as Label).add_theme_font_size_override("font_size", int(max(10, 14.0 * ui_scale)))
		vnode.tooltip_text = _tooltip_for_visitor(vid)
	# Threat meeples — persistent like visitors. Drop instances that
	# are no longer active; add ones that are new.
	var active_tids: Dictionary = {}
	for inst: Dictionary in _threats_active:
		active_tids[String(inst.get("id", ""))] = true
	for tid in _board_threat_nodes.keys():
		if not active_tids.has(tid):
			var stale_t: Control = _board_threat_nodes[tid]
			if is_instance_valid(stale_t):
				stale_t.queue_free()
			_board_threat_nodes.erase(tid)
	var threat_meeple_size: float = 18.0 * ui_scale
	for inst: Dictionary in _threats_active:
		var tid: String = String(inst.get("id", ""))
		var tdef: Dictionary = _threats_def.get(inst.get("def_id", ""), {})
		var ticks: int = int(inst.get("ticks_remaining", 0))
		var glyph_text: String = "%s %d" % [String(tdef.get("glyph", "✕")), ticks]
		var tnode: Control
		if _board_threat_nodes.has(tid) and is_instance_valid(_board_threat_nodes[tid]):
			tnode = _board_threat_nodes[tid]
		else:
			var glyph := Label.new()
			glyph.add_theme_color_override("font_color", Color(tdef.get("tint", "#ff8060")))
			glyph.add_theme_color_override("font_outline_color", Color(0, 0, 0, 1))
			tnode = glyph
			tnode.name = "threat_" + tid
			tnode.mouse_filter = Control.MOUSE_FILTER_STOP
			var tp: String = String(inst.get("pos", ""))
			if _board_marker_pos.has(tp):
				var tms: Vector2 = Vector2(threat_meeple_size, threat_meeple_size)
				tnode.position = _board_marker_pos[tp] - tms * 0.5
			_board_content.add_child(tnode)
			_board_threat_nodes[tid] = tnode
		if tnode is Label:
			(tnode as Label).text = glyph_text
			(tnode as Label).add_theme_constant_override("outline_size", int(max(2, 3.0 * ui_scale)))
			(tnode as Label).add_theme_font_size_override("font_size", int(max(11, 16.0 * ui_scale)))
		# Two-glyph cluster needs more horizontal room than a single dot.
		tnode.custom_minimum_size = Vector2(threat_meeple_size * 1.8, threat_meeple_size)
		tnode.size = Vector2(threat_meeple_size * 1.8, threat_meeple_size)
		tnode.tooltip_text = "[%s]\n%s\n\n%d turn(s) until it fades on its own.\n%s" % [
			String(tdef.get("title", "threat")),
			String(tdef.get("flavor", "")),
			ticks,
			_threat_clear_hint(tdef)]
	_position_meeples()


# 1st-person view of the current space. Painted bg fills the panel;
# bottom strip shows a navigation bar listing the adjacent spaces
# (click → walk there); right edge stacks any visitors/threats at
# the player's current space. Player meeple is hidden in this mode
# — the camera IS the player.
func _render_fp() -> void:
	if _board_content == null:
		return
	# Kill the previous FP scan tween + drop our reference to the
	# old bg BEFORE freeing it. Prevents the recursive tween
	# callback from firing against a freed TextureRect.
	if _fp_scan_tween != null and _fp_scan_tween.is_valid():
		_fp_scan_tween.kill()
	_fp_scan_tween = null
	_fp_bg = null
	_board_space_nodes.clear()
	_board_marker_pos.clear()
	for c in _board_content.get_children():
		var cnm: String = c.name
		if cnm == "player_meeple" or cnm.begins_with("visitor_") or cnm.begins_with("threat_"):
			continue
		c.queue_free()
	# Opaque black floor underneath everything else (same role as
	# in _render_topdown_map — kills bleed-through from whatever's
	# behind the gauntlet).
	var floor_rect := ColorRect.new()
	floor_rect.name = "board_floor"
	floor_rect.color = Color(0, 0, 0, 1)
	floor_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	floor_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_board_content.add_child(floor_rect)
	# Background — the painted 1st-person view of this space. We
	# already gated on existence at the caller, so this should load.
	# The bg is rendered slightly oversized (110%) and pinned at top-
	# left so a subtle pan animation has room to "scan" the view
	# without revealing the panel's empty edges.
	var fp_tex: Texture2D = _load_texture_silent(_art_path_fp(_player_pos))
	if fp_tex:
		var bg := TextureRect.new()
		bg.name = "fp_bg"
		bg.texture = fp_tex
		var content_size: Vector2 = _board_content.size
		if content_size.x <= 0:
			content_size = Vector2(700, 480)
		var bg_scale: float = 1.10
		bg.custom_minimum_size = content_size * bg_scale
		bg.size = content_size * bg_scale
		# Start centered (5% slack on each side).
		bg.position = -content_size * (bg_scale - 1.0) * 0.5
		bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_board_content.add_child(bg)
		# Kick off a slow random scan — the painted view drifts in
		# different directions, returns near center, drifts again.
		# _fp_bg is the class member the scan reads (no lambda
		# capture, no freed-reference risk).
		_fp_bg = bg
		_fp_scan_pulse(content_size, bg_scale)
	# Subtle vignette over the bg so the navigation strip + overlays
	# read cleanly against any painting.
	var vignette := ColorRect.new()
	vignette.name = "fp_vignette"
	vignette.color = Color(0, 0, 0, 0.25)
	vignette.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vignette.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_board_content.add_child(vignette)
	# Top label — what space the player is at, plus its flavor.
	var space_def: Dictionary = _space_def(_player_pos)
	var label_panel := PanelContainer.new()
	label_panel.name = "fp_title_panel"
	label_panel.add_theme_stylebox_override("panel", _make_panel_style())
	label_panel.set_anchors_preset(Control.PRESET_TOP_WIDE)
	label_panel.offset_top = 6
	label_panel.offset_left = 8
	label_panel.offset_right = -8
	label_panel.offset_bottom = 38
	label_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_board_content.add_child(label_panel)
	var label_hb := HBoxContainer.new()
	label_hb.add_theme_constant_override("separation", 10)
	label_hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label_panel.add_child(label_hb)
	var at_lbl := Label.new()
	at_lbl.text = "» AT  " + String(space_def.get("label", _player_pos.to_upper()))
	at_lbl.add_theme_color_override("font_color", C_ACCENT)
	at_lbl.add_theme_font_size_override("font_size", 12)
	at_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label_hb.add_child(at_lbl)
	var flavor_s: String = String(space_def.get("flavor", ""))
	if flavor_s != "":
		var flavor_lbl := Label.new()
		flavor_lbl.text = "— " + flavor_s
		flavor_lbl.add_theme_color_override("font_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.7))
		flavor_lbl.add_theme_font_size_override("font_size", 12)
		flavor_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		flavor_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		label_hb.add_child(flavor_lbl)
	# Right-edge visitors+threats overlay — show who's here with you.
	var here_panel := VBoxContainer.new()
	here_panel.name = "fp_here_panel"
	here_panel.add_theme_constant_override("separation", 4)
	here_panel.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	here_panel.offset_left = -180
	here_panel.offset_right = -10
	here_panel.offset_top = 46
	here_panel.offset_bottom = -100
	here_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_board_content.add_child(here_panel)
	var here_header := Label.new()
	here_header.text = "AT THIS SPACE"
	here_header.add_theme_color_override("font_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.55))
	here_header.add_theme_font_size_override("font_size", 12)
	here_panel.add_child(here_header)
	var any_here: bool = false
	for vid in _visitors_state:
		var v: Dictionary = _visitors_state[vid]
		if not v.get("arrived", false): continue
		if v.get("pos", "") != _player_pos: continue
		any_here = true
		var vdef: Dictionary = _visitors_def.get(vid, {})
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 4)
		row.mouse_filter = Control.MOUSE_FILTER_STOP
		row.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		row.gui_input.connect(func(ev: InputEvent) -> void:
			if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed:
				_open_visitor_view(vid))
		var dot := Label.new()
		dot.text = "●"
		dot.add_theme_color_override("font_color", Color(vdef.get("accent", "#c8a268")))
		dot.add_theme_font_size_override("font_size", 14)
		dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(dot)
		var vlbl := Label.new()
		vlbl.text = String(vdef.get("name", vid))
		vlbl.add_theme_color_override("font_color", C_TEXT)
		vlbl.add_theme_font_size_override("font_size", 12)
		vlbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(vlbl)
		here_panel.add_child(row)
	for inst: Dictionary in _threats_active:
		if String(inst.get("pos", "")) != _player_pos: continue
		any_here = true
		var tdef: Dictionary = _threats_def.get(inst.get("def_id", ""), {})
		var trow := HBoxContainer.new()
		trow.add_theme_constant_override("separation", 4)
		trow.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var tglyph := Label.new()
		tglyph.text = String(tdef.get("glyph", "✕"))
		tglyph.add_theme_color_override("font_color", Color(tdef.get("tint", "#ff8060")))
		tglyph.add_theme_font_size_override("font_size", 14)
		trow.add_child(tglyph)
		var ticks: int = int(inst.get("ticks_remaining", 0))
		var tlbl := Label.new()
		tlbl.text = "%s (%d)" % [String(tdef.get("title", "threat")), ticks]
		tlbl.add_theme_color_override("font_color", Color(1.0, 0.50, 0.39))
		tlbl.add_theme_font_size_override("font_size", 12)
		trow.add_child(tlbl)
		here_panel.add_child(trow)
	if not any_here:
		var empty_lbl := Label.new()
		empty_lbl.text = "— nobody here —"
		empty_lbl.add_theme_color_override("font_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.35))
		empty_lbl.add_theme_font_size_override("font_size", 12)
		here_panel.add_child(empty_lbl)
	# Bottom navigation bar — adjacent spaces, click → walk.
	var nav_panel := PanelContainer.new()
	nav_panel.name = "fp_nav_panel"
	nav_panel.add_theme_stylebox_override("panel", _make_panel_style())
	nav_panel.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	nav_panel.offset_top = -68
	nav_panel.offset_left = 8
	nav_panel.offset_right = -8
	nav_panel.offset_bottom = -6
	nav_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_board_content.add_child(nav_panel)
	var nav_vb := VBoxContainer.new()
	nav_vb.add_theme_constant_override("separation", 2)
	nav_panel.add_child(nav_vb)
	var nav_header := Label.new()
	nav_header.text = "WALK TO  (click an adjacent space)"
	nav_header.add_theme_color_override("font_color", Color(C_ACCENT.r, C_ACCENT.g, C_ACCENT.b, 0.75))
	nav_header.add_theme_font_size_override("font_size", 12)
	nav_vb.add_child(nav_header)
	var nav_hb := HBoxContainer.new()
	nav_hb.add_theme_constant_override("separation", 6)
	nav_vb.add_child(nav_hb)
	var adj_map: Dictionary = _location.get("adjacency", {})
	var adj_list: Array = adj_map.get(_player_pos, [])
	for nbr_id: String in adj_list:
		var nbr_def: Dictionary = _space_def(nbr_id)
		if nbr_def.is_empty(): continue
		# Skip hidden thresholds (precipice_door before reveal)
		if not nbr_def.get("always_visible", true) and nbr_id != "precipice_door":
			continue
		if nbr_id == "precipice_door" and not _flags.get("precipice_revealed", false):
			continue
		var nbr_btn := Button.new()
		nbr_btn.text = String(nbr_def.get("label", nbr_id.to_upper()))
		nbr_btn.add_theme_font_size_override("font_size", 12)
		nbr_btn.tooltip_text = "Walk to %s (1 Time)" % nbr_btn.text
		nbr_btn.custom_minimum_size = Vector2(96, 28)
		nbr_btn.mouse_filter = Control.MOUSE_FILTER_STOP
		# Style threshold spaces in green so they read as "exits".
		var kind_s: String = String(nbr_def.get("kind", "named"))
		if kind_s == "threshold":
			nbr_btn.add_theme_color_override("font_color", C_GOOD)
		elif kind_s == "search":
			nbr_btn.add_theme_color_override("font_color", C_ACCENT)
		nbr_btn.pressed.connect(_on_space_clicked.bind(nbr_id))
		nav_hb.add_child(nbr_btn)
	# Hide the persistent player/visitor/threat meeples in FP mode —
	# the player IS the camera, and the visitor+threat overlay above
	# replaces meeple-at-marker display.
	if _board_meeple != null and is_instance_valid(_board_meeple):
		_board_meeple.visible = false
	for vid in _board_visitor_nodes.keys():
		var vn: Control = _board_visitor_nodes[vid]
		if is_instance_valid(vn):
			vn.visible = false
	for tid in _board_threat_nodes.keys():
		var tn: Control = _board_threat_nodes[tid]
		if is_instance_valid(tn):
			tn.visible = false


# Soft, slow scan-pan of the 1st-person painted view. Reads
# `_fp_bg` (set by _render_fp) instead of capturing a TextureRect
# in a lambda — the previous implementation captured the bg in a
# recursive tween_callback lambda, and when the bg got freed
# (render_fp rebuild, view-mode flip, player movement) Godot
# logged "Lambda capture at index 0 was freed" once per pulse.
# `.bind()` carries only Vector2 + float by value; no node refs.
func _fp_scan_pulse(content_size: Vector2, bg_scale: float) -> void:
	# Kill any in-flight scan tween before starting a new one. A
	# previous render's tween may still be ticking even though we
	# nulled _fp_bg; killing here prevents it from writing into a
	# freed node next frame.
	if _fp_scan_tween != null and _fp_scan_tween.is_valid():
		_fp_scan_tween.kill()
	_fp_scan_tween = null
	if _fp_bg == null or not is_instance_valid(_fp_bg):
		return
	# Slack we can move within without showing empty edges.
	var slack: Vector2 = content_size * (bg_scale - 1.0)
	# Random direction with weighted center returns.
	var dirs: Array = [
		Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1),
		Vector2(-1, -1), Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1),
		Vector2(0, 0), Vector2(0, 0),
	]
	var dir: Vector2 = dirs[randi() % dirs.size()]
	var mag: float = randf_range(0.40, 1.00)
	var target_offset: Vector2 = Vector2(
		-slack.x * 0.5 + dir.x * slack.x * 0.5 * mag,
		-slack.y * 0.5 + dir.y * slack.y * 0.5 * mag)
	var dur: float = randf_range(4.0, 7.0)
	var hold: float = randf_range(1.5, 3.0)
	_fp_scan_tween = create_tween()
	_fp_scan_tween.tween_property(_fp_bg, "position", target_offset, dur).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_fp_scan_tween.tween_interval(hold)
	# .bind() — Callable carries content_size + bg_scale by value,
	# no lambda capture. _fp_scan_pulse re-reads _fp_bg from the
	# class member each pulse, so a render swap is observed cleanly.
	_fp_scan_tween.tween_callback(_fp_scan_pulse.bind(content_size, bg_scale))


# Log a small atmospheric beat when the player arrives at a new
# space. The space's def can carry an `arrival_lines` array; we
# pick one at random. Cheap, high-impact for texture — every
# move now reads as a moment in the room.
func _log_arrival_beat_if_changed() -> void:
	if _player_pos == _last_logged_pos:
		return
	_last_logged_pos = _player_pos
	var sd: Dictionary = _space_def(_player_pos)
	var arrivals: Array = sd.get("arrival_lines", [])
	if arrivals.is_empty():
		return
	var line: String = String(arrivals[randi() % arrivals.size()])
	_log_line("[color=#7c8398][i]%s[/i][/color]" % line)


# Steamboat ladder: a unique beat at each completion-progress
# level, fired only once per state crossing. Pulled from the
# location's `steamboat.ladder` array (index 0 = bare hull, last
# = finished). Falls through silently if the location doesn't
# declare a ladder.
func _log_steamboat_beat_if_changed() -> void:
	if _steamboat_progress == _last_steamboat_beat:
		return
	_last_steamboat_beat = _steamboat_progress
	var sb_def: Dictionary = _location.get("steamboat", {})
	var ladder: Array = sb_def.get("ladder", [])
	if _steamboat_progress < 0 or _steamboat_progress >= ladder.size():
		return
	_log_line("[color=#ff8060][i]%s[/i][/color]" % String(ladder[_steamboat_progress]))


# Once-per-N-turns ambient line drawn from the scenario's
# `ambient_pool`. The first run-time offset is randomised so the
# cycle doesn't always land on the same turn numbers.
func _log_ambient_beat_if_due() -> void:
	# Combined pool: base scenario ambient + cross-arcana world-state
	# ambient (sinkhole etc.). Empty merged-pool short-circuits.
	var base_pool: Array = _setup.get("ambient_pool", [])
	var combined_pool: Array = base_pool.duplicate()
	for w in _world_state_ambient_lines:
		combined_pool.append(w)
	if combined_pool.is_empty():
		return
	# Default every 3 turns; setup can override via ambient_every_n.
	var n: int = int(_setup.get("ambient_every_n", 3))
	if n < 1: n = 1
	if ((_turn + _ambient_turn_offset) % n) != 0:
		return
	var line: String = String(combined_pool[randi() % combined_pool.size()])
	_log_line("[color=#7c8398][i]%s[/i][/color]" % line)


# Per-active-demon ambient line, fired once per Upkeep. Reads the
# demon's `ambient_lines` from its action-card def. Lets the
# demons feel like they're actually doing things between plays.
func _log_demon_ambient_beats() -> void:
	if _active_demons.is_empty():
		return
	for did in _active_demons.keys():
		var card_id: String = "demon_" + String(did)
		var cdef: Dictionary = _action_cards.get(card_id, {})
		var lines: Array = cdef.get("ambient_lines", [])
		if lines.is_empty():
			continue
		var line: String = String(lines[randi() % lines.size()])
		_log_line("[color=#c8a268][i]%s[/i][/color]" % line)


# Stagnation / doubt tier crossings — surface the new label as a
# log line when the player's stagnation/doubt enters a new tier.
# Tier definitions live in the setup JSON. Quiet when stats don't
# move; loud when they do.
func _log_pressure_tier_crossings() -> void:
	var st_tiers: Array = _setup.get("stagnation_thresholds", [])
	if not st_tiers.is_empty():
		var cur_tier: int = -1
		for i in st_tiers.size():
			if _stagnation >= int((st_tiers[i] as Dictionary).get("level", 0)):
				cur_tier = i
		if cur_tier != _last_stagnation_tier and cur_tier >= 0:
			_last_stagnation_tier = cur_tier
			var label: String = String((st_tiers[cur_tier] as Dictionary).get("label", ""))
			if label != "":
				_log_line("[color=#ff8060][b]» %s[/b][/color]" % label)
	var d_tiers: Array = _setup.get("doubt_thresholds", [])
	if not d_tiers.is_empty():
		var cur_d: int = -1
		for i in d_tiers.size():
			if _doubt >= int((d_tiers[i] as Dictionary).get("level", 0)):
				cur_d = i
		if cur_d != _last_doubt_tier and cur_d >= 0:
			_last_doubt_tier = cur_d
			var label_d: String = String((d_tiers[cur_d] as Dictionary).get("label", ""))
			if label_d != "":
				_log_line("[color=#ff8060][b]» %s[/b][/color]" % label_d)


func _space_def(sid: String) -> Dictionary:
	# Returns the space definition with hand_overrides applied if the
	# location specifies any for the current _hand_id. This is how
	# guest-lens scenarios work: the same board geometry, different
	# space labels / flavor / arrival_lines depending on who's playing.
	# Example: dantes_office space "desk" labeled "DESK" by default,
	# but "BOSS'S DESK" when _hand_id == "john_frank".
	for s: Dictionary in _location.get("spaces", []):
		if String(s.get("id", "")) == sid:
			var overrides: Dictionary = _location.get("hand_overrides", {}) as Dictionary
			var per_hand: Dictionary = overrides.get(_hand_id, {}) as Dictionary
			var per_space: Dictionary = per_hand.get(sid, {}) as Dictionary
			if per_space.is_empty():
				return s
			var merged: Dictionary = s.duplicate(true)
			for k in per_space.keys():
				merged[k] = per_space[k]
			return merged
	return {}


func _make_space_label(s: Dictionary) -> Label:
	# Clickable space label. Click → walk there if adjacent (costs 1 Time).
	# Label visibility is tiered to reduce visual clutter:
	#   · current position: full label, accent color, chevron
	#   · adjacent spaces:  full label, normal color
	#   · search piles:     full label dimmed amber
	#   · thresholds:       full label dimmed green
	#   · other named:      tiny dot only
	var l := Label.new()
	var label: String = s.get("label", s.get("id", ""))
	var sid: String = s.get("id", "")
	var kind: String = s.get("kind", "named")
	var adj: Array = (_location.get("adjacency", {}) as Dictionary).get(_player_pos, [])
	var is_here: bool = (sid == _player_pos)
	var is_adjacent: bool = (sid in adj)
	var pile := ""
	if kind == "search":
		pile = "  [%d]" % _pile_state.get(s.get("search_pile", ""), []).size()
	var col: Color = C_TEXT
	var fs: int = 10
	# Every space gets its full label now — user feedback: "the map
	# also needs more labels for locations." Tier the prominence by
	# relevance: current pos > adjacent > thresholds/search > other.
	if is_here:
		l.text = "» " + label + pile
		col = C_ACCENT
		fs = 12
	elif is_adjacent:
		l.text = label + pile
		col = C_TEXT
		fs = 10
	elif kind == "threshold":
		l.text = label
		col = Color(0.55, 0.95, 0.65, 0.78)
		fs = 9
	elif kind == "search":
		l.text = label + pile
		col = Color(0.95, 0.78, 0.40, 0.78)
		fs = 9
	else:
		# Show the full label too, just dim.
		l.text = label
		col = Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.55)
		fs = 9
	# Scale the chosen font size by the board's UI scale so labels
	# stay readable at any panel size (small in normal view, larger
	# in fullscreen).
	fs = int(max(8, round(fs * _board_ui_scale)))
	l.add_theme_color_override("font_color", col)
	l.add_theme_font_size_override("font_size", fs)
	# Outline + slight shadow so labels read over any painted background.
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	l.add_theme_constant_override("outline_size", int(max(2, 4.0 * _board_ui_scale)))
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.6))
	l.add_theme_constant_override("shadow_offset_x", 1)
	l.add_theme_constant_override("shadow_offset_y", 1)
	l.mouse_filter = Control.MOUSE_FILTER_PASS
	l.tooltip_text = _tooltip_for_space(s)
	# Make it clickable. Adjacent free-move costs 1 Time, no card needed.
	# Spaces farther away still need explicit movement cards (Walk /
	# Sprint / Step Toward / Move Player Toward Threshold).
	l.gui_input.connect(func(ev: InputEvent) -> void:
		if not (ev is InputEventMouseButton):
			return
		var mb := ev as InputEventMouseButton
		if mb.pressed and mb.button_index == MOUSE_BUTTON_LEFT:
			_on_space_clicked(sid))
	return l


func _show_move_popup() -> void:
	# Move chooser — shows the adjacent spaces so the player doesn't
	# have to know they can also click space labels on the board.
	if _phase != Phase.ACTION:
		_log_line("[i](Move only works during the Action phase.)[/i]")
		return
	if _game_over:
		return
	if _time < 1:
		_log_line("[i]not enough Time to walk[/i]")
		return
	var adj: Array = (_location.get("adjacency", {}) as Dictionary).get(_player_pos, [])
	if adj.is_empty():
		_log_line("[i]nowhere adjacent[/i]")
		return
	var popup := PopupMenu.new()
	popup.add_theme_font_size_override("font_size", 12)
	# Label by space id → printable label
	var space_label_by_id: Dictionary = {}
	for s: Dictionary in (_location.get("spaces", []) as Array):
		space_label_by_id[s.get("id", "")] = s.get("label", s.get("id", ""))
	var visible_targets: Array = []
	for nbr: String in adj:
		# Hidden threshold can't be walked into until revealed
		if nbr == "precipice_door" and not _flags.get("precipice_revealed", false):
			continue
		var pretty: String = String(space_label_by_id.get(nbr, nbr))
		popup.add_item("→ " + pretty + "   [1 Time]")
		visible_targets.append(nbr)
	if visible_targets.is_empty():
		_log_line("[i]no walkable adjacency from %s[/i]" % _player_pos)
		popup.queue_free()
		return
	add_child(popup)
	popup.id_pressed.connect(func(idx: int) -> void:
		if idx >= 0 and idx < visible_targets.size():
			_on_space_clicked(String(visible_targets[idx]))
		popup.queue_free())
	popup.close_requested.connect(func() -> void: popup.queue_free())
	popup.position = Vector2i(int(get_viewport().get_mouse_position().x),
		int(get_viewport().get_mouse_position().y))
	_pad_wire_popup(popup)
	popup.popup()


func _toggle_board_fullscreen() -> void:
	# Expand the board to fill the whole game viewport (covering
	# the right column + bottom strip) AND switch to the top-down
	# map view. Normal mode is 1st-person of the current space.
	# Click again or hit Esc to restore the FP view in its panel.
	_board_fullscreen = not _board_fullscreen
	_view_mode = "map" if _board_fullscreen else "fp"
	if _board_fullscreen:
		_board_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_board_root.offset_top = 52
		_board_root.offset_left = 8
		_board_root.offset_right = -8
		_board_root.offset_bottom = -8
		# Hide the in-header expand button while fullscreen — the
		# viewport-level overlay exit button is the working one.
		_board_expand_btn.visible = false
		if _board_frame != null:
			_board_frame.visible = true
		if _hud_shade != null:
			_hud_shade.visible = false
		if _board_content != null:
			_board_content.offset_top = 28
			_board_content.offset_left = 4
			_board_content.offset_right = -4
			_board_content.offset_bottom = -4
		if _board_header_panel != null:
			_board_header_panel.set_anchors_preset(Control.PRESET_TOP_WIDE)
			_board_header_panel.offset_left = 0
			_board_header_panel.offset_right = 0
			_board_header_panel.offset_top = 0
			_board_header_panel.offset_bottom = 26
		_board_root.z_index = 10
		# Hide the covered chrome. z_index only changes draw order —
		# invisible controls under the fullscreen board kept input
		# priority and ate clicks (the player could play cards blind).
		if _top_bar_panel != null:
			_top_bar_panel.visible = false
		if _right_column != null:
			_right_column.visible = false
		if _bottom_strip != null:
			_bottom_strip.visible = false
	else:
		# Restore uses PRESET_FULL_RECT (same as the initial setup) —
		# PRESET_LEFT_WIDE anchors BOTH edges to the parent's LEFT
		# edge and produces a negative-width rect when offset_right
		# is negative, which is what was freezing the board.
		_board_root.set_anchors_preset(Control.PRESET_FULL_RECT)
		_relayout_hud()
		_board_expand_btn.visible = true
		_board_expand_btn.text = "⛶"
		_board_expand_btn.tooltip_text = "Open the top-down MAP (fullscreen). 1st-person of the current space is the default normal view."
		_board_expand_btn.custom_minimum_size = Vector2(28, 20)
		_board_root.z_index = 0
		# Restore the chrome hidden on fullscreen entry.
		if _top_bar_panel != null:
			_top_bar_panel.visible = true
		if _right_column != null:
			_right_column.visible = true
		if _bottom_strip != null:
			_bottom_strip.visible = true
	# Show/hide the viewport-level exit button (the working one)
	if _board_fullscreen_exit_btn != null:
		_board_fullscreen_exit_btn.visible = _board_fullscreen
	_render_board()


func _prompt_pick_destination(max_hops: int, reason: String) -> void:
	# Card-driven movement: BFS from the current position within
	# max_hops, then a PopupMenu of every reachable destination.
	# Replaces the old "auto-route to nearest threshold" behavior —
	# the player chooses where they go, every time.
	if _game_over or max_hops <= 0:
		return
	var adj_map: Dictionary = _location.get("adjacency", {})
	var dist: Dictionary = {_player_pos: 0}
	var queue: Array = [_player_pos]
	while not queue.is_empty():
		var cur: String = queue.pop_front()
		var d: int = int(dist[cur])
		if d >= max_hops:
			continue
		for nbr: String in adj_map.get(cur, []):
			if dist.has(nbr):
				continue
			if nbr == "precipice_door" and not _flags.get("precipice_revealed", false):
				continue
			dist[nbr] = d + 1
			queue.append(nbr)
	dist.erase(_player_pos)
	if dist.is_empty():
		_log_line("[i]nowhere to step from %s[/i]" % _player_pos)
		return
	var popup := PopupMenu.new()
	popup.add_theme_font_size_override("font_size", 12)
	var space_label_by_id: Dictionary = {}
	for s: Dictionary in (_location.get("spaces", []) as Array):
		space_label_by_id[s.get("id", "")] = s.get("label", s.get("id", ""))
	var keys: Array = dist.keys()
	keys.sort_custom(func(a: String, b: String) -> bool: return int(dist[a]) < int(dist[b]))
	for tid: String in keys:
		var hops: int = int(dist[tid])
		var label_s: String = String(space_label_by_id.get(tid, tid))
		var suffix: String = "" if hops == 1 else "s"
		popup.add_item("→ %s   (%d hop%s)" % [label_s, hops, suffix])
	add_child(popup)
	popup.id_pressed.connect(func(idx: int) -> void:
		if idx >= 0 and idx < keys.size():
			var prev_pos2: String = _player_pos
			_player_pos = String(keys[idx])
			_places_visited[_player_pos] = true
			_audio_sfx("card_play")
			_log_line("→ %s to [b]%s[/b]" % [reason, _player_pos])
			_faith_follow(prev_pos2)
			_check_composite_connections()
			_check_togo_deliveries()
			_render()
		popup.queue_free())
	popup.close_requested.connect(func() -> void: popup.queue_free())
	popup.position = Vector2i(int(get_viewport().get_mouse_position().x),
		int(get_viewport().get_mouse_position().y))
	_pad_wire_popup(popup)
	popup.popup()


func _on_space_clicked(target_pos: String) -> void:
	if _game_over or _phase != Phase.ACTION:
		_log_line("[i](can't move outside the action phase)[/i]")
		return
	if target_pos == _player_pos:
		_log_line("[i]you're already at %s[/i]" % target_pos)
		return
	# Must be adjacent
	var adj: Array = (_location.get("adjacency", {}) as Dictionary).get(_player_pos, [])
	if not (target_pos in adj):
		_log_line("[i]%s isn't adjacent to %s — play Walk / Sprint to move farther[/i]" %
			[target_pos, _player_pos])
		return
	# Hidden threshold can't be clicked
	if target_pos == "precipice_door" and not _flags.get("precipice_revealed", false):
		_log_line("[i]you don't see a way through there yet[/i]")
		return
	# Costs 1 Time, no card consumed. Inertia 10+ adds +1 to step
	# onto threshold spaces (the door looks farther).
	var walk_cost: int = 1
	if _inertia >= 10 and _is_threshold(target_pos):
		walk_cost = 2
	if _time < walk_cost:
		_log_line("[i]not enough Time to walk (need %d)[/i]" % walk_cost)
		return
	_time -= walk_cost
	if walk_cost > 1:
		_log_line("[color=#ff8060][i]the door looks farther: walk to %s costs %d[/i][/color]" % [target_pos, walk_cost])
	var prev_pos: String = _player_pos
	_player_pos = target_pos
	_places_visited[_player_pos] = true
	_faith_follow(prev_pos)
	_audio_sfx("card_play")
	_log_line("→ walked to [b]%s[/b]" % target_pos)
	_check_composite_connections()
	_check_togo_deliveries()
	_render()


func _position_meeples() -> void:
	# Meeples should SIT ON their stations, not drift down toward
	# neighboring rows. Player centers on the marker (overlapping
	# the disc); visitors stack TIGHTLY to the right of the marker.
	if _board_meeple and _board_marker_pos.has(_player_pos):
		var mc: Vector2 = _board_marker_pos[_player_pos]
		var mp_size: Vector2 = _board_meeple.size if _board_meeple.size.x > 0 else Vector2(28, 28) * _board_ui_scale
		# Center the player meeple on the marker.
		var target: Vector2 = mc - mp_size * 0.5
		_tween_node_to(_board_meeple, target, 0.32)
	# Visitors: small right-of-marker stack so they cluster with
	# their station instead of drifting down toward the next row.
	var vid_pos_stack: Dictionary = {}
	for vid in _board_visitor_nodes:
		var v: Dictionary = _visitors_state[vid]
		var p: String = v.get("pos", "")
		if _board_marker_pos.has(p):
			var mc2: Vector2 = _board_marker_pos[p]
			var node: Control = _board_visitor_nodes[vid]
			var ns: Vector2 = node.size if node.size.x > 0 else Vector2(22, 22) * _board_ui_scale
			var idx: int = int(vid_pos_stack.get(p, 0))
			vid_pos_stack[p] = idx + 1
			# Right of marker, slightly above center; small per-
			# visitor offset to fan them out without going far.
			var dx: float = (8.0 * _board_ui_scale) + idx * (ns.x * 0.6)
			var dy: float = -ns.y * 0.5
			var vtarget: Vector2 = mc2 + Vector2(dx, dy)
			_tween_node_to(node, vtarget, 0.36)
	# Threats: stack to the LEFT of the marker so they read as the
	# bad twin of the visitor cluster on the right.
	var threat_pos_stack: Dictionary = {}
	for inst: Dictionary in _threats_active:
		var tid: String = String(inst.get("id", ""))
		if not _board_threat_nodes.has(tid):
			continue
		var tpos: String = String(inst.get("pos", ""))
		if not _board_marker_pos.has(tpos):
			continue
		var tnode: Control = _board_threat_nodes[tid]
		var tns: Vector2 = tnode.size if tnode.size.x > 0 else Vector2(18, 18) * _board_ui_scale
		var tidx: int = int(threat_pos_stack.get(tpos, 0))
		threat_pos_stack[tpos] = tidx + 1
		var tdx: float = -(8.0 * _board_ui_scale) - tns.x - tidx * (tns.x * 0.6)
		var tdy: float = -tns.y * 0.5
		var ttarget: Vector2 = _board_marker_pos[tpos] + Vector2(tdx, tdy)
		_tween_node_to(tnode, ttarget, 0.36)


# ── Hand + visitor rendering ─────────────────────────────────────────

# Why a hand card can't be played right now — the single source for
# the hand tooltip, the card-view modal line, and the blocked-play
# toast. Empty string when the card is playable.
func _why_blocked_play(card: Dictionary) -> String:
	if _game_over:
		return "(the run is over)"
	if _phase != Phase.ACTION:
		return "(Action phase only — currently %s)" % Phase.keys()[_phase]
	var time_cost: int = int(card.get("time_cost", 1))
	if _time < time_cost:
		return "(needs %d Time; you have %d)" % [time_cost, _time]
	if not _can_play_card(card):
		var wb_cid: String = String(card.get("id", ""))
		if wb_cid == "leap":
			return "(LEAP needs every win condition met — see the GOAL line)"
		if wb_cid == "bundle":
			return "(BUNDLE needs stick + cloth + a contents item)"
		# Name the first gate that's shut, in words, instead of
		# "requirements not met" (2026-12-20 play-test).
		for wb_req: Dictionary in card.get("requires", []):
			if not _check_requirement(wb_req):
				return "(needs %s)" % _describe_requirement(wb_req)
		return "(requirements not met — see effect summary)"
	return ""


func _render_hand() -> void:
	for c in _hand_box.get_children():
		c.queue_free()
	# Round 5 (flow): in ACTION, playable cards wear a soft warm rim and
	# the one card that moves the GOAL along right now (connects
	# someone here, takes their next step, sets a goal flag, the LEAP)
	# a brighter one with a ▸ on its title.
	var in_action: bool = _phase == Phase.ACTION and not _game_over
	var next_cid: String = _next_goal_card() if in_action else ""
	var any_playable: bool = false
	# Fit the whole hand in the row. At 96 px a tile, the dock shows
	# eight and a half cards; Empress deals twelve, so LEAP and the
	# scenario cards sat past the edge behind a scrollbar nobody saw
	# (round 6 screen review). Tiles shrink to fit, down to 66 px, and
	# the title gets the height the art gives up.
	var n_tiles: int = _hand_cards.size()
	for rc0: String in _basic_played_on.keys():
		if not (rc0 in _hand_cards):
			n_tiles += 1
	var avail: float = 0.0
	var hs: Control = _hand_box.get_parent() as Control
	if hs != null:
		avail = hs.size.x
	if avail < 200.0:
		avail = get_viewport_rect().size.x - HUD_LOG_W - 60.0
	var sep: int = 4 if n_tiles <= 10 else 2
	_hand_box.add_theme_constant_override("separation", sep)
	var tile_w: int = clampi(int((avail - float(sep) * float(n_tiles - 1)) / float(maxi(1, n_tiles))), 62, CARD_TILE + 8)
	var art_px: int = tile_w - 8
	var title_h: int = CARD_ROW_H - 10 - art_px
	var title_fs: int = 12 if tile_w >= 90 else 11
	for cid in _hand_cards:
		var card: Dictionary = _action_cards.get(cid, {})
		var time_cost: int = int(card.get("time_cost", 1))
		# Card tile = VBox of icon-button on top + autowrap title
		# label below. Title is fully readable; art still pops.
		var tile := VBoxContainer.new()
		tile.add_theme_constant_override("separation", 2)
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(art_px, art_px)
		var playable: bool = _can_play_card(card)
		var is_disabled: bool = (not playable) or (_phase != Phase.ACTION) or _game_over
		# Tooltip leads with a "why not" line when the card is
		# disabled, so the player isn't left guessing.
		var why_blocked: String = _why_blocked_play(card) if is_disabled else ""
		btn.tooltip_text = "%s — costs %d Time%s\n\n%s\n\n%s\n\n(Click to preview + play.)" % [
			card.get("title", cid), time_cost,
			("\n" + why_blocked) if why_blocked != "" else "",
			String(card.get("flavor", "")),
			_card_summary(card)]
		var art: Texture2D = _load_texture_silent(_art_path_card(cid))
		if art == null:
			# Procedural face until the studio generates real art.
			art = CARD_FACE.face(cid, card, _arcana_id)
		if art:
			btn.icon = art
			btn.expand_icon = true
		btn.disabled = is_disabled
		if not is_disabled:
			any_playable = true
			_rim_button(btn, String(cid) == next_cid)
		btn.set_meta("pad_key", "hand:" + String(cid))
		btn.focus_entered.connect(func() -> void: _pad_focus_key = "hand:" + String(cid))
		btn.pressed.connect(func() -> void:
			_pulse_button(btn)
			_open_card_view(cid, "play"))
		btn.mouse_entered.connect(_hover_scale.bind(btn, true))
		btn.mouse_exited.connect(_hover_scale.bind(btn, false))
		tile.add_child(btn)
		var title_lbl := Label.new()
		title_lbl.text = "%s · %dt" % [card.get("title", cid), time_cost]
		title_lbl.add_theme_font_size_override("font_size", _fit_title_fs(title_lbl, title_lbl.text, tile_w, title_fs))
		title_lbl.add_theme_color_override("font_color", C_TEXT)
		if String(cid) == next_cid and not is_disabled:
			title_lbl.text = "▸ " + title_lbl.text
			title_lbl.add_theme_color_override("font_color", Color(1.0, 0.84, 0.5))
		title_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		title_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		title_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		title_lbl.custom_minimum_size = Vector2(tile_w, title_h)
		title_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		# Grey title out if card isn't playable
		if not playable or _phase != Phase.ACTION or _game_over:
			title_lbl.add_theme_color_override("font_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.45))
		tile.add_child(title_lbl)
		_hand_box.add_child(tile)
	# Resting basic cards: shown dim so the player knows they come back.
	for rcid: String in _basic_played_on.keys():
		if rcid in _hand_cards:
			continue
		var rcard: Dictionary = _action_cards.get(rcid, {})
		var back_in: String = "next turn" if int(_basic_played_on[rcid]) < _turn else "the turn after next"
		var rtile := VBoxContainer.new()
		rtile.add_theme_constant_override("separation", 2)
		rtile.modulate = Color(1, 1, 1, 0.38)
		rtile.tooltip_text = "%s is resting: you used it %s. It's back in your hand %s." % [
			rcard.get("title", rcid), "last turn" if back_in == "next turn" else "this turn", back_in]
		var rbtn := Button.new()
		rbtn.custom_minimum_size = Vector2(art_px, art_px)
		rbtn.disabled = true
		rbtn.focus_mode = Control.FOCUS_NONE
		rbtn.tooltip_text = rtile.tooltip_text
		var rart: Texture2D = _load_texture_silent(_art_path_card(rcid))
		if rart == null:
			rart = CARD_FACE.face(rcid, rcard, _arcana_id)
		if rart:
			rbtn.icon = rart
			rbtn.expand_icon = true
		rtile.add_child(rbtn)
		var rl := Label.new()
		rl.text = "%s · back %s" % [rcard.get("title", rcid), back_in]
		rl.add_theme_font_size_override("font_size", _fit_title_fs(rl, rl.text, tile_w, 11))
		rl.add_theme_color_override("font_color", C_TEXT)
		rl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		rl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		rl.custom_minimum_size = Vector2(tile_w, title_h)
		rl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		rtile.add_child(rl)
		_hand_box.add_child(rtile)
	_nothing_to_play_nudge(in_action and not any_playable and not _hand_cards.is_empty())


# The size at which a tile title's longest word fits the tile, so a
# narrow tile doesn't split "INFURIATING" into "INFURIATIN / G".
func _fit_title_fs(lbl: Label, text: String, width: int, fs: int) -> int:
	var font: Font = lbl.get_theme_font("font")
	if font == null:
		return fs
	var longest: String = ""
	for w in text.split(" ", false):
		if w.length() > longest.length():
			longest = w
	var f: int = fs
	while f > 9 and font.get_string_size(longest, HORIZONTAL_ALIGNMENT_LEFT, -1, f).x > float(width - 4):
		f -= 1
	return f


# The warm rim on a playable hand card; brighter (and thicker) on the
# card that moves the goal along. Built from the button's own
# stylebox, so the theme's look survives.
func _rim_button(btn: Button, strong: bool) -> void:
	var col: Color = Color(1.0, 0.80, 0.45, 0.95) if strong else Color(0.86, 0.70, 0.45, 0.55)
	var w: int = 3 if strong else 1
	for st in ["normal", "hover", "focus"]:
		var base: StyleBox = btn.get_theme_stylebox(st)
		var sb: StyleBoxFlat
		if base is StyleBoxFlat:
			sb = (base as StyleBoxFlat).duplicate()
		else:
			sb = StyleBoxFlat.new()
			sb.bg_color = Color(0, 0, 0, 0) if st != "hover" else Color(1, 1, 1, 0.06)
			sb.draw_center = st == "hover"
		if st == "focus":
			col = col.lightened(0.25)
		sb.border_color = col
		sb.set_border_width_all(maxi(w, sb.border_width_left))
		if strong:
			sb.shadow_color = Color(1.0, 0.75, 0.4, 0.35)
			sb.shadow_size = 6
		btn.add_theme_stylebox_override(st, sb)


# The card in hand that most plainly moves the run's goal along right
# now, or "". Ranked: the LEAP / a winning move, then a card that
# connects someone standing here, then the next step with someone
# here, then a card that sets a goal flag still unset. Ties go to the
# cheaper card. Only playable cards count.
func _next_goal_card() -> String:
	var best: String = ""
	var best_score: int = 0
	var best_cost: int = 99
	var here: Array = []
	for vid: String in _visitors_state:
		var st: Dictionary = _visitors_state[vid]
		if st.get("arrived", false) and not st.get("connected", false) and not st.get("consumed", false) \
				and String(st.get("pos", "")) == _player_pos:
			here.append(vid)
	var wc: Dictionary = _setup.get("win_conditions", {})
	for cid: String in _hand_cards:
		var card: Dictionary = _action_cards.get(cid, {})
		if card.is_empty() or not _can_play_card(card):
			continue
		var effs: Array = card.get("effects", [])
		var score: int = 0
		if cid == "leap" or cid == "bundle" or cid == "step_through" \
				or _effects_find(effs, func(e: Dictionary) -> bool: return String(e.get("kind", "")) == "trigger_win"):
			score = 100
		for vid: String in here:
			if score >= 90:
				break
			var vd: Dictionary = _visitors_def.get(vid, {})
			var cv: Variant = vd.get("connect_via", null)
			if (cv is Dictionary and String((cv as Dictionary).get("card", "")) == cid) or _effects_connect(effs, vid):
				score = maxi(score, 90)
				continue
			var steps_visitor: bool = not vd.get("helper", false) and _action_cards.has("greet") \
					and not (cv is Dictionary and not (cv as Dictionary).is_empty()) and vid != "faith"
			if steps_visitor:
				var p: int = clampi(int((_visitors_state[vid] as Dictionary).get("progress", 0)), 0, 3)
				var want: String = ["greet", "listen", "deliver", "sit_with"][p]
				# (2026-12-23) each lambda's answer is named first: a score written on the line
				# after a multi-line lambda read as a write inside it (lambda_capture_check)
				var steps_it: bool = _effects_find(effs, func(e: Dictionary) -> bool:
						return String(e.get("kind", "")) == "advance_visitor_step" and String(e.get("step", "")) == want)
				if steps_it:
					score = maxi(score, 80)
			var targets_it: bool = _effects_find(effs, func(e: Dictionary) -> bool:
					return String(e.get("kind", "")) == "advance_visitor_step" and e.has("target") \
						and (String(e.get("target", "")) == vid or String(e.get("target", "")).begins_with("any_at")))
			if targets_it:
				score = maxi(score, 75)
		var sets_needed: bool = score < 70 and _effects_find(effs, func(e: Dictionary) -> bool:
				if String(e.get("kind", "")) != "set_flag":
					return false
				var k: String = String(e.get("key", ""))
				return k != "" and wc.has("require_" + k) and not _flag_or_meta_true(k))
		if sets_needed:
			score = 70
		var cost: int = int(card.get("time_cost", 1))
		if score > best_score or (score == best_score and score > 0 and cost < best_cost):
			best = cid
			best_score = score
			best_cost = cost
	return best


func _effects_find(effects: Variant, pred: Callable) -> bool:
	if not (effects is Array):
		return false
	for e in effects:
		if not (e is Dictionary):
			continue
		var ed: Dictionary = e
		if pred.call(ed):
			return true
		for sub in ["then", "else", "effects"]:
			if _effects_find(ed.get(sub, null), pred):
				return true
		for opt in (ed.get("options", []) as Array):
			if opt is Dictionary and _effects_find((opt as Dictionary).get("effects", null), pred):
				return true
	return false


# Round 5 (flow): when nothing in hand can be played, say so once a
# turn and light End Action, so the player never hunts for a move.
var _nothing_hint_turn: int = -1
func _nothing_to_play_nudge(on: bool) -> void:
	if _advance_btn == null:
		return
	_advance_btn.modulate = Color(1.3, 1.12, 0.8) if on else Color(1, 1, 1)
	if not on or _nothing_hint_turn == _turn:
		return
	_nothing_hint_turn = _turn
	_show_toast("Nothing left to play · End Action (X)", "#ffd07a")
	var t := create_tween()
	for _i in 2:
		t.tween_callback(_pulse_button.bind(_advance_btn))
		t.tween_interval(0.45)


# Tableau: every non-starter card in the action tableau, available for
# purchase during the Planning phase. Sorted by time cost so the cheap
# cards lead. Always visible (so the player can see what's in the shop
# from any phase), only buyable during PLANNING when the player has
# enough Time.
func _render_tableau() -> void:
	if _tableau_box == null:
		return
	for c in _tableau_box.get_children():
		c.queue_free()
	# Build list of buyable cards: anything in _action_cards that isn't
	# a starter AND isn't LEAP (LEAP doesn't get purchased — it's a
	# special card that becomes playable when conditions are met; it
	# gets added to hand automatically once BUNDLE is assembled).
	var buyables: Array = []
	for cid: String in _action_cards.keys():
		var card: Dictionary = _action_cards[cid]
		if card.get("starter", false):
			continue
		if cid == "leap" or cid == "bundle" or cid == "step_through":
			continue   # milestone awards, not purchases
		if int(_tableau_stock.get(cid, 0)) <= 0:
			continue   # out of stock — purchased out this run
		buyables.append(cid)
	buyables.sort_custom(func(a: String, b: String) -> bool:
		return int(_action_cards[a].get("time_cost", 1)) < int(_action_cards[b].get("time_cost", 1)))

	for cid: String in buyables:
		var card: Dictionary = _action_cards[cid]
		var time_cost: int = int(card.get("time_cost", 1))
		var price: int = _buy_price(card)
		var tile := VBoxContainer.new()
		tile.add_theme_constant_override("separation", 2)
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(CARD_TILE, CARD_TILE)
		var can_buy: bool = (_phase == Phase.PLANNING) and (_time >= price) and not _game_over
		var why_blocked: String = ""
		if not can_buy:
			if _phase != Phase.PLANNING:
				why_blocked = "(Planning phase only — currently %s)" % Phase.keys()[_phase]
			elif _time < price:
				why_blocked = "(needs %d Time; you have %d)" % [price, _time]
		btn.tooltip_text = "%s — buy %d Time, play %d Time%s\n\n%s\n\n%s\n\n(Click to preview + buy.)" % [
			card.get("title", cid), price, time_cost,
			("\n" + why_blocked) if why_blocked != "" else "",
			String(card.get("flavor", "")),
			_card_summary(card)]
		var art: Texture2D = _load_texture_silent(_art_path_card(cid))
		if art == null:
			art = CARD_FACE.face(cid, card, _arcana_id)
		if art:
			btn.icon = art
			btn.expand_icon = true
		btn.disabled = not can_buy
		btn.set_meta("pad_key", "tab:" + String(cid))
		btn.focus_entered.connect(func() -> void: _pad_focus_key = "tab:" + String(cid))
		if _phase != Phase.PLANNING:
			btn.modulate = Color(0.7, 0.65, 0.55, 0.7)
		btn.pressed.connect(func() -> void:
			_pulse_button(btn)
			_open_card_view(cid, "buy"))
		btn.mouse_entered.connect(_hover_scale.bind(btn, true))
		btn.mouse_exited.connect(_hover_scale.bind(btn, false))
		tile.add_child(btn)
		var title_lbl := Label.new()
		var stock_n: int = int(_tableau_stock.get(cid, 0))
		var exp_prefix: String = "[exp] " if card.get("experimental", false) else ""
		title_lbl.text = "%s%s\n%dt · ×%d left" % [exp_prefix, card.get("title", cid), price, stock_n]
		title_lbl.add_theme_font_size_override("font_size", 11)
		title_lbl.add_theme_color_override("font_color", C_TEXT)
		title_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		title_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		title_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		title_lbl.custom_minimum_size = Vector2(CARD_TILE + 8, 30)
		title_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		if not can_buy:
			title_lbl.add_theme_color_override("font_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.45))
		tile.add_child(title_lbl)
		_tableau_box.add_child(tile)


const BUY_PRICE_MARKUP: int = 0   # Tableau buy = card's time_cost + this

func _buy_price(card: Dictionary) -> int:
	return int(card.get("time_cost", 1)) + BUY_PRICE_MARKUP


func _on_buy_card(cid: String) -> void:
	if _phase != Phase.PLANNING or _game_over:
		return
	var card: Dictionary = _action_cards.get(cid, {})
	var price: int = _buy_price(card)
	if _time < price:
		_log_line("[i]not enough Time to buy %s (need %d, have %d)[/i]" %
			[card.get("title", cid), price, _time])
		return
	if int(_tableau_stock.get(cid, 0)) <= 0:
		_log_line("[i]no %s left in the tableau[/i]" % card.get("title", cid))
		return
	_time -= price
	_hand_cards.append(cid)
	_tableau_stock[cid] = int(_tableau_stock[cid]) - 1
	_audio_sfx("card_play")
	var remaining: int = int(_tableau_stock[cid])
	if remaining > 0:
		_log_line("[color=#7cffb0]✦ bought [b]%s[/b][/color]  (cost %d, Time %d → %d, %d left in tableau)" %
			[card.get("title", cid), price, _time + price, _time, remaining])
	else:
		_log_line("[color=#7cffb0]✦ bought [b]%s[/b][/color]  (cost %d, Time %d → %d, [i]last copy[/i])" %
			[card.get("title", cid), price, _time + price, _time])
	_render()


func _card_summary(card: Dictionary) -> String:
	var out: PackedStringArray = []
	# Framework cards: triple-outcome dice card
	if card.has("double_success"):
		out.append("Roll the Threshold dice:")
		out.append("  ★★  " + str(card.get("double_success", "")))
		out.append("  ★   " + str(card.get("single_success", "")))
		out.append("  ✕   " + str(card.get("failure", "")))
	# Passive (e.g. SPEND IT)
	if card.has("passive_effect"):
		out.append(str(card.get("passive_effect", "")))
	# Requires
	var reqs: Array = card.get("requires", [])
	if not reqs.is_empty():
		var req_lines: PackedStringArray = []
		for r: Dictionary in reqs:
			req_lines.append(_describe_requirement(r))
		out.append("Requires: " + ", ".join(req_lines))
	# Effects (arcana cards)
	var effs: Array = card.get("effects", [])
	if not effs.is_empty():
		out.append("Effect:")
		for e: Dictionary in effs:
			out.append("  · " + _describe_effect(e))
	return "\n".join(out)


# Convert one requirement dict into a one-line English phrase.
func _describe_requirement(r: Dictionary) -> String:
	match String(r.get("kind", "")):
		"at_pos":          return "you at %s" % String(r.get("pos", "?")).to_upper()
		"at_threshold":    return "you at a THRESHOLD"
		"inventory_has":   return "carry %s" % String(r.get("item", "?")).to_upper()
		"inventory_has_contents": return "carry any CONTENTS"
		"item_at_pos":     return "an item is here"
		"win_conditions_met": return "win conditions met"
		"visitor_at_my_pos": return "someone on your space"
		"visitor_at_my_pos_progress_at_least":
			var vpn: int = int(r.get("n", 1))
			return "someone here you've already %s" % ["met", "GREETed", "LISTENed to", "DELIVERed to"][clampi(vpn, 0, 3)]
		"inventory_has_order_for_visitor_at_my_pos": return "their order in hand (ORDER WINDOW)"
		"at_or_adjacent_to_pos": return "you at or next to %s" % String(_space_def(String(r.get("pos", ""))).get("label", String(r.get("pos", "?")).to_upper()))
		"at_any_pos":
			var aps: PackedStringArray = []
			for ap in (r.get("any_of", []) as Array):
				aps.append(String(_space_def(String(ap)).get("label", String(ap).to_upper())))
			return "you at " + " / ".join(aps)
		"visitor_connected": return "%s connected" % String(_visitors_def.get(String(r.get("visitor", "")), {}).get("name", r.get("visitor", "?")))
		"flag_set": return String(r.get("key", "?")).replace("_", " ")
		"has_item": return "carry %s" % String(r.get("item", "?")).replace("_", " ").to_upper()
		"partner_at_my_pos": return "your partner on your space"
		"visitor_at_pos":
			var vap_name: String = String(_visitors_def.get(String(r.get("visitor", "")), {}).get("name", String(r.get("visitor", "someone")).replace("_", " ")))
			if String(r.get("pos", "")) == "":
				return "%s on your space" % vap_name
			return "%s at %s" % [vap_name, _req_space_label(String(r.get("pos", "")))]
		"flag_not_set": return "not after: %s" % String(r.get("key", "?")).replace("_", " ")
		"any_flag_set":
			var afs: PackedStringArray = []
			for afk in (r.get("keys", []) as Array):
				afs.append(String(afk).replace("_", " "))
			return "one of: " + " / ".join(afs)
		"meta_at_least": return "%s at least %d" % [String(r.get("key", "?")).replace("_", " "), int(r.get("value", r.get("n", 1)))]
		"inventory_count_at_least": return "carry %d × %s" % [int(r.get("n", r.get("value", 1))), String(r.get("item", "?")).replace("_", " ").to_upper()]
		"has_stagnation_below": return "Stagnation under %d" % int(r.get("n", 12))
		"has_doubt_below": return "Doubt under %d" % int(r.get("n", 7))
		"has_master_reel_below": return "master reel under %d" % int(r.get("n", 6))
		"visitor_in_bright_space": return "someone in a lit space"
		"turn_at_least": return "turn %d or later" % int(r.get("turn", r.get("n", 1)))
		"any_of":
			var aof: PackedStringArray = []
			for sub in (r.get("of", []) as Array):
				if sub is Dictionary:
					aof.append(_describe_requirement(sub))
			return "one of: " + " / ".join(aof)
	if String(r.get("kind", "")).begins_with("has_") and String(r.get("kind", "")).ends_with("_at_least"):
		return "%d %s" % [int(r.get("n", 1)), String(r.get("kind", "")).trim_prefix("has_").trim_suffix("_at_least").replace("_", " ")]
	return String(r.get("kind", "?"))


func _req_space_label(pos: String) -> String:
	return String(_space_def(pos).get("label", pos.replace("_", " ").to_upper()))


# Convert one effect dict into a one-line English phrase. Keeps card
# tooltips legible instead of dumping raw {kind: foo, ...} syntax.
# Names, not ids, in anything a player reads: the Gravity popup said
# "the_kid_at_the_glass arrives 1 turn(s) sooner" (round 6 review).
func _fx_visitor(v: Variant) -> String:
	var vid: String = str(v)
	var nm: Variant = (_visitors_def.get(vid, {}) as Dictionary).get("name", null)
	return str(nm) if nm != null and str(nm) != "" else vid.replace("_", " ")


func _fx_space(p: Variant) -> String:
	var sid: String = str(p)
	var lb: Variant = _space_def(sid).get("label", null)
	return str(lb).to_upper() if lb != null and str(lb) != "" else sid.replace("_", " ").to_upper()


func _describe_effect(e: Dictionary) -> String:
	var kind: String = String(e.get("kind", ""))
	match kind:
		"gain_time":      return "+%d Time" % int(e.get("amount", 1))
		"lose_time":      return "-%d Time" % int(e.get("amount", 1))
		"gain_inertia":   return "+%d %s" % [int(e.get("amount", 1)), _inertia_name()]
		"lose_inertia":   return "-%d %s" % [int(e.get("amount", 1)), _inertia_name()]
		"recover_sanity": return "+%d Sanity" % int(e.get("amount", 1))
		"lose_sanity":    return "-%d Sanity" % int(e.get("amount", 1))
		"spawn_threat":
			var tdef_lbl: Dictionary = _threats_def.get(String(e.get("threat_id", "")), {})
			return "Spawn threat: %s" % String(tdef_lbl.get("title", e.get("threat_id", "?")))
		"clear_threats_here": return "Clear any threat at your space"
		"clear_all_threats":  return "Clear EVERY threat on the board"
		"force_connect_visitor_at_my_pos": return "Connect any visitor at your space (bypasses progress + composite paths)"
		"disperse_visitors_here":          return "Push every visitor at your space to a random adjacent space"
		"gain_stagnation": return "+%d Stagnation" % int(e.get("amount", 1))
		"lose_stagnation": return "-%d Stagnation" % int(e.get("amount", 1))
		"gain_doubt":      return "+%d Doubt" % int(e.get("amount", 1))
		"lose_doubt":      return "-%d Doubt" % int(e.get("amount", 1))
		"gain_inspiration":return "+%d Inspiration" % int(e.get("amount", 1))
		"lose_inspiration":return "-%d Inspiration" % int(e.get("amount", 1))
		"spend_inspiration":return "-%d Inspiration (spent)" % int(e.get("amount", 1))
		"advance_piece_at_my_pos": return "Advance the piece at your space by %d" % int(e.get("amount", 1))
		"unfinish_piece":  return "Unfinish a piece by %d" % int(e.get("amount", 1))
		"unfinish_random_piece":          return "A random piece loses 1 progress"
		"unfinish_random_finished_arcana":return "A finished arcana de-finishes"
		"advance_steamboat":              return "Advance the steamboat by %d" % int(e.get("amount", 1))
		"steamboat_threshold_minus":      return "Steamboat completion threshold -%d" % int(e.get("amount", 1))
		"advance_wip":     return "Advance %s WIP by %d" % [String(e.get("wip", "?")), int(e.get("amount", 1))]
		"unlock_one_sealed_arcana":       return "Unlock one sealed arcana"
		"cancel_next_gravity":            return "Cancel the next Gravity card"
		"peek_gravity_top":               return "Peek next %d gravity cards%s" % [int(e.get("n", 3)), (" + rearrange" if e.get("rearrange", false) else "")]
		"set_cross_arcana_flag":          return "Set flag %s in %s" % [String(e.get("key", "?")), String(e.get("target", "?"))]
		"summon_demon":                   return "Summon demon %s for %d turns" % [String(e.get("id", "?")), int(e.get("duration_turns", 3))]
		"lock_threshold_open":            return "Lock %s open for %d turns" % [String(e.get("threshold", "?")), int(e.get("turns", 3))]
		"mark_space":                     return "Mark %s = %s" % [String(e.get("pos", "player_pos")), String(e.get("key", "?"))]
		"consume_inventory_for_contents":return "Consume %d items → contents" % int(e.get("amount", 3))
		"log":            return String(e.get("text", ""))
		"if_at":
			var then_e: Array = e.get("then", [])
			var sub: PackedStringArray = []
			for se: Dictionary in then_e:
				sub.append(_describe_effect(se))
			return "if you're at %s: %s" % [_fx_space(e.get("pos", "?")), " · ".join(sub)]
		"else":           return "otherwise no effect"
		"move_visitor":   return "%s moves to %s" % [_fx_visitor(e.get("visitor", "?")), _fx_space(e.get("to", "?"))]
		"ring_bell_tone": return "ring the BELL"
		"if_both_tones_rung":
			var then_e2: Array = e.get("then", [])
			var sub2: PackedStringArray = []
			for se: Dictionary in then_e2:
				sub2.append(_describe_effect(se))
			return "if both bell tones rung: %s" % " · ".join(sub2)
		"advance_next_visitor_arrival": return "next visitor arrives %d turn(s) sooner" % int(e.get("by", 1))
		"advance_visitor_arrival": return "%s arrives %s sooner" % [_fx_visitor(e.get("visitor", "?")), "a turn" if int(e.get("by", 1)) == 1 else "%d turns" % int(e.get("by", 1))]
		"increment_meta":   return "+1 %s" % String(e.get("key", "")).replace("_", " ")
		"if_meta_at_least":
			var then_e3: Array = e.get("then", [])
			var sub3: PackedStringArray = []
			for se: Dictionary in then_e3:
				sub3.append(_describe_effect(se))
			return "after %d %s: %s" % [int(e.get("value", 0)), String(e.get("key", "")).replace("_", " "), " · ".join(sub3)]
		"end_action_phase": return "ends your action phase if they connect" if bool(e.get("only_if_connected", false)) else "ends your action phase"
		"if_visitor_adjacent":
			var then_e4: Array = e.get("then", [])
			var sub4: PackedStringArray = []
			for se: Dictionary in then_e4:
				sub4.append(_describe_effect(se))
			return "if %s is here: %s" % [_fx_visitor(e.get("visitor", "?")), " · ".join(sub4)]
		"if_visitor_present":
			var then_e5: Array = e.get("then", [])
			var sub5: PackedStringArray = []
			for se: Dictionary in then_e5:
				sub5.append(_describe_effect(se))
			return "if %s has arrived: %s" % [_fx_visitor(e.get("visitor", "?")), " · ".join(sub5)]
		"if_at_pos_and_visitor_arrived_this_turn":
			return "if you're at %s when %s arrives: connect" % [_fx_space(e.get("pos", "?")), _fx_visitor(e.get("visitor", "?"))]
		"mark_connection": return "connect with %s" % _fx_visitor(e.get("visitor", "?"))
		"connect_visitor_at_my_pos": return "connect with any visitor on your space"
		"move_player_toward_threshold": return "pick a destination up to %d hop(s) away" % int(e.get("spaces", 1))
		"take_item_at_pos": return "pick up the top item here"
		"assemble_bindle": return "assemble the BUNDLE"
		"if_contents_is":
			var then_e6: Array = e.get("then", [])
			var sub6: PackedStringArray = []
			for se: Dictionary in then_e6:
				sub6.append(_describe_effect(se))
			return "if your contents is %s: %s" % [String(e.get("contents", "?")), " · ".join(sub6)]
		"auto_connect_visitor": return "connect with %s" % _fx_visitor(e.get("visitor", "?"))
		"trigger_win":     return "trigger the LEAP win"
		"set_next_time_reset": return "next Time reset = %d" % int(e.get("value", 6))
		"if_played_this_turn":
			return "if you played %s this turn..." % String(e.get("card", "?")).to_upper()
		"discard_hand":    return "discard %d card(s)" % int(e.get("amount", 1))
		"reveal_lore_token": return "lore token: %s" % String(e.get("token", "?")).replace("_", " ")
		"play_jukebox_track": return "play %s" % String(e.get("label", "track"))
		"advance_stranger_connection": return "advance Stranger connection"
	# Default: humanise the kind (snake_case → space-case)
	return kind.replace("_", " ")


# ── Tooltip builders for board nodes ────────────────────────────────

func _tooltip_for_space(s: Dictionary) -> String:
	var sid: String = s.get("id", "")
	var label: String = s.get("label", sid)
	var kind: String = s.get("kind", "named")
	var lines: PackedStringArray = []
	lines.append(label + ("  (you are here)" if sid == _player_pos else ""))
	match kind:
		"threshold": lines.append("Threshold — LEAP candidate when conditions are met.")
		"search":    lines.append("Search pile — play SEARCH or PICK UP here.")
		_:           pass
	if s.has("flavor"):
		lines.append(String(s.get("flavor", "")))
	# Pile count only — keep contents secret so search is a discovery
	# beat, not a spoiler in a tooltip.
	var pile_id: String = s.get("search_pile", "")
	if pile_id != "":
		var pile: Array = _pile_state.get(pile_id, [])
		if pile.is_empty():
			lines.append("Pile: (empty)")
		else:
			lines.append("Pile: %d item(s) — search to reveal" % pile.size())
	# What's here
	var here_visitors: PackedStringArray = []
	for vid in _visitors_state:
		var vst: Dictionary = _visitors_state[vid]
		if vst.get("arrived", false) and vst.get("pos", "") == sid:
			here_visitors.append(String(_visitors_def.get(vid, {}).get("name", vid)))
	if not here_visitors.is_empty():
		lines.append("Here: " + ", ".join(here_visitors))
	# Adjacency
	var adj: Array = (_location.get("adjacency", {}) as Dictionary).get(sid, [])
	if not adj.is_empty():
		var adj_names: PackedStringArray = []
		for nbr: String in adj:
			if nbr == "precipice_door" and not _flags.get("precipice_revealed", false):
				continue
			adj_names.append(nbr.replace("_", " "))
		lines.append("Connects to: " + ", ".join(adj_names))
	return "\n".join(lines)


func _tooltip_for_player() -> String:
	var lines: PackedStringArray = []
	lines.append("★ John Frank")
	lines.append("At: " + _player_pos.replace("_", " "))
	lines.append("Time %d  ·  Inertia %d  ·  Sanity %d" % [_time, _inertia, _sanity])
	if _bindle_assembled:
		lines.append("Bindle: assembled — LEAP at a threshold")
	else:
		var s_part: String = "stick" if _inventory.has("stick") else "(stick)"
		var c_part: String = "cloth" if _inventory.has("cloth") else "(cloth)"
		var k_part: String = "contents" if _has_contents() else "(contents)"
		lines.append("Bindle: " + s_part + " · " + c_part + " · " + k_part)
	return "\n".join(lines)


func _tooltip_for_visitor(vid: String) -> String:
	var v: Dictionary = _visitors_def.get(vid, {})
	var st: Dictionary = _visitors_state.get(vid, {})
	var lines: PackedStringArray = []
	lines.append("● " + String(v.get("name", vid)))
	if v.has("mood"):
		lines.append("mood: " + String(v.get("mood", "")))
	if st.get("connected", false):
		lines.append("✓ connected")
		if v.has("lore_text"):
			lines.append(String(v.get("lore_text", "")))
	elif st.get("claimed_turn", -1) >= 0:
		var remaining: int = int(_setup.get("claim_turns_to_consume", 2)) - (_turn - int(st["claimed_turn"]))
		lines.append("✕ claimed — %d turn(s) until consumed" % max(0, remaining))
	elif st.get("arrived", false):
		lines.append("at " + String(st.get("pos", "?")).replace("_", " "))
		# Waiter-sequence progress bar
		var p: int = int(st.get("progress", 0))
		var labels: PackedStringArray = ["GREET", "LISTEN", "DELIVER", "SIT WITH"]
		var marks: PackedStringArray = []
		for i in labels.size():
			var prefix: String = "✓ " if p > i else ("→ " if p == i else "  ")
			marks.append(prefix + labels[i])
		lines.append("Sequence: " + "  ".join(marks))
	# Special connect path (composite / card_played_n_times / etc.)
	var cv: Dictionary = v.get("connect_via", {})
	if not cv.is_empty() and not st.get("connected", false):
		lines.append("(or: " + _describe_connect_via_plain(cv) + ")")
	if v.has("tutorial_note"):
		lines.append("[hint] " + String(v.get("tutorial_note", "")))
	return "\n".join(lines)


# Tooltip-safe (no BBCode) version of _describe_connect_via.
func _describe_connect_via_plain(cv: Dictionary) -> String:
	match String(cv.get("kind", "")):
		"card_at_pos_with_visitor_adjacent":
			return "play %s at %s while they're at %s" % [
				String(cv.get("card", "?")).to_upper(),
				String(cv.get("player_pos", "?")).to_upper(),
				String(cv.get("visitor_pos", "?")).to_upper()]
		"card_at_pos":
			return "play %s at %s" % [
				String(cv.get("card", "?")).to_upper(),
				String(cv.get("player_pos", "?")).to_upper()]
		"card_at_pos_on_arrival_turn":
			return "play %s at %s on the turn they arrive" % [
				String(cv.get("card", "?")).to_upper(),
				String(cv.get("player_pos", "?")).to_upper()]
		"card_played_n_times":
			return "play %s %d times" % [
				String(cv.get("card", "?")).to_upper(), int(cv.get("times", 1))]
		"composite":
			var parts: PackedStringArray = []
			for sub: Dictionary in cv.get("all_of", []):
				parts.append(_describe_connect_via_plain(sub))
			return "; ".join(parts)
		"took_item":
			return "pick up %s" % String(cv.get("item", "?")).to_upper()
		"stood_on":
			return "stand at %s" % String(cv.get("pos", "?")).to_upper()
		"auto_on_bundle_with_contents":
			return "auto when you BUNDLE with %s" % String(cv.get("contents", "?"))
	return str(cv)


# The GRAVITY bar is one clamped line. It used to be rewritten as
# "GRAVITY\ntitle\nflavor" on every draw, so after the first Shadow
# the bar read only "GRAVITY" for the rest of the run (round 6 screen
# review); the opening "12 remaining" was a hard-coded number.
func _render_gravity_summary() -> void:
	if _gravity_card_label == null:
		return
	var left: int = _gravity_draw_pile.size()
	var left_s: String = "%d card%s left" % [left, "" if left == 1 else "s"]
	if _gravity_last_drawn.is_empty():
		_gravity_card_label.text = "[color=#7c8398]%s · the room draws one each turn[/color]" % left_s
	else:
		_gravity_card_label.text = "[color=#ff8060]last:[/color] [b]%s[/b]  [color=#7c8398]· %s[/color]" % [
			String(_gravity_last_drawn.get("title", "?")), left_s]


func _render_inventory() -> void:
	# Slim summary into the right-column bar. Full detail lives in the
	# ⛶ modal (see _build_inventory_modal_body).
	if _inv_summary_label == null:
		return
	# Bindle chrome is Fool-only — the other arcanas get a plain
	# item-count summary.
	if _arcana_id != "fool":
		if _inventory.is_empty():
			_inv_summary_label.text = "[color=#7c8398](nothing yet — search a pile)[/color]"
		else:
			_inv_summary_label.text = "[color=#c8a268]%d item(s) carried[/color] · click ⛶ for details" % _inventory.size()
		return
	if _bindle_assembled:
		_inv_summary_label.text = "[color=#ffd07a][b]BINDLE assembled[/b][/color] · %d item(s) carried · click ⛶ for details" % _inventory.size()
		return
	var have_stick: bool = _inventory.has("stick")
	var have_cloth: bool = _inventory.has("cloth")
	var have_contents: bool = _has_contents()
	var stick_chip: String = "[color=#7cffb0]✓ stick[/color]" if have_stick else "[color=#7c8398]· stick[/color]"
	var cloth_chip: String = "[color=#7cffb0]✓ cloth[/color]" if have_cloth else "[color=#7c8398]· cloth[/color]"
	var content_chip: String = "[color=#7cffb0]✓ contents[/color]" if have_contents else "[color=#7c8398]· contents[/color]"
	# Count non-bindle items
	var extra_count: int = 0
	for it in _inventory:
		var cat: String = String(_items_def.get(it, {}).get("category", ""))
		if cat != "bindle_component" and cat != "bindle_contents":
			extra_count += 1
	var extras: String = ""
	if extra_count > 0:
		extras = "  ·  [color=#c8a268]%d carried[/color]" % extra_count
	_inv_summary_label.text = "[b]BINDLE:[/b]  %s   %s   %s%s" % [stick_chip, cloth_chip, content_chip, extras]


func _render_visitors() -> void:
	for c in _visitors_box.get_children():
		c.queue_free()
	# "VISITORS · n here / m total" counts in the pane header. Counts
	# follow the same visibility rules as the rows below (hidden
	# conditionals and dormant unscheduled visitors don't leak).
	var v_here: int = 0
	var v_total: int = 0
	for cvid in _visitors_def:
		var cv: Dictionary = _visitors_def[cvid]
		var cst: Dictionary = _visitors_state.get(cvid, {})
		var c_arrived: bool = cst.get("arrived", false)
		if cv.get("hidden_until_arrived", false) and not c_arrived:
			continue
		if not c_arrived and not cst.has("scheduled_turn") and not cst.get("consumed", false):
			continue
		v_total += 1
		if c_arrived and not cst.get("consumed", false):
			v_here += 1
	var v_title: Label = _pane_title_labels.get("visitors") as Label
	if v_title != null:
		v_title.text = "  VISITORS · %d here / %d total" % [v_here, v_total]
	for vid in _visitors_def:
		var v: Dictionary = _visitors_def[vid]
		var st: Dictionary = _visitors_state.get(vid, {})
		# Fully-hidden visitors (e.g. conditional Anya before her trigger)
		# don't even occupy a slot in the list.
		if v.get("hidden_until_arrived", false) and not st.get("arrived", false):
			continue
		var arrived: bool = st.get("arrived", false)
		var name_s: String = v.get("name", vid) if arrived else String(v.get("placeholder_name", "someone"))
		var accent: String = v.get("accent", "#c8a268") if arrived else "#6e6258"
		var status: String = ""
		var hint_line: String = ""

		if st.get("connected", false):
			status = " [color=#7cffb0]✓ connected[/color]"
		elif st.get("claimed_turn", -1) >= 0:
			var remaining: int = int(_setup.get("claim_turns_to_consume", 2)) - (_turn - int(st["claimed_turn"]))
			status = " [color=#ff8060]✕ claimed (%d turns left)[/color]" % remaining
		elif arrived:
			var at_lbl: String = String(_space_def(String(st.get("pos", ""))).get("label", String(st.get("pos", "?"))))
			status = " [color=#c8a268]· at %s[/color]" % at_lbl
			# Where this person stands with you, and what's next: the
			# four beats as pips, or a note that they connect another way.
			var vcv: Variant = v.get("connect_via", null)
			# Wave-2 arcana have no GREET/LISTEN cards: every visitor there
			# connects through a scenario card (its tutorial note says which).
			if vid == "faith" or (vcv is Dictionary and not (vcv as Dictionary).is_empty()) \
					or not _action_cards.has("greet"):
				var via: PackedStringArray = _connect_cards_for(String(vid))
				var vp_w: int = clampi(int(st.get("progress", 0)), 0, 4)
				var step_c: String = _step_card_title(vp_w) if vp_w < 4 and _steps_connect(String(vid)) else ""
				if via.is_empty() and step_c != "":
					# A Wave-2 / major visitor who connects by this
					# arcana's own step cards (Empress: GREET THE PARTY →
					# SEAT → POUR WATER → STAND A BEAT): show the beats and
					# the card that takes the next one, not "their own way".
					status += "  [color=#7cffb0]%s[/color]  next [b]%s[/b]" % ["●".repeat(vp_w) + "○".repeat(4 - vp_w), step_c]
				elif via.is_empty():
					status += "  [color=#ffd07a]· their own way (click)[/color]"
				else:
					status += "  [color=#ffd07a]· through [b]%s[/b][/color]" % " / ".join(via)
			elif not v.get("helper", false):
				var vp: int = clampi(int(st.get("progress", 0)), 0, 4)
				var pips: String = "●".repeat(vp) + "○".repeat(4 - vp)
				var nxt_v: String = _STEP_VERBS[vp] if vp < 4 else ""
				status += "  [color=#7cffb0]%s[/color]%s" % [pips, ("  next [b]%s[/b]" % nxt_v) if nxt_v != "" else ""]
		elif st.has("scheduled_turn"):
			var diff: int = int(st["scheduled_turn"]) - _turn
			# Escalating hint: index by proximity to arrival (last hint = arriving now)
			var hints: Array = v.get("pre_arrival_hints", [])
			if not hints.is_empty():
				var idx: int = clamp(hints.size() - 1 - max(0, diff), 0, hints.size() - 1)
				hint_line = String(hints[idx])
			if diff <= 0:
				status = " [color=#7c8398]· any moment[/color]"
			else:
				status = " [color=#7c8398]· ~%dt[/color]" % diff
		else:
			# Dormant unscheduled (e.g. conditional w/o hidden flag): show nothing
			# rather than leak that they exist
			continue

		# Row = the HBoxContainer itself, with mouse_filter STOP so it
		# captures clicks. Children are mouse_filter IGNORE so they
		# don't intercept. (Button-as-wrapper broke layout — Button
		# isn't a Container and the HBox child got 0 size.)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 6)
		row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.mouse_filter = Control.MOUSE_FILTER_STOP
		row.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		row.tooltip_text = _tooltip_for_visitor(vid) + "\n\n(Click for full card view.)"
		row.gui_input.connect(func(ev: InputEvent) -> void:
			if ev is InputEventMouseButton:
				var mb := ev as InputEventMouseButton
				if mb.pressed and mb.button_index == MOUSE_BUTTON_LEFT:
					_open_visitor_view(vid))
		if arrived:
			var face: Texture2D = _visitor_face_texture(vid)
			if face:
				var face_rect := TextureRect.new()
				face_rect.texture = face
				face_rect.custom_minimum_size = Vector2(40, 40)
				face_rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
				face_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
				face_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
				row.add_child(face_rect)
			else:
				# Colored dot placeholder so the row reads as portrait-led
				var dot := Label.new()
				dot.text = "●"
				dot.add_theme_color_override("font_color", Color(accent))
				dot.add_theme_font_size_override("font_size", 22)
				dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
				row.add_child(dot)
		var rt := RichTextLabel.new()
		rt.bbcode_enabled = true
		rt.fit_content = true
		rt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		rt.add_theme_color_override("default_color", C_TEXT)
		_rt_sizes(rt, 12)
		rt.mouse_filter = Control.MOUSE_FILTER_IGNORE
		if hint_line != "" and not arrived:
			rt.text = "[color=%s]●[/color] [i]%s[/i]%s\n[color=#7c8398][i]   %s[/i][/color]" % [accent, name_s, status, hint_line]
		else:
			rt.text = "[color=%s]●[/color] %s%s" % [accent, name_s, status]
		row.add_child(rt)
		_visitors_box.add_child(row)


# ── Pane modal body builders ────────────────────────────────────────

# Short one-line hint for the phase, used in the phase-label tooltip
# so the player always knows what to do at the current beat without
# opening the full rules modal.
func _phase_what_now(p: int) -> String:
	match p:
		Phase.ACTION:
			return "ACTION — click cards in your HAND to play them, or click MOVE ↪ / a space label to walk. Click Advance → when done."
		Phase.PLANNING:
			return "PLANNING — buy non-starter cards from the TABLEAU (cost = card's Time). Unspent Time will carry into next turn. Click Advance →."
		Phase.SHADOW:
			return "SHADOW — the room takes its turn. A Gravity card flips and resolves. You don't make decisions here, just click Advance →."
		Phase.DRIFT:
			return "DRIFT — unclaimed visitors drift toward attractor spots. Click Advance →."
		Phase.UPKEEP:
			return "UPKEEP — cleanup. Inertia ticks if the room's hold is rising. Click Advance → to start the next turn."
	return ""


# Full How-to-Play modal body — every phase explained, plus a quick
# legend for connections, bindle, and the LEAP win.
func _build_phase_help_modal_body() -> Control:
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 14)
	var intro := RichTextLabel.new()
	intro.bbcode_enabled = true
	intro.fit_content = true
	intro.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	intro.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	intro.add_theme_color_override("default_color", C_TEXT)
	intro.add_theme_font_size_override("normal_font_size", 13)
	intro.text = "[i]Each turn cycles through five phases. The phase label at the top of the screen tells you which one you're in. Click the [b]End … →[/b] button above your hand to leave the current phase. The GOAL line under VISITORS ticks off what a win still needs.[/i]\n\n[b]On a pad:[/b] d-pad picks a card · A opens and plays it · X ends the phase · B backs out · Y next tutorial tip."
	vb.add_child(intro)
	if not _coach_steps().is_empty():
		var tips_btn := Button.new()
		tips_btn.text = "Show the tutorial tips"
		tips_btn.add_theme_font_size_override("font_size", 13)
		tips_btn.pressed.connect(func() -> void:
			var dim_h: Node = get_node_or_null("pane_modal_dim")
			if dim_h != null:
				_close_pane_modal(dim_h as ColorRect)
			_coach_start_if_due(true))
		vb.add_child(tips_btn)

	var phases: Array = [
		{
			"name": "ACTION",
			"goal": "Play cards from your HAND, walk the diner, connect with visitors.",
			"do": [
				"Click a HAND card to play it (costs the card's Time).",
				"Frame-cards (WALK / SPRINT / FOCUS / SEARCH / SHORT REST / LONG REST / DISTRACTION / GUARD / CLOSE CALL / SPEND IT / IMPROVISE) roll the Threshold dice; the outcome determines what they do.",
				"Click the [b]MOVE ↪[/b] button (or any adjacent space marker on the board) to walk 1 hop for 1 Time, no card needed.",
				"Pick up an item with PICK UP at a search-pile space.",
				"Phase ends when you click [b]Advance →[/b] (some cards end it automatically — e.g. SIT WITH when it connects).",
			],
		},
		{
			"name": "PLANNING",
			"goal": "Buy new cards. Reset Time.",
			"do": [
				"The TABLEAU row above the HAND shows non-starter cards available for purchase. Click a tableau card to buy it — costs the card's Time.",
				"Time refreshes — unspent Time carries over and adds to the base (6 per turn). End with 2 unspent → next turn starts with 8.",
				"Played starter cards (e.g. WIPE COUNTER, ADDRESS THE BELL) return to your hand for free. WALK, FOCUS, SEARCH and SHORT REST come back too, but a card you used rests through the next turn.",
				"BUNDLE auto-enters your hand when you have stick + cloth + a contents item. LEAP auto-enters once BUNDLE is played.",
			],
		},
		{
			"name": "SHADOW",
			"goal": "The room takes its turn.",
			"do": [
				"A Gravity card flips and resolves automatically. The card's effect happens to you — usually an Inertia tick, a claim on a visitor, or a forced choice.",
				"GUARD cards played earlier in the turn absorb the next Inertia tick.",
				"DISTRACTION cards played earlier can cancel the top Gravity card.",
				"Just click Advance → when you've read the card.",
			],
		},
		{
			"name": "DRIFT",
			"goal": "Visitors drift toward attractor spaces.",
			"do": [
				"Lingering, unconnected visitors drift toward the HOSTESS STAND, the BAR, or BOOTH 4 (the drift attractors).",
				"This phase is currently mostly flavor — full drift logic is coming. Click Advance →.",
			],
		},
		{
			"name": "UPKEEP",
			"goal": "Cleanup. Inertia tick. Visitor consumption.",
			"do": [
				"Inertia rises by 1 per turn baseline. Some Gravity effects make it rise faster.",
				"Claimed patrons who weren't helped in time tick toward consumption.",
				"At Inertia 7+ the deck thickens. At Inertia 12 you've lost — the 24-hour diner of the soul.",
				"Click Advance → and the next ACTION turn begins.",
			],
		},
	]
	for ph: Dictionary in phases:
		var section := PanelContainer.new()
		section.add_theme_stylebox_override("panel", _make_panel_style())
		var inner := VBoxContainer.new()
		inner.add_theme_constant_override("separation", 4)
		section.add_child(inner)
		var hdr := RichTextLabel.new()
		hdr.bbcode_enabled = true
		hdr.fit_content = true
		hdr.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		hdr.add_theme_color_override("default_color", C_TEXT)
		hdr.add_theme_font_size_override("normal_font_size", 14)
		hdr.text = "[color=#c8a268][b]%s[/b][/color]  —  [i]%s[/i]" % [ph["name"], ph["goal"]]
		inner.add_child(hdr)
		for line: String in ph.get("do", []):
			var item := RichTextLabel.new()
			item.bbcode_enabled = true
			item.fit_content = true
			item.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			item.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			item.add_theme_color_override("default_color", C_TEXT)
			item.add_theme_font_size_override("normal_font_size", 12)
			item.text = "  · " + line
			inner.add_child(item)
		vb.add_child(section)

	# Win / loss legend
	var legend := PanelContainer.new()
	legend.add_theme_stylebox_override("panel", _make_panel_style())
	var lvb := VBoxContainer.new()
	lvb.add_theme_constant_override("separation", 4)
	legend.add_child(lvb)
	var lhdr := Label.new()
	lhdr.text = "  WIN / LOSS"
	lhdr.add_theme_color_override("font_color", C_ACCENT)
	lhdr.add_theme_font_size_override("font_size", 13)
	lvb.add_child(lhdr)
	var llr := RichTextLabel.new()
	llr.bbcode_enabled = true
	llr.fit_content = true
	llr.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	llr.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	llr.add_theme_color_override("default_color", C_TEXT)
	llr.add_theme_font_size_override("normal_font_size", 12)
	llr.text = "[b]WIN:[/b] %s\n\n[b]LOSS:[/b] %s" % [_win_summary_text(), _loss_summary_text()]
	lvb.add_child(llr)
	vb.add_child(legend)
	return vb


# Build the WIN legend line from the keys the engine actually honors
# in this setup's win_conditions (see _win_conditions_met and
# _force_end_of_shift_check) instead of hardcoded Fool text. If the
# setup carries an authored description, that wins.
func _win_summary_text() -> String:
	var wc: Dictionary = _setup.get("win_conditions", {})
	var authored: String = String(wc.get("description", _setup.get("win_description", "")))
	if authored != "":
		return authored
	var parts: PackedStringArray = []
	if _arcana_id == "fool":
		parts.append("assemble the BUNDLE (stick + cloth + a contents item)")
	parts.append("connect with at least %d visitors" % int(wc.get("require_visitors_connected_min", 3)))
	if wc.has("require_hard_mood_connections_min"):
		parts.append("%d of them hard-mood" % int(wc.get("require_hard_mood_connections_min", 0)))
	if wc.has("require_orders_delivered_min"):
		parts.append("deliver at least %d orders by end of shift" % int(wc.get("require_orders_delivered_min", 0)))
	if wc.has("require_pieces_completed_min"):
		parts.append("complete at least %d pieces" % int(wc.get("require_pieces_completed_min", 0)))
	if _arcana_id == "fool":
		parts.append("keep Inertia under %d" % int(wc.get("require_inertia_below", 7)))
		parts.append("keep Faith adjacent")
		parts.append("play LEAP at an open threshold")
	else:
		if wc.has("require_doubt_below"):
			parts.append("keep Doubt under %d" % int(wc.get("require_doubt_below", 99)))
		if wc.has("require_stagnation_below"):
			parts.append("keep Stagnation under %d" % int(wc.get("require_stagnation_below", 99)))
		if bool(wc.get("require_threshold_space", true)):
			parts.append("finish at an open threshold")
	return ", ".join(parts) + "."


# LOSS legend line from the setup's loss_conditions (as honored by
# _check_game_end and the per-arcana loss triggers).
func _loss_summary_text() -> String:
	var lc: Dictionary = _setup.get("loss_conditions", {})
	var parts: PackedStringArray = []
	# Every arcana can lose this way (_check_game_end defaults to 12, and
	# the room's attention raises Inertia for all of them), so say so.
	parts.append("Inertia reaches %d%s" % [int(lc.get("inertia_max", 12)), " (the 24-hour diner of the soul)" if _arcana_id == "fool" else ""])
	if lc.has("stagnation_max"):
		parts.append("Stagnation reaches %d" % int(lc.get("stagnation_max", 12)))
	if lc.has("doubt_max"):
		parts.append("Doubt reaches %d" % int(lc.get("doubt_max", 7)))
	parts.append("%d visitors stay claimed and get consumed" % int(lc.get("visitors_claimed_max", 3)))
	return " [i]or[/i] ".join(parts) + "."


func _build_log_modal_body() -> Control:
	# Full log — read from _log_buffer (RichTextLabel.append_text
	# doesn't update its .text property, so we keep our own copy).
	var rt := RichTextLabel.new()
	rt.bbcode_enabled = true
	rt.fit_content = true
	rt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rt.add_theme_color_override("default_color", C_TEXT)
	rt.add_theme_font_size_override("normal_font_size", 12)
	rt.scroll_following = true
	rt.text = "\n".join(_log_buffer)
	# Opening the modal counts as catching up.
	_log_unread_count = 0
	_update_log_unread_badge()
	return rt


func _build_inventory_modal_body() -> Control:
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 8)
	# Bindle status header
	var status := RichTextLabel.new()
	status.bbcode_enabled = true
	status.fit_content = true
	status.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	status.add_theme_color_override("default_color", C_TEXT)
	status.add_theme_font_size_override("normal_font_size", 14)
	if _bindle_assembled:
		status.text = "[color=#ffd07a][b]BINDLE assembled.[/b][/color] Play LEAP at any open threshold to win."
	else:
		var s_part: String = "[color=#7cffb0]stick[/color]" if _inventory.has("stick") else "[color=#7c8398]stick[/color]"
		var c_part: String = "[color=#7cffb0]cloth[/color]" if _inventory.has("cloth") else "[color=#7c8398]cloth[/color]"
		var k_part: String = "[color=#7cffb0]contents[/color]" if _has_contents() else "[color=#7c8398]contents[/color]"
		status.text = "[b]Bindle:[/b]  %s  ·  %s  ·  %s" % [s_part, c_part, k_part]
	vb.add_child(status)
	vb.add_child(HSeparator.new())
	if _inventory.is_empty():
		var empty := Label.new()
		empty.text = "  Nothing in inventory yet. Search at a pile space (REGISTER, BOOTH 6, JUKEBOX, CARD WALL, UNDER COUNTER, PAY PHONE, KITCHEN ALCOVE)."
		empty.add_theme_color_override("font_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.7))
		empty.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		empty.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		vb.add_child(empty)
		return vb
	# Per-item rows
	for item_id: String in _inventory:
		var item: Dictionary = _items_def.get(item_id, {})
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 10)
		row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var art: Texture2D = _load_texture_silent(_art_path_item(item_id))
		if art:
			var ico := TextureRect.new()
			ico.texture = art
			ico.custom_minimum_size = Vector2(64, 64)
			ico.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			ico.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			row.add_child(ico)
		var text := RichTextLabel.new()
		text.bbcode_enabled = true
		text.fit_content = true
		text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		text.add_theme_color_override("default_color", C_TEXT)
		text.add_theme_font_size_override("normal_font_size", 12)
		var cat: String = item.get("category", "")
		var cat_label: String = ""
		match cat:
			"bindle_component": cat_label = "[color=#c8a268]bindle component[/color]"
			"bindle_contents":  cat_label = "[color=#ffd07a]bindle contents[/color]"
			"consumable":       cat_label = "[color=#7cffb0]consumable[/color]"
			"passive":          cat_label = "[color=#9bc3ff]passive[/color]"
			"jukebox_track":    cat_label = "[color=#c8a268]jukebox track[/color]"
			_:                  cat_label = "[color=#7c8398]item[/color]"
		text.text = "[b]%s[/b]   %s\n[i]%s[/i]" % [
			item.get("title", item_id), cat_label, item.get("flavor", "")]
		row.add_child(text)
		vb.add_child(row)
	return vb


func _build_visitors_modal_body() -> Control:
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 12)
	for vid in _visitors_def:
		var v: Dictionary = _visitors_def[vid]
		var st: Dictionary = _visitors_state.get(vid, {})
		var arrived: bool = st.get("arrived", false)
		# Hidden conditional visitors stay hidden in the modal too
		if v.get("hidden_until_arrived", false) and not arrived:
			continue
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 10)
		row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var face: Texture2D = _visitor_face_texture(vid) if arrived else null
		if face:
			var ico := TextureRect.new()
			ico.texture = face
			ico.custom_minimum_size = Vector2(72, 72)
			ico.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			ico.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			row.add_child(ico)
		var text := RichTextLabel.new()
		text.bbcode_enabled = true
		text.fit_content = true
		text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		text.add_theme_color_override("default_color", C_TEXT)
		text.add_theme_font_size_override("normal_font_size", 12)
		var name_s: String = v.get("name", vid) if arrived else String(v.get("placeholder_name", "someone"))
		var accent: String = v.get("accent", "#c8a268") if arrived else "#6e6258"
		var lines: PackedStringArray = []
		lines.append("[color=%s][b]%s[/b][/color]" % [accent, name_s])
		if st.get("connected", false):
			lines.append("[color=#7cffb0]✓ connected[/color]  —  " + String(v.get("lore_text", "")))
		elif st.get("claimed_turn", -1) >= 0:
			var remaining: int = int(_setup.get("claim_turns_to_consume", 2)) - (_turn - int(st["claimed_turn"]))
			lines.append("[color=#ff8060]✕ claimed — %d turns until they're consumed[/color]" % remaining)
		elif arrived:
			lines.append("at [b]%s[/b]" % st.get("pos", "?"))
		elif st.has("scheduled_turn"):
			var diff: int = int(st["scheduled_turn"]) - _turn
			var hints: Array = v.get("pre_arrival_hints", [])
			if not hints.is_empty():
				var idx: int = clamp(hints.size() - 1 - max(0, diff), 0, hints.size() - 1)
				lines.append("[i]%s[/i]" % String(hints[idx]))
			lines.append("[color=#7c8398]· arriving in ~%d turns[/color]" % max(0, diff))
		# Connect requirement
		var cv: Dictionary = v.get("connect_via", {})
		if not cv.is_empty() and not st.get("connected", false):
			lines.append("[color=#c8a268]Connect:[/color] %s" % _describe_connect_via(cv))
		text.text = "\n".join(lines)
		row.add_child(text)
		vb.add_child(row)
	return vb


func _describe_connect_via(cv: Dictionary) -> String:
	match cv.get("kind", ""):
		"card_at_pos_with_visitor_adjacent":
			return "play [b]%s[/b] at [b]%s[/b] while they're at [b]%s[/b]" % [
				String(cv.get("card", "?")).to_upper(),
				String(cv.get("player_pos", "?")).to_upper(),
				String(cv.get("visitor_pos", "?")).to_upper()]
		"card_at_pos":
			return "play [b]%s[/b] at [b]%s[/b]" % [
				String(cv.get("card", "?")).to_upper(),
				String(cv.get("player_pos", "?")).to_upper()]
		"card_at_pos_on_arrival_turn":
			return "play [b]%s[/b] at [b]%s[/b] on the turn they arrive" % [
				String(cv.get("card", "?")).to_upper(),
				String(cv.get("player_pos", "?")).to_upper()]
		"card_played_n_times":
			return "play [b]%s[/b] %d times" % [
				String(cv.get("card", "?")).to_upper(), int(cv.get("times", 1))]
		"composite":
			var parts: PackedStringArray = []
			for sub: Dictionary in cv.get("all_of", []):
				parts.append("· " + _describe_connect_via(sub))
			return "\n   " + "\n   ".join(parts)
		"took_item":
			return "pick up [b]%s[/b]" % String(cv.get("item", "?")).to_upper()
		"stood_on":
			return "stand at [b]%s[/b]" % String(cv.get("pos", "?")).to_upper()
		"auto_on_bundle_with_contents":
			return "auto-connect when you BUNDLE with [b]%s[/b]" % String(cv.get("contents", "?"))
	return str(cv)


func _build_gravity_modal_body() -> Control:
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 8)
	var header := RichTextLabel.new()
	header.bbcode_enabled = true
	header.fit_content = true
	header.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_theme_color_override("default_color", C_TEXT)
	header.add_theme_font_size_override("normal_font_size", 14)
	header.text = "[color=#c8a268][b]Gravity deck[/b][/color]  ·  %d cards remaining" % _gravity_draw_pile.size()
	vb.add_child(header)
	vb.add_child(HSeparator.new())
	# Cards still in the deck — shown FACE DOWN (don't spoil), just by count
	# per title? No — spec wants full content. We'll show titles + flavor
	# since the player has the right to read every card in the deck.
	var by_id: Dictionary = {}
	for c: Dictionary in _gravity_deck_def.get("cards", []):
		by_id[c.get("id", "")] = c
	for cid: String in _gravity_draw_pile:
		var c: Dictionary = by_id.get(cid, {})
		var rt := RichTextLabel.new()
		rt.bbcode_enabled = true
		rt.fit_content = true
		rt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		rt.add_theme_color_override("default_color", C_TEXT)
		rt.add_theme_font_size_override("normal_font_size", 12)
		rt.text = "[b]%s[/b]\n[color=#7c8398][i]%s[/i][/color]" % [c.get("title", cid), c.get("flavor", "")]
		vb.add_child(rt)
	return vb


# ── Render-all ───────────────────────────────────────────────────────

func _render() -> void:
	if _game_over:
		return
	# Auto-grant milestone cards into hand — these are awards, not
	# purchases, so they shouldn't sit in the tableau shop for the
	# user to figure out they need to buy. Granted the moment the
	# trigger condition fires.
	if _has_all_bindle_components() and not _bindle_assembled and not ("bundle" in _hand_cards):
		_hand_cards.append("bundle")
		_log_line("[color=#ffd07a][b]BUNDLE in hand[/b] — all three components collected.[/color]")
		_show_toast("[b]BUNDLE[/b] is in your hand — assemble it.", "#ffd07a")
	if _bindle_assembled and not ("leap" in _hand_cards):
		_hand_cards.append("leap")
		_log_line("[color=#ffd07a][b]LEAP in hand[/b] — bindle assembled.[/color]")
		_show_toast("[b]LEAP[/b] unlocked — play it at any open threshold.", "#ffd07a")
	# THE RUSH, FULL HOUSE, THE SPLIT SHIFT: no bundle, so LEAP comes
	# once the orders and connections are done, for the walk out.
	if _arcana_id == "fool" and not bool((_setup.get("win_conditions", {}) as Dictionary).get("require_bindle_assembled", true)) \
			and _action_cards.has("leap") and not ("leap" in _hand_cards) and not _game_over and _wave2_ready_but_door():
		_hand_cards.append("leap")
		_log_line("[color=#ffd07a][b]LEAP in hand[/b] — the shift's work is done; walk out a door.[/color]")
		_show_toast("[b]LEAP[/b] is in your hand — play it at a door.", "#ffd07a")
	if _action_cards.has("step_through") and not ("step_through" in _hand_cards) \
			and not _game_over and _wave2_ready_but_door():
		_hand_cards.append("step_through")
		var st_t: String = String(_action_cards["step_through"].get("title", "STEP THROUGH"))
		_log_line("[color=#ffd07a][b]%s in hand[/b] — everything's done but the door.[/color]" % st_t)
		_show_toast("[b]%s[/b] is in your hand — play it at a door." % st_t, "#ffd07a")
	_phase_label.text = "PHASE: " + Phase.keys()[_phase]
	_phase_label.tooltip_text = _phase_what_now(_phase) + "\n\n(Click for full rules.)"
	_relayout_hud()
	var max_turns_ui: int = int(_setup.get("max_turns", 14))
	_turn_label.text  = "Turn %d / %d" % [_turn, max_turns_ui]
	_time_label.text  = "Time %d / %d" % [_time, _next_time_reset]
	_inertia_label.text = "%s %d / %d" % [_inertia_name(), _inertia, _inertia_cap()]
	_sanity_label.text  = "Sanity %d" % _sanity
	# Major-arcana per-hand stats. Stagnation + Doubt are shared across
	# Magician / Priestess / Empress (all three feel the room sour and
	# the keeper / listener / maker doubt). The third slot is per-arcana:
	#   · Magician — Inspiration
	#   · Priestess — Insight + master Reel readout
	#   · Empress — Harvest + Bloom readout (Bloom is the POSITIVE
	#     doom-clock; Harvest is the spendable currency)
	# Pieces is Magician-only.
	var is_magician: bool = (_arcana_id == "magician")
	var is_priestess: bool = (_arcana_id == "priestess")
	var is_empress: bool = (_arcana_id == "empress")
	var is_emperor: bool = (_arcana_id == "emperor")
	var is_hierophant: bool = (_arcana_id == "hierophant")
	var is_lovers: bool = (_arcana_id == "lovers")
	var is_chariot: bool = (_arcana_id == "chariot")
	var is_major_arcana: bool = is_magician or is_priestess or is_empress or is_emperor or is_hierophant or is_lovers or is_chariot
	if _stagnation_label != null:
		_stagnation_label.visible = is_major_arcana
		if is_major_arcana:
			var s_max: int = int(_setup.get("loss_conditions", {}).get("stagnation_max", 12))
			_stagnation_label.text = "Stagnation %d / %d" % [_stagnation, s_max]
	if _doubt_label != null:
		_doubt_label.visible = is_major_arcana
		if is_major_arcana:
			_doubt_label.text = "Doubt %d / %d" % [_doubt, _doubt_max]
	if _inspiration_label != null:
		_inspiration_label.visible = is_major_arcana
		if is_magician:
			_inspiration_label.text = "Inspiration %d" % _inspiration
		elif is_priestess:
			_inspiration_label.text = "Insight %d  ·  Reel %d / %d" % [_insight, _master_reel, _master_reel_threshold]
		elif is_empress:
			_inspiration_label.text = "Harvest %d  ·  Bloom %d / %d" % [_harvest, _bloom, _bloom_threshold]
		elif is_emperor:
			_inspiration_label.text = "Authority %d  ·  Ledger %d / %d" % [_authority, _ledger, _ledger_threshold]
		elif is_hierophant:
			_inspiration_label.text = "Doctrine %d  ·  Signal %d / %d" % [_doctrine, _signal, _signal_threshold]
		elif is_lovers:
			_inspiration_label.text = "Verb %d  ·  Sync %d / %d" % [_verb, _sync, _sync_threshold]
		elif is_chariot:
			_inspiration_label.text = "Fuel %d  ·  Miles %d / %d" % [_fuel, _miles, _miles_threshold]
	if _pieces_label != null:
		_pieces_label.visible = is_magician
		if is_magician:
			_pieces_label.text = "Pieces %d" % _pieces_completed
	# Inertia + Sanity are Fool-only — hide for the other arcanas.
	# EXCEPT once Inertia is climbing: "the room learns you" adds Inertia
	# on every Gravity reshuffle for every arcana, and _check_game_end
	# ends the run at 12 — 59 of 140 major-arcana bot runs (2026-12-20)
	# ended on a stat the screen never showed. Show it while it's live.
	if _inertia_label != null and is_major_arcana:
		_inertia_label.visible = _inertia > 0
	if _sanity_label != null and is_major_arcana:
		_sanity_label.visible = false
	# Push current pressure to the BGM audio manipulator — Stagnation
	# muffles the room, Doubt distorts it. Only applies to Magician
	# runs; the Fool's stats don't drive this surface.
	if is_magician and _audio_manipulator != null:
		var s_max_for_audio: float = float(_setup.get("loss_conditions", {}).get("stagnation_max", 12))
		var d_max_for_audio: float = float(_doubt_max)
		_audio_manipulator.update_stagnation(float(_stagnation) / max(1.0, s_max_for_audio))
		_audio_manipulator.update_doubt(float(_doubt) / max(1.0, d_max_for_audio))
	# Layered (stems) music follows the room: threats on the board and the
	# run's losing stat bring in bass → drums → lead (AudioMgr layers at
	# 0.25 / 0.5 / 0.75). Plain stereo tracks ignore this.
	var threat_frac: float = clampf(float(_threats_active.size()) / 3.0, 0.0, 1.0)
	var stat_frac: float = 0.0
	if is_magician:
		var s_max_i: float = float(_setup.get("loss_conditions", {}).get("stagnation_max", 12))
		stat_frac = maxf(float(_stagnation) / maxf(1.0, s_max_i), float(_doubt) / maxf(1.0, float(_doubt_max)))
	elif not is_major_arcana:
		# the Fool: Inertia climbs toward 11, Sanity drains toward 0
		stat_frac = maxf(float(_inertia) / 11.0, 1.0 - float(_sanity) / maxf(1.0, float(_sanity_max)))
	AudioMgr.set_music_intensity(clampf(0.25 + 0.45 * threat_frac + 0.30 * clampf(stat_frac, 0.0, 1.0), 0.0, 1.0))
	# Evocative tooltips driven by the current value — the player
	# hovers and gets the room's mood at that pressure level.
	_inertia_label.tooltip_text = _inertia_mood(_inertia)
	_sanity_label.tooltip_text = _sanity_mood(_sanity)
	_time_label.tooltip_text = "Time is your action budget for the turn: cards and steps spend it. It refills in PLANNING; what you don't spend is lost."
	_turn_label.tooltip_text = "Each turn cycles ACTION → PLANNING → SHADOW → DRIFT → UPKEEP."
	# Flash labels on change — green for gain, red for loss
	# (Inertia inverted: rising is bad, falling is good)
	if _last_rendered_time != -1 and _time != _last_rendered_time:
		_pulse_label(_time_label, Color(0.49, 1.0, 0.69) if _time > _last_rendered_time else Color(1.0, 0.50, 0.39))
	if _last_rendered_inertia != -1 and _inertia != _last_rendered_inertia:
		_pulse_label(_inertia_label, Color(0.49, 1.0, 0.69) if _inertia < _last_rendered_inertia else Color(1.0, 0.50, 0.39))
	if _last_rendered_sanity != -1 and _sanity != _last_rendered_sanity:
		_pulse_label(_sanity_label, Color(0.49, 1.0, 0.69) if _sanity > _last_rendered_sanity else Color(1.0, 0.50, 0.39))
	# Major-arcana stats pulse too (Stagnation / Doubt inverted like
	# Inertia: rising is bad; the third-slot currency rising is good).
	if _last_rendered_stagnation != -1 and _stagnation != _last_rendered_stagnation:
		_pulse_label(_stagnation_label, Color(0.49, 1.0, 0.69) if _stagnation < _last_rendered_stagnation else Color(1.0, 0.50, 0.39))
	if _last_rendered_doubt != -1 and _doubt != _last_rendered_doubt:
		_pulse_label(_doubt_label, Color(0.49, 1.0, 0.69) if _doubt < _last_rendered_doubt else Color(1.0, 0.50, 0.39))
	var arcana_stat: int = 0
	if is_magician:
		arcana_stat = _inspiration
	elif is_priestess:
		arcana_stat = _insight
	elif is_empress:
		arcana_stat = _harvest
	elif is_emperor:
		arcana_stat = _authority
	elif is_hierophant:
		arcana_stat = _doctrine
	elif is_lovers:
		arcana_stat = _verb
	elif is_chariot:
		arcana_stat = _fuel
	if _last_rendered_arcana_stat != -1 and arcana_stat != _last_rendered_arcana_stat:
		_pulse_label(_inspiration_label, Color(0.49, 1.0, 0.69) if arcana_stat > _last_rendered_arcana_stat else Color(1.0, 0.50, 0.39))
	_last_rendered_time = _time
	_last_rendered_inertia = _inertia
	_last_rendered_sanity = _sanity
	_last_rendered_stagnation = _stagnation
	_last_rendered_doubt = _doubt
	_last_rendered_arcana_stat = arcana_stat
	_player_pos_label.text = "at: " + String(_space_def(_player_pos).get("label", _player_pos.replace("_", " ").to_upper()))
	# Bindle chrome is Fool-only.
	_bindle_label.visible = (_arcana_id == "fool")
	if _bindle_label.visible:
		_bindle_label.text = "Bindle: " + _bindle_display()
	# Live goal readout in the VISITORS pane header area.
	if _goal_label != null:
		_goal_label.text = _goal_line_text()
	# Rebuild the board so the » chevron + highlight color follow
	# the player to their new space. Cheap (~20 labels).
	_render_board()
	_position_meeples()
	_render_hand()
	_render_tableau()
	_render_visitors()
	_render_inventory()
	_render_gravity_summary()
	_update_advance_label()
	if _coach != null and is_instance_valid(_coach):
		_coach.refresh()
	if _pad_mode:
		call_deferred("_pad_restore_focus")


# One-line "GOAL · connect n/m · inertia < k" readout built from the
# honored win keys vs live state. Fool tracks Inertia; the majors
# track Doubt / Stagnation ceilings instead.
func _goal_line_text() -> String:
	var parts: PackedStringArray = []
	for it: Dictionary in _goal_items():
		var done: bool = bool(it.get("done", false))
		parts.append("[color=%s]%s %s[/color]" % ["#7cffb0" if done else "#e8d8b0", "✓" if done else "○", String(it.get("label", ""))])
	var out: String = "  [color=#c8a268][b]GOAL[/b][/color]  " + "  ".join(parts)
	var clocks: PackedStringArray = _deadline_lines()
	if not clocks.is_empty():
		out += "\n  [color=#ffb060][b]CLOCK[/b][/color]  " + "  ".join(clocks)
	return out


# Loss clocks still running (scenario_deadlines whose key is a loss
# condition): "○ register closed at mausoleum · by turn 8". Red on the
# last turn. Story beats (keys that aren't losses) stay a surprise.
func _deadline_lines() -> PackedStringArray:
	var lines: PackedStringArray = []
	var lc: Dictionary = _setup.get("loss_conditions", {})
	for d in (_setup.get("scenario_deadlines", []) as Array):
		if not (d is Dictionary):
			continue
		var dd: Dictionary = d
		var key: String = String(dd.get("key", ""))
		if not lc.has(key) or _flag_or_meta_true(key):
			continue
		var unless: String = String(dd.get("unless", ""))
		if unless != "" and _flag_or_meta_true(unless):
			continue
		var by_turn: int = int(dd.get("by_turn", 0))
		var af: String = String(dd.get("after_flag", ""))
		if af != "":
			var sk: String = "deadline_started:" + key
			if not _meta.has(sk):
				if not _flag_or_meta_true(af):
					continue
				by_turn = _turn + int(dd.get("turns", 1)) - 1
			else:
				by_turn = int(_meta[sk]) + int(dd.get("turns", 1)) - 1
		if by_turn <= 0:
			continue
		var col: String = "#ff6a50" if _turn >= by_turn else "#e8d8b0"
		if unless != "":
			lines.append("[color=%s]○ %s · by the end of turn %d[/color]" % [col, unless.replace("_", " "), by_turn])
		else:
			lines.append("[color=%s]○ finish by the end of turn %d, or: %s[/color]" % [col, by_turn, key.replace("_", " ")])
	lines.append_array(_waiting_beat_lines())
	return lines


# Story beats a card in hand is waiting on, so a gated card doesn't read
# as broken: "○ Beatrice calls your names · turn 4". A beat is a
# scenario_deadlines entry whose key isn't a loss; it sets its flag at
# the start of the turn after by_turn. A turn_at_least gate shows too.
func _waiting_beat_lines() -> PackedStringArray:
	var out: PackedStringArray = []
	var lc: Dictionary = _setup.get("loss_conditions", {})
	var beats: Dictionary = {}
	for d in (_setup.get("scenario_deadlines", []) as Array):
		if d is Dictionary and not lc.has(String((d as Dictionary).get("key", ""))):
			beats[String((d as Dictionary).get("key", ""))] = d
	var seen: Dictionary = {}
	for cid in _hand_cards:
		var card: Dictionary = _action_cards.get(cid, {})
		var flat: Array = []
		_flatten_requirements(card.get("requires", []), flat)
		for r: Dictionary in flat:
			var rk: String = String(r.get("kind", ""))
			if rk == "turn_at_least":
				var tn: int = int(r.get("turn", r.get("n", 1)))
				var tkey: String = "turn:%s" % cid
				if _turn < tn and not seen.has(tkey):
					seen[tkey] = true
					out.append("[color=#c8a268]○ %s opens · turn %d[/color]" % [String(card.get("title", cid)), tn])
				continue
			if rk != "flag_set":
				continue
			var key: String = String(r.get("key", ""))
			if key == "" or seen.has(key) or not beats.has(key) or _flag_or_meta_true(key):
				continue
			seen[key] = true
			var bd: Dictionary = beats[key]
			var words: String = key.replace("_", " ")
			words = words[0].to_upper() + words.substr(1)
			var when: String = ""
			var af: String = String(bd.get("after_flag", ""))
			if af != "":
				var sk: String = "deadline_started:" + key
				if _meta.has(sk):
					when = "turn %d" % (int(_meta[sk]) + int(bd.get("turns", 1)))
				else:
					when = "after %s" % af.replace("_", " ")
			elif int(bd.get("by_turn", 0)) > 0:
				when = "turn %d" % (int(bd.get("by_turn", 0)) + 1)
			if when == "":
				continue
			out.append("[color=#c8a268]○ %s · %s[/color]" % [words, when])
	return out


func _flatten_requirements(reqs: Variant, out: Array) -> void:
	if not (reqs is Array):
		return
	for r in reqs:
		if not (r is Dictionary):
			continue
		out.append(r)
		if String((r as Dictionary).get("kind", "")) == "any_of":
			_flatten_requirements((r as Dictionary).get("of", []), out)


# The win as a checklist the player can read at a glance: each part
# the engine actually checks, ticked when it holds right now. Built
# from the same keys _win_conditions_met / _force_end_of_shift_check
# read, so it can't promise a win the engine won't give.
func _goal_items() -> Array:
	var wc: Dictionary = _setup.get("win_conditions", {})
	var out: Array = []
	if _arcana_id == "fool" and bool(wc.get("require_bindle_assembled", true)):
		out.append({"label": "bundle", "done": _bindle_assembled})
	var need_connect: int = int(wc.get("require_visitors_connected_min", 3))
	out.append({"label": "connect %d/%d" % [_connections_made.size(), need_connect],
		"done": _connections_made.size() >= need_connect})
	if wc.has("require_orders_delivered_min"):
		var od: int = int(_flags.get("orders_delivered", 0))
		var on: int = int(wc.get("require_orders_delivered_min", 0))
		out.append({"label": "orders %d/%d" % [od, on], "done": od >= on})
	if wc.has("require_doubt_below"):
		out.append({"label": "doubt < %d" % int(wc.get("require_doubt_below", 99)), "done": _doubt < int(wc.get("require_doubt_below", 99))})
	if wc.has("require_stagnation_below"):
		out.append({"label": "stagnation < %d" % int(wc.get("require_stagnation_below", 99)), "done": _stagnation < int(wc.get("require_stagnation_below", 99))})
	var is_fool_schema: bool = _arcana_id == "fool"
	var majors: Array = ["magician", "chariot", "lovers", "hierophant", "emperor", "empress", "priestess"]
	if is_fool_schema or not (_arcana_id in majors):
		var ib: int = int(wc.get("require_inertia_below", 7 if is_fool_schema else 99))
		if ib < 99:
			out.append({"label": "%s < %d" % [_inertia_name().to_lower(), ib], "done": _inertia < ib})
	for k in wc:
		var nc: Array = _named_condition(String(k), wc[k])
		if nc.is_empty():
			continue
		var lbl: String = String(nc[0]).replace("_", " ")
		var ok: bool = (_flag_or_meta_true(nc[0]) == bool(nc[1])) if nc[1] is bool else _meta_value(nc[0]) >= int(nc[1])
		if nc[1] is bool and not bool(nc[1]):
			lbl = "not " + lbl
		out.append({"label": lbl, "done": ok})
	if is_fool_schema:
		var fs: Dictionary = _visitors_state.get("faith", {})
		if bool(wc.get("require_faith_adjacent", true)):
			out.append({"label": "Faith with you", "done": fs.get("arrived", false) and String(fs.get("pos", "")) == _player_pos})
		out.append({"label": _door_goal_label("at a door, then LEAP"), "done": _is_threshold(_player_pos)})
	elif _arcana_id in majors:
		if _inertia > 0:
			var im: int = int((_setup.get("loss_conditions", {}) as Dictionary).get("inertia_max", 12))
			out.append({"label": "%s < %d" % [_inertia_name().to_lower(), im], "done": _inertia < im})
		if bool(wc.get("require_threshold_space", true)):
			out.append({"label": _door_goal_label("at a door"), "done": _is_threshold(_player_pos)})
	else:
		var mt: int = int(_setup.get("max_turns", 14))
		if bool(wc.get("require_threshold_space", true)):
			out.append({"label": _door_goal_label("at a door, then STEP THROUGH"), "done": _is_threshold(_player_pos)})
		out.append({"label": "or hold out to turn %d" % mt, "done": _turn > mt})
	return out


func _bindle_display() -> String:
	if _bindle_assembled:
		return "★ ASSEMBLED ★"
	var parts: PackedStringArray = []
	if _inventory.has("stick"):  parts.append("stick")
	if _inventory.has("cloth"):  parts.append("cloth")
	var has_contents := false
	for it in _inventory:
		if String(it).begins_with("contents_"):
			has_contents = true
			parts.append("contents")
			break
	if parts.is_empty():
		return "—"
	return ", ".join(parts)


func _update_advance_label() -> void:
	match _phase:
		Phase.ACTION:   _advance_btn.text  = "End Action →"
		Phase.PLANNING: _advance_btn.text  = "End Planning →"
		Phase.SHADOW:   _advance_btn.text  = "End Shadow →"
		Phase.DRIFT:    _advance_btn.text  = "End Drift →"
		Phase.UPKEEP:   _advance_btn.text  = "Next Turn →"


# ── Logging ──────────────────────────────────────────────────────────

func _log_line(s: String) -> void:
	_log_buffer.append(s)
	if _log == null:
		print("[Gauntlet] " + s)
		return
	_log.append_text(s + "\n")
	# Defer the scroll-to-bottom one frame so RichTextLabel has
	# laid out the new line and its scroll bar's max_value is up
	# to date. scroll_following = true is meant to do this but
	# doesn't always fire on append_text — force it.
	call_deferred("_scroll_log_to_bottom")
	# Don't count the initial banner/setup lines as unread — only
	# count once the live UI is rendering.
	if _last_rendered_time != -1:
		_log_unread_count += 1
		_update_log_unread_badge()


func _scroll_log_to_bottom() -> void:
	if _log == null:
		return
	var vbar: VScrollBar = _log.get_v_scroll_bar()
	if vbar != null:
		vbar.value = vbar.max_value


func _update_log_unread_badge() -> void:
	var lbl: Label = _pane_title_labels.get("log") as Label
	if lbl == null:
		return
	if _log_unread_count > 0:
		lbl.text = "  LOG  · %d new" % _log_unread_count
		lbl.add_theme_color_override("font_color", Color(1.0, 0.82, 0.42))
	else:
		lbl.text = "  LOG"
		lbl.add_theme_color_override("font_color", C_ACCENT)


# ── Card playability + play ─────────────────────────────────────────

func _can_play_card(card: Dictionary) -> bool:
	var cost: int = int(card.get("time_cost", 1))
	if _time < cost:
		return false
	# Check requires[]
	for req: Dictionary in card.get("requires", []):
		if not _check_requirement(req):
			return false
	# Special: LEAP only when conditions met
	if card.get("id", "") == "leap":
		return _win_conditions_met()
	# BUNDLE only with stick + cloth + contents
	if card.get("id", "") == "bundle":
		return (_inventory.has("stick") and _inventory.has("cloth")
				and _has_contents() and not _bindle_assembled)
	return true


func _check_requirement(req: Dictionary) -> bool:
	match req.get("kind", ""):
		# ── Kinds the data used that fell through to `return true`, so
		# their cards were playable anywhere, any time (2026-12-20
		# play-test: 174 gates across 59 scenarios).
		"at_or_adjacent_to_pos":
			var aap: String = String(req.get("pos", ""))
			return _player_pos == aap or aap in ((_location.get("adjacency", {}) as Dictionary).get(_player_pos, []) as Array)
		"at_any_pos":
			return _player_pos in (req.get("any_of", req.get("positions", [])) as Array)
		"visitor_connected":
			return bool((_visitors_state.get(String(req.get("visitor", "")), {}) as Dictionary).get("connected", false))
		"visitor_at_pos":
			var vap: Dictionary = _visitors_state.get(String(req.get("visitor", "")), {})
			return vap.get("arrived", false) and String(vap.get("pos", "")) == String(req.get("pos", _player_pos))
		"flag_set":
			return _flag_or_meta_true(String(req.get("key", "")))
		"flag_not_set":
			return not _flag_or_meta_true(String(req.get("key", "")))
		"any_flag_set":
			for afk in (req.get("keys", []) as Array):
				if _flag_or_meta_true(String(afk)):
					return true
			return false
		"meta_at_least":
			return _meta_value(String(req.get("key", ""))) >= int(req.get("value", req.get("n", 1)))
		"has_item":
			return _inventory.has(String(req.get("item", "")))
		"inventory_count_at_least":
			return _inventory.count(String(req.get("item", ""))) >= int(req.get("n", req.get("value", 1)))
		"at_pos":
			return _player_pos == req.get("pos", "")
		"inventory_has":
			return _inventory.has(req.get("item", ""))
		"inventory_has_contents":
			return _has_contents()
		"item_at_pos":
			var pile_id := _pile_at_pos(_player_pos)
			return pile_id != "" and not _pile_state.get(pile_id, []).is_empty()
		"at_threshold":
			return _is_threshold(_player_pos)
		"win_conditions_met":
			return _win_conditions_met()
		"visitor_at_my_pos":
			# True if any arrived, unconnected visitor shares my space
			for vid in _visitors_state:
				var st: Dictionary = _visitors_state[vid]
				if st.get("arrived", false) and not st.get("connected", false) and st.get("pos", "") == _player_pos:
					return true
			return false
		"visitor_at_my_pos_progress_at_least":
			# True if any arrived, unconnected visitor at my space has
			# progress >= n. Used by LISTEN / DELIVER / SIT WITH
			# requirement chain.
			var n: int = int(req.get("n", 1))
			for vid in _visitors_state:
				var st: Dictionary = _visitors_state[vid]
				if (st.get("arrived", false) and not st.get("connected", false)
						and st.get("pos", "") == _player_pos
						and int(st.get("progress", 0)) >= n):
					return true
			return false
		"inventory_has_order_for_visitor_at_my_pos":
			# True if any visitor at my pos has their order_item in
			# my inventory.
			for vid in _visitors_state:
				var st: Dictionary = _visitors_state[vid]
				if not st.get("arrived", false): continue
				if st.get("connected", false): continue
				if st.get("pos", "") != _player_pos: continue
				var ord_id: String = String(_visitors_def.get(vid, {}).get("order_item", ""))
				if ord_id != "" and _inventory.has(ord_id):
					return true
			return false
		"has_inspiration_at_least":
			# Magician — BUILD-style gate. The card is only playable
			# when the player has banked at least N inspiration. The
			# card's effect list typically spends_inspiration N on
			# resolve, so the predicate prevents partial spends.
			return _inspiration >= int(req.get("n", 1))
		"has_insight_at_least":
			# Priestess — TRANSCRIBE-style gate. Mirror of the Magician
			# predicate; uses _insight instead of _inspiration.
			return _insight >= int(req.get("n", 1))
		"has_stagnation_below":
			return _stagnation < int(req.get("n", 12))
		"has_doubt_below":
			return _doubt < int(req.get("n", 7))
		"has_master_reel_below":
			return _master_reel < int(req.get("n", 6))
		"has_bloom_at_least":
			return _bloom >= int(req.get("n", 1))
		"has_harvest_at_least":
			return _harvest >= int(req.get("n", 1))
		"has_authority_at_least":
			return _authority >= int(req.get("n", 1))
		"has_ledger_at_least":
			return _ledger >= int(req.get("n", 1))
		"has_doctrine_at_least":
			return _doctrine >= int(req.get("n", 1))
		"has_signal_at_least":
			return _signal >= int(req.get("n", 1))
		"has_verb_at_least":
			return _verb >= int(req.get("n", 1))
		"has_sync_at_least":
			return _sync >= int(req.get("n", 1))
		"has_fuel_at_least":
			return _fuel >= int(req.get("n", 1))
		"has_miles_at_least":
			return _miles >= int(req.get("n", 1))
		"partner_at_my_pos":
			# Lovers — true if the lovers_partner visitor is at the
			# player's current space. Used by all the duet-style cards.
			if _lovers_partner_id == "":
				return false
			var ps: Dictionary = _visitors_state.get(_lovers_partner_id, {})
			return String(ps.get("pos", "")) == _player_pos
		"turn_at_least":
			# A card that opens on a turn (the clock reaching 8:00).
			return _turn >= int(req.get("turn", req.get("n", 1)))
		"any_of":
			# Any one of the listed requirements holds.
			for sub_r in (req.get("of", []) as Array):
				if sub_r is Dictionary and _check_requirement(sub_r):
					return true
			return false
		"visitor_in_bright_space":
			# MOTH-style. True if any arrived, unconnected visitor is
			# at one of the cathedral's "lit" stations. Bright = the
			# inner cluster (warm-lit pieces around the workbench) plus
			# the explicitly-illuminated outer-cluster stations.
			for vid in _visitors_state:
				var st: Dictionary = _visitors_state[vid]
				if not st.get("arrived", false): continue
				if st.get("connected", false): continue
				if _is_bright_space(String(st.get("pos", ""))):
					return true
			return false
	return true


func _meta_value(key: String) -> int:
	if key == "call_faith_count":
		return _call_faith_count
	var v: Variant = _meta.get(key, _flags.get(key, 0))
	if v is bool:
		return 1 if v else 0
	return int(v) if (v is int or v is float) else 0


# scenario_deadlines: named losses with a clock. Each entry is
#   {"key": "ward_5_unstripped_at_noon", "by_turn": 8,
#    "unless": "ward_5_stripped", "text": "..."}
# Once turn by_turn has ended and `unless` (a flag or counter) is
# still unset, `key` is set, which a loss_conditions entry of the same
# name turns into a loss. A warning shows the turn before.
func _tick_scenario_deadlines(final: bool = false) -> void:
	# final: the shift is over, so every clock that ends on this turn runs out.
	var now_turn: int = _turn + 1 if final else _turn
	for d in (_setup.get("scenario_deadlines", []) as Array):
		if not (d is Dictionary):
			continue
		var dd: Dictionary = d
		var key: String = String(dd.get("key", ""))
		var by_turn: int = int(dd.get("by_turn", 0))
		var unless: String = String(dd.get("unless", ""))
		# after_flag + turns: the clock starts when a flag is first set
		# (THE PHONE RINGS → answer it within a turn).
		var after_flag: String = String(dd.get("after_flag", ""))
		if after_flag != "":
			var started_key: String = "deadline_started:" + key
			if not _meta.has(started_key):
				if not _flag_or_meta_true(after_flag):
					continue
				_meta[started_key] = now_turn
			by_turn = int(_meta[started_key]) + int(dd.get("turns", 1)) - 1
		if key == "" or by_turn <= 0 or _flag_or_meta_true(key):
			continue
		if unless != "" and _flag_or_meta_true(unless):
			continue
		if now_turn > by_turn:
			_flags[key] = true
			var t: String = String(dd.get("text", ""))
			if t != "":
				# A key that isn't a loss condition is a timed story beat.
				if String(dd.get("style", "")) == "beat" or not (_setup.get("loss_conditions", {}) as Dictionary).has(key):
					_log_line("[color=#c8a268][i]· %s[/i][/color]" % t)
				else:
					_log_line("[color=#ff5040][b]· %s[/b][/color]" % t)
		elif now_turn == by_turn and not final:
			var w: String = String(dd.get("warning", ""))
			if w == "" and unless != "":
				w = "Last turn for: %s" % unless.replace("_", " ")
			if w != "":
				_show_toast(w, "#ffb060")
				_log_line("[color=#ffb060]· %s[/color]" % w)


func _flag_or_meta_true(key: String) -> bool:
	if key == "":
		return false
	var v: Variant = _flags.get(key, _meta.get(key, false))
	if v is bool:
		return v
	if v is int or v is float:
		return float(v) != 0.0
	return v != null and String(v) != ""


const _STEP_VERBS := ["GREET", "LISTEN", "DELIVER", "SIT WITH"]


# Say what a GREET / LISTEN / DELIVER / SIT WITH just did. A play that
# didn't move anyone forward used to log the visitor's flavor line and
# nothing else, so it read as progress: the 2026-12-20 play-test bot
# greeted the Booth-Six Stranger six times running (she connects
# through the cloth and the card wall, never through talk).
var _connect_cards_cache: Dictionary = {}   # vid → PackedStringArray of card titles


# Which cards in this run can connect a visitor: any card whose effects
# (at any depth) mark_connection them, plus a card_at_pos connect_via.
# Read from the cards themselves, so the visitors list never points at
# a card the scenario doesn't have.
func _connect_cards_for(vid: String) -> PackedStringArray:
	if _connect_cards_cache.has(vid):
		return _connect_cards_cache[vid]
	var out: PackedStringArray = []
	var cv: Variant = (_visitors_def.get(vid, {}) as Dictionary).get("connect_via", null)
	if cv is Dictionary and String((cv as Dictionary).get("kind", "")).begins_with("card_"):
		var ccid: String = String((cv as Dictionary).get("card", ""))
		if _action_cards.has(ccid):
			out.append(String(_action_cards[ccid].get("title", ccid)))
	for cid: String in _action_cards:
		var c: Dictionary = _action_cards[cid]
		var t: String = String(c.get("title", cid))
		if not (t in out) and _effects_connect(c.get("effects", []), vid):
			out.append(t)
		if out.size() >= 2:
			break
	_connect_cards_cache[vid] = out
	return out


func _effects_connect(effects: Variant, vid: String) -> bool:
	if not (effects is Array):
		return false
	for e in effects:
		if not (e is Dictionary):
			continue
		var ed: Dictionary = e
		if String(ed.get("kind", "")) == "mark_connection" and String(ed.get("visitor", "")) == vid:
			return true
		for sub in ["then", "else", "effects"]:
			if _effects_connect(ed.get(sub, null), vid):
				return true
		for opt in (ed.get("options", []) as Array):
			if opt is Dictionary and _effects_connect((opt as Dictionary).get("effects", null), vid):
				return true
	return false


func _visitor_step_feedback(vid: String, step_idx: int, cur_prog: int, advanced: bool) -> void:
	var vdef: Dictionary = _visitors_def.get(vid, {})
	var nm: String = String(vdef.get("name", vid))
	var cv: Variant = vdef.get("connect_via", null)
	# Checked first: the beats still count up for these visitors, but
	# no amount of talk connects them, and the toast must not say so.
	if cv is Dictionary and String((cv as Dictionary).get("kind", "")) not in ["", "steps", "sit_with"]:
		if not bool(_flags.get("told_other_way:" + vid, false)):
			_flags["told_other_way:" + vid] = true
			var how: String = String(vdef.get("tutorial_note", "")).strip_edges()
			_log_line("[color=#ffd07a][i]%s doesn't connect through talk. %s[/i][/color]" % [nm, how])
		_show_toast("%s connects another way · see VISITORS" % nm, "#ffd07a")
		return
	if advanced:
		var nxt: String = _step_card_title(step_idx) if step_idx < _STEP_VERBS.size() else ""
		_show_toast("%s · %d/4%s" % [nm, step_idx, (" · next: [b]%s[/b]" % nxt) if nxt != "" else ""], "#7cffb0")
		return
	if cur_prog >= step_idx:
		var nx: String = _step_card_title(cur_prog) if cur_prog < _STEP_VERBS.size() else _step_card_title(3)
		_log_line("[color=#ffd07a][i]already done with %s · next is %s[/i][/color]" % [nm, nx])
		_show_toast("Already done · next with %s: [b]%s[/b]" % [nm, nx], "#ffd07a")
	else:
		var need: String = _step_card_title(cur_prog) if cur_prog < _STEP_VERBS.size() else ""
		_log_line("[color=#ffd07a][i]%s isn't ready for that yet · %s first[/i][/color]" % [nm, need])
		_show_toast("Not yet · %s first with %s" % [need, nm], "#ffd07a")


# The card that takes step i (0 = greet … 3 = sit with) in THIS run,
# by title: "GREET" at the diner, "SEAT AT THE TABLE" on the riverboat.
# The toasts said "next: DELIVER" in arcana that have no DELIVER card
# (round 6 screen review). Falls back to the generic verb.
var _step_card_cache: Dictionary = {}

func _step_card_title(i: int) -> String:
	if i < 0 or i >= _STEP_VERBS.size():
		return ""
	if _step_card_cache.has(i):
		return _step_card_cache[i]
	var want: String = _step_name_of(i + 1)
	var out: String = String(_STEP_VERBS[i])
	if not _action_cards.has(want):
		var best: String = ""
		for cid: String in _action_cards:
			var c: Dictionary = _action_cards[cid]
			# The last beat may be a card that connects whoever is on
			# your space (Empress's STAND A BEAT) rather than a sit_with step.
			# The lambda's answer is named first (lambda_capture_check reads a
			# write on the line after a multi-line lambda as inside it).
			var steps_it: bool = _effects_find(c.get("effects", []), func(e: Dictionary) -> bool:
					var k: String = String(e.get("kind", ""))
					return (k == "advance_visitor_step" and String(e.get("step", "")) == want and not e.has("target")) \
						or (want == "sit_with" and k == "connect_visitor_at_my_pos"))
			if steps_it:
				var t: String = String(c.get("title", cid)).to_upper()
				# Prefer a card that's in the starting hand.
				if cid in _hand_cards or best == "":
					best = t
				if cid in _hand_cards:
					break
		if best != "":
			out = best
	_step_card_cache[i] = out
	return out


# Visitors whose four beats lead to a connection (no other path).
func _steps_connect(vid: String) -> bool:
	var vd: Dictionary = _visitors_def.get(vid, {})
	if vid == "faith" or bool(vd.get("helper", false)):
		return false
	var cv: Variant = vd.get("connect_via", null)
	return not (cv is Dictionary) or String((cv as Dictionary).get("kind", "")) in ["", "steps", "sit_with"]


# The step a card names, for this visitor: the internal step names, or
# the visitor's own verb_labels (Priestess's "remember" is her LISTEN).
func _step_index_for(vid: String, step: String) -> int:
	var idx: int = _step_index(step)
	if idx > 0:
		return idx
	var vl: Dictionary = (_visitors_def.get(vid, {}) as Dictionary).get("verb_labels", {}) as Dictionary
	for k in vl:
		if String(vl[k]).replace(" ", "_") == step.replace(" ", "_"):
			return _step_index(String(k))
	return 0


func _step_name_of(idx: int) -> String:
	return ["", "greet", "listen", "deliver", "sit_with"][clampi(idx, 0, 4)]


# Visitors that connect by the GREET → SIT WITH chain (no other path).
func _connects_through_steps(vid: String) -> bool:
	var cv: Variant = (_visitors_def.get(vid, {}) as Dictionary).get("connect_via", null)
	return not (cv is Dictionary) or (cv as Dictionary).is_empty() \
		or String((cv as Dictionary).get("kind", "")) in ["", "steps", "sit_with"]


# The unconnected visitor on the player's space a step card lands on:
# one whose next step is this card's (DELIVER prefers the one whose
# order you're carrying), else the furthest along.
func _step_target_at_my_pos(step_name: String) -> String:
	var match_vid: String = ""
	var match_rank: int = -1
	var far_vid: String = ""
	var far_prog: int = -1
	for vid_s in _visitors_state:
		var vst_s: Dictionary = _visitors_state[vid_s]
		if not vst_s.get("arrived", false): continue
		if vst_s.get("connected", false): continue
		if vst_s.get("consumed", false): continue
		if vst_s.get("pos", "") != _player_pos: continue
		var p: int = int(vst_s.get("progress", 0))
		if p > far_prog:
			far_prog = p
			far_vid = String(vid_s)
		var si: int = _step_index_for(String(vid_s), step_name)
		if si > 0 and si == p + 1:
			var rank: int = 1
			if _connects_through_steps(String(vid_s)):
				rank += 1
			if si == 3:
				var ord: String = String(_visitors_def.get(vid_s, {}).get("order_item", ""))
				if ord != "" and _inventory.has(ord):
					rank += 2
			if rank > match_rank:
				match_rank = rank
				match_vid = String(vid_s)
	return match_vid if match_vid != "" else far_vid


func _step_index(step: String) -> int:
	# Progress encoding: greet=1, listen=2, deliver=3, sit_with=4
	match step:
		"greet":    return 1
		"listen":   return 2
		"deliver":  return 3
		"sit_with": return 4
	return 0


# Per-visitor (or per-mood fallback) flavor when a step lands.
# Visitor JSON's steps[step] takes priority; if missing, fall back
# to default_step_lines_by_mood[mood][step] from the visitors_def
# top-level.
func _log_visitor_step_line(vid: String, step: String) -> void:
	var v: Dictionary = _visitors_def.get(vid, {})
	var name_s: String = String(v.get("name", vid))
	# Pomegranate Hour subjects override the step verb in the UI.
	var verb_labels: Dictionary = v.get("verb_labels", {}) as Dictionary
	var display_step: String = String(verb_labels.get(step, step))
	var line: String = ""
	# Per-visitor line takes priority. Try internal step key first,
	# then the display verb (some JSONs key steps as see/voice/cut/lock).
	var steps_dict: Dictionary = v.get("steps", {})
	if steps_dict.has(step):
		line = String(steps_dict.get(step, ""))
	elif display_step != step and steps_dict.has(display_step):
		line = String(steps_dict.get(display_step, ""))
	if line == "":
		# Fall back to mood-default. _visitors_def is the
		# per-visitor dict; mood defaults are stored as a separate
		# top-level field on the JSON which the engine reads as
		# _step_defaults_by_mood.
		var mood: String = String(v.get("mood", "preoccupied"))
		var defaults: Dictionary = _step_defaults_by_mood.get(mood, {})
		line = String(defaults.get(step, ""))
	# Log a verbed-line header + the flavor underneath
	var verb_label: String = display_step.replace("_", " ").to_upper()
	_log_line("[color=#7cffb0]→ %s[/color] [b]%s[/b]" % [verb_label, name_s])
	if line != "":
		_log_line("[color=#7c8398][i]   %s[/i][/color]" % line)


func _has_contents() -> bool:
	for it in _inventory:
		if String(it).begins_with("contents_"):
			return true
	return false


func _has_all_bindle_components() -> bool:
	return _inventory.has("stick") and _inventory.has("cloth") and _has_contents()


func _pile_at_pos(pos: String) -> String:
	for s: Dictionary in _location.get("spaces", []):
		if s.get("id", "") == pos:
			return s.get("search_pile", "")
	return ""


func _is_threshold(pos: String) -> bool:
	# close_threshold (a Gravity card shutting the river window for N
	# turns) holds a threshold shut until its turn comes round.
	if int(_meta.get("closed:" + pos, 0)) > _turn:
		return false
	for s: Dictionary in _location.get("spaces", []):
		if s.get("id", "") == pos and s.get("kind", "") == "threshold":
			return true
	# A setup's thresholds[] names its exits (with their ending tokens),
	# and some are rooms the location calls "named" (a mausoleum).
	for t_v in _setup.get("thresholds", []):
		if t_v is Dictionary and String((t_v as Dictionary).get("id", "")) == pos:
			return not _threshold_token_locked(pos)
	return false


# Pomegranate Hour: the index of an episode state on the six-step
# ladder. Returns -1 for unknown states.
func _episode_state_index(state_id: String) -> int:
	return _episode_state_ladder.find(state_id)


# Pomegranate Hour: advance the named episode-space one state up the
# ladder. Increments the run's episodes_advanced counter for the win
# condition. Returns the new state id (or "" if the space wasn't an
# episode-space, or was already at LOCKED).
func advance_episode(space_id: String) -> String:
	var cur: String = String(_episode_states.get(space_id, ""))
	if cur == "":
		return ""
	var idx: int = _episode_state_index(cur)
	if idx < 0 or idx >= _episode_state_ladder.size() - 1:
		return ""
	var nxt: String = String(_episode_state_ladder[idx + 1])
	_episode_states[space_id] = nxt
	_episodes_advanced_this_run += 1
	return nxt


# Magician / cathedral — the "bright" zone. Inner cluster (warm-lit
# finished pieces around the workbench) plus the explicitly-illuminated
# outer-cluster stations (TOWER neon, STAR lights, SUN, JUDGEMENT
# platform). MOTH demon's mechanics route on this set.
const _CATHEDRAL_BRIGHT_SPACES := [
	"magician",      # workbench lamp
	"fool",
	"priestess",
	"empress",
	"emperor",
	"hierophant",    # inner cluster, warm-lit
	"tower",         # neon
	"star",          # cluster of cold-blue LEDs
	"sun",           # lit pool
	"judgement",     # platform
]
func _is_bright_space(pos: String) -> bool:
	if _arcana_id != "magician":
		return false
	return pos in _CATHEDRAL_BRIGHT_SPACES


# Threshold-locked flag check: lock_threshold_open writes
# `threshold_locked:<id>` = <expiry-turn>. A threshold is "locked open"
# while the current turn <= expiry. Used by both the win-path
# threshold check and the threshold-claim path.
func _is_threshold_locked_open(pos: String) -> bool:
	var key := "threshold_locked:" + pos
	if not _flags.has(key):
		return false
	return _turn <= int(_flags[key])


func _win_conditions_met() -> bool:
	var wc: Dictionary = _setup.get("win_conditions", {})
	# ── Magician schema ─────────────────────────────────────────
	# Detect Magician runs by arcana id; the predicate set is
	# different from the Fool's (no bindle, no Faith-adjacent).
	if _arcana_id == "magician":
		var need_pieces: int = int(wc.get("require_pieces_completed_min", 0))
		if _pieces_completed < need_pieces:
			return false
		var need_connect: int = int(wc.get("require_visitors_connected_min", 0))
		if _connections_made.size() < need_connect:
			return false
		var need_hard: int = int(wc.get("require_hard_mood_connections_min", 0))
		if need_hard > 0:
			var hard_count: int = 0
			for cvid in _connections_made:
				var cv_def: Dictionary = _visitors_def.get(String(cvid), {})
				var mood: String = String(cv_def.get("mood", ""))
				if mood == "gruff" or mood == "preoccupied" or mood == "left_alone":
					hard_count += 1
			if hard_count < need_hard:
				return false
		if _doubt >= int(wc.get("require_doubt_below", 99)):
			return false
		if _stagnation >= int(wc.get("require_stagnation_below", 99)):
			return false
		if bool(wc.get("require_steamboat_unfinished", false)):
			if _steamboat_progress >= _steamboat_threshold:
				return false
		if bool(wc.get("require_cake_lit", false)):
			if not _flags.get("cake_lit", false):
				return false
		if bool(wc.get("require_threshold_space", true)) and not _is_threshold(_player_pos):
			return false
		return true
	# ── Chariot schema ──────────────────────────────────────────
	if _arcana_id == "chariot":
		var ch_need_connect: int = int(wc.get("require_visitors_connected_min", 3))
		if _connections_made.size() < ch_need_connect:
			return false
		var ch_need_hard: int = int(wc.get("require_hard_mood_connections_min", 0))
		if ch_need_hard > 0:
			var ch_hard_count: int = 0
			for chcvid in _connections_made:
				var chcv_def: Dictionary = _visitors_def.get(String(chcvid), {})
				var chmood: String = String(chcv_def.get("mood", ""))
				if chmood == "intense" or chmood == "lonely" or chmood == "preoccupied":
					ch_hard_count += 1
			if ch_hard_count < ch_need_hard:
				return false
		if _doubt >= int(wc.get("require_doubt_below", 99)):
			return false
		if _stagnation >= int(wc.get("require_stagnation_below", 99)):
			return false
		if _miles < int(wc.get("require_miles_at_least", 0)):
			return false
		if bool(wc.get("require_threshold_space", true)) and not _is_threshold(_player_pos):
			return false
		return true
	# ── Lovers schema ───────────────────────────────────────────
	if _arcana_id == "lovers":
		var lv_need_connect: int = int(wc.get("require_visitors_connected_min", 3))
		if _connections_made.size() < lv_need_connect:
			return false
		var lv_need_hard: int = int(wc.get("require_hard_mood_connections_min", 0))
		if lv_need_hard > 0:
			var lv_hard_count: int = 0
			for lvcvid in _connections_made:
				var lvcv_def: Dictionary = _visitors_def.get(String(lvcvid), {})
				var lvmood: String = String(lvcv_def.get("mood", ""))
				if lvmood == "intense" or lvmood == "lonely" or lvmood == "preoccupied":
					lv_hard_count += 1
			if lv_hard_count < lv_need_hard:
				return false
		if _doubt >= int(wc.get("require_doubt_below", 99)):
			return false
		if _stagnation >= int(wc.get("require_stagnation_below", 99)):
			return false
		if _sync < int(wc.get("require_sync_at_least", 0)):
			return false
		# Lovers' signature: the partner must be at the player's space
		# at the moment of LEAP. If they are, set the lovers_synced_leap
		# flag for the achievement evaluator.
		if bool(wc.get("require_partner_at_my_pos_at_leap", false)):
			if _lovers_partner_id == "":
				return false
			var lp_pst: Dictionary = _visitors_state.get(_lovers_partner_id, {})
			if String(lp_pst.get("pos", "")) != _player_pos:
				return false
			_flags["lovers_synced_leap"] = true
		if bool(wc.get("require_threshold_space", true)) and not _is_threshold(_player_pos):
			return false
		return true
	# ── Hierophant schema ───────────────────────────────────────
	if _arcana_id == "hierophant":
		var h_need_connect: int = int(wc.get("require_visitors_connected_min", 3))
		if _connections_made.size() < h_need_connect:
			return false
		var h_need_hard: int = int(wc.get("require_hard_mood_connections_min", 0))
		if h_need_hard > 0:
			var h_hard_count: int = 0
			for hcvid in _connections_made:
				var hcv_def: Dictionary = _visitors_def.get(String(hcvid), {})
				var hmood: String = String(hcv_def.get("mood", ""))
				if hmood == "intense" or hmood == "lonely" or hmood == "preoccupied":
					h_hard_count += 1
			if h_hard_count < h_need_hard:
				return false
		if _doubt >= int(wc.get("require_doubt_below", 99)):
			return false
		if _stagnation >= int(wc.get("require_stagnation_below", 99)):
			return false
		if _signal < int(wc.get("require_signal_at_least", 0)):
			return false
		if bool(wc.get("require_threshold_space", true)) and not _is_threshold(_player_pos):
			return false
		return true
	# ── Emperor schema ──────────────────────────────────────────
	if _arcana_id == "emperor":
		var em_need_connect: int = int(wc.get("require_visitors_connected_min", 3))
		if _connections_made.size() < em_need_connect:
			return false
		var em_need_hard: int = int(wc.get("require_hard_mood_connections_min", 0))
		if em_need_hard > 0:
			var em_hard_count: int = 0
			for emcvid in _connections_made:
				var emcv_def: Dictionary = _visitors_def.get(String(emcvid), {})
				var emmood: String = String(emcv_def.get("mood", ""))
				if emmood == "intense" or emmood == "lonely" or emmood == "preoccupied":
					em_hard_count += 1
			if em_hard_count < em_need_hard:
				return false
		if _doubt >= int(wc.get("require_doubt_below", 99)):
			return false
		if _stagnation >= int(wc.get("require_stagnation_below", 99)):
			return false
		if _ledger < int(wc.get("require_ledger_at_least", 0)):
			return false
		if bool(wc.get("require_threshold_space", true)) and not _is_threshold(_player_pos):
			return false
		return true
	# ── Empress schema ──────────────────────────────────────────
	if _arcana_id == "empress":
		var e_need_connect: int = int(wc.get("require_visitors_connected_min", 3))
		if _connections_made.size() < e_need_connect:
			return false
		var e_need_hard: int = int(wc.get("require_hard_mood_connections_min", 0))
		if e_need_hard > 0:
			var e_hard_count: int = 0
			for ecvid in _connections_made:
				var ecv_def: Dictionary = _visitors_def.get(String(ecvid), {})
				var emood: String = String(ecv_def.get("mood", ""))
				if emood == "preoccupied" or emood == "lonely" or emood == "left_alone":
					e_hard_count += 1
			if e_hard_count < e_need_hard:
				return false
		if _doubt >= int(wc.get("require_doubt_below", 99)):
			return false
		if _stagnation >= int(wc.get("require_stagnation_below", 99)):
			return false
		if _bloom < int(wc.get("require_bloom_at_least", 0)):
			return false
		if bool(wc.get("require_threshold_space", true)) and not _is_threshold(_player_pos):
			return false
		return true
	# ── Priestess schema ────────────────────────────────────────
	if _arcana_id == "priestess":
		var p_need_connect: int = int(wc.get("require_visitors_connected_min", 3))
		if _connections_made.size() < p_need_connect:
			return false
		var p_need_hard: int = int(wc.get("require_hard_mood_connections_min", 0))
		if p_need_hard > 0:
			var p_hard_count: int = 0
			for pcvid in _connections_made:
				var pcv_def: Dictionary = _visitors_def.get(String(pcvid), {})
				var pmood: String = String(pcv_def.get("mood", ""))
				if pmood == "intense" or pmood == "lonely" or pmood == "preoccupied":
					p_hard_count += 1
			if p_hard_count < p_need_hard:
				return false
		if _doubt >= int(wc.get("require_doubt_below", 99)):
			return false
		if _stagnation >= int(wc.get("require_stagnation_below", 99)):
			return false
		if _master_reel >= int(wc.get("require_master_reel_below", _master_reel_threshold + 1)):
			return false
		# Pomegranate Hour: episodes advanced this run.
		var need_advances: int = int(wc.get("require_episodes_advanced_min", 0))
		if need_advances > 0 and _episodes_advanced_this_run < need_advances:
			return false
		# Pomegranate Hour: a specific episode must have advanced past
		# its starting state. "require_episode_locked" is a slight
		# misnomer — it means "this episode-space must have been
		# advanced at least once tonight," which is the win for The
		# Conversation (Ep. 17 moves from TITLE_CARD_ONLY to
		# FOOTAGE_ONLY).
		var locked_space: String = String(wc.get("require_episode_locked", ""))
		if locked_space != "":
			var cur_state: String = String(_episode_states.get(locked_space, ""))
			var start_state: String = ""
			for sdef_chk in (_location.get("spaces", []) as Array):
				if String((sdef_chk as Dictionary).get("id", "")) == locked_space:
					start_state = String((sdef_chk as Dictionary).get("episode_state", ""))
					break
			# overlay scenario starting override if present
			var ep_ov: Dictionary = (_setup.get("starting_state", {}) as Dictionary).get("starting_episode_states", {}) as Dictionary
			if ep_ov.has(locked_space):
				start_state = String(ep_ov[locked_space])
			if _episode_state_index(cur_state) <= _episode_state_index(start_state):
				return false
		# Pomegranate Hour: cast/crew sit_with completions.
		var need_cc_sit: int = int(wc.get("require_cast_crew_sit_with_min", 0))
		if need_cc_sit > 0 and _cast_crew_sit_with_count < need_cc_sit:
			return false
		if bool(wc.get("require_threshold_space", true)) and not _is_threshold(_player_pos):
			return false
		return true
	# ── Wave-2 schema (every arcana without a branch above) ─────
	# Connections + Inertia + the scenario's named conditions, at one
	# of its doors. STEP THROUGH (added in _load_data) plays it.
	if _arcana_id != "fool":
		if _connections_made.size() < int(wc.get("require_visitors_connected_min", 0)):
			return false
		if _inertia >= int(wc.get("require_inertia_below", 99)):
			return false
		if not _named_win_conditions_met():
			return false
		if bool(wc.get("require_threshold_space", true)) and not _is_threshold(_player_pos):
			return false
		return true
	# ── Fool schema (default) ───────────────────────────────────
	# THE RUSH / FULL HOUSE / THE SPLIT SHIFT set the bundle and Faith
	# to false and count orders instead; this check used to demand the
	# bundle and Faith in every Fool scenario.
	if bool(wc.get("require_bindle_assembled", true)) and not _bindle_assembled:
		return false
	if _connections_made.size() < int(wc.get("require_visitors_connected_min", 3)):
		return false
	if int(_flags.get("orders_delivered", 0)) < int(wc.get("require_orders_delivered_min", 0)):
		return false
	if _inertia >= int(wc.get("require_inertia_below", 7)):
		return false
	if not _named_win_conditions_met():
		return false
	# Faith adjacent
	var faith_state: Dictionary = _visitors_state.get("faith", {})
	if bool(wc.get("require_faith_adjacent", true)) \
			and not (faith_state.get("arrived", false) and faith_state.get("pos", "") == _player_pos):
		return false
	# Threshold space
	if not _is_threshold(_player_pos):
		return false
	return true


func _on_play_card(cid: String) -> void:
	if _game_over or _phase != Phase.ACTION:
		return
	var card: Dictionary = _action_cards.get(cid, {})
	if not _can_play_card(card):
		var why: String = _why_blocked_play(card)
		if why == "":
			why = "(can't play it right now)"
		_log_line("[i]can't play %s now %s[/i]" % [card.get("title", cid), why])
		_show_toast("Can't play [b]%s[/b]  %s" % [String(card.get("title", cid)), why], "#ff8060")
		return
	# Achievement bookkeeping — count cards played per run.
	_cards_played_this_run[cid] = int(_cards_played_this_run.get(cid, 0)) + 1
	var base_cost: int = int(card.get("time_cost", 1))
	var cost: int = base_cost
	# Gravity-imposed cost bump (e.g. THE FLUORESCENT TICK)
	if _this_turn_cost_bump_amt > 0 and base_cost >= _this_turn_cost_bump_min:
		cost += _this_turn_cost_bump_amt
		_log_line("[color=#ff8060][i]the tick: +%d to %s[/i][/color]" % [_this_turn_cost_bump_amt, card.get("title", cid)])
	# Inertia 11+: every Action card costs +1 Time (the counter
	# knows your name — even small gestures get sticky)
	if _inertia >= 11:
		cost += 1
		_log_line("[color=#ff8060][i]the counter knows: +1 Time on %s[/i][/color]" % card.get("title", cid))
	# A Gravity card's this_turn_card_cost_plus on this one card.
	cost += int(_meta.get("cost_plus:" + cid, 0))
	if _time < cost:
		_log_line("[i]not enough Time to play %s (need %d, have %d)[/i]" % [card.get("title", cid), cost, _time])
		_show_toast("Not enough Time for [b]%s[/b] (need %d, have %d)" % [String(card.get("title", cid)), cost, _time], "#ff8060")
		return
	_time -= cost
	_played_this_turn.append(cid)
	# Track for IMPROVISE replay — but don't overwrite when IMPROVISE
	# itself is the card being played (it should reference the
	# previous play, not itself).
	if cid != "improvise":
		_last_played_cid = cid
	_audio_sfx("card_play")
	# Log the play with the card's flavor underneath — gives every
	# action its quiet sentence in the log instead of bare verbs.
	_log_line("[color=#c8a268]→ played[/color] [b]%s[/b]  [color=#7c8398](-%d Time)[/color]" %
		[card.get("title", cid), cost])
	var card_flavor: String = String(card.get("flavor", ""))
	if card_flavor != "":
		_log_line("[color=#7c8398][i]   %s[/i][/color]" % card_flavor)
	# Resolve effects
	_sat_and_connected = false
	_last_step_vid = ""
	_resolve_effects(card.get("effects", []))
	# Threat-clearing: any card whose id is named in an active threat's
	# `cleared_by.card` clears that threat when played at the threat's
	# space. CLEAN at the bathroom mops the bathroom; CLEAN at the
	# river window wipes the miasma off the glass.
	_clear_threats_at(_player_pos, cid)
	# Framework cards: either a dice-roll outcome (double_success
	# present) or a passive (passive_effect present, e.g. SPEND IT).
	if card.has("double_success"):
		_resolve_framework_card(card)
	elif card.has("passive_effect"):
		_apply_framework_card_mechanic(card.get("id", ""), "passive")
	_check_card_connects(cid)
	# Remove from hand (except for starter Zero Cost — they refresh next planning)
	_hand_cards.erase(cid)
	if cid in BASIC_RESTING:
		_basic_played_on[cid] = _turn
	if _is_starter(cid):
		# Zero Cost starters refresh: rebuy automatically next planning
		# (For now just re-add)
		pass
	_render()
	_check_game_end()


# end_action_phase (SIT WITH that connects, THE LONG NIGHT): runs the
# same ACTION → PLANNING step as the End Action button.
func _finish_end_action_phase() -> void:
	if not _end_action_pending:
		return
	_end_action_pending = false
	if _game_over or _phase != Phase.ACTION:
		return
	_on_advance()


# The loss line when Stagnation or Doubt tops out, in this scenario's
# own words: the label its <stat>_thresholds give the top level
# ("the audience stopped waiting."), else a neutral line. Before this
# every major arcana printed Magician's "The maker forgets the make."
func _pressure_max_line(thresholds_key: String, at_max: int, fallback: String) -> String:
	var best_lvl: int = -1
	var label: String = ""
	for t in (_setup.get(thresholds_key, []) as Array):
		if not (t is Dictionary):
			continue
		var lvl: int = int((t as Dictionary).get("level", 0))
		var lb: String = String((t as Dictionary).get("label", "")).strip_edges()
		if lb != "" and lvl <= at_max and lvl > best_lvl:
			best_lvl = lvl
			label = lb
	if label == "":
		return fallback
	label = label[0].to_upper() + label.substr(1)
	if not (label.ends_with(".") or label.ends_with("!") or label.ends_with("?")):
		label += "."
	return label


func _is_starter(cid: String) -> bool:
	return _action_cards.get(cid, {}).get("starter", false)


func _resolve_effects(effects: Array) -> void:
	for e in effects:
		_resolve_effect(e)


func _resolve_effect(e: Dictionary) -> void:
	var kind: String = e.get("kind", "")
	# Wave-2 setups name Inertia after their own pressure
	# (starting_state.tension_stat: "indecision", "vigil", "strain").
	# lose_<that> / gain_<that> are Inertia under that name.
	var tstat: String = String((_setup.get("starting_state", {}) as Dictionary).get("tension_stat", ""))
	if kind == "lose_indecision" and tstat != "indecision":
		kind = "lose_inertia"   # Lovers' votive: indecision is the Lovers' inertia
	if tstat != "" and tstat != "inertia":
		if kind == "lose_" + tstat:
			kind = "lose_inertia"
		elif kind == "gain_" + tstat:
			kind = "gain_inertia"
	match kind:
		"gain_time":
			# In-turn modifier only — Time refreshes next turn and
			# leftover never carries, so gain_time doesn't push the
			# next-turn baseline upward.
			_time += int(e.get("amount", 0))
		"lose_time":
			_time = max(0, _time - int(e.get("amount", 0)))
		"gain_inertia":
			# GUARD flag (set by a successful Guard card) absorbs the
			# next Gravity-card Inertia tick.
			if _flags.get("guard_ignore_next_gravity_inertia", false):
				_flags["guard_ignore_next_gravity_inertia"] = false
				_log_line("[color=#7cffb0]GUARD absorbed +%d %s.[/color]" % [e.get("amount", 0), _inertia_name()])
			else:
				_inertia = min(_inertia_cap(), _inertia + int(e.get("amount", 0)))
				_log_line("[color=#ff8060]+%d %s[/color] → %d" % [e.get("amount", 0), _inertia_name(), _inertia])
		"lose_inertia":
			_inertia = max(0, _inertia - int(e.get("amount", 0)))
			_log_line("[color=#7cffb0]-%d %s[/color] → %d" % [e.get("amount", 0), _inertia_name(), _inertia])
		"recover_sanity":
			var rec_amt: int = int(e.get("amount", 0))
			_sanity = min(_sanity_max, _sanity + rec_amt)
			if rec_amt > 0:
				_log_line("[color=#7cffb0]+%d Sanity[/color] → %d" % [rec_amt, _sanity])
		"lose_sanity":
			# Mental-threat mechanic. The room thins you out — voices
			# you almost remember, lights that tick when you breathe,
			# clocks that won't move. At 0, the loop closes.
			var amt: int = int(e.get("amount", 1))
			_sanity = max(0, _sanity - amt)
			_log_line("[color=#ff8060]-%d Sanity[/color] → %d" % [amt, _sanity])
			if _sanity == 0:
				_log_line("[color=#ff5040][b]The fluorescent goes solid. The counter is colder than the cloth. You don't quite remember what you came in here for.[/b][/color]")
				_trigger_loss("sanity_zero")
		"spawn_threat":
			_spawn_threat(String(e.get("threat_id", "")), String(e.get("pos", "")))
		"clear_threats_here":
			_clear_threats_at(_player_pos, String(e.get("card", "")))
		"clear_all_threats":
			if _threats_active.is_empty():
				_log_line("[i]nothing to clear — the room is, for now, settled.[/i]")
			else:
				var n: int = _threats_active.size()
				for inst: Dictionary in _threats_active:
					var tdef: Dictionary = _threats_def.get(inst.get("def_id", ""), {})
					_log_line("[color=#7cffb0]✓ cleared:[/color] [b]%s[/b]" % String(tdef.get("title", "threat")))
				_threats_active = []
				_show_toast("Cleared %d threats" % n, "#7cffb0")
		"force_connect_visitor_at_my_pos":
			var any_connected: bool = false
			for vid_fp in _visitors_state:
				var vst_fp: Dictionary = _visitors_state[vid_fp]
				if not vst_fp.get("arrived", false): continue
				if vst_fp.get("connected", false): continue
				if vst_fp.get("pos", "") != _player_pos: continue
				_connect_visitor(vid_fp)
				any_connected = true
				break
			if not any_connected:
				_log_line("[i]nobody here to connect with.[/i]")
		"disperse_visitors_here":
			# Push every non-helper, non-Faith visitor at the player's
			# pos to a random adjacent space. Useful at lunch/evening
			# rush when the counter clogs and you need to clear a path
			# (e.g. via the COMING THROUGH card).
			var adj_d: Array = _location.get("adjacency", {}).get(_player_pos, [])
			if adj_d.is_empty():
				_log_line("[i]nowhere for them to drift to from here.[/i]")
			else:
				var any_moved: bool = false
				for vid_d in _visitors_state:
					var vst_d: Dictionary = _visitors_state[vid_d]
					if not vst_d.get("arrived", false): continue
					if vst_d.get("pos", "") != _player_pos: continue
					if vid_d == "faith": continue
					var vdef_d: Dictionary = _visitors_def.get(vid_d, {})
					if vdef_d.get("helper", false): continue
					if vst_d.get("connected", false): continue
					var dest: String = String(adj_d[randi() % adj_d.size()])
					vst_d["pos"] = dest
					any_moved = true
					_log_line("[color=#c8a268][i]» %s steps aside toward %s[/i][/color]" %
						[vdef_d.get("name", vid_d), dest.replace("_", " ").to_upper()])
				if not any_moved:
					_log_line("[i]nobody here to disperse.[/i]")
		"log":
			_log_line("[i]%s[/i]" % e.get("text", ""))
		"if_at":
			if _player_pos == e.get("pos", ""):
				_resolve_effects(e.get("then", []))
			else:
				_resolve_effects(e.get("else", []))
		"else":
			pass    # handled by sibling if_at
		"move_visitor":
			var vid: String = e.get("visitor", "")
			var to: String = e.get("to", "")
			if to == "player_pos":
				to = _player_pos
			_visitors_state[vid]["pos"] = to
			_log_line("[i]%s moves to %s[/i]" % [_visitors_def.get(vid, {}).get("name", vid), to])
		"ring_bell_tone":
			_bell_tones_rung = min(2, _bell_tones_rung + 1)
			_log_line("[i]bell tone %d/2[/i]" % _bell_tones_rung)
		"if_both_tones_rung":
			if _bell_tones_rung >= 2:
				_resolve_effects(e.get("then", []))
		"advance_next_visitor_arrival":
			_advance_next_visitor(int(e.get("by", 1)))
		"advance_visitor_arrival":
			var v: String = e.get("visitor", "")
			if _visitors_state.has(v) and _visitors_state[v].has("scheduled_turn"):
				if e.get("only_if_not_arrived", false) and _visitors_state[v].get("arrived", false):
					return
				_visitors_state[v]["scheduled_turn"] = max(_turn, int(_visitors_state[v]["scheduled_turn"]) - int(e.get("by", 1)))
		"increment_meta":
			var key: String = e.get("key", "")
			if key == "call_faith_count":
				_call_faith_count += 1
			elif key != "":
				_meta[key] = int(_meta.get(key, 0)) + int(e.get("by", e.get("amount", 1)))
		"if_meta_at_least":
			if _meta_value(String(e.get("key", ""))) >= int(e.get("value", e.get("n", 0))):
				_resolve_effects(e.get("then", []))
			else:
				_resolve_effects(e.get("else", []))
		"end_action_phase":
			# only_if_connected: SIT WITH ends the phase only when the
			# sitting closes a connection (Andy, 2026-12-22).
			if bool(e.get("only_if_connected", false)) and not _sat_and_connected:
				_log_line("[i]you stay a while. the phase goes on.[/i]")
			elif _phase == Phase.ACTION and not _end_action_pending:
				# End the phase the normal way (planning refreshes Time
				# and brings the starters back), once the card that
				# asked has finished resolving. Setting _phase here
				# skipped _phase_planning, so the next turn began short.
				_end_action_pending = true
				_log_line("[i]action phase ends.[/i]")
				call_deferred("_finish_end_action_phase")
		"if_visitor_adjacent":
			var vid2: String = e.get("visitor", "")
			var vst: Dictionary = _visitors_state.get(vid2, {})
			if (vst.get("arrived", false) and vst.get("pos", "") == _player_pos
				and _player_pos == e.get("and_player_at", _player_pos)):
				_resolve_effects(e.get("then", []))
		"if_visitor_present":
			var vid3: String = e.get("visitor", "")
			var vst3: Dictionary = _visitors_state.get(vid3, {})
			if vst3.get("arrived", false):
				_resolve_effects(e.get("then", []))
			else:
				_resolve_effects(e.get("else", []))
		"if_at_pos_and_visitor_arrived_this_turn":
			var v2: String = e.get("visitor", "")
			var vst2: Dictionary = _visitors_state.get(v2, {})
			var arrived_this_turn: bool = (vst2.has("scheduled_turn") and int(vst2.get("scheduled_turn", 99)) == _turn)
			if _player_pos == e.get("pos", "") and arrived_this_turn:
				_resolve_effects(e.get("then", []))
		"mark_connection":
			_connect_visitor(e.get("visitor", ""))
		"move_player_toward_threshold":
			# Was: auto-route to nearest threshold. Now: prompt the
			# player for their destination (within N hops).
			_prompt_pick_destination(int(e.get("spaces", 1)), "stepped")
		"take_item_at_pos":
			_take_top_item_at_pos()
		"assemble_bindle":
			_bindle_assembled = true
			_audio_sfx("bundle")
			_log_line("[color=#ffd07a][b]BUNDLE assembled.[/b][/color]")
			_show_toast("[b]BUNDLE ASSEMBLED[/b] — find a threshold and LEAP.", "#ffd07a")
		"if_contents_is":
			if _inventory.has(e.get("contents", "")):
				_resolve_effects(e.get("then", []))
		"auto_connect_visitor":
			_connect_visitor(e.get("visitor", ""))
		"trigger_win":
			# "player_pos" names wherever the player stands (LEAP).
			var ft: String = String(e.get("from_threshold", "player_pos"))
			_trigger_win(_player_pos if ft == "player_pos" else ft)
		"set_next_time_reset":
			_next_time_reset = int(e.get("value", 6))
		"if_played_this_turn":
			if e.get("card", "") in _played_this_turn:
				_resolve_effects(e.get("then", []))
			else:
				_resolve_effects(e.get("else", []))
		"discard_hand":
			_prompt_discard_cards(int(e.get("amount", 0)))
		"reveal_lore_token":
			_collect_lore_token(e.get("token", ""))
		"if_visitor_not_connected":
			if not (_visitors_state.get(e.get("visitor", ""), {}).get("connected", false)):
				_resolve_effects(e.get("then", []))
		"if_arcana_completed":
			if GauntletState.is_arcana_completed(e.get("arcana", "")):
				_resolve_effects(e.get("then", []))
		"reveal_threshold":
			_flags["precipice_revealed"] = true
		"set_flag":
			_flags[e.get("key", "")] = e.get("value", true)
		"choose":
			# Real chooser modal — used by Gravity cards like
			# THE COUNTER WANTS WIPING (discard 2 cards OR +2 Inertia).
			_prompt_choose(e.get("options", []))
		"play_jukebox_track":
			# Jukebox plays the track once at full BGM volume; when the
			# track ends, AudioMgr snaps back to the diner ambient. The
			# track also unlocks in the Music Player overlay (its
			# catalog entry uses unlock.type:"heard" and play_bgm marks
			# heard automatically; we also flag the explicit unlock key
			# so MusicPlayerOverlay shows the new-unlock indicator).
			var bgm_path: String = e.get("bgm", "")
			var label: String = e.get("label", "track")
			var catalog_id: String = e.get("catalog_id", "")
			if bgm_path != "":
				var resume_src: String = _BGM_BY_LOCATION.get(_location_id, "")
				AudioMgr.play_oneshot_bgm(bgm_path, resume_src)
				_log_line("[color=#c8a268]♪ jukebox · now playing [b]%s[/b][/color]" % label)
				# Direction: look at the jukebox as the record drops,
				# then back to your hands. No-op in locales without
				# a jukebox space.
				_insert_cut_to_space("jukebox", 2.4)
				if catalog_id != "":
					if SaveSystem.mark_unlocked("music:" + catalog_id):
						AudioMgr.track_unlocked.emit(bgm_path, label)
						_show_toast("Music unlocked: [b]%s[/b]" % label, "#c8a268")
		"advance_stranger_connection":
			# Hook for the cloth's on_pickup. The actual connection
			# fires from _check_composite_connections — this is just
			# a (now-implemented) no-op so the warning stops firing.
			pass
		"this_turn_time_cost_modifier":
			# THE FLUORESCENT TICK gravity: bump the cost of expensive
			# cards by N for the rest of this turn. Recorded in
			# _this_turn_cost_bump and consumed by _on_play_card.
			_this_turn_cost_bump_min = int(e.get("min_cost_for_bump", 2))
			_this_turn_cost_bump_amt = int(e.get("bump", 1))
			_log_line("[color=#ff8060][i]Expensive cards cost +%d Time this turn (the tick keeps time wrong).[/i][/color]" % _this_turn_cost_bump_amt)
		"connect_visitor_at_my_pos":
			# Used by SIT WITH. Visitors with a special connect_via
			# (composite / card_played_n_times / auto_on_bundle_with_contents)
			# have their own path — sitting with them logs the
			# moment but doesn't artificially close the connection.
			# Waiter visitors (no special connect_via) connect only
			# after GREET → LISTEN → DELIVER (progress >= 3).
			# The step itself may already have closed it (4/4).
			if _sat_and_connected:
				return
			# The visitor this card's SIT WITH step landed on goes first.
			var sit_order: Array = _visitors_state.keys()
			if _last_step_vid != "" and sit_order.has(_last_step_vid):
				sit_order.erase(_last_step_vid)
				sit_order.push_front(_last_step_vid)
			for vid_p in sit_order:
				var vst_p: Dictionary = _visitors_state[vid_p]
				if not vst_p.get("arrived", false): continue
				if vst_p.get("connected", false): continue
				if vst_p.get("pos", "") != _player_pos: continue
				var vdef_p: Dictionary = _visitors_def.get(vid_p, {})
				var cv_p: Dictionary = vdef_p.get("connect_via", {})
				if not cv_p.is_empty():
					_log_line("[i]you sit. they don't lift their eyes.[/i]")
					continue
				var prog_p: int = int(vst_p.get("progress", 0))
				if prog_p < 3:
					_log_line("[i]they're not ready to be sat with yet.[/i]")
					continue
				_connect_visitor(vid_p)
				_sat_and_connected = true
				break
		"place_pending_order_for_visitor":
			# LISTEN follow-on. Find the visitor at the player's pos
			# whose progress was just bumped, look up their
			# order_item, spawn it as pending in the order_window
			# pile. Skip if they already have a pending order.
			var order_order: Array = _visitors_state.keys()
			if _last_step_vid != "" and order_order.has(_last_step_vid):
				order_order.erase(_last_step_vid)
				order_order.push_front(_last_step_vid)
			for vid_o in order_order:
				var vst_o: Dictionary = _visitors_state[vid_o]
				if not vst_o.get("arrived", false): continue
				if vst_o.get("connected", false): continue
				if vst_o.get("pos", "") != _player_pos: continue
				var vdef_o: Dictionary = _visitors_def.get(vid_o, {})
				var order_id: String = String(vdef_o.get("order_item", ""))
				if order_id == "": continue
				var pile: Array = _pile_state.get("order_window", [])
				if order_id in pile:
					# Already queued — don't double up
					continue
				pile.append(order_id)
				_pile_state["order_window"] = pile
				_order_pending[order_id] = true
				_log_line("[color=#c8a268][i]   The order goes up on the wheel.[/i][/color]")
				# Spawn an attached TO-GO order if this visitor declares one
				var togo_id: String = String(vdef_o.get("spawns_togo_on_listen", ""))
				if togo_id != "":
					if not (togo_id in pile):
						pile.append(togo_id)
						_pile_state["order_window"] = pile
						_order_pending[togo_id] = true
						var togo_def: Dictionary = _items_def.get(togo_id, {})
						var togo_title: String = String(togo_def.get("title", togo_id))
						var togo_pos: String = String(togo_def.get("deliver_to_pos", "?")).replace("_", " ").to_upper()
						_log_line("[color=#c8a268][i]   A TO-GO ticket prints itself: %s, for %s.[/i][/color]" % [togo_title, togo_pos])
				break
		"consume_order_for_visitor_at_my_pos":
			# DELIVER follow-on. The visitor's order_item is consumed
			# from inventory, and the delivered-order count ticks up
			# so the lunch/evening win conditions can see it.
			var take_order: Array = _visitors_state.keys()
			if _last_step_vid != "" and take_order.has(_last_step_vid):
				take_order.erase(_last_step_vid)
				take_order.push_front(_last_step_vid)
			for vid_c in take_order:
				var vst_c: Dictionary = _visitors_state[vid_c]
				if not vst_c.get("arrived", false): continue
				if vst_c.get("connected", false): continue
				if vst_c.get("pos", "") != _player_pos: continue
				var ord_id2: String = String(_visitors_def.get(vid_c, {}).get("order_item", ""))
				if ord_id2 != "" and _inventory.has(ord_id2):
					_inventory.erase(ord_id2)
					var ititle2: String = String(_items_def.get(ord_id2, {}).get("title", ord_id2))
					_log_line("[color=#7c8398][i]   You set the %s down. They take it.[/i][/color]" % ititle2)
					_flags["orders_delivered"] = int(_flags.get("orders_delivered", 0)) + 1
					break
		"ready_oldest_order":
			# ADDRESS THE BELL follow-on. First pending order in the
			# pile becomes ready.
			var pile2: Array = _pile_state.get("order_window", [])
			for iid: String in pile2:
				if _order_pending.get(iid, false):
					_order_pending[iid] = false
					var ititle: String = String(_items_def.get(iid, {}).get("title", iid))
					_log_line("[color=#c8a268][i]   The bell. \"%s\" — ready.[/i][/color]" % ititle)
					_show_toast("Order ready: [b]%s[/b]" % ititle, "#c8a268")
					break
		"advance_visitor_step":
			# GREET / LISTEN / DELIVER / SIT WITH all funnel through
			# here. The card's effect names which step it is; we find
			# the highest-progress unconnected visitor at the player's
			# space and bump their progress one. Then log the per-
			# visitor flavor line for that step (falling back to a
			# mood-default if no per-visitor line is set).
			var step_name: String = String(e.get("step", ""))
			# Targeted form (Wave-2 data): {"target": vid, "amount": n}
			# with no step moves that visitor n beats along; four beats
			# connect them. "any_at_*" targets mean whoever is on your
			# space. Before this the form only logged "nobody here to".
			if step_name == "" and e.has("target"):
				var tgt: String = String(e.get("target", ""))
				if not _visitors_state.has(tgt):
					tgt = ""
					for vid_t in _visitors_state:
						var vt: Dictionary = _visitors_state[vid_t]
						if vt.get("arrived", false) and not vt.get("connected", false) and String(vt.get("pos", "")) == _player_pos:
							tgt = String(vid_t)
							break
				if tgt == "":
					return
				var vt2: Dictionary = _visitors_state[tgt]
				if not vt2.get("arrived", false) or vt2.get("connected", false) or vt2.get("consumed", false):
					return
				var np: int = mini(4, int(vt2.get("progress", 0)) + int(e.get("amount", 1)))
				vt2["progress"] = np
				var tname: String = String(_visitors_def.get(tgt, {}).get("name", tgt))
				if np >= 4:
					_connect_visitor(tgt)
				else:
					_show_toast("%s · %d/4" % [tname, np], "#7cffb0")
				return
			# Who on this space does the step land on? The unconnected
			# visitor whose NEXT step is this one (on a crowded space
			# a second visitor could never be greeted while the first
			# was further along); failing that, the furthest along.
			var target_vid: String = _step_target_at_my_pos(step_name)
			if target_vid == "":
				_log_line("[i]nobody here to %s[/i]" % step_name)
				return
			_last_step_vid = target_vid
			# Only advance progress if this is the *next* step for
			# them. SIT WITH on a visitor still at 0 (the stranger,
			# composite path) logs the moment but doesn't bump them
			# to step 4. Out-of-order or repeat plays log the flavor
			# line but leave progress alone.
			var step_idx: int = _step_index_for(target_vid, step_name)
			var cur_prog: int = int(_visitors_state[target_vid].get("progress", 0))
			var advanced: bool = false
			if step_idx > 0 and step_idx == cur_prog + 1:
				_visitors_state[target_vid]["progress"] = step_idx
				advanced = true
			_log_visitor_step_line(target_vid, _step_name_of(step_idx) if step_idx > 0 else step_name)
			if advanced:
				_inertia = max(0, _inertia - 1)
			# The fourth step closes the chain, as the targeted form
			# does at 4/4 (a SIT WITH-style card with no connect effect
			# of its own, like WITNESS, left them at 4/4 forever).
			if advanced and step_idx >= 4 and _connects_through_steps(target_vid):
				_connect_visitor(target_vid)
				_sat_and_connected = true
				return
			_visitor_step_feedback(target_vid, step_idx, cur_prog, advanced)

		# ── Magician-arcana effects ──────────────────────────────
		"gain_stagnation":
			var sa: int = int(e.get("amount", 1))
			_stagnation += sa
			_log_line("[color=#ff8060]+%d Stagnation[/color] → %d" % [sa, _stagnation])
		"lose_stagnation":
			_stagnation = max(0, _stagnation - int(e.get("amount", 1)))
			_log_line("[color=#7cffb0]-%d Stagnation[/color] → %d" % [int(e.get("amount", 1)), _stagnation])
		"gain_doubt":
			var da: int = int(e.get("amount", 1))
			_doubt = min(_doubt_max, _doubt + da)
			_log_line("[color=#ff8060]+%d Doubt[/color] → %d / %d" % [da, _doubt, _doubt_max])
			if _doubt >= _doubt_max:
				_log_line("[color=#ff5040][b]Doubt at max. %s[/b][/color]" % _pressure_max_line("doubt_thresholds", _doubt_max, "You stop trusting your hands."))
				_trigger_loss("doubt_max")
		"lose_doubt":
			_doubt = max(0, _doubt - int(e.get("amount", 1)))
		"gain_inspiration":
			_inspiration += int(e.get("amount", 1))
			_log_line("[color=#7cffb0]+%d Inspiration[/color] → %d" % [int(e.get("amount", 1)), _inspiration])
		"lose_inspiration":
			_inspiration = max(0, _inspiration - int(e.get("amount", 1)))
		"spend_inspiration":
			_inspiration = max(0, _inspiration - int(e.get("amount", 1)))
			_log_line("[color=#c8a268][i]-%d Inspiration spent → %d[/i][/color]" % [int(e.get("amount", 1)), _inspiration])

		"advance_piece_at_my_pos":
			var amt: int = int(e.get("amount", 1))
			var cur: int = int(_piece_progress.get(_player_pos, 0))
			if cur >= _piece_threshold:
				# Already finished here: drafting again doesn't make a
				# second piece.
				_log_line("[color=#7c8398][i]the piece at %s is already finished.[/i][/color]" % _player_pos.to_upper())
				return
			cur += amt
			_piece_progress[_player_pos] = cur
			_log_line("[color=#c8a268]piece at %s · %d / %d[/color]" % [_player_pos.to_upper(), cur, _piece_threshold])
			if cur >= _piece_threshold:
				_piece_progress[_player_pos] = _piece_threshold
				_pieces_completed += 1
				_log_line("[color=#7cffb0]✦ piece completed at %s. (%d total)[/color]" % [_player_pos.to_upper(), _pieces_completed])
				_show_toast("Piece completed at %s" % _player_pos.to_upper(), "#7cffb0")
		"unfinish_piece":
			var u_amt: int = int(e.get("amount", 1))
			var target_pos: String = _player_pos
			# If player_choice, just pick the highest-progress non-completed piece (simple default)
			if e.get("player_choice", false):
				var best_pos: String = ""
				var best_n: int = -1
				for pos in _piece_progress:
					var n: int = int(_piece_progress[pos])
					if n > best_n and n < _piece_threshold:
						best_n = n
						best_pos = pos
				if best_pos != "":
					target_pos = best_pos
			if _piece_progress.has(target_pos):
				_piece_progress[target_pos] = max(0, int(_piece_progress[target_pos]) - u_amt)
				_log_line("[color=#ff8060]piece at %s lost %d progress.[/color]" % [target_pos.to_upper(), u_amt])
		"unfinish_random_piece", "unfinish_random_finished_arcana":
			# Find a random in-progress piece and dock it 1.
			var candidates: Array = []
			for pos in _piece_progress:
				var n2: int = int(_piece_progress[pos])
				if n2 > 0:
					candidates.append(pos)
			if not candidates.is_empty():
				var pick: String = candidates[randi() % candidates.size()]
				_piece_progress[pick] = max(0, int(_piece_progress[pick]) - 1)
				_log_line("[color=#ff8060]something came undone at %s.[/color]" % pick.to_upper())

		"advance_steamboat":
			var sb_amt: int = int(e.get("amount", 1))
			_steamboat_progress += sb_amt
			_log_line("[color=#ff8060]steamboat · %d / %d[/color]" % [_steamboat_progress, _steamboat_threshold])
			_log_steamboat_beat_if_changed()
			if _steamboat_progress >= _steamboat_threshold:
				_log_line("[color=#ff5040][b]The steamboat is finished. The sinkhole opens.[/b][/color]")
				_flags["steamboat_finished"] = true
				var lc: Dictionary = _setup.get("loss_conditions", {})
				# Three loss-flavors a scenario can declare:
				#   · steamboat_finished_on_easy:false  — SINKING FEELING
				#   · steamboat_finished_before_end:true — WATCH PARTY
				#   · steamboat_finished_before_cake:true — BLOW OUT
				#     (further conditional on the cake being lit)
				var sb_loss: bool = false
				if lc.get("steamboat_finished_on_easy", true) == false: sb_loss = true
				if lc.get("steamboat_finished_before_end", false): sb_loss = true
				if lc.get("steamboat_finished_before_cake", false) and not _flags.get("cake_lit", false): sb_loss = true
				if sb_loss:
					_trigger_loss("steamboat_finished")
				else:
					# The campaign win-trigger when the scenario allows
					# finishing — only happens for cases that don't
					# punish completion (currently none in the trio,
					# but reserved for future arcs).
					_trigger_win("steamboat_finished")
		"steamboat_threshold_minus":
			_steamboat_threshold = max(1, _steamboat_threshold - int(e.get("amount", 1)))
			_log_line("[color=#ff8060]steamboat threshold → %d[/color]" % _steamboat_threshold)

		"advance_wip":
			var wid: String = String(e.get("wip", ""))
			var wamt: int = int(e.get("amount", 1))
			var wp: int = int(_wip_progress.get(wid, 0))
			wp += wamt
			_wip_progress[wid] = wp
			var wip_defs: Dictionary = _location.get("wip_models", {})
			var threshold: int = int(wip_defs.get(wid, {}).get("completion_threshold", 4))
			if wp >= threshold and not _wips_completed_this_run.get(wid, false):
				_wips_completed_this_run[wid] = true
				var codex_key: String = String(wip_defs.get(wid, {}).get("codex_key", ""))
				if codex_key != "":
					var was_new: bool = SaveSystem.mark_unlocked("codex:" + codex_key)
					if was_new:
						_log_line("[color=#7cffb0]✦ WIP completed: %s (codex annotation unlocked).[/color]" % wid)
						_show_toast("Frasier built it: %s" % wid, "#7cffb0")
				_log_line("[color=#c8a268]WIP %s reached completion.[/color]" % wid)

		"unlock_one_sealed_arcana":
			# Pick the highest-priority sealed (first in the dict order)
			# and unseal it. The player will see the door open.
			var keys: Array = _sealed_arcanas.keys()
			if keys.is_empty():
				_log_line("[i]every door in here is already open.[/i]")
			else:
				var pick_k: String = String(keys[0])
				_sealed_arcanas.erase(pick_k)
				_log_line("[color=#7cffb0]✦ unsealed: %s[/color]" % pick_k.to_upper())
				_show_toast("Door opens: %s" % pick_k.to_upper(), "#7cffb0")

		"cancel_next_gravity":
			_next_gravity_canceled = true
			_log_line("[color=#7cffb0]the next Gravity card is canceled.[/color]")

		"peek_gravity_top":
			var pn: int = int(e.get("n", 3))
			var lines: PackedStringArray = ["[color=#c8a268][b]Peeking next %d Gravity:[/b][/color]" % pn]
			for i in min(pn, _gravity_draw_pile.size()):
				var cid_p: String = _gravity_draw_pile[_gravity_draw_pile.size() - 1 - i]
				var card_p: Dictionary = _find_gravity_card(cid_p)
				lines.append("  %d · %s" % [i + 1, card_p.get("title", cid_p)])
			_log_line("\n".join(lines))

		"choose_discard_one_peeked":
			# VAGRANT: after the peek, bury one of those Gravity cards
			# (send it to the bottom of the draw pile). Uses the choose
			# modal; "Keep them" leaves the order alone.
			var peek_n: int = min(3, _gravity_draw_pile.size())
			var opts: Array = []
			for i in peek_n:
				var idx: int = _gravity_draw_pile.size() - 1 - i
				var gid: String = _gravity_draw_pile[idx]
				var gtitle: String = String(_find_gravity_card(gid).get("title", gid))
				opts.append({"label": "Bury %s" % gtitle,
					"effects": [{"kind": "bury_gravity_card", "id": gid}]})
			if not opts.is_empty():
				opts.append({"label": "Keep them", "effects": []})
				_prompt_choose(opts)
		"bury_gravity_card":
			var bid: String = String(e.get("id", ""))
			var bi: int = _gravity_draw_pile.find(bid)
			if bi >= 0:
				_gravity_draw_pile.remove_at(bi)
				_gravity_draw_pile.insert(0, bid)
				_log_line("[color=#c8a268][i]%s goes to the bottom of the deck.[/i][/color]" % String(_find_gravity_card(bid).get("title", bid)))
		"decrement_random_demon_stock":
			var demon_ids: Array = []
			for dcid: String in _tableau_stock.keys():
				if String((_action_cards.get(dcid, {}) as Dictionary).get("category", "")) == "demon" and int(_tableau_stock[dcid]) > 0:
					demon_ids.append(dcid)
			if not demon_ids.is_empty():
				var pick_d: String = demon_ids[randi() % demon_ids.size()]
				_tableau_stock[pick_d] = int(_tableau_stock[pick_d]) - 1
				_log_line("[color=#ff8060]· one %s is gone from the tableau (%d left).[/color]" % [String(_action_cards[pick_d].get("title", pick_d)), int(_tableau_stock[pick_d])])
		"set_cross_arcana_flag":
			var target: String = String(e.get("target", ""))
			var key_s: String = String(e.get("key", ""))
			if target != "" and key_s != "":
				SaveSystem.mark_unlocked("cross:%s:%s" % [target, key_s])
				_log_line("[color=#c8a268][i]transmission sent to %s · flag %s[/i][/color]" % [target, key_s])

		"summon_demon":
			var did: String = String(e.get("id", ""))
			var dur: int = int(e.get("duration_turns", 3))
			if did != "":
				_active_demons[did] = dur
				_log_line("[color=#c8a268]✦ demon %s summoned for %d turns.[/color]" % [did.to_upper(), dur])

		"summon_random_demon":
			# Pull a random demon from the eight-demon Magician roster
			# that ISN'T already active. Falls back to extending a
			# random active one if all eight are already summoned.
			var roster: Array = ["vagrant","cicada","moth","steamboat","weir","filly","starling","husk"]
			var dur2: int = int(e.get("duration_turns", 4))
			var available: Array = []
			for d_id in roster:
				if not _active_demons.has(d_id): available.append(d_id)
			if available.is_empty():
				# Pick any active one and add to its duration
				if not _active_demons.is_empty():
					var picked: String = _active_demons.keys()[randi() % _active_demons.size()]
					_active_demons[picked] = int(_active_demons[picked]) + dur2
					_log_line("[color=#c8a268]✦ all demons already here · %s gains %d turns.[/color]" % [picked.to_upper(), dur2])
			else:
				var did_pick: String = available[randi() % available.size()]
				_active_demons[did_pick] = dur2
				_log_line("[color=#c8a268]✦ a new demon wakes · %s for %d turns.[/color]" % [did_pick.to_upper(), dur2])

		"all_active_demons_gain_duration":
			# Moon-rises card / similar — every currently-active demon
			# gets N more turns of stay. Empty-set falls through silently.
			var add: int = int(e.get("amount", 2))
			if _active_demons.is_empty():
				_log_line("[i]the moon rises · no demons are listening yet.[/i]")
			else:
				for did_k in _active_demons.keys():
					_active_demons[did_k] = int(_active_demons[did_k]) + add
				_log_line("[color=#c8a268]✦ the moon rises · %d demons gain %d turns each.[/color]" % [_active_demons.size(), add])
		"all_active_demons_lose_duration":
			# The mirror of the above (POWER FLICKER): every active demon
			# loses N turns of stay; one that reaches 0 leaves.
			var sub: int = int(e.get("amount", 1))
			for did_l in _active_demons.keys():
				_active_demons[did_l] = int(_active_demons[did_l]) - sub
				if int(_active_demons[did_l]) <= 0:
					_active_demons.erase(did_l)
			_log_line("[color=#7cffb0]✦ the power flickers · demons lose %d turns each.[/color]" % sub)

		"lock_threshold_open":
			# Locks a named threshold open for N turns. Tracked in
			# _flags as "threshold_locked:<id>" with the turn-count
			# expiry; the threshold-render code checks this flag and
			# treats the threshold as open + non-claimable while set.
			var tid: String = String(e.get("threshold", ""))
			var turns: int = int(e.get("turns", 3))
			if tid != "":
				_flags["threshold_locked:" + tid] = _turn + turns
				_log_line("[color=#7cffb0]threshold %s locked open for %d turns.[/color]" %
					[tid.to_upper(), turns])

		"tick_master_reel":
			# Priestess — advance the master reel by N. At threshold
			# the reel is full and tape-based actions become inert.
			var amt_mr: int = int(e.get("amount", 1))
			_master_reel = min(_master_reel_threshold, _master_reel + amt_mr)
			_log_line("[color=#a99070]·[/color] master reel ticks · %d / %d" %
				[_master_reel, _master_reel_threshold])
			if _master_reel >= _master_reel_threshold:
				# Loss check delegated to the scenario's loss_conditions
				# (master_reel_full_before_end). The render layer will
				# also pick up the threshold state via _master_reel.
				if bool(_setup.get("loss_conditions", {}).get("master_reel_full_before_end", false)):
					_trigger_loss("master_reel_full")

		"untick_master_reel":
			# SHELVE — move a finished tape onto the wall, freeing
			# reel space. Doesn't go below 0.
			var amt_um: int = int(e.get("amount", 1))
			_master_reel = max(0, _master_reel - amt_um)
			_log_line("[color=#7cffb0]·[/color] tape filed · master reel %d / %d" %
				[_master_reel, _master_reel_threshold])

		"gain_insight":
			var ig: int = int(e.get("amount", 1))
			_insight += ig
			_log_line("[color=#a8e89c]+%d Insight[/color] → %d" % [ig, _insight])

		"spend_insight":
			var is_amt: int = int(e.get("amount", 1))
			_insight = max(0, _insight - is_amt)
			_log_line("[color=#a99070]-%d Insight[/color] → %d" % [is_amt, _insight])

		"tick_bloom":
			# Empress — Bloom rises (good). Caps at threshold.
			var b_amt: int = int(e.get("amount", 1))
			_bloom = min(_bloom_threshold, _bloom + b_amt)
			_log_line("[color=#7cffb0]+%d Bloom[/color] → %d / %d" %
				[b_amt, _bloom, _bloom_threshold])

		"spend_bloom":
			var bs: int = int(e.get("amount", 1))
			_bloom = max(0, _bloom - bs)
			_log_line("[color=#a99070]-%d Bloom[/color] → %d / %d" %
				[bs, _bloom, _bloom_threshold])

		"gain_harvest":
			var hg: int = int(e.get("amount", 1))
			_harvest += hg
			_log_line("[color=#88b87a]+%d Harvest[/color] → %d" % [hg, _harvest])

		"spend_harvest":
			var hs: int = int(e.get("amount", 1))
			_harvest = max(0, _harvest - hs)
			_log_line("[color=#a99070]-%d Harvest[/color] → %d" % [hs, _harvest])

		"gain_authority":
			var ag: int = int(e.get("amount", 1))
			_authority += ag
			_log_line("[color=#d8a060]+%d Authority[/color] → %d" % [ag, _authority])

		"spend_authority":
			var as_amt: int = int(e.get("amount", 1))
			_authority = max(0, _authority - as_amt)
			_log_line("[color=#a99070]-%d Authority[/color] → %d" % [as_amt, _authority])

		"tick_ledger":
			var lg: int = int(e.get("amount", 1))
			_ledger = min(_ledger_threshold, _ledger + lg)
			_log_line("[color=#d8a060]·[/color] ledger ticks · %d / %d" %
				[_ledger, _ledger_threshold])
			if _ledger >= _ledger_threshold:
				if bool(_setup.get("loss_conditions", {}).get("ledger_full_before_end", false)):
					_trigger_loss("ledger_full")

		"gain_doctrine":
			var dg: int = int(e.get("amount", 1))
			_doctrine += dg
			_log_line("[color=#a8e89c]+%d Doctrine[/color] → %d" % [dg, _doctrine])

		"spend_doctrine":
			var ds: int = int(e.get("amount", 1))
			_doctrine = max(0, _doctrine - ds)
			_log_line("[color=#a99070]-%d Doctrine[/color] → %d" % [ds, _doctrine])

		"tick_signal":
			var sg: int = int(e.get("amount", 1))
			_signal = min(_signal_threshold, _signal + sg)
			_log_line("[color=#a8e89c]·[/color] signal ticks · %d / %d" %
				[_signal, _signal_threshold])
			if _signal >= _signal_threshold:
				if bool(_setup.get("loss_conditions", {}).get("signal_full_before_end", false)):
					_trigger_loss("signal_full")

		"gain_verb":
			var vg: int = int(e.get("amount", 1))
			_verb += vg
			_log_line("[color=#d8a060]+%d Verb[/color] → %d" % [vg, _verb])

		"spend_verb":
			var vs: int = int(e.get("amount", 1))
			_verb = max(0, _verb - vs)
			_log_line("[color=#a99070]-%d Verb[/color] → %d" % [vs, _verb])

		"tick_sync_if_partner_here":
			# Lovers — SYNC ticks only when the partner is at the
			# player's space. If they're not, the card's flavor still
			# log-lines but SYNC doesn't move.
			var sy_amt: int = int(e.get("amount", 1))
			if _lovers_partner_id != "":
				var pst: Dictionary = _visitors_state.get(_lovers_partner_id, {})
				if String(pst.get("pos", "")) == _player_pos:
					_sync = min(_sync_threshold, _sync + sy_amt)
					_log_line("[color=#a8e89c]·[/color] sync ticks · %d / %d" %
						[_sync, _sync_threshold])
				else:
					_log_line("[i]reed is in the other corner. sync holds.[/i]")

		"tick_miles":
			# Chariot — drive forward (or backward, if amount < 0).
			# Capped at threshold and never goes below 0.
			var mi: int = int(e.get("amount", 1))
			_miles = clamp(_miles + mi, 0, _miles_threshold)
			_log_line("[color=#a8e89c]·[/color] miles %s · %d / %d" %
				["forward" if mi >= 0 else "back", _miles, _miles_threshold])

		"gain_fuel":
			var fg: int = int(e.get("amount", 1))
			_fuel += fg
			_log_line("[color=#88b87a]+%d Fuel[/color] → %d" % [fg, _fuel])

		"spend_fuel":
			var fs: int = int(e.get("amount", 1))
			_fuel = max(0, _fuel - fs)
			_log_line("[color=#a99070]-%d Fuel[/color] → %d" % [fs, _fuel])

		"move_partner_random":
			# Move the lovers partner to a random non-threshold space,
			# different from their current. Gravity-driven.
			if _lovers_partner_id == "":
				return
			var pst2: Dictionary = _visitors_state.get(_lovers_partner_id, {})
			var here: String = String(pst2.get("pos", ""))
			var candidates: Array = []
			for s: Dictionary in _location.get("spaces", []):
				if s.get("kind", "") == "threshold": continue
				var sid_c: String = String(s.get("id", ""))
				if sid_c != "" and sid_c != here:
					candidates.append(sid_c)
			if candidates.is_empty():
				return
			var next_pos: String = String(candidates[randi() % candidates.size()])
			pst2["pos"] = next_pos
			_log_line("[i]reed crosses to %s.[/i]" % next_pos.replace("_", " "))

		"freeze_patience":
			# THE LONG QUIET — patience does not tick for N turns. The
			# upkeep ticker checks _patience_frozen_turns and skips
			# the tick when set; the counter decrements at upkeep.
			var ft: int = int(e.get("turns", 1))
			_patience_frozen_turns = max(_patience_frozen_turns, ft)
			_log_line("[color=#a8e89c]✦ the long quiet · patience holds for %d turn%s.[/color]" %
				[ft, "" if ft == 1 else "s"])

		"advance_visitor_schedule":
			# CALL IN — pull the next scheduled visitor in early. Picks
			# the unarrived visitor with the lowest scheduled_turn and
			# brings them in this turn.
			var picked_v: String = ""
			var best_turn: int = 99
			for vid_sc in _visitors_state:
				var st_sc: Dictionary = _visitors_state[vid_sc]
				if st_sc.get("arrived", false): continue
				if not st_sc.has("scheduled_turn"): continue
				var sched: int = int(st_sc.get("scheduled_turn", 99))
				if sched < best_turn:
					best_turn = sched
					picked_v = vid_sc
			if picked_v != "":
				var st_p: Dictionary = _visitors_state[picked_v]
				st_p["arrived"] = true
				st_p["arrived_turn"] = _turn
				st_p["pos"] = String(st_p.get("arrival_pos", "lounge"))
				var vn: String = String(_visitors_def.get(picked_v, {}).get("name", picked_v))
				_log_line("[color=#a99070]✦ %s arrives early.[/color]" % vn)
			else:
				_log_line("[i]nobody else booked tonight.[/i]")

		"patch_two_spaces":
			# PATCH — two named spaces are treated as one for visitor
			# proximity for N turns. While a patch is active, a
			# visitor in space A can be addressed from space B (and
			# vice versa). Per-card "a" and "b" name the pair.
			var pa: String = String(e.get("a", ""))
			var pb: String = String(e.get("b", ""))
			var pt: int = int(e.get("turns", 1))
			if pa != "" and pb != "":
				_patched_pairs.append({"a": pa, "b": pb, "turns": pt})
				_log_line("[color=#a8e89c]✦ patched %s ↔ %s for %d turn%s.[/color]" %
					[pa.to_upper(), pb.to_upper(), pt, "" if pt == 1 else "s"])

		"force_connect_visitor_in_bright_space":
			# MOTH demon — picks the first arrived/unconnected visitor
			# at a bright space and force-connects them. Skips the
			# greet/listen/deliver/sit_with sequence; useful when
			# you're out of time but need the visitor counted.
			var picked_vid: String = ""
			for vid_m in _visitors_state:
				var st_m: Dictionary = _visitors_state[vid_m]
				if not st_m.get("arrived", false): continue
				if st_m.get("connected", false): continue
				if _is_bright_space(String(st_m.get("pos", ""))):
					picked_vid = vid_m
					break
			if picked_vid == "":
				_log_line("[i]moth circles a darker piece. no bright-space visitor to claim.[/i]")
			else:
				var vst_m: Dictionary = _visitors_state[picked_vid]
				vst_m["connected"] = true
				vst_m["progress"] = 4
				vst_m["forced_by"] = "moth"
				var v_name: String = String(_visitors_def.get(picked_vid, {}).get("name", picked_vid))
				_log_line("[color=#c8a268]✦ moth claims %s for you. they leave with the light.[/color]" % v_name)
				_show_toast("Moth-claimed: %s" % v_name, "#c8a268")

		"buy_random_tableau":
			# "Someone bought the file" — a gravity-driven shopper
			# decrements one random tableau card's stock by 1. If a
			# card was already at 0 it's skipped; if none have stock
			# remaining the log notes the empty shelves.
			var with_stock: Array = []
			for cid_t in _tableau_stock.keys():
				if int(_tableau_stock[cid_t]) > 0:
					with_stock.append(cid_t)
			if with_stock.is_empty():
				_log_line("[i]somebody came in to buy. the shelves are bare.[/i]")
			else:
				var bought: String = String(with_stock[randi() % with_stock.size()])
				_tableau_stock[bought] = int(_tableau_stock[bought]) - 1
				var c_title: String = String(_action_cards.get(bought, {}).get("title", bought))
				_log_line("[color=#7c8398][i]somebody bought %s before you could.[/i][/color]" % c_title.to_upper())

		"mark_space":
			# Lightweight space-key marker for RECORD-style mechanics.
			_flags["space_marker:%s" % _player_pos] = String(e.get("key", "marked"))

		"consume_inventory_for_contents":
			# COLLAGE — consume N items from inventory, produce one
			# generic contents item that counts toward the Bindle.
			var n_needed: int = int(e.get("amount", 3))
			if _inventory.size() < n_needed:
				_log_line("[i]not enough pieces to collage yet.[/i]")
			else:
				for i in n_needed:
					_inventory.pop_back()
				_inventory.append("contents_collage")
				_log_line("[color=#7cffb0]✦ collage piece assembled.[/color]")
		"light_the_candles":
			# BLOW OUT THE CANDLES win path. Sets the cake_lit flag,
			# bumps Inspiration, drops Stagnation + Doubt. Should be
			# played at the MAGICIAN workbench.
			if _player_pos != "magician":
				_log_line("[i]the cake is at the workbench. light them there.[/i]")
			elif _flags.get("cake_lit", false):
				_log_line("[i]the candles are already lit. let them burn down.[/i]")
			else:
				_flags["cake_lit"] = true
				_inspiration += 3
				_stagnation = max(0, _stagnation - 2)
				_doubt = max(0, _doubt - 1)
				_log_line("[color=#ffd07a][b]✦ the candles are lit.[/b][/color]")
				_log_line("[color=#7c8398][i]everyone in the room turns. someone starts the song. someone takes a photo. for thirty seconds you are inside the moment instead of beside it.[/i][/color]")
				_show_toast("Candles lit · +3 Inspiration", "#ffd07a")
				# Milestone — unlocks the candles_lit BGM stinger,
				# the Full Moon music-player skin, and the Steamboat
				# Wheel visualizer. Fires once per save.
				if SaveSystem.mark_unlocked("milestone:candles_lit"):
					_log_line("[color=#a99060][i]a new track is in the music player.[/i][/color]")

		# ── Kinds the scenario data used that had no handler (2026-12-20
		# play-test: 210 card and gravity effects across 61 scenarios
		# logged "(unhandled effect)" and did nothing).
		"drain_sanity":
			# Wave-2 spelling of lose_sanity; a negative amount restores.
			var ds: int = int(e.get("amount", 1))
			if ds < 0:
				_resolve_effect({"kind": "recover_sanity", "amount": -ds})
			else:
				_resolve_effect({"kind": "lose_sanity", "amount": ds})
		"spend_time":
			_resolve_effect({"kind": "lose_time", "amount": int(e.get("amount", 1))})
		"if_at_pos":
			_resolve_effect({"kind": "if_at", "pos": e.get("pos", ""),
				"then": e.get("then", []), "else": e.get("else", [])})
		"if_flag_set":
			if _flag_or_meta_true(String(e.get("key", ""))):
				_resolve_effects(e.get("then", []))
			else:
				_resolve_effects(e.get("else", []))
		"set_meta":
			_meta[String(e.get("key", ""))] = e.get("value", true)
		"if_visitor_unconnected":
			if not (_visitors_state.get(e.get("visitor", ""), {}).get("connected", false)):
				_resolve_effects(e.get("then", []))
			else:
				_resolve_effects(e.get("else", []))
		"if_visitor_at_pos":
			var ivp_pos: String = String(e.get("pos", _player_pos))
			var ivp_hit: bool = false
			for ivp_vid in _visitors_state:
				if not bool(e.get("visitor_any", false)) and String(ivp_vid) != String(e.get("visitor", "")):
					continue
				var ivp_st: Dictionary = _visitors_state[ivp_vid]
				if ivp_st.get("arrived", false) and String(ivp_st.get("pos", "")) == ivp_pos:
					ivp_hit = true
					break
			_resolve_effects(e.get("then", []) if ivp_hit else e.get("else", []))
		"move_to_threshold":
			var mtt: String = String(e.get("threshold", ""))
			if mtt != "" and _space_def(mtt).size() > 0:
				var mtt_prev: String = _player_pos
				_player_pos = mtt
				_places_visited[_player_pos] = true
				_faith_follow(mtt_prev)
				_log_line("→ stepped to [b]%s[/b]" % mtt)
				_check_composite_connections()
		"advance_visitor_drift":
			# Push a visitor (or the next drifting one) a step along its
			# drift path now, instead of waiting for the DRIFT phase.
			var avd: String = String(e.get("target", ""))
			for _avd_i in int(e.get("by", 1)):
				_drift_one_visitor(avd)
		"claim_closest_unconnected_visitor":
			_place_claim_marker(false)
		"this_turn_card_cost_plus":
			var tcc: String = String(e.get("card", ""))
			_meta["cost_plus:" + tcc] = int(_meta.get("cost_plus:" + tcc, 0)) + int(e.get("amount", 1))
			_log_line("[color=#ff8060][i]%s costs +%d Time this turn.[/i][/color]" % [tcc.replace("_", " ").to_upper(), int(e.get("amount", 1))])
		"add_to_pile_top":
			var atp: String = String(e.get("pile", ""))
			if atp != "":
				var atp_arr: Array = _pile_state.get(atp, [])
				atp_arr.push_front(String(e.get("item", "")))
				_pile_state[atp] = atp_arr
		"spawn_visitor_if_not_present", "spawn_visitor_at_bundle":
			# _at_bundle: the cassette spine brings Anya's Recording to
			# wherever you're standing with it (fool/items.json).
			var svp: String = String(e.get("visitor", ""))
			if _visitors_state.has(svp) and not _visitors_state[svp].get("arrived", false):
				_visitors_state[svp]["arrived"] = true
				_visitors_state[svp]["pos"] = String(e.get("at", _player_pos if kind == "spawn_visitor_at_bundle" else _visitors_state[svp].get("pos", _player_pos)))
				_log_line("→ %s arrives at %s" % [_visitors_def.get(svp, {}).get("name", svp), _visitors_state[svp]["pos"]])
		"close_threshold":
			_meta["closed:" + String(e.get("threshold", ""))] = _turn + int(e.get("turns", 1))
			_log_line("[color=#ff8060][i]%s closes for now.[/i][/color]" % String(e.get("threshold", "")).replace("_", " ").to_upper())
		_:
			_log_line("[i](unhandled effect: %s)[/i]" % kind)


# Composite connect_via evaluation — runs after every move + item
# pickup. For visitors with kind:"composite", checks every sub-cond
# in all_of[] and auto-connects when all are met. The stranger's
# rule is: took_item(cloth) AND stood_on(card_wall).
func _check_composite_connections() -> void:
	for vid in _visitors_def:
		var v: Dictionary = _visitors_def[vid]
		var st: Dictionary = _visitors_state.get(vid, {})
		if st.get("connected", false):
			continue
		# Hidden-until-trigger visitors don't connect via composite
		if v.get("hidden_until_arrived", false) and not st.get("arrived", false):
			continue
		var cv: Dictionary = v.get("connect_via", {})
		if String(cv.get("kind", "")) != "composite":
			continue
		var all_met: bool = true
		for sub: Dictionary in cv.get("all_of", []):
			if not _check_connect_subcondition(sub):
				all_met = false
				break
		if all_met:
			_connect_visitor(vid)


# connect_via kinds that fire on a card play: card_at_pos (play CARD
# at PLAYER_POS) and card_at_pos_on_arrival_turn (the same, on the
# turn they arrive). These were described in tooltips but never
# checked, so those visitors could not connect.
func _check_card_connects(cid: String) -> void:
	for vid in _visitors_def:
		var cv_v: Variant = (_visitors_def[vid] as Dictionary).get("connect_via", null)
		if not (cv_v is Dictionary):
			continue
		var cv: Dictionary = cv_v
		var kind: String = String(cv.get("kind", ""))
		if kind != "card_at_pos" and kind != "card_at_pos_on_arrival_turn":
			continue
		var st: Dictionary = _visitors_state.get(vid, {})
		if st.is_empty() or not st.get("arrived", false) or st.get("connected", false) or st.get("consumed", false):
			continue
		if String(cv.get("card", "")) != cid:
			continue
		var want_pos: String = String(cv.get("player_pos", ""))
		if want_pos != "" and want_pos != _player_pos:
			continue
		if kind == "card_at_pos_on_arrival_turn" and int(st.get("arrived_turn", -1)) != _turn:
			continue
		_connect_visitor(String(vid))


func _check_connect_subcondition(sub: Dictionary) -> bool:
	match String(sub.get("kind", "")):
		"took_item":
			return _inventory.has(sub.get("item", ""))
		"stood_on":
			return _places_visited.has(String(sub.get("pos", "")))
		"at_pos":
			return _player_pos == String(sub.get("pos", ""))
	return false


# ── Discard chooser ─────────────────────────────────────────────────
# Used by the "discard_hand" effect (e.g. Gravity's "Choose: Discard
# 2 Action cards"). Pops a modal letting the player CHOOSE which
# cards to lose instead of silently popping from the back.
func _prompt_contents_pick(pile_id: String) -> void:
	# REGISTER pile semantics: draw the top item (already shuffled),
	# show the player what it is + its flavor, offer KEEP or PUT BACK.
	# Put-back shuffles the pile so the next draw is uncertain.
	# This is the meaningful per-run choice — which contents you carry
	# defines the ending.
	var pile: Array = _pile_state.get(pile_id, [])
	if pile.is_empty():
		_log_line("[i]the register drawer is empty.[/i]")
		return
	var iid: String = String(pile[0])
	var item: Dictionary = _items_def.get(iid, {})
	var existing: Node = get_node_or_null("pane_modal_dim")
	if existing != null and is_instance_valid(existing):
		existing.queue_free()
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.82)
	dim.top_level = true
	dim.position = Vector2.ZERO
	dim.size = get_viewport_rect().size
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.z_index = 100
	dim.name = "pane_modal_dim"
	add_child(dim)
	var view: Vector2 = get_viewport_rect().size
	var pop := PanelContainer.new()
	pop.add_theme_stylebox_override("panel", _make_panel_style())
	pop.size = Vector2(min(view.x * 0.72, 760.0), min(view.y * 0.72, 540.0))
	pop.position = (view - pop.size) * 0.5
	pop.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.add_child(pop)
	var root := HBoxContainer.new()
	root.add_theme_constant_override("separation", 16)
	pop.add_child(root)
	# Art on the left
	var art_panel := PanelContainer.new()
	art_panel.add_theme_stylebox_override("panel", _make_panel_style())
	art_panel.custom_minimum_size = Vector2(260, 360)
	root.add_child(art_panel)
	var art_tex: Texture2D = _load_texture_silent(_art_path_item(iid))
	if art_tex:
		var img := TextureRect.new()
		img.texture = art_tex
		img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		img.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		img.size_flags_vertical = Control.SIZE_EXPAND_FILL
		art_panel.add_child(img)
	else:
		var ph := Label.new()
		ph.text = "(unpainted)"
		ph.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		ph.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		ph.add_theme_color_override("font_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.4))
		ph.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ph.size_flags_vertical = Control.SIZE_EXPAND_FILL
		art_panel.add_child(ph)
	# Text on the right
	var info := VBoxContainer.new()
	info.add_theme_constant_override("separation", 10)
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	root.add_child(info)
	var head := Label.new()
	head.text = "  The register drawer."
	head.add_theme_color_override("font_color", C_ACCENT)
	head.add_theme_font_size_override("font_size", 12)
	info.add_child(head)
	var title := Label.new()
	title.text = item.get("title", iid)
	title.add_theme_color_override("font_color", C_ACCENT)
	title.add_theme_font_size_override("font_size", 20)
	title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	info.add_child(title)
	var flavor := RichTextLabel.new()
	flavor.bbcode_enabled = true
	flavor.fit_content = true
	flavor.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	flavor.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	flavor.add_theme_color_override("default_color", C_TEXT)
	flavor.add_theme_font_size_override("normal_font_size", 12)
	flavor.text = "[i]" + String(item.get("flavor", "")) + "[/i]"
	info.add_child(flavor)
	var hint := RichTextLabel.new()
	hint.bbcode_enabled = true
	hint.fit_content = true
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hint.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hint.add_theme_color_override("default_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.7))
	hint.add_theme_font_size_override("normal_font_size", 12)
	hint.text = "[i]This is the contents of your bindle. KEEP it and the LEAP carries it — your ending will be shaped by what you carried. PUT BACK shuffles the drawer; next search draws something else.[/i]"
	info.add_child(hint)
	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	info.add_child(spacer)
	var actions := HBoxContainer.new()
	actions.add_theme_constant_override("separation", 10)
	info.add_child(actions)
	var putback := Button.new()
	putback.text = "Put it back"
	putback.add_theme_font_size_override("font_size", 13)
	putback.custom_minimum_size = Vector2(140, 36)
	putback.pressed.connect(func() -> void:
		pile.shuffle()
		_log_line("[i]you slide it back, slide the drawer back in. The register isn't done with you.[/i]")
		_close_pane_modal(dim))
	actions.add_child(putback)
	var spacer2 := Control.new()
	spacer2.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	actions.add_child(spacer2)
	var keep := Button.new()
	keep.text = "✦  Keep it  (+1 to bindle)"
	keep.add_theme_font_size_override("font_size", 14)
	keep.custom_minimum_size = Vector2(180, 36)
	keep.pressed.connect(func() -> void:
		pile.pop_front()
		_inventory.append(iid)
		_audio_sfx("item_pickup")
		_log_line("[color=#c8a268]✦ kept:[/color] [b]%s[/b]" % item.get("title", iid))
		var pf2: String = String(item.get("flavor", ""))
		if pf2 != "":
			_log_line("[color=#7c8398][i]   %s[/i][/color]" % pf2)
		_show_toast("Bindle contents: [b]%s[/b]" % item.get("title", iid), "#c8a268")
		_inertia = max(0, _inertia - 1)
		# Side effects from the contents (e.g. cassette spawns Anya)
		if item.has("side_effects"):
			_resolve_effects(item["side_effects"])
		_check_composite_connections()
		_close_pane_modal(dim)
		_render())
	actions.add_child(keep)


func _prompt_search_choice(pile_id: String, peek: int) -> void:
	# SEARCH ★★ — peek the top `peek` items in the pile, let the
	# player pick one. Un-chosen items stay in their original
	# positions in the pile (so the next search finds them).
	var pile: Array = _pile_state.get(pile_id, [])
	if pile.is_empty():
		_log_line("[i]nothing to look at[/i]")
		return
	# If fewer items than `peek`, just take the top.
	if pile.size() < 2:
		_take_top_item_at_pos()
		return
	var peek_n: int = min(peek, pile.size())
	var top_ids: Array = []
	for i in peek_n:
		top_ids.append(pile[i])
	var existing: Node = get_node_or_null("pane_modal_dim")
	if existing != null and is_instance_valid(existing):
		existing.queue_free()
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.80)
	dim.top_level = true
	dim.position = Vector2.ZERO
	dim.size = get_viewport_rect().size
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.z_index = 100
	dim.name = "pane_modal_dim"
	add_child(dim)
	var view: Vector2 = get_viewport_rect().size
	var pop := PanelContainer.new()
	pop.add_theme_stylebox_override("panel", _make_panel_style())
	pop.size = Vector2(min(view.x * 0.62, 640.0), min(view.y * 0.62, 460.0))
	pop.position = (view - pop.size) * 0.5
	pop.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.add_child(pop)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 10)
	pop.add_child(vb)
	var title := Label.new()
	title.text = "  ★★  Search — Look at top %d, take 1" % peek_n
	title.add_theme_color_override("font_color", C_ACCENT)
	title.add_theme_font_size_override("font_size", 16)
	vb.add_child(title)
	var hint := Label.new()
	hint.text = "  Whichever you don't take stays in the pile for next time."
	hint.add_theme_color_override("font_color", Color(0.85, 0.83, 0.78, 0.7))
	hint.add_theme_font_size_override("font_size", 12)
	vb.add_child(hint)
	vb.add_child(HSeparator.new())
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	vb.add_child(row)
	for i in top_ids.size():
		var iid: String = String(top_ids[i])
		var item: Dictionary = _items_def.get(iid, {})
		var tile := VBoxContainer.new()
		tile.add_theme_constant_override("separation", 4)
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(140, 140)
		var art: Texture2D = _load_texture_silent(_art_path_item(iid))
		if art:
			btn.icon = art
			btn.expand_icon = true
		btn.tooltip_text = "%s\n\n%s" % [item.get("title", iid), String(item.get("flavor", ""))]
		var idx: int = i
		btn.pressed.connect(func() -> void:
			# Remove the chosen index from the pile, add to inventory
			pile.remove_at(idx)
			_inventory.append(iid)
			_audio_sfx("item_pickup")
			_log_line("[color=#c8a268]✦ took:[/color] [b]%s[/b]" % item.get("title", iid))
			var fl: String = String(item.get("flavor", ""))
			if fl != "":
				_log_line("[color=#7c8398][i]   %s[/i][/color]" % fl)
			# on_pickup hooks + bindle toast + composite check
			var cat: String = item.get("category", "")
			if cat == "bindle_component" or cat == "bindle_contents":
				_show_toast("Picked up [b]%s[/b]" % item.get("title", iid), "#c8a268")
			if item.has("on_pickup"):
				_resolve_effects(item["on_pickup"])
			if cat == "bindle_component" or cat == "bindle_contents":
				_inertia = max(0, _inertia - 1)
			_check_composite_connections()
			_close_pane_modal(dim)
			_render())
		tile.add_child(btn)
		var lbl := Label.new()
		lbl.text = String(item.get("title", iid))
		lbl.add_theme_font_size_override("font_size", 12)
		lbl.add_theme_color_override("font_color", C_TEXT)
		lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		lbl.custom_minimum_size = Vector2(140, 30)
		tile.add_child(lbl)
		row.add_child(tile)


func _prompt_choose(options: Array) -> void:
	# Used by Gravity-card "choose" effects. Pops a modal with one
	# button per option; click an option to resolve its effects.
	if options.is_empty():
		return
	var existing: Node = get_node_or_null("pane_modal_dim")
	if existing != null and is_instance_valid(existing):
		existing.queue_free()
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.80)
	dim.top_level = true
	dim.position = Vector2.ZERO
	dim.size = get_viewport_rect().size
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.z_index = 100
	dim.name = "pane_modal_dim"
	add_child(dim)
	var view: Vector2 = get_viewport_rect().size
	var pop := PanelContainer.new()
	pop.add_theme_stylebox_override("panel", _make_panel_style())
	pop.size = Vector2(min(view.x * 0.55, 540.0), min(view.y * 0.55, 360.0))
	pop.position = (view - pop.size) * 0.5
	pop.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.add_child(pop)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 12)
	pop.add_child(vb)
	var title := Label.new()
	title.text = "  Choose one"
	title.add_theme_color_override("font_color", C_ACCENT)
	title.add_theme_font_size_override("font_size", 18)
	vb.add_child(title)
	var hint := Label.new()
	hint.text = "  The room is asking. There's no opt-out."
	hint.add_theme_color_override("font_color", Color(0.85, 0.83, 0.78, 0.7))
	hint.add_theme_font_size_override("font_size", 12)
	vb.add_child(hint)
	vb.add_child(HSeparator.new())
	for opt: Dictionary in options:
		var btn := Button.new()
		btn.text = String(opt.get("label", "(option)"))
		btn.add_theme_font_size_override("font_size", 13)
		btn.custom_minimum_size = Vector2(0, 40)
		btn.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		var opt_effects: Array = opt.get("effects", [])
		# An option that ends the run (sets a named loss) is drawn red,
		# so the cost is visible before the press, whatever its label says.
		if _effects_set_loss(opt_effects):
			btn.add_theme_color_override("font_color", Color(1.0, 0.45, 0.38))
			btn.add_theme_color_override("font_hover_color", Color(1.0, 0.55, 0.48))
			btn.tooltip_text = "Choosing this ends the run."
		elif options.find(opt) == 0:
			btn.set_meta("pad_default", true)
		btn.pressed.connect(func() -> void:
			_log_line("[color=#c8a268]→ chose:[/color] %s" % opt.get("label", ""))
			_close_pane_modal(dim)
			_resolve_effects(opt_effects)
			_render()
			_check_game_end())
		vb.add_child(btn)


func _effects_set_loss(effects: Array) -> bool:
	var lc: Dictionary = _setup.get("loss_conditions", {})
	for e in effects:
		if not (e is Dictionary):
			continue
		var ed: Dictionary = e
		if String(ed.get("kind", "")) == "set_flag" and lc.has(String(ed.get("key", ""))) \
				and bool(ed.get("value", true)) == bool(lc[String(ed.get("key", ""))]):
			return true
		for sub in ["then", "else"]:
			if ed.get(sub, null) is Array and _effects_set_loss(ed[sub]):
				return true
	return false


func _prompt_discard_cards(amount: int) -> void:
	if amount <= 0 or _hand_cards.is_empty():
		return
	# Auto-resolve if the hand is too small to choose from: discard
	# everything that's available. No modal, just a log line — the
	# player has no agency in that situation anyway.
	if _hand_cards.size() <= amount:
		var n_discarded: int = _hand_cards.size()
		var titles: PackedStringArray = []
		for cid: String in _hand_cards:
			titles.append(String(_action_cards.get(cid, {}).get("title", cid)))
		_log_line("[color=#ff8060]discarded all %d:[/color] %s" % [n_discarded, ", ".join(titles)])
		_hand_cards.clear()
		_render()
		return
	# Tear down any existing modal
	var existing: Node = get_node_or_null("pane_modal_dim")
	if existing != null and is_instance_valid(existing):
		existing.queue_free()
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.80)
	dim.top_level = true
	dim.position = Vector2.ZERO
	dim.size = get_viewport_rect().size
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.z_index = 100
	dim.name = "pane_modal_dim"
	add_child(dim)
	var view: Vector2 = get_viewport_rect().size
	var pop := PanelContainer.new()
	pop.add_theme_stylebox_override("panel", _make_panel_style())
	pop.size = Vector2(min(view.x * 0.70, 720.0), min(view.y * 0.72, 540.0))
	pop.position = (view - pop.size) * 0.5
	pop.mouse_filter = Control.MOUSE_FILTER_STOP
	dim.add_child(pop)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 8)
	pop.add_child(vb)
	var title := Label.new()
	title.text = "  Discard %d card%s from your hand" % [amount, "" if amount == 1 else "s"]
	title.add_theme_color_override("font_color", C_ACCENT)
	title.add_theme_font_size_override("font_size", 16)
	vb.add_child(title)
	var hint := RichTextLabel.new()
	hint.bbcode_enabled = true
	hint.fit_content = true
	hint.add_theme_color_override("default_color", C_TEXT)
	hint.add_theme_font_size_override("normal_font_size", 12)
	hint.text = "[i]Click cards to select. Click [b]Discard[/b] when you've picked %d.[/i]" % amount
	vb.add_child(hint)
	vb.add_child(HSeparator.new())
	var cards_box := HBoxContainer.new()
	cards_box.add_theme_constant_override("separation", 6)
	vb.add_child(cards_box)
	var selected_indices: Array = []   # indices into _hand_cards
	var confirm_btn := Button.new()
	confirm_btn.text = "Discard (0 / %d)" % amount
	confirm_btn.add_theme_font_size_override("font_size", 13)
	confirm_btn.disabled = true
	for i in _hand_cards.size():
		var cid: String = _hand_cards[i]
		var card: Dictionary = _action_cards.get(cid, {})
		var btn := Button.new()
		btn.text = card.get("title", cid)
		btn.add_theme_font_size_override("font_size", 12)
		btn.custom_minimum_size = Vector2(108, 80)
		btn.tooltip_text = String(card.get("flavor", ""))
		btn.toggle_mode = true
		var art: Texture2D = _load_texture_silent(_art_path_card(cid))
		if art == null:
			art = CARD_FACE.face(cid, card, _arcana_id)
		if art:
			btn.icon = art
			btn.expand_icon = true
			btn.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		var idx: int = i
		btn.toggled.connect(func(pressed: bool) -> void:
			if pressed:
				if selected_indices.size() >= amount:
					btn.button_pressed = false
					return
				selected_indices.append(idx)
			else:
				selected_indices.erase(idx)
			confirm_btn.text = "Discard (%d / %d)" % [selected_indices.size(), amount]
			confirm_btn.disabled = selected_indices.size() != amount)
		cards_box.add_child(btn)
	vb.add_child(HSeparator.new())
	var actions := HBoxContainer.new()
	actions.add_theme_constant_override("separation", 8)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	actions.add_child(spacer)
	confirm_btn.pressed.connect(func() -> void:
		# Remove the selected indices in descending order so earlier
		# indices stay valid
		var to_remove: Array = selected_indices.duplicate()
		to_remove.sort()
		to_remove.reverse()
		for i_v: int in to_remove:
			if i_v >= 0 and i_v < _hand_cards.size():
				_log_line("[color=#ff8060]discarded:[/color] %s" % _action_cards.get(_hand_cards[i_v], {}).get("title", _hand_cards[i_v]))
				_hand_cards.remove_at(i_v)
		_close_pane_modal(dim)
		_render())
	actions.add_child(confirm_btn)
	vb.add_child(actions)


# ── Helpers used by effects ─────────────────────────────────────────

func _threat_clear_hint(tdef: Dictionary) -> String:
	var cb: Dictionary = tdef.get("cleared_by", {})
	var card: String = String(cb.get("card", ""))
	if card == "":
		return "(no clear path)"
	var card_def: Dictionary = _action_cards.get(card, {})
	var ctitle: String = String(card_def.get("title", card.to_upper()))
	var radius: int = int(cb.get("clear_radius", 0))
	if radius > 0:
		return "Clear by playing %s here or on an adjacent space." % ctitle
	return "Clear by playing %s here." % ctitle


func _spawn_threat(def_id: String, pos_override: String = "") -> void:
	if def_id == "" or not _threats_def.has(def_id):
		return
	var tdef: Dictionary = _threats_def[def_id]
	# Resolve position: explicit override > spawn_at_visitor > default_pos
	var pos: String = pos_override
	if pos == "":
		var src_vid: String = String(tdef.get("spawn_at_visitor", ""))
		if src_vid != "" and _visitors_state.has(src_vid) and _visitors_state[src_vid].get("arrived", false):
			pos = String(_visitors_state[src_vid].get("pos", ""))
	if pos == "":
		pos = String(tdef.get("default_pos", ""))
	if pos == "":
		return
	# One-per-(def_id, pos): the room doesn't stack identical messes.
	# If the same threat would respawn on the same space, refresh its
	# countdown instead of stacking a second copy.
	for existing: Dictionary in _threats_active:
		if existing.get("def_id", "") == def_id and existing.get("pos", "") == pos:
			existing["ticks_remaining"] = int(tdef.get("max_ticks", 99))
			_log_line("[color=#ff8060][i]· the %s lingers on (%d turns).[/i][/color]" %
				[String(tdef.get("title", def_id)).to_lower(), int(existing["ticks_remaining"])])
			return
	var tid: String = "t%d" % _threats_next_serial
	_threats_next_serial += 1
	var ticks: int = int(tdef.get("max_ticks", 99))
	_threats_active.append({"id": tid, "def_id": def_id, "pos": pos, "ticks_remaining": ticks})
	var spawn_msg: String = String(tdef.get("spawn_message", ""))
	if spawn_msg != "":
		_log_line("[color=#ff8060]✕ %s[/color] [color=#7c8398][i]%s · %d turns until it fades on its own[/i][/color]" %
			[String(tdef.get("title", def_id)), spawn_msg, ticks])
	else:
		_log_line("[color=#ff8060]✕ %s[/color] [color=#7c8398][i](%d turns)[/i][/color]" %
			[String(tdef.get("title", def_id)), ticks])
	_show_toast("Threat · [b]%s[/b]" % String(tdef.get("title", def_id)), "#ff8060")
	# Direction: a new mess in the room earns a look — cut to where
	# it just appeared, hold, cut back. Refresh-in-place (above)
	# deliberately doesn't cut; the reader already knows that image.
	_insert_cut_to_space(pos, 1.5)


func _clear_threats_at(pos: String, card_id: String) -> bool:
	# Returns true if at least one threat was cleared. The threat's
	# `cleared_by.card` must match `card_id`, and `pos` must be at
	# (or within `clear_radius` of) the threat's space.
	if pos == "":
		return false
	var cleared_any: bool = false
	var remaining: Array = []
	for inst: Dictionary in _threats_active:
		var tdef: Dictionary = _threats_def.get(inst.get("def_id", ""), {})
		var cb: Dictionary = tdef.get("cleared_by", {})
		var need_card: String = String(cb.get("card", ""))
		if need_card != "" and need_card != card_id:
			remaining.append(inst)
			continue
		var radius: int = int(cb.get("clear_radius", 0))
		var tpos: String = String(inst.get("pos", ""))
		if not _within_radius(pos, tpos, radius):
			remaining.append(inst)
			continue
		# Cleared.
		var msg: String = String(tdef.get("cleared_message", ""))
		if msg != "":
			_log_line("[color=#7cffb0]✓ cleared:[/color] [b]%s[/b]  [color=#7c8398][i]%s[/i][/color]" %
				[String(tdef.get("title", "threat")), msg])
		else:
			_log_line("[color=#7cffb0]✓ cleared:[/color] [b]%s[/b]" % String(tdef.get("title", "threat")))
		cleared_any = true
	_threats_active = remaining
	return cleared_any


# True if `from` is `target` or within `radius` adjacency hops of it
# (radius 0 = exact match, radius 1 = adjacent).
func _within_radius(from: String, target: String, radius: int) -> bool:
	if from == target:
		return true
	if radius <= 0:
		return false
	var adj_map: Dictionary = _location.get("adjacency", {})
	var visited: Dictionary = {from: true}
	var frontier: Array = [from]
	for _hop in range(radius):
		var next_frontier: Array = []
		for s: String in frontier:
			for nbr: String in adj_map.get(s, []):
				if nbr == target:
					return true
				if not visited.has(nbr):
					visited[nbr] = true
					next_frontier.append(nbr)
		frontier = next_frontier
	return false


# Ongoing per-Upkeep tick — every active threat applies its
# `ongoing_per_upkeep` effects, then decrements its countdown.
# When the countdown hits 0 the threat expires harmlessly.
func _tick_threats_upkeep() -> void:
	if _threats_active.is_empty():
		return
	var survivors: Array = []
	for inst: Dictionary in _threats_active:
		var tdef: Dictionary = _threats_def.get(inst.get("def_id", ""), {})
		var fx: Array = tdef.get("ongoing_per_upkeep", [])
		if not fx.is_empty():
			_log_line("[color=#ff8060][i]· %s — %s[/i][/color]" %
				[String(tdef.get("title", "threat")).to_lower(), String(tdef.get("flavor", ""))])
			_resolve_effects(fx)
		# Decrement countdown
		var tr: int = int(inst.get("ticks_remaining", 99))
		tr -= 1
		if tr <= 0:
			var em: String = String(tdef.get("expired_message", ""))
			if em != "":
				_log_line("[color=#c8a268]· %s fades.[/color] [color=#7c8398][i]%s[/i][/color]" %
					[String(tdef.get("title", "threat")), em])
			else:
				_log_line("[color=#c8a268]· %s fades.[/color]" % String(tdef.get("title", "threat")))
		else:
			inst["ticks_remaining"] = tr
			survivors.append(inst)
	_threats_active = survivors


# Faith's mess follows her — if she's moved, the wet patch went with
# her. Called from _check_composite_connections and movement code.
func _update_following_threats() -> void:
	for inst: Dictionary in _threats_active:
		var tdef: Dictionary = _threats_def.get(inst.get("def_id", ""), {})
		var follow: String = String(tdef.get("follow_visitor", ""))
		if follow == "" or not _visitors_state.has(follow):
			continue
		var new_pos: String = String(_visitors_state[follow].get("pos", ""))
		if new_pos != "" and new_pos != inst.get("pos", ""):
			inst["pos"] = new_pos


func _connect_visitor(vid: String) -> void:
	if vid == "" or not _visitors_state.has(vid):
		return
	if _visitors_state[vid].get("connected", false):
		return
	# Conditional visitors (hidden_until_arrived = true) materialise
	# at the player's current space when they connect — e.g. Anya
	# appears next to John when BUNDLE assembles with cassette spine.
	var v_def: Dictionary = _visitors_def.get(vid, {})
	if v_def.get("hidden_until_arrived", false) and not _visitors_state[vid].get("arrived", false):
		_visitors_state[vid]["arrived"] = true
		_visitors_state[vid]["pos"] = _player_pos
	_visitors_state[vid]["connected"] = true
	_visitors_state[vid]["claimed_turn"] = -1
	_connections_made.append(vid)
	# Pomegranate Hour: a connection at the sit_with step with a cast/
	# crew visitor counts toward the cast_crew_sit_with win counter.
	# Subjects-of-the-art (kind: "subject") do NOT count — they
	# fulfill a different win condition (episodes advanced).
	var v_kind: String = String(v_def.get("kind", ""))
	if v_kind == "cast_crew":
		_cast_crew_sit_with_count += 1
	elif v_kind == "subject":
		# Subjects' final lock step advances their bound episode-space
		# up one state on the ladder. The episode advances because the
		# subject was witnessed all the way through.
		var bound: String = String(v_def.get("bound_to_episode", ""))
		if bound != "":
			var new_state: String = advance_episode(bound)
			if new_state != "":
				_log_line("[color=#c8a268][i]Episode advances — %s is now %s.[/i][/color]" % [bound, new_state])
	_audio_sfx("visitor_connect")
	var v: Dictionary = _visitors_def[vid]
	var name_s: String = v.get("name", vid)
	# Headline
	_log_line("")
	_log_line("[color=#7cffb0]✓  You connect with %s.[/color]" % name_s)
	# Lore beat — the visitor's defining truth
	if v.has("lore_text"):
		_log_line("[color=#c8a268][i]%s[/i][/color]" % v["lore_text"])
	# Per-visitor narrative follow-up — the small moment between you
	# and them that the connection actually IS, not just its result.
	var beat: String = _connection_beat(vid)
	if beat != "":
		_log_line("[color=#7c8398]%s[/color]" % beat)
	# Progress note
	var total: int = _connections_made.size()
	var needed: int = int((_setup.get("win_conditions", {}) as Dictionary).get("require_visitors_connected_min", 3))
	_log_line("[color=#7c8398][i]Connections: %d / %d toward the leap.[/i][/color]" % [total, needed])
	_log_line("")
	_celebrate_connection(vid, name_s, total, needed)
	if v.has("lore_token"):
		_collect_lore_token(v["lore_token"])


# Round 5: the connection beat — the visitor's face, their name and
# one warm word, centred for ~1.5 s (any press skips it). Replaces the
# small toast so a connection reads as the high point of a turn.
const _CELEBRATION_SCRIPT := preload("res://scenes/games/GauntletCelebration.gd")
func _celebrate_connection(vid: String, name_s: String, total: int, needed: int) -> void:
	if not bool(_FPC_SCRIPT.hud_visible):
		return   # F4: a clean picture
	var old: Node = get_node_or_null("connect_celebration")
	if old != null:
		old.queue_free()
		old.name = "connect_celebration_old"
	var face: Texture2D = _fp_cast_faces.get(vid, null)
	if face == null:
		face = _visitor_face_texture(vid)
	var sub: String = "connected"
	if not (_setup.get("win_conditions", {}) as Dictionary).has("require_visitors_connected_min"):
		needed = 0
	if needed > 0:
		sub = "connected  ·  %d of %d" % [total, needed] if total < needed else "connected  ·  %d of %d · enough" % [total, needed]
	var cel: Control = _CELEBRATION_SCRIPT.new()
	add_child(cel)
	cel.add_to_group("ui")
	cel.setup(face, name_s, sub, Color(1.0, 0.80, 0.48))


# Per-visitor narrative beat that fires on connection. Each one is
# the quiet seconds AFTER the connect — what the room does, what
# they say, what John notices. Keep these to one or two sentences
# so the log doesn't bog down.
func _connection_beat(vid: String) -> String:
	match vid:
		"frasier":
			return "Frasier sets his notebook on the counter and turns it toward you. The handwriting is yours, except where it isn't. He nods, like you've finally caught up to him."
		"stranger":
			return "The Booth-Six Stranger lowers the glowing page and holds it open with one finger. Whatever you're supposed to read is there, in your hand, in 1987, in their hand, now."
		"faith":
			return "Faith presses the length of her body against your shin and stays there. Whatever you do next, she's coming."
		"dawn_cook":
			return "The Dawn Cook ties on the apron you've been wearing for eleven years. They don't look at you. You don't have to look at them. The counter is taken care of."
		"bbs_caller":
			return "The terminal scrolls a clean line of green text:  WE SEE YOU. RETURN AT YOUR DISCRETION.  The cursor blinks twice and waits."
		"anya_recording":
			return "The cassette spins one full reel. A woman's voice you almost remember says your name, dated the year before you started here."
	return ""


func _collect_lore_token(token: String) -> void:
	if token == "" or token in _lore_tokens_collected:
		return
	_lore_tokens_collected.append(token)
	_log_line("[color=#ffd07a]✦ lore token: %s[/color]" % token)
	_audio_sfx("lore_token")
	_show_toast("Lore token gained — [b]%s[/b]" % token.replace("_", " "), "#ffd07a")


func _take_top_item_at_pos() -> void:
	var pile_id := _pile_at_pos(_player_pos)
	if pile_id == "" or _pile_state.get(pile_id, []).is_empty():
		_log_line("[i]nothing to take here[/i]")
		return
	# Contents pile (REGISTER) — draw-one-keep-or-putback. Don't
	# auto-take; show a chooser so the player commits or shuffles.
	var p_def: Dictionary = _piles_def.get(pile_id, {})
	if p_def.get("draw_one_keep_or_putback", false):
		_prompt_contents_pick(pile_id)
		return
	# Order window — only ready orders are pickable. Pending orders
	# (just spawned, bell not yet rung) stay in the pile, dim.
	var item_id: String = ""
	if pile_id == "order_window":
		for iid: String in _pile_state[pile_id]:
			if not _order_pending.get(iid, false):
				item_id = iid
				break
		if item_id == "":
			_log_line("[i]the orders here are still pending — the cook hasn't rung the bell yet.[/i]")
			return
		_pile_state[pile_id].erase(item_id)
		_order_pending.erase(item_id)
	else:
		item_id = _pile_state[pile_id].pop_front()
	var items_dict := _items_def
	var item: Dictionary = items_dict.get(item_id, {})
	# Reusable pile items (e.g. jukebox tracks): trigger their on-use
	# effects immediately and cycle the entry to the bottom of the pile
	# instead of putting them into inventory.
	if item.get("reusable", false):
		_audio_sfx("item_pickup")
		_log_line("[color=#c8a268]selected: %s[/color]" % item.get("title", item_id))
		if item.has("effects_on_use"):
			_resolve_effects(item["effects_on_use"])
		_pile_state[pile_id].append(item_id)
		return
	_inventory.append(item_id)
	_audio_sfx("item_pickup")
	_log_line("[color=#c8a268]✦ picked up:[/color] [b]%s[/b]" % item.get("title", item_id))
	var pf: String = String(item.get("flavor", ""))
	if pf != "":
		_log_line("[color=#7c8398][i]   %s[/i][/color]" % pf)
	var cat: String = item.get("category", "")
	if cat == "bindle_component" or cat == "bindle_contents":
		_show_toast("Picked up [b]%s[/b]" % item.get("title", item_id), "#c8a268")
	# Big art popup — feels like drawing a card in a board game. Shows
	# the item's full title, flavor, and category. Click outside / Esc
	# to dismiss.
	var item_body: String = ""
	if cat != "":
		var cat_label: String = ""
		match cat:
			"bindle_component": cat_label = "Bindle component"
			"bindle_contents":  cat_label = "Bindle contents"
			"consumable":       cat_label = "Consumable"
			"passive":          cat_label = "Passive"
			"order":            cat_label = "Order ticket"
			"order_togo":       cat_label = "TO-GO order"
			"jukebox_track":    cat_label = "Jukebox B-side"
			_:                  cat_label = cat
		item_body = "[b]%s[/b]" % cat_label
	_show_drawn_card_popup(_art_path_item(item_id), item.get("title", item_id), pf, item_body, "#c8a268")
	# on_pickup hooks
	if item.has("on_pickup"):
		_resolve_effects(item["on_pickup"])
	# Composite connection conditions sometimes depend on items
	_check_composite_connections()
	# Lose inertia per Bindle component
	if item.get("category", "") == "bindle_component" or item.get("category", "") == "bindle_contents":
		_inertia = max(0, _inertia - 1)


func _move_player_toward_nearest_threshold(spaces: int) -> void:
	# Simple BFS: find shortest path to nearest threshold, take first step.
	var adj: Dictionary = _location.get("adjacency", {})
	# Find threshold ids
	var thresholds: Array = []
	for s: Dictionary in _location.get("spaces", []):
		if s.get("kind", "") == "threshold":
			var tid: String = s.get("id", "")
			# Skip hidden thresholds
			if tid == "precipice_door" and not _flags.get("precipice_revealed", false):
				continue
			thresholds.append(tid)
	if thresholds.is_empty():
		return
	# BFS from player_pos
	var queue: Array = [_player_pos]
	var prev: Dictionary = {_player_pos: ""}
	while not queue.is_empty():
		var cur: String = queue.pop_front()
		if cur in thresholds:
			# Walk back to find first step
			var path: Array = []
			var n: String = cur
			while n != "":
				path.append(n)
				n = prev.get(n, "")
			path.reverse()
			# path[0] is player_pos; advance up to `spaces` steps
			var step: int = min(spaces, path.size() - 1)
			if step > 0:
				_player_pos = path[step]
				_log_line("[i]stepped toward → %s[/i]" % _player_pos)
			return
		for nbr: String in adj.get(cur, []):
			if not prev.has(nbr):
				prev[nbr] = cur
				queue.append(nbr)


func _advance_next_visitor(by: int) -> void:
	# Find earliest unarrived scheduled visitor, drop arrival turn
	var earliest_vid := ""
	var earliest_turn: int = 99
	for vid in _visitors_state:
		var st: Dictionary = _visitors_state[vid]
		if not st.get("arrived", false) and st.has("scheduled_turn"):
			if int(st["scheduled_turn"]) < earliest_turn:
				earliest_turn = int(st["scheduled_turn"])
				earliest_vid = vid
	if earliest_vid != "":
		_visitors_state[earliest_vid]["scheduled_turn"] = max(_turn, earliest_turn - by)


# ── Framework card resolution (Threshold Roll) ──────────────────────

func _resolve_framework_card(card: Dictionary) -> void:
	# Roll Threshold dice. Number of dice = base + modifiers.
	# Base: 2. Modifier: lower inertia → more dice (low inertia is good).
	var n_dice: int = 2
	if _inertia >= 7:
		n_dice = max(1, n_dice - 1)
	# FOCUS buff (consumed)
	if _next_roll_bonus_dice > 0:
		n_dice += _next_roll_bonus_dice
		_log_line("[color=#7cffb0][i]focus: +%d dice[/i][/color]" % _next_roll_bonus_dice)
		_next_roll_bonus_dice = 0
	# CLOSE CALL buff (consumed)
	var roll: Dictionary = {}
	var cc_mode: String = _next_roll_close_call
	_next_roll_close_call = ""
	if cc_mode == "extra_die":
		n_dice += 1
		_log_line("[color=#7cffb0][i]close call: +1 die[/i][/color]")
	if cc_mode == "double_take_best":
		var r_a: Dictionary = _roll_arcana_dice(n_dice)
		var r_b: Dictionary = _roll_arcana_dice(n_dice)
		# Take whichever result is higher (ss > s > fail)
		var rank := {"ss": 2, "s": 1, "fail": 0}
		if int(rank.get(r_a["result"], 0)) >= int(rank.get(r_b["result"], 0)):
			roll = r_a
		else:
			roll = r_b
		_log_line("[color=#7cffb0][i]close call: rolled twice, took best[/i][/color]")
	else:
		roll = _roll_arcana_dice(n_dice)
	var result: String = roll["result"]
	var line: String = roll["line"]
	_log_line("[i]threshold roll: %s → %s[/i]" % [line, result])
	# Surface the roll where the player is looking — the log line
	# alone was easy to miss. Symbols + outcome, colored by result.
	match result:
		"ss":
			_show_toast("threshold roll  %s  →  [b]★★ double success[/b]" % line, "#7cffb0")
		"s":
			_show_toast("threshold roll  %s  →  [b]★ success[/b]" % line, "#7cffb0")
		_:
			_show_toast("threshold roll  %s  →  [b]✕ failure[/b]" % line, "#ff8060")
	# Apply outcome — log flavor AND apply mechanical effect.
	match result:
		"ss":
			_log_line("★★ " + card.get("double_success", ""))
		"s":
			_log_line("★  " + card.get("single_success", ""))
		"fail":
			_log_line("✕  " + card.get("failure", ""))
	_apply_framework_card_mechanic(card.get("id", ""), result)


# Maps framework-card id × result into actual state changes. Was
# missing in the first cut — framework cards logged flavor but
# didn't move/heal/search. User noticed: "the player should be
# able to play the cards they chose in the order they wanted, right,
# it seems to do it automatically?" → because nothing visibly
# happened from a click, the player couldn't tell their action
# landed.
func _apply_framework_card_mechanic(cid: String, result: String) -> void:
	match cid:
		"walk":
			match result:
				"ss":   _prompt_pick_destination(2, "walked")
				"s":    _prompt_pick_destination(1, "walked")
				"fail":
					_prompt_pick_destination(1, "stumbled toward")
					_time = max(0, _time - 1)
		"sprint":
			match result:
				"ss":   _prompt_pick_destination(3, "sprinted")
				"s":
					_prompt_pick_destination(2, "sprinted")
					_time = max(0, _time - 1)
				"fail":
					_prompt_pick_destination(1, "sprinted poorly")
					_time = max(0, _time - 2)
		"search":
			# At a search space, take the top item.
			var pile_id := _pile_at_pos(_player_pos)
			if pile_id == "":
				_log_line("[i]no search pile at %s[/i]" % _player_pos)
				return
			match result:
				"ss":
					# "Look at top 2, take 1." Peek both, player
					# chooses; the un-chosen one stays on top of the
					# pile for the next search.
					_prompt_search_choice(pile_id, 2)
				"s":
					_take_top_item_at_pos()
				"fail":
					_log_line("[i]nothing useful in reach.[/i]")
		"short_rest":
			match result:
				"ss":   _sanity = min(_sanity_max, _sanity + 2)
				"s":    _sanity = min(_sanity_max, _sanity + 1)
				"fail": pass
		"long_rest":
			match result:
				"ss":   _sanity = min(_sanity_max, _sanity + 3)
				"s":    _sanity = min(_sanity_max, _sanity + 2)
				"fail":
					_sanity = min(_sanity_max, _sanity + 1)
					_time = max(0, _time - 1)
		"focus":
			# Bonus dice on the NEXT framework card's roll, plus a Time
			# bump on ★★. Reduces Threshold roll cost = makes the next
			# roll more reliable (more dice = better odds of success).
			match result:
				"ss":
					_next_roll_bonus_dice = 2
					_time += 1
					_log_line("[color=#7cffb0]✦ FOCUS: +2 dice on next roll, +1 Time[/color]")
				"s":
					_next_roll_bonus_dice = 1
					_log_line("[color=#7cffb0]✦ FOCUS: +1 die on next roll[/color]")
				"fail":
					pass
		"distraction":
			match result:
				"ss":
					_pop_top_gravity_card()
					_prompt_pick_destination(1, "moved")
				"s":
					_pop_top_gravity_card()
				"fail":
					_inertia = min(_inertia_cap(), _inertia + 1)
		"guard":
			# Sets a flag that next Gravity-card Inertia tick is ignored.
			if result == "ss" or result == "s":
				_flags["guard_ignore_next_gravity_inertia"] = true
				if result == "ss":
					_prompt_pick_destination(1, "moved on guard")
		"close_call":
			# CLOSE CALL ★★: next framework card rolls twice, takes
			# the better result. ★: next framework card gets +1 die.
			# ✕: no effect. (Buff state consumed in _resolve_framework_card.)
			match result:
				"ss":
					_next_roll_close_call = "double_take_best"
					_log_line("[color=#7cffb0]✦ CLOSE CALL: next roll will double + take best[/color]")
				"s":
					_next_roll_close_call = "extra_die"
					_log_line("[color=#7cffb0]✦ CLOSE CALL: next roll gets +1 die[/color]")
				"fail":
					pass
		"spend_it":
			_time += 1
			_log_line("[color=#7cffb0]✦ SPEND IT: +1 Time[/color]  (Time → %d)" % _time)
		"improvise":
			# IMPROVISE ★★: replay the last-played card's effects.
			# ★: replay only its mechanical outcome at this roll.
			# ✕: +1 Inertia (the room notices you're spinning).
			if _last_played_cid == "":
				_log_line("[i]nothing to improvise — no card played yet this turn[/i]")
			else:
				var last_card: Dictionary = _action_cards.get(_last_played_cid, {})
				var lname: String = last_card.get("title", _last_played_cid)
				match result:
					"ss":
						_log_line("[color=#7cffb0]✦ IMPROVISE: replaying [b]%s[/b][/color]" % lname)
						_resolve_effects(last_card.get("effects", []))
						# Framework re-resolve too (skips re-rolling
						# infinitely by short-circuiting the improvise
						# itself: only replay if last wasn't improvise)
						if _last_played_cid != "improvise" and last_card.has("double_success"):
							_apply_framework_card_mechanic(_last_played_cid, "s")
					"s":
						_log_line("[color=#7cffb0]✦ IMPROVISE: shadow of [b]%s[/b][/color]" % lname)
						if last_card.has("double_success"):
							_apply_framework_card_mechanic(_last_played_cid, "s")
					"fail":
						_inertia = min(_inertia_cap(), _inertia + 1)


func _pop_top_gravity_card() -> void:
	if _gravity_draw_pile.is_empty():
		return
	var cid: String = _gravity_draw_pile.pop_back()
	_gravity_discard_pile.append(cid)
	_log_line("[i]cancelled next Gravity card: %s[/i]" % cid)


func _roll_arcana_dice(n: int) -> Dictionary:
	# Pull faces from _die
	var faces: Array = _die.get("die", {}).get("faces", [])
	if faces.is_empty():
		return {"result": "fail", "line": "(no die data)"}
	var n_ss := 0
	var n_s := 0
	var n_fail := 0
	var parts: PackedStringArray = []
	for i in n:
		var face: Dictionary = faces[randi() % faces.size()]
		var r: String = face.get("result", "fail")
		# Wild face — DOG counts as ★ if faith adjacent
		if r == "wild":
			var faith_st: Dictionary = _visitors_state.get("faith", {})
			if faith_st.get("pos", "") == _player_pos:
				r = "s"
			else:
				r = "fail"
		parts.append(String(face.get("symbol", "?")))
		match r:
			"ss": n_ss += 1
			"s":  n_s  += 1
			_:    n_fail += 1
	var result: String = "fail"
	if n_ss > 0:
		result = "ss"
	elif n_s > 0:
		result = "s"
	return {"result": result, "line": " ".join(parts)}


# ── Phase advance + Shadow/Drift/Upkeep ─────────────────────────────

func _on_advance() -> void:
	if _game_over:
		return
	# Autosave at the END of each phase before transitioning. The
	# save then captures the state the player would resume into
	# (i.e., the start of the next phase). Cheap — single small JSON
	# blob.
	_write_gauntlet_save()
	match _phase:
		Phase.ACTION:
			_phase = Phase.PLANNING
			_show_phase_banner("PLANNING — buy cards · Time refreshes")
			_phase_planning()
		Phase.PLANNING:
			_phase = Phase.SHADOW
			_show_phase_banner("SHADOW — the room takes its turn")
			_phase_shadow()
		Phase.SHADOW:
			_phase = Phase.DRIFT
			_show_phase_banner("DRIFT — visitors drift toward attractors")
			_phase_drift()
		Phase.DRIFT:
			_phase = Phase.UPKEEP
			_show_phase_banner("UPKEEP — cleanup")
			_phase_upkeep()
		Phase.UPKEEP:
			_phase = Phase.ACTION
			_show_phase_banner("──  TURN %d  ── ACTION" % (_turn + 1))
			_phase_action()
	_render()
	_maybe_schedule_auto_advance()


# DRIFT and UPKEEP are decision-free — after their resolution +
# banner beat, auto-advance through the same path as the Advance
# button. SHADOW stays manual (the player should read the Gravity
# card). The serial guards against double-advance: a click during
# the timer runs _on_advance itself, which schedules a NEW timer
# (bumping the serial) and invalidates the pending one.
var _auto_advance_serial: int = 0

func _maybe_schedule_auto_advance() -> void:
	if _game_over:
		return
	if _phase == Phase.SHADOW:
		_schedule_shadow_auto_advance()
		return
	if _phase != Phase.DRIFT and _phase != Phase.UPKEEP:
		return
	_auto_advance_serial += 1
	var my_serial: int = _auto_advance_serial
	var phase_at_schedule: int = int(_phase)
	NodeDelay.after(self, 0.9, func() -> void:
		if _game_over or not is_inside_tree():
			return
		if my_serial != _auto_advance_serial:
			return   # a newer schedule (or a manual click) superseded this one
		if int(_phase) != phase_at_schedule:
			return   # the player already advanced during the beat
		_on_advance())


# Round 5 (flow): SHADOW moves on by itself once the Gravity card has
# been on screen ~2.5 s — unless the card asked a question (a chooser
# or a destination picker), which always waits for the answer and then
# moves on a beat later. The drawn-card view is closed on the way. A
# click or E during the wait runs _on_advance itself (the serial and
# the phase check retire this timer); the harness's `until action`
# ends phases faster than the timer and is unaffected.
func _schedule_shadow_auto_advance(delay: float = 2.5) -> void:
	_auto_advance_serial += 1
	var my_serial: int = _auto_advance_serial
	NodeDelay.after(self, delay, func() -> void:
		if _game_over or not is_inside_tree():
			return
		if my_serial != _auto_advance_serial or _phase != Phase.SHADOW:
			return
		if _shadow_choice_open():
			_schedule_shadow_auto_advance(0.6)   # wait for the answer
			return
		var dm: Node = get_node_or_null("drawn_card_modal")
		if dm != null and is_instance_valid(dm) and not dm.is_queued_for_deletion():
			dm.name = "drawn_card_closing"
			var tw := create_tween()
			tw.tween_property(dm, "modulate:a", 0.0, 0.2)
			tw.tween_callback(dm.queue_free)
		_on_advance())


func _shadow_choice_open() -> bool:
	if get_node_or_null("pane_modal_dim") != null:
		return true
	for ch in get_children():
		if ch is PopupMenu and (ch as PopupMenu).visible and not ch.is_queued_for_deletion():
			return true
	return false


# Phase transition banner — slides in from the top center, fades out
# after 1.4s. Gives the player a clear "we just moved phases" beat
# without forcing them to read the small phase label.
var _phase_banner_node: Control = null


func _show_phase_banner(text: String) -> void:
	if not bool(_FPC_SCRIPT.hud_visible):
		return
	# Phases can pass in one click (SHADOW → DRIFT → UPKEEP → ACTION);
	# show only the newest banner instead of stacking them half-faded.
	if _phase_banner_node != null and is_instance_valid(_phase_banner_node):
		_phase_banner_node.queue_free()
	var view: Vector2 = get_viewport_rect().size
	var pop := PanelContainer.new()
	_phase_banner_node = pop
	pop.add_theme_stylebox_override("panel", _make_panel_style())
	pop.z_index = 90   # below modals (100) but above everything else
	pop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(pop)
	var lbl := Label.new()
	lbl.text = "  " + text + "  "
	lbl.add_theme_color_override("font_color", C_ACCENT)
	lbl.add_theme_font_size_override("font_size", 16)
	pop.add_child(lbl)
	await get_tree().process_frame
	if not is_instance_valid(pop) or pop.is_queued_for_deletion():
		return
	pop.position = Vector2((view.x - pop.size.x) * 0.5, 50.0)
	pop.modulate = Color(1, 1, 1, 0)
	var t := create_tween()
	t.tween_property(pop, "modulate:a", 1.0, 0.16).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	t.tween_interval(1.2)
	t.tween_property(pop, "modulate:a", 0.0, 0.35).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	t.tween_callback(pop.queue_free)


func _phase_action() -> void:
	# Start of new turn — increment, reset played-this-turn
	_turn += 1
	_played_this_turn.clear()
	_tick_scenario_deadlines()
	_check_game_end()
	if _game_over:
		return
	# Reset per-turn Gravity modifiers + framework-card buffs
	_this_turn_cost_bump_min = 99
	_this_turn_cost_bump_amt = 0
	for cpk in _meta.keys():
		if String(cpk).begins_with("cost_plus:"):
			_meta.erase(cpk)
	_next_roll_bonus_dice = 0
	_next_roll_close_call = ""
	_last_played_cid = ""
	# Per-scenario baseline inertia tick (per-turn). Default 1.
	# Setup JSON's starting_state.inertia_per_turn overrides.
	# _room_attention adds an extra +1 per gravity-deck recycle.
	var tick: int = int((_setup.get("starting_state", {}) as Dictionary).get("inertia_per_turn", 1))
	tick += _room_attention
	if tick > 0:
		_inertia = min(_inertia_cap(), _inertia + tick)
	# Magician arcana: stagnation ticks per turn the same way
	# inertia does. Triggers loss at stagnation_max (default 12).
	if _stagnation_per_turn > 0:
		_stagnation += _stagnation_per_turn
		var s_max: int = int(_setup.get("loss_conditions", {}).get("stagnation_max", 12))
		if _stagnation >= s_max:
			_log_line("[color=#ff5040][b]Stagnation at max. %s[/b][/color]" % _pressure_max_line("stagnation_thresholds", s_max, "The work stops."))
			_trigger_loss("stagnation_max")
			return
	# Active demons tick down their durations.
	for did in _active_demons.keys():
		var left: int = int(_active_demons[did]) - 1
		if left <= 0:
			_active_demons.erase(did)
		else:
			_active_demons[did] = left
	# Patience freeze counter ticks down by 1 each upkeep.
	if _patience_frozen_turns > 0:
		_patience_frozen_turns -= 1
	# Patched-space pairs tick down + expire.
	var still_patched: Array = []
	for p in _patched_pairs:
		var pd: Dictionary = p
		var left_t: int = int(pd.get("turns", 0)) - 1
		if left_t > 0:
			pd["turns"] = left_t
			still_patched.append(pd)
		else:
			_log_line("[i]· patch %s ↔ %s released.[/i]" %
				[String(pd.get("a","?")).to_upper(), String(pd.get("b","?")).to_upper()])
	_patched_pairs = still_patched
	# BLOW OUT — the river-takes-the-bank loss trigger. Scenario
	# declares `river_takes_the_bank_after_turn: N`. From turn N+1
	# onward, if the cake hasn't been lit, the river caves the
	# bank and the run ends.
	var river_trigger: int = int(_setup.get("loss_conditions", {}).get("river_takes_the_bank_after_turn", 0))
	if river_trigger > 0 and _turn > river_trigger and not _flags.get("cake_lit", false):
		_log_line("\n[color=#ff5040][b]The river takes the bank.[/b][/color]")
		_log_line("[color=#7c8398][i]a sound like a building giving up. you don't get the candles lit. the room ends with the water in it.[/i][/color]")
		_trigger_loss("river_takes_the_bank")
		return
	# Time-of-day deadline. Each scenario's setup may declare
	# `max_turns`; on turn N+1 the shift ends and the engine forces
	# a win-check. THE LEAP: 14 turns by default. RUSH: 10. EVENING: 12.
	var max_turns: int = int(_setup.get("max_turns", 14))
	if _turn > max_turns:
		_log_line("\n[color=#ff8060][b]── the shift is over ──[/b][/color]")
		_force_end_of_shift_check()
		return
	_log_line("\n[color=#c8a268][b]── turn %d / %d ──[/b][/color]" % [_turn, max_turns])
	# Visitor arrivals scheduled for this turn
	var arrivals_this_turn: Array = []
	for vid in _visitors_state:
		var st: Dictionary = _visitors_state[vid]
		# A visitor the room consumed is gone for the night. They keep
		# their old scheduled_turn and lose `arrived`, so before this
		# guard they walked back in every Upkeep after, each time with
		# a fresh arrival popup (2026-12-20 play-test).
		if st.get("consumed", false):
			continue
		if not st.get("arrived", false) and st.has("scheduled_turn"):
			if int(st["scheduled_turn"]) <= _turn:
				st["arrived"] = true
				st["arrived_turn"] = _turn
				st["pos"] = st.get("arrival_pos", "counter")
				var name_s: String = _visitors_def.get(vid, {}).get("name", vid)
				_log_line("[i]→ %s arrives at %s[/i]" % [name_s, st["pos"]])
				arrivals_this_turn.append(vid)
	# Pop a modal for each arrival so the player sees their face. The
	# popup is z=110 (above the gauntlet UI), dismissible via the
	# Acknowledge button, Esc, or clicking outside. If multiple
	# visitors arrive in the same turn, queue them so each shows in
	# turn — _show_visitor_arrival_popup tears down its predecessor.
	for vid in arrivals_this_turn:
		_visitor_arrival_queue.append(vid)
	call_deferred("_show_next_visitor_arrival")


# TO-GO auto-deliver — when the player walks to the order's
# deliver_to_pos with the order in inventory, the order fires its
# reward and is consumed. Called from _on_space_clicked and
# _prompt_pick_destination after the position updates.
func _check_togo_deliveries() -> void:
	if _inventory.is_empty():
		return
	for iid: String in _inventory.duplicate():
		var idef: Dictionary = _items_def.get(iid, {})
		var to_pos: String = String(idef.get("deliver_to_pos", ""))
		if to_pos == "":
			continue
		if to_pos != _player_pos:
			continue
		var ititle: String = String(idef.get("title", iid))
		_inventory.erase(iid)
		_audio_sfx("item_pickup")
		_log_line("[color=#7cffb0]✦ delivered:[/color] [b]%s[/b]" % ititle)
		_log_line("[color=#7c8398][i]   A figure steps out of an idling truck and takes the paper bag. They tip their hat. The truck pulls away.[/i][/color]")
		var reward: Dictionary = idef.get("deliver_reward", {})
		if reward.has("gain_time"):
			_time += int(reward["gain_time"])
		if reward.has("lose_inertia"):
			_inertia = max(0, _inertia - int(reward["lose_inertia"]))
		if reward.has("lore_token"):
			_collect_lore_token(String(reward["lore_token"]))
		# Counts toward the lunch/evening "orders delivered" win
		# threshold, same as a dine-in deliver.
		_flags["orders_delivered"] = int(_flags.get("orders_delivered", 0)) + 1
		_show_toast("Delivered [b]%s[/b]" % ititle, "#7cffb0")


func _phase_planning() -> void:
	# Free reset of starters back into hand if they were played
	for cid: String in _action_cards.keys():
		var card: Dictionary = _action_cards[cid]
		if cid in BASIC_RESTING:
			continue   # basic cards follow the rest rule below
		if card.get("starter", false) and not (cid in _hand_cards):
			_hand_cards.append(cid)
	# A basic card played last turn or earlier comes back; one played
	# this turn rests through the next.
	for bcid: String in _basic_played_on.keys():
		if int(_basic_played_on[bcid]) < _turn and not (bcid in _hand_cards):
			_hand_cards.append(bcid)
			_basic_played_on.erase(bcid)
			_log_line("[color=#7c8398][i]· %s is back in your hand.[/i][/color]" % String(_action_cards.get(bcid, {}).get("title", bcid)))
	# THE LEAP economy: time REFRESHES each turn — leftover Time
	# does not carry. The tightness is the point; the 24-hour diner
	# of the soul doesn't bank minutes for you. Modifiers and
	# special effects can still set _next_time_reset for a specific
	# turn (e.g. THE CLOCK HOLDS → 5).
	_time = _next_time_reset
	_next_time_reset = int((_setup.get("starting_state", {}) as Dictionary).get("time_per_turn", 6))
	# If the Bindle has been assembled but LEAP isn't in hand yet,
	# add it now. (LEAP is awarded by BUNDLE, never purchased.)
	if _bindle_assembled and not ("leap" in _hand_cards):
		_hand_cards.append("leap")
		_log_line("[color=#ffd07a][b]LEAP added to your hand.[/b][/color]")
	_log_line("[color=#c8a268][i]Time back to %d · buy from the TABLEAU, then End Planning →[/i][/color]" % _time)


func _phase_shadow() -> void:
	var cid: String = _draw_gravity_card()
	if cid == "":
		_log_line("[i]gravity deck empty — the room has run out of new ways to press on you.[/i]")
		return
	# Magician's BURN card sets _next_gravity_canceled; consume it
	# here so the card is drawn (discarded) but resolves no effects.
	if _next_gravity_canceled:
		_next_gravity_canceled = false
		var card_c: Dictionary = _find_gravity_card(cid)
		_log_line("[color=#7cffb0]✓ canceled by BURN:[/color] [b]%s[/b]" % card_c.get("title", cid))
		return
	_audio_sfx("gravity_draw")
	var card: Dictionary = _find_gravity_card(cid)
	_gravity_last_drawn = card
	_log_line("[color=#ff8060][b]GRAVITY:[/b] %s[/color]" % card.get("title", cid))
	_log_line("[i]%s[/i]" % card.get("flavor", ""))
	_render_gravity_summary()
	# Big art popup — gives the destiny card cinematic weight before
	# its effects resolve onto the player.
	var grav_body: String = ""
	var g_effs: Array = card.get("effects", [])
	if not g_effs.is_empty():
		var lines: PackedStringArray = ["[b]The room does:[/b]"]
		for e: Dictionary in g_effs:
			lines.append("  · " + _describe_effect(e))
		grav_body = "\n".join(lines)
	_show_drawn_card_popup(_art_path_gravity(cid), card.get("title", cid), card.get("flavor", ""), grav_body, "#ff8060")
	_resolve_effects(card.get("effects", []))
	# Inertia ≥ 7: extra draw per the inertia thresholds spec
	if _inertia >= 7:
		var cid2: String = _draw_gravity_card()
		if cid2 != "":
			var card2: Dictionary = _find_gravity_card(cid2)
			_log_line("[color=#ff8060][b]GRAVITY (bonus):[/b] %s[/color]" % card2.get("title", cid2))
			_resolve_effects(card2.get("effects", []))


# Pull one Gravity card. Cycles through draw → discard. When the
# draw pile empties, anything in the discard whose effect is still
# in play (active threat, set flag, revealed threshold, collected
# lore token) is EXHAUSTED — held out of the reshuffle so the room
# doesn't get to throw the same hook at you twice. The held cards
# remain in the discard and re-evaluate every reshuffle, so once
# you clear a threat the card returns to the rotation.
func _draw_gravity_card() -> String:
	if _gravity_draw_pile.is_empty():
		_reshuffle_gravity_discard()
	if _gravity_draw_pile.is_empty():
		return ""
	var cid: String = _gravity_draw_pile.pop_back()
	_gravity_discard_pile.append(cid)
	return cid


func _reshuffle_gravity_discard() -> void:
	if _gravity_discard_pile.is_empty():
		return
	var returning: Array = []
	var staying_out: Array = []
	for cid: String in _gravity_discard_pile:
		if _gravity_card_effect_in_play(cid):
			staying_out.append(cid)
		else:
			returning.append(cid)
	_gravity_discard_pile = staying_out
	if returning.is_empty():
		return
	# Endgame-flagged cards reshuffle to the BOTTOM (same rule as the
	# initial deck build) so they keep their late-game role.
	var endgame_ids: Array = []
	var normal_ids: Array = []
	for cid: String in returning:
		var c: Dictionary = _find_gravity_card(cid)
		if c.get("endgame", false):
			endgame_ids.append(cid)
		else:
			normal_ids.append(cid)
	normal_ids.shuffle()
	endgame_ids.shuffle()
	_gravity_draw_pile = []
	for cid: String in endgame_ids:
		_gravity_draw_pile.append(cid)
	for cid: String in normal_ids:
		_gravity_draw_pile.append(cid)
	if staying_out.is_empty():
		_log_line("[color=#c8a268][i]· the deck reshuffles. %d cards back into the room's hand.[/i][/color]" % returning.size())
	else:
		_log_line("[color=#c8a268][i]· the deck reshuffles. %d return; %d still in play and stay out.[/i][/color]" %
			[returning.size(), staying_out.size()])
	# Escalation: the room has now seen John for one full cycle. It's
	# paying more attention. Each recycle adds 1 to the per-turn
	# Inertia tick, telegraphed as "the room learns you."
	_gravity_recycle_count += 1
	_room_attention += 1
	_log_line("[color=#ff8060][b]» the room learns you ·[/b][/color] [color=#ff8060]+1 %s/turn[/color] [color=#7c8398](attention = %d)[/color]" % [_inertia_name(), _room_attention])
	_show_toast("The room is paying more attention", "#ff8060")


# Does this Gravity card have an effect that's still active right
# now? Used by the reshuffle to decide what stays exhausted.
func _gravity_card_effect_in_play(cid: String) -> bool:
	var card: Dictionary = _find_gravity_card(cid)
	for e: Dictionary in card.get("effects", []):
		if _gravity_effect_in_play(e):
			return true
	return false


func _gravity_effect_in_play(e: Dictionary) -> bool:
	match String(e.get("kind", "")):
		"spawn_threat":
			var tid: String = String(e.get("threat_id", ""))
			for inst: Dictionary in _threats_active:
				if String(inst.get("def_id", "")) == tid:
					return true
			return false
		"set_flag":
			# Truthy-evaluating flag value. Most set_flag effects flip a
			# bool to true and never flip it back; this also treats any
			# non-empty string as "still in play."
			var k: String = String(e.get("key", ""))
			var cur = _flags.get(k, null)
			if cur == null: return false
			if cur is bool: return cur
			if cur is int: return cur != 0
			if cur is String: return cur != ""
			return true
		"reveal_threshold":
			# Once revealed it stays revealed — the door doesn't un-
			# appear. Card is exhausted for the rest of the game.
			return _flags.get(String(e.get("threshold", "")) + "_revealed", false) \
				or _flags.get("precipice_revealed", false)
		"reveal_lore_token":
			var tok: String = String(e.get("token", ""))
			return tok in _lore_tokens_collected
		_:
			return false


func _find_gravity_card(cid: String) -> Dictionary:
	for c: Dictionary in _gravity_deck_def.get("cards", []):
		if c.get("id", "") == cid:
			return c
	return {}


func _phase_drift() -> void:
	# Visitors who aren't connected and aren't claimed drift one hop
	# toward the location's drift_attractors. BFS finds the next hop
	# along the shortest path; tie-breaks pick the FIRST attractor
	# listed (primary > secondary > tertiary).
	_run_drift()
	# Inertia thresholds: place CLAIM markers
	if _inertia >= 8:
		_place_claim_marker(false)
	if _inertia >= 10:
		_place_claim_marker(true)
	# Claim countdowns: consume visitors at countdown end
	var max_turns := int(_setup.get("claim_turns_to_consume", 2))
	for vid in _visitors_state:
		var st: Dictionary = _visitors_state[vid]
		var claim: int = int(st.get("claimed_turn", -1))
		if claim >= 0 and not st.get("connected", false) and not st.get("consumed", false):
			if (_turn - claim) >= max_turns:
				st["arrived"] = false
				st["pos"] = ""
				st["consumed"] = true
				var nm: String = _visitors_def.get(vid, {}).get("name", vid)
				_log_line("")
				_log_line("[color=#ff6060]✕ %s consumed by the room.[/color]" % nm)
				_log_line("[color=#7c8398][i]   The booth empties. The chair settles. Like nobody was ever sitting in it.[/i][/color]")
				_show_toast("[b]%s[/b] consumed by the room" % nm, "#ff6060")
	# Counter-haunted flag: standing on COUNTER adds +1 Inertia
	if _counter_haunted and _player_pos == "counter":
		_inertia = min(_inertia_cap(), _inertia + 1)
		_log_line("[color=#ff8060]+1 Inertia (counter is calling)[/color]")


# Faith follow — if she was at the player's previous space (or has
# been connected), she walks to the player's new space too. Keeps
# the LEAP win condition (Faith adjacent) realistic without forcing
# you to re-call her every turn.
func _faith_follow(prev_pos: String) -> void:
	var st: Dictionary = _visitors_state.get("faith", {})
	if not st.get("arrived", false):
		return
	# Only follow if she was at the prev pos OR has been connected
	# (after that, she's yours)
	if String(st.get("pos", "")) != prev_pos and not st.get("connected", false):
		return
	st["pos"] = _player_pos
	_log_line("[color=#7c8398][i]   Faith follows.[/i][/color]")


# Drift mechanic — every unconnected, unclaimed visitor moves one
# hop closer to a drift attractor space. Faith doesn't drift (she
# stays with John once called). Once a visitor reaches an attractor,
# they wait there until claimed or connected. Adds atmosphere AND
# pressure: visitors you ignored start leaving the spaces where you
# could connect with them.
# A visitor that is a thing or a presence rather than a person (a
# stone, a sign, a reel, the canvas heap): "stationary": true in its
# definition. Helpers stay put too. Neither drifts nor walks out.
func _visitor_stays_put(vid: String) -> bool:
	var vd: Dictionary = _visitors_def.get(vid, {})
	return bool(vd.get("stationary", false)) or bool(vd.get("helper", false))


func _run_drift() -> void:
	var attractors_def: Dictionary = _location.get("drift_attractors", {})
	if attractors_def.is_empty():
		return
	var attractor_priorities: PackedStringArray = []
	for key in ["primary", "secondary", "tertiary"]:
		var aid: String = String(attractors_def.get(key, ""))
		if aid != "":
			attractor_priorities.append(aid)
	if attractor_priorities.is_empty():
		return
	var adj_map: Dictionary = _location.get("adjacency", {})
	var any_moved: bool = false
	for vid in _visitors_state:
		var st: Dictionary = _visitors_state[vid]
		if vid == "faith":
			continue   # Faith follows John, not the room
		if _visitor_stays_put(String(vid)):
			continue   # a stone, a sign, a reel: things don't wander
		if not st.get("arrived", false):
			continue
		if st.get("connected", false):
			continue
		if int(st.get("claimed_turn", -1)) >= 0:
			continue
		# Engaged (player has already greeted / listened / delivered)
		# visitors don't drift — they wait for you to come back.
		if int(st.get("progress", 0)) > 0:
			continue
		var cur: String = String(st.get("pos", ""))
		if cur == "":
			continue
		# Already at an attractor — they wait
		if cur in attractor_priorities:
			continue
		# BFS toward the highest-priority attractor, take the first hop
		var next_hop: String = _bfs_next_hop(cur, attractor_priorities, adj_map)
		if next_hop == "" or next_hop == cur:
			continue
		st["pos"] = next_hop
		var nm: String = _visitors_def.get(vid, {}).get("name", vid)
		_log_line("[color=#7c8398][i]· %s drifts toward %s.[/i][/color]" % [nm, next_hop.replace("_", " ")])
		any_moved = true
	if any_moved:
		_render()


# One visitor, one hop toward the room's drift attractors, now
# (advance_visitor_drift). `vid` empty = the first visitor who would
# drift this phase.
func _drift_one_visitor(vid: String) -> void:
	var attractors_def: Dictionary = _location.get("drift_attractors", {})
	var pri: PackedStringArray = []
	for key in ["primary", "secondary", "tertiary"]:
		if String(attractors_def.get(key, "")) != "":
			pri.append(String(attractors_def.get(key, "")))
	if pri.is_empty():
		return
	for v in _visitors_state:
		if vid != "" and String(v) != vid:
			continue
		var st: Dictionary = _visitors_state[v]
		if v == "faith" or not st.get("arrived", false) or st.get("connected", false):
			continue
		if _visitor_stays_put(String(v)):
			continue
		var cur: String = String(st.get("pos", ""))
		var hop: String = _bfs_next_hop(cur, pri, _location.get("adjacency", {}))
		if hop == "" or hop == cur:
			continue
		st["pos"] = hop
		_log_line("[color=#7c8398][i]· %s drifts toward %s.[/i][/color]" % [_visitors_def.get(v, {}).get("name", v), hop.replace("_", " ")])
		return


# BFS from `start`, return the first hop along the shortest path
# toward ANY of the target ids. Empty string if no path or already
# at a target.
# What this run calls Inertia (a Wave-2 setup's tension_label,
# e.g. "Strain") and where it ends the run (loss_conditions.inertia_max).
func _inertia_name() -> String:
	var tl: String = String((_setup.get("starting_state", {}) as Dictionary).get("tension_label", ""))
	return tl.capitalize() if tl != "" else "Inertia"


func _inertia_cap() -> int:
	return int((_setup.get("loss_conditions", {}) as Dictionary).get("inertia_max", 12))


# Wave-2 win conditions with the door left out: when this holds,
# STEP THROUGH joins the hand.
func _wave2_ready_but_door() -> bool:
	var wc: Dictionary = _setup.get("win_conditions", {})
	return (_connections_made.size() >= int(wc.get("require_visitors_connected_min", 0))
		and int(_flags.get("orders_delivered", 0)) >= int(wc.get("require_orders_delivered_min", 0))
		and _inertia < int(wc.get("require_inertia_below", 99))
		and _named_win_conditions_met())


# Steps (1 Time each) from `start` to the nearest open threshold.
# -1 when no door can be reached. The play-test found players (and
# the bot) arriving at the door with too little Time left for LEAP,
# so the GOAL line says how far the nearest door is.
func _steps_to_nearest_door(start: String) -> int:
	if _is_threshold(start):
		return 0
	var adj_map: Dictionary = _location.get("adjacency", {})
	var dist: Dictionary = {start: 0}
	var queue: Array = [start]
	while not queue.is_empty():
		var cur: String = queue.pop_front()
		for nbr: String in adj_map.get(cur, []):
			if dist.has(nbr):
				continue
			if nbr == "precipice_door" and not _flags.get("precipice_revealed", false):
				continue
			dist[nbr] = int(dist[cur]) + 1
			if _is_threshold(nbr):
				return int(dist[nbr])
			queue.append(nbr)
	return -1


func _door_goal_label(base: String) -> String:
	var n: int = _steps_to_nearest_door(_player_pos)
	if n <= 0:
		return base
	return "%s (nearest is %d step%s away)" % [base, n, "" if n == 1 else "s"]


func _bfs_next_hop(start: String, targets: PackedStringArray, adj_map: Dictionary) -> String:
	if start in targets:
		return ""
	var prev: Dictionary = {start: ""}
	var queue: Array = [start]
	var found: String = ""
	while not queue.is_empty():
		var cur: String = queue.pop_front()
		if cur in targets:
			found = cur
			break
		for nbr: String in adj_map.get(cur, []):
			if prev.has(nbr):
				continue
			if nbr == "precipice_door" and not _flags.get("precipice_revealed", false):
				continue
			prev[nbr] = cur
			queue.append(nbr)
	if found == "":
		return ""
	# Walk back to find the first hop
	var node: String = found
	while String(prev.get(node, "")) != start:
		node = prev[node]
		if node == "":
			return ""
	return node


func _place_claim_marker(skip_first: bool) -> void:
	# Closest unconnected, unclaimed visitor on the board. Helpers
	# (bus kid, line cook) are exempt — they're staff, not patrons.
	var candidates: Array = []
	for vid in _visitors_state:
		var st: Dictionary = _visitors_state[vid]
		var vdef: Dictionary = _visitors_def.get(vid, {})
		if vdef.get("helper", false): continue
		if (st.get("arrived", false) and not st.get("connected", false)
			and int(st.get("claimed_turn", -1)) < 0):
			candidates.append(vid)
	if candidates.is_empty():
		return
	# Just pick first for now (could measure adjacency-distance later)
	var pick_idx := 0
	if skip_first and candidates.size() > 1:
		pick_idx = 1
	var vid: String = candidates[pick_idx]
	_visitors_state[vid]["claimed_turn"] = _turn
	_log_line("[color=#ff8060]CLAIM marker on %s[/color]" % _visitors_def.get(vid, {}).get("name", vid))


func _phase_upkeep() -> void:
	# Order window: how many pending orders ripen per Upkeep depends
	# on whether the LINE COOK helper is on the board. Without him,
	# the cook is John's responsibility — one bell per Upkeep. With
	# him, every pending order ripens (he's on the line cooking AND
	# ringing). Lunch + Evening scenarios put him on the grill at
	# start, so the bell keeps up with the room.
	var pile_ow: Array = _pile_state.get("order_window", [])
	var cook_st: Dictionary = _visitors_state.get("line_cook", {})
	var cook_present: bool = cook_st.get("arrived", false)
	var rang_one: bool = false
	for iid: String in pile_ow:
		if not _order_pending.get(iid, false):
			continue
		_order_pending[iid] = false
		var ititle_ow: String = String(_items_def.get(iid, {}).get("title", iid))
		if cook_present:
			_log_line("[color=#c8a268][i]   Bell. The line cook calls back: %s up.[/i][/color]" % ititle_ow)
		else:
			_log_line("[color=#c8a268][i]   Bell. The cook's pass-the-window ring. %s ready.[/i][/color]" % ititle_ow)
		_show_toast("Bell · [b]%s[/b] ready" % ititle_ow, "#c8a268")
		rang_one = true
		if not cook_present:
			break
	# Bus Kid helper: if on the board, decrement the countdown of
	# threats at adjacent spaces by 1 extra tick (or clear them if
	# already at 1). Caps at one threat cleared per Upkeep so it
	# doesn't trivialize a busy room.
	var kid_st: Dictionary = _visitors_state.get("bus_kid", {})
	if kid_st.get("arrived", false) and not _threats_active.is_empty():
		var kid_pos: String = String(kid_st.get("pos", ""))
		var adj_kid: Array = _location.get("adjacency", {}).get(kid_pos, [])
		adj_kid = adj_kid.duplicate()
		adj_kid.append(kid_pos)
		var helped: bool = false
		for inst: Dictionary in _threats_active:
			if helped: break
			var tpos: String = String(inst.get("pos", ""))
			if not (tpos in adj_kid): continue
			var tr: int = int(inst.get("ticks_remaining", 0))
			inst["ticks_remaining"] = max(0, tr - 1)
			var tdef_h: Dictionary = _threats_def.get(inst.get("def_id", ""), {})
			_log_line("[color=#7cffb0][i]   The bus kid catches the %s. (-1 tick)[/i][/color]" %
				String(tdef_h.get("title", "threat")).to_lower())
			helped = true
	# Faith adjacent → −1 Inertia
	var faith_st: Dictionary = _visitors_state.get("faith", {})
	if faith_st.get("arrived", false) and faith_st.get("pos", "") == _player_pos:
		_inertia = max(0, _inertia - 1)
		_log_line("[color=#7cffb0]Faith steady · -1 Inertia[/color]")
	# Threat pieces tick during UPKEEP.
	_tick_threats_upkeep()
	# Atmosphere — one ambient pool beat (every N turns), one log
	# per active demon. Quiet on turns with no demons + nothing
	# due in the pool.
	_log_ambient_beat_if_due()
	_log_demon_ambient_beats()
	# Mood-gated visitor patience. A visitor still at progress 0
	# (never greeted) for `patience` turns since arrival stands up
	# and leaves — counts as a self-claim. Helpers, Faith, and the
	# stranger (whose connect path is composite) are exempt.
	_tick_visitor_patience()
	# Precipice door reveal check
	var present := 0
	for vid in _visitors_state:
		if _visitors_state[vid].get("arrived", false):
			present += 1
	if present >= 4 and not _flags.get("precipice_revealed", false):
		_flags["precipice_revealed"] = true
		_log_line("[color=#7cffb0]✦ the Precipice Door is now visible.[/color]")
	_check_game_end()


# ── End conditions ──────────────────────────────────────────────────

func _tick_visitor_patience() -> void:
	# THE LONG QUIET / freeze_patience — skip the whole tick while
	# the freeze counter is positive. Counter is decremented in the
	# upkeep step that calls us.
	if _patience_frozen_turns > 0:
		_log_line("[color=#a8e89c][i]the long quiet holds. nobody is checking the time.[/i][/color]")
		return
	# Each Upkeep: for any visitor who's arrived, unconnected, not
	# already claimed, has helper:false, has no special connect_via,
	# and is still at progress 0 — count turns since arrival. If we
	# hit their patience limit they stand up and leave (self-claim).
	for vid in _visitors_state:
		var st: Dictionary = _visitors_state[vid]
		if not st.get("arrived", false): continue
		if st.get("connected", false): continue
		if int(st.get("claimed_turn", -1)) >= 0: continue
		if int(st.get("progress", 0)) > 0: continue
		var vdef: Dictionary = _visitors_def.get(vid, {})
		if vdef.get("helper", false): continue
		if vid == "faith": continue
		if _visitor_stays_put(String(vid)): continue
		# Arcana with no GREET card connect visitors through scenario
		# cards, which a player can't start on "progress"; patience
		# would walk them out for not being greeted by a card that
		# doesn't exist. Inertia's claim markers still apply.
		if not _action_cards.has("greet"): continue
		# Visitors with a composite/auto connect path don't need
		# the waiter sequence at all — they wait on their own
		# rules and shouldn't time out on patience.
		var cv: Dictionary = vdef.get("connect_via", {})
		if not cv.is_empty(): continue
		var patience: int = int(vdef.get("patience",
			PATIENCE_BY_MOOD.get(String(vdef.get("mood", "preoccupied")), 6)))
		# The Twins (and any future paired visitors with
		# `shared_patience: true`) effectively double their patience —
		# they're two figures with one timer, so they wait longer
		# before "standing up" together. Matches the design intent
		# of the visitors.json entry.
		if bool(vdef.get("shared_patience", false)):
			patience = patience * 2
		var arrived_turn: int = int(st.get("arrived_turn", 1))
		var elapsed: int = _turn - arrived_turn
		var remaining: int = patience - elapsed
		# Telegraph at 2 turns out and 1 turn out so the player
		# can triage.
		if remaining == 2:
			_log_line("[color=#ff8060][i]· %s is checking the time.[/i][/color]" %
				_visitors_def.get(vid, {}).get("name", vid))
		elif remaining == 1:
			_log_line("[color=#ff8060][i]· %s is gathering their things.[/i][/color]" %
				_visitors_def.get(vid, {}).get("name", vid))
		elif remaining <= 0:
			st["claimed_turn"] = _turn
			st["walked_off"] = true
			_claimed_visitors_count += 1
			_log_line("[color=#ff5040][b]✕ %s walks out without being greeted.[/b][/color]" %
				_visitors_def.get(vid, {}).get("name", vid))
			_show_toast("%s walked out" % _visitors_def.get(vid, {}).get("name", vid), "#ff5040")


# Force a win-check at end of shift (time-of-day deadline). If the
# scenario's win conditions are met right now, trigger the win. If
# not, trigger a loss with reason "shift_over".
func _force_end_of_shift_check() -> void:
	if _game_over:
		return
	# A deadline that falls on the last turn loses under its own name.
	_tick_scenario_deadlines(true)
	if _check_named_losses():
		return
	# Reuse the same predicate the LEAP card uses but without
	# requiring a threshold. Different scenarios have different
	# win shapes, so check by scenario.
	var wc: Dictionary = _setup.get("win_conditions", {})
	var connected_count: int = _connections_made.size()
	var need_connected: int = int(wc.get("require_visitors_connected_min", 3))
	# Orders served (lunch/evening only)
	var orders_served: int = int(_flags.get("orders_delivered", 0))
	var need_orders: int = int(wc.get("require_orders_delivered_min", 0))
	# Inertia ceiling
	var max_inertia: int = int(wc.get("require_inertia_below", 99))
	var meets: bool = (connected_count >= need_connected
		and orders_served >= need_orders
		and _inertia < max_inertia
		and _named_win_conditions_met())
	# A scenario whose win is an act (THE LEAP's leap) sets
	# "shift_end_wins": false, so holding out to closing isn't a win.
	if meets and not bool(_setup.get("shift_end_wins", true)):
		_log_line("[color=#ff5040][b]· the shift ends and you're still here. Tonight needed the leap.[/b][/color]")
		_trigger_loss("shift_over")   # uses the shift-over finale
		return
	if meets:
		_log_line("[color=#7cffb0][b]· you made it to closing. The shift holds.[/b][/color]")
		_trigger_win("shift_end")
	else:
		_log_line("[color=#ff5040][b]· the shift ends with you behind.[/b][/color]")
		_trigger_loss("shift_over")


func _collect_settable_keys(effects: Array) -> void:
	for e in effects:
		if not (e is Dictionary):
			continue
		var ed: Dictionary = e
		var kk: String = String(ed.get("kind", ""))
		if kk in ["set_flag", "set_meta", "increment_meta"] and String(ed.get("key", "")) != "":
			_settable_keys[String(ed.get("key", ""))] = true
		for sub in ["then", "else", "effects"]:
			if ed.get(sub, null) is Array:
				_collect_settable_keys(ed[sub])
		for opt in (ed.get("options", []) as Array):
			if opt is Dictionary:
				_collect_settable_keys((opt as Dictionary).get("effects", []))


# A named condition key → [flag key, wants]. require_tab_settled →
# ["tab_settled", true]; require_not_sat_on_stool → ["sat_on_stool",
# false]; require_X_at_least: 3 → ["X", 3]. Empty when no card in this
# run can set the key (the condition stays advisory).
func _named_condition(key: String, value: Variant) -> Array:
	var n: String = key.trim_prefix("require_")
	var want: Variant = value
	if n.begins_with("not_") and value is bool:
		n = n.substr(4)
		want = not bool(value)
	for suf in ["_at_least", "_min"]:
		if n.ends_with(suf) and not (value is bool):
			n = n.trim_suffix(suf)
	if not _settable_keys.has(n):
		return []
	return [n, want]


func _named_win_conditions_met() -> bool:
	var wc: Dictionary = _setup.get("win_conditions", {})
	for k in wc:
		var nc: Array = _named_condition(String(k), wc[k])
		if nc.is_empty():
			continue
		if nc[1] is bool:
			if _flag_or_meta_true(nc[0]) != bool(nc[1]):
				return false
		elif _meta_value(nc[0]) < int(nc[1]):
			return false
	return true


# Named losses fire the moment their flag is set: the scenario TEACHES
# through them (playbook: "Loss conditions should be specific and
# named"). The reason is the key itself, so the finale lookup and the
# end screen can name it.
func _check_named_losses() -> bool:
	var lc: Dictionary = _setup.get("loss_conditions", {})
	for k in lc:
		if not (lc[k] is bool) or not bool(lc[k]):
			continue
		var nc: Array = _named_condition(String(k), true)
		if nc.is_empty():
			continue
		if _flag_or_meta_true(nc[0]):
			_trigger_loss(String(k))
			return true
	return false


func _check_game_end() -> void:
	if _game_over:
		return
	# Honor the setup's authored loss_conditions instead of hardcoded
	# Fool defaults (12 inertia / 3 claimed). Reversed mode already
	# tightens visitors_claimed_max in _setup at init time.
	if _check_named_losses():
		return
	var lc: Dictionary = _setup.get("loss_conditions", {})
	# Inertia ceiling
	var inertia_max: int = int(lc.get("inertia_max", 12))
	if _inertia >= inertia_max:
		_trigger_loss("inertia_12")
		return
	# Visitors consumed ceiling
	var claimed_max: int = int(lc.get("visitors_claimed_max", 3))
	var consumed := 0
	for vid in _visitors_state:
		if _visitors_state[vid].get("consumed", false):
			consumed += 1
	if consumed >= claimed_max:
		_trigger_loss("visitors_claimed_3")
		return


# ── World-state loader ───────────────────────────────────────────
# Reads res://resources/world_state.json on _init_run and filters to
# states whose save_key is unlocked. Active states append ambient
# lines into _world_state_ambient_lines (read by the ambient beat)
# and append gravity_extras to _gravity_deck_def["cards"] BEFORE
# the deck is shuffled.
const _WORLD_STATE_PATH := "res://resources/world_state.json"
func _load_world_state() -> void:
	_world_state_ambient_lines.clear()
	_world_state_active_ids.clear()
	if not FileAccess.file_exists(_WORLD_STATE_PATH):
		return
	var f := FileAccess.open(_WORLD_STATE_PATH, FileAccess.READ)
	if f == null:
		return
	var parsed = JSON.parse_string(f.get_as_text())
	if not (parsed is Dictionary):
		return
	var states: Array = (parsed as Dictionary).get("states", [])
	var extras_appended: int = 0
	for s_v in states:
		var s: Dictionary = s_v
		var key: String = String(s.get("save_key", ""))
		if key == "" or not SaveSystem.is_unlocked(key):
			continue
		_world_state_active_ids.append(String(s.get("id", "")))
		# Ambient lines
		for ln_v in s.get("ambient_lines", []):
			_world_state_ambient_lines.append(String(ln_v))
		# Gravity extras — append to the active deck's cards array.
		# Each entry needs an id, title, flavor, effects — same shape
		# as a normal gravity card. The card is treated as non-
		# endgame (no `endgame` flag).
		var gex: Array = s.get("gravity_extras", [])
		if not gex.is_empty():
			var current_cards: Array = _gravity_deck_def.get("cards", [])
			for ge_v in gex:
				current_cards.append(ge_v)
				extras_appended += 1
			_gravity_deck_def["cards"] = current_cards
	if not _world_state_active_ids.is_empty():
		print("[Gauntlet] world state active: %s (+%d gravity extras)" %
			[", ".join(_world_state_active_ids), extras_appended])


# ── Achievement evaluator ────────────────────────────────────────
# Reads res://resources/achievements.json on every win/loss and
# evaluates each entry's trigger against the current run state.
# Newly-satisfied achievements fire SaveSystem.mark_unlocked() and any
# declared reward (also a mark_unlocked). Idempotent — already-unlocked
# entries skip silently.
const _ACHIEVEMENTS_PATH := "res://resources/achievements.json"
var _achievements_cache: Array = []
func _load_achievements_if_needed() -> void:
	if not _achievements_cache.is_empty():
		return
	if not FileAccess.file_exists(_ACHIEVEMENTS_PATH):
		return
	var f := FileAccess.open(_ACHIEVEMENTS_PATH, FileAccess.READ)
	if f == null:
		return
	var parsed = JSON.parse_string(f.get_as_text())
	if parsed is Dictionary:
		_achievements_cache = (parsed as Dictionary).get("achievements", [])

func _evaluate_achievements(outcome: String, finale_id: String) -> void:
	_load_achievements_if_needed()
	if _achievements_cache.is_empty():
		return
	for entry_v in _achievements_cache:
		var entry: Dictionary = entry_v
		var unlock_key: String = String(entry.get("unlock_key", ""))
		if unlock_key == "":
			continue
		if SaveSystem.is_unlocked(unlock_key):
			continue
		var trigger: Dictionary = entry.get("trigger", {})
		if not _achievement_trigger_fires(trigger, outcome, finale_id):
			continue
		# Newly satisfied — mark + reward + log.
		SaveSystem.mark_unlocked(unlock_key)
		var reward: Dictionary = entry.get("reward", {})
		if reward.get("kind", "") == "unlock":
			SaveSystem.mark_unlocked(String(reward.get("key", "")))
		var t_title: String = String(entry.get("title", entry.get("id", "?")))
		_log_line("[color=#ffd896][b]✦ achievement: %s[/b][/color]" % t_title)
		_show_toast("✦ %s" % t_title, "#ffd896")

func _achievement_trigger_fires(trigger: Dictionary, outcome: String, finale_id: String) -> bool:
	var kind: String = String(trigger.get("kind", ""))
	match kind:
		"any_win":
			return outcome == "win"
		"any_loss":
			return outcome == "loss"
		"all_scenarios":
			# Every scenario in the list must be marked
			# unlocked:scenario:<arcana>:<id>.
			var arc: String = String(trigger.get("arcana", ""))
			var scs: Array = trigger.get("scenarios", [])
			# The CURRENT win counts even before SaveSystem fully
			# flushes — so we check arcana+scenario_id against the
			# run we just finished too.
			for sid_v in scs:
				var sid: String = String(sid_v)
				var key: String = "unlocked:scenario:%s:%s" % [arc, sid]
				if outcome == "win" and arc == _arcana_id and sid == _scenario_id:
					continue
				if not SaveSystem.is_unlocked(key):
					return false
			return true
		"any_win_per_arcana":
			var arcs: Array = trigger.get("arcanas", [])
			var min_count: int = int(trigger.get("min", arcs.size()))
			var hit: int = 0
			for arc_v in arcs:
				var ak: String = "milestone:gauntlet_win:" + String(arc_v)
				if SaveSystem.is_unlocked(ak):
					hit += 1
				elif outcome == "win" and String(arc_v) == _arcana_id:
					hit += 1
			return hit >= min_count
		"win_with_metric":
			if outcome != "win":
				return false
			var metric: String = String(trigger.get("metric", ""))
			var op: String = String(trigger.get("op", "=="))
			var target: int = int(trigger.get("value", 0))
			var measured: int = _achievement_metric(metric)
			return _achievement_compare(measured, op, target)
		"loss_with_finale_id":
			return outcome == "loss" and finale_id == String(trigger.get("finale_id", ""))
		"flag_during_run":
			var flag_key: String = String(trigger.get("flag", ""))
			# Support "lore_token:foo" — fires when token foo was
			# collected during this run.
			if flag_key.begins_with("lore_token:"):
				var tok: String = flag_key.substr("lore_token:".length())
				return tok in _lore_tokens_collected
			return bool(_flags.get(flag_key, false))
		"card_played_during_run":
			return int(_cards_played_this_run.get(String(trigger.get("card", "")), 0)) > 0
		"lovers_synced_leap":
			return outcome == "win" and _arcana_id == "lovers" and bool(_flags.get("lovers_synced_leap", false))
	return false

func _achievement_metric(metric: String) -> int:
	match metric:
		"doubt": return _doubt
		"stagnation": return _stagnation
		"visitors_claimed": return _claimed_visitors_count
		"active_demons": return _active_demons.size()
		"connections": return _connections_made.size()
		"episodes_advanced": return _episodes_advanced_this_run
		"cast_crew_sit_with": return _cast_crew_sit_with_count
		"master_reel": return _master_reel
		"sync": return _sync
		"miles": return _miles
		"bloom": return _bloom
		"ledger": return _ledger
		"signal": return _signal
		"insight": return _insight
		"harvest": return _harvest
		"authority": return _authority
		"doctrine": return _doctrine
		"verb": return _verb
		"fuel": return _fuel
	return 0

func _achievement_compare(a: int, op: String, b: int) -> bool:
	match op:
		"==": return a == b
		"!=": return a != b
		"<":  return a <  b
		"<=": return a <= b
		">":  return a >  b
		">=": return a >= b
	return false


func _trigger_win(threshold: String) -> void:
	_game_over = true
	_audio_sfx("win")
	_audio_ending("", true)
	# Find threshold's ending lore token
	var ending_token := ""
	for t: Dictionary in _setup.get("thresholds", []):
		if t.get("id", "") == threshold:
			ending_token = t.get("ending_lore_token", "")
	if ending_token != "":
		_collect_lore_token(ending_token)
	# Milestones — gauntlet_win unlocks the Cathedral of Rust skin
	# + Cathedral Drift visualizer + "The Leap (won)" BGM. Per-arcana
	# variant lets later content gate on a specific arcana win.
	SaveSystem.mark_unlocked("milestone:gauntlet_win")
	SaveSystem.mark_unlocked("milestone:gauntlet_win:" + _arcana_id)
	SaveSystem.mark_unlocked("unlocked:scenario:%s:%s" % [_arcana_id, _scenario_id])
	if _bindle_assembled:
		SaveSystem.mark_unlocked("milestone:bindle_assembled")
	# Evaluate achievements before the end-screen so newly-fired ones
	# can surface in the run summary.
	_evaluate_achievements("win", "")
	# Persist
	var contents := ""
	for it in _inventory:
		if String(it).begins_with("contents_"):
			contents = it
			break
	GauntletState.record_win(_arcana_id, _location_id, contents, _lore_tokens_collected, "")
	# Clear the mid-run save now that the scenario is complete —
	# next start of this arcana+scenario opens fresh.
	_clear_gauntlet_save()
	# Capture for game_ended emit on leave. Threshold + finale-token
	# data goes into the summary so the host can log / route on it.
	_last_outcome = "won"
	_last_summary = {
		"arcana": _arcana_id,
		"location": _location_id,
		"scenario": _scenario_id,
		"threshold": threshold,
		"contents": contents,
		"lore_tokens": _lore_tokens_collected,
		"ending_token": ending_token,
		"final_sanity": _sanity,
		"final_inertia": _inertia,
		"final_hand": _hand_cards.duplicate(),
	}
	# CG image path per threshold
	var cg_path: String = _win_cg_path(threshold)
	# Threshold-specific narrative
	var narrative: String = _win_narrative(threshold, ending_token, contents)
	# The scenario's own name: every win, a casino's or a lighthouse's,
	# used to be headed "THE LEAP" (round 6 screen review).
	_show_end_screen(true, "★  " + String(_setup.get("title", "THE LEAP")).to_upper(), narrative, cg_path)
	# game_ended fires from _on_leave when the player dismisses the
	# screen — emitting it now would tear the overlay down with the
	# scene before they see the ending.


func _win_cg_path(threshold: String) -> String:
	# Data-driven first: any board's ending art drops in at
	# assets/cg/gauntlet_<arcana>_<id>.png with zero code (the CG
	# program is painting boards one at a time). The Fool's original
	# five keep their pre-program filenames as the fallback map.
	var p := "res://assets/cg/gauntlet_%s_%s.png" % [_arcana_id, threshold]
	if ResourceLoader.exists(p) or FileAccess.file_exists(p):
		return p
	match threshold:
		"parking_lot":   return "res://assets/cg/fool_leap_parking_lot.png"
		"river_window":  return "res://assets/cg/fool_leap_river_window.png"
		"precipice_door": return "res://assets/cg/fool_leap_precipice_door.png"
	return ""


func _win_narrative(threshold: String, ending_token: String, contents: String) -> String:
	var head: String = ""
	# 1. Fool has hand-authored per-threshold prose (was here before
	#    every arcana had win screens).
	match threshold:
		"parking_lot":
			head = "You step off the curb into the parking lot. The fluorescents dim behind you. The sodium light ahead is mundane, ordinary, awake. Whatever Graustark is, you're walking into it now."
		"river_window":
			head = "The window unlatches like it was always going to. You climb over the sill and the river receives you — its current is a substrate you've felt under everything but never named. You leap into the dark water and the dark water knows your name."
		"precipice_door":
			head = "The door you couldn't see all night is open. The room beyond is lit warm — tape reels turning, a woman at the far end, waiting. Elicia has been recording you since before you started here. You step through, and the door closes softly behind you."
	# 2. If no Fool-authored head, fall through to threshold-declared
	#    narrative fields on the setup file. Threshold entries can carry
	#    an optional `win_narrative` (full paragraph) or `flavor` (the
	#    exit-moment description that every threshold already has). We
	#    prefer win_narrative when present since it can be tuned for the
	#    winning-tone specifically.
	if head == "":
		for t in _setup.get("thresholds", []):
			var t_d: Dictionary = t
			if String(t_d.get("id", "")) != threshold:
				continue
			var wn: String = String(t_d.get("win_narrative", ""))
			var fl: String = String(t_d.get("flavor", ""))
			if wn != "":
				head = wn
			elif fl != "":
				head = fl
			break
	# 3. If threshold is unknown (edge case · scenario-additions space
	#    that isn't in the setup's thresholds list), synthesize from the
	#    ending_lore_token so we never render an empty win screen.
	if head == "" and ending_token != "":
		head = "You crossed the threshold. What waits on the other side is · in the parish's shorthand · %s." % ending_token.replace("_", " ")
	var contents_line: String = ""
	if contents != "":
		var c_item: Dictionary = _items_def.get(contents, {})
		var c_token: String = String(c_item.get("ending_lore_token", ""))
		contents_line = "\n\nYou carry %s with you — %s." % [
			c_item.get("title", contents),
			c_token.replace("_", " ") if c_token != "" else "the smallest weight that's still yours"]
	var lore_line: String = ""
	if not _lore_tokens_collected.is_empty():
		var tok_words: PackedStringArray = []
		for tk in _lore_tokens_collected:
			tok_words.append(String(tk).replace("_", " "))
		lore_line = "\n\nLore tokens collected:\n  · " + "\n  · ".join(tok_words)
	# strip: with no threshold prose the screen opened on two blank lines.
	return (head + contents_line + lore_line).strip_edges()


func _trigger_loss(reason: String) -> void:
	_game_over = true
	_audio_sfx("loss")
	# Pick a Finale for the reason
	var finale_id := ""
	var finale_title := ""
	var finale_flavor := ""
	var candidates: Array = []
	for f: Dictionary in _finale_def.get("finales", []):
		if f.get("triggered_by", "") == reason:
			candidates.append(f)
	if candidates.is_empty() and not _finale_def.get("finales", []).is_empty():
		candidates = _finale_def["finales"]
	if not candidates.is_empty():
		var f: Dictionary = candidates[randi() % candidates.size()]
		finale_id = f.get("id", "")
		finale_title = f.get("title", "")
		finale_flavor = f.get("flavor", "")
	_last_finale_id = finale_id
	_audio_ending(finale_id, false)
	# Evaluate achievements that fire on loss (sinkhole opens etc.).
	_evaluate_achievements("loss", finale_id)
	# Milestones — gauntlet_loss unlocks the 24-Hour Diner skin + the
	# Reversed BGM track. Per-arcana variant tracks which arcana you
	# lost on. Magician finales each have their own stinger key the
	# music catalog references, so unlock that too.
	SaveSystem.mark_unlocked("milestone:gauntlet_loss")
	SaveSystem.mark_unlocked("milestone:gauntlet_loss:" + _arcana_id)
	if _arcana_id == "magician" and finale_id != "":
		# Map finale-id → the catalog's stinger key. Finale ids come
		# from magician/finale.json; keys here mirror the catalog
		# entries added in the music-slot-definitions pass.
		var stinger_key: String = ""
		match finale_id:
			"the_maker_forgets_the_make": stinger_key = "milestone:magician_finale:maker_forgets"
			"the_maker_breaks":            stinger_key = "milestone:magician_finale:maker_breaks"
			"the_steamboat_sails":         stinger_key = "milestone:magician_finale:steamboat_sails"
			"the_river_takes_the_bank":    stinger_key = "milestone:magician_finale:river_takes_bank"
			"the_room_walked_out":         stinger_key = "milestone:magician_finale:room_walked_out"
			"shift_ends_behind":           stinger_key = "milestone:magician_finale:shift_ends"
			"inertia_max":                 stinger_key = "milestone:magician_finale:inertia_fallback"
		if stinger_key != "":
			SaveSystem.mark_unlocked(stinger_key)
	if _arcana_id == "priestess" and finale_id != "":
		# Priestess finale-id → milestone:priestess_finale:<key>.
		#
		# REWRITTEN 2026-09-11. The six ids this matched on
		# (the_reel_ran_out, the_listener_breaks, …) are not in
		# priestess/finale.json and never were — they came from an
		# earlier staging where the board was a recording booth. The
		# board is Elicia's bungalow now and its four finales are
		# below, so not one of these milestones could ever fire.
		# Matched by TRIGGER, which is the part that survived the
		# restaging: stagnation → the booked time ran out with
		# nothing worth keeping; doubt → the thing she made comes
		# back at her; three claimed → the room stopped waiting;
		# shift over → the night ran out.
		var p_key: String = ""
		match finale_id:
			"the_choose_your_own_didnt_render":
				p_key = "milestone:priestess_finale:session_empty"
			"the_pomegranate_hour_returned":
				p_key = "milestone:priestess_finale:listener_breaks"
			"the_audience_stopped_waiting":
				p_key = "milestone:priestess_finale:walked_out"
			"the_night_ran_out":
				p_key = "milestone:priestess_finale:shift_ends"
		if p_key != "":
			SaveSystem.mark_unlocked(p_key)
	GauntletState.record_loss(_arcana_id, _location_id, finale_id, _lore_tokens_collected)
	_clear_gauntlet_save()
	_last_outcome = "lost"
	_last_summary = {
		"arcana": _arcana_id,
		"location": _location_id,
		"scenario": _scenario_id,
		"finale_id": finale_id,
		"finale_title": finale_title,
		"reason": reason,
		"lore_tokens": _lore_tokens_collected,
		"final_sanity": _sanity,
		"final_inertia": _inertia,
		"final_hand": _hand_cards.duplicate(),
	}
	var cg_path: String = _loss_cg_path(finale_id)
	_show_end_screen(false, "REVERSED · " + finale_title, finale_flavor, cg_path)
	# game_ended fires when the player dismisses the end screen via
	# _on_leave — emitting it here would tear the scene down and the
	# player would never see the finale.


func _loss_cg_path(finale_id: String) -> String:
	var p := "res://assets/cg/gauntlet_%s_%s.png" % [_arcana_id, finale_id]
	if ResourceLoader.exists(p) or FileAccess.file_exists(p):
		return p
	match finale_id:
		"wipe_the_same_spot_forever":         return "res://assets/cg/fool_finale_wipe_forever.png"
		"twenty_four_hour_diner_of_the_soul": return "res://assets/cg/fool_finale_24_hour_diner.png"
		"the_empty_room":                     return "res://assets/cg/fool_finale_empty_room.png"
		"the_room_listens_back":              return "res://assets/cg/fool_finale_room_listens.png"
		"the_three_forty_seven_minute":       return "res://assets/cg/fool_finale_three_forty_seven.png"
	return ""


# ── Arcana bookend card (2026-07-19) ─────────────────────────────
# The 22 procedural title cards live in resources/games/gauntlet_cards/
# (gen_gauntlet_arcana_cards.py). Used twice: the scenario title-card
# overlay at run start, and the end-screen art fallback when the
# finale CG hasn't been generated.
var _arcana_card_cache: Texture2D = null
var _title_overlay: Control = null
# THE COACH · the first-night tutorial (GauntletCoach.gd), built from
# the setup's "tutorial" block. Shown automatically the first time a
# scenario with tips is played; "Show the tutorial tips" in How to Play
# brings it back.
const GauntletCoachScript := preload("res://scenes/games/GauntletCoach.gd")
var _coach: Control = null


func _coach_steps() -> Array:
	return ((_setup.get("tutorial", {}) as Dictionary).get("steps", []) as Array)


func _coach_record_key() -> String:
	return "gauntlet_tutorial:%s:%s" % [_arcana_id, _scenario_id]


func _coach_start_if_due(force: bool = false) -> void:
	if _game_over or _coach_steps().is_empty():
		return
	if _title_overlay != null and is_instance_valid(_title_overlay):
		return   # starts when the title card is dismissed
	if _coach != null and is_instance_valid(_coach):
		return
	if not force and bool(SaveSystem.get_record(_coach_record_key()).get("seen", false)):
		return
	_coach = GauntletCoachScript.new()
	_coach.setup(self, _coach_steps())
	_coach.finished.connect(func() -> void:
		SaveSystem.set_record(_coach_record_key(), {"seen": true}))
	add_child(_coach)


func _arcana_card_tex() -> Texture2D:
	# One deck for every tarot game: scripts/gauntlet/Deck.gd says what a card looks like.
	if _arcana_card_cache == null:
		_arcana_card_cache = (load("res://scripts/gauntlet/Deck.gd") as GDScript).call("face", _arcana_id) as Texture2D
	return _arcana_card_cache


# Scenario title card — the arcana card + setup title over a heavy
# dim, dismissed on any click. Shown once per run start; skipped
# silently when the card JSON is missing (fallback discipline).
func _show_arcana_title_card() -> void:
	var tex: Texture2D = _arcana_card_tex()
	if tex == null:
		# No card art — go straight to the board. The opening
		# narration is in the log panel either way.
		return
	if _title_overlay != null and is_instance_valid(_title_overlay):
		_title_overlay.queue_free()
	_title_overlay = Control.new()
	_title_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_title_overlay.z_index = 210
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.88)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	_title_overlay.add_child(dim)
	# CENTERING · a CenterContainer over the full rect, not hand math.
	# The old version anchored a VBoxContainer to PRESET_CENTER (which
	# gives it a 0×0 rect, so its children laid out ragged-left) and
	# then guessed the offset from card_h — the column landed
	# off-centre and could run off the bottom on a short viewport.
	# That is the "screen seems broken" on boot.
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_title_overlay.add_child(center)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 10)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	center.add_child(vb)
	var view: Vector2 = get_viewport_rect().size
	# The card takes at most half the height so the title, the loss
	# preview and the prompt all fit under it at any window size.
	var card_h: float = clampf(view.y * 0.46, 200.0, 400.0)
	var img := TextureRect.new()
	img.texture = tex
	img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	img.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	img.custom_minimum_size = Vector2(card_h * 0.65, card_h)
	img.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(img)
	var t := Label.new()
	t.text = String(_setup.get("title", ""))
	t.custom_minimum_size.x = 460.0
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t.add_theme_font_size_override("font_size", 24)
	t.add_theme_color_override("font_color", C_ACCENT)
	vb.add_child(t)
	var st := Label.new()
	st.text = String(_setup.get("subtitle", ""))
	st.custom_minimum_size.x = 460.0
	st.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	st.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	st.add_theme_font_size_override("font_size", 14)
	st.add_theme_color_override("font_color", C_TEXT)
	vb.add_child(st)
	# The scene-setting prose lives HERE now, on the one card the
	# player is already reading. It used to arrive as a second
	# full-screen FULL LOG modal chained off this card's dismissal,
	# so the first click never revealed the board — it swapped one
	# wall of text for another ("after a click, it goes to the log").
	var scene_line: String = String(_setup.get("scene_description", "")).strip_edges()
	if scene_line != "":
		var sc := Label.new()
		sc.text = scene_line
		sc.custom_minimum_size.x = 460.0
		sc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		sc.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		sc.add_theme_font_size_override("font_size", 12)
		sc.add_theme_color_override("font_color", Color(C_ACCENT.r, C_ACCENT.g, C_ACCENT.b, 0.82))
		vb.add_child(sc)
	# Named-loss preview — losses as pedagogy, surfaced BEFORE play.
	# The finale titles are the ways this reading goes wrong.
	var loss_titles: Array[String] = []
	for f_v in _finale_def.get("finales", []):
		var fd: Dictionary = f_v
		var lt2: String = String(fd.get("title", "")).strip_edges()
		if lt2 != "":
			loss_titles.append(lt2)
		if loss_titles.size() >= 4:
			break
	if not loss_titles.is_empty():
		var losses := Label.new()
		losses.text = "ways this goes wrong: " + " · ".join(loss_titles)
		losses.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		losses.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		losses.custom_minimum_size.x = 460.0
		losses.add_theme_font_size_override("font_size", 12)
		losses.add_theme_color_override("font_color", C_BAD)
		vb.add_child(losses)
	var hint := Label.new()
	hint.text = "— click, Enter or A to begin —"
	hint.custom_minimum_size.x = 460.0
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.add_theme_font_size_override("font_size", 12)
	hint.add_theme_color_override("font_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.55))
	vb.add_child(hint)
	dim.gui_input.connect(func(ev: InputEvent) -> void:
		if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed:
			_dismiss_title_card())
				# Dismissing the card lands you on the BOARD. The
				# opening narration is already in the side log and on
				# the card itself; it no longer opens a second modal.
	add_child(_title_overlay)
	SFXBank.play("card_flip", 0.8)


# THE READING · three tarot-flavored lines under the ending
# narrative, built from data the run already tracked (turn count,
# per-card play counts, the hand at the end, claimed visitors).
# Every line has a fallback so the reading never renders empty.
func _post_run_reading(won: bool) -> String:
	var lines: Array = []
	# I · the tempo
	var max_t: int = int(_setup.get("max_turns", 8))
	if won and _turn <= max_t / 2:
		lines.append("the tempo · %d of %d turns · you left before the room could form an opinion" % [_turn, max_t])
	elif won:
		lines.append("the tempo · %d of %d turns · it went the distance and so did you" % [_turn, max_t])
	elif _turn >= max_t:
		lines.append("the tempo · all %d turns spent · the clock was the one card you couldn't play around" % max_t)
	else:
		lines.append("the tempo · %d of %d turns · it ended before the clock did · that is its own answer" % [_turn, max_t])
	# II · the card of the run · most-played, ties broken by id sort
	var best_id: String = ""
	var best_n: int = 0
	var played_ids: Array = _cards_played_this_run.keys()
	played_ids.sort()
	for cid_v in played_ids:
		var n: int = int(_cards_played_this_run[cid_v])
		if n > best_n:
			best_n = n
			best_id = String(cid_v)
	if best_id != "":
		var best_title: String = String((_action_cards.get(best_id, {}) as Dictionary).get("title", best_id)).to_upper()
		lines.append("the card of the run · %s · played %d times · when you didn't know what to do, you knew what to do" % [best_title, best_n])
	else:
		lines.append("the card of the run · none · you played the room, not the hand")
	# III · the card never played, else the claimed, else clean hands
	var unplayed: String = ""
	for cid_v in _hand_cards:
		var cid: String = String(cid_v)
		if int(_cards_played_this_run.get(cid, 0)) == 0:
			unplayed = cid
			break
	if unplayed != "":
		var un_title: String = String((_action_cards.get(unplayed, {}) as Dictionary).get("title", unplayed)).to_upper()
		lines.append("the card never played · %s · it sat in your hand all shift, saying nothing · some cards are company" % un_title)
	elif _claimed_visitors_count > 0:
		lines.append("the claimed · %d visitor%s the room took · their names stay on the schedule" % [
				_claimed_visitors_count, "" if _claimed_visitors_count == 1 else "s"])
	else:
		lines.append("the hand · every card you held, you played · nothing wasted, nothing spared")
	# IV · the card · this arcana's record across runs (the tempo row,
	# design pillar 2026-09-19): runs, wins, the best clock. Kept in
	# SaveSystem records so the board remembers between sessions.
	lines.append(_arcana_record_line(won))
	return "\n\n[color=#c8a842][b]· THE READING ·[/b]\n%s[/color]" % "\n".join(lines)


func _arcana_record_line(won: bool) -> String:
	var key: String = "gauntlet:" + _arcana_id
	var rec: Dictionary = SaveSystem.get_record(key)
	var runs: int = int(rec.get("runs", 0)) + 1
	var wins: int = int(rec.get("wins", 0)) + (1 if won else 0)
	var best: int = int(rec.get("best_turns", 0))
	var new_best: bool = false
	if won and (best == 0 or _turn < best):
		best = _turn
		new_best = runs > 1
	rec["runs"] = runs
	rec["wins"] = wins
	rec["best_turns"] = best
	rec["last_turns"] = _turn
	rec["last_won"] = won
	SaveSystem.set_record(key, rec)
	var max_t: int = int(_setup.get("max_turns", 8))
	if runs == 1:
		return "the card · first run · the room will remember the next one"
	if new_best:
		return "the card · a new best · %d of %d turns · %d run%s, %d won" % [best, max_t, runs, "" if runs == 1 else "s", wins]
	if best > 0:
		return "the card · best %d of %d turns · %d runs, %d won" % [best, max_t, runs, wins]
	return "the card · %d runs, none won yet · the room is still forming its opinion" % runs


func _show_end_screen(won: bool, title: String, body: String, cg_path: String = "") -> void:
	if _end_overlay != null:
		_end_overlay.queue_free()
	_end_overlay = Control.new()
	_end_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_end_overlay.z_index = 200
	# Heavy dim — cinematic.
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.92)
	dim.top_level = true
	dim.position = Vector2.ZERO
	dim.size = get_viewport_rect().size
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	_end_overlay.add_child(dim)
	# Centered ~80% cinematic panel, large image + text below.
	var view: Vector2 = get_viewport_rect().size
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", _make_panel_style())
	panel.size = Vector2(min(view.x * 0.84, 980.0), min(view.y * 0.88, 680.0))
	panel.position = (view - panel.size) * 0.5
	_end_overlay.add_child(panel)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 12)
	panel.add_child(vb)
	# CG image at the top (or a placeholder bar if missing) — gives
	# the finale weight even before art is generated.
	var cg_tex: Texture2D = _load_texture_silent(cg_path) if cg_path != "" else null
	var cg_panel := PanelContainer.new()
	cg_panel.add_theme_stylebox_override("panel", _make_panel_style())
	cg_panel.custom_minimum_size = Vector2(0, 340)
	cg_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.add_child(cg_panel)
	# CG art → arcana bookend card → last-resort dev note. The card
	# fallback means a player NEVER sees pipeline instructions.
	if cg_tex == null:
		cg_tex = _arcana_card_tex()
	if cg_tex:
		var img := TextureRect.new()
		img.texture = cg_tex
		img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		img.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		img.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		img.size_flags_vertical = Control.SIZE_EXPAND_FILL
		cg_panel.add_child(img)
	else:
		var ph := Label.new()
		ph.text = "(finale art missing: %s)" % cg_path
		ph.add_theme_color_override("font_color", Color(C_TEXT.r, C_TEXT.g, C_TEXT.b, 0.40))
		ph.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		ph.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		ph.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		ph.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		cg_panel.add_child(ph)
	# Title — large, color-coded
	var t := Label.new()
	t.text = title
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t.add_theme_color_override("font_color", C_GOOD if won else C_BAD)
	t.add_theme_font_size_override("font_size", 26)
	vb.add_child(t)
	# Round 5: a win gets its ceremony — a warm rim on the panel, the
	# title landing with a small punch, and the faces of everyone you
	# connected with, in the order you met them.
	if won:
		var wsb: StyleBox = panel.get_theme_stylebox("panel")
		if wsb is StyleBoxFlat:
			var wsb2: StyleBoxFlat = (wsb as StyleBoxFlat).duplicate()
			wsb2.border_color = Color(1.0, 0.80, 0.48)
			wsb2.set_border_width_all(2)
			wsb2.shadow_color = Color(1.0, 0.75, 0.40, 0.30)
			wsb2.shadow_size = 22
			panel.add_theme_stylebox_override("panel", wsb2)
		if not _connections_made.is_empty():
			var met := HBoxContainer.new()
			met.alignment = BoxContainer.ALIGNMENT_CENTER
			met.add_theme_constant_override("separation", 10)
			vb.add_child(met)
			for mv in _connections_made.slice(0, 8):
				var mvid: String = String(mv)
				var col := VBoxContainer.new()
				col.add_theme_constant_override("separation", 2)
				var ftr := TextureRect.new()
				var ftex: Texture2D = _fp_cast_faces.get(mvid, null)
				ftr.texture = ftex if ftex != null else _visitor_face_texture(mvid)
				ftr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
				ftr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
				ftr.custom_minimum_size = Vector2(56, 56)
				col.add_child(ftr)
				var fl := Label.new()
				fl.text = String((_visitors_def.get(mvid, {}) as Dictionary).get("name", mvid)).get_slice(" (", 0).left(16)
				fl.add_theme_font_size_override("font_size", 10)
				fl.add_theme_color_override("font_color", Color(1.0, 0.86, 0.62))
				fl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
				col.add_child(fl)
				met.add_child(col)
		t.pivot_offset = Vector2(panel.size.x * 0.5, 16)
		t.scale = Vector2(1.18, 1.18)
		var tp := create_tween()
		tp.tween_interval(0.35)
		tp.tween_property(t, "scale", Vector2.ONE, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	# Narrative + lore tokens, scrollable so long endings fit
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vb.add_child(scroll)
	var b := RichTextLabel.new()
	b.bbcode_enabled = true
	b.fit_content = true
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.text = "[i]%s[/i]" % body + _post_run_reading(won)
	b.add_theme_color_override("default_color", C_TEXT)
	b.add_theme_font_size_override("normal_font_size", 13)
	scroll.add_child(b)
	# Buttons
	var actions := HBoxContainer.new()
	actions.add_theme_constant_override("separation", 10)
	vb.add_child(actions)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	actions.add_child(spacer)
	var btn := Button.new()
	# Leave the room you're in: "Leave the Diner" closed the run on a
	# riverboat, a casino and a lighthouse alike.
	btn.text = "Leave the Diner" if _location_id == "dambrosios" else "Step outside"
	btn.add_theme_font_size_override("font_size", 14)
	btn.custom_minimum_size = Vector2(180, 36)
	btn.pressed.connect(_on_leave)
	actions.add_child(btn)
	add_child(_end_overlay)
	# Fade-in for cinematic feel
	_end_overlay.modulate = Color(1, 1, 1, 0)
	var t_in := create_tween()
	t_in.tween_property(_end_overlay, "modulate:a", 1.0, 0.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)


func _on_leave() -> void:
	# Snap the BGM bus back to neutral so the menu / next scene
	# doesn't inherit a muffled / distorted room.
	if _audio_manipulator != null and is_instance_valid(_audio_manipulator):
		_audio_manipulator.reset()
	# Quiesce the FP SubViewport BEFORE this tree is freed. Freeing a
	# live own-world SubViewport (the ~3k-node locale, UPDATE_ALWAYS)
	# in the same frame it renders has crashed the Compatibility
	# renderer on the Deck when leaving a gauntlet.
	if _cached_fp_vp != null and is_instance_valid(_cached_fp_vp):
		_cached_fp_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	if _cached_fp_vc != null and is_instance_valid(_cached_fp_vc):
		_cached_fp_vc.visible = false
	visible = false
	# Emit the real outcome captured at win/loss time. If the player
	# left before either fired, defaults are "leave" / {}.
	game_ended.emit(_last_outcome, _last_summary)
	queue_free()


# ── Mid-run save state ──────────────────────────────────────────
# Tier 2 audit gap: the gauntlet had zero save state; mid-run quit
# lost everything. Now: autosave on phase transition; resume on
# next start_scenario for the same arcana+scenario. The save lives
# at user://saves/gauntlet/<arcana>_<scenario>.json and stores
# enough state that the player can pick up where they left off.
# Complex sub-state (visitor positions, tableau stock, gravity
# deck order) is included; design data (cards / setups / decks)
# is reloaded from JSON on resume.
const GAUNTLET_SAVE_DIR := "user://saves/gauntlet/"
# ── Run Ledger (Wave 2 · cross-scenario memory) ─────────────────────
# A persistent, across-runs record: lore / leap / visitor-connection
# tokens with the moment they were earned, per-scenario win/loss
# records, the win streak, banked doctrine (the reserved cross-arcana
# sub-token) and banked insight (the drafting currency). Lives in its
# OWN file — never overloads the per-run save — and is written at run
# end, win AND loss. Tokens carried forward become `requires_token`
# conditions on visitors / thresholds / cards in later scenarios.
const RUN_LEDGER_PATH := GAUNTLET_SAVE_DIR + "ledger.json"
const RUN_LEDGER_VERSION := 1


func _gauntlet_save_path() -> String:
	return GAUNTLET_SAVE_DIR + ("%s_%s.json" % [_arcana_id, _scenario_id])


func _collect_run_state() -> Dictionary:
	return {
		"save_version":      1,
		"arcana":             _arcana_id,
		"scenario":           _scenario_id,
		"location":           _location_id,
		"hand_setup":         _hand_id,
		"reversed":           _reversed_mode,
		"phase":              int(_phase),
		"turn":               _turn,
		"time":               _time,
		"next_time_reset":    _next_time_reset,
		"inertia":            _inertia,
		"sanity":             _sanity,
		"sanity_max":         _sanity_max,
		"stagnation":         _stagnation,
		"doubt":              _doubt,
		"player_pos":         _player_pos,
		"places_visited":     _places_visited,
		"hand_cards":         _hand_cards,
		"tableau_stock":      _tableau_stock,
		"inventory":          _inventory,
		"visitors_state":     _visitors_state,
		"gravity_draw_pile":  _gravity_draw_pile,
		"gravity_discard":    _gravity_discard_pile,
		"gravity_last":       _gravity_last_drawn,
		"gravity_recycles":   _gravity_recycle_count,
		"lore_tokens":        _lore_tokens_collected,
		# v2 · Run Ledger — this run's pending token entries (with
		# their earn-moment metadata) + whether the pre-run draft's
		# doubt penalty already applied.
		"ledger_pending":     _ledger_pending_tokens,
		"draft_used":         _draft_used_this_run,
		# v3 (2026-12-20) · what a resumed run used to lose: every
		# connection (the win count read 0 after a resume), the
		# assembled bindle, the flags and counters, what's left in each
		# pile, and the per-arcana currencies.
		"extra":              _save_extra(),
	}


const _SAVE_EXTRA_VARS := [
	"_flags", "_meta", "_connections_made", "_bindle_assembled", "_pile_state",
	"_call_faith_count", "_stagnation_per_turn", "_doubt_max", "_inspiration",
	"_piece_progress", "_pieces_completed", "_wip_progress", "_steamboat_progress",
	"_master_reel", "_insight", "_episode_states", "_episodes_advanced_this_run",
	"_cast_crew_sit_with_count", "_bloom", "_harvest", "_authority", "_ledger",
	"_doctrine", "_signal", "_sync", "_verb", "_lovers_partner_id", "_miles", "_fuel",
	"_order_pending", "_played_this_turn", "_basic_played_on",
]


func _save_extra() -> Dictionary:
	var out: Dictionary = {}
	for k: String in _SAVE_EXTRA_VARS:
		if k in self:
			out[k] = get(k)
	return out


func _apply_run_state(d: Dictionary) -> void:
	# Restore the run from a save dict. Called after _init_run() so
	# we overwrite the freshly-initialized state with the saved one.
	# Type-cast carefully — JSON.parse turns ints into floats, so we
	# coerce everywhere.
	_phase            = int(d.get("phase", Phase.ACTION))
	_turn             = int(d.get("turn", 1))
	_time             = int(d.get("time", 4))
	_next_time_reset  = int(d.get("next_time_reset", _time))
	_inertia          = int(d.get("inertia", 0))
	_sanity           = int(d.get("sanity", 5))
	_sanity_max       = int(d.get("sanity_max", 5))
	_stagnation       = int(d.get("stagnation", 0))
	_doubt            = int(d.get("doubt", 0))
	_player_pos       = String(d.get("player_pos", "counter"))
	_places_visited   = d.get("places_visited", {})
	_hand_cards       = d.get("hand_cards", [])
	_tableau_stock    = d.get("tableau_stock", {})
	_inventory        = d.get("inventory", [])
	_visitors_state   = d.get("visitors_state", {})
	_gravity_draw_pile    = d.get("gravity_draw_pile", [])
	_gravity_discard_pile = d.get("gravity_discard", [])
	_gravity_last_drawn   = d.get("gravity_last", {})
	_gravity_recycle_count = int(d.get("gravity_recycles", 0))
	_lore_tokens_collected = d.get("lore_tokens", [])
	_ledger_pending_tokens = d.get("ledger_pending", [])
	_draft_used_this_run   = bool(d.get("draft_used", false))
	var ex: Dictionary = d.get("extra", {})
	for k in ex:
		if String(k) in _SAVE_EXTRA_VARS:
			var cur: Variant = get(String(k))
			var val: Variant = ex[k]
			if cur is int:
				val = int(val)
			elif cur is bool:
				val = bool(val)
			set(String(k), val)


func _write_gauntlet_save() -> void:
	# Only save if a real run is in progress.
	if _game_over:
		return
	if _arcana_id == "" or _scenario_id == "":
		return
	DirAccess.make_dir_recursive_absolute(GAUNTLET_SAVE_DIR)
	var f := FileAccess.open(_gauntlet_save_path(), FileAccess.WRITE)
	if f == null:
		push_warning("[Gauntlet] could not write save to %s" % _gauntlet_save_path())
		return
	f.store_string(JSON.stringify(_collect_run_state(), "  "))


const GAUNTLET_SAVE_VERSION := 1


func _try_load_gauntlet_save() -> bool:
	# Returns true if a save existed for this arcana+scenario AND
	# was loaded successfully. Caller (_ready) should skip the
	# fresh-state intro log lines when this returns true.
	var path: String = _gauntlet_save_path()
	if not FileAccess.file_exists(path):
		return false
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return false
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		return false
	var d: Dictionary = parsed
	# Sanity check — refuse to load a save that doesn't match this
	# arcana + scenario (shouldn't happen since the path is keyed
	# by them, but a manual file copy could trip it).
	if String(d.get("arcana", "")) != _arcana_id or String(d.get("scenario", "")) != _scenario_id:
		return false
	# Version gate. Currently v1. When a breaking change lands, add
	# an explicit migration branch here and bump GAUNTLET_SAVE_VERSION.
	# For now: refuse to load future-version saves rather than crash
	# on missing fields we can't infer.
	var save_v: int = int(d.get("save_version", 1))
	if save_v > GAUNTLET_SAVE_VERSION:
		push_warning("[Gauntlet] save v%d newer than engine v%d for %s/%s — refusing to load" %
			[save_v, GAUNTLET_SAVE_VERSION, _arcana_id, _scenario_id])
		return false
	# Older versions load through as-is · the _apply_run_state uses
	# .get(field, default) throughout so any newly-added field is
	# populated with a sensible default when it's missing from an
	# older save. This is additive-forward-compat by construction.
	_apply_run_state(d)
	return true


func _clear_gauntlet_save() -> void:
	# Called on win/loss to remove the save so the next start of
	# the same scenario gets a fresh run. Also called by the player
	# from any "restart this scenario" affordance the UI exposes.
	var path: String = _gauntlet_save_path()
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(path)


# ═══════════════════════════════════════════════════════════════════
# ARCADE ATTRACT MODE · game grammar row 1 (2026-09-07)
# ═══════════════════════════════════════════════════════════════════
# The bible's arcana register is "swampy + arcade". An arcade cabinet
# left alone runs its attract loop: after ATTRACT_AFTER seconds with
# no input the board keeps playing to itself — a banner cycles the
# scenario's title, its subtitle, INSERT COIN, the turn count; the
# locale's mood strata step every ATTRACT_MOOD_SECONDS (the cabinet's
# colour cycle); THE TRIP pushes to 1.3. Any key, button or real
# mouse move wakes it: the banner fades, the mood returns to what it
# was, the trip resets. The banner is HUD inside a game surface
# ("ui" group, honours F4); nothing here consumes input.
const ATTRACT_AFTER: float = 45.0
const ATTRACT_LINE_SECONDS: float = 4.0
const ATTRACT_MOOD_SECONDS: float = 9.0
const _FPC_SCRIPT = preload("res://scripts/FirstPersonController.gd")
var _attract_idle: float = 0.0
var _attract_on: bool = false
var _attract_panel: PanelContainer = null
var _attract_label: Label = null
var _attract_line_t: float = 0.0
var _attract_mood_t: float = 0.0
var _attract_line_i: int = 0
var _attract_mood_before: String = ""


var _f4_last: int = -1   # last FirstPersonController.hud_visible seen (-1 = never)


# F4 on the gauntlet: hide the panels floating over the room (top bar,
# visitors column, log + hand dock, board tab, edge shading, tips) so
# a screenshot is just the room; F4 again brings them back.
func _sync_f4_hud() -> void:
	var vis: bool = bool(_FPC_SCRIPT.hud_visible)
	if int(vis) == _f4_last:
		return
	_f4_last = int(vis)
	for n in [_top_bar_panel, _right_column, _bottom_strip, _board_header_panel, _hud_shade, _coach]:
		if n != null and is_instance_valid(n):
			(n as CanvasItem).visible = vis


func _process(delta: float) -> void:
	_sync_f4_hud()
	if _pad_mode:
		_pad_tick()
	if _attract_on:
		_attract_line_t += delta
		if _attract_line_t >= ATTRACT_LINE_SECONDS:
			_attract_line_t = 0.0
			_attract_line_i += 1
			_attract_show_line()
		_attract_mood_t += delta
		if _attract_mood_t >= ATTRACT_MOOD_SECONDS:
			_attract_mood_t = 0.0
			var mc: Node = _attract_mood_cycler()
			if mc != null and mc.has_method("action_cycle_mood"):
				mc.call("action_cycle_mood", 1)
		return
	_attract_idle += delta
	if _attract_idle >= ATTRACT_AFTER:
		_attract_begin()


# ── PAD PLAY (2026-12-20) ────────────────────────────────────────
# The board was cursor-only on a pad (CONTROLLER playbook W2 deferral):
# every _render rebuilt the hand, so any focus the d-pad found was freed
# a moment later. Now, while a pad is in use, the focused card is
# remembered by id and re-taken after each rebuild, a modal takes focus
# on its main button, and X (E) ends the phase. A then plays the
# focused card through the same card view a click opens.
var _pad_mode: bool = false
var _pad_focus_key: String = ""


# The destination pickers are PopupMenus: their own windows, which take
# Enter but not the pad's A (see _unhandled_input). Give them A, start
# them on their first row, and open them mid-board rather than at a
# mouse position a pad player never set.
func _pad_wire_popup(popup: PopupMenu) -> void:
	# A picks the focused item through ui_accept (project.godot).
	if _pad_mode:
		popup.about_to_popup.connect(func() -> void:
			var vr: Vector2 = get_viewport_rect().size
			popup.position = Vector2i(int(vr.x * 0.35), int(vr.y * 0.3))
			popup.set_focused_item(0))


func _pad_modal() -> Node:
	for nm in ["drawn_card_modal", "pane_modal_dim"]:
		var m: Node = get_node_or_null(nm)
		if m != null and is_instance_valid(m) and not m.is_queued_for_deletion():
			return m
	return null


func _pad_tick() -> void:
	var owner_c: Control = get_viewport().gui_get_focus_owner()
	var modal: Node = _pad_modal()
	if modal != null:
		if owner_c == null or not modal.is_ancestor_of(owner_c):
			var def: Button = _pad_find_button(modal, true)
			if def == null:
				def = _pad_find_button(modal, false)
			if def != null:
				def.grab_focus()
		return
	if owner_c == null or not owner_c.is_visible_in_tree():
		_pad_restore_focus()


func _pad_find_button(n: Node, want_default: bool) -> Button:
	if n is Button:
		var b := n as Button
		if b.is_visible_in_tree() and not b.disabled and b.focus_mode != Control.FOCUS_NONE \
				and (not want_default or b.has_meta("pad_default")):
			return b
	for c in n.get_children():
		var r: Button = _pad_find_button(c, want_default)
		if r != null:
			return r
	return null


func _pad_restore_focus() -> void:
	if not _pad_mode or _game_over or _pad_modal() != null:
		return
	if _title_overlay != null and is_instance_valid(_title_overlay):
		return
	var first: Button = null
	var fallback: Button = null
	var box: Node = _tableau_box if _phase == Phase.PLANNING else _hand_box
	if box != null:
		for tile in box.get_children():
			if tile.is_queued_for_deletion():
				continue
			for b in tile.get_children():
				if b is Button and (b as Button).is_visible_in_tree():
					if String((b as Button).get_meta("pad_key", "")) == _pad_focus_key and _pad_focus_key != "":
						(b as Button).grab_focus()
						return
					if fallback == null:
						fallback = b
					if first == null and not (b as Button).disabled:
						first = b
	if first != null:
		first.grab_focus()
	elif fallback != null:
		fallback.grab_focus()
	elif _advance_btn != null:
		_advance_btn.grab_focus()


func _input(event: InputEvent) -> void:
	# Which hand is on the controls decides whether the board keeps a
	# focused card for the d-pad (a mouse player never sees a ring).
	if event is InputEventJoypadButton or (event is InputEventJoypadMotion and absf((event as InputEventJoypadMotion).axis_value) > 0.5):
		if not _pad_mode:
			_pad_mode = true
			call_deferred("_pad_restore_focus")
	elif event is InputEventMouseMotion and event.device != 97 and (event as InputEventMouseMotion).relative.length() > 4.0:
		_pad_mode = false
	var wake: bool = event is InputEventKey or event is InputEventMouseButton or event is InputEventJoypadButton
	if not wake and event is InputEventMouseMotion:
		wake = (event as InputEventMouseMotion).relative.length() > 2.0
	if not wake:
		return
	_attract_idle = 0.0
	if _attract_on:
		_attract_end()


func _attract_mood_cycler() -> Node:
	if _gauntlet_bg3d == null or not is_instance_valid(_gauntlet_bg3d):
		return null
	if not _gauntlet_bg3d.has_method("get_locale_mood_cycler"):
		return null
	var mc: Variant = _gauntlet_bg3d.call("get_locale_mood_cycler")
	if mc is Node:
		return mc as Node
	return null


func _attract_lines() -> Array[String]:
	var title: String = String(_setup.get("title", "THE LEAP"))
	var subtitle: String = String(_setup.get("subtitle", ""))
	var out: Array[String] = ["TAROT GAUNTLET   ·   " + title]
	if subtitle != "":
		out.append(subtitle)
	out.append("INSERT COIN   ·   press any key to keep playing")
	out.append("TURN %d   ·   the room is waiting" % maxi(_turn, 1))
	return out


func _attract_show_line() -> void:
	if _attract_label == null:
		return
	var lines: Array[String] = _attract_lines()
	_attract_label.text = "  " + lines[_attract_line_i % lines.size()] + "  "
	if _attract_panel != null:
		var view: Vector2 = get_viewport_rect().size
		_attract_panel.reset_size()
		_attract_panel.position = Vector2((view.x - _attract_panel.size.x) * 0.5, 50.0)


func _attract_begin() -> void:
	_attract_on = true
	_attract_line_t = 0.0
	_attract_mood_t = 0.0
	_attract_line_i = 0
	_attract_panel = PanelContainer.new()
	_attract_panel.name = "AttractBanner"
	_attract_panel.add_theme_stylebox_override("panel", _make_panel_style())
	_attract_panel.z_index = 90
	_attract_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_attract_panel.add_to_group("ui")
	_attract_panel.visible = bool(_FPC_SCRIPT.hud_visible)
	add_child(_attract_panel)
	_attract_label = Label.new()
	_attract_label.add_theme_color_override("font_color", C_ACCENT)
	_attract_label.add_theme_font_size_override("font_size", 16)
	_attract_panel.add_child(_attract_label)
	_attract_show_line()
	_attract_panel.modulate = Color(1, 1, 1, 0)
	var t: Tween = create_tween()
	t.tween_property(_attract_panel, "modulate:a", 1.0, 0.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	# the cabinet's colour cycle starts from the mood the room was in
	var mc: Node = _attract_mood_cycler()
	if mc != null:
		var moods: Variant = mc.get("MOODS")
		var idx: int = int(mc.get("current_index"))
		if moods is Array and idx >= 0 and idx < (moods as Array).size():
			var entry: Dictionary = (moods as Array)[idx]
			_attract_mood_before = String(entry.get("name", ""))
	var trip: Node = get_node_or_null("/root/TripSync")
	if trip != null and trip.has_method("apply_trip_cue"):
		trip.call("apply_trip_cue", "1.3")
	_log_line("[color=#7c8398][i]· the cabinet runs its attract loop.[/i][/color]")


func _attract_end() -> void:
	_attract_on = false
	if _attract_panel != null and is_instance_valid(_attract_panel):
		var p: PanelContainer = _attract_panel
		var t: Tween = create_tween()
		t.tween_property(p, "modulate:a", 0.0, 0.3).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		t.tween_callback(p.queue_free)
	_attract_panel = null
	_attract_label = null
	var mc: Node = _attract_mood_cycler()
	if mc != null and _attract_mood_before != "" and mc.has_method("apply_style_or_mood"):
		mc.call("apply_style_or_mood", _attract_mood_before)
	var trip: Node = get_node_or_null("/root/TripSync")
	if trip != null and trip.has_method("apply_trip_cue"):
		trip.call("apply_trip_cue", "reset")




static func _run_ledger_defaults() -> Dictionary:
	return {
		"version": RUN_LEDGER_VERSION,
		"tokens": {},           # token_id → [{kind, scenario_id, arcana, source_visitor_id, timestamp, moment}]
		"records": {},          # "<arcana>/<scenario_id>" → {wins, losses}
		"streak": {"current": 0, "best": 0},
		"doctrine": 0,          # reserved cross-arcana sub-token (Paul → Nicola)
		"insight": 0,           # drafting currency · +1 per won run
		"drafted_cards": {},    # hand_id → [cid] (the one editable slot)
		"removed_cards": {},    # hand_id → [cid] (persistent cuts)
	}


# Read the ledger off disk without a game instance — the gallery /


# Read the ledger off disk without a game instance — the gallery /
# scenario picker can surface per-scenario records through this.
static func read_run_ledger() -> Dictionary:
	var out: Dictionary = _run_ledger_defaults()
	if not FileAccess.file_exists(RUN_LEDGER_PATH):
		return out
	var f := FileAccess.open(RUN_LEDGER_PATH, FileAccess.READ)
	if f == null:
		return out
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	if typeof(parsed) == TYPE_DICTIONARY:
		# Merge into defaults so older ledgers don't crash on new keys.
		for k in (parsed as Dictionary):
			out[k] = (parsed as Dictionary)[k]
	return out


func _load_run_ledger() -> void:
	_run_ledger = read_run_ledger()


func _write_run_ledger() -> void:
	DirAccess.make_dir_recursive_absolute(GAUNTLET_SAVE_DIR)
	var f := FileAccess.open(RUN_LEDGER_PATH, FileAccess.WRITE)
	if f == null:
		push_warning("[Gauntlet] could not write run ledger to %s" % RUN_LEDGER_PATH)
		return
	f.store_string(JSON.stringify(_run_ledger, "  "))


func _ledger_record_key() -> String:
	return "%s/%s" % [_arcana_id, _scenario_id]


# Run Ledger (Wave 2) — a setup thresholds[] entry may declare
# requires_token: the exit only opens for a player whose ledger (or
# current run) holds that token. Thresholds without the field are
# unaffected.
func _threshold_token_locked(pos: String) -> bool:
	for t_v in _setup.get("thresholds", []):
		var t: Dictionary = t_v
		if String(t.get("id", "")) != pos:
			continue
		var tok: String = String(t.get("requires_token", ""))
		return tok != "" and not _ledger_has_token(tok)
	return false


# Pomegranate Hour: the index of an episode state on the six-step


func _ledger_insight() -> int:
	return int(_run_ledger.get("insight", 0))


# True if the named token is held — committed in a previous run OR
# earned in this one (pending / lore list). The predicate behind
# requires_token on cards, visitors and thresholds.
func _ledger_has_token(token: String) -> bool:
	if token == "":
		return false
	if token in _lore_tokens_collected:
		return true
	for p_v in _ledger_pending_tokens:
		if String((p_v as Dictionary).get("token", "")) == token:
			return true
	return (_run_ledger.get("tokens", {}) as Dictionary).has(token)


# Buffer a token earn-moment for commit at run end. One entry per
# token per run — re-earning the same token doesn't double-log it.
func _ledger_note_token(token: String, kind: String, source_vid: String, moment: String) -> void:
	if token == "":
		return
	for p_v in _ledger_pending_tokens:
		if String((p_v as Dictionary).get("token", "")) == token:
			return
	_ledger_pending_tokens.append({
		"token": token,
		"kind": kind,
		"scenario_id": _scenario_id,
		"arcana": _arcana_id,
		"source_visitor_id": source_vid,
		"timestamp": Time.get_datetime_string_from_system(true),
		"moment": moment,
	})


# The single ledger write point — called from _trigger_win AND
# _trigger_loss. Commits pending token entries, bumps the scenario
# record + streak, banks doctrine, and awards insight on wins.
func _ledger_commit_run(won: bool) -> void:
	var tokens: Dictionary = _run_ledger.get("tokens", {})
	for p_v in _ledger_pending_tokens:
		var entry: Dictionary = p_v
		var tid: String = String(entry.get("token", ""))
		if tid == "":
			continue
		var moments: Array = tokens.get(tid, [])
		moments.append(entry)
		tokens[tid] = moments
	_run_ledger["tokens"] = tokens
	_ledger_pending_tokens.clear()
	var records: Dictionary = _run_ledger.get("records", {})
	var rec: Dictionary = records.get(_ledger_record_key(), {"wins": 0, "losses": 0})
	if won:
		rec["wins"] = int(rec.get("wins", 0)) + 1
	else:
		rec["losses"] = int(rec.get("losses", 0)) + 1
	records[_ledger_record_key()] = rec
	_run_ledger["records"] = records
	var streak: Dictionary = _run_ledger.get("streak", {"current": 0, "best": 0})
	if won:
		streak["current"] = int(streak.get("current", 0)) + 1
		streak["best"] = max(int(streak.get("best", 0)), int(streak["current"]))
	else:
		streak["current"] = 0
	_run_ledger["streak"] = streak
	# Doctrine banks cross-arcana regardless of outcome — the sermons
	# stick whether or not the run went well.
	if _doctrine > 0:
		_run_ledger["doctrine"] = int(_run_ledger.get("doctrine", 0)) + _doctrine
	# Insight — the drafting currency — is earned by WINNING runs.
	if won:
		_run_ledger["insight"] = _ledger_insight() + 1
	_write_run_ledger()


# One-line cross-run record for the run-start log. Empty string on a
# fresh install so the opening log stays clean.
func _ledger_scenario_record_line() -> String:
	var records: Dictionary = _run_ledger.get("records", {}) as Dictionary
	if records.is_empty():
		return ""
	var streak: Dictionary = _run_ledger.get("streak", {}) as Dictionary
	var cur: int = int(streak.get("current", 0))
	var streak_s: String = ("  ·  win streak %d" % cur) if cur > 0 else ""
	var rec: Dictionary = records.get(_ledger_record_key(), {}) as Dictionary
	if rec.is_empty():
		return "Ledger · first attempt at this room.%s" % streak_s
	return "Ledger · this room's record: %dW / %dL.%s" % [
		int(rec.get("wins", 0)), int(rec.get("losses", 0)), streak_s]


# Doctrine carry — the first explicit cross-arcana penalty. Applied
# on FRESH Empress runs only (resumed saves already absorbed it);
# starting the run spends the whole bank even when the cap trims
# what actually lands on the dial.
func _apply_doctrine_carry() -> void:
	if _arcana_id != "empress":
		return
	var banked: int = int(_run_ledger.get("doctrine", 0))
	if banked <= 0:
		return
	var applied: int = min(banked, DOCTRINE_DOUBT_CAP)
	_doubt += applied
	_run_ledger["doctrine"] = 0
	_write_run_ledger()
	_log_line("[color=#c8333c][i]Paul's sermons carry — Doctrine %d compounds your Doubt (+%d).[/i][/color]" %
		[banked, applied])


func _make_ledger_heading(text: String) -> Label:
	var lbl := Label.new()
	lbl.text = "  " + text
	lbl.add_theme_color_override("font_color", C_ACCENT)
	lbl.add_theme_font_size_override("font_size", 12)
	return lbl


# Mouse-over payload for a wax seal — every moment the token was
# earned: chapter, scenario, source visitor, timestamp, the beat.
func _ledger_moment_tooltip(moments: Array) -> String:
	var lines: PackedStringArray = []
	for m_v in moments:
		var m: Dictionary = m_v
		var line: String = "%s · %s" % [
			String(m.get("arcana", "?")).replace("_", " "),
			String(m.get("scenario_id", "?")).replace("_", " ")]
		var src: String = String(m.get("source_visitor_id", ""))
		if src != "":
			line += " · from %s" % src.replace("_", " ")
		var ts: String = String(m.get("timestamp", ""))
		if ts != "":
			line += " · %s" % ts
		var moment: String = String(m.get("moment", ""))
		if moment != "":
			line += "\n    %s" % moment
		lines.append(line)
	return "\n".join(lines)


# The wax-seal page — accumulated tokens grouped by chapter, with the
# per-scenario records and banked currencies up top. Mouse-over a
# seal to see the moment(s) it was earned.
func _build_ledger_modal_body() -> Control:
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 6)
	var head := RichTextLabel.new()
	head.bbcode_enabled = true
	head.fit_content = true
	head.add_theme_color_override("default_color", C_TEXT)
	head.add_theme_font_size_override("normal_font_size", 12)
	var streak: Dictionary = _run_ledger.get("streak", {}) as Dictionary
	head.text = ("[color=#c8a268]Everything the runs remember. Sealed at every run's end — win and loss alike.[/color]\n" +
		"Win streak: [b]%d[/b] (best %d)   ·   Insight banked: [b]%d[/b] ✦   ·   Doctrine banked: [b]%d[/b]" % [
			int(streak.get("current", 0)), int(streak.get("best", 0)),
			_ledger_insight(), int(_run_ledger.get("doctrine", 0))])
	vb.add_child(head)
	# Per-scenario records — the picker-facing surface.
	var records: Dictionary = _run_ledger.get("records", {}) as Dictionary
	if not records.is_empty():
		vb.add_child(HSeparator.new())
		vb.add_child(_make_ledger_heading("RECORDS · per scenario"))
		var rec_keys: Array = records.keys()
		rec_keys.sort()
		for rk in rec_keys:
			var rec: Dictionary = records[rk] as Dictionary
			var r_lbl := Label.new()
			var here: bool = String(rk) == _ledger_record_key()
			r_lbl.text = "  %s %s — %dW / %dL" % [
				"›" if here else "·",
				String(rk).replace("_", " "),
				int(rec.get("wins", 0)), int(rec.get("losses", 0))]
			r_lbl.add_theme_font_size_override("font_size", 11)
			r_lbl.add_theme_color_override("font_color", C_TEXT if here else C_DIM)
			vb.add_child(r_lbl)
	# Tokens grouped by chapter (arcana).
	var tokens: Dictionary = _run_ledger.get("tokens", {}) as Dictionary
	var by_arcana: Dictionary = {}
	for tid in tokens:
		var moments: Array = tokens[tid] as Array
		var arc: String = "unplaced"
		if not moments.is_empty():
			arc = String((moments[0] as Dictionary).get("arcana", "unplaced"))
		var lst: Array = by_arcana.get(arc, [])
		lst.append(tid)
		by_arcana[arc] = lst
	var arc_keys: Array = by_arcana.keys()
	arc_keys.sort()
	for arc in arc_keys:
		vb.add_child(HSeparator.new())
		vb.add_child(_make_ledger_heading(String(arc).replace("_", " ").to_upper()))
		var tids: Array = by_arcana[arc]
		tids.sort()
		for tid_v in tids:
			var tid: String = String(tid_v)
			var moments: Array = tokens[tid] as Array
			var kind: String = String((moments[0] as Dictionary).get("kind", "lore")) if not moments.is_empty() else "lore"
			var t_lbl := Label.new()
			var count_s: String = ("  ×%d" % moments.size()) if moments.size() > 1 else ""
			t_lbl.text = "    ✦ %s%s" % [tid.replace("_", " "), count_s]
			t_lbl.add_theme_font_size_override("font_size", 11)
			match kind:
				"leap":       t_lbl.add_theme_color_override("font_color", C_GOOD)
				"connection": t_lbl.add_theme_color_override("font_color", Color(0.49, 1.0, 0.69))
				_:            t_lbl.add_theme_color_override("font_color", Color(1.0, 0.82, 0.48))
			t_lbl.mouse_filter = Control.MOUSE_FILTER_STOP
			t_lbl.tooltip_text = _ledger_moment_tooltip(moments)
			vb.add_child(t_lbl)
	# This run's unsealed entries.
	if not _ledger_pending_tokens.is_empty():
		vb.add_child(HSeparator.new())
		vb.add_child(_make_ledger_heading("THIS RUN · unsealed until the run ends"))
		for p_v in _ledger_pending_tokens:
			var entry: Dictionary = p_v
			var p_lbl := Label.new()
			p_lbl.text = "    ✧ %s" % String(entry.get("token", "?")).replace("_", " ")
			p_lbl.add_theme_font_size_override("font_size", 11)
			p_lbl.add_theme_color_override("font_color", C_DIM)
			p_lbl.mouse_filter = Control.MOUSE_FILTER_STOP
			p_lbl.tooltip_text = _ledger_moment_tooltip([entry])
			vb.add_child(p_lbl)
	if tokens.is_empty() and records.is_empty() and _ledger_pending_tokens.is_empty():
		var empty_lbl := Label.new()
		empty_lbl.text = "  Nothing sealed yet. Finish a run — win or lose — and the ledger remembers."
		empty_lbl.add_theme_color_override("font_color", C_DIM)
		vb.add_child(empty_lbl)
	return vb


# ── Hand drafting (Wave 2 · persistent decks) ───────────────────────
# Between runs the player spends Insight (earned by winning) to add
# one card to a hand — drafted from a four-card reveal shaped by the
# host's location + the player's hand — or to cut one. One slot is
# editable; edits persist per hand via the Run Ledger and merge into
# the deck at run start. Drafting carries a doubt penalty on the run
# that brings the new card. Pool data: framework/draft_pools.json.
# NOTE · seam: the outline pairs drafting with the Companion Slot in
# the picker flow; drafting ships standalone here (pre-run panel at
# turn 1) so the companion work can slot in beside it later.
const DRAFT_REVEAL_COUNT := 4
const DRAFT_INSIGHT_COST := 1
const DRAFT_DOUBT_PENALTY := 1
const DRAFT_MIN_DECK_SIZE := 5


func _drafted_cards_for_hand() -> Array:
	return (_run_ledger.get("drafted_cards", {}) as Dictionary).get(_hand_id, []) as Array


func _removed_cards_for_hand() -> Array:
	return (_run_ledger.get("removed_cards", {}) as Dictionary).get(_hand_id, []) as Array


# The pre-run window: turn 1, action phase, nothing played yet. The
# draft is a before-you-act decision — the moment a card resolves,
# the deck is what it is for the rest of the run.
func _drafting_window_open() -> bool:
	return (not _game_over and _turn == 1 and _phase == Phase.ACTION
			and _played_this_turn.is_empty() and _cards_played_this_run.is_empty())


func _draft_available() -> bool:
	return (_drafting_window_open() and _ledger_insight() >= DRAFT_INSIGHT_COST
			and not _draft_reveal_cards().is_empty())


# Draft constraint: the card must resolve in the merged tableau AND
# be available_in_locations for the host (or universal), and not
# already be in the deck / a prior edit.
func _draft_card_eligible(cid: String) -> bool:
	if cid == "" or cid in _hand_cards:
		return false
	if cid in _drafted_cards_for_hand() or cid in _removed_cards_for_hand():
		return false
	if not _action_cards.has(cid):
		return false
	var locs: Array = (_action_cards[cid] as Dictionary).get("available_in_locations", [])
	return locs.is_empty() or (_location_id in locs)


# The four-card reveal, generated by the host's location + the
# player's hand: a shuffle SEEDED on that pairing, so reopening the
# panel shows the same reveal for the same room+hand.
func _draft_reveal_cards() -> Array:
	var eligible: Array = []
	for cid_v in (_draft_pools_def.get("universal", []) as Array):
		if _draft_card_eligible(String(cid_v)) and not (String(cid_v) in eligible):
			eligible.append(String(cid_v))
	var hand_pools: Dictionary = _draft_pools_def.get("hands", {}) as Dictionary
	for cid_v in (hand_pools.get(_hand_id, []) as Array):
		if _draft_card_eligible(String(cid_v)) and not (String(cid_v) in eligible):
			eligible.append(String(cid_v))
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("%s/%s" % [_location_id, _hand_id])
	for i in range(eligible.size() - 1, 0, -1):
		var j: int = rng.randi_range(0, i)
		var tmp = eligible[i]
		eligible[i] = eligible[j]
		eligible[j] = tmp
	return eligible.slice(0, DRAFT_REVEAL_COUNT)


# Merge the hand's persisted deck edits into _hand_cards at the start
# of a FRESH run (resumed saves carry the merged hand already).
func _apply_hand_drafting() -> void:
	for cid_v in _removed_cards_for_hand():
		var cut: String = String(cid_v)
		if cut in _hand_cards:
			_hand_cards.erase(cut)
			_log_line("[color=#7c8398][i]Cut from the deck between runs: %s.[/i][/color]" % cut.replace("_", " "))
	for cid_v in _drafted_cards_for_hand():
		var cid: String = String(cid_v)
		if cid in _hand_cards:
			continue
		if not _action_cards.has(cid):
			_log_line("[color=#7c8398][i]Your drafted card (%s) doesn't translate to this room.[/i][/color]" % cid.replace("_", " "))
			continue
		var locs: Array = (_action_cards[cid] as Dictionary).get("available_in_locations", [])
		if not locs.is_empty() and not (_location_id in locs):
			_log_line("[color=#7c8398][i]Your drafted card (%s) doesn't travel to %s.[/i][/color]" % [cid.replace("_", " "), _location_id])
			continue
		_hand_cards.append(cid)
		_log_line("[color=#ffd07a][i]Drafted card rides with you: %s.[/i][/color]" % cid.replace("_", " "))


func _draft_add_card(cid: String) -> void:
	if not _drafting_window_open():
		_log_line("[i]the draft window has closed — the deck is set for this run[/i]")
		return
	if _ledger_insight() < DRAFT_INSIGHT_COST or not _draft_card_eligible(cid):
		return
	# One editable slot — any previously drafted card leaves the deck.
	var dd: Dictionary = _run_ledger.get("drafted_cards", {})
	for old_v in (dd.get(_hand_id, []) as Array):
		_hand_cards.erase(String(old_v))
	dd[_hand_id] = [cid]
	_run_ledger["drafted_cards"] = dd
	_run_ledger["insight"] = _ledger_insight() - DRAFT_INSIGHT_COST
	_write_run_ledger()
	_hand_cards.append(cid)
	var title: String = String((_action_cards.get(cid, {}) as Dictionary).get("title", cid))
	_log_line("[color=#ffd07a]✦ Drafted [b]%s[/b] into the hand (-%d Insight).[/color]" % [title, DRAFT_INSIGHT_COST])
	# The doubt penalty — the new card sits uneasy. Once per run,
	# applied to the run that brings the drafted card.
	if not _draft_used_this_run:
		_draft_used_this_run = true
		_doubt += DRAFT_DOUBT_PENALTY
		_log_line("[color=#c8333c][i]The new card sits uneasy in the hand — +%d Doubt this run.[/i][/color]" % DRAFT_DOUBT_PENALTY)
	_render()
	_open_draft_panel()


func _draft_remove_card(cid: String) -> void:
	if not _drafting_window_open() or not (cid in _hand_cards):
		return
	if _ledger_insight() < DRAFT_INSIGHT_COST:
		return
	if _hand_cards.size() <= DRAFT_MIN_DECK_SIZE:
		_log_line("[i]the deck is as thin as it can safely get[/i]")
		return
	var drafted: Array = _drafted_cards_for_hand()
	if cid in drafted:
		# Cutting the drafted slot just clears it — the card returns
		# to the pool rather than joining the permanent cuts.
		var dd: Dictionary = _run_ledger.get("drafted_cards", {})
		var slot: Array = (dd.get(_hand_id, []) as Array).duplicate()
		slot.erase(cid)
		dd[_hand_id] = slot
		_run_ledger["drafted_cards"] = dd
	else:
		var rd: Dictionary = _run_ledger.get("removed_cards", {})
		var cuts: Array = (rd.get(_hand_id, []) as Array).duplicate()
		cuts.append(cid)
		rd[_hand_id] = cuts
		_run_ledger["removed_cards"] = rd
	_run_ledger["insight"] = _ledger_insight() - DRAFT_INSIGHT_COST
	_write_run_ledger()
	_hand_cards.erase(cid)
	var title: String = String((_action_cards.get(cid, {}) as Dictionary).get("title", cid))
	_log_line("[color=#a99070]✂ Cut [b]%s[/b] from the deck (-%d Insight).[/color]" % [title, DRAFT_INSIGHT_COST])
	_render()
	_open_draft_panel()


func _update_draft_button() -> void:
	if _draft_btn == null:
		return
	if _draft_available():
		_draft_btn.text = "Draft ✦ %d" % _ledger_insight()
		_draft_btn.add_theme_color_override("font_color", C_ACCENT)
		_draft_btn.tooltip_text = "Insight banked — draft one card into this hand (or cut one) before you act. Turn 1 only; +%d Doubt on the run that brings the new card." % DRAFT_DOUBT_PENALTY
	else:
		_draft_btn.text = "Deck ✦"
		_draft_btn.remove_theme_color_override("font_color")
		_draft_btn.tooltip_text = "The deck this hand brings. Win runs to bank Insight, then draft one card in — or cut one — before acting on turn 1."


func _open_draft_panel() -> void:
	_open_pane_modal("HAND — %s" % String(_hand.get("name", _hand_id)), _build_draft_modal_body)


func _build_draft_modal_body() -> Control:
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 6)
	var window_open: bool = _drafting_window_open()
	var insight: int = _ledger_insight()
	var head := RichTextLabel.new()
	head.bbcode_enabled = true
	head.fit_content = true
	head.add_theme_color_override("default_color", C_TEXT)
	head.add_theme_font_size_override("normal_font_size", 12)
	var window_s: String = ("Draft window OPEN — decide before you act." if window_open
		else "Draft window closed — the deck is set for this run.")
	head.text = ("[color=#c8a268]%s[/color]\n" % window_s +
		"Insight banked: [b]%d[/b] ✦  ·  each draft or cut costs %d  ·  drafting carries +%d Doubt on the run that brings the card." % [
			insight, DRAFT_INSIGHT_COST, DRAFT_DOUBT_PENALTY])
	vb.add_child(head)
	# The deck as it will be played, with cut buttons in the window.
	vb.add_child(HSeparator.new())
	vb.add_child(_make_ledger_heading("THE DECK · %d cards" % _hand_cards.size()))
	var can_edit: bool = window_open and insight >= DRAFT_INSIGHT_COST
	var drafted: Array = _drafted_cards_for_hand()
	for cid_v in _hand_cards:
		var cid: String = String(cid_v)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 6)
		var c_lbl := Label.new()
		var is_drafted: bool = cid in drafted
		c_lbl.text = "    %s%s" % [
			String((_action_cards.get(cid, {}) as Dictionary).get("title", cid)),
			"  · drafted ✦" if is_drafted else ""]
		c_lbl.add_theme_font_size_override("font_size", 11)
		c_lbl.add_theme_color_override("font_color", Color(1.0, 0.82, 0.48) if is_drafted else C_TEXT)
		c_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(c_lbl)
		if window_open:
			var cut_btn := Button.new()
			cut_btn.text = "✂ cut · %d ✦" % DRAFT_INSIGHT_COST
			cut_btn.add_theme_font_size_override("font_size", 10)
			cut_btn.disabled = (not can_edit) or _hand_cards.size() <= DRAFT_MIN_DECK_SIZE
			cut_btn.tooltip_text = ("Cut this card from %s's deck. Cuts persist across runs." % String(_hand.get("name", _hand_id))) if not is_drafted else "Clear the drafted slot (the card returns to the pool)."
			cut_btn.pressed.connect(_draft_remove_card.bind(cid))
			row.add_child(cut_btn)
		vb.add_child(row)
	# The reveal — shaped by the host's location + the player's hand.
	vb.add_child(HSeparator.new())
	vb.add_child(_make_ledger_heading("THE REVEAL · shaped by %s + %s" % [
		String(_location.get("title", _location_id)), String(_hand.get("name", _hand_id))]))
	var reveal: Array = _draft_reveal_cards()
	if reveal.is_empty():
		var none_lbl := Label.new()
		none_lbl.text = "    (no eligible cards to draft in this room)"
		none_lbl.add_theme_color_override("font_color", C_DIM)
		vb.add_child(none_lbl)
	else:
		var reveal_hb := HBoxContainer.new()
		reveal_hb.add_theme_constant_override("separation", 6)
		for cid_v in reveal:
			var cid: String = String(cid_v)
			var card: Dictionary = _action_cards.get(cid, {})
			var d_btn := Button.new()
			d_btn.text = "%s\ndraft · %d ✦" % [String(card.get("title", cid)), DRAFT_INSIGHT_COST]
			d_btn.add_theme_font_size_override("font_size", 11)
			d_btn.custom_minimum_size = Vector2(150, 64)
			d_btn.disabled = not can_edit
			d_btn.tooltip_text = "%s\n\n%s\n\n%s" % [
				String(card.get("title", cid)),
				String(card.get("flavor", "")),
				_card_summary(card)]
			d_btn.pressed.connect(_draft_add_card.bind(cid))
			reveal_hb.add_child(d_btn)
		vb.add_child(reveal_hb)
	if not window_open:
		var note := Label.new()
		note.text = "    Come back at the start of your next run — drafting is a before-you-act decision."
		note.add_theme_color_override("font_color", C_DIM)
		note.add_theme_font_size_override("font_size", 10)
		vb.add_child(note)
	return vb


# Leaving the table: hand the next scene the full mix back.
func _exit_tree() -> void:
	AudioMgr.set_music_intensity(1.0, 0.0)
