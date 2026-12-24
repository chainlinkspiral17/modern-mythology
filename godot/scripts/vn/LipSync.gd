extends RefCounted
# LipSync.gd — draft 2 (2026-12-23)
# ════════════════════════════════════════════════════════════════
# Which shape a mouth makes at a moment of a recorded line. The tracks
# are resources/lipsync/<scene>.json, written by tools/voice/lipsync.py
# from the recordings; the shapes are the v_* morphs a wrapped hero
# carries (tools/figure/wrap_hero.py). Preload it, no class_name.
#
#   LipSync.track("assets/audio/voice/<scene>/<NNN>.mp3") -> Dictionary
#   LipSync.sample(track, seconds) -> {"v_aa": 0.7, …}
# ════════════════════════════════════════════════════════════════

const ROOT := "res://resources/lipsync/"
static var _scenes: Dictionary = {}


static func track(src: String) -> Dictionary:
	var scene := src.get_base_dir().get_file()
	if not _scenes.has(scene):
		var d: Variant = null
		if FileAccess.file_exists(ROOT + scene + ".json"):
			d = JSON.parse_string(FileAccess.get_file_as_string(ROOT + scene + ".json"))
		_scenes[scene] = d if d is Dictionary else {}
	return (_scenes[scene] as Dictionary).get(src.get_file().get_basename(), {})


static func sample(tr: Dictionary, t: float) -> Dictionary:
	var out: Dictionary = {}
	if t < 0.0 or t > float(tr.get("len", 0.0)):
		return out
	var f: float = t * float(tr.get("fps", 30))
	var i := int(f)
	var curves: Dictionary = tr.get("curves", {})
	for k: String in curves:
		var c: Array = curves[k]
		if i + 1 < c.size():
			out[k] = lerpf(float(c[i]), float(c[i + 1]), f - i) * 0.01
	return out
