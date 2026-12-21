#!/usr/bin/env python3
"""surface_kit_names_audit.py — the surface kit's vocabulary, pinned (pass 780).

SurfaceKit.gd picks a part's tileable surface from the words of its name
(resources/vn/surface_kit.json). One new word can put grass on every poster
("field", fixed pass 778) or wood on a car (a scene tag after "__" read as a
material, fixed pass 778), and nothing on screen says so: the part is small
or out of frame. This gate classifies a fixed list of real part names, each
with the class it must get ("" = stays bare), exactly as SurfaceKit does,
and fails on any change.

When a pass changes the vocabulary on purpose, it changes the expected class
here in the same commit and says why. Add a row whenever a false friend is
found. Also checks every class named in `order` / `rooms` exists and has its
pictures.

    python3 godot/tools/audit/surface_kit_names_audit.py
"""
import json
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
KIT = os.path.join(ROOT, "resources", "vn", "surface_kit.json")
PICS = os.path.join(ROOT, "assets", "textures", "surface_kit")

# (part name, expected class, optional room root name)
CASES = [
    # the scene tag after "__" is not a material (pass 778)
    ("Old_Buick_Body__cab_tpc", ""),
    ("Coffee_Pot_Body__cab_coffee", ""),
    ("Lantern_Flame__cab_night", ""),
    ("Philip_Fire_Log_0__philip_beach", ""),
    ("Ball__school_field_evening", ""),
    ("Eileen_Chair_Seat__school_field_evening", "wood"),
    ("Galactus_FloorBar_0__cosmic_comics_interior_morning", "wood_floor"),
    # "field" is a poster face / door panel / rug field, not grass
    ("Poster_E_0_Field", ""),
    ("Flyer_W_3_Field", ""),
    ("Wall_W_doorLeaf_bar_0_Field", "wood"),
    ("Family_Rug_Field", "carpet"),
    ("Turf_EZ_N", "grass"),
    ("Graustark_CaneField_0_Cane", "grass"),
    ("Graustark_CaneField_0_Soil", "ground"),
    ("Graustark_CaneField_0_Ditch_E", "ground"),
    # people are never dressed
    ("Graustark_NPC_IceCo_worker_Shoulder_L", ""),
    ("Graustark_NPC_Levee_porch_0_Chest", ""),
    # streets, yards, drives
    ("Back_Lawns", "grass"),
    ("Across_House_0_Driveway", "concrete"),
    ("Culdesac_Bulb", "asphalt"),
    ("Culdesac_Curb_0", "concrete"),
    ("Floor_Slab", "concrete"),
    ("Drive_Gas_apron", "concrete"),
    ("Curb_N_0_Base", "concrete"),
    ("TrackKerb_Stock", "concrete"),
    ("Out_Freeway_Deck", "concrete"),
    ("Out_Freeway_Barrier_0", "concrete"),
    ("Road_Ditch_N", "ground"),
    ("Ditch_E_Floor", "ground"),
    ("Ditch_E_Water_0", ""),
    ("Main_Puddle_0", ""),
    # buildings
    ("Out_Tower_0", "concrete"),
    ("Out_Tower_0_LitWin", ""),
    ("Water_Tower_Tank", ""),
    ("Tap_0_Tower", ""),
    ("Out_Cottage_0", "siding"),
    ("Out_Cottage_0_Roof", "roof"),
    ("Graustark_LeveeCottage_0_Body", "siding"),
    ("Graustark_LeveeCottage_0_Door", "wood"),
    ("Graustark_LeveeCottage_0_Roof_Eaves", "roof"),
    ("House_0_WinFrame_0_B", ""),
    ("Gable_E_Win_Muntin_H", ""),
    ("Win_S_Apron", ""),
    ("RV_LilyPad_0", ""),
    ("Shotgun_Cottage_Wall_N_Ply_0", "siding"),
    # rooms remap a class
    ("Floor", "vinyl", "KwikStop"),
    ("Floor", "wood_floor", "FinnApartment"),
    ("Bar_Top", "wood"),
    ("Bar_Front", "wood"),
    ("Bar_FootRail", "metal"),
    ("Front_Push_Bar_E", ""),
    ("Loft_LED_Bar", ""),
    ("Out_Cottage_0_Gallery", "wood"),
    ("Out_Cottage_0_Shutter_0_Up", "wood"),
    ("Gallery_Wall_W", "plaster"),
    ("Altima_Cab_Headliner", ""),
    ("Cab_Door_Card_L", "", "VehicleCab"),
    ("Kitchen_Cab_Seam_0", "wood"),
    ("Upper_Cab_0", "wood"),
    ("Part_W", "plaster"),
    ("Bedroom_Part_E", "plaster"),
    ("Part_Stick_00", ""),
    ("PartStick_E_00", ""),
    ("Part_Doorframe_E", "wood"),
    ("Kitchen_FRP_N_E", "plaster"),
    ("Strip_Across", "brick"),
    ("Stand_Tree_0", "foliage"),
    ("Stand_Young", "foliage"),
    ("Lot_Tree_4_L", "foliage"),
    ("River_Bank_Starboard", "ground"),
    ("GasGo_Store", "concrete"),
    ("GasStation_Store_Body", "concrete"),
    ("GasStation_Store_Mullion_E0", ""),
    ("BigBox_Island_Tree00_Trunk", "bark"),
    ("Out_Alley", "asphalt"),
    ("Out_Alley_Bin", ""),
    ("Graustark_TrussBridge_Web_00", "metal"),
    ("HwyOffRamp_Rail_N", "metal"),
    ("Harbor_Dock_Float_Main", "wood_floor"),
    ("Aisle0_Shelving_Spine", "metal"),
    ("Out_Tower_B0_Band00", "concrete"),
    ("Out_Block0_Band0", "concrete"),
    ("Tower_Band0", ""),
    ("BigBox_Vestibule_Band_0", ""),
    ("Judgement_TombCap00", "stone"),
    ("Roof_Chimney_Body", "brick"),
    ("Magician_Cath_Office_Roof", "roof"),
    ("Armory_Mass", "brick"),
    ("FenceE_Mesh", "metal"),
    ("Power_Pole_0_Pole", "wood"),
    ("Graustark_PowerPole_Levee_0_Insulator_0", ""),
    ("South_Container_0", "corrugated"),
    ("Cath_Kudzu_0", "foliage"),
    ("BigBox_Island_Tree00_L0", "foliage"),
    ("SFence_Mesh_W", "metal"),
    ("South_RefStack_0", "metal"),
    ("PlantStrip_0", "ground"),
    ("Judgement_Mausoleum_Body", "stone"),
    ("World_FrogShop_Body", "plaster"),
    ("JD_Overpass_Pier_0", "concrete"),
    ("Bridge_Diag_S_b", "metal"),
    ("BigBox_Base_Band", ""),
    ("Wheel_Casino_Body", "stone"),
    ("Justice_Court_Cornice_0", "stone"),
    ("Judgement_TombCross_V_00", "stone"),
    ("Cereal_Box", "cardboard"),
    ("BO_LongBox_00", "cardboard"),
    ("Office_Shelf0_Box0", "cardboard"),
    ("LR_Box_0_Lens_0", ""),
    ("NewsBox_0_body", ""),
    ("BoxFan", ""),
    ("BO_Fireproof_Box", ""),
    ("Wall_Box_Floor", "plaster"),
    ("JD_Oak00_Trunk", "bark"),
    ("House0_PorchOverhang", "roof"),
    ("GasGo_Col_0", "concrete"),
    ("GasGo_Canopy_Band", ""),
    ("House_0_Chimney", "brick"),
    ("Across_House_0_Facade", "siding"),
    ("Hier_Church_Steeple_Mid", "plaster"),
    ("Hier_Church_Spire_0", "metal"),
    ("Floor", "vinyl", "Diner"),
    ("Galley_Floor_W", "vinyl", "Diner"),
    ("Porch_Deck_N", "wood_floor", "Diner"),
    ("BoilerDeck_Plank_0", "wood_floor", "Diner"),
    ("DR_Walls_E", "siding", "Riverfront"),
    ("River_QuayWall", "concrete", "Riverfront"),
    ("Forest_Floor", "ground"),
    ("Magician_Cath_Body", "brick"),
    ("Wheel_Casino_Cornice_0", "stone"),
    ("Graustark_Montreal_Row_0_Mansard", "roof"),
    ("Pylon_0_seg_0", "metal"),
    ("Pylon_0_insulator_0", ""),
    ("Pylon_+10_0", ""),
    ("StripMall_Car_0_body", ""),
    ("Graustark_TombFlowers_00", ""),
    ("Sinkhole_Band_0", "ground"),
    ("Strength_BigTop_Body", "fabric"),
    ("Coat_Wool_Garment", "fabric"),       # 2026-12-20 make_hanging_coat: a hung coat is cloth
    ("Coat_Rain_Jacket_Garment", "fabric"),
    ("Coat_Peg_Rail", ""),                 # …its peg rail is not
    ("BigBox_Ground", "asphalt"),
    ("BigBox_Store", "concrete"),
    ("Out_Block_0", "concrete"),
    ("Geller_Body", "siding"),
    ("StripMall_Block", "concrete"),
    ("Hemlock_Across_Win_0", ""),
    ("Bathroom_MedCab", "wood"),
    ("WestBar_BackCab", "wood"),
    ("Altima_Cab_Door_F_L", "", "VehicleCab"),
    ("UpperCab_Door_0", "wood"),
    ("HotSauce_Cab_Door", "wood"),
    ("Graustark_Ambulance_Cab", ""),
    # pass 780: the co-occurrence sweep
    ("BackBar_Bottle_00_Shoulder", ""),
    ("StJude_Man_0_Shoulder_L", ""),
    ("RoadTree_W_0_Trunk", "bark"),
    ("RoadTree_W_0_Canopy", "foliage"),
    ("Lot_Dumpster_Body", ""),
    ("Water_Sun_Road_0", ""),
    ("Street_House_0_Facade", "siding"),
    ("Crown_Street_0", "asphalt"),
    ("Table_Apron_F", "wood"),
    ("Desk_Apron", "wood"),
    ("Apron_Hook_0", ""),
    ("Graustark_West_House_R0_C0_Patio_Chair0_Leg00", "wood"),
    ("Graustark_West_House_R0_C0_Hedge0", "foliage"),
    ("Graustark_West_House_R0_C0_Found_Mulch0", ""),
    ("Graustark_West_House_R0_C0_Trash_Lid", ""),
    ("Graustark_West_House_R0_C0_Bike_Wheel0", ""),
    ("Lawn_Folding_Chair_0_Seat", "wood"),
    ("Lawn_Wicker_Seat", ""),
    ("Yard_BasilBed_Leaf_00", "foliage"),
    ("Yard_Gate_Leaf_Slat_0", ""),
    ("Hemlock_House_0", "siding"),
    ("Hemlock_Canopy_0", "foliage"),
    ("Yard_BirdBath_Bowl", ""),
    ("Roof_Crow_Wing_0", ""),
    ("Veh_0_roof", ""),
    ("Veh_0_bed_floor", ""),
    ("Toyota_Truck_Bed_Step", ""),
    ("Couch_Daisy_Paw_0", ""),
    ("Couch_Foot_0", ""),
    ("Cloud_Deck_0", ""),
    ("Floor_Books_A_0", ""),
    ("Rack_Board_0_Wheel_00", ""),
    ("Rack_Loaf_00", ""),
    ("Bread_Rack_Post_0", "metal"),
    ("Board_Rack_Upright_0", "metal"),
    ("Back_Porch_Slab", "concrete"),
    ("Graustark_West_House_R0_C0_Patio_Chair0_Back", "wood"),
    ("Ceil_Stain_00", ""),
    ("OppositeBldg_0_Smoke_0", ""),
    ("Surf_Foam_Jetty_0", ""),
    ("River_LilyPad_0", ""),
    ("Booth_Back_Corner_Coffee_S_Cup", ""),
    ("Wear_Door_Path_Seg_0", ""),
    ("Graustark_PowerPole_Levee_0_Insulator_0", ""),
    ("Tower_Statue_0_0_Cape", ""),
]


def words(name):
    cut = name.find("__")
    if cut > 0:
        name = name[:cut]
    out, cur, prev_lower = [], "", False
    for ch in name:
        is_alpha = ("a" <= ch <= "z") or ("A" <= ch <= "Z")
        if not is_alpha:
            if cur:
                out.append(cur.lower())
            cur, prev_lower = "", False
            continue
        if ch.isupper() and prev_lower and cur:
            out.append(cur.lower())
            cur = ""
        cur += ch
        prev_lower = not ch.isupper()
    if cur:
        out.append(cur.lower())
    return out


def _has(w, entry):
    """all terms present; a term "!x" means x is absent (pass 799)"""
    return all((t[1:] not in w) if t.startswith("!") else (t in w) for t in entry.split("+"))


def classify(kit, name, room=""):
    w = words(name)
    cls = ""
    for c in kit["order"]:
        s = kit["classes"][c]
        if any(_has(w, x) for x in s["words"]) and not any(_has(w, x) for x in s["not"]):
            cls = c
            break
    remap = kit.get("rooms", {}).get(room, {}) if room else {}
    if cls and isinstance(remap, dict) and cls in remap:
        rule = remap[cls]
        if isinstance(rule, dict):
            if any(_has(w, u) for u in rule.get("unless", [])):
                return cls
            rule = rule.get("to", "")
        cls = rule if rule in kit["classes"] else ""
    return cls


def main():
    kit = json.load(open(KIT))
    bad = []
    for c in kit["order"]:
        if c not in kit["classes"]:
            bad.append(f"order names {c!r}, no such class")
        elif not os.path.exists(os.path.join(PICS, c, "detail.jpg")):
            bad.append(f"class {c!r} has no picture ({c}/detail.jpg)")
    for room, remap in kit.get("rooms", {}).items():
        if room.startswith("_"):
            continue
        for src, dst in remap.items():
            if isinstance(dst, dict):
                dst = dst.get("to", "")
            if src not in kit["classes"] or (dst and dst not in kit["classes"]):
                bad.append(f"rooms.{room}: {src!r} -> {dst!r} names no class")
    for row in CASES:
        name, want = row[0], row[1]
        room = row[2] if len(row) > 2 else ""
        got = classify(kit, name, room)
        if got != want:
            where = f" in {room}" if room else ""
            bad.append(f"{name}{where}: expected {want or '(bare)'}, got {got or '(bare)'}")
    print(f"surface_kit_names_audit · {len(CASES)} part name(s) · {len(bad)} finding(s)")
    for b in bad:
        print("  " + b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
