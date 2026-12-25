extends RefCounted
## TITLE PICTURES WITHOUT PALMS (2026-12-24). Andy: "pine trees in Texas ...
## not pine trees, palm" / "if we are just going to remove them from windows,
## it's not a big deal, or paste over the photos", and on having the game use
## the patched ones on this machine only: "Swap them".
##
## Hero Studio's ANGLES page makes the patched copies (tools/splat/patches/
## titles/titles.py) from the pictures in the checkout and puts them in DIR,
## which git ignores and SAVE sends to the Drive. The originals are never
## touched. A copy is used only for the very picture it was made from (its md5
## in made.json), so a picture made anew shows as it is, and with `on` false
## the old ones are back. No folder (another machine, an exported game) = the
## originals, and nothing else changes.

const DIR := "res://assets/concept/scenes/titles/"
const ASSETS := "res://assets/"


## the patched copy that stands in for the picture at `path`, or null
static func texture(path: String) -> Texture2D:
	if not path.begins_with(ASSETS) or not FileAccess.file_exists(DIR + "made.json"):
		return null
	var notes: Variant = JSON.parse_string(FileAccess.get_file_as_string(DIR + "made.json"))
	if not notes is Dictionary or not bool((notes as Dictionary).get("on", false)):
		return null
	var pics: Variant = (notes as Dictionary).get("pictures", {})
	if not pics is Dictionary:
		return null
	var note: Variant = (pics as Dictionary).get(path.trim_prefix(ASSETS))
	var copy: String = DIR + path.get_file()
	if not note is Dictionary or not FileAccess.file_exists(copy):
		return null
	if FileAccess.get_md5(path) != String((note as Dictionary).get("of", "")):
		return null
	var img := Image.load_from_file(ProjectSettings.globalize_path(copy))
	return ImageTexture.create_from_image(img) if img != null and not img.is_empty() else null
