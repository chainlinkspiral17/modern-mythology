extends SceneTree
## props whose turned surfaces face inward: volume by the triangles' own winding
func _initialize() -> void:
	var SP := load("res://scripts/vn/StageProps.gd")
	var names := {}
	for f in ["BungalowThings", "EmpressThings", "HierophantThings", "Ch1Things", "Ch2Things", "StageProps"]:
		var t := FileAccess.get_file_as_string("res://scripts/vn/%s.gd" % f)
		var re := RegEx.create_from_string("\\n\\t\\t((?:\"[a-z0-9_]+\",? ?)+):")
		for m in re.search_all(t):
			for q in m.get_string(1).split(","):
				names[q.strip_edges().trim_prefix("\"").trim_suffix("\"")] = true
	for n: String in names:
		var p: Node3D = SP.make(n)
		if p == null: continue
		root.add_child(p)
		var out := []
		var k := 0
		for mi: MeshInstance3D in p.find_children("*", "MeshInstance3D", true, false):
			if not mi.mesh is ArrayMesh: continue
			var mat := mi.material_override as StandardMaterial3D
			if mat == null or mat.cull_mode != BaseMaterial3D.CULL_BACK: continue
			var a := mi.mesh.surface_get_arrays(0)
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(v.size()))
			var c := Vector3.ZERO
			for q in v: c += q
			c /= v.size()
			var vol := 0.0
			var ar := 0.0
			for i in range(0, ix.size() - 2, 3):
				var A := v[ix[i]] - c
				var B := v[ix[i + 1]] - c
				var C := v[ix[i + 2]] - c
				vol += A.dot(B.cross(C)) / 6.0
				ar += (B - A).cross(C - A).length() * 0.5
			k += 1
			if vol > ar * 0.0004: out.append("%d(%d tris, %.5f)" % [k, ix.size() / 3, vol / maxf(ar, 1e-9)])      # front faces run clockwise here: a closed thing facing outward has a negative sum
		if not out.is_empty(): print("INWARD ", n, " ", out)
		p.free()
	quit()
