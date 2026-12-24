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
var tune := {}                               ## tools only: laid over the look


## {"set": …, "beats": {"4": [shot, …]}, "from": 3} or {} when the scene has none
static func plan(scene_id: String) -> Dictionary:
	var path := DIR + scene_id + ".json"
	if not FileAccess.file_exists(path):
		return {}
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not d is Dictionary or not (d as Dictionary).has("beats"):
		return {}
	var name_ := String(d["set"])
	var s: Variant = JSON.parse_string(FileAccess.get_file_as_string(DIR + "sets/" + name_ + ".json"))
	if not s is Dictionary or not FileAccess.file_exists(String(s["splat"])):
		return {}
	d["set_name"] = name_
	d["set"] = s
	return d


func _init() -> void:
	stretch = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_view.own_world_3d = true
	_view.transparent_bg = true                # the alpha says who is a person (stage_mark.gdshader)
	people.shader = PEOPLE
	material = people
	_view.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	add_child(_view)


func show_plan(p: Dictionary) -> bool:
	beats = p["beats"]
	if stage != null and set_name_ == String(p["set_name"]):
		return true                              # the same room as the scene before: nobody moves
	set_name_ = String(p["set_name"])
	return raise(p["set"], true)


## the place, its lamps and its people; `quiet`: the game plays the sounds itself
func raise(spec: Dictionary, quiet: bool) -> bool:
	if stage != null:
		stage.queue_free()
	stage = SplatStage.new()
	stage.set("quiet", quiet)
	stage.set("talk_room", 0.075 if quiet else 0.0)
	_view.add_child(stage)
	return bool(stage.call("open", spec))


## finer than shown, for films
func fine(k: float) -> void:
	_view.scaling_3d_scale = k


func _process(_delta: float) -> void:
	if stage == null or stage.get("camera") == null:
		return
	var d: Dictionary = stage.call("drawn")
	var set_: Dictionary = Portrait3D.LOOK_BASE.duplicate()
	set_.merge(Portrait3D.SHADING_DEFAULT["look"], true)
	set_.merge(d["look"], true)
	set_["look_temp"] = 0.0                    # the stage's own lamps give the warmth
	for k: String in MORE:
		set_[k] = float(set_[k]) * float(MORE[k])
	set_.merge(tune, true)
	for k: String in set_:
		people.set_shader_parameter(k, set_[k])
	people.set_shader_parameter("look", AMOUNT * people_level)
	# one brush for everybody: fine enough for the smallest face that matters, or its eyes run together
	var face := clampf(float(d["small"]), float(d["tall"]) * 0.35, float(d["tall"])) * _view.size.y
	people.set_shader_parameter("reach", clampf(face / 300.0, 0.35, 2.2))
	var far := 1.0 - smoothstep(60.0, 190.0, face)
	people.set_shader_parameter("look_ink", float(set_["look_ink"]) * lerpf(1.0, 0.55, far))
	people.set_shader_parameter("look_wash", float(set_["look_wash"]) * lerpf(1.0, 0.5, far))


## everybody where they are by this node: a loaded save, a skip, a scene begun halfway
func settle(node: int) -> void:
	for i in node:
		if beats.has(str(i)):
			stage.call("leap", beats[str(i)])


func on_node(node: int) -> void:
	if beats.has(str(node)):
		stage.call("run", beats[str(node)])


## see SplatStage.slots
func slots() -> Array:
	return stage.call("slots") if stage != null else []


func hear(track: Dictionary, who: String, at: Callable) -> void:
	stage.call("hear", track, who, at)
