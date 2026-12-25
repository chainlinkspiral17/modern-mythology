"""The Missing Link on Front Street, its counter and its booth — vol 8, chapters 1, 6, 7, 8
and 39, draft 1 (2026-12-24).

A plain staging set, painted over from many angles; two plans use it (the counter, the
booth). This is Doll Pruitt's diner in Small Wood, not volume 1's roadside one
(build_missing_link_interior.py). Built from:
  vol8_ch1_second_year 20    "on the third stool from the door with his cap on the stool
                             beside him"; 14 June "at the end of the counter"
  same 57, 60, 66            the jukebox with "the cards in the little windows"; the girls
                             "danced between the booths"; "with the chairs up on the tables
                             and the rain on the windows and the neon in the window buzzing
                             OPEN"
  vol8_ch1_fourth_year 25, 27, 36  "the rain coming sideways off the bay"; "the kitchen
                             door"; "the bottom step of the back stairs, right there in the
                             doorway of the kitchen"
  vol8_ch1_eleventh_year 16  the bronze hands "on the shelf behind the register"
  vol8_ch6_six_years_b 134, 137  the phone "in the booth at the back of the Missing Link, by
                             the restrooms"; its folding door
  vol8_ch7_portraits 9, 25, 26  "the door with the bell over it and the bench outside"; the
                             painting "on the wall over the booth by the window that nobody
                             sits in … If you stand in the right place by the register you
                             can see me and the real window behind me"; the chrome strip
                             along the counter; the case of ginger beer under it
Laid out after vol8_missing_link_booth.jpg (looking to the street door: the counter on the
left, the corner booth under its picture, the bay window on the right) and
vol8_missing_link_counter.jpg. The second painting hangs a big sign in the window and
bottles of spirits behind the counter; the text has the one word OPEN, cups and pie.

Room x -4.6..4.6, y 0 (Front Street) .. 11, 3.1 m high. Counter along the east, booths under
the west windows on the bay, the kitchen door, the telephone and the restrooms at the back.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_cyl, make_rot_box, make_tube, make_lathe, make_soft_box, make_prism
from _props.stage_kit import *
from _props.stage_kit_b import loft, placed, plate, post_lamp, fir, car
from _props.stage_kit_c8 import *

WALL, WOOD, WOOD_DK, RED, TOP = (0.68, 0.60, 0.48, 1), (0.46, 0.31, 0.21, 1), (0.33, 0.22, 0.16, 1), (0.60, 0.17, 0.16, 1), (0.52, 0.64, 0.58, 1)
X, D, H = 4.6, 11.0, 3.1


def picture(side, at, c, z):
    """the painting over the booth: the Missing Link itself, in the morning"""
    frame("Portrait", side, at, c, z, 1.30, .92, (0.60, 0.44, 0.24, 1), (0.66, 0.78, 0.86, 1)); f = lambda n, u0, u1, z0, z1, col, d=.046: flat(f"Portrait_{n}", side, at, c + u0, c + u1, .042, d, z + z0, z + z1, col)
    f("Street", -.60, .60, -.41, -.24, (0.62, 0.58, 0.54, 1)); f("House", -.44, .44, -.24, .22, (0.82, 0.70, 0.50, 1), .047); f("Upper", -.44, .44, .22, .34, (0.76, 0.62, 0.44, 1), .047); f("Sign", -.30, .30, .10, .20, (0.34, 0.46, 0.66, 1), .050); f("Window", -.36, .10, -.14, .06, (0.98, 0.88, 0.60, 1), .050); f("Door", .18, .34, -.24, .06, (0.32, 0.46, 0.38, 1), .050); f("Bench", -.34, -.06, -.27, -.21, (0.44, 0.30, 0.20, 1), .052)


def main():
    clear_scene(); rnd = random.Random(7); G2 = (0.60, 0.70, 0.76, 0.26)
    ww = [(1.45, .98, 2.55, 2.1), (4.35, .98, 2.55, 2.3), (7.1, .98, 2.55, 2.3)]; dr = (.35, 0, 2.15, 1.0); fw = (2.85, 1.05, 2.5, 2.1); kd = (3.25, 0, 2.1, 1.0)
    room("Room", -X, X, 0, D, H, WALL, (0.36, 0.34, 0.30, 1), (0.52, 0.46, 0.40, 1), {"W": ww, "S": [dr, fw], "N": [kd]}, base=WOOD_DK); checker("Tiles", -X, X, 0, D, .46, (0.62, 0.50, 0.38, 1), (0.30, 0.42, 0.38, 1))
    for i, (c, a, b, w) in enumerate(ww): window(f"BayWin_{i}", "W", -X, c, a, b, w, WOOD, cols=1 if i == 0 else 2, rows=1, sill=.12, glass=G2)
    window("StreetWin", "S", 0, *fw, WOOD, cols=2, rows=1, sill=.12, glass=G2)
    # wainscot
    for s, at, spans in (("W", -X, [(0, D)]), ("S", 0, [(-X, -.25), (.95, X)]), ("N", D, [(-X, 2.65)]), ("E", X, [(0, D)])):
        for a, e in spans: flat(f"Wains_{s}{a:.0f}", s, at, a, e, 0, .03, .13, .92, WOOD); flat(f"WainsCap_{s}{a:.0f}", s, at, a, e, 0, .055, .92, .97, WOOD_DK); [flat(f"WainsGroove_{s}{a:.0f}_{k}", s, at, a + .14 * k, a + .14 * k + .012, .03, .036, .15, .90, WOOD_DK) for k in range(1, int((e - a) / .14))]
    # the street door: glass in a green frame, the bell over it, the mat
    GR = (0.24, 0.38, 0.33, 1); x = dr[0]; [bx(f"Door_{n}", x + a, x + b, -.13, -.07, z0, z1, GR) for n, a, b, z0, z1 in (("L", -.48, -.36, .01, 2.13), ("R", .36, .48, .01, 2.13), ("B", -.36, .36, .01, .30), ("T", -.36, .36, 2.0, 2.13))]; bx("Door_Glass", x - .36, x + .36, -.105, -.095, .30, 2.0, G2); rod("Door_Bar", (x - .40, -.04, 1.05), (x + .40, -.04, 1.05), .014, BRASS)
    for n, a, b, z0, z1 in (("L", x - .60, x - .50, 0, 2.27), ("R", x + .50, x + .60, 0, 2.27), ("T", x - .50, x + .50, 2.15, 2.27)): bx(f"Door_Case_{n}", a, b, 0, .035, z0, z1, WOOD_DK)
    make_tube("Bell_Spring", [(x + .25, .03, 2.34), (x + .25, .16, 2.42), (x + .25, .24, 2.36)], .008, BRASS); make_lathe("Bell", (x + .25, .24, 2.26), [(.055, 0), (.05, .02), (.025, .09), (0, .10), (0, .085), (.02, .075), (.042, .02)], BRASS, segments=14); bx("DoorMat", x - .60, x + .60, .12, 1.0, 0, .018, (0.34, 0.20, 0.18, 1))
    # the counter, x 1.75..2.45, with its chrome strip; stools; the end by the door is a return
    c0, c1 = 1.9, 8.6; bx("Counter_Body", 1.95, 2.40, c0, c1, 0, .96, WOOD); bx("Counter_Top", 1.70, 2.48, c0 - .08, c1 + .08, .96, 1.01, TOP); bx("Counter_Chrome", 1.685, 1.70, c0 - .08, c1 + .08, .962, 1.008, CHROME); bx("Counter_ChromeS", 1.70, 2.48, c0 - .095, c0 - .08, .962, 1.008, CHROME); bx("Counter_Kick", 1.93, 1.95, c0, c1, 0, .13, WOOD_DK); [bx(f"Counter_Groove_{i}", 1.940, 1.952, c0 + .15 * i, c0 + .15 * i + .014, .15, .94, WOOD_DK) for i in range(1, 45)]
    rod("FootRail", (1.72, c0, .20), (1.72, c1, .20), .024, CHROME, 8); [rod(f"FootRail_{i}", (1.72, c0 + .3 + 1.2 * i, .20), (1.95, c0 + .3 + 1.2 * i, .20), .012, CHROME) for i in range(6)]
    for i in range(8): bar_stool(f"Stool_{i}", 1.28, 2.35 + .82 * i, RED)
    bx("GingerBeer_Case", 2.44, 2.80, 6.1, 6.7, .02, .30, (0.56, 0.42, 0.28, 1)); [bottle(f"GingerBeer_{i}", 2.52 + .10 * (i % 3), 6.18 + .11 * (i // 3), .06, (0.46, 0.30, 0.16, 1), .30, .034) for i in range(15)]
    # the back bar: cupboards, shelves of plates and cups, the register, the bronze hands, coffee, the pie case
    b0, b1 = 1.2, 9.4; bx("BackBar_Body", 3.95, X, b0, b1, 0, .90, WOOD); bx("BackBar_Top", 3.90, X, b0 - .04, b1 + .04, .90, .94, (0.62, 0.62, 0.60, 1)); [bx(f"BackBar_Door_{i}", 3.93, 3.95, b0 + .06 + .82 * i, b0 + .78 + .82 * i, .10, .84, shade(WOOD, 1.12)) for i in range(10)]
    for j, z in enumerate((1.62, 2.0)): bx(f"Shelf_{j}", 4.28, X, 3.6, 9.0, z - .03, z, WOOD_DK)
    p = Batch("Crockery")
    for i in range(9): y = 3.85 + .58 * i; [p.cone(4.44, y, 1.62 + .018 * k, .12, .016, WHITE, n=12, r1=.13) for k in range(3 + i % 5)]; [p.cone(4.36, y + .22 + .10 * k, 2.0, .035, .085, WHITE if k % 2 else (0.70, 0.60, 0.46, 1), n=9, r1=.04) for k in range(3)]; [p.cone(4.50, y + .22 + .10 * k, 2.0, .032, .11, (0.72, 0.80, 0.82, 1), n=8, r1=.036) for k in range(3)]
    p.done()
    def register():
        R = (0.66, 0.54, 0.32, 1); bx("Register_Base", -.24, .24, -.22, .22, 0, .16, shade(R, .8)); make_prism("Register_Body", (0, 0, .16), [(-.20, 0), (.20, 0), (.18, .10), (.02, .30), (-.18, .32)], .46, R, axis="X"); [make_cyl(f"Register_Key_{i}{j}", (-.17 + .085 * i, .165 - .045 * j, .275 + .052 * j), .017, .03, WHITE, segments=8) for i in range(5) for j in range(3)]; bx("Register_Window", -.20, .20, -.18, -.02, .48, .62, R); bx("Register_Glass", -.17, .17, -.02, -.012, .50, .60, (0.86, 0.84, 0.74, 1)); bx("Register_Drawer", -.22, .22, .22, .235, .03, .13, shade(R, 1.1))
    placed(register, (4.22, 2.55, .94), yaw=math.pi / 2)
    bx("HandsShelf", 4.24, X, 1.85, 3.25, 1.68, 1.72, WOOD_DK); [bx(f"HandsShelf_Bracket_{k}", 4.34, X, y, y + .04, 1.56, 1.68, WOOD_DK) for k, y in enumerate((1.95, 3.1))]; B = (0.50, 0.36, 0.20, 1)
    for s in (-1, 1):                                                                     # two cupped hands of bronze, side by side, and what people put in them
        hx, hy = 4.40, 2.55 + s * .13; make_soft_box(f"Hands_{s:+d}_Palm", (hx, hy, 1.755), (.16, .11, .05), B, round=.6); [make_tube(f"Hands_{s:+d}_Finger{k}", [(hx - .07, hy - .04 + .027 * k, 1.765), (hx - .13, hy - .045 + .029 * k, 1.785), (hx - .165, hy - .04 + .026 * k, 1.825)], .013, B, segments=6) for k in range(4)]; make_tube(f"Hands_{s:+d}_Thumb", [(hx + .01, hy - s * .06, 1.765), (hx - .06, hy - s * .085, 1.80)], .015, B, segments=6); make_cyl(f"Hands_{s:+d}_Wrist", (hx + .11, hy, 1.755), .034, .08, B, axis="X", segments=10)
    t = Batch("HandsThings"); [t.box(4.38 + rnd.uniform(-.09, .06), 2.55 + rnd.uniform(-.19, .19), 1.775 + .018 * (k % 4), rnd.uniform(.02, .04), rnd.uniform(.02, .05), .018, rnd.choice(((0.72, 0.60, 0.30, 1), (0.76, 0.76, 0.74, 1), (0.40, 0.50, 0.62, 1), (0.66, 0.28, 0.24, 1), (0.86, 0.82, 0.70, 1))), yaw=rnd.random() * 3) for k in range(34)]; t.done(); make_rot_box("HandsFeather", (4.36, 2.60, 1.87), (.015, .03, .16), (0.80, 0.80, 0.78, 1), roll=.5)
    for i, y in enumerate((4.35, 4.80)): bx(f"Coffee_{i}_Base", 4.05, 4.45, y - .18, y + .18, .94, .99, CHROME); bx(f"Coffee_{i}_Back", 4.32, 4.45, y - .18, y + .18, .99, 1.40, CHROME); bx(f"Coffee_{i}_Head", 4.05, 4.45, y - .18, y + .18, 1.30, 1.44, CHROME); make_lathe(f"Coffee_{i}_Pot", (4.17, y, .99), [(0, 0), (.075, 0), (.09, .07), (.05, .17), (.055, .20), (0, .20)], (0.26, 0.17, 0.12, .85), segments=14); make_tube(f"Coffee_{i}_PotEar", [(4.09, y, 1.16), (4.02, y, 1.15), (4.03, y, 1.05)], .012, IRON)
    bx("PieCase_Base", 4.02, 4.46, 5.5, 6.5, .94, .98, CHROME); bx("PieCase_Glass", 4.03, 4.45, 5.51, 6.49, .98, 1.46, (0.70, 0.78, 0.80, 0.30)); bx("PieCase_Top", 4.02, 4.46, 5.5, 6.5, 1.46, 1.49, CHROME); [make_lathe(f"Pie_{i}", (4.25, 5.76 + .48 * (i % 2), .985 + .23 * (i // 2)), [(0, 0), (.12, 0), (.155, .04), (.145, .055), (0, .07)], (0.74, 0.52, 0.30, 1), segments=16) for i in range(4)]; bx("PieCase_Shelf", 4.04, 4.44, 5.52, 6.48, 1.195, 1.205, (0.74, 0.80, 0.82, .6)); bx("Radio", 4.16, 4.42, 7.1, 7.5, .94, 1.16, (0.52, 0.32, 0.22, 1)); bx("Radio_Face", 4.152, 4.162, 7.13, 7.34, .97, 1.13, (0.78, 0.70, 0.52, 1)); bx("Sink_Rim", 4.0, 4.5, 8.1, 8.8, .935, .950, CHROME); bx("MenuBoard", 4.57, X, 4.6, 6.6, 2.28, 2.90, (0.16, 0.20, 0.18, 1)); [bx(f"MenuBoard_{k}", 4.565, 4.57, 4.8 + .95 * (k % 2), 4.8 + .95 * (k % 2) + .5 + .1 * (k % 3), 2.76 - .10 * (k // 2), 2.785 - .10 * (k // 2), (0.80, 0.80, 0.76, 1)) for k in range(8)]; make_cyl("Clock", (4.57, 3.9, 2.55), .19, .05, WHITE, axis="X", segments=22); rod("Clock_H", (4.54, 3.9, 2.55), (4.54, 3.84, 2.63), .008, IRON); rod("Clock_M", (4.54, 3.9, 2.55), (4.54, 3.90, 2.70), .006, IRON); bx("KeyHook", 4.58, X, 3.35, 3.55, 2.02, 2.10, WOOD_DK); rod("Key", (4.57, 3.45, 2.04), (4.57, 3.45, 1.95), .007, BRASS)
    # on the counter
    for i, y in enumerate((3.0, 5.0, 7.0)): bx(f"Napkins_{i}", 2.16, 2.28, y - .05, y + .05, 1.01, 1.13, CHROME); [make_cyl(f"Shaker_{i}{k}", (2.13, y + .11 + .06 * k, 1.045), .018, .07, WHITE, segments=8) for k in range(2)]; make_lathe(f"Ketchup_{i}", (2.26, y + .15, 1.01), [(0, 0), (.028, 0), (.028, .11), (.012, .15), (0, .17)], RED, segments=10)
    mug("Mug_Cap", 1.95, 3.99, 1.01); mug("Mug_End", 1.98, 7.75, 1.01); make_rot_box("Books_End", (2.08, 8.25, 1.03), (.24, .32, .035), (0.34, 0.44, 0.36, 1), yaw=.12); make_soft_box("Cap_Harbormaster", (1.28, 2.35 + .82 * 3, .80), (.20, .24, .09), (0.20, 0.25, 0.34, 1), round=.7); make_rot_box("Cap_Peak", (1.14, 2.35 + .82 * 3, .775), (.13, .17, .015), (0.13, 0.15, 0.2, 1)); bx("CounterTowel", 1.675, 1.688, 5.55, 5.78, .62, 1.0, (0.84, 0.78, 0.72, 1)); [bx(f"CounterTowel_B{k}", 1.672, 1.676, 5.55, 5.78, .66 + .06 * k, .675 + .06 * k, (0.66, 0.26, 0.24, 1)) for k in range(4)]
    # the booths: three under the bay windows, and the corner one nobody sits in, under the painting
    for i, y in enumerate((4.35, 7.1)): booth(f"Booth_{i}", -X + .05, y, 1.45, math.pi / 2, RED, WOOD, (0.56, 0.38, 0.25, 1))
    booth("Booth_2", -X + .05, 9.75, 1.45, math.pi / 2, RED, WOOD, (0.56, 0.38, 0.25, 1))
    def pad(n, x0, x1, y0, y1, z0, z1, r=.25): make_soft_box(n, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), RED, round=r)
    cx0, cx1, cy1 = -X + .05, -1.55, 2.35; bx("Corner_PlinthS", cx0, cx1, .04, .60, 0, .26, WOOD); bx("Corner_PlinthW", cx0, cx0 + .56, .6, cy1, 0, .26, WOOD); pad("Corner_SeatS", cx0 + .10, cx1, .12, .66, .26, .47, .15); pad("Corner_SeatW", cx0 + .10, cx0 + .62, .60, cy1, .26, .47, .15); [pad(f"Corner_RollS{k}", cx0 + .15 + .235 * k, cx0 + .38 + .235 * k, .05, .20, .48, 1.0, .4) for k in range(12)]; [pad(f"Corner_RollW{k}", cx0 + .01, cx0 + .16, .20 + .235 * k, .43 + .235 * k, .48, 1.0, .4) for k in range(9)]; bx("Corner_EndW", cx0, cx0 + .62, cy1, cy1 + .07, 0, 1.08, WOOD); bx("Corner_EndE", cx1, cx1 + .07, .04, .66, 0, 1.08, WOOD)
    bx("Corner_Table", -3.75, -2.35, .92, 1.78, .71, .755, (0.56, 0.38, 0.25, 1)); make_cyl("Corner_TablePost", (-3.05, 1.35, .36), .045, .70, IRON, segments=10); make_cyl("Corner_TableFoot", (-3.05, 1.35, .02), .28, .04, IRON, segments=16); mug("Corner_Mug", -2.95, 1.30, .755); picture("S", 0, -2.85, 1.72)
    # two loose tables with their chairs up
    for i, (x, y) in enumerate(((-1.35, 4.9), (-1.35, 7.7))):
        bx(f"Table_{i}_Top", x - .42, x + .42, y - .42, y + .42, .71, .75, (0.56, 0.38, 0.25, 1)); make_cyl(f"Table_{i}_Post", (x, y, .36), .04, .70, IRON, segments=10); make_cyl(f"Table_{i}_Foot", (x, y, .02), .25, .04, IRON, segments=16); [wood_chair(f"UpChair_{i}{k}", x + (k - .5) * .44, y + (.06 if k else -.06), math.pi / 2 if k else -math.pi / 2, WOOD_DK, z=.75, up=True) for k in range(2)]
    for i, y in enumerate((4.35, 7.1, 9.75)): bx(f"BoothNapkins_{i}", -4.40, -4.30, y - .05, y + .05, .755, .87, CHROME); make_lathe(f"BoothKetchup_{i}", (-4.36, y + .13, .755), [(0, 0), (.026, 0), (.026, .11), (.012, .15), (0, .17)], RED, segments=10)
    # the back wall: kitchen doorway with the stair's bottom steps, telephone booth, restrooms, jukebox
    for n, a, b, z0, z1 in (("L", 2.65, 2.75, 0, 2.2), ("R", 3.75, 3.85, 0, 2.2), ("T", 2.75, 3.75, 2.1, 2.2)): bx(f"KitchenCase_{n}", a, b, D - .035, D, z0, z1, WOOD_DK)
    make_rot_box("KitchenDoor", (3.74, D + .62, 1.03), (.05, .94, 2.04), (0.62, 0.62, 0.58, 1), yaw=-.10); bx("KitchenDoor_Plate", 3.68, 3.715, D + .75, D + 1.0, .95, 1.2, CHROME)
    def phonebooth():
        W = WOOD; bx("PhoneBooth_Back", -.48, .48, .78, .84, 0, 2.25, W); [bx(f"PhoneBooth_Side_{k:+d}", k * .48 - (.05 if k > 0 else 0), k * .48 + (.05 if k < 0 else 0), 0, .80, 0, 2.25, W) for k in (-1, 1)]; bx("PhoneBooth_Top", -.52, .52, -.03, .86, 2.25, 2.40, WOOD_DK); bx("PhoneBooth_Sign", -.34, .34, -.045, -.03, 2.275, 2.375, (0.92, 0.86, 0.66, 1)); bx("PhoneBooth_Floor", -.43, .43, 0, .78, 0, .05, WOOD_DK); bx("PhoneBooth_Seat", -.43, .43, .52, .78, .46, .51, WOOD_DK); bx("PhoneBooth_Lamp", -.10, .10, .30, .50, 2.21, 2.25, BULB)
        bx("Phone_Box", -.13, .13, .64, .78, 1.15, 1.62, (0.13, 0.13, 0.14, 1)); make_cyl("Phone_Dial", (0, .635, 1.33), .075, .02, CHROME, axis="Y", segments=18); bx("Phone_Slots", -.08, .08, .632, .642, 1.52, 1.58, CHROME); make_soft_box("Phone_Handset", (-.165, .68, 1.42), (.05, .07, .24), (0.09, 0.09, 0.10, 1), round=.4); make_tube("Phone_Cord", [(-.165, .67, 1.30), (-.20, .60, 1.02), (-.12, .62, .92), (-.05, .66, 1.16)], .009, CHROME, segments=5); bx("Phone_Shelf", -.40, .40, .56, .78, .98, 1.01, WOOD_DK); make_rot_box("Phone_Book", (.22, .66, 1.035), (.22, .17, .045), (0.80, 0.72, 0.40, 1), yaw=.1)
        for k, (a, b) in enumerate((((-.46, 0), (-.32, .22)), ((-.32, .22), (-.20, .0)))):   # the folding door, half closed
            L = math.dist(a, b); w = math.atan2(b[1] - a[1], b[0] - a[0]); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); make_rot_box(f"PhoneBooth_Leaf_{k}_Low", (*m, .50), (L, .035, .86), W, yaw=w); make_rot_box(f"PhoneBooth_Leaf_{k}_Top", (*m, 2.12), (L, .035, .16), W, yaw=w); make_rot_box(f"PhoneBooth_Leaf_{k}_Glass", (*m, 1.48), (L - .05, .012, 1.12), (0.66, 0.74, 0.76, .32), yaw=w); [rod(f"PhoneBooth_Leaf_{k}_Stile{j}", (*q, .07), (*q, 2.2), .018, W, 6) for j, q in enumerate((a, b))]
    placed(phonebooth, (-3.55, D - .88, 0))
    R2 = (0.52, 0.38, 0.27, 1); [flat(f"Restroom_{i}", "N", D, u - .38, u + .38, 0, .04, 0, 2.03, R2) for i, u in enumerate((-2.35, -1.38))]; [flat(f"Restroom_{i}_Case{n}", "N", D, a, b, 0, .055, z0, z1, WOOD_DK) for i, u in enumerate((-2.35, -1.38)) for n, a, b, z0, z1 in (("L", u - .47, u - .38, 0, 2.12), ("R", u + .38, u + .47, 0, 2.12), ("T", u - .38, u + .38, 2.03, 2.12))]; [bx(f"Restroom_{i}_Plate", u - .06, u + .06, D - .05, D - .04, 1.5, 1.6, BRASS) for i, u in enumerate((-2.35, -1.38))]
    def jukebox():
        J = (0.58, 0.32, 0.18, 1); A = [(-.40, 0), (.40, 0), (.40, .95)] + [(.40 * math.cos(math.pi * k / 10), .95 + .48 * math.sin(math.pi * k / 10)) for k in range(1, 10)] + [(-.40, .95)]; make_prism("Jukebox_Body", (0, .29, 0), A, .54, J, axis="Y"); q = lambda r, y0: [(r * math.cos(math.pi * k / 12), y0, .95 + (r + .08) * math.sin(math.pi * k / 12)) for k in range(13)]
        for k, (r, c) in enumerate(((.355, (0.96, 0.56, 0.26, 1)), (.29, (0.82, 0.24, 0.24, 1)))): make_tube(f"Jukebox_Tube_{k}", [(r, .0, .12)] + q(r, .0) + [(-r, .0, .12)], .028, c, segments=7)
        plate("Jukebox_Window", [(-.24, .0, .90), (.24, .0, .90), (.20, .0, 1.22), (-.20, .0, 1.22)], .03, (0.30, 0.34, 0.38, 1)); make_cyl("Jukebox_Record", (0, -.02, 1.06), .13, .008, (0.08, 0.08, 0.09, 1), axis="Y", segments=20); plate("Jukebox_Cards", [(-.24, -.10, .74), (.24, -.10, .74), (.24, .0, .90), (-.24, .0, .90)], .03, WHITE); [bx(f"Jukebox_Card_{i}", -.22 + .115 * (i % 4), -.13 + .115 * (i % 4), -.065 + .035 * (i // 4), -.035 + .035 * (i // 4), .815 + .055 * (i // 4), .822 + .055 * (i // 4), (0.70, 0.34, 0.28, 1)) for i in range(8)]; [bx(f"Jukebox_Key_{i}", -.23 + .058 * i, -.185 + .058 * i, -.13, -.10, .69, .73, CHROME) for i in range(8)]; bx("Jukebox_Grille", -.22, .22, -.01, .02, .14, .62, (0.70, 0.56, 0.30, 1)); [rod(f"Jukebox_Bar_{i}", (-.18 + .09 * i, -.015, .14), (-.18 + .09 * i, -.015, .62), .010, CHROME) for i in range(5)]
    placed(jukebox, (.45, D - .62, 0))
    # lamps, the neon in the window, a coat rack, the ceiling fixture
    for i, y in enumerate((1.35, 4.35, 7.1, 9.75)): pendant(f"BoothLamp_{i}", -3.05 if i == 0 else -3.85, y, 1.95, H, (0.74, 0.40, 0.24, 1), .21)
    for i, y in enumerate((2.7, 5.2, 7.7)): pendant(f"CounterLamp_{i}", 2.10, y, 2.20, H, (0.30, 0.44, 0.38, 1), .18)
    make_lathe("CeilingLamp", (-.3, 6.1, H - .20), [(0, 0), (.16, .02), (.27, .12), (.28, .20), (0, .20)], GLOW, segments=20)
    neon("Neon", "OPEN", lambda u, z: (2.30 + 1.10 - u, .02 - .06, 1.72 + z), 1.10, .34, (0.98, 0.34, 0.30, 1), .014); make_tube("Neon_Ring", [(2.85 + .72 * math.cos(math.tau * k / 28), -.045, 1.89 + .34 * math.sin(math.tau * k / 28)) for k in range(29)], .011, (0.36, 0.62, 0.96, 1), segments=6); [rod(f"Neon_Wire_{k}", (2.85 + k * .55, -.045, 2.11), (2.85 + k * .55, -.045, 2.5), .004, IRON, 4) for k in (-1, 1)]
    bx("CoatRail", -.55, -.35, .0, .03, 1.60, 1.72, WOOD_DK) ; coat("RainCoat", -.72, .03, 1.72, math.pi, (0.24, 0.32, 0.30, 1), 1.0, .36); flat("Notice", "S", 0, 1.10, 1.45, 0, .012, 1.35, 1.80, (0.82, 0.76, 0.62, 1))
    # the kitchen beyond: the back stairs' bottom step by the doorway, a range, the walk-in
    K = (0.72, 0.72, 0.68, 1); bx("K_Floor", .6, 5.2, D + .2, 16.0, -.12, 0, (0.46, 0.44, 0.42, 1)); bx("K_Ceiling", .6, 5.2, D + .2, 16.0, H, H + .1, K); bx("K_W", .4, .6, D + .2, 16.0, 0, H, K); bx("K_E", 5.2, 5.4, D + .2, 16.0, 0, H, K); bx("K_N", .4, 5.4, 16.0, 16.2, 0, H, K); bx("K_SkinL", .6, 2.75, D + .2, D + .215, 0, H, K); bx("K_SkinR", 3.75, 5.2, D + .2, D + .215, 0, H, K); bx("K_SkinT", 2.75, 3.75, D + .2, D + .215, 2.1, H, K)
    [bx(f"BackStairs_{i}", 1.35 - .27 * i, 2.55, D + .30, D + 1.15, .19 * i, .19 * (i + 1), WOOD) if i == 0 else bx(f"BackStairs_{i}", .6, 2.55 - .27 * i, D + .30, D + 1.15, .19 * i, .19 * (i + 1), WOOD) for i in range(8)]; rod("BackStairs_Rail", (2.5, D + 1.18, .95), (.7, D + 1.18, 2.2), .025, WOOD_DK); [rod(f"BackStairs_Post_{i}", (2.5 - .6 * i, D + 1.18, .40 * i), (2.5 - .6 * i, D + 1.18, .95 + .415 * i), .018, WOOD_DK) for i in range(3)]
    bx("K_Range", 1.6, 3.2, 15.2, 16.0, 0, .92, CHROME); bx("K_Hood", 1.5, 3.3, 15.0, 16.0, 1.9, 2.4, CHROME); [make_cyl(f"K_Pot_{i}", (1.9 + .45 * i, 15.6, 1.02), .15, .20, (0.60, 0.60, 0.60, 1), segments=14) for i in range(3)]; bx("K_WalkIn", 4.9, 5.2, 12.9, 14.2, 0, 2.2, (0.80, 0.80, 0.78, 1)); bx("K_WalkInHandle", 4.84, 4.90, 13.0, 13.08, .95, 1.25, CHROME); globe("K_Lamp", 3.2, 13.6, 2.7, .14, H)
    # Front Street: walk, bench, lamps, the shops across; the bay to the west with the pier and the north hill
    bx("Walk", -30, 40, -2.6, -.2, -.25, -.06, (0.50, 0.49, 0.48, 1)); bx("StreetBed", -30, 60, -11, -2.6, -.4, -.20, (0.30, 0.31, 0.33, 1)); bx("Walk_Far", -30, 60, -13, -11, -.25, -.06, (0.50, 0.49, 0.48, 1)); bx("Bench_Seat", -2.6, -1.0, -.85, -.42, .34, .39, WOOD); bx("Bench_Back", -2.6, -1.0, -.42, -.37, .50, .82, WOOD); [bx(f"Bench_Leg_{k}", x, x + .06, -.82, -.40, -.06, .34, IRON) for k, x in enumerate((-2.5, -1.16))]; [post_lamp(f"StreetLamp_{i}", x, -2.2, -.06, 3.7) for i, x in enumerate((-5.5, 6.5, 18))]
    s = Batch("Shops")
    for i in range(7): x = -12 + 7.6 * i; h = 5 + 1.2 * (i % 3); c = ((0.46, 0.44, 0.42, 1), (0.40, 0.46, 0.48, 1), (0.52, 0.42, 0.36, 1))[i % 3]; s.box(x, -17, -.1, 7.2, 8, h, c); s.roof(x, -17, h - .1, 7.8, 8.8, 2.0, (0.26, 0.27, 0.30, 1)); [s.box(x + k * 1.8, -12.95, .8, 1.9, .1, 1.5, (0.90, 0.68, 0.38, 1) if (i + k) % 3 == 0 else (0.22, 0.26, 0.30, 1)) for k in (-1, 1)]; [s.box(x + k * 1.8, -12.95, 3.2, .9, .1, 1.2, (0.24, 0.27, 0.31, 1)) for k in (-1, 1)]; s.box(x, -12.9, 2.6, 6.6, .14, .5, shade(c, .7))
    s.done(); bx("Boardwalk", -9.5, -X - .2, -30, 40, -.3, -.08, (0.40, 0.35, 0.30, 1)); rail("BayRail", [(-9.2, -28), (-9.2, 38)], 1.0, (0.36, 0.31, 0.27, 1), .045, 2.4, foot=False); bx("Bay", -260, -9.5, -200, 240, -3.2, -2.6, (0.32, 0.38, 0.46, 1)); w = Batch("BayWaves"); [w.box(rnd.uniform(-110, -12), rnd.uniform(-60, 80), -2.6, .4, rnd.uniform(2, 6), .05, (0.46, 0.52, 0.58, 1)) for _ in range(160)]; w.done()
    bx("Pier_Deck", -85, -12, 27, 30.5, -.7, -.35, (0.36, 0.32, 0.29, 1)); [bx(f"Pier_Pile_{i}{k}", -84 + 6 * i, -83.6 + 6 * i, y, y + .4, -3.4, -.6, (0.28, 0.25, 0.23, 1)) for i in range(12) for k, y in enumerate((27.2, 30))]; rail("PierRail", [(-85, 27.1), (-12, 27.1)], 1.0, (0.34, 0.30, 0.27, 1), .06, 4, foot=False, z=-.35); bx("Pier_Shed", -83, -79.6, 27.4, 30.2, -.35, 2.0, (0.42, 0.40, 0.38, 1)); loft("Pier_ShedRoof", [[(-83.4, y, 1.95), (-79.2, y, 1.95), (-81.3, y, 3.2)] for y in (27.2, 30.4)], (0.24, 0.25, 0.27, 1)); [post_lamp(f"PierLamp_{i}", x, 30.2, -.35, 3.6) for i, x in enumerate((-22, -46, -70))]
    loft("NorthHill", [[(x, 78 + 46 * math.cos(t), -4 + h * max(0, math.sin(t))) for t in [math.pi * k / 9 for k in range(10)]] for x, h in ((-150, 10), (-105, 34), (-60, 44), (-10, 26), (30, 30), (80, 40))], (0.17, 0.22, 0.24, 1)); [fir(f"HillFir_{i}", -126 + 9.5 * i, 48 + (i % 4) * 4, 12 + (i % 4) * 4, 11, 3, (0.13, 0.18, 0.18, 1), seed=i) for i in range(17)]; bx("GlassHouse", -74, -62, 60, 68, 37, 43, (0.40, 0.48, 0.56, 1)); [bx(f"GlassHouse_Bar_{i}", -74 + 2.4 * i, -73.8 + 2.4 * i, 59.8, 60, 37, 43, (0.20, 0.22, 0.25, 1)) for i in range(6)]
    out("missing_link_front_street", gamma=.72)


if __name__ == "__main__": main()
