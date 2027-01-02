extends "res://tools/StageFilm.gd"
## The bright-colour test: a staged scene with every body in one flat colour for
## each of its parts and its inside in magenta. Where magenta shows on somebody,
## the skin or the cloth is open there. Used like StageFilm (--stills DIR).

const PARTS := {"hero": Color(0.42, 0.46, 0.50), "Material_0": Color(0.42, 0.46, 0.50), "hand": Color(0.85, 0.66, 0.50), "arm": Color(0.90, 0.74, 0.55), "sleeve": Color(0.45, 0.68, 0.45), "coat": Color(0.40, 0.55, 0.75)}
const LOOK := "shader_type spatial;\nrender_mode unshaded, cull_disabled, fog_disabled;\nuniform vec3 c : source_color;\nvoid fragment() { float n = abs(NORMAL.z); ALBEDO = FRONT_FACING ? c * (0.45 + 0.55 * n) : vec3(1.0, 0.0, 1.0); }"

var _dress := {}


func _process(d: float) -> void:
	super(d)
	for m: MeshInstance3D in get_tree().root.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null or m.has_meta("dressed") or m.skin == null:
			continue
		m.set_meta("dressed", true)
		for i in m.mesh.get_surface_count():
			var had := m.mesh.surface_get_material(i)
			var kind := String(had.resource_name) if had != null else ""
			if PARTS.has(kind):
				if not _dress.has(kind):
					var s := Shader.new()
					s.code = LOOK
					_dress[kind] = ShaderMaterial.new()
					(_dress[kind] as ShaderMaterial).shader = s
					(_dress[kind] as ShaderMaterial).set_shader_parameter("c", PARTS[kind])
				m.set_surface_override_material(i, _dress[kind])
		m.material_overlay = null
