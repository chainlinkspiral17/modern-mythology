"""The professor's library and bindery, upstairs in Poblano — vol 9, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
  vol9_ch67_binding 20–24 "The library smelled of hide glue and beeswax and the hot iron … The
     long table under the window was covered with the things a binder uses …: bone folders, a
     lying press, a sewing frame strung with linen cords, a pot of paste with a brush standing in
     it, a stack of boards cut to size, and a skin of dark red leather, soft as a glove … The
     ledger leaves were on the sewing frame"; 27 the stool; 47–49 the hammer, silk; ch67b 7 the
     scissors; 62–63 "out of the window at Poblano, at the candles burnt down in every window"
  ch60c 17 "in the library, sitting at his workbench … on the end of the bench, folded over
     itself like a sleeping cat, lay a skin of dark red leather"; 19 "I had taken that library
     apart shelf by shelf"
  ch9 71 "at a long table under a green lamp with pots of red and gold and a brush made of
     three hairs"; ch35 14 "the office on the middle floor … at his worktable under the green
     lamp"; ch70 53 "He has given me the desk by the window and a stack of paper and a pen"
Room x 0..6.4, y 0..5.2, 3.4 m high. The window is in the west wall (x 0) over the street,
4.6 m up. The long table runs from under the window into the room, so that it is "under the
window" and the painting's view down its length to the glass is there too. The desk by the
window stands to its left. The door is in the east wall.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_tube, make_soft_box, make_lathe
from _props.stage_kit_c9 import *

WALL, TRIM, FLOOR = (0.44, 0.52, 0.46, 1), (0.28, 0.20, 0.15, 1), (0.44, 0.31, 0.21, 1); PAPER, RED = (0.86, 0.82, 0.70, 1), (0.42, 0.10, 0.10, 1)


def main():
    clear_scene(); H = 3.4; T = .82
    room("Library", 0, 6.4, 0, 5.2, H, WALL, FLOOR, shade(WALL, 1.1), {"W": [(2.75, .92, 2.90, 2.6)], "E": [(4.3, 0, 2.1, .95)]}, base=TRIM, boards=.18); window("Window", "W", 0, 2.75, .92, 2.90, 2.6, TRIM, 4, 2, sill=.20); door("Door", "E", 6.4, 4.3, shade(WOOD, .8), w=.95, h=2.1, frame=TRIM); [bx(f"Beam{i}", .9 + 1.5 * i, 1.08 + 1.5 * i, 0, 5.2, H - .2, H, TRIM) for i in range(4)]
    book_wall("Books_N", "N", 5.2, .05, 6.35, .1, H - .22, TRIM, .30, .37, seed=2); book_wall("Books_S", "S", 0, .05, 6.35, .1, H - .22, TRIM, .30, .37, seed=3); book_wall("Books_E", "E", 6.4, .32, 3.70, .1, H - .22, TRIM, .30, .37, seed=4); book_wall("Books_EHigh", "E", 6.4, 3.70, 4.88, 2.33, H - .22, TRIM, .30, .37, seed=5); book_wall("Books_WL", "W", 0, .32, 1.30, 1.55, H - .22, TRIM, .26, .37, seed=6); book_wall("Books_WR", "W", 0, 4.22, 4.88, .1, H - .22, TRIM, .28, .37, seed=7)
    # the long table, end on under the window
    x0, x1, y0, y1 = .32, 3.75, 2.30, 3.32; bx("Table_Top", x0, x1, y0, y1, T - .06, T, WOOD); [bx(f"Table_Leg{i}", x, x + .10, y, y + .10, 0, T - .06, WOOD_DK) for i, (x, y) in enumerate(((x0 + .05, y0 + .05), (x1 - .15, y0 + .05), (x0 + .05, y1 - .15), (x1 - .15, y1 - .15)))]; [bx(f"Table_Rail{i}", x0 + .1, x1 - .1, y, y + .04, T - .20, T - .06, WOOD_DK) for i, y in enumerate((y0 + .07, y1 - .11))]; bx("Table_Shelf", x0 + .1, x1 - .1, y0 + .1, y1 - .1, .20, .23, WOOD_DK)
    for i in range(5): books_flat(f"UnderTable{i}", .75 + .62 * i, 2.80 + .1 * (i % 2), .23, 5 + i % 3, seed=20 + i, w=.34, d=.26)
    # the sewing frame with its linen cords and the ledger's leaves on it
    fx, fy = 2.55, 3.02; bx("SewFrame_Bed", fx - .40, fx + .40, fy - .20, fy + .20, T, T + .035, (0.56, 0.40, 0.26, 1)); [make_lathe(f"SewFrame_Post{k:+d}", (fx + k * .35, fy - .14, T + .035), [(0, 0), (.025, 0), (.022, .06), (.016, .08), (.016, .46), (.024, .48), (0, .52)], (0.50, 0.35, 0.23, 1), segments=10) for k in (-1, 1)]; rod("SewFrame_Bar", (fx - .40, fy - .14, T + .42), (fx + .40, fy - .14, T + .42), .018, (0.56, 0.40, 0.26, 1), 8); [rod(f"SewFrame_Cord{i}", (fx - .20 + .10 * i, fy - .14, T + .42), (fx - .20 + .10 * i, fy - .14, T + .035), .005, (0.82, 0.76, 0.62, 1), 5) for i in range(5)]
    [bx(f"Leaves_{i}", fx - .24, fx + .24, fy - .135, fy + .18, T + .036 + .009 * i, T + .043 + .009 * i, shade(PAPER, 1.0 - .03 * (i % 2))) for i in range(9)]
    # the lying press, the pot of paste, the boards, the tools, the red skin on the end
    lx, ly = 1.25, 2.62; [bx(f"Press_Cheek{k:+d}", lx - .32, lx + .32, ly + k * .12 - .07, ly + k * .12 + .07, T + .02, T + .19, (0.48, 0.34, 0.22, 1)) for k in (-1, 1)]; bx("Press_Book", lx - .17, lx + .17, ly - .05, ly + .05, T + .06, T + .30, (0.50, 0.44, 0.32, 1)); [make_cyl(f"Press_Screw{k:+d}", (lx + k * .25, ly, T + .105), .022, .56, (0.62, 0.50, 0.34, 1), axis="Y", segments=10) for k in (-1, 1)]; [make_cyl(f"Press_Nut{k:+d}", (lx + k * .25, ly - .27, T + .105), .05, .06, (0.44, 0.31, 0.21, 1), axis="Y", segments=12) for k in (-1, 1)]
    make_lathe("PastePot", (3.28, 2.58, T), [(0, 0), (.085, 0), (.095, .13), (.10, .14), (.088, .14), (.08, .09), (0, .09)], (0.78, 0.74, 0.64, 1), segments=18); rod("PasteBrush", (3.27, 2.57, T + .05), (3.36, 2.50, T + .34), .011, WOOD, 7); rod("PasteBrush_Band", (3.30, 2.55, T + .13), (3.31, 2.54, T + .17), .019, BRASS, 8)
    [bx(f"Board{i}", .55 + .01 * (i % 3), .93 + .01 * (i % 3), 2.42, 2.96, T + .016 * i, T + .014 + .016 * i, shade((0.60, 0.52, 0.40, 1), .9 + .06 * (i % 3))) for i in range(9)]
    rows = []                                                # leather, folded over itself and hanging off the end of the table
    for i in range(13):
        s = i / 12 * 1.15; row = []
        for j in range(9):
            v = j / 8; w = .46 * (1 - .25 * abs(2 * v - 1) ** 3); xx = 2.98 + s; zz = T + .012 + .018 * math.sin(s * 9 + v * 4) ** 2 + (.05 * math.exp(-((s - .35) / .1) ** 2) if v > .4 else 0)
            if xx > x1 + .01: d = xx - x1; xx = x1 + .025 + .03 * math.sin(v * 9); zz = T - d + .02
            row.append((xx, y0 + .18 + (v - .5) * 2 * w * .5 + .22 + .04 * math.sin(s * 5), zz))
        rows.append(row)
    k = [r for r in rows]; loft("RedLeather", [[(x, y, z) for x, y, z in r] + [(x + (.012 if x > x1 else 0), y, z + (.012 if x <= x1 else 0)) for x, y, z in r[::-1]] for r in k], RED)
    for i, (x, y, a, L, c) in enumerate(((2.0, 2.45, .3, .19, (0.88, 0.82, 0.66, 1)), (2.08, 2.56, .5, .16, (0.88, 0.82, 0.66, 1)), (2.30, 2.44, -.2, .22, STEEL), (1.85, 2.74, .9, .20, (0.88, 0.82, 0.66, 1)))): make_rot_box(f"BoneFolder{i}", (x, y, T + .006), (L, .028, .010), c, yaw=a)
    make_rot_box("Hammer_Shaft", (1.92, 3.10, T + .025), (.24, .022, .022), WOOD, yaw=.4); make_rot_box("Hammer_Head", (2.03, 3.15, T + .03), (.045, .11, .045), STEEL, yaw=.4); make_cyl("Thread", (1.70, 3.05, T + .05), .045, .10, (0.84, 0.78, 0.64, 1), segments=14); make_cyl("SilkRed", (1.60, 2.93, T + .025), .022, .05, (0.62, 0.16, 0.14, 1), segments=10); make_cyl("SilkGold", (1.66, 2.90, T + .025), .022, .05, (0.80, 0.62, 0.24, 1), segments=10); [make_rot_box(f"Scissors{i}", (2.06, 2.92, T + .008 + .004 * i), (.18, .018, .006), STEEL, yaw=1.0 + .22 * i) for i in range(2)]; bx("LooseLeaves", 2.66, 2.98, 2.36, 2.70, T, T + .03, PAPER)
    # the green lamp over the pots of red and gold
    make_cyl("GreenLamp_Base", (.72, 3.14, T + .015), .09, .03, BRASS, segments=18); rod("GreenLamp_Post", (.72, 3.14, T + .03), (.72, 3.14, T + .40), .012, BRASS, 8); make_soft_box("GreenLamp_Shade", (.78, 3.14, T + .42), (.17, .36, .10), (0.18, 0.46, 0.30, 1), round=.45); bx("GreenLamp_Glow", .72, .84, 3.0, 3.28, T + .362, T + .372, FLAME)
    for i, (x, y, c) in enumerate(((1.02, 3.16, (0.66, 0.12, 0.10, 1)), (1.14, 3.10, (0.84, 0.66, 0.24, 1)), (1.10, 3.22, (0.20, 0.22, 0.34, 1)))): make_lathe(f"InkPot{i}", (x, y, T), [(0, 0), (.032, 0), (.034, .045), (.026, .055), (.026, .05), (0, .05)], (0.76, 0.76, 0.72, 1), segments=12); make_cyl(f"InkPot{i}_Ink", (x, y, T + .052), .024, .006, c, segments=12)
    rod("ThreeHairBrush", (1.22, 3.05, T + .008), (1.40, 3.12, T + .008), .004, WOOD_DK, 5); make_rot_box("Capital_Sheet", (1.02, 2.88, T + .003), (.30, .22, .003), PAPER, yaw=.1); make_rot_box("Capital_M", (.95, 2.90, T + .007), (.07, .07, .002), (0.66, 0.14, 0.12, 1), yaw=.1)
    stool("BinderStool", 2.35, 1.86, .66, WOOD_DK, .18); chair("BinderChair", 1.45, 3.78, .1, WOOD_DK)
    # the desk by the window, a stack of blank paper and a pen
    bx("Desk_Top", .32, 1.02, .42, 1.78, .73, .77, WOOD); [bx(f"Desk_Side{i}", .36, .98, y, y + .34, 0, .73, WOOD_DK) for i, y in enumerate((.46, 1.40))]; [bx(f"Desk_Drawer{i}{j}", .975, .995, y + .03, y + .31, .08 + .21 * j, .26 + .21 * j, WOOD) for i, y in enumerate((.46, 1.40)) for j in range(3)]; bx("Desk_Paper", .52, .80, .98, 1.20, .77, .82, WHITE); rod("Desk_Pen", (.84, 1.02, .778), (.80, 1.18, .778), .005, BLACK, 6); books_flat("Desk_Books", .55, .62, .77, 5, seed=9); chair("Desk_Chair", 1.36, 1.08, -math.pi / 2, WOOD_DK)
    # ladder, piles, a small round table with work waiting
    [beam(f"Ladder_Stile{k}", (5.15 + .40 * k, 4.18, 0), (5.15 + .40 * k, 4.80, 2.75), .06, .035, WOOD) for k in (0, 1)]; [rod(f"Ladder_Rung{i}", (5.15, 4.18 + .056 * (i + 1), .25 * (i + 1)), (5.55, 4.18 + .056 * (i + 1), .25 * (i + 1)), .014, WOOD) for i in range(10)]
    for i, (x, y, n) in enumerate(((5.8, .75, 12), (4.6, .62, 9), (3.4, .60, 7), (5.9, 2.4, 10), (4.3, 4.6, 8), (2.7, 4.65, 11), (.62, 4.55, 6), (2.35, .62, 8))): books_flat(f"FloorPile{i}", x, y, 0, n, seed=30 + i, yaw=i, w=.30, d=.22)
    round_table("RoundTable", 5.05, 1.95, .42, .74, WOOD_DK); books_flat("RoundTable_Books", 4.95, 2.05, .74, 4, seed=50); make_rot_box("RoundTable_Open", (5.18, 1.82, .755), (.34, .24, .02), PAPER, yaw=.5); rug("Rug", 3.95, 6.0, 1.1, 3.6, (0.44, 0.26, 0.20, 1)); candle("SillCandle", .06, 3.75, .92, .06, .028, lit=False)
    # Poblano below, candles in its windows, the hill behind
    Z = -4.6; bx("Street", -5.8, -.2, -30, 34, Z - .3, Z, (0.42, 0.40, 0.38, 1))
    for i, (w, f, c) in enumerate(((7, 2, 2), (6, 1, 5), (7.4, 2, 4), (6.4, 2, 7), (7, 1, 0))): placed(lambda: house_front(f"Across{i}", w, f, BARRIO[c], [("shutter", 2.0, 2.2, (0.32, 0.40, 0.38, 1)), ("door", w - 1.6, 1.0, WOOD)], seed=i + 3, candles=True), (-6, -14 + 7.3 * i, Z), yaw=math.pi / 2)
    hill = lambda x, y: -7 + 74 * max(0, min(1, (-x - 16) / 130)) ** 1.05 + 50 * math.exp(-((x + 150) / 40) ** 2 - ((y + 12) / 34) ** 2); painted_ground("Hill", -200, -14, -110, 120, 6, hill, lambda x, y, z: (0.32, 0.42, 0.27, 1), skirt=30); barrio("HillHouses", hill, -92, -16, -80, 90, 420, seed=4, face=math.pi / 2, size=(3, 6)); green("HillGreen", hill, -190, -80, -100, 110, 260, seed=2, r=(2.5, 6)); [bx("House_Front", -.22, -.2, -5, 11, Z, -.12, (0.62, 0.52, 0.42, 1))]
    out("professor_library", gamma=.72)


if __name__ == "__main__": main()
