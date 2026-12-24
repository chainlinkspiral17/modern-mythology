extends RefCounted
## BodyPlay — what a hero's body does while it stands, walks, sits and talks
## (draft 2, 2026-12-24). Needs the bones of tools/figure/rig_body.py; the face
## stays with FacePlay. Andy: "If you can animate the 3D models of the
## characters with the humanoit, that's great, too." / "Walk could use some
## work, nothing feels very natural."
##
## Draft 2 moves on recordings of people (assets/3d/motion, made by
## tools/figure/takes.py): one take for the legs and weight, one over it for a
## voice. On top of them a hand can still be told where to be, and the feet stay
## where they were put down: to turn, or to shift its weight, it takes a step.
##
##   var body := BodyPlay.new()
##   if body.wear(skeleton):
##       body.hand("r", {"at": Vector3(...), "fingers": Vector3(0, 0, 1), "palm": Vector3.DOWN, "curl": 0.2})
##       body.place = figure.global_transform      # so the feet know the ground
##       body.step(delta)                    # every frame
##
## Places are in the figure's own metres: it faces +z, its left is +x, feet at 0.
## A hand without an order does what the recorded one did.

const SIDES := ["l", "r"]
const MOTION := "res://assets/3d/motion/takes"
## a hand that has something in it and stays where the model was made holding it
const HOLDS := {"frasier_temple": "l"}
## who moves how; a list is gone through, one after the other
const WAYS := {
	"": {"stand": ["stand", "stand_listen"], "walk": "walk", "talk": ["talk_small", "talk"], "sit": ["sit"], "sit_talk": ["sit_talk"], "big": 0.6},
	"john_frank": {"stand": ["stand_listen", "stand"], "walk": "walk_easy", "talk": ["talk_small"], "big": 0.7},
	"frasier_temple": {"stand": ["stand_wait", "stand_listen"], "walk": "walk", "talk": ["talk", "talk_small"], "big": 0.65},
	"the_stranger": {"stand": ["stand"], "walk": "walk_heavy", "talk": ["talk_small"], "big": 0.45},
}

var talking := 0.0               ## 0..1: how loud the voice is right now; the free hand and the chest follow it
var lean := Vector2.ZERO         ## x to the left, y forward, in metres at the shoulders
var turn := 0.0                  ## how far the chest turns to the left, radians
var gaze := Vector2.ZERO         ## where the head is going (pitch, yaw): the chest comes along a little, later
var clock := 0.0
var hold := ""                   ## "l" or "r": that hand keeps its place at the hip
var seat := -1.0                 ## the height of what it sits on, or below 0: it stands
var knees := 0.10                ## how far apart, sitting (0.3 straddles a stool)
var feet_out := 0.36             ## how far before the seat its feet stand
var feet_up := 0.0               ## on a foot ring
var pace := 0.0                  ## walking, metres a second; whoever moves the figure says how fast
var nod := 0.0                   ## the head bent to the work, radians
var place := Transform3D.IDENTITY     ## where the figure stands in the world
var spin := 0.0                  ## how fast it is being turned, radians a second: a foot steps to where that leads
var ways: Dictionary = WAYS[""].duplicate()

static var _takes: Dictionary = {}
static var _frames := PackedInt32Array()
static var _bones: Array = []

var _sk: Skeleton3D
var _id: Dictionary = {}
var _rest: Dictionary = {}       # bone -> where it sits at rest
var _up: Dictionary = {}         # bone -> its parent
var _as: Array = []              # per recorded bone: from our rest to the recording's T-pose
var _rot: Dictionary = {}        # bone -> its turn in the figure's space, this frame
var _pos: Dictionary = {}
var _want: Dictionary = {"l": {}, "r": {}}
var _now: Dictionary = {"l": {}, "r": {}}
var _own: Dictionary = {"l": 0.0, "r": 0.0}      # how much a hand follows its order, not the recording
var _play: Dictionary = {}       # "stand"/"talk"/… -> {name, t, was, was_t, fade}
var _foot: Dictionary = {}
var _loud := 0.0
var _speaks := 0.0
var _quiet := 9.0
var _lean := Vector2.ZERO
var _gaze := Vector2.ZERO
var _turn := 0.0
var _nod := 0.0
var _seed := 0.0
var _sit := 0.0
var _seat := 0.5
var _go := 0.0
var _legs := 0.85
var _head := Quaternion.IDENTITY


func wear(skeleton: Skeleton3D, seed_: float = 0.0, who: String = "") -> bool:
	_sk = skeleton
	_seed = seed_
	if _sk == null or _sk.find_bone("arm_l") < 0:
		return false
	_open()
	ways.merge(WAYS.get(who, {}), true)
	for i in _sk.get_bone_count():
		var n := _sk.get_bone_name(i)
		_id[n] = i
		_rest[n] = _sk.get_bone_global_rest(i).origin
		var p := _sk.get_bone_parent(i)
		_up[n] = "" if p < 0 else _sk.get_bone_name(p)
	_legs = (_rest["thigh_l"] as Vector3).y - (_rest["foot_l"] as Vector3).y
	for s: String in SIDES:
		_now[s] = _hanging(s)
		_foot[s] = {"on": false, "at": Vector3.ZERO, "yaw": 0.0, "step": -1.0, "from": Vector3.ZERO, "yaw_from": 0.0, "last": null, "off": Vector3.ZERO, "turn": 0.0}
	return true


## forget where the feet were: the figure was put somewhere else
func land() -> void:
	for s: String in SIDES:
		_foot[s]["on"] = false
		_foot[s]["last"] = null
		_foot[s]["off"] = Vector3.ZERO
		_foot[s]["step"] = -1.0


static func _open() -> void:
	if not _takes.is_empty():
		return
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MOTION + ".json"))
	_takes = j["takes"]
	_bones = j["bones"]
	var raw := FileAccess.get_file_as_bytes(MOTION + ".bin")
	_frames.resize(raw.size() / 2)
	for i in _frames.size():
		_frames[i] = raw.decode_s16(i * 2)


# which way a bone lies at rest, from the joint that follows it
const NEXT := {"arm": "fore", "fore": "hand", "hand": "fing2", "thigh": "shin", "shin": "foot"}

func _fit(b: String) -> Quaternion:
	var part := b.get_slice("_", 0)
	if not NEXT.has(part):
		return Quaternion.IDENTITY
	var d: Vector3 = ((_rest[NEXT[part] + "_" + b.get_slice("_", 1)] as Vector3) - (_rest[b] as Vector3)).normalized()
	var x := 1.0 if b.ends_with("l") else -1.0
	return Quaternion(d, Vector3(x, 0, 0) if part in ["arm", "fore", "hand"] else Vector3.DOWN)


## one frame of a take: [turns by bone, the hips' middle, both ankles, both feet's hold]
func _frame_of(name: String, t: float) -> Array:
	var k: Dictionary = _takes[name]
	var n := int(k["n"])
	var wide := int(k["wide"])
	var f := fposmod(t * 30.0, float(n))
	var i := int(f) % n
	var u := f - floorf(f)
	var a := int(k["at"]) + i * wide
	var b := int(k["at"]) + ((i + 1) % n) * wide
	var q: Array[Quaternion] = []
	for j in _bones.size():
		var qa := Quaternion(_frames[a + j * 4], _frames[a + j * 4 + 1], _frames[a + j * 4 + 2], _frames[a + j * 4 + 3]).normalized()
		var qb := Quaternion(_frames[b + j * 4], _frames[b + j * 4 + 1], _frames[b + j * 4 + 2], _frames[b + j * 4 + 3]).normalized()
		q.append(qa.slerp(qb, u))
	var o := _bones.size() * 4
	var v: Array[Vector3] = []
	for j in 3:
		v.append(Vector3(_frames[a + o + j * 3], _frames[a + o + j * 3 + 1], _frames[a + o + j * 3 + 2]).lerp(Vector3(_frames[b + o + j * 3], _frames[b + o + j * 3 + 1], _frames[b + o + j * 3 + 2]), u) / 8192.0)
	return [q, v[0], v[1], v[2], float(_frames[a + o + 9]), float(_frames[a + o + 10])]


static func _mix(a: Array, b: Array, u: float) -> Array:
	if u <= 0.001:
		return a
	if u >= 0.999:
		return b
	var q: Array[Quaternion] = []
	for j in (a[0] as Array).size():
		q.append((a[0][j] as Quaternion).slerp(b[0][j], u))
	return [q, (a[1] as Vector3).lerp(b[1], u), (a[2] as Vector3).lerp(b[2], u), (a[3] as Vector3).lerp(b[3], u), lerpf(a[4], b[4], u), lerpf(a[5], b[5], u)]


# what a layer shows now: its list of takes, each played a while, one melting into the next
func _layer(kind: String, delta: float, rate: float = 1.0) -> Array:
	var w: Variant = ways[kind]
	var list: Array = w if w is Array else [w]
	if not _play.has(kind):
		var i0 := int(_seed) % list.size()
		_play[kind] = {"i": i0, "t": fposmod(_seed * 1.7, 5.0) if kind == "stand" else 0.0, "ran": 0.0, "was": "", "was_t": 0.0, "fade": 1.0}
	var p: Dictionary = _play[kind]
	var name := String(list[int(p["i"]) % list.size()])
	p["t"] += delta * rate
	p["ran"] += delta * rate
	p["was_t"] += delta * rate
	p["fade"] = minf(1.0, float(p["fade"]) + delta / 1.1)
	if list.size() > 1 and float(p["ran"]) > maxf(float(_takes[name]["n"]) / 30.0 * 1.5, 9.0):
		p["was"] = name
		p["was_t"] = p["t"]
		p["i"] = int(p["i"]) + 1
		p["t"] = 0.0
		p["ran"] = 0.0
		p["fade"] = 0.0
		name = String(list[int(p["i"]) % list.size()])
	var now := _frame_of(name, p["t"])
	if float(p["fade"]) < 1.0 and String(p["was"]) != "":
		now = _mix(_frame_of(String(p["was"]), p["was_t"]), now, smoothstep(0.0, 1.0, p["fade"]))
	return now


## tell a hand where to be. Keys: at (the wrist), fingers (where they point),
## palm (where it looks), curl 0..1, elbow (which way it points), {} gives it back to the recording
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
	if _as.is_empty():
		for b: String in _bones:
			_as.append(_fit(b))
	_loud = lerpf(_loud, talking, 1.0 - exp(-(14.0 if talking > _loud else 4.0) * delta))
	_quiet = 0.0 if talking > 0.12 else _quiet + delta
	_speaks = lerpf(_speaks, 1.0 if _quiet < 0.7 else 0.0, 1.0 - exp(-(3.2 if _quiet < 0.7 else 1.8) * delta))
	_lean = _lean.lerp(lean, 1.0 - exp(-2.5 * delta))
	_gaze = _gaze.lerp(gaze, 1.0 - exp(-2.0 * delta))
	_turn = lerpf(_turn, turn, 1.0 - exp(-2.5 * delta))
	_nod = lerpf(_nod, nod, 1.0 - exp(-3.0 * delta))
	_sit = lerpf(_sit, 1.0 if seat >= 0.0 else 0.0, 1.0 - exp(-4.0 * delta))
	if seat >= 0.0:
		_seat = seat
	_go = lerpf(_go, pace, 1.0 - exp(-7.0 * delta))
	var walk := smoothstep(0.03, 0.7, _go) * (1.0 - _sit)
	# the recording underneath: standing, walking or sitting
	var pose := _layer("stand", delta)
	if walk > 0.001:
		var step_ := _layer("walk", delta, _go / (float(_takes[String(ways["walk"])]["speed"]) * _legs) / maxf(walk, 0.45))
		pose = _mix(pose, step_, walk)
	if _sit > 0.001:
		pose = _mix(pose, _layer("sit", delta, 0.7), _sit)
	var g: Array = pose[0]
	var hips_q: Quaternion = g[0]
	var up: Array[Quaternion] = []                # everything above the hips, as it lies on them
	for j in 13:
		up.append(hips_q.inverse() * (g[j] as Quaternion))
	if _speaks > 0.003:                           # a voice takes the upper body over
		var say := _layer("sit_talk" if _sit > 0.5 else "talk", delta)
		var sg: Array = say[0]
		var big := float(ways["big"]) * lerpf(0.75, 1.1, clampf(_loud * 1.6, 0.0, 1.0))
		for j in range(1, 13):
			var there: Quaternion = (sg[0] as Quaternion).inverse() * (sg[j] as Quaternion)
			up[j] = up[j].slerp(there, _speaks * clampf(big if j >= 5 else 0.85, 0.0, 1.0))
	# weight, breath, and what it is told to do with its back
	var breath := sin(t * 1.45)
	var lean_q := func(k: float, y: float, z: float) -> Quaternion: return Quaternion.from_euler(Vector3(_lean.y * k, _turn * y + _gaze.y * y * 0.32, -_lean.x * z))
	_rot.clear()
	_pos.clear()
	_put("root", Basis.IDENTITY)
	var hq: Quaternion = (lean_q.call(0.5, 0.15, 0.0) as Quaternion) * hips_q
	_rot["hips"] = Basis(hq)
	var mid: Vector3 = ((_rest["thigh_l"] as Vector3) + (_rest["thigh_r"] as Vector3)) * 0.5
	var at: Vector3 = (pose[1] as Vector3) * _legs + Vector3(0, (_rest["foot_l"] as Vector3).y, 0) - (_rot["hips"] as Basis) * (mid - (_rest["hips"] as Vector3))
	at += Vector3(_lean.x * 0.35, -_lean.y * 0.03, _lean.y * 0.10)
	if _sit > 0.0:
		at = at.lerp(Vector3(_lean.x * 0.2, _seat + 0.085, 0.0), _sit)
	_pos["hips"] = at
	_put("spine", Basis((lean_q.call(0.75, 0.35, 0.9) as Quaternion) * hips_q * up[1]))
	_put("chest", Basis((lean_q.call(0.55 + 0.75, 0.85, 1.4) as Quaternion) * hips_q * up[2] * Quaternion.from_euler(Vector3(-breath * 0.010 + _loud * 0.012, 0, 0))))
	_head = Quaternion.IDENTITY.slerp(hips_q * up[4], 0.55)
	var over := Basis((_rot["chest"] as Basis).get_rotation_quaternion() * (hips_q * up[2]).inverse())      # what was laid over the recorded chest
	for s: String in SIDES:
		_leg(s, delta, pose, walk)
	for s: String in SIDES:
		_arm(s, delta, breath, over, hips_q, up)
	for b: String in _rot:
		if b == "root":
			continue
		var p: String = _up[b]
		_sk.set_bone_pose_rotation(_id[b], ((_rot[p] as Basis).inverse() * (_rot[b] as Basis)).get_rotation_quaternion())
	_sk.set_bone_pose_position(_id["hips"], _pos["hips"] - _pos["root"])


## the turn that keeps a head level, with a share of what the recorded head did; Portrait3D multiplies its own look on top
func level() -> Basis:
	return (_rot.get("chest", Basis.IDENTITY) as Basis).inverse() * Basis.from_euler(Vector3(_nod, 0, 0)) * Basis(_head)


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


func _arm(s: String, delta: float, breath: float, over: Basis, hips_q: Quaternion, up: Array[Quaternion]) -> void:
	var x := 1.0 if s == "l" else -1.0
	var j0 := 5 if s == "l" else 9
	var arm := "arm_" + s
	var fore := "fore_" + s
	var wrist := "hand_" + s
	var sh := "clav_" + s
	# as recorded: a hanging arm only half follows a back that leans
	var half := Basis(Quaternion.IDENTITY.slerp(over.get_rotation_quaternion(), 0.45))
	var f_arm := (half * Basis(hips_q * up[j0 + 1] * (_as[j0 + 1] as Quaternion))).get_rotation_quaternion()
	var f_fore := (half * Basis(hips_q * up[j0 + 2] * (_as[j0 + 2] as Quaternion))).get_rotation_quaternion()
	var f_hand := (half * Basis(hips_q * up[j0 + 3] * (_as[j0 + 3] as Quaternion))).get_rotation_quaternion()
	f_hand = f_fore.slerp(f_hand, 0.6)
	var curl := 0.30 - _speaks * 0.12
	# as told
	var order: Dictionary = _want[s]
	if s == hold:                             # what it holds hangs from the hips, so the hand goes with them
		var wr: Vector3 = _rest[wrist]
		var hp: Basis = _rot["hips"]
		order = {"at": (_pos["hips"] as Vector3) + hp * (wr - (_rest["hips"] as Vector3)), "fingers": hp * ((_rest["fing2_" + s] as Vector3) - wr), "palm": hp * Vector3(-x, 0, -0.1), "curl": 0.0, "elbow": Vector3(0.45 * x, 0, -0.9), "ease": 60.0}
	var own: float = _own[s]
	var most := 1.0
	if order.is_empty() and _sit > 0.5:       # a free hand lies on its own thigh until the voice wants it
		var knee: Vector3 = _pos["shin_" + s]
		var hip: Vector3 = _pos["thigh_" + s]
		var along := (knee - hip).normalized()
		var over_it := (Vector3.UP - along * along.y).normalized()
		order = {"at": hip.lerp(knee, 0.52) + over_it * 0.105 - Vector3(0.015 * x, 0, 0), "fingers": along - over_it * 0.30 + Vector3(-0.22 * x, 0, 0), "palm": -over_it + Vector3(-0.15 * x, 0, 0), "curl": 0.22, "elbow": Vector3(0.55 * x, -0.2, -0.8)}
		most = 1.0 - _speaks * 0.9
	var n: Dictionary = _now[s]
	if not order.is_empty():
		var goal := _hanging(s)
		goal.merge(order, true)
		if not order.has("elbow"):            # elbows go back and a little out, and down for a hand held high
			goal["elbow"] = Vector3(0.30 * x, -0.45 - maxf(0.0, (order["at"] as Vector3).y - 1.1) * 3.0, -0.8)
		var k := 1.0 if own < 0.02 else 1.0 - exp(-float(order.get("ease", 5.0)) * delta)
		for key: String in ["at", "fingers", "palm", "curl", "elbow"]:
			n[key] = lerp(n[key], goal[key], k)
	own = lerpf(own, 0.0 if order.is_empty() else most, 1.0 - exp(-(3.0 if order.is_empty() else 4.0) * delta))
	_own[s] = own
	# the shoulder gives a little toward a hand that reaches
	var chest: Basis = _rot["chest"]
	var clav := (over * Basis(hips_q * up[j0])).get_rotation_quaternion()
	clav = chest.get_rotation_quaternion().slerp(clav, 0.7)
	if own > 0.001:
		var reach := ((n["at"] as Vector3) - (_rest[arm] as Vector3))
		var cl := (chest * Basis.from_euler(Vector3(0, -x * clampf(reach.z, -0.2, 0.6) * 0.22, x * (0.012 * breath + clampf(reach.y + 0.35, 0.0, 0.6) * 0.35)))).get_rotation_quaternion()
		clav = clav.slerp(cl, own)
	_put(sh, Basis(clav))
	_put(arm, _rot[sh])
	if own > 0.001:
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
		f_arm = f_arm.slerp((_frame(a, hinge) * _frame(ra, rest_hinge).inverse()).get_rotation_quaternion(), own)
		f_fore = f_fore.slerp((_frame(b2, hinge) * _frame(rb, rest_hinge).inverse()).get_rotation_quaternion(), own)
		var fingers := ((_rest["fing2_" + s] as Vector3) - (_rest[wrist] as Vector3)).normalized()
		f_hand = f_hand.slerp((_frame(n["fingers"], n["palm"]) * _frame(fingers, Vector3(-x, 0, -0.1)).inverse()).get_rotation_quaternion(), own)
		curl = lerpf(curl, n["curl"], own)
	_rot[arm] = Basis(f_arm)
	_put(fore, Basis(f_fore))
	# half the hand's roll is taken by the forearm
	var rest_f := ((_rest["fing2_" + s] as Vector3) - (_rest[wrist] as Vector3)).normalized()
	var h := Basis(f_hand)
	var fr: Basis = _rot[fore]
	var q := (fr.inverse() * h).get_rotation_quaternion()
	var ax := ((_rest[wrist] as Vector3) - (_rest[fore] as Vector3)).normalized()
	var roll := wrapf(2.0 * atan2(Vector3(q.x, q.y, q.z).dot(ax), q.w), -PI, PI)
	_put("twist_" + s, fr * Basis(ax, roll * 0.55))
	_put(wrist, h)
	var line := Vector3(-x, 0, -0.1).cross(rest_f).normalized()     # knuckles bend toward the palm about this
	_put("fing1_" + s, h * Basis(line, -curl * 1.25))
	_put("fing2_" + s, (_rot["fing1_" + s] as Basis) * Basis(line, -curl * 1.35))
	_put("thumb_" + s, h * Basis(rest_f, x * curl * 0.35))


# where a foot is: as recorded while it swings, where it was put down while it carries
func _tread(s: String, delta: float, want: Vector3, carries: bool, walk: float, yaw: float) -> Array:
	var f: Dictionary = _foot[s]
	var there := place * want
	var other: Dictionary = _foot["r" if s == "l" else "l"]
	if f["last"] == null or (f["last"] as Vector3).distance_to(there) > 0.7:
		f["last"] = there
		f["on"] = false
		f["off"] = Vector3.ZERO
		f["step"] = -1.0
	var lift := 0.0
	if carries:
		if not f["on"]:
			f["on"] = true
			f["at"] = Vector3((f["last"] as Vector3).x, there.y, (f["last"] as Vector3).z)
			f["yaw"] = yaw
			f["step"] = -1.0
		var far := Vector2(there.x - (f["at"] as Vector3).x, there.z - (f["at"] as Vector3).z).length()
		var twist := absf(wrapf(yaw - float(f["yaw"]), -PI, PI))
		if float(f["step"]) < 0.0:
			if walk > 0.5 and far > 0.20:
				f["on"] = false
				f["off"] = (f["last"] as Vector3) - there
				return [f["last"], 0.0, 0.0]
			if walk <= 0.5 and float(other["step"]) < 0.0 and (far > 0.075 or twist > 0.36):
				f["step"] = 0.0
				f["from"] = f["at"]
				f["yaw_from"] = f["yaw"]
		if float(f["step"]) >= 0.0:
			f["step"] = float(f["step"]) + delta / lerpf(0.46, 0.30, clampf(absf(spin) / 2.0, 0.0, 1.0))
			var u := smoothstep(0.0, 1.0, float(f["step"]))
			var ahead := clampf(spin * 0.32, -0.6, 0.6)
			var lands := place.origin + (there - place.origin).rotated(Vector3.UP, ahead)
			f["at"] = (f["from"] as Vector3).lerp(lands, u)
			f["yaw"] = float(f["yaw_from"]) + wrapf(yaw + ahead - float(f["yaw_from"]), -PI, PI) * u
			lift = sin(clampf(f["step"], 0.0, 1.0) * PI)
			if float(f["step"]) >= 1.0:
				f["step"] = -1.0
		f["last"] = (f["at"] as Vector3) + Vector3(0, lift * 0.055, 0)
		return [f["last"], wrapf(float(f["yaw"]) - yaw, -PI, PI), lift]
	if f["on"]:
		f["on"] = false
		f["off"] = (f["last"] as Vector3) - there
	f["off"] = (f["off"] as Vector3) * exp(-9.0 * delta)
	f["last"] = there + (f["off"] as Vector3)
	return [f["last"], 0.0, 0.0]


func _leg(s: String, delta: float, pose: Array, walk: float) -> void:
	var x := 1.0 if s == "l" else -1.0
	var j0 := 13 if s == "l" else 16
	var th := "thigh_" + s
	var sn := "shin_" + s
	var ft := "foot_" + s
	_put(th, _rot["hips"])
	var from: Vector3 = _pos[th]
	var ra: Vector3 = (_rest[sn] as Vector3) - (_rest[th] as Vector3)
	var rb: Vector3 = (_rest[ft] as Vector3) - (_rest[sn] as Vector3)
	var ground := (_rest[ft] as Vector3).y
	var foot: Vector3 = (pose[2 if s == "l" else 3] as Vector3) * _legs + Vector3(0, ground, 0)
	var sole := Basis(pose[0][j0 + 2] as Quaternion)
	var toe := sole * Vector3(0, 0, 1)
	var pole: Vector3 = Basis(pose[0][j0] as Quaternion) * Vector3(0, 0, 1)
	if _sit < 0.4:
		var tr := _tread(s, delta, foot, float(pose[4 if s == "l" else 5]) > 0.5, walk, place.basis.get_euler().y + atan2(toe.x, toe.z))
		foot = place.affine_inverse() * (tr[0] as Vector3)
		sole = Basis(Vector3.UP, tr[1]) * sole * Basis(Vector3(1, 0, 0), float(tr[2]) * 0.18)
	else:
		_foot[s]["last"] = null
	if _sit > 0.001:
		foot = foot.lerp(Vector3((0.10 + knees) * x, ground + feet_up, (_rest[ft] as Vector3).z + feet_out), _sit)
		pole = pole.lerp(Vector3(knees * 1.6 * x, 0.75, 1.0), _sit)
		sole = Basis(sole.get_rotation_quaternion().slerp(Quaternion.from_euler(Vector3(0, x * 0.12, 0)), _sit))
	var to: Vector3 = foot - from
	var la := ra.length()
	var lb := rb.length()
	var d := clampf(to.length(), 0.3, (la + lb) * 0.9995)
	to = to.normalized()
	var ca := clampf((la * la + d * d - lb * lb) / (2.0 * la * d), -1.0, 1.0)
	pole = (pole - to * pole.dot(to)).normalized()
	var a := (to * ca + pole * sqrt(1.0 - ca * ca)).normalized()
	_rot[th] = _frame(a, pole.cross(to)) * _frame(ra, Vector3(0, 0, 1).cross(ra)).inverse()
	_put(sn, _frame((to * d - a * la).normalized(), pole.cross(to)) * _frame(rb, Vector3(0, 0, 1).cross(rb)).inverse())
	_put(ft, sole)
