extends Node3D
## CityLights — the places of the Arcana on Frasier's model city (draft 2,
## 2027-01-01; draft 1 2026-12-25). Andy: "I want the map to feel alive and always have something
## interesting to look at and discover."
## It builds them (off the main thread, one shows a frame later than the
## last), clears the painted blocks each one stands on, and now and then lets
## one of those that can be seen show what it hides: never two close together,
## the one that has waited longest first.
##
##   var lights := preload("res://scripts/vn/CityLights.gd").new()
##   add_child(lights)
##   lights.open(place.get("_set"))           the painted set they stand in
##   lights.come(true)                       a wave of green up out of the streets; false: back into them
##   lights.come(true, ["X", "V", "0"])      only these
##   lights.show_one("X")                    it shows what it hides, now
##   lights.every = 9.0                      how often one of them does so by itself; 0: never
##
## In a staged scene SplatStage.gd opens it where the set's file says "city", and tells it
##   heed(shot, late, camera at its start, at its end, what it looks at, somebody or something)
## A shot's own "city" may say: {"up": true} · {"show": "X"} · {"wake": true} all of
## them, from the river outward · {"hush": 9} every light out for so many seconds, then they come
## back in their own time · {"boat": false} the river is empty, {"boat": true} not any more ·
## {"away": ["VII"]} not in this one shot · {"level": 0.6}. What stands where the camera goes by,
## or before the face it looks at, sits a shot out. looks() are the places for the reader's look
## (J, pad Y), and whoever stays with one a moment sees what it hides. MM_NO_CITY=1: none of it.
##
## Draft 2: they stand on piles of his salvage, higher the farther back, and nothing is before any of them at any stop of the look.
## tools/CityCheck.tscn measures that in the picture: run it after every change here, in MapStack.gd, MapSpot.gd, painted_set.gdshader or the set.
## Draft 3 targets: measured on the Steam Machine (724,000 triangles in 67 draws with all of it up); a coarser one for the far shots if that is
## too much; sounds of their own; what a place hides remembered, so that a second reading finds the ones it missed.

const V := 0.0084
const HOME := "res://scripts/vn/spots/"
## They stand where Andy's locale map has them, pushed apart until none hides another from the front.
## (The casino is where chapter 1 has it, down on the Boll Parish side.)
## card: [file, x, z, turn, half its board in cells, how high its middle is]
const PLACES := {
	"0": ["SpotDAmbrosios", -0.215, -0.22, 0.0, 0, 24],
	"I": ["SpotWarehouse", 0.919, -1.80, -0.12, 17, 14],
	"II": ["SpotCurio", -1.040, -0.610, 0.06, 17, 14],
	"V": ["SpotChurch", -0.945, -1.335, 0.07, 26, 22],
	"VI": ["SpotChapel", -1.98, -0.341, 0.22, 17, 13],
	"VII": ["SpotGarage", -0.768, -0.222, 0.08, 17, 9],
	"VIII": ["SpotCarnival", -1.669, -1.82, 0.12, 17, 10],
	"IX": ["SpotLighthouse", -0.031, 0.40, 0.0, 17, 18],
	"X": ["SpotCasino", -1.254, -0.171, 0.16, 26, 22],
	"XI": ["SpotCourthouse", -0.800, -1.745, 0.06, 17, 15],
	"XII": ["SpotWalkup", -1.420, -0.930, 0.12, 17, 17],
	"XIII": ["SpotHospital", -1.990, 0.300, 0.20, 17, 12],
	"XIV": ["SpotMixing", -1.345, -1.290, 0.10, 17, 13],
	"XV": ["SpotDaigles", 0.824, 0.400, -0.10, 17, 9],
	"XVI": ["SpotMast", 1.268, -1.80, -0.12, 17, 30],
	"XVII": ["SpotIce", 0.476, 0.197, -0.05, 17, 12],
	"XVIII": ["SpotDriveIn", -1.805, -1.298, 0.18, 17, 14],
	"XIX": ["SpotGarden", -0.740, -0.940, 0.05, 17, 12],
	"XX": ["SpotCemetery", -1.640, -0.080, 0.16, 17, 7],
	"XXI": ["SpotFrog", 0.412, -1.597, -0.04, 17, 11],
}
## and street corners where nothing stands: they wake and doze as the places do, so that no end of the table is left out
const CORNERS := {"a": [1.66, -1.18], "b": [1.72, -0.42], "c": [1.52, 0.34], "d": [0.42, -0.92], "e": [1.02, -1.02], "f": [0.38, -0.34], "g": [-0.42, 0.42], "i": [1.05, -0.17], "h": [-0.30, -1.62]}
const FEWEST := 8                         # at least so many are awake, somewhere on the table
const MOST := 18
const STREET := 0.702
## how high each stands over the street, in cells, on a pile of Frasier's salvage (MapStack.gd): low in front, higher the farther back, a small
## place a little more, so that from the room every one of them shows over the roofs. (The boat has the river under her, and a brass stand.)
const LIFT: Dictionary[String, int] = {"0": 0, "IX": 5, "XV": 8, "XVII": 9, "XIII": 9, "XX": 18, "X": 12, "VII": 15, "VI": 16, "II": 17, "XII": 20, "XIX": 20, "XIV": 24, "XVIII": 26, "V": 20, "XXI": 31, "XI": 28, "VIII": 32, "I": 31, "XVI": 24}
const LOW := Vector2(-2.6, -2.2)           # the table, and a little more
const HIGH := Vector2(2.4, 0.8)
const MARKS := ["head", "vertex", "fragment", "energy", "paint"]      # the lines painted_set.gdshader keeps free for this
const TEXELS := 256.0                      # to a metre
const CLEAR := 0.17                        # so near to the lens nothing of it stands

var every := 9.0                           # seconds between two that show what they hide, more or less: it is never the same twice
var level := 1.0                           # 1: a town at night; 0.4: the same town while somebody talks in front of it
var seed_ := 0                             # 0: another night each time; a number: always the same one, for a film
var spots := {}                            # card -> place, once it stands
var _new := {}
var _wait := {}
var _only: Array = []
var _come := false
var _begun := 0.0
var _task := -1
var _order: Array = []
var _mat: ShaderMaterial
var _was: Shader
var _set: MeshInstance3D
var _im: Image
var _next := 5.0
var _last := ""
var _shown := {}
var _clock := 0.0
var _life := {}                            # card or corner -> how it is with it: [up, seconds left, how long it rests, how long it stays up, awake 0..1, seconds since it woke]
var _gap := 0.0
var _woke := ""
var _near: Image
var _blocks_are: Array = []                # the painted city's own: [where it stands, how high it is]
var given: Array = []                      # a set that was built house by house says itself where its houses stand: [[x0, z0, x1, z1, how high]…] (stage set, "city": {"blocks"})
var _moored := true                        # the riverboat is over its landing; false: the river is empty
var _face := false                         # the shot is of somebody
var _at_once := false                      # nobody was looking: whatever is wanted is already so
var _still := 0.0                          # every light is out for so long
var _due := {}                             # those that are to wake, and when
var _now := 1.0                            # level, and less of it while somebody talks; it never jumps
var talking := false                       # somebody has the word
var rng := RandomNumberGenerator.new()


func open(set_: MeshInstance3D, only: Array = [], at_once := false) -> void:
	if seed_ != 0:
		rng.seed = seed_
	else:
		rng.randomize()
	set_meta("alive", true)
	for id: String in PLACES:
		if (only.is_empty() or id in only) and ResourceLoader.exists(HOME + String(PLACES[id][0]) + ".gd"):
			var s: Node3D = load(HOME + String(PLACES[id][0]) + ".gd").new()
			s.set("lift", LIFT[id])
			s.set("from_y", STREET)
			_new[id] = s
			_order.append(id)
	for id: String in _order + CORNERS.keys():      # each its own temper: one naps, another is hardly ever still
		var rest := lerpf(5.0, 17.0, pow(rng.randf(), 1.4))
		var stay := lerpf(9.0, 21.0, rng.randf())
		_life[id] = [PLACES.has(id), rng.randf_range(2.0, 19.0), rest, stay, 0.0, 9.0]
	var arrays := [] if set_ == null or not given.is_empty() else set_.mesh.surface_get_arrays(0)
	_set = set_
	if at_once:
		if set_ != null:
			_near = _nearest()
			_clear(set_.material_override, _plan(arrays))
		for id: String in _order:
			_new[id].build()
			_stand(id)
	else:
		var all := _order.duplicate()
		_task = WorkerThreadPool.add_group_task(func(i: int) -> void:
			if i < all.size():
				_new[all[i]].build()
			elif arrays.is_empty() and given.is_empty():
				pass
			elif i == all.size():
				_im = _plan(arrays)
			else:
				_near = _nearest(), all.size() + 2, 2, false, "the places on the model city")


func _exit_tree() -> void:
	if _task >= 0:
		WorkerThreadPool.wait_for_group_task_completion(_task)
	for s: Node in _new.values():
		if not s.is_inside_tree():
			s.free()
	if _mat != null and _was != null:
		_mat.shader = _was


func _stand(id: String) -> void:
	var d: Array = PLACES[id]
	var s: Node3D = _new[id]
	s.position = Vector3(d[1], STREET + (0.014 if id == "0" else 0.0), d[2])
	s.rotation.y = d[3]
	s.set("every", 0.0)
	s.set("going", true)
	if _at_once and _wanted(id, false):
		s.set("going", false)
		s.set("here", 1.0)
	s.set("aside", _aside.has(id))
	s.set("air", 0.0 if _face else 1.0)
	if id == "0":
		s.set("gone", not _moored)
	add_child(s)
	spots[id] = s
	_new.erase(id)


## which of the painted blocks has to give way, and how far: red the place it gives way to, blue what is left
## of its height; green the boards themselves. Works on numbers alone, so it may run on another thread.
func _plan(arrays: Array) -> Image:
	var im := Image.create(int((HIGH.x - LOW.x) * TEXELS), int((HIGH.y - LOW.y) * TEXELS), false, Image.FORMAT_RGB8)
	im.fill(Color8(0, 0, 255))
	var marks: Array = []
	_blocks_are = given if not given.is_empty() else _blocks(arrays)
	for b: Array in _blocks_are:
		var r: Rect2 = b[0]
		var most := 1.0
		var who := -1
		for i in _order.size():
			var id: String = _order[i]
			var d: Array = PLACES[id]
			var mid := Vector2(d[1], d[2])
			var half := (float(d[4]) if id != "0" else 16.0) * V
			if id == "0":
				mid += Vector2(-0.17, 0.02)
			var on := Rect2(mid - Vector2(half, half), Vector2(half, half) * 2.0).grow(-0.012)
			var may := 1.0
			if on.intersects(r):
				may = 0.03
			else:                                      # does it stand between the place and whoever looks from the front of the table
				var to := Vector2(mid.x * 0.45, 1.92) - mid
				var far := to.length()
				to /= far
				var c := r.get_center() - mid
				var wide := absf(c.cross(to))
				var along := c.dot(to) - half - r.size.length() * 0.35
				if along > -half and c.dot(to) > half * 0.7 and wide < half * 1.10 + r.size.x * 0.45:
					may = clampf((maxf(0.050, LIFT[id] * V * 0.62) + maxf(along, 0.0) * minf(0.445, 0.85 / far)) / float(b[1]), 0.0, 1.0)
			if may < most:
				most = may
				who = i
		marks.append([r, Color8(who + 1, 0, int(most * 255.0)) if who >= 0 else Color8(0, 0, 255)])
	for wider in [0.007, 0.0]:                     # each block's own ground last, so that no neighbour's edge tilts it
		for one: Array in marks:
			var q: Rect2 = one[0].grow(wider)
			im.fill_rect(Rect2i(Vector2i((q.position - LOW) * TEXELS), Vector2i(q.size * TEXELS) + Vector2i.ONE), one[1])
	for i in _order.size():                        # and on its board itself nothing painted is left lying
		var d: Array = PLACES[_order[i]]
		if _order[i] == "0":
			continue
		var half := (float(d[4]) + 0.6) * V
		var mid := Vector2(d[1], d[2])
		var far := half * 1.42
		for x in range(maxi(0, int((mid.x - far - LOW.x) * TEXELS)), mini(im.get_width(), int((mid.x + far - LOW.x) * TEXELS) + 1)):
			for y in range(maxi(0, int((mid.y - far - LOW.y) * TEXELS)), mini(im.get_height(), int((mid.y + far - LOW.y) * TEXELS) + 1)):
				var p := (LOW + (Vector2(x, y) + Vector2(0.5, 0.5)) / TEXELS - mid).rotated(float(d[3]))
				if absf(p.x) < half and absf(p.y) < half:
					var c := im.get_pixel(x, y)
					im.set_pixel(x, y, Color(c.r, float(i + 1) / 255.0, c.b))
	return im


## for every spot of the table the two places or corners nearest to it (the shader works out how near)
func _nearest() -> Image:
	var all := _hot()
	var w := int((HIGH.x - LOW.x) * 40.0)
	var im := Image.create(w, int((HIGH.y - LOW.y) * 40.0), false, Image.FORMAT_RGB8)
	for y in im.get_height():
		for x in w:
			var p := LOW + (Vector2(x, y) + Vector2(0.5, 0.5)) / 40.0
			var a := 0
			var b := 0
			var da := 99.0
			var db := 99.0
			for i in all.size():
				var d := p.distance_squared_to(all[i])
				if d < da:
					b = a
					db = da
					a = i
					da = d
				elif d < db:
					b = i
					db = d
			im.set_pixel(x, y, Color8(a, b, 0))
	return im


func _hot() -> PackedVector2Array:
	var out := PackedVector2Array()
	for id: String in _order:
		out.append(Vector2(PLACES[id][1], PLACES[id][2]))
	for id: String in CORNERS:
		out.append(Vector2(CORNERS[id][0], CORNERS[id][1]))
	return out


## The painted blocks a place stands on sink into the street as it rises, whole,
## and those in front of it come down to a storey or two, so that it can be
## seen. The set's own shader is not touched: the one it wears gets a few lines
## more, for as long as this is here.
func _clear(m: ShaderMaterial, im: Image) -> void:
	var code := m.shader.code
	for needed: String in MARKS:
		if code.count("//@city " + needed + "\n") != 1:
			push_error("CityLights: painted_set.gdshader has no line //@city %s any more: the painted blocks stay where they are, in front of the places" % needed)
			return
	_mat = m
	_was = m.shader
	var sh := Shader.new()
	code = code.replace("//@city head\n", """uniform sampler2D ground_plan : filter_nearest, repeat_disable;
uniform vec4 plan_at;
uniform float risen[24];
uniform sampler2D look_plan : filter_nearest, repeat_disable;      // and what comes down for as long as the reader looks at one thing
uniform float looking = 0.0;
uniform sampler2D near_plan : filter_nearest, repeat_disable;
uniform vec2 hot_at[32];
uniform vec2 hot[32];                    // how far awake it is, and for how long
""")
	code = code.replace("//@city vertex\n", """
	vec2 on_plan = (at.xz - plan_at.xy) * plan_at.zw;
	float sits = 0.0;
	if (at.x > -0.402 && at.x < -0.318 && at.z > -0.318 && at.z < -0.282 && at.y > 0.855 && at.y < 0.865) { sits = 0.026; }      // the painted riverboat's two stacks were modelled an inch over her deck: now they stand on it
	VERTEX.y -= sits;
	if (at.y > 0.7015 && at.y < 1.40 && all(greaterThan(on_plan, vec2(0.0))) && all(lessThan(on_plan, vec2(1.0)))) {
		vec3 q = textureLod(ground_plan, on_plan, 0.0).rgb;
		int whose = int(q.r * 255.0 + 0.5);
		float stays = whose > 0 ? 1.0 - (1.0 - q.b) * risen[whose - 1] : 1.0;
		stays = min(stays, mix(1.0, textureLod(look_plan, on_plan, 0.0).r, looking));
		VERTEX.y -= (at.y - sits - 0.7005) * (1.0 - stays);
	}
""")
	# and the light and the current of the city go by the places too: where one wakes it runs to it down the streets, and round one that dozes it sinks
	code = code.replace("//@city fragment\n", """
	vec2 on_plan = (at.xz - plan_at.xy) * plan_at.zw;
	if (at.y > 0.703 && at.y < 1.40 && all(greaterThan(on_plan, vec2(0.0))) && all(lessThan(on_plan, vec2(1.0)))) {
		int whose = int(texture(ground_plan, on_plan).g * 255.0 + 0.5);
		if (whose > 0 && risen[whose - 1] > 0.92) { discard; }
	}
	float stir = 0.0;
	float rush = 0.0;
	float covered = 0.0;
	if (at.y > 0.60 && at.y < 1.60 && all(greaterThan(on_plan, vec2(0.0))) && all(lessThan(on_plan, vec2(1.0)))) {
		vec2 two = texture(near_plan, on_plan).rg * 255.0 + 0.5;
		float da = distance(at.xz, hot_at[int(two.r)]);
		float db = distance(at.xz, hot_at[int(two.g)]);
		vec2 m = hot[int(two.r)];
		float w = smoothstep(0.0, 0.08, db - da);
		covered = smoothstep(0.62, 0.30, da);
		stir = m.x * exp(-da * da * 20.0) * w;
		rush = exp(-pow((da - mix(0.52, 0.02, clamp(m.y / 1.6, 0.0, 1.0))) * 24.0, 2.0)) * step(m.y, 1.6) * w;
	}
""")
	code = code.replace("//@city energy\n", "in_ *= mix(1.0, 0.34, covered) + 1.15 * stir + 0.9 * rush;\n")
	sh.code = code.replace("//@city paint\n", "r += r * smoothstep(0.02, 0.26, dot(r, vec3(0.3, 0.6, 0.1))) * (0.42 * stir + 0.75 * rush);\n")
	m.shader = sh
	m.set_shader_parameter("ground_plan", ImageTexture.create_from_image(im))
	var flat_ := Image.create(4, 4, false, Image.FORMAT_L8)
	flat_.fill(Color.WHITE)
	m.set_shader_parameter("look_plan", ImageTexture.create_from_image(flat_))
	m.set_shader_parameter("near_plan", ImageTexture.create_from_image(_near))
	var where_ := _hot()
	where_.resize(32)
	m.set_shader_parameter("hot_at", where_)
	m.set_shader_parameter("plan_at", Vector4(LOW.x, LOW.y, 1.0 / (HIGH.x - LOW.x), 1.0 / (HIGH.y - LOW.y)))
	_risen()


## the painted city's own blocks: [where it stands, how high it is]
static func _blocks(a: Array) -> Array:
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var n: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var out: Array = []
	for i in range(0, n.size(), 3):
		var p := v[n[i]]
		if p.y < 0.725 or p.y > 1.38 or p.x < LOW.x or p.x > HIGH.x or p.z < LOW.y or p.z > HIGH.y:
			continue
		var q := v[n[i + 1]]
		var r := v[n[i + 2]]
		if absf(p.y - q.y) > 0.0005 or absf(p.y - r.y) > 0.0005:
			continue
		var b := Rect2(p.x, p.z, 0, 0).expand(Vector2(q.x, q.z)).expand(Vector2(r.x, r.z))
		var high := p.y - 0.70
		var k := out.size() - 1
		while k >= 0:                                  # its other half, or the storey it stands on
			if (out[k][0] as Rect2).grow(-0.002).intersects(b):
				b = b.merge(out[k][0])
				high = maxf(high, out[k][1])
				out.remove_at(k)
				k = out.size()
			k -= 1
		out.append([b, high])
	return out.filter(func(o: Array) -> bool: return maxf(o[0].size.x, o[0].size.y) < 0.45)


func _risen() -> void:
	if _mat == null:
		return
	var r := PackedFloat32Array()
	for id: String in _order:
		r.append(smoothstep(0.0, 0.55, float(spots[id].get("here"))) if spots.has(id) and (_looking or not _aside.has(id)) else 0.0)
	r.resize(24)
	_mat.set_shader_parameter("risen", r)
	var m := PackedVector2Array()
	for id: String in _order + CORNERS.keys():
		var l: Array = _life[id]
		var on: float = spots[id].get("awake") * smoothstep(0.6, 1.0, float(spots[id].get("here"))) if spots.has(id) else (0.0 if PLACES.has(id) else float(l[4]))
		m.append(Vector2(on, l[5]))
	m.resize(32)
	_mat.set_shader_parameter("hot", m)


func come(yes := true, only: Array = []) -> void:
	_come = yes
	_only = only
	_begun = _clock
	# from the river outward, a few tenths of a second apart
	var by := _order.duplicate()
	by.sort_custom(func(a: String, b: String) -> bool: return Vector2(PLACES[a][1] + 0.2, PLACES[a][2] + 0.2).length() < Vector2(PLACES[b][1] + 0.2, PLACES[b][2] + 0.2).length())
	for i in by.size():
		_wait[by[i]] = 0.32 * i


func _wanted(id: String, going: bool) -> bool:
	return _come and (_only.is_empty() or id in _only) or (not _come and not _only.is_empty() and not id in _only and not going)


## every light goes out, and for so many seconds none comes back
func hush(seconds: float) -> void:
	_still = seconds
	_due.clear()
	for id: String in _life:
		_life[id][0] = false
		_life[id][1] = seconds + rng.randf_range(0.0, 26.0)
		if spots.has(id):
			spots[id].call("wake", false)
			spots[id].set("burst", 99.0)


## all of them, one after another from the river outward
func wake_all(over := 4.0) -> void:
	_still = 0.0
	var by: Array = _life.keys()
	by.sort_custom(func(a: String, b: String) -> bool: return (_mid(a) + Vector2(0.2, 0.2)).length() < (_mid(b) + Vector2(0.2, 0.2)).length())
	for i in by.size():
		_due[by[i]] = _clock + over * i / by.size() + rng.randf_range(0.0, 0.25)


static func _mid(id: String) -> Vector2:
	var d: Array = PLACES.get(id, ["", 0.0, 0.0]) if PLACES.has(id) else ["", CORNERS[id][0], CORNERS[id][1]]
	return Vector2(d[1], d[2])


# ── in a staged scene ───────────────────────────────────────────────────

var _aside := {}                           # those that sit this shot out
var _was_like: Array = []
var _looking := false                      # the reader looks at one thing: what steps aside leaves its ground free

## a shot that was only passed through, on the way to a save or over a skip: what it changed for good
func passed(c: Dictionary) -> void:
	_at_once = true
	if c.has("up"):
		come(bool(c["up"]))
	if c.has("boat"):
		_moor(bool(c["boat"]))
	for id: String in spots:
		var on := _wanted(id, true)
		spots[id].set("going", not on)
		spots[id].set("here", 1.0 if on else 0.0)


## what a shot asks of the city. late: it is only passed through (a save, a skip)
func heed(shot: Dictionary, late: bool, from: Vector3, to: Vector3, look: Vector3, face: bool) -> void:
	var c: Dictionary = shot.get("city", {})
	if c.has("up"):
		come(bool(c["up"]))
	if c.has("boat"):
		_moor(bool(c["boat"]))
	if late:
		_at_once = true
		for id: String in spots:
			var on := _wanted(id, true)
			spots[id].set("going", not on)
			spots[id].set("here", 1.0 if on else 0.0)
	elif c.has("up"):
		_at_once = false
	if c.has("hush"):
		hush(0.1 if late else float(c["hush"]))
	if c.has("wake") and not late:
		wake_all()
	level = float(c.get("level", 0.62 if face else 1.0))
	_was_like = [level, from, to, look, face, c.get("away", [])]
	_make_room(from, to, look, face, c.get("away", []))
	if c.has("show") and not late:
		show_one(String(c["show"]))


func _moor(yes: bool) -> void:
	_moored = yes
	if spots.has("0"):
		spots["0"].set("gone", not yes)


const NAMES := {"0": "D'Ambrosio's, very small", "I": "this warehouse, smaller still", "II": "Elicia's Curio & Archive", "V": "St. Jude's", "VI": "the roadside chapel", "VII": "Lacombe Service Garage", "VIII": "the carnival lot", "IX": "the bayou lighthouse", "X": "Boll Parish and its casino", "XI": "the parish courthouse", "XII": "Simon's apartment", "XIII": "the parish hospital", "XIV": "The Mixing Glass", "XV": "Daigle's", "XVI": "the WGUR mast", "XVII": "Christian Ice Co.", "XVIII": "the Static Drive-In", "XIX": "the Solenade garden", "XX": "the parish cemetery", "XXI": "Frog Knows Best"}

## From where a place is looked at: so far round from its own front, and from how high up. It was worked out for each of them so that no other place and no painted
## block is in between, and tools/CityCheck.tscn measures it in the picture itself: run that after anything here, or the city, was moved.
const ROUND := {"0": [-0.50, 0.38], "II": [0.10, 0.38], "VIII": [-0.30, 0.56], "XI": [0.58, 0.38], "XIV": [0.40, 0.38], "XIX": [-0.10, 0.46]}      # all others: [-0.30, 0.38]
const LOOK_FOV := 28.0

## the places there are to look at, for the reader's look (StageView.gd)
func looks() -> Array:
	var out: Array = []
	for id: String in spots:
		if float(spots[id].get("here")) < 1.0 or spots[id].get("going"):
			continue
		var d: Array = PLACES[id]
		var from_: Array = ROUND.get(id, [-0.30, 0.38])
		var round_: float = float(d[3]) + float(from_[0])
		var up_by: float = from_[1]
		var way := Vector3(sin(round_) * cos(up_by), sin(up_by), cos(round_) * cos(up_by))
		var side := (-way).cross(Vector3.UP).normalized()
		var up_ := side.cross(-way)
		var high: float = (float(spots[id].get("_tall")) if id != "0" else 62.0) * V
		var half: float = (float(d[4]) if id != "0" else 25.0) * V
		var low := -3.0 * V                     # a little of what it stands on
		var it := Vector3(d[1], STREET + LIFT[id] * V + (low + high) * 0.5, d[2])
		var t := tan(deg_to_rad(LOOK_FOV * 0.5))
		var far := 0.0
		for x in [-1.0, 1.0]:                   # all of it is in the picture, also when the camera has come as near as it will
			for z in [-1.0, 1.0]:
				for y: float in [low, high]:
					var wide := half if y < 0.0 else half * 0.45
					var q := Vector3(x * wide, y - (low + high) * 0.5, z * wide).rotated(Vector3.UP, float(d[3]))
					far = maxf(far, maxf(absf(q.dot(up_)) / (0.95 * t), absf(q.dot(side)) / (1.6 * t)) + q.dot(way))
		out.append({"name": NAMES[id], "spot": id, "from": it + way * far / 0.90, "look": it, "fov": LOOK_FOV})
	return out


## What of the painted city comes down for one look: whatever would stand between the lens and the place, and whatever is so near to the lens
## that it would only be a wall. {block: how much of its height is left}
func _in_the_way(from: Vector3, at: Vector3, spot: String) -> Image:
	var im := Image.create(int((HIGH.x - LOW.x) * TEXELS), int((HIGH.y - LOW.y) * TEXELS), false, Image.FORMAT_L8)
	im.fill(Color.WHITE)
	var flat_ := Vector2(at.x - from.x, at.z - from.z)
	var far := flat_.length()
	if far < 0.05:
		return im
	var ahead := flat_ / far
	var steep := (from.y - at.y) / far
	var foot := (STREET + LIFT[spot] * V - 0.03) if spot != "" else at.y
	var half := (float(PLACES[spot][4]) if spot != "0" else 32.0) * V * 1.15 if spot != "" else 0.0
	var marks: Array = []
	for b: Array in _blocks_are:
		var r: Rect2 = b[0]
		var left := 1.0
		for c: Vector2 in [r.get_center(), r.position, r.end, Vector2(r.position.x, r.end.y), Vector2(r.end.x, r.position.y)]:
			var q := c - Vector2(from.x, from.z)
			var along := q.dot(ahead)
			var off := absf(q.cross(ahead))
			if along < -0.05 or along > far * 0.94 or off > maxf(along, 0.05) * 0.66 + 0.05:
				continue
			var y := 9.0
			if along < far * 0.50:              # so near: it may just show along the lower edge
				y = from.y - maxf(along, 0.03) * (steep + 0.17)
			if spot != "" and off < half * along / far + 0.03:
				y = minf(y, lerpf(from.y, foot, along / far) - 0.02)
			left = minf(left, clampf((y - 0.70) / float(b[1]), 0.03, 1.0))
		marks.append([r, left])
	for wider in [0.007, 0.0]:
		for m: Array in marks:
			var q: Rect2 = (m[0] as Rect2).grow(wider)
			if m[1] < 1.0 or wider == 0.0:
				im.fill_rect(Rect2i(Vector2i((q.position - LOW) * TEXELS), Vector2i(q.size * TEXELS) + Vector2i.ONE), Color(m[1], m[1], m[1]))
	return im


## the reader looks at one thing: a place notices, and in a moment shows what it hides
func looked_at(at: Vector3, from: Vector3, spot := "") -> void:
	_make_room(from, from.lerp(at, 0.16), at, false, [])
	if _mat != null:
		_mat.set_shader_parameter("look_plan", ImageTexture.create_from_image(_in_the_way(from, at, spot)))
		_mat.set_shader_parameter("looking", 1.0)
	if spot != "":
		_aside.erase(spot)
		for id: String in spots:               # what stands before it steps aside for a moment
			var mid := _mid(id)
			var half := float(PLACES[id][4]) * V
			var high: float = (float(PLACES[id][5]) * 2.0 + LIFT[id]) * V
			var box := AABB(Vector3(mid.x - half, STREET, mid.y - half), Vector3(half * 2.0, high, half * 2.0))
			if id != spot and _mid(id).distance_to(Vector2(from.x, from.z)) < _mid(spot).distance_to(Vector2(from.x, from.z)) and box.intersects_segment(from, at) != null:
				_aside[id] = true
			spots[id].set("aside", _aside.has(id))
	level = 1.0
	_looking = true
	for id: String in spots:
		spots[id].set("air", 1.0)
		spots[id].call("look", id == spot)
	if spot == "0" and not _moored:            # it is there for whoever looks for it
		spots["0"].set("gone", false)


func looked_away() -> void:
	_looking = false
	if _mat != null:
		_mat.set_shader_parameter("looking", 0.0)
	_moor(_moored)
	if not _was_like.is_empty():
		level = _was_like[0]
		_make_room(_was_like[1], _was_like[2], _was_like[3], _was_like[4], _was_like[5])
	for id: String in spots:
		spots[id].call("look", false)


## nothing of the city in the lens, and nothing of it before a face
func _make_room(from: Vector3, to: Vector3, look: Vector3, face: bool, away: Array) -> void:
	_aside.clear()
	_face = face
	for id: String in PLACES:
		var d: Array = PLACES[id]
		var half := (float(d[4]) if id != "0" else 19.0) * V
		var high: float = (float(d[5]) + LIFT[id] * 0.5) * V
		var mid := Vector3(d[1], STREET + high, d[2])
		var out: bool = id in away
		for i in 9:
			var eye := from.lerp(to, i / 8.0)
			var q := ((eye - mid).abs() - Vector3(half, high, half)).max(Vector3.ZERO)
			if q.length() < CLEAR:
				out = true
			elif face and AABB(mid - Vector3(half, high, half), Vector3(half, high, half) * 2.0).grow(0.02).intersects_segment(eye, eye.lerp(look, 0.93)) != null:
				out = true
		if out:
			_aside[id] = true
		if spots.has(id):
			spots[id].set("aside", out)
			spots[id].set("air", 0.0 if face else 1.0)      # no smoke and no firefly across a face


func show_one(id: String) -> void:
	if spots.has(id):
		spots[id].call("discover")
		_shown[id] = _clock
		_last = id
		_next = _some(every / maxf(_now, 0.2), 0.5, 3.0, 45.0)
		var l: Array = _life[id]
		if not l[0]:
			l[5] = 0.0
		l[0] = true
		l[1] = maxf(l[1], rng.randf_range(13.0, 20.0))


func _process(delta: float) -> void:
	_clock += delta
	if _task >= 0:
		if WorkerThreadPool.is_group_task_completed(_task):
			WorkerThreadPool.wait_for_group_task_completion(_task)
			_task = -1
			if _im != null and is_instance_valid(_set):
				_clear(_set.material_override, _im)
				_im = null
	elif not _new.is_empty():
		_stand(_new.keys()[0])
	for id: String in spots:
		var want := _wanted(id, bool(spots[id].get("going")))
		if bool(spots[id].get("going")) == want and _clock - _begun >= float(_wait.get(id, 0.0)):
			spots[id].call("come", want)
	_now = move_toward(_now, (0.4 if talking else 1.0) * level, delta * 0.8)
	_tend(delta)
	_risen()
	if every > 0.0 and _come and _still <= 0.0 and not _face:
		_next -= delta
		if _next <= 0.0:
			_next = 1.5
			var id := _whose_turn()
			if id != "":
				show_one(id)


## about so long: mostly near it, now and then far from it, never outside a and b
func _some(mid: float, wide: float, a: float, b: float) -> float:
	return clampf(mid * exp(rng.randfn(0.0, wide)), a, b)


## Every place wakes and dozes by its own clock, and no clock keeps time. Two
## never wake together, nor one beside the one that just did; there are always
## some awake, and nearly half of those the camera sees.
func _tend(delta: float) -> void:
	_gap -= delta
	var many := 0
	var seen := 0
	var could := 0
	var next_ := ""
	var next_left := INF
	var here_ := ""
	var here_left := INF
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	for id: String in _life:
		var l: Array = _life[id]
		var place: bool = spots.has(id)
		if PLACES.has(id) and (not place or float(spots[id].get("here")) < 1.0):
			continue
		l[1] -= delta
		l[5] += delta
		if not place:
			l[4] = move_toward(l[4], _now if l[0] else 0.0, delta * (0.42 if l[0] else 0.20))
		else:
			spots[id].set("level", lerpf(0.62, 1.0, _now))
		var at := Vector2(PLACES[id][1], PLACES[id][2]) if PLACES.has(id) else Vector2(CORNERS[id][0], CORNERS[id][1])
		var on_screen: bool = cam != null and place and not _aside.has(id) and cam.is_position_in_frustum(Vector3(at.x, STREET + 0.05, at.y))
		could += int(on_screen)
		if l[0]:
			many += 1
			seen += int(on_screen)
			if l[1] <= 0.0:
				l[0] = false
				l[1] = _some(l[2] / maxf(_now, 0.25), 0.55, 3.0, 48.0)
				if place:
					spots[id].call("wake", false)
			continue
		if _woke != "" and _life[_woke][5] < 3.0:
			var was := Vector2(PLACES[_woke][1], PLACES[_woke][2]) if PLACES.has(_woke) else Vector2(CORNERS[_woke][0], CORNERS[_woke][1])
			if was.distance_to(at) < 0.55:
				continue
		if l[1] < next_left:
			next_left = l[1]
			next_ = id
		if on_screen and l[1] < here_left:
			here_left = l[1]
			here_ = id
	for id: String in _due.keys():
		if _clock >= float(_due[id]):
			_due.erase(id)
			if (PLACES.has(id) and not spots.has(id)) or _life[id][0]:
				continue
			_life[id][0] = true
			_life[id][1] = rng.randf_range(12.0, 40.0)
			_life[id][5] = 0.0
			if spots.has(id):
				spots[id].call("wake")
	_still -= delta
	if _still > 0.0 or _gap > 0.0 or next_ == "":
		return
	var who := ""
	if here_ != "" and seen < int(ceilf(could * 0.45 * _now)):
		who = here_
	elif many < FEWEST * _now or (next_left <= 0.0 and many < int(lerpf(5.0, MOST, _now))):
		who = next_
	if who != "":
		var l: Array = _life[who]
		l[0] = true
		var luck := rng.randf()
		l[1] = _some(l[3] * lerpf(0.7, 1.0, _now), 0.42, 5.0, 34.0)
		if luck < 0.16:                            # it thinks better of it
			l[1] = rng.randf_range(2.4, 4.6)
		elif luck > 0.90:                          # and now and then one makes a night of it
			l[1] = rng.randf_range(30.0, 52.0)
		l[5] = 0.0
		_woke = who
		_gap = 0.30 + 2.6 * pow(rng.randf(), 2.0) / maxf(_now, 0.3)
		if spots.has(who):
			spots[who].call("wake")


## of those on the screen, the one that has waited longest; near ones and those in the middle of the picture sooner
func _whose_turn() -> String:
	var cam := get_viewport().get_camera_3d()
	var best := ""
	var most := 0.0
	for id: String in spots:
		var s: Node3D = spots[id]
		if id == _last or float(s.get("here")) < 1.0 or cam == null or _aside.has(id):
			continue
		var mid := s.global_position + Vector3.UP * float(PLACES[id][5]) * V
		if not cam.is_position_in_frustum(mid):
			continue
		if _last != "" and _life[_last][5] < 12.0 and spots.has(_last) and spots[_last].global_position.distance_to(s.global_position) < 0.4:
			continue
		var on := cam.unproject_position(mid) / Vector2(get_viewport().get_visible_rect().size) - Vector2(0.5, 0.5)
		var good := (_clock - float(_shown.get(id, -60.0))) * (1.2 - on.length()) / maxf(0.4, cam.global_position.distance_to(mid)) * rng.randf_range(0.8, 1.2)
		if good > most:
			most = good
			best = id
	return best
