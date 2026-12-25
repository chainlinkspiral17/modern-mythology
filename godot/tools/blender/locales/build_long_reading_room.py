"""The Long Reading Room — vol 8, chapters 30 to 35, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from:
  vol8_ch30_new_inquiry_b 31, 32  "a high narrow chamber with shelves of printed manuals
                             and strategy guides up the walls and the catalogue's index
                             drawers along one side, and benches, and at the front a
                             lectern made out of the control panel of a cabinet nobody
                             could identify"
  vol8_ch31_schism 13        "the readers on the middle bench turned around and sat with
                             their backs to the lectern, facing the door"
  vol8_ch35_vii 22           "the eastern benches"
  vol8_ch32_index 8, 27      "a long low drawer under the lectern"; the Analyst's place was
                             "only an alcove off the Long Reading Room with a desk in it",
                             then (40) a door painted gray, a coat drawn on it in chalk
Laid out after vol8_long_reading_room.jpg: the card catalogue on the left, the lectern near
on the right, shelves and a ladder up both walls, a tall traceried window at the far end,
tables with green lamps under it, a worn green runner.

Room x -3.7..3.7, y 0 (the front, the lectern's end) .. 21, 8.6 m high. The door is in the
north wall beside the window; the Analyst's gray door in the east wall by the lectern.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_cyl, make_rot_box, make_tube, make_lathe, make_prism
from _props.stage_kit import *
from _props.stage_kit_b import Batch, placed, plate
from _props.stage_kit_c8 import *

WOOD, WOOD_DK, STONE, NIGHT = (0.42, 0.28, 0.19, 1), (0.31, 0.20, 0.14, 1), (0.56, 0.52, 0.52, 1), [(0.26, 0.28, 0.52, 1), (0.30, 0.30, 0.56, 1), (0.22, 0.26, 0.48, 1)]
X, D, H = 3.7, 21.0, 8.6


def bench(name, x, y, L, yaw=0.0):
    P = turn(x, y, yaw); b = Batch(name); B = lambda u, v, z, w, d, h, c: b.box(*P(u, v, z), w, d, h, c, yaw=yaw)
    B(0, 0, .42, L, .36, .045, WOOD); B(0, -.16, .56, L, .035, .10, WOOD); B(0, -.18, .74, L, .035, .13, WOOD); B(0, 0, .14, L - .2, .04, .06, WOOD_DK)
    for s in (-1, 1): B(s * (L / 2 - .08), 0, 0, .07, .34, .42, WOOD_DK); B(s * (L / 2 - .08), -.18, 0, .06, .05, .87, WOOD_DK)
    b.done()


def green_lamp(name, x, y, z):
    make_lathe(f"{name}_Foot", (x, y, z), [(0, 0), (.08, 0), (.07, .02), (.012, .03), (.012, .30), (0, .30)], BRASS, segments=12); make_prism(f"{name}_Shade", (x, y, z + .27), [(-.09, 0), (.09, 0), (.05, .09), (-.05, .09)], .27, (0.24, 0.56, 0.36, 1), axis="X"); bx(f"{name}_Light", x - .11, x + .11, y - .05, y + .05, z + .262, z + .272, BULB)


def main():
    clear_scene(); WD = 2.3
    room("Room", -X, X, 0, D, H, STONE, WOOD_DK, shade(WOOD_DK, .9), {"N": [(0, 1.15, 7.6, WD), (-2.55, 0, 2.5, 1.1)], "E": [(1.25, 0, 2.05, .92)]}, base=WOOD_DK, boards=.17, seam=(.18, .11, .08, 1), t=.35)
    arch_fill("Window_Spandrel", "N", D, 0, 5.7, 7.6, WD, STONE, .35); arch_trim("Window_Trim", "N", D, 0, 1.15, 5.7, 7.6, WD, shade(STONE, 1.12), .18, .10); leaded("Window", "N", D, 0, 1.15, 5.7, 7.6, WD, NIGHT, shade(STONE, .55), 3, .35, bar=.045); flat("Window_Sill", "N", D, -1.4, 1.4, 0, .22, 1.03, 1.15, shade(STONE, 1.1))
    # clustered shafts at the corners and the ribs of the roof
    for i in range(6):
        y = .3 + 4.08 * i
        for s in (-1, 1): bx(f"Pier_{i}{s:+d}", s * X, s * (X - .20), y - .16, y + .16, 0, 6.6, WOOD); bx(f"Pier_{i}{s:+d}_Cap", s * X, s * (X - .30), y - .22, y + .22, 6.5, 6.7, WOOD_DK); make_tube(f"Rib_{i}{s:+d}", [(s * (X - .1), y, 6.6), (s * 3.2, y, 7.5), (s * 2.0, y, 8.2), (0, y, 8.55)], .13, WOOD, segments=6)
        bx(f"Beam_{i}", -X, X, y - .13, y + .13, H - .22, H, WOOD)
    bx("Ridge", -.12, .12, 0, D, H - .26, H, WOOD); [bx(f"Purlin_{s:+d}", s * 2.05, s * 2.25, 0, D, H - .20, H, WOOD) for s in (-1, 1)]
    # the shelves up both walls, broken by the piers; on the left they start above the catalogue
    for i in range(5):
        a, e = .52 + 4.08 * i, 4.16 + 4.08 * i; cat = i < 2
        book_wall(f"Books_W{i}", "W", -X, a, e, 2.35 if cat else .0, 6.4, WOOD, .92, .37, .34, seed=i, coarse=1.25)
        if i == 0: book_wall("Books_E0", "E", X, 1.95, e, 0, 6.4, WOOD, .92, .37, .34, seed=20, coarse=1.25); book_wall("Books_E0b", "E", X, a, 1.95, 2.35, 6.4, WOOD, .75, .37, .34, seed=21, coarse=1.25)
        else: book_wall(f"Books_E{i}", "E", X, a, e, 0, 6.4, WOOD, .92, .37, .34, seed=20 + i, coarse=1.25)
    # the catalogue's index drawers along one side
    drawer_wall("Catalogue", "W", -X, .55, 8.15, 0, 1.28, WOOD, .235, .20, .56); bx("Catalogue_Top", -X, -X + .64, .50, 8.20, 1.32, 1.37, WOOD_DK); [flat(f"CataloguePanel_{i}", "W", -X, .62 + 1.9 * i, 2.34 + 1.9 * i, 0, .03, 1.42, 2.28, shade(WOOD, .8)) for i in range(4)]
    for i, y in enumerate((1.5, 4.6, 7.3)): rod(f"CatLamp_{i}_Arm", (-X + .03, y, 1.95), (-X + .34, y, 2.10), .012, BRASS); make_lathe(f"CatLamp_{i}_Shade", (-X + .36, y, 1.93), [(.12, 0), (.06, .13), (.02, .16), (0, .16), (0, .14), (.05, .11), (.11, 0)], (0.60, 0.46, 0.24, 1), segments=14); ball(f"CatLamp_{i}_Bulb", -X + .36, y, 1.96, .035, BULB)
    for i, (y, n) in enumerate(((2.3, 3), (5.6, 4))): [make_rot_box(f"CatBook_{i}{k}", (-3.30, y, 1.40 + .055 * k), (.24, .33, .05), SPINES[(k * 3 + i) % 10], yaw=.1 * k - .15) for k in range(n)]
    # two ladders on their rails
    for i, (s, y) in enumerate(((-1, 9.6), (1, 13.6))):
        P0, P1 = (s * 2.35, 0.0), (s * 3.26, 5.3); rod(f"Ladder_{i}_Rail", (s * 3.24, .6 if s > 0 else 4.7, 5.32), (s * 3.24, D - .4, 5.32), .022, BRASS, 8)
        for k in (-1, 1): beam(f"Ladder_{i}_Stile{k:+d}", (P0[0], y + k * .24, P0[1]), (P1[0], y + k * .24, P1[1]), .06, .035, WOOD)
        for k in range(1, 17): f = k / 17; rod(f"Ladder_{i}_Rung{k}", (P0[0] + (P1[0] - P0[0]) * f, y - .24, 5.3 * f), (P0[0] + (P1[0] - P0[0]) * f, y + .24, 5.3 * f), .016, WOOD, 6)
    # the lectern at the front: a cabinet's control panel on a cupboard, a book open on it, a long low drawer below
    def lectern():
        bx("Lectern_Foot", -.46, .46, -.32, .32, 0, .10, WOOD_DK); bx("Lectern_Body", -.42, .42, -.28, .26, .10, .92, WOOD); bx("Lectern_Drawer", -.40, .40, -.33, -.28, .16, .30, shade(WOOD, 1.12)); [bx(f"Lectern_Pull_{k:+d}", k * .2 - .05, k * .2 + .05, -.35, -.33, .21, .24, BRASS) for k in (-1, 1)]
        for k in (-1, 1): bx(f"Lectern_Panel_{k:+d}", k * .21 - .16, k * .21 + .16, .26, .275, .22, .82, shade(WOOD, .85))
        make_prism("Lectern_Console", (0, 0, 0), [(-.38, .92), (.30, .92), (.30, 1.10), (-.38, .98)], .96, IRON, axis="X"); t = lambda v: .98 + (v + .38) * .1765
        plate("Lectern_Plate", [(-.45, -.36, t(-.36) + .006), (.45, -.36, t(-.36) + .006), (.45, -.02, t(-.02) + .006), (-.45, -.02, t(-.02) + .006)], .012, (0.42, 0.40, 0.36, 1)); rod("Lectern_Stick", (-.30, -.20, 1.0), (-.30, -.20, 1.11), .009, CHROME); ball("Lectern_StickBall", -.30, -.20, 1.12, .024, (0.62, 0.16, 0.12, 1)); [make_cyl(f"Lectern_Button_{k}", (-.14 + .09 * (k % 4), -.26 + .10 * (k // 4), t(-.26 + .1 * (k // 4)) + .014), .020, .018, ((.66, .18, .14, 1), (.80, .66, .28, 1), (.36, .44, .56, 1))[k % 3], segments=10) for k in range(8)]; bx("Lectern_Glass", .27, .41, -.30, -.12, 1.005, 1.022, (0.22, 0.42, 0.32, 1))
        plate("Lectern_Desk", [(-.40, .02, 1.12), (.40, .02, 1.12), (.40, .34, 1.30), (-.40, .34, 1.30)], .03, WOOD); [plate(f"Lectern_Page_{k:+d}", [(min(0, k * .31), .05, 1.158), (max(0, k * .31), .05, 1.158), (max(0, k * .31), .30, 1.300), (min(0, k * .31), .30, 1.300)], .02, (0.86, 0.80, 0.64, 1)) for k in (-1, 1)]
        make_tube("Lectern_LampArm", [(.36, .30, 1.10), (.36, .36, 1.55), (.20, .28, 1.66)], .012, BRASS, segments=6); make_lathe("Lectern_LampShade", (.14, .24, 1.56), [(.11, 0), (.05, .10), (0, .12), (0, .10), (.04, .08), (.10, 0)], BRASS, segments=14); ball("Lectern_Bulb", .14, .24, 1.585, .03, BULB)
    placed(lectern, (1.55, 2.05, 0), yaw=0)
    rug("Runner", -.80, .80, 1.0, 19.6, (0.32, 0.46, 0.40, 1), (0.22, 0.32, 0.30, 1))
    # benches facing the lectern, west, east; the middle one is empty like the rest
    for i in range(7): y = 5.0 + 1.35 * i; bench(f"Bench_W{i}", -1.92, y, 2.05, math.pi); bench(f"Bench_E{i}", 1.92, y, 2.05, math.pi)
    # reading tables under the window, their green lamps
    for i, (x, y) in enumerate(((-2.0, 16.4), (2.0, 16.4), (2.0, 18.9))): table(f"Table_{i}", x, y, 1.75, .82, .76, WOOD, .08, .05); green_lamp(f"TableLamp_{i}", x, y, .76); wood_chair(f"TableChair_{i}A", x - .45, y - .72, 0, WOOD_DK); wood_chair(f"TableChair_{i}B", x + .42, y + .74, math.pi, WOOD_DK); make_rot_box(f"TableBook_{i}", (x - .5, y + .1, .785), (.44, .30, .035), (0.84, 0.78, 0.62, 1), yaw=.2 * (i - 1)); [make_rot_box(f"TableStack_{i}{k}", (x + .6, y - .1, .785 + .045 * k), (.22, .30, .042), SPINES[(i * 3 + k) % 10], yaw=.12 * k) for k in range(3)]
    # hangings either side of the window, sconces between the shelves, the door
    for s in (-1, 1): bx(f"Banner_{s:+d}", s * 1.62 - .30, s * 1.62 + .30, D - .10, D - .07, 3.0, 6.0, (0.24, 0.24, 0.42, 1)); make_prism(f"Banner_{s:+d}_Point", (s * 1.62, D - .085, 3.0), [(-.30, .001), (0, -.35), (.30, .001)], .03, (0.24, 0.24, 0.42, 1), axis="Y"); rod(f"Banner_{s:+d}_Rod", (s * 1.62 - .36, D - .085, 6.02), (s * 1.62 + .36, D - .085, 6.02), .018, BRASS)
    for i in range(6):
        for s in (-1, 1): y = .3 + 4.08 * i; rod(f"Sconce_{i}{s:+d}_Arm", (s * (X - .20), y, 2.95), (s * (X - .36), y, 3.0), .014, BRASS); make_lathe(f"Sconce_{i}{s:+d}_Glass", (s * (X - .36), y, 3.0), [(0, 0), (.035, 0), (.055, .10), (.03, .20), (0, .20)], GLOW, segments=10)
    door("HallDoor", "N", D, -2.55, WOOD_DK, w=1.1, h=2.5, frame=WOOD, t=.35)
    G = (0.50, 0.51, 0.52, 1); door("GrayDoor", "E", X, 1.25, G, w=.92, h=2.05, frame=shade(G, 1.1), t=.35, panels=False, hinge=1)
    make_tube("GrayDoor_ChalkCoat", [(X + .045, 1.25 + u, z) for u, z in ((.04, 1.66), (.10, 1.58), (.20, 1.22), (.15, 1.20), (.09, 1.42), (.12, .92), (-.12, .92), (-.09, 1.42), (-.15, 1.20), (-.20, 1.22), (-.10, 1.58), (-.04, 1.66), (-.06, 1.76), (0, 1.82), (.06, 1.76), (.04, 1.66))], .006, (0.92, 0.92, 0.90, 1), segments=4)
    # past the window: a moonlit sea of roofs is not in the text; only sky
    bx("NightSky", -30, 30, D + 24, D + 24.4, -12, 30, (0.20, 0.22, 0.46, 1)); bx("Outside_Wall_S", -X - .35, X + .35, -.36, -.35, 0, H, STONE)
    for i in range(3): flat(f"FrontPanel_{i}", "S", 0, -3.4 + 2.35 * i, -1.3 + 2.35 * i, 0, .05, .3, 3.0, shade(WOOD, .85))
    frame("FrontPicture", "S", 0, 0, 4.4, 1.6, 2.1, BRASS, (0.30, 0.32, 0.44, 1)); flat("FrontRail", "S", 0, -X, X, 0, .10, 3.05, 3.2, WOOD)
    out("long_reading_room", gamma=.72)


if __name__ == "__main__": main()
