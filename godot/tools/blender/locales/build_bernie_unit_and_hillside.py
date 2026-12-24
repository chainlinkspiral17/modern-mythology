"""Bernie's public housing unit, and Liza's hillside lawn — vol 5 prologue, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. "This fall": autumn. Built
from vol5_prelude_arcana_ep08_autumn_crop.json:
  10 "her public housing unit … the small living space, or fiddle with her decade
      plus personal computer to keep it just barely relevant"
  11 "Bernie kept plants as pets, made her own minimal collage textured fabric
      artworks … She aspired to quilting"
  12 "she was instead enjoying a book series introduced to her by a visiting author"
  13 "Little Ron was currently shacked up with Liza … he enjoyed riding around his
      electric lawn mower on her hillside property"
  14 "Little Ron with his computer, which was maybe two years newer than Bernie’s"
The unit is laid out after the painting the scene shows
(vol5_prelude_ep08_autumn_crop.jpg): the old computer on its desk at the left,
the window on red trees and brick, the easy chair, the fabric pictures, the green
sofa, plants on every ledge. There is no painting of the hillside.

Two places in one file, far apart: the unit x -3.2..3.2, y 0..6.6 on an upper
floor (its street is at z -6); the hill round (200, 0). Two plans:
v5p_bernie_unit and v5p_liza_hillside.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_lathe, make_soft_box, make_tube, make_blob, make_prism, make_gable
from _props.furniture import make_sofa, make_chair
from _props.stage_kit import *

WALL, FLOOR, CEIL, TRIM, WOOD, WOOD_DK = (0.88, 0.84, 0.75, 1), (0.58, 0.44, 0.30, 1), (0.92, 0.90, 0.85, 1), (0.90, 0.88, 0.82, 1), (0.54, 0.36, 0.22, 1), (0.34, 0.23, 0.15, 1)
CLOTH = [(0.70, 0.32, 0.18, 1), (0.30, 0.36, 0.26, 1), (0.84, 0.74, 0.56, 1), (0.28, 0.32, 0.40, 1), (0.56, 0.22, 0.20, 1), (0.76, 0.56, 0.28, 1), (0.50, 0.44, 0.38, 1)]
X, D, H = 3.2, 6.6, 2.55


def fabric(name, side, at, u0, u1, z0, z1, pieces, ground, rod_=True):
    """one of her pictures: cloth on cloth, hung from a stick"""
    flat(f"{name}_Ground", side, at, u0, u1, .012, .032, z0, z1, ground)
    for i, (a, b, c, d, col) in enumerate(pieces): flat(f"{name}_Piece_{i}", side, at, u0 + (u1 - u0) * a, u0 + (u1 - u0) * b, .032, .042, z0 + (z1 - z0) * c, z0 + (z1 - z0) * d, col)
    if rod_: flat(f"{name}_Stick", side, at, u0 - .06, u1 + .06, .015, .04, z1 - .01, z1 + .02, WOOD_DK)


def unit():
    room("Unit", -X, X, 0, D, H, WALL, FLOOR, CEIL, {"N": [(-1.15, .80, 2.2, 1.9)], "S": [(2.2, 0, 2.05, .92), (.2, 0, 2.05, .85)]}, base=TRIM, boards=.0)
    for i in range(7):
        for j in range(7):
            if (i + j) % 2: bx(f"Unit_Floor_Stock_{i}{j}", -X + .9143 * i, -X + .9143 * (i + 1), .943 * j, .943 * (j + 1), 0, .003, shade(FLOOR, .93), chamfer=0)
    window("Win", "N", D, -1.15, .80, 2.2, 1.9, (0.30, 0.27, 0.25, 1), cols=2, rows=2, sill=.26); C = (0.90, 0.86, 0.72, 1); curtain("Curtain_W", "N", D, -2.55, -2.05, .12, 2.38, C, folds=5); curtain("Curtain_E", "N", D, -.22, .18, .12, 2.38, C, folds=4); flat("Curtain_Rod", "N", D, -2.7, .35, .08, .11, 2.38, 2.41, WOOD_DK)
    radiator("Radiator", "N", D, -1.95, -.35, (0.84, 0.81, 0.74, 1), .60)
    # the desk and the old computer, along the west wall
    bx("Desk_Top", -X, -2.45, 3.6, 5.1, .72, .76, WOOD); bx("Desk_Side_A", -X, -2.48, 3.62, 3.66, 0, .72, WOOD); bx("Desk_Drawers", -X, -2.50, 4.60, 5.08, 0, .72, WOOD); [bx(f"Desk_Drawer_{i}", -2.50, -2.485, 4.63, 5.05, .06 + .22 * i, .26 + .22 * i, shade(WOOD, 1.15)) for i in range(3)]
    BEIGE = (0.82, 0.79, 0.70, 1); make_rot_box("Computer_Bezel", (-2.72, 4.15, 1.02), (.10, .42, .38), BEIGE); make_rot_box("Computer_Screen", (-2.665, 4.15, 1.03), (.012, .33, .26), (0.36, 0.48, 0.58, 1)); make_soft_box("Computer_Tube", (-2.90, 4.15, 1.01), (.28, .34, .30), shade(BEIGE, .92), round=.3); make_cyl("Computer_Foot", (-2.76, 4.15, .80), .13, .08, BEIGE, segments=14); bx("Computer_Tower", -3.02, -2.62, 4.55, 4.75, .76, 1.18, BEIGE); bx("Computer_Drive", -2.62, -2.61, 4.58, 4.72, 1.06, 1.11, (0.5, 0.5, 0.47, 1)); bx("Computer_Keys", -2.58, -2.46, 3.95, 4.36, .76, .785, shade(BEIGE, .9)); make_soft_box("Computer_Mouse", (-2.53, 3.82, .78), (.10, .06, .035), BEIGE, round=.4); make_cyl("Desk_Pens", (-2.98, 4.98, .82), .04, .12, CLOTH[0], segments=12)
    make_chair("Desk_Chair", -2.05, 4.15, yaw=-math.pi / 2 + math.pi, wood=WOOD, seat_col=CLOTH[4])
    bookcase("Books_W", "W", -X, 5.35, 6.35, 2.0, WOOD_DK, shelves=5, seed=2); bookcase("Books_Low", "E", X, 5.55, 6.45, .95, WOOD_DK, shelves=2, seed=6)
    # the easy chair by the window, a quilt begun over it, the book series on its table, the lamp
    armchair("Easy_Chair", .62, 5.35, -.30, (0.44, 0.38, 0.28, 1), WOOD); 
    for i in range(12): make_rot_box(f"Easy_Chair_Quilt_{i}", (.62 + .15 * (i % 4) - .16, 5.02 + .02 * (i % 4) + .17 * (i // 4) - .05, .485 + .012 * (i // 4)), (.155, .175, .025), CLOTH[(i * 3) % 7], yaw=-.30)
    make_soft_box("Easy_Chair_Quilt_Drop", (.50, 4.93, .33), (.62, .04, .34), CLOTH[5], yaw=-.30, round=.3)
    round_table("Book_Table", -.28, 5.25, .23, .56, WOOD_DK); [make_rot_box(f"Series_Book_{i}", (-.28, 5.25, .575 + .036 * i), (.21, .14, .034), CLOTH[(i + 3) % 7], yaw=.22 * i) for i in range(4)]; floor_lamp("Floor_Lamp", 1.45, 5.95, 1.55, (0.94, 0.90, 0.78, 1), WOOD_DK)
    # the green sofa on the east side with its pillows and throw; the rug; a basket of cloth
    make_sofa("Sofa", 2.68, 3.55, back="+X", w=2.2, d=.92, seats=2, color=(0.42, 0.44, 0.30, 1), pillows=(CLOTH[0], CLOTH[2]), throw=(0.76, 0.70, 0.60, 1)); rug("Rug", -1.35, 1.75, 2.1, 4.55, (0.60, 0.28, 0.20, 1), (0.36, 0.20, 0.16, 1)); [bx(f"Rug_Band_{i}", -1.2, 1.6, 2.36 + .42 * i, 2.44 + .42 * i, .018, .022, CLOTH[(i * 2 + 2) % 7]) for i in range(5)]
    table("Low_Table", .45, 3.3, 1.0, .55, .42, WOOD); make_cyl("Low_Table_Cup", (.2, 3.35, .465), .04, .09, CLOTH[2], segments=12); make_rot_box("Low_Table_Open_Book_L", (.60, 3.25, .435), (.13, .20, .02), (0.90, 0.87, 0.78, 1), yaw=.2, pitch=.06); make_rot_box("Low_Table_Open_Book_R", (.73, 3.277, .435), (.13, .20, .02), (0.90, 0.87, 0.78, 1), yaw=.2, pitch=-.06)
    make_lathe("Cloth_Basket", (1.45, 4.75, 0), [(0, 0), (.20, 0), (.26, .30), (.24, .30), (.18, .03), (0, .03)], (0.66, 0.50, 0.32, 1), segments=16); [ball(f"Cloth_Roll_{i}", 1.45 + .10 * math.cos(i * 2.1), 4.75 + .10 * math.sin(i * 2.1), .30, .11, CLOTH[i], noise=.12, seed=i) for i in range(4)]
    # her pictures
    fabric("Fabric_Sun", "N", D, .42 + .35, 1.75, 1.25, 2.32, [(0, 1, 0, .34, CLOTH[1]), (0, .62, .20, .46, CLOTH[5]), (.4, 1, .30, .52, CLOTH[3]), (.36, .70, .64, .88, CLOTH[0])], CLOTH[2]); fabric("Fabric_Leaf", "N", D, 2.15, 2.65, 1.35, 2.15, [(.46, .54, .08, .92, CLOTH[1]), (.18, .46, .30, .40, CLOTH[1]), (.54, .82, .44, .54, CLOTH[1]), (.18, .46, .58, .68, CLOTH[1]), (.54, .82, .72, .82, CLOTH[1])], (0.88, 0.82, 0.68, 1))
    quilt = [(i / 4 + .01, (i + 1) / 4 - .01, j / 5 + .01, (j + 1) / 5 - .01, CLOTH[(i * 3 + j * 2) % 7]) for i in range(4) for j in range(5)]; fabric("Fabric_Quilt", "E", X, 4.30, 5.35, 1.05, 2.35, quilt, CLOTH[6]); fabric("Fabric_Squares", "E", X, 2.55, 3.45, 1.35, 2.2, [(.08, .46, .54, .94, CLOTH[3]), (.54, .92, .08, .46, CLOTH[0]), (.54, .92, .54, .94, CLOTH[5]), (.08, .46, .08, .46, CLOTH[4])], CLOTH[2]); fabric("Fabric_Lines", "W", -X, 2.2, 3.2, 1.3, 2.15, [(0, 1, .10 + .22 * i, .20 + .22 * i, CLOTH[(i + 4) % 7]) for i in range(4)], CLOTH[2])
    # the plants she keeps as pets
    for i, (x, y, z, h, r, tr) in enumerate(((-2.75, 6.1, 2.04, .5, .32, True), (-1.75, D - .15, .80, .42, .22, False), (-1.30, D - .15, .80, .32, .17, False), (-.80, D - .15, .80, .38, .20, False), (-.42, D - .15, .80, .30, .16, True), (-2.45, 5.05 + .25, 0, .85, .34, False), (2.72, 6.15, .99, .85, .42, False), (2.85, 5.75, .99, .55, .26, True), (2.2, 5.95, 0, 1.1, .42, False), (-2.75, 2.75, 0, 1.0, .42, False), (-2.95, 3.42 + .33, .76, .40, .18, True), (2.72, 2.15, 0, .75, .34, False), (-2.2, .55, 0, .9, .38, False))): plant(f"Plant_{i}", x, y, z, h, r, seed=i, trail=tr, leaf=[(0.26, 0.42, 0.20, 1), (0.34, 0.46, 0.24, 1), (0.22, 0.36, 0.24, 1)][i % 3], pot=[(0.66, 0.38, 0.24, 1), (0.78, 0.72, 0.60, 1), (0.36, 0.42, 0.46, 1)][i % 3])
    # the kitchen corner by the door
    bx("Kitchen_Run", -X, -2.58, .95, 2.35, 0, .88, (0.80, 0.76, 0.66, 1)); bx("Kitchen_Run_Top", -X, -2.54, .92, 2.38, .88, .92, (0.62, 0.52, 0.40, 1)); [bx(f"Kitchen_Run_Door_{i}", -2.58, -2.565, 1.0 + .46 * i, 1.42 + .46 * i, .10, .82, (0.86, 0.82, 0.72, 1)) for i in range(3)]; bx("Kitchen_Upper", -X, -2.86, .95, 1.9, 1.5, 2.2, (0.80, 0.76, 0.66, 1)); make_cyl("Kettle", (-2.88, 1.3, 1.0), .09, .16, CLOTH[4], segments=16); make_cyl("Tea_Tin", (-2.95, 1.75, .99), .05, .14, CLOTH[5], segments=12)
    door("Hall_Door", "S", 0, 2.2, (0.56, 0.50, 0.42, 1), w=.92, h=2.05); door("Bed_Door", "S", 0, .2, (0.84, 0.80, 0.70, 1), w=.85, h=2.05); [flat(f"Hook_{i}", "S", 0, 1.05 + .2 * i, 1.09 + .2 * i, 0, .07, 1.62, 1.66, WOOD_DK) for i in range(3)]; make_soft_box("Sweat_Jacket", (1.07, .10, 1.28), (.36, .14, .72), (0.54, 0.54, 0.58, 1), round=.4); table("Hall_Table", -1.1, .32, .8, .38, .74, WOOD); [make_rot_box(f"Library_Book_{i}", (-1.2 + .02 * i, .32, .755 + .036 * i), (.23, .16, .034), CLOTH[(i * 2) % 7], yaw=.1 * i) for i in range(4)]
    make_cyl("Ceiling_Lamp", (0, 3.2, H - .05), .18, .10, (0.96, 0.93, 0.82, 1), segments=22)
    # outside: red and gold trees, the other blocks
    skyline("Blocks", -34, 34, D + 24, D + 29, seed=31, hmin=16, hmax=22, col=(0.56, 0.34, 0.26, 1), z=-6, step=13); bx("Grounds", -60, 60, D + .5, D + 60, -6.2, -6, (0.46, 0.48, 0.28, 1))
    for i, (x, y, h) in enumerate(((-3.6, 14.5, 10.5), (1.2, 16, 9.5), (-9, 17, 11), (6.5, 15, 10), (-6, 22, 10))): tree(f"Red_Tree_{i}", x, y, h, 3.2, z=-6, col=[(0.80, 0.44, 0.18, 1), (0.84, 0.60, 0.24, 1), (0.66, 0.30, 0.16, 1)][i % 3], seed=i)


OX, OY = 200.0, 0.0


def slope(x, y):
    """the hill, about its own middle: up to the north, a shoulder where the house stands, a dip at the foot"""
    d = max(0.0, min(1.0, (y + 26) / 44.0)); s = d * d * (3 - 2 * d); top = 9.2 * s + .5 * math.sin(x * .11 + 1) * s + .35 * math.sin(x * .23 + y * .12) * max(0, min(1, (y + 25) / 4))
    pad = max(0, 1 - max(0, max(abs(x - 9) - 8, abs(y - 17) - 6)) / 5); return top * (1 - pad) + 8.4 * pad + .10 * (1 - pad) * max(0, min(1, (y + 25) / 4)) * math.sin(x * .9) * math.sin(y * .7)


def hillside():
    P = lambda x, y, z=0.0: (OX + x, OY + y, slope(x, y) + z); LAWN = (0.52, 0.56, 0.26, 1)
    def tint(wx, wy, z):
        x, y = wx - OX, wy - OY
        if y < -21: return (0.60, 0.52, 0.30, 1)
        if -15 < x < 24 and y > -18: return shade(LAWN, 1.10 if int(y + 60) % 2 else .90) if y < 9 and (y > -9 or x < 2) else shade(LAWN, .80)      # the stripes he has mown so far
        return (0.56, 0.50, 0.28, 1)
    painted_ground("Hill", OX - 46, OX + 46, OY - 46, OY + 46, 1.0, lambda wx, wy: slope(wx - OX, wy - OY), tint, skirt=3)
    # Liza's house on its shoulder of the hill, a porch the whole way along looking down
    hz = 8.4; X0, X1, Y0, Y1 = OX + 3, OX + 15, OY + 13.5, OY + 21; SID, W = (0.86, 0.82, 0.70, 1), (0.93, 0.92, 0.88, 1)
    holes = [(OX + 5.2, .8, 2.2, 1.3), (OX + 8.2, 0, 2.1, 1.0), (OX + 10.6, .8, 2.2, 1.3), (OX + 13.2, .8, 2.2, 1.3)]
    room("Liza", X0, X1, Y0, Y1, 2.8, (0.80, 0.76, 0.68, 1), (0.5, 0.4, 0.3, 1), CEIL, {"S": holes, "W": [(OY + 17.2, .8, 2.2, 1.6)]}, z=hz + .5, ext=SID); bx("Liza_Foundation", X0 - .2, X1 + .2, Y0 - .2, Y1 + .2, hz - 1.5, hz + .4, (0.52, 0.49, 0.45, 1))
    for i, c in enumerate((5.2, 10.6, 13.2)): window(f"Liza_Win_{i}", "S", Y0, OX + c, hz + 1.3, hz + 2.7, 1.3, W); [bx(f"Liza_Shutter_{i}{k:+d}", OX + c + k * .92 - .16, OX + c + k * .92 + .16, Y0 - .25, Y0 - .2, hz + 1.25, hz + 2.75, (0.34, 0.42, 0.38, 1)) for k in (-1, 1)]
    window("Liza_Win_W", "W", X0, OY + 17.2, hz + 1.3, hz + 2.7, 1.6, W); bx("Liza_Door", OX + 7.7, OX + 8.7, Y0 - .14, Y0 - .08, hz + .5, hz + 2.6, (0.46, 0.24, 0.18, 1))
    for k in range(13): z = hz + .62 + .2 * k; [bx(f"Liza_Siding_Stock_{k}_{i}", a, b, Y0 - .212, Y0 - .198, z, z + .025, shade(SID, .84), chamfer=0) for i, (a, b) in enumerate(((X0 - .2, OX + 4.0), (OX + 6.4, OX + 7.65), (OX + 8.75, OX + 9.4), (OX + 11.8, OX + 12.0), (OX + 14.4, X1 + .2)))]
    make_prism("Liza_Roof", (OX + 9, 0, 0), [(Y0 - .6, hz + 3.3), (Y1 + .6, hz + 3.3), (Y1 + .6, hz + 3.42), ((Y0 + Y1) / 2, hz + 5.8), (Y0 - .6, hz + 3.42)], 13.4, (0.42, 0.30, 0.26, 1), axis="X"); bx("Liza_Chimney", OX + 12, OX + 12.8, OY + 17.5, OY + 18.3, hz + 4, hz + 6.8, (0.54, 0.34, 0.27, 1))
    bx("Liza_Porch", X0 - .2, X1 + .2, Y0 - 2.4, Y0 - .2, hz + .3, hz + .44, (0.60, 0.50, 0.40, 1)); make_rot_box("Liza_Porch_Roof", (OX + 9, Y0 - 1.35, hz + 2.98), (12.8, 2.5, .10), (0.42, 0.30, 0.26, 1), roll=.16); bx("Liza_Porch_Skirt", X0 - .2, X1 + .2, Y0 - 2.4, Y0 - 2.32, hz - 1.6, hz + .3, W)
    for i in range(6): x = X0 + .1 + 2.36 * i; bx(f"Liza_Porch_Post_{i}", x - .06, x + .06, Y0 - 2.36, Y0 - 2.24, hz + .44, hz + 2.75, W)
    for i in range(5):
        if i == 2: continue
        x = X0 + .1 + 2.36 * i; bx(f"Liza_Porch_Rail_{i}", x + .06, x + 2.3, Y0 - 2.34, Y0 - 2.27, hz + 1.28, hz + 1.35, W); [bx(f"Liza_Porch_Picket_Stock_{i}_{j}", x + .16 + .17 * j, x + .19 + .17 * j, Y0 - 2.32, Y0 - 2.29, hz + .44, hz + 1.28, W) for j in range(13)]
    for i in range(4): bx(f"Liza_Porch_Step_{i}", OX + 7.9, OX + 9.9, Y0 - 2.7 - .32 * i, Y0 - 2.4 - .32 * i, hz - 1.4, hz + .28 - .18 * i, (0.60, 0.50, 0.40, 1))
    for i, (x, a) in enumerate(((5.3, 0), (6.5, .1), (12.2, -.1))): make_chair(f"Liza_Porch_Chair_{i}", OX + x, Y0 - 1.0, yaw=math.pi + a, wood=W, z0=hz + .44)
    # the electric mower he rides, stopped across the slope with its stripes behind it
    mx, my = -2.5, -7.4; z0 = slope(mx, my); yaw = .0; tilt = math.atan2(slope(mx, my + 1) - slope(mx, my - 1), 2)
    def M(u, v, z): return (OX + mx + u, OY + my + v * math.cos(tilt) - z * math.sin(tilt), z0 + v * math.sin(tilt) + z * math.cos(tilt))
    RED = (0.70, 0.18, 0.14, 1); part = lambda nm, u, v, z, a, b, c, col: make_rot_box(f"Mower_{nm}", M(u, v, z), (a, b, c), col, roll=tilt)
    part("Deck", .0, 0, .24, .95, 1.10, .16, (0.22, 0.22, 0.24, 1)); part("Body", -.10, 0, .42, 1.25, .46, .18, RED); part("Hood", .55, 0, .60, .66, .52, .36, RED); part("Grille", .89, 0, .56, .03, .42, .26, (0.16, 0.16, 0.18, 1)); part("Fender", -.52, 0, .58, .62, .92, .10, RED); part("Seat", -.48, 0, .72, .42, .44, .12, (0.16, 0.16, 0.18, 1)); part("SeatBack", -.68, 0, .92, .10, .44, .36, (0.16, 0.16, 0.18, 1)); part("Battery", -.78, 0, .48, .22, .5, .22, (0.80, 0.70, 0.24, 1))
    rod("Mower_Column", M(.22, 0, .72), M(.02, 0, 1.02), .02, (0.16, 0.16, 0.18, 1)); make_tube("Mower_Wheel_Steer", [M(.02 + .12 * math.cos(t * math.tau / 16) * .5, .17 * math.sin(t * math.tau / 16), 1.02 + .12 * math.cos(t * math.tau / 16)) for t in range(17)], .016, (0.16, 0.16, 0.18, 1))
    for nm, u, r, w in (("Rear", -.52, .25, .22), ("Front", .62, .18, .15)):
        for k in (-1, 1): c = M(u, k * .50, r); make_cyl(f"Mower_Tire_{nm}{k:+d}", c, r, w, (0.12, 0.12, 0.13, 1), axis="Y", segments=18); make_cyl(f"Mower_Hub_{nm}{k:+d}", (c[0], c[1] + k * w * .52, c[2]), r * .45, .02, (0.84, 0.78, 0.40, 1), axis="Y", segments=12)
    # the shed and its cord, a rake and heaps of leaves the schoolchildren are paid for, a wheelbarrow, the fence, the trees
    sz = slope(-13, 6); bx("Shed", OX - 15, OX - 11.4, OY + 4.6, OY + 7.6, sz - 1.2, sz + 2.2, (0.56, 0.30, 0.22, 1)); make_gable("Shed_Roof", (OX - 13.2, OY + 6.1, sz + 2.75), (4.1, 3.6, 1.1), (0.40, 0.36, 0.34, 1)); bx("Shed_Door", OX - 13.8, OX - 12.4, OY + 4.54, OY + 4.6, sz - .1, sz + 1.95, (0.80, 0.76, 0.66, 1)); bx("Shed_Ramp", OX - 13.9, OX - 12.3, OY + 3.2, OY + 4.6, sz - 1.2, sz - .12, (0.52, 0.42, 0.32, 1))
    for i, (x, y, r) in enumerate(((3.5, -4.5, .95), (5.6, -2.8, .8), (7.4, -6.2, 1.0), (-8, -12, .9), (12.5, 1.5, .85), (-9.2, .5, .8))): p = P(x, y); [ball(f"Leaf_Heap_{i}_{k}", p[0] + .35 * r * math.cos(k * 2.1), p[1] + .35 * r * math.sin(k * 2.1), p[2] + .12, r * (.8 if k else 1), [(0.76, 0.42, 0.16, 1), (0.82, 0.58, 0.22, 1), (0.62, 0.28, 0.14, 1)][(i + k) % 3], squash=.42, noise=.2, seed=i * 3 + k) for k in range(3)]
    p = P(4.7, -3.9); rod("Rake_Handle", p, (p[0] + .9, p[1] + .5, p[2] + 1.35), .016, WOOD); [rod(f"Rake_Tine_{k}", (p[0], p[1], p[2] + .02), (p[0] - .22 + .02 * k, p[1] - .22 + .075 * k, p[2] + .02), .006, (0.4, 0.4, 0.4, 1), 4) for k in range(6)]
    p = P(8.9, -4.6); make_soft_box("Barrow_Tub", (p[0], p[1], p[2] + .50), (.95, .62, .32), (0.28, 0.40, 0.34, 1), round=.2); ball("Barrow_Leaves", p[0], p[1], p[2] + .66, .36, (0.80, 0.52, 0.20, 1), squash=.45, noise=.2, seed=4); make_cyl("Barrow_Wheel", (p[0] - .62, p[1], p[2] + .19), .19, .08, (0.12, 0.12, 0.13, 1), axis="Y", segments=16); [rod(f"Barrow_Shaft_{k:+d}", (p[0] - .62, p[1] + k * .06, p[2] + .19), (p[0] + 1.0, p[1] + k * .28, p[2] + .62), .02, WOOD) for k in (-1, 1)]; [rod(f"Barrow_Leg_{k:+d}", (p[0] + .35, p[1] + k * .2, p[2] + .42), (p[0] + .4, p[1] + k * .22, p[2]), .018, (0.3, 0.3, 0.3, 1)) for k in (-1, 1)]
    for i in range(20):
        x = -22 + 2.4 * i; p, q = P(x, -20.5), P(x + 2.4, -20.5); make_box(f"Hill_Fence_Post_{i}", (p[0], p[1], p[2] + .5), (.11, .11, 1.3), (0.60, 0.52, 0.42, 1)); [beam(f"Hill_Fence_Rail_{i}_{z}", (p[0], p[1], p[2] + z), (q[0], q[1], q[2] + z), .05, .12, (0.60, 0.52, 0.42, 1)) for z in (.42, .86)]
    for i, (x, y, h, r) in enumerate(((-6.5, 10, 9, 3.6), (-20, 13, 10, 4), (20.5, 8.5, 9, 3.6), (17, -9.5, 8, 3.1), (-18, -10, 8.5, 3.3), (1.5, 27, 11, 4.2), (12, 29, 12, 4.4), (-10, 25, 11, 4), (25, 20, 11, 4), (-28, -2, 9, 3.6), (30, -4, 9.5, 3.6), (-26, 26, 12, 4.4))): p = P(x, y); tree(f"Hill_Tree_{i}", p[0], p[1], h, r, z=p[2], col=[(0.80, 0.44, 0.16, 1), (0.84, 0.62, 0.22, 1), (0.64, 0.28, 0.15, 1), (0.56, 0.52, 0.24, 1)][i % 4], seed=i + 5)
    p = P(-1.2, 7.8); [make_box(f"Hill_Step_{i}", (OX + 8.9, OY + 9.4 - .62 * i, slope(8.9, 9.4 - .62 * i) + .02), (1.4, .60, .16), (0.62, 0.59, 0.54, 1)) for i in range(16)]
    # down in the valley: a road, the town's roofs
    bx("Valley_Road", OX - 46, OX + 46, OY - 31, OY - 27, -.5, .06, (0.40, 0.40, 0.41, 1)); rnd = random.Random(3)
    for i in range(9): x = -36 + 9 * i; y = -37 - 3 * (i % 2); c = rnd.choice([(0.80, 0.74, 0.62, 1), (0.66, 0.44, 0.34, 1), (0.74, 0.76, 0.74, 1)]); bx(f"Valley_House_{i}", OX + x - 3.4, OX + x + 3.4, OY + y - 2.6, OY + y + 2.6, -.4, 2.9, c); make_gable(f"Valley_Roof_{i}", (OX + x, OY + y, 3.75), (7.6, 6.2, 1.7), (0.40, 0.32, 0.29, 1)); [bx(f"Valley_Window_{i}{k}", OX + x - 2.2 + 1.7 * k, OX + x - 1.3 + 1.7 * k, OY + y + 2.6, OY + y + 2.64, .9, 2.0, (0.36, 0.42, 0.48, 1)) for k in range(3)]; tree(f"Valley_Tree_{i}", OX + x + 4.5, OY + y + 4.2, 6.5, 2.5, z=0, col=[(0.80, 0.48, 0.18, 1), (0.60, 0.50, 0.22, 1)][i % 2], seed=i + 40)


def main():
    clear_scene(); unit(); hillside(); out("bernie_unit_and_hillside")


if __name__ == "__main__": main()
