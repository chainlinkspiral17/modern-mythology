"""Lizza Beth's bathroom — vol 4 ch 6, "looking forward most", draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol4_story_looking_forward_most.json:
  node 6  "She was set. She had everything planned out. Her evening was before her."
  node 7  "She had a list, a winecooler her parents wouldn't notice missing, three kinds
          of scented bubble bath, bath beads, and scented oils, a book … she found it in
          the school library, and her cellular phone which was flashing blue and pink,
          pulsing out near the antennae."
  node 10 "She painted her nails, and played with her eyelashes."
  node 12 "That spoiled creme pink, that blue current under her eye"
The look follows vol4_looking_forward_bath.jpg: the oval tub full of foam under a high
window at dusk, the ledge with the bottles and candles, the marble vanity with her
things, pink towels, the flowered curtain, the panelled door, the striped mat. The book
is a plain dark library book, shut; the list is a sheet of ruled lines.

x 0..3.5, y 0..3.4, 2.5 high. Tub along the north wall, vanity and mirror on the west,
door in the east wall, toilet and linen shelf on the south side.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_rot_box, make_tube, make_cyl, make_blob, make_soft_box, make_lathe, make_taper_cyl
from _props.stage_kit import *
from _props.stage_kit_b import *

W, D, H = 3.5, 3.4, 2.5
TILE, TRIM, MARB, PINK, WHITE, WOOD, BRASS, FOAM = (0.86, 0.76, 0.70, 1), (0.90, 0.86, 0.82, 1), (0.88, 0.80, 0.74, 1), (0.86, 0.50, 0.54, 1), (0.93, 0.89, 0.87, 1), (0.62, 0.46, 0.34, 1), (0.72, 0.58, 0.34, 1), (0.97, 0.84, 0.86, 1)


def oval(cx, cy, a, b, n=36, p=2.5): return [(cx + a * math.copysign(abs(math.cos(t)) ** (2 / p), math.cos(t)), cy + b * math.copysign(abs(math.sin(t)) ** (2 / p), math.sin(t))) for t in [math.tau * k / n for k in range(n)]]


def shell():
    room("Bath", 0, W, 0, D, H, (0.84, 0.72, 0.68, 1), (0.74, 0.62, 0.55, 1), (0.88, 0.84, 0.80, 1), {"N": [(1.0, 1.42, 2.25, 1.35)], "E": [(1.55, 0, 2.05, .82)]}, base=TRIM)
    window("Win", "N", D, 1.0, 1.42, 2.25, 1.35, TRIM, 2, 1, casing=.09, sill=.10); door("Door", "E", W, 1.55, TRIM, w=.82, h=2.05, frame=TRIM, hinge=1)
    q = Batch("Floor_Tiles")
    for i in range(9):
        for j in range(9): q.box(.2 + .39 * i, .2 + .38 * j, 0, .376, .366, .006, shade((0.80, 0.66, 0.58, 1), 1.0 + .05 * ((i * 3 + j * 5) % 3 - 1)))
    q.done()
    for nm, s, at, u0, u1, cut in (("N", "N", D, 0, W, (.24, 1.76)), ("W", "W", 0, 0, D, None), ("S", "S", 0, 0, W, None), ("E", "E", W, 0, D, (1.02, 2.08))):  # the tiled part of the walls
        for k, (a, b) in enumerate(((u0, cut[0]), (cut[1], u1)) if cut and nm == "E" else ((u0, u1),)):
            flat(f"Tiled_{nm}_{k}", s, at, a, b, 0, .012, .08, 1.30, TILE); flat(f"Tiled_{nm}_{k}_Cap", s, at, a, b, 0, .03, 1.30, 1.34, shade(TILE, .9)); [flat(f"Tiled_{nm}_{k}_JointH_{i}", s, at, a, b, .012, .015, .30 + .2 * i, .306 + .2 * i, shade(TILE, .8)) for i in range(5)]; [flat(f"Tiled_{nm}_{k}_JointV_{i}", s, at, a + .2 * i, a + .2 * i + .006, .012, .015, .08, 1.30, shade(TILE, .8)) for i in range(1, int((b - a) / .2) + 1) if a + .2 * i < b - .01]


def tub():
    cx, cy, a, b, z = 1.62, 2.62, 1.02, .56, .60; R = lambda k, zz, n=0: [(x, y, zz) for x, y in oval(cx, cy, a * k, b * (1 - (1 - k) * 1.6))]
    loft("Tub", [R(.94, .0), R(.93, .06), R(.97, .30), R(1.0, z - .05), R(1.02, z - .01), R(1.0, z + .015), R(.95, z + .005), R(.92, z - .06), R(.86, .22), R(.70, .13)], WHITE); loft("Tub_Water", [R(.925, z - .20), R(.925, z - .10)], (0.90, 0.68, 0.72, 1)); rnd = random.Random(4); q = Batch("Bubbles")
    for i in range(420):
        t = rnd.uniform(0, math.tau); k = math.sqrt(rnd.random()) * .84; x, y = cx + a * k * math.cos(t), cy + b * k * math.sin(t); r = rnd.uniform(.03, .10); q.bush(x, y, z - .12 + .03 * math.sin(x * 7) * math.sin(y * 9), r, r * rnd.uniform(.9, 1.6), shade(FOAM, rnd.uniform(.94, 1.03)), n=8, yaw=t)
    q.done(); bx("Ledge", 0, W - .55, 3.20, D, 0, .74, TILE); bx("Ledge_Top", 0, W - .53, 3.17, D, .74, .77, MARB); bx("Ledge_West", 0, .58, 2.0, 3.2, 0, .62, TILE); bx("Ledge_West_Top", 0, .60, 1.98, 3.2, .62, .65, MARB)
    make_tube("Tap", [(.50, 2.62, .65), (.50, 2.62, .86), (.56, 2.62, .97), (.68, 2.62, 1.0), (.80, 2.62, .95), (.83, 2.62, .88)], .022, STEEL, segments=10); [(make_cyl(f"Tap_{k}", (.48, 2.62 + k * .16, .68), .022, .07, STEEL, segments=10), rod(f"Tap_{k}_Lever", (.48, 2.62 + k * .16, .72), (.55, 2.62 + k * .20, .735), .010, STEEL)) for k in (-1, 1)]; make_cyl("Tap_Water", (.835, 2.62, .72), .014, .32, (0.94, 0.80, 0.82, .6), segments=8)
    # three kinds of bubble bath, the beads, the oils, candles, on the ledge
    for i, c in enumerate(((0.88, 0.44, 0.50, 1), (0.68, 0.46, 0.76, 1), (0.93, 0.74, 0.58, 1))): x = 1.14 + .17 * i; make_soft_box(f"BubbleBath_{i}", (x, 3.29, .89), (.105, .075, .24), c, round=.25); make_cyl(f"BubbleBath_{i}_Neck", (x, 3.29, 1.02), .016, .05, WHITE, segments=10); make_rot_box(f"BubbleBath_{i}_Pump", (x, 3.27, 1.052), (.030, .075, .018), WHITE); bx(f"BubbleBath_{i}_Label", x - .036, x + .036, 3.248, 3.254, .83, .94, (0.96, 0.90, 0.86, 1))
    make_cyl("Bead_Jar", (1.68, 3.29, .835), .055, .13, (0.90, 0.80, 0.82, .40), segments=16); make_cyl("Bead_Jar_Lid", (1.68, 3.29, .915), .058, .03, STEEL, segments=16); [ball(f"Bead_{i}", 1.68 + .032 * math.cos(i * 2.4) * (i % 7 > 0), 3.29 + .032 * math.sin(i * 2.4) * (i % 7 > 0), .785 + .015 * (i // 4), .011, (0.82, 0.30, 0.42, 1)) for i in range(26)]; bowl("Bead_Dish", 2.32, 3.28, .77, WHITE, .075, .035); [ball(f"DishBead_{i}", 2.32 + .04 * math.cos(i * 2.4) * (i > 0), 3.28 + .04 * math.sin(i * 2.4) * (i > 0), .80, .012, (0.88, 0.52, 0.58, 1)) for i in range(9)]
    for i, (x, h, c) in enumerate(((1.84, .11, (0.90, 0.62, 0.34, 1)), (1.93, .15, (0.88, 0.70, 0.36, 1)), (2.03, .13, (0.80, 0.50, 0.26, 1)), (2.12, .10, (0.84, 0.58, 0.60, 1)))): bottle(f"Oil_{i}", x, 3.29, .77, c, h, .026); ball(f"Oil_{i}_Stopper", x, 3.29, .77 + h + .012, .014, BRASS)
    def candle(n, x, y, z, r, h): make_cyl(f"{n}_Wax", (x, y, z + h / 2), r, h, (0.96, 0.86, 0.72, 1), segments=16); rod(f"{n}_Wick", (x, y, z + h), (x, y, z + h + .018), .003, BLACK); make_lathe(f"{n}_Flame", (x, y, z + h + .012), [(0, 0), (.009, .012), (.006, .03), (0, .045)], (1.0, 0.84, 0.42, 1), segments=8)
    [candle(f"Candle_{i}", *c) for i, c in enumerate(((2.55, 3.28, .77, .045, .09), (.30, 2.86, .65, .065, .17), (.36, 3.28, .77, .035, .06), (.50, 3.29, .77, .035, .05), (.76, 3.30, .77, .03, .07), (.12, 2.18, .65, .035, .06)))]
    plant("Ivy", .16, 3.10, .65, .50, .24, (0.90, 0.84, 0.80, 1), (0.24, 0.40, 0.22, 1), 3, True)
    # the flowered curtain on its rod at the east end, towels on the wall
    rod("Curtain_Rod", (2.80, 2.0, 2.18), (2.80, D, 2.18), .013, BRASS, 8); C = (0.90, 0.72, 0.66, 1); n = 22; loft("Curtain", [[(2.80 + .045 * math.sin(k * 1.9) * (1 + .3 * (z < 1)) + (.014 if s else 0), 2.86 + (D - 2.90) * k / (n - 1), z) for s, r in ((0, range(n)), (1, range(n - 1, -1, -1))) for k in r] for z in (.06, .8, 1.5, 2.15)], C); [make_cyl(f"Curtain_Ring_{i}", (2.80, 2.92 + .09 * i, 2.17), .024, .012, BRASS, axis="Y", segments=10) for i in range(5)]
    for i in range(16): y, z = 2.92 + .44 * ((i * .618) % 1), .25 + 1.8 * ((i * .7549) % 1); ball(f"Curtain_Flower_{i}", 2.735, y, z, .032, PINK, squash=1.0); ball(f"Curtain_Leaf_{i}", 2.735, y + .03, z - .06, .022, (0.52, 0.52, 0.34, 1), squash=1.6)
    rod("Towel_Bar", (2.02, D - .06, 1.86), (2.58, D - .06, 1.86), .011, BRASS, 8); make_soft_box("Towel_N", (2.30, D - .06, 1.60), (.42, .055, .54), PINK, round=.25); make_soft_box("Towel_N_Fold", (2.22, D - .095, 1.68), (.26, .03, .36), shade(PINK, .85), round=.25)


def vanity():
    x1, y0, y1, z = .62, .22, 1.90, .82; bx("Vanity_Kick", 0, x1 - .10, y0 + .03, y1 - .03, 0, .09, shade(WOOD, .5)); bx("Vanity_Box", 0, x1 - .03, y0 + .02, y1 - .02, .09, z - .03, WOOD); bx("Vanity_Top", 0, x1, y0, y1, z - .03, z, MARB); bx("Vanity_Splash", .012, .035, y0, y1, z, z + .10, MARB)
    for i in range(4): a = y0 + .05 + .395 * i; dr = i in (0, 3); [(bx(f"Vanity_Face_{i}{k}", x1 - .03, x1 - .012, a, a + .37, b, c, shade(WOOD, 1.12)), ball(f"Vanity_Knob_{i}{k}", x1 + .005, a + .185, (b + c) / 2, .016, BRASS)) for k, (b, c) in enumerate(((.13, .33), (.35, .55), (.57, .76)) if dr else ((.13, .76),))]
    S = lambda k, zz: [(.33 + .16 * k * math.cos(t), .90 + .21 * k * math.sin(t), zz) for t in [math.tau * q / 24 for q in range(24)]]; loft("Basin", [S(1.12, z), S(1.12, z + .014), S(1.0, z + .012), S(.62, z + .006)], WHITE); make_tube("Basin_Tap", [(.09, .90, z), (.09, .90, z + .15), (.15, .90, z + .19), (.21, .90, z + .15)], .014, STEEL, segments=8); [make_cyl(f"Basin_Tap_{k}", (.09, .90 + .10 * k, z + .025), .018, .05, STEEL, segments=8) for k in (-1, 1)]
    frame("Mirror", "W", 0, 1.0, 1.52, 1.25, 1.0, (0.86, 0.74, 0.56, 1), (0.72, 0.68, 0.70, 1)); [ (make_cyl(f"MirrorLamp_{i}", (.05, .55 + .3 * i, 2.12), .03, .06, BRASS, axis="X", segments=10), ball(f"MirrorLamp_{i}_Bulb", .115, .55 + .3 * i, 2.12, .048, (1.0, 0.88, 0.66, 1))) for i in range(4)]
    # her things: the winecooler, the phone with its lit antenna, the library book, the list, the nail polish, the eyelash things
    make_lathe("Winecooler", (.43, 1.74, z), [(0, 0), (.031, 0), (.033, .02), (.033, .13), (.026, .165), (.013, .20), (.013, .245), (0, .245)], (0.90, 0.46, 0.46, .72), segments=14); make_cyl("Winecooler_Label", (.43, 1.74, z + .085), .0345, .06, (0.95, 0.84, 0.80, 1), segments=14); make_cyl("Winecooler_Collar", (.43, 1.74, z + .222), .0145, .04, (0.80, 0.32, 0.38, 1), segments=10)
    def phone(): make_soft_box("Phone", (0, 0, .014), (.052, .135, .026), (0.13, 0.13, 0.18, 1), round=.35); bx("Phone_Screen", -.018, .018, .014, .045, .026, .029, (0.50, 0.66, 0.80, 1)); [bx(f"Phone_Key_{i}{j}", -.018 + .013 * i, -.008 + .013 * i, -.05 + .014 * j, -.041 + .014 * j, .026, .029, (0.56, 0.62, 0.86, 1)) for i in range(3) for j in range(4)]; rod("Phone_Antenna", (.018, .066, .014), (.018, .112, .016), .0055, BLACK, 8); ball("Phone_Light_Blue", .018, .116, .017, .009, (0.36, 0.52, 1.0, 1)); ball("Phone_Light_Pink", .002, .070, .022, .007, (1.0, 0.42, 0.78, 1))
    placed(phone, (.50, 1.60, z), yaw=.7, s=1.15)
    def book(): bx("Book_Pages", -.072, .072, -.105, .105, .005, .032, (0.90, 0.84, 0.74, 1)); [bx(f"Book_Cover_{k}", -.077, .077, -.11, .11, a, a + .006, (0.24, 0.14, 0.34, 1)) for k, a in enumerate((0, .031))]; bx("Book_Spine", -.080, -.074, -.11, .11, 0, .037, (0.20, 0.12, 0.30, 1)); bx("Book_LibraryLabel", -.083, -.079, -.10, -.06, .006, .031, (0.92, 0.90, 0.84, 1))
    placed(book, (.45, 1.36, z), yaw=1.15, s=1.1); make_rot_box("List", (.44, .56, z + .003), (.11, .17, .004), (0.95, 0.92, 0.84, 1), yaw=-.3); [make_rot_box(f"List_Line_{i}", (.44 + .02 * (i - 2.5) * math.sin(.3), .56 + .022 * (i - 2.5), z + .0065), (.075 - .012 * (i % 3), .004, .002), (0.44, 0.38, 0.50, 1), yaw=-.3) for i in range(6)]; rod("List_Pen", (.53, .50, z + .008), (.56, .63, z + .008), .0045, PINK)
    for i, c in enumerate(((0.92, 0.52, 0.58, 1), (0.70, 0.52, 0.80, 1), (0.70, 0.14, 0.24, 1))): x, y = .53, 1.14 + .045 * i; make_cyl(f"NailPolish_{i}", (x, y, z + .02), .015, .04, c, segments=10); make_cyl(f"NailPolish_{i}_Cap", (x, y, z + .058), .009, .036, BLACK, segments=8)
    make_tube("LashCurler", [(.545, .84, z + .008), (.55, .88, z + .012), (.56, .91, z + .02), (.575, .905, z + .03), (.57, .88, z + .012), (.58, .84, z + .008)], .0045, STEEL, segments=6); make_cyl("Mascara", (.52, .74, z + .010), .009, .11, (0.16, 0.14, 0.26, 1), axis="Y", segments=10); make_rot_box("NailFile", (.40, 1.16, z + .004), (.018, .15, .004), (0.80, 0.52, 0.54, 1), yaw=.4); make_cyl("CremePink", (.555, .66, z + .012), .024, .024, (0.94, 0.62, 0.66, 1), segments=14); make_cyl("BlueShadow", (.50, .66, z + .008), .022, .016, (0.36, 0.50, 0.86, 1), segments=14); make_tube("Scrunchie", [(.30 + (.032 + .006 * (k % 2)) * math.cos(math.tau * k / 14), 1.22 + (.032 + .006 * (k % 2)) * math.sin(math.tau * k / 14), z + .016) for k in range(15)], .015, (0.94, 0.70, 0.64, 1), segments=6); make_soft_box("Vanity_Towel", (.36, .34, z + .03), (.38, .20, .06), PINK, round=.4)
    make_lathe("Vase", (.15, 1.66, z), [(0, 0), (.035, 0), (.042, .07), (.026, .13), (.032, .15), (0, .15)], (0.86, 0.88, 0.90, .5), segments=14)
    for i in range(9): a = i * 2.4; x, y, zz = .15 + .085 * math.cos(a), 1.66 + .085 * math.sin(a), z + .27 + .03 * (i % 3); rod(f"Vase_Stem_{i}", (.15, 1.66, z + .02), (x, y, zz), .003, (0.34, 0.46, 0.28, 1), 5); [ball(f"Vase_Bloom_{i}{k}", x + .016 * math.cos(k * 1.57), y + .016 * math.sin(k * 1.57), zz, .015, (0.95, 0.90, 0.88, 1), squash=.6) for k in range(4)]; ball(f"Vase_Eye_{i}", x, y, zz + .008, .008, (0.86, 0.62, 0.30, 1))
    make_cyl("HandMirror", (.14, 1.40, z + .19), .085, .014, (0.72, 0.68, 0.70, 1), axis="X", segments=22); make_tube("HandMirror_Rim", [(.14, 1.40 + .088 * math.cos(math.tau * k / 22), z + .19 + .088 * math.sin(math.tau * k / 22)) for k in range(23)], .007, BRASS, segments=6); rod("HandMirror_Stem", (.14, 1.40, z), (.14, 1.40, z + .10), .007, BRASS); make_cyl("HandMirror_Foot", (.14, 1.40, z + .006), .045, .012, BRASS, segments=14)


def rest():
    bx("Mat", .92, 2.12, 1.30, 1.92, .006, .024, WHITE); [bx(f"Mat_Stripe_{i}", .92 + .15 * i + .02, .92 + .15 * i + .10, 1.30, 1.92, .024, .028, (0.76, 0.36, 0.42, 1)) for i in range(8)]
    make_lathe("Basket", (3.16, 2.42, .006), [(0, 0), (.17, 0), (.21, .46), (.225, .46), (.225, .49), (.19, .49), (.16, .05), (0, .05)], (0.64, 0.45, 0.28, 1), segments=20); [make_tube(f"Basket_Hoop_{i}", [(3.16 + (.176 + .04 * i / 6) * math.cos(t), 2.42 + (.176 + .04 * i / 6) * math.sin(t), .05 + .066 * i) for t in [math.tau * k / 20 for k in range(21)]], .009, (0.54, 0.37, 0.22, 1), segments=5) for i in range(7)]; make_soft_box("Basket_Towel", (3.05, 2.36, .46), (.22, .30, .16), PINK, yaw=.3, round=.45); make_soft_box("Basket_Towel_Fall", (2.935, 2.36, .34), (.05, .24, .30), PINK, round=.4); make_blob("Basket_Linen", (3.2, 2.46, .46), .15, (0.92, 0.80, 0.78, 1), noise=.12, squash=.5)
    make_tube("Door_Hook", [(3.44, 1.36, 1.72), (3.39, 1.36, 1.72), (3.385, 1.36, 1.76)], .009, BRASS); make_soft_box("Robe", (3.385, 1.36, 1.24), (.10, .30, .98), shade(PINK, 1.08), round=.35); [make_soft_box(f"Robe_Sleeve_{k}", (3.37, 1.36 + .17 * k, 1.34), (.09, .10, .58), shade(PINK, 1.0), round=.4) for k in (-1, 1)]
    # the south side: toilet, scales, the linen shelf, a picture
    C = WHITE; make_soft_box("Toilet_Tank", (2.05, .14, .62), (.42, .20, .38), C, round=.18); bx("Toilet_Tank_Lid", 1.82, 2.28, .02, .26, .81, .845, C); loft("Toilet_Bowl", [[(x, y, zz) for x, y in oval(2.05, yc, a, b, 22, 2.2)] for zz, yc, a, b in ((.0, .36, .12, .20), (.10, .36, .11, .18), (.26, .40, .15, .23), (.40, .44, .19, .27), (.42, .44, .19, .27))], C); loft("Toilet_Lid", [[(x, y, zz) for x, y in oval(2.05, .45, .195, .275, 22, 2.2)] for zz in (.422, .458)], (0.90, 0.74, 0.72, 1)); rod("Toilet_Lever", (1.90, .255, .74), (1.96, .27, .74), .008, STEEL); make_cyl("Paper", (1.62, .10, .72), .055, .11, C, axis="X", segments=14)
    for i in range(4): bx(f"Shelf_{i}", 2.60, 3.30, .02, .30, .35 + .42 * i, .38 + .42 * i, TRIM); [make_soft_box(f"Shelf_Towel_{i}_{k}", (2.76 + .19 * k, .16, .435 + .42 * i), (.17, .24, .10), ((0.86, 0.50, 0.54, 1), (0.92, 0.84, 0.80, 1), (0.74, 0.58, 0.70, 1))[(i + k) % 3], round=.4) for k in range(3)]
    [bx(f"Shelf_Side_{k}", x, x + .03, .02, .30, 0, 1.75, TRIM) for k, x in enumerate((2.57, 3.30))]; bx("Scales", 1.10, 1.38, .22, .48, .006, .05, (0.80, 0.70, 0.70, 1)); make_cyl("Scales_Dial", (1.24, .42, .054), .045, .008, WHITE, segments=16); frame("Picture", "S", 0, 2.05, 1.58, .44, .54, (0.88, 0.74, 0.56, 1), (0.86, 0.66, 0.66, 1)); make_cyl("CeilingLamp", (1.75, 1.6, H - .05), .16, .09, (0.96, 0.88, 0.76, 1), segments=20); make_cyl("Bin", (.80, .22, .15), .11, .28, (0.86, 0.62, 0.64, 1), segments=16)
    bx("Lawn", -40, 40, D + 1, 60, -4, -3.5, (0.24, 0.30, 0.24, 1)); [tree(f"OutTree_{i}", -9 + 3.6 * i, 11 + 4 * (i % 3), 7 + i % 3, 2.4, -3.5, (0.16, 0.21, 0.18, 1), seed=i) for i in range(7)]
    for i, (x, w) in enumerate(((-12, 9), (3, 10), (17, 9))): bx(f"OutHouse_{i}", x, x + w, 26, 34, -3.5, 1.2, (0.34, 0.31, 0.40, 1)); loft(f"OutHouse_{i}_Roof", [[(q, 25.4, 1.1), (q, 30, 4.0), (q, 34.6, 1.1)] for q in (x - .5, x + w + .5)], (0.22, 0.21, 0.28, 1)); [bx(f"OutHouse_{i}_Win_{j}", x + 1.4 + 2.8 * j, x + 2.5 + 2.8 * j, 25.92, 26.0, -.9, .3, (0.98, 0.80, 0.46, 1)) for j in range(2)]


def main(): clear_scene(); shell(); tub(); vanity(); rest(); out("looking_forward_bath", gamma=.9)


if __name__ == "__main__": main()
