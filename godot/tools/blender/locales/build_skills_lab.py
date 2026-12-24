"""The computer skills lab, the hallway and his classroom — vol 5 prologue, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. A Texas middle school, about
2005 (CD-ROM drives, TAKS posters). Built from vol5_prelude_arcana_ep02_in_flux.json:
  11 "kids and their questions waiting for him outside the computer lab"
  13 "Start-up screens … a sign hung up over one of the children that says …"
  30 "The Curious George clock … The posters for TAKS testing … a whole series"
  32, 37 "the B.U.G. Board … Insect stickers with names on them."
  38 "Outside, across the hallway"      40 "More posters detailing elements of a
     short story"       41 "Honor the Texas Flag."      43 the intercom
  53 "slams the plate metal door and rushes up a lonely flight of stairs"
  66 "Statue of a raven, painted cheaply, looks down from above."
  67 "A rubber duck hangs from the ceiling like a mobile, words dangling off it"
  24 "the hungry reader types … a fix off the shelf"
  106 "His teaching degree is hanging, prominent."      107 he goes to a computer
  110 "One of the boys looks in at him through the window."
  114 desks          122 "tightly woven carpet. Purple speckled white in places."
The text has two rooms: the lab of nodes 11 to 18 and the classroom of the rest;
the painting the scene shows (vol5_prelude_ep02_in_flux.jpg) is the classroom.
Hallway x -1.6..1.6, y -2..20. Classroom west of it (front wall north), lab east.
Two plans: v5p_skills_lab and v5p_skills_classroom.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_lathe, make_soft_box, make_tube, make_blob
from _props.stage_kit import *

WALL, BASE, CARPET, CEIL, GRID, STEEL = (0.86, 0.83, 0.75, 1), (0.36, 0.34, 0.40, 1), (0.42, 0.32, 0.54, 1), (0.90, 0.89, 0.85, 1), (0.74, 0.73, 0.70, 1), (0.66, 0.67, 0.69, 1)
MAPLE, NAVY, BEIGE, LAMP, DOORC, FRAMEC = (0.80, 0.68, 0.48, 1), (0.16, 0.19, 0.30, 1), (0.80, 0.77, 0.68, 1), (0.98, 0.98, 0.94, 1), (0.36, 0.42, 0.50, 1), (0.50, 0.50, 0.50, 1)
H = 3.1; CX0, CX1, CY0, CY1 = -11.4, -1.8, 1.0, 11.0; LX0, LX1, LY0, LY1 = 1.8, 11.4, 1.0, 11.0
POSTERS = [(0.36, 0.52, 0.62, 1), (0.78, 0.56, 0.28, 1), (0.42, 0.56, 0.36, 1), (0.72, 0.36, 0.30, 1), (0.58, 0.44, 0.62, 1), (0.84, 0.76, 0.46, 1)]


def ceiling(name, x0, x1, y0, y1, lamps):
    for i in range(1, int((x1 - x0) / 1.2)): bx(f"{name}_Grid_Stock_X{i}", x0 + 1.2 * i - .012, x0 + 1.2 * i + .012, y0, y1, H - .012, H, GRID)
    for i in range(1, int((y1 - y0) / .6)): bx(f"{name}_Grid_Stock_Y{i}", x0, x1, y0 + .6 * i - .012, y0 + .6 * i + .012, H - .012, H, GRID)
    for i, (x, y) in enumerate(lamps): bx(f"{name}_Lamp_{i}", x - .58, x + .58, y - .28, y + .28, H - .035, H - .012, LAMP); bx(f"{name}_LampRim_{i}", x - .61, x + .61, y - .31, y + .31, H - .03, H - .002, GRID)


def speckle(name, x0, x1, y0, y1, seed):
    rnd = random.Random(seed)
    for i in range(260): x, y, s = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(.03, .08); bx(f"{name}_Stock_{i}", x, x + s, y, y + s * .7, 0, .004, (0.72, 0.66, 0.80, 1), chamfer=0)


def poster(name, side, at, u, z, w, h, k): flat(f"{name}_Card", side, at, u - w / 2, u + w / 2, 0, .015, z - h / 2, z + h / 2, POSTERS[k % 6]); flat(f"{name}_Art", side, at, u - w * .36, u + w * .36, .015, .020, z - h * .16, z + h * .38, shade(POSTERS[(k + 2) % 6], 1.15)); flat(f"{name}_Words", side, at, u - w * .32, u + w * .32, .015, .020, z - h * .38, z - h * .26, (0.94, 0.92, 0.86, 1))


def school_chair(name, x, y, yaw, col=NAVY):
    c, s = math.cos(yaw), math.sin(yaw); P = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z)
    make_soft_box(f"{name}_Seat", P(0, 0, .44), (.42, .40, .04), col, yaw=yaw, round=.2); make_soft_box(f"{name}_Back", P(0, .21, .72), (.42, .05, .28), col, yaw=yaw, round=.25)
    for u in (-.18, .18): make_tube(f"{name}_Leg_{u:+.2f}", [P(u * 1.1, -.22, 0), P(u, -.16, .42), P(u, .16, .42), P(u, .23, .82)], .012, STEEL); rod(f"{name}_LegB_{u:+.2f}", P(u, .10, .42), P(u * 1.1, .24, 0), .012, STEEL)


def desk(name, x, y, yaw=0.0):
    """a pupil's table facing north, its chair behind it"""
    c, s = math.cos(yaw), math.sin(yaw); P = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z)
    make_rot_box(f"{name}_Top", P(0, 0, .725), (.68, .52, .035), MAPLE, yaw=yaw); make_rot_box(f"{name}_Tray", P(0, .02, .62), (.56, .40, .13), NAVY, yaw=yaw)
    for u in (-.27, .27):
        for v in (-.19, .19): rod(f"{name}_Leg_{u:+.2f}{v:+.2f}", P(u, v, .70), P(u * 1.12, v * 1.15, 0), .015, STEEL)
    school_chair(f"{name}_Chair", *P(0, -.50, 0)[:2], yaw + math.pi)


def computer(name, x, y, z, yaw, on=True):
    """a beige tube monitor, its keyboard and the tower beside it; the screen faces local -y"""
    c, s = math.cos(yaw), math.sin(yaw); P = lambda u, v, zz: (x + u * c - v * s, y + u * s + v * c, z + zz)
    make_soft_box(f"{name}_Tube", P(0, .16, .25), (.30, .24, .26), shade(BEIGE, .92), yaw=yaw, round=.3); make_rot_box(f"{name}_Bezel", P(0, 0, .25), (.40, .12, .36), BEIGE, yaw=yaw); make_rot_box(f"{name}_Screen", P(0, -.063, .27), (.32, .012, .25), (0.34, 0.50, 0.66, 1) if on else (0.20, 0.24, 0.26, 1), yaw=yaw)
    make_cyl(f"{name}_Foot", P(0, .06, .035), .13, .07, shade(BEIGE, .9), segments=14); make_rot_box(f"{name}_Keys", P(0, -.27, .015), (.42, .15, .025), shade(BEIGE, .88), yaw=yaw); make_soft_box(f"{name}_Mouse", P(.29, -.26, .018), (.06, .10, .035), BEIGE, yaw=yaw, round=.4); make_rot_box(f"{name}_Tower", P(.36, .08, .20), (.18, .38, .40), shade(BEIGE, .96), yaw=yaw); make_rot_box(f"{name}_Tower_Drive", P(.36, -.116, .33), (.13, .012, .05), (0.50, 0.50, 0.48, 1), yaw=yaw)


def classroom():
    wins = [(3.2, .95, 2.55, 2.3), (6.4, .95, 2.55, 2.3), (9.3, .95, 2.55, 1.9)]
    room("Class", CX0, CX1, CY0, CY1, H, WALL, CARPET, CEIL, {"W": wins, "E": [(2.2, 0, 2.12, .95), (3.4, 1.1, 2.1, .9)]}, base=BASE); speckle("Class_Carpet", CX0, CX1, CY0, CY1, 1); ceiling("Class_Ceiling", CX0, CX1, CY0, CY1, [(x, y) for x in (-9.6, -6.6, -3.6) for y in (2.8, 5.8, 8.8)])
    for i, (c, a, b, w) in enumerate(wins):
        window(f"Class_Win_{i}", "W", CX0, c, a, b, w, FRAMEC, cols=2, rows=2, casing=.05, sill=.14)
        for k in range(8): make_rot_box(f"Class_Blind_{i}_Stock_{k}", (CX0 + .05, c, 2.52 - .055 * k), (.045, w, .006), (0.84, 0.82, 0.76, 1), pitch=.6)
        flat(f"Class_Blind_{i}_Head", "W", CX0, c - w / 2, c + w / 2, .02, .09, 2.55, 2.62, (0.84, 0.82, 0.76, 1))
    door("Class_Door", "E", CX1, 2.2, DOORC, w=.95, h=2.12, panels=False); flat("Class_Door_Lite", "E", CX1, 1.85, 2.05, -.052, -.03, 1.2, 1.9, (0.62, 0.70, 0.74, 1)); window("Class_HallWindow", "E", CX1, 3.4, 1.1, 2.1, .9, FRAMEC, cols=1, rows=1, casing=.05, sill=.05)
    # the front: whiteboard, his degree, the clock, the flag, the B.U.G. board, the raven
    N = lambda nm, u0, u1, d0, d1, z0, z1, c: flat(nm, "N", CY1, u0, u1, d0, d1, z0, z1, c)
    N("Whiteboard", -8.0, -4.6, 0, .03, .95, 2.15, (0.95, 0.95, 0.94, 1)); N("Whiteboard_Rim_T", -8.05, -4.55, 0, .045, 2.15, 2.20, STEEL); N("Whiteboard_Rim_B", -8.05, -4.55, 0, .10, .90, .95, STEEL); N("Whiteboard_Rim_L", -8.05, -8.0, 0, .045, .95, 2.15, STEEL); N("Whiteboard_Rim_R", -4.6, -4.55, 0, .045, .95, 2.15, STEEL)
    for i, c in enumerate(((.7, .2, .2, 1), (.2, .3, .7, 1), (.2, .5, .3, 1))): N(f"Whiteboard_Pen_{i}", -6.6 + .2 * i, -6.47 + .2 * i, .06, .08, .95, .97, c)
    frame("Teaching_Degree", "N", CY1, -8.85, 2.35, .78, .60, (0.30, 0.20, 0.14, 1), (0.92, 0.88, 0.78, 1)); flat("Teaching_Degree_Seal", "N", CY1, -8.93, -8.77, .042, .048, 2.18, 2.26, (0.72, 0.56, 0.26, 1))
    make_cyl("Clock_Rim", (-7.3, CY1 - .035, 2.62), .27, .07, (0.16, 0.14, 0.14, 1), axis="Y", segments=28); make_cyl("Clock_Face", (-7.3, CY1 - .075, 2.62), .235, .012, (0.94, 0.84, 0.44, 1), axis="Y", segments=28)
    make_cyl("Clock_Monkey_Head", (-7.3, CY1 - .085, 2.62), .09, .012, (0.46, 0.28, 0.16, 1), axis="Y", segments=16); [make_cyl(f"Clock_Monkey_Ear_{k:+d}", (-7.3 + k * .10, CY1 - .085, 2.63), .035, .012, (0.46, 0.28, 0.16, 1), axis="Y", segments=12) for k in (-1, 1)]; make_rot_box("Clock_Hand_H", (-7.26, CY1 - .096, 2.66), (.02, .008, .13), (.1, .1, .1, 1), pitch=.7); make_rot_box("Clock_Hand_M", (-7.35, CY1 - .096, 2.70), (.014, .008, .20), (.1, .1, .1, 1), pitch=-.5)
    rod("Texas_Flag_Pole", (-10.4, CY1 - .02, 2.05), (-10.15, CY1 - .55, 2.85), .013, (0.60, 0.46, 0.24, 1)); make_rot_box("Texas_Flag_Blue", (-10.13, CY1 - .40, 2.42), (.022, .22, .62), (0.18, 0.24, 0.46, 1), yaw=.45); make_rot_box("Texas_Flag_White", (-10.05, CY1 - .22, 2.46), (.02, .20, .30), (0.92, 0.91, 0.88, 1), yaw=.45); make_rot_box("Texas_Flag_Red", (-10.05, CY1 - .22, 2.18), (.02, .20, .28), (0.72, 0.20, 0.20, 1), yaw=.45)
    N("BUG_Board", -4.2, -2.35, 0, .03, 1.15, 2.15, (0.40, 0.28, 0.52, 1)); [N(f"BUG_Board_Rim_{i}", *a, (0.60, 0.44, 0.26, 1)) for i, a in enumerate(((-4.26, -2.29, 0, .045, 2.15, 2.21), (-4.26, -2.29, 0, .045, 1.09, 1.15), (-4.26, -4.2, 0, .045, 1.15, 2.15), (-2.35, -2.29, 0, .045, 1.15, 2.15)))]
    for i in range(15):
        u, z = -4.02 + .37 * (i % 5), 1.32 + .32 * (i // 5); c = POSTERS[(i * 5) % 6]; make_cyl(f"BUG_Sticker_{i}", (u, CY1 - .036, z), .035, .016, shade(c, .8), axis="Y", segments=10)
        for k in (-1, 1): make_cyl(f"BUG_Sticker_{i}_Wing{k:+d}", (u + k * .06, CY1 - .036, z + .02), .05, .012, shade(c, 1.2), axis="Y", segments=10)
    N("Raven_Shelf", -2.85, -2.05, 0, .30, 2.42, 2.45, (0.42, 0.30, 0.20, 1)); [N(f"Raven_Bracket_{u}", u, u + .03, 0, .24, 2.28, 2.42, (0.42, 0.30, 0.20, 1)) for u in (-2.75, -2.18)]
    from _props.creatures import make_crow; make_crow("Raven_Statue", -2.45, CY1 - .15, 2.45, facing=-1.0, scale=1.15, perched=True)
    for i, (u, z) in enumerate(((-11.0, 1.55), (-10.35, 1.4), (-9.75, 1.45), (-9.05, 1.5), (-8.45, 1.5))): poster(f"Poster_N{i}", "N", CY1, u, z, .50, .68, i)
    for i in range(8): poster(f"Poster_E{i}", "E", CX1, 4.75 + .74 * i, 1.75 + .06 * (i % 2), .56, .76, i + 1)
    for i in range(10): poster(f"Poster_S{i}", "S", CY0, -10.7 + .95 * i, 1.75 + .06 * (i % 2), .60, .80, i + 3)
    make_box("Intercom", (-4.9 + .2, CY1 - .04, 2.62), (.30, .08, .30), (0.62, 0.60, 0.54, 1)); N("Projector_Screen_Case", -7.9, -4.9, 0, .10, 2.26, 2.36, (0.80, 0.80, 0.78, 1))
    # his desk with a computer, the shelves, the cabinet
    bx("Teacher_Desk_L", -10.2, -9.75, 9.0, 9.7, 0, .74, (0.50, 0.44, 0.38, 1)); bx("Teacher_Desk_R", -8.75, -8.3, 9.0, 9.7, 0, .74, (0.50, 0.44, 0.38, 1)); bx("Teacher_Desk_Front", -9.75, -8.75, 9.02, 9.06, .15, .74, (0.50, 0.44, 0.38, 1)); bx("Teacher_Desk_Top", -10.28, -8.22, 8.94, 9.76, .74, .78, MAPLE)
    computer("Teacher_Computer", -9.75, 9.32, .78, math.pi - .4); make_soft_box("Teacher_Chair_Seat", (-9.2, 10.2, .48), (.52, .50, .09), (0.20, 0.20, 0.22, 1), round=.3); make_soft_box("Teacher_Chair_Back", (-9.2, 10.47, .86), (.48, .08, .56), (0.20, 0.20, 0.22, 1), round=.3); make_cyl("Teacher_Chair_Post", (-9.2, 10.2, .26), .03, .38, STEEL, segments=10); [rod(f"Teacher_Chair_Foot_{k}", (-9.2, 10.2, .09), (-9.2 + math.cos(k * 1.257) * .28, 10.2 + math.sin(k * 1.257) * .28, .04), .022, (0.2, 0.2, 0.2, 1)) for k in range(5)]
    for i in range(3): bx(f"Teacher_Papers_{i}", -9.1 + .28 * i, -8.87 + .28 * i, 9.15, 9.45, .78, .81 + .025 * (i % 2), (0.92, 0.90, 0.84, 1))
    make_cyl("Flower_Pen", (-8.35, 9.6, .86), .012, .16, (0.4, 0.6, 0.3, 1), segments=6); make_cyl("Flower_Pen_Cup", (-8.35, 9.6, .83), .04, .10, (0.3, 0.4, 0.6, 1), segments=12); ball("Flower_Pen_Flower", -8.35, 9.6, .96, .035, (0.94, 0.52, 0.16, 1))
    bx("File_Cabinet", -11.3, -10.8, 9.9, 10.5, 0, 1.32, (0.72, 0.66, 0.54, 1)); [bx(f"File_Drawer_{i}", -10.8, -10.785, 9.94, 10.46, .05 + .32 * i, .33 + .32 * i, (0.78, 0.72, 0.60, 1)) for i in range(4)]; plant("Class_Plant", -11.05, 10.2, 1.32, .55, .22, seed=1)
    table("Side_Table", -6.0, 10.35, 1.8, .55, .74, MAPLE)
    for i in range(3): bx(f"Low_Shelf_{i}_Top", CX0, CX0 + .34, 2.0 + 2.4 * i, 4.3 + 2.4 * i, .78, .81, MAPLE); bx(f"Low_Shelf_{i}_Bottom", CX0, CX0 + .34, 2.0 + 2.4 * i, 4.3 + 2.4 * i, .03, .07, MAPLE); bx(f"Low_Shelf_{i}_Mid", CX0, CX0 + .33, 2.0 + 2.4 * i, 4.3 + 2.4 * i, .41, .44, MAPLE); [bx(f"Low_Shelf_{i}_Side{k}", CX0, CX0 + .34, 2.0 + 2.4 * i + 2.26 * k, 2.04 + 2.4 * i + 2.26 * k, 0, .78, MAPLE) for k in (0, 1)]; [books(f"Low_Books_{i}{r}", CX0 + .02, CX0 + .30, 2.08 + 2.4 * i, 4.22 + 2.4 * i, z, i * 3 + r, "Y", .30) for r, z in enumerate((.07, .44))]
    plant("Sill_Plant", CX0 + .17, 4.7 + .1, .81, .42, .2, seed=3); plant("Sill_Plant_B", CX0 + .17, 7.0, .81, .36, .18, seed=4)
    bookcase("Class_Library", "E", CX1, 10.95 - .95, 10.95, 2.0, (0.46, 0.34, 0.24, 1), shelves=5, seed=5); 
    for r in range(4):
        for i in range(6): desk(f"Desk_{r}{i}", -10.1 + 1.36 * i + (.12 if i > 2 else 0), 2.75 + 1.55 * r, .03 * ((r * 3 + i) % 3 - 1))
    # the duck on its thread, its words hanging from it; the projector
    rod("Duck_Thread", (-4.4, 8.4, H), (-4.4, 8.4, 2.62), .004, (0.8, 0.8, 0.8, 1)); make_soft_box("Duck_Body", (-4.4, 8.4, 2.50), (.27, .20, .17), (0.95, 0.80, 0.20, 1), round=.8); ball("Duck_Head", -4.50, 8.4, 2.64, .085, (0.95, 0.80, 0.20, 1)); make_rot_box("Duck_Bill", (-4.60, 8.4, 2.625), (.08, .06, .025), (0.92, 0.50, 0.14, 1))
    for i in range(3): rod(f"Duck_Word_Thread_{i}", (-4.5 + .1 * i, 8.4, 2.43), (-4.5 + .1 * i, 8.4, 2.24 - .06 * i), .004, (0.8, 0.8, 0.8, 1)); make_rot_box(f"Duck_Word_{i}", (-4.5 + .1 * i, 8.4, 2.18 - .07 * i), (.20, .012, .08), (0.94, 0.92, 0.86, 1), yaw=.3 * (i - 1))
    make_cyl("Projector_Post", (-6.4, 6.6, 2.88), .025, .44, (0.3, 0.3, 0.3, 1), segments=8); make_soft_box("Projector", (-6.4, 6.6, 2.62), (.34, .30, .12), (0.30, 0.30, 0.32, 1), round=.15); make_cyl("Projector_Lens", (-6.4, 6.77, 2.62), .045, .05, (0.5, 0.6, 0.7, 1), axis="Y", segments=14)
    for i, (x, y) in enumerate(((-7.38, 4.3), (-4.54, 7.4), (-8.74, 7.4), (-4.54, 2.75))): make_rot_box(f"Desk_Book_{i}", (x + .08, y - .02, .765), (.36, .26, .03), SPINES[i * 2], yaw=.2); 


def lab():
    wins = [(3.2, 1.35, 2.6, 2.2), (6.0, 1.35, 2.6, 2.2), (8.8, 1.35, 2.6, 2.2)]
    room("Lab", LX0, LX1, LY0, LY1, H, WALL, CARPET, CEIL, {"E": wins, "W": [(2.2, 0, 2.12, .95), (4.0, 1.05, 2.15, 1.5)]}, base=BASE); speckle("Lab_Carpet", LX0, LX1, LY0, LY1, 2); ceiling("Lab_Ceiling", LX0, LX1, LY0, LY1, [(x, y) for x in (3.6, 6.6, 9.6) for y in (2.8, 5.8, 8.8)])
    for i, (c, a, b, w) in enumerate(wins): window(f"Lab_Win_{i}", "E", LX1, c, a, b, w, FRAMEC, cols=2, rows=1, casing=.05, sill=.10)
    door("Lab_Door", "W", LX0, 2.2, DOORC, w=.95, h=2.12, panels=False); flat("Lab_Door_Lite", "W", LX0, 1.85, 2.05, -.052, -.03, 1.2, 1.9, (0.62, 0.70, 0.74, 1)); window("Lab_HallWindow", "W", LX0, 4.0, 1.05, 2.15, 1.5, FRAMEC, cols=2, rows=1, casing=.05, sill=.05)
    k = 0
    def bench(nm, x0, x1, y0, y1): bx(f"{nm}_Top", x0, x1, y0, y1, .70, .735, MAPLE); [bx(f"{nm}_Leg_{i}", *a, 0, .70, STEEL) for i, a in enumerate(((x0 + .05, x0 + .11, y0 + .06, y1 - .06), (x1 - .11, x1 - .05, y0 + .06, y1 - .06), ((x0 + x1) / 2 - .03, (x0 + x1) / 2 + .03, y0 + .06, y1 - .06)))] if x1 - x0 > y1 - y0 else [bx(f"{nm}_Leg_{i}", x0 + .06, x1 - .06, y - .03, y + .03, 0, .70, STEEL) for i, y in enumerate((y0 + .08, (y0 + y1) / 2, y1 - .08))]
    # machines all along the east wall, and three double rows of them down the room
    bench("Lab_Bench_E", LX1 - .78, LX1, 1.5, 10.6)
    for i in range(7): y = 2.15 + 1.28 * i; computer(f"Lab_PC_E{i}", LX1 - .38, y, .735, -math.pi / 2, i != 4); school_chair(f"Lab_Chair_E{i}", LX1 - 1.18, y + (.12 if i % 3 == 1 else 0), math.pi / 2 + .1 * (i % 3 - 1), (0.26, 0.40, 0.50, 1))
    for r, y in enumerate((4.2, 6.6, 9.0)):
        bench(f"Lab_Bench_{r}", 3.7, 9.0, y - .78, y + .78); bx(f"Lab_Bench_{r}_Screen", 3.75, 8.95, y - .015, y + .015, .735, 1.02, (0.44, 0.40, 0.52, 1))
        for i in range(4):
            x = 4.4 + 1.3 * i
            computer(f"Lab_PC_{r}{i}S", x, y - .34, .735, 0.0, (r + i) % 5 != 3); school_chair(f"Lab_Chair_{r}{i}S", x + .05 * (i % 2), y - 1.12, .1 * (i % 3 - 1) + math.pi, (0.26, 0.40, 0.50, 1))
            computer(f"Lab_PC_{r}{i}N", x, y + .34, .735, math.pi, (r + i) % 4 != 1); school_chair(f"Lab_Chair_{r}{i}N", x - .05 * (i % 2), y + 1.12, .1 * ((i + r) % 3 - 1), (0.26, 0.40, 0.50, 1))
    # the front wall (south): a board, a printer, his own desk; the signs that hang over the children
    flat("Lab_Board", "S", LY0, 4.6, 8.0, 0, .03, .95, 2.15, (0.95, 0.95, 0.94, 1)); [flat(f"Lab_Board_Rim_{i}", "S", LY0, 4.55, 8.05, 0, .06, z, z + .05, STEEL) for i, z in enumerate((.90, 2.15))]
    table("Lab_Printer_Table", 9.9, 1.42, 1.1, .7, .72, MAPLE); make_soft_box("Lab_Printer", (9.9, 1.42, .90), (.50, .44, .34), BEIGE, round=.12); bx("Lab_Recycling_Bin", 8.6, 9.0, 1.15, 1.55, 0, .62, (0.22, 0.38, 0.60, 1)); table("Lab_Front_Desk", 3.2, 2.9 - 1.2, 1.2, .6, .74, MAPLE)
    for i, (x, y) in enumerate(((5.05, 4.2), (6.35, 6.6), (7.65, 9.0))):
        make_rot_box(f"Lab_Sign_{i}", (x, y, 2.42), (1.25, .02, .36), (0.94, 0.86, 0.46, 1) if i % 2 else (0.60, 0.76, 0.84, 1)); [rod(f"Lab_Sign_{i}_String{k:+d}", (x + k * .5, y, 2.6), (x + k * .5, y, H), .004, (0.8, 0.8, 0.8, 1)) for k in (-1, 1)]
    for i in range(8): poster(f"Lab_Poster_N{i}", "N", LY1, 2.6 + 1.15 * i, 1.85, .72, .92, i)
    for i in range(6): poster(f"Lab_Poster_W{i}", "W", LX0, 5.4 + .92 * i, 1.8, .62, .82, i + 2)
    make_cyl("Lab_Clock", (3.2, LY0 + .035, 2.5), .18, .07, (0.9, 0.9, 0.88, 1), axis="Y", segments=24); bx("Lab_Backpack_Row", 1.9, 2.25, 8.2, 10.6, 0, .06, MAPLE); [make_soft_box(f"Lab_Backpack_{i}", (2.12, 8.5 + .55 * i, .27), (.26, .36, .42), POSTERS[i % 6], round=.35) for i in range(4)]


def hallway():
    y0, y1 = -3.0, 19.0; T = (0.76, 0.74, 0.68, 1); HX = 1.6
    bx("Hall_Floor", -HX, HX, y0, y1, -.12, 0, T); [bx(f"Hall_Floor_Stock_{i}", -HX, HX, y0 + i, y0 + i + .5, 0, .003, shade(T, .88), chamfer=0) for i in range(22)]; bx("Hall_Ceiling", -HX - .2, HX + .2, y0, y1, H, H + .12, CEIL); [bx(f"Hall_Lamp_{i}", -.3, .3, y0 + 1.5 + 3 * i, y0 + 2.7 + 3 * i, H - .035, H, LAMP) for i in range(7)]
    for k in (-1, 1):
        for i, (a, b) in enumerate(((y0, .8), (11.2, y1))): bx(f"Hall_Wall_{k:+d}{i}", k * HX if k > 0 else -HX - .2, HX + .2 if k > 0 else -HX, a, b, 0, H, WALL)
        for i, (a, n) in enumerate(((-2.8, 11), (5.6, 13) if k < 0 else (5.6, 13), (11.4, 9))):       # lockers down both sides
            for j in range(n):
                y = a + .33 * j; u0, u1 = (HX - .34, HX - .0) if k > 0 else (-HX, -HX + .34)
                if i == 1: u0, u1 = (HX - .30, HX) if k > 0 else (-HX, -HX + .30)
                bx(f"Locker_{k:+d}{i}_{j}", u0, u1, y + .005, y + .325, .10, 1.88, (0.42, 0.52, 0.62, 1) if (j // 4) % 2 else (0.46, 0.56, 0.66, 1)); f = HX - .345 if k > 0 else -HX + .345; f = f + (.04 if i == 1 else 0) * k
                for z in (1.60, 1.66, 1.72): bx(f"Locker_{k:+d}{i}_{j}_Vent{z}", f - .006, f + .006, y + .09, y + .24, z, z + .02, (0.28, 0.34, 0.42, 1))
                bx(f"Locker_{k:+d}{i}_{j}_Handle", f - .012, f + .012, y + .25, y + .28, 1.0, 1.14, STEEL)
            bx(f"Locker_{k:+d}{i}_Kick", (HX - .30) if k > 0 else -HX, HX if k > 0 else -HX + .30, a, a + .33 * n, 0, .10, (0.3, 0.3, 0.32, 1)); bx(f"Locker_{k:+d}{i}_Top", (HX - .34) if k > 0 else -HX, HX if k > 0 else -HX + .34, a, a + .33 * n, 1.88, 1.93, (0.42, 0.52, 0.62, 1))
    # the south end: the plate metal doors out; the north end: the lonely flight of stairs
    bx("Hall_EndWall_S", -HX - .2, HX + .2, y0 - .2, y0, 0, H, WALL)
    for k in (-1, 1): flat(f"Hall_ExitDoor_{k:+d}", "S", y0, .02 if k > 0 else -.95, .95 if k > 0 else -.02, 0, .05, 0, 2.15, (0.50, 0.53, 0.56, 1)); flat(f"Hall_ExitLite_{k:+d}", "S", y0, .3 if k > 0 else -.55, .55 if k > 0 else -.3, .05, .06, 1.1, 1.8, (0.66, 0.74, 0.78, 1)); flat(f"Hall_ExitBar_{k:+d}", "S", y0, .12 if k > 0 else -.85, .85 if k > 0 else -.12, .05, .11, .95, 1.03, STEEL)
    n = 12
    for i in range(n): bx(f"Hall_Stair_{i}", -HX, HX, 14.6 + .30 * i, y1, .17 * i, .17 * (i + 1), (0.60, 0.58, 0.54, 1) if i % 2 else (0.64, 0.62, 0.58, 1))
    for x in (-HX + .08, HX - .08): beam(f"Hall_Stair_Rail_{x}", (x, 14.6, 1.05), (x, 18.2, 3.05), .05, .05, STEEL)
    bx("Hall_EndWall_N", -HX - .2, HX + .2, y1, y1 + .2, 0, H + 1.0, WALL)
    bx("Yard_Ground", -60, 60, -40, 60, -.4, -.14, (0.44, 0.50, 0.30, 1))
    for i, (x, y) in enumerate(((-18, 3), (-21, 8), (-17, 12), (18, 4), (21, 9), (-26, 1), (25, 13))): tree(f"Yard_Tree_{i}", x, y, 7 + i % 3, 3, z=-.2, col=(0.36, 0.48, 0.24, 1), seed=i)


def main():
    clear_scene(); classroom(); lab(); hallway(); out("skills_lab")


if __name__ == "__main__": main()
