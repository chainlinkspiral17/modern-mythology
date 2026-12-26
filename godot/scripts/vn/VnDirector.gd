# VnDirector.gd
# ════════════════════════════════════════════════════════════════
# The VN's camera direction — a 3D COMIC, not a film. Hard cuts
# between held frames; drift is the marked exception. Grammar and
# authoring rules live in lore/_VN_DIRECTION_PLAYBOOK.md.
#
# Owned by GameEngine. Drives the Background3D SubViewport camera:
#
#   apply_shot("establish")          cut to the locale wide
#   apply_shot("closeup jen")        cut to Marker3D shot_closeup_jen
#   apply_shot("insert register~")   cut to shot_insert_register, drifting
#   apply_panel("receipt_47")        overlay resources/vn/panels/receipt_47.json
#   apply_panel("off")               dismiss the panel
#   release()                        restore establish vantage, bars off
#
# Shots are Marker3D nodes authored IN the locale .tscn, named
# shot_<type>_<id>, group "vn_shot", optional metadata/fov.
# "establish" falls back to the Background3D camera preset when no
# shot_establish marker exists — so every existing locale supports
# [shot:establish] with zero markup. Unknown marker / panel id is a
# silent no-op: a script must never crash the reader.
# ════════════════════════════════════════════════════════════════
extends Node

## (2026-11-12) the close-up subject changed (GameEngine → CharLayer.set_featured)
signal featured_changed(key: String)

# Preload-by-path: HeroImage's class_name may miss the first editor
# scan after a pull; the explicit path always resolves.
const HeroImageScript := preload("res://scenes/games/estuary_3/HeroImage.gd")

const PANEL_DIR := "res://resources/vn/panels/"
const TITLE_PATCH := preload("res://scripts/vn/TitlePatch.gd")

# Letterbox bars — the comic's panel crop on closeup/insert.
const BAR_HEIGHT := 54.0       # px at 720p reference
const BAR_TWEEN  := 0.12       # fast — a cut, not a curtain

# Drift — slow push-in via FOV tighten, ~2%/sec, floored so a held
# shot never zooms into soup.
const DRIFT_RATE      := 0.02
const DRIFT_MIN_RATIO := 0.86

# Default FOV per shot type when the marker carries no metadata/fov.
const TYPE_FOV := {"closeup": 45.0, "insert": 35.0}
# MOVES, NOT ONLY CUTS (2026-11-05, the user: "Background is always
# cutting when other options may be better. Pans for nearby views, etc.").
# A frame NEAR the current one — a short way off and a moderate turn — is
# reached by moving the camera there (an eased pan / dolly, timed by how far
# it goes); a reverse shot, a jump across the room, and the first frame after
# a page turn stay cuts.
const MOVE_MAX_DIST := 3.2          # m between the two lenses
const MOVE_MAX_TURN := 0.95         # rad (~55°) between the two view axes
const MOVE_MIN_SECS := 0.55
const MOVE_MAX_SECS := 1.5
const CLOSEUP_PITCH_MIN := -0.07     # rad: a face frame looks level, a touch down at most
const CLOSEUP_PITCH_MAX := 0.035
const INSERT_CENTER := 0.36           # of the frame's height from the top: an insert's object, clear of the text

# ── Coverage rotation (2026-08-04, "directing the scenes") ──────
# A locale like louisiana_road appears in 37 scenes through ONE
# photograph: every [shot:establish] is the same frame. When a
# locale authors shot_establish_b / _c / _d markers, the director
# picks ONE per chapter (hash of the scene key) — a chapter holds
# its angle consistently, but across the volume the same road is
# seen from different setups. Zero scene-JSON edits; locales opt in
# simply by carrying the extra markers.
var scene_key: String = ""

var _bg3d: Node = null              # Background3D (SubViewportContainer)
# Which side of the room each speaker owns, for as long as this locale
# holds (2026-09-11). A closeup of a person almost never has a marker of
# its own — 561 such cues across 112 presets — so the room's GENERIC pair
# (shot_closeup_person + _b, authored by marker_author --closeup) is the
# face vocabulary. Hashing the character id onto that pair put two
# speakers on the same frame half the time; first-seen order gives them a
# side each and keeps it, which is the film rule, not a coin toss.
var _face_side: Dictionary = {}
# (pass 783) who the generic face pair was cut to in this room, by the
# author's own cues: {"person": speaker key, "person_b": speaker key}
var _face_owner: Dictionary = {}
var _bar_top: ColorRect = null
var _bar_bottom: ColorRect = null
var _panel_card: Control = null
var _overlay_parent: Control = null

# AN INSERT IS A GLANCE (2026-10-27, the Deck: "that insert never leaves
# the scene once it is shown"). A [shot:insert X] held until the author's
# next cue — ch12's Speak & Spell stayed the whole picture through closing
# the notebook, the drawer, the lights and the deposit slip. It now holds
# its own line and INSERT_HOLD - 1 more, longer while the lines keep naming
# it or an open panel shows the same thing (the notebook while its list is
# read), then the room comes back (consider_line).
const INSERT_HOLD := 3
var _insert_left: int = 0
## (pass 369) a resume's insert, with the lines of hold it has left (resume_shot)
var _resume_spec: String = ""
var _resume_left: int = 0
## (2026-11-12) whose close-up the camera holds ("" = the room, an insert,
## a picture): CharLayer features that figure (GameEngine hands it on).
var _featured: String = ""
var _insert_words: PackedStringArray = PackedStringArray()
var _panel_words: PackedStringArray = PackedStringArray()

var _drifting: bool = false
var _cam_settled: bool = false      # a frame has been shown in this locale (a move needs a "from")
var _painted_shot: bool = false     # one of Andy's paintings is on screen, not the built set
var _last_shot_type: String = ""     # the frame on screen: establish / closeup / insert / wide
var _move_tween: Tween = null
var _drift_floor: float = 50.0

# A [shot:] can land one line after a bg directive whose deferred
# load_location hasn't run yet — park it and retry a few frames.
var _pending_shot: String = ""
var _pending_frames: int = 0
# Who says the line being directed (GameEngine sets it before the line's
# directives; "" for narration). A generic face cue on a speaker's line
# cuts to the speaker's own frame when the room has one (2026-10-27).
var _line_speaker: String = ""
var _pending_speaker: String = ""
const PENDING_MAX_FRAMES := 60

# [stage:] and [mood:] race the deferred locale load the same way —
# park them in order and drain once the locale exists.
var _pending_ops: Array[Dictionary] = []
var _pending_op_frames: int = 0
const PENDING_OP_MAX_FRAMES := 120

# Letterbox bookkeeping for beats: _letterbox_on mirrors the bars'
# logical state; _lb_seq bumps on every _set_letterbox so a beat's
# delayed release can tell whether a later shot re-claimed the bars.
var _letterbox_on: bool = false
var _drift_rate: float = DRIFT_RATE
var _lb_seq: int = 0


func setup(overlay_parent: Control) -> void:
	_overlay_parent = overlay_parent
	_bar_top = _make_bar()
	_bar_top.set_anchors_preset(Control.PRESET_TOP_WIDE)
	_bar_bottom = _make_bar()
	_bar_bottom.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	overlay_parent.add_child(_bar_top)
	overlay_parent.add_child(_bar_bottom)


func _make_bar() -> ColorRect:
	var bar := ColorRect.new()
	bar.color = Color(0.0, 0.0, 0.0, 1.0)
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# Above the 3D bg + composition layers, below portraits/dialog
	# (which pin at GameEngine.UI_Z = 100).
	bar.z_index = 95
	bar.custom_minimum_size = Vector2(0, 0)
	bar.visible = false
	return bar


func set_bg3d(bg3d: Node) -> void:
	_bg3d = bg3d


# Called by GameEngine whenever the bg changes (new 3D preset or a
# 2D bg) — a page turn resets the direction state.
func on_locale_changed() -> void:
	_pending_shot = ""
	_pending_ops.clear()
	_drifting = false
	_cam_settled = false
	_last_shot_type = ""
	_kill_move()
	_face_side.clear()
	_face_owner.clear()
	_set_letterbox(false)
	_dismiss_panel()
	_panel_words = PackedStringArray()
	_insert_left = 0
	if _featured != "":
		_featured = ""
		featured_changed.emit("")
	# a new room: its pictures are new to the eye
	ArtMaskScript.focus_target = 0.0
	_art_used.clear()
	_art_return = {}
	_art_cooldown = 0
	_arrival_lines = 0
	_drift_rate = DRIFT_RATE
	_hold_reset()


func release() -> void:
	on_locale_changed()
	if _bg3d != null and is_instance_valid(_bg3d) and _bg3d.has_method("restore_preset_vantage"):
		_bg3d.restore_preset_vantage()


# ── Cast staging + mood ───────────────────────────────────────────
# [stage:john counter_post] → Background3D.stage_character("john",
# "counter_post"); [stage:john off] removes him. [mood:<name>] →
# the locale MoodCycler's style pack / mood by name (lighting +
# post-process as one look). Both park until the locale loads.

func apply_stage(spec: String) -> void:
	_pending_ops.append({"kind": "stage", "arg": spec.strip_edges().to_lower()})
	_pending_op_frames = 0
	_try_apply_ops()


func apply_mood(spec: String) -> void:
	_pending_ops.append({"kind": "mood", "arg": spec.strip_edges().to_lower()})
	_pending_op_frames = 0
	_try_apply_ops()


# ── Beats · [beat:x] · synchronized emphasis in one directive ─────
# The producer discipline at line level: a sting (with its haptic,
# free via SFXBank.RUMBLE_MAP), a camera breath (quick push or pull,
# easing home), and a letterbox pulse fire TOGETHER. Four house
# beats — a small vocabulary on purpose; a beat that appears twice a
# chapter stays an event.
#
#   still · a held hush — letterbox + the gentlest push, no sting
#   hit   · the hard beat — thud sting, sharp push-in
#   chill · the uncanny — cold sting, slow push, longest hold
#   lift  · wonder/relief — warm sting, a pull BACK (fov opens)
const BEATS := {
	"still": {"sting": "",                   "vol": 0.0,  "punch": 0.94, "hold": 1.8},
	"hit":   {"sting": "loss_thud",          "vol": 0.55, "punch": 0.88, "hold": 1.2},
	"chill": {"sting": "tier_crossing_close", "vol": 0.5, "punch": 0.93, "hold": 2.2},
	"lift":  {"sting": "interlude_earned",   "vol": 0.5,  "punch": 1.06, "hold": 1.6},
}


func apply_beat(spec: String) -> void:
	_pending_ops.append({"kind": "beat", "arg": spec.strip_edges().to_lower()})
	_pending_op_frames = 0
	_try_apply_ops()


func _do_beat(beat_name: String) -> bool:
	if not BEATS.has(beat_name):
		return false
	var b: Dictionary = BEATS[beat_name]
	var sting := String(b["sting"])
	if sting != "":
		SFXBank.play(sting, float(b["vol"]))
	var hold := float(b["hold"])
	# Letterbox pulse. If a shot already has the bars in, they stay —
	# the beat only borrows them, tracked by _lb_seq so a shot fired
	# during the hold cancels the stale release.
	var was_on := _letterbox_on
	_set_letterbox(true)
	var my_seq := _lb_seq
	if not was_on:
		var tw2 := create_tween()
		tw2.tween_interval(hold)
		tw2.tween_callback(func() -> void:
			if _lb_seq == my_seq:
				_set_letterbox(false))
	# Camera breath: quick punch (in, or OUT for lift), ease home.
	var cam: Camera3D = _bg3d.get_camera() if _bg3d.has_method("get_camera") else null
	if cam != null:
		_drifting = false
		var fov0 := cam.fov
		var tw := create_tween()
		tw.tween_property(cam, "fov", fov0 * float(b["punch"]), 0.12)\
			.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		tw.tween_property(cam, "fov", fov0, maxf(0.4, hold * 0.6))\
			.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	return true


func _try_apply_ops() -> void:
	if _pending_ops.is_empty():
		return
	if _bg3d == null or not is_instance_valid(_bg3d):
		_pending_ops.clear()
		return
	if not _locale_ready():
		_pending_op_frames += 1
		if _pending_op_frames > PENDING_OP_MAX_FRAMES:
			_pending_ops.clear()
		return
	for op: Dictionary in _pending_ops:
		var arg := String(op.get("arg", ""))
		if op.get("kind") == "beat":
			var bok := _do_beat(arg)
			print("[VnDirector] BEAT → %s%s" % [arg, "" if bok else " · MISS"])
		elif op.get("kind") == "stage":
			var parts := arg.split(" ", false)
			if parts.size() < 2:
				continue
			var ok := false
			if _bg3d.has_method("stage_character"):
				ok = bool(_bg3d.stage_character(String(parts[0]), String(parts[1])))
			print("[VnDirector] STAGE %s → %s%s" % [parts[0], parts[1], "" if ok else " · MISS"])
		else:
			var mc: Node = _bg3d.get_locale_mood_cycler() if _bg3d.has_method("get_locale_mood_cycler") else null
			var ok := false
			if mc != null and mc.has_method("apply_style_or_mood"):
				ok = bool(mc.apply_style_or_mood(arg))
			print("[VnDirector] MOOD → %s%s" % [arg, "" if ok else " · MISS"])
	_pending_ops.clear()


# ── Shots ─────────────────────────────────────────────────────────
func _rotation_marker() -> Node3D:
	if _bg3d == null or not _bg3d.has_method("find_shot_marker"):
		return null
	# Variant 0 is ALWAYS the locale's default view — the authored
	# shot_establish marker if present, else null meaning "the
	# Background3D preset vantage". Alternates extend the deck; they
	# never evict the original framing from rotation.
	# (2026-11-10) find_establish_marker: a preset in a second area of the
	# set never rotates through the first area's plain establishing frames
	var finder: String = "find_establish_marker" if _bg3d.has_method("find_establish_marker") else "find_shot_marker"
	var variants: Array = [_bg3d.call(finder, "shot_establish")]
	for suffix in ["b", "c", "d", "e"]:
		var m: Node3D = _bg3d.call(finder, "shot_establish_" + suffix)
		if m != null:
			variants.append(m)
	if variants.size() <= 1 or scene_key == "":
		return variants[0]
	var idx: int = posmod(scene_key.hash(), variants.size())
	return variants[idx]


func set_line_speaker(char_id: String) -> void:
	_line_speaker = _speaker_key(char_id)


# "Mr. Henderson" → mr_henderson, "chief miller" → chief_miller
static func _speaker_key(char_id: String) -> String:
	var raw: String = char_id.strip_edges().to_lower()
	var out: String = ""
	for i in raw.length():
		var c: String = raw[i]
		if (c >= "a" and c <= "z") or (c >= "0" and c <= "9"):
			out += c
		elif out != "" and not out.ends_with("_"):
			out += "_"
	return out.trim_suffix("_")


func apply_shot(spec: String) -> void:
	# an authored (or the hold's own) cut: the long-hold count starts over
	_hold_lines = 0
	_hold_away = false
	_hold_pushed = false
	_kill_push()
	_pending_shot = spec.strip_edges()
	_pending_speaker = _line_speaker
	_pending_frames = 0
	_try_apply_shot()


## A RESUME SEES WHAT PLAY SAW (pass 369, 2026-11-13). GameEngine's replay
## re-applied the last [shot:] however long ago it was cued. In play an
## insert is a glance (INSERT_HOLD lines, longer while the lines name it);
## a save loaded eight lines after vol 3 ch11's "[shot:insert pillow]"
## opened on the pillow — a white slab through the scene's hardest lines —
## where play had been back in the room for five. `texts_since`: the uncued
## lines played since the cue. The room if the hold has run out; else the
## insert, with what it has left.
func resume_shot(spec: String, texts_since: Array) -> void:
	var s: String = spec.strip_edges()
	if s.ends_with("~"):
		s = s.substr(0, s.length() - 1).strip_edges()
	if s.to_lower().begins_with("insert "):
		var left: int = insert_left_after(s, texts_since)
		if left <= 0:
			apply_shot("establish")
			return
		_resume_spec = s
		_resume_left = left
	apply_shot(spec)


## The lines of hold an insert has left after `texts_since` (0: the room is
## back) — _hold_or_leave_insert's count, without the camera.
static func insert_left_after(spec: String, texts_since: Array) -> int:
	var parts: PackedStringArray = spec.strip_edges().split(" ", false)
	if parts.size() < 2:
		return 0
	var words: PackedStringArray = _line_words(String(parts[1]).to_lower().replace("_", " "))
	var left: int = INSERT_HOLD
	for tv: Variant in texts_since:
		# a line is its text, or {text, kind} (GameEngine's replay, pass 383)
		var line: String = ""
		var kind: String = "narrate"
		if tv is Dictionary:
			var td: Dictionary = tv
			line = String(td.get("text", ""))
			kind = String(td.get("kind", "narrate"))
		else:
			line = String(tv)
		var named: bool = false
		for w: String in _line_words(line):
			if w in words:
				named = true
				break
		if named:
			left = INSERT_HOLD
			continue
		if kind == "say":
			return 0            # someone spoke: play went back to the room
		left -= 1
		if left <= 0:
			return 0
	return left


func _try_apply_shot() -> void:
	if _pending_shot == "":
		return
	if _bg3d == null or not is_instance_valid(_bg3d):
		_pending_shot = ""
		return
	var spec := _pending_shot
	var drift := spec.ends_with("~")
	if drift:
		spec = spec.substr(0, spec.length() - 1).strip_edges()
	var parts := spec.split(" ", false)
	if parts.is_empty():
		_pending_shot = ""
		return
	var shot_type := String(parts[0]).to_lower()
	var shot_id := String(parts[1]).to_lower() if parts.size() > 1 else ""
	var marker_name := "shot_" + shot_type + (("_" + shot_id) if shot_id != "" else "")

	# Locale still loading (deferred load_location) → retry next frame.
	if not _locale_ready():
		_pending_frames += 1
		if _pending_frames > PENDING_MAX_FRAMES:
			_pending_shot = ""
		return
	_pending_shot = ""
	_insert_left = INSERT_HOLD if shot_type == "insert" else 0
	if _resume_spec != "":
		if shot_type == "insert" and _resume_spec == spec and _resume_left > 0:
			_insert_left = _resume_left
		_resume_spec = ""
	# the close-up's subject: the named figure, or the speaker for the
	# generic face pair; every other cut features no one
	var was_featured: String = _featured
	if shot_type == "closeup":
		_featured = _pending_speaker if (shot_id == "person" or shot_id == "person_b" or shot_id == "") else shot_id
	else:
		_featured = ""
	if _featured != was_featured:
		featured_changed.emit(featured_key())
	_insert_words = _line_words(shot_id.replace("_", " ")) if shot_type == "insert" else PackedStringArray()
	_sync_panel_to_shot()

	var marker: Node3D = null
	if shot_type == "closeup" and (shot_id == "person" or shot_id == "person_b") and _pending_speaker != "":
		_face_owner[shot_id] = _pending_speaker
		# a named cue that borrowed this face before the author gave it to
		# someone else moves to the other one (vol 6 ch10: "closeup graciela"
		# at the window came before Diego's own `person`)
		var mine: int = 0 if shot_id == "person" else 1
		var other_id: String = "person_b" if shot_id == "person" else "person"
		for k_v in _face_side.keys():
			var k: String = String(k_v)
			if k != _pending_speaker and int(_face_side[k]) == mine:
				var o: String = String(_face_owner.get(other_id, ""))
				if o == "" or o == k:
					_face_side[k] = 1 - mine
	# The generic face pair on a line someone says: the speaker's own frame
	# first, when this room has one in this preset's area.
	if shot_type == "closeup" and (shot_id == "person" or shot_id == "person_b") \
			and _pending_speaker != "" and _bg3d.has_method("find_cast_closeup"):
		var own: Node3D = _bg3d.call("find_cast_closeup", _pending_speaker) as Node3D
		if own != null:
			_set_letterbox(true)
			_cut_to_marker(own, shot_type, drift)
			print("[VnDirector] CUT closeup → %s (the speaker's frame, for %s)%s"
				% [own.name, marker_name, " ~drift" if drift else ""])
			return
	if _bg3d.has_method("find_shot_marker"):
		marker = _bg3d.find_shot_marker(marker_name)

	if shot_type == "establish" and shot_id == "":
		# Coverage rotation: prefer this chapter's assigned variant
		# when the locale authors alternates.
		var rot := _rotation_marker()
		if rot != null:
			marker = rot

	if shot_type == "establish":
		_set_letterbox(false)
		if marker != null:
			_cut_to_marker(marker, shot_type, drift)
			print("[VnDirector] CUT establish → marker%s" % (" ~drift" if drift else ""))
		else:
			_return_to_wide(drift)
			print("[VnDirector] establish → preset vantage%s" % (" ~drift" if drift else ""))
		return

	# closeup / insert (and any future marker-backed type)
	if marker == null:
		# A WIDE with no marker must never fall into the punch-in —
		# the zoom fallback would cut TIGHTER for a cue that asks
		# for the opposite. The widest framing we always have is the
		# preset vantage.
		if shot_type == "wide":
			_return_to_wide(drift)
			_set_letterbox(true)
			print("[VnDirector] CUT wide (preset vantage, no %s)%s" % [marker_name, " ~drift" if drift else ""])
			return
		# ── No authored marker for this cue ────────────────────
		# The blind punch-in used to fire here, and it is the reason
		# whole chapters read as "mostly just solid color scenes"
		# (user, 2026-08-12): zooming fov 35 into the middle of the
		# establishing wide fills the frame with whatever flat
		# surface happens to be there. A repo-wide audit found 453
		# such cues across 79 presets.
		#
		# A director without the exact insert shoots a DIFFERENT
		# real detail rather than pushing the lens into a wall. So:
		# borrow a same-type marker from this locale, chosen
		# deterministically from the cue id so the same line always
		# frames the same object (consistency beats variety here).
		var subs: Array = []
		if _bg3d.has_method("shot_markers_of_type"):
			subs = _bg3d.call("shot_markers_of_type", shot_type)
		if subs.is_empty() and shot_type == "closeup" \
				and _bg3d.has_method("shot_markers_of_type"):
			# A closeup of an unstaged THING can borrow an insert.
			subs = _bg3d.call("shot_markers_of_type", "insert")
		if not subs.is_empty():
			var pick: Node3D = null
			if shot_type == "closeup":
				var faces: Array[Node3D] = []
				for s_v in subs:
					var s_n: Node3D = s_v as Node3D
					if s_n != null and String(s_n.name).begins_with("shot_closeup_person"):
						faces.append(s_n)
				if not faces.is_empty():
					faces.sort_custom(_by_name)
					if not _face_side.has(shot_id):
						# (pass 783) a face of the pair the author already gave
						# someone else here is theirs: vol 6 ch10's "closeup
						# graciela" borrowed Diego's own `person` frame, so the
						# two of them turned to one picture
						var idx: int = _face_side.size() % faces.size()
						for k in faces.size():
							var cand: int = (idx + k) % faces.size()
							var fid: String = String(faces[cand].name).trim_prefix("shot_closeup_").get_slice("__", 0)
							var owner: String = String(_face_owner.get(fid, ""))
							if owner == "" or owner == shot_id:
								idx = cand
								break
						_face_side[shot_id] = idx
					pick = faces[int(_face_side[shot_id])]
			if pick == null:
				pick = subs[abs(shot_id.hash()) % subs.size()] as Node3D
			if pick != null:
				_set_letterbox(true)
				_cut_to_marker(pick, shot_type, drift)
				print("[VnDirector] CUT %s → %s (substitute for %s)%s"
					% [shot_type, pick.name, marker_name,
					   " ~drift" if drift else ""])
				return
		# Nothing authored in this locale at all: hold the wide. An
		# honest establishing frame beats a zoom into a flat wall.
		_return_to_wide(drift)
		print("[VnDirector] %s has no marker pool → holding the wide (was %s)"
			% [shot_type, marker_name])
		return
	_set_letterbox(true)
	_cut_to_marker(marker, shot_type, drift)
	print("[VnDirector] CUT %s → %s%s" % [shot_type, marker_name, " ~drift" if drift else ""])


func _by_name(a: Node3D, b: Node3D) -> bool:
	return String(a.name) < String(b.name)


func _locale_ready() -> bool:
	if _bg3d.has_method("has_locale_loaded"):
		return _bg3d.has_locale_loaded()
	return true


# Marker-free comic punch-in: a tighter FOV on the establish
# vantage's axis, derived from the PRESET (not the live camera) so
# repeated shots never compound.
#
# RETIRED as a fallback 2026-08-12 — kept because it is the correct
# behavior for a locale that WANTS a lens-only push (a future
# `[shot:push]` cue), but a missing marker no longer routes here:
# zooming into the middle of a wide was manufacturing the flat
# single-color frames the user reported. See apply_shot().
func _punch_in(shot_type: String, drift: bool) -> bool:
	if not _bg3d.has_method("get_preset_vantage") or not _bg3d.has_method("get_camera"):
		return false
	var v: Dictionary = _bg3d.get_preset_vantage()
	if v.is_empty():
		return false
	var cam: Camera3D = _bg3d.get_camera()
	if cam == null:
		return false
	var rot: Vector3 = v["rotation"]
	# ZOOM, don't dolly. The old fallback moved the camera 1.2-1.8m
	# forward along the view — with no collision data that landed
	# INSIDE shelving in tight interiors (a screen-filling product
	# box where a scene should be). A lens push can never enter
	# geometry; locales that want true dollied framings author
	# closeup/insert markers.
	cam.position = v["origin"] as Vector3
	cam.rotation = rot
	cam.fov = 30.0 if shot_type == "closeup" else 24.0
	cam.make_current()
	_set_letterbox(true)
	_start_drift(drift)
	return true


func _cut_to_marker(marker: Node3D, shot_type: String, drift: bool) -> void:
	var cam: Camera3D = _bg3d.get_camera() if _bg3d.has_method("get_camera") else null
	if cam == null:
		return
	_kill_move()
	# (2026-12-25) a painted shot stands exactly where it was painted from: no
	# tilt, no levelling, and always a cut (Background3D.show_painted)
	if _bg3d.has_method("show_painted"):
		var was_painted: bool = _painted_shot
		_painted_shot = bool(_bg3d.call("show_painted", marker))
		if _painted_shot or was_painted:
			_cam_settled = false
		if _painted_shot:
			cam.global_transform = marker.global_transform
			cam.fov = float(marker.get_meta("fov", 50.0))
			cam.make_current()
			_move_or_cut(cam, cam.global_transform, cam.fov, cam.global_transform, cam.fov, drift, shot_type)
			return
	var from_tf: Transform3D = cam.global_transform
	var from_fov: float = cam.fov
	cam.global_transform = marker.global_transform
	if shot_type == "closeup":
		# EYE LEVEL (2026-10-27, the Deck: "the camera being below their
		# sightlines is also weird, it should be eye-level, looking them in
		# the face"): 153 of 449 face frames were authored 15° down at a
		# seated spot, so the floor climbed the frame behind a level face.
		# A face frame keeps its place and its yaw and looks level.
		var e: Vector3 = marker.global_transform.basis.get_euler()
		e.x = clampf(e.x, CLOSEUP_PITCH_MIN, CLOSEUP_PITCH_MAX)
		cam.global_transform = Transform3D(Basis.from_euler(e), marker.global_position)
	var fov := float(TYPE_FOV.get(shot_type, 50.0))
	if marker.has_meta("fov"):
		fov = float(marker.get_meta("fov"))
	if shot_type == "insert":
		# ABOVE THE TEXT (2026-10-28): every insert marker is aimed at its
		# object's centre (marker_aim_audit holds it there), and the reading
		# box owns the lower ~31 % of the screen: a camera on a tripod sat
		# under the words. Tilt down so the object's centre rises to
		# INSERT_CENTER of the frame from the top, the middle of the clear
		# picture.
		var lift: float = atan(tan(deg_to_rad(fov) * 0.5) * (1.0 - 2.0 * INSERT_CENTER))
		var tb: Basis = cam.global_transform.basis * Basis(Vector3.RIGHT, -lift)
		cam.global_transform = Transform3D(tb, cam.global_position)
	cam.fov = fov
	cam.make_current()
	_move_or_cut(cam, from_tf, from_fov, cam.global_transform, fov, drift, shot_type)


# Reach a frame by moving when it is near the one on screen, else cut.
# The camera already holds the target; when moving, it is set back to where
# it was and eased across.
func _move_or_cut(cam: Camera3D, from_tf: Transform3D, from_fov: float,
		to_tf: Transform3D, to_fov: float, drift: bool, shot_type: String) -> void:
	# Face to face stays a CUT: two speakers' frames at one table are often
	# under a metre apart, and a swing between them on every line reads as
	# seasick, not as coverage (shot / reverse-shot is a cut in any film).
	var faces: bool = shot_type == "closeup" and _last_shot_type == "closeup"
	var near: bool = _cam_settled and not faces and _is_near(from_tf, to_tf)
	_cam_settled = true
	_last_shot_type = shot_type
	if not near:
		_start_drift(drift)
		return
	var dist: float = from_tf.origin.distance_to(to_tf.origin)
	var turn: float = (-from_tf.basis.z).angle_to(-to_tf.basis.z)
	if dist < 0.05 and turn < 0.02:
		_start_drift(drift)          # the frame on screen, cued again: nothing to move
		return
	var secs: float = clampf(MOVE_MIN_SECS + dist * 0.22 + turn * 0.6, MOVE_MIN_SECS, MOVE_MAX_SECS)
	print("[VnDirector] MOVE %.1f m · %.0f° · %.2fs" % [dist, rad_to_deg(turn), secs])
	var q0: Quaternion = from_tf.basis.get_rotation_quaternion()
	var q1: Quaternion = to_tf.basis.get_rotation_quaternion()
	_drifting = false
	cam.global_transform = from_tf
	cam.fov = from_fov
	_move_tween = create_tween()
	_move_tween.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_move_tween.tween_method(func(t: float) -> void:
		if not is_instance_valid(cam):
			return
		cam.global_transform = Transform3D(Basis(q0.slerp(q1, t)), from_tf.origin.lerp(to_tf.origin, t))
		cam.fov = lerpf(from_fov, to_fov, t), 0.0, 1.0, secs)
	_move_tween.finished.connect(func() -> void:
		_start_drift(drift))


func _is_near(a: Transform3D, b: Transform3D) -> bool:
	if a.origin.distance_to(b.origin) > MOVE_MAX_DIST:
		return false
	return (-a.basis.z).angle_to(-b.basis.z) <= MOVE_MAX_TURN


func _kill_move() -> void:
	if _move_tween != null and _move_tween.is_valid():
		_move_tween.kill()
	_move_tween = null


# Back to the room's own wide: a move when it is near, else the preset's
# restore (which also restarts a preset's camera track).
func _return_to_wide(drift: bool) -> void:
	var cam: Camera3D = _bg3d.get_camera() if _bg3d.has_method("get_camera") else null
	_kill_move()
	if cam != null and _cam_settled and not _painted_shot and _bg3d.has_method("preset_vantage_transform") \
			and not bool(_bg3d.call("preset_has_track")):
		var to_tf: Transform3D = _bg3d.call("preset_vantage_transform")
		var to_fov: float = float(_bg3d.call("preset_vantage_fov"))
		if _is_near(cam.global_transform, to_tf):
			_move_or_cut(cam, cam.global_transform, cam.fov, to_tf, to_fov, drift, "establish")
			return
	if _bg3d.has_method("restore_preset_vantage"):
		_bg3d.restore_preset_vantage()
	_cam_settled = true
	_last_shot_type = "establish"
	_start_drift(drift)


func _start_drift(drift: bool) -> void:
	_drifting = drift
	_drift_rate = DRIFT_RATE
	if drift:
		var cam: Camera3D = _bg3d.get_camera() if _bg3d != null and _bg3d.has_method("get_camera") else null
		if cam != null:
			_drift_floor = cam.fov * DRIFT_MIN_RATIO


## THE LOOK SEES THE PICTURE (2026-12-18, the Deck: "pictures not being
## visible"). A picture's frame is cut square to it from up to 3.2 m off, and
## whatever stands in that air is in the shot: Elicia's floor lamp's two shades
## and a box stood across both of her bedroom posters. While the camera holds
## the picture, its near plane sits just short of it, so nothing between the
## lens and the wall is drawn; any move off that pose puts the near plane back.
var _base_near: float = -1.0
var _art_near_eye: Vector3 = Vector3.INF


func _art_near_on(cam: Camera3D, p: Dictionary) -> void:
	var quad: MeshInstance3D = p.get("quad", null)
	if cam == null or quad == null or not is_instance_valid(quad):
		return
	if _base_near < 0.0:
		_base_near = cam.near
	var size: Vector2 = p.get("size", Vector2.ONE)
	var dist: float = cam.global_position.distance_to(quad.global_position)
	# the picture's nearest corner, seen a little off square, and a margin for
	# its frame, its pins and the stand-in's lip
	var reach: float = maxf(size.x, size.y) * 0.5 * sin(absf(ART_YAW) + absf(ART_PITCH) + 0.05)
	cam.near = maxf(_base_near, dist - reach - 0.18)
	_art_near_eye = cam.global_position


func _art_near_off(cam: Camera3D) -> void:
	_art_near_eye = Vector3.INF
	if cam != null and is_instance_valid(cam) and _base_near >= 0.0:
		cam.near = _base_near


func _process(delta: float) -> void:
	if _art_near_eye != Vector3.INF:
		var acam: Camera3D = _art_cam()
		if acam == null or acam.global_position.distance_to(_art_near_eye) > 0.02:
			_art_near_off(acam)        # the camera has left the picture
	if _pending_shot != "":
		_try_apply_shot()
	if not _pending_ops.is_empty():
		_try_apply_ops()
	if not _drifting:
		return
	if _bg3d == null or not is_instance_valid(_bg3d) or not _bg3d.has_method("get_camera"):
		_drifting = false
		return
	var cam: Camera3D = _bg3d.get_camera()
	if cam == null:
		_drifting = false
		return
	cam.fov = maxf(_drift_floor, cam.fov * (1.0 - _drift_rate * delta))


# ── Letterbox ─────────────────────────────────────────────────────
func _set_letterbox(on: bool) -> void:
	if _bar_top == null:
		return
	_letterbox_on = on
	_lb_seq += 1
	var h := BAR_HEIGHT if on else 0.0
	_bar_top.visible = true
	_bar_bottom.visible = true
	var tw := create_tween().set_parallel(true)
	tw.tween_property(_bar_top, "offset_bottom", h, BAR_TWEEN)
	tw.tween_property(_bar_bottom, "offset_top", -h, BAR_TWEEN)
	if not on:
		tw.chain().tween_callback(func() -> void:
			_bar_top.visible = false
			_bar_bottom.visible = false)


# ── Panels ────────────────────────────────────────────────────────
func apply_panel(id: String) -> void:
	id = id.strip_edges().to_lower()
	if id == "off" or id == "":
		_dismiss_panel()
		_panel_words = PackedStringArray()
		return
	_panel_words = _line_words(id.replace("_", " "))
	_dismiss_panel()
	# (2026-10-27, the Deck: "are we still using these old temp inserts and
	# not the new generated art from the hero tool?") a panel whose subject
	# has a hero-tool picture installed in the set (vol6_rick_notebook →
	# cosmic_comics_interior_rick_notebook.png on the desk) is not drawn: the
	# [shot:insert …] on the same line shows the real picture in the room.
	if _hero_art_for_panel(id) != "":
		return
	var card := _build_panel_card(id)
	if card == null:
		return
	_panel_card = card
	_overlay_parent.add_child(card)


const HERO_ART_DIR := "res://assets/art/hero/"
var _hero_art_files: PackedStringArray = PackedStringArray()


## The installed hero-art picture standing for panel `id` ("" when none):
## the id without its volume prefix is the picture's tail
## (vol6_rick_notebook → *_rick_notebook.png).
func _hero_art_for_panel(id: String) -> String:
	var key: String = id
	var rx := RegEx.create_from_string("^vol\\d+_")
	key = rx.sub(key, "", false)
	if key.length() < 4:
		return ""
	if _hero_art_files.is_empty():
		var d: DirAccess = DirAccess.open(HERO_ART_DIR)
		if d == null:
			return ""
		_hero_art_files = d.get_files()
	for f0: String in _hero_art_files:
		# an exported build lists the imported copies (x.png.import / .remap)
		var f: String = f0.trim_suffix(".import").trim_suffix(".remap")
		var base: String = f.get_basename()
		if (f.ends_with(".png") or f.ends_with(".jpg")) and (base == key or base.ends_with("_" + key)):
			return HERO_ART_DIR + f
	return ""


## A PANEL STEPS ASIDE FOR ANOTHER OBJECT'S CLOSE-UP (pass 456). An open
## panel sits top-centre, where an insert's subject is framed: vol 6 ch12
## reads Rick's list under his notebook's panel, and the Speak & Spell
## line's close-up played behind the picture. The card hides while an insert
## shows something the panel does not name, and returns with the room.
func _sync_panel_to_shot() -> void:
	if _panel_card == null or not is_instance_valid(_panel_card):
		return
	var other: bool = not _insert_words.is_empty()
	for w: String in _insert_words:
		if w in _panel_words:
			other = false
			break
	_panel_card.visible = not other


func _dismiss_panel() -> void:
	if _panel_card != null and is_instance_valid(_panel_card):
		_panel_card.queue_free()
	_panel_card = null


## (pass 398) The installed hero-art picture a panel's JSON names with
## `"art": "<roster key>"` ("" when it names none or none is installed).
func _panel_art_picture(json_path: String) -> String:
	if not FileAccess.file_exists(json_path):
		return ""
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(json_path))
	if typeof(parsed) != TYPE_DICTIONARY:
		return ""
	var spec: Dictionary = parsed
	var key: String = String(spec.get("art", ""))
	if key == "":
		return ""
	if _hero_art_files.is_empty():
		var d: DirAccess = DirAccess.open(HERO_ART_DIR)
		if d == null:
			return ""
		_hero_art_files = d.get_files()
	for f0: String in _hero_art_files:
		var f: String = f0.trim_suffix(".import").trim_suffix(".remap")
		if (f.ends_with(".png") or f.ends_with(".jpg")) and f.get_basename() == key:
			return HERO_ART_DIR + f
	return ""


func _build_panel_card(id: String) -> Control:
	var card := PanelContainer.new()
	var st := StyleBoxFlat.new()
	st.bg_color = Color(0.055, 0.05, 0.045, 0.97)
	st.border_color = Color(0.83, 0.79, 0.69, 0.9)
	st.set_border_width_all(2)
	st.content_margin_left = 10
	st.content_margin_right = 10
	st.content_margin_top = 10
	st.content_margin_bottom = 10
	card.add_theme_stylebox_override("panel", st)
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE

	var path := PANEL_DIR + id + ".json"
	var hero = HeroImageScript.new()
	var content: Control = null
	# (2026-10-27) the hero tool's picture of the panel's thing (roster
	# scene2d `panel_<id>`, installed at assets/cg/panel_<id>.jpg) replaces
	# the old pixel document when it is there
	var pic_path: String = "res://assets/cg/panel_%s.jpg" % id
	# (pass 398) or the hero-art picture the panel names (`"art": <key>`):
	# a thing the text describes where the camera cannot see it — Jesse's
	# corridor map is "in his glove compartment" (vol 6 ch14), and the
	# picture made for it when it lay on the dash shows here instead
	if not ResourceLoader.exists(pic_path):
		var art_pic: String = _panel_art_picture(path)
		if art_pic != "":
			pic_path = art_pic
	if ResourceLoader.exists(pic_path):
		var tex: Texture2D = TITLE_PATCH.texture(pic_path)
		if tex == null:
			tex = load(pic_path) as Texture2D
		var pr := TextureRect.new()
		pr.texture = tex
		pr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		pr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		var aspect: float = float(tex.get_width()) / maxf(1.0, float(tex.get_height())) if tex != null else 1.33
		pr.custom_minimum_size = Vector2(minf(560.0, 320.0 * aspect), minf(320.0, 560.0 / maxf(aspect, 0.01)))
		content = pr
	elif FileAccess.file_exists(path) and hero.load_from(path):
		var texr := TextureRect.new()
		# Integer-ish upscale of the pixel doc. Height cap 300 keeps
		# the card INSIDE the upper field — the dialogue text zone
		# starts around y≈390 (box is ~46% of a 720 viewport) and the
		# old 420 cap was landing the card right on top of the prose.
		var scale_i: int = maxi(1, mini(int(700.0 / maxf(1.0, float(hero.w))), int(300.0 / maxf(1.0, float(hero.h)))))
		var target := Vector2i(hero.w * scale_i, hero.h * scale_i)
		texr.texture = hero.texture(target)
		texr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		texr.custom_minimum_size = Vector2(target)
		texr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		content = texr
	else:
		# Fallback discipline: bordered text card with the id, so a
		# missing panel asset reads as a note, not a crash.
		var lbl := Label.new()
		lbl.text = id.replace("_", " ").to_upper()
		lbl.add_theme_font_size_override("font_size", 20)
		lbl.add_theme_color_override("font_color", Color(0.83, 0.79, 0.69))
		lbl.custom_minimum_size = Vector2(360, 80)
		lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		content = lbl
	card.add_child(content)
	# Center in the upper field — and STAY there. The dialogue text
	# zone begins ≈y390 (the box is ~46% of a 720 viewport), so the
	# band ends at 370. And the card sits BELOW the dialogue z
	# (UI_Z=100): if they ever do touch, the prose reads over the
	# image, never the reverse (user report 2026-07: "image over
	# text" — the old band reached 480 at z 101).
	var holder := CenterContainer.new()
	holder.set_anchors_preset(Control.PRESET_TOP_WIDE)
	holder.offset_top = 36.0
	holder.offset_bottom = 370.0
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.z_index = 99
	holder.add_child(card)
	# Arrive like a document laid on the table, not a popup.
	card.modulate.a = 0.0
	var tw := card.create_tween()
	tw.tween_property(card, "modulate:a", 1.0, 0.25)\
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	return holder


# ════════════════════════════════════════════════════════════════
# THE ART IN THE ROOM (2026-10-14). The user: "the visual novel
# director needs to feature it but subtly. Building out quiet moments
# of stillness using the game mechanics would be preferable."
#
# Every picture HeroArt laid in the room (HeroArt.placements()) can be
# shot without a marker: the camera stands off the picture's face at the
# distance that fills ART_FILL of the frame, a few degrees off square
# (a photograph of a thing, not a scan), and drifts in slowly.
#
#   · NOTICING — a narration line with no [shot:] of its own that NAMES
#     a picture in the room by its object word ("the calendar", "the
#     photograph", "the mural") holds on that picture for the line, then
#     the next line returns the frame it left. Once per picture per room
#     visit; ART_COOLDOWN lines between; never on dialogue. Subtle by
#     construction: the prose already pointed there.
#   · STILLNESS — the player's own quiet moment (GameEngine: J / pad Y):
#     enter_stillness() frames the room's close-up pieces (`inspect`)
#     one at a time, nearest first; step_stillness(±1) browses;
#     exit_stillness() returns the frame. The text, the HUD and the music
#     are GameEngine's and AudioMgr's.
# ════════════════════════════════════════════════════════════════
const HeroArtScript := preload("res://scripts/vn/HeroArt.gd")
const ArtMaskScript := preload("res://scripts/vn/ArtMask.gd")
const ART_FOV := 30.0
const ART_FILL := 0.64            # of the frame's height (or width, whichever binds)
# With the text up (a noticing shot), the dialogue box owns the lower ~44 %
# of the screen: the picture is framed smaller and its centre sits at
# ART_TEXT_CENTER of the screen's height from the top, clear of the box.
const ART_FILL_TEXT := 0.40
const ART_TEXT_CENTER := 0.33
const ART_MIN_DIST := 0.30
const ART_MAX_DIST := 3.2
## (pass 742) a picture wider than this is not a thing to look AT: the
## NexCorp lot's 52 m privacy screen was noticed on "a chain-link fence with
## green privacy screen" and the camera, held to ART_MAX_DIST, framed sky
## over a sliver of it (vol6 prelude n87). A wall-length mural still frames.
const ART_MAX_SPAN := 12.0
const ART_YAW := 0.10             # rad off square, toward the room's side
const ART_PITCH := -0.04          # rad: a touch from above, as eyes meet a wall
const ART_DRIFT := 0.008          # slower than a cue's drift: the stillness push
const ART_COOLDOWN := 4          # (2026-11-09: 6 — "not highlighting the art enough")
var _art_used: Dictionary = {}
var _art_return: Dictionary = {}  # the frame an art shot left, to return to
var _art_cooldown: int = 0
## (2026-11-09) THE ARRIVAL GLANCE: a new room's most important picture
## (`inspect`), if the establishing frame holds it — in frame, facing the
## camera, big enough to read, nothing solid between — is noticed once, on
## the second narration line, for that line. Lines since the room changed;
## -1 once the window (ARRIVAL_WINDOW lines) has passed.
const ARRIVAL_FROM := 2
const ARRIVAL_WINDOW := 4
const ARRIVAL_MIN_H := 0.06       # of the frame's height
var _arrival_lines: int = -1
var _still_list: Array = []
var _still_i: int = 0
var _still_return: Dictionary = {}  # the exact frame stillness was entered from


## Where the camera stands to frame picture `p` (a HeroArt placement).
func _art_pose(p: Dictionary, cam: Camera3D, with_text: bool = false) -> Transform3D:
	var quad: MeshInstance3D = p["quad"]
	var xf: Transform3D = quad.global_transform
	var center: Vector3 = xf.origin
	var normal: Vector3 = xf.basis.z.normalized()
	var size: Vector2 = p.get("size", Vector2.ONE)
	var aspect: float = 16.0 / 9.0
	var vp: Viewport = cam.get_viewport()
	if vp != null and vp.get_visible_rect().size.y > 0.0:
		aspect = vp.get_visible_rect().size.x / vp.get_visible_rect().size.y
	var half_v: float = tan(deg_to_rad(ART_FOV) * 0.5)
	var fill: float = ART_FILL_TEXT if with_text else ART_FILL
	var dist_h: float = (size.y / fill) * 0.5 / half_v
	var dist_w: float = (size.x / fill) * 0.5 / (half_v * aspect)
	var dist: float = clampf(maxf(dist_h, dist_w), ART_MIN_DIST, ART_MAX_DIST)
	# off square toward where the room's camera already is (its side of the
	# picture), a touch from above
	var side: float = 1.0
	var right: Vector3 = Vector3.UP.cross(normal).normalized()
	if right.length() < 0.5:
		right = Vector3.RIGHT
	if (cam.global_position - center).dot(right) < 0.0:
		side = -1.0
	var dir: Vector3 = normal.rotated(Vector3.UP, ART_YAW * side)
	dir = dir.rotated(right, ART_PITCH)
	var eye: Vector3 = center + dir.normalized() * dist
	var up: Vector3 = Vector3.UP if absf(normal.dot(Vector3.UP)) < 0.95 else Vector3.FORWARD
	var target: Vector3 = center
	if with_text:
		# aim below the picture so it rides high in the frame, over the box
		var frame_h: float = 2.0 * dist * half_v
		var wall_up: Vector3 = (up - normal * up.dot(normal)).normalized()
		target = center - wall_up * frame_h * (0.5 - ART_TEXT_CENTER)
	return Transform3D(Basis.looking_at(target - eye, up), eye)


func _art_cam() -> Camera3D:
	if _bg3d == null or not is_instance_valid(_bg3d) or not _bg3d.has_method("get_camera"):
		return null
	return _bg3d.get_camera()


func _save_frame(cam: Camera3D) -> Dictionary:
	return {"xf": cam.global_transform, "fov": cam.fov, "lb": _letterbox_on,
		"drift": _drifting, "rate": _drift_rate}


func _restore_frame(saved: Dictionary) -> void:
	ArtMaskScript.focus_target = 0.0
	var cam: Camera3D = _art_cam()
	_art_near_off(cam)
	if cam == null or saved.is_empty():
		return
	cam.global_transform = saved["xf"]
	cam.fov = float(saved["fov"])
	_set_letterbox(bool(saved["lb"]))
	_drifting = bool(saved["drift"])
	_drift_rate = float(saved["rate"])


## Cut to picture `p`, drifting slowly in. `with_text`: the dialogue box
## is up (a noticing shot) — frame the picture high and clear of it.
func cut_to_art(p: Dictionary, with_text: bool = false) -> bool:
	var cam: Camera3D = _art_cam()
	if cam == null:
		return false
	cam.global_transform = _art_pose(p, cam, with_text)
	cam.fov = ART_FOV
	_art_near_on(cam, p)
	cam.make_current()
	# (2026-11-09) the picture in focus: fully clear, the room steps back
	ArtMaskScript.focus_target = 1.0
	_set_letterbox(true)
	_drifting = true
	_drift_rate = ART_DRIFT
	_drift_floor = ART_FOV * DRIFT_MIN_RATIO
	return true


static func _line_words(text: String) -> PackedStringArray:
	var out := PackedStringArray()
	var clean: String = text.to_lower()
	for ch: String in [",", ".", ";", ":", "!", "?", "\"", "'s", "—", "(", ")", "[", "]"]:
		clean = clean.replace(ch, " ")
	for w: String in clean.split(" ", false):
		var ww: String = w.strip_edges()
		if ww.ends_with("s") and not ww.ends_with("ss"):
			ww = ww.substr(0, ww.length() - 1)
		if ww != "":
			out.append(ww)
	return out


## (2026-10-28) true while the camera holds on a THING — an insert, or a
## picture the line noticed. The Deck: "shots aren't focusing on what the
## text is describing"; a portrait card stood over the object the insert was
## cut to show (vol 5 ch16: the recording camera behind a portrait). GameEngine
## asks after each line and the portraits step back while it holds.
func featured_key() -> String:
	if insert_showing():
		return ""
	return _featured


func insert_showing() -> bool:
	# (pass 380) an insert cut still waiting on the set to load is an insert
	# too: the first line under a new background asked before the cut
	# landed, was told "no", and the portraits stood at full strength over
	# the object the line cut to (vol 5 ch18: the crow on the traffic light,
	# behind Natalie)
	return _insert_left > 0 or not _art_return.is_empty() \
		or _pending_shot.to_lower().begins_with("insert")


## Every text line passes here before it shows (GameEngine). `cued`: the
## line carried its own [shot:] (the author's frame wins).
func consider_line(text: String, kind: String, cued: bool, speaker: String = "") -> void:
	_hold_line(kind, speaker, cued)
	if kind == "say" and not cued and speaker != "":
		_speaker_turn(speaker)
	elif kind == "narrate" and not cued:
		# (pass 790) a narration line that OPENS on a figure — "Nicola went very
		# still.", "Bill looks up." — is that figure's beat: from one face, the
		# camera turns to theirs (the same rules as a reply: their frame in
		# this room, or the face the author gave them here; never from a wide)
		var subj: String = _narration_subject(text)
		if subj != "":
			_speaker_turn(subj)
	if _insert_left > 0 and not cued:
		_hold_or_leave_insert(text, kind)
	if not _art_return.is_empty():
		if not cued:
			_restore_frame(_art_return)
		_art_return = {}
		ArtMaskScript.focus_target = 0.0
	if _art_cooldown > 0:
		_art_cooldown -= 1
	if _arrival_lines >= 0:
		_arrival_lines += 1
		if _arrival_lines > ARRIVAL_WINDOW:
			_arrival_lines = -1
	if cued or kind != "narrate" or _art_cooldown > 0 or not _still_list.is_empty():
		return
	# (pass 750) A HELD INSERT IS NOT STOLEN. vol 6 ch23_sunday n100 cuts to
	# Anita's phone on the yard table for "The picture, at four eleven, is
	# taken by Maya"; n101 "The picture is, by Maya's framing, slightly
	# off-center" named the porch's framed print and the camera left the
	# phone for a picture on the wall. While the author's insert still
	# holds, the line is about it.
	if _insert_left > 0:
		return
	var words: PackedStringArray = _line_words(text)
	if words.is_empty():
		return
	var best: Dictionary = {}
	for pv: Variant in HeroArtScript.placements():
		var p: Dictionary = pv
		var slug: String = String(p.get("slug", ""))
		if _art_used.has(slug) or not _framable(p):
			continue
		var pw: PackedStringArray = p.get("words", PackedStringArray())
		var hit: bool = false
		for w: String in pw:
			if w in words:
				hit = true
				break
		if not hit:
			continue
		if best.is_empty() or (bool(p.get("inspect", false)) and not bool(best.get("inspect", false))):
			best = p
	var cam: Camera3D = _art_cam()
	if cam == null:
		return
	var why: String = "the line names it"
	if best.is_empty():
		if _arrival_lines < ARRIVAL_FROM:
			return
		best = _glance_target(cam)
		if best.is_empty():
			return
		why = "the arrival glance: the room's piece, in the establishing frame"
		_arrival_lines = -1
	_art_return = _save_frame(cam)
	if cut_to_art(best, true):
		_art_used[String(best["slug"])] = true
		_art_cooldown = ART_COOLDOWN
		print("[VnDirector] NOTICE → %s (%s)" % [best["slug"], why])
	else:
		_art_return = {}


static func _framable(p: Dictionary) -> bool:
	var sz: Vector2 = p.get("size", Vector2.ONE)
	return maxf(sz.x, sz.y) <= ART_MAX_SPAN


## The room's `inspect` picture the current frame holds readably, or {}.
func _glance_target(cam: Camera3D) -> Dictionary:
	var vp: Viewport = cam.get_viewport()
	if vp == null:
		return {}
	var vsz: Vector2 = vp.get_visible_rect().size
	if vsz.y <= 0.0:
		return {}
	var eye: Vector3 = cam.global_position
	for pv: Variant in HeroArtScript.placements():
		var p: Dictionary = pv
		if not bool(p.get("inspect", false)) or _art_used.has(String(p.get("slug", ""))) or not _framable(p):
			continue
		var quad: MeshInstance3D = p.get("quad") as MeshInstance3D
		if quad == null:
			continue
		var c: Vector3 = quad.global_position
		if cam.is_position_behind(c) or not cam.is_position_in_frustum(c):
			continue
		var to_eye: Vector3 = eye - c
		if quad.global_transform.basis.z.normalized().dot(to_eye.normalized()) < 0.35:
			continue
		var sz: Vector2 = p.get("size", Vector2.ONE)
		var up: Vector3 = quad.global_transform.basis.y.normalized() * sz.y * 0.5
		var h: float = absf(cam.unproject_position(c + up).y - cam.unproject_position(c - up).y) / vsz.y
		if h < ARRIVAL_MIN_H:
			continue
		if _line_blocked(quad, eye, c):
			continue
		return p
	return {}


## Something solid between the eye and the picture: any visible mesh of the
## set whose box the sight line crosses (short of the picture's own wall).
## Boxes over-reach, so this errs toward "blocked" — a glance is skipped, never
## taken through a wall.
func _line_blocked(quad: MeshInstance3D, eye: Vector3, c: Vector3) -> bool:
	var root: Node = quad.get_parent()
	if root == null:
		return false
	var dir: Vector3 = c - eye
	var dist: float = dir.length()
	if dist < 0.05:
		return false
	var to: Vector3 = eye + dir * ((dist - 0.15) / dist)
	for n: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi == null or mi == quad or not mi.is_visible_in_tree() or mi.mesh == null:
			continue
		if String(mi.name).begins_with("HeroArt_") or String(mi.name) == "ArtMaskTwin":
			continue
		var box: AABB = mi.global_transform * mi.get_aabb()
		if box.has_point(eye):
			continue          # a shell the camera stands inside (a room-sized mesh)
		if box.intersects_segment(eye, to):
			return true
	return false


# ── THE SPEAKER TURNS (2026-12-19, pass 782) ──────────────────────
# A cue is written for the line it sits on; the reply rarely carries one.
# The camera held Wagner's face through Faust's answers (vol 1 ch3), Kai's
# through Finn's in the truck (vol 7 ch5): a read of the scenes found 927
# uncued lines spoken while the camera held SOMEONE ELSE's named closeup.
# When the camera is on a closeup of a named figure and another figure
# speaks a line with no [shot:] of its own, the camera turns to the
# speaker IF this room has that speaker's own face frame (the same lookup
# as the generic face pair, find_cast_closeup). No frame for them → hold
# (a reaction shot is still a shot). A voice on the phone, a text or a
# letter (GameEngine passes no speaker for "via" lines) is not in the room
# and never turns the camera.
var _subject_rx: RegEx = null


## The figure a narration line opens on: its first word, capitalised, with a
## possessive dropped ("Nicola's hand …" → nicola). "" for anything else; the
## caller's face-frame lookup turns away every word that is not a figure here.
func _narration_subject(text: String) -> String:
	if _subject_rx == null:
		_subject_rx = RegEx.create_from_string("^[^A-Za-z]*([A-Z][a-z]+)(?:'s)?\\b")
	var plain: String = text.strip_edges()
	while plain.begins_with("["):
		var close: int = plain.find("]")
		if close < 0:
			break
		plain = plain.substr(close + 1).strip_edges()
	var m: RegExMatch = _subject_rx.search(plain)
	return m.get_string(1).to_lower() if m != null else ""


func _speaker_turn(speaker: String) -> void:
	if _last_shot_type != "closeup" or _featured == "" or _pending_shot != "" or insert_showing():
		return
	var key: String = _speaker_key(speaker)
	if key == "" or key == _featured or key.begins_with(_featured + "_") or _featured.begins_with(key + "_"):
		return
	if _bg3d == null or not is_instance_valid(_bg3d) or not _bg3d.has_method("find_cast_closeup"):
		return
	var m: Node3D = _bg3d.call("find_cast_closeup", key) as Node3D
	if m != null:
		print("[VnDirector] TURN → closeup %s (the camera held %s)" % [key, _featured])
		apply_shot("closeup " + key)
		return
	# (pass 783) no frame of their own in this room: the face of the pair the
	# author already cut them to here — a named cue that borrowed a face
	# (_face_side), or the generic person / person_b a cue on their line used.
	# Never a guess: a speaker the scene has not yet faced holds.
	if _face_side.has(key):
		print("[VnDirector] TURN → closeup %s (their borrowed face; the camera held %s)" % [key, _featured])
		apply_shot("closeup " + key)
		return
	for gid: String in ["person", "person_b"]:
		if String(_face_owner.get(gid, "")) == key:
			print("[VnDirector] TURN → closeup %s (%s's face here; the camera held %s)" % [gid, key, _featured])
			set_line_speaker(speaker)
			apply_shot("closeup " + gid)
			return


# ── THE LONG HOLD (2026-11-06, pass 300) ─────────────────────────
# A floor under the hand-placed cues: 98 chapters of vols 1–4 play on a
# 3D set (a painting bg_places swaps for one) and held one frame for 12 to
# 62 lines, because their cues were written for paintings. After HOLD_LINES
# on one frame, at the next turn in the text (a new speaker, or narration
# after talk) the director eases on — only to frames already read by eye:
#  • on a closeup that has run long → back to the room's wide;
#  • on the wide → the room's other establishing frame (establish_b /
#    establish, the pass 293–294 scans read every one) — a move when near,
#    a cut when not — and back to the wide the next time;
#  • a room with no second wide → a slow lens push (fov × HOLD_PUSH over
#    HOLD_PUSH_SECS; a zoom can never enter geometry), and out again.
# An authored [shot:] always resets the count: the author's cut wins.
const HOLD_LINES := 8
const HOLD_PUSH := 0.86
const HOLD_PUSH_SECS := 4.0
var _hold_lines: int = 0
var _hold_speaker: String = ""
var _hold_kind: String = ""
var _hold_away: bool = false        # on the room's other wide
var _hold_pushed: bool = false      # the lens pushed in (no other wide)
var _hold_fov0: float = 50.0        # the fov the push started from
var _hold_tween: Tween = null


func _hold_reset() -> void:
	_hold_lines = 0
	_hold_speaker = ""
	_hold_kind = ""
	_hold_away = false
	_hold_pushed = false
	_kill_push()


func _kill_push() -> void:
	if _hold_tween != null and _hold_tween.is_valid():
		_hold_tween.kill()
	_hold_tween = null


func _hold_line(kind: String, speaker: String, cued: bool) -> void:
	if cued:
		_hold_lines = 0
		_hold_kind = kind
		_hold_speaker = speaker
		return
	_hold_lines += 1
	var turn: bool = (kind == "say" and speaker != _hold_speaker) \
		or (kind != "say" and _hold_kind == "say")
	_hold_kind = kind
	if kind == "say":
		_hold_speaker = speaker
	# a run of narration has no turns: past half again the hold, ease on anyway
	if not turn and _hold_lines > HOLD_LINES + 4:
		turn = true
	if _hold_lines <= HOLD_LINES or not turn:
		return
	if _bg3d == null or not is_instance_valid(_bg3d) or not _bg3d.visible:
		return
	if insert_showing() or _pending_shot != "" or not _locale_ready():
		return
	_ease_hold()


func _ease_hold() -> void:
	var cam: Camera3D = _bg3d.get_camera() if _bg3d.has_method("get_camera") else null
	if cam == null:
		return
	if _last_shot_type == "closeup" or _last_shot_type == "wide":
		apply_shot("establish")
		_hold_away = false
		_hold_pushed = false
		print("[VnDirector] HOLD → the room (a closeup ran long)")
		return
	_hold_lines = 0
	if _hold_pushed:
		_hold_pushed = false
		_hold_away = false
		_lens_push(cam, _hold_fov0)
		print("[VnDirector] HOLD → the lens eases back out")
		return
	if _hold_away:
		_hold_away = false
		_return_to_wide(false)
		print("[VnDirector] HOLD → back to the room's wide")
		return
	if _bg3d.has_method("find_shot_marker"):
		var hold_finder: String = "find_establish_marker" if _bg3d.has_method("find_establish_marker") else "find_shot_marker"
		for marker_name: String in ["shot_establish_b", "shot_establish"]:
			var m: Node3D = _bg3d.call(hold_finder, marker_name) as Node3D
			if m == null:
				continue
			var tf: Transform3D = m.global_transform
			if tf.origin.distance_to(cam.global_position) < 0.3 \
					and (-tf.basis.z).angle_to(-cam.global_transform.basis.z) < 0.1:
				continue
			_hold_away = true
			_set_letterbox(false)
			_cut_to_marker(m, "establish", false)
			print("[VnDirector] HOLD → %s (the room's other wide)" % m.name)
			return
	_hold_pushed = true
	_hold_fov0 = cam.fov
	_lens_push(cam, cam.fov * HOLD_PUSH)
	print("[VnDirector] HOLD → a slow push in (no second wide here)")


# The push tilts as it narrows so the ray at HOLD_ANCHOR (of the frame's
# half-height below centre — just above the reading box, where a set's
# subject usually sits) stays where it is on screen: a plain zoom slid the
# lower third down under the words (the river turn's car, 2026-11-06).
const HOLD_ANCHOR := 0.4
var _hold_basis0: Basis = Basis.IDENTITY


func _lens_push(cam: Camera3D, to_fov: float) -> void:
	_kill_move()
	_kill_push()
	_drifting = false
	var f0: float = cam.fov
	var b0: Basis = cam.global_transform.basis
	var b1: Basis = _hold_basis0
	if to_fov < f0:
		_hold_basis0 = b0
		var tilt: float = atan(HOLD_ANCHOR * tan(deg_to_rad(f0) * 0.5)) \
			- atan(HOLD_ANCHOR * tan(deg_to_rad(to_fov) * 0.5))
		b1 = b0 * Basis(Vector3.RIGHT, -tilt)
	var q0: Quaternion = b0.get_rotation_quaternion()
	var q1: Quaternion = b1.get_rotation_quaternion()
	var at: Vector3 = cam.global_position
	_hold_tween = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_hold_tween.tween_method(func(t: float) -> void:
		if not is_instance_valid(cam):
			return
		cam.global_transform = Transform3D(Basis(q0.slerp(q1, t)), at)
		cam.fov = lerpf(f0, to_fov, t), 0.0, 1.0, HOLD_PUSH_SECS)


## One more line on an insert: kept while the line names its subject or an
## open panel shows it, else counted down; at zero the room's wide returns.
func _hold_or_leave_insert(text: String, kind: String = "narrate") -> void:
	var named: bool = false
	for w: String in _line_words(text):
		if w in _insert_words:
			named = true
			break
	if not named:
		for w: String in _panel_words:
			if w in _insert_words:
				named = true
				break
	if not named and kind == "narrate" and _reads_the_page(text):
		# (pass 792) the line IS the thing's text — the next item of a list,
		# a line of a letter in italics — so the page stays on screen: Sam's
		# eight-item list (vol 6 ch4) went back to the room after two items
		named = true
	if named:
		_insert_left = INSERT_HOLD
		return
	if kind == "say":
		# (pass 383) Someone speaks and the line is not about the object:
		# the look is over. The hold kept the tabletop for two more lines
		# whoever spoke, and the cast comes back when someone speaks — so
		# they stood, full size, over a close-up of a notebook (vol 5 ch0).
		# A speaker stands in the room.
		_insert_left = 0
		apply_shot("establish")
		print("[VnDirector] someone speaks → the room")
		return
	_insert_left -= 1
	if _insert_left <= 0:
		apply_shot("establish")
		print("[VnDirector] the insert has had its look → the room")


var _page_rx: RegEx = null


## A narration line that is the WRITING on the thing an insert shows: a list
## item ("3. Do not contact Maya…", "b) …") or a line in italics (*…*, a
## letter being read).
func _reads_the_page(text: String) -> bool:
	if _page_rx == null:
		_page_rx = RegEx.create_from_string("^(\\d{1,2}|[a-h])[.)] ")
	var t: String = text.strip_edges()
	if t.begins_with("*") and t.ends_with("*") and t.length() > 2:
		return true
	return _page_rx.search(t) != null


## The room's close-up pieces, nearest the current camera first.
func stillness_pieces() -> Array:
	var out: Array = []
	for pv: Variant in HeroArtScript.placements():
		var p: Dictionary = pv
		if bool(p.get("inspect", false)) and _framable(p):
			out.append(p)
	var cam: Camera3D = _art_cam()
	if cam != null and out.size() > 1:
		var from: Vector3 = cam.global_position
		out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
			return (a["quad"] as Node3D).global_position.distance_squared_to(from) \
				< (b["quad"] as Node3D).global_position.distance_squared_to(from))
	# (2026-12-18, the Deck: "still getting repeats of images in look mode")
	# a picture laid in several places — the same comic in every slot of a
	# bin, one photo in five frames, a slot still showing its set's picture —
	# is looked at ONCE, at its nearest copy
	var seen: Dictionary = {}
	var uniq: Array = []
	for pv: Variant in out:
		var p: Dictionary = pv
		var stem: String = String(p.get("stem", p.get("slug", "")))
		if seen.has(stem):
			continue
		seen[stem] = true
		uniq.append(p)
	return uniq


func stillness_available() -> bool:
	return not stillness_pieces().is_empty()


## Enter the player's quiet moment; returns the first piece ({} = none).
func enter_stillness() -> Dictionary:
	var cam: Camera3D = _art_cam()
	if cam == null:
		return {}
	_still_list = stillness_pieces()
	if _still_list.is_empty():
		return {}
	_still_return = _save_frame(cam)
	_still_i = 0
	cut_to_art(_still_list[0])
	return _still_list[0]


func step_stillness(dir: int) -> Dictionary:
	if _still_list.is_empty():
		return {}
	_still_i = posmod(_still_i + dir, _still_list.size())
	cut_to_art(_still_list[_still_i])
	return _still_list[_still_i]


func stillness_count() -> int:
	return _still_list.size()


func stillness_index() -> int:
	return _still_i


## Back to exactly the frame the player left (a noticing shot stays a
## noticing shot; the next line still returns from it as usual).
func exit_stillness() -> void:
	_still_list = []
	_restore_frame(_still_return)
	_still_return = {}
	if not _art_return.is_empty():
		ArtMaskScript.focus_target = 1.0   # back to a noticing shot: still on its picture
