#!/usr/bin/env python3
"""assign_chapter_beds.py — which bed plays in which chapter (2026-09-11).

GameEngine._apply_chapter_music_context() collects every catalog entry
whose `chapters` list names the scene and hands them to
AudioMgr.set_chapter(). When that list comes back EMPTY, AudioMgr falls
through to "the unlocked playlist" — whatever the player has heard —
so the chapter is scored by accident.

234 of 312 scenes had no entry naming them: all of vol6 (107) and vol7
(89) except a dozen, the whole Louisiana arcana run (ch6-ch21), and the
vol1 link hub. They played vol5's four beds wherever they were.

THE RULE, two tiers, and it is the same rule the assigned scenes were
already following:

  1. PLACE. A scene whose backgrounds are mostly one locale gets that
     locale's bed — the Kwik Stop's fluorescents in the Kwik Stop,
     Per's signal bell in Per's shop, the woodstove in the cabin. The
     locale→bed tables below are authored, not learned: a scene visits
     several places and learning from the existing assignments smeared
     Kestrel's wind over the accretion basement.
  2. VOLUME FLOOR. Everything else gets `vol<N>_ambient`, which is what
     that entry has always been for (vol1 = the diner at the
     crossroads, vol6 = Harmony Creek Estates, vol7 = Smolvud).

A place is allowed to cross volumes when it is the SAME PLACE: the
Foxhole is the Foxhole in vol1 and vol6, the cathedral is the cathedral
in vol5 and vol7's interlude.

Only beds with a file on disk are assigned — an entry pointing at
nothing is the failure this whole pass exists to fix.

    python3 godot/tools/audio/assign_chapter_beds.py --dry
    python3 godot/tools/audio/assign_chapter_beds.py

Idempotent: a scene already named by any entry is left alone.
"""
import os as _os, sys as _sys
_sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "../audit"))
import inline_view as IV   # a line can change the room itself: [view:preset] (pass 447)
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
GODOT = os.path.join(ROOT, "godot")
CATALOG = os.path.join(GODOT, "resources", "music_catalog.json")
SCENES = os.path.join(GODOT, "resources", "scenes")

# ── locale → bed, per volume ───────────────────────────────────────
PLACES = {
    1: {
        "missing_link_interior": "vol1_diner_ambient",
        "missing_link_exterior": "vol1_diner_ambient",
        "shuttle_bench": "vol1_diner_ambient",
        "faust_bedroom": "vol1_dream_drone",
        "faust_apartment_day": "vol1_painting",
        "new_orleans_bar": "vol1_club_thump",
        "foxhole_bar": "vol1_club_thump",
        "foxhole_stage": "vol1_club_thump",
        "foxhole_dressing_room": "vol1_club_thump",
        "pharmacy_floor": "vol1_pharmacy",
        "pharmacy_office": "vol1_pharmacy",
        "small_wood_road_night": "vol1_drive_night",
        "bar_exterior_night": "vol1_drive_night",
    },
    2: {
        "briar_falls_rest_stop": "vol2_rest_stop_wind",
        "briar_falls_overlook": "vol2_rest_stop_wind",
        "briar_falls_picnic": "vol2_rest_stop_wind",
        "briar_falls_trail": "vol2_rest_stop_wind",
        "briar_falls_building": "vol2_rest_stop_wind",
        "cliffside_circus": "vol2_seagash_drone",
        "sapo_falls": "vol2_seagash_drone",
        "grunion_beach": "vol2_seagash_drone",
        "grunion_beach_day": "vol2_seagash_drone",   # (view_twin) grunion_beach's bed
        "beach_night": "vol2_seagash_drone",
        "centro_dock": "vol2_seagash_drone",
        "parish_cemetery": "vol2_graveyard_solo",
        "small_wood_cemetery": "vol2_graveyard_solo",
        "small_wood_rec_center": "vol5_venue_ambient",
        "club_sharp": "vol5_venue_ambient",
    },
    5: {
        "cathedral_interior": "vol5_cathedral_drone",
        "diner_interior": "vol5_diner_roomtone",
        "dambrosios_formal": "vol5_diner_roomtone",
        "cafe_olimpico": "vol5_cafe_ambient",
        "montreal_apartment": "vol5_cafe_ambient",
        "new_orleans_bar": "vol5_venue_ambient",
        "new_orleans_room": "vol5_venue_ambient",
        "riverboat_interior": "vol5_venue_ambient",
        "le_roulant_casino": "vol5_venue_ambient",
        "centro_grocery_aisle": "vol5_store_ambient",
        "pharmacy_floor": "vol5_store_ambient",
        "christian_ice_co": "vol5_store_ambient",
        "natalie_apartment": "vol5_domestic_roomtone",
        "natalie_apartment_gale": "vol5_domestic_roomtone",   # (view_twin) natalie_apartment's bed
        "natalie_apartment_cat": "vol5_domestic_roomtone",   # (view_twin) natalie_apartment's bed
        "new_orleans_apartment": "vol5_domestic_roomtone",
        "elicia_apartment": "vol5_domestic_roomtone",
        "roberts_kitchen": "vol5_domestic_roomtone",
        "roberts_kitchen_world": "vol5_domestic_roomtone",   # (view_twin) roberts_kitchen's bed
        "graustark_cottage": "vol5_domestic_roomtone",
        "bungalow_interior": "vol5_domestic_roomtone",
        "hospice_room": "vol5_domestic_roomtone",
        "safehouse_bedroom": "vol5_domestic_roomtone",
        "safehouse_bedroom_night": "vol5_domestic_roomtone",   # (view_twin) safehouse_bedroom's bed
        "graustark_chalk_wall": "vol5_cicadas_dusk",
        "graustark_wreck": "vol5_cicadas_dusk",
        "graustark_ruins": "vol5_cicadas_dusk",
        "graustark_ruins_night": "vol5_cicadas_dusk",   # (view_twin) graustark_ruins's bed
        "riverfront_park": "vol5_cicadas_dusk",
        "chapel_exterior": "vol5_cicadas_dusk",
        "riverfront_exterior": "vol5_cicadas_dusk",
        "new_orleans_office": "vol5_cicadas_dusk",
    },
    6: {
        "kwik_stop_interior": "vol6_kwik_stop_interior",
        "kwik_stop_interior_van": "vol6_kwik_stop_interior",   # (view_twin) kwik_stop_interior's bed
        "kwik_stop_interior_card": "vol6_kwik_stop_interior",   # (view_twin) kwik_stop_interior's bed
        "centro_grocery_aisle": "vol6_kwik_stop_interior",
        "centro_break_room": "vol6_kwik_stop_interior",
        "centro_break_room_book": "vol6_kwik_stop_interior",   # (view_twin) centro_break_room's bed
        "centro_break_room_horchata": "vol6_kwik_stop_interior",   # (view_twin) centro_break_room's bed
        "centro_stockroom": "vol6_kwik_stop_interior",
        "pit_stop_interior": "vol6_kwik_stop_interior",
        "pit_stop_kitchen": "vol6_kwik_stop_interior",
        "pit_stop_kitchen_phone": "vol6_kwik_stop_interior",   # (view_twin) pit_stop_kitchen's bed
        "pit_stop_kitchen_ten": "vol6_kwik_stop_interior",   # (view_twin) pit_stop_kitchen's bed
        "pit_stop_office": "vol6_kwik_stop_interior",
        "pit_stop_back_booth": "vol6_kwik_stop_interior",
        "pit_stop_back_booth_bill": "vol6_kwik_stop_interior",   # (view_twin) pit_stop_back_booth's bed
        "cosmic_comics_interior": "vol6_cosmic_comics_interior",
        "cosmic_comics_back_office": "vol6_cosmic_comics_interior",
        "cosmic_comics_back_office_coda": "vol6_cosmic_comics_interior",   # (view_twin) cosmic_comics_back_office's bed
        "cosmic_comics_back_office_coda_dark": "vol6_cosmic_comics_interior",   # (view_twin) cosmic_comics_back_office_coda's bed
        "bindery": "vol6_cosmic_comics_interior",
        "bindery_lot": "vol6_cosmic_comics_interior",   # (view_twin) bindery's bed
        "bindery_night": "vol6_cosmic_comics_interior",   # (view_twin) bindery's bed
        "nexcorp_gas_go": "vol6_gas_and_go_interior",
        "nexcorp_fueling_station": "vol6_gas_and_go_interior",
        "el_rancho_taqueria": "vol6_el_rancho_interior",
        "el_rancho_drive_thru": "vol6_el_rancho_interior",
        "school_field_evening": "vol6_live_oak_field",
        "gym_weight_room": "vol6_live_oak_field",
        "equipment_shed": "vol6_live_oak_field",
        "caldwell_radio_room_night": "vol6_substation_nine",
        "henderson_garage": "vol6_substation_nine",
        "henderson_garage_closed": "vol6_substation_nine",   # (view_twin) henderson_garage's bed
        "nightmare_cell": "vol6_corporate_hum",
        "meadowlark_circle": "vol6_ambient",
        "meadowlark_circle_night": "vol6_ambient",
        "meadowlark_circle_storm": "vol6_ambient",
        "meadowlark_circle_henderson": "vol6_ambient",
        "meadowlark_circle_henderson_chief": "vol6_ambient",   # (view_twin) meadowlark_circle_henderson's bed
        "meadowlark_circle_henderson_ben": "vol6_ambient",   # (view_twin) meadowlark_circle_henderson's bed
        "miller_kitchen": "vol6_new_auburn_kitchen",
        "miller_back_porch": "vol6_new_auburn_kitchen",
        "miller_office": "vol6_new_auburn_kitchen",
        "miller_office_bianca": "vol6_new_auburn_kitchen",
        "miller_garage": "vol6_new_auburn_kitchen",
        "henderson_kitchen": "vol6_new_auburn_kitchen",
        "henderson_kitchen_tea": "vol6_new_auburn_kitchen",   # (view_twin) henderson_kitchen's bed
        "henderson_kitchen_night": "vol6_new_auburn_kitchen",   # (view_twin) henderson_kitchen's bed
        "henderson_kitchen_night_late": "vol6_new_auburn_kitchen",   # (view_twin) henderson_kitchen_night's bed
        "henderson_porch_front": "vol6_new_auburn_kitchen",
        "henderson_porch_front_late": "vol6_new_auburn_kitchen",   # (view_twin) henderson_porch_front's bed
        "kowalski_kitchen": "vol6_new_auburn_kitchen",
        "kowalski_kitchen_sunday": "vol6_new_auburn_kitchen",   # (view_twin) kowalski_kitchen's bed
        "kowalski_kitchen_stickers": "vol6_new_auburn_kitchen",   # (view_twin) kowalski_kitchen's bed
        "kowalski_kitchen_dinner": "vol6_new_auburn_kitchen",   # (view_twin) kowalski_kitchen_stickers's bed
        "kowalski_kitchen_coffee": "vol6_new_auburn_kitchen",   # (view_twin) kowalski_kitchen's bed
        "kowalski_kitchen_friday": "vol6_new_auburn_kitchen",   # (view_twin) kowalski_kitchen's bed
        "kowalski_kitchen_friday_feet": "vol6_new_auburn_kitchen",   # (view_twin) kowalski_kitchen_friday's bed
        "kowalski_kitchen_morning": "vol6_new_auburn_kitchen",   # (view_twin) kowalski_kitchen's bed
        "kowalski_kitchen_morning_phone": "vol6_new_auburn_kitchen",   # (view_twin) kowalski_kitchen_morning's bed
        "kowalski_kitchen_morning_eggs": "vol6_new_auburn_kitchen",   # (view_twin) kowalski_kitchen_morning_phone's bed
        "kowalski_kitchen_night": "vol6_new_auburn_kitchen",   # ch7 (2026-11-09)
        "kowalski_kitchen_night_coffee": "vol6_new_auburn_kitchen",   # (view_twin) kowalski_kitchen_night's bed
        "kowalski_backyard": "vol6_new_auburn_kitchen",
        "caldwell_kitchen_night": "vol6_new_auburn_kitchen",
        "caldwell_kitchen_dark": "vol6_new_auburn_kitchen",   # (view_twin) caldwell_kitchen_night's bed
        "caldwell_porch_night": "vol6_new_auburn_kitchen",
        "caldwell_porch_night_off": "vol6_new_auburn_kitchen",   # (view_twin) caldwell_porch_night's bed
        "caldwell_porch_night_blanket": "vol6_new_auburn_kitchen",   # (view_twin) caldwell_porch_night's bed
        "caldwell_porch_night_blanket_off": "vol6_new_auburn_kitchen",   # (view_twin) caldwell_porch_night_blanket's bed
        "caldwell_porch_night_car": "vol6_new_auburn_kitchen",   # (view_twin) caldwell_porch_night_blanket's bed
        "bianca_kitchen_morning": "vol6_new_auburn_kitchen",
        "bianca_kitchen_morning_predawn": "vol6_new_auburn_kitchen",   # (view_twin) bianca_kitchen_morning's bed
        "bianca_kitchen_morning_dark": "vol6_new_auburn_kitchen",   # (view_twin) bianca_kitchen_morning's bed
        "ramos_kitchen_morning": "vol6_new_auburn_kitchen",
        "ramos_kitchen_soup": "vol6_new_auburn_kitchen",   # (view_twin) ramos_kitchen_morning's bed
        "ramos_kitchen_eggs": "vol6_new_auburn_kitchen",   # (view_twin) ramos_kitchen_morning's bed
        "grandmother_kitchen_morning": "vol6_new_auburn_kitchen",
        "grandmother_kitchen_sunday": "vol6_new_auburn_kitchen",   # (view_twin) grandmother_kitchen_morning's bed
        "grandmother_kitchen_sunday_plate": "vol6_new_auburn_kitchen",   # (view_twin) grandmother_kitchen_sunday's bed
        "grandmother_kitchen_evening": "vol6_new_auburn_kitchen",   # (view_twin) grandmother_kitchen_morning's bed
        "grandmother_kitchen_night": "vol6_new_auburn_kitchen",   # (view_twin) grandmother_kitchen_evening's bed
        "grandmother_kitchen_evening_caldo": "vol6_new_auburn_kitchen",   # (view_twin) grandmother_kitchen_evening's bed
        "roberts_kitchen": "vol6_new_auburn_kitchen",
        "roberts_kitchen_world": "vol6_new_auburn_kitchen",   # (view_twin) roberts_kitchen's bed
        "sam_bedroom": "vol6_new_auburn_kitchen",
        "sam_bedroom_night": "vol6_new_auburn_kitchen",   # (view_twin) sam_bedroom's bed
        "sam_bedroom_asleep": "vol6_new_auburn_kitchen",   # (view_twin) sam_bedroom's bed
        "sam_bedroom_asleep_lamp": "vol6_new_auburn_kitchen",   # (view_twin) sam_bedroom_asleep's bed
        "maya_bedroom": "vol6_new_auburn_kitchen",
        "maya_bedroom_asleep": "vol6_new_auburn_kitchen",   # (view_twin) maya_bedroom's bed
        "maya_bedroom_supplies": "vol6_new_auburn_kitchen",   # (view_twin) maya_bedroom's bed
        "jesse_bedroom": "vol6_new_auburn_kitchen",
        "diego_bedroom": "vol6_new_auburn_kitchen",
        "graciela_bedroom": "vol6_new_auburn_kitchen",
        "ben_bedroom": "vol6_new_auburn_kitchen",
        "ben_bedroom_dark": "vol6_new_auburn_kitchen",   # (view_twin) ben_bedroom's bed
        "coach_k_bedroom": "vol6_new_auburn_kitchen",
        "safehouse_bedroom": "vol6_new_auburn_kitchen",
        "safehouse_bedroom_night": "vol6_new_auburn_kitchen",   # (view_twin) safehouse_bedroom's bed
        "cypress_motel": "vol6_new_auburn_kitchen",
        "vehicle_cab": "vol6_two_lane",
        "vehicle_cab_miller": "vol6_two_lane",   # (view_twin) vehicle_cab's bed
        "vehicle_cab_miller_worn": "vol6_two_lane",   # (view_twin) vehicle_cab_miller's bed
        "vehicle_cab_side": "vol6_two_lane",
        "vehicle_cab_side_storm": "vol6_two_lane",   # (view_twin) vehicle_cab_side's bed
        "vehicle_cab_rear": "vol6_two_lane",
        "vehicle_cab_altima": "vol6_two_lane",
        "new_auburn_two_lane": "vol6_two_lane",
        "new_auburn_bypass": "vol6_two_lane",
        "new_auburn_cedar_route": "vol6_two_lane",
        "new_auburn_lot": "vol6_two_lane",
        "new_auburn_strip_mall": "vol6_two_lane",
        "louisiana_road": "vol6_two_lane",
        "foxhole_bar": "vol1_club_thump",
        "foxhole_stage": "vol1_club_thump",
        "foxhole_dressing_room": "vol1_club_thump",
        "foxhole_check": "vol1_club_thump",     # (pass 375) ch22's three states of the same room
        "foxhole_show": "vol1_club_thump",
        "foxhole_after": "vol1_club_thump",
    },
    7: {
        "cabin_interior": "vol7_cabin_woodstove",
        "cabin_interior_bed": "vol7_cabin_woodstove",
        "cabin_interior_bed_night": "vol7_cabin_woodstove",   # (view_twin) cabin_interior_bed's bed
        "cabin_road": "vol7_cabin_woodstove",
        "cabin_road_truck": "vol7_cabin_woodstove",
        "cabin_road_truck_hexagon": "vol7_cabin_woodstove",   # (view_twin) cabin_road_truck's bed
        "cabin_road_truck_kai_night": "vol7_cabin_woodstove",   # (view_twin) cabin_road_truck's bed
        "cabin_road_truck_kai": "vol7_cabin_woodstove",   # (view_twin) cabin_road_truck's bed
        "cabin_road_truck_two": "vol7_cabin_woodstove",   # (view_twin) cabin_road_truck's bed
        "cabin_road_truck_wood": "vol7_cabin_woodstove",   # (view_twin) cabin_road_truck's bed
        "cabin_porch": "vol7_cabin_woodstove",   # Tem's porch (2026-10-08: was the Millers' Texas porch)
        "cabin_porch_ch13": "vol7_cabin_woodstove",   # (view_twin) cabin_porch's bed
        "cabin_porch_eight": "vol7_cabin_woodstove",   # (view_twin) cabin_porch's bed
        "lena_apartment": "vol7_apartment_rain",
        "salty_tome_alley": "vol7_painting_room",
        "salty_tome_alley_after": "vol7_painting_room",   # (view_twin) salty_tome_alley's bed
        "salty_tome_alley_eight": "vol7_painting_room",   # (view_twin) salty_tome_alley_after's bed
        "salty_tome_arrive": "vol7_painting_room",      # (pass 378)
        "salty_tome_arrive_bowls": "vol7_painting_room",   # (view_twin) salty_tome_arrive's bed
        "salty_tome_arrive_empty": "vol7_painting_room",   # (view_twin) salty_tome_arrive's bed
        "salty_tome_gather": "vol7_painting_room",      # (passes 373-374) the alley's last morning, by the clock
        "salty_tome_gather_held": "vol7_painting_room",   # (view_twin) salty_tome_gather's bed
        "salty_tome_vigil": "vol7_painting_room",
        "salty_tome_leaving": "vol7_painting_room",
        "salty_tome_thinning": "vol7_painting_room",
        "salty_tome_twelve": "vol7_painting_room",
        "salty_tome_interior": "vol7_shop_signal_bell",
        "salty_tome_interior_aria": "vol7_shop_signal_bell",   # (view_twin) salty_tome_interior's bed
        "salty_tome_interior_aria_tote": "vol7_shop_signal_bell",   # (view_twin) salty_tome_interior_aria's bed
        "salty_tome_interior_coat": "vol7_shop_signal_bell",   # (view_twin) salty_tome_interior's bed
        "salty_tome_kitchenette": "vol7_shop_signal_bell",
        "board_lords_interior": "vol7_shop_signal_bell",
        "hans_bakery_back_kitchen": "vol7_bread_table",
        "kestrel_mountain": "vol7_kestrel_circle",
        "kestrel_mountain_square": "vol7_kestrel_circle",
        "accretion_basement": "vol7_kestrel_circle",
        "accretion_corridor": "vol7_kestrel_circle",
        "cathedral_interior": "vol5_cathedral_drone",
        "missing_link_interior": "vol1_diner_ambient",
        "missing_link_interior_noon": "vol1_diner_ambient",   # ch16 at noon (2026-11-09)
        "missing_link_interior_food": "vol1_diner_ambient",   # ch9's supper, the plate down (pass 581)
    },
}

# Scenes whose TITLE is about a place the backgrounds visit only in
# passing. The dominant-locale rule gets these wrong on purpose.
OVERRIDES = {
    "vol6_ch20_bridge": "vol6_substation_nine",     # "Substation Nine"
    "vol6_ch5_garage": "vol6_substation_nine",      # garage-band catharsis
    "vol6_ch0_prelude": "vol6_ambient",             # "Harmony Creek Estates"
    "vol6_ch2_coda": "vol6_corporate_hum",          # "The Hum, Everywhere"
    "vol6_ch22_foxhole": "vol1_club_thump",         # "The Foxhole"
    "vol7_ch18_pool": "vol7_kestrel_circle",        # the tide pools
    "vol1_title": "vol1_title",
    "vol1_end": "vol1_milestone_choice",
}


# ── THE HUM OUTDOORS (2026-12-18, the sound pass draft 6) ──────────
# PLACES gives a view its chapter MUSIC, and until now its room tone too:
# "a room's hum and a room's music agree". That holds indoors. A porch, a
# yard and a parking lot belong to the house's chapter and not to its air —
# the Caldwell porch hummed like the kitchen behind it ("a window unit two
# rooms over, a refrigerator that cycles"), and Cape Perpetua like a
# Louisiana apartment. HUMS names the views whose TONE is the outdoor one;
# their music stays whatever PLACES says. The tones are
# author_vn_beds.ROOM_TONES (rendered, not catalog tracks).
# rebuild_locale_ambient.py reads this first; locale_ambient_audit.py holds
# resources/audio/locale_ambient.json to it.
HUMS = {
    1: {
        # the Missing Link's apron (draft 8)
        "missing_link_exterior": "vol1_apron_night",
        "shuttle_bench": "vol1_apron_night",
        "shuttle_bench_bus": "vol1_apron_night",
    },
    6: {
        # after dark
        "caldwell_porch_night": "vol6_new_auburn_night",
        "caldwell_porch_night_off": "vol6_new_auburn_night",
        "caldwell_porch_night_blanket": "vol6_new_auburn_night",
        "caldwell_porch_night_blanket_off": "vol6_new_auburn_night",
        "caldwell_porch_night_car": "vol6_new_auburn_night",
        "miller_back_porch": "vol6_new_auburn_night",
        "henderson_porch_front": "vol6_new_auburn_night",
        "henderson_porch_front_late": "vol6_new_auburn_night",   # (view_twin) henderson_porch_front's bed
        "kowalski_front_yard_night": "vol6_new_auburn_night",
        "kowalski_front_yard_dark": "vol6_new_auburn_night",
        "meadowlark_circle_night": "vol6_new_auburn_night",
        "meadowlark_circle_henderson": "vol6_new_auburn_night",       # Thursday at dusk
        "meadowlark_circle_henderson_ben": "vol6_new_auburn_night",
        "meadowlark_circle_henderson_chief": "vol6_new_auburn_night",
        "kwik_stop_lot_night": "vol6_new_auburn_night",
        "kwik_stop_lot_night_gone": "vol6_new_auburn_night",   # (view_twin) kwik_stop_lot_night's bed
        "new_auburn_strip_mall": "vol6_new_auburn_night",             # the Foxhole's lot, night and midnight
        "safehouse_porch": "vol6_new_auburn_night",                   # dusk in ch6 (ch7's hour is not given)
        "safehouse_porch_dusk": "vol6_new_auburn_night",   # (view_twin) safehouse_porch's bed
        # by day
        "miller_back_porch_morning": "vol6_new_auburn_day",
        "kowalski_front_yard": "vol6_new_auburn_day",
        "kowalski_backyard": "vol6_new_auburn_day",
        "pit_stop_back_lot": "vol6_new_auburn_day",
        "bindery_lot": "vol6_new_auburn_day",
        "centro_lot_morning": "vol6_new_auburn_day",
        "centro_lot_morning_gone": "vol6_new_auburn_day",   # (view_twin) centro_lot_morning's bed
        "centro_lot_seven": "vol6_new_auburn_day",   # (view_twin) centro_lot_morning's bed
        "meadowlark_circle_day": "vol6_new_auburn_day",
    },
    7: {
        "cape_perpetua_overlook": "vol7_headland",
        "cape_perpetua_overlook_lifted": "vol7_headland",
        "cape_perpetua_overlook_figure": "vol7_headland",
        "cape_perpetua_trail": "vol7_headland",
        # Tem's cabin from outside: the porch, the clearing, the road (draft 8)
        "cabin_porch": "vol7_cedar_stand",
        "cabin_porch_ch13": "vol7_cedar_stand",
        "cabin_porch_dawn": "vol7_cedar_stand",
        "cabin_porch_day": "vol7_cedar_stand",
        "cabin_porch_day_cedar": "vol7_cedar_stand",
        "cabin_porch_day_kai": "vol7_cedar_stand",
        "cabin_porch_day_per": "vol7_cedar_stand",
        "cabin_porch_day_rail": "vol7_cedar_stand",
        "cabin_porch_day_roy": "vol7_cedar_stand",
        "cabin_porch_eight": "vol7_cedar_stand",
        "cabin_road": "vol7_cedar_stand",
        "cabin_road_dusk": "vol7_cedar_stand",
        "smolvud_jetty": "vol7_shore",
        "main_street": "vol7_smolvud_street",
        "main_street_predawn": "vol7_smolvud_street",   # (view_twin) main_street's bed
        "main_street_early": "vol7_smolvud_street",
        "main_street_late": "vol7_smolvud_street",
    },
}


def hum_src(vol, preset):
    """The outdoor tone a view is held to, as locale_ambient.json spells
    a bed, or "" when the view has none."""
    tid = HUMS.get(vol, {}).get(preset, "")
    return "assets/audio/bgm/%s.wav" % tid if tid else ""


def scenes():
    out = []
    for vol in sorted(os.listdir(SCENES)):
        vd = os.path.join(SCENES, vol)
        if not os.path.isdir(vd):
            continue
        for fn in sorted(os.listdir(vd)):
            if not fn.endswith(".json") or fn == "index.json":
                continue
            j = json.load(open(os.path.join(vd, fn), encoding="utf-8"))
            sid = j.get("id", fn[:-5])
            bgs = [str(nd.get("src") or "") for nd in IV.nodes(j.get("nodes", []))
                   if nd.get("t") == "bg"]
            locs = [b[3:] for b in bgs if b.startswith("3d:")]
            out.append((vol, sid, locs, len(j.get("nodes", []))))
    return out


def main():
    dry = "--dry" in sys.argv
    cat = json.loads(open(CATALOG, encoding="utf-8").read())
    by_id = {e["id"]: e for e in cat}
    named = set()
    for e in cat:
        named |= set(e.get("chapters", []))
        if e.get("chapter_id"):
            named.add(e["chapter_id"])

    def playable(tid):
        e = by_id.get(tid)
        return bool(e) and os.path.exists(os.path.join(GODOT, e.get("src", "")))

    placed, floored, residue = 0, 0, []
    for vol, sid, locs, n in scenes():
        if sid in named or sid.endswith("_stub"):
            continue
        vnum = int(vol[3:]) if vol.startswith("vol") and vol[3:].isdigit() else 0
        table = PLACES.get(vnum, {})
        pick = OVERRIDES.get(sid, "")
        kind = "override"
        if not pick and locs:
            for loc, _c in Counter(locs).most_common():
                if loc in table:
                    pick, kind = table[loc], "place"
                    break
        if not pick:
            pick, kind = "vol%d_ambient" % vnum, "floor"
        if not playable(pick):
            residue.append((vol, sid, n, pick))
            continue
        by_id[pick].setdefault("chapters", []).append(sid)
        named.add(sid)
        if kind == "floor":
            floored += 1
        else:
            placed += 1
        print("%-34s %-28s %s" % (sid, pick, kind))

    for e in cat:
        if "chapters" in e:
            e["chapters"] = sorted(set(e["chapters"]))
    print("\n%d by place · %d on the volume floor · %d unscored"
          % (placed, floored, len(residue)))
    for vol, sid, n, want in residue:
        print("   UNSCORED %-30s %4d node(s) · wanted %s" % (sid, n, want))
    if not dry:
        with open(CATALOG, "w", encoding="utf-8") as f:
            f.write(json.dumps(cat, indent=1, ensure_ascii=False) + "\n")
        print("\nwrote %s" % os.path.relpath(CATALOG, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
