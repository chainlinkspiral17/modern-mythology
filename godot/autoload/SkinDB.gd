extends Node
## SkinDB — per-volume visual themes. Autoloaded as "SkinDB".

# ── Volume → skin name ────────────────────────────────────────────────────────
const VOL_TO_SKIN: Dictionary = {
	1: "literary", 2: "literary",
	3: "signal",
	4: "zine",
	5: "arcana",
	6: "suburban",
	7: "pastoral",
	8: "scumm",
	9: "caliente",
}

# ── Font paths ────────────────────────────────────────────────────────────────
const F_CINZEL    := "res://resources/fonts/Cinzel-Regular.ttf"
const F_IMFELL_I  := "res://resources/fonts/IMFellEnglish-Italic.ttf"
const F_IMFELL_R  := "res://resources/fonts/IMFellEnglish-Regular.ttf"
const F_SPACEMONO := "res://resources/fonts/SpaceMono-Regular.ttf"
const F_BEBAS     := "res://resources/fonts/BebasNeue-Regular.ttf"
const F_ELITE     := "res://resources/fonts/SpecialElite-Regular.ttf"
const F_COURIER   := "res://resources/fonts/CourierPrime-Regular.ttf"
const F_ANONPRO   := "res://resources/fonts/AnonymousPro-Regular.ttf"
const F_RAJDHANI  := "res://resources/fonts/Rajdhani-Medium.ttf"
# ── THE READING FACES (2026-10-11, pass 82). User: "clean, elegant ereader
# type fonts for the visual novel. I don't like the courier like
# presentation in Planned Community." Literata (Google Play Books' face,
# OFL, variable opsz 7-72) carries every non-diegetic running text; Inter
# is the UI sans of the suburban (vol 6) chrome. Space Mono stays only
# where the screen is diegetic (signal = a terminal) and Special Elite
# where the paper is (zine). Cinzel / IM Fell remain the BOOK chrome —
# plates, kickers, speaker caps — never the body again.
const F_LITERATA   := "res://resources/fonts/Literata-Variable.ttf"
const F_LITERATA_I := "res://resources/fonts/Literata-Italic-Variable.ttf"
const F_INTER      := "res://resources/fonts/Inter-Variable.ttf"

# Dialogue box variants
const DLG_STANDARD := "standard"
const DLG_PAPER    := "paper"
const DLG_TERMINAL := "terminal"

var skins: Dictionary = {}

# (pass 85) variable-font instances, cached: Literata and Inter carry a
# wght axis, so a bold or a semibold is a FontVariation on the one file,
# not a second file. Non-variable faces come back as themselves.
var _font_cache: Dictionary = {}


func weighted(path: String, wght: float = 600.0) -> Font:
	var key: String = "%s@%d" % [path, int(wght)]
	if _font_cache.has(key):
		return _font_cache[key]
	var base: Font = load(path) as Font
	if base == null:
		return null
	var fv := FontVariation.new()
	fv.base_font = base
	fv.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): wght}
	_font_cache[key] = fv
	return fv


## The italic companion of a reading face, or "" when the face has none.
func italic_of(path: String) -> String:
	if path == F_LITERATA:
		return F_LITERATA_I
	return ""


func _ready() -> void:
	_build()


func get_for_vol(vol: int) -> Dictionary:
	var name: String = VOL_TO_SKIN.get(vol, "literary")
	return skins.get(name, skins["literary"])


# ── Gradient texture helper ───────────────────────────────────────────────────

func make_rule_tex(stops: Array, width: int = 1280) -> GradientTexture2D:
	var g := Gradient.new()
	var offsets := PackedFloat32Array()
	var colors  := PackedColorArray()
	for s in stops:
		offsets.append(s[0])
		colors.append(s[1])
	g.offsets = offsets
	g.colors  = colors
	var t := GradientTexture2D.new()
	t.gradient = g
	t.width  = width
	t.height = 1
	return t


# ── Skin definitions ──────────────────────────────────────────────────────────

func _build() -> void:

	skins["literary"] = {
		"variant":    DLG_STANDARD,
		"scene_bg":   Color(0.051, 0.043, 0.035),
		"dlg_bg":     Color(0.039, 0.031, 0.020, 0.97),
		"dlg_border": Color(0.706, 0.549, 0.235, 0.35),
		"dlg_min_h":  210.0,
		"dlg_pad":    [28.0, 44.0, 24.0, 44.0],  # top right bottom left
		"rule": [
			[0.00, Color(0.706, 0.549, 0.235, 0.0)],
			[0.05, Color(0.706, 0.549, 0.235, 0.35)],
			[0.40, Color(0.706, 0.549, 0.235, 0.6)],
			[0.50, Color(0.863, 0.769, 0.314, 0.8)],
			[0.60, Color(0.706, 0.549, 0.235, 0.6)],
			[0.95, Color(0.706, 0.549, 0.235, 0.35)],
			[1.00, Color(0.706, 0.549, 0.235, 0.0)],
		],
		"spk_font":   F_CINZEL, "spk_size": 11,
		"spk_color":  Color(0.784, 0.659, 0.290),
		"txt_font":   F_LITERATA, "txt_size": 18,
		"txt_color":  Color(0.831, 0.788, 0.690),
		"ch_font":    F_LITERATA, "ch_size": 22,
		"ch_color":   Color(0.722, 0.659, 0.533),
		"ch_border":  Color(0.706, 0.549, 0.235, 0.2),
		"ch_bg":      Color(0.706, 0.549, 0.235, 0.05),
		"ch_hborder": Color(0.706, 0.549, 0.235, 0.5),
		"ch_hbg":     Color(0.706, 0.549, 0.235, 0.1),
		"ch_hcolor":  Color(0.831, 0.788, 0.690),
		"cursor_col": Color(0.784, 0.659, 0.290),
		"hud_font":   F_CINZEL,
		"hud_color":  Color(0.784, 0.659, 0.290, 0.75),
		"hud_bg":     Color(0.051, 0.043, 0.035, 0.88),
		"hud_border": Color(0.706, 0.549, 0.235, 0.35),
		"ov_bg":      Color(0.024, 0.016, 0.008, 0.97),
		"ov_border":  Color(0.706, 0.549, 0.235, 0.2),
		"ov_txt":     Color(0.831, 0.788, 0.690),
		"scanlines":  false, "halftone": false,
	}

	skins["signal"] = {
		"variant":    DLG_TERMINAL,
		"scene_bg":   Color(0.024, 0.031, 0.063),
		"dlg_bg":     Color(0.024, 0.031, 0.063, 0.97),
		"dlg_border": Color(0.0, 0.706, 1.0, 0.25),
		"dlg_min_h":  220.0,
		"dlg_pad":    [20.0, 40.0, 20.0, 40.0],
		"rule": [
			[0.00, Color(0.0, 0.706, 1.0, 0.0)],
			[0.05, Color(0.0, 0.706, 1.0, 0.3)],
			[0.50, Color(0.0, 0.706, 1.0, 0.5)],
			[0.75, Color(0.392, 0.314, 1.0, 0.3)],
			[1.00, Color(0.392, 0.314, 1.0, 0.0)],
		],
		"spk_font":   F_SPACEMONO, "spk_size": 11,
		"spk_color":  Color(0.0, 0.784, 1.0, 0.85),
		"txt_font":   F_SPACEMONO, "txt_size": 13,
		"txt_color":  Color(0.784, 0.843, 0.941, 0.85),
		"ch_font":    F_SPACEMONO, "ch_size":  12,
		"ch_color":   Color(0.0, 0.706, 1.0, 0.7),
		"ch_border":  Color(0.0, 0.706, 1.0, 0.12),
		"ch_bg":      Color(0.0, 0.706, 1.0, 0.04),
		"ch_hborder": Color(0.0, 0.706, 1.0, 0.35),
		"ch_hbg":     Color(0.0, 0.706, 1.0, 0.08),
		"ch_hcolor":  Color(0.784, 0.843, 0.941),
		"cursor_col": Color(0.0, 0.784, 1.0),
		"hud_font":   F_SPACEMONO,
		"hud_color":  Color(0.0, 0.784, 1.0, 0.7),
		"hud_bg":     Color(0.024, 0.031, 0.063, 0.9),
		"hud_border": Color(0.0, 0.706, 1.0, 0.25),
		"ov_bg":      Color(0.008, 0.012, 0.031, 0.97),
		"ov_border":  Color(0.0, 0.706, 1.0, 0.2),
		"ov_txt":     Color(0.784, 0.843, 0.941),
		"scanlines":  true, "halftone": false,
	}

	skins["zine"] = {
		"variant":    DLG_PAPER,
		"scene_bg":   Color(0.039, 0.039, 0.039),
		"dlg_bg":     Color(0.941, 0.922, 0.878),
		"dlg_border": Color(0.0, 0.0, 0.0, 0.08),
		"dlg_min_h":  240.0,
		"dlg_pad":    [24.0, 36.0, 24.0, 36.0],
		"rule": [],  # no rule for paper variant
		"spk_font":   F_BEBAS, "spk_size": 28,
		"spk_color":  Color(0.039, 0.039, 0.039),
		"txt_font":   F_ELITE, "txt_size": 15,
		"txt_color":  Color(0.102, 0.102, 0.102),
		"ch_font":    F_ELITE,  "ch_size":  14,
		"ch_color":   Color(0.941, 0.922, 0.878),
		"ch_border":  Color(0.039, 0.039, 0.039, 0.0),
		"ch_bg":      Color(0.039, 0.039, 0.039),
		"ch_hborder": Color(1.0, 0.176, 0.0, 0.0),
		"ch_hbg":     Color(1.0, 0.176, 0.0),
		"ch_hcolor":  Color(0.941, 0.922, 0.878),
		"cursor_col": Color(0.039, 0.039, 0.039),
		"hud_font":   F_BEBAS,
		"hud_color":  Color(0.941, 0.922, 0.878, 0.8),
		"hud_bg":     Color(0.039, 0.039, 0.039, 0.92),
		"hud_border": Color(0.941, 0.922, 0.878, 0.2),
		"ov_bg":      Color(0.039, 0.039, 0.039, 0.97),
		"ov_border":  Color(0.941, 0.922, 0.878, 0.2),
		"ov_txt":     Color(0.941, 0.922, 0.878),
		"scanlines":  false, "halftone": true,
		"tape_color": Color(1.0, 0.863, 0.392, 0.5),
	}

	skins["arcana"] = {
		"variant":    DLG_STANDARD,
		"scene_bg":   Color(0.039, 0.016, 0.055),
		"dlg_bg":     Color(0.031, 0.016, 0.055, 0.97),
		"dlg_border": Color(0.627, 0.392, 0.863, 0.35),
		"dlg_min_h":  210.0,
		"dlg_pad":    [28.0, 44.0, 24.0, 44.0],
		"rule": [
			[0.00, Color(0.627, 0.392, 0.863, 0.0)],
			[0.05, Color(0.627, 0.392, 0.863, 0.35)],
			[0.40, Color(0.627, 0.392, 0.863, 0.6)],
			[0.50, Color(0.863, 0.706, 0.314, 0.8)],
			[0.60, Color(0.627, 0.392, 0.863, 0.6)],
			[0.95, Color(0.627, 0.392, 0.863, 0.35)],
			[1.00, Color(0.627, 0.392, 0.863, 0.0)],
		],
		"spk_font":   F_CINZEL, "spk_size": 11,
		"spk_color":  Color(0.784, 0.643, 0.910),
		"txt_font":   F_LITERATA, "txt_size": 18,
		"txt_color":  Color(0.831, 0.784, 0.910),
		"ch_font":    F_LITERATA, "ch_size": 22,
		"ch_color":   Color(0.706, 0.588, 0.831),
		"ch_border":  Color(0.627, 0.392, 0.863, 0.2),
		"ch_bg":      Color(0.627, 0.392, 0.863, 0.05),
		"ch_hborder": Color(0.627, 0.392, 0.863, 0.5),
		"ch_hbg":     Color(0.627, 0.392, 0.863, 0.12),
		"ch_hcolor":  Color(0.831, 0.784, 0.910),
		"cursor_col": Color(0.784, 0.643, 0.910),
		"hud_font":   F_CINZEL,
		"hud_color":  Color(0.784, 0.643, 0.910, 0.75),
		"hud_bg":     Color(0.039, 0.016, 0.055, 0.88),
		"hud_border": Color(0.627, 0.392, 0.863, 0.35),
		"ov_bg":      Color(0.020, 0.008, 0.031, 0.97),
		"ov_border":  Color(0.627, 0.392, 0.863, 0.2),
		"ov_txt":     Color(0.831, 0.784, 0.910),
		"scanlines":  false, "halftone": false,
	}

	skins["suburban"] = {
		"variant":    DLG_STANDARD,
		"scene_bg":   Color(0.847, 0.827, 0.808),
		"dlg_bg":     Color(0.988, 0.980, 0.973, 0.98),
		"dlg_border": Color(0.0, 0.0, 0.0, 0.1),
		"dlg_min_h":  200.0,
		"dlg_pad":    [24.0, 40.0, 20.0, 40.0],
		"rule": [],  # no rule for suburban
		"spk_font":   F_INTER, "spk_size": 14,
		"spk_color":  Color(0.165, 0.141, 0.125),
		"txt_font":   F_LITERATA, "txt_size": 18,
		"txt_color":  Color(0.227, 0.204, 0.188),
		"ch_font":    F_LITERATA, "ch_size": 22,
		"ch_color":   Color(0.361, 0.325, 0.298),
		"ch_border":  Color(0.0, 0.0, 0.0, 0.12),
		"ch_bg":      Color(0.0, 0.0, 0.0, 0.03),
		"ch_hborder": Color(0.0, 0.0, 0.0, 0.3),
		"ch_hbg":     Color(0.0, 0.0, 0.0, 0.07),
		"ch_hcolor":  Color(0.165, 0.141, 0.125),
		"cursor_col": Color(0.784, 0.353, 0.227),
		"hud_font":   F_INTER,
		"hud_color":  Color(0.165, 0.141, 0.125, 0.75),
		"hud_bg":     Color(0.847, 0.827, 0.808, 0.9),
		"hud_border": Color(0.0, 0.0, 0.0, 0.15),
		"ov_bg":      Color(0.847, 0.827, 0.808, 0.97),
		"ov_border":  Color(0.0, 0.0, 0.0, 0.1),
		"ov_txt":     Color(0.165, 0.141, 0.125),
		"scanlines":  false, "halftone": false,
	}

	skins["pastoral"] = {
		"variant":    DLG_STANDARD,
		"scene_bg":   Color(0.055, 0.078, 0.031),
		"dlg_bg":     Color(0.031, 0.047, 0.016, 0.98),
		"dlg_border": Color(0.471, 0.627, 0.235, 0.3),
		"dlg_min_h":  280.0,
		"dlg_pad":    [32.0, 60.0, 28.0, 60.0],
		"rule": [
			[0.00, Color(0.471, 0.627, 0.235, 0.0)],
			[0.05, Color(0.471, 0.627, 0.235, 0.3)],
			[0.40, Color(0.471, 0.627, 0.235, 0.5)],
			[0.50, Color(0.706, 0.627, 0.235, 0.7)],
			[0.60, Color(0.471, 0.627, 0.235, 0.5)],
			[0.95, Color(0.471, 0.627, 0.235, 0.3)],
			[1.00, Color(0.471, 0.627, 0.235, 0.0)],
		],
		"spk_font":   F_CINZEL, "spk_size": 10,
		"spk_color":  Color(0.659, 0.784, 0.392),
		"txt_font":   F_LITERATA, "txt_size": 20,
		"txt_color":  Color(0.831, 0.878, 0.722),
		"ch_font":    F_LITERATA, "ch_size": 22,
		"ch_color":   Color(0.549, 0.659, 0.345),
		"ch_border":  Color(0.471, 0.627, 0.235, 0.2),
		"ch_bg":      Color(0.471, 0.627, 0.235, 0.05),
		"ch_hborder": Color(0.471, 0.627, 0.235, 0.5),
		"ch_hbg":     Color(0.471, 0.627, 0.235, 0.1),
		"ch_hcolor":  Color(0.831, 0.878, 0.722),
		"cursor_col": Color(0.659, 0.784, 0.392),
		"hud_font":   F_CINZEL,
		"hud_color":  Color(0.659, 0.784, 0.392, 0.75),
		"hud_bg":     Color(0.055, 0.078, 0.031, 0.88),
		"hud_border": Color(0.471, 0.627, 0.235, 0.3),
		"ov_bg":      Color(0.016, 0.024, 0.008, 0.97),
		"ov_border":  Color(0.471, 0.627, 0.235, 0.2),
		"ov_txt":     Color(0.831, 0.878, 0.722),
		"scanlines":  false, "halftone": false,
	}

	# (2026-12-23, draft 1) Andy: "scumm's visual novel look is 256 color
	# lucasarts/sierra graphic adventure video game from the 1990s." The
	# box is the adventure game's text window: VGA navy, a light double
	# rule, VGA yellow nameplates, a cyan cursor. Body stays Literata (the
	# reading face — 195,000 words); a pixel face for the plates and HUD is
	# a draft-2 decision (lore/_VOL8_SCUMM.md).
	skins["scumm"] = {
		"variant":    DLG_STANDARD,
		"scene_bg":   Color(0.0, 0.0, 0.0),
		"dlg_bg":     Color(0.0, 0.0, 0.333, 0.96),
		"dlg_border": Color(0.659, 0.659, 0.659, 0.85),
		"dlg_min_h":  230.0,
		"dlg_pad":    [26.0, 44.0, 22.0, 44.0],
		"rule": [
			[0.00, Color(0.333, 0.988, 0.988, 0.0)],
			[0.05, Color(0.333, 0.988, 0.988, 0.6)],
			[0.95, Color(0.333, 0.988, 0.988, 0.6)],
			[1.00, Color(0.333, 0.988, 0.988, 0.0)],
		],
		"spk_font":   F_SPACEMONO, "spk_size": 14,
		"spk_color":  Color(0.988, 0.988, 0.333),
		"txt_font":   F_LITERATA, "txt_size": 20,
		"txt_color":  Color(0.988, 0.988, 0.988),
		"ch_font":    F_SPACEMONO, "ch_size": 18,
		"ch_color":   Color(0.333, 0.988, 0.988),
		"ch_border":  Color(0.659, 0.659, 0.659, 0.5),
		"ch_bg":      Color(0.0, 0.0, 0.333, 0.6),
		"ch_hborder": Color(0.988, 0.988, 0.333, 0.8),
		"ch_hbg":     Color(0.0, 0.0, 0.659, 0.7),
		"ch_hcolor":  Color(0.988, 0.988, 0.988),
		"cursor_col": Color(0.333, 0.988, 0.988),
		"hud_font":   F_SPACEMONO,
		"hud_color":  Color(0.988, 0.988, 0.333, 0.85),
		"hud_bg":     Color(0.0, 0.0, 0.333, 0.88),
		"hud_border": Color(0.659, 0.659, 0.659, 0.6),
		"ov_bg":      Color(0.0, 0.0, 0.2, 0.97),
		"ov_border":  Color(0.659, 0.659, 0.659, 0.5),
		"ov_txt":     Color(0.988, 0.988, 0.988),
		"scanlines":  false, "halftone": false,
	}

	# (2026-12-23, draft 1) Andy: "por puesto is modern south american
	# magickal realism." A warm night: coffee-dark box, a marigold rule
	# running into bougainvillea, cream type, marigold plates. Modern —
	# no period filter (the no-retro rule holds for this volume).
	skins["caliente"] = {
		"variant":    DLG_STANDARD,
		"scene_bg":   Color(0.090, 0.051, 0.031),
		"dlg_bg":     Color(0.071, 0.039, 0.024, 0.97),
		"dlg_border": Color(0.910, 0.620, 0.180, 0.35),
		"dlg_min_h":  260.0,
		"dlg_pad":    [30.0, 56.0, 26.0, 56.0],
		"rule": [
			[0.00, Color(0.910, 0.620, 0.180, 0.0)],
			[0.10, Color(0.910, 0.620, 0.180, 0.5)],
			[0.50, Color(0.859, 0.247, 0.447, 0.7)],
			[0.90, Color(0.910, 0.620, 0.180, 0.5)],
			[1.00, Color(0.910, 0.620, 0.180, 0.0)],
		],
		"spk_font":   F_CINZEL, "spk_size": 12,
		"spk_color":  Color(0.949, 0.690, 0.247),
		"txt_font":   F_LITERATA, "txt_size": 20,
		"txt_color":  Color(0.961, 0.902, 0.800),
		"ch_font":    F_LITERATA, "ch_size": 22,
		"ch_color":   Color(0.949, 0.690, 0.247),
		"ch_border":  Color(0.910, 0.620, 0.180, 0.25),
		"ch_bg":      Color(0.910, 0.620, 0.180, 0.05),
		"ch_hborder": Color(0.859, 0.247, 0.447, 0.6),
		"ch_hbg":     Color(0.859, 0.247, 0.447, 0.12),
		"ch_hcolor":  Color(0.961, 0.902, 0.800),
		"cursor_col": Color(0.859, 0.247, 0.447),
		"hud_font":   F_CINZEL,
		"hud_color":  Color(0.949, 0.690, 0.247, 0.8),
		"hud_bg":     Color(0.090, 0.051, 0.031, 0.88),
		"hud_border": Color(0.910, 0.620, 0.180, 0.3),
		"ov_bg":      Color(0.051, 0.027, 0.016, 0.97),
		"ov_border":  Color(0.910, 0.620, 0.180, 0.2),
		"ov_txt":     Color(0.961, 0.902, 0.800),
		"scanlines":  false, "halftone": false,
	}
