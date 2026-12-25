extends Node
## Scene + music catalog database. Autoloaded as "SceneDataDB".
## Reads JSON from res://resources/scenes/; user:// overrides take precedence.

const SCENES_BASE  := "res://resources/scenes/"
const SCENES_USER  := "user://scenes/"
const MUSIC_PATH   := "res://resources/music_catalog.json"
const INTERLUDES   := "res://resources/scenes/vol5_interludes.json"

var _cache:     Dictionary = {}
var _vol_index: Dictionary = {}
var _music:     Array      = []
var _interludes: Dictionary = {}      # the plan (INTERLUDES)
var _lock_flags: Dictionary = {}      # every flag an interlude waits for


func _ready() -> void:
	_load_index()
	_load_music_catalog()
	_load_interludes()


# ── Scene API ─────────────────────────────────────────────────────────────────

func get_scene(scene_id: String) -> Dictionary:
	if _cache.has(scene_id):
		return _cache[scene_id]
	for vol_key: String in _vol_index:
		var list: Array = _vol_index[vol_key]
		if scene_id in list:
			return _load_scene_file(vol_key, scene_id)
	# (2026-12-25) A scene taken out of play ("retired": true, on disk but not
	# in index.json) still opens: a save made inside it points here.
	var vk: String = scene_id.get_slice("_", 0).trim_prefix("vol")
	if _vol_index.has(vk) and FileAccess.file_exists(SCENES_BASE + "vol" + vk + "/" + scene_id + ".json"):
		return _load_scene_file(vk, scene_id)
	push_warning("SceneDataDB: scene not found: " + scene_id)
	return {}


func get_volume_scenes(vol_num: int) -> Array:
	var key := str(vol_num)
	if not _vol_index.has(key):
		return []
	var out: Array = []
	for scene_id: String in _vol_index[key]:
		var s := get_scene(scene_id)
		if not s.is_empty():
			out.append(s)
	return out


func get_volume_chapters(vol_num: int) -> Array:
	# One entry per unique chapter number, in index.json order.
	# Prefers type="chapter" over type="interlude" so that proper chapter
	# entry points are shown even when interlude subscenes appear first.
	var key := str(vol_num)
	if not _vol_index.has(key):
		return []
	var first_any:     Dictionary = {}
	var first_chapter: Dictionary = {}
	var ch_order:      Array      = []
	for scene_id: String in _vol_index[key]:
		var s := get_scene(scene_id)
		if s.is_empty():
			continue
		var ch_val = s.get("chapter")
		if ch_val == null:
			continue
		var ch_key: String = str(ch_val)
		if not first_any.has(ch_key):
			first_any[ch_key] = s
			ch_order.append(ch_key)
		if s.get("type", "") == "chapter" and not first_chapter.has(ch_key):
			first_chapter[ch_key] = s
	var chapters: Array = []
	for ch_key in ch_order:
		chapters.append(first_chapter.get(ch_key, first_any[ch_key]))
	return chapters


func get_first_scene(vol_num: int) -> Dictionary:
	var chapters := get_volume_chapters(vol_num)
	if chapters.is_empty():
		return {}
	return chapters[0]


# ── Interludes between two volumes (2026-12-25) ───────────────────────────────
# Andy: "the major arcana prologue should be broken into multiple interludes
# between vol 4 and 5." Their scenes sit at the head of volume 5's list, each
# interlude a chapter of its own ("Interlude 3"), and carry "between": [4, 5].
# resources/scenes/vol5_interludes.json is the plan, tools/arcana_interludes.py
# writes it into the scenes.

func is_between_volumes(scene: Dictionary) -> bool:
	return scene.get("between") is Array


## Where a volume itself begins: its first scene that is not an interlude
## before it. Its opening credits play here.
func get_opening_scene_id(vol_num: int) -> String:
	for sid: String in _vol_index.get(str(vol_num), []):
		if not is_between_volumes(get_scene(sid)):
			return sid
	return ""


# LOCKS (2026-12-25). Andy: "only the Liar King is unlocked from the beginning.
# The others are unlocked from meeting certain conditions in reading vol 1-4."
# and "For the sake of development, all unlocked for now." (all_open in the plan).
# What was read outlives the save it was read in: a volume begun from the menu
# starts with no flags. So the flags an interlude waits for are also kept beside
# the unlocks ("read:<flag>"), and saves made before this are read once at boot.

func note_read(flag: String) -> void:
	if _lock_flags.has(flag):
		SaveSystem.mark_unlocked("read:" + flag)


func is_scene_open(scene: Dictionary) -> bool:
	if not is_between_volumes(scene) or bool(_interludes.get("all_open", true)):
		return true
	var n: int = str(scene.get("chapter", "")).trim_prefix("Interlude ").to_int()
	var list: Array = _interludes.get("interludes", [])
	if n < 1 or n > list.size():
		return true
	var ways: Array = (list[n - 1] as Dictionary).get("unlock", [])
	for way_v: Variant in ways:
		var met: bool = true
		for flag_v: Variant in (way_v as Array):
			met = met and SaveSystem.is_unlocked("read:" + String(flag_v))
		if met:
			return true
	return ways.is_empty()


## Where the story goes when it is about to enter `next`: a locked interlude is
## passed over for the next open one, or the volume's own first page. A reader
## already inside it (a save from before) stays.
func pass_locked(next: String, from: Dictionary) -> String:
	var sc: Dictionary = get_scene(next)
	if is_scene_open(sc) or str(sc.get("chapter", "")) == str(from.get("chapter", "")):
		return next
	var list: Array = _vol_index.get(str(int(sc.get("vol", 0))), [])
	for i in range(maxi(list.find(next), 0), list.size()):
		if is_scene_open(get_scene(String(list[i]))):
			return String(list[i])
	return next


func _load_interludes() -> void:
	var parsed: Variant = JSON.parse_string(_read_file(INTERLUDES))
	if not parsed is Dictionary:
		return
	_interludes = parsed as Dictionary
	for g_v: Variant in _interludes.get("interludes", []):
		for way_v: Variant in (g_v as Dictionary).get("unlock", []):
			for flag_v: Variant in (way_v as Array):
				_lock_flags[String(flag_v)] = true
	_note_old_saves.call_deferred()       # SaveSystem loads after this node


func _note_old_saves() -> void:
	for save_v: Variant in SaveSystem.list_saves():
		var flags_v: Variant = (save_v as Dictionary).get("flags", {})
		if flags_v is Dictionary:
			for k: Variant in (flags_v as Dictionary):
				if bool((flags_v as Dictionary)[k]):
					note_read(String(k))


## How a chapter is named on a title page, in the HUD and in the menu:
## "CHAPTER 3", "Ch 3" — but an interlude is only "Interlude 3".
func chapter_label(chapter_v: Variant, word: String) -> String:
	var ch: String = str(chapter_v).strip_edges()
	if chapter_v is float and float(chapter_v) == floorf(float(chapter_v)):
		ch = str(int(chapter_v))
	if ch == "" or ch.begins_with("Interlude"):
		return ch
	return word + " " + ch


func get_next_scene_id(scene_id: String) -> String:
	# The book in reading order (2026-10-17, the user: "vol 1-4 visual novel
	# UIs need to be brought up to 5-7 standard"): vols 1-4 used to stop at
	# their last scene and drop to the menu; now every volume runs into the
	# next, as 5 -> 6 -> 7 always did.
	# (2026-12-23) SCUMM and Por Puesto follow on, draft 1 of their text.
	var flow_vols: Array[String] = ["1", "2", "3", "4", "5", "6", "7", "8", "9"]
	for vi in range(flow_vols.size()):
		var vk: String = flow_vols[vi]
		if not _vol_index.has(vk):
			continue
		var list: Array = _vol_index[vk]
		var idx: int = list.find(scene_id)
		if idx < 0:
			continue
		if idx < list.size() - 1:
			return list[idx + 1]
		if vi + 1 < flow_vols.size():
			var nk: String = flow_vols[vi + 1]
			if _vol_index.has(nk) and not _vol_index[nk].is_empty():
				return _vol_index[nk][0]
		return ""
	return ""


func get_all_volumes() -> Array:
	var vols: Array = []
	for key: String in _vol_index:
		vols.append(int(key))
	vols.sort()
	return vols


func get_all_cg_ids() -> Array:
	var cgs: Array = []
	for vol_key: String in _vol_index:
		for scene_id: String in _vol_index[vol_key]:
			var scene := get_scene(scene_id)
			for node: Dictionary in scene.get("nodes", []):
				if node.get("t", "") == "cg":
					var src: String = node.get("src", "")
					if src != "" and src not in cgs:
						cgs.append(src)
	return cgs


# ── Save override (scene editor writes here) ──────────────────────────────────

func save_scene_override(scene_id: String, data: Dictionary) -> bool:
	var vol_key := str(int(data.get("vol", 1)))
	var dir_path := SCENES_USER + "vol" + vol_key + "/"
	DirAccess.make_dir_recursive_absolute(dir_path)
	var path := dir_path + scene_id + ".json"
	var f := FileAccess.open(path, FileAccess.WRITE)
	if not f:
		push_error("SceneDataDB: cannot write override: " + path)
		return false
	f.store_string(JSON.stringify(data, "\t"))
	f.close()
	_cache[scene_id] = data
	return true


func export_scene_to_project(scene_id: String, data: Dictionary) -> bool:
	var vol_key := str(int(data.get("vol", 1)))
	var res_dir := "res://resources/scenes/vol" + vol_key + "/"
	var res_path := res_dir + scene_id + ".json"
	var abs_path := ProjectSettings.globalize_path(res_path)
	var abs_dir  := ProjectSettings.globalize_path(res_dir)
	DirAccess.make_dir_recursive_absolute(abs_dir)
	var f := FileAccess.open(abs_path, FileAccess.WRITE)
	if not f:
		push_error("SceneDataDB: cannot export to project: " + abs_path)
		return false
	f.store_string(JSON.stringify(data, "\t"))
	f.close()
	_cache[scene_id] = data
	return true


# ── Music API ─────────────────────────────────────────────────────────────────

func get_music_catalog() -> Array:
	return _music


func get_music_entry(src: String) -> Dictionary:
	for entry: Dictionary in _music:
		if entry.get("src", "") == src:
			return entry
	return {}


# ── Internal ──────────────────────────────────────────────────────────────────

func _load_index() -> void:
	var path := SCENES_BASE + "index.json"
	var text := _read_file(path)
	if text == "":
		push_warning("SceneDataDB: index.json not found — run tools/import_scenes.py first")
		return
	var parsed = JSON.parse_string(text)
	if parsed is Dictionary:
		_vol_index = parsed as Dictionary
	else:
		push_error("SceneDataDB: failed to parse index.json")


func _load_scene_file(vol_key: String, scene_id: String) -> Dictionary:
	var user_path := SCENES_USER + "vol" + vol_key + "/" + scene_id + ".json"
	var res_path  := SCENES_BASE + "vol" + vol_key + "/" + scene_id + ".json"
	var path := user_path if FileAccess.file_exists(user_path) else res_path
	var text := _read_file(path)
	if text == "":
		push_warning("SceneDataDB: scene file missing: " + res_path)
		return {}
	var parsed = JSON.parse_string(text)
	if parsed is Dictionary:
		var d: Dictionary = parsed as Dictionary
		_cache[scene_id] = d
		return d
	push_error("SceneDataDB: JSON parse error: " + path)
	return {}


func _load_music_catalog() -> void:
	var text := _read_file(MUSIC_PATH)
	if text == "":
		return
	var parsed = JSON.parse_string(text)
	if parsed is Array:
		_music = parsed as Array


func _read_file(path: String) -> String:
	var f := FileAccess.open(path, FileAccess.READ)
	if not f:
		return ""
	var text := f.get_as_text()
	f.close()
	return text
