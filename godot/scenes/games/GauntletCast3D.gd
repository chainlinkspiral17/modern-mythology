extends Node3D
## GAUNTLET CAST (round 5, 2026-12-22): the visitors who are in the room
## with you, standing in the first-person 3D view.
##
## TarotGauntletGame calls sync() after every camera retarget with the
## visitors at the player's space. Each one gets a figure, cached by
## visitor id for the session:
##   - a hero GLB from assets/3d/characters/heroes/ when the visitor
##     matches one (fitted the way Portrait3D fits a hero: stood up,
##     scaled to ~1.75 m, feet on the floor, matte materials), loaded
##     on a thread so the turn never hitches;
##   - otherwise a camera-facing billboard of the visitor's face art
##     (unshaded, so it reads in any room light).
## Remote visitors (a phone call, an email, a comment) get a small
## floating portrait at chest height, like a screen in your hand.
## Figures stand a couple of metres ahead of the camera, spread
## sideways when several share the space, on the floor found by a
## downward probe of the locale's own triangles (heuristic fallback).
## A connected visitor steps aside and gets a soft warm rim.
## World geometry, not HUD: F4 never hides it.

const HERO_DIR := "res://assets/3d/characters/heroes/"
const TARGET_H := 1.75

var probe_root: Node = null          # the locale's root (meshes to probe)

var _figs: Dictionary = {}           # vid → Node3D
var _hero_index: Dictionary = {}     # basename → res path
var _hero_index_built: bool = false
var _pending: Dictionary = {}        # vid → glb path (threaded load)
var _faces_cache: Dictionary = {}    # mesh instance id → TriangleMesh (its BVH)
var _floor_cache: Dictionary = {}    # "x,z" → floor y
var _vantage_cache: Dictionary = {}  # camera spot → {dist, wall}
var _probe_meshes: Array = []        # [[MeshInstance3D, global AABB]]
var _probe_meshes_built: bool = false
var _last_entries: Array = []
var _last_cam: Camera3D = null
var _last_floor_hint: float = NAN


# ── Hero matching ───────────────────────────────────────────────
func _build_hero_index() -> void:
	_hero_index_built = true
	var d := DirAccess.open(HERO_DIR)
	if d == null:
		return
	var gnm: Dictionary = {}
	for f in d.get_files():
		var fn: String = f.trim_suffix(".import").trim_suffix(".remap")
		if not fn.ends_with(".glb"):
			continue
		var base: String = fn.get_basename()
		if base.ends_with("_gnm"):
			gnm[base.trim_suffix("_gnm")] = HERO_DIR + fn
		else:
			_hero_index[base] = HERO_DIR + fn
	for b in gnm:
		if not _hero_index.has(b):
			_hero_index[b] = gnm[b]


static func _s(v: Variant) -> String:
	return "" if v == null else str(v)


static func _norm(s: String) -> String:
	var out := ""
	var last_us := false
	for ch in s.to_lower():
		var ok: bool = (ch >= "a" and ch <= "z") or (ch >= "0" and ch <= "9")
		if ok:
			out += ch
			last_us = false
		elif not last_us and out != "":
			out += "_"
			last_us = true
	return out.trim_suffix("_")


## The hero GLB for a visitor, or "" — by as_hand_id first, then by a
## clear name match (the whole name, or a one-word name that only one
## hero carries). "Antonio Reber" is not antonio.
func hero_path_for(vid: String, vdef: Dictionary) -> String:
	if not _hero_index_built:
		_build_hero_index()
	if _hero_index.is_empty():
		return ""
	var cands: Array = []
	# JSON null (sun/star visitors carry "as_hand_id": null) is no id;
	# String(null) is a SCRIPT ERROR that dropped the whole cast.
	var ah: String = _s(vdef.get("as_hand_id", ""))
	for key in [ah, vid]:
		if key == "":
			continue
		for b: String in _hero_index:
			if key == b or b.begins_with(key + "_") or key.begins_with(b + "_"):
				if key == vid and key != b:
					continue   # an id like "nicola_for_dante" is not a name
				cands.append(b)
		if not cands.is_empty():
			break
	if cands.is_empty():
		var nm: String = _s(vdef.get("name", ""))
		var paren: int = nm.find("(")
		if paren > 0:
			nm = nm.substr(0, paren)
		var n: String = _norm(nm)
		if n != "":
			if _hero_index.has(n):
				cands.append(n)
			elif n.find("_") < 0:
				for b: String in _hero_index:
					if b == n or b.begins_with(n + "_"):
						cands.append(b)
	if cands.size() != 1:
		return ""
	return String(_hero_index[cands[0]])


static func is_remote(vid: String, vdef: Dictionary) -> bool:
	var nm: String = _s(vdef.get("name", "")).to_lower()
	for w in ["(phone", "phone)", "(email", "email,", "comment)", "(call", "(text", "voicemail", "(letter"]:
		if nm.find(w) >= 0:
			return true
	for s in ["_phone", "_email", "_comment", "_call", "_text", "_voicemail"]:
		if vid.ends_with(s) or vid.find(s + "_") >= 0:
			return true
	return false


# ── Public API ──────────────────────────────────────────────────
## entries: [{vid, hero (path or ""), face (Texture2D), connected, remote}]
## floor_hint: the floor's y under the camera when known (NAN otherwise).
func sync(cam: Camera3D, entries: Array, floor_hint: float = NAN) -> void:
	_last_entries = entries
	_last_cam = cam
	_last_floor_hint = floor_hint
	var want: Dictionary = {}
	for e: Dictionary in entries:
		want[String(e.get("vid", ""))] = true
	for vid in _figs.keys():
		var n: Node3D = _figs[vid]
		if is_instance_valid(n):
			n.visible = want.has(vid)
	if cam == null or not is_instance_valid(cam) or entries.is_empty():
		return
	# Camera basis, flattened to the floor plane.
	var cpos: Vector3 = cam.position
	var yaw: float = cam.rotation.y
	var fwd := Vector3(-sin(yaw), 0.0, -cos(yaw))
	var right := Vector3(cos(yaw), 0.0, -sin(yaw))
	# How far ahead the room lets a figure stand: a chest-height probe
	# so nobody is drawn inside the wall the camera faces.
	# Where a figure stands for this vantage — probed once per camera
	# spot and cached (the probes read the locale's triangles).
	var vkey: String = "%.2f,%.2f,%.2f,%.3f,%.3f,%.1f" % [cpos.x, cpos.y, cpos.z, yaw, cam.rotation.x, cam.fov]
	var vant: Dictionary = _vantage_cache.get(vkey, {})
	if vant.is_empty():
		vant = _probe_vantage(cam, fwd, floor_hint)
		_vantage_cache[vkey] = vant
	var dist: float = float(vant.get("dist", 2.4))
	var wall: float = float(vant.get("wall", -1.0))
	var ang: float = float(vant.get("ang", 0.0))
	if ang != 0.0:
		fwd = fwd.rotated(Vector3.UP, ang)
		right = right.rotated(Vector3.UP, ang)
	var n_people: int = 0
	for e: Dictionary in entries:
		if not bool(e.get("remote", false)):
			n_people += 1
	var slot: int = 0
	var remote_slot: int = 0
	for e: Dictionary in entries:
		var vid: String = String(e.get("vid", ""))
		var fig: Node3D = _figure_for(e)
		if fig == null:
			continue
		fig.visible = true
		var connected: bool = bool(e.get("connected", false))
		if bool(e.get("remote", false)):
			# A screen held at chest height, low right of view.
			var p: Vector3 = cpos + fwd * 1.1 + right * (0.42 + 0.30 * remote_slot) + Vector3(0, -0.32, 0)
			fig.position = p
			remote_slot += 1
			_set_glow(fig, connected)
			continue
		# Centred a little left of the frame's middle: the visitors
		# column covers the right of the picture.
		var lateral: float = (float(slot) - float(n_people - 1) * 0.5) * 0.8 - (0.12 * dist if ang == 0.0 else 0.0)
		if connected:
			lateral += 0.3 if lateral >= 0.0 else -0.3   # steps aside
		var d_here: float = dist + (0.35 if connected else 0.0)
		# Keep everyone inside the picture (the middle ~60 % of it).
		var half_w: float = d_here * tan(deg_to_rad(cam.fov) * 0.5) * 1.6
		lateral = clampf(lateral, -0.6 * half_w, 0.45 * half_w)
		var spot: Vector3 = cpos + fwd * d_here + right * lateral
		var fy: float = _floor_at(spot, cpos.y, floor_hint)
		fig.position = Vector3(spot.x, fy, spot.z)
		# Face the camera horizontally.
		var to_cam := Vector3(cpos.x - spot.x, 0.0, cpos.z - spot.z)
		if to_cam.length() > 0.01 and fig.has_meta("hero"):
			fig.rotation.y = atan2(to_cam.x, to_cam.z)
		_set_glow(fig, connected)
		slot += 1


func _probe_vantage(cam: Camera3D, fwd: Vector3, floor_hint: float) -> Dictionary:
	# Try straight ahead, then a little to either side (staying in the
	# frame), and take the first direction with room for a person.
	var best: Dictionary = {}
	# Left first: the visitors column covers the right of the picture.
	for ang in [0.0, 0.22, 0.4, -0.22, 0.55, -0.4]:
		var f: Vector3 = fwd.rotated(Vector3.UP, ang)
		var r: Dictionary = _probe_dir(cam, f, floor_hint)
		r["ang"] = ang
		if float(r["room"]) >= 1.9:
			return r
		if best.is_empty() or float(r["room"]) > float(best["room"]):
			best = r
	return best


func _probe_dir(cam: Camera3D, fwd: Vector3, floor_hint: float) -> Dictionary:
	var cpos: Vector3 = cam.position
	# The probes run at a person's hip and head height above the floor.
	# Only the head ray makes a wall: a table or a counter (hip only)
	# is something to stand behind, not a wall.
	var floor_c: float = _floor_at(cpos + fwd * 1.0, cpos.y, floor_hint)
	var hits: Array = []
	for hgt in [1.0, 1.6]:
		# Start a step out: the camera often sits in a booth's or a
		# counter's own geometry.
		var w: float = _ray(Vector3(cpos.x, floor_c + hgt, cpos.z) + fwd * 0.5, fwd, 5.5)
		hits.append(w + 0.5 if w > 0.0 else -1.0)
	var hip: float = hits[0]
	var head: float = hits[1]
	# Far enough out that their chest is in frame: a camera set high
	# over a table looks past anyone standing close. The bottom quarter
	# of the frame sits under the hand strip, so the chest has to land
	# no lower than ~62 % of the way down.
	var half_fov: float = deg_to_rad(cam.fov) * 0.5
	var below: float = maxf(0.08, atan(0.25 * tan(half_fov)) - cam.rotation.x)
	var dist: float = 2.4
	var drop: float = cpos.y - (floor_c + 1.25)
	if drop > 0.0:
		dist = clampf(drop / tan(below), 2.4, 5.5)
	if head > 0.0:
		dist = minf(dist, head - 0.5)
	if hip > 0.0 and absf(dist - hip) < 0.55:
		# Standing in the furniture: step behind it if there's room,
		# else in front of it.
		if head < 0.0 or hip + 0.6 <= head - 0.4:
			dist = hip + 0.6
		else:
			dist = hip - 0.55
	dist = maxf(dist, 1.0)
	var room: float = head if head > 0.0 else 6.0
	var spot: Vector3 = cpos + fwd * dist
	var fy: float = _floor_at(spot, cpos.y, floor_hint)
	# In frame? (chest above the hand strip)
	var d2: float = cpos.y - (fy + 1.25)
	if d2 > 0.0 and d2 / dist > tan(below) * 1.15:
		room = minf(room, 1.0)
	# And the camera has to see them: a clear line to chest and face.
	for hgt in [1.3, 1.62]:
		var aim: Vector3 = Vector3(spot.x, fy + hgt, spot.z) - cpos
		if _ray(cpos + aim.normalized() * 0.3, aim.normalized(), aim.length() - 0.6) > 0.0:
			room = 0.0
	return {"dist": dist, "wall": head, "room": room}


# ── Hero props (Hero Studio GLBs) ───────────────────────────────
## A held prop (THE LEAP's bindle once it's tied, an item in hand that
## has a model): low in the right of the view, as if carried. Fitted
## the way HeroProp fits one (longest extent to size_m, matte). The
## GLBs live on the Drive and are often absent: then nothing shows and
## nothing complains.
var _held: Node3D = null
var _held_path: String = ""
var _held_pending: String = ""

func sync_held_prop(cam: Camera3D, glb_path: String, size_m: float = 0.55) -> void:
	if glb_path != _held_path:
		_held_path = glb_path
		if _held != null and is_instance_valid(_held):
			_held.queue_free()
		_held = null
		_held_pending = ""
		if glb_path != "" and ResourceLoader.exists(glb_path):
			if ResourceLoader.load_threaded_request(glb_path) == OK:
				_held_pending = glb_path
				set_meta("held_size", size_m)
	if _held != null and is_instance_valid(_held) and cam != null and is_instance_valid(cam):
		var yaw: float = cam.rotation.y
		var fwd := Vector3(-sin(yaw), 0.0, -cos(yaw))
		var right := Vector3(cos(yaw), 0.0, -sin(yaw))
		_held.position = cam.position + fwd * 0.85 + right * 0.42 + Vector3(0, -0.48, 0)
		_held.rotation.y = yaw + 0.5


func _finish_held_prop() -> void:
	var st: int = ResourceLoader.load_threaded_get_status(_held_pending)
	if st == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		return
	var path: String = _held_pending
	_held_pending = ""
	if st != ResourceLoader.THREAD_LOAD_LOADED or path != _held_path:
		return
	var ps: PackedScene = ResourceLoader.load_threaded_get(path) as PackedScene
	if ps == null:
		return
	var model: Node3D = ps.instantiate() as Node3D
	if model == null:
		return
	var holder := Node3D.new()
	holder.name = "held_prop"
	add_child(holder)
	holder.add_child(model)
	var meshes: Array = []
	_collect_meshes(model, meshes)
	var bb: AABB = _merged_aabb(model, meshes)
	var longest: float = maxf(bb.size.x, maxf(bb.size.y, bb.size.z))
	if meshes.is_empty() or longest < 0.0001:
		holder.queue_free()
		return
	model.scale = Vector3.ONE * (float(get_meta("held_size", 0.55)) / longest)
	bb = _merged_aabb(model, meshes)
	model.position -= bb.get_center()
	for mi: MeshInstance3D in meshes:
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_held = holder
	sync_held_prop(_last_cam, _held_path)


func _process(_dt: float) -> void:
	if _held_pending != "":
		_finish_held_prop()
	if _pending.is_empty():
		return
	var done: Array = []
	for vid in _pending:
		var path: String = _pending[vid]
		var st: int = ResourceLoader.load_threaded_get_status(path)
		if st == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			continue
		done.append(vid)
		if st != ResourceLoader.THREAD_LOAD_LOADED:
			continue
		var ps: PackedScene = ResourceLoader.load_threaded_get(path) as PackedScene
		var holder: Node3D = _figs.get(vid, null)
		if ps == null or holder == null or not is_instance_valid(holder):
			continue
		var model: Node3D = ps.instantiate() as Node3D
		if model == null:
			continue
		holder.add_child(model)
		if _fit_hero(model):
			holder.set_meta("hero", true)
			var bb: Node = holder.get_node_or_null("billboard")
			if bb != null:
				bb.queue_free()
		else:
			model.queue_free()
	for vid in done:
		_pending.erase(vid)
	if not done.is_empty():
		sync(_last_cam, _last_entries, _last_floor_hint)


# ── Figure construction ─────────────────────────────────────────
func _figure_for(e: Dictionary) -> Node3D:
	var vid: String = String(e.get("vid", ""))
	if _figs.has(vid) and is_instance_valid(_figs[vid]):
		return _figs[vid]
	var holder := Node3D.new()
	holder.name = "cast_" + vid
	add_child(holder)
	_figs[vid] = holder
	var remote: bool = bool(e.get("remote", false))
	var tex: Texture2D = e.get("face", null)
	# Billboard first — it stays until (and unless) the hero GLB lands.
	if tex != null:
		var spr := Sprite3D.new()
		spr.name = "billboard"
		tex = _vignette(tex)
		spr.texture = tex
		spr.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y if not remote else BaseMaterial3D.BILLBOARD_ENABLED
		spr.shaded = false
		spr.double_sided = true
		spr.alpha_cut = SpriteBase3D.ALPHA_CUT_DISABLED
		spr.transparent = true
		spr.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		var h_px: float = maxf(1.0, float(tex.get_height()))
		var want_h: float = 0.32 if remote else 0.82
		spr.pixel_size = want_h / h_px
		spr.position = Vector3(0, 0, 0) if remote else Vector3(0, 1.24, 0)
		spr.offset = Vector2.ZERO
		holder.add_child(spr)
		if not remote:
			holder.add_child(_shadow_disc())
	var hero: String = String(e.get("hero", ""))
	if hero != "" and not remote and ResourceLoader.exists(hero):
		if ResourceLoader.load_threaded_request(hero) == OK:
			_pending[vid] = hero
	return holder


## The face art with an oval fade to transparent, so a square portrait
## reads as a presence in the room rather than a sign on a stand.
func _vignette(tex: Texture2D) -> Texture2D:
	var img: Image = tex.get_image()
	if img == null or img.is_empty():
		return tex
	img = img.duplicate()
	if img.is_compressed():
		if img.decompress() != OK:
			return tex
	img.convert(Image.FORMAT_RGBA8)
	var w: int = img.get_width()
	var h: int = img.get_height()
	if w > 160 or h > 160:
		var k: float = 160.0 / float(maxi(w, h))
		img.resize(maxi(8, int(w * k)), maxi(8, int(h * k)), Image.INTERPOLATE_BILINEAR)
		w = img.get_width()
		h = img.get_height()
	for y in h:
		var ny: float = (float(y) + 0.5) / float(h) * 2.0 - 1.0
		for x in w:
			var nx: float = (float(x) + 0.5) / float(w) * 2.0 - 1.0
			var r: float = sqrt(nx * nx * 1.15 + ny * ny * 0.85)
			var a: float = clampf((1.0 - r) / 0.28, 0.0, 1.0)
			if a < 1.0:
				var c: Color = img.get_pixel(x, y)
				c.a *= a * a * (3.0 - 2.0 * a)
				img.set_pixel(x, y, c)
	return ImageTexture.create_from_image(img)


func _shadow_disc() -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = "shadow"
	var m := CylinderMesh.new()
	m.top_radius = 0.34
	m.bottom_radius = 0.34
	m.height = 0.01
	m.radial_segments = 20
	mi.mesh = m
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = Color(0, 0, 0, 0.35)
	mi.material_override = mat
	mi.position = Vector3(0, 0.01, 0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


## Portrait3D._orient_and_scale_character, ported: stand the model
## up (Meshy exports are sometimes Z- or X-up), scale it to TARGET_H,
## centre it on X/Z and drop its feet to y 0; matte the materials.
func _fit_hero(root: Node3D) -> bool:
	var meshes: Array = []
	_collect_meshes(root, meshes)
	if meshes.is_empty():
		return false
	var bb: AABB = _merged_aabb(root, meshes)
	var sz: Vector3 = bb.size
	if sz.z > sz.y and sz.z >= sz.x:
		root.rotation.x = -PI * 0.5
	elif sz.x > sz.y and sz.x > sz.z * 1.6:
		root.rotation.z = PI * 0.5
	bb = _merged_aabb(root, meshes)
	if bb.size.y < 0.001:
		return false
	var s: float = TARGET_H / bb.size.y
	root.scale = Vector3.ONE * s
	bb = _merged_aabb(root, meshes)
	var c: Vector3 = bb.get_center()
	root.position -= Vector3(c.x, bb.position.y, c.z)
	for mi: MeshInstance3D in meshes:
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mesh: Mesh = mi.mesh
		if mesh == null:
			continue
		for i in mesh.get_surface_count():
			var mat: Material = mi.get_active_material(i)
			if mat is StandardMaterial3D:
				var m2: StandardMaterial3D = (mat as StandardMaterial3D).duplicate()
				m2.roughness = 1.0
				m2.metallic = 0.0
				m2.metallic_specular = 0.1
				# A notch darker: the locales light their own flat
				# vertex colours hot, and a painted texture under the
				# same lamps (plus the post stack) washed out to white.
				m2.albedo_color = m2.albedo_color * Color(0.62, 0.62, 0.62, 1.0)
				mi.set_surface_override_material(i, m2)
	return true


func _collect_meshes(n: Node, out: Array) -> void:
	if n is MeshInstance3D:
		out.append(n)
	for ch in n.get_children():
		_collect_meshes(ch, out)


## AABB of the meshes in the holder's frame (the root's own transform
## applied, the holder's not), so the fit is placement-independent.
func _merged_aabb(root: Node3D, meshes: Array) -> AABB:
	var have := false
	var acc := AABB()
	for mi: MeshInstance3D in meshes:
		if mi.mesh == null:
			continue
		var xf: Transform3D = Transform3D.IDENTITY
		var n: Node = mi
		while n != null and n != root.get_parent():
			if n is Node3D:
				xf = (n as Node3D).transform * xf
			n = n.get_parent()
		var a: AABB = xf * mi.mesh.get_aabb()
		acc = a if not have else acc.merge(a)
		have = true
	return acc


func _set_glow(fig: Node3D, on: bool) -> void:
	var spr: Sprite3D = fig.get_node_or_null("billboard") as Sprite3D
	if spr != null:
		spr.modulate = Color(1.0, 0.93, 0.78) if on else Color(1, 1, 1)
	var glow: OmniLight3D = fig.get_node_or_null("glow") as OmniLight3D
	if on and glow == null:
		glow = OmniLight3D.new()
		glow.name = "glow"
		glow.light_color = Color(1.0, 0.78, 0.5)   # ~2700 K warm gel
		glow.light_energy = 0.6
		glow.omni_range = 1.6
		glow.shadow_enabled = false
		glow.position = Vector3(0, 1.3, 0.6)
		fig.add_child(glow)
	elif glow != null:
		glow.visible = on


# ── Locale probes ───────────────────────────────────────────────
func _floor_at(spot: Vector3, cam_y: float, hint: float) -> float:
	var key: String = "%d,%d,%d" % [int(round(spot.x * 4.0)), int(round(spot.z * 4.0)), int(round(cam_y * 4.0))]
	if _floor_cache.has(key):
		return _floor_cache[key]
	var fy: float
	var hit: float = _ray(Vector3(spot.x, cam_y - 0.9, spot.z), Vector3.DOWN, 3.0)
	if hit > 0.0 and (is_nan(hint) or absf(cam_y - 0.9 - hit - hint) < 0.6):
		fy = cam_y - 0.9 - hit
	elif not is_nan(hint):
		fy = hint
	elif cam_y > 0.8 and cam_y < 3.0:
		fy = 0.0
	else:
		fy = cam_y - 1.65
	_floor_cache[key] = fy
	return fy


## Distance along dir (unit) to the nearest locale triangle within
## max_d, or -1. Only meshes whose AABB the segment touches are read;
## their global triangles are cached for the session.
func _ray(from: Vector3, dir: Vector3, max_d: float) -> float:
	if probe_root == null or not is_instance_valid(probe_root):
		return -1.0
	var to: Vector3 = from + dir * max_d
	var seg := AABB(from, Vector3.ZERO).expand(to).grow(0.05)
	var best: float = -1.0
	if not _probe_meshes_built:
		_probe_meshes_built = true
		var meshes: Array = []
		_collect_meshes(probe_root, meshes)
		for m: MeshInstance3D in meshes:
			if m.mesh == null or not m.is_visible_in_tree() or is_ancestor_of(m):
				continue
			_probe_meshes.append([m, m.global_transform * m.mesh.get_aabb()])
	for pm: Array in _probe_meshes:
		var mi: MeshInstance3D = pm[0]
		if not is_instance_valid(mi) or not (pm[1] as AABB).intersects(seg):
			continue
		var tm: TriangleMesh = _tri_mesh(mi)
		if tm == null:
			continue
		# Into the mesh's own space; the BVH does the work in C++.
		var inv: Transform3D = mi.global_transform.affine_inverse()
		var lf: Vector3 = inv * from
		var ld: Vector3 = (inv.basis * dir)
		var hit: Dictionary = tm.intersect_ray(lf, ld.normalized())
		if hit.is_empty():
			continue
		var gp: Vector3 = mi.global_transform * Vector3(hit["position"])
		var d: float = gp.distance_to(from)
		if d <= max_d and (best < 0.0 or d < best):
			best = d
	return best


func _tri_mesh(mi: MeshInstance3D) -> TriangleMesh:
	var id: int = mi.get_instance_id()
	if not _faces_cache.has(id):
		_faces_cache[id] = mi.mesh.generate_triangle_mesh()
	return _faces_cache[id]
