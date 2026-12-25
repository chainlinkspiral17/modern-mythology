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
import contextlib
import math
import random

from .geometry import make_box, make_cyl, make_chamfer_box, make_taper_cyl, make_lathe, make_rot_box, make_blob, make_tube, make_prism
from .structure import make_floor, make_wall, make_wall_with_openings
from . import kitchen_kit as KK
from . import deep_kitchen as DK
from . import deep_in as DI
from . import deep_out as DO
from . import deep_works as DW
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
BLACK_ = (0.10, 0.10, 0.11, 1.0)
_VARIANT = ["family"]


# ── the shell: kitchen, family room, front hall, the floor above ───
UP, UP_CEIL = 3.05, 5.55                      # the floor above the hall: its boards, its ceiling
WELL_E, WELL_N, WELL_S = -5.38, -0.10, -3.385   # the stair's hole in it (its W side is the house wall)
STAIR_N, GOING, RISE = 17, 0.27, 3.05 / 17.0
STAIR_X = HALL_X + 1.14                       # the open side: newel, string, balusters, rail


def hung_on():
    """the same walls where the boards are: the face that pictures, switches and hooks sit on"""
    d = 0.013
    return {k: DK.Face(f.x + (f.s * d if f.ax else 0.0), f.y + (0.0 if f.ax else f.s * d), f.n) for k, f in faces().items()}


def faces():
    """the room faces of the walls, to hang things on"""
    return {"N": DK.Face(0.0, YN, '-Y'), "S": DK.Face(0.0, YS, '+Y'), "E": DK.Face(XE, 0.0, '-X'), "W": DK.Face(XW, 0.0, '+X'),
            "FS": DK.Face(0.0, FR_Y + 0.1, '+Y'), "FN": DK.Face(0.0, -0.1, '-Y'), "FE": DK.Face(XE, 0.0, '-X'), "FW": DK.Face(XW, 0.0, '+X'),
            "HW": DK.Face(HALL_X + 0.1, 0.0, '+X'), "HE": DK.Face(X0 - 0.1, 0.0, '-X'), "HN": DK.Face(0.0, YN, '-Y'), "HS": DK.Face(0.0, FR_Y + 0.1, '+Y')}


def build_shell():
    keep, DK.G.AUTO_CHAMFER = getattr(DK.G, "AUTO_CHAMFER", True), False     # two lengths of one wall meet without a groove
    try:
        _shell_walls()
    finally:
        DK.G.AUTO_CHAMFER = keep
    F = faces()
    build_trim(F)
    build_boards(F)
    build_back_door(F)


def _shell_walls():
    make_floor("Floor", ((HALL_X + X1) / 2.0, (FR_Y + Y1) / 2.0, 0.0), size_x=X1 - HALL_X + 0.4, size_y=Y1 - FR_Y + 0.4,
               palette={"vinyl": WOOD_FLOOR, "seam": (0.44, 0.32, 0.21, 1.0)}, style="plank", plank_w=0.19, plank_axis='Y')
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
    make_wall("Hall_Wall_W", (HALL_X, (FR_Y + Y1) / 2.0, 0), length=Y1 - FR_Y + 0.4, height=CEIL + 0.10, axis='Y', palette=PAL_FR,
              baseboard_face_sign=+1)
    make_wall_with_openings("Hall_Wall_N", ((HALL_X + X0) / 2.0, Y1, 0), length=X0 - HALL_X, height=CEIL, axis='X',
                            palette=PAL_FR, baseboard_face_sign=-1, openings=[(-5.55, 1.04, 0.95, 2.08)])
    make_wall("Hall_Wall_S", ((HALL_X + X0) / 2.0, FR_Y, 0), length=X0 - HALL_X, height=CEIL, axis='X', palette=PAL_FR,
              baseboard_face_sign=+1)
    # the ceiling: whole over the kitchen and the family room, cut round the stair's well in the hall
    tile = (0.95, 0.94, 0.91, 1.0)
    cx0, cx1, y0, y1, xh = HALL_X - 0.2, X1 + 0.2, FR_Y - 0.2, Y1 + 0.2, X0 - 0.2

    def slab(nm, a, b, c, d, z0, z1, col):
        make_box(nm, ((a + b) / 2.0, (c + d) / 2.0, (z0 + z1) / 2.0), (b - a, d - c, z1 - z0), col, chamfer=0.0)
    slab("Ceil_Plane", xh, cx1, y0, y1, CEIL, CEIL + 0.10, tile)
    slab("Ceil_Hall_N", cx0, xh, WELL_N, y1, CEIL, CEIL + 0.10, tile)
    slab("Ceil_Hall_E", WELL_E, xh, WELL_S, WELL_N, CEIL, CEIL + 0.10, tile)
    slab("Ceil_Hall_S", cx0, xh, y0, WELL_S, CEIL, CEIL + 0.10, tile)


def build_boards(F):
    """THE BOARDED WALLS AND CEILINGS (2026-12-25). Metres of blank plaster are where a painter invents a window, a
    different one in each picture. Over the wainscot the ground floor is painted boards, level, with a groove
    between; overhead boards between the beams. Everything hung on these walls hangs on the boards' face."""
    top, w0 = CEIL - 0.115, 0.925
    k, f = PAL["wall"], PAL_FR["wall"]
    dy0, dy1 = DOOR_HALL_Y - 0.55, DOOR_HALL_Y + 0.55
    with DK.bag("Wall_Boards_Kitchen"):
        DK.boards(F["W"], "Boards_W", YS, 6.14, w0, top, k, holes=((dy0, dy1, 0.0, 2.24), (4.09, 5.11, 0.0, 2.20)))
        DK.boards(F["W"], "Boards_W_Low", YS, dy0, 0.15, w0, k, holes=((9.0, 9.1, 0.0, 0.1),))
        DK.boards(F["E"], "Boards_E", YS, YN, w0, top, k, holes=((DOOR_E_Y - 0.55, DOOR_E_Y + 0.55, 0.0, 2.22), (MUD_DOOR_Y - 0.55, MUD_DOOR_Y + 0.55, 0.0, 2.24), (WIN_E[0] - 0.86, WIN_E[0] + 0.86, 0.9, 2.26)))
        DK.boards(F["E"], "Boards_E_Low", YS, DOOR_E_Y - 0.55, 0.15, w0, k, holes=((9.0, 9.1, 0.0, 0.1),))
        DK.boards(F["E"], "Boards_E_Low2", MUD_DOOR_Y + 0.55, YN, 0.15, w0, k, holes=((9.0, 9.1, 0.0, 0.1),))
        DK.boards(F["N"], "Boards_N", 1.93, XE, w0, top, k, holes=((9.0, 9.1, 0.0, 0.1),))
        DK.boards(F["N"], "Boards_N_High", XW, 1.93, 2.30, top, k, holes=((RANGE_X - 0.19, RANGE_X + 0.19, 0.0, 3.0),))
        DK.boards(F["S"], "Boards_S_W", XW, -2.12, w0, top, k, holes=((9.0, 9.1, 0.0, 0.1),))
        DK.boards(F["S"], "Boards_S_E", 3.12, XE, w0, top, k, holes=((9.0, 9.1, 0.0, 0.1),))
    with DK.bag("Wall_Boards_Family"):
        for nm, a, b in (("W", FR_Y + 0.1, -0.1), ("E", FR_Y + 0.1, -0.1)):
            DK.boards(F["F" + nm], f"FR_Boards_{nm}", a, b, w0, top, f, holes=((9.0, 9.1, 0.0, 0.1),))
        DK.boards(F["FS"], "FR_Boards_S", XW, XE, 0.15, top, f, holes=((-3.36, -1.44, 0.83, 2.32),))
        DK.boards(F["FN"], "FR_Boards_N_W", XW, -2.12, w0, top, f, holes=((9.0, 9.1, 0.0, 0.1),))
        DK.boards(F["FN"], "FR_Boards_N_E", 3.12, XE, w0, top, f, holes=((9.0, 9.1, 0.0, 0.1),))
        for nm, a, b in (("W", FR_Y + 0.12, -0.12), ("E", FR_Y + 0.12, -0.12)):
            DK.wainscot(F["F" + nm], f"FR_Wainscot_{nm}", a, b, TRIM, h=0.90)
        DK.wainscot(F["FN"], "FR_Wainscot_N_W", XW + 0.02, -2.16, TRIM, h=0.90)
        DK.wainscot(F["FN"], "FR_Wainscot_N_E", 3.16, XE - 0.02, TRIM, h=0.90)
    with DK.bag("Wall_Boards_Hall"):
        h0 = 0.985
        DK.boards(F["HW"], "Hall_Boards_W", WELL_N, YN, h0, top, f, holes=((9.0, 9.1, 0.0, 0.1),))
        DK.boards(F["HE"], "Hall_Boards_E", FR_Y + 0.1, YN, h0, top, f, holes=((dy0, dy1, 0.0, 2.24),))
        DK.boards(F["HN"], "Hall_Boards_N", HALL_X + 0.1, X0 - 0.1, 0.15, top, f, holes=((-6.10, -5.00, 0.0, 2.22),))
        DK.boards(F["HS"], "Hall_Boards_S", STAIR_X, X0 - 0.1, 0.15, top, f, holes=((9.0, 9.1, 0.0, 0.1),))
    wh = (0.95, 0.94, 0.91, 1.0)
    with DK.bag("Ceil_Boards"):
        bs = [YS, 1.30, 2.62, 3.94, 5.26, YN]
        for i, (a, b) in enumerate(zip(bs, bs[1:])):
            DK.ceiling_boards(f"Ceil_Boards_{i}", XW + 0.09, XE - 0.09, a + (0.07 if i else 0.09), b - (0.07 if i < 4 else 0.09), CEIL, wh)
        xs, ys = [XW, -1.70, 2.90, XE], [FR_Y + 0.1, -3.75, -1.45, -0.1]
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            for j, (c, d) in enumerate(zip(ys, ys[1:])):
                DK.ceiling_boards(f"FR_Ceil_Boards_{i}_{j}", a + 0.08, b - 0.08, c + 0.08, d - 0.08, CEIL, wh)
        DK.ceiling_boards("Hall_Ceil_Boards_N", HALL_X + 0.19, X0 - 0.19, WELL_N + 0.03, YN - 0.09, CEIL, wh, along='X')
        DK.ceiling_boards("Hall_Ceil_Boards_E", WELL_E + 0.03, X0 - 0.19, WELL_S, WELL_N + 0.03, CEIL, wh, along='X')


def build_trim(F):
    """Skirtings and cornices with a profile, casings on both faces of every doorway, boards and battens
    round the breakfast end, the hall and the family room, beams over the kitchen and the family room."""
    T = TRIM
    with DK.bag("Trim_Kitchen"):
        # skirting, cornice: along each wall between its doorways
        DK.crown(F["N"], "Crown_N", XW, XE, CEIL)
        DK.crown(F["E"], "Crown_E", YS, YN, CEIL)
        DK.crown(F["W"], "Crown_W", YS, YN, CEIL)
        DK.crown(F["S"], "Crown_S", XW, XE, CEIL)
        dy0, dy1 = DOOR_HALL_Y - 0.55, DOOR_HALL_Y + 0.55
        for nm, f, a, b in (("N", "N", 1.92, XE), ("E1", "E", YS, DOOR_E_Y - 0.54), ("E2", "E", DOOR_E_Y + 0.54, MUD_DOOR_Y - 0.55), ("E3", "E", MUD_DOOR_Y + 0.55, YN),
                            ("W1", "W", YS, dy0), ("W2", "W", dy1, 4.10), ("W3", "W", 5.10, 6.15), ("S1", "S", XW, -2.10), ("S2", "S", 3.10, XE)):
            DK.skirting(F[f], "Skirting_" + nm, a, b, T)
        # the wainscot: the breakfast end and the south piers
        DK.wainscot(F["E"], "Wainscot_E2", DOOR_E_Y + 0.56, MUD_DOOR_Y - 0.57, T, h=0.90)
        DK.wainscot(F["N"], "Wainscot_N", 1.94, XE - 0.02, T, h=0.90, skip=((2.5, 4.1),))
        DK.wainscot(F["W"], "Wainscot_W2", dy1 + 0.02, 4.08, T, h=0.90)
        DK.wainscot(F["W"], "Wainscot_W3", 5.12, 6.13, T, h=0.90)
        DK.wainscot(F["S"], "Wainscot_S1", XW + 0.02, -2.12, T, h=0.90)
        DK.wainscot(F["S"], "Wainscot_S2", 3.12, XE - 0.02, T, h=0.90)
        # the cased opening to the family room, on both faces, and its lining
        for f, nm in ((F["S"], "In"), (F["FN"], "Out")):
            DK.casing(f, "FR_Opening_" + nm, 0.50, 5.00, 2.30, T, bar=0.13)
        for s in (-1, 1):
            make_box(f"FR_Opening_Jamb_{s:+d}", (0.50 + s * 2.488, 0.0, 1.15), (0.024, 0.21, 2.30), T, chamfer=0.0)
        make_box("FR_Opening_Lining", (0.50, 0.0, 2.288), (5.00, 0.21, 0.024), T, chamfer=0.0)
        # the doorway to the hall, the pantry's, the back door's, the mudroom's
        for f, nm in ((F["W"], "In"), (F["HE"], "Out")):
            DK.casing(f, "Hall_Doorway_" + nm, DOOR_HALL_Y, 0.90, 2.10, T)
        for s in (-1, 1):
            make_box(f"Hall_Doorway_Jamb_{s:+d}", (X0, DOOR_HALL_Y + s * 0.438, 1.05), (0.21, 0.024, 2.10), T, chamfer=0.0)
            make_box(f"Back_Door_Jamb_{s:+d}", (X1, DOOR_E_Y + s * 0.440, 1.04), (0.24, 0.022, 2.08), T, chamfer=0.0)
            make_box(f"Mud_Doorway_Jamb_{s:+d}", (X1, MUD_DOOR_Y + s * 0.438, 1.05), (0.21, 0.024, 2.10), T, chamfer=0.0)
        make_box("Hall_Doorway_Lining", (X0, DOOR_HALL_Y, 2.088), (0.21, 0.90, 0.024), T, chamfer=0.0)
        make_box("Back_Door_Lining", (X1, DOOR_E_Y, 2.069), (0.24, 0.90, 0.022), T, chamfer=0.0)
        make_box("Mud_Doorway_Lining", (X1, MUD_DOOR_Y, 2.088), (0.21, 0.90, 0.024), T, chamfer=0.0)
        DK.casing(F["E"], "Back_Door", DOOR_E_Y, 0.90, 2.08, T)
        DK.casing(DK.Face(X1 + 0.1, 0.0, '+X'), "Back_Door_Outside", DOOR_E_Y, 0.90, 2.08, T)
        DK.casing(F["E"], "Mud_Doorway", MUD_DOOR_Y, 0.90, 2.10, T)
        DK.casing(DK.Face(X1 + 0.1, 0.0, '+X'), "Mud_Doorway_Out", MUD_DOOR_Y, 0.90, 2.10, T)
        make_box("Hall_Threshold", (X0, DOOR_HALL_Y, 0.008), (0.24, 0.87, 0.016), OAK_DK, chamfer=0.0)
        make_box("Back_Door_Threshold", (X1, DOOR_E_Y, 0.012), (0.26, 0.87, 0.024), OAK_DK, chamfer=0.0)
        make_box("Mud_Threshold", (X1, MUD_DOOR_Y, 0.008), (0.24, 0.87, 0.016), OAK_DK, chamfer=0.0)
        # four beams across the kitchen, clear of every lamp
        for k, by in enumerate((1.30, 2.62, 3.94, 5.26)):
            make_box(f"Ceil_Beam_{k}", (0.0, by, CEIL - 0.055), (XE - XW - 0.02, 0.15, 0.11), T, chamfer=0.012)
    with DK.bag("Trim_Family"):
        for nm, f, a, b in (("S", "FS", XW, XE), ("E", "FE", FR_Y + 0.1, -0.1), ("W", "FW", FR_Y + 0.1, -0.1), ("N1", "FN", XW, -2.14), ("N2", "FN", 3.14, XE)):
            DK.skirting(F[f], "FR_Skirting_" + nm, a, b, T)
        for nm, f, a, b in (("S", "FS", XW, XE), ("E", "FE", FR_Y + 0.1, -0.1), ("W", "FW", FR_Y + 0.1, -0.1), ("N", "FN", XW, XE)):
            DK.crown(F[f], "FR_Crown_" + nm, a, b, CEIL)
        # a coffered ceiling: two beams each way, the fan in the middle field
        for k, by in enumerate((-1.45, -3.75)):
            make_box(f"FR_Beam_X_{k}", (0.0, by, CEIL - 0.055), (XE - XW - 0.02, 0.15, 0.11), T, chamfer=0.012)
        for k, bx in enumerate((-1.70, 2.90)):
            for j, (a, b) in enumerate(((FR_Y + 0.12, -3.83), (-3.67, -1.53), (-1.37, -0.12))):
                make_box(f"FR_Beam_Y_{k}_{j}", (bx, (a + b) / 2.0, CEIL - 0.055), (0.15, b - a, 0.11), T, chamfer=0.012)
    with DK.bag("Trim_Hall"):
        for nm, f, a, b in (("W", "HW", 1.05, YN), ("E1", "HE", FR_Y + 0.1, DOOR_HALL_Y - 0.55), ("E2", "HE", DOOR_HALL_Y + 0.55, YN), ("S", "HS", HALL_X + 0.1, X0 - 0.1),
                            ("N1", "HN", HALL_X + 0.1, -6.12), ("N2", "HN", -4.98, X0 - 0.1)):
            DK.skirting(F[f], "Hall_Skirting_" + nm, a, b, T)
        for nm, f, a, b in (("W", "HW", WELL_N, YN), ("E", "HE", FR_Y + 0.1, YN), ("N", "HN", HALL_X + 0.1, X0 - 0.1), ("S", "HS", HALL_X + 0.1, X0 - 0.1)):
            DK.crown(F[f], "Hall_Crown_" + nm, a, b, CEIL)
        DK.wainscot(F["HW"], "Hall_Wainscot_W", 1.10, YN - 0.02, T, h=0.96)
        DK.wainscot(F["HE"], "Hall_Wainscot_E1", FR_Y + 0.12, DOOR_HALL_Y - 0.57, T, h=0.96)
        DK.wainscot(F["HE"], "Hall_Wainscot_E2", DOOR_HALL_Y + 0.57, YN - 0.02, T, h=0.96)


def build_back_door(F0):
    F = hung_on()
    # (2026-11-10) the back door's light is GLASS: "Bianca is at the back porch with the wicker chair ...
    # looks up when Sam comes in" (ch15). The leaf is joinery now: a six-pane light over two panels.
    door_col = (0.92, 0.91, 0.87, 1.0)
    with DK.bag("Back_Door"):
        DK.door_leaf("Back_Door", (X1 + 0.02, DOOR_E_Y + 0.43), 0.86, 2.045, -math.pi / 2.0, door_col, z0=0.024, panels=((0.10, 0.50),), glass=(0.565, 0.93), muntins=(2, 2), knob_col=KK.NICKEL)
        F["E"].box("Back_Door_Deadbolt", DOOR_E_Y - 0.37, -0.10, 1.16, 0.05, 0.035, 0.05, KK.NICKEL)
        F["E"].box("Back_Door_Mat", DOOR_E_Y, 0.10, 0.009, 0.80, 0.48, 0.018, (0.42, 0.36, 0.28, 1.0), chamfer=0.006)
    # THE GREEN TERRYCLOTH ROBE on its hook by the back door: "the green terrycloth robe is on the hook by the
    # back door" (ch22). Strips by name (Green_Robe) in the views where she wears it: the hook stays.
    ry = DOOR_E_Y + 0.80
    with DK.bag("Robe_Hook"):
        F["E"].box("Robe_Hook_Board", ry, 0.0, 1.74, 0.34, 0.024, 0.10, OAK_DK)
        for s in (-1, 1):
            F["E"].tube(f"Robe_Hook_{s:+d}", [(ry + s * 0.10, 0.02, 1.76), (ry + s * 0.10, 0.075, 1.735), (ry + s * 0.10, 0.095, 1.775)], 0.010, DK.IRON, segments=6)
            F["E"].tube(f"Robe_Hook_Low_{s:+d}", [(ry + s * 0.10, 0.02, 1.72), (ry + s * 0.10, 0.045, 1.70), (ry + s * 0.10, 0.055, 1.72)], 0.009, DK.IRON, segments=6)
    green, green_dk = (0.30, 0.52, 0.36, 1.0), (0.24, 0.43, 0.30, 1.0)
    with DK.bag("Green_Robe"):
        u = ry - 0.10
        fd = DK.hung(F["E"], "Green_Robe", u, 1.775, 1.16, 0.46, green, out=0.035, depth=0.17, folds=5, sleeves=0.52, collar="shawl", open_front=True, seed=4)
        F["E"].tube("Green_Robe_Belt", [(u - 0.235, fd - 0.10, 1.10), (u - 0.12, fd + 0.018, 1.075), (u + 0.02, fd + 0.034, 1.065), (u + 0.13, fd + 0.018, 1.075), (u + 0.235, fd - 0.10, 1.10)], 0.021, green_dk, segments=7)
        for k, (a, z) in enumerate(((0.045, 0.70), (-0.012, 0.62))):
            F["E"].tube(f"Green_Robe_Belt_End_{k}", [(u + 0.02, fd + 0.044, 1.06), (u + 0.02 + a * 0.6, fd + 0.050, 0.92), (u + 0.02 + a, fd + 0.036, z)], 0.019, green_dk, segments=7)
        F["E"].box("Green_Robe_Pocket", u + 0.12, fd - 0.026, 0.92, 0.13, 0.026, 0.15, green_dk, chamfer=0.008)
    with DK.bag("Switches"):
        for nm, f, uu, z in (("Switch_Hall", F["W"], DOOR_HALL_Y + 0.62, 1.20), ("Switch_Back", F["E"], DOOR_E_Y - 0.62, 1.20), ("Switch_FR", F["S"], -2.26, 1.20),
                             ("Switch_Mud", F["E"], MUD_DOOR_Y - 0.66, 1.20), ("Switch_FR_In", F["FN"], 3.34, 1.20), ("Switch_Front", F["HN"], -4.80, 1.20)):
            f.ring(nm, uu, z, 0.115, 0.125, [(0.0, 0.0), (0.0, 0.006), (0.006, 0.012)], DK.WHITE, cap=True)
            for s in (-1, 1):
                f.box(f"{nm}_Rocker_{s:+d}", uu + s * 0.024, 0.010, z, 0.030, 0.010, 0.062, (0.98, 0.97, 0.94, 1.0), chamfer=0.003)
        for nm, f, uu, z in (("Outlet_East", F["E"], 2.20, 0.48), ("Outlet_FR", F["FS"], -1.14, 0.34), ("Outlet_FR_W", F["FW"], -1.30, 0.34), ("Outlet_Counter_W", F["N"], -2.80, 1.16), ("Outlet_Counter_E", F["N"], 1.72, 1.16), ("Outlet_Counter_M", F["N"], -1.74, 1.16),
                             ("PhoneJack_Plate", F["W"], 3.40, 0.42), ("Outlet_Hall", F["HW"], 4.10, 0.34)):
            f.ring(nm, uu, z, 0.078, 0.122, [(0.0, 0.0), (0.0, 0.010), (0.006, 0.016)], DK.WHITE, cap=True)
            if "Phone" not in nm:
                for s in (-1, 1):
                    f.box(f"{nm}_Socket_{s:+d}", uu, 0.014, z + s * 0.027, 0.034, 0.006, 0.030, (0.84, 0.83, 0.80, 1.0), chamfer=0.002)
                    for e in (-1, 1):
                        f.box(f"{nm}_Slot_{s:+d}_{e:+d}", uu + e * 0.007, 0.0195, z + s * 0.029, 0.003, 0.002, 0.012, BLACK_, chamfer=0.0)
        # what runs the house: the thermostat by the hall doorway, a return grille
        F["HE"].ring("Thermostat", DOOR_HALL_Y + 0.80, 1.50, 0.12, 0.12, [(0.0, 0.0), (0.0, 0.018), (0.010, 0.026)], DK.WHITE, cap=True)
        F["HE"].cyl("Thermostat_Dial", DOOR_HALL_Y + 0.80, 0.030, 1.50, 0.038, 0.012, (0.30, 0.32, 0.34, 1.0), segments=20)


def build_stair():
    """THE STAIR: seventeen risers of 17.9 cm on a 27 cm going, south from the front door's end of the hall up
    to a real floor. "A voice calls up the stairs" · "The middle three stairs creak" · "She stands at the top of
    the stairs a second longer than she has to." Newel, turned rail, balusters into a close string, a second
    rail on the wall; the well's edge trimmed; the hall closet under the upper flight ("the album in the hall
    closet", ch5)."""
    slope = RISE / GOING
    ang = math.atan(slope)
    x_in, x_out = HALL_X + 0.10, STAIR_X - 0.06          # the flight: from the house wall to its open side
    wall = PAL_FR["wall"]

    def nose(y):                                          # the line of the nosings
        return RISE + (0.80 + GOING / 2.0 - y) * slope
    with DK.bag("Stair"):
        for k in range(STAIR_N - 1):
            y, h = 0.80 - k * GOING, RISE * (k + 1)
            zb = max(0.0, h - 0.62)
            make_box(f"Stair_Riser_{k}", ((x_in + x_out) / 2.0, y, (zb + h - 0.036) / 2.0), (x_out - x_in, GOING, h - 0.036 - zb), TRIM, chamfer=0.0)
            make_box(f"Stair_Tread_{k}", ((x_in + x_out) / 2.0, y + 0.016, h - 0.018), (x_out - x_in, GOING + 0.032, 0.036), OAK, chamfer=0.010)
            make_box(f"Stair_Tread_{k}_Cove", ((x_in + x_out) / 2.0, y + GOING / 2.0 + 0.009, h - 0.047), (x_out - x_in, 0.018, 0.022), TRIM, chamfer=0.0)
        make_box("Stair_Landing_Nose", ((x_in + x_out) / 2.0, WELL_S + 0.012, UP - 0.018), (x_out - x_in, 0.10, 0.036), OAK, chamfer=0.010)
        make_box("Stair_Landing_Riser", ((x_in + x_out) / 2.0, WELL_S - 0.01, UP - 0.12), (x_out - x_in, 0.02, 0.17), TRIM, chamfer=0.0)
        # the side: a panelled wall under the flight, the string on its slope, the wall's back end
        y0, y1 = 0.80 + GOING / 2.0, -3.50
        yc = y0 - (CEIL - 0.03) / slope
        make_prism("Stair_Spandrel", (STAIR_X - 0.04, 0.0, 0.0), [(y0, 0.0), (y0, 0.03), (yc, CEIL - 0.001), (y1, CEIL - 0.001), (y1, 0.0)], 0.04, wall, axis="X")
        make_box("Stair_Spandrel_Back", ((x_in + STAIR_X - 0.06) / 2.0, y1 + 0.03, CEIL / 2.0), (STAIR_X - 0.06 - x_in, 0.06, CEIL - 0.002), wall, chamfer=0.0)
        L = (y0 - WELL_S) / math.cos(ang)
        ym = (y0 + WELL_S) / 2.0
        make_rot_box("Stair_String", (STAIR_X, ym, nose(ym) - 0.055), (0.050, L, 0.24), TRIM, roll=-ang)
        make_rot_box("Stair_String_Cap", (STAIR_X, ym, nose(ym) + 0.085), (0.085, L, 0.032), OAK_DK, roll=-ang)
        S = DK.Face(STAIR_X - 0.02, 0.0, '+X')
        DK.skirting(S, "Stair_Skirting", -2.18, y0 - 0.02, TRIM)
        DK.skirting(S, "Stair_Skirting_B", y1, -3.06, TRIM)
        for k, (a, b) in enumerate(((0.26, 0.90), (-0.54, 0.16), (-1.34, -0.64), (-2.14, -1.44))):
            top = min(CEIL - 0.25, nose(b) - 0.30)
            if top > 0.42:
                S.ring(f"Stair_Panel_{k}", (a + b) / 2.0, (0.24 + top) / 2.0, b - a - 0.04, top - 0.24, [(0.0, 0.0), (0.0, 0.010), (0.016, 0.022), (0.034, 0.012), (0.040, 0.0)], TRIM)
        # newels: at the foot, at the head, at the corner of the well above
        for nm, nx, ny, zb, zt in (("Foot", STAIR_X, 1.02, 0.0, 1.10), ("Head", STAIR_X + 0.03, WELL_S - 0.06, CEIL + 0.02, UP + 1.10), ("Corner", WELL_E + 0.045, WELL_N + 0.045, UP - 0.02, UP + 1.06)):
            make_box(f"Stair_Newel_{nm}", (nx, ny, (zb + zt) / 2.0), (0.095, 0.095, zt - zb), TRIM, chamfer=0.008)
            make_box(f"Stair_Newel_{nm}_Base", (nx, ny, max(zb, UP if zb > 2 else 0.0) + 0.09), (0.125, 0.125, 0.18), TRIM, chamfer=0.010)
            make_box(f"Stair_Newel_{nm}_Collar", (nx, ny, zt - 0.14), (0.120, 0.120, 0.026), TRIM, chamfer=0.008)
            make_box(f"Stair_Newel_{nm}_Cap", (nx, ny, zt + 0.014), (0.135, 0.135, 0.034), OAK_DK, chamfer=0.010)
            DK.soft(f"Stair_Newel_{nm}_Ball", (nx, ny, zt + 0.078), (0.094, 0.094, 0.094), OAK_DK, round=0.95, rings=8, segments=14)

        def rail(nm, a, b, r=0.034):
            make_tube(nm, [a, b], r, OAK_DK, segments=10)
            make_tube(nm + "_Under", [(a[0], a[1], a[2] - 0.030), (b[0], b[1], b[2] - 0.030)], 0.020, OAK_DK, segments=6)
        yt = WELL_S - 0.03
        rail("Stair_Handrail", (STAIR_X, 1.02, nose(1.02) + 0.88), (STAIR_X, yt, nose(yt) + 0.88))
        n = 0
        y = y0 - 0.06
        while y > WELL_S + 0.04:                          # two to a tread, from the string's cap into the rail
            zb, zt = nose(y) + 0.09, nose(y) + 0.865
            make_box(f"Stair_Baluster_{n}", (STAIR_X, y, (zb + zt) / 2.0), (0.034, 0.034, zt - zb), TRIM, chamfer=0.0)
            n += 1
            y -= GOING / 2.0
        # the rail on the house wall, on brackets, all the way up
        wx = HALL_X + 0.10
        make_tube("Stair_Wall_Rail", [(wx + 0.02, 0.98, nose(0.90) + 0.86), (wx + 0.075, 0.90, nose(0.90) + 0.88), (wx + 0.075, WELL_S + 0.02, nose(WELL_S + 0.02) + 0.88), (wx + 0.02, WELL_S - 0.08, nose(WELL_S) + 0.90)], 0.026, OAK_DK, segments=9)
        for k in range(4):
            yb = 0.60 - k * 1.18
            zb = nose(yb) + 0.88
            make_tube(f"Stair_Wall_Rail_Bracket_{k}", [(wx, yb, zb - 0.09), (wx + 0.05, yb, zb - 0.085), (wx + 0.075, yb, zb - 0.02)], 0.011, DK.BRASS, segments=6)
        # the well: its edges faced, the balustrade round it on the floor above
        make_box("Stair_Well_Fascia_E", (WELL_E - 0.010, (WELL_N + WELL_S) / 2.0, (CEIL + UP) / 2.0), (0.020, WELL_N - WELL_S, UP - CEIL + 0.05), TRIM, chamfer=0.0)
        make_box("Stair_Well_Fascia_N", ((x_in + WELL_E) / 2.0, WELL_N - 0.010, (CEIL + UP) / 2.0), (WELL_E - x_in, 0.020, UP - CEIL + 0.05), TRIM, chamfer=0.0)
        make_box("Stair_Well_Bead_E", (WELL_E - 0.002, (WELL_N + WELL_S) / 2.0, CEIL - 0.012), (0.045, WELL_N - WELL_S, 0.024), TRIM, chamfer=0.0)
        make_box("Stair_Well_Bead_N", ((x_in + WELL_E) / 2.0, WELL_N - 0.002, CEIL - 0.012), (WELL_E - x_in, 0.045, 0.024), TRIM, chamfer=0.0)
        ux, uy = WELL_E + 0.045, WELL_N + 0.045
        rail("Stair_Gallery_Rail_E", (ux, WELL_S - 0.06, UP + 0.94), (ux, uy, UP + 0.94))
        rail("Stair_Gallery_Rail_N", (x_in, uy, UP + 0.94), (ux, uy, UP + 0.94))
        make_box("Stair_Gallery_Curb_E", (ux, (WELL_S + uy) / 2.0, UP + 0.02), (0.075, uy - WELL_S, 0.04), TRIM, chamfer=0.0)
        make_box("Stair_Gallery_Curb_N", ((x_in + ux) / 2.0, uy, UP + 0.02), (ux - x_in, 0.075, 0.04), TRIM, chamfer=0.0)
        m = int((uy - WELL_S) / 0.135)
        for k in range(1, m):
            make_box(f"Stair_Gallery_Baluster_E_{k}", (ux, WELL_S + (uy - WELL_S) * k / m, UP + 0.475), (0.034, 0.034, 0.87), TRIM, chamfer=0.0)
        m = int((ux - x_in) / 0.135)
        for k in range(1, m):
            make_box(f"Stair_Gallery_Baluster_N_{k}", (x_in + (ux - x_in) * k / m, uy, UP + 0.475), (0.034, 0.034, 0.87), TRIM, chamfer=0.0)
    with DK.bag("Stair_Pictures"):                       # the family, going up the wall with the flight
        W = DK.Face(HALL_X + 0.10, 0.0, '+X')
        for k in range(8):
            y = 0.52 - k * 0.50
            z = nose(y) + 1.42 + (0.10 if k % 2 else -0.06)
            w, h = ((0.30, 0.38), (0.36, 0.28), (0.26, 0.32), (0.34, 0.42))[k % 4]
            DK.wall_picture(W, f"Stair_Picture_{k}", y, z, w, h, (DK.OAK_DK, DK.IRON, DK.BRASS)[k % 3], art=(k * 3 + 1) % 4, bar=0.028)
            if k % 2 == 0 and k < 7:
                DK.wall_picture(W, f"Stair_Picture_Low_{k}", y - 0.02, z - h / 2.0 - 0.22, 0.24, 0.19, DK.OAK_DK, art=(k + 2) % 4, bar=0.024)
    # the hall closet under the upper flight
    cy = -2.62
    S = DK.Face(STAIR_X - 0.02, 0.0, '+X')
    with DK.bag("Hall_Closet"):
        DK.casing(S, "Hall_Closet_Casing", cy, 0.70, 1.94, TRIM, bar=0.075)
        DK.door_leaf("Hall_Closet_Door", (STAIR_X + 0.004, cy + 0.335), 0.67, 1.93, -math.pi / 2.0, KK.WHITE_SHAKER, t=0.030, panels=((0.07, 0.42), (0.49, 0.94)), cols=1, knob_col=KK.NICKEL)


def build_upstairs():
    """THE FLOOR ABOVE THE HALL (2026-12-25; the last drafts' "it rises into a dark well"): the landing at the
    stair's head, the gallery along the well, a window onto the back yard, the lamp, the linen cupboard, her
    parents' door, and at the north end Sam's door standing ajar on her blue room (sam_bedroom: its door is in
    the south wall, its window over the cul-de-sac). "A pause. The sound of feet on the floor above. A door."""
    x0, x1, y0, y1 = HALL_X, X0 + 0.2, FR_Y, 1.50
    wall, T = PAL_FR, TRIM
    carpet = (0.72, 0.67, 0.58, 1.0)

    def slab(nm, a, b, c, d, z0, z1, col):
        make_box(nm, ((a + b) / 2.0, (c + d) / 2.0, (z0 + z1) / 2.0), (b - a, d - c, z1 - z0), col, chamfer=0.0)
    slab("Up_Carpet_N", x0 - 0.2, x1 + 0.1, WELL_N, y1 + 0.1, CEIL + 0.10, UP, carpet)
    slab("Up_Carpet_E", WELL_E, x1 + 0.1, WELL_S, WELL_N, CEIL + 0.10, UP, carpet)
    slab("Up_Carpet_S", x0 - 0.2, x1 + 0.1, y0 - 0.2, WELL_S, CEIL + 0.10, UP, carpet)
    hh = UP_CEIL - UP
    z = CEIL + 0.10                                       # the house wall runs on up past the floor's edge
    make_wall_with_openings("Up_Wall_W", (x0, (y0 + y1) / 2.0, 0), length=y1 - y0 + 0.4, height=UP_CEIL - z, axis='Y', palette=wall, baseboard_face_sign=1, openings=[], base_z=z)
    make_wall_with_openings("Up_Wall_S", ((x0 + x1) / 2.0, y0, 0), length=x1 - x0, height=hh, axis='X', palette=wall, baseboard_face_sign=1, openings=[(-5.60, 1.42, 0.95, 1.30)], base_z=UP)
    make_wall_with_openings("Up_Wall_E", (x1, (y0 + y1) / 2.0, 0), length=y1 - y0 + 0.2, height=hh, axis='Y', palette=wall, baseboard_face_sign=-1, openings=[], base_z=UP)
    make_wall_with_openings("Up_Wall_N", ((x0 + x1) / 2.0, y1, 0), length=x1 - x0, height=hh, axis='X', palette=wall, baseboard_face_sign=-1, openings=[(-4.95, 1.03, 0.84, 2.06)], base_z=UP)
    slab("Up_Ceil", x0 - 0.2, x1 + 0.2, y0 - 0.2, 7.3, UP_CEIL, UP_CEIL + 0.10, (0.95, 0.94, 0.91, 1.0))
    FW, FS = DK.Face(x0 + 0.1, 0.0, '+X', UP), DK.Face(0.0, y0 + 0.1, '+Y', UP)
    FE, FN = DK.Face(x1 - 0.1, 0.0, '-X', UP), DK.Face(0.0, y1 - 0.1, '-Y', UP)
    with DK.bag("Up_Trim"):
        DK.skirting(FW, "Up_Skirting_W0", y0 + 0.1, WELL_S, T)
        DK.skirting(FW, "Up_Skirting_W1", WELL_N + 0.09, y1 - 0.1, T)
        DK.skirting(FS, "Up_Skirting_S", x0 + 0.1, x1 - 0.1, T)
        DK.skirting(FE, "Up_Skirting_E0", y0 + 0.1, -4.66, T)
        DK.skirting(FE, "Up_Skirting_E1", -3.64, -1.46, T)
        DK.skirting(FE, "Up_Skirting_E2", -0.34, y1 - 0.1, T)
        DK.skirting(FN, "Up_Skirting_N", x0 + 0.1, -5.48, T)
        for f, a, b, nm in ((FW, y0 + 0.1, y1 - 0.1, "W"), (FE, y0 + 0.1, y1 - 0.1, "E"), (FS, x0 + 0.1, x1 - 0.1, "S"), (FN, x0 + 0.1, x1 - 0.1, "N")):
            DK.crown(f, "Up_Crown_" + nm, a, b, hh)
        DK.casing(FN, "Up_Sam_Door", -4.95, 0.84, 2.06, T)
        for s in (-1, 1):
            make_box(f"Up_Sam_Door_Jamb_{s:+d}", (-4.95 + s * 0.409, y1, UP + 1.03), (0.022, 0.21, 2.06), T, chamfer=0.0)
        make_box("Up_Sam_Door_Lining", (-4.95, y1, UP + 2.049), (0.84, 0.21, 0.022), T, chamfer=0.0)
        DK.casing(FE, "Up_Parents_Door", -4.15, 0.84, 2.06, T)
        DK.casing(FE, "Up_Linen", -0.90, 0.92, 2.06, T)
    with DK.bag("Up_Doors"):
        # Sam's door, opened inwards a hand's breadth; her parents' and the linen cupboard's, shut
        DK.door_leaf("Up_Sam_Door", (-4.545, y1 + 0.08), 0.80, 2.03, math.pi - 1.0, KK.WHITE_SHAKER, z0=UP + 0.012, panels=((0.08, 0.43), (0.50, 0.93)))
        DK.door_leaf("Up_Parents_Door", (x1 - 0.108, -4.15 + 0.41), 0.82, 2.04, -math.pi / 2.0, KK.WHITE_SHAKER, z0=UP + 0.010, t=0.034, panels=((0.08, 0.43), (0.50, 0.93)))
        for s in (-1, 1):
            FE.door(f"Up_Linen_Leaf_{s:+d}", -0.90 + s * 0.225, 1.03, 0.44, 2.02, KK.WHITE_SHAKER, t=0.026, rail=0.08)
            DK.knob(FE, f"Up_Linen_Knob_{s:+d}", -0.90 + s * 0.05, 0.026, 1.02, KK.NICKEL)
    with DK.bag("Up_Window"):
        DK.sash_window(FS, "Up_Window", -5.60, 1.42, 0.95, 1.30, lights=(2, 1), blind=0.20)
    with DK.bag("Up_Things"):
        cx = (WELL_E + x1 - 0.1) / 2.0
        DK.drape("Up_Runner", [(-3.35, UP + 0.006), (-3.30, UP + 0.008), (-1.8, UP + 0.008), (-0.4, UP + 0.008), (0.95, UP + 0.008), (1.00, UP + 0.006)], 0.66, (0.52, 0.30, 0.26, 1.0), axis='X', at=cx + 0.03, wave=0.0, thick=0.014, fringe=0.06)
        # on the gallery wall: photographs over a small chest with a lamp; the landing's plant and chair
        for k, (u, zz, w, h, a) in enumerate(((-3.10, 1.60, 0.30, 0.38, 1), (-2.62, 1.66, 0.36, 0.28, 0), (-2.62, 1.30, 0.26, 0.20, 3), (-2.10, 1.58, 0.30, 0.40, 2), (-1.72, 1.52, 0.22, 0.28, 1))):
            DK.wall_picture(FE, f"Up_Photo_{k}", u, zz, w, h, OAK_DK if k % 2 else DK.BRASS, art=a)
        DK.wall_picture(FN, "Up_Photo_N", -5.98, 1.55, 0.50, 0.62, OAK_DK, art=0, bar=0.045)
        DK.wall_picture(FW, "Up_Photo_W", -4.28, 1.62, 0.42, 0.52, OAK_DK, art=2, bar=0.04)
        ux = x1 - 0.1 - 0.16
        for s in (-1, 1):
            for e in (-1, 1):
                make_taper_cyl(f"Up_Table_Leg_{s:+d}_{e:+d}", (ux + s * 0.11, -2.40 + e * 0.32, UP + 0.33), 0.014, 0.022, 0.66, OAK_DK, segments=8)
        make_box("Up_Table_Apron", (ux, -2.40, UP + 0.67), (0.27, 0.70, 0.10), OAK_DK)
        make_box("Up_Table_Top", (ux, -2.40, UP + 0.735), (0.32, 0.80, 0.030), OAK_DK, chamfer=0.008)
        DK.table_lamp("Up_Lamp", ux, -2.60, UP + 0.75, h=0.42, r=0.13)
        DK.book("Up_Book", ux, -2.20, UP + 0.75, 0.15, 0.21, 0.035, (0.30, 0.40, 0.46, 1.0), yaw=0.2)
        DK.pot("Up_Plant_Pot", -4.72, -4.66, UP, 0.15, 0.27, (0.80, 0.78, 0.72, 1.0))
        DK.ficus("Up_Plant", -4.72, -4.66, UP + 0.24, 0.85, 0.24, n=26, leaf_l=0.20, leaf_w=0.10, seed=21)
        DK.basket("Up_Basket", -6.22, -4.62, UP, 0.40, 0.34, 0.34)
        DK.soft("Up_Basket_Linen", (-6.22, -4.62, UP + 0.34), (0.32, 0.26, 0.16), (0.88, 0.86, 0.80, 1.0), round=0.6)
        make_lathe("Up_Lamp_Flush", (cx, -1.65, UP_CEIL - 0.13), [(0.0, 0.0), (0.10, 0.012), (0.155, 0.05), (0.165, 0.09), (0.175, 0.09), (0.175, 0.13), (0.0, 0.13)], (1.0, 0.95, 0.84, 1.0), segments=20)
        make_box("Up_Attic_Hatch", (cx, -3.95, UP_CEIL - 0.014), (0.62, 0.90, 0.028), T, chamfer=0.008)
        make_cyl("Up_Smoke_Detector", (cx, -0.35, UP_CEIL - 0.020), 0.065, 0.040, DK.WHITE, segments=16)
    # what her door shows of her room: the blue wall, the carpet, the dresser, the window over the street
    blue = {"wall": (0.50, 0.62, 0.86, 1.0), "baseboard": T}
    bx0, bx1, bz = -6.55, -4.25, UP
    slab("Up_Sam_Carpet", bx0 - 0.1, bx1 + 0.1, y1 + 0.1, 7.2, UP - 0.10, UP, (0.74, 0.70, 0.62, 1.0))
    make_wall_with_openings("Up_Sam_Wall_E", (bx1, 4.35, 0), length=5.5, height=hh, axis='Y', palette=blue, baseboard_face_sign=-1, openings=[], base_z=bz)
    make_wall_with_openings("Up_Sam_Wall_W", (bx0, 4.35, 0), length=5.5, height=hh, axis='Y', palette=blue, baseboard_face_sign=1, openings=[], base_z=bz)
    make_wall_with_openings("Up_Sam_Wall_N", ((bx0 + bx1) / 2.0, 7.1, 0), length=bx1 - bx0 + 0.2, height=hh, axis='X', palette=blue, baseboard_face_sign=-1, openings=[(-5.40, 1.46, 1.30, 1.40)], base_z=bz)
    with DK.bag("Up_Sam_Room"):
        B = DK.Face(0.0, 7.0, '-Y', UP)
        DK.sash_window(B, "Up_Sam_Window", -5.40, 1.46, 1.30, 1.40, units=2)
        for s in (-1, 1):
            DK.curtain(B, f"Up_Sam_Curtain_{s:+d}", -5.40 + s * 0.74, 0.34, 2.30, 0.55, 0.10, (0.90, 0.90, 0.88, 1.0), waves=4)
        B.cyl("Up_Sam_Curtain_Rod", -5.40, 0.10, 2.32, 0.014, 2.00, KK.NICKEL, along='u')
        E = DK.Face(bx0 + 0.1, 0.0, '+X', UP)
        E.box("Up_Sam_Dresser", 3.10, 0.02, 0.42, 1.10, 0.42, 0.84, OAK)
        for r in range(3):
            for c in range(2):
                E.door(f"Up_Sam_Dresser_{r}_{c}", 3.10 + (c - 0.5) * 0.53, 0.18 + r * 0.27, 0.51, 0.25, OAK, d0=0.44, raised=False)
                DK.knob(E, f"Up_Sam_Dresser_Knob_{r}_{c}", 3.10 + (c - 0.5) * 0.53, 0.462, 0.18 + r * 0.27, KK.NICKEL)
        DK.wall_picture(E, "Up_Sam_Mirror", 3.10, 1.45, 0.60, 0.80, DK.WHITE, art=0, bar=0.05)


# ── the north run ─────────────────────────────────────────────────
TEAL = (0.37, 0.50, 0.50, 1.0)                  # the plate's cupboards: a grey sea green
TEAL_DK = (0.29, 0.40, 0.41, 1.0)
DEPTH_N = 0.62


def rrect(cx, cy, w, d, r, z, n=4):
    """a rounded rectangle lying flat: one ring for a loft"""
    out = []
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for k in range(n + 1):
            a = math.pi / 2.0 * (i + k / float(n))
            out.append((cx + sx * (w / 2.0 - r) + r * math.cos(a), cy + sy * (d / 2.0 - r) + r * math.sin(a), z))
    return out


def _cab(B, nm, x0, x1, kind, z_lo=0.115, z_hi=None, col=TEAL):
    """one bay of base cabinet fronts on the face B: 'door', 'pair', 'drawers', 'sink'"""
    top = TOP_Z - 0.055 if z_hi is None else z_hi
    g = 0.006
    w, cx = x1 - x0 - g, (x0 + x1) / 2.0
    if kind == "drawers":
        zs = ((z_lo, 0.38), (0.386, 0.65), (0.656, top))
        for k, (a, b) in enumerate(zs):
            B.door(f"{nm}_Drawer_{k}", cx, (a + b) / 2.0, w, b - a, col, rail=0.045)
            for s in ((-1, 1) if w > 0.6 else (0,)):
                DK.knob(B, f"{nm}_Drawer_{k}_Pull_{s}", cx + s * w * 0.25, 0.022, (a + b) / 2.0)
        return
    B.door(f"{nm}_Drawer", cx, (0.755 + top) / 2.0, w, top - 0.755, col, rail=0.035)
    if kind != "sink":
        for s in ((-1, 1) if w > 0.6 else (0,)):
            DK.knob(B, f"{nm}_Drawer_Pull_{s}", cx + s * w * 0.25, 0.022, (0.755 + top) / 2.0)
    if kind == "door":
        B.door(f"{nm}_Door", cx, (z_lo + 0.748) / 2.0, w, 0.748 - z_lo, col)
        DK.knob(B, f"{nm}_Door_Pull", cx + w / 2.0 - 0.035, 0.022, 0.67)
    else:
        for s in (-1, 1):
            B.door(f"{nm}_Door_{s:+d}", cx + s * (w / 4.0 + g / 4.0), (z_lo + 0.748) / 2.0, w / 2.0 - g / 2.0, 0.748 - z_lo, col)
            DK.knob(B, f"{nm}_Door_Pull_{s:+d}", cx + s * 0.040, 0.022, 0.67)


def _upper(nm, x0, x1, n, z0=1.46, z1=2.20, depth=0.34, glazed=()):
    """a run of wall cupboards: doors with a field and a cornice; bays in `glazed` have glass and what stands behind it"""
    N = DK.Face(0.0, YN, '-Y')
    B = DK.Face(0.0, YN - depth, '-Y')
    dw = (x1 - x0) / n
    solid = [k for k in range(n) if k not in glazed]
    with DK.bag(nm):
        for k in range(n):
            a, b = x0 + dw * k, x0 + dw * (k + 1)
            cx = (a + b) / 2.0
            if k in solid:
                make_box(f"{nm}_Carcass_{k}", (cx, YN - depth / 2.0, (z0 + z1) / 2.0), (dw, depth, z1 - z0), TEAL, chamfer=0.0)
                B.door(f"{nm}_Door_{k}", cx, (z0 + z1) / 2.0, dw - 0.006, z1 - z0 - 0.012, TEAL)
                DK.knob(B, f"{nm}_Door_{k}_Pull", cx + (dw / 2.0 - 0.036) * (1 if (k - (x0 > 0)) % 2 == 0 else -1), 0.022, z0 + 0.10)
                continue
            for u, w in ((a + 0.009, 0.018), (b - 0.009, 0.018)):
                make_box(f"{nm}_Side_{k}_{int(w * 1000)}_{int(u * 1000)}", (u, YN - depth / 2.0, (z0 + z1) / 2.0), (w, depth, z1 - z0), TEAL, chamfer=0.0)
            for i, z in enumerate((z0 + 0.009, z0 + 0.25, z0 + 0.49, z1 - 0.009)):
                make_box(f"{nm}_Board_{k}_{i}", (cx, YN - depth / 2.0 + 0.006, z), (dw - 0.036, depth - 0.012, 0.018), TEAL, chamfer=0.0)
            make_box(f"{nm}_Back_{k}", (cx, YN - 0.008, (z0 + z1) / 2.0), (dw - 0.036, 0.016, z1 - z0 - 0.036), (0.88, 0.88, 0.84, 1.0), chamfer=0.0)
            w, h, r = dw - 0.006, z1 - z0 - 0.012, 0.055
            B.ring(f"{nm}_Door_{k}", cx, (z0 + z1) / 2.0, w, h, [(0.0, 0.0), (0.0, 0.018), (0.004, 0.022), (r, 0.022), (r + 0.007, 0.012), (r + 0.007, 0.0)], TEAL)
            B.box(f"{nm}_Door_{k}_Bar", cx, 0.004, (z0 + z1) / 2.0, 0.020, 0.014, h - 2 * r, TEAL, chamfer=0.0)
            for i, z in enumerate((z0 + 0.25, z0 + 0.49)):
                B.box(f"{nm}_Door_{k}_Cross_{i}", cx, 0.004, z, w - 2 * r, 0.013, 0.020, TEAL, chamfer=0.0)
            B.box(f"{nm}_Door_{k}_Glass", cx, 0.006, (z0 + z1) / 2.0, w - 2 * r, 0.004, h - 2 * r, (0.80, 0.88, 0.90, 0.16), chamfer=0.0)
            DK.knob(B, f"{nm}_Door_{k}_Pull", cx + (dw / 2.0 - 0.036) * (1 if k % 2 == 0 else -1), 0.022, z0 + 0.10)
            # what is kept behind the glass: plates in stacks and on edge, bowls, glasses, cups
            zz = (z0 + 0.018, z0 + 0.259, z0 + 0.499)
            for j in range(6):
                DK.plate(f"{nm}_Plates_{k}_{j}", cx - 0.075, YN - 0.17, zz[0] + j * 0.013, 0.095, DK.CREAM if j % 2 else DK.WHITE, seg=16)
            for j in range(3):
                DK.bowl(f"{nm}_Bowls_{k}_{j}", cx + 0.105, YN - 0.16, zz[0] + j * 0.024, 0.070, 0.055, (0.62, 0.72, 0.76, 1.0), seg=14)
            for j in range(3):
                DK.mug(f"{nm}_Cups_{k}_{j}", cx - 0.125 + j * 0.125, YN - 0.15, zz[1], (DK.CREAM, (0.52, 0.62, 0.66, 1.0), DK.WHITE)[(j + k) % 3], yaw=-1.2)
            for j in range(4):
                make_lathe(f"{nm}_Tumbler_{k}_{j}", (cx - 0.135 + j * 0.088, YN - (0.13 if j % 2 else 0.20), zz[2]), [(0.0, 0.0), (0.026, 0.0), (0.034, 0.115), (0.030, 0.115), (0.024, 0.010), (0.0, 0.010)], (0.82, 0.88, 0.88, 1.0), segments=10)
        ub = make_box
        # the cornice and its returns, the light rail under the doors, the lamp behind it
        for u0, u1 in ((x0 - 0.03, x1 + 0.03),):
            DK.run(B, f"{nm}_Crown", u0, u1, [(-0.02, z1 - 0.005), (0.010, z1 - 0.005), (0.016, z1 + 0.012), (0.046, z1 + 0.052), (0.046, z1 + 0.068), (-0.02, z1 + 0.068)], TEAL)
        ub(f"{nm}_Crown_Top", ((x0 + x1) / 2.0, YN - depth / 2.0 + 0.01, z1 + 0.031), (x1 - x0 + 0.05, depth - 0.02, 0.062), TEAL, chamfer=0.0)
        if z0 < 1.6:
            B.box(f"{nm}_Light_Rail", (x0 + x1) / 2.0, -0.022, z0 - 0.018, x1 - x0, 0.020, 0.036, TEAL, chamfer=0.004)
            B.box(f"{nm}_Lamp", (x0 + x1) / 2.0, -0.110, z0 - 0.014, min(0.60, x1 - x0 - 0.10), 0.060, 0.026, (0.98, 0.94, 0.82, 1.0), chamfer=0.006)


def _tiles(nm, x0, x1, z0, z1, tw=0.20, th=0.095):
    """tile laid in half-bond, each one proud of its joints"""
    N = DK.Face(0.0, YN, '-Y')
    N.box(nm + "_Field", (x0 + x1) / 2.0, 0.0, (z0 + z1) / 2.0, x1 - x0, 0.005, z1 - z0, (0.70, 0.71, 0.69, 1.0), chamfer=0.0)
    r, z = 0, z0
    while z < z1 - 0.012:
        zt = min(z + th, z1)
        x = x0 - (tw / 2.0 if r % 2 else 0.0)
        while x < x1 - 0.01:
            a, b = max(x, x0) + 0.004, min(x + tw, x1) - 0.004
            if b - a > 0.015:
                k = 0.97 + 0.05 * ((r * 7 + int(round(x * 50)) * 3) % 5) / 4.0
                N.ring(f"{nm}_Tile_{r}_{int(round((x + 9) * 100))}", (a + b) / 2.0, (z + zt) / 2.0, b - a, zt - z - 0.008, [(0.0, 0.004), (0.0, 0.010), (0.004, 0.014)], DK.shade((0.92, 0.93, 0.90, 1.0), k), cap=True)
            x += tw
        z += th
        r += 1


def build_north_run():
    N = DK.Face(0.0, YN, '-Y')
    B = DK.Face(0.0, YN - DEPTH_N, '-Y')              # the base cabinets' front
    build_fridge()
    _upper("Upper_Fridge", FRIDGE_X - 0.43, FRIDGE_X + 0.43, 2, z0=1.86, z1=2.36)
    _upper("Upper_W", -3.48, RANGE_X - 0.40, 2)
    wx0, wx1 = WIN_N[0] - WIN_N[2] / 2.0, WIN_N[0] + WIN_N[2] / 2.0
    _upper("Upper_Mid", RANGE_X + 0.40, wx0 - 0.08, 1)
    _upper("Upper_E", wx1 + 0.08, 1.90, 4, glazed=(0, 1))
    # the base run: carcass, kick, fronts bay by bay
    y0 = YN - DEPTH_N
    sx0, sx1 = SINK_X - 0.42, SINK_X + 0.42
    with DK.bag("Counter_N"):
        for k, (a, b, zt) in enumerate(((-3.48, RANGE_X - 0.38, TOP_Z - 0.04), (RANGE_X + 0.38, sx0, TOP_Z - 0.04), (sx0, sx1, 0.74), (sx1, 0.20, TOP_Z - 0.04), (0.80, 1.90, TOP_Z - 0.04))):
            make_box(f"Counter_N_Carcass_{k}", ((a + b) / 2.0, (y0 + YN) / 2.0, (0.10 + zt) / 2.0), (b - a, DEPTH_N, zt - 0.10), TEAL_DK, chamfer=0.0)
            make_box(f"Counter_N_Kick_{k}", ((a + b) / 2.0, (y0 + 0.07 + YN) / 2.0, 0.05), (b - a, DEPTH_N - 0.07, 0.10), (0.20, 0.20, 0.20, 1.0), chamfer=0.0)
        make_box("Counter_N_Sink_Front", (SINK_X, y0 + 0.009, 0.84), (sx1 - sx0, 0.018, 0.20), TEAL_DK, chamfer=0.0)
        _cab(B, "Counter_N_0", -3.48, -3.05, "drawers")
        _cab(B, "Counter_N_1", -3.05, RANGE_X - 0.38, "door")
        _cab(B, "Counter_N_2", RANGE_X + 0.38, -1.42, "drawers")
        _cab(B, "Counter_N_3", -1.42, sx0, "door")
        _cab(B, "Counter_N_4", sx0, sx1, "sink")
        _cab(B, "Counter_N_5", sx1, 0.20, "door")
        _cab(B, "Counter_N_6", 0.80, 1.45, "pair")
        _cab(B, "Counter_N_7", 1.45, 1.90, "drawers")
        DK.Face(1.90, 0.0, '+X').door("Counter_N_End", (y0 + YN) / 2.0 - 0.01, 0.53, DEPTH_N - 0.03, 0.80, TEAL, t=0.018, rail=0.07)
    # the tops: a slab with an eased nose, cut round the basin
    q, yf = KK.QUARTZ, y0 - 0.030
    with DK.bag("Counter_N_Top"):
        def top(nm, a, b, c, d, ch=0.008):
            make_box(nm, ((a + b) / 2.0, (c + d) / 2.0, TOP_Z - 0.02), (b - a, d - c, 0.04), q, chamfer=ch)
        top("Counter_N_0_Top", -3.48, RANGE_X - 0.38, yf, YN)
        top("Counter_N_1_Top_A", RANGE_X + 0.38, SINK_X - 0.40, yf, YN)
        top("Counter_N_1_Top_B", SINK_X + 0.40, 1.92, yf, YN)
        top("Counter_N_1_Top_C", SINK_X - 0.405, SINK_X + 0.405, yf, YN - 0.50)
        top("Counter_N_1_Top_D", SINK_X - 0.405, SINK_X + 0.405, YN - 0.10, YN, ch=0.0)
    build_sink()
    with DK.bag("Dishwasher"):
        D = DK.Face(0.0, y0, '-Y')
        make_box("Dishwasher_Body", (0.50, (y0 + YN) / 2.0, 0.52), (0.60, DEPTH_N - 0.01, 0.84), DK.STEEL_DK, chamfer=0.0)
        make_box("Dishwasher_Kick", (0.50, y0 + 0.10, 0.05), (0.60, 0.10, 0.10), (0.20, 0.20, 0.20, 1.0), chamfer=0.0)
        D.ring("Dishwasher_Panel", 0.50, 0.475, 0.588, 0.72, [(0.0, 0.0), (0.0, 0.022), (0.008, 0.030)], KK.STAINLESS, cap=True)
        D.ring("Dishwasher_Controls", 0.50, 0.886, 0.588, 0.088, [(0.0, 0.0), (0.0, 0.020), (0.006, 0.026)], DK.STEEL_DK, cap=True)
        for k in range(5):
            D.cyl(f"Dishwasher_Button_{k}", 0.34 + k * 0.05, 0.028, 0.886, 0.010, 0.008, DK.STEEL, segments=10)
        D.tube("Dishwasher_Handle", [(0.27, 0.028, 0.77), (0.27, 0.065, 0.77), (0.73, 0.065, 0.77), (0.73, 0.028, 0.77)], 0.013, KK.NICKEL, segments=8)
    with DK.bag("Dish_Towel"):
        yy = y0 - 0.065
        DK.drape("Dish_Towel", [(yy - 0.024, 0.42), (yy - 0.022, 0.54), (yy - 0.024, 0.66), (yy - 0.020, 0.745), (yy - 0.010, 0.784), (yy + 0.002, 0.791), (yy + 0.013, 0.782), (yy + 0.019, 0.74), (yy + 0.017, 0.62), (yy + 0.017, 0.50)], 0.30, (0.84, 0.82, 0.76, 1.0),
                 axis='X', at=0.52, thick=0.010, wave=0.007, waves=2, stripes=((0, 1, (0.36, 0.42, 0.50, 1.0)), (1, 2, (0.84, 0.82, 0.76, 1.0)), (2, 3, (0.62, 0.34, 0.30, 1.0)), (3, 9, (0.84, 0.82, 0.76, 1.0))))
    build_range()
    # the tile
    sill = WIN_N[1] - WIN_N[3] / 2.0
    with DK.bag("Backsplash"):
        _tiles("Backsplash_W", -3.48, wx0, TOP_Z, 1.46)
        _tiles("Backsplash_Hood", RANGE_X - 0.40, RANGE_X + 0.40, 1.46, 1.74)
        _tiles("Backsplash_E", wx1, 1.90, TOP_Z, 1.46)
    # the window over the sink, and the light over the sink: "the small under-cabinet light over the sink,
    # which gives the kitchen the soft contained light it does in this hour" (ch11)
    with DK.bag("Sink_Window"):
        DK.sash_window(N, "Sink_Window", WIN_N[0], WIN_N[1], WIN_N[2], WIN_N[3], units=2, blind=0.13, stool=0.145, col=TRIM, apron=False)
    with DK.bag("Sink_Valance"):
        x0, x1 = wx0 - 0.075, wx1 + 0.075
        make_box("Sink_Valance_Top", ((x0 + x1) / 2.0, YN - 0.165, 2.272), (x1 - x0, 0.33, 0.022), TEAL, chamfer=0.0)
        V = DK.Face(0.0, YN - 0.31, '-Y')
        m = 16
        pts = [(x0 + (x1 - x0) * k / m, 2.075 + 0.055 * (1.0 - abs(2.0 * k / m - 1.0) ** 4)) for k in range(m + 1)]
        vv = [V.p(u, d, z) for d in (0.0, 0.024) for u, z in pts + [(x1, 2.285), (x0, 2.285)]]
        n = m + 3
        DK.mesh("Sink_Valance", vv, [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[(k + 1) % n, k, n + k, n + (k + 1) % n] for k in range(n)], TEAL)
        DK.run(V, "Sink_Valance_Crown", x0, x1, [(0.0, 2.195), (0.030, 2.195), (0.036, 2.212), (0.066, 2.252), (0.066, 2.268), (0.0, 2.268)], TEAL)
    with DK.bag("UnderCab_Light"):
        make_box("UnderCab_Light_Body", (WIN_N[0], YN - 0.20, 2.245), (0.92, 0.12, 0.036), DK.WHITE, chamfer=0.006)
        make_box("UnderCab_Light", (WIN_N[0], YN - 0.20, 2.214), (0.86, 0.085, 0.030), (0.98, 0.92, 0.74, 1.0), chamfer=0.008)
    dress_counter()
    dress_cupboard_tops()


def build_sink():
    yc, w, d = YN - 0.30, 0.79, 0.385
    with DK.bag("Sink"):
        # an undermounted double basin: its rim, two bowls as real hollows
        make_box("Sink_Divider", (SINK_X, yc, 0.90), (0.030, d - 0.02, 0.11), DK.STEEL, chamfer=0.010)
        for s, nm in ((-1, "L"), (1, "R")):
            cx, ww = SINK_X + s * 0.198, 0.375
            DK.loft(f"Sink_Basin_{nm}", [rrect(cx, yc, ww + 0.03, d + 0.03, 0.05, 0.752), rrect(cx, yc, ww + 0.03, d + 0.03, 0.05, 0.938), rrect(cx, yc, ww, d, 0.05, 0.938),
                                         rrect(cx, yc, ww - 0.02, d - 0.02, 0.05, 0.80), rrect(cx, yc, ww - 0.07, d - 0.07, 0.04, 0.772)], DK.STEEL)
            make_lathe(f"Sink_Basin_{nm}_Drain", (cx, yc, 0.7705), [(0.0, 0.0), (0.045, 0.0), (0.045, 0.004), (0.032, 0.005), (0.026, 0.002), (0.0, 0.002)], DK.STEEL_DK, segments=16)
    fy = YN - 0.055
    with DK.bag("Sink_Faucet"):
        blk = DK.IRON
        make_lathe("Sink_Faucet_Base", (SINK_X, fy, TOP_Z), [(0.0, 0.0), (0.034, 0.0), (0.034, 0.008), (0.024, 0.022), (0.021, 0.075), (0.0, 0.075)], blk, segments=14)
        arc = [(0.0, 0.07), (0.0, 0.24)] + [(0.085 - 0.085 * math.cos(math.pi * k / 9.0), 0.24 + 0.085 * math.sin(math.pi * k / 9.0)) for k in range(1, 10)] + [(0.170, 0.19)]
        make_tube("Sink_Faucet_Spout", [(SINK_X, fy - a, TOP_Z + z) for a, z in arc], 0.014, blk, segments=9)
        make_cyl("Sink_Faucet_Head", (SINK_X, fy - 0.170, TOP_Z + 0.165), 0.020, 0.070, blk, segments=12)
        make_tube("Sink_Faucet_Lever", [(SINK_X + 0.018, fy, TOP_Z + 0.055), (SINK_X + 0.050, fy, TOP_Z + 0.062), (SINK_X + 0.095, fy - 0.01, TOP_Z + 0.105)], 0.010, blk, segments=7)
    with DK.bag("Dish_Soap"):
        x, y = SINK_X + 0.36, YN - 0.060
        make_lathe("Dish_Soap", (x, y, TOP_Z), [(0.0, 0.0), (0.030, 0.0), (0.032, 0.02), (0.032, 0.105), (0.016, 0.130), (0.016, 0.142), (0.0, 0.142)], (0.30, 0.62, 0.40, 1.0), segments=14)
        make_tube("Dish_Soap_Pump", [(x, y, TOP_Z + 0.14), (x, y, TOP_Z + 0.182), (x - 0.004, y - 0.048, TOP_Z + 0.176)], 0.007, DK.WHITE, segments=6)
    with DK.bag("Sink_Sponge"):
        make_box("Sink_Sponge_Dish", (SINK_X + 0.27, YN - 0.055, TOP_Z + 0.007), (0.13, 0.075, 0.014), DK.WHITE, chamfer=0.005)
        make_box("Sink_Sponge", (SINK_X + 0.27, YN - 0.055, TOP_Z + 0.028), (0.105, 0.060, 0.028), (0.92, 0.80, 0.34, 1.0), chamfer=0.006)
        make_box("Sink_Sponge_Scour", (SINK_X + 0.27, YN - 0.055, TOP_Z + 0.046), (0.105, 0.060, 0.010), (0.30, 0.50, 0.32, 1.0), chamfer=0.003)
        make_tube("Sink_Brush", [(SINK_X - 0.34, YN - 0.05, TOP_Z + 0.02), (SINK_X - 0.20, YN - 0.06, TOP_Z + 0.030)], 0.009, OAK, segments=7)
        make_cyl("Sink_Brush_Head", (SINK_X - 0.36, YN - 0.05, TOP_Z + 0.020), 0.028, 0.034, DK.CREAM, segments=12)


def build_range():
    """a slide-in range with a real oven: "The stove is doing the thing it always does on Friday nights, which
    is roast something" (ch6) frames its window."""
    w, d = 0.755, 0.66
    y0 = YN - d
    R = DK.Face(0.0, y0, '-Y')
    st, x = KK.STAINLESS, RANGE_X
    with DK.bag("Range"):
        for s in (-1, 1):
            make_box(f"Range_Side_{s:+d}", (x + s * (w / 2.0 - 0.03), (y0 + YN) / 2.0, 0.47), (0.06, d, 0.94), st, chamfer=0.0)
        make_box("Range_Back", (x, YN - 0.03, 0.47), (w - 0.12, 0.06, 0.94), DK.IRON, chamfer=0.0)
        make_box("Range_Low", (x, (y0 + YN) / 2.0 - 0.03, 0.115), (w - 0.12, d - 0.06, 0.23), DK.IRON, chamfer=0.0)
        make_box("Range_High", (x, (y0 + YN) / 2.0 - 0.03, 0.855), (w - 0.12, d - 0.06, 0.17), DK.IRON, chamfer=0.0)
        make_box("Range_Cooktop", (x, (y0 + YN) / 2.0 - 0.012, TOP_Z - 0.02), (w, d + 0.024, 0.04), KK.BLACK_GLASS, chamfer=0.006)
        for k, (bx, by) in enumerate(((-0.19, -0.14), (0.19, -0.14), (-0.19, 0.16), (0.19, 0.16))):
            r = 0.105 if k % 3 == 0 else 0.085
            make_lathe(f"Range_Burner_{k}", (x + bx, (y0 + YN) / 2.0 + by, TOP_Z - 0.001), [(r - 0.012, 0.0), (r, 0.0), (r, 0.0024), (r - 0.012, 0.0024), (r - 0.012, 0.0)], (0.46, 0.44, 0.44, 1.0), segments=22)
        R.ring("Range_Front", x, 0.885, w - 0.004, 0.100, [(0.0, 0.0), (0.0, 0.024), (0.010, 0.034)], st, cap=True)
        for k in range(5):
            u = x - w / 2.0 + 0.10 + k * (w - 0.20) / 4.0
            if k == 2:
                R.box("Range_Clock", u, 0.030, 0.885, 0.11, 0.010, 0.045, DK.BLACK, chamfer=0.003)
                continue
            R.ring(f"Range_Knob_{k}", u, 0.885, 0.050, 0.050, [(0.007, 0.032), (0.0, 0.040), (0.0, 0.058), (0.007, 0.066)], DK.STEEL_DK, cap=True)
            R.box(f"Range_Knob_{k}_Grip", u, 0.062, 0.885, 0.012, 0.016, 0.046, DK.STEEL, chamfer=0.003)
        # the oven door round its window, two racks in the dark behind it, the handle, the drawer
        R.ring("Range_Oven_Door", x, 0.530, w - 0.010, 0.595, [(0.0, 0.0), (0.0, 0.026), (0.010, 0.036), (0.090, 0.036), (0.098, 0.022), (0.098, 0.0)], st)
        R.box("Range_Oven_Window", x, 0.006, 0.530, w - 0.19, 0.008, 0.42, (0.10, 0.10, 0.11, 0.55), chamfer=0.0)
        for r in range(2):
            for k in range(7):
                make_box(f"Range_Oven_Rack_{r}_{k}", (x, y0 + 0.07 + k * 0.075, 0.38 + r * 0.17), (w - 0.13, 0.010, 0.010), DK.STEEL, chamfer=0.0)
        R.tube("Range_Oven_Handle", [(x - 0.30, 0.034, 0.775), (x - 0.30, 0.080, 0.775), (x + 0.30, 0.080, 0.775), (x + 0.30, 0.034, 0.775)], 0.015, KK.NICKEL, segments=9)
        R.ring("Range_Drawer", x, 0.130, w - 0.010, 0.185, [(0.0, 0.0), (0.0, 0.026), (0.010, 0.036)], st, cap=True)
    with DK.bag("Range_Hood"):
        def rr(ww, dd, z):
            return [(x - ww / 2.0, YN - dd, z), (x + ww / 2.0, YN - dd, z), (x + ww / 2.0, YN, z), (x - ww / 2.0, YN, z)]
        DK.loft("Range_Hood", [rr(0.70, 0.44, 1.625), rr(0.70, 0.44, 1.605), rr(0.78, 0.48, 1.600), rr(0.78, 0.48, 1.665), rr(0.40, 0.31, 1.900), rr(0.36, 0.28, 1.930)], KK.STAINLESS)
        make_box("Range_Hood_Chimney", (x, YN - 0.14, (1.90 + CEIL) / 2.0), (0.36, 0.28, CEIL - 1.90), KK.STAINLESS, chamfer=0.0)
        make_box("Range_Hood_Chimney_Collar", (x, YN - 0.145, CEIL - 0.13), (0.40, 0.31, 0.05), DK.STEEL_DK, chamfer=0.010)
        for k in range(3):
            make_box(f"Range_Hood_Button_{k}", (x - 0.05 + k * 0.05, YN - 0.484, 1.633), (0.022, 0.010, 0.016), DK.IRON, chamfer=0.002)
    make_box("Range_Hood_Lamp_Lens", (x + 0.20, YN - 0.30, 1.596), (0.12, 0.08, 0.012), (0.98, 0.92, 0.72, 1.0), chamfer=0.0)
    if _VARIANT[0] == "family":                          # (the dawn kitchen's own kettle: dress_dawn)
        with DK.bag("Stove_Kettle"):
            kettle("Stove_Kettle", x + 0.19, YN - 0.17, TOP_Z + 0.0015, (0.62, 0.30, 0.26, 1.0), yaw=-2.4)


def kettle(nm, x, y, z, col, yaw=0.0):
    make_lathe(nm, (x, y, z), [(0.0, 0.0), (0.092, 0.0), (0.108, 0.020), (0.110, 0.050), (0.092, 0.115), (0.052, 0.142), (0.048, 0.150), (0.0, 0.152)], col, segments=22)
    make_lathe(nm + "_Lid", (x, y, z + 0.150), [(0.0, 0.0), (0.050, 0.0), (0.044, 0.010), (0.010, 0.016), (0.016, 0.034), (0.0, 0.040)], DK.IRON, segments=14)
    c, s = math.cos(yaw), math.sin(yaw)
    DK.loft(nm + "_Spout", [[(x + a * c - r * math.sin(q * math.pi / 4) * s, y + a * s + r * math.sin(q * math.pi / 4) * c, z + b + r * math.cos(q * math.pi / 4)) for q in range(8)] for a, b, r in ((0.080, 0.070, 0.026), (0.125, 0.105, 0.019), (0.155, 0.140, 0.013))], col)
    make_tube(nm + "_Handle", [(x + a * c, y + a * s, z + b) for a, b in ((-0.088, 0.115), (-0.092, 0.185), (-0.050, 0.225), (0.0, 0.236), (0.050, 0.225), (0.088, 0.190), (0.078, 0.120))], 0.010, DK.IRON, segments=7)


def build_fridge():
    """the French-door refrigerator, its front a family's notice board: "They talk about the pickle jar in the
    fridge" (ch6), "the half-and-half Bianca has kept in the fridge" (ch17)."""
    w, d, h, x = 0.86, 0.74, 1.78, FRIDGE_X
    y0 = YN - d
    R = DK.Face(0.0, y0, '-Y')
    st = KK.STAINLESS
    with DK.bag("Fridge"):
        make_box("Fridge_Body", (x, (y0 + YN) / 2.0 + 0.01, h / 2.0 + 0.02), (w - 0.010, d - 0.02, h - 0.04), DK.STEEL_DK, chamfer=0.010)
        make_box("Fridge_Grille", (x, y0 + 0.02, 0.045), (w - 0.03, 0.05, 0.07), DK.IRON, chamfer=0.0)
        for k in range(6):
            make_box(f"Fridge_Grille_Slot_{k}", (x - 0.33 + k * 0.132, y0 - 0.008, 0.045), (0.10, 0.010, 0.016), DK.STEEL_DK, chamfer=0.0)
        for s, nm in ((-1, "L"), (1, "R")):
            cx = x + s * w / 4.0
            if s < 0:                                    # the dispenser is a niche in the left door
                R.ring("Fridge_Door_L", cx, 1.215, w / 2.0 - 0.006, 1.11, [(0.0, 0.0), (0.0, 0.050), (0.014, 0.066), (0.110, 0.066), (0.110, 0.0)], st)
                for nn, zz, hh in (("Low", 0.945, 0.36), ("High", 1.565, 0.20)):
                    R.box(f"Fridge_Door_L_{nn}", cx, 0.0, zz, w / 2.0 - 0.22, 0.0655, hh, st, chamfer=0.0)
                R.box("Fridge_Dispenser_Niche", cx, 0.0, 1.295, 0.20, 0.012, 0.34, DK.IRON, chamfer=0.0)
                R.box("Fridge_Dispenser_Panel", cx, 0.010, 1.425, 0.20, 0.050, 0.085, DK.BLACK, chamfer=0.004)
                R.box("Fridge_Dispenser_Tray", cx, 0.010, 1.136, 0.19, 0.045, 0.016, DK.STEEL, chamfer=0.003)
                for e in (-1, 1):
                    R.box(f"Fridge_Dispenser_Paddle_{e:+d}", cx + e * 0.040, 0.014, 1.315, 0.034, 0.014, 0.095, DK.STEEL, chamfer=0.004)
            else:
                R.ring("Fridge_Door_R", cx, 1.215, w / 2.0 - 0.006, 1.11, [(0.0, 0.0), (0.0, 0.050), (0.014, 0.066)], st, cap=True)
            R.tube(f"Fridge_Handle_{nm}", [(x + s * 0.045, 0.060, 0.80), (x + s * 0.045, 0.108, 0.82), (x + s * 0.045, 0.108, 1.60), (x + s * 0.045, 0.060, 1.62)], 0.014, KK.NICKEL, segments=9)
        R.ring("Fridge_Freezer", x, 0.372, w - 0.006, 0.560, [(0.0, 0.0), (0.0, 0.050), (0.014, 0.066)], st, cap=True)
        R.tube("Fridge_Freezer_Handle", [(x - 0.33, 0.060, 0.575), (x - 0.32, 0.108, 0.575), (x + 0.32, 0.108, 0.575), (x + 0.33, 0.060, 0.575)], 0.014, KK.NICKEL, segments=9)
        for s in (-1, 1):
            make_box(f"Fridge_Hinge_{s:+d}", (x + s * 0.37, y0 + 0.02, h + 0.008), (0.09, 0.10, 0.024), DK.STEEL_DK, chamfer=0.004)
    # what is stuck to it: photographs, a child's old drawing, a list, the school's sheet; magnets, one the shape of Texas
    M = DK.Face(0.0, y0 - 0.066, '-Y')

    def pinned(nm, u, z, pw, ph, col, curl, tilt=0.0):
        c, s = math.cos(tilt), math.sin(tilt)
        rows = []
        for i in range(5):
            r = []
            for j in range(5):
                a, b = (i / 4.0 - 0.5) * pw, (0.5 - j / 4.0) * ph
                lift = 0.005 + curl * max(0.0, j / 4.0 - 0.35) ** 2 * (0.6 + 0.8 * i / 4.0)
                r.append(M.p(u + a * c - b * s, lift, z + a * s + b * c))
            rows.append(r)
        DK.sheet(nm, rows, 0.004, col)

    def print_on(nm, u, z, pw, ph, col, sky, tilt=0.0):
        pinned(nm, u, z, pw, ph, PAPER, 0.012, tilt)
        M.box(nm + "_Sky", u, 0.0070, z + ph * 0.12, pw * 0.84, 0.0030, ph * 0.56, sky, chamfer=0.0)
        M.box(nm + "_Land", u, 0.0080, z - ph * 0.26, pw * 0.84, 0.0035, ph * 0.28, col, chamfer=0.0)
        M.box(nm + "_Figure", u - pw * 0.10, 0.0100, z - ph * 0.02, pw * 0.12, 0.0040, ph * 0.42, DK.shade(col, 0.55), chamfer=0.0)
    with DK.bag("Fridge_Papers"):
        rx = x + w / 4.0
        print_on("Fridge_Magnet_Paper_0", rx - 0.045, 1.52, 0.13, 0.18, (0.34, 0.42, 0.36, 1.0), (0.56, 0.64, 0.74, 1.0), 0.04)
        print_on("Fridge_Magnet_Paper_1", rx + 0.095, 1.60, 0.12, 0.10, (0.52, 0.44, 0.34, 1.0), (0.80, 0.70, 0.66, 1.0), -0.05)
        pinned("Fridge_Magnet_Paper_2", rx + 0.050, 1.27, 0.20, 0.27, (0.98, 0.96, 0.90, 1.0), 0.070, 0.02)
        for k in range(6):
            M.box(f"Fridge_Magnet_Paper_2_Line_{k}", rx + 0.045, 0.0075, 1.365 - k * 0.026, 0.13 - 0.02 * (k % 3), 0.002, 0.006, (0.40, 0.42, 0.48, 1.0), chamfer=0.0)
        print_on("Fridge_Magnet_Paper_3", rx - 0.105, 1.22, 0.10, 0.14, (0.30, 0.36, 0.44, 1.0), (0.84, 0.76, 0.62, 1.0), 0.07)
        pinned("Fridge_Magnet_Paper_4", rx + 0.02, 0.92, 0.22, 0.17, (0.95, 0.90, 0.72, 1.0), 0.050, -0.03)
        lx = x - w / 4.0
        pinned("Fridge_Magnet_Paper_5", lx + 0.02, 0.92, 0.20, 0.27, (0.92, 0.94, 0.96, 1.0), 0.060, 0.02)
        for k in range(5):
            M.box(f"Fridge_Magnet_Paper_5_Line_{k}", lx + 0.02, 0.0075, 1.01 - k * 0.030, 0.15, 0.002, 0.007, (0.46, 0.48, 0.54, 1.0), chamfer=0.0)
        print_on("Fridge_Magnet_Paper_6", lx - 0.05, 1.60, 0.12, 0.16, (0.40, 0.46, 0.34, 1.0), (0.60, 0.70, 0.78, 1.0), -0.04)
        print_on("Fridge_Magnet_Paper_7", lx + 0.085, 1.625, 0.11, 0.09, (0.56, 0.40, 0.34, 1.0), (0.86, 0.80, 0.70, 1.0), 0.05)
        for k, (u, z, c) in enumerate(((rx - 0.045, 1.595, (0.70, 0.24, 0.20, 1.0)), (rx + 0.095, 1.640, (0.24, 0.40, 0.60, 1.0)), (rx - 0.105, 1.280, (0.84, 0.66, 0.24, 1.0)), (lx + 0.02, 1.040, (0.30, 0.50, 0.34, 1.0)), (lx - 0.05, 1.665, (0.70, 0.24, 0.20, 1.0)), (lx + 0.085, 1.660, DK.BLACK), (rx + 0.02, 0.990, (0.24, 0.40, 0.60, 1.0)))):
            M.cyl(f"Fridge_Magnet_{k}", u, 0.012, z, 0.017, 0.012, c, segments=12)
        tx = [(-0.20, 0.50), (0.05, 0.50), (0.05, 0.18), (0.42, 0.12), (0.50, -0.08), (0.32, -0.26), (0.14, -0.50), (-0.02, -0.34), (-0.18, -0.30), (-0.50, 0.02), (-0.20, 0.04)]
        n = len(tx)
        V = [M.p(rx + 0.055 + a * 0.105, d, 1.425 + b * 0.105) for d in (0.004, 0.018) for a, b in tx]
        DK.mesh("Fridge_Magnet_Texas", V, [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[(k + 1) % n, k, n + k, n + (k + 1) % n] for k in range(n)], (0.66, 0.36, 0.28, 1.0))
    with DK.bag("Fridge_Side_Things"):                  # on its bare flank, over the counter: a wire caddy and an oven mitt
        S = DK.Face(x + w / 2.0 - 0.005, 0.0, '+X')
        S.box("Fridge_Side_Hook", y0 + 0.20, 0.0, 1.42, 0.10, 0.014, 0.030, DK.STEEL)
        S.tube("Fridge_Side_Mitt_Loop", [(y0 + 0.20, 0.016, 1.41), (y0 + 0.20, 0.030, 1.385)], 0.006, (0.60, 0.30, 0.26, 1.0), segments=5)
        DK.loft("Fridge_Side_Mitt", [[S.p(y0 + 0.20 + a * math.cos(q * math.pi / 6), 0.022 + b * math.sin(q * math.pi / 6) * 0.9, z) for q in range(12)] for a, b, z in ((0.052, 0.014, 1.385), (0.058, 0.018, 1.36), (0.060, 0.020, 1.27), (0.066, 0.020, 1.22), (0.056, 0.018, 1.16), (0.030, 0.012, 1.125))], (0.62, 0.32, 0.28, 1.0))
        DK.loft("Fridge_Side_Mitt_Thumb", [[S.p(y0 + 0.20 + cu + 0.020 * math.cos(q * math.pi / 4), 0.022 + 0.014 * math.sin(q * math.pi / 4), z) for q in range(8)] for cu, z in ((0.055, 1.27), (0.082, 1.225), (0.092, 1.185))], (0.62, 0.32, 0.28, 1.0))


def dress_counter():
    """THE THINGS ON THE COUNTER. "is at his kitchen counter waiting on the coffee, reading a text ... Puts the
    phone down. Pours his coffee." (ch0): the coffee corner is looked at from a metre and a half."""
    t = TOP_Z
    CMX, CMY = -3.15, YN - 0.31
    blk, blk2 = (0.13, 0.13, 0.14, 1.0), (0.22, 0.22, 0.24, 1.0)
    with DK.bag("Coffee_Maker"):
        by = YN - 0.245
        DK.loft("Coffee_Maker_Base", [rrect(CMX, by, 0.235, 0.275, 0.045, t + 0.001), rrect(CMX, by, 0.245, 0.285, 0.050, t + 0.010), rrect(CMX, by, 0.245, 0.285, 0.050, t + 0.040), rrect(CMX, by, 0.230, 0.270, 0.045, t + 0.048)], blk)
        make_lathe("Coffee_Maker_Warming_Plate", (CMX, CMY, t + 0.047), [(0.0, 0.0), (0.082, 0.0), (0.082, 0.004), (0.076, 0.006), (0.0, 0.006)], (0.52, 0.52, 0.54, 1.0), segments=24)
        ty = YN - 0.135
        DK.loft("Coffee_Maker_Body", [rrect(CMX, ty, 0.235, 0.125, 0.035, t + 0.046), rrect(CMX, ty, 0.235, 0.125, 0.035, t + 0.300)], blk)
        DK.loft("Coffee_Maker_Hood", [rrect(CMX, by + 0.012, 0.180, 0.215, 0.070, t + 0.262), rrect(CMX, by + 0.006, 0.245, 0.262, 0.060, t + 0.290), rrect(CMX, by + 0.006, 0.245, 0.262, 0.060, t + 0.352), rrect(CMX, by + 0.006, 0.225, 0.242, 0.055, t + 0.364)], blk)
        DK.loft("Coffee_Maker_Lid", [rrect(CMX, by + 0.006, 0.205, 0.222, 0.050, t + 0.363), rrect(CMX, by + 0.006, 0.200, 0.217, 0.050, t + 0.374)], blk2)
        make_box("Coffee_Maker_Lid_Grip", (CMX, by - 0.110, t + 0.374), (0.060, 0.020, 0.014), blk2, chamfer=0.004)
        make_lathe("Coffee_Maker_Hood_Trim", (CMX, CMY, t + 0.248), [(0.0, 0.0), (0.030, 0.0), (0.062, 0.018), (0.0, 0.018)], DK.STEEL, segments=18)
        W = DK.Face(CMX + 0.1175, 0.0, '+X')
        W.box("Coffee_Maker_Water_Window", ty, 0.0, t + 0.17, 0.036, 0.006, 0.19, (0.66, 0.76, 0.82, 1.0), chamfer=0.0)
        for k in range(5):
            W.box(f"Coffee_Maker_Water_Mark_{k}", ty, 0.005, t + 0.10 + k * 0.034, 0.020, 0.003, 0.004, blk, chamfer=0.0)
        P = DK.Face(CMX, YN - 0.3875, '-Y')
        P.box("Coffee_Maker_Panel", 0.0, -0.004, t + 0.024, 0.150, 0.008, 0.026, DK.STEEL_DK, chamfer=0.0)
        P.cyl("Coffee_Maker_Switch", 0.040, 0.008, t + 0.024, 0.009, 0.012, DK.STEEL, segments=12)
        P.box("Coffee_Maker_Power_Light", -0.045, 0.002, t + 0.024, 0.020, 0.006, 0.010, (1.0, 0.24, 0.14, 1.0), chamfer=0.0)
        # the carafe: glass with the coffee standing in it, its collar, lid, spout and big handle
        z = t + 0.0535
        make_lathe("Coffee_Maker_Carafe_Coffee", (CMX, CMY, z + 0.004), [(0.0, 0.0), (0.062, 0.0), (0.074, 0.016), (0.0775, 0.052), (0.074, 0.074), (0.0, 0.074)], (0.18, 0.10, 0.06, 1.0), segments=24)
        make_lathe("Coffee_Maker_Carafe", (CMX, CMY, z), [(0.0, 0.0), (0.066, 0.0), (0.078, 0.014), (0.082, 0.052), (0.077, 0.090), (0.060, 0.128), (0.057, 0.150), (0.054, 0.150), (0.057, 0.127), (0.073, 0.090), (0.0785, 0.052), (0.075, 0.016), (0.064, 0.003), (0.0, 0.003)], (0.74, 0.78, 0.80, 0.34), segments=24)
        make_lathe("Coffee_Maker_Carafe_Band", (CMX, CMY, z + 0.130), [(0.059, 0.0), (0.066, 0.002), (0.066, 0.026), (0.059, 0.028), (0.059, 0.0)], blk, segments=22)
        make_lathe("Coffee_Maker_Carafe_Lid", (CMX, CMY, z + 0.156), [(0.0, 0.0), (0.062, 0.0), (0.060, 0.012), (0.030, 0.022), (0.0, 0.024)], blk, segments=20)
        hy = -0.62
        c, s = math.cos(hy), math.sin(hy)
        make_tube("Coffee_Maker_Carafe_Handle", [(CMX + a * c, CMY + a * s, z + b) for a, b in ((0.062, 0.150), (0.100, 0.158), (0.124, 0.140), (0.126, 0.095), (0.112, 0.050), (0.088, 0.036), (0.079, 0.044))], 0.0105, blk, segments=9)
        make_tube("Coffee_Maker_Cord", [(CMX + 0.09, YN - 0.080, t + 0.05), (CMX + 0.17, YN - 0.050, t + 0.012), (-2.86, YN - 0.035, t + 0.030), (-2.80, YN - 0.030, t + 0.12), (-2.80, YN - 0.022, t + 0.175)], 0.006, blk, segments=6)
    with DK.bag("Coffee_Things"):
        # the jar of coffee, the sugar ("Two sugars", ch17), two mugs from the cupboard, one of them upside down
        x, y = -2.905, YN - 0.135
        make_lathe("Coffee_Canister", (x, y, t), [(0.0, 0.0), (0.056, 0.0), (0.060, 0.008), (0.060, 0.150), (0.054, 0.160), (0.054, 0.168), (0.0, 0.168)], DK.CREAM, segments=22)
        make_lathe("Coffee_Canister_Lid", (x, y, t + 0.166), [(0.0, 0.0), (0.061, 0.0), (0.061, 0.016), (0.050, 0.026), (0.012, 0.028), (0.016, 0.046), (0.0, 0.050)], OAK, segments=20)
        make_lathe("Coffee_Canister_Band", (x, y, t + 0.085), [(0.0585, 0.0), (0.0625, 0.002), (0.0625, 0.040), (0.0585, 0.042), (0.0585, 0.0)], TEAL_DK, segments=22)
        x, y = -2.765, YN - 0.115
        make_lathe("Sugar_Canister", (x, y, t), [(0.0, 0.0), (0.045, 0.0), (0.049, 0.008), (0.049, 0.105), (0.044, 0.114), (0.0, 0.114)], DK.CREAM, segments=20)
        make_lathe("Sugar_Canister_Lid", (x, y, t + 0.112), [(0.0, 0.0), (0.050, 0.0), (0.050, 0.014), (0.040, 0.022), (0.010, 0.024), (0.013, 0.038), (0.0, 0.042)], OAK, segments=18)
        DK.mug("Coffee_Mug_Spare_0", -3.385, YN - 0.115, t, DK.WHITE, yaw=-2.2)
        DK.mug("Coffee_Mug_Spare_1", -3.385, YN - 0.115, t + 0.097, (0.52, 0.62, 0.66, 1.0), yaw=-1.0)
        DK.mug("Coffee_Mug_Spare_2", -3.375, YN - 0.235, t, (0.72, 0.42, 0.32, 1.0), yaw=-1.9)
    with DK.bag("Counter_Cooking"):
        # between the range and the sink, along the tile: spoons in their crock, the knives, the boards
        x, y = -1.815, YN - 0.095
        make_lathe("Utensil_Crock", (x, y, t), [(0.0, 0.0), (0.056, 0.0), (0.066, 0.020), (0.066, 0.140), (0.070, 0.150), (0.062, 0.150), (0.058, 0.130), (0.0, 0.130)], (0.56, 0.66, 0.68, 1.0), segments=20)
        for k, (dx, dy, h, kind) in enumerate(((-0.030, 0.010, 0.27, 0), (0.028, 0.016, 0.29, 1), (0.004, -0.028, 0.25, 0), (-0.008, 0.030, 0.31, 2), (0.034, -0.016, 0.26, 2))):
            a = (x + dx * 0.6, y + dy * 0.5, t + 0.10)
            b = (x + dx * 1.7, y + dy * 1.2, t + h)
            make_tube(f"Utensil_{k}", [a, b], 0.0065, OAK if kind != 2 else DK.STEEL, segments=6)
            if kind == 0:
                DK.soft(f"Utensil_{k}_Bowl", (b[0] + dx * 0.12, b[1], b[2] + 0.030), (0.046, 0.018, 0.070), OAK, round=0.9, rings=6, segments=10)
            elif kind == 1:
                make_box(f"Utensil_{k}_Blade", (b[0] + dx * 0.10, b[1], b[2] + 0.036), (0.054, 0.012, 0.090), OAK, chamfer=0.005)
            else:
                make_lathe(f"Utensil_{k}_Ladle", (b[0], b[1], b[2]), [(0.0, 0.0), (0.024, 0.006), (0.032, 0.030), (0.028, 0.030), (0.0, 0.010)], DK.STEEL, segments=12)
        bx, byy = -1.600, YN - 0.115
        V = [(-0.050, 0.0), (0.075, 0.0), (0.075, 0.105), (-0.012, 0.235), (-0.050, 0.205)]
        DK.mesh("Knife_Block", [(bx + s * 0.050, byy - a + 0.02, t + 0.001 + b) for s in (-1, 1) for a, b in V], [[4, 3, 2, 1, 0], [5, 6, 7, 8, 9]] + [[k, (k + 1) % 5, 5 + (k + 1) % 5, 5 + k] for k in range(5)], OAK_DK)
        for r in range(2):
            for k in range(3):
                p = (bx - 0.030 + k * 0.030, byy + 0.02 + 0.006 - r * 0.036, t + 0.216 - r * 0.050)
                make_tube(f"Knife_{r}_{k}", [p, (p[0], p[1] - 0.050, p[2] + 0.075 + 0.012 * (k % 2))], 0.010, DK.BLACK, segments=7)
        for k, (cx, ww, hh, yy, c) in enumerate(((-1.300, 0.30, 0.38, YN - 0.032, OAK), (-1.200, 0.22, 0.29, YN - 0.062, (0.72, 0.54, 0.34, 1.0)))):
            a = 0.10
            make_rot_box(f"Cutting_Board_{k}", (cx, yy - math.sin(a) * hh / 2.0 + 0.012, t + 0.004 + hh / 2.0 * math.cos(a)), (ww, 0.020, hh), c, roll=-a)
        make_rot_box("Cutting_Board_1_Grip", (-1.200, YN - 0.052, t + 0.325), (0.055, 0.020, 0.090), (0.72, 0.54, 0.34, 1.0), roll=-0.10)
    with DK.bag("Paper_Towel"):
        x, y = 0.05, YN - 0.20
        make_lathe("Paper_Towel_Base", (x, y, t), [(0.0, 0.0), (0.078, 0.0), (0.078, 0.010), (0.066, 0.018), (0.0, 0.018)], OAK, segments=20)
        make_lathe("Paper_Towel_Roll", (x, y, t + 0.020), [(0.021, 0.0), (0.062, 0.0), (0.064, 0.008), (0.064, 0.252), (0.062, 0.260), (0.021, 0.260), (0.021, 0.0)], (0.96, 0.95, 0.92, 1.0), segments=22)
        make_cyl("Paper_Towel_Post", (x, y, t + 0.160), 0.011, 0.30, OAK, segments=9)
        DK.soft("Paper_Towel_Knob", (x, y, t + 0.322), (0.036, 0.036, 0.030), OAK, round=0.9, rings=6, segments=10)
        DK.sheet("Paper_Towel_Loose", [[(x + 0.063 * math.cos(a) + b * 0.9, y - 0.063 * math.sin(a) - 0.002 - b * 0.10, t + z) for z in (0.024, 0.15, 0.276)] for a, b in ((2.1, 0.0), (1.75, 0.0), (1.45, 0.010), (1.3, 0.045), (1.2, 0.075))], 0.004, (0.96, 0.95, 0.92, 1.0))
    # THE DRYING RACK (2026-11-10): "She sets her bowl in the rack next to his mug, very neatly" (ch3)
    rx, ry = 0.42, YN - 0.32
    with DK.bag("Drying_Rack"):
        DK.loft("Drying_Rack_Tray", [rrect(rx, ry, 0.40, 0.32, 0.03, t + 0.001), rrect(rx, ry, 0.42, 0.34, 0.03, t + 0.014), rrect(rx, ry, 0.40, 0.32, 0.03, t + 0.014), rrect(rx, ry, 0.39, 0.31, 0.03, t + 0.007)], (0.80, 0.80, 0.78, 1.0))
        for k, dy in enumerate((-0.135, 0.135)):
            for j, zz in enumerate((0.036, 0.098)):
                make_tube(f"Drying_Rack_Rail_{k}_{j}", [(rx - 0.18, ry + dy, t + zz), (rx + 0.18, ry + dy, t + zz)], 0.0055, DK.STEEL, segments=6)
        for k, dx in enumerate((-0.18, 0.18)):
            for j, zz in enumerate((0.036, 0.098)):
                make_tube(f"Drying_Rack_End_{k}_{j}", [(rx + dx, ry - 0.135, t + zz), (rx + dx, ry + 0.135, t + zz)], 0.0055, DK.STEEL, segments=6)
            for e, dy in enumerate((-0.135, 0.135)):
                make_tube(f"Drying_Rack_Post_{k}_{e}", [(rx + dx, ry + dy, t + 0.010), (rx + dx, ry + dy, t + 0.112)], 0.0075, DK.STEEL, segments=6)
        for k in range(5):
            x = rx - 0.160 + k * 0.040
            make_tube(f"Drying_Rack_Wire_{k}", [(x, ry - 0.135, t + 0.036), (x, ry - 0.060, t + 0.036), (x, ry - 0.030, t + 0.085), (x, ry + 0.030, t + 0.085), (x, ry + 0.060, t + 0.036), (x, ry + 0.135, t + 0.036)], 0.005, DK.STEEL, segments=5)
        E = DK.Face(rx - 0.135, 0.0, '+X')
        for k in range(3):
            DK.plate_up(E, f"Drying_Rack_Plate_{k}", ry + 0.004 * k, 0.040 * k, t + 0.042, 0.105 - 0.012 * (k == 2), (DK.CREAM, DK.WHITE, (0.62, 0.72, 0.76, 1.0))[k], lean=0.05)
    with DK.bag("Fruit_Bowl"):
        x, y = 0.95, YN - 0.30
        DK.bowl("Fruit_Bowl_Counter", x, y, t, 0.145, 0.085, (0.56, 0.38, 0.24, 1.0), t=0.010)
        for k, (dx, dy, dz, kind) in enumerate(((-0.060, 0.030, 0.034, "apple"), (0.052, 0.050, 0.034, "orange"), (0.066, -0.032, 0.036, "apple"), (-0.040, -0.058, 0.036, "lemon"), (0.006, 0.004, 0.022, "orange"), (-0.006, 0.070, 0.066, "pear"), (0.012, -0.012, 0.094, "apple"))):
            DK.fruit(f"Fruit_Counter_{k}", x + dx, y + dy, t + dz, kind, seed=k)
        DK.fruit("Fruit_Counter_Bananas", x - 0.02, y - 0.085, t + 0.070, "banana", yaw=0.3)
    with DK.bag("Microwave"):
        x, y0 = 1.35, YN - 0.44
        make_box("Microwave", (x, YN - 0.235, t + 0.170), (0.52, 0.37, 0.30), KK.STAINLESS, chamfer=0.010)
        for sx in (-1, 1):
            for sy in (-1, 1):
                make_cyl(f"Microwave_Foot_{sx:+d}_{sy:+d}", (x + sx * 0.21, YN - 0.235 + sy * 0.14, t + 0.011), 0.018, 0.022, DK.BLACK, segments=8)
        M = DK.Face(x, YN - 0.42, '-Y')
        M.ring("Microwave_Door", -0.060, t + 0.170, 0.385, 0.285, [(0.0, 0.0), (0.0, 0.016), (0.006, 0.022), (0.045, 0.022), (0.052, 0.012), (0.052, 0.0)], KK.STAINLESS)
        M.box("Microwave_Window", -0.060, 0.004, t + 0.170, 0.285, 0.008, 0.185, DK.BLACK, chamfer=0.0)
        M.tube("Microwave_Handle", [(0.112, 0.018, t + 0.065), (0.112, 0.045, t + 0.075), (0.112, 0.045, t + 0.265), (0.112, 0.018, t + 0.275)], 0.010, KK.NICKEL, segments=7)
        M.box("Microwave_Panel", 0.195, 0.0, t + 0.170, 0.115, 0.016, 0.285, DK.BLACK, chamfer=0.003)
        M.box("Microwave_Clock", 0.195, 0.015, t + 0.280, 0.085, 0.004, 0.030, (0.32, 0.52, 0.50, 1.0), chamfer=0.0)
        for r in range(4):
            for c in range(3):
                M.box(f"Microwave_Key_{r}_{c}", 0.167 + c * 0.028, 0.015, t + 0.225 - r * 0.036, 0.021, 0.005, 0.024, DK.STEEL_DK, chamfer=0.0)
        # its flat top is a shelf: two cookery books and a tin
        DK.book("Microwave_Book_0", x - 0.06, YN - 0.22, t + 0.320, 0.27, 0.20, 0.032, (0.62, 0.32, 0.26, 1.0), yaw=0.06)
        DK.book("Microwave_Book_1", x - 0.05, YN - 0.22, t + 0.352, 0.24, 0.18, 0.024, (0.34, 0.44, 0.48, 1.0), yaw=-0.10)
        make_lathe("Microwave_Tin", (x + 0.18, YN - 0.20, t + 0.320), [(0.0, 0.0), (0.050, 0.0), (0.050, 0.074), (0.053, 0.076), (0.053, 0.094), (0.0, 0.098)], (0.70, 0.56, 0.32, 1.0), segments=18)
    with DK.bag("Counter_Corner"):
        # the counter's east end, where a house puts things down: a basil, the post, the keys in their dish
        DK.pot("Herb_Pot", 1.765, YN - 0.135, t, 0.060, 0.105, DK.CLAY)
        DK.plant("Herb", 1.765, YN - 0.135, t + 0.09, h=0.17, r=0.085, n=30, leaf_l=0.058, leaf_w=0.040, col=DK.LEAF_LT, seed=9)
        for k, (dx, dy, yw, c) in enumerate(((0.0, 0.0, 0.35, PAPER), (0.012, 0.008, 0.20, (0.88, 0.90, 0.94, 1.0)), (-0.006, 0.014, 0.52, (0.94, 0.90, 0.78, 1.0)))):
            make_chamfer_box(f"Counter_Mail_{k}", (1.740 + dx, YN - 0.440 + dy, t + 0.004 + k * 0.0075), (0.225, 0.115, 0.007), c, chamfer=0.002, yaw=yw)
        DK.bowl("Key_Dish", 1.765, YN - 0.285, t, 0.062, 0.030, (0.52, 0.62, 0.66, 1.0), seg=16)
        make_lathe("Key_Ring", (1.765, YN - 0.285, t + 0.020), [(0.015, 0.0), (0.019, 0.0), (0.019, 0.004), (0.015, 0.004), (0.015, 0.0)], DK.STEEL, segments=12)
        for k, a in enumerate((0.4, 1.5, 2.9)):
            make_rot_box(f"Key_{k}", (1.765 + 0.034 * math.cos(a), YN - 0.285 + 0.034 * math.sin(a), t + 0.026 + 0.003 * k), (0.046, 0.012, 0.004), DK.BRASS if k else DK.STEEL, yaw=a)
    # on the sill, where the plate has them: two plants
    sill = WIN_N[1] - WIN_N[3] / 2.0
    with DK.bag("Sink_Window_Sill_Pots"):
        for k, (dx, c, lt, n) in enumerate(((-0.45, DK.LEAF, 0.10, 30), (0.40, DK.LEAF_LT, 0.0, 26))):
            x, y = WIN_N[0] + dx, YN - 0.080
            DK.pot(f"Sink_Window_Sill_Pot_{k}", x, y, sill + 0.001, 0.058, 0.098, DK.WHITE if k else DK.CLAY)
            DK.plant(f"Sink_Window_Sill_Pot_{k}_Leaves", x, y, sill + 0.085, h=0.17 if k else 0.14, r=0.095, n=n, leaf_l=0.062, leaf_w=0.038, col=c, seed=k + 2, trail=lt)


def dress_cupboard_tops():
    """over the cupboards and the refrigerator, where the plate has its pots and its greenery"""
    zt, zf, y = 2.268, 2.428, YN - 0.18
    with DK.bag("Upper_Top_Things"):
        DK.basket("Top_Basket_0", -4.12, y - 0.01, zf, 0.34, 0.24, 0.19)
        DK.pot("Top_Pot_Ivy", -3.74, y - 0.02, zf, 0.075, 0.13, DK.CLAY)
        DK.plant("Top_Ivy", -3.74, y - 0.03, zf + 0.11, h=0.16, r=0.18, n=40, leaf_l=0.085, leaf_w=0.055, seed=5, trail=0.42)
        make_lathe("Top_Jar", (-3.27, y, zt), [(0.0, 0.0), (0.060, 0.0), (0.095, 0.060), (0.098, 0.130), (0.062, 0.205), (0.050, 0.220), (0.056, 0.235), (0.0, 0.235)], (0.60, 0.70, 0.76, 1.0), segments=20)
        DK.soft("Top_Jar_Lid", (-3.27, y, zt + 0.255), (0.12, 0.12, 0.055), (0.60, 0.70, 0.76, 1.0), round=0.9)
        DK.plate_up(DK.Face(0.0, YN, '-Y'), "Top_Platter", -2.94, 0.06, zt, 0.155, DK.CREAM, lean=0.14)
        make_lathe("Top_Pitcher", (-1.66, y, zt), [(0.0, 0.0), (0.055, 0.0), (0.078, 0.050), (0.072, 0.120), (0.044, 0.180), (0.056, 0.235), (0.050, 0.235), (0.038, 0.180), (0.0, 0.170)], DK.CREAM, segments=20)
        make_tube("Top_Pitcher_Handle", [(-1.60, y, zt + 0.205), (-1.545, y, zt + 0.190), (-1.540, y, zt + 0.120), (-1.592, y, zt + 0.075)], 0.010, DK.CREAM, segments=7)
        DK.basket("Top_Basket_1", 0.48, y, zt, 0.36, 0.25, 0.17, col=(0.58, 0.42, 0.26, 1.0))
        for k in range(3):
            make_lathe(f"Top_Tin_{k}", (0.80 + k * 0.135, y + 0.01, zt), [(0.0, 0.0), (0.056, 0.0), (0.056, 0.17 - 0.03 * k), (0.059, 0.172 - 0.03 * k), (0.059, 0.192 - 0.03 * k), (0.0, 0.196 - 0.03 * k)], ((0.62, 0.34, 0.28, 1.0), (0.78, 0.66, 0.42, 1.0), (0.36, 0.46, 0.46, 1.0))[k], segments=18)
        DK.pot("Top_Pot_Fern", 1.42, y - 0.01, zt, 0.080, 0.13, DK.WHITE)
        DK.plant("Top_Fern", 1.42, y - 0.02, zt + 0.10, h=0.22, r=0.19, n=36, leaf_l=0.13, leaf_w=0.040, col=DK.LEAF_LT, seed=8, trail=0.22)
        make_lathe("Top_Copper_Pot", (1.72, y, zt), [(0.0, 0.0), (0.082, 0.0), (0.086, 0.110), (0.092, 0.114), (0.084, 0.114), (0.078, 0.012), (0.0, 0.012)], (0.72, 0.42, 0.28, 1.0), segments=20)


# ── the island, the table, the chairs ─────────────────────────────
NAVY = (0.30, 0.38, 0.46, 1.0)
HONEY = (0.56, 0.37, 0.23, 1.0)                 # the plate's table and chairs: a red-brown honey
HONEY_DK = (0.43, 0.27, 0.17, 1.0)


def _turn(x, y, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z)


def ladder_chair(nm, x, y, yaw, cushion=(0.70, 0.66, 0.56, 1.0), seat_h=0.45, back_h=0.99, w=0.44, d=0.42, stool=False):
    """A ladder-back: rear posts that rake into the back, three curved slats, a dished seat, turned front legs, rungs.
    Whoever sits looks along +v of `yaw`."""
    P = _turn(x, y, yaw)
    hw, hd = w / 2.0, d / 2.0
    ks = seat_h / 0.45
    with DK.bag(nm):
        for s in (-1, 1):
            make_tube(f"{nm}_Leg_{0 if s < 0 else 1}", [P(s * (hw + 0.004), -hd - 0.030, 0.0), P(s * (hw - 0.018), -hd + 0.012, seat_h * 0.55), P(s * (hw - 0.022), -hd + 0.016, seat_h), P(s * (hw - 0.022), -hd - 0.004, seat_h + 0.22), P(s * (hw - 0.026), -hd - 0.058, back_h)], 0.020, HONEY, segments=9)
            DK.soft(f"{nm}_Finial_{s:+d}", P(s * (hw - 0.026), -hd - 0.061, back_h + 0.014), (0.046, 0.046, 0.050), HONEY, round=0.9, rings=6, segments=9)
            lx, ly = s * (hw - 0.025), hd - 0.030
            for a, b, r in ((0.0, 0.10, 0.013), (0.10, 0.40, 0.021), (0.40, 0.46, 0.015), (0.46, 0.92, 0.024), (0.92, 1.0, 0.018)):
                make_tube(f"{nm}_Leg_{2 if s < 0 else 3}_{int(a * 100)}", [P(lx + s * 0.028 * (1 - a), ly + 0.022 * (1 - a), seat_h * a), P(lx + s * 0.028 * (1 - b), ly + 0.022 * (1 - b), seat_h * b)], r, HONEY, segments=9)
            for q in (0.32, 0.58):
                make_tube(f"{nm}_Rung_{s:+d}_{int(q * 100)}", [P(s * (hw - 0.008), hd - 0.022, seat_h * q), P(s * (hw - 0.012), -hd - 0.004, seat_h * q)], 0.0105, HONEY_DK, segments=7)
        for q, v in ((0.44, hd - 0.020), (0.44, -hd + 0.0)) + (((0.24, hd - 0.012),) if stool else ()):
            make_tube(f"{nm}_Rung_{'F' if v > 0 else 'B'}_{int(q * 100)}", [P(-hw + 0.012, v, seat_h * q), P(hw - 0.012, v, seat_h * q)], 0.0115, HONEY_DK, segments=7)
        # the seat: a dished board with an eased edge
        rows = []
        for i in range(9):
            r = []
            for j in range(9):
                u, v = (i / 4.0 - 1.0), (j / 4.0 - 1.0)
                k = 1.0 - 0.05 * (v < 0) * abs(v)
                r.append(P(u * hw * k, v * hd, seat_h - 0.018 - 0.010 * math.exp(-((abs(u) - 0.42) / 0.33) ** 2 - ((v + 0.1) / 0.6) ** 2)))
            rows.append(r)
        DK.sheet(f"{nm}_Seat", rows, 0.034, HONEY)
        n = 2 if stool else 3
        for k in range(n):                               # slats bowed back between the posts, wider at the top
            zc = seat_h + (0.17 if n == 2 else 0.14) + k * (back_h - seat_h - 0.20) / (n - 1.0 if n > 1 else 1.0)
            hh = 0.055 + 0.012 * k
            f = (zc - seat_h) / (back_h - seat_h)
            rr = []
            for i in range(9):
                t = i / 4.0 - 1.0
                off = -hd + 0.010 - 0.066 * f - 0.026 * (1.0 - t * t)
                bow = 0.018 * (1.0 - t * t)
                rr.append([P(t * (hw - 0.022), off + 0.004 * e, zc + bow * (e > 0) + e * hh / 2.0) for e in (-1, 0, 1)])
            DK.sheet(f"{nm}_Back_{k}", rr, 0.016, HONEY)
    if cushion:
        with DK.bag(f"{nm}_Cushion"):
            DK.soft(f"{nm}_Cushion", P(0.0, 0.005, seat_h + 0.022), (w * 0.86, d * 0.88, 0.050), cushion, yaw=yaw, round=0.42, puff=0.12, rings=10, segments=24)
            for s in (-1, 1):
                make_tube(f"{nm}_Cushion_Tie_{s:+d}", [P(s * hw * 0.70, -hd + 0.02, seat_h + 0.02), P(s * hw * 0.90, -hd - 0.012, seat_h + 0.035), P(s * hw * 0.94, -hd - 0.020, seat_h - 0.03), P(s * hw * 0.90, -hd - 0.024, seat_h - 0.11)], 0.0065, DK.shade(cushion, 0.85), segments=5)
    return P


def build_island_and_table():
    w, d = 2.60, 1.00
    y0, y1 = IY - 0.26, IY + 0.50                     # the cupboards; the top runs on over the stools' knees
    with DK.bag("Island"):
        make_box("Island_Kick", (IX, (y0 + y1) / 2.0, 0.05), (w - 0.10, y1 - y0 - 0.10, 0.10), (0.20, 0.20, 0.20, 1.0), chamfer=0.0)
        make_box("Island_Carcass", (IX, (y0 + y1) / 2.0, 0.52), (w - 0.044, y1 - y0 - 0.044, 0.84), NAVY, chamfer=0.0)
        NF, SF = DK.Face(IX, y1 - 0.022, '+Y'), DK.Face(IX, y0 + 0.022, '-Y')
        for k in range(4):
            u = -w / 2.0 + w / 8.0 + k * w / 4.0
            NF.door(f"Island_Door_{k}", u, 0.415, w / 4.0 - 0.012, 0.61, NAVY)
            NF.door(f"Island_Drawer_{k}", u, 0.835, w / 4.0 - 0.012, 0.205, NAVY, rail=0.040)
            DK.knob(NF, f"Island_Door_{k}_Pull", u + (w / 8.0 - 0.045) * (1 if k % 2 == 0 else -1), 0.022, 0.64)
            DK.knob(NF, f"Island_Drawer_{k}_Pull", u, 0.022, 0.835)
            SF.door(f"Island_Panel_S_{k}", u, 0.525, w / 4.0 - 0.012, 0.83, NAVY, rail=0.075)
        for s, fc in ((-1, '-X'), (1, '+X')):
            E = DK.Face(IX + s * (w / 2.0 - 0.022), (y0 + y1) / 2.0, fc)
            E.door(f"Island_Panel_E_{s:+d}", 0.0, 0.525, y1 - y0 - 0.006, 0.83, NAVY, rail=0.085)
            E.box(f"Island_Outlet_{s:+d}", 0.20, 0.022, 0.80, 0.075, 0.008, 0.118, DK.WHITE, chamfer=0.003)
            DK.run(E, f"Island_Base_{s:+d}", -(y1 - y0) / 2.0 - 0.02, (y1 - y0) / 2.0 + 0.02, [(0.0, 0.0), (0.040, 0.0), (0.040, 0.085), (0.024, 0.105), (0.0, 0.105)], NAVY)
        DK.run(SF, "Island_Base_S", -w / 2.0 - 0.02, w / 2.0 + 0.02, [(0.0, 0.0), (0.040, 0.0), (0.040, 0.085), (0.024, 0.105), (0.0, 0.105)], NAVY)
        for k in range(3):                               # brackets under the overhang
            u = IX + (k - 1) * (w / 2.0 - 0.10)
            yb, zt = y0 - 0.001, 0.938
            pts = [(0.0, 0.0), (0.0, -0.26), (-0.030, -0.255), (-0.045, -0.20), (-0.075, -0.135), (-0.135, -0.075), (-0.205, -0.055), (-0.215, 0.0)]
            V = [(u + e * 0.028, yb + a, zt + b) for e in (-1, 1) for a, b in pts]
            n = len(pts)
            DK.mesh(f"Island_Corbel_{k}", V, [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n)], NAVY)
    with DK.bag("Island_Top"):
        make_chamfer_box("Island_Top", (IX, IY, 0.96), (w + 0.06, d + 0.06, 0.04), KK.QUARTZ, chamfer=0.010)
    for k in range(3):
        ladder_chair(f"Island_Stool_{k}", IX - 0.80 + k * 0.80, IY - d / 2.0 - 0.30, (0.06, -0.10, 0.04)[k], cushion=None, seat_h=0.66, back_h=1.03, w=0.38, d=0.36, stool=True)
    with DK.bag("Island_Things"):
        # what lives on the island: a tray with greenery in a jug, the pepper mill and the salt; a stack of mats
        x, y, t = -1.30, 4.83, TOP_Z
        DK.loft("Island_Tray", [rrect(x, y, 0.40, 0.25, 0.03, t + 0.001), rrect(x, y, 0.42, 0.27, 0.035, t + 0.034), rrect(x, y, 0.395, 0.245, 0.03, t + 0.034), rrect(x, y, 0.385, 0.235, 0.03, t + 0.012)], DK.OAK_DK)
        for s in (-1, 1):
            make_tube(f"Island_Tray_Handle_{s:+d}", [(x + s * 0.205, y - 0.05, t + 0.030), (x + s * 0.225, y - 0.035, t + 0.058), (x + s * 0.225, y + 0.035, t + 0.058), (x + s * 0.205, y + 0.05, t + 0.030)], 0.008, DK.IRON, segments=6)
        make_lathe("Island_Jug", (x - 0.09, y, t + 0.012), [(0.0, 0.0), (0.042, 0.0), (0.062, 0.035), (0.060, 0.090), (0.040, 0.135), (0.046, 0.165), (0.041, 0.165), (0.034, 0.135), (0.0, 0.120)], DK.CREAM, segments=20)
        make_tube("Island_Jug_Handle", [(x - 0.135, y, t + 0.155), (x - 0.175, y, t + 0.145), (x - 0.178, y, t + 0.095), (x - 0.148, y, t + 0.060)], 0.008, DK.CREAM, segments=6)
        DK.plant("Island_Sprigs", x - 0.09, y, t + 0.17, h=0.24, r=0.12, n=30, leaf_l=0.075, leaf_w=0.034, seed=31, col=DK.LEAF)
        make_lathe("Island_Pepper_Mill", (x + 0.075, y + 0.035, t + 0.012), [(0.0, 0.0), (0.028, 0.0), (0.028, 0.018), (0.018, 0.045), (0.024, 0.090), (0.016, 0.112), (0.026, 0.128), (0.026, 0.152), (0.010, 0.166), (0.012, 0.178), (0.0, 0.184)], DK.OAK_DK, segments=16)
        make_lathe("Island_Salt", (x + 0.135, y - 0.035, t + 0.012), [(0.0, 0.0), (0.030, 0.0), (0.034, 0.012), (0.034, 0.048), (0.028, 0.060), (0.0, 0.062)], DK.WHITE, segments=16)
        make_lathe("Island_Candle", (x + 0.055, y - 0.055, t + 0.012), [(0.0, 0.0), (0.030, 0.0), (0.030, 0.062), (0.026, 0.062), (0.024, 0.050), (0.0, 0.050)], (0.86, 0.82, 0.70, 1.0), segments=14)
        for k in range(4):
            make_chamfer_box(f"Island_Mats_{k}", (-0.20 + 0.004 * (k % 2), 4.86, t + 0.006 + k * 0.0105), (0.34, 0.25, 0.010), ((0.42, 0.48, 0.52, 1.0), (0.74, 0.70, 0.60, 1.0))[k % 2], chamfer=0.002, yaw=0.03 * (k % 3))
        DK.bowl("Island_Bowl", -0.20, 4.86, t + 0.043, 0.115, 0.075, (0.62, 0.72, 0.74, 1.0))
        for k in range(4):
            DK.fruit(f"Island_Lemon_{k}", -0.20 + 0.042 * math.cos(k * 1.7), 4.86 + 0.042 * math.sin(k * 1.7), t + 0.075 + 0.022 * (k == 3), "lemon")
    # the breakfast table: rectangular, the seating motif is its long and short sides
    with DK.bag("Table_Top"):
        make_chamfer_box("Table_Top", (TX, TY, 0.745), (1.30, 0.95, 0.05), HONEY, chamfer=0.010)
        for s in (-1, 1):                                # breadboard ends, a joint's breadth away
            make_chamfer_box(f"Table_Top_End_{s:+d}", (TX + s * 0.7275, TY, 0.745), (0.145, 0.95, 0.05), HONEY, chamfer=0.010)
    with DK.bag("Table_Frame"):
        for s in (-1, 1):
            make_box(f"Table_Apron_L_{s:+d}", (TX, TY + s * 0.395, 0.665), (1.30, 0.026, 0.11), HONEY_DK, chamfer=0.005)
            make_box(f"Table_Apron_S_{s:+d}", (TX + s * 0.705, TY, 0.665), (0.026, 0.70, 0.11), HONEY_DK, chamfer=0.005)
        for li, (lx, ly) in enumerate(((-0.70, -0.38), (0.70, -0.38), (-0.70, 0.38), (0.70, 0.38))):
            make_box(f"Table_Leg_{li}_Block", (TX + lx, TY + ly, 0.645), (0.078, 0.078, 0.150), HONEY_DK, chamfer=0.006)
            make_lathe(f"Table_Leg_{li}", (TX + lx, TY + ly, 0.0), [(0.0, 0.0), (0.020, 0.0), (0.026, 0.03), (0.022, 0.07), (0.034, 0.30), (0.037, 0.46), (0.026, 0.505), (0.038, 0.525), (0.038, 0.545), (0.028, 0.560), (0.0, 0.572)], HONEY_DK, segments=14)
    for nm, cx, cy, yaw in (("Chair_Head_Sammy", TX - 1.12, TY, -math.pi / 2.0 + 0.10), ("Chair_Long_Bianca", TX, TY - 0.90, -0.06),
                            ("Chair_Short_Mike", TX + 1.12, TY, math.pi / 2.0 + 0.05), ("Chair_Long_Guest", TX, TY + 0.90, math.pi - 0.14)):
        ladder_chair(nm, cx, cy, yaw)
    # the woven runner, over both ends of the table, with its fringe
    x0, x1, z = TX - 0.80, TX + 0.80, 0.7725
    path = [(x0 - 0.012, 0.600), (x0 - 0.014, 0.68), (x0 - 0.010, 0.745), (x0 + 0.010, z), (x0 + 0.10, z)] + [(x0 + 0.10 + 1.40 * k / 9.0, z) for k in range(1, 10)] + [(x1 - 0.010, z), (x1 + 0.010, 0.745), (x1 + 0.014, 0.68), (x1 + 0.012, 0.600)]
    base, red, blue = (0.80, 0.74, 0.62, 1.0), (0.62, 0.30, 0.24, 1.0), (0.34, 0.42, 0.50, 1.0)
    st, m = [], len(path) - 1
    for k in range(m):
        st.append((k, k + 1, (red, base, blue, base, red, base, base)[min(k, m - 1 - k) % 7]))
    with DK.bag("Table_Runner"):
        DK.drape("Table_Runner", path, 0.34, base, axis='Y', at=TY, thick=0.005, wave=0.002, stripes=st, fringe=0.05, n=12)
    with DK.bag("Table_Napkin_Holder"):
        x, y = TX - 0.45, TY + 0.10
        make_box("Table_Napkin_Holder", (x, y, 0.7785), (0.15, 0.055, 0.011), HONEY_DK, chamfer=0.003)
        for s in (-1, 1):
            make_box(f"Table_Napkin_Holder_Side_{s:+d}", (x, y + s * 0.0225, 0.823), (0.15, 0.010, 0.078), HONEY_DK, chamfer=0.003)
        make_box("Table_Napkin_Holder_Napkins", (x, y, 0.838), (0.128, 0.030, 0.108), DK.WHITE, chamfer=0.006)


def dress_ch0():
    """Sunday, 6:24, before anyone sits down (the prologue): places laid, yesterday's paper, fruit in its
    basket, the blue jar with its greenery that the plate has at the table's corner. Only in the prologue's view:
    every other chapter lays this table itself."""
    T = "__miller_kitchen_ch0"
    top = 0.770
    weave = (0.58, 0.62, 0.60, 1.0)
    with DK.bag("Table_Morning" + T):
        for nm, px, py, sx, sy in (("Head", TX - 0.605, TY, 0.30, 0.42), ("Long", TX, TY - 0.325, 0.42, 0.29), ("End", TX + 0.605, TY, 0.30, 0.42), ("Guest", TX, TY + 0.325, 0.42, 0.29)):
            DK.loft(f"Placemat_{nm}", [rrect(px, py, sx, sy, 0.03, top + 0.0055), rrect(px, py, sx + 0.006, sy + 0.006, 0.033, top + 0.008), rrect(px, py, sx, sy, 0.03, top + 0.0115)], weave)
            for k in range(5):
                q = (k - 2) / 5.0
                a = (px + q * sx, py, 0.012, sy - 0.05) if sx < sy else (px, py + q * sy, sx - 0.05, 0.012)
                make_box(f"Placemat_{nm}_Rib_{k}", (a[0], a[1], top + 0.0125), (a[2], a[3], 0.003), DK.shade(weave, 0.86), chamfer=0.0)
        # the fruit in its wicker
        DK.basket("Table_Fruit_Basket", TX + 0.10, TY + 0.015, 0.7755, 0.25, 0.21, 0.075, handles=False)
        for k, (dx, dy, dz, kind) in enumerate(((-0.055, 0.03, 0.03, "orange"), (0.035, 0.045, 0.03, "apple"), (0.055, -0.035, 0.03, "orange"), (-0.03, -0.045, 0.03, "pear"), (0.0, 0.0, 0.078, "orange"))):
            DK.fruit(f"Table_Fruit_{k}", TX + 0.10 + dx, TY + 0.015 + dy, 0.7755 + dz, kind)
        x, y = TX + 0.36, TY + 0.02
        make_lathe("Table_Blue_Jar", (x, y, 0.7755), [(0.0, 0.0), (0.040, 0.0), (0.066, 0.040), (0.070, 0.085), (0.052, 0.130), (0.040, 0.142), (0.044, 0.156), (0.038, 0.156), (0.034, 0.140), (0.0, 0.130)], (0.80, 0.84, 0.88, 1.0), segments=22)
        make_lathe("Table_Blue_Jar_Band", (x, y, 0.7755 + 0.052), [(0.066, 0.0), (0.0725, 0.004), (0.0725, 0.040), (0.063, 0.052), (0.063, 0.0)], (0.30, 0.40, 0.58, 1.0), segments=22)
        DK.plant("Table_Blue_Jar_Leaves", x, y, 0.7755 + 0.15, h=0.22, r=0.14, n=28, leaf_l=0.085, leaf_w=0.050, seed=12, col=DK.LEAF)
        for k, (dx, c) in enumerate(((-0.040, DK.WHITE), (0.012, DK.IRON))):
            make_lathe(f"Table_Shaker_{k}", (TX - 0.24 + dx, TY + 0.075, 0.7755), [(0.0, 0.0), (0.019, 0.0), (0.021, 0.010), (0.016, 0.050), (0.018, 0.056), (0.018, 0.066), (0.010, 0.076), (0.0, 0.078)], c, segments=12)
        # the paper, folded twice, thrown down at the head of the table
        yw = 0.22
        P = _turn(TX - 0.50, TY - 0.265, yw)
        for k in range(4):
            z = top + 0.0135 + 0.0055 * k
            rows = []
            for i in range(9):
                u = -0.175 + 0.35 * i / 8.0
                lift = 0.010 * (k / 3.0) * max(0.0, (u + 0.02) / 0.195) ** 2
                rows.append([P(u + 0.003 * k, v, z + lift) for v in (-0.125, 0.0, 0.125 - 0.004 * k)])
            DK.sheet(f"Table_Paper_{k}", rows, 0.0048, DK.shade((0.86, 0.84, 0.78, 1.0), 1.0 - 0.03 * (k % 2)))
        make_tube("Table_Paper_Fold", [P(-0.177, -0.125, top + 0.022), P(-0.177, 0.123, top + 0.022)], 0.0125, (0.86, 0.84, 0.78, 1.0), segments=8)
        for nm, u, v, su, sv, c in (("Masthead", 0.0, 0.098, 0.27, 0.026, (0.24, 0.24, 0.26, 1.0)), ("Photo", -0.085, 0.022, 0.13, 0.095, (0.42, 0.40, 0.38, 1.0)), ("Col_0", 0.030, 0.022, 0.060, 0.095, (0.62, 0.60, 0.56, 1.0)), ("Col_1", 0.105, 0.022, 0.060, 0.095, (0.62, 0.60, 0.56, 1.0)), ("Col_2", -0.05, -0.075, 0.21, 0.060, (0.64, 0.62, 0.58, 1.0)), ("Col_3", 0.105, -0.075, 0.060, 0.060, (0.62, 0.60, 0.56, 1.0))):
            k = 0.010 * max(0.0, (u + 0.02) / 0.195) ** 2
            c0 = P(u, v, top + 0.0335 + k)
            make_rot_box(f"Table_Paper_{nm}", c0, (su, sv, 0.002), c, yaw=yw)
    with DK.bag("Island_Morning" + T):
        t = TOP_Z
        make_chamfer_box("Island_Bread_Board", (-0.62, 4.40, t + 0.010), (0.42, 0.25, 0.020), DK.OAK, chamfer=0.005, yaw=0.12)
        rows = []
        for k in range(9):                               # a loaf, cut: its rings swell and sink along it
            u = -0.15 + 0.30 * k / 8.0
            r = (0.040, 0.058, 0.064, 0.061, 0.065, 0.062, 0.064, 0.063, 0.062)[k]
            P = _turn(-0.60, 4.41, 0.30)
            rows.append([P(u, r * 0.92 * math.cos(q * math.pi / 6), t + 0.021 + max(0.0, r * 0.92 + r * 0.92 * math.sin(q * math.pi / 6)) * 0.90) for q in range(12)])
        DK.loft("Island_Loaf", rows, (0.72, 0.50, 0.28, 1.0))
        for k in range(2):
            P = _turn(-0.60, 4.41, 0.30)
            DK.loft(f"Island_Loaf_Slice_{k}", [[P(0.185 + 0.030 * k + e * 0.011 + 0.020 * (q % 12 > 0) * 0, 0.058 * math.cos(q * math.pi / 6), t + 0.022 + 0.018 * k + (0.012 + 0.010 * math.sin(q * math.pi / 6)) + e * 0.004) for q in range(12)] for e in (-1, 1)], (0.90, 0.82, 0.64, 1.0))
        make_rot_box("Island_Bread_Knife", (-0.56, 4.315, t + 0.024), (0.20, 0.024, 0.004), DK.STEEL, yaw=0.12)
        make_rot_box("Island_Bread_Knife_Grip", (-0.70, 4.298, t + 0.028), (0.105, 0.024, 0.016), DK.IRON, yaw=0.12)
        for k, (dx, dy, yw, w, d, c) in enumerate(((0.0, 0.0, 0.10, 0.24, 0.30, (0.62, 0.70, 0.76, 1.0)), (0.012, -0.006, -0.06, 0.225, 0.285, (0.86, 0.80, 0.66, 1.0)), (0.0, 0.010, 0.22, 0.23, 0.11, PAPER), (-0.03, 0.05, 0.42, 0.21, 0.105, (0.90, 0.91, 0.94, 1.0)))):
            make_chamfer_box(f"Island_Post_{k}", (-2.18 + dx, 4.52 + dy, t + 0.006 + 0.010 * k), (w, d, 0.009), c, chamfer=0.002, yaw=yw)
        g = _turn(-1.86, 4.36, 0.5)                       # reading glasses, folded open
        for s in (-1, 1):
            make_tube(f"Island_Glasses_Rim_{s:+d}", [g(s * 0.032 + 0.024 * math.cos(q * math.pi / 5), 0.004, t + 0.026 + 0.019 * math.sin(q * math.pi / 5)) for q in range(11)], 0.0035, DK.IRON, segments=5)
            make_tube(f"Island_Glasses_Arm_{s:+d}", [g(s * 0.058, 0.004, t + 0.030), g(s * 0.060, 0.115, t + 0.030), g(s * 0.056, 0.145, t + 0.012)], 0.0035, DK.IRON, segments=5)
        make_tube("Island_Glasses_Bridge", [g(-0.010, 0.004, t + 0.032), g(0.010, 0.004, t + 0.032)], 0.0035, DK.IRON, segments=5)
        DK.drape("Island_Cloth", [(4.10, t + 0.0045), (4.18, t + 0.012), (4.27, t + 0.006), (4.36, t + 0.013), (4.45, t + 0.0055)], 0.30, (0.84, 0.82, 0.76, 1.0), axis='X', at=-0.05, thick=0.008, wave=0.012, waves=2, stripes=((0, 1, (0.42, 0.50, 0.56, 1.0)), (1, 3, (0.84, 0.82, 0.76, 1.0)), (3, 4, (0.42, 0.50, 0.56, 1.0))))
    with DK.bag("Chair_Towel" + T):                      # the striped cloth over a chair's back, as in the plate
        P = _turn(TX, TY + 0.90, math.pi - 0.14)
        rows = []
        for i in range(11):
            u = -0.135 + 0.27 * i / 10.0
            w = 0.005 * math.sin(i * 1.9)
            rows.append([P(u, v + (w if abs(z - 1.0) > 0.05 else 0.0), z) for v, z in ((-0.222, 0.60), (-0.236, 0.72), (-0.250, 0.86), (-0.268, 0.975), (-0.283, 1.006), (-0.302, 0.985), (-0.306, 0.88), (-0.296, 0.76), (-0.290, 0.64), (-0.288, 0.56))])
        for k, (a, b, c) in enumerate(((0, 2, (0.86, 0.83, 0.76, 1.0)), (2, 3, (0.42, 0.48, 0.54, 1.0)), (3, 6, (0.86, 0.83, 0.76, 1.0)), (6, 7, (0.42, 0.48, 0.54, 1.0)), (7, 8, (0.62, 0.36, 0.32, 1.0)), (8, 9, (0.86, 0.83, 0.76, 1.0)))):
            DK.sheet(f"Chair_Towel_{k}", [r[a:b + 1] for r in rows], 0.011, c)


# ── the west wall and the front hall ──────────────────────────────
def build_west_and_hall():
    F = hung_on()
    W = F["W"]
    with DK.bag("Pantry_Door"):
        DK.casing(faces()["W"], "Pantry_Casing", 4.60, 0.80, 2.07, TRIM)
        DK.door_leaf("Pantry_Door", (XW + 0.020, 5.00), 0.80, 2.055, -math.pi / 2.0, KK.WHITE_SHAKER, t=0.036, panels=((0.07, 0.42), (0.49, 0.94)), knob_col=KK.NICKEL)
    # "the phone in the kitchen rings. It is the landline": an almond wall phone, the handset hung in its cradle,
    # the keypad, the coiled cord looping down. The cord is as thick as a cord looks from two metres.
    alm, alm_dk, key = (0.95, 0.93, 0.86, 1.0), (0.84, 0.81, 0.72, 1.0), (0.32, 0.30, 0.28, 1.0)
    py, pz = 3.40, 1.42
    with DK.bag("Phone_Wall"):
        W.ring("Phone_Wall_Base", py, pz - 0.02, 0.125, 0.300, [(0.0, 0.0), (0.0, 0.040), (0.012, 0.056)], alm, cap=True)
        W.ring("Phone_Wall_Dial", py, pz - 0.095, 0.092, 0.105, [(0.0, 0.050), (0.0, 0.062), (0.004, 0.066)], alm_dk, cap=True)
        for r in range(4):
            for c in range(3):
                W.box(f"Phone_Wall_Key_{r}_{c}", py + (c - 1) * 0.026, 0.064, pz - 0.058 - r * 0.0235, 0.019, 0.010, 0.0165, key, chamfer=0.002)
        hx = 0.090
        DK.loft("Phone_Wall_Handset", [[W.p(py + 0.020 * k * math.cos(q * math.pi / 5), d + 0.018 * k * math.sin(q * math.pi / 5), z) for q in range(10)] for k, d, z in ((1.0, hx + 0.004, pz + 0.002), (0.90, hx + 0.014, pz + 0.030), (0.86, hx + 0.018, pz + 0.060), (0.90, hx + 0.014, pz + 0.095), (1.0, hx + 0.004, pz + 0.120))], alm_dk)
        for nm, dz in (("Ear", 0.128), ("Mouth", -0.010)):
            DK.soft(f"Phone_Wall_Handset_{nm}", W.p(py, 0.080, pz + dz), (0.062, 0.062, 0.058), alm_dk, round=0.5, rings=8, segments=14)
        W.box("Phone_Wall_Cradle", py, 0.050, pz + 0.158, 0.085, 0.030, 0.014, alm, chamfer=0.004)
        # one coil, from the mouthpiece down in a loop and back up into the base
        pts, N, turns = [], 200, 25
        for i in range(N + 1):
            t = i / N
            a = 2 * math.pi * turns * t
            if t < 0.5:
                u, z = py + 0.012 + 0.022 * math.sin(t * math.pi), pz - 0.045 - 0.30 * math.sin(min(1.0, t * 2.0) * math.pi / 2.0)
            else:
                u, z = py + 0.012 - 0.050 * math.sin((t - 0.5) * math.pi) + 0.022, pz - 0.345 + 0.170 * (1.0 - math.cos((t - 0.5) * math.pi))
            e = min(1.0, 12 * t, 12 * (1 - t))
            pts.append(W.p(u + 0.0135 * e * math.cos(a), 0.052 - 0.012 * t + 0.0135 * e * math.sin(a), z))
        make_tube("Phone_Wall_Cord", pts, 0.0055, alm_dk, segments=5)
    make_box("Wear_Phone_HandPatch", (XW + 0.0135, py, 1.28), (0.002, 0.16, 0.14), DK.shade(PAL["wall"], 0.95))
    make_box("Wear_Phone_CordArc", (XW + 0.0135, 3.10, 1.04), (0.002, 0.50, 0.03), DK.shade(PAL["wall"], 0.95))
    with DK.bag("Phone_Shelf"):                          # a shelf for the pad and the pens, and the directory nobody opens
        W.box("Phone_Shelf", 3.42, 0.0, 1.005, 0.62, 0.19, 0.026, DK.OAK_DK, chamfer=0.006)
        for s in (-1, 1):
            W.tube(f"Phone_Shelf_Bracket_{s:+d}", [(3.42 + s * 0.23, 0.010, 0.90), (3.42 + s * 0.23, 0.080, 0.925), (3.42 + s * 0.23, 0.150, 0.990)], 0.009, DK.IRON, segments=6)
        W.box("Phone_Book", 3.215, 0.012, 1.040, 0.17, 0.150, 0.044, (0.82, 0.70, 0.36, 1.0), chamfer=0.004)
        W.box("Phone_Pad", 3.625, 0.030, 1.025, 0.105, 0.135, 0.014, PAPER, chamfer=0.002)
        W.box("Phone_Pad_Head", 3.625, 0.020, 1.027, 0.105, 0.020, 0.018, (0.40, 0.30, 0.24, 1.0), chamfer=0.002)
        p = W.p(3.50, 0.10, 1.018)
        make_lathe("Phone_Pens_Cup", p, [(0.0, 0.0), (0.030, 0.0), (0.033, 0.080), (0.029, 0.080), (0.026, 0.008), (0.0, 0.008)], TEAL_DK, segments=14)
        for k, (a, b) in enumerate(((0.5, 0.150), (2.6, 0.165), (4.4, 0.140))):
            make_tube(f"Phone_Pen_{k}", [(p[0] + 0.010 * math.cos(a), p[1] + 0.010 * math.sin(a), p[2] + 0.02), (p[0] + 0.030 * math.cos(a), p[1] + 0.030 * math.sin(a), p[2] + b)], 0.0055, ((0.20, 0.30, 0.52, 1.0), (0.80, 0.62, 0.20, 1.0), (0.24, 0.24, 0.26, 1.0))[k], segments=6)
    with DK.bag("Calendar"):                             # "looked at the kitchen calendar and counted backward" (ch22)
        W.box("Calendar_Nail", 2.55, 0.0, 1.875, 0.012, 0.016, 0.012, DK.IRON, chamfer=0.0)
        W.box("Calendar_Picture", 2.55, 0.0, 1.725, 0.38, 0.011, 0.25, PAPER, chamfer=0.002)
        W.box("Calendar_Print", 2.55, 0.010, 1.725, 0.34, 0.003, 0.21, (0.50, 0.62, 0.70, 1.0), chamfer=0.0)
        W.box("Calendar_Print_Land", 2.55, 0.012, 1.665, 0.34, 0.004, 0.09, (0.44, 0.52, 0.38, 1.0), chamfer=0.0)
        W.cyl("Calendar_Print_Tree", 2.62, 0.015, 1.745, 0.042, 0.005, (0.30, 0.42, 0.28, 1.0), segments=10)
        W.box("Calendar_Print_Trunk", 2.62, 0.013, 1.690, 0.010, 0.005, 0.06, (0.34, 0.26, 0.20, 1.0), chamfer=0.0)
        W.box("Calendar_Body", 2.55, 0.0, 1.465, 0.38, 0.012, 0.26, PAPER, chamfer=0.002)
        for k in range(11):
            W.tube(f"Calendar_Coil_{k}", [(2.55 - 0.165 + k * 0.033, 0.006, 1.588), (2.55 - 0.165 + k * 0.033, 0.020, 1.596), (2.55 - 0.165 + k * 0.033, 0.006, 1.606)], 0.0035, DK.IRON, segments=5)
        W.box("Calendar_Grid", 2.55, 0.011, 1.560, 0.33, 0.003, 0.028, (0.36, 0.42, 0.48, 1.0), chamfer=0.0)
        for r in range(5):
            for c in range(7):
                if (r, c) in ((0, 0), (4, 5), (4, 6)):
                    continue
                W.box(f"Calendar_Day_{r}_{c}", 2.55 + (c - 3) * 0.048, 0.011, 1.520 - r * 0.037, 0.042, 0.0025, 0.031, (0.98, 0.97, 0.93, 1.0) if c not in (0, 6) else (0.88, 0.86, 0.80, 1.0), chamfer=0.0)
    with DK.bag("Key_Hooks"):
        ky = 2.55
        W.box("Key_Hooks", ky, 0.0, 1.235, 0.36, 0.022, 0.075, OAK, chamfer=0.006)
        for k in range(5):
            u = ky - 0.14 + k * 0.07
            W.tube(f"Key_Hook_{k}", [(u, 0.020, 1.240), (u, 0.050, 1.232), (u, 0.056, 1.252)], 0.0055, DK.BRASS, segments=6)
        for k, u in ((0, ky - 0.14), (2, ky), (3, ky + 0.07)):
            W.tube(f"Key_Loop_{k}", [(u, 0.048, 1.234), (u + 0.012, 0.050, 1.214), (u, 0.050, 1.198), (u - 0.012, 0.050, 1.214), (u, 0.048, 1.234)], 0.0035, DK.STEEL, segments=5)
            for e in range(2):
                W.box(f"Key_Blade_{k}_{e}", u + (e - 0.5) * 0.016, 0.044 + 0.006 * e, 1.165, 0.013, 0.005, 0.062, DK.BRASS if e else DK.STEEL, chamfer=0.001)
        W.box("Key_Fob", ky + 0.074, 0.055, 1.150, 0.030, 0.008, 0.060, (0.60, 0.28, 0.24, 1.0), chamfer=0.003)
    DI.make_pinboard("Message_Board", (XW + 0.013, 5.70, 1.50), '+X', w=0.78, h=0.58, seed=6, papers=13, string=False)
    with DK.bag("West_Pictures"):
        DK.wall_picture(W, "West_Picture_0", 3.02, 1.80, 0.19, 0.25, DK.OAK_DK, art=1, bar=0.024)
        DK.wall_picture(W, "West_Picture_1", 3.02, 1.42, 0.19, 0.19, DK.OAK_DK, art=3, bar=0.024)
        DK.wall_picture(W, "West_Picture_2", 3.80, 1.86, 0.30, 0.22, DK.BRASS, art=0, bar=0.024)
        DK.wall_picture(W, "West_Picture_3", 5.70, 2.16, 0.62, 0.30, DK.OAK_DK, art=2, bar=0.032)
    with DK.bag("Kitchen_Bin"):                          # the pedal bin and the paper sack of recycling, under the board
        x, y = -4.17, 5.86
        DK.loft("Kitchen_Bin", [rrect(x, y, 0.32, 0.36, 0.09, 0.012), rrect(x, y, 0.34, 0.38, 0.10, 0.03), rrect(x, y, 0.36, 0.40, 0.10, 0.58), rrect(x, y, 0.36, 0.40, 0.10, 0.605)], DK.STEEL)
        DK.loft("Kitchen_Bin_Lid", [rrect(x, y, 0.375, 0.415, 0.105, 0.606), rrect(x, y, 0.375, 0.415, 0.105, 0.630), rrect(x, y, 0.30, 0.34, 0.09, 0.668), rrect(x, y, 0.12, 0.16, 0.05, 0.680)], DK.IRON)
        make_box("Kitchen_Bin_Pedal", (x + 0.20, y, 0.028), (0.07, 0.11, 0.016), DK.IRON, chamfer=0.004)
        x, y = -4.20, 5.38
        rows = []
        DK.loft("Recycling_Sack", [rrect(x, y, 0.20, 0.30, 0.01, 0.002, 2), rrect(x, y, 0.21, 0.31, 0.012, 0.20, 2), rrect(x + 0.004, y, 0.195, 0.31, 0.012, 0.40, 2), rrect(x + 0.004, y, 0.185, 0.30, 0.012, 0.40, 2), rrect(x, y, 0.185, 0.29, 0.010, 0.12, 2)], (0.70, 0.56, 0.38, 1.0))
        for k in range(4):
            make_rot_box(f"Recycling_Paper_{k}", (x - 0.05 + k * 0.032, y + 0.01 * (k % 2), 0.31), (0.014, 0.25, 0.34), (PAPER, (0.72, 0.66, 0.56, 1.0))[k % 2], pitch=0.06 * (k - 1))
        make_lathe("Recycling_Bottle", (x + 0.055, y - 0.09, 0.14), [(0.0, 0.0), (0.036, 0.0), (0.038, 0.21), (0.014, 0.27), (0.014, 0.33), (0.017, 0.33), (0.017, 0.35), (0.0, 0.35)], (0.30, 0.44, 0.32, 1.0), segments=12)
    build_hutch(F["S"])
    with DK.bag("South_Pier_Things"):                    # the pier by the back door: pictures, the boots, the umbrella
        S = F["S"]
        DK.wall_picture(S, "Pier_Picture_0", 3.78, 1.74, 0.34, 0.44, DK.OAK_DK, art=2, bar=0.035)
        DK.wall_picture(S, "Pier_Picture_1", 4.18, 1.60, 0.20, 0.26, DK.BRASS, art=1, bar=0.026)
        DK.wall_picture(S, "Pier_Picture_2", 3.70, 1.32, 0.26, 0.20, DK.BRASS, art=3, bar=0.026)
        make_box("Boot_Tray", (3.86, 0.33, 0.014), (0.80, 0.36, 0.028), (0.30, 0.30, 0.31, 1.0), chamfer=0.008)
        for k, (bx, yw) in enumerate(((3.62, 0.10), (3.76, -0.06))):
            DK.loft(f"Rain_Boot_{k}_Leg", [rrect(bx, 0.25, 0.10, 0.13, 0.045, 0.05), rrect(bx, 0.25, 0.10, 0.12, 0.045, 0.14), rrect(bx, 0.245, 0.115, 0.125, 0.05, 0.33), rrect(bx, 0.245, 0.120, 0.130, 0.055, 0.345), rrect(bx, 0.245, 0.095, 0.105, 0.045, 0.345), rrect(bx, 0.245, 0.080, 0.09, 0.04, 0.18)], (0.28, 0.40, 0.36, 1.0))
            DK.soft(f"Rain_Boot_{k}_Foot", (bx, 0.33, 0.075), (0.105, 0.27, 0.095), (0.28, 0.40, 0.36, 1.0), yaw=yw, round=0.45)
        DI.make_shoes("Pier", 4.06, 0.33, math.pi / 2.0, kind='sneaker', col=(0.80, 0.78, 0.74, 1.0), seed=4, z0=0.028, name="Pier_Shoes")
    build_hall(F)


def build_hutch(S):
    """a pine hutch against the south pier: the good plates, the cookery books, jars, a basket"""
    x0, x1, d = -3.95, -2.72, 0.42
    c, w = (x0 + x1) / 2.0, x1 - x0
    col = (0.66, 0.50, 0.33, 1.0)
    dk = DK.shade(col, 0.82)
    with DK.bag("Hutch"):
        S.box("Hutch_Base", c, 0.03, 0.47, w - 0.04, d - 0.05, 0.76, col, chamfer=0.0)
        S.box("Hutch_Plinth", c, 0.03, 0.05, w - 0.08, d - 0.09, 0.10, dk, chamfer=0.0)
        S.box("Hutch_Top", c, 0.02, 0.865, w + 0.03, d + 0.0, 0.034, col, chamfer=0.009)
        B = DK.Face(0.0, YS + d - 0.02, '+Y')
        for k in range(2):
            u = c + (k - 0.5) * (w / 2.0 - 0.02)
            B.door(f"Hutch_Door_{k}", u, 0.345, w / 2.0 - 0.035, 0.47, col, rail=0.07)
            DK.knob(B, f"Hutch_Door_Knob_{k}", u + (0.5 - k) * 2 * (w / 4.0 - 0.055), 0.022, 0.40, DK.BRASS)
            B.door(f"Hutch_Drawer_{k}", u, 0.715, w / 2.0 - 0.035, 0.22, col, rail=0.040)
            for s in (-1, 1):
                DK.knob(B, f"Hutch_Drawer_Knob_{k}_{s}", u + s * 0.13, 0.022, 0.715, DK.BRASS)
        for s in (-1, 1):
            S.box(f"Hutch_Side_{s:+d}", c + s * (w / 2.0 - 0.012), 0.03, 1.49, 0.024, 0.25, 1.22, col, chamfer=0.0)
        S.box("Hutch_Back", c, 0.024, 1.49, w - 0.04, 0.014, 1.22, dk, chamfer=0.0)
        for k in range(8):
            S.box(f"Hutch_Back_Bead_{k}", c - w / 2.0 + 0.10 + k * (w - 0.20) / 7.0, 0.036, 1.49, 0.012, 0.006, 1.20, col, chamfer=0.0)
        for k, z in enumerate((1.24, 1.56, 1.87)):
            S.box(f"Hutch_Shelf_{k}", c, 0.038, z, w - 0.048, 0.225, 0.022, col, chamfer=0.004)
            S.box(f"Hutch_Shelf_{k}_Lip", c, 0.225, z + 0.040, w - 0.048, 0.010, 0.012, col, chamfer=0.0) if k < 2 else None
        DK.run(S, "Hutch_Cornice", x0 - 0.045, x1 + 0.045, [(0.02, 2.09), (0.285, 2.09), (0.292, 2.11), (0.330, 2.155), (0.330, 2.175), (0.02, 2.175)], col)
        S.box("Hutch_Frieze", c, 0.262, 2.045, w - 0.02, 0.018, 0.10, col, chamfer=0.0)
    with DK.bag("Hutch_Things"):
        for k in range(4):                               # the platters on edge
            DK.plate_up(S, f"Hutch_Plate_{k}", x0 + 0.19 + k * 0.285, 0.060, 1.252, 0.125, (DK.CREAM, (0.60, 0.70, 0.76, 1.0))[k % 2], lean=0.16)
            DK.plate_up(S, f"Hutch_Plate_B_{k}", x0 + 0.17 + k * 0.215, 0.060, 1.572, 0.095, ((0.60, 0.70, 0.76, 1.0), DK.WHITE)[k % 2], lean=0.16)
        make_lathe("Hutch_Teapot", S.p(x1 - 0.17, 0.140, 1.572), [(0.0, 0.0), (0.040, 0.0), (0.075, 0.040), (0.078, 0.075), (0.050, 0.115), (0.020, 0.122), (0.016, 0.134), (0.0, 0.142)], DK.CREAM, segments=18)
        a = S.p(x1 - 0.17, 0.140, 1.572)
        make_tube("Hutch_Teapot_Spout", [(a[0] - 0.070, a[1], a[2] + 0.05), (a[0] - 0.105, a[1], a[2] + 0.075), (a[0] - 0.125, a[1], a[2] + 0.115)], 0.012, DK.CREAM, segments=7)
        make_tube("Hutch_Teapot_Handle", [(a[0] + 0.060, a[1], a[2] + 0.100), (a[0] + 0.108, a[1], a[2] + 0.095), (a[0] + 0.108, a[1], a[2] + 0.045), (a[0] + 0.070, a[1], a[2] + 0.030)], 0.008, DK.CREAM, segments=6)
        for k in range(5):                               # cups hung from the shelf above
            p = S.p(x0 + 0.17 + k * 0.215, 0.175, 1.755)
            make_tube(f"Hutch_Cup_Hook_{k}", [(p[0], p[1], 1.86), (p[0], p[1], 1.835), (p[0] + 0.012, p[1], 1.828)], 0.004, DK.BRASS, segments=5)
            DK.mug(f"Hutch_Cup_{k}", p[0] - 0.035, p[1], 1.745, (DK.WHITE, (0.60, 0.70, 0.76, 1.0), DK.CREAM)[k % 3], r=0.036, h=0.076, yaw=0.3)
        DK.books_row(S, "Hutch_Book", x0 + 0.05, x0 + 0.56, 0.040, 1.882, h=0.17, depth=0.15, seed=3)
        for k, (u, h, c2) in enumerate(((x0 + 0.70, 0.15, (0.74, 0.62, 0.40, 1.0)), (x0 + 0.83, 0.12, (0.58, 0.32, 0.26, 1.0)), (x0 + 0.95, 0.14, (0.80, 0.78, 0.70, 1.0)), (x0 + 1.08, 0.11, (0.40, 0.48, 0.38, 1.0)))):
            p = S.p(u, 0.14, 1.881)
            make_lathe(f"Hutch_Jar_{k}", p, [(0.0, 0.0), (0.046, 0.0), (0.050, 0.010), (0.050, h - 0.03), (0.040, h - 0.018), (0.044, h - 0.016), (0.044, h + 0.004), (0.0, h + 0.008)], c2, segments=16)
        DK.basket("Hutch_Basket", *S.p(x0 + 0.28, 0.215, 0.883), 0.36, 0.24, 0.13)
        for k in range(3):
            DK.soft(f"Hutch_Napkin_{k}", S.p(x0 + 0.20 + k * 0.08, 0.215, 1.00), (0.075, 0.18, 0.05), ((0.62, 0.36, 0.30, 1.0), DK.CREAM, (0.42, 0.50, 0.54, 1.0))[k], round=0.4)
        DK.standing_photo("Hutch_Photo", *S.p(x0 + 0.66, 0.24, 0.883), 0.19, 0.24, math.pi + 0.18, DK.OAK_DK, art=2)
        make_lathe("Hutch_Vase", S.p(x1 - 0.18, 0.21, 0.883), [(0.0, 0.0), (0.034, 0.0), (0.052, 0.050), (0.034, 0.130), (0.026, 0.165), (0.034, 0.185), (0.028, 0.185), (0.020, 0.165), (0.0, 0.150)], (0.52, 0.62, 0.64, 1.0), segments=16)
        p = S.p(x1 - 0.18, 0.21, 0.883 + 0.18)
        DK.plant("Hutch_Vase_Leaves", *p, h=0.17, r=0.10, n=18, leaf_l=0.07, leaf_w=0.03, seed=14)
        DK.basket("Hutch_Top_Basket", *S.p(c - 0.28, 0.17, 2.177), 0.42, 0.24, 0.18)
        DK.pot("Hutch_Top_Pot", *S.p(c + 0.30, 0.17, 2.177), 0.075, 0.12, DK.CLAY)
        DK.plant("Hutch_Top_Leaves", *S.p(c + 0.30, 0.19, 2.29), h=0.16, r=0.19, n=34, leaf_l=0.085, leaf_w=0.052, seed=17, trail=0.38)


def build_hall(F):
    """THE FRONT HALL: the front door at its north end with its glass, the coats, the bench and the table under
    the photographs, the runner; the passage south beside the stair."""
    hx = (HALL_X + X0) / 2.0
    W, E, N, S = F["HW"], F["HE"], F["HN"], F["HS"]
    with DK.bag("Hall_Runner"):
        DK.drape("Hall_Runner", [(1.35, 0.006), (1.37, 0.007), (2.4, 0.007), (3.6, 0.007), (4.8, 0.007), (5.78, 0.007), (5.80, 0.006)], 0.74, (0.46, 0.28, 0.24, 1.0), axis='X', at=hx - 0.02, thick=0.013, wave=0.0, fringe=0.06)
        for s in (-1, 1):
            make_box(f"Hall_Runner_Band_{s:+d}", (hx - 0.02 + s * 0.29, 3.575, 0.0145), (0.045, 4.30, 0.003), (0.74, 0.62, 0.44, 1.0), chamfer=0.0)
        for k in range(9):
            make_chamfer_box(f"Hall_Runner_Figure_{k}", (hx - 0.02, 1.72 + k * 0.465, 0.0150), (0.20, 0.20, 0.004), ((0.74, 0.62, 0.44, 1.0), (0.32, 0.38, 0.44, 1.0))[k % 2], chamfer=0.001, yaw=math.pi / 4.0)
    dx = -5.55
    red = (0.36, 0.26, 0.21, 1.0)
    with DK.bag("Front_Door"):
        # "Through the front-door glass she can see who is on the porch" (ch22): nine panes over two panels
        DK.door_leaf("Front_Door", (dx - 0.452, Y1 - 0.02), 0.904, 2.045, 0.0, red, z0=0.022, t=0.046, panels=((0.10, 0.40),), glass=(0.47, 0.92), muntins=(3, 3), knob_col=DK.BRASS)
        N.box("Front_Door_Deadbolt", dx + 0.392, 0.10 - 0.142, 1.16, 0.052, 0.036, 0.052, DK.BRASS)
        for s in (-1, 1):
            make_box(f"Front_Door_Jamb_{s:+d}", (dx + s * 0.464, Y1, 1.04), (0.022, 0.24, 2.08), TRIM, chamfer=0.0)
        make_box("Front_Door_Lining", (dx, Y1, 2.074), (0.95, 0.24, 0.016), TRIM, chamfer=0.0)
        make_box("Front_Door_Threshold", (dx, Y1, 0.010), (0.91, 0.28, 0.020), DK.OAK_DK, chamfer=0.0)
        DK.casing(N, "Front_Door_Casing", dx, 0.95, 2.08, TRIM)
        DK.casing(DK.Face(0.0, Y1 + 0.1, '+Y'), "Front_Door_Casing_Out", dx, 0.95, 2.08, TRIM)
        make_box("Front_Door_Mat", (dx, YN - 0.36, 0.010), (0.78, 0.48, 0.020), (0.42, 0.34, 0.24, 1.0), chamfer=0.006)
        for k in range(3):
            make_box(f"Front_Door_Hinge_{k}", (dx - 0.448, YN + 0.052, 0.30 + k * 0.78), (0.016, 0.024, 0.09), DK.BRASS, chamfer=0.002)
    with DK.bag("Hall_Coat_Rail"):
        W.box("Hall_Coat_Rail", 5.40, 0.0, 1.68, 1.10, 0.024, 0.11, DK.OAK_DK, chamfer=0.006)
        W.box("Hall_Hat_Shelf", 5.40, 0.0, 1.86, 1.16, 0.24, 0.028, DK.OAK_DK, chamfer=0.007)
        for s in (-1, 1):
            W.tube(f"Hall_Hat_Shelf_Bracket_{s:+d}", [(5.40 + s * 0.50, 0.024, 1.72), (5.40 + s * 0.50, 0.11, 1.765), (5.40 + s * 0.50, 0.20, 1.845)], 0.010, DK.IRON, segments=6)
        for k in range(5):
            u = 4.95 + k * 0.225
            W.tube(f"Hall_Peg_{k}", [(u, 0.022, 1.685), (u, 0.075, 1.690), (u, 0.090, 1.712)], 0.011, DK.BRASS, segments=7)
        # a hat, a folded scarf and a basket of gloves on the shelf
        p = W.p(5.05, 0.125, 1.875)
        make_lathe("Hall_Hat", p, [(0.0, 0.0), (0.118, 0.0), (0.122, 0.006), (0.075, 0.012), (0.070, 0.075), (0.055, 0.095), (0.0, 0.088)], (0.62, 0.52, 0.38, 1.0), segments=20)
        make_lathe("Hall_Hat_Band", (p[0], p[1], p[2] + 0.014), [(0.072, 0.0), (0.078, 0.0), (0.076, 0.022), (0.071, 0.022), (0.072, 0.0)], DK.IRON, segments=20)
        DK.soft("Hall_Scarf", W.p(5.38, 0.125, 1.912), (0.19, 0.24, 0.072), (0.56, 0.32, 0.28, 1.0), round=0.35)
        DK.basket("Hall_Glove_Basket", *W.p(5.72, 0.125, 1.875), 0.20, 0.28, 0.14, handles=False)
    for k, (u, col, L, wd, coll, seed) in enumerate(((5.06, (0.30, 0.34, 0.42, 1.0), 0.98, 0.42, "hood", 1), (5.42, (0.62, 0.46, 0.30, 1.0), 0.84, 0.42, "shirt", 2), (5.76, (0.24, 0.24, 0.26, 1.0), 1.02, 0.40, None, 3))):
        with DK.bag(f"Hall_Coat_{k}"):
            DK.hung(W, f"Hall_Coat_{k}", u, 1.685, L, wd, col, out=0.040, depth=0.17, folds=4 + k % 2, sleeves=0.50, collar=coll, open_front=True, seed=seed)
    with DK.bag("Hall_Bench"):                           # the bench under the coats, shoes beneath it
        W.box("Hall_Bench_Seat", 5.40, 0.03, 0.455, 1.12, 0.36, 0.035, OAK, chamfer=0.008)
        for s in (-1, 1):
            W.box(f"Hall_Bench_End_{s:+d}", 5.40 + s * 0.52, 0.04, 0.22, 0.030, 0.33, 0.44, OAK, chamfer=0.004)
        W.box("Hall_Bench_Shelf", 5.40, 0.05, 0.145, 1.01, 0.31, 0.022, OAK, chamfer=0.004)
        W.box("Hall_Bench_Rail", 5.40, 0.05, 0.40, 1.01, 0.020, 0.07, OAK, chamfer=0.004)
        DK.soft("Hall_Bench_Cushion", W.p(5.40, 0.205, 0.500), (0.35, 1.06, 0.065), (0.52, 0.54, 0.50, 1.0), round=0.28, puff=0.1, rings=10, segments=24)
    for k, (u, kind, c) in enumerate(((5.08, 'sneaker', (0.42, 0.48, 0.56, 1.0)), (5.42, 'sneaker', (0.74, 0.70, 0.64, 1.0)), (5.74, 'sneaker', (0.30, 0.26, 0.24, 1.0)))):
        DI.make_shoes(f"Hall_{k}", *W.p(u, 0.20, 0.0)[:2], 0.0 + 0.05 * k, kind=kind, col=c, seed=k + 2, z0=0.157, name=f"Hall_Shoes_{k}")
    with DK.bag("Hall_Table"):
        u0, u1, d = 2.42, 3.92, 0.30
        c = (u0 + u1) / 2.0
        W.box("Hall_Table_Top", c, 0.028, 0.815, u1 - u0, d, 0.030, DK.OAK_DK, chamfer=0.008)
        W.box("Hall_Table_Apron", c, 0.045, 0.735, u1 - u0 - 0.08, d - 0.045, 0.125, DK.OAK_DK, chamfer=0.004)
        B = DK.Face(W.x + d, 0.0, '+X')
        for k in range(3):
            B.door(f"Hall_Table_Drawer_{k}", u0 + 0.27 + k * 0.48, 0.735, 0.44, 0.095, DK.OAK_DK, t=0.014, rail=0.020, raised=False)
            DK.knob(B, f"Hall_Table_Knob_{k}", u0 + 0.27 + k * 0.48, 0.014, 0.735, DK.BRASS, r=0.013)
        for a in (u0 + 0.05, u1 - 0.05):
            for b in (0.065, d - 0.02):
                p = W.p(a, b, 0.0)
                make_lathe(f"Hall_Table_Leg_{int(a * 10)}_{int(b * 100)}", p, [(0.0, 0.0), (0.014, 0.0), (0.020, 0.05), (0.024, 0.45), (0.016, 0.60), (0.024, 0.64), (0.024, 0.68), (0.0, 0.68)], DK.OAK_DK, segments=10)
        W.box("Hall_Table_Shelf", c, 0.050, 0.190, u1 - u0 - 0.12, d - 0.05, 0.022, DK.OAK_DK, chamfer=0.004)
        DK.table_lamp("Hall_Lamp", *W.p(3.72, 0.17, 0.830), h=0.44, r=0.125, col=(0.62, 0.44, 0.32, 1.0))
        DK.bowl("Hall_Bowl", *W.p(3.30, 0.17, 0.830), 0.095, 0.060, (0.44, 0.52, 0.56, 1.0))
        for k in range(3):
            make_chamfer_box(f"Hall_Mail_{k}", W.p(2.92 + 0.012 * k, 0.17, 0.834 + 0.007 * k), (0.115, 0.225, 0.006), (PAPER, (0.86, 0.88, 0.92, 1.0), PAPER)[k], chamfer=0.001, yaw=0.10 * (k - 1))
        DK.pot("Hall_Pot", *W.p(2.56, 0.17, 0.830), 0.065, 0.11, DK.WHITE)
        DK.plant("Hall_Pot_Leaves", *W.p(2.56, 0.17, 0.925), h=0.24, r=0.13, n=24, leaf_l=0.12, leaf_w=0.05, seed=23)
        DK.basket("Hall_Basket_0", *W.p(2.78, 0.175, 0.202), 0.23, 0.42, 0.22)
        DK.basket("Hall_Basket_1", *W.p(3.52, 0.175, 0.202), 0.23, 0.42, 0.22)
        DK.soft("Hall_Basket_Blanket", W.p(3.52, 0.175, 0.42), (0.18, 0.36, 0.10), (0.60, 0.42, 0.34, 1.0), round=0.5)
    for k in range(3):                                   # the hall's three photographs hang where their pictures go
        with DK.bag(f"Hall_Photo_{k}_Frame"):
            W.frame(f"Hall_Photo_{k}_Frame", 2.60 + k * 0.55, 1.55, 0.28, 0.34, OAK_DK, bar=0.035, depth=0.036, lip=0.022)
            W.box(f"Hall_Photo_{k}_Frame_Back", 2.60 + k * 0.55, 0.001, 1.55, 0.31, 0.020, 0.37, OAK_DK, chamfer=0.0)
        make_box(f"Hall_Photo_{k}", (HALL_X + 0.126, 2.60 + k * 0.55, 1.55), (0.004, 0.28, 0.34),
                 ((0.58, 0.52, 0.44, 1.0), (0.44, 0.56, 0.66, 1.0), (0.66, 0.60, 0.50, 1.0))[k])
    with DK.bag("Hall_Pictures"):
        DK.wall_picture(W, "Hall_Picture_W", 1.72, 1.60, 0.50, 0.62, DK.OAK_DK, art=0, bar=0.045)
        DK.wall_picture(E, "Hall_Mirror", 3.40, 1.52, 0.56, 0.86, DK.BRASS, art=0, bar=0.055)
        for k, (u, z, w, h, a) in enumerate(((4.55, 1.66, 0.40, 0.30, 2), (4.55, 1.26, 0.40, 0.30, 0), (5.15, 1.46, 0.34, 0.46, 1), (5.72, 1.66, 0.30, 0.30, 3), (5.72, 1.28, 0.30, 0.22, 2), (6.25, 1.50, 0.34, 0.44, 0),
                                             (0.55, 1.55, 0.40, 0.52, 3), (-0.15, 1.55, 0.40, 0.52, 1), (-0.85, 1.55, 0.40, 0.52, 2), (-1.55, 1.55, 0.40, 0.52, 0))):
            DK.wall_picture(E, f"Hall_Picture_E_{k}", u, z, w, h, (DK.OAK_DK, DK.IRON)[k % 2], art=a, bar=0.030)
        DK.wall_picture(S, "Hall_Picture_S", -4.98, 1.50, 0.52, 0.66, DK.OAK_DK, art=0, bar=0.045)
    with DK.bag("Hall_South_End"):                       # the passage's far end: a plant on a stand
        x, y = -5.00, -4.60
        for k in range(3):
            a = k * 2.094 + 0.5
            make_tube(f"Hall_Stand_Leg_{k}", [(x + 0.16 * math.cos(a), y + 0.16 * math.sin(a), 0.0), (x + 0.10 * math.cos(a), y + 0.10 * math.sin(a), 0.44)], 0.013, DK.OAK_DK, segments=7)
        make_cyl("Hall_Stand_Top", (x, y, 0.455), 0.155, 0.030, DK.OAK_DK, segments=18)
        DK.pot("Hall_Stand_Pot", x, y, 0.470, 0.115, 0.19, (0.52, 0.60, 0.62, 1.0))
        DK.ficus("Hall_Stand_Leaves", x, y, 0.62, 0.70, 0.22, n=30, leaf_l=0.19, leaf_w=0.09, seed=27)
    with DK.bag("Hall_Umbrella_Stand"):
        x, y = HALL_X + 0.27, 6.44
        make_lathe("Hall_Umbrella_Stand", (x, y, 0.0), [(0.0, 0.0), (0.105, 0.0), (0.115, 0.02), (0.105, 0.24), (0.120, 0.46), (0.108, 0.46), (0.093, 0.24), (0.0, 0.03)], (0.46, 0.54, 0.56, 1.0), segments=20)
        for k, (a, h, c) in enumerate(((0.6, 0.86, (0.24, 0.28, 0.36, 1.0)), (2.9, 0.80, (0.52, 0.24, 0.22, 1.0)))):
            p0, p1 = (x + 0.03 * math.cos(a), y + 0.03 * math.sin(a), 0.06), (x + 0.085 * math.cos(a), y + 0.085 * math.sin(a), h - 0.16)
            DK.loft(f"Hall_Umbrella_{k}", [[(p0[0] + (p1[0] - p0[0]) * t + r * math.cos(q * math.pi / 4), p0[1] + (p1[1] - p0[1]) * t + r * math.sin(q * math.pi / 4), p0[2] + (p1[2] - p0[2]) * t) for q in range(8)] for t, r in ((0.0, 0.008), (0.25, 0.026), (0.75, 0.034), (1.0, 0.014))], c)
            make_tube(f"Hall_Umbrella_{k}_Crook", [p1, (p1[0], p1[1], h), (p1[0] + 0.02 * math.cos(a), p1[1] + 0.02 * math.sin(a), h + 0.035), (p1[0] + 0.055 * math.cos(a), p1[1] + 0.055 * math.sin(a), h + 0.030), (p1[0] + 0.065 * math.cos(a), p1[1] + 0.065 * math.sin(a), h - 0.01)], 0.010, DK.OAK_DK, segments=7)
    with DK.bag("Hall_Lamp_Ceiling"):
        make_lathe("Hall_Ceiling_Lamp", (hx + 0.0, 3.0, CEIL - 0.145), [(0.0, 0.0), (0.09, 0.010), (0.150, 0.045), (0.165, 0.095), (0.176, 0.095), (0.176, 0.145), (0.0, 0.145)], (1.0, 0.95, 0.84, 1.0), segments=20)


# ── the family room through the opening ───────────────────────────
def build_family_room():
    """"Mike on Sunday afternoons in the early years, watching the Cowboys with his feet on the coffee table" (ch22):
    the sofa facing the television, the armchair, shelves, the window onto the back yard. Furnished on every side,
    because the camera walks through it: the sofa's back is what the kitchen sees."""
    F = hung_on()
    S, E, W, FN = faces()["FS"], F["FE"], F["FW"], F["FN"]
    sx, sy = 0.6, -1.40
    DR = (0.54, 0.46, 0.40, 1.0)
    with DK.bag("FR_Rug"):
        DK.loft("FR_Rug", [rrect(sx, -2.75, 3.60, 2.60, 0.02, 0.001, 1), rrect(sx, -2.75, 3.60, 2.60, 0.02, 0.018, 1)], DR)
        for k, (a, h, c) in enumerate(((0.10, 0.0205, (0.36, 0.28, 0.26, 1.0)), (0.30, 0.0215, (0.66, 0.58, 0.46, 1.0)), (0.36, 0.0225, DR))):
            DK.loft(f"FR_Rug_Border_{k}", [rrect(sx, -2.75, 3.60 - 2 * a, 2.60 - 2 * a, 0.02, 0.017, 1), rrect(sx, -2.75, 3.60 - 2 * a, 2.60 - 2 * a, 0.02, h, 1)], c)
        for i in range(7):
            for j in range(5):
                if (i + j) % 2 == 0:
                    make_chamfer_box(f"FR_Rug_Figure_{i}_{j}", (sx + (i - 3) * 0.42, -2.75 + (j - 2) * 0.40, 0.0235), (0.22, 0.22, 0.004), ((0.36, 0.40, 0.44, 1.0), (0.66, 0.58, 0.46, 1.0))[(i // 2 + j) % 2], chamfer=0.001, yaw=math.pi / 4.0)
        for s in (-1, 1):
            for k in range(44):
                y = -2.75 - 1.27 + 2.54 * k / 43.0
                make_tube(f"FR_Rug_Fringe_{s:+d}_{k}", [(sx + s * 1.79, y, 0.010), (sx + s * 1.86, y + 0.008 * ((k * 7) % 3 - 1), 0.006)], 0.0060, (0.78, 0.72, 0.60, 1.0), segments=4)
    # the sofa, its back to the kitchen, facing the TV
    fab, fab2 = FABRIC, (0.50, 0.54, 0.58, 1.0)
    with DK.bag("FR_Sofa"):
        make_box("FR_Sofa_Base", (sx, sy - 0.01, 0.215), (2.04, 0.84, 0.20), fab, chamfer=0.020)
        DK.loft("FR_Sofa_Back", [[(sx + e * 1.02, sy + y, z) for y, z in ((0.20, 0.13), (0.20, 0.60), (0.215, 0.80), (0.255, 0.865), (0.33, 0.880), (0.405, 0.855), (0.440, 0.79), (0.445, 0.60), (0.445, 0.13))] for e in (-1, 1)], fab)
        for k in range(2):                               # the back's seams, and the skirt's edge, as the kitchen sees them
            make_tube(f"FR_Sofa_Back_Seam_{k}", [(sx + (k - 0.5) * 0.70, sy + 0.449, 0.15), (sx + (k - 0.5) * 0.70, sy + 0.449, 0.60), (sx + (k - 0.5) * 0.70, sy + 0.443, 0.79), (sx + (k - 0.5) * 0.70, sy + 0.408, 0.858), (sx + (k - 0.5) * 0.70, sy + 0.33, 0.884)], 0.007, DK.shade(fab, 0.8), segments=5)
        make_tube("FR_Sofa_Back_Piping", [(sx - 1.02, sy + 0.447, 0.135), (sx + 1.02, sy + 0.447, 0.135)], 0.009, DK.shade(fab, 0.8), segments=5)
        for e in (-1, 1):                                # rolled arms
            pts = ((-0.085, 0.12), (0.085, 0.12), (0.085, 0.44), (0.118, 0.50), (0.125, 0.56), (0.100, 0.615), (0.050, 0.645), (-0.030, 0.640), (-0.085, 0.600), (-0.095, 0.54), (-0.085, 0.46))
            ends = []
            for y, k in ((sy - 0.445, 0.92), (sy - 0.435, 1.0), (sy + 0.43, 1.0), (sy + 0.440, 0.92)):
                ends.append([(sx + e * (1.03 + a * k), y, 0.38 + (z - 0.38) * k) for a, z in pts])
            DK.loft(f"FR_Sofa_Arm_{e:+d}", ends, fab)
            DK.Face(sx, sy - 0.445, '-Y').cyl(f"FR_Sofa_Arm_Button_{e:+d}", e * 1.055, 0.004, 0.545, 0.045, 0.012, DK.shade(fab, 0.86), segments=16)
            for f in (-1, 1):
                make_lathe(f"FR_Sofa_Foot_{e:+d}_{f:+d}", (sx + e * 0.98, sy + f * 0.36, 0.0), [(0.0, 0.0), (0.022, 0.0), (0.030, 0.05), (0.034, 0.12), (0.0, 0.12)], OAK_DK, segments=10)
        for k in range(3):
            DK.soft(f"FR_Sofa_Cushion_{k}", (sx - 0.625 + k * 0.625, sy - 0.125, 0.395), (0.622, 0.655, 0.165), fab2, round=0.20, puff=0.16, rings=10, segments=28)
            DK.soft(f"FR_Sofa_Back_Cushion_{k}", (sx - 0.625 + k * 0.625, sy + 0.165, 0.655), (0.612, 0.19, 0.40), fab2, round=0.34, rings=10, segments=28)
    with DK.bag("FR_Sofa_Pillows"):
        for nm, x, y, z, w, yw, c in (("0", sx - 0.80, sy - 0.02, 0.650, 0.42, 0.25, (0.72, 0.42, 0.32, 1.0)), ("1", sx - 0.52, sy - 0.05, 0.625, 0.38, -0.12, (0.82, 0.78, 0.68, 1.0)), ("2", sx + 0.82, sy - 0.02, 0.645, 0.42, -0.28, (0.40, 0.50, 0.52, 1.0))):
            # a pillow on its edge, leaning back: pinched corners, a fat middle
            rows = []
            c0, s0 = math.cos(yw), math.sin(yw)
            for sgn in (1,):
                front, back = [], []
                for i in range(9):
                    a, b = [], []
                    for j in range(9):
                        u, v = i / 4.0 - 1.0, j / 4.0 - 1.0
                        fat = 0.085 * (max(0.0, 1.0 - u ** 4) * max(0.0, 1.0 - v ** 4)) ** 0.55 + 0.004
                        k = 1.0 - 0.07 * (1.0 - abs(u * v))
                        uu, vv = u * w / 2 * k, v * w / 2 * k
                        for lst, d in ((a, -fat), (b, fat)):
                            yy, zz = d * 0.96 - vv * -0.26, vv * 0.965 + d * 0.26
                            lst.append((x + uu * c0 - yy * s0, y + uu * s0 + yy * c0, z + zz))
                    front.append(a)
                    back.append(b)
                n = 9
                V = [p for r in front for p in r] + [p for r in back for p in r]
                Fc = []
                for i in range(n - 1):
                    for j in range(n - 1):
                        q = [i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1]
                        Fc.append(q)
                        Fc.append([n * n + t for t in reversed(q)])
                rim = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, n)] + [(i, n - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(n - 2, 0, -1)]
                ids = [i * n + j for i, j in rim]
                for p, q in zip(ids, ids[1:] + ids[:1]):
                    Fc.append([q, p, n * n + p, n * n + q])
                DK.mesh(f"FR_Sofa_Pillow_{nm}", V, Fc, c)
    with DK.bag("FR_Sofa_Throw"):                        # a knitted throw over the back, its fringe hanging on the kitchen's side
        yb, zt = sy, 0.905
        DK.drape("FR_Sofa_Throw", [(yb + 0.055, 0.46), (yb + 0.045, 0.60), (yb + 0.065, 0.74), (yb + 0.130, 0.868), (yb + 0.215, 0.905), (yb + 0.320, 0.908), (yb + 0.425, 0.890), (yb + 0.468, 0.82), (yb + 0.474, 0.68), (yb + 0.470, 0.54), (yb + 0.474, 0.41)], 0.62, (0.72, 0.46, 0.34, 1.0), axis='X', at=sx + 0.42, thick=0.018, wave=0.010, waves=3, n=18, fringe=0.075,
                 stripes=((0, 1, (0.86, 0.78, 0.64, 1.0)), (1, 7, (0.72, 0.46, 0.34, 1.0)), (7, 8, (0.86, 0.78, 0.64, 1.0)), (8, 9, (0.72, 0.46, 0.34, 1.0)), (9, 10, (0.86, 0.78, 0.64, 1.0))))
    with DK.bag("FR_Coffee_Table"):
        cy = -2.70
        make_chamfer_box("FR_Coffee_Table", (sx, cy, 0.405), (1.24, 0.64, 0.040), OAK, chamfer=0.010)
        for li, (lx, ly) in enumerate(((-0.54, -0.25), (0.54, -0.25), (-0.54, 0.25), (0.54, 0.25))):
            make_lathe(f"FR_Coffee_Table_Leg_{li}", (sx + lx, cy + ly, 0.0), [(0.0, 0.0), (0.020, 0.0), (0.028, 0.05), (0.022, 0.10), (0.032, 0.20), (0.032, 0.385), (0.0, 0.385)], OAK_DK, segments=12)
        for s in (-1, 1):
            make_box(f"FR_Coffee_Table_Apron_{s:+d}", (sx, cy + s * 0.262, 0.350), (1.06, 0.022, 0.068), OAK_DK, chamfer=0.004)
            make_box(f"FR_Coffee_Table_Apron_E_{s:+d}", (sx + s * 0.552, cy, 0.350), (0.022, 0.50, 0.068), OAK_DK, chamfer=0.004)
        make_box("FR_Coffee_Table_Shelf", (sx, cy, 0.150), (1.08, 0.50, 0.022), OAK, chamfer=0.005)
    with DK.bag("FR_Coffee_Table_Things"):
        t = 0.4255
        for k in range(3):
            DK.book(f"FR_Coffee_Table_Magazines_{k}", sx - 0.33 + 0.012 * k, -2.75, t + 0.014 * k, 0.29, 0.22, 0.014, ((0.70, 0.30, 0.26, 1.0), (0.34, 0.44, 0.52, 1.0), (0.86, 0.80, 0.62, 1.0))[k], yaw=0.12 * (k - 1))
        DK.loft("FR_Coffee_Tray", [rrect(sx + 0.10, -2.66, 0.36, 0.26, 0.04, t + 0.001), rrect(sx + 0.10, -2.66, 0.38, 0.28, 0.045, t + 0.030), rrect(sx + 0.10, -2.66, 0.355, 0.255, 0.04, t + 0.030), rrect(sx + 0.10, -2.66, 0.345, 0.245, 0.04, t + 0.010)], DK.WICKER)
        make_lathe("FR_Coffee_Candle", (sx + 0.03, -2.64, t + 0.010), [(0.0, 0.0), (0.040, 0.0), (0.043, 0.080), (0.038, 0.080), (0.036, 0.055), (0.0, 0.055)], (0.86, 0.82, 0.72, 1.0), segments=16)
        DK.pot("FR_Coffee_Pot", sx + 0.17, -2.68, t + 0.010, 0.050, 0.070, DK.WHITE)
        DK.plant("FR_Coffee_Pot_Leaves", sx + 0.17, -2.68, t + 0.07, h=0.09, r=0.075, n=20, leaf_l=0.050, leaf_w=0.026, seed=33, col=DK.LEAF_LT)
        make_chamfer_box("FR_Coffee_Table_Remote", (sx + 0.42, -2.60, t + 0.010), (0.050, 0.185, 0.020), (0.14, 0.14, 0.15, 1.0), chamfer=0.006, yaw=0.35)
        for k in range(8):
            c0, s0 = math.cos(0.35), math.sin(0.35)
            u, v = (k % 2 - 0.5) * 0.020, 0.055 - (k // 2) * 0.030
            make_cyl(f"FR_Coffee_Table_Remote_Key_{k}", (sx + 0.42 + u * c0 - v * s0, -2.60 + u * s0 + v * c0, t + 0.0215), 0.0055, 0.004, DK.STEEL, segments=8)
        make_lathe("FR_Coffee_Coaster", (sx + 0.38, -2.86, t), [(0.0, 0.0), (0.050, 0.0), (0.050, 0.007), (0.0, 0.007)], DK.OAK_DK, segments=16)
        DK.mug("FR_Coffee_Mug", sx + 0.38, -2.86, t + 0.008, (0.52, 0.62, 0.66, 1.0), yaw=0.8)
        DK.basket("FR_Coffee_Basket", sx - 0.28, -2.70, 0.162, 0.40, 0.30, 0.13)
        for k in range(3):
            DK.book(f"FR_Coffee_Shelf_Book_{k}", sx + 0.24, -2.70, 0.162 + 0.036 * k, 0.28 - 0.02 * k, 0.21, 0.035, ((0.30, 0.40, 0.36, 1.0), (0.74, 0.62, 0.40, 1.0), (0.42, 0.28, 0.26, 1.0))[k], yaw=0.06 * k)
    # the television on its console on the south wall, with its speakers, its boxes and its cables
    with DK.bag("FR_TV_Console"):
        c, d = sx, 0.44
        S.box("FR_TV_Console_Top", c, 0.035, 0.585, 1.90, d + 0.02, 0.034, OAK_DK, chamfer=0.008)
        S.box("FR_TV_Console_Floor", c, 0.035, 0.115, 1.84, d, 0.028, OAK_DK, chamfer=0.0)
        S.box("FR_TV_Console_Back", c, 0.036, 0.34, 1.80, 0.014, 0.44, DK.shade(OAK_DK, 0.75), chamfer=0.0)
        for k, u in enumerate((-0.91, -0.31, 0.31, 0.91)):
            S.box(f"FR_TV_Console_Upright_{k}", c + u, 0.035, 0.345, 0.028, d, 0.45, OAK_DK, chamfer=0.0)
        B = DK.Face(sx, FR_Y + 0.1 + 0.035 + d - 0.012, '+Y')
        for s in (-1, 1):
            B.door(f"FR_TV_Console_Door_{s:+d}", s * 0.61, 0.348, 0.57, 0.435, OAK_DK, rail=0.06)
            DK.knob(B, f"FR_TV_Console_Knob_{s:+d}", s * 0.61 - s * 0.235, 0.022, 0.36, DK.BRASS)
        S.box("FR_TV_Console_Shelf", c, 0.052, 0.350, 0.59, d - 0.04, 0.020, OAK_DK, chamfer=0.0)
        for e in (-1, 1):
            for f in (0.09, d - 0.03):
                make_lathe(f"FR_TV_Console_Foot_{e:+d}_{int(f * 100)}", S.p(c + e * 0.84, f, 0.0), [(0.0, 0.0), (0.022, 0.0), (0.032, 0.10), (0.0, 0.10)], OAK_DK, segments=10)
        S.box("FR_TV_Box", c, 0.10, 0.392, 0.36, 0.24, 0.062, DK.BLACK, chamfer=0.005)
        S.box("FR_TV_Box_Clock", c, 0.339, 0.394, 0.07, 0.004, 0.018, (0.42, 0.60, 0.58, 1.0), chamfer=0.0)
        S.box("FR_TV_Player", c - 0.02, 0.10, 0.165, 0.42, 0.28, 0.070, DK.IRON, chamfer=0.005)
        S.box("FR_TV_Player_Slot", c - 0.06, 0.379, 0.170, 0.16, 0.004, 0.012, DK.STEEL, chamfer=0.0)
        S.box("FR_TV_Cases", c + 0.17, 0.12, 0.262, 0.14, 0.19, 0.09, (0.42, 0.30, 0.28, 1.0), chamfer=0.004)
        t = 0.602
        for s in (-1, 1):                                # the speakers: a cabinet, its cloth, two cones behind it
            u = c + s * 0.82
            S.box(f"FR_Speaker_{s:+d}", u, 0.10, t + 0.165, 0.18, 0.22, 0.33, DK.IRON, chamfer=0.006)
            for zz, r in ((t + 0.105, 0.062), (t + 0.245, 0.036)):
                q = S.p(u, 0.320, zz)
                S.ring(f"FR_Speaker_{s:+d}_Cone_{int(r * 1000)}", u, zz, 2 * r, 2 * r, [(0.0, 0.320), (0.004, 0.330), (0.014, 0.330), (0.020, 0.321)], DK.STEEL_DK, cap=True)
        S.box("FR_Sound_Bar", c, 0.18, t + 0.034, 0.86, 0.085, 0.066, DK.BLACK, chamfer=0.012)
        S.box("FR_Sound_Bar_Cloth", c, 0.262, t + 0.034, 0.78, 0.008, 0.046, DK.IRON, chamfer=0.0)
        DK.pot("FR_Console_Pot", *S.p(c - 0.58, 0.26, t), 0.060, 0.10, DK.CLAY)
        DK.plant("FR_Console_Pot_Leaves", *S.p(c - 0.58, 0.26, t + 0.085), h=0.15, r=0.10, n=22, leaf_l=0.07, leaf_w=0.036, seed=41, trail=0.10)
        DK.standing_photo("FR_Console_Photo", *S.p(c + 0.58, 0.24, t), 0.17, 0.21, math.pi - 0.12, DK.BRASS, art=1)
    with DK.bag("FR_TV"):
        S.box("FR_TV_Bracket", c, 0.0, 1.30, 0.40, 0.050, 0.30, DK.IRON, chamfer=0.004)
        S.box("FR_TV_Shell", c, 0.045, 1.28, 1.10, 0.030, 0.62, DK.IRON, chamfer=0.012)
        S.ring("FR_TV", c, 1.30, 1.42, 0.82, [(0.0, 0.070), (0.0, 0.092), (0.006, 0.098), (0.022, 0.098), (0.026, 0.090), (0.026, 0.070)], DK.BLACK)
        S.box("FR_TV_Badge", c, 0.097, 0.905, 0.06, 0.004, 0.008, DK.STEEL, chamfer=0.0)
        S.box("FR_TV_Panel", c, 0.070, 1.30, 1.40, 0.016, 0.80, DK.BLACK, chamfer=0.0)
        for k, (u, w) in enumerate(((-0.10, 0.02), (0.02, -0.03), (0.13, 0.03))):
            S.tube(f"FR_TV_Cable_{k}", [(c + u, 0.060, 0.99), (c + u + w * 0.4, 0.052, 0.86), (c + u + w, 0.046, 0.72), (c + u + w * 1.4, 0.050, 0.60)], 0.0085, DK.IRON, segments=6)
    make_box("FR_TV_Screen", (sx, FR_Y + 0.1 + 0.088, 1.30), (1.366, 0.004, 0.766), (0.16, 0.20, 0.26, 1.0), chamfer=0.0)
    # the armchair, turned a little to the set, its little table and lamp
    leather = (0.56, 0.42, 0.32, 1.0)
    with DK.bag("FR_Armchair"):
        P = _turn(3.30, -2.70, math.pi / 2.0 + 0.16)     # it looks along +v
        yaw = math.pi / 2.0 + 0.16
        make_chamfer_box("FR_Armchair_Base", P(0.0, 0.0, 0.215), (0.80, 0.80, 0.20), leather, chamfer=0.03, yaw=yaw)
        DK.soft("FR_Armchair_Seat", P(0.0, 0.06, 0.385), (0.56, 0.68, 0.19), DK.shade(leather, 1.08), yaw=yaw, round=0.24, puff=0.18, rings=10, segments=28)
        back = []
        for e in (-1, 1):
            back.append([P(e * 0.40, v, z) for v, z in ((-0.22, 0.14), (-0.20, 0.44), (-0.26, 0.80), (-0.31, 0.95), (-0.38, 0.985), (-0.445, 0.955), (-0.46, 0.86), (-0.42, 0.44), (-0.41, 0.14))])
        DK.loft("FR_Armchair_Back", back, leather)
        DK.soft("FR_Armchair_Back_Cushion", P(0.0, -0.185, 0.665), (0.54, 0.17, 0.50), DK.shade(leather, 1.08), yaw=yaw, round=0.36, rings=10, segments=24)
        for e in (-1, 1):
            pts = ((-0.075, 0.12), (0.075, 0.12), (0.075, 0.46), (0.105, 0.52), (0.105, 0.585), (0.070, 0.630), (0.0, 0.640), (-0.065, 0.620), (-0.085, 0.560), (-0.075, 0.48))
            DK.loft(f"FR_Armchair_Arm_{e:+d}", [[P(e * (0.355 + a * k), v, 0.38 + (z - 0.38) * k) for a, z in pts] for v, k in ((0.415, 0.93), (0.405, 1.0), (-0.36, 1.0), (-0.37, 0.93))], leather)
            for f in (-1, 1):
                make_lathe(f"FR_Armchair_Foot_{e:+d}_{f:+d}", P(e * 0.34, f * 0.33, 0.0), [(0.0, 0.0), (0.020, 0.0), (0.032, 0.12), (0.0, 0.12)], OAK_DK, segments=10)
        DK.soft("FR_Armchair_Pillow", P(0.05, 0.00, 0.600), (0.40, 0.14, 0.26), (0.40, 0.50, 0.52, 1.0), yaw=yaw + 0.1, round=0.5)
    with DK.bag("FR_Side_Table"):
        x, y = 3.98, -1.86
        make_lathe("FR_Side_Table", (x, y, 0.0), [(0.0, 0.0), (0.15, 0.0), (0.155, 0.018), (0.040, 0.050), (0.024, 0.12), (0.034, 0.30), (0.024, 0.50), (0.060, 0.545), (0.245, 0.550), (0.255, 0.562), (0.255, 0.575), (0.245, 0.582), (0.0, 0.582)], OAK_DK, segments=26)
        DK.table_lamp("FR_Side_Lamp", x + 0.05, y + 0.04, 0.582, h=0.52, r=0.165, col=(0.74, 0.70, 0.60, 1.0))
        DK.book("FR_Side_Book", x - 0.10, y - 0.09, 0.582, 0.20, 0.145, 0.030, (0.36, 0.44, 0.54, 1.0), yaw=0.5)
        make_tube("FR_Side_Glasses", [(x - 0.15, y - 0.12, 0.617), (x - 0.115, y - 0.095, 0.617), (x - 0.085, y - 0.075, 0.617), (x - 0.050, y - 0.050, 0.617)], 0.006, DK.IRON, segments=5)
    with DK.bag("FR_Floor_Lamp"):
        x, y = 2.70, -0.70
        make_lathe("FR_Floor_Lamp", (x, y, 0.0), [(0.0, 0.0), (0.145, 0.0), (0.145, 0.014), (0.120, 0.026), (0.030, 0.040), (0.016, 0.070), (0.013, 0.60), (0.020, 0.62), (0.020, 0.66), (0.013, 0.68), (0.013, 1.42), (0.022, 1.44), (0.022, 1.48), (0.0, 1.48)], DK.BRASS, segments=16)
        DK.lampshade("FR_Floor_Lamp_Shade", x, y, 1.45, 0.215, 0.145, 0.27, (0.95, 0.90, 0.76, 1.0))
        make_tube("FR_Floor_Lamp_Chain", [(x + 0.03, y - 0.03, 1.52), (x + 0.04, y - 0.05, 1.36)], 0.005, DK.BRASS, segments=5)
    # the wall of books on the east side (the kit's case, filled), a picture and a plant either side of it
    DI.make_real_bookcase("FR_Bookshelf", XE - 0.047, -3.40, '-X', w=1.10, h=1.92, d=0.34, shelves=5, col=OAK, seed=5, fill=('boxes', 'books', 'mixed', 'books', 'things'))
    with DK.bag("FR_East_Things"):
        DK.wall_picture(E, "FR_Picture_E", -1.72, 1.62, 0.86, 0.60, DK.OAK_DK, art=0, bar=0.055, mat=0.06)
        DK.wall_picture(E, "FR_Picture_E2", -0.62, 1.78, 0.30, 0.38, DK.BRASS, art=3, bar=0.028)
        DK.wall_picture(E, "FR_Picture_E3", -0.62, 1.30, 0.30, 0.24, DK.BRASS, art=1, bar=0.028)
        DK.pot("FR_Plant_Pot", 3.98, -4.46, 0.0, 0.19, 0.34, (0.78, 0.76, 0.70, 1.0))
        DK.ficus("FR_Plant", 3.94, -4.42, 0.30, 1.25, 0.32, n=40, leaf_l=0.26, leaf_w=0.13, seed=51)
        make_box("FR_Stool_Seat", (3.96, -0.62, 0.40), (0.46, 0.46, 0.10), (0.70, 0.58, 0.44, 1.0), chamfer=0.030)
        for i in (-1, 1):
            for j in (-1, 1):
                make_taper_cyl(f"FR_Stool_Leg_{i:+d}_{j:+d}", (3.96 + i * 0.18, -0.62 + j * 0.18, 0.18), 0.015, 0.024, 0.36, OAK_DK, segments=9)
        DK.soft("FR_Stool_Blanket", (3.96, -0.62, 0.495), (0.38, 0.34, 0.095), (0.80, 0.74, 0.62, 1.0), yaw=0.1, round=0.35)
    # the west side: a long low cupboard with the lamp and the photographs, the big picture over it
    with DK.bag("FR_West_Cupboard"):
        c, w, d, h = -2.70, 1.70, 0.42, 0.78
        W.box("FR_West_Cupboard", c, 0.028, 0.43, w - 0.05, d - 0.05, 0.66, (0.44, 0.50, 0.48, 1.0), chamfer=0.0)
        W.box("FR_West_Cupboard_Top", c, 0.022, h - 0.004, w, d, 0.032, OAK, chamfer=0.008)
        B = DK.Face(XW + d - 0.022, 0.0, '+X')
        for k in range(4):
            u = c - w / 2.0 + 0.225 + k * 0.417
            B.door(f"FR_West_Cupboard_Door_{k}", u, 0.35, 0.405, 0.48, (0.44, 0.50, 0.48, 1.0), rail=0.06)
            DK.knob(B, f"FR_West_Cupboard_Knob_{k}", u + (0.165 if k % 2 == 0 else -0.165), 0.022, 0.42, DK.BRASS)
            B.door(f"FR_West_Cupboard_Drawer_{k}", u, 0.675, 0.405, 0.135, (0.44, 0.50, 0.48, 1.0), rail=0.030)
            DK.knob(B, f"FR_West_Cupboard_DKnob_{k}", u, 0.022, 0.675, DK.BRASS)
        for a in (-1, 1):
            for b in (0.09, d - 0.07):
                make_lathe(f"FR_West_Cupboard_Foot_{a:+d}_{int(b * 100)}", W.p(c + a * (w / 2 - 0.09), b, 0.0), [(0.0, 0.0), (0.020, 0.0), (0.032, 0.10), (0.0, 0.10)], OAK_DK, segments=10)
        t = h + 0.012
        DK.table_lamp("FR_West_Lamp", *W.p(c + 0.62, 0.21, t), h=0.56, r=0.175, col=(0.40, 0.50, 0.52, 1.0))
        for k, (u, d2, ww, hh, yw, a) in enumerate(((c - 0.62, 0.17, 0.22, 0.28, 0.10, 1), (c - 0.36, 0.23, 0.17, 0.22, -0.08, 2), (c - 0.14, 0.17, 0.26, 0.20, 0.0, 0))):
            DK.standing_photo(f"FR_West_Photo_{k}", *W.p(u, d2, t), ww, hh, math.pi / 2.0 + yw, (DK.BRASS, DK.OAK_DK, DK.STEEL)[k], art=a)
        make_lathe("FR_West_Vase", W.p(c + 0.20, 0.20, t), [(0.0, 0.0), (0.050, 0.0), (0.085, 0.080), (0.070, 0.180), (0.036, 0.240), (0.046, 0.275), (0.040, 0.275), (0.028, 0.240), (0.0, 0.225)], DK.CREAM, segments=20)
        p = W.p(c + 0.20, 0.20, t + 0.27)
        for k in range(9):
            a = k * 2.4
            q = (p[0] + 0.13 * math.cos(a) * (0.5 + 0.06 * k), p[1] + 0.13 * math.sin(a) * (0.5 + 0.06 * k), p[2] + 0.36 - 0.022 * k)
            make_tube(f"FR_West_Stem_{k}", [p, ((p[0] + q[0]) / 2 - 0.01, (p[1] + q[1]) / 2, p[2] + 0.22), q], 0.0055, (0.52, 0.44, 0.30, 1.0), segments=5)
            DK.soft(f"FR_West_Head_{k}", q, (0.045, 0.045, 0.070), (0.82, 0.72, 0.52, 1.0), round=0.9, rings=6, segments=9)
        DK.wall_picture(W, "FR_West_Picture", c, 1.62, 1.10, 0.72, DK.OAK_DK, art=2, bar=0.060, mat=0.07)
        DK.wall_picture(W, "FR_West_Picture_1", -4.18, 1.70, 0.36, 0.46, DK.BRASS, art=1, bar=0.030)
        DK.wall_picture(W, "FR_West_Picture_2", -1.24, 1.74, 0.34, 0.26, DK.BRASS, art=0, bar=0.028)
        DK.wall_picture(W, "FR_West_Picture_3", -1.24, 1.36, 0.34, 0.26, DK.BRASS, art=3, bar=0.028)
    with DK.bag("FR_West_Things"):
        DK.pot("FR_West_Pot", -4.02, -0.62, 0.0, 0.17, 0.32, (0.50, 0.58, 0.60, 1.0))
        DK.ficus("FR_West_Leaves", -3.98, -0.66, 0.28, 1.05, 0.30, n=36, leaf_l=0.25, leaf_w=0.12, seed=57, col=DK.LEAF_LT)
        DK.basket("FR_West_Basket", -4.10, -1.36, 0.0, 0.42, 0.42, 0.34)
        for k in range(3):
            make_tube(f"FR_West_Blanket_{k}", [(-4.28 + 0.12 * k + 0.05, -1.50, 0.33 + 0.02 * (k % 2)), (-4.28 + 0.12 * k + 0.05, -1.22, 0.35 + 0.02 * (k % 2))], 0.065, ((0.66, 0.40, 0.32, 1.0), (0.82, 0.76, 0.64, 1.0), (0.44, 0.52, 0.54, 1.0))[k], segments=12)
        # the piers of the opening, on this side
        DK.wall_picture(FN, "FR_Pier_Picture_0", -3.30, 1.60, 0.56, 0.72, DK.OAK_DK, art=0, bar=0.045, mat=0.05)
        DK.wall_picture(FN, "FR_Pier_Picture_1", 3.86, 1.62, 0.40, 0.50, DK.OAK_DK, art=1, bar=0.035)
    # the backyard window: two sashes, its curtains on a pole, a bench with cushions under it
    with DK.bag("FR_Window"):
        DK.sash_window(S, "FR_Window", -2.40, 1.55, 1.80, 1.30, units=2, blind=0.16, stool=0.06)
    with DK.bag("FR_Window_Curtains"):
        S.cyl("FR_Window_Curtain_Rod", -2.40, 0.15, 2.42, 0.017, 2.90, OAK_DK, along='u', segments=10)
        for e in (-1, 1):
            DK.soft(f"FR_Window_Curtain_Rod_End_{e:+d}", S.p(-2.40 + e * 1.47, 0.15, 2.42), (0.065, 0.065, 0.065), OAK_DK, round=0.9, rings=6, segments=10)
            S.tube(f"FR_Window_Curtain_Rod_Bracket_{e:+d}", [(-2.40 + e * 1.36, 0.0, 2.39), (-2.40 + e * 1.36, 0.08, 2.385), (-2.40 + e * 1.36, 0.15, 2.415)], 0.011, OAK_DK, segments=6)
            DK.curtain(S, f"FR_Window_Curtain_{e:+d}", -2.40 + e * 1.17, 0.40, 2.40, 0.03, 0.15, (0.70, 0.62, 0.50, 1.0), waves=5, amp=0.036, thick=0.014)
            for k in range(6):
                a = [(-2.40 + e * 1.17 - 0.17 + k * 0.068, 0.15 + 0.024 * math.sin(q * math.pi / 5), 2.42 + 0.024 * math.cos(q * math.pi / 5)) for q in range(11)]
                S.tube(f"FR_Window_Curtain_Ring_{e:+d}_{k}", a, 0.0045, DK.BRASS, segments=5)
    with DK.bag("FR_Window_Bench"):
        S.box("FR_Window_Bench", -2.40, 0.025, 0.215, 1.78, 0.40, 0.43, TRIM, chamfer=0.0)
        S.box("FR_Window_Bench_Top", -2.40, 0.025, 0.442, 1.84, 0.43, 0.026, TRIM, chamfer=0.007)
        B = DK.Face(0.0, FR_Y + 0.1 + 0.425, '+Y')
        for k in range(3):
            B.door(f"FR_Window_Bench_Door_{k}", -2.40 + (k - 1) * 0.585, 0.235, 0.57, 0.36, TRIM, rail=0.055)
            DK.knob(B, f"FR_Window_Bench_Knob_{k}", -2.40 + (k - 1) * 0.585, 0.022, 0.375, DK.BRASS)
        DK.soft("FR_Window_Bench_Cushion", S.p(-2.40, 0.24, 0.500), (1.76, 0.41, 0.085), (0.52, 0.58, 0.56, 1.0), round=0.16, puff=0.08, rings=10, segments=32)
        for k, (u, w, c2) in enumerate(((-3.10, 0.40, (0.72, 0.42, 0.32, 1.0)), (-1.70, 0.38, (0.82, 0.78, 0.68, 1.0)))):
            DK.soft(f"FR_Window_Bench_Pillow_{k}", S.p(u, 0.115, 0.700), (w, 0.15, 0.34), c2, yaw=0.10 * (1 - 2 * k), round=0.5, rings=10, segments=22)
    for k in range(4):                                   # Sam at one, six, ten and fourteen: the frames their pictures hang in
        with DK.bag(f"FR_Photo_{k}_Frame"):
            S.frame(f"FR_Photo_{k}_Frame", -0.40 + k * 0.48, 2.05, 0.28, 0.20, OAK_DK, bar=0.032, depth=0.036, lip=0.022)
            S.box(f"FR_Photo_{k}_Frame_Back", -0.40 + k * 0.48, 0.001, 2.05, 0.31, 0.020, 0.23, OAK_DK, chamfer=0.0)
        make_box(f"FR_Photo_{k}", (-0.40 + k * 0.48, FR_Y + 0.126, 2.05), (0.28, 0.004, 0.20),
                 ((0.58, 0.52, 0.44, 1.0), (0.44, 0.56, 0.66, 1.0), (0.66, 0.60, 0.50, 1.0), (0.52, 0.62, 0.48, 1.0))[k])


# ── the ceiling: pendants over the table and the island, cans, the fan ──
def build_ceiling():
    def shade_(nm, x, y, z, prof, col, t=0.006):
        """a metal shade as it is: an outside and an inside"""
        inn = [(max(0.0, r - t), h - (0.0 if k == 0 else t)) for k, (r, h) in enumerate(prof)]
        make_lathe(nm, (x, y, z), prof + list(reversed(inn)) + [prof[0]], col, segments=28)
    for nm, x, y, zt, col, r in (("Table_Pendant", TX, TY, 1.82, (0.20, 0.30, 0.26, 1.0), 0.26), ("Island_Pendant_0", IX - 0.70, IY, 1.92, (0.92, 0.90, 0.84, 1.0), 0.15), ("Island_Pendant_1", IX + 0.70, IY, 1.92, (0.92, 0.90, 0.84, 1.0), 0.15)):
        with DK.bag(nm):
            make_cyl(nm + "_Cord", (x, y, (CEIL + zt) / 2.0), 0.0095, CEIL - zt, (0.14, 0.14, 0.15, 1.0), segments=7)
            make_lathe(nm + "_Canopy", (x, y, CEIL - 0.045), [(0.0, 0.0), (0.020, 0.0), (0.052, 0.020), (0.062, 0.045), (0.0, 0.045)], DK.BRASS, segments=18)
            if r > 0.2:
                shade_(nm + "_Shade", x, y, 1.52, [(0.262, 0.0), (0.258, 0.022), (0.225, 0.090), (0.150, 0.205), (0.085, 0.262), (0.040, 0.285)], col)
                make_lathe(nm + "_Cap", (x, y, 1.795), [(0.0, 0.0), (0.042, 0.0), (0.036, 0.030), (0.016, 0.050), (0.0, 0.050)], DK.BRASS, segments=14)
                make_lathe(nm + "_Rim", (x, y, 1.516), [(0.255, 0.0), (0.266, 0.002), (0.266, 0.014), (0.255, 0.016), (0.255, 0.0)], DK.BRASS, segments=28)
                DK.soft(nm + "_Bulb", (x, y, 1.60), (0.085, 0.085, 0.10), (1.0, 0.94, 0.78, 1.0), round=0.95, rings=8, segments=14)
                make_cyl(nm + "_Socket", (x, y, 1.70), 0.024, 0.12, DK.IRON, segments=10)
            else:
                shade_(nm + "_Shade", x, y, 1.70, [(0.148, 0.0), (0.152, 0.030), (0.140, 0.095), (0.095, 0.165), (0.045, 0.200)], col)
                make_lathe(nm + "_Cap", (x, y, 1.890), [(0.0, 0.0), (0.048, 0.0), (0.036, 0.022), (0.014, 0.036), (0.0, 0.036)], DK.BRASS, segments=14)
                DK.soft(nm + "_Bulb", (x, y, 1.755), (0.070, 0.070, 0.085), (1.0, 0.94, 0.78, 1.0), round=0.95, rings=8, segments=12)
                make_cyl(nm + "_Socket", (x, y, 1.835), 0.020, 0.10, DK.IRON, segments=10)
    with DK.bag("Recessed_Can"):
        for k, (cx, cy) in enumerate(((-3.0, 2.0), (0.4, 2.0), (-1.0, 6.0), (2.7, 5.8), (-2.9, -2.6), (-5.52, 5.0), (3.65, -2.6), (3.4, 2.0), (-3.1, 5.9), (-5.52, 1.4), (-0.6, -4.4), (-0.6, -0.72))):
            make_lathe(f"Recessed_Can_{k}", (cx, cy, CEIL), [(0.0, -0.012), (0.066, -0.012), (0.070, -0.026), (0.092, -0.026), (0.104, -0.010), (0.104, 0.001), (0.0, 0.001)], (0.96, 0.95, 0.90, 1.0), segments=20)
    DI.make_smoke_detector("Smoke_Detector", 0.0, 3.0, CEIL)
    DI.make_smoke_detector("Smoke_Detector_Hall", -5.20, 0.45, CEIL)
    DI.make_floor_register("HVAC_Register", -2.0, 3.28, 'X', w=0.46, d=0.26, z0=CEIL, col=DK.WHITE, wall='ceiling')
    DI.make_floor_register("HVAC_Register_FR", 1.9, -4.35, 'X', w=0.46, d=0.22, z0=CEIL, col=DK.WHITE, wall='ceiling')
    DI.make_floor_register("HVAC_Register_FR2", -3.1, -0.72, 'X', w=0.46, d=0.22, z0=CEIL, col=DK.WHITE, wall='ceiling')
    DI.make_floor_register("HVAC_Register_N", 1.2, 4.55, 'Y', w=0.46, d=0.26, z0=CEIL, col=DK.WHITE, wall='ceiling')
    DI.make_ceiling_fan("FR_Fan", 0.60, -2.60, CEIL, r=0.68, drop=0.24)


# ── the east window, the sideboard, the clock ─────────────────────
def build_east_window():
    F = faces()
    E, N = F["E"], hung_on()["N"]
    u0, z0, w, h = WIN_E
    with DK.bag("East_Window"):
        DK.sash_window(E, "East_Window", u0, z0, w, h, units=2, stool=0.10)
    # "watching him through the sheer curtain": one sheer drawn across the window's south half, its mate gathered north
    top = z0 + h / 2.0 + 0.215
    with DK.bag("East_Window_Sheer_Rod"):
        E.cyl("East_Window_Sheer_Rod", u0, 0.115, top, 0.013, w + 0.62, KK.NICKEL, along='u', segments=9)
        for e in (-1, 1):
            DK.soft(f"East_Window_Sheer_Rod_End_{e:+d}", E.p(u0 + e * (w / 2.0 + 0.33), 0.115, top), (0.05, 0.05, 0.05), KK.NICKEL, round=0.9, rings=6, segments=10)
            E.tube(f"East_Window_Sheer_Rod_Bracket_{e:+d}", [(u0 + e * (w / 2.0 + 0.25), 0.0, top - 0.02), (u0 + e * (w / 2.0 + 0.25), 0.07, top - 0.022), (u0 + e * (w / 2.0 + 0.25), 0.115, top - 0.004)], 0.009, KK.NICKEL, segments=6)
    with DK.bag("East_Window_Sheer_Drawn"):
        DK.curtain(E, "East_Window_Sheer_Drawn", u0 - w / 4.0 - 0.10, w / 2.0 + 0.18, top + 0.012, 0.93, 0.118, (0.94, 0.92, 0.88, 0.35), waves=7, amp=0.020, thick=0.006)
    with DK.bag("East_Window_Sheer_Gathered"):
        DK.curtain(E, "East_Window_Sheer_Gathered", u0 + w / 2.0 + 0.14, 0.24, top + 0.012, 0.93, 0.118, (0.92, 0.90, 0.86, 1.0), waves=5, amp=0.030, thick=0.010)
    with DK.bag("East_Plant"):                           # the corner past the window: a rubber plant on a stand
        x, y = 4.10, 4.52
        make_lathe("East_Plant_Stand", (x, y, 0.0), [(0.0, 0.0), (0.13, 0.0), (0.135, 0.02), (0.045, 0.045), (0.028, 0.12), (0.036, 0.24), (0.028, 0.34), (0.13, 0.375), (0.14, 0.40), (0.0, 0.40)], DK.OAK_DK, segments=18)
        DK.pot("East_Plant_Pot", x, y, 0.40, 0.130, 0.22, (0.78, 0.76, 0.70, 1.0))
        DK.ficus("East_Plant_Leaves", x - 0.02, y, 0.58, 0.72, 0.22, n=30, leaf_l=0.19, leaf_w=0.095, seed=61)
    # the sideboard under the nook's television
    x0, x1, d = 2.55, 4.05, 0.46
    c = 3.30
    with DK.bag("Nook_Sideboard"):
        N.box("Nook_Sideboard", c, 0.026, 0.475, 1.44, d - 0.05, 0.74, OAK, chamfer=0.0)
        N.box("Nook_Sideboard_Plinth", c, 0.040, 0.05, 1.38, d - 0.10, 0.10, OAK_DK, chamfer=0.0)
        N.box("Nook_Sideboard_Top", c, 0.022, 0.8725, 1.54, d + 0.018, 0.035, OAK_DK, chamfer=0.009)
        B = DK.Face(0.0, YN - 0.013 - (d - 0.024), '-Y')
        for k in range(3):
            u = c + (k - 1) * 0.478
            B.door(f"Nook_Sideboard_Drawer_{k}", u, 0.755, 0.466, 0.155, OAK, rail=0.030)
            for s in (-1, 1):
                DK.knob(B, f"Nook_Sideboard_Pull_{k}_{s}", u + s * 0.11, 0.022, 0.755, DK.BRASS, r=0.014)
            B.door(f"Nook_Sideboard_Door_{k}", u, 0.395, 0.466, 0.545, OAK, rail=0.070)
            DK.knob(B, f"Nook_Sideboard_Knob_{k}", u + (0.19 if k < 2 else -0.19), 0.022, 0.46, DK.BRASS)
    t = 0.890
    with DK.bag("Nook_Toaster"):                         # "The kitchen clock, on the wall above the toaster, ticks" (ch22)
        x, y = 2.69, YN - 0.27
        DK.loft("Nook_Toaster", [rrect(x, y, 0.27, 0.155, 0.045, t + 0.016), rrect(x, y, 0.285, 0.17, 0.05, t + 0.040), rrect(x, y, 0.285, 0.17, 0.05, t + 0.160), rrect(x, y, 0.262, 0.148, 0.045, t + 0.185)], DK.STEEL)
        DK.loft("Nook_Toaster_Foot", [rrect(x, y, 0.25, 0.135, 0.04, t + 0.001), rrect(x, y, 0.25, 0.135, 0.04, t + 0.020)], DK.BLACK)
        for k in range(2):
            make_box(f"Nook_Toaster_Slot_{k}", (x, y - 0.030 + k * 0.060, t + 0.186), (0.195, 0.024, 0.006), DK.BLACK, chamfer=0.0)
        make_box("Nook_Toaster_Lever", (x - 0.150, y, t + 0.120), (0.022, 0.045, 0.020), DK.BLACK, chamfer=0.005)
        make_box("Nook_Toaster_Lever_Slot", (x - 0.1428, y, t + 0.095), (0.004, 0.012, 0.09), DK.BLACK, chamfer=0.0)
        make_cyl("Nook_Toaster_Dial", (x - 0.147, y, t + 0.040), 0.015, 0.014, DK.BLACK, axis='X', segments=12)
        make_tube("Nook_Toaster_Cord", [(x + 0.10, y + 0.08, t + 0.03), (x + 0.16, y + 0.16, t + 0.010), (x + 0.10, YN - 0.035, t + 0.012), (x + 0.04, YN - 0.020, t + 0.10), (x + 0.04, YN - 0.012, t + 0.22)], 0.006, DK.BLACK, segments=6)
        N.ring("Nook_Toaster_Outlet", x + 0.04, t + 0.24, 0.078, 0.120, [(0.0, 0.0), (0.0, 0.010), (0.006, 0.016)], DK.WHITE, cap=True)
    with DK.bag("Nook_Sideboard_Things"):
        x, y = 3.23, YN - 0.25
        DK.basket("Nook_Sideboard_Mail_Basket", x, y, t, 0.32, 0.23, 0.115)
        for k in range(6):
            make_rot_box(f"Nook_Mail_{k}", (x - 0.105 + k * 0.038, y, t + 0.115), (0.006, 0.185, 0.145), (PAPER, (0.86, 0.88, 0.93, 1.0), (0.95, 0.90, 0.76, 1.0))[k % 3], pitch=0.20 + 0.05 * (k % 2))
        DK.table_lamp("Nook_Lamp", 3.92, YN - 0.24, t, h=0.50, r=0.145, col=(0.34, 0.44, 0.50, 1.0))
        DK.soft("Nook_Placemats", (2.94, YN - 0.30, t + 0.020), (0.20, 0.26, 0.036), (0.66, 0.62, 0.52, 1.0), round=0.22)
    for k, (px, py, w2, h2, yw, a) in enumerate(((3.48, YN - 0.13, 0.19, 0.25, 0.08, 1), (3.62, YN - 0.25, 0.15, 0.19, -0.16, 2), (3.75, YN - 0.12, 0.19, 0.24, -0.05, 0))):
        with DK.bag(f"Nook_Sideboard_Photo_{k}"):
            DK.standing_photo(f"Nook_Sideboard_Photo_{k}", px, py, t, w2, h2, yw, (OAK_DK, DK.BRASS, DK.STEEL)[k], art=a)
    with DK.bag("Nook_TV"):                              # "The local news, above the breakfast nook" (ch2)
        N.box("Nook_TV_Arm", 3.30, 0.0, 1.90, 0.18, 0.035, 0.20, DK.IRON, chamfer=0.004)
        N.box("Nook_TV_Shell", 3.30, 0.022, 1.89, 0.62, 0.020, 0.34, DK.IRON, chamfer=0.006)
        N.ring("Nook_TV", 3.30, 1.90, 0.80, 0.46, [(0.0, 0.034), (0.0, 0.050), (0.005, 0.056), (0.020, 0.056), (0.024, 0.050), (0.024, 0.034)], DK.BLACK)
        N.box("Nook_TV_Panel", 3.30, 0.034, 1.90, 0.78, 0.010, 0.44, DK.BLACK, chamfer=0.0)
        N.tube("Nook_TV_Cord", [(3.36, 0.030, 1.72), (3.37, 0.018, 1.55), (3.36, 0.014, 1.30), (3.38, 0.014, 1.06), (3.38, 0.020, 0.92)], 0.0075, DK.IRON, segments=6)
    make_box("Nook_TV_Screen", (3.30, YN - 0.060, 1.90), (0.754, 0.006, 0.414), (0.30, 0.36, 0.42, 1.0), chamfer=0.0)
    with DK.bag("Nook_Bin"):                             # between the counter's end and the sideboard: a crock of long loaves' paper, the step stool folded
        x, y = 2.24, YN - 0.12
        for s in (-1, 1):
            for v, l in ((0.0, 0.74), (-0.055, 0.62)):
                make_tube(f"Step_Stool_Rail_{s:+d}_{int(-v * 1000)}", [(x + s * 0.17, y + v - 0.10, 0.0), (x + s * 0.17, y + v + 0.055, l)], 0.014, DK.STEEL, segments=8)
        for k, z in enumerate((0.24, 0.46)):
            make_rot_box(f"Step_Stool_Tread_{k}", (x, y - 0.082 + z * 0.15, z), (0.33, 0.030, 0.20), DK.IRON, roll=-0.20)
        make_tube("Step_Stool_Top", [(x - 0.17, y + 0.055, 0.74), (x - 0.155, y + 0.058, 0.775), (x + 0.155, y + 0.058, 0.775), (x + 0.17, y + 0.055, 0.74)], 0.014, DK.STEEL, segments=8)
    DI.make_floor_register("Vent_Register", 4.16, 2.30, 'Y', w=0.36, d=0.14, col=(0.62, 0.52, 0.40, 1.0))


def build_clock(hour, minute):
    """the kitchen's clock: a round dial in a deep rim, hours as bars, hands thick enough to read from the family room"""
    N = DK.Face(2.55, YN - 0.013, '-Y')
    z = 1.95
    blk = DK.BLACK

    def disc(nm, r, prof, col, seg=36):
        DK.loft(nm, [[N.p(rr * math.cos(2 * math.pi * k / seg), d, z + rr * math.sin(2 * math.pi * k / seg)) for k in range(seg)] for rr, d in prof], col)
    with DK.bag("Clock"):
        disc("Clock_Face", 0.18, [(0.182, 0.002), (0.182, 0.020), (0.001, 0.020)], (0.95, 0.93, 0.87, 1.0))
        pr = [(0.178, 0.0), (0.216, 0.0), (0.220, 0.012), (0.214, 0.036), (0.200, 0.046), (0.186, 0.040), (0.178, 0.020)]
        V, seg = [], 40
        for r, d in pr:
            V += [N.p(r * math.cos(2 * math.pi * k / seg), d, z + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
        m = len(pr)
        DK.mesh("Clock_Rim", V, [[a * seg + k, a * seg + (k + 1) % seg, ((a + 1) % m) * seg + (k + 1) % seg, ((a + 1) % m) * seg + k] for a in range(m) for k in range(seg)], (0.18, 0.16, 0.14, 1.0))

        def bar(nm, th, r0, r1, w0, w1, d0, d1, col=blk):  # th: clockwise from twelve, as someone in the room sees it
            sn, cs = math.sin(th), math.cos(th)
            V = []
            for d in (d0, d1):
                for r, ww in ((r0, -w0), (r1, -w1), (r1, w1), (r0, w0)):
                    V.append(N.p(r * sn + ww / 2.0 * cs, d, z + r * cs - ww / 2.0 * sn))
            DK.mesh(nm, V, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], col)
        for k in range(12):
            q = k % 3 == 0
            bar(f"Clock_Tick_{k}", k * math.pi / 6.0, 0.125 if q else 0.142, 0.165, 0.018 if q else 0.010, 0.018 if q else 0.010, 0.019, 0.025)
        bar("Clock_HourHand", ((hour % 12) + minute / 60.0) * math.pi / 6.0, -0.026, 0.095, 0.022, 0.014, 0.027, 0.034)
        bar("Clock_MinuteHand", minute * math.pi / 30.0, -0.032, 0.146, 0.016, 0.009, 0.036, 0.043)
        N.cyl("Clock_Hub", 0.0, 0.036, z, 0.013, 0.026, DK.BRASS, segments=12)


def build_mudroom():
    """THE MUDROOM (2026-11-10). "He goes to the mudroom ... In the mudroom, the sounds of him putting the uniform
    back on. Then the garage door, humming up, and down" (ch4); "He goes out through the garage" (ch3). A tiled room
    2.2 x 2.7: the bench under its hooks, his uniform shirt and duty belt, his boots, the shelf, the broom; and in
    its far wall the door to the garage, standing open on his car."""
    F = DK.Face(0.0, YN, '-Y')                            # its north wall, its south wall, its east wall
    S = DK.Face(0.0, MUD_Y0 + 0.1, '+Y')
    EE = DK.Face(MUD_X1 - 0.1, 0.0, '-X')
    WW = DK.Face(X1 + 0.1, 0.0, '+X')
    cx = (X1 + 0.1 + MUD_X1 - 0.1) / 2.0                # 5.65
    cy = (MUD_Y0 + 0.1 + YN) / 2.0                      # 5.60
    with DK.bag("Mud_Floor"):
        make_box("Mud_Floor", (cx, cy, -0.012), (MUD_X1 - X1, YN - MUD_Y0 + 0.1, 0.02), (0.38, 0.38, 0.37, 1.0), chamfer=0.0)
        for i in range(5):
            for j in range(6):
                a, b = 4.60 + i * 0.44, 4.30 + j * 0.44
                make_chamfer_box(f"Mud_Floor_Tile_{i}_{j}", ((a + min(a + 0.44, 6.70)) / 2.0, (b + min(b + 0.44, 6.90)) / 2.0, 0.001), (min(0.44, 6.70 - a) - 0.012, min(0.44, 6.90 - b) - 0.012, 0.010), DK.shade((0.52, 0.52, 0.50, 1.0), 0.95 + 0.03 * ((i * 2 + j) % 4)), chamfer=0.003)
    make_wall("Mud_Wall_S", (cx, MUD_Y0, 0), length=MUD_X1 - X1 + 0.2, height=CEIL, axis='X', palette=PAL, baseboard_face_sign=+1)
    make_wall("Mud_Wall_N", (cx, Y1, 0), length=MUD_X1 - X1 + 0.2, height=CEIL, axis='X', palette=PAL, baseboard_face_sign=-1)
    make_wall_with_openings("Mud_Wall_E", (MUD_X1, (MUD_Y0 + Y1) / 2.0, 0), length=Y1 - MUD_Y0 + 0.2, height=CEIL, axis='Y', palette=PAL, baseboard_face_sign=-1, openings=[(MUD_DOOR_Y, 1.04, 0.90, 2.08)])
    make_box("Mud_Ceil", (cx, cy, CEIL + 0.04), (MUD_X1 - X1 + 0.2, Y1 - MUD_Y0 + 0.2, 0.08), (0.96, 0.95, 0.92, 1.0))
    with DK.bag("Mud_Trim"):
        for f, a, b, nm in ((F, 4.6, 6.7, "N"), (S, 4.6, 6.7, "S"), (EE, 4.3, MUD_DOOR_Y - 0.55, "E0"), (EE, MUD_DOOR_Y + 0.55, 6.9, "E1"), (WW, 4.3, MUD_DOOR_Y - 0.55, "W0"), (WW, MUD_DOOR_Y + 0.55, 6.9, "W1")):
            DK.skirting(f, "Mud_Skirting_" + nm, a, b, TRIM, h=0.13)
        for f, a, b, nm in ((F, 4.6, 6.7, "N"), (S, 4.6, 6.7, "S"), (EE, 4.3, 6.9, "E"), (WW, 4.3, 6.9, "W")):
            DK.crown(f, "Mud_Crown_" + nm, a, b, CEIL)
        DK.casing(EE, "Garage_Door_Casing", MUD_DOOR_Y, 0.90, 2.08, TRIM)
        for s in (-1, 1):
            make_box(f"Garage_Door_Jamb_{s:+d}", (MUD_X1, MUD_DOOR_Y + s * 0.440, 1.04), (0.21, 0.022, 2.08), TRIM, chamfer=0.0)
        make_box("Garage_Door_Lining", (MUD_X1, MUD_DOOR_Y, 2.069), (0.21, 0.90, 0.022), TRIM, chamfer=0.0)
        make_box("Garage_Door_Threshold", (MUD_X1, MUD_DOOR_Y, 0.010), (0.24, 0.87, 0.020), DK.STEEL, chamfer=0.0)
        DK.loft("Mud_Doormat", [rrect(6.32, MUD_DOOR_Y, 0.52, 0.80, 0.03, 0.006), rrect(6.32, MUD_DOOR_Y, 0.52, 0.80, 0.03, 0.022)], (0.34, 0.31, 0.27, 1.0))
        for k in range(9):
            make_box(f"Mud_Doormat_Rib_{k}", (6.12 + k * 0.05, MUD_DOOR_Y, 0.0235), (0.022, 0.72, 0.005), (0.26, 0.24, 0.21, 1.0), chamfer=0.0)
    with DK.bag("Garage_Door_Leaf"):                     # swung back into the garage: its hinge is on the north jamb
        DK.door_leaf("Garage_Door_Leaf", (MUD_X1 + 0.10, MUD_DOOR_Y + 0.42), 0.85, 2.04, 0.20, (0.90, 0.89, 0.85, 1.0), z0=0.022, panels=((0.08, 0.42), (0.49, 0.93)), knob_col=KK.NICKEL)
    # the bench on the N wall: a seat on two ends, a shoe shelf under it, boards to the hook rail, the shelf over it
    W2 = KK.WHITE_SHAKER
    with DK.bag("Mud_Bench"):
        F.box("Mud_Bench_Seat", 5.65, 0.0, 0.46, 1.56, 0.42, 0.040, OAK, chamfer=0.009)
        for sgn in (-1, 1):
            F.box(f"Mud_Bench_End_{sgn:+d}", 5.65 + sgn * 0.73, 0.0, 0.22, 0.040, 0.39, 0.44, W2, chamfer=0.0)
        F.box("Mud_Bench_Mid", 5.65, 0.0, 0.28, 0.030, 0.38, 0.32, W2, chamfer=0.0)
        F.box("Mud_Bench_Shelf", 5.65, 0.0, 0.12, 1.42, 0.38, 0.022, W2, chamfer=0.0)
        for k in range(12):
            F.box(f"Mud_Bench_Bead_{k}", 4.955 + k * 0.1264, 0.0, 1.03, 0.118, 0.018, 1.08, W2, chamfer=0.006)
        F.box("Mud_Hook_Rail", 5.65, 0.016, 1.62, 1.54, 0.020, 0.12, OAK_DK, chamfer=0.006)
        for k in range(5):
            u = 5.05 + k * 0.30
            F.tube(f"Mud_Hook_{k}", [(u, 0.030, 1.635), (u, 0.080, 1.622), (u, 0.098, 1.655)], 0.010, KK.NICKEL, segments=6)
            F.tube(f"Mud_Hook_Low_{k}", [(u, 0.030, 1.595), (u, 0.055, 1.580), (u, 0.066, 1.600)], 0.009, KK.NICKEL, segments=6)
        F.box("Mud_Top_Shelf", 5.65, 0.0, 1.86, 1.56, 0.30, 0.030, W2, chamfer=0.006)
        for s in (-1, 1):
            F.box(f"Mud_Top_Shelf_End_{s:+d}", 5.65 + s * 0.72, 0.0, 1.78, 0.030, 0.26, 0.15, W2, chamfer=0.004)
        DK.basket("Mud_Top_Basket", 5.22, YN - 0.155, 1.876, 0.40, 0.25, 0.21)
        DK.basket("Mud_Top_Basket_1", 5.70, YN - 0.155, 1.876, 0.40, 0.25, 0.21)
        DK.soft("Mud_Top_Helmet", (6.16, YN - 0.155, 1.965), (0.25, 0.23, 0.17), (0.60, 0.26, 0.22, 1.0), round=0.8)
        DK.soft("Mud_Bench_Cushion", (6.05, YN - 0.21, 0.505), (0.60, 0.36, 0.055), (0.50, 0.56, 0.54, 1.0), round=0.25)
    # what hangs there: the uniform shirt on its hanger, the duty belt, a rain shell
    navy = (0.12, 0.15, 0.24, 1.0)
    with DK.bag("Mud_Uniform" + _ft("mk_mike")):
        u = 5.35
        F.tube("Mud_Uniform_Hanger", [(u, 0.092, 1.665), (u + 0.010, 0.105, 1.685), (u, 0.112, 1.675), (u, 0.112, 1.625)], 0.0065, KK.NICKEL, segments=6)
        F.tube("Mud_Uniform_Hanger_Bar", [(u - 0.20, 0.112, 1.555), (u, 0.112, 1.625), (u + 0.20, 0.112, 1.555)], 0.012, OAK, segments=7)
        fd = DK.hung(F, "Mud_Uniform_Shirt", u, 1.625, 0.78, 0.46, navy, out=0.035, depth=0.155, folds=4, sleeves=0.16, collar="shirt", open_front=False, seed=8, hanger=True)
        F.box("Mud_Uniform_Badge", u - 0.105, fd - 0.012, 1.40, 0.055, 0.020, 0.070, (0.80, 0.70, 0.36, 1.0), chamfer=0.006)
        for s in (-1, 1):
            F.box(f"Mud_Uniform_Pocket_{s:+d}", u + s * 0.105, fd - 0.022, 1.31, 0.115, 0.018, 0.105, DK.shade(navy, 1.25), chamfer=0.004)
        # the belt, buckled, hung by its middle
        u = 5.95
        lp = [(u, 0.090, 1.645), (u - 0.055, 0.085, 1.60), (u - 0.075, 0.085, 1.45), (u - 0.080, 0.085, 1.28), (u - 0.045, 0.085, 1.15), (u + 0.010, 0.085, 1.115), (u + 0.060, 0.085, 1.16), (u + 0.085, 0.085, 1.30), (u + 0.078, 0.085, 1.46), (u + 0.050, 0.085, 1.60), (u, 0.090, 1.645)]
        R = [[F.p(a + t * 0.006 * math.copysign(1, a - u), d + e * 0.026, z) for t, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, d, z in lp]
        DK.loft("Mud_Duty_Belt", R, DK.BLACK)
        for nm, a, z, su, sd, sz in (("Holster", u - 0.098, 1.30, 0.055, 0.075, 0.20), ("Pouch_0", u + 0.100, 1.36, 0.045, 0.070, 0.095), ("Pouch_1", u + 0.103, 1.24, 0.045, 0.070, 0.095), ("Radio", u - 0.092, 1.50, 0.045, 0.060, 0.120), ("Buckle", u + 0.010, 1.118, 0.075, 0.062, 0.022)):
            F.box(f"Mud_Duty_Belt_{nm}", a, 0.085 - sd / 2.0, z, su, sd, sz, DK.BLACK if nm != "Buckle" else DK.STEEL, chamfer=0.008)
        F.tube("Mud_Duty_Belt_Grip", [(u - 0.105, 0.085, 1.40), (u - 0.112, 0.092, 1.435), (u - 0.135, 0.100, 1.450)], 0.015, DK.BLACK, segments=7)
    with DK.bag("Mud_Rain_Coat"):
        DK.hung(F, "Mud_Rain_Coat", 6.25, 1.650, 0.95, 0.42, (0.40, 0.46, 0.30, 1.0), out=0.035, depth=0.16, folds=4, sleeves=0.48, collar="hood", open_front=True, seed=5)
    # his boots under the bench, a pair of her sneakers kicked off beside them
    with DK.bag("Mud_Boot" + _ft("mk_mike")):
        for k, bx in enumerate((5.16, 5.32)):
            y = YN - 0.19
            DK.soft(f"Mud_Boot_{k}_Foot", (bx, y - 0.055, 0.172), (0.105, 0.27, 0.085), DK.BLACK, round=0.42)
            DK.loft(f"Mud_Boot_{k}_Shaft", [rrect(bx, y + 0.045, 0.095, 0.125, 0.04, 0.150), rrect(bx, y + 0.050, 0.090, 0.110, 0.04, 0.24), rrect(bx, y + 0.050, 0.104, 0.118, 0.045, 0.375), rrect(bx, y + 0.050, 0.080, 0.094, 0.035, 0.375), rrect(bx, y + 0.050, 0.070, 0.084, 0.03, 0.26)], DK.BLACK)
            make_box(f"Mud_Boot_{k}_Sole", (bx, y - 0.045, 0.138), (0.110, 0.295, 0.014), DK.IRON, chamfer=0.003)
    DI.make_shoes("Mud", 5.98, YN - 0.20, -math.pi / 2.0 + 0.1, kind='sneaker', col=(0.90, 0.90, 0.88, 1.0), seed=3, z0=0.131, name="Mud_Sneaker")
    with DK.bag("Mud_South_Wall"):                       # the side the kitchen glimpses: shelf, detergent, the broom and the mop in their clips, the hamper
        S.box("Mud_Shelf", 5.35, 0.0, 1.50, 1.20, 0.24, 0.026, W2, chamfer=0.006)
        for s in (-1, 1):
            S.tube(f"Mud_Shelf_Bracket_{s:+d}", [(5.35 + s * 0.45, 0.010, 1.36), (5.35 + s * 0.45, 0.10, 1.40), (5.35 + s * 0.45, 0.19, 1.485)], 0.010, DK.IRON, segments=6)
        for k, (u, w, h, c2) in enumerate(((4.94, 0.15, 0.25, (0.28, 0.44, 0.60, 1.0)), (5.12, 0.10, 0.22, DK.WHITE))):
            S.box(f"Mud_Detergent_{k}", u, 0.05, 1.513 + h / 2.0, w, 0.10, h, c2, chamfer=0.018)
            S.cyl(f"Mud_Detergent_{k}_Cap", u - 0.02, 0.10, 1.513 + h + 0.018, 0.024, 0.036, DK.shade(c2, 0.7), along='z', segments=12)
        DK.basket("Mud_Shelf_Basket", 5.52, S.y + 0.125, 1.513, 0.36, 0.21, 0.17)
        make_lathe("Mud_Shelf_Tin", (5.83, S.y + 0.12, 1.513), [(0.0, 0.0), (0.050, 0.0), (0.050, 0.13), (0.054, 0.132), (0.054, 0.150), (0.0, 0.154)], (0.66, 0.40, 0.30, 1.0), segments=16)
        S.box("Mud_Broom_Clips", 6.24, 0.0, 1.45, 0.42, 0.022, 0.05, OAK, chamfer=0.004)
        S.tube("Mud_Broom", [(6.12, 0.050, 0.30), (6.12, 0.050, 1.52)], 0.012, OAK, segments=8)
        DK.loft("Mud_Broom_Head", [[S.p(6.12 + a * w, 0.055 + b * 0.024, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, z in ((0.17, 0.012), (0.145, 0.20), (0.10, 0.26), (0.025, 0.31))], (0.76, 0.62, 0.36, 1.0))
        S.tube("Mud_Mop", [(6.36, 0.050, 0.26), (6.36, 0.050, 1.50)], 0.012, DK.STEEL, segments=8)
        for k in range(9):
            S.tube(f"Mud_Mop_Yarn_{k}", [(6.36 + (k - 4) * 0.010, 0.055, 0.27), (6.36 + (k - 4) * 0.026, 0.070, 0.16), (6.36 + (k - 4) * 0.033, 0.062 + 0.012 * (k % 2), 0.02)], 0.013, DK.CREAM, segments=6)
        DK.basket("Mud_Hamper", 5.02, S.y + 0.24, 0.006, 0.42, 0.34, 0.52, handles=True)
        DK.soft("Mud_Hamper_Wash", (5.02, S.y + 0.24, 0.53), (0.34, 0.27, 0.14), (0.86, 0.86, 0.84, 1.0), round=0.6)
        DK.soft("Mud_Hamper_Wash_1", (5.08, S.y + 0.20, 0.60), (0.22, 0.18, 0.10), (0.44, 0.52, 0.62, 1.0), yaw=0.5, round=0.6)
        DK.wall_picture(S, "Mud_Picture", 5.35, 1.98, 0.42, 0.28, DK.OAK_DK, art=2, bar=0.028)
    # the flush light (the tscn hangs Mud_Flushmount_Practical from it)
    with DK.bag("Mud_Flushmount"):
        make_lathe("Mud_Flushmount", (cx, cy, CEIL - 0.115), [(0.0, 0.0), (0.075, 0.008), (0.125, 0.040), (0.135, 0.080), (0.155, 0.085), (0.155, 0.115), (0.0, 0.115)], (1.0, 0.94, 0.80, 1.0), segments=22)
    build_garage()


def build_garage():
    """THE GARAGE behind that door: "Sam's father is in the garage" (ch1), "He goes out through the garage" (ch3).
    Block walls, the slab with its joint, the roll-up door on its tracks, his car nose to the house, the
    workbench under its pegboard, shelves, bins, a bicycle hung up; the water heater in the corner."""
    x0, x1, y0, y1 = MUD_X1 + 0.1, 13.90, MUD_Y0, 10.60      # inside of its W wall .. the front's roll-up door
    wall = {"wall": (0.80, 0.79, 0.75, 1.0), "baseboard": (0.66, 0.65, 0.62, 1.0)}
    make_box("Garage_Floor", ((x0 + x1) / 2.0, (y0 + y1) / 2.0, -0.045), (x1 - x0, y1 - y0 + 0.2, 0.10), (0.56, 0.56, 0.55, 1.0), chamfer=0.0)
    make_box("Garage_Ceil", ((x0 + x1) / 2.0, (y0 + y1) / 2.0, 2.80), (x1 - x0 + 0.2, y1 - y0 + 0.2, 0.10), (0.88, 0.87, 0.84, 1.0), chamfer=0.0)
    make_wall("Garage_Wall_S", ((x0 + x1) / 2.0 + 0.05, y0, 0), length=x1 - x0 + 0.1, height=CEIL, axis='X', palette=wall, baseboard_face_sign=1)
    make_wall("Garage_Wall_E", (x1, (y0 + y1) / 2.0, 0), length=y1 - y0 + 0.2, height=CEIL, axis='Y', palette=wall, baseboard_face_sign=-1)
    make_wall("Garage_Wall_W", (x0 - 0.1, (Y1 + 0.1 + y1) / 2.0, 0), length=y1 - Y1, height=CEIL, axis='Y', palette=wall, baseboard_face_sign=1)
    make_wall_with_openings("Garage_Wall_N", ((x0 + x1) / 2.0, y1, 0), length=x1 - x0 + 0.2, height=CEIL, axis='X', palette=wall, baseboard_face_sign=-1, openings=[(10.45, 1.15, 5.0, 2.30)])
    S, E, W = DK.Face(0.0, y0 + 0.1, '+Y'), DK.Face(x1 - 0.1, 0.0, '-X'), DK.Face(x0, 0.0, '+X')
    with DK.bag("Garage_Roll_Door"):
        for k in range(4):
            z = 0.29 + k * 0.565
            for f, dd in (('-Y', -0.02), ('+Y', 0.02)):
                P = DK.Face(10.45, y1 + dd, f)
                for j in range(4):
                    P.door(f"Garage_Roll_{k}_{j}_{f}", (j - 1.5) * 1.25, z, 1.245, 0.555, (0.86, 0.85, 0.81, 1.0), t=0.024, rail=0.09, raised=False)
        for s in (-1, 1):
            make_tube(f"Garage_Track_{s:+d}", [(10.45 + s * 2.56, y1 - 0.12, 0.05), (10.45 + s * 2.56, y1 - 0.12, 2.20), (10.45 + s * 2.56, y1 - 0.30, 2.42), (10.45 + s * 2.56, y1 - 2.6, 2.46)], 0.022, DK.STEEL, segments=6)
        make_box("Garage_Opener", (10.45, 7.9, 2.58), (0.32, 0.46, 0.20), DK.STEEL, chamfer=0.012)
        make_box("Garage_Opener_Rail", (10.45, 9.2, 2.56), (0.05, 2.5, 0.05), DK.STEEL, chamfer=0.0)
        make_box("Garage_Shop_Light", (9.0, 6.1, 2.62), (1.25, 0.16, 0.08), (0.98, 0.97, 0.92, 1.0), chamfer=0.010)
        make_box("Garage_Joint", (10.4, 7.4, 0.0065), (6.8, 0.016, 0.003), (0.40, 0.40, 0.39, 1.0), chamfer=0.0)
    with DK.bag("Garage_Bench"):                         # along the south wall, under its board of tools
        S.box("Garage_Bench_Top", 9.05, 0.03, 0.90, 2.10, 0.60, 0.050, OAK, chamfer=0.006)
        for a in (-1, 1):
            for b in (0.09, 0.55):
                S.box(f"Garage_Bench_Leg_{a:+d}_{int(b * 100)}", 9.05 + a * 0.98, b, 0.44, 0.085, 0.06, 0.87, OAK, chamfer=0.004)
        S.box("Garage_Bench_Shelf", 9.05, 0.06, 0.24, 1.98, 0.54, 0.030, OAK, chamfer=0.0)
        S.box("Garage_Pegboard", 9.05, 0.0, 1.60, 1.90, 0.024, 0.86, (0.72, 0.58, 0.40, 1.0), chamfer=0.0)
        S.box("Garage_Toolbox", 8.40, 0.18, 1.035, 0.46, 0.24, 0.21, (0.62, 0.20, 0.18, 1.0), chamfer=0.010)
        S.tube("Garage_Toolbox_Handle", [(8.28, 0.30, 1.14), (8.28, 0.30, 1.20), (8.52, 0.30, 1.20), (8.52, 0.30, 1.14)], 0.010, DK.STEEL, segments=6)
        S.box("Garage_Vise", 9.80, 0.40, 0.985, 0.13, 0.24, 0.12, (0.28, 0.38, 0.46, 1.0), chamfer=0.012)
        S.tube("Garage_Vise_Screw", [(9.80, 0.62, 0.985), (9.80, 0.75, 0.985)], 0.014, DK.STEEL, segments=7)
        # hung tools: a saw, hammers, spanners in a row, a square
        S.box("Garage_Saw", 8.48, 0.030, 1.72, 0.42, 0.012, 0.11, DK.STEEL, chamfer=0.0)
        S.box("Garage_Saw_Grip", 8.28, 0.028, 1.72, 0.09, 0.026, 0.13, OAK_DK, chamfer=0.010)
        for k in range(3):
            S.tube(f"Garage_Hammer_{k}", [(8.86 + k * 0.13, 0.045, 1.42), (8.86 + k * 0.13, 0.045, 1.70)], 0.013, OAK, segments=7)
            S.box(f"Garage_Hammer_Head_{k}", 8.86 + k * 0.13, 0.026, 1.72, 0.10, 0.036, 0.036, DK.IRON, chamfer=0.005)
        for k in range(6):
            h = 0.30 - 0.03 * k
            S.box(f"Garage_Spanner_{k}", 9.32 + k * 0.095, 0.028, 1.86 - h / 2.0, 0.022, 0.014, h, DK.STEEL, chamfer=0.003)
            S.cyl(f"Garage_Spanner_Eye_{k}", 9.32 + k * 0.095, 0.036, 1.86, 0.026, 0.016, DK.STEEL, segments=10)
        for k in range(4):
            make_lathe(f"Garage_Paint_{k}", S.p(8.32 + k * 0.24, 0.32, 0.256), [(0.0, 0.0), (0.088, 0.0), (0.088, 0.185), (0.094, 0.188), (0.094, 0.200), (0.0, 0.200)], DK.STEEL if k % 2 else (0.80, 0.78, 0.70, 1.0), segments=16)
        S.box("Garage_Bench_Crate", 9.62, 0.12, 0.39, 0.46, 0.40, 0.27, (0.62, 0.50, 0.34, 1.0), chamfer=0.006)
    with DK.bag("Garage_Shelves"):                       # steel shelves with bins, past the door on the west wall and in the south east corner
        for nm, u0, u1, f in (("S", 11.3, 13.3, S),):
            for a in (u0, u1):
                for b in (0.04, 0.42):
                    f.box(f"Garage_Rack_Post_{nm}_{int(a * 10)}_{int(b * 100)}", a, b, 1.0, 0.035, 0.035, 2.0, DK.STEEL_DK, chamfer=0.0)
            rnd = random.Random(7)
            for k, z in enumerate((0.16, 0.66, 1.16, 1.66)):
                f.box(f"Garage_Rack_Shelf_{nm}_{k}", (u0 + u1) / 2.0, 0.03, z, u1 - u0, 0.44, 0.030, DK.STEEL, chamfer=0.0)
                u = u0 + 0.08
                j = 0
                while u < u1 - 0.42:
                    w2 = rnd.uniform(0.32, 0.48)
                    h2 = rnd.uniform(0.22, 0.36)
                    c2 = ((0.70, 0.56, 0.38, 1.0), (0.44, 0.52, 0.60, 1.0), (0.78, 0.76, 0.70, 1.0), (0.36, 0.44, 0.38, 1.0))[rnd.randrange(4)]
                    f.box(f"Garage_Rack_Box_{k}_{j}", u + w2 / 2.0, 0.06, z + 0.016 + h2 / 2.0, w2 - 0.02, 0.36, h2, c2, chamfer=0.008)
                    f.box(f"Garage_Rack_Box_{k}_{j}_Lid", u + w2 / 2.0, 0.05, z + 0.016 + h2 + 0.012, w2, 0.38, 0.030, DK.shade(c2, 0.85), chamfer=0.006)
                    u += w2 + 0.02
                    j += 1
        make_lathe("Garage_Water_Heater", (13.45, 5.10, 0.10), [(0.0, 0.0), (0.27, 0.0), (0.28, 0.03), (0.28, 1.35), (0.25, 1.42), (0.0, 1.44)], DK.WHITE, segments=22)
        make_tube("Garage_Water_Heater_Flue", [(13.45, 5.10, 1.50), (13.45, 5.10, 2.74)], 0.055, DK.STEEL, segments=12)
        # the bins by the door, the mower against the west wall
        for k, c2 in enumerate(((0.26, 0.34, 0.30, 1.0), (0.28, 0.40, 0.56, 1.0))):
            y = 8.0 + k * 0.72
            DK.loft(f"Garage_Wheelie_{k}", [rrect(7.24, y, 0.42, 0.44, 0.05, 0.06), rrect(7.24, y, 0.56, 0.58, 0.06, 0.96)], c2)
            DK.loft(f"Garage_Wheelie_Lid_{k}", [rrect(7.26, y, 0.62, 0.62, 0.06, 0.965), rrect(7.26, y, 0.62, 0.62, 0.06, 0.99), rrect(7.22, y, 0.48, 0.50, 0.06, 1.04)], DK.shade(c2, 0.85))
    DW.car("Garage_Car" + "", (10.30, 7.75, 0.005), -90.0, (0.32, 0.34, 0.38, 1.0), kind='wagon')


# ── what the rooms have worn into the floor ───────────────────────
def build_wear_and_infra():
    """The worn paths were dark flat patches a metre wide: from any lens they read as mats, and a painter paints
    mats. Gone. What the text wears into the floor stays, small, in the chapters after June: each chair's place,
    Mike's two ages at his."""
    floor_dk, floor_pale = (0.60, 0.45, 0.30, 1.0), (0.70, 0.54, 0.38, 1.0)
    tags = [""] if _VARIANT[0] != "family" else ["__miller_kitchen_" + c for c in ("ch9", "ch11", "ch11e", "ch17")]
    for tg in tags:
        for nm, x, y, r, c, s in (("Wear_Chair_Sammy", TX - 1.40, TY, 0.16, floor_dk, 8), ("Wear_Chair_Bianca", TX, TY - 1.18, 0.16, floor_dk, 8),
                                  ("Wear_Chair_Mike_Years", TX + 1.40, TY, 0.18, floor_pale, 8), ("Wear_Chair_Mike_June", TX + 1.33, TY + 0.05, 0.09, (0.58, 0.43, 0.29, 1.0), 8)):
            make_cyl(nm + tg, (x, y, 0.0062 + 0.0004 * (r < 0.1)), r, 0.0012, c, segments=14)


# ── through the windows ────────────────────────────────────────────
@contextlib.contextmanager
def _kit(sfx, dark=None, lit=()):
    """what a shared builder makes inside takes this view's tag at the end of its name, and the night's colours"""
    if not DK.REAL or DK.G.bpy is None:
        yield
        return
    D = DK.G.bpy.data
    old = set(o.name for o in D.objects)
    yield
    for o in [o for o in D.objects if o.name not in old]:
        o.name = o.name + sfx
        if dark and not o.name.startswith(lit):
            me = o.data
            layer = me.vertex_colors["Col"] if hasattr(me, "vertex_colors") else me.color_attributes["Col"]
            v = [0.0] * (len(layer.data) * 4)
            layer.data.foreach_get("color", v)
            for i in range(0, len(v), 4):
                v[i:i + 4] = dark(None, (v[i], v[i + 1], v[i + 2], v[i + 3]))
            layer.data.foreach_set("color", v)


def build_outside(sedan, tag="", night=False):
    """EVERYTHING OUTSIDE, all the way round (2026-12-25): "windows are just paintings and the scenes outside don't
    extend as they should as 3D spaces". One neighbourhood round the house, from the ground at its walls to the woods.
    North (the street side: "The kitchen window faces the front yard and the cul-de-sac"): the porch, the lawn with
    its sprinklers, the walk, the street, the Gellers' across the way with its porch light, houses either side and
    more behind. East: our garage's flank and roof, the side yard, the fence, the neighbour. South: the patio, the
    lawn, the crape myrtle, the board fence, the backs of the next street. The house's own outside where a window
    shows it: siding, eaves, gutters, beds.

    (pass 543) `tag` suffixes every part to one view; `night` darkens it. The dawn kitchen builds it twice: day
    colours for bianca_kitchen_day, and for bianca_kitchen_morning (4:11-5:02 AM: "At four thirty-two, the
    cul-de-sac is dark", ch11; "The cul-de-sac through the kitchen window is dark", ch22) the same yard at night.
    What is lit at that hour keeps its colour: the garage's one window, Don's porch lamp."""
    sfx = ("__" + tag) if tag else ""
    LIT = ("Don_Porch_Light", "Thru_E_Garage_Window")

    def _c(nm, col):
        if not night or (nm and nm.startswith(LIT)):
            return col
        return (col[0] * 0.24, col[1] * 0.26, col[2] * 0.34, col[3])

    def B(nm, x0, x1, y0, y1, z0, z1, col, ch=0.0):
        make_box(nm, ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), col, chamfer=ch)

    def bag(nm):
        return DK.bag(nm + sfx, tint=_c)

    def kit():
        return _kit(sfx, _c if night else None, LIT)
    conc, asph = (0.62, 0.60, 0.56, 1.0), (0.32, 0.32, 0.33, 1.0)
    grass, mulch = (0.38, 0.50, 0.28, 1.0), (0.36, 0.27, 0.21, 1.0)
    siding, trim, roof = (0.86, 0.84, 0.78, 1.0), (0.93, 0.91, 0.86, 1.0), (0.40, 0.36, 0.33, 1.0)
    g = -0.10                                             # the ground at the walls: a step below the floor
    WX, WE, WN, WS = HALL_X - 0.1, X1 + 0.1, Y1 + 0.1, FR_Y - 0.1      # the house's outer faces
    GX, GY = 14.00, 10.70                                 # the garage's
    # ── the ground: lawns all round to the woods, each strip of the street its own
    with bag("Thru_N_Lawn"):
        B("Thru_N_Lawn", -95, 95, WN - 0.6, 14.7, g - 0.3, g + 0.06, grass)
        B("Thru_N_Lawn_Far", -95, 95, 25.4, 92, g - 0.3, g + 0.06, grass)
        B("Thru_W_Lawn", -95, WX, -78, WN - 0.6, g - 0.3, g + 0.06, grass)
        B("Thru_E_Lawn", 6.9, 95, -78, WN - 0.6, g - 0.3, g + 0.055, grass)
        B("Thru_E_Lawn_Near", X1, 6.9, -78, 4.2, g - 0.3, g + 0.06, grass)
        B("Thru_S_Lawn", WX, X1, -78, WS + 0.3, g - 0.3, g + 0.06, grass)
    with bag("Thru_N_Sidewalk"):
        for k in range(-20, 21):
            B(f"Thru_N_Sidewalk_{k + 20}", k * 1.5 + 0.012, k * 1.5 + 1.488, 14.7, 15.9, g - 0.2, g + 0.10, DK.shade(conc, 1.0 + 0.04 * ((k * 7) % 3 - 1)))
            B(f"Thru_N_Sidewalk_Far_{k + 20}", k * 1.5 + 0.012, k * 1.5 + 1.488, 24.2, 25.4, g - 0.2, g + 0.10, DK.shade(conc, 1.0 + 0.04 * ((k * 5) % 3 - 1)))
        B("Thru_N_Walk_Base", -95, 95, 14.7, 15.9, g - 0.25, g + 0.07, DK.shade(conc, 0.7))
        B("Thru_N_Walk_Base_Far", -95, 95, 24.2, 25.4, g - 0.25, g + 0.07, DK.shade(conc, 0.7))
        B("Thru_N_Curb", -95, 95, 15.92, 16.12, g - 0.3, g + 0.11, conc)
        B("Thru_N_Curb_Far", -95, 95, 23.88, 24.18, g - 0.3, g + 0.11, conc)
        # our front walk, the drive in front of the garage, the drives across the way
        for k in range(5):
            B(f"Thru_N_Walk_{k}", -6.15, -4.95, 9.05 + k * 1.13, 9.05 + k * 1.13 + 1.11, g - 0.1, g + 0.10, DK.shade(conc, 0.98 + 0.04 * (k % 2)))
        for k in range(2):
            for j in range(2):
                B(f"Thru_N_Drive_{k}_{j}", 7.75 + k * 2.71, 7.75 + k * 2.71 + 2.69, GY + j * 2.65, GY + j * 2.65 + 2.63, g - 0.1, g + 0.10, DK.shade(conc, 0.97 + 0.05 * ((k + j) % 2)))
        for k, x in enumerate((-32.9, -7.9, 6.7, 24.6, 42.6)):
            B(f"Thru_N_Drive_Far_{k}", x - 2.6, x + 2.6, 25.4, 27.6, g - 0.1, g + 0.105, conc)
    with bag("Thru_N_Street"):
        B("Thru_N_Street", -95, 95, 16.12, 23.88, g - 0.3, g + 0.005, asph)
        for k in range(-9, 10):
            B(f"Thru_N_Street_Seam_{k + 9}", k * 5.2, k * 5.2 + 0.05, 16.12, 23.88, g - 0.1, g + 0.012, DK.shade(asph, 0.72))
    # ── across the way: Don Geller's in the middle, his neighbours, the next street's roofs over them
    ds = ((-32.8, "R", 2, 0.62), (-14.8, "L", 1, 0.5), (3.40, "R", 1, 0.0), (21.4, "L", 2, 0.4), (39.4, "R", 1, 0.7))
    with kit():
        for k, (x, gar, st, _r) in enumerate(ds):
            DO.make_town_house(f"Thru_N_House_{k}", x, 34.55, '-Y', w=12.6, stories=st, garage=gar, roof_kind='hip' if st == 2 else 'gable', lit=(), z0=g, seed=70 + k, detail=1 if k in (0, 4) else 1, yard=False)
        DO.make_roofs_far("Thru_N_Roofs", [(x, 58.0 + 2 * (k % 2), 90.0, (k * 2 + 1) % 3 == 0) for k, x in enumerate((-44, -24, -5, 14, 33, 52))] + [(-54, 34.5, -90.0, 0), (58, 34.5, -90.0, 1), (-72, 34.5, -90.0, 1), (76, 34.5, -90.0, 0)], z0=g, seed=5)
        DO.make_board_fence("Thru_N_Fence_Far", (-80, 45.5), (80, 45.5), z0=g, detail=0, seed=3)
        T = DO.Shape()
        for i, (x, y, h, d) in enumerate(((-13.5, 10.6, 6.6, .5), (4.9, 12.7, 4.6, 1), (-23.5, 11.8, 7.2, 0), (24.6, 11.5, 7.4, 0), (-6.3, 27.9, 5.4, 0), (12.3, 28.4, 6.6, 0), (-24.0, 28.6, 7.6, 0), (30.2, 28.2, 7.0, 0), (47.5, 28.6, 7.4, 0), (-42.5, 28.4, 7.6, 0))):
            DO.make_live_oak('', x, y, h, z0=g, seed=31 + i, detail=d, S=T)
        for i, (x, y, h) in enumerate(((-24, 44, 10), (-5.6, 44.5, 11), (12.4, 44, 10), (30.5, 44.5, 11), (49, 44, 10), (-42, 44.5, 11), (-62, 44, 10), (66, 44, 10))):
            DO.make_live_oak('', x, y, h, z0=g, seed=61 + i, detail=0, S=T)
        T.emit("Thru_N_Tree_Canopy")
        for i, x in enumerate((-9.6, 17.2)):
            DO.make_street_lamp(f"Thru_N_Street_Light_{i}", x, 24.75, -90.0, z0=g)
        DO.make_mailbox("Thru_N_Mailbox", 3.4, 15.45, 90.0, z0=g)
        for i, x in enumerate((-10.6, 9.6, 27.4)):
            DO.make_mailbox(f"Thru_N_Mailbox_{i}", x, 25.0, -90.0, z0=g)
        W = DO.Shape()
        DO.make_treeline_far('', (-80, 70), (80, 70), 12.0, z0=g, seed=81, step=9.0, fine=0, S=W)
        DO.make_treeline_far('', (80, 66), (80, -62), 11.0, z0=g, seed=82, step=9.0, fine=0, S=W)
        DO.make_treeline_far('', (80, -66), (-80, -66), 12.0, z0=g, seed=83, step=9.0, fine=0, S=W)
        DO.make_treeline_far('', (-80, -62), (-80, 66), 11.0, z0=g, seed=84, step=9.0, fine=0, S=W)
        W.emit("Thru_Treeline")
    # DON GELLER'S PORCH LIGHT, by his door across the way (the middle house): "Across the way the Gellers' porch
    # light comes on" (ch11)
    with bag("Don_Porch_Bracket"):
        B("Don_Porch_Bracket", 2.71, 2.79, 29.90, 30.03, 2.20, 2.28, (0.20, 0.20, 0.22, 1.0))
        make_lathe("Don_Porch_Lantern_Cap", (2.75, 29.93, 2.175), [(0.0, 0.0), (0.085, 0.0), (0.030, 0.055), (0.0, 0.06)], (0.20, 0.20, 0.22, 1.0), segments=10)
        make_lathe("Don_Porch_Lantern_Foot", (2.75, 29.93, 2.015), [(0.0, 0.0), (0.045, 0.0), (0.070, 0.022), (0.0, 0.022)], (0.20, 0.20, 0.22, 1.0), segments=10)
    make_cyl("Don_Porch_Light" + sfx, (2.75, 29.93, 2.10), 0.060, 0.135, (0.98, 0.86, 0.56, 1.0), segments=10)
    with bag("Thru_N_Sprinkler"):
        for k, x in enumerate((-2.6, 0.4, 3.4)):
            make_lathe(f"Thru_N_Sprinkler_{k}", (x, 9.0, g + 0.05), [(0.0, 0.0), (0.050, 0.0), (0.050, 0.012), (0.022, 0.018), (0.022, 0.075), (0.030, 0.080), (0.030, 0.098), (0.0, 0.102)], (0.30, 0.32, 0.30, 1.0), segments=10)
    # ── the house's own front: siding, the porch before the hall, eaves, beds; the garage standing forward on the right
    with bag("Own_Front_Siding"):
        P = DK.Face(0.0, WN, '+Y')
        for a, b, z0, z1 in ((X0 - 0.2, WIN_N[0] - 0.75, g, 2.92), (WIN_N[0] - 0.75, WIN_N[0] + 0.75, g, 1.01), (WIN_N[0] - 0.75, WIN_N[0] + 0.75, 2.09, 2.92), (WIN_N[0] + 0.75, 6.70, g, 2.92),
                              (WX, -6.03, g, 2.92), (-5.07, X0 - 0.2, g, 2.92), (-6.03, -5.07, 2.09, 2.92)):
            z = z0
            while z < z1 - 0.01:                          # clapboards: each course thicker at its foot
                zt = min(z + 0.16, z1)
                V = [P.p(u, d, zz) for u in (a, b) for d, zz in ((0.0, z), (0.030, z), (0.012, zt), (0.0, zt))]
                DK.mesh(f"Own_Front_Siding_{int(a * 10)}_{int(z * 100)}", V, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[k, 4 + k, 4 + (k + 1) % 4, (k + 1) % 4] for k in range(4)], siding)
                z = zt
        Q = DK.Face(6.70, 0.0, '-X')
        z = g
        while z < 2.9:
            V = [Q.p(u, d, zz) for u in (WN, GY) for d, zz in ((0.0, z), (0.030, z), (0.012, z + 0.16), (0.0, z + 0.16))]
            DK.mesh(f"Own_Garage_Siding_{int(z * 100)}", V, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[k, 4 + k, 4 + (k + 1) % 4, (k + 1) % 4] for k in range(4)], siding)
            z += 0.16
        B("Own_Garage_Corner", 6.655, 6.80, GY - 0.10, GY + 0.045, g, 2.9, trim)
        for s in (-1, 1):
            B(f"Own_Garage_Front_{s:+d}", 10.45 + s * 2.62, 10.45 + s * 3.60, GY - 0.02, GY + 0.03, g, 2.9, siding)
        B("Own_Garage_Front_Head", 7.80, 13.10, GY - 0.02, GY + 0.03, 2.30, 2.9, siding)
        for s in (-1, 1):
            P.box(f"Own_Sink_Window_Casing_{s:+d}", WIN_N[0] + s * 0.80, 0.0, WIN_N[1], 0.10, 0.045, 1.24, trim, chamfer=0.0)
        P.box("Own_Sink_Window_Head", WIN_N[0], 0.0, 2.135, 1.74, 0.055, 0.11, trim, chamfer=0.0)
        P.box("Own_Sink_Window_Sill", WIN_N[0], 0.0, 0.985, 1.74, 0.090, 0.05, trim, chamfer=0.0)
    with bag("Own_Front_Roof"):
        # the main eave, the porch's roof, the garage's gable
        B("Own_Eave_Soffit_N", X0 - 0.2, 6.72, WN, WN + 0.50, 2.92, 2.96, DK.shade(trim, 0.92))
        B("Own_Eave_Fascia_N", X0 - 0.2, 6.72, WN + 0.48, WN + 0.52, 2.88, 3.10, trim)
        make_tube("Own_Eave_Gutter_N", [(X0 - 0.2, WN + 0.575, 3.03), (6.40, WN + 0.575, 3.03)], 0.058, trim, segments=8)
        make_prism("Own_Garage_Gable", (6.72 + 3.73, 7.0, 2.90), [(-4.15, 0.0), (4.15, 0.0), (0.0, 2.05)], 7.6, roof, axis="Y")
        make_prism("Own_Garage_Gable_Face", (6.72 + 3.73, GY + 0.02, 2.90), [(-3.72, 0.0), (3.72, 0.0), (0.0, 1.80)], 0.10, siding, axis="Y")
        for s in (-1, 1):
            make_rot_box(f"Own_Garage_Barge_{s:+d}", (10.45 + s * 2.07, GY + 0.14, 3.90), (4.70, 0.05, 0.18), trim, pitch=s * math.atan2(2.05, 4.15))
        make_prism("Own_Porch_Roof", ((WX - 0.25 + -3.75) / 2.0, WN, 2.66), [(0.0, 0.0), (2.10, 0.0), (2.10, 0.10), (0.0, 0.62)], abs(WX - 0.25 + 3.75), roof, axis="X")
        B("Own_Porch_Ceiling", WX - 0.20, -3.80, WN + 0.02, WN + 1.96, 2.62, 2.66, DK.shade(trim, 0.96))
        B("Own_Porch_Beam", WX - 0.20, -3.80, WN + 1.72, WN + 1.90, 2.38, 2.64, trim)
        for k, x in enumerate((-3.86, WX - 0.12)):
            B(f"Own_Porch_Beam_End_{k}", x - 0.06, x + 0.06, WN, WN + 1.72, 2.40, 2.62, trim)
    with bag("Own_Porch"):
        # the front porch: "she can see who is on the porch" (ch22). Slab, steps, posts and rail, the mat, two chairs, the lamp
        B("Own_Porch_Slab", WX - 0.20, -3.75, WN, WN + 1.95, g - 0.2, -0.015, conc, 0.0)
        B("Own_Porch_Step", -6.30, -4.80, WN + 1.95, WN + 2.28, g - 0.2, g + 0.075, conc, 0.0)
        for k, x in enumerate((WX - 0.05, -6.42, -4.68, -3.88)):
            B(f"Own_Porch_Post_{k}", x - 0.065, x + 0.065, WN + 1.745, WN + 1.875, -0.015, 2.40, trim, 0.010)
            B(f"Own_Porch_Post_Base_{k}", x - 0.090, x + 0.090, WN + 1.720, WN + 1.900, -0.015, 0.16, trim, 0.010)
            B(f"Own_Porch_Post_Cap_{k}", x - 0.090, x + 0.090, WN + 1.720, WN + 1.900, 2.28, 2.36, trim, 0.010)
        B("Own_Porch_Rail_T", -4.62, -3.94, WN + 1.785, WN + 1.835, 0.78, 0.83, trim)
        B("Own_Porch_Rail_B", -4.62, -3.94, WN + 1.785, WN + 1.835, 0.10, 0.15, trim)
        for k in range(5):
            B(f"Own_Porch_Baluster_{k}", -4.53 + k * 0.125, -4.495 + k * 0.125, WN + 1.793, WN + 1.828, 0.15, 0.78, trim)
        B("Own_Porch_Mat", -5.93, -5.17, WN + 0.20, WN + 0.66, -0.015, 0.006, (0.44, 0.36, 0.26, 1.0), 0.005)
        # a rocking chair at the east end, a pot by the door
        cx, cy = -4.32, WN + 0.80
        wd = (0.86, 0.85, 0.81, 1.0)
        for s in (-1, 1):
            make_tube(f"Own_Porch_Rocker_{s:+d}", [(cx + s * 0.25, cy + 0.42 * math.sin(a), 0.32 - 0.32 * math.cos(a) + 0.008 + 0.05 * a * a) for a in (-1.1, -0.7, -0.3, 0.0, 0.3, 0.7, 1.0)], 0.018, wd, segments=6)
            make_tube(f"Own_Porch_Chair_Post_{s:+d}", [(cx + s * 0.25, cy - 0.20, 0.05), (cx + s * 0.25, cy - 0.22, 0.42), (cx + s * 0.25, cy - 0.36, 1.10)], 0.020, wd, segments=7)
            make_tube(f"Own_Porch_Chair_Leg_{s:+d}", [(cx + s * 0.25, cy + 0.22, 0.05), (cx + s * 0.25, cy + 0.22, 0.64)], 0.020, wd, segments=7)
            B(f"Own_Porch_Chair_Arm_{s:+d}", cx + s * 0.25 - 0.04, cx + s * 0.25 + 0.04, cy - 0.27, cy + 0.28, 0.63, 0.66, wd, 0.006)
        B("Own_Porch_Chair_Seat", cx - 0.27, cx + 0.27, cy - 0.24, cy + 0.26, 0.40, 0.435, wd, 0.008)
        for k in range(6):
            make_tube(f"Own_Porch_Chair_Slat_{k}", [(cx - 0.18 + k * 0.072, cy - 0.225, 0.43), (cx - 0.18 + k * 0.072, cy - 0.355, 1.03)], 0.014, wd, segments=5)
        B("Own_Porch_Chair_Crest", cx - 0.27, cx + 0.27, cy - 0.385, cy - 0.345, 1.00, 1.12, wd, 0.008)
        DK.pot("Own_Porch_Pot", -6.36, WN + 0.40, -0.015, 0.18, 0.34, DK.CLAY)
        DK.plant("Own_Porch_Pot_Leaves", -6.36, WN + 0.40, 0.30, h=0.55, r=0.28, n=26, leaf_l=0.20, leaf_w=0.09, seed=71)
        P.box("Own_Porch_Lamp_Plate", -4.90, 0.030, 1.86, 0.10, 0.020, 0.16, DK.IRON)
        make_lathe("Own_Porch_Lamp", P.p(-4.90, 0.12, 1.76), [(0.0, 0.0), (0.045, 0.0), (0.062, 0.03), (0.070, 0.16), (0.085, 0.165), (0.030, 0.215), (0.0, 0.22)], DK.IRON, segments=10)
        P.box("Own_Porch_House_Number", -4.90, 0.030, 2.10, 0.22, 0.016, 0.10, (0.30, 0.30, 0.32, 1.0))
    with kit():
        S = DO.Shape()
        DO.make_shrub_bed('', (-3.55, WN + 0.05), (6.55, WN + 0.05), depth=0.85, z0=g + 0.05, seed=11, out=(0, 1), S=S, tall=0.62)
        DO.make_shrub_bed('', (6.62, WN + 1.0), (6.62, GY - 0.2), depth=0.70, z0=g + 0.05, seed=12, out=(-1, 0), S=S, tall=0.7)
        DO.make_grass_tufts('', [(x, y, g + 0.05) for x, y in ((-3.0, 9.8), (-1.4, 11.2), (1.9, 10.3), (2.8, 12.2), (5.4, 9.9), (-7.6, 9.6), (-8.4, 12.4))], seed=2, S=S)
        S.emit("Own_Front_Beds_Shrub")
        # the houses either side of ours, on our side of the street
        DO.make_town_house("Thru_W_Neighbor", -19.8, 1.2, '+Y', w=12.6, stories=1, garage='R', lit=(), z0=g, seed=91, detail=1, yard=False)
        DO.make_town_house("Thru_E_Neighbor_Wall", 25.2, 1.6, '+Y', w=12.6, stories=2, garage='L', roof_kind='hip', lit=(), z0=g, seed=92, detail=1, yard=False)
        DO.make_town_house("Thru_E_Neighbor_1", 43.5, 1.2, '+Y', w=12.6, stories=1, garage='R', lit=(), z0=g, seed=93, detail=0, yard=False)
        DO.make_board_fence("Thru_E_Fence", (17.2, -14.4), (17.2, 5.6), z0=g, seed=14, detail=2, rails='R')
        DO.make_board_fence("Thru_E_Fence_Gate", (14.05, 4.6), (17.15, 4.6), z0=g, seed=15, detail=2, rails='R')
        DO.make_board_fence("Thru_W_Fence", (-11.2, -14.4), (-11.2, 2.0), z0=g, seed=16, detail=1, rails='L')
    # the sedan at the curb, on the nights of the vigil
    if sedan:
        with _kit("__miller_kitchen_night"):
            DW.car("White_Sedan", (-1.7, 17.15, g + 0.01), 180.0, (0.90, 0.90, 0.88, 1.0), kind='sedan')
    # ── east (2026-11-10): the garage is ATTACHED, forward on the street side, reached through the mudroom. From the
    # east window and the back door: the mudroom's and the garage's south wall running east, its one window lit; the side yard
    with bag("Thru_E_Garage_Wall"):
        A = DK.Face(0.0, MUD_Y0 - 0.1, '-Y')
        z = g
        while z < 2.9:
            zt = z + 0.16
            for a, b in ((WE, 8.70), (9.70, GX)) if 1.15 < z + 0.08 < 2.05 else ((WE, GX),):
                V = [A.p(u, d, zz) for u in (a, b) for d, zz in ((0.0, z), (0.030, z), (0.012, zt), (0.0, zt))]
                DK.mesh(f"Thru_E_Siding_{int(a * 10)}_{int((z + 1) * 100)}", V, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[k, 4 + k, 4 + (k + 1) % 4, (k + 1) % 4] for k in range(4)], siding)
            z = zt
        A.box("Thru_E_Corner", GX - 0.02, 0.0, 1.4, 0.12, 0.045, 3.0, trim, chamfer=0.0)
        A.ring("Thru_E_Garage_Window_Casing", 9.2, 1.6, 1.10, 1.02, [(0.0, 0.0), (0.0, 0.050), (0.090, 0.050), (0.090, 0.0)], trim)
        A.box("Thru_E_Garage_Mullion", 9.2, 0.012, 1.6, 0.045, 0.026, 0.84, trim, chamfer=0.0)
        A.box("Thru_E_Garage_Mullion_X", 9.2, 0.012, 1.6, 0.92, 0.024, 0.045, trim, chamfer=0.0)
        A.box("Thru_E_Garage_Sill", 9.2, 0.0, 1.075, 1.20, 0.090, 0.045, trim, chamfer=0.0)
        # a hose on its reel, the tap, the electric meter, a wall lamp
        A.box("Thru_E_Meter", 11.2, 0.03, 1.45, 0.26, 0.12, 0.40, (0.70, 0.71, 0.72, 1.0), chamfer=0.012)
        A.cyl("Thru_E_Meter_Dial", 11.2, 0.19, 1.50, 0.080, 0.09, (0.78, 0.82, 0.84, 1.0), segments=16)
        A.tube("Thru_E_Meter_Pipe", [(11.2, 0.07, 1.65), (11.2, 0.07, 2.86)], 0.024, (0.70, 0.71, 0.72, 1.0), segments=7)
        for k in range(5):
            rr = 0.17 + 0.022 * k
            A.tube(f"Thru_E_Hose_{k}", [(7.7 + rr * math.cos(q * math.pi / 8), 0.075 + 0.012 * k, 0.72 + rr * math.sin(q * math.pi / 8)) for q in range(17)], 0.013, (0.30, 0.46, 0.32, 1.0), segments=5)
        A.box("Thru_E_Hose_Hook", 7.7, 0.0, 0.80, 0.16, 0.13, 0.07, DK.IRON, chamfer=0.006)
        A.box("Thru_E_Lamp_Plate", 5.35, 0.03, 2.02, 0.10, 0.02, 0.16, DK.IRON)
        make_lathe("Thru_E_Lamp", A.p(5.35, 0.115, 1.92), [(0.0, 0.0), (0.045, 0.0), (0.060, 0.03), (0.068, 0.15), (0.080, 0.155), (0.030, 0.20), (0.0, 0.205)], DK.IRON, segments=10)
        # our own east wall, from the south corner to the mudroom, round the window and the door
        C = DK.Face(WE, 0.0, '+X')
        z = g
        while z < 2.9:
            zt = z + 0.16
            m = z + 0.08
            cuts = [(WS, DOOR_E_Y - 0.55), (DOOR_E_Y + 0.55, WIN_E[0] - 0.80), (WIN_E[0] + 0.80, MUD_Y0 - 0.1)] if 0.975 < m < 2.09 else [(WS, DOOR_E_Y - 0.55), (DOOR_E_Y + 0.55, MUD_Y0 - 0.1)] if m < 2.09 else [(WS, MUD_Y0 - 0.1)]
            for a, b in cuts:
                V = [C.p(u, d, zz) for u in (a, b) for d, zz in ((0.0, z), (0.030, z), (0.012, zt), (0.0, zt))]
                if b - a > 0.05:
                    DK.mesh(f"Own_E_Siding_{int((a + 9) * 10)}_{int((z + 1) * 100)}", V, [[0, 1, 2, 3], [7, 6, 5, 4]] + [[k, 4 + k, 4 + (k + 1) % 4, (k + 1) % 4] for k in range(4)], siding)
            z = zt
    make_box("Thru_E_Garage_Window" + sfx, (9.2, MUD_Y0 - 0.108, 1.6), (0.93, 0.012, 0.85), (0.95, 0.85, 0.55, 1.0), chamfer=0.0)
    with bag("Thru_E_Garage_Roofline"):
        B("Thru_E_Eave_Soffit", WE, GX + 0.35, MUD_Y0 - 0.60, MUD_Y0 - 0.1, 2.90, 2.94, DK.shade(trim, 0.92))
        B("Thru_E_Eave_Fascia", WE, GX + 0.35, MUD_Y0 - 0.64, MUD_Y0 - 0.60, 2.86, 3.08, trim)
        make_tube("Thru_E_Eave_Gutter", [(WE + 0.6, MUD_Y0 - 0.70, 3.02), (GX + 0.35, MUD_Y0 - 0.70, 3.02)], 0.055, trim, segments=8)
        make_tube("Thru_E_Downpipe", [(GX - 0.15, MUD_Y0 - 0.66, 2.98), (GX - 0.15, MUD_Y0 - 0.18, 2.74), (GX - 0.15, MUD_Y0 - 0.18, 0.12), (GX - 0.15, MUD_Y0 - 0.42, 0.02)], 0.040, trim, segments=7)
        make_prism("Thru_E_Roof", ((WE + GX) / 2.0 + 0.1, MUD_Y0 - 0.62, 3.06), [(0.0, 0.0), (3.0, 1.42), (3.0, 1.30), (0.0, -0.10)], GX - WE + 0.5, roof, axis="X")
        B("Own_E_Eave_Soffit", WE, WE + 0.50, WS - 0.4, MUD_Y0 - 0.1, 2.90, 2.94, DK.shade(trim, 0.92))
        B("Own_E_Eave_Fascia", WE + 0.48, WE + 0.52, WS - 0.4, MUD_Y0 - 0.62, 2.86, 3.08, trim)
    # the back porch: a slab outside the back door under a small roof on two posts, her mother's wicker chair, its table
    with bag("Back_Porch"):
        for k in range(2):
            for j in range(2):
                B(f"Back_Porch_Slab_{k}_{j}", WE + 0.02 + k * 1.17, WE + 0.02 + k * 1.17 + 1.155, -0.78 + j * 1.55, -0.78 + j * 1.55 + 1.535, g - 0.2, -0.010, DK.shade(conc, 0.97 + 0.05 * ((k + j) % 2)), 0.006)
        B("Back_Porch_Step", 5.30, 6.60, -1.12, -0.80, g - 0.2, g + 0.07, conc)
        for k, (x, y) in enumerate(((6.82, -0.66), (6.82, 2.20))):
            B(f"Back_Porch_Post_{k}", x - 0.055, x + 0.055, y - 0.055, y + 0.055, -0.01, 2.42, trim, 0.008)
            B(f"Back_Porch_Post_Base_{k}", x - 0.080, x + 0.080, y - 0.080, y + 0.080, -0.01, 0.14, trim, 0.008)
        B("Back_Porch_Beam", 6.75, 6.89, -0.92, 2.46, 2.42, 2.60, trim)
        B("Back_Porch_Ceiling", WE, 6.95, -0.92, 2.46, 2.60, 2.64, DK.shade(trim, 0.96))
        make_prism("Back_Porch_Shed", (WE, 0.77, 2.64), [(0.0, 0.0), (2.55, 0.0), (2.55, 0.08), (0.0, 0.24)], 3.6, roof, axis="Y")
        B("Back_Porch_Mat", 4.78, 5.24, DOOR_E_Y - 0.36, DOOR_E_Y + 0.36, -0.012, 0.008, (0.40, 0.34, 0.26, 1.0), 0.005)
        wicker_chair(5.95, 1.62, -0.010)
        x, y = 5.98, 2.17
        make_lathe("Porch_Table_Top", (x, y, 0.45), [(0.0, 0.0), (0.205, 0.0), (0.215, 0.010), (0.215, 0.022), (0.200, 0.030), (0.0, 0.030)], (0.62, 0.50, 0.32, 1.0), segments=22)
        for k in range(3):
            a = k * 2.094
            make_tube(f"Porch_Table_Leg_{k}", [(x + 0.15 * math.cos(a), y + 0.15 * math.sin(a), 0.452), (x + 0.10 * math.cos(a), y + 0.10 * math.sin(a), 0.24), (x + 0.17 * math.cos(a), y + 0.17 * math.sin(a), -0.008)], 0.015, (0.62, 0.50, 0.32, 1.0), segments=7)
        DK.pot("Porch_Pot", 5.08, 2.18, -0.010, 0.155, 0.28, DK.CLAY)
        DK.plant("Porch_Pot_Leaves", 5.08, 2.18, 0.25, h=0.46, r=0.24, n=26, leaf_l=0.17, leaf_w=0.075, seed=73)
        make_tube("Porch_Bell_Chain", [(6.10, -0.30, 2.60), (6.10, -0.30, 2.28)], 0.006, DK.IRON, segments=5)
        for k in range(6):
            a = k * math.pi / 3.0
            make_tube(f"Porch_Chime_{k}", [(6.10 + 0.045 * math.cos(a), -0.30 + 0.045 * math.sin(a), 2.26), (6.10 + 0.045 * math.cos(a), -0.30 + 0.045 * math.sin(a), 1.98 - 0.03 * (k % 3))], 0.009, DK.STEEL, segments=6)
        make_cyl("Porch_Chime_Top", (6.10, -0.30, 2.27), 0.065, 0.020, OAK_DK, segments=12)
    # ── south: the backyard past the family room window
    with bag("Thru_S_Patio"):
        for i in range(4):
            for j in range(3):
                B(f"Thru_S_Patio_{i}_{j}", -2.0 + i * 1.02, -2.0 + i * 1.02 + 1.0, WS - 0.98 - j * 1.02, WS + 0.02 - j * 1.02, g - 0.1, g + 0.10, DK.shade(conc, 0.95 + 0.05 * ((i * 3 + j) % 3)), 0.006)
    with bag("Own_S_Wall"):
        P = DK.Face(0.0, WS, '-Y')
        P.box("Own_FR_Window_Sill", -2.40, 0.0, 0.86, 2.10, 0.085, 0.05, trim, chamfer=0.0)
        for s in (-1, 1):
            P.box(f"Own_FR_Window_Casing_{s:+d}", -2.40 + s * 0.95, 0.0, 1.56, 0.10, 0.040, 1.40, trim, chamfer=0.0)
        P.box("Own_FR_Window_Head", -2.40, 0.0, 2.26, 2.10, 0.050, 0.11, trim, chamfer=0.0)
        B("Own_S_Eave_Soffit", WX, WE + 0.4, WS - 0.50, WS, 2.90, 2.94, DK.shade(trim, 0.92))
        B("Own_S_Eave_Fascia", WX, WE + 0.4, WS - 0.54, WS - 0.50, 2.86, 3.08, trim)
        # a table and chairs on the patio, the barbecue under its cover
        x, y = 0.30, WS - 1.55
        make_lathe("Patio_Table", (x, y, g + 0.10), [(0.0, 0.0), (0.24, 0.0), (0.24, 0.02), (0.035, 0.05), (0.035, 0.66), (0.10, 0.70), (0.52, 0.70), (0.52, 0.725), (0.0, 0.725)], DK.IRON, segments=24)
        for k, a in enumerate((0.5, 2.4, 4.4)):
            px, py = x + 0.78 * math.cos(a), y + 0.78 * math.sin(a)
            Q = _turn(px, py, a + math.pi / 2.0)
            for s in (-1, 1):
                make_tube(f"Patio_Chair_{k}_F_{s:+d}", [Q(s * 0.22, 0.20, g + 0.10), Q(s * 0.22, 0.19, g + 0.54), Q(s * 0.23, 0.05, g + 0.74), Q(s * 0.23, -0.22, g + 0.74)], 0.013, DK.IRON, segments=6)
                make_tube(f"Patio_Chair_{k}_B_{s:+d}", [Q(s * 0.21, -0.25, g + 0.10), Q(s * 0.21, -0.20, g + 0.54), Q(s * 0.21, -0.30, g + 1.00)], 0.013, DK.IRON, segments=6)
            DK.soft(f"Patio_Chair_{k}_Seat", Q(0, 0, g + 0.555), (0.46, 0.44, 0.055), (0.52, 0.58, 0.56, 1.0), yaw=a + math.pi / 2.0, round=0.25)
            for j in range(4):
                make_tube(f"Patio_Chair_{k}_Slat_{j}", [Q(-0.21, -0.215 - 0.025 * j, g + 0.62 + 0.115 * j), Q(0.21, -0.215 - 0.025 * j, g + 0.62 + 0.115 * j)], 0.012, DK.IRON, segments=5)
    with kit():
        DO.make_board_fence("Thru_S_Fence", (-11.2, -14.4), (17.2, -14.4), z0=g, seed=17, detail=2, rails='L')
        for i, (x, st, gar) in enumerate(((-21.0, 1, 'R'), (-2.6, 2, 'L'), (16.0, 1, 'R'))):
            DO.make_town_house(f"Thru_S_Neighbor_{i}", x, -28.5, '-Y', w=12.6, stories=st, garage=gar, roof_kind='hip' if st == 2 else 'gable', lit=(), z0=g, seed=101 + i, detail=1, yard=False)
        DO.make_roofs_far("Thru_S_Roofs", [(-39, -28, -90.0, 1), (34.5, -28, -90.0, 0), (-58, -28, -90.0, 0), (53, -28, -90.0, 1)] + [(x, -52.0, 90.0, k % 3 == 1) for k, x in enumerate((-46, -25, -5, 15, 36))], z0=g, seed=6)
        T = DO.Shape()
        DO.make_crape_myrtle('', -4.6, FR_Y - 5.4, 3.9, z0=g, seed=7, detail=1, S=T)       # "the crepe myrtle in the corner"
        DO.make_live_oak('', 3.9, FR_Y - 6.6, 6.8, z0=g, seed=8, detail=1, S=T)
        DO.make_shrub_bed('', (-10.6, -14.25), (-5.6, -14.25), depth=1.0, z0=g, detail=0, seed=18, out=(0, 1), S=T, tall=0.9)
        DO.make_shrub_bed('', (6.8, -14.25), (14.6, -14.25), depth=1.0, z0=g, detail=0, seed=19, out=(0, 1), S=T, tall=0.9)
        DO.make_shrub_bed('', (17.05, -2.5), (17.05, 4.2), depth=0.9, z0=g, detail=0, seed=20, out=(-1, 0), S=T, tall=0.8)
        for i, (x, y, h, d) in enumerate(((9.5, -18.5, 8.5, 0), (-13, -18.0, 9.0, 0), (24.6, -9.0, 8.5, .5), (-17.5, -10, 8.0, 0), (5.0, -40, 10, 0), (-13, -40, 11, 0), (25, -40, 10, 0), (-31, -40, 10, 0), (33.0, 9.5, 8.0, 0), (34.5, -12, 9.0, 0))):
            DO.make_live_oak('', x, y, h, z0=g, seed=111 + i, detail=d, S=T)
        T.emit("Thru_S_Tree_Canopy")


def wicker_chair(x, y, z0):
    """HER MOTHER'S WICKER CHAIR: "Bianca is at the back porch with the wicker chair" (ch15), "her mother's wicker chair on
    the back porch" (ch11). It faces the back door's glass and the yard: a tub of woven courses with a rolled arm, a
    cushion, four turned feet."""
    wk, wd = (0.76, 0.64, 0.44, 1.0), (0.62, 0.50, 0.32, 1.0)
    N = 30
    half = 2.30                                           # the back wraps round to either side, open to the west (-x) and south
    yaw = math.pi + 0.5

    def top(a):
        return z0 + 0.96 - 0.33 * min(1.0, max(0.0, (abs(a) - 0.55) / 0.95)) ** 1.2
    rows_o, rows_i = [], []
    for i in range(N + 1):
        a = -half + 2 * half * i / N
        ro, ri = [], []
        zt = top(a)
        m = 11
        for j in range(m + 1):
            t = j / m
            z = z0 + 0.10 + (zt - z0 - 0.10) * t
            flare = 0.29 + 0.055 * t ** 1.5
            w = 0.006 * (1 if (i + j) % 2 else -1)
            for lst, r in ((ro, flare + 0.020 + w), (ri, flare - 0.014 + w)):
                lst.append((x - r * math.cos(a + yaw - math.pi) * -1.0, y + r * 1.02 * math.sin(a + yaw - math.pi), z))
        rows_o.append(ro)
        rows_i.append(ri)
    n, m1 = N + 1, len(rows_o[0])
    V = [p for r in rows_o for p in r] + [p for r in rows_i for p in r]
    F, k = [], n * m1
    for i in range(N):
        for j in range(m1 - 1):
            q = [i * m1 + j, (i + 1) * m1 + j, (i + 1) * m1 + j + 1, i * m1 + j + 1]
            F.append(q)
            F.append([k + t for t in reversed(q)])
    rim = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, m1)] + [(i, m1 - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(m1 - 2, 0, -1)]
    ids = [i * m1 + j for i, j in rim]
    for p, q in zip(ids, ids[1:] + ids[:1]):
        F.append([q, p, k + p, k + q])
    DK.mesh("Porch_Wicker_Back", V, F, wk)
    make_tube("Porch_Wicker_Arm", [((rows_o[i][-1][0] + rows_i[i][-1][0]) / 2.0, (rows_o[i][-1][1] + rows_i[i][-1][1]) / 2.0, rows_o[i][-1][2]) for i in range(n)], 0.030, wd, segments=8)
    for i in (0, n - 1):
        make_tube(f"Porch_Wicker_Front_{i}", [((rows_o[i][j][0] + rows_i[i][j][0]) / 2.0, (rows_o[i][j][1] + rows_i[i][j][1]) / 2.0, rows_o[i][j][2]) for j in (0, 4, 8, m1 - 1)], 0.026, wd, segments=8)
    make_tube("Porch_Wicker_Skirt", [((rows_o[i][3][0]), (rows_o[i][3][1]), z0 + 0.335) for i in range(n)], 0.012, wd, segments=6)
    make_lathe("Porch_Wicker_Seat", (x, y, z0 + 0.10), [(0.0, 0.0), (0.27, 0.0), (0.285, 0.10), (0.290, 0.27), (0.27, 0.29), (0.0, 0.29)], wk, segments=26)
    DK.soft("Porch_Wicker_Cushion", (x, y, z0 + 0.435), (0.52, 0.52, 0.11), (0.56, 0.62, 0.52, 1.0), yaw=0.5, round=0.55, puff=0.15, rings=10, segments=24)
    c, s = math.cos(yaw - math.pi), math.sin(yaw - math.pi)
    DK.soft("Porch_Wicker_Pillow", (x + 0.155 * c, y + 0.155 * s, z0 + 0.63), (0.13, 0.38, 0.32), (0.78, 0.72, 0.60, 1.0), yaw=0.5, round=0.5, rings=10, segments=20)
    for k in range(4):
        a = k * math.pi / 2.0 + 0.78
        make_lathe(f"Porch_Wicker_Foot_{k}", (x + 0.22 * math.cos(a), y + 0.22 * math.sin(a), z0), [(0.0, 0.0), (0.020, 0.0), (0.028, 0.11), (0.0, 0.11)], wd, segments=9)


# ── the dressings ──────────────────────────────────────────────────
def dress_french_toast(tag=""):
    """ch11 (4:11 AM): the French toast being made on the range's front-left
    burner — shared by the family and the dawn kitchens (2026-10-10: ch11 and
    ch17 moved to the 4 AM kitchen; their props moved with them)."""
    top = 0.77
    # the French toast, mid-making, on the range's front-left burner
    sx, sy = RANGE_X - 0.19, YN - 0.33 - 0.14
    make_lathe("FrenchToast_Skillet" + tag, (sx, sy, TOP_Z + 0.002), [(0.0, 0.0), (0.118, 0.0), (0.140, 0.040), (0.144, 0.044), (0.136, 0.044), (0.116, 0.008), (0.0, 0.008)], (0.16, 0.15, 0.14, 1.0), segments=26)
    DK.loft("FrenchToast_Skillet_Handle" + tag, [[(sx - a, sy + w * v, TOP_Z + 0.032 + z + h * k) for v, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, z, w, h in ((0.134, 0.0, 0.016, 0.006), (0.19, 0.008, 0.012, 0.007), (0.28, 0.018, 0.016, 0.009), (0.30, 0.018, 0.011, 0.006))], (0.16, 0.15, 0.14, 1.0))
    for si, (ox, oy) in enumerate(((-0.055, 0.03), (0.055, -0.035))):
        DK.soft(f"FrenchToast_Slice_{si}" + tag, (sx + ox, sy + oy, TOP_Z + 0.023), (0.108, 0.088, 0.026), (0.83, 0.68, 0.44, 1.0), yaw=0.3 - 0.5 * si, round=0.45, rings=6, segments=14)
    # (pass 460) "She gets the eggs. She gets the bread — the loaf of challah"
    # (ch11): a loaf with a cut end (make_loaf), the bowl with the beaten egg
    # in it, and the EGGS — an open carton, four left in it, two shells by
    # the bowl. It was a brown block and a white tub.
    from .objects import make_loaf
    make_loaf("FrenchToast_Challah" + tag, -1.72, YN - 0.36, TOP_Z, along="X", length=0.26, r=0.065, crust=(0.74, 0.50, 0.22, 1.0), slices=0)
    DK.bowl("FrenchToast_EggBowl" + tag, -1.40, YN - 0.42, TOP_Z, 0.100, 0.072, (0.34, 0.48, 0.64, 1.0))
    make_cyl("FrenchToast_EggBowl_Egg" + tag, (-1.40, YN - 0.42, TOP_Z + 0.050), 0.082, 0.010, (0.96, 0.76, 0.20, 1.0), segments=22)
    cx_, cy_ = -1.42, YN - 0.20
    make_box("FrenchToast_EggCarton" + tag, (cx_, cy_, TOP_Z + 0.018), (0.20, 0.105, 0.036), (0.62, 0.60, 0.56, 1.0))
    make_box("FrenchToast_EggCarton_Lid" + tag, (cx_, cy_ + 0.062, TOP_Z + 0.050), (0.20, 0.012, 0.10), (0.66, 0.64, 0.60, 1.0))
    for ei, (ex_, ey_) in enumerate(((-0.066, -0.024), (0.0, -0.024), (0.066, 0.024), (-0.066, 0.024))):
        make_blob("FrenchToast_Egg_%d" % ei + tag, (cx_ + ex_, cy_ + ey_, TOP_Z + 0.046), 0.022, (0.95, 0.90, 0.80, 1.0), noise=0.02, seed=3 + ei, squash=1.25)
    for hi, (hx_, hy_) in enumerate(((-1.27, YN - 0.47), (-1.25, YN - 0.41))):
        make_cyl("FrenchToast_EggShell_%d" % hi + tag, (hx_, hy_, TOP_Z + 0.010), 0.020, 0.020, (0.93, 0.88, 0.78, 1.0), segments=8)
    make_lathe("FrenchToast_Cinnamon" + tag, (-1.20, YN - 0.20, TOP_Z), [(0.0, 0.0), (0.027, 0.0), (0.028, 0.004), (0.028, 0.072), (0.026, 0.074), (0.026, 0.092), (0.0, 0.094)], (0.55, 0.34, 0.18, 1.0), segments=14)


def _paper_bag(nm, x, y, z, w, d, h, col):
    """a paper bag standing open: its mouth uneven, a crease in each side"""
    def ring(k, zz, wob=0.0):
        pts = [(-1, -1), (-0.1, -1.04), (1, -1), (0.72, 0.0), (1, 1), (0.1, 1.04), (-1, 1), (-0.72, 0.0)]
        return [(x + a * w / 2 * k, y + b * d / 2 * k, z + zz + wob * ((i % 3) - 1)) for i, (a, b) in enumerate(pts)]
    DK.loft(nm, [ring(0.98, 0.0), ring(1.0, 0.004), ring(0.99, h * 0.6), ring(0.94, h, 0.006), ring(0.90, h, 0.006), ring(0.92, h * 0.45)], col)


def _jar(nm, x, y, z):
    """a preserving jar: shoulders and a neck under its lid"""
    make_lathe(nm, (x, y, z), [(0.0, 0.0), (0.041, 0.0), (0.045, 0.006), (0.045, 0.094), (0.036, 0.116), (0.034, 0.130), (0.0, 0.130)], (0.72, 0.76, 0.70, 0.75), segments=18)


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
            _jar("Mason_Jar" + jt, jx, jy, TOP_Z)
            make_cyl("Mason_Jar_Lid" + jt, (jx, jy, TOP_Z + 0.1375), 0.036, 0.016, (0.62, 0.52, 0.30, 1.0), segments=18)
    if not pastries:
        return
    DK.plate("Small_Plate" + roll, TX + 0.35, TY + 0.25, top, 0.092, PAPER)
    make_lathe("Cinnamon_Roll" + roll, (TX + 0.35, TY + 0.25, top + 0.008), [(0.0, 0.0), (0.050, 0.0), (0.057, 0.012), (0.055, 0.036), (0.042, 0.047), (0.0, 0.049)], (0.72, 0.50, 0.28, 1.0), segments=18)
    a = [(0.004 + 0.0042 * k) for k in range(11)]
    make_tube("Cinnamon_Roll_Swirl" + roll, [(TX + 0.35 + r * math.cos(k * 0.75), TY + 0.25 + r * math.sin(k * 0.75), top + 0.057 - 0.0004 * k) for k, r in enumerate(a)], 0.0045, (0.90, 0.84, 0.72, 1.0), segments=5)
    _paper_bag("Bakery_Bag" + roll, TX - 0.30, TY + 0.22, top, 0.22, 0.14, 0.18, (0.76, 0.62, 0.42, 1.0))
    DK.plate("Kolache_Plate" + kolache, TX - 0.05, TY + 0.24, top, 0.115, PAPER)
    for ki, (kx, ky, kc) in enumerate(((-0.045, -0.03, (0.86, 0.62, 0.30, 1.0)), (0.045, -0.03, (0.90, 0.84, 0.66, 1.0)),
                                       (0.0, 0.045, (0.66, 0.44, 0.28, 1.0)))):
        make_lathe(f"Kolache_{ki}" + kolache, (TX - 0.05 + kx, TY + 0.24 + ky, top + 0.008), [(0.0, 0.0), (0.038, 0.0), (0.045, 0.012), (0.040, 0.028), (0.026, 0.032), (0.018, 0.026), (0.0, 0.026)], kc, segments=16)
    # the peach jar — "a peach jar on the counter" (ch17): `jar` = (tag, x, y)
    # puts it there in the family kitchen
    if isinstance(jar, list):
        pass
    elif jar is None:
        _jar("Mason_Jar", TX - 0.55, TY - 0.30, top)
        make_cyl("Mason_Jar_Lid", (TX - 0.55, TY - 0.30, top + 0.1375), 0.036, 0.016, (0.62, 0.52, 0.30, 1.0), segments=18)
    else:
        jt, jx, jy = jar
        _jar("Mason_Jar" + jt, jx, jy, TOP_Z)
        make_cyl("Mason_Jar_Lid" + jt, (jx, jy, TOP_Z + 0.1375), 0.036, 0.016, (0.62, 0.52, 0.30, 1.0), segments=18)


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
    with DK.bag("Rack_Mug_Dad__miller_kitchen_ch3"):
        DK.mug("Rack_Mug_Dad", 0.52, YN - 0.36, TOP_Z + 0.012, (0.24, 0.30, 0.44, 1.0), yaw=-0.7)
    DK.bowl("Rack_Bowl__miller_kitchen_ch3", 0.50, YN - 0.24, TOP_Z + 0.012, 0.075, 0.062, (0.92, 0.90, 0.84, 1.0))
    # Mike's coffee and his phone at the counter by the coffee maker
    with DK.bag("Mike_Coffee_Mug__mk_mike"):
        DK.mug("Mike_Coffee_Mug", -2.95, YN - 0.42, TOP_Z, (0.30, 0.36, 0.52, 1.0), yaw=-0.9, coffee=0.82)
    # the morning paper, folded on the island's west end behind the coffee corner ("He pours himself a mug and
    # glances at the paper", ch3; 2026-11-04. First try sat on the range's cooktop.)
    with DK.bag("Newspaper__miller_kitchen_ch3"):
        P = _turn(-1.75, 4.45, 0.06)
        for k in range(3):
            rows = [[P(-0.16 + 0.32 * i / 6.0, v, TOP_Z + 0.004 + 0.006 * k + 0.008 * (k / 2.0) * max(0.0, i / 6.0 - 0.5) ** 2 * 4) for v in (-0.10, 0.0, 0.10)] for i in range(7)]
            DK.sheet(f"Newspaper_{k}", rows, 0.005, DK.shade((0.86, 0.84, 0.78, 1.0), 1.0 - 0.03 * (k % 2)))
        make_tube("Newspaper_Fold", [P(-0.161, -0.10, TOP_Z + 0.0105), P(-0.161, 0.10, TOP_Z + 0.0105)], 0.0095, (0.86, 0.84, 0.78, 1.0), segments=8)
        for nm, u, v, su, sv, c in (("Masthead", 0.0, 0.080, 0.26, 0.022, (0.24, 0.24, 0.26, 1.0)), ("Photo", -0.075, 0.015, 0.12, 0.080, (0.42, 0.40, 0.38, 1.0)), ("Column_0", 0.020, 0.015, 0.045, 0.080, (0.62, 0.60, 0.56, 1.0)), ("Column_1", 0.075, 0.015, 0.045, 0.080, (0.62, 0.60, 0.56, 1.0)), ("Column_2", -0.03, -0.062, 0.22, 0.045, (0.64, 0.62, 0.58, 1.0))):
            make_rot_box(f"Newspaper_{nm}", P(u, v, TOP_Z + 0.0195 + 0.002 * (u > 0.05)), (su, sv, 0.002), c, yaw=0.06)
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
    _paper_bag("Bakery_Bag_White__miller_kitchen_ch17", TX + 0.40, TY + 0.22, 0.77, 0.16, 0.10, 0.16, (0.94, 0.93, 0.90, 1.0))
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
        DK.plate(f"Dinner_Plate_{nm}" + D, px, py, top + 0.001, 0.130, cream, seg=28)
        make_blob(f"Dinner_Plate_{nm}_Pasta" + D, (px - 0.022, py + 0.012, top + 0.018), 0.066, (0.90, 0.80, 0.52, 1.0), noise=0.10, seed=len(nm), squash=0.36)
        DK.soft(f"Dinner_Plate_{nm}_Chicken" + D, (px + 0.050, py - 0.032, top + 0.027), (0.080, 0.055, 0.034), (0.62, 0.36, 0.20, 1.0), yaw=0.5, round=0.7, rings=6, segments=12)
        DK.soft(f"Dinner_Plate_{nm}_Sauce" + D, (px + 0.045, py - 0.028, top + 0.041), (0.060, 0.042, 0.012), (0.66, 0.16, 0.10, 1.0), yaw=0.2, round=0.8, rings=5, segments=10)
        fs = (0.15, 0.018, 0.004) if along == 'X' else (0.018, 0.15, 0.004)
        make_box(f"Dinner_Fork_{nm}" + D, (fx, fy, top + 0.002), fs, STEEL)
    # the platter down the middle of the table, on the runner: pasta, the chicken
    oval = lambda a, b, z: [(TX - 0.08 + a * math.cos(2 * math.pi * k / 28), TY + 0.02 + b * math.sin(2 * math.pi * k / 28), top + z) for k in range(28)]
    DK.loft("Dinner_Platter" + D, [oval(0.15, 0.08, 0.006), oval(0.17, 0.095, 0.010), oval(0.23, 0.140, 0.030), oval(0.23, 0.140, 0.034), oval(0.17, 0.095, 0.017), oval(0.02, 0.01, 0.017)], cream)
    DK.soft("Dinner_Platter_Pasta" + D, (TX - 0.16, TY + 0.02, top + 0.037), (0.21, 0.17, 0.052), (0.90, 0.80, 0.52, 1.0), round=0.85, puff=0.02)
    for ci, (dx, dy) in enumerate(((0.05, 0.05), (0.11, -0.04), (0.02, -0.06))):
        DK.soft(f"Dinner_Platter_Chicken_{ci}" + D, (TX - 0.08 + dx, TY + 0.02 + dy, top + 0.040), (0.095, 0.066, 0.046), (0.60, 0.34, 0.18, 1.0), yaw=ci * 0.9, round=0.7, rings=6, segments=12)
        DK.soft(f"Dinner_Platter_Sauce_{ci}" + D, (TX - 0.08 + dx, TY + 0.02 + dy, top + 0.060), (0.070, 0.050, 0.012), (0.66, 0.16, 0.10, 1.0), yaw=ci * 0.9 + 0.3, round=0.8, rings=5, segments=10)
    # "Bread she made this afternoon": a round loaf on a board, two slices cut
    make_box("Dinner_Bread_Board" + D, (TX + 0.28, TY + 0.30, top + 0.008), (0.30, 0.20, 0.016), OAK_DK)
    make_blob("Dinner_Bread_Loaf" + D, (TX + 0.31, TY + 0.31, top + 0.060), 0.075, (0.72, 0.52, 0.30, 1.0), noise=0.10, seed=4, squash=0.62)
    for bi in range(2):
        make_box(f"Dinner_Bread_Slice_{bi}" + D, (TX + 0.18, TY + 0.26 + bi * 0.035, top + 0.024 + bi * 0.006), (0.09, 0.075, 0.014), (0.90, 0.84, 0.68, 1.0))
    # the salad
    DK.bowl("Dinner_Salad_Bowl" + D, TX - 0.28, TY + 0.28, top, 0.118, 0.090, (0.80, 0.84, 0.86, 1.0), seg=26)
    with DK.bag("Dinner_Salad_Greens" + D):
        make_blob("Dinner_Salad_Greens", (TX - 0.28, TY + 0.28, top + 0.070), 0.088, (0.34, 0.56, 0.28, 1.0), noise=0.18, seed=3, squash=0.5)
        DK.plant("Dinner_Salad_Leaves", TX - 0.28, TY + 0.28, top + 0.078, h=0.030, r=0.075, n=16, leaf_l=0.050, leaf_w=0.034, col=(0.40, 0.62, 0.32, 1.0), seed=6)
    # his glass of red wine, at his right hand
    gx, gy = TX + 0.44, TY + 0.16
    make_lathe("Dinner_Wine_Glass_Foot" + D, (gx, gy, top), [(0.0, 0.0), (0.034, 0.0), (0.034, 0.002), (0.008, 0.007), (0.0, 0.008)], (0.86, 0.90, 0.92, 0.5), segments=18)
    make_cyl("Dinner_Wine_Glass_Stem" + D, (gx, gy, top + 0.040), 0.004, 0.072, (0.86, 0.90, 0.92, 0.5), segments=8)
    make_lathe("Dinner_Wine_Glass_Bowl" + D, (gx, gy, top + 0.076), [(0.0, 0.0), (0.020, 0.008), (0.036, 0.034), (0.038, 0.056), (0.030, 0.094), (0.028, 0.094), (0.036, 0.056), (0.0, 0.004)], (0.86, 0.90, 0.92, 0.35), segments=20)
    make_lathe("Dinner_Wine_Glass_Wine" + D, (gx, gy, top + 0.080), [(0.0, 0.0), (0.018, 0.006), (0.0335, 0.030), (0.0350, 0.044), (0.0, 0.044)], (0.42, 0.06, 0.10, 0.92), segments=20)
    # ── midnight: the blue tin from his sock drawer, and coffee ──
    make_box("Blue_Tin" + L, (TX + 0.12, TY - 0.02, top + 0.035), (0.17, 0.12, 0.070), (0.18, 0.32, 0.62, 1.0))
    make_box("Blue_Tin_Lid" + L, (TX + 0.12, TY - 0.02, top + 0.074), (0.176, 0.126, 0.012), (0.24, 0.40, 0.70, 1.0))
    for nm, cx, cy, c, yw in (("Hers", TX - 0.05, TY - 0.30, (0.94, 0.92, 0.88, 1.0), 0.5), ("His", TX + 0.50, TY + 0.02, (0.30, 0.36, 0.52, 1.0), 2.2)):
        with DK.bag(f"Late_Coffee_Cup_{nm}" + L):
            DK.mug(f"Late_Coffee_Cup_{nm}", cx, cy, top, c, yaw=yw, coffee=0.84)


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
    with DK.bag("Kettle"):
        kettle("Kettle", RANGE_X + 0.19, YN - 0.33 + 0.16, TOP_Z + 0.0015, KK.STAINLESS, yaw=-2.4)
    with DK.bag("Coffee_Grinder"):
        make_lathe("Coffee_Grinder", (-2.80, YN - 0.40, TOP_Z), [(0.0, 0.0), (0.058, 0.0), (0.060, 0.008), (0.052, 0.085), (0.056, 0.092), (0.056, 0.120), (0.0, 0.122)], (0.20, 0.20, 0.22, 1.0), segments=22)
        make_lathe("Coffee_Grinder_Hopper", (-2.80, YN - 0.40, TOP_Z + 0.120), [(0.0, 0.0), (0.050, 0.0), (0.052, 0.070), (0.044, 0.082), (0.0, 0.086)], (0.34, 0.28, 0.24, 1.0), segments=22)
        make_box("Coffee_Grinder_Switch", (-2.80, YN - 0.461, TOP_Z + 0.050), (0.018, 0.014, 0.030), DK.STEEL, chamfer=0.003)
    with DK.bag("Coffee_Cup_Bianca"):
        DK.mug("Coffee_Cup_Bianca", TX + 0.55, TY, top + 0.005, (0.94, 0.92, 0.88, 1.0), yaw=1.2, coffee=0.80)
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
    make_box("Stationery_Drawer" + DAY, (-1.20, YN - 0.62 - 0.07, TOP_Z - 0.135), (0.40, 0.12, 0.10), TEAL)
    make_box("Stationery_Drawer_Box" + DAY, (-1.20, YN - 0.62 - 0.07, TOP_Z - 0.10), (0.30, 0.10, 0.02), PAPER)
    DK.bowl("Cereal_Bowl_Sammy" + DAY, TX - 0.55, TY, top + 0.005, 0.080, 0.062, (0.86, 0.36, 0.30, 1.0))
    with DK.bag("Cereal_Bowl_Sammy_Milk" + DAY):
        make_cyl("Cereal_Bowl_Sammy_Milk", (TX - 0.55, TY, top + 0.048), 0.069, 0.004, (0.96, 0.94, 0.88, 1.0), segments=20)
        for k in range(9):
            a = k * 2.4
            make_lathe(f"Cereal_Loop_{k}", (TX - 0.55 + 0.016 * math.sqrt(k + 0.4) * math.cos(a), TY + 0.016 * math.sqrt(k + 0.4) * math.sin(a), top + 0.048), [(0.003, 0.0), (0.008, 0.0), (0.008, 0.006), (0.003, 0.006), (0.003, 0.0)], (0.84, 0.62, 0.32, 1.0), segments=7)
    with DK.bag("Cereal_Box" + DAY):
        make_box("Cereal_Box", (TX - 0.62, TY + 0.30, top + 0.15), (0.20, 0.07, 0.30), (0.86, 0.62, 0.20, 1.0), chamfer=0.003)
        make_box("Cereal_Box_Bowl", (TX - 0.62, TY + 0.264, top + 0.11), (0.13, 0.003, 0.10), (0.94, 0.90, 0.80, 1.0), chamfer=0.0)
        make_box("Cereal_Box_Band", (TX - 0.62, TY + 0.264, top + 0.23), (0.17, 0.003, 0.06), (0.70, 0.24, 0.20, 1.0), chamfer=0.0)
    DK.loft("Cereal_Spoon" + DAY, [[(TX - 0.45 + a * w, TY + y, top + 0.0025 + b * h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, h in ((-0.125, 0.006, 0.0015), (-0.01, 0.004, 0.0015), (0.0, 0.010, 0.002), (0.018, 0.015, 0.0025), (0.036, 0.011, 0.002))], STEEL)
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
    with DK.bag("Coffee_Cup_Eileen" + FRI):
        DK.mug("Coffee_Cup_Eileen", TX - 0.10, TY + 0.27, top, (0.80, 0.86, 0.90, 1.0), yaw=2.6, coffee=0.72)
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


def _ft(tag):
    """(pass 405) a family-kitchen view tag; '' in the dawn kitchen, whose
    views it would otherwise strip the part from."""
    return ("__" + tag) if _VARIANT[0] == "family" else ""


def build_kitchen(variant):
    _VARIANT[0] = variant
    build_shell()
    build_stair()
    build_upstairs()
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
        build_clock(6, 24)                                                 # (pass 432) over the toaster
        dress_family()
        dress_ch0()
    else:
        # (pass 432) the dawn kitchen's clock: ch11 "At four thirty-two, the cul-de-sac is
        # dark"; ch22 "The kitchen clock ... ticks. The refrigerator hum cycles up at four
        # thirty-six" — 4:34 (it read 4:11, Bianca's waking minute, against both lines)
        build_clock(4, 34)
        dress_dawn()
