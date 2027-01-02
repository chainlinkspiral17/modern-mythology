extends RefCounted
## Something behind every eye. A sculpted face is a skin with a hole for each eye,
## and the lids never close on the ball all the way round: at the corners the room
## showed through the head (Andy, 2027-01-02: "backgrounds being visible in the eye
## sockets"). A dark bowl of flesh behind each ball ends that, for every figure
## with the modelled eyes, without touching its file.

const WIDE := 1.30               ## its size beside the ball's: as far out as the corners of the lids
const LIP := 88.0                ## how far from straight ahead it begins, degrees: behind the lids' edge


static func behind(fig: Node3D) -> Node3D:
	var all := Node3D.new()
	all.name = "Sockets"
	for m: MeshInstance3D in fig.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null or not m.get_node_or_null(m.skeleton) is Skeleton3D:      # a thing worn or held, not the body
			continue
		var sk := m.get_node(m.skeleton) as Skeleton3D
		var head := sk.find_bone("head")
		if head < 0:
			continue
		for i in m.mesh.get_surface_count():
			var mt := m.mesh.surface_get_material(i)
			if mt == null or mt.resource_name != "eyes":
				continue
			var at := m.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX] as PackedVector3Array
			var lo := at[0]
			var hi := at[0]
			for v in at:
				lo = lo.min(v)
				hi = hi.max(v)
			if all.get_parent() == null:
				var on := BoneAttachment3D.new()
				on.name = "SocketsOnHead"
				sk.add_child(on)
				on.bone_idx = head
				on.add_child(all)
			var b := MeshInstance3D.new()
			b.mesh = _bowl((hi - lo).y * 0.5 * WIDE)
			b.transform = sk.get_bone_global_rest(head).affine_inverse() * Transform3D(Basis.IDENTITY, _seat((lo + hi) * 0.5, (hi - lo).y * 0.5))
			all.add_child(b)
	if all.get_parent() == null:
		all.free()
		return null
	return all


## a little toward the nose, where the gap is, and back: at the temple side the skin is near
static func _seat(at: Vector3, r: float) -> Vector3:
	return at + Vector3(-signf(at.x) * r * 0.20, 0.0, -r * 0.08)


static func _bowl(r: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rows := 9
	var cols := 24
	for j in rows + 1:
		var a := deg_to_rad(lerpf(LIP, 180.0, float(j) / rows))
		for c in cols + 1:
			var t := TAU * c / cols
			var n := Vector3(sin(a) * cos(t), sin(a) * sin(t), cos(a))
			st.set_normal(Vector3(-n.x, -n.y, absf(n.z)).normalized())
			st.set_uv(Vector2(0.5, 0.5))
			st.add_vertex(n * r)
	for j in rows:
		for c in cols:
			var k := j * (cols + 1) + c
			for q: int in [k, k + 1, k + cols + 2, k, k + cols + 2, k + cols + 1]:
				st.add_index(q)
	var mt := StandardMaterial3D.new()
	mt.resource_name = "socket"
	mt.albedo_color = Color(0.20, 0.085, 0.065)
	mt.roughness = 1.0
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	st.set_material(mt)
	return st.commit()
