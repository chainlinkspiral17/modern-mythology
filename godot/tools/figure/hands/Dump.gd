extends "res://scripts/vn/HandsRoom.gd"
# --moves a,b --fps n --out file: where every bone and every thing is, for feel.py
func _ready() -> void:
	super._ready()
	set_process(false)
	_go.call_deferred()
func _t(t: Transform3D) -> Array:
	return [t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y, t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z]
func _meshes(n: Node, out: Array) -> void:
	if n is MeshInstance3D and (n as MeshInstance3D).skin != null:
		out.append(n)
	for c in n.get_children():
		_meshes(c, out)
func _go() -> void:
	get_viewport().disable_3d = true
	var a := OS.get_cmdline_user_args()
	var inv := _holder.global_transform.affine_inverse()
	var out := FileAccess.open(a[a.find("--out") + 1], FileAccess.WRITE)
	var ms := []
	_meshes(bones.get_parent(), ms)
	if a.has("--mesh"):
		for m: MeshInstance3D in ms:
			for i in m.mesh.get_surface_count():
				var r := m.mesh.surface_get_arrays(i)
				var bind := []
				for b in m.skin.get_bind_count():
					var nm := m.skin.get_bind_name(b)
					bind.append([nm if nm != "" else bones.get_bone_name(m.skin.get_bind_bone(b)), _t(m.skin.get_bind_pose(b))])
				var v: PackedVector3Array = r[Mesh.ARRAY_VERTEX]
				var nn: PackedVector3Array = r[Mesh.ARRAY_NORMAL]
				out.store_line(JSON.stringify({"mesh": m.name, "surface": i, "bind": bind, "v": Marshalls.raw_to_base64(v.to_byte_array()), "n": Marshalls.raw_to_base64(nn.to_byte_array()), "b": Array(r[Mesh.ARRAY_BONES] as PackedInt32Array), "w": Marshalls.raw_to_base64((r[Mesh.ARRAY_WEIGHTS] as PackedFloat32Array).to_byte_array()), "i": Marshalls.raw_to_base64((r[Mesh.ARRAY_INDEX] as PackedInt32Array).to_byte_array())}))
	var fps := float(a[a.find("--fps") + 1])
	for mv: String in a[a.find("--moves") + 1].split(","):
		choose(int(mv))
		for i in 40: _go_on(0.033)
		_start()
		var next := 0.0
		while clock < _long - 0.05:
			_process(1.0 / 60.0)
			if clock >= next:
				next += 1.0 / fps
				var bs := {}
				for b in bones.get_bone_count():
					bs[bones.get_bone_name(b)] = _t(inv * bones.global_transform * bones.get_bone_global_pose(b))
				var th := {}
				for n: String in _things:
					if (_things[n] as Node3D).visible:
						th[n] = _t(inv * (_things[n] as Node3D).global_transform)
				if _door.visible:
					th["lever"] = _t(inv * _palm.global_transform)
				var st: Dictionary = hands.get("_s")
				var held := {}
				for s: String in ["l", "r"]:
					var m: Dictionary = st[s]
					held[s] = {"held": (m["held"] as Dictionary)["thing"] if m.has("held") else "", "touches": m.has("touches"), "t": m.get("t", -1.0), "takes": m.get("takes", -1.0), "now": _t(hands.call("now", s))}
				out.store_line(JSON.stringify({"move": int(mv), "t": clock, "bones": bs, "things": th, "hands": held, "table": _table.visible}))
	out.close()
	get_tree().quit()
