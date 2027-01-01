extends Node3D
## FaithDog — the diner's dog, in the room (draft 1, 2027-01-01). A real body with bones (tools/gauntlet/build_faith.py); this says where
## each joint is: her feet stay where she puts them, and the rest of her goes over them.
##
##   var dog := FaithDog.new(); stage.add_child(dog)
##   dog.wake()                     false when her model isn't on this machine
##   dog.put(at, yaw, "lie")        there at once: lie, sit, stand
##   dog.go([at, …], "sit", yaw)    gets up, walks there, and does that
##   dog.look = Vector3 | null      what she looks at
##   dog.wag = 0..1

const MODEL := "res://assets/3d/characters/heroes/faith_dog.glb"
const LIFT := 0.34
const LAYER := 1 << 12
const COAT := """
shader_type spatial;
render_mode depth_draw_always, diffuse_lambert_wrap, specular_schlick_ggx;
uniform float lift = 0.3;
void fragment() {
	ALBEDO = COLOR.rgb;
	ALPHA = 1.0;
	ROUGHNESS = 1.0;
	SPECULAR = 0.08;
	EMISSION = COLOR.rgb * lift * vec3(1.0, 0.80, 0.60);
}
"""
## the middle of her, for each way of being: where the hips and the chest are, how far the hips and the chest are tipped, paws, and the tail's own pitch
const WAYS := {
	"stand": {"hips": Vector3(0, 0.475, -0.235), "chest": Vector3(0, 0.470, 0.100), "tip": 0.0, "fore": Vector3(0.082, 0.026, 0.175), "hind": Vector3(0.088, 0.028, -0.255), "heel": 0.0, "tail": 0.0, "neck": 0.0, "curl": 0.0},
	"sit": {"hips": Vector3(0, 0.158, -0.170), "chest": Vector3(0, 0.425, 0.030), "tip": -0.80, "fore": Vector3(0.070, 0.026, 0.150), "hind": Vector3(0.135, 0.028, 0.035), "heel": 1.25, "tail": 0.95, "neck": 0.50, "curl": 0.5},
	"lie": {"hips": Vector3(0, 0.122, -0.215), "chest": Vector3(0, 0.168, 0.112), "tip": -0.12, "fore": Vector3(0.085, 0.022, 0.400), "hind": Vector3(0.145, 0.026, -0.030), "heel": 1.25, "tail": -0.55, "neck": 0.10, "curl": 1.0},
}
const STEP := {"hr": 0.0, "fr": 0.25, "hl": 0.5, "fl": 0.75}        # a walk: each foot by itself
const STANCE := 0.64

var look: Variant = null
var wag := 0.15
var busy := false                  ## walking, or getting there
var way := "lie"
var _sk: Skeleton3D
var _rest := {}                    # name -> where it is at rest
var _up := {}                      # name -> its parent
var _mix := {"stand": 0.0, "sit": 0.0, "lie": 1.0}
var _path: Array = []
var _then := ["sit", 0.0]
var _yaw := 0.0
var _speed := 0.0
var _gait := 0.0
var _t := 0.0
var _head := Vector2.ZERO          # yaw, pitch
var _head_v := Vector2.ZERO
var _ear := Vector2.ZERO
var _nod := 0.0
signal arrived


static func there() -> bool:
	return ResourceLoader.exists(MODEL) or FileAccess.file_exists(MODEL)


func wake() -> bool:
	if not there():
		return false
	var fig: Node3D
	if ResourceLoader.exists(MODEL):
		fig = (load(MODEL) as PackedScene).instantiate()
	else:
		var st := GLTFState.new()
		var doc := GLTFDocument.new()
		if doc.append_from_file(ProjectSettings.globalize_path(MODEL), st) != OK:
			return false
		fig = doc.generate_scene(st)
	add_child(fig)
	_sk = fig.find_children("*", "Skeleton3D", true, false)[0]
	for i in _sk.get_bone_count():
		_rest[_sk.get_bone_name(i)] = _sk.get_bone_global_rest(i).origin
		_up[_sk.get_bone_name(i)] = _sk.get_bone_name(_sk.get_bone_parent(i)) if _sk.get_bone_parent(i) >= 0 else ""
	for mi: MeshInstance3D in fig.find_children("*", "MeshInstance3D", true, false):
		var m := ShaderMaterial.new()                   # as the stage's people are drawn (SplatStage._bring), so the same pen goes over her
		m.shader = Shader.new()
		m.shader.code = COAT
		m.set_shader_parameter("lift", LIFT)
		m.render_priority = 3
		mi.material_override = m
		mi.extra_cull_margin = 0.6
	var dark := MeshInstance3D.new()                       # the dark under her: the paint takes no shadow by itself
	var q := QuadMesh.new()
	q.size = Vector2(0.62, 1.05)
	q.orientation = PlaneMesh.FACE_Y
	dark.mesh = q
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(0.5, 0.0)
	g.gradient = Gradient.new()
	g.gradient.set_color(0, Color(0, 0, 0, 0.78))
	g.gradient.set_color(1, Color(0, 0, 0, 0))
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	sm.albedo_texture = g
	sm.render_priority = 1
	dark.material_override = sm
	dark.position.y = 0.015
	add_child(dark)
	for mi: MeshInstance3D in fig.find_children("*", "MeshInstance3D", true, false):
		mi.layers = LAYER
	for side: float in [1.0, -1.0]:                        # a light that goes with her, as the people have: the paint takes none, so only she shows it
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.76, 0.50) if side > 0.0 else Color(0.62, 0.72, 1.0)
		l.light_energy = 0.55 if side > 0.0 else 0.22
		l.omni_range = 2.2
		l.position = Vector3(0.7 * side, 1.25, 0.9 * side)
		l.light_cull_mask = LAYER
		add_child(l)
	_pose(0.0)
	return true


func put(at: Vector3, yaw: float, how: String) -> void:
	position = at
	rotation.y = yaw
	_yaw = yaw
	_path.clear()
	busy = false
	_speed = 0.0
	way = how
	for k: String in _mix:
		_mix[k] = 1.0 if k == how else 0.0
	_pose(0.0)


func go(points: Array, then: String, yaw: float) -> void:
	_path = points.duplicate()
	_then = [then, yaw]
	busy = true
	way = "stand"


## how high her eyes are, for whoever looks at her
func face() -> Vector3:
	return _sk.global_transform * (_sk.get_bone_global_pose(_sk.find_bone("head")) * Vector3(0, 0.02, 0.05)) if _sk != null else global_position


func _process(delta: float) -> void:
	if _sk == null:
		return
	delta = minf(delta, 0.05)
	_t += delta
	var to := 0.0
	if busy:
		if _path.is_empty():
			_yaw = float(_then[1])
			if absf(wrapf(_yaw - rotation.y, -PI, PI)) < 0.12 and _speed < 0.06:
				busy = false
				way = String(_then[0])
				arrived.emit()
		elif float(_mix["stand"]) > 0.72:
			var d: Vector3 = (_path[0] as Vector3) - position
			d.y = 0.0
			var left := d.length()
			for i in _path.size() - 1:
				left += (_path[i] as Vector3).distance_to(_path[i + 1])
			if d.length() < (0.28 if _path.size() > 1 else 0.05):
				_path.pop_front()
			else:
				_yaw = atan2(d.x, d.z)
				to = clampf(left * 1.5, 0.14, 1.75) * clampf(cos(wrapf(_yaw - rotation.y, -PI, PI)), 0.08, 1.0)
	_speed = move_toward(_speed, to, delta * (1.9 if to > _speed else 3.0))
	var off := wrapf(_yaw - rotation.y, -PI, PI)
	rotation.y += clampf(off * 4.0, -2.6, 2.6) * delta
	position += Basis(Vector3.UP, rotation.y) * Vector3(0, 0, _speed) * delta
	if _speed > 0.02 or (busy and absf(off) > 0.12):
		_gait = fposmod(_gait + delta * (0.95 + _speed * 0.62), 1.0)
	for k: String in _mix:                       # down is slower than up
		_mix[k] = move_toward(float(_mix[k]), 1.0 if k == way else 0.0, delta * (1.35 if way == "stand" else 1.05))
	_pose(delta)


static func _ease(x: float) -> float:
	return x * x * (3.0 - 2.0 * x)


func _pose(delta: float) -> void:
	var w := {}
	var sum := 0.0
	for k: String in _mix:
		w[k] = _ease(float(_mix[k]))
		sum += float(w[k])
	var of := func(what: String) -> Variant:
		var v: Variant = null
		for k: String in WAYS:
			var x: Variant = WAYS[k][what] * (float(w[k]) / maxf(sum, 0.001))
			v = x if v == null else v + x
		return v
	var hips: Vector3 = of.call("hips")
	var chest: Vector3 = of.call("chest")
	var moves := clampf(_speed / 0.5, 0.0, 1.0)
	var st := float(w["stand"]) / maxf(sum, 0.001)
	hips += Vector3(sin(TAU * _gait) * 0.008, cos(TAU * 2.0 * _gait) * 0.007, 0) * moves
	chest += Vector3(-sin(TAU * _gait) * 0.007, -cos(TAU * 2.0 * _gait + 0.8) * 0.007, 0) * moves
	var breath := sin(_t * (1.5 + 0.9 * st))
	chest.y += breath * 0.0022
	# the trunk keeps its length
	var long := (_rest["chest"] as Vector3).distance_to(_rest["pelvis"])
	chest = hips + (chest - hips).normalized() * long
	var at := {}
	var turn := {}
	var trunk := _arc(_rest["chest"] - _rest["pelvis"], chest - hips)
	var tip: float = of.call("tip")
	at["pelvis"] = hips
	turn["pelvis"] = Basis(Vector3.RIGHT, tip * 1.15)
	turn["spine"] = trunk
	at["spine"] = hips + trunk * (_rest["spine"] - _rest["pelvis"])
	at["chest"] = chest
	turn["chest"] = Basis(Vector3.RIGHT, tip * 0.82)
	# neck and head, toward what she looks at
	var want := Vector2(sin(_t * 0.31) * 0.16 + sin(_t * 0.13 + 1.0) * 0.14, 0.06 + sin(_t * 0.23) * 0.05 + 0.25 * float(w["lie"]))
	if look != null:
		var l: Vector3 = (look as Vector3) - (global_transform * (chest + Vector3(0, 0.22, 0.24)))
		l = Basis(Vector3.UP, -global_rotation.y) * l
		want = Vector2(clampf(atan2(l.x, l.z), -1.25, 1.25), clampf(-atan2(l.y, Vector2(l.x, l.z).length()), -0.85, 0.45))
		if absf(atan2(l.x, l.z)) > 2.4:
			want *= 0.4
	var was := _head
	_head_v = _head_v.lerp((want - _head) * 3.2, 1.0 - exp(-7.0 * delta)) if delta > 0.0 else Vector2.ZERO
	_head = _head + _head_v * delta if delta > 0.0 else want
	_nod = lerpf(_nod, moves * sin(TAU * 2.0 * _gait) * 0.035, 0.3)
	var neck_tip: float = of.call("neck")
	turn["neck"] = (turn["chest"] as Basis) * Basis.from_euler(Vector3(neck_tip + _head.y * 0.45 + _nod, _head.x * 0.45, 0))
	at["neck"] = chest + (turn["chest"] as Basis) * (_rest["neck"] - _rest["chest"])
	at["head"] = at["neck"] + (turn["neck"] as Basis) * (_rest["head"] - _rest["neck"])
	turn["head"] = Basis.from_euler(Vector3(_head.y, _head.x, sin(_t * 0.19) * 0.05 + _head.x * 0.06))
	at["nose"] = at["head"] + (turn["head"] as Basis) * (_rest["nose"] - _rest["head"])
	turn["nose"] = turn["head"]
	_ear = _ear.lerp(Vector2(-_head_v.x, -_head_v.y) * 0.16 + Vector2(0, moves * sin(TAU * 2.0 * _gait + 0.6) * 0.09), 1.0 - exp(-9.0 * maxf(delta, 0.001)))
	# the tail: each piece a little behind the one before it
	var pitch: float = of.call("tail")
	var curl: float = of.call("curl")
	var b: Basis = turn["pelvis"]
	at["tail1"] = hips + b * (_rest["tail1"] - _rest["pelvis"])
	for i in 4:
		var n := "tail%d" % (i + 1)
		var swish := sin(_t * (5.0 + 3.5 * wag) - i * 0.75) * wag * (0.20 + 0.08 * i) + sin(_t * 0.7 - i * 0.6) * 0.03
		b = b * Basis.from_euler(Vector3((pitch * 0.55 if i == 0 else -pitch * 0.18) - 0.10 * wag, swish + curl * 0.30, 0))
		turn[n] = b
		if i < 3:
			at["tail%d" % (i + 2)] = at[n] + b * (_rest["tail%d" % (i + 2)] - _rest[n])
	var fore: Vector3 = of.call("fore")
	var hind: Vector3 = of.call("hind")
	var heel: float = of.call("heel")
	var stride := _speed / (0.95 + _speed * 0.62) * STANCE
	for s: String in ["l", "r"]:
		var side := 1.0 if s == "l" else -1.0
		turn["ear_" + s] = (turn["head"] as Basis) * Basis.from_euler(Vector3(_ear.y, 0, -side * 0.06 + _ear.x))
		at["ear_" + s] = at["head"] + (turn["head"] as Basis) * (_rest["ear_" + s] - _rest["head"])
		turn["eartip_" + s] = turn["ear_" + s]
		at["eartip_" + s] = at["ear_" + s] + (turn["ear_" + s] as Basis) * (_rest["eartip_" + s] - _rest["ear_" + s])
		_leg("shoulder_", "elbow_", "wrist_", "toe_", s, chest + (turn["chest"] as Basis) * (_rest["shoulder_" + s] - _rest["chest"]), _foot(Vector3(fore.x * side, fore.y, fore.z), "f" + s, stride, moves), float(w["lie"]) * 1.35, -1.0, at, turn)
		_leg("hip_", "knee_", "hock_", "heel_", s, hips + (turn["pelvis"] as Basis) * (_rest["hip_" + s] - _rest["pelvis"]), _foot(Vector3(hind.x * side, hind.y, hind.z), "h" + s, stride, moves), heel, 1.0, at, turn)
	for i in _sk.get_bone_count():
		var n := _sk.get_bone_name(i)
		if not turn.has(n):
			continue
		var g := Transform3D(turn[n], at[n])
		var p: String = _up[n]
		if p != "" and turn.has(p):
			g = Transform3D(turn[p], at[p]).affine_inverse() * g
		elif _sk.get_bone_parent(i) >= 0:
			g = _sk.get_bone_global_rest(_sk.get_bone_parent(i)).affine_inverse() * g
		_sk.set_bone_pose_position(i, g.origin)
		_sk.set_bone_pose_rotation(i, g.basis.get_rotation_quaternion())
	_sk.set_bone_pose_scale(_sk.find_bone("chest"), Vector3(1.0 + breath * 0.010, 1.0 + breath * 0.006, 1.0))
	if was == Vector2.INF:
		pass


## where a foot is: on the floor and going back with it, or in the air on its way forward. [where, how far it is tipped]
func _foot(home: Vector3, which: String, stride: float, moves: float) -> Array:
	if moves <= 0.0:
		return [home, 0.0]
	var u := fposmod(_gait + float(STEP[which]), 1.0)
	var at := home
	var tipped := 0.0
	if u < STANCE:
		at.z += lerpf(stride, -stride, u / STANCE) * 0.5
		tipped = smoothstep(0.75, 1.0, u / STANCE) * 0.35
	else:
		var k := (u - STANCE) / (1.0 - STANCE)
		at.z += lerpf(-stride, stride, _ease(k)) * 0.5
		at.y += sin(PI * k) * 0.055
		tipped = (1.0 - k) * 0.35 + sin(PI * k) * 0.55
	return [home.lerp(at, moves), tipped * moves]


## hip, knee and ankle from where the leg hangs and where its foot is; the knee goes forward (bend 1) or back (-1)
func _leg(a: String, b: String, c: String, d: String, s: String, from: Vector3, foot: Array, flat: float, bend: float, at: Dictionary, turn: Dictionary) -> void:
	var r := Basis(Vector3.RIGHT, flat * (-1.0 if bend < 0.0 else 1.0) * (1.0 if bend < 0.0 else -1.0) + float(foot[1]))
	var end: Vector3 = foot[0]
	var ankle: Vector3 = end + r * (_rest[c + s] - _rest[d + s])
	ankle.y = maxf(ankle.y, 0.030)
	var l1 := (_rest[a + s] as Vector3).distance_to(_rest[b + s])
	var l2 := (_rest[b + s] as Vector3).distance_to(_rest[c + s])
	var way_: Vector3 = ankle - from
	var far := clampf(way_.length(), absf(l1 - l2) + 0.005, l1 + l2 - 0.002)
	way_ = way_.normalized()
	ankle = from + way_ * far
	var cosine := clampf((l1 * l1 + far * far - l2 * l2) / (2.0 * l1 * far), -1.0, 1.0)
	var out := Vector3(signf((_rest[a + s] as Vector3).x) * 0.16, 0.10 if bend > 0.0 else 0.0, bend)
	out = (out - way_ * out.dot(way_)).normalized()
	var knee: Vector3 = from + way_ * l1 * cosine + out * l1 * sqrt(maxf(1.0 - cosine * cosine, 0.0))
	knee.y = maxf(knee.y, 0.045)
	at[a + s] = from
	at[b + s] = knee
	at[c + s] = ankle
	turn[a + s] = _arc(_rest[b + s] - _rest[a + s], knee - from)
	turn[b + s] = _arc(_rest[c + s] - _rest[b + s], ankle - knee)
	turn[c + s] = _arc(_rest[d + s] - _rest[c + s], end - ankle)
	at[d + s] = end
	turn[d + s] = turn[c + s]


static func _arc(from: Vector3, to: Vector3) -> Basis:
	if to.length() < 0.0001:
		return Basis.IDENTITY
	return Basis(Quaternion(from.normalized(), to.normalized()))
