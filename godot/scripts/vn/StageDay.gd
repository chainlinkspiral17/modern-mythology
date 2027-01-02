extends Node3D
## StageDay — the hour in a painted room (draft 1, 2026-12-25). A painting has
## one light in it; a scene can wake in the dark and end in the morning ("The
## window goes black to grey to the washed-out paper color of a Texas June").
## A set file's "day" says how the room, what is past its glass and the people
## look at each hour, and a shot says where the hour goes: "day": [0, 1.4].
##   "day": {
##     "glass":  [x0, y0, x1, y1, z]      the window; what lies beyond z is outdoors
##     "sun":    [x, y, z]                which way the first sun goes once it is in
##     "lamps":  [{"at", "range"}, …]     lights on people only, their strength hour by hour below
##     "hours":  [{"in": [r,g,b], "in_sat", "out": [r,g,b], "out_sat", "lift": [r,g,b],
##                 "sun": [r,g,b], "ambient": [r,g,b, strength], "lamps": [[strength, r,g,b], …]}, …]}
## A room lit twice (NAME.eve.bin) has "eve" in an hour: how far its evening light has come in; and "out_hour": [r, g, b] brings
## down a street that is really there (RealPlace.gd), "out_lamps" lights its lamps.
## Hour 0 is the first of them, 1.5 is half way from the second to the third.

var hour := 0.0
var _hours: Array = []
var _mats: Array = []
var _lamps: Array[OmniLight3D] = []
var _env: Environment
var outside: Node3D = null
var lit_twice := false
var _from := 0.0
var _to := 0.0
var _t := 1.0
var _over := 1.0


func open(spec: Dictionary, mats: Array, env: Environment) -> void:
	_hours = spec["hours"]
	_mats = mats
	_env = env
	var g: Array = spec["glass"]
	var s: Array = spec.get("sun", [0, -0.2, 1])
	for m: ShaderMaterial in _mats:
		m.set_shader_parameter("dayed", 1.0)
		m.set_shader_parameter("glass", Vector4(g[0], g[1], g[2], g[3]))
		m.set_shader_parameter("glass_z", float(g[4]))
		m.set_shader_parameter("sun_way", Vector3(s[0], s[1], s[2]).normalized())
	for l: Dictionary in spec.get("lamps", []):
		var o := OmniLight3D.new()
		o.position = Vector3(l["at"][0], l["at"][1], l["at"][2])
		o.omni_range = float(l.get("range", 4.0))
		o.omni_attenuation = 1.2
		add_child(o)
		_lamps.append(o)
	_show()


func go(way: Array, over: float) -> void:
	_from = float(way[0]) if way.size() > 1 else hour
	_to = float(way[-1])
	_over = maxf(over, 0.01)
	_t = 0.0
	hour = _from
	_show()


func be(at: float) -> void:
	hour = at
	_t = 1.0
	_from = at
	_to = at
	_show()


func tick(delta: float) -> void:
	if _t >= 1.0:
		return
	_t = minf(1.0, _t + delta / _over)
	hour = lerpf(_from, _to, _t)
	_show()


func _mix(key: String, i: int, k: float) -> Array:
	var a: Array = _hours[i][key]
	var b: Array = _hours[mini(i + 1, _hours.size() - 1)][key]
	var out := []
	for j in a.size():
		out.append(lerpf(float(a[j]), float(b[j]), k))
	return out


func _show() -> void:
	var i := clampi(int(hour), 0, _hours.size() - 1)
	var k := clampf(hour - i, 0.0, 1.0)
	var next: Dictionary = _hours[mini(i + 1, _hours.size() - 1)]
	var v3 := func(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])
	for m: ShaderMaterial in _mats:
		m.set_shader_parameter("in_gain", v3.call(_mix("in", i, k)))
		m.set_shader_parameter("out_gain", v3.call(_mix("out", i, k)))
		m.set_shader_parameter("out_lift", v3.call(_mix("lift", i, k)))
		m.set_shader_parameter("sun_tone", v3.call(_mix("sun", i, k)))
		m.set_shader_parameter("in_sat", lerpf(float(_hours[i]["in_sat"]), float(next["in_sat"]), k))
		m.set_shader_parameter("out_sat", lerpf(float(_hours[i]["out_sat"]), float(next["out_sat"]), k))
	if lit_twice:
		for m: ShaderMaterial in _mats:
			m.set_shader_parameter("eve", lerpf(float(_hours[i].get("eve", 0.0)), float(next.get("eve", 0.0)), k))
	if outside != null and _hours[i].has("out_hour"):
		outside.call("set_all", "hour", v3.call(_mix("out_hour", i, k)))
		outside.call("set_all", "lamps", lerpf(float(_hours[i].get("out_lamps", 1.0)), float(next.get("out_lamps", 1.0)), k))
	var amb := _mix("ambient", i, k)
	if _env != null:
		_env.ambient_light_color = Color(amb[0], amb[1], amb[2])
		_env.ambient_light_energy = float(amb[3])
	for j in _lamps.size():
		var a: Array = _hours[i]["lamps"][j]
		var b: Array = next["lamps"][j]
		_lamps[j].light_energy = lerpf(float(a[0]), float(b[0]), k)
		_lamps[j].light_color = Color(a[1], a[2], a[3]).lerp(Color(b[1], b[2], b[3]), k)
