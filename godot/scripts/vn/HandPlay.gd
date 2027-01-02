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

var body: RefCounted
var sk: Skeleton3D
var node: Node3D
var _s := {"l": {}, "r": {}}
var lean := Vector2.ZERO              ## what the figure does with its back anyway; reaching comes on top
var turn := 0.0
var tops := Callable()                ## how high a table is under a place (-9 where there is none): no finger goes through it on the way
var _elbow := {}                      # which way each elbow points just now
var _clear := {"l": 0.0, "r": 0.0}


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
	var from := now(s) if m.is_empty() else (m["hand"] as Transform3D)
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
		if thing != null:
			n["takes_hold"] = {"thing": String(o["to"]), "node": thing, "fixed": bool(o.get("fixed", false))}
	else:
		n["goal"] = o["hand"]
		n["pose"] = Fingers.shape(o["pose"]) if o.has("pose") else was
		if o.has("pre"):
			n["pre"] = Fingers.shape(o["pre"])
	var far := (n["goal"] as Transform3D).origin.distance_to(from.origin)
	_round_the_edge(n)
	_melt(n, m)
	n["bow"] = (o.get("by", Vector3(0, 1, 0)) as Vector3) * float(o.get("arc", clampf(far * 0.13, 0.0, 0.07)))
	_s[s] = n


## what it holds goes there, level or tilted as told; the hand comes along
func carry(s: String, to: Transform3D, takes: float, arc := 0.05, elbow: Variant = null) -> void:
	var m: Dictionary = _s[s]
	if m.has("takes_hold"):                    # told to go on before it had quite arrived
		m["held"] = m["takes_hold"]
	if not m.has("held"):
		return
	var h: Dictionary = m["held"]
	var from := thing_in(String(h["thing"]), s, m["hand"])
	var n := {"from": m["hand"], "hand": m["hand"], "held": h, "carry": [from, to], "goal": wrist_for(String(h["thing"]), s, to), "shape_from": m["shape"], "shape": m["shape"], "pose": m["shape"], "t": 0.0, "takes": takes, "bow": Vector3(0, arc, 0), "elbow": elbow, "apart": 0.0}
	_melt(n, m)
	_s[s] = n


## let go of it where it is: the fingers open first, then the hand backs off the way it came
func let_go(s: String, takes := 0.5, back := Vector3(0, -0.06, -0.03)) -> void:
	var m: Dictionary = _s[s]
	if m.has("held"):
		_put_down(m["held"], s, m["hand"])
	var h: Transform3D = m["hand"]
	_s[s] = {"from": h, "hand": h, "goal": Transform3D(h.basis, h.origin + h.basis * (back if s == "r" else back * Vector3(-1, 1, 1))), "shape_from": m["shape"], "shape": m["shape"], "pose": Fingers.opened(m["shape"], 1.15), "t": 0.0, "takes": takes, "bow": Vector3.ZERO, "elbow": m.get("elbow"), "apart": 0.1, "opens_first": true}


## nothing more to do: it goes back to the side, or to the thigh, and is the body's own again
func leave(s: String, takes := 1.15) -> void:
	var m: Dictionary = _s[s]
	var free: Dictionary = body.call("free_place", s)
	if m.is_empty() or free.is_empty() or not m.has("hand"):
		drop(s)
		return
	if m.has("held"):
		_put_down(m["held"], s, now(s))
	var t := _to_node()
	var goal := Transform3D(facing(t.basis.orthonormalized() * (free["fingers"] as Vector3), t.basis.orthonormalized() * (free["palm"] as Vector3)), t * (free["at"] as Vector3))
	go(s, {"hand": goal, "pose": free.get("pose", "rest"), "takes": takes, "arc": 0.0, "lets": true})
	(_s[s] as Dictionary)["home"] = true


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


## a hand that is still on its way when it is told something else doesn't stop first: the old way melts into the new one
func _melt(n: Dictionary, m: Dictionary) -> void:
	if not m.is_empty() and float(m.get("t", 9.0)) < float(m.get("takes", 0.0)) - 0.02 and float(n["takes"]) > 0.12:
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
	return hand


func _shape_now(s: String) -> Dictionary:
	var m: Dictionary = _s[s]
	if not m.is_empty():
		return m["shape"]
	var sh: Dictionary = (body.get("_shape") as Dictionary).get(s, {})
	return sh if not sh.is_empty() else Fingers.shape("rest")


## from under a table to on top of it, or back, a hand goes round the edge
static var BACK := 0.42
static var RISE := 0.12
static var HANG := 0.85

func _round_the_edge(n: Dictionary) -> void:
	if not tops.is_valid():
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
	var low := Vector3(lerpf(under.x, over.x, 0.25) * 1.15, under.y + 0.02, z - BACK)
	var high := Vector3(lerpf(under.x, over.x, 0.5) * 1.15, board + RISE, z - BACK)
	n["via"] = [low, high] if under == a else [high, low]
	n["tips_up"] = 0.60 if under == a else 1.66      # most of it while they pass the edge, which is early on the way up and late on the way back
	n["hang"] = HANG * clampf(1.0 - (n["goal"] as Transform3D).basis.y.y - (n["from"] as Transform3D).basis.y.y * 0.5, 0.15, 1.0)      # not for a hand that ends up held high anyway
	n["takes"] = maxf(float(n["takes"]), 1.6)


func _hand_at(m: Dictionary, s: String, u: float) -> Transform3D:
	var from: Transform3D = m["from"]
	var goal: Transform3D = m["goal"]
	if m.has("carry"):
		var a: Transform3D = m["carry"][0]
		var b: Transform3D = m["carry"][1]
		var k := ease_(u)
		var t := Transform3D(Basis(a.basis.get_rotation_quaternion().slerp(b.basis.get_rotation_quaternion(), k)), a.origin.lerp(b.origin, k) + (m["bow"] as Vector3) * 16.0 * k * k * (1.0 - k) * (1.0 - k))
		return wrist_for(String((m["held"] as Dictionary)["thing"]), s, t)
	var e := reach_(u)
	if bool(m.get("opens_first", false)):
		e = ease_((u - 0.3) / 0.7)
	var at := from.origin.lerp(goal.origin, e)
	if m.has("via"):                           # by way of a place it has to go round: an arc through it
		at = from.origin.bezier_interpolate(m["via"][0], m["via"][1], goal.origin, e)
	at += (m["bow"] as Vector3) * 16.0 * e * e * (1.0 - e) * (1.0 - e)
	if m.has("side"):                          # it comes at the thing from the side it opens to, and goes the last of the way straight on
		var side: Vector3 = (m["side"] as Vector3) * (Vector3.ONE if s == "r" else Vector3(-1, 1, 1))
		at -= goal.basis * side * (sin(PI * clampf((u - 0.15) / 0.85, 0.0, 1.0)) * 0.9 if u < 1.0 else 0.0) * smoothstep(0.15, 0.55, u)
	var r := ease_(clampf(u * 1.22, 0.0, 1.0))      # turned the right way before it is there
	var b := Basis(from.basis.get_rotation_quaternion().slerp(goal.basis.get_rotation_quaternion(), r))
	if m.has("via"):                           # the fingers come up over the edge after the wrist
		b = Basis(Vector3.RIGHT, -float(m["hang"]) * sin(PI * pow(e, float(m["tips_up"])))) * b
	return Transform3D(b, at)


func step(delta: float) -> void:
	var pull := Vector2.ZERO
	var round_ := 0.0
	for s: String in ["l", "r"]:
		var m: Dictionary = _s[s]
		if m.is_empty():
			continue
		m["t"] = float(m["t"]) + delta
		var u := clampf(float(m["t"]) / maxf(float(m["takes"]), 0.01), 0.0, 1.0)
		m["hand"] = _way(m, s)
		if m.has("pre"):                       # open on the way, closed on it
			m["shape"] = Fingers.roll(m["shape_from"], m["pre"], clampf(u / 0.58, 0.0, 1.0), 0.12) if u < 0.62 else Fingers.roll(m["pre"], m["pose"], clampf((u - 0.62) / 0.38, 0.0, 1.0), m["apart"])
		else:
			m["shape"] = Fingers.roll(m["shape_from"], m["pose"], clampf(u * (1.6 if bool(m.get("opens_first", false)) else 1.12), 0.0, 1.0), m["apart"])
		if u >= 1.0 and m.has("home"):
			drop(s)
			continue
		if u >= 1.0 and m.has("takes_hold"):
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
		_elbow[s] = ((m["elbow_from"] as Vector3).normalized()).lerp(goes.normalized(), ease_(u))
		order["elbow"] = _elbow[s]
		if m.has("steady"):
			order["steady"] = m["steady"]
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
	body.set("lean", lean + pull)
	body.set("turn", turn + round_)


## how much higher the hand has to go here for every finger to clear the table; where it sets off from and where it arrives is as it was told
func _over(s: String, m: Dictionary, hand: Transform3D, u: float, delta: float) -> float:
	var free := smoothstep(0.0, 0.25, u) * (1.0 - smoothstep(0.72, 0.97, u))
	var need := 0.0
	if m.has("carry") or (m["from"] as Transform3D).origin.distance_to((m["goal"] as Transform3D).origin) < 0.07:
		free = 0.0
	if free > 0.001:
		var t := _to_node()
		var is_ := now(s)
		for b: String in ["fi_index4_", "fi_middle4_", "fi_ring4_", "fi_pinky4_", "fi_thumb4_", "fi_pinky2_", "fi_index2_", "fi_pinky1_"]:
			var i := sk.find_bone(b + s)
			if i < 0:
				continue
			var p := hand * (is_.affine_inverse() * ((t * sk.get_bone_global_pose(i)).origin))
			need = maxf(need, float(tops.call(p)) + 0.016 - p.y)
		var w := hand.origin + hand.basis * Vector3(0, -0.01, 0)
		need = maxf(need, float(tops.call(w)) + 0.034 - w.y)
	_clear[s] = lerpf(_clear[s], clampf(need, 0.0, 0.09), 1.0 - exp(-16.0 * delta))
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
