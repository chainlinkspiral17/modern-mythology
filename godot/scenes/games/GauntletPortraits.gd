# GauntletPortraits.gd
# ════════════════════════════════════════════════════════════════
# (2026-12-23, Andy: "Portraits should be the 3D, using the style of
# the visual novel as well") Faces for the Tarot Gauntlet's visitors,
# rendered by the visual novel's own Portrait3D (scenes/vn/Portrait3D
# .tscn: the VN's three-light rig, matte materials, eye-line framing)
# from the same models the VN speaks with: CharLayer's hand table, the
# demon folder, and the Meshy roster's keys (tools/meshy_roster.json).
#
# One render per model per session, one Portrait3D alive at a time:
# texture_for() hands back an ImageTexture at once (the 2D face until
# the render lands) and the queue paints the 3D face into that same
# texture, so every TextureRect already showing it updates in place.
# Headless runs (the route replays, the bot) never render: the 2D face
# stays, and nothing waits on a frame.
# ════════════════════════════════════════════════════════════════
extends Node

const PORTRAIT_SCENE := preload("res://scenes/vn/Portrait3D.tscn")
const CL := preload("res://scenes/game/CharLayer.gd")
const ROSTER := "res://tools/meshy_roster.json"
const FACE_PX := 256
const BG := Color(0.07, 0.065, 0.08, 1.0)

# glb path → ImageTexture (shared across gauntlet sessions in one run)
static var _cache: Dictionary = {}
static var _rendered: Dictionary = {}      # glb path → true once painted
static var _roster_keys: Dictionary = {}   # key → [glb file]
static var _roster_loaded: bool = false

var _queue: Array = []                     # [glb path, seed]
var _busy: bool = false


static func _exists(p: String) -> bool:
	return FileAccess.file_exists(p) or ResourceLoader.exists(p)


static func _load_roster() -> void:
	_roster_loaded = true
	if not FileAccess.file_exists(ROSTER):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(ROSTER))
	if typeof(parsed) != TYPE_DICTIONARY:
		return
	for item: Variant in (parsed as Dictionary).get("entries", []):
		if typeof(item) != TYPE_DICTIONARY:
			continue
		var e: Dictionary = item
		var kind: String = String(e.get("kind", ""))
		if kind != "hero" and kind != "demon":
			continue
		# the gauntlet is Volume 5's game: a model the roster ties to
		# other volumes only is someone else with the same first name
		var vols: Array = []
		var vv: Variant = e.get("vol", [])
		if typeof(vv) == TYPE_ARRAY:
			vols = vv
		elif typeof(vv) == TYPE_INT or typeof(vv) == TYPE_FLOAT:
			vols = [int(vv)]
		var ok_vol: bool = vols.is_empty()
		for v: Variant in vols:
			if int(v) == 5:
				ok_vol = true
		if not ok_vol:
			continue
		var root: String = CL.PORTRAIT_3D_DEMON_ROOT if kind == "demon" else CL.PORTRAIT_3D_GLB_ROOT
		var file: String = String(e.get("file", ""))
		if file == "":
			continue
		for k: Variant in e.get("keys", []):
			var key: String = String(k)
			if not _roster_keys.has(key):
				_roster_keys[key] = []
			(_roster_keys[key] as Array).append(root + file)


static func _slug(s: String) -> String:
	var out := ""
	var last_us := false
	for ch in s.strip_edges().to_lower():
		var ok: bool = (ch >= "a" and ch <= "z") or (ch >= "0" and ch <= "9")
		if ok:
			out += ch
			last_us = false
		elif not last_us and out != "":
			out += "_"
			last_us = true
	return out.trim_suffix("_")


## The model the visual novel would speak this visitor with, or "".
## Tried in order: the visitor id, the hand it stands for, the full
## name (before any "(…)"), each through the demon table, the VN's hand
## table, the roster's keys and a model named for the key.
static func glb_for(vid: String, vdef: Dictionary) -> String:
	if not _roster_loaded:
		_load_roster()
	var keys: Array = []
	for v: Variant in [vid, vdef.get("as_hand_id", null)]:
		if v != null and str(v) != "":
			keys.append(str(v))
	var nm: String = "" if vdef.get("name", null) == null else str(vdef.get("name", ""))
	var paren: int = nm.find("(")
	if paren > 0:
		nm = nm.substr(0, paren)
	var ns: String = _slug(nm)
	if ns != "":
		keys.append(ns)
	for key: String in keys:
		if CL.PORTRAIT_3D_DEMON_KEY_TO_GLB.has(key):
			var dp: String = CL.PORTRAIT_3D_DEMON_ROOT + String(CL.PORTRAIT_3D_DEMON_KEY_TO_GLB[key])
			if _exists(dp):
				return dp
		if CL.PORTRAIT_3D_KEY_TO_GLB.has(key):
			var hp: String = CL.PORTRAIT_3D_GLB_ROOT + String(CL.PORTRAIT_3D_KEY_TO_GLB[key])
			if _exists(hp):
				return hp
		for rp: Variant in _roster_keys.get(key, []):
			if _exists(String(rp)):
				return String(rp)
		for root: String in [CL.PORTRAIT_3D_GLB_ROOT, CL.PORTRAIT_3D_DEMON_ROOT]:
			var direct: String = root + key + ".glb"
			if _exists(direct):
				return direct
	return ""


static func _can_render() -> bool:
	return DisplayServer.get_name() != "headless"


## A face texture for the visitor's model: the 2D face now, the VN's 3D
## render as soon as it is painted. null when no model exists (the
## caller keeps its own face).
func texture_for(vid: String, vdef: Dictionary, fallback: Texture2D) -> Texture2D:
	var glb: String = glb_for(vid, vdef)
	if glb == "" or not _can_render():
		return null
	if _cache.has(glb):
		return _cache[glb]
	var img: Image = null
	if fallback != null:
		img = fallback.get_image()
	if img == null or img.is_empty():
		img = Image.create(FACE_PX, FACE_PX, false, Image.FORMAT_RGBA8)
		img.fill(BG)
	else:
		img = img.duplicate()
		if img.is_compressed():
			img.decompress()
	var tex := ImageTexture.create_from_image(img)
	_cache[glb] = tex
	_queue.append([glb, abs(hash(glb)) % 100000])
	set_process(true)
	return tex


func _ready() -> void:
	set_process(not _queue.is_empty())


func _process(_dt: float) -> void:
	if _busy or _queue.is_empty():
		if _queue.is_empty():
			set_process(false)
		return
	var job: Array = _queue.pop_front()
	_render(String(job[0]), int(job[1]))


func _render(glb: String, take_seed: int) -> void:
	_busy = true
	var p: SubViewportContainer = PORTRAIT_SCENE.instantiate() as SubViewportContainer
	# Off-screen and below everything: the SubViewport renders on its own
	# (UPDATE_ALWAYS); the container is never meant to be seen.
	p.position = Vector2(-4000, -4000)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(p)
	await get_tree().process_frame
	var ok: bool = bool(p.call("load_character", glb, "neutral"))
	if ok:
		p.call("set_shot", "cu", "eye", take_seed)
		if glb.begins_with(CL.PORTRAIT_3D_DEMON_ROOT):
			p.call("set_demon_mode", true)
		# let the lights, the grade and the shot's ease settle
		for _f in 6:
			await get_tree().process_frame
		await get_tree().create_timer(0.7).timeout
		var vp_tex: Texture2D = p.call("get_viewport_texture") as Texture2D
		var raw: Image = vp_tex.get_image() if vp_tex != null else null
		if raw != null and not raw.is_empty():
			var face: Image = _compose(raw)
			var tex: ImageTexture = _cache.get(glb, null)
			if tex != null:
				tex.set_image(face)
			else:
				_cache[glb] = ImageTexture.create_from_image(face)
			_rendered[glb] = true
	p.queue_free()
	_busy = false


# The square around the face (the VN frames the eyes at Portrait3D.EYE_LINE
# of the slot), laid on a dark card so it reads on any panel.
func _compose(raw: Image) -> Image:
	if raw.is_compressed():
		raw.decompress()
	raw.convert(Image.FORMAT_RGBA8)
	var w: int = raw.get_width()
	var h: int = raw.get_height()
	var side: int = mini(w, h)
	var eye_y: int = int(float(h) * 0.35)
	var y0: int = clampi(eye_y - side / 2, 0, h - side)
	var x0: int = (w - side) / 2
	var sq: Image = raw.get_region(Rect2i(x0, y0, side, side))
	var out := Image.create(side, side, false, Image.FORMAT_RGBA8)
	out.fill(BG)
	out.blend_rect(sq, Rect2i(0, 0, side, side), Vector2i.ZERO)
	out.resize(FACE_PX, FACE_PX, Image.INTERPOLATE_LANCZOS)
	return out
