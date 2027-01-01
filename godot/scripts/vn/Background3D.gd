# Background3D.gd
# ════════════════════════════════════════════════════════════════
# Controller for Background3D.tscn — a SubViewport-backed VN bg
# that loads a location scene (diner.tscn, riverfront.tscn) into
# its own World3D and frames an establishing-shot Camera3D per a
# named preset.
#
# Public API:
#   load_location(location_id: String)
#       location_id is a key into CAMERA_PRESETS below. Loads the
#       matching scene into LocationAnchor and positions the
#       Background3D's own Camera3D for the establishing shot.
#       Drop-in: subsequent calls swap the location seamlessly.
#
#   get_viewport_texture() -> Texture2D
#       Convenience accessor used by GameEngine when wrapping this
#       node inside the bg TextureRect.
# ════════════════════════════════════════════════════════════════
extends SubViewportContainer

const HeroArtScript := preload("res://scripts/vn/HeroArt.gd")
const SurfaceKitScript := preload("res://scripts/vn/SurfaceKit.gd")

# Each preset specifies:
#   scene          : res:// path of the location to instantiate
#   camera_origin  : Vector3 in the location's world coords
#                    (Godot frame — X right, Y up, Z-forward = into
#                     the scene; remember Blender Y north = Godot -Z)
#   camera_rotation: Vector3 of euler radians (rotates the camera)
#   fov            : optional override (degrees)
#   suppress_input : if true, the location's interactable Player
#                    node is removed so it doesn't compete for
#                    input or move while the VN bg is on screen
## glass is glass (2026-10-02) — preloaded, not by class_name: a fresh pull
## has no global-class cache entry for it until the editor rescans
const GlassPass := preload("res://scripts/LocaleGlass.gd")
const VoidPass := preload("res://scripts/LocaleVoid.gd")
const RainPass := preload("res://scripts/LocaleRain.gd")   # rain on the windows (2026-12-18)
const WaterPass := preload("res://scripts/LocaleWater.gd")   # the water moves (2026-12-19)
const ArtMaskScript := preload("res://scripts/vn/ArtMask.gd")
## VIEW GROUPS (pass 374). A part of a set belongs to the views its name
## tags (`<Name>__<view>[__<view>…]`, see _strip_other_preset_lights). A part
## of three views overran Blender's 63-character names, so a tag may be a
## GROUP: a short name that stands for a list of views. `Vg_Roy_Torso__st_gvab`
## is in the four views of "st_gvab" and nowhere else. The builders check
## their groups against this table (a tag that names nothing would put the
## part in EVERY view); tools/audit/view_tags.py reads it for the gates.
const VIEW_GROUPS := {
	# (pass 574) Bianca's 4 AM kitchen by chapter: the dark cul-de-sac (the night
	# yard) belongs to every dawn view — Monday's (ch11), Friday's with Eileen
	# (ch17), Saturday's in the dark (ch22); the twins join it (view_twin)
	# (pass 574) the views where the sink's under-cabinet light and the hood
	# lamp are ON: every view of Bianca's kitchen but Saturday's in the dark
	"bk_sink": ["bianca_kitchen_morning", "bianca_kitchen_morning_ch17", "bianca_kitchen_day", "bianca_kitchen_morning_dark", "bianca_kitchen_morning_predawn"],
	"bk_dawn": ["bianca_kitchen_morning", "bianca_kitchen_morning_ch17", "bianca_kitchen_morning_sat", "bianca_kitchen_morning_sat_worn", "bianca_kitchen_morning_dark", "bianca_kitchen_morning_predawn"],
	# (pass 432) every Kwik Stop view but ch6's morning: the office clock at eight oh-two
	"ks_pm": ["kwik_stop_godseye", "kwik_stop_interior", "kwik_stop_peugeot", "kwik_stop_hood", "kwik_stop_tow", "kwik_stop_towed", "kwik_stop_after", "kwik_stop_interior_card", "kwik_stop_interior_van"],
	# (pass 450) vol 6 ch15: Mark and Lucy's table by the window — the two water bottles and her brochure,
	# from the hood going up to Sam's lunch at that table after they have gone
	"ks_htda": ["kwik_stop_hood", "kwik_stop_tow", "kwik_stop_towed", "kwik_stop_after"],
	# (pass 427) the all-night drugstore (vol1 ch11): the waterfront and the reception desk, and the stretch
	# with the gray cat out of her carrier
	"purg": ["drugstore_purgatory", "drugstore_purgatory_cat"],
	# (pass 397) Finn's table once the stick has come home (vol 7 ch18)
	"fa_stick": ["finn_apartment_stick", "finn_apartment_night_stick"],
	# (pass 399) the wood on Tem's cloth: the cloth in ch5, ch9, ch12; the
	# assembled hexagon in ch12's two views
	"fa_wood": ["finn_apartment", "finn_apartment_day", "finn_apartment_night", "finn_apartment_hexagon", "finn_apartment_hexagon_hole", "finn_apartment_hexagon_crow", "finn_apartment_night_hole"],
	"fa_hc": ["finn_apartment_hexagon_hole", "finn_apartment_hexagon_crow"],   # (pass 633) ch12_morning: the crow on the cloth
	"fa_hex": ["finn_apartment_night", "finn_apartment_hexagon", "finn_apartment_hexagon_hole", "finn_apartment_hexagon_crow", "finn_apartment_night_hole"],
	# (pass 399) each light rig with the twin views that share its hour
	# (a rig tagged to one view went dark in the views copied from it)
	"fa_base": ["finn_apartment", "finn_apartment_stick"],
	"fa_day": ["finn_apartment_day", "finn_apartment_hexagon", "finn_apartment_hexagon_hole", "finn_apartment_hexagon_crow"],
	"fa_night": ["finn_apartment_night", "finn_apartment_night_stick", "finn_apartment_night_hole"],
	# (pass 401) TEM'S CABIN TABLE by chapter: each state its own view (twins of
	# cabin_interior_day / cabin_interior, made by tools/view_twin.py); the
	# rigs belong to every twin of their hour
	"cab_day": ["cabin_interior_day", "cabin_interior_day_breakfast", "cabin_interior_day_sticks", "cabin_interior_day_arrival", "cabin_interior_day_package", "cabin_interior_day_hexagon", "cabin_interior_day_disc", "cabin_interior_day_headset", "cabin_interior_day_early", "cabin_interior_day_four", "cabin_interior_day_four_crow", "cabin_interior_day_package_open", "cabin_interior_day_package_away",
		"cabin_interior_early"],   # (pass 746) Tem alone at 12:40 in the rain (ch4_alone n22-37): a day, not the night rig
	"cab_night": ["cabin_interior", "cabin_interior_marit", "cabin_interior_hexagon", "cabin_interior_piece", "cabin_interior_eddvard", "cabin_interior_three", "cabin_interior_three_dawn", "cabin_interior_four", "cabin_interior_four_perch", "cabin_interior_four_crow"],
	# (pass 404) the bowls by count (pass 402: none before ch11). Marit's and
	# the substrate-bowl ch11-ch20; Marina's grandfather's from ch13's night;
	# Roy's, the notebook and Roy's box ch19-20; the bell-piece ch19-22; ch21
	# on, "Lindholm-Marina's and Eddvard's-by-Tem"
	"cab_bowls": ["cabin_interior", "cabin_interior_hexagon", "cabin_interior_day_hexagon", "cabin_interior_three", "cabin_porch_day_rail", "cabin_interior_three_dawn", "cabin_interior_four", "cabin_interior_day_four", "cabin_interior_four_perch", "cabin_interior_four_crow", "cabin_interior_day_four_crow"],
	# (pass 408) Marit's bowl comes out of Per's box in ch11_per, before the
	# substrate-bowl comes out of Kai's shirt pocket (ch11_bowl n21-22): ch11_per is
	# its own view. Per's box stands at his elbow in both (ch10-ch13).
	"cab_marit": ["cabin_interior", "cabin_interior_marit", "cabin_interior_hexagon", "cabin_interior_day_hexagon", "cabin_interior_three", "cabin_porch_day_rail", "cabin_interior_three_dawn", "cabin_interior_four", "cabin_interior_day_four", "cabin_interior_four_perch", "cabin_interior_four_crow", "cabin_interior_day_four_crow"],
	"cab_box": ["cabin_interior", "cabin_interior_marit", "cabin_interior_day_sticks"],
	# (pass 408) EDDVARD'S BOWL on "the shelf above the kerosene lamp" (ch4_finn
	# n43/n132), "where Eddvard's bowl has been since '11" (ch17_aria n118):
	# every view of the cabin but ch4's night (on the table, n132-137) and ch21
	# on, when it is one of "The two remaining bowls" on the table (cab_late)
	"cab_shelf": ["cabin_interior", "cabin_interior_marit", "cabin_interior_four", "cabin_interior_three", "cabin_interior_three_dawn", "cabin_interior_early",
		"cabin_interior_piece", "cabin_interior_hexagon", "cabin_interior_day_four", "cabin_interior_day_early",
		"cabin_interior_day_hexagon", "cabin_interior_day_package", "cabin_interior_day_sticks", "cabin_interior_day_arrival", "cabin_interior_day_breakfast",
		"cabin_porch", "cabin_porch_dawn", "cabin_porch_day", "cabin_porch_day_rail", "cabin_porch_day_roy", "cabin_interior_four_perch", "cabin_interior_four_crow", "cabin_interior_day_four_crow", "cabin_interior_day_package_open", "cabin_interior_day_package_away", "cabin_porch_day_kai", "cabin_porch_day_per", "cabin_porch_day_cedar", "cabin_porch_eight", "cabin_porch_ch13"],
	"cab_third": ["cabin_interior_hexagon", "cabin_interior_three", "cabin_porch_day_rail", "cabin_interior_three_dawn", "cabin_interior_four", "cabin_interior_day_four", "cabin_interior_four_perch", "cabin_interior_four_crow", "cabin_interior_day_four_crow"],
	"cab_ch19": ["cabin_interior_four", "cabin_interior_day_four", "cabin_interior_four_perch", "cabin_interior_four_crow", "cabin_interior_day_four_crow"],
	"cab_bell": ["cabin_interior_four", "cabin_interior_day_four", "cabin_interior_day", "cabin_interior_day_disc", "cabin_interior_four_perch", "cabin_interior_four_crow", "cabin_interior_day_four_crow"],
	"cab_late": ["cabin_interior_day", "cabin_interior_day_disc", "cabin_interior_day_headset"],
	"cab_sticks": ["cabin_interior_day_breakfast", "cabin_interior_day_sticks", "cabin_interior_day_arrival"],
	"cab_coffee": ["cabin_interior_marit", "cabin_interior_four", "cabin_interior_four_crow", "cabin_interior_day_breakfast", "cabin_interior_early"],
	"cab_cup2": ["cabin_interior_marit", "cabin_interior_four", "cabin_interior_four_crow", "cabin_interior_day_breakfast"],
	"cab_cup4": ["cabin_interior_marit", "cabin_interior_four", "cabin_interior_four_crow"],
	"cab_hex": ["cabin_interior_day_hexagon", "cabin_interior_hexagon"],
	"cab_disc": ["cabin_interior_day_disc", "cabin_interior_day_headset"],
	# (pass 403) LENA'S APARTMENT by chapter (twins of lena_apartment /
	# _night by tools/view_twin.py): the rigs, ch8's four coats ("Four hooks,
	# four coats"), the bread ch8 cuts and ch10 finishes
	# (pass 580) MAYA'S FLOOR by state: the rug over the boards (every scene but ch4's),
	# and ch4_maya_floor's two halves with it pulled back
	# (pass 581) DIEGO'S LETTERS: the page on his desk in ch18 (the first) and ch23 Sunday (the second)
	"db_letter": ["diego_bedroom_letter", "diego_bedroom_night_letter"],
	# (pass 583) the Caldwell porch after "She drapes the blanket over her grandmother"
	"cp_blanket": ["caldwell_porch_night_blanket", "caldwell_porch_night_car", "caldwell_porch_night_blanket_off"],
	# (pass 584) the Vinton bus: ch22's afternoon lot and the game
	"sf_vinton": ["school_field_day_vinton", "school_field_evening"],
	# (pass 589) THE SALTY TOME ON MONDAY (vol7 ch8): the shop's Monday view and its states
	"st_monday": ["salty_tome_interior", "salty_tome_interior_coat", "salty_tome_interior_aria", "salty_tome_interior_aria_tote"],
	"st_aria": ["salty_tome_interior_aria", "salty_tome_interior_aria_tote"],
	"ct_kai": ["cabin_road_truck_kai", "cabin_road_truck_kai_night"],   # (pass 590) Kai's truck in the cab view
	"vc_miller": ["vehicle_cab_miller", "vehicle_cab_miller_worn"],   # (pass 613) vol6 ch8 Miller's truck at dawn: the thermos
	"vc_civic": ["vehicle_cab_civic", "vehicle_cab_civic_night"],   # (pass 598) the Civic in the vehicle set
	"hk_night": ["henderson_kitchen_night", "henderson_kitchen_lyrics", "henderson_kitchen_night_late"],   # (pass 595) the Henderson kitchen after dark
	"kk_morning": ["kowalski_kitchen_morning", "kowalski_kitchen_morning_phone", "kowalski_kitchen_morning_eggs"],   # (pass 600) the Kowalski table by scene
	"kk_phone": ["kowalski_kitchen_morning_phone", "kowalski_kitchen_morning_eggs", "kowalski_kitchen_coffee"],
	"kk_coffee": ["kowalski_kitchen_morning", "kowalski_kitchen_morning_phone", "kowalski_kitchen_morning_eggs", "kowalski_kitchen_coffee", "kowalski_kitchen_night_coffee"],
	"gk_eggs": ["grandmother_kitchen_morning"],   # (pass 591) Graciela's table by meal: the eggs mornings
	"gk_evening": ["grandmother_kitchen_evening", "grandmother_kitchen_evening_caldo"],   # Friday's early dinner (ch18_letter)
	"gk_sunday": ["grandmother_kitchen_sunday", "grandmother_kitchen_sunday_plate"],   # Sunday at four (ch23_sunday)
	"gk_pm": ["grandmother_kitchen_evening", "grandmother_kitchen_evening_caldo", "grandmother_kitchen_sunday", "grandmother_kitchen_sunday_plate"],
	"mb_base": ["maya_bedroom", "maya_bedroom_day", "maya_bedroom_supplies", "maya_bedroom_asleep"],
	"mb_floor": ["maya_bedroom_floor", "maya_bedroom_floor_open"],
	# (pass 635) Tem asleep under the wool blanket: Monday at six, and ch8_dark's rainy night
	# (pass 636) vol6 ch8 Saturday morning: Daisy under the table
	"kk_mpe": ["kowalski_kitchen_morning", "kowalski_kitchen_morning_phone", "kowalski_kitchen_morning_eggs"],
	"kk_mpef": ["kowalski_kitchen_morning", "kowalski_kitchen_morning_phone", "kowalski_kitchen_morning_eggs", "kowalski_kitchen_friday_feet"],   # (pass 698) Daisy under the table: the ch8 mornings + ch13 Friday at Bill's feet
	"lb_tem": ["lena_apartment_bedroom_tem", "lena_apartment_bedroom_tem_night"],
	# (pass 635) the bedroom at night: its window's night light, with Tem or without
	"lb_night": ["lena_apartment_bedroom_night", "lena_apartment_bedroom_tem_night"],
	"la_day": ["lena_apartment", "lena_apartment_hexagon", "lena_apartment_letter", "lena_apartment_ch8", "lena_apartment_supper", "lena_apartment_ch8_sweater", "lena_apartment_couch", "lena_apartment_bedroom", "lena_apartment_bedroom_tem"],
	"la_night": ["lena_apartment_night", "lena_apartment_night_ch8", "lena_apartment_night_ch10", "lena_apartment_night_ch10_floor"],
	# (pass 577) the wool blanket FOLDED over the couch's back: every view but
	# ch3's morning (lena_apartment_couch), when Tem has slept under it
	"la_folded": ["lena_apartment", "lena_apartment_hexagon", "lena_apartment_letter", "lena_apartment_ch8", "lena_apartment_supper", "lena_apartment_ch8_sweater", "lena_apartment_night", "lena_apartment_night_ch8", "lena_apartment_night_ch10", "lena_apartment_night_ch10_floor", "lena_apartment_bedroom", "lena_apartment_bedroom_night"],
	# (pass 578) the bed MADE (every front-room view) / SLEPT IN (the two bedroom views)
	"la_made": ["lena_apartment", "lena_apartment_hexagon", "lena_apartment_letter", "lena_apartment_ch8", "lena_apartment_supper", "lena_apartment_ch8_sweater", "lena_apartment_night", "lena_apartment_night_ch8", "lena_apartment_night_ch10", "lena_apartment_night_ch10_floor", "lena_apartment_couch"],
	"lb_slept": ["lena_apartment_bedroom", "lena_apartment_bedroom_tem", "lena_apartment_bedroom_tem_night"],
	# (pass 579) the duvet's west half: every bedroom view (the night one too, with her in it)
	"lb_bed": ["lena_apartment_bedroom", "lena_apartment_bedroom_tem", "lena_apartment_bedroom_night", "lena_apartment_bedroom_tem_night"],
	"la_coats4": ["lena_apartment_ch8", "lena_apartment_supper", "lena_apartment_night_ch8", "lena_apartment_ch8_sweater"],
	# (pass 494) Kai's wool sweater on the kitchen chair, from vol7 ch8_kitchen n6 through the night
	"la_sweater": ["lena_apartment_ch8_sweater", "lena_apartment_supper", "lena_apartment_night_ch8"],
	"la_bread": ["lena_apartment_ch8", "lena_apartment_supper", "lena_apartment_night_ch8", "lena_apartment_night_ch10", "lena_apartment_night_ch10_floor", "lena_apartment_ch8_sweater"],
	# (pass 414) her phone on the side table: ch6's morning ("reached for her phone")
	# and ch7-8's night ("Lena looked at her phone on the side table")
	"la_phone": ["lena_apartment_letter", "lena_apartment_night_ch8"],
	# (pass 405) THE MILLER KITCHEN by chapter (twins of miller_kitchen by
	# tools/view_twin.py); the rigs; Mike's things before he leaves (ch8:
	# "a house her father does not, today, live in")
	"mk_day": ["miller_kitchen", "miller_kitchen_ch0", "miller_kitchen_ch3", "miller_kitchen_ch4", "miller_kitchen_ch5", "miller_kitchen_ch9", "miller_kitchen_ch11", "miller_kitchen_ch11e", "miller_kitchen_ch17", "miller_kitchen_ch11_plate"],
	"mk_night": ["miller_kitchen_night", "miller_kitchen_ch4_late"],
	"mk_mike": ["miller_kitchen_ch0", "miller_kitchen_ch3", "miller_kitchen_ch4", "miller_kitchen_ch5", "miller_kitchen_night", "miller_kitchen_ch4_late"],
	# (pass 406) HANS'S BAKERY by chapter (twins of hans_bakery_back_kitchen):
	# the coffee press at Saturday's breakfast and on Sunday, the box from
	# Sunday at six on; the back door shut except in ch18's view
	"hb_press": ["hans_bakery_breakfast", "hans_bakery_sunday", "hans_bakery_bowls", "hans_bakery_bowls_crow", "hans_bakery_sunday_cut", "hans_bakery_sunday_roy"],
	"hb_bowls": ["hans_bakery_bowls", "hans_bakery_bowls_crow"],
	"hb_box": ["hans_bakery_sunday", "hans_bakery_bowls", "hans_bakery_bowls_crow", "hans_bakery_sunday_cut", "hans_bakery_sunday_roy"],
	"hb_cut": ["hans_bakery_sunday_cut", "hans_bakery_sunday_roy"],   # (pass 604) the cut brioche, in both of the cut table's states
	"hb_sunday": ["hans_bakery_sunday", "hans_bakery_sunday_cut", "hans_bakery_sunday_roy"],   # (pass 597) the Sunday table's loaves and boards, before and after the cutting
	"hb_inside": ["hans_bakery_back_kitchen", "hans_bakery_ovens", "hans_bakery_breakfast", "hans_bakery_sunday", "hans_bakery_bowls", "hans_bakery_bowls_crow", "hans_bakery_sunday_cut", "hans_bakery_sunday_roy"],
	# (pass 407) THE SANDERLING AND ITS PATCH by chapter (Board Lords' window
	# and Main Street): "about three feet on a side, in the center of the
	# sanderling's body" (ch2, ch6); "taken the head this week" (ch9-ch12, the
	# base views); "The sanderling's bird-shape was gone. The brick under the
	# patch was bare" (ch16)
	# (pass 411) Small Wood's night road: the night car, its spill, the town far up
	"swr_night": ["small_wood_road_night", "small_wood_road_christmas"],
	"bl_bird": ["board_lords_interior", "board_lords_interior_bread", "board_lords_interior_closed", "board_lords_interior_note", "main_street", "board_lords_interior_early", "main_street_early", "board_lords_interior_early_deck", "board_lords_interior_early_decks", "main_street_predawn"],
	"bl_mid": ["board_lords_interior", "board_lords_interior_bread", "board_lords_interior_closed", "board_lords_interior_note", "main_street", "main_street_predawn"],
	"bl_early": ["board_lords_interior_early", "main_street_early", "board_lords_interior_early_deck", "board_lords_interior_early_decks"],
	"na_shut": ["natalie_apartment", "natalie_apartment_night", "natalie_apartment_cat", "natalie_apartment_gale"],   # (pass 703) Natalie's front door, shut (the cat twin had lost it)
	"na_lock": ["natalie_apartment", "natalie_apartment_night_open", "natalie_apartment_cat", "natalie_apartment_gale"],   # (pass 703) her phone on the counter, its lock screen
	"bl_brk": ["board_lords_interior_early_deck", "board_lords_interior_early_decks"],   # (pass 702) Jameson's broken deck on the counter (vol7 ch2_morning n98-112)
	"bl_late": ["board_lords_interior_late", "board_lords_interior_late_note", "main_street_late"],
	# (pass 412) Kai's counter and door by the clock: Hans's bread (ch9 n53+, ch10
	# n12+) and the Tuesday note taped to the door (ch10 n65 to ch16 n8)
	"bl_bread": ["board_lords_interior_bread", "board_lords_interior_closed"],
	"bl_note": ["board_lords_interior_closed", "board_lords_interior_note", "board_lords_interior_late_note"],
	# (pass 399) the Chau house by day, its two vol 3 ch8 views included
	"chau_day": ["chau_hall_noon", "chau_entry_morning", "chau_living", "chau_bath", "chau_game_room",
		"chau_steven_room", "chau_steven_desk", "chau_mom_room"],
	# vol 7 ch20-21, the alley behind the Salty Tome by the clock:
	# g 6:59 gather · v 7:15 vigil · a 10:45 leaving · b 11:00 thinning · c 11:30 twelve
	# (pass 604) st_g: what 6:59 alone has, in both of its states; st_marit: her bowl on the crate until she lifts it (ch20 n51)
	"hg_up": ["henderson_garage", "henderson_garage_day"],   # (pass 681) the roll-up door UP (stowed overhead): every Henderson garage view but ch5's closed one (build_henderson_garage)
	"kk_fri": ["kowalski_kitchen_friday", "kowalski_kitchen_friday_feet"],   # (pass 698) Bill's Friday crossword / Sentinel, both Friday views (build_kowalski_kitchen)
	"cpo_stk": ["cape_perpetua_overlook_lifted", "cape_perpetua_overlook_figure"],   # (pass 688) the sea-stacks: in the fog until n131 "The fog lifted enough that the row of sea-stacks ... began to show" (build_cape_perpetua_overlook)
	"cpo_mf": ["cape_perpetua_overlook", "cape_perpetua_overlook_figure", "cape_perpetua_overlook_lifted"],   # (pass 676) ch12's morning on the overlook (the bag, the hexagon, the boot prints), before and while the figure stands on the second stack (build_cape_perpetua_overlook)
	"mc_curb": ["meadowlark_circle_henderson", "meadowlark_circle_henderson_ben", "meadowlark_circle_henderson_chief"],   # (pass 619) the cars at the Hendersons' curb (build_meadowlark_circle VIEW_GROUPS)
	"kb_ch7": ["kowalski_backyard", "kowalski_front_yard_night"],   # (pass 626) ch7: Ben's green pickup in the driveway (the Civic is ch13 on)
	"st_g": ["salty_tome_gather", "salty_tome_gather_held"],
	"st_marit": ["salty_tome_arrive", "salty_tome_arrive_bowls", "salty_tome_gather"],
	"st_gv": ["salty_tome_gather", "salty_tome_vigil", "salty_tome_gather_held"],
	"st_gva": ["salty_tome_gather", "salty_tome_vigil", "salty_tome_leaving", "salty_tome_gather_held"],
	"st_gvab": ["salty_tome_gather", "salty_tome_vigil", "salty_tome_leaving", "salty_tome_thinning", "salty_tome_gather_held"],
	"st_gvabc": ["salty_tome_gather", "salty_tome_vigil", "salty_tome_leaving", "salty_tome_thinning", "salty_tome_twelve", "salty_tome_gather_held"],
	"st_va": ["salty_tome_vigil", "salty_tome_leaving"],
	"st_vab": ["salty_tome_vigil", "salty_tome_leaving", "salty_tome_thinning"],
	"st_ab": ["salty_tome_leaving", "salty_tome_thinning"],
	"st_abc": ["salty_tome_leaving", "salty_tome_thinning", "salty_tome_twelve"],
	"st_bc": ["salty_tome_thinning", "salty_tome_twelve"],
	# r 6:43 arrive (pass 378): the seven's things, before anyone else comes
	"st_rgv": ["salty_tome_arrive", "salty_tome_gather", "salty_tome_vigil", "salty_tome_arrive_empty", "salty_tome_arrive_bowls", "salty_tome_gather_held"],
	"st_rgva": ["salty_tome_arrive", "salty_tome_gather", "salty_tome_vigil", "salty_tome_leaving", "salty_tome_arrive_empty", "salty_tome_arrive_bowls", "salty_tome_gather_held"],
	"st_rgvab": ["salty_tome_arrive", "salty_tome_gather", "salty_tome_vigil", "salty_tome_leaving", "salty_tome_thinning", "salty_tome_arrive_empty", "salty_tome_arrive_bowls", "salty_tome_gather_held"],
	"st_rgvabc": ["salty_tome_arrive", "salty_tome_gather", "salty_tome_vigil", "salty_tome_leaving", "salty_tome_thinning", "salty_tome_twelve", "salty_tome_arrive_empty", "salty_tome_arrive_bowls", "salty_tome_gather_held"],
	# vol 6 ch22, The Foxhole by the clock: k 5:45 sound check · s 9:00 the set · t 10:00 Chess's set
	"fx_ks": ["foxhole_check", "foxhole_show"],
	"fx_st": ["foxhole_show", "foxhole_after"],
	"fx_kst": ["foxhole_check", "foxhole_show", "foxhole_after"],
	# (pass 423) ch19-20, the crow INSIDE: on the table beside the bell-piece,
	# on the back of a table chair, the perch in the kitchen corner — and the
	# kitchen window's outside-sill crow everywhere else (it is the same bird)
	"cab_crow_t": ["cabin_interior_four_crow", "cabin_interior_day_four_crow"],
	"cab_crow_p": ["cabin_interior_four_perch"],
	"cab_perch": ["cabin_interior_four_perch", "cabin_interior_four_crow"],
	# (pass 435) the crow on the dash of the truck in the turnaround (Finn's Toyota,
	# or Kai's — the set's one truck): ch17's dawn from the window ("standing on
	# the dashboard"), and the porch views where ch1 (n28), ch4 (n6, until it flies
	# at n126), ch13 (cale n11, marina, porch n13) and ch16 (Kai's, ch17 n40 "since
	# I left her there last night") have her there. The kitchen-sill crow that
	# stood in 21 views (cab_wcrow, "which is where it always is") had no line
	# behind it — the text never sets the crow on the cabin's sill — and is gone.
	# (pass 621) the cabin clearing by chapter (build_cabin_interior.build_clearing_cars_2026_12)
	"cab_ket": ["cabin_porch_day_kai", "cabin_porch_eight", "cabin_porch_ch13"],   # Kai's truck
	"cab_tpc": ["cabin_porch_ch13", "cabin_porch_day_per", "cabin_porch_day_cedar"],   # Per's Buick
	"cab_tc": ["cabin_porch_ch13", "cabin_porch_day_cedar"],   # Cale's F-150
	"cab_dash": ["cabin_interior_three_dawn", "cabin_porch_day", "cabin_porch", "cabin_porch_day_kai", "cabin_porch_day_per", "cabin_porch_day_cedar", "cabin_porch_eight", "cabin_porch_ch13"],
}

const CAMERA_PRESETS := {
	"diner_interior": {
		"scene": "res://scenes/locales/diner.tscn",
		"requires_glb": "res://assets/3d/locales/diner.glb",
		# RAY-VERIFIED establish (the 4x-reported 'beige wall' was
		# this preset: the old NE vantage sat 0.9m from the private
		# dining room's north partition — survey ray: first hit
		# PD_NorthWall). New vantage: NE open floor by the vestibule
		# arch looking SSW down the dining floor — 9.2m of clear air
		# to the counter, staged John at cast_counter_post ~3 deg
		# off frame center, west booth row at right.
		"camera_origin": Vector3(2.0, 2.0, -4.8),
		"camera_rotation": Vector3(-0.10, 2.787, 0.0),
		"fov": 60.0,
		"suppress_input": true,
		"far": 700.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"diner_exterior_porch": {
		"scene": "res://scenes/locales/diner.tscn",
		"requires_glb": "res://assets/3d/locales/diner.glb",
		# Standing on the new portside porch, looking south down the
		# riverboat hull.
		"camera_origin": Vector3(-16.5, 2.20, -2.0),
		"camera_rotation": Vector3(-0.05, deg_to_rad(160.0), 0.0),
		"fov": 65.0,
		"suppress_input": true,
	},
	"riverfront_exterior": {
		"scene": "res://scenes/locales/riverfront.tscn",
		"requires_glb": "res://assets/3d/locales/riverfront.glb",
		# THE RIVERBOAT is the establishing shot. Elevated from the
		# parking-lot side, southwest of the boat, looking NE along
		# the moored hull — clapboard, brass rails, paddlewheel, the
		# dock in the foreground. (The old vantage at x=-30 yaw 75°
		# faced AWAY from the boat entirely.)
		"camera_origin": Vector3(-22.0, 5.5, 18.0),
		"camera_rotation": Vector3(-0.02, deg_to_rad(-51.0), 0.0),
		"fov": 50.0,
		"suppress_input": true,
		"far": 550.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"riverfront_park": {
		"scene": "res://scenes/locales/riverfront.tscn",
		"requires_glb": "res://assets/3d/locales/riverfront.glb",
		# The riverfront's PARK, west of River Road and south (blender
		# PARK_X -77.2, PARK_Y -70): lawn, jogging path, picnic table, swing
		# set, oaks and cypresses with moss. (pass 392) It looked at a copy of
		# the Hierophant's park (vol 5 — its own set, graustark_armory_park)
		# laid on River Road's east lane. Camera on the lawn's east edge
		# looking W across the picnic table to the swings and the trees
		# (from the SE corner the near oak split the frame).
		# Played by vol 1's grandparents montage and vol 4's dead park
		# (bg_places).
		"camera_origin": Vector3(-65.20, 1.70, 72.50),
		"camera_rotation": Vector3(-0.036, 1.336, 0.0),
		"fov": 55.0,
		"suppress_input": true,
		"far": 600.0,   # (2026-10-31) its far scenery stood past the 200 m default; (pass 392) 600 from the park at PARK_X, PARK_Y
	},
	"highway9_long": {
		"scene": "res://scenes/locales/harmony_terrain.tscn",
		"requires_glb": "res://assets/3d/locales/harmony_terrain.glb",
		# HIGHWAY 9 · the long lens down the vanishing point — camera
		# on the median (godot -510, ground -2) aimed N; 2.8 km of
		# divided highway compress into the fog. The establishing
		# still of the action stage.
		"camera_origin": Vector3(-510.0, -0.2, -40.0),
		"camera_rotation": Vector3(-0.01, 0.0, 0.0),
		"fov": 30.0,
		"suppress_input": true,
	},
	"highway9_shoulder": {
		"scene": "res://scenes/locales/harmony_terrain.tscn",
		"requires_glb": "res://assets/3d/locales/harmony_terrain.glb",
		# Low wide from the E shoulder short of THE SCAR (deformed
		# rail + debris at godot -498.6,-212): guardrail runs
		# frame-right, skid marks pull the eye N. Knee-height drama.
		"camera_origin": Vector3(-498.0, -1.0, -185.0),
		"camera_rotation": Vector3(-0.02, 0.02, 0.0),
		"fov": 68.0,
		"suppress_input": true,
	},
	"highway9_overpass": {
		"scene": "res://scenes/locales/harmony_terrain.tscn",
		"requires_glb": "res://assets/3d/locales/harmony_terrain.glb",
		# High angle from the overpass deck (godot -510, deck y≈3.6,
		# z=-300) looking S down both carriageways to the scar zone —
		# the surveillance/geometry shot of the stage.
		"camera_origin": Vector3(-510.0, 5.1, -296.0),
		"camera_rotation": Vector3(-0.08, 3.1416, 0.0),
		"fov": 50.0,
		"suppress_input": true,
	},
	"highway9_scar": {
		"scene": "res://scenes/locales/harmony_terrain.tscn",
		"requires_glb": "res://assets/3d/locales/harmony_terrain.glb",
		# Close on the aftermath: bowed guardrail, debris fan, glass
		# glitter (godot -498..-495, z -210..-216). Something already
		# happened on this road.
		"camera_origin": Vector3(-502.5, -0.6, -206.0),
		"camera_rotation": Vector3(-0.06, -0.57, 0.0),
		"fov": 55.0,
		"suppress_input": true,
	},
	"highway9_turnout": {
		"scene": "res://scenes/locales/harmony_terrain.tscn",
		"requires_glb": "res://assets/3d/locales/harmony_terrain.glb",
		# The gravel rest turnout on the southbound side (godot z
		# +330..+370): the parked semi as scale anchor, the highway
		# running away N behind it.
		"camera_origin": Vector3(-519.0, -0.5, 350.0),
		"camera_rotation": Vector3(-0.02, 0.67, 0.0),
		"fov": 58.0,
		"suppress_input": true,
	},
	"highway9_drive": {
		"scene": "res://scenes/locales/harmony_terrain.tscn",
		"requires_glb": "res://assets/3d/locales/harmony_terrain.glb",
		# THE MOVING ONE — windshield-height push N up the northbound
		# lane toward the scar zone, 150 m over 16 s, ping-ponged.
		# First use of the camera_track capability; the action beat
		# plays over a road that is actually traveling.
		"camera_origin": Vector3(-505.9, -0.5, -40.0),
		"camera_rotation": Vector3(-0.01, 0.0, 0.0),
		"camera_track": {"to": Vector3(-505.9, -0.5, -190.0), "secs": 16.0, "loop": "pingpong"},
		"fov": 62.0,
		"suppress_input": true,
	},
	"chapel_exterior": {
		# Hierophant §I — Maya outside St. Jude's. SURVEYED: chapel
		# building blender x -3..+3, y 0..+7, front wall + steps at
		# y=0 facing the southern grounds/road. Camera at the apron's
		# road edge SW of the steps looking N, tilted up: the whole
		# front, the portico, the steeple and its cross, the cane on
		# both sides of the mound (2026-09-30, draft 2: it stood 4.5 m
		# off the 5 m facade and the frame was one blank wall).
		"scene": "res://scenes/locales/roadside_chapel.tscn",
		"requires_glb": "res://assets/3d/locales/roadside_chapel.glb",
		"camera_origin": Vector3(-2.2, 1.5, 11.0),
		"camera_rotation": Vector3(0.10, -0.17, 0.0),
		"fov": 50.0,
		"suppress_input": true,
	},
	"dambrosios_formal": {
		# The Empress chapter's D'Ambrosio's floor — the WEST formal
		# dining room (blender X-15..-9, Y-6..-1; the old NE-annex
		# camera framed a room whose builder was disabled 2026-07).
		# Burgundy carpet, the linen banquet table centre (godot
		# -12,+3.5), numbered corner tables T4/T9/T12/T14 with brass
		# plaques (T14 godot -9.85,+5.25 carries Dean's check folder
		# + card), velvet ropes at the door, service bar + wine lists
		# E. Camera inside the partition door looking SSW across the
		# ropes to the banquet + Table 14.
		"scene": "res://scenes/locales/diner.tscn",
		"requires_glb": "res://assets/3d/locales/diner.glb",
		# RE-VANTAGED 2026-09-03: vantage_obstruction_audit --propose (the partition filled 78% of frame at 0.8 m)
		# 2026-09-24: that proposal stood OUTSIDE the building (x -15.4, past
		# the west wall at -15) looking out at the dark — the contact sheet's
		# frame was water and a railing. Inside the partition door now,
		# looking S across the room: the banquet ahead, Table 14 left.
		"camera_origin": Vector3(-12.00, 1.60, 1.35),
		"camera_rotation": Vector3(-0.10, 3.1416, 0.0),
		"fov": 62.0,
		"suppress_input": true,
		"far": 700.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"kwik_stop_godseye": {
		"scene": "res://scenes/locales/kwik_stop.tscn",
		"requires_glb": "res://assets/3d/locales/kwik_stop.glb",
		# Diagnostic vantage. Straight-down god's-eye just BELOW the
		# ceiling slab (CEIL_Z=3.00 — an 8m camera renders the roof,
		# not the floor). Point a scene at "3d:kwik_stop_godseye"
		# and the floor + counter outline read unambiguously.
		"camera_origin": Vector3(0.0, 2.75, -4.5),
		"camera_rotation": Vector3(-PI / 2.0, 0.0, 0.0),
		"fov": 72.0,
		"suppress_input": true,
	},
	# ── VOL 5 — Priestess chapter ─────────────────────────────────
	"bungalow_interior": {
		"scene": "res://scenes/locales/bungalow.tscn",
		# (2026-10-05) inside the living room by the studio doorway, across
		# the boxes to the bedroom door — it stood in the kitchen looking
		# into the bedroom.
		"requires_glb": "res://assets/3d/locales/bungalow.glb",
		# SURVEYED 2026-07-11 (scratchpad survey.py): the bungalow's
		# center is the STORAGE CLOSET (blender x -1..+1.4, y 1..3) —
		# the previous vantage stared into its south wall from 0.5m
		# (the all-black establish). The living room is the narrow
		# west strip (x -2.4..-1, chair + side table); boxes hide in
		# the pocket north of the closet. Establish from just inside
		# the front door looking NW up the living strip.
		# RE-VANTAGED 2026-09-03 by vantage_obstruction_audit --propose
		# (user: "another establishing shot that is 90 percent wall").
		"camera_origin": Vector3(1.20, 1.60, -0.35),
		"camera_rotation": Vector3(-0.194, 0.986, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	# ── VOL 5 — Empress / Emperor — riverboat interior ───────────
	"riverboat_interior": {
		"scene": "res://scenes/locales/riverboat_interior.tscn",
		"requires_glb": "res://assets/3d/locales/riverboat_interior.glb",
		# Dante's helm office — UPPER deck. build_riverboat_interior.py
		# is the floor oracle: UPPER_FLOOR_Z=5.10 (the gauntlet table
		# carried a stale 3.2 — cameras keyed to it sat in the void
		# between decks and rendered black). Eye 5.10+1.75, standing
		# in the south-east corner looking NORTH-WEST (2026-12-25, Andy: "his
		# desk should really be on the other side of the room facing the
		# window, and the window is looking out over the river and city"):
		# Dante's chair and desk from behind, the river window beyond them,
		# the father's clock left of it; the leaded window over the dining
		# floor is at the lens's own left shoulder, behind him.
		"camera_origin": Vector3(2.55, 6.85, 2.25),
		"camera_rotation": Vector3(-0.115, 0.640, 0.0),
		"fov": 62.0,
		# (2026-10-29) the helm's walls are dark walnut: at the scene's
		# ambient the doors and partitions read as one black. A warmer,
		# stronger fill for the VN only (the gauntlet keeps its dark).
		"env": {"ambient_color": Color(0.40, 0.32, 0.26, 1), "ambient_energy": 1.5},
		"suppress_input": true,
	},
	# ── VOL 5 — Magician — Cathedral of Rust and Code ─────────────
	"cathedral_interior": {
		# THE FULL SET, not the bare locale shell. scenes/cathedral.tscn
		# carries the workbench props (steamboat fragment, soldering
		# iron, notebook), the regional dioramas (Frasier's model
		# city), the demon figurines, the 22-light rig and HeroFrasier.
		# The old locales/cathedral.tscn pointed at a GLB path the
		# builder never writes (assets/3d/locales/ vs assets/3d/
		# cathedral/) — requires_glb always failed → the Magician
		# chapter rendered the 2D-black fallback.
		"scene": "res://scenes/cathedral.tscn",
		"requires_glb": "res://assets/3d/cathedral/cathedral_interior.glb",
		# South of the workbench looking NORTH: bench (blender y=-3)
		# in the foreground, dioramas at frame right (x=+5), the nave
		# beyond.
		"camera_origin": Vector3(0.0, 2.30, 5.5),
		"camera_rotation": Vector3(-0.06, 0.0, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	# ── VOL 5 — Lovers + various cameos — Graustark ruins ────────
	# ── VOL 5 — Magician — the warehouse FROM OUTSIDE ─────────────
	# Added 2026-09-11 on a Deck read: ch1 opens "The warehouse did
	# not stand. The warehouse slumped — a great rusting beast at the
	# industrial edge of Graustark ... sighing petrochemical breath
	# into the humid twilight", and then "Outside, kudzu vines thick
	# as wrists throttled the chain-link fence" — two paragraphs of
	# building seen from the road, played over an INTERIOR. The prose
	# turns inside on its own, one line later ("Inside, the air was
	# thick and still"), so the fix is a cut, not a reframe.
	#
	# Cathedral of Rust and Code sits at blender (300, 380): body
	# 22 × 42 × 11 on ground z 1.4, long axis +y, the office annex and
	# its door on the WEST face (285, 386 / 382.9), buttresses down
	# both flanks, antennas and the satellite dish to z 22.9. Stand
	# off the south-west corner at eye height and look north-east:
	# the west face with the office, the south gable end, and the
	# whole roofline of masts against the sky.
	# blender cam (262, 338, 3.1) → godot (262, 3.1, −338);
	# aim (292, 372, 7): yaw = atan2(−30, 34), a little up.
	"cathedral_exterior": {
		"scene": "res://scenes/locales/graustark.tscn",
		# (2026-10-05) in the lot by the kudzu fence, the warehouse looming —
		# it stood 57 m off on an empty plain.
		"requires_glb": "res://assets/3d/locales/graustark.glb",
		"camera_origin": Vector3(265.50, 3.00, -343.50),
		"camera_rotation": Vector3(0.056, -0.378, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"cathedral_exterior_night": {
		# (pass 605) vol6 ch7 n97-102, 12:14 AM: Frasier 'looks out at the dark of the parking lot' — the warehouse at night
		"scene": "res://scenes/locales/graustark.tscn",
		"strip": ["Back_PrairieSky"],
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		# (2026-10-05) in the lot by the kudzu fence, the warehouse looming —
		# it stood 57 m off on an empty plain.
		"requires_glb": "res://assets/3d/locales/graustark.glb",
		"camera_origin": Vector3(265.50, 3.00, -343.50),
		"camera_rotation": Vector3(0.056, -0.378, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"graustark_st_jude": {
		"scene": "res://scenes/locales/graustark.tscn",
		"requires_glb": "res://assets/3d/locales/graustark.glb",
		# St. Jude's Acadian Church from across its street on a Sunday (Hierophant §I): the black car idling at the curb, the steps, the fellowship table — 2026-10-05.
		"camera_origin": Vector3(-194.50, 1.65, -168.60),
		# (pass 377) tilted down from 0.273: the frame was the steeple and the
		# sky, and "Daddy was talking to some men near the church steps" had
		# the steps under the text box
		"camera_rotation": Vector3(0.150, 0.383, 0.0),
		"fov": 60.0,
		# (pass 62) ch5 lunch on the dusk sky added to Graustark
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.82, 0.82, 0.80, 1), "ambient_energy": 0.90, "fog_color": Color(0.80, 0.82, 0.80, 1)},
		"suppress_input": true,
		"far": 450.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"graustark_armory_park": {
		"scene": "res://scenes/locales/graustark.tscn",
		"requires_glb": "res://assets/3d/locales/graustark.glb",
		# the park by the Old Armory at dusk (Hierophant §IV): the abandoned bandstand, John's bench, the armory beyond — 2026-10-05.
		"camera_origin": Vector3(247.00, 4.55, 353.00),
		"camera_rotation": Vector3(0.051, 0.716, 0.0),
		"fov": 60.0,
		"suppress_input": true,
		"far": 1200.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"graustark_ruins": {
		"scene": "res://scenes/locales/graustark_ruins.tscn",
		"requires_glb": "res://assets/3d/locales/graustark_ruins.glb",
		# THE RUIN QUARTER is at blender (−12..66, −300..−390) —
		# sinkhole (10,−300), chalked wall (44,−374), rubble field
		# (46,−368), cottage (50,−380), skyline shells + leaning
		# chimneys ringing it. The old vantage stood at the
		# riverfront ORIGIN looking west: 350m from every chapter's
		# staging, i.e. flat brown dirt ("world/judgement/star all
		# same plain brown"). Now SE of the quarter looking NW:
		# rubble + chalked wall near-right, fallen arch mid, broken
		# rooflines and chimneys on the skyline.
		# blender cam (66, −390, 2.4) → godot (66, 2.4, +390);
		# aim at shells (18,−335,4): yaw=atan2(48,55), slight down.
		"camera_origin": Vector3(63.50, 3.20, 393.50),
		"camera_rotation": Vector3(-0.037, 0.653, 0.0),
		"fov": 58.0,
		"suppress_input": true,
		"far": 1100.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"graustark_ruins_night": {
		# (pass 741) vol5 ch17 n120-123, the Star's walk home past the sinkhole: 'The void was, tonight, finished asking.' The ruins played in day; the star night's sky of graustark_chalk_wall_star.
		"scene": "res://scenes/locales/graustark_ruins.tscn",
		"requires_glb": "res://assets/3d/locales/graustark_ruins.glb",
		# THE RUIN QUARTER is at blender (−12..66, −300..−390) —
		# sinkhole (10,−300), chalked wall (44,−374), rubble field
		# (46,−368), cottage (50,−380), skyline shells + leaning
		# chimneys ringing it. The old vantage stood at the
		# riverfront ORIGIN looking west: 350m from every chapter's
		# staging, i.e. flat brown dirt ("world/judgement/star all
		# same plain brown"). Now SE of the quarter looking NW:
		# rubble + chalked wall near-right, fallen arch mid, broken
		# rooflines and chimneys on the skyline.
		# blender cam (66, −390, 2.4) → godot (66, 2.4, +390);
		# aim at shells (18,−335,4): yaw=atan2(48,55), slight down.
		"camera_origin": Vector3(63.50, 3.20, 393.50),
		"camera_rotation": Vector3(-0.037, 0.653, 0.0),
		"fov": 58.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.18, 0.18, 0.26, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.38, 0.40, 0.54, 1), "ambient_energy": 0.42, "fog_color": Color(0.12, 0.12, 0.17, 1)},
		"suppress_input": true,
		"far": 1100.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"graustark_ruins_hermit": {
		# vol5 ch9 at the sinkhole: Joanna's animals with her (Rumpus, the calico, the crow on the fence post behind her — 'The crow, behind her, took flight')
		"scene": "res://scenes/locales/graustark_ruins.tscn",
		"requires_glb": "res://assets/3d/locales/graustark_ruins.glb",
		# THE RUIN QUARTER is at blender (−12..66, −300..−390) —
		# sinkhole (10,−300), chalked wall (44,−374), rubble field
		# (46,−368), cottage (50,−380), skyline shells + leaning
		# chimneys ringing it. The old vantage stood at the
		# riverfront ORIGIN looking west: 350m from every chapter's
		# staging, i.e. flat brown dirt ("world/judgement/star all
		# same plain brown"). Now SE of the quarter looking NW:
		# rubble + chalked wall near-right, fallen arch mid, broken
		# rooflines and chimneys on the skyline.
		# blender cam (66, −390, 2.4) → godot (66, 2.4, +390);
		# aim at shells (18,−335,4): yaw=atan2(48,55), slight down.
		"camera_origin": Vector3(63.50, 3.20, 393.50),
		"camera_rotation": Vector3(-0.037, 0.653, 0.0),
		"fov": 58.0,
		"suppress_input": true,
		"far": 1100.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# ── VOL 5 — Hermit — Joanna's chalked wall + the crow's perch ─
	"graustark_chalk_wall": {
		"scene": "res://scenes/locales/graustark_ruins.tscn",
		"requires_glb": "res://assets/3d/locales/graustark_ruins.glb",
		# West of the wall (blender 44,−374; verses on its −x face)
		# looking EAST: the rusted I-beam (40.5,−371 — the crow's
		# perch) crosses frame-left in the near ground, the chalk
		# verses fill frame-right. Hermit stages chalk 11×, beam 8×.
		# blender cam (36, −371, 1.9) → godot (36, 1.9, 371);
		# yaw = atan2(−8, −3).
		"camera_origin": Vector3(35.20, 1.75, 370.40),
		"camera_rotation": Vector3(-0.021, -2.023, 0.0),
		"fov": 56.0,
		# (pass 62) ch9 Hermit at dusk and night on the dusk sky added to Graustark.
		# (2026-10-19) Lit now: the moon key and Joanna's flashlight
		# (graustark.tscn) — it rendered near-black. The Star's night and
		# Judgement's morning are the twins below.
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
		"far": 300.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# (2026-10-19) THE SAME WALL on the Star's night (ch17): "The charcoal
	# leaving stark black lines against the pale moonlit surface." The moon
	# alone, fuller; the Star's four charcoal verses are on the wall from
	# here on (Verse_Star_*, suffixed).
	"graustark_chalk_wall_star": {
		"scene": "res://scenes/locales/graustark_ruins.tscn",
		"requires_glb": "res://assets/3d/locales/graustark_ruins.glb",
		"camera_origin": Vector3(35.20, 1.75, 370.40),
		"camera_rotation": Vector3(-0.021, -2.023, 0.0),
		"fov": 56.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.18, 0.18, 0.26, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.38, 0.40, 0.54, 1), "ambient_energy": 0.42, "fog_color": Color(0.12, 0.12, 0.17, 1)},
		"suppress_input": true,
		"far": 300.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# (2026-10-19) THE SAME WALL the morning after (ch20 Judgement, dawn_warm):
	# "the small clean clarity she had earned on the wall last night". A low
	# dawn sun behind the wall, the west sky's fill on the verses.
	"graustark_chalk_wall_morning": {
		"scene": "res://scenes/locales/graustark_ruins.tscn",
		"requires_glb": "res://assets/3d/locales/graustark_ruins.glb",
		"camera_origin": Vector3(35.20, 1.75, 370.40),
		"camera_rotation": Vector3(-0.021, -2.023, 0.0),
		"fov": 56.0,
		"env": {"sky_top": Color(0.46, 0.58, 0.78, 1), "sky_horizon": Color(0.98, 0.84, 0.60, 1),
			"ground_horizon": Color(0.50, 0.44, 0.36, 1), "ground_bottom": Color(0.22, 0.20, 0.17, 1),
			"ambient_color": Color(0.86, 0.78, 0.68, 1), "ambient_energy": 0.80, "fog_color": Color(0.90, 0.80, 0.66, 1)},
		"suppress_input": true,
		"far": 300.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# ── VOL 5 — Star — the cottage (the annual offering) ─────────
	"graustark_shotgun_interior": {
		"scene": "res://scenes/locales/graustark_ruins.tscn",
		"requires_glb": "res://assets/3d/locales/graustark_ruins.glb",
		# (2026-10-10) INSIDE Joanna's patched shotgun house (blender x
		# 50.6-54.4, y -383.5..-377; floor top 0.78): "She sat at her small
		# desk — a door laid across two stacks of bricks" (ch9), "Lit the
		# candle. Sat at the desk-that-was-a-door-on-bricks" (ch17). The eye
		# of shot_wide_house: just inside the door, NE to the desk under the
		# east window, the candle on it. Night: the candle practicals are
		# the light; the Texas sun stays suffixed to the day presets.
		"camera_origin": Vector3(51.45, 2.18, 382.95),
		"camera_rotation": Vector3(-0.150, -0.560, 0.0),
		"fov": 62.0,
		# (graustark.tscn has a flat background and one shared sun across eight
		# presets; the walls shield the room, so only ambient and fog go dark)
		"env": {"ambient_color": Color(0.42, 0.36, 0.30, 1), "ambient_energy": 0.55, "fog_color": Color(0.14, 0.12, 0.12, 1)},
		"suppress_input": true,
		"far": 1000.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"graustark_cottage": {
		"scene": "res://scenes/locales/graustark.tscn",
		"requires_glb": "res://assets/3d/locales/graustark.glb",
		# South of the gate (posts blender 49.5-50.5, −387.8)
		# looking NORTH up the flagstone path: gate foreground,
		# cottage (50,−380) + herb bed (52.2,−379) mid, the broken
		# skyline shells 40-70m beyond.
		# blender cam (50, −394, 1.8) → godot (50, 1.8, 394); yaw 0.
		"camera_origin": Vector3(49.20, 1.65, 394.00),
		"camera_rotation": Vector3(0.041, -0.234, 0.0),
		"fov": 55.0,
		# (pass 62) ch21 afternoon on the dusk sky added to Graustark
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.82, 0.82, 0.80, 1), "ambient_energy": 0.90, "fog_color": Color(0.80, 0.82, 0.80, 1)},
		"suppress_input": true,
		"far": 1050.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# ── VOL 5 — Judgement — the Minstral's Green wreck ────────────
	"graustark_wreck": {
		"scene": "res://scenes/locales/graustark.tscn",
		"requires_glb": "res://assets/3d/locales/graustark.glb",
		# SE of the beached steamship (hull blender 38,−120, top
		# 5.6; stack to 7.9; paddlebox 42.2,−124 — the Frog's seat)
		# looking NW: paddlebox near-right, listed hull and stack
		# rising left. Judgement stages the wreck 4×.
		# blender cam (50, −134, 2.2) → godot (50, 2.2, 134);
		# yaw = atan2(11, 16), slight up to catch the stack.
		"camera_origin": Vector3(45.50, 0.37, 141.50),
		"camera_rotation": Vector3(0.041, 0.275, 0.0),
		"fov": 60.0,
		# (pass 62) ch20/ch21 mornings on the dusk sky added to Graustark
		# (2026-10-19) the World's "old honey" morning: a warm low sky and a
		# honey ambient (the preset's own sun: Sun_Honey__graustark_wreck)
		"env": {"sky_top": Color(0.46, 0.58, 0.78, 1), "sky_horizon": Color(0.98, 0.84, 0.60, 1),
			"ground_horizon": Color(0.52, 0.46, 0.32, 1), "ground_bottom": Color(0.20, 0.19, 0.14, 1),
			"ambient_color": Color(0.90, 0.78, 0.58, 1), "ambient_energy": 0.80, "fog_color": Color(0.92, 0.80, 0.58, 1)},
		"suppress_input": true,
		"far": 850.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# ── VOL 5 — Lovers — Roberts house kitchen ───────────────────
	"roberts_kitchen": {
		"scene": "res://scenes/locales/roberts_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/roberts_kitchen.glb",
		# SURVEYED: the old yaw-180 vantage faced the SOUTH wall from
		# 1.5m (comment said north; rotation said south). Now from
		# the SE open floor looking NW across the island to the sink
		# corner (faucet blender (-2.0,5.4)) — the Lovers chapter's
		# whole geography (sink, island, doorway) in one wide.
		# RE-VANTAGED 2026-10-02 (the Deck: "direction still isn't strong
		# at all, vol 5. camera and director attention not where they
		# should be"): from just inside the FRONT DOOR looking north
		# across the island to the sink, where Philip is under it with
		# the faucet — the coffee pots and the returned casserole on the
		# island, the dish rack and the open cabinet behind, the loom in
		# the west corner, the east window at the frame's right. The
		# 09-03 vantage from the SE corner put all of it out of frame.
		# (2026-10-21) THE HOUSE GREW: 11×7.2 (godot x∈[-5.5,5.5], z∈[0,-7.2]),
		# re-planned by zones (plan.zoned) — the living room 1.5 m W, the
		# dining room 1.5 m E, the kitchen run 1.2 m N, the island 0.6 m N;
		# the foyer and this vantage stay. The island no longer fills the lens.
		# (2026-10-29, vol 5 pass) from the front door the lens looked down the
		# island's long axis through the foyer's cased opening: the header,
		# a post and the island's end filled the near frame. From the SE of
		# the kitchen it looks NW across the island (a stool at its side) to
		# the sink under the window, the hood, the uppers and the fridge.
		# (2027-01-01) the house laid out again for two people to live in: from
		# between the dining room and the kitchen, across the island to the sink.
		"camera_origin": Vector3(2.20, 1.62, -3.10),
		"camera_rotation": Vector3(-0.10, 0.800, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"roberts_kitchen_world": {
		# (pass 587) ch21, the epilogue: the kitchen without ch6's Polaroid, its envelope and the wrench
		"scene": "res://scenes/locales/roberts_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/roberts_kitchen.glb",
		# SURVEYED: the old yaw-180 vantage faced the SOUTH wall from
		# 1.5m (comment said north; rotation said south). Now from
		# the SE open floor looking NW across the island to the sink
		# corner (faucet blender (-2.0,5.4)) — the Lovers chapter's
		# whole geography (sink, island, doorway) in one wide.
		# RE-VANTAGED 2026-10-02 (the Deck: "direction still isn't strong
		# at all, vol 5. camera and director attention not where they
		# should be"): from just inside the FRONT DOOR looking north
		# across the island to the sink, where Philip is under it with
		# the faucet — the coffee pots and the returned casserole on the
		# island, the dish rack and the open cabinet behind, the loom in
		# the west corner, the east window at the frame's right. The
		# 09-03 vantage from the SE corner put all of it out of frame.
		# (2026-10-21) THE HOUSE GREW: 11×7.2 (godot x∈[-5.5,5.5], z∈[0,-7.2]),
		# re-planned by zones (plan.zoned) — the living room 1.5 m W, the
		# dining room 1.5 m E, the kitchen run 1.2 m N, the island 0.6 m N;
		# the foyer and this vantage stay. The island no longer fills the lens.
		# (2026-10-29, vol 5 pass) from the front door the lens looked down the
		# island's long axis through the foyer's cased opening: the header,
		# a post and the island's end filled the near frame. From the SE of
		# the kitchen it looks NW across the island (a stool at its side) to
		# the sink under the window, the hood, the uppers and the fridge.
		# (2027-01-01) the house laid out again for two people to live in: from
		# between the dining room and the kitchen, across the island to the sink.
		"camera_origin": Vector3(2.20, 1.62, -3.10),
		"camera_rotation": Vector3(-0.10, 0.800, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"roberts_kitchen_ch20": {
		# (pass 486) the Roberts kitchen in the earthquake, vol5 ch20: the tomato seedlings on the east sill ("The tomato seedlings shed their leaves in a single small gasp", n204), parts tagged __roberts_kitchen_ch20
		"scene": "res://scenes/locales/roberts_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/roberts_kitchen.glb",
		# SURVEYED: the old yaw-180 vantage faced the SOUTH wall from
		# 1.5m (comment said north; rotation said south). Now from
		# the SE open floor looking NW across the island to the sink
		# corner (faucet blender (-2.0,5.4)) — the Lovers chapter's
		# whole geography (sink, island, doorway) in one wide.
		# RE-VANTAGED 2026-10-02 (the Deck: "direction still isn't strong
		# at all, vol 5. camera and director attention not where they
		# should be"): from just inside the FRONT DOOR looking north
		# across the island to the sink, where Philip is under it with
		# the faucet — the coffee pots and the returned casserole on the
		# island, the dish rack and the open cabinet behind, the loom in
		# the west corner, the east window at the frame's right. The
		# 09-03 vantage from the SE corner put all of it out of frame.
		# (2026-10-21) THE HOUSE GREW: 11×7.2 (godot x∈[-5.5,5.5], z∈[0,-7.2]),
		# re-planned by zones (plan.zoned) — the living room 1.5 m W, the
		# dining room 1.5 m E, the kitchen run 1.2 m N, the island 0.6 m N;
		# the foyer and this vantage stay. The island no longer fills the lens.
		# (2026-10-29, vol 5 pass) from the front door the lens looked down the
		# island's long axis through the foyer's cased opening: the header,
		# a post and the island's end filled the near frame. From the SE of
		# the kitchen it looks NW across the island (a stool at its side) to
		# the sink under the window, the hood, the uppers and the fridge.
		# (2027-01-01) the house laid out again for two people to live in: from
		# between the dining room and the kitchen, across the island to the sink.
		"camera_origin": Vector3(2.20, 1.62, -3.10),
		"camera_rotation": Vector3(-0.10, 0.800, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	# ── VOL 5 — Empress — Natalie's San Francisco apartment ──────
	"natalie_apartment": {
		"scene": "res://scenes/locales/natalie_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/natalie_apartment.glb",
		# Hanged Man / Moon. Living room 7×5.5 (godot x∈[-3.5,3.5],
		# z∈[0,-5.5], ceil 2.6) + an east wing (bedroom, bathroom) to x 7.3.
		# Draft 5 (2026-10-21): the futon on the E wall facing the W window,
		# the low reading table in front of it on the rug, the rug running
		# west to the record player in the SW corner; kitchenette NW with the
		# fridge, the spare corner NE, the bedroom doorway and the shut
		# bathroom door in the E wall, the desk under the SE window. Camera
		# in the SW corner looking ENE: the rug and the futon facing the
		# lens, the bedroom's lamp through the doorway beyond.
		"camera_origin": Vector3(-2.6, 1.62, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(-60.7), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"natalie_apartment_gale": {
		# (pass 703) THE GALE (vol5 ch20 n153-156): 'The tarot cards scattered across her floor flew upward as if caught in a gale. Spinning. Revealing every face at once' — the floor's cards in the air over the rug, the Hanged Man at shoulder height; n157 returns to the room
		"strip": ["Tarot_Card_", "Floor_Fan_Card_"],   # the floor's cards are in the air (build_gale_2026_12)
		"scene": "res://scenes/locales/natalie_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/natalie_apartment.glb",
		# Hanged Man / Moon. Living room 7×5.5 (godot x∈[-3.5,3.5],
		# z∈[0,-5.5], ceil 2.6) + an east wing (bedroom, bathroom) to x 7.3.
		# Draft 5 (2026-10-21): the futon on the E wall facing the W window,
		# the low reading table in front of it on the rug, the rug running
		# west to the record player in the SW corner; kitchenette NW with the
		# fridge, the spare corner NE, the bedroom doorway and the shut
		# bathroom door in the E wall, the desk under the SE window. Camera
		# in the SW corner looking ENE: the rug and the futon facing the
		# lens, the bedroom's lamp through the doorway beyond.
		"camera_origin": Vector3(-2.6, 1.62, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(-60.7), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"natalie_apartment_cat": {
		# (pass 631) vol5 ch18 n192 on: 'The cat from down the hall had ... let itself in through the window and was asleep on the futon in the exact spot Nicola had slept' — and n196 she sleeps on the rug beside it
		"scene": "res://scenes/locales/natalie_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/natalie_apartment.glb",
		# Hanged Man / Moon. Living room 7×5.5 (godot x∈[-3.5,3.5],
		# z∈[0,-5.5], ceil 2.6) + an east wing (bedroom, bathroom) to x 7.3.
		# Draft 5 (2026-10-21): the futon on the E wall facing the W window,
		# the low reading table in front of it on the rug, the rug running
		# west to the record player in the SW corner; kitchenette NW with the
		# fridge, the spare corner NE, the bedroom doorway and the shut
		# bathroom door in the E wall, the desk under the SE window. Camera
		# in the SW corner looking ENE: the rug and the futon facing the
		# lens, the bedroom's lamp through the doorway beyond.
		"camera_origin": Vector3(-2.6, 1.62, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(-60.7), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"natalie_apartment_night": {
		"scene": "res://scenes/locales/natalie_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/natalie_apartment.glb",
		# (2026-10-10) THE SAME ROOM AT NIGHT: ch12 Hanged (after midnight to
		# 3:42 AM, "moonlight slanting through the blinds") and ch18 Moon (5:00
		# to 5:31 AM, before the Simons dawn) played on the afternoon light. The
		# three daylight directionals are suffixed to natalie_apartment; this
		# preset brings a moon through the W window and a dark env; the lamps
		# and the candle serve both.
		# Hanged Man / Moon. Living room 7×5.5 (godot x∈[-3.5,3.5],
		# z∈[0,-5.5], ceil 2.6) + an east wing (bedroom, bathroom) to x 7.3.
		# Draft 5 (2026-10-21): the futon on the E wall facing the W window,
		# the low reading table in front of it on the rug, the rug running
		# west to the record player in the SW corner; kitchenette NW with the
		# fridge, the spare corner NE, the bedroom doorway and the shut
		# bathroom door in the E wall, the desk under the SE window. Camera
		# in the SW corner looking ENE: the rug and the futon facing the
		# lens, the bedroom's lamp through the doorway beyond.
		"camera_origin": Vector3(-2.6, 1.62, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(-60.7), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1), "ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.34, 0.34, 0.46, 1), "ambient_energy": 0.42, "fog_color": Color(0.14, 0.14, 0.20, 1)},
		"suppress_input": true,
	},
	"natalie_apartment_night_open": {
		# (pass 545) the night with the front door open: Miriam at the door, ch18 n78-123
		"scene": "res://scenes/locales/natalie_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/natalie_apartment.glb",
		# (2026-10-10) THE SAME ROOM AT NIGHT: ch12 Hanged (after midnight to
		# 3:42 AM, "moonlight slanting through the blinds") and ch18 Moon (5:00
		# to 5:31 AM, before the Simons dawn) played on the afternoon light. The
		# three daylight directionals are suffixed to natalie_apartment; this
		# preset brings a moon through the W window and a dark env; the lamps
		# and the candle serve both.
		# Hanged Man / Moon. Living room 7×5.5 (godot x∈[-3.5,3.5],
		# z∈[0,-5.5], ceil 2.6) + an east wing (bedroom, bathroom) to x 7.3.
		# Draft 5 (2026-10-21): the futon on the E wall facing the W window,
		# the low reading table in front of it on the rug, the rug running
		# west to the record player in the SW corner; kitchenette NW with the
		# fridge, the spare corner NE, the bedroom doorway and the shut
		# bathroom door in the E wall, the desk under the SE window. Camera
		# in the SW corner looking ENE: the rug and the futon facing the
		# lens, the bedroom's lamp through the doorway beyond.
		"camera_origin": Vector3(-2.6, 1.62, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(-60.7), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1), "ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.34, 0.34, 0.46, 1), "ambient_energy": 0.42, "fog_color": Color(0.14, 0.14, 0.20, 1)},
		"suppress_input": true,
	},
	"simon_apartment": {
		"scene": "res://scenes/locales/simon_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/simon_apartment.glb",
		# XII Hanged Man — the studio dressed for the card (2026-09-27,
		# draft 40: the room was built in the support pass and never
		# given a preset). Room 5×7 (godot x∈[-2.5,2.5], z∈[0,-7],
		# ceil 2.8). Front window + fire escape on the S wall (z=0),
		# bed NE (godot 1.4,-5.7), armchair (0.5,-2.4) facing the TV on
		# its crate against the E wall (2.1,-2.4), the boot on its peg
		# on the W wall (z=-5.5), kitchenette W. Camera in the NE corner
		# by the bed looking SW: the armchair and the TV's crate in the
		# near ground, the boot on the far wall, the window and the fire
		# escape beyond — the things suspended, in one frame.
		"camera_origin": Vector3(2.0, 1.65, -6.5),
		"camera_rotation": Vector3(-0.08, 2.356, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	# ── VOL 5 — Lovers cameos — Elicia's apartment ───────────────
	"elicia_apartment": {
		"scene": "res://scenes/locales/elicia_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/elicia_apartment.glb",
		# SW corner looking NE across the sofa + coffee table toward
		# the vinyl shelf (east wall) and the recording nook (NE
		# corner). Room is 7×5.5m, ceiling 2.6 — eye 1.85 keeps the
		# crown molding out of frame. The old default yaw-180 vantage
		# faced the entry wall (the "abstract corners" complaint).
		# (2026-10-29, vol 5 pass) from the SW corner a floor lamp's shade and
		# the armchair filled the near frame. From just inside the front door
		# looking N: the desk and its monitors under the window (left), the
		# whiteboard, corkboard and poster on the N wall, the shelf, the
		# tripod, the kitchen counter and the ring light (right), the sofa's
		# back low in the foreground.
		"camera_origin": Vector3(0.0, 1.80, -0.45),
		"camera_rotation": Vector3(-0.08, 0.088, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	# ── VOL 5 — Emperor — Houston office ─────────────────────────
	"houston_office": {
		"scene": "res://scenes/locales/houston_office.tscn",
		"requires_glb": "res://assets/3d/locales/houston_office.glb",
		# Erica Campbell's partner office, twelve stories up (draft 4,
		# 2026-10-09: it was a cubicle floor). 9 x 7 (godot x in
		# [-4.5,4.5], z in [0,-7], ceil 3.0); the N and W walls are
		# floor-to-ceiling glass. Camera just inside her door, looking NW
		# across the teak desk to the corner glass and the city below.
		"camera_origin": Vector3(3.9, 1.62, -1.5),
		"camera_rotation": Vector3(-0.046, 0.945, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"houston_office_dusk": {
		# (pass 740) vol5 ch10 n147: 'The Houston dusk was now full color. The city was moving through its slow rich evening transitions': the glass wall showed noon. A dusk sky; the room's own light.
		"scene": "res://scenes/locales/houston_office.tscn",
		"requires_glb": "res://assets/3d/locales/houston_office.glb",
		# Erica Campbell's partner office, twelve stories up (draft 4,
		# 2026-10-09: it was a cubicle floor). 9 x 7 (godot x in
		# [-4.5,4.5], z in [0,-7], ceil 3.0); the N and W walls are
		# floor-to-ceiling glass. Camera just inside her door, looking NW
		# across the teak desk to the corner glass and the city below.
		"camera_origin": Vector3(3.9, 1.62, -1.5),
		"camera_rotation": Vector3(-0.046, 0.945, 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.20, 0.20, 0.38, 1), "sky_horizon": Color(0.92, 0.56, 0.34, 1),
			"ground_horizon": Color(0.30, 0.24, 0.22, 1), "ground_bottom": Color(0.10, 0.09, 0.10, 1),
			"ambient_color": Color(0.74, 0.60, 0.52, 1), "ambient_energy": 0.52, "fog_color": Color(0.58, 0.44, 0.38, 1)},
		"suppress_input": true,
	},
	"houston_design_studio": {
		"scene": "res://scenes/locales/houston_design_studio.tscn",
		"requires_glb": "res://assets/3d/locales/houston_design_studio.glb",
		# Anna Logue's office (draft 3, 2026-10-10: "her meticulously
		# greige Houston high-rise office, three floors down from" Erica's
		# firm — it was a brick-and-duct loft). 7 x 6 (godot x in
		# [-3.5,3.5], z in [0,-6], ceil 2.9), the N wall glass over the
		# city. Camera inside the door, looking NE at her desk, its three
		# monitors, the glass.
		# (2026-10-29) in from the door to mid-room, 3 m off the desk: from
		# the corner the desk and its three monitors were a strip at the
		# back of an empty greige box. Now the monitors (the text's subject
		# — the kerning, Slide 7, EMBER & ASH) face the lens, the curtain
		# wall and the city on the left.
		"camera_origin": Vector3(0.3, 1.55, -1.3),
		"camera_rotation": Vector3(-0.112, -0.740, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	# (pass 797) the high-rise itself, "three blocks back" (vol 5 ch 11 n142-147):
	# its plaza, glass front and lobby, a Saturday at ten
	# (build_houston_tower_plaza.py). The chapter's last six lines — Dean
	# smoking outside the no smoking sign, the desk clerk, the elevator to
	# nine-fifteen — played on Anna's desk nine floors up.
	"houston_tower_plaza": {
		"scene": "res://scenes/locales/houston_tower_plaza.tscn",
		"requires_glb": "res://assets/3d/locales/houston_tower_plaza.glb",
		"camera_origin": Vector3(-6.0, 1.7, 16.0),
		"camera_rotation": Vector3(0.1137, -0.5713, 0.0),
		"fov": 58.0,
		"suppress_input": true,
	},
	"houston_tower_lobby": {
		# from beside the desk, out through the glass front to the plaza:
		# "In the lobby of the high-rise ... watched a young Houston designer
		# cross the plaza" (ch11 n142)
		"scene": "res://scenes/locales/houston_tower_plaza.tscn",
		"requires_glb": "res://assets/3d/locales/houston_tower_plaza.glb",
		"camera_origin": Vector3(-5.0, 1.65, -12.0),
		"camera_rotation": Vector3(-0.0100, -2.8578, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	# ── VOL 5 — Cameos — Montreal + Olimpico ─────────────────────
	"montreal_apartment": {
		"scene": "res://scenes/locales/montreal_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/montreal_apartment.glb",
		# Temperance. Room 6×5 (godot x∈[-3,3], z∈[0,-5], ceil 2.8).
		# Mile-End winter apartment: sofa S-centre (blender -0.5,1.3 →
		# godot -0.5,-1.3), overflowing bookshelf E wall (godot
		# 2.5,-2.5), tall N window with snow-light + cast-iron radiator
		# under it (z=-4.8/-5), corner kitchenette NE with the French
		# press. Camera in the SW corner looking NE: sofa near-left, the
		# book wall at right, the cold N window glow centre-back. Cozy,
		# contained — the whole cluttered room in one frame.
		"camera_origin": Vector3(-2.0, 1.60, -0.7),
		"camera_rotation": Vector3(-0.04, deg_to_rad(-41.9), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"cafe_olimpico": {
		"scene": "res://scenes/locales/cafe_olimpico.tscn",
		"requires_glb": "res://assets/3d/locales/cafe_olimpico.glb",
		# The Sun. Room 8×6 (godot x∈[-4,4], z∈[0,-6], ceil 3.0).
		# Espresso bar along the N wall (blender y=5 → godot z=-5) with
		# the chrome 2-group machine dead-centre, pastry case at the E
		# end, two marble round tables mid-room (godot ±2,-1.8), vinyl
		# booth E wall, soccer pennants over the bar, bright SW/SE
		# windows. Camera just inside the S door, west of centre,
		# looking NNE: west marble table in the foreground, the bar +
		# espresso machine centre-back, pastry case + booth at right.
		# The brightest, most welcoming room of the eight.
		"camera_origin": Vector3(-2.0, 1.65, -0.8),
		"camera_rotation": Vector3(-0.04, deg_to_rad(-29.9), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	# ── VOL 5 — New Orleans cameos ───────────────────────────────
	"new_orleans_bar": {
		"scene": "res://scenes/locales/new_orleans_bar.tscn",
		"requires_glb": "res://assets/3d/locales/new_orleans_bar.glb",
		# The Iron Crow, draft 6 (2026-10-09): 13 x 9 m (godot x in
		# [-6.5,6.5], z in [0,-9], ceil 3.9). The long bar on the N side,
		# Douglas's corner booth SW under the beer neons, the pool table
		# mid-floor, the chalk-table corner SE. Camera just inside the
		# street door by the chalk corner, looking NW across the pool
		# table: the bar and its TV up on the N wall, the booth at left.
		"camera_origin": Vector3(3.6, 1.65, -0.9),
		"camera_rotation": Vector3(-0.045, deg_to_rad(56.1), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"new_orleans_office": {
		"scene": "res://scenes/locales/new_orleans_office.tscn",
		"requires_glb": "res://assets/3d/locales/new_orleans_office.glb",
		# The Chariot. Room 7×6 (godot x∈[-3.5,3.5], z∈[0,-6], ceil 3.2).
		# Heavy oak desk dead-centre (blender 0,3.5 → godot 0,-3.5),
		# tall afternoon window on the E wall (x=+3.5), bookcase W wall,
		# filing cabinet NE. Camera in the SW quadrant just inside the
		# door looking NE across the desk toward the window — 3/4 angle
		# so the oak desk + banker's lamp read with depth, not a flat
		# head-on stare.
		# (2026-10-29, vol 5 pass) The notes above describe drafts 1-3's 7 x 6 m
		# law office; draft 4 rebuilt it at the canon's twelve by ten feet
		# (3.66 x 3.05 m), and the old vantage then stood a step from the desk
		# looking into it. From the NE corner (the back door side) looking SW
		# with a wider lens: the leaded window and Jimmy's AC in the street
		# wall, the front door, the pinboard of notes, the desk with the lamp,
		# the rolled plans and the bourbon; the hard hat on the file cabinet
		# at the frame's left.
		"camera_origin": Vector3(1.45, 1.62, -2.75),
		"camera_rotation": Vector3(-0.14, 2.337, 0.0),
		"fov": 70.0,
		"suppress_input": true,
	},
	"new_orleans_apartment": {
		"scene": "res://scenes/locales/new_orleans_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/new_orleans_apartment.glb",
		# The Devil. Room 7×6 (godot x∈[-3.5,3.5], z∈[0,-6], ceil 3.4).
		# Four-poster canopy bed at the N end (blender 0,4.8 → godot
		# 0,-4.8, canopy top ~2.05), exposed-brick E wall (x=+3.5),
		# armoire W wall, ceiling fan centre. Camera in the SE quadrant
		# just inside the door looking NNW at the bed: canopy + brick
		# wall (frame right) with the tall room's headroom above. Eye
		# lifted to 1.80 for the 3.4m ceiling grandeur.
		# (2026-10-29, vol 5 pass) RE-AIMED: the old vantage near the door
		# looked NNW at the bare north wall and the kitchenette (the bed it
		# was aimed at moved to its own wing in draft 4). From the NE corner
		# looking SW (west of Jimmy's bass on its stand) the frame holds the two tall shuttered windows and their
		# iron galleries, the door between them, Jimmy's sofa with the
		# blanket tangle (W), the TV (frame right).
		"camera_origin": Vector3(1.6, 1.75, -5.2),
		"camera_rotation": Vector3(-0.06, 2.75, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"new_orleans_room": {
		"scene": "res://scenes/locales/new_orleans_room.tscn",
		"requires_glb": "res://assets/3d/locales/new_orleans_room.glb",
		# Spare boarding-house room 4×5 (godot x∈[-2,2], z∈[0,-5], ceil
		# 2.8). Single bed centre-north (blender 0,3.5 → godot 0,-3.5),
		# porcelain washbasin NE corner (godot 1.6,-4.5), nightstand NW,
		# sash window N wall, bare bulb on a cord. Camera in the SW corner
		# just inside the door looking NE across the room: bed centre-back,
		# washbasin at frame right, the worn geography in one contained wide.
		"camera_origin": Vector3(-1.3, 1.55, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(-28.7), 0.0),
		"fov": 58.0,
		# (2026-10-29) ch8's coda is Saturday night ("[mood:night]… the
		# room above the laundromat"): the bare bulb and the LAUNDROMAT
		# sign light it. It rendered the same as the afternoon twin — a
		# warm 0.85 directional (now 0.25) under a 0.7 warm ambient.
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.16, 0.12, 0.18, 1),
			"ground_horizon": Color(0.08, 0.07, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.30, 0.30, 1), "ambient_energy": 0.32, "fog_color": Color(0.12, 0.10, 0.12, 1)},
		"suppress_input": true,
	},
	"new_orleans_room_day": {
		"scene": "res://scenes/locales/new_orleans_room.tscn",
		"requires_glb": "res://assets/3d/locales/new_orleans_room.glb",
		# Spare boarding-house room 4×5 (godot x∈[-2,2], z∈[0,-5], ceil
		# 2.8). Single bed centre-north (blender 0,3.5 → godot 0,-3.5),
		# porcelain washbasin NE corner (godot 1.6,-4.5), nightstand NW,
		# sash window N wall, bare bulb on a cord. Camera in the SW corner
		# just inside the door looking NE across the room: bed centre-back,
		# washbasin at frame right, the worn geography in one contained wide.
		# (2026-10-11, pass 70) THE SAME PLACE at the other hour: ch20 Judgement: Jimmy Daigle at three o'clock, "the humid haze thickened",
		# the room above the laundromat by day on the bare-bulb night rig.
		# The authored rig is suffixed to new_orleans_room; this twin has its own lights and env.
		"camera_origin": Vector3(-1.3, 1.55, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(-28.7), 0.0),
		"fov": 58.0,
		"env": {"sky_top": Color(0.56, 0.62, 0.72, 1), "sky_horizon": Color(0.90, 0.86, 0.78, 1),
			"ground_horizon": Color(0.44, 0.42, 0.38, 1), "ground_bottom": Color(0.18, 0.18, 0.16, 1),
			"ambient_color": Color(0.84, 0.80, 0.74, 1), "ambient_energy": 0.85, "fog_color": Color(0.84, 0.80, 0.74, 1)},
		"suppress_input": true,
	},
	"hospice_room": {
		"scene": "res://scenes/locales/hospice_room.tscn",
		"requires_glb": "res://assets/3d/locales/hospice_room.glb",
		# Death. Room 6×5.5 (godot x∈[-3,3], z∈[0,-5.5], ceil 2.8).
		# Adjustable bed centre-north (blender 0,3.2 → godot 0,-3.2,
		# head raised toward the N window), soft-lit N window behind it
		# (z=-5.5), IV stand at the bed's right (godot 1,-4.2), vitals
		# cart at its left, the visitor's upholstered armchair south of
		# the bed (godot -1.2,-1.8), bedside table with flowers.
		# Camera in the SE quadrant looking NNW: the empty visitor chair
		# in the near foreground, the bed with the window's gentle glow
		# behind it — the vantage of the one who stays.
		"camera_origin": Vector3(1.8, 1.60, -0.8),
		"camera_rotation": Vector3(-0.05, deg_to_rad(36.2), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"hospice_room_night": {
		"scene": "res://scenes/locales/hospice_room.tscn",
		"requires_glb": "res://assets/3d/locales/hospice_room.glb",
		# (2026-10-10) THE SAME ROOM AT 3 AM: ch13 Death ("lit only by the small
		# under-cabinet light", 3 to 4:06 AM) played on the day's soft window.
		# The day rig is suffixed to hospice_room; this preset keeps the
		# under-cab practical and the hall spill, adds the monitor's glow,
		# and turns the sky and ambient to night.
		# Death. Room 6×5.5 (godot x∈[-3,3], z∈[0,-5.5], ceil 2.8).
		# Adjustable bed centre-north (blender 0,3.2 → godot 0,-3.2,
		# head raised toward the N window), soft-lit N window behind it
		# (z=-5.5), IV stand at the bed's right (godot 1,-4.2), vitals
		# cart at its left, the visitor's upholstered armchair south of
		# the bed (godot -1.2,-1.8), bedside table with flowers.
		# Camera in the SE quadrant looking NNW: the empty visitor chair
		# in the near foreground, the bed with the window's gentle glow
		# behind it — the vantage of the one who stays.
		"camera_origin": Vector3(1.8, 1.60, -0.8),
		"camera_rotation": Vector3(-0.05, deg_to_rad(18.0), 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.14, 0.14, 0.20, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.30, 0.32, 0.38, 1), "ambient_energy": 0.18, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
	},
	"county_line_station": {
		"scene": "res://scenes/locales/county_line_station.tscn",
		"requires_glb": "res://assets/3d/locales/county_line_station.glb",
		# (2026-10-10) vol5 ch18 The Moon, 7:52 AM: the gas station just past
		# the county-line sign. The two-island canopy (godot x -6..2, z -3),
		# the Subaru at pump one, the store's front with the ice machine and
		# the metal bench beside it, the exit with the traffic light where the
		# crow lands, the road west to the overpass over the bayou. From the
		# lot by the exit, SW to the Subaru at pump one under the canopy.
		"camera_origin": Vector3(4.00, 1.65, -7.50),
		"camera_rotation": Vector3(-0.004, 2.053, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"louisiana_road": {
		"scene": "res://scenes/locales/louisiana_road.tscn",
		"requires_glb": "res://assets/3d/locales/louisiana_road.glb",
		# Standing in the breakdown lane looking north up the road.
		"camera_origin": Vector3(-1.0, 2.30, -3.0),
		"camera_rotation": Vector3(-0.04, deg_to_rad(180.0), 0.0),
		"fov": 64.0,
		"suppress_input": true,
		"far": 1250.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# ── VOL 6 — Planned Community / Harmony Creek Estates ─────────
	# All vol6 presets use the same default cinematographic vantage:
	# entrance-looking-in at eye-height 2.30, north-facing, ~60° FOV.
	# Per-scene refinements via the gauntlet/VN debug overlay.
	"miller_kitchen": {
		"scene": "res://scenes/locales/miller_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/miller_kitchen.glb",
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the family room side of the wide opening, looking N across the island to the sink window (the cul-de-sac), the range, the fridge; the breakfast table at right.
		"camera_origin": Vector3(1.60, 1.65, 0.50),
		"camera_rotation": Vector3(-0.061, 0.391, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"miller_kitchen_ch17": {
		# (pass 405) ch17's table: "three kolaches", Anita's "small white bakery bag", "a peach
		# jar on the counter".
		"scene": "res://scenes/locales/miller_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/miller_kitchen.glb",
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the family room side of the wide opening, looking N across the island to the sink window (the cul-de-sac), the range, the fridge; the breakfast table at right.
		"camera_origin": Vector3(1.60, 1.65, 0.50),
		"camera_rotation": Vector3(-0.061, 0.391, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"miller_kitchen_ch11e": {
		# (pass 405) ch11, Eileen: "put the bakery bag on the table"; the cinnamon roll on "the
		# small plate Bianca had set in front of her".
		"scene": "res://scenes/locales/miller_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/miller_kitchen.glb",
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the family room side of the wide opening, looking N across the island to the sink window (the cul-de-sac), the range, the fridge; the breakfast table at right.
		"camera_origin": Vector3(1.60, 1.65, 0.50),
		"camera_rotation": Vector3(-0.061, 0.391, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"miller_kitchen_ch11": {
		# (pass 405) ch11: the French toast — "She goes back to the pan" … "She puts the
		# French toast pan in the sink to soak".
		"scene": "res://scenes/locales/miller_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/miller_kitchen.glb",
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the family room side of the wide opening, looking N across the island to the sink window (the cul-de-sac), the range, the fridge; the breakfast table at right.
		"camera_origin": Vector3(1.60, 1.65, 0.50),
		"camera_rotation": Vector3(-0.061, 0.391, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"miller_kitchen_ch11_plate": {
		# (pass 488) the ch11 kitchen once Bianca brings Sam the first plate (n95: "Two slices of French toast, with the powdered sugar and the small jug of warmed maple syrup ... She sets the plate in front of Sam"): the plate and the syrup jug at Sam's place (parts tagged __miller_kitchen_ch11_plate); the skillet, the bread and the eggs carry both views' tags
		# (pass 405) ch11: the French toast — "She goes back to the pan" … "She puts the
		# French toast pan in the sink to soak".
		"scene": "res://scenes/locales/miller_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/miller_kitchen.glb",
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the family room side of the wide opening, looking N across the island to the sink window (the cul-de-sac), the range, the fridge; the breakfast table at right.
		"camera_origin": Vector3(1.60, 1.65, 0.50),
		"camera_rotation": Vector3(-0.061, 0.391, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"miller_kitchen_ch9": {
		# (pass 405) ch9's coda: the spiral notebook at Sam's kitchen table, before "She takes
		# the notebook upstairs".
		"scene": "res://scenes/locales/miller_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/miller_kitchen.glb",
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the family room side of the wide opening, looking N across the island to the sink window (the cul-de-sac), the range, the fridge; the breakfast table at right.
		"camera_origin": Vector3(1.60, 1.65, 0.50),
		"camera_rotation": Vector3(-0.061, 0.391, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"miller_kitchen_ch5": {
		# (pass 405) ch5: "on the counter … a small stack of photographs she has pulled, over
		# the course of the afternoon, from the album in the hall closet".
		"scene": "res://scenes/locales/miller_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/miller_kitchen.glb",
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the family room side of the wide opening, looking N across the island to the sink window (the cul-de-sac), the range, the fridge; the breakfast table at right.
		"camera_origin": Vector3(1.60, 1.65, 0.50),
		"camera_rotation": Vector3(-0.061, 0.391, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"miller_kitchen_ch4": {
		# (pass 405) ch4: "He goes to the mudroom. Sam hears him put on his uniform" (the
		# uniform on its hanger, group mk_mike).
		"scene": "res://scenes/locales/miller_kitchen.tscn",
		# (pass 607) ch4 is a RAINY EVENING — "the window, which faces the cul-de-sac, which is dark
		# and full of rain and empty" (n15) — and it played in the day rig's sun: the window key
		# and the yard's sky light stripped, a storm-dusk sky in the panes, the room on its own light
		"strip": ["Key_KitchenWindow", "Back_BackYardCool", "Fill_Overhead"],   # every directional lights the street past the window too; the pendants carry the room
		"env": {"sky_top": Color(0.09, 0.11, 0.16, 1), "sky_horizon": Color(0.20, 0.22, 0.27, 1),
			"ground_horizon": Color(0.10, 0.11, 0.12, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1),
			"ambient_color": Color(0.36, 0.38, 0.46, 1), "ambient_energy": 0.32, "fog_color": Color(0.16, 0.17, 0.20, 1)},
		"requires_glb": "res://assets/3d/locales/miller_kitchen.glb",
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the family room side of the wide opening, looking N across the island to the sink window (the cul-de-sac), the range, the fridge; the breakfast table at right.
		"camera_origin": Vector3(1.60, 1.65, 0.50),
		"camera_rotation": Vector3(-0.061, 0.391, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"miller_kitchen_ch3": {
		# (pass 405) ch3: Sam "at the kitchen table … with a bowl of cereal and the sports page of
		# the New Auburn Sentinel"; the bowl and his mug in the drying rack.
		"scene": "res://scenes/locales/miller_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/miller_kitchen.glb",
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the family room side of the wide opening, looking N across the island to the sink window (the cul-de-sac), the range, the fridge; the breakfast table at right.
		"camera_origin": Vector3(1.60, 1.65, 0.50),
		"camera_rotation": Vector3(-0.061, 0.391, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"miller_kitchen_ch0": {
		# (pass 405) ch0's 6:24: Mike "standing at his kitchen counter", his coffee, "He puts the
		# phone on the counter."
		"scene": "res://scenes/locales/miller_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/miller_kitchen.glb",
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the family room side of the wide opening, looking N across the island to the sink window (the cul-de-sac), the range, the fridge; the breakfast table at right.
		"camera_origin": Vector3(1.60, 1.65, 0.50),
		"camera_rotation": Vector3(-0.061, 0.391, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"miller_kitchen_night": {
		"scene": "res://scenes/locales/miller_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/miller_kitchen.glb",
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the family room side of the wide opening, looking N across the island to the sink window (the cul-de-sac), the range, the fridge; the breakfast table at right.
		# (2026-10-11, pass 61) THE SAME PLACE at the other hour: ch2 (the kitchen table at night, after the Gas & Go lot) on the day
		# key through the sink window.
		# The authored rig is suffixed to miller_kitchen; this twin has its own lights and env.
		"camera_origin": Vector3(1.60, 1.65, 0.50),
		"camera_rotation": Vector3(-0.061, 0.391, 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
	},
	"miller_kitchen_ch4_late": {
		# MIDNIGHT (vol 6 ch4 n88, pass 452): 'At twelve-oh-eleven, he goes inside. His wife is awake. His wife is in the kitchen. There is coffee. There is, on the kitchen table, the blue tin from his sock drawer.' The night kitchen with the tin and two cups on the table (parts of this view); the white sedan is not at the curb tonight — it is following the van.
		"scene": "res://scenes/locales/miller_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/miller_kitchen.glb",
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the family room side of the wide opening, looking N across the island to the sink window (the cul-de-sac), the range, the fridge; the breakfast table at right.
		# (2026-10-11, pass 61) THE SAME PLACE at the other hour: ch2 (the kitchen table at night, after the Gas & Go lot) on the day
		# key through the sink window.
		# The authored rig is suffixed to miller_kitchen; this twin has its own lights and env.
		"camera_origin": Vector3(1.60, 1.65, 0.50),
		"camera_rotation": Vector3(-0.061, 0.391, 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
	},
	"centro_grocery_aisle": {
		"scene": "res://scenes/locales/centro_grocery_aisle.tscn",
		"requires_glb": "res://assets/3d/locales/centro_grocery_aisle.glb",
		# (pass 482, draft 7) TWELVE AISLES: 48 m wide now (godot x -25.4..22.8);
		# Aisles 1-4 west and 10-12 east of the old floor, the produce side
		# 10.4 m west, the deli/bakery/frozen/service desk/office 7.8 m east,
		# the produce walk-in through the north wall behind produce. This lens
		# and Aisles 5-9 did not move.
		# Centro Foods' sales floor at supermarket scale (2026-10-07: was a
		# 10 x 8 m box). 30 x 22 m under a 5.4 m structure: checkouts and the
		# service desk at the front, produce and its wet wall west, six
		# front-to-back gondolas (Aisles 5-9, Seven in the middle), dairy,
		# receiving and the meat counter along the back, deli, bakery and the
		# frozen bank east. From behind the checkouts by the service desk,
		# looking NW across the action alley to the aisle mouths and produce.
		"camera_origin": Vector3(11.80, 1.75, -6.00),
		"camera_rotation": Vector3(-0.035, 1.297, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"centro_lot_morning": {
		# vol6 ch16_dawn n87-119: "Diego clocks out. He goes out the back door. His truck is in its usual spot. BT's Altima is ... still in the lot." — thirty lines at the two vehicles (the El Diablito packet, the paper towels, BT pulling out, Diego sitting in his truck) played in the grocery aisle. The lot at eight in the morning, from the lane behind the team's row: the beige Altima left, the red pickup right, the storefront behind them.
		"scene": "res://scenes/locales/centro_grocery_aisle.tscn",
		"requires_glb": "res://assets/3d/locales/centro_grocery_aisle.glb",
		# (pass 482, draft 7) TWELVE AISLES: 48 m wide now (godot x -25.4..22.8);
		# Aisles 1-4 west and 10-12 east of the old floor, the produce side
		# 10.4 m west, the deli/bakery/frozen/service desk/office 7.8 m east,
		# the produce walk-in through the north wall behind produce. This lens
		# and Aisles 5-9 did not move.
		# Centro Foods' sales floor at supermarket scale (2026-10-07: was a
		# 10 x 8 m box). 30 x 22 m under a 5.4 m structure: checkouts and the
		# service desk at the front, produce and its wet wall west, six
		# front-to-back gondolas (Aisles 5-9, Seven in the middle), dairy,
		# receiving and the meat counter along the back, deli, bakery and the
		# frozen bank east. From behind the checkouts by the service desk,
		# looking NW across the action alley to the aisle mouths and produce.
		"camera_origin": Vector3(-5.4, 1.65, 12.5),
		"camera_rotation": Vector3(-0.13, 0.0, 0.0),   # tilted to the asphalt and the cars: level, a wide screen was 60% sky (wide_frame_audit)
		"fov": 64.0,
		# outside: the store's three "fluorescent" directionals off, a low
		# eastern sun (Morning_Sun__centro_lot_morning) and a morning sky
		"strip": ["Key_Fluor1", "Fill_Fluor2", "Back_Cool"],
		"env": {"sky_top": Color(0.36, 0.52, 0.80, 1), "sky_horizon": Color(0.86, 0.84, 0.80, 1),
			"ground_horizon": Color(0.52, 0.50, 0.48, 1), "ground_bottom": Color(0.22, 0.22, 0.23, 1),
			"ambient_color": Color(0.74, 0.76, 0.84, 1), "ambient_energy": 0.80, "fog_color": Color(0.80, 0.80, 0.82, 1)},
		"far": 400.0,
		"suppress_input": true,
	},
	"centro_lot_morning_gone": {
		# (pass 815) ch16 n111-119: 'He pulls out of the lot. Diego watches him go to the end of the row, signal left, turn out.' — BT's Altima gone from its stall
		# vol6 ch16_dawn n87-119: "Diego clocks out. He goes out the back door. His truck is in its usual spot. BT's Altima is ... still in the lot." — thirty lines at the two vehicles (the El Diablito packet, the paper towels, BT pulling out, Diego sitting in his truck) played in the grocery aisle. The lot at eight in the morning, from the lane behind the team's row: the beige Altima left, the red pickup right, the storefront behind them.
		"scene": "res://scenes/locales/centro_grocery_aisle.tscn",
		"requires_glb": "res://assets/3d/locales/centro_grocery_aisle.glb",
		# (pass 482, draft 7) TWELVE AISLES: 48 m wide now (godot x -25.4..22.8);
		# Aisles 1-4 west and 10-12 east of the old floor, the produce side
		# 10.4 m west, the deli/bakery/frozen/service desk/office 7.8 m east,
		# the produce walk-in through the north wall behind produce. This lens
		# and Aisles 5-9 did not move.
		# Centro Foods' sales floor at supermarket scale (2026-10-07: was a
		# 10 x 8 m box). 30 x 22 m under a 5.4 m structure: checkouts and the
		# service desk at the front, produce and its wet wall west, six
		# front-to-back gondolas (Aisles 5-9, Seven in the middle), dairy,
		# receiving and the meat counter along the back, deli, bakery and the
		# frozen bank east. From behind the checkouts by the service desk,
		# looking NW across the action alley to the aisle mouths and produce.
		"camera_origin": Vector3(-5.4, 1.65, 12.5),
		"camera_rotation": Vector3(-0.13, 0.0, 0.0),   # tilted to the asphalt and the cars: level, a wide screen was 60% sky (wide_frame_audit)
		"fov": 64.0,
		# outside: the store's three "fluorescent" directionals off, a low
		# eastern sun (Morning_Sun__centro_lot_morning) and a morning sky
		"strip": ["Key_Fluor1", "Fill_Fluor2", "Back_Cool", "Beige_Altima"],   # (pass 815) BT has pulled out (n110)
		"env": {"sky_top": Color(0.36, 0.52, 0.80, 1), "sky_horizon": Color(0.86, 0.84, 0.80, 1),
			"ground_horizon": Color(0.52, 0.50, 0.48, 1), "ground_bottom": Color(0.22, 0.22, 0.23, 1),
			"ambient_color": Color(0.74, 0.76, 0.84, 1), "ambient_energy": 0.80, "fog_color": Color(0.80, 0.80, 0.82, 1)},
		"far": 400.0,
		"suppress_input": true,
	},
	"centro_lot_seven": {
		# (pass 797) vol6 ch10 n253-290, seven oh-six: the night team's row as the line names it (Doug's pickup, Marisol's minivan, Russell's Chevy: NIGHT_TEAM_GROUPS), Doug and Diego in the lane behind the tailgates
		# vol6 ch16_dawn n87-119: "Diego clocks out. He goes out the back door. His truck is in its usual spot. BT's Altima is ... still in the lot." — thirty lines at the two vehicles (the El Diablito packet, the paper towels, BT pulling out, Diego sitting in his truck) played in the grocery aisle. The lot at eight in the morning, from the lane behind the team's row: the beige Altima left, the red pickup right, the storefront behind them.
		"scene": "res://scenes/locales/centro_grocery_aisle.tscn",
		"requires_glb": "res://assets/3d/locales/centro_grocery_aisle.glb",
		# (pass 482, draft 7) TWELVE AISLES: 48 m wide now (godot x -25.4..22.8);
		# Aisles 1-4 west and 10-12 east of the old floor, the produce side
		# 10.4 m west, the deli/bakery/frozen/service desk/office 7.8 m east,
		# the produce walk-in through the north wall behind produce. This lens
		# and Aisles 5-9 did not move.
		# Centro Foods' sales floor at supermarket scale (2026-10-07: was a
		# 10 x 8 m box). 30 x 22 m under a 5.4 m structure: checkouts and the
		# service desk at the front, produce and its wet wall west, six
		# front-to-back gondolas (Aisles 5-9, Seven in the middle), dairy,
		# receiving and the meat counter along the back, deli, bakery and the
		# frozen bank east. From behind the checkouts by the service desk,
		# looking NW across the action alley to the aisle mouths and produce.
		"camera_origin": Vector3(-5.4, 1.65, 12.5),
		"camera_rotation": Vector3(-0.13, 0.0, 0.0),   # tilted to the asphalt and the cars: level, a wide screen was 60% sky (wide_frame_audit)
		"fov": 64.0,
		# outside: the store's three "fluorescent" directionals off, a low
		# eastern sun (Morning_Sun__centro_lot_morning) and a morning sky
		"strip": ["Key_Fluor1", "Fill_Fluor2", "Back_Cool"],
		"env": {"sky_top": Color(0.36, 0.52, 0.80, 1), "sky_horizon": Color(0.86, 0.84, 0.80, 1),
			"ground_horizon": Color(0.52, 0.50, 0.48, 1), "ground_bottom": Color(0.22, 0.22, 0.23, 1),
			"ambient_color": Color(0.74, 0.76, 0.84, 1), "ambient_energy": 0.80, "fog_color": Color(0.80, 0.80, 0.82, 1)},
		"far": 400.0,
		"suppress_input": true,
	},
	"centro_break_room": {
		"scene": "res://scenes/locales/centro_break_room.tscn",
		"requires_glb": "res://assets/3d/locales/centro_break_room.glb",
		# DRAFT 3 (2026-10-09): 7.2 x 5.6; camera in the corridor doorway
		# looking N over the crew table to Doug's chair and the kitchenette.
		"camera_origin": Vector3(0.60, 1.62, -0.65),
		"camera_rotation": Vector3(-0.162, deg_to_rad(20.0), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"centro_break_room_book": {
		# (pass 601) ch22_inventory n194-213: the Karamazov on the floor beside Doug's chair
		"scene": "res://scenes/locales/centro_break_room.tscn",
		"requires_glb": "res://assets/3d/locales/centro_break_room.glb",
		# DRAFT 3 (2026-10-09): 7.2 x 5.6; camera in the corridor doorway
		# looking N over the crew table to Doug's chair and the kitchenette.
		"camera_origin": Vector3(0.60, 1.62, -0.65),
		"camera_rotation": Vector3(-0.162, deg_to_rad(20.0), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"centro_break_room_horchata": {
		# (pass 601) ch16_dawn n21-28: the medium horchata on the table in front of Doug
		"scene": "res://scenes/locales/centro_break_room.tscn",
		"requires_glb": "res://assets/3d/locales/centro_break_room.glb",
		# DRAFT 3 (2026-10-09): 7.2 x 5.6; camera in the corridor doorway
		# looking N over the crew table to Doug's chair and the kitchenette.
		"camera_origin": Vector3(0.60, 1.62, -0.65),
		"camera_rotation": Vector3(-0.162, deg_to_rad(20.0), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"kowalski_kitchen": {
		"scene": "res://scenes/locales/kowalski_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/kowalski_kitchen.glb",
		# DRAFT 5 (2026-10-09): kitchen E + family room W, 10 x 6.4 (godot x in
		# [-5,5], z in [0,-6.4]); camera inside the garage door looking NW.
		"camera_origin": Vector3(3.70, 1.62, -0.85),
		"camera_rotation": Vector3(-0.100, deg_to_rad(51.4), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"kowalski_kitchen_sunday": {
		# (pass 600) ch23_sleep n57: the Sunday dinner, chicken and rice, her glass of red
		"scene": "res://scenes/locales/kowalski_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/kowalski_kitchen.glb",
		# DRAFT 5 (2026-10-09): kitchen E + family room W, 10 x 6.4 (godot x in
		# [-5,5], z in [0,-6.4]); camera inside the garage door looking NW.
		"camera_origin": Vector3(3.70, 1.62, -0.85),
		"camera_rotation": Vector3(-0.100, deg_to_rad(51.4), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"kowalski_kitchen_stickers": {
		# (pass 600) ch19_chains n105: 'the second-to-last page of the sticker activity book'
		"scene": "res://scenes/locales/kowalski_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/kowalski_kitchen.glb",
		# DRAFT 5 (2026-10-09): kitchen E + family room W, 10 x 6.4 (godot x in
		# [-5,5], z in [0,-6.4]); camera inside the garage door looking NW.
		"camera_origin": Vector3(3.70, 1.62, -0.85),
		"camera_rotation": Vector3(-0.100, deg_to_rad(51.4), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"kowalski_kitchen_dinner": {
		# (pass 600) ch19_chains n130: Anita's enchiladas, the cinnamon coffee cake for dessert
		# (pass 600) ch19_chains n105: 'the second-to-last page of the sticker activity book'
		"scene": "res://scenes/locales/kowalski_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/kowalski_kitchen.glb",
		# DRAFT 5 (2026-10-09): kitchen E + family room W, 10 x 6.4 (godot x in
		# [-5,5], z in [0,-6.4]); camera inside the garage door looking NW.
		"camera_origin": Vector3(3.70, 1.62, -0.85),
		"camera_rotation": Vector3(-0.100, deg_to_rad(51.4), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"kowalski_kitchen_coffee": {
		# (pass 600) ch19_chains n25: 'Anita is at the kitchen table with a cup of coffee'; Ben's phone when Maya texts
		"scene": "res://scenes/locales/kowalski_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/kowalski_kitchen.glb",
		# DRAFT 5 (2026-10-09): kitchen E + family room W, 10 x 6.4 (godot x in
		# [-5,5], z in [0,-6.4]); camera inside the garage door looking NW.
		"camera_origin": Vector3(3.70, 1.62, -0.85),
		"camera_rotation": Vector3(-0.100, deg_to_rad(51.4), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"kowalski_kitchen_friday": {
		# (pass 600) the Fridays (vol6 ch13_home, ch19_depthchart): 'Bill is, by Bill tradition, doing the Friday crossword in pen'
		"scene": "res://scenes/locales/kowalski_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/kowalski_kitchen.glb",
		# DRAFT 5 (2026-10-09): kitchen E + family room W, 10 x 6.4 (godot x in
		# [-5,5], z in [0,-6.4]); camera inside the garage door looking NW.
		"camera_origin": Vector3(3.70, 1.62, -0.85),
		"camera_rotation": Vector3(-0.100, deg_to_rad(51.4), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"kowalski_kitchen_friday_feet": {
		"strip": ["Couch_Daisy_"],   # (pass 698) she is at Bill's feet, under the table (kk_mpe's Morning_Daisy)
		# (pass 698) vol6 ch13_home n8-34: 'Daisy, the family's twelve-year-old golden, is at Bill's feet' (n13) — under the table at Bill's chair, not on the couch; back to kowalski_kitchen_friday at n35 'He sits with Daisy on the couch'
		# (pass 600) the Fridays (vol6 ch13_home, ch19_depthchart): 'Bill is, by Bill tradition, doing the Friday crossword in pen'
		"scene": "res://scenes/locales/kowalski_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/kowalski_kitchen.glb",
		# DRAFT 5 (2026-10-09): kitchen E + family room W, 10 x 6.4 (godot x in
		# [-5,5], z in [0,-6.4]); camera inside the garage door looking NW.
		"camera_origin": Vector3(3.70, 1.62, -0.85),
		"camera_rotation": Vector3(-0.100, deg_to_rad(51.4), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"kowalski_kitchen_morning": {
		# (pass 600) the morning after (vol6 ch8): Anita's coffee at the table, Gracie's cereal on the counter
		# (pass 636) Daisy is under the table this morning (n14, n23), not on the couch
		"strip": ["Couch_Daisy_"],
		"scene": "res://scenes/locales/kowalski_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/kowalski_kitchen.glb",
		# DRAFT 5 (2026-10-09): kitchen E + family room W, 10 x 6.4 (godot x in
		# [-5,5], z in [0,-6.4]); camera inside the garage door looking NW.
		"camera_origin": Vector3(3.70, 1.62, -0.85),
		"camera_rotation": Vector3(-0.100, deg_to_rad(51.4), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"kowalski_kitchen_morning_phone": {
		# (pass 600) ch8 n24: 'Anita slides her phone across the table'
		# (pass 600) the morning after (vol6 ch8): Anita's coffee at the table, Gracie's cereal on the counter
		# (pass 636) Daisy is under the table this morning (n14, n23), not on the couch
		"strip": ["Couch_Daisy_"],
		"scene": "res://scenes/locales/kowalski_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/kowalski_kitchen.glb",
		# DRAFT 5 (2026-10-09): kitchen E + family room W, 10 x 6.4 (godot x in
		# [-5,5], z in [0,-6.4]); camera inside the garage door looking NW.
		"camera_origin": Vector3(3.70, 1.62, -0.85),
		"camera_rotation": Vector3(-0.100, deg_to_rad(51.4), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"kowalski_kitchen_morning_eggs": {
		# (pass 600) ch8 n30: 'Bill brings over a plate. Two eggs over-easy, two pieces of toast, a strip of bacon'
		# (pass 600) ch8 n24: 'Anita slides her phone across the table'
		# (pass 600) the morning after (vol6 ch8): Anita's coffee at the table, Gracie's cereal on the counter
		# (pass 636) Daisy is under the table this morning (n14, n23), not on the couch
		"strip": ["Couch_Daisy_"],
		"scene": "res://scenes/locales/kowalski_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/kowalski_kitchen.glb",
		# DRAFT 5 (2026-10-09): kitchen E + family room W, 10 x 6.4 (godot x in
		# [-5,5], z in [0,-6.4]); camera inside the garage door looking NW.
		"camera_origin": Vector3(3.70, 1.62, -0.85),
		"camera_rotation": Vector3(-0.100, deg_to_rad(51.4), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"kowalski_basement": {
		# (pass 564) the basement bedroom a storey down: Maya wakes there, ch8 n5-8
		# ("a real bedroom with a real door ... a small high window through which
		# the morning light comes in low and yellow"). The room is godot x 2.0..6.0,
		# z 0.6..5.4, floor y -2.60 (build_basement_bedroom_2026_12); camera in its
		# SW corner looking NE over the bed to the window. Its own light rig
		# (Basement_*__kowalski_basement), not the kitchen's.
		"scene": "res://scenes/locales/kowalski_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/kowalski_kitchen.glb",
		"camera_origin": Vector3(2.50, -1.05, 5.00),
		"camera_rotation": Vector3(-0.151, -0.688, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"kowalski_kitchen_night": {
		"scene": "res://scenes/locales/kowalski_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/kowalski_kitchen.glb",
		# (2026-11-09) THE SAME KITCHEN AT NIGHT: vol 6 ch7, home from the
		# hospital late on a Saturday — "The Kowalski house, when they arrive,
		# is dark except for the kitchen light"; "Outside, the Texas night does
		# its small late-Saturday work." The daylight key and fill and the
		# family room's lamps are suffixed to the day key; here the pendant
		# and the under-cabinet light carry the room, a low moon through the
		# back windows, and the window shows the yard at night
		# (kowalski_kitchen_window_night — to generate).
		"camera_origin": Vector3(3.70, 1.62, -0.85),
		"camera_rotation": Vector3(-0.100, deg_to_rad(51.4), 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.14, 0.12, 0.16, 1),
			"ground_horizon": Color(0.09, 0.08, 0.09, 1), "ground_bottom": Color(0.04, 0.04, 0.04, 1),
			"ambient_color": Color(0.40, 0.34, 0.30, 1), "ambient_energy": 0.42, "fog_color": Color(0.12, 0.10, 0.10, 1)},
		"suppress_input": true,
	},
	"kowalski_kitchen_night_coffee": {
		# (pass 600) ch19_chains n189, 10:15 PM: 'the small under-cabinet light on, drinking her morning coffee'
		"scene": "res://scenes/locales/kowalski_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/kowalski_kitchen.glb",
		# (2026-11-09) THE SAME KITCHEN AT NIGHT: vol 6 ch7, home from the
		# hospital late on a Saturday — "The Kowalski house, when they arrive,
		# is dark except for the kitchen light"; "Outside, the Texas night does
		# its small late-Saturday work." The daylight key and fill and the
		# family room's lamps are suffixed to the day key; here the pendant
		# and the under-cabinet light carry the room, a low moon through the
		# back windows, and the window shows the yard at night
		# (kowalski_kitchen_window_night — to generate).
		"camera_origin": Vector3(3.70, 1.62, -0.85),
		"camera_rotation": Vector3(-0.100, deg_to_rad(51.4), 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.14, 0.12, 0.16, 1),
			"ground_horizon": Color(0.09, 0.08, 0.09, 1), "ground_bottom": Color(0.04, 0.04, 0.04, 1),
			"ambient_color": Color(0.40, 0.34, 0.30, 1), "ambient_energy": 0.42, "fog_color": Color(0.12, 0.10, 0.10, 1)},
		"suppress_input": true,
	},
	"henderson_kitchen": {
		"scene": "res://scenes/locales/henderson_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/henderson_kitchen.glb",
		# Family kitchen 6.5×5.5 (godot x∈[-3.25,3.25], z∈[0,-5.5], ceil
		# 2.6). Table centre (godot 0,-2.75), sink under its window NW
		# (-1.625,-5.1), stove N (1.625,-5.1), fridge and the basement
		# door on the E wall. Draft 5 (2026-11-10): the S wall is the
		# house front (closed, one window); the kitchen DOORWAY is in the
		# W wall (z -0.95..-2.05) onto the front hall (x -5.55..-3.35:
		# front door, the stair up) and the dining room past it (the lamp
		# on its small table at x -9.6). Camera in the SE corner looking
		# NW across the table: the sink wall, and the doorway with the
		# hall and the lamp through it at frame left.
		"camera_origin": Vector3(2.2, 1.58, -0.8),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"henderson_kitchen_tea": {
		# (pass 705) vol6 ch6_jesse_bedroom n29-30: 'She makes a pitcher of iced tea' — Eileen's pitcher on the counter between the sink and the stove, a glass poured beside it
		"scene": "res://scenes/locales/henderson_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/henderson_kitchen.glb",
		# Family kitchen 6.5×5.5 (godot x∈[-3.25,3.25], z∈[0,-5.5], ceil
		# 2.6). Table centre (godot 0,-2.75), sink under its window NW
		# (-1.625,-5.1), stove N (1.625,-5.1), fridge and the basement
		# door on the E wall. Draft 5 (2026-11-10): the S wall is the
		# house front (closed, one window); the kitchen DOORWAY is in the
		# W wall (z -0.95..-2.05) onto the front hall (x -5.55..-3.35:
		# front door, the stair up) and the dining room past it (the lamp
		# on its small table at x -9.6). Camera in the SE corner looking
		# NW across the table: the sink wall, and the doorway with the
		# hall and the lamp through it at frame left.
		"camera_origin": Vector3(2.2, 1.58, -0.8),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"henderson_kitchen_night": {
		# (pass 595) THE SAME KITCHEN AT NIGHT: ch14_live_oak n65 (after practice), ch22_sunday n6 (1:15 AM), ch23_sleep n130 (11:18 PM). The window sun stripped, a night sky in the cut windows, the room on its ceiling light
		"strip": ["Key_KitchenWindow", "Back_BackYardCool", "Fill_Overhead"],   # (pass 595) night: every directional lit the yard past the window too
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.14, 0.12, 0.16, 1),
			"ground_horizon": Color(0.09, 0.08, 0.09, 1), "ground_bottom": Color(0.04, 0.04, 0.04, 1),
			"ambient_color": Color(0.40, 0.34, 0.30, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.10, 0.10, 1)},
		"scene": "res://scenes/locales/henderson_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/henderson_kitchen.glb",
		# Family kitchen 6.5×5.5 (godot x∈[-3.25,3.25], z∈[0,-5.5], ceil
		# 2.6). Table centre (godot 0,-2.75), sink under its window NW
		# (-1.625,-5.1), stove N (1.625,-5.1), fridge and the basement
		# door on the E wall. Draft 5 (2026-11-10): the S wall is the
		# house front (closed, one window); the kitchen DOORWAY is in the
		# W wall (z -0.95..-2.05) onto the front hall (x -5.55..-3.35:
		# front door, the stair up) and the dining room past it (the lamp
		# on its small table at x -9.6). Camera in the SE corner looking
		# NW across the table: the sink wall, and the doorway with the
		# hall and the lamp through it at frame left.
		"camera_origin": Vector3(2.2, 1.58, -0.8),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"henderson_kitchen_night_late": {
		# (pass 597) 1:15 AM (vol6 ch22_sunday n6-8): Jesse's plate of enchiladas at the table
		# (pass 595) THE SAME KITCHEN AT NIGHT: ch14_live_oak n65 (after practice), ch22_sunday n6 (1:15 AM), ch23_sleep n130 (11:18 PM). The window sun stripped, a night sky in the cut windows, the room on its ceiling light
		"strip": ["Key_KitchenWindow", "Back_BackYardCool", "Fill_Overhead"],   # (pass 595) night: every directional lit the yard past the window too
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.14, 0.12, 0.16, 1),
			"ground_horizon": Color(0.09, 0.08, 0.09, 1), "ground_bottom": Color(0.04, 0.04, 0.04, 1),
			"ambient_color": Color(0.40, 0.34, 0.30, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.10, 0.10, 1)},
		"scene": "res://scenes/locales/henderson_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/henderson_kitchen.glb",
		# Family kitchen 6.5×5.5 (godot x∈[-3.25,3.25], z∈[0,-5.5], ceil
		# 2.6). Table centre (godot 0,-2.75), sink under its window NW
		# (-1.625,-5.1), stove N (1.625,-5.1), fridge and the basement
		# door on the E wall. Draft 5 (2026-11-10): the S wall is the
		# house front (closed, one window); the kitchen DOORWAY is in the
		# W wall (z -0.95..-2.05) onto the front hall (x -5.55..-3.35:
		# front door, the stair up) and the dining room past it (the lamp
		# on its small table at x -9.6). Camera in the SE corner looking
		# NW across the table: the sink wall, and the doorway with the
		# hall and the lamp through it at frame left.
		"camera_origin": Vector3(2.2, 1.58, -0.8),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"henderson_kitchen_lyrics": {
		# (pass 581) ch22, after the show: the lyric sheet on the table in front of Jim — "at twelve thirty-one. The kitchen light is on" (pass 595: night)
		"strip": ["Key_KitchenWindow", "Back_BackYardCool", "Fill_Overhead"],   # (pass 595) night: every directional lit the yard past the window too
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.14, 0.12, 0.16, 1),
			"ground_horizon": Color(0.09, 0.08, 0.09, 1), "ground_bottom": Color(0.04, 0.04, 0.04, 1),
			"ambient_color": Color(0.40, 0.34, 0.30, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.10, 0.10, 1)},
		"scene": "res://scenes/locales/henderson_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/henderson_kitchen.glb",
		# Family kitchen 6.5×5.5 (godot x∈[-3.25,3.25], z∈[0,-5.5], ceil
		# 2.6). Table centre (godot 0,-2.75), sink under its window NW
		# (-1.625,-5.1), stove N (1.625,-5.1), fridge and the basement
		# door on the E wall. Draft 5 (2026-11-10): the S wall is the
		# house front (closed, one window); the kitchen DOORWAY is in the
		# W wall (z -0.95..-2.05) onto the front hall (x -5.55..-3.35:
		# front door, the stair up) and the dining room past it (the lamp
		# on its small table at x -9.6). Camera in the SE corner looking
		# NW across the table: the sink wall, and the doorway with the
		# hall and the lamp through it at frame left.
		"camera_origin": Vector3(2.2, 1.58, -0.8),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"henderson_kitchen_prints": {
		# (pass 581) ch20: Jim's contact prints on the kitchen table
		"scene": "res://scenes/locales/henderson_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/henderson_kitchen.glb",
		# Family kitchen 6.5×5.5 (godot x∈[-3.25,3.25], z∈[0,-5.5], ceil
		# 2.6). Table centre (godot 0,-2.75), sink under its window NW
		# (-1.625,-5.1), stove N (1.625,-5.1), fridge and the basement
		# door on the E wall. Draft 5 (2026-11-10): the S wall is the
		# house front (closed, one window); the kitchen DOORWAY is in the
		# W wall (z -0.95..-2.05) onto the front hall (x -5.55..-3.35:
		# front door, the stair up) and the dining room past it (the lamp
		# on its small table at x -9.6). Camera in the SE corner looking
		# NW across the table: the sink wall, and the doorway with the
		# hall and the lamp through it at frame left.
		"camera_origin": Vector3(2.2, 1.58, -0.8),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"henderson_kitchen_supper": {
		# (pass 396) the same kitchen with the SUPPER on the table — the pot
		# roast, the place settings, the table mug (parts tagged
		# __henderson_kitchen_supper): vol 6 ch7 and ch23. Every other
		# chapter in this kitchen sees the table without it.
		"scene": "res://scenes/locales/henderson_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/henderson_kitchen.glb",
		# Family kitchen 6.5×5.5 (godot x∈[-3.25,3.25], z∈[0,-5.5], ceil
		# 2.6). Table centre (godot 0,-2.75), sink under its window NW
		# (-1.625,-5.1), stove N (1.625,-5.1), fridge and the basement
		# door on the E wall. Draft 5 (2026-11-10): the S wall is the
		# house front (closed, one window); the kitchen DOORWAY is in the
		# W wall (z -0.95..-2.05) onto the front hall (x -5.55..-3.35:
		# front door, the stair up) and the dining room past it (the lamp
		# on its small table at x -9.6). Camera in the SE corner looking
		# NW across the table: the sink wall, and the doorway with the
		# hall and the lamp through it at frame left.
		"camera_origin": Vector3(2.2, 1.58, -0.8),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"cosmic_comics_interior": {
		"scene": "res://scenes/locales/cosmic_comics_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cosmic_comics_interior.glb",
		# (pass 481, draft 6) the shop runs 16 m now (godot x∈[-5,5], z∈[0,-16],
		# ceil 2.8, purple walls): the counter at the FRONT east (godot
		# 2.7..3.7, z -3.2..-5.6), the new-arrivals wall and the indie rack on
		# the front floor, the back-issue rows, manga wall, YA and Pokemon in
		# the back half, the office through the N wall at z -16. The notes
		# below are the 10 x 8 draft's.
		# Comic-shop back-issue floor 10×8 (godot x∈[-5,5], z∈[0,-8], ceil
		# 2.8, purple walls). Two long back-issue bins run E-W mid-room
		# (blender y=2.8 & 5.2 → godot z=-2.8 & -5.2, x∈[-2.5,2.5]),
		# register counter NE (blender 2.5,6.5 → godot 2.5,-6.5), revolving
		# spinner rack NW corner, action-figure pegwall E wall. Camera in
		# the SE quadrant just inside the door looking NW across the bins
		# toward the spinner: bins mid-frame, register at right, wide FOV.
		# RE-VANTAGED 2026-09-03 by vantage_obstruction_audit --propose
		# (user: "another establishing shot that is 90 percent wall").
		"camera_origin": Vector3(4.50, 1.68, -0.55),
		"camera_rotation": Vector3(-0.05, 0.785, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"cosmic_comics_interior_morning": {
		# the shop at ten AM: the painted Galactus laid across the floor in long purple bars
		"scene": "res://scenes/locales/cosmic_comics_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cosmic_comics_interior.glb",
		# (pass 481, draft 6) the shop runs 16 m now (godot x∈[-5,5], z∈[0,-16],
		# ceil 2.8, purple walls): the counter at the FRONT east (godot
		# 2.7..3.7, z -3.2..-5.6), the new-arrivals wall and the indie rack on
		# the front floor, the back-issue rows, manga wall, YA and Pokemon in
		# the back half, the office through the N wall at z -16. The notes
		# below are the 10 x 8 draft's.
		# Comic-shop back-issue floor 10×8 (godot x∈[-5,5], z∈[0,-8], ceil
		# 2.8, purple walls). Two long back-issue bins run E-W mid-room
		# (blender y=2.8 & 5.2 → godot z=-2.8 & -5.2, x∈[-2.5,2.5]),
		# register counter NE (blender 2.5,6.5 → godot 2.5,-6.5), revolving
		# spinner rack NW corner, action-figure pegwall E wall. Camera in
		# the SE quadrant just inside the door looking NW across the bins
		# toward the spinner: bins mid-frame, register at right, wide FOV.
		# RE-VANTAGED 2026-09-03 by vantage_obstruction_audit --propose
		# (user: "another establishing shot that is 90 percent wall").
		"camera_origin": Vector3(4.50, 1.68, -0.55),
		"camera_rotation": Vector3(-0.05, 0.785, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"cosmic_comics_back_office": {
		"scene": "res://scenes/locales/cosmic_comics_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cosmic_comics_interior.glb",
		# ONE SET WITH THE SHOP (2026-10-09): the office is built behind the
		# shop's back-office doorway (godot x 1.3..5.9, z -8.0..-13.2) from the
		# office builder's own functions (BO_ parts); its markers + rig are
		# the `__cosmic_comics_back_office` ones in the shop scene. Camera
		# just inside the doorway looking NW across the office: filing
		# cabinets frame-left, the desk + monitor at the N end.
		# (pass 481) the shop runs 16 m now: the office stands 8 m further back
		"camera_origin": Vector3(5.10, 1.60, -16.60),
		"camera_rotation": Vector3(-0.05, deg_to_rad(43.7), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"cosmic_comics_back_office_coda": {
		# (pass 587) ch3's coda, Tuesday night: the folder open on Rick's desk — the map, the Polaroid, the envelope
		"scene": "res://scenes/locales/cosmic_comics_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cosmic_comics_interior.glb",
		# ONE SET WITH THE SHOP (2026-10-09): the office is built behind the
		# shop's back-office doorway (godot x 1.3..5.9, z -8.0..-13.2) from the
		# office builder's own functions (BO_ parts); its markers + rig are
		# the `__cosmic_comics_back_office` ones in the shop scene. Camera
		# just inside the doorway looking NW across the office: filing
		# cabinets frame-left, the desk + monitor at the N end.
		# (pass 481) the shop runs 16 m now: the office stands 8 m further back
		"camera_origin": Vector3(5.10, 1.60, -16.60),
		"camera_rotation": Vector3(-0.05, deg_to_rad(43.7), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"cosmic_comics_back_office_coda_dark": {
		# (pass 718) vol6 ch3_coda n22-23: 'He turns off the lamp. He sits in the dark.' — the bare bulb, the desk lamp and the office's key stripped; the shop's glow through the doorway only
		# (pass 587) ch3's coda, Tuesday night: the folder open on Rick's desk — the map, the Polaroid, the envelope
		# the folder's parts are the lit coda's only, and rightly: "He puts them in the fireproof box" at n21
		"strip": ["Key_BareBulb", "Fill_Desk", "Back_Stack", "BO_Bulb_Glass_Practical", "BO_DeskLamp_Head_Practical",
			"Key_FluorViolet", "Fill_CRTBlue", "Back_PurpleRack"],   # the shop's three directionals light the office too: closed for the night
		"env": {"ambient_color": Color(0.40, 0.44, 0.64, 1), "ambient_energy": 0.90, "fog_color": Color(0.10, 0.10, 0.14, 1)},   # dark and legible (0.36 was black)
		"scene": "res://scenes/locales/cosmic_comics_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cosmic_comics_interior.glb",
		# ONE SET WITH THE SHOP (2026-10-09): the office is built behind the
		# shop's back-office doorway (godot x 1.3..5.9, z -8.0..-13.2) from the
		# office builder's own functions (BO_ parts); its markers + rig are
		# the `__cosmic_comics_back_office` ones in the shop scene. Camera
		# just inside the doorway looking NW across the office: filing
		# cabinets frame-left, the desk + monitor at the N end.
		# (pass 481) the shop runs 16 m now: the office stands 8 m further back
		"camera_origin": Vector3(5.10, 1.60, -16.60),
		"camera_rotation": Vector3(-0.05, deg_to_rad(43.7), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"ben_bedroom": {
		"scene": "res://scenes/locales/ben_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/ben_bedroom.glb",
		# Ben Kowalski's room (vol6 ch23 "Sleep", ch19). Tidy athlete's
		# 3.6×4.0 (godot x∈[-1.8,1.8], z∈[0,-4.0], ceil 2.5). Twin-XL
		# headboard EAST (unique footprint), Mister the cat curled at
		# the foot, the door cracked the canon way, desk + 9:48 clock
		# WEST with the depth chart taped above, gear corner NW.
		# Camera SW by the cracked door looking NE at the bed.
		"camera_origin": Vector3(-1.2, 1.5, -0.7),
		"camera_rotation": Vector3(-0.253, -0.712, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"ben_bedroom_dark": {
		# (pass 717) Ben's room with the lamp off: 'He turns off the lamp. / The room is dark.' (ch19 n213-218), 'The room is dark.' (ch23_sleep n92-96), 'Ben is asleep' (ch20_prints n136) — the desk lamp and the room's key stripped; the moon in the window and the bounce at the foot of the bed where Mister curls
		"strip": ["DeskLamp_Practical", "Fill_Door_Backpack", "Key"],   # the lamp and the room's key; the moon, the cool fill and the foot-of-the-bed bounce stay
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.12, 0.12, 0.17, 1),
			"ground_horizon": Color(0.08, 0.08, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.40, 0.46, 0.64, 1), "ambient_energy": 0.80, "fog_color": Color(0.10, 0.10, 0.14, 1)},   # dark, and legible: at 0.34 the lamp insert and the cat were black
		"scene": "res://scenes/locales/ben_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/ben_bedroom.glb",
		# Ben Kowalski's room (vol6 ch23 "Sleep", ch19). Tidy athlete's
		# 3.6×4.0 (godot x∈[-1.8,1.8], z∈[0,-4.0], ceil 2.5). Twin-XL
		# headboard EAST (unique footprint), Mister the cat curled at
		# the foot, the door cracked the canon way, desk + 9:48 clock
		# WEST with the depth chart taped above, gear corner NW.
		# Camera SW by the cracked door looking NE at the bed.
		"camera_origin": Vector3(-1.2, 1.5, -0.7),
		"camera_rotation": Vector3(-0.253, -0.712, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"coach_k_bedroom": {
		"scene": "res://scenes/locales/coach_k_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/coach_k_bedroom.glb",
		# Coach K + Eileen's master bedroom (vol6 ch19 final beat).
		# 4.4×4.6 grown-couple's room: queen centered NORTH, matched
		# nightstands (his: clock glow, glasses, sports section), the
		# ceiling fan he stares at, dresser EAST with twenty years of
		# sediment, curtain seam of night WEST. Near-dark. Camera
		# south-center looking N at the bed under the fan.
		"camera_origin": Vector3(-1.4, 1.5, -0.8),
		"camera_rotation": Vector3(-0.192, -0.543, 0.0),
		"fov": 58.0,
		"suppress_input": true,
	},
	"kowalski_front_yard": {
		"scene": "res://scenes/locales/kowalski_backyard.tscn",
		"requires_glb": "res://assets/3d/locales/kowalski_backyard.glb",
		# (2026-10-10) vol6 ch19 "The Chains": the FRONT of the Kowalski house
		# (godot z 5.2 to the street at z 18): the stoop and the bed beside it
		# where Bill pulls weeds on Friday afternoons, the garage, the
		# driveway with Ben's Civic, the lawn, the street. From the sidewalk,
		# NE up the lawn to the house front, the bed at left.
		"camera_origin": Vector3(-4.00, 1.65, 13.80),
		"camera_rotation": Vector3(-0.024, -0.626, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"kowalski_front_yard_night": {
		# (pass 605) vol6 ch7 n92 / n108: 'Outside, the Texas night does its small late-Saturday work' — the Kowalski house from the street past midnight, the kitchen window lit (Anita waiting up)
		"scene": "res://scenes/locales/kowalski_backyard.tscn",
		"strip": ["Sun", "Sky_Fill", "Back_Rim", "Patio_Bounce", "Driveway_Civic"],
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"requires_glb": "res://assets/3d/locales/kowalski_backyard.glb",
		# (2026-10-10) vol6 ch19 "The Chains": the FRONT of the Kowalski house
		# (godot z 5.2 to the street at z 18): the stoop and the bed beside it
		# where Bill pulls weeds on Friday afternoons, the garage, the
		# driveway with Ben's Civic, the lawn, the street. From the sidewalk,
		# NE up the lawn to the house front, the bed at left.
		"camera_origin": Vector3(-4.00, 1.65, 13.80),
		"camera_rotation": Vector3(-0.024, -0.626, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"kowalski_front_yard_dark": {
		# (pass 606) vol6 ch23_sleep n141, Sunday 11:30 PM: 'the Kowalski house is dark. Ben is asleep' — the stoop light off; the street lamp and the moon only
		# (pass 605) vol6 ch7 n92 / n108: 'Outside, the Texas night does its small late-Saturday work' — the Kowalski house from the street past midnight, the kitchen window lit (Anita waiting up)
		"scene": "res://scenes/locales/kowalski_backyard.tscn",
		"strip": ["Sun", "Sky_Fill", "Back_Rim", "Patio_Bounce", "Night_Porch_Light"],
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"requires_glb": "res://assets/3d/locales/kowalski_backyard.glb",
		# (2026-10-10) vol6 ch19 "The Chains": the FRONT of the Kowalski house
		# (godot z 5.2 to the street at z 18): the stoop and the bed beside it
		# where Bill pulls weeds on Friday afternoons, the garage, the
		# driveway with Ben's Civic, the lawn, the street. From the sidewalk,
		# NE up the lawn to the house front, the bed at left.
		"camera_origin": Vector3(-4.00, 1.65, 13.80),
		"camera_rotation": Vector3(-0.024, -0.626, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"kowalski_backyard": {
		"scene": "res://scenes/locales/kowalski_backyard.tscn",
		"strip": ["Driveway_Civic"],   # (pass 626) ch7: Ben's truck, not the Civic
		"requires_glb": "res://assets/3d/locales/kowalski_backyard.glb",
		# The Kowalski back yard (vol6 ch7 "Daisy and the Butterfly").
		# 11×9 bright Saturday: mow-striped lawn, patio + sliding door,
		# the lawn chair with Daisy crouched BEHIND it, Maya's towel in
		# the grass, Gracie's sketch table on the patio, cedar fence,
		# shade tree + tire swing NE. Camera from the yard looking SW
		# back at the house: chair+Daisy mid-frame, patio left.
		# RE-VANTAGED 2026-09-03 by vantage_obstruction_audit --propose
		# (user: "another establishing shot that is 90 percent wall").
		"camera_origin": Vector3(0.45, 1.60, -8.20),
		"camera_rotation": Vector3(-0.097, 3.011, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"henderson_porch_front": {
		"scene": "res://scenes/locales/henderson_porch_front.tscn",
		"requires_glb": "res://assets/3d/locales/henderson_porch_front.glb",
		# The Henderson front porch + driveway at night (vol6 ch7 the
		# boys on the steps · ch14/ch19 Jesse's 10:48 arrivals). The
		# ONE LIT WINDOW — the kitchen light his mother leaves on — is
		# the emotional center; everything else is dark siding, the
		# parked sedan, the live oak over the curb, one streetlamp.
		# Camera at the curb looking at the house across the lawn.
		# RE-VANTAGED 2026-09-03 by vantage_obstruction_audit --propose
		# (user: "another establishing shot that is 90 percent wall").
		"camera_origin": Vector3(-1.25, 1.60, -7.10),
		"camera_rotation": Vector3(-0.013, 3.403, 0.0),
		"fov": 55.0,
		"suppress_input": true,
	},
	"henderson_porch_front_late": {
		# (pass 814) the late arrivals: ch20 22:38 and ch22 00:31 — Jesse home alone, no Ben's truck at the curb (BenTruck stripped)
		"scene": "res://scenes/locales/henderson_porch_front.tscn",
		"requires_glb": "res://assets/3d/locales/henderson_porch_front.glb",
		# The Henderson front porch + driveway at night (vol6 ch7 the
		# boys on the steps · ch14/ch19 Jesse's 10:48 arrivals). The
		# ONE LIT WINDOW — the kitchen light his mother leaves on — is
		# the emotional center; everything else is dark siding, the
		# parked sedan, the live oak over the curb, one streetlamp.
		# Camera at the curb looking at the house across the lawn.
		# RE-VANTAGED 2026-09-03 by vantage_obstruction_audit --propose
		# (user: "another establishing shot that is 90 percent wall").
		"camera_origin": Vector3(-1.25, 1.60, -7.10),
		"camera_rotation": Vector3(-0.013, 3.403, 0.0),
		"fov": 55.0,
		# Ben's pickup is at the curb for ch7 (the boys on the steps); on
		# these nights Jesse comes home alone
		"strip": ["BenTruck"],
		"suppress_input": true,
	},
	"gym_weight_room": {
		"scene": "res://scenes/locales/gym_weight_room.tscn",
		"requires_glb": "res://assets/3d/locales/gym_weight_room.glb",
		# HCHS basement weight room (vol6 ch13 "Two-a-Days"). 7.5×6.5,
		# LOW 2.5 ceiling: squat rack loaded N, two benches mid-floor,
		# dumbbell rack + mirror W, THE DEPTH CHART + record board E,
		# stairs down from the door SE, box fan on a crate. Camera at
		# the foot of the stairs looking NW across the iron.
		"camera_origin": Vector3(2.2, 1.6, -0.9),
		"camera_rotation": Vector3(-0.099, 0.744, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"equipment_shed": {
		"scene": "res://scenes/locales/equipment_shed.tscn",
		"requires_glb": "res://assets/3d/locales/equipment_shed.glb",
		# The field-side equipment shed (vol6 ch19 "The Depth Chart" —
		# Coach Dale sorting at the back wall). 4.8×5.4 plywood shed,
		# double doors OPEN to the dusk field + goalpost silhouette:
		# helmet shelf W, blocking sled + tackle dummies E, the field
		# liner, roster sheets nailed to the back wall over the stool.
		# Camera just inside the doors looking N at the sorting spot.
		"camera_origin": Vector3(0.9, 1.55, -0.4),
		"camera_rotation": Vector3(-0.083, 0.314, 0.0),
		"fov": 60.0,
		# (2026-12-18) one PM: the field past the doors is sunlit, not the dusk green
		"recolor": {"Field": Color(1.55, 1.50, 1.45)},
		"suppress_input": true,
	},
	"nightmare_cell": {
		"scene": "res://scenes/locales/nightmare_cell.tscn",
		"requires_glb": "res://assets/3d/locales/nightmare_cell.glb",
		# Diego's nightmare (vol6 ch9). Windowless concrete cell,
		# dream-wrong proportions (3.4×4.2 but 3.4 tall): ONE caged
		# fluorescent (the hum), a steel door with no inside handle,
		# the cot, the center drain, the red-dot field resolving out
		# of the west wall. Camera low in the SW corner angled UP —
		# the too-tall room and the caged bulb dominate.
		"camera_origin": Vector3(-1.1, 1.1, -0.8),
		"camera_rotation": Vector3(0.183, -0.681, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"nate_garage": {
		"scene": "res://scenes/locales/nate_garage.tscn",
		"requires_glb": "res://assets/3d/locales/nate_garage.glb",
		# (pass 64, 2026-10-11) ch14 Substation Nine: "Nate's garage is bigger than
		# Jesse's" — the rear half of a two-car garage converted by Walt into a
		# finished room (foam on the walls, the window AC). The room is blender
		# y 3.8..7.6 (godot z -3.8..-7.6), x +-3.6; the kit at the back facing the
		# partition door, the mic at the front. Camera just inside the door,
		# looking at the kit.
		"camera_origin": Vector3(-0.90, 1.55, -4.20),
		"camera_rotation": Vector3(-0.248, -0.236, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"nate_driveway": {
		"scene": "res://scenes/locales/nate_garage.tscn",
		"requires_glb": "res://assets/3d/locales/nate_garage.glb",
		# (pass 64) the same set from the sidewalk: the open bay with the lit
		# room behind it, the Civic in the two-car driveway, the house's side
		# door and the kitchen window on the east, Carl's mother's car at the
		# curb. Seven oh-two, dusk; nine forty-six, Em and Jesse in the driveway.
		"camera_origin": Vector3(2.40, 1.60, 8.00),
		"camera_rotation": Vector3(-0.019, 0.236, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"henderson_garage": {
		"scene": "res://scenes/locales/henderson_garage.tscn",
		"requires_glb": "res://assets/3d/locales/henderson_garage.glb",
		# Jesse Henderson's garage, vol6 — Suburban Blight's practice
		# space. Single bay 5.6×5.8 (godot x∈[-2.8,2.8], z∈[0,-5.8],
		# ceil 2.7), the roll-up door UP (August rule) at z=0 with the
		# driveway extending +Z. Kit at back-centre facing the door,
		# amps flanking W, bass rig E, Tele on its stand, mic front-
		# centre. Camera on the DRIVEWAY looking in: the lit interior
		# framed by the open door at dusk, bulb practical warm inside.
		"camera_origin": Vector3(1.9, 1.5, 2.2),
		"camera_rotation": Vector3(-0.078, 0.351, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"henderson_garage_closed": {
		# (pass 681) vol6 ch5 'The garage door is closed against the rain' (Thursday 19:14-20:30, it opens two feet for Eileen at n92 and closes): the roll-up DOWN, the camera inside with the band
		"scene": "res://scenes/locales/henderson_garage.tscn",
		"requires_glb": "res://assets/3d/locales/henderson_garage.glb",
		# The same bay with the roll-up DOWN (Door_Closed_* in the builder;
		# the stowed overhead panels are the open views' — group hg_up).
		# Camera INSIDE, in the SE corner by the closed door, looking NW
		# across the swept floor to the kit at the back, the amps W, the
		# workbench E: the band's room, sealed against the rain.
		"camera_origin": Vector3(2.2, 1.6, -0.5),
		"camera_rotation": Vector3(-0.123, 0.473, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"henderson_garage_day": {
		"scene": "res://scenes/locales/henderson_garage.tscn",
		"requires_glb": "res://assets/3d/locales/henderson_garage.glb",
		# Jesse Henderson's garage, vol6 — Suburban Blight's practice
		# space. Single bay 5.6×5.8 (godot x∈[-2.8,2.8], z∈[0,-5.8],
		# ceil 2.7), the roll-up door UP (August rule) at z=0 with the
		# driveway extending +Z. Kit at back-centre facing the door,
		# amps flanking W, bass rig E, Tele on its stand, mic front-
		# centre. Camera on the DRIVEWAY looking in: the lit interior
		# framed by the open door at dusk, bulb practical warm inside.
		# (2026-10-11, pass 70) THE SAME PLACE at the other hour: ch20 Bridge: "Practice today is at his garage" — Carl at four forty-eight,
		# Em at five-oh-one, the driveway at the end — on the dusk rig.
		# The authored rig is suffixed to henderson_garage; this twin has its own lights and env.
		"camera_origin": Vector3(1.9, 1.5, 2.2),
		"camera_rotation": Vector3(-0.078, 0.351, 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.82, 0.82, 0.80, 1), "ambient_energy": 0.90, "fog_color": Color(0.80, 0.82, 0.80, 1)},
		"suppress_input": true,
	},
	"bindery": {
		"scene": "res://scenes/locales/bindery.tscn",
		"requires_glb": "res://assets/3d/locales/bindery.glb",
		# The Bindery, Live Oak Street, New Auburn (vol6 ch2). Narrow
		# 4.2×9.0 used-bookshop (godot x∈[-2.1,2.1], z∈[0,-9.0], ceil
		# 3.2). Storefront window + belled door at z=0; tall walnut
		# cases down both walls; Hal's counter along the east wall by the
		# door, Hal behind it (turned 2026-12-25); display
		# tables make one aisle under three green-shaded pendants; the
		# Borges bay is back-left. Camera just inside the door looking
		# N down the aisle: counter frame-right, ladder far-left, the
		# window display catching daylight behind. Eye 1.6.
		"camera_origin": Vector3(0.25, 1.6, -0.75),
		"camera_rotation": Vector3(-0.060, -0.170, 0.0),
		"fov": 62.0,
		"env": {"ambient_color": Color(0.84, 0.80, 0.72, 1), "ambient_energy": 1.05, "fog_color": Color(0.70, 0.64, 0.54, 1)},
		"suppress_input": true,
	},
	"bindery_lot": {
		# (pass 616) vol6 ch2 n36-50 OUTSIDE: 'As she crosses the parking lot to her bike ... she glances back at the shop's front window' — from the lot, the storefront, Maya's bike at the rack
		"scene": "res://scenes/locales/bindery.tscn",
		"requires_glb": "res://assets/3d/locales/bindery.glb",
		# The Bindery, Live Oak Street, New Auburn (vol6 ch2). Narrow
		# 4.2×9.0 used-bookshop (godot x∈[-2.1,2.1], z∈[0,-9.0], ceil
		# 3.2). Storefront window + belled door at z=0; tall walnut
		# cases down both walls; Hal's counter along the east wall by the
		# door, Hal behind it (turned 2026-12-25); display
		# tables make one aisle under three green-shaded pendants; the
		# Borges bay is back-left. Camera just inside the door looking
		# N down the aisle: counter frame-right, ladder far-left, the
		# window display catching daylight behind. Eye 1.6.
		"camera_origin": Vector3(1.20, 1.45, 8.20),
		"camera_rotation": Vector3(-0.03, 0.150, 0.0),
		"fov": 56.0,
		"env": {"sky_top": Color(0.36, 0.52, 0.76, 1), "sky_horizon": Color(0.80, 0.80, 0.74, 1),
			"ground_horizon": Color(0.44, 0.42, 0.34, 1), "ground_bottom": Color(0.20, 0.20, 0.18, 1),
			"ambient_color": Color(0.80, 0.78, 0.72, 1), "ambient_energy": 0.90, "fog_color": Color(0.74, 0.72, 0.64, 1)},
		"far": 220.0,
		"suppress_input": true,
	},
	"bindery_night": {
		# (pass 606) 'In the bookshop in New Auburn ... Hal locks up at nine' (ch6_sam_bedroom n30): no sun in the window, the pendants on
		"scene": "res://scenes/locales/bindery.tscn",
		"strip": ["Sun_Window"],
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.14, 0.12, 0.16, 1),
			"ground_horizon": Color(0.09, 0.08, 0.09, 1), "ground_bottom": Color(0.04, 0.04, 0.04, 1),
			"ambient_color": Color(0.52, 0.44, 0.34, 1), "ambient_energy": 0.95, "fog_color": Color(0.12, 0.10, 0.10, 1)},
		"requires_glb": "res://assets/3d/locales/bindery.glb",
		# The Bindery, Live Oak Street, New Auburn (vol6 ch2). Narrow
		# 4.2×9.0 used-bookshop (godot x∈[-2.1,2.1], z∈[0,-9.0], ceil
		# 3.2). Storefront window + belled door at z=0; tall walnut
		# cases down both walls; Hal's counter along the east wall by the
		# door, Hal behind it (turned 2026-12-25); display
		# tables make one aisle under three green-shaded pendants; the
		# Borges bay is back-left. Camera just inside the door looking
		# N down the aisle: counter frame-right, ladder far-left, the
		# window display catching daylight behind. Eye 1.6.
		"camera_origin": Vector3(0.25, 1.6, -0.75),
		"camera_rotation": Vector3(-0.060, -0.170, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"centro_stockroom": {
		"scene": "res://scenes/locales/centro_stockroom.tscn",
		"requires_glb": "res://assets/3d/locales/centro_stockroom.glb",
		# Centro Groceries back-of-house (vol6 ch18 — Diego's 2AM). High
		# 7.0×8.0 room, ceil 4.6 (godot x∈[-3.5,3.5], z∈[0,-8.0]). Blue/
		# orange pallet racks down both walls, shrink-wrapped pallet +
		# jack mid-floor, bare twin-tube fluorescents in two rows, the
		# OPEN roll-up dock door in the north wall with the empty apron
		# beyond. Camera by the store swing door looking N up the
		# stripe lane: racks both sides, pallet mid-frame, the dark
		# dock opening at the back. Eye 1.7.
		"camera_origin": Vector3(1.6, 1.7, -1.0),
		"camera_rotation": Vector3(-0.034, 0.365, 0.0),
		"fov": 64.0,
		# (2026-11-11, pass 346) "By two AM Diego is in the stockroom": the open
		# dock door showed the DOCK preset's pre-dawn — its rust smear and a
		# pink horizon. This view is the middle of the night: the smear leaves
		# it and the sky is night (the dock keeps its dawn).
		"strip": ["Sky_Thermal_Smear_"],
		"env": {"sky_top": Color(0.03, 0.04, 0.09, 1), "sky_horizon": Color(0.10, 0.10, 0.15, 1),
			"ground_horizon": Color(0.06, 0.06, 0.08, 1), "ground_bottom": Color(0.02, 0.02, 0.03, 1)},
		"suppress_input": true,
		"far": 550.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"centro_dock": {
		"scene": "res://scenes/locales/centro_stockroom.tscn",
		"requires_glb": "res://assets/3d/locales/centro_stockroom.glb",
		# Same GLB, outside — Diego's second break (ch10 / ch16 dawn).
		# Camera on the EMPTY apron (drops 1.1 below dock floor),
		# looking back SE at the open roll-up: fluorescent light
		# spilling out over the dock edge and bumpers, the warm dock
		# lamp above, pre-dawn blue everywhere else. The truck has not
		# come yet.
		# (2026-10-05) at the dock's edge where Diego stands with his coffee,
		# looking out over the apron and the cedar at the pre-dawn sky and the
		# smear — it looked back into the stockroom from the black apron.
		# (2026-10-08) tilted down 12 degrees: the contact sheet showed
		# only sky and a black tree line — the dock edge, its bumpers and
		# the apron's lane stripes are the foreground now, the horizon and
		# the smear in the upper third.
		"camera_origin": Vector3(-0.90, 1.62, -7.70),
		"camera_rotation": Vector3(-0.210, -0.053, 0.0),
		"fov": 60.0,
		"suppress_input": true,
		"far": 550.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"centro_dock_dream": {
		# Diego's DREAM of the dock (vol 6 ch10 / ch16): 'the rust-colored haze, in the dream, is closer than it is in life ... only a few miles out ... moving toward him.' The dock as it is, and the haze bank (Dream_Haze_*, this view only) risen over the cedar.
		# Cut to by an inline [view:] on the line itself — both chapters are voiced.
		"scene": "res://scenes/locales/centro_stockroom.tscn",
		"requires_glb": "res://assets/3d/locales/centro_stockroom.glb",
		# Same GLB, outside — Diego's second break (ch10 / ch16 dawn).
		# Camera on the EMPTY apron (drops 1.1 below dock floor),
		# looking back SE at the open roll-up: fluorescent light
		# spilling out over the dock edge and bumpers, the warm dock
		# lamp above, pre-dawn blue everywhere else. The truck has not
		# come yet.
		# (2026-10-05) at the dock's edge where Diego stands with his coffee,
		# looking out over the apron and the cedar at the pre-dawn sky and the
		# smear — it looked back into the stockroom from the black apron.
		# (2026-10-08) tilted down 12 degrees: the contact sheet showed
		# only sky and a black tree line — the dock edge, its bumpers and
		# the apron's lane stripes are the foreground now, the horizon and
		# the smear in the upper third.
		"camera_origin": Vector3(-0.90, 1.62, -7.70),
		# (pass 447) the dream looks UP from the dock's edge at what is coming:
		# the horizon just above the text box, the bank over it to the top
		"camera_rotation": Vector3(-0.060, -0.053, 0.0),
		"fov": 60.0,
		"suppress_input": true,
		"far": 550.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"darkroom": {
		"scene": "res://scenes/locales/darkroom.tscn",
		"requires_glb": "res://assets/3d/locales/darkroom.glb",
		# Mr. Henderson's converted-broom-closet darkroom (3017 Verbena
		# Way), vol6. Cramped 2.6×3.4 room (godot x∈[-1.3,1.3], z∈[0,-3.4],
		# ceil 2.4). Wet bench (3 dev/stop/fix trays) down the WEST wall;
		# the enlarger + print-washer sink on the NORTH bench; a drying
		# line of prints crosses overhead; the red safelight dome glows
		# from the EAST wall. Camera in the SE corner just inside the
		# light-tight door, looking NW down the room: enlarger centre-back,
		# wet trays at frame-left, hanging prints above, safelight washing
		# the frame red. Eye 1.55 (ceiling 2.4). Red-and-black by design.
		"camera_origin": Vector3(1.05, 1.55, -0.5),
		"camera_rotation": Vector3(-0.10, deg_to_rad(24.5), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"graciela_bedroom": {
		"scene": "res://scenes/locales/graciela_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/graciela_bedroom.glb",
		# Graciela Ramos's room, 892 Ashberry (vol6). Warm 4×5 abuela's
		# bedroom (godot x∈[-2,2], z∈[0,-4.5], ceil 2.6). Bed headboard on
		# the NORTH wall (re-arranged off the teen-room side-wall
		# template); home altar (crucifix/Guadalupe/votives) owns the EAST
		# wall as the hero; lace-curtained window + photo dresser WEST;
		# rocker + afghan SW corner. Camera SE corner looking NW: the lit
		# altar at frame-right, the bed centre-back, warm-dim candlelight.
		# Eye 1.55 (ceiling 2.6).
		"camera_origin": Vector3(1.5, 1.55, -0.7),
		"camera_rotation": Vector3(-0.06, deg_to_rad(27.5), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"miller_office_bianca": {
		"scene": "res://scenes/locales/miller_office.tscn",
		"requires_glb": "res://assets/3d/locales/miller_office.glb",
		# vol6 ch17: Bianca "at her desk in the small office off the master
		# bedroom, paying the August bills" (2026-10-10: it played in Mike's
		# converted dining room). Her room is built into this set 30 m east
		# (blender x 28.2..31.8). Camera in the doorway from the master
		# bedroom, looking at her desk under the morning window.
		"camera_origin": Vector3(28.40, 1.60, -1.20),
		"camera_rotation": Vector3(-0.234, -0.850, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"miller_master_bedroom_night": {
		"scene": "res://scenes/locales/miller_office.tscn",
		"requires_glb": "res://assets/3d/locales/miller_office.glb",
		# (2026-10-12) vol6 ch23: "Bianca is in her bed at eleven-oh-two. The book ...
		# is on the nightstand." It played over Diego's room. The master bedroom built
		# into this set (blender x 25.2..28.2), at night: the moon and the bedside lamp.
		"camera_origin": Vector3(26.00, 1.55, -0.35),
		"camera_rotation": Vector3(-0.3306, -0.3964, 0.0),
		"fov": 58.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.11, 1), "sky_horizon": Color(0.12, 0.13, 0.20, 1),
			"ground_horizon": Color(0.06, 0.06, 0.08, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.30, 0.32, 0.42, 1), "ambient_energy": 0.30, "fog_color": Color(0.08, 0.08, 0.12, 1)},
		"suppress_input": true,
	},
	"miller_master_bedroom_dark": {
		# (pass 611) Bianca's bed with the lamp OFF: awake at four eleven (ch11 n5-18, ch22 n5-9) and asleep (ch19 n238) — the lamp is on only for the lines she reads by it (ch23)
		"scene": "res://scenes/locales/miller_office.tscn",
		"strip": ["Bedside_Lamp_Practical"],
		"requires_glb": "res://assets/3d/locales/miller_office.glb",
		# (2026-10-12) vol6 ch23: "Bianca is in her bed at eleven-oh-two. The book ...
		# is on the nightstand." It played over Diego's room. The master bedroom built
		# into this set (blender x 25.2..28.2), at night: the moon and the bedside lamp.
		"camera_origin": Vector3(26.00, 1.55, -0.35),
		"camera_rotation": Vector3(-0.3306, -0.3964, 0.0),
		"fov": 58.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.11, 1), "sky_horizon": Color(0.12, 0.13, 0.20, 1),
			"ground_horizon": Color(0.06, 0.06, 0.08, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.30, 0.32, 0.42, 1), "ambient_energy": 0.30, "fog_color": Color(0.08, 0.08, 0.12, 1)},
		"suppress_input": true,
	},
	"miller_office": {
		"scene": "res://scenes/locales/miller_office.tscn",
		"requires_glb": "res://assets/3d/locales/miller_office.glb",
		# Chief Miller's home office (a converted 2018 dining room), vol6.
		# 4.6×5.2 (godot x∈[-2.3,2.3], z∈[0,-5.2], ceil 2.7). The table-desk
		# sits under the rainy N window (laptop + two phones, one face-down);
		# the built-in china cabinet on the E wall holds binders + a police
		# scanner; a kept brass chandelier centres the room; a plat map +
		# commendations on the W wall. Camera SE corner looking NW: desk
		# centre-back under the window, cabinet frame-right, chandelier over.
		"camera_origin": Vector3(1.5, 1.62, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(26.6), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"miller_garage": {
		"scene": "res://scenes/locales/miller_garage.tscn",
		"requires_glb": "res://assets/3d/locales/miller_garage.glb",
		# Chief Miller's garage (Sunday dusk), vol6. Two-car 5.4×5.6 (godot
		# x∈[-2.7,2.7], z∈[0,-5.6], ceil 2.5). Workbench + pegboard down the
		# E wall, steel shelving of bins/paint down the W wall, water heater
		# + freezer along the N, the segmented roll-up door across the S with
		# a warm dusk gap under it. Camera SE corner looking NW across the
		# bay: bench frame-right, shelving frame-left, shop light overhead.
		"camera_origin": Vector3(1.8, 1.60, -0.9),
		"camera_rotation": Vector3(-0.05, deg_to_rad(30.0), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"new_auburn_courtroom": {
		"scene": "res://scenes/locales/new_auburn_courtroom.tscn",
		"requires_glb": "res://assets/3d/locales/new_auburn_courtroom.glb",
		# vol6 ch8 (2026-10-10): the New Auburn County courtroom, "bigger
		# than she had expected. The wood is darker." It played on the
		# Graustark parish small-claims room (the Gauntlet's Justice board).
		# 16 x 22 (godot x in [-8,8], z in [0,-22]), the bench N. Camera in
		# the centre aisle among the gallery's rows, looking up to the bench.
		"camera_origin": Vector3(0.00, 1.75, -5.00),
		"camera_rotation": Vector3(0.012, -0.000, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"new_auburn_courtroom_empty": {
		# (pass 489) the courtroom after "The courtroom rises and disperses" (ch8 n140, an inline [view:]) and for the afternoon outside (n177): the gallery's twelve (parts tagged __new_auburn_courtroom) are gone
		"scene": "res://scenes/locales/new_auburn_courtroom.tscn",
		"requires_glb": "res://assets/3d/locales/new_auburn_courtroom.glb",
		# vol6 ch8 (2026-10-10): the New Auburn County courtroom, "bigger
		# than she had expected. The wood is darker." It played on the
		# Graustark parish small-claims room (the Gauntlet's Justice board).
		# 16 x 22 (godot x in [-8,8], z in [0,-22]), the bench N. Camera in
		# the centre aisle among the gallery's rows, looking up to the bench.
		"camera_origin": Vector3(0.00, 1.75, -5.00),
		"camera_rotation": Vector3(0.012, -0.000, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"courthouse_chamber": {
		"scene": "res://scenes/locales/courthouse_chamber.tscn",
		"requires_glb": "res://assets/3d/locales/courthouse_chamber.glb",
		# Small-claims courtroom (the JUSTICE gauntlet set, reused for the
		# vol6 New Auburn County "Courtroom 4" beat — a courtroom is a
		# courtroom). 11×12, ceil 4.4 (godot x∈[-5.5,5.5], z∈[0,-12]). Judge's
		# bench on the raised dais at the N (far) end under the arched window,
		# counsel tables + the bar in the well toward S. Camera in the well/
		# front gallery looking N up the aisle at the bench.
		"camera_origin": Vector3(1.0, 1.75, -4.5),
		"camera_rotation": Vector3(0.02, deg_to_rad(9.5), 0.0),
		"fov": 52.0,
		"suppress_input": true,
	},
	"maya_bedroom": {
		"scene": "res://scenes/locales/maya_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/maya_bedroom.glb",
		# Teen-girl bedroom 4×5 (godot x∈[-2,2], z∈[0,-5], ceil 2.6). Bed
		# along the W side (blender -1,2.5 → godot -1,-2.5), desk+lamp E
		# (godot 1,-1.5), vanity dresser E wall (godot 1.7,-3.8), rug
		# centre, N window, fairy lights. Camera in the SE corner just
		# inside the door looking NW across to the bed: bed centre-back,
		# window light beyond, vanity at frame right. Tight FOV, small room.
		"camera_origin": Vector3(1.4, 1.55, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(43.7), 0.0),
		"fov": 58.0,
		# (pass 60) the room is authored at night but its ambient (0.7 on a lamp key) rendered
		# it as bright as the day twin: a night env so the night is night.
		"env": {"ambient_color": Color(0.46, 0.42, 0.56, 1), "ambient_energy": 0.42, "fog_color": Color(0.14, 0.12, 0.18, 1)},
		"suppress_input": true,
	},
	"maya_bedroom_asleep": {
		# (pass 606) 'Maya, in her bed at her grandmother's, is asleep' (ch19 n234): the lamp off, the fairy string and the hall's light only
		"scene": "res://scenes/locales/maya_bedroom.tscn",
		"strip": ["Key_DeskLamp", "Fill_Window", "Practical_DeskLamp", "Shortwave_Dial_Practical", "Linda_Lamp_Bulb_Practical"],
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.12, 0.12, 0.17, 1),
			"ground_horizon": Color(0.08, 0.08, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.30, 0.34, 0.46, 1), "ambient_energy": 0.34, "fog_color": Color(0.10, 0.10, 0.14, 1)},
		"requires_glb": "res://assets/3d/locales/maya_bedroom.glb",
		# Teen-girl bedroom 4×5 (godot x∈[-2,2], z∈[0,-5], ceil 2.6). Bed
		# along the W side (blender -1,2.5 → godot -1,-2.5), desk+lamp E
		# (godot 1,-1.5), vanity dresser E wall (godot 1.7,-3.8), rug
		# centre, N window, fairy lights. Camera in the SE corner just
		# inside the door looking NW across to the bed: bed centre-back,
		# window light beyond, vanity at frame right. Tight FOV, small room.
		"camera_origin": Vector3(1.4, 1.55, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(43.7), 0.0),
		"fov": 58.0,
		# (pass 60) the room is authored at night but its ambient (0.7 on a lamp key) rendered
		# it as bright as the day twin: a night env so the night is night.
		"suppress_input": true,
	},
	"maya_bedroom_supplies": {
		# (pass 596) the night before senior year (vol6 ch23_sleep n98-106): her school supplies laid out on the desk in packing order, the emptied box on the floor
		"strip": ["Desk_Book", "Spiral_Notebook", "Spiral_Coil"],   # the row of supplies lies where the books and the open notebook do
		"scene": "res://scenes/locales/maya_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/maya_bedroom.glb",
		# Teen-girl bedroom 4×5 (godot x∈[-2,2], z∈[0,-5], ceil 2.6). Bed
		# along the W side (blender -1,2.5 → godot -1,-2.5), desk+lamp E
		# (godot 1,-1.5), vanity dresser E wall (godot 1.7,-3.8), rug
		# centre, N window, fairy lights. Camera in the SE corner just
		# inside the door looking NW across to the bed: bed centre-back,
		# window light beyond, vanity at frame right. Tight FOV, small room.
		"camera_origin": Vector3(1.4, 1.55, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(43.7), 0.0),
		"fov": 58.0,
		# (pass 60) the room is authored at night but its ambient (0.7 on a lamp key) rendered
		# it as bright as the day twin: a night env so the night is night.
		"env": {"ambient_color": Color(0.46, 0.42, 0.56, 1), "ambient_energy": 0.42, "fog_color": Color(0.14, 0.12, 0.18, 1)},
		"suppress_input": true,
	},
	"maya_bedroom_floor": {
		# (pass 580) ch4, the night of the floor: the rug pulled back, the knife on the boards, the third board still seated
		"scene": "res://scenes/locales/maya_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/maya_bedroom.glb",
		# Teen-girl bedroom 4×5 (godot x∈[-2,2], z∈[0,-5], ceil 2.6). Bed
		# along the W side (blender -1,2.5 → godot -1,-2.5), desk+lamp E
		# (godot 1,-1.5), vanity dresser E wall (godot 1.7,-3.8), rug
		# centre, N window, fairy lights. Camera in the SE corner just
		# inside the door looking NW across to the bed: bed centre-back,
		# window light beyond, vanity at frame right. Tight FOV, small room.
		"camera_origin": Vector3(1.4, 1.55, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(43.7), 0.0),
		"fov": 58.0,
		# (pass 60) the room is authored at night but its ambient (0.7 on a lamp key) rendered
		# it as bright as the day twin: a night env so the night is night.
		"env": {"ambient_color": Color(0.46, 0.42, 0.56, 1), "ambient_energy": 0.42, "fog_color": Color(0.14, 0.12, 0.18, 1)},
		"suppress_input": true,
	},
	"maya_bedroom_floor_open": {
		# (pass 580) ch4 from 'The board lifts': the board out, the cavity, the envelope, the photograph
		# (pass 580) ch4, the night of the floor: the rug pulled back, the knife on the boards, the third board still seated
		"scene": "res://scenes/locales/maya_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/maya_bedroom.glb",
		# Teen-girl bedroom 4×5 (godot x∈[-2,2], z∈[0,-5], ceil 2.6). Bed
		# along the W side (blender -1,2.5 → godot -1,-2.5), desk+lamp E
		# (godot 1,-1.5), vanity dresser E wall (godot 1.7,-3.8), rug
		# centre, N window, fairy lights. Camera in the SE corner just
		# inside the door looking NW across to the bed: bed centre-back,
		# window light beyond, vanity at frame right. Tight FOV, small room.
		"camera_origin": Vector3(1.4, 1.55, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(43.7), 0.0),
		"fov": 58.0,
		# (pass 60) the room is authored at night but its ambient (0.7 on a lamp key) rendered
		# it as bright as the day twin: a night env so the night is night.
		"env": {"ambient_color": Color(0.46, 0.42, 0.56, 1), "ambient_energy": 0.42, "fog_color": Color(0.14, 0.12, 0.18, 1)},
		"suppress_input": true,
	},
	"maya_bedroom_day": {
		"scene": "res://scenes/locales/maya_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/maya_bedroom.glb",
		# Teen-girl bedroom 4×5 (godot x∈[-2,2], z∈[0,-5], ceil 2.6). Bed
		# along the W side (blender -1,2.5 → godot -1,-2.5), desk+lamp E
		# (godot 1,-1.5), vanity dresser E wall (godot 1.7,-3.8), rug
		# centre, N window, fairy lights. Camera in the SE corner just
		# inside the door looking NW across to the bed: bed centre-back,
		# window light beyond, vanity at frame right. Tight FOV, small room.
		# (2026-10-11, pass 60) THE SAME ROOM at the other hour: ch1 (15:22, the ThinkPad), ch6 A Daigle (9:47), the prelude (6:16)
		# played on the night rig and its moon.
		# The authored rig is suffixed to maya_bedroom; this twin has its own lights and env.
		"camera_origin": Vector3(1.4, 1.55, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(43.7), 0.0),
		"fov": 58.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.82, 0.82, 0.80, 1), "ambient_energy": 0.90, "fog_color": Color(0.80, 0.82, 0.80, 1)},
		"suppress_input": true,
	},
	"grandmother_kitchen_morning": {
		"scene": "res://scenes/locales/grandmother_kitchen_morning.tscn",
		"requires_glb": "res://assets/3d/locales/grandmother_kitchen_morning.glb",
		# Graciela's kitchen, the eggs mornings (2026-10-06: one room with
		# ramos_kitchen_morning, built by _props/ramos_kitchen.py). From the
		# back-door corner looking NW: the small round table under the
		# window (the radio on the sill, the drive and his truck outside),
		# the counter run, the range with the clock above it.
		"camera_origin": Vector3(1.90, 1.58, -0.55),
		"camera_rotation": Vector3(-0.128, 0.887, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"grandmother_kitchen_sunday": {
		# (pass 591) Sunday at four (vol6 ch23_sunday n10-16): her Sentinel and the bowl of fruit, the plate still in the microwave
		"strip": ["Key_MorningSun"],   # (pass 591) the sun is in the west window (Key_AfternoonSun__gk_pm)
		"scene": "res://scenes/locales/grandmother_kitchen_morning.tscn",
		"requires_glb": "res://assets/3d/locales/grandmother_kitchen_morning.glb",
		# Graciela's kitchen, the eggs mornings (2026-10-06: one room with
		# ramos_kitchen_morning, built by _props/ramos_kitchen.py). From the
		# back-door corner looking NW: the small round table under the
		# window (the radio on the sill, the drive and his truck outside),
		# the counter run, the range with the clock above it.
		"camera_origin": Vector3(1.90, 1.58, -0.55),
		"camera_rotation": Vector3(-0.128, 0.887, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"grandmother_kitchen_sunday_plate": {
		# (pass 591) the enchiladas and the black beans at his place (vol6 ch23_sunday n17-27)
		# (pass 591) Sunday at four (vol6 ch23_sunday n10-16): her Sentinel and the bowl of fruit, the plate still in the microwave
		"strip": ["Key_MorningSun"],   # (pass 591) the sun is in the west window (Key_AfternoonSun__gk_pm)
		"scene": "res://scenes/locales/grandmother_kitchen_morning.tscn",
		"requires_glb": "res://assets/3d/locales/grandmother_kitchen_morning.glb",
		# Graciela's kitchen, the eggs mornings (2026-10-06: one room with
		# ramos_kitchen_morning, built by _props/ramos_kitchen.py). From the
		# back-door corner looking NW: the small round table under the
		# window (the radio on the sill, the drive and his truck outside),
		# the counter run, the range with the clock above it.
		"camera_origin": Vector3(1.90, 1.58, -0.55),
		"camera_rotation": Vector3(-0.128, 0.887, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"grandmother_kitchen_evening": {
		# (pass 591) Friday's early dinner (vol6 ch18_letter n44-57): the caldo on, the onion and the bay leaf on the board, his place not yet laid
		"strip": ["Key_MorningSun"],   # (pass 591) the sun is in the west window (Key_AfternoonSun__gk_pm)
		"scene": "res://scenes/locales/grandmother_kitchen_morning.tscn",
		"requires_glb": "res://assets/3d/locales/grandmother_kitchen_morning.glb",
		# Graciela's kitchen, the eggs mornings (2026-10-06: one room with
		# ramos_kitchen_morning, built by _props/ramos_kitchen.py). From the
		# back-door corner looking NW: the small round table under the
		# window (the radio on the sill, the drive and his truck outside),
		# the counter run, the range with the clock above it.
		"camera_origin": Vector3(1.90, 1.58, -0.55),
		"camera_rotation": Vector3(-0.128, 0.887, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"grandmother_kitchen_night": {
		# (pass 605) vol6 ch7 n93 / n104, past midnight Saturday: 'the shortwave radio sits dark, untouched' — the house asleep: no sun, a night sky in the window, the hall lamp only
		# (pass 591) Friday's early dinner (vol6 ch18_letter n44-57): the caldo on, the onion and the bay leaf on the board, his place not yet laid
		"scene": "res://scenes/locales/grandmother_kitchen_morning.tscn",
		"strip": ["Key_MorningSun", "Fill_Bounce", "Back_Cool", "Window_Sky_Fill", "Practical_Overhead", "Practical_FanLight", "Practical_HoodLamp"],
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.12, 0.12, 0.17, 1),
			"ground_horizon": Color(0.08, 0.08, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.30, 0.34, 0.46, 1), "ambient_energy": 0.34, "fog_color": Color(0.10, 0.10, 0.14, 1)},
		"requires_glb": "res://assets/3d/locales/grandmother_kitchen_morning.glb",
		# Graciela's kitchen, the eggs mornings (2026-10-06: one room with
		# ramos_kitchen_morning, built by _props/ramos_kitchen.py). From the
		# back-door corner looking NW: the small round table under the
		# window (the radio on the sill, the drive and his truck outside),
		# the counter run, the range with the clock above it.
		"camera_origin": Vector3(1.90, 1.58, -0.55),
		"camera_rotation": Vector3(-0.128, 0.887, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"grandmother_kitchen_evening_caldo": {
		# (pass 591) the small bowl of caldo, the bread, the glass of water at his place (vol6 ch18_letter n58-67)
		# (pass 591) Friday's early dinner (vol6 ch18_letter n44-57): the caldo on, the onion and the bay leaf on the board, his place not yet laid
		"strip": ["Key_MorningSun"],   # (pass 591) the sun is in the west window (Key_AfternoonSun__gk_pm)
		"scene": "res://scenes/locales/grandmother_kitchen_morning.tscn",
		"requires_glb": "res://assets/3d/locales/grandmother_kitchen_morning.glb",
		# Graciela's kitchen, the eggs mornings (2026-10-06: one room with
		# ramos_kitchen_morning, built by _props/ramos_kitchen.py). From the
		# back-door corner looking NW: the small round table under the
		# window (the radio on the sill, the drive and his truck outside),
		# the counter run, the range with the clock above it.
		"camera_origin": Vector3(1.90, 1.58, -0.55),
		"camera_rotation": Vector3(-0.128, 0.887, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"miller_back_porch": {
		"scene": "res://scenes/locales/miller_back_porch.tscn",
		"requires_glb": "res://assets/3d/locales/miller_back_porch.glb",
		# Covered back porch 6×4 (godot x∈[-3,3], z∈[0,-4], ceil 2.8).
		# Two rockers face the S railing (godot ±1.5,-2.0) with a round
		# side table between them (godot 0,-2.0); balustrade + screen door
		# along the S edge (godot z≈-0.1), firewood stack E wall, hanging
		# planter, house wall to the N. Camera in the NE corner (by the
		# house wall) looking SW across the rockers toward the railing: the
		# porch furniture in the fore, the open railing beyond.
		"camera_origin": Vector3(2.3, 1.62, -3.4),
		"camera_rotation": Vector3(-0.05, deg_to_rad(118.9), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"miller_back_porch_morning": {
		"scene": "res://scenes/locales/miller_back_porch.tscn",
		"requires_glb": "res://assets/3d/locales/miller_back_porch.glb",
		# (2026-10-10) THE SAME PORCH IN THE MORNING (ch11 at 08:03, ch17 at
		# 08:22: "the small shaded window where a woman in a robe can sit and
		# eat coffee cake"). The night rig is suffixed to miller_back_porch;
		# this preset brings an 8 AM sun, a shade fill and a day sky.
		# Covered back porch 6×4 (godot x∈[-3,3], z∈[0,-4], ceil 2.8).
		# Two rockers face the S railing (godot ±1.5,-2.0) with a round
		# side table between them (godot 0,-2.0); balustrade + screen door
		# along the S edge (godot z≈-0.1), firewood stack E wall, hanging
		# planter, house wall to the N. Camera in the NE corner (by the
		# house wall) looking SW across the rockers toward the railing: the
		# porch furniture in the fore, the open railing beyond.
		# (pass 339, 2026-11-11) from the WEST end, so her mother's wicker
		# chair "against the back wall" and the small table beside it are in
		# the frame (left), the house door behind them, the crepe myrtle in
		# the yard's corner through the east screen. (It stood beside her
		# chair looking out at the yard: the chair was never in the view.)
		"camera_origin": Vector3(-2.5, 1.55, -2.2),
		"camera_rotation": Vector3(-0.123, -1.821, 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.42, 0.60, 0.86, 1), "sky_horizon": Color(0.88, 0.88, 0.82, 1),
			"ground_horizon": Color(0.58, 0.56, 0.48, 1), "ground_bottom": Color(0.30, 0.30, 0.26, 1),
			"ambient_color": Color(0.86, 0.84, 0.78, 1), "ambient_energy": 0.90, "fog_color": Color(0.86, 0.84, 0.78, 1)},
		"suppress_input": true,
	},
	"jesse_bedroom": {
		"scene": "res://scenes/locales/jesse_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/jesse_bedroom.glb",
		# Kid's bedroom 4×4.5 (godot x∈[-2,2], z∈[0,-4.5], ceil 2.6). Bed
		# along the W side (blender -1,2.25 → godot -1,-2.25), desk+lamp E
		# (godot 1,-1.5), dresser E wall (godot 1.7,-3.2), posters W wall,
		# N window. Camera in the SE corner just inside the door looking
		# NW across to the bed: bed centre-back, window beyond, dresser at
		# frame right. Tight FOV for the small room.
		"camera_origin": Vector3(1.4, 1.55, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(46.3), 0.0),
		"fov": 58.0,
		# (pass 60) the room is authored at night but its ambient (0.7 on a lamp key) rendered
		# it as bright as the day twin: a night env so the night is night.
		"env": {"ambient_color": Color(0.46, 0.42, 0.56, 1), "ambient_energy": 0.42, "fog_color": Color(0.14, 0.12, 0.18, 1)},
		"suppress_input": true,
	},
	# (2026-11-13, pass 361) THE SAME ROOM after the house is asleep: vol 6 ch14
	# ("He pulls into his driveway at ten forty-eight" · "The light under the door
	# is off" · "He thinks, in the dark"). The night rig carries over
	# (`__jesse_bedroom__jesse_bedroom_late`); the evening's hall light under the
	# door (`Hall_Spill_Under_Door__jesse_bedroom`) does not.
	"jesse_bedroom_late": {
		# (pass 650) every line on it is lamp-off: "He turns off the lamp. ... The room is dark" (ch14 n116-118),
		# the phone in bed (ch2_coda), asleep (ch19): the desk and bedside lamps off, the window and the phone only
		"strip": ["Key_DeskLamp", "Bedside_Lamp_Shade_Practical", "Lamp_Head_Practical"],
		"scene": "res://scenes/locales/jesse_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/jesse_bedroom.glb",
		"camera_origin": Vector3(1.4, 1.55, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(46.3), 0.0),
		"fov": 58.0,
		"env": {"ambient_color": Color(0.46, 0.42, 0.56, 1), "ambient_energy": 0.42, "fog_color": Color(0.14, 0.12, 0.18, 1)},
		"suppress_input": true,
	},
	"jesse_bedroom_day": {
		"scene": "res://scenes/locales/jesse_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/jesse_bedroom.glb",
		# Kid's bedroom 4×4.5 (godot x∈[-2,2], z∈[0,-4.5], ceil 2.6). Bed
		# along the W side (blender -1,2.25 → godot -1,-2.25), desk+lamp E
		# (godot 1,-1.5), dresser E wall (godot 1.7,-3.2), posters W wall,
		# N window. Camera in the SE corner just inside the door looking
		# NW across to the bed: bed centre-back, window beyond, dresser at
		# frame right. Tight FOV for the small room.
		# (2026-10-11, pass 60) THE SAME ROOM at the other hour: ch6 Blowback (day_bright, "Jesse is on his bed") and ch20 Substation Nine
		# (dusk — the daylight pair follows the mood to 0.35) on the night rig.
		# The authored rig is suffixed to jesse_bedroom; this twin has its own lights and env.
		"camera_origin": Vector3(1.4, 1.55, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(46.3), 0.0),
		"fov": 58.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.82, 0.82, 0.80, 1), "ambient_energy": 0.90, "fog_color": Color(0.80, 0.82, 0.80, 1)},
		"suppress_input": true,
	},
	"diego_bedroom": {
		"scene": "res://scenes/locales/diego_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/diego_bedroom.glb",
		# DRAFT 5 (2026-10-09): Diego's room at his grandmother's, 4.4 x 4.8
		# (godot x in [-2.2,2.2], z in [0,-4.8]) — plain, as the prose says:
		# the twin bed W, the small desk E under the periodic table, the
		# dresser + mirror (Sam's photo) by the door, the window's two
		# curtains N, the fan. Camera inside the door looking NW at the bed.
		"camera_origin": Vector3(1.20, 1.58, -0.70),
		"camera_rotation": Vector3(-0.156, deg_to_rad(36.9), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"diego_bedroom_letter": {
		# (pass 581) ch18 from three forty-five: the letter to his father on the desk, then its envelope
		"scene": "res://scenes/locales/diego_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/diego_bedroom.glb",
		# DRAFT 5 (2026-10-09): Diego's room at his grandmother's, 4.4 x 4.8
		# (godot x in [-2.2,2.2], z in [0,-4.8]) — plain, as the prose says:
		# the twin bed W, the small desk E under the periodic table, the
		# dresser + mirror (Sam's photo) by the door, the window's two
		# curtains N, the fan. Camera inside the door looking NW at the bed.
		"camera_origin": Vector3(1.20, 1.58, -0.70),
		"camera_rotation": Vector3(-0.156, deg_to_rad(36.9), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"diego_bedroom_night": {
		"scene": "res://scenes/locales/diego_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/diego_bedroom.glb",
		# DRAFT 5 (2026-10-09): Diego's room at his grandmother's, 4.4 x 4.8
		# (godot x in [-2.2,2.2], z in [0,-4.8]) — plain, as the prose says:
		# the twin bed W, the small desk E under the periodic table, the
		# dresser + mirror (Sam's photo) by the door, the window's two
		# curtains N, the fan. Camera inside the door looking NW at the bed.
		# (2026-10-11, pass 60) THE SAME ROOM at the other hour: ch23 Sleep (ten PM at the desk), ch23 Sunday (mood:night, the blackout
		# curtains), ch16 Dawn and ch22 Inventory (he sleeps the day behind the
		# blackout curtains) on the day rig and its day sky.
		# The authored rig is suffixed to diego_bedroom; this twin has its own lights and env.
		"camera_origin": Vector3(1.20, 1.58, -0.70),
		"camera_rotation": Vector3(-0.156, deg_to_rad(36.9), 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
	},
	"diego_bedroom_night_letter": {
		# (pass 581) ch23 Sunday night: the second letter on the desk
		"scene": "res://scenes/locales/diego_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/diego_bedroom.glb",
		# DRAFT 5 (2026-10-09): Diego's room at his grandmother's, 4.4 x 4.8
		# (godot x in [-2.2,2.2], z in [0,-4.8]) — plain, as the prose says:
		# the twin bed W, the small desk E under the periodic table, the
		# dresser + mirror (Sam's photo) by the door, the window's two
		# curtains N, the fan. Camera inside the door looking NW at the bed.
		# (2026-10-11, pass 60) THE SAME ROOM at the other hour: ch23 Sleep (ten PM at the desk), ch23 Sunday (mood:night, the blackout
		# curtains), ch16 Dawn and ch22 Inventory (he sleeps the day behind the
		# blackout curtains) on the day rig and its day sky.
		# The authored rig is suffixed to diego_bedroom; this twin has its own lights and env.
		"camera_origin": Vector3(1.20, 1.58, -0.70),
		"camera_rotation": Vector3(-0.156, deg_to_rad(36.9), 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
	},
	"diego_bedroom_blackout": {
		# THE BLACKOUT CURTAINS DRAWN (pass 448): he sleeps the day behind them — 'The blackout curtains are drawn. The room is dark.' (vol 6 ch10, ch16, ch22, ch23). The night view's room with the blackout pair across the glass (Curtain_BlackDrawn_*, this view only), the desk lamp off, the day a thin line at the curtain's edges.
		"scene": "res://scenes/locales/diego_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/diego_bedroom.glb",
		# DRAFT 5 (2026-10-09): Diego's room at his grandmother's, 4.4 x 4.8
		# (godot x in [-2.2,2.2], z in [0,-4.8]) — plain, as the prose says:
		# the twin bed W, the small desk E under the periodic table, the
		# dresser + mirror (Sam's photo) by the door, the window's two
		# curtains N, the fan. Camera inside the door looking NW at the bed.
		# (2026-10-11, pass 60) THE SAME ROOM at the other hour: ch23 Sleep (ten PM at the desk), ch23 Sunday (mood:night, the blackout
		# curtains), ch16 Dawn and ch22 Inventory (he sleeps the day behind the
		# blackout curtains) on the day rig and its day sky.
		# The authored rig is suffixed to diego_bedroom; this twin has its own lights and env.
		"camera_origin": Vector3(1.20, 1.58, -0.70),
		"camera_rotation": Vector3(-0.156, deg_to_rad(36.9), 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.30, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		# the pushed-aside pair is the drawn one here (Curtain_BlackDrawn_*)
		"strip": ["Curtain_Blackout_Panel", "Curtain_Blackout_TieBack"],
		"suppress_input": true,
	},
	# ── VOL 6/7/8 — batch 2 additions ────────────────────
	"caldwell_yard_afternoon": {
		"scene": "res://scenes/locales/caldwell_porch_night.tscn",
		"strip": ["Slow_Car"],   # (pass 609) the car that comes down the street is ch21 n73's night (caldwell_porch_night_car)
		"requires_glb": "res://assets/3d/locales/caldwell_porch_night.glb",
		# (2026-10-10) vol6 ch23 "Sunday": the Caldwell front yard at 3:45 PM
		# — the side lawn E of the porch (godot x 6..16), the folding table
		# under the pecan with the GRACIE — STICKER QUEEN cake, Linda's wicker
		# chair on the grass. The night rig is suffixed to caldwell_porch_night;
		# this preset brings its own sun and a day sky. From the front walk at
		# the porch's E end, NE across the lawn to the table and the tree.
		"camera_origin": Vector3(5.20, 1.65, 2.60),
		"camera_rotation": Vector3(-0.054, -0.983, 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.40, 0.58, 0.84, 1), "sky_horizon": Color(0.88, 0.86, 0.78, 1),
			"ground_horizon": Color(0.62, 0.60, 0.52, 1), "ground_bottom": Color(0.30, 0.30, 0.26, 1),
			"ambient_color": Color(0.86, 0.86, 0.82, 1), "ambient_energy": 0.95, "fog_color": Color(0.82, 0.80, 0.74, 1)},
		"suppress_input": true,
	},
	"caldwell_porch_night": {
		"scene": "res://scenes/locales/caldwell_porch_night.tscn",
		"requires_glb": "res://assets/3d/locales/caldwell_porch_night.glb",
		# Covered porch at NIGHT 6×4 (godot x∈[-3,3], z∈[0,-4], ceil 2.8).
		# Two rockers face the S railing (godot ±1.5,-2.0) with a side
		# table between them (godot 0,-2.0); balustrade + screen door along
		# the S edge (godot z≈-0.1), cordwood stack NW, wall-mounted
		# carriage lamp (warm), hanging planter, house wall N. Camera in
		# the NE corner (by the house wall) looking SW across the rockers
		# toward the railing: furniture lit warm in the fore, night beyond.
		"camera_origin": Vector3(2.3, 1.62, -3.4),
		"camera_rotation": Vector3(-0.05, deg_to_rad(118.9), 0.0),
		"fov": 62.0,
		"strip": ["Slow_Car"],   # (pass 583) the car that comes down the street is ch21 n73's (caldwell_porch_night_car)
		"suppress_input": true,
	},
	"caldwell_porch_night_off": {
		# (pass 606) vol6 ch23_sleep n140, Sunday 11:30 PM: 'the Caldwell porch light is off. Linda is asleep. Maya is asleep' — the carriage lamp, the key and the phone's glow off; the street's lamps only
		"scene": "res://scenes/locales/caldwell_porch_night.tscn",
		"requires_glb": "res://assets/3d/locales/caldwell_porch_night.glb",
		# Covered porch at NIGHT 6×4 (godot x∈[-3,3], z∈[0,-4], ceil 2.8).
		# Two rockers face the S railing (godot ±1.5,-2.0) with a side
		# table between them (godot 0,-2.0); balustrade + screen door along
		# the S edge (godot z≈-0.1), cordwood stack NW, wall-mounted
		# carriage lamp (warm), hanging planter, house wall N. Camera in
		# the NE corner (by the house wall) looking SW across the rockers
		# toward the railing: furniture lit warm in the fore, night beyond.
		"camera_origin": Vector3(2.3, 1.62, -3.4),
		"camera_rotation": Vector3(-0.05, deg_to_rad(118.9), 0.0),
		"fov": 62.0,
		"strip": ["Slow_Car", "Practical_PorchLamp", "Phone_Glow", "Key__caldwell", "Fill__caldwell"],   # (pass 583) the car that comes down the street is ch21 n73's (caldwell_porch_night_car)
		"suppress_input": true,
	},
	"caldwell_porch_night_blanket": {
		# (pass 583) 'She drapes the blanket over her grandmother' (ch12 n85, ch21 n70): the blanket on the wicker from that line
		"scene": "res://scenes/locales/caldwell_porch_night.tscn",
		"requires_glb": "res://assets/3d/locales/caldwell_porch_night.glb",
		# Covered porch at NIGHT 6×4 (godot x∈[-3,3], z∈[0,-4], ceil 2.8).
		# Two rockers face the S railing (godot ±1.5,-2.0) with a side
		# table between them (godot 0,-2.0); balustrade + screen door along
		# the S edge (godot z≈-0.1), cordwood stack NW, wall-mounted
		# carriage lamp (warm), hanging planter, house wall N. Camera in
		# the NE corner (by the house wall) looking SW across the rockers
		# toward the railing: furniture lit warm in the fore, night beyond.
		"camera_origin": Vector3(2.3, 1.62, -3.4),
		"camera_rotation": Vector3(-0.05, deg_to_rad(118.9), 0.0),
		"fov": 62.0,
		"strip": ["Slow_Car"],   # (pass 583) the car that comes down the street is ch21 n73's (caldwell_porch_night_car)
		"suppress_input": true,
	},
	"caldwell_porch_night_blanket_off": {
		# (pass 637) 'She turns off the porch light. She sits in the second chair in the dark' (ch12 n86-87, ch21 n71); still off at ten when Linda wakes (ch12 n106): the blanket on the wicker, the carriage lamp off
		# (pass 583) 'She drapes the blanket over her grandmother' (ch12 n85, ch21 n70): the blanket on the wicker from that line
		"scene": "res://scenes/locales/caldwell_porch_night.tscn",
		"requires_glb": "res://assets/3d/locales/caldwell_porch_night.glb",
		# Covered porch at NIGHT 6×4 (godot x∈[-3,3], z∈[0,-4], ceil 2.8).
		# Two rockers face the S railing (godot ±1.5,-2.0) with a side
		# table between them (godot 0,-2.0); balustrade + screen door along
		# the S edge (godot z≈-0.1), cordwood stack NW, wall-mounted
		# carriage lamp (warm), hanging planter, house wall N. Camera in
		# the NE corner (by the house wall) looking SW across the rockers
		# toward the railing: furniture lit warm in the fore, night beyond.
		"camera_origin": Vector3(2.3, 1.62, -3.4),
		"camera_rotation": Vector3(-0.05, deg_to_rad(118.9), 0.0),
		"fov": 62.0,
		"strip": ["Slow_Car", "Practical_PorchLamp", "Phone_Glow", "Key__caldwell", "Fill__caldwell"],   # (pass 637) the porch light off, as caldwell_porch_night_off   # (pass 583) the car that comes down the street is ch21 n73's (caldwell_porch_night_car)
		"suppress_input": true,
	},
	"caldwell_porch_night_car": {
		# (pass 583) ch21 n73: 'A car comes down the street at nine fifty-three ... going slow'
		# (pass 583) 'She drapes the blanket over her grandmother' (ch12 n85, ch21 n70): the blanket on the wicker from that line
		"scene": "res://scenes/locales/caldwell_porch_night.tscn",
		"requires_glb": "res://assets/3d/locales/caldwell_porch_night.glb",
		# Covered porch at NIGHT 6×4 (godot x∈[-3,3], z∈[0,-4], ceil 2.8).
		# Two rockers face the S railing (godot ±1.5,-2.0) with a side
		# table between them (godot 0,-2.0); balustrade + screen door along
		# the S edge (godot z≈-0.1), cordwood stack NW, wall-mounted
		# carriage lamp (warm), hanging planter, house wall N. Camera in
		# the NE corner (by the house wall) looking SW across the rockers
		# toward the railing: furniture lit warm in the fore, night beyond.
		"camera_origin": Vector3(2.3, 1.62, -3.4),
		"camera_rotation": Vector3(-0.05, deg_to_rad(118.9), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"caldwell_kitchen_night": {
		"scene": "res://scenes/locales/caldwell_kitchen_night.tscn",
		"requires_glb": "res://assets/3d/locales/caldwell_kitchen_night.glb",
		# Family kitchen at NIGHT 6×5 (godot x∈[-3,3], z∈[0,-5], ceil 2.6).
		# Table dead-centre (godot 0,-2.5), sink+counter NW (godot
		# -1.5,-4), stove centre-N (1.5,-4), fridge on the E wall (godot
		# 2.45,-1). Camera in the SE quadrant just inside the door looking
		# NW across the table toward the sink corner — the whole kitchen
		# in one 3/4 wide.
		# RE-VANTAGED 2026-09-03: the SE vantage at x 2.1 stood inside the fridge (E wall, x 2.1..2.8); moved west of it, same NW look across the table
		"camera_origin": Vector3(1.20, 1.58, -0.80),
		"camera_rotation": Vector3(-0.05, deg_to_rad(51.3), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"caldwell_kitchen_dark": {
		# vol6 ch12 n95-97 (pass 719's draft N+1): "She turns off the kitchen light. / She climbs the stairs." The kitchen with its light off.
		"scene": "res://scenes/locales/caldwell_kitchen_night.tscn",
		"requires_glb": "res://assets/3d/locales/caldwell_kitchen_night.glb",
		# Family kitchen at NIGHT 6×5 (godot x∈[-3,3], z∈[0,-5], ceil 2.6).
		# Table dead-centre (godot 0,-2.5), sink+counter NW (godot
		# -1.5,-4), stove centre-N (1.5,-4), fridge on the E wall (godot
		# 2.45,-1). Camera in the SE quadrant just inside the door looking
		# NW across the table toward the sink corner — the whole kitchen
		# in one 3/4 wide.
		# RE-VANTAGED 2026-09-03: the SE vantage at x 2.1 stood inside the fridge (E wall, x 2.1..2.8); moved west of it, same NW look across the table
		"camera_origin": Vector3(1.20, 1.58, -0.80),
		"camera_rotation": Vector3(-0.05, deg_to_rad(51.3), 0.0),
		"fov": 60.0,
		# the overhead and the set's three directionals off; a cool ambient that
		# keeps the table and the window readable (0.36 rendered black elsewhere)
		"strip": ["Key", "Fill", "Back", "Practical_Overhead"],
		"env": {"ambient_color": Color(0.40, 0.44, 0.64, 1), "ambient_energy": 0.90, "fog_color": Color(0.10, 0.10, 0.14, 1)},
		"suppress_input": true,
	},
	"caldwell_radio_room_night": {
		"scene": "res://scenes/locales/caldwell_radio_room_night.tscn",
		"requires_glb": "res://assets/3d/locales/caldwell_radio_room_night.glb",
		# (2026-10-08) LINDA CALDWELL'S BEDROOM, upstairs, and her shortwave
		# (ch5: "the upstairs window is lit ... at her shortwave radio";
		# Maya "sits on the edge of the bed") — it was built as a broadcast
		# booth. 4.5×5 (godot x∈[-2.25,2.25], z∈[0,-5], ceil 2.6). From
		# just inside the hall door, north-east across the room: the radio
		# desk on the east wall by the window, her chair, the lamp; the
		# bed's foot toward it; the QSL cards above.
		"camera_origin": Vector3(-0.6, 1.6, -0.6),
		"camera_rotation": Vector3(-0.2194, -0.7328, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"foxhole_bar": {
		"scene": "res://scenes/locales/foxhole_bar.tscn",
		"requires_glb": "res://assets/3d/locales/foxhole_bar.glb",
		# THE FOXHOLE, the whole venue (2026-10-09 rebuild): a 12 x 16 m
		# black box, the stage across the north end with its truss towers,
		# the bar across the back. Camera at the back wall east of the bar
		# ("Walk to the back. Stand against the back wall") looking up the
		# floor past the FOH desk to the stage.
		"camera_origin": Vector3(1.40, 1.70, -0.90),
		"camera_rotation": Vector3(0.0151, 0.1365, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"foxhole_stage": {
		# The same venue (2026-10-09: it was an auto-generated 8 x 5 shell —
		# foxhole_stage.tscn is retired): standing on the floor by the rail,
		# looking at the stage, the drum riser and the east tower. Its
		# markers are suffixed __foxhole_stage in foxhole_bar.tscn.
		"scene": "res://scenes/locales/foxhole_bar.tscn",
		"requires_glb": "res://assets/3d/locales/foxhole_bar.glb",
		"camera_origin": Vector3(2.40, 1.62, -9.00),
		"camera_rotation": Vector3(0.0129, 0.5071, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"foxhole_check": {
		"scene": "res://scenes/locales/foxhole_bar.tscn",
		"requires_glb": "res://assets/3d/locales/foxhole_bar.glb",
		# (pass 375) vol 6 ch22, 5:45: sound check. foxhole_bar's own vantage,
		# with the band at their places, Chess and Ramón at the booth, Ricky
		# at the board (parts tagged for this view; see VIEW_GROUPS "fx_…").
		"camera_origin": Vector3(1.40, 1.70, -0.90),
		"camera_rotation": Vector3(0.0151, 0.1365, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"foxhole_show": {
		"scene": "res://scenes/locales/foxhole_bar.tscn",
		"requires_glb": "res://assets/3d/locales/foxhole_bar.glb",
		# (pass 375) vol 6 ch22, 9:00: "a hundred and ten people in front of
		# him". The vantage is Jesse's, at his mic stage-left of centre,
		# over the room to the board and the bar. "The house lights dim."
		"camera_origin": Vector3(-1.90, 2.35, -13.15),
		"camera_rotation": Vector3(-0.112, -2.818, 0.0),
		"fov": 64.0,
		"env": {"ambient_color": Color(0.30, 0.32, 0.48, 1), "ambient_energy": 0.60, "fog_color": Color(0.06, 0.05, 0.09, 1)},
		"suppress_input": true,
	},
	"foxhole_after": {
		"scene": "res://scenes/locales/foxhole_bar.tscn",
		"requires_glb": "res://assets/3d/locales/foxhole_bar.glb",
		# (pass 375) vol 6 ch22, 10:00: "By ten Chess is up and the room is
		# hers ... Jesse, at the bar in the back": from the back wall over the
		# room's heads to the stage and the booth.
		"camera_origin": Vector3(1.40, 2.00, -0.90),
		"camera_rotation": Vector3(-0.0300, 0.1365, 0.0),
		"fov": 64.0,
		"env": {"ambient_color": Color(0.30, 0.32, 0.48, 1), "ambient_energy": 0.60, "fog_color": Color(0.06, 0.05, 0.09, 1)},
		"suppress_input": true,
	},
	"foxhole_dressing_room": {
		"scene": "res://scenes/locales/foxhole_dressing_room.tscn",
		"requires_glb": "res://assets/3d/locales/foxhole_dressing_room.glb",
		# Backstage "dressing room" 4×4 (godot x∈[-2,2], z∈[0,-4], ceil
		# 2.6): by Foxhole standard a storage closet (draft 3, 2026-10-10:
		# the vanity, couch and fridge are gone) — steel shelving of the
		# venue's supplies on the N wall, two folding chairs, the clothing
		# rack E side, the band's cases, the mop bucket, the buzzing tube.
		# Camera in the SE quadrant just inside the door looking NW.
		"camera_origin": Vector3(1.3, 1.58, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(29.7), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"pit_stop_interior": {
		"scene": "res://scenes/locales/pit_stop_interior.tscn",
		"requires_glb": "res://assets/3d/locales/pit_stop_interior.glb",
		# The Pit Stop DINER 11×9 (godot x∈[-5.5,5.5], z∈[0,-9], ceil 3.0;
		# 2026-08 re-theme — was wrongly a convenience store). Booth row
		# along the W wall (back corner booth SW at godot -4.9,-0.85),
		# lunch counter + stools (z≈-4.6), pass-through + bell in the
		# partition (z=-6), kitchen beyond. Camera just inside the door
		# looking NW so booths, counter and pass-through stack.
		"camera_origin": Vector3(1.8, 1.65, -0.9),
		"camera_rotation": Vector3(-0.04, 0.82, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"pit_stop_back_lot": {
		"scene": "res://scenes/locales/pit_stop_interior.tscn",
		"requires_glb": "res://assets/3d/locales/pit_stop_interior.glb",
		# (pass 65, 2026-10-11) vol6 ch2 Dumpster — the whole chapter at the
		# dumpster behind the kitchen. The lot is blender y 11.1..22.1 (godot z
		# -11.1..-22.1): the enclosure at x -1 with its gates open, the back door
		# at x 4.7, Ben's truck east of it. Camera east of the enclosure looking
		# west along the kitchen's back wall: the dumpster, Ben's window beyond.
		# Markers suffixed __pit_stop_back_lot.
		"camera_origin": Vector3(3.60, 1.60, -12.60),
		"camera_rotation": Vector3(-0.106, 1.357, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"pit_stop_kitchen": {
		"scene": "res://scenes/locales/pit_stop_interior.tscn",
		"requires_glb": "res://assets/3d/locales/pit_stop_interior.glb",
		# KITCHEN DRAFT 2 (2026-10-09): the kitchen is y 6.1..10.9 in build
		# coords (godot z -6.1..-10.9). The cook line on the N wall under
		# one hood (flat-top godot -0.5,-10.45), Ben's window + hand sink
		# left of it, the plating island mid-kitchen, walk-in + milk crate
		# W, dish pit E. Camera inside the swing door looking NW down the
		# line past the island.
		"camera_origin": Vector3(3.70, 1.65, -6.75),
		"camera_rotation": Vector3(-0.099, deg_to_rad(54.1), 0.0),
		"fov": 60.0,
		"suppress_input": true,
		# fluorescent kitchen, not the dining room's white key
		"env": {"ambient_color": Color(0.84, 0.90, 0.84, 1), "ambient_energy": 0.62},
	},
	"pit_stop_kitchen_phone": {
		# (pass 601) ch6: Ben's phone, the stand-in for the two lines that look at it
		"scene": "res://scenes/locales/pit_stop_interior.tscn",
		"requires_glb": "res://assets/3d/locales/pit_stop_interior.glb",
		# KITCHEN DRAFT 2 (2026-10-09): the kitchen is y 6.1..10.9 in build
		# coords (godot z -6.1..-10.9). The cook line on the N wall under
		# one hood (flat-top godot -0.5,-10.45), Ben's window + hand sink
		# left of it, the plating island mid-kitchen, walk-in + milk crate
		# W, dish pit E. Camera inside the swing door looking NW down the
		# line past the island.
		"camera_origin": Vector3(3.70, 1.65, -6.75),
		"camera_rotation": Vector3(-0.099, deg_to_rad(54.1), 0.0),
		"fov": 60.0,
		"suppress_input": true,
		# fluorescent kitchen, not the dining room's white key
		"env": {"ambient_color": Color(0.84, 0.90, 0.84, 1), "ambient_energy": 0.62},
	},
	"pit_stop_kitchen_ten": {
		# (pass 601) ch4 n49-54: the ten-dollar bill Mr. Henderson leaves on the back booth's table
		"scene": "res://scenes/locales/pit_stop_interior.tscn",
		"requires_glb": "res://assets/3d/locales/pit_stop_interior.glb",
		# KITCHEN DRAFT 2 (2026-10-09): the kitchen is y 6.1..10.9 in build
		# coords (godot z -6.1..-10.9). The cook line on the N wall under
		# one hood (flat-top godot -0.5,-10.45), Ben's window + hand sink
		# left of it, the plating island mid-kitchen, walk-in + milk crate
		# W, dish pit E. Camera inside the swing door looking NW down the
		# line past the island.
		"camera_origin": Vector3(3.70, 1.65, -6.75),
		"camera_rotation": Vector3(-0.099, deg_to_rad(54.1), 0.0),
		"fov": 60.0,
		"suppress_input": true,
		# fluorescent kitchen, not the dining room's white key
		"env": {"ambient_color": Color(0.84, 0.90, 0.84, 1), "ambient_energy": 0.62},
	},
	"pit_stop_back_booth": {
		"scene": "res://scenes/locales/pit_stop_interior.tscn",
		"requires_glb": "res://assets/3d/locales/pit_stop_interior.glb",
		# vol6_ch7 — the back corner booth, "three from the kitchen,
		# with a window": SW corner at godot (-4.9,-0.85), W window
		# beside it, water glass + check folder on the table. Camera
		# mid-floor looking SW into the booth.
		"camera_origin": Vector3(-1.4, 1.60, -3.4),
		"camera_rotation": Vector3(-0.04, 2.23, 0.0),
		"fov": 55.0,
		"suppress_input": true,
	},
	"pit_stop_back_booth_bill": {
		# (pass 601) ch7 n39-45: the bill, folded in thirds, on the table between them
		"scene": "res://scenes/locales/pit_stop_interior.tscn",
		"requires_glb": "res://assets/3d/locales/pit_stop_interior.glb",
		# vol6_ch7 — the back corner booth, "three from the kitchen,
		# with a window": SW corner at godot (-4.9,-0.85), W window
		# beside it, water glass + check folder on the table. Camera
		# mid-floor looking SW into the booth.
		"camera_origin": Vector3(-1.4, 1.60, -3.4),
		"camera_rotation": Vector3(-0.04, 2.23, 0.0),
		"fov": 55.0,
		"suppress_input": true,
	},
	"pit_stop_office": {
		"scene": "res://scenes/locales/pit_stop_office.tscn",
		"requires_glb": "res://assets/3d/locales/pit_stop_office.glb",
		# The Pit Stop DINER's back office 4×5 (godot x∈[-2,2], z∈[0,-5], ceil
		# 2.6) — re-dressed 2026-08-03 (dry-goods cases, the legal pad, the
		# apron drawer); this comment said "garage" until 2026-10-10. Rick's
		# father's desk + monitor against the N wall (godot 0,-3.5), filing
		# cabinets on the W wall, the dry-goods shelf E. Camera
		# SE just inside the door looking NNW across to the desk + monitor.
		"camera_origin": Vector3(1.4, 1.58, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(26.6), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"nexcorp_fueling_station": {
		"scene": "res://scenes/locales/nexcorp_fueling_station.tscn",
		"requires_glb": "res://assets/3d/locales/nexcorp_fueling_station.glb",
		# DRAFT 2 (2026-10-10): the whole station off FM-3411 (godot x in
		# [-16,16]; the store's front at z 0, the canopy z 6..22). The
		# forecourt: from the lane W of the van, at the canopy's N edge,
		# down the lane to the unmarked van at pump six, its driver's door
		# (where Vince leans) toward the lens; the canopy overhead.
		"camera_origin": Vector3(-2.00, 1.70, 7.20),
		"camera_rotation": Vector3(-0.044, -2.854, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"nexcorp_fueling_store": {
		"scene": "res://scenes/locales/nexcorp_fueling_station.tscn",
		"requires_glb": "res://assets/3d/locales/nexcorp_fueling_station.glb",
		# Same set, the store: from beside the counter by the front window
		# ("Claire is at the counter ... She watches it through the front
		# window"), SSE out the glass to the lot and the silver rental.
		"camera_origin": Vector3(-3.60, 1.65, -5.20),
		"camera_rotation": Vector3(-0.036, -2.556, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"nexcorp_fueling_restroom": {
		"scene": "res://scenes/locales/nexcorp_fueling_station.tscn",
		"requires_glb": "res://assets/3d/locales/nexcorp_fueling_station.glb",
		# Same set, the men's room behind the store's NE corner: from inside
		# its door, the tile, the urinal, the sink and mirror, and the shut
		# stall where Boyd has the worst nine minutes of his life.
		"camera_origin": Vector3(7.25, 1.62, -12.40),
		"camera_rotation": Vector3(-0.135, 0.632, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	# (2026-10-27) VOL 3 "passengers": the same kind of station at 3 a.m. in the
	# early 2000s — "Their one stop between here and there"; "the small
	# market, bleached white light, smelling of burnt popcorn"; "gas on eight".
	# It played on vol 6's NexCorp morning: the brand's pictures skip this view
	# (not_presets in the roster), and the 2026 van, cars, badge and morning
	# sun leave it (strip).
	"gas_station_2003_night": {
		"scene": "res://scenes/locales/nexcorp_fueling_station.tscn",
		"requires_glb": "res://assets/3d/locales/nexcorp_fueling_station.glb",
		# by pump eight, across the forecourt to the lit store
		"camera_origin": Vector3(12.5, 1.6, 18.0),
		"camera_rotation": Vector3(0.02, 0.607, 0.0),
		"fov": 62.0,
		"strip": ["Sun_Morning", "Van_", "Claire_Car", "Tome_Car", "Getaway_Sedan", "Courtesy_Badge", "Ice_Chest_Gatorade", "Cash_Bill"],
		"env": {"sky_top": Color(0.02, 0.02, 0.05, 1), "sky_horizon": Color(0.14, 0.10, 0.16, 1),
			"ground_horizon": Color(0.06, 0.05, 0.06, 1), "ground_bottom": Color(0.02, 0.02, 0.02, 1),
			"ambient_color": Color(0.46, 0.46, 0.56, 1), "ambient_energy": 0.35, "fog_color": Color(0.12, 0.10, 0.14, 1),
			"fog_density": 0.004},
		"suppress_input": true,
	},
	"nexcorp_van_cargo": {
		"scene": "res://scenes/locales/nexcorp_fueling_station.tscn",
		"requires_glb": "res://assets/3d/locales/nexcorp_fueling_station.glb",
		# Same set, inside the unmarked van at pump six: from the rear doors
		# forward over the grey blanket on the cargo floor to the cab and the
		# station through the windshield. "In the back of the van, on the
		# floor, wrapped in a blanket, Diego Ramos opens his eyes."
		"camera_origin": Vector3(0.75, 1.48, 18.30),
		"camera_rotation": Vector3(-0.092, 0.133, 0.0),
		"fov": 70.0,
		# (pass 746) a closed cargo bay: the station's open-air ambient (0.70 warm white) filled it
		# edge to edge, every wall the same flat cream ("Diego closes his eyes. He sleeps.", ch6_boyd
		# n34, read as a lit box). The day comes in at the windshield and the rear-door glass; the
		# ambient is what is left of it in a steel box, and the dome lamp is the warm one
		"env": {"ambient_color": Color(0.74, 0.76, 0.80, 1), "ambient_energy": 0.30},
		"suppress_input": true,
	},
	"sam_bedroom": {
		"scene": "res://scenes/locales/sam_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/sam_bedroom.glb",
		# DRAFT 5 (2026-10-09): SAM MILLER's cornflower-blue room, upstairs at
		# 1428 Meadowlark Circle, 4.8 x 5.6 (godot x in [-2.4,2.4], z in
		# [0,-5.6]). Bed head to the W wall (godot -1.3,-3.55), the desk on
		# the E wall, the window on the cul-de-sac N, the fan overhead,
		# the dresser + closet by the door. Camera inside the door (SE)
		# looking NW: the bed, the window, the fan.
		"camera_origin": Vector3(1.60, 1.58, -0.75),
		"camera_rotation": Vector3(-0.135, deg_to_rad(40.2), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"sam_bedroom_night": {
		# (pass 714) Sam awake in her room at night — ch2_coda n13 (the 21:44 text, at her desk), ch5_meadowlark (she comes home to a dark house; her mother on her bed): a night sky in the window, the sun and the ceiling light off, her bedside and desk lamps on
		"strip": ["Key", "Fill", "Fan_Light_Kit_Practical"],   # the sun and the ceiling light; the bedside and desk lamps stay on
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.12, 0.12, 0.17, 1),
			"ground_horizon": Color(0.08, 0.08, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.34, 0.36, 0.48, 1), "ambient_energy": 0.42, "fog_color": Color(0.10, 0.10, 0.14, 1)},
		"scene": "res://scenes/locales/sam_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/sam_bedroom.glb",
		# DRAFT 5 (2026-10-09): SAM MILLER's cornflower-blue room, upstairs at
		# 1428 Meadowlark Circle, 4.8 x 5.6 (godot x in [-2.4,2.4], z in
		# [0,-5.6]). Bed head to the W wall (godot -1.3,-3.55), the desk on
		# the E wall, the window on the cul-de-sac N, the fan overhead,
		# the dresser + closet by the door. Camera inside the door (SE)
		# looking NW: the bed, the window, the fan.
		"camera_origin": Vector3(1.60, 1.58, -0.75),
		"camera_rotation": Vector3(-0.135, deg_to_rad(40.2), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"sam_bedroom_asleep": {
		# (pass 606) 'Sam ... is asleep' (ch19 n236; ch7 n105, her father's text face-up on the dresser): every lamp off, a night sky in the window
		"scene": "res://scenes/locales/sam_bedroom.tscn",
		"strip": ["Key", "Fill", "Bedside_Lamp_Bulb_Practical", "Desk_Lamp_Bulb_Practical", "Fan_Light_Kit_Practical"],
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.12, 0.12, 0.17, 1),
			"ground_horizon": Color(0.08, 0.08, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.30, 0.34, 0.46, 1), "ambient_energy": 0.34, "fog_color": Color(0.10, 0.10, 0.14, 1)},
		"requires_glb": "res://assets/3d/locales/sam_bedroom.glb",
		# DRAFT 5 (2026-10-09): SAM MILLER's cornflower-blue room, upstairs at
		# 1428 Meadowlark Circle, 4.8 x 5.6 (godot x in [-2.4,2.4], z in
		# [0,-5.6]). Bed head to the W wall (godot -1.3,-3.55), the desk on
		# the E wall, the window on the cul-de-sac N, the fan overhead,
		# the dresser + closet by the door. Camera inside the door (SE)
		# looking NW: the bed, the window, the fan.
		"camera_origin": Vector3(1.60, 1.58, -0.75),
		"camera_rotation": Vector3(-0.135, deg_to_rad(40.2), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"sam_bedroom_asleep_lamp": {
		# (pass 817) ch3 n25: 'She wakes at 03:04. She writes the dream down.' — the bedside lamp on for the writing (every other lamp off, the night sky)
		# (pass 606) 'Sam ... is asleep' (ch19 n236; ch7 n105, her father's text face-up on the dresser): every lamp off, a night sky in the window
		"scene": "res://scenes/locales/sam_bedroom.tscn",
		"strip": ["Key", "Fill", "Desk_Lamp_Bulb_Practical", "Fan_Light_Kit_Practical"],   # the bedside lamp stays lit
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.12, 0.12, 0.17, 1),
			"ground_horizon": Color(0.08, 0.08, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.30, 0.34, 0.46, 1), "ambient_energy": 0.34, "fog_color": Color(0.10, 0.10, 0.14, 1)},
		"requires_glb": "res://assets/3d/locales/sam_bedroom.glb",
		# DRAFT 5 (2026-10-09): SAM MILLER's cornflower-blue room, upstairs at
		# 1428 Meadowlark Circle, 4.8 x 5.6 (godot x in [-2.4,2.4], z in
		# [0,-5.6]). Bed head to the W wall (godot -1.3,-3.55), the desk on
		# the E wall, the window on the cul-de-sac N, the fan overhead,
		# the dresser + closet by the door. Camera inside the door (SE)
		# looking NW: the bed, the window, the fan.
		"camera_origin": Vector3(1.60, 1.58, -0.75),
		"camera_rotation": Vector3(-0.135, deg_to_rad(40.2), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"sam_bedroom_list": {
		# (pass 581) ch4, the morning she writes it: the WEDNESDAY LIST on the legal pad
		"scene": "res://scenes/locales/sam_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/sam_bedroom.glb",
		# DRAFT 5 (2026-10-09): SAM MILLER's cornflower-blue room, upstairs at
		# 1428 Meadowlark Circle, 4.8 x 5.6 (godot x in [-2.4,2.4], z in
		# [0,-5.6]). Bed head to the W wall (godot -1.3,-3.55), the desk on
		# the E wall, the window on the cul-de-sac N, the fan overhead,
		# the dresser + closet by the door. Camera inside the door (SE)
		# looking NW: the bed, the window, the fan.
		"camera_origin": Vector3(1.60, 1.58, -0.75),
		"camera_rotation": Vector3(-0.135, deg_to_rad(40.2), 0.0),
		"fov": 62.0,
		# (pass 670) ch4 Wednesday, just before six in the storm: "The rain is hitting the window hard ...
		# catching the overhead streetlight" (n21-23). The view had no weather and showed a bright day
		# street; the ch4 storm-dusk sky (miller_kitchen_ch4, meadowlark_circle_storm).
		"env": {"sky_top": Color(0.09, 0.11, 0.16, 1), "sky_horizon": Color(0.20, 0.22, 0.27, 1),
			"ground_horizon": Color(0.10, 0.11, 0.12, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1),
			"ambient_color": Color(0.36, 0.38, 0.46, 1), "ambient_energy": 0.32, "fog_color": Color(0.16, 0.17, 0.20, 1)},
		"suppress_input": true,
	},
	"sam_bedroom_ch9": {
		# (pass 489) Sam's room in October (vol6 ch9's coda, inline from n86 to n92): the notebook on the shelf above the desk beside the bayou photograph and the cracked mirror shard (parts tagged __sam_bedroom_ch9)
		"scene": "res://scenes/locales/sam_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/sam_bedroom.glb",
		# DRAFT 5 (2026-10-09): SAM MILLER's cornflower-blue room, upstairs at
		# 1428 Meadowlark Circle, 4.8 x 5.6 (godot x in [-2.4,2.4], z in
		# [0,-5.6]). Bed head to the W wall (godot -1.3,-3.55), the desk on
		# the E wall, the window on the cul-de-sac N, the fan overhead,
		# the dresser + closet by the door. Camera inside the door (SE)
		# looking NW: the bed, the window, the fan.
		"camera_origin": Vector3(1.60, 1.58, -0.75),
		"camera_rotation": Vector3(-0.135, deg_to_rad(40.2), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"school_field_evening": {
		"scene": "res://scenes/locales/school_field_evening.tscn",
		"requires_glb": "res://assets/3d/locales/school_field_evening.glb",
		"env": {"fog_density": 0.0020},   # (2026-10-27) the scene's 0.0045 greyed the far stands at dusk
		# OUTDOOR: the true-scale gridiron (x sideline-to-sideline, +-24.4;
		# y downfield, south end line 0 -> north 109.7; godot (x, z, -y)).
		# Draft 5 (2026-10-09): the HOME stands and press box are EAST,
		# behind the home bench ("third row, behind the home bench"); a
		# visitors' stand west; the lot and the field gate south. Camera
		# just past the south end line by the gate, looking downfield NW:
		# striped turf and both goalposts, the home stands frame-right.
		# (2026-10-27, the Deck: "football field and stadium is still nonsense
		# … illogical") the lens stood behind the south goalpost looking down
		# the long axis: 110 m of field going grey into the haze, the people a
		# speck. It stands now where a person at the game stands — the walk
		# in front of the HOME stands at the home 40, eye height — looking
		# across the bench and the practice at midfield to the visitors'
		# stands, the lights both sides.
		"camera_origin": Vector3(29.4, 2.0, -46.0),
		"camera_rotation": Vector3(-0.05, deg_to_rad(71.2), 0.0),
		"fov": 60.0,
		"suppress_input": true,
		"far": 700.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"school_field_day": {
		"scene": "res://scenes/locales/school_field_evening.tscn",
		"requires_glb": "res://assets/3d/locales/school_field_evening.glb",
		# OUTDOOR: the true-scale gridiron (x sideline-to-sideline, +-24.4;
		# y downfield, south end line 0 -> north 109.7; godot (x, z, -y)).
		# Draft 5 (2026-10-09): the HOME stands and press box are EAST,
		# behind the home bench ("third row, behind the home bench"); a
		# visitors' stand west; the lot and the field gate south. Camera
		# just past the south end line by the gate, looking downfield NW:
		# striped turf and both goalposts, the home stands frame-right.
		# (2026-10-11, pass 61) THE SAME PLACE at the other hour: two-a-days at dawn and seven-thirty (ch13), the depth chart at twelve
		# forty (ch19), the six PM walk-through "is light" (ch19), Vinton's bus (ch22)
		# played under the floods.
		# The authored rig is suffixed to school_field_evening; this twin has its own lights and env.
		# (2026-10-27, the Deck: "football field and stadium is still nonsense
		# … illogical") the lens stood behind the south goalpost looking down
		# the long axis: 110 m of field going grey into the haze, the people a
		# speck. It stands now where a person at the game stands — the walk
		# in front of the HOME stands at the home 40, eye height — looking
		# across the bench and the practice at midfield to the visitors'
		# stands, the lights both sides.
		# (pass 480, draft 6) a 400 m track rings the field now ("the back
		# stretch of the synthetic track"): this lens stands on the infield
		# between the home bench and the track; ch13's first thirty lines
		# play in the lot (school_field_lot).
		"camera_origin": Vector3(29.4, 2.0, -46.0),
		"camera_rotation": Vector3(-0.05, deg_to_rad(71.2), 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.82, 0.82, 0.80, 1), "ambient_energy": 0.90, "fog_color": Color(0.80, 0.82, 0.80, 1),
			"fog_density": 0.0012},   # (2026-10-27) the scene's 0.0045 greyed the turf across 110 m
		"suppress_input": true,
		"far": 700.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"school_field_day_chart": {
		# (pass 584) ch19, the depth chart: Tucker's Tacoma with its door open
		"scene": "res://scenes/locales/school_field_evening.tscn",
		"requires_glb": "res://assets/3d/locales/school_field_evening.glb",
		# OUTDOOR: the true-scale gridiron (x sideline-to-sideline, +-24.4;
		# y downfield, south end line 0 -> north 109.7; godot (x, z, -y)).
		# Draft 5 (2026-10-09): the HOME stands and press box are EAST,
		# behind the home bench ("third row, behind the home bench"); a
		# visitors' stand west; the lot and the field gate south. Camera
		# just past the south end line by the gate, looking downfield NW:
		# striped turf and both goalposts, the home stands frame-right.
		# (2026-10-11, pass 61) THE SAME PLACE at the other hour: two-a-days at dawn and seven-thirty (ch13), the depth chart at twelve
		# forty (ch19), the six PM walk-through "is light" (ch19), Vinton's bus (ch22)
		# played under the floods.
		# The authored rig is suffixed to school_field_evening; this twin has its own lights and env.
		# (2026-10-27, the Deck: "football field and stadium is still nonsense
		# … illogical") the lens stood behind the south goalpost looking down
		# the long axis: 110 m of field going grey into the haze, the people a
		# speck. It stands now where a person at the game stands — the walk
		# in front of the HOME stands at the home 40, eye height — looking
		# across the bench and the practice at midfield to the visitors'
		# stands, the lights both sides.
		# (pass 480, draft 6) a 400 m track rings the field now ("the back
		# stretch of the synthetic track"): this lens stands on the infield
		# between the home bench and the track; ch13's first thirty lines
		# play in the lot (school_field_lot).
		"camera_origin": Vector3(29.4, 2.0, -46.0),
		"camera_rotation": Vector3(-0.05, deg_to_rad(71.2), 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.82, 0.82, 0.80, 1), "ambient_energy": 0.90, "fog_color": Color(0.80, 0.82, 0.80, 1),
			"fog_density": 0.0012},   # (2026-10-27) the scene's 0.0045 greyed the turf across 110 m
		"suppress_input": true,
		"far": 700.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"school_field_day_vinton": {
		# (pass 584) ch22, four oh-three: the Vinton bus in the lot
		"scene": "res://scenes/locales/school_field_evening.tscn",
		"requires_glb": "res://assets/3d/locales/school_field_evening.glb",
		# OUTDOOR: the true-scale gridiron (x sideline-to-sideline, +-24.4;
		# y downfield, south end line 0 -> north 109.7; godot (x, z, -y)).
		# Draft 5 (2026-10-09): the HOME stands and press box are EAST,
		# behind the home bench ("third row, behind the home bench"); a
		# visitors' stand west; the lot and the field gate south. Camera
		# just past the south end line by the gate, looking downfield NW:
		# striped turf and both goalposts, the home stands frame-right.
		# (2026-10-11, pass 61) THE SAME PLACE at the other hour: two-a-days at dawn and seven-thirty (ch13), the depth chart at twelve
		# forty (ch19), the six PM walk-through "is light" (ch19), Vinton's bus (ch22)
		# played under the floods.
		# The authored rig is suffixed to school_field_evening; this twin has its own lights and env.
		# (2026-10-27, the Deck: "football field and stadium is still nonsense
		# … illogical") the lens stood behind the south goalpost looking down
		# the long axis: 110 m of field going grey into the haze, the people a
		# speck. It stands now where a person at the game stands — the walk
		# in front of the HOME stands at the home 40, eye height — looking
		# across the bench and the practice at midfield to the visitors'
		# stands, the lights both sides.
		# (pass 480, draft 6) a 400 m track rings the field now ("the back
		# stretch of the synthetic track"): this lens stands on the infield
		# between the home bench and the track; ch13's first thirty lines
		# play in the lot (school_field_lot).
		"camera_origin": Vector3(29.4, 2.0, -46.0),
		"camera_rotation": Vector3(-0.05, deg_to_rad(71.2), 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.82, 0.82, 0.80, 1), "ambient_energy": 0.90, "fog_color": Color(0.80, 0.82, 0.80, 1),
			"fog_density": 0.0012},   # (2026-10-27) the scene's 0.0045 greyed the turf across 110 m
		"suppress_input": true,
		"far": 700.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"school_field_lot": {
		"scene": "res://scenes/locales/school_field_evening.tscn",
		"requires_glb": "res://assets/3d/locales/school_field_evening.glb",
		# (pass 480) ch13's LOT at five fifty-three: "The truck is in the lot
		# when Ben pulls in"; "parked at the head of the lot, in the spot that
		# has been Coach K's ... the spot closest to the field gate"; Coach K at
		# the tailgate loading the cart; Brent's F-150, Tucker's Tacoma pulling
		# in. Thirty lines played on the field from the home bench. From the
		# lot behind Coach K's stall, looking NE: the white F-250 at the head of
		# the lot right, the field gate centre, the track, the field and the
		# home stands and poles beyond (its close-ups at the tailgate). Before sunrise: the
		# lot lamps still lit. [view:school_field_day] at n41 ("Coach K does
		# not, this morning, run with them") returns to the field.
		"camera_origin": Vector3(2.0, 1.65, 45.5),
		"camera_rotation": Vector3(-0.03, -0.785, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.30, 0.40, 0.62, 1), "sky_horizon": Color(0.92, 0.76, 0.60, 1),
			"ground_horizon": Color(0.40, 0.38, 0.36, 1), "ground_bottom": Color(0.16, 0.17, 0.16, 1),
			"ambient_color": Color(0.70, 0.70, 0.78, 1), "ambient_energy": 0.75, "fog_color": Color(0.74, 0.68, 0.64, 1),
			"fog_density": 0.0016},
		# (pass 723) the lot BEFORE five fifty-six: Tucker's Tacoma is not in it
		# yet (nor Brent's F-150, tagged to the arrivals view)
		"strip": ["Tacoma"],
		"suppress_input": true,
		"far": 700.0,
	},
	"school_field_lot_arrivals": {
		# vol6 ch13 n28-40: "The other kids start arriving at five fifty-six. / Brent Kowalski's truck is the second to pull in ... a black F-150 that is, like Coach K's, immaculate." The lot with the kids' trucks in it (the F-150, Tucker's Tacoma); school_field_lot is the lot before they come.
		"scene": "res://scenes/locales/school_field_evening.tscn",
		"requires_glb": "res://assets/3d/locales/school_field_evening.glb",
		# (pass 480) ch13's LOT at five fifty-three: "The truck is in the lot
		# when Ben pulls in"; "parked at the head of the lot, in the spot that
		# has been Coach K's ... the spot closest to the field gate"; Coach K at
		# the tailgate loading the cart; Brent's F-150, Tucker's Tacoma pulling
		# in. Thirty lines played on the field from the home bench. From the
		# lot behind Coach K's stall, looking NE: the white F-250 at the head of
		# the lot right, the field gate centre, the track, the field and the
		# home stands and poles beyond (its close-ups at the tailgate). Before sunrise: the
		# lot lamps still lit. [view:school_field_day] at n41 ("Coach K does
		# not, this morning, run with them") returns to the field.
		"camera_origin": Vector3(2.0, 1.65, 45.5),
		"camera_rotation": Vector3(-0.03, -0.785, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.30, 0.40, 0.62, 1), "sky_horizon": Color(0.92, 0.76, 0.60, 1),
			"ground_horizon": Color(0.40, 0.38, 0.36, 1), "ground_bottom": Color(0.16, 0.17, 0.16, 1),
			"ambient_color": Color(0.70, 0.70, 0.78, 1), "ambient_energy": 0.75, "fog_color": Color(0.74, 0.68, 0.64, 1),
			"fog_density": 0.0016},
		"suppress_input": true,
		"far": 700.0,
	},
	# ── VOL 2 — Small Wood High's field (build_small_wood_field.py, 2026-10-27) ──
	# The Deck: "football field and stadium is still nonsense … it's all
	# illogical nonsense" — vol 2's 1997 Oregon home games were played on vol
	# 6's 2026 Texas field. Small Wood's own (Andy: green and white; a running
	# track round the field; the home stand covered under an elevated slanted
	# roof): the stand east past the track, the wooden poles, the firs.
	# ── VOL 2 — "mayhune": her fifteenth birthday (build_small_wood_backyard.py, 2026-10-27) ──
	# It played on vol 6's 2026 Texas backyard. "a large table out in the
	# backyard. It was summer"; "a sprinkler, on a slip and slide"; "broken water
	# balloons ... in the tall grass"; "a fog horn off in the distance, birds
	# overhead". From the lawn by the slip and slide, back across the yard to
	# the table and the house, the firs over the fence behind the lens.
	# VOL 3 ch 6 arcadeum (2026-10-28): the Honolulu high-rise's ground floor
	# and its boutique game store, early 2000s (build_honolulu_highrise.py).
	# It played on the 2052 cedar tower lobby and the 2026 Cosmic Comics.
	# VOL 3 ch 4 invitation only (2026-10-28): a Friday in downtown Portland,
	# early 2000s (build_portland_downtown.py) — "window drop shopping
	# independent record stores, trailblazing Powells book store"; the pigeon
	# plaza at the street's east end; that night the vacant gallery. They
	# played on the 2052 Smolvud Main Street and cedar tower lobby.
	"portland_street_friday": {
		"scene": "res://scenes/locales/portland_downtown.tscn",
		"requires_glb": "res://assets/3d/locales/portland_downtown.glb",
		"camera_origin": Vector3(-12.0, 1.6, -1.0),
		"camera_rotation": Vector3(0.02, -0.55, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"vacant_gallery_lobby": {
		"scene": "res://scenes/locales/portland_downtown.tscn",
		"requires_glb": "res://assets/3d/locales/portland_downtown.glb",
		"camera_origin": Vector3(104.5, 1.6, -1.2),
		"camera_rotation": Vector3(-0.04, 0.25, 0.0),
		"fov": 66.0,
		"env": {"sky_top": Color(0.06, 0.07, 0.12, 1), "sky_horizon": Color(0.16, 0.14, 0.18, 1),
			"ground_horizon": Color(0.10, 0.09, 0.10, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1),
			"ambient_color": Color(0.46, 0.48, 0.52, 1), "ambient_energy": 0.40, "fog_color": Color(0.14, 0.14, 0.16, 1)},
		"suppress_input": true,
	},
	# VOL 4 apartments (2026-10-28, build_vol4_apartments.py): influx's
	# one-bedroom in a gated complex an hour before sunrise, and Chess's
	# building — the old elevator and the hallway where Earl passes with his
	# garden trough. Both played on vol 7's 2052 Finn apartment.
	# ── VOL 2 — ch9 "In town": the interview room (2026-10-29) ─────────
	# It played on the County Line gas station. "My name is James, he said to
	# me, when we were sitting and everything was ready." From the SE corner
	# by the door, NW across the steel table to Julie's chair, the mirror and
	# the officer standing by it; the coffee cart at frame right.
	"small_wood_interview_room": {
		"scene": "res://scenes/locales/small_wood_police.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_police.glb",
		"camera_origin": Vector3(4.30, 1.62, -0.35),
		"camera_rotation": Vector3(-0.207, 0.8935, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"vol4_apartment_dawn": {
		"scene": "res://scenes/locales/vol4_apartments.tscn",
		"requires_glb": "res://assets/3d/locales/vol4_apartments.glb",
		# (2026-10-30) in/flux: "He wakes to troubled dreams ... He fills the
		# morning emptiness with hot coffee diluted to last through the
		# weekend." From the NE corner looking SW: the bed and its tangled
		# sheets right, the kitchenette and the coffee maker left, the table
		# with the keys between (it looked WNW past the coffee to a bare wall)
		"camera_origin": Vector3(6.6, 1.6, -4.4),
		"camera_rotation": Vector3(-0.10, 2.11, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"chess_hallway": {
		"scene": "res://scenes/locales/vol4_apartments.tscn",
		"requires_glb": "res://assets/3d/locales/vol4_apartments.glb",
		"camera_origin": Vector3(41.6, 1.6, -0.6),
		"camera_rotation": Vector3(-0.02, 0.0, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.52, 0.62, 0.80, 1), "sky_horizon": Color(0.78, 0.80, 0.84, 1),
			"ground_horizon": Color(0.40, 0.38, 0.36, 1), "ground_bottom": Color(0.20, 0.20, 0.20, 1),
			"ambient_color": Color(0.76, 0.74, 0.70, 1), "ambient_energy": 0.60, "fog_color": Color(0.70, 0.72, 0.76, 1)},
		"suppress_input": true,
	},
	"honolulu_lobby": {
		"scene": "res://scenes/locales/honolulu_highrise.tscn",
		"requires_glb": "res://assets/3d/locales/honolulu_highrise.glb",
		"camera_origin": Vector3(-5.0, 1.6, -2.5),
		"camera_rotation": Vector3(-0.04, -1.03, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"honolulu_game_store": {
		"scene": "res://scenes/locales/honolulu_highrise.tscn",
		"requires_glb": "res://assets/3d/locales/honolulu_highrise.glb",
		"camera_origin": Vector3(9.6, 1.6, -9.6),
		"camera_rotation": Vector3(-0.08, -2.16, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	# (2026-10-28) mayhune, that night: "she went up to her room and sat in
	# silence. She looked over all her unwrapped presents" — the stethoscope
	# on the quilt, the pillows under the window, the desk lamp on. It played
	# on the narrator's ranch bedroom (vol2_bedroom_window_night).
	"mayhune_room_night": {
		"scene": "res://scenes/locales/small_wood_backyard.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_backyard.glb",
		"camera_origin": Vector3(44.0, 1.5, -0.45),
		"camera_rotation": Vector3(-0.14, 0.56, 0.0),
		"fov": 64.0,
		"strip": ["Sun__", "SkyFill__"],
		"env": {"sky_top": Color(0.05, 0.06, 0.12, 1), "sky_horizon": Color(0.14, 0.14, 0.22, 1),
			"ground_horizon": Color(0.08, 0.09, 0.10, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1),
			"ambient_color": Color(0.40, 0.38, 0.46, 1), "ambient_energy": 0.45, "fog_color": Color(0.12, 0.12, 0.18, 1)},
		"suppress_input": true,
	},
	"small_wood_backyard_party": {
		"scene": "res://scenes/locales/small_wood_backyard.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_backyard.glb",
		# (2026-10-30) out on the lawn facing the house, between the kids at
		# the sprinkler (right) and the table and its parents (left)
		"camera_origin": Vector3(1.5, 1.6, -14.5),
		"camera_rotation": Vector3(-0.10, 3.1416, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"small_wood_field_night": {
		"scene": "res://scenes/locales/small_wood_field.tscn",
		"far": 600.0,   # the ridges behind the firs
		"requires_glb": "res://assets/3d/locales/small_wood_field.glb",
		# points of impact / rewind: "The stadium lights hung over the field in
		# a white haze, the bleachers stamping and steaming in the cold."; "my
		# helmet off while I stood on the sidelines". On the home sideline at
		# the 45, eye height, looking up a touch at the full home stand under
		# its roof, the lights' haze above it.
		# (draft 2, Andy: the track rings the field, the stand past it) from the
		# bench's edge of the infield, across the track to the stand.
		"camera_origin": Vector3(26.5, 1.62, -48.9),
		"camera_rotation": Vector3(0.08, deg_to_rad(-76.0), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.03, 0.04, 0.08, 1), "sky_horizon": Color(0.20, 0.22, 0.28, 1),
			"ground_horizon": Color(0.08, 0.10, 0.08, 1), "ground_bottom": Color(0.03, 0.04, 0.03, 1),
			"ambient_color": Color(0.48, 0.52, 0.64, 1), "ambient_energy": 0.45, "fog_color": Color(0.60, 0.62, 0.66, 1)},
		"suppress_input": true,
	},
	"small_wood_field_dusk": {
		"scene": "res://scenes/locales/small_wood_field.tscn",
		"far": 600.0,   # the ridges behind the firs
		"requires_glb": "res://assets/3d/locales/small_wood_field.glb",
		# interlude one: two-a-days, "morning and evening sessions of football
		# practice"; May "Content just to sit around half the day and watch the
		# boys practice". From the visitors' side across the empty field to the
		# home stand in the last sun, a few players walking off, May in the
		# stand, the firs behind.
		"camera_origin": Vector3(10.0, 1.62, -44.0),
		"camera_rotation": Vector3(0.05, deg_to_rad(-82.0), 0.0),
		"fov": 58.0,
		"env": {"sky_top": Color(0.30, 0.38, 0.62, 1), "sky_horizon": Color(0.96, 0.70, 0.48, 1),
			"ground_horizon": Color(0.40, 0.36, 0.28, 1), "ground_bottom": Color(0.14, 0.16, 0.12, 1),
			"ambient_color": Color(0.86, 0.74, 0.62, 1), "ambient_energy": 0.80, "fog_color": Color(0.82, 0.68, 0.58, 1),
			"fog_density": 0.0015},
		"suppress_input": true,
	},
	# (2026-10-30) the interlude's lines on May — "Her name was May" / "Content
	# just to sit around half the day and watch the boys practice": from the
	# home sideline by the track, up at her in the stand's third row, the
	# stand running off right under its roof, the firs behind. The dusk
	# wide had her at 15 px. The practice parts and the dusk lights are
	# tagged for both views.
	"small_wood_field_may": {
		"scene": "res://scenes/locales/small_wood_field.tscn",
		"far": 600.0,
		"requires_glb": "res://assets/3d/locales/small_wood_field.glb",
		"camera_origin": Vector3(40.0, 1.55, -40.0),
		"camera_rotation": Vector3(0.12, -0.68, 0.0),
		"fov": 45.0,
		"env": {"sky_top": Color(0.30, 0.38, 0.62, 1), "sky_horizon": Color(0.96, 0.70, 0.48, 1),
			"ground_horizon": Color(0.40, 0.36, 0.28, 1), "ground_bottom": Color(0.14, 0.16, 0.12, 1),
			"ambient_color": Color(0.86, 0.74, 0.62, 1), "ambient_energy": 0.80, "fog_color": Color(0.82, 0.68, 0.58, 1),
			"fog_density": 0.0015},
		"suppress_input": true,
	},
	# ── VOL 1 — Houston outside, 2010s, "weird and fantastical" (build_houston_bayou.py, 2026-10-27) ──
	# Andy: vol 1 is 2010s Houston; the interiors may share with New Orleans,
	# the outside may not — the park and the river had played on vol 5's
	# Graustark riverfront. The park on Buffalo Bayou at x 0; the dream river
	# at x 3000.
	"houston_park_day": {
		"scene": "res://scenes/locales/houston_bayou.tscn",
		"requires_glb": "res://assets/3d/locales/houston_bayou.glb",
		"far": 3200.0,   # downtown over the trees, 1.2-1.7 km east; (2026-10-31) the far bank at 2.75 km
		# ch2: "EXT. THE PARK — DAY"; "Faust is jogging with his friend, Jacob":
		# on the trail along the bayou, east toward the footbridge and downtown.
		"camera_origin": Vector3(-30.0, 1.6, 26.0),
		"camera_rotation": Vector3(0.03, -1.40, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"jd_river": {
		"scene": "res://scenes/locales/houston_bayou.tscn",
		"requires_glb": "res://assets/3d/locales/houston_bayou.glb",
		"far": 700.0,
		# ch10: "Judgement Day isn't on a road anymore."; "On the shore, things go
		# by. A strip mall. A Little League diamond with the lights still on.";
		# the toll gate; "a building sits on the water with every light on" —
		# over the sedan's roof, up the river.
		"camera_origin": Vector3(3000.0, 1.9, 5.5),
		"camera_rotation": Vector3(-0.06, 0.0, 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.06, 0.05, 0.16, 1), "sky_horizon": Color(0.34, 0.24, 0.50, 1),
			"ground_horizon": Color(0.12, 0.10, 0.20, 1), "ground_bottom": Color(0.04, 0.04, 0.08, 1),
			"ambient_color": Color(0.56, 0.52, 0.82, 1), "ambient_energy": 0.95, "fog_color": Color(0.30, 0.26, 0.46, 1),
			"fog_density": 0.002},
		"suppress_input": true,
	},
	"jd_river_turn": {
		"scene": "res://scenes/locales/houston_bayou.tscn",
		"requires_glb": "res://assets/3d/locales/houston_bayou.glb",
		"far": 700.0,
		# ch15: "Out in the middle of the river it's very quiet. There's no
		# shore on either side."; far ahead, "Club #, with no line and no sign,
		# just a door."
		"camera_origin": Vector3(3000.0, 1.9, 304.5),
		"camera_rotation": Vector3(-0.04, 3.1416, 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.06, 0.05, 0.16, 1), "sky_horizon": Color(0.34, 0.24, 0.50, 1),
			"ground_horizon": Color(0.12, 0.10, 0.20, 1), "ground_bottom": Color(0.04, 0.04, 0.08, 1),
			"ambient_color": Color(0.56, 0.52, 0.82, 1), "ambient_energy": 0.95, "fog_color": Color(0.30, 0.26, 0.46, 1),
			"fog_density": 0.002},
		"suppress_input": true,
	},
	# ── VOL 3 — "v. emulsion": Kathy's Utah run (build_desert_route.py, 2026-10-27) ──
	# The Deck: "vol 1-4 is still super broken … illogical nonsense" — the
	# chapter's "blasted Utah desert red" played on vol 6's 2026 Texas Gulf
	# highway, the corporate NexCorp station and a Louisiana motel. Its own
	# road, early 2000s (Andy: vol 3's era): three areas 400 m apart (highway x 0, station x +400, motel x -400).
	"utah_highway_day": {
		"scene": "res://scenes/locales/desert_route.tscn",
		"far": 2000.0,   # the mesas on the horizon
		"requires_glb": "res://assets/3d/locales/desert_route.glb",
		# "the baby blue Plymouth voyager … through blasted Utah desert red,
		# summer heat ashimmer undulating black tarmac horizon": from the
		# shoulder, the Voyager going away up the two-lane, a semi coming on.
		"camera_origin": Vector3(5.5, 1.5, 40.0),
		"camera_rotation": Vector3(0.0, 0.06, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"dust_storm_highway": {
		"scene": "res://scenes/locales/desert_route.tscn",
		"requires_glb": "res://assets/3d/locales/desert_route.glb",
		# red dust: "it all turns into this great red smear"; the Voyager on the
		# shoulder; ahead in the red, "a long burning mass of wreckage".
		"camera_origin": Vector3(4.0, 1.6, 31.0),
		"camera_rotation": Vector3(0.02, 0.0, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.52, 0.22, 0.14, 1), "sky_horizon": Color(0.76, 0.36, 0.22, 1),
			"ground_horizon": Color(0.62, 0.30, 0.20, 1), "ground_bottom": Color(0.30, 0.14, 0.10, 1),
			"ambient_color": Color(0.86, 0.44, 0.30, 1), "ambient_energy": 0.55, "fog_color": Color(0.70, 0.30, 0.18, 1),
			"fog_density": 0.022},
		"suppress_input": true,
		"far": 1650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"desert_gas_station": {
		"scene": "res://scenes/locales/desert_route.tscn",
		"far": 2000.0,   # the mesas on the horizon
		"requires_glb": "res://assets/3d/locales/desert_route.glb",
		# "empty places just off the main drag": from the drag past the
		# pumps and the Voyager to the one-room store, the ice chest out front.
		"camera_origin": Vector3(403.0, 1.6, 8.0),
		"camera_rotation": Vector3(0.02, 0.0, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"desert_motel_dusk": {
		"scene": "res://scenes/locales/desert_route.tscn",
		"far": 2000.0,   # the mesas on the horizon
		"requires_glb": "res://assets/3d/locales/desert_route.glb",
		# "She pulled into a motel some twenty miles down": the lot, the office
		# lit where the elderly woman watches the television, the rooms beyond.
		"camera_origin": Vector3(-392.0, 1.6, 18.0),
		"camera_rotation": Vector3(0.02, -0.496, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.30, 0.30, 0.56, 1), "sky_horizon": Color(0.98, 0.62, 0.40, 1),
			"ground_horizon": Color(0.56, 0.36, 0.26, 1), "ground_bottom": Color(0.22, 0.14, 0.10, 1),
			"ambient_color": Color(0.84, 0.66, 0.58, 1), "ambient_energy": 0.60, "fog_color": Color(0.86, 0.58, 0.44, 1),
			"fog_density": 0.0008},
		"suppress_input": true,
	},
	"motel_pool_dusk": {
		"scene": "res://scenes/locales/desert_route.tscn",
		"far": 2000.0,   # the mesas on the horizon
		"requires_glb": "res://assets/3d/locales/desert_route.glb",
		# "The kids all found the pool and watched the sky change, the dust pass
		# over … ran along the concrete shorelines": the deck, across the water
		# to the rooms.
		"camera_origin": Vector3(-395.0, 1.6, 2.5),
		"camera_rotation": Vector3(-0.08, 0.611, 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.30, 0.30, 0.56, 1), "sky_horizon": Color(0.98, 0.62, 0.40, 1),
			"ground_horizon": Color(0.56, 0.36, 0.26, 1), "ground_bottom": Color(0.22, 0.14, 0.10, 1),
			"ambient_color": Color(0.84, 0.66, 0.58, 1), "ambient_energy": 0.60, "fog_color": Color(0.86, 0.58, 0.44, 1),
			"fog_density": 0.0008},
		"suppress_input": true,
	},
	"motel_room_dusk": {
		"scene": "res://scenes/locales/desert_route.tscn",
		"requires_glb": "res://assets/3d/locales/desert_route.glb",
		# "Kathy had sat on the single bed in the empty room, the television on":
		# room No. 4 from inside its door — the bed, the lamp, the bathroom door.
		# (2026-10-30) turned 11° right: "the television on" sat cut at the edge
		"camera_origin": Vector3(-401.625, 1.55, -14.700),
		"camera_rotation": Vector3(-0.12, 0.30, 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.80, 0.64, 0.54, 1), "ambient_energy": 0.40, "fog_density": 0.0},
		"suppress_input": true,
		"far": 1800.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"ramos_kitchen_morning": {
		"scene": "res://scenes/locales/ramos_kitchen_morning.tscn",
		"requires_glb": "res://assets/3d/locales/ramos_kitchen_morning.glb",
		# Graciela's kitchen, the rosary afternoon (2026-10-06: one room
		# with grandmother_kitchen_morning, built by _props/ramos_kitchen.py).
		# From the hall doorway looking NW at "the small round table under
		# the window" — the rosary, the coffee, the cordless phone — the
		# canisters and the sink beyond.
		"camera_origin": Vector3(-0.25, 1.58, -0.45),
		"camera_rotation": Vector3(-0.179, 0.517, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"ramos_kitchen_soup": {
		# (pass 586) ch10 at four thirty-eight: 'She brings the soup'
		"scene": "res://scenes/locales/ramos_kitchen_morning.tscn",
		"requires_glb": "res://assets/3d/locales/ramos_kitchen_morning.glb",
		# Graciela's kitchen, the rosary afternoon (2026-10-06: one room
		# with grandmother_kitchen_morning, built by _props/ramos_kitchen.py).
		# From the hall doorway looking NW at "the small round table under
		# the window" — the rosary, the coffee, the cordless phone — the
		# canisters and the sink beyond.
		"camera_origin": Vector3(-0.25, 1.58, -0.45),
		"camera_rotation": Vector3(-0.179, 0.517, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"ramos_kitchen_eggs": {
		# (pass 586) ch10's morning: the eggs with chorizo in the skillet
		"scene": "res://scenes/locales/ramos_kitchen_morning.tscn",
		"requires_glb": "res://assets/3d/locales/ramos_kitchen_morning.glb",
		# Graciela's kitchen, the rosary afternoon (2026-10-06: one room
		# with grandmother_kitchen_morning, built by _props/ramos_kitchen.py).
		# From the hall doorway looking NW at "the small round table under
		# the window" — the rosary, the coffee, the cordless phone — the
		# canisters and the sink beyond.
		"camera_origin": Vector3(-0.25, 1.58, -0.45),
		"camera_rotation": Vector3(-0.179, 0.517, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"bianca_kitchen_morning": {
		"scene": "res://scenes/locales/bianca_kitchen_morning.tscn",
		"requires_glb": "res://assets/3d/locales/bianca_kitchen_morning.glb",
		# (pass 604) ch11 n17-19: "She puts on the robe ... She goes downstairs" — she is wearing it; the hook by the back door is bare
		"strip": ["Green_Robe", "Table_Pendant_Practical", "Island_Pendant_0_Practical", "Island_Pendant_1_Practical", "Mud_Flushmount_Practical", "FR_Floor_Lamp_Practical"],   # (pass 815) "She does not turn on the overhead. She turns on, instead, the small under-cabinet light over the sink" (ch11 n25): the sink light and the hood lamp (bk_sink) only
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the sideboard by the east window, looking SW over Mike's chair and the table to the back door's robe and the dark family room.
		"camera_origin": Vector3(3.90, 1.60, -6.00),
		"camera_rotation": Vector3(-0.106, 2.495, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"bianca_kitchen_morning_predawn": {
		# (pass 815) ch11 n25-40: 'She does not turn on the overhead. She turns on, instead, the small under-cabinet light over the sink' — the sink light alone; Don's porch light comes on at 5:02 (n41, back to bianca_kitchen_morning)
		"scene": "res://scenes/locales/bianca_kitchen_morning.tscn",
		"requires_glb": "res://assets/3d/locales/bianca_kitchen_morning.glb",
		# (pass 604) ch11 n17-19: "She puts on the robe ... She goes downstairs" — she is wearing it; the hook by the back door is bare
		"strip": ["Green_Robe", "Table_Pendant_Practical", "Island_Pendant_0_Practical", "Island_Pendant_1_Practical", "Mud_Flushmount_Practical", "FR_Floor_Lamp_Practical", "Don_Porch_Light_Practical"],   # the sink light alone; Don's porch light comes on at 5:02 (n41)
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the sideboard by the east window, looking SW over Mike's chair and the table to the back door's robe and the dark family room.
		"camera_origin": Vector3(3.90, 1.60, -6.00),
		"camera_rotation": Vector3(-0.106, 2.495, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"bianca_kitchen_morning_dark": {
		# (pass 815) ch11 n19-24: 'She goes downstairs ... The kitchen is dark.' — every lamp off, the sink light too, Don's porch light not yet on
		"scene": "res://scenes/locales/bianca_kitchen_morning.tscn",
		"requires_glb": "res://assets/3d/locales/bianca_kitchen_morning.glb",
		# (pass 604) ch11 n17-19: "She puts on the robe ... She goes downstairs" — she is wearing it; the hook by the back door is bare
		"strip": ["Green_Robe", "Table_Pendant_Practical", "Island_Pendant_0_Practical", "Island_Pendant_1_Practical", "Mud_Flushmount_Practical", "FR_Floor_Lamp_Practical", "UnderCab_Light_Practical", "Range_Hood_Lamp_Lens_Practical", "Don_Porch_Light_Practical", "Fill__"],   # "The kitchen is dark." (n23): every lamp off, the warm fill too (Fill_Dark, the Saturday rig, instead)
		"env": {"ambient_color": Color(0.52, 0.58, 0.74, 1), "ambient_energy": 0.24},
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the sideboard by the east window, looking SW over Mike's chair and the table to the back door's robe and the dark family room.
		"camera_origin": Vector3(3.90, 1.60, -6.00),
		"camera_rotation": Vector3(-0.106, 2.495, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"bianca_kitchen_morning_sat": {
		# (pass 574) Saturday's kitchen in the dark (ch22 n0-31: 'She does not, this morning, turn on the lamp') and Sunday 1:20 AM (ch22_sunday n31)
		"scene": "res://scenes/locales/bianca_kitchen_morning.tscn",
		"requires_glb": "res://assets/3d/locales/bianca_kitchen_morning.glb",
		# (pass 741) 'She does not, this morning, turn on the lamp ... The
		# cul-de-sac through the kitchen window is dark' (ch22 n10-13): every
		# lamp in the room was on. The house's lamps go, and Don's porch
		# light across the street until it comes on at 5:02 (n27, _sat_worn).
		"strip": ["Table_Pendant_Practical", "Island_Pendant_0_Practical", "Island_Pendant_1_Practical", "Mud_Flushmount_Practical", "FR_Floor_Lamp_Practical", "Don_Porch_Light_Practical"],
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the sideboard by the east window, looking SW over Mike's chair and the table to the back door's robe and the dark family room.
		"camera_origin": Vector3(3.90, 1.60, -6.00),
		"camera_rotation": Vector3(-0.106, 2.495, 0.0),
		"fov": 62.0,
		# (pass 741) with the lamps off the room still read at 0.41: the
		# set's ambient (0.50) was doing the lighting. Half of it, cooler.
		"env": {"ambient_color": Color(0.52, 0.58, 0.74, 1), "ambient_energy": 0.24},
		"suppress_input": true,
	},
	"bianca_kitchen_morning_sat_worn": {
		# (pass 604) the robe is ON her: Saturday from the table on ('the green terrycloth robe she is wearing', ch22 n21) and Sunday 1:20 AM in from the porch (ch22_sunday n15 'She is wearing the green terrycloth robe') — the hook by the back door is bare
		# (pass 574) Saturday's kitchen in the dark (ch22 n0-31: 'She does not, this morning, turn on the lamp') and Sunday 1:20 AM (ch22_sunday n31)
		"scene": "res://scenes/locales/bianca_kitchen_morning.tscn",
		"requires_glb": "res://assets/3d/locales/bianca_kitchen_morning.glb",
		"strip": ["Green_Robe", "Table_Pendant_Practical", "Island_Pendant_0_Practical", "Island_Pendant_1_Practical", "Mud_Flushmount_Practical", "FR_Floor_Lamp_Practical"],   # (pass 741) the lamps off; Don's light stays (5:02, n27)
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the sideboard by the east window, looking SW over Mike's chair and the table to the back door's robe and the dark family room.
		"camera_origin": Vector3(3.90, 1.60, -6.00),
		"camera_rotation": Vector3(-0.106, 2.495, 0.0),
		"fov": 62.0,
		# (pass 741) with the lamps off the room still read at 0.41: the
		# set's ambient (0.50) was doing the lighting. Half of it, cooler.
		"env": {"ambient_color": Color(0.52, 0.58, 0.74, 1), "ambient_energy": 0.24},
		"suppress_input": true,
	},
	"bianca_kitchen_morning_ch17": {
		# (pass 574) Friday's four-thirty table with Eileen (ch17 n0-85): her French press, the coffee cake, the tote, the peach jar
		"scene": "res://scenes/locales/bianca_kitchen_morning.tscn",
		"requires_glb": "res://assets/3d/locales/bianca_kitchen_morning.glb",
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the sideboard by the east window, looking SW over Mike's chair and the table to the back door's robe and the dark family room.
		"camera_origin": Vector3(3.90, 1.60, -6.00),
		"camera_rotation": Vector3(-0.106, 2.495, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"bianca_kitchen_day": {
		"scene": "res://scenes/locales/bianca_kitchen_morning.tscn",
		"requires_glb": "res://assets/3d/locales/bianca_kitchen_morning.glb",
		# The Miller kitchen on Meadowlark Circle built big (2026-10-07): a
		# 9 x 7 m open kitchen, family room and front hall (_props/miller_kitchen.py).
		# From the sideboard by the east window, looking SW over Mike's chair and the table to the back door's robe and the dark family room.
		# (2026-10-11, pass 61) THE SAME PLACE at the other hour: ch23 Sunday (the afternoon at Bianca's table, Sammy's cereal) on the
		# four-thirty rig (key 0.22, the pendants off).
		# The authored rig is suffixed to bianca_kitchen_morning; this twin has its own lights and env.
		"camera_origin": Vector3(3.90, 1.60, -6.00),
		"camera_rotation": Vector3(-0.106, 2.495, 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.82, 0.82, 0.80, 1), "ambient_energy": 0.90, "fog_color": Color(0.80, 0.82, 0.80, 1)},
		"suppress_input": true,
	},
	"hospital_room": {
		"scene": "res://scenes/locales/hospital_room.tscn",
		"requires_glb": "res://assets/3d/locales/hospital_room.glb",
		# Hospital room 5×5 (godot x∈[-2.5,2.5], z∈[0,-5], ceil 2.8).
		# Adjustable bed centre-N (godot -0.2,-2.6, incline toward the N
		# window), vitals monitor at the bed's right (godot 1.1,-3.5), IV
		# stand at its left (godot -1.4,-3.4), visitor armchair south of the
		# bed (godot -1.7,-1.6), N window glow. Camera on the visitor side
		# (SW) looking NE at the bed + vitals monitor — clinical framing.
		"camera_origin": Vector3(-1.8, 1.55, -0.8),
		"camera_rotation": Vector3(-0.05, deg_to_rad(-44.0), 0.0),
		"fov": 58.0,
		"suppress_input": true,
	},
	"hospital_room_night": {
		# (pass 612) vol6 ch7 n94, past midnight: 'Linda Caldwell sleeps the patient sleep' — the room lights off, the monitor and the corridor through the door, a night sky in the window
		"scene": "res://scenes/locales/hospital_room.tscn",
		"strip": ["Key", "Fill", "Back", "Practical_Overhead_S", "Practical_Overhead_N"],
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.12, 0.12, 0.17, 1),
			"ground_horizon": Color(0.08, 0.08, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.32, 0.38, 0.44, 1), "ambient_energy": 0.38, "fog_color": Color(0.10, 0.11, 0.14, 1)},
		"requires_glb": "res://assets/3d/locales/hospital_room.glb",
		# Hospital room 5×5 (godot x∈[-2.5,2.5], z∈[0,-5], ceil 2.8).
		# Adjustable bed centre-N (godot -0.2,-2.6, incline toward the N
		# window), vitals monitor at the bed's right (godot 1.1,-3.5), IV
		# stand at its left (godot -1.4,-3.4), visitor armchair south of the
		# bed (godot -1.7,-1.6), N window glow. Camera on the visitor side
		# (SW) looking NE at the bed + vitals monitor — clinical framing.
		"camera_origin": Vector3(-1.8, 1.55, -0.8),
		"camera_rotation": Vector3(-0.05, deg_to_rad(-44.0), 0.0),
		"fov": 58.0,
		"suppress_input": true,
	},
	"hospital_waiting": {
		"scene": "res://scenes/locales/hospital_room.tscn",
		"requires_glb": "res://assets/3d/locales/hospital_room.glb",
		# (2026-10-08) vol6_ch7's WAITING ROOM is its own room now, next door
		# to Room 318 (godot x -10.6..-2.7, z 0..-5): beam seating on the
		# back wall where Maya sits with the coffee she has not drunk, the
		# rows back to back, the vending machines on the east wall. From
		# inside the double doors, north-west across the rows to her chair.
		"camera_origin": Vector3(-5.3, 1.6, -0.8),
		"camera_rotation": Vector3(-0.1570, 0.6573, 0.0),
		"fov": 60.0,
		# (pass 739) ch7 is "Saturday — 23:48" to past midnight and the
		# waiting room's windows showed a blue noon: the night sky of
		# hospital_room_night; the fluorescents stay on
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.12, 0.12, 0.17, 1),
			"ground_horizon": Color(0.08, 0.08, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.62, 0.70, 0.74, 1), "ambient_energy": 0.50, "fog_color": Color(0.10, 0.11, 0.14, 1)},
		"suppress_input": true,
	},
	"safehouse_bedroom": {
		"scene": "res://scenes/locales/safehouse_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/safehouse_bedroom.glb",
		# The safehouse's back bedroom (draft 3, 2026-10-10: a sickroom in
		# Linda Caldwell's old frame house, not a spy's hideout). 5.2 x 4.8
		# (godot x in [-2.6,2.6], z in [0,-4.8], ceil 2.7). Camera by the
		# dresser inside the door, looking NW at the bed, the IV pole, the
		# bedside table and chair, the porch window.
		"camera_origin": Vector3(2.0, 1.62, -0.55),
		"camera_rotation": Vector3(-0.139, 0.957, 0.0),
		"fov": 60.0,
		# (pass 61) the set's sky is authored at night but ch6 Yes (afternoon), ch7 Family Only
		# (day_bright) and ch9 Hi, Sam (afternoon) are its only cuts: a day sky by env.
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.82, 0.82, 0.80, 1), "ambient_energy": 0.80, "fog_color": Color(0.80, 0.82, 0.80, 1)},
		"suppress_input": true,
	},
	"safehouse_bedroom_night": {
		# (pass 605) vol6 ch7 n107: 'Diego and his mother, at the safehouse, both asleep in the same bed' — night: no sun, the lamps off, the hall bulb through the door
		"scene": "res://scenes/locales/safehouse_bedroom.tscn",
		"strip": ["Sun_Key", "Sky_Fill", "Fan_Globe_Practical", "Bedside_Lamp_Bulb_Practical", "Kitchen_Fill"],
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.12, 0.12, 0.17, 1),
			"ground_horizon": Color(0.08, 0.08, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.30, 0.34, 0.46, 1), "ambient_energy": 0.34, "fog_color": Color(0.10, 0.10, 0.14, 1)},
		"requires_glb": "res://assets/3d/locales/safehouse_bedroom.glb",
		# The safehouse's back bedroom (draft 3, 2026-10-10: a sickroom in
		# Linda Caldwell's old frame house, not a spy's hideout). 5.2 x 4.8
		# (godot x in [-2.6,2.6], z in [0,-4.8], ceil 2.7). Camera by the
		# dresser inside the door, looking NW at the bed, the IV pole, the
		# bedside table and chair, the porch window.
		"camera_origin": Vector3(2.0, 1.62, -0.55),
		"camera_rotation": Vector3(-0.139, 0.957, 0.0),
		"fov": 60.0,
		# (pass 61) the set's sky is authored at night but ch6 Yes (afternoon), ch7 Family Only
		# (day_bright) and ch9 Hi, Sam (afternoon) are its only cuts: a day sky by env.
		"suppress_input": true,
	},
	"safehouse_porch": {
		"scene": "res://scenes/locales/safehouse_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/safehouse_bedroom.glb",
		# (pass 66, 2026-10-11) ch7 Family Only: "Outside, on the porch, Diego's
		# grandmother ... is on the phone" — the back porch beyond the bedroom's N
		# window (blender y 4.8..7.2, godot z -4.8..-7.2), the glider she phones
		# from at x 1.55. Camera in the yard past the rail, looking at the glider
		# with the house behind it. Markers suffixed __safehouse_porch.
		"camera_origin": Vector3(1.30, 1.50, -8.70),
		"camera_rotation": Vector3(-0.170, -3.056, 0.0),
		"fov": 58.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.82, 0.82, 0.80, 1), "ambient_energy": 0.80, "fog_color": Color(0.80, 0.82, 0.80, 1)},
		"suppress_input": true,
	},
	"safehouse_porch_dusk": {
		# (pass 744) vol6 ch6 n13, Friday evening: 'Claire is on the back porch, on the phone with her editor'. The porch view's sky is the ch7 afternoon's; a dusk sky and a lower ambient.
		"scene": "res://scenes/locales/safehouse_bedroom.tscn",
		"requires_glb": "res://assets/3d/locales/safehouse_bedroom.glb",
		# (pass 66, 2026-10-11) ch7 Family Only: "Outside, on the porch, Diego's
		# grandmother ... is on the phone" — the back porch beyond the bedroom's N
		# window (blender y 4.8..7.2, godot z -4.8..-7.2), the glider she phones
		# from at x 1.55. Camera in the yard past the rail, looking at the glider
		# with the house behind it. Markers suffixed __safehouse_porch.
		"camera_origin": Vector3(1.30, 1.50, -8.70),
		"camera_rotation": Vector3(-0.170, -3.056, 0.0),
		"fov": 58.0,
		"env": {"sky_top": Color(0.22, 0.24, 0.42, 1), "sky_horizon": Color(0.90, 0.60, 0.40, 1),
			"ground_horizon": Color(0.30, 0.26, 0.24, 1), "ground_bottom": Color(0.10, 0.10, 0.10, 1),
			"ambient_color": Color(0.70, 0.60, 0.56, 1), "ambient_energy": 0.46, "fog_color": Color(0.56, 0.46, 0.42, 1)},
		"suppress_input": true,
	},
	"el_rancho_drive_thru": {
		"scene": "res://scenes/locales/el_rancho_taqueria.tscn",
		"requires_glb": "res://assets/3d/locales/el_rancho_taqueria.glb",
		# vol6 ch16 (2026-10-10): outside the taqueria at 4 AM — the yellow
		# building, TAQUERIA EL RANCHO in red over the front, the faded
		# steer's head on the W side, BT's Altima "in the spot under the
		# steer's head" (the segment played on the dining room). Camera in
		# the side lot by the pole light, looking at the car and the wall.
		# (pass 593) it is "four-oh-six AM": a night sky, the lot under its sodium pole
		"env": {"sky_top": Color(0.03, 0.04, 0.08, 1), "sky_horizon": Color(0.10, 0.09, 0.11, 1),
			"ground_horizon": Color(0.06, 0.06, 0.07, 1), "ground_bottom": Color(0.02, 0.02, 0.03, 1),
			"ambient_color": Color(0.36, 0.38, 0.50, 1), "ambient_energy": 0.34, "fog_color": Color(0.08, 0.07, 0.07, 1)},
		"camera_origin": Vector3(-13.50, 1.65, -0.20),   # (2026-10-21: the W wall moved 1.5 m west with the 10 x 9 dining room)
		"camera_rotation": Vector3(-0.023, -1.212, 0.0),
		"fov": 58.0,
		"suppress_input": true,
	},
	"el_rancho_taqueria": {
		"scene": "res://scenes/locales/el_rancho_taqueria.tscn",
		"requires_glb": "res://assets/3d/locales/el_rancho_taqueria.glb",
		# Taquería, draft 3 (2026-10-21): 10×9 (godot x∈[-5,5], z∈[0,-9],
		# ceil 2.8). The long booth across the back wall with its facing
		# bench, the two six-tops in the SW corner, two-tops on the E wall
		# under the magenta neon, the register + chip warmer back right under
		# the menu board, the drive-thru window behind it, the salsa station
		# by the door. Camera SW just inside the door looking NE across the
		# room: the six-tops near left, the booth at the back, the register.
		# (pass 593) ch22_vinton sits here "at ten forty-two PM": night in the cut windows, the room on its own lamps
		"env": {"sky_top": Color(0.03, 0.04, 0.08, 1), "sky_horizon": Color(0.10, 0.09, 0.11, 1),
			"ground_horizon": Color(0.06, 0.06, 0.07, 1), "ground_bottom": Color(0.02, 0.02, 0.03, 1),
			"ambient_color": Color(0.96, 0.84, 0.62, 1), "ambient_energy": 0.72},
		"camera_origin": Vector3(-4.4, 1.9, -0.6),
		"camera_rotation": Vector3(-0.07, deg_to_rad(-44.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	# ── VOL 7 — Cape Perpetua, the unmarked overlook (re-homed off
	# cabin_road 2026-09-01; vol7_ch12_morning) ───────────────────────
	"smolvud_docks_evening": {
		"scene": "res://scenes/locales/smolvud_jetty.tscn",
		"requires_glb": "res://assets/3d/locales/smolvud_jetty.glb",
		# (2026-10-23, pass 159) vol 2's "The pier" / "The docks" (ch10 Frank, Salmon) and the crab
		# derby: "We rocked back and forth on a bench, sitting and watching the rest of the boats come
		# in for the evening, hearing the bells and whistles and moans of the harbor ... We sat and
		# watched the sun go down." From the shore path's bench, west over the channel to the harbor's
		# floats and boats, one boat coming in, the sun low over the sea. The fog jetty stays vol 7's.
		# On the harbor float itself ("cleaning the deck of my daddy's boat"), from its root by the
		# bench and the crab pots, north along it: the boats either side, the one coming in ahead.
		# (2026-10-30) turned NE: due N along the float the moored boats sat
		# 56° off to the right, out of frame (pilings and crab pots only).
		"camera_origin": Vector3(-48.9, 1.70, -4.6),
		"camera_rotation": Vector3(-0.04, -0.42, 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.26, 0.30, 0.52, 1), "sky_horizon": Color(0.98, 0.66, 0.40, 1), "ground_horizon": Color(0.30, 0.28, 0.30, 1), "ground_bottom": Color(0.12, 0.12, 0.14, 1), "ambient_color": Color(0.70, 0.60, 0.62, 1), "ambient_energy": 0.60, "fog_color": Color(0.82, 0.60, 0.46, 1), "fog_sky": 0.15},
		# (2026-10-27) Small Wood in 1997 (Smolvud is its 2050s, Andy): the Frog's things are vol 7's
		# (2026-11-02) and the Minstral's Green is vol 5's (~2019: "a rusted steamship that had
		# been relocated from Louisiana"): not in the 1997 harbor
		"strip": ["Frog_", "Wreck_"],
		"suppress_input": true,
	},
	"smolvud_jetty": {
		"scene": "res://scenes/locales/smolvud_jetty.tscn",
		"requires_glb": "res://assets/3d/locales/smolvud_jetty.glb",
		# (2026-10-10) vol7 Frequency Interlude II, "[ AT A JETTY, SMOLVUD,
		# OREGON — fog ]": the rubble-mound jetty at the river mouth (godot
		# z 0..-86, crest at y 3.1), the Frog's flat rock a third of the way
		# out on the channel side with his bucket, rod and tin, the green
		# navigation light at the tip in the fog. From the crest ten metres
		# short of his place, out along the jetty past him into the fog.
		"camera_origin": Vector3(0.70, 4.72, -24.00),
		"camera_rotation": Vector3(-0.060, 0.095, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"cape_perpetua_overlook": {
		"scene": "res://scenes/locales/cape_perpetua_overlook.tscn",
		"requires_glb": "res://assets/3d/locales/cape_perpetua_overlook.glb",
		# The platform (blender -4,12; earthen disc r1.55), the rail on
		# its seaward edge (x -5.35), the bench at the inner edge (x
		# -2.85), the hexagon on the earth at (-4.75,12.15), the fog bank
		# west below the bluff. Camera at the spur trail's last bend
		# (blender -1.5, 9.5) looking north-west: bench near-right, rail
		# + crow mid, the fog in the trees beyond.
		"camera_origin": Vector3(-1.5, 1.65, -9.5),
		"camera_rotation": Vector3(-0.06, 0.785, 0.0),
		"fov": 58.0,
		"suppress_input": true,
		"far": 550.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"cape_perpetua_overlook_lifted": {
		# (pass 688) the fog lifted: 'The fog lifted enough that the row of sea-stacks two hundred yards out from the headland began to show' (vol7 ch12_morning n131, and n144-160 after the figure is gone — 'The sea-stack was the sea-stack'). Before n131 the stacks are in the fog (the base view has none)
		"scene": "res://scenes/locales/cape_perpetua_overlook.tscn",
		"requires_glb": "res://assets/3d/locales/cape_perpetua_overlook.glb",
		# The platform (blender -4,12; earthen disc r1.55), the rail on
		# its seaward edge (x -5.35), the bench at the inner edge (x
		# -2.85), the hexagon on the earth at (-4.75,12.15), the fog bank
		# west below the bluff. Camera at the spur trail's last bend
		# (blender -1.5, 9.5) looking north-west: bench near-right, rail
		# + crow mid, the fog in the trees beyond.
		"camera_origin": Vector3(-1.5, 1.65, -9.5),
		"camera_rotation": Vector3(-0.06, 0.785, 0.0),
		"fov": 58.0,
		"suppress_input": true,
		"far": 550.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"cape_perpetua_overlook_figure": {
		# (pass 676) the figure in the yellow slicker on the second sea-stack (vol7 ch12_morning n132-143): the fog lifts, she is there; at n144 the fog closes and the view returns to cape_perpetua_overlook
		"scene": "res://scenes/locales/cape_perpetua_overlook.tscn",
		"requires_glb": "res://assets/3d/locales/cape_perpetua_overlook.glb",
		# The platform (blender -4,12; earthen disc r1.55), the rail on
		# its seaward edge (x -5.35), the bench at the inner edge (x
		# -2.85), the hexagon on the earth at (-4.75,12.15), the fog bank
		# west below the bluff. Camera at the spur trail's last bend
		# (blender -1.5, 9.5) looking north-west: bench near-right, rail
		# + crow mid, the fog in the trees beyond.
		"camera_origin": Vector3(-1.5, 1.65, -9.5),
		"camera_rotation": Vector3(-0.06, 0.785, 0.0),
		"fov": 58.0,
		"suppress_input": true,
		"far": 550.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"cape_perpetua_trail": {
		# (pass 400) the overlook without ch12's morning: no canvas bag on the
		# bench, no hexagon at his feet, no boot prints (tagged __cape_perpetua_overlook).
		# vol 7 Interlude II, "Cape Perpetua trail, 6:42 AM, fog bank approaching".
		"scene": "res://scenes/locales/cape_perpetua_overlook.tscn",
		"requires_glb": "res://assets/3d/locales/cape_perpetua_overlook.glb",
		# The platform (blender -4,12; earthen disc r1.55), the rail on
		# its seaward edge (x -5.35), the bench at the inner edge (x
		# -2.85), the hexagon on the earth at (-4.75,12.15), the fog bank
		# west below the bluff. Camera at the spur trail's last bend
		# (blender -1.5, 9.5) looking north-west: bench near-right, rail
		# + crow mid, the fog in the trees beyond.
		"camera_origin": Vector3(-1.5, 1.65, -9.5),
		"camera_rotation": Vector3(-0.06, 0.785, 0.0),
		"fov": 58.0,
		"suppress_input": true,
		"far": 550.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# ── VOL 7 — Main Street, Smolvud (re-homed off cabin_road
	# 2026-09-01): the sidewalk in front of Board Lords, the sanderling
	# mural + patch on the laundromat wall across Main ────────────────
	"main_street": {
		"scene": "res://scenes/locales/board_lords_interior.tscn",
		"requires_glb": "res://assets/3d/locales/board_lords_interior.glb",
		# board_lords_interior's street: near sidewalk blender y -0.2..-2.0,
		# Main to -8.65, far sidewalk, Across_Facade at y -9.05 with the
		# mural at (-2.75, -8.9). Camera on the near sidewalk (blender
		# -1.0, -1.2) looking across the street at the mural, Board Lords'
		# awning just out of frame above-left.
		"camera_origin": Vector3(-1.0, 1.60, 1.2),
		"camera_rotation": Vector3(0.03, 2.918, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"main_street_predawn": {
		# (pass 735) vol 7 ch15 n72-74: Main at 5:46 on a late-August Saturday, 'the kind of quiet that came before the bakery was open ... the Charging Station was the only light on Main other than the streetlight'. The day rig stripped; a pre-dawn sky; the streetlamp carries the street.
		"scene": "res://scenes/locales/board_lords_interior.tscn",
		"requires_glb": "res://assets/3d/locales/board_lords_interior.glb",
		# board_lords_interior's street: near sidewalk blender y -0.2..-2.0,
		# Main to -8.65, far sidewalk, Across_Facade at y -9.05 with the
		# mural at (-2.75, -8.9). Camera on the near sidewalk (blender
		# -1.0, -1.2) looking across the street at the mural, Board Lords'
		# awning just out of frame above-left.
		"camera_origin": Vector3(-1.0, 1.60, 1.2),
		"camera_rotation": Vector3(0.03, 2.918, 0.0),
		"fov": 62.0,
		# the shop's day leaves: its three directionals, the daylight through
		# its glass and its own lamps (it is shut); the tscn's Sky_Predawn
		# and the streetlamp stay. (Prefixes: no part of this set begins
		# with Key, Fill or Back; check before naming one so.)
		"strip": ["Key", "Fill", "Back", "Win_S_Daylight", "Front_Door_Daylight", "Practical_Overhead",
			"Fluor_0_Tube_Practical", "Fluor_1_Tube_Practical", "Bench_Light_Tube_Practical", "Work_Lamp_Head_Practical"],
		"env": {"sky_top": Color(0.07, 0.09, 0.17, 1), "sky_horizon": Color(0.26, 0.29, 0.40, 1),
			"ground_horizon": Color(0.10, 0.11, 0.14, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.44, 0.50, 0.68, 1), "ambient_energy": 0.46, "fog_color": Color(0.18, 0.21, 0.30, 1)},
		"suppress_input": true,
	},
	"main_street_late": {
		# (pass 407) Main Street in ch16: the bird gone, the brick bare where the patch was.
		"scene": "res://scenes/locales/board_lords_interior.tscn",
		"requires_glb": "res://assets/3d/locales/board_lords_interior.glb",
		# board_lords_interior's street: near sidewalk blender y -0.2..-2.0,
		# Main to -8.65, far sidewalk, Across_Facade at y -9.05 with the
		# mural at (-2.75, -8.9). Camera on the near sidewalk (blender
		# -1.0, -1.2) looking across the street at the mural, Board Lords'
		# awning just out of frame above-left.
		"camera_origin": Vector3(-1.0, 1.60, 1.2),
		"camera_rotation": Vector3(0.03, 2.918, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"main_street_early": {
		# (pass 407) Main Street in ch2-ch6: the patch "about three feet square", the bird's head,
		# tail and feet intact.
		"scene": "res://scenes/locales/board_lords_interior.tscn",
		"requires_glb": "res://assets/3d/locales/board_lords_interior.glb",
		# board_lords_interior's street: near sidewalk blender y -0.2..-2.0,
		# Main to -8.65, far sidewalk, Across_Facade at y -9.05 with the
		# mural at (-2.75, -8.9). Camera on the near sidewalk (blender
		# -1.0, -1.2) looking across the street at the mural, Board Lords'
		# awning just out of frame above-left.
		"camera_origin": Vector3(-1.0, 1.60, 1.2),
		"camera_rotation": Vector3(0.03, 2.918, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	# ── VOL 6 — Meadowlark Circle, Harmony Creek Estates (re-homed off
	# louisiana_road 2026-09-01): the prelude's 6:12 sprinklers and the
	# closing night's porch lights ────────────────────────────────────
	"gallatin_water_tower": {
		"scene": "res://scenes/locales/gallatin_water_tower.tscn",
		"requires_glb": "res://assets/3d/locales/gallatin_water_tower.glb",
		# (2026-10-10) vol6 Prelude, "The Water Tower", 6:19 AM: the south end
		# of Gallatin Avenue (godot z 14 back to the fence at z 40), the
		# NexCorp lot behind its green privacy screen, the machines over it,
		# the 62 ft tower with HARMONY CREEK in blue block letters, the white
		# van beside the fence. From the road 18 m short of the fence, south
		# down Gallatin to it, the tower over it.
		"camera_origin": Vector3(1.50, 1.65, 22.00),
		"camera_rotation": Vector3(0.145, 3.117, 0.0),
		"fov": 56.0,
		"suppress_input": true,
	},
	"meadowlark_circle": {
		"scene": "res://scenes/locales/meadowlark_circle.tscn",
		"requires_glb": "res://assets/3d/locales/meadowlark_circle.glb",
		# The street runs E-W along blender y=0 from x=-80 to the bulb at
		# x=46; lots 1402..1428 on the north side, 18 m apart (houses at
		# y 19.5, 2026-11-08: Texas lawns), the Miller house at x=34 with
		# the cracked head at (25.9, 5.5). Dawn:
		# camera in the street at the west end (blender -22, -1.5) looking
		# EAST down the block — sprinkler fans lot by lot, the bulb and
		# the Geller house closing the view, the water tower off right.
		"camera_origin": Vector3(-22.0, 1.6, 1.5),
		"camera_rotation": Vector3(-0.02, -1.5708, 0.0),
		"fov": 60.0,
		"wide": "expand",          # the street runs past a 21:9 frame on both sides
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"meadowlark_circle_day": {
		# MID-MORNING (vol 6 ch17 n76-80, pass 451): the cul-de-sac by day for the Friday montage — 'Linda, at her own porch, is watching the morning do its morning thing.' The dawn view's street under a day sky and a high sun (Sun_Day); the cars that are home at dawn are out.
		"scene": "res://scenes/locales/meadowlark_circle.tscn",
		# (2026-12-18) "The sprinklers have finished their cycle." (ch17_porch, before these lines)
		"strip": ["SprinklerFX"],
		"requires_glb": "res://assets/3d/locales/meadowlark_circle.glb",
		# The street runs E-W along blender y=0 from x=-80 to the bulb at
		# x=46; lots 1402..1428 on the north side, 18 m apart (houses at
		# y 19.5, 2026-11-08: Texas lawns), the Miller house at x=34 with
		# the cracked head at (25.9, 5.5). Dawn:
		# camera in the street at the west end (blender -22, -1.5) looking
		# EAST down the block — sprinkler fans lot by lot, the bulb and
		# the Geller house closing the view, the water tower off right.
		"camera_origin": Vector3(-22.0, 1.6, 1.5),
		"camera_rotation": Vector3(-0.02, -1.5708, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.58, 0.84, 1), "sky_horizon": Color(0.88, 0.86, 0.78, 1),
			"ground_horizon": Color(0.62, 0.60, 0.52, 1), "ground_bottom": Color(0.30, 0.30, 0.26, 1),
			"ambient_color": Color(0.86, 0.86, 0.82, 1), "ambient_energy": 0.95, "fog_color": Color(0.82, 0.80, 0.74, 1)},
		"wide": "expand",          # the street runs past a 21:9 frame on both sides
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# (2026-11-09) THE SAME FRAME IN CHAPTER 4's STORM. The street's cars
	# belong to views now (the builder's VIEW_GROUPS): the prelude's Sunday
	# dawn has every car in its driveway and no vigil; the storm has the cars
	# at home AND the white sedan its `insert sedan` frames.
	"meadowlark_circle_storm": {
		"scene": "res://scenes/locales/meadowlark_circle.tscn",
		"requires_glb": "res://assets/3d/locales/meadowlark_circle.glb",
		"camera_origin": Vector3(-22.0, 1.6, 1.5),
		"camera_rotation": Vector3(-0.02, -1.5708, 0.0),
		"fov": 60.0,
		"wide": "expand",          # the street runs past a 21:9 frame on both sides
		# (pass 653) ch4 "Static on the Line": "The thunderstorm arrives early ... At six-oh-four the
		# first thunder rolls across the subdivision ... the rain comes down" (n5-9). The view had no
		# weather and rendered the street's clear pink dusk: the sun stripped, a storm-dusk sky
		# (miller_kitchen_ch4's, pass 607), the porch lights and the lit windows carrying the street.
		# (2026-12-18, found on the SFX bus by the auto-play trace's --levels) the sprinklers ran here,
		# jets and chug, under "The sprinklers, on their schedule, do not run. Wednesdays are off days"
		# (n10): the effect node goes; the heads stay in the lawns.
		"strip": ["Sun", "SprinklerFX"],
		"env": {"sky_top": Color(0.09, 0.11, 0.16, 1), "sky_horizon": Color(0.20, 0.22, 0.27, 1),
			"ground_horizon": Color(0.10, 0.11, 0.12, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1),
			"ambient_color": Color(0.36, 0.38, 0.46, 1), "ambient_energy": 0.32, "fog_color": Color(0.16, 0.17, 0.20, 1)},
		"suppress_input": true,
		"far": 650.0,
	},
	"meadowlark_circle_night": {
		"scene": "res://scenes/locales/meadowlark_circle.tscn",
		# (2026-12-18) and no sprinklers at midnight: the cycle is 6:12 to 6:28 in the morning (ch0, ch11)
		"strip": ["Patrol_", "SprinklerFX"],   # (pass 619) the Chief's car is at this curb in ch5_miller_drive only (meadowlark_circle_henderson_chief)
		"requires_glb": "res://assets/3d/locales/meadowlark_circle.glb",
		# Midnight in mid-August, from the bulb (blender 48, 4) looking
		# WEST back down the block: porch lights, the lit Marin kitchen
		# window south, the white sedan at the curb near-left, streetlamps
		# receding. Scenes carry [mood:night]; the practicals do the rest.
		"camera_origin": Vector3(48.0, 1.6, -4.0),
		"camera_rotation": Vector3(-0.02, 1.5708, 0.0),
		"fov": 62.0,
		# (pass 62) the circle at night, on the day sky added to the set
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# ── VOL 6 — the cab (re-homed off louisiana_road 2026-09-03): every
	# parked-car conversation — Ben's truck (ch5), the El Rancho lay-by
	# (ch16), the Civic (ch19/20/22), Miriam's car (vol5 ch18), Miller's
	# truck on the highway (ch8). One crew cab stands for all of them.
	"miriam_subaru": {
		"scene": "res://scenes/locales/miriam_subaru.tscn",
		"requires_glb": "res://assets/3d/locales/miriam_subaru.glb",
		# vol 5's car (2026-10-04): Miriam's dark-green 2009 Subaru wagon
		# on a two-lane road through cane fields at dawn. The camera is
		# Natalie in the back seat, left of centre, looking through the
		# gap between the front seats over the dash at the road; Nicola's
		# window (and the sun) on the right. The Moon and Judgement
		# borrowed vol 6's parked pickup (vehicle_cab) until now.
		# (2026-10-29) the eye moved right to the gap between the front
		# seats: the two seat backs had filled the frame and the road was
		# a sliver behind the left headrest.
		"camera_origin": Vector3(-0.05, 1.42, 0.72),
		"camera_rotation": Vector3(-0.12, -0.04, 0.0),
		"fov": 62.0,
		"suppress_input": true,
		"far": 850.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"miriam_subaru_night": {
		"scene": "res://scenes/locales/miriam_subaru.tscn",
		"requires_glb": "res://assets/3d/locales/miriam_subaru.glb",
		# vol 5's car (2026-10-04): Miriam's dark-green 2009 Subaru wagon
		# on a two-lane road through cane fields at dawn. The camera is
		# Natalie in the back seat, left of centre, looking through the
		# gap between the front seats over the dash at the road; Nicola's
		# window (and the sun) on the right. The Moon and Judgement
		# borrowed vol 6's parked pickup (vehicle_cab) until now.
		# (2026-10-11, pass 70) THE SAME PLACE at the other hour: ch20 Judgement's chorus (mood:night) in the Subaru on the night road,
		# on the dawn rig.
		# The authored rig is suffixed to miriam_subaru; this twin has its own lights and env.
		# (2026-10-29) the eye moved right to the gap between the front
		# seats: the two seat backs had filled the frame and the road was
		# a sliver behind the left headrest.
		"camera_origin": Vector3(-0.05, 1.42, 0.72),
		"camera_rotation": Vector3(-0.12, -0.04, 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
		"far": 850.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"vehicle_cab": {
		"scene": "res://scenes/locales/vehicle_cab.tscn",
		"requires_glb": "res://assets/3d/locales/vehicle_cab.glb",
		# Truck at the origin facing blender +Y; camera at the center
		# console between the front buckets, eye 1.28 under a 1.72
		# roof, looking forward over the dash through the windshield
		# at the two-lane road and the scrub beyond. Wide lens: a cab
		# is a small room.
		"camera_origin": Vector3(0.0, 1.28, -0.10),
		"camera_rotation": Vector3(-0.14, 0.0, 0.0),
		"fov": 72.0,
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"vehicle_cab_miller": {
		# (pass 613) vol6 ch8, Miller's truck at dawn: 'She is in the passenger seat with a thermos of coffee her mother had made at five and a denim jacket on her lap' (n10)
		"scene": "res://scenes/locales/vehicle_cab.tscn",
		"requires_glb": "res://assets/3d/locales/vehicle_cab.glb",
		# Truck at the origin facing blender +Y; camera at the center
		# console between the front buckets, eye 1.28 under a 1.72
		# roof, looking forward over the dash through the windshield
		# at the two-lane road and the scrub beyond. Wide lens: a cab
		# is a small room.
		"camera_origin": Vector3(0.0, 1.28, -0.10),
		"camera_rotation": Vector3(-0.14, 0.0, 0.0),
		"fov": 72.0,
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"vehicle_cab_miller_worn": {
		# (pass 613) ch8 n26 on: 'She unfolds the jacket. She puts it on.' — the jacket is off the seat
		# (pass 613) vol6 ch8, Miller's truck at dawn: 'She is in the passenger seat with a thermos of coffee her mother had made at five and a denim jacket on her lap' (n10)
		"scene": "res://scenes/locales/vehicle_cab.tscn",
		"requires_glb": "res://assets/3d/locales/vehicle_cab.glb",
		# Truck at the origin facing blender +Y; camera at the center
		# console between the front buckets, eye 1.28 under a 1.72
		# roof, looking forward over the dash through the windshield
		# at the two-lane road and the scrub beyond. Wide lens: a cab
		# is a small room.
		"camera_origin": Vector3(0.0, 1.28, -0.10),
		"camera_rotation": Vector3(-0.14, 0.0, 0.0),
		"fov": 72.0,
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"vehicle_cab_night": {
		"scene": "res://scenes/locales/vehicle_cab.tscn",
		"requires_glb": "res://assets/3d/locales/vehicle_cab.glb",
		# Truck at the origin facing blender +Y; camera at the center
		# console between the front buckets, eye 1.28 under a 1.72
		# roof, looking forward over the dash through the windshield
		# at the two-lane road and the scrub beyond. Wide lens: a cab
		# is a small room.
		# (2026-10-11) THE SAME SEAT AT NIGHT: ch5 1776 kHz (Maya "in the dark of the passenger seat"), ch7 (Ben in the truck
		# after the Hendersons' steps, the text about Sam's grandmother), ch20 (Jesse
		# in the Civic in the Foxhole lot at ten-fifteen). The sun and sky fill are
		# suffixed per day preset; this one brings a moon, the lot light /
		# streetlight, and a night sky. The dash practicals serve both.
		"camera_origin": Vector3(0.0, 1.28, -0.10),
		"camera_rotation": Vector3(-0.14, 0.0, 0.0),
		"fov": 72.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.11, 1), "sky_horizon": Color(0.16, 0.15, 0.20, 1),
			"ground_horizon": Color(0.08, 0.08, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.34, 0.36, 0.46, 1), "ambient_energy": 0.32, "fog_color": Color(0.10, 0.10, 0.14, 1)},
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"vehicle_cab_side": {
		"scene": "res://scenes/locales/vehicle_cab.tscn",
		"requires_glb": "res://assets/3d/locales/vehicle_cab.glb",
		# Claire's vantage: outside, at the east end of the gravel
		# turnout, looking west-north-west past the picnic table at the
		# pickup with the white sedan parked beyond it and the road
		# running off behind (ch4_storm, ch6_interstate).
		"camera_origin": Vector3(9.0, 1.6, 5.5),
		"camera_rotation": Vector3(-0.04, 1.022, 0.0),
		"fov": 55.0,
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"vehicle_cab_side_storm": {
		# (pass 732) vol 6 ch4_storm n15-34: the reporters' sedan at 06:07 in the thunderstorm ('The thunderstorm arrives early ... the rain comes down'). The turnout played in its bright day: the sun stripped, the storm sky of meadowlark_circle_storm.
		"scene": "res://scenes/locales/vehicle_cab.tscn",
		"requires_glb": "res://assets/3d/locales/vehicle_cab.glb",
		# Claire's vantage: outside, at the east end of the gravel
		# turnout, looking west-north-west past the picnic table at the
		# pickup with the white sedan parked beyond it and the road
		# running off behind (ch4_storm, ch6_interstate).
		"camera_origin": Vector3(9.0, 1.6, 5.5),
		"camera_rotation": Vector3(-0.04, 1.022, 0.0),
		"fov": 55.0,
		# the sun goes; the sky fill stays at a third (see the tscn) under a storm-dusk sky
		"strip": ["Sun"],
		"env": {"sky_top": Color(0.09, 0.11, 0.16, 1), "sky_horizon": Color(0.20, 0.22, 0.27, 1),
			"ground_horizon": Color(0.10, 0.11, 0.12, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1),
			"ambient_color": Color(0.36, 0.38, 0.46, 1), "ambient_energy": 0.42, "fog_color": Color(0.16, 0.17, 0.20, 1)},
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# ── VOL 6 — Lake Palestine, the north boat ramp (re-homed off
	# louisiana_road 2026-09-03): ch8's accounting on the dock.
	"lake_palestine": {
		"scene": "res://scenes/locales/lake_palestine.tscn",
		"requires_glb": "res://assets/3d/locales/lake_palestine.glb",
		# Shore line at blender y=0, lake south. Camera on the shore
		# gravel beside the dock's near end (blender 1.6, 2.2), eye
		# 1.55, looking SOUTH straight down the sixteen meters of
		# planks to the cleat and the far shore, the truck behind
		# the camera in the lot, the eastern-shore pines off left.
		"camera_origin": Vector3(1.6, 1.55, -2.2),
		"camera_rotation": Vector3(-0.0525, 3.053, 0.0),
		"fov": 58.0,
		"suppress_input": true,
		"far": 900.0,   # (2026-11-01) the far shore and the treelines behind it, 160-850 m
	},
	# ── VOL 7 — Estuary 7, the planner's-view (re-homed off cabin_road
	# 2026-09-03): the epilogue's gallery and submission. The stick's
	# opening configuration built as a tabletop DIORAMA in a dark room.
	"estuary_7_template": {
		"scene": "res://scenes/locales/estuary_7_template.tscn",
		"requires_glb": "res://assets/3d/locales/estuary_7_template.glb",
		# Table 14x9.6 at the origin: sea west, cedars + river east,
		# flats north, bluff + ridge south, the palettes docked off the
		# east edge. Camera high over the south-west corner (blender
		# -7, -7, 6.5) looking down at the mouth of the river.
		"camera_origin": Vector3(-7.0, 6.5, 7.0),
		"camera_rotation": Vector3(-0.536, -0.820, 0.0),
		"fov": 50.0,
		"suppress_input": true,
	},
	"vehicle_cab_altima": {
		"scene": "res://scenes/locales/vehicle_cab.tscn",
		"requires_glb": "res://assets/3d/locales/vehicle_cab.glb",
		# ch16 El Rancho: BT's beige 2017 Altima, parked in the same
		# turnout east of the truck (blender origin (9.5, 0.5), the cab
		# 14 cm lower). Camera at its center console, looking forward
		# over the dash through the windshield at the road (draft 3,
		# 2026-10-09: the spread was dressed into Ben's pickup).
		"camera_origin": Vector3(9.5, 1.14, -0.60),
		"camera_rotation": Vector3(-0.14, 0.0, 0.0),
		"fov": 72.0,
		"suppress_input": true,
	},
	# (2026-10-29) JUDGEMENT DAY, Faust's beat-up maroon sedan (vol 1 ch 6:
	# "The street slides past the windshield, ordinary and bright.") on its own
	# Houston street at blender (-80, -80): live oaks, power lines, strip shops,
	# a painted wall, the overpass ahead. It played in Ben's pickup on a West
	# Texas turnout. Camera at the centre console looking forward.
	"vehicle_cab_judgement_day": {
		"scene": "res://scenes/locales/vehicle_cab.tscn",
		"requires_glb": "res://assets/3d/locales/vehicle_cab.glb",
		# (round 2, 2026-10-30) from the back seat's middle: Faust at the wheel
		# and the third boy on the front bench, the shirt on the rearview, the
		# street through the windshield ("The boys sit in near silence")
		"camera_origin": Vector3(-700.0, 1.40, 700.80),   # (round 4) the street moved to (-700, -700)
		"camera_rotation": Vector3(-0.05, 0.0, 0.0),
		"fov": 72.0,
		"env": {"sky_top": Color(0.40, 0.62, 0.92, 1), "sky_horizon": Color(0.84, 0.88, 0.92, 1),
			"ground_horizon": Color(0.60, 0.58, 0.52, 1), "ground_bottom": Color(0.30, 0.28, 0.24, 1),
			"ambient_color": Color(0.92, 0.90, 0.86, 1), "ambient_energy": 0.95, "fog_color": Color(0.86, 0.88, 0.90, 1)},
		"suppress_input": true,
		"far": 1700.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"vehicle_cab_corolla": {
		"scene": "res://scenes/locales/vehicle_cab.tscn",
		"requires_glb": "res://assets/3d/locales/vehicle_cab.glb",
		# (pass 78, 2026-10-11) SAM'S COROLLA, west of the turnout (blender origin
		# (-14, 0.5), the cab 16 cm lower than the truck's): ch7 Family Only —
		# "Sam, in her Corolla in the parking lot of the Kwik Stop", on her break,
		# the call with Graciela. Camera at the centre console looking forward.
		"camera_origin": Vector3(-14.0, 1.12, -0.60),
		"camera_rotation": Vector3(-0.14, 0.0, 0.0),
		"fov": 72.0,
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"vehicle_cab_civic": {
		# (pass 598) THE CIVIC by day: Jesse to practice (vol6 ch14_substation_nine n38-54), Ben home with the depth chart (ch19_chains n0-8). Stands where the Corolla does; strips it
		"strip": ["Corolla_"],   # the Civic stands where Sam's Corolla does (Civic_*__vc_civic)
		"scene": "res://scenes/locales/vehicle_cab.tscn",
		"requires_glb": "res://assets/3d/locales/vehicle_cab.glb",
		# (pass 78, 2026-10-11) SAM'S COROLLA, west of the turnout (blender origin
		# (-14, 0.5), the cab 16 cm lower than the truck's): ch7 Family Only —
		# "Sam, in her Corolla in the parking lot of the Kwik Stop", on her break,
		# the call with Graciela. Camera at the centre console looking forward.
		"camera_origin": Vector3(-14.0, 1.12, -0.60),
		"camera_rotation": Vector3(-0.14, 0.0, 0.0),
		"fov": 72.0,
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"vehicle_cab_corolla_night": {
		# (2026-12-24) SAM'S OWN CAR AND STREET at night (SamCar_*, SamView_*: build_vehicle_cab.py, draft 9): the other vehicles
		# of this set and their roadside turnout stay out of it
		"strip": ["Corolla_", "Altima_", "JD_", "Truck_", "Cab_", "Dash_", "Gauge_", "Radio_", "Climate_", "Hazard_Button", "Phone", "Steering_",
			"Ignition_", "Pedal_", "Floor_Mat_", "Glovebox_", "Seat_", "Seatbelt_", "Rear_Bench_", "Console", "Cupholder_", "Shifter_", "Sun_Visor_",
			"Rearview_", "Dome_Light", "Cooler_", "Bed_Rope", "Wear_", "Ding", "Cord_1", "Socket_12V", "Key_Ring", "Freshener", "Gravel_", "Turnout_",
			"Road_", "Mile_Marker", "Fence_", "Picnic_", "Trash_Barrel", "Sedan", "Scrub_", "FarTrees", "Ground_Far"],
		"scene": "res://scenes/locales/vehicle_cab.tscn",
		"requires_glb": "res://assets/3d/locales/vehicle_cab.glb",
		# (pass 78, 2026-10-11) SAM'S COROLLA, west of the turnout (blender origin
		# (-14, 0.5), the cab 16 cm lower than the truck's): ch7 Family Only —
		# "Sam, in her Corolla in the parking lot of the Kwik Stop", on her break,
		# the call with Graciela. Camera at the centre console looking forward.
		# THE NIGHT: ch2 Gas & Go lot — parked in the Kwik Stop lot for eleven
		# minutes, watching the Gas & Go through her windshield; Maya's reply.
		"camera_origin": Vector3(-14.0, 1.12, -0.60),
		"camera_rotation": Vector3(-0.14, 0.0, 0.0),
		"fov": 72.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.11, 1), "sky_horizon": Color(0.16, 0.15, 0.20, 1),
			"ground_horizon": Color(0.08, 0.08, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.34, 0.36, 0.46, 1), "ambient_energy": 0.32, "fog_color": Color(0.10, 0.10, 0.14, 1)},
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"vehicle_cab_civic_night": {
		# (pass 598) THE CIVIC at night: Jesse in the Foxhole's lot at ten-fifteen (vol6 ch20_bridge n214-225)
		"strip": ["Corolla_"],   # the Civic stands where Sam's Corolla does (Civic_*__vc_civic)
		"scene": "res://scenes/locales/vehicle_cab.tscn",
		"requires_glb": "res://assets/3d/locales/vehicle_cab.glb",
		# (pass 78, 2026-10-11) SAM'S COROLLA, west of the turnout (blender origin
		# (-14, 0.5), the cab 16 cm lower than the truck's): ch7 Family Only —
		# "Sam, in her Corolla in the parking lot of the Kwik Stop", on her break,
		# the call with Graciela. Camera at the centre console looking forward.
		# THE NIGHT: ch2 Gas & Go lot — parked in the Kwik Stop lot for eleven
		# minutes, watching the Gas & Go through her windshield; Maya's reply.
		"camera_origin": Vector3(-14.0, 1.12, -0.60),
		"camera_rotation": Vector3(-0.14, 0.0, 0.0),
		"fov": 72.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.11, 1), "sky_horizon": Color(0.16, 0.15, 0.20, 1),
			"ground_horizon": Color(0.08, 0.08, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.34, 0.36, 0.46, 1), "ambient_energy": 0.32, "fog_color": Color(0.10, 0.10, 0.14, 1)},
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"vehicle_cab_altima_night": {
		"scene": "res://scenes/locales/vehicle_cab.tscn",
		"requires_glb": "res://assets/3d/locales/vehicle_cab.glb",
		# ch16 El Rancho: BT's beige 2017 Altima, parked in the same
		# turnout east of the truck (blender origin (9.5, 0.5), the cab
		# 14 cm lower). Camera at its center console, looking forward
		# over the dash through the windshield at the road (draft 3,
		# 2026-10-09: the spread was dressed into Ben's pickup).
		# (2026-10-11) THE SAME SEAT AT NIGHT: ch16 El Rancho + Dawn (the four-minute drive at four AM, "past a single
		# working streetlight", the headlights' "small cone of yellow into the
		# August night"). The sun and sky fill are
		# suffixed per day preset; this one brings a moon, the lot light /
		# streetlight, and a night sky. The dash practicals serve both.
		"camera_origin": Vector3(9.5, 1.14, -0.60),
		"camera_rotation": Vector3(-0.14, 0.0, 0.0),
		"fov": 72.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.11, 1), "sky_horizon": Color(0.16, 0.15, 0.20, 1),
			"ground_horizon": Color(0.08, 0.08, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.34, 0.36, 0.46, 1), "ambient_energy": 0.32, "fog_color": Color(0.10, 0.10, 0.14, 1)},
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"vehicle_cab_rear": {
		"scene": "res://scenes/locales/vehicle_cab.tscn",
		"requires_glb": "res://assets/3d/locales/vehicle_cab.glb",
		# ch5 Eight Minutes: four of them in the truck. Camera on the
		# rear bench, center, eye 1.20, looking forward between the two
		# headrests at the dash and the windshield — Ben and Maya's
		# seat backs frame the shot, Sam and Jesse are where we sit.
		"camera_origin": Vector3(0.0, 1.20, 0.95),
		"camera_rotation": Vector3(-0.06, 0.0, 0.0),
		"fov": 76.0,
		"suppress_input": true,
	},
	"vehicle_cab_rear_night": {
		"scene": "res://scenes/locales/vehicle_cab.tscn",
		"requires_glb": "res://assets/3d/locales/vehicle_cab.glb",
		# ch5 Eight Minutes: four of them in the truck. Camera on the
		# rear bench, center, eye 1.20, looking forward between the two
		# headrests at the dash and the windshield — Ben and Maya's
		# seat backs frame the shot, Sam and Jesse are where we sit.
		# (2026-10-11) THE SAME SEAT AT NIGHT: ch5 Eight Minutes (mood:night — "Ben, in the driver's seat, does not
		# start the engine"). The sun and sky fill are
		# suffixed per day preset; this one brings a moon, the lot light /
		# streetlight, and a night sky. The dash practicals serve both.
		"camera_origin": Vector3(0.0, 1.20, 0.95),
		"camera_rotation": Vector3(-0.06, 0.0, 0.0),
		"fov": 76.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.11, 1), "sky_horizon": Color(0.16, 0.15, 0.20, 1),
			"ground_horizon": Color(0.08, 0.08, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.34, 0.36, 0.46, 1), "ambient_energy": 0.32, "fog_color": Color(0.10, 0.10, 0.14, 1)},
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"lake_palestine_dock": {
		"scene": "res://scenes/locales/lake_palestine.tscn",
		"requires_glb": "res://assets/3d/locales/lake_palestine.glb",
		# Sitting at the end of the dock, feet over the water: eye 1.0
		# a meter short of the cleat, looking SOUTH across the cove at
		# the far shore, the eastern-shore pines and the coming sun off
		# frame-left. The accounting is told from here.
		"camera_origin": Vector3(-0.3, 1.0, 15.0),
		"camera_rotation": Vector3(-0.10, 3.1416, 0.0),
		"fov": 60.0,
		"suppress_input": true,
		"far": 900.0,   # (2026-11-01) the far shore and the treelines behind it, 160-850 m
	},
	"meadowlark_circle_henderson": {
		"scene": "res://scenes/locales/meadowlark_circle.tscn",
		# (pass 742) and the sprinklers: every Henderson view is an evening after
		# the rain (ch5 "the rain, which has mostly stopped") or past midnight
		# (ch7); the lawns' 6:12 AM sprinklers were spraying beside Maya's bike
		"strip": ["Patrol_", "SprinklerFX"],   # (pass 619) the Chief's car is at this curb in ch5_miller_drive only (meadowlark_circle_henderson_chief)
		"requires_glb": "res://assets/3d/locales/meadowlark_circle.glb",
		# "Two Houses Down" (ch5_garage, ch5_miller_drive): the Henderson
		# house is lot 1414 (blender hx -2, driveway at x -6.4). Camera
		# at the foot of the driveway in the street, looking north up
		# the drive at the closed garage door with its lit vent, Ben's
		# truck at the curb frame-right, the Corolla behind it, Maya's
		# bike chained to the light post frame-left.
		"camera_origin": Vector3(0.0, 1.5, -1.5),
		"camera_rotation": Vector3(0.02, -0.11, 0.0),
		"fov": 58.0,
		# (pass 62) the Hendersons' drive at night, on the day sky added to the set
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"meadowlark_circle_henderson_chief": {
		# (pass 619) vol6 ch5_miller_drive: the Chief's patrol vehicle at the Hendersons' curb — 'He stops. He puts the patrol vehicle in park' (n11); no other view has it (ch4 n86 puts him in his OWN driveway)
		"scene": "res://scenes/locales/meadowlark_circle.tscn",
		"strip": ["SprinklerFX"],   # (pass 742) a dusk after the storm
		"requires_glb": "res://assets/3d/locales/meadowlark_circle.glb",
		# "Two Houses Down" (ch5_garage, ch5_miller_drive): the Henderson
		# house is lot 1414 (blender hx -2, driveway at x -6.4). Camera
		# at the foot of the driveway in the street, looking north up
		# the drive at the closed garage door with its lit vent, Ben's
		# truck at the curb frame-right, the Corolla behind it, Maya's
		# bike chained to the light post frame-left.
		"camera_origin": Vector3(0.0, 1.5, -1.5),
		"camera_rotation": Vector3(0.02, -0.11, 0.0),
		"fov": 58.0,
		# (pass 62) the Hendersons' drive at night, on the day sky added to the set
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"meadowlark_circle_henderson_ben": {
		# (pass 619) vol6 ch5_garage n22-25: 'Ben arrives first' — Sam's Corolla and Maya's bike are not here yet ('Sam arrives second ... Maya arrives third', n26)
		"scene": "res://scenes/locales/meadowlark_circle.tscn",
		"strip": ["Corolla_", "Maya_Bike", "Bike_Chain", "Patrol_", "SprinklerFX"],
		"requires_glb": "res://assets/3d/locales/meadowlark_circle.glb",
		# "Two Houses Down" (ch5_garage, ch5_miller_drive): the Henderson
		# house is lot 1414 (blender hx -2, driveway at x -6.4). Camera
		# at the foot of the driveway in the street, looking north up
		# the drive at the closed garage door with its lit vent, Ben's
		# truck at the curb frame-right, the Corolla behind it, Maya's
		# bike chained to the light post frame-left.
		"camera_origin": Vector3(0.0, 1.5, -1.5),
		"camera_rotation": Vector3(0.02, -0.11, 0.0),
		"fov": 58.0,
		# (pass 62) the Hendersons' drive at night, on the day sky added to the set
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# ── VOL 7 — Tideline Survey, inside the stick (re-homed off cabin_road
	# 2026-09-03): ch18's basalt headland, two pools, one glb, two scenes.
	"tideline_survey": {
		"scene": "res://scenes/locales/tideline_survey.tscn",
		"requires_glb": "res://assets/3d/locales/tideline_survey.glb",
		# Shelf top z 1.2; first pool (kitchen-table size) at blender
		# (-2, -3). Camera on the basalt south of it, eye 1.6 over the
		# shelf, looking north-north-west across the pool at the worn
		# path, the stakes, and the fog bank inland.
		"camera_origin": Vector3(0.5, 2.8, 8.5),
		"camera_rotation": Vector3(-0.259, 0.427, 0.0),
		"fov": 55.0,
		"suppress_input": true,
		"far": 400.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"tideline_survey_second": {
		"scene": "res://scenes/locales/tideline_survey_second.tscn",
		"requires_glb": "res://assets/3d/locales/tideline_survey.glb",
		# The second pool (dining-table size) at blender (9, 6); camera
		# south of it looking north at the old man's edge (west rim,
		# cast) with the fog behind. Its own scene so the tide_pool
		# marker frames THIS pool.
		"camera_origin": Vector3(9.5, 2.8, -1.5),
		"camera_rotation": Vector3(-0.342, 0.111, 0.0),
		"fov": 55.0,
		"suppress_input": true,
	},
	# ── VOL 7 — Kestrel Mountain, inside the 2034 stick (re-homed off
	# cabin_road 2026-09-03): ch11's climb and the square at the end.
	"kestrel_mountain": {
		"scene": "res://scenes/locales/kestrel_mountain.tscn",
		"requires_glb": "res://assets/3d/locales/kestrel_mountain.glb",
		# Path start at blender (0, -10, 0) running north and up; the
		# mountain rises on the left, falls away on the right. Camera at
		# the foot of the path looking up it: the hut's ledge at the
		# first station frame-left, the cloud on the top.
		"camera_origin": Vector3(0.2, 1.6, 9.0),
		"camera_rotation": Vector3(0.05, 0.0, 0.0),
		"fov": 60.0,
		"suppress_input": true,
		"far": 450.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# (2026-11-13, pass 360) THE SAME PATH WALKED OUT (vol 7 ch11 from node 203):
	# "The town in the valley below was lit now ... with a low golden light",
	# "a stone hut on the side of a mountain in late afternoon light", "in the
	# descending light". The scene's morning key is suffixed to kestrel_mountain;
	# this view and the square take the low western sun (Key_Golden__…).
	"kestrel_mountain_golden": {
		# (pass 635) the plank is empty: "He picked the bowl up off the plank" (ch11_kestrel n57); "The bowl was in the inside pocket" (n207)
		"strip": ["Bowl_"],
		"scene": "res://scenes/locales/kestrel_mountain.tscn",
		"requires_glb": "res://assets/3d/locales/kestrel_mountain.glb",
		"camera_origin": Vector3(0.2, 1.6, 9.0),
		"camera_rotation": Vector3(0.05, 0.0, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.42, 0.50, 0.70, 1), "sky_horizon": Color(0.98, 0.78, 0.50, 1),
			"ground_horizon": Color(0.46, 0.40, 0.32, 1), "ground_bottom": Color(0.20, 0.17, 0.14, 1),
			"ambient_color": Color(0.92, 0.80, 0.62, 1), "ambient_energy": 0.85, "fog_color": Color(0.86, 0.72, 0.54, 1)},
		"suppress_input": true,
		"far": 450.0,
	},
	"kestrel_mountain_square": {
		# (pass 635) the plank is empty: "He picked the bowl up off the plank" (ch11_kestrel n57); "The bowl was in the inside pocket" (n207)
		"strip": ["Bowl_"],
		"scene": "res://scenes/locales/kestrel_mountain.tscn",
		"requires_glb": "res://assets/3d/locales/kestrel_mountain.glb",
		# Walked out: the square at the foot, the fountain at its center
		# (blender 0, -22), the alpine fronts around it, the path going
		# up the mountain behind. Camera south-east of the fountain.
		# RE-VANTAGED 2026-09-03 by vantage_obstruction_audit --propose
		# (user: "another establishing shot that is 90 percent wall").
		"camera_origin": Vector3(6.25, 1.60, 31.00),
		"camera_rotation": Vector3(-0.02, 0.262, 0.0),
		"fov": 55.0,
		# (pass 360) walked out at the end of ch11: "The fountain at this angle,
		# in the golden light"
		"env": {"sky_top": Color(0.42, 0.50, 0.70, 1), "sky_horizon": Color(0.98, 0.78, 0.50, 1),
			"ground_horizon": Color(0.46, 0.40, 0.32, 1), "ground_bottom": Color(0.20, 0.17, 0.14, 1),
			"ambient_color": Color(0.92, 0.80, 0.62, 1), "ambient_energy": 0.85, "fog_color": Color(0.86, 0.72, 0.54, 1)},
		"suppress_input": true,
	},
	# ── VOL 7 — the corridor behind the hedge (re-homed off cabin_interior
	# 2026-09-03): ch11 nodes 41-128, the substrate's accretion — a
	# 1990s institutional hallway, the stairs, the basement, the boy.
	"accretion_corridor": {
		"scene": "res://scenes/locales/accretion_basement.tscn",
		"requires_glb": "res://assets/3d/locales/accretion_basement.glb",
		# First leg runs blender +y from 0 to 24 at x 0. Camera at the
		# start, eye 1.55, looking straight down the hallway: doors both
		# sides, wire-glass at face height, the right turn at the end.
		"camera_origin": Vector3(0.0, 1.55, -1.5),
		"camera_rotation": Vector3(0.0, 0.0, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"accretion_basement": {
		"scene": "res://scenes/locales/accretion_basement.tscn",
		"requires_glb": "res://assets/3d/locales/accretion_basement.glb",
		# Just inside the stenciled door (blender 12, 14, floor -3),
		# looking SOUTH down the long room: the six racks on the left,
		# the desk and the wooden chair on the right, the flickering
		# fixture at the far end.
		"camera_origin": Vector3(12.0, -1.45, -14.0),
		"camera_rotation": Vector3(-0.03, 3.1416, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"cypress_motel": {
		"scene": "res://scenes/locales/new_auburn_road.tscn",
		"requires_glb": "res://assets/3d/locales/new_auburn_road.glb",
		# vol6 ch15 (Room 7): Sam, slowing the Corolla on the back route,
		# looks across at the Cypress — the long wing at blender x -26
		# north of the houses, the lot in the crook of the L, the pole
		# sign by the road, Room 7's window lit. Camera on the road at
		# y 52 looking north-west.
		"camera_origin": Vector3(-1.0, 1.3, -52.0),
		"camera_rotation": Vector3(-0.01, 0.611, 0.0),
		"fov": 56.0,
		"suppress_input": true,
		"far": 1350.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# ── THE ROADS (2026-09-03, user: "the stretches of highway across
	# all the volumes look identical, same geometry, same camera") ──
	# One set per region, and every preset a different place, height
	# and lens on that set. louisiana_road is vol5's swamp road only.
	# vol6 · New Auburn, Texas
	"new_auburn_strip_mall": {
		"scene": "res://scenes/locales/new_auburn_road.tscn",
		# (pass 433) the chalk placeholder strips leave: the marquee's Label3D reads the words
		"strip": ["Marquee_Chalk_Line"],
		"requires_glb": "res://assets/3d/locales/new_auburn_road.glb",
		# Night. Jesse's vantage from the Civic's nose at the south-west
		# corner of the back lot (blender 6.6, 41.5), eye 1.35 — seated —
		# NNE at the unit's back door in the dark, the flood at the far
		# end, the mall's parapet over it. (ch14, ch20, ch22)
		"camera_origin": Vector3(6.6, 1.35, -41.5),
		"camera_rotation": Vector3(-0.02, -1.215, 0.0),   # (2026-10-10: re-aimed at the unit, now two doors down from the Foxhole's)
		"fov": 58.0,
		"suppress_input": true,
		"far": 750.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"new_auburn_strip_mall_early": {
		# (pass 433) ch14: the chalk insert's first wording, "SAT 8/22 — SUBURBAN BLIGHT // DJ CHESS — DOORS 8" (ch20 rewrites it)
		"scene": "res://scenes/locales/new_auburn_road.tscn",
		"strip": ["Marquee_Chalk_Line"],
		"requires_glb": "res://assets/3d/locales/new_auburn_road.glb",
		# Night. Jesse's vantage from the Civic's nose at the south-west
		# corner of the back lot (blender 6.6, 41.5), eye 1.35 — seated —
		# NNE at the unit's back door in the dark, the flood at the far
		# end, the mall's parapet over it. (ch14, ch20, ch22)
		"camera_origin": Vector3(6.6, 1.35, -41.5),
		"camera_rotation": Vector3(-0.02, -1.215, 0.0),   # (2026-10-10: re-aimed at the unit, now two doors down from the Foxhole's)
		"fov": 58.0,
		"suppress_input": true,
		"far": 750.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"bigbox_lot_day": {
		"scene": "res://scenes/locales/new_auburn_road.tscn",
		"requires_glb": "res://assets/3d/locales/new_auburn_road.glb",
		# (2026-10-30, draft 1) vol 4 cc 4: "Wal-Mart Parking Lot ... Carrie
		# stands in the parking lot, wearing a Wal-Mart vest." It played on
		# Cosmic Comics' lot. The big box's own lot far W of the road
		# (build_bigbox_lot_2026_10): from a drive aisle across the parked
		# rows to the long front, its blue band and the S vestibule.
		"camera_origin": Vector3(-372.0, 1.6, 14.0),
		"camera_rotation": Vector3(0.03, 1.52, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.58, 0.86, 1), "sky_horizon": Color(0.86, 0.88, 0.86, 1),
			"ground_horizon": Color(0.56, 0.56, 0.46, 1), "ground_bottom": Color(0.24, 0.24, 0.20, 1),
			"ambient_color": Color(0.90, 0.88, 0.84, 1), "ambient_energy": 0.95, "fog_color": Color(0.84, 0.86, 0.84, 1)},
		"suppress_input": true,
		"far": 450.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"new_auburn_lot": {
		"scene": "res://scenes/locales/new_auburn_road.tscn",
		"requires_glb": "res://assets/3d/locales/new_auburn_road.glb",
		# Day. The front lot east of the strip mall, from the shop doors,
		# the white sedan four spaces out, the road beyond. (ch3)
		"camera_origin": Vector3(23.0, 1.6, -44.0),
		"camera_rotation": Vector3(-0.04, -0.896, 0.0),
		"fov": 56.0,
		# (pass 62) ch3 Cosmic Comics' lot by day on the night sky added to the road set
		# (pass 746) ambient 0.90 → 0.55: under the Texas sun the lot read through a grey veil,
		# the shadow under a truck at half the lit asphalt and the sedan's shaded flank one flat
		# grey. The sun (1.1) models now; the shade is the sky's, darker and a little blue
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.76, 0.80, 0.86, 1), "ambient_energy": 0.55, "fog_color": Color(0.80, 0.82, 0.80, 1)},
		"suppress_input": true,
		"far": 1350.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"new_auburn_two_lane": {
		"scene": "res://scenes/locales/new_auburn_road.tscn",
		"requires_glb": "res://assets/3d/locales/new_auburn_road.glb",
		# Night, the storm easing, eighty miles west: LOW behind the
		# Chronicle sedan (eye 1.1 on the road), the van's taillights
		# three cars up, the power lines converging. (ch4_kitchen 83)
		"camera_origin": Vector3(-0.6, 1.1, -290.0),
		"camera_rotation": Vector3(0.0, 0.0, 0.0),
		"fov": 50.0,
		# (pass 740) "through a thunderstorm that is, itself, just easing" at
		# night: the road set's sky and ambient read as a clear dusk with a
		# tan road. The storm's low lid, its haze, a dim cool fill.
		"env": {"sky_top": Color(0.05, 0.06, 0.09, 1), "sky_horizon": Color(0.14, 0.15, 0.19, 1),
			"ground_horizon": Color(0.07, 0.07, 0.08, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.40, 0.44, 0.54, 1), "ambient_energy": 0.32, "fog_color": Color(0.11, 0.12, 0.15, 1)},
		"suppress_input": true,
		"far": 1100.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"new_auburn_bypass": {
		"scene": "res://scenes/locales/new_auburn_road.tscn",
		"requires_glb": "res://assets/3d/locales/new_auburn_road.glb",
		# Dawn. The substation lot off the bypass from its entrance,
		# eye 1.7, looking WNW at the side door where Ramirez waits with
		# two coffees, the payday loan beside it. (ch6_miller_truck)
		"camera_origin": Vector3(-3.0, 1.7, -104.0),
		"camera_rotation": Vector3(-0.03, 0.95, 0.0),
		"fov": 60.0,
		# (pass 62) ch6 Service Roads at 6:42 on the night sky added to the road set
		"env": {"sky_top": Color(0.30, 0.36, 0.58, 1), "sky_horizon": Color(0.92, 0.70, 0.52, 1),
			"ground_horizon": Color(0.30, 0.28, 0.26, 1), "ground_bottom": Color(0.12, 0.12, 0.12, 1),
			"ambient_color": Color(0.72, 0.62, 0.58, 1), "ambient_energy": 0.70, "fog_color": Color(0.60, 0.50, 0.46, 1)},
		"suppress_input": true,
		"far": 1300.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"new_auburn_cedar_route": {
		"scene": "res://scenes/locales/new_auburn_road.tscn",
		"requires_glb": "res://assets/3d/locales/new_auburn_road.glb",
		# Dusk. Handlebar height (1.1) on the east shoulder of the cedar
		# route south of town, looking south into the scrub, the cattle
		# guard ahead. (ch21 the ride home, ch18 the drive home)
		"camera_origin": Vector3(1.6, 1.1, 46.0),
		"camera_rotation": Vector3(-0.02, 3.1416, 0.0),
		"fov": 66.0,
		"suppress_input": true,
		"far": 1350.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# vol1 + vol2 · Small Wood, Oregon
	"small_wood_road": {
		"scene": "res://scenes/locales/small_wood_road.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_road.glb",
		# Day. On the west verge at the property gate, eye 1.7, NNE up the
		# road: the fence, the drive, the pole barn, the firs, the hills.
		# (2026-10-31) off the gravel (stood on, the shoulder ran from the
		# lens's feet to the vanishing point like a median), and its own
		# summer sky: every view had worn the set's dusk.
		"camera_origin": Vector3(-3.3, 1.7, 8.0),
		"camera_rotation": Vector3(-0.03, -0.20, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.58, 0.82, 1), "sky_horizon": Color(0.82, 0.86, 0.88, 1),
			"ground_horizon": Color(0.48, 0.52, 0.42, 1), "ground_bottom": Color(0.26, 0.30, 0.22, 1),
			"ambient_color": Color(0.84, 0.86, 0.82, 1), "ambient_energy": 0.90, "fog_color": Color(0.78, 0.82, 0.84, 1)},
		"far": 1100.0,   # the hills, 300-1000 m out
		"suppress_input": true,
	},
	"small_wood_road_night": {
		"scene": "res://scenes/locales/small_wood_road.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_road.glb",
		# Night, driving around. The car's hood (eye 1.0) on the
		# centerline, the dashes running into the firs, the town's
		# lights far up. (vol1 ch3) (2026-10-31) a night sky of its own.
		"camera_origin": Vector3(0.9, 1.0, 18.8),
		"camera_rotation": Vector3(0.02, 0.0, 0.0),
		"fov": 70.0,
		"env": {"sky_top": Color(0.03, 0.04, 0.09, 1), "sky_horizon": Color(0.13, 0.13, 0.20, 1),
			"ground_horizon": Color(0.06, 0.07, 0.08, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.40, 0.56, 1), "ambient_energy": 0.40, "fog_color": Color(0.10, 0.11, 0.16, 1)},
		"far": 1100.0,   # the hills, 300-1000 m out
		"suppress_input": true,
	},
	"small_wood_road_christmas": {
		# (pass 411) vol2 ch4, December: the night road with the Christmas lights on the small house
		"scene": "res://scenes/locales/small_wood_road.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_road.glb",
		# Night, driving around. The car's hood (eye 1.0) on the
		# centerline, the dashes running into the firs, the town's
		# lights far up. (vol1 ch3) (2026-10-31) a night sky of its own.
		"camera_origin": Vector3(0.9, 1.0, 18.8),
		"camera_rotation": Vector3(0.02, 0.0, 0.0),
		"fov": 70.0,
		"env": {"sky_top": Color(0.03, 0.04, 0.09, 1), "sky_horizon": Color(0.13, 0.13, 0.20, 1),
			"ground_horizon": Color(0.06, 0.07, 0.08, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.40, 0.56, 1), "ambient_energy": 0.40, "fog_color": Color(0.10, 0.11, 0.16, 1)},
		"far": 1100.0,   # the hills, 300-1000 m out
		"suppress_input": true,
	},
	"small_wood_roadside": {
		"scene": "res://scenes/locales/small_wood_road.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_road.glb",
		# In the east ditch, eye 0.7, looking north-west along the gravel
		# toward the culvert: "Gloria was found by the side of the road".
		# (vol2 ch2) (2026-11-01) NIGHT, as the chapter plays it
		# ([mood:night]): it wore the set's dusk with the sun up.
		"camera_origin": Vector3(2.9, 0.7, -6.0),
		"camera_rotation": Vector3(0.06, 0.42, 0.0),
		"fov": 50.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.10, 1), "sky_horizon": Color(0.16, 0.16, 0.24, 1),
			"ground_horizon": Color(0.07, 0.08, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.40, 0.44, 0.60, 1), "ambient_energy": 0.62, "fog_color": Color(0.12, 0.13, 0.18, 1)},
		"far": 1100.0,   # the hills, 300-1000 m out
		"suppress_input": true,
	},
	# vol7 · Highway 101 north of Yachats
	"highway_101": {
		"scene": "res://scenes/locales/highway_101.tscn",
		"requires_glb": "res://assets/3d/locales/highway_101.glb",
		# (pass 477) Mid-afternoon — "They drove past Yachats at three-forty"
		# — not the dusk it was lit for. The wagon's hood (eye 1.15) on the
		# northbound lane, the guardrail and the ocean left, the cedar wall
		# right, the headland rising ahead. (ch22_drive)
		"camera_origin": Vector3(1.8, 1.15, -12.0),
		"camera_rotation": Vector3(0.0, 0.0, 0.0),
		"fov": 62.0,
		"strip": ["Truck_Headlights"],
		"env": {"sky_top": Color(0.40, 0.54, 0.72, 1), "sky_horizon": Color(0.84, 0.82, 0.74, 1),
			"ground_horizon": Color(0.46, 0.46, 0.42, 1), "ground_bottom": Color(0.18, 0.18, 0.16, 1),
			"ambient_color": Color(0.80, 0.80, 0.76, 1), "ambient_energy": 1.0, "fog_color": Color(0.76, 0.78, 0.78, 1)},
		"suppress_input": true,
		"far": 2000.0,   # (2026-11-01) the sea out to the horizon, the ridges behind
	},
	# (2026-10-27) THE SAME ROAD IN ITS OWN YEARS: vol 2's late-1990s rides
	# (Salmon's "road trip up to Depot Bay for the day"; Triptych's "Sunlight on
	# the cheeks, the sky a cobalt blue ... cruising around in vehicles with
	# windows down") and vol 3's drive to the coast ("Sunlight dotting through
	# the thickness of it all"). The 2052 road's things leave: Tem's truck, the
	# chain and the marker of a turn not yet bypassed; the dusk lights too.
	# (pass 478) THE DRIVE HOME: "The September coastal afternoon had gone to
	# early evening by the time they passed Yachats at four fifty-six. The
	# light over the ocean was the long gray-gold of a Pacific Northwest
	# September dusk. They drove south." (ch22_portal n84 — it played on the
	# forest road to the cabin, where there is no ocean.) The southbound lane
	# at the wagon's hood, the ocean right, the low sun over it from the
	# west-south-west, the rock cut left.
	"highway_101_south_dusk": {
		"scene": "res://scenes/locales/highway_101.tscn",
		"requires_glb": "res://assets/3d/locales/highway_101.glb",
		"camera_origin": Vector3(-1.8, 1.15, -100.0),
		"camera_rotation": Vector3(0.0, PI, 0.0),
		"fov": 62.0,
		"strip": ["Sun", "Truck_Headlights", "Tem_Wagon"],
		"env": {"sky_top": Color(0.42, 0.46, 0.56, 1), "sky_horizon": Color(0.92, 0.74, 0.50, 1),
			"ground_horizon": Color(0.46, 0.42, 0.36, 1), "ground_bottom": Color(0.16, 0.15, 0.14, 1),
			"ambient_color": Color(0.80, 0.70, 0.58, 1), "ambient_energy": 0.80, "fog_color": Color(0.80, 0.70, 0.56, 1)},
		"suppress_input": true,
		"far": 2000.0,
	},
	"coast_highway_day": {
		"scene": "res://scenes/locales/highway_101.tscn",
		"requires_glb": "res://assets/3d/locales/highway_101.glb",
		"far": 1500.0,
		"camera_origin": Vector3(1.8, 1.2, -12.0),
		"camera_rotation": Vector3(0.0, 0.0, 0.0),
		"fov": 64.0,
		"strip": ["Tem_Wagon", "Truck_Headlights", "Sun", "Night_Sky_Fill", "Chain", "Road_Marker"],
		"env": {"sky_top": Color(0.16, 0.34, 0.78, 1), "sky_horizon": Color(0.70, 0.82, 0.92, 1),
			"ground_horizon": Color(0.36, 0.40, 0.34, 1), "ground_bottom": Color(0.14, 0.16, 0.14, 1),
			"ambient_color": Color(0.90, 0.90, 0.86, 1), "ambient_energy": 0.90, "fog_color": Color(0.76, 0.84, 0.90, 1),
			"fog_density": 0.0012},
		"suppress_input": true,
	},
	"highway_101_turn": {
		"scene": "res://scenes/locales/highway_101.tscn",
		"requires_glb": "res://assets/3d/locales/highway_101.glb",
		# The unsigned turn: eye 1.6 on the shoulder at y 152, NW at the
		# chain, the green marker, Old Yachats Road climbing the headland
		# into its cedars, the sea to the left (pass 475).
		"camera_origin": Vector3(-1.5, 1.6, -152.0),
		"camera_rotation": Vector3(-0.04, 0.80, 0.0),
		"fov": 52.0,
		"strip": ["Truck_Headlights"],
		"env": {"sky_top": Color(0.40, 0.54, 0.72, 1), "sky_horizon": Color(0.84, 0.82, 0.74, 1),
			"ground_horizon": Color(0.46, 0.46, 0.42, 1), "ground_bottom": Color(0.18, 0.18, 0.16, 1),
			"ambient_color": Color(0.80, 0.80, 0.76, 1), "ambient_energy": 1.0, "fog_color": Color(0.76, 0.78, 0.78, 1)},
		"suppress_input": true,
		"far": 2000.0,   # (2026-11-01) the sea out to the horizon, the ridges behind
	},
	"board_lords_office": {
		"scene": "res://scenes/locales/board_lords_interior.tscn",
		"requires_glb": "res://assets/3d/locales/board_lords_interior.glb",
		# (pass 68, 2026-10-11) vol7 ch12 Kai: "The back office was the back
		# office. Devon's old desk against the wall, a chair Devon had also left,
		# two cardboard boxes of bearings on the floor." (draft 5, 2026-11-10)
		# A ROOM north of the shop through the door in its N wall: godot x
		# 1.3..4.5, z -7.6..-10.8 — it was a 1.9 x 1.4 m nook behind a
		# partition. The desk on the E wall (godot 4.0,-9.3) with the hexagon
		# on it, Devon's chair, the two boxes by the alley door in the N wall.
		# Camera in the SW corner by the shop door looking NE at the desk.
		# Markers suffixed __board_lords_office.
		"camera_origin": Vector3(1.75, 1.55, -8.00),
		"camera_rotation": Vector3(-0.253, -1.027, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"board_lords_interior": {
		"scene": "res://scenes/locales/board_lords_interior.tscn",
		"requires_glb": "res://assets/3d/locales/board_lords_interior.glb",
		# Board Lords, Kai's skate shop (vol 7) 9×7.6 (godot x∈[-4.5,4.5],
		# z∈[0,-7.6], ceil 2.8). "The wall of decks" behind its glass on the
		# W wall, the board rack mid-floor, the repair bench and lathe on the
		# N wall, the counter NE with the back office behind it, the bench
		# under the front window SW. (2026-10-22: the lens was in the SW
		# corner looking NE — from the board-game shop this set used to be —
		# with the deck wall behind it; now from the SE by the wheel bin
		# looking NW: the deck wall, the rack, the repair bench, the counter.)
		"camera_origin": Vector3(3.4, 1.70, -0.9),
		"camera_rotation": Vector3(-0.07, deg_to_rad(50.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"board_lords_interior_note": {
		# (pass 412) ch12, Thursday: the Tuesday note still on the door (it is there Saturday, ch16)
		"scene": "res://scenes/locales/board_lords_interior.tscn",
		"requires_glb": "res://assets/3d/locales/board_lords_interior.glb",
		# Board Lords, Kai's skate shop (vol 7) 9×7.6 (godot x∈[-4.5,4.5],
		# z∈[0,-7.6], ceil 2.8). "The wall of decks" behind its glass on the
		# W wall, the board rack mid-floor, the repair bench and lathe on the
		# N wall, the counter NE with the back office behind it, the bench
		# under the front window SW. (2026-10-22: the lens was in the SW
		# corner looking NE — from the board-game shop this set used to be —
		# with the deck wall behind it; now from the SE by the wheel bin
		# looking NW: the deck wall, the rack, the repair bench, the counter.)
		"camera_origin": Vector3(3.4, 1.70, -0.9),
		"camera_rotation": Vector3(-0.07, deg_to_rad(50.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"board_lords_interior_closed": {
		# (pass 412) ch10 at nine-fifty: the bread, and the note taped to the inside of the door
		"scene": "res://scenes/locales/board_lords_interior.tscn",
		"requires_glb": "res://assets/3d/locales/board_lords_interior.glb",
		# Board Lords, Kai's skate shop (vol 7) 9×7.6 (godot x∈[-4.5,4.5],
		# z∈[0,-7.6], ceil 2.8). "The wall of decks" behind its glass on the
		# W wall, the board rack mid-floor, the repair bench and lathe on the
		# N wall, the counter NE with the back office behind it, the bench
		# under the front window SW. (2026-10-22: the lens was in the SW
		# corner looking NE — from the board-game shop this set used to be —
		# with the deck wall behind it; now from the SE by the wheel bin
		# looking NW: the deck wall, the rack, the repair bench, the counter.)
		"camera_origin": Vector3(3.4, 1.70, -0.9),
		"camera_rotation": Vector3(-0.07, deg_to_rad(50.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"board_lords_interior_bread": {
		# (pass 412) Hans's bread on the counter: ch9 from "He set it on the counter", ch10 from "He had bread in the cloth"
		"scene": "res://scenes/locales/board_lords_interior.tscn",
		"requires_glb": "res://assets/3d/locales/board_lords_interior.glb",
		# Board Lords, Kai's skate shop (vol 7) 9×7.6 (godot x∈[-4.5,4.5],
		# z∈[0,-7.6], ceil 2.8). "The wall of decks" behind its glass on the
		# W wall, the board rack mid-floor, the repair bench and lathe on the
		# N wall, the counter NE with the back office behind it, the bench
		# under the front window SW. (2026-10-22: the lens was in the SW
		# corner looking NE — from the board-game shop this set used to be —
		# with the deck wall behind it; now from the SE by the wheel bin
		# looking NW: the deck wall, the rack, the repair bench, the counter.)
		"camera_origin": Vector3(3.4, 1.70, -0.9),
		"camera_rotation": Vector3(-0.07, deg_to_rad(50.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"board_lords_interior_late": {
		# (pass 407) the shop in ch16: the patch stopped, "The sanderling's bird-shape was gone.
		# The brick under the patch was bare."
		"scene": "res://scenes/locales/board_lords_interior.tscn",
		"requires_glb": "res://assets/3d/locales/board_lords_interior.glb",
		# Board Lords, Kai's skate shop (vol 7) 9×7.6 (godot x∈[-4.5,4.5],
		# z∈[0,-7.6], ceil 2.8). "The wall of decks" behind its glass on the
		# W wall, the board rack mid-floor, the repair bench and lathe on the
		# N wall, the counter NE with the back office behind it, the bench
		# under the front window SW. (2026-10-22: the lens was in the SW
		# corner looking NE — from the board-game shop this set used to be —
		# with the deck wall behind it; now from the SE by the wheel bin
		# looking NW: the deck wall, the rack, the repair bench, the counter.)
		"camera_origin": Vector3(3.4, 1.70, -0.9),
		"camera_rotation": Vector3(-0.07, deg_to_rad(50.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"board_lords_interior_late_note": {
		# (pass 412) ch16 until "He pulled it off": the note on the door
		# (pass 407) the shop in ch16: the patch stopped, "The sanderling's bird-shape was gone.
		# The brick under the patch was bare."
		"scene": "res://scenes/locales/board_lords_interior.tscn",
		"requires_glb": "res://assets/3d/locales/board_lords_interior.glb",
		# Board Lords, Kai's skate shop (vol 7) 9×7.6 (godot x∈[-4.5,4.5],
		# z∈[0,-7.6], ceil 2.8). "The wall of decks" behind its glass on the
		# W wall, the board rack mid-floor, the repair bench and lathe on the
		# N wall, the counter NE with the back office behind it, the bench
		# under the front window SW. (2026-10-22: the lens was in the SW
		# corner looking NE — from the board-game shop this set used to be —
		# with the deck wall behind it; now from the SE by the wheel bin
		# looking NW: the deck wall, the rack, the repair bench, the counter.)
		"camera_origin": Vector3(3.4, 1.70, -0.9),
		"camera_rotation": Vector3(-0.07, deg_to_rad(50.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"board_lords_interior_early": {
		# (pass 407) the shop in ch2 and ch5: the patch "about three feet on a side, in the center
		# of the sanderling's body. The bird's head and tail and feet were intact".
		"scene": "res://scenes/locales/board_lords_interior.tscn",
		"requires_glb": "res://assets/3d/locales/board_lords_interior.glb",
		# Board Lords, Kai's skate shop (vol 7) 9×7.6 (godot x∈[-4.5,4.5],
		# z∈[0,-7.6], ceil 2.8). "The wall of decks" behind its glass on the
		# W wall, the board rack mid-floor, the repair bench and lathe on the
		# N wall, the counter NE with the back office behind it, the bench
		# under the front window SW. (2026-10-22: the lens was in the SW
		# corner looking NE — from the board-game shop this set used to be —
		# with the deck wall behind it; now from the SE by the wheel bin
		# looking NW: the deck wall, the rack, the repair bench, the counter.)
		"camera_origin": Vector3(3.4, 1.70, -0.9),
		"camera_rotation": Vector3(-0.07, deg_to_rad(50.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"board_lords_interior_early_decks": {
		# (pass 702) the new deck from the March run set on the counter beside the broken one (vol7 ch2_morning n106-112)
		# (pass 407) the shop in ch2 and ch5: the patch "about three feet on a side, in the center
		# of the sanderling's body. The bird's head and tail and feet were intact".
		"scene": "res://scenes/locales/board_lords_interior.tscn",
		"requires_glb": "res://assets/3d/locales/board_lords_interior.glb",
		# Board Lords, Kai's skate shop (vol 7) 9×7.6 (godot x∈[-4.5,4.5],
		# z∈[0,-7.6], ceil 2.8). "The wall of decks" behind its glass on the
		# W wall, the board rack mid-floor, the repair bench and lathe on the
		# N wall, the counter NE with the back office behind it, the bench
		# under the front window SW. (2026-10-22: the lens was in the SW
		# corner looking NE — from the board-game shop this set used to be —
		# with the deck wall behind it; now from the SE by the wheel bin
		# looking NW: the deck wall, the rack, the repair bench, the counter.)
		"camera_origin": Vector3(3.4, 1.70, -0.9),
		"camera_rotation": Vector3(-0.07, deg_to_rad(50.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"board_lords_interior_early_deck": {
		# (pass 702) Jameson's broken deck on the counter (vol7 ch2_morning n98-105): the two halves, the front half turned over to Lena's octopus
		# (pass 407) the shop in ch2 and ch5: the patch "about three feet on a side, in the center
		# of the sanderling's body. The bird's head and tail and feet were intact".
		"scene": "res://scenes/locales/board_lords_interior.tscn",
		"requires_glb": "res://assets/3d/locales/board_lords_interior.glb",
		# Board Lords, Kai's skate shop (vol 7) 9×7.6 (godot x∈[-4.5,4.5],
		# z∈[0,-7.6], ceil 2.8). "The wall of decks" behind its glass on the
		# W wall, the board rack mid-floor, the repair bench and lathe on the
		# N wall, the counter NE with the back office behind it, the bench
		# under the front window SW. (2026-10-22: the lens was in the SW
		# corner looking NE — from the board-game shop this set used to be —
		# with the deck wall behind it; now from the SE by the wheel bin
		# looking NW: the deck wall, the rack, the repair bench, the counter.)
		"camera_origin": Vector3(3.4, 1.70, -0.9),
		"camera_rotation": Vector3(-0.07, deg_to_rad(50.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	# THE SAME BUILDING IN THE 1990s (2026-10-28; Andy: the vol 2 bookstores
	# "can be 1990s Salty Tome"): Frances's Blue Heron on the sea wall (ch5,
	# "a reader's store", the store room "a very well furnished lounge and study
	# area") and the Cat's Pause (ch4). The 2050s leave: the Starfish Nebula
	# (painted 2050) and Aria's face on the alley wall, the slowstick terminal,
	# the substrate patch, Kai's notebook, the cedar bowls, Margit's mug, Lena's
	# brush, the crow, the Salty Tome's sign; the store's cat stays.
	# (2026-10-28) THE ALLEY BEFORE THE FACE: vol7 ch14 "painting" from the
	# alley's first light ("The patch was the size of her torso ... The patch
	# was the place where the face was going to go") until the face is done
	# ("The face on the wall was the face.") — the face's stand-in and its
	# picture leave; the substrate patch stays. Everything after keeps the face.
	"salty_tome_alley_patch": {
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		"camera_origin": Vector3(0.8, 1.60, -9.5),
		"camera_rotation": Vector3(-0.02, 0.58, 0.0),
		"fov": 58.0,
		# (2026-11-12, pass 350) the Oregon coast under cloud: every alley scene
		# is first light, dusk or rain ("the gray-blue of late August on the
		# Oregon coast at the hour before the sun", "dim — rain on the asphalt",
		# "the gray-blue going to dark"); it took the bookstore's clear blue.
		"env": {"sky_top": Color(0.40, 0.45, 0.52, 1), "sky_horizon": Color(0.64, 0.67, 0.70, 1),
			"ground_horizon": Color(0.36, 0.38, 0.40, 1), "ground_bottom": Color(0.16, 0.17, 0.18, 1),
			"ambient_color": Color(0.70, 0.73, 0.78, 1), "ambient_energy": 0.85, "fog_color": Color(0.56, 0.60, 0.64, 1)},
		"strip": ["Face_"],
		"suppress_input": true,
	},
	"blue_heron_1997": {
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		"camera_origin": Vector3(-2.4, 1.75, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(-54.3), 0.0),
		"fov": 62.0,
		"strip": ["Nebula_", "Face_", "Hand_Wall_Print", "Substrate_Patch", "SlowTerminal_", "Kai_Notebook", "Cedar_Bowl_", "Clay_Mug_Margits", "Paint_Brush", "SaltyTomeSign", "HP_Alley_Crow"],
		"suppress_input": true,
	},
	"blue_heron_1997_lounge": {
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# ch5: "a Thursday evening. It was dark and cold and wet outside" — the
		# Egretta meeting in the back room
		"camera_origin": Vector3(1.25, 1.55, -6.35),
		"camera_rotation": Vector3(-0.272, -0.785, 0.0),
		"fov": 60.0,
		"strip": ["Nebula_", "Face_", "Hand_Wall_Print", "Substrate_Patch", "SlowTerminal_", "Kai_Notebook", "Cedar_Bowl_", "Clay_Mug_Margits", "Paint_Brush", "SaltyTomeSign", "HP_Alley_Crow"],
		"env": {"sky_top": Color(0.06, 0.07, 0.12, 1), "sky_horizon": Color(0.16, 0.15, 0.20, 1),
			"ground_horizon": Color(0.10, 0.09, 0.10, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1),
			"ambient_color": Color(0.52, 0.46, 0.40, 1), "ambient_energy": 0.50, "fog_color": Color(0.14, 0.13, 0.16, 1)},
		"suppress_input": true,
	},
	"blue_heron_1997_sea_wall": {
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# ch5: "I was taking a walk along the sea wall ... when I happened to look
		# up" — the back of the building, before any mural
		# (2026-10-30) from the alley mouth E down the alley: 0.7 m from the
		# dumpster facing the back wall at 2.4 m, the wall filled the frame.
		# The dumpster (vol 4: "I wake in a dumpster"), its lid up, the crates,
		# the back of the building over them.
		"camera_origin": Vector3(-5.0, 1.60, -10.3),
		"camera_rotation": Vector3(-0.04, -1.5708, 0.0),
		"fov": 62.0,
		"strip": ["Nebula_", "Face_", "Hand_Wall_Print", "Substrate_Patch", "SlowTerminal_", "Kai_Notebook", "Cedar_Bowl_", "Clay_Mug_Margits", "Paint_Brush", "SaltyTomeSign", "HP_Alley_Crow"],
		"suppress_input": true,
	},
	"salty_tome_interior": {
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# Second-hand bookshop 8×6 (godot x∈[-4,4], z∈[0,-6], ceil 2.8).
		# Wall bookcases N/W/E, a double-sided center gondola (godot
		# -0.4,-3.0, 3.4m E-W run), sales counter + antique register on the
		# E side (godot 2.6,-2.6), reading nook + rug SW, rolling ladder,
		# hanging shop sign, front window. (pass 479) The shop runs 12 m
		# deep now (godot z 6..-6): the camera just inside the door, the
		# length of the shop ahead — the new-arrivals shelf, the gondola, the
		# counter on the right, the doorway to the back at the far end.
		"camera_origin": Vector3(-1.4, 1.65, 5.0),
		"camera_rotation": Vector3(-0.05, -0.359, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"salty_tome_interior_aria": {
		# (pass 589) Monday afternoon from n57: the stool pulled round to Tem's side, the brass bell upended, her cup of cold coffee
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# Second-hand bookshop 8×6 (godot x∈[-4,4], z∈[0,-6], ceil 2.8).
		# Wall bookcases N/W/E, a double-sided center gondola (godot
		# -0.4,-3.0, 3.4m E-W run), sales counter + antique register on the
		# E side (godot 2.6,-2.6), reading nook + rug SW, rolling ladder,
		# hanging shop sign, front window. (pass 479) The shop runs 12 m
		# deep now (godot z 6..-6): the camera just inside the door, the
		# length of the shop ahead — the new-arrivals shelf, the gondola, the
		# counter on the right, the doorway to the back at the far end.
		"camera_origin": Vector3(-1.4, 1.65, 5.0),
		"camera_rotation": Vector3(-0.05, -0.359, 0.0),
		"fov": 62.0,
		"strip": ["Brass_Bell", "Counter_Stool_Home"],   # (pass 589) the bell lies upended, the stool is round on Tem's side
		"suppress_input": true,
	},
	"salty_tome_interior_aria_tote": {
		# (pass 589) from n66: Petra's tote on the table by the window display
		# (pass 589) Monday afternoon from n57: the stool pulled round to Tem's side, the brass bell upended, her cup of cold coffee
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# Second-hand bookshop 8×6 (godot x∈[-4,4], z∈[0,-6], ceil 2.8).
		# Wall bookcases N/W/E, a double-sided center gondola (godot
		# -0.4,-3.0, 3.4m E-W run), sales counter + antique register on the
		# E side (godot 2.6,-2.6), reading nook + rug SW, rolling ladder,
		# hanging shop sign, front window. (pass 479) The shop runs 12 m
		# deep now (godot z 6..-6): the camera just inside the door, the
		# length of the shop ahead — the new-arrivals shelf, the gondola, the
		# counter on the right, the doorway to the back at the far end.
		"camera_origin": Vector3(-1.4, 1.65, 5.0),
		"camera_rotation": Vector3(-0.05, -0.359, 0.0),
		"fov": 62.0,
		"strip": ["Brass_Bell", "Counter_Stool_Home"],   # (pass 589) the bell lies upended, the stool is round on Tem's side
		"suppress_input": true,
	},
	"salty_tome_interior_coat": {
		# (pass 589) Monday noon, n99-134: Roy's wax canvas coat on the small table by the window display
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# Second-hand bookshop 8×6 (godot x∈[-4,4], z∈[0,-6], ceil 2.8).
		# Wall bookcases N/W/E, a double-sided center gondola (godot
		# -0.4,-3.0, 3.4m E-W run), sales counter + antique register on the
		# E side (godot 2.6,-2.6), reading nook + rug SW, rolling ladder,
		# hanging shop sign, front window. (pass 479) The shop runs 12 m
		# deep now (godot z 6..-6): the camera just inside the door, the
		# length of the shop ahead — the new-arrivals shelf, the gondola, the
		# counter on the right, the doorway to the back at the far end.
		"camera_origin": Vector3(-1.4, 1.65, 5.0),
		"camera_rotation": Vector3(-0.05, -0.359, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"salty_tome_kitchenette": {
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# The back annex (godot z∈[-6,-9]): Petra's kitchenette — the
		# kettle + hob (godot -3.55,-7.85), four mugs + the Margit's
		# clay mug, the table by the kitchenette window (-1.6,-8.1),
		# radiator, the old cat asleep on its chair (-0.5,-6.7), the
		# back door W, Petra's office door E. Camera by the office
		# partition looking W across cat, table and kettle.
		"camera_origin": Vector3(0.5, 1.55, -6.4),
		"camera_rotation": Vector3(-0.05, 1.03, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	# (pass 479) ch8 Monday's kitchenette: "The cat ... was on the small wool
	# pillow in the front-window display where she always was" — her chair by
	# the radiator is empty that morning (ch14 has her on it). Markers
	# suffixed __salty_tome_kitchenette_monday mirror the kitchenette's.
	"salty_tome_kitchenette_monday": {
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		"camera_origin": Vector3(0.5, 1.55, -6.4),
		"camera_rotation": Vector3(-0.05, 1.03, 0.0),
		"fov": 60.0,
		"strip": ["Cat_Loaf", "Cat_Cushion"],
		"suppress_input": true,
	},
	"salty_tome_office": {
		# (pass 641) the blanket is over Lena on the couch (ch14 n94), not folded on the arm
		"strip": ["Office_Blanket"],
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# (pass 67, 2026-10-11) Petra's BACK OFFICE behind the annex partition:
		# blender x 0.9..4.0, y 6..9 (godot z -6..-9) — the desk and phone on the
		# N wall, the couch on the S, the coat hook by the door. ch8 Monday
		# (Petra on the phone, door closed), ch14 (Lena asleep on the couch).
		# Camera just inside the door looking NE at the desk, the couch at right.
		# Markers suffixed __salty_tome_office.
		"camera_origin": Vector3(1.25, 1.55, -6.35),
		"camera_rotation": Vector3(-0.272, -0.785, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"salty_tome_alley": {
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# (pass 608) the four bowls and the notebook reach the alley on the first of September
		# (ch20); they stood on its asphalt and its crate through ch14, ch16 and ch18
		"strip": ["Cedar_Bowl_", "Kai_Notebook"],
		# The alley behind the store (godot z∈[-9,-12]): the MURAL
		# WALL with the painted three-foot face (godot -0.8,-12,
		# hair to waist height), the dumpster (2.4,-10.2), Lena's
		# crate, the back door behind camera. Camera near the back
		# door looking NW so the face fills frame-left.
		"camera_origin": Vector3(0.8, 1.60, -9.5),
		"camera_rotation": Vector3(-0.02, 0.58, 0.0),
		"fov": 58.0,
		# (2026-11-12, pass 350) the Oregon coast under cloud: every alley scene
		# is first light, dusk or rain ("the gray-blue of late August on the
		# Oregon coast at the hour before the sun", "dim — rain on the asphalt",
		# "the gray-blue going to dark"); it took the bookstore's clear blue.
		"env": {"sky_top": Color(0.40, 0.45, 0.52, 1), "sky_horizon": Color(0.64, 0.67, 0.70, 1),
			"ground_horizon": Color(0.36, 0.38, 0.40, 1), "ground_bottom": Color(0.16, 0.17, 0.18, 1),
			"ambient_color": Color(0.70, 0.73, 0.78, 1), "ambient_energy": 0.85, "fog_color": Color(0.56, 0.60, 0.64, 1)},
		"suppress_input": true,
	},
	"salty_tome_alley_after": {
		# (pass 608) the alley once the painting is done: 'She put the brush in the jar of medium. She picked up the cedar from the milk crate. She put the cedar back in the canvas bag with the brush. She picked up the bag' (ch14_figure n32) — ch14 from n33, ch16_aud, ch18_stick
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# (pass 608) the four bowls and the notebook reach the alley on the first of September
		# (ch20); they stood on its asphalt and its crate through ch14, ch16 and ch18
		"strip": ["Cedar_Bowl_", "Kai_Notebook", "Carved_Cedar", "Canvas_Bag", "Paint_Brush"],
		# The alley behind the store (godot z∈[-9,-12]): the MURAL
		# WALL with the painted three-foot face (godot -0.8,-12,
		# hair to waist height), the dumpster (2.4,-10.2), Lena's
		# crate, the back door behind camera. Camera near the back
		# door looking NW so the face fills frame-left.
		"camera_origin": Vector3(0.8, 1.60, -9.5),
		"camera_rotation": Vector3(-0.02, 0.58, 0.0),
		"fov": 58.0,
		# (2026-11-12, pass 350) the Oregon coast under cloud: every alley scene
		# is first light, dusk or rain ("the gray-blue of late August on the
		# Oregon coast at the hour before the sun", "dim — rain on the asphalt",
		# "the gray-blue going to dark"); it took the bookstore's clear blue.
		"env": {"sky_top": Color(0.40, 0.45, 0.52, 1), "sky_horizon": Color(0.64, 0.67, 0.70, 1),
			"ground_horizon": Color(0.36, 0.38, 0.40, 1), "ground_bottom": Color(0.16, 0.17, 0.18, 1),
			"ambient_color": Color(0.70, 0.73, 0.78, 1), "ambient_energy": 0.85, "fog_color": Color(0.56, 0.60, 0.64, 1)},
		"suppress_input": true,
	},
	"salty_tome_alley_eight": {
		# (pass 608) ch16_eight, Saturday 8 to 9 PM: 'The alley at the hour was in the dim. The streetlight at the entrance threw a square of yellow into the asphalt at their feet. The wall at the far end was visible by the back-door light Petra had turned on' — it played under the day's overcast
		# (pass 608) the alley once the painting is done: 'She put the brush in the jar of medium. She picked up the cedar from the milk crate. She put the cedar back in the canvas bag with the brush. She picked up the bag' (ch14_figure n32) — ch14 from n33, ch16_aud, ch18_stick
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# (pass 608) the four bowls and the notebook reach the alley on the first of September
		# (ch20); they stood on its asphalt and its crate through ch14, ch16 and ch18
		"strip": ["Cedar_Bowl_", "Kai_Notebook", "Carved_Cedar", "Canvas_Bag", "Paint_Brush", "Key", "Fill"],
		# The alley behind the store (godot z∈[-9,-12]): the MURAL
		# WALL with the painted three-foot face (godot -0.8,-12,
		# hair to waist height), the dumpster (2.4,-10.2), Lena's
		# crate, the back door behind camera. Camera near the back
		# door looking NW so the face fills frame-left.
		"camera_origin": Vector3(0.8, 1.60, -9.5),
		"camera_rotation": Vector3(-0.02, 0.58, 0.0),
		"fov": 58.0,
		# (2026-11-12, pass 350) the Oregon coast under cloud: every alley scene
		# is first light, dusk or rain ("the gray-blue of late August on the
		# Oregon coast at the hour before the sun", "dim — rain on the asphalt",
		# "the gray-blue going to dark"); it took the bookstore's clear blue.
		"env": {"sky_top": Color(0.05, 0.07, 0.13, 1), "sky_horizon": Color(0.14, 0.16, 0.22, 1),
			"ground_horizon": Color(0.08, 0.09, 0.11, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.34, 0.38, 0.50, 1), "ambient_energy": 0.38, "fog_color": Color(0.10, 0.12, 0.16, 1)},
		"suppress_input": true,
	},
	"salty_tome_arrive": {
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# (pass 378) vol 7 ch20, 6:43: "The seven of them got out." The plain
		# alley's vantage with ch20's things in it — the four bowls on the
		# crate (the plain alley has ch21's, on the asphalt), the cedar, the
		# notebook, Petra's thermos by the dumpster, the wagon and the trucks
		# past the mouth. No figures: all seven are walking in these lines.
		"camera_origin": Vector3(0.8, 1.60, -9.5),
		"camera_rotation": Vector3(-0.02, 0.58, 0.0),
		"fov": 58.0,
		"env": {"sky_top": Color(0.40, 0.45, 0.52, 1), "sky_horizon": Color(0.64, 0.67, 0.70, 1),
			"ground_horizon": Color(0.36, 0.38, 0.40, 1), "ground_bottom": Color(0.16, 0.17, 0.18, 1),
			"ambient_color": Color(0.70, 0.73, 0.78, 1), "ambient_energy": 0.85, "fog_color": Color(0.56, 0.60, 0.64, 1)},
		"strip": ["Brush_Jar", "Paint_Brush", "Alley_Coffee_Cup", "Canvas_Bag", "Cedar_Bowl_", "Carved_Cedar", "Alley_Crow", "HP_Alley_Crow", "View_W_Parked_Car_"],
		"suppress_input": true,
	},
	"salty_tome_arrive_bowls": {
		# (pass 604) ch20 n13-21: 'She took the four bowls out one at a time and arranged them on the crate' — the four and Tem's open box; the cedar and the notebook come at n22
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# (pass 378) vol 7 ch20, 6:43: "The seven of them got out." The plain
		# alley's vantage with ch20's things in it — the four bowls on the
		# crate (the plain alley has ch21's, on the asphalt), the cedar, the
		# notebook, Petra's thermos by the dumpster, the wagon and the trucks
		# past the mouth. No figures: all seven are walking in these lines.
		"camera_origin": Vector3(0.8, 1.60, -9.5),
		"camera_rotation": Vector3(-0.02, 0.58, 0.0),
		"fov": 58.0,
		"env": {"sky_top": Color(0.40, 0.45, 0.52, 1), "sky_horizon": Color(0.64, 0.67, 0.70, 1),
			"ground_horizon": Color(0.36, 0.38, 0.40, 1), "ground_bottom": Color(0.16, 0.17, 0.18, 1),
			"ambient_color": Color(0.70, 0.73, 0.78, 1), "ambient_energy": 0.85, "fog_color": Color(0.56, 0.60, 0.64, 1)},
		"strip": ["Brush_Jar", "Paint_Brush", "Alley_Coffee_Cup", "Canvas_Bag", "Cedar_Bowl_", "Carved_Cedar", "Alley_Crow", "HP_Alley_Crow", "View_W_Parked_Car_", "Ch20_Cedar_Bell", "Kai_Notebook"],
		"suppress_input": true,
	},
	"salty_tome_arrive_empty": {
		# (pass 604) ch20 n0-12, before the bowls: 'Lena went to the milk crate at the foot of the wall' (n9) — the crate is BARE until Tem kneels at it (n12-13); no box, no bowls, no cedar, no notebook
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# (pass 378) vol 7 ch20, 6:43: "The seven of them got out." The plain
		# alley's vantage with ch20's things in it — the four bowls on the
		# crate (the plain alley has ch21's, on the asphalt), the cedar, the
		# notebook, Petra's thermos by the dumpster, the wagon and the trucks
		# past the mouth. No figures: all seven are walking in these lines.
		"camera_origin": Vector3(0.8, 1.60, -9.5),
		"camera_rotation": Vector3(-0.02, 0.58, 0.0),
		"fov": 58.0,
		"env": {"sky_top": Color(0.40, 0.45, 0.52, 1), "sky_horizon": Color(0.64, 0.67, 0.70, 1),
			"ground_horizon": Color(0.36, 0.38, 0.40, 1), "ground_bottom": Color(0.16, 0.17, 0.18, 1),
			"ambient_color": Color(0.70, 0.73, 0.78, 1), "ambient_energy": 0.85, "fog_color": Color(0.56, 0.60, 0.64, 1)},
		"strip": ["Brush_Jar", "Paint_Brush", "Alley_Coffee_Cup", "Canvas_Bag", "Cedar_Bowl_", "Carved_Cedar", "Alley_Crow", "HP_Alley_Crow", "View_W_Parked_Car_", "Ch20_Bowl_", "Ch20_Cedar_Bell", "Kai_Notebook", "Wall_Box_"],
		"suppress_input": true,
	},
	"salty_tome_gather": {
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# (pass 373) vol 7 ch20, 6:59 to 7:15: the alley's own vantage with
		# the seventeen who are at the wall by then (parts tagged
		# `__salty_tome_gather__salty_tome_vigil`), Petra's thermos and mugs
		# by the dumpster, the bowls on the crate. Its frames are its own
		# (`…__salty_tome_gather`): the plain alley's are authored for an
		# empty alley.
		"camera_origin": Vector3(0.8, 1.60, -9.5),
		"camera_rotation": Vector3(-0.02, 0.58, 0.0),
		"fov": 58.0,
		"env": {"sky_top": Color(0.40, 0.45, 0.52, 1), "sky_horizon": Color(0.64, 0.67, 0.70, 1),
			"ground_horizon": Color(0.36, 0.38, 0.40, 1), "ground_bottom": Color(0.16, 0.17, 0.18, 1),
			"ambient_color": Color(0.70, 0.73, 0.78, 1), "ambient_energy": 0.85, "fog_color": Color(0.56, 0.60, 0.64, 1)},
		"strip": ["Brush_Jar", "Paint_Brush", "Alley_Coffee_Cup", "Canvas_Bag", "Cedar_Bowl_", "Carved_Cedar", "Alley_Crow", "HP_Alley_Crow", "View_W_Parked_Car_"],
		"suppress_input": true,
	},
	"salty_tome_gather_held": {
		# (pass 604; from n52 since pass 619) ch20 n52-62: 'She bent down. She picked up the bowl in both hands' (n51) — Marit's bowl has left the crate; the three stay
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# (pass 373) vol 7 ch20, 6:59 to 7:15: the alley's own vantage with
		# the seventeen who are at the wall by then (parts tagged
		# `__salty_tome_gather__salty_tome_vigil`), Petra's thermos and mugs
		# by the dumpster, the bowls on the crate. Its frames are its own
		# (`…__salty_tome_gather`): the plain alley's are authored for an
		# empty alley.
		"camera_origin": Vector3(0.8, 1.60, -9.5),
		"camera_rotation": Vector3(-0.02, 0.58, 0.0),
		"fov": 58.0,
		"env": {"sky_top": Color(0.40, 0.45, 0.52, 1), "sky_horizon": Color(0.64, 0.67, 0.70, 1),
			"ground_horizon": Color(0.36, 0.38, 0.40, 1), "ground_bottom": Color(0.16, 0.17, 0.18, 1),
			"ambient_color": Color(0.70, 0.73, 0.78, 1), "ambient_energy": 0.85, "fog_color": Color(0.56, 0.60, 0.64, 1)},
		"strip": ["Brush_Jar", "Paint_Brush", "Alley_Coffee_Cup", "Canvas_Bag", "Cedar_Bowl_", "Carved_Cedar", "Alley_Crow", "HP_Alley_Crow", "View_W_Parked_Car_"],
		"suppress_input": true,
	},
	"salty_tome_vigil": {
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# (pass 373) vol 7 ch20 from 7:15: "the alley was — Tem registered,
		# standing back — full. Perhaps thirty people." Thirty-six figures.
		# The vantage is Tem's: "She stood at the entrance of the alley with
		# the wagon and watched" — from the entrance down the alley, over
		# the town's backs to the face.
		"camera_origin": Vector3(-5.15, 1.95, -9.75),
		"camera_rotation": Vector3(-0.020, -1.174, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.45, 0.52, 1), "sky_horizon": Color(0.64, 0.67, 0.70, 1),
			"ground_horizon": Color(0.36, 0.38, 0.40, 1), "ground_bottom": Color(0.16, 0.17, 0.18, 1),
			"ambient_color": Color(0.70, 0.73, 0.78, 1), "ambient_energy": 0.85, "fog_color": Color(0.56, 0.60, 0.64, 1)},
		"strip": ["Brush_Jar", "Paint_Brush", "Alley_Coffee_Cup", "Canvas_Bag", "Cedar_Bowl_", "Carved_Cedar", "Alley_Crow", "HP_Alley_Crow", "Alley_Glasses", "Alley_Newspaper", "View_W_Parked_Car_"],
		"suppress_input": true,
	},
	"salty_tome_leaving": {
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# (pass 374) vol 7 ch21, 10:45: "The crowd in the alley had been at the
		# wall for nearly two hours when the leaving began." The vigil's crowd
		# less the first to go; Marit "seated on the milk crate with her bowl
		# in her lap", Per behind her. Tem is at the entrance for the whole
		# chapter ("She crossed from the wall to Tem at the entrance of the
		# alley"): the vigil's vantage.
		"camera_origin": Vector3(-5.15, 1.95, -9.75),
		"camera_rotation": Vector3(-0.020, -1.174, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.45, 0.52, 1), "sky_horizon": Color(0.64, 0.67, 0.70, 1),
			"ground_horizon": Color(0.36, 0.38, 0.40, 1), "ground_bottom": Color(0.16, 0.17, 0.18, 1),
			"ambient_color": Color(0.70, 0.73, 0.78, 1), "ambient_energy": 0.85, "fog_color": Color(0.56, 0.60, 0.64, 1)},
		"strip": ["Brush_Jar", "Paint_Brush", "Alley_Coffee_Cup", "Canvas_Bag", "Cedar_Bowl_", "Carved_Cedar", "Alley_Crow", "HP_Alley_Crow", "Alley_Glasses", "Alley_Newspaper", "View_W_Parked_Car_", "Kai_Notebook"],
		"suppress_input": true,
	},
	"salty_tome_thinning": {
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# (pass 374) vol 7 ch21, 11:00: Marit and Per gone, the crowd thinner;
		# Roy and Aud at the wall, "Olaus's bowl in the canvas bag at his feet"
		"camera_origin": Vector3(-5.15, 1.95, -9.75),
		"camera_rotation": Vector3(-0.020, -1.174, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.45, 0.52, 1), "sky_horizon": Color(0.64, 0.67, 0.70, 1),
			"ground_horizon": Color(0.36, 0.38, 0.40, 1), "ground_bottom": Color(0.16, 0.17, 0.18, 1),
			"ambient_color": Color(0.70, 0.73, 0.78, 1), "ambient_energy": 0.85, "fog_color": Color(0.56, 0.60, 0.64, 1)},
		"strip": ["Brush_Jar", "Paint_Brush", "Alley_Coffee_Cup", "Canvas_Bag", "Cedar_Bowl_", "Carved_Cedar", "Alley_Crow", "HP_Alley_Crow", "Alley_Glasses", "Alley_Newspaper", "View_W_Parked_Car_", "Kai_Notebook"],
		"suppress_input": true,
	},
	"salty_tome_twelve": {
		"scene": "res://scenes/locales/salty_tome_interior.tscn",
		"requires_glb": "res://assets/3d/locales/salty_tome_interior.glb",
		# (pass 374) vol 7 ch21, 11:30: "The crowd had thinned to perhaps
		# twelve people, mostly older townspeople" — at the wall now; Lena,
		# Finn with the crow, Kai; Greta and Hans at the van's open back door
		# on the street
		"camera_origin": Vector3(-5.15, 1.95, -9.75),
		"camera_rotation": Vector3(-0.020, -1.174, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.45, 0.52, 1), "sky_horizon": Color(0.64, 0.67, 0.70, 1),
			"ground_horizon": Color(0.36, 0.38, 0.40, 1), "ground_bottom": Color(0.16, 0.17, 0.18, 1),
			"ambient_color": Color(0.70, 0.73, 0.78, 1), "ambient_energy": 0.85, "fog_color": Color(0.56, 0.60, 0.64, 1)},
		"strip": ["Brush_Jar", "Paint_Brush", "Alley_Coffee_Cup", "Canvas_Bag", "Cedar_Bowl_", "Carved_Cedar", "Alley_Crow", "HP_Alley_Crow", "Alley_Glasses", "Alley_Newspaper", "View_W_Parked_Car_", "Kai_Notebook"],
		"suppress_input": true,
	},
	"hans_bakery_back_kitchen": {
		"scene": "res://scenes/locales/hans_bakery_back_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/hans_bakery_back_kitchen.glb",
		# DRAFT 6 (2026-11-10): THE MAIN ROOM (the id is historical: 664 of
		# its 695 lines are at the dining table, not in a back kitchen).
		# godot x in [-4.5,4.5], z from +4.4 (the street wall: the belled
		# door, the front window, the front counter) to -7.6 (the
		# kitchenette wall, the wedding photograph, the doorway to the back
		# kitchen at x 3.05). The dining table mid-room (godot 0,-1.8..-5.2),
		# the worktable in the E aisle, the cooling rack table on the E
		# wall, the Hemlock window and the back door W. Camera SE, just W of
		# the cooling rack table, looking NW across the dining table.
		"camera_origin": Vector3(3.20, 1.62, -0.90),
		"camera_rotation": Vector3(-0.093, deg_to_rad(46.6), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"hans_bakery_bowls": {
		# (pass 406) ch17, Aria: "The four bowls were on the table … Roy's at the head, Marit's
		# beside it, then the substrate-bowl, then Marina's grandfather's bowl".
		"scene": "res://scenes/locales/hans_bakery_back_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/hans_bakery_back_kitchen.glb",
		# DRAFT 6 (2026-11-10): THE MAIN ROOM (the id is historical: 664 of
		# its 695 lines are at the dining table, not in a back kitchen).
		# godot x in [-4.5,4.5], z from +4.4 (the street wall: the belled
		# door, the front window, the front counter) to -7.6 (the
		# kitchenette wall, the wedding photograph, the doorway to the back
		# kitchen at x 3.05). The dining table mid-room (godot 0,-1.8..-5.2),
		# the worktable in the E aisle, the cooling rack table on the E
		# wall, the Hemlock window and the back door W. Camera SE, just W of
		# the cooling rack table, looking NW across the dining table.
		"camera_origin": Vector3(3.20, 1.62, -0.90),
		"camera_rotation": Vector3(-0.093, deg_to_rad(46.6), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"hans_bakery_bowls_crow": {
		# ch17 n76-87: Kai's crow walks to the substrate-bowl and stands on its rim (the builder's Crow_Live)
		# (pass 406) ch17, Aria: "The four bowls were on the table … Roy's at the head, Marit's
		# beside it, then the substrate-bowl, then Marina's grandfather's bowl".
		"scene": "res://scenes/locales/hans_bakery_back_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/hans_bakery_back_kitchen.glb",
		# DRAFT 6 (2026-11-10): THE MAIN ROOM (the id is historical: 664 of
		# its 695 lines are at the dining table, not in a back kitchen).
		# godot x in [-4.5,4.5], z from +4.4 (the street wall: the belled
		# door, the front window, the front counter) to -7.6 (the
		# kitchenette wall, the wedding photograph, the doorway to the back
		# kitchen at x 3.05). The dining table mid-room (godot 0,-1.8..-5.2),
		# the worktable in the E aisle, the cooling rack table on the E
		# wall, the Hemlock window and the back door W. Camera SE, just W of
		# the cooling rack table, looking NW across the dining table.
		"camera_origin": Vector3(3.20, 1.62, -0.90),
		"camera_rotation": Vector3(-0.093, deg_to_rad(46.6), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"hans_bakery_sunday": {
		# (pass 406) ch17's Sunday: the brioche "made specifically for today", the press, the box
		# "on the long table at the end nearest the back door" (the bowls still in it).
		"scene": "res://scenes/locales/hans_bakery_back_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/hans_bakery_back_kitchen.glb",
		# DRAFT 6 (2026-11-10): THE MAIN ROOM (the id is historical: 664 of
		# its 695 lines are at the dining table, not in a back kitchen).
		# godot x in [-4.5,4.5], z from +4.4 (the street wall: the belled
		# door, the front window, the front counter) to -7.6 (the
		# kitchenette wall, the wedding photograph, the doorway to the back
		# kitchen at x 3.05). The dining table mid-room (godot 0,-1.8..-5.2),
		# the worktable in the E aisle, the cooling rack table on the E
		# wall, the Hemlock window and the back door W. Camera SE, just W of
		# the cooling rack table, looking NW across the dining table.
		"camera_origin": Vector3(3.20, 1.62, -0.90),
		"camera_rotation": Vector3(-0.093, deg_to_rad(46.6), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"hans_bakery_sunday_cut": {
		# (pass 597) the same table after Cale cuts the brioche (vol7 ch17_bakery n116-117 'He cut ten pieces ... Cale passed the pieces around'; ch17_roy n22 'The brioche is cut'): the heel, the crumbs and the knife on the board
		# (pass 406) ch17's Sunday: the brioche "made specifically for today", the press, the box
		# "on the long table at the end nearest the back door" (the bowls still in it).
		"scene": "res://scenes/locales/hans_bakery_back_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/hans_bakery_back_kitchen.glb",
		# DRAFT 6 (2026-11-10): THE MAIN ROOM (the id is historical: 664 of
		# its 695 lines are at the dining table, not in a back kitchen).
		# godot x in [-4.5,4.5], z from +4.4 (the street wall: the belled
		# door, the front window, the front counter) to -7.6 (the
		# kitchenette wall, the wedding photograph, the doorway to the back
		# kitchen at x 3.05). The dining table mid-room (godot 0,-1.8..-5.2),
		# the worktable in the E aisle, the cooling rack table on the E
		# wall, the Hemlock window and the back door W. Camera SE, just W of
		# the cooling rack table, looking NW across the dining table.
		"camera_origin": Vector3(3.20, 1.62, -0.90),
		"camera_rotation": Vector3(-0.093, deg_to_rad(46.6), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"hans_bakery_sunday_roy": {
		# (pass 604) ch17_roy n29 on: 'He set the wooden box on the table at the head opposite Hans' — Roy's box at his place (Roys_Box_*); the box lines before it are Roy at the door with it against his hip
		# (pass 597) the same table after Cale cuts the brioche (vol7 ch17_bakery n116-117 'He cut ten pieces ... Cale passed the pieces around'; ch17_roy n22 'The brioche is cut'): the heel, the crumbs and the knife on the board
		# (pass 406) ch17's Sunday: the brioche "made specifically for today", the press, the box
		# "on the long table at the end nearest the back door" (the bowls still in it).
		"scene": "res://scenes/locales/hans_bakery_back_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/hans_bakery_back_kitchen.glb",
		# DRAFT 6 (2026-11-10): THE MAIN ROOM (the id is historical: 664 of
		# its 695 lines are at the dining table, not in a back kitchen).
		# godot x in [-4.5,4.5], z from +4.4 (the street wall: the belled
		# door, the front window, the front counter) to -7.6 (the
		# kitchenette wall, the wedding photograph, the doorway to the back
		# kitchen at x 3.05). The dining table mid-room (godot 0,-1.8..-5.2),
		# the worktable in the E aisle, the cooling rack table on the E
		# wall, the Hemlock window and the back door W. Camera SE, just W of
		# the cooling rack table, looking NW across the dining table.
		"camera_origin": Vector3(3.20, 1.62, -0.90),
		"camera_rotation": Vector3(-0.093, deg_to_rad(46.6), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"hans_bakery_breakfast": {
		# (pass 406) ch15's Saturday breakfast: "coffee in a press for the table", the basket of
		# brötchen "in the center of the table", the plum preserves, the butter.
		"scene": "res://scenes/locales/hans_bakery_back_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/hans_bakery_back_kitchen.glb",
		# DRAFT 6 (2026-11-10): THE MAIN ROOM (the id is historical: 664 of
		# its 695 lines are at the dining table, not in a back kitchen).
		# godot x in [-4.5,4.5], z from +4.4 (the street wall: the belled
		# door, the front window, the front counter) to -7.6 (the
		# kitchenette wall, the wedding photograph, the doorway to the back
		# kitchen at x 3.05). The dining table mid-room (godot 0,-1.8..-5.2),
		# the worktable in the E aisle, the cooling rack table on the E
		# wall, the Hemlock window and the back door W. Camera SE, just W of
		# the cooling rack table, looking NW across the dining table.
		"camera_origin": Vector3(3.20, 1.62, -0.90),
		"camera_rotation": Vector3(-0.093, deg_to_rad(46.6), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"hans_bakery_ovens": {
		"scene": "res://scenes/locales/hans_bakery_back_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/hans_bakery_back_kitchen.glb",
		# (draft 6, 2026-11-10) THE BACK KITCHEN, vol7 ch10: "Per was at the
		# back kitchen ... at the floured board ... Hans was at the stove. He
		# had two trays out of the oven." North of the main room through the
		# doorway (godot x in [-0.9,4.5], z -7.6..-12.4): the stove on the N
		# wall, the island (the board W, the trays E), the deck oven and the
		# proofer NE, the bench by the door with Per's box. Camera just
		# inside the doorway looking NW. Markers suffixed __hans_bakery_ovens.
		"camera_origin": Vector3(3.40, 1.62, -8.15),
		"camera_rotation": Vector3(-0.09, 0.70, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"hans_bakery_back_door": {
		"scene": "res://scenes/locales/hans_bakery_back_kitchen.tscn",
		"requires_glb": "res://assets/3d/locales/hans_bakery_back_kitchen.glb",
		# (pass 69, 2026-10-11) vol7 ch18 Stick: "Eight twelve at the back door
		# of the bakery" — the door cut in the W wall north of the Hemlock window
		# (blender y 5.6; godot z -5.6), the gravel side lot with Finn's truck,
		# Hemlock Street and the wagon at the curb beyond. Camera on the gravel north
		# of the stoop looking S at the door, the truck at right (the first camera
		# stood inside the truck once the truck moved). Markers suffixed
		# __hans_bakery_back_door.
		"camera_origin": Vector3(-6.80, 1.60, -9.60),
		"camera_rotation": Vector3(-0.112, -2.698, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.46, 0.56, 0.72, 1), "sky_horizon": Color(0.80, 0.82, 0.80, 1),
			"ground_horizon": Color(0.40, 0.42, 0.36, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.78, 0.80, 0.80, 1), "ambient_energy": 0.85, "fog_color": Color(0.76, 0.78, 0.78, 1)},
		"suppress_input": true,
	},
	"daily_grind_interior": {
		"scene": "res://scenes/locales/daily_grind_interior.tscn",
		"requires_glb": "res://assets/3d/locales/daily_grind_interior.glb",
		# DRAFT 3 (2026-10-10): the corner storefront on Main, 12 x 10 m
		# (godot x in [-6,6], z in [0,-10], pressed tin at 3.6), glass on
		# the S (Main) and W (cross street) walls. The bar runs along the
		# back facing the front window: pastry case, register, the two-group
		# machine with the milk pitchers, the hand-off; the back bar, shelves
		# and chalkboard behind. Camera from by the window bar, past the
		# round tables to the bar; the corner table is behind-left of it.
		"camera_origin": Vector3(-3.40, 1.65, -1.30),
		"camera_rotation": Vector3(-0.032, -0.688, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"daily_grind_interior_table": {
		# (pass 582) Friday afternoon: Kai's laptop and phone on the corner table, the two coffees, Finn's duffel on the floor
		"scene": "res://scenes/locales/daily_grind_interior.tscn",
		"requires_glb": "res://assets/3d/locales/daily_grind_interior.glb",
		# DRAFT 3 (2026-10-10): the corner storefront on Main, 12 x 10 m
		# (godot x in [-6,6], z in [0,-10], pressed tin at 3.6), glass on
		# the S (Main) and W (cross street) walls. The bar runs along the
		# back facing the front window: pastry case, register, the two-group
		# machine with the milk pitchers, the hand-off; the back bar, shelves
		# and chalkboard behind. Camera from by the window bar, past the
		# round tables to the bar; the corner table is behind-left of it.
		"camera_origin": Vector3(-3.40, 1.65, -1.30),
		"camera_rotation": Vector3(-0.032, -0.688, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"daily_grind_interior_wren": {
		# (pass 582) Friday at six-eleven: Wren's hot chocolate, her paperback and her notebook; the corner table otherwise bare
		"scene": "res://scenes/locales/daily_grind_interior.tscn",
		"requires_glb": "res://assets/3d/locales/daily_grind_interior.glb",
		# DRAFT 3 (2026-10-10): the corner storefront on Main, 12 x 10 m
		# (godot x in [-6,6], z in [0,-10], pressed tin at 3.6), glass on
		# the S (Main) and W (cross street) walls. The bar runs along the
		# back facing the front window: pastry case, register, the two-group
		# machine with the milk pitchers, the hand-off; the back bar, shelves
		# and chalkboard behind. Camera from by the window bar, past the
		# round tables to the bar; the corner table is behind-left of it.
		"camera_origin": Vector3(-3.40, 1.65, -1.30),
		"camera_rotation": Vector3(-0.032, -0.688, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"chillwave_interior": {
		"scene": "res://scenes/locales/chillwave_interior.tscn",
		"requires_glb": "res://assets/3d/locales/chillwave_interior.glb",
		# ChillWave — Cale's slowstick shop 7×8 (godot x∈[-3.5,3.5],
		# z∈[0,-8], ceil 2.8; 2026-08 re-theme — was wrongly a cocktail
		# lounge). Counter + service bell + paperback (godot -1.1,-3.1),
		# cedar display shelves W/E, bell over the door, partition
		# doorway at (1.9,-4.6) into the back room (inventory shelves,
		# workbench, crate, the three-slot stick box). Camera just
		# inside the door looking N past the counter to the doorway.
		"camera_origin": Vector3(1.2, 1.65, -0.8),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"chillwave_backroom": {
		"scene": "res://scenes/locales/chillwave_interior.tscn",
		"requires_glb": "res://assets/3d/locales/chillwave_interior.glb",
		# The back of ChillWave — where the inventory lives: cedar
		# shelves N/W with brass letter tabs, Cale's workbench E
		# (soldering iron, transformer, LED strip, task lamp), the
		# crate by the doorway, the three-slot stick box on its table
		# (godot -2.4,-5.2). (pass 337, 2026-11-11) 7 x 5.4 now: the two
		# chairs of the conversation (hers, folding, its back to the
		# bench at godot 1.85,-6.15; his facing her), the stick box ON
		# the bench behind her, the transformer on the wall, a free-
		# standing shelf row at z -8.1. Camera at the west shelves
		# looking east: both chairs, the bench, the rows at frame left.
		"camera_origin": Vector3(-1.9, 1.60, -5.5),
		"camera_rotation": Vector3(-0.06, -1.352, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"lena_studio": {
		"scene": "res://scenes/locales/lena_studio.tscn",
		"requires_glb": "res://assets/3d/locales/lena_studio.glb",
		# (2026-10-10) vol7 ch3: "a back room behind the Daily Grind ...
		# Twelve by sixteen. One north window. A sink. Cold concrete" — the
		# 3.66 x 4.88 m studio (godot x 0..3.66, z 0..-4.88). From inside the
		# alley door, NW: the six-by-eight canvas on the W wall, the north
		# window, the wool rug, the table's corner at right.
		"camera_origin": Vector3(2.60, 1.60, -0.45),
		"camera_rotation": Vector3(-0.092, 0.844, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"lena_apartment": {
		"scene": "res://scenes/locales/lena_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/lena_apartment.glb",
		# (2026-11-10: this comment still described the 5 x 5 dorm studio.)
		# A one-bedroom over the Salty Tome, 7 x 6.6 (godot x∈[-3.5,3.5],
		# z∈[0,-6.6], ceil 2.6): the front door in the S wall; the kitchen
		# down the W wall behind its own partition (godot x -0.1) with a
		# cased doorway; the front room E of it — the window chair, the
		# easel in the SE corner, the bathroom door in the E wall; behind
		# the partition at godot z -3.6 the bedroom (W) and the couch nook
		# (E) with its two back windows. Camera in the front room looking
		# NW through the kitchen doorway: the table, the counter, the
		# mural window; the bedroom door and her pinned studies beside it.
		"camera_origin": Vector3(1.5, 1.58, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		# (pass 577) rain-light: the week is rain in every day scene that names the weather
		"env": {"sky_top": Color(0.52, 0.56, 0.62, 1), "sky_horizon": Color(0.72, 0.75, 0.78, 1),
			"ground_horizon": Color(0.50, 0.52, 0.54, 1), "ground_bottom": Color(0.22, 0.23, 0.25, 1),
			"ambient_color": Color(0.66, 0.69, 0.76, 1), "ambient_energy": 0.62, "fog_color": Color(0.52, 0.55, 0.60, 1)},
		"suppress_input": true,
	},
	"lena_apartment_bedroom": {
		# (pass 578) THE BEDROOM: three chapters open in Lena's bed and played on the front room
		"scene": "res://scenes/locales/lena_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/lena_apartment.glb",
		# (2026-11-10: this comment still described the 5 x 5 dorm studio.)
		# A one-bedroom over the Salty Tome, 7 x 6.6 (godot x∈[-3.5,3.5],
		# z∈[0,-6.6], ceil 2.6): the front door in the S wall; the kitchen
		# down the W wall behind its own partition (godot x -0.1) with a
		# cased doorway; the front room E of it — the window chair, the
		# easel in the SE corner, the bathroom door in the E wall; behind
		# the partition at godot z -3.6 the bedroom (W) and the couch nook
		# (E) with its two back windows. Camera in the front room looking
		# NW through the kitchen doorway: the table, the counter, the
		# mural window; the bedroom door and her pinned studies beside it.
		# (pass 578) THE BEDROOM (godot x -3.4..-0.83, z -3.68..-6.5): from the corner by its
		# door, across the bed to the N wall — the headboard, the thermostat above it, the
		# window over the nightstand with the rain-light in it, the posters on the W wall.
		"camera_origin": Vector3(-1.12, 1.45, -3.98),
		"camera_rotation": Vector3(-0.17, 0.6795, 0.0),
		"fov": 62.0,
		# (pass 577) rain-light: the week is rain in every day scene that names the weather
		"env": {"sky_top": Color(0.52, 0.56, 0.62, 1), "sky_horizon": Color(0.72, 0.75, 0.78, 1),
			"ground_horizon": Color(0.50, 0.52, 0.54, 1), "ground_bottom": Color(0.22, 0.23, 0.25, 1),
			"ambient_color": Color(0.66, 0.69, 0.76, 1), "ambient_energy": 0.62, "fog_color": Color(0.52, 0.55, 0.60, 1)},
		"suppress_input": true,
	},
	"lena_apartment_bedroom_night": {
		# (pass 579) two-something in the morning, the rain hard on the roof (ch3_studio n67): the bedroom dark, the window's night in it
		# (pass 578) THE BEDROOM: three chapters open in Lena's bed and played on the front room
		"scene": "res://scenes/locales/lena_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/lena_apartment.glb",
		# (2026-11-10: this comment still described the 5 x 5 dorm studio.)
		# A one-bedroom over the Salty Tome, 7 x 6.6 (godot x∈[-3.5,3.5],
		# z∈[0,-6.6], ceil 2.6): the front door in the S wall; the kitchen
		# down the W wall behind its own partition (godot x -0.1) with a
		# cased doorway; the front room E of it — the window chair, the
		# easel in the SE corner, the bathroom door in the E wall; behind
		# the partition at godot z -3.6 the bedroom (W) and the couch nook
		# (E) with its two back windows. Camera in the front room looking
		# NW through the kitchen doorway: the table, the counter, the
		# mural window; the bedroom door and her pinned studies beside it.
		# (pass 578) THE BEDROOM (godot x -3.4..-0.83, z -3.68..-6.5): from the corner by its
		# door, across the bed to the N wall — the headboard, the thermostat above it, the
		# window over the nightstand with the rain-light in it, the posters on the W wall.
		"camera_origin": Vector3(-1.12, 1.45, -3.98),
		"camera_rotation": Vector3(-0.17, 0.6795, 0.0),
		"fov": 62.0,
		# (pass 579) the room at two-something: a night sky in the window, a low cool ambient
		"env": {"sky_top": Color(0.05, 0.06, 0.12, 1), "sky_horizon": Color(0.16, 0.14, 0.20, 1),
			"ground_horizon": Color(0.10, 0.09, 0.11, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1),
			"ambient_color": Color(0.30, 0.32, 0.44, 1), "ambient_energy": 0.42, "fog_color": Color(0.14, 0.12, 0.18, 1)},
		"suppress_input": true,
	},
	"lena_apartment_bedroom_tem": {
		# (pass 578) Monday at six: Tem asleep beside her under the wool blanket
		# (pass 578) THE BEDROOM: three chapters open in Lena's bed and played on the front room
		"scene": "res://scenes/locales/lena_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/lena_apartment.glb",
		# (2026-11-10: this comment still described the 5 x 5 dorm studio.)
		# A one-bedroom over the Salty Tome, 7 x 6.6 (godot x∈[-3.5,3.5],
		# z∈[0,-6.6], ceil 2.6): the front door in the S wall; the kitchen
		# down the W wall behind its own partition (godot x -0.1) with a
		# cased doorway; the front room E of it — the window chair, the
		# easel in the SE corner, the bathroom door in the E wall; behind
		# the partition at godot z -3.6 the bedroom (W) and the couch nook
		# (E) with its two back windows. Camera in the front room looking
		# NW through the kitchen doorway: the table, the counter, the
		# mural window; the bedroom door and her pinned studies beside it.
		# (pass 578) THE BEDROOM (godot x -3.4..-0.83, z -3.68..-6.5): from the corner by its
		# door, across the bed to the N wall — the headboard, the thermostat above it, the
		# window over the nightstand with the rain-light in it, the posters on the W wall.
		"camera_origin": Vector3(-1.12, 1.45, -3.98),
		"camera_rotation": Vector3(-0.17, 0.6795, 0.0),
		"fov": 62.0,
		# (pass 577) rain-light: the week is rain in every day scene that names the weather
		"env": {"sky_top": Color(0.52, 0.56, 0.62, 1), "sky_horizon": Color(0.72, 0.75, 0.78, 1),
			"ground_horizon": Color(0.50, 0.52, 0.54, 1), "ground_bottom": Color(0.22, 0.23, 0.25, 1),
			"ambient_color": Color(0.66, 0.69, 0.76, 1), "ambient_energy": 0.62, "fog_color": Color(0.52, 0.55, 0.60, 1)},
		"suppress_input": true,
	},
	"lena_apartment_bedroom_tem_night": {
		# (pass 635) vol7 ch8_dark n12: 'She lay in the dark with Tem beside her and listened to the rain on the roof' — the bedroom with Tem in it, at night, the rain
		# (pass 578) Monday at six: Tem asleep beside her under the wool blanket
		# (pass 578) THE BEDROOM: three chapters open in Lena's bed and played on the front room
		"scene": "res://scenes/locales/lena_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/lena_apartment.glb",
		# (2026-11-10: this comment still described the 5 x 5 dorm studio.)
		# A one-bedroom over the Salty Tome, 7 x 6.6 (godot x∈[-3.5,3.5],
		# z∈[0,-6.6], ceil 2.6): the front door in the S wall; the kitchen
		# down the W wall behind its own partition (godot x -0.1) with a
		# cased doorway; the front room E of it — the window chair, the
		# easel in the SE corner, the bathroom door in the E wall; behind
		# the partition at godot z -3.6 the bedroom (W) and the couch nook
		# (E) with its two back windows. Camera in the front room looking
		# NW through the kitchen doorway: the table, the counter, the
		# mural window; the bedroom door and her pinned studies beside it.
		# (pass 578) THE BEDROOM (godot x -3.4..-0.83, z -3.68..-6.5): from the corner by its
		# door, across the bed to the N wall — the headboard, the thermostat above it, the
		# window over the nightstand with the rain-light in it, the posters on the W wall.
		"camera_origin": Vector3(-1.12, 1.45, -3.98),
		"camera_rotation": Vector3(-0.17, 0.6795, 0.0),
		"fov": 62.0,
		# (pass 577) rain-light: the week is rain in every day scene that names the weather
		"env": {"sky_top": Color(0.05, 0.06, 0.12, 1), "sky_horizon": Color(0.16, 0.14, 0.20, 1),
			"ground_horizon": Color(0.10, 0.09, 0.11, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1),
			"ambient_color": Color(0.30, 0.32, 0.44, 1), "ambient_energy": 0.42, "fog_color": Color(0.14, 0.12, 0.18, 1)},
		"suppress_input": true,
	},
	"lena_apartment_couch": {
		# (pass 577) ch3's morning: Tem has slept on the couch — the pillow, the blanket slept under, her cup on the end table
		"scene": "res://scenes/locales/lena_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/lena_apartment.glb",
		# (2026-11-10: this comment still described the 5 x 5 dorm studio.)
		# A one-bedroom over the Salty Tome, 7 x 6.6 (godot x∈[-3.5,3.5],
		# z∈[0,-6.6], ceil 2.6): the front door in the S wall; the kitchen
		# down the W wall behind its own partition (godot x -0.1) with a
		# cased doorway; the front room E of it — the window chair, the
		# easel in the SE corner, the bathroom door in the E wall; behind
		# the partition at godot z -3.6 the bedroom (W) and the couch nook
		# (E) with its two back windows. Camera in the front room looking
		# NW through the kitchen doorway: the table, the counter, the
		# mural window; the bedroom door and her pinned studies beside it.
		"camera_origin": Vector3(1.5, 1.58, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		# (pass 577) rain-light: the week is rain in every day scene that names the weather
		"env": {"sky_top": Color(0.52, 0.56, 0.62, 1), "sky_horizon": Color(0.72, 0.75, 0.78, 1),
			"ground_horizon": Color(0.50, 0.52, 0.54, 1), "ground_bottom": Color(0.22, 0.23, 0.25, 1),
			"ambient_color": Color(0.66, 0.69, 0.76, 1), "ambient_energy": 0.62, "fog_color": Color(0.52, 0.55, 0.60, 1)},
		"suppress_input": true,
	},
	"lena_apartment_supper": {
		# (pass 403) ch8's supper: "four bowls and four spoons … set the table"; Tem's
		# pushed "an inch away from her"; four coats, the bread.
		"scene": "res://scenes/locales/lena_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/lena_apartment.glb",
		# (2026-11-10: this comment still described the 5 x 5 dorm studio.)
		# A one-bedroom over the Salty Tome, 7 x 6.6 (godot x∈[-3.5,3.5],
		# z∈[0,-6.6], ceil 2.6): the front door in the S wall; the kitchen
		# down the W wall behind its own partition (godot x -0.1) with a
		# cased doorway; the front room E of it — the window chair, the
		# easel in the SE corner, the bathroom door in the E wall; behind
		# the partition at godot z -3.6 the bedroom (W) and the couch nook
		# (E) with its two back windows. Camera in the front room looking
		# NW through the kitchen doorway: the table, the counter, the
		# mural window; the bedroom door and her pinned studies beside it.
		"camera_origin": Vector3(1.5, 1.58, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		# (pass 577) rain-light: the week is rain in every day scene that names the weather
		"env": {"sky_top": Color(0.52, 0.56, 0.62, 1), "sky_horizon": Color(0.72, 0.75, 0.78, 1),
			"ground_horizon": Color(0.50, 0.52, 0.54, 1), "ground_bottom": Color(0.22, 0.23, 0.25, 1),
			"ambient_color": Color(0.66, 0.69, 0.76, 1), "ambient_energy": 0.62, "fog_color": Color(0.52, 0.55, 0.60, 1)},
		"suppress_input": true,
	},
	"lena_apartment_ch8": {
		# (pass 403) ch8's evening before supper: "Four hooks, four coats" (la_coats4), the
		# bread on the board (la_bread).
		"scene": "res://scenes/locales/lena_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/lena_apartment.glb",
		# (2026-11-10: this comment still described the 5 x 5 dorm studio.)
		# A one-bedroom over the Salty Tome, 7 x 6.6 (godot x∈[-3.5,3.5],
		# z∈[0,-6.6], ceil 2.6): the front door in the S wall; the kitchen
		# down the W wall behind its own partition (godot x -0.1) with a
		# cased doorway; the front room E of it — the window chair, the
		# easel in the SE corner, the bathroom door in the E wall; behind
		# the partition at godot z -3.6 the bedroom (W) and the couch nook
		# (E) with its two back windows. Camera in the front room looking
		# NW through the kitchen doorway: the table, the counter, the
		# mural window; the bedroom door and her pinned studies beside it.
		"camera_origin": Vector3(1.5, 1.58, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		# (pass 577) rain-light: the week is rain in every day scene that names the weather
		"env": {"sky_top": Color(0.52, 0.56, 0.62, 1), "sky_horizon": Color(0.72, 0.75, 0.78, 1),
			"ground_horizon": Color(0.50, 0.52, 0.54, 1), "ground_bottom": Color(0.22, 0.23, 0.25, 1),
			"ambient_color": Color(0.66, 0.69, 0.76, 1), "ambient_energy": 0.62, "fog_color": Color(0.52, 0.55, 0.60, 1)},
		"suppress_input": true,
	},
	"lena_apartment_ch8_sweater": {
		# (pass 494) Lena's ch8 evening once Kai has taken the wool sweater off ("He took the wool sweater off and hung it over the back of the kitchen chair", vol7 ch8_kitchen n6, an inline [view:]): the sweater on the west chair through supper and the night (parts tagged __la_sweater)
		# (pass 403) ch8's evening before supper: "Four hooks, four coats" (la_coats4), the
		# bread on the board (la_bread).
		"scene": "res://scenes/locales/lena_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/lena_apartment.glb",
		# (2026-11-10: this comment still described the 5 x 5 dorm studio.)
		# A one-bedroom over the Salty Tome, 7 x 6.6 (godot x∈[-3.5,3.5],
		# z∈[0,-6.6], ceil 2.6): the front door in the S wall; the kitchen
		# down the W wall behind its own partition (godot x -0.1) with a
		# cased doorway; the front room E of it — the window chair, the
		# easel in the SE corner, the bathroom door in the E wall; behind
		# the partition at godot z -3.6 the bedroom (W) and the couch nook
		# (E) with its two back windows. Camera in the front room looking
		# NW through the kitchen doorway: the table, the counter, the
		# mural window; the bedroom door and her pinned studies beside it.
		"camera_origin": Vector3(1.5, 1.58, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		# (pass 577) rain-light: the week is rain in every day scene that names the weather
		"env": {"sky_top": Color(0.52, 0.56, 0.62, 1), "sky_horizon": Color(0.72, 0.75, 0.78, 1),
			"ground_horizon": Color(0.50, 0.52, 0.54, 1), "ground_bottom": Color(0.22, 0.23, 0.25, 1),
			"ambient_color": Color(0.66, 0.69, 0.76, 1), "ambient_energy": 0.62, "fog_color": Color(0.52, 0.55, 0.60, 1)},
		"suppress_input": true,
	},
	"lena_apartment_letter": {
		# (pass 403) ch6's Sunday: the letter to Jorgen on the kitchen table — "sat at the
		# kitchen table with the cup and a sheet of paper and a pen" — until she slides it
		# into the drawer.
		"scene": "res://scenes/locales/lena_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/lena_apartment.glb",
		# (2026-11-10: this comment still described the 5 x 5 dorm studio.)
		# A one-bedroom over the Salty Tome, 7 x 6.6 (godot x∈[-3.5,3.5],
		# z∈[0,-6.6], ceil 2.6): the front door in the S wall; the kitchen
		# down the W wall behind its own partition (godot x -0.1) with a
		# cased doorway; the front room E of it — the window chair, the
		# easel in the SE corner, the bathroom door in the E wall; behind
		# the partition at godot z -3.6 the bedroom (W) and the couch nook
		# (E) with its two back windows. Camera in the front room looking
		# NW through the kitchen doorway: the table, the counter, the
		# mural window; the bedroom door and her pinned studies beside it.
		"camera_origin": Vector3(1.5, 1.58, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		# (pass 577) rain-light: the week is rain in every day scene that names the weather
		"env": {"sky_top": Color(0.52, 0.56, 0.62, 1), "sky_horizon": Color(0.72, 0.75, 0.78, 1),
			"ground_horizon": Color(0.50, 0.52, 0.54, 1), "ground_bottom": Color(0.22, 0.23, 0.25, 1),
			"ambient_color": Color(0.66, 0.69, 0.76, 1), "ambient_energy": 0.62, "fog_color": Color(0.52, 0.55, 0.60, 1)},
		"suppress_input": true,
	},
	"lena_apartment_hexagon": {
		# (pass 400) lena_apartment with the hexagon on her kitchen table (parts
		# tagged __lena_apartment_hexagon): vol 7 ch12, "He laid the eight pieces on
		# her kitchen table". Every other chapter in the room sees the table without it.
		"scene": "res://scenes/locales/lena_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/lena_apartment.glb",
		# (2026-11-10: this comment still described the 5 x 5 dorm studio.)
		# A one-bedroom over the Salty Tome, 7 x 6.6 (godot x∈[-3.5,3.5],
		# z∈[0,-6.6], ceil 2.6): the front door in the S wall; the kitchen
		# down the W wall behind its own partition (godot x -0.1) with a
		# cased doorway; the front room E of it — the window chair, the
		# easel in the SE corner, the bathroom door in the E wall; behind
		# the partition at godot z -3.6 the bedroom (W) and the couch nook
		# (E) with its two back windows. Camera in the front room looking
		# NW through the kitchen doorway: the table, the counter, the
		# mural window; the bedroom door and her pinned studies beside it.
		"camera_origin": Vector3(1.5, 1.58, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		# (pass 577) rain-light: the week is rain in every day scene that names the weather
		"env": {"sky_top": Color(0.52, 0.56, 0.62, 1), "sky_horizon": Color(0.72, 0.75, 0.78, 1),
			"ground_horizon": Color(0.50, 0.52, 0.54, 1), "ground_bottom": Color(0.22, 0.23, 0.25, 1),
			"ambient_color": Color(0.66, 0.69, 0.76, 1), "ambient_energy": 0.62, "fog_color": Color(0.52, 0.55, 0.60, 1)},
		"suppress_input": true,
	},
	"lena_apartment_night": {
		"scene": "res://scenes/locales/lena_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/lena_apartment.glb",
		# (2026-10-10) THE SAME ROOM AFTER DARK: ch7 Night, the ch8 chain after
		# nine (dark, goodnight, the_vessel, roy) and ch10 Morning at 5:40 played
		# on the day key. The daylight rig and the kitchen-window practical are
		# suffixed to lena_apartment; this preset brings the street lamp's spill
		# through the window and a night env; the floor lamp and the fairy
		# lights serve both.
		# (2026-11-10: this comment still described the 5 x 5 dorm studio.)
		# A one-bedroom over the Salty Tome, 7 x 6.6 (godot x∈[-3.5,3.5],
		# z∈[0,-6.6], ceil 2.6): the front door in the S wall; the kitchen
		# down the W wall behind its own partition (godot x -0.1) with a
		# cased doorway; the front room E of it — the window chair, the
		# easel in the SE corner, the bathroom door in the E wall; behind
		# the partition at godot z -3.6 the bedroom (W) and the couch nook
		# (E) with its two back windows. Camera in the front room looking
		# NW through the kitchen doorway: the table, the counter, the
		# mural window; the bedroom door and her pinned studies beside it.
		"camera_origin": Vector3(1.5, 1.58, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.12, 1), "sky_horizon": Color(0.16, 0.14, 0.20, 1),
			"ground_horizon": Color(0.10, 0.09, 0.11, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1),
			"ambient_color": Color(0.36, 0.34, 0.44, 1), "ambient_energy": 0.52, "fog_color": Color(0.14, 0.12, 0.18, 1)},
		"suppress_input": true,
	},
	"lena_apartment_night_ch10": {
		# (pass 403) ch10 at 5:40: Kai's floor bed, folded ("had not, in three years, slept on
		# the floor" — this night only); the heel of the loaf.
		"scene": "res://scenes/locales/lena_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/lena_apartment.glb",
		# (2026-10-10) THE SAME ROOM AFTER DARK: ch7 Night, the ch8 chain after
		# nine (dark, goodnight, the_vessel, roy) and ch10 Morning at 5:40 played
		# on the day key. The daylight rig and the kitchen-window practical are
		# suffixed to lena_apartment; this preset brings the street lamp's spill
		# through the window and a night env; the floor lamp and the fairy
		# lights serve both.
		# (2026-11-10: this comment still described the 5 x 5 dorm studio.)
		# A one-bedroom over the Salty Tome, 7 x 6.6 (godot x∈[-3.5,3.5],
		# z∈[0,-6.6], ceil 2.6): the front door in the S wall; the kitchen
		# down the W wall behind its own partition (godot x -0.1) with a
		# cased doorway; the front room E of it — the window chair, the
		# easel in the SE corner, the bathroom door in the E wall; behind
		# the partition at godot z -3.6 the bedroom (W) and the couch nook
		# (E) with its two back windows. Camera in the front room looking
		# NW through the kitchen doorway: the table, the counter, the
		# mural window; the bedroom door and her pinned studies beside it.
		"camera_origin": Vector3(1.5, 1.58, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.12, 1), "sky_horizon": Color(0.16, 0.14, 0.20, 1),
			"ground_horizon": Color(0.10, 0.09, 0.11, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1),
			"ambient_color": Color(0.36, 0.34, 0.44, 1), "ambient_energy": 0.52, "fog_color": Color(0.14, 0.12, 0.18, 1)},
		"suppress_input": true,
	},
	"lena_apartment_night_ch10_floor": {
		# ch10 from waking (5:40) until Kai stands and folds the blanket (n18): the floor bed laid out, the sink's rug under it
		# (pass 403) ch10 at 5:40: Kai's floor bed, folded ("had not, in three years, slept on
		# the floor" — this night only); the heel of the loaf.
		"strip": ["Sink_Rug"],   # (pass 484) the braided rug is under Kai
		"scene": "res://scenes/locales/lena_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/lena_apartment.glb",
		# (2026-10-10) THE SAME ROOM AFTER DARK: ch7 Night, the ch8 chain after
		# nine (dark, goodnight, the_vessel, roy) and ch10 Morning at 5:40 played
		# on the day key. The daylight rig and the kitchen-window practical are
		# suffixed to lena_apartment; this preset brings the street lamp's spill
		# through the window and a night env; the floor lamp and the fairy
		# lights serve both.
		# (2026-11-10: this comment still described the 5 x 5 dorm studio.)
		# A one-bedroom over the Salty Tome, 7 x 6.6 (godot x∈[-3.5,3.5],
		# z∈[0,-6.6], ceil 2.6): the front door in the S wall; the kitchen
		# down the W wall behind its own partition (godot x -0.1) with a
		# cased doorway; the front room E of it — the window chair, the
		# easel in the SE corner, the bathroom door in the E wall; behind
		# the partition at godot z -3.6 the bedroom (W) and the couch nook
		# (E) with its two back windows. Camera in the front room looking
		# NW through the kitchen doorway: the table, the counter, the
		# mural window; the bedroom door and her pinned studies beside it.
		"camera_origin": Vector3(1.5, 1.58, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.12, 1), "sky_horizon": Color(0.16, 0.14, 0.20, 1),
			"ground_horizon": Color(0.10, 0.09, 0.11, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1),
			"ambient_color": Color(0.36, 0.34, 0.44, 1), "ambient_energy": 0.52, "fog_color": Color(0.14, 0.12, 0.18, 1)},
		"suppress_input": true,
	},
	"lena_apartment_night_ch8": {
		# (pass 403) ch8's night, the four still there until "Kai and Finn took their coats
		# off the hooks"; the bowls cleared, the bread.
		"scene": "res://scenes/locales/lena_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/lena_apartment.glb",
		# (2026-10-10) THE SAME ROOM AFTER DARK: ch7 Night, the ch8 chain after
		# nine (dark, goodnight, the_vessel, roy) and ch10 Morning at 5:40 played
		# on the day key. The daylight rig and the kitchen-window practical are
		# suffixed to lena_apartment; this preset brings the street lamp's spill
		# through the window and a night env; the floor lamp and the fairy
		# lights serve both.
		# (2026-11-10: this comment still described the 5 x 5 dorm studio.)
		# A one-bedroom over the Salty Tome, 7 x 6.6 (godot x∈[-3.5,3.5],
		# z∈[0,-6.6], ceil 2.6): the front door in the S wall; the kitchen
		# down the W wall behind its own partition (godot x -0.1) with a
		# cased doorway; the front room E of it — the window chair, the
		# easel in the SE corner, the bathroom door in the E wall; behind
		# the partition at godot z -3.6 the bedroom (W) and the couch nook
		# (E) with its two back windows. Camera in the front room looking
		# NW through the kitchen doorway: the table, the counter, the
		# mural window; the bedroom door and her pinned studies beside it.
		"camera_origin": Vector3(1.5, 1.58, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(50.0), 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.12, 1), "sky_horizon": Color(0.16, 0.14, 0.20, 1),
			"ground_horizon": Color(0.10, 0.09, 0.11, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1),
			"ambient_color": Color(0.36, 0.34, 0.44, 1), "ambient_energy": 0.52, "fog_color": Color(0.14, 0.12, 0.18, 1)},
		"suppress_input": true,
	},
	"missing_link_interior": {
		"scene": "res://scenes/locales/missing_link_interior.tscn",
		"requires_glb": "res://assets/3d/locales/missing_link_interior.glb",
		# DRAFT 4 (2026-10-09): the Bigfoot diner, 10 x 7 (godot x in [-5,5],
		# z in [0,-7], ceil 2.8), one building with the exterior (interior =
		# exterior + (1.5, -8)). Door at the front's EAST end (godot 3.9,0);
		# four booths under four front windows; the counter (godot z -4.95)
		# with five stools facing the kitchen door; the corner booth + the
		# photo wall NW; the Sasquatch on the W wall; the jukebox on the E
		# wall by the door. Camera just inside the door looking NW across
		# the room: "You step in out of the rain."
		"camera_origin": Vector3(3.60, 1.65, -0.90),
		"camera_rotation": Vector3(-0.089, deg_to_rad(50.0), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"missing_link_interior_food": {
		# (pass 581) vol7 ch9 from 'The food came': Finn's plate at the fourth stool
		"scene": "res://scenes/locales/missing_link_interior.tscn",
		"requires_glb": "res://assets/3d/locales/missing_link_interior.glb",
		# DRAFT 4 (2026-10-09): the Bigfoot diner, 10 x 7 (godot x in [-5,5],
		# z in [0,-7], ceil 2.8), one building with the exterior (interior =
		# exterior + (1.5, -8)). Door at the front's EAST end (godot 3.9,0);
		# four booths under four front windows; the counter (godot z -4.95)
		# with five stools facing the kitchen door; the corner booth + the
		# photo wall NW; the Sasquatch on the W wall; the jukebox on the E
		# wall by the door. Camera just inside the door looking NW across
		# the room: "You step in out of the rain."
		"camera_origin": Vector3(3.60, 1.65, -0.90),
		"camera_rotation": Vector3(-0.089, deg_to_rad(50.0), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"missing_link_interior_noon": {
		"scene": "res://scenes/locales/missing_link_interior.tscn",
		"requires_glb": "res://assets/3d/locales/missing_link_interior.glb",
		# (2026-11-09) THE SAME DINER AT NOON: vol 7 ch16 ("He went to the
		# Missing Link at noon", Saturday-busy). Vol 1 and vol 7's Tuesday
		# night (ch9) keep the key above: rain on the glass, the lit pumps
		# and the far streetlight in the windows. Here the four front panes
		# carry the rainy-overcast DAY views (missing_link_interior_window_1-4,
		# the night views skip this preset), the night street spill is
		# suffixed to the key above, and a grey daylight comes in at the
		# front windows (Daylight_Front__missing_link_interior_noon).
		"camera_origin": Vector3(3.60, 1.65, -0.90),
		"camera_rotation": Vector3(-0.089, deg_to_rad(50.0), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"cabin_interior": {
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"cabin_interior_marit": {
		# (pass 408) ch11_per: Per's box and Marit's bowl alone — the substrate-bowl comes out of Kai's shirt pocket in ch11_bowl (n21-22)
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"cabin_interior_four": {
		# (pass 404) the cabin at night with FOUR bowls (ch19-20): + Roy's, the
		# bell-piece "beside the four bowls", Brandon's notebook "beside the cedar".
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"cabin_interior_four_crow": {
		# (pass 423) from ch19's ring, when the crow walks across the table to the bell-piece (n76), through ch20: the crow on the table beside the bell-piece, the perch in the kitchen corner
		# (pass 404) the cabin at night with FOUR bowls (ch19-20): + Roy's, the
		# bell-piece "beside the four bowls", Brandon's notebook "beside the cedar".
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"cabin_interior_four_perch": {
		# (pass 423) ch19's night until the crow walks to the bell-piece: the crow on the back of a table chair, the perch Lena brought in the kitchen corner (ch19_ring n6, n55)
		# (pass 404) the cabin at night with FOUR bowls (ch19-20): + Roy's, the
		# bell-piece "beside the four bowls", Brandon's notebook "beside the cedar".
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"cabin_interior_three": {
		# (pass 404) the cabin at night with THREE bowls (ch14-ch17): Marit's, the
		# substrate-bowl, Marina's grandfather's.
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"cabin_interior_three_dawn": {
		# (pass 429) ch17 dawn: the crow on Kai's truck in the turnaround, seen from the south window; the warm night panes left out
		# (pass 404) the cabin at night with THREE bowls (ch14-ch17): Marit's, the
		# substrate-bowl, Marina's grandfather's.
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# (pass 429) dawn from inside: the south windows' warm night panes (lit
		# windows seen from the porch) would tint the turnaround orange.
		# (pass 434) and the porch-rail crow (ch15's, untagged): at dawn in ch17 the
		# one crow is on Kai's dash ("since I left her there last night") — the rail
		# crow stood two metres from the window frame, a second bird in the shot
		"strip": ["South_Window_W_Warm", "South_Window_E_Warm", "Porch_Crow"],
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"cabin_interior_eddvard": {
		# (pass 402) ch4's night: "She took down the small cedar bowl from the shelf
		# above the kerosene lamp and set it on the table where the wood had been" —
		# Eddvard's bowl, warm, the only carved bowl before ch11.
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"cabin_interior_early": {
		# (pass 402) the cabin at night before ch11: no carved bowl on the table.
		# vol 7 ch4, Tem alone.
		# (pass 746) NOT AT NIGHT: "She got to the cabin at twelve-forty" (ch4_alone
		# n22), "She made coffee at one and drank it at the table. Through the south
		# window the rain came down through the cedars" (n26), and Finn's truck at
		# two-twenty (ch4_finn n6). It played on the night rig (cab_night: moon key,
		# dark sky) under candlelight_low. Now in cab_day with ch4_finn's overcast
		# sky (cabin_interior_day_package) under rain_interior: the stove she relights
		# and the kerosene lamp are the room's warm light, the four windows its grey.
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.52, 0.58, 0.66, 1), "sky_horizon": Color(0.80, 0.82, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.74, 0.80, 0.88, 1), "ambient_energy": 1.60, "fog_color": Color(0.70, 0.74, 0.78, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_interior_piece": {
		# (pass 401) ch1's night: the one piece Finn brought, "on the table … on the small folded
		# cloth Tem had set down for it".
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"cabin_interior_hexagon": {
		# (pass 401) ch13's night: the hexagon still on the cloth ("The hexagon was on the
		# cloth") until Lena takes the canvas bag in ch14.
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"cabin_interior_day": {
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		# (2026-10-11) THE SAME ROOM BY DAY: vol7 plays fourteen cabin cuts in
		# daylight (ch1 Morning, ch1 Finn, ch2, ch10, ch11 Stick, ch13 Marina,
		# ch19 Cedar/Per, ch21, ch22, ch4 Finn, the epilogue) on the lamp-lit
		# dusk rig. The night directionals are suffixed to cabin_interior; this
		# preset brings the sun through the south windows, a sky fill, the
		# windows' light on the floor, and a day sky. Lamps and stove serve both.
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		# (2026-11-12, pass 347) an overcast coast morning, not a lamp-lit
		# room: "the gray hour before the rain became visible". The warm
		# pine read deep orange and dark under a near-white ambient at 0.95
		# with every oil lamp lit; the ambient is the cool grey of the sky
		# through four windows now, brighter, and the fog grey with it.
		"env": {"sky_top": Color(0.52, 0.58, 0.66, 1), "sky_horizon": Color(0.80, 0.82, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.74, 0.80, 0.88, 1), "ambient_energy": 1.60, "fog_color": Color(0.70, 0.74, 0.78, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_interior_day_four": {
		# (pass 404) the cabin by day in ch19: the four bowls, the bell-piece, the notebook.
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		# (2026-10-11) THE SAME ROOM BY DAY: vol7 plays fourteen cabin cuts in
		# daylight (ch1 Morning, ch1 Finn, ch2, ch10, ch11 Stick, ch13 Marina,
		# ch19 Cedar/Per, ch21, ch22, ch4 Finn, the epilogue) on the lamp-lit
		# dusk rig. The night directionals are suffixed to cabin_interior; this
		# preset brings the sun through the south windows, a sky fill, the
		# windows' light on the floor, and a day sky. Lamps and stove serve both.
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		# (2026-11-12, pass 347) an overcast coast morning, not a lamp-lit
		# room: "the gray hour before the rain became visible". The warm
		# pine read deep orange and dark under a near-white ambient at 0.95
		# with every oil lamp lit; the ambient is the cool grey of the sky
		# through four windows now, brighter, and the fog grey with it.
		"env": {"sky_top": Color(0.52, 0.58, 0.66, 1), "sky_horizon": Color(0.80, 0.82, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.74, 0.80, 0.88, 1), "ambient_energy": 1.60, "fog_color": Color(0.70, 0.74, 0.78, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_interior_day_four_crow": {
		# (pass 423) ch19_cedar from n31: the crow walks from Finn's shoulder to the table and stays beside the cedar bell-piece
		# (pass 404) the cabin by day in ch19: the four bowls, the bell-piece, the notebook.
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		# (2026-10-11) THE SAME ROOM BY DAY: vol7 plays fourteen cabin cuts in
		# daylight (ch1 Morning, ch1 Finn, ch2, ch10, ch11 Stick, ch13 Marina,
		# ch19 Cedar/Per, ch21, ch22, ch4 Finn, the epilogue) on the lamp-lit
		# dusk rig. The night directionals are suffixed to cabin_interior; this
		# preset brings the sun through the south windows, a sky fill, the
		# windows' light on the floor, and a day sky. Lamps and stove serve both.
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		# (2026-11-12, pass 347) an overcast coast morning, not a lamp-lit
		# room: "the gray hour before the rain became visible". The warm
		# pine read deep orange and dark under a near-white ambient at 0.95
		# with every oil lamp lit; the ambient is the cool grey of the sky
		# through four windows now, brighter, and the fog grey with it.
		"env": {"sky_top": Color(0.52, 0.58, 0.66, 1), "sky_horizon": Color(0.80, 0.82, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.74, 0.80, 0.88, 1), "ambient_energy": 1.60, "fog_color": Color(0.70, 0.74, 0.78, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_interior_day_early": {
		# (pass 402) the cabin by day before ch11: no carved bowl on the table yet
		# (Marit's comes out of Per's box in ch11). vol 7 ch1's afternoon, ch2's morning.
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		# (2026-10-11) THE SAME ROOM BY DAY: vol7 plays fourteen cabin cuts in
		# daylight (ch1 Morning, ch1 Finn, ch2, ch10, ch11 Stick, ch13 Marina,
		# ch19 Cedar/Per, ch21, ch22, ch4 Finn, the epilogue) on the lamp-lit
		# dusk rig. The night directionals are suffixed to cabin_interior; this
		# preset brings the sun through the south windows, a sky fill, the
		# windows' light on the floor, and a day sky. Lamps and stove serve both.
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		# (2026-11-12, pass 347) an overcast coast morning, not a lamp-lit
		# room: "the gray hour before the rain became visible". The warm
		# pine read deep orange and dark under a near-white ambient at 0.95
		# with every oil lamp lit; the ambient is the cool grey of the sky
		# through four windows now, brighter, and the fog grey with it.
		"env": {"sky_top": Color(0.52, 0.58, 0.66, 1), "sky_horizon": Color(0.80, 0.82, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.74, 0.80, 0.88, 1), "ambient_energy": 1.60, "fog_color": Color(0.70, 0.74, 0.78, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_interior_day_headset": {
		# (pass 401) the epilogue: the disc-case, and the headset Tem brings to the table and
		# sets down "beside the disc-case".
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		# (2026-10-11) THE SAME ROOM BY DAY: vol7 plays fourteen cabin cuts in
		# daylight (ch1 Morning, ch1 Finn, ch2, ch10, ch11 Stick, ch13 Marina,
		# ch19 Cedar/Per, ch21, ch22, ch4 Finn, the epilogue) on the lamp-lit
		# dusk rig. The night directionals are suffixed to cabin_interior; this
		# preset brings the sun through the south windows, a sky fill, the
		# windows' light on the floor, and a day sky. Lamps and stove serve both.
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		# (2026-11-12, pass 347) an overcast coast morning, not a lamp-lit
		# room: "the gray hour before the rain became visible". The warm
		# pine read deep orange and dark under a near-white ambient at 0.95
		# with every oil lamp lit; the ambient is the cool grey of the sky
		# through four windows now, brighter, and the fog grey with it.
		"env": {"sky_top": Color(0.52, 0.58, 0.66, 1), "sky_horizon": Color(0.80, 0.82, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.74, 0.80, 0.88, 1), "ambient_energy": 1.60, "fog_color": Color(0.70, 0.74, 0.78, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_interior_day_disc": {
		# (pass 401) ch21-22: "He set the disc-case on the kitchen table" (group cab_disc).
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		# (2026-10-11) THE SAME ROOM BY DAY: vol7 plays fourteen cabin cuts in
		# daylight (ch1 Morning, ch1 Finn, ch2, ch10, ch11 Stick, ch13 Marina,
		# ch19 Cedar/Per, ch21, ch22, ch4 Finn, the epilogue) on the lamp-lit
		# dusk rig. The night directionals are suffixed to cabin_interior; this
		# preset brings the sun through the south windows, a sky fill, the
		# windows' light on the floor, and a day sky. Lamps and stove serve both.
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		# (2026-11-12, pass 347) an overcast coast morning, not a lamp-lit
		# room: "the gray hour before the rain became visible". The warm
		# pine read deep orange and dark under a near-white ambient at 0.95
		# with every oil lamp lit; the ambient is the cool grey of the sky
		# through four windows now, brighter, and the fog grey with it.
		"env": {"sky_top": Color(0.52, 0.58, 0.66, 1), "sky_horizon": Color(0.80, 0.82, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.74, 0.80, 0.88, 1), "ambient_energy": 1.60, "fog_color": Color(0.70, 0.74, 0.78, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_interior_day_hexagon": {
		# (pass 401) ch13: "He laid the eight pieces on the table" — the hexagon (group cab_hex).
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		# (2026-10-11) THE SAME ROOM BY DAY: vol7 plays fourteen cabin cuts in
		# daylight (ch1 Morning, ch1 Finn, ch2, ch10, ch11 Stick, ch13 Marina,
		# ch19 Cedar/Per, ch21, ch22, ch4 Finn, the epilogue) on the lamp-lit
		# dusk rig. The night directionals are suffixed to cabin_interior; this
		# preset brings the sun through the south windows, a sky fill, the
		# windows' light on the floor, and a day sky. Lamps and stove serve both.
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		# (2026-11-12, pass 347) an overcast coast morning, not a lamp-lit
		# room: "the gray hour before the rain became visible". The warm
		# pine read deep orange and dark under a near-white ambient at 0.95
		# with every oil lamp lit; the ambient is the cool grey of the sky
		# through four windows now, brighter, and the fog grey with it.
		"env": {"sky_top": Color(0.52, 0.58, 0.66, 1), "sky_horizon": Color(0.80, 0.82, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.74, 0.80, 0.88, 1), "ambient_energy": 1.60, "fog_color": Color(0.70, 0.74, 0.78, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_interior_day_package": {
		# (pass 401) ch4: Finn's wax-paper package on the table, opened on the three pieces
		# ("He set the package on the table beside the lamp" … "Finn looked at the three pieces").
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		# (2026-10-11) THE SAME ROOM BY DAY: vol7 plays fourteen cabin cuts in
		# daylight (ch1 Morning, ch1 Finn, ch2, ch10, ch11 Stick, ch13 Marina,
		# ch19 Cedar/Per, ch21, ch22, ch4 Finn, the epilogue) on the lamp-lit
		# dusk rig. The night directionals are suffixed to cabin_interior; this
		# preset brings the sun through the south windows, a sky fill, the
		# windows' light on the floor, and a day sky. Lamps and stove serve both.
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		# (2026-11-12, pass 347) an overcast coast morning, not a lamp-lit
		# room: "the gray hour before the rain became visible". The warm
		# pine read deep orange and dark under a near-white ambient at 0.95
		# with every oil lamp lit; the ambient is the cool grey of the sky
		# through four windows now, brighter, and the fog grey with it.
		"env": {"sky_top": Color(0.52, 0.58, 0.66, 1), "sky_horizon": Color(0.80, 0.82, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.74, 0.80, 0.88, 1), "ambient_energy": 1.60, "fog_color": Color(0.70, 0.74, 0.78, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_interior_day_package_away": {
		# (pass 599) the package gone into his coat pocket on the peg (vol7 ch4_finn n108-123)
		# (pass 401) ch4: Finn's wax-paper package on the table, opened on the three pieces
		# ("He set the package on the table beside the lamp" … "Finn looked at the three pieces").
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		# (2026-10-11) THE SAME ROOM BY DAY: vol7 plays fourteen cabin cuts in
		# daylight (ch1 Morning, ch1 Finn, ch2, ch10, ch11 Stick, ch13 Marina,
		# ch19 Cedar/Per, ch21, ch22, ch4 Finn, the epilogue) on the lamp-lit
		# dusk rig. The night directionals are suffixed to cabin_interior; this
		# preset brings the sun through the south windows, a sky fill, the
		# windows' light on the floor, and a day sky. Lamps and stove serve both.
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		# (2026-11-12, pass 347) an overcast coast morning, not a lamp-lit
		# room: "the gray hour before the rain became visible". The warm
		# pine read deep orange and dark under a near-white ambient at 0.95
		# with every oil lamp lit; the ambient is the cool grey of the sky
		# through four windows now, brighter, and the fog grey with it.
		"env": {"sky_top": Color(0.52, 0.58, 0.66, 1), "sky_horizon": Color(0.80, 0.82, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.74, 0.80, 0.88, 1), "ambient_energy": 1.60, "fog_color": Color(0.70, 0.74, 0.78, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_interior_day_package_open": {
		# (pass 599) the wax paper open on the table, the three charred pieces on it (vol7 ch4_finn n97-107)
		# (pass 401) ch4: Finn's wax-paper package on the table, opened on the three pieces
		# ("He set the package on the table beside the lamp" … "Finn looked at the three pieces").
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		# (2026-10-11) THE SAME ROOM BY DAY: vol7 plays fourteen cabin cuts in
		# daylight (ch1 Morning, ch1 Finn, ch2, ch10, ch11 Stick, ch13 Marina,
		# ch19 Cedar/Per, ch21, ch22, ch4 Finn, the epilogue) on the lamp-lit
		# dusk rig. The night directionals are suffixed to cabin_interior; this
		# preset brings the sun through the south windows, a sky fill, the
		# windows' light on the floor, and a day sky. Lamps and stove serve both.
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		# (2026-11-12, pass 347) an overcast coast morning, not a lamp-lit
		# room: "the gray hour before the rain became visible". The warm
		# pine read deep orange and dark under a near-white ambient at 0.95
		# with every oil lamp lit; the ambient is the cool grey of the sky
		# through four windows now, brighter, and the fog grey with it.
		"env": {"sky_top": Color(0.52, 0.58, 0.66, 1), "sky_horizon": Color(0.80, 0.82, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.74, 0.80, 0.88, 1), "ambient_energy": 1.60, "fog_color": Color(0.70, 0.74, 0.78, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_interior_day_sticks": {
		# (pass 401) the three sticks on the cabin table: ch10 ("on the table") and ch11's
		# morning, when Tem picks up "the one in the middle".
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		# (2026-10-11) THE SAME ROOM BY DAY: vol7 plays fourteen cabin cuts in
		# daylight (ch1 Morning, ch1 Finn, ch2, ch10, ch11 Stick, ch13 Marina,
		# ch19 Cedar/Per, ch21, ch22, ch4 Finn, the epilogue) on the lamp-lit
		# dusk rig. The night directionals are suffixed to cabin_interior; this
		# preset brings the sun through the south windows, a sky fill, the
		# windows' light on the floor, and a day sky. Lamps and stove serve both.
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		# (2026-11-12, pass 347) an overcast coast morning, not a lamp-lit
		# room: "the gray hour before the rain became visible". The warm
		# pine read deep orange and dark under a near-white ambient at 0.95
		# with every oil lamp lit; the ambient is the cool grey of the sky
		# through four windows now, brighter, and the fog grey with it.
		"env": {"sky_top": Color(0.52, 0.58, 0.66, 1), "sky_horizon": Color(0.80, 0.82, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.74, 0.80, 0.88, 1), "ambient_energy": 1.60, "fog_color": Color(0.70, 0.74, 0.78, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_interior_day_arrival": {
		# (pass 411) ch10's morning before Per sets the wooden box on the table (n99)
		# (pass 401) the three sticks on the cabin table: ch10 ("on the table") and ch11's
		# morning, when Tem picks up "the one in the middle".
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		# (2026-10-11) THE SAME ROOM BY DAY: vol7 plays fourteen cabin cuts in
		# daylight (ch1 Morning, ch1 Finn, ch2, ch10, ch11 Stick, ch13 Marina,
		# ch19 Cedar/Per, ch21, ch22, ch4 Finn, the epilogue) on the lamp-lit
		# dusk rig. The night directionals are suffixed to cabin_interior; this
		# preset brings the sun through the south windows, a sky fill, the
		# windows' light on the floor, and a day sky. Lamps and stove serve both.
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		# (2026-11-12, pass 347) an overcast coast morning, not a lamp-lit
		# room: "the gray hour before the rain became visible". The warm
		# pine read deep orange and dark under a near-white ambient at 0.95
		# with every oil lamp lit; the ambient is the cool grey of the sky
		# through four windows now, brighter, and the fog grey with it.
		"env": {"sky_top": Color(0.52, 0.58, 0.66, 1), "sky_horizon": Color(0.80, 0.82, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.74, 0.80, 0.88, 1), "ambient_energy": 1.60, "fog_color": Color(0.70, 0.74, 0.78, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_interior_day_breakfast": {
		# (pass 401) the cabin table on ch1's morning: three SCUMM sticks in waxed paper
		# sleeves ("On the table … were three SCUMM sticks"), and Tem's eggs in the skillet
		# on the folded towel ("brought the skillet to the table on the small folded towel").
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# SURVEYED 2026-07-12: old vantage sat blender y=-0.5 OUTSIDE
		# the south door. RE-SURVEYED 2026-09-03 (user: "first view of
		# the cabin, 90 percent obstructed/wall"): x=2.0 stood INSIDE
		# the bed alcove east of the East_Part partition (x 1.0,
		# y 0..2.6), so the partition filled the left of frame. Now just
		# inside the door WEST of the partition (blender 0.3, 0.9),
		# looking NNW across the table + rockers to the kitchenette
		# counter and the wood stove. Eye 1.62 (ceiling 3.4).
		# (2026-10-11) THE SAME ROOM BY DAY: vol7 plays fourteen cabin cuts in
		# daylight (ch1 Morning, ch1 Finn, ch2, ch10, ch11 Stick, ch13 Marina,
		# ch19 Cedar/Per, ch21, ch22, ch4 Finn, the epilogue) on the lamp-lit
		# dusk rig. The night directionals are suffixed to cabin_interior; this
		# preset brings the sun through the south windows, a sky fill, the
		# windows' light on the floor, and a day sky. Lamps and stove serve both.
		"camera_origin": Vector3(0.3, 1.62, -0.9),
		"camera_rotation": Vector3(-0.04, 0.35, 0.0),
		"fov": 62.0,
		# (2026-11-12, pass 347) an overcast coast morning, not a lamp-lit
		# room: "the gray hour before the rain became visible". The warm
		# pine read deep orange and dark under a near-white ambient at 0.95
		# with every oil lamp lit; the ambient is the cool grey of the sky
		# through four windows now, brighter, and the fog grey with it.
		"env": {"sky_top": Color(0.52, 0.58, 0.66, 1), "sky_horizon": Color(0.80, 0.82, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.74, 0.80, 0.88, 1), "ambient_energy": 1.60, "fog_color": Color(0.70, 0.74, 0.78, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_porch": {
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# (2026-10-08) Tem's porch — twelve vol 7 scenes ("Tem was on the
		# porch with a coffee in her hand", the cedar with Eddvard's hand on
		# the rail, the smokers' tin, the crow on the railing) were shot on
		# the Millers' Texas back porch. The cabin set grew an outside for
		# it: roof, foundation, the porch on the south wall, the turnaround,
		# the clearing. Camera in the turnaround between the truck and the
		# wagon (blender -0.6, -8.0, eye 1.65 over the yard), looking NNW at
		# the whole front: the porch, the door, the two south windows and
		# Olaf's shop to the west under its lower gable.
		# Its own markers are suffixed __cabin_porch in the cabin's .tscn.
		"camera_origin": Vector3(-0.60, 1.25, 8.00),
		"camera_rotation": Vector3(0.0921, 0.1732, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"cabin_porch_ch13": {
		# (pass 621) ch13_porch, 10:50 PM: 'Finn's Toyota ... Kai's truck. Tem's wagon. Per's old Buick ... Cale parked behind Tem's wagon' (ch13_cale n11-13)
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# (2026-10-08) Tem's porch — twelve vol 7 scenes ("Tem was on the
		# porch with a coffee in her hand", the cedar with Eddvard's hand on
		# the rail, the smokers' tin, the crow on the railing) were shot on
		# the Millers' Texas back porch. The cabin set grew an outside for
		# it: roof, foundation, the porch on the south wall, the turnaround,
		# the clearing. Camera in the turnaround between the truck and the
		# wagon (blender -0.6, -8.0, eye 1.65 over the yard), looking NNW at
		# the whole front: the porch, the door, the two south windows and
		# Olaf's shop to the west under its lower gable.
		# Its own markers are suffixed __cabin_porch in the cabin's .tscn.
		"camera_origin": Vector3(-0.60, 1.25, 8.00),
		"camera_rotation": Vector3(0.0921, 0.1732, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"cabin_porch_eight": {
		# (pass 621) ch16_eight from n111, the night: Kai's truck and the wagon; Finn is at his apartment (no Toyota)
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"strip": ["Toyota_Truck", "Truck_Crow", "HP_Truck_Crow"],
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# (2026-10-08) Tem's porch — twelve vol 7 scenes ("Tem was on the
		# porch with a coffee in her hand", the cedar with Eddvard's hand on
		# the rail, the smokers' tin, the crow on the railing) were shot on
		# the Millers' Texas back porch. The cabin set grew an outside for
		# it: roof, foundation, the porch on the south wall, the turnaround,
		# the clearing. Camera in the turnaround between the truck and the
		# wagon (blender -0.6, -8.0, eye 1.65 over the yard), looking NNW at
		# the whole front: the porch, the door, the two south windows and
		# Olaf's shop to the west under its lower gable.
		# Its own markers are suffixed __cabin_porch in the cabin's .tscn.
		"camera_origin": Vector3(-0.60, 1.25, 8.00),
		"camera_rotation": Vector3(0.0921, 0.1732, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"cabin_porch_dawn": {
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# (pass 92, 2026-10-12) THE PORCH AT DAWN: ch20 "At six the cast was at the
		# trucks" — the porch camera, a dawn sky, the sun low and warm; nodes cloned
		# with the __cabin_porch_dawn suffix.
		"camera_origin": Vector3(-0.60, 1.25, 8.00),
		"camera_rotation": Vector3(0.0921, 0.1732, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.30, 0.36, 0.58, 1), "sky_horizon": Color(0.92, 0.70, 0.52, 1),
			"ground_horizon": Color(0.34, 0.32, 0.30, 1), "ground_bottom": Color(0.16, 0.15, 0.14, 1),
			"ambient_color": Color(0.72, 0.62, 0.58, 1), "ambient_energy": 0.70, "fog_color": Color(0.60, 0.50, 0.46, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_porch_day": {
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# (pass 91, 2026-10-12) THE PORCH BY DAY: ch1 Finn's morning, ch5, ch10, ch15
		# the wagon — the same camera in the turnaround, the interior-day sky and
		# light; its nodes are the porch's, cloned with the __cabin_porch_day suffix.
		"camera_origin": Vector3(-0.60, 1.25, 8.00),
		"camera_rotation": Vector3(0.0921, 0.1732, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.40, 0.44, 0.36, 1), "ground_bottom": Color(0.20, 0.22, 0.18, 1),
			"ambient_color": Color(0.86, 0.86, 0.82, 1), "ambient_energy": 1.25, "fog_color": Color(0.82, 0.84, 0.82, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_porch_day_cedar": {
		# (pass 621) ch19_cedar n11-12: Cale's F-150 and Finn's Toyota come up together; Tem's wagon and Per's Buick are there
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# (pass 91, 2026-10-12) THE PORCH BY DAY: ch1 Finn's morning, ch5, ch10, ch15
		# the wagon — the same camera in the turnaround, the interior-day sky and
		# light; its nodes are the porch's, cloned with the __cabin_porch_day suffix.
		"camera_origin": Vector3(-0.60, 1.25, 8.00),
		"camera_rotation": Vector3(0.0921, 0.1732, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.40, 0.44, 0.36, 1), "ground_bottom": Color(0.20, 0.22, 0.18, 1),
			"ambient_color": Color(0.86, 0.86, 0.82, 1), "ambient_energy": 1.25, "fog_color": Color(0.82, 0.84, 0.82, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_porch_day_per": {
		# (pass 621) ch19_per from n33: 'Tem's wagon in the clearing. Cale's truck not there ... Per parked beside the wagon' - the Buick, no Toyota
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"strip": ["Toyota_Truck", "Truck_Crow", "HP_Truck_Crow"],
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# (pass 91, 2026-10-12) THE PORCH BY DAY: ch1 Finn's morning, ch5, ch10, ch15
		# the wagon — the same camera in the turnaround, the interior-day sky and
		# light; its nodes are the porch's, cloned with the __cabin_porch_day suffix.
		"camera_origin": Vector3(-0.60, 1.25, 8.00),
		"camera_rotation": Vector3(0.0921, 0.1732, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.40, 0.44, 0.36, 1), "ground_bottom": Color(0.20, 0.22, 0.18, 1),
			"ambient_color": Color(0.86, 0.86, 0.82, 1), "ambient_energy": 1.25, "fog_color": Color(0.82, 0.84, 0.82, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_porch_day_kai": {
		# (pass 621) ch10_cabin from n81: Kai's truck (Per with him) and Tem's wagon (Lena driving it) - no Toyota
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"strip": ["Toyota_Truck", "Truck_Crow", "HP_Truck_Crow"],
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# (pass 91, 2026-10-12) THE PORCH BY DAY: ch1 Finn's morning, ch5, ch10, ch15
		# the wagon — the same camera in the turnaround, the interior-day sky and
		# light; its nodes are the porch's, cloned with the __cabin_porch_day suffix.
		"camera_origin": Vector3(-0.60, 1.25, 8.00),
		"camera_rotation": Vector3(0.0921, 0.1732, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.40, 0.44, 0.36, 1), "ground_bottom": Color(0.20, 0.22, 0.18, 1),
			"ambient_color": Color(0.86, 0.86, 0.82, 1), "ambient_energy": 1.25, "fog_color": Color(0.82, 0.84, 0.82, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_porch_day_roy": {
		# (pass 435) ch19 Roy: his F-100 comes up and parks beside Tem's wagon; the crow is inside on the table, not on the Toyota's dash
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# (pass 91, 2026-10-12) THE PORCH BY DAY: ch1 Finn's morning, ch5, ch10, ch15
		# the wagon — the same camera in the turnaround, the interior-day sky and
		# light; its nodes are the porch's, cloned with the __cabin_porch_day suffix.
		"camera_origin": Vector3(-0.60, 1.25, 8.00),
		"camera_rotation": Vector3(0.0921, 0.1732, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.40, 0.44, 0.36, 1), "ground_bottom": Color(0.20, 0.22, 0.18, 1),
			"ambient_color": Color(0.86, 0.86, 0.82, 1), "ambient_energy": 1.25, "fog_color": Color(0.82, 0.84, 0.82, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_porch_day_rail": {
		# (pass 435) ch15 the wagon: the crow on the porch railing (it rode back up in the wagon; Finn took Kai's truck to town) — the rail crow is here only, and the truck is gone
		"scene": "res://scenes/locales/cabin_interior.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		"strip": ["Toyota_Truck"],
		# (pass 91, 2026-10-12) THE PORCH BY DAY: ch1 Finn's morning, ch5, ch10, ch15
		# the wagon — the same camera in the turnaround, the interior-day sky and
		# light; its nodes are the porch's, cloned with the __cabin_porch_day suffix.
		"camera_origin": Vector3(-0.60, 1.25, 8.00),
		"camera_rotation": Vector3(0.0921, 0.1732, 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.40, 0.44, 0.36, 1), "ground_bottom": Color(0.20, 0.22, 0.18, 1),
			"ambient_color": Color(0.86, 0.86, 0.82, 1), "ambient_energy": 1.25, "fog_color": Color(0.82, 0.84, 0.82, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_interior_bed": {
		"scene": "res://scenes/locales/cabin_interior_bed.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# vol7 ch1 (The Cabin, Morning): Lena waking in the east bed
		# alcove — "the window above the bed gave her the gray-green of
		# cedars." Camera at the pillow end, low (eye 1.0), looking
		# ESE along the bed at the window in the east wall; its own
		# scene so [shot:insert window] frames THAT window, not the
		# kitchen's.
		# RE-VANTAGED 2026-09-03 by vantage_obstruction_audit --propose
		# (user: "another establishing shot that is 90 percent wall").
		# 2026-09-30 (draft 2 of this frame): the 09-03 --propose pass
		# stood it at blender (-1.5, 2.15) — in the MAIN room, west of
		# the east room's partition (x 1.0), pitched 20° up; the 09-26
		# sheet saw the partition and the ceiling. It is at the pillow
		# end INSIDE the east room now (blender 1.2, 2.5, eye 1.05),
		# between the partition and the bed, looking ESE: the made bed
		# in the lower frame, the window over it (E wall, 2.85, 1.45).
		# 2026-10-09: the room is 8 x 8 and the east room 2.4 m wide (the
		# partition at x 1.4, the bed +1 m) — the camera moved with the bed.
		"camera_origin": Vector3(1.95, 1.05, -2.50),
		# down the bed's length toward its foot and the desk, the window
		# over the bed 24° left of centre (sheet 42: pitched 0.20 at the E
		# wall it was all wall; square on, the wall filled 67 % at 1.8 m)
		"camera_rotation": Vector3(0.05, -2.55, 0.0),
		"fov": 58.0,
		# (2026-11-12, pass 347) "Lena woke at the cabin in the gray hour before
		# the rain became visible": the view had no env, so it took the night
		# rig's lamp-orange ambient with neither rig's directionals. The grey
		# of first light through the window over the bed.
		"env": {"sky_top": Color(0.40, 0.46, 0.54, 1), "sky_horizon": Color(0.66, 0.70, 0.72, 1),
			"ambient_color": Color(0.66, 0.72, 0.80, 1), "ambient_energy": 1.20, "fog_color": Color(0.60, 0.64, 0.68, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"cabin_interior_bed_night": {
		# (pass 610) the east bedroom before dawn: 'She lay in the bedroom with Lena's breath beside her and listened to the cabin' (ch17_dawn n13-20, 3:48 AM) — no daylight in the window, the candle she lights at the basin
		"scene": "res://scenes/locales/cabin_interior_bed.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_interior.glb",
		# vol7 ch1 (The Cabin, Morning): Lena waking in the east bed
		# alcove — "the window above the bed gave her the gray-green of
		# cedars." Camera at the pillow end, low (eye 1.0), looking
		# ESE along the bed at the window in the east wall; its own
		# scene so [shot:insert window] frames THAT window, not the
		# kitchen's.
		# RE-VANTAGED 2026-09-03 by vantage_obstruction_audit --propose
		# (user: "another establishing shot that is 90 percent wall").
		# 2026-09-30 (draft 2 of this frame): the 09-03 --propose pass
		# stood it at blender (-1.5, 2.15) — in the MAIN room, west of
		# the east room's partition (x 1.0), pitched 20° up; the 09-26
		# sheet saw the partition and the ceiling. It is at the pillow
		# end INSIDE the east room now (blender 1.2, 2.5, eye 1.05),
		# between the partition and the bed, looking ESE: the made bed
		# in the lower frame, the window over it (E wall, 2.85, 1.45).
		# 2026-10-09: the room is 8 x 8 and the east room 2.4 m wide (the
		# partition at x 1.4, the bed +1 m) — the camera moved with the bed.
		"camera_origin": Vector3(1.95, 1.05, -2.50),
		# down the bed's length toward its foot and the desk, the window
		# over the bed 24° left of centre (sheet 42: pitched 0.20 at the E
		# wall it was all wall; square on, the wall filled 67 % at 1.8 m)
		"camera_rotation": Vector3(0.05, -2.55, 0.0),
		"fov": 58.0,
		# (2026-11-12, pass 347) "Lena woke at the cabin in the gray hour before
		# the rain became visible": the view had no env, so it took the night
		# rig's lamp-orange ambient with neither rig's directionals. The grey
		# of first light through the window over the bed.
		"strip": ["Key", "Fill", "Back"],
		"env": {"sky_top": Color(0.04, 0.05, 0.09, 1), "sky_horizon": Color(0.10, 0.11, 0.15, 1),
			"ground_horizon": Color(0.06, 0.07, 0.08, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.34, 0.40, 1), "ambient_energy": 0.36, "fog_color": Color(0.08, 0.09, 0.12, 1)},
		"style_pack": "raw_observation",
		"suppress_input": true,
	},
	"finn_apartment": {
		"scene": "res://scenes/locales/finn_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/finn_apartment.glb",
		# DRAFT 4 (2026-10-09): one-bedroom over the kayak shop, 8.4 x 7.6
		# (godot x in [-4.2,4.2], z in [0,-7.6], ceil 2.7). Kitchen S: the run
		# on the W wall under the alley window, the table with the charred
		# wood (godot 0.3,-1.95), Finn's desk SW, the space heater + duffel
		# E; bedroom N through the doorway (godot 1.6,-3.9). Camera inside
		# the entry door (E wall) looking W across the kitchen.
		"camera_origin": Vector3(3.60, 1.62, -2.00),
		"camera_rotation": Vector3(-0.109, deg_to_rad(83.5), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"finn_apartment_stick": {
		# (pass 397) finn_apartment with the stick, its sleeve and the bag on the
		# table (parts tagged __fa_stick): vol 7 ch18.
		"scene": "res://scenes/locales/finn_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/finn_apartment.glb",
		# DRAFT 4 (2026-10-09): one-bedroom over the kayak shop, 8.4 x 7.6
		# (godot x in [-4.2,4.2], z in [0,-7.6], ceil 2.7). Kitchen S: the run
		# on the W wall under the alley window, the table with the charred
		# wood (godot 0.3,-1.95), Finn's desk SW, the space heater + duffel
		# E; bedroom N through the doorway (godot 1.6,-3.9). Camera inside
		# the entry door (E wall) looking W across the kitchen.
		"camera_origin": Vector3(3.60, 1.62, -2.00),
		"camera_rotation": Vector3(-0.109, deg_to_rad(83.5), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"finn_apartment_night": {
		"scene": "res://scenes/locales/finn_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/finn_apartment.glb",
		# DRAFT 4 (2026-10-09): one-bedroom over the kayak shop, 8.4 x 7.6
		# (godot x in [-4.2,4.2], z in [0,-7.6], ceil 2.7). Kitchen S: the run
		# on the W wall under the alley window, the table with the charred
		# wood (godot 0.3,-1.95), Finn's desk SW, the space heater + duffel
		# E; bedroom N through the doorway (godot 1.6,-3.9). Camera inside
		# the entry door (E wall) looking W across the kitchen.
		# (2026-10-11, pass 60) THE SAME ROOM at the other hour: ch18 Aria (mood:night) and ch12 Morning's 4:42 on the dusk rig.
		# The authored rig is suffixed to finn_apartment; this twin has its own lights and env.
		# (2026-11-10, pass 331) the crow is on the chair beside the bed in
		# these chapters: the kitchen bird leaves this view.
		"strip": ["Kitchen_Crow_", "HP_Kitchen_Crow"],
		"camera_origin": Vector3(3.60, 1.62, -2.00),
		"camera_rotation": Vector3(-0.109, deg_to_rad(83.5), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
	},
	"finn_apartment_night_hole": {
		# (pass 645) vol7 ch12_morning n34, five AM: 'He laid the six smaller pieces in a ring ... The hexagon had a hole in its center' — the eighth piece not yet in (n35 lays it)
		"scene": "res://scenes/locales/finn_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/finn_apartment.glb",
		# DRAFT 4 (2026-10-09): one-bedroom over the kayak shop, 8.4 x 7.6
		# (godot x in [-4.2,4.2], z in [0,-7.6], ceil 2.7). Kitchen S: the run
		# on the W wall under the alley window, the table with the charred
		# wood (godot 0.3,-1.95), Finn's desk SW, the space heater + duffel
		# E; bedroom N through the doorway (godot 1.6,-3.9). Camera inside
		# the entry door (E wall) looking W across the kitchen.
		# (2026-10-11, pass 60) THE SAME ROOM at the other hour: ch18 Aria (mood:night) and ch12 Morning's 4:42 on the dusk rig.
		# The authored rig is suffixed to finn_apartment; this twin has its own lights and env.
		# (2026-11-10, pass 331) the crow is on the chair beside the bed in
		# these chapters: the kitchen bird leaves this view.
		"strip": ["Hexagon_Eighth_Piece", "Hexagon_Face_", "Kitchen_Crow_", "HP_Kitchen_Crow"],
		"camera_origin": Vector3(3.60, 1.62, -2.00),
		"camera_rotation": Vector3(-0.109, deg_to_rad(83.5), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
	},
	"finn_apartment_night_stick": {
		# (pass 397) finn_apartment_night with the stick, its sleeve and the bag on the
		# table (parts tagged __fa_stick): vol 7 ch18.
		"scene": "res://scenes/locales/finn_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/finn_apartment.glb",
		# DRAFT 4 (2026-10-09): one-bedroom over the kayak shop, 8.4 x 7.6
		# (godot x in [-4.2,4.2], z in [0,-7.6], ceil 2.7). Kitchen S: the run
		# on the W wall under the alley window, the table with the charred
		# wood (godot 0.3,-1.95), Finn's desk SW, the space heater + duffel
		# E; bedroom N through the doorway (godot 1.6,-3.9). Camera inside
		# the entry door (E wall) looking W across the kitchen.
		# (2026-10-11, pass 60) THE SAME ROOM at the other hour: ch18 Aria (mood:night) and ch12 Morning's 4:42 on the dusk rig.
		# The authored rig is suffixed to finn_apartment; this twin has its own lights and env.
		# (2026-11-10, pass 331) the crow is on the chair beside the bed in
		# these chapters: the kitchen bird leaves this view.
		"strip": ["Kitchen_Crow_", "HP_Kitchen_Crow"],
		"camera_origin": Vector3(3.60, 1.62, -2.00),
		"camera_rotation": Vector3(-0.109, deg_to_rad(83.5), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.13, 1), "sky_horizon": Color(0.16, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.36, 0.46, 1), "ambient_energy": 0.40, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
	},
	"finn_apartment_day": {
		"scene": "res://scenes/locales/finn_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/finn_apartment.glb",
		# DRAFT 4 (2026-10-09): one-bedroom over the kayak shop, 8.4 x 7.6
		# (godot x in [-4.2,4.2], z in [0,-7.6], ceil 2.7). Kitchen S: the run
		# on the W wall under the alley window, the table with the charred
		# wood (godot 0.3,-1.95), Finn's desk SW, the space heater + duffel
		# E; bedroom N through the doorway (godot 1.6,-3.9). Camera inside
		# the entry door (E wall) looking W across the kitchen.
		# (2026-10-11, pass 60) THE SAME ROOM at the other hour: ch12 Kai (11:15), ch12 Morning (after the bakery, morning), ch5 (morning_bright)
		# on the dusk rig.
		# The authored rig is suffixed to finn_apartment; this twin has its own lights and env.
		# (2026-11-10, pass 331) ch5: "The crow was on the back of the chair
		# across from him" — the kitchen bird; the bedroom one leaves this view.
		# (pass 399) ch12's day moved to finn_apartment_hexagon; this is ch5.
		"strip": ["Crow_", "HP_Crow"],
		"camera_origin": Vector3(3.60, 1.62, -2.00),
		"camera_rotation": Vector3(-0.109, deg_to_rad(83.5), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.82, 0.82, 0.80, 1), "ambient_energy": 0.90, "fog_color": Color(0.80, 0.82, 0.80, 1)},
		"suppress_input": true,
	},
	"finn_apartment_hexagon": {
		# (pass 399) finn_apartment_day with the assembled hexagon on the cloth
		# (parts tagged __fa_hex): vol 7 ch12 after the bakery and at noon.
		# ch5 keeps finn_apartment_day, its three pieces.
		"scene": "res://scenes/locales/finn_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/finn_apartment.glb",
		# DRAFT 4 (2026-10-09): one-bedroom over the kayak shop, 8.4 x 7.6
		# (godot x in [-4.2,4.2], z in [0,-7.6], ceil 2.7). Kitchen S: the run
		# on the W wall under the alley window, the table with the charred
		# wood (godot 0.3,-1.95), Finn's desk SW, the space heater + duffel
		# E; bedroom N through the doorway (godot 1.6,-3.9). Camera inside
		# the entry door (E wall) looking W across the kitchen.
		# (2026-10-11, pass 60) THE SAME ROOM at the other hour: ch12 Kai (11:15), ch12 Morning (after the bakery, morning), ch5 (morning_bright)
		# on the dusk rig.
		# The authored rig is suffixed to finn_apartment; this twin has its own lights and env.
		# (2026-11-10, pass 331) ch5: "The crow was on the back of the chair
		# across from him" — the kitchen bird; the bedroom one leaves this view.
		"strip": ["Crow_", "HP_Crow"],
		"camera_origin": Vector3(3.60, 1.62, -2.00),
		"camera_rotation": Vector3(-0.109, deg_to_rad(83.5), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.82, 0.82, 0.80, 1), "ambient_energy": 0.90, "fog_color": Color(0.80, 0.82, 0.80, 1)},
		"suppress_input": true,
	},
	"finn_apartment_hexagon_crow": {
		# (pass 633) vol7 ch12_morning n107-109: the eighth piece set in the hole, the crow still on the cloth ('The crow tapped the cloth once with its beak')
		# (pass 399) finn_apartment_day with the assembled hexagon on the cloth
		# (parts tagged __fa_hex): vol 7 ch12 after the bakery and at noon.
		# ch5 keeps finn_apartment_day, its three pieces.
		"scene": "res://scenes/locales/finn_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/finn_apartment.glb",
		# DRAFT 4 (2026-10-09): one-bedroom over the kayak shop, 8.4 x 7.6
		# (godot x in [-4.2,4.2], z in [0,-7.6], ceil 2.7). Kitchen S: the run
		# on the W wall under the alley window, the table with the charred
		# wood (godot 0.3,-1.95), Finn's desk SW, the space heater + duffel
		# E; bedroom N through the doorway (godot 1.6,-3.9). Camera inside
		# the entry door (E wall) looking W across the kitchen.
		# (2026-10-11, pass 60) THE SAME ROOM at the other hour: ch12 Kai (11:15), ch12 Morning (after the bakery, morning), ch5 (morning_bright)
		# on the dusk rig.
		# The authored rig is suffixed to finn_apartment; this twin has its own lights and env.
		# (2026-11-10, pass 331) ch5: "The crow was on the back of the chair
		# across from him" — the kitchen bird; the bedroom one leaves this view.
		"strip": ["Crow_", "HP_Crow", "Kitchen_Crow", "HP_Kitchen_Crow"],
		"camera_origin": Vector3(3.60, 1.62, -2.00),
		"camera_rotation": Vector3(-0.109, deg_to_rad(83.5), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.82, 0.82, 0.80, 1), "ambient_energy": 0.90, "fog_color": Color(0.80, 0.82, 0.80, 1)},
		"suppress_input": true,
	},
	"finn_apartment_hexagon_hole": {
		# (pass 633) vol7 ch12_morning n105-106: 'The crow was on the kitchen table ... on the cloth, between the AR I A piece and the eighth piece's empty hole in the hexagon's center' — the eighth piece in Finn's pocket, the crow on the cloth
		# (pass 399) finn_apartment_day with the assembled hexagon on the cloth
		# (parts tagged __fa_hex): vol 7 ch12 after the bakery and at noon.
		# ch5 keeps finn_apartment_day, its three pieces.
		"scene": "res://scenes/locales/finn_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/finn_apartment.glb",
		# DRAFT 4 (2026-10-09): one-bedroom over the kayak shop, 8.4 x 7.6
		# (godot x in [-4.2,4.2], z in [0,-7.6], ceil 2.7). Kitchen S: the run
		# on the W wall under the alley window, the table with the charred
		# wood (godot 0.3,-1.95), Finn's desk SW, the space heater + duffel
		# E; bedroom N through the doorway (godot 1.6,-3.9). Camera inside
		# the entry door (E wall) looking W across the kitchen.
		# (2026-10-11, pass 60) THE SAME ROOM at the other hour: ch12 Kai (11:15), ch12 Morning (after the bakery, morning), ch5 (morning_bright)
		# on the dusk rig.
		# The authored rig is suffixed to finn_apartment; this twin has its own lights and env.
		# (2026-11-10, pass 331) ch5: "The crow was on the back of the chair
		# across from him" — the kitchen bird; the bedroom one leaves this view.
		"strip": ["Crow_", "HP_Crow", "Kitchen_Crow", "HP_Kitchen_Crow", "Hexagon_Eighth_Piece", "Hexagon_Face_"],
		"camera_origin": Vector3(3.60, 1.62, -2.00),
		"camera_rotation": Vector3(-0.109, deg_to_rad(83.5), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.40, 0.56, 0.80, 1), "sky_horizon": Color(0.84, 0.86, 0.84, 1),
			"ground_horizon": Color(0.42, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.16, 1),
			"ambient_color": Color(0.82, 0.82, 0.80, 1), "ambient_energy": 0.90, "fog_color": Color(0.80, 0.82, 0.80, 1)},
		"suppress_input": true,
	},
	# VOL 4's SCRAPBOOK DESK (2026-10-16, build_writers_desk.py; draft 1).
	# Room 5.0 x 5.6 (godot x in [-2.5, 2.5], z in [0, -5.6], ceil 2.7): the
	# desk against the N wall at godot (-0.55, -5.18), the corkboard above it,
	# the N window just east of it onto the street, the bed on the W wall,
	# books on the E, the door in the S wall at x 1.45. Plays the vols 1-4
	# image names vol4_desk_night / _dawn / bedroom_desk / corkboard_night /
	# betterment_* (resources/vn/bg_places.json).
	"writers_desk": {
		"scene": "res://scenes/locales/writers_desk.tscn",
		"requires_glb": "res://assets/3d/locales/writers_desk.glb",
		# over the chair's shoulder: the desk, the lamp, the board, the window
		"camera_origin": Vector3(0.75, 1.45, -3.15),
		"camera_rotation": Vector3(-0.058, deg_to_rad(30.0), 0.0),
		"fov": 56.0,
		"suppress_input": true,
	},
	"writers_desk_board": {
		"scene": "res://scenes/locales/writers_desk.tscn",
		"requires_glb": "res://assets/3d/locales/writers_desk.glb",
		# the corkboard close: four clippings, the gaps, the red string
		"camera_origin": Vector3(-0.2, 1.55, -4.2),
		"camera_rotation": Vector3(0.05, deg_to_rad(17.5), 0.0),
		"fov": 50.0,
		"suppress_input": true,
	},
	"writers_desk_room": {
		"scene": "res://scenes/locales/writers_desk.tscn",
		"requires_glb": "res://assets/3d/locales/writers_desk.glb",
		# from the door: the bed, the desk under the board, the window
		"camera_origin": Vector3(1.9, 1.55, -0.7),
		"camera_rotation": Vector3(-0.142, deg_to_rad(39.6), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	# (2026-10-30, draft 3) vol4_drawer's eleven scenes: "The bottom drawer
	# sticks, then gives. Green hanging folders, the tabs typed ONEIRONAUTICS
	# INC." From beside the chair, down into the pulled file drawer, the
	# desk's edge and the lamp above.
	"writers_desk_drawer": {
		"scene": "res://scenes/locales/writers_desk.tscn",
		"requires_glb": "res://assets/3d/locales/writers_desk.glb",
		"camera_origin": Vector3(0.30, 1.15, -4.00),
		"camera_rotation": Vector3(-0.90, 0.47, 0.0),
		"fov": 52.0,
		"strip": ["Desk_Drawer_2"],
		"suppress_input": true,
	},
	"writers_desk_dawn": {
		"scene": "res://scenes/locales/writers_desk.tscn",
		"requires_glb": "res://assets/3d/locales/writers_desk.glb",
		# "The desk near dawn. Every drawer pulled. The corkboard in the window light."
		"camera_origin": Vector3(0.75, 1.45, -3.15),
		"camera_rotation": Vector3(-0.058, deg_to_rad(30.0), 0.0),
		"fov": 56.0,
		# (draft 3) "Every drawer pulled out": the open middle and file drawers
		# are tagged for this view; the closed fronts leave it
		# (draft 4) the red string goes brown and the desk chair is pushed back:
		# the dawn's own (Dawn_*__writers_desk_dawn) replace them
		"strip": ["Desk_Drawer_1", "Desk_Drawer_2", "Board_String_", "Desk_Chair"],
		"env": {"sky_top": Color(0.46, 0.54, 0.70, 1), "sky_horizon": Color(0.86, 0.80, 0.74, 1),
			"ground_horizon": Color(0.40, 0.40, 0.42, 1), "ground_bottom": Color(0.16, 0.16, 0.18, 1),
			"ambient_color": Color(0.70, 0.72, 0.80, 1), "ambient_energy": 0.80, "fog_color": Color(0.64, 0.66, 0.72, 1)},
		"suppress_input": true,
	},
	"writers_desk_dawn_gone": {
		"scene": "res://scenes/locales/writers_desk.tscn",
		"requires_glb": "res://assets/3d/locales/writers_desk.glb",
		# (2026-10-31) "When they look again the man at the door is gone and the car
		# is gone and the street is wet." The dawn set without the man and the
		# por puesto (tagged __writers_desk_dawn alone); the street sheens
		# (DawnWet__writers_desk_dawn_gone).
		"camera_origin": Vector3(0.75, 1.45, -3.15),
		"camera_rotation": Vector3(-0.058, deg_to_rad(30.0), 0.0),
		"fov": 56.0,
		# (draft 3) "Every drawer pulled out": the open middle and file drawers
		# are tagged for this view; the closed fronts leave it
		# (draft 4) the red string goes brown and the desk chair is pushed back:
		# the dawn's own (Dawn_*__writers_desk_dawn) replace them
		"strip": ["Desk_Drawer_1", "Desk_Drawer_2", "Board_String_", "Desk_Chair"],
		"env": {"sky_top": Color(0.46, 0.54, 0.70, 1), "sky_horizon": Color(0.86, 0.80, 0.74, 1),
			"ground_horizon": Color(0.40, 0.40, 0.42, 1), "ground_bottom": Color(0.16, 0.16, 0.18, 1),
			"ambient_color": Color(0.70, 0.72, 0.80, 1), "ambient_energy": 0.80, "fog_color": Color(0.64, 0.66, 0.72, 1)},
		"suppress_input": true,
	},
	# THE SCHOOL (2026-10-16, build_small_wood_high.py; draft 1): vol 2's
	# Small Wood Senior High and vol 4's middle school, one building — the
	# hall along godot z 0..-3.2 (x -24..24), the gym north of it (x -24..4,
	# z -3.2..-21.2, 7.5 m high; the court centre at (-9, -12.2)), the
	# locker room (x 4..14), and south of the hall the classroom (x -14..-4),
	# the art room (-4..6) and the computer lab (6..16), z 0..9.
	"small_wood_high_gym": {
		"scene": "res://scenes/locales/small_wood_high.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_high.glb",
		# the hearing: from the top bleacher row, over the gallery's chairs to the podium and the board's table
		"camera_origin": Vector3(-5.0, 2.6, -5.4),
		"camera_rotation": Vector3(-0.199, deg_to_rad(30.5), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"small_wood_high_hall": {
		"scene": "res://scenes/locales/small_wood_high.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_high.glb",
		# the hall east past the lockers, the trophy case on the left, the stairwell at the far end
		"camera_origin": Vector3(-20.0, 1.6, -1.6),
		"camera_rotation": Vector3(-0.03, deg_to_rad(-90.0), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"small_wood_high_locker": {
		"scene": "res://scenes/locales/small_wood_high.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_high.glb",
		# Coach Kordowski's locker room: from the east end down the aisle between the rows
		"camera_origin": Vector3(13.4, 1.6, -5.8),
		"camera_rotation": Vector3(-0.06, deg_to_rad(90.0), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"small_wood_high_class": {
		"scene": "res://scenes/locales/small_wood_high.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_high.glb",
		# the classroom from the back corner: desks in rows, the chalkboard
		"camera_origin": Vector3(-4.6, 1.6, 1.0),
		"camera_rotation": Vector3(-0.044, deg_to_rad(112.6), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"small_wood_high_art": {
		"scene": "res://scenes/locales/small_wood_high.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_high.glb",
		# the art room: worktables, the easels, the windows
		"camera_origin": Vector3(5.4, 1.7, 0.6),
		"camera_rotation": Vector3(-0.087, deg_to_rad(126.3), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"small_wood_high_lab": {
		"scene": "res://scenes/locales/small_wood_high.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_high.glb",
		# the computer lab: three rows of machines, the sign
		"camera_origin": Vector3(15.4, 1.7, 0.6),
		"camera_rotation": Vector3(-0.087, deg_to_rad(126.3), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	# THE LINK HOUSE (2026-10-17, build_link_house.py; draft 1): vol 3's
	# family house in Texas, TWO STOREYS (draft 2, 2026-10-23, the user) — the
	# living room (two storeys tall, the stair along its N wall) and kitchen
	# across the front (godot z 0..-5.5), the hall; UPSTAIRS (floor at godot
	# y 2.9) the bathroom at the stair's head (x -6.5..-3.7), the second
	# bedroom, Andy's room (x 1.6..6.5) at the back (z -6.7..-10.5); the
	# master over the kitchen. The base scene is
	# night on the lamps; the day presets lift the environment and add
	# their window light by name (`__<preset>` in link_house.tscn).
	"andy_house_porch": {
		"scene": "res://scenes/locales/link_house.tscn",
		"requires_glb": "res://assets/3d/locales/link_house.glb",
		# the front porch (the user, 2026-10-23): the swing (the user, 2026-10-24: "The porch
		# should have a porch swing"), the rail, the large pasture down to the river. Pass 168:
		# from the E end looking W along the porch so the swing and the pasture share the frame.
		"camera_origin": Vector3(-0.6, 1.45, 1.35),
		"camera_rotation": Vector3(-0.05, deg_to_rad(118.0), 0.0),
		"fov": 70.0,
		"env": {"sky_top": Color(0.46, 0.62, 0.86, 1), "sky_horizon": Color(0.86, 0.88, 0.90, 1),
			"ground_horizon": Color(0.52, 0.50, 0.46, 1), "ground_bottom": Color(0.24, 0.22, 0.20, 1),
			"ambient_color": Color(0.86, 0.88, 0.90, 1), "ambient_energy": 0.95, "fog_color": Color(0.78, 0.82, 0.86, 1)},
		"suppress_input": true,
	},
	"andy_house_front": {
		"scene": "res://scenes/locales/link_house.tscn",
		"requires_glb": "res://assets/3d/locales/link_house.glb",
		# the house from the path by the pasture gate: two storeys, the porch across the front
		"camera_origin": Vector3(2.5, 1.15, 16.0),
		"camera_rotation": Vector3(0.06, deg_to_rad(7.0), 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.46, 0.62, 0.86, 1), "sky_horizon": Color(0.86, 0.88, 0.90, 1),
			"ground_horizon": Color(0.52, 0.50, 0.46, 1), "ground_bottom": Color(0.24, 0.22, 0.20, 1),
			"ambient_color": Color(0.86, 0.88, 0.90, 1), "ambient_energy": 0.95, "fog_color": Color(0.78, 0.82, 0.86, 1)},
		"suppress_input": true,
	},
	"andy_house_carport": {
		"scene": "res://scenes/locales/link_house.tscn",
		"requires_glb": "res://assets/3d/locales/link_house.glb",
		# the large covered carport from the drive: the truck, the back door to the mudroom, the two storage rooms
		"camera_origin": Vector3(22.0, 1.15, -6.5),
		"camera_rotation": Vector3(-0.02, deg_to_rad(78.0), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.46, 0.62, 0.86, 1), "sky_horizon": Color(0.86, 0.88, 0.90, 1),
			"ground_horizon": Color(0.52, 0.50, 0.46, 1), "ground_bottom": Color(0.24, 0.22, 0.20, 1),
			"ambient_color": Color(0.86, 0.88, 0.90, 1), "ambient_energy": 0.95, "fog_color": Color(0.78, 0.82, 0.86, 1)},
		"suppress_input": true,
	},
	"andy_house_stair": {
		"scene": "res://scenes/locales/link_house.tscn",
		"requires_glb": "res://assets/3d/locales/link_house.glb",
		# from the foot of the stair (pass 152; pass 151's from the landing read as a hall): up the stair along the wall to the landing, the balcony over it
		"camera_origin": Vector3(-0.7, 1.45, -3.7),
		"camera_rotation": Vector3(0.24, deg_to_rad(80.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"andy_house_porch_dusk": {
		"scene": "res://scenes/locales/link_house.tscn",
		"requires_glb": "res://assets/3d/locales/link_house.glb",
		# the porch at dusk (pass 152): the porch light on, the pasture going blue, the last light over the river's trees
		# (pass 168: the same setup as the day porch — the swing in frame)
		"camera_origin": Vector3(-0.6, 1.45, 1.35),
		"camera_rotation": Vector3(-0.05, deg_to_rad(118.0), 0.0),
		"fov": 70.0,
		"env": {"sky_top": Color(0.20, 0.22, 0.40, 1), "sky_horizon": Color(0.92, 0.56, 0.36, 1),
			"ground_horizon": Color(0.30, 0.24, 0.24, 1), "ground_bottom": Color(0.10, 0.09, 0.10, 1),
			"ambient_color": Color(0.52, 0.48, 0.62, 1), "ambient_energy": 0.55, "fog_color": Color(0.56, 0.44, 0.44, 1)},
		"suppress_input": true,
	},
	"andy_house_front_night": {
		"scene": "res://scenes/locales/link_house.tscn",
		"requires_glb": "res://assets/3d/locales/link_house.glb",
		# the house from the pasture gate at night (pass 154): the porch light, the windows lit, the carport dark, the moon over the roof
		"camera_origin": Vector3(2.5, 1.15, 16.0),
		"camera_rotation": Vector3(0.06, deg_to_rad(7.0), 0.0),
		"fov": 60.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.12, 1), "sky_horizon": Color(0.14, 0.16, 0.26, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.36, 0.40, 0.56, 1), "ambient_energy": 0.30, "fog_color": Color(0.10, 0.11, 0.16, 1)},
		"suppress_input": true,
	},
	"andy_house_kitchen": {
		"scene": "res://scenes/locales/link_house.tscn",
		"requires_glb": "res://assets/3d/locales/link_house.glb",
		# "Tony is looking at me, across from the table. The magazine sits between us."
		"camera_origin": Vector3(-1.2, 1.5, -0.9),
		"camera_rotation": Vector3(-0.10, deg_to_rad(-64.4), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.20, 0.26, 0.46, 1), "sky_horizon": Color(0.86, 0.56, 0.40, 1),
			"ground_horizon": Color(0.30, 0.24, 0.22, 1), "ground_bottom": Color(0.10, 0.09, 0.10, 1),
			"ambient_color": Color(0.70, 0.60, 0.54, 1), "ambient_energy": 0.55, "fog_color": Color(0.40, 0.32, 0.30, 1)},
		"suppress_input": true,
	},
	"andy_house_living": {
		"scene": "res://scenes/locales/link_house.tscn",
		"requires_glb": "res://assets/3d/locales/link_house.glb",
		# "Nick was asleep on the couch ... the television showing a scary movie marathon."
		"camera_origin": Vector3(-5.8, 1.6, -0.6),
		"camera_rotation": Vector3(-0.14, deg_to_rad(-43.9), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"andy_house_bath": {
		"scene": "res://scenes/locales/link_house.tscn",
		"requires_glb": "res://assets/3d/locales/link_house.glb",
		# "My dad puts his ear to the bathroom door." — day, the frosted window lit
		"camera_origin": Vector3(-5.30, 4.45, -6.95),
		"camera_rotation": Vector3(-0.14, 0.0, 0.0),
		"fov": 76.0,
		"env": {"sky_top": Color(0.52, 0.66, 0.86, 1), "sky_horizon": Color(0.86, 0.88, 0.90, 1),
			"ground_horizon": Color(0.52, 0.50, 0.46, 1), "ground_bottom": Color(0.24, 0.22, 0.20, 1),
			"ambient_color": Color(0.86, 0.88, 0.90, 1), "ambient_energy": 1.05, "fog_color": Color(0.74, 0.76, 0.78, 1)},
		"suppress_input": true,
	},
	"andy_house_bath_night": {
		"scene": "res://scenes/locales/link_house.tscn",
		"requires_glb": "res://assets/3d/locales/link_house.glb",
		# "It's the middle of the night or early in the morning." — the vanity bar only
		"camera_origin": Vector3(-5.30, 4.45, -6.95),
		"camera_rotation": Vector3(-0.14, 0.0, 0.0),
		"fov": 76.0,
		"suppress_input": true,
	},
	"andy_house_bedroom": {
		"scene": "res://scenes/locales/link_house.tscn",
		"requires_glb": "res://assets/3d/locales/link_house.glb",
		# Andy's room by day, from the door: the bed, the desk under the window
		"camera_origin": Vector3(3.4, 4.45, -7.05),
		"camera_rotation": Vector3(-0.10, deg_to_rad(-36.7), 0.0),
		"fov": 66.0,
		"env": {"sky_top": Color(0.52, 0.66, 0.86, 1), "sky_horizon": Color(0.86, 0.88, 0.90, 1),
			"ground_horizon": Color(0.52, 0.50, 0.46, 1), "ground_bottom": Color(0.24, 0.22, 0.20, 1),
			"ambient_color": Color(0.80, 0.82, 0.86, 1), "ambient_energy": 0.80, "fog_color": Color(0.70, 0.72, 0.74, 1)},
		"suppress_input": true,
	},
	"andy_house_bedroom_night": {
		"scene": "res://scenes/locales/link_house.tscn",
		"requires_glb": "res://assets/3d/locales/link_house.glb",
		# "By that evening, I was back home quiet and moody."
		"camera_origin": Vector3(3.4, 4.45, -7.05),
		"camera_rotation": Vector3(-0.10, deg_to_rad(-36.7), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"andy_house_bedroom_lamp": {
		"scene": "res://scenes/locales/link_house.tscn",
		"requires_glb": "res://assets/3d/locales/link_house.glb",
		# "I rummage through my bedroom for a book" / "Men get quiet when they need help." — pass 155: from the bed by the lamp, across the room to the shelves and the books pulled out onto the floor
		"camera_origin": Vector3(5.5, 4.20, -8.9),
		"camera_rotation": Vector3(-0.16, deg_to_rad(88.0), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	# THE SMALL WOOD RANCH (2026-10-17, build_small_wood_ranch.py; draft 1):
	# vol 2's narrator's room in the family's old ranch house (godot x
	# -1.9..1.9, z 0..-4.2) and the second house on the property (x 30..34).
	"ranch_bedroom_night": {
		"scene": "res://scenes/locales/small_wood_farmhouse.tscn",
		# (2026-10-27) THE LINK HOME, unified (Andy): the narrator's room is upstairs in the farmhouse
		"requires_glb": "res://assets/3d/locales/small_wood_farmhouse.glb",
		# "I'd just look out my window at the moon on the night horizon, falling behind the many trees"
		"camera_origin": Vector3(-4.700, 4.143, -6.250),
		"camera_rotation": Vector3(-0.08, deg_to_rad(29.7), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"ranch_bedroom_lamp": {
		"scene": "res://scenes/locales/small_wood_farmhouse.tscn",
		# (2026-10-27) THE LINK HOME, unified (Andy): the narrator's room is upstairs in the farmhouse
		"requires_glb": "res://assets/3d/locales/small_wood_farmhouse.glb",
		# "The paperback's pages had gone soft at the corners, the house dark and quiet around the lamp."
		"camera_origin": Vector3(-5.600, 3.843, -8.400),
		"camera_rotation": Vector3(-0.20, deg_to_rad(31.6), 0.0),
		"fov": 52.0,
		"suppress_input": true,
	},
	"ranch_bedroom_day": {
		"scene": "res://scenes/locales/small_wood_farmhouse.tscn",
		# (2026-10-27) THE LINK HOME, unified (Andy): the narrator's room is upstairs in the farmhouse
		"requires_glb": "res://assets/3d/locales/small_wood_farmhouse.glb",
		# "the room" up the hill, the same afternoon: the plank blinds, the clock radio's nightstand
		"camera_origin": Vector3(-4.700, 4.143, -6.250),
		"camera_rotation": Vector3(-0.08, deg_to_rad(29.7), 0.0),
		"fov": 66.0,
		"env": {"sky_top": Color(0.56, 0.64, 0.74, 1), "sky_horizon": Color(0.84, 0.86, 0.86, 1),
			"ground_horizon": Color(0.40, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.18, 1),
			"ambient_color": Color(0.78, 0.80, 0.82, 1), "ambient_energy": 0.80, "fog_color": Color(0.66, 0.70, 0.72, 1)},
		"suppress_input": true,
	},
	"ranch_home_day": {
		"scene": "res://scenes/locales/small_wood_farmhouse.tscn",
		# (2026-10-27) THE LINK HOME, unified (Andy): the narrator's room is upstairs in the farmhouse
		"requires_glb": "res://assets/3d/locales/small_wood_farmhouse.glb",
		# vol 3 ch4, "back home" by day: the same room as it is, the clock radio on the nightstand (the house ten miles inland, "on the coast")
		"camera_origin": Vector3(-4.700, 4.143, -6.250),
		"camera_rotation": Vector3(-0.08, deg_to_rad(29.7), 0.0),
		"fov": 66.0,
		"env": {"sky_top": Color(0.56, 0.64, 0.74, 1), "sky_horizon": Color(0.84, 0.86, 0.86, 1),
			"ground_horizon": Color(0.40, 0.44, 0.38, 1), "ground_bottom": Color(0.18, 0.20, 0.18, 1),
			"ambient_color": Color(0.78, 0.80, 0.82, 1), "ambient_energy": 0.80, "fog_color": Color(0.66, 0.70, 0.72, 1)},
		"suppress_input": true,
	},
	"ranch_second_house": {
		"scene": "res://scenes/locales/small_wood_farmhouse.tscn",
		# (2026-10-27) THE LINK HOME, unified (Andy): the narrator's room is upstairs in the farmhouse
		"requires_glb": "res://assets/3d/locales/small_wood_farmhouse.glb",
		# "I'd brought in a kerosene lamp to read by ... the walls shone through bare in places, stripped to the board."
		"camera_origin": Vector3(31.000, 1.500, 13.650),
		"camera_rotation": Vector3(-0.12, deg_to_rad(-16.8), 0.0),
		"fov": 72.0,
		"suppress_input": true,
	},
	"sleep_lab_entry": {
		"scene": "res://scenes/locales/sleep_lab.tscn",
		"requires_glb": "res://assets/3d/locales/sleep_lab.glb",
		# "The sleep study room is a small office with two beds." — from the door, the curtain in the far corner
		"camera_origin": Vector3(-1.35, 1.6, -0.55),
		"camera_rotation": Vector3(-0.10, deg_to_rad(-29.5), 0.0),
		"fov": 70.0,
		"suppress_input": true,
	},
	"sleep_lab_desk": {
		"scene": "res://scenes/locales/sleep_lab.tscn",
		"requires_glb": "res://assets/3d/locales/sleep_lab.glb",
		# "The test is done on the computer." — seated at the test desk, Kermit on the CRT; Jane's side frame-right
		"camera_origin": Vector3(1.05, 1.18, -1.05),
		"camera_rotation": Vector3(-0.12, deg_to_rad(-50.0), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"sleep_lab_night": {
		"scene": "res://scenes/locales/sleep_lab.tscn",
		"requires_glb": "res://assets/3d/locales/sleep_lab.glb",
		# "curtain glow" — 3 a.m. from Bed_A, the bookshelf between the beds, the curtain lit from behind
		"camera_origin": Vector3(-1.25, 0.95, -3.1),
		"camera_rotation": Vector3(-0.05, deg_to_rad(-66.0), 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.30, 0.34, 0.48, 1), "ambient_energy": 0.12, "fog_color": Color(0.06, 0.07, 0.10, 1)},
		"suppress_input": true,
	},
	"four_screens_wide": {
		"scene": "res://scenes/locales/sleep_lab.tscn",
		"requires_glb": "res://assets/3d/locales/sleep_lab.glb",
		# "We are locked in a large room, each wall taller than normal. White." — high in a corner over the chair island
		"camera_origin": Vector3(32.4, 5.6, -1.4),
		"camera_rotation": Vector3(-0.42, deg_to_rad(-45.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"four_screens_show": {
		"scene": "res://scenes/locales/sleep_lab.tscn",
		"requires_glb": "res://assets/3d/locales/sleep_lab.glb",
		# "It is cinema on four screens, all at once." — seated in the island, one wall full-frame, its neighbours at the edges
		"camera_origin": Vector3(40.8, 1.3, -8.2),
		"camera_rotation": Vector3(0.12, deg_to_rad(0.0), 0.0),
		"fov": 60.0,
		"env": {"ambient_color": Color(0.40, 0.40, 0.46, 1), "ambient_energy": 0.22, "fog_color": Color(0.10, 0.10, 0.12, 1)},
		"suppress_input": true,
	},
	"four_screens_beam": {
		"scene": "res://scenes/locales/sleep_lab.tscn",
		"requires_glb": "res://assets/3d/locales/sleep_lab.glb",
		# "Then a beam came down out of the dark at a slant, from very high up" — meld_seam_2_3 only: the room black, the stalk's eyes
		"camera_origin": Vector3(36.0, 1.0, -16.5),
		"camera_rotation": Vector3(0.20, deg_to_rad(-107.0), 0.0),
		"fov": 62.0,
		"env": {"ambient_color": Color(0.20, 0.20, 0.26, 1), "ambient_energy": 0.05, "fog_color": Color(0.02, 0.02, 0.03, 1)},
		"suppress_input": true,
	},
	"dabney_courtyard": {
		"scene": "res://scenes/locales/caltech_dabney.tscn",
		"requires_glb": "res://assets/3d/locales/caltech_dabney.glb",
		# "under the mural" - 2003, mid-afternoon: The Birth of God on the W wing, the palms, the arcade at left
		"camera_origin": Vector3(10.5, 1.6, -8.5),
		"camera_rotation": Vector3(0.05, deg_to_rad(88.0), 0.0),
		"fov": 70.0,
		"suppress_input": true,
	},
	"dabney_courtyard_1945": {
		"scene": "res://scenes/locales/caltech_dabney.tscn",
		"requires_glb": "res://assets/3d/locales/caltech_dabney.glb",
		# 1945: the same camera - no hoop, no speakers in the windows, no umbrella table, no murals
		"camera_origin": Vector3(10.5, 1.6, -8.5),
		"camera_rotation": Vector3(0.05, deg_to_rad(88.0), 0.0),
		"fov": 70.0,
		"suppress_input": true,
	},
	"dabney_side_yard": {
		"scene": "res://scenes/locales/caltech_dabney.tscn",
		"requires_glb": "res://assets/3d/locales/caltech_dabney.glb",
		# the couchmobile under its tarp, the overgrown ivy wall, Pasadena beyond (also the campus establishing shot)
		# (2026-10-30: 2 m from the tarp, the couchmobile filled the low frame and
		# the campus was a lawn and a hedge. Back down the yard to the SE, looking
		# NW: the house's E wing, the couchmobile against it, the palms — the
		# ch6 "establishing shots" panorama)
		# (2026-11-02) 1.3 m west and 4 deg right: the near palm's trunk stood
		# in the middle of the frame; it frames the right edge now
		"camera_origin": Vector3(26.2, 1.7, 6.8),
		"camera_rotation": Vector3(0.0698, 0.6981, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"dabney_game_room": {
		"scene": "res://scenes/locales/caltech_dabney.tscn",
		"requires_glb": "res://assets/3d/locales/caltech_dabney.glb",
		# "black leather couches" in a U facing the wall of screens; the fridges at right
		"camera_origin": Vector3(66.0, 1.65, -2.0),
		"camera_rotation": Vector3(-0.12, deg_to_rad(-12.0), 0.0),
		"fov": 70.0,
		"env": {"ambient_color": Color(0.34, 0.36, 0.50, 1), "ambient_energy": 0.42, "fog_color": Color(0.06, 0.06, 0.09, 1)},
		"suppress_input": true,
	},
	"dabney_couch": {
		"scene": "res://scenes/locales/caltech_dabney.tscn",
		"requires_glb": "res://assets/3d/locales/caltech_dabney.glb",
		# "Afternoon, nobody up yet" - sunk in the back couch, the screens ahead
		"camera_origin": Vector3(64.6, 1.05, -3.9),
		"camera_rotation": Vector3(0.02, deg_to_rad(-15.0), 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.34, 0.36, 0.50, 1), "ambient_energy": 0.42, "fog_color": Color(0.06, 0.06, 0.09, 1)},
		"suppress_input": true,
	},
	"dabney_couch_carving": {
		"scene": "res://scenes/locales/caltech_dabney.tscn",
		"requires_glb": "res://assets/3d/locales/caltech_dabney.glb",
		# vol 4's poem: close and low in front of the carved couch, across its
		# back cushions (pass 144: the old setup stood behind its back and saw
		# the cuts edge-on)
		"camera_origin": Vector3(66.2, 0.95, -5.0),
		"camera_rotation": Vector3(-0.21, deg_to_rad(142.0), 0.0),
		"fov": 64.0,
		"env": {"ambient_color": Color(0.34, 0.36, 0.50, 1), "ambient_energy": 0.42, "fog_color": Color(0.06, 0.06, 0.09, 1)},
		"suppress_input": true,
	},
	"spencer_room": {
		"scene": "res://scenes/locales/caltech_dabney.tscn",
		"requires_glb": "res://assets/3d/locales/caltech_dabney.glb",
		# Spencer on the floor in his blanket with the laptop; the frames on the wall, the long Contra sketch
		"camera_origin": Vector3(84.05, 1.85, -2.2),
		"camera_rotation": Vector3(-0.40, deg_to_rad(76.0), 0.0),
		"fov": 70.0,
		"env": {"ambient_color": Color(0.84, 0.82, 0.76, 1), "ambient_energy": 0.45, "fog_color": Color(0.70, 0.70, 0.68, 1)},
		"suppress_input": true,
	},
	"caltech_tunnels": {
		"scene": "res://scenes/locales/caltech_dabney.tscn",
		"requires_glb": "res://assets/3d/locales/caltech_dabney.glb",
		# 2003, night: graffiti on everything, down the corridor to its vanishing point
		"camera_origin": Vector3(101.6, 1.6, -4.0),
		"camera_rotation": Vector3(0.0, deg_to_rad(0.0), 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.70, 0.72, 0.70, 1), "ambient_energy": 0.36, "fog_color": Color(0.30, 0.32, 0.30, 1)},
		"suppress_input": true,
	},
	"caltech_hallway_1945": {
		"scene": "res://scenes/locales/caltech_dabney.tscn",
		"requires_glb": "res://assets/3d/locales/caltech_dabney.glb",
		# 1945: the same corridor bare, "florescent ugly", toward the clinic
		"camera_origin": Vector3(101.6, 1.6, -4.0),
		"camera_rotation": Vector3(0.0, deg_to_rad(0.0), 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.66, 0.74, 0.62, 1), "ambient_energy": 0.36, "fog_color": Color(0.30, 0.34, 0.28, 1)},
		"suppress_input": true,
	},
	"caltech_bare_room": {
		"scene": "res://scenes/locales/caltech_dabney.tscn",
		"requires_glb": "res://assets/3d/locales/caltech_dabney.glb",
		# 1945: "Not very big at all." - the one bulb on, the door propped open
		"camera_origin": Vector3(106.1, 1.65, -8.95),
		"camera_rotation": Vector3(-0.15, deg_to_rad(116.0), 0.0),
		"fov": 74.0,
		"env": {"ambient_color": Color(0.70, 0.70, 0.66, 1), "ambient_energy": 0.18, "fog_color": Color(0.20, 0.20, 0.18, 1)},
		"suppress_input": true,
	},
	"caltech_bare_room_dark": {
		"scene": "res://scenes/locales/caltech_dabney.tscn",
		"requires_glb": "res://assets/3d/locales/caltech_dabney.glb",
		# 1945, waking: dark on the cement, the light under the door
		"camera_origin": Vector3(105.4, 0.25, -7.0),
		"camera_rotation": Vector3(0.0, deg_to_rad(75.0), 0.0),
		"fov": 70.0,
		"env": {"ambient_color": Color(0.40, 0.46, 0.42, 1), "ambient_energy": 0.03, "fog_color": Color(0.02, 0.02, 0.02, 1)},
		"suppress_input": true,
	},
	"lax_gate": {
		"scene": "res://scenes/locales/airport_cabin.tscn",
		"requires_glb": "res://assets/3d/locales/airport_cabin.glb",
		# "Janessa waits at LAX for the flight to up up and away." - the seating, the concourse, the store lit across it
		"camera_origin": Vector3(-8.5, 1.6, -12.5),
		"camera_rotation": Vector3(-0.04, deg_to_rad(-40.0), 0.0),
		"fov": 68.0,
		"suppress_input": true,
	},
	"lax_store": {
		"scene": "res://scenes/locales/airport_cabin.tscn",
		"requires_glb": "res://assets/3d/locales/airport_cabin.glb",
		# "She buys books and gifts in the airport convenience store." - its glass front from the concourse
		"camera_origin": Vector3(-1.0, 1.6, -21.0),
		"camera_rotation": Vector3(-0.04, deg_to_rad(-85.0), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"lax_seat_close": {
		"scene": "res://scenes/locales/airport_cabin.tscn",
		"requires_glb": "res://assets/3d/locales/airport_cabin.glb",
		# her lists and pen, the small bag, the shop bag with the card - over the seats
		"camera_origin": Vector3(-4.3, 1.45, -16.2),
		"camera_rotation": Vector3(-0.51, deg_to_rad(23.0), 0.0),
		"fov": 58.0,
		"suppress_input": true,
	},
	"plane_night": {
		"scene": "res://scenes/locales/airport_cabin.tscn",
		"requires_glb": "res://assets/3d/locales/airport_cabin.glb",
		# "seated at the window" - across his row from the aisle: the armrest up, the cups, the lamp on, the black window
		"camera_origin": Vector3(59.3, 1.15, -7.75),
		"camera_rotation": Vector3(-0.08, deg_to_rad(-90.0), 0.0),
		"fov": 56.0,
		"env": {"ambient_color": Color(0.40, 0.44, 0.66, 1), "ambient_energy": 0.10, "fog_color": Color(0.04, 0.04, 0.08, 1)},
		"suppress_input": true,
	},
	"plane_day": {
		"scene": "res://scenes/locales/airport_cabin.tscn",
		"requires_glb": "res://assets/3d/locales/airport_cabin.glb",
		# "flight number one" - the same row by day: the notebook on his tray, the shades up
		"camera_origin": Vector3(59.3, 1.15, -7.75),
		"camera_rotation": Vector3(-0.08, deg_to_rad(-90.0), 0.0),
		"fov": 56.0,
		"env": {"ambient_color": Color(0.86, 0.88, 0.92, 1), "ambient_energy": 0.55, "fog_color": Color(0.80, 0.82, 0.86, 1)},
		"suppress_input": true,
	},
	"plane_vol4": {
		"scene": "res://scenes/locales/airport_cabin.tscn",
		"requires_glb": "res://assets/3d/locales/airport_cabin.glb",
		# "i fall asleep among strangers" - down the aisle, the cabin full and dim, most shades down
		"camera_origin": Vector3(60.0, 1.5, -0.6),
		"camera_rotation": Vector3(-0.05, deg_to_rad(0.0), 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.70, 0.64, 0.58, 1), "ambient_energy": 0.22, "fog_color": Color(0.20, 0.18, 0.16, 1)},
		"suppress_input": true,
	},
	"onei_office": {
		"scene": "res://scenes/locales/dean_offices.tscn",
		"requires_glb": "res://assets/3d/locales/dean_offices.glb",
		# "Dickens Dean unlocks the door and goes in" - from the street door: the three desks, the goggles
		# (2026-10-29) in from the door corner to mid-room, N to the three
		# desks under the clerestory ("This is your new office."; the goggles
		# at each, the business card on Jacob's), the playtest table's end at
		# frame left — from the door it was a white floor with furniture far
		# off. Ambient 0.60 → 0.42: the walls had burnt to white.
		"camera_origin": Vector3(0.3, 1.6, -3.2),
		"camera_rotation": Vector3(-0.07, 0.0, 0.0),
		"fov": 62.0,
		"env": {"ambient_color": Color(0.90, 0.88, 0.84, 1), "ambient_energy": 0.42, "fog_color": Color(0.80, 0.82, 0.84, 1)},
		"suppress_input": true,
	},
	"onei_office_desk": {
		"scene": "res://scenes/locales/dean_offices.tscn",
		"requires_glb": "res://assets/3d/locales/dean_offices.glb",
		# at Faust's desk: the goggles, Jacob's with the card beside it
		"camera_origin": Vector3(-5.4, 1.25, -6.6),
		"camera_rotation": Vector3(-0.10, deg_to_rad(-62.0), 0.0),
		"fov": 64.0,
		"env": {"ambient_color": Color(0.90, 0.90, 0.88, 1), "ambient_energy": 0.60, "fog_color": Color(0.80, 0.82, 0.84, 1)},
		"suppress_input": true,
	},
	"onei_office_door": {
		"scene": "res://scenes/locales/dean_offices.tscn",
		"requires_glb": "res://assets/3d/locales/dean_offices.glb",
		# the debrief: back toward the street door and the daylight
		"camera_origin": Vector3(2.0, 1.6, -7.4),
		"camera_rotation": Vector3(-0.04, deg_to_rad(139.0), 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.90, 0.90, 0.88, 1), "ambient_energy": 0.60, "fog_color": Color(0.80, 0.82, 0.84, 1)},
		"suppress_input": true,
	},
	"tutorial_lobby": {
		"scene": "res://scenes/locales/dean_offices.tscn",
		"requires_glb": "res://assets/3d/locales/dean_offices.glb",
		# "These office spaces were carved out of imagination" - Hazy: Olivia at her console, the television
		"camera_origin": Vector3(37.0, 1.6, -0.9),
		"camera_rotation": Vector3(-0.04, deg_to_rad(10.0), 0.0),
		"fov": 70.0,
		# (2026-11-02) ambient 1.10 -> 0.78: the white room blew out to one flat
		# white; "too smooth to be real" still, but the planes read
		"env": {"ambient_color": Color(1.0, 0.98, 0.96, 1), "ambient_energy": 0.78, "fog_color": Color(0.94, 0.94, 0.96, 1)},
		"suppress_input": true,
	},
	"club_office": {
		"scene": "res://scenes/locales/dean_offices.tscn",
		"requires_glb": "res://assets/3d/locales/dean_offices.glb",
		# the briefing: the three shirts and four devices on the table, Dean's desk behind, the club through the door
		"camera_origin": Vector3(62.6, 1.6, -0.9),
		"camera_rotation": Vector3(-0.16, deg_to_rad(-15.0), 0.0),
		"fov": 70.0,
		"env": {"ambient_color": Color(0.70, 0.58, 0.70, 1), "ambient_energy": 0.55, "fog_color": Color(0.12, 0.08, 0.12, 1)},
		"suppress_input": true,
	},
	"club_office_after": {
		"scene": "res://scenes/locales/dean_offices.tscn",
		"requires_glb": "res://assets/3d/locales/dean_offices.glb",
		# "The office is very quiet without his voice in it." - Aria at rest under the sheet
		"camera_origin": Vector3(60.8, 1.5, -1.2),
		"camera_rotation": Vector3(-0.12, deg_to_rad(-60.0), 0.0),
		"fov": 68.0,
		"env": {"ambient_color": Color(0.52, 0.46, 0.58, 1), "ambient_energy": 0.34, "fog_color": Color(0.06, 0.05, 0.08, 1)},
		"suppress_input": true,
	},
	"dean_monitor_room": {
		"scene": "res://scenes/locales/dean_offices.tscn",
		"requires_glb": "res://assets/3d/locales/dean_offices.glb",
		# "stands alone in the center of computer monitors" - from a screen, back to the centre and the door
		"camera_origin": Vector3(102.4, 1.55, -3.2),
		"camera_rotation": Vector3(-0.04, deg_to_rad(-90.0), 0.0),
		"fov": 66.0,
		# (2026-11-08) a night sky over the Pacific, seen through the west glass
		"env": {"ambient_color": Color(0.40, 0.44, 0.60, 1), "ambient_energy": 0.18, "fog_color": Color(0.04, 0.05, 0.08, 1),
			"sky_top": Color(0.03, 0.04, 0.10, 1), "sky_horizon": Color(0.17, 0.18, 0.30, 1),
			"ground_horizon": Color(0.08, 0.10, 0.16, 1), "ground_bottom": Color(0.03, 0.04, 0.06, 1)},
		"suppress_input": true,
	},
	"dean_tower_corridor": {
		"scene": "res://scenes/locales/dean_offices.tscn",
		"requires_glb": "res://assets/3d/locales/dean_offices.glb",
		# "These are the things you probably shouldn't see" - the corridor, the city, the door at the end
		"camera_origin": Vector3(142.0, 1.6, -1.0),
		# (2026-10-30) turned toward the glass so the night city is half the frame,
		# its glow on the sky (the corridor read as a black tube)
		"camera_rotation": Vector3(0.0, deg_to_rad(-24.0), 0.0),
		"fov": 66.0,
		"env": {"sky_top": Color(0.03, 0.04, 0.08, 1), "sky_horizon": Color(0.26, 0.18, 0.16, 1),
			"ground_horizon": Color(0.14, 0.11, 0.11, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1),
			"ambient_color": Color(0.50, 0.50, 0.60, 1), "ambient_energy": 0.28, "fog_color": Color(0.16, 0.12, 0.12, 1), "fog_sky": 0.2},
		"suppress_input": true,
	},
	"ballfield_dugout": {
		"scene": "res://scenes/locales/little_league.tscn",
		"requires_glb": "res://assets/3d/locales/little_league.glb",
		# "I was sitting next to Dad and a kid named Cody." - seated on the bench at its W end (pass 157), looking along it: the gloves and helmets, the bat rack, the mouth and the field through the fence
		"camera_origin": Vector3(-13.2, 1.05, 8.0),
		"camera_rotation": Vector3(-0.04, deg_to_rad(-58.0), 0.0),
		"fov": 68.0,
		"env": {"sky_top": Color(0.42, 0.60, 0.88, 1), "sky_horizon": Color(0.88, 0.90, 0.88, 1), "ground_horizon": Color(0.62, 0.60, 0.40, 1), "ground_bottom": Color(0.30, 0.30, 0.20, 1), "ambient_color": Color(0.92, 0.90, 0.84, 1), "ambient_energy": 1.0, "fog_color": Color(0.86, 0.86, 0.80, 1)},
		"strip": ["Game_Field_"],   # (2026-10-30) the game in the other state
		"suppress_input": true,
		"far": 300.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"ballfield_third_base": {
		"scene": "res://scenes/locales/little_league.tscn",
		"requires_glb": "res://assets/3d/locales/little_league.glb",
		# "I sat on third" - from the bag, in at the batter and "the dusty home plate"
		"camera_origin": Vector3(-18.0, 1.3, -0.6),
		"camera_rotation": Vector3(-0.03, deg_to_rad(-90.0), 0.0),
		"fov": 40.0,   # (2026-10-30) in on the batter, the catcher, the ump
		"env": {"sky_top": Color(0.42, 0.60, 0.88, 1), "sky_horizon": Color(0.88, 0.90, 0.88, 1), "ground_horizon": Color(0.62, 0.60, 0.40, 1), "ground_bottom": Color(0.30, 0.30, 0.20, 1), "ambient_color": Color(0.92, 0.90, 0.84, 1), "ambient_energy": 1.0, "fog_color": Color(0.86, 0.86, 0.80, 1)},
		"strip": ["Game_Field_"],   # (2026-10-30) the game in the other state
		"suppress_input": true,
		"far": 300.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"ballfield_mound": {
		"scene": "res://scenes/locales/little_league.tscn",
		"requires_glb": "res://assets/3d/locales/little_league.glb",
		# "Chris stepped forward and down the mound" - from first base, the catcher beyond
		"camera_origin": Vector3(1.2, 1.3, -18.8),
		"camera_rotation": Vector3(-0.03, deg_to_rad(150.0), 0.0),
		"fov": 40.0,   # (2026-10-30) in on Chris and home: at 60 deg the players were specks
		"env": {"sky_top": Color(0.42, 0.60, 0.88, 1), "sky_horizon": Color(0.88, 0.90, 0.88, 1), "ground_horizon": Color(0.62, 0.60, 0.40, 1), "ground_bottom": Color(0.30, 0.30, 0.20, 1), "ambient_color": Color(0.92, 0.90, 0.84, 1), "ambient_energy": 1.0, "fog_color": Color(0.86, 0.86, 0.80, 1)},
		"strip": ["Game_Bat_"],   # (2026-10-30) the game in the other state
		"suppress_input": true,
		"far": 300.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"ballfield_first_base": {
		"scene": "res://scenes/locales/little_league.tscn",
		"requires_glb": "res://assets/3d/locales/little_league.glb",
		# "I was guarding first base" - low by the bag, the mound and home in
		"camera_origin": Vector3(2.0, 0.9, -20.5),
		"camera_rotation": Vector3(-0.02, deg_to_rad(150.0), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.42, 0.60, 0.88, 1), "sky_horizon": Color(0.88, 0.90, 0.88, 1), "ground_horizon": Color(0.62, 0.60, 0.40, 1), "ground_bottom": Color(0.30, 0.30, 0.20, 1), "ambient_color": Color(0.92, 0.90, 0.84, 1), "ambient_energy": 1.0, "fog_color": Color(0.86, 0.86, 0.80, 1)},
		"strip": ["Game_Bat_"],   # (2026-10-30) the game in the other state
		"suppress_input": true,
		"far": 300.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"ballfield_home_plate": {
		"scene": "res://scenes/locales/little_league.tscn",
		"requires_glb": "res://assets/3d/locales/little_league.glb",
		# "I watched from second behind the pitcher" - the last inning, in at home
		"camera_origin": Vector3(-17.5, 1.2, -17.5),
		"camera_rotation": Vector3(-0.04, deg_to_rad(-135.0), 0.0),
		"fov": 42.0,   # (2026-10-30) past the pitcher, in at home
		"env": {"sky_top": Color(0.42, 0.60, 0.88, 1), "sky_horizon": Color(0.88, 0.90, 0.88, 1), "ground_horizon": Color(0.62, 0.60, 0.40, 1), "ground_bottom": Color(0.30, 0.30, 0.20, 1), "ambient_color": Color(0.92, 0.90, 0.84, 1), "ambient_energy": 1.0, "fog_color": Color(0.86, 0.86, 0.80, 1)},
		"strip": ["Game_Bat_"],   # (2026-10-30) the game in the other state
		"suppress_input": true,
		"far": 300.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"ballfield_stand": {
		"scene": "res://scenes/locales/little_league.tscn",
		"requires_glb": "res://assets/3d/locales/little_league.glb",
		# the convenience stand: the counter, the pictures of ice cream bars, the fridge
		"camera_origin": Vector3(15.8, 1.45, 10.8),
		"camera_rotation": Vector3(-0.10, deg_to_rad(141.0), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.42, 0.60, 0.88, 1), "sky_horizon": Color(0.88, 0.90, 0.88, 1), "ground_horizon": Color(0.62, 0.60, 0.40, 1), "ground_bottom": Color(0.30, 0.30, 0.20, 1), "ambient_color": Color(0.92, 0.90, 0.84, 1), "ambient_energy": 1.0, "fog_color": Color(0.86, 0.86, 0.80, 1)},
		"strip": ["Game_Field_"],   # (2026-10-30) the game in the other state
		"suppress_input": true,
		"far": 300.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"chau_hall_noon": {
		"scene": "res://scenes/locales/chau_house.tscn",
		"requires_glb": "res://assets/3d/locales/chau_house.glb",
		# "He grabs candy from a candy dish" - the hall at noon, the bathroom door shut, the monitor down the hall
		"camera_origin": Vector3(6.9, 1.6, -0.3),
		"camera_rotation": Vector3(-0.16, deg_to_rad(8.0), 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.90, 0.90, 0.86, 1), "ambient_energy": 0.55, "fog_color": Color(0.80, 0.80, 0.78, 1)},
		"suppress_input": true,
	},
	"chau_entry_morning": {
		"scene": "res://scenes/locales/chau_house.tscn",
		"requires_glb": "res://assets/3d/locales/chau_house.glb",
		# Sunday morning from the entry: the counter, the kitchen mess, the TV looping in the living room
		"camera_origin": Vector3(-2.0, 1.6, -0.7),
		"camera_rotation": Vector3(0.02, deg_to_rad(30.0), 0.0),
		"fov": 68.0,
		"env": {"ambient_color": Color(0.90, 0.90, 0.86, 1), "ambient_energy": 0.55, "fog_color": Color(0.80, 0.80, 0.78, 1)},
		"suppress_input": true,
	},
	"chau_living": {
		"scene": "res://scenes/locales/chau_house.tscn",
		"requires_glb": "res://assets/3d/locales/chau_house.glb",
		# "Mrs. Chau on the couch" - the living room from the hall end, the seats
		# round her, the fireplace behind (pass 165: turned from the kitchen side,
		# which looked away from the pass-164 hearth)
		"camera_origin": Vector3(5.3, 1.6, -6.4),
		"camera_rotation": Vector3(-0.03, deg_to_rad(75.0), 0.0),
		"fov": 68.0,
		"env": {"ambient_color": Color(0.90, 0.90, 0.86, 1), "ambient_energy": 0.55, "fog_color": Color(0.80, 0.80, 0.78, 1)},
		"suppress_input": true,
	},
	"chau_bath": {
		"scene": "res://scenes/locales/chau_house.tscn",
		"requires_glb": "res://assets/3d/locales/chau_house.glb",
		# the mirror over the sink, the razors behind it, the shower, the towels on the floor
		"camera_origin": Vector3(8.4, 1.6, -1.6),
		"camera_rotation": Vector3(-0.18, deg_to_rad(-90.0), 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.86, 0.86, 0.84, 1), "ambient_energy": 0.40, "fog_color": Color(0.86, 0.86, 0.86, 1)},
		"suppress_input": true,
	},
	"chau_game_room": {
		"scene": "res://scenes/locales/chau_house.tscn",
		"requires_glb": "res://assets/3d/locales/chau_house.glb",
		# "The homeless man passes out on the floor of the game room." - low, the pool table, the TV across
		"camera_origin": Vector3(-4.6, 0.45, -13.3),
		"camera_rotation": Vector3(0.06, deg_to_rad(135.0), 0.0),
		"fov": 70.0,
		"env": {"ambient_color": Color(0.60, 0.62, 0.76, 1), "ambient_energy": 0.26, "fog_color": Color(0.10, 0.10, 0.14, 1)},
		"suppress_input": true,
	},
	"amanda_hot_tub": {
		"scene": "res://scenes/locales/chau_house.tscn",
		"requires_glb": "res://assets/3d/locales/chau_house.glb",
		# Amanda's, 10 p.m.: the jetted water on the deck, the bottle on the rim
		# (2026-10-30, draft 4: across the steaming tub to the board fence and
		# the neighbours' house past it, not a lit box in a black void)
		"camera_origin": Vector3(48.6, 1.45, -0.6),
		"camera_rotation": Vector3(-0.12, -0.940, 0.0),
		"fov": 66.0,
		"env": {"sky_top": Color(0.03, 0.04, 0.08, 1), "sky_horizon": Color(0.12, 0.13, 0.20, 1),
			"ground_horizon": Color(0.06, 0.07, 0.09, 1), "ground_bottom": Color(0.03, 0.03, 0.05, 1),
			"ambient_color": Color(0.36, 0.40, 0.58, 1), "ambient_energy": 0.22, "fog_color": Color(0.07, 0.08, 0.12, 1)},
		"suppress_input": true,
	},
	"amanda_fort": {
		"scene": "res://scenes/locales/chau_house.tscn",
		"requires_glb": "res://assets/3d/locales/chau_house.glb",
		# "pushed together couches ... A large floor fan drones and kicks a sheet into the air"
		"camera_origin": Vector3(46.4, 1.6, -0.6),
		"camera_rotation": Vector3(-0.22, deg_to_rad(47.0), 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.30, 0.32, 0.50, 1), "ambient_energy": 0.10, "fog_color": Color(0.04, 0.04, 0.08, 1)},
		"suppress_input": true,
	},
	"amanda_fort_close": {
		"scene": "res://scenes/locales/chau_house.tscn",
		"requires_glb": "res://assets/3d/locales/chau_house.glb",
		# the billowing fort, lit blue by the television
		"camera_origin": Vector3(45.6, 1.0, -1.2),
		"camera_rotation": Vector3(0.0, deg_to_rad(45.0), 0.0),
		"fov": 62.0,
		"env": {"ambient_color": Color(0.30, 0.32, 0.50, 1), "ambient_energy": 0.10, "fog_color": Color(0.04, 0.04, 0.08, 1)},
		"suppress_input": true,
	},
	"copy_shop_floor": {
		"scene": "res://scenes/locales/copy_shop.tscn",
		"requires_glb": "res://assets/3d/locales/copy_shop.glb",
		# "a small ugly copy shop" on the graveyard shift - from the back-room door across the floor
		"camera_origin": Vector3(4.8, 1.65, -8.3),
		"camera_rotation": Vector3(-0.10, deg_to_rad(140.0), 0.0),
		"fov": 70.0,
		"suppress_input": true,
	},
	"copy_shop_wastebasket": {
		"scene": "res://scenes/locales/copy_shop.tscn",
		"requires_glb": "res://assets/3d/locales/copy_shop.glb",
		# "I came across a story in the wastebasket of the copy shop" - low on it
		"camera_origin": Vector3(-4.1, 0.75, -3.3),
		"camera_rotation": Vector3(-0.41, deg_to_rad(133.0), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"copy_shop_copier": {
		"scene": "res://scenes/locales/copy_shop.tscn",
		"requires_glb": "res://assets/3d/locales/copy_shop.glb",
		# the copier at 4 a.m.: the lid, the scratched glass, the pink scan light
		"camera_origin": Vector3(-0.5, 1.6, -4.2),
		"camera_rotation": Vector3(-0.37, deg_to_rad(-27.0), 0.0),
		"fov": 58.0,
		"env": {"ambient_color": Color(0.50, 0.50, 0.56, 1), "ambient_energy": 0.18, "fog_color": Color(0.06, 0.06, 0.08, 1)},
		"suppress_input": true,
	},
	"office_after_hours": {
		"scene": "res://scenes/locales/copy_shop.tscn",
		"requires_glb": "res://assets/3d/locales/copy_shop.glb",
		# "How bright it is in the center, at the nexus" - from behind his desk along the row to the corner
		# (2026-11-02) out from the N wall (it filled the left third), down the room past the
		# desk island to the copying machine and the bright corner
		"camera_origin": Vector3(37.2, 1.3, -11.2),
		"camera_rotation": Vector3(-0.0246, -1.5708, 0.0),
		"fov": 58.0,
		"env": {"ambient_color": Color(0.60, 0.62, 0.70, 1), "ambient_energy": 0.22, "fog_color": Color(0.08, 0.08, 0.10, 1)},
		"suppress_input": true,
	},
	"street_day": {
		"scene": "res://scenes/locales/pasadena_1945.tscn",
		"requires_glb": "res://assets/3d/locales/pasadena_1945.glb",
		# "1945 is a walk in the park." - down the street: readers, slow cars, the bus, the marquee
		"camera_origin": Vector3(-7.6, 1.6, -4.0),
		"camera_rotation": Vector3(0.02, deg_to_rad(-8.0), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"street_rain": {
		"scene": "res://scenes/locales/pasadena_1945.tscn",
		"requires_glb": "res://assets/3d/locales/pasadena_1945.glb",
		# "A street in the rain. Streetcar wire. A movie marquee. Orange trees." (the game picture)
		"camera_origin": Vector3(-7.6, 1.6, -4.0),
		"camera_rotation": Vector3(0.04, deg_to_rad(-8.0), 0.0),
		"fov": 62.0,
		"env": {"ambient_color": Color(0.56, 0.60, 0.66, 1), "ambient_energy": 0.40, "fog_color": Color(0.46, 0.48, 0.52, 1)},
		"suppress_input": true,
	},
	"park_chess": {
		"scene": "res://scenes/locales/pasadena_1945.tscn",
		"requires_glb": "res://assets/3d/locales/pasadena_1945.glb",
		# chess boards in the shade, pigeons on the gravel; past the shade, the football and the kites
		"camera_origin": Vector3(63.0, 1.6, -11.0),
		"camera_rotation": Vector3(0.12, deg_to_rad(-62.0), 0.0),
		"fov": 72.0,
		"suppress_input": true,
	},
	"hollywood_shoot": {
		"scene": "res://scenes/locales/pasadena_1945.tscn",
		"requires_glb": "res://assets/3d/locales/pasadena_1945.glb",
		# "They shoot on the streets" - a busier street, the camera on its tripod down the walk
		# (2026-11-02, draft 2) out in the street, NNE across at the shoot on the E
		# walk: the players, the camera and its man, the lamp and the reflector, the
		# rope and the people at it; the street on north to the next blocks and the hills
		"camera_origin": Vector3(161.8, 1.65, -25.6),
		"camera_rotation": Vector3(-0.0272, -0.5528, 0.0),
		"fov": 56.0,
		"far": 900.0,
		"suppress_input": true,
	},
	"clinic_1945": {
		"scene": "res://scenes/locales/pasadena_1945.tscn",
		"requires_glb": "res://assets/3d/locales/pasadena_1945.glb",
		# 'Here's the clinic son' - from the SE corner (draft 4, 7.5 x 6 m): the
		# exam table and its cuff, the nurse's desk with the glass of water,
		# the campus through the west windows
		"camera_origin": Vector3(207.0, 1.6, -0.6),
		"camera_rotation": Vector3(-0.08, deg_to_rad(46.0), 0.0),
		"fov": 64.0,
		"env": {"ambient_color": Color(0.94, 0.90, 0.82, 1), "ambient_energy": 0.42, "fog_color": Color(0.78, 0.74, 0.68, 1)},
		"suppress_input": true,
	},
	"suite_wide": {
		"scene": "res://scenes/locales/editing_suite.tscn",
		"requires_glb": "res://assets/3d/locales/editing_suite.glb",
		# vol 1: the frozen frame on the monitors, the console, the couch, the window with nothing out of it
		"camera_origin": Vector3(2.2, 1.65, -0.8),
		"camera_rotation": Vector3(-0.06, deg_to_rad(35.0), 0.0),
		"fov": 72.0,
		"env": {"ambient_color": Color(0.70, 0.66, 0.60, 1), "ambient_energy": 0.42, "fog_color": Color(0.10, 0.10, 0.12, 1)},
		"suppress_input": true,
	},
	"suite_tide": {
		"scene": "res://scenes/locales/editing_suite.tscn",
		"requires_glb": "res://assets/3d/locales/editing_suite.glb",
		# vol 2's meld: four chairs on casters, the monitors full of water
		"camera_origin": Vector3(0.0, 1.35, -3.0),
		"camera_rotation": Vector3(0.05, deg_to_rad(0.0), 0.0),
		"fov": 62.0,
		"env": {"ambient_color": Color(0.50, 0.56, 0.62, 1), "ambient_energy": 0.18, "fog_color": Color(0.06, 0.07, 0.08, 1)},
		"suppress_input": true,
	},
	"suite_4am": {
		"scene": "res://scenes/locales/editing_suite.tscn",
		"requires_glb": "res://assets/3d/locales/editing_suite.glb",
		# vol 4's meld at 4 a.m.: coffee rings on everything, the deck, the monitors
		"camera_origin": Vector3(-1.0, 1.7, -2.6),
		"camera_rotation": Vector3(-0.18, deg_to_rad(-15.0), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"edit_station": {
		"scene": "res://scenes/locales/editing_suite.tscn",
		"requires_glb": "res://assets/3d/locales/editing_suite.glb",
		# vol 3 ch4: one desk at night, the edit software, the tape on the monitor
		"camera_origin": Vector3(42.0, 1.55, -0.9),
		"camera_rotation": Vector3(-0.15, deg_to_rad(0.0), 0.0),
		"fov": 64.0,
		"env": {"ambient_color": Color(0.40, 0.42, 0.56, 1), "ambient_energy": 0.12, "fog_color": Color(0.04, 0.04, 0.06, 1)},
		"suppress_input": true,
	},
	"apple_peddler_booth": {
		"scene": "res://scenes/locales/apple_peddler.tscn",
		"requires_glb": "res://assets/3d/locales/apple_peddler.glb",
		# the Apple Peddler: Bernard's booth under the rain on the glass, the counter, the pie
		# (2026-10-29) from the door end looking W down the room: the booths
		# under the rain on the glass at left, the counter and its stools at
		# right, the pie case, the coffee pots and the menu board, Bernard's
		# booth at the far end — from the corner it saw two booths and a wall.
		"camera_origin": Vector3(5.6, 1.55, -3.2),
		"camera_rotation": Vector3(-0.08, 1.5708, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"apple_peddler_grill": {
		"scene": "res://scenes/locales/apple_peddler.tscn",
		"requires_glb": "res://assets/3d/locales/apple_peddler.glb",
		# the line: the flat-top grill and the fryer under the hood, the pass
		"camera_origin": Vector3(3.7, 1.6, -6.6),
		"camera_rotation": Vector3(-0.20, deg_to_rad(-5.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"apple_peddler_night": {
		"scene": "res://scenes/locales/apple_peddler.tscn",
		"requires_glb": "res://assets/3d/locales/apple_peddler.glb",
		# an evening diner: from the door across the booths and the counter
		"camera_origin": Vector3(4.6, 1.6, -0.9),
		"camera_rotation": Vector3(-0.06, deg_to_rad(60.0), 0.0),
		"fov": 70.0,
		"suppress_input": true,
	},
	"bus_station": {
		"scene": "res://scenes/locales/bus_station.tscn",
		"requires_glb": "res://assets/3d/locales/bus_station.glb",
		# "CAROLINE walks up to the bus overhang." - under the canopy, the doors at left, the street at right
		"camera_origin": Vector3(-6.0, 1.6, 3.8),
		"camera_rotation": Vector3(-0.02, deg_to_rad(-80.0), 0.0),
		"fov": 70.0,
		"suppress_input": true,
	},
	"bus_two_shot": {
		"scene": "res://scenes/locales/bus_station.tscn",
		"requires_glb": "res://assets/3d/locales/bus_station.glb",
		# "They both sit on the bus." - square on to the seat pair, the city in the window
		"camera_origin": Vector3(60.75, 1.25, -4.95),
		"camera_rotation": Vector3(-0.06, deg_to_rad(180.0), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"bus_aisle": {
		"scene": "res://scenes/locales/bus_station.tscn",
		"requires_glb": "res://assets/3d/locales/bus_station.glb",
		# up the aisle: the seat pair, the rear doors, the stops
		"camera_origin": Vector3(61.3, 1.6, -9.3),
		"camera_rotation": Vector3(-0.10, deg_to_rad(180.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"ron_dawn": {
		"scene": "res://scenes/locales/parsonage_1945.tscn",
		"requires_glb": "res://assets/3d/locales/parsonage_1945.glb",
		# Ron alone at first light: the window, the empty street, the streetlamp still burning
		"camera_origin": Vector3(-1.6, 1.5, -3.8),
		"camera_rotation": Vector3(-0.02, deg_to_rad(-147.0), 0.0),
		"fov": 68.0,
		"env": {"ambient_color": Color(0.40, 0.44, 0.60, 1), "ambient_energy": 0.14, "fog_color": Color(0.08, 0.08, 0.12, 1)},
		"suppress_input": true,
	},
	"ron_day": {
		"scene": "res://scenes/locales/parsonage_1945.tscn",
		"requires_glb": "res://assets/3d/locales/parsonage_1945.glb",
		# Betty on the bed behind him: the desk, the books on the floor, the door with its gap
		"camera_origin": Vector3(2.0, 1.6, -0.6),
		"camera_rotation": Vector3(-0.16, deg_to_rad(45.0), 0.0),
		"fov": 70.0,
		"env": {"ambient_color": Color(0.86, 0.84, 0.78, 1), "ambient_energy": 0.45, "fog_color": Color(0.70, 0.70, 0.68, 1)},
		"suppress_input": true,
	},
	"ron_night_floor": {
		"scene": "res://scenes/locales/parsonage_1945.tscn",
		"requires_glb": "res://assets/3d/locales/parsonage_1945.glb",
		# "the one patch of floor not drowned in books" - low, Ron at the typewriter in the lamplight
		"camera_origin": Vector3(0.2, 0.65, -1.6),
		"camera_rotation": Vector3(0.06, deg_to_rad(73.0), 0.0),
		"fov": 70.0,
		"suppress_input": true,
	},
	"ron_night_bed": {
		"scene": "res://scenes/locales/parsonage_1945.tscn",
		"requires_glb": "res://assets/3d/locales/parsonage_1945.glb",
		# "He clears a spot on the bed for me" - Ron half turned away, the window open
		"camera_origin": Vector3(1.7, 1.15, -2.4),
		"camera_rotation": Vector3(-0.06, deg_to_rad(115.0), 0.0),
		"fov": 70.0,
		"suppress_input": true,
	},
	"parsonage_hall": {
		"scene": "res://scenes/locales/parsonage_1945.tscn",
		"requires_glb": "res://assets/3d/locales/parsonage_1945.glb",
		# the hall where Jack holds his meeting: the doors, the stair head, the sconces
		"camera_origin": Vector3(-5.2, 1.6, -6.5),
		"camera_rotation": Vector3(-0.04, deg_to_rad(-90.0), 0.0),
		"fov": 68.0,
		"env": {"ambient_color": Color(0.80, 0.70, 0.58, 1), "ambient_energy": 0.30, "fog_color": Color(0.20, 0.18, 0.14, 1)},
		"suppress_input": true,
	},
	"cave_dawn": {
		"scene": "res://scenes/locales/sea_cave.tscn",
		"requires_glb": "res://assets/3d/locales/sea_cave.glb",
		# flotsam: deep in the cave by the spout, the mouth white-blue, the sun not up
		"camera_origin": Vector3(0.0, 1.5, -15.0),
		"camera_rotation": Vector3(0.02, deg_to_rad(180.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"cave_low_tide": {
		"scene": "res://scenes/locales/sea_cave.tscn",
		"requires_glb": "res://assets/3d/locales/sea_cave.glb",
		# art class: the sinkhole at low tide, the shells and husks at its lip
		"camera_origin": Vector3(0.4, 1.6, -12.6),
		"camera_rotation": Vector3(-0.32, deg_to_rad(0.0), 0.0),
		"fov": 64.0,
		"env": {"ambient_color": Color(0.52, 0.58, 0.62, 1), "ambient_energy": 0.60},
		"suppress_input": true,
	},
	"cave_tide_in": {
		"scene": "res://scenes/locales/sea_cave.tscn",
		"requires_glb": "res://assets/3d/locales/sea_cave.glb",
		# the truck: mid-cave, the sea running in over the floor, the body gone
		"camera_origin": Vector3(0.6, 1.3, -8.0),
		"camera_rotation": Vector3(-0.15, deg_to_rad(0.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"riverbed_sand": {
		"scene": "res://scenes/locales/sea_cave.tscn",
		"requires_glb": "res://assets/3d/locales/sea_cave.glb",
		# Charles's ground: sand near a riverbed, off the roads and beaches; the dig, the bungalow
		# (2026-11-02) south-east of the pit, looking north-west: the car in the
		# dug-out pit, the detector on the near rim, the bungalow beyond
		"camera_origin": Vector3(203.5, 2.3, 2.0),
		"camera_rotation": Vector3(-0.2414, 0.7532, 0.0),
		"fov": 54.0,
		"far": 420.0,
		"strip": ["Headland_", "Cave_", "Beach_", "Rock_Stock", "Floor_Rock", "Seaweed_", "Sinkhole_", "Spout_", "Husk_", "Tide_", "Sea_", "Sky_"],
		"env": {"ambient_color": Color(0.88, 0.88, 0.84, 1), "ambient_energy": 0.60, "fog_color": Color(0.80, 0.82, 0.84, 1)},
		"suppress_input": true,
	},
	"lighthouse_base_up": {
		"scene": "res://scenes/locales/oregon_lighthouse.tscn",
		"requires_glb": "res://assets/3d/locales/oregon_lighthouse.glb",
		# "looking up in darkness, the stone masonry surrounding, the light twinkling up above shot out of floorboard and crevasse"
		"camera_origin": Vector3(0.4, 1.0, 0.6),
		"camera_rotation": Vector3(1.05, deg_to_rad(0.0), 0.0),
		"fov": 72.0,
		"env": {"ambient_color": Color(0.62, 0.58, 0.52, 1), "ambient_energy": 0.30},
		"suppress_input": true,
	},
	"lighthouse_gate": {
		"scene": "res://scenes/locales/oregon_lighthouse.tscn",
		"requires_glb": "res://assets/3d/locales/oregon_lighthouse.glb",
		# the high barbed gate on the trail, the brick walkway, the tower lost in the dark above.
		# 2026-10-23: the gate (z 8.6) sat in the bottom sliver under a 23-degree
		# tilt; now 8.4 m back with the posts in the lower third and the beacon at
		# the top edge; a clouded night sky so the column silhouettes.
		"camera_origin": Vector3(0.6, 1.55, 17.0),
		"camera_rotation": Vector3(0.32, deg_to_rad(0.0), 0.0),
		"fov": 80.0,
		"env": {"sky_top": Color(0.03, 0.04, 0.07, 1), "sky_horizon": Color(0.13, 0.15, 0.21, 1),
			"ground_horizon": Color(0.08, 0.09, 0.12, 1), "ground_bottom": Color(0.03, 0.03, 0.05, 1),
			"ambient_color": Color(0.40, 0.46, 0.62, 1), "ambient_energy": 0.45,
			"fog_color": Color(0.06, 0.07, 0.10, 1), "fog_sky": 0.15},
		"strip": ["Night_Sky"],
		"suppress_input": true,
	},
	"nick_house_front": {
		"scene": "res://scenes/locales/nick_house.tscn",
		"requires_glb": "res://assets/3d/locales/nick_house.glb",
		# Halloween night from the street: grandma's house unlit, the rusting mini-bike outside, the neighbour's fence, lit houses either side
		# (2026-11-02) from the far side of the street, wide enough for the lit porches either side (they were out of frame)
		"camera_origin": Vector3(-4.0, 1.6, 14.5),
		"camera_rotation": Vector3(0.03, deg_to_rad(0.0), 0.0),
		"fov": 66.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.11, 1), "sky_horizon": Color(0.14, 0.14, 0.20, 1), "ground_horizon": Color(0.06, 0.06, 0.08, 1), "ground_bottom": Color(0.02, 0.02, 0.03, 1), "ambient_color": Color(0.50, 0.54, 0.70, 1), "ambient_energy": 0.42, "fog_color": Color(0.10, 0.10, 0.14, 1)},
		"suppress_input": true,
	},
	"nick_garage_halloween": {
		"scene": "res://scenes/locales/nick_house.tscn",
		"requires_glb": "res://assets/3d/locales/nick_house.glb",
		# the garage, Mark's workshop: the grease-bonded counter, the box of costumes, the broken lightning ball with the hat
		"camera_origin": Vector3(-9.0, 1.55, -0.6),
		"camera_rotation": Vector3(-0.18, deg_to_rad(8.0), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"nick_print_shop": {
		"scene": "res://scenes/locales/nick_house.tscn",
		"requires_glb": "res://assets/3d/locales/nick_house.glb",
		# years later: the press Nick built, T-shirts on the line, comic pages, the ink brush, the family albums
		"camera_origin": Vector3(-7.6, 1.6, -1.0),
		"camera_rotation": Vector3(-0.20, deg_to_rad(49.0), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"nick_living_night": {
		"scene": "res://scenes/locales/nick_house.tscn",
		"requires_glb": "res://assets/3d/locales/nick_house.glb",
		# (pass 171, directing ch12) "Nick's grandma was asleep on the recliner, the television mute
		# but alive with a shopping channel": the living room from the hall, the recliner, the set's glow
		"camera_origin": Vector3(-1.6, 1.5, -4.6),
		"camera_rotation": Vector3(-0.06, deg_to_rad(145.0), 0.0),
		"fov": 64.0,
		"env": {"ambient_color": Color(0.40, 0.42, 0.56, 1), "ambient_energy": 0.30, "fog_color": Color(0.05, 0.05, 0.08, 1)},
		"suppress_input": true,
	},
	"nick_room": {
		"scene": "res://scenes/locales/nick_house.tscn",
		"requires_glb": "res://assets/3d/locales/nick_house.glb",
		# Nick's room: drawings on every wall, posters hung from the ceiling, comics on the floor, the closet half packed
		"camera_origin": Vector3(6.3, 1.5, -4.95),
		"camera_rotation": Vector3(-0.06, deg_to_rad(40.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"nick_drafting": {
		"scene": "res://scenes/locales/nick_house.tscn",
		"requires_glb": "res://assets/3d/locales/nick_house.glb",
		# the child-sized drafting table, the costume sketch, the latex and make-up tubes
		"camera_origin": Vector3(5.2, 1.35, -5.4),
		"camera_rotation": Vector3(-0.35, deg_to_rad(-70.0), 0.0),
		"fov": 56.0,
		"suppress_input": true,
	},
	"lake_house_day": {
		"scene": "res://scenes/locales/lake_house.tscn",
		"requires_glb": "res://assets/3d/locales/lake_house.glb",
		# "a big home on the lake, a boathouse out back": the barbecue smoking, the screen door, the lake beyond
		"camera_origin": Vector3(-11.0, 1.6, 17.0),
		"camera_rotation": Vector3(0.04, deg_to_rad(-50.0), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.40, 0.58, 0.86, 1), "sky_horizon": Color(0.80, 0.86, 0.92, 1), "ground_horizon": Color(0.46, 0.50, 0.40, 1), "ground_bottom": Color(0.22, 0.24, 0.18, 1), "ambient_color": Color(0.84, 0.88, 0.92, 1), "ambient_energy": 0.95, "fog_color": Color(0.78, 0.84, 0.90, 1)},
		"suppress_input": true,
	},
	"lake_dock_day": {
		"scene": "res://scenes/locales/lake_house.tscn",
		"requires_glb": "res://assets/3d/locales/lake_house.glb",
		# the dock's polished wood out over the lake: sailboats, speedboats, the seams of light, balloons over the far shore
		"camera_origin": Vector3(22.4, 1.7, 4.0),
		"camera_rotation": Vector3(-0.05, deg_to_rad(-90.0), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.40, 0.58, 0.86, 1), "sky_horizon": Color(0.80, 0.86, 0.92, 1), "ground_horizon": Color(0.46, 0.50, 0.40, 1), "ground_bottom": Color(0.22, 0.24, 0.18, 1), "ambient_color": Color(0.84, 0.88, 0.92, 1), "ambient_energy": 0.95, "fog_color": Color(0.78, 0.84, 0.90, 1)},
		"suppress_input": true,
	},
	# (2026-10-29) the dock at sunrise, ch11c: the narrator opens the sliding
	# glass and goes out ("Terry hears me and turns around raising his free
	# hand in the air in a half-salute") and the whole talk about the soccer
	# club happens on the dock — it stayed on the kitchen-table view. The
	# dock's camera under lake_dock_dawn's sky and its low eastern sun.
	"lake_dock_sunrise": {
		"scene": "res://scenes/locales/lake_house.tscn",
		"requires_glb": "res://assets/3d/locales/lake_house.glb",
		"camera_origin": Vector3(22.4, 1.7, 4.0),
		"camera_rotation": Vector3(-0.05, deg_to_rad(-90.0), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.30, 0.34, 0.56, 1), "sky_horizon": Color(0.96, 0.66, 0.42, 1), "ground_horizon": Color(0.40, 0.32, 0.30, 1), "ground_bottom": Color(0.14, 0.12, 0.12, 1), "ambient_color": Color(0.92, 0.72, 0.62, 1), "ambient_energy": 0.50, "fog_color": Color(0.90, 0.74, 0.64, 1)},
		"suppress_input": true,
	},
	"lake_dock_dawn": {
		"scene": "res://scenes/locales/lake_house.tscn",
		"requires_glb": "res://assets/3d/locales/lake_house.glb",
		# sunrise from the kitchen table: the window, the sliding glass door, the dock, the sun crawling over the horizon
		"camera_origin": Vector3(7.4, 1.2, -3.2),
		"camera_rotation": Vector3(-0.02, deg_to_rad(-100.0), 0.0),
		"fov": 64.0,
		"env": {"sky_top": Color(0.30, 0.34, 0.56, 1), "sky_horizon": Color(0.96, 0.66, 0.42, 1), "ground_horizon": Color(0.40, 0.32, 0.30, 1), "ground_bottom": Color(0.14, 0.12, 0.12, 1), "ambient_color": Color(0.92, 0.72, 0.62, 1), "ambient_energy": 0.40, "fog_color": Color(0.90, 0.74, 0.64, 1)},
		"suppress_input": true,
	},
	"chris_room_day": {
		"scene": "res://scenes/locales/lake_house.tscn",
		"requires_glb": "res://assets/3d/locales/lake_house.glb",
		# Chris's room on arrival: the cot by the window, the TV and tapes in the corner, the Rangers posters, the magazines, too clean
		"camera_origin": Vector3(-3.2, 1.6, -2.5),
		"camera_rotation": Vector3(-0.08, deg_to_rad(30.0), 0.0),
		"fov": 66.0,
		"env": {"sky_top": Color(0.40, 0.58, 0.86, 1), "sky_horizon": Color(0.80, 0.86, 0.92, 1), "ground_horizon": Color(0.46, 0.50, 0.40, 1), "ground_bottom": Color(0.22, 0.24, 0.18, 1), "ambient_color": Color(0.84, 0.86, 0.88, 1), "ambient_energy": 0.80, "fog_color": Color(0.78, 0.80, 0.82, 1)},
		"suppress_input": true,
	},
	"chris_room_night": {
		"scene": "res://scenes/locales/lake_house.tscn",
		"requires_glb": "res://assets/3d/locales/lake_house.glb",
		# that night, the light on: the card game in the corner, the candy, the cot and the sleeping bag, Chris's bed
		"camera_origin": Vector3(-6.4, 0.95, -5.0),
		"camera_rotation": Vector3(-0.25, deg_to_rad(45.0), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.03, 0.04, 0.09, 1), "sky_horizon": Color(0.10, 0.12, 0.20, 1), "ground_horizon": Color(0.06, 0.06, 0.08, 1), "ground_bottom": Color(0.02, 0.02, 0.03, 1), "ambient_color": Color(0.40, 0.44, 0.58, 1), "ambient_energy": 0.14, "fog_color": Color(0.06, 0.07, 0.10, 1)},
		"suppress_input": true,
	},
	"lake_bath_night": {
		"scene": "res://scenes/locales/lake_house.tscn",
		"requires_glb": "res://assets/3d/locales/lake_house.glb",
		# the lake-house bathroom before dawn on the vanity bar: the tub, the toilet, the mirror
		"camera_origin": Vector3(-7.0, 1.6, 0.3),
		"camera_rotation": Vector3(-0.20, deg_to_rad(160.0), 0.0),
		"fov": 66.0,
		"env": {"sky_top": Color(0.03, 0.04, 0.09, 1), "sky_horizon": Color(0.10, 0.12, 0.20, 1), "ground_horizon": Color(0.06, 0.06, 0.08, 1), "ground_bottom": Color(0.02, 0.02, 0.03, 1), "ambient_color": Color(0.40, 0.44, 0.58, 1), "ambient_energy": 0.14, "fog_color": Color(0.06, 0.07, 0.10, 1)},
		"suppress_input": true,
	},
	"tulsa_slideshow": {
		"scene": "res://scenes/locales/tulsa_house.tscn",
		"requires_glb": "res://assets/3d/locales/tulsa_house.glb",
		# the slide show from among the guests: the beam to the pull-down screen, the bar with its wine and ports, the lights down
		"camera_origin": Vector3(2.6, 1.15, -1.6),
		"camera_rotation": Vector3(0.05, deg_to_rad(30.0), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"tulsa_patio": {
		"scene": "res://scenes/locales/tulsa_house.tscn",
		"requires_glb": "res://assets/3d/locales/tulsa_house.glb",
		# "Much later on": the patio, the sawdust playground, the wooden fort, the moon between tall skinny trees
		"camera_origin": Vector3(7.4, 1.6, -4.2),
		"camera_rotation": Vector3(0.06, deg_to_rad(-92.0), 0.0),
		"fov": 62.0,
		# (2026-11-02) the sky is the environment's gradient (its horizon a
		# moonlit grey-blue the skinny trees stand black against); the sky box
		# that was an unlit black wall at 160 m is gone from the builder
		"far": 400.0,
		# (2026-10-30) the yard rendered near-black: a moonlit night, the fall
		# air crisp — enough ambient for the slab, the fort, the skinny trees
		"env": {"sky_top": Color(0.05, 0.07, 0.14, 1), "sky_horizon": Color(0.16, 0.18, 0.28, 1),
			"ground_horizon": Color(0.08, 0.09, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.46, 0.52, 0.70, 1), "ambient_energy": 0.70, "fog_color": Color(0.10, 0.11, 0.16, 1)},
		"suppress_input": true,
	},
	"dean_bedroom_1994": {
		"scene": "res://scenes/locales/dean_house_1994.tscn",
		"requires_glb": "res://assets/3d/locales/dean_house_1994.glb",
		# "Woke up at 3:50": the narrator's room on the shared plan, dressed as Dean's: the bed, the sheets thrown, the grey window, the register over the furnace
		"camera_origin": Vector3(1.3, 1.35, -0.5),
		"camera_rotation": Vector3(-0.06, deg_to_rad(30.0), 0.0),
		"fov": 64.0,
		# (2026-10-23) 3:50 am: a predawn blue in the room, not black
		"env": {"ambient_color": Color(0.40, 0.44, 0.56, 1), "ambient_energy": 0.30, "fog_color": Color(0.05, 0.06, 0.08, 1)},
		"suppress_input": true,
	},
	"dean_basement_1994": {
		"scene": "res://scenes/locales/dean_house_1994.tscn",
		"requires_glb": "res://assets/3d/locales/dean_house_1994.glb",
		# the desk under the window well: the graph paper, the CRT left off, the phone; the rain, the pasture, the Hagstrom place
		"camera_origin": Vector3(0.2, -1.2, -1.4),
		"camera_rotation": Vector3(0.10, deg_to_rad(0.0), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"farm_living_night": {
		"scene": "res://scenes/locales/small_wood_farmhouse.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_farmhouse.glb",
		# the renters' night: the two picture windows black over the valley, the small TV, the afghan, the stair and its banister
		# (2026-10-29) in from the SE corner (an empty floor, the couch far
		# off in the dark) to the couch's E side, W across the afghan to the
		# small TV's glow: "She went into the living room and turned on the
		# small, barely working television… She sat with the blanket on her lap"
		"camera_origin": Vector3(-1.2, 1.5, -7.2),
		"camera_rotation": Vector3(-0.24, 1.385, 0.0),
		"fov": 64.0,
		"env": {"ambient_color": Color(0.44, 0.46, 0.58, 1), "ambient_energy": 0.30, "fog_color": Color(0.05, 0.05, 0.07, 1)},
		"suppress_input": true,
	},
	"farm_porch_night": {
		"scene": "res://scenes/locales/small_wood_farmhouse.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_farmhouse.glb",
		# "A cold ugly night to spit into a cup on the porch": the cup, the bottle, the cats, the window lit with the recliner inside
		"camera_origin": Vector3(2.5, 1.5, 6.0),
		"camera_rotation": Vector3(-0.06, deg_to_rad(45.0), 0.0),
		"fov": 64.0,
		# "the moon hidden behind clouds": a clouded night sky, not a black slab (2026-10-23)
		"env": {"sky_top": Color(0.04, 0.05, 0.08, 1), "sky_horizon": Color(0.16, 0.17, 0.22, 1),
			"ground_horizon": Color(0.07, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.42, 0.46, 0.60, 1), "ambient_energy": 0.48,
			"fog_color": Color(0.07, 0.08, 0.11, 1), "fog_sky": 0.12},
		"suppress_input": true,
	},
	"farm_kitchen_window": {
		"scene": "res://scenes/locales/small_wood_farmhouse.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_farmhouse.glb",
		# the kitchen window: past the black fruit trees to the workshop light across the dark yard
		"camera_origin": Vector3(3.6, 1.55, -7.0),
		"camera_rotation": Vector3(-0.02, deg_to_rad(-90.0), 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"radio_studio": {
		"scene": "res://scenes/locales/small_wood_town.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_town.glb",
		# the town's annual radio drama, live on the air, December 1992: the mics, the librarian's script, the on-air lamp, the board through the glass
		"camera_origin": Vector3(4.6, 1.5, -0.5),
		"camera_rotation": Vector3(-0.10, deg_to_rad(40.0), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"video_store_counter": {
		"scene": "res://scenes/locales/small_wood_town.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_town.glb",
		# Chuck's counter, February 2013: the tapes racked behind it, MELODY pulled, the aisles of tapes, the grey coast through the front
		"camera_origin": Vector3(44.0, 1.6, -2.4),
		"camera_rotation": Vector3(-0.06, deg_to_rad(10.0), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"charlie_bedroom_night": {
		"scene": "res://scenes/locales/carrie_city.tscn",
		"requires_glb": "res://assets/3d/locales/carrie_city.glb",
		# "Charlie is lying in bed, a book over his chest": the bed, the reading lamp, the door to the dark living room
		# (2026-10-30) turned from the door to the bed: the bed and its book,
		# the canvases and the bookshelf on the W wall, the print over it
		"camera_origin": Vector3(2.8, 1.4, -2.0),
		"camera_rotation": Vector3(-0.13, 0.308, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"charlie_apartment_day": {
		"scene": "res://scenes/locales/carrie_city.tscn",
		"requires_glb": "res://assets/3d/locales/carrie_city.glb",
		# Charlie wakes and walks through the apartment: the unmade bed, the door, the living room beyond in daylight
		# (2026-10-30, second pass) the night frame by day read as a bed in
		# blank walls. The morning is "Charlie wakes up in bed and walks through
		# the apartment ... getting dressed and ready for the day": from beside
		# the bed looking SE, the daylit window, the canvases on the W wall, the
		# dresser with its mirror and pulled drawer, the clothes on the floor.
		"camera_origin": Vector3(0.70, 1.55, -5.50),
		"camera_rotation": Vector3(-0.12, -2.70, 0.0),
		"fov": 64.0,
		"env": {"ambient_color": Color(0.86, 0.86, 0.84, 1), "ambient_energy": 0.50, "fog_color": Color(0.70, 0.74, 0.80, 1)},
		"suppress_input": true,
	},
	"charlie_living_night": {
		"scene": "res://scenes/locales/carrie_city.tscn",
		"requires_glb": "res://assets/3d/locales/carrie_city.glb",
		# the couch too small for two, the blanket, the chair across from it, the bedroom door behind
		"camera_origin": Vector3(9.2, 1.5, -5.4),
		"camera_rotation": Vector3(-0.10, deg_to_rad(75.0), 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"charlie_living_day": {
		"scene": "res://scenes/locales/carrie_city.tscn",
		"requires_glb": "res://assets/3d/locales/carrie_city.glb",
		# "It is morning now, the blanket is still on the couch, but Carrie is gone."
		"camera_origin": Vector3(9.2, 1.5, -5.4),
		"camera_rotation": Vector3(-0.10, deg_to_rad(75.0), 0.0),
		"fov": 64.0,
		"env": {"ambient_color": Color(0.86, 0.86, 0.84, 1), "ambient_energy": 0.50, "fog_color": Color(0.70, 0.74, 0.80, 1)},
		"suppress_input": true,
	},
	# (2026-10-28) cc_3 "A Grungy Bathroom": the after party's bathroom off the
	# loft's east wall — the mirror with the sharpie face over the sink, the
	# tub of ice and cans. It played on vol 6's NexCorp restroom.
	"afterparty_bathroom": {
		"scene": "res://scenes/locales/carrie_city.tscn",
		"requires_glb": "res://assets/3d/locales/carrie_city.glb",
		"camera_origin": Vector3(58.4, 1.6, -10.3),
		"camera_rotation": Vector3(-0.05, -1.09, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"afterparty_room": {
		"scene": "res://scenes/locales/carrie_city.tscn",
		"requires_glb": "res://assets/3d/locales/carrie_city.glb",
		# the after party: the tire swing on its rope, the bar beyond with its stools and the shot glass
		"camera_origin": Vector3(44.0, 1.6, -1.6),
		"camera_rotation": Vector3(-0.02, deg_to_rad(-30.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"afterparty_stools": {
		"scene": "res://scenes/locales/carrie_city.tscn",
		"requires_glb": "res://assets/3d/locales/carrie_city.glb",
		# two stools pushed close at the bar, the back-bar's bottles, the room soft beyond
		"camera_origin": Vector3(48.0, 1.3, -9.6),
		"camera_rotation": Vector3(-0.04, deg_to_rad(-30.0), 0.0),
		"fov": 58.0,
		"suppress_input": true,
	},
	"sister_house_yard": {
		"scene": "res://scenes/locales/carrie_city.tscn",
		"requires_glb": "res://assets/3d/locales/carrie_city.glb",
		# "pretty low rent, in bad shape, maybe two bedrooms": the house, the yard in a sorry state, the street running on
		"camera_origin": Vector3(86.0, 1.6, 9.0),
		"camera_rotation": Vector3(0.02, deg_to_rad(0.0), 0.0),
		"fov": 62.0,
		# (2026-10-30: a day sky — the locale's night background read as a purple dusk)
		"env": {"sky_top": Color(0.42, 0.58, 0.80, 1), "sky_horizon": Color(0.80, 0.84, 0.88, 1),
			"ground_horizon": Color(0.60, 0.58, 0.52, 1), "ground_bottom": Color(0.30, 0.30, 0.28, 1),
			"ambient_color": Color(0.86, 0.86, 0.84, 1), "ambient_energy": 0.50, "fog_color": Color(0.70, 0.74, 0.80, 1)},
		"suppress_input": true,
	},
	"sister_house_inside": {
		"scene": "res://scenes/locales/carrie_city.tscn",
		"requires_glb": "res://assets/3d/locales/carrie_city.glb",
		# inside the front door: the cramped main room, the toys, the laundry, the dryer through the door
		"camera_origin": Vector3(85.0, 1.85, -2.6),
		"camera_rotation": Vector3(-0.08, deg_to_rad(-30.0), 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.86, 0.86, 0.84, 1), "ambient_energy": 0.50, "fog_color": Color(0.70, 0.74, 0.80, 1)},
		"suppress_input": true,
	},
	"garage_level": {
		"scene": "res://scenes/locales/vol4_story_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol4_story_rooms.glb",
		# "The parking garage is the color of honeydew": the tubes, the concrete, the down-ramp with a car coming
		# (2026-10-30, draft 2) down the drive lane E to the ramp's mouth, where
		# the car is coming down, under the middle row of tubes
		"camera_origin": Vector3(3.0, 1.6, -10.8),
		"camera_rotation": Vector3(0.0, deg_to_rad(-88.0), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"dead_store_roof": {
		"scene": "res://scenes/locales/vol4_story_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol4_story_rooms.glb",
		# (2026-10-30, draft 1) map of the city: "We climb to the sky, broken and
		# pink. King runs to the edge of the roof and looks out ... The city
		# feeds on itself". From the bulkhead they came up through, SW across
		# the roof to King at the parapet and the city leaning, fused, fallen.
		"far": 600.0,
		"camera_origin": Vector3(138.0, 10.9, -16.0),
		"camera_rotation": Vector3(-0.05, 2.66, 0.0),
		"fov": 66.0,
		"env": {"sky_top": Color(0.52, 0.30, 0.46, 1), "sky_horizon": Color(0.98, 0.62, 0.66, 1),
			"ground_horizon": Color(0.62, 0.42, 0.46, 1), "ground_bottom": Color(0.24, 0.18, 0.20, 1),
			"ambient_color": Color(0.96, 0.74, 0.78, 1), "ambient_energy": 0.80, "fog_color": Color(0.90, 0.60, 0.66, 1), "fog_sky": 0.4},
		"suppress_input": true,
	},
	"dead_store": {
		"scene": "res://scenes/locales/vol4_story_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol4_story_rooms.glb",
		# the dead clothing store, the sun high outside: the glass counter, naked mannequins, slumped banners, the escalator
		# (2026-10-30, draft 2) in from the street door, NE across the dusty floor:
		# the counter at the left, the mannequins, the dead escalator up to the
		# mezzanine at the right, the sun's shafts behind
		"camera_origin": Vector3(126.0, 1.55, -1.4),
		"camera_rotation": Vector3(-0.07, -0.70, 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.86, 0.86, 0.84, 1), "ambient_energy": 0.50, "fog_color": Color(0.70, 0.74, 0.80, 1)},
		"suppress_input": true,
	},
	"mirror_room": {
		"scene": "res://scenes/locales/vol4_story_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol4_story_rooms.glb",
		# "not herself, but the world behind her": over her shoulder into the mirror, one side bright, the other black
		# (2026-10-30) off the mirror's axis, so the tiled walls and the lamp's
		# one bright side read; the mirror still holds the room behind her
		"camera_origin": Vector3(262.45, 1.60, -0.95),
		"camera_rotation": Vector3(-0.06, deg_to_rad(12.0), 0.0),
		"fov": 58.0,
		"suppress_input": true,
	},
	"aaron_bedroom": {
		"scene": "res://scenes/locales/vol4_story_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol4_story_rooms.glb",
		# Aaron's room at thirteen: the bed, the toys still out, the grey console, the magazines
		# (2026-10-30) from the SE corner NW across the rug: the toy shelf and
		# its chest, the TV and the console, the window, the desk at the right
		"camera_origin": Vector3(303.85, 1.45, -0.45),
		"camera_rotation": Vector3(-0.16, 0.90, 0.0),
		"fov": 66.0,
		"env": {"sky_top": Color(0.10, 0.12, 0.24, 1), "sky_horizon": Color(0.40, 0.30, 0.34, 1), "ground_horizon": Color(0.12, 0.10, 0.10, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1), "ambient_color": Color(0.72, 0.68, 0.70, 1), "ambient_energy": 0.50, "fog_color": Color(0.22, 0.20, 0.24, 1)},
		"suppress_input": true,
	},
	"aaron_bedroom_blue": {
		"scene": "res://scenes/locales/vol4_story_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol4_story_rooms.glb",
		# the waking dream: "soft melodies and blue lighting filled his bedroom"
		# (2026-10-30) from the SE corner NW across the rug: the toy shelf and
		# its chest, the TV and the console, the window, the desk at the right
		"camera_origin": Vector3(303.85, 1.45, -0.45),
		"camera_rotation": Vector3(-0.16, 0.90, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"chau_steven_desk": {
		"scene": "res://scenes/locales/chau_house.tscn",
		"requires_glb": "res://assets/3d/locales/chau_house.glb",
		# (pass 168, directing vol 3 ch8) "there is Aaron hunched by the computer, typing, not
		# looking up" / "He goes into Steven's room, finds the computer on, sits down": the desk
		# by the door from inside the room, the CRT lit, the hall beyond the open door
		# (2026-10-30: 1.3 m nearer, so the worked desk and its flyers hold the frame)
		"camera_origin": Vector3(9.9, 1.55, -6.3),
		"camera_rotation": Vector3(-0.24, 2.420, 0.0),
		"fov": 58.0,
		"env": {"ambient_color": Color(0.90, 0.90, 0.86, 1), "ambient_energy": 0.55, "fog_color": Color(0.80, 0.80, 0.78, 1)},
		"suppress_input": true,
	},
	"chau_mom_room": {
		"scene": "res://scenes/locales/chau_house.tscn",
		"requires_glb": "res://assets/3d/locales/chau_house.glb",
		# (pass 168) "Mrs. Chau goes into her room and deposits her suitcase, pulls at her bangs
		# in the mirror": her room from the bed's side, the dresser and its mirror on the hall wall
		"camera_origin": Vector3(11.4, 1.50, -9.6),
		"camera_rotation": Vector3(-0.05, deg_to_rad(55.0), 0.0),
		"fov": 64.0,
		"env": {"ambient_color": Color(0.90, 0.90, 0.86, 1), "ambient_energy": 0.55, "fog_color": Color(0.80, 0.80, 0.78, 1)},
		"suppress_input": true,
	},
	"chau_steven_room": {
		"scene": "res://scenes/locales/chau_house.tscn",
		"requires_glb": "res://assets/3d/locales/chau_house.glb",
		# vol 4's "the wasted sentiment" in Steven's room at the Chau house: the armchair he fell asleep twisted in, the blinds, the bed
		"camera_origin": Vector3(8.9, 1.5, -7.6),
		"camera_rotation": Vector3(-0.12, deg_to_rad(-120.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"dean_house_late": {
		"scene": "res://scenes/locales/vol4_story_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol4_story_rooms.glb",
		# "one late night": the armchair under the reading lamp, the books, the dark doorway Esther stands in
		# (2026-10-30) from the hall door NW: the books, the armchair under its
		# lamp, the dark window, Esther's lamp and the sofa (it looked at the
		# room's two empty walls)
		"camera_origin": Vector3(427.3, 1.5, -0.9),
		"camera_rotation": Vector3(-0.10, 0.90, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"shanghai_window_night": {
		"scene": "res://scenes/locales/vol4_story_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol4_story_rooms.glb",
		# "She wanders from window to window": the one room high over the city, its lights below without end
		# (2026-10-30, draft 2) level enough to see the towers' lit windows run
		# to the haze; the city's glow on the sky so the towers silhouette
		"camera_origin": Vector3(704.6, 1.6, -3.6),
		"camera_rotation": Vector3(-0.12, deg_to_rad(-30.0), 0.0),
		"fov": 66.0,
		"env": {"sky_top": Color(0.03, 0.04, 0.08, 1), "sky_horizon": Color(0.30, 0.20, 0.18, 1),
			"ground_horizon": Color(0.16, 0.12, 0.12, 1), "ground_bottom": Color(0.04, 0.04, 0.05, 1),
			"ambient_color": Color(0.50, 0.46, 0.56, 1), "ambient_energy": 0.40,
			"fog_color": Color(0.20, 0.15, 0.15, 1), "fog_sky": 0.2},
		"suppress_input": true,
	},
	"wagner_porch_morning": {
		"scene": "res://scenes/locales/wagner_home.tscn",
		"requires_glb": "res://assets/3d/locales/wagner_home.glb",
		# "Wagner is sitting on the porch, reading and smoking.": the porch along, his chair, the book, the smoke, the door shut behind
		"camera_origin": Vector3(-5.8, 1.45, 1.7),
		"camera_rotation": Vector3(-0.06, deg_to_rad(-80.0), 0.0),
		"fov": 62.0,
		# (2026-11-02) a sky gradient, not the four lit sky cards (their seams
		# stood in the frame as flat walls; see jacob_house_front)
		"env": {"ambient_color": Color(0.86, 0.86, 0.84, 1), "ambient_energy": 0.50, "fog_color": Color(0.70, 0.74, 0.80, 1),
			"sky_top": Color(0.44, 0.58, 0.80, 1), "sky_horizon": Color(0.80, 0.85, 0.90, 1),
			"ground_horizon": Color(0.52, 0.54, 0.50, 1), "ground_bottom": Color(0.30, 0.32, 0.28, 1)},
		"far": 400.0,
		"suppress_input": true,
	},
	"wagner_house_steps": {
		"scene": "res://scenes/locales/wagner_home.tscn",
		"requires_glb": "res://assets/3d/locales/wagner_home.glb",
		# "The three approach the steps." / "Through the open door, the album on the turn-table plays on to an empty room."
		"camera_origin": Vector3(-1.4, 1.6, 5.6),
		"camera_rotation": Vector3(0.02, deg_to_rad(15.0), 0.0),
		"fov": 60.0,
		# (2026-11-02) a sky gradient, not the four lit sky cards (their seams
		# stood in the frame as flat walls; see jacob_house_front)
		"env": {"ambient_color": Color(0.86, 0.86, 0.84, 1), "ambient_energy": 0.50, "fog_color": Color(0.70, 0.74, 0.80, 1),
			"sky_top": Color(0.44, 0.58, 0.80, 1), "sky_horizon": Color(0.80, 0.85, 0.90, 1),
			"ground_horizon": Color(0.52, 0.54, 0.50, 1), "ground_bottom": Color(0.30, 0.32, 0.28, 1)},
		"far": 400.0,
		"suppress_input": true,
	},
	"jacob_house_front": {
		"scene": "res://scenes/locales/wagner_home.tscn",
		"requires_glb": "res://assets/3d/locales/wagner_home.glb",
		# Jacob's on another block, by day: the walk, the house plain (ch2 calls it an apartment, ch5 a house)
		"camera_origin": Vector3(78.0, 1.6, 9.0),
		"camera_rotation": Vector3(0.0, deg_to_rad(-5.0), 0.0),
		"fov": 62.0,
		# (2026-11-02) the sky is a gradient, not the four lit cards: the N and E
		# cards met behind the house in a tonal seam that stood like a wall
		"env": {"ambient_color": Color(0.86, 0.86, 0.84, 1), "ambient_energy": 0.50, "fog_color": Color(0.70, 0.74, 0.80, 1),
			"sky_top": Color(0.44, 0.58, 0.80, 1), "sky_horizon": Color(0.80, 0.85, 0.90, 1),
			"ground_horizon": Color(0.52, 0.54, 0.50, 1), "ground_bottom": Color(0.30, 0.32, 0.28, 1)},
		"far": 400.0,
		"suppress_input": true,
	},
	"club_street_door": {
		"scene": "res://scenes/locales/club_street.tscn",
		"requires_glb": "res://assets/3d/locales/club_street.glb",
		# "Outside, the world is a wash of color and activity.": out the club door along the street
		"camera_origin": Vector3(1.2, 1.6, -1.0),
		"camera_rotation": Vector3(0.0, deg_to_rad(-150.0), 0.0),
		"fov": 66.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.11, 1), "sky_horizon": Color(0.16, 0.14, 0.20, 1), "ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1), "ambient_color": Color(0.58, 0.58, 0.74, 1), "ambient_energy": 0.85, "fog_color": Color(0.12, 0.11, 0.15, 1)},
		"suppress_input": true,
	},
	"club_street_curb": {
		"scene": "res://scenes/locales/club_street.tscn",
		"requires_glb": "res://assets/3d/locales/club_street.glb",
		# the curb: Judgement Day parked there, the streetlights' halos, a bus with a blank ad, the club door behind
		"camera_origin": Vector3(2.0, 1.6, 8.5),
		"camera_rotation": Vector3(0.0, deg_to_rad(-20.0), 0.0),
		"fov": 64.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.11, 1), "sky_horizon": Color(0.16, 0.14, 0.20, 1), "ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1), "ambient_color": Color(0.58, 0.58, 0.74, 1), "ambient_energy": 0.85, "fog_color": Color(0.12, 0.11, 0.15, 1)},
		"suppress_input": true,
	},
	"club_street_arrive": {
		# vol1 ch8 n11-20: the three ARRIVE at the club, on the street — "I walk by this lot all the time" / "Above the door, the # logo hangs unlit." (it played inside, at the cage). From the kerb across the pavement at the double door and the # over it.
		"scene": "res://scenes/locales/club_street.tscn",
		"requires_glb": "res://assets/3d/locales/club_street.glb",
		# From the roadway, square on to the black facade: the double door, the
		# door lamp, the # over it — UNLIT here (the pink tubes are the lit
		# sign of the other views; this one's are Club_Hash_Unlit_*).
		"camera_origin": Vector3(6.5, 1.6, 2.2),
		"camera_rotation": Vector3(0.116, 1.244, 0.0),
		"fov": 58.0,
		# ch9: Judgement Day is "parked at the curb where nobody parked it" — so
		# it is not there yet when they arrive
		"strip": ["Club_Hash_Upright", "Club_Hash_Bar", "Judgement_Day"],
		"env": {"sky_top": Color(0.04, 0.05, 0.11, 1), "sky_horizon": Color(0.16, 0.14, 0.20, 1), "ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1), "ambient_color": Color(0.58, 0.58, 0.74, 1), "ambient_energy": 0.85, "fog_color": Color(0.12, 0.11, 0.15, 1)},
		"suppress_input": true,
	},
	"club_street_neon_wide": {
		"scene": "res://scenes/locales/club_street.tscn",
		"requires_glb": "res://assets/3d/locales/club_street.glb",
		# "neon over a city at night": high and long down the street
		"camera_origin": Vector3(9.0, 8.0, 60.0),
		"camera_rotation": Vector3(-0.10, deg_to_rad(0.0), 0.0),
		"fov": 46.0,
		"env": {"sky_top": Color(0.04, 0.05, 0.11, 1), "sky_horizon": Color(0.16, 0.14, 0.20, 1), "ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1), "ambient_color": Color(0.58, 0.58, 0.74, 1), "ambient_energy": 0.85, "fog_color": Color(0.12, 0.11, 0.15, 1)},
		"suppress_input": true,
	},
	"club_street_dawn": {
		"scene": "res://scenes/locales/club_street.tscn",
		"requires_glb": "res://assets/3d/locales/club_street.glb",
		# "a street that is just a street, ordinary, gray, about to be morning. Judgement Day is parked at the curb."
		"camera_origin": Vector3(2.4, 1.6, -3.0),
		"camera_rotation": Vector3(0.0, deg_to_rad(160.0), 0.0),
		"fov": 64.0,
		# (2026-10-30: the locale's night background made it black at 4 a.m.; the
		# text has it "gray, about to be morning" — a grey pre-dawn sky)
		"env": {"sky_top": Color(0.34, 0.38, 0.46, 1), "sky_horizon": Color(0.64, 0.64, 0.66, 1),
			"ground_horizon": Color(0.44, 0.44, 0.46, 1), "ground_bottom": Color(0.22, 0.22, 0.24, 1),
			"ambient_color": Color(0.66, 0.68, 0.72, 1), "ambient_energy": 0.55, "fog_color": Color(0.50, 0.52, 0.56, 1)},
		"strip": ["Streetlight_0_Halo", "Streetlight_1_Halo", "Streetlight_2_Halo", "Streetlight_3_Halo", "Streetlight_4_Halo"],   # the night's halos
		"suppress_input": true,
	},
	"june_closet": {
		"scene": "res://scenes/locales/vol3_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol3_rooms.glb",
		# June's room, 1991: the closet open, the sealed WHAT LIES BEYOND box at the back
		# (2026-10-30, draft 2) from the hall door across June's room: the
		# desk and its PC at the left, the open closet ahead, the bed right
		"camera_origin": Vector3(1.3, 1.5, -0.35),
		"camera_rotation": Vector3(-0.12, -0.297, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"oregon_home_day": {
		"scene": "res://scenes/locales/vol3_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol3_rooms.glb",
		# the shared Oregon home by day: the wall phone, the table with the papers and the ticket, the computer
		"camera_origin": Vector3(304.2, 1.5, -0.6),
		"camera_rotation": Vector3(-0.08, deg_to_rad(60.0), 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.86, 0.86, 0.84, 1), "ambient_energy": 0.50, "fog_color": Color(0.70, 0.74, 0.80, 1)},
		"suppress_input": true,
	},
	"oregon_home_night": {
		"scene": "res://scenes/locales/vol3_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol3_rooms.glb",
		# their room on the lamp that evening: the bed, her bag half-packed for a trip she won't take
		# (2026-10-30, draft 2) turned 10 deg E so her half-packed bag is in it
		"camera_origin": Vector3(304.9, 1.4, -0.5),
		"camera_rotation": Vector3(-0.10, deg_to_rad(-55.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"coast_studio": {
		"scene": "res://scenes/locales/vol3_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol3_rooms.glb",
		# the photographer's home-studio over the coast: the windows on the sea, the backdrop, the crew's cases, a light stand going through
		"camera_origin": Vector3(607.6, 1.6, -1.2),
		"camera_rotation": Vector3(-0.04, deg_to_rad(50.0), 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.86, 0.86, 0.84, 1), "ambient_energy": 0.50, "fog_color": Color(0.70, 0.74, 0.80, 1)},
		"suppress_input": true,
	},
	"coast_bathroom": {
		"scene": "res://scenes/locales/vol3_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol3_rooms.glb",
		# behind the tripod: the stranger's bathtub in the kit lights, the bubbles gone to a thin film
		"camera_origin": Vector3(610.35, 1.62, -3.95),
		"camera_rotation": Vector3(-0.26, deg_to_rad(-6.0), 0.0),
		"fov": 58.0,
		"suppress_input": true,
	},
	"condo_demo_unit": {
		"scene": "res://scenes/locales/vol3_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol3_rooms.glb",
		# the empty demo unit, glossy like a magazine spread, the crew's light at the edge, the city past the glass
		"camera_origin": Vector3(900.8, 1.55, -1.2),
		"camera_rotation": Vector3(-0.04, deg_to_rad(-40.0), 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.86, 0.86, 0.84, 1), "ambient_energy": 0.50, "fog_color": Color(0.70, 0.74, 0.80, 1)},
		"suppress_input": true,
	},
	"korean_bbq_table": {
		"scene": "res://scenes/locales/vol3_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol3_rooms.glb",
		# the booth table: the grill at the centre, raw food and the kimchi dishes, the handsome room beyond
		"camera_origin": Vector3(1201.1, 1.22, -8.92),
		"camera_rotation": Vector3(-0.24, deg_to_rad(-90.0), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"pizza_party_window": {
		"scene": "res://scenes/locales/vol3_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol3_rooms.glb",
		# the party room at the steamed window, rain on the pane, the tables of plates, the projection screen
		"camera_origin": Vector3(1500.8, 1.2, -0.6),
		"camera_rotation": Vector3(-0.04, deg_to_rad(-70.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	"warehouse_floor": {
		"scene": "res://scenes/locales/vol3_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol3_rooms.glb",
		# the dance floor at 1 a.m.: green and pink light cutting the fog, the four walls
		# (2026-10-30, draft 2: the camera stood inside a grey "haze" blob; now at
		# the crowd's back edge, a step up, over the heads to the riser and the beams)
		"camera_origin": Vector3(1815.0, 2.05, -8.6),
		"camera_rotation": Vector3(0.02, deg_to_rad(0.0), 0.0),
		"fov": 66.0,
		"env": {"ambient_color": Color(0.56, 0.48, 0.62, 1), "ambient_energy": 0.75, "fog_color": Color(0.30, 0.26, 0.34, 1)},
		"suppress_input": true,
	},
	"catwalk_rail_night": {
		"scene": "res://scenes/locales/vol3_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol3_rooms.glb",
		# "a tube of glass slung out over nothing": at the rail, the city lit below, the road of red and white lights
		# (2026-10-30) at the E rail, over it and down: the near roof and its
		# steam below, the towers of lit windows, the road and the lamp quilt
		# (the near roof stood 14 m ABOVE the catwalk and filled the view)
		"camera_origin": Vector3(2100.85, 1.7, -20.0),
		"camera_rotation": Vector3(-0.36, deg_to_rad(-95.0), 0.0),
		"fov": 70.0,
		"suppress_input": true,
	},
	"catwalk_walk": {
		"scene": "res://scenes/locales/vol3_rooms.tscn",
		"requires_glb": "res://assets/3d/locales/vol3_rooms.glb",
		# down the catwalk between the towers, the far door at the end
		"camera_origin": Vector3(2100.0, 1.6, -1.0),
		"camera_rotation": Vector3(-0.02, deg_to_rad(0.0), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"kai_apartment": {
		"scene": "res://scenes/locales/kai_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/kai_apartment.glb",
		# Small apartment 4.5×5 (godot x∈[-2.25,2.25], z∈[0,-5], ceil 2.6).
		# Same shell as finn: bed on the W side (godot -1.125,-2.5), desk +
		# lamp on the E (godot 1.125,-1.5), dresser on the E wall (godot
		# 1.95,-3.7), rug centre, N window, posters W wall. Camera SE corner
		# just inside the door looking NW across to the bed, window beyond.
		"camera_origin": Vector3(1.5, 1.55, -0.7),
		"camera_rotation": Vector3(-0.05, deg_to_rad(49.0), 0.0),
		"fov": 58.0,
		"suppress_input": true,
	},
	"kwik_stop_interior": {
		"scene": "res://scenes/locales/kwik_stop.tscn",
		"requires_glb": "res://assets/3d/locales/kwik_stop.glb",
		# SAM'S POV — behind the east-wall counter looking west into
		# the store. Counter is at Blender X=+5, Y∈[3,7]; Sam stands
		# at X≈+5.5 (just east of counter), Y≈+5 (mid-run), 1.65m
		# eye-level. Looking west (-X) sees: register edge in the
		# near foreground, aisles running E-W down the middle, the
		# coffee/slurpee station on the far west wall, and the front
		# door at south-left framing in some streetlight.
		# Counter front box spans Blender X∈[+4.5,+5.5] — camera must
		# sit EAST of that edge (clerk-side aisle, X∈[+5.5,+6.0]) or
		# we render from inside the counter geometry. Use +5.78 so
		# we're firmly in Sam's stance band but still ~12cm from the
		# east wall at +5.9 (WALL_THICK=0.20, wall centered at +6.0).
		# Camera height 2.05m — Sam-on-a-rubber-mat eye level, lifted
		# so she looks DOWN over the counter top (top at Z≈1.0)
		# instead of having the counter-front face fill mid-frame
		# (that was the "pink box" — counter formica catching warm
		# ambient + saturation adjustment, reading as a flat panel).
		# Pitch is positive-ish (+0.04 rad slight UP) so the gaze
		# clears the counter top and lands on the aisles + west wall.
		# Blender (+5.78, +5.0, 2.05) → Godot (+5.78, 2.05, -5.0).
		# +90° Y rotation swings default -Z gaze to -X (west, into
		# the store). (Right-hand rule around +Y: -Z → -X under +π/2.
		# The diner_interior preset uses -π/2 because its "front
		# door" actually faces +X-out; the kwik_stop east wall is a
		# solid backing for Sam, so the camera looks the OTHER way.)
		# RE-VANTAGED 2026-09-03: vantage_obstruction_audit --propose (the register edge filled a third of frame within 1 m)
		"camera_origin": Vector3(5.28, 2.05, -3.00),
		"camera_rotation": Vector3(0.04, 1.178, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"kwik_stop_interior_van": {
		# (pass 585) ch3 n30: the NexCorp van she notices on her drive
		"scene": "res://scenes/locales/kwik_stop.tscn",
		"requires_glb": "res://assets/3d/locales/kwik_stop.glb",
		# SAM'S POV — behind the east-wall counter looking west into
		# the store. Counter is at Blender X=+5, Y∈[3,7]; Sam stands
		# at X≈+5.5 (just east of counter), Y≈+5 (mid-run), 1.65m
		# eye-level. Looking west (-X) sees: register edge in the
		# near foreground, aisles running E-W down the middle, the
		# coffee/slurpee station on the far west wall, and the front
		# door at south-left framing in some streetlight.
		# Counter front box spans Blender X∈[+4.5,+5.5] — camera must
		# sit EAST of that edge (clerk-side aisle, X∈[+5.5,+6.0]) or
		# we render from inside the counter geometry. Use +5.78 so
		# we're firmly in Sam's stance band but still ~12cm from the
		# east wall at +5.9 (WALL_THICK=0.20, wall centered at +6.0).
		# Camera height 2.05m — Sam-on-a-rubber-mat eye level, lifted
		# so she looks DOWN over the counter top (top at Z≈1.0)
		# instead of having the counter-front face fill mid-frame
		# (that was the "pink box" — counter formica catching warm
		# ambient + saturation adjustment, reading as a flat panel).
		# Pitch is positive-ish (+0.04 rad slight UP) so the gaze
		# clears the counter top and lands on the aisles + west wall.
		# Blender (+5.78, +5.0, 2.05) → Godot (+5.78, 2.05, -5.0).
		# +90° Y rotation swings default -Z gaze to -X (west, into
		# the store). (Right-hand rule around +Y: -Z → -X under +π/2.
		# The diner_interior preset uses -π/2 because its "front
		# door" actually faces +X-out; the kwik_stop east wall is a
		# solid backing for Sam, so the camera looks the OTHER way.)
		# RE-VANTAGED 2026-09-03: vantage_obstruction_audit --propose (the register edge filled a third of frame within 1 m)
		"camera_origin": Vector3(5.28, 2.05, -3.00),
		"camera_rotation": Vector3(0.04, 1.178, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"kwik_stop_interior_card": {
		# (pass 585) ch4: the roofer's card ('He had handed her a card')
		"scene": "res://scenes/locales/kwik_stop.tscn",
		"requires_glb": "res://assets/3d/locales/kwik_stop.glb",
		# SAM'S POV — behind the east-wall counter looking west into
		# the store. Counter is at Blender X=+5, Y∈[3,7]; Sam stands
		# at X≈+5.5 (just east of counter), Y≈+5 (mid-run), 1.65m
		# eye-level. Looking west (-X) sees: register edge in the
		# near foreground, aisles running E-W down the middle, the
		# coffee/slurpee station on the far west wall, and the front
		# door at south-left framing in some streetlight.
		# Counter front box spans Blender X∈[+4.5,+5.5] — camera must
		# sit EAST of that edge (clerk-side aisle, X∈[+5.5,+6.0]) or
		# we render from inside the counter geometry. Use +5.78 so
		# we're firmly in Sam's stance band but still ~12cm from the
		# east wall at +5.9 (WALL_THICK=0.20, wall centered at +6.0).
		# Camera height 2.05m — Sam-on-a-rubber-mat eye level, lifted
		# so she looks DOWN over the counter top (top at Z≈1.0)
		# instead of having the counter-front face fill mid-frame
		# (that was the "pink box" — counter formica catching warm
		# ambient + saturation adjustment, reading as a flat panel).
		# Pitch is positive-ish (+0.04 rad slight UP) so the gaze
		# clears the counter top and lands on the aisles + west wall.
		# Blender (+5.78, +5.0, 2.05) → Godot (+5.78, 2.05, -5.0).
		# +90° Y rotation swings default -Z gaze to -X (west, into
		# the store). (Right-hand rule around +Y: -Z → -X under +π/2.
		# The diner_interior preset uses -π/2 because its "front
		# door" actually faces +X-out; the kwik_stop east wall is a
		# solid backing for Sam, so the camera looks the OTHER way.)
		# RE-VANTAGED 2026-09-03: vantage_obstruction_audit --propose (the register edge filled a third of frame within 1 m)
		"camera_origin": Vector3(5.28, 2.05, -3.00),
		"camera_rotation": Vector3(0.04, 1.178, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"kwik_stop_after": {
		# AFTER (vol 6 ch15 n274-, pass 450): the store once Mark and Lucy have gone — 'The two empty water bottles are on the table. The brochure-fan is on the table.' The plain view with their table as they left it (ML_* parts).
		"scene": "res://scenes/locales/kwik_stop.tscn",
		"requires_glb": "res://assets/3d/locales/kwik_stop.glb",
		# SAM'S POV — behind the east-wall counter looking west into
		# the store. Counter is at Blender X=+5, Y∈[3,7]; Sam stands
		# at X≈+5.5 (just east of counter), Y≈+5 (mid-run), 1.65m
		# eye-level. Looking west (-X) sees: register edge in the
		# near foreground, aisles running E-W down the middle, the
		# coffee/slurpee station on the far west wall, and the front
		# door at south-left framing in some streetlight.
		# Counter front box spans Blender X∈[+4.5,+5.5] — camera must
		# sit EAST of that edge (clerk-side aisle, X∈[+5.5,+6.0]) or
		# we render from inside the counter geometry. Use +5.78 so
		# we're firmly in Sam's stance band but still ~12cm from the
		# east wall at +5.9 (WALL_THICK=0.20, wall centered at +6.0).
		# Camera height 2.05m — Sam-on-a-rubber-mat eye level, lifted
		# so she looks DOWN over the counter top (top at Z≈1.0)
		# instead of having the counter-front face fill mid-frame
		# (that was the "pink box" — counter formica catching warm
		# ambient + saturation adjustment, reading as a flat panel).
		# Pitch is positive-ish (+0.04 rad slight UP) so the gaze
		# clears the counter top and lands on the aisles + west wall.
		# Blender (+5.78, +5.0, 2.05) → Godot (+5.78, 2.05, -5.0).
		# +90° Y rotation swings default -Z gaze to -X (west, into
		# the store). (Right-hand rule around +Y: -Z → -X under +π/2.
		# The diner_interior preset uses -π/2 because its "front
		# door" actually faces +X-out; the kwik_stop east wall is a
		# solid backing for Sam, so the camera looks the OTHER way.)
		# RE-VANTAGED 2026-09-03: vantage_obstruction_audit --propose (the register edge filled a third of frame within 1 m)
		"camera_origin": Vector3(5.28, 2.05, -3.00),
		"camera_rotation": Vector3(0.04, 1.178, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"kwik_stop_morning": {
		# (pass 432) ch6: Sam's Monday morning shift — the office clock reads 06:58
		"scene": "res://scenes/locales/kwik_stop.tscn",
		"requires_glb": "res://assets/3d/locales/kwik_stop.glb",
		# SAM'S POV — behind the east-wall counter looking west into
		# the store. Counter is at Blender X=+5, Y∈[3,7]; Sam stands
		# at X≈+5.5 (just east of counter), Y≈+5 (mid-run), 1.65m
		# eye-level. Looking west (-X) sees: register edge in the
		# near foreground, aisles running E-W down the middle, the
		# coffee/slurpee station on the far west wall, and the front
		# door at south-left framing in some streetlight.
		# Counter front box spans Blender X∈[+4.5,+5.5] — camera must
		# sit EAST of that edge (clerk-side aisle, X∈[+5.5,+6.0]) or
		# we render from inside the counter geometry. Use +5.78 so
		# we're firmly in Sam's stance band but still ~12cm from the
		# east wall at +5.9 (WALL_THICK=0.20, wall centered at +6.0).
		# Camera height 2.05m — Sam-on-a-rubber-mat eye level, lifted
		# so she looks DOWN over the counter top (top at Z≈1.0)
		# instead of having the counter-front face fill mid-frame
		# (that was the "pink box" — counter formica catching warm
		# ambient + saturation adjustment, reading as a flat panel).
		# Pitch is positive-ish (+0.04 rad slight UP) so the gaze
		# clears the counter top and lands on the aisles + west wall.
		# Blender (+5.78, +5.0, 2.05) → Godot (+5.78, 2.05, -5.0).
		# +90° Y rotation swings default -Z gaze to -X (west, into
		# the store). (Right-hand rule around +Y: -Z → -X under +π/2.
		# The diner_interior preset uses -π/2 because its "front
		# door" actually faces +X-out; the kwik_stop east wall is a
		# solid backing for Sam, so the camera looks the OTHER way.)
		# RE-VANTAGED 2026-09-03: vantage_obstruction_audit --propose (the register edge filled a third of frame within 1 m)
		"camera_origin": Vector3(5.28, 2.05, -3.00),
		"camera_rotation": Vector3(0.04, 1.178, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	# (2026-10-27) THE RED PEUGEOT in the lot — the same store, the same
	# vantage, with the car in the far corner (vol6 ch15, 9:47 until the
	# tow at 11:28). Parts named `…__kwik_stop_peugeot` exist only here.
	"kwik_stop_peugeot": {
		"scene": "res://scenes/locales/kwik_stop.tscn",
		"requires_glb": "res://assets/3d/locales/kwik_stop.glb",
		"camera_origin": Vector3(5.28, 2.05, -3.00),
		"camera_rotation": Vector3(0.04, 1.178, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	# (2026-10-27, pass 184) the rest of its morning, one preset per state:
	# "He pops the hood" (the hood up, the steam) · 11:08 the tow truck
	# backed up to it · 11:28 "the Peugeot is on the truck"
	"kwik_stop_hood": {
		"scene": "res://scenes/locales/kwik_stop.tscn",
		"requires_glb": "res://assets/3d/locales/kwik_stop.glb",
		"camera_origin": Vector3(5.28, 2.05, -3.00),
		"camera_rotation": Vector3(0.04, 1.178, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"kwik_stop_tow": {
		"scene": "res://scenes/locales/kwik_stop.tscn",
		"requires_glb": "res://assets/3d/locales/kwik_stop.glb",
		"camera_origin": Vector3(5.28, 2.05, -3.00),
		"camera_rotation": Vector3(0.04, 1.178, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"kwik_stop_towed": {
		"scene": "res://scenes/locales/kwik_stop.tscn",
		"requires_glb": "res://assets/3d/locales/kwik_stop.glb",
		"camera_origin": Vector3(5.28, 2.05, -3.00),
		"camera_rotation": Vector3(0.04, 1.178, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	# (pass 701) THE LOT AT NIGHT, IN THE RAIN (vol 6 ch4_kitchen n82-85): "At
	# nine-seventeen, in the Kwik Stop parking lot half a mile away, the white
	# sedan pulls up. The reporter and her partner sit in the car." It played
	# over the Millers' kitchen. Every other Kwik Stop view is Sam's by day from
	# behind the counter; this one stands OUTSIDE, under the canopy by the east
	# island (blender 3, -12.5), looking northwest across the wet lot at the
	# sedan backed into the west stall under the lot light, the lit storefront
	# to its right. The day lights leave; the canopy downlights, the sodium lot
	# lamp and the store's glow through the glass carry it (tagged in the tscn).
	"kwik_stop_lot_night": {
		"scene": "res://scenes/locales/kwik_stop.tscn",
		"requires_glb": "res://assets/3d/locales/kwik_stop.glb",
		"strip": ["Sun_SouthWindows", "Key_FluorescentOverhead", "Back_CoolerGlow"],
		"camera_origin": Vector3(3.00, 1.55, 12.50),
		"camera_rotation": Vector3(-0.045, 0.85, 0.0),
		"fov": 52.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.10, 1), "sky_horizon": Color(0.15, 0.15, 0.19, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.32, 0.34, 0.44, 1), "ambient_energy": 0.30, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
		"far": 650.0,
	},
	"kwik_stop_lot_night_gone": {
		# (pass 817) ch4 n84-85: 'At ten-oh-four, the sedan pulls out' (n83) — the west stall empty; the reporter sedan is tagged to kwik_stop_lot_night alone
		"scene": "res://scenes/locales/kwik_stop.tscn",
		"requires_glb": "res://assets/3d/locales/kwik_stop.glb",
		"strip": ["Sun_SouthWindows", "Key_FluorescentOverhead", "Back_CoolerGlow"],
		"camera_origin": Vector3(3.00, 1.55, 12.50),
		"camera_rotation": Vector3(-0.045, 0.85, 0.0),
		"fov": 52.0,
		"env": {"sky_top": Color(0.05, 0.06, 0.10, 1), "sky_horizon": Color(0.15, 0.15, 0.19, 1),
			"ground_horizon": Color(0.08, 0.08, 0.10, 1), "ground_bottom": Color(0.03, 0.03, 0.04, 1),
			"ambient_color": Color(0.32, 0.34, 0.44, 1), "ambient_energy": 0.30, "fog_color": Color(0.12, 0.12, 0.16, 1)},
		"suppress_input": true,
		"far": 650.0,
	},
	# ── Vols 1-2 · 3D migration (2026-08-03) ─────────────────────
	# "Visual novel backgrounds are 3d scenes." The legacy 2D JPEG
	# refs migrated onto locales; these presets are the new sets.
	"missing_link_exterior": {
		"scene": "res://scenes/locales/missing_link_exterior.tscn",
		"requires_glb": "res://assets/3d/locales/missing_link_exterior.glb",
		# OUTDOOR dusk roadside. Build coords: road E-W at y∈[0,3.4],
		# gravel lot behind it, diner front face y=8 (godot z=-8),
		# x∈[-4.5,3.5]; MISSING LINK pole sign at (-6.5, z=-6.5); gas
		# pump island mid-apron (-3.2, z=-5.4); depot awning against
		# the diner's east end (5.6, z=-6.6). Camera across the road
		# on the far shoulder — the full wide: road + puddles
		# foreground, pumps, diner window band, sign frame-left,
		# awning frame-right.
		"camera_origin": Vector3(-3.0, 1.75, 0.5),
		"camera_rotation": Vector3(-0.02, deg_to_rad(-8.0), 0.0),
		"fov": 62.0,
		"suppress_input": true,
		"far": 800.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"shuttle_bench": {
		"scene": "res://scenes/locales/missing_link_exterior.tscn",
		"requires_glb": "res://assets/3d/locales/missing_link_exterior.glb",
		# Same set, second vantage — vol1's highest-traffic bg (the
		# whole link_* chain plays sitting at the stop). Seated height
		# under the depot awning (godot 5.6, z=-6.6) looking W past
		# the diner front: window band right, pumps + pole sign
		# center, wet road left, awning post kissing frame right.
		# (2026-10-30, pass 241) from the bench's E end, a little S of W: the
		# old seat at x 5.5 had the route board's post at the left edge and
		# the awning's back panel across the right third
		"camera_origin": Vector3(6.6, 1.25, -6.0),
		"camera_rotation": Vector3(-0.03, 1.60, 0.0),
		"fov": 60.0,
		"suppress_input": true,
		"far": 800.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"shuttle_bench_bus": {
		"scene": "res://scenes/locales/missing_link_exterior.tscn",
		"requires_glb": "res://assets/3d/locales/missing_link_exterior.glb",
		# (2026-10-31) the Shillelagh pulled in: "a shape too large for the
		# apron pulls in, slow, without sound ... a long bus the color of old
		# copper." From the apron's east end past the lamp pole, the nose
		# three-quarter and the open doors down its kerb side, the diner and
		# the bench beyond. The bus and its cabin lights exist only here.
		"camera_origin": Vector3(10.6, 1.55, -6.6),
		"camera_rotation": Vector3(-0.025, 1.855, 0.0),
		"fov": 60.0,
		"suppress_input": true,
		"far": 800.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"briar_falls_rest_stop": {
		"scene": "res://scenes/locales/briar_falls.tscn",
		"requires_glb": "res://assets/3d/locales/briar_falls.glb",
		# OUTDOOR mountain day. Build coords: lot y∈[0,6] (godot
		# z∈[0,-6], x∈[-8,4]); stone building front y=8 (z=-8) at
		# x∈[-5,-0.5]; trailhead posts (6.5, z=-8.6); overlook deck
		# NE (9.25, z=-14.5); picnic tables west grass; pines all
		# round; valley ridges + falls thread far north. Camera
		# east of the minivan (parked at godot -3.2, z=-3.6) looking
		# NW: van faux-wood flank frame-left, brown-brick building +
		# vending machine center, trailhead box right.
		"camera_origin": Vector3(0.5, 1.70, -1.2),
		"camera_rotation": Vector3(-0.02, deg_to_rad(22.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"briar_falls_building": {
		"scene": "res://scenes/locales/briar_falls.tscn",
		"requires_glb": "res://assets/3d/locales/briar_falls.glb",
		# Three-quarter on the CCC stone building from the walk's
		# east side: door + lintel center, flanking windows, stepped
		# timber roof, info board frame left.
		# RE-VANTAGED 2026-09-03 by vantage_obstruction_audit --propose
		# (user: "another establishing shot that is 90 percent wall").
		"camera_origin": Vector3(6.70, 1.65, -2.70),
		"camera_rotation": Vector3(-0.03, 0.654, 0.0),
		"fov": 55.0,
		"suppress_input": true,
		"far": 700.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"briar_falls_trail": {
		"scene": "res://scenes/locales/briar_falls.tscn",
		"requires_glb": "res://assets/3d/locales/briar_falls.glb",
		# At the trailhead posts looking up the path as it bends NE
		# through the pines toward the overlook; crossbeam sign
		# overhead, dirt path leading the eye.
		# (2026-10-29) back to the lot's edge: at the posts a post filled the
		# left of frame and the box was cut off. Now the posts, the crossbeam
		# sign, THE BOX ("Lid hinged from the back. A pencil on a string.")
		# and the path into the firs — where the dog sits and stares.
		"camera_origin": Vector3(3.6, 1.60, -5.4),
		"camera_rotation": Vector3(-0.12, -0.507, 0.0),
		"fov": 60.0,
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"briar_falls_overlook": {
		"scene": "res://scenes/locales/briar_falls.tscn",
		"requires_glb": "res://assets/3d/locales/briar_falls.glb",
		# On the basalt slab at the rail: the first-stage shelf and
		# the column dropping out of sight below, mist rising, the
		# ribbon + 707 key on the top rail frame-right, ridges beyond.
		# (2026-10-30, draft 2: the land past the rail falls away now — the
		# camera looks down over the rail onto the shelf, the lip and the
		# column, the gorge and the mist column beyond)
		"camera_origin": Vector3(9.0, 1.82, -15.0),
		"camera_rotation": Vector3(-0.33, deg_to_rad(4.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
		"far": 650.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"briar_falls_picnic": {
		"scene": "res://scenes/locales/briar_falls.tscn",
		"requires_glb": "res://assets/3d/locales/briar_falls.glb",
		# At the shelter's SE corner looking NW under the corrugated
		# roof: all three tables (the loose third shoved off-square),
		# the carved-initials tabletop nearest, pines beyond.
		# RE-VANTAGED 2026-09-03 by vantage_obstruction_audit --propose
		# (user: "another establishing shot that is 90 percent wall").
		"camera_origin": Vector3(3.40, 1.60, -1.35),
		"camera_rotation": Vector3(-0.03, 0.262, 0.0),
		"fov": 60.0,
		"suppress_input": true,
		"far": 700.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"faust_apartment_day": {
		"scene": "res://scenes/locales/faust_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/faust_apartment.glb",
		# DRAFT 3 (2026-10-09): studio 8 x 6.6 (godot x in [-4,4],
		# z in [0,-6.6], ceil 2.95). Bed NW corner (-2.85,-5.4), the
		# painting corner by the E window (easel 2.3,-3.7), bathroom SE,
		# W-wall bookcase + reading chair, kitchenette SW. Camera just
		# inside the door looking N: bed far left, easel frame-right.
		"camera_origin": Vector3(-0.20, 1.62, -0.75),
		"camera_rotation": Vector3(-0.122, deg_to_rad(-12.0), 0.0),
		"fov": 66.0,
		# the painting morning: the set's sky is the 4 am one
		"env": {"sky_top": Color(0.40, 0.58, 0.84, 1), "sky_horizon": Color(0.82, 0.86, 0.88, 1),
			"ground_horizon": Color(0.52, 0.52, 0.50, 1), "ground_bottom": Color(0.30, 0.30, 0.28, 1),
			"ambient_color": Color(0.86, 0.82, 0.74, 1), "ambient_energy": 1.05,
			"fog_color": Color(0.80, 0.78, 0.72, 1)},
		"suppress_input": true,
	},
	"faust_bedroom": {
		"scene": "res://scenes/locales/faust_apartment.tscn",
		"requires_glb": "res://assets/3d/locales/faust_apartment.glb",
		# Same set, the 4am vantage — mid-room looking NW at the bed
		# corner: red blanket, the canvas over the headboard, the
		# nightstand lamp + alarm; bookcase and reading chair frame-left.
		# (2026-10-21: the couch stands mid-studio now — the lens steps east of
		# its low table so the couch's back is a foreground edge, not the frame)
		# (2026-10-30: it still was the frame — the couch's back faces the bed,
		# so any lens east of it looks over it. The lens stands in the aisle
		# between the couch and the bed's foot, looking north up the bed to the
		# headboard wall: "Sitting at the foot of his bed is a woman.")
		"camera_origin": Vector3(-1.40, 1.55, -1.00),
		"camera_rotation": Vector3(-0.14, 0.255, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"carnival_lot": {
		"scene": "res://scenes/locales/carnival_lot.tscn",
		"requires_glb": "res://assets/3d/locales/carnival_lot.glb",
		# The abandoned carnival (built for the Strength arcana, now
		# also vol2's cliffside/Seagash circus). Build coords: lot
		# 24×18 centered on origin (godot z∈[-9,9] both ways), big
		# top at (-6, z=0), ticket booth + lion wagon east. Camera at
		# the south wall looking N across the dirt: big top frame
		# left, merry-go-round center, limestone wall foreground.
		"camera_origin": Vector3(2.0, 1.70, 7.5),
		"camera_rotation": Vector3(-0.02, deg_to_rad(12.0), 0.0),
		"fov": 68.0,
		"suppress_input": true,
	},
	# ── Vols 1-2 · migration debt wave (2026-08-03, second pass) ──
	# The nine sets that close the 2D-background estate to zero.
	# (2026-11-03) vol1 ch11, THE ALL-NIGHT DRUGSTORE: "It's Faust's drugstore, or
	# a cousin of it ... It's also a gas station: pumps outside on the water, a
	# methane torch burning on a pole ... Every light is on, inside and out";
	# Judgement Day "waiting with its engine idling" at the dock. The same
	# vantage as pharmacy_floor, night; the lot is water (the Purg_ waterfront,
	# tagged to this view; the lot, its cars and the street stripped)
	"drugstore_purgatory": {
		"scene": "res://scenes/locales/pharmacy.tscn",
		"requires_glb": "res://assets/3d/locales/pharmacy.glb",
		"camera_origin": Vector3(1.20, 2.10, -15.98),
		"camera_rotation": Vector3(-0.050, -3.123, 0.0),
		"fov": 64.0,
		"strip": ["Out_Lot", "Out_Car_", "Out_Stall", "Out_Fire_Lane", "Out_Corral", "View_S", "Sun_Storefront"],
		"env": {"sky_top": Color(0.03, 0.04, 0.08, 1), "sky_horizon": Color(0.12, 0.12, 0.18, 1),
			"ground_horizon": Color(0.06, 0.07, 0.10, 1), "ground_bottom": Color(0.02, 0.02, 0.03, 1)},
		"far": 600.0,
		"suppress_input": true,
	},
	"drugstore_purgatory_cat": {
		# (pass 427) n26-n34: the gray cat out of the carrier, on the reception counter's ledge facing Faust, until he carries her out
		"scene": "res://scenes/locales/pharmacy.tscn",
		"requires_glb": "res://assets/3d/locales/pharmacy.glb",
		"camera_origin": Vector3(1.20, 2.10, -15.98),
		"camera_rotation": Vector3(-0.050, -3.123, 0.0),
		"fov": 64.0,
		"strip": ["Out_Lot", "Out_Car_", "Out_Stall", "Out_Fire_Lane", "Out_Corral", "View_S", "Sun_Storefront"],
		"env": {"sky_top": Color(0.03, 0.04, 0.08, 1), "sky_horizon": Color(0.12, 0.12, 0.18, 1),
			"ground_horizon": Color(0.06, 0.07, 0.10, 1), "ground_bottom": Color(0.02, 0.02, 0.03, 1)},
		"far": 600.0,
		"suppress_input": true,
	},
	"pharmacy_floor": {
		"scene": "res://scenes/locales/pharmacy.tscn",
		"requires_glb": "res://assets/3d/locales/pharmacy.glb",
		# DRAFT 2 (2026-10-10): the chain drugstore, 26 x 22 m (godot
		# x in [-13,13], z in [0,-22], drop ceiling 3.6). "From my
		# whitewalled fortress of solitude I emerge and bask upon my
		# kingdom": the pharmacist's eye from the raised platform behind
		# PICK UP, over the shelf tops down the lane between cosmetics and
		# vitamins to the storefront glass and the lot. At the counter's
		# edge, so the station signs hang above the frame, not across it.
		"camera_origin": Vector3(1.20, 2.10, -15.98),
		"camera_rotation": Vector3(-0.050, -3.123, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"pharmacy_office": {
		"scene": "res://scenes/locales/pharmacy.tscn",
		"requires_glb": "res://assets/3d/locales/pharmacy.glb",
		# Same set, the office behind the pharmacy (on its 45 cm platform):
		# from the SW corner by the door — the desk with the computer, the
		# coffee and the open bottle on the N wall, the full-length mirror
		# on the E wall ("Faust stands up and inspects himself").
		"camera_origin": Vector3(2.20, 2.07, -18.95),
		"camera_rotation": Vector3(-0.232, -0.939, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"beach_night": {
		"scene": "res://scenes/locales/grunion_beach.tscn",
		"requires_glb": "res://assets/3d/locales/grunion_beach.glb",
		# OUTDOOR clouded-moon shore. Dry sand → wet band (z≈-9) →
		# surf lines → black sea → the cloud deck 140-200 m out with
		# the moon in its gap (draft 2, 2026-09-30). Camera at the
		# dune foot looking N down the narrator's footprints to the
		# water — the ghost scene's vantage: driftwood left third, the
		# moon gap right third, the walk down the middle.
		"camera_origin": Vector3(-0.3, 1.6, -1.6),
		"camera_rotation": Vector3(-0.10, deg_to_rad(16.0), 0.0),
		"fov": 60.0,
		# (2026-10-29) the ghost scene has no fire: the bonfire is beach_bonfire's
		"strip": ["Bonfire_"],
		# (2026-10-30, draft 3) "the moon could not be seen behind the clouds":
		# an overcast sky, so the deck reads as its darker underside and not
		# as cut-outs on a clear night
		"env": {"sky_top": Color(0.15, 0.16, 0.21, 1), "sky_horizon": Color(0.25, 0.26, 0.31, 1),
			"ground_horizon": Color(0.14, 0.14, 0.16, 1), "ground_bottom": Color(0.06, 0.06, 0.07, 1)},
		"suppress_input": true,
		"far": 1200.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# ── VOL 2 ch6 — Philip's night (2026-11-02) ──
	# "One summer night baked on the beach"; "Philip saw the ocean rise up
	# and he scrambled for his surf board. His friends slept through the
	# rising surf." Behind the sleepers, NNE over the campfire burned to its
	# embers, his kicked-off blanket, the boards stood in the sand, the water.
	"philip_beach": {
		"scene": "res://scenes/locales/grunion_beach.tscn",
		"requires_glb": "res://assets/3d/locales/grunion_beach.glb",
		"camera_origin": Vector3(31.0, 2.2, 2.6),
		"camera_rotation": Vector3(-0.1787, -0.2389, 0.0),
		"fov": 54.0,
		"strip": ["Bonfire_"],
		"env": {"sky_top": Color(0.15, 0.16, 0.21, 1), "sky_horizon": Color(0.25, 0.26, 0.31, 1),
			"ground_horizon": Color(0.14, 0.14, 0.16, 1), "ground_bottom": Color(0.06, 0.06, 0.07, 1)},
		"suppress_input": true,
		"far": 1200.0,
	},
	# ── VOL 2 — the bonfire (ch10 "The bonfire", ch12x beach blanket) ──
	# (2026-10-29) "Frank and I built a bonfire on the beach"; "the fires
	# run on down the beach as far as anybody can see, one and then
	# another, like porch lights along a county road". From behind the fire
	# on the dune side, NW over it to the water, the line of fires going away
	# west along the dry sand.
	"beach_bonfire": {
		"scene": "res://scenes/locales/grunion_beach.tscn",
		"requires_glb": "res://assets/3d/locales/grunion_beach.glb",
		"camera_origin": Vector3(1.2, 1.4, -2.0),
		"camera_rotation": Vector3(-0.26, 0.633, 0.0),
		"fov": 60.0,
		"suppress_input": true,
		"far": 1200.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"grunion_beach": {
		"scene": "res://scenes/locales/grunion_beach.tscn",
		"requires_glb": "res://assets/3d/locales/grunion_beach.glb",
		# Same set, low at the tide's edge looking W along the wet
		# band — the silver run receding up the beach to the vanishing
		# point, surf frame right (draft 2: the beach runs 200 m each
		# way now; eye 0.9 on the wet band, the run at your feet).
		"camera_origin": Vector3(2.0, 0.9, -8.6),
		"camera_rotation": Vector3(-0.14, deg_to_rad(78.0), 0.0),
		"fov": 60.0,
		# (2026-10-29) the ghost scene has no fire: the bonfire is beach_bonfire's
		"strip": ["Bonfire_"],
		# (2026-10-30, draft 3) "the moon could not be seen behind the clouds":
		# an overcast sky, so the deck reads as its darker underside and not
		# as cut-outs on a clear night
		"env": {"sky_top": Color(0.15, 0.16, 0.21, 1), "sky_horizon": Color(0.25, 0.26, 0.31, 1),
			"ground_horizon": Color(0.14, 0.14, 0.16, 1), "ground_bottom": Color(0.06, 0.06, 0.07, 1)},
		"suppress_input": true,
		"far": 500.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"grunion_beach_day": {
		# (pass 663) vol2 ch2_interlude_two n6-17: 'It all started earlier in the day. There was a beach cleanup my family was a part of' — the beach by day, before the night of n2-5
		"scene": "res://scenes/locales/grunion_beach.tscn",
		"requires_glb": "res://assets/3d/locales/grunion_beach.glb",
		# Same set, low at the tide's edge looking W along the wet
		# band — the silver run receding up the beach to the vanishing
		# point, surf frame right (draft 2: the beach runs 200 m each
		# way now; eye 0.9 on the wet band, the run at your feet).
		# (2026-12-18, render-read c270) the cleanup is a day on the SAND: from the
		# dry sand, eye height, down the beach to the west with the surf on the
		# right (the tide-edge vantage is the night's grunion run)
		"camera_origin": Vector3(2.0, 1.6, -2.4),
		"camera_rotation": Vector3(-0.10, deg_to_rad(52.0), 0.0),
		"fov": 60.0,
		# (2026-10-29) the ghost scene has no fire: the bonfire is beach_bonfire's
		"strip": ["Bonfire_", "Moon_", "Hidden_Moon", "Fill", "Grunion_", "Cloud_", "Philip_"],   # (pass 663) the night rig out; Sun__grunion_beach_day lights the cleanup
		# (2026-12-18, render-read c270) the set is built for its NIGHT: by day the
		# sand read as asphalt grey, the sea near black, the night's cloud deck
		# and moon hung in a blue sky, the grunion run (a night spawn) glittered
		# in the wet band and Philip's camp (another night) sat up the beach
		"recolor": {"Sand_Dry": Color(2.25, 2.10, 1.90), "Sand_Wet": Color(2.40, 2.20, 1.90),
			"Dune": Color(2.10, 2.00, 1.80), "FarDune": Color(2.10, 2.00, 1.80), "Footprint_": Color(2.00, 1.90, 1.70),
			"Sea_": Color(3.20, 4.60, 4.90)},
		# (2026-10-30, draft 3) "the moon could not be seen behind the clouds":
		# an overcast sky, so the deck reads as its darker underside and not
		# as cut-outs on a clear night
		"env": {"sky_top": Color(0.36, 0.54, 0.80, 1), "sky_horizon": Color(0.80, 0.84, 0.86, 1),
			"ground_horizon": Color(0.52, 0.50, 0.44, 1), "ground_bottom": Color(0.24, 0.23, 0.20, 1),
			"ambient_color": Color(0.74, 0.76, 0.80, 1), "ambient_energy": 0.70, "fog_color": Color(0.72, 0.76, 0.80, 1)},
		"suppress_input": true,
		"far": 500.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"bar_exterior_night": {
		"scene": "res://scenes/locales/bar_exterior.tscn",
		"requires_glb": "res://assets/3d/locales/bar_exterior.glb",
		# OUTDOOR night street. Brick face at z=-4.5: recessed door
		# with warm spill (x=-1), neon over it, glowing front window
		# east (x=2.4), parked sedan at the curb, streetlamp (4.8).
		# Camera ACROSS the road at its south edge looking N at the
		# whole frontage — the superpower conversation happens here:
		# the door's spill and the neon over it left of centre, the big
		# window glowing right, the sedan at the curb frame-left, the
		# streetlamp at the right edge, the dark upper story (2026-09-30:
		# on the sidewalk 2.3 m from the facade looking WNW, the lit
		# window filled a third of the frame and the door was a sliver).
		# (2026-10-30) back across the road, level: from 5 m and tilted up,
		# the door and the window filled the frame with no street under them.
		# "Jacob and Emily are talking outside" — the sidewalk, the sedan at the
		# curb, the lamp.
		# (2026-11-18, draft 2) the street at real size: from the far parking
		# lane, the whole frontage with the alley and both neighbours, the
		# double yellow line under it.
		"camera_origin": Vector3(0.9, 1.65, 8.4),
		"camera_rotation": Vector3(0.035, 0.1004, 0.0),
		"fov": 40.0,
		"suppress_input": true,
		"far": 600.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"skatepark_day": {
		"scene": "res://scenes/locales/skatepark.tscn",
		"requires_glb": "res://assets/3d/locales/skatepark.glb",
		# OUTDOOR municipal concrete, day. Slab z∈[0,-12]: THE POOL
		# (coping ring at 0.5, z=-7.2), one pipe hump W, ledge pair,
		# flat rail (-2,-3.5), stair set, chain-link at back, trees
		# beyond. Camera at the slab's S edge looking N and down into
		# the pool (2026-09-30, draft 2: the pool is a real 1.5 m pit
		# with transitions now; the level lens saw only its coping).
		"camera_origin": Vector3(-2.0, 1.70, -0.8),
		"camera_rotation": Vector3(-0.17, deg_to_rad(-21.0), 0.0),
		"fov": 60.0,
		"suppress_input": true,
		"far": 550.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"wagner_home": {
		"scene": "res://scenes/locales/wagner_home.tscn",
		"requires_glb": "res://assets/3d/locales/wagner_home.glb",
		# DRAFT 2 (2026-10-10): Wagner's rented bungalow front room, 7.2 x 6
		# (godot x in [-3.6,3.6], z in [0,-6], ceil 2.6), the kitchen and the
		# hall opening off its N wall. From by the front window, NW across the
		# rug to the stereo wall (turntable, speakers, crates, posters), the
		# skateboard rack by the door at left, the TV and the openings beyond.
		"camera_origin": Vector3(2.20, 1.60, -1.30),
		"camera_rotation": Vector3(-0.084, 1.062, 0.0),
		"fov": 63.0,
		"suppress_input": true,
	},
	"school_newspaper": {
		"scene": "res://scenes/locales/school_newspaper.tscn",
		"requires_glb": "res://assets/3d/locales/school_newspaper.glb",
		# DRAFT 2 (2026-10-10): a real classroom the paper colonised,
		# 9.6 x 8.4 (godot x in [-4.8,4.8], z in [0,-8.4], ceil 3.0), the
		# hall and its lockers past the S door. Layout island centre, the
		# computers under the cork board (DRIFTWOOD across its top) on W,
		# chalkboard and darkroom door N, windows on the field E. Camera
		# just inside the door looking NW over the island to the board.
		"camera_origin": Vector3(2.90, 1.60, -0.90),
		"camera_rotation": Vector3(-0.051, 0.767, 0.0),
		"fov": 64.0,
		"suppress_input": true,
	},
	"sapo_falls": {
		"scene": "res://scenes/locales/sapo_falls.tscn",
		"requires_glb": "res://assets/3d/locales/sapo_falls.glb",
		# OUTDOOR gorge. Stepped rock walls flank; the fall column
		# drops from the rim notch (z≈-13.3, top ~9.5) into the pool
		# with foam ring + mist; wet boulders foreground. Camera on
		# the viewing rocks, pitched up at the column.
		# (2026-10-30: up on the viewing rock so the pool reads past the
		# shore, not a grey slab at a grazing angle)
		"camera_origin": Vector3(0.5, 2.70, -2.4),
		"camera_rotation": Vector3(0.02, deg_to_rad(3.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
		"far": 550.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"sapo_falls_behind": {
		"scene": "res://scenes/locales/sapo_falls.tscn",
		"requires_glb": "res://assets/3d/locales/sapo_falls.glb",
		# (2026-10-23) "under the beat of the cascading wall": on the wet
		# ledge in the alcove behind the veil (blender y 14.3), looking out
		# through the translucent fall at the pool, the gorge and the tepui.
		"camera_origin": Vector3(0.3, 1.50, -17.6),
		"camera_rotation": Vector3(0.0, deg_to_rad(180.0), 0.0),
		"fov": 88.0,
		"env": {"ambient_color": Color(0.50, 0.58, 0.58, 1), "ambient_energy": 0.45, "fog_color": Color(0.40, 0.46, 0.46, 1)},
		"suppress_input": true,
		"far": 550.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"little_switzerland": {
		"scene": "res://scenes/locales/small_wood_farmhouse.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_farmhouse.glb",
		# (2026-10-31) THE GRANDMOTHER'S PLACE by day, vol2 ch1: "turning off a
		# small, one-lane pebble road marked by a sign stating simply — Little
		# Switzerland" to "a beautiful but fallen-upon-disrepair ranch house.
		# It was two stories. Yellowed and mildewed". It is the Link home (Andy,
		# 2026-10-27: "Small Wood house, unified"). From the lane's mouth by the
		# sign, looking up the lane between the pastures to the house, the
		# woods behind it, the river under its alders at the left. (Was an
		# invented alpine village of chalets, little_switzerland.tscn, retired.)
		# (2026-11-04) back 4 m onto the highway's far shoulder: its near
		# lane, the fog line and the lane's pebble flare are the foreground
		"camera_origin": Vector3(12.2, 1.62, 48.0),
		"camera_rotation": Vector3(0.0437, 0.1326, 0.0),
		"fov": 52.0,
		"env": {"sky_top": Color(0.42, 0.60, 0.84, 1), "sky_horizon": Color(0.84, 0.88, 0.90, 1),
			"ground_horizon": Color(0.52, 0.56, 0.44, 1), "ground_bottom": Color(0.28, 0.32, 0.22, 1),
			"ambient_color": Color(0.86, 0.86, 0.80, 1), "ambient_energy": 0.95, "fog_color": Color(0.80, 0.84, 0.86, 1)},
		# the yard's night dressing and the night valley give way to the summer pasture
		"strip": ["Yard_Ground", "Valley_Slope_Ground", "Far_Ridge_Band_", "Far_Cloud_Band_Moonlit",
			"Porch_Spit_Cup", "Porch_Whiskey_Bottle", "Cat_", "Front_Porch_Bulb_Glow",
			"Egg_Stand_"],   # the renters' ("The wife sold chicken eggs by the side of the road"), years on
		"far": 600.0,   # the coast range, 150-300 m out
		"suppress_input": true,
	},
	"club_sharp": {
		"scene": "res://scenes/locales/club_sharp.tscn",
		"requires_glb": "res://assets/3d/locales/club_sharp.glb",
		# vol1 ch4's dream club (2026-10-10): "a gigantic arcade downstairs,
		# several dance floors, and a bowling alley ... a # for a logo". It
		# played on the Foxhole. 24 x 18 main floor; the arcade 4 m below
		# the W atrium; the bowling alley behind the S glass. Camera at the
		# atrium rail looking NE over the dance floors to the bar
		# and Dickens Dean's booth under the #.
		"camera_origin": Vector3(-2.00, 1.75, -6.00),
		"camera_rotation": Vector3(-0.030, -0.755, 0.0),
		"fov": 66.0,
		"suppress_input": true,
	},
	# (2026-10-30) vol1 ch4 "There is a gigantic arcade downstairs, several
	# dance floors, and a bowling alley. Music and movement seem to flow from
	# one area to the next." At the atrium rail, leaning over it: looking W
	# and steeply down on the arcade's cabinet rows four metres below.
	"club_sharp_arcade": {
		"scene": "res://scenes/locales/club_sharp.tscn",
		"requires_glb": "res://assets/3d/locales/club_sharp.glb",
		"camera_origin": Vector3(-3.62, 1.60, -9.0),
		"camera_rotation": Vector3(-0.78, 1.5708, 0.0),
		"fov": 70.0,
		# the floor below in its own light: the cabinets' glow, a thinner haze
		"env": {"ambient_color": Color(0.46, 0.40, 0.66, 1), "ambient_energy": 1.10, "fog_color": Color(0.20, 0.14, 0.30, 1), "fog_density": 0.004},
		# the rail's glass read as the only lit thing in the frame; the main
		# floor's show lights are behind the lens — their slots go to the
		# arcade's own wash (Arcade_Wash_*__club_sharp_arcade)
		"strip": ["Atrium_Rail_Glass", "Dance_Glow_", "Truss_0_Can_", "Truss_1_Can_", "Truss_2_Can_"],
		"suppress_input": true,
	},
	# (2026-10-30) the club after hours, the cage in its two states — vol1
	# ch8 "Sitting caged in the center of the club, beaten and raw is Joan" /
	# "lit like a stage in the middle of a bar"; ch16 "a loose triangle
	# around the up-ended cage". From the floor SE of it: the cage under the
	# stage spot, the dais and the # behind. The parts are tagged
	# Cg_*__<preset>, so each state shows only in its own view.
	"club_sharp_cage": {
		"scene": "res://scenes/locales/club_sharp.tscn",
		"requires_glb": "res://assets/3d/locales/club_sharp.glb",
		"camera_origin": Vector3(5.5, 1.60, -4.0),
		"camera_rotation": Vector3(-0.105, 0.661, 0.0),
		"fov": 60.0,
		"env": {"ambient_color": Color(0.50, 0.44, 0.60, 1), "ambient_energy": 0.22, "fog_color": Color(0.06, 0.05, 0.08, 1)},
		# after hours: the floor show's lights off, so the stage spot is among
		# the 8 lights a mesh takes in the compatibility renderer
		"strip": ["Dancer_", "Dance_Glow_", "Arcade_Glow", "Lane_0_Pin_Light", "Lane_2_Pin_Light", "Lane_4_Pin_Light",
			"Truss_0_Can_1_Practical", "Truss_0_Can_4_Practical", "Truss_1_Can_2_Practical", "Truss_1_Can_5_Practical",
			"Truss_2_Can_1_Practical", "Truss_2_Can_4_Practical"],
		"suppress_input": true,
	},
	"club_sharp_cage_up": {
		"scene": "res://scenes/locales/club_sharp.tscn",
		"requires_glb": "res://assets/3d/locales/club_sharp.glb",
		"camera_origin": Vector3(4.8, 1.30, -4.6),
		"camera_rotation": Vector3(-0.16, 0.700, 0.0),
		"fov": 60.0,
		"env": {"ambient_color": Color(0.50, 0.44, 0.60, 1), "ambient_energy": 0.20, "fog_color": Color(0.06, 0.05, 0.08, 1)},
		# after hours: the floor show's lights off, so the stage spot is among
		# the 8 lights a mesh takes in the compatibility renderer
		"strip": ["Dancer_", "Dance_Glow_", "Arcade_Glow", "Lane_0_Pin_Light", "Lane_2_Pin_Light", "Lane_4_Pin_Light",
			"Truss_0_Can_1_Practical", "Truss_0_Can_4_Practical", "Truss_1_Can_2_Practical", "Truss_1_Can_5_Practical",
			"Truss_2_Can_1_Practical", "Truss_2_Can_4_Practical"],
		"suppress_input": true,
	},
	"smolvud_coop": {
		"scene": "res://scenes/locales/smolvud_coop.tscn",
		"requires_glb": "res://assets/3d/locales/smolvud_coop.glb",
		# vol7's organic co-op on Smolvud's Main Street (2026-10-10; ch12
		# played the visit on the street). 12 x 9 (godot x in [-6,6], z in
		# [0,-9]). Camera in the SW corner by the bulk bins, looking NE over
		# the produce and the gondolas to Margaret's counter by the door.
		"camera_origin": Vector3(-5.00, 1.65, -2.00),
		"camera_rotation": Vector3(-0.048, -1.399, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"graustark_post_office": {
		"scene": "res://scenes/locales/graustark_post_office.tscn",
		"requires_glb": "res://assets/3d/locales/graustark_post_office.glb",
		# vol5 ch20 (2026-10-10): the post office on Elm — the clerk's
		# window, the outgoing bin, the PO boxes, and the line cracked
		# through the tiles from the bin to the door (the beat played on the
		# chalk wall). 9 x 7 (godot x in [-4.5,4.5], z in [0,-7]). Camera
		# inside the open door, looking NW over the line to the counter.
		"camera_origin": Vector3(3.90, 1.70, -1.70),
		"camera_rotation": Vector3(-0.082, 1.040, 0.0),
		"fov": 60.0,
		"suppress_input": true,
	},
	"small_wood_rec_center": {
		"scene": "res://scenes/locales/small_wood_rec_center.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_rec_center.glb",
		# vol2's second interlude (2026-10-10): Small Wood Rec Center, "a
		# small, deteriorating one-room building on the main drag" on a
		# dance night — it played on Harmony Creek's weight room. 12 x 9
		# (godot x in [-6,6], z in [0,-9]). Camera just inside the glass
		# doors ("standing at the entrance horrified") looking N across the
		# dead zone to the deejay's table and the back.
		"camera_origin": Vector3(-2.00, 1.65, -0.90),
		"camera_rotation": Vector3(-0.074, -0.491, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"small_wood_cemetery": {
		"scene": "res://scenes/locales/small_wood_cemetery.tscn",
		"requires_glb": "res://assets/3d/locales/small_wood_cemetery.glb",
		# vol2's graveside (2026-10-10): Small Wood's hillside lawn
		# cemetery — firs and cedars, granite uprights and flat markers,
		# the aunt's open grave under the canopy at the origin, the lane
		# and the hearse. It played on the Graustark tomb city. Camera
		# behind the folding chairs looking N past the canopy.
		"camera_origin": Vector3(1.00, 1.70, 7.50),
		"camera_rotation": Vector3(-0.076, 0.095, 0.0),
		"fov": 58.0,
		"suppress_input": true,
		"far": 700.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"parish_cemetery": {
		"scene": "res://scenes/locales/parish_cemetery.tscn",
		"requires_glb": "res://assets/3d/locales/parish_cemetery.glb",
		# The Graustark above-ground tomb city (built for the
		# Judgement arcana, now also vol2's gravesite). Lot 24×18
		# centered on origin; white vault rows on a walkway grid,
		# central mausoleum (door on its S face, godot z=+2.2), iron
		# fence + gate at the S edge (z=+9). Camera just inside the
		# gate looking N up the central path to the mausoleum door,
		# vault rows flanking.
		# RE-VANTAGED 2026-09-03: the east gate leaf was 0.4 m from the lens; a metre and a half up the path, same look at the mausoleum
		"camera_origin": Vector3(0.60, 1.65, 6.80),
		"camera_rotation": Vector3(-0.02, deg_to_rad(13.0), 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"crumpled_barn_ext": {
		"scene": "res://scenes/locales/crumpled_barn.tscn",
		"requires_glb": "res://assets/3d/locales/crumpled_barn.glb",
		# OUTDOOR overcast field. The standing gable face at z=-8.4
		# (doorway + hay door punched dark), fallen roof planes low
		# behind on rubble, surviving frame posts, remnant fence,
		# weeds. Camera in the field SE of the barn looking NW, three-
		# quarter on the gable so the collapse behind it reads — "a
		# gray barn that lost its back half" (2026-09-30, draft 2: the
		# square-on view hid the fallen roof behind the wall).
		"camera_origin": Vector3(8.0, 1.70, -1.5),
		"camera_rotation": Vector3(-0.07, deg_to_rad(41.8), 0.0),
		"fov": 62.0,
		# (2026-10-23) "bleached": a hazy bright day, not flat overcast
		"env": {"sky_top": Color(0.52, 0.64, 0.80, 1), "sky_horizon": Color(0.86, 0.87, 0.86, 1),
			"ground_horizon": Color(0.56, 0.56, 0.46, 1), "ground_bottom": Color(0.30, 0.30, 0.24, 1),
			"ambient_color": Color(0.80, 0.82, 0.80, 1), "ambient_energy": 0.60, "fog_sky": 0.20},
		"suppress_input": true,
		"far": 900.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"crumpled_barn_int": {
		"scene": "res://scenes/locales/crumpled_barn.tscn",
		"requires_glb": "res://assets/3d/locales/crumpled_barn.glb",
		# Same set, INSIDE the surviving bay behind the gable: the
		# marionette cabinet (Jiggles the Juggler, name in red paint,
		# broken glass fourth wall) and the carved mermaid sign side
		# by side on the gable's inner face; the fallen roof plane
		# fills the low foreground; a daylight shaft falls across
		# them. Camera atop the collapse looking S at the pair.
		# 2026-10-23: 2.8 m from the gable's inner face so the pair fills the
		# frame; the bay darker than the field (ambient 0.35) so the sun's
		# stripes through the rafter remnant read as "sunlight poking through".
		# 2026-10-30 (draft 4): the bay walled in with its broken side boards,
		# so the frame no longer opens on sky either side; fov 88 -> 74.
		"camera_origin": Vector3(-0.35, 1.55, -11.3),
		"camera_rotation": Vector3(-0.04, deg_to_rad(180.0), 0.0),
		"fov": 74.0,
		"env": {"ambient_color": Color(0.60, 0.62, 0.60, 1), "ambient_energy": 0.40, "fog_color": Color(0.30, 0.31, 0.30, 1)},
		"suppress_input": true,
	},
	# ── Vols 5-7 · hero-prop pass (2026-08-03) ───────────────────
	"cabin_road_truck": {
		"scene": "res://scenes/locales/cabin_road.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_road.glb",
		# vol7 ch2: inside Finn's grandfather's Toyota on the gravel
		# pull-out off the approach (blender cab origin (-3.7, -8.2)),
		# behind the road preset's camera. From the bench seat, forward
		# over the dash (the crow on it, rain on the glass) up the road
		# to the transition, the crossing and the stand (2026-10-09:
		# it rendered in Ben's pickup on a Texas turnout).
		"camera_origin": Vector3(-3.7, 1.33, 8.10),
		"camera_rotation": Vector3(-0.10, 0.0, 0.0),
		"fov": 72.0,
		"suppress_input": true,
		"far": 900.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"cabin_road_truck_hexagon": {
		# (pass 621) vol7 ch12_morning n114-120: Finn driving south to Cape Perpetua, 'The rain on the windshield was steady' — the crow with him, the hexagon in the canvas grocery bag (ch2's duffel and charred wood are not in the cab)
		"scene": "res://scenes/locales/cabin_road.tscn",
		"strip": ["Duffel", "Charred_Wood"],
		"requires_glb": "res://assets/3d/locales/cabin_road.glb",
		# vol7 ch2: inside Finn's grandfather's Toyota on the gravel
		# pull-out off the approach (blender cab origin (-3.7, -8.2)),
		# behind the road preset's camera. From the bench seat, forward
		# over the dash (the crow on it, rain on the glass) up the road
		# to the transition, the crossing and the stand (2026-10-09:
		# it rendered in Ben's pickup on a Texas turnout).
		"camera_origin": Vector3(-3.7, 1.33, 8.10),
		"camera_rotation": Vector3(-0.10, 0.0, 0.0),
		"fov": 72.0,
		"suppress_input": true,
		"far": 900.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"cabin_road_truck_kai_night": {
		# (pass 590) Kai's truck up the road at ten at night, the headlights pushing through the stand (vol7 ch16_eight n108-110)
		"strip": ["FinnTruck_", "HP_FinnTruck_Crow", "Overcast_Key", "Fill", "Back_Clearing"],
		"env": {"sky_top": Color(0.03, 0.04, 0.07, 1), "sky_horizon": Color(0.07, 0.08, 0.11, 1),
			"ground_horizon": Color(0.05, 0.05, 0.06, 1), "ground_bottom": Color(0.02, 0.02, 0.03, 1),
			"ambient_color": Color(0.30, 0.34, 0.44, 1), "ambient_energy": 0.30, "fog_color": Color(0.05, 0.06, 0.08, 1)},
		"scene": "res://scenes/locales/cabin_road.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_road.glb",
		# vol7 ch2: inside Finn's grandfather's Toyota on the gravel
		# pull-out off the approach (blender cab origin (-3.7, -8.2)),
		# behind the road preset's camera. From the bench seat, forward
		# over the dash (the crow on it, rain on the glass) up the road
		# to the transition, the crossing and the stand (2026-10-09:
		# it rendered in Ben's pickup on a Texas turnout).
		"camera_origin": Vector3(-3.7, 1.33, 8.10),
		"camera_rotation": Vector3(-0.10, 0.0, 0.0),
		"fov": 72.0,
		"suppress_input": true,
		"far": 900.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"cabin_road_truck_kai": {
		# (pass 590) KAI'S truck, Per's wooden box on the bench seat between them (vol7 ch10_cabin n37-75)
		"strip": ["FinnTruck_", "HP_FinnTruck_Crow"],   # Kai's truck stands where Finn's does (KaiTruck_*__ct_kai)
		"scene": "res://scenes/locales/cabin_road.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_road.glb",
		# vol7 ch2: inside Finn's grandfather's Toyota on the gravel
		# pull-out off the approach (blender cab origin (-3.7, -8.2)),
		# behind the road preset's camera. From the bench seat, forward
		# over the dash (the crow on it, rain on the glass) up the road
		# to the transition, the crossing and the stand (2026-10-09:
		# it rendered in Ben's pickup on a Texas turnout).
		"camera_origin": Vector3(-3.7, 1.33, 8.10),
		"camera_rotation": Vector3(-0.10, 0.0, 0.0),
		"fov": 72.0,
		"suppress_input": true,
		"far": 900.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"cabin_road_truck_two": {
		# (pass 590) Finn's truck with Kai in the passenger seat, the crow on Finn's shoulder (vol7 ch5_cabin n91-116): no crow on the dash, no duffel on the seat
		"strip": ["FinnTruck_Crow", "HP_FinnTruck_Crow", "FinnTruck_Duffel", "FinnTruck_Shortwave"],
		"scene": "res://scenes/locales/cabin_road.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_road.glb",
		# vol7 ch2: inside Finn's grandfather's Toyota on the gravel
		# pull-out off the approach (blender cab origin (-3.7, -8.2)),
		# behind the road preset's camera. From the bench seat, forward
		# over the dash (the crow on it, rain on the glass) up the road
		# to the transition, the crossing and the stand (2026-10-09:
		# it rendered in Ben's pickup on a Texas turnout).
		"camera_origin": Vector3(-3.7, 1.33, 8.10),
		"camera_rotation": Vector3(-0.10, 0.0, 0.0),
		"fov": 72.0,
		"suppress_input": true,
		"far": 900.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"cabin_road_truck_wood": {
		# (pass 590) the cloth open on the duffel, the charred wood on it (vol7 ch2_morning n157-159)
		"scene": "res://scenes/locales/cabin_road.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_road.glb",
		# vol7 ch2: inside Finn's grandfather's Toyota on the gravel
		# pull-out off the approach (blender cab origin (-3.7, -8.2)),
		# behind the road preset's camera. From the bench seat, forward
		# over the dash (the crow on it, rain on the glass) up the road
		# to the transition, the crossing and the stand (2026-10-09:
		# it rendered in Ben's pickup on a Texas turnout).
		"camera_origin": Vector3(-3.7, 1.33, 8.10),
		"camera_rotation": Vector3(-0.10, 0.0, 0.0),
		"fov": 72.0,
		"suppress_input": true,
		"far": 900.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"cabin_road": {
		"scene": "res://scenes/locales/cabin_road.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_road.glb",
		# vol7's road, split off louisiana_road (the prose is Oregon:
		# Sitka stand, creek crossings, asphalt giving out to gravel,
		# the switchback). Camera on the asphalt looking N up the
		# climb: transition line at z=-6, creek at z=-10, the bend
		# swinging east, mist in the stand, the clearing gap ahead.
		"camera_origin": Vector3(0.3, 1.70, -2.0),
		"camera_rotation": Vector3(0.02, deg_to_rad(-4.0), 0.0),
		"fov": 62.0,
		"suppress_input": true,
		"far": 900.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# (pass 478) the road to the cabin at six-forty on the September evening
	# of ch22 ("They reached Smolvud at six-fifteen. They drove up to the
	# cabin. They got to the cabin at six-forty." — ch22_portal n85): the
	# same climb under a gray-gold sky going dim, the stand dark either side.
	"cabin_road_dusk": {
		"scene": "res://scenes/locales/cabin_road.tscn",
		"requires_glb": "res://assets/3d/locales/cabin_road.glb",
		"camera_origin": Vector3(0.3, 1.70, -2.0),
		"camera_rotation": Vector3(0.02, deg_to_rad(-4.0), 0.0),
		"fov": 62.0,
		"env": {"sky_top": Color(0.34, 0.36, 0.44, 1), "sky_horizon": Color(0.82, 0.66, 0.46, 1),
			"ground_horizon": Color(0.34, 0.30, 0.26, 1), "ground_bottom": Color(0.12, 0.11, 0.10, 1),
			"ambient_color": Color(0.66, 0.58, 0.50, 1), "ambient_energy": 0.62, "fog_color": Color(0.62, 0.56, 0.48, 1)},
		"suppress_input": true,
		"far": 900.0,
	},
	"cedar_tower_lobby": {
		"scene": "res://scenes/locales/cedar_tower.tscn",
		"requires_glb": "res://assets/3d/locales/cedar_tower.glb",
		# The Oneironautics tower off Old Yachats Road (vol7 ch22 —
		# previously mis-played on the Texas warehouse cathedral).
		# Floors stack vertically in one GLB (riverboat precedent):
		# lobby y=0, studio y=5, quarters y=10, portal y=15;
		# exterior clearing at x≈45. LOBBY: polished cedar, twelve-
		# foot ceiling, the empty reception desk, Dean's portrait on
		# the N wall (looking at his daughter at the photographer's
		# left), cedar stairs + brass handrail at back-right.
		"camera_origin": Vector3(0.0, 1.62, -1.2),
		"camera_rotation": Vector3(-0.02, deg_to_rad(0.0), 0.0),
		"fov": 62.0,
		"suppress_input": true,
		"far": 600.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"cedar_tower_studio": {
		"scene": "res://scenes/locales/cedar_tower.tscn",
		"requires_glb": "res://assets/3d/locales/cedar_tower.glb",
		# Second floor: server racks (green LEDs) at back, desk
		# clusters of four, the poster archive floor-to-ceiling on
		# the S+W walls (Estuary 7 half-sized in brass), the smaller
		# framed photographs of Dean on the E wall. Camera looks NW
		# so the W poster run and the racks share the frame.
		"camera_origin": Vector3(-1.2, 6.60, -1.5),
		"camera_rotation": Vector3(-0.03, deg_to_rad(18.0), 0.0),
		"fov": 66.0,
		"suppress_input": true,
		"far": 600.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"cedar_tower_quarters": {
		"scene": "res://scenes/locales/cedar_tower.tscn",
		"requires_glb": "res://assets/3d/locales/cedar_tower.glb",
		# Third floor: bunks W, the twelve-seat communal table
		# center, the cedar-cabinet kitchen + wood-stove at the E
		# end, the open book on the table.
		"camera_origin": Vector3(0.5, 11.60, -1.0),
		"camera_rotation": Vector3(-0.03, deg_to_rad(8.0), 0.0),
		"fov": 64.0,
		"suppress_input": true,
		"far": 600.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"cedar_tower_portal": {
		"scene": "res://scenes/locales/cedar_tower.tscn",
		"requires_glb": "res://assets/3d/locales/cedar_tower.glb",
		# Fourth floor: the landing, the single unmarked cedar door,
		# the six-by-six translucent window at chest height — and
		# through it the portal room: the smart-glass wall rendering
		# the substrate, the far door where Aria waves.
		"camera_origin": Vector3(0.0, 16.55, -1.3),
		"camera_rotation": Vector3(-0.02, deg_to_rad(0.0), 0.0),
		"fov": 56.0,
		"suppress_input": true,
		"far": 600.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"cedar_tower_exterior": {
		"scene": "res://scenes/locales/cedar_tower.tscn",
		"requires_glb": "res://assets/3d/locales/cedar_tower.glb",
		# The gravel clearing: the wagon, the Sitka ring, the tower's
		# seven cedar-and-glass floors, the seventh running the
		# garden green behind its smart-glass. The tower (blender
		# 45, 12; 26 m) is 30 m off, whole, top to doors; the south
		# arc of the Sitka ring frames the left, the wagon mid-left
		# (2026-09-30: at 18 m and pitched 17° up the frame was the
		# tower's middle floors and five spruce 3 m off the lens).
		# (2026-10-21: the tower is seventy feet on a side now — canon —
		# so the lens backs off to 37 m and pitches less to keep it whole)
		# (pass 476) from beside the wagon, where the text has them: "Tem
		# stopped the wagon at the edge of the clearing. The three of them sat
		# in the wagon and looked at the tower." The wagon lower left at the
		# road's mouth, the tower whole, the cedars framing it.
		"camera_origin": Vector3(38.5, 1.65, 28.5),
		"camera_rotation": Vector3(0.10, -0.12, 0.0),
		"fov": 60.0,
		# (2026-11-12, pass 356) "at three forty-three on a September Monday
		# afternoon" / "the late-afternoon light": the view had no env and
		# built its sky from the scene's flat brown background — the clearing
		# and the tower read red-black. A late-afternoon coastal sky.
		"env": {"sky_top": Color(0.44, 0.55, 0.70, 1), "sky_horizon": Color(0.86, 0.80, 0.68, 1),
			"ground_horizon": Color(0.40, 0.40, 0.34, 1), "ground_bottom": Color(0.18, 0.18, 0.15, 1),
			"ambient_color": Color(0.82, 0.78, 0.70, 1), "ambient_energy": 1.05, "fog_color": Color(0.72, 0.72, 0.68, 1)},
		"suppress_input": true,
		"far": 600.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# (pass 476) "The double-doors eased open ... The three of them stood at the
	# open doorway for a count." The same clearing, the doors swung in (parts
	# tagged __cedar_tower_exterior_open); vol7_ch22_drive n92-93.
	"cedar_tower_exterior_open": {
		"scene": "res://scenes/locales/cedar_tower.tscn",
		"requires_glb": "res://assets/3d/locales/cedar_tower.glb",
		# The gravel clearing: the wagon, the Sitka ring, the tower's
		# seven cedar-and-glass floors, the seventh running the
		# garden green behind its smart-glass. The tower (blender
		# 45, 12; 26 m) is 30 m off, whole, top to doors; the south
		# arc of the Sitka ring frames the left, the wagon mid-left
		# (2026-09-30: at 18 m and pitched 17° up the frame was the
		# tower's middle floors and five spruce 3 m off the lens).
		# (2026-10-21: the tower is seventy feet on a side now — canon —
		# so the lens backs off to 37 m and pitches less to keep it whole)
		# (pass 476) from beside the wagon, where the text has them: "Tem
		# stopped the wagon at the edge of the clearing. The three of them sat
		# in the wagon and looked at the tower." The wagon lower left at the
		# road's mouth, the tower whole, the cedars framing it.
		"camera_origin": Vector3(38.5, 1.65, 28.5),
		"camera_rotation": Vector3(0.10, -0.12, 0.0),
		"fov": 60.0,
		# (2026-11-12, pass 356) "at three forty-three on a September Monday
		# afternoon" / "the late-afternoon light": the view had no env and
		# built its sky from the scene's flat brown background — the clearing
		# and the tower read red-black. A late-afternoon coastal sky.
		"env": {"sky_top": Color(0.44, 0.55, 0.70, 1), "sky_horizon": Color(0.86, 0.80, 0.68, 1),
			"ground_horizon": Color(0.40, 0.40, 0.34, 1), "ground_bottom": Color(0.18, 0.18, 0.15, 1),
			"ambient_color": Color(0.82, 0.78, 0.70, 1), "ambient_energy": 1.05, "fog_color": Color(0.72, 0.72, 0.68, 1)},
		"suppress_input": true,
		"far": 600.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	"nexcorp_gas_go": {
		"scene": "res://scenes/locales/nexcorp_gas_go.tscn",
		"requires_glb": "res://assets/3d/locales/nexcorp_gas_go.glb",
		# The Harmony Creek Gas & Go (Skip's shift) — interior 12×9,
		# pumps + canopy beyond the south glass, locker room back-NW
		# (#4 is Skip's). (2026-10-06: the camera stood 1.5 m from the
		# aisle and saw only shelving.) From the counter's gate by the
		# office looking S down Skip's side of it: the cigarettes on the
		# wall at his back, his stool, the pump controller, the register,
		# and past them the door and the pumps under the canopy.
		# (2026-12-25: the counter runs along the east wall now.)
		"camera_origin": Vector3(4.90, 1.75, -4.95),
		"camera_rotation": Vector3(-0.150, 2.750, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"nexcorp_gas_go_dream": {
		# Diego's DREAM in the cell (vol 6 ch9, pass 449): 'In the dream he is back at the Gas & Go. It is night. He is alone behind the counter. The lot is empty.' The same store from the same place, at night: the daylight rig is the day views' own, the pickup and Skip's things are gone, the canopy and the street light are what is lit outside.
		"scene": "res://scenes/locales/nexcorp_gas_go.tscn",
		"requires_glb": "res://assets/3d/locales/nexcorp_gas_go.glb",
		# The Harmony Creek Gas & Go (Skip's shift) — interior 12×9,
		# pumps + canopy beyond the south glass, locker room back-NW
		# (#4 is Skip's). (2026-10-06: the camera stood 1.5 m from the
		# aisle and saw only shelving.) From the counter's gate by the
		# office looking S down Skip's side of it: the cigarettes on the
		# wall at his back, his stool, the pump controller, the register,
		# and past them the door and the pumps under the canopy.
		# (2026-12-25: the counter runs along the east wall now.)
		"camera_origin": Vector3(4.90, 1.75, -4.95),
		"camera_rotation": Vector3(-0.150, 2.750, 0.0),
		"fov": 62.0,
		# night: a dark sky and a low ambient; the store's tubes, the canopy
		# and one street light do the rest (the .tscn's Night_* lights)
		"env": {"sky_top": Color(0.03, 0.04, 0.09, 1), "sky_horizon": Color(0.10, 0.10, 0.16, 1),
			"ground_horizon": Color(0.06, 0.06, 0.08, 1), "ground_bottom": Color(0.02, 0.02, 0.03, 1),
			"ambient_color": Color(0.34, 0.38, 0.52, 1), "ambient_energy": 0.32, "fog_color": Color(0.08, 0.09, 0.13, 1)},
		# "The lot is empty." · "He is alone behind the counter." (Skip's
		# phone, vape and cooler are Skip's shift, not the dream's)
		"strip": ["Pickup", "Skip_Phone", "Skip_Vape", "Skip_Cooler"],
		"suppress_input": true,
	},
	"nexcorp_gas_go_handoff": {
		"scene": "res://scenes/locales/nexcorp_gas_go.tscn",
		"requires_glb": "res://assets/3d/locales/nexcorp_gas_go.glb",
		# (pass 372) 15:11 to 15:14 of vol 6 ch1: the same store, with the white
		# NexCorp van parked beside the Louisiana pickup in the back lot and its
		# two men out (parts suffixed `__nexcorp_gas_go_handoff`). The camera is
		# nexcorp_gas_go's: "Skip, from where he is standing, cannot see any of this."
		"camera_origin": Vector3(4.90, 1.75, -4.95),
		"camera_rotation": Vector3(-0.150, 2.750, 0.0),
		"fov": 62.0,
		"suppress_input": true,
	},
	"cliffside_circus": {
		"scene": "res://scenes/locales/cliffside_circus.tscn",
		"requires_glb": "res://assets/3d/locales/cliffside_circus.glb",
		# The 1902 sideshow on the headland: "more like a bordello or
		# gaming parlor than an actual circus," built at the cliff's
		# edge over jagged black outcroppings and surf. Camera inside
		# the gate looking N: maroon main building + porch frame-left
		# (z=-8.5), Delores's pool + rail + island center-right
		# (3, z=-5.6), satellite shacks, bunting, the cold sea beyond
		# the edge.
		# RE-VANTAGED 2026-09-03 by vantage_obstruction_audit --propose
		# (user: "another establishing shot that is 90 percent wall").
		# (2026-10-30) through the gate: at (2.25, 0) the carved gate sign
		# hung 2 m in front of the lens and its post took the left third
		"camera_origin": Vector3(1.00, 1.70, -3.20),
		"camera_rotation": Vector3(-0.05, 0.05, 0.0),
		"fov": 68.0,
		"suppress_input": true,
		"far": 350.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
	# (2026-10-30, pass 241) "The main building was true enough built up
	# along the edge of a cliff — overlooking jagged rock outcroppings,
	# beaten raw by the harsh surf beneath." From off the water below (a
	# view from on top hid the drop behind the lip): up at the cliff with
	# the circus on its edge, the jags and the surf at its foot.
	"cliffside_circus_edge": {
		"scene": "res://scenes/locales/cliffside_circus.tscn",
		"requires_glb": "res://assets/3d/locales/cliffside_circus.glb",
		"camera_origin": Vector3(6.0, -11.0, -30.0),
		"camera_rotation": Vector3(0.35, 2.678, 0.0),
		"fov": 66.0,
		"suppress_input": true,
		"far": 450.0,   # (2026-10-31) its far scenery stood past the 200 m default
	},
}

const BG_W: int = 1280
const BG_H: int = 720

@onready var _viewport: SubViewport = $SubViewport
@onready var _anchor: Node3D = $SubViewport/LocationAnchor
@onready var _camera: Camera3D = $SubViewport/Camera3D

var _loaded_preset: String = ""
var _location_instance: Node = null


# ── THE PAINTED ROOM (2026-10-02) ─────────────────────────────────
# The Deck: "background clashing with the new art style and models.
# let's bridge the gap." The heroes are watercolour and ink now; the
# rooms were flat vertex-colour CG. A last pass paints the room in the
# same language (painted_scene.gdshader): a CanvasLayer inside our
# SubViewport, ABOVE the locale's own PostProcess (layer 50), so it
# paints whatever the locale's style pack left. (The container's own
# material slot is TripSync's — the trip still breathes on top.) The
# PAPER is the volume's: each register is painted on its own stock.
const PAINTED_LAYER: int = 90
const VOLUME_PAPER := {
	1: Color(0.93, 0.89, 0.87),   # Faust 3 — a rose-grey rag, the club's wine in it
	2: Color(0.90, 0.92, 0.92),   # Small Wood, 1994 — sea-fog grey
	3: Color(0.93, 0.90, 0.82),   # the Earthman — pulp newsprint, desert ochre
	4: Color(0.92, 0.92, 0.93),   # the zine — copier white, a little toner
	5: Color(0.90, 0.91, 0.88),   # arcana — a cool, grey-white rag
	6: Color(0.96, 0.91, 0.81),   # milk & honey / the community — warm cream
	7: Color(0.91, 0.93, 0.89),   # the cedars — a green-grey wash paper
}
const DEFAULT_PAPER := Color(0.94, 0.91, 0.84)
# One hand for every volume (2026-10-02, the Deck: "I want the look vol 6
# has, but with vol 5's tenor. I didn't want it to go away. It was just
# poorly lit"). The register's tenor is the TRIP layer on top (arcana's
# neon aura) and the room's own lighting; the painting is the same
# everywhere. Only the paper changes with the volume.
var _painted_mat: ShaderMaterial = null
var _noise_shift: Vector2 = Vector2.ZERO
var _paint_amount: float = 1.0               # (never read back from the material: an unset uniform is null — the ch 0 crash, 2026-10-02)
# THE TRIP OVER THE PAINT (2026-10-02). The Deck: "I want the look vol
# 6 has, but with vol 5's tenor. I didn't want it to go away. It was
# just poorly lit." The register's tenor is TripSync's aura on the
# container, OVER this painting. Tried under it: the washes flattened
# its lines and the ink ate its colour — the tenor vanished. Over it,
# screen-blended light on medium-bright paper was glare. So it stays
# over, in the aura's INKED form (trip_sync `paint_under`, set by
# GameEngine when it attaches): the lines darken toward the register's
# hue, the flats take its tint — a colour print carrying neon.
const TRIP_PAINT_UNDER: float = 0.85


func _ready() -> void:
	custom_minimum_size = Vector2(BG_W, BG_H)
	_add_painted_pass()
	_add_contact_shadows()
	_add_art_mask()
	# (2026-11-08) THE SET AT THE SCREEN'S OWN RESOLUTION. A SubViewport
	# sized in canvas units renders 1280x720 and the window stretches it —
	# soft at 1440p. _fit_native sizes it in real pixels and scales the
	# container back down, so the set renders 1:1 on any screen, and fills
	# the canvas's whole width (the camera keeps its vertical field: a wide
	# screen sees more of the room to either side, never less above).
	var sm: Node = get_node_or_null("/root/ScreenMgr")
	if sm != null and sm.has_signal("layout_changed"):
		sm.connect("layout_changed", _fit_native_deferred)
	var st: Node = get_node_or_null("/root/Settings")
	if st != null and st.has_signal("settings_changed"):
		st.connect("settings_changed", func(key: String, _v: Variant) -> void:
			if key == "detail_3d":
				_fit_native_deferred())
	_fit_native_deferred()


var _native_fit_pending: bool = false


func _fit_native_deferred() -> void:
	if _native_fit_pending:
		return
	_native_fit_pending = true
	_fit_native.call_deferred()


func _notification(what: int) -> void:
	if what == NOTIFICATION_PARENTED:
		var pc: Control = get_parent() as Control
		if pc != null and not pc.resized.is_connected(_fit_native_deferred):
			pc.resized.connect(_fit_native_deferred)


func _fit_native() -> void:
	_native_fit_pending = false
	if not is_inside_tree():
		return
	var sm: Node = get_node_or_null("/root/ScreenMgr")
	var k: float = 1.0
	if sm != null and "px_scale" in sm:
		k = maxf(float(sm.get("px_scale")), 1.0)
	var area: Vector2 = get_parent_area_size()
	if area.x < 1.0 or area.y < 1.0:
		return
	custom_minimum_size = Vector2.ZERO
	set_anchors_preset(Control.PRESET_TOP_LEFT)
	# THE COMPOSED WIDTH ON A WIDE SCREEN (2026-11-09, the user, of the
	# Hendersons' garage at 21:9: "it also shows the garage is a side-set,
	# and breaks the illusion, need to reframe."). The camera keeps its
	# vertical field, so a screen wider than 16:9 saw MORE to either side —
	# 110 degrees across where 94 was composed — past the door frame to the
	# set's outer wall and the bare horizon beside it. Every set was dressed,
	# edge-treated and audited for the 16:9 frame's width. So on a wide
	# screen the view HOLDS that width: the SubViewport stays 16:9, as wide
	# as the screen and taller than it, centred — the screen shows the
	# composed frame's middle band at native resolution, nothing new to
	# either side, and no camera, marker or director move changes meaning.
	# A view whose set runs past the wide frame opts in to the panorama:
	# `"wide": "expand"` on its preset (a number is the hold itself: 0
	# expands, 1 holds, 0.5 gives half of each).
	var view_h: float = area.y
	if sm != null and sm.has_method("is_wide_active") and bool(sm.call("is_wide_active")) \
			and sm.has_method("canvas_size") and (sm.call("canvas_size") as Vector2).is_equal_approx(area):
		var composed_h: float = area.x * float(BG_H) / float(BG_W)
		if composed_h > area.y:
			view_h = lerpf(area.y, composed_h, _wide_hold())
	position = Vector2(0.0, (area.y - view_h) * 0.5)
	scale = Vector2(1.0 / k, 1.0 / k)
	size = (Vector2(area.x, view_h) * k).round()
	var st: Node = get_node_or_null("/root/Settings")
	if _viewport != null:
		var rs: float = 1.0
		if st != null and st.has_method("get_3d_scale"):
			rs = float(st.call("get_3d_scale"))
		_viewport.scaling_3d_scale = rs


## How far the loaded view holds its composed 16:9 width on a wider screen:
## 1 = holds it (the default), 0 = expands to the sides (`"wide": "expand"`).
## Which views have EARNED the panorama: resources/vn/wide_views.json, written
## by tools/audit/wide_frame_audit.py (their 21:9 side bands open no void and
## no more sky than the composed frame, for the establishing frame and every
## shot marker). A preset's own "wide" key wins over the list.
const WIDE_VIEWS := "res://resources/vn/wide_views.json"
static var _wide_expand: Dictionary = {}
static var _wide_loaded: bool = false


static func _load_wide_views() -> void:
	_wide_loaded = true
	if not FileAccess.file_exists(WIDE_VIEWS):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(WIDE_VIEWS))
	if not (parsed is Dictionary):
		return
	var data: Dictionary = parsed
	var names: Array = data.get("expand", [])
	for n: Variant in names:
		_wide_expand[String(n)] = true


func _wide_hold() -> float:
	if _loaded_preset == "" or not CAMERA_PRESETS.has(_loaded_preset):
		return 1.0
	var spec: Dictionary = CAMERA_PRESETS[_loaded_preset]
	if not spec.has("wide"):
		if not _wide_loaded:
			_load_wide_views()
		return 0.0 if _wide_expand.has(_loaded_preset) else 1.0
	var w: Variant = spec["wide"]
	if w is String:
		return 0.0 if String(w) == "expand" else 1.0
	return clampf(float(w), 0.0, 1.0) if (w is float or w is int) else 1.0


func _process(_delta: float) -> void:
	_push_noise_shift()
	_flicker_flames()


# ── FLAME LIGHTS (2026-11-03) ─────────────────────────────────────────
# A light whose name says it is a flame — a candle, a torch, a bonfire, a
# burning wreck, embers, a kerosene lamp — breathes instead of burning as
# steady as a bulb (vol1 ch11's "methane torch burning on a pole" was a
# lamp). Chandeliers are bulbs ("Chand_"). The flicker multiplies whatever
# energy the light has: when the mood stack rewrites a light's energy, that
# new value is taken as the flame's base. Phase counts frames from the
# load, so a still rendered N frames in is the same picture every time.
const FLAME_WORDS := {"candle": 0.10, "bonfire": 0.22, "wreckfire": 0.24, "torch": 0.22,
		"ember": 0.07, "kerosene": 0.06, "flame": 0.16, "hearth": 0.14, "campfire": 0.20}
var _flames: Array[Dictionary] = []
var _flame_frame: int = 0


func _collect_flames(root: Node) -> void:
	_flames.clear()
	_flame_frame = 0
	var k: int = 0
	for n: Node in _walk_tree(root):
		if not (n is OmniLight3D or n is SpotLight3D):
			continue
		var low: String = String(n.name).to_lower()
		if low.begins_with("chand"):
			continue
		var amp: float = 0.0
		for w: String in FLAME_WORDS:
			if low.contains(w):
				amp = maxf(amp, float(FLAME_WORDS[w]))
		if amp <= 0.0:
			continue
		var l: Light3D = n as Light3D
		# embers and lamps breathe slowly; open flame quickly
		var rate: float = 0.9 if amp < 0.09 else 2.6
		_flames.append({"light": l, "base": l.light_energy, "last": l.light_energy,
				"amp": amp, "rate": rate, "seed": 1.7 + 2.39 * k})
		k += 1


func _flicker_flames() -> void:
	if _flames.is_empty():
		return
	_flame_frame += 1
	var t: float = _flame_frame / 60.0
	for f: Dictionary in _flames:
		var l: Light3D = f["light"] as Light3D
		if l == null or not is_instance_valid(l):
			continue
		var last: float = float(f["last"])
		if absf(l.light_energy - last) > 0.0005:
			f["base"] = l.light_energy        # someone else set it: the new base
		var r: float = float(f["rate"])
		var s: float = float(f["seed"])
		var wob: float = 0.55 * sin(t * r * 1.00 + s) + 0.30 * sin(t * r * 2.31 + s * 1.7) \
				+ 0.15 * sin(t * r * 5.77 + s * 2.9)
		var e: float = float(f["base"]) * (1.0 + float(f["amp"]) * wob)
		l.light_energy = e
		f["last"] = e


## (2026-12-20, pass 813, the user: "shadows and bevels") CONTACT SHADOWS:
## screen-space ambient occlusion (assets/shaders/contact_shadows.gdshader) on
## a full-screen quad under the VN camera — corners, floor joins and the feet
## of furniture darken before the painter brushes the frame. MM_CONTACT_AO=0
## turns it off; MM_CONTACT_AO=<0..1> sets its strength (an A/B).
func _add_contact_shadows() -> void:
	var env_ao: String = OS.get_environment("MM_CONTACT_AO")
	if env_ao == "0" or _camera == null:
		return
	var sh: Shader = load("res://assets/shaders/contact_shadows.gdshader") as Shader
	if sh == null:
		return
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	var mi := MeshInstance3D.new()
	mi.name = "ContactShadows"
	mi.mesh = quad
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.extra_cull_margin = 16384.0          # never frustum-culled: it IS the screen
	mi.add_to_group("no_surface_kit")
	var mat := ShaderMaterial.new()
	mat.shader = sh
	if env_ao != "":
		mat.set_shader_parameter("strength", clampf(env_ao.to_float(), 0.0, 1.0))
	if OS.get_environment("MM_CONTACT_AO_DEBUG") == "1":
		mat.set_shader_parameter("debug_view", true)
	mat.render_priority = 100               # after every other transparent pass
	mi.material_override = mat
	_camera.add_child(mi)


func _add_painted_pass() -> void:
	var vp: SubViewport = get_node_or_null("SubViewport") as SubViewport
	var sh: Shader = load("res://assets/shaders/painted_scene.gdshader") as Shader
	if vp == null or sh == null:
		return
	var layer := CanvasLayer.new()
	layer.name = "PaintedPass"
	layer.layer = PAINTED_LAYER
	layer.add_to_group("world_render")   # the picture, not HUD — F4 leaves it
	var bb := BackBufferCopy.new()
	bb.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
	layer.add_child(bb)
	var rect := ColorRect.new()
	rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_painted_mat = ShaderMaterial.new()
	_painted_mat.shader = sh
	# (2026-12-18) how much surface grain the wash hands back (the shader's
	# texture_keep, 1.2); MM_TEXTURE_KEEP=<0..2> overrides it for an A/B
	var tk: String = OS.get_environment("MM_TEXTURE_KEEP")
	if tk != "":
		_painted_mat.set_shader_parameter("texture_keep", clampf(tk.to_float(), 0.0, 2.0))
	rect.material = _painted_mat
	layer.add_child(rect)
	vp.add_child(layer)


## (2026-11-09) ART CLARITY: the pictures' mask (scripts/vn/ArtMask.gd) —
## the painted pass, the trip and the locale's post shaders step back over
## the pictures instead of washing them into the wall.
func _add_art_mask() -> void:
	var vp: SubViewport = get_node_or_null("SubViewport") as SubViewport
	if vp == null:
		return
	var am: Node = ArtMaskScript.new()
	am.name = "ArtMask"
	vp.add_child(am)
	am.call("setup", vp)


## The volume's paper (GameEngine, on every 3D bg). 0 = the default stock.
func set_paper_for_volume(vol: int) -> void:
	if _painted_mat == null:
		return
	var c: Color = VOLUME_PAPER.get(vol, DEFAULT_PAPER)
	_painted_mat.set_shader_parameter("paper_color", c)


## 0..1 — 0 shows the locale as rendered (a debug comparison).
func set_paint(amount: float) -> void:
	_paint_amount = clampf(amount, 0.0, 1.0)
	if _painted_mat != null:
		_painted_mat.set_shader_parameter("paint", _paint_amount)
	_tell_mood_painted()


# ── Public API ────────────────────────────────────────────────────
# GameEngine calls this instead of call_deferred("load_location"):
# a [shot:]/[stage:] directive on the first text node after a bg
# node must NOT resolve against the PREVIOUS locale. Marking the
# load pending makes has_locale_loaded() gate the director's
# pending-retry loop until the deferred load actually lands.
# ── A MISSING SET IS SHOWN AS MISSING (pass 95, 2026-10-12) ─────────────
# Every failed load_location tears down the room that was on screen, so the
# next chapter cannot play over the last room that did build (Sam's chapters
# showed Maya's room on a Deck missing sam_bedroom.glb). The frame goes to
# the viewport's clear colour and a notice names the builder to run.
var _missing_notice: CanvasLayer = null


func _unload_for_missing(preset_id: String, what: String) -> void:
	if _location_instance != null and is_instance_valid(_location_instance):
		_location_instance.queue_free()
	_location_instance = null
	_staged_cast.clear()
	_loaded_preset = ""
	var builder: String = what.get_file().get_basename()
	if builder == "" or not what.ends_with(".glb"):
		builder = preset_id
	_show_missing_notice("SET NOT BUILT · %s\ncd godot/tools/blender && ./run_cathedral.sh build_%s.py" % [preset_id, builder])


func _show_missing_notice(text: String) -> void:
	if _missing_notice == null or not is_instance_valid(_missing_notice):
		_missing_notice = CanvasLayer.new()
		_missing_notice.layer = 90
		_missing_notice.add_to_group("ui")
		var lbl := Label.new()
		lbl.name = "Text"
		lbl.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
		lbl.position = Vector2(24, 24)
		lbl.add_theme_font_size_override("font_size", 16)
		lbl.add_theme_color_override("font_color", Color(0.96, 0.78, 0.42))
		lbl.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
		lbl.add_theme_constant_override("outline_size", 4)
		_missing_notice.add_child(lbl)
		add_child(_missing_notice)
	_missing_notice.visible = FirstPersonController.hud_visible
	var t: Label = _missing_notice.get_node("Text") as Label
	t.text = text


func _hide_missing_notice() -> void:
	if _missing_notice != null and is_instance_valid(_missing_notice):
		_missing_notice.queue_free()
	_missing_notice = null


func queue_load(preset_id: String) -> void:
	_pending_preset = preset_id
	call_deferred("load_location", preset_id)


var _pending_preset: String = ""
# why the last load_location returned false (2026-09-24: two presets were
# skipped on every contact sheet with no reason on the page)
var last_load_error: String = ""


func load_location(preset_id: String) -> bool:
	_pending_preset = ""
	if preset_id == _loaded_preset and _location_instance != null:
		return true
	if not CAMERA_PRESETS.has(preset_id):
		push_warning("[Background3D] Unknown preset: %s" % preset_id)
		last_load_error = "unknown preset"
		_unload_for_missing(preset_id, "unknown preset")
		return false
	var done: bool = load_spec(preset_id, CAMERA_PRESETS[preset_id])
	if done:
		_open_painted(preset_id)
	return done


# (2026-12-23) THE GAUNTLET'S ROOMS IN THE VN'S LOOK. A spec shaped like a
# CAMERA_PRESETS entry ({scene, requires_glb, suppress_input, env, strip,
# recolor, style_pack, camera_*}) loads through every pass load_location
# runs (glass, hero art, void, rain, water, surface kit, preset env, the
# locale's PostProcess), so a room with no VN preset still reads like the
# VN. preset_id names it for the per-preset lights and markers; an id that
# isn't a CAMERA_PRESETS key keeps only the set's untagged lights.
func load_spec(preset_id: String, spec: Dictionary) -> bool:
	_ensure_nodes()
	_pending_preset = ""
	if preset_id == _loaded_preset and _location_instance != null:
		return true
	_close_painted()
	# Pre-check the required GLB BEFORE asking Godot to parse the
	# .tscn — locale .glb files are build artifacts (not committed),
	# so a fresh checkout that hasn't run the Blender builders yet
	# will hit a parse-error cascade if we let the .tscn load. The
	# explicit check turns it into a single actionable warning.
	var req_glb: String = spec.get("requires_glb", "")
	# (2026-12-19, the Steam Machine: "assets still missing. backgrounds") an
	# EXPORT ships each .glb as its imported scene only — FileAccess finds no
	# .glb there, so every set read as "not built" in the binary. The import
	# counts (ResourceLoader.exists); the raw file still counts in the editor.
	if req_glb != "" and not (ResourceLoader.exists(req_glb) or FileAccess.file_exists(req_glb)):
		push_warning("[Background3D] GLB missing: %s — build it with `cd godot/tools/blender && ./run_cathedral.sh build_<name>.py`. Falling back to 2D bg." % req_glb)
		last_load_error = "GLB missing: %s" % req_glb
		_unload_for_missing(preset_id, req_glb)
		return false
	# Tear down the previously-loaded location
	if _location_instance != null and is_instance_valid(_location_instance):
		_location_instance.queue_free()
	_location_instance = null
	_staged_cast.clear()   # staged cast dies with the locale instance
	# Load + instantiate the new location
	var ps: PackedScene = load(spec.get("scene", "")) as PackedScene
	if ps == null:
		push_warning("[Background3D] Could not load scene %s" % spec.get("scene", ""))
		last_load_error = "scene failed to load (GLB present — import error?): %s" % String(spec.get("scene", ""))
		_unload_for_missing(preset_id, String(spec.get("scene", "")))
		return false
	_location_instance = ps.instantiate()
	# (2026-10-27) the preset's own parts first: what belongs to another
	# preset leaves before the glass and hero-art passes touch it (freeing
	# a steam puff whose glass material had never drawn tripped the GL
	# renderer's "material is null" four times a load)
	_strip_other_preset_lights(_location_instance, preset_id)
	_strip_prefixes(_location_instance, spec.get("strip", []))
	_recolor_prefixes(_location_instance, spec.get("recolor", {}))
	# Glass is glass (2026-10-02): the builders' vertex alpha becomes
	# real transparency — before this every pane was an opaque slab.
	GlassPass.apply(_location_instance)
	# HERO ART (2026-10-12): the installed pictures (the alley mural, the
	# photo in Diego's mirror ...) laid on their surfaces, stand-ins hidden.
	HeroArtScript.apply(_location_instance, String(spec.get("scene", "")).get_file().get_basename(), preset_id)
	# (2026-11-08) the substrate's holes are holes: Mural_Patch* / Void_*
	# parts become unlit black with a far starfield and a shimmer at the edge
	VoidPass.apply(_location_instance)
	# (2026-12-18, the Deck: "there needs to be some noise on the rainy
	# windows") beads and runners on each window pane's outside face, shown
	# while the scene's weather is rain (AudioMgr.weather_asked())
	RainPass.apply(_location_instance)
	# (2026-12-19, "add the water ripple next") rivers, the bayou, the sea,
	# ponds and puddles: a drifting ripple normal and swell, glinting
	WaterPass.apply(_location_instance)
	# THE SURFACE KIT (2026-12-18, the Deck: "it's all too flat and ugly. even
	# simple public domain or stock textures might help"): brick, plaster,
	# boards, asphalt… laid by world triplanar on the parts their names choose
	# (resources/vn/surface_kit.json); nothing where no picture is installed
	SurfaceKitScript.apply(_location_instance)
	# PER-PRESET LIGHTS (2026-10-08), the markers' convention carried to
	# lights: a Light3D named `<name>__<preset_id>` belongs to that preset's
	# AREA of a shared set and is dropped, before it enters the tree (so the
	# mood stack never collects it), for every other preset. The cabin's
	# porch has a morning sun; the room inside must not.
	# (2026-10-11) a preset may name the style pack its locale starts on,
	# overriding the scene's `default_style_pack` for that preset: the
	# cabin's kitchen_clean (dawn_diner lighting) re-aims the key, tints
	# the directionals and writes a dusk ambient + sky over whatever the
	# preset's env set, so the day twin names raw_observation (lighting
	# scene_default) and keeps its own light. Set before add_child so
	# PostProcess._ready reads it.
	if spec.has("style_pack"):
		var pp: Node = _location_instance.get_node_or_null("PostProcess")
		if pp != null:
			pp.set("default_style_pack", String(spec["style_pack"]))
	_apply_preset_env(_location_instance, spec)
	# CRITICAL: suppress interactive nodes BEFORE adding to tree.
	# Once added, every script in the locale's _ready cascade caches
	# references to the Player / HUD / etc — and the queue_free that
	# follows turns those caches into "previously freed" errors every
	# frame, eventually freezing the engine. Detaching pre-attach
	# means the doomed children's _ready never fires.
	if spec.get("suppress_input", false):
		_suppress_interactive_nodes(_location_instance)
	_anchor.add_child(_location_instance)
	_collect_flames(_location_instance)
	# (2026-10-23) MM_NO_POST=1 hides the locale's PostProcess stack — an
	# A/B for the sky and lighting under the paint (PresetShot, PerfProbe).
	if OS.get_environment("MM_NO_POST") == "1":
		var pp_dbg: Node = _location_instance.get_node_or_null("PostProcess")
		if pp_dbg is CanvasLayer:
			(pp_dbg as CanvasLayer).visible = false
	# Position our SubViewport's own Camera3D + make it the current
	# camera for the World3D. The location's own Camera3D node (if
	# any) is overridden because make_current() pushes onto the
	# camera stack.
	_camera.position = spec.get("camera_origin", Vector3.ZERO)
	_camera.rotation = spec.get("camera_rotation", Vector3.ZERO)
	if spec.has("fov"):
		_camera.fov = float(spec["fov"])
	# (2026-10-27) the lens sees 200 m (Background3D.tscn) — rooms and streets
	# need no more, and the depth buffer is finer for it. An open landscape
	# names its own: vol 3's Utah mesas stand 500-900 m out and never drew.
	_camera.far = float(spec.get("far", 200.0))
	_camera.make_current()
	_start_camera_track(spec)
	_loaded_preset = preset_id
	_fit_native_deferred()       # the view's `wide` rule sizes the viewport
	_hide_missing_notice()
	# Re-apply any user-stamped MoodCycler overrides for this preset.
	# Deferred a frame so the locale's PostProcess _ready has run and
	# index properties / apply methods are ready to be called.
	if Engine.has_singleton("VnDebugState") or get_node_or_null("/root/VnDebugState") != null:
		call_deferred("_reapply_locale_state")
	call_deferred("_tell_mood_painted")    # after the locale's PostProcess _ready
	return true


# ── PAINTED ROOMS (2026-12-25) ──────────────────────────────────────────
# A locale whose shots Andy has painted (resources/stages/painted_rooms.json,
# and the pictures made on this machine by tools/splat/lay_room.py) shows the
# paintings, each from the spot it was painted from. A shot that has none, or a
# machine without the pictures, plays the built set as before.
const PaintedRoomsScript := preload("res://scripts/vn/PaintedRooms.gd")
const PAINTED_TRIP := 0.15                # how much of the trip lies over a painting
var _painted_rooms: Node3D = null


func _close_painted() -> void:
	if _painted_rooms != null and is_instance_valid(_painted_rooms):
		show_painted(null)
		_painted_rooms.queue_free()
	_painted_rooms = null


func _open_painted(preset_id: String) -> void:
	_close_painted()
	var rule: Dictionary = PaintedRoomsScript.of(preset_id)
	if rule.is_empty():
		return
	_painted_rooms = PaintedRoomsScript.new()
	_painted_rooms.name = "PaintedRooms"
	_anchor.add_child(_painted_rooms)
	_painted_rooms.call("open", rule, _camera)
	restore_preset_vantage()


## The director cut to this marker: a painted one brings its painting up and
## puts the built set away, any other brings the set back.
func show_painted(marker: Node3D) -> bool:
	var on := false
	if _painted_rooms != null and is_instance_valid(_painted_rooms):
		on = bool(_painted_rooms.call("cut_to", marker))
	if _location_instance != null and is_instance_valid(_location_instance):
		if _location_instance is Node3D:
			(_location_instance as Node3D).visible = not on
		var pp: Node = _location_instance.get_node_or_null("PostProcess")
		if pp is CanvasLayer:
			(pp as CanvasLayer).visible = not on and OS.get_environment("MM_NO_POST") != "1"
	var wash: Node = get_node_or_null("SubViewport/PaintedPass")
	if wash is CanvasLayer:
		(wash as CanvasLayer).visible = not on
	var trip: Node = get_node_or_null("/root/TripSync")
	if trip != null:
		trip.set("picture_scale", PAINTED_TRIP if on else 1.0)
	return on


func _exit_tree() -> void:
	var trip: Node = get_node_or_null("/root/TripSync")
	if trip != null:
		trip.set("picture_scale", 1.0)


func painted_marker(marker_name: String) -> Node3D:
	if _painted_rooms == null or not is_instance_valid(_painted_rooms):
		return null
	return _painted_rooms.call("marker", marker_name) as Node3D


# PER-PRESET ENVIRONMENT (2026-10-09): one set, two times of day. A preset
# may carry "env": {sky_top, sky_horizon, ground_horizon, ground_bottom,
# ambient_color, ambient_energy, fog_color} — applied to a COPY of the
# set's Environment and its ProceduralSkyMaterial, so Faust's studio is
# 4 am through the bedroom preset and a painting morning through the day
# preset without a second scene (moods are a post-process look and never
# touched the sky: the morning window showed the night).
func _apply_preset_env(root: Node, spec: Dictionary) -> void:
	# (2026-10-23, pass 158) Runs for EVERY preset now, env or not: 64
	# locale scenes draw their background as a flat colour (background_mode
	# 1), and a flat colour behind an exterior goes through the post stack
	# as a banded grey WALL (the ballfield's dugout, the lake house). The
	# flat colour becomes a gradient sky of its own tone, and a preset's sky
	# keys — which only ever applied where the scene already carried a
	# ProceduralSkyMaterial — apply on top of it.
	var ov: Dictionary = {}
	if spec.has("env"):
		ov = spec["env"]
	var found: Array[Node] = root.find_children("*", "WorldEnvironment", true, false)
	if found.is_empty():
		return
	var we: WorldEnvironment = found[0] as WorldEnvironment
	if we == null or we.environment == null:
		return
	var env: Environment = we.environment.duplicate() as Environment
	var mat: ProceduralSkyMaterial = null
	if env.sky != null and env.sky.sky_material is ProceduralSkyMaterial:
		mat = (env.sky.sky_material as ProceduralSkyMaterial).duplicate() as ProceduralSkyMaterial
	elif env.background_mode == Environment.BG_COLOR:
		var c: Color = env.background_color
		mat = ProceduralSkyMaterial.new()
		mat.sky_horizon_color = c
		mat.sky_top_color = Color(c.r * 0.62, c.g * 0.74, minf(1.0, c.b * 0.96), 1.0)
		mat.ground_horizon_color = c.darkened(0.35)
		mat.ground_bottom_color = c.darkened(0.70)
		mat.sun_angle_max = 0.0
		env.background_mode = Environment.BG_SKY
	if mat != null:
		if ov.has("sky_top"):
			mat.sky_top_color = ov["sky_top"]
		if ov.has("sky_horizon"):
			mat.sky_horizon_color = ov["sky_horizon"]
		if ov.has("ground_horizon"):
			mat.ground_horizon_color = ov["ground_horizon"]
		if ov.has("ground_bottom"):
			mat.ground_bottom_color = ov["ground_bottom"]
		var sky: Sky = Sky.new()
		if env.sky != null:
			sky = env.sky.duplicate() as Sky
		sky.sky_material = mat
		env.sky = sky
	if ov.has("ambient_color"):
		env.ambient_light_color = ov["ambient_color"]
	if ov.has("ambient_energy"):
		env.ambient_light_energy = float(ov["ambient_energy"])
	if ov.has("fog_color"):
		env.fog_light_color = ov["fog_color"]
	if ov.has("fog_density"):
		env.fog_density = float(ov["fog_density"])
	# (2026-10-23, pass 158) THE SKY WAS THE FOG. Every locale env has fog
	# on, and Godot's fog_sky_affect defaults to 1.0: the sky is painted
	# entirely in the fog colour, so no authored sky_top / sky_horizon ever
	# showed — a red test sky lit the ground red and still drew grey-blue.
	# 0.35 keeps the haze and lets the sky through; "fog_sky" overrides. A
	# scene that set its own value below that (the asylum's 0.0) keeps it.
	if ov.has("fog_sky"):
		env.fog_sky_affect = float(ov["fog_sky"])
	else:
		env.fog_sky_affect = minf(env.fog_sky_affect, 0.35)
	we.environment = env


func _strip_other_preset_lights(root: Node, preset_id: String) -> void:
	# (2026-10-17) Meshes too, and a name may list several presets: a prop
	# that belongs to some views of a set and not others is named
	# `<Name>__<preset>[__<preset>…]` in its builder — vol 2's clock radio
	# is `Clock_Radio__ranch_bedroom_night__ranch_bedroom_lamp`, because in
	# "the room" (ranch_bedroom_day) it is gone: "where my clock radio used
	# to sit". Runs before the set enters the tree, so StaticMerge never
	# folds a stripped mesh into a batch.
	# (2026-10-19) and writing: the Star's charcoal verses on Joanna's wall
	# are not there yet in the Hermit (Verse_Star_*__<preset>…)
	# (2026-10-27) and any tagged node: a hero prop that stands in for such a
	# part (HP_Peugeot__…), and a GROUP — the builder parents a whole car
	# under an empty named `PeugeotCar__kwik_stop_peugeot__kwik_stop_hood…`
	# (tags on every part overran Blender's 63-character names). Markers are
	# skipped: their `__<preset>` names an override, not an owner. Deepest
	# first, so no node is freed under a parent already gone.
	var doomed: Array[Node] = []
	for n: Node in root.find_children("*__*", "Node3D", true, false):
		if n is Marker3D:
			continue
		# only suffixes that NAME a preset mark a node (a fixture's own
		# `Prac_PorchScreen_W__2` is a numbered copy, not an area)
		var owners: Array[String] = []
		for part: String in String(n.name).split("__").slice(1):
			if CAMERA_PRESETS.has(part):
				owners.append(part)
			elif VIEW_GROUPS.has(part):
				# (pass 374) a group tag: every view it stands for
				var members: Array = VIEW_GROUPS[part]
				for gv: Variant in members:
					owners.append(String(gv))
		if owners.is_empty() or preset_id in owners:
			continue
		doomed.append(n)
	doomed.sort_custom(func(x: Node, y: Node) -> bool: return _depth(x) > _depth(y))
	for n: Node in doomed:
		if is_instance_valid(n) and n.get_parent() != null:
			n.get_parent().remove_child(n)
			n.free()


## (2026-10-27) A preset's `strip`: node-name prefixes that leave the set for
## that preset — another era's view of the same place without another year's
## things (vol 3's 2003 night stop at the station vol 6 dresses for 2026: the
## van, the cars, the badge). Deepest first, like the tagged strip.
func _strip_prefixes(root: Node, prefixes_v: Variant) -> void:
	if typeof(prefixes_v) != TYPE_ARRAY or (prefixes_v as Array).is_empty():
		return
	var prefixes: Array = prefixes_v
	var doomed: Array[Node] = []
	for n: Node in root.find_children("*", "Node3D", true, false):
		if n is Marker3D:
			continue            # lights may go too: another year's sun
		var nm: String = String(n.name)
		for pv: Variant in prefixes:
			if nm.begins_with(String(pv)):
				doomed.append(n)
				break
	doomed.sort_custom(func(x: Node, y: Node) -> bool: return _depth(x) > _depth(y))
	for n: Node in doomed:
		if is_instance_valid(n) and n.get_parent() != null:
			n.get_parent().remove_child(n)
			n.free()


## (2026-12-18) A preset may RECOLOUR parts of a set built for another hour:
## "recolor": {"<name prefix>": Color multiplier}. The grunion beach was built
## for its night (sand a 0.34 grey, the sea near black); its DAY preset (the
## beach cleanup, "It all started earlier in the day") lifts them to sand and
## Pacific blue. The builders' colours are vertex colours, so the multiplier
## goes on a copy of the part's material (albedo × it; one copy per source
## material and colour), before the glass, hero-art and surface passes.
func _recolor_prefixes(root: Node, rc_v: Variant) -> void:
	if typeof(rc_v) != TYPE_DICTIONARY or (rc_v as Dictionary).is_empty():
		return
	var rc: Dictionary = rc_v
	var made: Dictionary = {}
	var hits: int = 0
	for n: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi == null or mi.mesh == null:
			continue
		var nm: String = String(mi.name)
		for pv: Variant in rc.keys():
			if not nm.begins_with(String(pv)):
				continue
			var mul: Color = rc[pv]
			for si in mi.mesh.get_surface_count():
				var src: StandardMaterial3D = mi.get_active_material(si) as StandardMaterial3D
				if src == null:
					continue
				var key: String = "%d|%s" % [src.get_instance_id(), str(mul)]
				var m: StandardMaterial3D = made.get(key, null) as StandardMaterial3D
				if m == null:
					m = src.duplicate() as StandardMaterial3D
					m.albedo_color = Color(src.albedo_color.r * mul.r, src.albedo_color.g * mul.g,
						src.albedo_color.b * mul.b, src.albedo_color.a)
					made[key] = m
				mi.set_surface_override_material(si, m)
				hits += 1
			break
	print("[Background3D] recolour: %d surface(s) over %d prefix(es)" % [hits, rc.size()])


static func _depth(n: Node) -> int:
	var d: int = 0
	var p: Node = n.get_parent()
	while p != null:
		d += 1
		p = p.get_parent()
	return d


## The locale's mood stack quiets its signal artifacts under the paint
## (MoodCycler.set_painted); the tenor stays.
func _tell_mood_painted() -> void:
	var mc: Node = get_locale_mood_cycler()
	if mc != null and mc.has_method("set_painted"):
		mc.call("set_painted", _painted_mat != null and _paint_amount > 0.0)


## The paper travels with the picture: the view's yaw and pitch as a UV
## shift for the painter's noise (a pan slides the room; the blotches
## and tooth slide with it).
func _push_noise_shift() -> void:
	if _painted_mat == null or _camera == null:
		return
	var fov_v: float = deg_to_rad(_camera.fov)
	var aspect: float = float(BG_W) / float(BG_H)
	if _viewport != null and _viewport.size.y > 0:
		aspect = float(_viewport.size.x) / float(_viewport.size.y)
	var fov_h: float = 2.0 * atan(tan(fov_v * 0.5) * aspect)
	var shift := Vector2(_camera.rotation.y / fov_h, _camera.rotation.x / fov_v)
	if shift.distance_to(_noise_shift) > 1e-5:
		_noise_shift = shift
		_painted_mat.set_shader_parameter("noise_shift", shift)


func _reapply_locale_state() -> void:
	var state := get_node_or_null("/root/VnDebugState")
	if state == null:
		return
	var mc: Node = get_locale_mood_cycler()
	if mc == null:
		return
	state.apply_locale_state(_loaded_preset, mc)


func get_viewport_texture() -> Texture2D:
	return _viewport.get_texture()


# Move the SubViewport's camera live without going through a full
# load_location preset. Used by TarotGauntletGame to dial in
# per-board-space vantages in the gauntlet's FP view — the locale
# was loaded once via load_location("diner_interior"), then this
# method gets called per space change without re-instantiating
# anything.
# A host that loads a set before this node enters the tree (the gauntlet
# builds its board inside its own _ready) gets the @onready nodes now.
func _ensure_nodes() -> void:
	if _viewport == null:
		_viewport = get_node_or_null("SubViewport") as SubViewport
	if _anchor == null:
		_anchor = get_node_or_null("SubViewport/LocationAnchor") as Node3D
	if _camera == null:
		_camera = get_node_or_null("SubViewport/Camera3D") as Camera3D


func set_camera_vantage(origin: Vector3, rotation: Vector3, fov: float) -> void:
	_ensure_nodes()
	if _camera == null or not is_instance_valid(_camera):
		return
	_stop_camera_track()
	_camera.position = origin
	_camera.rotation = rotation
	_camera.fov = fov
	_camera.make_current()


# ── Camera motion · the action-stage capability ──────────────────
# A preset may carry "camera_track": {"to": Vector3, "secs": float,
# "rot_to": Vector3 (optional), "loop": "pingpong"|"once"}. The
# SubViewport camera glides from camera_origin to `to` — a dolly /
# drive-by / chase feel for scenes where the frame itself should
# move (the Highway 9 action stage is the first customer). Manual
# vantage overrides (set_camera_vantage / VnDirector cuts) stop the
# track; restore_preset_vantage restarts it.

var _track_tween: Tween = null


func _stop_camera_track() -> void:
	if _track_tween != null and _track_tween.is_valid():
		_track_tween.kill()
	_track_tween = null


func _start_camera_track(spec: Dictionary) -> void:
	_stop_camera_track()
	if not spec.has("camera_track"):
		return
	var track: Dictionary = spec["camera_track"]
	var to_pos: Vector3 = track.get("to", _camera.position)
	var secs: float = float(track.get("secs", 12.0))
	var loop_mode: String = String(track.get("loop", "pingpong"))
	var from_pos: Vector3 = spec.get("camera_origin", _camera.position)
	var from_rot: Vector3 = spec.get("camera_rotation", _camera.rotation)
	_track_tween = create_tween()
	_track_tween.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_track_tween.tween_property(_camera, "position", to_pos, secs)
	if track.has("rot_to"):
		_track_tween.parallel().tween_property(
				_camera, "rotation", track.get("rot_to", from_rot), secs)
	if loop_mode == "pingpong":
		_track_tween.tween_property(_camera, "position", from_pos, secs)
		if track.has("rot_to"):
			_track_tween.parallel().tween_property(_camera, "rotation", from_rot, secs)
		_track_tween.set_loops()
	elif loop_mode == "loop":
		_track_tween.tween_callback(func() -> void:
			_camera.position = from_pos
			_camera.rotation = from_rot)
		_track_tween.set_loops()


# ── VnDirector hooks ─────────────────────────────────────────────
# The VN's shot system (lore/_VN_DIRECTION_PLAYBOOK.md): locale
# scenes carry Marker3D nodes named shot_<type>_<id> in group
# "vn_shot"; VnDirector cuts the SubViewport camera between them.

func get_camera() -> Camera3D:
	_ensure_nodes()
	return _camera


func has_locale_loaded() -> bool:
	if _pending_preset != "":
		return false   # a queued load hasn't landed — director must wait
	return _location_instance != null and is_instance_valid(_location_instance)


func find_shot_marker(marker_name: String) -> Node3D:
	if not has_locale_loaded():
		return null
	var painted: Node3D = painted_marker(marker_name)
	if painted != null:
		return painted
	# PER-PRESET MARKERS (2026-09-12). One .tscn serves several
	# presets in different AREAS of the same geometry — salty_tome_
	# interior.tscn is the shop, the kitchenette and the alley; the
	# diner is the counter and the formal room. A marker named
	# `<name>__<preset_id>` belongs to that preset's area and wins
	# while that preset is loaded; the plain name is the fallback.
	# Before this, an alley scene's `[shot:closeup person]` cut to
	# the pair authored at the shop counter — 70 such cuts across
	# 21 chapters.
	if _loaded_preset != "":
		var local: Node3D = _location_instance.find_child(
			marker_name + "__" + _loaded_preset, true, false) as Node3D
		if local != null:
			return local
	return _location_instance.find_child(marker_name, true, false) as Node3D


## An ESTABLISHING marker for the loaded preset (2026-11-10). A preset that
## overrides the generic pair (`shot_closeup_person__<preset>`) lives in a
## second area of the geometry — the shop's back office, the bakery's back
## kitchen — and the PLAIN shot_establish_b / _c stand in the first. The
## office's `[shot:establish]` rotated through the shop's establish_c:
## "The back office was the back office. Devon's old desk against the wall"
## played on the shop floor. Such a preset takes its own (`…__<preset>`)
## establishing markers or none (the caller falls back to the preset's vantage).
func find_establish_marker(marker_name: String) -> Node3D:
	if not has_locale_loaded():
		return null
	var painted: Node3D = painted_marker(marker_name)
	if painted != null:
		return painted
	if _loaded_preset != "":
		var local: Node3D = _location_instance.find_child(
			marker_name + "__" + _loaded_preset, true, false) as Node3D
		if local != null:
			return local
		if _location_instance.find_child("shot_closeup_person__" + _loaded_preset, true, false) != null:
			return null
	return _location_instance.find_child(marker_name, true, false) as Node3D


# THE SPEAKER'S OWN FACE FRAME (2026-10-27). A generic `[shot:closeup
# person]` on a line someone SAYS cuts to that speaker's named closeup
# when this room has one in the SAME AREA as the loaded preset: the
# `__<preset>` override, or the plain marker when this preset also uses
# the plain generic pair (a preset that overrides its pair lives in a
# second area of the geometry — the cabin's porch, the Tome's alley —
# and the plain named frames stand in the first). Null → the caller
# keeps the generic frame. 497 of the 1,067 generic face cues across
# the game sit on a line whose speaker already has a frame in the room.
func find_cast_closeup(char_id: String) -> Node3D:
	if not has_locale_loaded() or char_id == "":
		return null
	var base_name: String = "shot_closeup_" + char_id
	if _loaded_preset != "":
		var local: Node3D = _location_instance.find_child(
			base_name + "__" + _loaded_preset, true, false) as Node3D
		if local != null:
			return local
		var pair_local: Node3D = _location_instance.find_child(
			"shot_closeup_person__" + _loaded_preset, true, false) as Node3D
		if pair_local != null:
			return null
	return _location_instance.find_child(base_name, true, false) as Node3D


# Every authored vn_shot marker in the CURRENT locale whose name
# starts with shot_<type>_ — the pool a missing-marker cue can
# borrow from (see VnDirector's substitute path). Sorted so the
# choice is deterministic across runs.
func shot_markers_of_type(shot_type: String) -> Array:
	var out: Array = []
	if not has_locale_loaded():
		return out
	var want := "shot_%s_" % shot_type
	# The pool honours per-preset markers the same way find_shot_marker
	# does: a marker suffixed for ANOTHER preset is not in this room's
	# pool, and a marker suffixed for THIS preset replaces its plain
	# namesake.
	var by_base: Dictionary = {}
	for n in _location_instance.find_children("*", "Marker3D", true, false):
		var nm: String = String(n.name)
		if not nm.begins_with(want):
			continue
		var cut: int = nm.find("__")
		var base: String = nm if cut < 0 else nm.substr(0, cut)
		var suffix: String = "" if cut < 0 else nm.substr(cut + 2)
		if suffix != "" and suffix != _loaded_preset:
			continue
		if suffix != "" or not by_base.has(base):
			by_base[base] = n
	for k in by_base:
		out.append(by_base[k])
	out.sort_custom(func(a: Node, b: Node) -> bool:
		return String(a.name) < String(b.name))
	return out


# ── VN cast staging ──────────────────────────────────────────────
# [stage:<char> <spot>] places a character's hero GLB at the locale
# Marker3D named cast_<spot>; [stage:<char> off] removes them. The
# hero models are STATIC standing meshes — blocking for wide shots;
# faces stay on the 2D portrait layer (CharLayer). Missing GLB or
# missing spot marker = silent no-op (fallback discipline).
const CAST_GLB_ROOT := "res://assets/3d/characters/heroes/"
const CAST_KEY_TO_GLB := {
	"john": "john_frank.glb",       "john_frank": "john_frank.glb",
	"frasier": "frasier_temple.glb","frasier_temple": "frasier_temple.glb",
	"elicia": "elicia_temple.glb",  "elicia_temple": "elicia_temple.glb",
	"dante": "dante_dambrosio.glb", "dante_dambrosio": "dante_dambrosio.glb",
	"nicola": "nicola.glb",
	"alberto": "alberto.glb",
	"antonio": "antonio.glb",
	# Deck-only asset (not in the repo) — mapping is harmless when
	# the file is absent (stage_character no-ops on a missing GLB).
	"sam": "sam_miller.glb", "sam_miller": "sam_miller.glb",
}
# Asset-alignment table (audited 2026-07-11, corrected same day).
# ALL hero GLBs import UPRIGHT: five carry a node-level +90° X
# rotation over Z-up mesh data (verified against Portrait3D's live
# AABB logs — the raw mesh-space accessors lie about orientation),
# the other two are plain Y-up. Origin is body-center. "feet" =
# distance origin→soles; "scale" normalizes short exports to human
# height (dante's model is 1.08 m tall raw); "yaw" is a per-model
# facing nudge (radians) for exports whose front axis disagrees —
# dial in from playtest reports.
const CAST_MODEL_ALIGN := {
	"john_frank.glb":      {"feet": 0.96, "scale": 1.0, "yaw": 0.0},
	"frasier_temple.glb":  {"feet": 0.95, "scale": 1.0, "yaw": 0.0},
	"alberto.glb":         {"feet": 0.85, "scale": 1.0, "yaw": 0.0},
	"antonio.glb":         {"feet": 0.95, "scale": 1.0, "yaw": 0.0},
	"dante_dambrosio.glb": {"feet": 0.54, "scale": 1.6, "yaw": 0.0},
	"elicia_temple.glb":   {"feet": 0.95, "scale": 1.0, "yaw": 0.0},
	"nicola.glb":          {"feet": 0.95, "scale": 1.0, "yaw": 0.0},
	"sam_miller.glb":      {"feet": 0.95, "scale": 1.0, "yaw": 0.0},
}

var _staged_cast: Dictionary = {}   # char key -> {node, spawned}

# 2026-07-12 user direction: "remove characters from scenes for now,
# they don't look right — feature the setting and the props." The
# [stage:] grammar stays parsed (scene tags keep their blocking
# intent on record) but staging is a silent no-op until the
# character models earn their place. Flip to re-enable.
const CAST_ENABLED := false


func stage_character(char_id: String, spot: String) -> bool:
	# (2026-12-25) [stage:prop card] / [stage:prop -card]: a thing of a painted
	# room that comes and goes with the story; a built set has none to move
	if char_id == "prop":
		if _painted_rooms != null and is_instance_valid(_painted_rooms):
			_painted_rooms.call("bring", spot.trim_prefix("-"), not spot.begins_with("-"))
		return true
	if not CAST_ENABLED:
		return false
	if not has_locale_loaded():
		return false
	var key := char_id.to_lower()
	if spot == "off":
		if not _staged_cast.has(key):
			return false
		var rec: Dictionary = _staged_cast[key]
		var old: Variant = rec.get("node")
		if old is Node3D and is_instance_valid(old):
			if bool(rec.get("spawned", false)):
				(old as Node3D).queue_free()
			else:
				(old as Node3D).visible = false
		_staged_cast.erase(key)
		return true
	var marker := _location_instance.find_child("cast_" + spot, true, false) as Node3D
	if marker == null:
		push_warning("[Background3D] cast spot missing: cast_%s" % spot)
		return false
	var glb_file: String = String(CAST_KEY_TO_GLB.get(key, key + ".glb"))
	var node: Node3D = null
	var spawned := false
	if _staged_cast.has(key):
		var rec: Dictionary = _staged_cast[key]
		var cand: Variant = rec.get("node")
		if cand is Node3D and is_instance_valid(cand):
			node = cand
			spawned = bool(rec.get("spawned", false))
	if node == null:
		# Prefer the locale's own hidden Hero<FirstName> stand-in so
		# we don't double-load a GLB the scene already instanced.
		var hero_name := "Hero" + key.get_slice("_", 0).capitalize()
		node = _location_instance.find_child(hero_name, true, false) as Node3D
	if node == null:
		var path := CAST_GLB_ROOT + glb_file
		if not (ResourceLoader.exists(path) or FileAccess.file_exists(path)):   # an export has only the import
			push_warning("[Background3D] cast model missing: %s" % path)
			return false
		var ps := load(path) as PackedScene
		if ps == null:
			return false
		node = ps.instantiate() as Node3D
		if node == null:
			return false
		_location_instance.add_child(node)
		spawned = true
	_staged_cast[key] = {"node": node, "spawned": spawned}
	var align: Dictionary = CAST_MODEL_ALIGN.get(glb_file, {"feet": 0.95, "scale": 1.0, "yaw": 0.0})
	var s := float(align.get("scale", 1.0))
	node.visible = true
	node.global_rotation = Vector3(0.0, marker.global_rotation.y + float(align.get("yaw", 0.0)), 0.0)
	node.scale = Vector3(s, s, s)
	node.global_position = marker.global_position + Vector3(0, float(align.get("feet", 0.95)) * s, 0)
	return true


# The loaded preset's authored vantage — VnDirector derives its
# marker-free punch-in shots from this (never from the live camera,
# so repeated shots can't compound).
func get_preset_vantage() -> Dictionary:
	if _loaded_preset == "" or not CAMERA_PRESETS.has(_loaded_preset):
		return {}
	var spec: Dictionary = CAMERA_PRESETS[_loaded_preset]
	return {
		"origin": spec.get("camera_origin", Vector3.ZERO),
		"rotation": spec.get("camera_rotation", Vector3.ZERO),
		"fov": float(spec.get("fov", 60.0)),
	}


# Re-apply the loaded preset's authored vantage — the "establish"
# fallback and the director's release() restore.
# The loaded preset's own wide, as a world transform and fov — so the
# director can MOVE back to it when it is near the frame on screen
# (2026-11-05). A preset with a camera_track keeps the hard restore.
func preset_vantage_transform() -> Transform3D:
	if _loaded_preset == "" or not CAMERA_PRESETS.has(_loaded_preset) or _camera == null:
		return Transform3D.IDENTITY
	var spec: Dictionary = CAMERA_PRESETS[_loaded_preset]
	var local := Transform3D(Basis.from_euler(spec.get("camera_rotation", Vector3.ZERO)),
		spec.get("camera_origin", Vector3.ZERO))
	var parent := _camera.get_parent() as Node3D
	return parent.global_transform * local if parent != null else local


func preset_vantage_fov() -> float:
	if _loaded_preset == "" or not CAMERA_PRESETS.has(_loaded_preset):
		return 60.0
	return float((CAMERA_PRESETS[_loaded_preset] as Dictionary).get("fov", 60.0))


func preset_has_track() -> bool:
	if _loaded_preset == "" or not CAMERA_PRESETS.has(_loaded_preset):
		return false
	return (CAMERA_PRESETS[_loaded_preset] as Dictionary).has("camera_track")


func restore_preset_vantage() -> void:
	if _loaded_preset == "" or not CAMERA_PRESETS.has(_loaded_preset):
		return
	if _painted_rooms != null and is_instance_valid(_painted_rooms):
		var m: Node3D = _painted_rooms.call("first") as Node3D
		if m != null:
			set_camera_vantage(m.position, m.rotation, float(m.get_meta("fov")))
			show_painted(m)
			return
	var spec: Dictionary = CAMERA_PRESETS[_loaded_preset]
	set_camera_vantage(
		spec.get("camera_origin", Vector3.ZERO),
		spec.get("camera_rotation", Vector3.ZERO),
		float(spec.get("fov", 60.0)))
	_start_camera_track(spec)


# ── Internal ─────────────────────────────────────────────────────
func _suppress_interactive_nodes(root: Node) -> void:
	# Only KILL the Player CharacterBody3D (it'd compete for input
	# and move during VN dialogue). KEEP the locale's CanvasLayers
	# in the tree, but pre-hide the debug-flavoured ones so they
	# don't pop up uninvited every VN scene:
	# - PostProcess: stays VISIBLE. The bg-3D needs the same shader
	#   treatment the walkable locale gets (palette dither, ASCII,
	#   neon, etc).
	# - HUD: stays in the tree but starts HIDDEN. Contains
	#   DebugHUD label + DebugMenu — opt-in via F4 (HUD goes from
	#   hidden → visible on the next F4 sweep when hud_visible
	#   flips back to true). Default-off honours the user's
	#   "clean VN scenes" expectation.
	# Called BEFORE the locale instance is added to the SceneTree so
	# the removed Player's script never _ready()s and no sibling
	# script caches a reference to it that'd dangle when freed.
	var to_remove: Array[Node] = []
	for n: Node in _walk_tree(root):
		if n is CharacterBody3D and n.is_in_group("player"):
			to_remove.append(n)
		elif n is CanvasLayer:
			# Hide every debug-flavoured CanvasLayer by default in VN.
			# PostProcess (and any other non-HUD canvas) stays visible.
			var nm: String = n.name
			var is_debug_canvas: bool = (
				"HUD" in nm or "Hud" in nm or
				"Debug" in nm or "Menu" in nm or
				n.is_in_group("ui")
			)
			if is_debug_canvas:
				(n as CanvasLayer).visible = false
	for n in to_remove:
		var parent: Node = n.get_parent()
		if parent != null:
			parent.remove_child(n)
		n.queue_free()


func _walk_tree(node: Node, out: Array[Node] = []) -> Array[Node]:
	out.append(node)
	for child in node.get_children():
		_walk_tree(child, out)
	return out


# ── Public: hand the loaded locale's MoodCycler back to GameEngine
# so it can wire a per-VN-scene debug overlay without re-walking
# the SubViewport tree. Returns null until load_location has run.
# ── The scene's light, for the 3D hero portraits (2026-10-01) ─────────
# The user: portraits should "contrast and work within the scene". The
# strongest light in the loaded locale gives the portrait's key colour,
# the environment's ambient its fill, and the sum of the lights how
# bright the portrait should sit. Re-read at most every 1.5 s, so a
# [mood:] that relights the room reaches the faces too.
var _scene_light: Dictionary = {}
var _scene_light_ms: int = -100000
var _scene_light_preset: String = ""


func get_scene_light() -> Dictionary:
	if _location_instance == null or not is_instance_valid(_location_instance):
		return {}
	if _painted_rooms != null and is_instance_valid(_painted_rooms) and String(_painted_rooms.get("showing")) != "":
		var lit: Dictionary = _painted_rooms.call("light")
		if not lit.is_empty():
			return lit
	var now: int = Time.get_ticks_msec()
	if _scene_light_preset == _loaded_preset and now - _scene_light_ms < 1500:
		return _scene_light
	var key_c := Color(1, 1, 1)
	var best: float = -1.0
	var total: float = 0.0
	var ambient := Color(0.42, 0.40, 0.38)
	for n: Node in _walk_tree(_location_instance):
		if n is Light3D:
			var l: Light3D = n as Light3D
			if not l.visible:
				continue
			var e: float = l.light_energy * (1.0 if l is DirectionalLight3D else 0.5)
			total += e
			if e > best:
				best = e
				key_c = l.light_color
		elif n is WorldEnvironment:
			var we: WorldEnvironment = n as WorldEnvironment
			if we.environment != null:
				ambient = we.environment.ambient_light_color
	_scene_light = {"key": key_c, "ambient": ambient, "level": clampf(total / 2.5, 0.45, 1.5)}
	_scene_light_ms = now
	_scene_light_preset = _loaded_preset
	return _scene_light


func get_locale_mood_cycler() -> Node:
	if _location_instance == null or not is_instance_valid(_location_instance):
		return null
	return _location_instance.get_node_or_null("PostProcess")
