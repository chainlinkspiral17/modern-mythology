extends SubViewportContainer
## StageView — a whole scene of the novel played inside a painted place
## (draft 1, 2026-12-24). resources/stages/<scene id>.json gives each node its
## shots and what people do in them; the place, its lamps and its cast come
## from resources/stages/sets/<set>.json, so four scenes in one diner share
## one. The game shows this in place of the 3D view while such a file and its
## splat are there, and falls back to that view when they are not.
## Andy: "get ch 0,1 fully staged and directed within the splats."

const SplatStage := preload("res://scripts/vn/SplatStage.gd")
const Portrait3D := preload("res://scripts/vn/Portrait3D.gd")
const PEOPLE := preload("res://assets/shaders/stage_people.gdshader")
## what a portrait has at rest, a little more of it: a figure is smaller here than a face that fills the page
const AMOUNT := 0.85
const MORE := {"look_ink": 2.7, "look_ink_thr": 0.86, "look_hatch": 2.5, "look_cel": 3.4, "look_bands": 1.15, "look_wash": 1.15, "look_bleed": 0.6, "look_crush": 0.0, "look_contrast": 0.945}
const DIR := "res://resources/stages/"

var stage: Node3D
var set_name_ := ""
var beats: Dictionary = {}
var _view := SubViewport.new()
var people := ShaderMaterial.new()           ## the portraits' drawn look, on the people only
var people_level := 1.0
const SAT := 1.02
var _drawn := {}
var _fresh := true
var tune := {}                               ## tools only: laid over the look


## {"set": …, "beats": {"4": [shot, …]}, "from": 3} or {} when the scene has none
static func plan(scene_id: String) -> Dictionary:
	var path := DIR + scene_id + ".json"
	if not FileAccess.file_exists(path):
		return {}
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not d is Dictionary or not (d as Dictionary).has("beats"):
		return {}
	return _with_set(d)


## a scene that goes from place to place (2026-12-26): "acts" in its file, each from a node on: a set with its
## beats, or a way through a painted street ("opening": a file PlaceOpening.gd plays). [] when it has none
static func acts(scene_id: String) -> Array:
	var path := DIR + scene_id + ".json"
	if not FileAccess.file_exists(path):
		return []
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return d["acts"] if d is Dictionary and (d as Dictionary).has("acts") else []


## what plan() gives, for one act; {} where something of it is not on this disk
static func act(a: Dictionary) -> Dictionary:
	if a.has("opening"):
		return {"beats": {}, "from": 1 << 30, "opening": String(a["opening"]), "start": int(a["from"])}
	return _with_set(a.duplicate())


static func _with_set(d: Dictionary) -> Dictionary:
	var name_ := String(d["set"])
	var s: Variant = JSON.parse_string(FileAccess.get_file_as_string(DIR + "sets/" + name_ + ".json"))
	if not s is Dictionary:
		return {}
	if (s as Dictionary).has("rooms"):           # every picture of the room, or none of it
		if OS.get_environment("MM_NO_PAINTED") == "1":
			return {}
		for n: String in s["rooms"]["pictures"]:
			var pic: Dictionary = s["rooms"]["pictures"][n]
			if not SplatStage.PaintedRoom.there(String(pic.get("place", s["rooms"]["place"])), String(pic.get("as", n))):
				return {}
	elif not (FileAccess.file_exists(String(s["splat"])) or FileAccess.file_exists(String(s["splat"]).replace(".walk.bin", ".set.bin"))):
		return {}
	for n: String in s.get("wings", {}):          # and the outside, where the chapter goes there
		var laid: Array = (s["wings"][n] as Dictionary).get("laid", [])
		if laid.size() == 2 and (s as Dictionary).has("rooms") and not SplatStage.PaintedSet.there(String(laid[0]), String(laid[1])):
			return {}
		if (s["wings"][n] as Dictionary).has("real") and bool(s.get("wings_only", false)) and not SplatStage.RealPlace.there(String(s["wings"][n]["real"])):
			return {}
		if (s["wings"][n] as Dictionary).has("relief") and not SplatStage.ReliefSet.there(String(s["wings"][n]["relief"][0]), String(s["wings"][n]["relief"][1])):
			return {}
	for who: String in s.get("cast", {}):         # and everybody in it: Andy's figures come from the Drive (tools/splat/chapter_files.py), so one can be missing
		if not ResourceLoader.exists(SplatStage.figure(String(s["cast"][who]["model"]))):
			return {}
	d["set_name"] = name_
	d["set"] = s
	return d


func _init() -> void:
	stretch = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_view.own_world_3d = true
	_view.msaa_3d = Viewport.MSAA_4X
	_view.audio_listener_enable_3d = true      # the jukebox is louder when the camera is beside it
	_view.transparent_bg = true                # the alpha says who is a person (stage_mark.gdshader)
	people.shader = PEOPLE
	material = people
	_view.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	add_child(_view)
	# a copy of the last picture drawn, so that a cut can let it go softly
	var shelf := Node.new()                    # a container shows every view that is its own child: this one is not
	add_child(shelf)
	_copy.transparent_bg = true
	_copy.disable_3d = true
	_copy.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	shelf.add_child(_copy)
	var glass := TextureRect.new()
	glass.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	glass.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	glass.texture = _view.get_texture()
	var plain := ShaderMaterial.new()
	plain.shader = Shader.new()
	plain.shader.code = "shader_type canvas_item; render_mode blend_disabled, unshaded; void fragment() { COLOR = textureLod(TEXTURE, UV, 0.0); }"
	glass.material = plain
	_copy.add_child(glass)
	_was.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_was.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_was.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_was.texture = _copy.get_texture()
	_was.visible = false
	add_child(_was)


func show_plan(p: Dictionary) -> bool:
	beats = p["beats"]
	if stage != null and set_name_ == String(p["set_name"]):
		return true                              # the same room as the scene before: nobody moves
	set_name_ = String(p["set_name"])
	if not raise(p["set"], true):
		return false
	var first := -1                              # a line or two can pass before the first shot: stand where it will stand
	for k: String in beats:
		if (first < 0 or int(k) < first) and not (beats[k] as Array).is_empty() and beats[k][0].has("from"):
			first = int(k)
	if first >= 0:
		stage.call("prime", beats[str(first)][0])
	return true


## the place, its lamps and its people; `quiet`: the game plays the sounds itself
func raise(spec: Dictionary, quiet: bool) -> bool:
	if stage != null:
		stage.queue_free()
	stage = SplatStage.new()
	stage.set("quiet", quiet)
	stage.set("talk_room", 0.075 if quiet else 0.0)
	_view.add_child(stage)
	stage.connect("cut_to", _on_cut)
	if not bool(stage.call("open", spec)):
		return false
	_brush_most = float(spec.get("brush_most", 2.2))
	_find_looks(spec)
	_drawn_once()
	return true


## The first picture ever drawn of a figure can lack the face: its moving skin is only made ready while it is drawn. So everybody is
## drawn once before anybody looks, close before the camera, and put back.
func _drawn_once() -> void:
	var eye: Camera3D = stage.get("camera")
	var who: Dictionary = stage.get("_who")
	if eye == null or who.is_empty() or not is_inside_tree():
		return
	var was := {}
	for id: String in who:
		var n: Node3D = who[id]["node"]
		was[id] = [n.visible, n.global_transform]
		n.global_position = eye.global_position - eye.global_basis.z * 3.0 + Vector3.DOWN * 1.2
		n.visible = true
	RenderingServer.force_draw(false)
	for id: String in was:
		(who[id]["node"] as Node3D).visible = was[id][0]
		(who[id]["node"] as Node3D).global_transform = was[id][1]


## finer than shown, for films
func fine(k: float) -> void:
	_view.scaling_3d_scale = k


## the picture before the cut stays a moment and goes
var _copy := SubViewport.new()
var _was := TextureRect.new()
var _going := 0.0
var _gone := 1.0
var soft := true                             ## stills want the new picture at once

func _on_cut(over: float) -> void:
	_fresh = true
	if not soft or over <= 0.0 or _copy.size != _view.size:
		_was.visible = false
		return
	if _gone < 0.5 and _was.visible:             # a cut on the heels of a cut: the first picture is still going
		return
	_copy.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_was.material = people.duplicate()
	(_was.material as ShaderMaterial).set_shader_parameter("over", 1.0)
	_was.visible = true
	_going = over
	_gone = 0.0


func _let_go(delta: float) -> void:
	if _copy.size != _view.size:
		_copy.size = _view.size
	if not _was.visible:
		return
	_gone += minf(delta, 0.12) / _going
	if _gone >= 1.0:
		_was.visible = false
		_copy.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		return
	(_was.material as ShaderMaterial).set_shader_parameter("over", 1.0 - smoothstep(0.0, 1.0, _gone))


var _brush_most := 2.2                       ## "brush_most" in the set: how coarse the brush may get on a big face. At 3440 x 1440 a close face is 900 pixels tall, and 2.2 tears the rims of glasses and every lock of hair; 0.75 keeps them whole
var _face := 0.0                             # how tall the brush last took the face to be

func _process(delta: float) -> void:
	_let_go(delta)
	if stage == null or stage.get("camera") == null:
		return
	var d: Dictionary = stage.call("drawn")
	var set_: Dictionary = Portrait3D.LOOK_BASE.duplicate()
	set_.merge(Portrait3D.SHADING_DEFAULT["look"], true)
	set_.merge(d["look"], true)
	set_["look_temp"] = 0.0                    # the stage's own lamps give the warmth
	set_["look_sat"] = SAT                     # and a mood doesn't change anybody's colour: John alone was paler than John beside Frasier
	set_["look_contrast"] = Portrait3D.LOOK_BASE["look_contrast"]
	for k: String in MORE:
		set_[k] = float(set_[k]) * float(MORE[k])
	set_.merge(tune, true)
	var slow := 1.0 if _fresh or not soft else 1.0 - exp(-1.6 * minf(delta, 0.1))      # another face coming into the picture changes the hand that draws it, but not at once
	var cut := _fresh
	_fresh = false
	for k: String in set_:
		_drawn[k] = lerpf(float(_drawn.get(k, set_[k])), float(set_[k]), slow)
		set_[k] = _drawn[k]
		people.set_shader_parameter(k, set_[k])
	people.set_shader_parameter("look", AMOUNT * people_level)
	# one brush for everybody: fine enough for the smallest face that matters, or its eyes run together
	var face := clampf(float(d["small"]), float(d["tall"]) * 0.35, float(d["tall"])) * _view.size.y
	if float(d["tall"]) <= 0.0 and not cut:      # the face has gone out of the picture and the camera runs on: the same hand goes on drawing
		face = _face
	_face = face
	people.set_shader_parameter("reach", clampf(face / 300.0, 0.35, _brush_most) * float((stage.get("_shot") as Dictionary).get("fine", 1.0)))      # "fine": a shot of writing or a hand, with a face half in it
	var far := 1.0 - smoothstep(60.0, 190.0, face)
	people.set_shader_parameter("look_ink", float(set_["look_ink"]) * lerpf(1.0, 0.55, far))
	people.set_shader_parameter("look_wash", float(set_["look_wash"]) * lerpf(1.0, 0.5, far))


## everybody where they are by this node: a loaded save, a skip, a scene begun halfway
func settle(node: int) -> void:
	for i in node:
		if beats.has(str(i)):
			stage.call("leap", beats[str(i)])


## `held`: its first picture is put up and waits; the line calls it again, or let_go()
func on_node(node: int, held := false) -> void:
	if node == _shown_as:                    # the chapter has opened on it
		return
	if node == _waits:
		if not held:
			let_go()
		return
	if node < _waits and not beats.has(str(node)):      # a bg or a music node on the way to it
		return
	_waits = node if held else -1
	if beats.has(str(node)):
		stage.set("held", held)
		stage.call("run", beats[str(node)])
	elif not held:
		stage.call("go_on")
	var n := 0
	for k in range(node, node + 14):             # the pictures of the next few lines
		if beats.has(str(k)) and n < 6:
			stage.call("ahead", beats[str(k)])
			n += 1


var _waits := -1                             # the line whose picture is up before it speaks
var _shown_as := -1                          # the beat the chapter has opened on, which is not played twice


## the picture a scene has under its own head, before anybody speaks: where a card used to stand over it
func head(first: int) -> int:
	for k in maxi(first, 0):
		if beats.has(str(k)):
			return k
	return -1


## shots of the scene's own before its first line ("open", see GameEngine.gd); they wait for let_go()
func open_on(shots: Array, was := -1) -> void:
	_waits = -1
	_shown_as = was
	stage.call("ahead", shots)
	stage.set("held", true)
	stage.call("run", shots)


func let_go() -> void:
	_waits = -1
	if stage != null:
		stage.call("go_on")


## see SplatStage.slots
func slots() -> Array:
	return stage.call("slots") if stage != null else []


func hear(track: Dictionary, who: String, at: Callable) -> void:
	stage.call("hear", track, who, at)


# ── LOOK (J, pad Y) ─────────────────────────────────────────────
# Andy, 2026-12-24: "We need to fix the look sections so they work again." The
# look steered the old 3D view, which stands dark behind the stage. Now the
# stage answers for itself, by the names GameEngine knows from VnDirector: the
# pictures that hang in the room, where they are on this disk, and the things
# its set file names ("looks": name, from, look, fov).
const HeroArtScript := preload("res://scripts/vn/HeroArt.gd")
const LOOK_FOV := 26.0
var _looks: Array = []
var _look_i := 0


func _find_looks(spec: Dictionary) -> void:
	_looks = []
	if String(spec.get("locale", "")) != "":
		var wall := Node3D.new()
		stage.add_child(wall)
		HeroArtScript.apply(wall, String(spec["locale"]), String(spec.get("preset", "")))
		if wall.get_node_or_null("ArtExposure") != null:
			wall.get_node("ArtExposure").free()
		for pv: Variant in HeroArtScript.placements():
			var p: Dictionary = pv
			var q := p["quad"] as MeshInstance3D
			q.visible = false                      # the painting has its own idea of it; close to, it is the picture itself
			var size: Vector2 = p["size"]
			if not bool(p.get("inspect", false)) or maxf(size.x, size.y) > 4.0:
				continue
			var m := StandardMaterial3D.new()
			m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			m.albedo_texture = HeroArtScript._texture(String(p["stem"]))
			m.albedo_color = Color(0.86, 0.80, 0.70)
			q.material_override = m
			var out := q.global_transform.basis.z.normalized()
			q.position += out * 0.012
			var far := clampf(maxf(size.y, size.x * 0.62) / 0.72 * 0.5 / tan(deg_to_rad(LOOK_FOV) * 0.5), 0.35, 5.0)
			var eye := q.global_position + (out.rotated(Vector3.UP, 0.12) + Vector3(0, 0.05, 0)).normalized() * far
			_looks.append({"name": p["name"], "slug": p["slug"], "from": eye, "look": q.global_position, "fov": LOOK_FOV, "quad": q})
	for l: Dictionary in spec.get("looks", []):
		_looks.append(l)


# in a place that is really there the look is a walk (Stroll.gd)
const Stroll := preload("res://scripts/vn/Stroll.gd")
func _walks() -> bool:
	return stage != null and stage.has_method("real_here") and not Stroll.of(String(stage.call("real_here"))).is_empty()


func _input(event: InputEvent) -> void:
	if stage != null and stage.get("stroll") != null:
		stage.get("stroll").turn(event)


func stillness_hint() -> String:
	if stage != null and stage.get("stroll") != null:
		return Stroll.hint()
	return ""


func stillness_available() -> bool:
	return stage != null and (_walks() or not _looks.is_empty())


## the nearest to where the camera is looking comes first
func enter_stillness() -> Dictionary:
	if not stillness_available():
		return {}
	if _walks():
		var s := Stroll.new()
		if s.begin(String(stage.call("real_here")), stage.get("camera")):
			stage.set("stroll", s)
		return {"name": ""}
	var city: Node3D = stage.get("city")
	if city != null:                           # the places on the model city that are up just now, in place of the painted ones
		_looks = _looks.filter(func(l: Dictionary) -> bool: return not l.has("spot")) + (city.call("looks") as Array)
	var cam: Camera3D = stage.get("camera")
	var ahead := -cam.global_transform.basis.z
	var far := func(l: Dictionary) -> float:
		var to: Vector3 = SplatStage._v(l["look"]) - cam.global_position
		return to.length() * (1.6 - to.normalized().dot(ahead))
	_looks.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return far.call(a) < far.call(b))
	_look_i = 0
	return step_stillness(0)


func step_stillness(dir: int) -> Dictionary:
	if stage.get("stroll") != null:
		return {}
	_look_i = posmod(_look_i + dir, _looks.size())
	var l: Dictionary = _looks[_look_i]
	for o: Dictionary in _looks:
		if o.has("quad"):
			(o["quad"] as Node3D).visible = o == l
	stage.call("look_at_thing", l)
	return l


func exit_stillness() -> void:
	if stage.get("stroll") != null:
		stage.get("stroll").end()
		stage.set("stroll", null)
		return
	for o: Dictionary in _looks:
		if o.has("quad"):
			(o["quad"] as Node3D).visible = false
	stage.call("look_at_thing", {})


func stillness_count() -> int:
	if stage != null and stage.get("stroll") != null:
		return 1
	return _looks.size()


func stillness_index() -> int:
	return _look_i
