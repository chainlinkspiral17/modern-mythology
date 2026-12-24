"""Miriam’s house on Calle Vidrio — vol 9, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
  vol9_ch8_touch 27 "The house on Calle Vidrio is narrow and tall and full of boxes, and every
     mirror in it wears a pillowcase"; 11 "I go down the stairs counting, fourteen, and at the
     bottom I put my palm flat on the pillowcase over the hall mirror"; 37–39 the television,
     the window over the sink, "I have bought a kettle the color of a brick. I keep a dish towel
     over the television"; 44 "the box by the window marked BODAS"; 57–59 "the top shelf of the
     hall cupboard, taped shut … DESFILE … Miriam was in the kitchen, two rooms away"
  ch17 8–9 the dishcloth round the kettle, the clock in the hall, the black window over the
     sink; ch31b 9–12 "eleven mirrors and one silver tray … The long one in the hall. The round
     one over the kitchen sink … Two on the stairs, small, in gilt frames … the silver tray, on
     the sideboard in the dining room, which I covered with a tea towel"
  ch66b 20–29 the mirror by the front door "for checking a hat: the hat stand, and Miriam’s stick";
     "a drawer of the hall table"; ch66c 4 "the old mirror, big, in a wooden frame"
  ch17 42 the kitchen table and window; ch25 24 "the low stool"; ch45 66 the window "down the
     slope of the street"; ch8 9 "the corner of the rug that curls up like a tongue"
House x 0..5, y 0..11, street door south (y 0). Front (dining) room y 0..5.2, x 0..3.1 with the
hall beside it (x 3.1..5) and the stairs climbing north along the east wall; the kitchen is
y 5.4..9.2 behind a wide arch. The painting shows it as one room seen from the south-west, and
that angle is here. Its saints and hearts on the walls are the painter's: nothing in the text.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_tube, make_soft_box, make_lathe
from _props.stage_kit_c9 import *

WALL, PINK, TRIM, GRN = (0.44, 0.55, 0.50, 1), (0.62, 0.47, 0.50, 1), (0.32, 0.23, 0.18, 1), (0.28, 0.42, 0.37, 1)


def main():
    clear_scene(); H = 2.95; rnd = random.Random(7); X = 5.0
    bx("Floor", -.2, X + .2, -.2, 9.4, -.12, 0, (0.50, 0.46, 0.42, 1)); b = Batch("Floor_Tiles"); [b.box(.17 + .334 * i, 5.55 + .33 * j, 0, .32, .32, .004, (0.42, 0.33, 0.29, 1)) for i in range(15) for j in range(12) if (i + j) % 2]; b.done()
    wall("South", "S", 0, X, 0, 9.2, H, WALL, [(4.05, 0, 2.1, .95), (1.45, .75, 2.25, 1.5)], .2, TRIM); wall("West", "W", 0, X, -.2, 9.4, H, WALL, (), .2, TRIM); wall("East", "E", 0, X, -.2, 9.4, H, PINK, (), .2, TRIM); wall("North", "N", 0, X, 0, 9.2, H, WALL, [(1.75, 1.05, 2.45, 1.5), (4.35, 0, 2.05, .85)], .2, TRIM)
    bx("Arch_W", 0, .35, 5.2, 5.4, 0, H, WALL); bx("Arch_Over", .35, 3.15, 5.2, 5.4, 2.35, H, WALL); bx("Arch_Mid", 3.15, 3.40, 5.2, 5.4, 0, H, WALL); bx("Arch_OverHall", 3.40, 4.05, 5.2, 5.4, 2.15, H, WALL); [bx(f"Arch_Case{i}", *q, TRIM) for i, q in enumerate(((.33, .41, 5.17, 5.43, 0, 2.35), (3.09, 3.17, 5.17, 5.43, 0, 2.35), (.33, 3.17, 5.17, 5.43, 2.35, 2.44)))]
    bx("Partition", 3.05, 3.17, 0, 1.75, 0, H, WALL); bx("Partition_Post", 3.03, 3.19, 1.75, 1.87, 0, H, TRIM); bx("Partition_Beam", 3.03, 3.19, 1.75, 5.2, H - .26, H, TRIM)
    bx("Ceiling_A", -.2, 3.95, -.2, 9.4, H, H + .15, shade(WALL, 1.1)); bx("Ceiling_B", 3.95, X + .2, -.2, 1.85, H, H + .15, shade(WALL, 1.1)); bx("Ceiling_C", 3.95, X + .2, 6.1, 9.4, H, H + .15, shade(WALL, 1.1)); [bx(f"Beam{i}", 0, 3.05, .9 + 1.25 * i, 1.02 + 1.25 * i, H - .14, H, TRIM) for i in range(4)]
    # the stairwell above, fourteen steps, two small mirrors
    bx("Well_E", X, X + .2, 1.6, 6.4, H, 5.6, PINK); bx("Well_W", 3.75, 3.95, 1.6, 6.4, H + .15, 5.6, WALL); bx("Well_S", 3.75, X + .2, 1.65, 1.85, H + .15, 5.6, WALL); bx("Well_N", 3.75, X + .2, 6.9, 7.1, H + .15, 5.6, WALL); bx("Well_Top", 3.75, X + .2, 1.6, 7.1, 5.6, 5.72, WALL); bx("Well_Landing", 3.95, X, 6.1, 6.9, H, H + .15, WOOD)
    g, r = .27, (H + .15) / 14
    for i in range(14): y = 2.10 + g * i; bx(f"Stair_Tread{i}", 4.05, X, y - .03, y + g, r * (i + 1) - .04, r * (i + 1), WOOD); bx(f"Stair_Riser{i}", 4.08, X, y, y + .025, r * i, r * (i + 1) - .04, shade(WOOD, .75)); bx(f"Stair_Side{i}", 4.05, 4.10, y, y + g, 0 if i < 4 else r * i - .30, r * (i + 1) - .04, TRIM)
    bx("Stair_Under", 4.05, 4.10, 3.18, 5.2, 0, .95, GRN); bx("Newel", 4.0, 4.12, 2.0, 2.12, 0, 1.15, TRIM); beam("Banister", (4.06, 2.06, 1.05), (4.06, 5.85, 1.05 + 3.79 / g * r), .06, .06, TRIM); [rod(f"Baluster{i}", (4.06, 2.24 + g * i, r * (i + 1)), (4.06, 2.24 + g * i, r * (i + .6) + 1.0), .014, TRIM) for i in range(14)]
    for i, y in enumerate((3.35, 4.45)): covered_mirror(f"StairMirror{i}", "E", X, y, 1.55 + .85 * (y - 2.6), 2.03 + .85 * (y - 2.6), .36, BRASS)
    # the hall: door, hat stand with her stick, small round mirror, table, the big mirror, cupboard, clock
    door("StreetDoor", "S", 0, 4.05, shade(GRN, 1.1), w=.95, h=2.1, frame=TRIM); flat("Hat_Mirror", "E", X, .42, .74, 0, .03, 1.42, 1.74, BRASS); curtain("Hat_Mirror_Cloth", "E", X, .38, .78, 1.38, 1.76, CLOTH, folds=2, depth=.015, out=.03); make_tube("HatStand", [(4.72, .24, 0), (4.72, .24, 1.78)], .022, WOOD_DK, segments=8); [rod(f"HatStand_Foot{i}", (4.72, .24, .12), (4.72 + .18 * math.cos(i * 2.09), .24 + .18 * math.sin(i * 2.09), .01), .015, WOOD_DK) for i in range(3)]; [rod(f"HatStand_Hook{i}", (4.72, .24, 1.66), (4.72 + .15 * math.cos(i * 1.57), .24 + .15 * math.sin(i * 1.57), 1.78), .010, WOOD_DK) for i in range(4)]; make_soft_box("BlackCoat", (4.63, .32, 1.18), (.26, .20, 1.0), (0.14, 0.13, 0.14, 1), yaw=.8, round=.4); rod("Stick", (4.56, .12, .01), (4.62, .06, .95), .012, WHITE)
    covered_mirror("HallMirror", "W", 3.17, 1.02, .55, 2.15, .78, WOOD); table("HallTable", 4.76, 1.34, .40, .78, .76, WOOD_DK); make_rot_box("Bills", (4.76, 1.24, .765), (.21, .28, .008), WHITE, yaw=.2); make_soft_box("Phone", (4.78, 1.52, .80), (.16, .20, .09), (0.46, 0.22, 0.20, 1), round=.35); make_soft_box("Phone_Handset", (4.78, 1.52, .865), (.05, .22, .045), (0.42, 0.20, 0.18, 1), round=.45)
    make_cyl("HallClock_Rim", (X - .025, 1.55, 1.95), .17, .05, WOOD_DK, axis="X", segments=20); make_cyl("HallClock_Face", (X - .055, 1.55, 1.95), .14, .02, WHITE, axis="X", segments=20)
    # hall cupboard under the turn of the ceiling, its door open: DESFILE on the top shelf
    F = lambda n, *a: bx(f"Cupboard_{n}", *a); F("Back", 3.40, 4.02, 7.02, 7.06, 0, 2.3, WOOD_DK); F("SideL", 3.40, 3.44, 6.58, 7.06, 0, 2.3, WOOD); F("SideR", 3.98, 4.02, 6.58, 7.06, 0, 2.3, WOOD); F("Top", 3.38, 4.04, 6.56, 7.06, 2.3, 2.34, WOOD); [F(f"Shelf{i}", 3.44, 3.98, 6.60, 7.02, z, z + .025, WOOD) for i, z in enumerate((.06, .55, 1.02, 1.45, 1.86))]; make_rot_box("Cupboard_Door", (3.34, 6.32, 1.15), (.035, .58, 2.26), shade(WOOD, 1.1), yaw=.18)
    carton("DESFILE", 3.71, 6.80, 1.885, .44, .34, .24); bx("DESFILE_Label", 3.60, 3.82, 6.622, 6.628, 1.95, 2.05, (0.86, 0.80, 0.62, 1)); [carton(f"Cupboard_Box{i}", 3.71, 6.80, z, .46, .34, .27, col=shade(CARD, c)) for i, (z, c) in enumerate(((.085, .9), (.575, 1.05), (1.045, .85), (1.475, 1.0)))]
    # the front room: sofa, television under its dish towel, sideboard and tray, table, covered mirrors
    window("StreetWindow", "S", 0, 1.45, .75, 2.25, 1.5, TRIM, 2, 2); [curtain(f"StreetCurtain{k:+d}", "S", 0, 1.45 + k * .92 - .24, 1.45 + k * .92 + .24, .35, 2.42, (0.60, 0.42, 0.34, 1), folds=4, depth=.05) for k in (-1, 1)]; rod("StreetCurtain_Rod", (.25, .10, 2.44), (2.65, .10, 2.44), .014, BRASS)
    make_soft_box("Sofa_Seat", (.55, 1.70, .30), (.86, 1.55, .32), (0.46, 0.22, 0.20, 1), round=.25); make_soft_box("Sofa_Back", (.18, 1.70, .62), (.26, 1.55, .62), (0.46, 0.22, 0.20, 1), round=.35); [make_soft_box(f"Sofa_Arm{k:+d}", (.55, 1.70 + k * .80, .42), (.86, .20, .50), (0.42, 0.20, 0.18, 1), round=.4) for k in (-1, 1)]; make_soft_box("Sofa_Throw", (.30, 1.95, .72), (.44, .62, .50), (0.62, 0.46, 0.30, 1), round=.35)
    bx("TVCabinet", 2.55, 3.02, 2.35, 3.35, 0, .62, WOOD_DK); [bx(f"TVCabinet_Door{i}", 2.53, 2.55, 2.40 + .48 * i, 2.84 + .48 * i, .06, .57, WOOD) for i in range(2)]; make_soft_box("TV", (2.78, 2.85, .90), (.46, .66, .54), (0.20, 0.20, 0.21, 1), round=.15); bx("TV_Screen", 2.53, 2.545, 2.58, 3.12, .70, 1.10, (0.10, 0.12, 0.12, 1)); bx("TV_Towel", 2.52, 3.02, 2.50, 3.20, 1.172, 1.186, CLOTH); bx("TV_TowelFront", 2.505, 2.520, 2.50, 3.20, .78, 1.186, CLOTH); [bx(f"TV_TowelStripe{i}", 2.500, 2.506, 2.50, 3.20, .84 + .06 * i, .86 + .06 * i, (0.66, 0.24, 0.22, 1)) for i in range(2)]
    bx("Sideboard", 0, .48, 3.05, 4.65, 0, .86, WOOD_DK); bx("Sideboard_Top", -.0, .52, 3.0, 4.70, .86, .90, WOOD); [bx(f"Sideboard_Door{i}", .48, .50, 3.10 + .51 * i, 3.56 + .51 * i, .08, .62, WOOD) for i in range(3)]; [bx(f"Sideboard_Drawer{i}", .48, .50, 3.10 + .51 * i, 3.56 + .51 * i, .66, .82, WOOD) for i in range(3)]; make_lathe("SilverTray", (.26, 3.55, .90), [(0, 0), (.20, 0), (.22, .02), (0, .012)], STEEL, segments=22); make_rot_box("SilverTray_TeaTowel", (.27, 3.55, .926), (.46, .44, .012), CLOTH, yaw=.1); make_rot_box("SilverTray_TeaTowelEdge", (.505, 3.57, .84), (.012, .42, .17), CLOTH, yaw=.1); table_lamp("SideboardLamp", .24, 4.42, .90, .50); cup("SideboardCup", .30, 4.05, .90)
    covered_mirror("RoomMirrorA", "W", 0, 3.85, 1.20, 2.30, .70, BRASS); covered_mirror("RoomMirrorB", "W", 0, 2.65, .95, 2.15, .46, WOOD); covered_mirror("RoomMirrorC", "W", 0, .55, 1.15, 2.10, .52, WOOD_DK)
    round_table("DiningTable", 1.55, 3.55, .52, .74, WOOD); chair("DiningChairA", 1.55, 2.86, math.pi, WOOD_DK); chair("DiningChairB", 1.62, 4.28, .1, WOOD_DK); carton("TableBox", 1.62, 3.62, .74, .36, .28, .20, .3); [make_rot_box(f"Contact{i}", (1.36 + .05 * i, 3.36 + .06 * i, .745 + .003 * i), (.20, .25, .003), (0.24, 0.24, 0.25, 1), yaw=.3 * i) for i in range(3)]
    # boxes, boxes
    k = 0
    for x, y, n, yaw in ((1.42, .42, 2, .05), (.62, .38, 3, .0), (2.12, .40, 2, -.1), (2.72, .36, 4, .06), (2.74, .86, 3, -.08), (2.70, 1.36, 2, .1), (.35, 4.98 - .02, 5, 0), (2.76, 3.85, 3, .05), (2.74, 4.40, 4, -.05), (2.72, 4.93, 3, .1), (3.45, 2.35, 2, .1), (3.45, 4.75, 5, 0), (3.43, 3.1, 1, .2), (2.2, 5.0, 1, .3), (4.78, 6.45, 4, .0), (4.75, 7.0, 3, .1), (3.65, 7.45, 3, -.1), (.3, 5.75, 3, .05)):
        z = 0
        for j in range(n): w, d, h = rnd.uniform(.40, .52), rnd.uniform(.32, .42), rnd.uniform(.24, .36); carton(f"Box{k}", x + rnd.uniform(-.02, .02), y + rnd.uniform(-.02, .02), z, w, d, h, yaw + rnd.uniform(-.06, .06), shade(CARD, rnd.uniform(.8, 1.15))); (make_rot_box(f"Box{k}_Label", (x, y - d / 2 - .012, z + h * .55), (.20, .008, .08), (0.84, 0.80, 0.68, 1), yaw=yaw) if j == n - 1 else None); z += h; k += 1
    for i in range(3): make_rot_box(f"Sleeve{i}", (1.42 + .05 * i, .42, .66 + .004 * i), (.10, .30, .004), (0.70, 0.66, 0.56, 1), yaw=.2 * i)
    rug("Rug", 1.0, 2.4, 1.35, 2.5, (0.50, 0.28, 0.24, 1)); make_rot_box("Rug_Curl", (2.34, 2.46, .05), (.26, .20, .014), (0.42, 0.22, 0.20, 1), yaw=.7, pitch=-.45)
    frame("Pageant_A", "E", X, 2.45, 1.85, .34, .44, WOOD_DK, (0.66, 0.62, 0.56, 1)); [frame(f"Photo_{i}", "S", 0, .42 + .0 * i, 1.4 + .5 * i, .0 + .30, .38, WOOD_DK, (0.60, 0.58, 0.54, 1)) for i in range(1)]; [frame(f"PhotoN{i}", "W", 0, 4.88 - 0 * i, 1.55 + .48 * i, .28, .36, WOOD_DK, (0.62, 0.58, 0.52, 1)) for i in range(2)]
    # the kitchen: sink under its window, round covered mirror above, table, low stool, fridge, stove
    window("SinkWindow", "N", 9.2, 1.75, 1.05, 2.45, 1.5, TRIM, 3, 3, sill=.18); [curtain(f"SinkCurtain{k:+d}", "N", 9.2, 1.75 + k * .84 - .14, 1.75 + k * .84 + .14, 1.05, 2.55, (0.72, 0.66, 0.50, 1), folds=3, depth=.03) for k in (-1, 1)]
    kitchen_run("Counter", "N", 9.2, .72, 2.95, GRN, WOOD, sink=1.75); [flat(f"Tiles{i}", "N", 9.2, .0, 3.75, 0, .012, .88 + .085 * i, .955 + .085 * i, shade((0.78, 0.78, 0.72, 1), .96 + .05 * (i % 2))) for i in range(2)]; fridge("Fridge", "W", 0, 8.45, 9.10, 1.55); stove("Stove", "N", 9.2, 3.02, 3.68)
    make_cyl("SinkMirror", (.42 + .0, 9.18, 2.2), .16, .03, BRASS, axis="Y", segments=20); curtain("SinkMirror_Cloth", "N", 9.2, .24, .60, 2.02, 2.38, CLOTH, folds=2, depth=.015, out=.03)
    make_lathe("BrickKettle", (3.20, 8.72, .945), [(0, 0), (.10, 0), (.115, .06), (.09, .14), (.03, .17), (.02, .20), (0, .20)], (0.64, 0.30, 0.22, 1), segments=16); make_lathe("BrickKettle_Cloth", (3.20, 8.72, .985), [(.112, 0), (.122, .03), (.112, .07), (.105, .07), (.105, 0)], CLOTH, segments=16, loop=True); make_tube("BrickKettle_Handle", [(3.11, 8.72, 1.08), (3.15, 8.72, 1.20), (3.25, 8.72, 1.20), (3.29, 8.72, 1.08)], .009, BLACK, segments=6); [rod(f"WoodSpoon{i}", (2.72 + .02 * i, 9.02, .90), (2.68 + .05 * i, 9.02, 1.18), .009, (0.70, 0.52, 0.32, 1)) for i in range(4)]; make_lathe("SpoonJar", (2.74, 9.02, .88), [(0, 0), (.055, 0), (.06, .13), (0, .13)], (0.60, 0.40, 0.30, 1), segments=14); [make_cyl(f"DrainPlate{i}", (1.22 + .05 * i, 8.88, 1.0), .11, .012, WHITE, axis="X", segments=16) for i in range(4)]; bx("DrainRack", 1.12, 1.44, 8.74, 9.02, .88, .90, STEEL)
    table("KitTable", 1.75, 7.10, 1.20, .78, .75, WOOD); cup("KitCup", 1.95, 7.05, .75, (0.70, 0.66, 0.58, 1)); bx("KitTable_Cloth", 1.45, 2.05, 6.80, 7.42, .75, .756, (0.76, 0.70, 0.60, 1)); books_flat("Humboldt", 1.55, 7.18, .756, 1, seed=2, w=.30, d=.22); cup("KitCup2", 1.60, 6.86, .75); chair("KitChairA", 1.75, 6.42, math.pi, WOOD_DK); chair("KitChairB", 2.62, 7.12, -math.pi / 2, WOOD_DK); stool("LowStool", 1.05, 7.75, .34, WOOD, .17); bx("NeedleTin", 1.60, 1.72, 9.10, 9.20, 1.055, 1.10, BRASS)
    rod("KitBulb_Cord", (1.75, 7.1, H), (1.75, 7.1, 2.2), .008, BLACK); ball("KitBulb", 1.75, 7.1, 2.14, .05, FLAME, squash=1.2); door("YardDoor", "N", 9.2, 4.35, GRN, w=.85, h=2.05, frame=TRIM); flat("Pantry", "E", X, 7.35, 8.75, 0, .34, 0, .85, GRN); bx("Pantry_Top", X - .36, X, 7.32, 8.78, .85, .89, WOOD); [bx(f"PantryShelf{i}", X - .24, X, 7.35, 8.75, z, z + .025, WOOD) for i, z in enumerate((1.35, 1.75))]; [make_lathe(f"PantryJar{i}", (X - .12, 7.46 + .155 * i, (1.375, 1.775)[i % 2]), [(0, 0), (.05, 0), (.055, .13), (.04, .16), (0, .17)], ((0.72, 0.48, 0.22, 1), (0.46, 0.50, 0.40, 1), (0.74, 0.68, 0.56, 1))[i % 3], segments=12) for i in range(9)]
    # Calle Vidrio in front, sloping; the yard, the roofs and the hill behind
    bx("Street", -20, 24, -6.6, -.2, -.45, -.15, (0.42, 0.40, 0.39, 1)); bx("StreetWalk", -20, 24, -1.3, -.2, -.3, -.02, (0.58, 0.55, 0.51, 1)); [placed(lambda: house_front(f"Opp{i}", 6.6, 2, BARRIO[(3 * i + 1) % 9], [("shutter", 1.8, 2.2, (0.34, 0.40, 0.40, 1)), ("door", 4.9, 1.0, WOOD)], seed=i + 4, roof="flat"), (14.5 - 6.8 * i, -6.8, -.2), yaw=math.pi) for i in range(3)]
    bx("Yard", -2, 7, 9.4, 13.4, -.3, -.10, (0.52, 0.47, 0.42, 1)); bx("Yard_Wall", -2, 7, 13.4, 13.6, -.4, 1.35, (0.62, 0.54, 0.46, 1)); [plant(f"YardPlant{i}", .4 + 1.1 * i, 12.7 - .4 * (i % 2), -.1, 1.0 + .2 * (i % 2), .42, seed=i) for i in range(4)]
    hill = lambda x, y: -4 + 74 * max(0, min(1, (y - 20) / 130)) + 5 * math.sin(x * .035 + 1) - 4.4; painted_ground("Hill", -110, 110, 13.8, 180, 6, hill, lambda x, y, z: (0.33, 0.43, 0.27, 1), skirt=25); barrio("HillHouses", hill, -80, 80, 15.5, 100, 560, seed=4, size=(3, 6)); green("HillGreen", hill, -100, 100, 60, 175, 260, seed=2, r=(2.5, 6), keep=lambda x, y: y > 85 or x % 9 < 2)
    out("miriam_house", gamma=.75)


if __name__ == "__main__": main()
