"""Dra. Benavides’s pharmacy in Poblano — vol 9, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
  vol9_ch16_dr_r_b 26 "a pharmacy so small it was really a cupboard with a counter, on a corner
     in Poblano between a bookbinder’s that had been shut for thirty years and a shop that sold
     only saints"; 33 "the stool, which was the same stool"; 45 "in the window of the saint shop
     next door, the plaster saints stood on their shelves …: the virgins in their blue, the
     hearts on fire, a San Cristóbal with a child on his shoulder … a small dark virgin with a
     chipped nose, had been placed so that she looked straight through the gap between the two
     shop windows at Benavides’s counter"; 48 "the jar of lollipops"
  ch23 42–46 the sign on the door, the blind; "behind the counter a wall of small wooden drawers
     with brass handles and labels …, and behind that a curtain, and behind the curtain … a gas
     ring and a kettle and a cot"; 48 "a white tile under the lamp"
  ch43 73–75 "the dark among the shelves"; "Every bottle on the top shelf, the reagents …, had
     been turned to face the wall"
  ch56 47 "a cupboard with a counter and a till and a jar of lollipops and three thousand small
     drawers going up to the ceiling …, and a step-ladder on wheels"
  vol9_saint_shop_courtyard ch43 56 the back door on the saint maker's yard: forty virgins "in
     rows on planks laid across trestles, the height of a child, every one in the same blue robe …
     none of them had faces yet"
Shop x 0..3.7, y 0..3.6, 3.5 m high; the street and its door are south (y 0), the side lane of
the corner is west (x 0) with a window and its blind; the saint shop is east, seen through a
window across an 80 cm gap. Counter y 1.85..2.4. The drawers cover the north wall, the
curtain hangs at its west end, with the nook y 3.8..5.6 and the yard behind it.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_tube, make_soft_box, make_lathe
from _props.stage_kit_c9 import *

WALL, TRIM, DRAW, GRN = (0.60, 0.50, 0.50, 1), (0.28, 0.20, 0.15, 1), (0.42, 0.28, 0.17, 1), (0.28, 0.42, 0.36, 1)
BLUE, RED, OCH = (0.30, 0.42, 0.62, 1), (0.60, 0.24, 0.22, 1), (0.66, 0.52, 0.30, 1)


def bottles(name, x0, x1, y, z, axis="X", seed=0, tall=.22, backs=False):
    rnd = random.Random(seed); u = x0 + .06; C = [(0.34, 0.20, 0.12, 1), (0.24, 0.36, 0.52, 1), (0.72, 0.72, 0.66, 1), (0.30, 0.42, 0.32, 1), (0.62, 0.50, 0.32, 1)]; k = 0
    while u < x1 - .05:
        h = rnd.uniform(.6, 1.0) * tall; r = rnd.uniform(.028, .042); c = C[rnd.randrange(5)] if not backs else C[(k // 3) % 2]; p = (u, y) if axis == "X" else (y, u); q = f"{name}_Stock_{k}"
        if rnd.random() < .75 or backs: make_lathe(q, (*p, z), [(0, 0), (r, 0), (r, h * .68), (r * .5, h * .80), (r * .5, h), (0, h)], c, segments=8)
        else: bx(q, p[0] - r, p[0] + r, p[1] - r, p[1] + r, z, z + h * .8, shade((0.80, 0.78, 0.70, 1), rnd.uniform(.8, 1.1)), chamfer=0)
        u += 2 * r + .012; k += 1


def main():
    clear_scene(); H, X, Y = 3.5, 3.7, 3.6; rnd = random.Random(3)
    room("Shop", 0, X, 0, Y, H, WALL, (0.42, 0.34, 0.30, 1), shade(WALL, 1.05), {"S": [(2.55, 0, 2.15, .95), (1.10, .85, 2.35, 1.35)], "W": [(1.02, .85, 2.35, 1.35)], "E": [(.95, 1.0, 2.25, 1.3)], "N": [(.52, 0, 2.05, .82)]}, base=TRIM)
    b = Batch("Shop_Tiles"); [b.box(.13 + .247 * i, .13 + .247 * j, 0, .24, .24, .004, (0.60, 0.54, 0.48, 1)) for i in range(15) for j in range(15) if (i + j) % 2]; b.done()
    # street door with its hanging sign, the windows, the blind of the lane window half down
    F = lambda n, *a: flat(f"Door_{n}", "S", 0, *a); F("L", 2.075, 2.17, -.11, -.05, 0, 2.15, GRN); F("R", 2.93, 3.025, -.11, -.05, 0, 2.15, GRN); F("T", 2.17, 2.93, -.11, -.05, 2.05, 2.15, GRN); F("B", 2.17, 2.93, -.11, -.05, 0, .85, GRN); F("Glass", 2.17, 2.93, -.085, -.073, .85, 2.05, GLASS); F("Sign", 2.38, 2.72, -.05, -.038, 1.42, 1.66, (0.86, 0.82, 0.70, 1)); F("SignString", 2.54, 2.56, -.05, -.04, 1.66, 1.95, BLACK); [F(f"Frame{i}", *q, 0, .03, 0, 2.24, TRIM) for i, q in enumerate(((1.98, 2.075), (3.025, 3.12)))]; F("FrameT", 2.075, 3.025, 0, .03, 2.15, 2.24, TRIM); ball("Door_Knob", 2.12, -.02, 1.0, .03, BRASS); F("Bolt", 2.90, 3.06, -.04, .0, 1.24, 1.28, IRON)
    window("ShopWindow", "S", 0, 1.10, .85, 2.35, 1.35, GRN, 2, 1, sill=.22); window("LaneWindow", "W", 0, 1.02, .85, 2.35, 1.35, GRN, 2, 1, sill=.22); [flat(f"Blind_Slat{i}", "W", 0, .34, 1.70, .035, .055, 2.36 - .075 * i, 2.42 - .075 * i, shade((0.46, 0.32, 0.20, 1), .92 + .08 * (i % 2))) for i in range(9)]; flat("Blind_Roll", "W", 0, .30, 1.74, .02, .12, 2.42, 2.54, WOOD_DK); rod("Blind_Cord", (.06, 1.62, 1.75), (.06, 1.62, 1.35), .005, WHITE)
    window("SaintWindow", "E", X, .95, 1.0, 2.25, 1.3, GRN, 2, 1, sill=.10)
    # the counter: till, jar of lollipops, the white tile under the lamp, her scale and slides
    y0, y1 = 1.85, 2.40; bx("Counter_Body", .95, X, y0 + .04, y1 - .02, 0, .95, GRN); bx("Counter_Top", .88, X, y0, y1 + .02, .95, 1.0, WOOD); [bx(f"Counter_Panel{i}", 1.02 + .54 * i, 1.48 + .54 * i, y0 + .02, y0 + .04, .16, .84, shade(GRN, 1.15)) for i in range(5)]; bx("Counter_Kick", .95, X, y0 + .02, y0 + .05, 0, .10, TRIM)
    jx, jy = 1.32, 2.10; make_lathe("LollipopJar", (jx, jy, 1.0), [(0, 0), (.10, 0), (.115, .03), (.115, .22), (.08, .27), (.08, .29), (0, .29)], (0.74, 0.80, 0.80, .35), segments=20); make_lathe("LollipopJar_Lid", (jx, jy, 1.29), [(0, 0), (.088, 0), (.088, .03), (.03, .05), (.02, .08), (0, .08)], STEEL, segments=18)
    for i in range(34): a, q = i * 2.399, .085 * math.sqrt((i % 11 + .5) / 11); ball(f"Lollipop{i}", jx + math.cos(a) * q, jy + math.sin(a) * q, 1.035 + .055 * (i // 11), .024, ((0.80, 0.18, 0.18, 1), (0.28, 0.62, 0.30, 1), (0.88, 0.66, 0.22, 1))[i % 3])
    bx("Till_Body", 1.62, 1.98, 2.02, 2.36, 1.0, 1.20, (0.40, 0.36, 0.32, 1)); make_rot_box("Till_Keys", (1.80, 2.26, 1.24), (.34, .20, .05), (0.62, 0.58, 0.50, 1), pitch=.0, roll=0.0); bx("Till_Head", 1.64, 1.96, 2.02, 2.14, 1.20, 1.40, (0.46, 0.42, 0.36, 1)); bx("Till_Glass", 1.68, 1.92, 2.005, 2.02, 1.29, 1.37, (0.24, 0.30, 0.28, 1)); b = Batch("Till_Buttons"); [b.box(1.68 + .06 * i, 2.20 + .05 * j, 1.265, .035, .03, .012, WHITE) for i in range(5) for j in range(3)]; b.done()
    bx("WhiteTile", 2.62, 2.80, 2.06, 2.24, 1.0, 1.012, (0.94, 0.94, 0.92, 1)); make_cyl("CounterLamp_Base", (3.0, 2.28, 1.012), .08, .024, IRON, segments=16); make_tube("CounterLamp_Arm", [(3.0, 2.28, 1.02), (3.02, 2.30, 1.26), (2.84, 2.20, 1.40)], .010, IRON, segments=6); make_lathe("CounterLamp_Shade", (2.80, 2.18, 1.31), [(.085, 0), (.035, .09), (.02, .10), (.02, .09), (.072, 0)], GRN, segments=16, loop=True)
    [bottle(f"Reagent{i}", 2.32 + .09 * i, 2.28, 1.0, c, .17, .030) for i, c in enumerate(((0.22, 0.34, 0.56, 1), (0.24, 0.38, 0.62, 1), (0.34, 0.20, 0.12, 1)))]; books_flat("OldBook", 3.36, 2.12, 1.0, 2, seed=4, w=.26, d=.19); make_lathe("Mortar", (3.30, 2.30, 1.0), [(0, 0), (.05, 0), (.045, .02), (.075, .10), (.065, .10), (.03, .03), (0, .03)], PLASTER, segments=16); rod("Pestle", (3.30, 2.30, 1.04), (3.36, 2.33, 1.17), .012, PLASTER, 7); make_cyl("ScaleBase", (2.12, 2.24, 1.02), .07, .04, IRON, segments=14); rod("ScalePost", (2.12, 2.24, 1.04), (2.12, 2.24, 1.27), .008, BRASS); rod("ScaleBeam", (1.99, 2.24, 1.25), (2.25, 2.24, 1.25), .006, BRASS); [make_lathe(f"ScalePan{k:+d}", (2.12 + k * .13, 2.24, 1.10), [(0, 0), (.05, .01), (.055, .02), (0, .015)], BRASS, segments=14) for k in (-1, 1)]; [rod(f"ScaleString{k:+d}", (2.12 + k * .13, 2.24, 1.25), (2.12 + k * .13, 2.24, 1.115), .004, BRASS, 5) for k in (-1, 1)]
    # three thousand small drawers up to the ceiling, brass pulls, the reagents on a shelf half way
    D0, D1 = 1.02, X; b = Batch("Drawers"); n = 16; w = (D1 - D0) / n; bx("Drawers_Case", D0 - .03, D1, Y - .26, Y, 0, H - .06, shade(DRAW, .7)); rows = int((H - .25) / .125)
    for j in range(rows):
        z = .12 + .125 * j
        if 1.36 < z < 1.92: continue
        for i in range(n): x = D0 + w * (i + .5); b.box(x, Y - .268, z, w - .014, .02, .112, shade(DRAW, rnd.uniform(.86, 1.18))); b.box(x, Y - .281, z + .062, w * .55, .006, .034, (0.82, 0.77, 0.64, 1)); b.box(x, Y - .286, z + .030, .030, .016, .014, BRASS)
    b.done(); bx("Reagent_Niche", D0, D1, Y - .275, Y - .25, 1.36, 1.93, shade(DRAW, .45)); [bx(f"Reagent_Shelf{i}", D0, D1, Y - .40, Y - .25, z, z + .022, WOOD_DK) for i, z in enumerate((1.36, 1.64, 1.92))]; bottles("ShelfBottles", D0, D1, Y - .325, 1.382, seed=5, tall=.21); bottles("ReagentBottles", D0, D1, Y - .325, 1.662, seed=6, tall=.22, backs=True)
    # the step-ladder on wheels, the shelves on the side walls, the stool, saints and calendars
    lx = 2.95; [beam(f"StepLadder_Stile{k:+d}", (lx + k * .22, 2.66, .09), (lx + k * .22, 3.10, 1.62), .035, .06, WOOD) for k in (-1, 1)]; [beam(f"StepLadder_Back{k:+d}", (lx + k * .22, 3.24, .09), (lx + k * .22, 3.12, 1.62), .03, .04, WOOD) for k in (-1, 1)]; [bx(f"StepLadder_Step{i}", lx - .22, lx + .22, 2.64 + .088 * i, 2.80 + .088 * i, .36 + .30 * i, .39 + .30 * i, shade(WOOD, 1.15)) for i in range(5)]; [make_cyl(f"StepLadder_Wheel{k:+d}{j}", (lx + k * .24, y, .05), .05, .03, BLACK, axis="X", segments=12) for k in (-1, 1) for j, y in enumerate((2.66, 3.24))]
    for i, z in enumerate((.45, .85, 1.25, 1.65, 2.05, 2.45, 2.85)): bx(f"SideShelf_E{i}", X - .20, X, 1.72, 3.32, z, z + .022, WOOD_DK); bottles(f"SideBottles_E{i}", 1.74, 3.30, X - .10, z + .022, "Y", seed=20 + i, tall=.26) if i > 2 else [bx(f"SideBox_E{i}{j}", X - .18, X - .03, 2.46 + .2 * j, 2.63 + .2 * j, z + .022, z + .20 + .04 * (j % 2), shade((0.78, 0.76, 0.68, 1), .8 + .1 * (j % 3))) for j in range(4)]
    for i, z in enumerate((2.62, 2.95)): bx(f"SideShelf_W{i}", 0, .22, .15, 3.2, z, z + .022, WOOD_DK); bottles(f"SideBottles_W{i}", .2, 3.15, .11, z + .022, "Y", seed=40 + i, tall=.24)
    for i, z in enumerate((.50, .95, 1.40, 1.85, 2.25)): bx(f"SideShelf_W2{i}", 0, .20, 1.95, 3.05, z, z + .022, WOOD_DK); bottles(f"SideBottles_W2{i}", 1.97, 3.03, .10, z + .022, "Y", seed=50 + i, tall=.28)
    stool("Stool", .62, 1.46, .60, WOOD, .17); flat("HealthPoster", "E", X, .06, .26, 0, .01, 1.35, 1.75, (0.80, 0.78, 0.70, 1)); [bx(f"WindowGoods{i}", .55 + .22 * i, .70 + .22 * i, -.10, .02, .85, 1.02 + .07 * (i % 3), shade(((0.80, 0.78, 0.70, 1), (0.44, 0.56, 0.60, 1), (0.72, 0.46, 0.36, 1))[i % 3], 1)) for i in range(5)]
    make_soft_box("CeilingLamp", (1.9, 1.6, H - .06), (.9, .16, .09), (0.90, 0.88, 0.78, 1), round=.3); make_cyl("WallClock", (.52, Y - .02, 2.42), .15, .04, WHITE, axis="Y", segments=20); make_cyl("WallClock_Rim", (.52, Y - .012, 2.42), .17, .03, WOOD_DK, axis="Y", segments=20)
    # the curtain, drawn half aside, and the nook: cot, gas ring, kettle, the yard door
    rod("Curtain_Rod", (.06, Y - .04, 2.02), (.98, Y - .04, 2.02), .014, BRASS); curtain("Curtain", "N", Y, .08, .46, .04, 2.0, (0.50, 0.26, 0.28, 1), folds=5, depth=.05, out=.03)
    room("Nook", 0, 2.3, 3.8, 5.7, 2.5, shade(WALL, .95), (0.40, 0.33, 0.29, 1), WALL, {"N": [(.55, 0, 2.0, .82)], "S": [(.52, 0, 2.05, .82)]}, base=TRIM); make_soft_box("Cot_Mattress", (1.90, 4.72, .40), (.72, 1.78, .16), (0.70, 0.68, 0.62, 1), round=.3); bx("Cot_Frame", 1.54, 2.28, 3.84, 5.62, .24, .32, IRON); [bx(f"Cot_Leg{i}", x, x + .04, y, y + .04, 0, .26, IRON) for i, (x, y) in enumerate(((1.55, 3.86), (2.22, 3.86), (1.55, 5.56), (2.22, 5.56)))]; make_soft_box("Cot_Pillow", (1.90, 5.36, .54), (.52, .34, .12), WHITE, round=.45); make_soft_box("Cot_Blanket", (1.90, 4.35, .50), (.75, .95, .06), (0.52, 0.34, 0.38, 1), round=.4)
    table("NookTable", 1.22, 5.38, .62, .48, .72, WOOD_DK); make_cyl("GasRing", (1.18, 5.40, .75), .10, .05, BLACK, segments=16); make_lathe("Kettle", (1.18, 5.40, .775), [(0, 0), (.09, 0), (.10, .05), (.08, .12), (.03, .15), (.02, .17), (0, .17)], (0.60, 0.62, 0.64, 1), segments=16); make_tube("Kettle_Handle", [(1.10, 5.40, .90), (1.14, 5.40, .99), (1.22, 5.40, .99), (1.26, 5.40, .90)], .008, BLACK, segments=6); cup("NookCup", 1.40, 5.28, .72); door("YardDoor", "N", 5.7, .55, GRN, w=.82, h=2.0, frame=TRIM); bx("Nook_Lamp", .9, 1.1, 4.6, 4.8, 2.42, 2.5, FLAME)
    # the saint maker's yard behind
    bx("Yard_Floor", -1.2, 7.2, 5.9, 13.2, -.12, 0, (0.54, 0.49, 0.44, 1)); bx("Yard_WallN", -1.4, 7.4, 13.2, 13.4, 0, 3.4, (0.62, 0.50, 0.42, 1)); bx("Yard_WallW", -1.4, -1.2, 5.9, 13.2, 0, 3.0, (0.60, 0.54, 0.46, 1)); bx("Yard_WallE", 7.2, 7.4, 5.9, 13.2, 0, 3.4, (0.62, 0.52, 0.46, 1))
    for r in range(4): y = 8.0 + 1.15 * r; bx(f"Plank{r}", 1.3, 6.9, y - .16, y + .16, .50, .54, WOOD); [bx(f"Trestle{r}{i}", x - .04, x + .04, y - .22, y + .22, 0, .50, WOOD_DK) for i, x in enumerate((1.7, 4.1, 6.5))]; [saint(f"Virgin{r}{i}", 1.6 + .56 * i, y, .54, .78, robe=BLUE, mantle=shade(BLUE, .85), blank=True) for i in range(10)]
    make_lathe("Bucket", (.4, 9.2, 0), [(0, .0), (.14, 0), (.17, .30), (0, .30)], (0.58, 0.60, 0.62, 1), segments=14); rod("Drainpipe", (7.05, 13.05, 0), (7.05, 13.05, 3.4), .06, RUST, 8)
    # the saint shop next door, across the gap
    SX = X + .2 + .8; bx("Gap_Floor", X + .2, SX, -.4, 5.8, -.2, -.02, (0.40, 0.38, 0.36, 1)); bx("Gap_End", X + .2, SX, 5.0, 5.2, 0, 3.5, (0.44, 0.42, 0.40, 1)); [bx(f"SaintShop_W{i}", SX, SX + .2, *q, (0.52, 0.60, 0.64, 1)) for i, q in enumerate(((-.2, .2, 0, 3.6), (2.0, 5.8, 0, 3.6), (.2, 2.0, 0, .75), (.2, 2.0, 2.45, 3.6)))]; bx("SaintShop_Back", SX + .95, SX + 1.05, -.2, 3.0, 0, 3.6, (0.46, 0.36, 0.34, 1)); [bx(f"SaintShop_Side{i}", SX + .2, SX + 1, y, y + .1, 0, 3.6, (0.46, 0.36, 0.34, 1)) for i, y in enumerate((-.2, 2.9))]
    for j, z in enumerate((.78, 1.32, 1.86)):
        bx(f"SaintShelf{j}", SX + .28, SX + .92, .0, 2.4, z - .03, z, WOOD_DK)
        for i in range(6): k = i + j; saint(f"ShelfSaint{j}{i}", SX + .52, .22 + .34 * i, z, .47 if j < 2 else .50, robe=(PLASTER, (0.76, 0.70, 0.60, 1))[k % 2], mantle=(BLUE, RED, (0.30, 0.24, 0.22, 1) if (i, j) == (2, 1) else OCH, BLUE)[k % 4], yaw=-math.pi / 2, child=(i, j) == (4, 0))
    # the front on the street, the shut bindery across the lane, the crooked street outside
    bx("Street", -14, 16, -5.2, -.2, -.35, -.10, (0.42, 0.40, 0.38, 1)); bx("Lane", -3.0, -.2, -5, 30, -.35, -.10, (0.42, 0.40, 0.38, 1)); bx("SaintFront", SX, SX + 6, -.2, 0, 0, 3.6, (0.52, 0.60, 0.64, 1)); placed(lambda: house_front("ShutBindery", 7.5, 2, (0.58, 0.46, 0.38, 1), [("shutter", 2.1, 2.4, (0.32, 0.38, 0.36, 1)), ("door", 5.6, 1.0, WOOD)], seed=2), (-3.2, -.2, -.1), yaw=math.pi / 2); placed(lambda: house_front("BinderyEnd", 7, 2, (0.58, 0.46, 0.38, 1), [("shutter", 4.4, 2.6, (0.36, 0.32, 0.28, 1))], seed=3), (-10.4, -.2, -.1))
    for i, (w, f, c, g) in enumerate(((6.5, 2, 2, [("shutter", 1.9, 2.3, (0.30, 0.40, 0.38, 1)), ("door", 4.9, 1.0, WOOD)]), (7, 3, 4, [("shop", 2.4, 2.6, (0.34, 0.42, 0.36, 1)), ("arch", 5.6, 1.1, WOOD)]), (6.5, 2, 7, [("shutter", 1.7, 2.2, (0.34, 0.34, 0.38, 1)), ("shutter", 4.8, 2.2, (0.36, 0.30, 0.26, 1))]))): placed(lambda: house_front(f"Opposite{i}", w, f, BARRIO[c], g, seed=i + 9, candles=True), (14 - 7.1 * i, -5.3, -.1), yaw=math.pi)
    out("benavides_pharmacy", gamma=.72)


if __name__ == "__main__": main()
