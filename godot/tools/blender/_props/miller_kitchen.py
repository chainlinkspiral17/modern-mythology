"""THE MILLER KITCHEN — one room, two locales (2026-10-07).

`miller_kitchen` (vol 6 ch 0 / 11 / many: Mike at the counter at 6:24,
Eileen's cinnamon rolls, the French toast, the kolaches, the jar, the
white sedan at the curb) and `bianca_kitchen_morning` (ch 22 / 23:
Bianca's 4:11 coffee in the dark, the cordless, the stationery, Sammy's
cereal) are one kitchen on Meadowlark Circle. Both were store-kit
template boxes — a formica shop counter, a box fridge, a window that was
a pane on a solid wall, and no window at all over the sink although the
prose looks through one every morning ("The kitchen window faces the
front yard and the cul-de-sac"). Built BIG now (the user, 2026-10-07:
"Don't be afraid to make spaces and floorplans bigger"): a 9 x 7 m open
kitchen in a 2010s planned-community house, opening onto the family room
and the front hall.

From the prose:
  · "She turns on, instead, the small under-cabinet light over the sink"
    — the valance light over the sink window; the cul-de-sac through it,
    Don Geller's porch light across the way ("At five oh-two the porch
    light at the Gellers' across the way comes on").
  · "Her old chair had been at the long side of the table, with Mike
    across from her and Sammy at the head. Since June she has been
    sitting in Mike's chair, which is on the short side near the window."
  · "the green terrycloth robe is on the hook by the back door" ·
    "Sam's father is in the garage" (the lit garage window through the
    east glass) · "The landline never rings" · "they still get the
    Sentinel" · "a voice calls up the stairs" (the front hall's stair).

THE ROOM (blender, +Y north = the street side, z up):
  · N wall: the shaker run on `_props/kitchen_kit` — the French-door
    fridge, the coffee corner, the range under its hood, the double sink
    under the window with the valance light, the dishwasher, the drawer
    run; uppers either side of the window; subway tile.
  · the island with three stools; the breakfast table east under its
    pendant, four chairs (Sammy's head, Bianca's long side, Mike's short
    end by the east window, the guest).
  · E wall: the window (sheers) onto the drive and the garage; the back
    door, the robe on its hook. W wall: the pantry, the wall phone with
    its coiled cord, the calendar, the message board; the doorway to the
    front hall (the stair, the front door, the coat hooks).
  · S: a wide cased opening onto the family room — the sofa's back to the
    kitchen, the coffee table, the armchair, the TV on its console, the
    bookshelf, the floor lamp, the window onto the backyard.

DRAFT 3 (2026-11-10, the backgrounds queue: 800 + 259 lines play here):
the bones the text names and the house lacked — THE MUDROOM and the way to
the garage (ch4, ch3), the garage attached on the street side instead of
across a drive, THE STAIR to the floor above (it stopped 1.7 m up), THE HALL
CLOSET under it (ch5), the drying rack (ch3), the back porch and the wicker
chair outside the back door (ch15), the yard's far edge. Draft 4 targets:
the upstairs landing at the stair's head (it rises into a dark well); the
garage behind its door for ch1 ("Sam's father is in the garage"); the front
door's glass ("Through the front-door glass she can see who is on the
porch", ch22) and a porch beyond it; the family room's evening practicals;
the D2 pass (every wall is one flat tone); the three sideboard photos as
upright frames so they can take pictures; a mudroom window.

Draft 2 of both locales (2026-10-07). Its draft 3 targets were: the upstairs landing seen from
the stair's foot; the family room's evening practicals; Sammy's school
things on the island; the sedan's two silhouettes.
"""
import math

from .geometry import make_box, make_cyl, make_chamfer_box, make_taper_cyl, make_lathe, make_rot_box, make_blob, make_tube
from .structure import make_floor, make_ceiling, make_crown_molding, make_wall, make_wall_with_openings, make_window
from .decor import make_wall_clock, make_calendar
from .detail import make_wall_outlet, make_light_switch, make_traffic_wear, make_floor_stain, make_scuff_band, make_cord_run
from . import kitchen_kit as KK
from .objects import make_smartphone

X0, X1, Y0, Y1 = -4.5, 4.5, 0.0, 7.0
XW, XE, YS, YN = -4.4, 4.4, 0.1, 6.9
CEIL = 2.75
FR_Y = -5.0                                   # the family room's south wall line
HALL_X = -6.6                                 # the front hall's west wall line
TOP_Z = 0.98
TX, TY = 2.70, 3.40                           # the breakfast table
IX, IY = -1.20, 4.60                          # the island
SINK_X, RANGE_X, FRIDGE_X = -0.60, -2.30, -3.93
WIN_N = (SINK_X, 1.55, 1.50, 1.05)            # the sink window: x, z, w, h
WIN_E = (3.40, 1.55, 1.60, 1.15)              # the east window: y, z, w, h
DOOR_E_Y = 0.95
DOOR_HALL_Y = 1.60
MUD_DOOR_Y = 5.30                             # the doorway to the mudroom (2026-11-10)
MUD_X1, MUD_Y0 = 6.8, 4.2                     # the mudroom's E and S wall lines (its N wall is the house's, Y1)

PAL = {"wall": (0.93, 0.90, 0.82, 1.0), "baseboard": (0.92, 0.91, 0.87, 1.0)}
PAL_FR = {"wall": (0.82, 0.80, 0.72, 1.0), "baseboard": (0.92, 0.91, 0.87, 1.0)}
OAK = (0.62, 0.46, 0.30, 1.0)
OAK_DK = (0.42, 0.30, 0.20, 1.0)
WOOD_FLOOR = (0.66, 0.50, 0.34, 1.0)
TRIM = (0.94, 0.93, 0.89, 1.0)
STEEL = (0.62, 0.63, 0.64, 1.0)
PAPER = (0.93, 0.91, 0.85, 1.0)
FABRIC = (0.46, 0.50, 0.54, 1.0)


# ── the shell: kitchen, family room, front hall ────────────────────
def build_shell():
    make_floor("Floor", ((HALL_X + X1) / 2.0, (FR_Y + Y1) / 2.0, 0.0), size_x=X1 - HALL_X + 0.4, size_y=Y1 - FR_Y + 0.4,
               palette={"vinyl": WOOD_FLOOR, "seam": (0.48, 0.36, 0.24, 1.0)})
    # kitchen
    make_wall_with_openings("Wall_N", (0.0, Y1, 0), length=X1 - X0 + 0.4, height=CEIL, axis='X', palette=PAL,
                            baseboard_face_sign=-1, openings=[(WIN_N[0], WIN_N[1], WIN_N[2], WIN_N[3])])
    make_wall_with_openings("Wall_E", (X1, (Y0 + Y1) / 2.0, 0), length=Y1 - Y0 + 0.4, height=CEIL, axis='Y', palette=PAL,
                            baseboard_face_sign=-1, openings=[(WIN_E[0], WIN_E[1], WIN_E[2], WIN_E[3]), (DOOR_E_Y, 1.04, 0.90, 2.08),
                                                              (MUD_DOOR_Y, 1.05, 0.90, 2.10)])
    make_wall_with_openings("Wall_W", (X0, (Y0 + Y1) / 2.0, 0), length=Y1 - Y0 + 0.4, height=CEIL, axis='Y', palette=PAL,
                            baseboard_face_sign=+1, openings=[(DOOR_HALL_Y, 1.05, 0.90, 2.10)])
    make_wall_with_openings("Wall_S", (0.0, Y0, 0), length=X1 - X0 + 0.4, height=CEIL, axis='X', palette=PAL,
                            baseboard_face_sign=+1, openings=[(0.50, 1.15, 5.00, 2.30)])
    # family room
    make_wall_with_openings("FR_Wall_S", (0.0, FR_Y, 0), length=X1 - X0 + 0.4, height=CEIL, axis='X', palette=PAL_FR,
                            baseboard_face_sign=+1, openings=[(-2.40, 1.55, 1.80, 1.30)])
    make_wall("FR_Wall_E", (X1, FR_Y / 2.0, 0), length=-FR_Y, height=CEIL, axis='Y', palette=PAL_FR, baseboard_face_sign=-1)
    make_wall("FR_Wall_W", (X0, FR_Y / 2.0, 0), length=-FR_Y, height=CEIL, axis='Y', palette=PAL_FR, baseboard_face_sign=+1)
    # the front hall, west of the kitchen: the stair, the front door at its north end
    make_wall("Hall_Wall_W", (HALL_X, (FR_Y + Y1) / 2.0, 0), length=Y1 - FR_Y + 0.4, height=CEIL, axis='Y', palette=PAL_FR,
              baseboard_face_sign=+1)
    make_wall_with_openings("Hall_Wall_N", ((HALL_X + X0) / 2.0, Y1, 0), length=X0 - HALL_X, height=CEIL, axis='X',
                            palette=PAL_FR, baseboard_face_sign=-1, openings=[(-5.55, 1.04, 0.95, 2.08)])
    make_wall("Hall_Wall_S", ((HALL_X + X0) / 2.0, FR_Y, 0), length=X0 - HALL_X, height=CEIL, axis='X', palette=PAL_FR,
              baseboard_face_sign=+1)
    make_ceiling("Ceil", ((HALL_X + X1) / 2.0, (FR_Y + Y1) / 2.0, CEIL), size_x=X1 - HALL_X + 0.4, size_y=Y1 - FR_Y + 0.4,
                 with_grid=False, palette={"tile": (0.96, 0.95, 0.92, 1.0)})
    for nm, ax, length, wx, wy in (("Crown_N", 'X', X1 - X0, 0.0, YN), ("Crown_E", 'Y', Y1 - Y0, XE, 3.5)):
        make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax, ceil_z=CEIL, palette={"wood": TRIM})
    # trim: the cased opening to the family room, the hall doorway, the back door
    for sgn in (-1, 1):
        make_box(f"FR_Opening_Casing_{'W' if sgn < 0 else 'E'}", (0.50 + sgn * 2.54, YS + 0.01, 1.15), (0.08, 0.02, 2.30), TRIM)
    make_box("FR_Opening_Casing_Head", (0.50, YS + 0.01, 2.34), (5.16, 0.02, 0.10), TRIM)
    for sgn in (-1, 1):
        make_box(f"Hall_Doorway_Casing_{'S' if sgn < 0 else 'N'}", (XW + 0.01, DOOR_HALL_Y + sgn * 0.49, 1.06), (0.02, 0.08, 2.12), TRIM)
        make_box(f"Back_Door_Casing_{'S' if sgn < 0 else 'N'}", (XE - 0.01, DOOR_E_Y + sgn * 0.49, 1.06), (0.02, 0.08, 2.12), TRIM)
    make_box("Hall_Doorway_Casing_Head", (XW + 0.01, DOOR_HALL_Y, 2.15), (0.02, 1.06, 0.10), TRIM)
    make_box("Back_Door_Casing_Head", (XE - 0.01, DOOR_E_Y, 2.13), (0.02, 1.06, 0.10), TRIM)
    # (2026-11-10) the back door's light is GLASS: the leaf was a solid slab
    # with a grey pane laid on it, and the back porch ("Bianca is at the back
    # porch with the wicker chair ... looks up when Sam comes in", ch15) could
    # not be seen from the kitchen. A lower panel, two stiles and a top rail
    # round a pane LocaleGlass makes clear.
    door_col = (0.92, 0.91, 0.87, 1.0)
    make_box("Back_Door", (X1, DOOR_E_Y, 0.605), (0.05, 0.86, 1.19), door_col)                    # z 0.01 .. 1.20
    make_box("Back_Door_Rail_Top", (X1, DOOR_E_Y, 1.985), (0.05, 0.86, 0.17), door_col)            # z 1.90 .. 2.07
    for sgn in (-1, 1):
        make_box(f"Back_Door_Stile_{sgn:+d}", (X1, DOOR_E_Y + sgn * 0.34, 1.55), (0.05, 0.18, 0.70), door_col)
    make_box("Back_Door_Glass", (X1, DOOR_E_Y, 1.55), (0.006, 0.50, 0.70), (0.62, 0.70, 0.74, 0.28))   # (pass 486) named glass: the gates see through it, as the render does
    make_cyl("Back_Door_Knob", (X1 - 0.045, DOOR_E_Y - 0.33, 1.00), 0.028, 0.04, (0.70, 0.66, 0.58, 1.0), axis='X', segments=8)
    # THE GREEN TERRYCLOTH ROBE on its hook by the back door
    make_cyl("Robe_Hook", (XE - 0.03, DOOR_E_Y + 0.80, 1.62), 0.015, 0.06, (0.30, 0.28, 0.26, 1.0), axis='X', segments=6)
    make_box("Green_Robe", (XE - 0.09, DOOR_E_Y + 0.80, 1.18), (0.10, 0.34, 0.86), (0.30, 0.52, 0.36, 1.0))
    make_box("Green_Robe_Collar", (XE - 0.10, DOOR_E_Y + 0.80, 1.585), (0.12, 0.22, 0.06), (0.26, 0.46, 0.32, 1.0))
    make_box("Green_Robe_Belt", (XE - 0.145, DOOR_E_Y + 0.80, 1.05), (0.012, 0.30, 0.05), (0.26, 0.46, 0.32, 1.0))
    make_light_switch("Switch_Hall", (X0, DOOR_HALL_Y + 0.62), axis='Y', face_sign=1, z=1.20)
    make_light_switch("Switch_Back", (X1, DOOR_E_Y - 0.62), axis='Y', face_sign=-1, z=1.20)
    make_light_switch("Switch_FR", (-2.20, Y0), axis='X', face_sign=1, z=1.20)


# ── the north run on the kitchen kit ───────────────────────────────
def build_north_run():
    KK.fridge("Fridge", FRIDGE_X, YN, width=0.86, height=1.78)
    for k, (dx, z, w, h, col) in enumerate(((-0.12, 1.42, 0.10, 0.14, (0.42, 0.50, 0.66, 1.0)), (0.10, 1.48, 0.09, 0.09, (0.86, 0.74, 0.62, 1.0)),
                                            (0.00, 1.20, 0.20, 0.27, (0.98, 0.96, 0.90, 1.0)), (-0.14, 0.95, 0.16, 0.22, (0.92, 0.90, 0.86, 1.0)))):
        make_box(f"Fridge_Magnet_Paper_{k}", (FRIDGE_X + dx, YN - 0.74 - 0.042, z), (w, 0.003, h), col)
    KK.upper_run("Upper_Fridge", FRIDGE_X - 0.43, FRIDGE_X + 0.43, YN, z0=1.86, z1=2.36)
    gaps = [(RANGE_X - 0.38, RANGE_X + 0.38), (0.20, 0.80)]
    KK.base_run("Counter_N", -3.48, 1.90, YN, depth=0.62, top_z=TOP_Z, gaps=gaps)
    make_box("Counter_N_DW_Top", (0.50, YN - 0.31 - 0.0125, TOP_Z - 0.02), (0.60, 0.645, 0.04), KK.QUARTZ)
    KK.dishwasher("Dishwasher", 0.50, YN - 0.62, TOP_Z, width=0.60)
    KK.range_("Range", RANGE_X, YN, TOP_Z, width=0.76)
    KK.sink("Sink", SINK_X, YN, TOP_Z)
    # backsplash: full height either side, to the sill under the window
    sill = WIN_N[1] - WIN_N[3] / 2.0
    wx0, wx1 = WIN_N[0] - WIN_N[2] / 2.0, WIN_N[0] + WIN_N[2] / 2.0
    KK.backsplash("Backsplash_W", -3.48, wx0, YN, TOP_Z, 1.46)
    KK.backsplash("Backsplash_Sink", wx0, wx1, YN, TOP_Z, sill)
    KK.backsplash("Backsplash_E", wx1, 1.90, YN, TOP_Z, 1.46)
    # uppers either side of the window, the hood over the range
    KK.upper_run("Upper_W", -3.48, RANGE_X - 0.40, YN)
    KK.upper_run("Upper_Mid", RANGE_X + 0.40, wx0 - 0.08, YN)
    KK.upper_run("Upper_E", wx1 + 0.08, 1.90, YN)
    make_box("Range_Hood", (RANGE_X, YN - 0.24, 1.68), (0.78, 0.48, 0.16), KK.STAINLESS)
    make_box("Range_Hood_Chimney", (RANGE_X, YN - 0.14, (1.76 + CEIL) / 2.0), (0.36, 0.28, CEIL - 1.76), KK.STAINLESS)
    make_box("Range_Hood_Lamp_Lens", (RANGE_X + 0.20, YN - 0.30, 1.598), (0.12, 0.08, 0.004), (0.98, 0.92, 0.72, 1.0))
    # the sink window: frame, sill, the valance with THE LIGHT OVER THE SINK
    make_window("Sink_Window", (WIN_N[0], YN, WIN_N[1]), width=WIN_N[2], height=WIN_N[3], see_through=True,
                palette={"frame": TRIM})
    make_box("Sink_Window_Sill", (WIN_N[0], YN - 0.08, sill - 0.015), (WIN_N[2] + 0.20, 0.16, 0.03), TRIM)
    make_box("Sink_Valance", (WIN_N[0], YN - 0.15, 2.20), (WIN_N[2] + 0.24, 0.30, 0.18), KK.WHITE_SHAKER)
    make_box("UnderCab_Light", (WIN_N[0], YN - 0.20, 2.104), (WIN_N[2], 0.05, 0.012), (0.98, 0.92, 0.74, 1.0))
    for k, (dx, col) in enumerate(((-0.45, (0.40, 0.56, 0.36, 1.0)), (0.40, (0.86, 0.30, 0.24, 1.0)))):
        make_taper_cyl(f"Sink_Window_Sill_Pot_{k}", (WIN_N[0] + dx, YN - 0.08, sill + 0.05), 0.045, 0.06, 0.10, (0.70, 0.40, 0.26, 1.0), segments=8)
        make_blob(f"Sink_Window_Sill_Pot_{k}_Leaves", (WIN_N[0] + dx, YN - 0.08, sill + 0.15), 0.07, col, noise=0.25, seed=k)
    # the coffee corner and the counter's working things
    # THE COFFEE MAKER (pass 496): "At five forty-seven she gets up and starts
    # the second pot" (ch11) framed a black block — the carafe was a solid
    # brown lathe lost in its shadow. A drip machine: the base and its
    # warming plate, the reservoir tower with a water window, the hood over
    # the carafe, a glass carafe with coffee in it, its lid and handle, the
    # switch and the red power light.
    CMX, CMY = -3.15, YN - 0.30
    CM_BLACK = (0.10, 0.10, 0.11, 1.0)
    make_box("Coffee_Maker_Base", (CMX, YN - 0.25, TOP_Z + 0.0175), (0.24, 0.26, 0.035), CM_BLACK)
    make_cyl("Coffee_Maker_Warming_Plate", (CMX, CMY, TOP_Z + 0.038), 0.075, 0.006, (0.52, 0.52, 0.54, 1.0), segments=12)
    make_box("Coffee_Maker_Body", (CMX, YN - 0.12, TOP_Z + 0.18), (0.24, 0.12, 0.36), CM_BLACK)
    make_box("Coffee_Maker_Water_Window", (CMX + 0.1215, YN - 0.12, TOP_Z + 0.17), (0.004, 0.06, 0.20), (0.62, 0.70, 0.76, 1.0))
    make_box("Coffee_Maker_Hood", (CMX, YN - 0.235, TOP_Z + 0.33), (0.24, 0.23, 0.07), CM_BLACK)
    make_box("Coffee_Maker_Hood_Trim", (CMX, YN - 0.3515, TOP_Z + 0.33), (0.24, 0.003, 0.012), (0.62, 0.62, 0.64, 1.0))
    make_lathe("Coffee_Maker_Carafe", (CMX, CMY, TOP_Z + 0.041), [(0.07, 0.0), (0.08, 0.05), (0.072, 0.11), (0.055, 0.14), (0.06, 0.16), (0.0, 0.16)],
               (0.74, 0.76, 0.78, 0.40), segments=14)
    make_lathe("Coffee_Maker_Carafe_Coffee", (CMX, CMY, TOP_Z + 0.044), [(0.066, 0.0), (0.075, 0.03), (0.0, 0.03)],
               (0.20, 0.11, 0.06, 1.0), segments=14)
    make_cyl("Coffee_Maker_Carafe_Band", (CMX, CMY, TOP_Z + 0.172), 0.058, 0.02, CM_BLACK, segments=12)
    make_cyl("Coffee_Maker_Carafe_Lid", (CMX, CMY, TOP_Z + 0.204), 0.052, 0.012, CM_BLACK, segments=12)
    make_box("Coffee_Maker_Carafe_Handle", (CMX + 0.092, CMY, TOP_Z + 0.135), (0.02, 0.03, 0.10), CM_BLACK)
    make_box("Coffee_Maker_Switch", (CMX + 0.035, YN - 0.3815, TOP_Z + 0.018), (0.03, 0.003, 0.02), (0.22, 0.22, 0.24, 1.0))
    make_box("Coffee_Maker_Power_Light", (CMX + 0.08, YN - 0.3815, TOP_Z + 0.018), (0.012, 0.003, 0.012), (1.0, 0.20, 0.12, 1.0))
    make_box("Coffee_Canister", (-2.90, YN - 0.15, TOP_Z + 0.10), (0.12, 0.12, 0.20), (0.86, 0.84, 0.80, 1.0))
    # the morning paper, folded on the island's west end behind the coffee
    # corner ("He crosses to the coffee pot. He pours a mug. He looks at the
    # paper." — vol6 ch3; 2026-11-04. First try sat on the range's cooktop.)
    make_box("Newspaper" + _ft("miller_kitchen_ch3"), (-1.75, 4.45, 0.98 + 0.012), (0.30, 0.18, 0.024), (0.84, 0.82, 0.76, 1.0))
    make_box("Newspaper_Masthead" + _ft("miller_kitchen_ch3"), (-1.75, 4.51, 0.98 + 0.0245), (0.26, 0.03, 0.001), (0.18, 0.18, 0.20, 1.0))
    make_box("Newspaper_Photo" + _ft("miller_kitchen_ch3"), (-1.80, 4.42, 0.98 + 0.0245), (0.10, 0.07, 0.001), (0.36, 0.34, 0.32, 1.0))
    for ci in range(4):
        make_box(f"Newspaper_Column_{ci}" + _ft("miller_kitchen_ch3"), (-1.66, 4.44 - ci * 0.02, 0.98 + 0.0245), (0.12, 0.004, 0.001), (0.50, 0.48, 0.46, 1.0))
    make_box("Microwave", (1.35, YN - 0.24, TOP_Z + 0.16), (0.52, 0.38, 0.32), KK.STAINLESS)
    make_box("Microwave_Door", (1.29, YN - 0.435, TOP_Z + 0.16), (0.38, 0.01, 0.26), (0.12, 0.12, 0.14, 1.0))
    make_box("Paper_Towel_Base", (0.05, YN - 0.20, TOP_Z + 0.006), (0.14, 0.14, 0.012), STEEL)
    make_cyl("Paper_Towel_Roll", (0.05, YN - 0.20, TOP_Z + 0.14), 0.06, 0.26, (0.96, 0.94, 0.90, 1.0), segments=10)
    make_box("Dish_Soap", (SINK_X + 0.36, YN - 0.08, TOP_Z + 0.09), (0.05, 0.035, 0.18), (0.30, 0.62, 0.40, 1.0))
    # THE DRYING RACK (2026-11-10): "She clears her bowl. She puts it in the
    # drying rack next to her father's mug" (ch3) — there was no rack
    rx, ry = 0.42, YN - 0.32
    make_box("Drying_Rack_Tray", (rx, ry, TOP_Z + 0.006), (0.40, 0.30, 0.012), (0.80, 0.80, 0.78, 1.0))
    for k, dy in enumerate((-0.13, 0.13)):
        make_tube(f"Drying_Rack_Rail_{k}", [(rx - 0.19, ry + dy, TOP_Z + 0.012), (rx - 0.19, ry + dy, TOP_Z + 0.085),
                                            (rx + 0.19, ry + dy, TOP_Z + 0.085), (rx + 0.19, ry + dy, TOP_Z + 0.012)], 0.005, STEEL, segments=5)
    for k in range(5):
        make_box(f"Drying_Rack_Wire_{k}", (rx - 0.16 + k * 0.045, ry, TOP_Z + 0.050), (0.004, 0.26, 0.070), STEEL)
    make_box("Fruit_Bowl_Counter_Base", (1.00, YN - 0.30, TOP_Z + 0.005), (0.01, 0.01, 0.01), (0.90, 0.88, 0.84, 1.0))
    make_taper_cyl("Fruit_Bowl_Counter", (0.95, YN - 0.30, TOP_Z + 0.04), 0.07, 0.14, 0.08, (0.88, 0.86, 0.80, 1.0), segments=12)
    for k, (fx, fy, col) in enumerate(((-0.04, 0.0, (0.94, 0.70, 0.20, 1.0)), (0.05, 0.03, (0.80, 0.20, 0.18, 1.0)), (0.0, -0.05, (0.56, 0.70, 0.26, 1.0)))):
        make_blob(f"Fruit_Counter_{k}", (0.95 + fx, YN - 0.30 + fy, TOP_Z + 0.10), 0.04, col, noise=0.1, seed=k + 30)
    make_wall_outlet("Outlet_Counter_W", (-2.85, Y1), axis='X', face_sign=-1, z=1.12)
    make_wall_outlet("Outlet_Counter_E", (1.55, Y1), axis='X', face_sign=-1, z=1.12)


# ── the island, the table, the chairs ─────────────────────────────
def build_island_and_table():
    w, d = 2.60, 1.00
    make_box("Island_Kick", (IX, IY + 0.05, 0.05), (w - 0.10, d - 0.10, 0.10), (0.20, 0.20, 0.20, 1.0))
    make_box("Island_Carcass", (IX, IY + 0.12, 0.52), (w, d - 0.24, 0.84), (0.30, 0.38, 0.46, 1.0))
    for k in range(4):
        dx = IX - w / 2.0 + w / 8.0 + k * w / 4.0
        make_box(f"Island_Door_{k}", (dx, IY + 0.12 + (d - 0.24) / 2.0 + 0.009, 0.42), (w / 4.0 - 0.012, 0.018, 0.58), (0.30, 0.38, 0.46, 1.0))
        make_box(f"Island_Door_{k}_Pull", (dx + 0.12 * (1 if k % 2 else -1), IY + 0.12 + (d - 0.24) / 2.0 + 0.026, 0.58),
                 (0.012, 0.016, 0.12), KK.NICKEL)
    make_box("Island_Top", (IX, IY, 0.96), (w + 0.06, d + 0.06, 0.04), KK.QUARTZ)
    for k in range(3):
        sx = IX - 0.80 + k * 0.80
        sy = IY - d / 2.0 - 0.30
        make_cyl(f"Island_Stool_{k}_Seat", (sx, sy, 0.66), 0.19, 0.05, OAK, segments=12)
        for e, (lx, ly) in enumerate(((-0.13, -0.13), (0.13, -0.13), (-0.13, 0.13), (0.13, 0.13))):
            make_rot_box(f"Island_Stool_{k}_Leg_{e}", (sx + lx, sy + ly, 0.32), (0.03, 0.03, 0.64), OAK_DK, roll=lx * 0.3, pitch=-ly * 0.3)
        make_box(f"Island_Stool_{k}_Ring", (sx, sy, 0.24), (0.30, 0.30, 0.02), OAK_DK)
        make_box(f"Island_Stool_{k}_Back", (sx, sy - 0.17, 0.88), (0.34, 0.04, 0.40), OAK)
    # the breakfast table: rectangular, the seating motif is its long and short sides
    make_box("Table_Top", (TX, TY, 0.745), (1.60, 0.95, 0.05), OAK)
    make_box("Table_Apron", (TX, TY, 0.67), (1.48, 0.83, 0.10), OAK_DK)
    for li, (lx, ly) in enumerate(((-0.70, -0.38), (0.70, -0.38), (-0.70, 0.38), (0.70, 0.38))):
        make_taper_cyl(f"Table_Leg_{li}", (TX + lx, TY + ly, 0.31), 0.03, 0.025, 0.62, OAK_DK, segments=8)
    chairs = (("Chair_Head_Sammy", TX - 1.12, TY, "-X"), ("Chair_Long_Bianca", TX, TY - 0.90, "-Y"),
              ("Chair_Short_Mike", TX + 1.12, TY, "+X"), ("Chair_Long_Guest", TX, TY + 0.90, "+Y"))
    for nm, cx, cy, back in chairs:
        make_box(f"{nm}_Seat", (cx, cy, 0.45), (0.44, 0.44, 0.04), OAK)
        for li, (lx, ly) in enumerate(((-0.18, -0.18), (0.18, -0.18), (-0.18, 0.18), (0.18, 0.18))):
            make_taper_cyl(f"{nm}_Leg_{li}", (cx + lx, cy + ly, 0.215), 0.02, 0.016, 0.43, OAK_DK, segments=6)
        bx = {"-X": -0.20, "+X": 0.20}.get(back, 0.0)
        by = {"-Y": -0.20, "+Y": 0.20}.get(back, 0.0)
        sz = (0.04, 0.42, 0.56) if bx else (0.42, 0.04, 0.56)
        make_box(f"{nm}_Back", (cx + bx, cy + by, 0.75), sz, OAK)
        make_box(f"{nm}_Cushion", (cx, cy, 0.48), (0.38, 0.38, 0.03), (0.70, 0.66, 0.56, 1.0))
    make_box("Table_Runner", (TX, TY, 0.7715), (1.20, 0.28, 0.003), (0.62, 0.30, 0.24, 1.0))
    make_taper_cyl("Table_Napkin_Holder", (TX - 0.45, TY + 0.10, 0.80), 0.05, 0.05, 0.05, OAK_DK, segments=6)


# ── the west wall and the front hall ──────────────────────────────
def build_west_and_hall():
    # the pantry door, the wall phone, the calendar, the message board
    make_box("Pantry_Door", (XW + 0.025, 4.60, 1.04), (0.05, 0.80, 2.06), KK.WHITE_SHAKER)
    make_cyl("Pantry_Knob", (XW + 0.07, 4.30, 1.00), 0.025, 0.04, KK.NICKEL, axis='X', segments=8)
    for sgn in (-1, 1):
        make_box(f"Pantry_Casing_{sgn:+d}", (XW + 0.01, 4.60 + sgn * 0.44, 1.06), (0.02, 0.08, 2.12), TRIM)
    # (pass 470) "the phone in the kitchen rings. It is the landline": a beige
    # box on a beige wall read as a light switch. An almond wall phone with
    # the handset hung in its cradle, the keypad below it, the coiled cord
    # looping down — its body two shades off the wall, the keys dark
    alm, alm_dk, key = (0.95, 0.93, 0.86, 1.0), (0.84, 0.81, 0.72, 1.0), (0.32, 0.30, 0.28, 1.0)
    px, py, pz = XW, 3.40, 1.42
    make_box("Phone_Wall_Base", (px + 0.030, py, pz - 0.02), (0.060, 0.110, 0.300), alm)
    make_box("Phone_Wall_Handset", (px + 0.082, py, pz + 0.045), (0.045, 0.052, 0.170), alm_dk)
    for nm, dz in (("Ear", 0.115), ("Mouth", -0.025)):
        make_box(f"Phone_Wall_Handset_{nm}", (px + 0.088, py, pz + dz), (0.055, 0.070, 0.055), alm_dk)
    make_box("Phone_Wall_Cradle", (px + 0.066, py, pz + 0.150), (0.030, 0.080, 0.020), alm_dk)
    make_box("Phone_Wall_Dial", (px + 0.061, py, pz - 0.115), (0.004, 0.080, 0.090), alm_dk)
    for r in range(4):
        for c in range(3):
            make_box(f"Phone_Wall_Key_{r}_{c}", (px + 0.064, py - 0.024 + c * 0.024, pz - 0.083 - r * 0.021), (0.006, 0.016, 0.014), key)
    # (pass 475) the coiled cord as ONE coil, from the handset's mouthpiece
    # down in a loop and back up into the base (six 3 cm blocks with 1.5 cm
    # gaps between them hung in the air)
    cpts = []
    NC = 64
    for ci in range(NC + 1):
        t = ci / NC
        if t < 0.45:                       # down from the mouthpiece
            u = t / 0.45
            cx, cz = px + 0.080, (pz - 0.052) + u * (-0.24)
        elif t < 0.60:                     # round the bottom of the loop
            u = (t - 0.45) / 0.15
            a_ = math.pi * u
            cx, cz = px + 0.0575 + 0.0225 * math.cos(a_), (pz - 0.292) - 0.03 * math.sin(a_)
        else:                              # back up into the base's underside
            u = (t - 0.60) / 0.40
            cx, cz = px + 0.035, (pz - 0.292) + u * 0.125
        ang = ci * 1.25
        cpts.append((cx + 0.008 * math.cos(ang), py + 0.010 * math.sin(ang), cz))
    make_tube("Phone_Wall_Cord", cpts, 0.0035, alm_dk, segments=5)
    make_box("Wear_Phone_HandPatch", (XW + 0.005, py, 1.28), (0.01, 0.16, 0.14), (0.86, 0.83, 0.75, 1.0))
    make_box("PhoneJack_Plate", (XW + 0.006, py, 0.42), (0.012, 0.07, 0.11), (0.82, 0.79, 0.72, 1.0))
    make_calendar("Calendar", (XW + 0.003, 2.55, 1.60))
    make_box("Message_Board", (XW + 0.012, 5.70, 1.50), (0.024, 0.80, 0.60), (0.66, 0.52, 0.36, 1.0))
    for k, (dy, dz, w, h, col) in enumerate(((-0.25, 0.12, 0.18, 0.24, PAPER), (0.02, 0.15, 0.20, 0.14, (0.96, 0.86, 0.50, 1.0)),
                                             (0.24, 0.08, 0.16, 0.22, (0.86, 0.90, 0.96, 1.0)), (-0.10, -0.15, 0.24, 0.16, PAPER),
                                             (0.20, -0.16, 0.14, 0.10, (0.62, 0.74, 0.86, 1.0)))):
        make_box(f"Message_Board_Paper_{k}", (XW + 0.026, 5.70 + dy, 1.50 + dz), (0.004, w, h), col)
    make_box("Key_Hooks", (XW + 0.015, DOOR_HALL_Y + 0.75, 1.45), (0.03, 0.30, 0.06), OAK)
    # THE FRONT HALL: the stair rising south, the front door at the north end, coat hooks
    hx = (HALL_X + X0) / 2.0
    make_box("Hall_Runner", (hx, 2.5, 0.004), (0.90, 6.0, 0.008), (0.40, 0.24, 0.20, 1.0))
    make_box("Front_Door", (-5.55, Y1 - 0.025, 1.04), (0.92, 0.05, 2.06), (0.30, 0.22, 0.18, 1.0))
    for k, (dx, dz) in enumerate(((-0.20, 1.50), (0.20, 1.50), (-0.20, 0.55), (0.20, 0.55))):
        make_box(f"Front_Door_Panel_{k}", (-5.55 + dx, Y1 - 0.054, dz), (0.30, 0.008, 0.70 if dz > 1 else 0.60), (0.24, 0.18, 0.15, 1.0))
    make_cyl("Front_Door_Knob", (-5.55 + 0.36, Y1 - 0.07, 1.00), 0.028, 0.04, (0.80, 0.66, 0.34, 1.0), axis='Y', segments=8)
    make_box("Hall_Coat_Rail", (HALL_X + 0.115, 5.40, 1.65), (0.03, 0.90, 0.08), OAK_DK)
    for k, col in enumerate(((0.30, 0.34, 0.42, 1.0), (0.62, 0.46, 0.30, 1.0), (0.24, 0.24, 0.26, 1.0))):
        make_box(f"Hall_Coat_{k}", (HALL_X + 0.18, 5.10 + k * 0.30, 1.22), (0.12, 0.26, 0.80), col)
    # (2026-11-10) THE STAIR REACHES THE FLOOR ABOVE. It was nine risers that
    # stopped 1.7 m up under a flat ceiling, a level bar for a handrail and
    # balusters that went negative — and the text lives on this stair ("He
    # comes downstairs at 07:14", "The sound of feet on the floor above",
    # "a voice calls up the stairs"). Fifteen risers of 18.3 cm on a 27 cm
    # going, the rail raked with them up to the ceiling, the well a dark
    # opening over the upper flight; and under the upper flight THE HALL
    # CLOSET ("the album in the hall closet", ch5).
    RISE, GOING, NST = CEIL / 15.0, 0.27, 15
    sx_e = HALL_X + 1.08                               # the stair's open (east) face
    for k in range(NST):
        y = 0.80 - k * GOING
        h = RISE * (k + 1)
        make_box(f"Stair_Tread_{k}", (HALL_X + 0.60, y, h / 2.0), (0.96, GOING + 0.01, h), OAK)
        make_box(f"Stair_Tread_{k}_Nose", (HALL_X + 0.60, y + GOING / 2.0, h - 0.012), (0.98, 0.04, 0.025), OAK_DK)
        # the spandrel: the flight's open side is a painted wall up to the
        # treads, not a stack of oak blocks
        make_box(f"Stair_Spandrel_{k}", (sx_e + 0.006, y, (h - 0.03) / 2.0), (0.012, GOING + 0.01, h - 0.03), PAL_FR["wall"])
    make_box("Stair_Newel", (HALL_X + 1.14, 1.00, 0.60), (0.09, 0.09, 1.20), TRIM)
    rake = math.atan2(RISE, GOING)
    # the rail from the newel (y 0.95, z 1.13) up to the ceiling line
    run_y = (CEIL - 0.04 - 1.13) / math.tan(rake)
    make_rot_box("Stair_Handrail", (HALL_X + 1.14, 0.95 - run_y / 2.0, (1.13 + CEIL - 0.04) / 2.0),
                 (0.05, run_y / math.cos(rake), 0.06), OAK_DK, roll=-rake)   # (pass 475) ROLL tilts a y-long rail up the flight; pitch (about y) left it a level bar across the stairwell
    # (pass 475) the balusters stood 3.5 cm off the flight's open face on
    # nothing and stopped 12 cm under the rail (support_audit had let them
    # off: "Stair_" counted as a stair). A close string along the open face
    # — on the spandrel, into the newel — that they stand in, and each one
    # runs up into the rail.
    s_y0, s_y1 = 0.80, 0.80 - (NST - 1) * GOING
    s_z0, s_z1 = RISE, RISE * NST
    s_len = math.hypot(s_y0 - s_y1, s_z1 - s_z0)
    make_rot_box("Stair_String", (HALL_X + 1.135, (s_y0 + s_y1) / 2.0, (s_z0 + s_z1) / 2.0 - 0.04),
                 (0.10, s_len, 0.10), OAK_DK, roll=-rake)
    for k in range(NST):
        y = 0.80 - k * GOING
        z0 = RISE * (k + 1) - 0.05
        z_rail = 1.13 + (0.95 - y) * math.tan(rake)
        top = min(z_rail - 0.01, CEIL - 0.06)
        if top - z0 > 0.25:
            make_box(f"Stair_Baluster_{k}", (HALL_X + 1.14, y, (z0 + top) / 2.0), (0.025, 0.025, top - z0), TRIM)
    # the well: the ceiling opens over the flight where the headroom runs out
    make_box("Stairwell_Opening", (HALL_X + 0.60, -1.70, CEIL - 0.004), (1.00, 2.90, 0.008), (0.16, 0.15, 0.15, 1.0))
    # the hall closet under the upper flight (treads 12..14 stand 2.4 m and more)
    cy = -2.62
    make_box("Hall_Closet_Door", (sx_e + 0.024, cy, 0.96), (0.024, 0.66, 1.92), KK.WHITE_SHAKER)
    for k, (dz, hh) in enumerate(((1.40, 0.86), (0.48, 0.70))):
        make_box(f"Hall_Closet_Door_Panel_{k}", (sx_e + 0.038, cy, dz), (0.004, 0.50, hh), KK.WHITE_SHAKER_DK)
    for sgn in (-1, 1):
        make_box(f"Hall_Closet_Casing_{sgn:+d}", (sx_e + 0.022, cy + sgn * 0.37, 0.98), (0.020, 0.07, 1.96), TRIM)
    make_box("Hall_Closet_Casing_Head", (sx_e + 0.022, cy, 1.99), (0.020, 0.81, 0.07), TRIM)
    make_cyl("Hall_Closet_Knob", (sx_e + 0.062, cy + 0.25, 1.00), 0.025, 0.04, KK.NICKEL, axis='X', segments=8)
    for k in range(3):
        make_box(f"Hall_Photo_{k}_Frame", (HALL_X + 0.112, 2.60 + k * 0.55, 1.55), (0.024, 0.34, 0.42), OAK_DK)
        make_box(f"Hall_Photo_{k}", (HALL_X + 0.126, 2.60 + k * 0.55, 1.55), (0.004, 0.28, 0.34),
                 ((0.58, 0.52, 0.44, 1.0), (0.44, 0.56, 0.66, 1.0), (0.66, 0.60, 0.50, 1.0))[k])


# ── the family room through the opening ───────────────────────────
def build_family_room():
    make_box("FR_Rug", (0.6, -2.6, 0.004), (3.80, 2.80, 0.008), (0.54, 0.46, 0.40, 1.0))
    make_box("FR_Rug_Border", (0.6, -2.6, 0.0085), (3.50, 2.50, 0.001), (0.42, 0.32, 0.28, 1.0))
    # the sofa, its back to the kitchen, facing the TV
    sx, sy = 0.6, -1.40
    make_box("FR_Sofa_Base", (sx, sy, 0.22), (2.20, 0.90, 0.30), FABRIC)
    make_box("FR_Sofa_Back", (sx, sy + 0.36, 0.62), (2.20, 0.20, 0.55), FABRIC)
    for e in (-1, 1):
        make_box(f"FR_Sofa_Arm_{e:+d}", (sx + e * 1.02, sy, 0.50), (0.16, 0.90, 0.30), FABRIC)
    for k in range(3):
        make_box(f"FR_Sofa_Cushion_{k}", (sx - 0.62 + k * 0.62, sy - 0.08, 0.43), (0.60, 0.70, 0.12), (0.50, 0.54, 0.58, 1.0))
    make_rot_box("FR_Sofa_Throw", (sx + 0.70, sy + 0.20, 0.72), (0.50, 0.30, 0.08), (0.70, 0.40, 0.30, 1.0), yaw=0.3)
    for e in (-1, 1):
        make_box(f"FR_Sofa_Foot_{e:+d}", (sx + e * 0.95, sy, 0.035), (0.06, 0.70, 0.07), OAK_DK)
    make_box("FR_Coffee_Table", (sx, -2.70, 0.40), (1.20, 0.60, 0.05), OAK)
    for li, (lx, ly) in enumerate(((-0.54, -0.24), (0.54, -0.24), (-0.54, 0.24), (0.54, 0.24))):
        make_box(f"FR_Coffee_Table_Leg_{li}", (sx + lx, -2.70 + ly, 0.19), (0.05, 0.05, 0.38), OAK_DK)
    make_box("FR_Coffee_Table_Magazines", (sx - 0.30, -2.75, 0.4335), (0.28, 0.22, 0.017), (0.70, 0.30, 0.26, 1.0))
    make_box("FR_Coffee_Table_Remote", (sx + 0.25, -2.62, 0.4325), (0.05, 0.18, 0.015), (0.14, 0.14, 0.15, 1.0))
    # the TV on its console on the south wall
    make_box("FR_TV_Console", (sx, FR_Y + 0.33, 0.30), (1.80, 0.45, 0.60), OAK_DK)
    make_box("FR_TV", (sx, FR_Y + 0.13, 1.30), (1.40, 0.06, 0.80), (0.08, 0.08, 0.09, 1.0))
    make_box("FR_TV_Screen", (sx, FR_Y + 0.162, 1.30), (1.34, 0.004, 0.74), (0.16, 0.20, 0.26, 1.0))
    # the armchair, the floor lamp, the bookshelf
    make_box("FR_Armchair_Base", (3.30, -2.70, 0.22), (0.86, 0.86, 0.44), (0.56, 0.42, 0.32, 1.0))
    make_box("FR_Armchair_Back", (3.66, -2.70, 0.66), (0.16, 0.86, 0.60), (0.56, 0.42, 0.32, 1.0))
    for e in (-1, 1):
        make_box(f"FR_Armchair_Arm_{e:+d}", (3.30, -2.70 + e * 0.37, 0.52), (0.86, 0.14, 0.26), (0.56, 0.42, 0.32, 1.0))
    make_lathe("FR_Floor_Lamp", (2.70, -0.70, 0.0), [(0.14, 0.0), (0.14, 0.03), (0.015, 0.05), (0.015, 1.50), (0.0, 1.50)], STEEL, segments=8)
    make_taper_cyl("FR_Floor_Lamp_Shade", (2.70, -0.70, 1.58), 0.20, 0.14, 0.26, (0.94, 0.88, 0.72, 1.0), segments=12)
    make_box("FR_Bookshelf", (XE - 0.17, -3.40, 0.95), (0.34, 1.10, 1.90), OAK)
    for sh in range(4):
        make_box(f"FR_Bookshelf_Shelf_{sh}", (XE - 0.17, -3.40, 0.30 + sh * 0.45), (0.30, 1.04, 0.02), OAK_DK)
        for k in range(9):
            make_box(f"FR_Bookshelf_Book_{sh}_{k}", (XE - 0.20, -3.85 + k * 0.11, 0.30 + sh * 0.45 + 0.13), (0.20, 0.08, 0.24),
                     ((0.62, 0.20, 0.18, 1.0), (0.24, 0.40, 0.56, 1.0), (0.86, 0.74, 0.40, 1.0), (0.30, 0.50, 0.32, 1.0))[(k + sh) % 4])
    # the backyard window: frame and the yard beyond it
    make_window("FR_Window", (-2.40, FR_Y, 1.55), width=1.80, height=1.30, room_dir=+1, see_through=True, palette={"frame": TRIM})
    make_box("FR_Window_Sill", (-2.40, FR_Y + 0.18, 0.885), (2.00, 0.16, 0.03), TRIM)
    for e in (-1, 1):
        make_box(f"FR_Window_Curtain_{e:+d}", (-2.40 + e * 1.10, FR_Y + 0.15, 1.45), (0.26, 0.04, 1.90), (0.70, 0.62, 0.50, 1.0))
    make_cyl("FR_Window_Curtain_Rod", (-2.40, FR_Y + 0.15, 2.42), 0.012, 2.70, OAK_DK, axis='X', segments=6)
    for e in (-1, 1):
        make_box(f"FR_Window_Curtain_Rod_Bracket_{e:+d}", (-2.40 + e * 1.30, FR_Y + 0.075, 2.42), (0.03, 0.15, 0.03), OAK_DK)
    for k in range(4):
        make_box(f"FR_Photo_{k}_Frame", (-0.40 + k * 0.48, FR_Y + 0.112, 2.05), (0.34, 0.024, 0.26), OAK_DK)
        make_box(f"FR_Photo_{k}", (-0.40 + k * 0.48, FR_Y + 0.126, 2.05), (0.28, 0.004, 0.20),
                 ((0.58, 0.52, 0.44, 1.0), (0.44, 0.56, 0.66, 1.0), (0.66, 0.60, 0.50, 1.0), (0.52, 0.62, 0.48, 1.0))[k])


# ── the ceiling: pendants over the table and the island, cans ──────
def build_ceiling():
    make_cyl("Table_Pendant_Cord", (TX, TY, (CEIL + 1.82) / 2.0), 0.006, CEIL - 1.82, (0.14, 0.14, 0.15, 1.0), segments=4)
    make_lathe("Table_Pendant_Shade", (TX, TY, 1.52), [(0.26, 0.0), (0.24, 0.05), (0.12, 0.26), (0.03, 0.30), (0.0, 0.30)],
               (0.20, 0.30, 0.26, 1.0), segments=14)
    make_cyl("Table_Pendant_Bulb", (TX, TY, 1.57), 0.05, 0.07, (1.0, 0.94, 0.78, 1.0), segments=8)
    for k, dx in enumerate((-0.70, 0.70)):
        make_cyl(f"Island_Pendant_{k}_Cord", (IX + dx, IY, (CEIL + 1.92) / 2.0), 0.006, CEIL - 1.92, (0.14, 0.14, 0.15, 1.0), segments=4)
        make_lathe(f"Island_Pendant_{k}_Shade", (IX + dx, IY, 1.70), [(0.14, 0.0), (0.15, 0.10), (0.08, 0.20), (0.0, 0.22)],
                   (0.92, 0.90, 0.84, 1.0), segments=12)
    for k, (cx, cy) in enumerate(((-3.0, 2.0), (0.4, 2.2), (-1.0, 6.0), (2.7, 5.8), (0.5, -2.6), (-5.55, 3.0))):
        make_cyl(f"Recessed_Can_{k}", (cx, cy, CEIL - 0.012), 0.09, 0.024, (0.96, 0.95, 0.90, 1.0), segments=10)
    make_box("Smoke_Detector", (0.0, 3.0, CEIL - 0.02), (0.12, 0.12, 0.04), (0.94, 0.94, 0.92, 1.0))
    make_box("HVAC_Register", (-2.0, 3.0, CEIL - 0.006), (0.40, 0.25, 0.012), (0.90, 0.90, 0.88, 1.0))


# ── through the windows ────────────────────────────────────────────
def build_outside(sedan, tag="", night=False):
    """North (the street side, through the sink window): the front lawn,
    the walk, the curb, the street, the Gellers' house across the
    cul-de-sac with its porch light; the white sedan at the curb when
    the vigil is on. East (through the east window and the back door):
    the drive and the garage, its one window lit. South (through the
    family room window): the backyard, the fence, a crape myrtle.

    (pass 543) `tag` suffixes every part to one view; `night` darkens it.
    The dawn kitchen builds it twice: day colours for bianca_kitchen_day,
    and for bianca_kitchen_morning (4:11-5:02 AM: "At four thirty-two, the
    cul-de-sac is dark", ch11; "The cul-de-sac through the kitchen window
    is dark", ch22) the same yard at night — the room's light rig lit the
    lawn bright green through the sink window. What is lit at that hour
    keeps its colour: the garage's one window, Don's porch lamp."""
    sfx = ("__" + tag) if tag else ""
    LIT = ("Don_Porch_Light", "Thru_E_Garage_Window")

    def _c(nm, col):
        if not night or nm.startswith(LIT):
            return col
        return (col[0] * 0.24, col[1] * 0.26, col[2] * 0.34, col[3])

    def _B(nm, *a, **k):
        make_box(nm + sfx, a[0], a[1], _c(nm, a[2]), *a[3:], **k)

    def _C(nm, *a, **k):
        make_cyl(nm + sfx, a[0], a[1], a[2], _c(nm, a[3]), *a[4:], **k)

    def _CH(nm, *a, **k):
        make_chamfer_box(nm + sfx, a[0], a[1], _c(nm, a[2]), *a[3:], **k)

    def _T(nm, *a, **k):
        make_taper_cyl(nm + sfx, a[0], a[1], a[2], a[3], _c(nm, a[4]), *a[5:], **k)

    def _BL(nm, *a, **k):
        make_blob(nm + sfx, a[0], a[1], _c(nm, a[2]), *a[3:], **k)
    grass = (0.38, 0.50, 0.28, 1.0)
    _B("Thru_N_Lawn", (0.0, 11.0, -0.04), (30.0, 7.8, 0.05), grass)
    _B("Thru_N_Sidewalk", (0.0, 15.3, -0.02), (30.0, 1.2, 0.05), (0.62, 0.60, 0.56, 1.0))
    _B("Thru_N_Curb", (0.0, 16.0, -0.02), (30.0, 0.15, 0.10), (0.56, 0.54, 0.50, 1.0))
    _B("Thru_N_Street", (0.0, 20.0, -0.04), (30.0, 7.8, 0.05), (0.32, 0.32, 0.33, 1.0))
    _B("Thru_N_Lawn_Far", (0.0, 27.0, -0.04), (30.0, 6.2, 0.05), grass)
    for k, (hx, col) in enumerate(((-9.0, (0.86, 0.80, 0.70, 1.0)), (1.0, (0.80, 0.82, 0.78, 1.0)), (11.0, (0.88, 0.78, 0.66, 1.0)))):
        _B(f"Thru_N_House_{k}", (hx, 33.0, 1.8), (8.0, 6.0, 3.6), col)
        _B(f"Thru_N_House_{k}_Roof", (hx, 33.0, 4.0), (8.6, 6.6, 0.8), (0.36, 0.32, 0.28, 1.0))
        _B(f"Thru_N_House_{k}_Door", (hx + 1.2, 29.98, 1.05), (0.95, 0.04, 2.10), (0.42, 0.30, 0.22, 1.0))
        _B(f"Thru_N_House_{k}_Window", (hx - 2.0, 29.98, 1.60), (1.60, 0.04, 1.10), (0.30, 0.34, 0.38, 1.0))
    # DON GELLER'S PORCH LIGHT, by his door across the way (the middle house)
    _B("Don_Porch_Bracket", (2.75, 29.97, 2.22), (0.06, 0.04, 0.06), (0.20, 0.20, 0.22, 1.0))
    _C("Don_Porch_Light", (2.75, 29.93, 2.10), 0.06, 0.12, (0.98, 0.86, 0.56, 1.0), segments=8)
    for k, sx in enumerate((-2.6, 0.4, 3.4)):
        _C(f"Thru_N_Sprinkler_{k}", (sx, 9.0, 0.03), 0.03, 0.07, (0.30, 0.32, 0.30, 1.0), segments=6)
    _C("Thru_N_Mailbox_Post", (3.4, 15.75, 0.55), 0.05, 1.10, (0.30, 0.30, 0.32, 1.0), segments=6)
    _B("Thru_N_Mailbox", (3.4, 15.75, 1.18), (0.22, 0.48, 0.24), (0.20, 0.20, 0.22, 1.0))
    if sedan:
        white = (0.90, 0.90, 0.88, 1.0)
        _B("White_Sedan_Body__miller_kitchen_night", (-1.6, 17.0, 0.62), (4.20, 1.70, 0.60), white)
        _B("White_Sedan_Cabin__miller_kitchen_night", (-1.9, 17.0, 1.13), (2.20, 1.50, 0.42), (0.82, 0.83, 0.82, 1.0))
        _B("White_Sedan_Glass__miller_kitchen_night", (-1.9, 16.24, 1.13), (2.00, 0.02, 0.32), (0.22, 0.26, 0.30, 1.0))
        for wi, (wx2, wy2) in enumerate(((-3.0, 16.12), (-0.2, 16.12), (-3.0, 17.88), (-0.2, 17.88))):
            _C(f"White_Sedan_Wheel_{wi}__miller_kitchen_night", (wx2, wy2, 0.33), 0.33, 0.25, (0.14, 0.14, 0.15, 1.0), axis='Y', segments=10)
    # east (2026-11-10): the garage is ATTACHED, forward on the street side,
    # reached through the mudroom ("He goes to the mudroom ... Sam hears him
    # leave through the garage. The garage door motor hums", ch4) — it was a
    # separate building across a drive. From the east window and the back
    # door: the mudroom's and the garage's south wall running east, its one
    # window lit; the side yard; the back porch and the wicker chair ("Bianca
    # is at the back porch with the wicker chair", ch15); a fence, the
    # neighbour's wall past it.
    siding = (0.86, 0.84, 0.78, 1.0)
    _B("Thru_E_Lawn_Near", (6.85, -1.25, -0.04), (4.3, 10.5, 0.05), grass)          # x 4.7 .. 9.0, y -6.5 .. 4.0
    _B("Thru_E_Lawn", (12.0, 3.0, -0.04), (6.0, 20.0, 0.05), grass)
    _B("Thru_E_Lawn_Far", (19.0, 3.0, -0.04), (8.0, 20.0, 0.05), grass)
    _B("Thru_E_Mud_Siding", ((X1 + 0.1 + MUD_X1 + 0.1) / 2.0, MUD_Y0 - 0.115, 1.5), (MUD_X1 - X1, 0.03, 3.0), siding)   # from the house wall's outer face
    _B("Thru_E_Garage_Wall", (10.4, MUD_Y0, 1.5), (7.0, 0.25, 3.0), siding)          # x 6.9 .. 13.9
    _B("Thru_E_Garage_Roofline", (9.3, MUD_Y0 - 0.10, 3.2), (9.6, 0.6, 0.4), (0.40, 0.38, 0.35, 1.0))
    _B("Thru_E_Garage_Window", (9.2, MUD_Y0 - 0.14, 1.6), (0.9, 0.03, 0.7), (0.95, 0.85, 0.55, 1.0))
    _B("Thru_E_Garage_Mullion", (9.2, MUD_Y0 - 0.16, 1.6), (0.06, 0.02, 0.72), (0.30, 0.30, 0.34, 1.0))
    _B("Thru_E_Fence", (15.0, 3.0, 0.90), (0.05, 20.0, 1.80), (0.62, 0.52, 0.40, 1.0))
    _B("Thru_E_Neighbor_Wall", (19.5, 2.0, 1.8), (6.0, 9.0, 3.6), (0.80, 0.82, 0.78, 1.0))
    _B("Thru_E_Neighbor_Roof", (19.5, 2.0, 4.0), (6.6, 9.6, 0.8), (0.36, 0.32, 0.28, 1.0))
    # the back porch: a slab outside the back door, the wicker chair, its little table
    _B("Back_Porch_Slab", (5.85, 0.80, -0.02), (2.3, 3.0, 0.06), (0.62, 0.60, 0.56, 1.0))
    wicker = (0.76, 0.64, 0.44, 1.0)
    wicker_dk = (0.62, 0.50, 0.32, 1.0)
    wcx, wcy = 5.95, 1.55
    _CH("Porch_Wicker_Seat", (wcx, wcy, 0.24), (0.62, 0.60, 0.44), wicker, chamfer=0.03)
    _CH("Porch_Wicker_Cushion", (wcx - 0.02, wcy, 0.49), (0.52, 0.52, 0.07), (0.56, 0.62, 0.52, 1.0), chamfer=0.025)
    _CH("Porch_Wicker_Back", (wcx + 0.27, wcy, 0.72), (0.10, 0.62, 0.60), wicker_dk, chamfer=0.03)
    for sgn in (-1, 1):
        _CH(f"Porch_Wicker_Arm_{sgn:+d}", (wcx, wcy + sgn * 0.30, 0.56), (0.56, 0.08, 0.22), wicker_dk, chamfer=0.025)
    _C("Porch_Table_Top", (6.00, 2.08, 0.46), 0.20, 0.03, wicker_dk, segments=12)
    _C("Porch_Table_Post", (6.00, 2.08, 0.225), 0.04, 0.45, wicker_dk, segments=8)
    # south: the backyard past the family room window
    _B("Thru_S_Lawn", (0.0, FR_Y - 6.0, -0.04), (22.0, 11.8, 0.05), grass)
    _B("Thru_S_Fence", (0.0, FR_Y - 9.0, 0.90), (22.0, 0.05, 1.80), (0.62, 0.52, 0.40, 1.0))
    _T("Thru_S_Myrtle_Trunk", (-3.0, FR_Y - 5.0, 1.1), 0.10, 0.06, 2.2, (0.56, 0.44, 0.38, 1.0), segments=8)
    _BL("Thru_S_Myrtle_Canopy", (-3.0, FR_Y - 5.0, 2.8), 1.4, (0.72, 0.40, 0.52, 1.0), noise=0.25, seed=7, squash=0.8)
    _B("Thru_S_Patio", (0.5, FR_Y - 1.4, -0.02), (4.0, 2.6, 0.06), (0.62, 0.60, 0.56, 1.0))


# ── the dressings ──────────────────────────────────────────────────
def dress_french_toast(tag=""):
    """ch11 (4:11 AM): the French toast being made on the range's front-left
    burner — shared by the family and the dawn kitchens (2026-10-10: ch11 and
    ch17 moved to the 4 AM kitchen; their props moved with them)."""
    top = 0.77
    # the French toast, mid-making, on the range's front-left burner
    sx, sy = RANGE_X - 0.19, YN - 0.33 - 0.14
    make_cyl("FrenchToast_Skillet" + tag, (sx, sy, TOP_Z + 0.019), 0.14, 0.035, (0.16, 0.15, 0.14, 1.0), segments=14)
    make_box("FrenchToast_Skillet_Handle" + tag, (sx - 0.22, sy, TOP_Z + 0.028), (0.16, 0.032, 0.022), (0.16, 0.15, 0.14, 1.0))
    for si, (ox, oy) in enumerate(((-0.055, 0.03), (0.055, -0.035))):
        make_box(f"FrenchToast_Slice_{si}" + tag, (sx + ox, sy + oy, TOP_Z + 0.050), (0.105, 0.085, 0.028), (0.83, 0.68, 0.44, 1.0))
    # (pass 460) "She gets the eggs. She gets the bread — the loaf of challah"
    # (ch11): a loaf with a cut end (make_loaf), the bowl with the beaten egg
    # in it, and the EGGS — an open carton, four left in it, two shells by
    # the bowl. It was a brown block and a white tub.
    from .objects import make_loaf
    make_loaf("FrenchToast_Challah" + tag, -1.72, YN - 0.36, TOP_Z, along="X", length=0.26, r=0.065, crust=(0.74, 0.50, 0.22, 1.0), slices=0)
    make_cyl("FrenchToast_EggBowl" + tag, (-1.40, YN - 0.42, TOP_Z + 0.0275), 0.095, 0.055, (0.34, 0.48, 0.64, 1.0), segments=12)
    make_cyl("FrenchToast_EggBowl_Egg" + tag, (-1.40, YN - 0.42, TOP_Z + 0.056), 0.080, 0.010, (0.96, 0.76, 0.20, 1.0), segments=12)
    cx_, cy_ = -1.42, YN - 0.20
    make_box("FrenchToast_EggCarton" + tag, (cx_, cy_, TOP_Z + 0.018), (0.20, 0.105, 0.036), (0.62, 0.60, 0.56, 1.0))
    make_box("FrenchToast_EggCarton_Lid" + tag, (cx_, cy_ + 0.062, TOP_Z + 0.050), (0.20, 0.012, 0.10), (0.66, 0.64, 0.60, 1.0))
    for ei, (ex_, ey_) in enumerate(((-0.066, -0.024), (0.0, -0.024), (0.066, 0.024), (-0.066, 0.024))):
        make_blob("FrenchToast_Egg_%d" % ei + tag, (cx_ + ex_, cy_ + ey_, TOP_Z + 0.046), 0.022, (0.95, 0.90, 0.80, 1.0), noise=0.02, seed=3 + ei, squash=1.25)
    for hi, (hx_, hy_) in enumerate(((-1.27, YN - 0.47), (-1.25, YN - 0.41))):
        make_cyl("FrenchToast_EggShell_%d" % hi + tag, (hx_, hy_, TOP_Z + 0.010), 0.020, 0.020, (0.93, 0.88, 0.78, 1.0), segments=8)
    make_cyl("FrenchToast_Cinnamon" + tag, (-1.20, YN - 0.20, TOP_Z + 0.0375), 0.028, 0.075, (0.55, 0.34, 0.18, 1.0), segments=8)


def dress_four_thirty_table(roll="", kolache="", jar=None, pastries=True):
    """The four-thirty table: the hands' worn patches, Eileen's cinnamon roll,
    the kolaches, the jar — shared by both kitchens. (pass 574) `pastries`
    False leaves the roll, the bag and the kolaches out (the dawn kitchen:
    they are ch11e's and ch17's, which play in the family kitchen's views);
    `jar` may be a list of (tag, x, y) — one jar per view."""
    top = 0.77
    # the table: hands' worn patches, the cinnamon roll, the kolaches, the jar, the Sentinel
    make_box("Hands_Worn_Patch_A", (TX, TY - 0.28, top + 0.001), (0.16, 0.12, 0.002), (0.52, 0.40, 0.27, 1.0))
    make_box("Hands_Worn_Patch_B", (TX + 0.60, TY, top + 0.001), (0.12, 0.16, 0.002), (0.52, 0.40, 0.27, 1.0))
    if isinstance(jar, list):
        for jt, jx, jy in jar:
            make_cyl("Mason_Jar" + jt, (jx, jy, TOP_Z + 0.065), 0.045, 0.130, (0.72, 0.76, 0.70, 0.75), segments=10)
            make_cyl("Mason_Jar_Lid" + jt, (jx, jy, TOP_Z + 0.1375), 0.047, 0.015, (0.62, 0.52, 0.30, 1.0), segments=10)
    if not pastries:
        return
    make_cyl("Small_Plate" + roll, (TX + 0.35, TY + 0.25, top + 0.006), 0.090, 0.012, PAPER, segments=12)
    make_cyl("Cinnamon_Roll" + roll, (TX + 0.35, TY + 0.25, top + 0.0345), 0.055, 0.045, (0.72, 0.50, 0.28, 1.0), segments=10)
    make_cyl("Cinnamon_Roll_Swirl" + roll, (TX + 0.35, TY + 0.25, top + 0.059), 0.030, 0.004, (0.90, 0.84, 0.72, 1.0), segments=8)
    make_box("Bakery_Bag" + roll, (TX - 0.30, TY + 0.22, top + 0.09), (0.22, 0.14, 0.18), (0.76, 0.62, 0.42, 1.0))
    make_cyl("Kolache_Plate" + kolache, (TX - 0.05, TY + 0.24, top + 0.006), 0.100, 0.012, PAPER, segments=12)
    for ki, (kx, ky, kc) in enumerate(((-0.045, -0.03, (0.86, 0.62, 0.30, 1.0)), (0.045, -0.03, (0.90, 0.84, 0.66, 1.0)),
                                       (0.0, 0.045, (0.66, 0.44, 0.28, 1.0)))):
        make_cyl(f"Kolache_{ki}" + kolache, (TX - 0.05 + kx, TY + 0.24 + ky, top + 0.027), 0.045, 0.030, kc, segments=8)
    # the peach jar — "a peach jar on the counter" (ch17): `jar` = (tag, x, y)
    # puts it there in the family kitchen
    if isinstance(jar, list):
        pass
    elif jar is None:
        make_cyl("Mason_Jar", (TX - 0.55, TY - 0.30, top + 0.065), 0.045, 0.130, (0.72, 0.76, 0.70, 0.75), segments=10)
        make_cyl("Mason_Jar_Lid", (TX - 0.55, TY - 0.30, top + 0.1375), 0.047, 0.015, (0.62, 0.52, 0.30, 1.0), segments=10)
    else:
        jt, jx, jy = jar
        make_cyl("Mason_Jar" + jt, (jx, jy, TOP_Z + 0.065), 0.045, 0.130, (0.72, 0.76, 0.70, 0.75), segments=10)
        make_cyl("Mason_Jar_Lid" + jt, (jx, jy, TOP_Z + 0.1375), 0.047, 0.015, (0.62, 0.52, 0.30, 1.0), segments=10)


def dress_family():
    """(pass 405) Each on its chapter's view (twins of miller_kitchen): the
    notebook ch9, the French toast ch11, the rack ch3, Mike's mug before he
    leaves, the roll and the tan bag ch11 (Eileen), the kolaches, the white
    bag and the jar on the counter ch17, the Sentinel ch3, the photographs
    ch5. They stood in all seventeen segments.
    miller_kitchen: Mike's coffee and his phone at the counter (ch 0),
    the French toast being made (ch 11), Eileen's cinnamon roll and the
    kolaches and the jar on the table, the Sentinel folded at Mike's end,
    the photographs fanned on the island, the white sedan at the curb."""
    # (pass 71, 2026-10-11) "The notebook is the small spiral-bound one Sam brought to the
    # safehouse" — on the table at Sam's place, six weeks later (ch9 Safehouse's coda)
    make_box("Notebook_Spiral__miller_kitchen_ch9", (TX - 0.50, TY - 0.35, 0.776), (0.21, 0.27, 0.012), (0.30, 0.30, 0.34, 1.0))
    make_box("Notebook_Spiral_Page__miller_kitchen_ch9", (TX - 0.50, TY - 0.35, 0.783), (0.19, 0.25, 0.002), (0.94, 0.94, 0.90, 1.0))
    make_cyl("Notebook_Spiral_Coil__miller_kitchen_ch9", (TX - 0.50 - 0.10, TY - 0.35, 0.779), 0.006, 0.26, (0.70, 0.70, 0.72, 1.0), axis='Y', segments=6)
    top = 0.77
    dress_french_toast("__miller_kitchen_ch11__miller_kitchen_ch11_plate")
    # (pass 488) the first plate at Sam's place, from n95 on (the twin view
    # miller_kitchen_ch11_plate: "Bianca brings the first plate over. Two
    # slices of French toast, with the powdered sugar and the small jug of
    # warmed maple syrup ... She sets the plate in front of Sam"). At the
    # table's head, on the runner, in front of Sammy's chair (east of the
    # napkin holder at TX - 0.45).
    T = "__miller_kitchen_ch11_plate"
    px, py, pz = TX - 0.25, TY - 0.02, 0.7730
    make_lathe("Ch11_Plate" + T, (px, py, pz), [(0.070, 0.0), (0.076, 0.004), (0.104, 0.010), (0.114, 0.016), (0.0, 0.012)],
               (0.94, 0.93, 0.90, 1.0), segments=18)
    for si, (ox, oy, yaw) in enumerate(((-0.030, 0.022, 0.25), (0.034, -0.026, -0.35))):
        make_rot_box(f"Ch11_Plate_Toast_{si}" + T, (px + ox, py + oy, pz + 0.024), (0.100, 0.085, 0.022), (0.80, 0.60, 0.34, 1.0), yaw=yaw)
        make_rot_box(f"Ch11_Plate_Toast_{si}_Sugar" + T, (px + ox, py + oy, pz + 0.0355), (0.080, 0.064, 0.002), (0.97, 0.96, 0.94, 1.0), yaw=yaw + 0.2)
    make_lathe("Ch11_Syrup_Jug" + T, (TX - 0.45, TY + 0.24, 0.77), [(0.030, 0.0), (0.036, 0.020), (0.032, 0.060), (0.026, 0.075), (0.030, 0.085), (0.0, 0.085)],
               (0.90, 0.88, 0.82, 1.0), segments=12)
    make_cyl("Ch11_Syrup_Jug_Syrup" + T, (TX - 0.45, TY + 0.24, 0.77 + 0.084), 0.026, 0.003, (0.52, 0.26, 0.08, 1.0), segments=10)
    make_rot_box("Ch11_Plate_Fork" + T, (px, TY - 0.165, 0.7715), (0.19, 0.020, 0.003), (0.78, 0.78, 0.80, 1.0), yaw=0.0)
    # her cereal bowl and her father's mug in the drying rack (ch3)
    make_cyl("Rack_Mug_Dad__miller_kitchen_ch3", (0.52, YN - 0.36, TOP_Z + 0.012 + 0.048), 0.04, 0.095, (0.24, 0.30, 0.44, 1.0), segments=10)
    make_taper_cyl("Rack_Bowl__miller_kitchen_ch3", (0.50, YN - 0.24, TOP_Z + 0.012 + 0.035), 0.045, 0.075, 0.07, (0.92, 0.90, 0.84, 1.0), segments=12)
    # Mike's coffee and his phone at the counter by the coffee maker
    make_cyl("Mike_Coffee_Mug__mk_mike", (-2.95, YN - 0.42, TOP_Z + 0.048), 0.04, 0.095, (0.30, 0.36, 0.52, 1.0), segments=10)
    # (pass 454) a lit message screen, not a dark box: "The text is from a
    # number he does not have saved" (ch0), "her phone buzzes. A text" (ch3)
    make_smartphone("Phone_Cell", -3.34, YN - 0.51, TOP_Z, state="text")   # clear of the range: ch11's skillet handle lay across it
    dress_four_thirty_table(roll="__miller_kitchen_ch11e", kolache="__miller_kitchen_ch17",
                            jar=("__miller_kitchen_ch17", -1.40, YN - 0.40))
    # (pass 574) "Anita goes to the coffee pot — Eileen's French press — and
    # pours herself a cup ... She drinks the first half of the cup standing at
    # the counter" (ch17 n95-96): on the north counter by the peach jar
    make_french_press("__miller_kitchen_ch17", -1.70, YN - 0.40, TOP_Z)
    # (pass 575) and the loaf in its foil, unopened till Eileen has gone (n336)
    make_foil_loaf("__miller_kitchen_ch17", -1.16, YN - 0.42, TOP_Z)
    # (pass 405) ch17: Anita's "small white bakery bag" ("her empty kolache bag")
    make_box("Bakery_Bag_White__miller_kitchen_ch17", (TX + 0.40, TY + 0.22, 0.77 + 0.08), (0.16, 0.10, 0.16), (0.94, 0.93, 0.90, 1.0))
    make_box("Sentinel_Folded__miller_kitchen_ch3", (TX + 0.55, TY - 0.15, top + 0.0075), (0.30, 0.20, 0.015), (0.86, 0.84, 0.78, 1.0))
    make_box("Sentinel_Headline__miller_kitchen_ch3", (TX + 0.55, TY - 0.08, top + 0.0155), (0.22, 0.03, 0.002), (0.28, 0.26, 0.24, 1.0))
    # THE PHOTOGRAPHS fanned on the island ("He looks at the photographs")
    # (pass 292) each print carries its picture — a darker field inside the
    # white border — so the fan reads on the quartz instead of white on white
    for pi, (dx, dy) in enumerate(((0.0, 0.0), (0.04, 0.03), (0.08, 0.05))):
        make_box(f"Photographs_{pi}__miller_kitchen_ch5", (IX + 0.50 + dx, IY - 0.10 + dy, 0.9806 + pi * 0.0012), (0.10, 0.15, 0.001), (0.78, 0.76, 0.70, 1.0))
        make_box(f"Photographs_{pi}_Picture__miller_kitchen_ch5", (IX + 0.50 + dx, IY - 0.10 + dy, 0.9806 + pi * 0.0012 + 0.0007),
                 (0.084, 0.13, 0.0004), ((0.36, 0.33, 0.30, 1.0), (0.30, 0.34, 0.40, 1.0), (0.44, 0.38, 0.30, 1.0))[pi])
    dress_ch4_dinner()


def dress_ch4_dinner():
    """THE WEDNESDAY DINNER and its midnight (vol 6 ch4; pass 452, 2026-11-22).
    "Her father is at the kitchen table ... He has a glass of red wine." ·
    "Her mother brings the platter to the table. Pasta. Chicken. Bread she
    made this afternoon. A salad with the vinaigrette Sam has loved since
    she was six. They sit. They eat." · "her father sets down his fork" ·
    "Her mother is looking at her plate." And at 12:11: "There is coffee.
    There is, on the kitchen table, the blue tin from his sock drawer."

    The chapter played its sixty lines of dinner at a bare table (the
    napkin holder and the runner), and `insert table` on "eating his
    wife's cacciatore, drinking a glass of red wine" framed that. The
    dinner is the view `miller_kitchen_ch4`'s; the tin and the two cups
    are `miller_kitchen_ch4_late`'s (the night kitchen, cut to on n88).

    The table stays set to the end of the dinner view: at n78 her mother
    says "Eat your pasta." and Sam does.
    Draft N+1: his place pushed back and his glass empty after he leaves
    (n58); the rain on the sink window; the three of them as figures.
    """
    top = 0.77
    D, L = "__miller_kitchen_ch4", "__miller_kitchen_ch4_late"
    cream = (0.93, 0.91, 0.85, 1.0)
    # three places: Sam at the head (-X), her mother on the long side (-Y), her father at the short end (+X).
    # Named for the SEAT, not the person: a part with "Sam" in its name is the subject of `closeup sam`
    # to the aim gate (it read her fork, 110 degrees off her face frame).
    for nm, px, py, fx, fy, along in (("Head", TX - 0.58, TY - 0.08, TX - 0.58, TY - 0.26, 'X'),
                                      ("Long", TX + 0.02, TY - 0.30, TX - 0.17, TY - 0.30, 'Y'),
                                      ("End", TX + 0.56, TY - 0.04, TX + 0.56, TY - 0.22, 'X')):
        make_cyl(f"Dinner_Plate_{nm}" + D, (px, py, top + 0.008), 0.125, 0.016, cream, segments=16)
        make_cyl(f"Dinner_Plate_{nm}_Pasta" + D, (px - 0.02, py + 0.01, top + 0.026), 0.07, 0.022, (0.90, 0.80, 0.52, 1.0), segments=10)
        make_box(f"Dinner_Plate_{nm}_Chicken" + D, (px + 0.045, py - 0.03, top + 0.030), (0.07, 0.05, 0.03), (0.62, 0.36, 0.20, 1.0))
        make_box(f"Dinner_Plate_{nm}_Sauce" + D, (px + 0.04, py - 0.025, top + 0.0465), (0.05, 0.035, 0.003), (0.66, 0.16, 0.10, 1.0))
        fs = (0.15, 0.018, 0.004) if along == 'X' else (0.018, 0.15, 0.004)
        make_box(f"Dinner_Fork_{nm}" + D, (fx, fy, top + 0.002), fs, STEEL)
    # the platter down the middle of the table, on the runner: pasta, the chicken
    make_box("Dinner_Platter" + D, (TX - 0.08, TY + 0.02, top + 0.013), (0.44, 0.26, 0.020), cream)
    make_box("Dinner_Platter_Pasta" + D, (TX - 0.16, TY + 0.02, top + 0.040), (0.22, 0.19, 0.034), (0.90, 0.80, 0.52, 1.0))
    for ci, (dx, dy) in enumerate(((0.05, 0.05), (0.11, -0.04), (0.02, -0.06))):
        make_box(f"Dinner_Platter_Chicken_{ci}" + D, (TX - 0.08 + dx, TY + 0.02 + dy, top + 0.042), (0.08, 0.06, 0.038), (0.60, 0.34, 0.18, 1.0))
        make_box(f"Dinner_Platter_Sauce_{ci}" + D, (TX - 0.08 + dx, TY + 0.02 + dy, top + 0.0625), (0.06, 0.045, 0.003), (0.66, 0.16, 0.10, 1.0))
    # "Bread she made this afternoon": a round loaf on a board, two slices cut
    make_box("Dinner_Bread_Board" + D, (TX + 0.28, TY + 0.30, top + 0.008), (0.30, 0.20, 0.016), OAK_DK)
    make_blob("Dinner_Bread_Loaf" + D, (TX + 0.31, TY + 0.31, top + 0.060), 0.075, (0.72, 0.52, 0.30, 1.0), noise=0.10, seed=4, squash=0.62)
    for bi in range(2):
        make_box(f"Dinner_Bread_Slice_{bi}" + D, (TX + 0.18, TY + 0.26 + bi * 0.035, top + 0.024 + bi * 0.006), (0.09, 0.075, 0.014), (0.90, 0.84, 0.68, 1.0))
    # the salad
    make_taper_cyl("Dinner_Salad_Bowl" + D, (TX - 0.28, TY + 0.28, top + 0.045), 0.07, 0.115, 0.09, (0.80, 0.84, 0.86, 1.0), segments=14)
    make_cyl("Dinner_Salad_Greens" + D, (TX - 0.28, TY + 0.28, top + 0.085), 0.10, 0.02, (0.34, 0.56, 0.28, 1.0), segments=12)
    # his glass of red wine, at his right hand
    gx, gy = TX + 0.44, TY + 0.16
    make_cyl("Dinner_Wine_Glass_Foot" + D, (gx, gy, top + 0.002), 0.032, 0.004, (0.86, 0.90, 0.92, 0.5), segments=10)
    make_cyl("Dinner_Wine_Glass_Stem" + D, (gx, gy, top + 0.040), 0.004, 0.072, (0.86, 0.90, 0.92, 0.5), segments=6)
    make_taper_cyl("Dinner_Wine_Glass_Bowl" + D, (gx, gy, top + 0.118), 0.028, 0.038, 0.084, (0.86, 0.90, 0.92, 0.35), segments=12)
    make_taper_cyl("Dinner_Wine_Glass_Wine" + D, (gx, gy, top + 0.100), 0.024, 0.031, 0.044, (0.42, 0.06, 0.10, 0.92), segments=12)
    # ── midnight: the blue tin from his sock drawer, and coffee ──
    make_box("Blue_Tin" + L, (TX + 0.12, TY - 0.02, top + 0.035), (0.17, 0.12, 0.070), (0.18, 0.32, 0.62, 1.0))
    make_box("Blue_Tin_Lid" + L, (TX + 0.12, TY - 0.02, top + 0.074), (0.176, 0.126, 0.012), (0.24, 0.40, 0.70, 1.0))
    make_cyl("Late_Coffee_Cup_Hers" + L, (TX - 0.05, TY - 0.30, top + 0.045), 0.04, 0.09, (0.94, 0.92, 0.88, 1.0), segments=10)
    make_cyl("Late_Coffee_Cup_Hers_Coffee" + L, (TX - 0.05, TY - 0.30, top + 0.088), 0.034, 0.004, (0.20, 0.12, 0.08, 1.0), segments=10)
    make_cyl("Late_Coffee_Cup_His" + L, (TX + 0.50, TY + 0.02, top + 0.045), 0.04, 0.09, (0.30, 0.36, 0.52, 1.0), segments=10)
    make_cyl("Late_Coffee_Cup_His_Coffee" + L, (TX + 0.50, TY + 0.02, top + 0.088), 0.034, 0.004, (0.20, 0.12, 0.08, 1.0), segments=10)


def make_french_press(tag, x, y, base_z):
    """EILEEN'S FRENCH PRESS (pass 574). "She is carrying the small
    French-press insulated coffee pot she had been threatening to bring on
    Monday" (vol6 ch17 n19); "Anita goes to the coffee pot — Eileen's French
    press — and pours herself a cup" (n95). Insulated: a brushed-steel
    cylinder, not glass — the lid with its plunger knob, the spout, a black
    D handle."""
    steel = (0.74, 0.75, 0.76, 1.0)
    black = (0.12, 0.12, 0.13, 1.0)
    make_cyl("French_Press" + tag, (x, y, base_z + 0.095), 0.052, 0.19, steel, segments=14)
    make_cyl("French_Press_Band" + tag, (x, y, base_z + 0.012), 0.054, 0.024, (0.56, 0.57, 0.58, 1.0), segments=14)
    make_cyl("French_Press_Lid" + tag, (x, y, base_z + 0.198), 0.054, 0.016, black, segments=14)
    make_cyl("French_Press_Plunger_Rod" + tag, (x, y, base_z + 0.228), 0.005, 0.044, steel, segments=6)
    make_cyl("French_Press_Plunger_Knob" + tag, (x, y, base_z + 0.258), 0.017, 0.018, black, segments=10)
    make_box("French_Press_Spout" + tag, (x - 0.058, y, base_z + 0.178), (0.022, 0.030, 0.018), steel)
    make_tube("French_Press_Handle" + tag, [(x + 0.050, y, base_z + 0.165), (x + 0.098, y, base_z + 0.150),
                                              (x + 0.098, y, base_z + 0.055), (x + 0.050, y, base_z + 0.040)], 0.008, black, segments=6)


def make_foil_loaf(tag, x, y, base_z):
    """THE LOAF IN ITS FOIL (pass 575): "a loaf of something wrapped in foil"
    (vol6 ch17 n20) — unopened until n336. A foil-wrapped loaf lying along Y:
    the wrapped body, the long crimped seam folded over on top, the two
    twisted ends."""
    foil = (0.78, 0.80, 0.82, 1.0)
    foil_dk = (0.62, 0.64, 0.67, 1.0)
    make_chamfer_box("Foil_Loaf" + tag, (x, y, base_z + 0.043), (0.115, 0.24, 0.086), foil, chamfer=0.022)
    make_box("Foil_Loaf_Seam" + tag, (x + 0.008, y, base_z + 0.089), (0.030, 0.21, 0.006), foil_dk)
    make_box("Foil_Loaf_Seam_Fold" + tag, (x - 0.012, y, base_z + 0.0875), (0.012, 0.20, 0.004), (0.86, 0.87, 0.88, 1.0))
    for sgn in (-1, 1):
        make_chamfer_box(f"Foil_Loaf_End_{sgn:+d}" + tag, (x, y + sgn * 0.128, base_z + 0.040), (0.070, 0.022, 0.050), foil_dk, chamfer=0.008)


def dress_dawn():
    """bianca_kitchen_morning: the 4:11 coffee in the dark — the kettle on
    the burner, the grinder, her cup at Mike's end; the cordless on the
    table; the stationery from the small drawer and its pen; Sammy's
    half-finished cereal at the head."""
    top = 0.77
    make_lathe("Kettle", (RANGE_X + 0.19, YN - 0.33 + 0.16, TOP_Z + 0.002), [(0.10, 0.0), (0.11, 0.05), (0.09, 0.17), (0.04, 0.21), (0.0, 0.22)],
               KK.STAINLESS, segments=12)
    make_box("Kettle_Handle", (RANGE_X + 0.19, YN - 0.33 + 0.16, TOP_Z + 0.215), (0.16, 0.02, 0.03), (0.14, 0.14, 0.15, 1.0))
    make_box("Coffee_Grinder", (-2.80, YN - 0.40, TOP_Z + 0.10), (0.12, 0.12, 0.20), (0.20, 0.20, 0.22, 1.0))
    make_cyl("Coffee_Cup_Bianca", (TX + 0.55, TY, top + 0.045), 0.04, 0.09, (0.94, 0.92, 0.88, 1.0), segments=10)
    from .objects import make_cordless
    make_cordless("Cordless_Handset", TX + 0.35, TY - 0.25, top, yaw=0.25, body=(0.18, 0.18, 0.20, 1.0))   # (pass 456) a handset, not a bar
    # (pass 574) THE TABLE BY CHAPTER. Every chapter's things stood on it at
    # once: Sammy's cereal and the stationery (ch23, Sunday afternoon), the
    # French toast makings (ch11, Monday), Eileen's roll and Anita's kolaches
    # (ch11e and ch17, which play in the FAMILY kitchen's views), the peach jar
    # (ch17). Each belongs to its chapter's view now:
    #   bianca_kitchen_morning       ch11 Monday: her cup, the French toast
    #   bianca_kitchen_morning_ch17  Friday with Eileen: the French press, the
    #                                second cup, the coffee cake in its foil,
    #                                the tote, the peach jar by the coffee pot
    #   bianca_kitchen_morning_sat   ch22 Saturday in the dark: her cup; the jar
    #                                still by the coffee pot from Friday
    #   bianca_kitchen_day           ch23 Sunday: Sammy's cereal, the stationery
    DAY = "__bianca_kitchen_day"
    MON = "__bianca_kitchen_morning"
    FRI = "__bianca_kitchen_morning_ch17"
    SAT = "__bianca_kitchen_morning_sat"
    make_box("Stationery_Sheet" + DAY, (TX - 0.20, TY - 0.20, top + 0.001), (0.16, 0.21, 0.002), PAPER)
    for k in range(5):
        make_box(f"Stationery_Line_{k}" + DAY, (TX - 0.20, TY - 0.13 - k * 0.025, top + 0.0025), (0.12, 0.004, 0.001), (0.24, 0.26, 0.40, 1.0))
    make_cyl("Stationery_Pen" + DAY, (TX - 0.05, TY - 0.20, top + 0.005), 0.005, 0.130, (0.18, 0.18, 0.22, 1.0), axis='Y', segments=6)
    make_box("Stationery_Drawer" + DAY, (-1.20, YN - 0.62 - 0.07, TOP_Z - 0.135), (0.40, 0.12, 0.10), KK.WHITE_SHAKER)
    make_box("Stationery_Drawer_Box" + DAY, (-1.20, YN - 0.62 - 0.07, TOP_Z - 0.10), (0.30, 0.10, 0.02), PAPER)
    make_taper_cyl("Cereal_Bowl_Sammy" + DAY, (TX - 0.55, TY, top + 0.03), 0.04, 0.075, 0.06, (0.86, 0.36, 0.30, 1.0), segments=12)
    make_cyl("Cereal_Bowl_Sammy_Milk" + DAY, (TX - 0.55, TY, top + 0.055), 0.065, 0.004, (0.96, 0.94, 0.88, 1.0), segments=10)
    make_box("Cereal_Box" + DAY, (TX - 0.62, TY + 0.30, top + 0.15), (0.20, 0.07, 0.30), (0.86, 0.62, 0.20, 1.0))
    make_box("Cereal_Spoon" + DAY, (TX - 0.45, TY - 0.05, top + 0.003), (0.02, 0.15, 0.005), STEEL)
    dress_french_toast(MON)
    # (pass 554) the peach jar on the counter by the coffee maker: "Bianca
    # takes the jar. She puts it on the counter next to the coffee pot"
    # (ch17 n34-35) — Friday, and still there on Saturday
    dress_four_thirty_table(pastries=False, jar=[(FRI, -2.96, 6.36), (SAT, -2.96, 6.36)])
    # FRIDAY WITH EILEEN (ch17 n19-85): her French press on the north counter
    # (where the family kitchen's ch17 view has it: "Anita goes to the coffee
    # pot — Eileen's French press", n95), her cup at the guest side, the "loaf
    # of something wrapped in foil" on the counter, and her tote by the guest
    # chair with the second jar ("The other one is for Anita") at its top
    make_french_press(FRI, -1.70, YN - 0.40, TOP_Z)
    make_cyl("Coffee_Cup_Eileen" + FRI, (TX - 0.10, TY + 0.27, top + 0.045), 0.04, 0.09, (0.80, 0.86, 0.90, 1.0), segments=10)
    # (pass 575) the loaf stays WRAPPED, on the counter, all morning: "She
    # puts the peach jar on the counter beside the loaf of whatever Eileen had
    # brought wrapped in foil, which Bianca had, during the morning, forgotten
    # to ask about and which she now, opening the foil, discovers is a small
    # cinnamon coffee cake" (ch17 n336, after Eileen leaves at 8:11). Pass 574
    # laid it opened on the table with two slices cut.
    make_foil_loaf(FRI, -1.30, YN - 0.42, TOP_Z)
    tx_, ty_ = TX + 0.62, TY + 0.98
    canvas = (0.80, 0.74, 0.60, 1.0)
    make_chamfer_box("Eileen_Tote" + FRI, (tx_, ty_, 0.17), (0.34, 0.13, 0.34), canvas, chamfer=0.03)
    for sgn in (-1, 1):
        make_tube(f"Eileen_Tote_Strap_{sgn:+d}" + FRI, [(tx_ - 0.10, ty_ + sgn * 0.05, 0.33), (tx_ - 0.08, ty_ + sgn * 0.07, 0.44),
                                                        (tx_ + 0.08, ty_ + sgn * 0.07, 0.44), (tx_ + 0.10, ty_ + sgn * 0.05, 0.33)], 0.008, (0.62, 0.54, 0.40, 1.0), segments=5)
    make_cyl("Eileen_Tote_Jar_Lid" + FRI, (tx_ - 0.06, ty_, 0.348), 0.047, 0.016, (0.62, 0.52, 0.30, 1.0), segments=10)


def build_wear_and_infra():
    floor_dk = (0.52, 0.38, 0.26, 1.0)
    floor_pale = (0.72, 0.58, 0.42, 1.0)
    make_traffic_wear("Wear_Family_Path", [(0.5, 0.4), (0.3, 2.4), (-0.4, 5.6), (SINK_X, 6.1)], width=0.70, tint=floor_dk)
    make_traffic_wear("Wear_Door_Path", [(XE - 0.3, DOOR_E_Y), (2.6, 2.0), (1.4, 4.8)], width=0.55, tint=floor_dk)
    make_floor_stain("Wear_Sink_Stand", (SINK_X, YN - 0.92), radius=0.24, tint=(0.48, 0.35, 0.24, 1.0), segments=9)
    make_floor_stain("Wear_Coffee_Dust", (-3.0, YN - 0.80), radius=0.10, tint=(0.54, 0.40, 0.28, 1.0), segments=7)
    make_floor_stain("Wear_Chair_Sammy", (TX - 1.40, TY), radius=0.20, tint=floor_dk, segments=8)
    make_floor_stain("Wear_Chair_Bianca", (TX, TY - 1.18), radius=0.20, tint=floor_dk, segments=8)
    make_floor_stain("Wear_Chair_Mike_Years", (TX + 1.40, TY), radius=0.22, tint=floor_pale, segments=8)
    make_floor_stain("Wear_Chair_Mike_June", (TX + 1.33, TY + 0.05), radius=0.11, tint=(0.56, 0.42, 0.30, 1.0), segments=8)
    make_box("Wear_Phone_CordArc", (XW + 0.003, 3.0, 1.02), (0.006, 0.70, 0.06), (0.84, 0.80, 0.72, 1.0))
    make_box("Vent_Register", (3.6, 2.10, 0.045), (0.36, 0.14, 0.09), (0.72, 0.70, 0.66, 1.0))
    for vi in range(5):
        make_box(f"Vent_Register_Slat_{vi}", (3.50 + vi * 0.05, 2.10, 0.095), (0.012, 0.11, 0.008), (0.55, 0.53, 0.50, 1.0))
    make_wall_outlet("Outlet_East", (X1, 2.20), axis='Y', face_sign=-1, z=0.30)
    make_wall_outlet("Outlet_FR", (-1.4, FR_Y), axis='X', face_sign=1, z=0.30)


def build_mudroom():
    """THE MUDROOM (2026-11-10). "He stands. He kisses her mother on the
    temple. He squeezes Sam's shoulder on the way past. He goes to the
    mudroom. Sam hears him put on his uniform. Sam hears him leave through
    the garage. The garage door motor hums. The garage door closes." (ch4)
    "He leaves through the garage." (ch3) There was no mudroom and no way to
    a garage: the back door let onto a drive. A cased doorway in the E wall
    north of the window; beyond it a tiled room 2.2 x 2.7 with the bench,
    the hooks his uniform shirt and duty belt hang on, his boots under the
    bench, and in its far wall the door to the garage."""
    cx = (X1 + 0.1 + MUD_X1 - 0.1) / 2.0                # 5.65
    cy = (MUD_Y0 + 0.1 + YN) / 2.0                      # 5.60
    make_box("Mud_Floor", (cx, cy, -0.008), (MUD_X1 - X1, YN - MUD_Y0 + 0.1, 0.02), (0.50, 0.50, 0.48, 1.0))
    for k in range(4):                                  # the tile's joints
        make_box(f"Mud_Floor_Joint_X_{k}", (4.95 + k * 0.50, cy, 0.0025), (0.008, YN - MUD_Y0 - 0.2, 0.001), (0.38, 0.38, 0.37, 1.0))
    for k in range(5):
        make_box(f"Mud_Floor_Joint_Y_{k}", (cx, 4.55 + k * 0.50, 0.0025), (MUD_X1 - X1 - 0.2, 0.008, 0.001), (0.38, 0.38, 0.37, 1.0))
    make_wall("Mud_Wall_S", (cx, MUD_Y0, 0), length=MUD_X1 - X1 + 0.2, height=CEIL, axis='X', palette=PAL, baseboard_face_sign=+1)
    make_wall("Mud_Wall_N", (cx, Y1, 0), length=MUD_X1 - X1 + 0.2, height=CEIL, axis='X', palette=PAL, baseboard_face_sign=-1)
    make_wall("Mud_Wall_E", (MUD_X1, (MUD_Y0 + Y1) / 2.0, 0), length=Y1 - MUD_Y0 + 0.2, height=CEIL, axis='Y', palette=PAL, baseboard_face_sign=-1)
    make_box("Mud_Ceil", (cx, cy, CEIL + 0.04), (MUD_X1 - X1 + 0.2, Y1 - MUD_Y0 + 0.2, 0.08), (0.96, 0.95, 0.92, 1.0))
    # the doorway's casing, both faces of the E wall, and its threshold
    for sgn in (-1, 1):
        make_box(f"Mud_Doorway_Casing_{'S' if sgn < 0 else 'N'}", (XE - 0.01, MUD_DOOR_Y + sgn * 0.49, 1.06), (0.02, 0.08, 2.12), TRIM)
        make_box(f"Mud_Doorway_Casing_Out_{'S' if sgn < 0 else 'N'}", (X1 + 0.11, MUD_DOOR_Y + sgn * 0.49, 1.06), (0.02, 0.08, 2.12), TRIM)
    make_box("Mud_Doorway_Casing_Head", (XE - 0.01, MUD_DOOR_Y, 2.15), (0.02, 1.06, 0.10), TRIM)
    make_box("Mud_Doorway_Casing_Out_Head", (X1 + 0.11, MUD_DOOR_Y, 2.15), (0.02, 1.06, 0.10), TRIM)
    make_box("Mud_Threshold", (X1, MUD_DOOR_Y, 0.006), (0.22, 0.88, 0.012), OAK_DK)
    make_light_switch("Switch_Mud", (X1, MUD_DOOR_Y - 0.66), axis='Y', face_sign=-1, z=1.20)
    # the door to the garage, in the far wall, straight through the doorway
    gx = MUD_X1 - 0.1
    make_box("Garage_Door_Leaf", (gx - 0.02, MUD_DOOR_Y, 1.03), (0.04, 0.86, 2.06), (0.90, 0.89, 0.85, 1.0))
    for k, (dy, dz, hh) in enumerate(((-0.20, 1.50, 0.78), (0.20, 1.50, 0.78), (-0.20, 0.55, 0.62), (0.20, 0.55, 0.62))):
        make_box(f"Garage_Door_Panel_{k}", (gx - 0.042, MUD_DOOR_Y + dy, dz), (0.004, 0.30, hh), (0.82, 0.81, 0.77, 1.0))
    for sgn in (-1, 1):
        make_box(f"Garage_Door_Casing_{sgn:+d}", (gx - 0.01, MUD_DOOR_Y + sgn * 0.47, 1.06), (0.02, 0.08, 2.12), TRIM)
    make_box("Garage_Door_Casing_Head", (gx - 0.01, MUD_DOOR_Y, 2.14), (0.02, 1.02, 0.08), TRIM)
    make_cyl("Garage_Door_Knob", (gx - 0.07, MUD_DOOR_Y - 0.33, 1.00), 0.028, 0.05, KK.NICKEL, axis='X', segments=8)
    make_cyl("Garage_Door_Deadbolt", (gx - 0.055, MUD_DOOR_Y - 0.33, 1.14), 0.024, 0.03, KK.NICKEL, axis='X', segments=8)
    make_box("Mud_Doormat", (gx - 0.42, MUD_DOOR_Y, 0.008), (0.50, 0.80, 0.012), (0.30, 0.28, 0.24, 1.0))
    # the bench on the N wall: a seat on two ends, a shoe shelf under it
    by = YN - 0.20
    make_box("Mud_Bench_Seat", (5.65, by, 0.46), (1.50, 0.40, 0.04), OAK)
    for sgn in (-1, 1):
        make_box(f"Mud_Bench_End_{sgn:+d}", (5.65 + sgn * 0.73, by, 0.22), (0.04, 0.38, 0.44), KK.WHITE_SHAKER)
    make_box("Mud_Bench_Shelf", (5.65, by, 0.12), (1.42, 0.36, 0.02), KK.WHITE_SHAKER)
    make_box("Mud_Bench_Back", (5.65, YN - 0.01, 0.90), (1.50, 0.02, 0.84), KK.WHITE_SHAKER)        # beadboard to the hook rail
    for k in range(6):
        make_box(f"Mud_Bench_Bead_{k}", (5.05 + k * 0.24, YN - 0.022, 0.90), (0.006, 0.004, 0.80), KK.WHITE_SHAKER_DK)
    make_box("Mud_Hook_Rail", (5.65, YN - 0.015, 1.62), (1.50, 0.03, 0.09), OAK_DK)
    for k in range(5):
        make_cyl(f"Mud_Hook_{k}", (5.05 + k * 0.30, YN - 0.058, 1.62), 0.012, 0.06, KK.NICKEL, axis='Y', segments=6)
    make_box("Mud_Top_Shelf", (5.65, YN - 0.14, 1.86), (1.50, 0.28, 0.03), KK.WHITE_SHAKER)
    make_box("Mud_Top_Basket", (5.25, YN - 0.16, 1.975), (0.36, 0.24, 0.20), (0.62, 0.48, 0.30, 1.0))
    # what hangs there: the uniform shirt on its hanger, the duty belt, a rain shell
    navy = (0.12, 0.15, 0.24, 1.0)
    make_box("Mud_Uniform_Hanger" + _ft("mk_mike"), (5.35, YN - 0.11, 1.56), (0.40, 0.012, 0.02), OAK_DK)
    make_box("Mud_Uniform_Hanger_Neck" + _ft("mk_mike"), (5.35, YN - 0.098, 1.60), (0.012, 0.014, 0.07), KK.NICKEL)
    make_chamfer_box("Mud_Uniform_Shirt" + _ft("mk_mike"), (5.35, YN - 0.12, 1.20), (0.44, 0.10, 0.70), navy, chamfer=0.02)
    make_box("Mud_Uniform_Badge" + _ft("mk_mike"), (5.24, YN - 0.173, 1.38), (0.05, 0.004, 0.06), (0.80, 0.70, 0.36, 1.0))
    make_box("Mud_Duty_Belt" + _ft("mk_mike"), (5.95, YN - 0.10, 1.36), (0.06, 0.07, 0.50), (0.10, 0.10, 0.11, 1.0))
    make_box("Mud_Duty_Belt_Holster" + _ft("mk_mike"), (5.95, YN - 0.145, 1.16), (0.09, 0.05, 0.16), (0.10, 0.10, 0.11, 1.0))
    make_box("Mud_Duty_Belt_Buckle" + _ft("mk_mike"), (5.95, YN - 0.138, 1.58), (0.05, 0.006, 0.04), (0.70, 0.70, 0.72, 1.0))
    make_chamfer_box("Mud_Rain_Coat", (6.25, YN - 0.10, 1.225), (0.36, 0.09, 0.78), (0.28, 0.32, 0.24, 1.0), chamfer=0.02)
    # his boots under the bench, a pair of her sneakers kicked off beside them
    for k, bx in enumerate((5.25, 5.42)):
        make_chamfer_box(f"Mud_Boot_{k}_Foot" + _ft("mk_mike"), (bx, by - 0.02, 0.175), (0.11, 0.30, 0.09), (0.10, 0.10, 0.11, 1.0), chamfer=0.02)
        make_chamfer_box(f"Mud_Boot_{k}_Shaft" + _ft("mk_mike"), (bx, by + 0.07, 0.30), (0.10, 0.12, 0.16), (0.10, 0.10, 0.11, 1.0), chamfer=0.015)
    for k, (bx, yw) in enumerate(((5.90, 0.2), (6.06, -0.3))):
        make_rot_box(f"Mud_Sneaker_{k}", (bx, by - 0.02, 0.175), (0.10, 0.27, 0.09), (0.90, 0.90, 0.88, 1.0), yaw=yw)
    # the flush light (the tscn hangs Mud_Flushmount_Practical from it)
    make_cyl("Mud_Flushmount_Base", (cx, cy, CEIL - 0.015), 0.15, 0.03, (0.72, 0.70, 0.66, 1.0), segments=14)
    make_cyl("Mud_Flushmount_Glow", (cx, cy, CEIL - 0.055), 0.12, 0.05, (1.0, 0.94, 0.80, 1.0), segments=14)
    make_wall_outlet("Outlet_Mud", (cx + 0.5, MUD_Y0), axis='X', face_sign=1, z=0.30)


def build_east_window():
    make_window("East_Window", (XE, WIN_E[0], WIN_E[1]), width=WIN_E[2], height=WIN_E[3], axis='Y', room_dir=-1, see_through=True,
                palette={"frame": TRIM})
    sill = WIN_E[1] - WIN_E[3] / 2.0
    make_box("East_Window_Sill", (XE - 0.08, WIN_E[0], sill - 0.015), (0.16, WIN_E[2] + 0.20, 0.03), TRIM)
    # "watching him through the sheer curtain": one sheer drawn across the
    # window's south half, its mate gathered north
    make_box("East_Window_Sheer_Drawn", (XE - 0.16, WIN_E[0] - WIN_E[2] / 4.0, WIN_E[1] + 0.05), (0.01, WIN_E[2] / 2.0 + 0.04, WIN_E[3] + 0.20),
             (0.94, 0.92, 0.88, 0.35))
    make_box("East_Window_Sheer_Gathered", (XE - 0.16, WIN_E[0] + WIN_E[2] / 2.0 + 0.08, WIN_E[1] + 0.05), (0.04, 0.20, WIN_E[3] + 0.20),
             (0.92, 0.90, 0.86, 1.0))
    make_cyl("East_Window_Sheer_Rod", (XE - 0.16, WIN_E[0], WIN_E[1] + WIN_E[3] / 2.0 + 0.17), 0.010, WIN_E[2] + 0.50, KK.NICKEL, axis='Y', segments=6)
    for e in (-1, 1):
        make_box(f"East_Window_Sheer_Rod_Bracket_{e:+d}", (XE - 0.08, WIN_E[0] + e * (WIN_E[2] / 2.0 + 0.20), WIN_E[1] + WIN_E[3] / 2.0 + 0.17),
                 (0.16, 0.02, 0.03), KK.NICKEL)
    make_box("Nook_TV", (3.30, YN - 0.03, 1.90), (0.80, 0.05, 0.46), (0.10, 0.10, 0.12, 1.0))
    make_box("Nook_TV_Screen", (3.30, YN - 0.057, 1.90), (0.74, 0.004, 0.40), (0.30, 0.36, 0.42, 1.0))
    make_box("Nook_Sideboard", (3.30, YN - 0.24, 0.43), (1.50, 0.46, 0.86), OAK)
    make_box("Nook_Sideboard_Top", (3.30, YN - 0.24, 0.875), (1.54, 0.50, 0.03), OAK_DK)
    make_box("Nook_Sideboard_Mail_Basket", (3.35, YN - 0.24, 0.96), (0.32, 0.22, 0.14), (0.62, 0.48, 0.30, 1.0))
    # (pass 432) "The kitchen clock, on the wall above the toaster, ticks" (vol6
    # ch22_bianca n26): the toaster on the sideboard's west end, under the clock
    make_chamfer_box("Nook_Toaster", (2.69, YN - 0.30, 0.985), (0.28, 0.17, 0.19), (0.78, 0.78, 0.80, 1.0), chamfer=0.03)
    for k in range(2):
        make_box(f"Nook_Toaster_Slot_{k}", (2.63 + k * 0.12, YN - 0.30, 1.0805), (0.10, 0.03, 0.002), (0.10, 0.10, 0.11, 1.0))
    make_box("Nook_Toaster_Lever", (2.69, YN - 0.393, 1.03), (0.04, 0.015, 0.02), (0.16, 0.16, 0.18, 1.0))
    for k in range(3):
        make_rot_box(f"Nook_Sideboard_Photo_{k}", (3.20 + k * 0.30, YN - 0.12, 1.00), (0.18, 0.03, 0.22), OAK_DK, roll=0.0, pitch=0.12)


_VARIANT = ["family"]


def _ft(tag):
    """(pass 405) a family-kitchen view tag; '' in the dawn kitchen, whose
    views it would otherwise strip the part from."""
    return ("__" + tag) if _VARIANT[0] == "family" else ""


def build_kitchen(variant):
    _VARIANT[0] = variant
    build_shell()
    build_north_run()
    build_island_and_table()
    build_west_and_hall()
    build_family_room()
    build_ceiling()
    build_east_window()
    build_mudroom()
    build_wear_and_infra()
    if variant == "family":
        build_outside(sedan=True)
    else:
        # (pass 543) the dawn kitchen's yard: lit by day, dark before five
        build_outside(sedan=False, tag="bianca_kitchen_day")
        build_outside(sedan=False, tag="bk_dawn", night=True)   # (pass 574) every dawn view (Background3D.VIEW_GROUPS)
    if variant == "family":
        make_wall_clock("Clock", (2.55, YN, 1.95), frozen_hour=6, frozen_min=24, facing='-Y')   # (pass 432) over the toaster
        dress_family()
    else:
        # (pass 432) the dawn kitchen's clock: ch11 "At four thirty-two, the cul-de-sac is
        # dark"; ch22 "The kitchen clock ... ticks. The refrigerator hum cycles up at four
        # thirty-six" — 4:34 (it read 4:11, Bianca's waking minute, against both lines)
        make_wall_clock("Clock", (2.55, YN, 1.95), frozen_hour=4, frozen_min=34, facing='-Y')
        dress_dawn()
