extends Node
## PlacePeople: who is behind the lit windows of a painted place (draft 1, 2026-12-25).
##
## Andy on the flat shapes that stood here first: "The figures moving in the
## windows look like they are hovering and then turn looked unnatural." So these
## are the game's own 3D people. They stand on the real floor and move on
## recordings of people (BodyPlay), one small picture of their outlines is taken
## from outside, and PlaceLife lays it over the lit glass. Whoever turns round
## does it behind a wall. Nobody fades in or out.
##
## The place's life file: "floors": [0.13, 3.62], "windows": […], "people": [
##   {"who": "john_frank_live", "tall": 1.78, "broad": 1.0, "deck": 0, "ways": [[44.4, -5.1, 11.0, 1.1]]},     from 44.4 s on, from z to z, metres a second
##   {"who": "…", "deck": 1, "stands": 0.6, "looks": -90}]                                        in one spot; looks: degrees from facing right
##   "holds": ["r", 0.05]                                                                         a small gear of that radius, between the fingers
## "every": seconds after which their ways begin again.

## In a place that is built (RealPlace) they stand in its rooms themselves, no picture of them: "folk": [
##   {"who": "…", "tall": 1.78, "at": [x, floor, z], "looks": degrees as a yaw, "stand": […]},            in one spot
##   {"who": "…", "ways": [[44.4, [x, floor, z], [x, floor, z], 1.1]]}]                                    from 44.4 s on, from there to there, metres a second
## stand_in(life, world) puts them there; tick() moves them like the others.

const BodyPlay := preload("res://scripts/vn/BodyPlay.gd")
const WHO := "res://assets/3d/characters/heroes/%s.glb"
const FINE := 84.0                       # points a metre in their picture

var covers := Vector4.ZERO               # which part of the wall the picture shows: from z, from y, how wide, how high
var exact := false                       # for a film taken in pieces: everybody walks from the very beginning, step by step
var _view: SubViewport
var _root: Node3D                       # a built place, whose rooms they stand in
var _all: Array = []
var _every := 1.0e9
var _at := -1.0


func raise(life: Dictionary) -> bool:
	var panes: Array = life.get("windows", [])
	var people: Array = life.get("people", [])
	if panes.is_empty() or people.is_empty():
		return false
	for p: Dictionary in people:
		if not ResourceLoader.exists(WHO % p["who"]) and not FileAccess.file_exists(WHO % p["who"]):
			return false
	var a := Vector2(INF, INF)
	var b := -a
	for w: Array in panes:
		a = Vector2(minf(a.x, w[3]), minf(a.y, w[1]))
		b = Vector2(maxf(b.x, w[4]), maxf(b.y, w[2]))
	a -= Vector2(1.2, 0.3)
	b += Vector2(1.2, 0.3)
	covers = Vector4(a.x, a.y, b.x - a.x, b.y - a.y)
	var fine := minf(FINE, 2048.0 / covers.z)
	_view = SubViewport.new()
	_view.size = Vector2i(int(covers.z * fine), int(covers.w * fine))
	_view.own_world_3d = true
	_view.transparent_bg = true
	_view.msaa_3d = Viewport.MSAA_4X
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_view)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = covers.w
	cam.position = Vector3(-30.0, a.y + covers.w * 0.5, a.x + covers.z * 0.5)
	cam.rotation.y = -PI * 0.5
	cam.far = 80.0
	_view.add_child(cam)
	_every = float(life.get("every", 1.0e9))
	var black := StandardMaterial3D.new()
	black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	black.albedo_color = Color.BLACK
	black.cull_mode = BaseMaterial3D.CULL_DISABLED
	for i in people.size():
		_come(people[i], float((life.get("floors", [0.0]) as Array)[int(people[i].get("deck", 0))]), black, i)
	return not _all.is_empty()


## the same people in the rooms of a built place
func stand_in(life: Dictionary, world: Node3D) -> bool:
	_every = float(life.get("every", 1.0e9))
	var m := ShaderMaterial.new()
	m.shader = load("res://assets/shaders/life_folk.gdshader")
	for k: String in ["dark", "lamp"]:
		if (life.get("folk_look", {}) as Dictionary).has(k):
			var c: Array = life["folk_look"][k]
			m.set_shader_parameter(k, Color(c[0], c[1], c[2]))
	_root = world
	var folk: Array = life.get("folk", [])
	for i in folk.size():
		_come(folk[i], 0.0, m, i)
	return not _all.is_empty()


func picture() -> Texture2D:
	return _view.get_texture()


func _come(p: Dictionary, ground: float, black: Material, i: int) -> void:
	var fig: Node3D
	var path: String = WHO % ("hands/" + String(p["who"]))      # the newest body from the Drive, where there is one (SplatStage.figure)
	if _root == null or not (ResourceLoader.exists(path) or FileAccess.file_exists(path)):
		path = WHO % ("solid/" + String(p["who"]))
	if not ResourceLoader.exists(path):
		path = WHO % p["who"]
	if _root != null and not (ResourceLoader.exists(path) or FileAccess.file_exists(path)):
		return                                   # not on this machine yet: the room has one person less
	if ResourceLoader.exists(path):
		fig = (load(path) as PackedScene).instantiate()
	else:
		var st := GLTFState.new()
		var doc := GLTFDocument.new()
		doc.append_from_file(ProjectSettings.globalize_path(path), st)
		fig = doc.generate_scene(st)
	var holder := Node3D.new()
	(_root if _root != null else _view).add_child(holder)
	holder.add_child(fig)
	var high := 0.0
	for m: MeshInstance3D in fig.find_children("*", "MeshInstance3D", true, false):
		high = maxf(high, m.get_aabb().end.y)
		for s in m.mesh.get_surface_count():
			m.set_surface_override_material(s, black)
	var bones := fig.find_children("*", "Skeleton3D", true, false)
	if bones.is_empty() or high <= 0.1:
		holder.queue_free()
		return
	fig.scale = Vector3.ONE * float(p.get("tall", 1.75)) / high
	holder.scale = Vector3(float(p.get("broad", 1.0)), 1.0, float(p.get("broad", 1.0)))
	var body := BodyPlay.new()
	if not body.wear(bones[0], 3.0 + 17.0 * i, String(p.get("as", String(p["who"]).trim_suffix("_live")))):
		holder.queue_free()
		return
	for k: String in ["stand", "walk"]:      # so that no two of them move alike
		if p.has(k):
			body.ways[k] = p[k]
	holder.position = Vector3(0, ground, 0)
	var w := {"of": p, "node": holder, "body": body, "bones": bones[0], "way": -2}
	var hand: int = (bones[0] as Skeleton3D).find_bone("hand_" + String(p["holds"][0])) if p.has("holds") else -1
	if hand >= 0:
		w["gear"] = _gear(float(p["holds"][1]) * fig.scale.x, black)
		w["hand"] = hand
		w["tips"] = (bones[0] as Skeleton3D).find_bone("fing2_" + String(p["holds"][0]))
		(_root if _root != null else _view).add_child(w["gear"])
	_all.append(w)


## a cogwheel, seen from outside against the lamp
static func _gear(r: float, black: Material) -> Node3D:
	var it := Node3D.new()
	var ring := TorusMesh.new()
	ring.inner_radius = r * 0.36
	ring.outer_radius = r * 0.86
	ring.rings = 20
	ring.ring_segments = 6
	ring.material = black
	var wheel := MeshInstance3D.new()
	wheel.mesh = ring
	wheel.rotation.z = PI * 0.5
	it.add_child(wheel)
	var tooth := BoxMesh.new()
	tooth.size = Vector3(r * 0.4, r * 0.40, r * 0.26)
	tooth.material = black
	for i in 10:
		var a := TAU * i / 10.0
		var m := MeshInstance3D.new()
		m.mesh = tooth
		m.transform = Transform3D(Basis(Vector3.RIGHT, a), Vector3(0, cos(a), sin(a)) * r * 0.88)
		it.add_child(m)
	return it


## where everybody is at a moment. Drawn 24 times a second: behind a curtain nobody sees more
func tick(clock: float) -> void:
	if _all.is_empty():
		return
	if _at < 0.0 or clock < _at - 0.001 or clock - _at > 3.0:      # the first time, or the reader jumped ahead
		_at = clock
		for w: Dictionary in _all:
			_catch_up(w, clock)
		return
	if not exact and clock - _at < 1.0 / 24.0:
		return
	while _at < clock - 0.0005:
		var d := minf(clock - _at, 1.0 / 24.0)
		_at += d
		for w: Dictionary in _all:
			_step(w, _at, d)


## somebody on the way has come all of it, step by step; whoever stands has stood there for a while
func _catch_up(w: Dictionary, clock: float) -> void:
	w["way"] = -2
	var t := fposmod(clock, _every)
	var since := clock - t
	var fine_from := maxf(since, clock - 2.0)
	for g: Array in (w["of"] as Dictionary).get("ways", []):
		if t >= float(g[0]):
			fine_from = since + float(g[0])
	if exact:
		fine_from = floorf(fine_from * 24.0) / 24.0
	else:
		fine_from = maxf(fine_from, clock - 2.0)
	var at := since if exact and not (w["of"] as Dictionary).has("ways") else fine_from
	while at < clock - 0.0005:
		var d := minf(clock - at, 1.0 / 24.0 if at >= fine_from - 0.0005 else minf(0.125, fine_from - at))
		at += d
		_step(w, at, d)


func _step(w: Dictionary, at: float, d: float) -> void:
	var p: Dictionary = w["of"]
	var node: Node3D = w["node"]
	var body: RefCounted = w["body"]
	var t := fposmod(at, _every)
	var yaw := deg_to_rad(float(p.get("looks", -90.0)))
	var z := float(p.get("stands", 0.0))
	var at3 := _v3(p["at"]) if p.has("at") else Vector3.ZERO
	var pace := 0.0
	if p.has("ways"):
		var ways: Array = p["ways"]
		var k := 0
		while k < ways.size() - 1 and t >= float(ways[k + 1][0]):
			k += 1
		var g: Array = ways[k]
		var real := g[1] is Array
		var from := _v3(g[1]) if real else Vector3(0, 0, float(g[1]))
		var to := _v3(g[2]) if real else Vector3(0, 0, float(g[2]))
		var long := from.distance_to(to)
		var gone := clampf((t - float(g[0])) * float(g[3]), 0.0, long)
		at3 = from.move_toward(to, gone)
		z = at3.z
		yaw = atan2(to.x - from.x, to.z - from.z)
		pace = float(g[3]) if gone > 0.0 and gone < long else 0.0
		if k != int(w["way"]):               # a new way starts behind a wall, on the first step of the walk
			w["way"] = k
			body.land()
			(body._play as Dictionary).clear()
		node.visible = pace > 0.0            # behind the wall between two ways: nobody to draw, nothing to work out
		if pace <= 0.0:
			return
	if _root != null:
		node.position = at3
	else:
		node.position.z = z
	node.rotation.y = yaw
	var sk: Skeleton3D = w["bones"]
	var by := node.global_transform.affine_inverse() * sk.global_transform
	body.place = sk.global_transform
	body.size = by.basis.get_scale().y
	body.off = Vector3(by.origin.x, 0.0, by.origin.z)
	body.pace = pace
	body.step(d)
	if w.has("gear"):                        # looked at from both sides, slowly
		var palm := sk.global_transform * sk.get_bone_global_pose(w["hand"]).origin
		var tips := sk.global_transform * sk.get_bone_global_pose(w["tips"]).origin
		(w["gear"] as Node3D).transform = Transform3D(Basis.from_euler(Vector3(at * 0.35, 0.9 * sin(at * 0.8), 0)), tips + (tips - palm).normalized() * float(p["holds"][1]) * node.get_child(0).scale.x * 1.1)


static func _v3(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])
