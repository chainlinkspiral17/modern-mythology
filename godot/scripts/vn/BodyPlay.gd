extends RefCounted
## BodyPlay — what a hero's body does while it stands, works and talks
## (draft 1, 2026-12-23). Needs the bones of tools/figure/rig_body.py; the face
## stays with FacePlay. Andy: "If you can animate the 3D models of the
## characters with the humanoit, that's great, too."
##
##   var body := BodyPlay.new()
##   if body.wear(skeleton):
##       body.hand("r", {"at": Vector3(...), "fingers": Vector3(0, 0, 1), "palm": Vector3.DOWN, "curl": 0.2})
##       body.step(delta)                    # every frame
##
## Places are in the figure's own metres: it faces +z, its left is +x, feet at 0.
## A hand without an order hangs. Orders are eased into, never jumped to.

const EASE := 5.0
const SIDES := ["l", "r"]
## a hand that has something in it and stays where the model was made holding it
const HOLDS := {"frasier_temple": "l"}

var talking := 0.0               ## 0..1: how loud the voice is right now; the free hand and the chest follow it
var lean := Vector2.ZERO         ## x to the left, y forward, in metres at the shoulders
var turn := 0.0                  ## how far the chest turns to the left, radians
var clock := 0.0
var hold := ""                   ## "l" or "r": that hand keeps its place at the hip
var seat := -1.0                 ## the height of what it sits on, or below 0: it stands
var knees := 0.10                ## how far apart, sitting (0.3 straddles a stool)
var feet_out := 0.36             ## how far before the seat its feet stand
var feet_up := 0.0               ## on a foot ring
var pace := 0.0                  ## walking, metres a second; whoever moves the figure says how fast
var nod := 0.0                   ## the head bent to the work, radians

var _sk: Skeleton3D
var _id: Dictionary = {}
var _rest: Dictionary = {}       # bone -> where it sits at rest
var _up: Dictionary = {}         # bone -> its parent
var _rot: Dictionary = {}        # bone -> its turn in the figure's space, this frame
var _pos: Dictionary = {}
var _want: Dictionary = {"l": {}, "r": {}}
var _now: Dictionary = {"l": {}, "r": {}}
var _beat: Dictionary = {"l": 0.0, "r": 0.0}
var _loud := 0.0
var _lean := Vector2.ZERO
var _turn := 0.0
var _nod := 0.0
var _seed := 0.0
var _sit := 0.0
var _seat := 0.5
var _go := 0.0
var _phase := 0.0


func wear(skeleton: Skeleton3D, seed_: float = 0.0) -> bool:
	_sk = skeleton
	_seed = seed_
	if _sk == null or _sk.find_bone("arm_l") < 0:
		return false
	for i in _sk.get_bone_count():
		var n := _sk.get_bone_name(i)
		_id[n] = i
		_rest[n] = _sk.get_bone_global_rest(i).origin
		var p := _sk.get_bone_parent(i)
		_up[n] = "" if p < 0 else _sk.get_bone_name(p)
	for s: String in SIDES:
		_now[s] = _hanging(s)
	return true


## tell a hand where to be. Keys: at (the wrist), fingers (where they point),
## palm (where it looks), curl 0..1, elbow (which way it points), {} lets it hang
func hand(side: String, order: Dictionary) -> void:
	_want[side] = order


func where(bone: String) -> Vector3:
	return _pos.get(bone, _rest.get(bone, Vector3.ZERO))


func _hanging(s: String) -> Dictionary:
	var x := 1.0 if s == "l" else -1.0
	var w: Vector3 = _rest["hand_" + s]
	return {"at": w + Vector3(-0.035 * x, -0.005, 0.02), "fingers": Vector3(0.02 * x, -1.0, 0.16), "palm": Vector3(-1.0 * x, 0.0, -0.15), "curl": 0.28, "elbow": Vector3(0.35 * x, 0.0, -1.0)}


func step(delta: float) -> void:
	if _sk == null:
		return
	clock += delta
	var t := clock + _seed
	_loud = lerpf(_loud, talking, 1.0 - exp(-(14.0 if talking > _loud else 4.0) * delta))
	_lean = _lean.lerp(lean, 1.0 - exp(-2.5 * delta))
	_turn = lerpf(_turn, turn, 1.0 - exp(-2.5 * delta))
	_nod = lerpf(_nod, nod, 1.0 - exp(-3.0 * delta))
	# weight from foot to foot, breath, and a little push with the voice
	var shift := sin(t * 0.37) * 0.6 + sin(t * 0.23 + 1.7) * 0.4
	var breath := sin(t * 1.45)
	_sit = lerpf(_sit, 1.0 if seat >= 0.0 else 0.0, 1.0 - exp(-4.0 * delta))
	if seat >= 0.0:
		_seat = seat
	_go = lerpf(_go, pace, 1.0 - exp(-6.0 * delta))
	_phase = fposmod(_phase + delta * _go / 1.36, 1.0)              # two steps to 1.36 m
	var walk := clampf(_go / 1.1, 0.0, 1.0)
	shift *= (1.0 - _sit * 0.8) * (1.0 - walk)
	var hips := Vector3(shift * 0.012 + _lean.x * 0.35, -absf(shift) * 0.004 - _lean.y * 0.03, _lean.y * 0.10 * (1.0 - _sit))
	hips += Vector3(sin(_phase * TAU) * 0.018, -0.022 + cos(_phase * TAU * 2.0) * 0.016, 0.0) * walk
	hips.y += (_seat + 0.085 - (_rest["hips"] as Vector3).y) * _sit
	_rot.clear()
	_pos.clear()
	_put("root", Basis.IDENTITY)
	_pos["hips"] = _rest["hips"] + hips
	_rot["hips"] = Basis.from_euler(Vector3(_lean.y * 0.5, _turn * 0.15, shift * 0.022))
	if walk > 0.01:                          # the hips turn with the leg that goes, the chest against it
		_rot["hips"] = (_rot["hips"] as Basis) * Basis.from_euler(Vector3(0.03, cos(_phase * TAU) * 0.10, sin(_phase * TAU) * 0.03) * walk)
	_put("spine", (_rot["hips"] as Basis) * Basis.from_euler(Vector3(_lean.y * 0.75, _turn * 0.35, -shift * 0.03 - _lean.x * 0.9)))
	_put("chest", (_rot["spine"] as Basis) * Basis.from_euler(Vector3(_lean.y * 0.55 - breath * 0.008 + _loud * 0.012, _turn * 0.5, -shift * 0.006 - _lean.x * 0.5)))
	# the head stays level over all that; FacePlay turns it afterwards through the pose it sets
	for s: String in SIDES:
		_arm(s, delta, breath, t)
		_leg(s)
	for b: String in _rot:
		if b == "root":
			continue
		var p: String = _up[b]
		_sk.set_bone_pose_rotation(_id[b], ((_rot[p] as Basis).inverse() * (_rot[b] as Basis)).get_rotation_quaternion())
	_sk.set_bone_pose_position(_id["hips"], _pos["hips"] - _pos["root"])


## the turn that keeps a head level; Portrait3D multiplies its own look on top
func level() -> Basis:
	return (_rot.get("chest", Basis.IDENTITY) as Basis).inverse() * Basis.from_euler(Vector3(_nod, 0, 0))


func _put(b: String, r: Basis) -> void:
	var p: String = _up[b]
	_rot[b] = r
	_pos[b] = _rest[b] if p == "" else (_pos[p] as Vector3) + (_rot[p] as Basis) * ((_rest[b] as Vector3) - (_rest[p] as Vector3))


## a cloth over a counter: small round strokes that wander, the weight coming
## along. `top` is the counter's height, `out` how far away the work is
func wipe(side: String, top: float, out: float = 0.40, pace: float = 1.0) -> void:
	var x := 1.0 if side == "l" else -1.0
	var t := (clock + _seed) * pace
	var rest := smoothstep(0.55, 0.9, sin(t * 0.31) * 0.6 + sin(t * 0.17 + 2.0) * 0.4)      # now and then the hand just lies there
	var r := 0.055 * (1.0 - rest)
	var mid := Vector3((-0.10 + sin(t * 0.43) * 0.10) * -x, top + 0.052, out + sin(t * 0.29 + 0.8) * 0.04)
	var at := mid + Vector3(cos(t * 4.2) * r * 1.5, 0.0, sin(t * 4.2) * r)
	hand(side, {"at": at, "fingers": Vector3(-0.62 * x, -0.10, 0.75), "palm": Vector3(0, -1, 0.05), "curl": 0.16, "ease": 14.0})
	lean = Vector2(-x * 0.012 + (at.x - mid.x) * 0.12, 0.075 + (at.z - out) * 0.25)
	turn = x * -0.10 + (at.x - mid.x) * 0.5
	nod = 0.30 * (1.0 - rest) * (1.0 - smoothstep(0.02, 0.2, _loud)) * smoothstep(-0.2, 0.5, sin(t * 0.47 + 1.0))      # eyes on the work, up again to talk


## a hand laid flat on something
func lay(side: String, at: Vector3, fingers := Vector3(0, 0, 1), curl := 0.12) -> void:
	hand(side, {"at": at + Vector3(0, 0.045, 0), "fingers": fingers + Vector3(0, -0.08, 0), "palm": Vector3.DOWN, "curl": curl})


static func _frame(along: Vector3, side: Vector3) -> Basis:
	var a := along.normalized()
	var c := a.cross(side).normalized()
	return Basis(a, c.cross(a).normalized(), c)


func _arm(s: String, delta: float, breath: float, t: float) -> void:
	var x := 1.0 if s == "l" else -1.0
	var chest: Basis = _rot["chest"]
	var order: Dictionary = _want[s]
	var goal := _hanging(s)
	if s == hold:                             # what it holds hangs from the hips, so the hand goes with them
		var wr: Vector3 = _rest["hand_" + s]
		var hp: Basis = _rot["hips"]
		order = {"at": (_pos["hips"] as Vector3) + hp * (wr - (_rest["hips"] as Vector3)), "fingers": hp * ((_rest["fing2_" + s] as Vector3) - wr), "palm": hp * Vector3(-x, 0, -0.1), "curl": 0.0, "ease": 60.0}
	goal.merge(order, true)
	if order.has("at") and not order.has("elbow"):          # elbows go back and out, and down for a hand held high
		goal["elbow"] = Vector3(0.45 * x, -0.25 - maxf(0.0, (order["at"] as Vector3).y - 1.1) * 3.0, -0.8)
	if order.is_empty():                      # a hanging arm goes with the body, and lifts when the voice does
		var pull: Vector3 = (_pos["chest"] as Vector3) - (_rest["chest"] as Vector3)
		if _sit > 0.01:                       # sitting, a free hand lies on its thigh
			goal["at"] = (goal["at"] as Vector3).lerp(Vector3((0.13 + knees * 0.35) * x, _seat + 0.21, 0.24), _sit)
			goal["fingers"] = (goal["fingers"] as Vector3).lerp(Vector3(-0.25 * x, -0.12, 1.0), _sit)
			goal["palm"] = (goal["palm"] as Vector3).lerp(Vector3(-0.1 * x, -1.0, 0.0), _sit)
			pull *= 1.0 - _sit
		var gait := clampf(_go / 1.1, 0.0, 1.0)
		goal["at"] = (goal["at"] as Vector3) + Vector3(0, 0.03, -cos(_phase * TAU) * 0.17 * -x) * gait
		goal["at"] = (goal["at"] as Vector3) + pull * 0.8 + Vector3(sin(t * 0.61 + x) * 0.006, 0, sin(t * 0.53 + x * 2.0) * 0.008)
		if s == ("r" if fmod(t, 14.0) < 8.0 else "l"):
			_beat[s] = lerpf(_beat[s], smoothstep(0.12, 0.6, _loud), 1.0 - exp(-3.0 * delta))
		else:
			_beat[s] = lerpf(_beat[s], 0.0, 1.0 - exp(-2.0 * delta))
		var b: float = _beat[s]
		goal["at"] = (goal["at"] as Vector3).lerp(Vector3(0.24 * x, 1.10 + sin(t * 2.3) * 0.02 + _loud * 0.03, 0.26 + sin(t * 1.7) * 0.02), b * 0.85)
		goal["fingers"] = (goal["fingers"] as Vector3).lerp(Vector3(-0.35 * x, 0.25 + _loud * 0.2, 1.0), b)
		goal["palm"] = (goal["palm"] as Vector3).lerp(Vector3(-0.75 * x, 0.65, 0.1), b)
	var k := 1.0 - exp(-float(order.get("ease", EASE)) * delta)
	var n: Dictionary = _now[s]
	for key: String in ["at", "fingers", "palm", "curl", "elbow"]:
		n[key] = lerp(n[key], goal[key], k)
	# the shoulder gives a little toward a hand that reaches
	var sh := "clav_" + s
	var reach := ((n["at"] as Vector3) - (_rest["arm_" + s] as Vector3))
	_put(sh, chest * Basis.from_euler(Vector3(0, -x * clampf(reach.z, -0.2, 0.6) * 0.22, x * (0.012 * breath + clampf(reach.y + 0.35, 0.0, 0.6) * 0.35))))
	var arm := "arm_" + s
	var fore := "fore_" + s
	var wrist := "hand_" + s
	_put(arm, _rot[sh])
	var from: Vector3 = _pos[arm]
	var ra: Vector3 = (_rest[fore] as Vector3) - (_rest[arm] as Vector3)
	var rb: Vector3 = (_rest[wrist] as Vector3) - (_rest[fore] as Vector3)
	var to: Vector3 = (n["at"] as Vector3) - from
	var la := ra.length()
	var lb := rb.length()
	var d := clampf(to.length(), absf(la - lb) + 0.02, (la + lb) * 0.997)
	to = to.normalized()
	var ca := clampf((la * la + d * d - lb * lb) / (2.0 * la * d), -1.0, 1.0)
	var pole: Vector3 = (n["elbow"] as Vector3)
	pole = (pole - to * pole.dot(to)).normalized()
	var a := (to * ca + pole * sqrt(1.0 - ca * ca)).normalized()
	var b2 := (to * d - a * la).normalized()
	var hinge := pole.cross(to).normalized()              # the elbow is a hinge: both halves turn about the same line
	var rest_to := (ra + rb).normalized()
	var rest_pole := (ra - rest_to * ra.dot(rest_to)).normalized()
	var rest_hinge := rest_pole.cross(rest_to).normalized()
	_rot[arm] = _frame(a, hinge) * _frame(ra, rest_hinge).inverse()
	_put(fore, _frame(b2, hinge) * _frame(rb, rest_hinge).inverse())
	# the hand: fingers there, palm this way; half its roll is taken by the forearm
	var rest_f := ((_rest["fing2_" + s] as Vector3) - (_rest[wrist] as Vector3)).normalized()
	var h := _frame(n["fingers"], n["palm"]) * _frame(rest_f, Vector3(-x, 0, -0.1)).inverse()
	var fr: Basis = _rot[fore]
	var q := (fr.inverse() * h).get_rotation_quaternion()
	var ax := rb.normalized()
	var roll := 2.0 * atan2(Vector3(q.x, q.y, q.z).dot(ax), q.w)
	roll = wrapf(roll, -PI, PI)
	_put("twist_" + s, fr * Basis(ax, roll * 0.55))
	_put(wrist, h)
	var c: float = n["curl"]
	var line := Vector3(-x, 0, -0.1).cross(rest_f).normalized()     # knuckles bend toward the palm about this
	_put("fing1_" + s, h * Basis(line, -c * 1.25))
	_put("fing2_" + s, (_rot["fing1_" + s] as Basis) * Basis(line, -c * 1.35))
	_put("thumb_" + s, h * Basis(rest_f, x * c * 0.35))


func _leg(s: String) -> void:
	# the feet stay where they are; the knees take up what the hips do
	var th := "thigh_" + s
	var sn := "shin_" + s
	var ft := "foot_" + s
	_put(th, _rot["hips"])
	var from: Vector3 = _pos[th]
	var ra: Vector3 = (_rest[sn] as Vector3) - (_rest[th] as Vector3)
	var rb: Vector3 = (_rest[ft] as Vector3) - (_rest[sn] as Vector3)
	var x := 1.0 if s == "l" else -1.0
	var foot: Vector3 = _rest[ft]
	var tip := 0.0
	if _sit > 0.001:
		foot = foot.lerp(Vector3((0.10 + knees) * x, foot.y + feet_up, foot.z + feet_out), _sit)
	if _go > 0.02:                            # on the ground it goes back as fast as the body goes on; then it swings forward
		var p := fposmod(_phase + (0.0 if s == "l" else 0.5), 1.0)
		var gait := clampf(_go / 1.1, 0.0, 1.0)
		var z := lerpf(0.42, -0.42, p / 0.62) if p < 0.62 else lerpf(-0.42, 0.42, smoothstep(0.0, 1.0, (p - 0.62) / 0.38))
		foot += Vector3(-foot.x * 0.35, 0.0 if p < 0.62 else sin((p - 0.62) / 0.38 * PI) * 0.09, z) * gait
		tip = (smoothstep(0.42, 0.62, p) * 0.5 if p < 0.62 else 0.5 * (1.0 - smoothstep(0.62, 0.85, p)) - 0.25 * smoothstep(0.8, 1.0, p)) * gait
		foot.y += maxf(tip, 0.0) * 0.12
	var to: Vector3 = foot - from
	var la := ra.length()
	var lb := rb.length()
	var d := clampf(to.length(), 0.3, (la + lb) * 0.9995)
	to = to.normalized()
	var ca := clampf((la * la + d * d - lb * lb) / (2.0 * la * d), -1.0, 1.0)
	var pole := Vector3(0, 0, 1).lerp(Vector3(knees * 1.6 * x, 0.75, 1.0), _sit)
	pole = (pole - to * pole.dot(to)).normalized()
	var a := (to * ca + pole * sqrt(1.0 - ca * ca)).normalized()
	_rot[th] = Basis(Quaternion(ra.normalized(), a))
	_put(sn, Basis(Quaternion(rb.normalized(), (to * d - a * la).normalized())))
	_put(ft, Basis.from_euler(Vector3(tip, 0.0, 0.0)))
