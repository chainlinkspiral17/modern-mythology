extends RefCounted
## Deck — the twenty-two cards of the tarot gauntlet, in one place (draft 1, 2027-01-01).
##
## Andy, 2027-01-01: "Collecting tarot cards across the gauntlet, one in each game, will unlock another game, based on tarot card games …
## for each of the cards." · "these will also use the same settings for the game, played on tables" · "we will have to craft a full deck
## based on major arcana that will be used across all the tarot gauntlet games".
##
## So every game asks here what a card looks like and whether it has been collected, and nobody draws one of their own. Today a face is the
## title card the gauntlet has always had (resources/games/gauntlet_cards/NAME.json). When the real deck is painted, its pictures go to
## assets/tarot/deck/NAME.png on the machine that plays (11 by 17, any size), and every card in every game is the new one at once.
## A painted card back goes there too, as back.png.

const ORDER: Array[String] = ["fool", "magician", "priestess", "empress", "emperor", "hierophant", "lovers", "chariot", "strength", "hermit", "wheel_of_fortune",
	"justice", "hanged_man", "death", "temperance", "devil", "tower", "star", "moon", "sun", "judgement", "world"]
const NUMERALS: Array[String] = ["0", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX", "XXI"]
const NAMES := {"fool": "The Fool", "magician": "The Magician", "priestess": "The High Priestess", "empress": "The Empress", "emperor": "The Emperor",
	"hierophant": "The Hierophant", "lovers": "The Lovers", "chariot": "The Chariot", "strength": "Strength", "hermit": "The Hermit",
	"wheel_of_fortune": "Wheel of Fortune", "justice": "Justice", "hanged_man": "The Hanged Man", "death": "Death", "temperance": "Temperance",
	"devil": "The Devil", "tower": "The Tower", "star": "The Star", "moon": "The Moon", "sun": "The Sun", "judgement": "Judgement", "world": "The World"}
const PAINTED := "res://assets/tarot/deck/"
const DRAWN := "res://resources/games/gauntlet_cards/"
const GAMES := "res://resources/games/"
const NIGHTS := "res://resources/games/gauntlet_room/nights.json"
const SIZE := Vector2i(880, 1360)

static var _faces := {}


static func number(id: String) -> String:
	return NUMERALS[ORDER.find(id)] if id in ORDER else ""


static func title(id: String) -> String:
	return String(NAMES.get(id, id.capitalize()))


## the card's picture; `held` false is the same card before it is yours: its edge and its number, and nothing on it
static func face(id: String, held := true) -> Texture2D:
	var key := id + ("" if held else "?")
	if _faces.has(key):
		return _faces[key]
	var im := _painted(id if held else "back")
	if im == null:
		var hero := HeroImage.new()
		if not hero.load_from(DRAWN + id + ".json"):
			return null
		im = hero.texture().get_image()
		im.convert(Image.FORMAT_RGBA8)
		if not held:
			_empty(im)
		im.resize(SIZE.x, SIZE.y, Image.INTERPOLATE_NEAREST)
	if im.is_compressed():
		im.decompress()
	im.generate_mipmaps()
	_faces[key] = ImageTexture.create_from_image(im)
	return _faces[key]


static func _painted(name: String) -> Image:
	var p := PAINTED + name + ".png"
	if ResourceLoader.exists(p):
		return (load(p) as Texture2D).get_image()
	return Image.load_from_file(ProjectSettings.globalize_path(p)) if FileAccess.file_exists(p) else null


static func _empty(im: Image) -> void:
	var ground := Color("1b1822")
	var ink := Color(0.80, 0.70, 0.52)
	var of := im.get_region(Rect2i(24, 17, 62, 11))          # its number, which is all there is to see: three times the size, in the middle
	for y in im.get_height():
		for x in im.get_width():
			var c := im.get_pixel(x, y)
			if x > 11 and x < 98 and y > 11 and y < 158:
				c = ground.lightened(0.07) if (x + y) % 12 == 0 or posmod(x - y, 12) == 0 else ground
			elif c.v > 0.2:
				c = ink * clampf(c.v * 0.72, 0.0, 0.62)
				c.a = 1.0
			im.set_pixel(x, y, c)
	var lo := 62
	var hi := 0
	for x in of.get_width():
		for y in of.get_height():
			if of.get_pixel(x, y).v > 0.6:
				lo = mini(lo, x)
				hi = maxi(hi, x)
	var big := mini(4, int(70.0 / (hi - lo + 1)))
	for x in range(lo, hi + 1):
		for y in of.get_height():
			if of.get_pixel(x, y).v > 0.6:
				im.fill_rect(Rect2i(55 - (hi - lo + 1) * big / 2 + (x - lo) * big, 85 - 5 * big + y * big, big, big), Color(ink, 1.0).darkened(0.12))


# ── what each card has ──

## the nights played from inside the room that this card has: [{id, title, when, level, guide}]
static func nights(id: String) -> Array:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(NIGHTS))
	return (d as Dictionary).get(id, []) if d is Dictionary else []


## the scenarios of the older gauntlet, the board with its dice: as each of them describes itself. `guest` is somebody else's evening in this card's place
static func older(id: String) -> Array:
	var out: Array = []
	for f: String in DirAccess.get_files_at(GAMES + id):
		if not (f.begins_with("setup_") or f.begins_with("cameo_")) or not f.ends_with(".json"):
			continue
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(GAMES + id + "/" + f))
		if d is Dictionary and not bool((d as Dictionary).get("hidden", false)):
			out.append({"arcana": id, "id": String(d.get("id", "")), "title": String(d.get("title", "")), "level": String(d.get("difficulty", "")),
				"location": String(d.get("location", "")), "hand": String(d.get("hand", "_placeholder")), "guest": f.begins_with("cameo_")})
	var rank := {"easy": 0, "medium": 1, "hard": 2}
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return [int(a["guest"]), int(rank.get(a["level"], 1)), a["title"]] < [int(b["guest"]), int(rank.get(b["level"], 1)), b["title"]])
	return out
