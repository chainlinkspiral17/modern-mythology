extends Node3D
## StageRosary — the part of a rosary that hangs from a hand (draft 1, 2026-12-26).
## Her model holds hers wound round the right hand; this is the loop that hangs
## free of it, with the medal, five beads and the cross, on a string that has
## weight: it swings when she stirs and comes to rest again.
##   {"prop": "rosary", "on": "graciela", "a": [x, y, z], "b": [x, y, z]}
## a, b: where the string leaves the wound part and where the fingers have it, in
## the metres of her own model at rest; c: beads the fingers keep.
## {"prop": "rosary", "slip": 1.0} lets that many beads through her fingers.

const StageProps := preload("res://scripts/vn/StageProps.gd")
const STEP := 1.0 / 120.0
const GAP := 0.0148
const WOOD := Color(0.30, 0.135, 0.055)
const BRASS := Color(0.62, 0.44, 0.20)

var sk: Skeleton3D
var _a: Array = []                         # [bone, where in it]
var _b: Array = []
var _kept: Array = []
var _p := PackedVector3Array()             # the loop, then the tail from its middle
var _q := PackedVector3Array()
var _links: Array = []                     # [i, j, length]
var _beads: Array[Node3D] = []
var _cross: Node3D
var _mid := 0
var _left := 0.0
var _big := 1.0
var _slip := 0.0
var _slip_to := 0.0
var _new := 4                             # pictures until she sits as she was told: it hangs still in them
var loop := 22
var _legs: Array[int] = []


func hang(from: Skeleton3D, c: Dictionary) -> void:
	sk = from
	for b: String in ["thigh_l", "shin_l", "foot_l", "thigh_r", "shin_r", "foot_r"]:
		_legs.append(sk.find_bone(b))
	loop = int(c.get("beads", 22))
	_a = _pin("hand_r", c["a"])
	_b = _pin("fing2_r", c["b"])
	for k: Array in c.get("c", []):
		_kept.append(_pin("fing2_r", k))
	_big = (sk.global_transform.basis.get_scale()).y
	var a := _at(_a)
	var b := _at(_b)
	_mid = loop / 2
	for i in loop:
		var t := float(i) / (loop - 1)
		_p.append(a.lerp(b, t) + Vector3.DOWN * sin(t * PI) * GAP * loop * 0.42)
		if i > 0:
			_links.append([i - 1, i, GAP * _big])
	var at := _p[_mid]
	for i in 7:                                # the medal, five beads, the cross
		_p.append(at + Vector3.DOWN * GAP * (i + 1.0))
		_links.append([_mid if i == 0 else loop + i - 1, loop + i, (GAP * (1.15 if i in [0, 1, 5] else 1.0) + (0.010 if i == 6 else 0.0)) * _big])
	_q = _p.duplicate()
	for i in loop:
		_beads.append(_bead(0.0068 if i % 11 != 0 else 0.0078))
	for i in 6:
		_beads.append(_bead([0.0, 0.0078, 0.0064, 0.0064, 0.0064, 0.0078][i]) if i > 0 else _medal())
	for k in _kept:
		_beads.append(_bead(0.0088))
	_cross = Node3D.new()
	add_child(_cross)
	StageProps._box(_cross, Vector3(0.0062, 0.044, 0.0032), Vector3(0, -0.013, 0), Color(0.16, 0.075, 0.035))
	StageProps._box(_cross, Vector3(0.026, 0.0062, 0.0032), Vector3(0, -0.004, 0), Color(0.16, 0.075, 0.035))
	StageProps._box(_cross, Vector3(0.0026, 0.024, 0.0030), Vector3(0, -0.012, 0.0024), BRASS)
	StageProps._box(_cross, Vector3(0.017, 0.0022, 0.0026), Vector3(0, -0.0035, 0.0024), BRASS)
	StageProps._ring(_cross, 0.0016, 0.0028, Vector3(0, 0.0112, 0), BRASS)
	for i in 200:                              # hanging still in its first picture
		_step(STEP, 0.94)
	_draw_it()


func slip(beads: float) -> void:
	_slip_to += beads


func _pin(bone: String, p: Array) -> Array:
	var i := sk.find_bone(bone)
	return [i, sk.get_bone_global_rest(i).affine_inverse() * Vector3(p[0], p[1], p[2])]


func _at(pin: Array) -> Vector3:
	return sk.global_transform * (sk.get_bone_global_pose(pin[0]) * (pin[1] as Vector3))


func _bead(r: float) -> Node3D:
	var n := Node3D.new()
	add_child(n)
	var s := SphereMesh.new()
	s.radius = r
	s.height = r * 1.86
	s.radial_segments = 16
	s.rings = 9
	StageProps._piece(n, s, Vector3.ZERO, WOOD, Vector3.ZERO)
	var m := (n.get_child(0) as MeshInstance3D).material_override as StandardMaterial3D
	m.roughness = 0.38
	m.metallic_specular = 0.45
	return n


func _medal() -> Node3D:
	var n := Node3D.new()
	add_child(n)
	StageProps._round(n, 0.0074, 0.0074, 0.0026, Vector3.ZERO, BRASS, Vector3(PI * 0.5, 0, 0))
	return n


func _process(delta: float) -> void:
	if sk == null:
		return
	if _new > 0:
		_new -= 1
		for i in 160:
			_step(STEP, 0.94)
		_q = _p.duplicate()
		_draw_it()
		return
	_slip = move_toward(_slip, _slip_to, delta * 1.6)
	_left += minf(delta, 0.1)
	while _left > STEP:
		_left -= STEP
		_step(STEP, 0.984)
	_draw_it()


func _step(h: float, keep: float) -> void:
	var a := _at(_a)
	var b := _at(_b)
	for i in _p.size():
		var v := (_p[i] - _q[i]) * keep
		_q[i] = _p[i]
		_p[i] += v + Vector3.DOWN * 9.8 * h * h
	for k in 7:
		_p[0] = a
		_p[loop - 1] = b
		for l: Array in _links:
			var d := _p[l[1]] - _p[l[0]]
			var far := d.length()
			var by := d * ((far - float(l[2])) / maxf(far, 1.0e-5))
			var w0 := 0.0 if l[0] == 0 or l[0] == loop - 1 else 1.0
			var w1 := 0.0 if l[1] == loop - 1 else (0.4 if l[1] == _p.size() - 1 else 1.0)
			_p[l[0]] += by * (w0 / maxf(w0 + w1, 0.001))
			_p[l[1]] -= by * (w1 / maxf(w0 + w1, 0.001))
	_off_her()


## nothing of it goes into her lap: each thigh and shin is a round thing with cloth over it, and the cloth spans the two
func _off_her() -> void:
	var fr := sk.global_transform
	var o: Array[Vector3] = []
	for b: int in _legs:
		o.append(fr * sk.get_bone_global_pose(b).origin)
	for i in range(1, _p.size()):
		if i == loop - 1:
			continue
		var low := i >= loop or mini(i, loop - 1 - i) > 2      # what hangs lowest lies outside the skirt; the rest is up by her hand
		for part in 2:
			var l0 := o[part]
			var l1 := o[part + 1]
			var r0 := o[part + 3]
			var r1 := o[part + 4]
			var wide := (r0 - l0)
			var u := clampf((_p[i] - l0).dot(wide) / wide.length_squared(), 0.0, 1.0)
			var s0 := l0.lerp(r0, u)
			var s1 := l1.lerp(r1, u)
			var way := s1 - s0
			var t := clampf((_p[i] - s0).dot(way) / way.length_squared(), 0.0, 1.0)
			var on := s0 + way * t
			var r := (lerpf(0.095, 0.205 if low else 0.092, t) if part == 0 else lerpf(0.245 if low else 0.100, 0.060, smoothstep(0.42, 0.70, t))) * _big + 0.007      # the skirt stands off her shins as far as its hem
			var d := _p[i] - on
			if d.length() < r:
				var to := on + d.normalized() * r
				_q[i] = _q[i].lerp(to, 0.35)            # cloth holds it a little
				_p[i] = to


func _draw_it() -> void:
	var inv := global_transform.affine_inverse()
	for i in loop + 6:
		var n := _beads[i]
		n.position = inv * _p[i]
		n.scale = Vector3.ONE * _big
	var way := (_p[loop + 5] - _p[loop + 6]).normalized()
	var ahead := (sk.global_transform.basis.z).normalized()
	var side := way.cross(ahead).normalized()
	_beads[loop].basis = Basis(side, way, side.cross(way)).orthonormalized().scaled(Vector3.ONE * _big)
	_cross.transform = Transform3D(inv.basis * Basis(side, way, side.cross(way)).orthonormalized().scaled(Vector3.ONE * _big), inv * _p[loop + 6])
	for k in _kept.size():
		_beads[loop + 6 + k].position = inv * _at(_kept[k])
		_beads[loop + 6 + k].scale = Vector3.ONE * _big
