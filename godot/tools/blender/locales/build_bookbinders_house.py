"""The house of books in Poblano: hall, darkroom, kitchen — vol 9, draft 1 (2026-12-24).

A plain staging set, painted over from many angles; three plans stand in it. Built from
  ch9 69 "The house is books. The walls are books. The stairs are books with planks laid
     over them."; ch43b 30 "The hall was books … going up into the dark."
  ch9 67 "a row of identical black ledgers on the shelf"; ch18 40 "the long case in the hall,
     the one beside the front door, where the black ledgers are … the bottom shelf, on the
     left"; ch45 21 "There is a gap there the width of a large book"; ch28 22 "cheap, black …
     with red spines"
  ch70 44 "the mirror by the door"; ch28b 19 "Letter, on the hall table"; ch45 16 "The brass
     hand on the inside of the front door, which on this side holds nothing"
  ch3 63 "down the hall, past the stairs"; ch3 70 "the cupboard under the stairs, her
     mother’s darkroom, the old coal hole"; ch28 61 "go down the steps under the stairs into
     the darkroom"; ch48c 10 "three meters by two, with one door"
  ch11 6–12, 23 the bottles, red bulb, enlarger, timer, trays, the line; ch11b 51 the floor;
     ch41 10, 12 "at the sink … On the wall above the enlarger her mother’s calendar";
     ch48 6–7, 36–47 the jar of brushes, the apron on the hook behind the door, the copy lamp,
     the stool; ch48 54 "the upturned crate her mother kept under the sink"; ch19 14–15 the
     grey box of forty prints
  ch43b 42 "The kitchen was at the back of the house, down two steps, with a window onto a
     courtyard where a lemon tree was dying with great dignity in a tin bath."; ch28 57 "looked
     out at the street, at the shutters painted with dead bookbinders’ names"; ch36b 37 "From
     the kitchen you can see the top of the grove"; ch28 63 table, chairs, dresser, stove;
     ch45 14 "The chair at the end of the kitchen table … the rush seat"; ch48 11, 15, 24 the
     oilcloth with lemons, the one bulb, the fridge; ch70 34 cups on table, draining board, sill
x runs into the house from the street door (x 0). Hall x 0..8.6, y 0..3.7, open to 6.8 m;
the stairs climb east along the south wall; the darkroom lies under them, .4 lower,
x 5..8, y -.95..1.05; the kitchen is x 8.8..13.4, y -.5..3.7, .38 lower. Its courtyard has
a low wall, with a back street of shuttered binderies and the hill beyond it, so that the
window gives on the lemon tree, the painted shutters and the grove alike.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_tube, make_soft_box, make_lathe, make_prism
from _props.stage_kit_c9 import *

WALL, TRIM, TILE, YOLK = (0.40, 0.52, 0.47, 1), (0.30, 0.22, 0.17, 1), (0.46, 0.34, 0.28, 1), (0.88, 0.66, 0.16, 1)
LX, LY, LH = 8.6, 3.7, 6.8; S0, GO, RI, NS = 3.0, .26, .20, 17; TOP = NS * RI; SY0, SY1 = .32, 1.25
def tiles(name, x0, x1, y0, y1, z, a, b, s=.30):
    q = Batch(name)
    for i in range(int((x1 - x0) / s)):
        for j in range(int((y1 - y0) / s)):
            if (i + j) % 2: q.box(x0 + (i + .5) * s, y0 + (j + .5) * s, z, s - .01, s - .01, .004, b)
    q.done()


def hall():
    bx("Hall_Floor", -.2, LX, 0, LY, -.12, 0, TILE); tiles("Hall_Tiles", 0, LX - .1, 1.35, LY, 0, TILE, shade(TILE, .72))
    wall("Hall_W", "W", 0, LX, -.2, LY + .2, 3.4, WALL, [(2.35, 0, 2.75, 1.10)], .22, TRIM); wall("Hall_WUp", "W", 0, LX, -.2, LY + .2, LH - 3.4, WALL, [(2.35, .8, 2.3, 1.3)], .22, z=3.4); wall("Hall_N", "N", 0, LX, 0, LY, LH, WALL, [(3.75, 0, 2.05, .90)], .2, TRIM); wall("Hall_E", "E", 0, LX, -.2, LY + .2, LH, WALL, [(2.45, 0, 2.15, 1.0)], .2, TRIM)
    bx("Hall_S_Upper", -.2, LX + .2, -.2, 0, 2.2, LH, WALL); bx("Hall_S_Low", -.2, 4.95, -.2, 0, 0, 2.2, WALL); bx("Hall_S_Low2", 8.05, LX, -.2, 0, 0, 2.2, WALL); bx("Hall_Ceiling", -.2, LX + .2, -.2, LY + .2, LH, LH + .12, shade(WALL, .8)); [bx(f"Hall_Beam{i}", 1.1 + 2.1 * i, 1.3 + 2.1 * i, 0, LY, LH - .2, LH, TRIM) for i in range(4)]
    # the yellow door from inside: its glass, its bolt, the brass hand that holds nothing
    door("StreetDoor", "W", 0, 2.35, YOLK, w=1.10, h=2.3, frame=TRIM, t=.22, hinge=-1); flat("StreetDoor_Transom", "W", 0, 1.80, 2.90, -.12, -.04, 2.3, 2.38, TRIM); flat("StreetDoor_Fan", "W", 0, 1.82, 2.88, -.09, -.075, 2.38, 2.73, GLASS); make_soft_box("StreetDoor_Hand", (.05 - .1, 2.35, 1.52), (.07, .09, .17), BRASS, round=.4); flat("StreetDoor_Bolt", "W", 0, 1.95, 2.25, -.05, -.02, 1.22, 1.27, IRON)
    window("HallWindow", "W", 0, 2.35, 4.2, 5.7, 1.3, TRIM, 2, 3, t=.22)
    # the long case beside the front door: black ledgers with red spines on the bottom shelf, and the gap
    x0, x1 = .30, 3.05; F = lambda n, *a: flat(f"LongCase_{n}", "N", LY, *a); F("Back", x0, x1, 0, .03, 0, 2.5, shade(WOOD_DK, .7)); [F(f"Side{i}", u, u + .04, 0, .44, 0, 2.5, WOOD_DK) for i, u in enumerate((x0, (x0 + x1) / 2, x1 - .04))]; F("Top", x0 - .04, x1 + .04, 0, .48, 2.5, 2.57, WOOD_DK); F("Kick", x0, x1, 0, .40, 0, .10, shade(WOOD_DK, .8))
    b = Batch("LongCase_Ledgers"); rnd = random.Random(2)
    for z in (.10, .56): F(f"Shelf{z}", x0, x1, .02, .43, z, z + .03, WOOD_DK)
    for z, h in ((.13, .36), (.59, .36)):
        u = x0 + .07
        while u < x1 - .10:
            if z < .2 and x0 + .42 < u < x0 + .54: u = x0 + .56; continue          # the Humboldt stood here
            if abs(u + .02 - (x0 + x1) / 2) > .05: b.box(u + .02, LY - .20, z, .040, .30, h, (0.10, 0.10, 0.11, 1)); b.box(u + .02, LY - .354, z + .04, .041, .012, h - .08, (0.36, 0.12, 0.10, 1))
            u += .046
    b.done(); book_wall("LongCase_Upper", "N", LY, x0 + .04, x1 - .04, 1.02, 2.48, WOOD_DK, .38, .36, seed=3, back=False)
    book_wall("Books_N_High", "N", LY, .12, LX - .12, 2.75, LH - .25, WOOD_DK, .28, .37, seed=4); book_wall("Books_N", "N", LY, 4.42, 7.1, .1, 2.70, WOOD_DK, .28, .37, seed=5)
    door("MusicRoomDoor", "N", LY, 3.75, shade(WOOD, .8), w=.90, h=2.05, frame=TRIM)
    book_wall("Books_S", "S", 0, 1.95, S0 - .05, .1, LH - .25, WOOD_DK, .28, .37, seed=6); book_wall("Books_S_High", "S", 0, .12, 1.95, 2.35, LH - .25, WOOD_DK, .28, .37, seed=7)
    for i in range(6): a = S0 + .9 * i; e = min(a + .9, LX - .1); z = (min(e, S0 + NS * GO) - S0) / GO * RI + .06; book_wall(f"Books_S_Stair{i}", "S", 0, a, e, z, LH - .25, WOOD_DK, .28, .37, seed=8 + i)
    # the mirror by the door, the table where the letters come
    flat("Mirror_Frame", "S", 0, .42, 1.12, 0, .05, 1.10, 2.10, BRASS); flat("Mirror_Glass", "S", 0, .48, 1.06, .05, .058, 1.16, 2.04, (0.62, 0.68, 0.68, 1)); table("HallTable", 1.02, .42, 1.0, .40, .78, WOOD_DK); make_rot_box("Letter", (.95, .40, .784), (.22, .11, .006), (0.88, 0.85, 0.76, 1), yaw=.3); make_rot_box("Letter_Stamp", (1.03, .455, .789), (.03, .03, .004), (0.52, 0.24, 0.22, 1), yaw=.3); bowl("HallTable_Bowl", 1.36, .42, .78, (0.34, 0.44, 0.50, 1), .10, .06)
    # stairs: books with planks laid over them
    rnd = random.Random(12); b = Batch("Stair_Books")
    for i in range(NS):
        x, z = S0 + i * GO, i * RI
        for k in range(4):
            y = SY0 + .02; h = (RI - .035) / 4
            while y < SY1 - .06: w = min(rnd.uniform(.17, .30), SY1 - .02 - y); b.box(x + .15, y + w / 2, z + k * h, .26 + rnd.uniform(-.03, .02), w - .008, h - .003, shade(SPINES[rnd.randrange(10)], rnd.uniform(.85, 1.3))); y += w
        bx(f"Stair_Plank{i}", x - .03, x + GO + .02, SY0, SY1 + .02, z + RI - .035, z + RI, shade(WOOD, .95 + .05 * (i % 3))); bx(f"Stair_Core{i}", x + .28, x + .28 + GO, SY0 + .02, SY1 - .07, max(0, z - .10), z + .02, shade(WOOD_DK, .8)) if i else None
    b.done()
    beam("Stair_String", (S0, SY1 + .03, -.02), (S0 + NS * GO, SY1 + .03, TOP - .02), .05, .26, TRIM)
    make_soft_box("Newel", (S0 - .02, SY1 + .02, .62), (.12, .12, 1.24), TRIM, round=.15); ball("Newel_Ball", S0 - .02, SY1 + .02, 1.30, .075, TRIM); beam("Banister", (S0 - .02, SY1 + .02, 1.02), (S0 + NS * GO, SY1 + .02, TOP + .98), .06, .06, TRIM); [rod(f"Baluster{i}", (S0 + (i + .5) * GO, SY1 + .02, (i + 1) * RI - .02), (S0 + (i + .5) * GO, SY1 + .02, (i + .5) * RI + 1.0), .014, IRON) for i in range(NS)]
    a = S0 + NS * GO; bx("Landing", a, LX, 0, LY, TOP - .20, TOP, WOOD); bx("Landing_Edge", a - .04, a + .04, SY1, LY, TOP - .26, TOP + .02, TRIM); rod("Landing_Rail", (a, SY1, TOP + .96), (a, LY, TOP + .96), .03, TRIM); [rod(f"Landing_Bal{i}", (a, SY1 + .16 + .17 * i, TOP), (a, SY1 + .16 + .17 * i, TOP + .96), .013, IRON) for i in range(14)]; door("LandingDoor", "E", LX, 2.5, shade(WOOD, .7), w=.85, h=2.0, frame=TRIM, z=TOP)
    # under the stairs: the panelled side, the cupboard door standing open, its steps
    def under(x): return max(0.0, min(TOP - .22, (x - S0) / GO * RI - .16))
    y = SY1 + .01; n = 9; xs = [S0 + .35 + (6.60 - S0 - .35) * i / n for i in range(n + 1)]
    for i in range(n): loft(f"Stair_Panel{i}", [[(p, q, 0), (r, q, 0), (r, q, under(r)), (p, q, under(p))] for q in (y - .04, y) for p, r in ((xs[i] + .006, xs[i + 1] - .006),)], shade(WALL, .82 + .06 * (i % 2)))
    bx("Stair_PanelOver", 6.60, 7.42, y - .04, y, 2.02, TOP - .2, WALL); bx("Stair_PanelEnd", 7.42, LX, y - .04, y, 0, TOP - .2, WALL); [bx(f"Cupboard_Jamb{i}", u, u + .07, y - .10, y + .02, 0, 2.05, TRIM) for i, u in enumerate((6.53, 7.42))]; bx("Cupboard_Head", 6.53, 7.49, y - .10, y + .02, 2.02, 2.10, TRIM)
    make_rot_box("Cupboard_Door", (7.52, y + .43, 1.0), (.045, .82, 2.0), (0.30, 0.44, 0.42, 1), yaw=-.10); make_rot_box("Cupboard_DoorBattenA", (7.49, y + .43, .4), (.03, .76, .10), shade(TRIM, 1.1), yaw=-.10); make_rot_box("Cupboard_DoorBattenB", (7.49, y + .43, 1.65), (.03, .76, .10), shade(TRIM, 1.1), yaw=-.10); ball("Cupboard_Knob", 7.51, y + .77, 1.0, .035, BRASS); ball("Apron_Hook", 7.45, y + .42, 1.66, .02, BRASS); make_soft_box("Apron", (7.44, y + .44, 1.17), (.05, .46, .86), (0.50, 0.46, 0.38, 1), yaw=-.10, round=.3); make_soft_box("Apron_Bib", (7.44, y + .44, 1.55), (.04, .26, .22), (0.50, 0.46, 0.38, 1), yaw=-.10, round=.3)
    # small things on the walls, a lamp
    for i, (yy, z, w, h) in enumerate(((.85, 1.75, .34, .44), (.85, 2.45, .30, .36), (3.30, 2.65, .34, .30))): frame(f"HallPicture{i}", "W", 0, yy, z, w, h, WOOD_DK, (0.62, 0.58, 0.50, 1))
    rod("HallLamp_Cord", (5.0, 2.4, LH), (5.0, 2.4, 3.3), .010, BLACK); make_lathe("HallLamp", (5.0, 2.4, 2.98), [(.20, 0), (.07, .28), (.03, .32), (.02, .32), (.06, .27), (.185, 0)], (0.90, 0.80, 0.58, 1), segments=16, loop=True); ball("HallLamp_Bulb", 5.0, 2.4, 3.05, .05, FLAME)
    for i, (x, yy, n) in enumerate(((7.25, 3.48, 9), (3.18, 3.42, 7), (5.2, 1.52, 8), (6.05, 1.50, 6), (2.6, 1.4, 5))): books_flat(f"FloorBooks{i}", x, yy, 0, n, yaw=.4 * i, seed=i)


def darkroom():
    """the coal hole, .4 below the hall"""
    X0, X1, Y0, Y1, Z = 5.0, 8.0, -.95, 1.13, -.40; W = (0.66, 0.54, 0.50, 1); H = 2.2
    bx("Dark_Floor", X0 - .1, X1 + .1, Y0 - .1, Y1 + .1, Z - .1, Z, (0.40, 0.34, 0.31, 1)); bx("Dark_W", X0 - .12, X0, Y0, Y1, Z, H, W); bx("Dark_E", X1, X1 + .12, Y0 - .1, Y1 + .1, Z, H + .2, W); bx("Dark_S", X0 - .12, X1 + .12, Y0 - .12, Y0, Z, H + .2, W); bx("Dark_N0", X0, 6.60, Y1 - .03, Y1 + .05, Z, 2.0, W); bx("Dark_N1", 7.42, X1, Y1 - .03, Y1 + .05, Z, H, W); bx("Dark_N2", 6.6, 7.42, Y1 - .03, Y1 + .05, 2.02, H + .1, W); bx("Dark_Sill", 6.6, 7.42, Y1 - .05, SY1, -.4, 0, TRIM)
    make_prism("Dark_Soffit", (0, (Y0 + Y1) / 2, 0), [(X0 - .1, 1.28), (7.05, 2.12), (X1 + .1, 2.12), (X1 + .1, 2.3), (6.9, 2.3), (X0 - .1, 1.46)], Y1 - Y0 + .1, shade(W, .85), axis="Y"); [beam(f"Dark_Rib{i}", (X0 + .3 + .55 * i, Y0, 1.40 + .235 * i - .03), (X0 + .3 + .55 * i, Y1, 1.40 + .235 * i - .03), .06, .05, WOOD_DK) for i in range(4)]
    for i in range(2): bx(f"Dark_Step{i}", 6.6, 7.42, Y1 - .26 * (2 - i), Y1 - .03, Z, Z + .135 * (i + 1), shade(WOOD, .8))
    # the wet bench along the south wall: the sink, three trays
    bx("Bench_Top", X0 + .05, X1, Y0, Y0 + .56, Z + .84, Z + .88, WOOD); [bx(f"Bench_Leg{i}", x, x + .06, Y0 + .48, Y0 + .54, Z, Z + .84, WOOD_DK) for i, x in enumerate((X0 + .08, 5.95, 6.95, X1 - .08))]; bx("Bench_Shelf", X0 + .1, X1, Y0 + .02, Y0 + .46, Z + .30, Z + .33, WOOD_DK)
    for k, (x, c) in enumerate(((5.42, (0.72, 0.68, 0.62, 1)), (5.92, (0.60, 0.30, 0.28, 1)), (6.42, (0.40, 0.46, 0.48, 1)))): bx(f"Tray{k}_Base", x - .20, x + .20, Y0 + .10, Y0 + .48, Z + .88, Z + .895, c); [bx(f"Tray{k}_Side{j}", *s, Z + .88, Z + .95, c) for j, s in enumerate(((x - .21, x + .21, Y0 + .08, Y0 + .10), (x - .21, x + .21, Y0 + .48, Y0 + .50), (x - .21, x - .19, Y0 + .08, Y0 + .50), (x + .19, x + .21, Y0 + .08, Y0 + .50)))]; bx(f"Tray{k}_Liquid", x - .19, x + .19, Y0 + .10, Y0 + .48, Z + .895, Z + .925, (0.44, 0.36, 0.34, 1))
    s = 7.12; bx("Sink", s - .28, s + .28, Y0 + .02, Y0 + .60, Z + .70, Z + .74, PLASTER); [bx(f"Sink_Side{j}", *q, Z + .70, Z + .98, PLASTER) for j, q in enumerate(((s - .30, s - .25, Y0 + .02, Y0 + .62), (s + .25, s + .30, Y0 + .02, Y0 + .62), (s - .30, s + .30, Y0 + .57, Y0 + .62), (s - .30, s + .30, Y0, Y0 + .05)))]; make_tube("Sink_Tap", [(s, Y0 + .02, Z + 1.18), (s, Y0 + .16, Z + 1.18), (s, Y0 + .18, Z + 1.10)], .014, BRASS, segments=8); crate("Sink_Crate", s, Y0 + .32, Z + .0, WOOD, 0, .46, .34, .28)
    bx("BottleShelf", X0 + .55, 7.7, Y0, Y0 + .17, Z + 1.42, Z + 1.445, WOOD_DK)
    for i, (x, c, h) in enumerate(((5.75, (0.34, 0.20, 0.12, 1), .24), (5.95, (0.34, 0.20, 0.12, 1), .24), (6.15, (0.34, 0.20, 0.12, 1), .24), (6.38, (0.62, 0.62, 0.58, 1), .20), (6.55, (0.24, 0.32, 0.26, 1), .22))): bottle(f"Chemical{i}", x, Y0 + .09, Z + 1.445, c, h, .052); make_cyl(f"Chemical{i}_Label", (x, Y0 + .09, Z + 1.445 + h * .28), .054, h * .26, (0.84, 0.80, 0.70, 1), segments=12)
    make_lathe("BrushJar", (6.76, Y0 + .09, Z + 1.445), [(0, 0), (.04, 0), (.045, .11), (0, .11)], (0.70, 0.76, 0.74, 1), segments=12); [rod(f"Brush{i}", (6.76, Y0 + .09, Z + 1.50), (6.74 + .025 * i, Y0 + .08 + .015 * (i % 2), Z + 1.70), .005, WOOD, 5) for i in range(4)]; bx("Timer", 6.95, 7.11, Y0 + .02, Y0 + .10, Z + 1.445, Z + 1.61, (0.22, 0.24, 0.25, 1)); make_cyl("Timer_Face", (7.03, Y0 + .105, Z + 1.53), .062, .012, WHITE, axis="Y", segments=20); rod("Timer_Hand", (7.03, Y0 + .115, Z + 1.53), (7.05, Y0 + .115, Z + 1.575), .004, BLACK, 5)
    # the dry side: the enlarger on the east wall, the calendar on its nail above it, the copy lamp
    bx("Dry_Top", X1 - .55, X1, Y0 + .60, Y1 - .05, Z + .80, Z + .84, WOOD); bx("Dry_Side", X1 - .52, X1, Y0 + .60, Y0 + .64, Z, Z + .80, WOOD_DK); bx("Dry_Side2", X1 - .52, X1, Y1 - .10, Y1 - .06, Z, Z + .80, WOOD_DK); bx("Dry_Shelf", X1 - .50, X1, Y0 + .64, Y1 - .10, Z + .38, Z + .41, WOOD_DK); ex, ey = X1 - .26, .10
    bx("Enlarger_Base", ex - .22, ex + .20, ey - .24, ey + .24, Z + .84, Z + .87, (0.72, 0.70, 0.64, 1)); rod("Enlarger_Column", (ex + .16, ey, Z + .87), (ex + .10, ey, Z + 1.58), .022, STEEL, 8); make_lathe("Enlarger_Head", (ex - .04, ey, Z + 1.30), [(0, 0), (.035, 0), (.035, .06), (.09, .09), (.10, .22), (.06, .34), (0, .36)], (0.20, 0.21, 0.23, 1), segments=16); bx("Enlarger_Arm", ex - .02, ex + .14, ey - .03, ey + .03, Z + 1.42, Z + 1.47, STEEL)
    flat("Calendar", "E", X1, .30, .62, 0, .012, Z + 1.55, Z + 2.03, (0.88, 0.86, 0.80, 1)); flat("Calendar_Picture", "E", X1, .32, .60, .012, .016, Z + 1.80, Z + 2.01, (0.32, 0.52, 0.66, 1)); [flat(f"Calendar_Row{i}", "E", X1, .33, .59, .012, .015, Z + 1.60 + .038 * i, Z + 1.605 + .038 * i, (0.40, 0.38, 0.36, 1)) for i in range(5)]; ball("Calendar_Nail", X1 - .01, .46, Z + 2.05, .012, IRON)
    bx("PrintBox", X1 - .46, X1 - .10, .62, .92, Z + .84, Z + .92, (0.54, 0.54, 0.54, 1)); bx("PrintBox_Lid", X1 - .465, X1 - .095, .615, .925, Z + .92, Z + .945, (0.60, 0.60, 0.60, 1)); [bx(f"PaperBox{i}", X1 - .44 + .02 * i, X1 - .08, -.25 + .28 * i, -.02 + .28 * i, Z + .41, Z + .41 + .10 + .05 * i, c) for i, c in enumerate(((0.66, 0.56, 0.30, 1), (0.34, 0.36, 0.40, 1), (0.60, 0.36, 0.26, 1)))]
    # the line and what hangs on it; the red bulb
    make_tube("DryLine", catenary((X0, -.46, Z + 1.62), (X1, -.40, Z + 1.90), .06, 8), .006, (0.80, 0.76, 0.66, 1), segments=5)
    P = lambda f: (X0 + 3 * f, -.46 + .06 * f, Z + 1.62 + .28 * f - .24 * f * (1 - f) - .02)
    for i, f in enumerate((.10, .16, .22, .28, .34, .40)): x, y, z = P(f); bx(f"Negative{i}", x - .02, x + .02, y - .004, y + .004, z - .66 + .05 * (i % 3), z, (0.16, 0.12, 0.12, 1)); bx(f"NegPeg{i}", x - .012, x + .012, y - .012, y + .012, z - .02, z + .05, WOOD)
    for i, f in enumerate((.52, .66)): x, y, z = P(f); make_rot_box(f"Print{i}", (x, y, z - .15), (.30, .008, .24), (0.82, 0.80, 0.76, 1), yaw=-.07); make_rot_box(f"Print{i}_Image", (x, y + .006, z - .15), (.26, .006, .20), (0.34, 0.33, 0.33, 1), yaw=-.07); make_rot_box(f"Print{i}_ImageB", (x, y - .006, z - .15), (.26, .006, .20), (0.34, 0.33, 0.33, 1), yaw=-.07); [bx(f"PrintPeg{i}{k:+d}", x + k * .10 - .012, x + k * .10 + .012, y - .013, y + .013, z - .05, z + .04, WOOD) for k in (-1, 1)]
    rod("RedBulb_Cord", (6.35, -.25, 1.86), (6.35, -.25, 1.62), .008, BLACK); make_cyl("RedBulb_Socket", (6.35, -.25, 1.60), .022, .06, BLACK, segments=10); ball("RedBulb", 6.35, -.25, 1.53, .045, (0.90, 0.12, 0.08, 1), squash=1.2)
    # left of the door, in the low end: shelves, the camera bag; the stool
    for i, z in enumerate((.35, .78, 1.15)): bx(f"LowShelf{i}", X0, 6.35, Y1 - .30, Y1 - .03, Z + z, Z + z + .025, WOOD_DK)
    books("LowShelf_Albums", X0 + .06, 6.0, Y1 - .28, Y1 - .04, Z + .375, 31, top=.30); [bx(f"LowShelf_Box{i}", X0 + .10 + .32 * i, X0 + .38 + .32 * i, Y1 - .28, Y1 - .05, Z + .805, Z + .92 + .04 * (i % 2), ((0.62, 0.58, 0.48, 1), (0.40, 0.36, 0.34, 1), (0.66, 0.50, 0.28, 1), (0.36, 0.42, 0.46, 1))[i]) for i in range(4)]
    make_soft_box("CameraBag", (5.95, Y1 - .19, Z + 1.29), (.34, .22, .22), (0.30, 0.22, 0.16, 1), round=.3); make_tube("CameraBag_Strap", [(5.80, Y1 - .19, Z + 1.36), (5.95, Y1 - .24, Z + 1.47), (6.10, Y1 - .19, Z + 1.36)], .010, WOOD_DK, segments=6); stool("DarkStool", 6.15, .28, .60, WOOD, .16, Z)
    bx("CopyLamp_Base", X1 - .42, X1 - .30, -.32, -.20, Z + .84, Z + .86, IRON); make_tube("CopyLamp_Arm", [(X1 - .36, -.26, Z + .86), (X1 - .30, -.28, Z + 1.10), (X1 - .34, -.20, Z + 1.24)], .010, IRON, segments=6); make_lathe("CopyLamp_Shade", (X1 - .35, -.17, Z + 1.15), [(.075, 0), (.03, .10), (.02, .10), (.065, 0)], (0.24, 0.32, 0.30, 1), segments=14, loop=True)


def kitchen():
    X0, X1, Y0, Y1, Z, H = 8.8, 13.4, -.5, 3.7, -.38, 2.95; W = (0.44, 0.56, 0.50, 1); GRN = (0.28, 0.42, 0.37, 1)
    bx("Kit_Floor", X0 - .2, X1 + .2, Y0 - .2, Y1 + .2, Z - .12, Z, (0.54, 0.38, 0.30, 1)); tiles("Kit_Tiles", X0, X1, Y0, Y1, Z, 0, (0.40, 0.29, 0.25, 1), .28)
    wall("Kit_W", "W", X0, X1, Y0 - .2, Y1 + .2, H, W, [(2.45, .38, 2.53, 1.0)], .2, TRIM, z=Z); wall("Kit_E", "E", X0, X1, Y0 - .2, Y1 + .2, H, W, [(1.75, 1.0, 2.45, 1.35)], .2, TRIM, z=Z); wall("Kit_N", "N", X0, X1, Y0, Y1, H, W, (), .2, TRIM, z=Z); wall("Kit_S", "S", X0, X1, Y0, Y1, H, W, [(9.45, .0, 2.05, .85)], .2, TRIM, z=Z); bx("Kit_Ceiling", X0 - .2, X1 + .2, Y0 - .2, Y1 + .2, Z + H, Z + H + .12, shade(W, 1.1)); [bx(f"Kit_Beam{i}", 9.9 + 1.2 * i, 10.05 + 1.2 * i, Y0, Y1, Z + H - .14, Z + H, TRIM) for i in range(3)]
    [bx(f"Kit_DoorCase{i}", X0 - .2, X0 + .03, a, b, Z if i < 2 else 2.15, 2.15 if i < 2 else 2.24, TRIM) for i, (a, b) in enumerate(((1.87, 1.95), (2.95, 3.03), (1.87, 3.03)))]; bx("Kit_StepA", X0 - .2, X0 + .32, 1.95, 2.95, Z, Z + .19, shade(WOOD, .9)); bx("Kit_StepB", X0 - .22, X0 + .02, 1.95, 2.95, Z, 0, shade(WOOD, .9)); door("BackDoor", "S", Y0, 9.45, GRN, w=.85, h=2.05, frame=TRIM, z=Z)
    window("Kit_Window", "E", X1, 1.75, Z + 1.0, Z + 2.45, 1.35, GRN, 2, 2, sill=.24)
    fridge("Fridge", "E", X1, 2.92, 3.58, 1.62, z=Z); ball("Fridge_Pineapple", X1 - .685, 3.2, Z + 1.36, .03, (0.86, 0.66, 0.22, 1), squash=1.3); flat("Fridge_List", "E", X1, 3.10, 3.24, .67, .676, Z + 1.13, Z + 1.32, WHITE); stove("Stove", "E", X1, .02, .72, z=Z); coffee_pot("CoffeePot", X1 - .46, .56, Z + .945, (0.62, 0.62, 0.62, 1), 2.4, 1.15); [flat(f"Stove_Tiles{i}", "E", X1, Y0, .85, 0, .012, Z + .90 + .30 * i, Z + 1.19 + .30 * i, shade((0.82, 0.80, 0.72, 1), .96 + .06 * (i % 2))) for i in range(3)]
    kitchen_run("Counter", "S", Y0, 10.35, 13.35, GRN, WOOD, z=Z, sink=11.2); flat("DrainBoard", "S", Y0, 11.55, 12.15, .10, .55, Z + .88, Z + .90, shade(WOOD, 1.2)); [flat(f"DrainRib{i}", "S", Y0, 11.6 + .09 * i, 11.63 + .09 * i, .12, .53, Z + .90, Z + .915, shade(WOOD, 1.3)) for i in range(6)]
    for i, (x, y) in enumerate(((11.68, -.18), (11.84, -.10), (12.0, -.22))): cup(f"DrainCup{i}", x, y, Z + .915, (WHITE, (0.44, 0.54, 0.62, 1), (0.72, 0.42, 0.34, 1))[i])
    bx("PlateShelf", 10.6, 12.9, Y0, Y0 + .24, Z + 1.55, Z + 1.58, WOOD_DK); bx("PlateShelfB", 10.6, 12.9, Y0, Y0 + .24, Z + 1.98, Z + 2.01, WOOD_DK)
    for i in range(9): make_lathe(f"ShelfJar{i}", (10.75 + .25 * i, Y0 + .12, Z + (1.58 if i % 2 else 2.01)), [(0, 0), (.055, 0), (.06, .13), (.045, .16), (.05, .19), (0, .19)], ((0.70, 0.50, 0.30, 1), (0.42, 0.50, 0.44, 1), (0.74, 0.70, 0.60, 1), (0.52, 0.30, 0.24, 1))[i % 4], segments=12)
    # the dresser, the table with its lemon oilcloth, the chair nobody sits in
    D = lambda n, *a: flat(f"Dresser_{n}", "N", Y1, *a); D("Base", 9.75, 11.35, 0, .50, Z, Z + .86, WOOD_DK); D("Top", 9.70, 11.40, 0, .54, Z + .86, Z + .90, WOOD); [D(f"Drawer{i}", 9.80 + .515 * i, 10.27 + .515 * i, .50, .52, Z + .62, Z + .82, WOOD) for i in range(3)]; [D(f"Door{i}", 9.80 + .515 * i, 10.27 + .515 * i, .50, .52, Z + .08, Z + .58, WOOD) for i in range(3)]; D("Back", 9.80, 11.30, 0, .03, Z + .90, Z + 2.10, shade(WOOD_DK, .8)); [D(f"Upright{i}", u, u + .04, 0, .28, Z + .90, Z + 2.10, WOOD_DK) for i, u in enumerate((9.80, 11.26))]; D("Cap", 9.74, 11.36, 0, .32, Z + 2.10, Z + 2.16, WOOD_DK)
    for k, z in enumerate((1.28, 1.68)):
        D(f"Shelf{k}", 9.84, 11.26, 0, .26, Z + z, Z + z + .025, WOOD_DK); [make_cyl(f"Dresser_Plate{k}{i}", (10.0 + .235 * i, Y1 - .06, Z + z + .135), .10, .015, ((0.80, 0.80, 0.76, 1), (0.50, 0.60, 0.66, 1))[(i + k) % 2], axis="Y", segments=18) for i in range(6)]
    books("Dresser_Books", 9.95, 10.7, Y1 - .34, Y1 - .08, Z + .90, 44, top=.26); cup("Dresser_Cup", 11.0, Y1 - .25, Z + .90)
    tx, ty = 10.95, 1.85; table("KitTable", tx, ty, 1.55, .92, .75, WOOD, z=Z); bx("Oilcloth", tx - .80, tx + .80, ty - .48, ty + .48, Z + .75, Z + .757, (0.86, 0.84, 0.70, 1)); [bx(f"Oilcloth_Hem{i}", *q, Z + .60, Z + .757, (0.84, 0.82, 0.66, 1)) for i, q in enumerate(((tx - .80, tx + .80, ty - .485, ty - .475), (tx - .80, tx + .80, ty + .475, ty + .485), (tx - .805, tx - .795, ty - .48, ty + .48), (tx + .795, tx + .805, ty - .48, ty + .48)))]
    b = Batch("Oilcloth_Lemons"); [b.box(tx - .68 + .17 * i, ty - .38 + .19 * j + .05 * (i % 2), Z + .757, .07, .05, .003, (0.88, 0.74, 0.22, 1), yaw=.6 * (i + j)) for i in range(9) for j in range(5)]; b.done()
    cup("TableCupA", tx - .30, ty + .15, Z + .76, (0.72, 0.42, 0.34, 1)); cup("TableCupB", tx + .36, ty - .18, Z + .76); bx("Notebook", tx - .10, tx + .10, ty - .32, ty - .06, Z + .76, Z + .78, (0.20, 0.22, 0.26, 1)); books_flat("TableBooks", tx + .55, ty + .25, Z + .76, 3, seed=3)
    chair("ChairN", tx - .15, ty + .72, 0.0, z=Z); chair("ChairS", tx - .30, ty - .74, math.pi, z=Z); chair("ChairS2", tx + .42, ty - .76, math.pi + .15, z=Z); chair("ChairW", tx - 1.06, ty - .02, math.pi / 2 + .1, (0.34, 0.24, 0.18, 1), z=Z)
    chair("RushChair", tx + 1.05, ty + .02, -math.pi / 2, WOOD_DK, z=Z, slats=2); make_soft_box("RushChair_Seat", (tx + 1.05, ty + .02, Z + .475), (.40, .40, .05), (0.72, 0.60, 0.36, 1), round=.4, puff=-.02)
    rod("KitBulb_Cord", (tx, ty, Z + H), (tx, ty, Z + 2.12), .008, BLACK); ball("KitBulb", tx, ty, Z + 2.05, .05, FLAME, squash=1.2); rug("KitMat", 11.3, 12.6, .28, .95, (0.50, 0.30, 0.28, 1), z=Z)
    make_tube("Utensils_Rail", [(13.33, -.42, Z + 1.75), (13.33, .10, Z + 1.75)], .008, STEEL, segments=6); [rod(f"Utensil{i}", (13.33, -.36 + .14 * i, Z + 1.74), (13.33, -.36 + .14 * i, Z + 1.46), .010, STEEL) for i in range(4)]


def outside():
    # the courtyard and its lemon tree, the back street of shuttered binderies, the hill
    bx("Court_Floor", 13.6, 18.2, -4, 7.5, -.9, -.62, (0.52, 0.47, 0.42, 1)); bx("Court_WallE", 18.2, 18.45, -4, 7.5, -2.6, .42, (0.66, 0.52, 0.44, 1)); bx("Court_WallN", 13.6, 18.2, 7.5, 7.75, -1, 2.2, (0.62, 0.54, 0.46, 1)); bx("Court_WallS", 13.6, 18.2, -4.25, -4, -1, 2.2, (0.62, 0.54, 0.46, 1))
    make_lathe("TinBath", (15.6, 1.35, -.62), [(0, 0), (.46, 0), (.56, .48), (.60, .50), (.60, .53), (.52, .53), (.44, .42), (0, .42)], (0.60, 0.62, 0.62, 1), segments=20); make_tube("LemonTree_Trunk", [(15.6, 1.35, -.25), (15.66, 1.42, .35), (15.55, 1.30, .85)], .05, WOOD_DK, segments=7)
    rnd = random.Random(3); sp = []
    for i in range(8): a = i * 2.399; L = .35 + .35 * rnd.random(); p = (15.56 + math.cos(a) * L, 1.32 + math.sin(a) * L, .95 + .55 * rnd.random()); rod(f"LemonTree_Branch{i}", (15.56, 1.31, .72), p, .018, WOOD_DK, 5); sp.append((*p, .15 + .08 * rnd.random(), .20)) if i % 4 else None
    leafage("LemonTree_Leaves", sp, (0.50, 0.50, 0.24, 1), 1); [ball(f"Lemon{i}", 15.56 + math.cos(i * 2.1) * .42, 1.32 + math.sin(i * 2.1) * .42, .92 + .1 * i, .04, (0.88, 0.74, 0.22, 1), squash=1.2) for i in range(4)]
    bx("BackStreet", 18.45, 23.2, -30, 34, -2.7, -2.45, (0.44, 0.42, 0.40, 1))
    for i, (w, c, g) in enumerate(((7.5, 0, [("shutter", 2.0, 2.3, (0.30, 0.40, 0.38, 1)), ("shutter", 5.4, 2.3, (0.34, 0.32, 0.30, 1))]), (6.0, 2, [("shutter", 1.8, 2.2, (0.36, 0.30, 0.26, 1)), ("door", 4.4, 1.0, WOOD)]), (7.0, 4, [("shutter", 1.9, 2.4, (0.28, 0.36, 0.42, 1)), ("shutter", 5.1, 2.4, (0.30, 0.40, 0.36, 1))]), (6.5, 6, [("shutter", 3.2, 2.6, (0.36, 0.34, 0.32, 1))]))): placed(lambda: house_front(f"Bindery{i}", w, 1, shade(BARRIO[c], 1.05), g, depth=5, seed=i, g=3.0), (23.4, 13.6 - 7.4 * i + (7.4 - w) / 2, -2.45), yaw=-math.pi / 2)
    hill = lambda x, y: -3 + 48 * max(0, min(1, (x - 32) / 95)) ** 1.15 + 5 * math.sin(y * .06); painted_ground("Hill", 29, 150, -80, 90, 5, hill, lambda x, y, z: (0.32, 0.42, 0.26, 1), skirt=25); barrio("HillHouses", hill, 32, 88, -60, 70, 210, seed=4, face=-math.pi / 2, size=(3, 6)); green("Grove", hill, 88, 145, -75, 85, 260, seed=2, r=(2.5, 5), keep=lambda x, y: math.hypot(x - 118, y - 8) > 13); green("HillGreen", hill, 34, 90, -60, 70, 90, seed=3, r=(1, 2.4))
    # the street side
    bx("Street", -5.6, -.2, -26, 30, -.5, -.28, (0.42, 0.40, 0.38, 1)); [placed(lambda: house_front(f"Opposite{i}", 7, 2, BARRIO[(i * 2) % 9], [("shutter", 2, 2.2, (0.34, 0.40, 0.36, 1)), ("door", 5, 1.0, WOOD)], seed=i + 5), (-5.8, -9 + 7.2 * i, -.28), yaw=math.pi / 2) for i in range(3)]


def main():
    clear_scene(); hall(); darkroom(); kitchen(); outside(); out("bookbinders_house", gamma=.72)


if __name__ == "__main__": main()
