extends RefCounted
# FacePlay.gd — draft 1 (2026-12-23)
# ════════════════════════════════════════════════════════════════
# How a face behaves between and under the words: where the eyes go, when
# the lids fall, which syllable gets a nod or a brow, what a listener does
# while somebody else talks. Portrait3D owns one per figure with a moving
# face and calls step() every frame; it answers with morph weights and the
# turn of the head and the eyes (radians).
#
# The habits are the ones people have:
#   · eyes jump (a twentieth of a second) and then hold; the head follows a
#     quarter of the way, slowly
#   · a speaker looks away to begin and in the breaks, and back at the end;
#     a listener stays on the speaker and glances off now and then
#   · lids fall faster than they rise, mostly at a break in the talk or with
#     a jump of the eyes, now and then twice
#   · nods and brows land on the syllables that stand out in the recording
#     (LipSync's `beats`, written by tools/voice/lipsync.py)
#   · nothing is ever quite still, and no two sides move quite alike
#
# Draft 2 targets: a table of habits per character (John barely nods,
# Frasier's brows never rest), looks that follow what the line names.
# ════════════════════════════════════════════════════════════════

enum { IDLE, SPEAK, LISTEN, THINK }

const D := PI / 180.0
## mood → the resting face. `mouth` rows shrink while the lips are speaking.
const FACES := {
	"happy":     {"smile": 0.62, "smirk": 0.20, "squint": 0.22, "brow_l": 0.10},
	"sad":       {"sad": 0.62, "brow_in": 0.35, "blink": 0.08},
	"tired":     {"sad": 0.22, "blink": 0.24, "brow_in": 0.10},
	"angry":     {"angry": 0.62, "brow_down": 0.35, "squint": 0.20},
	"surprised": {"surprised": 0.55, "wide": 0.35, "brow_l": 0.25, "brow_r": 0.30},
	"nervous":   {"brow_in": 0.55, "sad": 0.18, "wide": 0.20},
	# for people in a scene (chapters 2 and 3)
	"wry":       {"smirk": 0.55, "smile": 0.12, "squint": 0.10, "brow_l": 0.12},
	"served":    {"smile": 0.60, "brow_l": 0.10, "brow_r": 0.10, "wide": 0.06},      # the smile that comes with the menu: the eyes stay out of it
	"firm":      {"angry": 0.30, "brow_down": 0.22, "squint": 0.12},
	"asleep":    {"blink": 0.97, "sad": 0.06},
}
const LIPS_IN := ["smile", "smirk", "sad", "angry", "surprised"]     # these also shape the mouth
## mood → how big the moves are, how often the eyes leave, how low the head sits (degrees)
const ENERGY := {"happy": 1.15, "sad": 0.6, "tired": 0.5, "angry": 1.25, "surprised": 1.2, "nervous": 1.1, "asleep": 0.15}
const HEAD_REST := {"sad": 3.0, "tired": 3.5, "angry": 2.0, "happy": -1.0}

var role: int = IDLE
var mood: String = "neutral"
var temper: float = 1.0                 # a character's own size of movement
var calm: float = 0.0                   # 0 a portrait that has to hold a line alone .. 1 somebody in a scene, who listens and stays put
var side: float = 0.0                   # -1 / +1: which way the other one stands (screen left / right)
var track: Dictionary = {}              # the line being heard, whoever says it
var at: float = 0.0                     # seconds into it
var head := Vector3.ZERO                # pitch (down +), yaw, roll
var eyes := Vector2.ZERO                # pitch (down +), yaw, inside the head

var _rng := RandomNumberGenerator.new()
var _t := 0.0
var _seed := 0.0
var _was := 0.0
var _role_was := IDLE
var _gaze := Vector2.ZERO               # where the eyes are going, head and eyes together
var _gaze_now := Vector2.ZERO
var _hold := 0.6
var _away := false
var _pose := Vector3.ZERO               # the head's own resting place, changed between phrases
var _pose_now := Vector3.ZERO
var _turn_now := Vector2.ZERO
var _nods: Array = []                   # [age, strength, sign]
var _brows: Array = []                  # [age, strength, left share, right share]
var _lid_t := 1.5                       # seconds to the next blink
var _lid := -1.0                        # inside a blink: its age
var _again := false
var _end_brow := 0.0


func _init(s: int = 0) -> void:
	_rng.seed = s if s != 0 else randi()
	_seed = _rng.randf() * 100.0


## morph name → weight, for everything but the v_* shapes
func step(dt: float) -> Dictionary:
	_t += dt
	var e: float = float(ENERGY.get(mood, 1.0)) * temper
	if role != _role_was:
		_role_was = role
		_was = -1.0
		if role == SPEAK:                    # to begin, a glance to where the words are
			if _rng.randf() > calm:
				_look_off(0.45 + 0.4 * _rng.randf())
		elif role == LISTEN:
			_look_back()
		elif role == THINK:
			_look_off(1.6)
	_hear(e)
	_wander(dt)
	var out := _face(e)
	_lids(dt, out)
	_move(dt, e)
	return out


# ── the line's own events ───────────────────────────────────────

func _hear(e: float) -> void:
	if role == IDLE or track.is_empty():
		return
	if at < _was:
		_was = -1.0
	for b: Array in track.get("beats", []):
		var t0: float = float(b[0]) - 0.06
		if t0 > _was and t0 <= at:
			_beat(float(b[1]), e)
	for g: Array in track.get("gaps", []):
		var t1: float = float(g[0])
		if t1 > _was and t1 <= at:
			_break(float(g[1]) - t1)
	var end: float = float(track.get("end", 0.0))
	if end > _was and end <= at:
		_break(0.6)
		if role == SPEAK:
			_look_back()                      # the turn is handed over with a look
	if role == SPEAK and bool(track.get("asks", false)) and end - 0.55 > _was and end - 0.55 <= at:
		_end_brow = 1.0
	_was = at


func _beat(s: float, e: float) -> void:
	match role:
		SPEAK:
			if _rng.randf() < (0.35 + 0.6 * s) * (1.0 - 0.8 * calm):
				_nods.append([0.0, s * e * _rng.randf_range(0.75, 1.15) * (1.0 - 0.45 * calm), 1.0 if _rng.randf() < 0.85 else -0.7])
			if s > 0.6 and _rng.randf() < 0.5:
				var tilt := _rng.randf()
				_brows.append([0.0, s * e * _rng.randf_range(0.35, 0.75), 1.0 if tilt < 0.7 else 0.35, 1.0 if tilt > 0.25 else 0.4])
		LISTEN:
			if s > 0.9 and _rng.randf() < 0.18:
				_brows.append([-0.18, 0.28 * e, 1.0, 0.8])
		THINK:
			if s > 0.75 and _rng.randf() < 0.45:
				_brows.append([0.0, -0.45 * s, 1.0, 1.0])          # drawn together, not up


func _break(length: float) -> void:
	if role == SPEAK or role == THINK:
		_pose = Vector3(_rng.randf_range(-1.4, 1.8), _rng.randf_range(-3.6, 3.6), _rng.randf_range(-2.8, 2.8))
		if _rng.randf() < 0.65:
			_blink_now()
		_pose *= 1.0 - 0.6 * calm
		if length > 0.22 and _rng.randf() < 0.55 * (1.0 - 0.85 * calm):
			_look_off(minf(length + 0.25, 1.1))
	elif role == LISTEN:
		if _rng.randf() < 0.45 * (1.0 - 0.6 * calm):              # yes, go on
			_nods.append([-0.12, 0.75, 1.0])
			if _rng.randf() < 0.4:
				_nods.append([-0.50, 0.5, 1.0])
		if _rng.randf() < 0.4:
			_blink_now()


# ── the eyes ────────────────────────────────────────────────────

func _look_off(s: float) -> void:
	_away = true
	_hold = s
	var up := _rng.randf() < 0.45
	var x := _rng.randf_range(7.0, 15.0) * (1.0 if _rng.randf() < 0.5 else -1.0)
	if side != 0.0 and _rng.randf() < 0.65:
		x = -absf(x) * signf(side)              # away from the other one
	if role == THINK:
		up = _rng.randf() < 0.3
	_jump(Vector2(_rng.randf_range(-9.0, -4.0) if up else _rng.randf_range(3.0, 11.0), x))


func _look_back() -> void:
	_away = false
	_hold = _rng.randf_range(0.7, 2.2)
	_jump(Vector2(_rng.randf_range(-0.6, 1.2), side * 5.0 + _rng.randf_range(-1.6, 1.6)))


func _jump(to: Vector2) -> void:
	var far := to.distance_to(_gaze)
	_gaze = to
	if far > 9.0 and _rng.randf() < 0.55:
		_blink_now()


func _wander(dt: float) -> void:
	_hold -= dt
	if _hold > 0.0:
		return
	if _away:
		_look_back()
		return
	var leave: float = {SPEAK: 0.22, LISTEN: 0.10, THINK: 0.60, IDLE: 0.16}[role]
	if mood == "nervous":
		leave += 0.25
	leave *= 1.0 - 0.8 * calm
	if _rng.randf() < leave:
		_look_off(_rng.randf_range(0.35, 1.0) if role != THINK else _rng.randf_range(1.2, 2.6))
	else:                                    # one eye, the other, the mouth: a small hop
		_hold = _rng.randf_range(0.35, 1.7) * (1.0 + 1.6 * calm)
		_gaze = Vector2(_rng.randf_range(-0.8, 2.4), side * 5.0 + _rng.randf_range(-2.4, 2.4)) * (1.0 - 0.4 * calm)


# ── the lids ────────────────────────────────────────────────────

func _blink_now() -> void:
	if _lid < 0.0:
		_lid = 0.0
		_again = _rng.randf() < 0.12
		_lid_t = _rng.randf_range(2.2, 6.0) * (0.75 if role == SPEAK else 1.0) * (0.6 if mood == "nervous" else 1.0)


func _lids(dt: float, out: Dictionary) -> void:
	_lid_t -= dt
	if _lid_t < 0.0:
		_blink_now()
	var shut := 0.0
	if _lid >= 0.0:
		_lid += dt
		var slow: float = 1.5 if mood in ["tired", "sad"] else 1.0
		var a := 0.075 * slow
		var b := a + 0.035 * slow
		var c := b + 0.19 * slow
		if _lid < a:
			shut = smoothstep(0.0, a, _lid)
		elif _lid < b:
			shut = 1.0
		elif _lid < c:
			shut = 1.0 - smoothstep(0.0, 1.0, sqrt((_lid - b) / (c - b)))
		else:
			_lid = -1.0
			if _again:
				_again = false
				_lid = -1.0
				_lid_t = minf(_lid_t, 0.09)
	# the upper lid rides on the eye: down with it, up with it
	var rest: float = float(out.get("blink", 0.0)) + clampf(eyes.x / D, 0.0, 16.0) * 0.020
	out["wide"] = float(out.get("wide", 0.0)) * (1.0 - shut) + clampf(-eyes.x / D, 0.0, 14.0) * 0.014 * (1.0 - shut)
	out["blink"] = lerpf(minf(rest, 0.7), 1.0, shut)
	out["squint"] = float(out.get("squint", 0.0)) * (1.0 - shut)
	out["brow_down"] = float(out.get("brow_down", 0.0)) + 0.10 * shut


# ── the resting face, and what the beats add ────────────────────

func _face(e: float) -> Dictionary:
	var out: Dictionary = {}
	var breath := 0.92 + 0.10 * sin(_t * 0.53 + _seed) + 0.05 * sin(_t * 1.31 + _seed * 2.0)
	for m: String in FACES.get(mood, {}):
		var v: float = float(FACES[mood][m]) * breath
		if role == SPEAK and at < float(track.get("end", 0.0)) and m in LIPS_IN:
			v *= 0.5
		out[m] = v
	var bl := 0.04 + 0.04 * sin(_t * 0.37 + _seed * 3.0)
	var br := 0.04 + 0.04 * sin(_t * 0.31 + _seed * 5.0)
	var down := 0.0
	for i in range(_brows.size() - 1, -1, -1):
		var b: Array = _brows[i]
		var a: float = b[0]
		if a > 0.95:
			_brows.remove_at(i)
			continue
		var p: float = smoothstep(0.0, 0.12, a) * (1.0 - smoothstep(0.30, 0.92, a))
		if float(b[1]) < 0.0:
			down -= float(b[1]) * p
		else:
			bl += float(b[1]) * p * float(b[2])
			br += float(b[1]) * p * float(b[3])
	if _end_brow > 0.0:
		var q := minf(1.0, 4.0 * (1.0 - _end_brow)) * smoothstep(0.0, 0.35, _end_brow)
		bl += 0.55 * q * e
		br += 0.45 * q * e
	if role == THINK:
		out["brow_in"] = float(out.get("brow_in", 0.0)) + 0.16
		down += 0.14
	out["brow_l"] = clampf(float(out.get("brow_l", 0.0)) + bl, 0.0, 1.0)
	out["brow_r"] = clampf(float(out.get("brow_r", 0.0)) + br, 0.0, 1.0)
	out["brow_down"] = float(out.get("brow_down", 0.0)) + down
	return out


# ── the head ────────────────────────────────────────────────────

func _move(dt: float, e: float) -> void:
	_end_brow = maxf(0.0, _end_brow - dt * 0.9)
	var nod := 0.0
	var rise := lerpf(0.13, 0.24, calm)
	for i in range(_nods.size() - 1, -1, -1):
		_nods[i][0] = float(_nods[i][0]) + dt
		var a: float = _nods[i][0]
		if a > 1.6:
			_nods.remove_at(i)
		elif a > 0.0:                        # down on the syllable, up again slower
			nod += float(_nods[i][1]) * float(_nods[i][2]) * (a / rise) * exp(1.0 - a / rise)
	for b: Array in _brows:
		b[0] = float(b[0]) + dt
	_pose_now = _pose_now.lerp(_pose if role in [SPEAK, THINK] else _pose * 0.35, 1.0 - exp(-2.6 * dt))
	_gaze_now = _gaze_now.lerp(_gaze, 1.0 - exp(-38.0 * dt))         # the jump
	_turn_now = _turn_now.lerp(_gaze * 0.28, 1.0 - exp(-4.5 * dt))    # the head comes after
	var life: float = (1.0 if role == SPEAK else 0.6) * e * (1.0 - 0.72 * calm)
	var drift := Vector3(
		0.75 * sin(_t * 0.61 + _seed) + 0.35 * sin(_t * 1.73 + _seed * 2.3),
		1.05 * sin(_t * 0.43 + _seed * 1.7) + 0.45 * sin(_t * 1.21 + _seed * 3.1),
		0.65 * sin(_t * 0.37 + _seed * 2.9) + 0.25 * sin(_t * 1.07 + _seed * 0.7)) * life * 1.35
	var h := drift + _pose_now * e + Vector3(_turn_now.x + nod * 2.9 + float(HEAD_REST.get(mood, 0.0)), _turn_now.y, 0.0)
	if _end_brow > 0.0:
		h.z += 2.0 * smoothstep(0.0, 0.5, _end_brow) * (1.0 if _seed > 50.0 else -1.0)
	head = h * D
	# the eyes keep their aim while the head moves under them
	var jit := Vector2(sin(_t * 7.3 + _seed), sin(_t * 9.1 + _seed * 2.0)) * 0.12 * (1.0 - 0.7 * calm)
	eyes = Vector2(clampf(_gaze_now.x - (h.x - float(HEAD_REST.get(mood, 0.0)) * 0.6), -14.0, 16.0), clampf(_gaze_now.y - h.y, -20.0, 20.0)) * D + jit * D
