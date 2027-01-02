extends Node3D
## PlaceLife — what moves in a painted place besides the camera (draft 1,
## 2026-12-25): rain landing, people behind curtains, cars, a barge, far lights,
## smoke. It hangs beside or under a PaintedSet, in the same metres.
##
##   raise("res://resources/stages/vol5_life_riverfront.json", painted, "dock") -> bool
##         the shot's name finds PLACE.SHOT.life.bin (tools/splat/place_life.py)
##   tick(clock, camera)      everything stands where this clock puts it: the same clock,
##                            the same picture, so a film can be taken in pieces
##   said                     where the opening's own clock is, set before tick: a sprinkler starts by it
##   part("rain", 0.5)        one of rain splash people far smoke spray, 0 (off) to 1
##   haze = Vector4(r, g, b, per metre)      as the set's own haze
##
## No particles, no screen reads, no light: nine draws, all from one clock.
## Draft 2 targets: the splashes follow a camera that leaves its path.

const PaintedSet := preload("res://scripts/vn/PaintedSet.gd")
const HOW := "res://assets/shaders/life_%s.gdshader"

var life := {}
var haze := Vector4.ZERO:
	set(v):
		haze = v
		for m: ShaderMaterial in _mats.values():
			m.set_shader_parameter("haze", v)
var _mats := {}                           # name -> its material
var _many := {}                           # name -> its MultiMesh
var _parts := {}                          # part -> its nodes
var _lights: Array = []                   # what shines where: {at, tint, look, plane}
var _barge: Node3D
var said := 0.0
var _heads: Array = []                    # the sprinklers: what the file says of each
var _ups: Array = []                      # the doors that go up: [material, what the file says]
var _runs := PackedVector4Array()         # its nozzle, and since when it runs


func raise(path: String, painted: Node3D, shot := "") -> bool:
	var p: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not p is Dictionary:
		return false
	life = p
	var more: Variant = JSON.parse_string(FileAccess.get_file_as_string(path.get_basename() + ".roads.json")) if FileAccess.file_exists(path.get_basename() + ".roads.json") else null
	if more is Dictionary:                                                    # the cars' own file: nothing is made again from the paintings when it changes
		life.merge(more, true)
	for what: String in ["people", "smoke", "blink", "flare", "roads", "strips", "blinds", "sprays", "birds", "doors", "winks"]:      # a part may live in some shots only: "in": ["yard"]
		if life.has(what):
			life[what] = (life[what] as Array).filter(func(e: Dictionary) -> bool: return shot == "" or not e.has("in") or shot in e["in"])
	for r: Dictionary in life.get("roads", []):
		r["shine"] = float((r.get("mirror", {}) as Dictionary).get(shot, 1.0))      # its lights in the wet: not where a shot has grass before the road
	var place := String(life.get("place", ""))
	var h := {}
	if shot != "" and FileAccess.file_exists("%s%s.%s.life.bin" % [PaintedSet.WHERE, place, shot]):
		h = PaintedSet._read("%s%s.%s.life.bin" % [PaintedSet.WHERE, place, shot])
	_rain()
	if h.has("drop"):
		_splashes((h["drop"] as PackedByteArray).to_float32_array())
	elif life.has("drops"):
		_splashes(_falls(life["drops"]))
	if h.has("panes") and painted != null and painted.get("mat") != null:
		_windows(h["panes"], painted.get("mat"))
	_smoke()
	_far()
	_sprays()
	_birds()
	_doors()
	return true


func part(what: String, much: float) -> void:
	for n: Node3D in _parts.get(what, []):
		n.visible = much > 0.001
	if what == "rain" or what == "splash":
		(_mats[what] as ShaderMaterial).set_shader_parameter("much", much)


func tick(clock: float, cam: Camera3D = null) -> void:
	var view := cam.get_viewport() if cam != null else (get_viewport() if is_inside_tree() else null)
	var tall := 720.0
	if view != null:
		tall = view.get_texture().get_height() * view.scaling_3d_scale
	for m: ShaderMaterial in _mats.values():
		m.set_shader_parameter("clock", clock)
		m.set_shader_parameter("tall", tall)      # (VIEWPORT_SIZE is not to be trusted here)
	for i in _heads.size():
		if _runs[i].w > 1.0e5 and said >= float(_heads[i].get("start", 0.0)):
			_runs[i].w = clock - (said - float(_heads[i].get("start", 0.0)))
			_mats["spray"].set_shader_parameter("at", _runs)
	for u: Array in _ups:
		var since := said - float(u[1].get("start", 0.0))
		var up := clampf(since / float(u[1].get("take", 6.0)), 0.0, 1.0)
		up = up * up * (3.0 - 2.0 * up) * 0.35 + up * 0.65            # a motor: even, but soft at both ends
		(u[0] as ShaderMaterial).set_shader_parameter("open", up * float(u[1].get("far", 0.94)))
		(u[0] as ShaderMaterial).set_shader_parameter("lit", smoothstep(-0.1, 0.35, since))
	_drive(clock, cam)


## garage doors that go up: "corners" [top left, top right, bottom right, bottom left], "door" and "inside" (pictures),
## "start" by the opening's clock, "take" seconds; "spill": the wet ground before it, [near left, near right, far right, far left] from the door
func _doors() -> void:
	for d: Dictionary in life.get("doors", []):
		for part_: String in ["door", "spill"]:
			if part_ == "spill" and not d.has("spill"):
				continue
			var q: Array = d["corners"] if part_ == "door" else d["spill"]
			var a := []
			a.resize(Mesh.ARRAY_MAX)
			a[Mesh.ARRAY_VERTEX] = PackedVector3Array([_v(q[0]), _v(q[1]), _v(q[2]), _v(q[3])])
			a[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])
			a[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
			var mesh := ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
			var m := ShaderMaterial.new()
			m.shader = load(HOW % part_)
			if part_ == "door":
				for k: String in ["door", "inside"]:
					m.set_shader_parameter(k, load(d[k]))
				m.set_shader_parameter("morning", float(d.get("morning", 0.0)))
			m.render_priority = -30
			var mi := MeshInstance3D.new()
			mi.mesh = mesh
			mi.material_override = m
			mi.extra_cull_margin = 50.0
			add_child(mi)
			_mats["%s%d" % [part_, _mats.size()]] = m
			_ups.append([m, d])


## a flock: "at" where its middle is at "first" seconds, "fly" metres a second, "many", "wide" metres, "size" half a span
func _birds() -> void:
	var all := []
	for f: Dictionary in life.get("birds", []):
		var luck := RandomNumberGenerator.new()
		luck.seed = int(f.get("seed", 3))
		var way := _v(f["fly"])
		for i in int(f.get("many", 9)):
			var o := Vector3(luck.randf_range(-1, 1), luck.randf_range(-0.25, 0.25), luck.randf_range(-1, 1)) * float(f.get("wide", 9.0))
			var near := luck.randf_range(0.94, 1.06)
			all.append([Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * float(f.get("size", 0.34)) * luck.randf_range(0.85, 1.15)), _v(f["at"]) + o), Color(way.x * near, way.y, way.z * near, float(f.get("first", 0.0)))])
	if not all.is_empty():
		_crowd("bird", "bird", _sheets([0.0]), all, "bird", 1)


## sprinklers: "at" the nozzle, "arc" [from, to] in degrees from east round by north, "start" by the opening's clock;
## "stop": when its water is shut off, by the same clock: it coughs, and what is in the air still falls;
## or "lands" [x, y, z]: a jammed one, whose thin arc comes down there. "drops": how many are in the air
func _sprays() -> void:
	_heads = life.get("sprays", [])
	if _heads.is_empty():
		return
	_heads = _heads.slice(0, 32)
	var all := []
	var arcs := PackedVector4Array()
	var lands := PackedVector4Array()
	var stops := PackedFloat32Array()
	for i in _heads.size():
		var s: Dictionary = _heads[i]
		var at := _v(s["at"])
		var up := deg_to_rad(float(s.get("rise", 24.0)))
		_runs.append(Vector4(at.x, at.y, at.z, 1.0e6))
		var drops := int(s.get("drops", 420))
		stops.append(float(s["stop"]) - float(s.get("start", 0.0)) if s.has("stop") else 1.0e6)
		if s.has("lands"):
			var to := _v(s["lands"])
			var d := Vector2(to.x - at.x, to.z - at.z).length()
			var way := atan2(-(to.z - at.z), to.x - at.x)
			arcs.append(Vector4(way, way, sqrt(9.8 * d * d / (2.0 * cos(up) * cos(up) * (at.y - to.y + d * tan(up)))), up))
			lands.append(Vector4(to.x, to.y, to.z, 1.0))
		else:
			arcs.append(Vector4(deg_to_rad(float(s["arc"][0])), deg_to_rad(float(s["arc"][1])), float(s.get("speed", 7.0)), up))
			lands.append(Vector4(0.0, float(s.get("ground", 0.02)), 0.0, 0.0))
		for k in drops:
			var u := float(k) / drops
			all.append([Transform3D.IDENTITY, Color(i, (0.0 if u < 0.62 else (1.0 if u < 0.80 else 3.0)) if s.has("lands") else (0.0 if u < 0.52 else (1.0 if u < 0.95 else 2.0)), 0, 0)])
	_crowd("spray", "spray", _sheets([0.0]), all, "spray", 25)
	for k: Array in [["at", _runs], ["arc", arcs], ["land", lands]]:
		_mat("spray").set_shader_parameter(k[0], k[1])
	_mat("spray").set_shader_parameter("stop", stops)
	if life.has("sun"):
		_mat("spray").set_shader_parameter("sun", _v(life["sun"]))


## how far the evening has gone on (PaintedSet.dusk): the road laid through goes with it
func evening(much: float) -> void:
	if _mats.has("road"):
		(_mats["road"] as ShaderMaterial).set_shader_parameter("dusk", much)


# ------------------------------------------------------------------ the parts

func _mat(what: String) -> ShaderMaterial:
	if not _mats.has(what):
		var m := ShaderMaterial.new()
		m.shader = load(HOW % what)
		m.set_shader_parameter("haze", haze)
		_mats[what] = m
	return _mats[what]


## one draw of many: at [Transform3D, custom Color, tint Color]
func _crowd(name_: String, look: String, mesh: Mesh, all: Array, of: String, first := 0, tinted := false) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.use_colors = tinted
	mm.mesh = mesh
	mm.instance_count = all.size()
	for i in all.size():
		mm.set_instance_transform(i, all[i][0])
		mm.set_instance_custom_data(i, all[i][1])
		if tinted:
			mm.set_instance_color(i, all[i][2])
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = _mat(look)
	if look == "car":
		mi.material_override.render_priority = -5
	mi.custom_aabb = AABB(Vector3(-400, -50, -400), Vector3(800, 200, 800))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.sorting_offset = float(first)
	add_child(mi)
	_many[name_] = mm
	_parts[of] = _parts.get(of, []) + [mi]
	return mi


static func _sheets(kinds: Array) -> ArrayMesh:            # one or more squares from -1 to 1, told apart by z
	var v := PackedVector3Array()
	var ix := PackedInt32Array()
	for k: float in kinds:
		var o := v.size()
		v.append_array([Vector3(-1, -1, k), Vector3(1, -1, k), Vector3(1, 1, k), Vector3(-1, 1, k)])
		ix.append_array([o, o + 1, o + 2, o, o + 2, o + 3])
	return _mesh(v, ix)


static func _mesh(v: PackedVector3Array, ix: PackedInt32Array, c := PackedColorArray()) -> ArrayMesh:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_INDEX] = ix
	if not c.is_empty():
		a[Mesh.ARRAY_COLOR] = c
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m


func _rain() -> void:
	var r: Dictionary = life.get("rain", {})
	if r.is_empty():
		return
	var all := []
	for k in 3:
		for i in int(r.get(["near", "mid", "far"][k], 0)):
			all.append([Transform3D.IDENTITY, Color(k, 0, 0, 0)])
	_crowd("rain", "rain", _sheets([0.0]), all, "rain", 40)
	var m := _mat("rain")
	var at: Array[Vector4] = []
	var glow := PackedVector3Array()
	for l: Array in life.get("lamps", []):
		if at.size() < 14:
			at.append(Vector4(l[0], l[1], l[2], l[6]))
			glow.append(Vector3(l[3], l[4], l[5]))
	var where := PackedVector4Array(at)
	m.set_shader_parameter("lamp", where)
	m.set_shader_parameter("glow", glow)
	m.set_shader_parameter("lamps", at.size())
	m.set_shader_parameter("wind", _v(life.get("wind", [0.5, 0, 0.2])))
	m.set_shader_parameter("river", float(life.get("river", -999.0)))
	m.set_shader_parameter("much", float(r.get("much", 1.0)))
	for d: Array in life.get("dry", []):
		m.set_shader_parameter("dry_lo", _v(d[0]))
		m.set_shader_parameter("dry_hi", _v(d[1]))


## where the rain comes down in a place that is built: "drops": [{"box": [x0, z0, x1, z1], "y", "many", "kind": 0 stones, 1 a rail, 2 the river, "tone": [r, g, b]}]
static func _falls(all: Array) -> PackedFloat32Array:
	var luck := RandomNumberGenerator.new()
	luck.seed = 11
	var d := PackedFloat32Array()
	for b: Dictionary in all:
		var t: Array = b.get("tone", [0.10, 0.07, 0.04])
		for i in int(b["many"]):
			d.append_array([luck.randf_range(b["box"][0], b["box"][2]), float(b["y"]), luck.randf_range(b["box"][1], b["box"][3]), float(b.get("kind", 0)), t[0], t[1], t[2]])
	return d


func _splashes(d: PackedFloat32Array) -> void:
	var all := []
	for i in range(0, d.size() - 6, 7):
		all.append([Transform3D(Basis.IDENTITY, Vector3(d[i], d[i + 1], d[i + 2])), Color(d[i + 4], d[i + 5], d[i + 6], d[i + 3])])
	if not all.is_empty():
		_crowd("splash", "splash", _sheets([0.0, 1.0]), all, "splash", 30)


func _windows(panes: Array, wears: ShaderMaterial) -> void:
	var all := []
	var w: Array = life.get("windows", [])
	for i in w.size():
		if i < panes.size() and int(panes[i]) >= 0:
			var g: Array = w[i].duplicate()        # which wall, low, high, from, to; the wall looks towards -x
			var flames := 0.10
			var own: Array = (life.get("glass_in", {}) as Dictionary).get(str(int(panes[i])), {}).get(str(i), [])
			if own.is_empty():                     # keep off the frame
				g = [g[0], float(g[1]) + 0.02, float(g[2]) - 0.03, float(g[3]) + 0.03, float(g[4]) - 0.03]
			else:                                  # where this painting has the glass
				g = [g[0]] + own.slice(0, 4)
				flames = float(own[4]) if own.size() > 4 else flames
			var b := Basis(Vector3(0, 0, (float(g[4]) - float(g[3])) * 0.5), Vector3(0, (float(g[2]) - float(g[1])) * 0.5, 0), Vector3(1, 0, 0))
			all.append([Transform3D(b, Vector3(float(g[0]) - 0.02, (float(g[1]) + float(g[2])) * 0.5, (float(g[3]) + float(g[4])) * 0.5)), Color(float(panes[i]), float(g[1]), flames, 0)])
	if all.is_empty() or (life.get("people", []) as Array).is_empty():
		return
	_crowd("people", "people", _sheets([0.0]), all, "people", 10)
	var m := _mat("people")
	for k: String in ["paints", "eye", "across", "above", "back"]:
		m.set_shader_parameter(k, wears.get_shader_parameter(k))


## the outlines of whoever is in there, and which part of the wall they cover (PlacePeople.gd)
func people(picture: Texture2D, covers: Vector4) -> void:
	if not _mats.has("people"):
		return
	_mat("people").set_shader_parameter("folk", picture)
	_mat("people").set_shader_parameter("covers", covers)
	_mat("people").set_shader_parameter("soft", float(life.get("curtain", 0.018)))
	_mat("people").set_shader_parameter("inside", float(life.get("inside", 0.7)))
	_mat("people").set_shader_parameter("dark", float(life.get("shade", 0.62)))
	var g: Array = life.get("glass", [0.20, 0.50])
	_mat("people").set_shader_parameter("glass", Vector2(g[0], g[1]))


func _smoke() -> void:
	var all := []
	for s: Dictionary in life.get("smoke", []):
		var n := int(s["puffs"])
		var c: Array = s["colour"]
		for i in n:
			var b := Basis(Vector3(float(s["wide"][0]), 0, 0), Vector3(0, float(s["wide"][1]), 0), Vector3(0, 0, 1))
			all.append([Transform3D(b, _v(s["at"])), Color(float(i) / n, float(s["life"]), float(s["rise"]), float(s["dense"])), Color(c[0], c[1], c[2])])
	if not all.is_empty():
		_crowd("smoke", "smoke", _sheets([0.0]), all, "smoke", 20, true)
		_mat("smoke").set_shader_parameter("wind", _v(life.get("wind", [0.5, 0, 0.2])))


func _far() -> void:
	for r: Dictionary in life.get("strips", []):
		_ground_of("road", _strip(r), -10)
	for b: Dictionary in life.get("blinds", []):
		var c := _v(b["corner"])
		var x := _v(b["across"])
		var y := _v(b["down"])
		_ground_of("blind", _mesh(PackedVector3Array([c, c + x, c + x + y, c + y]), PackedInt32Array([0, 1, 2, 0, 2, 3])), -20)
	var glows := []
	var streaks := []
	var pools := []
	var cars := []
	for b: Dictionary in life.get("blink", []):
		_lights.append({"kind": "blink", "of": b, "glow": glows.size()})
		glows.append(_dot(_v(b["at"]), float(b.get("size", 1.0))))
	for w: Dictionary in life.get("winks", []):             # a car that answers its key: "times" [[from, to], ...] by the opening's clock, "tint"
		_lights.append({"kind": "wink", "of": w, "glow": glows.size()})
		glows.append(_dot(_v(w["at"]), float(w.get("size", 0.5))))
	for f: Dictionary in life.get("flare", []):
		_lights.append({"kind": "flare", "of": f, "glow": glows.size()})
		glows.append(_dot(_v(f["at"]), float(f.get("size", 2.0))))
	for r: Dictionary in life.get("roads", []):
		var line: Array = r.get("way", [r["from"], r["to"]] if r.has("from") else [])
		r["points"] = line.map(func(q: Array) -> Vector3: return _v(q))
		r["whole"] = 0.0
		for i in line.size() - 1:
			r["whole"] += (r["points"][i] as Vector3).distance_to(r["points"][i + 1])
		for c: float in r["cars"]:
			var l := {"kind": "car", "of": r, "share": c, "glow": glows.size(), "streak": streaks.size()}
			for i in 2 if r.has("far") else 4:
				glows.append(_dot(Vector3.ZERO, float(r.get("glow", 0.4))))
			for i in 1 if r.has("far") else 2:
				streaks.append(_dot(Vector3.ZERO, 1.0))
			if not r.has("far"):
				l["pool"] = pools.size()
				pools.append(_dot(Vector3.ZERO, 1.0))
			l["car"] = cars.size()
			cars.append(_dot(Vector3.ZERO, 1.0) + [[Color(1.6, 1.6, 1.7), Color(2.1, 1.1, 0.95), Color(1.3, 1.5, 1.8), Color(2.1, 1.85, 1.4)][cars.size() % 4]])
			_lights.append(l)
	var g: Dictionary = life.get("barge", {})
	if not g.is_empty():
		_barge = Node3D.new()
		add_child(_barge)
		var long := float(g.get("long", 26.0))
		var hull := MeshInstance3D.new()
		hull.mesh = _tow(long)
		hull.material_override = _mat("shape")
		_barge.add_child(hull)
		_parts["far"] = _parts.get("far", []) + [_barge]
		# by the bow: +z is ahead. a white light forward, red to port and green to starboard at the push boat, and its windows
		for l: Array in [[Vector3(0, 1.5, long * 0.62), Color(0.95, 0.80, 0.55), 0.34], [Vector3(1.5, 2.6, -long * 0.41), Color(1.0, 0.10, 0.05), 0.40], [Vector3(-1.5, 2.6, -long * 0.41), Color(0.10, 0.85, 0.35), 0.40],
				[Vector3(0, 4.6, -long * 0.44), Color(1.0, 0.90, 0.70), 0.42], [Vector3(-1.2, 2.0, -long * 0.47), Color(1.0, 0.62, 0.25) * 0.8, 0.30], [Vector3(-1.2, 2.0, -long * 0.53), Color(1.0, 0.62, 0.25) * 0.7, 0.30]]:
			_lights.append({"kind": "barge", "of": g, "at": l[0], "tint": l[1], "glow": glows.size(), "streak": streaks.size()})
			glows.append(_dot(Vector3.ZERO, l[2]))
			streaks.append(_dot(Vector3.ZERO, 1.0))
	if not cars.is_empty():
		_crowd("car", "car", _car(), cars, "far", 0, true)     # (a crowd without colours of its own comes out black)
	if not pools.is_empty():
		_crowd("pool", "pool", _ground(), pools, "far", 5)
	if not streaks.is_empty():
		_crowd("streak", "streak", _sheets([0.0]), streaks, "far", 6)
	if not glows.is_empty():
		_crowd("glow", "glow", _sheets([0.0]), glows, "far", 7)


func _ground_of(what: String, mesh: Mesh, first: int) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = _mat(what)
	mi.material_override.render_priority = first
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	_parts["far"] = _parts.get("far", []) + [mi]


## a road over the land: "way" is [how far east, how high] along "middle" (north to south), "half" its tarmac to one side; it comes and goes over "ends" metres
static func _strip(r: Dictionary) -> ArrayMesh:
	var way: Array = r["way"]
	var half := float(r["half"])
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var ix := PackedInt32Array()
	for i in way.size():
		for a: Array in [[-half - 1.3, -0.35], [-half, 0.0], [half, 0.0], [half + 1.3, -0.35]]:
			v.append(Vector3(way[i][0], float(way[i][1]) + float(a[1]), float(r["middle"]) + float(a[0])))
			uv.append(Vector2(way[i][0], a[0]))
			uv2.append(Vector2(half, minf(absf(way[i][0] - way[0][0]), absf(way[i][0] - way[-1][0])) / float(r.get("ends", 1.0))))
		if i > 0:
			for k in 3:
				var o := (i - 1) * 4 + k
				ix.append_array([o, o + 1, o + 5, o, o + 5, o + 4])
	var all := []
	all.resize(Mesh.ARRAY_MAX)
	all[Mesh.ARRAY_VERTEX] = v
	all[Mesh.ARRAY_TEX_UV] = uv
	all[Mesh.ARRAY_TEX_UV2] = uv2
	all[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, all)
	return m


static func _dot(at: Vector3, size: float) -> Array:
	return [Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * size), at), Color(0, 0, 0, 0)]


func _put(what: String, i: int, at: Vector3, tint: Color, size := 0.0) -> void:
	var mm: MultiMesh = _many[what]
	var b := mm.get_instance_transform(i).basis if size == 0.0 else Basis.IDENTITY.scaled(Vector3.ONE * size)
	mm.set_instance_transform(i, Transform3D(b, at))
	mm.set_instance_custom_data(i, tint)


func _drive(clock: float, cam: Camera3D) -> void:
	var eye := cam.global_position if cam != null else Vector3.ZERO
	var river := float(life.get("river", -2.5))
	var b: Dictionary = life.get("barge", {})
	if _barge != null:
		var from := _v(b["from"])
		var to := _v(b["to"])
		var way := (to - from).normalized()
		var gone := fposmod((clock - float(b.get("first", 0.0))) * float(b["speed"]), from.distance_to(to))
		_barge.transform = Transform3D(Basis(Vector3.UP.cross(way), Vector3.UP, way), from + way * gone + Vector3(0, 0.02 * sin(clock * 0.5), 0))
	for l: Dictionary in _lights:
		var of: Dictionary = l["of"]
		match l["kind"]:
			"blink":
				var u := fposmod(clock - float(of.get("first", 0.0)), float(of["every"])) / float(of["every"])
				var on := smoothstep(0.0, 0.12, u) * (1.0 - smoothstep(0.34, 0.62, u))
				_put("glow", l["glow"], _v(of["at"]), Color(1.0, 0.10, 0.05) * (0.12 + 0.95 * on))
			"wink":
				var lit := 0.0
				for w: Array in of["times"]:
					lit = maxf(lit, smoothstep(float(w[0]) - 0.03, float(w[0]) + 0.05, said) * (1.0 - smoothstep(float(w[1]), float(w[1]) + 0.12, said)))
				var tint := _v(of.get("tint", [1.0, 0.42, 0.08])) * lit
				_put("glow", l["glow"], _v(of["at"]), Color(tint.x, tint.y, tint.z))
			"flare":
				var f := 0.72 + 0.16 * sin(clock * 5.3) + 0.12 * sin(clock * 8.9 + 1.0) + 0.10 * sin(clock * 2.1 + 2.0) + 0.08 * sin(clock * 14.7)
				_put("glow", l["glow"], _v(of["at"]) + Vector3(0, 0.25 * f, 0.10 * sin(clock * 3.1)), Color(1.0, 0.50, 0.16) * f * 0.9, float(of.get("size", 2.0)) * (0.8 + 0.35 * f))
			"barge":                       # the push boat's windows are steady; the rest too
				var at: Vector3 = _barge.transform * (l["at"] as Vector3)
				var t: Color = l["tint"]
				_put("glow", l["glow"], at, t)
				_put("streak", l["streak"], at, Color(t.r * 0.8, t.g * 0.8, t.b * 0.8, river))
			"car":
				_one_car(l, of, clock, eye, river)


func _one_car(l: Dictionary, r: Dictionary, clock: float, eye: Vector3, river: float) -> void:
	var points: Array = r["points"]              # the road as it lies: up a ramp, over the bridge, down again
	var whole: float = r["whole"]
	var share := fposmod(float(l["share"]) + clock * float(r["speed"]) / whole, 1.0)
	# (one road, one speed: with a speed of its own a car ran into the one ahead)
	var axle := func(s: float) -> Vector3:
		s = clampf(s, 0.0, whole)
		for i in points.size() - 1:
			var part: float = (points[i] as Vector3).distance_to(points[i + 1])
			if s <= part or i == points.size() - 2:
				return (points[i] as Vector3).lerp(points[i + 1], s / part)
			s -= part
		return points[-1]
	var front_: Vector3 = axle.call(share * whole + 1.42)      # both axles on the road
	var back_: Vector3 = axle.call(share * whole - 1.42)
	var way: Vector3 = (front_ - back_).normalized()
	var side := way.cross(Vector3.UP).normalized()
	var at := (front_ + back_) * 0.5 + side * float(r.get("lane", 0.0))
	var there := smoothstep(0.0, 0.04, share) * (1.0 - smoothstep(0.96, 1.0, share))
	var look := (eye - at).normalized()
	var front := there * (0.50 + 1.05 * pow(maxf(0.0, look.dot(way)), 1.6))        # headlights blind whoever they come at
	var rear := there * (0.42 + 0.45 * maxf(0.0, -look.dot(way)))
	var white := Color(1.0, 0.86, 0.62)
	var red := Color(1.0, 0.09, 0.04)
	var up := side.cross(way)
	(_many["car"] as MultiMesh).set_instance_transform(l["car"], Transform3D(Basis(side, up, -way), at) if there > 0.0 else Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * 0.001), at - up * 50.0))
	if r.has("far"):
		_put("glow", l["glow"], at + way * 2.2 + up * 0.62, white * front)
		_put("glow", int(l["glow"]) + 1, at - way * 2.2 + up * 0.70, red * rear)
		var c := white * front * 0.7 if front > rear else red * rear * 0.7
		_put("streak", l["streak"], at + way * (2.2 if front > rear else -2.2) + up * 0.65, Color(c.r, c.g, c.b, river))
		return
	for i in 2:
		var o := side * (0.62 if i == 0 else -0.62)
		_put("glow", int(l["glow"]) + i, at + way * 2.25 + up * 0.64 + o, white * front * 0.9)
		_put("glow", int(l["glow"]) + 2 + i, at - way * 2.25 + up * 0.72 + o, red * rear)
	var w := white * front * 0.9 * float(r.get("shine", 1.0))
	var d := red * rear * 0.8 * float(r.get("shine", 1.0))
	_put("streak", l["streak"], at + way * 2.25 + up * 0.64, Color(w.r, w.g, w.b, at.y - 0.05))
	_put("streak", int(l["streak"]) + 1, at - way * 2.25 + up * 0.72, Color(d.r, d.g, d.b, at.y - 0.05))
	var mm: MultiMesh = _many["pool"]
	mm.set_instance_transform(l["pool"], Transform3D(Basis(side * 3.6, up, way * 7.5), at + way * (2.3 + 7.5) + up * 0.06))
	mm.set_instance_custom_data(l["pool"], white * there * 0.8)


static func _ground() -> ArrayMesh:
	return _mesh(PackedVector3Array([Vector3(-1, 0, -1), Vector3(1, 0, -1), Vector3(1, 0, 1), Vector3(-1, 0, 1)]), PackedInt32Array([0, 1, 2, 0, 2, 3]))


## boxes that narrow towards the top: [middle, half size, how much of it the top keeps, colour, colour of the top]
static func _boxes(all: Array) -> ArrayMesh:
	var v := PackedVector3Array()
	var c := PackedColorArray()
	var ix := PackedInt32Array()
	for b: Array in all:
		var m: Vector3 = b[0]
		var h: Vector3 = b[1]
		var o := v.size()
		for y: float in [-1.0, 1.0]:
			var k: Vector2 = Vector2.ONE if y < 0.0 else b[2]
			for q: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
				v.append(m + Vector3(q.x * k.x * h.x, y * h.y, q.y * k.y * h.z))
				c.append(b[3] if y < 0.0 else b[4])
		for f: Array in [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]:
			ix.append_array([o + f[0], o + f[1], o + f[2], o + f[0], o + f[2], o + f[3]])
	return _mesh(v, ix, c)


static func _car() -> ArrayMesh:                            # ahead is -z here; a sedan in the rain, seen from across a lot
	var low := Color(0.030, 0.024, 0.024)
	var mid := Color(0.095, 0.068, 0.054)
	var wet := Color(0.260, 0.175, 0.105)
	var glass := Color(0.040, 0.040, 0.046)
	var all := [[Vector3(0, 0.46, 0), Vector3(0.88, 0.21, 2.32), Vector2(0.99, 0.99), low, mid],
		[Vector3(0, 0.77, 0), Vector3(0.87, 0.10, 2.28), Vector2(0.95, 0.97), mid * 0.8, wet * 0.62],
		[Vector3(0, 0.675, 0), Vector3(0.895, 0.014, 2.30), Vector2.ONE, wet * 0.9, wet * 0.9],
		[Vector3(0, 1.05, 0.30), Vector3(0.76, 0.19, 1.22), Vector2(0.84, 0.70), glass, Color(0.085, 0.066, 0.056)],
		[Vector3(0, 1.265, 0.30), Vector3(0.645, 0.028, 0.86), Vector2(0.94, 0.95), wet * 0.55, wet],
		[Vector3(0, 0.45, -2.34), Vector3(0.84, 0.055, 0.05), Vector2.ONE, wet * 0.6, wet], [Vector3(0, 0.45, 2.34), Vector3(0.84, 0.055, 0.05), Vector2.ONE, wet * 0.6, wet]]
	all.push_front([Vector3(0, 0.15, 0), Vector3(0.62, 0.135, 2.02), Vector2.ONE, Color(0.004, 0.004, 0.004), Color(0.006, 0.005, 0.005)])      # the dark under it: from the side no light comes through
	all.push_front([Vector3(0, 0.007, 0), Vector3(0.97, 0.005, 2.40), Vector2.ONE, Color(0.005, 0.005, 0.006), Color(0.005, 0.005, 0.006)])      # and its shadow on the road, which the wheels stand in
	for z: float in [-0.12, 0.62]:                          # the posts between the windows
		all.append([Vector3(0, 1.05, z), Vector3(0.755, 0.19, 0.035), Vector2(0.86, 1.0), mid * 0.7, mid * 1.2])
	var body := _boxes(all).surface_get_arrays(0)
	var v: PackedVector3Array = body[Mesh.ARRAY_VERTEX]
	var c: PackedColorArray = body[Mesh.ARRAY_COLOR]
	var ix: PackedInt32Array = body[Mesh.ARRAY_INDEX]
	for z: float in [-1.42, 1.42]:                          # four wheels, round, standing on the road
		for x: float in [-1.0, 1.0]:
			for ring: Array in [[0.33, 0.905, Color(0.013, 0.012, 0.013)], [0.195, 0.912, wet * 0.75], [0.07, 0.918, low]]:
				var o := v.size()
				v.append(Vector3(x * float(ring[1]), 0.33, z))
				c.append(ring[2])
				for k in 18:
					var a := TAU * k / 18.0
					v.append(Vector3(x * float(ring[1]), 0.33 + sin(a) * float(ring[0]), z + cos(a) * float(ring[0])))
					c.append(ring[2])
					ix.append_array([o, o + 1 + k, o + 1 + (k + 1) % 18])
			var t := v.size()                                  # the tread
			for k in 18:
				var a := TAU * k / 18.0
				for w: float in [0.70, 0.905]:
					v.append(Vector3(x * w, 0.33 + sin(a) * 0.33, z + cos(a) * 0.33))
					c.append(Color(0.010, 0.009, 0.010))
				var n := (k + 1) % 18
				ix.append_array([t + k * 2, t + k * 2 + 1, t + n * 2 + 1, t + k * 2, t + n * 2 + 1, t + n * 2])
	return _mesh(v, ix, c)


static func _tow(long: float) -> ArrayMesh:                 # barges and the boat that pushes them; ahead is +z
	var low := Color(0.036, 0.031, 0.034)
	var top := Color(0.105, 0.082, 0.074)
	var all := [[Vector3(0, 0.45, long * 0.15), Vector3(2.7, 0.60, long * 0.48), Vector2(1.0, 0.985), low, top]]
	for i in 5:                                             # its heaps of coal
		all.append([Vector3(0, 1.35, long * (-0.24 + 0.19 * i)), Vector3(2.0, 0.45, long * 0.085), Vector2(0.45, 0.5), Color(0.046, 0.039, 0.040), Color(0.074, 0.060, 0.058)])
	all.append([Vector3(0, 0.40, -long * 0.47), Vector3(1.7, 0.75, long * 0.13), Vector2(0.95, 0.95), low, top])
	all.append([Vector3(0, 1.90, -long * 0.48), Vector3(1.25, 0.80, long * 0.085), Vector2(0.96, 0.96), Color(0.105, 0.085, 0.070), Color(0.150, 0.118, 0.094)])
	all.append([Vector3(0, 3.25, -long * 0.45), Vector3(0.95, 0.60, long * 0.045), Vector2(0.92, 0.92), Color(0.120, 0.096, 0.080), Color(0.165, 0.130, 0.104)])
	all.append([Vector3(0, 4.2, -long * 0.45), Vector3(0.05, 0.45, 0.05), Vector2.ONE, low, low])
	return _boxes(all)


static func _v(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])
