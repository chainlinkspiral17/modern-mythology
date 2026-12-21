# SurfaceKit.gd
# ════════════════════════════════════════════════════════════════
# THE SURFACE KIT (2026-12-18). The user, on the Deck: "we should start
# getting better quality imagery for the backgrounds. it's all too flat and
# ugly. even simple public domain or stock textures might help."
#
# Every locale part is a flat vertex colour (the builders' palette). This
# gives a part a SURFACE: a tileable photograph of brick, plaster, boards,
# concrete, asphalt, cloth… laid on it by world-space triplanar projection
# (the builders make no UVs; triplanar needs none, and a merged chunk keeps
# the same grain as its parts). The photograph is used as a LUMINANCE detail
# around 1.0, so the builder's colour stays the colour and the texture brings
# grain, joints, wear; its normal map (when there is one) brings relief.
#
# The kit is data: resources/vn/surface_kit.json names each class, the words
# in a part's name that choose it (and words that veto it), its tile size in
# metres and how strongly the grain shows. The pictures live in
# res://assets/textures/surface_kit/<class>/ as detail.jpg (the photograph's
# luminance around 1.0) and an
# optional normal.(jpg|png) (OpenGL convention), prepared from a CC0 download
# by godot/tools/surface_kit_prep.py. A class with no picture on
# disk does nothing: a room without the kit renders exactly as before.
#
# apply(root) — Background3D, after HeroArt, before StaticMerge folds the
# parts (it groups by material, so a class is one material per source
# material and merges as before). MM_SURFACE_KIT=0 in the environment turns
# it off (A/B); MM_SURFACE_WEAR=0 only the draft-3 wear layer (a broad
# mottle from the same photograph, wear.jpg, through the detail slot).
#
# NEXT (draft 4): tune `contrast` / `wear` by eye on the Deck (1280x800);
# try a shared aperiodic grime source instead of each class's own photograph
# (a regular source repeats its blotches every 5 tiles); pack the raw files
# into the export (Image.load_from_file reads files an export doesn't ship).
# ════════════════════════════════════════════════════════════════
extends RefCounted

const KIT_JSON := "res://resources/vn/surface_kit.json"
const KIT_DIR := "res://assets/textures/surface_kit/"

static var _loaded: bool = false
static var _order: Array[String] = []
static var _classes: Dictionary = {}       # name -> {words, not, scale, tex, nrm, nrm_scale}
static var _wear_x: float = 5.0           # the wear layer's tile, as a multiple of the class's
static var _rooms: Dictionary = {}         # locale root name -> {class: class it becomes there ("" = none)}
static var _mat_cache: Dictionary = {}     # "<material id>|<class>" -> StandardMaterial3D
static var last_counts: Dictionary = {}    # class -> parts dressed in the last apply


static func apply(root: Node) -> int:
	if root == null or OS.get_environment("MM_SURFACE_KIT") == "0":
		return 0
	_load()
	if _order.is_empty():
		return 0
	last_counts.clear()
	var dbg: String = OS.get_environment("MM_SURFACE_DEBUG")
	if dbg == "1" or dbg.begins_with("bit:"):
		return _paint_classes(root, int(dbg.substr(4)) if dbg.begins_with("bit:") else -1)
	var dressed: int = 0
	var boards: Dictionary = _board_slabs(root)
	for n: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi == null or mi.mesh == null or String(mi.name).begins_with("HeroArt_") or mi.is_in_group("no_surface_kit"):
			continue
		var cls: String = _class_of(mi, root, boards)
		if cls == "":
			continue
		var did: bool = false
		for si in mi.mesh.get_surface_count():
			var src: Material = mi.get_active_material(si)
			var sm: StandardMaterial3D = src as StandardMaterial3D
			if src != null and sm == null:
				continue                    # a shader material is somebody's on purpose
			if sm != null and (sm.albedo_texture != null or sm.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED
					or sm.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED or sm.emission_enabled):
				continue                    # already textured, glass, a void, a glow
			var has_color: bool = (mi.mesh.surface_get_format(si) & Mesh.ARRAY_FORMAT_COLOR) != 0
			var dressed_mat: StandardMaterial3D = _material_for(sm, cls, has_color, _variant(cls, String(root.name), _thing_of(String(mi.name), cls)))
			if dressed_mat != null:
				mi.set_surface_override_material(si, dressed_mat)
				did = true
		if did:
			dressed += 1
			last_counts[cls] = int(last_counts.get(cls, 0)) + 1
	if dressed > 0:
		print("[SurfaceKit] %s: %d part(s) dressed %s" % [root.name, dressed, str(last_counts)])
	return dressed


## MM_SURFACE_DEBUG=1 (pass 789): the COVERAGE VIEW. Every part is painted
## one flat, unlit colour for the class its name chooses (the legend is
## CLASS_COLORS; bare parts mid grey, parts the kit skips on purpose — glass,
## glows, textured — near black). A before/after render can't show a wrong
## class on a small or far part; this frame shows every one at a glance.
const CLASS_COLORS: Dictionary = {
	"brick": Color(0.80, 0.25, 0.15), "tile": Color(0.55, 0.85, 0.95),
	"asphalt": Color(0.20, 0.20, 0.45), "concrete": Color(0.85, 0.85, 0.70),
	"rock": Color(0.50, 0.35, 0.60), "gravel": Color(0.95, 0.60, 0.80),
	"grass": Color(0.20, 0.85, 0.20), "sand": Color(0.98, 0.90, 0.40),
	"ground": Color(0.55, 0.40, 0.20), "carpet": Color(0.95, 0.20, 0.60),
	"wood_floor": Color(0.95, 0.55, 0.10), "leather": Color(0.45, 0.10, 0.10),
	"fabric": Color(0.65, 0.45, 0.95), "bark": Color(0.35, 0.22, 0.10),
	"foliage": Color(0.05, 0.45, 0.15), "wood": Color(0.90, 0.75, 0.35),
	"corrugated": Color(0.30, 0.70, 0.70), "roof": Color(0.60, 0.10, 0.35),
	"metal": Color(0.20, 0.55, 0.95), "siding": Color(0.95, 0.95, 0.20),
	"plaster": Color(1.0, 1.0, 1.0),
	"stone": Color(0.75, 0.60, 0.45), "vinyl": Color(0.45, 0.95, 0.75),
	"cardboard": Color(0.15, 0.55, 0.55),
}
const BARE_COLOR := Color(0.45, 0.45, 0.45)
const SKIP_COLOR := Color(0.08, 0.08, 0.08)


static func _flat(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.disable_fog = true
	m.albedo_color = c
	return m


## MM_SURFACE_DEBUG=bit:K (pass 807): a BIT PLANE of the coverage view, for
## measuring. Each class has a code (its place in the kit's `order` + 1;
## bare 30, skipped 31); a part is pure white when bit K of its code is set,
## black otherwise, unshaded and unfogged. Five renders (K = 0..4) give every
## pixel its class exactly, whatever the painter and the grade do to colour
## (godot/tools/surface_visibility.py reads them).
static func _code_of(key: String) -> int:
	if key == "_bare":
		return 30
	if key == "_skip":
		return 31
	return _order.find(key) + 1


static func _paint_classes(root: Node, bit: int = -1) -> int:
	var boards: Dictionary = _board_slabs(root)
	var mats: Dictionary = {}
	var painted: int = 0
	var bare: Dictionary = {}                  # bare part name -> its largest face, m2 (summed)
	var overridden: int = 0
	for n: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi == null or mi.mesh == null:
			continue
		var cls: String = ""
		if not (String(mi.name).begins_with("HeroArt_") or mi.is_in_group("no_surface_kit")):
			cls = _class_of(mi, root, boards)
		for si in mi.mesh.get_surface_count():
			var src: Material = mi.get_active_material(si)
			var sm: StandardMaterial3D = src as StandardMaterial3D
			var key: String = cls if cls != "" else "_bare"
			if (src != null and sm == null) or (sm != null and (sm.albedo_texture != null
					or sm.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED
					or sm.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED or sm.emission_enabled)):
				key = "_skip"
			if not mats.has(key):
				var col: Color = BARE_COLOR
				if bit >= 0:
					col = Color.WHITE if (_code_of(key) >> bit) & 1 == 1 else Color.BLACK
				elif key == "_skip":
					col = SKIP_COLOR
				elif CLASS_COLORS.has(key):
					col = CLASS_COLORS[key]
				mats[key] = _flat(col)
			mi.set_surface_override_material(si, mats[key] as StandardMaterial3D)
		if mi.material_override != null:
			# a whole-mesh override beats every surface material: the kit
			# never reaches this part, so the view shows it as skipped
			if not mats.has("_skip"):
				var sc: Color = SKIP_COLOR
				if bit >= 0:
					sc = Color.WHITE if (31 >> bit) & 1 == 1 else Color.BLACK
				mats["_skip"] = _flat(sc)
			mi.material_override = mats["_skip"] as StandardMaterial3D
			overridden += 1
		painted += 1
		if cls != "":
			last_counts[cls] = int(last_counts.get(cls, 0)) + 1
		elif not String(mi.name).begins_with("HeroArt_"):
			var basis: Basis = mi.global_transform.basis if mi.is_inside_tree() else mi.transform.basis
			var sz: Vector3 = (basis * mi.mesh.get_aabb().size).abs()
			var dims: Array[float] = [sz.x, sz.y, sz.z]
			dims.sort()
			var stem: String = String(mi.name).split("__")[0].rstrip("0123456789_.+-")
			bare[stem] = float(bare.get(stem, 0.0)) + dims[1] * dims[2]
	print("[SurfaceKit] COVERAGE VIEW %s: %d part(s), %d behind a material_override %s" % [root.name, painted, overridden, str(last_counts)])
	var names: Array = bare.keys()
	names.sort_custom(func(a: Variant, b: Variant) -> bool: return float(bare[a]) > float(bare[b]))
	var top: PackedStringArray = PackedStringArray()
	for i in mini(15, names.size()):
		top.append("%s %.0f" % [String(names[i]), float(bare[names[i]])])
	print("[SurfaceKit] COVERAGE VIEW %s bare (largest, m2): %s" % [root.name, ", ".join(top)])
	return painted


## (pass 794) make_floor names every floor pad "<prefix>_Slab"; a BOARD floor
## also leaves its seams joined as "<prefix>_Stock", a vinyl/tile grid floor
## "<prefix>_SeamX/Y" instead. So a slab with a _Stock sibling is boards
## (wood_floor); without one it keeps what its name picks (concrete).
## (pass 810) and a GRID floor (vinyl, VCT: seams "<prefix>_SeamX_*") is vinyl.
## Returns slab name -> the class its seams say.
static func _board_slabs(root: Node) -> Dictionary:
	var names: Dictionary = {}
	for n: Node in root.find_children("*_SeamX*", "MeshInstance3D", true, false):
		var nm: String = String(n.name)
		names[nm.substr(0, nm.find("_SeamX")) + "_Slab"] = "vinyl"
	for n: Node in root.find_children("*_Stock", "MeshInstance3D", true, false):
		var nm: String = String(n.name)
		names[nm.substr(0, nm.length() - 6) + "_Slab"] = "wood_floor"
	return names


static func _class_of(mi: MeshInstance3D, root: Node, boards: Dictionary) -> String:
	var nm: String = String(mi.name)
	if boards.has(nm):
		var cls: String = String(boards[nm])
		var remap: Dictionary = _rooms.get(String(root.name), {}) as Dictionary
		if remap.has(cls):
			cls = _remapped(cls, remap[cls], _words(nm))
		return cls if _classes.has(cls) else ""
	return classify(nm, String(root.name))


## The class a part's name chooses: its words (split at _ and at CamelCase),
## the classes tried in the kit's order, a class's `not` words a veto; then
## the room's remap (the kit's `rooms`: a Kwik Stop "Floor" is vinyl tile,
## not boards). A remap to a class with no picture leaves the part alone.
static func classify(part_name: String, room: String = "") -> String:
	var cls: String = _classify_words(part_name)
	if cls != "" and room != "" and _rooms.has(room):
		var remap: Dictionary = _rooms[room]
		if remap.has(cls):
			cls = _remapped(cls, remap[cls], _words(part_name))
	return cls


## A room's remap value: a class name, or (pass 794) {"to": class, "unless":
## [words]} — the remap passes over a part with any of those words (the
## diner's floors are checker vinyl, its porch decks and planks are boards).
static func _remapped(cls: String, rule: Variant, words: PackedStringArray) -> String:
	var to: String = ""
	if rule is Dictionary:
		var d: Dictionary = rule as Dictionary
		for w: Variant in (d.get("unless", []) as Array):
			if _has_all(words, String(w)):
				return cls
		to = String(d.get("to", ""))
	else:
		to = String(rule)
	if to != "" and not _classes.has(to):
		return ""
	return to


static func _classify_words(part_name: String) -> String:
	_load()
	var words: PackedStringArray = _words(part_name)
	for cls: String in _order:
		var c: Dictionary = _classes[cls]
		var hit: bool = false
		for w: String in (c["words"] as PackedStringArray):
			if _has_all(words, w):
				hit = true
				break
		if not hit:
			continue
		var veto: bool = false
		for w: String in (c["not"] as PackedStringArray):
			if _has_all(words, w):
				veto = true
				break
		if not veto:
			return cls
	return ""


# A `words` or `not` entry may join words with "+": it counts only when the
# name has all of them. "bar+top" is a bar counter, not a push bar; the veto
# "hemlock+house" keeps a house on Hemlock Street from being a tree while a
# hemlock's canopy still is one. Pass 780. A term "!w" (pass 799) means the
# word is ABSENT: the veto "band+!out" keeps painted bands bare but lets the
# Houston towers' "Out_Tower_*_Band" through.
static func _has_all(words: PackedStringArray, entry: String) -> bool:
	if not entry.contains("+"):
		return entry in words
	for part: String in entry.split("+"):
		if part.begins_with("!"):
			if part.substr(1) in words:
				return false
		elif not (part in words):
			return false
	return true


static func _words(part_name_full: String) -> PackedStringArray:
	# A variant tag ("Ball__school_field_evening", "Old_Buick_Body__cab_tpc")
	# names the scene the prop belongs to, not what it is made of: read
	# only the part before "__" (pass 778: "cab" made a Buick wood).
	var part_name: String = part_name_full
	var cut: int = part_name_full.find("__")
	if cut > 0:
		part_name = part_name_full.substr(0, cut)
	var out := PackedStringArray()
	var cur: String = ""
	var prev_lower: bool = false
	for i in part_name.length():
		var ch: String = part_name[i]
		var is_alpha: bool = (ch >= "a" and ch <= "z") or (ch >= "A" and ch <= "Z")
		var is_upper: bool = ch >= "A" and ch <= "Z"
		if not is_alpha:
			if cur != "":
				out.append(cur.to_lower())
			cur = ""
			prev_lower = false
			continue
		if is_upper and prev_lower and cur != "":
			out.append(cur.to_lower())
			cur = ""
		cur += ch
		prev_lower = not is_upper
	if cur != "":
		out.append(cur.to_lower())
	return out


## Which of a class's picture sets a room wears (pass 763: two plasters, two
## floors … so one house doesn't wear the same wall as the next). Steady per
## room and class; a room's `"<class>#": n` in the kit's `rooms` pins one.
## (2026-12-20, pass 814) the user: "different fabrics, materials have the
## same identical pattern, suggest unreality." The photo was chosen per ROOM and
## class, so a room's blanket, sheet and couch were one cloth, and every wooden
## thing one grain at one size. Now per THING: the hash takes the class's own
## trigger word that names the part (the last one in its name: Bed_Blanket_Drop
## -> "blanket", Bed_Sheet -> "sheet", every Table_* -> "table"), so one object
## stays one material while different objects differ. Each photo also has its
## own scale (VARIANT_SCALE), so two things on one photo still differ in size.
## A room can still pin a class with "<class>#": N.
static func _variant(cls: String, room: String, thing: String = "") -> int:
	var sets: Array = (_classes[cls] as Dictionary)["sets"]
	if sets.size() < 2:
		return 0
	if _rooms.has(room):
		var remap: Dictionary = _rooms[room]
		if remap.has(cls + "#"):
			return clampi(int(remap[cls + "#"]) - 1, 0, sets.size() - 1)
	return posmod((room + "|" + cls + "|" + thing).hash(), sets.size())


const VARIANT_SCALE: Array[float] = [1.0, 0.78, 1.22, 0.9, 1.12, 0.7, 1.3, 0.84, 1.06]


## The trigger entry of `cls` that names this part: of the class's words found
## in the name, the one that comes LAST (the noun nearest the end).
static func _thing_of(part_name: String, cls: String) -> String:
	var words: PackedStringArray = _words(part_name)
	var best: String = ""
	var best_at: int = -1
	for w: String in ((_classes[cls] as Dictionary)["words"] as PackedStringArray):
		var at: int = -1
		for t: String in w.split("+"):
			if not t.begins_with("!"):
				at = maxi(at, words.find(t))
		if at > best_at:
			best_at = at
			best = w
	return best


static func _material_for(src: StandardMaterial3D, cls: String, has_color: bool, variant: int = 0) -> StandardMaterial3D:
	# keyed on what the source LOOKS like, not its id: the glTF importer gives
	# every part its own copy of the same material, and one dressed copy per
	# part would leave StaticMerge nothing to fold (it groups by material)
	var key: String = "%s|%s|%s|%d" % [_look_key(src), cls, has_color, variant]
	if _mat_cache.has(key):
		return _mat_cache[key]
	var c: Dictionary = _classes[cls]
	var pics: Dictionary = (c["sets"] as Array)[variant]
	var m: StandardMaterial3D = (src.duplicate() as StandardMaterial3D) if src != null else StandardMaterial3D.new()
	if has_color:
		m.vertex_color_use_as_albedo = true
	# the detail is stored at half its value (it reaches 2.0): the colour twice
	# in linear light brings the mean back to the builder's colour; the wear
	# layer is stored the same way and multiplies in, so twice again
	var wear: Texture2D = pics.get("wear") as Texture2D
	var gain: float = 4.0 if wear != null else 2.0
	var base: Color = m.albedo_color.srgb_to_linear()
	m.albedo_color = Color(base.r * gain, base.g * gain, base.b * gain, m.albedo_color.a).linear_to_srgb()
	m.albedo_texture = pics["tex"]
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_triplanar_sharpness = 4.0
	var s: float = 1.0 / maxf(float(c["scale"]) * VARIANT_SCALE[variant % VARIANT_SCALE.size()], 0.05)
	m.uv1_scale = Vector3(s, s, s)
	if wear != null:
		# THE WEAR (draft 3): the photograph's broad mottle, multiplied in at
		# wear_scale_x times the tile, on its own world-triplanar projection
		m.detail_enabled = true
		m.detail_albedo = wear
		m.detail_blend_mode = BaseMaterial3D.BLEND_MODE_MUL
		m.detail_uv_layer = BaseMaterial3D.DETAIL_UV_2
		m.uv2_triplanar = true
		m.uv2_world_triplanar = true
		m.uv2_triplanar_sharpness = 2.0
		var ws: float = 1.0 / maxf(float(c["scale"]) * float(c.get("wear_x", _wear_x)), 0.05)
		m.uv2_scale = Vector3(ws, ws, ws)
		m.uv2_offset = Vector3(0.37, 0.61, 0.19)   # its tile seams off the grain's
	if pics.get("nrm") != null:
		m.normal_enabled = true
		m.normal_texture = pics["nrm"]
		m.normal_scale = float(c.get("nrm_scale", 0.7))
		# (2026-12-19) an enabled detail layer REPLACES the normal map with the
		# detail normal, by the detail picture's alpha (opaque here), and an empty
		# detail normal reads flat: since the wear layer (draft 3) every kit
		# surface drew flat. The class's relief goes in the detail slot too (at
		# the wear's larger scale).
		if m.detail_enabled and OS.get_environment("MM_DETAIL_NRM") != "0":
			m.detail_normal = pics["nrm"]
	_mat_cache[key] = m
	return m


## StaticMerge._mat_key's reading of an untextured StandardMaterial3D (the
## only kind apply() dresses): its visible settings.
static func _look_key(sm: StandardMaterial3D) -> String:
	if sm == null:
		return "none"
	# (pass 807) the albedo BY VALUE: to_html() clamps to 8 bits, so a part a
	# preset recoloured past 1.0 (the grunion beach's day sand, x2.25) keyed as
	# plain white and took white sand's cached material — grey sand. StaticMerge
	# hit the same bug on 2026-12-18 (its _mat_key comment).
	var a: Color = sm.albedo_color
	return "%.4f,%.4f,%.4f,%.4f|%s%s|%.3f|%.3f|%.3f|%d|%d|%d|%d|%s%s%s%s" % [
		a.r, a.g, a.b, a.a, sm.vertex_color_use_as_albedo, sm.vertex_color_is_srgb,
		sm.roughness, sm.metallic, sm.metallic_specular,
		sm.cull_mode, sm.shading_mode, sm.diffuse_mode, sm.specular_mode,
		sm.rim_enabled, sm.clearcoat_enabled, sm.no_depth_test, sm.disable_receive_shadows]


static func _load() -> void:
	if _loaded:
		return
	_loaded = true
	if not FileAccess.file_exists(KIT_JSON):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(KIT_JSON))
	if typeof(parsed) != TYPE_DICTIONARY:
		push_warning("[SurfaceKit] surface_kit.json did not parse")
		return
	var data: Dictionary = parsed
	var classes: Dictionary = data.get("classes", {})
	var wear_spec: Dictionary = data.get("wear", {})
	_wear_x = float(wear_spec.get("scale_x", 5.0))
	var order: Array = data.get("order", classes.keys())
	for cv: Variant in order:
		var cls: String = String(cv)
		if not classes.has(cls):
			continue
		var spec: Dictionary = classes[cls]
		var tex: Texture2D = _detail_texture(cls)
		if tex == null:
			continue                            # no picture for this class yet
		var words := PackedStringArray()
		for w: Variant in (spec.get("words", []) as Array):
			words.append(String(w))
		var veto := PackedStringArray()
		for w: Variant in (spec.get("not", []) as Array):
			veto.append(String(w))
		var no_wear: bool = OS.get_environment("MM_SURFACE_WEAR") == "0"
		var sets: Array = [{"tex": tex, "nrm": _plain_texture(cls, "normal"),
			"wear": null if no_wear else _plain_texture(cls, "wear")}]
		for v in range(2, 10):             # detail_2.jpg … : the class's other pictures
			var vt: Texture2D = _plain_texture(cls, "detail_%d" % v)
			if vt == null:
				break
			sets.append({"tex": vt, "nrm": _plain_texture(cls, "normal_%d" % v),
				"wear": null if no_wear else _plain_texture(cls, "wear_%d" % v)})
		_classes[cls] = {"words": words, "not": veto, "scale": float(spec.get("scale_m", 1.0)),
			"sets": sets, "nrm_scale": float(spec.get("normal_scale", 0.7)),
			"wear_x": float(spec.get("wear_scale_x", _wear_x))}
		_order.append(cls)
	var rooms: Dictionary = data.get("rooms", {})
	for rv: Variant in rooms:
		if String(rv).begins_with("_"):
			continue
		var remap: Dictionary = rooms[rv]
		_rooms[String(rv)] = remap
	if not _order.is_empty():
		print("[SurfaceKit] %d surface(s): %s" % [_order.size(), ", ".join(_order)])


static func _find(cls: String, stem: String) -> String:
	for ext: String in ["jpg", "jpeg", "png", "webp"]:
		var p: String = KIT_DIR + cls + "/" + stem + "." + ext
		# an exported build has only the imported copy (ResourceLoader), the
		# working tree the file itself (FileAccess) — the Steam Machine's binary
		# found no picture at all before 2026-12-18
		if ResourceLoader.exists(p) or FileAccess.file_exists(p):
			return p
	return ""


## The photograph as a LUMINANCE detail around 1.0, stored halved in sRGB
## (d = 1 + g · (L / mean − 1), g set so d's spread is the class's
## `contrast`), made OFFLINE by godot/tools/surface_kit_prep.py from the CC0
## colour map: per-pixel work in GDScript at load would cost seconds a texture.
static func _detail_texture(cls: String) -> Texture2D:
	return _plain_texture(cls, "detail")


static func _plain_texture(cls: String, stem: String) -> Texture2D:
	var path: String = _find(cls, stem)
	if path == "":
		return null
	var img: Image = null
	# the imported texture first (it is what an export ships), its pixels taken
	# back so the mipmaps the triplanar tiling needs can be made here; the raw
	# file when the editor has not imported it yet
	if ResourceLoader.exists(path):
		var t: Texture2D = load(path) as Texture2D
		if t != null:
			img = t.get_image()
			if img != null and img.is_compressed():
				img.decompress()
	if (img == null or img.is_empty()) and FileAccess.file_exists(path):
		img = Image.load_from_file(ProjectSettings.globalize_path(path))
	if img == null or img.is_empty():
		return null
	if img.has_mipmaps():
		img.clear_mipmaps()
	if img.get_width() > 1024 or img.get_height() > 1024:
		img.resize(1024, 1024, Image.INTERPOLATE_LANCZOS)
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)
