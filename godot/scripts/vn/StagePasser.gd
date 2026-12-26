extends Node3D
## StagePasser — somebody walks by on the other side of a door with a frosted
## pane (draft 1, 2026-12-26). Volume 6, the darkroom: Mr. Henderson "doesn't
## hear his son go down the hall past the door".
##
##   {"prop": "passer", "pane": [x0, y0, x1, y1, z], "over": 2.6, "tall": 1.70, "back": false}
##
## They come in at one edge of the pane, slow down a little in the middle, and go
## out at the other.

var over := 2.6
var pace := 0.55                         # steps a second, one foot after the other
var from_x := 0.0
var to_x := 0.0
var _t := 0.0
var _m: ShaderMaterial


func open(c: Dictionary) -> void:
	var p: Array = c["pane"]
	over = float(c.get("over", 2.6))
	var q := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(absf(float(p[2]) - float(p[0])), absf(float(p[3]) - float(p[1])))
	q.mesh = quad
	_m = ShaderMaterial.new()
	_m.shader = preload("res://assets/shaders/passer.gdshader")
	_m.render_priority = 20
	_m.set_shader_parameter("pane", Vector4(minf(p[0], p[2]), minf(p[1], p[3]), maxf(p[0], p[2]), maxf(p[1], p[3])))
	_m.set_shader_parameter("tall", float(c.get("tall", 1.70)))
	_m.set_shader_parameter("dark", float(c.get("dark", 0.80)))
	q.material_override = _m
	q.position = Vector3((float(p[0]) + float(p[2])) * 0.5, (float(p[1]) + float(p[3])) * 0.5, float(p[4]))
	add_child(q)
	from_x = maxf(p[0], p[2]) + 0.22
	to_x = minf(p[0], p[2]) - 0.22
	if bool(c.get("back", false)):
		var x := from_x
		from_x = to_x
		to_x = x
	tick(0.0)


func tick(delta: float) -> void:
	_t += delta
	var u := clampf(_t / over, 0.0, 1.0)
	var eased := u - 0.10 * sin(u * TAU) * -0.35            # a touch slower by the door
	_m.set_shader_parameter("where", lerpf(from_x, to_x, eased))
	_m.set_shader_parameter("bob", -0.018 * absf(sin(_t * PI * pace * 3.2)))
	visible = u < 1.0
