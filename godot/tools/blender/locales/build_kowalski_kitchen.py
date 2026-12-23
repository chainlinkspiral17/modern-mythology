"""Kowalski Kitchen — vol6 placement script.

DRAFT 4 (2026-09-18, lore/_VISUAL_PROGRAM.md §3, 7 placements): a
gooseneck faucet with its handle, burners, knobs and an oven bar on the
stove, the pendant as canopy + cord + shade + bulb, the fridge's handle
as a pull with a photo under a magnet, salt and pepper as shakers; the
kitchen's first WEAR (paths, the chairs' patches, the counter's edge,
the drip line, the fridge's hand patch, Daisy's spot and her hair on
the couch); D3 (two switches, outlets, cords from the TV, the coffee
maker and the fridge); D5 (the backyard through the sink window, the
neighbour's yard and mower through the east one). The .tscn's overhead
practical becomes the pendant's bulb and the under-cabinet light
Anita sits by gets its own.

DRAFT 5 (2026-10-09, the overnight run; CLAUDE.md "build big"). A 6 x 5
box held the kitchen run, the table, the fridge, the couch, the TV and a
stair: the couch stood a chair-width from the table and the TV hung on
the kitchen's E wall. The Kowalskis' kitchen opens onto a FAMILY ROOM
(vol6 ch13/19: "Bill is at the kitchen table with the Sentinel"; "sat
with the dog, watched five minutes of the noon news"; "He goes in
through the garage"; his mother asleep "by the angle of the bedroom
door from the hallway"). 10.0 x 6.4 now:
  - the KITCHEN, E half: the run on the N wall (the kit, laid out on
    the new wall with the sink under the back-yard window and the hot
    sauce cabinet left of the stove), the table under its pendant, the
    fridge and the E window (moved rigidly, plan.shifted);
  - the FAMILY ROOM, W half: the couch along the W wall with Daisy on
    it, the TV on a low stand facing it with the noon news on, a coffee
    table, a floor lamp, the calendar;
  - the S wall: the garage door (Ben's way in) and the hall opening, the
    hall beyond with the bedroom door shut (night-shift sleep).
The stair mouth is gone: nothing in the prose climbs a stair here.
Draft 6 targets (were draft 5's): the upper cabinet doors with pulls and one ajar; the
dish rack's dishes; the stair treads with risers and a runner; the TV
on a stand with its cord; the couch's throw; Deck: the ch19 establish
under the under-cabinet light alone.
"""
import os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.furniture import make_table, make_chair, make_sofa
from _props import palette as P
from _props.geometry import make_blob   # module-level: plan.shifted moves it (2026-10-09)
from _props.objects import make_smartphone
from _props.geometry import (clear_scene, make_box, make_chamfer_box, make_cyl, make_lathe,
                             make_tube, make_rot_box, export_glb)
from _props.structure import make_floor, make_wall, make_ceiling, make_crown_molding, make_window, make_wall_with_openings
from _props.shelving import make_snack_aisle, make_endcap
from _props.food_service import make_coffee_pots, make_donut_display
from _props.decor import make_wall_clock, make_floor_plant, make_faded_poster, make_calendar
from _props.safety import make_smoke_detector, make_hvac_vent, make_fluorescent_tube_fixture, make_ceiling_speaker

# 2026-09-25: the counter run and the stove stood at ROOM_D-0.45 — 0.55 m off the N wall in every kitchen from this template; ROOM_D-0.45 puts their backs on the wall face
ROOM_W = 10.0; ROOM_D = 6.4; CEIL = 2.6   # draft 5 (2026-10-09): was 6.0 x 5.0
PAL_WALL = {"wall": (0.92, 0.86, 0.74, 1.0), "baseboard": (0.42, 0.32, 0.22, 1.0)}
COL_FLOOR = (0.74, 0.58, 0.38, 1.0); COL_SEAM = (0.42, 0.30, 0.18, 1.0); COL_WOOD = (0.46, 0.34, 0.22, 1.0)
COL_ACCENT = (0.62, 0.42, 0.22, 1.0)
# the kitchen on the kit (2026-10-07): the Kowalskis' honey maple and
# butcher-block laminate; the counter stays at the 0.92 every dressing
# prop already stands on
from _props import kitchen_kit as K
Y_BACK = ROOM_D - 0.10
TOP_Z = 0.92
# the kitchen run spans the E 5.8 m of the N wall (draft 5)
KX0, KX1 = -0.90, ROOM_W/2.0 - 0.10
SINK_X, RANGE_X = 0.50, 3.50
HOT_X0 = RANGE_X - 0.42 - 0.46        # the hot sauce cabinet's left edge
MAPLE = (0.58, 0.44, 0.28, 1.0); MAPLE_DK = (0.46, 0.34, 0.22, 1.0)
BLOCK = (0.66, 0.50, 0.32, 1.0); BLOCK_EDGE = (0.50, 0.36, 0.22, 1.0)
PEWTER = (0.48, 0.48, 0.46, 1.0); BISCUIT = (0.90, 0.84, 0.72, 1.0)

from _props.structure import make_frame_ring   # (2026-10-07: the frame boards → rings)

def build_shell():
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM})
    make_wall("Wall_W", (-ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall_with_openings("Wall_E", (+ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=-1,
                            openings=[(3.0 + SH_TF[1], 1.450, 1.500, 1.400)])   # 2026-11-10: 1.40 tall, sill 0.75 (was 1.10)
    make_wall_with_openings("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W+0.4, height=CEIL, axis='X',
                            palette=PAL_WALL, baseboard_face_sign=-1, openings=[(SINK_X, 1.52, 1.50, 1.00), (-3.0, 1.52, 1.60, 1.10)])
    # the S wall: the hall opening W, the garage door E
    make_wall_with_openings("Wall_S", (0.0, 0.0, 0), length=ROOM_W+0.4, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1,
                            openings=[HALL_OPEN, GARAGE_DOOR])
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4, with_grid=False)
    for nm, ax, length, wx, wy in [
            ("Crown_W", 'Y', ROOM_D, -ROOM_W/2.0+0.10, ROOM_D/2.0),
            ("Crown_E", 'Y', ROOM_D, +ROOM_W/2.0-0.10, ROOM_D/2.0),
            ("Crown_N", 'X', ROOM_W, 0.0, ROOM_D-0.10),
            ("Crown_S", 'X', ROOM_W, 0.0, +0.10)]:
        make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax, ceil_z=CEIL, palette={"wood": COL_WOOD})

def build_counter():
    """The N run on the kitchen kit (2026-10-07). It was a store counter
    (make_counter) with a chamfered box for a stove, and the upper
    cabinets ran ACROSS the sink window — the back yard Gracie's dad
    yells about the weeds in was half behind a cabinet. Now: base
    cabinets wall to wall, the sink under the window, the range where
    Bill cooks the eggs, uppers either side of the window — "hot sauce
    is in the cabinet to the left of the stove" — and the under-cabinet
    light Anita sits by under the run left of the stove."""
    K.base_run("Counter", KX0, KX1, Y_BACK, top_z=TOP_Z,
               body=MAPLE, top=BLOCK, edge=BLOCK_EDGE, pull=PEWTER, rail=MAPLE_DK,
               gaps=[(RANGE_X - 0.38, RANGE_X + 0.38)])
    K.sink("Sink", SINK_X, Y_BACK, TOP_Z)
    K.range_("Stove", RANGE_X, Y_BACK, TOP_Z)
    for nm, a, b in (("Upper_W", KX0, SINK_X - 0.86),
                     ("Upper_Mid", SINK_X + 0.86, HOT_X0),
                     ("Upper_E", RANGE_X + 0.42, KX1)):
        K.upper_run(nm, a, b, Y_BACK, z0=1.46, z1=2.20, body=MAPLE, pull=PEWTER, rail=MAPLE_DK)
    # THE HOT SAUCE CABINET (draft 5's "one upper door ajar"): the last
    # upper left of the stove, open — "Hot sauce is in the cabinet to the
    # left of the stove if you want it" (ch8) — a shell, its shelf, the
    # bottle and its neighbours, the door swung 70 degrees
    from _props.structure import make_case_shell
    from _props.geometry import make_rot_box
    hx0, hx1 = HOT_X0, RANGE_X - 0.42
    hxc, hw = (hx0 + hx1) / 2.0, hx1 - hx0
    make_case_shell("HotSauce_Cab", (hxc, Y_BACK - 0.17, 1.83), (hw, 0.34, 0.74), MAPLE, open_face='-Y')
    make_box("HotSauce_Cab_Shelf", (hxc, Y_BACK - 0.17, 1.83), (hw - 0.04, 0.30, 0.018), MAPLE_DK)
    make_box("HotSauce_Cab_Crown", (hxc, Y_BACK - 0.33, 2.23), (hw + 0.02, 0.05, 0.06), MAPLE)
    for bi, (bx, col, ht) in enumerate(((-0.11, (0.78, 0.14, 0.10, 1.0), 0.16), (0.0, (0.86, 0.66, 0.20, 1.0), 0.22),
                                         (0.11, (0.30, 0.22, 0.16, 1.0), 0.19))):
        nm = "HotSauce_Bottle" if bi == 0 else f"HotSauce_Cab_Jar_{bi}"
        make_cyl(nm, (hxc + bx, Y_BACK - 0.20, 1.839 + ht / 2.0), 0.028, ht, col, segments=8)
        make_cyl(f"{nm}_Cap", (hxc + bx, Y_BACK - 0.20, 1.839 + ht + 0.012), 0.016 if bi == 0 else 0.03, 0.024,
                 (0.94, 0.92, 0.86, 1.0) if bi == 0 else (0.20, 0.20, 0.22, 1.0), segments=8)
    for bi, bx in enumerate((-0.10, 0.06)):
        make_cyl(f"HotSauce_Cab_Can_{bi}", (hxc + bx, Y_BACK - 0.18, 1.48 + 0.06), 0.035, 0.12, (0.62, 0.20, 0.16, 1.0), segments=8)
    # the door, hinged on the cabinet's LEFT edge, swung 70 degrees out
    import math
    sw = math.radians(70.0)                  # the swing, out into the room
    dw = hw - 0.012
    make_rot_box("HotSauce_Cab_Door", (hx0 + math.cos(sw) * dw / 2.0, Y_BACK - 0.34 - math.sin(sw) * dw / 2.0, 1.83),
                 (dw, 0.018, 0.72), MAPLE, yaw=-sw)
    for nm, a, b in (("Splash_W", KX0, SINK_X - 0.86), ("Splash_E", SINK_X + 0.86, KX1)):
        K.backsplash(nm, a, b, Y_BACK, TOP_Z, 1.44, tile=BISCUIT, grout=(0.76, 0.70, 0.58, 1.0))

def build_table():
    tx, ty = 0.0, ROOM_D/2.0
    # DETAIL DRAFT 3 (2026-09-06): the table and its four chairs through the
    # furniture kit — turned legs, aprons, a stretcher; spindled chair backs
    # turned away from the table. Names keep Table_Top / Chair_N_Seat.
    make_table("Table", tx, ty, w=1.20, d=0.80, h=0.76, wood=COL_WOOD)
    for ci, (cx, cy, yaw) in enumerate([(tx-0.80, ty, -1.5708), (tx+0.80, ty, 1.5708), (tx, ty-0.62, 0.0), (tx, ty+0.62, 3.1416)]):
        make_chair(f"Chair_{ci}", cx, cy, yaw=yaw, wood=COL_WOOD)

def build_daisy_under_table_2026_12():
    """(pass 698) ... and vol6 ch13_home's Friday: "Daisy, the family's
    twelve-year-old golden, is at Bill's feet" (n13) — kowalski_kitchen_friday_feet
    joins kk_mpe (n8-34; she is on the couch again at n35).
    (pass 636) vol6 ch8 Saturday morning: "Daisy the dog is under the table"
    (n14) ... "Daisy comes out from under the table and puts her head on
    Maya's foot" (n23). Daisy lay on the couch in every view; in the three
    ch8 morning views she is under the table, her head out past its south
    edge toward the chair, and the couch is left with her spot (the morning
    views strip the couch dog, `Daisy_`)."""
    import _props.creatures as _CR
    from _props.view_tags import Views as _Views
    # outside the _in(SH_TF) block: the shift moves the builder's own make_*
    # calls, not the creature module's, so the table's final place is used
    tx, ty = 0.0 + SH_TF[0], _OLD["ROOM_D"] / 2.0 + SH_TF[1]
    _VK = _Views("kk", {"m": "kowalski_kitchen_morning", "p": "kowalski_kitchen_morning_phone",
                        "e": "kowalski_kitchen_morning_eggs", "f": "kowalski_kitchen_friday_feet"})
    with _VK.tagged("mpef", _CR):
        _CR.make_dog("Morning_Daisy", tx + 0.18, ty - 0.22, 0.0, heading='-Y', pose='lying', scale=0.85)
    _VK.check()


def build_clock():
    make_wall_clock("Clock", (2.0, ROOM_D - 0.10, CEIL-0.22), frozen_hour=8, frozen_min=15, facing='-Y')

def build_window():
    # on the wall's room face, glass in front of the frame (2026-09-24: frame and glass
    # were offset from the wall's CENTRE line — inside the wall, never visible)
    make_frame_ring("Window_E_Frame", (ROOM_W/2.0-0.12, ROOM_D/2.0+0.5, 1.45), (0.04, 1.60, 1.50), P.METAL_STEEL,
                    trim={"room_dir": -1, "face_off": 0.02, "color": (0.88, 0.86, 0.80, 1.0)})   # (pass 820) a painted stool, casing, apron
    make_box("Window_E_Glass", (ROOM_W/2.0-0.1425, ROOM_D/2.0+0.5, 1.45), (0.005, 1.50, 1.40), (0.78, 0.84, 0.86, 0.55))

def build_ceiling_infra():
    # Family kitchen: flush dome + over-table pendant, no shop tubes
    make_lathe("Table_Pendant_Canopy", (0.0, ROOM_D/2.0, CEIL-0.03), [(0.06, 0.0), (0.06, 0.02), (0.02, 0.03), (0.0, 0.03)], P.METAL_BLACK, segments=8)
    make_tube("Table_Pendant_Cord", [(0.0, ROOM_D/2.0, CEIL-0.03), (0.0, ROOM_D/2.0, CEIL-0.30)], 0.005, P.METAL_BLACK, segments=4)
    make_lathe("Table_Pendant_Shade", (0.0, ROOM_D/2.0, CEIL-0.46), [(0.17, 0.0), (0.16, 0.02), (0.06, 0.14), (0.025, 0.16), (0.0, 0.16)], (0.62, 0.46, 0.28, 1.0), segments=12)
    make_lathe("Table_Pendant_Bulb", (0.0, ROOM_D/2.0, CEIL-0.48), [(0.0, 0.0), (0.03, 0.01), (0.032, 0.04), (0.02, 0.06), (0.0, 0.07)], (0.98, 0.94, 0.80, 1.0), segments=8)
    make_smoke_detector("Smoke", (0.9, ROOM_D/2.0, CEIL))


def build_fridge():
    fx, fy = +ROOM_W/2.0 - 0.55, 1.0
    make_chamfer_box("Fridge_Body", (fx, fy, 1.00), (0.70, 0.70, 2.00), (0.82, 0.82, 0.84, 1.0))
    make_chamfer_box("Fridge_DoorTop", (fx-0.34, fy, 1.50), (0.04, 0.66, 0.80), (0.82, 0.82, 0.84, 1.0))
    make_chamfer_box("Fridge_DoorBot", (fx-0.34, fy, 0.40), (0.04, 0.66, 1.00), (0.82, 0.82, 0.84, 1.0))
    make_tube("Fridge_Handle", [(fx-0.36, fy-0.20, 1.05), (fx-0.40, fy-0.20, 1.05), (fx-0.40, fy-0.20, 1.55), (fx-0.36, fy-0.20, 1.55)], 0.012, P.METAL_STEEL, segments=6)
    make_box("Fridge_Photo", (fx-0.362, fy+0.05, 1.42), (0.003, 0.10, 0.075), (0.72, 0.66, 0.58, 1.0))
    make_cyl("Fridge_Magnet", (fx-0.365, fy+0.05, 1.465), 0.012, 0.004, (0.62, 0.20, 0.18, 1.0), axis='X', segments=8)

def build_counter_dressing():
    """The coffee maker left of the sink, the dish rack right of it."""
    cw_x = SINK_X; cw_y = ROOM_D-0.45
    make_coffee_pots("Coffee", (cw_x-1.0, cw_y+0.50, 0.94), pots=1)   # the kit puts a lone pot 0.5 in front of its anchor (2026-09-25)
    make_box("DishRack_Base", (cw_x+0.9, cw_y, TOP_Z+0.015), (0.34, 0.30, 0.03), P.METAL_STEEL)
    for ti in range(5):
        make_box(f"DishRack_Tine_{ti}", (cw_x+0.74+ti*0.06, cw_y, TOP_Z+0.11), (0.01, 0.24, 0.16), P.METAL_STEEL)


def build_calendar():
    make_calendar("Calendar", (-ROOM_W/2.0+0.1025, 2.0, 1.6))


def build_table_dressing():
    # Table centrepiece: napkin holder + salt & pepper
    tx, ty = 0.0, ROOM_D/2.0
    make_box("NapkinHolder", (tx, ty, 0.82), (0.14, 0.06, 0.12), (0.86, 0.84, 0.80, 1.0))
    for nm, sx_, col in (("Salt", tx+0.16, (0.92, 0.92, 0.90, 1.0)), ("Pepper", tx+0.22, (0.28, 0.24, 0.22, 1.0))):
        make_lathe(nm, (sx_, ty, 0.76), [(0.02, 0.0), (0.025, 0.01), (0.025, 0.07), (0.018, 0.09), (0.02, 0.10), (0.0, 0.105)], col, segments=8)


def build_plant():
    # Floor plant in the SW corner (make_floor_plant was unused)
    make_floor_plant("Plant", (-ROOM_W/2.0+0.5, 0.7, 0.0), palette={"leaf": (0.36, 0.48, 0.30, 1.0), "pot": (0.60, 0.40, 0.26, 1.0)})

def build_hero_props():
    """2026-08-03 hero-prop pass: upper cabinets (hot sauce to the
    left of the stove), the under-cabinet light Anita sits by, the
    couch + noon-news TV, the stair mouth, the window over the
    sink (Gracie's dad yells about weeds through it)."""
    wood = (0.52, 0.40, 0.26, 1.0)
    # Upper cabinets over the counter + the box left of the stove
    # on the wall face (2026-09-23: 9.5 cm into the N wall)
    # (2026-10-07: the uppers are the kit's, in build_counter — the hot
    # sauce is behind Upper_Mid's last door, left of the stove)
    # The under-cabinet light — the only light in the ch19 beat — under
    # Upper_Mid's front edge
    make_box("UnderCab_Light", ((SINK_X + 0.86 + RANGE_X - 0.42) / 2.0, Y_BACK - 0.26, 1.44),
             (RANGE_X - 0.42 - SINK_X - 0.86 - 0.10, 0.05, 0.04), (0.98, 0.90, 0.70, 1.0))   # under Upper_Mid AND the hot sauce cabinet
    # The window over the sink onto the backyard
    # anchored on the wall's room face, built toward the room (2026-09-23: the glass was inside the wall)
    make_window("Sink_Window", (SINK_X, ROOM_D - 0.10, 1.52), width=1.50, height=1.00, see_through=True)


def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    Three distinct cues, all at the table (top 0.76):

    - ANITA'S PHONE ("Anita slides her phone across the table"):
      face-up mid-slide, off-square.
    - THE CROSSWORD ("He looks down at the crossword"): the folded
      page with its grid inlay, pencil beside.
    - THE EGGS ("Two eggs over-easy, two pieces of toast, a strip
      of bacon. He sets it in front of Maya without comment."):
      the plate as served.
    """
    # (pass 600) THE TABLE BY SCENE. Anita's phone, Bill's crossword and Maya's plate of
    # eggs lay here together in every Kowalski kitchen scene (eleven segments in six
    # chapters). Each is now in the views whose lines put it here — see
    # build_table_states_2026_12.
    # (pass 698) the Friday things are in both Friday views (kk_fri: friday + friday_feet)
    PH, FR, EG = "__kk_phone", "__kk_fri", "__kowalski_kitchen_morning_eggs"
    make_smartphone("Kitchen_Phone" + PH, 0.30, 2.30, (0.7715) - 0.0055, state="lock", along="Y", w=0.070, l=0.140)   # (pass 456) a phone, not a dark slab
    make_box("Crossword_Page" + FR, (-0.30, 2.60, 0.761), (0.200, 0.280, 0.002),
             (0.90, 0.88, 0.83, 1.0))
    # (pass 456) a GRID: it was one black square on a page. Seven by seven,
    # the white squares on the dark grid, a pattern of blocks, five filled in
    # pencil; the clue columns ruled beside and below it.
    make_box("Crossword_Grid" + FR, (-0.30, 2.545, 0.7625), (0.122, 0.122, 0.001), (0.12, 0.12, 0.14, 1.0))
    _blk = {(0, 3), (1, 1), (1, 5), (2, 2), (3, 0), (3, 3), (3, 6), (4, 4), (5, 1), (5, 5), (6, 3)}
    _pen = {(0, 0), (0, 1), (0, 2), (2, 4), (2, 5)}
    for _r in range(7):
        for _c in range(7):
            if (_r, _c) in _blk:
                continue
            make_box(f"Crossword_Cell_{_r}_{_c}" + FR, (-0.351 + _c * 0.017, 2.596 - _r * 0.017, 0.7635), (0.0145, 0.0145, 0.001),
                     (0.62, 0.62, 0.60, 1.0) if (_r, _c) in _pen else (0.95, 0.94, 0.90, 1.0))
    for _k in range(5):
        make_box(f"Crossword_Clue_A_{_k}" + FR, (-0.245, 2.70 - _k * 0.012, 0.7625), (0.07 if _k % 2 else 0.085, 0.004, 0.001), (0.36, 0.36, 0.38, 1.0))
        make_box(f"Crossword_Clue_D_{_k}" + FR, (-0.345, 2.70 - _k * 0.012, 0.7625), (0.085 if _k % 2 else 0.07, 0.004, 0.001), (0.36, 0.36, 0.38, 1.0))
    # "doing the Friday crossword in pen" (ch13_home n11, ch19_depthchart n43) — it was a yellow pencil
    make_cyl("Crossword_Pen" + FR, (-0.13, 2.70, 0.766), 0.0045, 0.140,
             (0.12, 0.14, 0.30, 1.0), axis='Y', segments=6)
    make_cyl("Crossword_Pen_Cap" + FR, (-0.13, 2.775, 0.766), 0.0052, 0.030,
             (0.08, 0.09, 0.20, 1.0), axis='Y', segments=6)
    make_cyl("Breakfast_Plate" + EG, (0.28, 2.66, 0.771), 0.120, 0.012,
             (0.92, 0.90, 0.86, 1.0), segments=14)
    for ei, (ex2, ey2) in enumerate(((0.235, 2.63), (0.30, 2.70))):
        make_cyl(f"Egg_White_{ei}" + EG, (ex2, ey2, 0.783), 0.028, 0.012,
                 (0.96, 0.94, 0.90, 1.0), segments=10)
        make_cyl(f"Egg_Yolk_{ei}" + EG, (ex2, ey2, 0.792), 0.012, 0.006,
                 (0.94, 0.72, 0.20, 1.0), segments=8)
    for ti2, (tx3, ty3) in enumerate(((0.35, 2.585), (0.375, 2.66))):
        make_box(f"Toast_{ti2}" + EG, (tx3, ty3, 0.781), (0.055, 0.040, 0.008),
                 (0.80, 0.62, 0.36, 1.0))
    make_box("Bacon_Strip" + EG, (0.21, 2.72, 0.7795), (0.020, 0.090, 0.005),
             (0.62, 0.30, 0.22, 1.0))


def build_table_states_2026_12():
    """THE KOWALSKI TABLE, SCENE BY SCENE (pass 600) — in the table's own
    coordinates (called inside _in(SH_TF); the table is x -0.6..0.6, y
    2.10..2.90, top 0.76).
    - ch8, the morning after (kk_morning: _morning, _morning_phone,
      _morning_eggs): "Anita is at the table in scrubs ... drinking coffee.
      Gracie is at the counter eating cereal"; then "Anita slides her phone
      across the table" (n24, kk_phone) and "Bill brings over a plate. Two
      eggs over-easy, two pieces of toast, a strip of bacon" (n30).
    - the Fridays (ch13_home, ch19_depthchart; _friday): "Bill is, by Bill
      tradition, doing the Friday crossword in pen."
    - ch19_chains: "Anita is at the kitchen table with a cup of coffee"
      (_coffee, n25; Ben's phone when Maya texts, n50/n73 — kk_phone); "the
      second-to-last page of the sticker activity book" (_stickers, n105);
      "Anita has made enchiladas for the main ... Ben eats two. Gracie eats
      one. Bill ... eats three", the "cinnamon coffee cake" for dessert
      (_dinner, n130); "the small under-cabinet light on, drinking her
      morning coffee ... ten-fifteen PM" (_night_coffee, n189).
    - ch23_sleep (_sunday): "the small specific Anita-Sunday dinner —
      chicken and rice ... the small specific Sunday glass of red wine."
    kk_coffee = every view with her cup."""
    T = 0.76
    CHROME_ = (0.74, 0.75, 0.76, 1.0)
    # ── her coffee, south side ──
    CF = "__kk_coffee"
    make_lathe("Anita_Coffee" + CF, (0.02, 2.26, T), [(0.030, 0.0), (0.038, 0.006), (0.040, 0.085), (0.042, 0.092), (0.036, 0.092), (0.0, 0.086)],
               (0.86, 0.84, 0.78, 1.0), segments=12)
    make_cyl("Anita_Coffee_Top" + CF, (0.02, 2.26, T + 0.082), 0.034, 0.004, (0.22, 0.13, 0.08, 1.0), segments=12)
    make_box("Anita_Coffee_Handle" + CF, (0.066, 2.26, T + 0.048), (0.016, 0.012, 0.050), (0.86, 0.84, 0.78, 1.0))
    # ── Gracie's cereal, on the counter between the dish rack and the range (world 2.25, 5.86) ──
    MO = "__kk_morning"
    gx, gy, ct = 2.25 - SH_TF[0], 5.86 - SH_TF[1], 0.92
    make_lathe("Gracie_Cereal_Bowl" + MO, (gx, gy, ct), [(0.035, 0.0), (0.060, 0.012), (0.078, 0.050), (0.080, 0.056), (0.072, 0.056), (0.0, 0.030)],
               (0.90, 0.56, 0.20, 1.0), segments=12)
    make_cyl("Gracie_Cereal_Milk" + MO, (gx, gy, ct + 0.046), 0.068, 0.004, (0.96, 0.95, 0.90, 1.0), segments=12)
    for k, (ox, oy) in enumerate(((-0.02, 0.01), (0.025, -0.02), (0.0, 0.03), (0.03, 0.025), (-0.03, -0.025))):
        make_box(f"Gracie_Cereal_Piece_{k}" + MO, (gx + ox, gy + oy, ct + 0.050), (0.014, 0.014, 0.006), (0.86, 0.66, 0.30, 1.0))
    make_box("Gracie_Cereal_Spoon" + MO, (gx + 0.12, gy - 0.02, ct + 0.003), (0.016, 0.14, 0.006), CHROME_)
    make_chamfer_box("Gracie_Cereal_Box" + MO, (gx + 0.30, gy + 0.10, ct + 0.14), (0.19, 0.07, 0.28), (0.86, 0.30, 0.22, 1.0), chamfer=0.004)
    make_box("Gracie_Cereal_Box_Panel" + MO, (gx + 0.30, gy + 0.0645, ct + 0.15), (0.14, 0.001, 0.16), (0.96, 0.86, 0.40, 1.0))
    # ── the sticker activity book, west side (where the crossword lies on Fridays) ──
    ST = "__kowalski_kitchen_stickers"
    make_box("Sticker_Book" + ST, (-0.30, 2.58, T + 0.004), (0.40, 0.28, 0.008), (0.94, 0.93, 0.88, 1.0))
    make_box("Sticker_Book_Gutter" + ST, (-0.30, 2.58, T + 0.0085), (0.004, 0.28, 0.001), (0.60, 0.60, 0.58, 1.0))
    make_box("Sticker_Book_Scene" + ST, (-0.20, 2.58, T + 0.0085), (0.17, 0.24, 0.001), (0.62, 0.82, 0.90, 1.0))
    _cols = ((0.90, 0.30, 0.34, 1.0), (0.98, 0.80, 0.24, 1.0), (0.36, 0.70, 0.40, 1.0), (0.56, 0.40, 0.80, 1.0), (0.96, 0.56, 0.20, 1.0))
    for k, (ox, oy) in enumerate(((-0.25, 0.06), (-0.17, -0.04), (-0.21, -0.08), (-0.14, 0.07), (-0.26, -0.03), (-0.18, 0.02))):
        make_cyl(f"Sticker_Placed_{k}" + ST, (-0.0 + ox, 2.58 + oy, T + 0.0095), 0.013, 0.001, _cols[k % 5], segments=8)
    for k in range(8):       # the sheet still on the left page: two rows, three already peeled
        if k in (1, 4, 6):
            continue
        make_cyl(f"Sticker_Sheet_{k}" + ST, (-0.455 + (k % 4) * 0.036, 2.62 - (k // 4) * 0.05, T + 0.0085), 0.013, 0.001, _cols[k % 5], segments=8)
    # ── Friday night's dinner: the enchiladas, the coffee cake ──
    DN = "__kowalski_kitchen_dinner"
    sauce, cheese, plate = (0.66, 0.22, 0.14, 1.0), (0.97, 0.88, 0.56, 1.0), (0.93, 0.91, 0.86, 1.0)
    make_chamfer_box("Dinner_Baking_Dish" + DN, (0.0, 2.72, T + 0.030), (0.34, 0.22, 0.060), (0.86, 0.84, 0.80, 1.0), chamfer=0.012)
    make_box("Dinner_Baking_Dish_Sauce" + DN, (0.0, 2.72, T + 0.0605), (0.30, 0.18, 0.002), sauce)
    for k in range(4):
        make_cyl(f"Dinner_Dish_Enchilada_{k}" + DN, (-0.105 + k * 0.070, 2.72, T + 0.066), 0.020, 0.16, (0.74, 0.30, 0.18, 1.0), axis='Y', segments=8)
        make_box(f"Dinner_Dish_Cheese_{k}" + DN, (-0.105 + k * 0.070, 2.72, T + 0.087), (0.022, 0.12, 0.003), cheese)
    # (places, not names: a part named for a person becomes that person's closeup subject)
    for nm, (px, py), cnt in (("NE", (0.28, 2.62), 2), ("NW", (-0.30, 2.60), 1), ("SW", (-0.32, 2.30), 3)):   # Ben's two, Gracie's one, Bill's three
        make_cyl(f"Dinner_Plate_{nm}" + DN, (px, py, T + 0.006), 0.115, 0.012, plate, segments=16)
        for k in range(cnt):
            ey = py + (cnt - 1) * 0.019 - k * 0.038
            make_cyl(f"Dinner_Plate_{nm}_Enchilada_{k}" + DN, (px - 0.01, ey, T + 0.029), 0.017, 0.12, sauce, axis='X', segments=8)
            make_box(f"Dinner_Plate_{nm}_Cheese_{k}" + DN, (px - 0.01, ey, T + 0.047), (0.085, 0.016, 0.004), cheese)
        make_box(f"Dinner_Fork_{nm}" + DN, (px + 0.15 if px > 0 else px - 0.15, py, T + 0.003), (0.02, 0.18, 0.004), CHROME_)
    make_cyl("Dinner_Cake_Plate" + DN, (0.36, 2.26, T + 0.005), 0.13, 0.010, plate, segments=16)
    make_lathe("Dinner_Coffee_Cake" + DN, (0.36, 2.26, T + 0.010), [(0.035, 0.0), (0.105, 0.0), (0.112, 0.020), (0.100, 0.052), (0.070, 0.064), (0.040, 0.052), (0.035, 0.0)],
               (0.78, 0.58, 0.32, 1.0), segments=14, loop=True)
    for k in range(7):
        import math as _m
        a = k * 0.898
        make_box(f"Dinner_Coffee_Cake_Cinnamon_{k}" + DN, (0.36 + 0.074 * _m.cos(a), 2.26 + 0.074 * _m.sin(a), T + 0.0745), (0.020, 0.012, 0.002), (0.50, 0.30, 0.16, 1.0))
    # ── Sunday: chicken and rice, her glass of red ──
    SU = "__kowalski_kitchen_sunday"
    for nm, (px, py) in (("NE", (0.28, 2.62)), ("NW", (-0.30, 2.60)), ("SW", (-0.32, 2.30)), ("SE", (0.26, 2.30))):
        make_cyl(f"Sunday_Plate_{nm}" + SU, (px, py, T + 0.006), 0.115, 0.012, plate, segments=16)
        make_blob(f"Sunday_Rice_{nm}" + SU, (px - 0.035, py + 0.01, T + 0.030), 0.050, (0.96, 0.95, 0.90, 1.0), noise=0.12, seed=30 + ord(nm[0]) + ord(nm[1]), squash=0.5)
        make_blob(f"Sunday_Chicken_{nm}" + SU, (px + 0.045, py - 0.01, T + 0.030), 0.040, (0.74, 0.52, 0.28, 1.0), noise=0.16, seed=40 + ord(nm[0]) + 2 * ord(nm[1]), squash=0.6)
        make_box(f"Sunday_Fork_{nm}" + SU, (px + 0.15 if px > 0 else px - 0.15, py, T + 0.003), (0.02, 0.18, 0.004), CHROME_)
    make_cyl("Sunday_Wine_Foot" + SU, (0.10, 2.20, T + 0.002), 0.032, 0.004, (0.84, 0.90, 0.92, 0.40), segments=12)
    make_cyl("Sunday_Wine_Stem" + SU, (0.10, 2.20, T + 0.044), 0.004, 0.080, (0.84, 0.90, 0.92, 0.40), segments=6)
    make_lathe("Sunday_Wine_Bowl" + SU, (0.10, 2.20, T + 0.084), [(0.006, 0.0), (0.034, 0.020), (0.040, 0.050), (0.034, 0.090), (0.030, 0.090), (0.0, 0.004)],
               (0.84, 0.90, 0.92, 0.40), segments=12)
    make_cyl("Sunday_Wine" + SU, (0.10, 2.20, T + 0.120), 0.034, 0.030, (0.46, 0.08, 0.14, 0.90), segments=12)


def build_draft4_2026_09():
    """DRAFT 4 (2026-09-18, lore/_VISUAL_PROGRAM.md §3; 7 placements) — WEAR,
    D3, D5. Draft 5 split it by AREA (below) so each piece moves with its
    furniture; the paths are re-walked on the new plan here."""
    from _props.detail import make_traffic_wear
    floor_dk = (0.69, 0.54, 0.35, 1.0)    # (draft 5: at 0.58 the paths read as dark rugs)
    make_traffic_wear("Wear_Path_Garage", [(GARAGE_DOOR[0], 0.5), (GARAGE_DOOR[0], 1.6), (2.6, 2.6)], width=0.5, tint=floor_dk)
    make_traffic_wear("Wear_Path_Counter", [(2.0, 4.4), (1.2, 5.0), (0.6, 5.5)], width=0.42, tint=floor_dk)
    make_traffic_wear("Wear_Path_Hall", [(HALL_OPEN[0], 0.5), (-1.6, 2.0), (-3.4, 3.0)], width=0.45, tint=floor_dk)


def build_wear_table():
    from _props.detail import make_floor_stain
    tx, ty = 0.0, ROOM_D/2.0
    for ci, (cx, cy) in enumerate([(tx-0.80, ty), (tx+0.80, ty), (tx, ty-0.62), (tx, ty+0.62)]):
        make_floor_stain(f"Wear_Patch_Seat_{ci}", (cx, cy), radius=0.26, tint=(0.66, 0.52, 0.34, 1.0), segments=10)


def build_wear_counter():
    from _props.detail import make_scuff_band, make_light_switch, make_wall_outlet, make_cord_run, make_backyard_view
    make_box("Wear_Elbow_Strip", (SINK_X, Y_BACK-0.62+0.02, TOP_Z+0.002), (2.2, 0.06, 0.004), (0.50, 0.36, 0.22, 1.0))
    make_scuff_band("Wear_Drip", (SINK_X, Y_BACK-0.62-0.024), 0.6, axis='X', height=0.12, band_z=0.60, tint=(0.62, 0.52, 0.34, 1.0))
    make_light_switch("Switch_2", (SINK_X + 1.30, ROOM_D), axis='X', face_sign=-1, z=1.35, aged=True)
    make_wall_outlet("Outlet_N_1", (SINK_X - 1.05, ROOM_D), axis='X', face_sign=-1, z=1.10, aged=True)
    make_cord_run("Cord_2", (SINK_X - 0.95, ROOM_D-0.45+0.10, 0.96), (SINK_X - 1.05, ROOM_D - 0.12, 1.10), sag=0.03)
    make_backyard_view("Yard", ROOM_D, span=12.0, tree=(2.4, 3.2))


def build_wear_fridge():
    from _props.detail import make_wall_outlet, make_cord_run
    make_box("Wear_Hand_Patch", (ROOM_W/2.0-0.55-0.362, 1.0-0.10, 1.30), (0.003, 0.14, 0.20), (0.74, 0.74, 0.76, 1.0))
    make_wall_outlet("Outlet_E_2", (ROOM_W/2.0, 0.55), axis='Y', face_sign=-1, z=0.30, aged=True)
    make_cord_run("Cord_3", (ROOM_W/2.0-0.22, 0.75, 0.10), (ROOM_W/2.0 - 0.13, 0.55, 0.30), sag=0.0)


def build_eyard():
    make_box("EYard_Lawn", (ROOM_W/2.0 + 3.0, 3.0, -0.03), (6.0, 8.0, 0.05), (0.40, 0.48, 0.28, 1.0))
    make_lathe("EYard_Tree", (ROOM_W/2.0 + 3.5, 3.4, 0.0), [(0.16, 0.0), (0.12, 1.2), (0.09, 2.6), (0.0, 2.6)], (0.38, 0.30, 0.22, 1.0), segments=8)
    make_blob("EYard_Canopy", (ROOM_W/2.0 + 3.5, 3.4, 3.6), 1.5, (0.30, 0.42, 0.24, 1.0), noise=0.22, seed=23, squash=0.8)
    make_chamfer_box("EYard_Mower", (ROOM_W/2.0 + 1.6, 2.2, 0.165), (0.55, 0.85, 0.34), (0.66, 0.20, 0.16, 1.0), chamfer=0.02)   # on the lawn (2026-09-23: 2 cm over it)
    make_tube("EYard_Mower_Handle", [(ROOM_W/2.0 + 1.6 - 0.2, 2.2 - 0.4, 0.33), (ROOM_W/2.0 + 1.6 - 0.2, 2.2 - 1.1, 0.93), (ROOM_W/2.0 + 1.6 + 0.2, 2.2 - 1.1, 0.93), (ROOM_W/2.0 + 1.6 + 0.2, 2.2 - 0.4, 0.33)], 0.012, (0.30, 0.30, 0.32, 1.0), segments=5)


def build_family_room():
    """DRAFT 5: the family room's own things, on the new plan (no shift):
    the TV facing the couch with the noon news on, its stand and cord,
    the coffee table, a floor lamp, DAISY on the couch, a ceiling light;
    the S wall's garage door and the hall beyond the opening with the
    bedroom door shut."""
    from _props.detail import make_wall_outlet, make_light_switch
    from _props.creatures import make_dog
    wood = (0.52, 0.40, 0.26, 1.0)
    # the couch facing S (draft 5: the room turned so the TV can stand on a
    # wall — it was a stand in the middle of the floor)
    cx_, cy_ = -3.0, 4.33
    # (2026-10-21, "still in the too boxy phase") the kit sofa: soft frame,
    # track arms, two stuffed seat cushions and back cushions; the seat at
    # the old cushions' top so Daisy and her spot still lie on it
    make_sofa("Couch", cx_, cy_ + 0.02, back="+Y", w=2.26, d=0.88, seats=2,
              color=(0.40, 0.34, 0.27, 1.0), cushion_col=(0.48, 0.42, 0.34, 1.0), leg_col=(0.30, 0.24, 0.18, 1.0),
              arm="track", seat_h=0.53, back_h=0.91)
    make_box("Couch_Throw", (cx_ + 0.80, cy_ + 0.30, 0.93), (0.40, 0.22, 0.04), (0.62, 0.30, 0.26, 1.0))
    # Daisy's spot on the W cushion, her hair on it, DAISY on it, head up at the door
    make_chamfer_box("Wear_Daisy_Spot", (cx_ - 0.50, cy_ - 0.07, 0.535), (0.55, 0.50, 0.02), (0.42, 0.36, 0.30, 1.0), chamfer=0.008)
    for hi in range(6):
        make_rot_box(f"Wear_Hair_{hi}", (cx_ - 0.58 + 0.08 * (hi % 3), cy_ - 0.20 + 0.10 * (hi // 3), 0.548), (0.03, 0.004, 0.002), (0.80, 0.72, 0.56, 1.0), yaw=0.6 * hi)
    make_dog("Couch_Daisy", cx_ - 0.50, cy_ - 0.24, 0.545, heading='-Y', pose='lying', scale=0.85)   # (pass 636) the morning views strip it
    # the TV on its stand against the S wall, the noon news on
    tvx, tvy = -3.0, 0.31
    make_box("TV_Stand", (tvx, tvy, 0.25), (1.30, 0.42, 0.50), MAPLE_DK)
    make_box("TV_Stand_Box", (tvx - 0.30, tvy + 0.215, 0.18), (0.50, 0.01, 0.20), (0.20, 0.20, 0.22, 1.0))
    make_box("TV_Foot", (tvx, tvy, 0.515), (0.40, 0.22, 0.03), (0.10, 0.10, 0.12, 1.0))
    make_box("TV", (tvx, tvy, 0.86), (1.10, 0.07, 0.66), (0.10, 0.10, 0.12, 1.0))
    make_box("TV_Screen", (tvx, tvy + 0.036, 0.86), (1.02, 0.004, 0.58), (0.36, 0.46, 0.56, 1.0))
    make_box("TV_Screen_Anchor_Desk", (tvx - 0.20, tvy + 0.039, 0.74), (0.40, 0.002, 0.14), (0.20, 0.30, 0.52, 1.0))
    make_box("TV_Screen_Ticker", (tvx, tvy + 0.039, 0.62), (1.00, 0.002, 0.05), (0.80, 0.16, 0.14, 1.0))
    make_wall_outlet("Outlet_TV", (tvx + 0.75, 0.0), axis='X', face_sign=1, z=0.30, aged=True)
    # the coffee table between them
    make_box("Coffee_Table", (-3.0, 2.55, 0.40), (1.10, 0.60, 0.04), wood)
    for li, (ox, oy) in enumerate(((-0.50, -0.26), (0.50, -0.26), (-0.50, 0.26), (0.50, 0.26))):
        make_box(f"Coffee_Table_Leg_{li}", (-3.0 + ox, 2.55 + oy, 0.19), (0.04, 0.04, 0.38), wood)
    make_box("Coffee_Table_Remote", (-2.85, 2.50, 0.43), (0.16, 0.05, 0.02), (0.14, 0.14, 0.16, 1.0))
    make_box("Coffee_Table_Mags", (-3.25, 2.58, 0.428), (0.28, 0.22, 0.016), (0.80, 0.68, 0.52, 1.0))
    # a floor lamp at the couch's N end
    make_lathe("FloorLamp_Base", (-4.45, 4.45, 0.0), [(0.0, 0.0), (0.14, 0.0), (0.13, 0.03), (0.02, 0.05), (0.0, 0.05)], (0.24, 0.22, 0.20, 1.0), segments=12)
    make_cyl("FloorLamp_Pole", (-4.45, 4.45, 0.76), 0.012, 1.42, (0.30, 0.28, 0.24, 1.0), segments=6)
    make_lathe("FloorLamp_Shade", (-4.45, 4.45, 1.38), [(0.20, 0.0), (0.14, 0.26), (0.0, 0.26)], (0.86, 0.80, 0.66, 1.0), segments=14)
    make_cyl("FloorLamp_Bulb", (-4.45, 4.45, 1.44), 0.03, 0.06, (0.98, 0.94, 0.80, 1.0), segments=8)
    # the family room's ceiling light
    make_cyl("Family_Ceiling_Light", (-3.0, 3.0, CEIL - 0.05), 0.18, 0.08, (0.96, 0.90, 0.72, 1.0), segments=14)
    # the garage door (closed, a deadbolt) and its switch
    gx = GARAGE_DOOR[0]
    make_box("Garage_Door_Leaf", (gx, 0.0, 1.035), (0.86, 0.045, 2.07), (0.88, 0.86, 0.80, 1.0))
    make_cyl("Garage_Door_Knob", (gx - 0.34, 0.05, 1.0), 0.03, 0.05, (0.62, 0.58, 0.48, 1.0), segments=10, axis='Y')
    make_box("Garage_Door_Deadbolt", (gx - 0.34, 0.035, 1.28), (0.06, 0.025, 0.06), (0.62, 0.58, 0.48, 1.0))
    for nm, x in (("A", gx - GARAGE_DOOR[2] / 2.0 - 0.035), ("B", gx + GARAGE_DOOR[2] / 2.0 + 0.035)):
        make_box(f"Garage_Door_Casing_{nm}", (x, 0.11, 1.07), (0.07, 0.02, 2.14), (0.86, 0.84, 0.78, 1.0))
    make_box("Garage_Door_Casing_Head", (gx, 0.11, 2.115), (GARAGE_DOOR[2] + 0.14, 0.02, 0.07), (0.86, 0.84, 0.78, 1.0))
    make_light_switch("Switch_1", (gx - 0.70, 0.0), axis='X', face_sign=1, z=1.20, aged=True)
    make_box("Key_Hooks", (gx + 0.70, 0.11, 1.45), (0.30, 0.02, 0.08), wood)
    make_box("Key_Hooks_Keys", (gx + 0.66, 0.13, 1.38), (0.04, 0.02, 0.07), (0.70, 0.70, 0.66, 1.0))
    # (the hall is build_hall_2026_11's now, draft 6)


def build_hall_2026_11():
    """THE STAIR HALL (draft 6). Draft 5's note said "nothing in the prose
    climbs a stair here"; it does, in three chapters — "Sweetheart.
    There's a bed downstairs ... Maya goes downstairs" and "He goes
    upstairs to bed" (ch7), "She goes upstairs. The kitchen is full"
    (ch8, up from the basement), "He kisses her cheek. He goes upstairs"
    (ch19). The hall was a 2.4 x 1.3 m stub behind a 1 m slot. It is a
    room now (3.7 x 3.4) behind a 1.8 m cased opening: the flight UP
    climbing west along its S wall into a dark well, THE BASEMENT DOOR
    under the flight's top, ajar, a real flight going down beneath the
    upper one with a bulb at its foot, and the parents' bedroom door,
    shut, on the W wall (night-shift sleep: "by the angle of the bedroom
    door from the hallway", ch13)."""
    import math
    trim = (0.86, 0.84, 0.78, 1.0); oak = (0.56, 0.42, 0.27, 1.0); dark = (0.30, 0.27, 0.24, 1.0)
    riser = (0.88, 0.85, 0.78, 1.0)
    hx = HALL_OPEN[0]
    xc, yc = (HX0 + HX1) / 2.0, HY0 / 2.0
    # the cased opening from the kitchen
    for nm, c in (("A", hx - HALL_CLEAR / 2.0 - CASE / 2.0), ("B", hx + HALL_CLEAR / 2.0 + CASE / 2.0)):
        make_box(f"Hall_Opening_Jamb_{nm}", (c, 0.0, 1.05), (CASE, 0.24, 2.10), trim)
    make_box("Hall_Opening_Head", (hx, 0.0, 2.10 + CASE / 2.0), (HALL_CLEAR + 2 * CASE, 0.24, CASE), trim)
    # floor: all of it but the stairwell under the flight
    make_box("Hall_Floor", (xc, (ST_Y1 - 0.2) / 2.0, -0.01), (HX1 - HX0 + 0.2, -ST_Y1 - 0.2 + 0.0, 0.02), COL_FLOOR)
    make_box("Hall_Floor_Landing", ((HX0 - 0.1 + BD_X0 + 0.42) / 2.0, (HY0 - 0.1 + ST_Y1) / 2.0, -0.01), (BD_X0 + 0.42 - HX0 + 0.1, ST_Y1 - HY0 + 0.1, 0.02), COL_FLOOR)
    make_box("Hall_Floor_Foot", ((ST_FOOT_X + HX1 + 0.1) / 2.0, (HY0 - 0.1 + ST_Y1) / 2.0, -0.01), (HX1 + 0.1 - ST_FOOT_X, ST_Y1 - HY0 + 0.1, 0.02), COL_FLOOR)
    # walls
    make_wall("Hall_Wall_S", (xc, HY0 - 0.10, 0), length=HX1 - HX0 + 0.4, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall("Hall_Wall_W", (HX0 - 0.10, yc, 0), length=-HY0, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall("Hall_Wall_E", (HX1 + 0.10, yc, 0), length=-HY0, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=-1)
    # ceiling, the up-flight's well left open (from the fourth tread on)
    well_x1 = ST_FOOT_X - 3 * ST_RUN
    make_box("Hall_Ceil", (xc, (ST_Y1 - 0.1) / 2.0, CEIL + 0.01), (HX1 - HX0 + 0.2, -ST_Y1 - 0.1, 0.02), (0.92, 0.90, 0.86, 1.0))
    make_box("Hall_Ceil_Foot", ((well_x1 + HX1 + 0.1) / 2.0, (HY0 - 0.1 + ST_Y1) / 2.0, CEIL + 0.01), (HX1 + 0.1 - well_x1, ST_Y1 - HY0 + 0.1, 0.02), (0.92, 0.90, 0.86, 1.0))
    wz = CEIL + 0.02 + 1.30
    make_box("Hall_Well_N", ((HX0 + well_x1) / 2.0, ST_Y1 + 0.05, wz), (well_x1 - HX0, 0.10, 2.60), dark)
    make_box("Hall_Well_E", (well_x1 + 0.05, (HY0 + ST_Y1) / 2.0, wz), (0.10, ST_Y1 - HY0 + 0.2, 2.60), dark)
    make_box("Hall_Well_S", ((HX0 + well_x1) / 2.0, HY0 - 0.10, wz), (well_x1 - HX0 + 0.2, 0.20, 2.60), dark)
    make_box("Hall_Well_W", (HX0 - 0.10, (HY0 + ST_Y1) / 2.0, wz), (0.20, ST_Y1 - HY0 + 0.2, 2.60), dark)
    make_box("Hall_Well_Cap", ((HX0 + well_x1) / 2.0, (HY0 + ST_Y1) / 2.0, CEIL + 2.67), (well_x1 - HX0 + 0.3, ST_Y1 - HY0 + 0.3, 0.10), (0.18, 0.16, 0.15, 1.0))
    # THE FLIGHT UP: thirteen risers climbing west. The first two steps
    # are solid; from the third the flight is a slab on a skirt wall, the
    # basement flight running under it.
    sy = (HY0 + ST_Y1) / 2.0; sw = ST_Y1 - HY0
    for i in range(ST_N - 1):
        top = (i + 1) * ST_RISE
        x = ST_FOOT_X - (i + 0.5) * ST_RUN
        if i < 2:
            make_box(f"Hall_Stair_Step_{i}", (x, sy, (top - 0.03) / 2.0), (ST_RUN, sw, top - 0.03), riser)
        else:
            make_box(f"Hall_Stair_Step_{i}", (x, sy, top - 0.03 - 0.11), (ST_RUN, sw, 0.22), riser)
            if x + ST_RUN / 2.0 > BD_X1 + 0.02:      # the skirt wall, east of the basement door
                x0_ = max(x - ST_RUN / 2.0, BD_X1 + 0.08)
                make_box(f"Hall_Stair_Skirt_{i}", ((x0_ + x + ST_RUN / 2.0) / 2.0, ST_Y1 - 0.04, (top - 0.25) / 2.0), (x + ST_RUN / 2.0 - x0_, 0.08, top - 0.25), PAL_WALL["wall"])
        make_box(f"Hall_Stair_Tread_{i}", (x + 0.012, sy, top - 0.015), (ST_RUN + 0.024, sw, 0.03), oak)
        make_box(f"Hall_Stair_Baluster_{i}", (x, ST_Y1 - 0.04, top + 0.45), (0.03, 0.03, 0.90), riser)
    top_x = ST_FOOT_X - (ST_N - 1) * ST_RUN
    make_box("Hall_Stair_Landing", ((HX0 + top_x) / 2.0, sy, 2.60 - 0.11), (top_x - HX0, sw, 0.22), riser)
    make_box("Hall_Stair_Landing_Top", ((HX0 + top_x) / 2.0 + 0.012, sy, 2.60 - 0.015), (top_x - HX0 + 0.024, sw, 0.03), oak)
    make_box("Hall_Stair_Newel", (ST_FOOT_X + 0.06, ST_Y1 - 0.04, 0.56), (0.10, 0.10, 1.12), oak)
    make_box("Hall_Stair_Newel_Cap", (ST_FOOT_X + 0.06, ST_Y1 - 0.04, 1.14), (0.13, 0.13, 0.04), oak)
    slope = ST_RISE / ST_RUN
    make_tube("Hall_Stair_Rail", [(ST_FOOT_X + 0.06, ST_Y1 - 0.04, 1.00), (top_x, ST_Y1 - 0.04, 1.00 + (ST_FOOT_X + 0.06 - top_x) * slope)], 0.025, oak)
    # THE BASEMENT DOOR, under the flight's top: its frame, the leaf ajar
    # into the hall, the wall over it up to the flight
    bw = BD_X1 - BD_X0
    for nm, c in (("A", BD_X0 - 0.03), ("B", BD_X1 + 0.03)):
        make_box(f"Basement_Doorframe_Jamb_{nm}", (c, ST_Y1 - 0.04, 1.02), (0.06, 0.12, 2.04), trim)
    make_box("Basement_Doorframe_Head", ((BD_X0 + BD_X1) / 2.0, ST_Y1 - 0.04, 2.07), (bw + 0.12, 0.12, 0.06), trim)
    make_box("Hall_Stair_Wall_Over_Door", ((HX0 + BD_X1 + 0.06) / 2.0, ST_Y1 - 0.04, (2.10 + 2.38) / 2.0), (BD_X1 + 0.06 - HX0, 0.08, 0.28), PAL_WALL["wall"])
    # hinged at its EAST jamb and stood well open against the hall, so a lens
    # in the hall looks past its edge down the lit flight (the first try
    # hinged it west: the leaf hid the opening from every angle the hall has)
    a = math.radians(68.0)
    lx_, ly_ = -math.cos(a), math.sin(a)                     # along the leaf, hinge -> free edge
    make_rot_box("Basement_Door", (BD_X1 + lx_ * bw / 2.0, ST_Y1 + ly_ * bw / 2.0, 1.02), (bw - 0.02, 0.04, 2.02), trim, yaw=-a)
    make_cyl("Basement_Door_Knob", (BD_X1 + lx_ * (bw - 0.08) + math.sin(a) * 0.045, ST_Y1 + ly_ * (bw - 0.08) + math.cos(a) * 0.045, 1.00), 0.028, 0.05, (0.62, 0.58, 0.48, 1.0), segments=8, axis='X')
    # THE FLIGHT DOWN, under the upper one: the landing inside the door,
    # thirteen steps falling east, the well's walls, the bulb at the foot
    # (the steps start INSIDE the door's width: with the landing as wide as
    # the door, a lens at the door saw a closet — a floor and a back wall)
    BS_X0 = BD_X0 + 0.42
    for k in range(ST_N):
        z = -(k + 1) * ST_RISE
        x = BS_X0 + (k + 0.5) * ST_RUN
        make_box(f"Basement_Step_{k}", (x, sy, z - 0.03), (ST_RUN, sw, 0.06), (0.36, 0.28, 0.20, 1.0))
        make_box(f"Basement_Riser_{k}", (x - ST_RUN / 2.0 + 0.005, sy, z + ST_RISE / 2.0 - 0.03), (0.01, sw, ST_RISE), dark)
    bx1 = BS_X0 + ST_N * ST_RUN
    depth = ST_N * ST_RISE
    make_box("Basement_Well_N", ((BS_X0 + bx1 + 1.0) / 2.0, ST_Y1 + 0.05, -depth / 2.0 - 0.02), (bx1 + 1.0 - BS_X0, 0.10, depth), dark)
    make_box("Basement_Well_S", ((BS_X0 + bx1 + 1.0) / 2.0, HY0 - 0.05, -depth / 2.0 - 0.02), (bx1 + 1.0 - BS_X0, 0.10, depth), dark)
    # (pass 564) the well's end is the basement bedroom's W wall, its door
    # facing the flight's foot (build_basement_bedroom_2026_12); the corners
    # between the well's side walls and that wall
    for sgn, wy_ in ((-1, HY0 - 0.05), (1, ST_Y1 + 0.05)):
        make_box(f"Basement_Well_Corner_{'S' if sgn < 0 else 'N'}", (bx1 + 1.05, wy_, -depth / 2.0 - 0.02), (0.10, 0.10, depth), dark)
    # the basement's slab, the whole length of the well (the grammar audit
    # reads anything with no floor under it as standing outside the set)
    make_box("Basement_Well_Floor", ((BS_X0 + bx1 + 1.1) / 2.0, sy, -depth - 0.03), (bx1 + 1.1 - BS_X0, sw + 0.2, 0.06), (0.14, 0.13, 0.12, 1.0))
    make_box("Basement_Well_Lid", ((ST_FOOT_X + bx1 + 1.1) / 2.0, sy, -0.10), (bx1 + 1.1 - ST_FOOT_X, sw + 0.2, 0.12), dark)
    blx = bx1 + 0.45
    make_cyl("Basement_Bulb_Socket", (blx, sy, -0.20), 0.02, 0.08, (0.20, 0.18, 0.16, 1.0), segments=8)
    make_cyl("Basement_Bulb", (blx, sy, -0.28), 0.035, 0.08, (1.0, 0.90, 0.66, 1.0), segments=8)
    make_tube("Basement_Handrail", [(BS_X0 + 0.10, HY0 + 0.06, 0.88 - ST_RISE), (bx1 - 0.10, HY0 + 0.06, 0.88 - depth)], 0.02, oak)
    # the parents' bedroom door, shut, on the W wall
    by = -1.25
    make_box("Bedroom_Door_Leaf", (HX0 - 0.02, by, 1.035), (0.04, 0.84, 2.07), trim)
    make_cyl("Bedroom_Door_Knob", (HX0 + 0.03, by - 0.32, 1.0), 0.028, 0.05, (0.62, 0.58, 0.48, 1.0), segments=8, axis='X')
    for nm, y in (("A", by - 0.455), ("B", by + 0.455)):
        make_box(f"Bedroom_Door_Casing_{nm}", (HX0 + 0.01, y, 1.07), (0.02, 0.07, 2.14), trim)
    make_box("Bedroom_Door_Casing_Head", (HX0 + 0.01, by, 2.105), (0.02, 0.98, 0.07), trim)
    # the photo on the stair wall, low on the flight (it hung on the stub's back wall)
    make_box("Hall_Photo", (-0.30, HY0 + 0.012, 2.00), (0.36, 0.02, 0.28), (0.20, 0.16, 0.12, 1.0))
    make_box("Hall_Photo_Image", (-0.30, HY0 + 0.024, 2.00), (0.30, 0.004, 0.22), (0.62, 0.56, 0.46, 1.0))
    # the hall's light, a runner, the switch at the opening
    make_cyl("Hall_Ceiling_Light", (-0.60, -1.20, CEIL - 0.04), 0.15, 0.08, (0.96, 0.90, 0.72, 1.0), segments=12)
    make_box("Hall_Runner", (-0.80, -1.25, 0.006), (2.60, 0.80, 0.008), (0.44, 0.30, 0.24, 1.0))
    make_box("Hall_Runner_Field", (-0.80, -1.25, 0.011), (2.40, 0.60, 0.004), (0.60, 0.46, 0.34, 1.0))
    from _props.detail import make_light_switch
    make_light_switch("Hall_Switch", (HX1 + 0.10, -0.45), axis='Y', face_sign=-1, z=1.20, aged=True)


def build_family_fill():
    """DRAFT 5 · THE FILL: the doubled room read as bare floor. Bill's
    recliner facing the TV, the area rug under the coffee table, a
    bookcase on the W wall, family photos, Daisy's bowls by the counter
    end, the boots and Bill's work jacket by the garage door."""
    wood = (0.52, 0.40, 0.26, 1.0)
    # the area rug (a border round a field)
    make_box("Family_Rug_Border", (-3.0, 2.95, 0.006), (2.90, 2.40, 0.006), (0.40, 0.26, 0.20, 1.0))
    make_box("Family_Rug_Field", (-3.0, 2.95, 0.010), (2.60, 2.10, 0.004), (0.62, 0.46, 0.34, 1.0))
    # Bill's recliner, facing S at the TV
    rx, ry = -4.40, 2.55
    rc = (0.36, 0.30, 0.24, 1.0)
    make_chamfer_box("Recliner_Base", (rx, ry, 0.22), (0.86, 0.86, 0.44), rc)
    make_chamfer_box("Recliner_Back", (rx, ry + 0.36, 0.72), (0.86, 0.16, 0.66), rc)
    for nm, ox in (("W", -0.37), ("E", 0.37)):
        make_chamfer_box(f"Recliner_Arm_{nm}", (rx + ox, ry - 0.02, 0.56), (0.13, 0.80, 0.26), rc)
    make_chamfer_box("Recliner_Cushion", (rx, ry - 0.06, 0.49), (0.60, 0.66, 0.10), (0.42, 0.36, 0.28, 1.0))
    make_box("Recliner_Lever", (rx + 0.445, ry - 0.10, 0.40), (0.02, 0.04, 0.10), (0.20, 0.20, 0.20, 1.0))
    make_box("Recliner_Sentinel", (rx + 0.36, ry + 0.05, 0.705), (0.20, 0.30, 0.02), (0.86, 0.84, 0.78, 1.0))
    # the W-wall bookcase N of the floor lamp
    bx0, by0, by1 = -ROOM_W/2.0 + 0.10, 4.75, 5.75
    make_box("Family_Case_Back", (bx0 + 0.01, (by0 + by1) / 2.0, 0.90), (0.02, by1 - by0, 1.80), wood)
    for nm, y in (("S", by0 + 0.01), ("N", by1 - 0.01)):
        make_box(f"Family_Case_Side_{nm}", (bx0 + 0.18, y, 0.90), (0.34, 0.02, 1.80), wood)
    for si, z in enumerate((0.05, 0.50, 0.95, 1.40, 1.79)):
        make_box(f"Family_Case_Shelf_{si}", (bx0 + 0.18, (by0 + by1) / 2.0, z), (0.34, by1 - by0 - 0.04, 0.025), wood)
    for si, z in enumerate((0.0625, 0.5125, 0.9625, 1.4125)):
        y = by0 + 0.04
        k = 0
        while y < by1 - 0.06:
            t = 0.035 + 0.01 * ((k + si) % 3)
            if si == 3 and k == 4:
                make_box("Family_Case_Trophy", (bx0 + 0.20, y + 0.08, z + 0.12), (0.10, 0.10, 0.24), (0.80, 0.66, 0.30, 1.0))
                y += 0.20
            else:
                h = 0.20 + 0.03 * ((k * 3 + si) % 4)
                make_box(f"Family_Case_Book_{si}_{k}", (bx0 + 0.22, y + t / 2.0, z + h / 2.0), (0.22, t, h), P.SNACK_TINTS[(k + si * 2) % len(P.SNACK_TINTS)])
                y += t + 0.004
            k += 1
    # family photos on the N wall either side of the family-room window
    for k, (x, w, h) in enumerate(((-4.35, 0.40, 0.50), (-1.85, 0.50, 0.40), (-1.30, 0.30, 0.36))):
        make_box(f"Family_Photo_{k}_Frame", (x, ROOM_D - 0.115, 1.62), (w, 0.03, h), (0.30, 0.22, 0.16, 1.0))
        make_box(f"Family_Photo_{k}_Image", (x, ROOM_D - 0.132, 1.62), (w - 0.08, 0.004, h - 0.08), ((0.60, 0.56, 0.48, 1.0), (0.44, 0.52, 0.40, 1.0), (0.66, 0.60, 0.52, 1.0))[k])
    # Daisy's bowls by the counter's W end
    for k, (ox, col) in enumerate(((0.0, (0.66, 0.70, 0.74, 1.0)), (0.26, (0.62, 0.22, 0.18, 1.0)))):
        make_lathe(f"Daisy_Bowl_{k}", (-1.35 + ox, 5.85, 0.0), [(0.0, 0.0), (0.11, 0.0), (0.12, 0.07), (0.10, 0.07), (0.0, 0.02)], col, segments=12)
    make_box("Daisy_Bowl_Mat", (-1.22, 5.85, 0.004), (0.56, 0.32, 0.008), (0.30, 0.34, 0.40, 1.0))
    # the garage door's corner: boots on a tray, Bill's work jacket on a hook
    gx = GARAGE_DOOR[0]
    make_box("Boot_Tray", (gx + 0.80, 0.34, 0.012), (0.60, 0.40, 0.024), (0.16, 0.16, 0.18, 1.0))
    for k, (ox, oy) in enumerate(((-0.14, -0.05), (0.0, -0.05), (0.14, 0.06))):
        make_box(f"Boot_{k}", (gx + 0.80 + ox, 0.34 + oy, 0.105), (0.11, 0.27, 0.16), (0.30, 0.24, 0.18, 1.0))
    make_box("Jacket_Hook", (gx + 0.62, 0.13, 1.70), (0.03, 0.05, 0.03), (0.60, 0.58, 0.52, 1.0))
    make_box("Work_Jacket", (gx + 0.62, 0.17, 1.28), (0.48, 0.06, 0.82), (0.34, 0.38, 0.28, 1.0))


# ── DRAFT 5 · THE BIGGER ROOM (2026-10-09, lore/_SET_DETAIL_PLAYBOOK.md) ──
from _props.plan import shifted
_OLD = dict(ROOM_W=6.0, ROOM_D=5.0)
SH_TF = (2.0, 0.8)      # the table + pendant + table props, the fridge, the E window, the E yard
SH_W = (-2.0, 1.0)      # the couch + Daisy's spot, the plant, the calendar
CASE = 0.08
HALL_CLEAR = 1.80                       # draft 6: a cased opening 1.8 m clear (it was a 1.0 m slot)
HALL_OPEN = (-0.40, (2.10 + CASE) / 2.0, HALL_CLEAR + 2 * CASE, 2.10 + CASE)
# the stair hall (draft 6)
HX0, HX1, HY0 = -3.00, 0.70, -3.50      # its W, E and S faces (the N face is the kitchen's S wall)
ST_FOOT_X, ST_Y1 = 0.30, -2.55          # the up-flight's foot (it climbs WEST along the S wall) and its open side
ST_RISE, ST_RUN, ST_N = 0.20, 0.25, 13
BD_X0, BD_X1 = -2.95, -2.15             # the basement door, under the flight's top
GARAGE_DOOR = (3.70, 1.04, 0.86, 2.08)


def _in(sh):
    return shifted(globals(), sh[0], sh[1], extra=("make_wall_clock", "make_floor_plant", "make_calendar", "make_coffee_pots"), **_OLD)


def build_basement_bedroom_2026_12():
    """THE BASEMENT BEDROOM (pass 564). "Sweetheart. There's a bed
    downstairs. There's a glass of water on the nightstand. There are clean
    clothes on the chair, my old t-shirt, you'll swim in it" (vol6 ch7 n64);
    "made up the bed in the basement ... set out a clean towel and a
    toothbrush still in its package" (n59); "Maya wakes up in the basement.
    The basement is, as Ben had promised, a real bedroom with a real door.
    It has a small high window through which the morning light comes in low
    and yellow. The bed is a queen with a quilt that Maya does not recognize
    ... She puts on the t-shirt and jeans Anita has left on the chair"
    (ch8 n5-8). Those lines played on the kitchen: the house had a basement
    flight and no room at its foot. The room east of the flight's foot, a
    storey down (floor -2.60, ceiling -0.25): carpet, painted walls, the
    door in its W wall (shut), the small high window in the E wall with its
    window well outside, the queen bed against the N wall under the quilt,
    the nightstand with the glass of water and a lamp,
    the chair with the folded t-shirt and jeans, a low dresser with the
    towel and the toothbrush in its package, a rag rug. View
    kowalski_basement (the twin of the morning kitchen; [view:] at ch8 n5,
    back at n9). Draft 2 targets: the door into the flight's foot (the well
    end is a dark wall); the bathroom "at the bottom of the stairs"; the
    quilt's patchwork as hero art (the user generates)."""
    import math
    from _props.furniture import make_bed, make_lamp
    FZ, CZ = -2.60, -0.25
    X0, X1, Y0, Y1 = 2.02, 6.00, -5.40, -0.60          # the room's inside faces
    wall = (0.88, 0.84, 0.76, 1.0)
    base = (0.94, 0.92, 0.86, 1.0)
    carpet = (0.62, 0.56, 0.50, 1.0)
    xc, yc = (X0 + X1) / 2.0, (Y0 + Y1) / 2.0
    W, D = X1 - X0, Y1 - Y0
    H = CZ - FZ
    # the slab, the carpet, the ceiling
    make_box("Basement_Room_Slab", (xc, yc, FZ - 0.05), (W + 0.40, D + 0.40, 0.10), (0.30, 0.29, 0.27, 1.0))
    make_box("Basement_Room_Carpet", (xc, yc, FZ + 0.006), (W, D, 0.012), carpet)
    make_box("Basement_Room_Ceiling", (xc, yc, CZ + 0.05), (W + 0.40, D + 0.40, 0.10), (0.92, 0.91, 0.88, 1.0))
    # walls (boxes: the kit's make_wall stands on z 0)
    make_box("Basement_Room_Wall_W", (X0 - 0.10, yc, FZ + H / 2.0), (0.20, D + 0.40, H), wall)
    make_box("Basement_Room_Wall_N", (xc, Y1 + 0.10, FZ + H / 2.0), (W, 0.20, H), wall)
    make_box("Basement_Room_Wall_S", (xc, Y0 - 0.10, FZ + H / 2.0), (W, 0.20, H), wall)
    # the E wall round the small high window (y -3.40..-2.40, z -0.85..-0.40)
    WY0, WY1, WZ0, WZ1 = -3.40, -2.40, -0.85, -0.40
    make_box("Basement_Room_Wall_E_Low", (X1 + 0.10, yc, (FZ + WZ0) / 2.0), (0.20, D + 0.40, WZ0 - FZ), wall)
    make_box("Basement_Room_Wall_E_High", (X1 + 0.10, yc, (WZ1 + CZ) / 2.0), (0.20, D + 0.40, CZ - WZ1), wall)
    make_box("Basement_Room_Wall_E_S", (X1 + 0.10, (Y0 - 0.20 + WY0) / 2.0, (WZ0 + WZ1) / 2.0), (0.20, WY0 - Y0 + 0.20, WZ1 - WZ0), wall)
    make_box("Basement_Room_Wall_E_N", (X1 + 0.10, (WY1 + Y1 + 0.20) / 2.0, (WZ0 + WZ1) / 2.0), (0.20, Y1 + 0.20 - WY1, WZ1 - WZ0), wall)
    for nm, (bx, by, sx, sy) in (("W", (X0 + 0.008, yc, 0.016, D)), ("E", (X1 - 0.008, yc, 0.016, D)),
                                 ("N", (xc, Y1 - 0.008, W, 0.016)), ("S", (xc, Y0 + 0.008, W, 0.016))):
        make_box(f"Basement_Room_Baseboard_{nm}", (bx, by, FZ + 0.06), (sx, sy, 0.10), base)
    # THE SMALL HIGH WINDOW: a frame in the opening, the glass, a sill; outside,
    # the window well (its corrugated wall, gravel) and the lawn's edge above
    wyc, wzc = (WY0 + WY1) / 2.0, (WZ0 + WZ1) / 2.0
    frame = (0.94, 0.94, 0.92, 1.0)
    for nm, (fy, fz, sy, sz) in (("T", (wyc, WZ1 - 0.02, WY1 - WY0, 0.04)), ("B", (wyc, WZ0 + 0.02, WY1 - WY0, 0.04)),
                                 ("S", (WY0 + 0.02, wzc, 0.04, WZ1 - WZ0)), ("N", (WY1 - 0.02, wzc, 0.04, WZ1 - WZ0)),
                                 ("M", (wyc, wzc, 0.03, WZ1 - WZ0))):
        make_box(f"Basement_Window_Frame_{nm}", (X1 + 0.10, fy, fz), (0.08, sy, sz), frame)
    make_box("Basement_Window_Glass", (X1 + 0.10, wyc, wzc), (0.01, WY1 - WY0 - 0.06, WZ1 - WZ0 - 0.06), (0.86, 0.90, 0.92, 0.12))
    make_box("Basement_Window_Sill", (X1 - 0.04, wyc, WZ0 - 0.015), (0.12, WY1 - WY0 + 0.10, 0.03), frame)
    make_box("Basement_Window_Well_Gravel", (X1 + 0.55, wyc, WZ0 - 0.10), (0.70, 1.50, 0.06), (0.56, 0.52, 0.46, 1.0))
    for k in range(9):
        a = math.pi * (k + 0.5) / 9.0
        make_box(f"Basement_Window_Well_Rib_{k}", (X1 + 0.20 + 0.70 * math.sin(a), wyc - 0.75 * math.cos(a), (WZ0 - 0.07 + 0.10) / 2.0),
                 (0.05, 0.30, 0.10 - (WZ0 - 0.07)), (0.62, 0.64, 0.66, 1.0) if k % 2 else (0.54, 0.56, 0.58, 1.0))
    make_box("Basement_Window_Well_Lawn", (X1 + 2.5, wyc, -0.02), (4.0, 6.0, 0.04), (0.40, 0.54, 0.28, 1.0))
    # THE REAL DOOR, shut, in the W wall (to the flight's foot)
    dy_ = (HY0 + ST_Y1) / 2.0            # on the flight's axis: it opens from the foot
    make_box("Basement_Room_Door", (X0 + 0.02, dy_, FZ + 1.01), (0.04, 0.82, 2.02), (0.92, 0.90, 0.84, 1.0))
    for k, (pz, ph) in enumerate(((FZ + 1.50, 0.80), (FZ + 0.48, 0.70))):
        make_box(f"Basement_Room_Door_Panel_{k}", (X0 + 0.042, dy_, pz), (0.004, 0.62, ph), (0.86, 0.84, 0.78, 1.0))
    make_box("Basement_Room_Door_Casing_Head", (X0 + 0.02, dy_, FZ + 2.07), (0.04, 0.94, 0.08), frame)
    for sgn in (-1, 1):
        make_box(f"Basement_Room_Door_Casing_{sgn:+d}", (X0 + 0.02, dy_ + sgn * 0.45, FZ + 1.03), (0.04, 0.06, 2.06), frame)
    make_cyl("Basement_Room_Door_Knob", (X0 + 0.065, dy_ + 0.32, FZ + 0.98), 0.028, 0.05, (0.72, 0.62, 0.36, 1.0), axis='X', segments=8)
    # the same door from the flight's foot: its other face on the wall's W side
    make_box("Basement_Room_Door_Back", (X0 - 0.22, dy_, FZ + 1.01), (0.04, 0.82, 2.02), (0.92, 0.90, 0.84, 1.0))
    make_cyl("Basement_Room_Door_Back_Knob", (X0 - 0.265, dy_ + 0.32, FZ + 0.98), 0.028, 0.05, (0.72, 0.62, 0.36, 1.0), axis='X', segments=8)
    # THE QUEEN BED against the N wall, slept in: the quilt thrown back
    oak = (0.52, 0.38, 0.24, 1.0)
    quilt = (0.72, 0.46, 0.48, 1.0)
    # (the heap read as a red blob: the quilt laid over the bed, its edge rolled back)
    make_bed("Basement_Bed", 4.05, -1.74, head="+Y", w=1.52, d=2.03, style="frame", frame_col=oak,
             blanket_col=quilt, made=True, z0=FZ)
    # the nightstand, the glass of water, the lamp (off: morning)
    nx, ny = 2.96, -1.02
    make_box("Basement_Nightstand", (nx, ny, FZ + 0.275), (0.46, 0.40, 0.55), oak)
    make_box("Basement_Nightstand_Drawer", (nx, ny - 0.205, FZ + 0.42), (0.38, 0.012, 0.12), (0.44, 0.32, 0.20, 1.0))
    make_cyl("Basement_Water_Glass", (nx + 0.10, ny - 0.08, FZ + 0.55 + 0.055), 0.035, 0.11, (0.84, 0.90, 0.94, 0.35), segments=10)
    make_cyl("Basement_Water", (nx + 0.10, ny - 0.08, FZ + 0.55 + 0.04), 0.031, 0.08, (0.72, 0.84, 0.92, 0.5), segments=10)
    make_lamp("Basement_Nightstand_Lamp", nx - 0.09, ny + 0.07, base_z=FZ + 0.55, h=0.40,
              shade_col=(0.94, 0.90, 0.80, 1.0), body_col=(0.80, 0.78, 0.74, 1.0))
    # THE CHAIR with the clothes Anita left: her old t-shirt, the jeans
    from _props.furniture import make_chair
    cx_, cy_ = 5.30, -3.95
    make_chair("Basement_Chair", cx_, cy_, yaw=math.radians(135), wood=oak, z0=FZ)
    sz_ = FZ + 0.45 + 0.02
    make_chamfer_box("Basement_Chair_Jeans", (cx_, cy_, sz_ + 0.025), (0.30, 0.26, 0.05), (0.26, 0.36, 0.56, 1.0), chamfer=0.012)
    make_chamfer_box("Basement_Chair_Tshirt", (cx_ + 0.01, cy_ + 0.01, sz_ + 0.07), (0.28, 0.24, 0.04), (0.70, 0.72, 0.74, 1.0), chamfer=0.012)
    # the low dresser on the S wall: the clean towel, the toothbrush in its package
    dx_, dyd = 3.30, Y0 + 0.24
    make_box("Basement_Dresser", (dx_, dyd, FZ + 0.40), (1.10, 0.46, 0.80), oak)
    for k in range(3):
        make_box(f"Basement_Dresser_Drawer_{k}", (dx_, dyd + 0.235, FZ + 0.16 + k * 0.24), (1.00, 0.012, 0.20), (0.44, 0.32, 0.20, 1.0))
    top_ = FZ + 0.80
    make_chamfer_box("Basement_Towel", (dx_ - 0.20, dyd + 0.02, top_ + 0.04), (0.34, 0.26, 0.08), (0.62, 0.78, 0.86, 1.0), chamfer=0.02)
    make_box("Basement_Toothbrush_Card", (dx_ + 0.15, dyd + 0.05, top_ + 0.004), (0.06, 0.20, 0.008), (0.94, 0.92, 0.88, 1.0))
    make_box("Basement_Toothbrush_Blister", (dx_ + 0.15, dyd + 0.05, top_ + 0.016), (0.026, 0.17, 0.016), (0.86, 0.90, 0.94, 0.45))
    make_box("Basement_Toothbrush", (dx_ + 0.15, dyd + 0.05, top_ + 0.016), (0.012, 0.15, 0.010), (0.30, 0.52, 0.80, 1.0))
    # a rag rug beside the bed, a flush light on the ceiling (off)
    make_box("Basement_Rug", (3.05, -2.30, FZ + 0.018), (0.80, 1.20, 0.012), (0.56, 0.40, 0.36, 1.0))
    make_cyl("Basement_Ceiling_Light", (xc, yc, CZ - 0.03), 0.16, 0.06, (0.94, 0.92, 0.86, 1.0), segments=12)


def main():
    clear_scene()
    build_shell()
    build_hall_2026_11()
    build_counter()
    build_counter_dressing()
    build_clock()
    build_wear_counter()
    with _in(SH_TF):
        build_table(); build_table_dressing(); build_fridge(); build_window(); build_ceiling_infra()
        build_hero_props_2026_09(); build_table_states_2026_12(); build_wear_table(); build_wear_fridge(); build_eyard()
    with _in(SH_W):
        build_plant(); build_calendar()
    build_hero_props()
    build_daisy_under_table_2026_12()
    build_family_room()
    build_family_fill()
    build_draft4_2026_09()
    build_basement_bedroom_2026_12()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/kowalski_kitchen.glb"))
    print(f"\n[build_kowalski_kitchen] exporting to {out}")
    export_glb(out)

if __name__ == "__main__":
    main()
