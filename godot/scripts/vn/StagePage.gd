extends Node3D
## StagePage — a spiral notebook, or a legal pad ("pad": true in its list of rows), somebody writes in
## while we watch (draft 2, 2026-12-26).
##   {"prop": "page", "page": "maya_page", "at": [..], "yaw": .., "tip": [..], "done": 14}
##   {"prop": "page", "write": [[15, 3.0], [16, .8]]}    those rows, so many seconds each
## pen() is where the point of the pen is, in the room; a hand with "page" follows it
## (SplatStage._hands). The writing is a picture that says which row every spot of
## ink belongs to (assets/art/hero/NAME.png, which stays out of the repository)
## and a list of where every row runs (resources/stages/NAME.json).
## Lies flat, face up, its top toward -z.

const WIDE := 0.2159
const TALL := 0.2794
const THICK := 0.0075
const LAG := 0.13                       ## how far the hand is behind the point it is told, in seconds
const LIFT := 0.011                      ## how high the pen goes between two rows

var _rows := {}
var _m: ShaderMaterial
var _todo: Array = []                    # [row, seconds]
var _row := 0
var _u := 1.0                            # how far along the row
var _over := 1.0
var _from := Vector3.ZERO                # where the pen was when it left the page
var _go := 1.0                           # on its way to the next row
var _at := Vector3.ZERO
var _ink := 9.0
var _idle := 1.0


func open(c: Dictionary) -> void:
	var name_ := String(c.get("page", "maya_page"))
	var f := FileAccess.get_file_as_string("res://resources/stages/%s.json" % name_)
	var j: Dictionary = JSON.parse_string(f) if f != "" else {}
	_rows = j.get("rows", {})
	_m = ShaderMaterial.new()
	_m.shader = preload("res://assets/shaders/page_ink.gdshader")
	_m.render_priority = 3
	_m.set_shader_parameter("rule", float(j.get("rule", 0.0327)))
	_m.set_shader_parameter("top", float(j.get("top", 0.095)))
	var art := "res://assets/art/hero/%s.png" % name_
	if StageProps.has_art(art):
		var ink := StageProps.with_mips(art)
		_m.set_shader_parameter("ink", ink)
		_m.set_shader_parameter("rows", ink)
	_row = int(c.get("done", 0))
	_u = 1.0
	_m.set_shader_parameter("done", float(_row))
	var pad := bool(j.get("pad", false))
	var bound := bool(j.get("bound", false))
	if bound:
		scale = Vector3.ONE * 0.74
	if pad:                                  # yellow leaves, glued along the top under a dark band
		_m.set_shader_parameter("paper", Color(0.86, 0.76, 0.42))
		_slab(Vector3(WIDE, THICK, TALL), Vector3(0, 0.0016 + THICK * 0.5, 0), Color(0.72, 0.62, 0.33))
		_slab(Vector3(WIDE + 0.001, THICK + 0.0034, 0.018), Vector3(0, 0.0022 + THICK * 0.5, -TALL * 0.5 + 0.0085), Color(0.23, 0.10, 0.075))
		_slab(Vector3(WIDE, 0.0016, TALL), Vector3(0, 0.0008, 0), Color(0.36, 0.31, 0.25))
	elif bound:                              # a small book in dark leather, open: the leaf on its left is full already
		_m.set_shader_parameter("paper", Color(0.80, 0.71, 0.55))
		for side: float in [0.0, -1.0]:
			_slab(Vector3(WIDE + 0.008, 0.0040, TALL + 0.010), Vector3(side * (WIDE + 0.004), 0.0008, 0), Color(0.16, 0.10, 0.07))
			_slab(Vector3(WIDE, THICK, TALL), Vector3(side * (WIDE + 0.002), 0.0016 + THICK * 0.5, 0), Color(0.78, 0.69, 0.53))
		var old := MeshInstance3D.new()           # his small quick hand, all the way down
		var leaf := PlaneMesh.new()
		leaf.size = Vector2(WIDE, TALL)
		old.mesh = leaf
		var wrote := StandardMaterial3D.new()
		wrote.albedo_texture = StageProps.with_mips("res://assets/art/hero/john_left.png")
		wrote.roughness = 1.0
		old.material_override = wrote
		old.position = Vector3(-WIDE - 0.002, 0.0016 + THICK + 0.0005, 0)
		add_child(old)
	else:
		var dark := Color(0.075, 0.07, 0.085)
		_slab(Vector3(WIDE + 0.006, 0.0016, TALL + 0.006), Vector3(0.0, 0.0008, 0.0), dark)      # the back cover
		_slab(Vector3(WIDE, THICK, TALL), Vector3(0, 0.0016 + THICK * 0.5, 0), Color(0.72, 0.68, 0.61))
	var q := MeshInstance3D.new()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	const NX := 12
	const NY := 14
	for i in NX * NY:
		for k: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
			var uv := (Vector2(i % NX, i / NX) + k) / Vector2(NX, NY)
			st.set_uv(uv)
			st.set_smooth_group(0)
			st.add_vertex(_spot(uv.x, uv.y))
	st.generate_normals()
	q.mesh = st.commit()
	q.material_override = _m
	add_child(q)
	for i in (0 if pad or bound else 24):             # the wire
		var ring := TorusMesh.new()
		ring.inner_radius = 0.0052
		ring.outer_radius = 0.0064
		ring.rings = 14
		ring.ring_segments = 6
		_part(ring, Vector3(-WIDE * 0.5 + 0.001, 0.0055, (float(i) / 23.0 - 0.5) * (TALL - 0.020)), Color(0.42, 0.42, 0.45), Vector3(PI * 0.5, 0.12, 0))
	_at = _place(_row, 1.0) + Vector3(0, LIFT, 0) if _rows.has(str(_row)) else _spot(0.3, 0.1) + Vector3(0, LIFT, 0)


# a spot of the page: the sheet lifts a little toward its loose corner
func _spot(u: float, v: float) -> Vector3:
	return Vector3((u - 0.5) * WIDE, 0.0016 + THICK + 0.0004 + 0.0016 * sin(u * PI) + 0.004 * pow(u, 5.0) * pow(v, 4.0), (v - 0.5) * TALL)


func _place(row: int, u: float) -> Vector3:
	var r: Dictionary = _rows[str(row)]
	var v: Array = r["v"]
	var k := clampf(u, 0.0, 1.0) * (v.size() - 1)
	var i := mini(int(k), v.size() - 2)
	return _spot(lerpf(float(r["x0"]), float(r["x1"]), u), lerpf(float(v[i]), float(v[i + 1]), k - i))


func write(list: Array) -> void:
	_todo.append_array(list)


func tick(delta: float) -> void:
	_ink += delta                            # the ink comes a moment behind, as the hand does
	if _rows.has(str(_row)):
		var x0 := float(_rows[str(_row)]["x0"])
		_m.set_shader_parameter("upto", lerpf(x0, float(_rows[str(_row)]["x1"]), clampf(_ink / _over, 0.0, 1.0)) + (0.004 if _ink > 0.0 else -1.0))
	if _u >= 1.0 and not _todo.is_empty():
		var n: Array = _todo.pop_front()
		_m.set_shader_parameter("done", float(_row))
		_ink = -9.0
		_row = int(n[0])
		_over = maxf(float(n[1]), 0.05)
		_u = 0.0
		_idle = 0.0
		_from = _at
		_go = 0.0
		_m.set_shader_parameter("now", float(_row))
		_m.set_shader_parameter("upto", -1.0)
	if _u >= 1.0:                            # nothing to write: the point waits just over the page
		if _rows.has(str(_row)):
			_idle = minf(1.0, _idle + delta / 0.7)      # then the hand draws back, and what it wrote can be read
			_at = _at.lerp(_place(_row, 1.0) + Vector3(0.006, LIFT * 0.6, 0.004).lerp(Vector3(0.066, LIFT * 1.6, 0.040), smoothstep(0.1, 1.0, _idle)), 1.0 - exp(-7.0 * delta))
		return
	if _go < 1.0:
		_go = minf(1.0, _go + delta / clampf(_from.distance_to(_place(_row, 0.0)) / 0.22, 0.22, 0.7))
		var k := smoothstep(0.0, 1.0, _go)
		_at = _from.lerp(_place(_row, 0.0), k) + Vector3(0, LIFT * sin(k * PI) * 0.9, 0)
		if _go >= 1.0:
			_ink = -LAG
		return
	_u = minf(1.0, _u + delta / _over)
	var r: Dictionary = _rows[str(_row)]
	var letters := float(r.get("letters", 1))
	_at = _place(_row, _u)
	if letters > 1.0:                        # up and down through every letter, off the page between words
		var beat := _u * letters * PI
		_at += Vector3(0.0009 * sin(beat * 2.0 + 0.6), 0.0012 * maxf(0.0, sin(beat * 0.37)), 0.0019 * sin(beat * 1.9))


func pen() -> Vector3:
	return global_transform * _at


func _slab(size: Vector3, at: Vector3, color: Color) -> void:
	var b := BoxMesh.new()
	b.size = size
	_part(b, at, color, Vector3.ZERO)


func _part(mesh: Mesh, at: Vector3, color: Color, turned: Vector3) -> void:
	StageProps._piece(self, mesh, at, color, turned)


const StageProps := preload("res://scripts/vn/StageProps.gd")

