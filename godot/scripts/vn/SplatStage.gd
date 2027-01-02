extends Node3D
## SplatStage — people, light and a directed camera inside a painted place
## (draft 1, 2026-12-24). The place is a splat built by Hero Studio's ANGLES, in
## the 3D set's own metres; the figures are the live heroes, lit by the lamps the
## painting has, standing at real depth: the counter hides what is behind it.
## Andy: "stage the diner scene with john and FT and the stranger." /
## "interesting camera angles and camera movement and staging, professional
## feeling, dutch camera angles used sparingly for cool moments".
##
##   var st := SplatStage.new(); add_child(st)
##   st.open(spec)            {"splat": …, "light": …, "cast": {id: {…}}}
##   st.shot({"from":[x,y,z],"to":[…],"look":[…],"look_to":[…],"fov":[a,b],"roll":[a,b],"t":4.0})
##   st.act("john", {"do":"wipe","top":1.10})
##   st.say("vol5_ch0_frasier/004")
##   st.run([shot, shot, …])  one after another; each shot carries its "cues"
##   st.leap([shot, …])       only where everybody ends up (a save, a skip)
## A shot without "t" stays until the next one is asked for, still drifting.
## Places are metres in the set; a figure's yaw 0 faces +z. A "look" may name
## somebody: "john" looks at John's face.
##
## Draft 2 targets: shadows of the figures on the paint, a lens that lets the
## distance go soft, hands that pick things up.

const SplatScene := preload("res://scripts/vn/SplatScene.gd")
const LipSync := preload("res://scripts/vn/LipSync.gd")
const FacePlay := preload("res://scripts/vn/FacePlay.gd")
const BodyPlay := preload("res://scripts/vn/BodyPlay.gd")
const PORTRAIT := preload("res://scenes/vn/Portrait3D.tscn")
const HandPlay := preload("res://scripts/vn/HandPlay.gd")
const Fingers := preload("res://scripts/vn/Fingers.gd")
const StageProps := preload("res://scripts/vn/StageProps.gd")
const StageOutlook := preload("res://scripts/vn/StageOutlook.gd")
const StageCovers := preload("res://scripts/vn/StageCovers.gd")
const StageDay := preload("res://scripts/vn/StageDay.gd")
const StageBeyond := preload("res://scripts/vn/StageBeyond.gd")
const StageLife := preload("res://scripts/vn/StageLife.gd")
const StageImp := preload("res://scripts/vn/StageImp.gd")
const StageRosary := preload("res://scripts/vn/StageRosary.gd")
const StagePage := preload("res://scripts/vn/StagePage.gd")
const StagePrint := preload("res://scripts/vn/StagePrint.gd")
const StagePasser := preload("res://scripts/vn/StagePasser.gd")
const PaintedSet := preload("res://scripts/vn/PaintedSet.gd")
const RealPlace := preload("res://scripts/vn/RealPlace.gd")
const PaintedRoom := preload("res://scripts/vn/PaintedRoom.gd")
const ReliefSet := preload("res://scripts/vn/ReliefSet.gd")
const PlaceLife := preload("res://scripts/vn/PlaceLife.gd")
const CityLights := preload("res://scripts/vn/CityLights.gd")
const HEROES := "res://assets/3d/characters/heroes/"
const BRUSH := preload("res://assets/shaders/splat_brush.gdshader")
const MARK := preload("res://assets/shaders/stage_mark.gdshader")
const VOICE := "assets/audio/voice/"

var camera: Camera3D
var marks: Array = []             # what the splat studio marked
var _spec: Dictionary = {}
var _patches: Array[Node3D] = []
var _cuts := 0
var _aside: Array = []              # a shot's own "clear": [[x0, y0, z0, x1, y1, z1], …]
const CUTS := 14                   # painted_set.gdshader's clear boxes
var life: Node3D                   # what moves when nobody does
var city: Node3D                   # the places of the Arcana, where the place has a model city ("city" in its file)
var _late := false                 # shots that are only passed through
var _place: Node3D
var _who: Dictionary = {}          # id -> {node, portrait, body, bones, act, at, yaw, aim, walk, face}
var _shot: Dictionary = {}
var _shot_t := 0.0
var _clock := 0.0
var _voice := AudioStreamPlayer.new()
var _track: Dictionary = {}
var _said := 0.0
var _said_to := 0.0                           # a line may have only a part of its take: where it ends (0: all of it)
var _speaker := ""
var _reel: Array = []              # the shots still to come
var _cues: Array = []              # what still happens in this one
var _props: Dictionary = {}        # name -> Node3D
var _ear := Callable()             # seconds into the line, when somebody else plays it
var _noise := AudioStreamPlayer.new()
var _air := AudioStreamPlayer.new()        # what a room sounds like with people in it: a room's "air": {"file": …, "db": …}
var pane: ShaderMaterial           # splat_brush over the place: what a shot's "fx" turns
var _ring := 0.0
var _fx_clock := 0.0
var _stir := 0.0                   # 0..1, how much is happening: the voice, the shot's own heat, a slow swell
var fx_level := 1.0                # the player's dial over all of it
var _tilt := 0.0
var talk_room := 0.0               # how far the picture sits up to leave the words their place (a share of its height)
var _lamps: Array[OmniLight3D] = []
var _lit: Array = []              # the lamps of a room after dark (_turn_up): how far up, where to, how fast
var _lit_mats: Array = []
var quiet := false                 # cues make no sound (the game plays its own)


func open(spec: Dictionary) -> bool:
	add_to_group("trip_local")                # the game's own full-screen looks stay off
	add_child(_voice)
	add_child(_noise)
	add_child(_air)
	if spec.has("rooms"):                      # a room painted from several sides (PaintedRoom.gd): each picture of it is a wing of its own
		_place = Node3D.new()
		add_child(_place)
		camera = Camera3D.new()
		add_child(camera)
		var i := 0
		var same := {}                           # "as_built": every picture of a place lies on that place itself, so whatever stands in it stays where it was put from one picture to the next
		for n: String in spec["rooms"]["pictures"]:
			var p_: String = String(spec["rooms"]["pictures"][n].get("place", spec["rooms"]["place"])) if bool(spec["rooms"].get("as_built", false)) else n
			if not same.has(p_):
				same[p_] = Vector3(300.0 + 120.0 * i, 0.0, 300.0)
			_open_room(n, spec["rooms"], spec["rooms"]["pictures"][n], same[p_])
			i += 1
	elif String(spec["splat"]) == "":          # an empty grey room, for looking at the figures themselves
		_place = _grey_room()
		add_child(_place)
		for k: Array in spec.get("stools", []):          # [x, z, height]
			for part: Array in [[0.17, 0.06, float(k[2]) - 0.03], [0.03, float(k[2]) - 0.06, (float(k[2]) - 0.06) * 0.5], [0.19, 0.03, 0.015]]:
				var mi := MeshInstance3D.new()
				var cy := CylinderMesh.new()
				cy.top_radius = part[0]
				cy.bottom_radius = part[0]
				cy.height = part[1]
				mi.mesh = cy
				mi.position = Vector3(k[0], part[2], k[1])
				var sm := StandardMaterial3D.new()
				sm.albedo_color = Color(0.42, 0.10, 0.08) if part[2] > 0.5 else Color(0.5, 0.5, 0.52)
				mi.material_override = sm
				_place.add_child(mi)
		camera = Camera3D.new()
		add_child(camera)
	else:
		_place = SplatScene.new()
		add_child(_place)
		if not _place.call("load_walk", String(spec["splat"])):
			return false
		_read_tops(String(spec["splat"]))
		camera = _place.get("camera")
		_place.visible = not bool(spec.get("wings_only", false))      # everything of this scene is played out of doors: it opens in the dark, not on the room that lends it its camera
	marks = marks_of(String(spec["splat"])) if not spec.has("rooms") else []
	_spec = spec
	if spec.has("outside") and RealPlace.there(String(spec["outside"]["real"])):      # what lies outside this room's windows, really there (RealPlace.gd), and moving: {"real", optional "near", "lawn", "mirror", "look", "at"}
		_outside = _dress_outside(spec["outside"], Vector3.ZERO)
	if spec.has("outlook") and FileAccess.file_exists(String(spec["outlook"]["picture"])):      # the street from the painting that looks out at it, where this machine has it
		_outlook = StageOutlook.new()
		add_child(_outlook)
		if not _outlook.call("open", spec["outlook"]):
			_outlook.queue_free()
			_outlook = null
	if spec.has("covers") and FileAccess.file_exists(String(spec["covers"]["picture"])):       # the covers of the bed somebody lies in
		_covers = StageCovers.new()
		add_child(_covers)
		if not _covers.call("open", spec["covers"]):
			_covers.queue_free()
			_covers = null
	recut()
	for d: Dictionary in spec.get("dress", []):    # things always lying about: a drafting sheet over a rough bit of bench
		_prop(String(d["prop"]), d)
	if spec.has("shine") and _place.has_method("shine"):
		_place.call("shine", spec["shine"])
	if bool(spec.get("dry", false)) and _place.get("_glass") != null:      # a day with no rain on the windows
		(_place.get("_glass").material_override as ShaderMaterial).set_shader_parameter("dry", true)
	camera.near = 0.05
	camera.current = true
	if bool(spec.get("brush", true)):
		var over := MeshInstance3D.new()
		var sheet := QuadMesh.new()
		over.mesh = sheet
		var bm := ShaderMaterial.new()
		bm.shader = BRUSH
		self.pane = bm
		if _place.has_method("set_material") and _place.call("set_material") != null:
			bm.set_shader_parameter("strength", 0.0)     # paint on the set's own shape needs no settling: finer, and fifty looks a pixel cheaper
		over.material_override = bm
		over.extra_cull_margin = 16000.0
		over.position.z = -1.0
		over.layers = 1 << 19                    # only the lens itself has it: a mirror that looks at the room (Ch2Things.gd) does not
		camera.add_child(over)
	var mark := MeshInstance3D.new()             # from here on only people are drawn: the look goes over them and not the place
	mark.mesh = QuadMesh.new()
	(mark.mesh as QuadMesh).size = Vector2(60, 60)
	var mm := ShaderMaterial.new()
	mm.shader = MARK
	mm.render_priority = 2
	mark.material_override = mm
	mark.extra_cull_margin = 16000.0
	mark.position.z = -1.0
	var before := Node3D.new()                   # not the camera's own: that one hangs in the room and is hidden with it when a shot is out of doors, and then the whole street was taken for a person and drawn with wavy lines
	before.add_child(mark)
	add_child(before)
	var tie := RemoteTransform3D.new()
	camera.add_child(tie)
	tie.remote_path = tie.get_path_to(before)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color.BLACK
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	var light: Dictionary = spec.get("light", {})
	env.environment.background_color = _color(light.get("sky", [0, 0, 0]))
	env.environment.ambient_light_color = _color(light.get("ambient", [0.30, 0.17, 0.08]))
	env.environment.ambient_light_energy = float(light.get("ambient_energy", 0.5))
	add_child(env)
	for l: Dictionary in light.get("lamps", []):
		var o := OmniLight3D.new()
		o.position = _v(l["at"])
		o.light_color = _color(l.get("color", [1.0, 0.66, 0.34])).lerp(Color(1.0, 0.86, 0.72), 0.30)      # a lamp colours the room more than it colours skin: full strength turned hands to brick
		o.light_energy = float(l.get("energy", 1.0))
		o.omni_range = float(l.get("range", 4.0))
		o.omni_attenuation = 1.2
		o.shadow_enabled = bool(l.get("shadow", false))
		add_child(o)
		_lamps.append(o)
	for id: String in spec.get("cast", {}):
		_bring(id, spec["cast"][id])
	if spec.has("beyond"):
		var out := StageBeyond.new()
		add_child(out)
		out.open(spec["beyond"])
		_beyond = out
	relight()
	if spec.has("city") and _place.get("_set") != null and OS.get_environment("MM_NO_CITY") != "1":
		city = CityLights.new()
		for b: Array in (spec["city"] as Dictionary).get("blocks", []) if spec.get("city") is Dictionary else []:
			city.given.append([Rect2(b[0], b[1], float(b[2]) - float(b[0]), float(b[3]) - float(b[1])), float(b[4])])
		add_child(city)
		city.call("open", _place.get("_set"))
	_env = env.environment
	for n: String in spec.get("wings", {}):
		_open_wing(n, spec["wings"][n])
	if spec.has("evening") and _place.has_method("set_material") and _place.call("set_material") != null:
		_evening(spec["evening"])
	if spec.has("day") and _place.has_method("set_material") and _place.call("set_material") != null:
		var mats: Array = [_place.call("set_material")]
		for piece: MeshInstance3D in (_place.get("loose") as Dictionary).values():
			mats.append(piece.material_override)
		if _outlook != null:
			mats.append(_outlook.get("mat"))
		if _covers != null:
			mats.append(_covers.get("mat"))
		for n: String in _wings:                 # the same room from one painting has the same hour
			if bool(spec["wings"][n].get("day", false)):
				mats.append_array(_wings[n]["place"].get("mats"))
		_day = StageDay.new()
		add_child(_day)
		_day.set("outside", _outside)
		if _place.has_method("load_eve"):
			_day.set("lit_twice", _place.call("load_eve", String(spec["splat"]).replace(".walk.bin", ".eve.bin")))
		_day.call("open", spec["day"], mats, _env)
	return true


## a room that was painted by day, after dark: "evening": {"home": [low, high], "dusk": [r, g, b], "sun_cap", "floor_top", "floor_tone"}
func _evening(how: Dictionary) -> void:
	var mats: Array = [_place.call("set_material")]
	for piece: MeshInstance3D in (_place.get("loose") as Dictionary).values():
		mats.append(piece.material_override)
	var v := func(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])
	for m: ShaderMaterial in mats:
		m.set_shader_parameter("evened", true)
		m.set_shader_parameter("home_low", v.call(how["home"][0]))
		m.set_shader_parameter("home_high", v.call(how["home"][1]))
		for k: String in ["dusk", "floor_tone"]:
			if how.has(k):
				m.set_shader_parameter(k, v.call(how[k]))
		for k: String in ["sun_cap", "floor_top"]:
			if how.has(k):
				m.set_shader_parameter(k, float(how[k]))
		m.set_shader_parameter("all_over", bool(how.get("all_over", false)))
		if how.has("lamps"):
			m.set_shader_parameter("gloom", v.call(how["gloom"]))
			m.set_shader_parameter("lamps_on", (how["lamps"] as Array).size())
	if how.has("lamps"):
		_lit_mats = mats
		for l: Dictionary in how["lamps"]:
			_lit.append([1.0, 1.0, 0.0])
		_turn_up()


## the lamps of such a room, each as far up as it is turned: on the paint and, through the set's own "lamps" with the same number, on the people
func _turn_up() -> void:
	var how: Array = _spec["evening"]["lamps"] if _spec.has("evening") else []
	var at := PackedVector4Array()
	var tone := PackedVector3Array()
	for i in how.size():
		var l: Dictionary = how[i]
		at.append(Vector4(l["at"][0], l["at"][1], l["at"][2], float(l.get("reach", 2.0))))
		tone.append(Vector3(l["tone"][0], l["tone"][1], l["tone"][2]) * float(_lit[i][0]))
		if i < _lamps.size():
			_lamps[i].light_energy = float(_spec["light"]["lamps"][i].get("energy", 1.0)) * float(_lit[i][0])
	for m: ShaderMaterial in _lit_mats:
		m.set_shader_parameter("lamp_at", at)
		m.set_shader_parameter("lamp_tone", tone)
	var things: Array = _spec["evening"].get("things", []) if _spec.has("evening") else []      # what stands about in it brings its own light: [which lamp, with it, without it]
	var stand := _place.find_child("things", true, false) as MeshInstance3D if things.size() == 3 else null
	if stand != null and int(things[0]) < _lit.size():
		var k := float(_lit[int(things[0])][0])
		var gain := Vector3.ZERO
		for i in 3:
			gain[i] = lerpf(float(things[2][i]), float(things[1][i]), k)
		(stand.material_override as ShaderMaterial).set_shader_parameter("gain", gain)


# ── another place the same scene goes to: the steps outside while the talk is
# in. It stands far off in the same world, so that whoever walks out of the one
# is there in the other, and a cut between them is a cut. In a set file:
#   "wings": {"outside": {"splat", "at": [x, y, z], "light", "life"}}
# and a shot there says "wing": "outside"; its places are the wing's own.
var _wings: Dictionary = {}        # name -> {place, at, life, lamps, ambient, energy}
var _wing := ""
var _env: Environment
var _beyond: Node3D
var _outside: RealPlace            # what lies outside the windows, built (RealPlace.gd)
var _outlook: Node3D               # what lies outside the window (StageOutlook.gd)
var _covers: Node3D                # what lies over whoever is in bed (StageCovers.gd)
var _day: Node3D                   # the hour, where a room has more than one (StageDay.gd)

## whether one of the windows is in the picture: with none there, nothing out there is drawn. "panes": [[x0, y0, z0, x1, y1, z1], …]
func _sees_out(o: RealPlace) -> bool:
	var panes: Array = o.panes
	if panes.is_empty():
		return true
	var sides := camera.get_frustum()
	for p: Array in panes:
		var out := false
		for s: Plane in sides:
			var all_ := true
			for i in 8:
				if not s.is_point_over(Vector3(p[3 * (i & 1)], p[1 + 3 * (i >> 1 & 1)], p[2 + 3 * (i >> 2 & 1)])):
					all_ = false
					break
			if all_:
				out = true
				break
		if not out:
			return true
	return false


func _dress_outside(d: Dictionary, at: Vector3) -> RealPlace:
	var o := RealPlace.new()
	add_child(o)
	o.cut = d.get("cut", [])                   # boxes where nothing of it stands: the room itself, a hall behind it
	o.load_place(String(d["real"]))
	o.position = at + _v(d.get("at", [0, 0, 0]))
	if d.has("night"):                         # the same place at another hour: another sky over it
		o.night(d["night"])
	for k: String in d.get("look", {}):
		var v: Variant = d["look"][k]
		o.set_all(k, (Vector3(v[0], v[1], v[2]) if v.size() == 3 else Vector4(v[0], v[1], v[2], v[3])) if v is Array else float(v))
	o.lawn = float(d.get("lawn", 1.0))
	var panes := []
	for p: Array in d.get("panes", []):
		panes.append([p[0] + at.x, p[1] + at.y, p[2] + at.z, p[3] + at.x, p[4] + at.y, p[5] + at.z])
	o.panes = panes
	o.near = float(d.get("near", 1.0))
	var settings := get_node_or_null("/root/Settings")
	o.lighter({"balanced": 1, "fast": 2}.get(String(settings.get("detail_3d")), 0) if settings != null else 0)
	o.mirror_share *= float(d.get("mirror", 0.8))
	return o


func _open_wing(id: String, d: Dictionary) -> void:
	var p: Node3D
	if d.has("relief"):                        # one of Andy's paintings, untouched, for the shots that stand where it was painted (ReliefSet.gd): [its place, "rK"]
		if not ReliefSet.there(String(d["relief"][0]), String(d["relief"][1])):
			return
		p = ReliefSet.new()
		add_child(p)
		p.call("load_place", String(d["relief"][0]), String(d["relief"][1]))
		if d.has("moves"):                       # what moves there (PlaceLife.gd): [its life file, the shot]; such a wing stands at 0, 0, 0
			var stir := PlaceLife.new()
			if stir.raise("res://resources/stages/%s.json" % d["moves"][0], p, String(d["moves"][1])):
				p.add_child(stir)
				stir.said = 1.0e4
				p.set_meta("stir", stir)
			else:
				stir.free()
	elif d.has("real") and RealPlace.there(String(d["real"])):      # a place outside that is really there (RealPlace.gd), read while the lines before it play and let go after
		p = RealPlace.new()
		add_child(p)
	elif d.has("laid") and FileAccess.file_exists("res://assets/3d/splats/%s.%s.laid.bin" % d["laid"]):      # a place built from Andy's painted angles (PaintedSet.gd): [its name, the shot it was laid for]
		p = PaintedSet.new()
		add_child(p)
		if not bool(d.get("wait", false)) and not p.call("load_place", String(d["laid"][0]), String(d["laid"][1])):
			p.queue_free()
			p = null
	if p == null and d.has("splat"):           # the same place with the paint on its set: every machine can make that one (tools/splat/build_packs.py)
		if not FileAccess.file_exists(String(d["splat"]).replace(".walk.bin", ".set.bin")):
			return                                 # not made yet: its shots are left out (see run)
		p = SplatScene.new()
		add_child(p)
		if not p.call("load_set", String(d["splat"]).replace(".walk.bin", ".set.bin")):
			p.queue_free()
			return
		(p.get("camera") as Camera3D).current = false
		p.call("shine", d.get("shine", []))
	if p == null:
		return
	camera.current = true
	p.position = _v(d["at"]) + _v(d.get("stand", [0, 0, 0]))
	p.rotation.y = float(d.get("turn", 0.0))        # "stand", "turn": what is only seen through a window can stand elsewhere and another way round
	p.visible = false
	var lamps: Array[OmniLight3D] = []
	var light: Dictionary = d.get("light", {})
	for l: Dictionary in light.get("lamps", []):
		var o := OmniLight3D.new()
		o.position = _v(l["at"]) + _v(d["at"])
		o.light_color = _color(l.get("color", [1.0, 0.66, 0.34])).lerp(Color(1.0, 0.86, 0.72), 0.30)      # a lamp colours the room more than it colours skin: full strength turned hands to brick
		o.light_energy = float(l.get("energy", 1.0))
		o.omni_range = float(l.get("range", 4.0))
		o.omni_attenuation = 1.2
		add_child(o)
		lamps.append(o)
	_wings[id] = {"place": p, "at": _v(d["at"]), "lamps": lamps, "ambient": _color(light.get("ambient", [0.1, 0.12, 0.18])), "energy": float(light.get("ambient_energy", 0.5)), "sky": _color(light.get("sky", [0, 0, 0])), "life": null, "spec": d.get("life", {}), "ground": d.get("ground", []), "air": d.get("air", {}), "keep": bool(d.get("keep", false)), "both": bool(d.get("both", false))}
	if p is RealPlace:
		_wings[id]["real"] = d
	if d.has("outside") and RealPlace.there(String(d["outside"]["real"])):      # a room with windows of its own: what lies outside them
		_wings[id]["out"] = _dress_outside(d["outside"], _v(d["at"]))
		(_wings[id]["out"] as RealPlace).visible = false
	if p is PaintedSet and bool(d.get("wait", false)):      # a big place seen for a few seconds: read while the lines before it play, and one of these at a time
		_wings[id]["wait"] = [String(d["laid"][0]), String(d["laid"][1])]
		if d.has("moves"):
			_wings[id]["moves"] = d["moves"]


## a place that waited is needed now
func _fetch(id: String) -> void:
	var w: Dictionary = _wings[id]
	if w.has("real") and (w["place"] as RealPlace).head.is_empty():
		var got := {}
		if _rooms_coming.has(id):
			WorkerThreadPool.wait_for_task_completion(_rooms_coming[id]["job"])
			got = _rooms_coming[id]["box"]["h"]
			_rooms_coming.erase(id)
		var there_ := w["place"] as RealPlace
		there_.cut = w["real"].get("cut", []).duplicate()
		there_.stand_in(w["real"].get("within", []))
		there_.load_place(String(w["real"]["real"]), RealPlace.WHERE, got)
		for k: String in w["real"].get("look", {}):
			var v: Variant = w["real"]["look"][k]
			there_.set_all(k, (Vector3(v[0], v[1], v[2]) if v.size() == 3 else Vector4(v[0], v[1], v[2], v[3])) if v is Array else float(v))
		if w["real"].has("night"):
			there_.night(w["real"]["night"])
		if w["real"].has("sky_of"):              # another place's sky over this one: the same street at another hour
			there_.set_all("sky", ImageTexture.create_from_image(RealPlace._picture(RealPlace.WHERE + String(w["real"]["sky_of"]) + ".sky.png")))
		there_.sprinklers(w["real"].get("sprinklers", {}), w["real"].get("cracked", {}))
		if w["real"].has("mirror"):              # how high the wet lies there: a dock lower than the road
			there_.mirror_y = float(w["real"]["mirror"])
		if w["real"].has("moves"):               # rain and smoke (PlaceLife.gd): [its life file]
			var air := PlaceLife.new()
			if air.raise("res://resources/stages/%s.json" % w["real"]["moves"][0], null):
				there_.add_child(air)
				air.said = 1.0e4
				there_.set_meta("stir", air)
			else:
				air.free()
		var settings := get_node_or_null("/root/Settings")
		there_.lawn = float(w["real"].get("lawn", 1.0))
		there_.near = float(w["real"].get("near", 1.0))       # a leafy place: its leaves and grass thin out sooner
		there_.lighter({"balanced": 1, "fast": 2}.get(String(settings.get("detail_3d")), 0) if settings != null else 0)
	if not w.has("wait") or bool(w.get("in", false)):
		return
	for o: String in _wings:
		if bool(_wings[o].get("in", false)):
			(_wings[o]["place"] as PaintedSet).empty()
			_wings[o]["in"] = false
	var h := {}
	if _rooms_coming.has(id):
		WorkerThreadPool.wait_for_task_completion(_rooms_coming[id]["job"])
		h = _rooms_coming[id]["box"]["h"]
		_rooms_coming.erase(id)
	(w["place"] as PaintedSet).load_place(w["wait"][0], w["wait"][1], h)
	w["in"] = true
	if w.has("moves") and not (w["place"] as Node3D).has_meta("stir"):      # what moves out there (PlaceLife.gd), as for a painting on its own
		var stir := PlaceLife.new()
		if stir.raise("res://resources/stages/%s.json" % w["moves"][0], w["place"], String(w["moves"][1])):
			(w["place"] as Node3D).add_child(stir)
			stir.said = 1.0e4
			(w["place"] as Node3D).set_meta("stir", stir)
		else:
			stir.free()


# ── one picture of a painted room ──
# In a set file: "rooms": {"place", "rule": a preset of painted_rooms.json (its lamps), "bright",
#   "pictures": {name: {"scale": how many of its metres make one of ours, "floor": how high its floor lies,
#                       "light": {…}, "hum": dB}}}
# A shot says "wing": name, "focus": a place or somebody, "lens": how open. Loading a picture takes a moment,
# so the ones to come are read ahead (ahead()); four are kept.
var _rooms_used: Array[String] = []
var _rooms_coming := {}
const ROOMS_KEPT := 4

func _open_room(id: String, all: Dictionary, d: Dictionary, at: Vector3) -> void:
	var place := String(d.get("place", all["place"]))      # a set may go through more than one painted room
	var pic := String(d.get("as", id))
	if not PaintedRoom.there(place, pic):
		return
	var frame := Node3D.new()
	add_child(frame)
	frame.scale = Vector3.ONE / float(d["scale"])
	frame.position = at - Vector3(0, float(d["floor"]) / float(d["scale"]), 0)
	frame.visible = false
	var rule: Dictionary = {}
	if FileAccess.file_exists("res://resources/stages/painted_rooms.json"):
		rule = (JSON.parse_string(FileAccess.get_file_as_string("res://resources/stages/painted_rooms.json")) as Dictionary).get(String(all.get("rule", "")), {})
	var shades: Array = d.get("lamps", (rule.get("lamps", {}) as Dictionary).get(id, []))
	var lamps: Array[OmniLight3D] = []
	var light: Dictionary = d.get("light", {})
	var by: Array = []                         # which of the picture's lamps each of ours is
	for l: Dictionary in light.get("lamps", []):
		var o := OmniLight3D.new()
		var where := _v(l["at"]) if l.has("at") else frame.transform * _v(shades[int(l["shade"])]["at"]) - at + _v(l.get("off", [0, 0, 0]))
		o.position = where + at
		o.light_color = _color(l.get("color", [1.0, 0.66, 0.34])).lerp(Color(1.0, 0.86, 0.72), 0.30)
		o.light_energy = float(l.get("energy", 1.0))
		o.set_meta("much", o.light_energy)
		o.omni_range = float(l.get("range", 4.0))
		o.omni_attenuation = 1.2
		add_child(o)
		lamps.append(o)
		by.append(int(l.get("shade", -1)))
	_wings[id] = {"place": frame, "at": at, "lamps": lamps, "by": by, "shades": shades, "room": place, "as": pic, "bright": float(d.get("bright", all.get("bright", 1.0))), "hum": float(d.get("hum", -37.0)), "air": d.get("air", {}), "props": rule.get("props", []),
		"ambient": _color(light.get("ambient", [0.3, 0.2, 0.13])), "energy": float(light.get("ambient_energy", 0.5)), "sky": Color.BLACK, "life": null, "spec": {}, "ground": []}


func _room_of(id: String) -> PaintedRoom:
	var w: Dictionary = _wings[id]
	_rooms_used.erase(id)
	_rooms_used.append(id)
	if not w.has("shown"):
		var h := {}
		if _rooms_coming.has(id):
			WorkerThreadPool.wait_for_task_completion(_rooms_coming[id]["job"])
			h = _rooms_coming[id]["box"]["h"]
			_rooms_coming.erase(id)
		var r := PaintedRoom.new()
		(w["place"] as Node3D).add_child(r)
		r.load_picture(String(w["room"]), String(w["as"]), h)
		r.led = true
		r.hum_db = float(w["hum"])
		r.tint = Vector3.ONE * float(w["bright"])
		r.light_up(w["shades"])
		r.let_people_in()
		w["shown"] = r
	while _rooms_used.size() > ROOMS_KEPT and _rooms_used[0] != _wing:
		var old: String = _rooms_used.pop_front()
		if _wings[old].has("shown"):
			(_wings[old]["shown"] as Node).queue_free()
			_wings[old].erase("shown")
	return w["shown"]


## the pictures the next lines will want are unpacked while this one is read
func ahead(shots: Array) -> void:
	for s: Dictionary in shots:
		var id := String(s.get("wing", ""))
		if _wings.has(id) and _wings[id].has("real"):
			var held := false                      # another wing of this set stands at the same place and has it read already
			for o: String in _wings:
				held = held or (o != id and _wings[o].has("real") and String(_wings[o]["real"]["real"]) == String(_wings[id]["real"]["real"]) and (_rooms_coming.has(o) or not (_wings[o]["place"] as RealPlace).head.is_empty()))
			if (_wings[id]["place"] as RealPlace).head.is_empty() and not _rooms_coming.has(id) and not held:
				var chest := {"h": {}}
				var name_ := String(_wings[id]["real"]["real"])
				_rooms_coming[id] = {"box": chest, "job": WorkerThreadPool.add_task(func() -> void: chest["h"] = RealPlace.unpack(name_))}
			continue
		if _wings.has(id) and _wings[id].has("wait") and not bool(_wings[id].get("in", false)) and not _rooms_coming.has(id) and _rooms_coming.size() < 2:
			var crate := {"h": {}}
			var laid: Array = _wings[id]["wait"]
			_rooms_coming[id] = {"box": crate, "job": WorkerThreadPool.add_task(func() -> void: crate["h"] = PaintedSet.unpack(laid[0], laid[1]))}
			continue
		if not _wings.has(id) or not _wings[id].has("room") or _wings[id].has("shown") or _rooms_coming.has(id) or _rooms_coming.size() >= 2:
			continue
		var box := {"h": {}}
		var place := String(_wings[id]["room"])
		var pic := String(_wings[id]["as"])
		_rooms_coming[id] = {"box": box, "job": WorkerThreadPool.add_task(func() -> void: box["h"] = PaintedRoom.unpack(place, pic))}


func _exit_tree() -> void:
	for id: String in _rooms_coming:
		WorkerThreadPool.wait_for_task_completion(_rooms_coming[id]["job"])
	_rooms_coming.clear()


## things the painter drew in every picture that are only there once the story brings them: {"prop": "card", "painted": true}
var _painted_in := {}

## doors that are on their way
var _doors := {}

func _hang(delta: float) -> void:
	for id: String in _doors:
		var d: Dictionary = _doors[id]
		if float(d["over"]) > 0.0 and float(d["t"]) < float(d["over"]):
			d["t"] = float(d["t"]) + delta
			d["now"] = lerpf(float(d["from"]), float(d["to"]), smoothstep(0.0, 1.0, clampf(float(d["t"]) / float(d["over"]), 0.0, 1.0)))
		if _wing != "" and _wings[_wing].has("shown"):
			(_wings[_wing]["shown"] as PaintedRoom).swing(id, float(d["now"]))
		elif _place != null and _place.has_method("swing"):      # a real room's own door (SplatScene "loose")
			_place.call("swing", id, float(d["now"]))


func _lay_out() -> void:
	if _wing == "" or not _wings[_wing].has("shown"):
		return
	var r: PaintedRoom = _wings[_wing]["shown"]
	for l: String in _wings[_wing]["props"]:
		if r.layers.has(l):
			(r.layers[l] as Node3D).visible = bool(_painted_in.get(l, false))
	for l: String in _painted_in:                # and what is there until somebody takes it: {"prop": "glass", "painted": false}
		if r.layers.has(l):
			(r.layers[l] as Node3D).visible = bool(_painted_in[l])


func _to_wing(id: String) -> void:
	if id != "" and _wings.has(id) and _wings[id].has("room"):
		_room_of(id)
	if id != "" and _wings.has(id) and _wing != "" and id != _wing and _wings.has(_wing) and _wings[id].has("real") and _wings[_wing].has("real") and String(_wings[id]["real"]["real"]) == String(_wings[_wing]["real"]["real"]):
		var here: Node3D = _wings[_wing]["place"]      # the same place in another light (from inside, from outside): it is handed on, not read again
		_wings[_wing]["place"] = _wings[id]["place"]
		_wings[id]["place"] = here
		_wings[_wing]["handed"] = true
	if id != "" and _wings.has(id):
		_fetch(id)
	if id == _wing or (id != "" and not _wings.has(id)):
		return
	if _wing != "" and _wings.has(_wing) and bool(_wings[_wing].get("handed", false)):
		_wings[_wing].erase("handed")
	elif _wing != "" and _wings.has(_wing) and _wings[_wing].has("real"):      # that street is big: it goes with its last shot
		var gone: Node3D = _wings[_wing]["place"]
		_wings[_wing]["place"] = RealPlace.new()
		add_child(_wings[_wing]["place"])
		gone.queue_free()
		camera.cull_mask |= RealPlace.MIRROR_LAYER
	_wing = id
	var keep := id != "" and bool(_wings[id].get("keep", false))      # the same room from one painting: what moves in it goes on in front ("keep": the fan)
	_place.visible = id == "" or keep or bool(_wings[id].get("both", false))      # "both": the room stands at that real place: one sees out of its windows, and in through them
	if _place.get("_set") is MeshInstance3D:
		(_place.get("_set") as MeshInstance3D).visible = id == "" or bool(_wings[id].get("both", false))
	_place.position = _wings[id]["at"] if id != "" and bool(_wings[id].get("both", false)) else Vector3.ZERO      # a house on that street: the street stays where it is (its leaves and grass know no other place), the room goes there
	camera.top_level = true                                    # the room's own camera does not go with it: a shot says where that one is
	if _beyond != null:
		_beyond.visible = id == ""
	camera.visible = not keep and not (id != "" and bool(_wings[id].get("both", false)))      # and the pane before the lens stays with the room
	if _covers != null:
		var thrown := id != "" and _wings[id]["place"] is ReliefSet
		(_covers.get("mat") as ShaderMaterial).set_shader_parameter("worn", 1.0 if thrown else 0.0)
		if thrown:
			_wings[id]["place"].call("throw_on", _covers.get("mat"))
	if _outlook != null:
		_outlook.visible = id == ""
	if _outside != null:
		_outside.visible = id == "" or keep
	if life != null:
		life.call("away", id != "")
	for n: String in _wings:
		var w: Dictionary = _wings[n]
		(w["place"] as Node3D).visible = n == id
		if w.has("out") and n != id:
			(w["out"] as RealPlace).visible = false
		for o: OmniLight3D in w["lamps"]:        # the renderer takes 32 lamps in all: those of rooms nobody is in would push out the ones beside us
			o.visible = n == id
		if w["life"] != null:
			w["life"].call("away", n != id)
		elif n == id and not (w["spec"] as Dictionary).is_empty():
			var l: Node3D = StageLife.new()
			var made := (w["place"] as Node).has_method("set_material")
			if made:
				l.set_meta("loose", (w["place"] as Node).get("loose"))
			add_child(l)
			l.position = w["at"]
			if w["place"] is ReliefSet:
				l.set("glows", w["place"].get("mats"))
				for m: ShaderMaterial in w["place"].get("mats"):
					m.set_shader_parameter("sway", float((w["spec"] as Dictionary).get("sway", 0.0)))
			l.call("open", w["spec"], (w["place"] as Node).call("set_material") if made else null, w["lamps"], false)
			w["life"] = l
	_lay_out()
	_hang(0.0)
	_heights = [] if id == "" else _wings[id]["ground"]
	for k: String in _who:
		(_who[k]["body"] as RefCounted).set("ground", Callable() if _heights.is_empty() else ground_at)
	var light: Dictionary = _spec.get("light", {})
	_env.ambient_light_color = _color(light.get("ambient", [0.30, 0.17, 0.08])) if id == "" else _wings[id]["ambient"]
	_env.ambient_light_energy = float(light.get("ambient_energy", 0.5)) if id == "" else float(_wings[id]["energy"])
	_env.background_color = _color(light.get("sky", [0, 0, 0])) if id == "" else _wings[id]["sky"]      # "sky": what is past everything built outside a window
	if _day != null and (id == "" or bool(_spec["wings"][id].get("day", false))):
		_day.call("_show")                       # the same room at the same hour: people keep the light they had


# how high the tables of the place are (tools/figure/tops.py)
var _tops := PackedByteArray()
var _tops_at := Vector3.ZERO       # x0, z0, cell
var _tops_w := 0
var _tops_h := 0

func _read_tops(splat: String) -> void:
	var path := splat.replace(".walk.bin", ".tops.bin")
	_tops = PackedByteArray()
	if not FileAccess.file_exists(path):
		return
	var b := FileAccess.get_file_as_bytes(path)
	_tops_at = Vector3(b.decode_float(0), b.decode_float(4), b.decode_float(8))
	_tops_w = b.decode_s32(12)
	_tops_h = b.decode_s32(16)
	_tops = b.slice(20)


func top_at(p: Vector3) -> float:
	if _wing != "":
		return 0.0
	var i := int((p.x - _tops_at.x) / _tops_at.z)
	var j := int((p.z - _tops_at.y) / _tops_at.z)
	if i < 0 or j < 0 or i >= _tops_w or j >= _tops_h:
		return 0.0
	var v := _tops[j * _tops_w + i]
	return 0.0 if v == 0 else 0.5 + v * 0.004


## the ground of the wing we are in: [[x0, z0, x1, z1, height at x0, height at x1], …]; the first that holds the place counts
var _heights: Array = []

func ground_at(p: Vector3) -> float:
	if _wing == "":
		return p.y
	var by: Vector3 = _wings[_wing]["at"]
	for g: Array in _heights:
		var x := p.x - by.x
		var z := p.z - by.z
		if x >= g[0] and x <= g[2] and z >= g[1] and z <= g[3]:
			return by.y + lerpf(g[4], g[5], (x - g[0]) / maxf(0.001, g[2] - g[0]))
	return p.y


## a shot in a wing, its places brought to where the wing stands
func _there(s: Dictionary) -> Dictionary:
	var id := String(s.get("wing", ""))
	if id == "" or not _wings.has(id):
		return s
	var by: Vector3 = _wings[id]["at"]
	var o := s.duplicate(true)
	for k: String in ["from", "to", "look", "look2", "look_to", "focus"]:
		if o.has(k) and o[k] is Array and o[k].size() == 3:
			o[k] = [o[k][0] + by.x, o[k][1] + by.y, o[k][2] + by.z]
	var cues: Array = o.get("cues", []).duplicate()
	for c: Dictionary in cues.duplicate():     # and what they do after that
		while c.has("then"):
			c = c["then"]
			cues.append(c)
	for c: Dictionary in cues:
		if c.has("drive") and not c.has("leaves"):
			c["drive"] = (c["drive"] as Array).map(func(w: Array) -> Array: return [w[0], w[1] + by.x, w[2] + by.y, w[3] + by.z, w[4]])
		for h: String in ["l", "r"]:           # a hand told a place in the room, not one before its owner
			if c.get(h) is Dictionary and bool(c[h].get("world", false)):
				c[h] = (c[h] as Dictionary).duplicate()
				c[h]["at"] = [c[h]["at"][0] + by.x, c[h]["at"][1] + by.y, c[h]["at"][2] + by.z]
				c[h]["world"] = true
		for k: String in ["at", "to", "back", "look"]:
			if c.has(k) and c[k] is Array and c[k].size() == 3 and not c.has("grip") and not c.has("hand"):
				c[k] = [c[k][0] + by.x, c[k][1] + by.y, c[k][2] + by.z]
	for k: String in ["focus", "source"]:
		if o.has("fx") and o["fx"].has(k) and o["fx"][k] is Array and o["fx"][k].size() == 3:
			o["fx"][k] = [o["fx"][k][0] + by.x, o["fx"][k][1] + by.y, o["fx"][k][2] + by.z]
	return o


## the shots that can be shown: one in a wing that is not painted yet is left out
func _shown(shots: Array) -> Array:
	var out := []
	for s: Dictionary in shots:
		if String(s.get("wing", "")) == "" or _wings.has(String(s["wing"])):
			out.append(_there(s))
	return out


## what was marked in the splat studio (tools/SplatStudio.gd): windows to cut
## open, holes to cover, things to take away, lights that live
## (they sit with the place's paintings, so SAVE in the Hero Tool takes them to the Drive and git leaves them alone)
static func marks_file(splat: String) -> String:
	return "res://assets/concept/scenes/angles/%s/marks.json" % splat.get_file().trim_suffix(".json").trim_suffix(".bin").trim_suffix(".walk").trim_suffix(".set")


static func marks_of(splat: String) -> Array:
	var f := marks_file(splat)
	if splat == "" or not FileAccess.file_exists(f):
		return []
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(f))
	return d["marks"] if d is Dictionary and d.has("marks") else []


## the paint left out: [[x0, y0, z0, x1, y1, z1], …]: loose bits where somebody
## stands, the glass of the windows, what the studio marked
func recut() -> void:
	var out: Array = ([_spec["outlook"].get("cut", [-400, -60, -400, 400, 90, float(_spec["outlook"].get("past", -5.72))])] if _outlook != null else []) + (_spec.get("clear", []) as Array) + _aside + (_spec.get("beyond", {}).get("panes", []) as Array)
	for q: Node3D in _patches:
		q.queue_free()
	_patches.clear()
	for m: Dictionary in marks:
		if String(m["kind"]) in ["window", "hovering"] and not bool(m.get("built", false)):
			out.append(m["box"])
		elif String(m["kind"]) == "hole":
			var a := Vector3(m["box"][0], m["box"][1], m["box"][2])
			var b := Vector3(m["box"][3], m["box"][4], m["box"][5])
			var mi := MeshInstance3D.new()
			var bx := BoxMesh.new()
			bx.size = b - a
			mi.mesh = bx
			mi.position = (a + b) * 0.5
			var sm := StandardMaterial3D.new()
			sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			var c: Array = m.get("colour", [0.05, 0.035, 0.025])
			sm.albedo_color = Color(c[0], c[1], c[2])
			mi.material_override = sm
			add_child(mi)
			_patches.append(mi)
	if not _place.has_method("fx") or (out.is_empty() and _cuts == 0):
		return
	if out.size() > CUTS:
		push_warning("SplatStage: %d places cut out of the paint, the first %d count. Build the set again to bake them in." % [out.size(), CUTS])
		out.resize(CUTS)
	_cuts = out.size()
	var lo := PackedVector3Array()
	var hi := PackedVector3Array()
	for c: Array in out:
		lo.append(Vector3(c[0], c[1], c[2]))
		hi.append(Vector3(c[3], c[4], c[5]))
	lo.resize(CUTS)
	hi.resize(CUTS)
	_place.call("fx", "clear_low", lo)
	_place.call("fx", "clear_high", hi)
	_place.call("fx", "clears", _cuts)


func relight() -> void:
	var l: Dictionary = (_spec.get("life", {}) as Dictionary).duplicate(true)
	for m: Dictionary in marks:
		if String(m["kind"]) == "light":
			if not l.has("lights"):
				l["lights"] = []
			(l["lights"] as Array).push_front({"at": m["at"], "reach": m.get("size", 1.5), "kind": m.get("light", "lamp"), "much": m.get("much", 0.2), "colour": m.get("colour", [1.0, 0.7, 0.4])})
	if life != null:
		life.call("close")
		life = null
	if l.is_empty():
		return
	life = StageLife.new()
	life.set_meta("loose", _place.get("loose") if _place.get("loose") != null else {})
	add_child(life)
	life.call("open", l, _place.call("set_material") if _place.has_method("set_material") else null, _lamps, false)


static func _grey_room() -> Node3D:
	var room := Node3D.new()
	var tiles := ImageTexture.create_from_image(_checks())
	for k in 2:
		var mi := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(24, 24)
		q.orientation = PlaneMesh.FACE_Y if k == 0 else PlaneMesh.FACE_Z
		mi.mesh = q
		mi.position = Vector3(0, 0, 0) if k == 0 else Vector3(0, 6, -5)
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_texture = tiles
		m.uv1_scale = Vector3(24, 24, 1)
		mi.material_override = m
		room.add_child(mi)
	return room


static func _checks() -> Image:
	var im := Image.create(64, 64, true, Image.FORMAT_RGB8)
	for y in 64:
		for x in 64:
			var on := (x < 32) != (y < 32)
			im.set_pixel(x, y, Color(0.30, 0.31, 0.33) if on else Color(0.34, 0.35, 0.37))
	im.generate_mipmaps()
	return im


## where a figure lies: heroes/hands/ first, then heroes/solid/. John, Frasier and the stranger have their first bodies in git,
## and a pull trips over a changed tracked file, so their newer ones come from the Drive to a folder beside it.
static func figure(model: String) -> String:
	for dir: String in ["hands/", "solid/"]:      # hands/: with the real hands, whole sleeves and a shoulder in its place (tools/figure/hands/put_on.py)
		if ResourceLoader.exists(HEROES + dir + model + ".glb"):
			return HEROES + dir + model + ".glb"
	return HEROES + model + ".glb"


func _bring(id: String, c: Dictionary) -> void:
	var w := {"act": {"do": "stand"}, "at": _v(c["at"]), "yaw": float(c.get("yaw", 0.0)), "aim": null, "aim_now": Vector2.ZERO, "to": null, "speed": 0.0, "model": String(c["model"])}
	var holder := Node3D.new()
	add_child(holder)
	w["node"] = holder
	var path := figure(String(c["model"]))
	if bool(c.get("face", true)):             # a face that moves: Portrait3D keeps it alive, the figure itself stands here
		var p := PORTRAIT.instantiate() as SubViewportContainer
		add_child(p)
		p.visible = false
		(p.get_node("SubViewport") as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
		p.call("load_character", path, String(c.get("mood", "neutral")))
		var fig: Node3D = p.get("_current_character")
		fig.reparent(holder, false)
		if c.has("times"):                      # everybody is brought to one height for their portrait: a child is so much of it
			fig.scale *= float(c["times"])
			fig.position *= float(c["times"])
		for mi: MeshInstance3D in fig.find_children("*", "MeshInstance3D", true, false):
			for i in mi.mesh.get_surface_count():
				var m := mi.get_surface_override_material(i) as ShaderMaterial
				if m == null:
					continue
				if float(m.get_shader_parameter("lift")) > 0.1:
					m.set_shader_parameter("lift", float(c.get("lift", 0.16)))
				m.shader = _over(m.shader)
				m.render_priority = 3
		w["portrait"] = p
		p.process_priority = -1                 # the body moves first, then what it holds goes along in the same picture
		w["body"] = p.get("body")
		w["bones"] = p.get("_bones")
	else:
		var fig := _load_glb(path)
		holder.add_child(fig)
		var sk := fig.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
		var b := BodyPlay.new()
		b.wear(sk, 11.0, String(c["model"]).trim_suffix("_live"))
		b.hold = String(BodyPlay.HOLDS.get(String(c["model"]).trim_suffix("_live"), ""))
		w["body"] = b
		w["bones"] = sk
		for mi: MeshInstance3D in fig.find_children("*", "MeshInstance3D", true, false):
			for i in mi.mesh.get_surface_count():
				var m := mi.get_active_material(i) as BaseMaterial3D
				if m != null:
					m = m.duplicate()
					m.roughness = 1.0
					m.metallic = 0.0
					m.metallic_specular = 0.1
					if c.has("tint"):               # clothes from another day, brought down to the light of this room
						m.albedo_color = Color(c["tint"][0], c["tint"][1], c["tint"][2])
					if c.has("lift"):               # as the ones with a face have it: nobody goes black with their back to the lamps
						m.emission_enabled = true
						m.emission = m.albedo_color * float(c["lift"])
						m.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
						m.emission_texture = m.albedo_texture
					m.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
					m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
					m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_ALWAYS
					m.render_priority = 3
					mi.set_surface_override_material(i, m)
	if not _tops.is_empty() and w["body"] != null:
		(w["body"] as RefCounted).set("tops", top_at)
	holder.position = w["at"]
	holder.rotation.y = w["yaw"]
	var dark := MeshInstance3D.new()            # the dark under the feet: the paint takes no shadow by itself
	var q := QuadMesh.new()
	q.size = Vector2(1.1, 1.1)
	q.orientation = PlaneMesh.FACE_Y
	dark.mesh = q
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(0.5, 0.0)
	g.gradient = Gradient.new()
	g.gradient.set_color(0, Color(0, 0, 0, 0.75))
	g.gradient.set_color(1, Color(0, 0, 0, 0))
	sm.albedo_texture = g
	sm.render_priority = 1
	dark.material_override = sm
	dark.position.y = 0.02
	holder.add_child(dark)
	if c.has("shade"):                          # and the dark under someone who sits, on what they sit on: [x, y, z, wide, long]
		var under := MeshInstance3D.new()
		var uq := QuadMesh.new()
		uq.size = Vector2(c["shade"][3], c["shade"][4])
		uq.orientation = PlaneMesh.FACE_Y
		under.mesh = uq
		under.material_override = sm
		under.position = Vector3(c["shade"][0], c["shade"][1], c["shade"][2])
		holder.add_child(under)
	if c.has("key"):                            # a light that goes with them, high and to one side: the paint takes no light, so only people show it
		var k: Array = c["key"]                  # [strength, r, g, b]
		for side in [1.0, -1.0]:
			if side < 0.0 and not bool(c.get("rim", true)):       # eight lamps reach a figure and no more: a bright set leaves this one out
				continue
			var l := OmniLight3D.new()
			l.light_color = Color(k[1], k[2], k[3]) if side > 0.0 else Color(0.80, 0.84, 1.0)
			l.light_energy = float(k[0]) * (1.0 if side > 0.0 else 0.17)
			l.omni_range = 2.6
			l.position = Vector3(0.75 * side, 2.05, 1.05 if side > 0.0 else -0.7)
			holder.add_child(l)
	if c.has("bounce"):                         # light thrown back up by a counter or a table: [strength, r, g, b, height, how far before them]
		var k: Array = c["bounce"]
		var l := OmniLight3D.new()
		l.light_color = Color(k[1], k[2], k[3])
		l.light_energy = float(k[0])
		l.omni_range = 1.7
		l.position = Vector3(0, float(k[4]), float(k[5]))
		holder.add_child(l)
	if w["bones"] != null and Fingers.real(w["bones"]) and not OS.has_environment("MM_OLD_ARMS"):
		_measure_of(w)
		var arms := HandPlay.new(w["body"], w["bones"], holder)      # whole hands move the way a recorded person's did
		if not _tops.is_empty():
			arms.tops = func(p: Vector3) -> float: return top_at(holder.global_transform * p) - holder.global_position.y if top_at(holder.global_transform * p) > 0.0 else -9.0
		w["arms"] = arms
	w["own"] = 0
	w["layer"] = 1 << (_who.size() + (1 if _who.size() < 2 else 2))      # its own layer, so the lamps can be dealt out person by person; the fourth is RealPlace.MIRROR_LAYER's, which the camera doesn't see
	for each: Node in holder.find_children("*", "GeometryInstance3D", true, false):
		(each as GeometryInstance3D).layers = int(w["layer"])
		(each as GeometryInstance3D).lod_bias = 100.0      # never the simplified face: it closes the lips with a stretched skin
	for each: Node in holder.find_children("*", "OmniLight3D", true, false):
		(each as OmniLight3D).light_cull_mask = int(w["layer"])
		w["own"] = int(w.get("own", 0)) + 1
	if w.get("body") != null:
		(w["body"] as RefCounted).set("give", float(c.get("give", 0.0)))
	_who[id] = w
	holder.visible = bool(c.get("here", true))


static var _drawn_late: Dictionary = {}

## the same skin, drawn after the brush has gone over the place
static func _over(sh: Shader) -> Shader:
	if not _drawn_late.has(sh):
		var late := Shader.new()
		var code := sh.code
		var at := code.find("void fragment()")
		at = code.find("{", at) + 1
		late.code = (code.substr(0, at) + "\n\tALPHA = 1.0;" + code.substr(at)).replace("render_mode ", "render_mode depth_draw_always, ")
		_drawn_late[sh] = late
	return _drawn_late[sh]


static func _load_glb(path: String) -> Node3D:
	if ResourceLoader.exists(path):
		return (load(path) as PackedScene).instantiate() as Node3D
	var st := GLTFState.new()
	var doc := GLTFDocument.new()
	doc.append_from_file(ProjectSettings.globalize_path(path), st)
	return doc.generate_scene(st) as Node3D


func here(id: String, yes: bool) -> void:
	(_who[id]["node"] as Node3D).visible = yes


## the sound of a room full of people comes up as the room does, and goes with it
func _breathe(delta: float) -> void:
	var a: Dictionary = {} if _wing == "" else _wings[_wing].get("air", {})
	if a.is_empty() and not _air.playing:
		return
	if not a.is_empty() and (_air.stream == null or _air.stream.resource_path != String(a["file"])) and ResourceLoader.exists(String(a["file"])):
		_air.stream = load(String(a["file"]))
		if _air.stream is AudioStreamOggVorbis:
			(_air.stream as AudioStreamOggVorbis).loop = true
		_air.volume_db = -60.0
	if _air.stream == null:
		return
	if not a.is_empty() and not _air.playing:
		_air.play(fposmod(_clock * 7.3, 30.0))
	_air.volume_linear = move_toward(_air.volume_linear, 0.0 if a.is_empty() else db_to_linear(float(a.get("db", -24.0))), delta * 0.12)
	if a.is_empty() and _air.volume_linear <= 0.0:
		_air.stop()


## what somebody does until told otherwise: stand, wipe, lean, sit, walk, hold; "at" and "yaw" put them there at once
func act(id: String, a: Dictionary) -> void:
	var w: Dictionary = _who[id]
	var b: RefCounted = w["body"]
	if a.has("do"):
		w.erase("back")
	if a.has("do") or a.has("at") or a.has("here"):
		w.erase("rides")
	if a.has("rides"):                      # {"rides": "van"}: they sit in something that drives; "at" says where, as it stands at the start of its way
		w["rides"] = {"in": String(a["rides"])}
	if a.has("back"):                       # {"back": [x, y, z]}: into a chair that stands behind them, or out of it: the hips go there while `rise` lasts and the feet stay
		w["back"] = {"from": (w["node"] as Node3D).position, "to": _v(a["back"]), "t": 0.0, "over": maxf(float(a.get("rise", 1.5)), 0.2)}
	if a.has("at") and float(a.get("at_s", 0.0)) > 0.05 and not bool(a.get("now", false)) and _v(a["at"]).distance_to(w["at"]) < 0.1:
		a = a.duplicate()                       # in the middle of a shot, where they are already: they move there, nobody is put there
		a.erase("at")
	if a.has("at") or bool(a.get("now", false)):
		w["settle"] = 4                         # in a new place nobody is still turning toward the last thing
	if a.has("at"):
		w["at"] = _v(a["at"])
		w["to"] = null
		(w["node"] as Node3D).position = w["at"]
		b.call("land")
	if a.has("yaw"):
		w["yaw"] = float(a["yaw"])
		if a.has("at"):
			(w["node"] as Node3D).rotation.y = w["yaw"]
	if a.has("look"):
		w["aim"] = a["look"]
	if a.has("mood") and w.has("portrait"):
		(w["portrait"] as Node).call("set_expression", String(a["mood"]))
	if a.has("here"):
		here(id, bool(a["here"]))
	if not a.has("do"):
		return
	var was_on: Vector3 = w.get("went", Vector3.ZERO) if w["to"] != null and not a.has("at") and not bool(a.get("now", false)) else Vector3.ZERO
	var was_to: Variant = w["to"]
	w["went"] = Vector3.ZERO
	w.erase("coast")
	w["act"] = a
	b.set("seat", -1.0)
	b.set("pedals", -1.0)
	b.set("heavy", float(a.get("heavy", 1.0)))
	b.set("bed", -1.0)
	b.set("pace", 0.0)
	b.set("rise", 0.0 if String(a.get("do", "")) == "lie" else float(a.get("rise", 0.0)))
	b.set("heave_by", float(a.get("heave", 0.42)))
	b.set("lean", Vector2(float(a.get("side", 0.0)), float(a.get("lean", 0.0))))      # whoever reaches down bends to it
	b.set("turn", 0.0)
	b.set("nod", 0.0)
	for h: String in ["l", "r"]:              # a hand that is told where to go next goes there from where it is; only a free one lets go
		if not a.has(h) and (not w.has("arms") or ((w["arms"] as RefCounted).get("_s") as Dictionary)[h].is_empty()):
			b.call("hand", h, {})
	w["to"] = null
	match String(a["do"]):
		"walk":
			w["to"] = _v(a["to"])
			w["speed"] = float(a.get("speed", 1.05))
			if was_on.length() > 0.05:            # told to go somewhere else while under way: nobody changes pace from one moment to the next
				w["from_way"] = was_on
				w["bend"] = 0.0
				b.set("pace", was_on.length())
			elif bool(a.get("eases", false)):       # from standing: the first step is a slow one
				w["from_way"] = Vector3.ZERO
				w["bend"] = 0.0
		"sit":
			b.set("seat", float(a.get("seat", 0.77)))
			b.set("cross", float(a.get("cross", 0.0)))
			b.set("pedals", float(a.get("pedals", -1.0)))
			for k: String in ["knees", "feet_out", "feet_up"]:
				if a.has(k):
					b.set(k, float(a[k]))
			b.set("lean", Vector2(float(a.get("side", 0.0)), float(a.get("lean", 0.0))))
			b.set("nod", float(a.get("nod", 0.0)))
		"lie":                                   # in bed: "top" the mattress, "rise" 0 on the back .. 1 sitting up, "up" what the pillows lift; "at" is where the hips are
			b.set("bed", float(a.get("top", 0.55)))
			b.set("sat_up", float(a.get("rise", 0.0)))
			b.set("prop_up", float(a.get("up", 0.12)))
			for mi: Node in (w["node"] as Node3D).find_children("*", "GeometryInstance3D", true, false):      # they were measured standing: lying down they would be taken for out of the picture
				(mi as GeometryInstance3D).extra_cull_margin = 2.0
			b.set("lean", Vector2(float(a.get("side", 0.0)), float(a.get("lean", 0.0))))
			b.set("turn", float(a.get("turn", 0.0)))
			b.set("nod", float(a.get("nod", 0.0)))
	if w["to"] == null and was_on.length() > 0.3 and was_to is Vector3:      # stopped in the middle of a step: that step is finished first
		var left_ := (was_to as Vector3) - (w["node"] as Node3D).position
		left_.y = 0.0
		var over_ := clampf(left_.length(), was_on.length() * 0.12, was_on.length() * 0.28)
		w["coast"] = {"v": was_on, "t": 0.0, "over": 2.0 * over_ / was_on.length()}
		b.set("pace", was_on.length())
	if bool(a.get("now", false)) or a.has("at"):      # put there, so already so when the shot begins
		_measure(id)
		if w["to"] != null:                     # already on the way: in the middle of a step
			b.set("pace", w["speed"])
		var t0 := Time.get_ticks_usec()
		for i in 36:                            # few and long: this is one frame of the game
			_hands(id)
			b.call("step", 1.0 / 8.0)
		if OS.has_environment("MM_TIMES"):
			print("[stage] %s put in place in %.1f ms" % [id, (Time.get_ticks_usec() - t0) / 1000.0])


func say(line: String, part := {}) -> void:
	var src := VOICE + line + ("" if line.get_extension() == "ogg" else ".mp3")
	if not ResourceLoader.exists("res://" + src) and ResourceLoader.exists("res://" + VOICE + line + ".ogg"):      # some takes are kept as ogg
		src = VOICE + line + ".ogg"
	_track = LipSync.track(src)
	_said = float(part.get("from", 0.0))
	_said_to = float(part.get("to", 0.0))
	_ear = Callable()
	_voice.stream = load("res://" + src)
	if _voice.stream == null:                  # that line was never recorded
		_track = {}
		return
	if not _track.has("len"):
		_track = {"len": _voice.stream.get_length()}
	_voice.play(_said)
	_speaker = String(_track.get("who", "")).to_lower().split(" ")[0]


## somebody else plays the line; `at` answers how far into it the voice is
func hear(track: Dictionary, who: String, at: Callable) -> void:
	_track = track
	_ear = at
	_said = 0.0
	_speaker = who.to_lower().split(" ")[0]


## `held` (2027-01-01): the picture is up before its line is: the camera drifts, people stand and breathe, and nothing
## that is timed by the words begins. Whoever would be walking stands where they start from.
var held := false
var _owed: Array = []

func go_on() -> void:
	if not held:
		return
	held = false
	for c: Dictionary in _owed:
		_do(c, false)
	_owed.clear()


func _waiting_for(shots: Array) -> Array:
	_owed.clear()
	if not held or shots.is_empty():
		return shots
	var out := shots.duplicate()
	var s: Dictionary = (out[0] as Dictionary).duplicate()
	var cues := []
	for c: Dictionary in s.get("cues", []):
		if c.has("who") and String(c.get("do", "")) == "walk" and float(c.get("at_s", 0.0)) <= 0.0:
			var stands := c.duplicate()
			for k: String in ["to", "speed", "then"]:
				stands.erase(k)
			stands["do"] = "stand"
			cues.append(stands)
			var goes := c.duplicate()
			for k: String in ["at", "now", "here", "yaw"]:
				goes.erase(k)
			goes["eases"] = true
			_owed.append(goes)
		else:
			cues.append(c)
	s["cues"] = cues
	out[0] = s
	return out


func run(shots: Array) -> void:
	for c: Dictionary in _owed:                 # a picture that never got its line
		_do(c, true)
	for c: Dictionary in _cues:                 # whoever had something to do yet has done it
		_do(c, true)
	_cues.clear()
	for s: Dictionary in _reel:
		for c: Dictionary in s.get("cues", []):
			_do(c, true)
	_reel = _waiting_for(_shown(shots))
	_arrive({} if _reel.is_empty() else _reel[0])
	_next()


func running() -> bool:
	return not _reel.is_empty() or _shot_t < float(_shot.get("t", 0.0))


func leap(all: Array) -> void:
	var shots := _shown(all)
	_late = true
	for s: Dictionary in shots:
		for c: Dictionary in s.get("cues", []):
			_do(c, true)
		if city != null and s.has("city"):       # what was up on the model city by then is up
			city.call("passed", s["city"])
	_late = false
	if _day != null:
		for s: Dictionary in shots:
			if s.has("day"):
				_day.call("be", float(s["day"][-1]))
	if not shots.is_empty():
		_left_at = shots[-1]


## where a leap ended is only set up once somebody looks: passing through a chapter would read every painted room of it
var _left_at := {}

func _arrive(next := {}) -> void:
	if _left_at.is_empty():
		return
	var s := _left_at
	_left_at = {}
	if not next.is_empty() and String(next.get("id", "")) != String(s.get("id", "-")):
		return
	_late = true
	shot(s)
	_late = false
	if _day != null and s.has("day"):
		_day.call("be", float(s["day"][-1]))


func _next() -> void:
	if _reel.is_empty():
		return
	var s: Dictionary = _reel.pop_front()
	_cues = (s.get("cues", []) as Array).duplicate()
	_cues.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a.get("at_s", 0.0)) < float(b.get("at_s", 0.0)))
	_shot_t = 0.0
	_due()
	_settle()
	shot(s)


func _due() -> void:
	while not _cues.is_empty() and float(_cues[0].get("at_s", 0.0)) <= _shot_t:
		_do(_cues.pop_front(), false)


static var told := {}                         ## what the reader has chosen so far (the chapter's flags, GameEngine.gd)


func _do(c: Dictionary, late: bool) -> void:
	if c.has("if") and not bool(told.get(String(c["if"]), false)):      # {"if": flag, …}: only for a reader who did that
		return
	if c.has("who"):
		act(String(c["who"]), c)
		if late and c.has("to"):
			act(String(c["who"]), {"at": c["to"]})
			if c.has("then"):
				act(String(c["who"]), c["then"])
	if c.has("prop"):
		_prop(String(c["prop"]), c)
	var dish := String(c.get("in", _wing))          # a cue at the very start of a shot comes before its wing does: "in" says which
	if c.has("develop") and c.has("prop") and _props.has(String(c["prop"])):      # the same on a real sheet in the set's tray
		_come = [_props[String(c["prop"])], float(c["develop"][0]), float(c["develop"][1]), maxf(float(c["develop"][2]), 0.01), 1.0 if late else 0.0]
		_come[0].set("come", _come[2] if late else _come[1])
	elif c.has("develop") and _wings.has(dish) and _wings[dish]["place"] is ReliefSet:      # [from, to, seconds]: a print comes up in its tray
		_come = [_wings[dish]["place"], float(c["develop"][0]), float(c["develop"][1]), maxf(float(c["develop"][2]), 0.01), 0.0]
		_wings[dish]["place"].set("come", float(c["develop"][1]) if late else float(c["develop"][0]))
	if c.has("beam") and not late and _wing != "" and _wings[_wing]["life"] != null:      # headlights go by outside, in so many seconds
		_wings[_wing]["life"].call("pass_by", float(c["beam"]))
	if late or quiet:
		return
	if c.has("say"):
		say(String(c["say"]))
	if c.has("lamp"):                          # {"lamp": 0, "level": 0, "over": 0.1}: somebody turns it off
		var i := int(c["lamp"])
		if i < _lit.size():
			var over := float(c.get("over", 0.0))
			_lit[i] = [float(c["level"]) if over <= 0.0 else _lit[i][0], float(c["level"]), 0.0 if over <= 0.0 else absf(float(c["level"]) - float(_lit[i][0])) / over]
			_turn_up()
		return
	if c.has("sfx"):                           # one of the game's own small sounds (SFXBank): {"sfx": "vn_car_door", "level": 0.5}
		SFXBank.play(String(c["sfx"]), float(c.get("level", 0.6)))
	if c.has("sound") and ResourceLoader.exists(String(c["sound"])):
		_noise.stream = load(String(c["sound"]))
		_noise.volume_db = float(c.get("db", -8.0))
		_noise.play()


## a thing in the scene: {"prop": "phone", "hand": ["frasier", "r"], "off": [..], "tip": [deg..]}, {"prop": "cup", "at": [..], "yaw": ..} or {"prop": "cup", "gone": true}
func _prop(id: String, c: Dictionary) -> void:
	if id == "imp":
		_imp(c)
		return
	if c.has("swing"):                         # a painted door: {"prop": "door", "swing": 78, "over": 1.2}; "over" 0 is at once
		var d: Dictionary = _doors.get(id, {"now": 0.0})
		_doors[id] = {"now": float(c["swing"]) if float(c.get("over", 0.0)) <= 0.0 or _late else float(d["now"]), "from": float(d["now"]), "to": float(c["swing"]), "over": 0.0 if _late else float(c.get("over", 0.0)), "t": 0.0}
		_hang(0.0)
		return
	if c.has("leaves"):                        # a painted thing that can go (PaintedSet.thing), as its wing has it: ways are counted from where it was painted
		_leaves(id, c)
		return
	if c.has("painted"):
		_painted_in[id] = bool(c["painted"])
		_lay_out()
		return
	if c.has("stop") and _props.has(id) and _props[id].has_method("stop"):      # a pour: no more leaves the neck, and the last of it still comes down
		_props[id].call("stop")
		return
	if id == "rosary" and _props.has(id) and c.has("slip"):
		_props[id].call("slip", float(c["slip"]))
		return
	if id == "page" and _props.has(id) and c.has("write"):
		_props[id].call("write", c["write"])
		return
	var was: Variant = null
	if _props.has(id):
		was = (_props[id] as Node3D).global_transform
		(_props[id] as Node3D).queue_free()
		_props.erase(id)
	if bool(c.get("gone", false)):
		return
	var takes: Dictionary = c.get("held", {})
	if takes.has("as"):                        # the same glass, emptier, or the same telephone, lit: what that hand held in that very way is no longer there
		for other: String in _props.keys():
			var has: Dictionary = (_props[other] as Node3D).get_meta("held", {})
			if other != id and has.get("by") == takes.get("by") and has.get("side", "r") == takes.get("side", "r") and has.get("as") == takes["as"]:
				(_props[other] as Node3D).queue_free()
				_props.erase(other)
	if c.has("from") and c.has("into"):        # {"prop": "pour", "from": "decanter_open", "lip": [x, y, z], "wide": m, "into": "tumbler_empty", "levels": [from, to], "secs": s}: out of one thing into another (Pour.gd)
		if not _props.has(String(c["from"])) or not _props.has(String(c["into"])):
			return
		var lip := Node3D.new()
		lip.position = _v(c.get("lip", [0, 0, 0]))
		(_props[String(c["from"])] as Node3D).add_child(lip)
		var runs: Node3D = preload("res://scripts/vn/Pour.gd").new()
		runs.set("mouth", lip)
		runs.set("ring", float(c.get("wide", 0.0)))
		runs.set("glass", _props[String(c["into"])])
		runs.set("levels", Vector2(c["levels"][0], c["levels"][1]))
		runs.set("secs", float(c.get("secs", 2.0)))
		runs.set("rim", float(c.get("rim", 0.030)))
		runs.set("thick", float(c.get("thick", 0.0042)))
		runs.set("tone", Color(1.45, 0.72, 0.22))
		runs.set("body", 0.72)
		runs.set("soaks", false)
		add_child(runs)
		_props[id] = runs
		return
	if id == "rosary":                         # what hangs from her hand (StageRosary.gd)
		var ros: Node3D = StageRosary.new()
		add_child(ros)
		_props[id] = ros
		ros.call_deferred("hang", _who[String(c["on"])]["bones"], c)
		return
	if id == "passer":                         # somebody behind a frosted pane (StagePasser.gd)
		var by: Node3D = StagePasser.new()
		add_child(by)
		_props[id] = by
		by.call("open", c)
		return
	var p: Node3D = StagePage.new() if id == "page" else StagePrint.new() if id.get_slice("#", 0) == "print_coming" else (StageProps.slab(c) if id.begins_with("slab") else StageProps.make(id.get_slice("#", 0)))
	if id.get_slice("#", 0) == "print_coming" and c.has("bath"):  # [wide, deep, x, y, z]: the liquid it lies in (StagePrint.gd)
		p.call("bath", Vector2(c["bath"][0], c["bath"][1]), Vector3(c["bath"][2], c["bath"][3], c["bath"][4]))
	if id == "page":                           # somebody's notebook, the writing on it coming as they write
		p.call("open", c)
	if c.has("grip"):                          # goes where that hand goes, but keeps facing the way it is told, in the figure's own space
		(_who[String(c["grip"][0])]["node"] as Node3D).add_child(p)
		p.set_meta("grip", c["grip"])
		p.set_meta("off", _v(c.get("off", [0, 0, 0])))
		_props[id] = p
	elif c.has("held"):
		(_who[String(c["held"]["by"])]["node"] as Node3D).add_child(p)
		p.set_meta("held", c["held"])
		if p.has_node("stands"):                 # in a hand it throws no shadow on a table
			(p.get_node("stands") as Node3D).hide()
		_props[id] = p
	elif c.has("hand"):
		var sk: Skeleton3D = _who[String(c["hand"][0])]["bones"]
		var grip := BoneAttachment3D.new()
		sk.add_child(grip)
		grip.bone_name = "hand_" + String(c["hand"][1])
		grip.add_child(p)
		_props[id] = grip
	else:
		add_child(p)
		_props[id] = p
	p.position = _v(c.get("off", c.get("at", [0, 0, 0])))
	if c.has("drive"):                         # goes its way by itself: [[seconds, x, y, z, yaw°], …]
		p.set_meta("drive", c["drive"])
		p.set_meta("went", 999.0 if _late else 0.0)
	if c.has("size") and not c["size"] is Array:      # a painting whose room is larger than life
		p.scale = Vector3.ONE * float(c["size"])
	var tip := _v(c.get("tip", [0, 0, 0])) * (PI / 180.0)
	p.rotation = Vector3(tip.x, tip.y + deg_to_rad(float(c.get("yaw", 0.0))), tip.z)
	_carry(p)                                  # in the hand from its first picture
	if c.has("slide") and was != null and c.has("held") and not _late:
		p.set_meta("joins", [was, maxf(float(c["slide"]), 0.01), 0.0])
		_carry(p)
	if c.has("slide") and was != null and _props[id] == p and p.get_parent() == self and not _late:      # let go of: it settles from where the hand had it, in so many seconds
		p.set_meta("settles", [was, p.transform, maxf(float(c["slide"]), 0.01), 0.0])
		p.transform = was


## the Demon on the phone (StageImp.gd): it stays where the phone is, through hands and tables, until it is told to go
func _imp(c: Dictionary) -> void:
	if bool(c.get("go", false)):
		if _props.has("imp"):
			_props["imp"].set("going", true)
		return
	if bool(c.get("gone", false)):
		if _props.has("imp"):
			(_props["imp"] as Node3D).queue_free()
			_props.erase("imp")
		return
	if not _props.has("imp"):
		var i: Node3D = StageImp.new()
		add_child(i)
		_props["imp"] = i
		if bool(c.get("already", false)):
			i.set("here", 1.0)
	_props["imp"].set("going", false)
	_props["imp"].set_meta("on", String(c.get("on", "phone")))
	_props["imp"].set_meta("to", String(c.get("to", "frasier")))


func _live(p: Node3D, delta: float) -> void:
	if bool(p.get("going")) and float(p.get("here")) <= 0.0:
		_props.erase("imp")
		p.queue_free()
		return
	var on: Node3D = _props.get(String(p.get_meta("on")))
	if on == null:                                # its phone went away: so does it
		p.set("going", true)
		on = p.get_meta("last") if p.has_meta("last") and is_instance_valid(p.get_meta("last")) else null
	if on == null:
		p.visible = false
		return
	var said := _said < float(_track.get("len", 0.0)) and String(_track.get("who", "")).to_lower().contains("demon")
	p.set("speaks", said)
	p.set("mouth", LipSync.sample(_track, _said) if said and _track.has("curves") else {})
	var to := String(p.get_meta("to"))
	p.call("live", delta, on.global_transform.orthonormalized(), face_of(to) if _who.has(to) else camera.global_position, camera.global_position)


## THE CAMERA STAYS (draft 2). Andy, 2026-12-24: "cuts between shots feel bad."
## Draft 1 set up a new camera for nearly every line, many of them a few
## degrees from the last. Now a shot can carry an "id": the same id again on
## the next line is the same camera, still running; an id seen earlier in the
## scene is picked up where it was left, as a cutter goes back to a take.
## "over" is how long the whole drift of such a camera lasts (its "t" only says
## when the next shot of the same line comes). "glide": seconds for the camera
## to travel there from where it is, instead of a cut.
var _cam_t := 0.0
var _left := {}                              # id → how far into its drift
var _cut := true                             # this frame begins a new picture
var _ride := {}                              # a glide under way

## A new picture is about to be drawn: whoever shows the stage lets the old one
## go over so many seconds (StageView.gd). Andy, 2026-12-24: "Cuts still seem
## harsh and there seems to be some jerkiness to them." A shot's "mix" says how
## long; 0 is a hard cut, for when a blow should land.
signal cut_to(over: float)
var _come: Array = []                        # a print that is coming up: [place, from, to, seconds, how far]
const MIX := 0.42
var _ease_in := 1.0                          # after a cut the camera gathers its speed

static func _pops(s: Dictionary) -> bool:
	for c: Dictionary in s.get("cues", []):
		if float(c.get("at_s", 0.0)) < 0.05 and (bool(c.get("now", false)) or c.has("prop")):
			return true
	return false


func shot(s: Dictionary) -> void:
	var was := String(_shot.get("id", ""))
	var id := String(s.get("id", ""))
	if was != "":
		_left[was] = _cam_t
	var goes_on := id != "" and id == was
	if not goes_on:
		_cam_t = float(_left.get(id, 0.0)) if id != "" else 0.0
		_ride = {}
		if s.has("glide") and not _shot.is_empty():
			_ride = {"at": camera.transform, "fov": camera.fov, "t": 0.0, "over": float(s["glide"])}
		_cut = true
		_ease_in = 0.0
		if _ride.is_empty() and not _shot.is_empty():
			cut_to.emit(float(s.get("mix", MIX)))
	elif _pops(s):                              # the same picture, but a thing in it changes at once
		cut_to.emit(float(s.get("mix", MIX)))
	_shot = s
	_shot_t = 0.0
	_to_wing(String(s.get("wing", "")))
	var late_: Dictionary = _wings[_wing]["real"] if _wing != "" and _wings.has(_wing) and _wings[_wing].has("real") and (_wings[_wing]["real"] as Dictionary).has("night") else {}
	for q: Variant in _props.values():          # a car takes the air it stands in
		if (q as Node).has_method("air"):
			(q as Node).call("air", late_)
	if (s.get("clear", []) as Array) != _aside:       # what is lifted out of this shot's way: a screen the camera looks through from behind
		_aside = s.get("clear", [])
		recut()
	for t: Node in find_children("things", "MeshInstance3D", true, false):      # and what is in somebody's hand is not on its shelf as well: "taken": [x0, y0, z0, x1, y1, z1]
		var gone: Array = s.get("taken", [0, 0, 0, 0, 0, 0])
		var how: ShaderMaterial = (t as MeshInstance3D).material_override
		how.set_shader_parameter("taken_from", Vector3(gone[0], gone[1], gone[2]))
		how.set_shader_parameter("taken_to", Vector3(gone[3], gone[4], gone[5]))
	if _day != null and s.has("day"):
		_day.call("go", s["day"], float(s.get("day_s", s.get("t", s.get("over", 8.0)))))
	if life != null:
		life.set("level", float(s.get("life", 1.0)))
	if city != null:
		city.call("heed", s, _late, _v(s["from"]), _v(s.get("to", s["from"])), _point(s["look"]), s["look"] is String or (s["look"] as Array)[0] is String)
	_aim_camera()


func face_of(id: String) -> Vector3:
	var sk: Skeleton3D = _who[id]["bones"]
	return sk.global_transform * (sk.get_bone_global_pose(sk.find_bone("head")) * Vector3(0, 0.07, 0.06))


## a figure takes eight lamps at most. Past that the renderer drops some as it
## likes, and not the same ones for the face as for the neck: a seam. So each
## person gets the few of the room that light them most, with room left for
## their own and for a phone held near.
const LAMPS := 7

## a body far off is drawn with fewer corners; near by never, for the simplified face closes its lips with a stretched skin
func _far_bodies() -> void:
	if not bool(_spec.get("light_bodies", false)):      # a set asks for it; the others keep every corner
		return
	for id: String in _who:
		var w: Dictionary = _who[id]
		var far := camera.position.distance_to((w["node"] as Node3D).position) * tan(deg_to_rad(camera.fov * 0.5)) > 2.2      # smaller than a third of the picture's height
		if w.has("far") and bool(w["far"]) == far:
			continue
		w["far"] = far
		for each: Node in (w["node"] as Node3D).find_children("*", "GeometryInstance3D", true, false):
			(each as GeometryInstance3D).lod_bias = 2.0 if far else (1.5 if String(each.name).begins_with("Body") else 100.0)      # clothes and hair: what changes is smaller than a dot


func _deal_lamps() -> void:
	var masks: Array[int] = []
	masks.resize(_lamps.size())
	masks.fill(1)                                  # things without a figure's layer (a cup on the counter) take what comes
	for id: String in _who:
		var at: Vector3 = (_who[id]["node"] as Node3D).position + Vector3(0, 1.3, 0)
		var by: Array = []
		for i in _lamps.size():
			var far := _lamps[i].position.distance_to(at) / _lamps[i].omni_range
			by.append([_lamps[i].light_energy * maxf(0.0, 1.0 - far * far * far * far) / (0.05 + far), i])
		by.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
		for k in mini(LAMPS - int(_who[id]["own"]), by.size()):
			masks[int(by[k][1])] |= int(_who[id]["layer"])
	for i in _lamps.size():
		_lamps[i].light_cull_mask = masks[i]


## where people stand in this shot's frame, in the text column's words (left,
## center, right), so the words can take the free side. Seen late in
## the move, where it rests; somebody small in the distance doesn't count.
func slots() -> Array:
	var out: Array = []
	if _shot.is_empty():
		return out
	if _shot.has("words"):                       # the shot says where its words go: "left" or "right"
		return ["right" if String(_shot["words"]) == "left" else "left"]
	# where the camera will be a few seconds into the line
	var on := clampf((_cam_t + 4.0) / float(_shot.get("over", _shot.get("t", 12.0))), 0.0, 1.0) if _shot.has("over") else 0.75
	var from := _v(_shot["from"]).lerp(_v(_shot.get("to", _shot["from"])), on)
	var look := _point(_shot["look"])
	if _shot.has("look_to"):
		look = look.lerp(_point(_shot["look_to"]), on)
	if from.distance_to(look) < 0.01:
		return out
	var eye := Transform3D(Basis.looking_at(look - from), from)
	var fov: Array = _shot.get("fov", [40.0, 40.0])
	var tall := tan(deg_to_rad(lerpf(float(fov[0]), float(fov[1]), on) * 0.5))
	var win := get_viewport().get_visible_rect().size if is_inside_tree() else Vector2(16, 9)
	for id: String in _who:
		var n: Node3D = _who[id]["node"]
		if not n.visible:
			continue
		var p := eye.affine_inverse() * (n.position + Vector3(0, 1.45 if _who[id]["bones"] == null else clampf(face_of(id).y - n.global_position.y, 0.9, 1.8), 0))
		if p.z > -0.2 or 0.23 / (-p.z * tall * 2.0) < 0.07:
			continue
		var x := 0.5 + p.x / (-p.z * tall * 2.0 * win.x / win.y)
		var y := 0.5 - p.y / (-p.z * tall * 2.0)
		if x < -0.05 or x > 1.05 or y > 1.0 or y < -0.6:
			continue
		var s := "left" if x < 0.42 else ("right" if x > 0.58 else "center")
		if not out.has(s):
			out.append(s)
	# what somebody holds up to be seen counts too, and what the shot says to keep clear (Andy, 2026-12-24, his picture of the words over the phone)
	for id: String in ["phone", "imp", "riverboat", "iron"]:
		if not _props.has(id) or not (_props[id].has_meta("held") or id == "imp"):
			continue
		var p := eye.affine_inverse() * (_props[id] as Node3D).global_position
		if p.z > -0.1:
			continue
		var x := 0.5 + p.x / (-p.z * tall * 2.0 * win.x / win.y)
		var y := 0.5 - p.y / (-p.z * tall * 2.0)
		var s := "left" if x < 0.47 else ("right" if x > 0.53 else "center")
		if x > 0.0 and x < 1.0 and y > 0.35 and y < 1.0 and not out.has(s):
			out.append(s)
	for s: String in _shot.get("keep", []):
		if not out.has(s):
			out.append(s)
	return out


## how the portraits' drawn look should lie on the people now: the settings of whoever is nearest, and how tall their face is on the screen
func drawn() -> Dictionary:
	var best := {"tall": 0.0, "small": 9.0, "look": {}}
	for id: String in _who:
		var w: Dictionary = _who[id]
		if not (w["node"] as Node3D).visible:
			continue
		var at := face_of(id)
		var far := -(camera.global_transform.affine_inverse() * at).z
		if far < 0.1:
			continue
		var tall := 0.24 / (2.0 * far * tan(deg_to_rad(camera.fov * 0.5)))
		var on := camera.unproject_position(at) / camera.get_viewport().get_visible_rect().size.max(Vector2.ONE) - Vector2(0.5, 0.5)
		if absf(on.x) > 0.6 or absf(on.y) > 0.5 + tall * 0.6:      # a head below the picture, right at the lens, once set the brush for everybody in it
			continue
		if tall > float(best["tall"]):
			best["tall"] = tall
			best["look"] = w["portrait"].get("_look_now") if w.has("portrait") else {}
		if tall > 0.05:
			best["small"] = minf(float(best["small"]), tall)
	return best


## a hitch (a voice being read from the disk) slows everybody for a moment; it never makes them jump
var most_step := 0.05

func _process(real: float) -> void:
	var delta := minf(real, most_step)
	_clock += delta
	_said = float(_ear.call()) if _ear.is_valid() else _said + real
	if _said_to > 0.0 and _said >= _said_to and not _ear.is_valid() and _voice.playing:
		_voice.stop()
	_arrive()
	_people(delta)
	if _covers != null and _who.has(String(_spec["covers"]["on"])):
		var w: Dictionary = _who[String(_spec["covers"]["on"])]
		_covers.call("follow", w["bones"], w["body"], String((w["act"] as Dictionary).get("do", "")) == "lie")
	if _day != null:
		_day.call("tick", delta)
	for l: Array in _lit:
		if l[0] != l[1]:
			l[0] = move_toward(float(l[0]), float(l[1]), float(l[2]) * delta)
			_turn_up()
	for p: Node3D in _props.values():
		if p.has_meta("joins"):
			var j: Array = p.get_meta("joins")
			j[2] = float(j[2]) + delta / float(j[1])
			if j[2] >= 1.0:
				p.remove_meta("joins")
		_carry(p)
		if p.has_meta("drive"):
			_drive(p, delta)
		if p.has_meta("settles"):
			var z: Array = p.get_meta("settles")
			z[3] = minf(float(z[3]) + delta / float(z[2]), 1.0)
			p.transform = (z[0] as Transform3D).interpolate_with(z[1], smoothstep(0.0, 1.0, float(z[3])))
			if z[3] >= 1.0:
				p.remove_meta("settles")
		if p.has_method("tick"):
			p.call("tick", delta)
	for p: Node3D in _going:
		_drive(p, delta)
	for w: Dictionary in _who.values():
		if w.has("rides") and _props.has(w["rides"]["in"]):
			_go_along(w, _props[w["rides"]["in"]])
	if not _come.is_empty() and is_instance_valid(_come[0]):
		_come[4] = minf(float(_come[4]) + delta / float(_come[3]), 1.0)
		_come[0].set("come", lerpf(_come[1], _come[2], _come[4]))
	if _props.has("imp"):
		_live(_props["imp"], delta)
	if _wing != "" and (_wings[_wing]["place"] is PaintedSet or _wings[_wing]["place"] is ReliefSet):
		_wings[_wing]["place"].set("clock", _clock)
		if _wings[_wing]["place"].has_meta("stir"):
			_wings[_wing]["place"].get_meta("stir").call("tick", _clock, camera)
	if _wing != "" and _wings[_wing].has("shown"):
		var w: Dictionary = _wings[_wing]
		(w["shown"] as PaintedRoom).clock = _clock
		for i in w["by"].size():                   # the light on people drops with the lamp it comes from
			if int(w["by"][i]) >= 0:
				(w["lamps"][i] as OmniLight3D).light_energy = float((w["lamps"][i] as OmniLight3D).get_meta("much")) * (1.0 + 1.3 * PaintedRoom.wavers(w["shades"][w["by"][i]]["kind"], w["by"][i], _clock))
	_hang(delta)
	_breathe(delta)
	_deal_lamps()
	_far_bodies()
	if _wing != "" and _wings[_wing]["place"] is RealPlace:
		(_wings[_wing]["place"] as RealPlace).clock = _clock
		(_wings[_wing]["place"] as RealPlace).roadless = bool(_shot.get("roadless", false))      # no road in this picture: its mirror rests
		if _wings[_wing]["place"].has_meta("stir"):
			_wings[_wing]["place"].get_meta("stir").call("tick", _clock, camera)
		(_wings[_wing]["place"] as RealPlace).look(camera)
	var out_: RealPlace = _outside if _wing == "" or bool(_wings[_wing].get("keep", false)) else _wings[_wing].get("out", null)
	if out_ != null:
		out_.visible = _sees_out(out_)
		if out_.visible:
			out_.clock = _clock
			out_.look(camera)
	if city != null:
		city.set("talking", _said < float(_track.get("len", 0.0)) and _speaker not in ["", "narrator"])
	if stroll != null:                         # somebody walks about in it (StageView.gd): the shot waits
		stroll.step(minf(delta, 0.1))
		camera.global_position = stroll.at
		camera.global_rotation = stroll.way
		camera.fov = stroll.lens
		return
	if not _thing.is_empty():
		_thing_t += delta
		_aim_camera()
		return
	_ease_in = minf(1.0, _ease_in + delta / 0.9)
	_cam_t += delta * lerpf(0.15, 1.0, smoothstep(0.0, 1.0, _ease_in)) * (0.3 if held else 1.0)
	if held:
		_aim_camera()
		return
	_shot_t += delta
	_due()
	if not _reel.is_empty() and _shot_t >= float(_shot.get("t", 8.0)):
		_next()
	else:
		_aim_camera()


## A figure is drawn at its own height (Portrait3D brings each one to it), so its bones are a little smaller than the metres it
## is told things in. Draft 3 forgot that: hands and what they held were up to six centimetres apart, and John's hands lay that far inside the counter.
## how long before a corner somebody begins to turn it: nobody stops dead on a spot only to set off again
func _corner(w: Dictionary) -> float:
	var a: Dictionary = w["act"]
	if a.has("round") or not a.has("then") or String((a["then"] as Dictionary).get("do", "")) != "walk" or not (a["then"] as Dictionary).has("to"):
		return float(a.get("round", 0.0))
	var on := _v(a["then"]["to"]) - (w["to"] as Vector3)
	return minf(0.32, Vector2(on.x, on.z).length() * 0.35)


const ROOM := 0.62                       # from the middle of one to the middle of the other: two people who pass without touching
## nobody walks through anybody: whoever stands in the way is gone round, on the side that is nearer, and two who meet each give way to their right.
## Somebody one is on the way to (the spot is beside them) is not in the way.
func _round_people(w: Dictionary, goes: Vector3, delta: float) -> Vector3:
	var v := goes.length()
	var aside := 0.0
	var slow := 1.0
	if v > 0.05 and not w.has("rides"):
		var node: Node3D = w["node"]
		var on := goes / v
		var out := Vector3(on.z, 0, -on.x)           # to one's left
		var left_ := (w["to"] as Vector3) - node.position
		left_.y = 0.0
		for o: Dictionary in _who.values():
			if is_same(o, w) or not (o["node"] as Node3D).visible or o.has("rides") or String((o["act"] as Dictionary).get("do", "")) == "lie":
				continue
			var at := (o["node"] as Node3D).position - node.position
			if absf(at.y) > 0.6:
				continue
			at.y = 0.0
			var his: Vector3 = o.get("went", Vector3.ZERO) if o["to"] != null else Vector3.ZERO
			his.y = 0.0
			if his == Vector3.ZERO and (left_.distance_to(at) < ROOM * 1.15 or left_.length() < at.dot(on)):      # one is on the way to him, or stops before him
				continue
			var nears := his - on * maxf(v, 0.4)
			var when := clampf(-at.dot(nears) / maxf(nears.length_squared(), 0.01), 0.0, 2.2)      # how soon they are nearest, and how near
			var then_ := at + nears * when
			if when <= 0.0 or then_.length() >= ROOM or his.length() > 0.05 and nears.length() < 0.35:      # apart already, or side by side
				continue
			var way_ := his.normalized().dot(on) if his.length() > 0.05 else 0.0
			if his.length() > 0.05 and way_ > -0.6 and way_ < 0.8:      # their ways cross: whoever has the other on the right lets them by
				if at.dot(out) < 0.0:
					slow = minf(slow, 0.25)
				continue
			var beside := then_.dot(out)
			var side_ := -1.0 if way_ <= -0.6 or beside >= 0.0 else 1.0      # two who meet each give way to their right
			aside += side_ * (ROOM - (-side_ * beside)) * (0.6 if way_ <= -0.6 else 1.0) / maxf(when, 0.45)
	w["aside"] = lerpf(float(w.get("aside", 0.0)), clampf(aside, -v * 0.8, v * 0.8), 1.0 - exp(-5.0 * delta))
	w["lets"] = lerpf(float(w.get("lets", 1.0)), slow, 1.0 - exp(-4.0 * delta))
	if absf(float(w["aside"])) < 0.01 and float(w["lets"]) > 0.995:
		return goes
	var way := goes + Vector3(goes.z, 0, -goes.x) / maxf(v, 0.001) * float(w["aside"])
	return way.normalized() * v * float(w["lets"])


func _measure(id: String) -> void:
	_measure_of(_who[id])


func _measure_of(w: Dictionary) -> void:
	var sk: Skeleton3D = w["bones"]
	var b: RefCounted = w["body"]
	var by := (w["node"] as Node3D).global_transform.affine_inverse() * sk.global_transform
	b.set("place", sk.global_transform)
	b.set("size", by.basis.get_scale().y)
	b.set("off", Vector3(by.origin.x, 0.0, by.origin.z))


## between somebody's lips, and which way the face looks, in the figure's own space
func _lips(id: String) -> Transform3D:
	var sk: Skeleton3D = _who[id]["bones"]
	var at := Fingers.lips(String(_who[id]["model"]))
	var pose := sk.get_bone_global_pose(sk.find_bone("head"))
	var t := _bones_to(id) * pose
	return Transform3D(t.basis.orthonormalized(), t * at)


func _bones_to(id: String) -> Transform3D:
	return (_who[id]["node"] as Node3D).global_transform.affine_inverse() * (_who[id]["bones"] as Skeleton3D).global_transform


## everybody one step on
func _people(delta: float) -> void:
	var on := _said < float(_track.get("len", 0.0))
	for id: String in _who:
		var w: Dictionary = _who[id]
		var node: Node3D = w["node"]
		var b: RefCounted = w["body"]
		if w.has("back"):
			var g: Dictionary = w["back"]
			g["t"] = minf(float(g["t"]) + delta / float(g["over"]), 1.0)
			var k := float(g["t"])
			w["at"] = (g["from"] as Vector3).lerp(g["to"], k * k * k * (10.0 - 15.0 * k + 6.0 * k * k))
			node.position = w["at"]
			if k >= 1.0:
				w.erase("back")
		if w.has("coast"):
			var c: Dictionary = w["coast"]
			c["t"] = float(c["t"]) + delta
			var still := (c["v"] as Vector3) * maxf(0.0, 1.0 - float(c["t"]) / float(c["over"]))
			node.position += still * delta
			if not _heights.is_empty():
				node.position.y = ground_at(node.position)
			b.set("pace", still.length())
			w["at"] = node.position
			if still == Vector3.ZERO:
				w.erase("coast")
		if w["to"] != null:
			var way: Vector3 = (w["to"] as Vector3) - node.position
			way.y = 0.0
			var far := way.length()
			var bends := _corner(w)      # the next leg begins this far before the corner, and the way there is a curve
			if bends > 0.0 and far < bends:
				var was: Vector3 = w.get("went", Vector3.ZERO)
				act(id, w["act"]["then"])
				b.set("pace", was.length())
				w["from_way"] = was
				w["bend"] = 0.0
				node.position += was * delta
				if not _heights.is_empty():
					node.position.y = ground_at(node.position)
			elif far < 0.03:
				w["to"] = null
				b.set("pace", 0.0)
				if (w["act"] as Dictionary).has("then"):
					var after: Dictionary = w["act"]["then"]
					if String(after.get("do", "")) == "walk" and not after.has("eases"):      # from standing the first step is a slow one
						after = after.duplicate()
						after["eases"] = true
					act(id, after)
			else:
				var off := absf(wrapf(atan2(way.x, way.z) - node.rotation.y, -PI, PI))      # first round, then off
				var v := minf(float(w["speed"]), far * 1.7 + 0.12 if bends == 0.0 else 9.0) * (clampf(cos(off), 0.12, 1.0) if float(w.get("bend", 9.0)) > 1.0 or (w["from_way"] as Vector3).length() < 0.05 else 1.0)
				var goes := way / far * minf(v, far / maxf(delta, 0.0001))
				if float(w.get("bend", 9.0)) < 0.9:
					w["bend"] = float(w["bend"]) + delta
					goes = (w["from_way"] as Vector3).lerp(goes, smoothstep(0.0, 0.9, float(w["bend"])))
				goes = _round_people(w, goes, delta)
				b.set("pace", goes.length())
				node.position += goes * delta
				w["went"] = goes
				way = goes
				if not _heights.is_empty():
					node.position.y = ground_at(node.position)
				w["yaw"] = atan2(way.x, way.z)
		if (w["act"] as Dictionary).has("off_seat"):      # up from a seat over the feet it has on the floor: those stay where they are ("off_seat": how far out they were)
			node.position = (w["at"] as Vector3) + Basis(Vector3.UP, node.rotation.y) * Vector3(0, 0, float(w["act"]["off_seat"]) * (1.0 - float(b.get("_sit"))))
		var round := wrapf(float(w["yaw"]) - node.rotation.y, -PI, PI)      # nobody spins on the spot: a turn starts and ends softly
		w["spin"] = lerpf(float(w.get("spin", 0.0)), clampf(round * 2.6, -1.9, 1.9), 1.0 - exp(-5.0 * delta))
		node.rotation.y += float(w["spin"]) * delta
		_measure(id)
		b.set("spin", w["spin"])
		_hands(id, delta)
		var talks := on and id.begins_with(_speaker) and _speaker != ""
		# the head goes where it is told to look, as far as a neck goes; the eyes play on top
		var want := Vector2.ZERO
		var snap := int(w.get("settle", 0)) > 0
		if w["aim"] != null:
			var there: Vector3 = face_of(String(w["aim"])) if w["aim"] is String else _v(w["aim"])
			var from := face_of(id)
			var d := ((node.global_transform.basis.orthonormalized() * (b.call("ahead") as Basis)).inverse() * (there - from)).normalized()
			want = Vector2(clampf(-asin(clampf(d.y, -1, 1)), -0.5, 0.6), clampf(atan2(d.x, d.z), -1.15, 1.15))
			for h: String in ["l", "r"]:            # with a telephone at that ear nobody turns their face toward their own shoulder: the hand would be behind it
				if (w["act"] as Dictionary).has(h) and (w["act"][h] as Dictionary).has("lips") and Fingers.real(w["bones"]) and _phone(_in_hand(id, h)):
					want.y = minf(want.y, 0.25) if h == "l" else maxf(want.y, -0.25)
		w["aim_to"] = (w.get("aim_to", w["aim_now"]) as Vector2).lerp(want, 1.0 if snap else 1.0 - exp(-8.0 * delta))      # by way of a second one: a head starts slowly
		w["aim_now"] = (w["aim_now"] as Vector2).lerp(w["aim_to"], 1.0 if snap else 1.0 - exp(-8.0 * delta))
		b.set("gaze", want)
		if snap:
			w["settle"] = int(w["settle"]) - 1
			b.call("settle")
		var aim: Vector2 = w["aim_now"]
		if w.has("portrait"):
			var p: Node = w["portrait"]
			p.set("aim", aim)
			p.set("calm", float(w.get("calm", CALM)))
			# the eyes get there first and stay on it, whatever the head is doing
			if w["aim"] == null:
				p.set("eye_aim", null)
			else:
				var sk: Skeleton3D = w["bones"]
				var to_eye := (sk.global_transform.basis * sk.get_bone_global_pose(sk.find_bone("head")).basis).inverse() * ((face_of(String(w["aim"])) if w["aim"] is String else _v(w["aim"])) - face_of(id))
				to_eye = to_eye.normalized()
				var gaze := Vector2(-asin(clampf(to_eye.y, -1, 1)), atan2(to_eye.x, to_eye.z))
				if to_eye.z < 0.1:                  # behind them: as far as it goes
					gaze.y = 0.5 * signf(to_eye.x)
				w["eyes"] = (w.get("eyes", Vector2.ZERO) as Vector2).lerp(gaze, 1.0 if snap else 1.0 - exp(-14.0 * delta))
				p.set("eye_aim", w["eyes"])
			var says := LipSync.sample(_track, _said) if talks and _track.has("curves") else {}
			if not talks and (w["act"] as Dictionary).has("goes_on"):      # somebody the story only tells us is talking: their lips go on, by a line of theirs ("goes_on": "scene/077.mp3")
				var theirs := LipSync.track(VOICE + String(w["act"]["goes_on"]))
				says = LipSync.sample(theirs, fmod(_clock, float(theirs.get("len", 1.0)) + 0.7))
			p.call("set_mouth", says)
			p.set("tic", maxf(0.0, sin(_clock * 17.0)) * (1.0 if fmod(_clock + 0.9, 2.3) < 0.36 else 0.0) * float((w["act"] as Dictionary).get("tic", 0.0)))      # a muscle by the eye that won't keep still
			p.call("set_talk", FacePlay.SPEAK if talks else (FacePlay.LISTEN if on else FacePlay.IDLE), _track if on and _track.has("curves") else {}, _said, 0.0)
		else:
			b.set("talking", 0.35 + 0.2 * sin(_clock * 9.0) if talks else 0.0)
			b.call("step", delta)
			var sk: Skeleton3D = w["bones"]
			var on_neck := ((b.call("level") as Basis) * Basis.from_euler(Vector3(aim.x * 0.4, aim.y * 0.4, 0))).get_rotation_quaternion()
			var on_head := Quaternion.from_euler(Vector3(aim.x * 0.6 + sin(_clock * 0.7) * 0.015, aim.y * 0.6 + sin(_clock * 0.43) * 0.02, 0))
			if b.call("has_neck"):
				b.call("head_to", on_neck * on_head)
			else:
				sk.set_bone_pose_rotation(sk.find_bone("neck"), on_neck)
				sk.set_bone_pose_rotation(sk.find_bone("head"), on_head)


## {"prop": "sedan", "leaves": wing, "lit": true, "drive": [[seconds, x, y, z, yaw°], …]}; without a way it stands where it was painted
func _leaves(id: String, c: Dictionary) -> void:
	if not _wings.has(String(c["leaves"])):
		return
	var t: Node3D = (_wings[String(c["leaves"])]["place"] as Node3D).get("thing")
	if t == null or String(t.name) != id:
		return
	t.visible = not bool(c.get("gone", false))
	if bool(c.get("lit", false)) and not t.has_node("lamps"):
		var l: Node3D = StageProps.make("car_lamps")
		l.name = "lamps"
		l.rotation.y = -PI * 0.5
		t.add_child(l)
	if t.has_node("lamps"):
		t.get_node("lamps").visible = bool(c.get("lit", false))
	_going.erase(t)
	t.position = t.get_meta("stands")
	t.rotation.y = 0.0
	if c.has("drive"):
		t.set_meta("drive", (c["drive"] as Array).map(func(w: Array) -> Array: return [w[0], w[1] + t.position.x, w[2] + t.position.y, w[3] + t.position.z, w[4]]))
		t.set_meta("went", 999.0 if _late else 0.0)
		_going.append(t)
		_drive(t, 0.0)

var _going: Array[Node3D] = []


## somebody in a car goes where it goes, and looks where they looked in it
func _go_along(w: Dictionary, car: Node3D) -> void:
	var r: Dictionary = w["rides"]
	var n: Node3D = w["node"]
	if not r.has("seat"):
		var was := car.transform
		if car.has_meta("drive"):
			var f: Array = car.get_meta("drive")[0]
			was = Transform3D(Basis(Vector3.UP, deg_to_rad(float(f[4]))), Vector3(f[1], f[2], f[3]))
		r["seat"] = was.affine_inverse() * Transform3D(Basis(Vector3.UP, float(w["yaw"])), w["at"])
		r["look"] = was.affine_inverse() * _v(w["aim"]) if w.get("aim") is Array else null
	n.transform = Transform3D(car.transform.basis.orthonormalized(), car.position) * (r["seat"] as Transform3D)
	if (w["act"] as Dictionary).has("pedals"):      # a bicycle: the feet go round as far as the wheels do
		var b: RefCounted = w["body"]
		b.set("pedals", fposmod(float(b.get("pedals")) + minf(n.position.distance_to(w["at"]), 0.5) / 0.33 / 2.4, TAU))
	w["at"] = n.position
	w["yaw"] = n.rotation.y
	if r["look"] != null:
		var to: Vector3 = Transform3D(car.transform.basis.orthonormalized(), car.position) * (r["look"] as Vector3)
		w["aim"] = [to.x, to.y, to.z]


## a car (or anything) along its way, never faster than its own seconds say, turning as it goes
func _drive(p: Node3D, delta: float) -> void:
	var t := float(p.get_meta("went")) + delta
	p.set_meta("went", t)
	var way: Array = p.get_meta("drive")
	var i := 0
	while i < way.size() - 2 and t > float(way[i + 1][0]):
		i += 1
	var a: Array = way[i]
	var b: Array = way[mini(i + 1, way.size() - 1)]
	var long := maxf(float(b[0]) - float(a[0]), 0.001)
	var u := clampf((t - float(a[0])) / long, 0.0, 1.0)
	var at := func(k: int) -> Vector3:
		var w: Array = way[clampi(k, 0, way.size() - 1)]
		return Vector3(w[1], w[2], w[3])
	var when := func(k: int) -> float: return float(way[clampi(k, 0, way.size() - 1)][0])
	var slope := func(k: int) -> Vector3:                # a stop is a stop, everything else is passed through
		if k <= 0 or k >= way.size() - 1 or at.call(k) == at.call(k + 1) or at.call(k) == at.call(k - 1):
			return Vector3.ZERO
		return (at.call(k + 1) - at.call(k - 1)) / maxf(when.call(k + 1) - when.call(k - 1), 0.001)
	var p0: Vector3 = at.call(i)
	var p1: Vector3 = at.call(i + 1)
	var m0: Vector3 = slope.call(i) * long
	var m1: Vector3 = slope.call(i + 1) * long
	p.position = p0 * (2.0 * u * u * u - 3.0 * u * u + 1.0) + m0 * (u * u * u - 2.0 * u * u + u) + p1 * (-2.0 * u * u * u + 3.0 * u * u) + m1 * (u * u * u - u * u)
	p.rotation.y = lerp_angle(deg_to_rad(float(a[4])), deg_to_rad(float(b[4])), smoothstep(0.0, 1.0, u))
	if p.has_node("lamps"):                          # its white lamps while it goes backwards, the red ones brighter while it brakes
		var l: Node3D = p.get_node("lamps")
		var behind := l.global_basis.z
		var pace := (p1 - p0).length() / long
		for k: Node3D in l.get_children():
			if k.has_meta("back"):
				k.visible = pace > 0.05 and (p1 - p0).dot(behind) > 0.02
			if k.has_meta("brake"):
				k.visible = pace < 0.05 or smoothstep(0.0, 1.0, u) > 0.8 and slope.call(i + 1) == Vector3.ZERO


## how this person holds that: closed round its own skin by hands that are whole (real_hands.json), as it always was by the others
func _hold(id: String, thing: String, side: String) -> Dictionary:
	var sk: Skeleton3D = _who[id]["bones"]
	if Fingers.real(sk):
		var h := Fingers.real_hold(thing + "_held", side)
		if not h.is_empty():
			return {"pose": h["pose"], "at": Transform3D(h["basis"] as Basis, (h["at"] as Vector3) * Fingers.span(sk, side)), "real": true}
	return Fingers.hold(thing, side)


## what somebody has in that hand, by the name of how it is held
func _in_hand(id: String, side: String) -> String:
	for p: Node3D in _props.values():
		if p.has_meta("held") and p.visible:
			var h: Dictionary = p.get_meta("held")
			if String(h["by"]) == id and String(h.get("side", "r")) == side and h.has("as"):
				return String(h["as"])
	return ""


static var _tell_grips := OS.has_environment("GRIPLOG")      # tools/figure/hands/holds.py asks where things are held

## a line was staged for where the old hand had a thing. The thing stays there, and a whole hand goes where it holds it best
func _regrip(id: String, side: String, o: Dictionary, order: Dictionary) -> void:
	if not order.has("fingers") or not order.has("palm") or not Fingers.real(_who[id]["bones"]):
		return
	var thing := _in_hand(id, side)
	if thing == "" and o.has("puts"):
		thing = String(o["puts"][0])
	if thing == "" and o.has("writes"):
		thing = String(o["writes"])
	if thing == "":
		return
	var new := _hold(id, thing, side)
	var old := Fingers.hold(thing, side)
	if not new.has("real") or old.is_empty():
		return
	var b: RefCounted = _who[id]["body"]
	var size := float(b.get("size"))
	if _tell_grips:
		print("GRIP ", JSON.stringify([thing, side, id, var_to_str(Transform3D(Basis(b.call("_facing", order["fingers"], order["palm"]) as Quaternion), (order["at"] as Vector3) / size) * (old["at"] as Transform3D)), var_to_str(b.call("where", "arm_" + side)), var_to_str(b.call("where", "fore_" + side)), var_to_str(b.call("where", "hand_" + side)), 0]))
	var was := Transform3D(Basis(b.call("_facing", order["fingers"], order["palm"]) as Quaternion), (order["at"] as Vector3) / size)
	var lies := was * (old["at"] as Transform3D)
	if _phone(thing) and o.has("lips"):
		lies = _at_ear(id, side, lies, order, thing)
	var now := lies * (new["at"] as Transform3D).affine_inverse()
	var at_: Vector3 = order["at"]
	if order["palm"].y > -0.5 and absf(at_.x) >= 0.2 and at_.y < 0.97 and absf(at_.z) < 0.2 and not o.has("puts") and not o.has("world") and String((_who[id]["act"] as Dictionary).get("do", "")) != "sit":
		# what hangs beside a leg: the hand stays there, its back outward as it was told, and the thing is turned to suit it
		for r: Basis in [Basis(Vector3.RIGHT, PI), Basis(Vector3.UP, PI), Basis(Vector3.BACK, PI)]:
			var b_ := (lies * Transform3D(r, Vector3.ZERO) * (new["at"] as Transform3D).affine_inverse()).basis
			if b_.get_rotation_quaternion().angle_to(was.basis.get_rotation_quaternion()) < now.basis.get_rotation_quaternion().angle_to(was.basis.get_rotation_quaternion()):
				now.basis = b_
		now.origin = (at_ + Vector3(signf(at_.x) * 0.10, 0, 0)) / size
	order["at"] = now.origin * size
	order["fingers"] = now.basis.y
	order["palm"] = now.basis.z
	order["pose"] = Fingers.tapping(new["pose"], o["taps"], _clock * float(o.get("beat", 3.0))) if o.has("taps") else new["pose"]


## a hand that only rests on a table rests beside the cup that stands there, not in it
func _beside_things(id: String, order: Dictionary) -> Vector3:
	var at: Vector3 = order["at"]
	if order.get("pose", "easy") is String and String(order.get("pose", "easy")) in ["glass", "bottle", "grip", "pinch", "mug", "fist"] or not order.get("pose", "easy") is String:
		return at
	var node: Node3D = _who[id]["node"]
	var to := node.global_transform.affine_inverse()
	var f: Vector3 = (order["fingers"] as Vector3).normalized()
	for turn_ in 2:                              # out of the way of one it may come to lie in the next
		for name_: String in _props:
			var p: Node3D = _props[name_]
			if not p.visible or p.has_meta("held") or p.has_meta("drive"):
				continue
			var t := to * p.global_position
			if Vector2(t.x - at.x, t.z - at.z).length() > 0.34 or absf(t.y - at.y) > 0.4:
				continue
			var foot := _foot_of(p)
			if foot.x <= 0.0 or foot.x > 0.15 or foot.y < 0.02 or at.y > t.y + foot.y + 0.085 or at.y < t.y - 0.05 or _takes(id, name_):
				continue
			var worst := 0.0
			var push := Vector3.ZERO
			for along: float in [-0.10, -0.04, 0.03, 0.09, 0.15]:      # from the cuff to the fingertips
				var q := at + f * along
				var off := Vector3(q.x - t.x, 0, q.z - t.z)
				var lacks := foot.x + (0.055 if along < 0.1 else 0.032) - off.length()
				if lacks > worst:
					worst = lacks
					var across := Vector3(f.z, 0, -f.x).normalized()      # it gives way sideways, and never back into its own sleeve
					push = across * signf(across.dot(off) if absf(across.dot(off)) > 0.004 else -at.x) * (sqrt(maxf(pow(off.length() + lacks, 2.0) - pow(off.dot(f), 2.0), 0.0)) - absf(across.dot(off)))
			at += push
	return at


## how wide a thing stands (half of it) and how high
func _foot_of(p: Node3D) -> Vector2:
	if p.has_meta("foot"):
		return p.get_meta("foot")
	var wide := PackedFloat32Array()
	var high := PackedFloat32Array()
	var back := p.global_transform.affine_inverse()
	for m: MeshInstance3D in p.find_children("*", "MeshInstance3D", true, false) + ([p] if p is MeshInstance3D else []):
		if m.mesh == null or not m.is_visible_in_tree():
			continue
		var by := back * m.global_transform
		for v: Vector3 in m.mesh.get_faces():
			var q := by * v
			if q.y > 0.018 and q.y < 0.4:            # a saucer's rim is no hindrance, the cup on it is
				wide.append(Vector2(q.x, q.z).length())
				high.append(q.y)
	wide.sort()
	high.sort()
	var out := Vector2.ZERO if wide.size() < 12 else Vector2(wide[int(wide.size() * 0.9)], high[int(high.size() * 0.95)])
	p.set_meta("foot", out)
	return out


## whether somebody has, takes or puts down that thing in this shot
func _takes(id: String, thing: String) -> bool:
	for c: Dictionary in _shot.get("cues", []):
		if c.get("prop", "") == thing and (c.get("held", {}) as Dictionary).get("by", "") == id:
			return true
	return false


## at the ear, and not by its ear, as a cup is held ("coffee_ear")
func _phone(thing: String) -> bool:
	return thing == "handset" or thing.ends_with("_ear") and thing != "coffee_ear"


## a telephone at the ear: its top stays there and its other end swings forward toward the mouth, so that the wrist is in front of the shoulder and
## not on top of it, and the elbow hangs down in front
func _at_ear(id: String, side: String, lies: Transform3D, order: Dictionary, thing := "") -> Transform3D:
	var x := 1.0 if side == "l" else -1.0
	var face := _lips(id).basis
	var size := float((_who[id]["body"] as RefCounted).get("size"))
	var long := face.inverse() * lies.basis.y.normalized()
	var ear := lies * Vector3(0, 0.045, 0)
	var ask := OS.get_environment("EAR").split_floats(",") if OS.has_environment("EAR") else PackedFloat64Array([1.0 if thing == "handset" else 0.90, 0.9, 0.2, 0.1, 0.01, 0.03, -0.01])
	lies = Transform3D(Basis(face.x.normalized(), atan2(-long.z, long.y) - ask[0]), ear) * Transform3D(Basis.IDENTITY, -ear) * lies
	lies.origin += face * Vector3(x * ask[4], ask[6], ask[5]) / size
	if thing == "handset":      # a receiver is longer: its ear piece goes right on the ear
		lies.origin += (_lips(id) * Vector3(x * 0.092, 0.034, -0.152)) / size - lies * Vector3(0, 0.082, 0.02)
	order["elbow"] = Vector3(x * ask[1], -1.0, ask[2])
	order["steady"] = ask[3]
	if OS.has_environment("EAR"):
		print("EAR long ", long, " -> ", face.inverse() * lies.basis.y, " ear from lips ", _lips(id).affine_inverse() * (ear * size))
	return lies


## what is held goes with the hand
func _carry(p: Node3D) -> void:
	if p.has_meta("held"):                     # {"by": who, "side", "along", "out", "aside", "turn"}: lies in that hand and turns with it, its face out of the palm
		var h: Dictionary = p.get_meta("held")
		var g: Transform3D = _who[String(h["by"])]["body"].call("grip", String(h.get("side", "r")))
		if h.has("as"):                        # {"by", "side", "as": "cup"}: the way that thing is held (resources/figures/hands.json)
			var how := _hold(String(h["by"]), String(h["as"]), String(h.get("side", "r")))
			if not how.is_empty():
				p.transform = _bones_to(String(h["by"])) * g * (how["at"] as Transform3D)
				if p.has_meta("joins"):          # picked up: from where it lay into the hold, in so many seconds
					var j: Array = p.get_meta("joins")
					var by: Transform3D = p.get_parent_node_3d().global_transform
					p.transform = by.affine_inverse() * (j[0] as Transform3D).interpolate_with(by * p.transform, smoothstep(0.0, 1.0, float(j[2])))
				return
		if h.has("pos"):                       # fitted to the skin of that very hand (tools/figure/hold_fit.py): where its middle is, and its three axes
			var ax: Array = h["axes"]
			p.transform = _bones_to(String(h["by"])) * g * Transform3D(Basis(_v(ax[0]), _v(ax[1]), _v(ax[2])), _v(h["pos"]))
			return
		p.transform = _bones_to(String(h["by"])) * g * Transform3D(Basis(Vector3(0, 0, 1), deg_to_rad(float(h.get("turn", 0.0)))), Vector3(float(h.get("aside", 0.0)), float(h.get("along", 0.12)), float(h.get("out", 0.024))))
		return
	if p.has_meta("grip"):
		var g: Array = p.get_meta("grip")
		var body: Object = _who[String(g[0])]["body"]
		var held := body.call("where", "hand_" + String(g[1])) as Vector3
		if g.size() > 2:                       # this far from the wrist to the knuckles: 0.8 is the middle of an open palm
			held = held.lerp(body.call("where", "fing1_" + String(g[1])) as Vector3, float(g[2]))
		p.position = _bones_to(String(g[0])) * held + (p.get_meta("off") as Vector3)


## whoever was put somewhere new is wholly there before the picture is drawn
func _settle() -> void:
	for i in 5:
		var any := false
		for id: String in _who:
			if int(_who[id].get("settle", 0)) > 0:
				any = true
				if _who[id].has("portrait"):
					(_who[id]["portrait"] as Node).call("_process", 0.002)
		if not any:
			return
		_people(0.002)
	for p: Node3D in _props.values():
		_carry(p)



# hands and weight for what the figure is doing, every frame. delta < 0: they were just put there, and so are their hands
func _hands(id: String, delta := -1.0) -> void:
	var w: Dictionary = _who[id]
	var a: Dictionary = w["act"]
	var b: RefCounted = w["body"]
	var top := float(a.get("top", 1.10)) - (w["node"] as Node3D).position.y      # over the counter, from where he stands
	match String(a.get("do", "")):
		"wipe":
			b.call("wipe", String(a.get("hand", "r")), top, float(a.get("out", 0.36)))
			b.call("lay", "l" if a.get("hand", "r") == "r" else "r", Vector3(0.30 if a.get("hand", "r") == "r" else -0.30, top, 0.24), Vector3(-0.25, 0, 1))
		"lean":                                  # both hands on the counter, the weight on them
			b.call("lay", "l", Vector3(0.33, top, 0.32), Vector3(-0.35, 0, 1))
			b.call("lay", "r", Vector3(-0.33, top, 0.32), Vector3(0.35, 0, 1))
			b.set("lean", Vector2(sin(_clock * 0.4) * 0.01, float(a.get("lean", 0.10))))
		"sit":
			if a.get("arm") != null:                     # a forearm along the counter
				b.call("lay", String(a["arm"]), _v(a.get("arm_at", [-0.16, top, 0.36])), _v(a.get("arm_to", [0.9, 0, 0.4])), 0.25)
	var arms: RefCounted = w.get("arms")
	var told := []
	# any hand can be told exactly where to be: {"r": {"at": [x,y,z], "fingers": …, "palm": …, "curl": …, "elbow": …, "jig": [x,y,z,beats a second]}}
	for h: String in ["l", "r"]:
		if a.has(h) and ((a[h] as Dictionary).has("at") or (a[h] as Dictionary).has("page") or (a[h] as Dictionary).has("keeps")):
			var o: Dictionary = a[h]
			var told_ := o.hash()
			var at := _v(o.get("at", [0, 0, 0]))
			if o.has("of"):                                  # on somebody: {"of": ["john", "arm_r"], "at": so far from that joint, in the room's directions}
				at += (_who[String(o["of"][0])]["bones"] as Skeleton3D).global_transform * ((_who[String(o["of"][0])]["body"] as RefCounted).call("where", String(o["of"][1])) as Vector3)
			if bool(o.get("world", false)) or o.has("of"):
				at = (w["node"] as Node3D).global_transform.affine_inverse() * at
			if o.has("holds") and _props.has(String(o["holds"][0])):      # takes hold of a thing where it lies, or where the other hand has it: {"holds": ["polaroid", "photo_side"]}
				var p_: Node3D = _props[String(o["holds"][0])]
				var how := _hold(id, String(o["holds"][1]), h)
				if not how.is_empty():
					o = o.duplicate()
					_carry(p_)
					var size_ := float(b.get("size"))
					var lies_ := (w["node"] as Node3D).global_transform.affine_inverse() * p_.global_transform.orthonormalized()
					var now_ := Transform3D(lies_.basis.orthonormalized(), lies_.origin / size_) * (how["at"] as Transform3D).affine_inverse()
					at = now_.origin * size_
					var off_: Dictionary = w.get_or_add("hold_off", {})      # a wrist doesn't turn as far as it is told: once it is there, the hand makes good what the grip is off by
					var miss_ := lies_.origin - (_bones_to(id) * ((b.call("grip", h) as Transform3D) * (how["at"] as Transform3D))).origin
					if off_.get(h + "_of") != told_:
						off_[h + "_of"] = told_
						off_[h] = Vector3.ZERO
					if miss_.length() < 0.02 and delta > 0.0:      # nearly there, and not on its way
						off_[h] = ((off_[h] as Vector3) + miss_ * minf(delta * 2.5, 0.1)).limit_length(0.025)
					at += off_[h] as Vector3
					o["fingers"] = [now_.basis.y.x, now_.basis.y.y, now_.basis.y.z]
					o["palm"] = [now_.basis.z.x, now_.basis.z.y, now_.basis.z.z]
					o["pose"] = how["pose"]
			if o.has("page") and _props.has(String(o["page"])):      # the pen goes where the writing on that page has got to (StagePage.gd)
				at = (w["node"] as Node3D).global_transform.affine_inverse() * (_props[String(o["page"])].call("pen") as Vector3)
			if o.has("jig"):
				var j: Array = o["jig"]
				var c := _clock * float(j[3]) * TAU
				at += Vector3(sin(c) * float(j[0]), absf(sin(c * 0.5)) * float(j[1]), cos(c * 0.63) * float(j[2]))
			if o.has("lips"):                                # to the mouth, wherever the head has it: {"lips": [aside, up, out]} from between the lips
				at = _lips(id) * _v(o["lips"])
			var part: Node3D = null
			if o.has("on") and _props.has(String(o["on"][0])):      # a hand on something that moves: {"on": ["laptop_opens", "lid", [x, y, z]]}: "fingers" and "palm" in that part's own directions
				var whole: Node3D = _props[String(o["on"][0])]
				part = (whole.get("_parts") as Dictionary).get(String(o["on"][1]), whole)
				at = (w["node"] as Node3D).global_transform.affine_inverse() * (part.global_transform * _v(o["on"][2]))
			var order := {}
			var kept := {}
			if o.has("keeps") and _props.has(String(o["keeps"][0])):      # a hand that holds on to a thing that lies there: {"keeps": ["page", "page_l"]}: the thing, and how it is held
				kept = _hold(id, String(o["keeps"][1]), h)
			for k: String in ["fingers", "palm", "elbow"]:
				if o.has(k):
					order[k] = _v(o[k])
			if part != null:
				var there := ((w["node"] as Node3D).global_basis.inverse() * part.global_basis).orthonormalized()
				for k: String in ["fingers", "palm"]:
					order[k] = there * (order[k] as Vector3)
			var point := at
			if o.has("puts"):                                # that spot of what it holds is what goes there: {"puts": ["tumbler", [x, y, z]]}
				at -= b.call("reach_of", h, order["fingers"], order["palm"], Fingers.point(String(o["puts"][0]), h, _v(o["puts"][1]))) as Vector3
				order["through"] = true
			if o.has("writes"):                              # the point of the pen is what goes where it was told, and the wrist follows
				if not o["writes"] is String:                # "writes": true is the everyday pen (chapter 2's John)
					o["writes"] = "pen"
				at -= b.call("reach_of", h, order["fingers"], order["palm"], Fingers.point(String(o["writes"]), h, Vector3(0, -0.139 if String(o["writes"]) == "iron" else -0.0675, 0))) as Vector3
				order["through"] = true
				if o.has("page"):                            # a wrist doesn't turn as far as it is told: what the point is off by then, the hand makes good
					var real := _bones_to(id) * ((b.call("grip", h) as Transform3D) * ((_hold(id, String(o["writes"]), h)["at"] as Transform3D) * Vector3(0, -0.0675, 0)))
					w["pen_off"] = ((w.get("pen_off", Vector3.ZERO) as Vector3) + (point - real) * 0.12).limit_length(0.06)
					at += w["pen_off"]
			order["at"] = at
			for k: String in ["pose", "through", "steady"]:
				if o.has(k):
					order[k] = o[k]
			if kept.has("real"):
				var size := float(b.get("size"))
				var lies_ := (w["node"] as Node3D).global_transform.affine_inverse() * (_props[String(o["keeps"][0])] as Node3D).global_transform
				var now := Transform3D(lies_.basis.orthonormalized(), lies_.origin / size) * (kept["at"] as Transform3D).affine_inverse()
				var has: Dictionary = (_props[String(o["keeps"][0])] as Node3D).get_meta("held", {})
				if String(has.get("by", "")) == id and String(has.get("side", "r")) == h:      # it has it already: the hand stays where it took it
					now = w.get("kept_" + h, now)
				w["kept_" + h] = now
				order["at"] = now.origin * size + Vector3(0, float(o.get("lift", 0.0)), 0)      # "lift": and takes it up so far
				order["fingers"] = now.basis.y
				order["palm"] = now.basis.z
				order["pose"] = kept["pose"]
				at = order["at"]
			if o.has("taps"):                                # a thumb that writes on the phone it holds: {"taps": [one way it points, the other], "beat": how many in a second}
				order["pose"] = Fingers.tapping(o["pose"], o["taps"], _clock * float(o.get("beat", 3.0)))
			# a palm that lies on a table stays on it, whatever the chest does: moved along with the chest, a fist sank into the tablecloth
			var lies := not o.has("puts") and not o.has("take") and (order.get("palm", Vector3.ZERO) as Vector3).normalized().y < -0.8 and at.y > 0.68 and at.y < 1.16
			order["with"] = float(o.get("with", 0.0 if lies or o.has("lips") or o.has("page") or o.has("on") or o.has("keeps") or o.has("jig") or o.has("of") or bool(o.get("world", false)) else 0.9))
			for k: String in ["curl", "ease", "thumb", "takes"]:
				if o.has(k):
					order[k] = float(o[k])
			if o.has("takes"):
				order["id"] = told_
			if bool(o.get("own", false)):            # the line was staged for these hands: the hand goes just where it is told, and what it holds goes with it
				var has := _in_hand(id, h)
				if has != "" and _hold(id, has, h).has("real"):
					order["pose"] = _hold(id, has, h)["pose"]
			elif kept.is_empty():
				_regrip(id, h, o, order)
			if not (o.has("keeps") or o.has("puts") or o.has("holds") or o.has("of") or o.has("on") or o.has("page") or o.has("writes") or o.has("lips")) and order.has("fingers"):
				order["at"] = _beside_things(id, order)
			if arms == null:
				b.call("hand", h, order)
				continue
			told.append(h)
			var d: Array = b.call("moved_with", order["at"], order.get("fingers", Vector3(0, -1, 0.16)), order.get("palm", Vector3(-1.0 if h == "l" else 1.0, 0, -0.15)), order["with"])
			var goal := Transform3D(HandPlay.facing(d[1], d[2]), d[0])
			var does := {"goal": goal, "pose": order.get("pose", "easy" if not order.has("curl") else ("flat" if float(order["curl"]) < 0.12 else "easy" if float(order["curl"]) < 0.45 else "fist")), "takes": float(order.get("takes", -1.0)), "at_once": delta < 0.0 or int(w.get("settle", 0)) > 0, "busy": o.has("taps"), "lies": o.has("keeps") or o.has("puts") or o.has("page") or o.has("writes") or o.has("on")}
			for k: String in ["elbow", "steady"]:
				if order.has(k):
					does[k] = order[k]
			arms.call("tell", h, told_, does)
	if arms != null:
		for h: String in ["l", "r"]:
			if not h in told and not ((arms.get("_s") as Dictionary)[h] as Dictionary).is_empty() and not bool(((arms.get("_s") as Dictionary)[h] as Dictionary).get("home", false)):
				var mine: Dictionary = (b.get("_want") as Dictionary)[h]
				if not mine.is_empty() and not bool(mine.get("sure", false)):      # wiping and leaning are the body's own
					(arms.get("_s") as Dictionary)[h] = {}
				elif delta < 0.0:
					arms.call("drop", h)
				else:
					arms.call("leave", h)
		arms.set("back", 0.0 if w["to"] != null else 0.9)
		arms.call("step", maxf(delta, 0.0) if delta >= 0.0 else 0.125)
	if a.has("bow"):
		b.set("nod", float(a["bow"]))


## how still people in a scene keep (FacePlay): Andy, 2026-12-24, "characters move too much"
const CALM := 0.8

# Somebody behind a camera doesn't follow a face that nods or breathes: the frame
# holds while the face stays near where it was, and drifts after it when it goes.
var _held: Variant = null
var _held_v := Vector3.ZERO

func _steady(to: Vector3) -> Vector3:
	if _held == null or _cut:
		_held = to
		_held_v = Vector3.ZERO
		return to
	var d := minf(get_process_delta_time(), 0.1)
	var off: Vector3 = to - (_held as Vector3)
	var pull := smoothstep(0.02, 0.16, off.length())         # nothing for two centimetres, all of it past sixteen
	var w := lerpf(0.35, 3.2, pull)
	_held_v += (off * w * w - _held_v * 2.0 * w) * d         # no overshoot
	_held = (_held as Vector3) + _held_v * d
	return _held


## the reader lets the text go and looks at one thing ({} : back to the scene, which waited)
var stroll: RefCounted = null                # a walk in a place that is really there (Stroll.gd), while it lasts
var _thing := {}
var _thing_t := 0.0
var _stood := []

## the real place this shot stands in, by its file's name, or ""
func real_here() -> String:
	return String(_wings[_wing]["real"]["real"]) if _wing != "" and _wings.has(_wing) and _wings[_wing].has("real") and not (_wings[_wing]["place"] as RealPlace).head.is_empty() else ""


func look_at_thing(l: Dictionary) -> void:
	if _thing.is_empty() and not l.is_empty():      # nobody stands in the way of a look
		_stood = []
		for id: String in _who:
			var n: Node3D = _who[id]["node"]
			if n.visible:
				n.visible = false
				_stood.append(n)
	_thing = l
	_thing_t = 0.0
	_cut = true
	if l.is_empty():
		for n: Node3D in _stood:
			n.visible = true
		_stood = []
	if city != null:
		if l.is_empty():
			city.call("looked_away")
		else:
			city.call("looked_at", _v(l["look"]), _v(l["from"]), String(l.get("spot", "")))
	_aim_camera()


## where the first shot will stand, before it is called
func prime(s: Dictionary) -> void:
	var eye := _v(s["from"])
	var it := _point(s["look"])
	if eye.distance_to(it) > 0.01:
		camera.position = eye
		camera.look_at(it)
		camera.fov = float((s.get("fov", [40.0]) as Array)[0])


func _aim_camera() -> void:
	if not _thing.is_empty():
		var near := 1.0 - exp(-_thing_t / 9.0)      # a slow way in, never quite there
		var eye := _v(_thing["from"])
		var it := _v(_thing["look"])
		camera.position = eye.lerp(it, 0.16 * near) + Vector3(sin(_clock * 0.5), sin(_clock * 0.37) * 0.6, 0) * 0.003
		camera.look_at(it, Vector3.UP if absf((it - eye).normalized().y) < 0.97 else Vector3.FORWARD)
		camera.fov = float(_thing.get("fov", 28.0))
		if pane != null:
			for k: String in ["lens", "trip", "thin"]:
				pane.set_shader_parameter(k, 0.0)
		return
	if _shot.is_empty():
		return
	var dur := float(_shot.get("over", _shot.get("t", 12.0)))
	var u := clampf(_cam_t / dur, 0.0, 1.0)
	match String(_shot.get("ease", "glide")):
		"glide": u = lerpf(u, smoothstep(0.0, 1.0, u), 0.7)        # already moving when the cut comes, never quite at rest
		"settle": u = 1.0 - pow(1.0 - u, 2.6)
		"creep": u = u * u
	var from := _v(_shot["from"])
	var at := from.lerp(_v(_shot.get("to", _shot["from"])), u)
	if _shot.has("arc"):                        # the way there bends
		at += _v(_shot["arc"]) * sin(u * PI)
	var look := _point(_shot["look"])
	if _shot.has("look_to"):
		look = look.lerp(_point(_shot["look_to"]), u)
	look = _steady(look)
	if _props.has(String(_shot.get("along", ""))):       # {"along": "limo"}: the camera goes along with it, and "from", "to", "look" and "look_to" are counted from where it is
		look += (_props[String(_shot["along"])] as Node3D).position
		at += (_props[String(_shot["along"])] as Node3D).position
	var hand := float(_shot.get("hand", 0.35))       # held by somebody who breathes
	at += Vector3(sin(_clock * 0.9) + sin(_clock * 0.53 + 1.0), sin(_clock * 1.1 + 2.0) * 0.7, 0) * 0.004 * hand
	camera.position = at
	camera.look_at(look + Vector3(0, sin(_clock * 0.7) * 0.004 * hand, 0))
	var roll: Array = _shot.get("roll", [0.0, 0.0])
	var fov: Array = _shot.get("fov", [40.0, 40.0])
	camera.near = float(_shot.get("near", 0.05))      # through somebody's eyes: nothing of them that hangs right before the lens
	camera.fov = lerpf(float(fov[0]), float(fov[1]), u)      # before the room for the words is measured by it
	if _shot.has("shift"):                      # a piece of the painting, straight on: the lens slides instead of turning, as a view camera's does
		var a0 := Vector2(_shot["shift"][0][0], _shot["shift"][0][1])
		var a1 := Vector2(_shot["shift"][1][0], _shot["shift"][1][1])
		camera.set_frustum(2.0 * camera.near * tan(deg_to_rad(camera.fov) * 0.5), a0.lerp(a1, u) * camera.near, camera.near, camera.far)
	elif camera.projection != Camera3D.PROJECTION_PERSPECTIVE:
		camera.projection = Camera3D.PROJECTION_PERSPECTIVE
	if talk_room > 0.0:
		camera.rotate_object_local(Vector3(1, 0, 0), -_head_room(deg_to_rad(camera.fov * talk_room * float(_shot.get("room", 1.0)))))
	camera.rotate_object_local(Vector3(0, 0, 1), deg_to_rad(lerpf(float(roll[0]), float(roll[1]), u) + sin(_clock * 0.61) * 0.12 * hand))
	_turn_fx(u)
	if _wing != "" and _wings[_wing].has("shown"):
		var open_: Variant = _shot.get("lens", 0.0)
		var wide: float = lerpf(float(open_[0]), float(open_[1]), u) if open_ is Array else float(open_)
		(_wings[_wing]["shown"] as PaintedRoom).focus(camera.position.distance_to(_point(_shot.get("focus", _shot["look"]))) * float((_wings[_wing]["place"] as Node3D).scale.x) ** -1.0, wide)
	if not _ride.is_empty():
		_ride["t"] = float(_ride["t"]) + minf(get_process_delta_time(), 0.1)
		var k := clampf(float(_ride["t"]) / float(_ride["over"]), 0.0, 1.0)
		k = k * k * k * (k * (k * 6.0 - 15.0) + 10.0)
		var a: Transform3D = _ride["at"]
		var b := camera.transform
		camera.transform = Transform3D(Basis(a.basis.get_rotation_quaternion().slerp(b.basis.get_rotation_quaternion(), k)), a.origin.lerp(b.origin, k))
		camera.fov = lerpf(float(_ride["fov"]), camera.fov, k)
		if k >= 1.0:
			_ride = {}
	_cut = false


## the picture sits up for the words, but never so far that a head goes out at the top
func _head_room(tilt: float) -> float:
	var least := tilt
	var half := deg_to_rad(camera.fov) * 0.5
	var side := tan(half) * float(get_viewport().get_visible_rect().size.aspect()) if is_inside_tree() else 1.8
	for id: String in _who:
		if not (_who[id]["node"] as Node3D).is_visible_in_tree() or _who[id]["bones"] == null:
			continue
		var p := camera.global_transform.affine_inverse() * (face_of(id) + Vector3(0, 0.16, 0))
		if p.z > -0.25 or absf(p.x) > -p.z * side:
			continue
		if atan2(p.y - 0.16, -p.z) < half:         # the face is in the picture, so its hair is too
			least = minf(least, half * 0.9 - atan2(p.y, -p.z))
	least = maxf(least, 0.0)
	_tilt = least if _cut or _cam_t < 0.12 else lerpf(_tilt, least, 1.0 - exp(-get_process_delta_time() / 0.7))
	return _tilt


## {"fx": {"lens": .6, "focus": "john", "trip": [0, .7], "thin": [0, .8], "spread": [0, 9], "source": "stranger"}}:
## a number holds, a pair goes from the first to the second over the shot. Andy:
## "They shouldn't be full strength, but variable." So trip and thin are the
## most a shot may reach, never past FX_MOST, and what shows breathes under
## that: with the voice, with "heat" (0 calm .. 1 frantic, which also runs its
## clock faster) and with a slow swell of its own; the shader lets it gather in
## patches rather than cover the room.
## "mind": whose way of seeing the room this is, and how much of it (Andy,
## 2026-12-23: "Substrate is centered around FT. John, maybe things coming in
## and out of focus. The Stranger, psychedelic, but more red/Violet and black
## than rainbow."): {"mind": "frasier", "much": [0, 1]}. Anything a shot says
## itself goes over it.
const MINDS := {
	"frasier": {"thin": 0.18, "round": 1.0, "source": "frasier", "lens": 0.30, "heat": 0.35},
	"john": {"lens": 0.55, "rack": 0.75, "heat": 0.2},
	"stranger": {"trip": 0.20, "ember": 1.0, "source": "stranger", "lens": 0.25, "heat": 0.4},
}
const FX_MOST := {"lens": 0.7, "trip": 0.20, "thin": 0.18}      # Andy, 2026-12-24: "Subtle character shaders. No very obvious substrate running through the whole background. Hints. Not sledgehammers."

var _fx_was := {}

func _turn_fx(u: float) -> void:
	if pane == null:
		return
	var fx: Dictionary = (_shot.get("fx", {}) as Dictionary).duplicate()
	var much := 1.0
	if fx.has("mind") and MINDS.has(String(fx["mind"])):
		var m: Variant = fx.get("much", 0.8)
		much = lerpf(float(m[0]), float(m[1]), u) if m is Array else float(m)
		fx.merge(MINDS[String(fx["mind"])])
	var h: Variant = fx.get("heat", 0.35)
	var heat: float = lerpf(float(h[0]), float(h[1]), u) if h is Array else float(h)
	var d := minf(get_process_delta_time(), 0.1) if is_processing() else 1.0 / 15.0
	_fx_clock += d * lerpf(0.5, 2.6, heat)
	var swell := 0.5 + 0.32 * sin(_fx_clock * 0.53) + 0.18 * sin(_fx_clock * 0.31 + 1.7)
	var loud := 0.0
	if _track.has("curves") and _said < float(_track.get("len", 0.0)):
		for v: Variant in LipSync.sample(_track, _said).values():
			loud = maxf(loud, float(v))
	_stir = lerpf(_stir, clampf(swell * 0.55 + heat * 0.35 + loud * 0.35, 0.0, 1.0), 1.0 - exp(-2.2 * d))
	for k: String in ["lens", "trip", "thin", "spread"]:
		var v: Variant = fx.get(k, 30.0 if k == "spread" else 0.0)
		var x: float = lerpf(float(v[0]), float(v[1]), u) if v is Array else float(v)
		if FX_MOST.has(k):
			x = minf(x, float(FX_MOST[k])) * fx_level
		if k == "trip" or k == "thin":
			x *= lerpf(0.35, 1.0, _stir) * much
		if not (_cut and _ride.is_empty()):       # within one picture an effect comes and goes, it never jumps
			x = lerpf(float(_fx_was.get(k, x)), x, 1.0 - exp(-1.8 * d))
		_fx_was[k] = x
		pane.set_shader_parameter(k, x)
	var st_: Variant = fx.get("streams", 0.0)
	var streams: float = lerpf(float(st_[0]), float(st_[1]), u) if st_ is Array else float(st_)
	streams = lerpf(float(_fx_was.get("streams", 0.0)), streams, 1.0 - exp(-1.3 * d))       # it comes up before his eyes, also after a cut
	_fx_was["streams"] = streams
	if _place.has_method("set_material") and _place.call("set_material") != null:
		(_place.call("set_material") as ShaderMaterial).set_shader_parameter("streams", streams * fx_level)
	var worn: Array[Vector4] = [Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO]       # "worn": [[x, y, z, wide], …], where the substrate shows
	var spots: Array = fx.get("worn", [])
	for i in mini(spots.size(), 4):
		var at := _point((spots[i] as Array).slice(0, spots[i].size() - 1))
		worn[i] = Vector4(at.x, at.y, at.z, float(spots[i][-1]))
	pane.set_shader_parameter("worn", worn)
	if fx.has("source"):
		pane.set_shader_parameter("source", _point(fx["source"]))
	pane.set_shader_parameter("round_him", float(fx.get("round", 0.0)))
	if float(fx.get("round", 0.0)) > 0.5 and _who.has(String(fx.get("source", ""))):
		_touches(String(fx["source"]), d)
	pane.set_shader_parameter("ember", float(fx.get("ember", 0.0)))
	var sharp: float = camera.position.distance_to(_point(fx["focus"])) if fx.has("focus") else 3.0
	if fx.has("rack"):                          # the eye wanders: near, far, back to him, never quite in time
		var w := sin(_clock * 0.62) * 0.7 + sin(_clock * 0.27 + 0.8) * 0.5
		sharp *= exp(signf(w) * maxf(absf(w) - 0.25, 0.0) * float(fx["rack"]) * much)
	if not _cut:
		sharp = lerpf(float(_fx_was.get("focus", sharp)), sharp, 1.0 - exp(-3.0 * d))
	_fx_was["focus"] = sharp
	pane.set_shader_parameter("focus", sharp)
	_ring = fmod(_fx_clock * 2.0, 15.0)
	pane.set_shader_parameter("ring", _ring)
	pane.set_shader_parameter("clock", _fx_clock)
	pane.set_shader_parameter("beat", _stir)


## where somebody touches the place: under his hands when they rest on something,
## under his feet, along the way he came. Each spot goes out a few seconds after he leaves it.
const TOUCH_GOES := 2.6
var _marks_: Array = []                    # [place, fresh]
var _mark_of := ""

func _touches(id: String, d: float) -> void:
	if _mark_of != id or _cut and _marks_.is_empty():
		_marks_.clear()
		_mark_of = id
	for m: Array in _marks_:
		m[1] = float(m[1]) - d / TOUCH_GOES
	var b: RefCounted = _who[id]["body"]
	var by: Transform3D = (_who[id]["bones"] as Skeleton3D).global_transform
	var home: Vector3 = (_who[id]["node"] as Node3D).global_position
	for bone: String in ["fing1_l", "fing1_r", "foot_l", "foot_r"]:
		var p: Vector3 = by * (b.call("where", bone) as Vector3)
		var under := home.y if bone.begins_with("foot") else top_at(p)
		var off := p.y - under - (0.07 if bone.begins_with("foot") else 0.02)
		if under <= 0.01 and not bone.begins_with("foot") or off < -0.06 or off > 0.14:
			continue
		var close := 1.0 - 0.5 * smoothstep(0.03, 0.14, off)      # over it, not on it: less
		p.y = under
		var kept := false
		for m: Array in _marks_:
			if (m[0] as Vector3).distance_to(p) < 0.09:
				m[1] = maxf(float(m[1]), minf(close, float(m[1]) + d / TOUCH_GOES + d * 1.2))      # it comes up slowly, too
				kept = true
				break
		if not kept and _marks_.size() < 12:
			_marks_.append([p, 0.35 if not _cut else close])
	_marks_ = _marks_.filter(func(m: Array) -> bool: return float(m[1]) > 0.0)
	var t: Array[Vector4] = []
	for i in 12:
		t.append(Vector4(_marks_[i][0].x, _marks_[i][0].y, _marks_[i][0].z, _marks_[i][1]) if i < _marks_.size() else Vector4.ZERO)
	pane.set_shader_parameter("touch", t)


func _point(p: Variant) -> Vector3:
	if p is String:
		return face_of(p)
	if p is Array and (p as Array).size() == 4:          # ["john", dx, dy, dz], or a thing somebody holds: ["phone", dx, dy, dz]
		if _props.has(String(p[0])):
			var it: Vector3 = (_props[String(p[0])] as Node3D).global_position
			if OS.has_environment("MM_WHERE"):
				print("[where] %s %s" % [p[0], it])
			return it + Vector3(p[1], p[2], p[3])
		return face_of(String(p[0])) + Vector3(p[1], p[2], p[3])
	return _v(p)


static func _v(a: Variant) -> Vector3:
	return a if a is Vector3 else Vector3(a[0], a[1], a[2])


static func _color(a: Array) -> Color:
	return Color(a[0], a[1], a[2])
