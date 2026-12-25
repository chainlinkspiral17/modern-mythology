extends Node3D
## Lashes — a shut eye reads as shut (draft 1, 2026-12-25).
##
## The painted faces have their lids in the light tone of the skin round them,
## so a figure caught in a blink looked as if it had a blank white eye behind
## the glass (Andy's picture of Frasier, "You feel it, don't you"). When the
## lids come down this lays a line of lashes where they meet and a little shade
## on the lid above it. It is made from the figure's own blink, on the head.

const WIDE := 18
const TALL := 7
var _mat: StandardMaterial3D


static func wear(face: MeshInstance3D) -> Node3D:
	var sk := face.get_node_or_null(face.skeleton) as Skeleton3D
	var mesh := face.mesh as ArrayMesh
	var id := face.find_blend_shape_by_name(&"blink")
	if sk == null or mesh == null or id < 0 or sk.find_bone("head") < 0:
		return null
	var skin := face.skin
	var out := _new()
	var head := sk.get_bone_global_rest(sk.find_bone("head"))
	var to_sk := Transform3D.IDENTITY
	for i in skin.get_bind_count():
		if String(skin.get_bind_name(i)) == "head" or skin.get_bind_bone(i) == sk.find_bone("head"):
			to_sk = head * skin.get_bind_pose(i)
	var rel := mesh.blend_shape_mode == Mesh.BLEND_SHAPE_MODE_RELATIVE
	var moved := {"l": [], "r": []}
	for si in mesh.get_surface_count():
		var made := mesh.surface_get_material(si)
		if made != null and made.resource_name.contains("lash"):
			continue
		var at: PackedVector3Array = mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]
		var by: Array = mesh.surface_get_blend_shape_arrays(si)
		if id >= by.size():
			continue
		var b: PackedVector3Array = by[id][Mesh.ARRAY_VERTEX]
		for v in at.size():
			var d := b[v] if rel else b[v] - at[v]
			if d.length() > 0.0015:
				var p := to_sk * (at[v] + d)
				moved["l" if p.x > 0.0 else "r"].append([p, to_sk.basis * d])
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s: String in moved:
		var spots: Array = moved[s]
		if spots.size() < 40:
			continue
		var most := 0.0
		for q: Array in spots:
			most = maxf(most, -(q[1] as Vector3).y)
		var lo := 9.0
		var hi := -9.0
		for q: Array in spots:                       # how wide the lid is
			if -(q[1] as Vector3).y > most * 0.30:
				lo = minf(lo, (q[0] as Vector3).x)
				hi = maxf(hi, (q[0] as Vector3).x)
		var edge := []                               # where the lids meet, and how much lid there is over it
		for i in WIDE + 1:
			var x := lerpf(lo, hi, float(i) / WIDE)
			var low := 9.0
			var top := -9.0
			for q: Array in spots:
				var p: Vector3 = q[0]
				if absf(p.x - x) < (hi - lo) / WIDE * 0.9 and -(q[1] as Vector3).y > most * 0.22:
					low = minf(low, p.y)
					top = maxf(top, p.y)
			edge.append([low, top])
		for turn in 2:                               # no steps from one place to the next
			var was := edge.duplicate(true)
			for i in range(1, WIDE):
				for c in 2:
					edge[i][c] = was[i - 1][c] * 0.25 + was[i][c] * 0.5 + was[i + 1][c] * 0.25
		var grid := []
		for i in WIDE + 1:
			for j in TALL + 1:
				var u := float(i) / WIDE
				var v := pow(float(j) / TALL, 1.5)
				var at := Vector3(lerpf(lo, hi, u), lerpf(edge[i][0], edge[i][1], v) , 0)
				var sum := 0.0
				var z := 0.0
				var out_ := -9.0          # the lid itself, not the fold behind it
				for q: Array in spots:
					var p: Vector3 = q[0]
					var w := 1.0 / (pow(Vector2(p.x - at.x, p.y - at.y).length_squared(), 1.5) + 1e-10)
					sum += w
					z += p.z * w
					if Vector2(p.x - at.x, p.y - at.y).length() < 0.0032:
						out_ = maxf(out_, p.z)
				at.z = maxf(z / sum, out_) + 0.0011
				var ends := smoothstep(0.0, 0.16, minf(u, 1.0 - u))
				var ink := maxf(0.95 * (1.0 - smoothstep(0.10, 0.24, v)), 0.60 * (1.0 - smoothstep(0.35, 1.0, v)))
				grid.append([head.affine_inverse() * at, Color(0.055, 0.030, 0.025, ink * ends)])
		for i in WIDE:
			for j in TALL:
				var k := i * (TALL + 1) + j
				for n: int in [k, k + TALL + 1, k + TALL + 2, k, k + TALL + 2, k + 1]:
					st.set_color(grid[n][1])
					st.add_vertex(grid[n][0])
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	if mi.mesh.get_surface_count() == 0:
		return null
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.render_priority = 1
	mi.material_override = m
	mi.layers = face.layers
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	out.add_child(mi)
	out.set("_mat", m)
	var on := BoneAttachment3D.new()
	sk.add_child(on)
	on.bone_name = "head"
	on.add_child(out)
	out.call("shut", 0.0)
	return out


static func _new() -> Node3D:
	return (load("res://scripts/vn/Lashes.gd") as GDScript).new()


## 0 open .. 1 shut, as the figure's "blink"
func shut(k: float) -> void:
	var on := smoothstep(0.70, 0.96, k)
	visible = on > 0.01
	if _mat != null:
		_mat.albedo_color.a = on
