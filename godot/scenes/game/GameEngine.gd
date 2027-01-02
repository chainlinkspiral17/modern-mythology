extends Control
## Core game loop — walks a scene's node array and dispatches to UI components.

signal game_ended

const DIALOGUE_SCENE  := preload("res://scenes/game/DialogueBox.tscn")
const CHOICE_SCENE    := preload("res://scenes/game/ChoiceMenu.tscn")
const CHAR_SCENE      := preload("res://scenes/game/CharLayer.tscn")
const PHONE_SCRIPT    := preload("res://scripts/vn/PhoneThread.gd")
const INTERLUDE_SCENE := preload("res://scenes/game/InterludePanel.tscn")
const CG_SCENE        := preload("res://scenes/game/CgPanel.tscn")
const MOVIE_SCRIPT    := preload("res://scenes/menu/IntroMovie.gd")
const HUD_SCENE       := preload("res://scenes/game/HudBar.tscn")
const IN_GAME_MENU    := preload("res://scenes/game/InGameMenu.tscn")
const SETTINGS_OV     := preload("res://scenes/menu/SettingsOverlay.tscn")
const MUSIC_OV        := preload("res://scenes/menu/MusicPlayerOverlay.tscn")
const SUBSTRATE_SCRIPT   := preload("res://scenes/game/AsciiSubstrate.gd")
const COMPOSITION_SCRIPT := preload("res://scenes/game/AsciiComposition.gd")
const VN_DIRECTOR_SCRIPT := preload("res://scripts/vn/VnDirector.gd")
const HeroArtScript := preload("res://scripts/vn/HeroArt.gd")
const UNLOCK_TOAST_SCRIPT := preload("res://scenes/game/UnlockToast.gd")
const BG_FRAME_SCRIPT     := preload("res://scenes/game/BgFrame.gd")

# Debug: overlay the resolved bg asset path on the bg image so you
# can see which file each scene's bg directive is loading while
# playing. Disable once you're done debugging.
const DEBUG_BG_OVERLAY: bool = false

const CHAPTER_CARD_SCRIPT := preload("res://scenes/game/ChapterCard.gd")

var _vol:         int        = 1
var _scene_id:    String     = ""
var _scene_data:  Dictionary = {}
var _node_idx:    int        = 0
var _flags:       Dictionary = {}
var _skills:      Dictionary = {
	"empathy": 0, "logic": 0, "composure": 0, "rhetoric": 0, "signal": 0
}
var _log:         Array      = []
var _skin:        Dictionary = {}
var _active_slot: int        = -1

# SIGNATURES (2026-09-12). A principal's theme plays once per scene,
# the first time they are shown OR speak (four of the themed
# characters — the Stranger, Marit, Wren, Petra — are never `show`n;
# they only talk). Keyed by CharLayer.char_key; cleared on scene load.
# A resume fast-forward replays `show` nodes silently and must not
# fire a run of stingers at once, so cues are only MARKED while
# `_replaying`.
var _signatures_cued: Dictionary = {}
var _replaying: bool = false

var _waiting:     bool  = false
var _auto_timer:  float = 0.0
var _paused:      bool  = false

# HUD chapter echo memory — untitled scenes inherit the last
# non-empty title seen within the same (vol, chapter) instead of
# degrading the whisper to a bare chapter number.
var _last_chapter_title: String = ""
var _last_title_ch_key:  String = ""

# ── Scene transitions (2026-07 presentation wave) ────────────────
# A fade veil above all UI (z 140) carries scene→scene cuts; a
# ChapterCard (z 150) presents the scene JSON's `title` at every
# (vol, chapter) boundary. `_transition_lock` gates _input so a
# click during a fade can't advance the story underneath.
var _veil: ColorRect = null
var _chapter_card: Control = null
var _transition_lock: bool = false
# ── reading furniture (2026-07 detail pass) ──
var _backlog_overlay: Control = null
# AUTO mode (A key) · hands-free reading: the page turns itself a
# beat after the typewriter rests, scaled to line length. Distinct
# from _auto_timer, which serves voiced-node sync.
var _auto_mode: bool = false
var _auto_read_t: float = 0.0
var _auto_chip: Label = null
# AUTO-PLAY (2026-10-19, the user: "an auto-read/play setting that just
# automatically plays a chapter and picks options as needed"). With
# Settings.auto_play on, AUTO is on in every scene (the A key still turns
# it off for this session); a voiced line plays out before the page turns;
# at a choice it waits AUTO_CHOICE_S and picks the first option it has not
# taken at that menu yet (hub menus loop back: once every option has been
# taken it picks the last, usually the way out); a picture (CG) is held
# AUTO_CG_S and dismissed.
const AUTO_CHOICE_S := 2.5
const AUTO_CG_S := 4.0
# (2026-11-10, the user: "auto-play isn't working ... it's taking a long time
# between continuing.") Three things were wrong. A title card with no
# duration of its own ("A chirp", most of them) waited for a key for ever:
# auto-play simply stopped there. The pause after a line was 2.2 – 7 s
# counted from the END of the typing, as if nobody had read a word while it
# typed. And AUTO ADVANCE (1 / 3 / 5 s) ran its own clock from the START of
# the line, whose only effect was to snap a long line's typing shut — then
# the 7 s began. Now there is one pause, counted once:
#   · AUTO ADVANCE set  → exactly that long after the line has finished;
#   · AUTO ADVANCE off  → a reading pace for the whole line, less the time
#     it took to type (AUTO_READ_CPS), never under AUTO_MIN_S;
#   · a voiced line     → AUTO_VOICE_TAIL_S after the voice ends;
#   · a title card      → AUTO_CARD_S, then it turns itself.
# AUTO ADVANCE on its own (auto-play off) turns the pages the same way but
# leaves the choices to the reader.
const AUTO_CARD_S := 2.4
const AUTO_READ_CPS := 24.0
const AUTO_MIN_S := 0.9
const AUTO_MAX_S := 4.5
const AUTO_VOICE_TAIL_S := 0.7
# ── THE EDIT (2026-12-17, THE SOUND PASS draft 1) ──
# The user: "I want the visual novel to be played and look and sound
# professionally timed in auto-play, as smooth and well edited as a radio
# drama or audio book." tools/VnAutoTrace measured what auto-play did: the
# same 0.72 s after EVERY voiced line (a reply in an argument, the last
# line before another place), and a long reading's pages turned at a
# silent reader's pace — the text six seconds ahead of the voice by page
# two. Now:
#   · a recording that spans pages turns each page as the voice reaches
#     that page's last word (its share of the reading, by characters);
#   · the pause after a voiced line is the EDIT's (_voice_tail): tight in
#     an exchange, a breath in narration, a held beat before the room
#     changes, next to nothing after a line that is cut off.
# AUTO ADVANCE (1 / 3 / 5 s), when set, still overrides the pause.
const VOICE_CPS_REF := 13.5     # a reader's pace, characters a second (measured 11 – 15)
const VOICE_CPS_MAX := 24.0     # past this, the pages are not all in the recording
const PAGE_LEAD_S := 0.15       # a page arrives just before its first word
const GAP_EXCHANGE := 0.30      # a reply, speaker to speaker
const GAP_SAME_VOICE := 0.42    # the same speaker going on
const GAP_TURN := 0.48          # narration to speech, speech to narration
const GAP_NARRATION := 0.60     # paragraph to paragraph
const GAP_SCENE := 1.10         # before another place, a title card, the end
const GAP_MOVE := 0.70          # before another view of the SAME place (the lamp goes off, the next room)
const SCENE_IN_S := 0.50        # auto-play: the new place is heard before anyone speaks
const GAP_CUT_OFF := 0.12       # "I don't know how to —"
const GAP_TRAIL_ADD := 0.35     # "…" hangs
const GAP_CHOICE := 0.50
var _vspan_first: int = -1                              # the recording now playing: its first page …
var _vspan_last: int = -1                               # … and its last
var _vspan_cum: PackedFloat32Array = PackedFloat32Array()  # its share spoken by the end of each page
var _line_has_voice: bool = false                       # this page started a recording
var _fv_scene: String = ""
var _fv_full: bool = false
var _tag_rx: RegEx = RegEx.create_from_string("\\[[^\\]\\r\\n]*\\]")
var _auto_line_t: float = 0.0
var _auto_from_setting: bool = false
var _auto_voiced: bool = false
var _auto_voice_cap: float = 0.0
var _auto_user_off: bool = false
var _auto_wait_t: float = 0.0
var _choice_key: String = ""
var _choice_opts: Array = []
var _auto_taken: Dictionary = {}     # "scene#node" → [option text taken]
# idle cursor · the pointer fades after a few still seconds so it
# never sits in a held frame
var _cursor_idle_t: float = 0.0
var _photo_on: bool = false
# STILLNESS (2026-10-14): the player's quiet moment with the art in the room
var _still_on: bool = false
var _still_restore: Dictionary = {}
var _still_caption: Label = null
var _still_hint: Label = null
# (2026-12-21, the user: "images cut off on their model not showing the full
# of it" / "have an option to view the whole image") a picture on a surface
# of another shape shows its middle (HeroArt never stretches); in the look,
# E (pad X) shows the WHOLE picture over the frame
var _still_tex: Texture2D = null
var _still_whole: Control = null
var _look_chip: Label = null
var _photo_bars: Array = []          # two ColorRects, built lazily
var _photo_restore: Dictionary = {}  # node path -> was-visible

# The producer keeps the departments on one clock across transitions:
# story dispatch waits for the curtain, audio dips/stops/returns in
# sync with the veil, and a settle beat lands the establishing shot
# before the first line. See scripts/vn/VnProducer.gd.
const VN_PRODUCER_SCRIPT := preload("res://scripts/vn/VnProducer.gd")
var _producer: Node = null

var _bg_solid:       ColorRect   = null
var _bg_composition: Control     = null
var _composition_active: bool    = false
var _substrate:      Control     = null
var _bg:             TextureRect = null
var _bg_frame:       Control     = null
# WIDE SCREENS (2026-11-08): the painting's halo — on a screen wider than
# the picture, the painting carried on past its edges, blurred, feathered
# and drifting in the trip's hue (painting_halo.gdshader)
var _bg_halo:        ColorRect   = null
var _bg_halo_mat:    ShaderMaterial = null
const PAINTING_HALO_SHADER := preload("res://assets/shaders/painting_halo.gdshader")
var _dlg_scrim:      Control     = null

# UI nodes pin themselves to this z so composition windows with
# internal z values (1..9) can't escape and cover dialog/portraits.
const UI_Z := 100
var _chars:      Control     = null
var _dlg:        Control     = null
var _phone:      Control     = null   # (2026-10-27) the phone in the reader's hand: lines "via" text / call
var _phone_idle: int         = 0      # narration lines since the thread's last message
var _choices:    Control     = null
var _interlude:  Control     = null
var _cg:         Control     = null
var _hud:        Control     = null
var _ig_menu:    Control     = null
var _save_thumb: Image       = null   # the scene as it stood when the pause menu opened
var _settings_ov: Control   = null
var _music_ov:   Control     = null
var _toast:      Control     = null
# Directs the music the way this engine directs the scene (scripts/vn/MusicDirector.gd).
var _music:      MusicDirector = null

# ── Scene direction (lore/_VN_DIRECTION_PLAYBOOK.md) ─────────────
# [shot:...] / [panel:...] directives lead narrate/say/think text;
# they're stripped before display and dispatched to the director.
var _director:   Node        = null
var _direct_rx:  RegEx       = RegEx.create_from_string("^\\[(view|shot|panel|stage|mood|beat|trip|register|portrait|sfx|air|fx):([^\\]\\r\\n]+)\\]\\s*")


func _ready() -> void:
	_build_layers()
	# WIDE SCREENS (2026-11-08): the VN lays itself out for any width —
	# panoramic backgrounds, the text and portraits in the centre band
	var sm: Node = get_node_or_null("/root/ScreenMgr")
	if sm != null and sm.has_method("request_wide"):
		sm.call("request_wide", self)
	_producer = VN_PRODUCER_SCRIPT.new()
	add_child(_producer)


func _build_layers() -> void:
	# Bg stack uses natural tree order. UI nodes below are pinned at
	# z_index = UI_Z (100) so the composition's internal z values
	# (visualizer/image/frames/grade at z=1..9) can't escape and
	# cover the dialog box / portraits.
	_bg_solid = ColorRect.new()
	_bg_solid.color = Color(0.05, 0.04, 0.03)
	_bg_solid.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_bg_solid)

	_bg_composition = Control.new()
	_bg_composition.set_script(COMPOSITION_SCRIPT)
	_bg_composition.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_bg_composition.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_bg_composition)

	_substrate = Control.new()
	_substrate.set_script(SUBSTRATE_SCRIPT)
	_substrate.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_substrate)

	_bg = TextureRect.new()
	# Fit (letterbox/pillarbox) instead of cover so the entire source
	# image is visible. Cover-mode was cropping ~22-40px off most
	# sources, plus my prior BG_ZOOM_BASE=1.04 was zooming on top of
	# that crop — combined, large chunks of every bg sat off-screen.
	_bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	# Without EXPAND_IGNORE_SIZE, the TextureRect's intrinsic minimum
	# size comes from the texture itself. The vol5 bgs are 2659x1536 —
	# way larger than the 1280x720 viewport — so the rect was forced
	# to texture-native dimensions, blowing past viewport edges and
	# leaving only the center crop visible. This is what made ch3 (and
	# every other plain-bg scene) look "way zoomed in" no matter the
	# stretch_mode. IGNORE_SIZE lets anchors win → rect = viewport →
	# stretch_mode places the whole texture inside the viewport.
	_bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_bg)
	_bg_halo = ColorRect.new()
	_bg_halo.name = "PaintingHalo"
	_bg_halo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_bg_halo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bg_halo_mat = ShaderMaterial.new()
	_bg_halo_mat.shader = PAINTING_HALO_SHADER
	_bg_halo.material = _bg_halo_mat
	_bg_halo.visible = false
	add_child(_bg_halo)
	# THE TRIP runs on the VN's backgrounds only (texture mode), never
	# over the dialogue box: this root joins "trip_local" so TripSync's
	# global screen layer steps aside while the VN is in the tree.
	add_to_group("trip_local")
	var trip: Node = get_node_or_null("/root/TripSync")
	if trip != null and trip.has_method("attach"):
		trip.call("attach", _bg)
	# THE FEEDBACK (2026-09-11) · the Minter half of the layer. The
	# buffer catches the bright part of the BACKGROUND TEXTURE, re-
	# projects it a hair larger each frame and screens it back, so
	# lamps, windows and the aura leave a slow bloom behind them. It
	# is mounted HERE — one sibling above _bg — so it draws over the
	# picture and under the matte frame, the portraits, the letterbox
	# bars and the dialogue box. Type is outside the buffer entirely,
	# which is the whole reason the source is a texture and not the
	# screen.
	if trip != null and trip.has_method("attach_feedback"):
		var fb_v: Variant = trip.call("attach_feedback", _bg)
		if fb_v is Control:
			_trip_fb = fb_v as Control
			# Above every background layer (z 0 — the PNG, the
			# substrate, the 3D viewport, which the 3D path also
			# moves to the end of the child list) and below the
			# portraits at UI_Z − 40, so the trail is light IN the
			# room and the cast stands in front of it. Well below
			# UI_Z, so no glyph is ever inside the buffer's output.
			_trip_fb.z_index = 10
			add_child(_trip_fb)

	# Matte frame above the bg image to cover aspect bars. The live
	# _substrate sits between _bg_solid and _bg, so without this it
	# pokes through the letterbox/pillarbox gaps. Frame paints solid
	# bars over those gaps plus a thin gold rule along the bg edge.
	# Custom Control with _draw — keyed off _bg.texture aspect.
	_bg_frame = Control.new()
	_bg_frame.set_script(BG_FRAME_SCRIPT)
	_bg_frame.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_bg_frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_bg_frame)
	_bg_frame.set("bg_node", _bg)
	_bg_frame.visible = false   # modern-VN: full-bleed bg, no matte bars

	# Scene director — owns shot cuts, letterbox bars and info
	# panels. Bars/panels are Controls in THIS tree (z 95/101), so
	# the F4 CanvasLayer sweep can't hide the picture itself.
	_director = VN_DIRECTOR_SCRIPT.new()
	add_child(_director)
	_director.call("setup", self)

	_chars = CHAR_SCENE.instantiate()
	_chars.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	# (2026-11-12) the close-up's subject steps in the moment the cut lands
	_director.connect("featured_changed", Callable(_chars, "set_featured"))
	# Portrait layer sits ABOVE the background but strictly BELOW the
	# dialogue/UI band (UI_Z=100). Must be < UI_Z so activate_speaker's
	# per-portrait z_index bump (active speaker = +1, relative to this
	# base) can never climb over the dialogue text. Still well above the
	# bg composition's internal z (1..9), so those can't escape either.
	_chars.z_index = UI_Z - 40
	add_child(_chars)
	# The phone (2026-10-27): an absent party's lines by text or call show as
	# the phone, not as the person in the room. Picture content like a
	# portrait (not HUD), over the portraits and under the dialogue band.
	_phone = PHONE_SCRIPT.new()
	_phone.z_index = UI_Z - 30
	add_child(_phone)

	# Dialogue scrim — gradient panel between chars and dlg so dialogue
	# text always has a high-contrast surface beneath it regardless of
	# how busy the live-ASCII bg gets.
	# Bottom-fading gradient scrim (modern-VN clean look): transparent
	# at the top, dark at the bottom — text contrast with no hard box
	# edge. TextureRect over a GradientTexture2D.
	# "Text on top, not on a scrim" (2026-07-12) held the box fully
	# transparent. 2026-07-22 reading-surface draft (user-approved
	# taste pass): a GENTLE gradient returns — still transparent at the
	# top (no box edge, the chrome-less spirit holds), rising to a soft
	# dark at the very bottom so the type sits on a composed surface
	# instead of raw scene. The per-glyph outline still carries
	# legibility; this is atmosphere, not a slab. Revert = bottom
	# alpha back to 0.0 (one number).
	var _scrim_grad := Gradient.new()
	_scrim_grad.set_color(0, Color(0.02, 0.02, 0.04, 0.0))
	_scrim_grad.set_color(1, Color(0.01, 0.01, 0.03, 0.34))
	var _scrim_tex := GradientTexture2D.new()
	_scrim_tex.gradient = _scrim_grad
	_scrim_tex.fill_from = Vector2(0, 0)
	_scrim_tex.fill_to   = Vector2(0, 1)
	_scrim_tex.width  = 8
	_scrim_tex.height = 256
	var _scrim_rect := TextureRect.new()
	_scrim_rect.texture = _scrim_tex
	_scrim_rect.stretch_mode = TextureRect.STRETCH_SCALE
	_scrim_rect.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_scrim_rect.offset_top = -300.0
	_scrim_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_scrim_rect.z_index = UI_Z
	add_child(_scrim_rect)
	_dlg_scrim = _scrim_rect

	_dlg = DIALOGUE_SCENE.instantiate()
	_dlg.z_index = UI_Z
	add_child(_dlg)
	_dlg.visible = false
	# Direct cross-references — DialogueBox needs CharLayer for speaker
	# accents/slots, CharLayer needs DialogueBox for the talk flap.
	# Injecting here kills the per-line find_child tree walks; each
	# component keeps its find_child as a null-member fallback.
	if _dlg.has_method("set_char_layer"):
		_dlg.call("set_char_layer", _chars)
	if _chars.has_method("set_dialogue"):
		_chars.call("set_dialogue", _dlg)
	# Scrim follows the dialogue's visibility so full-screen CGs and
	# interludes aren't darkened along the bottom.
	_dlg_scrim.visible = false
	_dlg.visibility_changed.connect(func() -> void: _dlg_scrim.visible = _dlg.visible)

	_choices = CHOICE_SCENE.instantiate()
	_choices.anchor_left   = 0.1
	_choices.anchor_right  = 0.9
	_choices.anchor_top    = 0.15
	_choices.anchor_bottom = 0.85
	_choices.z_index = UI_Z
	add_child(_choices)
	_choices.visible = false

	_interlude = INTERLUDE_SCENE.instantiate()
	_interlude.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_interlude.z_index = UI_Z
	add_child(_interlude)
	_interlude.visible = false

	_cg = CG_SCENE.instantiate()
	_cg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_cg.z_index = UI_Z
	add_child(_cg)
	_cg.visible = false

	_hud = HUD_SCENE.instantiate()
	_hud.z_index = UI_Z
	add_child(_hud)
	_hud.connect("menu_pressed", _open_in_game_menu)

	_ig_menu = IN_GAME_MENU.instantiate()
	_ig_menu.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	# Above every scene element INCLUDING portrait chrome — modal
	# menus must never have character art floating through them.
	_ig_menu.z_index = UI_Z + 20
	_ig_menu.visible = false
	add_child(_ig_menu)
	_ig_menu.connect("resume_requested",    func() -> void: _resume_from_menu())
	_ig_menu.connect("save_requested",      func(slot: int) -> void: _save_to_slot(slot))
	_ig_menu.connect("main_menu_requested", func() -> void: _exit_to_main_menu())
	_ig_menu.connect("settings_opened",     func() -> void: _open_settings())
	_ig_menu.connect("music_opened",        func() -> void: _open_music())

	_settings_ov = SETTINGS_OV.instantiate()
	_settings_ov.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_settings_ov.z_index = UI_Z + 1
	_settings_ov.visible = false
	add_child(_settings_ov)
	_settings_ov.connect("closed", func() -> void: _settings_ov.visible = false)

	_music_ov = MUSIC_OV.instantiate()
	_music_ov.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_music_ov.z_index = UI_Z + 1
	_music_ov.visible = false
	add_child(_music_ov)
	_music_ov.connect("closed", func() -> void: _music_ov.visible = false)

	_toast = Control.new()
	_toast.set_script(UNLOCK_TOAST_SCRIPT)
	_toast.z_index = UI_Z + 2
	add_child(_toast)
	AudioMgr.track_unlocked.connect(_on_track_unlocked)


# ── Public API ────────────────────────────────────────────────────────────────

func start(vol: int, scene_id: String = "", slot: int = -1, start_node: int = 0) -> void:
	_vol         = vol
	_trip_most = 1.5
	_apply_trip_cue("reset")
	_apply_register_cue("reset")
	_active_slot = slot
	_apply_skin(vol)
	if scene_id == "":
		var chapters := SceneDataDB.get_volume_chapters(vol)
		if chapters.is_empty():
			push_error("GameEngine: no chapters for vol %d" % vol)
			return
		scene_id = chapters[0].get("id", "")
	# Open on black; the first scene arrives through its chapter card
	# (fresh sessions always deserve the plate) or a fade-in.
	_set_veil(1.0)
	# A volume begun from its first page opens with its credits (the
	# interludes before it are not its first page).
	if start_node == 0 and scene_id == SceneDataDB.get_opening_scene_id(vol):
		await _play_volume_movie(vol, "opening")
	_load_scene(scene_id, start_node)
	var sc := SceneDataDB.get_scene(scene_id)
	var titled: bool = start_node == 0 and String(sc.get("title", "")).strip_edges() != ""
	if start_node == 0 and _staged_now():
		_open_on_picture(sc, titled)
	elif titled:
		_present_chapter_card(sc)
	else:
		_reveal_when_ready(0.6)


func load_save(save_data: Dictionary) -> void:
	_active_slot = int(save_data.get("slot", -1))
	_vol         = int(save_data.get("vol", 1))
	_flags       = save_data.get("flags",  {})
	var saved_skills = save_data.get("skills", {})
	if saved_skills is Dictionary:
		for k in (saved_skills as Dictionary):
			_skills[k] = int((saved_skills as Dictionary)[k])
	_log = save_data.get("log", [])
	_apply_skin(_vol)
	# Load scene data without auto-running, then jump to saved node index
	var target_idx: int = int(save_data.get("nodeIndex", 0))
	# Mid-scene resume: no chapter card, just a quiet fade-in.
	_set_veil(1.0)
	_load_scene(save_data.get("scene", ""), target_idx)
	_reveal_when_ready(0.5)


# ── Skin ──────────────────────────────────────────────────────────────────────

# THE TRIP's director dial: `[trip:0.4]` dims the psychedelic layer for a
# beat, `[trip:1.3]` pushes it, `[trip:reset]` returns to the mood's
# own level. Global (TripSync), so it needs no locale to land on.
func _apply_trip_cue(arg: String) -> void:
	var trip: Node = get_node_or_null("/root/TripSync")
	if trip != null and trip.has_method("apply_trip_cue"):
		trip.call("apply_trip_cue", arg)
		if float(trip.get("scene_scale")) > _trip_most:      # a scene that is to stay clear says so ("most" in trip_direction.json)
			trip.call("apply_trip_cue", str(_trip_most))


# ── TRIP DIRECTION (2026-11-08) ──────────────────────────────────
# The user: "direct the psychedelic effect for each scene."
# resources/vn/trip_direction.json gives every scene its trip LEVEL (the
# scene_scale it opens at: 0.35 a hospital bed … 1.45 a vision), an
# optional REGISTER, and BEATS — a node where the trip swells (or drops)
# for `hold` lines, then returns to the scene's level. Built by
# tools/trip_direction.py from each scene's writing, a reason on every
# entry; `locked` entries are hand-directed and never regenerated. An
# inline `[trip:]` / `[register:]` cue on a line still wins at that line.
const TRIP_DIRECTION_PATH := "res://resources/vn/trip_direction.json"
static var _trip_dir: Dictionary = {}
static var _trip_dir_loaded: bool = false
var _trip_level: float = 1.0
var _trip_most: float = 1.5            # no cue goes past this in the scene that names it
var _trip_beats: Dictionary = {}       # node index -> [trip, hold]
var _trip_return_at: int = -1


static func _trip_direction_for(scene_id: String) -> Dictionary:
	if not _trip_dir_loaded:
		_trip_dir_loaded = true
		if FileAccess.file_exists(TRIP_DIRECTION_PATH):
			var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(TRIP_DIRECTION_PATH))
			if typeof(data) == TYPE_DICTIONARY:
				var scenes: Variant = (data as Dictionary).get("scenes", {})
				if typeof(scenes) == TYPE_DICTIONARY:
					_trip_dir = scenes
	var e: Variant = _trip_dir.get(scene_id, {})
	if typeof(e) == TYPE_DICTIONARY:
		return e as Dictionary
	return {}


func _trip_scene_start(scene_id: String, start_at: int) -> void:
	_trip_beats.clear()
	_trip_return_at = -1
	_trip_level = 1.0
	var e: Dictionary = _trip_direction_for(scene_id)
	if e.has("most"):
		_trip_most = clampf(float(e["most"]), 0.0, 1.5)
	if e.is_empty():
		return
	_trip_level = clampf(float(e.get("level", 1.0)), 0.0, 1.5)
	_apply_trip_cue(str(_trip_level))
	print("[GameEngine] TRIP  %s opens at %.2f%s" % [scene_id, _trip_level,
		(" · register " + String(e.get("register", ""))) if String(e.get("register", "")) != "" else ""])
	var reg: String = String(e.get("register", ""))
	if reg != "":
		_apply_register_cue(reg)
	var beats: Variant = e.get("beats", [])
	if typeof(beats) == TYPE_ARRAY:
		for b: Variant in beats:
			if typeof(b) != TYPE_DICTIONARY:
				continue
			var bd: Dictionary = b as Dictionary
			var at: int = int(bd.get("node", -1))
			if at < 0:
				continue
			_trip_beats[at] = [clampf(float(bd.get("trip", _trip_level)), 0.0, 1.5), maxi(int(bd.get("hold", 4)), 1)]
	# a load mid-scene picks up a beat it lands inside
	for at: Variant in _trip_beats:
		var bt: Array = _trip_beats[at]
		if int(at) < start_at and int(at) + int(bt[1]) > start_at:
			_apply_trip_cue(str(float(bt[0])))
			_trip_return_at = int(at) + int(bt[1])


func _trip_on_node(i: int) -> void:
	if i == _trip_return_at:
		_trip_return_at = -1
		_apply_trip_cue(str(_trip_level))
	if _trip_beats.has(i):
		var bt: Array = _trip_beats[i]
		_apply_trip_cue(str(float(bt[0])))
		_trip_return_at = i + int(bt[1])
		print("[GameEngine] TRIP  beat at node %d → %.2f for %d lines" % [i, float(bt[0]), int(bt[1])])


# `[register:domestic]` / `[register:reset]` (2026-09-11). The volume
# picks a register for the whole pillar, which is right until a chapter
# inside it is a different KIND of room — the Lovers is a kitchen at
# nine in the morning inside a volume whose look is swamp phosphor and
# arcade amber ("warm and cozy and domestic, not garish and weird").
# Cleared on every scene load, like `[trip:]`.
func _apply_register_cue(arg: String) -> void:
	var trip: Node = get_node_or_null("/root/TripSync")
	if trip != null and trip.has_method("set_scene_register"):
		trip.call("set_scene_register", arg)


func _apply_skin(vol: int) -> void:
	_skin = SkinDB.get_for_vol(vol)
	# THE TRIP register follows the volume (arcana / community /
	# milk_honey); pops by itself when this engine leaves the tree.
	var trip_reg: Node = get_node_or_null("/root/TripSync")
	if trip_reg != null and trip_reg.has_method("push_register"):
		trip_reg.call("push_register", String(trip_reg.call("register_for_volume", vol)), self)
	_bg_solid.color = _skin.get("scene_bg", Color(0.05, 0.04, 0.03))
	_dlg.offset_top = -_skin.get("dlg_min_h", 210.0)
	_dlg.call("setup", _skin)
	_choices.call("setup", _skin)
	_hud.call("setup", _skin, vol, _skills, func() -> void: _open_in_game_menu())


# ── In-game overlays ──────────────────────────────────────────────────────────

func _open_in_game_menu() -> void:
	_paused = true
	# The save's thumbnail is the scene as it stood when the player
	# paused — taken now, before the menu draws over it (2026-10-01).
	_save_thumb = _capture_thumb()
	_ig_menu.call("open", _active_slot)


func _capture_thumb() -> Image:
	var tex: ViewportTexture = get_viewport().get_texture()
	if tex == null:
		return null
	var img: Image = tex.get_image()
	return img


func _resume_from_menu() -> void:
	_paused = false
	_ig_menu.visible = false
	_save_thumb = null


func _save_to_slot(slot: int) -> void:
	if slot < 1:
		return
	_active_slot = slot
	# _run_next bumps _node_idx BEFORE dispatch, so while a line is
	# displayed (_waiting) or a choice is up, _node_idx already points
	# one PAST the node the reader is looking at. Saving that raw value
	# made resume skip the current line — or skip a pending choice
	# entirely when saved from the menu. Save the displayed node's own
	# index; on resume _load_scene re-dispatches exactly that node
	# (safe: the fast-forward pass owns all earlier side effects).
	var idx: int = _node_idx
	if _waiting or (_choices != null and _choices.visible):
		idx = maxi(0, _node_idx - 1)
	var thumb: Image = _save_thumb if _save_thumb != null else _capture_thumb()
	SaveSystem.write_save(slot, _vol, _scene_id, idx, _flags, _skills, _log, thumb)


func _exit_to_main_menu() -> void:
	# Leaving for the main menu never silently drops progress: write an
	# autosave first — into the active slot when one exists, else the
	# most recently written occupied slot, else slot 1.
	if test_run:
		game_ended.emit()
		return
	var slot: int = _active_slot
	if slot < 1:
		var best_ts: float = -1.0
		for sd_v in SaveSystem.list_saves():
			var sd: Dictionary = sd_v
			if bool(sd.get("empty", false)):
				continue
			var ts: float = float(sd.get("ts", 0.0))
			if ts > best_ts:
				best_ts = ts
				slot = int(sd.get("slot", -1))
	if slot < 1:
		slot = 1
	_save_to_slot(slot)
	game_ended.emit()


func _open_settings() -> void:
	_settings_ov.call("open")


func _open_music() -> void:
	_music_ov.call("open")


# ── Scene loading & node dispatch ─────────────────────────────────────────────

func _load_scene(scene_id: String, start_at: int = 0) -> void:
	_plate_opened = false
	_pre_bg_idx = -1
	_fx_state = {}                  # a set's effects are the scene's: [fx:] cues them
	Engine.set_meta("vn_fx_state", _fx_state)
	_xf_src = ""                    # a scene's first bg opens under the veil, not a transition
	_held_shows.clear()
	_phone_close()
	# every scene opens at its mood's own trip level; `[trip:]` cues re-dial it
	_trip_most = 1.5
	_apply_trip_cue("reset")
	_apply_register_cue("reset")
	# … then at the level its TRIP DIRECTION gives it (2026-11-08)
	_trip_scene_start(scene_id, start_at)
	_scene_id   = scene_id
	_live_mood = ""
	_signatures_cued.clear()
	_cast_seen.clear()
	_cast_line = 0
	# Coverage rotation: the director assigns each chapter its
	# establish angle from this key (see VnDirector._rotation_marker).
	if _director != null:
		_director.set("scene_key", scene_id)
	_node_idx   = start_at
	_scene_data = SceneDataDB.get_scene(scene_id)
	# the weather is the scene's: a scene that does not open on it starts dry
	var nodes_v: Variant = _scene_data.get("nodes", [])
	var opens_on: String = _opening_air(nodes_v as Array) if nodes_v is Array else ""
	if _air != "" and opens_on != "*" and opens_on != _air:
		_cue_air("clear")
	_build_scene_cast()
	if _scene_data.is_empty():
		push_error("GameEngine: scene not found: " + scene_id)
		game_ended.emit()
		return
	# Clear any portraits left over from the previous scene. Scenes
	# don't all bracket their characters with show/hide pairs, so
	# without this a character from the prior scene survives into the
	# next one (e.g. Frasier persisting from vol5_ch0_model_city into
	# vol5_ch1_magician).
	_chars.call("hide_all")
	_bg_place = ""
	# The layer picks a hero's LOOK (age, costume) by the scene it is in.
	_chars.call("set_scene_context", int(_scene_data.get("vol", _vol)), _scene_data.get("chapter", 0), scene_id)
	_warm_cast()
	_auto_load_substrate(scene_id)
	_unlock_gallery_for_scene(scene_id)
	_apply_chapter_music_context(scene_id)
	if _music == null:
		_music = MusicDirector.new()
		_music.name = "MusicDirector"
		add_child(_music)
	_music.begin_scene(scene_id, _scene_data)
	# Persistent chapter echo in the HUD (the plate's quiet twin).
	_refresh_items()
	if _hud != null and _hud.has_method("set_chapter"):
		var ch_v: Variant = _scene_data.get("chapter", "")
		if ch_v is float and ch_v == floorf(ch_v):
			ch_v = int(ch_v)
		var ch := str(ch_v).strip_edges()
		var ttl := String(_scene_data.get("title", "")).strip_edges()
		var ch_key := "%d::%s" % [_vol, ch]
		if ttl != "":
			_last_chapter_title = ttl
			_last_title_ch_key  = ch_key
		elif _last_title_ch_key == ch_key and _last_chapter_title != "":
			# Untitled scene mid-chapter — keep whispering the chapter's
			# last real title instead of degrading to a bare number.
			ttl = _last_chapter_title
		var parts: PackedStringArray = PackedStringArray()
		if ch != "":
			parts.append(SceneDataDB.chapter_label(ch, "CH").to_upper())
		if ttl != "":
			parts.append(ttl)
		_hud.call("set_chapter", ("·  " + "  ·  ".join(parts)) if parts.size() > 0 else "")
	# (pass 442) a scene whose first lines come BEFORE its first bg node
	# names the room they play in as "bg_in" (vol7 ch8 Roy opens mid-supper,
	# reached in play by a jump from finn_speaks, whose supper is still on
	# the stage). A start with nothing on the stage — a load, chapter
	# select — shows it, instead of five lines over black. A bg node before
	# the target, replayed below, still wins.
	var bg_in: String = String(_scene_data.get("bg_in", ""))
	if bg_in != "" and not _stage_has_bg():
		_do_bg({"t": "bg", "src": bg_in})
	# Resume fast-forward: a mid-scene start (save resume) must not
	# open on a bare stage. Replay the silent side effects of every
	# node before the target — bg / bgm / stage / flags — and re-assert
	# the last mood/shot direction, so the resumed line lands in the
	# world the reader left.
	_opening_over()
	_stage_plan = {}
	_stage_acts = []
	_stage_act = -1
	if OS.get_environment("MM_NO_STAGE") != "1" and not _no_renderer():
		_stage_acts = StageView.acts(scene_id)
		if _stage_acts.is_empty():
			_stage_plan = StageView.plan(scene_id)
	_stage_tick(start_at, true)
	if start_at > 0:
		_fast_forward_to(start_at)
		if _music != null:
			_music.replay(start_at)
	# (2026-12-18) the room the curtain opens onto is laid while it is
	# down — the first bg used to wait behind the gate with the lines, so
	# the plate lifted onto the PREVIOUS scene's room (see _pre_bg_idx)
	if _producer != null and bool(_producer.call("is_held")):
		var first_bg: int = _next_bg_index(_node_idx)
		if first_bg >= 0:
			_preapply_bg(first_bg)
	# a way in lies over all that the walk to the save point put up
	if _opening != null:
		_opening_tick(start_at, true)
		_opening.get_parent().move_child(_opening, -1)
	# Dispatch through the producer's curtain gate: across a real
	# transition (veil/chapter card up) the first node waits for the
	# reveal + settle beat; mid-story jumps pass straight through.
	if _producer != null:
		_producer.call("when_curtain_up", Callable(self, "_run_next"))
	else:
		_run_next()


# ── Resume fast-forward ──────────────────────────────────────────
# Walk nodes [0..target) applying only silent state, mirroring
# _dispatch's node-type vocabulary: flags and character show/hide in
# order (flags gate later nodes via when_flag / when_not_flag), the
# LAST bg / substrate / composition / bgm each (dispatched in their
# original relative order so composition-suppresses-bg semantics
# hold), and the LAST [mood:...] / [shot:...] directive prefix seen
# in narrate/say/think text. Everything display- or time-shaped —
# text, waits, sfx, choices, interlude, cg, jump, end, videoscene,
# gallery — is skipped. Saved flags stay authoritative: values loaded
# from the save are re-asserted after the replay so a replayed early
# `flag` node can't undo what a later choice set.
## The resume's change of place (pass 486): what _do_bg does in play — a
## different place clears the cast — for the walk to the save point.
## Returns the place now walked into.
func _ff_place_change(ff_place: String, src: String) -> String:
	var place: String = _place_of(src)
	if ff_place != "" and place != ff_place and _chars != null:
		_chars.call("hide_all")
		_cast_seen.clear()
	return place


func _fast_forward_to(target: int) -> void:
	var nodes: Array = _scene_data.get("nodes", [])
	var authoritative: Dictionary = _flags.duplicate()
	var last_env: Dictionary = {}   # node type -> last node index
	var last_mood: String = ""
	var last_air: String = ""       # the weather cue in force at the resume point
	var fx_cues: Array[String] = []  # the [fx:] cues before it, in order
	var last_trip: String = "reset"
	var last_register: String = "reset"
	var last_shot: String = ""
	# (pass 369) the uncued lines played since that cue: an insert is held
	# INSERT_HOLD of them in play, then the room returns (VnDirector.resume_shot)
	var since_shot: Array = []
	# (2026-10-27) a page panel open at the save point is open after the resume
	# too: the last [panel:id] not closed by a [panel:off] or a new bg
	var last_panel: String = ""
	# (2026-12-25) what a line brought into a painted room ([stage:prop card])
	# is still there after a resume; a new bg starts bare, as in play
	var props: Array[String] = []
	# (pass 447) node index -> "3d:preset" for a line that changed the room
	# itself ([view:preset]): the resume's bg is the LAST of the bg nodes
	# and these
	var view_src: Dictionary = {}
	# (pass 447) the room the walk is in: a [mood:] belongs to the room it
	# was set in. In play a change of view loads the set afresh with its own
	# look (Background3D.load_location), so the mood ends there; the resume
	# carried the chapter's LAST mood into whatever room the save was in —
	# vol 6 ch16's `dawn_warm` (set at the dock, node 6) came back over
	# Diego's bedroom 145 nodes and four rooms later.
	var cur_bg: String = ""
	# (pass 486) the PLACE the walk is in: in play a change of place clears
	# the cast (_do_bg → hide_all) and a scene's next `show` brings its own
	# people in. The resume replayed every `show` since the top and never
	# cleared, so a save past a place change carried the last room's
	# portraits into the next — vol5 ch20 n204, the Roberts bungalow, came
	# back with Antonio from the New Orleans office beside the tomato
	# seedlings.
	var ff_place: String = ""
	var limit: int = mini(target, nodes.size())
	_replaying = true
	for i in limit:
		var nv: Variant = nodes[i]
		if not (nv is Dictionary):
			continue
		var n: Dictionary = nv
		# Same conditional gate as _dispatch.
		if n.has("when_flag"):
			var wv: Variant = _flags.get(String(n.get("when_flag")), false)
			var want: bool
			if n.has("is"):
				want = str(wv) == str(n.get("is"))
			elif wv is String:
				want = String(wv) != ""
			else:
				want = bool(wv)
			if not want:
				continue
		if n.has("when_not_flag") and _flags.get(String(n.get("when_not_flag")), false):
			continue
		match n.get("t", ""):
			"show": _do_show(n)
			"hide": _do_hide(n)
			"flag": _do_flag(n)
			"bg", "substrate", "composition", "bgm":
				last_env[String(n.get("t", ""))] = i
				if String(n.get("t", "")) == "bg":
					var bsrc: String = resolve_bg(_s(n, "src"), _scene_id)
					if bsrc != cur_bg:
						last_mood = ""
					cur_bg = bsrc
					ff_place = _ff_place_change(ff_place, bsrc)
					last_panel = ""
					props.clear()
					# (2026-11-12, pass 347) a new room starts at its own
					# frame, as it does in play (VnDirector.on_locale_changed
					# clears the shot): a resume after a bg cut replayed the
					# PREVIOUS room's last [shot:] in the new one — vol7 ch1's
					# "She got up." opened the day room on the bed view's
					# "insert cedar" (a table edge), ch18's stockroom on the
					# break room's coffee.
					last_shot = ""
					since_shot.clear()
			"narrate", "say", "think", "interlude":
				# Remember only the last mood/shot direction seen.
				# "interlude" is in this list because its title text
				# carries directives too (see _dispatch) — a resume
				# past a title card must not lose its mood.
				var text: String = _s(n, "text")
				var had_shot: bool = false
				if text.begins_with("["):
					while true:
						var m := _direct_rx.search(text)
						if m == null:
							break
						var arg: String = m.get_string(2).strip_edges()
						match m.get_string(1):
							"view":
								view_src[i] = "3d:" + arg.get_slice(" ", 0)
								if String(view_src[i]) != cur_bg:
									last_mood = ""
								cur_bg = String(view_src[i])
								ff_place = _ff_place_change(ff_place, cur_bg)
								last_env["bg"] = i
								last_panel = ""
								props.clear()
								last_shot = ""
								had_shot = false
								since_shot.clear()
							"mood": last_mood = arg
							"air": last_air = arg
							"fx": fx_cues.append(arg)
							"stage":
								if arg.begins_with("prop "):
									props.append(arg)
							"shot":
								last_shot = arg
								had_shot = true
							"trip": last_trip = arg
							"register": last_register = arg
							"panel": last_panel = "" if arg.to_lower() == "off" else arg
						text = text.substr(m.get_end(0))
				# the lines the director sees (consider_line): not a title card
				if String(n.get("t", "")) != "interlude":
					if had_shot:
						since_shot.clear()
					elif last_shot != "":
						# with its kind: a spoken line ends an insert's hold
						# in play (VnDirector, pass 383), so it must on resume
						since_shot.append({"text": text, "kind": String(n.get("t", ""))})
			_:
				pass
	# Environment nodes in original relative order.
	var env_indices: Array = last_env.values()
	env_indices.sort()
	for idx_v in env_indices:
		if view_src.has(int(idx_v)):
			_do_bg({"t": "bg", "src": String(view_src[int(idx_v)])})
			continue
		var n2: Dictionary = nodes[int(idx_v)]
		match n2.get("t", ""):
			"bg":          _do_bg(n2)
			"substrate":   _do_substrate(n2)
			"composition": _do_composition(n2)
			"bgm":         _do_bgm(n2)
	if _director != null and _stage_plan.is_empty():
		for p: String in props:
			_director.call("apply_stage", p)
		if last_shot != "":
			_director.call("set_line_speaker", "")
			_director.call("resume_shot", last_shot, since_shot)
		if last_mood != "":
			_live_mood = last_mood
			_director.call("apply_mood", last_mood)
		if last_panel != "":
			_director.call("apply_panel", last_panel)
	if last_air != "":
		_cue_air(last_air)
	for fx: String in fx_cues:
		_cue_fx(fx)
	_apply_trip_cue(last_trip)
	_apply_register_cue(last_register)
	# Save-file flags win over replayed flag nodes.
	_flags.merge(authoritative, true)
	_replaying = false


# Tell AudioMgr which catalog tracks belong to the current chapter.
func _on_track_unlocked(_src: String, title: String) -> void:
	if _toast != null and not test_run:
		while _transition_lock or _breathing or _opening_quiet or (_title_over != null and is_instance_valid(_title_over)):
			await get_tree().process_frame            # nothing pops up over a chapter's opening
			if not is_inside_tree():
				return
		_toast.call("show_toast", {
			"title":    "Music unlocked",
			"subtitle": title,
		})


# Used when the queue empties — it restarts from this chapter's list
# instead of going silent or globbing across volumes.
func _apply_chapter_music_context(scene_id: String) -> void:
	var ch_val = _scene_data.get("chapter", "")
	var ch_id  := scene_id + "::" + str(ch_val)
	var tracks: Array = []
	for entry: Dictionary in SceneDataDB.get_music_catalog():
		var matches := false
		if entry.get("chapter_id", "") == scene_id:
			matches = true
		var chapters_list: Array = entry.get("chapters", [])
		if scene_id in chapters_list:
			matches = true
		if matches:
			tracks.append(entry.get("src", ""))
	AudioMgr.set_chapter(ch_id, tracks)
	# Also unlock any tracks tagged to this scene so the Music
	# Player picks them up as the player progresses, even without
	# a `show` directive naming a tracked character on this page.
	#
	# `scene_id`, NOT `ch_id` (2026-09-11). ch_id carries the
	# "<scene>::<chapter>" suffix that identifies the rotation;
	# unlock_tracks_for_chapter matches against the catalog's
	# `chapters` list, which holds bare scene ids, so the suffixed
	# form never matched anything and this unlock path has been
	# dead. Every chapter-tagged bed reached the Music Player only
	# by volume unlock.
	if AudioMgr.has_method("unlock_tracks_for_chapter"):
		AudioMgr.unlock_tracks_for_chapter(scene_id)


const _SUBSTRATE_INDEX_PATH := "res://resources/substrates/gallery/_index.json"

func _unlock_gallery_for_scene(scene_id: String) -> void:
	# Mark any gallery items whose unlock_pattern matches this scene as seen.
	# Pattern is a glob (String.match) — e.g. "vol5_ch0_*".
	if not FileAccess.file_exists(_SUBSTRATE_INDEX_PATH):
		return
	var f := FileAccess.open(_SUBSTRATE_INDEX_PATH, FileAccess.READ)
	if f == null:
		return
	var data: Variant = JSON.parse_string(f.get_as_text())
	if typeof(data) != TYPE_DICTIONARY:
		return
	var items_v: Variant = (data as Dictionary).get("items", [])
	if typeof(items_v) != TYPE_ARRAY:
		return
	for item_v in items_v:
		if typeof(item_v) != TYPE_DICTIONARY:
			continue
		var item: Dictionary = item_v
		var pattern: String = str(item.get("unlock_pattern", ""))
		if pattern == "":
			continue
		if scene_id.match(pattern):
			SaveSystem.mark_cg_seen("substrate:" + str(item.get("id", "")))


func _auto_load_substrate(scene_id: String) -> void:
	# Two parallel conventions, probed in order:
	#
	#   compositions/scene_<id>.json   layered bg (visualizer + image +
	#                                  image_frames + border). If this
	#                                  exists it supersedes the piece —
	#                                  authoring both for the same scene
	#                                  doesn't make sense (substrate
	#                                  would just cover the composition
	#                                  in the z-stack).
	#
	#   scene/<id>.json                single ASCII piece, loaded into
	#                                  _substrate. The legacy /
	#                                  lightweight path; used for scenes
	#                                  without a composition.
	#
	# Explicit {"t":"substrate"} / {"t":"composition"} directives can
	# still swap either mid-scene.
	var comp_short := "scene_" + scene_id
	var comp_path  := "res://resources/substrates/compositions/" + comp_short + ".json"
	var has_comp: bool = FileAccess.file_exists(comp_path)

	if has_comp:
		_bg_composition.call("load_composition", comp_short)
		_composition_active = true
		_substrate.call("clear_substrate")
		return

	_clear_bg_composition()
	_composition_active = false
	var piece_short := "scene/" + scene_id
	var piece_path  := "res://resources/substrates/" + piece_short + ".json"
	if FileAccess.file_exists(piece_path):
		_substrate.call("load_substrate", piece_short)
	else:
		_substrate.call("clear_substrate")


func _clear_bg_composition() -> void:
	# AsciiComposition rebuilds its canvas on every load; clear by
	# wiping its children to leave _bg_composition empty + transparent.
	for ch in _bg_composition.get_children():
		ch.queue_free()


func _run_next() -> void:
	var nodes: Array = _scene_data.get("nodes", [])
	if not test_cut.is_empty():            # a test plays a cut of the scene, with stagings of its own between
		if _cut_at >= test_cut.size():
			AudioMgr.stop_voice()
			game_ended.emit()
			return
		var c: Variant = test_cut[_cut_at]
		_cut_at += 1
		if c is Dictionary:
			_dispatch(c)
		else:
			_node_idx = int(c) + 1
			_dispatch(nodes[int(c)])
		return
	if _node_idx >= nodes.size():
		_end_scene()
		return
	var node: Dictionary = nodes[_node_idx]
	_node_idx += 1
	_dispatch(node)


# THE STAGED SCENES (2026-12-24): a scene with a file in resources/stages/ and
# a painted splat to play in is shown there, its people standing in the room
# and its camera directed line by line (scripts/vn/StageView.gd). The 3D view
# and the portraits step aside for as long as it is up; with no file, or no
# splat on the disk, nothing changes.
const StageView := preload("res://scripts/vn/StageView.gd")
var _stage_plan: Dictionary = {}
var _stage_view: SubViewportContainer = null
var _stage_acts: Array = []               # a scene that goes from place to place: each with its own set, or a way through a street
var _stage_act: int = -1


## the act this node is in; a new one puts its own stage up (_stage_tick)
func _stage_act_at(idx: int) -> void:
	var k: int = -1
	for i in _stage_acts.size():
		if idx >= int(_stage_acts[i]["from"]):
			k = i
	if k == _stage_act or k < 0:
		return
	_stage_act = k
	_stage_plan = StageView.act(_stage_acts[k])
	if _stage_plan.is_empty() or _stage_plan.has("opening"):      # with nothing to put up, the last way in doesn't stay either
		_opening_over()

func _stage_on() -> bool:
	return _stage_view != null and is_instance_valid(_stage_view) and _stage_view.visible


## `opening`: the scene is only being laid out, its line is not running yet
func _stage_tick(idx: int, opening: bool = false) -> void:
	_stage_act_at(idx)
	var on: bool = not _stage_plan.is_empty() and idx >= int(_stage_plan.get("from", 0))
	if not on:
		if _stage_on():
			_stage_view.visible = false
			_chars.visible = true
			_dlg.call("set_scene_slots", null)
		_opening_tick(idx, opening)
		return
	StageView.SplatStage.told = _flags        # some things are only there for a reader who did them
	if _stage_view == null or not is_instance_valid(_stage_view):
		_stage_view = StageView.new()
		_bg.add_sibling(_stage_view)
	if not _stage_on() or bool(_stage_plan.get("fresh", true)):
		_stage_plan["fresh"] = false
		if not bool(_stage_view.call("show_plan", _stage_plan)):
			_stage_plan = {}
			_stage_view.visible = false
			return
		_stage_view.call("settle", idx)
		_stage_view.visible = true
		_stage_view.get_parent().move_child(_stage_view, -1)
		_opening_over(true)
		if _bg_3d_node != null and is_instance_valid(_bg_3d_node):
			_bg_3d_node.visible = false
		_bg.texture = null
		_bg_composition.visible = false
		_substrate.visible = false
		# the people are in the picture. (draft 2) This used to be modulate.a = 0,
		# and CharLayer.set_insert_quiet eased it back to 1 at the first look at
		# an object: a second John over the staged one, the demon over the
		# cathedral (Andy, 2026-12-24: "portraits are out of place and double up
		# characters and obstruct the action"). Now nobody is put up at all.
		_chars.call("hide_all")
		_chars.visible = false
	if not opening:
		_stage_view.call("on_node", idx, _beat_waits)
	_dlg.call("set_scene_slots", _stage_view.call("slots"))


# THE WAY IN (2026-12-25): resources/stages/openings.json names a way in to a
# staged scene: the place from outside, painted, over the lines before its
# stage file's "from" (scripts/vn/PlaceOpening.gd). It has some quiet to itself
# before a line where it was given it, a press moves it on, and it never runs
# ahead of the reader. With no such file nothing changes.
const PlaceOpening := preload("res://scripts/vn/PlaceOpening.gd")
var _opening: Control = null
var _opening_quiet: bool = false          # the picture is alone just now


func _opening_tick(idx: int, laying_out: bool) -> void:
	if _stage_plan.is_empty():
		return
	var name_: String = String(_stage_plan.get("opening", ""))
	if not _stage_plan.has("opening"):
		var all: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://resources/stages/openings.json"))
		name_ = String((all as Dictionary).get(_scene_id, "")) if all is Dictionary else ""
		_stage_plan["opening"] = name_
	if name_ == "":
		return
	if _opening == null or not is_instance_valid(_opening):
		_opening = PlaceOpening.new()
		_opening.set("quiet", true)
		_opening.set("fine", 1.0)
		if not bool(_opening.call("raise", "res://resources/stages/%s.json" % name_)):
			_opening.queue_free()
			_opening = null
			_stage_plan["opening"] = ""
			return
		_bg.add_sibling(_opening)
		_opening.get_parent().move_child(_opening, -1)
	if _bg_3d_node != null and is_instance_valid(_bg_3d_node):
		_bg_3d_node.visible = false
	_bg_composition.visible = false
	_substrate.visible = false
	_chars.call("hide_all")
	_chars.visible = false
	if not laying_out and not bool(_opening.get("running")) and float(_opening.get("clock")) <= 0.0:
		_opening.call("begin", idx)


## the quiet before a line, then its picture
func _opening_due(idx: int) -> void:
	var o: Control = _opening
	if float(o.call("quiet_before", idx)) > 0.0:
		_dlg.visible = false                   # the next line shows it again
		_opening_quiet = true
		_transition_lock = true
		await o.call("due", idx)
		if o != _opening:                      # another scene was opened meanwhile
			return
		_opening_quiet = false
		_transition_lock = false
	o.call("on_node", idx)


func _opening_over(softly: bool = false) -> void:
	if _opening_quiet:
		_opening_quiet = false
		_transition_lock = false
	if _opening != null and is_instance_valid(_opening):
		if softly:                             # the stage comes up out of its black
			_dlg.visible = false
			_opening.get_parent().move_child(_opening, -1)
			_opening.call("leave")
		else:
			_opening.call("over")
			_opening.queue_free()
		_chars.visible = true
	_opening = null


func _dispatch(n: Dictionary) -> void:
	var way_in: Control = _opening if _opening != null and bool(_opening.get("running")) else null
	if way_in != null:                         # the picture this line waits for; or its last shot, before the stage
		await _opening_due(_node_idx - 1)
		if way_in != _opening or not is_inside_tree():
			return
	# a place's name waits for the picture it belongs to: that picture is put
	# up, held at its first moment while the name comes, and the line follows
	var named: bool = not _caption.is_empty() and String(n.get("t", "")) in CAPTION_STOPS
	_beat_waits = named
	_stage_tick(_node_idx - 1)
	_beat_waits = false
	if way_in == null and _opening != null:    # it has just begun
		way_in = _opening
		await _opening_due(_node_idx - 1)
		if way_in != _opening or not is_inside_tree():
			return
	if named:
		var here_: String = _scene_id
		await _caption_breath(String(n.get("t", "")) in ["end", "jump"])
		if here_ != _scene_id or not is_inside_tree():
			return
	elif String(n.get("t", "")) in CAPTION_STOPS:
		_caption_read()
	if test_talk_only and String(n.get("t", "")) in ["narrate", "think"]:
		_run_next()
		return
	if (test_talk_only or not test_cut.is_empty()) and String(n.get("t", "")) in ["say", "think"] and not String(n.get("text", "")).contains("[shot:"):
		n = n.duplicate()              # the faces are the test: come in close on whoever speaks
		n["text"] = "[shot:closeup %s]%s" % [String(n.get("char", "")).to_lower(), String(n.get("text", ""))]
	if _held_shows.has(_node_idx - 1):
		var held: Dictionary = _held_shows[_node_idx - 1]
		_held_shows.erase(_node_idx - 1)
		if not bool(_chars.call("has_character", _s(held, "char"))):
			_show_now(held)
	if _music != null:
		_music.on_node(_node_idx - 1, n)
	_trip_on_node(_node_idx - 1)
	# Conditional nodes · cross-chapter callbacks.  A node carrying
	# when_flag only plays if that flag is set (and, when "is" is
	# present, equals that value); when_not_flag inverts.  Any node
	# type can carry these — a skipped node is silent and free.
	if n.has("when_flag"):
		var wv: Variant = _flags.get(String(n.get("when_flag")), false)
		var want: bool
		if n.has("is"):
			want = str(wv) == str(n.get("is"))
		elif wv is String:
			want = String(wv) != ""
		else:
			want = bool(wv)
		if not want:
			_run_next()
			return
	if n.has("when_not_flag") and _flags.get(String(n.get("when_not_flag")), false):
		_run_next()
		return
	# THE INVENTORY: any node that PLAYS may pick up or use up an item
	# ("item" / "drop_item" on a narrate or say) — the handing-over of
	# a thing is a line, not a choice.
	if n.has("item"):
		_give_item(String(n.get("item")))
	if n.has("drop_item"):
		_drop_item(String(n.get("drop_item")))
	# (pass 447) THE LINE CHANGES THE ROOM: `[view:preset]` first in a
	# line's text is a bg node without a node — the cut (and its
	# transition) plays, then the line. For a voiced chapter, where a
	# node cannot go in without moving every index after it.
	var view: String = _inline_view(n)
	if view != "":
		_view_then_line(n, view)
		return
	match n.get("t", ""):
		"narrate":    _do_narrate(_directed_seen(n, "narrate"))
		"say":        _do_say(_directed_seen(n, "say"))
		"think":      _do_think(_directed_seen(n, "think"))
		"choice":     _do_choice(n)
		"show":       _do_show(n); _run_next()
		"hide":       _do_hide(n); _run_next()
		"bg":         _bg_with_transition(n)
		"substrate":  _do_substrate(n); _run_next()
		"composition": _do_composition(n); _run_next()
		"bgm":        _do_bgm(n);  _run_next()
		"music":      _run_next()   # applied by the MusicDirector in on_node
		"sfx":        _do_sfx(n);  _run_next()
		"flag":       _do_flag(n); _run_next()
		"jump":       _do_jump(n)
		"end":        _end_scene()
		# _directed() here too (2026-09-11): an interlude's `text` is a
		# TITLE, and a `[mood:]` on it renders literally as part of the
		# card — "[mood:arcana_warehouse]Chapter I — The Magician" shipped
		# that way. Placing a directive on the title card is the right
		# authorial instinct (the mood should land WITH the card, not on
		# the line after it), so the fix is to consume it, not to move it.
		"interlude":  _do_interlude(_directed(n))
		"cg":         _do_cg(n)
		"videoscene": _do_videoscene(n)
		"gallery":    _run_next()
		# (2026-11-09) a staging node retired by tools/portrait_staging_fix.py
		# (a hide-and-reshow flicker): kept in place so every node index —
		# voice lines, saves, trip beats — still holds
		"retired":    _run_next()
		_:
			push_warning("GameEngine: unknown node type '%s'" % n.get("t", ""))
			_run_next()


# ── Node handlers ─────────────────────────────────────────────────────────────

# Safe string getter: returns default when value is null or not a String.
func _s(n: Dictionary, key: String, default: String = "") -> String:
	var v = n.get(key)
	return v as String if v is String else default


# ── The inline view · [view:preset] (pass 447) ───────────────────
# The preset a line cuts to before it shows: `[view:x]` FIRST in the
# text of a narrate / say / think / interlude ("" for any other node).
# tools/audit/inline_view.py reads the same rule for every gate that
# asks which room a line is in.
func _inline_view(n: Dictionary) -> String:
	var t: String = _s(n, "t")
	if t != "narrate" and t != "say" and t != "think" and t != "interlude":
		return ""
	var text: String = _s(n, "text")
	if not text.begins_with("[view:"):
		return ""
	var m := _direct_rx.search(text)
	if m == null or m.get_string(1) != "view":
		return ""
	return m.get_string(2).strip_edges()


func _view_then_line(n: Dictionary, view: String) -> void:
	# `[view:preset]`, or `[view:preset fade]` to name the transition
	var parts: PackedStringArray = view.split(" ", false)
	var bgn: Dictionary = {"t": "bg", "src": "3d:" + parts[0]}
	if parts.size() > 1:
		bgn["transition"] = parts[1]
	if _pre_bg_idx >= 0 and _pre_bg_idx == _node_idx - 1:
		_pre_bg_idx = -1          # laid under the card that opened onto it
	else:
		await _bg_cut(bgn, true)
	match _s(n, "t"):
		"narrate":   _do_narrate(_directed_seen(n, "narrate"))
		"say":       _do_say(_directed_seen(n, "say"))
		"think":     _do_think(_directed_seen(n, "think"))
		"interlude": _do_interlude(_directed(n))


# ── Direction directives ─────────────────────────────────────────
# Strip leading [shot:...] / [panel:...] directives off a text
# node, dispatching each to the director, and return the node with
# the cleaned text. Zero directives → the original node untouched
# (the common path costs one regex miss). The scene-data dict is
# never mutated — SceneDataDB caches it, and a replay must see the
# directives again.
func _directed(n: Dictionary) -> Dictionary:
	var text: String = _s(n, "text")
	if text == "" or not text.begins_with("["):
		return n
	if _director != null:
		# the speaker's own face frame for a generic closeup (VnDirector).
		# (pass 802) A voice on the phone has no face here: a generic
		# closeup on a call / text / letter line is the listener's, never
		# the caller's own frame (vol 6 ch22: Carlos, in Houston, on the
		# Millers' porch; vol 7 ch20: Marina, in Eugene, at the cabin)
		_director.call("set_line_speaker", _s(n, "char") if _s(n, "t") == "say" and _s(n, "via") == "" else "")
	var stripped := text
	while true:
		var m := _direct_rx.search(stripped)
		if m == null:
			break
		var arg := m.get_string(2).strip_edges()
		if m.get_string(1) == "view":
			# first in the text: _dispatch already played the cut. Anywhere
			# else (scene_view_tag_audit refuses it) it still changes the
			# room, as a plain cut, so the line is never in the wrong one.
			if stripped != text:
				_do_bg({"t": "bg", "src": "3d:" + arg.get_slice(" ", 0)})
			stripped = stripped.substr(m.get_end(0))
			continue
		if m.get_string(1) == "shot" and _frame_2d_live():
			# a painting has no set to cut in: it reframes (pass 300)
			_frame_shot(arg, _s(n, "char") if _s(n, "t") == "say" else "")
		if m.get_string(1) == "sfx":
			# a spot effect is the engine's, with or without a director
			_cue_sfx(arg)
			stripped = stripped.substr(m.get_end(0))
			continue
		if m.get_string(1) == "air":
			# the weather, likewise
			_cue_air(arg)
			stripped = stripped.substr(m.get_end(0))
			continue
		if m.get_string(1) == "fx":
			# a set's own effect, the line it is told on
			_cue_fx(arg)
			stripped = stripped.substr(m.get_end(0))
			continue
		if _stage_on() and m.get_string(1) in ["shot", "stage", "mood", "beat", "trip", "portrait", "panel"]:
			# THE STAGE DIRECTS ITSELF: the cues written for the 3D view and its
			# portraits have their answer in resources/stages/. The mood is kept
			# for the first set after it, a beat keeps its sound.
			if m.get_string(1) == "mood":
				_live_mood = arg
			elif m.get_string(1) == "beat":
				var bt: Dictionary = VN_DIRECTOR_SCRIPT.BEATS.get(arg.to_lower(), {})
				if String(bt.get("sting", "")) != "":
					SFXBank.play(String(bt["sting"]), float(bt["vol"]))
			elif m.get_string(1) == "panel" and arg != "off":
				SaveSystem.mark_cg_seen("panel:" + arg)
			stripped = stripped.substr(m.get_end(0))
			continue
		if _director != null:
			match m.get_string(1):
				"shot":  _director.call("apply_shot", arg)
				"stage": _director.call("apply_stage", arg)
				"mood":
					_live_mood = arg
					_director.call("apply_mood", arg)
				"beat":  _director.call("apply_beat", arg)
				"trip":  _apply_trip_cue(arg)
				"register": _apply_register_cue(arg)
				"portrait": _chars.call("set_portrait_override", arg)
				_:
					_director.call("apply_panel", arg)
					# Paper-slide moment sound: a page turn on open, a
					# soft close on dismiss. Presets ship in SFXBank.
					SFXBank.play("menu_close" if arg == "off" else "page_turn", 0.55)
					if arg != "off":
						SaveSystem.mark_cg_seen("panel:" + arg)
		stripped = stripped.substr(m.get_end(0))
	if stripped == text:
		return n
	var n2 := n.duplicate()
	n2["text"] = stripped
	return n2


## `[fx:name state]` — a set's own effect, switched on the line that tells
## it (2026-12-18). The sprinklers on Meadowlark Circle came on whenever the
## set loaded — at the prelude's first frame, before "The sprinkler systems
## on Meadowlark Circle come on at 6:12", and ran on through "At 6:28, the
## sprinklers … finish their cycle". The effect nodes join group "vn_fx" and
## take `on_fx_cue(name, state)`; the state is the SCENE's (like the
## weather): kept in Engine meta "vn_fx_state", read by an effect that loads
## later (a cut back to the set finds them already running), replayed on a
## resume, cleared when the next scene opens.
##   [fx:sprinklers on]    the sequence starts, lot by lot (SprinklerFX)
##   [fx:sprinklers off]   the cycle ends; the cracked head sputters last
var _fx_state: Dictionary = {}

func _cue_fx(arg: String) -> void:
	var parts: PackedStringArray = arg.split(" ", false)
	if parts.is_empty():
		return
	var state: String = parts[1] if parts.size() > 1 else "on"
	_fx_state[parts[0]] = state
	Engine.set_meta("vn_fx_state", _fx_state)
	get_tree().call_group("vn_fx", "on_fx_cue", parts[0], state)


## `[air:name]` — the weather from this line on (THE SOUND PASS draft 7).
## A room tone belongs to a view; the weather belongs to the SCENE: it
## stays through every cut of view (AudioMgr re-voices it for indoors,
## outdoors or a car) until `[air:clear]`, or until the next scene opens
## without it.
##   [air:rain]         steady rain          [air:rain_light]   thin rain
##   [air:storm]        a thunderstorm's rain (thunder is `[sfx:vn_thunder]`)
##   [air:clear]        it stops
##   [air:rain out]     heard as outdoors (or `in`) whatever the view is,
##                      until the view changes
var _air: String = ""           # the scene's weather cue, as written ("" = none)

func _cue_air(arg: String) -> void:
	var parts: PackedStringArray = arg.split(" ", false)
	if parts.is_empty():
		return
	var name_s: String = parts[0]
	if name_s == "clear" or name_s == "off" or name_s == "none":
		_air = ""
		AudioMgr.set_weather("")
		return
	_air = name_s
	AudioMgr.set_weather(name_s, parts[1] if parts.size() > 1 else "")


## The weather a scene OPENS on: an `[air:]` cue on its first line of text
## ("" = none). A scene that opens on the weather already up keeps it
## without a dip; any other scene starts dry. A scene with no line of text
## at all (a menu of choices: the Missing Link's hubs) returns "*": it is
## not a scene change to the ear, and the weather stays as it is.
func _opening_air(nodes: Array) -> String:
	for nv: Variant in nodes:
		if not (nv is Dictionary):
			continue
		var n: Dictionary = nv
		var t: String = _s(n, "t")
		if t != "narrate" and t != "say" and t != "think" and t != "interlude":
			continue
		var text: String = _s(n, "text")
		while text.begins_with("["):
			var m := _direct_rx.search(text)
			if m == null:
				break
			if m.get_string(1) == "air":
				return m.get_string(2).strip_edges().get_slice(" ", 0)
			text = text.substr(m.get_end(0))
		return ""
	return "*"


## `[sfx:name]` — a spot effect on this line (THE SOUND PASS draft 2). The
## name is an SFXBank preset (the vn_* foley).
##   [sfx:vn_knock]            as the line begins
##   [sfx:vn_knock 0.4]        at that level (0 – 1; default SFX_CUE_VOL,
##                             under the voice, not over it)
##   [sfx:vn_shop_bell @62%]   when the VOICE is 62% through its take —
##                             "Phil pays. He leaves. The bell chimes."
##                             (an unvoiced line: 62% of a reader's time)
##   [sfx:vn_shop_bell @1.5]   that many seconds into the line
##   [sfx:vn_knock pre]        the sound first: the line's voice starts after
##                             it (auto-play waits with it)
## A late cue does not play if the reader has moved on by then.
const SFX_CUE_VOL := 0.5
const SFX_PRE_SHARE := 0.6      # `pre`: the voice waits this share of the sound's length …
const SFX_PRE_MIN_S := 0.25     # … but at least this
const SFX_PRE_MAX_S := 0.9      # … and never longer than this (a long ring is spoken over its tail)
var _voice_hold_s: float = 0.0  # set by a `pre` cue for the line now starting
var _voice_pending: bool = false   # the line's voice is waiting out a `pre` sound
var _voice_pend_serial: int = 0
var _sfx_pending: Array[Dictionary] = []      # percent cues waiting for this line's voice
# A LATE SOUND GETS ITS BEAT (draft 10): "…and drives away." — the car is
# heard go before the next line speaks. A cue in the last fifth of a voiced
# line, for a sound a second long or more, keeps auto-play on the page until
# SFX_TAIL_SHARE of the sound has played (never more than SFX_TAIL_MAX_S).
const SFX_TAIL_FROM := 0.80
const SFX_TAIL_MIN_LEN_S := 1.0
const SFX_TAIL_SHARE := 0.45
const SFX_TAIL_MAX_S := 1.6
var _sfx_tail_at: float = 0.0     # seconds into the take before which the page does not turn
var _sfx_tail_line_at: float = 0.0   # the same for an UNVOICED line: seconds since the line came up

func _cue_sfx(arg: String) -> void:
	var parts: PackedStringArray = arg.split(" ", false)
	if parts.is_empty() or not Settings.spot_sfx:
		return
	var cue: Dictionary = {"preset": parts[0], "vol": SFX_CUE_VOL, "at": 0.0, "frac": -1.0}
	for i in range(1, parts.size()):
		var bit: String = parts[i]
		if bit == "pre":
			# the sound FIRST, then the line: the voice is held a share of the
			# sound's length ("There was a knock." after the knock, not over it)
			_voice_hold_s = clampf(SFXBank.length_of(String(cue["preset"])) * SFX_PRE_SHARE, SFX_PRE_MIN_S, SFX_PRE_MAX_S)
			continue
		if bit.begins_with("@") and bit.ends_with("%"):
			cue["frac"] = clampf(bit.substr(1, bit.length() - 2).to_float() / 100.0, 0.0, 1.0)
		elif bit.begins_with("@"):
			cue["at"] = maxf(bit.substr(1).to_float(), 0.0)
		else:
			cue["vol"] = clampf(bit.to_float(), 0.0, 1.0)
	if float(cue["frac"]) >= 0.0:
		_sfx_pending.append(cue)      # timed once the line's voice has started
	elif float(cue["at"]) > 0.0:
		_sfx_after(String(cue["preset"]), float(cue["vol"]), float(cue["at"]), false)
	else:
		SFXBank.play(String(cue["preset"]), float(cue["vol"]))


## Percent cues, once the line is up: a share of the take's length when it
## has a voice, of a silent reader's time when it has none.
func _sfx_schedule_pending(n: Dictionary, voiced: bool) -> void:
	_sfx_tail_line_at = 0.0        # each line of text starts owing no sound a beat
	if _sfx_pending.is_empty():
		return
	var span_s: float = AudioMgr.voice_length() if voiced else float(_spoken_len(n)) / AUTO_READ_CPS
	for cue: Dictionary in _sfx_pending:
		var at: float = span_s * float(cue["frac"])
		if float(cue["frac"]) >= SFX_TAIL_FROM:
			var len_s: float = SFXBank.length_of(String(cue["preset"]))
			if len_s >= SFX_TAIL_MIN_LEN_S:
				var until: float = at + minf(len_s * SFX_TAIL_SHARE, SFX_TAIL_MAX_S)
				if voiced:
					_sfx_tail_at = maxf(_sfx_tail_at, until)
				elif _s(n, "voice") == "" and not (_vspan_first >= 0 and _node_idx - 1 <= _vspan_last and _node_idx - 1 > _vspan_first):
					# an unvoiced line (not a later page of a take): from the
					# moment the line came up
					_sfx_tail_line_at = maxf(_sfx_tail_line_at, until)
		if at <= 0.05:
			SFXBank.play(String(cue["preset"]), float(cue["vol"]))
		else:
			_sfx_after(String(cue["preset"]), float(cue["vol"]), at, voiced)
	_sfx_pending.clear()


func _sfx_after(preset: String, vol: float, at: float, with_voice: bool) -> void:
	var scene_was: String = _scene_id
	var node_was: int = _node_idx
	var span_was: int = _vspan_first
	get_tree().create_timer(at).timeout.connect(func() -> void:
		if _scene_id != scene_was:
			return
		# a voiced line: still on one of the take's pages (so `@100%` lands in
		# the pause after the last word); an unvoiced one: the same page
		var still: bool = (_vspan_first == span_was and _node_idx - 1 <= _vspan_last) if with_voice \
				else _node_idx == node_was
		if still:
			SFXBank.play(preset, vol))


## _directed() + the director's eye on the art in the room (2026-10-14):
## a narration line that names a picture hanging here holds on it for the
## line (VnDirector.consider_line); the line's own [shot:] always wins.
func _directed_seen(n: Dictionary, kind: String) -> Dictionary:
	var raw: String = _s(n, "text")
	var cued: bool = raw.begins_with("[") and raw.find("[shot:") != -1
	var d: Dictionary = _directed(n)
	if _director != null and not _stage_on():      # a stage's camera has its own shots
		# a voice on the phone / in a text / a letter is not in the room:
		# it never turns the camera (VnDirector._speaker_turn)
		_director.call("consider_line", _s(d, "text"), kind, cued,
			_s(n, "char") if kind == "say" and _s(n, "via") == "" else "")
	_frame_line(kind, _s(n, "char") if kind == "say" else "", cued)
	_cast_line_tick(kind, n, _s(d, "text"))
	return d


# ── THE CAST LEAVES WHEN THE TEXT LEAVES THEM (2026-11-08) ──────────
# The user: "models hanging out in scenes and disappearing suddenly,
# very jarring." A figure appeared when they first spoke and stood there
# until a `hide` few scenes write — through long narration about other
# things — then dropped out in one frame at the next place change. Now a
# figure who has not spoken, thought or been named for PORTRAIT_IDLE_LINES
# lines steps out (the slot's fade); they come back, fading in, when the
# text turns to them again.
const PORTRAIT_IDLE_LINES := 6
var _cast_line: int = 0
var _cast_seen: Dictionary = {}       # character key -> the line they were last in


func _cast_note(char_name: String) -> void:
	if _chars == null or char_name == "":
		return
	var key: String = String(_chars.call("char_key", char_name))
	if key != "" and key != "none":
		_cast_seen[key] = _cast_line


func _cast_line_tick(kind: String, n: Dictionary, text: String) -> void:
	if _chars == null or not _chars.has_method("visible_cast"):
		return
	_cast_line += 1
	if kind == "say" or kind == "think":
		_cast_note(_s(n, "char"))
	var low: String = text.to_lower()
	var cast: Dictionary = _chars.call("visible_cast")
	for pos: Variant in cast:
		var key: String = String(cast[pos])
		if key == "":
			continue
		if not _cast_seen.has(key):
			_cast_seen[key] = _cast_line
		# named in the line ("Sam looks at her", "Mr. Henderson"): still in it
		for part: String in key.split("_", false):
			if part.length() >= 3 and _has_word(low, part):
				_cast_seen[key] = _cast_line
				break
		if _cast_line - int(_cast_seen[key]) >= PORTRAIT_IDLE_LINES:
			_chars.call("hide_at", String(pos))
			_cast_seen.erase(key)
			print("[GameEngine] CAST  %s steps out (%d lines without them)" % [key, PORTRAIT_IDLE_LINES])


func _has_word(low: String, word: String) -> bool:
	var at: int = low.find(word)
	while at != -1:
		var before: String = low[at - 1] if at > 0 else " "
		var after_i: int = at + word.length()
		var after: String = low[after_i] if after_i < low.length() else " "
		if not _is_word_char(before) and not _is_word_char(after):
			return true
		at = low.find(word, at + 1)
	return false


func _phone_close() -> void:
	if _phone != null and bool(_phone.call("is_showing")):
		_phone.call("hide_thread")
	if _dlg != null:
		_dlg.call("set_extra_occupied", "")
	_phone_idle = 0


func _do_narrate(n: Dictionary) -> void:
	_plate_opened = false
	# the thread stays up through a line or two of narration ("She types
	# back."), and closes after three
	if _phone != null and bool(_phone.call("is_showing")):
		_phone_idle += 1
		if _phone_idle >= 3:
			_phone_close()
	var text: String = _s(n, "text")
	_log.append({"role": "narrate", "text": text})
	AudioMgr.set_sfx_pan(0.0)
	AudioMgr.duck()
	var subject: String = _narration_subject(text)
	if subject != "":
		_ensure_portrait(subject, "neutral")
	_chars.call("activate_speaker", subject.to_lower())
	_push_scene_light()
	_chars.call("direct_line", "", text, "", "narrate")
	_chars.call("set_insert_quiet", _director != null and bool(_director.call("insert_showing")))
	_chars.call("set_featured", String(_director.call("featured_key")) if _director != null else "")
	_dlg.visible = true
	_dlg.call("show_narrate", text)
	_play_line_voice(n)
	_set_vn_focus(false)
	_wait()


func _do_say(n: Dictionary) -> void:
	_plate_opened = false
	var char_name: String = _s(n, "char")
	var text: String      = _s(n, "text")
	var expr: String      = _s(n, "expr", "neutral")
	_log.append({"role": "say", "char": char_name, "text": text})
	# (2026-10-27, the Deck: "why is diego in this scene?") a line that comes
	# BY TEXT ("via": "text" — the phone's messages in vols 5-6) is read, not
	# spoken: the sender is somewhere else and is not put on screen. Diego's
	# morning texts in ch15 had summoned him into the Kwik Stop, beside Sam and
	# Mark, for two hundred lines.
	var via: String = _s(n, "via")
	if via == "text" or via == "call":
		# on the phone: the reader (on screen) or the absent party, whose
		# portrait is the phone itself (the user: "their portrait should look
		# like a phone image/text message, not in scene with the character")
		var outgoing: bool = bool(_chars.call("has_character", char_name))
		# (2026-10-27, the Deck: "BASIC VISUAL NOVEL FUMBLES. Text from Diego on
		# top portrait") the phone stands on the side the reader's portrait
		# does NOT, and the dialogue column treats that side as taken
		var occ: Array = _chars.call("occupied_slots")
		var phone_side: String = "left" if (occ.has("right") or occ.has("center")) and not occ.has("left") else "right"
		# (2026-12-26) a stage that shows the message on the phone in somebody's
		# own hand ("phone_in_hand" in its file) needs no second phone beside it
		# (2027-01-01) "box": it is on a screen in the room (Maya's ThinkPad), and the words stand in the box as any line does
		var in_hand: Variant = _stage_plan.get("phone_in_hand", false) if _stage_on() else false
		if in_hand is bool and not in_hand:
			_phone.call("set_side", phone_side)
			_phone.call("push", char_name, _directive_rx.sub(text, "", true).strip_edges(), outgoing, via)
			_dlg.call("set_extra_occupied", phone_side)
			_phone_idle = 0
	elif via == "letter":
		# (2026-12-18) a LETTER or a note read on the page ("via": "letter"):
		# the writer is not in the room. F.T.'s note to Rick stood F.T. in the
		# back office of Cosmic Comics beside the desk it lay on.
		_phone_close()
	else:
		_ensure_portrait(char_name, expr)
		_phone_close()
	_cue_signature(char_name)
	_chars.call("update_expression", char_name.to_lower(), expr)
	AudioMgr.set_sfx_pan(_char_pan(char_name))
	AudioMgr.duck()
	if via == "" or bool(_chars.call("has_character", char_name)):
		_chars.call("activate_speaker", char_name.to_lower())
	_push_scene_light()
	# (pass 383) the cast is back when the camera is back. A spoken line
	# that names the object keeps the look (VnDirector) and is heard over
	# it; any other has already cut to the room. `false` here put both
	# figures, full size, over the close-up the line was still holding.
	_chars.call("set_insert_quiet", _director != null and bool(_director.call("insert_showing")))
	_chars.call("direct_line", char_name.to_lower(), text, expr, "say")
	_chars.call("set_featured", String(_director.call("featured_key")) if _director != null else "")
	_dlg.visible = true
	_dlg.call("show_say", char_name, text)
	if via == "text" and not (_stage_on() and _stage_plan.get("phone_in_hand", false) is String):
		# (2026-10-27) a text message reads in the phone — the box repeating it
		# under the thread was a duplicate. The line still goes to the backlog
		# (show_say logs it), is complete at once, and one press moves on.
		_dlg.call("finish_typing")
		_dlg.visible = false
	_play_line_voice(n)
	_set_vn_focus(true)
	_wait()


func _do_think(n: Dictionary) -> void:
	_plate_opened = false
	var char_name: String = _s(n, "char")
	var expr: String      = _s(n, "expr", "neutral")
	_ensure_portrait(char_name, expr)
	_cue_signature(char_name)
	AudioMgr.set_sfx_pan(_char_pan(char_name))
	AudioMgr.duck()
	_chars.call("activate_speaker", char_name.to_lower())
	_push_scene_light()
	# (pass 383) as for a spoken line: a thought over an object the camera
	# still holds is heard over it, the thinker's figure not laid across it
	_chars.call("set_insert_quiet", _director != null and bool(_director.call("insert_showing")))
	_chars.call("direct_line", char_name.to_lower(), _s(n, "text"), expr, "think")
	_chars.call("set_featured", String(_director.call("featured_key")) if _director != null else "")
	_dlg.visible = true
	_dlg.call("show_think", char_name, _s(n, "text"))
	_play_line_voice(n)
	_set_vn_focus(true)
	_wait()


## The locale's light for the 3D portraits (keyed to the room, rim
## contrasting it). {} when no 3D locale is up.
func _push_scene_light() -> void:
	var light: Dictionary = {}
	if _bg_3d_node != null and is_instance_valid(_bg_3d_node) and _bg_3d_node.visible \
			and _bg_3d_node.has_method("get_scene_light"):
		light = _bg_3d_node.call("get_scene_light")
	_chars.call("set_scene_light", light)


func _char_pan(char_name: String) -> float:
	var pos: String = _chars.call("get_pos_for_char", char_name.to_lower())
	match pos:
		"left":  return -0.3
		"right": return  0.3
	return 0.0


func _do_choice(n: Dictionary) -> void:
	_plate_opened = false
	_dlg.visible = false
	AudioMgr.stop_voice()
	AudioMgr.unduck()
	# Hide the portraits while choosing. Portrait3D SubViewports render
	# every frame (UPDATE_ALWAYS) and keep their idle-sway going, so
	# without this they draw and animate over the choice buttons.
	_chars.visible = false
	var all_opts: Array = n.get("opts", [])
	# Flag-gated options (the VERB COIN, 2026-09-07): an option with
	# "hide_if_flag" disappears once its flag is set — a verb the player
	# has spent; "only_if_flag" is the inverse. The coin re-presents
	# itself after each branch via {"t":"jump","goto":coin}.
	var opts: Array = []
	for ov in all_opts:
		var o: Dictionary = ov
		if o.has("hide_if_flag") and bool(_flags.get(String(o.get("hide_if_flag")), false)):
			continue
		if o.has("only_if_flag") and not bool(_flags.get(String(o.get("only_if_flag")), false)):
			continue
		# THE INVENTORY (2026-09-19, design row): an option with
		# "needs_item" shows only while that item is held. Items ride
		# in _flags as "item:<name>" so they save with everything else.
		if o.has("needs_item") and not _has_item(String(o.get("needs_item"))):
			continue
		# Vol 1-4 hub gating ("requires" / "hide_if" — the Vol IV desk):
		# the source-text branch's grammar, kept alongside the coin's.
		if not _opt_visible(o):
			continue
		opts.append(o)
	if opts.is_empty():
		_chars.visible = not _stage_on()
		_dlg.visible = true
		_run_next()
		return
	_choices.visible = true
	_choice_key = "%s#%d" % [_scene_id, _node_idx]
	_choice_opts = opts
	_auto_wait_t = 0.0
	_choices.call("present", n.get("prompt", ""), opts,
		func(idx: int) -> void:
			_choices.visible = false
			_chars.visible = not _stage_on()
			_dlg.visible = true
			var opt: Dictionary = opts[idx]
			# An option may set a flag directly · the cheap way for a
			# choice to be remembered without goto-index surgery.
			if opt.has("flag"):
				_flags[String(opt["flag"])] = opt.get("val", true)
			# An option may pick something up ("item") or use it up
			# ("drop_item"); the HUD's ITEMS strip follows.
			if opt.has("item"):
				_give_item(String(opt["item"]))
			if opt.has("drop_item"):
				_drop_item(String(opt["drop_item"]))
			# SKILLS EARN (2026-09-17). An option with "skill" trains
			# that skill by one (or "amount") when taken — the choice IS
			# the practice. Before this, nothing in the game ever raised
			# a skill: the five started at zero and every "[LOGIC] …"
			# option took its fail branch, silently, since the first
			# build (see tools/audit/consequence_map.py).
			if opt.has("skill"):
				_train_skill(String(opt["skill"]), int(opt.get("amount", 1)),
					"%s#%d:%d" % [_scene_id, _node_idx, idx])
			if opt.has("check"):
				_resolve_check(opt)
			elif opt.has("scene"):
				_load_scene(opt["scene"])
			elif opt.has("goto"):
				_node_idx = int(opt["goto"])
				_run_next()
			else:
				_run_next()
	, String(n.get("style", "")), String(n.get("hotspot", "")))


# `once_key` names the option (scene#node:index): an option trains its
# skill ONCE per playthrough. The vol 1 diner hub loops back to its
# choice after every exploration, and "Read the laminated menu" must
# not be a logic mill. The spent keys ride in _flags, so they save.
# ── THE INVENTORY (2026-09-19) ───────────────────────────────────
# SCUMM grammar's second half: a verb coin can PICK UP, and a later
# option can need what was picked up. Held items are flags named
# "item:<name>" (they save, they survive a scene load); the HUD bar
# shows them as a strip of small caps beside the chapter whisper.
const ITEM_PREFIX := "item:"


func _has_item(name: String) -> bool:
	return bool(_flags.get(ITEM_PREFIX + name, false))


func _held_items() -> Array[String]:
	var out: Array[String] = []
	for k in _flags.keys():
		var key: String = String(k)
		if key.begins_with(ITEM_PREFIX) and bool(_flags[k]):
			out.append(key.substr(ITEM_PREFIX.length()))
	out.sort()
	return out


func _give_item(name: String) -> void:
	if name == "" or _has_item(name):
		return
	_flags[ITEM_PREFIX + name] = true
	_refresh_items()
	if _toast != null:
		_toast.call("show_toast", {"title": "TAKEN", "subtitle": name})


func _drop_item(name: String) -> void:
	if not _has_item(name):
		return
	_flags.erase(ITEM_PREFIX + name)
	_refresh_items()


func _refresh_items() -> void:
	if _hud != null and _hud.has_method("update_items"):
		_hud.call("update_items", _held_items())


func _train_skill(skill: String, amount: int, once_key: String = "") -> void:
	if skill == "" or not _skills.has(skill) or amount == 0:
		return
	if once_key != "":
		var spent := "_trained:" + once_key
		if bool(_flags.get(spent, false)):
			return
		_flags[spent] = true
	_skills[skill] = int(_skills.get(skill, 0)) + amount
	if _hud != null and _hud.has_method("update_skills"):
		_hud.call("update_skills", _skills)
	if _toast != null:
		_toast.call("show_toast", {
			"title":    skill.to_upper(),
			"subtitle": "%d" % int(_skills[skill]),
		})


func _opt_visible(o: Dictionary) -> bool:
	var req = o.get("requires", null)
	if req != null:
		var keys: Array = req if req is Array else [req]
		for k in keys:
			if not bool(_flags.get(str(k), false)):
				return false
	var hide_key = o.get("hide_if", null)
	if hide_key != null and bool(_flags.get(str(hide_key), false)):
		return false
	return true


# Scene data puts pass/fail as siblings of `check` on the option
# (e.g. {"check": {"skill": "logic", "diff": 9}, "pass": 11, "fail": 8});
# older/hand-authored data nests them inside `check`. Accept both: the
# caller passes the whole option, and a bare check dict still works.
func _resolve_check(opt: Dictionary) -> void:
	var check: Dictionary = opt.get("check", opt)
	var skill: String = check.get("skill", "")
	var diff:  int    = int(check.get("diff", 0))
	var pass_idx: int = int(opt.get("pass", check.get("pass", _node_idx)))
	var fail_idx: int = int(opt.get("fail", check.get("fail", _node_idx)))
	_node_idx = pass_idx if int(_skills.get(skill, 0)) >= diff else fail_idx
	_run_next()


# ── Early shows held (2026-10-19, the director) ───────────────────
# 101 `show` nodes across the game put a character on screen six or more
# lines before they speak or are named — Mackenzie standing through the
# Lovers' opening while the narration was about the house and Philip. A
# show is HELD when its character neither speaks nor is named for
# SHOW_HOLD_LINES lines and somebody else speaks or acts in between (or the
# gap reaches SHOW_HOLD_FAR): it plays at their first line or mention.
# The look-ahead stops at a choice or a jump (control flow is never
# guessed); a character never found again shows as written; a resume's
# fast-forward shows as written.
const SHOW_HOLD_LINES := 6
const SHOW_HOLD_FAR := 10
var _held_shows: Dictionary = {}      # node index → the held show node


func _show_hold_until(n: Dictionary) -> int:
	var key: String = String(_chars.call("char_key", _s(n, "char")))
	if key == "" or _replaying:
		return -1
	var names: Array[String] = []
	var raw0: String = _s(n, "char").replace("_", " ").to_lower().strip_edges()
	if raw0.length() >= 3:
		names.append(raw0)
	for nm_v: Variant in _scene_cast.keys():
		if String(_chars.call("char_key", String(_scene_cast[nm_v]))) == key and not names.has(String(nm_v)):
			names.append(String(nm_v))
	var nodes: Array = _scene_data.get("nodes", [])
	var lines: int = 0
	var speakers: Dictionary = {}      # who speaks in the gap: may be talking TO the held character
	var subjects: Dictionary = {}      # who the narration follows in the gap
	for j in range(_node_idx, nodes.size()):
		if not (nodes[j] is Dictionary):
			continue
		var y: Dictionary = nodes[j]
		var t: String = _s(y, "t")
		if t == "choice" or t == "jump" or t == "goto":
			return -1
		if t == "show" and String(_chars.call("char_key", _s(y, "char"))) == key:
			return -1
		if t != "say" and t != "think" and t != "narrate":
			continue
		lines += 1
		if t != "narrate":
			var sk: String = String(_chars.call("char_key", _s(y, "char")))
			if sk == key:
				return j if _show_hold_worth(lines, speakers, subjects, key) else -1
			speakers[sk] = true
			continue
		var low: String = _directive_rx.sub(_s(y, "text"), "", true).to_lower()
		for nm: String in names:
			var at: int = low.find(nm)
			while at >= 0:
				var before_ok: bool = at == 0 or not _is_word_char(low[at - 1])
				var after_i: int = at + nm.length()
				var after_ok: bool = after_i >= low.length() or not _is_word_char(low[after_i])
				if before_ok and after_ok:
					return j if _show_hold_worth(lines, speakers, subjects, key) else -1
				at = low.find(nm, at + 1)
		var subj: String = _narration_subject(_s(y, "text"))
		if subj != "":
			subjects[String(_chars.call("char_key", subj))] = true
	return -1


## Hold a show only when the narration follows someone OUTSIDE the exchange
## (Philip at the faucet while Mackenzie stood there) or runs SHOW_HOLD_FAR
## lines with nobody speaking. A speaker in the gap may be talking to the
## held character (Per to Lena for a hundred lines: she stays).
func _show_hold_worth(lines: int, speakers: Dictionary, subjects: Dictionary, key: String) -> bool:
	var gap: int = lines - 1
	if gap < SHOW_HOLD_LINES:
		return false
	for sk: Variant in subjects.keys():
		if String(sk) != key and not speakers.has(sk):
			return true
	return speakers.is_empty() and gap >= SHOW_HOLD_FAR


func _is_word_char(c: String) -> bool:
	return c != c.to_upper() or c != c.to_lower() or (c >= "0" and c <= "9") or c == "_"


func _do_show(n: Dictionary) -> void:
	var hold: int = _show_hold_until(n)
	if hold >= 0:
		_held_shows[hold] = n
		return
	_show_now(n)


func _show_now(n: Dictionary) -> void:
	var char_name: String = n.get("char", "")
	if _stage_on():                          # standing in the room already, or not in it
		_cue_signature(char_name)
		return
	# a special-occasion 2D image for this character (2D is otherwise retired)
	var sp2d: String = String(n.get("portrait_2d", ""))
	if sp2d != "":
		_chars.call("allow_special_2d", char_name.to_lower(), sp2d)
	_chars.call("show_character",
		char_name.to_lower(),
		n.get("expr", "neutral"),
		n.get("pos",  "center"),
		n.get("facing", "")
	)
	_cast_note(char_name)
	_cue_signature(char_name)


# The character's first appearance in this scene — shown or speaking —
# unlocks every catalog track that names them (the Music Player's dot)
# and, if one of those is their SIGNATURE, plays it once over the room
# and hands the bed back. Once per character per scene.
func _cue_signature(char_name: String) -> void:
	# Use the CharLayer slug fn so "The Demon"/"oil exec"/etc collapse
	# the same way they do for portrait lookups + accents.
	var char_key: String = _chars.call("char_key", char_name)
	if char_key == "" or char_key == "none" or _signatures_cued.has(char_key):
		return
	_signatures_cued[char_key] = true
	AudioMgr.unlock_tracks_for_character(char_key)
	if not _replaying and AudioMgr.has_method("cue_signature"):
		AudioMgr.cue_signature(char_key)


func _do_hide(n: Dictionary) -> void:
	var pos: String = n.get("pos", "")
	if pos == "":
		_chars.call("hide_all", true)
	else:
		_chars.call("hide_at", pos)


# Persistent label in the top-right corner of the viewport showing
# the bg asset path the engine is currently loading. Created lazily
# on first call, then just updated with new text.
var _bg_debug_label: Label = null

func _set_bg_debug_label(src: String) -> void:
	if _bg_debug_label == null:
		_bg_debug_label = Label.new()
		_bg_debug_label.add_theme_font_size_override("font_size", 12)
		_bg_debug_label.add_theme_color_override("font_color", Color(0.95, 0.85, 0.55))
		_bg_debug_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
		_bg_debug_label.add_theme_constant_override("outline_size", 3)
		_bg_debug_label.set_anchors_preset(Control.PRESET_TOP_RIGHT)
		_bg_debug_label.offset_left  = -560.0
		_bg_debug_label.offset_top   = 6.0
		_bg_debug_label.offset_right = -8.0
		_bg_debug_label.offset_bottom = 22.0
		_bg_debug_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		_bg_debug_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_bg_debug_label.z_index = UI_Z + 3
		add_child(_bg_debug_label)
	_bg_debug_label.text = "bg: " + src


const BACKGROUND_3D_SCENE := preload("res://scenes/vn/Background3D.tscn")
var _bg_3d_node: SubViewportContainer = null
# THE TRIP's feedback rect (2026-09-11) — see the mount site in _ready.
var _trip_fb: Control = null


# A CUT TO ANOTHER PLACE CLEARS THE STAGE (2026-10-01). The Deck: "character
# not in scene is present" — vol6 prelude: Henderson thinks "Huh." in the
# darkroom (auto-shown by his line), the scene cuts to Maya's bedroom, and
# he stood beside her through her whole monologue. Nothing ever hid him;
# 185 place-to-place cuts in the corpus relied on someone remembering a
# `hide`. Now a bg in a DIFFERENT place (another locale GLB — a second
# camera in the same room keeps everyone) hides every portrait; a figure
# who belongs in the new place is shown by the scene's `show` after the
# cut, or comes back by itself on its next line (_ensure_portrait).
const BG3D_SCRIPT := preload("res://scripts/vn/Background3D.gd")
const PORTRAIT3D_SCRIPT := preload("res://scripts/vn/Portrait3D.gd")
var _bg_place: String = ""


## BG PLACES (2026-10-16): the vols 1-4 scenes name flat pictures
## (assets/backgrounds/<stem>.jpg) that were never made; bg_places.json maps
## each stem to the 3D set that plays it (exact, reuse or a stand-in until
## the place is built). A stem with no set (a picture still to paint) and
## any 3d: or unknown src pass through unchanged.
const BG_PLACES_PATH := "res://resources/vn/bg_places.json"
static var _bg_places: Dictionary = {}
static var _bg_places_loaded: bool = false


static func resolve_bg(src: String, scene_id: String = "") -> String:
	if src == "" or src.begins_with("3d:"):
		return src
	if not _bg_places_loaded:
		_bg_places_loaded = true
		var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(BG_PLACES_PATH))
		if typeof(data) == TYPE_DICTIONARY:
			var places: Variant = (data as Dictionary).get("places", {})
			if typeof(places) == TYPE_DICTIONARY:
				_bg_places = places
	var stem: String = src.get_file().get_basename()
	var entry: Variant = _bg_places.get(stem, null)
	if typeof(entry) != TYPE_DICTIONARY:
		return src
	# by_scene: one stem, different views per scene (the sleep lab at work
	# vs. at night) — {"by_scene": {"<scene_id>": "3d:<preset>"}}
	var by_scene: Variant = (entry as Dictionary).get("by_scene", null)
	if scene_id != "" and typeof(by_scene) == TYPE_DICTIONARY:
		var override: Variant = (by_scene as Dictionary).get(scene_id, null)
		if typeof(override) == TYPE_STRING and String(override) != "":
			return String(override)
	var to: Variant = (entry as Dictionary).get("to", null)
	if typeof(to) == TYPE_STRING and String(to) != "":
		return String(to)
	return src


# (2026-12-23) The places pass of vols 8-9 names a place's picture at
# another hour (…_night.jpg) once the text goes there often enough. Until
# that picture is made, the place's own picture stands in for it — the
# place at the wrong hour, never an empty screen.
static func hour_fallback(src: String) -> String:
	var re: RegEx = RegEx.create_from_string("_(day|night|dusk|dawn)(\\.[a-z]+)$")
	var m: RegExMatch = re.search(src)
	if m == null or ResourceLoader.exists("res://" + src) or FileAccess.file_exists("res://" + src):
		return src
	var base: String = src.substr(0, m.get_start()) + m.get_string(2)
	if ResourceLoader.exists("res://" + base) or FileAccess.file_exists("res://" + base):
		return base
	return src


func _place_of(src: String) -> String:
	src = resolve_bg(src, _scene_id)
	if not src.begins_with("3d:"):
		return src
	var presets: Dictionary = BG3D_SCRIPT.CAMERA_PRESETS
	var spec: Dictionary = presets.get(src.substr(3), {})
	var glb: String = String(spec.get("requires_glb", ""))
	if glb == "":
		glb = String(spec.get("scene", src))
	return glb


# ── Place changes inside a scene (2026-11-05) ────────────────────
# The user: "I want a portrait fade in and out, the hard cuts and
# disappearances feel weird in spots. Fades, stylized transitions, also
# possible. Fade in and out into scenes. Director can use the text for
# context." A `bg` node that moves the story to ANOTHER PLACE no longer
# swaps the picture (and drops every portrait) in one frame: it plays a
# transition and holds the story until it is done. The style comes from
# the node's own "transition" ("dissolve" | "fade" | "flash" | "cut"),
# else from the text around it:
#   · flash — a dream, a memory, a vision: a pale dip
#   · fade  — time passes ("later", "the next morning", a clock time, a
#             "—" break): through black
#   · dissolve — the action carries on into the next room: the old frame
#             melts into the new one
# Same place (another preset of one set) and the save-resume fast-forward
# stay instant: there is nothing to cross.
const XF_FADE_OUT := 0.32
const XF_FADE_IN := 0.5
const XF_DISSOLVE := 0.75
const XF_FLASH_OUT := 0.14
const XF_FLASH_IN := 0.55
const XF_READY_MAX := 90            # frames to wait for a heavy set to load under the cover
# THE REGISTER'S DISSOLVE (pass 298): in a volume with a visual register
# the dissolve is that register's own — the still drains off along a slow
# noise field and its breaking edge glows in the register's ink
# (assets/shaders/vn_transition.gdshader). domestic / base / slowstick keep
# the plain dissolve.
const XF_SHADER := preload("res://assets/shaders/vn_transition.gdshader")
const XF_REGISTER_STYLE := {
	"arcana":      {"edge": Color(1.0, 0.70, 0.30, 0.72), "scale": 2.4, "flow": Vector2(0.0, 0.45), "halftone": 0.0, "secs": 1.0, "fade": Color(0.07, 0.045, 0.02)},
	"milk_honey":  {"edge": Color(0.95, 0.52, 0.78, 0.72), "scale": 1.8, "flow": Vector2(0.35, 0.25), "halftone": 0.0, "secs": 1.1, "fade": Color(0.11, 0.04, 0.08)},
	"community":   {"edge": Color(1.0, 0.36, 0.62, 0.76), "scale": 3.6, "flow": Vector2(0.0, 0.0), "halftone": 1.0, "secs": 0.85, "fade": Color(0.94, 0.91, 0.84)},
	"xerox":       {"edge": Color(0.30, 0.82, 0.80, 0.72), "scale": 3.6, "flow": Vector2(0.0, 0.0), "halftone": 1.0, "secs": 0.85, "fade": Color(0.92, 0.92, 0.90)},
	"small_wood":  {"edge": Color(0.86, 0.80, 0.70, 0.44), "scale": 1.6, "flow": Vector2(0.25, 0.0), "halftone": 0.0, "secs": 1.1, "fade": Color(0.05, 0.06, 0.07)},
	"signal":      {"edge": Color(0.36, 0.86, 0.84, 0.68), "scale": 2.8, "flow": Vector2(0.0, -0.3), "halftone": 0.0, "secs": 0.95, "fade": Color(0.02, 0.06, 0.07)},
	"triumvirate": {"edge": Color(1.0, 0.56, 0.42, 0.68), "scale": 2.6, "flow": Vector2(-0.3, 0.2), "halftone": 0.0, "secs": 0.95, "fade": Color(0.08, 0.035, 0.02)},
}
var _xf_cover: ColorRect = null
var _xf_src: String = ""            # the bg on screen (set by _do_bg, the resume path included)
## (2026-12-07, pass 611) the scene's mood as last cued. A `[view:]` cut or a
## `bg` that loads another set brings up that set's MoodCycler at its own
## default, so a night montage cut to the next house played its daylight
## rig and day grade until a line re-cued `[mood:]`. The save resume
## re-asserts the last mood (and the review renders go through it), so play
## and the renders disagreed. Re-applied on every 3D load in the scene;
## cleared when a scene starts.
var _live_mood: String = ""
var _xf_still: TextureRect = null
var _xf_time_rx: RegEx = null
var _xf_flash_rx: RegEx = null
var _xf_walk_rx: RegEx = null


# ── THE ROOM IS IN BEFORE IT IS SEEN (2026-12-18) ────────────────
# The Deck: "Backgrounds from prior scenes are showing after an image of
# the new scene closes and before the new background loads in, often.
# Feels sloppy." A scene's first node is its bg (483 of 531 scenes), and
# it waited behind the curtain gate with the lines: the chapter plate (or
# the veil) lifted onto the PREVIOUS scene's room, the settle beat held
# it, and only then did the new set begin to load. A title card or a cg
# followed by a change of place (the prelude's house-by-house cards, 20
# in all) closed onto the old room the same way. Now the room a card
# opens onto is laid under the card, the reveal waits for the set to
# load, and the bg node, when the story reaches it, is already done.
var _pre_bg_idx: int = -1


## The index of the change of place the story reaches next before
## anything is shown — a bg node, or a line whose text opens with
## [view:] — or -1 when a line, a choice, a card or a gated node comes
## first.
func _next_bg_index(from: int) -> int:
	var nodes: Array = _scene_data.get("nodes", [])
	for i in range(from, mini(from + 12, nodes.size())):
		var nv: Variant = nodes[i]
		if not (nv is Dictionary):
			return -1
		var n: Dictionary = nv
		if n.has("when_flag") or n.has("when_not_flag"):
			return -1
		var t: String = _s(n, "t")
		if t == "bg" or _inline_view(n) != "":
			return i
		if t in ["bgm", "music", "sfx", "flag", "retired", "gallery"]:
			continue
		return -1
	return -1


func _preapply_bg(idx: int) -> void:
	var nodes: Array = _scene_data.get("nodes", [])
	var n: Dictionary = nodes[idx]
	if _s(n, "t") == "bg":
		_do_bg(n)
	else:
		var parts: PackedStringArray = _inline_view(n).split(" ", false)
		_do_bg({"t": "bg", "src": "3d:" + parts[0]})
	_pre_bg_idx = idx
	print("[GameEngine] BG  laid under the card (node %d)" % idx)
	# … in the light it opens in: the first line's [mood:] goes in with the
	# room (the line applies it again, unchanged), or the card lifted onto
	# the room in the last scene's light and the line relit it a beat later
	var mood: String = _opening_mood_from(idx)
	if mood != "":
		_mood_when_ready(mood)


## The [mood:] the first line at or after `idx` opens with ("" if none).
func _opening_mood_from(idx: int) -> String:
	var nodes: Array = _scene_data.get("nodes", [])
	for i in range(idx, mini(idx + 6, nodes.size())):
		var nv: Variant = nodes[i]
		if not (nv is Dictionary):
			return ""
		var n: Dictionary = nv
		var t: String = _s(n, "t")
		if t in ["interlude", "choice", "cg", "jump", "end"]:
			return ""
		if t != "narrate" and t != "say" and t != "think":
			continue
		var text: String = _s(n, "text")
		while text.begins_with("["):
			var m := _direct_rx.search(text)
			if m == null:
				break
			if m.get_string(1) == "mood":
				return m.get_string(2).strip_edges()
			text = text.substr(m.get_end(0))
		return ""
	return ""


func _mood_when_ready(mood: String) -> void:
	await _xf_wait_ready()
	if _director != null:
		_director.call("apply_mood", mood)


## A card (interlude, cg) about to close: if the story changes place
## before its next line, the new room goes in under the card first.
## `card` stays up through it (the 3D path puts the cg layer down).
func _lay_next_room_under_card(card: CanvasItem) -> void:
	var nxt: int = _next_bg_index(_node_idx)
	if nxt < 0:
		return
	var nodes: Array = _scene_data.get("nodes", [])
	if not _stage_acts.is_empty():
		_stage_tick(nxt, true)
		if _stage_on() or _opening != null:
			if card != null and is_instance_valid(card):
				card.visible = true
			await _xf_wait_ready()
	var nd: Dictionary = nodes[nxt]
	var src: String = resolve_bg(_s(nd, "src"), _scene_id) if _s(nd, "t") == "bg" \
		else "3d:" + _inline_view(nd).split(" ", false)[0]
	if src == _xf_src:
		return                    # the same view: nothing to hide
	_preapply_bg(nxt)
	if card != null and is_instance_valid(card):
		card.visible = true
	await _xf_wait_ready()


func _reveal_when_ready(dur: float) -> void:
	await _xf_wait_ready()
	_fade_veil_out(dur)


func _drop_veil_when_ready() -> void:
	await _xf_wait_ready()
	if _veil != null and is_instance_valid(_veil):
		_veil.color.a = 0.0


func _bg_with_transition(n: Dictionary) -> void:
	if _pre_bg_idx >= 0 and _pre_bg_idx == _node_idx - 1:
		_pre_bg_idx = -1          # laid under the card that opened onto it
		_run_next()
		return
	await _bg_cut(n)
	_run_next()


# The change of place itself, with its transition; the caller decides
# what plays next (a bg node: the next node; an inline view: its line).
func _bg_cut(n: Dictionary, inline: bool = false) -> void:
	var src: String = resolve_bg(_s(n, "src"), _scene_id)
	# another place, OR another view of the same set (the porch → the
	# cabin's interior is one model and still a jump of the camera)
	var moving: bool = _xf_src != "" and src != _xf_src
	var style: String = String(n.get("transition", ""))
	if style == "" and moving:
		style = _transition_for(_node_idx - 1, inline)
	if not moving or style == "cut" or style == "":
		_do_bg(n)
		return
	_transition_lock = true
	# THE EDIT (draft 2): a change of PLACE is a scene change as a radio play
	# makes one — the music comes up through it (the next line ducks it
	# again), and in auto-play the new room is heard before anyone speaks.
	# Another view of the same place (a lamp going off, the next room) is
	# continuous action and gets neither.
	var new_place: bool = _bg_place != "" and _place_of(src) != _bg_place
	if new_place:
		AudioMgr.unduck()
	await _transition_play(n, style)
	if new_place and _auto_mode and Settings.auto_advance_ms <= 0:
		await get_tree().create_timer(SCENE_IN_S * Settings.auto_pace_scale()).timeout
	_transition_lock = false


func _transition_play(n: Dictionary, style: String) -> void:
	print("[GameEngine] TRANSITION %s → %s" % [style, _s(n, "src")])
	if style == "dissolve":
		# hold the last frame as a still, change the place under it, melt
		await _frame_drawn()
		var img: Image = null if _no_renderer() else get_viewport().get_texture().get_image()
		_xf_still = TextureRect.new()
		if img != null and not img.is_empty():
			_xf_still.texture = ImageTexture.create_from_image(img)
		_xf_still.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_xf_still.stretch_mode = TextureRect.STRETCH_SCALE
		_xf_still.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_xf_still.z_index = UI_Z + 39
		add_child(_xf_still)
		_do_bg(n)
		await _xf_wait_ready()
		var reg: String = _xf_register()
		var tw := create_tween()
		if XF_REGISTER_STYLE.has(reg):
			var st: Dictionary = XF_REGISTER_STYLE[reg]
			var mat := ShaderMaterial.new()
			mat.shader = XF_SHADER
			mat.set_shader_parameter("edge_color", st["edge"])
			mat.set_shader_parameter("scale", float(st["scale"]))
			mat.set_shader_parameter("flow", st["flow"])
			mat.set_shader_parameter("halftone", float(st["halftone"]))
			mat.set_shader_parameter("progress", 0.0)
			_xf_still.material = mat
			print("[GameEngine] TRANSITION · the %s register's dissolve" % reg)
			tw.tween_method(func(v: float) -> void:
				mat.set_shader_parameter("progress", v), 0.0, 1.0, float(st["secs"]))\
				.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		else:
			tw.tween_property(_xf_still, "modulate:a", 0.0, XF_DISSOLVE)\
				.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		await tw.finished
		_xf_still.queue_free()
		_xf_still = null
		return
	# fade (through near-black) or flash (a pale dip)
	if _xf_cover == null or not is_instance_valid(_xf_cover):
		_xf_cover = ColorRect.new()
		_xf_cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_xf_cover.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_xf_cover.z_index = UI_Z + 39
		add_child(_xf_cover)
	var flash: bool = style == "flash"
	# a FADE dips through the register's own colour (pass 305): the zines'
	# riso paper, the others a dark of their own ink; plain black elsewhere
	var fade_c: Color = Color(0.01, 0.008, 0.005)
	var freg: String = _xf_register()
	if XF_REGISTER_STYLE.has(freg):
		var fst: Dictionary = XF_REGISTER_STYLE[freg]
		if fst.has("fade") and not flash:
			fade_c = fst["fade"]
			print("[GameEngine] TRANSITION · fade through the %s register's colour" % freg)
	_xf_cover.color = Color(0.95, 0.93, 0.88, 0.0) if flash else Color(fade_c.r, fade_c.g, fade_c.b, 0.0)
	var t_out: float = XF_FLASH_OUT if flash else XF_FADE_OUT
	var t_in: float = XF_FLASH_IN if flash else XF_FADE_IN
	var tw_out := create_tween()
	tw_out.tween_property(_xf_cover, "color:a", 0.88 if flash else 1.0, t_out)\
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	await tw_out.finished
	_do_bg(n)
	await _xf_wait_ready()
	var tw_in := create_tween()
	tw_in.tween_property(_xf_cover, "color:a", 0.0, t_in)\
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	await tw_in.finished


func _xf_register() -> String:
	var trip: Node = get_node_or_null("/root/TripSync")
	if trip == null:
		return ""
	return String(trip.get("register_name"))


# Under the cover, give a 3D set the frames it takes to load and draw (a
# heavy GLB hitches) before showing it.
func _xf_wait_ready() -> void:
	for i in XF_READY_MAX:
		await get_tree().process_frame
		var loaded: bool = _stage_on() or (_opening != null and _stage_act >= 0) or _bg_3d_node == null or not is_instance_valid(_bg_3d_node) \
			or not _bg_3d_node.has_method("has_locale_loaded") \
			or bool(_bg_3d_node.call("has_locale_loaded"))
		if loaded and i >= 2:
			break
	await _frame_drawn()


func _no_renderer() -> bool:
	return DisplayServer.get_name() == "headless"


## A drawn frame — or, with no renderer (--headless: tools/VnAutoTrace, the
## sweeps), the next frame: frame_post_draw never comes there, and a
## transition waited on it for ever (2026-12-17).
func _frame_drawn() -> void:
	if _no_renderer():
		await get_tree().process_frame
	else:
		await RenderingServer.frame_post_draw


# The director reads the text: the line before the place change and the
# two after it.
func _transition_for(bg_index: int, inline: bool = false) -> String:
	if _xf_time_rx == null:
		_xf_time_rx = RegEx.new()
		_xf_time_rx.compile("(?i)\\b(later|the next (morning|day|night|evening|week)|next morning|that (night|evening|afternoon|morning)|hours? (later|passed)|days? later|weeks? later|the following|by (morning|evening|nightfall|dawn|dusk)|at (one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|noon|midnight|dawn|dusk|\\d)|\\d{1,2}:\\d\\d|(monday|tuesday|wednesday|thursday|friday|saturday|sunday))\\b")
		_xf_flash_rx = RegEx.new()
		_xf_flash_rx.compile("(?i)\\b(dream|dreamed|dreamt|in (the|her|his|a) memory|the memory of|vision|as a (child|kid|girl|boy)|flash(ed)? back)\\b")
		_xf_walk_rx = RegEx.new()
		_xf_walk_rx.compile("(?i)\\b(went (in|into|out|through|up|down|back)|walked (in|into|out|through|over|back)|came (in|into|out|through)|stepped (in|into|out|through)|followed|led (her|him|them)|inside|out back|through the door|crossed (to|into))\\b")
	var nodes: Array = _scene_data.get("nodes", [])
	var around: String = ""
	# an inline view sits BEFORE its own line: "after" starts at that line
	var f: int = bg_index - 1 if inline else bg_index
	for j: int in [bg_index - 1, f + 1, f + 2, f + 3]:
		if j >= 0 and j < nodes.size() and nodes[j] is Dictionary:
			around += " " + String((nodes[j] as Dictionary).get("text", ""))
	var after: String = ""
	for j: int in [f + 1, f + 2]:
		if j >= 0 and j < nodes.size() and nodes[j] is Dictionary:
			after += " " + String((nodes[j] as Dictionary).get("text", ""))
	if _xf_flash_rx.search(after) != null:
		return "flash"
	if _xf_time_rx.search(around) != null or after.strip_edges().begins_with("—") \
			or after.strip_edges().begins_with("\"—"):
		return "fade"
	if _xf_walk_rx.search(around) != null:
		return "dissolve"
	return "fade"


func _do_bg(n: Dictionary) -> void:
	_phone_close()
	var src: String = resolve_bg(_s(n, "src"), _scene_id)
	_xf_src = src
	_frame_reset(src)
	var place: String = _place_of(src)
	if _bg_place != "" and place != _bg_place and _chars != null:
		# (2026-11-08) they fade with the room, not a frame before it
		_chars.call("hide_all", true)
		_cast_seen.clear()
	_bg_place = place
	if src == "":
		_bg.texture = null
		_clear_bg_3d()
		print("[GameEngine] BG  (cleared)")
		return
	# 3D-scene background — src looks like "3d:<preset_id>" e.g.
	# "3d:diner_interior" or "3d:riverfront_exterior". The preset
	# IDs are defined in scripts/vn/Background3D.gd CAMERA_PRESETS.
	# A SubViewport renders the location with an establishing-shot
	# camera; the resulting ViewportTexture replaces the static PNG.
	if src.begins_with("3d:"):
		var preset_id: String = src.substr(3)
		if _apply_bg_3d(preset_id):
			print("[GameEngine] BG  3d:%s  via SubViewport" % preset_id)
			return
		# (2026-10-20, the Deck: vol 3's Pasadena played on a blank screen)
		# the set's model isn't built here. A scene that named a picture
		# (a bg_places stem) shows that picture when it exists; otherwise
		# the screen is honest about it — the old line said "Keeping PNG
		# bg" when there was none.
		var raw: String = _s(n, "src")
		if raw == src or raw == "" or not ResourceLoader.exists("res://" + raw):
			_bg.texture = null
			print("[GameEngine] BG  3d:%s  NOT BUILT — no picture to stand in" % preset_id)
			return
		print("[GameEngine] BG  3d:%s  not built — showing %s" % [preset_id, raw])
		src = raw
	# Static / PNG paths beyond this point — clear any prior 3D
	# viewport so we don't keep rendering a heavy world off-screen.
	_clear_bg_3d()
	# Composition supersedes bg PNG. When a scene_<id>.json composition
	# is loaded, it already contains the bg image as a window (alongside
	# ASCII flicker, dust motes, color grade) and the redundant bg PNG
	# plus BgFrame matte completely cover those layers — collapsing the
	# composed look back to a plain PNG. Skip the bg paint so the
	# composition stays visible. Scenes without a composition still
	# render via _bg as before.
	if _composition_active:
		_bg.texture = null
		if _bg_frame != null:
			_bg_frame.queue_redraw()
		print("[GameEngine] BG  %s  → suppressed (composition active)" % src)
		return
	src = hour_fallback(src)
	var path := "res://" + src
	var via: String = "missing"
	if ResourceLoader.exists(path):
		_bg.texture = ResourceLoader.load(path) as Texture2D
		via = "ResourceLoader"
	else:
		# Pre-check disk presence before Image.load_from_file so a
		# missing PNG (e.g. vol6_kwik_stop.jpg on a fresh checkout
		# without the bg asset) doesn't error-spam the debugger.
		var disk_path := ProjectSettings.globalize_path(path)
		if FileAccess.file_exists(path) or FileAccess.file_exists(disk_path):
			var img := Image.load_from_file(disk_path)
			_bg.texture = ImageTexture.create_from_image(img) if img else null
			via = "Image.load_from_file" if img else "FAILED — image load returned null"
		else:
			_bg.texture = null
			via = "skipped — file not on disk"
	if _bg.texture != null:
		var sz := _bg.texture.get_size()
		print("[GameEngine] BG  %s  via %s  [%dx%d]" %
			[src, via, int(sz.x), int(sz.y)])
	else:
		print("[GameEngine] BG  %s  via %s  ← scene references this but it doesn't exist" %
			[src, via])
	# Randomize the pan phase per bg so different scenes don't all
	# reveal the same edge first — feels less mechanical.
	_bg_pan_phase = randf() * BG_PAN_PERIOD
	if _bg_frame != null:
		_bg_frame.queue_redraw()
	# Debug overlay — small label in the top-right corner of the
	# bg showing the asset path. Toggle via DEBUG_BG_OVERLAY below.
	if DEBUG_BG_OVERLAY:
		_set_bg_debug_label(src)


# ── 3D-scene background pipeline ─────────────────────────────────
func _apply_bg_3d(preset_id: String) -> bool:
	if _bg_3d_node == null or not is_instance_valid(_bg_3d_node):
		_bg_3d_node = BACKGROUND_3D_SCENE.instantiate()
		# Insert ABOVE the bg TextureRect but BELOW the dust-motes /
		# composition overlay layers. add_sibling drops it next to
		# _bg in the tree; layer-z ordering is by child order so it
		# paints after _bg, hiding the PNG behind it.
		_bg.add_sibling(_bg_3d_node)
		_bg_3d_node.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_bg_3d_node.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var trip3d: Node = get_node_or_null("/root/TripSync")
		if trip3d != null and trip3d.has_method("attach"):
			# the 3D bg breathes too — over its painted pass, in the aura's
			# inked form (Background3D.TRIP_PAINT_UNDER, 2026-10-02)
			var tm: ShaderMaterial = trip3d.call("attach", _bg_3d_node)
			if tm != null and "TRIP_PAINT_UNDER" in _bg_3d_node:
				var pu: float = float(_bg_3d_node.get("TRIP_PAINT_UNDER"))
				tm.set_shader_parameter("paint_under", pu)
				# (2026-11-09) ART CLARITY: this surface is the 3D view the
				# art mask is drawn for — the trip steps back over pictures
				tm.set_shader_parameter("art_aware", true)
				# … and the TRAIL rig knows the surface is a painting (its
				# halo and edge feed scale down — the ch 0 mud, 2026-10-02)
				trip3d.set("paint_under_3d", pu)
		# ... and it TRAILS too. The 3D path sets `_bg.texture = null`,
		# so a feedback rig bound to the TextureRect alone would go
		# dark on every locale scene — which is most of the VN and all
		# of the light worth trailing. Register the viewport as a
		# second source; the rig takes whichever is live.
		if trip3d != null and _trip_fb != null \
				and trip3d.has_method("add_feedback_source"):
			trip3d.call("add_feedback_source", _trip_fb, _bg_3d_node)
	if _bg_3d_node.has_method("set_paper_for_volume"):
		_bg_3d_node.call("set_paper_for_volume", int(_scene_data.get("vol", _vol)))
	# Per-locale ambient bed: duck the Music Player way down and raise
	# this locale's inverted ambient soundtrack. Independent of whether
	# the GLB is present (below) — the scene IS this locale either way,
	# and a locale with no bed configured is a silent no-op.
	AudioMgr.enter_locale_ambient(preset_id)
	AudioMgr.set_weather_place(preset_id)     # the same rain, from this view
	# Locale bust tint — like the ambient bed, the scene IS this locale
	# whether or not the GLB is built, so tint before the GLB check.
	if _chars != null:
		_chars.call("set_locale_tint", preset_id)
	if _stage_on() or (_opening != null and _stage_act >= 0):      # the staged view stands in for this room
		_bg.texture = null
		_bg_3d_node.visible = false
		return true
	# Pre-check the locale GLB existence BEFORE clearing the PNG bg.
	# Locale .glb files are build artifacts (not committed) so a
	# fresh checkout that hasn't run the Blender builders yet would
	# end up with a black bg if we cleared and then load failed.
	# Keep the PNG visible until we know the 3D bg can render.
	var presets: Dictionary = _bg_3d_node.CAMERA_PRESETS
	var spec: Dictionary = presets.get(preset_id, {})
	var req_glb: String = spec.get("requires_glb", "")
	# an export ships the .glb's import only (Background3D.load_location)
	if req_glb != "" and not (ResourceLoader.exists(req_glb) or FileAccess.file_exists(req_glb)):
		push_warning("[GameEngine] 3D bg '%s' needs %s — build it with `cd godot/tools/blender && ./run_cathedral.sh build_<name>.py`." % [preset_id, req_glb])
		_bg_3d_node.visible = false
		return false
	# Clear the PNG bg so we're definitely showing the 3D viewport
	_bg.texture = null
	_bg_3d_node.visible = true
	# Force _bg_3d_node to render ON TOP of everything in the
	# parent's children list (later siblings = later draw order
	# for Controls). The substrate, composition, _bg TextureRect
	# are all siblings; without this, anything created after our
	# initial add_sibling() can end up painting over the 3D bg.
	var parent := _bg_3d_node.get_parent()
	if parent != null:
		parent.move_child(_bg_3d_node, parent.get_child_count() - 1)
	# Hide the auto-loaded substrate + composition. The composition's
	# "image" windows (e.g. vol5_dambrosios_exterior.png at z=3 in
	# scene_vol5_ch0_booth6) would otherwise paint a full-screen 2D
	# PNG ON TOP of the 3D viewport — exactly the bug we saw where
	# the 3D bg was visibly swaying behind a static 2D image.
	if _bg_composition != null:
		_bg_composition.visible = false
	if _substrate != null:
		_substrate.visible = false
	# CG layer (cutscene full-screen graphic) — usually hidden, but
	# ensure it's down so nothing left over from a previous scene
	# bleeds through.
	if _cg != null:
		_cg.visible = false
	print("[GameEngine]   ↳ hid composition+substrate+cg, moved 3d viewport to front sibling")
	if _director != null:
		_director.call("set_bg3d", _bg_3d_node)
		_director.call("on_locale_changed")
	if _chars != null:
		_chars.set("bg_is_3d", true)   # portraits flank, center stays clear
		_chars.set("lone_side", _portrait_side_for(preset_id))
	if _bg_3d_node.has_method("queue_load"):
		_bg_3d_node.call("queue_load", preset_id)
	else:
		_bg_3d_node.call_deferred("load_location", preset_id)
	# the scene's mood carries into the set it cuts to — AFTER the load is
	# queued, so the director holds it for the new set (has_locale_loaded is
	# false while a load is pending) instead of handing it to the old one
	if _director != null and _live_mood != "":
		_director.call("apply_mood", _live_mood)
	return true

# The flank a lone figure takes in this view (the text sits opposite it):
# resources/vn/portrait_sides.json, "presets": {"<preset id>": "left"}; a
# view not named there takes the file's "default" (right).
const PORTRAIT_SIDES := "res://resources/vn/portrait_sides.json"
var _portrait_sides: Dictionary = {}
var _portrait_sides_read: bool = false


func _portrait_side_for(preset_id: String) -> String:
	if not _portrait_sides_read:
		_portrait_sides_read = true
		if FileAccess.file_exists(PORTRAIT_SIDES):
			var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(PORTRAIT_SIDES))
			if parsed is Dictionary:
				_portrait_sides = parsed
	var presets: Dictionary = _portrait_sides.get("presets", {})
	var side: String = String(presets.get(preset_id, _portrait_sides.get("default", "right")))
	return "left" if side == "left" else "right"


func _stage_has_bg() -> bool:
	if _bg_3d_node != null and is_instance_valid(_bg_3d_node) and _bg_3d_node.visible:
		return true
	return _bg != null and _bg.texture != null


func _clear_bg_3d() -> void:
	# Leaving the locale: crossfade the ambient bed back out and let
	# the Music Player return to full volume.
	AudioMgr.exit_locale_ambient()
	AudioMgr.set_weather_place("")
	if _director != null:
		_director.call("on_locale_changed")
	if _chars != null:
		_chars.set("bg_is_3d", false)
		_chars.call("set_locale_tint", "")
	if _bg_3d_node != null and is_instance_valid(_bg_3d_node):
		_bg_3d_node.visible = false
	# Restore the 2D substrate + composition layers for any next
	# non-3D bg directive (or for the auto-loaded substrate on the
	# next scene that doesn't use a 3D bg).
	if _bg_composition != null:
		_bg_composition.visible = true
	if _substrate != null:
		_substrate.visible = true


func _do_substrate(n: Dictionary) -> void:
	var src: String = _s(n, "src")
	_substrate.call("load_substrate", src)


func _do_composition(n: Dictionary) -> void:
	# Explicit override during a scene — load a background composition
	# into _bg_composition. src is the short path relative to
	# resources/substrates/compositions/ (without the .json suffix).
	var src: String = _s(n, "src")
	if src == "":
		_clear_bg_composition()
		_composition_active = false
	else:
		_bg_composition.call("load_composition", src)
		_composition_active = true
		# Stale bg PNG would now sit on top of the new composition and
		# cover it; clear so the composition is what shows.
		_bg.texture = null
		if _bg_frame != null:
			_bg_frame.queue_redraw()


func _do_bgm(n: Dictionary) -> void:
	# By default, scene-data `bgm` directives ENQUEUE the track —
	# the queue picks it up when the current track finishes (or
	# immediately if nothing is playing). That keeps transitions
	# soft: a player walking from one scene into another doesn't
	# hear an instant cut. Set `"hard": true` on the directive for
	# moments that NEED a hard swap (win/loss stings, dramatic
	# reveals).
	var src: String = _s(n, "src")
	if src == "":
		return
	if bool(n.get("hard", false)):
		# Scene-driven, non-looping: the VN queue/chapter rotation
		# takes over when the track ends. Respects jukebox mode.
		AudioMgr.request_scene_bgm(src, false)
	else:
		AudioMgr.enqueue_music(src)


func _do_sfx(n: Dictionary) -> void:
	AudioMgr.play_sfx(_s(n, "src"))


func _do_flag(n: Dictionary) -> void:
	_flags[n.get("key", "")] = n.get("val", true)
	if not test_run and n.get("val", true):               # a choice can carry a word ("A"), not only yes
		SceneDataDB.note_read(String(n.get("key", "")))


func _do_jump(n: Dictionary) -> void:
	# {"t":"jump","goto":N} hops WITHIN the scene (the verb coin's
	# branches return to their coin this way); {"scene": id} changes
	# scene; neither ends it.
	if n.has("goto"):
		_node_idx = int(n.get("goto", _node_idx))
		_run_next()
		return
	var target: String = _s(n, "scene")
	if test_run:
		AudioMgr.stop_voice()
		game_ended.emit()
		return
	if target != "":
		# (2026-10-17) A jump to another scene is a scene change like an
		# `end`: the same fade, and the chapter card when it crosses a
		# chapter or a volume. Vols 1-4 change chapter by jump (59 times)
		# and showed no card at all; vols 5-7 change by `end`.
		_record_vn_reading(_scene_id)
		_dlg.visible = false
		AudioMgr.stop_voice()
		_change_scene(target)
	else:
		_end_scene()


# (2026-10-19, the user, over "Chapter II — The High Priestess / Exit
# Through the Gift Shop": "these screens are unnecessary with the title
# plates.") When the chapter's title plate opened the scene, the interlude
# screens before its first line repeat it; they are skipped. Interludes
# later in a scene — and at the head of a scene the plate did not open —
# still play.
var _plate_opened: bool = false


func _do_interlude(n: Dictionary) -> void:
	# "keep": this card says something the title page did not
	if _plate_opened and not bool(n.get("keep", false)):
		_run_next()
		return
	if _staged_now():
		_name_the_place(n)
		return
	_dlg.visible = false
	AudioMgr.unduck()
	_interlude.visible = true
	_interlude.call("present",
		n.get("text", ""),
		n.get("sub", ""),
		int(n.get("duration", 0)),
		func() -> void:
			await _lay_next_room_under_card(_interlude)
			_interlude.visible = false
			_dlg.visible = true
			_run_next()
	)


func _do_cg(n: Dictionary) -> void:
	var src: String = _s(n, "src")
	SaveSystem.mark_cg_seen(src)
	_dlg.visible = false
	AudioMgr.unduck()
	_cg.visible = true
	_cg.call("present",
		src,
		n.get("caption", ""),
		func() -> void:
			await _lay_next_room_under_card(_cg)
			_cg.visible = false
			_dlg.visible = true
			_run_next()
	)


func _do_videoscene(_n: Dictionary) -> void:
	_run_next()


# ── Advance / input ───────────────────────────────────────────────────────────

func _wait() -> void:
	_waiting = true
	# the pause after a line is _tick_reading_comfort's alone (see AUTO_CARD_S)
	_auto_timer = 0.0
	_auto_line_t = 0.0
	_auto_voiced = false


func _process(delta: float) -> void:
	if _paused:
		return
	_tick_reading_comfort(delta)
	# Voiced/auto-advance timer honors the same modal fences as
	# _tick_reading_comfort — it must not fire through a transition,
	# photo mode, the backlog, a choice, an interlude, or a slowstick
	# overlay. The timer HOLDS while fenced (no decrement) so the
	# advance resumes cleanly when the modal clears.
	if _auto_timer > 0.0 and _can_timed_advance():
		_auto_timer -= delta
		if _auto_timer <= 0.0:
			_auto_timer = 0.0
			if not AudioMgr.is_voice_playing():
				_advance()
	_apply_bg_motion(delta)
	_update_look_chip()
	if CharLayer.live_faces:
		_tick_mouths()


## The speaker's mouth follows the recording (LipSync.gd); everyone else's
## is shut. A portrait with no mouth shapes ignores it.
func _tick_mouths() -> void:
	var on: bool = _line_has_voice and AudioMgr.is_voice_playing() and not _mouth_track.is_empty()
	var at: float = AudioMgr.voice_at() if on else 0.0
	var who: String = String(_chars.call("char_key", String(_mouth_track.get("who", "")))) if on else ""
	var cast: Array = _chars.call("get_active_portrait3d_list")
	var heard := false                       # is the one who says it on stage?
	for rec: Dictionary in cast:
		heard = heard or (who != "" and String(rec.get("key", rec.get("name", ""))) == who)
	for rec: Dictionary in cast:
		var p: Node = rec.get("portrait3d", rec.get("node"))
		if p == null or not p.has_method("set_mouth"):
			continue
		var mine: bool = on and String(rec.get("key", rec.get("name", ""))) == who
		var thought: bool = bool(_mouth_track.get("thought", false))
		p.call("set_mouth", LipSync.sample(_mouth_track, at) if mine and not thought else {})
		var side: float = 0.0
		if cast.size() > 1:                  # where the other one stands
			side = float({"left": 1.0, "right": -1.0}.get(String(rec.get("pos", "")), 0.0))
		var role: int = FacePlay.IDLE
		if mine:
			role = FacePlay.THINK if thought else FacePlay.SPEAK
		elif on and heard and not thought:
			role = FacePlay.LISTEN
		p.call("set_talk", role, _mouth_track if on else {}, at, side)


func _can_timed_advance() -> bool:
	if _transition_lock or _photo_on or _still_on or _backlog_overlay != null:
		return false
	if _choices != null and _choices.visible:
		return false
	if _interlude != null and _interlude.visible:
		return false
	return get_tree().get_first_node_in_group("vn_input_blocker") == null


## AUTO-PLAY at a choice: the first option not yet taken at this menu,
## else the last (the way out of a hub that loops back).
func _auto_pick_choice() -> void:
	if _choice_opts.is_empty():
		return
	var taken: Array = _auto_taken.get(_choice_key, [])
	var idx: int = _choice_opts.size() - 1
	for i in _choice_opts.size():
		var t: String = String((_choice_opts[i] as Dictionary).get("text", ""))
		if not taken.has(t):
			idx = i
			break
	taken.append(String((_choice_opts[idx] as Dictionary).get("text", "")))
	_auto_taken[_choice_key] = taken
	_choices.call("_on_chosen", idx)


func _toggle_auto_mode(quiet: bool = false) -> void:
	_auto_mode = not _auto_mode
	if Settings.auto_play or Settings.auto_advance_ms > 0:
		_auto_user_off = not _auto_mode
	_auto_read_t = 0.0
	if _auto_chip == null:
		_auto_chip = Label.new()
		_auto_chip.text = "AUTO ▸"
		_auto_chip.add_theme_font_size_override("font_size", 13)
		_auto_chip.add_theme_color_override("font_color", Color(0.82, 0.72, 0.52, 0.9))
		_auto_chip.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
		_auto_chip.add_theme_constant_override("outline_size", 4)
		_auto_chip.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
		_auto_chip.offset_left = -86
		_auto_chip.offset_top = -30
		_auto_chip.z_index = UI_Z + 5
		_auto_chip.add_to_group("ui")
		add_child(_auto_chip)
	_auto_chip.visible = _auto_mode
	if quiet:
		return
	var sb := get_node_or_null("/root/SFXBank")
	if sb: sb.play("blip", 0.3)


func _tick_reading_comfort(delta: float) -> void:
	# the pointer fades out of a held frame — but NOT while a modal
	# overlay (cabin TV / slowstock shelf / backlog) is open: those
	# are pointer-driven surfaces, and hiding the cursor there reads
	# as a bug, not reading comfort.
	_cursor_idle_t += delta
	if _cursor_idle_t > 3.5 and not _photo_on \
			and Input.get_mouse_mode() == Input.MOUSE_MODE_VISIBLE \
			and get_tree().get_first_node_in_group("vn_input_blocker") == null:
		Input.set_mouse_mode(Input.MOUSE_MODE_HIDDEN)
	var auto_set: bool = Settings.auto_play or Settings.auto_advance_ms > 0
	if auto_set and not _auto_mode and not _auto_user_off and not _transition_lock:
		_toggle_auto_mode(true)
		_auto_from_setting = true
	elif not auto_set and _auto_mode and _auto_from_setting:
		# switched off in the options: AUTO goes off with it
		_auto_from_setting = false
		_toggle_auto_mode(true)
	# hands-free page turn: a beat after the typewriter rests,
	# scaled to how much was just read
	if not _auto_mode or _transition_lock or _photo_on \
			or _backlog_overlay != null \
			or get_tree().get_first_node_in_group("vn_input_blocker") != null:
		_auto_read_t = 0.0
		_auto_wait_t = 0.0
		return
	if _interlude.visible:
		# a title card with no duration of its own waited for a key for ever
		_auto_read_t = 0.0
		if bool(_interlude.call("has_timer")):
			_auto_wait_t = 0.0      # the card's own length is the edit
			return
		_auto_wait_t += delta
		if _auto_wait_t >= AUTO_CARD_S:
			_auto_wait_t = 0.0
			_interlude.call("try_advance")
		return
	if _choices.visible:
		_auto_read_t = 0.0
		if not Settings.auto_play:
			_auto_wait_t = 0.0      # the choice is the reader's
			return
		_auto_wait_t += delta
		if _auto_wait_t >= AUTO_CHOICE_S:
			_auto_wait_t = 0.0
			_auto_pick_choice()
		return
	if _cg != null and _cg.visible:
		_auto_wait_t += delta
		if _auto_wait_t >= AUTO_CG_S:
			_auto_wait_t = 0.0
			_cg.call("_dismiss")
		return
	_auto_wait_t = 0.0
	# (2026-12-31) a text message reads in the phone and hides the box: AUTO-PLAY
	# stood still on it for ever
	if _dlg == null or not _waiting or not (_dlg.visible or _line_by_text()):
		_auto_read_t = 0.0
		return
	_auto_line_t += delta           # since the line began to appear
	if _voice_pending:
		_auto_read_t = 0.0          # a `pre` sound is playing: the voice has not begun
		return
	if bool(_dlg.call("is_typing")):
		if _line_has_voice and not AudioMgr.voice_speaking():
			# the voice has said the whole line and the letters are still
			# arriving ("No. Fucking. Way." types its three stops slower than
			# it is spoken): the text does not keep the edit waiting
			_dlg.call("finish_typing")
			_line_has_voice = false
			_auto_voiced = true
			_auto_voice_cap = 0.0
		else:
			_auto_read_t = 0.0
			return
	# a voiced line plays out before the page turns — unless the next page
	# is the same passage's unvoiced continuation (the recording spans it)
	if AudioMgr.voice_speaking():
		if not _auto_voiced:
			_auto_voiced = true
			# the longest this line's voice can hold the page: what it has
			# left to say, and a second. A player that never reports its end
			# (no audio device, a stalled stream) does not stop the story.
			_auto_voice_cap = _auto_line_t + AudioMgr.voice_time_left() + 1.0
		var cur: int = _node_idx - 1
		if Settings.auto_advance_ms <= 0 and cur >= _vspan_first and cur <= _vspan_last \
				and cur - _vspan_first < _vspan_cum.size():
			_auto_read_t = 0.0
			if cur == _vspan_last:
				# the reading's last page: the voice plays out
				if _auto_line_t < _auto_voice_cap:
					return
			else:
				# a page of a longer reading turns when the voice reaches its end
				var at: float = AudioMgr.voice_length() * _vspan_cum[cur - _vspan_first] - PAGE_LEAD_S
				if AudioMgr.voice_position() >= at or _auto_line_t >= _auto_voice_cap:
					_advance()
				return
		elif not _next_is_voiceless_text() and _auto_line_t < _auto_voice_cap:
			_auto_read_t = 0.0
			return
	_auto_read_t += delta
	if _auto_read_t >= _auto_hold():
		_auto_read_t = 0.0
		_advance()


func _line_by_text() -> bool:
	var nodes: Array = _scene_data.get("nodes", [])
	var i: int = _node_idx - 1
	return i >= 0 and i < nodes.size() and nodes[i] is Dictionary and _s(nodes[i], "via") == "text"


## The pause between a line coming to rest and the page turning (AUTO).
func _auto_hold() -> float:
	var ms: int = Settings.auto_advance_ms
	if ms > 0:
		return float(ms) / 1000.0
	if _auto_voiced and (not AudioMgr.voice_speaking() or _auto_line_t >= _auto_voice_cap):
		return _voice_tail()
	var chars: int = 0
	var bl: Array = _dlg.get("backlog")
	if not bl.is_empty():
		chars = String((bl[bl.size() - 1] as Dictionary).get("text", "")).length()
	# the whole line at a reading pace, less the time it has been on screen
	var typed_s: float = _auto_line_t - _auto_read_t
	# AUTO PACE scales a silent reader's time as it scales the pause after a
	# voice (measured as edited: 22 – 25 characters a second, line after line)
	var pace: float = Settings.auto_pace_scale()
	var hold: float = clampf((0.6 + float(chars) / AUTO_READ_CPS) * pace - typed_s, AUTO_MIN_S, AUTO_MAX_S * pace)
	# a late sound on a silent line is heard out the same way (rule 7e)
	if _sfx_tail_line_at > 0.0 and not _auto_voiced:
		hold = maxf(hold, _auto_read_t + (_sfx_tail_line_at - _auto_line_t))
	return hold


# Background idle motion. Bg now displays in fit-mode (whole image
# visible with thin aspect bars), so the previous Ken-Burns pan +
# 1.04 base zoom — which assumed cover-mode with crop margin to pan
# across — would just slide the image past the visible area
# exposing the solid color underneath. Keeping:
#  • Riverboat sway:  small wobble + micro-rotation for life.
#  • Zoom breath:     very subtle ±0.4% breathing so the frame
#                     doesn't feel locked. Stays well within where
#                     letterbox bars would notice.
# No translation pan — that pushed image past its own edges.
var _sway_t:       float = 0.0
var _bg_pan_t:     float = 0.0
var _bg_pan_phase: float = 0.0
const SWAY_PERIOD   := 5.4
const SWAY_X_AMP    := 4.0
const SWAY_Y_AMP    := 2.0
const SWAY_ROT      := 0.004
const BG_PAN_PERIOD := 25.0
const BG_ZOOM_BASE  := 1.0
const BG_ZOOM_AMP   := 0.004

func _apply_bg_motion(delta: float) -> void:
	_sway_t   += delta
	_bg_pan_t += delta
	var t: float = (_bg_pan_t + _bg_pan_phase) * TAU / BG_PAN_PERIOD
	var pan_scale := BG_ZOOM_BASE + sin(t * 0.4) * BG_ZOOM_AMP

	var sway_phase: float = _sway_t * TAU / SWAY_PERIOD
	var sway_pos := Vector2(sin(sway_phase) * SWAY_X_AMP, cos(sway_phase * 0.7) * SWAY_Y_AMP)
	var sway_rot := sin(sway_phase) * SWAY_ROT

	var s: float = pan_scale * _frame_scale
	var total_scale := Vector2(s, s)

	if _bg != null and _bg.texture != null:
		_bg.pivot_offset = _bg.size * 0.5
		_bg.position     = sway_pos + _frame_shift(_bg.size, s)
		_bg.scale        = total_scale
		_bg.rotation     = sway_rot
	_update_painting_halo(s)

	if _bg_composition != null and _bg_composition.get_child_count() > 0:
		_bg_composition.pivot_offset = _bg_composition.size * 0.5
		_bg_composition.position     = sway_pos + _frame_shift(_bg_composition.size, s)
		_bg_composition.scale        = total_scale
		_bg_composition.rotation     = sway_rot


## WIDE SCREENS (2026-11-08): a painting narrower than the screen is shown
## WHOLE at full height (contain, not cover — cover cut a quarter off the
## top and bottom on 21:9), and the halo carries it on past its edges.
## On a screen no wider than the picture nothing changes (cover, no halo).
func _update_painting_halo(s: float) -> void:
	if _bg == null or _bg_halo == null:
		return
	var tex: Texture2D = _bg.texture
	var live: bool = tex != null and _frame_2d_live() and _bg.visible
	var sz: Vector2 = _bg.size
	var wide: bool = false
	var ta: float = 16.0 / 9.0
	if live and sz.y > 1.0 and tex.get_height() > 0:
		ta = float(tex.get_width()) / float(tex.get_height())
		wide = sz.x / sz.y > ta * 1.02
	var want_mode: int = TextureRect.STRETCH_KEEP_ASPECT_CENTERED if wide else TextureRect.STRETCH_KEEP_ASPECT_COVERED
	if _bg.stretch_mode != want_mode:
		_bg.stretch_mode = want_mode
	_bg_halo.visible = wide
	if not wide:
		return
	# where the painting is drawn right now: contain-centred in _bg's rect,
	# then _bg's push / pan (scale about the rect's centre, then position)
	var w: float = sz.y * ta
	var x0: float = (sz.x - w) * 0.5
	var c: Vector2 = _bg.position + sz * 0.5
	var tl: Vector2 = c + (Vector2(x0, 0.0) - sz * 0.5) * s
	var dim: Vector2 = Vector2(w, sz.y) * s
	var hs: Vector2 = _bg_halo.size
	if hs.x < 1.0 or hs.y < 1.0:
		return
	_bg_halo_mat.set_shader_parameter("painting", tex)
	_bg_halo_mat.set_shader_parameter("img_rect", Vector4(tl.x / hs.x, tl.y / hs.y, dim.x / hs.x, dim.y / hs.y))
	_bg_halo_mat.set_shader_parameter("aspect", hs.x / hs.y)
	var trip: Node = get_node_or_null("/root/TripSync")
	if trip != null:
		_bg_halo_mat.set_shader_parameter("hue", float(trip.get("hue_base")))
		_bg_halo_mat.set_shader_parameter("flow", float(trip.get("t_flow")))
		_bg_halo_mat.set_shader_parameter("energy", float(trip.get("energy")))
		_bg_halo_mat.set_shader_parameter("trip", float(trip.get("amount")))


# ── THE PAINTING'S CAMERA (2026-11-06, pass 300) ─────────────────
# A 2D background used to hold one framing for a whole scene — up to 140
# lines on vol 5's in-flux painting — because a [shot:] cue means nothing
# to a picture (the director drops it: no 3D set) and the only motion was
# the ±0.4% breath. Now the painting has a camera of its own, the 2D
# grammar of VnDirector's moves:
#  • an authored [shot:] reframes it: establish / wide → the whole
#    painting; closeup → a push toward the speaker's side; insert → a
#    closer push to a part of the picture (seeded by the cue's name — a
#    picture has no marker, so the push is a reframe, not a claim about
#    what is painted there);
#  • a hold eases on by itself: after FRAME_HOLD_LINES on one framing, the
#    next turn in the text (a new speaker, or narration after talk) starts
#    a slow move — a lean toward the one now speaking, or a drift to
#    another part of the room for narration, back to the whole painting
#    every third move. All moves are eased and slow (no cut on a painting).
# Never past the picture's edge: the shift is a fraction of the margin the
# push itself opens (scale − 1), so the frame never shows the matte.
const FRAME_HOLD_LINES := 6
const FRAME_MOVE_SECS  := 3.4      # an automatic move: slow, under the reading
const FRAME_CUE_SECS   := 1.5      # an authored cue: the 3D move's top speed
const FRAME_EDGE       := 0.85     # of the open margin (the sway needs the rest)
var _frame_scale:   float   = 1.0
var _frame_off:     Vector2 = Vector2.ZERO   # the point of the painting brought toward centre, −1..1
var _frame_tween:   Tween   = null
var _frame_lines:   int     = 0
var _frame_moves:   int     = 0
var _frame_speaker: String  = ""
var _frame_kind:    String  = ""
var _frame_seed:    int     = 0
var _frame_glance:  bool    = false    # an insert's push eases back out after FRAME_GLANCE_LINES
const FRAME_GLANCE_LINES := 2
# THE PAINTING'S NAMED SPOTS (2026-11-08): resources/vn/painting_spots.json
# names the parts of a picture a line can point at — {"<bg src>": {"<id>":
# [u, v] or [u, v, zoom]}}, u/v the spot's place on the picture (0..1 from
# the top left). `[shot:insert pool]` on that painting pushes in on the
# pool instead of a seeded spot; an id the picture does not name keeps the
# seeded glance. Paintings have no markers: this is how a cue aims at one.
const PAINTING_SPOTS_PATH := "res://resources/vn/painting_spots.json"
const FRAME_SPOT_ZOOM := 1.5
const FRAME_SPOT_LIFT := 0.38    # where a spot lands, down the screen (the text box takes the bottom third)
var _frame_src:     String  = ""
var _painting_spots: Dictionary = {}
var _painting_spots_loaded: bool = false


func _frame_shift(sz: Vector2, s: float) -> Vector2:
	if s <= 1.0 or _frame_off == Vector2.ZERO:
		return Vector2.ZERO
	var margin: Vector2 = sz * (s - 1.0) * 0.5 * FRAME_EDGE
	return Vector2(-_frame_off.x * margin.x, -_frame_off.y * margin.y)


func _frame_2d_live() -> bool:
	if _bg_3d_node != null and is_instance_valid(_bg_3d_node) and _bg_3d_node.visible:
		return false
	return (_bg != null and _bg.texture != null) or _composition_active


## a new picture (or a 3D set) starts on the whole painting, at once —
## the place change's own transition covers the jump
func _frame_reset(src: String) -> void:
	if _frame_tween != null and _frame_tween.is_valid():
		_frame_tween.kill()
	_frame_tween = null
	_frame_scale = 1.0
	_frame_off = Vector2.ZERO
	_frame_lines = 0
	_frame_moves = 0
	_frame_speaker = ""
	_frame_kind = ""
	_frame_glance = false
	_frame_seed = absi(src.hash())
	_frame_src = src


func _frame_to(scale: float, off: Vector2, secs: float) -> void:
	if is_equal_approx(scale, _frame_scale) and off.is_equal_approx(_frame_off):
		return
	if _frame_tween != null and _frame_tween.is_valid():
		_frame_tween.kill()
	_frame_tween = create_tween().set_parallel(true) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_frame_tween.tween_property(self, "_frame_scale", scale, secs)
	_frame_tween.tween_property(self, "_frame_off", off, secs)
	_frame_lines = 0
	print("[GameEngine] FRAME2D  x%.2f  (%.2f, %.2f)  %.1fs" % [scale, off.x, off.y, secs])


func _frame_side(char_name: String) -> float:
	if char_name == "" or _chars == null:
		return 0.0
	match String(_chars.call("slot_of", char_name)):
		"left":  return -0.6
		"right": return 0.6
	return 0.0


## an authored [shot:] on a painting
func _frame_shot(spec: String, speaker: String) -> void:
	var parts := spec.trim_suffix("~").strip_edges().split(" ", false)
	if parts.is_empty():
		return
	var kind := String(parts[0]).to_lower()
	var id := String(parts[1]).to_lower() if parts.size() > 1 else ""
	_frame_glance = kind == "insert"
	match kind:
		"closeup":
			_frame_to(1.11, Vector2(_frame_side(speaker), -0.25), FRAME_CUE_SECS)
		"insert":
			var spot: Array = _painting_spot(id)
			if not spot.is_empty():
				var zoom: float = float(spot[2]) if spot.size() > 2 else FRAME_SPOT_ZOOM
				# after the push a point v of the picture sits at
				# 0.5 + (v - 0.5) * zoom - off * reach on screen: solve for the
				# offset that brings the spot to centre across and to SPOT_LIFT
				# down (above the text box), clamped to the open margin
				var reach: float = (zoom - 1.0) * 0.5 * FRAME_EDGE
				# (wide screens) the painting may fill only part of the width:
				# a spot's distance from centre is a share of the PICTURE's
				var frac: float = 1.0
				if _bg != null and _bg.texture != null and _bg.size.y > 1.0 \
						and _bg.stretch_mode == TextureRect.STRETCH_KEEP_ASPECT_CENTERED:
					var ta: float = float(_bg.texture.get_width()) / maxf(float(_bg.texture.get_height()), 1.0)
					frac = minf(ta / (_bg.size.x / _bg.size.y), 1.0)
				var sx: float = clampf((float(spot[0]) - 0.5) * zoom * frac / reach, -1.0, 1.0)
				var sy: float = clampf(((float(spot[1]) - 0.5) * zoom + (0.5 - FRAME_SPOT_LIFT)) / reach, -1.0, 1.0)
				_frame_to(zoom, Vector2(sx, sy), FRAME_CUE_SECS)
				_frame_speaker = speaker
				_frame_lines = 0
				return
			var h: int = absi((id + str(_frame_seed)).hash())
			var ox: float = float(h % 1000) / 1000.0 * 1.6 - 0.8
			var oy: float = float(int(h / 1000.0) % 1000) / 1000.0 * 1.2 - 0.6
			_frame_to(1.15, Vector2(ox, oy), FRAME_CUE_SECS)
		_:
			_frame_to(1.0, Vector2.ZERO, FRAME_CUE_SECS)
	_frame_speaker = speaker
	_frame_lines = 0


## the named spot `id` on the current painting, [u, v(, zoom)] — or []
func _painting_spot(id: String) -> Array:
	if not _painting_spots_loaded:
		_painting_spots_loaded = true
		if FileAccess.file_exists(PAINTING_SPOTS_PATH):
			var txt: String = FileAccess.get_file_as_string(PAINTING_SPOTS_PATH)
			var parsed: Variant = JSON.parse_string(txt)
			if parsed is Dictionary:
				_painting_spots = parsed
	var key: String = _frame_src.trim_prefix("res://")
	if id == "" or not _painting_spots.has(key):
		return []
	var spots: Dictionary = _painting_spots[key]
	if not spots.has(id):
		return []
	var spot: Variant = spots[id]
	if spot is Array and (spot as Array).size() >= 2:
		return spot as Array
	return []


## every spoken / narrated line on a painting: a long hold eases on at the
## next turn in the text
func _frame_line(kind: String, speaker: String, cued: bool) -> void:
	if cued or not _frame_2d_live():
		return
	_frame_lines += 1
	if _frame_glance:
		# an insert is a glance: back to the whole painting after a beat
		if _frame_lines >= FRAME_GLANCE_LINES:
			_frame_glance = false
			_frame_to(1.0, Vector2.ZERO, 2.0)
		if kind == "say":
			_frame_speaker = speaker
		_frame_kind = kind
		return
	var turn: bool = (kind == "say" and speaker != _frame_speaker) \
		or (kind != "say" and _frame_kind == "say")
	_frame_kind = kind
	if kind == "say":
		_frame_speaker = speaker
	# narration runs on with no turn to wait for (an essay, a prelude of 140
	# lines): past half again the hold, ease on at the next line anyway
	if not turn and _frame_lines > FRAME_HOLD_LINES + 3:
		turn = true
	if _frame_lines <= FRAME_HOLD_LINES or not turn:
		return
	_frame_moves += 1
	if _frame_moves % 3 == 0:
		_frame_to(1.0, Vector2.ZERO, FRAME_MOVE_SECS)
		return
	var lift: float = -0.25 if _frame_moves % 2 == 1 else 0.2
	if kind == "say":
		_frame_to(1.07, Vector2(_frame_side(speaker), lift), FRAME_MOVE_SECS)
		return
	var h: int = absi((str(_frame_seed) + ":" + str(_frame_moves)).hash())
	var ox: float = float(h % 1000) / 1000.0 * 1.2 - 0.6
	_frame_to(1.06, Vector2(ox, lift), FRAME_MOVE_SECS)


# True iff the VnPortraitDebugOverlay is currently on-screen.
# Used by _input to skip VN advance while the user is interacting
# with the debug panel. Walks the CharLayer's children since the
# overlay attaches itself there in CharLayer._ready.
func _vn_debug_overlay_visible() -> bool:
	if _chars == null or not is_instance_valid(_chars):
		return false
	var overlay: Node = _chars.get_node_or_null("VnPortraitDebugOverlay")
	if overlay == null or not is_instance_valid(overlay):
		return false
	return bool(overlay.visible)


func _input(event: InputEvent) -> void:
	if _paused:
		return
	# Cursor wake is not VN chrome — it stays above the modal fence
	# so the pointer still un-hides while a slowstick is open. Wakes
	# on BUTTONS too: clicking without moving (or Deck touchscreen
	# taps, which emit no motion events) must also bring it back.
	if (event is InputEventMouseMotion or event is InputEventMouseButton) \
			and not _photo_on:
		_cursor_idle_t = 0.0
		if Input.get_mouse_mode() == Input.MOUSE_MODE_HIDDEN:
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	# Modal fence FIRST — while a full-screen overlay (the cabin TV /
	# slowstock library) owns the keyboard, no VN hotkey (F6/A/H) may
	# toggle chrome underneath. Photo mode keeps its swallow: when
	# photo is itself on, F6 below stays reachable to exit it.
	if not _photo_on and get_tree().get_first_node_in_group("vn_input_blocker") != null:
		return
	# ── PHOTO MODE (F6) · chrome off, bars on, cursor gone. While
	# on, every other input is swallowed so framing a shot can't
	# advance the story. Deliberately not part of the F4 sweep — the
	# bars ARE the picture.
	if event is InputEventKey and event.pressed and not event.echo \
			and (event as InputEventKey).keycode == KEY_F6:
		_toggle_photo_mode()
		get_viewport().set_input_as_handled()
		return
	if _photo_on:
		return
	if event is InputEventKey and event.pressed and not event.echo \
			and (event as InputEventKey).keycode == KEY_A:
		# AUTO toggle is ignored mid-transition and while a choice is
		# up — flipping hands-free mode there could advance past the
		# decision or fight the veil.
		if not _transition_lock and not _choices.visible:
			_toggle_auto_mode()
			get_viewport().set_input_as_handled()
		return
	# ── THE BACKLOG (H or wheel-up) · everything read, re-readable.
	var wheel_up: bool = event is InputEventMouseButton and event.pressed \
			and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_WHEEL_UP
	var h_key: bool = event is InputEventKey and event.pressed and not event.echo \
			and (event as InputEventKey).keycode == KEY_H
	if (wheel_up or h_key) and _backlog_overlay == null and not _transition_lock \
			and not _choices.visible:
		_open_backlog()
		get_viewport().set_input_as_handled()
		return
	# a title or a place's name stands over the picture (2027-01-01): a press
	# before it has been read brings it in at once, and then the story goes on
	if _breathing and (event.is_action_pressed("advance") or event.is_action_pressed("menu_back")):
		_breath_press()
		get_viewport().set_input_as_handled()
		return
	# Scene transition in flight — the veil or a chapter card owns the
	# screen. The ChapterCard handles its own advance input; nothing
	# may reach the story underneath.
	if _opening_quiet and (event.is_action_pressed("advance") or event.is_action_pressed("menu_back")):
		if _title_over != null and is_instance_valid(_title_over):
			_hurry_way_in()                # never past a title nobody has seen
		else:
			_opening.call("hurry")
		get_viewport().set_input_as_handled()
		return
	if _transition_lock:
		return
	# Modal fence: a full-screen overlay (the cabin TV / slowstock
	# library) is open somewhere above us. _input fires before ANY
	# gui routing, so without this gate every key pressed inside a
	# slowstick also advances the novel underneath.
	if get_tree().get_first_node_in_group("vn_input_blocker") != null:
		return
	# Don't process advance/menu_back while the choice menu is up.
	# Otherwise the same mouse-click that picks an option also fires
	# advance: ChoiceMenu's button consumes the click first, runs the
	# callback (which sets _waiting=true on the next dialogue node),
	# then our _input handler runs _advance() on the same event,
	# advancing one node past the choice and skipping content.
	if _choices.visible:
		return
	# Debug-overlay gate. _input runs BEFORE the GUI chain — without
	# this gate, clicking a debug-panel button would (a) hit the
	# button AND (b) also fire _advance() here, and set_input_as_handled
	# would stop the Button from receiving the press. Only skip when
	# a debug overlay is ACTUALLY visible (Shift+F12 opt-in), so
	# normal VN scenes — where the mouse is visible by default but
	# no debug panel is up — still click-to-advance as expected.
	if event is InputEventMouseButton:
		if _vn_debug_overlay_visible():
			return
	# ── STILLNESS (J / pad Y) · the quiet moment with the room's art ──
	if _still_on:
		if event is InputEventKey and event.pressed:
			var kc: Key = (event as InputEventKey).keycode
			if kc == KEY_LEFT or kc == KEY_RIGHT:
				_still_step(-1 if kc == KEY_LEFT else 1)
				get_viewport().set_input_as_handled()
				return
			if not event.echo and kc == KEY_J:
				_exit_stillness()
				get_viewport().set_input_as_handled()
				return
			if not event.echo and kc == KEY_E and _still_tex != null:
				_toggle_still_whole()
				get_viewport().set_input_as_handled()
				return
		if event.is_action_pressed("advance") or event.is_action_pressed("menu_back"):
			if _still_whole != null and is_instance_valid(_still_whole) and _still_whole.visible:
				_still_whole.visible = false          # back to the look first
			else:
				_exit_stillness()
			get_viewport().set_input_as_handled()
			return
		if event is InputEventKey or event is InputEventMouseButton:
			get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed and not event.echo \
			and (event as InputEventKey).keycode == KEY_J and _can_enter_stillness():
		_enter_stillness()
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("advance"):
		if _choices != null and _choices.visible:
			return
		# A click aimed at an actual button — the HUD MENU, an
		# overlay control — belongs to the GUI. _input runs BEFORE
		# gui routing, so set_input_as_handled() below was eating
		# the press and every Button on the reading screen was
		# mouse-dead (the choice menu only worked because of its
		# explicit gate above).
		if event is InputEventMouseButton and _mouse_over_button():
			return
		get_viewport().set_input_as_handled()
		if _interlude.visible:
			_interlude.call("try_advance")
		else:
			_advance()
	elif event.is_action_pressed("menu_back"):
		get_viewport().set_input_as_handled()
		_open_in_game_menu()


# ─── the backlog overlay ─────────────────────────────────────────

func _open_backlog() -> void:
	var entries: Array = _dlg.get("backlog") if _dlg != null else []
	_backlog_overlay = Control.new()
	_backlog_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_backlog_overlay.z_index = UI_Z + 55
	_backlog_overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	_backlog_overlay.add_to_group("ui")
	_backlog_overlay.add_to_group("vn_input_blocker")
	add_child(_backlog_overlay)

	var dim := ColorRect.new()
	dim.color = Color(0.01, 0.01, 0.02, 0.88)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_backlog_overlay.add_child(dim)

	var col := VBoxContainer.new()
	col.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	# (pass 85) the backlog reads like the page: the reading face at 20 px
	# on a ~70-character measure, the names in its semibold
	col.offset_left = -450
	col.offset_right = 450
	col.offset_top = -310
	col.offset_bottom = 310
	col.add_theme_constant_override("separation", 12)
	_backlog_overlay.add_child(col)

	var hdr := Label.new()
	hdr.text = "the story so far   ·   H or ESC returns"
	hdr.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if ResourceLoader.exists(SkinDB.F_LITERATA_I):
		hdr.add_theme_font_override("font", load(SkinDB.F_LITERATA_I) as Font)
	hdr.add_theme_font_size_override("font_size", 16)
	hdr.add_theme_color_override("font_color", Color(0.62, 0.58, 0.50))
	col.add_child(hdr)

	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	col.add_child(scroll)

	var body := RichTextLabel.new()
	body.bbcode_enabled = true
	body.fit_content = true
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.custom_minimum_size = Vector2(880, 0)
	if ResourceLoader.exists(SkinDB.F_LITERATA):
		body.add_theme_font_override("normal_font", load(SkinDB.F_LITERATA) as Font)
		var fb: Font = SkinDB.weighted(SkinDB.F_LITERATA, 600.0)
		if fb != null:
			body.add_theme_font_override("bold_font", fb)
	if ResourceLoader.exists(SkinDB.F_LITERATA_I):
		body.add_theme_font_override("italics_font", load(SkinDB.F_LITERATA_I) as Font)
	body.add_theme_font_size_override("normal_font_size", 20)
	body.add_theme_font_size_override("bold_font_size", 20)
	body.add_theme_font_size_override("italics_font_size", 20)
	body.add_theme_constant_override("line_separation", 5)
	body.add_theme_color_override("default_color", Color(0.86, 0.83, 0.76))
	body.mouse_filter = Control.MOUSE_FILTER_IGNORE
	scroll.add_child(body)

	var lines := PackedStringArray()
	for e_v in entries:
		var e: Dictionary = e_v
		var nm := String(e.get("name", ""))
		var txt := String(e.get("text", ""))
		if bool(e.get("think", false)):
			txt = "[i]" + txt + "[/i]"
		if nm == "":
			lines.append("[color=#a8a49a]" + txt + "[/color]")
		else:
			var accent := Color(0.82, 0.72, 0.52)
			if _chars != null and _chars.has_method("accent_for"):
				var av: Variant = _chars.call("accent_for", nm)
				if av is Color:
					accent = av
			lines.append("[color=%s][b]%s[/b][/color] · %s" % [accent.to_html(false), nm, txt])
	body.text = "\n\n".join(lines) if not lines.is_empty() else "[i]nothing read yet — the book is still open to its first page.[/i]"

	# open at the freshest line, not the top of the session
	scroll.set_deferred("scroll_vertical", 999999)

	_backlog_overlay.gui_input.connect(func(ev: InputEvent) -> void:
		var close := false
		if ev is InputEventKey and ev.pressed:
			var k := (ev as InputEventKey).keycode
			close = k == KEY_ESCAPE or k == KEY_H
		elif ev is InputEventMouseButton and ev.pressed \
				and (ev as InputEventMouseButton).button_index == MOUSE_BUTTON_WHEEL_DOWN \
				and scroll.scroll_vertical >= int(scroll.get_v_scroll_bar().max_value - scroll.size.y) - 4:
			close = true   # wheel past the freshest line rolls back to the story
		if close:
			_close_backlog()
			get_viewport().set_input_as_handled())
	# keys land on the overlay
	_backlog_overlay.focus_mode = Control.FOCUS_ALL
	_backlog_overlay.grab_focus.call_deferred()


func _close_backlog() -> void:
	if _backlog_overlay != null and is_instance_valid(_backlog_overlay):
		_backlog_overlay.queue_free()
	_backlog_overlay = null


# ─── photo mode ──────────────────────────────────────────────────

func _toggle_photo_mode() -> void:
	_photo_on = not _photo_on
	if _photo_bars.is_empty():
		for top in [true, false]:
			var bar := ColorRect.new()
			bar.color = Color.BLACK
			bar.z_index = UI_Z + 60
			bar.set_anchors_preset(Control.PRESET_TOP_WIDE if top else Control.PRESET_BOTTOM_WIDE)
			bar.offset_bottom = 54 if top else 0
			bar.offset_top = 0 if top else -54
			bar.visible = false
			bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
			add_child(bar)
			_photo_bars.append(bar)
	if _photo_on:
		# Entering the frame: the backlog is chrome too — drop it.
		_close_backlog()
		_photo_restore = {}
		for n in [_dlg, _hud, _choices, _auto_chip]:
			if n != null and is_instance_valid(n):
				_photo_restore[n.get_instance_id()] = n.visible
				n.visible = false
		for b in _photo_bars:
			(b as ColorRect).visible = true
		Input.set_mouse_mode(Input.MOUSE_MODE_HIDDEN)
	else:
		for n2 in [_dlg, _hud, _choices, _auto_chip]:
			if n2 != null and is_instance_valid(n2) and _photo_restore.has(n2.get_instance_id()):
				n2.visible = bool(_photo_restore[n2.get_instance_id()])
		for b2 in _photo_bars:
			(b2 as ColorRect).visible = false
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)


# ─── stillness ───────────────────────────────────────────────────
# The user (2026-10-14): "the visual novel director needs to feature it
# [the 2D art] but subtly. Building out quiet moments of stillness using
# the game mechanics would be preferable." On a waiting line, when the
# room holds close-up pieces (letters, flyers, photos, paintings — the
# roster's `inspect`), a faint "◇ look" sits by the AUTO chip. J (pad Y,
# via GamepadMgr's J synth) lets the text go: the camera settles on the
# nearest piece and drifts in, a one-line caption names it, the music
# dips under the audio director's stillness bed (AudioMgr). ◂ ▸ browse;
# J, advance or back return to the page exactly where it was. Each piece
# seen is marked in the gallery's seen set ("art:<slug>").

func _can_enter_stillness() -> bool:
	if not _waiting or _transition_lock or _photo_on or _backlog_overlay != null:
		return false
	if (_choices != null and _choices.visible) or (_interlude != null and _interlude.visible):
		return false
	return _looker() != null and bool(_looker().call("stillness_available"))


## who holds the camera of a look: the stage while it is up, else the 3D view's director
func _looker() -> Object:
	if _opening != null and is_instance_valid(_opening) and bool(_opening.call("stillness_available")):      # (2026-12-29) a street that is really there: the look is a walk in it
		return _opening
	return _stage_view if _stage_on() else _director


func _enter_stillness() -> void:
	if _dlg.visible and _dlg.call("is_typing"):
		_dlg.call("finish_typing")
	var piece: Dictionary = _looker().call("enter_stillness")
	if piece.is_empty():
		return
	_still_on = true
	_still_restore = {}
	# (2026-12-18, the Deck: "character model over look mode, that's a
	# no-no") the cast and the phone step out of the look with the text
	for n in [_dlg, _hud, _choices, _auto_chip, _look_chip, _chars, _phone]:
		if n != null and is_instance_valid(n):
			_still_restore[n.get_instance_id()] = n.visible
			n.visible = false
	_ensure_still_labels()
	_show_still_piece(piece)
	AudioMgr.enter_stillness(HeroArtScript.current_locale, _vol)


func _still_step(dir: int) -> void:
	if _still_whole != null and is_instance_valid(_still_whole):
		_still_whole.visible = false
	var piece: Dictionary = _looker().call("step_stillness", dir)
	if not piece.is_empty():
		_show_still_piece(piece)


func _exit_stillness() -> void:
	if not _still_on:
		return
	_still_on = false
	_looker().call("exit_stillness")
	AudioMgr.exit_stillness()
	for n in [_dlg, _hud, _choices, _auto_chip, _look_chip, _chars, _phone]:
		if n != null and is_instance_valid(n) and _still_restore.has(n.get_instance_id()):
			n.visible = bool(_still_restore[n.get_instance_id()])
	for l in [_still_caption, _still_hint, _still_whole]:
		if l != null and is_instance_valid(l):
			l.visible = false
	_still_tex = null


func _show_still_piece(piece: Dictionary) -> void:
	var name: String = String(piece.get("name", ""))
	_still_caption.text = name
	_still_caption.visible = FirstPersonController.hud_visible
	var count: int = int(_looker().call("stillness_count"))
	var pad: bool = not Input.get_connected_joypads().is_empty()
	_still_hint.text = ("◂  %d / %d  ▸     %s  return" % [int(_looker().call("stillness_index")) + 1, count, "Y" if pad else "J"]) \
		if count > 1 else ("%s  return" % ("Y" if pad else "J"))
	_still_hint.modulate = Color.WHITE
	if _looker().has_method("stillness_hint") and String(_looker().call("stillness_hint")) != "":
		_still_hint.modulate = Color(1.15, 1.2, 1.35, 1.8)      # there is a way to walk to be read here
		_still_hint.text = String(_looker().call("stillness_hint"))
	_still_tex = HeroArtScript._texture(String(piece.get("slug", ""))) if String(piece.get("slug", "")) != "" else null
	if _still_tex != null:
		_still_hint.text += "     %s  whole picture" % ("X" if pad else "E")
	_still_hint.visible = FirstPersonController.hud_visible
	if String(piece.get("slug", "")) != "":
		SaveSystem.mark_cg_seen("art:" + String(piece["slug"]))


## The look's picture whole, fit to the screen over the frame (E / pad X
## toggles it; advance or back returns to the look).
func _toggle_still_whole() -> void:
	if _still_whole == null or not is_instance_valid(_still_whole):
		_still_whole = Control.new()
		_still_whole.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_still_whole.z_index = UI_Z + 65         # under the caption and the hint (UI_Z + 70)
		_still_whole.mouse_filter = Control.MOUSE_FILTER_STOP
		_still_whole.add_to_group("ui")
		var shade := ColorRect.new()
		shade.color = Color(0, 0, 0, 0.9)
		shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_still_whole.add_child(shade)
		var pic := TextureRect.new()
		pic.name = "Pic"
		pic.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		pic.offset_left = 40
		pic.offset_top = 30
		pic.offset_right = -40
		pic.offset_bottom = -90
		pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_still_whole.add_child(pic)
		_still_whole.gui_input.connect(func(ev: InputEvent) -> void:
			if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed:
				_still_whole.visible = false
				_still_whole.accept_event())
		_still_whole.visible = false
		add_child(_still_whole)
	(_still_whole.get_node("Pic") as TextureRect).texture = _still_tex
	_still_whole.visible = not _still_whole.visible


func _ensure_still_labels() -> void:
	if _still_caption != null and is_instance_valid(_still_caption):
		return
	_still_caption = Label.new()
	_still_caption.add_theme_font_size_override("font_size", 18)
	_still_caption.add_theme_color_override("font_color", Color(0.93, 0.89, 0.80, 0.92))
	_still_caption.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.75))
	_still_caption.add_theme_constant_override("outline_size", 5)
	_still_caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_still_caption.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_still_caption.offset_left = -480
	_still_caption.offset_right = 480
	_still_caption.offset_top = -74
	_still_caption.offset_bottom = -46
	_still_caption.z_index = UI_Z + 70
	_still_caption.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_still_caption.add_to_group("ui")
	var cap_font: Font = load(SkinDB.F_LITERATA_I) as Font
	if cap_font != null:
		_still_caption.add_theme_font_override("font", cap_font)
	add_child(_still_caption)
	_still_hint = Label.new()
	_still_hint.add_theme_font_size_override("font_size", 12)
	_still_hint.add_theme_color_override("font_color", Color(0.85, 0.80, 0.70, 0.55))
	_still_hint.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	_still_hint.add_theme_constant_override("outline_size", 3)
	_still_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_still_hint.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_still_hint.offset_left = -300
	_still_hint.offset_right = 300
	_still_hint.offset_top = -40
	_still_hint.offset_bottom = -22
	_still_hint.z_index = UI_Z + 70
	_still_hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_still_hint.add_to_group("ui")
	add_child(_still_hint)


# THE LOOK PROMPT. It was a faint "◇ look · J" in 12-point at half
# strength (the user, 2026-12-17: "the look option needs to light up and
# glow when it's available, it's too subtle right now"). Now a lit chip by
# the AUTO chip: only on a waiting line, the text done typing, the room
# holding close-up pieces — it ARRIVES with a flash, then breathes, a warm
# halo around it; gone the moment a look is not on offer. Never through F4.
const LOOK_GOLD := Color(1.0, 0.86, 0.52, 1.0)
var _look_box: StyleBoxFlat = null
var _look_was: bool = false
var _look_t: float = 0.0
var _look_flash: float = 0.0

func _update_look_chip() -> void:
	var want: bool = not _still_on and _can_enter_stillness() \
		and not (_dlg.visible and bool(_dlg.call("is_typing")))
	if not want and _look_chip == null:
		return
	if _look_chip == null:
		_look_chip = Label.new()
		_look_chip.add_theme_font_size_override("font_size", 15)
		_look_chip.add_theme_color_override("font_color", LOOK_GOLD)
		_look_chip.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
		_look_chip.add_theme_constant_override("outline_size", 4)
		_look_box = StyleBoxFlat.new()
		_look_box.bg_color = Color(0.10, 0.08, 0.05, 0.82)
		_look_box.border_color = LOOK_GOLD
		_look_box.set_border_width_all(1)
		_look_box.set_corner_radius_all(12)
		_look_box.content_margin_left = 13.0
		_look_box.content_margin_right = 13.0
		_look_box.content_margin_top = 4.0
		_look_box.content_margin_bottom = 5.0
		_look_box.shadow_color = Color(1.0, 0.76, 0.30, 0.5)     # the halo
		_look_box.shadow_size = 10
		_look_chip.add_theme_stylebox_override("normal", _look_box)
		_look_chip.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
		_look_chip.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		_look_chip.grow_vertical = Control.GROW_DIRECTION_BEGIN
		_look_chip.offset_right = -104.0        # left of the AUTO chip
		_look_chip.offset_bottom = -8.0
		_look_chip.z_index = UI_Z + 5
		_look_chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_look_chip.add_to_group("ui")
		add_child(_look_chip)
	if want and not _look_was:
		# the pad's Y is the look (GamepadMgr); a keyboard's is J
		_look_chip.text = "◆ LOOK  ·  %s" % ("Y" if not Input.get_connected_joypads().is_empty() else "J")
		_look_flash = 1.0
		_look_t = 0.0
	_look_was = want
	_look_chip.visible = want and FirstPersonController.hud_visible
	if not _look_chip.visible:
		return
	var dt: float = get_process_delta_time()
	_look_t += dt
	_look_flash = maxf(_look_flash - dt / 0.55, 0.0)
	# breathe: the halo and the letters swell and ease, never to nothing
	var breath: float = 0.5 + 0.5 * sin(_look_t * TAU / 1.9)
	var lift: float = 1.0 + 0.9 * _look_flash * _look_flash
	_look_box.shadow_size = int(round(8.0 + 6.0 * breath + 10.0 * _look_flash))
	_look_box.shadow_color = Color(1.0, 0.76, 0.30, 0.34 + 0.30 * breath + 0.30 * _look_flash)
	_look_box.border_color = Color(LOOK_GOLD.r, LOOK_GOLD.g, LOOK_GOLD.b, 0.70 + 0.30 * breath)
	_look_chip.self_modulate = Color(lift, lift, lift, 0.90 + 0.10 * breath)


# True when the mouse is over a Button (or inside one — icon /
# label children resolve up the chain). Those clicks are the GUI's.
func _mouse_over_button() -> bool:
	var hov: Control = get_viewport().gui_get_hovered_control()
	var n: Node = hov
	while n != null:
		if n is BaseButton:
			return true
		n = n.get_parent()
	return false


func _advance() -> void:
	if not _waiting:
		return
	if _dlg.visible and _dlg.call("is_typing"):
		_dlg.call("finish_typing")
		return
	# A voiced passage now spans PAGES (page_split, 2026-09-12): the
	# recording is the whole passage and lives on its first page.
	# Stopping the voice on every advance cut it off after page one.
	# Keep it playing while the next node is an unvoiced text page;
	# a node with its own voice, or anything that is not text, still
	# ends it — and so do choices and the scene end.
	if not _next_is_voiceless_text():
		AudioMgr.stop_voice()
	_waiting    = false
	_auto_timer = 0.0
	_run_next()


## The scene's speakers, asked for as the scene opens: their models load
## off the main thread while the title card is up, so the first line each
## one speaks does not freeze the picture and hold its own voice back.
func _warm_cast() -> void:
	if _chars == null or not _chars.has_method("_resolve_portrait_3d_glb"):
		return
	var paths: Array = []
	var nodes: Array = _scene_data.get("nodes", [])
	for nv: Variant in nodes:
		if not (nv is Dictionary):
			continue
		var n: Dictionary = nv
		var who: String = _s(n, "char")
		if who == "" or not (_s(n, "t") in ["say", "think", "show"]):
			continue
		var glb: String = String(_chars.call("_resolve_portrait_3d_glb", String(_chars.call("char_key", who))))
		if glb != "" and not paths.has(glb):
			paths.append(glb)
	PORTRAIT3D_SCRIPT.warm_cast(paths)


## A line's voice starts here. A recording that page_split spread over
## several pages is measured out: which pages it covers, and how far
## through it each page ends (by characters spoken).
func _play_line_voice(n: Dictionary) -> void:
	_voice_pend_serial += 1
	_voice_pending = false
	var hold: float = _voice_hold_s
	_voice_hold_s = 0.0
	if hold > 0.0 and _s(n, "voice") != "":
		# a `pre` cue: the sound has the room to itself first
		_dlg.call("hold_reveal")       # and the page's letters wait for the voice
		_voice_pending = true
		_line_has_voice = false
		var serial: int = _voice_pend_serial
		var scene_was: String = _scene_id
		var node_was: int = _node_idx
		get_tree().create_timer(hold).timeout.connect(func() -> void:
			if serial != _voice_pend_serial:
				return              # another line has begun since
			_voice_pending = false
			if _scene_id == scene_was and _node_idx == node_was:
				_start_line_voice(n))
		return
	_start_line_voice(n)


const LipSync := preload("res://scripts/vn/LipSync.gd")
const FacePlay := preload("res://scripts/vn/FacePlay.gd")
const CharLayer := preload("res://scenes/game/CharLayer.gd")
var _mouth_track: Dictionary = {}
## A run from the gallery's Test Scenes: nothing is saved, and the scene's
## own end is the end of the run.
var test_run := false
var test_cut: Array = []             # node numbers to play, in order; a Dictionary is a node of the test's own
var _cut_at := 0
var test_talk_only := false          # only the spoken lines (and what stages them)


func _start_line_voice(n: Dictionary) -> void:
	var src: String = _s(n, "voice")
	# the far end of a call is heard through the phone (the speaker has no
	# portrait in the room; the reader's own side of the call does)
	var far_end: bool = _s(n, "via") == "call" and _chars != null \
			and not bool(_chars.call("has_character", _s(n, "char")))
	AudioMgr.play_voice(src, far_end, n.get("voice_part", {}))
	_line_has_voice = src != "" and AudioMgr.is_voice_playing()
	_mouth_track = LipSync.track(src) if src != "" else {}
	if src != "":
		_sfx_tail_at = 0.0      # a new take: no sound is owed a beat yet
		# this take is the one a late spot effect belongs to (set before
		# the cues are timed: they check it is still the take playing)
		_vspan_first = _node_idx - 1
		_vspan_last = _vspan_first
		_vspan_cum = PackedFloat32Array([1.0])
	if _stage_on() and src != "":
		_stage_view.call("hear", _mouth_track, _s(n, "char") if _s(n, "t") == "say" else "", Callable(AudioMgr, "voice_at"))
	_sfx_schedule_pending(n, _line_has_voice)
	if src == "":
		_pace_page_to_voice()   # a later page of a reading types at the voice's pace
		return          # a later page of a reading, or an unvoiced line
	var first: int = _node_idx - 1
	_vspan_first = first
	_vspan_last = first
	_vspan_cum = PackedFloat32Array([1.0])
	var total_s: float = AudioMgr.voice_length()
	var nodes: Array = _scene_data.get("nodes", [])
	if total_s <= 0.0:
		# (2027-01-02) a `pre` sound held the page for a voice that isn't there:
		# AUTO-PLAY stood still on the knock for ever
		_dlg.call("let_reveal")
		return
	if first < 0 or first >= nodes.size():
		return
	var kind: String = _s(n, "t")
	var who: String = _s(n, "char")
	var cum: Array[float] = [float(maxi(_spoken_len(n), 1))]
	var j: int = first + 1
	while j < nodes.size() and nodes[j] is Dictionary:
		var m: Dictionary = nodes[j]
		if _s(m, "t") != kind or _s(m, "char") != who or _s(m, "voice") != "":
			break
		cum.append(cum[cum.size() - 1] + float(_spoken_len(m)))
		j += 1
	var k: int = cum.size() - 1
	if k > 0 and not (_scene_fully_voiced() and cum[k] / total_s <= VOICE_CPS_MAX):
		# a chapter voiced only in part: an unvoiced line after this one may
		# be its own line, not a page of this reading. Take the count of
		# pages whose pace is nearest a reader's.
		var best_err: float = INF
		for i in cum.size():
			var err: float = absf(log(cum[i] / total_s / VOICE_CPS_REF))
			if err < best_err - 0.0001:
				best_err = err
				k = i
	_vspan_last = first + k
	_vspan_cum.resize(k + 1)
	for i in k + 1:
		_vspan_cum[i] = cum[i] / cum[k]
	_pace_page_to_voice()


## THE TEXT FOLLOWS THE VOICE (2026-12-18). The page on the plate is typed
## over the part of the take that speaks it — from where the voice is now to
## the page's end by characters spoken (the page turns use the same shares)
## — finishing a little ahead (REVEAL_LEAD) so the eye leads the ear. It
## typed at the reader's setting, two to three times the speech, and a voiced
## page sat whole on the plate while the voice was still a third in.
const REVEAL_LEAD := 0.88


func _pace_page_to_voice() -> void:
	if OS.has_environment("VOICE_PACE_OFF"):
		return              # an A/B in the auto-play trace
	if _dlg == null or not bool(_dlg.call("is_typing")) or not AudioMgr.is_voice_playing():
		return
	var cur: int = _node_idx - 1
	if cur < _vspan_first or cur > _vspan_last or cur - _vspan_first >= _vspan_cum.size():
		return
	var speech: float = AudioMgr.voice_speech_length()
	if speech <= 0.0:
		return
	var end_t: float = speech * _vspan_cum[cur - _vspan_first]
	var left: float = end_t - AudioMgr.voice_position()
	if left < 0.25:
		return              # the voice is already past this page: the setting's pace
	_dlg.call("pace_reveal", left * REVEAL_LEAD)


## Characters a voice speaks: the text without its [directives] and marks.
func _spoken_len(n: Dictionary) -> int:
	return _tag_rx.sub(_s(n, "text"), "", true).strip_edges().length()


## True when every text line of the scene is voiced or is a later page of a
## voiced one (the same kind and speaker, straight after it) — then every
## such page IS part of the recording, by page_split's construction.
func _scene_fully_voiced() -> bool:
	if _fv_scene == _scene_id:
		return _fv_full
	_fv_scene = _scene_id
	var any: bool = false
	var full: bool = true
	var chain: bool = false
	var kind: String = ""
	var who: String = ""
	var nodes: Array = _scene_data.get("nodes", [])
	for nv: Variant in nodes:
		if not (nv is Dictionary):
			continue
		var n: Dictionary = nv
		var t: String = _s(n, "t")
		if t != "narrate" and t != "say" and t != "think":
			chain = false
			continue
		if _s(n, "voice") != "":
			any = true
			chain = true
			kind = t
			who = _s(n, "char")
		elif not (chain and t == kind and _s(n, "char") == who) and _spoken_len(n) > 0:
			full = false
			break
	_fv_full = any and full
	return _fv_full


## The node auto-play will reach next that a listener would notice (staging
## and bookkeeping nodes pass in no time). {} at the scene's end.
func _next_heard_node() -> Dictionary:
	var nodes: Array = _scene_data.get("nodes", [])
	var j: int = _node_idx
	while j >= 0 and j < nodes.size():
		if nodes[j] is Dictionary:
			var n: Dictionary = nodes[j]
			var t: String = _s(n, "t")
			if not (t in ["show", "hide", "flag", "retired", "bgm", "music", "sfx", "substrate", "composition", "gallery"]):
				return n
		j += 1
	return {}


## THE EDIT: the pause between a voiced line's last word and the page
## turning, from what the line is and what follows it.
func _voice_tail() -> float:
	var nodes: Array = _scene_data.get("nodes", [])
	var cur: Dictionary = {}
	if _node_idx - 1 >= 0 and _node_idx - 1 < nodes.size() and nodes[_node_idx - 1] is Dictionary:
		cur = nodes[_node_idx - 1]
	var nxt: Dictionary = _next_heard_node()
	var nt: String = _s(nxt, "t")
	var ct: String = _s(cur, "t")
	var said: String = _tag_rx.sub(_s(cur, "text"), "", true).strip_edges()
	# a closing quote or bracket is not the line's last mark
	while said.length() > 0 and said[said.length() - 1] in ["\"", "”", "’", "'", ")", "*"]:
		said = said.substr(0, said.length() - 1).strip_edges()
	var last: String = said.substr(said.length() - 1) if said.length() > 0 else ""
	var gap: float = GAP_NARRATION
	if nt == "bg" or _inline_view(nxt) != "":
		# another place is a scene change; another view of this one is not
		var to: String = _s(nxt, "src") if nt == "bg" else "3d:" + _inline_view(nxt).split(" ", false)[0]
		gap = GAP_SCENE if _place_of(to) != _bg_place else GAP_MOVE
	elif nxt.is_empty() or nt in ["interlude", "cg", "end", "jump", "videoscene"]:
		gap = GAP_SCENE
	elif nt == "choice":
		gap = GAP_CHOICE
	elif ct == "say" and nt == "say":
		gap = GAP_SAME_VOICE if _s(cur, "char").to_lower() == _s(nxt, "char").to_lower() else GAP_EXCHANGE
	elif ct != nt:
		gap = GAP_TURN
	if last == "—" or last == "–" or said.ends_with("--"):
		gap = minf(gap, GAP_CUT_OFF) if gap < GAP_SCENE else gap
	elif last == "…" or said.ends_with("..."):
		gap += GAP_TRAIL_ADD
	# AUTO PACE (settings): the listener's hand on the edit
	gap *= Settings.auto_pace_scale()
	# … and a sound that began as the line ended is heard before the next one
	if _sfx_tail_at > 0.0:
		gap = maxf(gap, _sfx_tail_at - AudioMgr.voice_length())
	return gap


func _next_is_voiceless_text() -> bool:
	var nodes: Array = _scene_data.get("nodes", [])
	if _node_idx < 0 or _node_idx >= nodes.size():
		return false
	var nv: Variant = nodes[_node_idx]
	if not (nv is Dictionary):
		return false
	var n: Dictionary = nv
	var t: String = String(n.get("t", ""))
	if t != "narrate" and t != "say" and t != "think":
		return false
	return String(n.get("voice", "")) == ""


# ── End ───────────────────────────────────────────────────────────────────────

const VN_ARCANA_MAP := "res://resources/almanac/vn_arcana_map.json"

func _record_vn_reading(scene_id: String) -> void:
	# VN <-> Gauntlet binding (conservative). Finishing a Vol-5 arcana
	# chapter fires vn_read_<arcana>, which lights the Almanac's THE
	# READING chapter and marks the arcana on the Major Arcana ladder.
	# Legible only — reading never grants a gauntlet advantage.
	if not FileAccess.file_exists(VN_ARCANA_MAP):
		return
	var f := FileAccess.open(VN_ARCANA_MAP, FileAccess.READ)
	if f == null:
		return
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	f.close()
	if not (parsed is Dictionary):
		return
	var m: Dictionary = (parsed as Dictionary).get("scene_to_arcana", {})
	var arc := String(m.get(scene_id, ""))
	if arc != "":
		OneironauticsTokens.add("vn_read_" + arc)


## Leaving the novel (to the menu, to a slowstick): the weather and the
## room tone are the scene's and go with it.
func _exit_tree() -> void:
	if _trip_most < 1.5:                   # what comes after a clear scene opens at its own level again
		_trip_most = 1.5
		_apply_trip_cue("reset")
	AudioMgr.set_weather("")
	AudioMgr.exit_locale_ambient()
	if Engine.has_meta("vn_fx_state"):
		Engine.remove_meta("vn_fx_state")     # off the VN, a set's effects run as they will


func _end_scene() -> void:
	_record_vn_reading(_scene_id)
	_dlg.visible = false
	AudioMgr.stop_voice()
	var next := SceneDataDB.get_next_scene_id(_scene_id)
	if next == "":
		AudioMgr.unduck()
		AudioMgr.stop_scene_bgm()
		_cue_air("clear")
		await _fade_veil_in(0.3)
		await _play_volume_movie(_vol, "closing")
		if _director != null:
			_director.call("release")
		_set_vn_focus(false)
		game_ended.emit()
		return
	_change_scene(next)


## Fade to black, load `next` under the veil, and present the chapter card
## when it opens a new chapter or volume (else fade back in). Shared by
## `end` and a `jump` to another scene.
func _change_scene(next: String) -> void:
	next = SceneDataDB.pass_locked(next, _scene_data)
	# Producer sequencing: the music dips WITH the fade-out; the bed
	# stops and the camera releases only at full black. (Before this,
	# BGM hard-cut and the camera snapped while the scene was still
	# on screen.)
	if _producer != null:
		_producer.call("scene_out_begin")
	# Capture the boundary BEFORE _load_scene replaces _scene_data.
	var prev_ch := str(_scene_data.get("chapter", ""))
	var prev_vol := _vol
	var next_scene := SceneDataDB.get_scene(next)
	var next_vol: int = int(next_scene.get("vol", _vol))
	if next_vol != _vol:
		_vol = next_vol
		_apply_skin(_vol)
	var chapter_break: bool = next_vol != prev_vol \
		or str(next_scene.get("chapter", "")) != prev_ch
	var titled: bool = String(next_scene.get("title", "")).strip_edges() != ""
	# Fade to black, build the next scene under the veil, then either
	# present the chapter plate (boundary) or fade back in (same-frame
	# cuts are gone — every scene change breathes).
	await _fade_veil_in(0.3)
	if _producer != null:
		_producer.call("scene_out_black")
	if _director != null:
		_director.call("release")
	# Crossing into another volume: the one ending rolls its closing
	# credits and the next its opening, at full black.
	# Interludes between the two volumes come after the closing credits, and
	# the opening ones wait for the volume's own first page.
	var next_between: bool = SceneDataDB.is_between_volumes(next_scene)
	if next_vol != prev_vol:
		await _play_volume_movie(prev_vol, "closing")
	if not next_between and (next_vol != prev_vol or SceneDataDB.is_between_volumes(_scene_data)):
		await _play_volume_movie(next_vol, "opening")
	_load_scene(next)
	if _staged_now():
		_open_on_picture(next_scene, chapter_break and titled)
	elif chapter_break and titled:
		_present_chapter_card(next_scene)
	else:
		_reveal_when_ready(0.45)


# ── Volume credits (2026-10-17) ─────────────────────────────────
# The user: "I will probably add opening and closing credit movies to
# every volume with their own title sequences." A volume's movie plays
# full screen over the black veil (input is already locked there) and
# returns when it ends or is skipped; with no file on this machine it
# returns at once, so nothing changes until the movies land.
func _play_volume_movie(vol: int, which: String) -> void:
	var path: String = MOVIE_SCRIPT.volume_video(vol, which)
	if not MOVIE_SCRIPT.available(path):
		return
	var layer := CanvasLayer.new()
	layer.layer = 110
	layer.add_to_group("game_surface")      # not HUD: F4 leaves it alone
	add_child(layer)
	var movie := Control.new()
	movie.set_script(MOVIE_SCRIPT)
	movie.set("video_path", path)
	layer.add_child(movie)
	await movie.finished
	layer.queue_free()


# ── Transition machinery ────────────────────────────────────────

func _ensure_veil() -> void:
	if _veil != null and is_instance_valid(_veil):
		return
	_veil = ColorRect.new()
	_veil.color = Color(0.01, 0.008, 0.005, 0.0)
	_veil.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_veil.z_index = UI_Z + 40
	add_child(_veil)


func _set_veil(alpha: float) -> void:
	_ensure_veil()
	_veil.color.a = alpha
	_transition_lock = alpha > 0.0
	if _transition_lock and _producer != null:
		_producer.call("hold_curtain")


func _fade_veil_in(dur: float) -> void:
	# to black
	_ensure_veil()
	_transition_lock = true
	if _producer != null:
		_producer.call("hold_curtain")
	var tw := create_tween()
	tw.tween_property(_veil, "color:a", 1.0, dur)
	await tw.finished


func _fade_veil_out(dur: float) -> void:
	# reveal; the music returns with the light, the input lock lifts
	# when fully clear, and the producer raises the curtain (settle
	# beat, then the held first node runs).
	_ensure_veil()
	_transition_lock = true
	if _producer != null:
		_producer.call("reveal_begin")
	var tw := create_tween()
	tw.tween_property(_veil, "color:a", 0.0, dur)
	tw.tween_callback(func() -> void:
		_transition_lock = false
		if _producer != null:
			_producer.call("curtain_up"))


# ── The title over the opening (2027-01-01) ──────────────────────
# Andy: "let's lose the title cards, put the title text over the opening. some
# chapters need more room to breathe at the begining, like high priestess."
# A staged scene opens out of black onto its own picture. Its title is lettered
# over it (scripts/vn/TitleOver.gd), the picture has the screen to itself for a
# while, and only then does anybody speak. A place's name inside the scene
# (an "interlude" node) comes the same way, smaller, and stays through the
# first line under it.
#
# What a stage file may say (the file, or its first act), all of it optional:
#   "open": {
#     "shots": [shot, …]     shots of its own before the first line, each with "t"
#     "t": 7.0               how long the picture has before the first line; with "shots": their sum
#     "fade": 1.8            seconds out of the black
#     "title_at": 1.2, "title_s": 7.0, "side": "left" | "center" | "right"
#     "high": 0.4            where the middle of the words is, from the top: off a sign, a face, into the sky
#     "title": "…", "sub": "…", "place": "…"      instead of what is read from the scene
#   }
# With no "open" a beat under the scene's head (before its first line) is the opening,
# and where there is none the first line's own first shot is held for BREATH_S. A way in
# (PlaceOpening) keeps its own time: "title_at", "title_s", "side" and "high" stand in
# its file, and its first line should come after title_at + title_s.
const TITLE_OVER := preload("res://scripts/vn/TitleOver.gd")
const BREATH_S := 8.0
const TITLE_MIN_S := 1.5                  # a title is never gone before it has stood this long
const CAPTION_S := 2.6
const CAPTION_STOPS: Array[String] = ["narrate", "say", "think", "choice", "cg", "videoscene", "end", "jump"]
var _title_over: Control = null
var _caption_over: Control = null
var _caption: Dictionary = {}             # a place's name on its way to its picture
var _caption_lines: int = 0               # the lines it still stays for
var _breathing: bool = false
var _breath_hurried: bool = false
var _beat_waits: bool = false
var _veiled: bool = false                 # the next place is being laid under the black


func _staged_now() -> bool:
	return _stage_on() or (_opening != null and is_instance_valid(_opening))


func _first_line_index() -> int:
	var nodes: Array = _scene_data.get("nodes", [])
	for i in nodes.size():
		if nodes[i] is Dictionary and _s(nodes[i], "t") in ["narrate", "say", "think", "choice"]:
			return i
	return -1


## "Ch 1 — The Man at the Cooler" under "PLANNED COMMUNITY · CHAPTER 1" says it
## twice, so the number goes; the chapter's second name ("Exit Through the Gift
## Shop") and the place and hour come from the cards at the head of the scene.
func _title_words(scene: Dictionary, open: Dictionary) -> Dictionary:
	var vol_name: String = String(preload("res://scenes/menu/GalleryOverlay.gd").VOLUME_TITLES.get(_vol, "Volume %d" % _vol)).to_upper()
	var title: String = String(scene.get("title", "")).trim_suffix("(cont.)").strip_edges()
	var ch: String = SceneDataDB.chapter_label(scene.get("chapter", ""), "CHAPTER").to_upper()
	var rx := RegEx.create_from_string("^(Ch(?:apter)?\\s+[0-9IVXL]+|Prelude|Prologue)\\s+[—–-]\\s+(.+)$")
	var m := rx.search(title)
	if m != null:
		title = m.get_string(2)
		if m.get_string(1).begins_with("Pr"):
			ch = m.get_string(1).to_upper()
	var sub: String = ""
	var place: String = ""
	var names := RegEx.create_from_string("^(Chapter\\b|[IVXL]+\\s+[—–-])")
	for nv: Variant in scene.get("nodes", []):
		if not (nv is Dictionary):
			continue
		var t: String = _s(nv, "t")
		if t in ["narrate", "say", "think", "choice"]:
			break
		if t != "interlude" or bool((nv as Dictionary).get("keep", false)):
			continue
		var words: String = _directive_rx.sub(_s(nv, "text"), "", true).strip_edges()
		var under: String = _s(nv, "sub").strip_edges()
		if names.search(words) != null or words == title:
			sub = under if under != title else sub
		else:
			place = words + ("   ·   " + under if under != "" else "")
	return {
		"kicker": String(open.get("kicker", vol_name + ("   ·   " + ch if ch != "" else ""))),
		"title": String(open.get("title", title)),
		"sub": String(open.get("sub", sub)),
		"place": String(open.get("place", place)),
	}


func _raise_title(words: Dictionary, how: Dictionary, after: float) -> void:
	if _title_over != null and is_instance_valid(_title_over):
		_title_over.queue_free()
	_title_over = TITLE_OVER.new()
	_title_over.z_index = UI_Z + 45           # over the veil, so it can come while the black still goes
	add_child(_title_over)
	_title_over.call("big", words, String(how.get("side", "center")), float(how.get("high", 0.40)))
	_title_over.call("come", after)
	print("[GameEngine] TITLE over the picture · %s · %s" % [words["kicker"], words["title"]])


func _title_goes(over: float = 0.9) -> void:
	if _hud != null:
		_hud.set("hush", false)
	if _title_over != null and is_instance_valid(_title_over):
		_title_over.call("leave", over)
	_title_over = null


func _open_on_picture(scene: Dictionary, titled: bool) -> void:
	var here_: String = _scene_id
	_caption_gone()
	if _hud != null and titled:
		_hud.set("hush", true)
	var first: int = _first_line_index()
	if _opening != null and is_instance_valid(_opening):      # a way in: it runs by its own clock from the first node on
		var plan: Dictionary = _opening.get("plan")
		_plate_opened = titled
		for i in 2:
			await _frame_drawn()
		if here_ != _scene_id:
			return
		_veil.color.a = 0.0
		_transition_lock = false
		if _producer != null:
			_producer.call("reveal_begin")
			_producer.call("curtain_up")
		if titled:
			_raise_title(_title_words(scene, plan.get("open", {})), plan, float(plan.get("title_at", float(plan.get("fade_in", 2.0)) + 0.6)))
			_way_in_title(float(plan.get("title_s", 6.0)))
		return
	var open: Dictionary = _stage_plan.get("open", {})
	var shots: Array = open.get("shots", [])
	var words: Dictionary = _title_words(scene, open)
	_dlg.visible = false
	var head: int = int(_stage_view.call("head", first)) if shots.is_empty() and (titled or words["place"] != "") else -1
	if head >= 0:                             # staged for the card that stood here: long enough now to carry the title
		shots = ((_stage_view.get("beats") as Dictionary)[str(head)] as Array).duplicate(true)
		var last_: Dictionary = shots.back()
		var others: float = 0.0
		for s: Dictionary in shots.slice(0, -1):
			others += float(s.get("t", s.get("over", 6.0)))
		last_["t"] = maxf(float(open.get("t", BREATH_S if titled else 4.5)) - others, float(last_.get("t", last_.get("over", 3.0))))
		if float(last_.get("over", 6.0)) < float(last_["t"]):      # the camera never stands still before the line comes
			last_["over"] = float(last_["t"]) + 1.0
	if not shots.is_empty():
		_stage_view.call("open_on", shots, head)
	elif first >= 0:
		_stage_view.call("on_node", first, true)
	if not titled and shots.is_empty():       # the same chapter goes on in another place: its name, if it has one, comes by its own card
		_reveal_when_ready(0.6)
		return
	_plate_opened = true                      # the cards at its head are in the title
	_transition_lock = true
	await _xf_wait_ready()
	if here_ != _scene_id:
		return
	if not shots.is_empty():
		_stage_view.call("let_go")
	if _producer != null:
		_producer.call("reveal_begin")
	var fade: float = float(open.get("fade", 1.8))
	create_tween().tween_property(_veil, "color:a", 0.0, fade).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	var long: float = float(open.get("t", 0.0))
	if long <= 0.0:
		for s: Dictionary in shots:
			long += float(s.get("t", s.get("over", 6.0)))
	if long <= 0.0:
		long = BREATH_S
	if titled:
		_raise_title(words, open, float(open.get("title_at", fade * 0.6)))
	elif words["place"] != "":
		var at: PackedStringArray = String(words["place"]).split("   ·   ", true, 1)
		_raise_caption(at[0], at[1] if at.size() > 1 else "", fade * 0.6)
	await _breathe(long, float(open.get("title_s", 7.0)))
	if here_ != _scene_id or not is_inside_tree():
		return
	_veil.color.a = 0.0
	_transition_lock = false
	if _producer != null:
		_producer.call("curtain_up")


## the picture alone for `long` seconds; the title stands `title_s` of them. A
## press ends it once the title has been seen.
func _breathe(long: float, title_s: float) -> void:
	_breathing = true
	_breath_hurried = false
	var here_: String = _scene_id
	var left: float = long
	var step: float = float((_stage_view.get("stage") as Node).get("most_step")) if _stage_on() else 0.1      # the stage's own clock, so that its last shot is never cut short where the pictures come slowly
	while is_inside_tree() and here_ == _scene_id:
		var t: Control = _title_over if _title_over != null and is_instance_valid(_title_over) else null
		var c: Control = _caption_over if _caption_over != null and is_instance_valid(_caption_over) else null
		var unread: Control = t if t != null else c
		var read_: bool = unread == null or float(unread.call("seen")) >= TITLE_MIN_S
		if (left <= 0.0 or _breath_hurried) and read_:
			break
		if t != null and (float(t.call("seen")) >= title_s or left <= 1.1) and read_:
			_title_goes(1.0)
		await get_tree().process_frame
		if not _paused:
			left -= minf(get_process_delta_time(), step)
	_breathing = false
	if _title_over != null and is_instance_valid(_title_over):
		_title_goes(0.5)
		await get_tree().create_timer(0.35).timeout


func _breath_press() -> void:
	_breath_hurried = true
	for t: Control in [_title_over, _caption_over]:
		if t != null and is_instance_valid(t) and float(t.call("seen")) <= 0.0:
			t.call("hurry")


## over a way in the title comes and goes by itself, and is gone before the first line
func _way_in_title(title_s: float) -> void:
	var t: Control = _title_over
	while is_instance_valid(t) and t == _title_over and is_inside_tree():
		if float(t.call("seen")) >= title_s:
			_title_goes(1.0)
			return
		await get_tree().process_frame


func _hurry_way_in() -> void:
	var t: Control = _title_over
	var o: Control = _opening
	if float(t.call("seen")) <= 0.0:
		t.call("hurry")
	while is_instance_valid(t) and is_inside_tree() and float(t.call("seen")) < TITLE_MIN_S:
		await get_tree().process_frame
	if t != _title_over or o != _opening:
		return
	_title_goes(0.5)
	if o != null and is_instance_valid(o):
		o.call("hurry")


# ── A place's name over its picture ──────────────────────────────

func _raise_caption(text: String, sub: String, after: float = 0.0) -> void:
	_caption_gone(0.3)
	_caption_over = TITLE_OVER.new()
	_caption_over.z_index = UI_Z + 45
	add_child(_caption_over)
	_caption_over.call("small", text, sub)
	_caption_over.call("come", after)
	_caption_lines = 1
	print("[GameEngine] PLACE over the picture · %s" % text)


func _caption_gone(over: float = 0.9) -> void:
	if _caption_over != null and is_instance_valid(_caption_over):
		_caption_over.call("leave", over)
	_caption_over = null
	_caption_lines = 0


## another line comes: the name stays for the first one under it and goes with the page
func _caption_read() -> void:
	if _caption_over == null:
		return
	if _caption_lines > 0:
		_caption_lines -= 1
	else:
		_caption_gone()


func _name_the_place(n: Dictionary) -> void:
	_caption = {"text": _s(n, "text"), "sub": _s(n, "sub"), "s": clampf(float(n.get("duration", 0)) / 1000.0, CAPTION_S, 3.6)}
	_dlg.visible = false
	AudioMgr.unduck()
	var nodes: Array = _scene_data.get("nodes", [])
	# still on the way in, and the next line is too: the name comes now, and the picture goes on
	if _opening != null and is_instance_valid(_opening) and bool(_opening.get("running")) and _act_of(_node_idx) == _stage_act:
		_raise_caption(String(_caption["text"]), String(_caption["sub"]))
		_caption = {}
		_run_next()
		return
	# the next lines are somewhere else: that place is laid under the black
	var nxt: int = _next_bg_index(_node_idx)
	if nxt >= 0:
		var nd: Dictionary = nodes[nxt]
		var src: String = resolve_bg(_s(nd, "src"), _scene_id) if _s(nd, "t") == "bg" else "3d:" + _inline_view(nd).split(" ", false)[0]
		if _act_of(nxt) != _stage_act or src != _xf_src:
			var here_: String = _scene_id
			await _fade_veil_in(0.5)
			if here_ != _scene_id:
				return
			await _lay_next_room_under_card(null)
			if here_ != _scene_id:
				return
			_veiled = true
	_run_next()


func _act_of(idx: int) -> int:
	var k: int = -1
	for i in _stage_acts.size():
		if idx >= int(_stage_acts[i]["from"]):
			k = i
	return k


func _caption_breath(last: bool) -> void:
	var c: Dictionary = _caption
	_caption = {}
	_dlg.visible = false
	_transition_lock = true
	if _veiled:
		_veiled = false
		await _xf_wait_ready()
		_fade_veil_out(0.9)
	_raise_caption(String(c["text"]), String(c["sub"]), 0.15)
	await _breathe(float(c["s"]) + 0.9, 99.0)
	_caption_lines = 0
	if last:                                  # "end of chapter": nothing comes after it to be read
		_caption_gone(0.6)
		await get_tree().create_timer(0.5).timeout
	_transition_lock = false
	if _stage_on():
		_stage_view.call("let_go")


func _present_chapter_card(scene: Dictionary) -> void:
	_transition_lock = true
	_plate_opened = true
	if _chapter_card != null and is_instance_valid(_chapter_card):
		_chapter_card.queue_free()
	_chapter_card = CHAPTER_CARD_SCRIPT.new()
	_chapter_card.z_index = UI_Z + 50
	add_child(_chapter_card)
	var ch := str(scene.get("chapter", "")).strip_edges()
	# "plate": a title page painted under another chapter name
	_chapter_card.call("set_plate", _vol, scene.get("plate", scene.get("chapter", 0)))
	var kicker := "VOLUME %d" % _vol
	if SceneDataDB.is_between_volumes(scene):
		var pair: Array = scene.get("between")
		kicker = "BETWEEN VOLUMES %d AND %d" % [int(pair[0]), int(pair[1])]
	if ch != "":
		kicker += "   ·   " + SceneDataDB.chapter_label(ch, "CHAPTER").to_upper()
	_chapter_card.call("present", kicker, String(scene.get("title", "")),
		func() -> void:
			if _chapter_card != null and is_instance_valid(_chapter_card):
				_chapter_card.queue_free()
			_chapter_card = null
			_transition_lock = false
			# The plate sat in hush; music and the first line arrive
			# together as it clears.
			if _producer != null:
				_producer.call("reveal_begin")
				_producer.call("curtain_up"))
	# The card is opaque — drop the veil behind it so the world is
	# already revealed when the card fades itself out; (2026-12-18) once
	# the room under it has loaded, so a plate dismissed at once fades
	# onto black for a beat, never onto the last scene's room
	_drop_veil_when_ready()


# ── The narration's subject (2026-10-19) ─────────────────────────
# The user, in the Lovers ("The drip — drip — drip … was Philip Roberts's
# metronome", with Mackenzie on screen): "why is mackenzie … all through
# the beginning of this scene when it's about the house, and when the
# narrator mentions Philip being there, it's still Mackenzie … the
# director needs to start working." A narration line that BEGINS with a
# character of this scene doing something ("Philip set the wrench down",
# "Mackenzie drifted into the kitchen") puts that
# character on screen (when a slot is free) and in focus. Only characters
# who SPEAK in this scene count — narration about someone absent ("Elicia
# Duchane. Their brilliant …") summons nobody — and the name must be
# followed by a lower-case word (a verb), not a possessive.
var _scene_cast: Dictionary = {}      # lower-case name → char as written
var _directive_rx: RegEx = RegEx.create_from_string("\\[[^\\]]*\\]")


func _build_scene_cast() -> void:
	_scene_cast.clear()
	for nv: Variant in _scene_data.get("nodes", []):
		if not (nv is Dictionary):
			continue
		var nd: Dictionary = nv
		var t: String = _s(nd, "t")
		if t != "say" and t != "think":
			continue
		var raw: String = _s(nd, "char").strip_edges()
		if raw == "" or raw.contains(",") or raw.contains("&"):
			continue
		var full: String = raw.replace("_", " ").to_lower()
		if full.length() >= 3:
			_scene_cast[full] = raw


func _narration_subject(text: String) -> String:
	if _scene_cast.is_empty():
		return ""
	var plain: String = _directive_rx.sub(text, "", true).strip_edges()
	var low: String = plain.to_lower()
	var best: String = ""
	for name_v: Variant in _scene_cast.keys():
		var nm: String = String(name_v)
		if nm.length() <= best.length() or not low.begins_with(nm):
			continue
		# the name, then a lower-case word: the subject of a verb ("Philip set",
		# "Ben goes"). A possessive ("Coach Guidry's kid kicker misses") is
		# about someone else and does not count.
		var rest: String = plain.substr(nm.length())
		var ok: bool = false
		if rest.length() >= 2 and rest[0] == " ":
			var c: String = rest[1]
			ok = c == c.to_lower() and c != c.to_upper()
		if ok:
			best = nm
	if best == "":
		return ""
	var raw: String = String(_scene_cast[best])
	if not bool(_chars.call("has_character", raw)):
		var slots: Dictionary = _chars.get("_slots")
		if slots.get("center") != null and slots.get("right") != null and slots.get("left") != null:
			return ""                 # a full stage is not rearranged for a narration line
	return raw


# ── Auto-portrait fallback ──────────────────────────────────────
# Many scenes (100+ across the project) have characters that
# speak via say / think but were never explicitly `show`n. Under
# the old logic those characters were invisible — activate_speaker
# only modifies existing portraits. This helper catches the
# pattern: if the character isn't currently shown, auto-spawn a
# portrait at the first empty slot (center → right → left). The
# authorial intent for POV characters is "visible + idle while
# they witness," so default expression is "neutral" — callers
# pass through whatever expr the say/think directive carries.
func _ensure_portrait(char_name: String, expr: String) -> void:
	if char_name == null or char_name.strip_edges() == "":
		return
	if _chars == null or not is_instance_valid(_chars) or _stage_on():
		return
	if _chars.has_method("has_character") and _chars.has_character(char_name):
		return
	var pos: String = "center"
	if _chars.has_method("first_empty_slot"):
		pos = _chars.first_empty_slot()
	if _chars.has_method("show_character"):
		_chars.show_character(char_name, expr, pos)


# ── VN focus mode hook ──────────────────────────────────────────
# When a character is speaking (say / think), the locale's
# MoodCycler softens noise-y shader params (scanline, aberration,
# ASCII strength, oldfilm grain + judder) so dialogue text reads.
# narrate (no character) and scene end release the focus.
#
# Silently no-ops if the scene doesn't have a PostProcess /
# MoodCycler (e.g. a pure VN-only scene with no postprocess stack).
func _set_vn_focus(active: bool) -> void:
	var scene := get_tree().current_scene
	if scene == null:
		return
	var post := scene.get_node_or_null("PostProcess")
	if post != null and post.has_method("vn_focus_dialogue"):
		post.vn_focus_dialogue(active)
