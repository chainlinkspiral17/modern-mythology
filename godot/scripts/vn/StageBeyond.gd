extends MeshInstance3D
## StageBeyond — the outside of a painted place, there to be looked at through
## its windows (draft 1, 2026-12-24). A set's "beyond" sets what the shader
## takes: water, shore, sky, bridge, boat. Its "panes" are boxes cut out of the
## painted walls so that it shows (SplatScene.panes).

const SHADER := preload("res://assets/shaders/beyond_glass.gdshader")
var _t := 0.0


func open(spec: Dictionary) -> void:
	var ball := SphereMesh.new()
	ball.radius = 74.0                          # inside what the camera still sees (80), and it goes where the camera goes: the distances are the shader's
	ball.height = 148.0
	ball.radial_segments = 32
	ball.rings = 16
	mesh = ball
	var m := ShaderMaterial.new()
	m.shader = SHADER
	for k: String in spec:
		if k == "panes":
			continue
		var v: Variant = spec[k]
		if v is Array and v.size() == 3:
			v = Color(v[0], v[1], v[2]) if k in ["high", "low", "lamp"] else Vector3(v[0], v[1], v[2])
		elif v is Array and v.size() == 4:
			v = Vector4(v[0], v[1], v[2], v[3])
		m.set_shader_parameter(k, v)
	material_override = m
	sorting_offset = -2000.0                     # behind everything, so drawn last: only the panes pay
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_t = randf() * 60.0


func _process(delta: float) -> void:
	_t += delta
	var cam := get_viewport().get_camera_3d()
	if cam != null:
		global_position = cam.global_position
	(material_override as ShaderMaterial).set_shader_parameter("clock", _t)
