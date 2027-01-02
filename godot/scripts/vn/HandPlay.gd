extends RefCounted
## HandPlay — what two arms do, from where they are to where they are wanted and back (draft 1, 2027-01-01).
##
## Andy: "starting nailing basic hand and arm movement. get this right. it's never been fixed and never looked right."
## Until now a hand was sent to a place and the place was smoothed: every joint set off together and arrived together, along
## a ruler, with the fingers closed as they would be at the end. A hand doesn't go like that. It sets off slowly and is
## quickest before half way; its path bends a little, up and out; it is turned the right way well before it gets there; the
## fingers open wider than the thing on the way and close on it in the last third; whoever reaches far takes the shoulder
## and the back along; and a thing that is held is carried, so it is the cup that stays level and the hand that follows.
##
##   var hp := HandPlay.new(body, skeleton, figure)
##   hp.go("r", {"to": "tumbler", "on": glass, "takes": 1.1})      reach for a thing and close on it
##   hp.carry("r", Transform3D, 1.3)                                what it holds goes there
##   hp.leave("r")                                                  let go, and back to the side
##   hp.step(delta)                                                 every frame, before the body's own step
##
## Places are metres in the space of the node the figure stands in: it faces +z, its left is +x.

const Fingers := preload("res://scripts/vn/Fingers.gd")
const BodyPlay := preload("res://scripts/vn/BodyPlay.gd")

var body: RefCounted
var sk: Skeleton3D
var node: Node3D
var _s := {"l": {}, "r": {}}
var lean := Vector2.ZERO              ## what the figure does with its back anyway; reaching comes on top
var turn := 0.0
var tops := Callable()                ## how high a table is under a place (-9 where there is none): no finger goes through it on the way
var _elbow := {}                      # which way each elbow points just now
var _clear := {"l": 0.0, "r": 0.0}
var back := 0.9                       ## how much of what the recorded person's back did this one's does
var _rec := {"l": {}, "r": {}}        # the recorded move each hand is going by just now, and how far it has got
var _act := {"s": "", "by": 0.0, "by_to": 0.0}
static var _ways := {}                # how far along its way a recorded hand was, by stretch of recording

# which stretch of which recording a hand goes by when nobody says: [take, from, to] in its own seconds (tools/figure/moves.py)
const AS := {"reach": ["glass", 3.55, 4.63], "draw": ["glass", 4.95, 5.55], "raise": ["glass", 5.0, 6.25], "lower": ["glass", 6.65, 7.3], "set": ["glass", 7.5, 8.12], "leave": ["device", 6.95, 7.85, "other"], "lift": ["device", 1.0, 1.85], "drop": ["device", 6.95, 7.9]}


func _init(b: RefCounted, bones: Skeleton3D, stands: Node3D) -> void:
	body = b
	sk = bones
	node = stands
	body.set("hangs", true)


func _to_node() -> Transform3D:
	return node.global_transform.affine_inverse() * sk.global_transform


## the hand as it is now: where the wrist is, and which way it faces (y along the fingers, z out of the palm)
func now(s: String) -> Transform3D:
	var t := _to_node() * (body.call("grip", s) as Transform3D)
	return Transform3D(t.basis.orthonormalized(), t.origin)


## where a hand sets off from that was the body's own till now: where the body was taking it. Half of an arm may still be a
## recording's, and the other half goes on from there without a jump
func _sets_off(s: String) -> Transform3D:
	var own := float((body.get("_own") as Dictionary)[s])
	if own < 0.02 or not (body.get("_rot") as Dictionary).has("chest"):
		return now(s)
	var n: Dictionary = (body.get("_now") as Dictionary)[s]
	var t := _to_node()
	var b := t.basis.orthonormalized() * Basis(body.call("_facing", n["fingers"], n["palm"]) as Quaternion)
	return Transform3D(b, t * (n["at"] as Vector3))


static func ease_(u: float) -> float:
	u = clampf(u, 0.0, 1.0)
	return u * u * u * (10.0 + u * (6.0 * u - 15.0))


## a reach is quickest a little before half way, and takes its time at the end
static func reach_(u: float) -> float:
	u = clampf(u, 0.0, 1.0)
	return ease_(pow(u, 0.86))


static func facing(f: Vector3, p: Vector3) -> Basis:
	f = f.normalized()
	p = (p - f * p.dot(f)).normalized()
	return Basis(f.cross(p), f, p)


## where the wrist has to be for the thing to lie there
func wrist_for(thing: String, s: String, at: Transform3D) -> Transform3D:
	var h := Fingers.real_hold(thing, s)
	var b := at.basis.orthonormalized() * (h["basis"] as Basis).inverse()
	return Transform3D(b, at.origin - b * (h["at"] as Vector3) * _size(s))


func thing_in(thing: String, s: String, hand: Transform3D) -> Transform3D:
	var h := Fingers.real_hold(thing, s)
	return Transform3D(hand.basis * (h["basis"] as Basis), hand.origin + hand.basis * (h["at"] as Vector3) * _size(s))


func _size(s: String) -> float:
	return Fingers.span(sk, s) * _to_node().basis.get_scale().y


func holds(s: String) -> bool:
	return (_s[s] as Dictionary).has("held")


func busy(s: String) -> bool:
	var m: Dictionary = _s[s]
	return not m.is_empty() and float(m.get("t", 0.0)) < float(m.get("takes", 0.0))


## Send a hand. "hand": Transform3D where the wrist goes; or "to": a hold by its name and "on": the Node3D to take, or "at": where that thing is.
## "pose": the shape it has there; "pre": the one it has on the way; "takes" seconds; "arc" metres its way bows, "by": which way;
## "fixed": it stays where it is; "from_side": how it comes at the thing, in the hand's own space; "elbow"
func go(s: String, o: Dictionary) -> void:
	var m: Dictionary = _s[s]
	var was := _shape_now(s)
	var from := _sets_off(s) if m.is_empty() else (m.get("bare", m["hand"]) as Transform3D)
	var n := {"from": from, "shape_from": was, "t": 0.0, "takes": float(o.get("takes", 1.0)), "hand": from, "elbow": o.get("elbow", null), "shape": was, "apart": float(o.get("apart", 0.16))}
	if m.has("held") and not bool(o.get("lets", false)):
		n["held"] = m["held"]
	if o.has("to"):
		var thing: Node3D = o.get("on", null)
		var at: Transform3D = o["at"] if o.has("at") else node.global_transform.affine_inverse() * thing.global_transform
		n["goal"] = wrist_for(String(o["to"]), s, at)
		n["pose"] = Fingers.shape(Fingers.real_hold(String(o["to"]), s)["pose"])
		n["pre"] = Fingers.shape(o["pre"]) if o.has("pre") else Fingers.opened(n["pose"])
		n["side"] = o.get("from_side", Vector3(0, 0.05, 0.03))
		n["touches"] = true
		if thing != null:
			n["takes_hold"] = {"thing": String(o["to"]), "node": thing, "fixed": bool(o.get("fixed", false))}
	else:
		n["goal"] = o["hand"]
		n["pose"] = Fingers.shape(o["pose"]) if o.has("pose") else was
		if o.has("pre"):
			n["pre"] = Fingers.shape(o["pre"])
	if bool(o.get("flat", false)):
		n["flat"] = true                       # it stays on the table all the way
	if bool(o.get("lies", false)):
		n["touches"] = true                    # it lies on something: nothing sways there
	if o.has("live"):
		n["live_hand"] = o["live"]
	if o.has("loose"):
		n["loose"] = o["loose"]
	var far := (n["goal"] as Transform3D).origin.distance_to(from.origin)
	_round_the_edge(n)
	if m.has("touches"):
		n["off_it"] = true
	n["cords"] = float(m.get("cords", 0.0))
	_goes_as(s, n, o.get("as", "reach" if far > 0.10 else null))
	_melt(n, m)
	n["bow"] = (o.get("by", Vector3(0, 1, 0)) as Vector3) * float(o.get("arc", clampf(far * 0.13, 0.0, 0.07))) * (0.4 if n.has("rec") else 1.0)
	_unhurried(s, n)
	_s[s] = n


## what it holds goes there, level or tilted as told; the hand comes along
func carry(s: String, where_: Variant, takes: float, arc := 0.05, elbow: Variant = null, as_: Variant = "", loose := 0.13) -> void:
	var m: Dictionary = _s[s]
	if m.has("takes_hold"):                    # told to go on before it had quite arrived
		m["held"] = m["takes_hold"]
	if not m.has("held"):
		return
	var h: Dictionary = m["held"]
	var to: Transform3D = (where_ as Callable).call() if where_ is Callable else where_      # lips move: then it is asked again every frame
	var from := thing_in(String(h["thing"]), s, m["hand"])
	var n := {"from": m["hand"], "hand": m["hand"], "held": h, "carry": [from, to], "goal": wrist_for(String(h["thing"]), s, to), "shape_from": m["shape"], "shape": m["shape"], "pose": m["shape"], "t": 0.0, "takes": takes, "bow": Vector3(0, arc, 0), "elbow": elbow, "apart": 0.0}
	if m.has("touches"):
		n["off_it"] = true
	n["loose"] = loose
	if tops.is_valid() and absf(to.origin.y - float(tops.call(to.origin))) < 0.012:
		n["touches"] = true                    # it is put down there
	if where_ is Callable:
		n["live"] = where_
	if takes > 0.2:
		_goes_as(s, n, as_ if not (as_ is String and as_ == "") else "raise" if to.origin.y > from.origin.y + 0.12 else "lower" if to.origin.y < from.origin.y - 0.12 else "reach" if to.origin.z > from.origin.z else "draw")
	elif m.has("plays"):
		n["plays"] = _goes_on(m)
	_melt(n, m)
	_unhurried(s, n)
	_s[s] = n


## let go of it where it is: the fingers open first, then the hand backs off the way it came
func let_go(s: String, takes := 0.5, back := Vector3(0, -0.06, -0.03), open_: Variant = null, with_it := false) -> void:
	var m: Dictionary = _s[s]
	if m.has("held"):
		_put_down(m["held"], s, m["hand"])
	var h: Transform3D = m["hand"]
	var on_: Variant = _goes_on(m)
	_s[s] = {"from": h, "hand": h, "goal": Transform3D(h.basis, h.origin + h.basis * (back if s == "r" else back * Vector3(-1, 1, 1))), "shape_from": m["shape"], "shape": m["shape"], "pose": Fingers.opened(m["shape"], 1.15) if open_ == null else Fingers.shape(open_), "t": 0.0, "takes": takes, "bow": Vector3.ZERO, "elbow": m.get("elbow"), "apart": 0.1, "opens_first": not with_it}
	if with_it:                                # out of a handle: it opens while it draws back, as it closed while it came
		_s[s]["backs_out"] = true
	if on_ != null:                            # its back stays where it was meanwhile
		_s[s]["plays"] = on_


## nothing more to do: it goes back to the side, or to the thigh, and is the body's own again
func leave(s: String, takes := 1.15, as_: Variant = "leave") -> void:
	var m: Dictionary = _s[s]
	var free: Dictionary = body.call("free_place", s)
	if m.is_empty() or free.is_empty() or not m.has("hand"):
		drop(s)
		return
	if m.has("held"):
		_put_down(m["held"], s, now(s))
	var t := _to_node()
	var goal := Transform3D(facing(t.basis.orthonormalized() * (free["fingers"] as Vector3), t.basis.orthonormalized() * (free["palm"] as Vector3)), t * (free["at"] as Vector3))
	go(s, {"hand": goal, "pose": free.get("pose", "rest"), "takes": takes, "arc": 0.0, "lets": true, "as": as_})
	(_s[s] as Dictionary)["home"] = true


## A scene tells a hand, every frame, where it should be now (SplatStage.gd). The first time it hears of a new place ("key") it
## sets off for it as a hand does; after that it stays with the place, wherever that goes: a chest that breathes, a page that fills.
## o: "goal": Transform3D, "pose": a shape or its name, "takes": seconds or -1, "elbow", "steady", "lies": it lies on something, "at_once"
func tell(s: String, key: Variant, o: Dictionary) -> void:
	var m: Dictionary = _s[s]
	var goal: Transform3D = o["goal"]
	var at_once := bool(o.get("at_once", false))
	if m.is_empty() or m.get("key") != key or at_once and float(m["t"]) < float(m["takes"]):
		var from := _sets_off(s) if m.is_empty() else (m.get("bare", m["hand"]) as Transform3D)
		var far := from.origin.distance_to(goal.origin)
		var turns := from.basis.get_rotation_quaternion().angle_to(goal.basis.get_rotation_quaternion())
		var asked := float(o.get("takes", -1.0))
		var takes := asked if asked > 0.0 else clampf(0.42 + far * 1.15 + turns * 0.16, 0.45, 1.6)      # calmly: as long as that far takes somebody who isn't in a hurry
		var way: Variant = null if far < 0.10 else "raise" if goal.origin.y > from.origin.y + 0.14 else "lower" if goal.origin.y < from.origin.y - 0.14 else "reach" if goal.origin.z > from.origin.z else "draw"
		go(s, {"hand": goal, "pose": o["pose"], "takes": 0.01 if at_once else takes, "elbow": o.get("elbow"), "as": null if at_once else way, "lies": o.get("lies", false)})
		m = _s[s]
		if asked > 0.0 and not at_once:        # what comes next was set by this: a little late it may be
			asked = maxf(asked, far * 0.62)      # but not so quickly that no arm could
			var late := float(m["takes"]) / maxf(asked * 1.7, 0.45)
			if late > 1.0:
				m["takes"] = float(m["takes"]) / late
				if m.has("plays"):
					m["plays"]["rate"] = float(m["plays"]["rate"]) * late
		m["key"] = key
		m["named"] = o["pose"]
		if at_once:
			m["t"] = 9.0
			m["shape"] = m["pose"]
			m["hand"] = goal
			_elbow.erase(s)
	if m.has("told") and not at_once:          # the place itself jumped (it was given something, and holds it another way): the hand gets there in its own time
		var was_: Transform3D = m["told"]
		var by_ := goal.origin - was_.origin      # a body that turns moves it too, but evenly
		var jumps := by_.distance_to(m.get("told_by", by_ if float(m["t"]) < 0.1 else Vector3.ZERO)) > 0.016
		m["told_by"] = by_
		if jumps or was_.basis.get_rotation_quaternion().angle_to(goal.basis.get_rotation_quaternion()) > 0.16:
			var hand: Transform3D = m.get("bare", m["hand"])
			m["slip"] = {"from": hand, "t": 0.0, "takes": clampf(0.30 + was_.origin.distance_to(goal.origin) * 2.5, 0.35, 0.7)}
	m["told"] = goal
	m["goal"] = goal
	if o.has("steady"):
		m["steady"] = o["steady"]
	if not is_same(m["named"], o["pose"]) and m["named"] != o["pose"]:      # the same place, another shape: it took something, or a thumb types
		m["named"] = o["pose"]
		if bool(o.get("busy", false)):
			if float(m["t"]) >= float(m["takes"]):
				m.erase("sh")
				m["pose"] = Fingers.shape(o["pose"])
				m["shape_from"] = m["pose"]
		else:
			shape(s, o["pose"], 0.30)


## at once
func drop(s: String) -> void:
	_s[s] = {}
	_elbow.erase(s)
	body.call("hand", s, {})


func _put_down(h: Dictionary, s: String, hand: Transform3D) -> void:
	var n: Node3D = h["node"]
	if bool(h.get("fixed", false)):          # a door's handle goes where the door goes
		return
	if n != null and is_instance_valid(n):
		n.global_transform = node.global_transform * thing_in(String(h["thing"]), s, hand)


## this move goes the way a recorded one went, from there to there
func _goes_as(s: String, n: Dictionary, as_: Variant) -> void:
	if as_ == null or float(n["takes"]) < 0.25 or not body.has_method("moment"):
		return
	var a: Array = AS[as_] if as_ is String else as_
	var flip := s == "l" if a.size() < 4 else (s == "r" if a[3] is String else bool(a[3]))      # "other": what the recorded person's other hand did
	var way := _way_of(s, a, flip)
	_nr += 1
	n["plays"] = {"nr": _nr, "take": a[0], "from": float(a[1]), "rate": (float(a[2]) - float(a[1])) / float(n["takes"]), "flip": flip}
	var ends := []
	for t: float in [a[1], a[2]]:
		ends.append(_nat(s, body.call("moment", a[0], t, flip)))
	var rec := {"way": _rounded(way, 0.075 / maxf(float(n["takes"]), 0.2)), "ends": ends}
	var far := (ends[0][0] as Transform3D).origin.distance_to((ends[1][0] as Transform3D).origin)
	rec["big"] = clampf((n["from"] as Transform3D).origin.distance_to((n["goal"] as Transform3D).origin) / maxf(far, 0.05), 0.35, 1.25)
	rec["big"] = float(rec["big"]) * clampf(1.5 / float(n["plays"]["rate"]), 0.3, 1.0)      # hurried through, the small things it did on the way would be jerks
	n["rec"] = rec


const FASTEST := 1.35                 # metres a second: nobody in a room takes a glass faster than this

## a move that would have to be quicker than that takes as long as it takes
func _unhurried(s: String, n: Dictionary) -> void:
	if not n.has("rec") or float(n["takes"]) < 0.25:
		return
	var was := Vector3.ZERO
	var most := 0.0
	var dt := float(n["takes"]) / 24.0
	for i in 25:
		n["t"] = dt * i
		var p := _hand_at(n, s, i / 24.0).origin
		if i > 0:
			most = maxf(most, p.distance_to(was) / dt)
		was = p
	n["t"] = 0.0
	if most > FASTEST:
		n["takes"] = float(n["takes"]) * most / FASTEST
		n["plays"]["rate"] = float(n["plays"]["rate"]) * FASTEST / most


func _nat(s: String, frame: Array) -> Array:
	var r: Array = body.call("natural", frame, s)
	var t := _to_node()
	var h := t * (r[0] as Transform3D)
	return [Transform3D(h.basis.orthonormalized(), h.origin), (t.basis.orthonormalized() * (r[1] as Vector3)), (t.basis.orthonormalized() * (r[2] as Vector3))]


## how far along its way the recorded hand was, at every thirtieth of a second
func _way_of(s: String, a: Array, flip: bool) -> PackedFloat32Array:
	var key := "%s %s %s %s %s" % [a[0], a[1], a[2], flip, s]
	if _ways.has(key):
		return _ways[key]
	var n := maxi(int((float(a[2]) - float(a[1])) * 30.0), 4)
	var out := PackedFloat32Array([0.0])
	var was := Vector3.ZERO
	for i in n + 1:
		var p: Vector3 = (body.call("natural", body.call("moment", a[0], lerpf(a[1], a[2], float(i) / n), flip), s)[0] as Transform3D).origin
		if i > 0:                              # slower than a hand's width a second it is only swaying there
			out.append(out[i - 1] + maxf(p.distance_to(was) * 30.0 - 0.07, 0.006))
		was = p
	var most := out[n]
	for i in n + 1:
		out[i] /= most
	for k in 2:                                # no corners in it
		var soft_ := out.duplicate()
		for i in range(1, n):
			soft_[i] = (out[i - 1] + 2.0 * out[i] + out[i + 1]) * 0.25
		out = soft_
	_ways[key] = out
	return out


## a recording that is played in less time than it took starts and stops harder than an arm does: its corners are rounded off by so much of the whole
static func _rounded(way: PackedFloat32Array, by: float) -> PackedFloat32Array:
	var n := way.size()
	if n < 8 or by < 0.02:
		return way
	var out := PackedFloat32Array()
	out.resize(n)
	var r := by * (n - 1)
	for i in n:
		var sum := 0.0
		var all := 0.0
		for j in range(-int(ceil(r * 2.0)), int(ceil(r * 2.0)) + 1):
			var k := exp(-0.5 * pow(j / r, 2.0))
			var at := i + j                    # before it began it was there already, and after it ended it still is
			sum += k * (way[0] if at < 0 else way[n - 1] if at >= n else way[at])
			all += k
		out[i] = sum / all
	var a := out[0]
	var b := out[n - 1]
	for i in n:
		out[i] = lerpf(way[0], way[n - 1], clampf((out[i] - a) / maxf(b - a, 0.001), -0.2, 1.2))
	return out


static func _read(way: PackedFloat32Array, u: float) -> float:
	var f := clampf(u, 0.0, 1.0) * (way.size() - 1)
	var i := mini(int(f), way.size() - 2)
	return lerpf(way[i], way[i + 1], f - i)


## the recording as good as stands where it was got to
func _goes_on(m: Dictionary) -> Variant:
	if not m.has("plays"):
		return null
	var p: Dictionary = (m["plays"] as Dictionary).duplicate()
	if not p.has("slow"):
		var t := minf(float(m["t"]), float(m["takes"])) * float(p["rate"])
		var over := maxf(0.0, float(m["t"]) - float(m["takes"])) * float(p["rate"])
		p["from"] = float(p["from"]) + t + 0.22 * (1.0 - exp(-over / 0.22))
		p["rate"] = 0.02
		p["slow"] = true
	return p


## Only the fingers, where the hand is: a shape to go to, in so many seconds
func shape(s: String, to: Variant, takes: float, apart := 0.16) -> void:
	var m: Dictionary = _s[s]
	if m.is_empty():
		return
	m["sh"] = {"from": m["shape"], "to": Fingers.shape(to), "t": 0.0, "takes": takes, "apart": apart}


## Both of his hands do what the recorded person's did, from there to there, as large as told; they set off from where they are,
## and "ends" is where they come down again, if anywhere: {"l": Transform3D, "r": Transform3D}
func along(take: String, from: float, to: float, takes: float, big := 0.7, ends := {}, poses := {"l": "loose", "r": "loose"}) -> void:
	for s: String in ["l", "r"]:
		var m: Dictionary = _s[s]
		var hand := _sets_off(s) if m.is_empty() else (m.get("bare", m["hand"]) as Transform3D)
		var n := {"from": hand, "hand": hand, "goal": ends.get(s, hand), "ends_there": ends.has(s), "shape_from": _shape_now(s), "shape": _shape_now(s), "pose": Fingers.shape(poses[s]), "t": 0.0, "takes": takes, "raw": big, "apart": 0.2, "elbow": null, "bow": Vector3.ZERO}
		n["plays"] = {"nr": _nr + 1, "take": take, "from": from, "rate": (to - from) / takes, "flip": false}
		var mean := Vector3.ZERO
		for i in 12:
			mean += (_nat(s, body.call("moment", take, lerpf(from, to, (i + 0.5) / 12.0), false))[0] as Transform3D).origin / 12.0
		n["mean"] = mean
		n["cords"] = float(m.get("cords", 0.0))
		if ends.has(s):
			n["touches"] = true
		_melt(n, m)
		n["rec"] = {"way": PackedFloat32Array([0.0, 1.0])}
		_s[s] = n


func _raw(m: Dictionary, s: String) -> Transform3D:
	var is_ := _nat(s, _moment(m))
	m["rec"]["elbow"] = is_[1]
	m["rec"]["line"] = is_[2]
	var h: Transform3D = is_[0]
	h.origin = (m["mean"] as Vector3) + (h.origin - (m["mean"] as Vector3)) * float(m["raw"]) + Vector3(0, float(m.get("up", 0.0)), 0)
	var t := float(m["t"])
	var out := (m["from"] as Transform3D).interpolate_with(h, ease_(t / 0.9))
	if bool(m["ends_there"]):
		out = out.interpolate_with(m["goal"], ease_((t - float(m["takes"]) + 1.2) / 1.2))
	return out


## a fist pulls the wrist back a little and an open hand lets it drop: the same cords run through both
static func _closed(sh: Dictionary) -> float:
	var r: Dictionary = sh.get("real", {})
	if r.is_empty():
		return 0.3
	var k := 0.0
	for f: String in ["index", "middle", "ring", "pinky"]:
		k += float(r[f][0]) + float(r[f][1])
	return clampf(k / 720.0, 0.0, 1.0)


## the recorded person, this far into the move
func _moment(m: Dictionary) -> Array:
	var p: Dictionary = m["plays"]
	var t := minf(float(m["t"]), float(m["takes"])) * float(p["rate"])
	var over := maxf(0.0, float(m["t"]) - float(m["takes"])) * float(p["rate"])
	return body.call("moment", p["take"], float(p["from"]) + t + 0.22 * (1.0 - exp(-over / 0.22)), p["flip"])      # it runs out softly, as a hand does that has arrived


## a hand that is still on its way when it is told something else doesn't stop first: the old way melts into the new one
func _melt(n: Dictionary, m: Dictionary) -> void:
	if not m.is_empty() and not m.has("slip") and float(m.get("t", 9.0)) < float(m.get("takes", 0.0)) - 0.02 and float(n["takes"]) > 0.12:      # (one that was just led to another place sets off from where it is)
		var was := m.duplicate()
		was.erase("under")
		n["under"] = was
		n["under_t"] = float(m["t"])
		n["melts"] = minf(float(n["takes"]) * 0.55, 0.45)


func _way(m: Dictionary, s: String) -> Transform3D:
	var u := clampf(float(m["t"]) / maxf(float(m["takes"]), 0.01), 0.0, 1.0)
	var hand := _hand_at(m, s, u)
	if m.has("under"):
		var w: Dictionary = m["under"]
		w["t"] = float(m["t"]) + float(m["under_t"])
		var k := ease_(float(m["t"]) / float(m["melts"]))
		if k >= 1.0:
			m.erase("under")
		else:
			hand = _hand_at(w, s, clampf(float(w["t"]) / float(w["takes"]), 0.0, 1.0)).interpolate_with(hand, k)
	elif float(m["t"]) < SOFT and float(m["takes"]) > 0.3 and not m.has("raw"):      # the recorded hand was under way already: this one starts from rest
		hand = (m["from"] as Transform3D).interpolate_with(hand, ease_(float(m["t"]) / SOFT))
	if m.has("rec") and not m.has("raw") and not m.has("carry") and m.has("key"):      # nor did it stop where this one stops
		var last := minf(0.40, float(m["takes"]) * 0.4)
		var left := (float(m["t"]) - float(m["takes"]) + last) / last
		if left > 0.0 and left < 1.0:
			hand = hand.interpolate_with(goal_of(m), ease_(left))
	return hand


static func goal_of(m: Dictionary) -> Transform3D:
	return m["goal"]

const SOFT := 0.30


func _shape_now(s: String) -> Dictionary:
	var m: Dictionary = _s[s]
	if not m.is_empty():
		return m["shape"]
	var sh: Dictionary = (body.get("_shape") as Dictionary).get(s, {})
	return sh if not sh.is_empty() else Fingers.shape("rest")


## from under a table to on top of it, or back, a hand goes round the edge
static var BACK := 0.36
static var RISE := 0.168
static var HANG := 0.80
static var OUT := Vector3(0.10, 0.62, 2.0)

func _round_the_edge(n: Dictionary) -> void:
	if not tops.is_valid() or float(n["takes"]) < 0.1:      # it lies there from the start
		return
	var a: Vector3 = (n["from"] as Transform3D).origin
	var b: Vector3 = (n["goal"] as Transform3D).origin
	var under := Vector3.ZERO
	var over := Vector3.ZERO
	for p: Vector3 in [a, b]:
		var far := p + Vector3(0, 0, 0.16)
		var top := maxf(float(tops.call(p)), float(tops.call(far)))
		if top > p.y + 0.02:
			under = p
		elif top > 0.0:
			over = p
	if under == Vector3.ZERO or over == Vector3.ZERO:
		return
	var z := over.z
	while z > -0.5 and float(tops.call(Vector3(over.x, over.y, z))) > 0.0:
		z -= 0.02
	# back first, then up past the edge, then out over it: two corners of one curve, both well back of the edge
	var board := float(tops.call(Vector3(over.x, 0, z + 0.05)))
	var side := signf(under.x) if absf(under.x) > 0.01 else 1.0      # and past his side, not through his coat
	var low := Vector3(side * maxf(absf(lerpf(under.x, over.x, 0.25)) * 1.15, 0.29), under.y + 0.02, z - BACK)
	var high := Vector3(side * maxf(absf(lerpf(under.x, over.x, 0.5)) * 1.15, 0.27), board + RISE, z - BACK)
	n["via"] = [low, high] if under == a else [high, low]
	n["tips_up"] = 0.60 if under == a else 1.25      # most of it while they pass the edge, which is early on the way up and late on the way back
	n["hang"] = HANG * clampf(1.0 - (n["goal"] as Transform3D).basis.y.y - (n["from"] as Transform3D).basis.y.y * 0.5, 0.15, 1.0)      # not for a hand that ends up held high anyway
	n["takes"] = maxf(float(n["takes"]), 1.6)


func _hand_at(m: Dictionary, s: String, u: float) -> Transform3D:
	if m.has("raw"):
		return _raw(m, s)
	var from: Transform3D = m["from"]
	var goal: Transform3D = m["goal"]
	var rec: Dictionary = m.get("rec", {})
	if m.has("carry"):
		var a: Transform3D = m["carry"][0]
		var b: Transform3D = m["carry"][1]
		var k := ease_(u) if rec.is_empty() else _read(rec["way"], u)
		var tips := b.basis.y.y - a.basis.y.y       # what is full is tipped at the lips and not on the way to them, and is level again before it goes down
		var r_ := lerpf(k, smoothstep(0.45, 1.0, k), clampf(-tips * 6.0, 0.0, 1.0)) if tips < 0.0 else lerpf(k, smoothstep(0.0, 0.45, k), clampf(tips * 6.0, 0.0, 1.0))
		var t := Transform3D(Basis(a.basis.get_rotation_quaternion().slerp(b.basis.get_rotation_quaternion(), r_)), a.origin.lerp(b.origin, k) + (m["bow"] as Vector3) * 16.0 * k * k * (1.0 - k) * (1.0 - k))
		return _as_it_was(m, s, k, wrist_for(String((m["held"] as Dictionary)["thing"]), s, t))
	var e := reach_(u) if rec.is_empty() else _read(rec["way"], u)
	if bool(m.get("opens_first", false)):
		e = ease_((u - 0.38) / 0.62)
	elif bool(m.get("backs_out", false)):
		e = smoothstep(OUT.x, OUT.y, u)
	var at := from.origin.lerp(goal.origin, e)
	if m.has("via"):                           # by way of a place it has to go round: an arc through it
		at = from.origin.bezier_interpolate(m["via"][0], m["via"][1], goal.origin, e)
		if float(m["tips_up"]) < 1.0:            # off his leg first
			at.y += 0.066 * sin(PI * pow(clampf(e / 0.40, 0.0, 1.0), 0.72))
		else:                                    # and down onto it from above
			at.y += 0.060 * sin(PI * pow(clampf((1.0 - e) / 0.40, 0.0, 1.0), 0.72))
	at += (m["bow"] as Vector3) * 16.0 * e * e * (1.0 - e) * (1.0 - e)
	if m.has("side"):                          # it comes at the thing from the side it opens to, and goes the last of the way straight on
		var side: Vector3 = (m["side"] as Vector3) * (Vector3.ONE if s == "r" else Vector3(-1, 1, 1))
		if rec.is_empty():
			at -= goal.basis * side * (sin(PI * clampf((u - 0.15) / 0.85, 0.0, 1.0)) * 0.9 if u < 1.0 else 0.0) * smoothstep(0.15, 0.55, u)
		else:                                  # first up to it along the fingers, past it, and only then the palm comes onto it
			var near_ := smoothstep(0.15, 0.50, u)
			at -= goal.basis * Vector3(side.x * (1.0 - smoothstep(0.60, 0.88, u)), side.y * (1.0 - smoothstep(0.58, 0.88, u)), side.z * (1.0 - smoothstep(0.80, 1.0, u))) * near_
	var r := ease_(clampf(u * 1.22, 0.0, 1.0)) if rec.is_empty() else clampf(e * 1.15 - 0.15 * e * e, 0.0, 1.0)      # turned the right way before it is there
	var b := Basis(from.basis.get_rotation_quaternion().slerp(goal.basis.get_rotation_quaternion(), r))
	if m.has("via"):                           # the wrist comes up over the edge first and the fingers trail after it
		b = Basis(Vector3.RIGHT, float(m["hang"]) * sin(PI * pow(e, float(m["tips_up"])))) * b
	return _as_it_was(m, s, e, Transform3D(b, at))


## and what the recorded hand did besides going from there to there: how it swung out, dipped, turned over, settled
func _as_it_was(m: Dictionary, s: String, e: float, t: Transform3D) -> Transform3D:
	var w := float(m["t"]) - float(m["takes"])
	var d := Vector3.ZERO
	var q := Quaternion.IDENTITY
	if m.has("rec") and m.has("plays"):
		var rec: Dictionary = m["rec"]
		var is_ := _nat(s, _moment(m))
		rec["elbow"] = is_[1]
		rec["line"] = is_[2]
		var a: Transform3D = rec["ends"][0][0]
		var b: Transform3D = rec["ends"][1][0]
		var h: Transform3D = is_[0]
		var by := float(rec["big"]) * (1.0 if w <= 0.0 else 0.0 if m.has("touches") else 1.0)
		d = (h.origin - a.origin.lerp(b.origin, e)) * by
		if d.length() > 0.10:
			d = d.normalized() * (0.10 + 0.05 * (1.0 - exp(-(d.length() - 0.10) / 0.05)))
		q = a.basis.get_rotation_quaternion().slerp(b.basis.get_rotation_quaternion(), e).inverse() * h.basis.get_rotation_quaternion()
		q = Quaternion.IDENTITY.slerp(q if q.w >= 0.0 else -q, float(m.get("loose", 0.55)) * (1.0 if w <= 0.0 else by))
		if q.get_angle() > 0.45:
			q = Quaternion(q.get_axis().normalized(), 0.45)
		if m.has("flat"):
			d.y = 0.0
		if m.has("carry") and tops.is_valid():      # what stands on a table goes straight up from it, and comes straight down on it
			var ca: Vector3 = (m["carry"][0] as Transform3D).origin
			var cb: Vector3 = (m["carry"][1] as Transform3D).origin
			for c: Array in [[ca, e], [cb, 1.0 - e]]:
				var high: float = (c[0] as Vector3).y - float(tops.call(c[0]))
				if float(tops.call(c[0])) > 0.0 and absf(high) < 0.03:
					d *= smoothstep(0.0, 0.40, float(c[1]))
					q = Quaternion.IDENTITY.slerp(q, smoothstep(0.0, 0.30, float(c[1])))
					d.y = lerpf(maxf(d.y, 0.0), d.y, smoothstep(0.15, 0.95, float(c[1])))
		if m.has("off_it"):                    # from a table it goes up before it does anything else, and onto one it comes straight down
			d *= smoothstep(0.0, 0.30, e)
			q = Quaternion.IDENTITY.slerp(q, smoothstep(0.0, 0.30, e))
		if m.has("via"):                       # round a table's edge there is no room for it
			d *= 0.25
			q = Quaternion.IDENTITY.slerp(q, 0.25)
		if m.has("off_it") and m.has("touches"):
			d.y = maxf(d.y, 0.0)
		if m.has("touches"):
			d *= 1.0 - smoothstep(0.72, 1.0, e)
			q = Quaternion.IDENTITY.slerp(q, 1.0 - smoothstep(0.72, 1.0, e))
	if w > 0.0 and not m.has("touches") and not m.has("plain"):        # nobody holds a hand in the air quite still
		var k := smoothstep(0.0, 1.2, w)
		var x := 1.7 if s == "l" else 0.0
		d += Vector3(sin(w * 1.1 + x) + 0.5 * sin(w * 2.3 + 1.0), 1.3 * sin(w * 0.8 + x) + 0.4 * sin(w * 3.1), sin(w * 0.9 + 2.0 * x) + 0.3 * sin(w * 2.7)) * 0.0022 * k
		q = q * Quaternion.from_euler(Vector3(sin(w * 0.9), sin(w * 1.3 + 1.0), sin(w * 0.7 + x)) * 0.013 * k)
	return Transform3D(t.basis * Basis(q), t.origin + d)


func step(delta: float) -> void:
	_dt = delta
	var pull := Vector2.ZERO
	var round_ := 0.0
	for s: String in ["l", "r"]:
		var m: Dictionary = _s[s]
		if m.is_empty():
			continue
		m["t"] = float(m["t"]) + delta
		var u := clampf(float(m["t"]) / maxf(float(m["takes"]), 0.01), 0.0, 1.0)
		if m.has("live"):
			m["carry"][1] = (m["live"] as Callable).call()
			m["goal"] = wrist_for(String((m["held"] as Dictionary)["thing"]), s, m["carry"][1])
		if m.has("live_hand"):
			m["goal"] = (m["live_hand"] as Callable).call()
		m["hand"] = _way(m, s)
		if m.has("slip"):
			var sl: Dictionary = m["slip"]
			sl["t"] = float(sl["t"]) + delta
			var k_ := ease_(float(sl["t"]) / float(sl["takes"]))
			m["hand"] = (sl["from"] as Transform3D).interpolate_with(m["hand"], k_)
			if k_ >= 1.0:
				m.erase("slip")
		if m.has("rec"):                       # by how far it has come, not by the clock: they close while the hand settles
			u = lerpf(u, _read((m["rec"] as Dictionary)["way"], u), 0.6)
		if m.has("pre") and m.has("takes_hold"):      # it is round the thing before it closes
			var v := clampf(float(m["t"]) / maxf(float(m["takes"]), 0.01), 0.0, 1.0)
			m["shape"] = Fingers.roll(m["shape_from"], m["pre"], clampf(v / 0.55, 0.0, 1.0), 0.12) if v < 0.84 else Fingers.roll(m["pre"], m["pose"], clampf((v - 0.84) / 0.24, 0.0, 1.0), m["apart"])
		elif m.has("pre"):                     # open on the way, closed on it
			m["shape"] = Fingers.roll(m["shape_from"], m["pre"], clampf(u / 0.58, 0.0, 1.0), 0.12) if u < 0.62 else Fingers.roll(m["pre"], m["pose"], clampf((u - 0.62) / 0.38, 0.0, 1.0), m["apart"])
		else:
			m["shape"] = Fingers.roll(m["shape_from"], m["pose"], clampf(u * (2.0 if bool(m.get("opens_first", false)) else OUT.z if m.has("backs_out") else 1.12), 0.0, 1.0), m["apart"])
		if m.has("sh"):
			var sh: Dictionary = m["sh"]
			sh["t"] = float(sh["t"]) + delta
			m["shape"] = Fingers.roll(sh["from"], sh["to"], clampf(float(sh["t"]) / float(sh["takes"]), 0.0, 1.0), sh["apart"])
			m["pose"] = m["shape"]
		m["bare"] = m["hand"]
		m["cords"] = lerpf(float(m.get("cords", 0.0)), 0.0 if m.has("touches") or m.has("held") or m.has("takes_hold") or m.has("home") else 1.0, 1.0 - exp(-5.0 * delta))
		if float(m["cords"]) > 0.001:
			var h_: Transform3D = m["hand"]
			m["hand"] = Transform3D(h_.basis * Basis(Vector3.RIGHT, -(_closed(m["shape"]) - 0.25) * 0.42 * float(m["cords"])), h_.origin)
		u = clampf(float(m["t"]) / maxf(float(m["takes"]), 0.01), 0.0, 1.0)
		if u >= 1.0 and m.has("home"):
			drop(s)
			continue
		if float(m["t"]) >= float(m["takes"]) * 1.08 and m.has("takes_hold"):
			m["held"] = m["takes_hold"]
			m.erase("takes_hold")
		var hand: Transform3D = m["hand"]
		if tops.is_valid():
			hand.origin.y += _over(s, m, hand, u, delta)
			m["hand"] = hand
		var order := {"sure": true, "through": true, "at": hand.origin, "fingers": hand.basis.y, "palm": hand.basis.z, "shape": m["shape"]}
		var goes: Vector3 = Vector3(0.30 * (1.0 if s == "l" else -1.0), -0.45 - maxf(0.0, hand.origin.y - 1.1) * 3.0, -0.8) if m.get("elbow") == null else m["elbow"]
		if not m.has("elbow_from"):
			m["elbow_from"] = _elbow.get(s, _to_node().basis.orthonormalized() * ((body.get("_now") as Dictionary)[s] as Dictionary).get("elbow", goes))
		if m.has("rec") and (m["rec"] as Dictionary).has("elbow") and m.get("elbow") == null:      # where the recorded elbow was, round the line this arm is on
			var line: Vector3 = hand.origin - _to_node() * (body.call("where", "arm_" + s) as Vector3)
			var was: Vector3 = m["rec"]["line"]
			if line.length() > 0.05 and line.normalized().dot(was) > -0.9:
				goes = Basis(Quaternion(was, line.normalized())) * (m["rec"]["elbow"] as Vector3)
		if m.has("touches") and not m.has("takes_hold") and not m.has("held"):      # lying somewhere, an arm is this one's own again
			goes = goes.lerp(Vector3(0.62 * (1.0 if s == "l" else -1.0), -0.45, -0.64), smoothstep(0.35, 1.0, u) if not m.has("raw") else smoothstep(float(m["takes"]) - 1.3, float(m["takes"]) - 0.1, float(m["t"])))
		if m.has("off_it") and not m.has("held") and m.get("elbow") == null:      # and it is so for a moment still when it sets off from there
			goes = goes.lerp(Vector3(0.62 * (1.0 if s == "l" else -1.0), -0.45, -0.64), 1.0 - smoothstep(0.0, 0.45, u))
		if m.has("via"):                       # past the table's edge an elbow goes straight back, beside the ribs
			goes = goes.normalized().lerp(Vector3(0.26 * (1.0 if s == "l" else -1.0), -0.30, -0.92), smoothstep(0.0, 0.2, u) * (1.0 - smoothstep(0.75, 1.0, u)))
		goes = _clear_of_it(s, hand, goes)
		var bends := _round(s, m["elbow_from"], goes, hand.origin - _to_node() * (body.call("where", "arm_" + s) as Vector3), ease_(u))
		_elbow[s] = ((_elbow.get(s, bends) as Vector3).lerp(bends, 1.0 - exp(-13.0 * delta))).normalized() if delta > 0.0 else bends      # an elbow follows
		order["elbow"] = _elbow[s]
		if m.has("steady"):
			order["steady"] = m["steady"]
		elif absf(float(_raised[s])) > 0.02:
			order["steady"] = 0.12
		body.call("hand", s, order)
		# how much of the arm it takes: past three quarters of it the shoulder and the back come along
		var x := 1.0 if s == "l" else -1.0
		var t := _to_node()
		var sh: Vector3 = t * (body.call("where", "arm_" + s) as Vector3)
		var to := hand.origin - sh
		var long := 0.56 * t.basis.get_scale().y
		var over := smoothstep(0.66, 1.15, to.length() / long)
		pull += Vector2(to.x * 0.10, maxf(0.0, to.z) * 0.30) * over
		round_ += -x * clampf(to.z, -0.2, 0.6) * 0.45 * over + clampf(to.x, -0.5, 0.5) * 0.25 * over
	_the_back(delta)
	_toward(delta)
	pull = Vector2(pull.x * (1.0 - float(_act["by"])), _far)
	round_ *= 0.35
	if (body.get("lean") as Vector2) != _leant:      # somebody else told it to lean since: that is what comes under the reaching now
		lean = body.get("lean")
	if float(body.get("turn")) != _turned:
		turn = float(body.get("turn"))
	_leant = lean + pull
	_turned = turn + round_
	body.set("lean", lean + pull)
	body.set("turn", turn + round_)


## an elbow goes from one side to another round the line from shoulder to hand, and never through the ribs
func _round(s: String, a: Vector3, b: Vector3, line: Vector3, k: float) -> Vector3:
	if line.length() < 0.03:
		return a.lerp(b, k).normalized()
	line = line.normalized()
	var pa := a - line * a.dot(line)
	var pb := b - line * b.dot(line)
	if pa.length() < 0.05 * a.length() or pb.length() < 0.05 * b.length():
		return a.normalized().lerp(b.normalized(), k).normalized()
	pa = pa.normalized()
	var far := pa.signed_angle_to(pb, line)
	if absf(far) > 1.9:
		var out_ := Vector3(1.0 if s == "l" else -1.0, -0.7, -0.5)
		if (Basis(line, far * 0.5) * pa).dot(out_) < (Basis(line, (far - signf(far) * TAU) * 0.5) * pa).dot(out_):
			far -= signf(far) * TAU
	return Basis(line, far * k) * pa


var _nr := 0                          # every move has its number
var _raised := {"l": 0.0, "r": 0.0}
var _leant := Vector2.ZERO
var _turned := 0.0

## a forearm that comes over a table's edge lies on it or stands over it: the elbow goes out and up as far as that takes
func _clear_of_it(s: String, hand: Transform3D, pole: Vector3) -> Vector3:
	if not tops.is_valid():
		return pole
	var t := _to_node()
	var sh: Vector3 = t * (body.call("where", "arm_" + s) as Vector3)
	var rest: Dictionary = body.get("_rest")
	var k := t.basis.get_scale().y
	var la := ((rest["fore_" + s] as Vector3) - (rest["arm_" + s] as Vector3)).length() * k
	var lb := ((rest["hand_" + s] as Vector3) - (rest["fore_" + s] as Vector3)).length() * k
	var to := hand.origin - sh
	var d := clampf(to.length(), absf(la - lb) + 0.02, (la + lb) * 0.997)
	to = to.normalized()
	var ca := clampf((la * la + d * d - lb * lb) / (2.0 * la * d), -1.0, 1.0)
	pole = (pole - to * pole.dot(to)).normalized()
	var out_ := -1.0 if s == "r" else 1.0       # the way round that brings it out and up
	var need := 0.0
	var least := 9.0
	for i in 43:                               # the nearest way round that clears it, or the one that comes nearest to clearing it
		var by := float((i + 1) / 2) * 0.1 * (1.0 if i % 2 == 1 else -1.0)
		var e := sh + (to * ca + Basis(to, out_ * by) * pole * sqrt(1.0 - ca * ca)) * la
		var deep := 0.0
		for j in 9:
			var u := j / 8.0 * 0.78
			var p := e.lerp(hand.origin, u)
			var top := float(tops.call(p))
			if top > 0.0 and p.y > top - 0.20:
				deep = maxf(deep, top - p.y + lerpf(0.066, 0.047, u))
		if deep < least - 0.001:
			least = deep
			need = by
		if deep <= 0.004:
			break
	_raised[s] = lerpf(_raised[s], need, 1.0 - exp(-9.0 * maxf(_dt, 0.001)))
	return Basis(to, out_ * float(_raised[s])) * pole


var _far := 0.0
var _dt := 0.016

## what lies further off than an arm is long is not for the arm alone: the back sets off toward it with the hand, and stays there as long as it has to
func _toward(delta: float) -> void:
	var t := _to_node()
	var rest: Dictionary = body.get("_rest")
	var short := -0.22
	for s: String in ["l", "r"]:
		var m: Dictionary = _s[s]
		if m.is_empty() or m.has("home"):
			continue
		var long := (((rest["fore_" + s] as Vector3) - (rest["arm_" + s] as Vector3)).length() + ((rest["hand_" + s] as Vector3) - (rest["fore_" + s] as Vector3)).length()) * t.basis.get_scale().y
		var u := clampf(float(m["t"]) / maxf(float(m["takes"]), 0.01), 0.0, 1.0)
		if m.has("rec") and not m.has("raw"):
			u = _read((m["rec"] as Dictionary)["way"], u)
		var to := (m["hand"] as Transform3D).origin.lerp((m["goal"] as Transform3D).origin, smoothstep(-0.25, 0.45, u)) - t * (body.call("where", "arm_" + s) as Vector3)
		if to.z > 0.0:
			short = maxf(short, to.length() - long * 0.94)
	_far = clampf(_far + short * (7.0 if short > 0.0 else 3.5) * delta, 0.0, 0.5)


## the back, the shoulders and the head go along with the hand that set off last
func _the_back(delta: float) -> void:
	var lead := ""
	var late := 99.0
	for s: String in ["l", "r"]:
		var m: Dictionary = _s[s]
		if m.has("plays") and not (m.has("home") and float(m["t"]) > float(m["takes"]) * 0.5) and float(m["t"]) < late:
			lead = s
			late = float(m["t"])
	_act["by_to"] = lerpf(_act["by_to"], back if lead != "" else 0.0, 1.0 - exp(-7.0 * delta))
	_act["by"] = lerpf(_act["by"], _act["by_to"], 1.0 - exp(-7.0 * delta))
	body.set("act_by", _act["by"])
	if lead == "":
		return
	var m_: Dictionary = _s[lead]
	var p: Dictionary = m_["plays"]
	var key := "%s %s %s %s" % [p.get("nr", 0), p["take"], p["flip"], p["from"]]      # the same stretch played again is another move
	var now_ := _moment(m_)
	if key != String(_act.get("key", "")):     # from one stretch of a recording to another in a third of a second
		_act["key"] = key
		_act["was"] = _act.get("is", now_)
		_act["in"] = 0.0
		_act["rest_was"] = _act.get("rest", null)
	var rest: Array = body.call("moment", p["take"], 0.2, p["flip"])
	_act["in"] = minf(float(_act["in"]) + delta / 0.5, 1.0)
	if float(_act["in"]) < 1.0:
		now_ = BodyPlay.between(_act["was"], now_, ease_(float(_act["in"])))
		if _act.get("rest_was") != null:       # and each against how that person stood
			rest = BodyPlay.between(_act["rest_was"], rest, ease_(float(_act["in"])))
	_act["is"] = now_
	_act["rest"] = rest
	var whole := now_.duplicate()
	whole.append(rest)
	body.set("act", whole)


## how much higher the hand has to go here for every finger to clear the table; where it sets off from and where it arrives is as it was told
func _over(s: String, m: Dictionary, hand: Transform3D, u: float, delta: float) -> float:
	var free := smoothstep(0.0, 0.25, u) * (1.0 - smoothstep(0.72, 0.97, u))
	var need := 0.0
	if m.has("raw"):
		free = smoothstep(0.0, 0.25, float(m["t"])) * (1.0 - smoothstep(float(m["takes"]) - 0.5, float(m["takes"]), float(m["t"])) if bool(m["ends_there"]) else 1.0)
	elif m.has("flat") or m.has("carry") or (m["from"] as Transform3D).origin.distance_to((m["goal"] as Transform3D).origin) < 0.07:
		free = 0.0
	if free > 0.001:
		var t := _to_node()
		var is_ := now(s)
		for b: String in ["fi_index4_", "fi_middle4_", "fi_ring4_", "fi_pinky4_", "fi_thumb4_", "fi_pinky2_", "fi_index2_", "fi_pinky1_"]:
			var i := sk.find_bone(b + s)
			if i < 0:
				continue
			var p := hand * (is_.affine_inverse() * ((t * sk.get_bone_global_pose(i)).origin))
			var top := float(tops.call(p))
			need = maxf(need, (top + 0.016 - p.y) * smoothstep(top - 0.13, top - 0.04, p.y))      # far down it is in his lap, under the table
		var w := hand.origin + hand.basis * Vector3(0, -0.01, 0)
		var top_ := float(tops.call(w))
		need = maxf(need, (top_ + 0.034 - w.y) * smoothstep(top_ - 0.13, top_ - 0.04, w.y))
	_clear[s] = lerpf(_clear[s], clampf(need, 0.0, 0.09), 1.0 - exp(-(16.0 if need > float(_clear[s]) else 6.0) * delta))
	return float(_clear[s]) * free


## after the body has moved: what a hand holds is where that hand really got to
func carry_on() -> void:
	for s: String in ["l", "r"]:
		var m: Dictionary = _s[s]
		if m.has("held"):
			_put_down(m["held"], s, now(s))


## how far each hand is from where it was sent: [millimetres, degrees], for a check
func off(s: String) -> Vector2:
	var m: Dictionary = _s[s]
	if not m.has("hand"):
		return Vector2.ZERO
	var w: Transform3D = m["hand"]
	var h := now(s)
	return Vector2(w.origin.distance_to(h.origin) * 1000.0, rad_to_deg(w.basis.get_rotation_quaternion().angle_to(h.basis.get_rotation_quaternion())))
