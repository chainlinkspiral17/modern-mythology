extends Node3D
## HandsRoom — the basics of hands and arms, one at a time, to be walked round (draft 1, 2027-01-01).
##
## Andy: "starting nailing basic hand and arm movement. get this right. it's never been fixed and never looked right."
## One person, a table, a chair, a door, and the things a hand meets in these chapters. Each move goes round and round while
## the camera is moved with the mouse or the pad: what doesn't hold up here doesn't go into a chapter.
##   Main menu, THE HANDS ROOM; or: bash godot/tools/play.sh hands
## The moves are HandPlay.gd's, the grips resources/figures/real_hands.json (tools/figure/hands/grips.py).

const PORTRAIT := preload("res://scenes/vn/Portrait3D.tscn")
const HandPlay := preload("res://scripts/vn/HandPlay.gd")
const BodyPlay := preload("res://scripts/vn/BodyPlay.gd")
const Fingers := preload("res://scripts/vn/Fingers.gd")
const StageProps := preload("res://scripts/vn/StageProps.gd")
const MENU := "res://scenes/menu/MainMenu.tscn"

const WHO := "res://assets/3d/characters/heroes/hands/quentin_paul_live.glb"
const EDGE := 0.31                    # where the table begins, from where he sits
const TOP := 0.740                    # the table's height
const SEAT := 0.455
const MOVES := [
	["Arms at rest, standing", "_m_stand", "body"], ["Arms at rest, sitting", "_m_sit", "body"],
	["Open, relax, close", "_m_open", "r"], ["Thumb to each finger", "_m_thumb", "r"], ["Point", "_m_point", "r"],
	["Reach for a card and come back", "_m_reach", "r"], ["Hands on the table", "_m_table", "both"],
	["Glass: take it, drink, set it down", "_m_glass", "r"], ["Mug: by its handle, drink, set it down", "_m_mug", "r"],
	["Phone: raise it, read, lower it", "_m_phone", "r"], ["Pen: write a line", "_m_pen", "r"],
	["Plate: carry it, offer it", "_m_plate", "r"], ["Door handle: press, open, let go", "_m_door", "r"],
	["Talking with the hands", "_m_talk", "both"],
]

var body: RefCounted
var bones: Skeleton3D
var hands: RefCounted
var cam: Camera3D
var at := 0                           ## which move
var clock := 0.0                      ## how far into it
var _holder: Node3D
var _portrait: Node
var _plan: Array = []                 # [when, what to do]
var _done := 0
var _long := 8.0
var _look: Variant = null             # where the head and eyes go, in the room
var _aim := Vector2.ZERO
var _aim_to := Vector2.ZERO
var _eyes := Vector2.ZERO
var _things := {}
var _sits: Node3D
var _table: Node3D
var _door: Node3D
var _fill: OmniLight3D
var _lever: Node3D
var _palm: Node3D
var _leaf: Node3D
# the camera
var yaw := 0.5
var pitch := -0.12
var far := 0.95
var _far_now := 0.95
var focus := "r"
var _focus_at := Vector3(0, 1.1, 0.2)
var slow := 1.0
var held_still := false
var _drag := false
var _pan := Vector3.ZERO
var _ui: CanvasLayer
var _name: Label
var _hint: Label
var _pad: Control


func _ready() -> void:
	add_to_group("trip_local")                # the game's own full-screen looks stay off
	add_to_group("wide_ready")
	get_window().content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND
	_light_up()
	_furnish()
	if not ResourceLoader.exists(WHO):         # his new hands come from the Drive (tools/splat/files/hands_room.json)
		_write()
		_name.text = "The figure for this room isn't on this machine yet. Start the game once with play.sh, which fetches it."
		_hint.text = "Back: Esc or B"
		set_process(false)
		return
	_bring(WHO)
	_write()
	choose(0)


# ── the room ──
func _light_up() -> void:
	var we := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.21, 0.20, 0.19)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.70, 0.74, 0.82)
	e.ambient_light_energy = 0.30
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	we.environment = e
	add_child(we)
	var sun := DirectionalLight3D.new()       # a tall window, to his left and a little before him
	sun.rotation = Vector3(-0.80, 0.75, 0)
	sun.light_color = Color(1.0, 0.94, 0.86)
	sun.light_energy = 0.66
	sun.shadow_enabled = true
	sun.shadow_blur = 1.6
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 5.0
	add_child(sun)
	var back := DirectionalLight3D.new()
	back.rotation = Vector3(-0.35, 3.7, 0)
	back.light_color = Color(0.74, 0.83, 1.0)
	back.light_energy = 0.26
	add_child(back)
	_fill = OmniLight3D.new()                  # from the room behind him, for what he does at the door
	_fill.position = Vector3(0.9, 1.7, -0.3)
	_fill.light_color = Color(1.0, 0.93, 0.85)
	_fill.light_energy = 0.9
	_fill.omni_range = 2.6
	add_child(_fill)
	cam = Camera3D.new()
	cam.fov = 32.0
	cam.near = 0.02
	add_child(cam)


static func _mat(c: Color, rough := 0.7, metal := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	m.metallic = metal
	return m


static func _wood(c: Color, scale := 1.0) -> StandardMaterial3D:
	var m := _mat(c, 0.55)
	var n := FastNoiseLite.new()
	n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	n.frequency = 0.012
	n.domain_warp_enabled = true
	n.domain_warp_amplitude = 18.0
	var g := Gradient.new()
	g.set_color(0, Color(0.72, 0.68, 0.64))
	g.set_color(1, Color(1.06, 1.03, 1.0))
	var t := NoiseTexture2D.new()
	t.width = 512
	t.height = 512
	t.seamless = true
	t.noise = n
	t.color_ramp = g
	m.albedo_texture = t
	m.uv1_triplanar = true
	m.uv1_scale = Vector3(1.2, 9.0, 9.0) * scale
	return m


static func _box(to: Node3D, size: Vector3, p: Vector3, m: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = size
	mi.mesh = b
	mi.material_override = m
	mi.position = p
	to.add_child(mi)
	return mi


## a shape turned on a lathe: [[how wide, how high], …] from the middle of its foot, round and smooth
static func _turned(line: Array, m: Material, sides := 64) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in line.size():
		var a := Vector2(line[maxi(i - 1, 0)][0], line[maxi(i - 1, 0)][1])
		var b := Vector2(line[mini(i + 1, line.size() - 1)][0], line[mini(i + 1, line.size() - 1)][1])
		var d := (b - a).normalized()
		for j in sides + 1:
			var w := TAU * j / sides
			st.set_normal(Vector3(cos(w) * d.y, -d.x, sin(w) * d.y))
			st.set_uv(Vector2(float(j) / sides, float(i) / line.size()))
			st.add_vertex(Vector3(cos(w) * float(line[i][0]), line[i][1], sin(w) * float(line[i][0])))
	for i in line.size() - 1:
		for j in sides:
			var q := i * (sides + 1) + j
			for v: int in [q, q + 1, q + sides + 1, q + 1, q + sides + 2, q + sides + 1]:
				st.add_index(v)
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = m
	return mi


var _wet: Array = []                     # [node, its material, how high it stands when level]

## what is in a glass stays level while the glass is tipped: everything over its surface is left out, and the far inside is drawn as that surface
func _liquid(line: Array, high: float, c: Color, thick: float) -> MeshInstance3D:
	var sh := Shader.new()
	sh.code = """shader_type spatial;
render_mode cull_disabled, blend_mix, depth_draw_always;
uniform vec4 tint : source_color;
uniform float level;
varying vec3 at;
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	if (at.y > level) discard;
	ALBEDO = tint.rgb;
	ALPHA = tint.a;
	ROUGHNESS = 0.08;
	SPECULAR = 0.5;
	if (!FRONT_FACING) NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
}"""
	var m := ShaderMaterial.new()
	m.shader = sh
	m.render_priority = 1
	m.set_shader_parameter("tint", Color(c.r, c.g, c.b, thick))
	var mi := _turned(line, m)
	_wet.append([mi, m, high])
	return mi


## a round bar along a way
static func _bar(way: Array, r: float, m: Material, sides := 16) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var side := Vector3.ZERO
	for i in way.size():
		var d: Vector3 = ((way[mini(i + 1, way.size() - 1)] as Vector3) - (way[maxi(i - 1, 0)] as Vector3)).normalized()
		if side == Vector3.ZERO:
			side = d.cross(Vector3(0.13, 0.27, 0.95)).normalized()
		side = (side - d * side.dot(d)).normalized()
		var up := d.cross(side)
		for j in sides + 1:
			var w := TAU * j / sides
			var n := side * cos(w) + up * sin(w)
			st.set_normal(n)
			st.add_vertex((way[i] as Vector3) + n * r)
	for i in way.size() - 1:
		for j in sides:
			var q := i * (sides + 1) + j
			for v: int in [q, q + sides + 1, q + 1, q + 1, q + sides + 1, q + sides + 2]:
				st.add_index(v)
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = m
	return mi


func _furnish() -> void:
	var floor_ := _wood(Color(0.30, 0.25, 0.21), 0.35)
	_box(self, Vector3(9, 0.1, 9), Vector3(0, -0.05, 0), floor_)
	var wall := _mat(Color(0.47, 0.46, 0.43), 0.95)
	_box(self, Vector3(9, 3.2, 0.1), Vector3(0, 1.6, -2.2), wall)
	_box(self, Vector3(9, 0.14, 0.02), Vector3(0, 0.07, -2.14), _mat(Color(0.30, 0.28, 0.25), 0.8))
	_sits = Node3D.new()
	add_child(_sits)
	var oak := _wood(Color(0.34, 0.245, 0.17))
	_table = Node3D.new()
	_sits.add_child(_table)
	_box(_table, Vector3(1.5, 0.036, 0.72), Vector3(0, TOP - 0.018, EDGE + 0.36), oak)
	for x: float in [-0.69, 0.69]:
		for z: float in [0.33, 0.93]:
			_box(_table, Vector3(0.055, TOP - 0.036, 0.055), Vector3(x, (TOP - 0.036) * 0.5, z), oak)
	_box(_table, Vector3(1.36, 0.07, 0.02), Vector3(0, TOP - 0.071, EDGE + 0.66), oak)
	var seat_ := _wood(Color(0.24, 0.17, 0.12))
	_box(_sits, Vector3(0.46, 0.035, 0.44), Vector3(0, SEAT - 0.0175, -0.02), seat_)
	for x: float in [-0.20, 0.20]:
		_box(_sits, Vector3(0.036, SEAT - 0.035, 0.036), Vector3(x, (SEAT - 0.035) * 0.5, 0.17), seat_)
		_box(_sits, Vector3(0.036, 0.94, 0.036), Vector3(x, 0.47, -0.235), seat_)
	for y: float in [0.66, 0.78, 0.90]:
		_box(_sits, Vector3(0.40, 0.055, 0.018), Vector3(0, y, -0.235), seat_)
	# a door in its frame, to his right
	_door = Node3D.new()
	add_child(_door)
	_door.position = Vector3(-0.20, 0, 0.53)
	var paint := _mat(Color(0.36, 0.40, 0.39), 0.6)
	var frame := _mat(Color(0.62, 0.60, 0.55), 0.7)
	for x: float in [-0.94, 0.09]:
		_box(_door, Vector3(0.09, 2.14, 0.13 if x < 0.0 else 0.04), Vector3(x, 1.07, 0), frame)
	_box(_door, Vector3(1.12, 0.09, 0.13), Vector3(-0.425, 2.185, 0), frame)
	_leaf = Node3D.new()                       # it hangs on its far side and opens toward him
	_door.add_child(_leaf)
	_leaf.position = Vector3(-0.89, 0, 0)
	_box(_leaf, Vector3(0.925, 2.12, 0.042), Vector3(0.4675, 1.065, 0), paint)
	for y: float in [0.55, 1.52]:
		_box(_leaf, Vector3(0.66, 0.80 if y < 1.0 else 0.84, 0.012), Vector3(0.4675, y, -0.022), _mat(Color(0.33, 0.37, 0.36), 0.6))
	var brass := _mat(Color(0.72, 0.56, 0.30), 0.32, 0.85)
	_box(_leaf, Vector3(0.046, 0.19, 0.006), Vector3(0.865, 1.03, -0.024), brass)
	_lever = Node3D.new()                      # its own middle is the middle of the bar; it turns about the spindle
	_leaf.add_child(_lever)
	var bar: Array = []
	for i in 17:
		var k := i / 16.0
		bar.append(Vector3(lerpf(0.066, -0.066, k), 0, 0))
	_lever.add_child(_bar(bar, 0.0095, brass))
	for x: float in [-0.066, 0.066]:
		var knob := MeshInstance3D.new()
		var sp := SphereMesh.new()
		sp.radius = 0.0095
		sp.height = 0.019
		knob.mesh = sp
		knob.material_override = brass
		knob.position.x = x
		_lever.add_child(knob)
	_lever.add_child(_bar([Vector3(0.060, 0, 0), Vector3(0.060, 0, 0.032)], 0.0085, brass))
	_palm = Node3D.new()                       # a round bar is the same all round: this is how a hand comes down on it
	_lever.add_child(_palm)
	_palm.rotation.x = 1.72
	_turn_lever(0.0)
	_make_things()


func _turn_lever(a: float) -> void:
	var b := Basis(Vector3(0, 0, 1), a)        # pressed down: its free end sinks
	_lever.transform = Transform3D(b, Vector3(0.865, 1.03, -0.056) - b * Vector3(0.060, 0, 0))


func _make_things() -> void:
	var clear := StandardMaterial3D.new()
	clear.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	clear.albedo_color = Color(0.80, 0.88, 0.92, 0.20)
	clear.roughness = 0.04
	clear.metallic_specular = 0.9
	clear.cull_mode = BaseMaterial3D.CULL_DISABLED
	clear.render_priority = 2
	var glass := Node3D.new()
	glass.add_child(_turned([[0.0, 0.0], [0.031, 0.0], [0.033, 0.002], [0.038, 0.105], [0.0375, 0.1062], [0.0362, 0.105], [0.0318, 0.012], [0.0, 0.010]], clear))
	glass.add_child(_liquid([[0.0, 0.0105], [0.0312, 0.0125], [0.0358, 0.104], [0.0, 0.104]], 0.046, Color(0.62, 0.30, 0.08), 0.72))
	_things["tumbler"] = glass
	var clay := _mat(Color(0.20, 0.30, 0.40), 0.38)
	var mug := Node3D.new()
	mug.add_child(_turned([[0.0, 0.0], [0.037, 0.0], [0.040, 0.003], [0.042, 0.093], [0.0405, 0.0955], [0.0385, 0.093], [0.0365, 0.010], [0.0, 0.008]], clay))
	mug.add_child(_liquid([[0.0, 0.0085], [0.0362, 0.0105], [0.0381, 0.0925], [0.0, 0.0925]], 0.070, Color(0.085, 0.042, 0.020), 1.0))
	var ear: Array = []
	for i in 25:
		var t := lerpf(PI / 2, -PI / 2, i / 24.0)
		ear.append(Vector3(0.039 + 0.040 * pow(maxf(cos(t), 0.0), 0.8), 0.055 + 0.031 * sin(t), 0))
	mug.add_child(_bar(ear, 0.0055, clay))
	_things["mug"] = mug
	_things["phone"] = StageProps.make("work_phone")
	var pen := Node3D.new()
	var dark := _mat(Color(0.07, 0.08, 0.10), 0.25)
	pen.add_child(_turned([[0.0004, 0.0], [0.0011, 0.004], [0.0016, 0.0062]], _mat(Color(0.75, 0.72, 0.65), 0.25, 0.9), 20))
	pen.add_child(_turned([[0.0016, 0.006], [0.0045, 0.022], [0.0047, 0.060], [0.0046, 0.136], [0.0040, 0.1405], [0.0, 0.1415]], dark, 24))
	pen.add_child(_turned([[0.00485, 0.066], [0.0050, 0.067], [0.0050, 0.071], [0.00485, 0.072]], _mat(Color(0.75, 0.60, 0.32), 0.25, 0.9), 24))
	_things["pen"] = pen
	var plate := Node3D.new()
	var china := _mat(Color(0.88, 0.87, 0.83), 0.22)
	plate.add_child(_turned([[0.0, 0.0015], [0.053, 0.0015], [0.055, 0.0], [0.060, 0.0005], [0.066, 0.0055], [0.110, 0.0082], [0.129, 0.0112], [0.131, 0.0125], [0.129, 0.0135], [0.108, 0.0115], [0.080, 0.0085], [0.070, 0.0062], [0.0, 0.0055]], china, 96))
	plate.add_child(_turned([[0.118, 0.01285], [0.1215, 0.0133]], _mat(Color(0.20, 0.30, 0.46), 0.3), 96))
	_things["plate"] = plate
	var card := Node3D.new()
	_box(card, Vector3(0.060, 0.090, 0.0008), Vector3.ZERO, _mat(Color(0.90, 0.87, 0.78), 0.8))
	for i in 3:
		_box(card, Vector3(0.034 - 0.006 * i, 0.0022, 0.0010), Vector3(0, 0.012 - 0.010 * i, 0), _mat(Color(0.20, 0.18, 0.16), 0.9))
	_things["card"] = card
	var sheet := Node3D.new()
	_box(sheet, Vector3(0.21, 0.0012, 0.297), Vector3(0, 0.0006, 0), _mat(Color(0.92, 0.91, 0.86), 0.9))
	_things["sheet"] = sheet
	for n: String in _things:
		add_child(_things[n])
		(_things[n] as Node3D).visible = false


# ── the person ──
func _bring(path: String) -> void:
	_holder = Node3D.new()
	add_child(_holder)
	var p := PORTRAIT.instantiate() as SubViewportContainer
	add_child(p)
	p.visible = false
	(p.get_node("SubViewport") as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	p.call("load_character", path, "neutral")
	var fig: Node3D = p.get("_current_character")
	fig.reparent(_holder, false)
	for mi: MeshInstance3D in fig.find_children("*", "MeshInstance3D", true, false):
		mi.lod_bias = 100.0
		mi.extra_cull_margin = 1.0
		for i in mi.mesh.get_surface_count():
			var m := mi.get_surface_override_material(i) as ShaderMaterial
			if m != null and float(m.get_shader_parameter("lift")) > 0.1:
				m.set_shader_parameter("lift", 0.16)
	_portrait = p
	p.process_priority = 1                     # the hands are told first, then the body moves
	body = p.get("body")
	bones = p.get("_bones")
	p.set("calm", 0.8)
	_measure()
	body.set("give", 0.12)
	body.set("rise", 1.3)
	hands = HandPlay.new(body, bones, _holder)
	hands.set("tops", func(p: Vector3) -> float: return TOP if _table.visible and _sits.visible and absf(p.x) < 0.75 and p.z > EDGE and p.z < EDGE + 0.72 else -9.0)


func _measure() -> void:
	var by := _holder.global_transform.affine_inverse() * bones.global_transform
	body.set("place", bones.global_transform)
	body.set("size", by.basis.get_scale().y)
	body.set("off", Vector3(by.origin.x, 0.0, by.origin.z))


# ── the moves ──
func choose(i: int) -> void:
	at = posmod(i, MOVES.size())
	_start()
	focus = MOVES[at][2]
	_pan = Vector3.ZERO
	var view: Array = {"body": [0.42, -0.05, 3.3], "both": [0.25, -0.30, 1.35], "r": [-0.55, -0.20, 0.95]}[focus]
	if MOVES[at][1] in ["_m_door"]:
		view = [1.95, -0.22, 1.05]
	yaw = view[0]
	pitch = view[1]
	far = view[2]
	if _name != null:
		_name.text = "%d / %d    %s" % [at + 1, MOVES.size(), MOVES[at][0]]


func _start() -> void:
	clock = 0.0
	_done = 0
	_plan = []
	for s: String in ["l", "r"]:
		hands.call("drop", s)
	for n: String in _things:
		(_things[n] as Node3D).visible = false
	_look = null
	_leaf.rotation.y = 0.0
	_turn_lever(0.0)
	_door.visible = false
	_fill.visible = false
	_sits.visible = true
	hands.set("lean", Vector2.ZERO)
	hands.set("turn", 0.0)
	call(MOVES[at][1])
	body.call("land")
	body.call("settle")
	_plan.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	while _done < _plan.size() and float(_plan[_done][0]) <= 0.0:      # what is so from the first picture is so before it
		_done += 1
		(_plan[_done - 1][1] as Callable).call()
	for i in 36:
		_go_on(1.0 / 30.0)


func _sit() -> void:
	body.set("seat", SEAT)
	body.set("knees", 0.11)
	body.set("feet_out", 0.38)
	_sits.visible = true
	_table.visible = true
	_holder.position = Vector3.ZERO


func _stand() -> void:
	body.set("seat", -1.0)
	_sits.visible = false


func _put(n: String, p: Vector3, turned := Basis.IDENTITY) -> Node3D:
	var t: Node3D = _things[n]
	t.visible = true
	t.transform = Transform3D(turned, p)
	return t


func _do(when: float, what: Callable) -> void:
	_plan.append([when, what])


## a thing that is the same all round, turned so that the fingers go this way when it is held
func _round_to(thing: String, s: String, p: Vector3, fingers: Vector3, tilt := Basis.IDENTITY) -> Transform3D:
	var best := Transform3D(tilt, p)
	var most := -9.0
	for i in 72:
		var t := Transform3D(tilt * Basis(Vector3.UP, TAU * i / 72.0), p)
		var y: Vector3 = (hands.call("wrist_for", thing, s, t) as Transform3D).basis.y
		if y.dot(fingers.normalized()) > most:
			most = y.dot(fingers.normalized())
			best = t
	return best


func _lips() -> Vector3:
	var t := _holder.global_transform.affine_inverse() * bones.global_transform * bones.get_bone_global_pose(bones.find_bone("head"))
	return t * Fingers.lips("quentin_paul")


func _left_lies(p := Vector3(0.20, TOP, 0.42), turned := 0.50) -> void:
	_do(0.0, func() -> void: hands.call("go", "l", {"hand": hands.call("wrist_for", "table", "l", Transform3D(Basis(Vector3.UP, turned), p)), "pose": "table", "takes": 0.05}))


func _m_stand() -> void:
	_stand()
	_long = 12.0


func _m_sit() -> void:
	_sit()
	_table.visible = false
	_long = 12.0


func _up_front() -> Transform3D:
	return Transform3D(HandPlay.facing(Vector3(-0.06, 1.0, 0.16), Vector3(0.50, -0.08, 1.0)), Vector3(-0.235, 0.985, 0.40))


func _m_open() -> void:
	_sit()
	_left_lies()
	_long = 13.5
	var up := _up_front()
	_do(0.5, func() -> void: hands.call("go", "r", {"hand": up, "pose": "easy", "takes": 1.2}))
	var t := 2.0
	for p: Array in [["flat", 0.8], ["spread", 0.6], ["rest", 0.9], ["fist", 1.0], ["rest", 1.0], ["open", 0.9], ["fist", 0.8], ["easy", 1.0]]:
		_do(t, func() -> void: hands.call("go", "r", {"hand": up, "pose": p[0], "takes": p[1], "arc": 0.0, "apart": 0.34}))
		t += float(p[1]) + 0.45
	_do(t, func() -> void: hands.call("leave", "r"))
	_do(0.6, func() -> void: _look = up.origin + Vector3(0, 0.1, 0))
	_do(t, func() -> void: _look = null)


func _m_thumb() -> void:
	_sit()
	_left_lies()
	_long = 9.5
	var up := _up_front()
	_do(0.5, func() -> void: hands.call("go", "r", {"hand": up, "pose": "open", "takes": 1.2}))
	_do(0.6, func() -> void: _look = up.origin + Vector3(0, 0.1, 0))
	var t := 1.9
	for p: String in ["pinch", "pinch_middle", "pinch_ring", "pinch_pinky", "pinch_ring", "pinch_middle", "pinch"]:
		_do(t, func() -> void: hands.call("go", "r", {"hand": up, "pose": p, "takes": 0.55, "arc": 0.0, "apart": 0.0}))
		t += 0.78
	_do(t, func() -> void: hands.call("leave", "r"))
	_do(t, func() -> void: _look = null)


func _m_point() -> void:
	_stand()
	_long = 7.5
	var there := Vector3(-0.9, 1.35, 1.6)
	var from := Vector3(-0.19, 1.36, 0.0)
	var d := (there - from).normalized()
	_do(0.4, func() -> void: _look = there)
	_do(0.7, func() -> void: hands.call("go", "r", {"hand": Transform3D(HandPlay.facing(d + Vector3(0, 0.02, 0), Vector3(0.55, -0.85, 0.1)), from + d * 0.515), "pose": "point", "takes": 1.05, "arc": 0.03}))
	_do(3.0, func() -> void: hands.call("go", "r", {"hand": Transform3D(HandPlay.facing(d + Vector3(0.03, -0.10, 0), Vector3(0.55, -0.85, 0.1)), from + d * 0.505 + Vector3(0, -0.02, 0)), "pose": "point", "takes": 0.28, "arc": 0.0}))
	_do(3.3, func() -> void: hands.call("go", "r", {"hand": Transform3D(HandPlay.facing(d + Vector3(0, 0.02, 0), Vector3(0.55, -0.85, 0.1)), from + d * 0.515), "pose": "point", "takes": 0.45, "arc": 0.0}))
	_do(4.7, func() -> void: hands.call("leave", "r"))
	_do(4.9, func() -> void: _look = null)


func _m_reach() -> void:
	_sit()
	_left_lies()
	_long = 9.0
	var spot := Vector3(-0.16, TOP + 0.0006, 0.66)
	# a card lies flat: its near edge is lifted between thumb and forefinger
	var flat := Basis(Vector3(0, 1, 0), 0.25) * Basis(Vector3.RIGHT, -PI / 2)
	var card := _put("card", spot, flat)
	_do(0.5, func() -> void: _look = spot)
	_do(0.9, func() -> void: hands.call("go", "r", {"hand": hands.call("wrist_for", "table", "r", Transform3D(Basis(Vector3.UP, -0.10), spot + Vector3(-0.005, 0.0015, -0.055))), "pose": "table", "takes": 1.25, "arc": 0.05}))
	_do(2.9, func() -> void: hands.call("go", "r", {"hand": hands.call("wrist_for", "table", "r", Transform3D(Basis(Vector3.UP, -0.30), Vector3(-0.20, TOP, 0.42))), "pose": "table", "takes": 1.2, "arc": 0.045}))
	_do(5.0, func() -> void: hands.call("leave", "r"))
	_do(3.1, func() -> void: _look = null)
	card.visible = true


func _m_table() -> void:
	_sit()
	_long = 11.0
	var l := Vector3(0.17, TOP, 0.45)
	var r := Vector3(-0.17, TOP, 0.45)
	_do(0.4, func() -> void: hands.call("go", "r", {"hand": hands.call("wrist_for", "table", "r", Transform3D(Basis(Vector3.UP, -0.42), r)), "pose": "table", "takes": 1.15, "arc": 0.05}))
	_do(0.65, func() -> void: hands.call("go", "l", {"hand": hands.call("wrist_for", "table", "l", Transform3D(Basis(Vector3.UP, 0.42), l)), "pose": "table", "takes": 1.15, "arc": 0.05}))
	# a finger or two, waiting
	var t := 3.0
	for i in 3:
		for f: String in ["ring", "middle", "index"]:
			var up := Fingers.shape("table").duplicate()
			up["real"] = (up["real"] as Dictionary).duplicate()
			var a: Array = (up["real"][f] as Array).duplicate()
			a[0] = float(a[0]) - 13.0
			up["real"][f] = a
			_do(t, func() -> void: _tap("r", up, 0.13))
			_do(t + 0.13, func() -> void: _tap("r", Fingers.shape("table"), 0.09))
			t += 0.17
		t += 0.55
	_do(6.6, func() -> void: hands.call("go", "r", {"hand": hands.call("wrist_for", "table", "r", Transform3D(Basis(Vector3.UP, -0.75), Vector3(-0.07, TOP, 0.47))), "pose": "table", "takes": 0.9, "arc": 0.02}))
	_do(8.6, func() -> void: hands.call("leave", "r"))
	_do(8.9, func() -> void: hands.call("leave", "l"))


func _tap(s: String, sh: Dictionary, takes: float) -> void:
	hands.call("go", s, {"hand": (hands.get("_s")[s] as Dictionary)["hand"], "takes": takes, "arc": 0.0, "apart": 0.0})
	(hands.get("_s")[s] as Dictionary)["pose"] = sh


func _drinks(thing: String, n: Node3D, lies: Transform3D, lip: float, up: Basis, way: Vector3, pre := "") -> void:
	var o := {"to": thing, "on": n, "takes": 1.25, "arc": 0.04}
	if pre != "":
		o["pre"] = pre
		o["from_side"] = Vector3(0, 0.01, 0.055)
	_do(0.5, func() -> void: _look = n.global_position + Vector3(0, 0.05, 0))
	_do(0.8, func() -> void: hands.call("go", "r", o))
	_do(2.5, func() -> void: _look = null)
	_do(2.5, func() -> void:
		var level := Transform3D(lies.basis, Vector3(-0.09, TOP + 0.24, 0.40))
		hands.call("carry", "r", level, 0.85, 0.02))
	_do(3.25, func() -> void:
		var rim := up * Vector3(0, lip, 0) + (up * Vector3(0, 0, -1)).normalized() * way.x
		hands.call("carry", "r", Transform3D(up * lies.basis, _lips() - rim + Vector3(0, way.y, way.z)), 0.95, 0.015, Vector3(-0.75, -0.75, -0.1)))
	_do(4.25, func() -> void:
		var more := Basis(Vector3.RIGHT, -0.30) * up
		var rim := more * Vector3(0, lip, 0) + (more * Vector3(0, 0, -1)).normalized() * way.x
		hands.call("carry", "r", Transform3D(more * lies.basis, _lips() - rim + Vector3(0, way.y, way.z)), 0.7, 0.0, Vector3(-0.75, -0.70, -0.1)))
	_do(5.6, func() -> void: hands.call("carry", "r", Transform3D(lies.basis, Vector3(-0.10, TOP + 0.22, 0.42)), 1.0, 0.0))
	_do(6.35, func() -> void: _look = lies.origin)
	_do(6.6, func() -> void: hands.call("carry", "r", lies, 1.0, 0.0))
	_do(7.75, func() -> void: hands.call("let_go", "r", 0.6, Vector3(0, -0.085, -0.015) if pre == "" else Vector3(0, -0.02, -0.075)))
	_do(8.3, func() -> void: hands.call("go", "r", {"hand": hands.call("wrist_for", "table", "r", Transform3D(Basis(Vector3.UP, -0.35), Vector3(-0.24, TOP, 0.44))), "pose": "table", "takes": 0.9, "arc": 0.03}))
	_do(8.3, func() -> void: _look = null)
	_do(10.0, func() -> void: hands.call("leave", "r"))
	_long = 12.0


func _m_glass() -> void:
	_sit()
	_left_lies()
	var lies := _round_to("tumbler", "r", Vector3(-0.17, TOP, 0.58), Vector3(0.55, 0.0, 0.83))
	var n := _put("tumbler", lies.origin, lies.basis)
	_drinks("tumbler", n, lies, 0.1058, Basis(Vector3.RIGHT, -0.62), Vector3(0.036, -0.004, 0.004))


func _m_mug() -> void:
	_sit()
	_left_lies()
	var lies := Transform3D(Basis(Vector3.UP, 2.35), Vector3(-0.13, TOP, 0.58))      # its ear toward the hand that takes it
	var n := _put("mug", lies.origin, lies.basis)
	_drinks("mug", n, lies, 0.0950, Basis(Vector3.RIGHT, -0.42), Vector3(0.040, -0.004, 0.004), "mug_pre")


func _m_phone() -> void:
	_stand()
	_long = 11.5
	var n := _put("phone", Vector3(-0.2, 1.0, 0.3))
	var low := Transform3D(HandPlay.facing(Vector3(0.05, -1.0, 0.25), Vector3(0.93, 0.05, 0.35)), Vector3(-0.245, 0.93, 0.10))
	_do(0.0, func() -> void:
		hands.call("go", "r", {"to": "phone", "at": hands.call("thing_in", "phone", "r", low), "takes": 0.01})
		((hands.get("_s") as Dictionary)["r"] as Dictionary)["held"] = {"thing": "phone", "node": n})
	_do(1.2, func() -> void: _read(n, 1.35))
	_do(1.35, func() -> void: _look = Vector3(-0.09, 1.27, 0.34))
	var t := 3.2
	for i in 3:                                # the thumb goes over the screen
		_do(t, func() -> void: _thumb(Vector2(7.0, 15.0), 0.34))
		_do(t + 0.36, func() -> void: _thumb(Vector2(-4.0, 2.0), 0.42))
		t += 1.25
	_do(7.4, func() -> void: _look = null)
	_do(7.7, func() -> void: hands.call("carry", "r", hands.call("thing_in", "phone", "r", low), 1.35, 0.0, Vector3(-0.5, -0.2, -0.9)))


func _read(_n: Node3D, takes: float) -> void:
	var eye := Vector3(0.0, 1.66, 0.10)
	var p := Vector3(-0.07, 1.29, 0.36)
	var z := (eye - p).normalized()
	var x := Vector3.UP.cross(z).normalized()
	hands.call("carry", "r", Transform3D(Basis(x, z.cross(x), z), p), takes, 0.0, Vector3(-0.45, -1.0, -0.15))


func _thumb(by: Vector2, takes: float) -> void:
	var m: Dictionary = (hands.get("_s") as Dictionary)["r"]
	var sh := Fingers.shape("phone").duplicate()
	sh["real"] = (sh["real"] as Dictionary).duplicate()
	var t: Array = (sh["real"]["thumb"] as Array).duplicate()
	t[0] = float(t[0]) + by.x
	t[1] = float(t[1]) + by.y
	t[3] = float(t[3]) + by.y * 0.4
	sh["real"]["thumb"] = t
	hands.call("go", "r", {"hand": m["hand"], "takes": takes, "arc": 0.0, "apart": 0.0})
	((hands.get("_s") as Dictionary)["r"] as Dictionary)["pose"] = sh


func _m_pen() -> void:
	_sit()
	_put("sheet", Vector3(-0.06, TOP, 0.50), Basis(Vector3.UP, 0.22))
	_left_lies(Vector3(0.13, TOP + 0.0012, 0.50), 0.35)
	var n := _put("pen", Vector3(-0.15, TOP, 0.5))
	_long = 11.0
	_do(0.0, func() -> void:
		hands.call("go", "r", {"to": "pen", "at": _writes(Vector3(-0.15, TOP + 0.05, 0.47)), "takes": 0.01})
		((hands.get("_s") as Dictionary)["r"] as Dictionary)["held"] = {"thing": "pen", "node": n})
	_do(0.2, func() -> void: _look = Vector3(-0.08, TOP, 0.48))
	_do(0.7, func() -> void: hands.call("carry", "r", _writes(Vector3(-0.13, TOP + 0.0016, 0.475)), 0.7, 0.0))
	_do(1.45, func() -> void: _writing = {"t": 0.0, "from": Vector3(-0.13, TOP + 0.0016, 0.475), "long": 6.2})
	_do(7.7, func() -> void:
		_writing = {}
		hands.call("carry", "r", _writes(Vector3(-0.10, TOP + 0.055, 0.50)), 0.8, 0.01))
	_do(8.0, func() -> void: _look = null)


var _writing := {}

## the pen with its point there, in a hand whose heel lies on the page
func _writes(p: Vector3) -> Transform3D:
	var h := HandPlay.facing(Vector3(0.524, 0.407, 0.748), Vector3(0.372, -0.90, 0.229))
	return Transform3D(h * (Fingers.real_hold("pen", "r")["basis"] as Basis), p)


func _write_on(delta: float) -> void:
	_writing["t"] = float(_writing["t"]) + delta
	var t: float = _writing["t"]
	var line := t * 0.0145                       # a hand writes a line in small loops, and lifts between words
	var word := fposmod(t, 1.15)
	var lift := smoothstep(0.92, 0.98, word) * (1.0 - smoothstep(1.08, 1.15, word)) * 0.006
	var c := t * TAU * 2.1
	var p: Vector3 = (_writing["from"] as Vector3) + Basis(Vector3.UP, 0.22) * Vector3(line + sin(c) * 0.0017, 0, -cos(c) * 0.0027 * (1.0 + 0.5 * sin(t * 3.1)) * (1.0 if lift < 0.001 else 0.3)) + Vector3(0, lift, 0)
	hands.call("carry", "r", _writes(p), 0.001, 0.0)


func _m_plate() -> void:
	_stand()
	_long = 9.5
	var n := _put("plate", Vector3(-0.2, 1.0, 0.3))
	var near := _round_to("plate", "r", Vector3(-0.10, 1.06, 0.40), Vector3(0.35, 0.05, 0.93))
	var out := Transform3D(near.basis, Vector3(-0.06, 1.09, 0.565))
	_do(0.0, func() -> void:
		hands.call("go", "r", {"to": "plate", "at": near, "takes": 0.01})
		((hands.get("_s") as Dictionary)["r"] as Dictionary)["held"] = {"thing": "plate", "node": n})
	_do(1.6, func() -> void: hands.call("carry", "r", out, 1.15, 0.02))
	_do(1.5, func() -> void: _look = out.origin)
	_do(2.9, func() -> void: _look = null)
	_do(4.6, func() -> void: hands.call("carry", "r", near, 1.2, 0.01))


func _m_door() -> void:
	_stand()
	_door.visible = true
	_fill.visible = true
	_long = 9.5
	_do(0.3, func() -> void: _look = _lever.global_position)
	_do(0.7, func() -> void: hands.call("go", "r", {"to": "lever", "on": _palm, "fixed": true, "takes": 1.15, "arc": 0.03, "from_side": Vector3(0, 0.02, 0.055)}))
	_do(2.1, func() -> void: _pull = {"t": 0.0, "takes": 0.45, "lever": [0.0, 0.62], "leaf": [0.0, 0.0]})
	_do(2.5, func() -> void: _pull = {"t": 0.0, "takes": 1.4, "lever": [0.62, 0.62], "leaf": [0.0, 0.26]})
	_do(2.9, func() -> void: _look = Vector3(0.1, 1.5, 2.5))
	_do(4.3, func() -> void: _pull = {"t": 0.0, "takes": 1.3, "lever": [0.62, 0.62], "leaf": [0.26, 0.0]})
	_do(5.65, func() -> void: _pull = {"t": 0.0, "takes": 0.4, "lever": [0.62, 0.0], "leaf": [0.0, 0.0]})
	_do(6.2, func() -> void:
		_pull = {}
		hands.call("let_go", "r", 0.5, Vector3(0, -0.02, -0.07)))
	_do(6.7, func() -> void: hands.call("leave", "r"))
	_do(6.4, func() -> void: _look = null)


var _pull := {}

func _pull_on(delta: float) -> void:
	_pull["t"] = float(_pull["t"]) + delta
	var k := HandPlay.ease_(float(_pull["t"]) / float(_pull["takes"]))
	_turn_lever(lerpf(_pull["lever"][0], _pull["lever"][1], k))
	_leaf.rotation.y = lerpf(_pull["leaf"][0], _pull["leaf"][1], k)
	if bool(hands.call("holds", "r")):
		hands.call("carry", "r", _holder.global_transform.affine_inverse() * _palm.global_transform, 0.001, 0.0)


func _m_talk() -> void:
	_sit()
	_long = 13.0
	var say := func(when: float, s: String, p: Vector3, f: Vector3, palm: Vector3, pose: String, takes: float, arc := 0.03) -> void:
		var x := 1.0 if s == "l" else -1.0
		_do(when, func() -> void: hands.call("go", s, {"hand": Transform3D(HandPlay.facing(Vector3(f.x * x, f.y, f.z), Vector3(palm.x * x, palm.y, palm.z)), Vector3(p.x * x, p.y, p.z)), "pose": pose, "takes": takes, "arc": arc, "apart": 0.24}))
	var rest_r := func() -> Transform3D: return hands.call("wrist_for", "table", "r", Transform3D(Basis(Vector3.UP, -0.55), Vector3(-0.13, TOP, 0.44)))
	var rest_l := func() -> Transform3D: return hands.call("wrist_for", "table", "l", Transform3D(Basis(Vector3.UP, 0.55), Vector3(0.13, TOP, 0.44)))
	_do(0.0, func() -> void: hands.call("go", "r", {"hand": rest_r.call(), "pose": "table", "takes": 0.05}))
	_do(0.0, func() -> void: hands.call("go", "l", {"hand": rest_l.call(), "pose": "table", "takes": 0.05}))
	# an offer with one hand, a small beat; both hands hold the size of it; one counts it off; down again
	say.call(1.2, "r", Vector3(0.20, 0.98, 0.40), Vector3(-0.35, 0.30, 0.9), Vector3(-0.86, 0.45, 0.05), "talk", 0.9)
	say.call(2.15, "r", Vector3(0.215, 0.955, 0.42), Vector3(-0.28, 0.16, 0.95), Vector3(-0.82, 0.52, 0.05), "talk", 0.32, 0.0)
	say.call(2.6, "r", Vector3(0.19, 0.985, 0.40), Vector3(-0.38, 0.30, 0.9), Vector3(-0.88, 0.42, 0.05), "talk", 0.5, 0.0)
	say.call(3.5, "l", Vector3(0.17, 1.02, 0.38), Vector3(-0.28, 0.42, 0.86), Vector3(-0.95, 0.05, -0.05), "easy", 0.8)
	say.call(3.55, "r", Vector3(0.17, 1.02, 0.38), Vector3(-0.28, 0.42, 0.86), Vector3(-0.95, 0.05, -0.05), "easy", 0.72)
	say.call(4.55, "l", Vector3(0.20, 0.985, 0.40), Vector3(-0.24, 0.32, 0.92), Vector3(-0.95, 0.12, -0.05), "easy", 0.34, 0.0)
	say.call(4.53, "r", Vector3(0.20, 0.985, 0.40), Vector3(-0.24, 0.32, 0.92), Vector3(-0.95, 0.12, -0.05), "easy", 0.34, 0.0)
	_do(5.5, func() -> void: hands.call("go", "l", {"hand": rest_l.call(), "pose": "table", "takes": 1.0, "arc": 0.02}))
	say.call(5.45, "r", Vector3(0.16, 1.05, 0.36), Vector3(-0.30, 0.72, 0.62), Vector3(-0.62, -0.25, 0.60), "pinch", 0.75)
	say.call(6.35, "r", Vector3(0.155, 1.015, 0.39), Vector3(-0.30, 0.55, 0.78), Vector3(-0.62, -0.38, 0.60), "pinch", 0.26, 0.0)
	say.call(6.7, "r", Vector3(0.16, 1.045, 0.37), Vector3(-0.30, 0.70, 0.65), Vector3(-0.62, -0.25, 0.60), "pinch", 0.42, 0.0)
	say.call(7.6, "r", Vector3(0.24, 0.96, 0.38), Vector3(0.10, 0.25, 0.95), Vector3(-0.45, 0.86, 0.05), "open", 0.8)
	_do(9.2, func() -> void: hands.call("go", "r", {"hand": rest_r.call(), "pose": "table", "takes": 1.05, "arc": 0.02}))


# ── every frame ──
func _process(real: float) -> void:
	var delta := 0.0 if held_still else minf(real, 0.05) * slow
	_look_about(real)
	if delta > 0.0:
		clock += delta
		if clock > _long:
			_writing = {}
			_pull = {}
			_start()
		while _done < _plan.size() and float(_plan[_done][0]) <= clock:
			var what: Callable = _plan[_done][1]
			_done += 1
			what.call()
		if not _writing.is_empty():
			_write_on(delta)
		if not _pull.is_empty():
			_pull_on(delta)
		_go_on(delta)
	_follow(real)


func _go_on(delta: float) -> void:
	_measure()
	hands.call("step", delta)
	_heads(delta)
	_portrait.set_process(false)
	_portrait.call("_process", delta)
	hands.call("carry_on")
	for w: Array in _wet:
		(w[1] as ShaderMaterial).set_shader_parameter("level", ((w[0] as Node3D).global_transform * Vector3(0, w[2], 0)).y)


func _heads(delta: float) -> void:
	var want := Vector2.ZERO
	var t := _holder.global_transform * (_holder.global_transform.affine_inverse() * bones.global_transform * bones.get_bone_global_pose(bones.find_bone("head")))
	var eye := t * Vector3(0, 0.07, 0.08)
	if _look != null:
		var d := ((_holder.global_transform.basis.orthonormalized() * (body.call("ahead") as Basis)).inverse() * ((_look as Vector3) - eye)).normalized()
		want = Vector2(clampf(-asin(clampf(d.y, -1, 1)) * 0.72, -0.5, 0.6), clampf(atan2(d.x, d.z) * 0.72, -1.1, 1.1))
	_aim_to = _aim_to.lerp(want, 1.0 - exp(-6.5 * delta))
	_aim = _aim.lerp(_aim_to, 1.0 - exp(-6.5 * delta))
	body.set("gaze", want)
	_portrait.set("aim", _aim)
	if _look == null:
		_portrait.set("eye_aim", null)
	else:
		var to := (t.basis.orthonormalized().inverse() * ((_look as Vector3) - eye)).normalized()
		_eyes = _eyes.lerp(Vector2(-asin(clampf(to.y, -1, 1)), atan2(to.x, to.z)), 1.0 - exp(-16.0 * delta))
		_portrait.set("eye_aim", _eyes)


# ── the camera: mouse or pad ──
func _look_about(d: float) -> void:
	var rx := GamepadMgr.axis(JOY_AXIS_RIGHT_X)
	var ry := GamepadMgr.axis(JOY_AXIS_RIGHT_Y)
	if absf(rx) > 0.15:
		yaw -= rx * 2.2 * d
	if absf(ry) > 0.15:
		pitch = clampf(pitch - ry * 1.6 * d, -1.45, 1.2)
	var z := GamepadMgr.axis(JOY_AXIS_TRIGGER_LEFT) - GamepadMgr.axis(JOY_AXIS_TRIGGER_RIGHT)
	if absf(z) > 0.05:
		far = clampf(far * (1.0 + z * 1.3 * d), 0.22, 4.5)


func _mid(s: String) -> Vector3:
	var h: Transform3D = hands.call("now", s)
	return _holder.global_transform * (h.origin + h.basis.y * 0.075)


func _follow(d: float, at_once := false) -> void:
	var to := Vector3(0, 0.98, 0.05)
	match focus:
		"r", "l": to = _mid(focus)
		"both": to = (_mid("l") + _mid("r")) * 0.5 + Vector3(0, 0.08, 0)
		"body": to = Vector3(0, 0.97 if float(body.get("seat")) < 0.0 else 0.80, 0.05)
	_focus_at = to if at_once or _focus_at.distance_to(to) > 1.2 else _focus_at.lerp(to, 1.0 - exp(-3.2 * d))
	_far_now = lerpf(_far_now, far, 1.0 if at_once else 1.0 - exp(-9.0 * d))
	var b := Basis.from_euler(Vector3(pitch, yaw, 0))
	var p := _focus_at + _pan
	var eye := p + b * Vector3(0, 0, _far_now)
	eye.y = maxf(eye.y, 0.05)
	cam.look_at_from_position(eye, p, Vector3.UP)
	cam.near = clampf(_far_now * 0.05, 0.01, 0.05)


func _input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		var b := e as InputEventMouseButton
		if b.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE]:
			_drag = b.pressed
		elif b.pressed and b.button_index == MOUSE_BUTTON_WHEEL_UP:
			far = clampf(far * 0.9, 0.22, 4.5)
		elif b.pressed and b.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			far = clampf(far / 0.9, 0.22, 4.5)
	elif e is InputEventMouseMotion and _drag:
		var by := (e as InputEventMouseMotion).relative
		if (e as InputEventMouseMotion).button_mask & (MOUSE_BUTTON_MASK_RIGHT | MOUSE_BUTTON_MASK_MIDDLE):
			_pan += cam.global_basis * Vector3(-by.x, by.y, 0) * _far_now * 0.0008
		else:
			yaw -= by.x * 0.005
			pitch = clampf(pitch - by.y * 0.005, -1.45, 1.2)


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventJoypadButton and (e as InputEventJoypadButton).pressed and body != null:
		match (e as InputEventJoypadButton).button_index:
			JOY_BUTTON_A:
				held_still = not held_still
				get_viewport().set_input_as_handled()
			JOY_BUTTON_RIGHT_STICK:
				_next_focus()
				get_viewport().set_input_as_handled()
			JOY_BUTTON_RIGHT_SHOULDER:
				choose(at + 1)
				get_viewport().set_input_as_handled()
			JOY_BUTTON_LEFT_SHOULDER:
				choose(at - 1)
				get_viewport().set_input_as_handled()
		return
	if not (e is InputEventKey) or not (e as InputEventKey).pressed or (e as InputEventKey).echo:
		return
	if body == null and (e as InputEventKey).keycode != KEY_ESCAPE:
		return
	match (e as InputEventKey).keycode:
		KEY_RIGHT, KEY_DOWN: choose(at + 1)
		KEY_LEFT, KEY_UP: choose(at - 1)
		KEY_SPACE: held_still = not held_still
		KEY_S, KEY_E: slow = 0.25 if slow > 0.9 else 1.0
		KEY_F, KEY_J: _next_focus()
		KEY_R: _start()
		KEY_ESCAPE:
			get_viewport().set_input_as_handled()
			get_tree().change_scene_to_file(MENU)
			return
		_: return
	get_viewport().set_input_as_handled()


func _next_focus() -> void:
	var l := ["r", "l", "both", "body"]
	focus = l[(l.find(focus) + 1) % 4]
	_pan = Vector3.ZERO
	far = {"r": 0.75, "l": 0.75, "both": 1.3, "body": 3.3}[focus]


func _write() -> void:
	_ui = CanvasLayer.new()
	_ui.visible = FirstPersonController.hud_visible
	add_child(_ui)
	_pad = Control.new()                       # GamepadMgr leaves the right stick to whoever looks about with it
	_pad.add_to_group("looks_itself")
	_pad.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ui.add_child(_pad)
	_name = Label.new()
	_name.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	_name.position = Vector2(36, 26)
	_name.add_theme_font_size_override("font_size", 24)
	_name.add_theme_color_override("font_color", Color(0.95, 0.93, 0.88))
	_ui.add_child(_name)
	_hint = Label.new()
	_hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_hint.offset_left = 36
	_hint.offset_top = -64
	_hint.offset_bottom = -24
	_hint.text = "Turn: drag or right stick     Closer: wheel or triggers     Next move: arrows or bumpers     Hold still: Space or A     Slow: S or X     Look at: F or Y     Back: Esc or B"
	_hint.add_theme_font_size_override("font_size", 16)
	_hint.add_theme_color_override("font_color", Color(0.80, 0.78, 0.72, 0.85))
	_ui.add_child(_hint)
	for l: Label in [_name, _hint]:
		l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.7))
		l.add_theme_constant_override("shadow_offset_y", 1)
