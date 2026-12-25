extends Control
## Character portrait layer — left / center / right slots.
##
## Portrait source preference, per character:
##   1. ASCII composition at  res://resources/substrates/compositions/portrait_<char>.json
##      — visualizer + image-ref + image_frames flicker + border, all
##      pinned to explicit w/h that fit the canvas. AsciiComposition
##      scales the canvas down into the slot via _fit_canvas, so the
##      whole layered look survives at 240×360.
##   2. PNG texture at  res://assets/characters/<char>/<char>_<expr>.png
##   3. PNG texture at  res://assets/characters/<char>/<char>_neutral.png
##                      (tinted via modulate to imply expression)
##   4. Animated placeholder silhouette

const ASCII_COMPOSITION_SCRIPT := preload("res://scenes/game/AsciiComposition.gd")
# Preloaded by path (not the global class name) so this script never
# depends on class_name scan order on a fresh project open.
const BUST_PORTRAIT := preload("res://scripts/vn/VnBustPortrait.gd")
const PORTRAIT_COMP_ROOT := "res://resources/substrates/compositions/"

# 3D portrait pipeline — when a character has a textured GLB in
# assets/3d/characters/heroes/, render it into a SubViewport-backed
# Portrait3D scene instead of falling through to PNG / composition.
# Mapping is from CharLayer.char_key() output to the canonical GLB
# filename (see godot/tools/hero_uploader/index.html HEROES array
# for the authoritative roster). The map exists because some scene
# JSONs use short names ("frasier") while the GLBs use full canon
# filenames ("frasier_temple.glb").
const PORTRAIT_3D_SCENE := preload("res://scenes/vn/Portrait3D.tscn")
const PortraitDirector := preload("res://scripts/vn/PortraitDirector.gd")
# The existing 2D portraits (PNG busts, ASCII compositions, placeholders)
# are retired: false = only 3D heroes get a portrait slot.
const PORTRAITS_2D := false
var _special_2d: Dictionary = {}          # char key → res:// path of a special-occasion 2D image
var _no_portrait_logged: Dictionary = {}


## A scene's special occasion: this character shows this 2D image (a
## new piece made for the moment, never the retired assets).
func allow_special_2d(char_name: String, path: String) -> void:
	if path == "":
		_special_2d.erase(char_key(char_name))
	else:
		_special_2d[char_key(char_name)] = path
const PORTRAIT_3D_GLB_ROOT := "res://assets/3d/characters/heroes/"
## (2026-12-23) the heroes whose faces move and speak ("<hero>_live.glb",
## tools/figure/wrap_hero.py), where one exists. Off in the books; the
## gallery's Test Scenes turn it on for their own run.
static var live_faces := false
const LIVE_ONLY := {"sam": "sam_miller_live.glb", "dickens": "dickens_dean_live.glb", "dickens_dean": "dickens_dean_live.glb"}   # where the still hero is not on this disk

# Demons get their own GLB root + a SHARED Portrait3D scene with the
# digital-static shader pushed to strength=1 (via set_demon_mode).
# Canon: up to 8 demon slots; only `the_demon` is in ch1 (the man
# at the empty stool at DEVIL station). Add new entries as models
# arrive — keys must match the visitors.json id ("the_demon" etc.)
# so scene JSONs route correctly. Implicit `<key>.glb` lookup also
# works, so a model named `the_demon.glb` would resolve without an
# explicit entry here.
const PORTRAIT_3D_DEMON_ROOT := "res://assets/3d/characters/demons/"
const PORTRAIT_3D_DEMON_KEY_TO_GLB := {
	# ch1 — the only demon for The Magician's first scenarios (the
	# game branch had parked this while demons/ held only a README;
	# Hero Studio builds the GLBs now — ported 2026-09-30)
	"the_demon":         "the_demon.glb",
	# Remaining slots — generated via godot/tools/meshy_pipeline.py
	# (roster kind: demon). A missing file falls through to 2D, so
	# listing them is safe before the GLBs exist.
	"the_drifter":       "the_drifter.glb",
	"the_birdwatcher":   "the_birdwatcher.glb",
	"the_critic":        "the_critic.glb",
	"the_superfan":      "the_superfan.glb",
	"the_twins":         "the_twins.glb",
	"drunk_uncle":       "drunk_uncle.glb",
	"mackenzie_remote":  "mackenzie_remote.glb",
}

const PORTRAIT_3D_KEY_TO_GLB := {
	# 0 The Fool (GNM experiment shelved 2026-07-16 — the _gnm.glb
	# files stay on disk; repoint here to resume the experiment)
	"john":              "john_frank.glb",
	"john_frank":        "john_frank.glb",
	# I The Magician
	"frasier":           "frasier_temple.glb",
	"frasier_temple":    "frasier_temple.glb",
	# II The High Priestess
	"elicia":            "elicia_temple.glb",
	"elicia_temple":     "elicia_temple.glb",
	# III The Empress
	"nicola":            "nicola.glb",
	"nicola_greer":      "nicola.glb",
	# IV The Emperor
	"dante":             "dante_dambrosio.glb",
	"dante_dambrosio":   "dante_dambrosio.glb",
	# VII The Chariot
	"antonio":           "antonio.glb",
	"antonio_dambrosio": "antonio.glb",
	# Ensemble · Alberto
	"alberto":           "alberto.glb",
	# ── VOL 6 · PLANNED COMMUNITY (Harmony Creek Estates) ──
	# Scene JSONs use first-name keys ("char": "Sam", "Diego", etc.);
	# the slugifier lowercases + replaces spaces, so a "Sam Miller"
	# in dialogue still routes through the "sam" key here.
	"sam":               "sam_miller.glb",
	"sam_miller":        "sam_miller.glb",
	"diego":             "diego_ramos.glb",
	"diego_ramos":       "diego_ramos.glb",
	"maya":              "maya_daigle.glb",
	"maya_daigle":       "maya_daigle.glb",
	"rick":              "rick_cosmic.glb",
	"rick_cosmic":       "rick_cosmic.glb",
	"skip":              "skip_donnelly.glb",
	"skip_donnelly":     "skip_donnelly.glb",
	"tanya":             "tanya_horne.glb",
	"tanya_horne":       "tanya_horne.glb",
	"carl":              "carl_reno.glb",
	"carl_reno":         "carl_reno.glb",
	# ── VOL 7 · LAND OF MILK AND HONEY (Smolvud, Oregon coast) ──
	"lena":              "lena_vargas.glb",
	"lena_vargas":       "lena_vargas.glb",
	"wren":              "wren.glb",
	"tem":               "tem.glb",
	"gable":             "mrs_gable.glb",
	"mrs_gable":         "mrs_gable.glb",
	"marian_gable":      "mrs_gable.glb",
	"petra":             "petra.glb",
	"kai":               "kai.glb",
	"per":               "per.glb",
	"sal":               "sal_carratura.glb",
	"sal_carratura":     "sal_carratura.glb",
	"finn":              "finn.glb",
	# ── Roster additions (godot/tools/meshy_roster.json is the source
	# of truth; entries below only matter once the GLB exists —
	# missing files fall through to the 2D portrait ladder). Keys
	# whose short form collides across volumes (carl, wren, nate,
	# ben, margaret) are NOT aliased here; use the long slug in the
	# scene JSON when the 3D portrait is wanted.
	# vol5 ensemble
	"paul":              "quentin_paul.glb",
	"quentin_paul":      "quentin_paul.glb",
	"mackenzie":         "mackenzie_roberts.glb",
	"mackenzie_roberts": "mackenzie_roberts.glb",
	"philip":            "philip_roberts.glb",
	"philip_roberts":    "philip_roberts.glb",
	"douglas_forte":     "douglas_forte.glb",
	"joanna":            "joanna_lemoine.glb",
	"joanna_lemoine":    "joanna_lemoine.glb",
	"erica":             "erica_campbell.glb",
	"erica_campbell":    "erica_campbell.glb",
	"anna":              "anna_logue.glb",
	"anna_logue":        "anna_logue.glb",
	"natalie":           "natalie_david.glb",
	"natalie_david":     "natalie_david.glb",
	"alice_newsom":      "alice_newsom.glb",
	"jimmy":             "jimmy_daigle.glb",
	"jimmy_daigle":      "jimmy_daigle.glb",
	"aria":              "aria_third.glb",
	"aria_third":        "aria_third.glb",
	"the_frog":          "the_frog.glb",
	"dean":              "dickens_dean.glb",
	"dickens_dean":      "dickens_dean.glb",
	"d._dean":           "dickens_dean.glb",
	"sammy":             "sammy.glb",
	"hector":            "hector.glb",
	"gloria":            "gloria_reyes.glb",
	"gloria_reyes":      "gloria_reyes.glb",
	"stranger":          "the_stranger.glb",
	"the_stranger":      "the_stranger.glb",
	"miriam":            "miriam.glb",
	"father_amato":      "father_amato.glb",
	# vol1–4
	"faust":             "faust.glb",
	"wagner":            "wagner.glb",
	"jacob":             "jacob.glb",
	"joan":              "joan.glb",
	"david_jarvis":      "david_jarvis.glb",
	"jo":                "jo.glb",
	# vol6 additions
	"carl_drummer":      "carl_drummer.glb",
	"jesse":             "jesse_henderson.glb",
	"jesse_henderson":   "jesse_henderson.glb",
	"ben_kowalski":      "ben_kowalski.glb",
	"bianca":            "bianca_miller.glb",
	"bianca_miller":     "bianca_miller.glb",
	"mrs._miller":       "bianca_miller.glb",
	"chief_miller":      "chief_miller.glb",
	"graciela":          "graciela_ramos.glb",
	"graciela_ramos":    "graciela_ramos.glb",
	"abuela":            "graciela_ramos.glb",
	"linda":             "linda_caldwell.glb",
	"linda_caldwell":    "linda_caldwell.glb",
	"ms._caldwell":      "linda_caldwell.glb",
	"curtis":            "curtis.glb",
	"henderson":         "thomas_henderson.glb",
	"ramirez":           "ramirez.glb",
	"claire":            "claire_moyer.glb",
	"claire_moyer":      "claire_moyer.glb",
	"vince":             "vince_kane.glb",
	"vince_kane":        "vince_kane.glb",
	"guidry":            "coach_guidry.glb",
	"coach_guidry":      "coach_guidry.glb",
	"nate_bassist":      "nate_bassist.glb",
	"em":                "em_keys.glb",
	"wren_vol6":         "wren_vol6.glb",
	# vol7 additions
	"cale":              "cale.glb",
	"hans":              "hans.glb",
	"greta":             "greta.glb",
	"marit":             "marit.glb",
	"marina":            "marina.glb",
	"roy":               "roy.glb",
	"aud":               "aud.glb",
	"jameson":           "jameson.glb",
	"mateo":             "mateo.glb",
	"margaret_coop":     "margaret_coop.glb",
	"soren":             "soren.glb",
}
const PORTRAIT_TEX_ROOT  := "res://assets/characters/"

# Debug: overlay the resolved asset path on each portrait so you can
# see which file the engine loaded while playing through the game.
# OFF for play — flip on when debugging asset assignments.
const DEBUG_ASSET_OVERLAY: bool = false

# Expression tint multipliers applied to mono substrate portraits via modulate.
# Mirrors the table in tools/raster_substrate.py.
const EXPR_TINTS := {
	"neutral":   Color(1.00, 1.00, 1.00),
	"happy":     Color(1.00, 0.96, 0.80),
	"excited":   Color(1.00, 0.96, 0.80),
	"pleased":   Color(1.00, 0.96, 0.80),
	"warm":      Color(1.00, 0.96, 0.80),
	"sad":       Color(0.72, 0.82, 1.00),
	"melancholy":Color(0.72, 0.82, 1.00),
	"upset":     Color(0.72, 0.82, 1.00),
	"surprised": Color(1.00, 1.00, 0.78),
	"shocked":   Color(1.00, 1.00, 0.78),
	"wide":      Color(1.00, 1.00, 0.78),
	"angry":     Color(1.00, 0.55, 0.50),
	"furious":   Color(1.00, 0.55, 0.50),
	"frustrated":Color(1.00, 0.55, 0.50),
	"tired":     Color(0.78, 0.82, 0.92),
	"nervous":   Color(0.92, 0.95, 1.00),
	# Orphan tokens (2026-08 audit) · 13 words the scripts already
	# use — "serious" alone appears on 26 characters — previously
	# collapsed to neutral silently. Mapped, not invented: stern set
	# cools, thought set warms faintly, and the emotional ones join
	# their nearest family.
	"serious":   Color(0.88, 0.92, 0.98),
	"focused":   Color(0.88, 0.92, 0.98),
	"calculating": Color(0.88, 0.92, 0.98),
	"cold":      Color(0.82, 0.90, 1.00),
	"thinking":  Color(0.97, 0.95, 0.88),
	"considering": Color(0.97, 0.95, 0.88),
	"thoughtful": Color(0.97, 0.95, 0.88),
	"patient":   Color(0.97, 0.95, 0.88),
	"impressed": Color(1.00, 0.97, 0.86),
	"worried":   Color(0.92, 0.95, 1.00),
	"amused":    Color(1.00, 0.96, 0.80),
	"softening": Color(1.00, 0.97, 0.88),
	"hurt":      Color(0.72, 0.82, 1.00),
	"scared":    Color(0.92, 0.95, 1.00),
	"uneasy":    Color(0.92, 0.95, 1.00),
}

# Per-locale bust tint. The 3D portraits sit in the scene because their
# light rig matches the locale; the pixel busts rendered fullbright and
# read as stickered on. GameEngine calls set_locale_tint(preset_id) on
# every "3d:" bg swap; busts multiply by the matched color via
# self_modulate. Keys are PREFIX-matched against the Background3D
# preset id so one entry covers a locale's whole preset family — list
# more-specific keys before shorter prefixes. Unlisted locales stay
# untinted (Color.WHITE), so this can never wreck an unconsidered room.
const LOCALE_BUST_TINTS := {
	"darkroom":            Color(1.00, 0.58, 0.52),  # safelight red
	"kwik_stop":           Color(1.00, 0.94, 0.80),  # sodium-warm fluorescents
	"graciela_bedroom":    Color(1.00, 0.87, 0.72),  # altar candles
	"cathedral":           Color(1.00, 0.90, 0.76),  # candlelight nave
	"chapel":              Color(1.00, 0.90, 0.76),
	"foxhole":             Color(1.00, 0.85, 0.68),  # amber stage wash
	"diner":               Color(1.00, 0.93, 0.82),  # incandescent diner
	"dambrosios":          Color(1.00, 0.93, 0.82),
	"riverboat":           Color(1.00, 0.93, 0.82),
	"new_orleans_bar":     Color(1.00, 0.87, 0.72),
	"chillwave":           Color(0.90, 0.84, 1.00),  # violet neon
	"miller_office":       Color(0.85, 0.90, 1.00),  # rain-grey window light
	"miller_garage":       Color(1.00, 0.87, 0.76),  # dusk through the door
	"caldwell":            Color(0.82, 0.88, 1.00),  # night exteriors/rooms
	"school_field_evening":Color(0.88, 0.88, 1.00),
	"louisiana_road":      Color(0.85, 0.89, 1.00),
	"graustark_ruins":     Color(0.86, 0.90, 1.00),
	"hospice":             Color(0.90, 0.95, 1.00),  # pale institutional
	"hospital":            Color(0.90, 0.95, 1.00),
	"hans_bakery":         Color(1.00, 0.92, 0.80),  # oven-warm
	"nightmare_cell":      Color(0.85, 0.95, 0.82),  # caged-tube sickly
	"gym_weight_room":     Color(0.90, 0.95, 0.90),  # basement fluorescent
	"henderson_porch":     Color(0.82, 0.87, 1.00),  # night porch (prefix
	                                                 # also covers _front)
	"ben_bedroom":         Color(0.80, 0.85, 1.00),  # dark room, moon seam
	"coach_k_bedroom":     Color(0.78, 0.80, 0.95),
	"equipment_shed":      Color(1.00, 0.88, 0.78),  # dusk through doors
}
var _locale_tint: Color = Color.WHITE

# Modern-VN cutout mode (2026-07-12 redesign): portraits are clean
# 3/4 cutouts hovering over the full-bleed scene — no dark backdrop
# box, no scrim, no ASCII border. Larger and bottom-anchored so the
# figure rises from the bottom edge, lower body behind the dialogue.
# Flip false to restore the boxed-portrait look.
const CUTOUT_MODE := true

# Cutout portraits, enlarged ~2x (2026-07-12): each figure fills a
# tall slot that runs off the bottom edge, so the camera can frame
# more of the body (thigh-up, see Portrait3D). Left/right hug the
# screen edges (1280 wide); center sits between them. Slight overlap
# left↔right is fine — the active-speaker pop separates them, and two
# people at 3/4 facing inward reads naturally shoulder-to-shoulder.
const POSITIONS := {
	"left":   Vector2(-70, 0),
	"center": Vector2(250, 0),     # (2026-10-27) was -20: the middle of a three-shot sat 20 px over the others' eye line
	"right":  Vector2(570, 0),
}
## WIDE SCREENS (2026-11-08): the slots stay at the edges of the centre
## 16:9 band (ScreenMgr.center_band) — the extra width on a wide screen is
## the background's, not the cast's (the user: "keep the text in the
## center, and portraits on the edges of the center").
func _slot_pos(pos: String) -> Vector2:
	var p: Vector2 = POSITIONS[pos]
	var sm: Node = get_node_or_null("/root/ScreenMgr")
	if sm != null and sm.has_method("center_band"):
		var band: Rect2 = sm.call("center_band")
		p.x += band.position.x
	return p


const SPRITE_W    := 780.0
const SPRITE_H    := 900.0
const SCRIM_COLOR := Color(0.0, 0.0, 0.0, 0.10)
# 2026-10-01 (the Deck: "super shaky and motion sickness inducing"): the
# 3D heroes now fill half the screen in close-up, and this idle bob, the
# parallax drift and the ±1 % breath (±9 px at the edge of a 900 px
# figure) stacked on the portrait camera's own mood motion. All three
# cut to a whisper; the 3D locales do not sway, so the counter-drift
# has nothing to counter.
const IDLE_AMP    := 1.0
const IDLE_PERIOD := 2.5
const BREATH_AMP  := 0.0025
const IDLE_PHASE  := {"left": 0.0, "center": 0.85, "right": 1.7}
## (2026-11-09) how fast a portrait slides to a new slot (per second, an
## exponential ease: ~90 % of the way in 0.5 s — one move with the line)
const SLIDE_RATE  := 4.6
# FEATURED (2026-11-12, the user: "Portraits still aren't being featured" —
# "too small / at the edges"). A [shot:closeup X] moved only the set's
# camera; X's cut-out stayed the same size at its flank. While the camera
# holds X's close-up, X steps in: larger about the eye line (the face stays
# level — the 11-01 note against faces bobbing between lines — and the body
# grows under the text band) and across toward the middle of the frame.
# Eased in with the cut, out when the camera leaves.
const FEATURE_GROW  := 0.30      # scale +30 % at full feature
const FEATURE_SHIFT := 0.55      # of the way from a flank slot to the frame's middle
const FEATURE_EYE_Y := 0.26      # the pivot: the eye line, as a fraction of the slot's height (2D portraits)
const PORTRAIT_3D_EYE_LINE := 0.35   # Portrait3D.EYE_LINE: where every 3D hero's eyes sit in the slot
const FEATURE_RATE  := 3.2
# (2026-11-12, pass 349) one figure alone on screen is the scene's subject:
# it stands half-featured — a held place, not a per-line move — and a
# close-up of it takes the rest of the step.
const LONE_FEATURE  := 0.5

# Parallax: portraits counter-drift the bg sway (GameEngine drives the
# bg with the same SWAY_PERIOD). Small amplitude to sell depth without
# disorienting the figure.
const PARALLAX_PERIOD := 5.4
const PARALLAX_X_AMP  := 0.8
const PARALLAX_Y_AMP  := 0.4

# Active speaker pop: scale + alpha boost on the active portrait,
# desaturate + dim non-active. Non-active really pulls back so the
# focus reads strongly during back-and-forth dialogue.
# (2026-11-01, the user: "their portraits, move up and down as the lines
# progress, it's really disconcerting") The pop scaled the speaker 1.05 and
# the listeners 0.92 about the slot's centre, and the face sits in the
# slot's upper third, so every change of speaker lifted one face and dropped
# another. The scale holds now; the listener's dim carries the focus.
const ACTIVE_SCALE   := 1.0
const ACTIVE_ALPHA   := 1.00
const INACTIVE_SCALE := 1.0
const INACTIVE_ALPHA := 0.55

# Character-keyed accent palette. Used for portrait border tint,
# dialog speaker name color, visualizer peak hint, and the active-
# speaker glow boost. Fall back to neutral when a character isn't
# registered yet.
const CHAR_ACCENTS := {
	"john":      Color("#9bc3ff"),
	"frasier":   Color("#ffa860"),
	"stranger":  Color("#c64878"),
	"elicia":    Color("#b89ad6"),
	"nicola":    Color("#e8a860"),
	"the_demon": Color("#7cffb0"),
	# ── T2 cast pass (2026-08 audit) · the top speakers stop sharing
	# the default parchment. Accents drive the nameplate, the
	# underline wipe, and the bust's shirt — the cheapest way for the
	# cast to read as CAST. Hues chosen to stay distinct in a scene's
	# likely pairings (Tem/Lena/Kai/Finn share most frames).
	# vol6 · Harmony Creek
	"sam":          Color("#8fd6c0"),
	"maya":         Color("#f0a8c8"),
	"jesse":        Color("#d0b060"),
	"diego":        Color("#88b8e8"),
	"ben":          Color("#c8987a"),
	"bianca":       Color("#e07a6a"),
	"eileen":       Color("#a8c890"),
	"eileen_kazantzakis": Color("#d8a8b8"),   # Coach K's wife (vol6 ch22), not Eileen Henderson
	"chief_miller": Color("#7a90b8"),
	"bt":           Color("#c8c060"),
	"anita":        Color("#d890b0"),
	"linda":        Color("#b0a8d8"),
	# vol7 · Smolvud
	"tem":          Color("#7ec8a8"),
	"lena":         Color("#e8b070"),
	"kai":          Color("#90a8e0"),
	"finn":         Color("#c0d878"),
	"cale":         Color("#d09a58"),
	"hans":         Color("#e8d8a8"),
	"roy":          Color("#a89078"),
	"marina":       Color("#88c8d8"),
	"marit":        Color("#e898a0"),
	"aud":          Color("#b8b0e0"),
	"petra":        Color("#c8a8d8"),
	"wren":         Color("#98d0a0"),
	# vol1
	"faust":        Color("#c89ae8"),
	# ── vols 1-4 cast pass (2026-10-17, "vol 1-4 visual novel UIs need to
	# be brought up to 5-7 standard"): the top speakers of each volume get
	# a nameplate of their own, hues kept apart within the scenes they
	# share (Faust's triumvirate; the four facets; the 1945 house).
	# Generic keys ("woman", "sister", "margaret" — vol 7 has a Margaret)
	# are left on the default.
	"dickens_dean":    Color("#e0a050"),
	"jacob":           Color("#78c8a0"),
	"wagner":          Color("#f0e070"),
	"joan":            Color("#e8607a"),
	"olivia":          Color("#d8b8a0"),
	"the_writer":      Color("#a8c0e0"),
	"the_director":    Color("#d0d0d8"),
	"the_artist":      Color("#f0a070"),
	"the_human_being": Color("#b0d890"),
	"air":             Color("#c8e8ff"),
	"fire":            Color("#ff8040"),
	"water":           Color("#58c8c0"),
	"deborah":         Color("#b8a090"),
	"emily":           Color("#f0e0b0"),
	"helen":           Color("#d05868"),
	"eric":            Color("#a08060"),
	"the_fool":        Color("#f8f0a0"),
	# vol2 · Small Wood
	"bernard":         Color("#c0a070"),
	"david_jarvis":    Color("#9a8a70"),
	"not_chuck":       Color("#90b0c0"),
	"guitar_gal":      Color("#e0b080"),
	"star_gal":        Color("#c0a0e0"),
	"becca":           Color("#e8a0a0"),
	"joe_ku":          Color("#80c0e0"),
	"charles":         Color("#a0b878"),
	# vol3 · the Earthman
	"andy":            Color("#7fa8d8"),
	"ron":             Color("#e07848"),
	"betty":           Color("#f0c878"),
	"jack":            Color("#6890b0"),
	"janessa":         Color("#88c070"),
	"melody":          Color("#f0e6a0"),
	"june":            Color("#a0a0e8"),
	"terry":           Color("#b8a8c8"),
	"jane":            Color("#d890a0"),
	"niles":           Color("#d8c890"),
	"marty":           Color("#a07850"),
	"the_shopkeeper":  Color("#c0b090"),
	# vol4 · the zine
	"charlie":         Color("#88b0d0"),
	"caroline":        Color("#f0b0c0"),
	"esther":          Color("#c87850"),
	"chess":           Color("#a0e0c8"),
	"todd":            Color("#b0b0a0"),
	"norm":            Color("#b0b0a0"),
	"george":          Color("#8888a0"),
	"hurstwood":       Color("#8888a0"),
}
const ACCENT_DEFAULT := Color("#d6c8a8")


# ── Facing / horizontal flip ─────────────────────────────────────────
# Auto-flip so portraits face inward toward the center of the screen.
# Default assumption: art is drawn facing RIGHT. Left slot stays
# unflipped (already faces right toward center); right slot mirrors
# (then faces left toward center); center stays unflipped.
const AUTO_FLIP_BY_POS := {
	"left":   false,
	"center": false,
	"right":  true,
}

# Per-character orientation override. Add entries here when a
# character's art is drawn facing LEFT by default, or "forward" when
# it's a symmetrical face crop where flipping looks wrong. Keys not
# listed default to "right" and follow AUTO_FLIP_BY_POS.
const CHAR_FACING := {
	# examples — uncomment + edit to match your art:
	# "frasier":  "forward",   # face crop, symmetrical
	# "antonio":  "left",      # art faces left → inverts the slot rule
}


func _compute_flip(key: String, pos: String, scene_facing: String) -> bool:
	# Scene-JSON `facing` field beats everything:
	#   "forward" → never flip (figure faces viewer)
	#   "left"    → force figure to face left
	#   "right"   → force figure to face right
	if scene_facing == "forward":
		return false
	if scene_facing == "left" or scene_facing == "right":
		# pos's effective facing AFTER auto-flip: left/center face
		# right (unflipped), right faces left (flipped).
		var natural_faces_right: bool = pos != "right"
		var want_right: bool = scene_facing == "right"
		return natural_faces_right != want_right
	# Per-char default
	var face: String = CHAR_FACING.get(key, "right")
	if face == "forward":
		return false
	var should_flip: bool = AUTO_FLIP_BY_POS.get(pos, false)
	if face == "left":
		# Art is mirrored relative to default — invert the slot rule.
		should_flip = not should_flip
	return should_flip


# Slugify a scene-supplied char name into the canonical key used for
# portrait composition lookups + CHAR_ACCENTS. "The Demon" → "the_demon",
# "oil exec" → "oil_exec". Spaces collapse to underscores so scenes can
# author display names with spaces without breaking file lookups.
func char_key(char_name: String) -> String:
	return char_name.strip_edges().to_lower().replace(" ", "_")


# Returns the absolute res:// path to a textured hero GLB for the
# given char_key(), or "" if no 3D portrait is available. Falls
# back to a "<key>.glb" filename lookup so future heroes can ship
# without needing a PORTRAIT_3D_KEY_TO_GLB entry — just drop the
# GLB into assets/3d/characters/heroes/ with the canonical name.
func _resolve_portrait_3d_glb(key: String) -> String:
	var path := _resolve_still_glb(key)
	if live_faces and path != "":
		var live := path.get_basename() + "_live.glb"
		if ResourceLoader.exists(live) or FileAccess.file_exists(live):
			return live
	elif live_faces and LIVE_ONLY.has(key) and ResourceLoader.exists(PORTRAIT_3D_GLB_ROOT + String(LIVE_ONLY[key])):
		return PORTRAIT_3D_GLB_ROOT + String(LIVE_ONLY[key])
	return path


func _resolve_still_glb(key: String) -> String:
	# Demons checked FIRST so a key listed in both registries
	# routes to the demon model (and triggers digital-static mode).
	if PORTRAIT_3D_DEMON_KEY_TO_GLB.has(key):
		var dpath: String = PORTRAIT_3D_DEMON_ROOT + PORTRAIT_3D_DEMON_KEY_TO_GLB[key]
		if FileAccess.file_exists(dpath) or ResourceLoader.exists(dpath):
			return dpath
	var ddirect: String = PORTRAIT_3D_DEMON_ROOT + key + ".glb"
	if FileAccess.file_exists(ddirect) or ResourceLoader.exists(ddirect):
		return ddirect
	# Looks — a base key in a scene the roster stages a look for, or a
	# look's own key (both fall through to the base when the GLB is absent)
	var look_path: String = _resolve_look_glb(key)
	if look_path != "":
		return look_path
	# Heroes — explicit registry, then the roster's keys, then implicit `<key>.glb`
	# Every candidate must belong to the scene's volume (2026-10-01): the
	# same first name is a different person across volumes — vol6's
	# "Sammy" is Sam Miller, not vol5's bartender; vol6's Wren is not
	# vol7's; vol1's Margaret, vol5's Ben. A model the roster lists for
	# other volumes is skipped, and the name falls to the next candidate
	# or to the 2D portrait.
	if PORTRAIT_3D_KEY_TO_GLB.has(key):
		var tfile: String = String(PORTRAIT_3D_KEY_TO_GLB[key])
		var path: String = PORTRAIT_3D_GLB_ROOT + tfile
		if _vol_ok(tfile) and (FileAccess.file_exists(path) or ResourceLoader.exists(path)):
			return path
	if _roster_keys.has(key):
		var files: Array = _roster_keys[key]
		for fv: Variant in files:
			var rfile: String = String(fv)
			var rpath: String = PORTRAIT_3D_GLB_ROOT + rfile
			if _vol_ok(rfile) and (FileAccess.file_exists(rpath) or ResourceLoader.exists(rpath)):
				return rpath
	var direct: String = PORTRAIT_3D_GLB_ROOT + key + ".glb"
	if _vol_ok(key + ".glb") and (FileAccess.file_exists(direct) or ResourceLoader.exists(direct)):
		return direct
	return ""


## True when a hero GLB may play in the current scene's volume: the
## roster lists no volumes for it, or lists this one (or no scene yet).
func _vol_ok(glb_file: String) -> bool:
	if _scene_vol <= 0 or not _glb_vols.has(glb_file):
		return true
	var vs: Array = _glb_vols[glb_file]
	return vs.is_empty() or vs.has(_scene_vol)


# Returns true when the resolved GLB path is inside the demons/
# folder — used to push the Portrait3D into demon_mode after load.
func _is_demon_glb(glb_path: String) -> bool:
	return glb_path.begins_with(PORTRAIT_3D_DEMON_ROOT)


# GameEngine tells the layer which scene it is in; looks are chosen by it.
func set_scene_context(vol: int, chapter: Variant, scene_id: String = "") -> void:
	_scene_vol = vol
	_scene_chapter = _chapter_number(chapter)
	_scene_id = scene_id


# Scene JSON carries `chapter` as an int (vol6: 13), a numeric string,
# or a roman numeral (vol5: "V"). Unknown → 0 (no chapter match).
func _chapter_number(v: Variant) -> int:
	if typeof(v) == TYPE_INT or typeof(v) == TYPE_FLOAT:
		return int(v)
	var s: String = String(v).strip_edges().to_upper()
	if s.is_valid_int():
		return int(s)
	var roman: Dictionary = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
	var total: int = 0
	var prev: int = 0
	for i in range(s.length() - 1, -1, -1):
		var ch: String = s.substr(i, 1)
		if not roman.has(ch):
			return 0
		var val: int = int(roman[ch])
		if val < prev:
			total -= val
		else:
			total += val
			prev = val
	return total


func _load_roster_looks() -> void:
	_looks.clear()
	_look_keys.clear()
	_roster_keys.clear()
	_glb_vols.clear()
	if not FileAccess.file_exists(PORTRAIT_3D_ROSTER):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(PORTRAIT_3D_ROSTER))
	if typeof(parsed) != TYPE_DICTIONARY:
		push_warning("CharLayer: roster did not parse — looks disabled")
		return
	var data: Dictionary = parsed
	var entries: Array = data.get("entries", [])
	var by_slug: Dictionary = {}
	for item: Variant in entries:
		if typeof(item) == TYPE_DICTIONARY:
			var e: Dictionary = item
			by_slug[String(e.get("slug", ""))] = e
	for item: Variant in entries:
		if typeof(item) != TYPE_DICTIONARY:
			continue
		var e: Dictionary = item
		if String(e.get("kind", "")) != "hero":
			continue
		var entry_glb: String = String(e.get("file", ""))
		var entry_keys: Array = e.get("keys", [])
		if entry_glb != "":
			var ev: Variant = e.get("vol", [])
			var vlist: Array = []
			if typeof(ev) == TYPE_ARRAY:
				for vv: Variant in (ev as Array):
					vlist.append(int(vv))
			elif typeof(ev) == TYPE_INT or typeof(ev) == TYPE_FLOAT:
				vlist.append(int(ev))
			_glb_vols[entry_glb] = vlist
			for ek: Variant in entry_keys:
				var kk: String = String(ek)
				if not _roster_keys.has(kk):
					_roster_keys[kk] = []
				var lst: Array = _roster_keys[kk]
				lst.append(entry_glb)
				_roster_keys[kk] = lst
		var base: String = String(e.get("base", ""))
		if base == "":
			continue
		var look_v: Variant = e.get("look", null)
		if typeof(look_v) != TYPE_DICTIONARY:
			continue
		var look: Dictionary = look_v
		var glb: String = String(e.get("file", ""))
		if glb == "":
			continue
		var rule: Dictionary = {"glb": glb, "vols": look.get("vols", []), "chapters": look.get("chapters", []), "scenes": look.get("scenes", [])}
		var base_entry: Dictionary = by_slug.get(base, {})
		var base_keys: Array = base_entry.get("keys", [])
		for bk: Variant in base_keys:
			var k: String = String(bk)
			if not _looks.has(k):
				_looks[k] = []
			var rules: Array = _looks[k]
			rules.append(rule)
			_looks[k] = rules
		var own_keys: Array = e.get("keys", [])
		for ok: Variant in own_keys:
			_look_keys[String(ok)] = glb


func _resolve_look_glb(key: String) -> String:
	if _look_keys.has(key):
		var own: String = PORTRAIT_3D_GLB_ROOT + String(_look_keys[key])
		if FileAccess.file_exists(own) or ResourceLoader.exists(own):
			return own
	if not _looks.has(key):
		return ""
	var rules: Array = _looks[key]
	for rv: Variant in rules:
		var rule: Dictionary = rv
		var vols: Array = rule.get("vols", [])
		var chapters: Array = rule.get("chapters", [])
		var scenes: Array = rule.get("scenes", [])
		if not (_scene_vol in vols):
			continue
		if not scenes.is_empty() and not (_scene_id in scenes):
			continue                       # a costume is a scene, not a volume
		if not chapters.is_empty() and not (_scene_chapter in chapters):
			continue
		var lpath: String = PORTRAIT_3D_GLB_ROOT + String(rule.get("glb", ""))
		if FileAccess.file_exists(lpath) or ResourceLoader.exists(lpath):
			return lpath
	return ""


# Public lookup so DialogueBox / GameEngine / etc. can color speaker
# names and other chrome consistently with portrait accents.
func accent_for(char_name: String) -> Color:
	return CHAR_ACCENTS.get(char_key(char_name), ACCENT_DEFAULT)

# Which slot ("left"/"center"/"right") the given character currently
# occupies, or "" if they have no on-screen portrait. DialogueBox uses
# this to slide the text column under whoever is speaking.
func slot_of(char_name: String) -> String:
	var key := char_key(char_name)
	if key == "":
		return ""
	for pos: String in _slots:
		var slot = _slots[pos]
		if slot != null and char_key(str(slot["name"])) == key:
			return pos
	return ""

## (2026-10-27) the slots with a portrait standing in them — DialogueBox keeps
## its text off to the other side ("text over portraits is wrong")
## pos -> character key for every portrait on stage (GameEngine's idle exit)
func visible_cast() -> Dictionary:
	var out: Dictionary = {}
	for pos: String in _slots:
		var slot: Variant = _slots[pos]
		if slot == null:
			continue
		var node: Control = (slot as Dictionary).get("node") as Control
		if node != null and is_instance_valid(node) and node.visible:
			out[pos] = String((slot as Dictionary).get("name", ""))
	return out


func occupied_slots() -> Array[String]:
	var out: Array[String] = []
	for pos: String in _slots:
		var slot: Variant = _slots[pos]
		if slot == null:
			continue
		var node: Control = (slot as Dictionary).get("node") as Control
		if node != null and is_instance_valid(node) and node.visible:
			out.append(pos)
			# (2026-11-12, pass 352) a figure featured in from a flank stands in
			# the middle too: the text column must give way to it
			if pos != "center" and _featured_key != "" and _is_featured(String((slot as Dictionary).get("name", ""))) \
					and not out.has("center"):
				out.append("center")
	return out


## (pass 436) a slot with a figure standing in it on screen
func _slot_visible(pos: String) -> bool:
	var slot: Variant = _slots.get(pos)
	if slot == null:
		return false
	var node: Control = (slot as Dictionary).get("node") as Control
	return node != null and is_instance_valid(node) and node.visible


# slot -> {name, expr, node: Control}
var _slots: Dictionary = {"left": null, "center": null, "right": null}
var _t:     float      = 0.0
# Keys whose full "tried:" path list has already been printed this
# session — repeat placeholder appearances log one line only.
static var _placeholder_logged: Dictionary = {}

# ── LOOKS (2026-09-26) ── another age or costume of a hero. The roster
# (godot/tools/meshy_roster.json) marks an entry with `base` (the hero
# it is a look of) and `look {vols, chapters?}`; when the current scene
# falls inside them, the BASE key routes to the look's GLB (Miriam in
# vol6 is miriam_2025.glb; Ben in ch13/19 is the pads, in ch22 the TE-1
# jersey). The look's own keys (maya_kid → maya_daigle_age7.glb) route
# through the roster too. A missing GLB falls through to the base.
const PORTRAIT_3D_ROSTER := "res://tools/meshy_roster.json"
var _looks:         Dictionary = {}      # base key → Array of {glb, vols, chapters, scenes}
var _look_keys:     Dictionary = {}      # a look's own key → glb
var _roster_keys:   Dictionary = {}      # every hero entry's keys → Array of glb (a new hero routes the day its GLB lands)
var _glb_vols:      Dictionary = {}      # hero glb → Array[int] of the volumes the roster stages it in
var _scene_vol:     int        = 0
var _scene_chapter: int        = 0
var _scene_id:      String     = ""


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_load_roster_looks()
	# Spawn the per-portrait debug overlay (visible on Esc/mouse-
	# released). It introspects this CharLayer's slot table via
	# get_active_portrait3d_list, so attaching it as a child means
	# the lookup just needs get_parent().
	var overlay_script = load("res://scripts/vn/VnPortraitDebugOverlay.gd")
	if overlay_script != null:
		var overlay = overlay_script.new()
		overlay.name = "VnPortraitDebugOverlay"
		add_child(overlay)


var _bust_blinkers: Array = []

# ── Talk flap (2026-07-19) — while the typewriter is running, the
# ACTIVE speaker's bust alternates open/talk mouth frames. The
# DialogueBox reference is cached lazily (it lives in GameEngine's
# tree, a sibling subtree of ours).
var _active_speaker_key: String = ""
var _featured_key: String = ""
var _dlg_ref: Node = null
var _talk_flip: float = 0.0


# Injected by GameEngine._build_layers so the talk flap doesn't
# tree-walk with find_child; the lazy find_child in _dlg_typing()
# remains as the fallback when nothing was injected.
func set_dialogue(n: Node) -> void:
	_dlg_ref = n


func _dlg_typing() -> bool:
	if _dlg_ref == null or not is_instance_valid(_dlg_ref):
		_dlg_ref = get_tree().get_root().find_child("DialogueBox", true, false)
	if _dlg_ref == null:
		return false
	return _dlg_ref.has_method("is_typing") and _dlg_ref.call("is_typing")


func _process(delta: float) -> void:
	_t += delta
	# ── bust blinking + talk flap (VnBustPortrait v2) ──
	var talking: bool = _active_speaker_key != "" and _dlg_typing()
	for i in range(_bust_blinkers.size() - 1, -1, -1):
		# "as Control" on a freed object is itself a runtime error, so
		# validity must be checked on the raw Variant BEFORE any cast.
		var ph_v: Variant = _bust_blinkers[i]
		if ph_v == null or not is_instance_valid(ph_v):
			_bust_blinkers.remove_at(i)
			continue
		var ph: Control = ph_v as Control
		if ph == null:
			_bust_blinkers.remove_at(i)
			continue
		if not ph.has_meta("bust_tex"):
			continue
		var btr_v: Variant = ph.get_meta("bust_tex")
		if btr_v == null or not is_instance_valid(btr_v):
			continue
		var btr: TextureRect = btr_v as TextureRect
		if btr == null:
			continue
		var b_key: String = ph.get_meta("bust_key") if ph.has_meta("bust_key") else ""
		if b_key == "":
			continue
		var b_expr: String = ph.get_meta("bust_expr") if ph.has_meta("bust_expr") else "neutral"
		var b_col: Color = ph.get_meta("bust_col") if ph.has_meta("bust_col") else Color.WHITE
		# Talk flap wins over blink on the active speaker: alternate
		# open/talk every 0.14s while the typewriter runs. Frames come
		# from the same cache, so the swap is free.
		if talking and b_key == _active_speaker_key:
			var open_phase: bool = fmod(_t, 0.28) < 0.14
			btr.texture = BUST_PORTRAIT.texture(b_key, b_expr, b_col,
					"open" if open_phase else "talk")
			ph.set_meta("blink_until", 0.0)
			ph.set_meta("talking", true)
			continue
		if ph.has_meta("talking"):
			# Flap just ended — settle back on the open mouth.
			btr.texture = BUST_PORTRAIT.texture(b_key, b_expr, b_col, "open")
			ph.remove_meta("talking")
		var until: float = float(ph.get_meta("blink_until"))
		var next: float = float(ph.get_meta("blink_next"))
		if until > 0.0 and _t >= until:
			btr.texture = BUST_PORTRAIT.texture(b_key, b_expr, b_col, "open")
			ph.set_meta("blink_until", 0.0)
			ph.set_meta("blink_next", _t + randf_range(2.2, 5.5))
		elif until == 0.0 and _t >= next:
			btr.texture = BUST_PORTRAIT.texture(b_key, b_expr, b_col, "blink")
			ph.set_meta("blink_until", _t + 0.12)
	# Counter-drift the bg sway. Negative sign so portraits move
	# opposite to the boat list, reading as figures floating *on* the
	# room rather than locked to it.
	var sway_phase: float = _t * TAU / PARALLAX_PERIOD
	var pdx: float = -sin(sway_phase) * PARALLAX_X_AMP
	var pdy: float = -cos(sway_phase * 0.7) * PARALLAX_Y_AMP
	var lone: bool = _present_count() == 1 and not _insert_quiet
	# (pass 436, the user: "portraits obscuring each other") with someone standing
	# in the middle, a featured FLANK figure keeps its slot: its step toward the
	# middle (and its +30 %) put Wagner over Jacob for five lines of vol1 ch3,
	# the camera holding his close-up while the others spoke
	var mid_taken: bool = _slot_visible("center")
	for pos: String in _slots:
		var slot = _slots[pos]
		if slot == null:
			continue
		var node_v: Variant = slot["node"]
		if node_v == null or not is_instance_valid(node_v):
			_slots[pos] = null
			continue
		var node: Control = node_v
		var phase: float  = IDLE_PHASE[pos]
		var idle_y: float = sin((_t + phase) * TAU / IDLE_PERIOD) * IDLE_AMP
		var entrance_y: float = float(node.get_meta("entrance_y")) if node.has_meta("entrance_y") else 0.0
		# (2026-11-09) a portrait moving between slots eases across
		var slide_x: float = 0.0
		if node.has_meta("slide_x"):
			slide_x = float(node.get_meta("slide_x"))
			slide_x = lerpf(slide_x, 0.0, 1.0 - exp(-SLIDE_RATE * delta))
			if absf(slide_x) < 0.5:
				node.remove_meta("slide_x")
				slide_x = 0.0
			else:
				node.set_meta("slide_x", slide_x)
		# (2026-11-12) the featured figure eases toward the frame's middle
		var feat: float = float(node.get_meta("feature")) if node.has_meta("feature") else 0.0
		var feat_goal: float = 1.0 if (_featured_key != "" and _is_featured(String(slot["name"]))) \
				else (LONE_FEATURE if lone else 0.0)
		if absf(feat - feat_goal) > 0.001:
			feat = lerpf(feat, feat_goal, 1.0 - exp(-FEATURE_RATE * delta))
			if absf(feat - feat_goal) < 0.002:
				feat = feat_goal
			node.set_meta("feature", feat)
		var crowd: bool = mid_taken and pos != "center"
		node.set_meta("feature_crowd", crowd)
		var feat_dx: float = 0.0 if crowd else (_slot_pos("center").x - _slot_pos(pos).x) * FEATURE_SHIFT * feat
		node.position = _slot_pos(pos) + Vector2(pdx + slide_x + feat_dx, idle_y + pdy + entrance_y)
		# ── Subtle breath: ±1% scale on the tint_holder, longer period
		# than position sway so the two motions don't beat against each
		# other. Reads as the figure inhaling.
		var breath_phase: float = (_t + phase * 0.6) * TAU / (IDLE_PERIOD * 1.7)
		var breath_s: float = 1.0 + sin(breath_phase) * BREATH_AMP
		# Godot 4.6 emits an error from get_meta(name, default) when
		# the meta is missing even though the default is honoured —
		# guard with has_meta to keep the debugger quiet. Placeholder
		# wrappers explicitly remove_meta("tint"), so this branch is
		# expected to skip cleanly for them.
		if node.has_meta("tint"):
			var tint_holder: Control = node.get_meta("tint") as Control
			if tint_holder != null:
				# Combine breath scale with horizontal flip (set in
				# show_character via "flip_x" meta — -1 to mirror,
				# +1 to keep natural orientation).
				var flip_x: float = node.get_meta("flip_x") if node.has_meta("flip_x") else 1.0
				# Composition portraits bake TEXT into the art (THE
				# DEMON's banner) — never mirror them. A flipped glyph
				# is a bug, not a facing (user report 2026-07: the
				# demon rendered backwards). One gate here covers
				# show-time facing AND _reface_center, since both only
				# write the meta and this is the sole read site.
				if node.has_meta("kind") and String(node.get_meta("kind")) == "composition":
					flip_x = 1.0
				# a figure the portrait camera already holds close (the bust and
				# in) grows less: its face is large, and +30 % put the chin
				# under the text band (pass 349, Antonio's narration)
				var sz: String = String(node.get_meta("shot_size")) if node.has_meta("shot_size") else "wide"
				var grow_max: float = FEATURE_GROW if (sz == "wide" or sz == "medium") else FEATURE_GROW * 0.35
				if node.has_meta("feature_crowd") and bool(node.get_meta("feature_crowd")):
					grow_max = minf(grow_max, FEATURE_GROW * 0.25)   # a three-shot: a nudge, not a step over the middle
				var grow: float = 1.0 + grow_max * feat
				# (2026-12-04, "portrait heights are still all over the place")
				# a 3D portrait's eyes are on Portrait3D.EYE_LINE (0.35 of the
				# slot), not FEATURE_EYE_Y: growing about 0.26 dropped a lone
				# figure's eyes 12 px and a featured one's 24 px under the
				# others' line
				var eye_y: float = PORTRAIT_3D_EYE_LINE if (node.has_meta("kind") and String(node.get_meta("kind")) == "portrait3d") else FEATURE_EYE_Y
				tint_holder.pivot_offset = Vector2(tint_holder.size.x * 0.5, tint_holder.size.y * (eye_y if feat > 0.0 else 0.5))
				tint_holder.scale = Vector2(flip_x * breath_s * grow, breath_s * grow)
				# the featured figure in front of anyone it now overlaps
				node.z_index = 2 if feat > 0.5 else node.z_index
		# Blink overlay disabled — was a fixed-anchor dark band at
		# slot y=30-42%, which only aligned with eye-level when the
		# portrait was a tight face crop centered in the slot.
		# ── Border redraw so ASCII frame tracks position + breath
		if node.has_meta("border"):
			var border: Control = node.get_meta("border") as Control
			if border != null:
				border.queue_redraw()


# Single-frame blink: a thin dark band at eye-level fades in/out
# over ~120 ms. Reads as a blink without any actual frame data on
# the portrait.
func _fire_blink(node: Control) -> void:
	if not node.has_meta("tint"):
		return
	var tint_holder: Control = node.get_meta("tint") as Control
	if tint_holder == null: return
	var blink := ColorRect.new()
	blink.color = Color(0.02, 0.02, 0.03, 0.0)
	blink.anchor_left = 0.10; blink.anchor_right = 0.90
	blink.anchor_top = 0.30;  blink.anchor_bottom = 0.42
	blink.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tint_holder.add_child(blink)
	var tw := blink.create_tween()
	tw.tween_property(blink, "color:a", 0.55, 0.06)
	tw.tween_property(blink, "color:a", 0.0,  0.08)
	tw.tween_callback(blink.queue_free)


# ── Public API ────────────────────────────────────────────────────────────────

# Set by GameEngine on every bg change. Over a LIVE 3D shot the
# picture's center is the subject (staged cast, authored inserts) —
# a 300x320 portrait card parked there covers exactly what the
# camera is framing. Comic-inset composition: portraits belong in
# the corners when the bg is a 3D camera, so "center" remaps to a
# free flank. Flat 2D bgs keep the center slot (backdrop, nothing
# to cover).
var bg_is_3d: bool = false

# (2026-11-10, the user: "Text box still obstructing art, so maybe direct and
# move Frasier to the left.") A lone figure over a 3D set always took the
# RIGHT flank, so the text always took the lower LEFT of the picture —
# whatever the view had there. Which flank a lone figure takes is DIRECTION,
# per view: resources/vn/portrait_sides.json names the views where the
# figure stands left (and the text, opposite it, sits lower right).
# GameEngine sets this with bg_is_3d on every background change.
var lone_side: String = "right"


# (2026-10-28) while the director holds an insert on a narrated line the
# portraits step back (fade out) so the object is the picture; they return on
# the next line that is not one, or when someone speaks.
var _insert_quiet: bool = false
const INSERT_QUIET_ALPHA := 0.0     # (pass 383) was 0.32: see set_insert_quiet
var _quiet_tw: Tween = null


## (2026-11-12) the character the scene camera holds in close-up ("" = none).
## Figures on screen and not leaving.
func _present_count() -> int:
	var n: int = 0
	for pos: String in _slots:
		var slot = _slots[pos]
		if slot == null:
			continue
		var nd: Variant = slot["node"]
		if nd != null and is_instance_valid(nd) and not (nd as Control).has_meta("fading"):
			n += 1
	return n


func set_featured(key: String) -> void:
	_featured_key = key.strip_edges().to_lower()


## Does this slot's figure answer the close-up's name? The marker ids are
## short ("sam", "mrs_miller", "dean"); the cast keys are the speaker
## names ("sam", "linda_caldwell", "chief_miller"): a whole key, or its
## first or last word.
func _is_featured(slot_name: String) -> bool:
	var k: String = char_key(slot_name)
	if k == _featured_key:
		return true
	var parts: PackedStringArray = k.split("_", false)
	if parts.is_empty():
		return false
	return parts[0] == _featured_key or parts[parts.size() - 1] == _featured_key


func set_insert_quiet(on: bool) -> void:
	if on == _insert_quiet:
		return
	_insert_quiet = on
	if _quiet_tw != null and _quiet_tw.is_valid():
		_quiet_tw.kill()
	# (2026-11-08) the user: "portraits still just cutting out and not
	# transitioning smoothly between shots." Every insert cut faded the whole
	# cast to nothing in 0.25 s and back after — hundreds of blinks a
	# chapter. Now they STEP BACK (dim to INSERT_QUIET_ALPHA) and return,
	# eased, slowly enough to read as one move with the cut; the cast stands
	# at the edges of the centre band, so the object in the middle stays
	# clear.
	# (pass 383) The step back to 32 % was tuned while the 3D portrait's
	# shader was dropping it — nobody had seen it. Seen (vol 5 ch0, the
	# notebook on the diner counter): two ghost faces lying across the
	# tabletop, worse than the figures in or out. The fade is real now, so
	# the cast steps all the way OUT for the look at the object and back
	# in after: an eased 0.6 s out and 0.5 s in, one move with the cut —
	# not the 0.25 s blink the 11-08 note was written against (which, on a
	# 3D portrait, had been a pop).
	var quiet_to: float = INSERT_QUIET_ALPHA
	_quiet_tw = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_quiet_tw.tween_property(self, "modulate:a", quiet_to if on else 1.0, 0.6 if on else 0.5)


func show_character(char_name: String, expr: String, pos: String, facing: String = "") -> void:
	if not POSITIONS.has(pos):
		pos = "center"
	var asked_pos: String = pos
	if bg_is_3d and pos == "center":
		var k := char_key(char_name)
		# the flank this view gives a lone figure first (lone_side), then the other
		var first: String = "left" if lone_side == "left" else "right"
		var second: String = "right" if first == "left" else "left"
		var first_slot: Variant = _slots.get(first)
		var second_slot: Variant = _slots.get(second)
		if first_slot == null or (first_slot is Dictionary and first_slot["name"] == k):
			pos = first
		elif second_slot == null or (second_slot is Dictionary and second_slot["name"] == k):
			pos = second
	# Store the slug, not the raw display name, so identity checks work
	# regardless of casing/spacing in scene JSON ("The Demon" vs "the demon").
	var key := char_key(char_name)
	# 3D HEROES ONLY (2026-10-01, the user: "2D portraits should be on
	# the way out for now, except in special occasions, not with existing
	# 2D assets"). A character with no hero GLB gets no portrait — the
	# dialogue box names them — unless the scene asks for a special-
	# occasion 2D image by path (a show node's "portrait_2d").
	if not PORTRAITS_2D and not _special_2d.has(key) and _resolve_portrait_3d_glb(key) == "":
		if not _no_portrait_logged.has(key):
			_no_portrait_logged[key] = true
			print("[CharLayer] %s (key=%s): no 3D model — no portrait (2D retired)" % [char_name, key])
		return
	# Compute horizontal flip — auto-inward by default, scene-JSON
	# `facing` field overrides if present.
	var should_flip: bool = _compute_flip(key, pos, facing)
	# 3D hero GLBs render facing the OPPOSITE way from the 2D-art
	# orientation baked into AUTO_FLIP_BY_POS, so the un-inverted rule
	# points them OUTWARD (right-slot faced right, left-slot faced
	# left). Invert for any character that resolves to a 3D portrait so
	# the intended inward facing holds: right→faces-left, left→faces-right.
	if _resolve_portrait_3d_glb(key) != "":
		should_flip = not should_flip
	# If this character is already shown at a DIFFERENT position, free
	# that portrait first — the new show is the character moving, not a
	# second copy. Without this, scene JSONs that re-show the same
	# character at a new position (e.g. kai shown at "right" then later
	# at "center") leave both portraits on screen and the bug surfaces
	# as "the same character appears twice" or "portraits repeating
	# across scenes."
	# (2026-11-09) the character MOVES: the same portrait slides to the new
	# slot. It faded out at one edge and a new one faded in at the other —
	# 32 such jumps across the chapters, mostly a solo shot opening into a
	# two-shot ("portraits still just cutting out and not transitioning
	# smoothly between shots"). A portrait hidden or displaced in the last
	# DISPLACE_LINES lines comes back the same way: from where it stood.
	if _displaced.has(key):
		var d: Dictionary = _displaced[key]
		_displaced.erase(key)
		var dn: Variant = d.get("node")
		if dn != null and is_instance_valid(dn):
			_move_into(dn as Control, d["slot"] as Dictionary, String(d["pos"]), pos, asked_pos, char_name, expr, should_flip)
			return
	for other_pos: String in _slots:
		if other_pos == pos:
			continue
		var other_slot = _slots[other_pos]
		if other_slot != null and other_slot["name"] == key:
			var mover: Variant = other_slot["node"]
			if mover != null and is_instance_valid(mover) and not (mover as Control).has_meta("fading"):
				_slots[other_pos] = null
				_move_into(mover as Control, other_slot as Dictionary, other_pos, pos, asked_pos, char_name, expr, should_flip)
				return
			_fade_out_free(other_slot["node"])
			_slots[other_pos] = null
			break
	var slot = _slots[pos]
	if slot != null and slot["name"] != key and String((slot as Dictionary).get("asked", "")) == "center" \
			and pos != "center" and _slots.get("center") == null:
		# (2026-11-09) a THREE-SHOT on a 3D set: the script's "center" stood at
		# this edge only because the edge was free; its owner is here now, so
		# the centre character slides to the centre. It used to be replaced —
		# show left / center / right lost the middle one at once (vol 6's
		# Sunday party lost Anita a node after she appeared)
		var occ: Dictionary = slot
		var occ_node: Variant = occ.get("node")
		if occ_node != null and is_instance_valid(occ_node):
			var ok: String = String(occ.get("name", ""))
			var occ_flip: bool = _compute_flip(ok, "center", "")
			if _resolve_portrait_3d_glb(ok) != "":
				occ_flip = not occ_flip
			_slots[pos] = null
			_move_into(occ_node as Control, occ, pos, "center", "center", ok,
				String(occ.get("expr", "neutral")), occ_flip)
			slot = null
	if slot != null and slot["name"] != key:
		# Different character in this slot — replace (held a moment: if the
		# script shows them elsewhere next, they slide there)
		_displace(pos)
		slot = null
	if slot == null:
		var node := _make_portrait(char_name, expr, pos)
		node.set_meta("flip_x", -1.0 if should_flip else 1.0)
		_slots[pos] = {"name": key, "expr": expr, "node": node, "asked": asked_pos}
	else:
		# Same character in this slot — just update expression. No new
		# portrait node, no duplicate, no fade-in.
		_update_expr(slot["node"], char_name, expr)
		slot["expr"] = expr
		# (2026-11-09) the script now places them HERE: a later `hide center`
		# is not about them (vol 7 ch5: Finn shown at centre, re-shown at
		# right beside Kai, then hidden by the script's hide of the empty
		# centre two lines into his scene)
		slot["asked"] = asked_pos
		# Allow scene-JSON facing to re-flip an existing portrait
		# without recreating it (char turns to face away mid-scene).
		slot["node"].set_meta("flip_x", -1.0 if should_flip else 1.0)


func update_expression(char_name: String, expr: String) -> void:
	var key := char_key(char_name)
	for pos: String in _slots:
		var slot = _slots[pos]
		if slot != null and slot["name"] == key:
			_update_expr(slot["node"], char_name, expr)
			slot["expr"] = expr


func hide_at(pos: String) -> void:
	var slot = _slots.get(pos)
	if slot == null and bg_is_3d and pos == "center":
		# (2026-11-09) over a 3D set a "center" show stands at an edge slot
		# (show_character), so `hide center` found nothing and the portrait
		# stayed up: hide the one the script put at centre
		for p: String in _slots:
			var s2 = _slots[p]
			if s2 != null and String((s2 as Dictionary).get("asked", "")) == "center":
				pos = p
				slot = s2
				break
	if slot != null:
		_displace(pos)


## (2026-11-09) A portrait leaving a slot fades out but is held for
## DISPLACE_LINES text lines: shown again in that time (a hide-and-reshow,
## a solo shot opening into a two-shot, a held show) it comes back from
## where it stood instead of popping in anew.
const DISPLACE_LINES := 2
var _displaced: Dictionary = {}      # key -> {node, slot, pos, lines}

func _displace(pos: String) -> void:
	var s = _slots.get(pos)
	_slots[pos] = null
	if s == null:
		return
	var sd: Dictionary = s
	var nd_v: Variant = sd.get("node")
	if nd_v == null or not is_instance_valid(nd_v):
		return
	var nd: Control = nd_v
	var k: String = String(sd.get("name", ""))
	if _displaced.has(k):
		var old: Variant = (_displaced[k] as Dictionary).get("node")
		if old != null and is_instance_valid(old) and old != nd:
			(old as Control).queue_free()
	nd.set_meta("fading", true)
	nd.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tw := nd.create_tween()
	tw.tween_property(nd, "modulate:a", 0.0, 0.35)
	nd.set_meta("fade_tw", tw)
	_displaced[k] = {"node": nd, "slot": sd, "pos": pos, "lines": 0}


func _move_into(mc: Control, sd: Dictionary, from_pos: String, pos: String, asked_pos: String,
		char_name: String, expr: String, should_flip: bool) -> void:
	var occupant = _slots.get(pos)
	if occupant != null and occupant != sd:
		_displace(pos)
	var from_x: float = _slot_pos(from_pos).x + (float(mc.get_meta("slide_x")) if mc.has_meta("slide_x") else 0.0)
	mc.set_meta("slide_x", from_x - _slot_pos(pos).x)
	mc.set_meta("pos", pos)
	if mc.has_meta("fade_tw"):
		var ft: Variant = mc.get_meta("fade_tw")
		if ft != null and ft is Tween and (ft as Tween).is_valid():
			(ft as Tween).kill()
		mc.remove_meta("fade_tw")
	if mc.has_meta("fading"):
		mc.remove_meta("fading")
		var back := mc.create_tween()
		back.tween_property(mc, "modulate:a", 1.0, 0.3)
	sd["asked"] = asked_pos
	_slots[pos] = sd
	if from_pos != pos:
		print("[CharLayer] %s slides %s -> %s" % [char_key(char_name), from_pos, pos])
	_update_expr(mc, char_name, expr)
	sd["expr"] = expr
	mc.set_meta("flip_x", -1.0 if should_flip else 1.0)


## A line has played: portraits held longer than DISPLACE_LINES go.
func _tick_displaced() -> void:
	for k: Variant in _displaced.keys():
		var d: Dictionary = _displaced[k]
		d["lines"] = int(d.get("lines", 0)) + 1
		if int(d["lines"]) > DISPLACE_LINES:
			var nd: Variant = d.get("node")
			if nd != null and is_instance_valid(nd):
				(nd as Control).queue_free()
			_displaced.erase(k)


func _clear_displaced() -> void:
	for k: Variant in _displaced.keys():
		var nd: Variant = (_displaced[k] as Dictionary).get("node")
		if nd != null and is_instance_valid(nd):
			(nd as Control).queue_free()
	_displaced.clear()


func hide_all(fade: bool = false) -> void:
	_spoke.clear()
	# Scene transitions hard-clear portraits immediately — on
	# scene/chapter change we drop everything in the same frame so
	# the next scene starts clean instead of overlapping a
	# half-faded prior portrait with new dialogue. (The change happens
	# under the engine's veil or transition cover, so the eye never
	# sees the drop.) A script's own `hide` in the middle of a scene
	# FADES (2026-11-05, the user: "the hard cuts and disappearances
	# feel weird in spots").
	if not fade:
		_clear_displaced()
	for pos: String in _slots:
		var slot = _slots.get(pos)
		if slot != null:
			var node: Control = slot["node"]
			if is_instance_valid(node):
				if fade:
					_displace(pos)
				else:
					node.queue_free()
			_slots[pos] = null


# Returns true if a portrait for this character is currently in
# any of the three slots. Used by GameEngine._ensure_portrait to
# auto-spawn a portrait the first time a say / think directive
# fires for a character that the scene never `show`d explicitly.
# (Pattern hits 100+ existing scenes where the POV character
# speaks via say/think but is never shown — the user's authorial
# intent is that the POV character is visible + idle.)
func has_character(char_name: String) -> bool:
	var key := char_key(char_name)
	for pos: String in _slots:
		var slot = _slots[pos]
		if slot != null and slot["name"] == key:
			return true
	return false


# Pick the first empty slot in center → right → left preference.
# Falls back to "center" if every slot is occupied (caller's
# show_character will then replace whatever is there).
func first_empty_slot() -> String:
	for pos in ["center", "right", "left"]:
		if _slots[pos] == null:
			return pos
	return "center"


# Snapshot of every active 3D-portrait slot — used by the VN
# portrait-debug overlay (Esc with a 3D bg active). Each entry:
#   { "pos": "center"|"left"|"right",
#     "name": canonical key (e.g. "sam"),
#     "expr": current expression,
#     "portrait3d": SubViewportContainer (Portrait3D instance),
#     "glb_path": String — the GLB the portrait was loaded from }
# Skips slots whose wrapper.kind != "portrait3d" — PNG/composition/
# placeholder portraits don't have 3D controls.
func get_active_portrait3d_list() -> Array:
	var out: Array = []
	for pos: String in _slots:
		var slot = _slots[pos]
		if slot == null:
			continue
		var wrapper: Node = slot.get("node")
		if wrapper == null or not is_instance_valid(wrapper):
			continue
		if not wrapper.has_meta("kind"):
			continue
		if wrapper.get_meta("kind") != "portrait3d":
			continue
		if not wrapper.has_meta("portrait3d"):
			continue
		var p3d: Node = wrapper.get_meta("portrait3d")
		if p3d == null or not is_instance_valid(p3d):
			continue
		var glb_path: String = ""
		if "_loaded_glb_path" in p3d:
			glb_path = p3d._loaded_glb_path
		out.append({
			"pos": pos,
			"name": slot["name"],
			"expr": slot.get("expr", ""),
			"portrait3d": p3d,
			"glb_path": glb_path,
		})
	return out


func activate_speaker(char_name: String) -> void:
	# Empty char_name (called from narrate) → nobody is the active
	# speaker, so all portraits recede to the inactive state. This
	# lets the camera pull back during third-person narration instead
	# of leaving the last speaker on the screen as "main".
	var key := char_key(char_name)
	_active_speaker_key = key
	# Find which slot the active speaker occupies so a centre portrait
	# can turn to face them (left/right slots keep their fixed inward
	# facing, set at show time).
	var active_pos: String = ""
	if key != "":
		for pos: String in _slots:
			var slot = _slots[pos]
			if slot != null and char_key(str(slot["name"])) == key:
				active_pos = pos
				break
	_reface_center(active_pos)
	for pos: String in _slots:
		var slot = _slots[pos]
		if slot == null:
			continue
		# Skip portraits that are currently fading out — their fade
		# tween writes modulate:a, and overlaying a modulate (rgba)
		# tween here resurrects them visibly before queue_free fires,
		# producing ghost portraits in the next scene.
		var node: Control = slot["node"]
		if node.has_meta("fading"):
			continue
		var is_active: bool   = (key != "" and char_key(str(slot["name"])) == key)
		# Narration (empty speaker) → there's no "other" to recede from,
		# so keep every figure in full colour. Only crush a portrait to
		# the recede state when SOMEONE ELSE is actively speaking. The
		# recede is a gentle cool dim now, not the old dead-gray ghost.
		var narrating: bool = (key == "")
		var target_mod: Color
		var target_scale: float
		if is_active or narrating:
			target_mod   = Color(1.0, 1.0, 1.0, ACTIVE_ALPHA if is_active else 0.98)
			target_scale = ACTIVE_SCALE if is_active else 1.0
			# Active speaker sits in front of any overlapping cutout.
			node.z_index = 1 if is_active else 0
		else:
			target_mod   = Color(0.74, 0.77, 0.84, INACTIVE_ALPHA)
			target_scale = INACTIVE_SCALE
			node.z_index = 0
		# (pass 380) A 3D figure's shader threw every modulate away until
		# now, so the listener's dim (and its 55 % alpha: the room showing
		# through a figure with no card behind it) has never been seen on
		# the painted cast. The shader keeps modulate now, for the fades;
		# the look the cast has had stays as it was — no dim, fully solid.
		# Whether a listener should recede is the user's call.
		if node.has_meta("portrait3d"):
			target_mod = Color(1.0, 1.0, 1.0, 1.0)
		node.pivot_offset = Vector2(SPRITE_W * 0.5, SPRITE_H * 0.5)
		# Target figure_holder (not the wrapper) so the dimming only
		# affects the figure — the static backdrop and scrim behind it
		# stay at full strength, giving the inactive speaker a solid
		# visual ground instead of bleeding through to the scene bg.
		var target: Node = node.get_meta("figure_holder") if node.has_meta("figure_holder") else node
		var tw := node.create_tween()
		tw.set_parallel(true)
		tw.tween_property(target, "modulate", target_mod, 0.25)
		tw.tween_property(node, "scale", Vector2(target_scale, target_scale), 0.25)


# ── Portrait direction (draft 1 · 2026-10-01) ───────────────────────
# Every line picks a shot for each 3D hero on screen: the speaker by
# the line's charge, the mood and their standing; listeners a size
# wider; narration on the bust. PortraitDirector holds the grammar;
# a [portrait:…] directive on the line overrides the speaker's shot.
var _portrait_override: Dictionary = {}
var _last_speaker_key: String = ""
var _shot_memory: Dictionary = {}      # char key → {size, score}


var _scene_light: Dictionary = {}      # Background3D.get_scene_light(), pushed by GameEngine


func set_scene_light(light: Dictionary) -> void:
	_scene_light = light


func set_portrait_override(arg: String) -> void:
	_portrait_override = PortraitDirector.parse_override(arg)


## GameEngine calls this on every narrate / say / think line, after
## update_expression and activate_speaker. kind is the line's node type:
## a spoken line plays at talking distance, a thought (or narration over
## one person alone) close — PortraitDirector.register().
## (2026-11-09, the user: "characters aren't turning to face the character
## they are talking to when there are three of them on screen at once.")
## The edge slots face inward and a centre LISTENER turns to the speaker —
## but a centre SPEAKER faced forward, out at the reader, whoever the line
## was for. They face the one they are talking to now: a character named in
## the line ("Ben, hand me that"), else the last other person who spoke and
## is still on screen (the exchange they are in). Nobody to turn to (the
## first line of a scene, a line to the room) → forward, as before.
var _spoke: Array[String] = []          # who spoke, oldest first (say lines)


func _face_addressee(speaker: String, text: String) -> void:
	var cast: Dictionary = {}           # key → slot
	for pos: String in _slots:
		var slot = _slots[pos]
		if slot == null or not is_instance_valid(slot["node"]) or (slot["node"] as Control).has_meta("fading"):
			continue
		cast[char_key(str(slot["name"]))] = pos
	if String(cast.get(speaker, "")) != "center":
		return                           # an edge speaker already faces inward
	var target: String = ""
	var low: String = " " + text.to_lower() + " "
	for k: String in cast:
		if k == speaker or k.length() < 3:
			continue
		var name_rx := RegEx.create_from_string("[^a-z]" + k.replace("_", " ") + "[^a-z]")
		if name_rx != null and name_rx.search(low) != null:
			target = String(cast[k])
			break
	if target == "":
		for i in range(_spoke.size() - 1, -1, -1):
			var k2: String = _spoke[i]
			if k2 != speaker and cast.has(k2):
				target = String(cast[k2])
				break
	if target != "left" and target != "right":
		return
	var node: Control = (_slots["center"] as Dictionary)["node"]
	var flip: bool = _compute_flip(speaker, "center", target)
	if _resolve_portrait_3d_glb(speaker) != "":
		flip = not flip                  # the 3D-render inversion (see show_character)
	node.set_meta("flip_x", -1.0 if flip else 1.0)


func direct_line(char_name: String, text: String, expr: String, kind: String = "say") -> void:
	_tick_displaced()
	var speaker: String = char_key(char_name) if char_name != "" else ""
	if kind == "say" and speaker != "":
		_face_addressee(speaker, text)
		_spoke.erase(speaker)
		_spoke.append(speaker)
	var present: int = 0
	for pos_p: String in _slots:
		var slot_p = _slots[pos_p]
		if slot_p != null and is_instance_valid(slot_p["node"]) and not (slot_p["node"] as Control).has_meta("fading"):
			present += 1
	var reg: String = PortraitDirector.register(kind, present)
	var entries: Array = []
	for pos: String in _slots:
		var slot = _slots[pos]
		if slot == null:
			continue
		var node: Control = slot["node"]
		if not is_instance_valid(node) or node.has_meta("fading") or not node.has_meta("portrait3d"):
			continue
		var p3d: Node = node.get_meta("portrait3d")
		if p3d == null or not is_instance_valid(p3d) or not p3d.has_method("set_shot"):
			continue
		entries.append({"key": char_key(str(slot["name"])), "p3d": p3d, "node": node})
	var speaker_size: String = "mcu" if reg == "intimate" else "wide"
	# the speaker first, so listeners can size off them
	for e_v: Variant in entries:
		var e: Dictionary = e_v
		if String(e["key"]) != speaker or speaker == "":
			continue
		var p3d: Node = e["p3d"]
		var mem: Dictionary = _shot_memory.get(speaker, {})
		var glb_path: String = String(p3d.get("_loaded_glb_path"))
		var mood: String = String(p3d.get("_mood_id"))
		var pick: Dictionary = PortraitDirector.choose({
			"role": "speaker", "mood": mood if mood != "" else expr, "text": text,
			"glb": glb_path.get_file().get_basename(),
			"prev_size": String(mem.get("size", "")), "prev_score": int(mem.get("score", 0)),
			"prev_register": String(mem.get("register", reg)), "register": reg,
			"same_speaker": speaker == _last_speaker_key, "override": _portrait_override,
		})
		speaker_size = String(pick["size"])
		# a new take inside the shot's ranges each time the speaker starts
		# or the shot changes; a held shot keeps its take
		var take: int = -1 if String(pick.get("why", "")) == "holding" else absi(hash(speaker + "|" + text))
		if not _scene_light.is_empty():
			p3d.call("set_scene_light", _scene_light)
		p3d.call("set_shot", speaker_size, String(pick["angle"]), take)
		(e["node"] as Control).set_meta("shot_size", speaker_size)
		_shot_memory[speaker] = {"size": speaker_size, "score": int(pick.get("score", 0)), "register": reg}
	for e_v: Variant in entries:
		var e: Dictionary = e_v
		var k: String = String(e["key"])
		if speaker != "" and k == speaker:
			continue
		var role: String = "narration" if speaker == "" else "listener"
		var pick2: Dictionary = PortraitDirector.choose({"role": role, "speaker_size": speaker_size, "register": reg})
		var p3d2: Node = e["p3d"]
		if not _scene_light.is_empty():
			p3d2.call("set_scene_light", _scene_light)
		p3d2.call("set_shot", String(pick2["size"]), String(pick2["angle"]))
		(e["node"] as Control).set_meta("shot_size", String(pick2["size"]))
		_shot_memory.erase(k)        # a listener who speaks next starts fresh
	_last_speaker_key = speaker
	_portrait_override = {}


# A centre portrait turns to face whoever is speaking: speaker on the
# left → centre faces left; speaker on the right → centre faces right;
# speaker IS the centre, or narration (no speaker) → centre faces
# forward. Left/right slots keep the fixed inward facing set at show
# time. Reuses _compute_flip so the natural-orientation + CHAR_FACING
# rules stay consistent with the scene-JSON `facing` path. The flip is
# read every frame in _process via the "flip_x" meta, so just updating
# the meta re-orients the figure next frame.
func _reface_center(active_pos: String) -> void:
	var center = _slots.get("center")
	if center == null:
		return
	var node: Control = center["node"]
	if not is_instance_valid(node) or node.has_meta("fading"):
		return
	var desired: String
	match active_pos:
		"left":  desired = "left"
		"right": desired = "right"
		_:       desired = "forward"
	var ckey := char_key(str(center["name"]))
	var flip: bool = _compute_flip(ckey, "center", desired)
	# Same 3D-render inversion as show_character (see there).
	if _resolve_portrait_3d_glb(ckey) != "":
		flip = not flip
	node.set_meta("flip_x", -1.0 if flip else 1.0)


func get_pos_for_char(char_name: String) -> String:
	var key := char_key(char_name)
	for pos: String in _slots:
		var slot = _slots[pos]
		if slot != null and slot["name"] == key:
			return pos
	return "center"


# ── Portrait construction ─────────────────────────────────────────────────────

# Fuzzy-static backdrop — dark warm noise that sits behind every
# portrait so the scene bg doesn't bleed through when the figure's
# alpha drops (inactive speaker, fading out, etc.). 64×64 tile of
# per-pixel random luminance in the 0.06-0.22 range with a slight
# warm tint, tiled across the slot. The tile is fixed once at
# instantiation — no per-frame work.
const _STATIC_TILE_SIZE: int = 64
const _STATIC_LUM_MIN: float = 0.06
const _STATIC_LUM_MAX: float = 0.22
const _STATIC_WARM_TINT: Color = Color(1.08, 0.96, 0.84)

func _make_static_backdrop() -> TextureRect:
	return _make_backdrop("static")


# Per-portrait backdrop registry — Debug overlay swaps via
# set_portrait_backdrop(char_key, kind). Each branch returns a
# TextureRect anchored to the wrapper's full rect so it sits
# BEHIND the figure_holder.
func _make_backdrop(kind: String) -> TextureRect:
	var tr := TextureRect.new()
	tr.stretch_mode  = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	tr.expand_mode   = TextureRect.EXPAND_IGNORE_SIZE
	tr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	tr.mouse_filter  = Control.MOUSE_FILTER_IGNORE
	var size: int = _STATIC_TILE_SIZE
	var img: Image = Image.create(size, size, false, Image.FORMAT_RGBA8)
	match kind:
		"void":
			img.fill(Color(0.02, 0.02, 0.03, 1.0))
		"warm_glow":
			# Radial warm sodium falloff
			for y in size:
				for x in size:
					var dx: float = (float(x) / size - 0.5) * 2.0
					var dy: float = (float(y) / size - 0.5) * 2.0
					var r: float = clamp(1.0 - sqrt(dx*dx + dy*dy), 0.0, 1.0)
					img.set_pixel(x, y, Color(
						0.10 + r * 0.85, 0.06 + r * 0.55, 0.04 + r * 0.20, 1.0))
		"cool_blue":
			for y in size:
				for x in size:
					var dx2: float = (float(x) / size - 0.5) * 2.0
					var dy2: float = (float(y) / size - 0.5) * 2.0
					var r2: float = clamp(1.0 - sqrt(dx2*dx2 + dy2*dy2), 0.0, 1.0)
					img.set_pixel(x, y, Color(
						0.05 + r2 * 0.18, 0.08 + r2 * 0.32, 0.18 + r2 * 0.62, 1.0))
		"crt_scanlines":
			# Dark with horizontal alternating bands — reads as a CRT
			for y in size:
				var band: float = 0.06 if (y % 2 == 0) else 0.14
				for x in size:
					var jitter: float = (randf() - 0.5) * 0.04
					img.set_pixel(x, y, Color(
						band + jitter * 0.4,
						band + jitter * 0.6,
						band + jitter * 0.2,
						1.0))
		"gradient_sunset":
			for y in size:
				var t: float = float(y) / float(size - 1)
				var rr: float = lerp(0.62, 0.18, t)
				var gg: float = lerp(0.32, 0.14, t)
				var bb: float = lerp(0.20, 0.30, t)
				for x in size:
					img.set_pixel(x, y, Color(rr, gg, bb, 1.0))
		"neon_grid":
			img.fill(Color(0.04, 0.04, 0.06, 1.0))
			# Draw faint magenta + cyan grid lines every 8 px
			for i in range(0, size, 8):
				for j in size:
					img.set_pixel(i, j, Color(0.62, 0.20, 0.74, 1.0))
					img.set_pixel(j, i, Color(0.20, 0.62, 0.74, 1.0))
		_: # "static" — the original fuzzy-warm noise (default)
			var span: float = _STATIC_LUM_MAX - _STATIC_LUM_MIN
			for y in size:
				for x in size:
					var n: float = _STATIC_LUM_MIN + randf() * span
					img.set_pixel(x, y, Color(
						n * _STATIC_WARM_TINT.r,
						n * _STATIC_WARM_TINT.g,
						n * _STATIC_WARM_TINT.b,
						1.0))
			tr.stretch_mode = TextureRect.STRETCH_TILE
	tr.texture = ImageTexture.create_from_image(img)
	return tr


# Swap THIS portrait's backdrop in place. Walks the wrapper for the
# matching slot and replaces the first TextureRect child (the backdrop
# is added BEFORE figure_holder in show_character).
func set_portrait_backdrop(char_name: String, kind: String) -> void:
	var key := char_key(char_name)
	for pos: String in _slots:
		var slot = _slots[pos]
		if slot == null or slot.get("name") != key:
			continue
		var wrapper: Node = slot.get("node")
		if wrapper == null or not is_instance_valid(wrapper):
			continue
		# Find existing backdrop (first TextureRect child without
		# the "figure" or "tint" meta).
		for child in wrapper.get_children():
			if child is TextureRect and not child.has_meta("frame"):
				child.queue_free()
				break
		var new_bd := _make_backdrop(kind)
		wrapper.add_child(new_bd)
		wrapper.move_child(new_bd, 0)
		print("[CharLayer] backdrop %s → %s" % [key, kind])
		return


# Set the bust tint for the current locale (GameEngine calls this on
# every "3d:" bg swap; "" resets to untinted). Applies immediately to
# every live bust and is inherited by busts spawned afterwards.
func set_locale_tint(preset_id: String) -> void:
	var t := Color.WHITE
	if preset_id != "":
		for k: String in LOCALE_BUST_TINTS:
			if preset_id.begins_with(k):
				t = LOCALE_BUST_TINTS[k]
				break
	if t == _locale_tint:
		return
	_locale_tint = t
	for ph_v in _bust_blinkers:
		var ph: Control = ph_v as Control
		if ph == null or not is_instance_valid(ph) or not ph.has_meta("bust_tex"):
			continue
		var btr: TextureRect = ph.get_meta("bust_tex") as TextureRect
		if btr != null and is_instance_valid(btr):
			btr.self_modulate = _locale_tint


# Debug overlay: small monospace label at the bottom of the portrait
# wrapper showing the resolved asset path. Lives above ALL other slot
# children (including the ASCII border) so it stays readable while
# debugging. Disabled by setting DEBUG_ASSET_OVERLAY=false at top.
func _add_asset_overlay(wrapper: Control, path: String) -> void:
	# Shorten the path — strip res:// and the long common prefix
	# so the label fits in the 300-wide slot.
	var short := path
	short = short.replace("res://assets/", "")
	short = short.replace("res://resources/substrates/compositions/", "comp/")
	# Bg backing so the text is legible over any portrait color.
	var bg := ColorRect.new()
	bg.color = Color(0.0, 0.0, 0.0, 0.72)
	bg.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	bg.offset_top = -18.0
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bg.z_index = 200   # above border + figure
	wrapper.add_child(bg)
	var lbl := Label.new()
	lbl.text = short
	lbl.add_theme_font_size_override("font_size", 12)
	lbl.add_theme_color_override("font_color", Color(0.95, 0.85, 0.55))
	lbl.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	lbl.add_theme_constant_override("outline_size", 2)
	lbl.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	lbl.offset_top = -16.0
	lbl.offset_left = 4.0
	lbl.offset_right = -4.0
	lbl.clip_text = true
	lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lbl.z_index = 201
	wrapper.add_child(lbl)


func _make_portrait(char_name: String, expr: String, pos: String) -> Control:
	var wrapper := Control.new()
	wrapper.clip_contents        = true
	wrapper.custom_minimum_size  = Vector2(SPRITE_W, SPRITE_H)
	wrapper.size                 = Vector2(SPRITE_W, SPRITE_H)
	wrapper.position             = _slot_pos(pos)
	wrapper.modulate.a           = 0.0

	var key       := char_key(char_name)
	var comp_path := PORTRAIT_COMP_ROOT + "portrait_" + key + ".json"
	# Clean face crop is the canonical "portrait slot" image. When it
	# exists we use it directly — face + torso, no card chrome around
	# the figure. Composition with full card art is a fallback for
	# characters that don't have a face crop yet.
	var face_png  := "%s%s_face.png" % [PORTRAIT_GALLERY_ROOT, key]
	var has_face  := FileAccess.file_exists(face_png) or ResourceLoader.exists(face_png)

	# Fuzzy-static backdrop — opaque dark warm noise (default). The
	# debug overlay can stamp a different backdrop kind into
	# VnDebugState.portrait_state — honour that here so the override
	# survives portrait respawn (advance / rewind doesn't reset it).
	# Lives BEHIND everything else in the slot so when the figure
	# dims (inactive speaker, alpha 0.55) the scene bg doesn't bleed
	# through. Lives outside `figure_holder` so activate_speaker's
	# modulate doesn't also dim the backdrop.
	var saved_backdrop_kind: String = ""
	var debug_state := get_node_or_null("/root/VnDebugState")
	if debug_state != null and debug_state.has_method("get_portrait_backdrop"):
		saved_backdrop_kind = String(debug_state.get_portrait_backdrop(key))
	# CUTOUT_MODE: skip the opaque backdrop + scrim so the figure is a
	# clean cutout over the scene. A debug-stamped backdrop still wins.
	if not CUTOUT_MODE or saved_backdrop_kind != "":
		if saved_backdrop_kind == "":
			wrapper.add_child(_make_static_backdrop())
		else:
			wrapper.add_child(_make_backdrop(saved_backdrop_kind))
		var scrim := ColorRect.new()
		scrim.color = SCRIM_COLOR
		scrim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		scrim.mouse_filter = Control.MOUSE_FILTER_IGNORE
		wrapper.add_child(scrim)

	# figure_holder is the layer activate_speaker modulates. Splitting
	# it from wrapper means the static backdrop stays full-strength
	# even when the figure recedes — visual ground for the dimmed
	# silhouette instead of bg bleed-through.
	var figure_holder := Control.new()
	figure_holder.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	figure_holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	wrapper.add_child(figure_holder)
	wrapper.set_meta("figure_holder", figure_holder)

	# tint_holder isolates expression tint from figure_holder.modulate
	# (which activate_speaker writes). They compose multiplicatively.
	# clip_contents so manually-positioned textures (face-zoom layout)
	# don't bleed outside the slot bounds.
	var tint_holder := Control.new()
	tint_holder.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	tint_holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tint_holder.clip_contents = true
	figure_holder.add_child(tint_holder)
	wrapper.set_meta("tint", tint_holder)

	var resolved_path := ""
	# ── PRIORITY 1: 3D GLB model (Portrait3D SubViewport) ──
	# When the character has a textured hero GLB, render it in 3D.
	# The viewport returns a Texture2D that we layout exactly like
	# any other portrait texture — drop-in compatible with the
	# expression-tint + face-bias-crop machinery below.
	var glb_path: String = _resolve_portrait_3d_glb(key)
	if glb_path != "":
		var is_demon: bool = _is_demon_glb(glb_path)
		print("[CharLayer] %s (key=%s): 3D PORTRAIT  %s%s" %
			[char_name, key, glb_path, "  [DEMON]" if is_demon else ""])
		var p3d: SubViewportContainer = PORTRAIT_3D_SCENE.instantiate()
		p3d.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		p3d.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tint_holder.add_child(p3d)
		# Defer the load so the SubViewport is in-tree first. For
		# demons, also flip the digital-static shader on AFTER the
		# load (the static lays on TOP of the rendered figure).
		p3d.call_deferred("load_character", glb_path, expr)
		if is_demon:
			p3d.call_deferred("set_demon_mode", true)
		# Restore any user-stamped debug overrides for THIS char from
		# VnDebugState. Queued AFTER load_character so the material,
		# light nodes, and camera all exist before we write to them.
		# Godot's deferred queue preserves call order within a frame.
		var dbg := get_node_or_null("/root/VnDebugState")
		if dbg != null and dbg.has_method("apply_portrait_state"):
			dbg.call_deferred("apply_portrait_state", key, p3d)
		wrapper.set_meta("kind", "portrait3d")
		wrapper.set_meta("portrait3d", p3d)
		# Subtle expression tint compositions on top of the 3D
		# render — same EXPR_TINTS table the PNG path uses
		_apply_texture_tint(wrapper, expr)
		resolved_path = glb_path
	elif _special_2d.has(key):
		var sp: String = String(_special_2d[key])
		var stex: Texture2D = load(sp) as Texture2D if ResourceLoader.exists(sp) else null
		if stex == null and FileAccess.file_exists(sp):
			var simg: Image = Image.load_from_file(sp)
			if simg != null and not simg.is_empty():
				stex = ImageTexture.create_from_image(simg)
		if stex != null:
			print("[CharLayer] %s (key=%s): SPECIAL 2D   %s" % [char_name, key, sp])
			var str_ := TextureRect.new()
			str_.texture = stex
			str_.mouse_filter = Control.MOUSE_FILTER_IGNORE
			tint_holder.add_child(str_)
			_layout_portrait_texture(str_, stex)
			wrapper.set_meta("kind", "texture")
			resolved_path = sp
	elif not has_face and FileAccess.file_exists(comp_path):
		print("[CharLayer] %s (key=%s): COMPOSITION  %s" % [char_name, key, comp_path])
		var comp := Control.new()
		comp.set_script(ASCII_COMPOSITION_SCRIPT)
		comp.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		comp.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tint_holder.add_child(comp)
		comp.call_deferred("load_composition", "portrait_" + key)
		wrapper.set_meta("kind", "composition")
		_apply_texture_tint(wrapper, expr)
		resolved_path = comp_path
	else:
		var resolved := _resolve_portrait_texture_verbose(key, expr)
		var tex: Texture2D = resolved["texture"]
		var path: String   = resolved["path"]
		if tex != null:
			print("[CharLayer] %s (key=%s): TEXTURE      %s  [%dx%d]" %
				[char_name, key, path, int(tex.get_size().x), int(tex.get_size().y)])
			var tr := TextureRect.new()
			tr.texture       = tex
			tr.mouse_filter  = Control.MOUSE_FILTER_IGNORE
			tint_holder.add_child(tr)
			# Manually compute scale + position to fill the slot with
			# the source — always COVER (no letterbox), with a face-bias
			# vertical alignment so tall full-body images show head +
			# torso instead of cropping the head off. See
			# _layout_portrait_texture for the math.
			_layout_portrait_texture(tr, tex)
			wrapper.set_meta("kind", "texture")
			if not _has_expr_png(key, expr):
				_apply_texture_tint(wrapper, expr)
			resolved_path = path
		else:
			# Nothing matched — log the full tried-list ONCE per key per
			# session (the list is ~40 lines; repeating it every time the
			# same asset-less character re-enters buried real errors in
			# the playtest log). Later appearances get the one-liner.
			print("[CharLayer] %s (key=%s): PLACEHOLDER  no asset found" % [char_name, key])
			if not _placeholder_logged.has(key):
				_placeholder_logged[key] = true
				for tried in resolved["tried"]:
					print("    tried: %s" % tried)
			tint_holder.queue_free()
			wrapper.remove_meta("tint")
			var bust_ph := _make_placeholder(char_name, expr)
			wrapper.add_child(bust_ph)
			wrapper.set_meta("bust_ph", bust_ph)
			wrapper.set_meta("kind", "placeholder")
			resolved_path = "PLACEHOLDER (procedural bust)"

	# Asset-path overlay — a small label at the bottom of the slot
	# showing the file path the engine loaded. Sits ABOVE everything
	# else so it stays visible while debugging asset assignments.
	# Toggle via DEBUG_ASSET_OVERLAY (top of file) once you're done.
	if DEBUG_ASSET_OVERLAY:
		_add_asset_overlay(wrapper, resolved_path)

	# ── ASCII frame around the portrait — skipped in CUTOUT_MODE
	# (the modern-VN look has no box/border around the figure).
	if not CUTOUT_MODE:
		_make_border(wrapper, char_name)

	# Tag the wrapper with its slot + character identity for
	# lookups on dismiss / re-show.
	wrapper.set_meta("pos", pos)
	wrapper.set_meta("char", char_name)

	add_child(wrapper)
	# Entrance: fade + a short rise (12px) so a character arrives with
	# a breath instead of materializing in place. _process writes
	# wrapper.position absolutely every frame (idle bob), so the rise
	# rides an "entrance_y" meta that the bob math composes in.
	wrapper.set_meta("entrance_y", 12.0)
	var tw := wrapper.create_tween()
	tw.set_parallel(true)
	tw.tween_property(wrapper, "modulate:a", 1.0, 0.35)\
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tw.tween_method(func(v: float) -> void:
		if is_instance_valid(wrapper):
			wrapper.set_meta("entrance_y", v), 12.0, 0.0, 0.35)\
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	return wrapper


func _update_expr(wrapper: Control, char_name: String, expr: String) -> void:
	var kind: String = wrapper.get_meta("kind") if wrapper.has_meta("kind") else "placeholder"
	var key  := char_key(char_name)
	if kind == "portrait3d":
		# Forward the new expression to Portrait3D — the mood table
		# inside Portrait3D.gd drives the camera + lighting + motion
		# response. We still layer the subtle EXPR_TINTS modulate on
		# top of the 3D render so colour reads stay consistent with
		# the PNG path.
		var p3d: SubViewportContainer = null
		if wrapper.has_meta("portrait3d"):
			p3d = wrapper.get_meta("portrait3d") as SubViewportContainer
		if p3d != null and p3d.has_method("set_expression"):
			p3d.set_expression(expr)
		_apply_texture_tint(wrapper, expr)
	elif kind == "composition":
		_apply_texture_tint(wrapper, expr)
	elif kind == "texture":
		var tint_holder: Control = (wrapper.get_meta("tint") if wrapper.has_meta("tint") else null) as Control
		if tint_holder != null:
			var tr := tint_holder.get_child(0) as TextureRect
			var new_tex := _resolve_portrait_texture(key, expr)
			if new_tex != null and tr != null:
				tr.texture = new_tex
				# Relayout — new texture may be a different aspect.
				_layout_portrait_texture(tr, new_tex)
		if _has_expr_png(key, expr):
			if tint_holder != null:
				tint_holder.modulate = Color.WHITE
		else:
			_apply_texture_tint(wrapper, expr)
	else:
		# Procedural bust — swap in the face for the new expression.
		# (The old code read wrapper.get_child(0), which is the static
		# backdrop, so placeholder expressions silently never updated.)
		if wrapper.has_meta("bust_ph"):
			var ph: Control = wrapper.get_meta("bust_ph") as Control
			if ph != null and is_instance_valid(ph) and ph.has_meta("bust_tex"):
				var btr: TextureRect = ph.get_meta("bust_tex") as TextureRect
				var bcol: Color = ph.get_meta("bust_col") if ph.has_meta("bust_col") else _char_color(char_name)
				btr.texture = BUST_PORTRAIT.texture(key, expr, bcol)
				if ph.has_meta("bust_shadow"):
					var bsh: TextureRect = ph.get_meta("bust_shadow") as TextureRect
					if bsh != null and is_instance_valid(bsh):
						bsh.texture = btr.texture
				ph.set_meta("bust_expr", expr)


const PORTRAIT_GALLERY_ROOT := "res://assets/gallery/"


# Texture lookup chain — every plausible path the user might have
# placed art at, in preference order. Diagnostic mode is on (verbose
# resolver below) so the Godot console shows exactly which path was
# chosen per character — if a char shows up as PLACEHOLDER, the
# console lists every path that was tried so you know what to name
# the asset.
#
# Order, most-canonical first:
#   1.  gallery/<char>_face.png            ← face+torso crop, ideal slot
#   2.  gallery/portrait_<char>_face.png   ← card-style face frame
#   3.  gallery/portrait_<char>_0.png      ← first animation frame
#   4.  gallery/<char>.png                 ← gallery card (canonical)
#   5.  gallery/<char>.jpg                 ← gallery card jpg variant
#   6.  gallery/<char>_portrait.png        ← alternative naming
#   7.  gallery/<char>_clean.png           ← already-used "clean" suffix
#   8.  gallery/<char>_neutral.png         ← matches scene expr default
#   9.  characters/<char>/<char>_<expr>.png ← old per-expression
#  10.  characters/<char>/<char>_neutral.png ← old neutral
#  11.  characters/<char>.png              ← flat alternative
#  12.  portraits/<char>.png               ← if you keep a separate dir
#
# Stretch logic moved into _layout_portrait_texture below — always
# COVER (no letterbox), top-biased vertically so tall body shots show
# head + torso instead of cropping the face off.
func _resolve_portrait_texture_verbose(key: String, expr: String) -> Dictionary:
	var tried: Array[String] = [
		"%s%s_face.png" % [PORTRAIT_GALLERY_ROOT, key],
		"%sportrait_%s_face.png" % [PORTRAIT_GALLERY_ROOT, key],
		"%sportrait_%s_0.png" % [PORTRAIT_GALLERY_ROOT, key],
		"%s%s.png" % [PORTRAIT_GALLERY_ROOT, key],
		"%s%s.jpg" % [PORTRAIT_GALLERY_ROOT, key],
		"%s%s_portrait.png" % [PORTRAIT_GALLERY_ROOT, key],
		"%s%s_clean.png" % [PORTRAIT_GALLERY_ROOT, key],
		"%s%s_neutral.png" % [PORTRAIT_GALLERY_ROOT, key],
		"%s%s/%s_%s.png" % [PORTRAIT_TEX_ROOT, key, key, expr],
		"%s%s/%s_neutral.png" % [PORTRAIT_TEX_ROOT, key, key],
		"%s%s/%s_happy.png" % [PORTRAIT_TEX_ROOT, key, key],
		"%s%s/%s_serious.png" % [PORTRAIT_TEX_ROOT, key, key],
		"%s%s/%s_tired.png" % [PORTRAIT_TEX_ROOT, key, key],
		"%s%s/%s_sad.png" % [PORTRAIT_TEX_ROOT, key, key],
		"%s%s/%s_surprised.png" % [PORTRAIT_TEX_ROOT, key, key],
		"%s%s.png" % [PORTRAIT_TEX_ROOT, key],
		"res://assets/portraits/%s.png" % [key],
	]
	# bulk_intake puts disambiguation per-volume subdirs:
	# assets/characters/vol5/<char>/<char>_<expr>.png etc. The engine
	# doesn't know the current scene's vol, so try all of them.
	for v in [5, 6, 7, 1, 2]:
		tried.append("%svol%d/%s/%s_%s.png" % [PORTRAIT_TEX_ROOT, v, key, key, expr])
		tried.append("%svol%d/%s/%s_neutral.png" % [PORTRAIT_TEX_ROOT, v, key, key])
		tried.append("%svol%d/%s/%s_happy.png" % [PORTRAIT_TEX_ROOT, v, key, key])
		tried.append("%svol%d/%s/%s_serious.png" % [PORTRAIT_TEX_ROOT, v, key, key])
		tried.append("%svol%d/%s/%s.png" % [PORTRAIT_TEX_ROOT, v, key, key])
	for path: String in tried:
		var t := _load_texture_with_fallback(path)
		if t != null:
			return {"texture": t, "path": path, "tried": tried}
	# Fuzzy fallback — scan gallery/ for any file whose stem contains the
	# key (case-insensitive). Catches naming variants like
	# johnfrank_face.png when key=john, sam_miller_neutral.png when
	# key=sam_miller, etc.
	var fuzzy := _find_in_gallery_index(key)
	if fuzzy["texture"] != null:
		tried.append(fuzzy["path"] + "  (fuzzy)")
		return {"texture": fuzzy["texture"], "path": fuzzy["path"], "tried": tried}
	return {"texture": null, "path": "", "tried": tried}


# Lazy-built case-insensitive index of every PNG/JPG in assets/gallery/.
# Used by the fuzzy fallback in _resolve_portrait_texture_verbose. Keyed
# by lowercase filename stem; value is the full res:// path.
static var _gallery_index: Dictionary = {}
static var _gallery_index_built: bool = false

func _build_gallery_index() -> void:
	if _gallery_index_built:
		return
	_gallery_index_built = true
	# Scan gallery/ flat, then characters/ recursively up to 2 levels
	# deep (catches characters/<char>/ AND characters/vol<N>/<char>/).
	_scan_dir_for_index(PORTRAIT_GALLERY_ROOT, 0, 1)
	_scan_dir_for_index(PORTRAIT_TEX_ROOT, 0, 2)
	print("[CharLayer] asset index built · %d entries" % _gallery_index.size())


func _scan_dir_for_index(path: String, depth: int, max_depth: int) -> void:
	var dir := DirAccess.open(path)
	if dir == null:
		return
	dir.list_dir_begin()
	var fn := dir.get_next()
	while fn != "":
		var full := path + fn
		if dir.current_is_dir():
			if depth < max_depth and fn != "." and fn != "..":
				_scan_dir_for_index(full + "/", depth + 1, max_depth)
		else:
			var lower := fn.to_lower()
			if lower.ends_with(".png") or lower.ends_with(".jpg") or lower.ends_with(".jpeg"):
				var stem := lower.get_basename()
				# Don't overwrite earlier hits — first match (gallery) wins.
				if not _gallery_index.has(stem):
					_gallery_index[stem] = full
		fn = dir.get_next()


func _find_in_gallery_index(key: String) -> Dictionary:
	_build_gallery_index()
	var k := key.to_lower()
	# Prefer canonical suffixes if any stem matches them exactly.
	var preferred := [k + "_face", k + "_portrait", k + "_clean",
					k, "portrait_" + k + "_face", "portrait_" + k + "_0",
					"portrait_" + k, k + "_neutral"]
	for stem: String in preferred:
		if stem in _gallery_index:
			var path: String = _gallery_index[stem]
			var t := _load_texture_with_fallback(path)
			if t != null:
				return {"texture": t, "path": path}
	# Substring fallback — any filename whose stem CONTAINS the key.
	# Sorted by stem length asc so the closest match wins (e.g.
	# "john" matches "johnfrank" before "johnfrank_face_cutout").
	#
	# GUARDED (2026-08-02 audit) · the raw substring scan put the
	# WRONG ART on real characters: "tem" (945 lines · Vol 7's lead)
	# matched Temperance the tarot card, "lena" matched
	# soLENAde_garden's gauntlet board, "per"/"em" matched the
	# Emperor, "man" the Hanged Man, "judge" Judgement, "jo" John.
	# Two rules close the class:
	#   1. keys shorter than 5 chars never fuzzy-match (the exact-
	#      stem list above still serves them);
	#   2. a match must start at a WORD BOUNDARY (stem start or right
	#      after _ or -), so an interior hit like soLENAde can never
	#      claim a character again.
	# A key with no legitimate art falls through to its procedural
	# bust, which is correct — a hash-face is honest, a tarot card
	# in a dialogue slot is not.
	if k.length() < 5:
		return {"texture": null, "path": ""}
	var candidates: Array = []
	for stem in _gallery_index:
		var at := String(stem).find(k)
		while at != -1:
			if at == 0 or String(stem)[at - 1] == "_" or String(stem)[at - 1] == "-":
				candidates.append(stem)
				break
			at = String(stem).find(k, at + 1)
	candidates.sort_custom(func(a, b): return a.length() < b.length())
	for stem: String in candidates:
		var path: String = _gallery_index[stem]
		var t := _load_texture_with_fallback(path)
		if t != null:
			return {"texture": t, "path": path}
	return {"texture": null, "path": ""}


# Back-compat: callers (update_expr) still use the old resolver name.
func _resolve_portrait_texture(key: String, expr: String) -> Texture2D:
	return _resolve_portrait_texture_verbose(key, expr)["texture"]


# Manual layout that always fills the slot. Compute scale to COVER
# the slot, then position with horizontal-center, vertical-top-bias.
# Wrapper has clip_contents so anything outside the slot bounds is
# cropped away. Net behavior:
#   · square face crops (~slot aspect) → fills tight, centered
#   · square card portraits → fills tight, centered
#   · landscape gallery cards → fills width, top-biased so head shows
#   · tall full-body images  → fills height, head shows (legs crop)
# No letterbox bars. No tiny figures floating in empty slots.
const _SLOT_ASPECT: float       = SPRITE_W / SPRITE_H
const _TOP_BIAS_RATIO: float    = 0.85   # if src_aspect / slot_aspect < this, top-align
# Face-zoom past pure cover for near-slot / landscape sources. Pulls
# in 15% past cover so the face dominates the slot instead of sitting
# at the slot's natural framing distance. (Tall sources skip this —
# they're already filling the height; further zoom would crop the head.)
const _FACE_ZOOM: float         = 1.15
# Vertical bias for near-slot / landscape sources. Subtracted from the
# centered y_off, which shifts the visible content up — the face area
# of the source lands in the upper third of the slot instead of the
# middle. 0.08 = 8% of slot height of upward shift.
const _FACE_Y_BIAS: float       = 0.08

func _layout_portrait_texture(tr: TextureRect, tex: Texture2D) -> void:
	var sz := tex.get_size()
	if sz.x <= 0.0 or sz.y <= 0.0:
		# Defensive — fall back to full-rect cover.
		tr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		tr.expand_mode  = TextureRect.EXPAND_IGNORE_SIZE
		return
	var src_aspect: float = sz.x / sz.y
	var ratio: float = src_aspect / _SLOT_ASPECT
	# Scale: for tall sources, pure COVER (filling slot is enough; further
	# zoom would crop the face). For near-slot / landscape sources, apply
	# _FACE_ZOOM past cover so the face dominates instead of floating at
	# the source's natural framing distance.
	var cover_s: float = maxf(SPRITE_W / sz.x, SPRITE_H / sz.y)
	var s: float = cover_s if ratio < _TOP_BIAS_RATIO else cover_s * _FACE_ZOOM
	var disp_w: float = sz.x * s
	var disp_h: float = sz.y * s
	# Horizontal: center (figures usually centered in their crops).
	var x_off: float = (SPRITE_W - disp_w) * 0.5
	# Vertical: for tall sources, top-align (head already at the top of
	# the source). For near-slot / landscape, center then bias UPWARD by
	# _FACE_Y_BIAS — the face area lands in the upper third of the slot.
	var y_off: float
	if ratio < _TOP_BIAS_RATIO:
		y_off = 0.0
	else:
		y_off = (SPRITE_H - disp_h) * 0.5 - SPRITE_H * _FACE_Y_BIAS
	tr.expand_mode  = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_SCALE
	tr.size = Vector2(disp_w, disp_h)
	tr.position = Vector2(x_off, y_off)


func _load_texture_with_fallback(path: String) -> Texture2D:
	if ResourceLoader.exists(path):
		return ResourceLoader.load(path) as Texture2D
	# Pre-check disk presence: Image.load_from_file ERRORS on a missing
	# file, and the portrait resolver probes ~40 candidate paths per
	# character — one VN sweep logged 56k "Failed to load image" errors
	# from this line alone. Same fix as GameEngine._do_bg's loader.
	var disk_path := ProjectSettings.globalize_path(path)
	if not FileAccess.file_exists(disk_path):
		return null
	var img := Image.load_from_file(disk_path)
	if img:
		return ImageTexture.create_from_image(img)
	return null


func _has_expr_png(key: String, expr: String) -> bool:
	var path := "%s%s/%s_%s.png" % [PORTRAIT_TEX_ROOT, key, key, expr]
	if ResourceLoader.exists(path):
		return true
	return FileAccess.file_exists(path)


func _apply_texture_tint(wrapper: Control, expr: String) -> void:
	# Writes to the tint_holder child, not wrapper.modulate — leaves the
	# wrapper free for fade-in (alpha) and activate_speaker (rgb dim).
	if not wrapper.has_meta("tint"):
		return
	var tint_holder: Control = wrapper.get_meta("tint") as Control
	if tint_holder == null:
		return
	if wrapper.has_meta("portrait3d"):
		# (pass 380) the flat colour per expression (sad 0.72/0.82/1.00,
		# angry 1.00/0.55/0.50) was made for the mono card portraits. It was
		# layered on the 3D render "for consistency" and never showed (the
		# portrait shader dropped modulate). Now that it would: Portrait3D's
		# own mood table already carries the expression in light, camera
		# and motion, and a watercolour face multiplied to red is not that.
		tint_holder.modulate = Color.WHITE
		return
	tint_holder.modulate = EXPR_TINTS.get(expr, EXPR_TINTS["neutral"])


func _fade_out_free(node: Control) -> void:
	# Mark the node as fading so activate_speaker (which writes the
	# full modulate Color) doesn't race the alpha-only fade we're
	# starting here. Without this, narration after a hide can
	# resurrect the dimmed-but-visible portrait into the next scene.
	node.set_meta("fading", true)
	node.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tw := node.create_tween()
	tw.tween_property(node, "modulate:a", 0.0, 0.35)
	tw.tween_callback(node.queue_free)


# ── ASCII border ──────────────────────────────────────────────────────
# Tall thin Control that draws a 1-char-wide frame around the portrait
# using box-drawing glyphs in the character's accent color. Re-renders
# each frame via _process triggering queue_redraw, so it tracks the
# breath scale + parallax sway.
class _AsciiBorder extends Control:
	var accent: Color = Color.WHITE
	var char_name: String = ""
	var t: float = 0.0
	func _process(d: float) -> void:
		t += d
	func _draw() -> void:
		var s := size
		if s.x < 8 or s.y < 8: return
		var font := ThemeDB.fallback_font
		var fpx := 14
		var cell_x := 7
		var cell_y := 16
		var cols := int(s.x / cell_x)
		var rows := int(s.y / cell_y)
		if cols < 4 or rows < 4: return
		# Corners + edges
		var c_bright := Color(accent.r * 1.0, accent.g * 1.0,
							accent.b * 1.0, 0.85)
		var c_dim := Color(accent.r * 0.55, accent.g * 0.55,
						accent.b * 0.55, 0.65)
		# Pulse — corners brighten in a wave
		var pulse: float = (sin(t * 1.4) + 1.0) * 0.5
		var c_pulse := c_bright.lerp(c_dim, pulse)
		var corners := [
			Vector2(0, 0),                       # top-left
			Vector2((cols - 1) * cell_x, 0),     # top-right
			Vector2(0, (rows - 1) * cell_y),     # bot-left
			Vector2((cols - 1) * cell_x,
				(rows - 1) * cell_y),          # bot-right
		]
		var corner_glyphs := ["╔", "╗", "╚", "╝"]
		for i in 4:
			draw_string(font, corners[i] + Vector2(0, cell_y - 2),
						corner_glyphs[i],
						HORIZONTAL_ALIGNMENT_LEFT, -1, fpx, c_pulse)
		# Top + bottom edges
		for c in range(1, cols - 1):
			var x = c * cell_x
			var glyph := "═"
			if c == cols / 2:
				glyph = "╦"   # subtle middle tee
			draw_string(font, Vector2(x, cell_y - 2), glyph,
						HORIZONTAL_ALIGNMENT_LEFT, -1, fpx, c_dim)
			var glyph2 := "═"
			if c == cols / 2:
				glyph2 = "╩"
			draw_string(font, Vector2(x, (rows - 1) * cell_y + cell_y - 2),
						glyph2, HORIZONTAL_ALIGNMENT_LEFT, -1, fpx, c_dim)
		# Left + right edges
		for r in range(1, rows - 1):
			var y = r * cell_y
			draw_string(font, Vector2(0, y + cell_y - 2), "║",
						HORIZONTAL_ALIGNMENT_LEFT, -1, fpx, c_dim)
			draw_string(font, Vector2((cols - 1) * cell_x, y + cell_y - 2),
						"║", HORIZONTAL_ALIGNMENT_LEFT, -1, fpx, c_dim)
		# Speaker name on the portrait used to duplicate the dialogue
		# box's name label; removed so the portrait reads as a clean
		# framed figure without text competing for attention.


func _make_border(wrapper: Control, char_name: String) -> Control:
	var b := _AsciiBorder.new()
	b.accent = accent_for(char_name)
	b.char_name = char_name
	b.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# NO z_index: the border is the wrapper's last child, which
	# already draws it above the portrait texture. A relative
	# z_index here stacks on CharLayer's UI_Z and floats the frame
	# over the in-game menu / interludes / choices (all at UI_Z).
	wrapper.add_child(b)
	wrapper.set_meta("border", b)
	return b


# ── ASCII silhouette ghost on dismiss — REMOVED (2026-08-09) ────────
# A portrait dismiss used to spawn a lingering ASCII-block figure
# ("the empty center portrait"). Softening it to an ephemeral beat
# wasn't enough — the user's verdict: gone entirely. A dismiss is
# now just the 0.35s alpha fade of the live portrait, nothing left
# behind.


# ── Placeholder portrait ──────────────────────────────────────────────────────

func _make_placeholder(char_name: String, expr: String) -> Control:
	# Procedural pixel bust (VnBustPortrait) — deterministic from the
	# character key, expression-aware, dressed in the accent color.
	# Replaces the old oval-and-rectangle silhouette with a face.
	var key := char_key(char_name)
	var col := accent_for(char_name) if CHAR_ACCENTS.has(key) else _char_color(char_name)
	var ph  := Control.new()
	ph.custom_minimum_size = Vector2(SPRITE_W, SPRITE_H)

	var bust_tex: Texture2D = BUST_PORTRAIT.texture(key, expr, col)
	# (2026-12-04, "portrait heights are still all over the place") the
	# bust's eyes (rows 25-26 of its 60 x 64 grid) on the 3D heroes' line:
	# centred in the slot they sat at 41 % of it, 57 px under a 3D hero's
	# eyes beside it
	var bust_s: float = minf(SPRITE_W / 60.0, SPRITE_H / 64.0)
	var bust_lift: float = PORTRAIT_3D_EYE_LINE * SPRITE_H - ((SPRITE_H - 64.0 * bust_s) * 0.5 + 26.0 * bust_s)

	# Soft drop shadow — the same bust silhouette, black, offset down-
	# right by ~1 source pixel (5 screen px at the 5x upscale). Grounds
	# the cutout on the scene instead of floating stickered over it.
	var sh := TextureRect.new()
	sh.texture = bust_tex
	sh.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	sh.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sh.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	sh.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	sh.offset_left = 6.0
	sh.offset_right = 6.0
	sh.offset_top = 8.0 + bust_lift
	sh.offset_bottom = 8.0 + bust_lift
	sh.modulate = Color(0.0, 0.0, 0.0, 0.35)
	sh.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ph.add_child(sh)
	ph.set_meta("bust_shadow", sh)

	var tr := TextureRect.new()
	tr.texture = bust_tex
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	tr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	tr.offset_top = bust_lift
	tr.offset_bottom = bust_lift
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# Locale integration tint — sodium-warm in the Kwik Stop, safelight
	# red in the darkroom. WHITE (no-op) for unlisted locales.
	tr.self_modulate = _locale_tint
	ph.add_child(tr)
	ph.set_meta("bust_tex", tr)
	ph.set_meta("bust_col", col)
	# Blink bookkeeping — _process swaps the bust to its "blink" frame
	# for ~0.12s every few seconds (VnBustPortrait v2 renders both
	# frames from cache, so the swap is free).
	ph.set_meta("bust_key", key)
	ph.set_meta("bust_expr", expr)
	ph.set_meta("blink_next", _t + randf_range(1.5, 4.5))
	ph.set_meta("blink_until", 0.0)
	_bust_blinkers.append(ph)

	# Name plate — kept, since a procedural face still needs naming
	# the first time a character appears.
	var name_lbl := Label.new()
	name_lbl.text                = char_name.capitalize()
	name_lbl.position            = Vector2(0.0, SPRITE_H - 34.0)
	name_lbl.size                = Vector2(SPRITE_W, 26.0)
	name_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	name_lbl.add_theme_color_override("font_color", col)
	name_lbl.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9))
	name_lbl.add_theme_constant_override("shadow_offset_x", 1)
	name_lbl.add_theme_constant_override("shadow_offset_y", 1)
	name_lbl.add_theme_font_size_override("font_size", 15)
	if ResourceLoader.exists(SkinDB.F_CINZEL):
		name_lbl.add_theme_font_override("font", load(SkinDB.F_CINZEL) as Font)
	ph.add_child(name_lbl)

	return ph


func _apply_expr_tint(border: Panel, base: Color, expr: String) -> void:
	var c := base
	match expr:
		"happy", "excited", "pleased", "warm":
			c = Color(minf(base.r + 0.12, 1.0), base.g, base.b * 0.75)
		"sad", "melancholy", "upset", "tired":
			c = Color(base.r * 0.65, base.g * 0.75, minf(base.b + 0.18, 1.0))
		"angry", "furious", "frustrated":
			c = Color(minf(base.r + 0.35, 1.0), base.g * 0.45, base.b * 0.45)
		"surprised", "shocked", "wide":
			c = Color(minf(base.r + 0.15, 1.0), minf(base.g + 0.15, 1.0), base.b * 0.6)
		"nervous", "scared", "uneasy":
			c = Color(minf(base.r + 0.08, 1.0), base.g * 0.9, minf(base.b + 0.08, 1.0))
	var st := StyleBoxFlat.new()
	st.bg_color = Color(0, 0, 0, 0)
	st.border_color = Color(c.r, c.g, c.b, 0.45)
	st.set_border_width_all(1)
	border.add_theme_stylebox_override("panel", st)


func _char_color(name: String) -> Color:
	var h := (name.hash() % 360 + 360) % 360
	return Color.from_hsv(h / 360.0, 0.52, 0.84)
