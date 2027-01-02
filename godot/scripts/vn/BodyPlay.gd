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
const MOVES := "res://assets/3d/motion/moves"
## a hand that has something in it and stays where the model was made holding it
const HOLDS := {"frasier_temple": "l", "dickens_dean": "l", "guest_karras": "l"}
## who moves how; a list is gone through, one after the other
const WAYS := {
	"": {"stand": ["stand", "stand_listen"], "walk": "walk", "talk": ["talk_small", "talk"], "sit": ["sit"], "sit_talk": ["sit_talk"], "big": 0.5},
	"john_frank": {"stand": ["stand_listen", "stand"], "walk": "walk_easy", "talk": ["talk_small"], "big": 0.5},
	"frasier_temple": {"stand": ["stand_wait", "stand_listen"], "walk": "walk", "talk": ["talk", "talk_small"], "big": 0.55},
	"the_stranger": {"stand": ["stand"], "walk": "walk_heavy", "talk": ["talk_small"], "big": 0.45},
}

var talking := 0.0               ## 0..1: how loud the voice is right now; the free hand and the chest follow it
var lean := Vector2.ZERO         ## x to the left, y forward, in metres at the shoulders
var turn := 0.0                  ## how far the chest turns to the left, radians
var gaze := Vector2.ZERO         ## where the head is going (pitch, yaw): the chest comes along a little, later
var clock := 0.0
var hold := ""                   ## "l" or "r": that hand keeps its place at the hip
var heavy := 1.0                 ## 1: up from a chair, or into it, as ever; .5: half as quick, somebody who has not slept
var seat := -1.0                 ## the height of what it sits on, or below 0: it stands
var knees := 0.10                ## how far apart, sitting (0.3 straddles a stool)
var feet_out := 0.36             ## how far before the seat its feet stand
var feet_up := 0.0               ## on a foot ring
var pedals := -1.0               ## on a bicycle: how far round the left pedal is, radians, or below 0: none
var cross := 0.0                 ## the legs crossed under them, on a bed or a floor (0..1)
var bed := -1.0                  ## the height of the mattress it lies on, or below 0: it is up. Its hips are over the figure's middle, its feet toward +z
var sat_up := 0.0                ## in bed: 0 on its back, 1 sitting up with its legs before it. It goes there head first, then the chest, then the hips
var prop_up := 0.0               ## in bed: how much the pillows lift the shoulders, radians
var calmly := true               ## whether its arms swing less when it is made to walk faster than the recording did
var pace := 0.0                  ## walking, metres a second; whoever moves the figure says how fast
var nod := 0.0                   ## the head bent to the work, radians
var place := Transform3D.IDENTITY     ## where the skeleton stands in the world, its size included
var size := 1.0                  ## how large it is drawn: a figure is brought to its height, and its bones with it. Hands, seats and speeds are told in real metres
var off := Vector3.ZERO          ## and how far its bones stand from the figure's own middle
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
var _swell := 0.0
var _quiet := 9.0
var _lean := Vector2.ZERO
var _gaze := Vector2.ZERO
var _turn := 0.0
var _nod := 0.0
var _lean_to := Vector2.ZERO
var _gaze_to := Vector2.ZERO
var _turn_to := 0.0
var _nod_to := 0.0
var _speaks_to := 0.0
var _swell_to := 0.0
var _sit_to := 0.0
var heave_by := 0.42            ## how far the back leans for it
var give := 0.0                 ## seconds an elbow takes to follow its hand (0: at once, as chapters 0 and 1 were staged)
var _bent := {"l": -1.0, "r": -1.0}
var _let_go := {"l": {}, "r": {}}
var rise := 0.0                 ## seconds that getting up or sitting down takes when it is seen; 0: a third of one
var _rise := {"goal": -1.0, "from": 0.0, "t": 1.0}
var _by: Dictionary = {"l": {}, "r": {}}
var _way: Dictionary = {"l": {}, "r": {}}      # a hand on its way in a set time ("takes"): from where, and how long already
var _roll := {"l": null, "r": null}          # how far each forearm is turned; null is wherever it wants
var _own_to: Dictionary = {"l": 0.0, "r": 0.0}
var _seed := 0.0
var _sit := 0.0
var _seat := 0.5
var _go := 0.0
var _bed := 0.0
var _bed_top := 0.5
var _sat := 0.0
var _sat_v := 0.0
var _legs := 0.85
var _calm_chest: Variant = null
var _calm_at := Vector3.ZERO
var _head := Quaternion.IDENTITY
var _soft := false                                 # it has the small bones between the big ones (tools/figure/soft_joints.py)
var _neck := false                                 # it has a neck that bends along its length (tools/figure/solid_body.py)
var _round: Dictionary = {"l": 0.0, "r": 0.0}
var asks: Dictionary = {}                          # what each wrist was asked: bend and turn, degrees, before the limits (StageFilm --poses)
var _swing_to: Dictionary = {"l": 0.0, "r": 0.0}
var _swing: Dictionary = {"l": 0.0, "r": 0.0}      # how far each elbow has gone round to spare the wrist, radians


func wear(skeleton: Skeleton3D, seed_: float = 0.0, who: String = "") -> bool:
	_sk = skeleton
	_seed = seed_
	if _sk == null or _sk.find_bone("arm_l") < 0:
		return false
	_soft = _sk.find_bone("elbb_l") >= 0
	_neck = _sk.find_bone("nk4") >= 0
	if Fingers.fit(_sk, who):
		for s_: String in SIDES:
			if _sk.find_bone("fi_index1_" + s_) >= 0:
				_shape[s_] = Fingers.shape("easy")
	_open()
	ways.merge(WAYS.get(who, {}), true)
	calmly = who != "dante_dambrosio"        # "I like his weird walk": it stays as it is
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
	if FileAccess.file_exists(MOVES + ".json"):      # whole moves, for HandPlay.gd (tools/figure/moves.py)
		var more: Dictionary = (JSON.parse_string(FileAccess.get_file_as_string(MOVES + ".json")) as Dictionary)["takes"]
		var also := FileAccess.get_file_as_bytes(MOVES + ".bin")
		var from := _frames.size()
		_frames.resize(from + also.size() / 2)
		for i in also.size() / 2:
			_frames[from + i] = also.decode_s16(i * 2)
		for n: String in more:
			more[n]["at"] = int(more[n]["at"]) + from
			_takes[n] = more[n]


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
	var f := clampf(t * 30.0, 0.0, n - 1.001) if k.has("once") else fposmod(t * 30.0, float(n))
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


## one frame of a whole move; for a left hand that does what a right one did, the other way round
func moment(name: String, t: float, mirrored := false) -> Array:
	if _as.is_empty():
		for b: String in _bones:
			_as.append(_fit(b))
	var a := _frame_of(name, t)
	if not mirrored:
		return a
	var q: Array[Quaternion] = []
	for j in (a[0] as Array).size():
		var n := String(_bones[j])
		var o: Quaternion = a[0][_bones.find(n.left(-1) + ("r" if n.ends_with("_l") else "l")) if n.ends_with("_l") or n.ends_with("_r") else j]
		q.append(Quaternion(o.x, -o.y, -o.z, o.w))
	var x := Vector3(-1, 1, 1)
	return [q, (a[1] as Vector3) * x, (a[3] as Vector3) * x, (a[2] as Vector3) * x, a[5], a[4]]


static func between(a: Array, b: Array, u: float) -> Array:
	return _mix(a, b, u)


## where that recorded person's hand would be if it were this one's, sitting or standing as this one does:
## [the wrist and how the hand faces, which way the elbow points]. Nothing in it breathes or sways, so it can be counted on
func natural(fr: Array, s: String) -> Array:
	var x := 1.0 if s == "l" else -1.0
	var j0 := 5 if s == "l" else 9
	var un := (fr[0][0] as Quaternion).inverse()
	var spine := Basis(un * (fr[0][1] as Quaternion))
	var chest := Basis(un * (fr[0][2] as Quaternion))
	var at: Vector3 = Vector3(0, _seat + 0.085, 0) if seat >= 0.0 else _rest["hips"]
	at += (_rest["spine"] as Vector3) - (_rest["hips"] as Vector3)
	at += spine * ((_rest["chest"] as Vector3) - (_rest["spine"] as Vector3))
	at += chest * ((_rest["clav_" + s] as Vector3) - (_rest["chest"] as Vector3))
	at += Basis(un * (fr[0][j0] as Quaternion)) * ((_rest["arm_" + s] as Vector3) - (_rest["clav_" + s] as Vector3))
	var sh := at
	at += Basis(un * (fr[0][j0 + 1] as Quaternion) * (_as[j0 + 1] as Quaternion)) * ((_rest["fore_" + s] as Vector3) - (_rest["arm_" + s] as Vector3))
	var el := at
	var fore := un * (fr[0][j0 + 2] as Quaternion) * (_as[j0 + 2] as Quaternion)
	at += Basis(fore) * ((_rest["hand_" + s] as Vector3) - (_rest["fore_" + s] as Vector3))
	var h := Basis(fore.slerp(un * (fr[0][j0 + 3] as Quaternion) * (_as[j0 + 3] as Quaternion), 0.8))
	var f: Vector3 = ((_rest["fing2_" + s] as Vector3) - (_rest["hand_" + s] as Vector3)).normalized()
	var p := Vector3(-x, 0, -0.1)
	p = (p - f * p.dot(f)).normalized()
	var line := (at - sh).normalized()
	var pole := el - sh
	pole = (pole - line * pole.dot(line)).normalized()
	return [Transform3D(h * Basis(f.cross(p), f, p), at), pole, line]


var act: Array = []                ## the move the back and the shoulders take part in (HandPlay.gd): one frame of it
var act_by := 0.0                  ## and how much they do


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


## where the arms are in the middle of a recorded walk's swing
static var _hangs := {}
func _hang_of(name: String) -> Array:
	if not _hangs.has(name):
		var n := int(_takes[name]["n"])
		var mid_ := []
		mid_.resize(13)
		for i in n:
			var g: Array = _frame_of(name, i / 30.0)[0]
			for j in range(5, 13):
				var q := (g[0] as Quaternion).inverse() * (g[j] as Quaternion)
				mid_[j] = q if i == 0 else (mid_[j] as Quaternion).slerp(q, 1.0 / (i + 1))
		_hangs[name] = mid_
	return _hangs[name]


## tell a hand where to be. Keys: at (the wrist), fingers (where they point),
## palm (where it looks), curl 0..1 or pose (a shape of resources/figures/hands.json), elbow (which way it points), {} gives it back to the recording
func hand(side: String, order: Dictionary) -> void:
	if order.has("at") and (size != 1.0 or off != Vector3.ZERO):
		order = order.duplicate()
		order["at"] = ((order["at"] as Vector3) - off) / size
	_want[side] = order


## what is held before the chest goes where the chest goes: a place and two directions, so much of them ("with"), in the space of whoever tells it
func moved_with(at: Vector3, f: Vector3, p: Vector3, goes: float) -> Array:
	if goes <= 0.0 or _calm_chest == null or not _rot.has("chest"):
		return [at, f, p]
	var by := (_rot["chest"] as Basis) * (_calm_chest as Basis).inverse()
	var was := (at - off) / size
	var half := Basis(Quaternion.IDENTITY.slerp(by.get_rotation_quaternion(), goes))
	return [was.lerp((_pos["chest"] as Vector3) + by * (was - _calm_at), goes) * size + off, half * f, half * p]


func where(bone: String) -> Vector3:
	return _pos.get(bone, _rest.get(bone, Vector3.ZERO))


## the inside of a hand, in the figure's own space: y the way the fingers go, z out of the palm, from the wrist
func grip(s: String) -> Transform3D:
	var x := 1.0 if s == "l" else -1.0
	var f: Vector3 = ((_rest["fing2_" + s] as Vector3) - (_rest["hand_" + s] as Vector3)).normalized()
	var p := Vector3(-x, 0, -0.1)
	p = (p - f * p.dot(f)).normalized()
	var b := Basis(f.cross(p), f, p)
	var h: Basis = _rot.get("hand_" + s, Basis.IDENTITY)
	return Transform3D(h * b, where("hand_" + s))


## how far a spot of the hand's own space is from the wrist when the hand faces like that, in real metres
func reach_of(_s: String, f: Vector3, p: Vector3, spot: Vector3) -> Vector3:
	return Basis(_facing(f, p)) * spot * size


## which way a hand faces: y along the fingers, z out of the palm
func _facing(f: Vector3, p: Vector3) -> Quaternion:
	f = f.normalized()
	p = p - f * p.dot(f)
	if p.length_squared() < 1e-5:
		p = f.cross(Vector3.RIGHT) if absf(f.x) < 0.9 else f.cross(Vector3.UP)
	p = p.normalized()
	return Basis(f.cross(p), f, p).get_rotation_quaternion()


var hangs := false                ## arms with nothing to do hang by their own weight, not as the recorded person's did (the real hands)

func _on_thigh(s: String, x: float) -> Dictionary:
	var knee: Vector3 = _pos["shin_" + s]
	var hip: Vector3 = _pos["thigh_" + s]
	var along := (knee - hip).normalized()
	var over_it := (Vector3.UP - along * along.y).normalized()
	var o := {"at": hip.lerp(knee, 0.52) + over_it * 0.105 - Vector3(0.015 * x, 0, 0), "fingers": along - over_it * 0.30 + Vector3(-0.22 * x, 0, 0), "palm": -over_it + Vector3(-0.15 * x, 0, 0), "curl": 0.22, "elbow": Vector3(0.55 * x, -0.2, -0.8)}
	if hangs:                                  # a whole hand lies there: its palm, and the fingers over the round of the leg (grips.py, "thigh")
		var h := Fingers.real_hold("thigh", s)
		var y := (over_it + Vector3(0.30 * x, 0, 0)).normalized()      # a little to the outside of it
		y = (y - along * y.dot(along)).normalized()
		var leg := Basis(y.cross(-along), y, -along) * Basis(Vector3.UP, 0.10 * x)
		var b := leg * (h["basis"] as Basis).inverse()
		var at := hip.lerp(knee, 0.54) + over_it * 0.016
		o["pose"] = "thigh"
		o["at"] = at - b * (h["at"] as Vector3) * Fingers.span(_sk, s)
		o["fingers"] = b.y
		o["palm"] = b.z
	return o


## where a hand with nothing to do is, as the body stands or sits now: {} while it walks or lies
func free_place(s: String) -> Dictionary:
	var x := 1.0 if s == "l" else -1.0
	if _pos.is_empty() or _bed > 0.5 or _go > 0.25:
		return {}
	return _on_thigh(s, x) if _sit > 0.5 else _at_side(s, x)


func _at_side(s: String, x: float) -> Dictionary:
	var sh_: Vector3 = _pos["chest"] + (_rot["chest"] as Basis) * ((_rest["arm_" + s] as Vector3) - (_rest["chest"] as Vector3))
	var long := ((_rest["fore_" + s] as Vector3) - (_rest["arm_" + s] as Vector3)).length() + ((_rest["hand_" + s] as Vector3) - (_rest["fore_" + s] as Vector3)).length()
	var sway := sin((clock + _seed) * 0.55 + x) * 0.004
	return {"at": sh_ + Vector3(x * hang_out + sway, -1.0, hang_on + sway).normalized() * long * 0.972, "fingers": Vector3(-0.02 * x, -1.0, 0.20), "palm": Vector3(-0.93 * x, 0.06, -0.36), "curl": 0.28, "pose": "rest", "elbow": Vector3(0.30 * x, 0.0, -1.0), "through": true}

var hang_out := 0.14
var hang_on := 0.05


func _hanging(s: String) -> Dictionary:
	var x := 1.0 if s == "l" else -1.0
	var w: Vector3 = _rest["hand_" + s]
	return {"at": w + Vector3(-0.035 * x, -0.005, 0.02), "fingers": Vector3(0.02 * x, -1.0, 0.16), "palm": Vector3(-1.0 * x, 0.0, -0.15), "curl": 0.28, "elbow": Vector3(0.35 * x, 0.0, -1.0)}


## everything it was on its way to is so
func settle() -> void:
	_roll = {"l": null, "r": null}
	_lean_to = lean
	_lean = lean
	_gaze_to = gaze
	_gaze = gaze
	_turn_to = turn
	_turn = turn
	_nod_to = nod
	_nod = nod
	_sit_to = 1.0 if seat >= 0.0 else 0.0
	_sit = _sit_to
	if give > 0.0:                                # (chapters 0 and 1 keep their hands as they were set)
		_calm_chest = null                        # put into a chair, his hands are on the desk at once, not four seconds later
	_bed = 1.0 if bed >= 0.0 else 0.0
	_sat = sat_up
	_sat_v = 0.0


func step(delta: float) -> void:
	if _sk == null:
		return
	clock += delta
	var t := clock + _seed
	if _as.is_empty():
		for b: String in _bones:
			_as.append(_fit(b))
	_loud = lerpf(_loud, talking, 1.0 - exp(-(14.0 if talking > _loud else 4.0) * delta))
	_swell_to = lerpf(_swell_to, talking, 1.0 - exp(-3.0 * delta))
	_swell = lerpf(_swell, _swell_to, 1.0 - exp(-3.0 * delta))       # what the body follows: the phrase, never the syllable
	_quiet = 0.0 if talking > 0.12 else _quiet + delta
	var turns := 1.0 - exp(-(5.0 if _quiet < 0.7 else 3.2) * delta)
	_speaks_to = lerpf(_speaks_to, 1.0 if _quiet < 0.7 else 0.0, turns)
	_speaks = lerpf(_speaks, _speaks_to, turns)
	# each goes by way of a second one, so that nothing starts at full speed (Andy, 2026-12-24: "some jerkiness" at the cuts)
	var heave := heave_by if rise > 0.0 and float(_rise["t"]) < 0.5 and absf(float(_rise["from"]) - float(_rise["goal"])) > 0.5 else 0.0
	_lean_to = _lean_to.lerp(lean + Vector2(0.0, heave), 1.0 - exp(-4.6 * delta))
	_lean = _lean.lerp(_lean_to, 1.0 - exp(-4.6 * delta))
	_gaze_to = _gaze_to.lerp(gaze, 1.0 - exp(-3.8 * delta))
	_gaze = _gaze.lerp(_gaze_to, 1.0 - exp(-3.8 * delta))
	_turn_to = lerpf(_turn_to, turn, 1.0 - exp(-4.6 * delta))
	_turn = lerpf(_turn, _turn_to, 1.0 - exp(-4.6 * delta))
	_nod_to = lerpf(_nod_to, nod, 1.0 - exp(-5.6 * delta))
	_nod = lerpf(_nod, _nod_to, 1.0 - exp(-5.6 * delta))
	var goal := 1.0 if seat >= 0.0 else 0.0
	if goal != float(_rise["goal"]):
		_rise = {"goal": goal, "from": _sit, "t": 0.0}
	if rise > 0.0:                             # the weight goes forward over the feet first, then the knees do the rest
		_rise["t"] = minf(float(_rise["t"]) + delta / rise, 1.0)
		var k := float(_rise["t"])
		_sit = lerpf(float(_rise["from"]), goal, k * k * k * (10.0 - 15.0 * k + 6.0 * k * k))
		_sit_to = _sit
	else:
		_sit_to = lerpf(_sit_to, goal, 1.0 - exp(-7.4 * heavy * delta))
		_sit = lerpf(_sit, _sit_to, 1.0 - exp(-7.4 * heavy * delta))
	if seat >= 0.0:
		_seat = seat / size
	_bed = lerpf(_bed, 1.0 if bed >= 0.0 else 0.0, 1.0 - exp(-7.4 * delta))
	if bed >= 0.0:
		_bed_top = bed / size
	var pull := clampf((sat_up - _sat) * 3.4, -0.48, 0.48)          # sitting up takes about two and a half seconds, and starts and ends softly
	_sat_v = lerpf(_sat_v, pull, 1.0 - exp(-4.0 * delta))
	_sat += _sat_v * delta
	_go = lerpf(_go, pace, 1.0 - exp(-7.0 * delta))
	var walk := smoothstep(0.03, 0.7, _go) * (1.0 - _sit)
	# the recording underneath: standing, walking or sitting
	var pose := _layer("stand", delta, 0.55)
	var quick := 1.0
	if walk > 0.001:
		quick = _go / size / (float(_takes[String(ways["walk"])]["speed"]) * _legs) / maxf(walk, 0.45)
		var step_ := _layer("walk", delta, quick)
		pose = _mix(pose, step_, walk)
	if _sit > 0.001:
		pose = _mix(pose, _layer("sit", delta, 0.4), _sit)
	var g: Array = pose[0]
	var hips_q: Quaternion = g[0]
	var up: Array[Quaternion] = []                # everything above the hips, as it lies on them
	for j in 13:
		up.append(hips_q.inverse() * (g[j] as Quaternion))
	if walk > 0.001 and calmly:                   # a recorded walk played faster than it was walked throws its arms about: they swing less the more it is hurried
		var less := walk * (1.0 - clampf(1.0 / maxf(quick, 0.1), 0.55, 1.0))
		if less > 0.001:
			var hang_: Array = _hang_of(String(ways["walk"]))
			for j in range(5, 13):
				up[j] = up[j].slerp(hang_[j], less)
	if _speaks > 0.003:                           # a voice takes the upper body over
		var say := _layer("sit_talk" if _sit > 0.5 else "talk", delta)
		var sg: Array = say[0]
		var big := float(ways["big"]) * lerpf(0.75, 1.1, clampf(_swell * 1.8, 0.0, 1.0))
		for j in range(1, 13):
			var there: Quaternion = (sg[0] as Quaternion).inverse() * (sg[j] as Quaternion)
			up[j] = up[j].slerp(there, _speaks * clampf(big if j >= 5 else 0.85, 0.0, 1.0))
	if act_by > 0.001 and not act.is_empty():     # a hand that is at something has its back and its shoulders with it
		var ag: Array = act[0]
		var un := (ag[0] as Quaternion).inverse()
		for j: int in [1, 2, 3, 4, 5, 9]:
			var there := un * (ag[j] as Quaternion)
			if act.size() > 6:                 # how far that person's back had gone from how it stood, laid over how this one sits
				var rg: Array = act[6][0]
				there = there * ((rg[0] as Quaternion).inverse() * (rg[j] as Quaternion)).inverse() * up[j]
			up[j] = up[j].slerp(there, act_by * (0.6 if j in [3, 4] else 1.0))
	# weight, breath, and what it is told to do with its back
	var breath := sin(t * 1.25)
	var lean_q := func(k: float, y: float, z: float) -> Quaternion: return Quaternion.from_euler(Vector3(_lean.y * k, _turn * y + _gaze.y * y * 0.32, -_lean.x * z))
	_rot.clear()
	_pos.clear()
	_put("root", Basis.IDENTITY)
	var hq: Quaternion = (lean_q.call(0.5, 0.15, 0.0) as Quaternion) * hips_q
	_rot["hips"] = Basis(hq)
	var mid: Vector3 = ((_rest["thigh_l"] as Vector3) + (_rest["thigh_r"] as Vector3)) * 0.5
	var abed := _bed > 0.001
	if abed:
		_rot["hips"] = Basis(hq.slerp(_abed("hips"), _bed))
	var at: Vector3 = (pose[1] as Vector3) * _legs + Vector3(0, (_rest["foot_l"] as Vector3).y, 0) - (_rot["hips"] as Basis) * (mid - (_rest["hips"] as Vector3))
	at += Vector3(_lean.x * 0.35, -_lean.y * 0.03, _lean.y * 0.10)
	if _sit > 0.0:
		at = at.lerp(Vector3(_lean.x * 0.2, _seat + 0.085, 0.0), _sit)
	if abed:
		at = at.lerp(Vector3(_lean.x * 0.2, _bed_top + lerpf(0.095, 0.10, _sat), 0.0), _bed)
	_pos["hips"] = at
	# a look far down is not the neck's alone: past a quarter of a turn's half the upper back rounds with it
	var stoop := maxf(0.0, _gaze.x + _nod * 0.6 - 0.22) * 0.42 * (1.0 - _bed) if _neck else 0.0
	_put("spine", Basis((lean_q.call(0.75, 0.35, 0.9) as Quaternion) * Quaternion(Vector3.RIGHT, stoop * 0.35) * hips_q * up[1]))
	if abed:
		_put("spine", Basis((_rot["spine"] as Basis).get_rotation_quaternion().slerp(_abed("spine"), _bed)))
	_put("chest", Basis((lean_q.call(0.55 + 0.75, 0.85, 1.4) as Quaternion) * Quaternion(Vector3.RIGHT, stoop) * hips_q * up[2] * Quaternion.from_euler(Vector3(-breath * 0.010 + _swell * 0.010, 0, 0))))
	if abed:
		_put("chest", Basis((_rot["chest"] as Basis).get_rotation_quaternion().slerp(_abed("chest") * Quaternion.from_euler(Vector3(-breath * 0.022, 0, 0)), _bed)))
	# where the chest usually is just now: a slow follower, so what is held rides on breath, a turn, a lean
	if _calm_chest == null:
		_calm_chest = _rot["chest"]
		_calm_at = _pos["chest"]
	_calm_chest = Basis((_calm_chest as Basis).get_rotation_quaternion().slerp((_rot["chest"] as Basis).get_rotation_quaternion(), 1.0 - exp(-0.25 * delta)))
	_calm_at = _calm_at.lerp(_pos["chest"], 1.0 - exp(-0.25 * delta))
	_head = Quaternion.IDENTITY.slerp(hips_q * up[4], 0.35)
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
	for s: String in SIDES:
		if _id.has("elbp_" + s):                       # the round of the shoulder: muscle and cloth gather on top of a raised arm, so it leaves the coat level with it
			var heaps := smoothstep(0.5, 1.75, float(_high[s]))
			for g_: Array in [["delt_", 0.007], ["deltb_", 0.023], ["arma_", 0.016]]:
				_sk.set_bone_pose_position(_id[String(g_[0]) + s], (_rest[String(g_[0]) + s] as Vector3) - (_rest[String(_up[String(g_[0]) + s])] as Vector3) + Vector3(0.15 * (1.0 if s == "l" else -1.0), 1.0, 0.0) * float(g_[1]) * heaps)
		if _id.has("elbp_" + s):
			_sk.set_bone_pose_position(_id["elbp_" + s], (_rest["elbp_" + s] as Vector3) - (_rest["arm_" + s] as Vector3) + (_elbow_out[s] as Vector3))


## how a part of the back lies, in bed: from flat to sitting up
func _abed(part: String) -> Quaternion:
	var k := 0.0
	var a := 0.0
	var b := 0.0
	match part:
		"head":
			k = smoothstep(0.0, 0.62, _sat); a = -1.02 - 0.25 * (0.3 - prop_up); b = 0.05
		"chest":
			k = smoothstep(0.02, 0.78, _sat); a = -1.52 + prop_up; b = 0.20
		"spine":
			k = smoothstep(0.08, 0.90, _sat); a = -1.54 + prop_up * 0.55; b = 0.04
		"hips":
			k = smoothstep(0.16, 1.0, _sat); a = -1.54 + prop_up * 0.15; b = -0.24
	var turned := 0.0 if part == "hips" else _turn * (0.4 if part == "spine" else 0.9) + _gaze.y * (0.0 if part == "head" else 0.18)
	return Quaternion.from_euler(Vector3(lerpf(a, b, k), 0, 0)) * Quaternion.from_euler(Vector3(_lean.y * 0.5, turned if part != "head" else 0.0, -_lean.x * 0.6))


## which way the head would look if nothing turned it: ahead, or at the ceiling
func ahead() -> Basis:
	return Basis(Quaternion.IDENTITY.slerp(_abed("head"), _bed))


## the turn that keeps a head level, with a share of what the recorded head did; Portrait3D multiplies its own look on top
func level() -> Basis:
	return (_rot.get("chest", Basis.IDENTITY) as Basis).inverse() * ahead() * Basis.from_euler(Vector3(_nod, 0, 0)) * Basis(_head.slerp(Quaternion.IDENTITY, _bed))


const NECK := ["nk1", "nk2", "nk3", "nk4"]
const NECK_BEND := [0.22, 0.48, 0.72, 0.88]        # how much of a nod has happened that far up: the lower neck does most of it
const NECK_TURN := [0.14, 0.32, 0.52, 0.76]        # and of a turn: half of it is between the two topmost bones

func has_neck() -> bool:
	return _neck


## the head as it stands on the chest. The neck bends a little at every step from
## its root to between the ears, and the head goes round that place, not round its chin
func head_to(q: Quaternion) -> void:
	if q.w < 0.0:
		q = -q
	var twist := Quaternion(0.0, q.y, 0.0, q.w).normalized() if absf(q.y) + absf(q.w) > 1e-5 else Quaternion.IDENTITY
	var swing := q * twist.inverse()
	var far := swing.get_angle()
	if far > 0.80:                            # as far as a neck goes, and softly there
		swing = Quaternion(swing.get_axis(), 0.80 + 0.22 * (1.0 - exp(-(far - 0.80) / 0.22)))
	q = swing * twist
	var c: Vector3 = _rest["chest"]
	var at := (_rest["nk1"] as Vector3) - c
	for i in 4:
		var r := Quaternion.IDENTITY.slerp(swing, NECK_BEND[i]) * Quaternion.IDENTITY.slerp(twist, NECK_TURN[i])
		_sk.set_bone_pose_position(_id[NECK[i]], at)
		_sk.set_bone_pose_rotation(_id[NECK[i]], r)
		if i < 3:
			at += r * ((_rest[NECK[i + 1]] as Vector3) - (_rest[NECK[i]] as Vector3))
	var mid := Quaternion.IDENTITY.slerp(swing, NECK_BEND[1]) * Quaternion.IDENTITY.slerp(twist, NECK_TURN[1])
	var n: Vector3 = (_rest["neck"] as Vector3) - c
	_sk.set_bone_pose_position(_id["neck"], n)
	_sk.set_bone_pose_rotation(_id["neck"], mid)
	_sk.set_bone_pose_position(_id["head"], mid.inverse() * (at + q * ((_rest["head"] as Vector3) - (_rest["nk4"] as Vector3)) - n))
	_sk.set_bone_pose_rotation(_id["head"], mid.inverse() * q)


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
	var sure := bool(order.get("sure", false))      # HandPlay.gd has worked out every moment of it: nothing here smooths it again
	if order.is_empty() and _sit > 0.5:       # a free hand lies on its own thigh until the voice wants it
		order = _on_thigh(s, x)
		most = 1.0 - _speaks * 0.9
	elif order.is_empty() and hangs and _sit < 0.5 and _bed < 0.5 and _go < 0.25:      # an arm with nothing to do hangs from its shoulder, by its own weight: a little bent, a little before the leg, the back of the hand out and forward
		order = _at_side(s, x)
		most = 0.9 * (1.0 - _speaks * 0.8)
	var n: Dictionary = _now[s]
	if not order.is_empty():
		var goal := _hanging(s)
		goal.merge(order, true)
		var goes := float(order.get("with", 0.0))      # held before the chest, it moves as the chest does; on a counter it stays
		if goes > 0.0:
			var by := (_rot["chest"] as Basis) * (_calm_chest as Basis).inverse()
			var was: Vector3 = goal["at"]
			var c: Vector3 = _pos["chest"]
			goal["at"] = was.lerp(c + by * (was - _calm_at), goes)
			by = Basis(Quaternion.IDENTITY.slerp(by.get_rotation_quaternion(), goes))
			goal["fingers"] = by * (goal["fingers"] as Vector3)
			goal["palm"] = by * (goal["palm"] as Vector3)
		if not order.has("elbow"):            # elbows go back and a little out, and down for a hand held high
			goal["elbow"] = Vector3(0.30 * x, -0.45 - maxf(0.0, (order["at"] as Vector3).y - 1.1) * 3.0, -0.8)
		var k := 1.0 if own < 0.02 else 1.0 - exp(-float(order.get("ease", 5.0)) * 1.8 * delta)
		var was_there := n.duplicate()
		var by_way: Dictionary = _by[s]
		for key: String in ["at", "curl", "elbow"]:
			by_way[key] = lerp(by_way.get(key, n[key]), goal[key], k)
			n[key] = lerp(n[key], by_way[key], k)
		var turned := _facing(by_way.get("fingers", n["fingers"]), by_way.get("palm", n["palm"])).slerp(_facing(goal["fingers"], goal["palm"]), k)      # a hand turns over; blending two directions would flip it at half way
		by_way["fingers"] = turned * Vector3.UP
		by_way["palm"] = turned * Vector3.BACK
		turned = _facing(n["fingers"], n["palm"]).slerp(turned, k)
		var way: Dictionary = _way[s]
		if order.has("takes") and own >= 0.02:        # the way a hand really goes: slowly off, quickest half way, softly there
			if way.get("id") != order.get("id"):
				way = {"id": order.get("id"), "t": 0.0, "from": was_there}
				_way[s] = way
			way["t"] = float(way["t"]) + delta
			var u := clampf(float(way["t"]) / float(order["takes"]), 0.0, 1.0)
			u = u * u * u * (10.0 + u * (6.0 * u - 15.0))
			var from_: Dictionary = way["from"]
			for key: String in ["at", "curl", "elbow"]:
				n[key] = lerp(from_[key], goal[key], u)
				by_way[key] = n[key]
			turned = _facing(from_["fingers"], from_["palm"]).slerp(_facing(goal["fingers"], goal["palm"]), u)
			by_way["fingers"] = turned * Vector3.UP
			by_way["palm"] = turned * Vector3.BACK
		elif order.has("takes"):
			_way[s] = {"id": order.get("id"), "t": 99.0, "from": goal}
		else:
			_way[s] = {}
		n["fingers"] = turned * Vector3.UP
		n["palm"] = turned * Vector3.BACK
	if sure:
		for key: String in ["at", "fingers", "palm"]:
			n[key] = order[key]
		n["elbow"] = order.get("elbow", n["elbow"])
		n["curl"] = 0.3
		_by[s] = {}
		_way[s] = {}
	if tops.is_valid() and not order.has("through") and not sure:
		n = n.duplicate()                      # what is asked for stays as it was
		_over_the_table(s, n, delta, own)
	var takes_on := 5.6 if order.is_empty() else minf(7.4, 5.2 / float(order["takes"])) if order.has("takes") else 7.4
	_own_to[s] = lerpf(_own_to[s], 0.0 if order.is_empty() else most, 1.0 - exp(-takes_on * delta))
	own = lerpf(own, _own_to[s], 1.0 - exp(-takes_on * delta))
	if give > 0.0 and order.is_empty():      # a hand that is let go drifts back to its side, it doesn't drop
		if not (_let_go[s] as Dictionary).has("free"):
			_let_go[s] = {"free": true, "t": 0.0, "own": _own[s]}
		_let_go[s]["t"] = float(_let_go[s]["t"]) + delta / 1.1
		var gone := minf(float(_let_go[s]["t"]), 1.0)
		own = float(_let_go[s]["own"]) * (1.0 - gone * gone * gone * (10.0 + gone * (6.0 * gone - 15.0)))
		_own_to[s] = own
	elif give > 0.0 and order.has("takes"):  # nor does a free one jump to its work
		if (_let_go[s] as Dictionary).get("id") != order.get("id"):
			_let_go[s] = {"id": order.get("id"), "t": 0.0, "own": _own[s]}
		_let_go[s]["t"] = float(_let_go[s]["t"]) + delta / float(order["takes"])
		var come := minf(float(_let_go[s]["t"]), 1.0)
		own = lerpf(float(_let_go[s]["own"]), most, come * come * come * (10.0 + come * (6.0 * come - 15.0)))
		_own_to[s] = own
	else:
		_let_go[s] = {}
	if sure:                                 # it starts from where the arm was, so there is nothing to jump over but the elbow
		own = move_toward(float(_own[s]), 1.0, delta / 0.35)
		_own_to[s] = own
		_let_go[s] = {}
	_own[s] = own
	var begins := sure and not bool(_was_sure[s])
	# the shoulder gives a little toward a hand that reaches
	var chest: Basis = _rot["chest"]
	var clav := (over * Basis(hips_q * up[j0])).get_rotation_quaternion()
	clav = chest.get_rotation_quaternion().slerp(clav, 0.7)
	if own > 0.001:
		var reach := ((n["at"] as Vector3) - (_rest[arm] as Vector3))
		var cl := (chest * Basis.from_euler(Vector3(0, -x * clampf(reach.z, -0.2, 0.6) * 0.22, x * (0.012 * breath + clampf(reach.y + 0.35, 0.0, 0.6) * 0.35)))).get_rotation_quaternion()
		clav = clav.slerp(cl, own * (1.0 - 0.75 * act_by if sure else 1.0))
	# an arm that goes up takes its shoulder along: the first bit is the arm's own, after that about a quarter of it is the shoulder's. Without it the arm seems to hang from the ribs
	if _id.has("elbp_" + s):                   # only the bodies whose shoulder joint is where it should be (tools/figure/hands/put_on.py)
		_lifts[s] = lerpf(_lifts[s], LIFTS * maxf(0.0, float(_high[s]) - 0.42), 1.0 - exp(-9.0 * delta))
		clav = (chest * Basis(Vector3(0, 0, 1), x * float(_lifts[s])) * chest.inverse()).get_rotation_quaternion() * clav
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
		if sure:                               # nobody locks an elbow to reach: an arm that is stretched right out snaps when it comes back
			var far_ := to.length() / (la + lb)
			if far_ > 0.93:
				d = (la + lb) * (0.93 + 0.055 * (1.0 - exp(-(far_ - 0.93) / 0.055)))
		to = to.normalized()
		var ca := clampf((la * la + d * d - lb * lb) / (2.0 * la * d), -1.0, 1.0)
		if give > 0.0 and sure:
			var is_bent := acos(ca)
			if begins and float(_bent[s]) >= 0.0:      # how it was bent when this began goes over into how it has to be
				_bent_more[s] = clampf(float(_bent[s]) - is_bent, -0.5, 0.5)
			_bent_more[s] = float(_bent_more[s]) * exp(-7.0 * delta)
			_bent[s] = is_bent + float(_bent_more[s])
			if absf(float(_bent_more[s])) > 0.002:
				ca = cos(_bent[s])
				if la * sin(_bent[s]) < lb:
					d = la * ca + sqrt(lb * lb - pow(la * sin(_bent[s]), 2.0))
		elif give > 0.0:                         # an arm stretched out straight bends a lot for the first inch the hand comes back: the elbow takes a moment over it, and the hand goes with it
			var bent_ := acos(ca)
			_bent[s] = bent_ if float(_bent[s]) < 0.0 else lerpf(_bent[s], bent_, 1.0 - exp(-delta / give))
			ca = cos(_bent[s])
			var off := la * sin(_bent[s])
			if off < lb:
				d = la * ca + sqrt(lb * lb - off * off)
		var pole: Vector3 = (n["elbow"] as Vector3)
		pole = (pole - to * pole.dot(to)).normalized()
		if sure:                                # a hand close up to its own shoulder leaves the elbow free to spin round: it has weight, so it takes its time over it
			var held_: Vector3 = _pole[s]
			if begins or held_ == Vector3.ZERO or delta <= 0.0:
				_pole_v[s] = 0.0
			else:
				held_ = (held_ - to * held_.dot(to)).normalized()
				var by_r := held_.signed_angle_to(pole, to)
				var wants_v := clampf(by_r / delta, -minf(sqrt(2.0 * 32.0 * absf(by_r)), 9.0), minf(sqrt(2.0 * 32.0 * absf(by_r)), 9.0))
				_pole_v[s] = move_toward(float(_pole_v[s]), wants_v, 32.0 * delta)
				pole = held_.rotated(to, float(_pole_v[s]) * delta)
			_pole[s] = pole
		var a := (to * ca + pole * sqrt(1.0 - ca * ca)).normalized()
		var b2 := (to * d - a * la).normalized()
		var hinge := pole.cross(to).normalized()              # the elbow is a hinge: both halves turn about the same line
		var rest_to := (ra + rb).normalized()
		var rest_pole := (ra - rest_to * ra.dot(rest_to)).normalized()
		var rest_hinge := rest_pole.cross(rest_to).normalized()
		var fingers := ((_rest["fing2_" + s] as Vector3) - (_rest[wrist] as Vector3)).normalized()
		var wants := (_frame(n["fingers"], n["palm"]) * _frame(fingers, Vector3(-x, 0, -0.1)).inverse()).get_rotation_quaternion()
		# a hand that is turned far takes its elbow along: the arm swings about the line from shoulder to wrist until no joint is asked too much (a hand over the head turns its shoulder another way, so there only the wrist counts)
		var h_ := 0.07
		var low := 1.0 - smoothstep(-0.05, 0.15, (n["at"] as Vector3).y - from.y)
		var at_: float = _swing_to[s]
		var cost := func(w: float) -> float: return _strain(Basis(to, w), a, b2, hinge, _frame(ra, rest_hinge).inverse(), _frame(rb, rest_hinge).inverse(), wants, ra.normalized(), rb.normalized(), clav, low) + 400.0 * w * w
		var c0: float = cost.call(at_)
		var cp: float = cost.call(at_ + h_)
		var cm: float = cost.call(at_ - h_)
		var bow := cp + cm - 2.0 * c0
		var go := -h_ * (cp - cm) * 0.5 / bow if bow > 0.01 else signf(cm - cp) * h_
		var most_: float = n.get("steady", 0.6)            # "steady": the elbow stays where it was asked to be, give or take this
		_swing_to[s] = clampf(at_ + clampf(go, -h_, h_) * minf(1.0, 12.0 * delta), -most_, most_)
		_swing[s] = lerpf(_swing[s], _swing_to[s], 1.0 - exp(-4.6 * delta))       # it comes along as calmly as the rest
		var by_ := Basis(to, _swing[s])
		a = by_ * a
		b2 = by_ * b2
		hinge = by_ * hinge
		f_arm = f_arm.slerp((_frame(a, hinge) * _frame(ra, rest_hinge).inverse()).get_rotation_quaternion(), own)
		f_fore = f_fore.slerp((_frame(b2, hinge) * _frame(rb, rest_hinge).inverse()).get_rotation_quaternion(), own)
		f_hand = f_hand.slerp(wants, own)
		curl = lerpf(curl, n["curl"], own)
		_thumb[s] = lerpf(_thumb[s], float(order.get("thumb", 0.0)) * own, 1.0 - exp(-6.0 * delta) if not bool(order.get("at_once", false)) else 1.0)
	_was_sure[s] = sure
	_rot[arm] = Basis(f_arm)
	_high[s] = (chest.inverse() * (Basis(f_arm) * ((_rest[fore] as Vector3) - (_rest[arm] as Vector3)))).normalized().angle_to(Vector3.DOWN)
	_put(fore, Basis(f_fore))
	# half the hand's roll is taken by the forearm
	var rest_f := ((_rest["fing2_" + s] as Vector3) - (_rest[wrist] as Vector3)).normalized()
	var h := Basis(f_hand)
	var fr: Basis = _rot[fore]
	var q := (fr.inverse() * h).get_rotation_quaternion()
	var ax := ((_rest[wrist] as Vector3) - (_rest[fore] as Vector3)).normalized()
	var along_: Vector3 = fr * ax
	var points: Vector3 = h * ax
	var bent := along_.angle_to(points)
	asks[s] = Vector2(rad_to_deg(bent), rad_to_deg(absf(_about(q, ax)))) if own > 0.9 else Vector2.ZERO
	if bent > 1.4:                            # nor does a wrist fold shut
		h = Basis(points.cross(along_).normalized(), bent - 1.4) * h
		q = (fr.inverse() * h).get_rotation_quaternion()
	var roll := _about(q, ax)
	var most_ := deg_to_rad(112.0)             # palm up to palm down is a half turn and a little
	var rolled := clampf(roll, -most_, most_)
	if _roll[s] != null:                      # and from one end of its turn to the other it goes the long way, back through the middle, at a pace an arm has
		rolled = move_toward(float(_roll[s]), rolled, 6.0 * delta)
	_roll[s] = rolled
	if absf(rolled - roll) > 0.0005:
		h = fr * Basis(ax, rolled) * Basis(ax, -roll) * fr.inverse() * h
		roll = rolled
	_put("twist_" + s, fr * Basis(ax, roll * (0.5 if _soft else 0.55)))
	_put(wrist, h)
	if _soft:
		_put("forea_" + s, fr * Basis(ax, roll * 0.25))
		_put("twista_" + s, fr * Basis(ax, roll * 0.78))
		var sq := (_rot[sh] as Basis).get_rotation_quaternion()
		var up_ax := ((_rest[fore] as Vector3) - (_rest[arm] as Vector3)).normalized()
		var rel := sq.inverse() * f_arm
		var r2 := _about(rel, up_ax)
		r2 = float(_round[s]) + wrapf(r2 - float(_round[s]), -PI, PI)      # past half a turn it goes on, it does not jump to the other side
		if absf(r2) > PI * 1.25:
			r2 = wrapf(r2, -PI, PI)
		_round[s] = r2
		var swung := rel * Quaternion(up_ax, -r2)                  # the arm as it hangs from the shoulder, before it turns about itself
		for g_: Array in [["delt_", 0.34, 0.08], ["deltb_", 0.67, 0.18], ["arma_", 1.0, 0.32], ["armb_", 1.0, 0.7]]:
			_put(String(g_[0]) + s, Basis(sq * Quaternion.IDENTITY.slerp(swung, g_[1]) * Quaternion(up_ax, r2 * float(g_[2]))))
		_between(arm, fore, ["elba_", "elbb_", "elbc_"], s)
		if _id.has("elbp_" + s):               # the point of the elbow: the bone under the cloth stands out more, the further the arm is bent
			_put("elbp_" + s, _rot["elbb_" + s])
			var b_up := (_rot[arm] as Basis) * ((_rest[fore] as Vector3) - (_rest[arm] as Vector3)).normalized()
			var b_on := (_rot[fore] as Basis) * ax
			_elbow_out[s] = (_rot[arm] as Basis).inverse() * (b_up - b_on) * 0.0125 * smoothstep(0.35, 1.9, b_up.angle_to(b_on))
	var line := Vector3(-x, 0, -0.1).cross(rest_f).normalized()     # knuckles bend toward the palm about this
	if _id.has("wri_" + s):                   # half of what the wrist bends, for the skin round it (Fingers.gd, the real hands)
		var mid_ := (fr * Basis(ax, roll * 0.78)).get_rotation_quaternion()
		_put("wri_" + s, Basis(mid_.slerp(h.get_rotation_quaternion(), 0.5)))
	if _shape.has(s):                         # five fingers (Fingers.gd): a shape by its name, or as closed as was asked
		var goes_to: Dictionary = _closed(0.30 - _speaks * 0.12)
		if sure:
			goes_to = Fingers.mix(_shape[s], order["shape"], smoothstep(0.0, 1.0, own))
		elif own > 0.001:
			goes_to = Fingers.mix(goes_to, Fingers.shape(order["pose"]) if order.has("pose") else _closed(curl), own)
		var k2 := 1.0 if bool(order.get("at_once", false)) or own < 0.02 and not _shaped.has(s) else 1.0 if sure else 1.0 - exp(-8.0 * delta)
		_shaped[s] = true
		_shape[s] = Fingers.mix(_shape[s], goes_to, k2)
		var by_: Dictionary = Fingers.bend(_sk, s, _shape[s])
		for b_: String in by_:
			_put(b_, h * (by_[b_] as Basis))
	_put("fing1_" + s, h * Basis(line, -curl * 1.25))
	_put("fing2_" + s, (_rot["fing1_" + s] as Basis) * Basis(line, -curl * 1.35))
	_put("thumb_" + s, h * Basis(rest_f, x * (curl * 0.35 + _thumb[s])))


const Fingers := preload("res://scripts/vn/Fingers.gd")
var _shape := {}                             # side -> the hand's shape just now, where it has fingers
var _shaped := {}

static func _closed(curl: float) -> Dictionary:
	if curl < 0.28:
		return Fingers.mix(Fingers.shape("flat"), Fingers.shape("easy"), clampf(curl / 0.28, 0.0, 1.0))
	return Fingers.mix(Fingers.shape("easy"), Fingers.shape("fist"), clampf((curl - 0.28) / 0.72, 0.0, 1.0))


## how much of a turn goes about this line
static func _about(q: Quaternion, ax: Vector3) -> float:
	return wrapf(2.0 * atan2(Vector3(q.x, q.y, q.z).dot(ax), q.w), -PI, PI)


var _was_sure := {"l": false, "r": false}
var _bent_more := {"l": 0.0, "r": 0.0}
var _pole := {"l": Vector3.ZERO, "r": Vector3.ZERO}      # which way the elbow points, and how fast it is going round
var _pole_v := {"l": 0.0, "r": 0.0}
const LIFTS := 0.26               ## of how far an arm is up, the shoulder's part
var _high := {"l": 0.0, "r": 0.0}
var _lifts := {"l": 0.0, "r": 0.0}
var _elbow_out := {"l": Vector3.ZERO, "r": Vector3.ZERO}

# three bones deal a bend out between two
func _between(a: String, b: String, three: Array, s: String) -> void:
	var qa := (_rot[a] as Basis).get_rotation_quaternion()
	var qb := (_rot[b] as Basis).get_rotation_quaternion()
	for i in 3:
		_put(String(three[i]) + s, Basis(qa.slerp(qb, 0.25 * (i + 1))))


# how far past comfortable an arm held like this turns its shoulder, its forearm and its wrist
func _strain(by: Basis, a: Vector3, b2: Vector3, hinge: Vector3, ra_: Basis, rb_: Basis, wants: Quaternion, ra: Vector3, rb: Vector3, clav: Quaternion, low: float) -> float:
	var h := by * hinge
	var qa := (_frame(by * a, h) * ra_).get_rotation_quaternion()
	var qb := (_frame(by * b2, h) * rb_).get_rotation_quaternion()
	var roll := absf(_about(qb.inverse() * wants, rb))
	var turn_ := absf(_about(clav.inverse() * qa, ra))
	var bend := acos(clampf((qb * rb).dot(wants * rb), -1.0, 1.0))
	return pow(rad_to_deg(maxf(0.0, roll - 1.45)), 2.0) + low * pow(rad_to_deg(maxf(0.0, turn_ - 1.2)), 2.0) + pow(rad_to_deg(maxf(0.0, bend - 1.2)), 2.0)


var _thumb := {"l": 0.0, "r": 0.0}           # how far round a held thing the thumb goes
## how high a table is at a place (0 where there is none): SplatStage gives it from the place's .tops.bin
var tops := Callable()
var _lift := {"l": 0.0, "r": 0.0}
var _tilt := {"l": 0.0, "r": 0.0}

## no hand goes into a table: the wrist stays a palm over it, and the fingertips on it
func _over_the_table(s: String, n: Dictionary, delta: float, own: float) -> void:
	var f := (n["fingers"] as Vector3).normalized()
	var wrist := place * (n["at"] as Vector3)
	var tip := place * ((n["at"] as Vector3) + f * 0.165)
	var here := maxf(float(tops.call(wrist)), float(tops.call(place * ((n["at"] as Vector3) - f * 0.05))))
	var there := maxf(float(tops.call(tip)), float(tops.call(wrist.lerp(tip, 0.6))))
	var want := 0.0
	if here > 0.0 and wrist.y > here - 0.10:
		want = maxf(0.0, here + 0.038 - wrist.y)
	var k := 1.0 - exp(-9.0 * delta) if own > 0.05 else 1.0
	_lift[s] = lerpf(_lift[s], want, k)
	var up := 0.0
	var palm_down := maxf(0.0, -(n["palm"] as Vector3).normalized().y)
	if there > 0.0 and tip.y > there - 0.17:      # the fingers bend toward the palm as they curl: that reaches lower
		var low := tip.y + maxf(want, _lift[s]) - float(n["curl"]) * 0.11 * palm_down
		up = clampf((there + 0.014 - low) / 0.165, 0.0, 1.2)
	_tilt[s] = lerpf(_tilt[s], up, k)
	n["at"] = (n["at"] as Vector3) + Vector3(0, _lift[s] / size, 0)
	if _tilt[s] > 0.001:
		n["fingers"] = f + Vector3(0, _tilt[s], 0)


## how high the ground is at a place: SplatStage gives it where there is more than one height
var ground := Callable()

# where a foot is: as recorded while it swings, where it was put down while it carries
func _tread(s: String, delta: float, want: Vector3, carries: bool, walk: float, yaw: float) -> Array:
	var f: Dictionary = _foot[s]
	var there := place * want
	if ground.is_valid():                      # a slope or a stair: each foot at its own height, the body at the middle of them
		there.y += float(ground.call(there)) - place.origin.y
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
	if _sit < 0.4 and _bed < 0.4:
		var tr := _tread(s, delta, foot, float(pose[4 if s == "l" else 5]) > 0.5, walk, place.basis.orthonormalized().get_euler().y + atan2(toe.x, toe.z))
		foot = place.affine_inverse() * (tr[0] as Vector3)
		sole = Basis(Vector3.UP, tr[1]) * sole * Basis(Vector3(1, 0, 0), float(tr[2]) * 0.18)
	else:
		_foot[s]["last"] = null
	if _sit > 0.001:
		foot = foot.lerp(Vector3((0.10 + knees) * x, ground + feet_up, (_rest[ft] as Vector3).z + feet_out), _sit)
		pole = pole.lerp(Vector3(knees * 1.6 * x, 0.75, 1.0), _sit)
		sole = Basis(sole.get_rotation_quaternion().slerp(Quaternion.from_euler(Vector3(0, x * 0.12, 0)), _sit))
		if pedals >= 0.0:                     # the cranks turn under the saddle, half a turn apart; the toe drops as the foot comes up
			var turn_ := pedals + (0.0 if s == "l" else PI)
			foot = foot.lerp(Vector3(0.105 * x, 0.385 + 0.165 * cos(turn_), 0.085 + 0.165 * sin(turn_)) / size, _sit)
			pole = pole.lerp(Vector3(0.10 * x, 0.55, 1.0), _sit)
			sole = Basis(Quaternion.from_euler(Vector3(0.10 - 0.22 * sin(turn_), 0, 0)))
		if cross > 0.001:                     # each foot under the other shin, on its outer edge, the knees out and low
			var c := cross * _sit
			foot = foot.lerp(Vector3(-0.065 * x, _seat + 0.050, 0.270 if s == "l" else 0.195), c)
			pole = pole.lerp(Vector3(x, 0.30, 0.30), c)
			var y := Vector3(-0.96 * x, -0.05, 0.16).normalized()      # along the foot: across, a little forward
			var up := Vector3(0.0, 0.62, 0.78)
			up = (up - y * up.dot(y)).normalized()
			sole = Basis(sole.get_rotation_quaternion().slerp(Basis(up.cross(y), up, y).get_rotation_quaternion(), c))
	if _bed > 0.001:                          # along the mattress, the knees a little up, the toes to the ceiling
		foot = foot.lerp(from * Vector3(1, 0, 1) + Vector3(0.03 * x, _bed_top + 0.07, (ra.length() + rb.length()) * (0.975 - 0.02 * (x + 1.0))), _bed)
		pole = pole.lerp(Vector3(0.18 * x, 1.0, 0.0), _bed)
		sole = Basis(sole.get_rotation_quaternion().slerp(Quaternion.from_euler(Vector3(-1.05, x * 0.35, 0)), _bed))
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
	if _soft:
		_between(th, sn, ["knea_", "kneb_", "knec_"], s)
