extends SceneTree
## PropDump — the shape of everything anyone holds in the staged scenes, in the thing's own space (2027-01-02).
##   godot --headless --path godot --script res://tools/figure/hands/PropDump.gd -- OUT_FOLDER [vol5_ch3_empress …]
## For tools/figure/hands/holds.py, which closes the real hand round each. One file a hold: OUT/NAME.json {"prop", "scene", "order", "tris": [x, y, z …]}

const StageProps := preload("res://scripts/vn/StageProps.gd")
const StagePage := preload("res://scripts/vn/StagePage.gd")

var _out := ""
var _have := {}


func _initialize() -> void:
	var ua := OS.get_cmdline_user_args()
	_out = ua[0]
	DirAccess.make_dir_recursive_absolute(_out)
	var names := Array(ua).slice(1)
	if names.is_empty():
		names = Array(DirAccess.get_files_at("res://resources/stages")).filter(func(f: String) -> bool: return f.ends_with(".json")).map(func(f: String) -> String: return f.trim_suffix(".json"))
	for n: String in names:
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://resources/stages/%s.json" % n))
		if d is Dictionary:
			_walk(d, n)
			for a: Dictionary in (d as Dictionary).get("acts", []):
				if a.get("set") is String:
					_walk(JSON.parse_string(FileAccess.get_file_as_string("res://resources/stages/sets/%s.json" % a["set"])), n)
	quit()


func _walk(o: Variant, scene: String) -> void:
	if o is Array:
		for v: Variant in o:
			_walk(v, scene)
	elif o is Dictionary:
		if o.get("prop") is String and o.get("held") is Dictionary and (o["held"] as Dictionary).has("as"):
			_dump(o["prop"], o, scene)
		for k: String in o:
			var v: Variant = o[k]
			if v is Dictionary and not v.has("prop") and v.get("held") is Dictionary and (v["held"] as Dictionary).has("as"):
				_dump(k, v, scene)
			_walk(v, scene)


func _dump(id: String, c: Dictionary, scene: String) -> void:
	var as_ := String(c["held"]["as"])
	if _have.has(as_):
		return
	_have[as_] = true
	var p: Node3D = StagePage.new() if id == "page" else (StageProps.slab(c) if id.begins_with("slab") else StageProps.make(id.get_slice("#", 0)))
	if p == null:
		print("nothing for ", id)
		return
	root.add_child(p)
	if id == "page":
		p.call("open", c)
	if p.has_node("stands"):                   # the shadow it throws on a table: not in a hand
		(p.get_node("stands") as Node3D).hide()
	var tris := PackedFloat32Array()
	for mi: MeshInstance3D in p.find_children("*", "MeshInstance3D", true, false) + ([p] if p is MeshInstance3D else []):
		if mi.mesh == null or not mi.is_visible_in_tree():
			continue
		var m: Material = mi.material_override if mi.material_override != null else mi.get_active_material(0)
		var flat := mi.mesh.get_aabb().size[mi.mesh.get_aabb().size.min_axis_index()] < 0.003
		if flat and (m is ShaderMaterial and "unshaded" in (m as ShaderMaterial).shader.code or m is BaseMaterial3D and (m as BaseMaterial3D).shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED and (m as BaseMaterial3D).transparency != BaseMaterial3D.TRANSPARENCY_DISABLED):
			continue                           # a pool of light or shade under it, a flame: nothing to hold
		var t := Transform3D.IDENTITY
		var n: Node = mi
		while n != p and n is Node3D:
			t = (n as Node3D).transform * t
			n = n.get_parent()
		for v: Vector3 in mi.mesh.get_faces():
			v = t * v
			tris.append_array([v.x, v.y, v.z])
	var f := FileAccess.open("%s/%s.json" % [_out, as_], FileAccess.WRITE)
	f.store_string(JSON.stringify({"prop": id, "scene": scene, "side": c["held"].get("side", "r"), "tris": Array(tris).map(func(x: float) -> float: return snappedf(x, 0.00001))}))
	print(as_, "  ", id, "  ", tris.size() / 9, " triangles  ", scene)
	p.free()
