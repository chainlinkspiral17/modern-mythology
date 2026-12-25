extends Control
## Music visualizer — THE LIGHT SYNTH (draft 2 · 2026-12-19).
##
## The user: "the visualizers are fine and simple but need to be more of
## the psychedelic jeff minter variety." Draft 1 drew six small vector
## gauges in the skin's accent. Draft 2 keeps their ids and unlocks (a
## saved Settings.music_viz still finds its mode) and runs every mode
## through a FEEDBACK buffer: two SubViewports ping-pong, each frame the
## last frame is re-projected (grown, spun, drifted, hue-stepped,
## decayed — assets/shaders/minter_feedback.gdshader) and the pen draws
## the new light over it. Light leaves a coloured wake; symmetry, colour
## cycling and beat-lit bursts do the rest. A soft bloom shows the buffer
## (minter_show.gdshader).
##
## The motion rule (_PSYCHEDELIC_DESIGN_BIBLE rule 0) holds: the trail's
## zoom / spin / drift are constant per-second rates. The beat makes NEW
## light — a ring, a burst of sparks, a brighter stroke — and never moves
## or scales the frame.
##
## DRAFT 3 (same day). The user: "A bit too bright and colorful for the
## mood of most the volumes. More visualizers that evoke the mood of the
## music. Ethereal, haunting, interesting." The rainbow belongs to the
## slowstick shelf (the bible's Minter register lives there); the
## volumes get a MOOD: a palette (moonlight, tide, fog, ember, violet,
## bone, sodium — a narrow hue band at low saturation) and a mode, read
## off each track by tools/music_liner_notes.py (`mood` in the notes) and
## handed in with set_mood(). The trail greys as it ages (`desat`) so the
## wake reads as a ghost. Five modes made for that register: FOG LANTERN,
## GHOST WIRE, MOON ON THE WATER, MURMURATION, THE VEIL. FOLLOW THE MUSIC
## (the old Peak Meter id, so old saves land on it) draws whatever mode
## and palette the playing track asks for, and eases between them.
##
## DRAFT 4 (2026-12-25). The user: "the visualizers should also be
## expanded" and "a splat of the album art might be neat as a visualizer."
## ALBUM IN DEPTH stands the playing track's cover up as a cloud of soft
## splats in a small 3D view of its own (album_splat.gdshader): the bright
## forward of the dark, each ring of the cover lifted by its own band, a
## ring of light running out from the centre on the beat, the camera
## drifting slowly round it; drawn into the trail buffer like any pen, so
## it leaves a short ghost. No cover: the mood's own field of light. The
## two new volumes get a register each, with a palette and a mode:
## CARNIVAL MASK (Por Puesto: "jungle", a mask made of the spectrum, the
## eyes lit by the beat, its old faces growing back into smoke) and COLOUR
## CYCLE (SCUMM, Andy's 256-colour exception: "arcade", banded light whose
## colours step round a ramp the way that era's scenes cycled theirs).
##
## Audio: the BGM bus spectrum (16 log bands, our own analyzer) and
## TripSync's beat clock (pulse, ring_t, beat_phase, bar_phase) when the
## autoload is there; our own onset detector when it is not.

const BUS_NAME := "BGM"
const MIN_DB := -60.0
const FREQ_BINS := 16
const FREQ_LO := 60.0
const FREQ_HI := 8000.0
const FEEDBACK_SHADER := preload("res://assets/shaders/minter_feedback.gdshader")
const SHOW_SHADER := preload("res://assets/shaders/minter_show.gdshader")
const ALBUM_SHADER := preload("res://assets/shaders/album_splat.gdshader")
const ALBUM_SIDE := 104         # splats along the cover's longer side (about 10,800 for a square cover)
const BIG_AREA := 420000.0      # px² above which the buffer runs at half size

# id, display name, unlock clause (the player overlay reads this table).
# Draft 2 names say what the mode now does; the ids stay for old saves.
const VIZ := [
	{"id": "peak_meter", "name": "Follow the Music", "unlock": {}},
	{"id": "fog_lantern", "name": "Fog Lantern", "unlock": {}},
	{"id": "ghost_wire", "name": "Ghost Wire", "unlock": {}},
	{"id": "moon_water", "name": "Moon on the Water", "unlock": {}},
	{"id": "murmuration", "name": "Murmuration", "unlock": {}},
	{"id": "veil", "name": "The Veil", "unlock": {}},
	{"id": "neon_rose", "name": "Neon Rose", "unlock": {}},
	{"id": "night_signal", "name": "Night Signal", "unlock": {}},
	{"id": "highway_tunnel", "name": "Highway Tunnel", "unlock": {}},
	{"id": "butterfly_beams", "name": "Butterfly Beams", "unlock": {}},
	{"id": "album_splat", "name": "Album in Depth", "unlock": {}},
	{"id": "carnival_mask", "name": "Carnival Mask", "unlock": {}},
	{"id": "colour_cycle", "name": "Colour Cycle", "unlock": {}},
	{"id": "vu_needle", "name": "Peacock Fan", "unlock": {"type": "heard_count", "min": 5}},
	{"id": "spectrum_bars", "name": "Spectrum Sun", "unlock": {"type": "heard_count", "min": 15}},
	{"id": "cassette_reels", "name": "Cassette Reels",
		"unlock": {"type": "heard", "src": "assets/audio/bgm/vol5_elicia_theme_solo.wav"}},
	{"id": "cathedral_drift", "name": "Cathedral Embers", "unlock": {"type": "key", "key": "milestone:gauntlet_win"}},
	{"id": "steamboat_wheel", "name": "Steamboat Wheel", "unlock": {"type": "key", "key": "milestone:candles_lit"}},
]
const AUTO_ID := "peak_meter"     # FOLLOW THE MUSIC (the old default's id: old saves follow the music)

# A mood's colour: a hue band (`spread` 1 = the whole wheel), saturation,
# value, how much the trail's hue turns (`trail_hue`), how fast it greys.
const PALETTES := {
	"neon":      {"hue": 0.00, "spread": 1.00, "sat": 0.85, "val": 1.00, "trail_hue": 1.00, "desat": 0.00},
	"sodium":    {"hue": 0.08, "spread": 0.05, "sat": 0.78, "val": 0.86, "trail_hue": 0.10, "desat": 0.20},
	"ember":     {"hue": 0.04, "spread": 0.05, "sat": 0.68, "val": 0.80, "trail_hue": 0.05, "desat": 0.25},
	"moonlight": {"hue": 0.60, "spread": 0.05, "sat": 0.20, "val": 0.82, "trail_hue": 0.00, "desat": 0.40},
	"tide":      {"hue": 0.50, "spread": 0.06, "sat": 0.36, "val": 0.74, "trail_hue": 0.00, "desat": 0.30},
	"fog":       {"hue": 0.38, "spread": 0.05, "sat": 0.10, "val": 0.72, "trail_hue": 0.00, "desat": 0.50},
	"violet":    {"hue": 0.76, "spread": 0.07, "sat": 0.34, "val": 0.74, "trail_hue": 0.00, "desat": 0.30},
	"bone":      {"hue": 0.10, "spread": 0.03, "sat": 0.12, "val": 0.84, "trail_hue": 0.00, "desat": 0.45},
	# draft 4: the two new volumes' registers. Por Puesto: greens, oranges, pinks and purples
	# (tropical birds and frogs), never a yellow wash; SCUMM: a 256-colour sunset ramp
	"jungle":    {"hue": 0.94, "spread": 0.40, "sat": 0.78, "val": 0.92, "trail_hue": 0.20, "desat": 0.12},
	"arcade":    {"hue": 0.72, "spread": 0.22, "sat": 0.62, "val": 0.86, "trail_hue": 0.00, "desat": 0.05},
}
# the mode a palette draws when a track names no mode of its own
const PALETTE_VIZ := {
	"neon": "neon_rose", "sodium": "highway_tunnel", "ember": "cathedral_drift", "moonlight": "ghost_wire",
	"tide": "moon_water", "fog": "fog_lantern", "violet": "veil", "bone": "murmuration",
	"jungle": "carnival_mask", "arcade": "colour_cycle",
}

# Per mode: the trail. zoom (per s, x/y), spin (rad/s), decay (rate/s),
# hue (rad/s), drift (uv/s), warp, fold, glow.
const TRAILS := {
	"neon_rose":       {"zoom": Vector2(0.55, 0.55), "spin": 0.22, "decay": 1.9, "hue": 0.9, "glow": 0.8},
	"night_signal":    {"zoom": Vector2(-0.22, -0.22), "spin": -0.35, "decay": 2.4, "hue": 1.4, "glow": 0.9},
	"highway_tunnel":  {"zoom": Vector2(0.30, 0.30), "spin": 0.10, "decay": 3.4, "hue": 0.7, "glow": 0.8},
	"butterfly_beams": {"zoom": Vector2(0.10, 0.55), "spin": 0.0, "decay": 2.2, "hue": 1.1, "glow": 0.8},
	# the haunting five: long, slow, greying trails; low glow
	"fog_lantern":     {"zoom": Vector2(0.02, 0.02), "spin": 0.0, "decay": 0.75, "hue": 0.0, "glow": 0.55,
		"drift": Vector2(0.012, -0.006), "warp": 0.0016, "desat": 0.5},
	"ghost_wire":      {"zoom": Vector2(0.0, 0.0), "spin": 0.0, "decay": 0.6, "hue": 0.0, "glow": 0.6,
		"drift": Vector2(0.0, -0.075), "warp": 0.0007, "desat": 0.7},
	"moon_water":      {"zoom": Vector2(0.0, 0.0), "spin": 0.0, "decay": 3.5, "hue": 0.0, "glow": 0.7,
		"warp": 0.0007, "desat": 0.1},
	"murmuration":     {"zoom": Vector2(0.0, 0.0), "spin": 0.0, "decay": 2.0, "hue": 0.0, "glow": 0.5, "desat": 0.35},
	"veil":            {"zoom": Vector2(0.0, 0.03), "spin": 0.0, "decay": 0.9, "hue": 0.0, "glow": 0.7,
		"drift": Vector2(0.0, -0.025), "warp": 0.0022, "desat": 0.25},
	"vu_needle":       {"zoom": Vector2(0.12, 0.12), "spin": 0.0, "decay": 2.6, "hue": 1.6, "glow": 0.8},
	"spectrum_bars":   {"zoom": Vector2(0.42, 0.42), "spin": 0.18, "decay": 2.2, "hue": 0.6, "glow": 0.8},
	"cassette_reels":  {"zoom": Vector2(0.0, 0.0), "spin": 0.0, "decay": 3.2, "hue": 1.8, "glow": 0.9, "warp": 0.0012},
	"cathedral_drift": {"zoom": Vector2(0.03, 0.0), "spin": 0.0, "decay": 1.5, "hue": 0.25, "glow": 1.0,
		"drift": Vector2(0.0, -0.16), "warp": 0.0022},
	"steamboat_wheel": {"zoom": Vector2(0.06, 0.06), "spin": 0.0, "decay": 2.4, "hue": 0.8, "glow": 0.8},
	# draft 4: the cover holds still and leaves only a short ghost; the masks grow back into smoke; the
	# colour bands are redrawn whole each frame (the cycling is the motion)
	"album_splat":     {"zoom": Vector2(0.0, 0.0), "spin": 0.0, "decay": 5.5, "hue": 0.0, "glow": 0.42},
	"carnival_mask":   {"zoom": Vector2(0.07, 0.07), "spin": 0.0, "decay": 1.5, "hue": 0.15, "glow": 0.7,
		"drift": Vector2(0.0, -0.012), "warp": 0.0018, "desat": 0.1},
	"colour_cycle":    {"zoom": Vector2(0.0, 0.0), "spin": 0.0, "decay": 6.0, "hue": 0.0, "glow": 0.55},
}

var mode: String = AUTO_ID
## A synthesized signal at full level (tests, screenshots). Without it the
## synth still breathes — slowly, no beats — when no music plays.
var demo: bool = false
var accent: Color = Color(0.78, 0.66, 0.29)
var dim: Color = Color(0.45, 0.43, 0.36, 0.6)
var txt: Color = Color(0.83, 0.79, 0.69)

# the signal
var _bands: PackedFloat32Array = PackedFloat32Array()
var _peak_l: float = 0.0
var _peak_r: float = 0.0
var _low: float = 0.0
var _mid: float = 0.0
var _high: float = 0.0
var _energy: float = 0.0
var _pulse: float = 0.0          # 0..1 beat envelope (light only)
var _beat: bool = false          # true on the frame a beat lands
var _beats: int = 0
var _bar: float = 0.0            # 0..1 through the bar
var _present: bool = false
var _t: float = 0.0
var _hue: float = 0.0
var _last_ring_t: float = 99.0
var _own_avg: float = 0.0
var _own_gap: float = 0.0

# the machine
var _vp: Array[SubViewport] = []
var _acc: Array[ShaderMaterial] = []
var _pens: Array[Pen] = []
var _show: TextureRect = null
var _show_mat: ShaderMaterial = null
var _write: int = 0
var _buf_size: Vector2i = Vector2i.ZERO
var _div: float = 1.0
var _dt: float = 0.016

# the light's own bodies
var _sparks: Array = []   # {p: Vector2 (0..1), v: Vector2 (/s), life, hue, g}
var _embers: Array = []
var _rings: Array = []               # the tunnel's walls: {r (0..1.3), hue, sides, rot}
var _fog: Array = []                 # fog banks: {p: Vector2 uv, r, v, y0}
var _ripples: Array = []             # rings on the water: {r, life}
var _ripple_clock: float = 0.0
var _flock_p: PackedVector2Array = PackedVector2Array()
var _flock_v: PackedVector2Array = PackedVector2Array()
# the mood (set_mood): the palette eases toward its target
var _am: String = "neon_rose"        # the mode drawn this frame
var _mood_viz: String = "fog_lantern"
var _pal_target: String = "moonlight"
var _p_hue: float = 0.60
var _p_spread: float = 0.05
var _p_sat: float = 0.20
var _p_val: float = 0.82
var _p_trail: float = 0.0
var _p_desat: float = 0.4
var _ring_clock: float = 0.0
var _rose_k: float = 4.0
var _liss: Vector2 = Vector2(3.0, 2.0)
var _sides: int = 5
var _rng := RandomNumberGenerator.new()
# ALBUM IN DEPTH: the cover (set_art), its own small 3D world, the beat's ring
var _art: Texture2D = null
var _art_dirty: bool = true
var _art_vp: SubViewport = null
var _art_cam: Camera3D = null
var _art_mm: MultiMeshInstance3D = null
var _art_mat: ShaderMaterial = null
var _art_ring: float = 9.0
var _art_aspect: float = 1.0
var _band_arr := PackedFloat32Array()
# COLOUR CYCLE: how far round the ramp the colours have stepped
var _cyc: float = 0.0


## The pen draws the new light into whichever buffer is being written.
class Pen extends Node2D:
	var viz: Control = null

	func _draw() -> void:
		if viz != null:
			viz.call("_pen_draw", self)


func _ready() -> void:
	_bands.resize(FREQ_BINS)
	_rng.seed = 0x51D3
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS
	clip_contents = true
	for i in range(2):
		var vp := SubViewport.new()
		vp.name = "LightSynth%d" % i
		vp.disable_3d = true
		vp.transparent_bg = false
		vp.gui_disable_input = true
		vp.size = Vector2i(16, 16)
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		vp.render_target_clear_mode = SubViewport.CLEAR_MODE_ALWAYS
		var acc := ColorRect.new()
		acc.name = "Trail"
		acc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		acc.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var m := ShaderMaterial.new()
		m.shader = FEEDBACK_SHADER
		acc.material = m
		vp.add_child(acc)
		var pen := Pen.new()
		pen.name = "Pen"
		pen.viz = self
		vp.add_child(pen)
		add_child(vp)
		_vp.append(vp)
		_acc.append(m)
		_pens.append(pen)
	_show = TextureRect.new()
	_show.name = "Glass"
	_show.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_show.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_show.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_show.stretch_mode = TextureRect.STRETCH_SCALE
	_show_mat = ShaderMaterial.new()
	_show_mat.shader = SHOW_SHADER
	_show.material = _show_mat
	add_child(_show)
	set_process(true)


# ── Public API ───────────────────────────────────────────────────────
func set_mode(m: String) -> void:
	if m != mode:
		mode = m
		_clear_bodies()


## The playing track's mood, from its liner notes: {"palette": …, "viz": …}.
## The palette eases in over a couple of seconds; FOLLOW THE MUSIC draws
## the mode the track names (or its palette's mode).
func set_mood(mood: Dictionary, instant: bool = false) -> void:
	var pal: String = String(mood.get("palette", "moonlight"))
	if not PALETTES.has(pal):
		pal = "moonlight"
	_pal_target = pal
	if instant:
		var tgt: Dictionary = PALETTES[pal]
		_p_hue = float(tgt["hue"])
		_p_spread = float(tgt["spread"])
		_p_sat = float(tgt["sat"])
		_p_val = float(tgt["val"])
		_p_trail = float(tgt["trail_hue"])
		_p_desat = float(tgt["desat"])
	var v: String = String(mood.get("viz", ""))
	if not TRAILS.has(v):
		v = String(PALETTE_VIZ.get(pal, "fog_lantern"))
	_mood_viz = v


## The PLAYING track's cover for ALBUM IN DEPTH (null: the mood's own field
## of light). Built again only when it changes.
func set_art(tex: Texture2D) -> void:
	if tex == _art and _art_mm != null:
		return
	_art = tex
	_art_dirty = true


func _clear_bodies() -> void:
	_sparks.clear()
	_embers.clear()
	_rings.clear()
	_ripples.clear()


func set_colors(p_accent: Color, p_dim: Color, p_txt: Color) -> void:
	accent = p_accent
	dim = p_dim
	txt = p_txt
	_hue = accent.h


static func viz_unlocked(v: Dictionary) -> bool:
	var u: Dictionary = v.get("unlock", {})
	var t: String = String(u.get("type", ""))
	if t == "":
		return true
	if t == "key":
		return SaveSystem.is_unlocked(String(u.get("key", "")))
	if t == "heard":
		return AudioMgr.is_heard(String(u.get("src", "")))
	if t == "heard_count":
		return AudioMgr.get_heard_set().size() >= int(u.get("min", 0))
	return false


# ── The signal ───────────────────────────────────────────────────────
func _process(dt: float) -> void:
	if not is_visible_in_tree():
		for vp in _vp:
			vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		if _art_vp != null:
			_art_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		return
	_dt = clampf(dt, 0.001, 0.1)
	_t += _dt
	var want_mode: String = _mood_viz if mode == AUTO_ID else mode
	if not TRAILS.has(want_mode):
		want_mode = "fog_lantern"
	if want_mode != _am:
		_am = want_mode
		_clear_bodies()
	_ease_palette()
	_sample()
	_step_bodies()
	_album_step()
	_render()


func _sample() -> void:
	var bus_idx: int = AudioServer.get_bus_index(BUS_NAME)
	if bus_idx != -1:
		_peak_l = lerpf(_peak_l, _db_to_unit(AudioServer.get_bus_peak_volume_left_db(bus_idx, 0)), 0.5)
		_peak_r = lerpf(_peak_r, _db_to_unit(AudioServer.get_bus_peak_volume_right_db(bus_idx, 0)), 0.5)
	var inst := _spectrum_instance()
	var lo_e: float = 0.0
	var mi_e: float = 0.0
	var hi_e: float = 0.0
	if inst != null:
		var lo_log: float = log(FREQ_LO) / log(10.0)
		var hi_log: float = log(FREQ_HI) / log(10.0)
		for i in FREQ_BINS:
			var a: float = lerpf(lo_log, hi_log, float(i) / float(FREQ_BINS))
			var b: float = lerpf(lo_log, hi_log, float(i + 1) / float(FREQ_BINS))
			var mag: float = inst.get_magnitude_for_frequency_range(pow(10.0, a), pow(10.0, b)).length()
			# higher bins carry less energy: lift them so the sun is round
			var lift: float = 6.0 + float(i) * 1.6
			_bands[i] = lerpf(_bands[i], clampf(mag * lift, 0.0, 1.0), 0.35)
			if i < 4:
				lo_e += _bands[i] * 0.25
			elif i < 10:
				mi_e += _bands[i] / 6.0
			else:
				hi_e += _bands[i] / 6.0
	_low = lerpf(_low, lo_e, 0.3)
	_mid = lerpf(_mid, mi_e, 0.2)
	_high = lerpf(_high, hi_e, 0.3)
	_energy = clampf((_low + _mid + _high) / 2.2 + maxf(_peak_l, _peak_r) * 0.3, 0.0, 1.0)
	_beat = false
	var trip: Node = get_node_or_null("/root/TripSync")
	if trip != null:
		var rt: float = float(trip.get("ring_t"))
		if rt < _last_ring_t - 0.05:
			_beat = true
		_last_ring_t = rt
		_pulse = clampf(float(trip.get("pulse")), 0.0, 1.0)
		_bar = float(trip.get("bar_phase"))
		_present = bool(trip.get("music_present"))
	else:
		# our own onset: the low band clearing its running average
		_own_avg = lerpf(_own_avg, _low, 0.05)
		_own_gap += _dt
		if _low > _own_avg * 1.35 + 0.06 and _own_gap > 0.22:
			_beat = true
			_own_gap = 0.0
		_pulse = maxf(_pulse - _dt * 4.0, 0.0)
		_bar = fposmod(_t / 2.0, 1.0)
		_present = _energy > 0.02
	if demo or not _present:
		_breathe()
	if _beat:
		_beats += 1
		_pulse = 1.0
	# the colour wheel turns slowly on its own and steps once a bar
	_hue = fposmod(_hue + _dt * (0.018 + _energy * 0.05), 1.0)


## The idle breath (and the demo): a signal made of slow sines, so the
## light synth is never a dead black box; beats only in the demo.
func _breathe() -> void:
	var lvl: float = 1.0 if demo else 0.32
	for i in FREQ_BINS:
		var v: float = 0.5 + 0.5 * sin(_t * (0.9 + float(i) * 0.13) + float(i) * 0.7)
		_bands[i] = maxf(_bands[i], v * lvl * (1.0 - float(i) / float(FREQ_BINS) * 0.4))
	_low = maxf(_low, lvl * (0.45 + 0.35 * sin(_t * 1.7)))
	_mid = maxf(_mid, lvl * (0.40 + 0.30 * sin(_t * 0.6 + 1.0)))
	_high = maxf(_high, lvl * (0.30 + 0.30 * sin(_t * 2.3 + 2.0)))
	_peak_l = maxf(_peak_l, lvl * (0.55 + 0.35 * sin(_t * 2.1)))
	_peak_r = maxf(_peak_r, lvl * (0.55 + 0.35 * sin(_t * 1.9 + 0.8)))
	_energy = maxf(_energy, lvl * 0.6)
	if demo:
		_present = true
		_bar = fposmod(_t / 2.0, 1.0)
		if fposmod(_t, 0.5) < _dt:
			_beat = true


func _ease_palette() -> void:
	var tgt: Dictionary = PALETTES.get(_pal_target, PALETTES["moonlight"])
	var k: float = 1.0 - exp(-_dt * 1.2)
	_p_hue = fposmod(_p_hue + wrapf(float(tgt["hue"]) - _p_hue, -0.5, 0.5) * k, 1.0)
	_p_spread = lerpf(_p_spread, float(tgt["spread"]), k)
	_p_sat = lerpf(_p_sat, float(tgt["sat"]), k)
	_p_val = lerpf(_p_val, float(tgt["val"]), k)
	_p_trail = lerpf(_p_trail, float(tgt["trail_hue"]), k)
	_p_desat = lerpf(_p_desat, float(tgt["desat"]), k)


## 0 on the rainbow, 1 in a mood: how much to hold the light back.
func _moody() -> float:
	return clampf(1.0 - _p_spread, 0.0, 1.0)


func _db_to_unit(v_db: float) -> float:
	if is_inf(v_db) or is_nan(v_db):
		return 0.0
	return clampf((v_db - MIN_DB) / -MIN_DB, 0.0, 1.0)


func _spectrum_instance() -> AudioEffectSpectrumAnalyzerInstance:
	var bus_idx: int = AudioServer.get_bus_index(BUS_NAME)
	if bus_idx == -1:
		return null
	for i in AudioServer.get_bus_effect_count(bus_idx):
		if AudioServer.get_bus_effect(bus_idx, i) is AudioEffectSpectrumAnalyzer:
			return AudioServer.get_bus_effect_instance(bus_idx, i) as AudioEffectSpectrumAnalyzerInstance
	var analyzer := AudioEffectSpectrumAnalyzer.new()
	analyzer.buffer_length = 0.1
	analyzer.fft_size = AudioEffectSpectrumAnalyzer.FFT_SIZE_1024
	AudioServer.add_bus_effect(bus_idx, analyzer)
	var new_idx: int = AudioServer.get_bus_effect_count(bus_idx) - 1
	return AudioServer.get_bus_effect_instance(bus_idx, new_idx) as AudioEffectSpectrumAnalyzerInstance


# ── The bodies (sparks, embers) step in uv so any buffer size agrees ──
func _step_bodies() -> void:
	var aspect: float = size.x / maxf(1.0, size.y)
	if _beat:
		match _am:
			"cathedral_drift":
				_burst(Vector2(0.5, 0.98), 14, Vector2(0.0, -0.55), 0.35, 0.6)
			"steamboat_wheel":
				_burst(Vector2(0.5, 0.86), 10, Vector2(0.0, -0.40), 0.30, 1.4)
			"highway_tunnel", "neon_rose", "spectrum_bars":
				if _moody() < 0.5:
					_burst(Vector2(0.5, 0.5), 10 + int(_energy * 14.0), Vector2.ZERO, 0.55 / aspect, 0.0)
			_:
				pass
	if _am == "highway_tunnel":
		# the walls are drawn, not trailed: crisp rings flying out of the
		# vanishing point at a constant rate; the trail only glows behind
		_ring_clock += _dt
		if _beat and _beats % 4 == 0:
			_sides = 3 + (_beats >> 2) % 6
		if _ring_clock > 0.16 or _beat:
			_ring_clock = 0.0
			_rings.append({"r": 0.04, "hue": _hue + _bar, "sides": _sides, "rot": _t * 0.6,
				"lit": 1.0 if _beat else 0.55 + 0.45 * _energy})
		for g in _rings:
			g["r"] = float(g["r"]) * exp(_dt * 1.35)
		_rings = _rings.filter(func(g: Dictionary) -> bool: return float(g["r"]) < 1.35)
	_step_mood_bodies(aspect)
	if _am == "cathedral_drift":
		var want: int = 26 + int(_energy * 30.0)
		while _embers.size() < want:
			_embers.append({"p": Vector2(_rng.randf(), 1.02 + _rng.randf() * 0.1),
				"v": Vector2(_rng.randf_range(-0.03, 0.03), -_rng.randf_range(0.05, 0.16)),
				"life": 1.0, "hue": _rng.randf_range(-0.05, 0.06)})
		for e in _embers:
			var v: Vector2 = e["v"]
			v.y -= _low * 0.35 * _dt
			v.x += sin(_t * 1.3 + float(e["hue"]) * 40.0) * 0.02 * _dt
			e["v"] = v
			e["p"] = (e["p"] as Vector2) + v * _dt
		_embers = _embers.filter(func(e: Dictionary) -> bool: return (e["p"] as Vector2).y > -0.05)
	for s in _sparks:
		var v2: Vector2 = s["v"]
		v2.y += float(s["g"]) * _dt
		v2 *= exp(-_dt * 1.2)
		s["v"] = v2
		s["p"] = (s["p"] as Vector2) + v2 * _dt
		s["life"] = float(s["life"]) - _dt * 1.1
	_sparks = _sparks.filter(func(s: Dictionary) -> bool: return float(s["life"]) > 0.0)


func _step_mood_bodies(aspect: float) -> void:
	match _am:
		"fog_lantern":
			if _fog.is_empty():
				for i in 7:
					var y0: float = _rng.randf_range(0.30, 0.90)
					_fog.append({"p": Vector2(_rng.randf_range(-0.2, 1.2), y0), "y0": y0,
						"r": _rng.randf_range(0.16, 0.34), "v": _rng.randf_range(0.006, 0.02) * (1.0 if i % 2 == 0 else -1.0)})
			var i2: int = 0
			for f in _fog:
				var p: Vector2 = f["p"]
				p.x += float(f["v"]) * _dt * (1.0 + _energy)
				if p.x > 1.45:
					p.x = -0.45
				elif p.x < -0.45:
					p.x = 1.45
				p.y = float(f["y0"]) + 0.03 * sin(_t * 0.1 + float(i2))
				f["p"] = p
				i2 += 1
		"moon_water":
			_ripple_clock += _dt
			if _beat or _ripple_clock > 2.6:
				_ripple_clock = 0.0
				_ripples.append({"r": 0.01, "life": 1.0})
			for r in _ripples:
				r["r"] = float(r["r"]) + _dt * 0.07 * (1.0 + _low)
				r["life"] = float(r["life"]) - _dt * 0.32
			_ripples = _ripples.filter(func(r: Dictionary) -> bool: return float(r["life"]) > 0.0)
		"murmuration":
			var n: int = 170
			if _flock_p.size() != n:
				_flock_p.resize(n)
				_flock_v.resize(n)
				for i in n:
					_flock_p[i] = Vector2(_rng.randf_range(0.3, 0.7), _rng.randf_range(0.3, 0.7))
					_flock_v[i] = Vector2.ZERO
			var c := Vector2(0.5 + 0.28 * sin(_t * 0.13), 0.5 + 0.20 * sin(_t * 0.19 + 1.0))
			var k: float = 1.0 - exp(-_dt * 1.6)
			var pace: float = 0.7 + 0.8 * _energy
			# each bird keeps its own place in a cloud that folds and turns
			# (golden-angle seats round the centre); the wind bends it; the
			# bass draws the cloud in. Without the seats the flock fell into
			# two dots.
			var spread: float = 0.30 - 0.12 * _low
			for i in n:
				var p: Vector2 = _flock_p[i]
				var g: float = float(i) * 2.39996
				var ring: float = sqrt(fposmod(float(i) * 0.618034, 1.0))
				var seat: Vector2 = c + Vector2(cos(g + _t * 0.21) * aspect * 0.55, sin(g * 1.3 + _t * 0.17)) \
					* spread * ring * Vector2(1.0 / maxf(aspect, 0.5), 1.0) * (1.0 + 0.35 * sin(_t * 0.31 + g * 0.5))
				var ang: float = 2.0 * sin(p.x * 4.0 + _t * 0.3) + 2.0 * cos(p.y * 5.0 - _t * 0.23)
				var flow := Vector2(cos(ang), sin(ang))
				var v: Vector2 = _flock_v[i].lerp(flow * 0.10 + (seat - p) * 1.4, k)
				_flock_v[i] = v
				_flock_p[i] = p + v * _dt * pace
		_:
			pass


func _burst(at: Vector2, n: int, bias: Vector2, speed: float, gravity: float) -> void:
	for i in n:
		var a: float = TAU * float(i) / float(n) + _rng.randf_range(-0.2, 0.2)
		var sp: float = speed * _rng.randf_range(0.5, 1.0)
		_sparks.append({"p": at, "v": Vector2(cos(a), sin(a)) * sp + bias,
			"life": 1.0, "hue": float(i) / float(n), "g": gravity})
	if _sparks.size() > 220:
		_sparks = _sparks.slice(_sparks.size() - 220)


# ── The machine ──────────────────────────────────────────────────────
func _render() -> void:
	if _vp.size() < 2:
		return
	var area: float = size.x * size.y
	_div = 2.0 if area > BIG_AREA else 1.0
	var want := Vector2i(maxi(16, int(size.x / _div)), maxi(16, int(size.y / _div)))
	if want != _buf_size:
		_buf_size = want
		for vp in _vp:
			vp.size = want
	var tr: Dictionary = TRAILS.get(_am, TRAILS["fog_lantern"])
	var read_i: int = 1 - _write
	var m: ShaderMaterial = _acc[_write]
	var zoom: Vector2 = tr.get("zoom", Vector2.ZERO)
	var drift: Vector2 = tr.get("drift", Vector2.ZERO)
	m.set_shader_parameter("prev", _vp[read_i].get_texture())
	m.set_shader_parameter("decay", exp(-_dt * float(tr.get("decay", 2.0))))
	m.set_shader_parameter("zoom", zoom * _dt)
	m.set_shader_parameter("spin", float(tr.get("spin", 0.0)) * _dt)
	m.set_shader_parameter("drift", drift * _dt)
	m.set_shader_parameter("hue_step", float(tr.get("hue", 0.0)) * _p_trail * _dt)
	m.set_shader_parameter("desat", clampf((float(tr.get("desat", 0.0)) + _p_desat) * _dt, 0.0, 1.0))
	m.set_shader_parameter("warp", float(tr.get("warp", 0.0)))
	m.set_shader_parameter("warp_t", _t * 2.0)
	m.set_shader_parameter("fold", float(tr.get("fold", 0.0)))
	m.set_shader_parameter("aspect", float(_buf_size.x) / maxf(1.0, float(_buf_size.y)))
	m.set_shader_parameter("center", _trail_center())
	_vp[_write].render_target_update_mode = SubViewport.UPDATE_ONCE
	_vp[read_i].render_target_update_mode = SubViewport.UPDATE_DISABLED
	_pens[_write].queue_redraw()
	_show.texture = _vp[_write].get_texture()
	_show_mat.set_shader_parameter("glow", float(tr.get("glow", 0.8)) * (1.0 - 0.3 * _moody())
		* (0.85 + 0.35 * _pulse * (1.0 - 0.6 * _moody())))
	_show_mat.set_shader_parameter("px", Vector2(1.0 / float(_buf_size.x), 1.0 / float(_buf_size.y)))
	_show_mat.set_shader_parameter("radius", 3.0 / _div)
	_write = read_i


func _trail_center() -> Vector2:
	match _am:
		"vu_needle":
			return Vector2(0.5, 0.96)
		"steamboat_wheel":
			return Vector2(0.5, 0.52)
		_:
			return Vector2(0.5, 0.5)


# ── Colour ───────────────────────────────────────────────────────────
## A colour in the mood: `h` walks the whole wheel on the rainbow palette
## and only a narrow band (around the palette's hue) in a mood.
func _col(h: float, v: float = 1.0, a: float = 1.0, s: float = -1.0) -> Color:
	var hue: float = h if _p_spread > 0.5 else _p_hue + _p_spread * sin(TAU * h)
	var sat: float = _p_sat if s < 0.0 else minf(s, _p_sat * 1.6 + 0.1)
	return Color.from_hsv(fposmod(hue, 1.0), clampf(sat, 0.0, 1.0), clampf(v * _p_val, 0.0, 1.0), clampf(a, 0.0, 1.0))


func _glow_line(pen: Node2D, pts: PackedVector2Array, cols: PackedColorArray, w: float) -> void:
	if pts.size() < 2:
		return
	var soft := PackedColorArray()
	for c in cols:
		soft.append(Color(c.r, c.g, c.b, c.a * 0.28))
	pen.draw_polyline_colors(pts, soft, w * 3.0, true)
	pen.draw_polyline_colors(pts, cols, w, true)


# ── The pen: the new light of one frame, in buffer pixels ────────────
func _pen_draw(pen: Node2D) -> void:
	var s := Vector2(_buf_size)
	if s.x < 2.0 or s.y < 2.0:
		return
	var px: float = 1.0 / _div
	match _am:
		"fog_lantern":     _draw_fog(pen, s, px)
		"ghost_wire":      _draw_wire(pen, s, px)
		"moon_water":      _draw_moon(pen, s, px)
		"murmuration":     _draw_flock(pen, s, px)
		"veil":            _draw_veil(pen, s, px)
		"neon_rose":       _draw_rose(pen, s, px)
		"night_signal":    _draw_signal(pen, s, px)
		"highway_tunnel":  _draw_tunnel(pen, s, px)
		"butterfly_beams": _draw_beams(pen, s, px)
		"vu_needle":       _draw_needles(pen, s, px)
		"spectrum_bars":   _draw_sun(pen, s, px)
		"cassette_reels":  _draw_reels(pen, s, px)
		"cathedral_drift": _draw_embers(pen, s, px)
		"steamboat_wheel": _draw_wheel(pen, s, px)
		"album_splat":     _draw_album(pen, s, px)
		"carnival_mask":   _draw_mask(pen, s, px)
		"colour_cycle":    _draw_cycle(pen, s, px)
		_:                 _draw_fog(pen, s, px)
	_draw_sparks(pen, s, px)


func _bright() -> float:
	return 0.55 + 0.45 * maxf(_energy, 0.25 if not _present else 0.0) + 0.25 * _pulse * (1.0 - 0.6 * _moody())


# ── The haunting five ────────────────────────────────────────────────
# FOG LANTERN: banks of fog drifting across a black field, a lantern
# carried through them; the bass and the beat feed its flame, not its path.
func _draw_fog(pen: Node2D, s: Vector2, px: float) -> void:
	var i: int = 0
	for f in _fog:
		var c: Vector2 = (f["p"] as Vector2) * s
		var r: float = float(f["r"]) * s.y * 1.7
		# six faint discs nest into a soft-edged bank, not a coin
		var col: Color = _col(float(i) * 0.07, 0.55 + 0.25 * _mid, 0.011)
		for k in 6:
			pen.draw_circle(c, r * (1.0 - float(k) * 0.13), col)
		i += 1
	var lp := Vector2(0.5 + 0.22 * sin(_t * 0.11), 0.56 + 0.07 * sin(_t * 0.17)) * s
	var flare: float = 0.35 + 0.45 * _low + 0.35 * _pulse
	var warm := Color.from_hsv(0.10, 0.45, 1.0)
	var lc: Color = warm.lerp(_col(0.0, 1.0), 0.35)
	for k in 5:
		pen.draw_circle(lp, (4.0 + float(k * k) * 3.5) * px * (0.6 + flare), Color(lc, 0.10 * flare / float(k + 1)))
	pen.draw_circle(lp, 2.2 * px, Color(lc, 0.95))


# GHOST WIRE: one thin line, the music's waveform drawn from its bands; the
# trail lifts each old line away and greys it, like breath on cold air.
func _draw_wire(pen: Node2D, s: Vector2, px: float) -> void:
	var y0: float = s.y * 0.80
	var amp: float = s.y * 0.17 * (0.25 + 0.75 * _energy)
	var pts := PackedVector2Array()
	var cols := PackedColorArray()
	var n: int = 180
	for j in range(n + 1):
		var u: float = float(j) / float(n)
		var v: float = 0.0
		for k in 6:
			v += _bands[k * 2 + 1] * sin(u * TAU * (1.5 + float(k) * 1.7) + _t * (0.6 + float(k) * 0.35) + float(k))
		v /= 3.0
		pts.append(Vector2(u * s.x, y0 - v * amp * sin(PI * u)))
		cols.append(_col(u * 0.3, 0.75 + 0.25 * _pulse, 0.85))
	pen.draw_polyline_colors(pts, cols, 1.3 * px, true)


# MOON ON THE WATER: a pale moon, its broken reflection shivering with the
# highs, rings spreading on the water with the beat (or every few seconds).
func _draw_moon(pen: Node2D, s: Vector2, px: float) -> void:
	var horizon: float = s.y * 0.58
	var c := Vector2(s.x * (0.5 + 0.12 * sin(_t * 0.02)), s.y * 0.27)
	var r: float = s.y * 0.12 * (1.0 + 0.04 * _mid)
	for k in 8:
		pen.draw_circle(c, r * (3.2 - float(k) * 0.24), _col(0.0, 0.9, 0.022))
	pen.draw_circle(c, r, _col(0.0, 0.96, 0.92, _p_sat * 0.5))
	# the shadow that makes it a moon and not a lamp, turning slowly
	var ph: float = sin(_t * 0.015)
	pen.draw_circle(c + Vector2(r * 0.45 * ph, -r * 0.08), r * 0.93, Color(0, 0, 0, 0.55))
	pen.draw_line(Vector2(0, horizon), Vector2(s.x, horizon), _col(0.0, 0.7, 0.14), 1.0 * px, true)
	var y: float = horizon + 3.0 * px
	for k in 16:
		y += (2.2 + float(k) * 0.55) * px
		if y > s.y:
			break
		var half: float = r * (0.7 + float(k) * 0.12) * (0.7 + 0.3 * sin(_t * 2.3 + float(k) * 1.7))
		var jit: float = (_rng.randf() - 0.5) * r * 0.3 * (0.3 + _high)
		var gap: float = r * _rng.randf_range(0.05, 0.3)
		var a: float = 0.75 * (1.0 - float(k) / 16.0)
		var col: Color = _col(0.0, 0.9, a)
		pen.draw_line(Vector2(c.x - half + jit, y), Vector2(c.x - gap * 0.5 + jit, y), col, 1.4 * px, true)
		pen.draw_line(Vector2(c.x + gap * 0.5 + jit, y), Vector2(c.x + half + jit, y), col, 1.4 * px, true)
	var rc := Vector2(c.x, horizon + s.y * 0.16)
	for rp in _ripples:
		var rr: float = float(rp["r"]) * s.x
		var pts := PackedVector2Array()
		for j in range(49):
			var th: float = TAU * float(j) / 48.0
			pts.append(rc + Vector2(cos(th) * rr, sin(th) * rr * 0.18))
		pen.draw_polyline(pts, _col(0.0, 0.85, float(rp["life"]) * 0.45), 1.0 * px, true)


# MURMURATION: a flock turning as one through a slow wind; the bass draws
# it tight round its wandering centre.
func _draw_flock(pen: Node2D, s: Vector2, px: float) -> void:
	var n: int = _flock_p.size()
	for i in n:
		var p: Vector2 = _flock_p[i] * s
		pen.draw_circle(p, (1.5 + 0.6 * _pulse) * px, _col(float(i) / float(maxi(n, 1)) * 0.3, 1.0, 0.9))


# THE VEIL: aurora curtains hanging in the dark, each lit by its own band,
# swaying slowly; the trail lifts and shimmers them.
func _draw_veil(pen: Node2D, s: Vector2, px: float) -> void:
	var ribbons: int = 5
	for i in ribbons:
		var bx: float = s.x * (0.12 + 0.76 * float(i) / float(ribbons - 1)) + s.x * 0.05 * sin(_t * 0.07 + float(i) * 1.3)
		var lvl: float = 0.25 + 0.75 * _bands[mini(i * 3, FREQ_BINS - 1)]
		var pts := PackedVector2Array()
		var soft := PackedColorArray()
		var core := PackedColorArray()
		for j in range(41):
			var u: float = float(j) / 40.0
			var yy: float = s.y * (0.05 + 0.85 * u)
			var xx: float = bx + s.x * 0.04 * sin(yy * 0.02 / px + _t * 0.35 + float(i)) \
				+ s.x * 0.02 * sin(yy * 0.05 / px - _t * 0.6 + float(i) * 2.0)
			pts.append(Vector2(xx, yy))
			var a: float = lvl * (0.02 + 0.30 * pow(u, 1.5))
			var col: Color = _col(float(i) / float(ribbons) * 0.5 + u * 0.15, 0.9)
			soft.append(Color(col, a * 0.35))
			core.append(Color(col, a))
		pen.draw_polyline_colors(pts, soft, 16.0 * px * (0.6 + lvl), true)
		pen.draw_polyline_colors(pts, core, 4.0 * px, true)


# A rose curve r = cos(kθ), petals from the mids, size from the bass.
func _draw_rose(pen: Node2D, s: Vector2, px: float) -> void:
	var c: Vector2 = s * 0.5
	var want_k: float = 3.0 + floorf(clampf(_mid * 6.0, 0.0, 4.0))
	if absf(want_k - _rose_k) >= 1.0:
		_rose_k = want_k
	var r0: float = minf(s.x, s.y) * (0.20 + 0.20 * _low + 0.06 * sin(_t * 0.7))
	var pts := PackedVector2Array()
	var cols := PackedColorArray()
	var n: int = 220
	var rot: float = _t * 0.35
	for i in range(n + 1):
		var th: float = TAU * float(i) / float(n)
		var r: float = r0 * cos(_rose_k * th + _t * 0.5)
		pts.append(c + Vector2(cos(th + rot), sin(th + rot)) * r)
		cols.append(_col(_hue + float(i) / float(n), _bright()))
	_glow_line(pen, pts, cols, 2.2 * px)
	if _beat:
		pen.draw_arc(c, r0 * 1.15, 0.0, TAU, 96, _col(_hue + 0.5, 1.0), 3.0 * px, true)


# The oscilloscope: a Lissajous figure, two-fold, its ratio stepping on the bar.
func _draw_signal(pen: Node2D, s: Vector2, px: float) -> void:
	var c: Vector2 = s * 0.5
	var ratios: Array[Vector2] = [Vector2(3, 2), Vector2(4, 3), Vector2(5, 4), Vector2(5, 3), Vector2(2, 1)]
	_liss = ratios[(_beats >> 3) % ratios.size()]
	var amp := Vector2(s.x * 0.30, s.y * 0.38) * (0.45 + 0.55 * maxf(_energy, 0.3))
	var pts := PackedVector2Array()
	var pts2 := PackedVector2Array()
	var cols := PackedColorArray()
	var n: int = 260
	var ph: float = _t * (0.6 + _high * 1.5)
	for i in range(n + 1):
		var u: float = TAU * float(i) / float(n)
		var p := Vector2(sin(_liss.x * u + ph), sin(_liss.y * u))
		pts.append(c + p * amp)
		pts2.append(c + Vector2(p.y, p.x) * Vector2(amp.y, amp.x) * Vector2(s.x / s.y * 0.55, 0.9))
		cols.append(_col(_hue + 0.35 * sin(u + _t), _bright()))
	_glow_line(pen, pts, cols, 1.8 * px)
	_glow_line(pen, pts2, cols, 1.2 * px)


# The highway at night: polygon rings fly out of the vanishing point (the
# sides change every four beats), star streaks with the highs.
func _draw_tunnel(pen: Node2D, s: Vector2, px: float) -> void:
	var c: Vector2 = s * 0.5
	var reach: float = s.length() * 0.5
	for g in _rings:
		var r: float = float(g["r"])
		var sides: int = int(g["sides"])
		var rot: float = float(g["rot"])
		var lit: float = float(g["lit"])
		var near: float = clampf(r, 0.0, 1.0)
		var pts := PackedVector2Array()
		var cols := PackedColorArray()
		for i in range(sides + 1):
			var a: float = rot + TAU * float(i) / float(sides)
			pts.append(c + Vector2(cos(a), sin(a)) * r * reach)
			cols.append(_col(float(g["hue"]) + float(i) / float(sides) * 0.25, lit * (0.35 + 0.65 * near)))
		_glow_line(pen, pts, cols, (0.8 + 3.2 * near) * px)
	var streaks: int = 1 + int(_high * 5.0)
	for k in streaks:
		var a2: float = _rng.randf() * TAU
		var d0: float = reach * _rng.randf_range(0.1, 0.5)
		var dir := Vector2(cos(a2), sin(a2))
		pen.draw_line(c + dir * d0, c + dir * (d0 + reach * 0.06 * (0.5 + _high)),
			_col(_hue + 0.5 + _rng.randf() * 0.2, 1.0, 0.7, 0.25), 1.0 * px, true)
	pen.draw_circle(c, (2.0 + 3.0 * _pulse) * px, _col(_hue + 0.5, 1.0))


# A butterfly: eight band beams each way from the centre line, the low
# bands nearest the middle, mirrored up and down; the trail spreads them.
func _draw_beams(pen: Node2D, s: Vector2, px: float) -> void:
	var c: Vector2 = s * 0.5
	var rows: int = 8
	var gap: float = s.y * 0.055
	for i in rows:
		var b: float = (_bands[i * 2] + _bands[i * 2 + 1]) * 0.5
		var length: float = s.x * 0.46 * clampf(b * (1.0 + 0.15 * float(i)), 0.02, 1.0)
		var col: Color = _col(_hue + float(i) / float(rows) * 0.6, _bright())
		var h: float = (1.6 + 2.4 * _pulse) * px
		for sy in [-1.0, 1.0]:
			var y: float = c.y + float(sy) * (float(i) + 0.5) * gap
			pen.draw_line(Vector2(c.x - length, y), Vector2(c.x + length, y), Color(col, 0.25), h * 3.0, true)
			pen.draw_line(Vector2(c.x - length, y), Vector2(c.x + length, y), col, h, true)
	var core: float = s.x * 0.5 * clampf(maxf(_peak_l, _peak_r), 0.02, 1.0)
	pen.draw_line(Vector2(c.x - core, c.y), Vector2(c.x + core, c.y), _col(_hue + 0.5, 1.0), 2.0 * px, true)
	pen.draw_circle(c, 3.0 * px + 5.0 * px * _pulse, _col(_hue + 0.25, 1.0))


# Two needles, mirrored, on one pivot; the trail fans them into a rainbow.
func _draw_needles(pen: Node2D, s: Vector2, px: float) -> void:
	var c := Vector2(s.x * 0.5, s.y * 0.96)
	var r: float = s.y * 0.86
	var pk: float = clampf(maxf(_peak_l, _peak_r), 0.0, 1.0)
	var a: float = lerpf(0.04, PI * 0.5 - 0.06, pk)
	# the peacock: one faint feather per band, fanned behind the needles
	for i in FREQ_BINS:
		var ang_b: float = -PI + PI * (float(i) + 0.5) / float(FREQ_BINS)
		var tip_b: Vector2 = c + Vector2(cos(ang_b), sin(ang_b)) * r * clampf(0.15 + _bands[i], 0.15, 1.0)
		pen.draw_line(c, tip_b, _col(_hue + float(i) / float(FREQ_BINS), 0.7 * _bright(), 0.6), 1.2 * px, true)
		pen.draw_circle(tip_b, 2.0 * px, _col(_hue + float(i) / float(FREQ_BINS) + 0.5, 1.0, 0.8))
	for side in [-1.0, 1.0]:
		var ang: float = -PI * 0.5 + float(side) * (PI * 0.5 - a)
		var tip: Vector2 = c + Vector2(cos(ang), sin(ang)) * r
		var col: Color = _col(_hue + (0.0 if float(side) < 0.0 else 0.5), _bright())
		pen.draw_line(c, tip, Color(col, 0.3), 6.0 * px, true)
		pen.draw_line(c, tip, col, 2.0 * px, true)
		pen.draw_circle(tip, 2.5 * px + 4.0 * px * _pulse, _col(_hue + 0.25, 1.0))
	pen.draw_circle(c, 5.0 * px, _col(_hue + 0.75, 1.0))


# Sixteen bands as thirty-two rays round a sun; the trail grows and turns them.
func _draw_sun(pen: Node2D, s: Vector2, px: float) -> void:
	var c: Vector2 = s * 0.5
	var unit: float = minf(s.x, s.y)
	var r_in: float = unit * (0.10 + 0.03 * _low)
	for i in FREQ_BINS * 2:
		var b: int = i if i < FREQ_BINS else FREQ_BINS * 2 - 1 - i
		var a: float = TAU * float(i) / float(FREQ_BINS * 2) + _t * 0.15
		var dir := Vector2(cos(a), sin(a))
		var len: float = unit * 0.30 * clampf(_bands[b], 0.03, 1.0)
		var col: Color = _col(_hue + float(b) / float(FREQ_BINS), _bright())
		pen.draw_line(c + dir * r_in, c + dir * (r_in + len), Color(col, 0.3), 7.0 * px, true)
		pen.draw_line(c + dir * r_in, c + dir * (r_in + len), col, 2.5 * px, true)
	pen.draw_arc(c, r_in * 0.8, 0.0, TAU, 64, _col(_hue + 0.5, 0.7 + 0.3 * _pulse), 1.5 * px, true)


# Two reels turning with the level; the tape flashes on the beat.
func _draw_reels(pen: Node2D, s: Vector2, px: float) -> void:
	var hub_r: float = minf(s.y * 0.40, s.x * 0.16)
	var cy: float = s.y * 0.5
	var hubs: Array[Vector2] = [Vector2(s.x * 0.30, cy), Vector2(s.x * 0.70, cy)]
	var rates: Array[float] = [0.8 + _peak_l * 4.0, 0.8 + _peak_r * 4.0]
	for h in 2:
		var hc: Vector2 = hubs[h]
		var rot: float = _t * rates[h]
		for k in 6:
			var a: float = rot + float(k) * PI / 3.0
			var dir := Vector2(cos(a), sin(a))
			pen.draw_line(hc + dir * hub_r * 0.22, hc + dir * hub_r * 0.92,
				_col(_hue + float(h) * 0.5 + float(k) / 12.0, _bright()), 2.0 * px, true)
		pen.draw_arc(hc, hub_r, 0.0, TAU, 64, _col(_hue + 0.25 + float(h) * 0.5, 0.6 + 0.4 * _energy), 1.5 * px, true)
	if _pulse > 0.3:
		var col: Color = _col(_hue + 0.6, _pulse)
		pen.draw_line(hubs[0] + Vector2(0, hub_r), hubs[1] + Vector2(0, hub_r), col, 2.0 * px, true)
		pen.draw_line(hubs[0] - Vector2(0, hub_r), hubs[1] - Vector2(0, hub_r), col, 2.0 * px, true)


# Rust embers rising through heat; the trail drifts up and shimmers.
func _draw_embers(pen: Node2D, s: Vector2, px: float) -> void:
	var base_h: float = accent.h
	for e in _embers:
		var p: Vector2 = (e["p"] as Vector2) * s
		var r: float = (1.2 + 2.2 * _low) * px
		pen.draw_circle(p, r * 2.4, _col(base_h + float(e["hue"]) + _hue * 0.15, 0.9, 0.25, 0.9))
		pen.draw_circle(p, r, _col(base_h + float(e["hue"]) + _hue * 0.15, 1.0, 1.0, 0.65))


# The paddle wheel; drops thrown off the bottom on the beat.
func _draw_wheel(pen: Node2D, s: Vector2, px: float) -> void:
	var c := Vector2(s.x * 0.5, s.y * 0.52)
	var r: float = minf(s.y * 0.40, s.x * 0.30)
	var rot: float = _t * (0.5 + _low * 2.4)
	for k in 8:
		var a: float = rot + float(k) * PI / 4.0
		var dir := Vector2(cos(a), sin(a))
		pen.draw_line(c + dir * r * 0.18, c + dir * r, _col(_hue + float(k) / 8.0, _bright()), 2.2 * px, true)
	pen.draw_arc(c, r, 0.0, TAU, 72, _col(_hue + 0.5, 0.7 + 0.3 * _energy), 1.6 * px, true)
	pen.draw_arc(c, r * 0.18, 0.0, TAU, 24, _col(_hue + 0.25, 1.0), 1.6 * px, true)
	var wl: float = c.y + r + 3.0 * px
	pen.draw_line(Vector2(0, wl), Vector2(s.x, wl), _col(_hue + 0.55, 0.5 + 0.5 * _low, 0.8), 1.2 * px, true)


# ── Draft 4 ─────────────────────────────────────────────────────────
# ALBUM IN DEPTH: the cover's own small 3D world, made once per cover.
func _album_step() -> void:
	if _am != "album_splat":
		if _art_vp != null:
			_art_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		return
	if _art_vp == null:
		_art_vp = SubViewport.new()
		_art_vp.name = "AlbumDepth"
		_art_vp.own_world_3d = true
		_art_vp.transparent_bg = true
		_art_vp.gui_disable_input = true
		_art_vp.size = Vector2i(16, 16)
		_art_cam = Camera3D.new()
		_art_cam.fov = 36.0
		_art_cam.near = 0.05
		_art_cam.far = 40.0
		_art_vp.add_child(_art_cam)
		_art_mm = MultiMeshInstance3D.new()
		_art_mat = ShaderMaterial.new()
		_art_mat.shader = ALBUM_SHADER
		_art_mm.material_override = _art_mat
		_art_mm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_art_vp.add_child(_art_mm)
		add_child(_art_vp)
		_art_cam.current = true
	if _art_dirty:
		_art_dirty = false
		_album_build()
	if _buf_size.x > 0 and _art_vp.size != _buf_size:
		_art_vp.size = _buf_size
	_art_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	# the camera drifts slowly round the cover at its own pace; the beat never moves it
	var aspect_vp: float = float(maxi(_buf_size.x, 1)) / float(maxi(_buf_size.y, 1))
	var half_h: float = 1.0 / maxf(_art_aspect, 0.01) if _art_aspect >= 1.0 else 1.0
	var half_w: float = 1.0 if _art_aspect >= 1.0 else _art_aspect
	var fit: float = maxf(half_h, half_w / maxf(aspect_vp, 0.01))
	var dist: float = fit / tan(deg_to_rad(_art_cam.fov * 0.5)) * 1.16
	var yaw: float = 0.30 * sin(_t * 0.061)
	var pitch: float = 0.13 * sin(_t * 0.043 + 1.3)
	var eye := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch)) * dist
	_art_cam.position = eye
	_art_cam.look_at(Vector3.ZERO, Vector3.UP)
	if _beat:
		_art_ring = 0.0
	_art_ring = minf(_art_ring + _dt * 0.95, 9.0)
	if _band_arr.size() != FREQ_BINS:
		_band_arr.resize(FREQ_BINS)
	for i in FREQ_BINS:
		_band_arr[i] = _bands[i]
	_art_mat.set_shader_parameter("clock", _t)
	_art_mat.set_shader_parameter("low_e", _low)
	_art_mat.set_shader_parameter("mid_e", _mid)
	_art_mat.set_shader_parameter("high_e", _high)
	_art_mat.set_shader_parameter("pulse", _pulse)
	_art_mat.set_shader_parameter("bands", _band_arr)
	_art_mat.set_shader_parameter("ring", _art_ring)
	# a cover keeps its colours; a dark mood only holds them back a little
	_art_mat.set_shader_parameter("hold", 1.0 - 0.25 * _moody() * (1.0 - _p_sat))
	_art_mat.set_shader_parameter("tint", Vector3(1.0, 1.0, 1.0) * (0.94 + 0.14 * _bright()))


## One splat per cover pixel at ALBUM_SIDE across: colour, depth (brightness,
## softened, so whole shapes stand forward), a random, distance from centre.
func _album_build() -> void:
	var img: Image = null
	if _art != null:
		img = _art.get_image()
	if img == null or img.is_empty():
		img = _album_field()
	else:
		img = img.duplicate() as Image
		if img.is_compressed():
			img.decompress()
		img.convert(Image.FORMAT_RGBA8)
	_art_aspect = float(img.get_width()) / maxf(1.0, float(img.get_height()))
	var w: int = ALBUM_SIDE
	var h: int = ALBUM_SIDE
	if _art_aspect >= 1.0:
		h = maxi(8, int(round(float(ALBUM_SIDE) / _art_aspect)))
	else:
		w = maxi(8, int(round(float(ALBUM_SIDE) * _art_aspect)))
	img.resize(w, h, Image.INTERPOLATE_CUBIC)
	var data: PackedByteArray = img.get_data()
	var lum := PackedFloat32Array()
	lum.resize(w * h)
	for i in w * h:
		lum[i] = (0.3 * float(data[i * 4]) + 0.59 * float(data[i * 4 + 1]) + 0.11 * float(data[i * 4 + 2])) / 255.0
	var soft: PackedFloat32Array = _box_blur(_box_blur(lum, w, h, 2), w, h, 2)
	var lo: float = 1.0
	var hi: float = 0.0
	for v in soft:
		lo = minf(lo, v)
		hi = maxf(hi, v)
	var span: float = maxf(hi - lo, 0.05)
	var cell: float = 2.0 / float(maxi(w, h))
	var buf := PackedFloat32Array()
	buf.resize(w * h * 20)
	var k: int = 0
	var rng := RandomNumberGenerator.new()
	rng.seed = 0xA1B0
	for y in h:
		for x in w:
			var i: int = y * w + x
			var px: float = (float(x) + 0.5 - float(w) * 0.5) * cell
			var py: float = (float(h) * 0.5 - float(y) - 0.5) * cell
			# a 3x4 transform, row-major (MultiMesh's own buffer layout): scale `cell`, at (px, py, 0)
			buf[k] = cell
			buf[k + 3] = px
			buf[k + 5] = cell
			buf[k + 7] = py
			buf[k + 10] = cell
			buf[k + 12] = float(data[i * 4]) / 255.0
			buf[k + 13] = float(data[i * 4 + 1]) / 255.0
			buf[k + 14] = float(data[i * 4 + 2]) / 255.0
			buf[k + 15] = float(data[i * 4 + 3]) / 255.0
			buf[k + 16] = (soft[i] - lo) / span
			buf[k + 17] = rng.randf()
			buf[k + 18] = Vector2(px, py).length()
			buf[k + 19] = lum[i]
			k += 20
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	var quad := QuadMesh.new()
	quad.size = Vector2(1.0, 1.0)
	mm.mesh = quad
	mm.instance_count = w * h
	mm.buffer = buf
	_art_mm.multimesh = mm


## No cover on this machine: a field of the mood's own light to stand up instead.
func _album_field() -> Image:
	var n: int = 64
	var img := Image.create(n, n, false, Image.FORMAT_RGBA8)
	for y in n:
		for x in n:
			var u := Vector2((float(x) + 0.5) / float(n) - 0.5, (float(y) + 0.5) / float(n) - 0.5)
			var r: float = u.length() * 2.0
			var ang: float = atan2(u.y, u.x)
			var v: float = clampf(1.05 - r, 0.0, 1.0) * (0.55 + 0.45 * sin(ang * 5.0 + r * 9.0))
			img.set_pixel(x, y, _col(r * 0.5 + ang / TAU * 0.3, 0.25 + 0.75 * v))
	return img


func _box_blur(src: PackedFloat32Array, w: int, h: int, r: int) -> PackedFloat32Array:
	var tmp := PackedFloat32Array()
	tmp.resize(w * h)
	var out := PackedFloat32Array()
	out.resize(w * h)
	for y in h:
		for x in w:
			var acc: float = 0.0
			var n: int = 0
			for d in range(-r, r + 1):
				var xx: int = clampi(x + d, 0, w - 1)
				acc += src[y * w + xx]
				n += 1
			tmp[y * w + x] = acc / float(n)
	for y in h:
		for x in w:
			var acc2: float = 0.0
			var n2: int = 0
			for d in range(-r, r + 1):
				var yy: int = clampi(y + d, 0, h - 1)
				acc2 += tmp[yy * w + x]
				n2 += 1
			out[y * w + x] = acc2 / float(n2)
	return out


func _draw_album(pen: Node2D, s: Vector2, _px: float) -> void:
	if _art_vp == null:
		return
	pen.draw_texture_rect(_art_vp.get_texture(), Rect2(Vector2.ZERO, s), false)


# CARNIVAL MASK (Por Puesto): a mask made of the spectrum, mirrored down its
# middle; three painted rims in the jungle colours, a crest of feathers from
# the highs, the eyes lit by the beat. The trail grows its old faces back
# into the smoke.
func _draw_mask(pen: Node2D, s: Vector2, px: float) -> void:
	var c := Vector2(s.x * 0.5, s.y * 0.54)
	var unit: float = minf(s.x, s.y) * 0.34 * (0.92 + 0.10 * _low)
	var n: int = 48
	for rim in 3:
		var scale: float = 1.0 - float(rim) * 0.17
		var right := PackedVector2Array()
		for j in range(n + 1):
			var th: float = -PI * 0.5 + PI * float(j) / float(n)          # chin (bottom) to crown (top), right side
			var b: float = _bands[clampi(int(float(j) / float(n) * float(FREQ_BINS)), 0, FREQ_BINS - 1)]
			# a mask's line: wide at the cheeks, a point at the chin, a brow
			var base: float = 0.78 + 0.22 * cos(th * 2.0) - 0.18 * maxf(0.0, -sin(th)) * maxf(0.0, -sin(th))
			var r: float = unit * scale * (base + 0.22 * b)
			right.append(c + Vector2(cos(th) * r * 0.82, -sin(th) * r * 1.08))
		var pts := PackedVector2Array()
		for j in range(right.size() - 1, -1, -1):
			var p: Vector2 = right[j]
			pts.append(Vector2(2.0 * c.x - p.x, p.y))
		pts.append_array(right)
		var col: Color = _col(float(rim) / 3.0 + _hue * 0.4, _bright() * (1.0 - 0.12 * float(rim)))
		var cols := PackedColorArray()
		cols.resize(pts.size())
		cols.fill(Color(col, 0.9))
		_glow_line(pen, pts, cols, (2.2 - 0.4 * float(rim)) * px)
	# the crest: feathers from the highs, mirrored
	for f in 7:
		var b2: float = _bands[clampi(9 + f, 0, FREQ_BINS - 1)]
		var a: float = -PI * 0.5 + (float(f) - 3.0) * 0.17
		var base_p := c + Vector2((float(f) - 3.0) * unit * 0.09, -unit * 0.95)
		var tip := base_p + Vector2(cos(a), sin(a)) * unit * (0.18 + 0.55 * b2)
		pen.draw_line(base_p, tip, _col(0.55 + float(f) * 0.06 + _hue * 0.4, _bright(), 0.85), (1.6 + 1.2 * b2) * px, true)
	# the eyes: almonds, dark inside, lit with the beat
	for side: float in [-1.0, 1.0]:
		var e := c + Vector2(side * unit * 0.30, -unit * 0.12)
		var eye := PackedVector2Array()
		for j in range(25):
			var t2: float = TAU * float(j) / 24.0
			eye.append(e + Vector2(cos(t2) * unit * 0.15, sin(t2) * unit * 0.065 * (1.0 + 0.35 * absf(cos(t2)))))
		var lit: float = 0.25 + 0.75 * _pulse
		pen.draw_colored_polygon(eye, Color(0.0, 0.0, 0.0, 0.7))
		pen.draw_polyline(eye, _col(0.33 + _hue * 0.4, 0.6 + 0.4 * lit, 0.6 + 0.4 * lit), (1.4 + 1.6 * _pulse) * px, true)
		pen.draw_circle(e, unit * 0.022 * (0.6 + 1.6 * _pulse), _col(0.1, 1.0, lit))


# COLOUR CYCLE (SCUMM, the 256-colour register): bands of light across the
# frame, each lit by its own part of the spectrum, their colours stepping
# round a ramp the way that era's waterfalls and sunsets cycled their paint.
func _draw_cycle(pen: Node2D, s: Vector2, px: float) -> void:
	_cyc += _dt * (5.0 + 9.0 * _energy)
	var rows: int = 28
	var ramp: int = 16
	var step: int = int(_cyc)
	var hgt: float = s.y / float(rows)
	for r in rows:
		var u: float = float(r) / float(rows - 1)
		var b: float = _bands[clampi(int((1.0 - u) * float(FREQ_BINS)), 0, FREQ_BINS - 1)]
		var idx: int = (r + step) % ramp
		var col: Color = _col(float(idx) / float(ramp), (0.22 + 0.60 * b) * _bright())
		pen.draw_rect(Rect2(0.0, float(r) * hgt, s.x, hgt + 1.0), col)
	# the waterfall: a column whose colours run down twice as fast, wider with the bass
	var wf: float = s.x * (0.08 + 0.06 * _low)
	var x0: float = s.x * 0.5 - wf * 0.5
	var cells: int = rows * 2
	var ch: float = s.y / float(cells)
	for r2 in cells:
		var idx2: int = posmod(r2 - step * 2, ramp)
		pen.draw_rect(Rect2(x0, float(r2) * ch, wf, ch + 1.0), _col(float(idx2) / float(ramp) + 0.5, 0.65 + 0.35 * _bright()))
	if _pulse > 0.4:
		pen.draw_rect(Rect2(0.0, 0.0, s.x, s.y), Color(1.0, 1.0, 1.0, 0.06 * _pulse), false, 3.0 * px)


func _draw_sparks(pen: Node2D, s: Vector2, px: float) -> void:
	for sp in _sparks:
		var life: float = float(sp["life"])
		var p: Vector2 = (sp["p"] as Vector2) * s
		pen.draw_circle(p, (1.0 + 2.0 * life) * px, _col(_hue + float(sp["hue"]), 1.0, life))
