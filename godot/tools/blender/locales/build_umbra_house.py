"""The brothers' house, the five sitting around — vol 5 prologue, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol5_prelude_arcana_ep01_umbra.json:
  8  "In the beginning there were five of us, sitting around with far too much time
      on our hands, brainstorming, shooting the shit, lots of games"
  11 "My brother, Niles … was now having to bunk it with me."
  13 "a casual remark Martin made over a very late round of smoke and scotch"
  15 "Reading a book, poking around on the tubes"
  24 "We laughed and drank more, far more than we possibly should have"
So: a front room late at night with five seats round one low table, the bottle,
five glasses, smoke, games on a shelf, books, and Niles's blankets on the sofa.
Laid out after the painting the scene shows (vol5_prelude_ep01_umbra.jpg): shelves
left, a red leather chair, the lamp, the sofa under dark windows, two wooden
chairs with their backs to us. The text calls it bunking with a brother, and
names no city; the lit blocks outside are the painting's.
Room x -4.0..4.0, y 0..6.8, 2.9 m high.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_lathe, make_soft_box, make_tube, make_blob
from _props.furniture import make_sofa, make_chair
from _props.stage_kit import *

WALL, FLOOR, CEIL, TRIM, WOOD, WOOD_DK = (0.52, 0.42, 0.30, 1), (0.36, 0.25, 0.17, 1), (0.60, 0.52, 0.40, 1), (0.32, 0.23, 0.16, 1), (0.46, 0.30, 0.18, 1), (0.28, 0.19, 0.12, 1)
LEATHER, OLIVE, PLAID, AMBER = (0.44, 0.18, 0.11, 1), (0.36, 0.35, 0.24, 1), (0.48, 0.24, 0.20, 1), (0.78, 0.46, 0.16, .8)
X, D, H = 4.0, 6.8, 2.9


def main():
    clear_scene(); rnd = random.Random(1)
    wins = [(.55, .85, 2.35, 1.25), (2.0, .85, 2.35, 1.25), (3.35, .85, 2.35, .95)]
    room("Room", -X, X, 0, D, H, WALL, FLOOR, CEIL, {"N": wins, "S": [(2.6, 0, 2.1, 1.0)], "E": [(1.2, 0, 2.1, 1.5)]}, base=TRIM, boards=.12, seam=(.24, .16, .11, 1))
    for i, (c, a, b, w) in enumerate(wins): window(f"Win_{i}", "N", D, c, a, b, w, TRIM, cols=1, rows=2)
    radiator("Radiator", "E", X, 4.6, 5.6, (0.60, 0.54, 0.44, 1), .62); door("Front_Door", "S", 0, 2.6, (0.36, 0.25, 0.18, 1), w=1.0, h=2.1)
    # the shelves: the whole west wall, books above, the games they have been through below
    bookcase("Shelves_A", "W", -X, 3.45, 4.95, 2.3, WOOD_DK, shelves=6, seed=1); bookcase("Shelves_B", "W", -X, 5.0, 6.5, 2.3, WOOD_DK, shelves=6, seed=2); bookcase("Shelves_C", "W", -X, 1.2, 2.7, 1.15, WOOD_DK, shelves=2, seed=9, filled=0)
    for r, z in enumerate((.12, .65)):
        for i in range(5): z1 = z + .035 + .062 * i; bx(f"Game_Box_{r}{i}", -X + .05, -X + .29, 1.3 + .02 * (i % 3), 1.75 + .02 * (i % 2), z1, z1 + .058, SPINES[(r * 3 + i) % 10]); bx(f"Game_Box_B{r}{i}", -X + .05, -X + .29, 1.95 + .03 * (i % 2), 2.5, z1, z1 + .058, SPINES[(r * 5 + i + 4) % 10])
    plant("Shelf_Plant", -X + .18, 1.6, 1.19, .55, .28, trail=True, seed=1); plant("Shelf_Plant_B", -X + .2, 6.0, 2.34, .45, .30, trail=True, seed=2); bx("Record_Player", -X + .03, -X + .33, 2.05, 2.5, 1.19, 1.31, (0.20, 0.18, 0.17, 1)); make_cyl("Record", (-X + .18, 2.24, 1.32), .13, .015, (0.1, 0.1, 0.1, 1), segments=22)
    # five seats round one low table: the leather chair, the sofa (two of them, or Niles asleep), two wooden chairs, a stool of cushions
    table("Low_Table", .25, 3.75, 1.5, .95, .44, WOOD, leg=.08, top=.05, inset=.08); bx("Low_Table_Shelf", -.42, .92, 3.36, 4.14, .14, .17, WOOD_DK)
    def tub(nm, x, y, yaw):
        c, s = math.cos(yaw), math.sin(yaw); P = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z); B = lambda n, u, v, z, a, b, h, **k: make_soft_box(f"{nm}_{n}", P(u, v, z), (a, b, h), LEATHER, yaw=yaw, **k)
        B("Base", 0, 0, .22, .86, .84, .24, round=.15); B("Seat", 0, -.06, .40, .56, .70, .18, round=.3, puff=.15); B("Back", 0, .34, .66, .66, .22, .66, round=.35); [B(f"Arm{k:+d}", k * .37, -.04, .46, .20, .80, .34, round=.4) for k in (-1, 1)]; [make_cyl(f"{nm}_Foot_{u}{v}", P(u, v, .05), .03, .10, WOOD_DK, segments=8) for u in (-.34, .34) for v in (-.32, .34)]
    tub("Leather_Chair", -1.75, 5.15, .75); make_soft_box("Leather_Chair_Throw", (-2.08, 5.42, .86), (.62, .34, .30), PLAID, yaw=.75, round=.5, puff=.2)
    make_sofa("Sofa", 1.45, 6.05, back="+Y", w=2.7, d=1.0, seats=2, color=OLIVE, pillows=((0.58, 0.28, 0.18, 1),)); make_soft_box("Niles_Blanket", (2.18, 5.80, .52), (.95, .62, .14), (0.30, 0.36, 0.36, 1), yaw=.15, round=.6, puff=.4); make_soft_box("Niles_Blanket_Fall", (2.30, 5.50, .30), (.55, .08, .42), (0.30, 0.36, 0.36, 1), round=.5); make_soft_box("Niles_Pillow", (2.40, 6.02, .52), (.40, .58, .13), (0.74, 0.70, 0.62, 1), yaw=.2, round=.5, puff=.2)
    armchair("Wood_Chair", -1.25, 2.45, 2.45, (0.24, 0.22, 0.20, 1), WOOD, w=.76); make_soft_box("Wood_Chair_Throw", (-1.46, 2.20, .86), (.70, .22, .34), PLAID, yaw=2.45, round=.5); make_chair("Kitchen_Chair", 1.75, 2.62, yaw=.62, wood=WOOD, seat_h=.46, w=.46); make_soft_box("Floor_Cushion", (2.55, 4.05, .14), (.72, .72, .26), (0.50, 0.32, 0.20, 1), yaw=.3, round=.45, puff=.15)
    # on the table: the scotch, five glasses, the ashtray, cards and a board, a phone book of theories
    bottle("Scotch", .02, 3.95, .44, (0.42, 0.22, 0.08, 1), h=.30, r=.05); bx("Scotch_Label", -.03, .07, 3.895, 3.90, .50, .60, (0.82, 0.74, 0.54, 1))
    for i, (x, y) in enumerate(((-.36, 3.98), (-.30, 3.45), (.52, 3.42), (.86, 3.72), (.62, 4.08))): tumbler(f"Glass_{i}", x, y, .44, (0.84, 0.80, 0.72, .5), h=.095, r=.042); make_cyl(f"Glass_{i}_Scotch", (x, y, .462), .034, .036, AMBER, segments=10)
    make_lathe("Ashtray", (.28, 3.72, .44), [(0, 0), (.09, 0), (.105, .035), (.085, .035), (.07, .012), (0, .012)], (0.34, 0.30, 0.28, 1), segments=18); [rod(f"Cigarette_{i}", (.28 + .02 * math.cos(i * 1.9), 3.72 + .02 * math.sin(i * 1.9), .455), (.28 + .095 * math.cos(i * 1.9), 3.72 + .095 * math.sin(i * 1.9), .485), .005, (0.90, 0.86, 0.76, 1), 5) for i in range(5)]
    make_rot_box("Table_Book", (.70, 3.90, .46), (.26, .19, .04), SPINES[3], yaw=.3); make_rot_box("Table_Book_B", (.69, 3.89, .495), (.22, .16, .03), SPINES[0], yaw=.1); [make_rot_box(f"Card_{i}", (-.12 + .07 * i, 3.50 + .02 * (i % 3), .444 + .003 * i), (.063, .088, .004), (0.88, 0.84, 0.74, 1), yaw=.5 * i) for i in range(6)]; bx("Lighter", .40, .44, 3.80, 3.87, .44, .455, (0.70, 0.70, 0.70, 1))
    # the lamp, the end table, the rug, pictures, the hall and the kitchen seen through the opening
    bx("End_Table", -.75, -.25, 5.95, 6.45, 0, .58, WOOD_DK); table_lamp("Lamp", -.50, 6.20, .58, .72, (0.96, 0.78, 0.46, 1), (0.50, 0.36, 0.22, 1)); plant("End_Plant", -1.05, 6.35, 0, 1.15, .36, seed=6); [make_rot_box(f"End_Book_{i}", (-.38, 6.02, .595 + .034 * i), (.20, .14, .032), SPINES[i + 4], yaw=.2 * i) for i in range(2)]
    rug("Rug", -2.3, 2.6, 2.15, 5.55, (0.50, 0.22, 0.15, 1), (0.26, 0.15, 0.13, 1)); [bx(f"Rug_Band_{i}", a, b, c, d, .018, .022, (0.62, 0.44, 0.26, 1)) for i, (a, b, c, d) in enumerate(((-1.95, 2.25, 2.48, 2.56), (-1.95, 2.25, 5.14, 5.22), (-1.95, -1.87, 2.48, 5.22), (2.17, 2.25, 2.48, 5.22)))]
    frame("Picture_N", "N", D, -1.85, 1.95, .62, .85, WOOD_DK, (0.40, 0.32, 0.22, 1)); frame("Picture_N2", "N", D, -.55, 2.05, .75, .5, WOOD_DK, (0.44, 0.36, 0.26, 1)); frame("Picture_E", "E", X, 3.2, 1.75, .7, .9, WOOD_DK, (0.36, 0.30, 0.24, 1)); frame("Picture_E2", "E", X, 4.0, 1.7, .5, .6, WOOD_DK, (0.42, 0.34, 0.26, 1)); frame("Picture_S", "S", 0, -.6, 1.75, 1.0, .7, WOOD_DK, (0.40, 0.33, 0.26, 1))
    table("Computer_Desk", -2.4, .45, 1.4, .66, .75, WOOD); make_rot_box("Computer_Screen_Case", (-2.4, .28, 1.05), (.52, .05, .36), (0.14, 0.14, 0.15, 1)); make_rot_box("Computer_Screen", (-2.4, .31, 1.06), (.47, .012, .30), (0.40, 0.50, 0.60, 1)); bx("Computer_Foot", -2.5, -2.3, .20, .38, .75, .88, (0.14, 0.14, 0.15, 1)); bx("Computer_Keys", -2.62, -2.2, .52, .66, .75, .775, (0.18, 0.18, 0.2, 1)); make_chair("Desk_Chair", -2.35, 1.12, yaw=math.pi + .3, wood=WOOD_DK); [make_rot_box(f"Desk_Papers_{i}", (-1.92 + .02 * i, .45, .757 + .012 * i), (.22, .30, .011), (0.84, 0.80, 0.70, 1), yaw=.1 * i) for i in range(4)]
    make_tube("Coat_Stand", [(3.6, .5, 0), (3.6, .5, 1.8)], .024, WOOD_DK, segments=8); make_cyl("Coat_Stand_Foot", (3.6, .5, .02), .22, .04, WOOD_DK, segments=14); [make_soft_box(f"Coat_{i}", (3.6 + .13 * math.cos(i * 2.1), .5 + .13 * math.sin(i * 2.1), 1.28), (.30, .20, .85), c, yaw=i * 2.1 + 1.57, round=.45) for i, c in enumerate(((0.26, 0.28, 0.32, 1), (0.42, 0.34, 0.24, 1), (0.32, 0.24, 0.22, 1)))]
    # Martin's duffel, Yves's suitcase by the door
    make_soft_box("Duffel", (1.35, .42, .19), (.95, .40, .36), (0.36, 0.36, 0.24, 1), round=.45); make_rot_box("Suitcase", (.55, .22, .33), (.48, .20, .64), (0.24, 0.26, 0.30, 1), roll=-.08)
    room("Kitchen", X + .2, X + 3.4, -.4, 3.0, H, shade(WALL, 1.2), (0.44, 0.38, 0.30, 1), CEIL, {}, base=TRIM, t=.1, skip="W"); bx("Kitchen_Counter", X + 2.7, X + 3.4, -.4, 3.0, 0, .9, (0.50, 0.42, 0.32, 1)); bx("Kitchen_Counter_Top", X + 2.66, X + 3.4, -.4, 3.0, .9, .94, (0.62, 0.56, 0.46, 1)); bx("Kitchen_Upper", X + 3.0, X + 3.4, -.4, 3.0, 1.55, 2.3, (0.50, 0.42, 0.32, 1)); bx("Kitchen_Fridge", X + 1.1, X + 1.85, 2.3, 3.0, 0, 1.75, (0.72, 0.68, 0.60, 1)); [bottle(f"Kitchen_Empty_{i}", X + 2.95 + .08 * (i % 2), .6 + .16 * i, .94, [(0.24, 0.30, 0.16, 1), (0.42, 0.24, 0.10, 1)][i % 2], h=.28, r=.036) for i in range(6)]
    for nm, a in (("A", (.36, .45)), ("B", (1.95, 2.04))): flat(f"Opening_Case_{nm}", "E", X, *a, 0, .03, 0, 2.2, TRIM)
    flat("Opening_Case_T", "E", X, .45, 1.95, 0, .03, 2.1, 2.2, TRIM); make_cyl("Ceiling_Rose", (.2, 3.6, H - .03), .22, .06, CEIL, segments=20)
    flat("Picture_Rail_W", "W", -X, 0, D, 0, .025, 2.5, 2.55, TRIM); flat("Picture_Rail_N", "N", D, -X, X, 0, .025, 2.5, 2.55, TRIM); flat("Picture_Rail_E", "E", X, 2.1, D, 0, .025, 2.5, 2.55, TRIM); flat("Picture_Rail_S", "S", 0, -X, X, 0, .025, 2.5, 2.55, TRIM)
    skyline("Blocks", -40, 44, D + 18, D + 24, seed=41, hmin=12, hmax=26, col=(0.24, 0.21, 0.24, 1), z=-10, step=7, lit=(0.86, 0.64, 0.32, 1)); bx("Street", -70, 70, D + 1, D + 60, -10.2, -10, (0.18, 0.18, 0.2, 1))
    out("umbra_house", gamma=.65)


if __name__ == "__main__": main()
