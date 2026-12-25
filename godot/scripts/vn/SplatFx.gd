extends Node3D
# SplatFx.gd — draft 1 (2026-12-23)
# ════════════════════════════════════════════════════════════════
# What happens in a splat place: the shader's effects driven over time,
# and the things in its air (rain, rings, dust, mist). One Dictionary of
# switches per place (TestScenes.gd holds them); boxes are fractions of
# the painting, read straight off it. `tick(t)` once a frame.
# ════════════════════════════════════════════════════════════════

const AIR := preload("res://assets/shaders/splat_air.gdshader")
const FILMS := "res://assets/3d/splats/"

## the regions of each painting, by splat name: left, top, right, bottom
const WIND := {
	"autumn_room": [Vector4(0.17, 0.0, 0.28, 0.42), Vector4(0.03, 0.02, 0.24, 0.42), Vector4(0.23, 0.22, 0.50, 0.42), Vector4(0.0, 0.52, 0.21, 1.0), Vector4(0.71, 0.20, 0.92, 0.46), Vector4(0.46, 0.33, 0.54, 0.44)],
}

var _s: Node3D
var _fx: Dictionary
var _airs: Array[ShaderMaterial] = []
var _name := ""


func setup(splat: Node3D, splat_name: String, fx: Dictionary) -> void:
	_s = splat
	_fx = fx
	_name = splat_name
	if fx.has("wind"):
		_s.call("fx", "wind", 0.022)
		_s.call("fx", "wind_box", WIND.get(splat_name, []))
	if fx.has("motes"):
		_air(2, 260, Color(1.0, 0.88, 0.62, 0.75), Vector3(-2.2, -1.2, -5.0), Vector3(0.9, 1.4, -1.2))
	if fx.has("water"):
		_s.call("fx", "water", 0.035)
		_s.call("fx", "water_box", Vector4(-0.2, 0.275, 1.2, 0.76))
	if fx.has("mist"):
		_air(3, 26, Color(0.62, 0.66, 0.70, 0.16), Vector3(-60, -1.0, -95), Vector3(60, 3.0, -42))
	if fx.has("rain"):
		_air(0, 1500, Color(0.78, 0.83, 0.92, 0.55), Vector3(-7, -1.7, -14), Vector3(7, 5.5, -1.4))
		_air(1, 260, Color(0.85, 0.89, 0.97, 0.75), Vector3(-7, -1.6, -13), Vector3(4.6, -1.6, -2.6))
	if fx.has("flicker"):
		_s.call("fx", "flick_box", Vector4(0.57, 0.0, 1.1, 0.78))
	if fx.has("dusk"):
		_s.call("fx", "glow_keep", 0.0)
	if fx.has("neon"):
		_s.call("fx", "flick_box", fx["neon"])
	if fx.has("candles"):
		_s.call("fx", "flick_box", fx["candles"])
	if fx.has("window_rain"):
		_air(0, 700, Color(0.70, 0.80, 0.95, 0.40), Vector3(-9.0, -1.2, -9.0), Vector3(0.2, 3.0, -6.5))
	if fx.has("steam"):
		_air(3, 16, Color(0.52, 0.40, 0.55, 0.13), Vector3(-9, -1.6, -26), Vector3(6, 1.0, -11))
	if fx.has("video"):
		var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FILMS + String(fx["video"]) + ".film.json"))
		_s.call("fx", "film", load(FILMS + String(fx["video"]) + ".film.jpg"))
		_s.call("fx", "film_grid", Vector2i(int(meta["cols"]), int(meta["rows"])))
		_s.call("fx", "film_box", Vector4(meta["box"][0], meta["box"][1], meta["box"][2], meta["box"][3]))
		_fx["film_fps"] = float(meta["fps"])


func tick(t: float) -> void:
	_s.call("fx", "clock", t)
	for m: ShaderMaterial in _airs:
		m.set_shader_parameter("clock", t)
	if _fx.has("flicker"):
		# a tube that is going: long steady, then a stutter
		var k := fposmod(t, 9.0)
		var f := 1.0
		if k > 6.4 and k < 7.6:
			f = 0.22 if sin(t * 61.0) * sin(t * 23.0) > 0.05 else 0.95
		elif k > 7.6 and k < 8.0:
			f = 0.30
		_s.call("fx", "flick", f * (0.985 + 0.015 * sin(t * 40.0)))
	if _fx.has("neon"):                       # it buzzes; now and then a letter lets go
		var b := fposmod(t, 7.3)
		var g := 1.12 + 0.05 * sin(t * 47.0) + 0.05 * sin(t * 31.0)
		if b > 3.0 and b < 3.7:
			g = 0.35 if sin(t * 71.0) * sin(t * 19.0) > 0.0 else 1.15
		elif b > 5.1 and b < 5.25:
			g = 0.5
		_s.call("fx", "flick", g)
	if _fx.has("candles"):
		_s.call("fx", "flick", 1.05 + 0.10 * sin(t * 5.1) * sin(t * 3.3 + 1.0) + 0.06 * sin(t * 11.7))
	if _fx.has("dusk"):
		_day(fposmod(t / 24.0, 1.0))
	if _fx.has("gather"):
		var g := fposmod(t, 20.0)
		_s.call("fx", "gather", smoothstep(0.5, 8.5, g) if g < 14.0 else 1.0 - smoothstep(14.0, 19.5, g))
	if _fx.has("rise"):
		var r := fposmod(t, 18.0)
		_s.call("voxel_fx", "rise", clampf(r / 8.0, 0.0, 1.0) if r < 14.5 else 1.0 - smoothstep(14.5, 17.8, r))
	if _fx.has("video"):
		_s.call("fx", "film_at", t * float(_fx["film_fps"]))


## overcast noon, a red dusk, night, a white fog, round again
const DAY := [
	[0.00, Vector3(1.0, 1.0, 1.0), Vector3(0.62, 0.64, 0.66), 0.0],
	[0.16, Vector3(1.0, 1.0, 1.0), Vector3(0.62, 0.64, 0.66), 0.0],
	[0.36, Vector3(1.32, 0.80, 0.56), Vector3(0.86, 0.42, 0.24), 0.0032],
	[0.52, Vector3(0.17, 0.21, 0.38), Vector3(0.05, 0.07, 0.14), 0.007],
	[0.68, Vector3(0.17, 0.21, 0.38), Vector3(0.05, 0.07, 0.14), 0.007],
	[0.84, Vector3(0.80, 0.84, 0.90), Vector3(0.70, 0.73, 0.76), 0.055],
	[1.00, Vector3(1.0, 1.0, 1.0), Vector3(0.62, 0.64, 0.66), 0.0],
]


func _day(k: float) -> void:
	for i in DAY.size() - 1:
		var a: Array = DAY[i]
		var b: Array = DAY[i + 1]
		if k <= float(b[0]):
			var w := smoothstep(float(a[0]), float(b[0]), k)
			_s.call("fx", "tint", (a[1] as Vector3).lerp(b[1], w))
			_s.call("fx", "fog_paint", (a[2] as Vector3).lerp(b[2], w))
			_s.call("fx", "fog", lerpf(float(a[3]), float(b[3]), w))
			return


func _air(kind: int, count: int, col: Color, low: Vector3, high: Vector3) -> void:
	var m := ShaderMaterial.new()
	m.shader = AIR
	m.render_priority = 10
	m.set_shader_parameter("kind", kind)
	m.set_shader_parameter("paint", col)
	m.set_shader_parameter("low", low)
	m.set_shader_parameter("high", high)
	var quad := QuadMesh.new()
	quad.size = Vector2(2, 2)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = quad
	mm.instance_count = count
	for i in count:
		mm.set_instance_transform(i, Transform3D.IDENTITY)
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = m
	mi.custom_aabb = AABB(Vector3(-200, -50, -200), Vector3(400, 100, 400))
	add_child(mi)
	_airs.append(m)
