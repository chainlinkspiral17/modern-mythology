extends Node3D
# SplatScene.gd — draft 1 (2026-12-23)
# ════════════════════════════════════════════════════════════════
# Shows a `.splat.bin` made by tools/splat/image_to_splat.py: one painted
# background as a small 3D scene, as Gaussian splats or as voxels.
#
#   load_splat(path) -> bool      reads the file, builds both MultiMeshes
#   set_look("splat" | "voxel")
#   camera                        the picture's own viewpoint (Camera3D)
#   drift(t)                      the slow VN camera move, t in seconds
#
# Draft 2 targets: a Background3D preset kind ("splat": path), a pad-driven
# lean instead of the timed drift, characters standing at a real depth.
# ════════════════════════════════════════════════════════════════

const SPLAT_SHADER := preload("res://assets/shaders/gauss_splat.gdshader")
const VOXEL_SHADER := preload("res://assets/shaders/voxel_world.gdshader")
const FLOATS := 16                     # 3x4 transform + rgba, MultiMesh's own layout
const HEADER := 28

## metres the camera wanders from the picture's viewpoint, and its period
@export var sway := Vector3(0.32, 0.07, 0.35)
@export var period := 16.0
## how much tighter than the picture the lens is: the margin the sway spends
@export var tighten := 0.90

var camera: Camera3D
var splat_count := 0
var voxel_count := 0
var _splats: MultiMeshInstance3D
var _voxels: MultiMeshInstance3D
var _aim := Vector3(0.0, 0.0, -14.0)


func load_splat(path: String) -> bool:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null or f.get_buffer(4).get_string_from_ascii() != "MMSP" or f.get_32() != 1:
		push_warning("SplatScene: cannot read %s" % path)
		return false
	splat_count = f.get_32()
	voxel_count = f.get_32()
	var fov_y := f.get_float()
	f.seek(HEADER)
	var stride := FLOATS * 4
	var raw := f.get_buffer(f.get_length() - HEADER).decompress((splat_count + voxel_count) * stride, FileAccess.COMPRESSION_GZIP)
	if raw.size() != (splat_count + voxel_count) * stride:
		push_warning("SplatScene: %s is cut short" % path)
		return false
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	_splats = _batch(raw.slice(0, splat_count * stride), splat_count, quad, SPLAT_SHADER)
	_voxels = _batch(raw.slice(splat_count * stride), voxel_count, BoxMesh.new(), VOXEL_SHADER)
	if camera == null:
		camera = Camera3D.new()
		camera.near = 0.1
		camera.far = 400.0
		add_child(camera)
	camera.fov = rad_to_deg(2.0 * atan(tan(deg_to_rad(fov_y) * 0.5) * tighten))
	set_look("splat")
	return true


func set_look(look: String) -> void:
	_splats.visible = look != "voxel"
	_voxels.visible = look == "voxel"


func drift(t: float) -> void:
	var a := TAU * t / period
	camera.position = Vector3(sin(a) * sway.x, sin(a * 2.0) * sway.y, (cos(a) - 1.0) * 0.5 * sway.z)
	camera.look_at(_aim + Vector3(camera.position.x * 0.35, 0.0, 0.0))


func _batch(data: PackedByteArray, count: int, mesh: Mesh, shader: Shader) -> MultiMeshInstance3D:
	var mat := ShaderMaterial.new()
	mat.shader = shader
	mesh.surface_set_material(0, mat)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = count
	mm.buffer = data.to_float32_array()
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.custom_aabb = AABB(Vector3(-300, -300, -300), Vector3(600, 600, 600))
	add_child(mi)
	return mi
