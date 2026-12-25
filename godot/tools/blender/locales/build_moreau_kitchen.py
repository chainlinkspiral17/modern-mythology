"""The kitchen on Larkspur Drive — vol 8, chapters 21 to 29 and 38, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from:
  vol8_ch21_one_tree 78      "She sat at the table under the fluorescent ring"
  vol8_ch22_freon 38         "a candle going on the windowsill, a white one"
  vol8_ch25_door_b 54, 56    "Esther's chair, on the side by the window", the sixth
                             plate "at the end of the table, where nobody sat"
  vol8_ch27_visits 10, 143-145 the linoleum; "with the window over the sink looking out
                             on the carport and the old maroon bicycle … rusted solid
                             now"; "Esther stood at the stove. Delia stood at the sink.
                             Six places on the table between them."
  vol8_ch27_visits_b 26      "There was a knock at the kitchen door" (its own door outside)
  vol8_ch28_niece 10, 41     "the plate one thumb from the edge of the table"; "The
                             calendar from Alvarado Tire & Brake on the wall by the phone"
  vol8_ch28_niece_b 72       the tablecloth
  vol8_ch29_place 21, 103    the bike "leaning against the post where it had leaned for
                             eighty years"; the drain in the carport slab
Laid out after vol8_moreau_kitchen.jpg: sink and window in the north wall, stove and
refrigerator on the east, the hall door and the telephone on the left. The painting has a
bare table; the text has a cloth and six places, so the set has them.

Room x -3.4..2.5, y 0..4.2 (its north-west corner is the hall, x < -1.75, y > 3.0). The
opening in the south wall goes to the front room, the door in the east wall outside.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_cyl, make_rot_box, make_tube, make_lathe, make_soft_box
from _props.stage_kit import *
from _props.stage_kit_b import Batch, loft, placed, plate, car
from _props.stage_kit_c8 import *

WALL, LINO, CAB, TOP, OLIVE = (0.80, 0.74, 0.62, 1), (0.70, 0.60, 0.38, 1), (0.40, 0.25, 0.16, 1), (0.74, 0.62, 0.42, 1), (0.42, 0.44, 0.24, 1)
H = 2.45


def bicycle(name, col, tyre):
    """a girl's bicycle along local x, standing upright on z 0"""
    for x in (-.52, .52):
        make_tube(f"{name}_Tyre_{x:+.1f}", [(x + .33 * math.cos(math.tau * k / 22), 0, .34 + .33 * math.sin(math.tau * k / 22)) for k in range(23)], .022, tyre, segments=6)
        for k in range(8): a = math.tau * k / 8; rod(f"{name}_Spoke_{x:+.1f}{k}", (x, 0, .34), (x + .31 * math.cos(a), 0, .34 + .31 * math.sin(a)), .005, col, 4)
    T = lambda n, a, b, r=.017: rod(f"{name}_{n}", a, b, r, col, 7)
    bb, seat, head, headb = (-.10, 0, .30), (-.24, 0, .78), (.34, 0, .84), (.38, 0, .68)
    T("Down", bb, headb); make_tube(f"{name}_Step", [headb, (.12, 0, .48), (-.17, 0, .52)], .017, col, segments=7); T("Seat", bb, seat); T("Fork", head, (.52, 0, .34)); T("StayA", bb, (-.52, 0, .34), .011); T("StayB", (-.20, 0, .66), (-.52, 0, .34), .011)
    make_tube(f"{name}_Bars", [(.22, -.27, .98), (.30, -.24, 1.0), (.32, 0, .92), (.30, .24, 1.0), (.22, .27, .98)], .013, col, segments=6); T("Stem", head, (.32, 0, .93)); make_soft_box(f"{name}_Saddle", (-.27, 0, .83), (.27, .17, .07), shade(tyre, 1.3), round=.6); ball(f"{name}_Nest", -.27, .02, .77, .06, (0.56, 0.50, 0.42, 1), noise=.15)
    make_cyl(f"{name}_Crank", (-.10, 0, .30), .09, .02, col, axis="Y", segments=14); rod(f"{name}_PedalArm", (-.10, .04, .30), (-.02, .04, .16), .010, col); bx(f"{name}_Pedal", -.07, .03, .04, .12, .15, .17, tyre)
    for x in (-.52, .52): make_tube(f"{name}_Guard_{x:+.1f}", [(x + .37 * math.cos(t), 0, .34 + .37 * math.sin(t)) for t in [math.pi * (.15 + .75 * k / 8) for k in range(9)]], .016, shade(col, .85), segments=5)


def cupboards(name, side, at, u0, u1, z0, z1, d, n, drawers=False):
    flat(f"{name}_Body", side, at, u0, u1, 0, d, z0, z1, shade(CAB, .92)); w = (u1 - u0) / n
    for i in range(n):
        a, b = u0 + w * i + .02, u0 + w * (i + 1) - .02; top = z1 - (.22 if drawers else .03)
        flat(f"{name}_Door_{i}", side, at, a, b, d, d + .02, z0 + (.12 if drawers else .03), top, CAB); P = flat; k = 1 if i % 2 == 0 else -1; u = (b - .05) if k > 0 else (a + .05); P(f"{name}_Knob_{i}", side, at, u - .014, u + .014, d + .02, d + .045, (top - .12) if drawers else z0 + .10, (top - .09) if drawers else z0 + .13, BRASS)
        if drawers: P(f"{name}_Drawer_{i}", side, at, a, b, d, d + .02, z1 - .20, z1 - .03, CAB); P(f"{name}_Pull_{i}", side, at, (a + b) / 2 - .05, (a + b) / 2 + .05, d + .02, d + .045, z1 - .13, z1 - .11, BRASS)
    if drawers: flat(f"{name}_Kick", side, at, u0, u1, d - .02, d + .001, z0, z0 + .09, shade(CAB, .5))


def main():
    clear_scene(); WX, Y1 = -1.75, 4.2
    # the shell: an L, the hall in its corner
    bx("Floor", -3.6, 2.7, -.2, 4.4, -.12, 0, LINO); bx("Ceiling", -3.6, 2.7, -.2, 4.4, H, H + .12, (0.86, 0.84, 0.78, 1)); t = Batch("Lino")
    for i in range(20):
        for j in range(14):
            x, y = -3.4 + .30 * i, .30 * j
            if not (x > 2.4 or (x < WX and y > 2.8)): t.box(x + .15, y + .15, 0, .285, .285, .004, shade(LINO, 1.04 if (i + j) % 2 else .93)); t.box(x + .15, y + .15, .004, .10, .10, .001, shade(LINO, .82), yaw=.785)
    t.done()
    win = (.45, 1.12, 2.02, 1.75)
    wall("Wall_N", "N", WX, 2.5, 0, Y1, H, WALL, [win], base=(0.44, 0.30, 0.20, 1)); wall("Wall_E", "E", -3.4, 2.5, 0, Y1, H, WALL, [(.72, 0, 2.05, .92)], base=(0.44, 0.30, 0.20, 1)); wall("Wall_W", "W", -3.4, 2.5, 0, 3.0, H, WALL, base=(0.44, 0.30, 0.20, 1)); wall("Wall_S", "S", -3.4, 2.5, 0, Y1, H, WALL, [(0.0, 0, 2.12, 2.5)], base=(0.44, 0.30, 0.20, 1), t=.15)
    bx("Wall_Jog_Under", WX - .15, WX, 3.0, Y1 + .2, 0, H, WALL); wall("Wall_Hall", "N", -3.4, WX - .15, 0, 3.0, H, WALL, [(-2.72, 0, 2.05, .86)], base=(0.44, 0.30, 0.20, 1), t=.15)
    p = Batch("Wallpaper")                                                                 # small sprigs, only on the sink wall and its corner
    for i in range(58):
        for j in range(34):
            u, z = -1.70 + .073 * i + (.036 if j % 2 else 0), .95 + .044 * j
            if u < 2.45 and not (win[0] - 1.02 < u < win[0] + 1.02 and 1.0 < z < 2.16) and (i * 7 + j * 5) % 4 == 0: p.box(u, 4.196, z, .022, .008, .026, (0.62, 0.60, 0.40, 1))
    p.done(); flat("OpeningTrim_L", "S", 0, -1.35, -1.25, 0, .03, 0, 2.20, (0.86, 0.84, 0.78, 1)); flat("OpeningTrim_R", "S", 0, 1.25, 1.35, 0, .03, 0, 2.20, (0.86, 0.84, 0.78, 1)); flat("OpeningTrim_T", "S", 0, -1.25, 1.25, 0, .03, 2.12, 2.20, (0.86, 0.84, 0.78, 1))
    # the sink wall
    window("SinkWindow", "N", Y1, *win[:3], win[3], (0.88, 0.86, 0.80, 1), cols=2, rows=1, sill=.12)
    curtain("Valance", "N", Y1, win[0] - 1.0, win[0] + 1.0, 1.84, 2.20, (0.78, 0.74, 0.56, 1), folds=16, depth=.035, out=.05)
    cupboards("Base_L", "N", Y1, WX, .02, 0, .87, .58, 4, True); cupboards("Base_M", "N", Y1, .02, .92, 0, .87, .58, 2, True); cupboards("Base_R", "N", Y1, .92, 1.86, 0, .87, .58, 2, True); bx("Base_Corner", 1.86, 2.5, 3.62, Y1, 0, .87, shade(CAB, .92))
    sx = win[0]; bx("Counter_L", WX, sx - .42, 3.58, Y1, .87, .91, TOP); bx("Counter_R", sx + .42, 2.5, 3.58, Y1, .87, .91, TOP); bx("Counter_F", sx - .42, sx + .42, 3.58, 3.68, .87, .91, TOP); bx("Counter_B", sx - .42, sx + .42, 4.10, Y1, .87, .91, TOP); bx("Counter_Splash", WX, 2.5, 4.17, Y1, .91, 1.01, TOP)
    for k, (a, b) in enumerate(((-.41, -.015), (.015, .41))): bx(f"Sink_Bowl_{k}", sx + a, sx + b, 3.69, 4.09, .72, .735, CHROME)
    for n, a in (("L", (-.42, -.405, 3.68, 4.10)), ("M", (-.015, .015, 3.68, 4.10)), ("R", (.405, .42, 3.68, 4.10)), ("F", (-.42, .42, 3.68, 3.695)), ("K", (-.42, .42, 4.085, 4.10))): bx(f"Sink_Side_{n}", sx + a[0], sx + a[1], a[2], a[3], .72, .918, CHROME)
    make_tube("Tap", [(sx, 4.13, .91), (sx, 4.13, 1.12), (sx, 4.06, 1.17), (sx, 3.95, 1.12)], .013, CHROME, segments=8); [make_cyl(f"Tap_{k:+d}", (sx + .11 * k, 4.13, .945), .022, .07, CHROME) for k in (-1, 1)]
    cupboards("Upper_L", "N", Y1, WX, -.62, 1.42, 2.20, .34, 2); cupboards("Upper_R", "N", Y1, 1.52, 2.5, 1.42, 2.20, .34, 2); bx("Soffit_L", WX, -.62, 3.86, Y1, 2.20, H, WALL); bx("Soffit_R", 1.52, 2.5, 3.86, Y1, 2.20, H, WALL)
    # things along the counter: percolator, flour tin, plants, drainer, toaster, knives, the candle on the sill
    bx("Coffee_Base", -1.42, -1.20, 3.80, 4.06, .91, .95, IRON); bx("Coffee_Back", -1.42, -1.20, 3.97, 4.06, .95, 1.22, IRON); bx("Coffee_Head", -1.42, -1.20, 3.80, 4.06, 1.18, 1.26, IRON); make_lathe("Coffee_Pot", (-1.31, 3.88, .95), [(0, 0), (.065, 0), (.075, .08), (.05, .15), (0, .15)], (0.30, 0.20, 0.14, .8), segments=12)
    make_cyl("FlourTin", (-.98, 3.95, 1.03), .105, .24, WHITE, segments=18); make_cyl("FlourTin_Lid", (-.98, 3.95, 1.16), .11, .03, CHROME, segments=18); plant("SillPlant_A", -.28, 4.12, 1.12, .34, .13, WHITE, (0.30, 0.44, 0.22, 1), 3, True); plant("SillPlant_B", -.06, 4.13, 1.12, .22, .07, (0.62, 0.36, 0.24, 1), (0.34, 0.48, 0.24, 1), 4)
    make_lathe("Candle_Glass", (1.10, 4.12, 1.12), [(0, 0), (.032, 0), (.032, .18), (0, .18)], (0.93, 0.92, 0.88, 1), segments=12); make_lathe("Candle_Flame", (1.10, 4.12, 1.30), [(0, 0), (.012, .02), (0, .06)], BULB, segments=6); make_lathe("SoapBottle", (.95, 4.03, .91), [(0, 0), (.03, 0), (.03, .14), (.012, .18), (.012, .21), (0, .21)], (0.32, 0.56, 0.30, 1), segments=10)
    d = Batch("Drainer"); [d.box(1.24, 3.70 + .035 * k, .93, .40, .008, .008, CHROME) for k in range(12)]; [d.box(1.24 + s * .20, 3.89, .93, .010, .40, .13, CHROME) for s in (-1, 1)]; [d.box(1.10 + .055 * k, 3.90, .945, .012, .23, .20, WHITE, roll=.12) for k in range(6)]; d.box(1.24, 3.89, .912, .44, .44, .012, (0.80, 0.78, 0.70, 1)); d.done(); make_soft_box("Toaster", (1.70, 3.94, 1.01), (.27, .17, .19), CHROME, round=.3); make_rot_box("KnifeBlock", (2.02, 4.02, 1.02), (.11, .16, .22), (0.52, 0.36, 0.22, 1), roll=.25); [rod(f"Knife_{k}", (1.99 + .03 * k, 3.96, 1.12), (1.99 + .03 * k, 3.91, 1.21), .009, IRON) for k in range(3)]
    bx("DishTowel", .98, 1.16, 3.545, 3.575, .55, .93, (0.84, 0.78, 0.74, 1)); [bx(f"DishTowel_Band_{k}", .98, 1.16, 3.541, 3.546, .60 + .07 * k, .62 + .07 * k, (0.70, 0.30, 0.26, 1)) for k in range(4)]
    # the stove and the refrigerator on the east wall
    bx("Stove_Body", 1.90, 2.48, 2.78, 3.54, .05, .90, WHITE); bx("Stove_Top", 1.88, 2.50, 2.78, 3.54, .90, .925, (0.80, 0.80, 0.77, 1)); bx("Stove_Back", 2.42, 2.50, 2.78, 3.54, .925, 1.12, WHITE); bx("Stove_Oven", 1.875, 1.90, 2.84, 3.48, .20, .70, (0.78, 0.78, 0.75, 1)); bx("Stove_Glass", 1.868, 1.876, 2.98, 3.34, .36, .58, (0.12, 0.12, 0.13, 1)); rod("Stove_Handle", (1.845, 2.88, .74), (1.845, 3.44, .74), .014, CHROME); bx("Stove_Drawer", 1.88, 1.90, 2.84, 3.48, .08, .18, (0.72, 0.72, 0.70, 1))
    for k in range(4): make_cyl(f"Stove_Knob_{k}", (1.885, 2.92 + .16 * k, .82), .024, .03, IRON, axis="X", segments=12); x, y = 2.04 + .26 * (k % 2), 2.97 + .36 * (k // 2); make_cyl(f"Stove_Burner_{k}", (x, y, .932), .095, .014, IRON, segments=16)
    make_lathe("RicePot", (2.04, 3.33, .94), [(0, 0), (.115, 0), (.12, .13), (.125, .135), (.07, .16), (0, .165)], (0.62, 0.62, 0.62, 1), segments=18); rod("RicePot_Handle", (1.93, 3.31, 1.05), (1.76, 3.27, 1.07), .012, IRON); bx("Stove_Towel", 1.826, 1.836, 3.02, 3.18, .42, .75, (0.70, 0.32, 0.28, 1))
    F = (0.84, 0.81, 0.70, 1); bx("Fridge_Body", 1.86, 2.48, 1.92, 2.70, .06, 1.72, F); bx("Fridge_Door", 1.80, 1.86, 1.93, 2.69, .10, 1.18, shade(F, 1.03)); bx("Fridge_Freezer", 1.80, 1.86, 1.93, 2.69, 1.20, 1.70, shade(F, 1.03)); rod("Fridge_HandleA", (1.775, 2.64, .72), (1.775, 2.64, 1.12), .014, CHROME); rod("Fridge_HandleB", (1.775, 2.64, 1.26), (1.775, 2.64, 1.52), .014, CHROME)
    for k, (y, z, w, h, c) in enumerate(((2.10, 1.50, .15, .10, (0.50, 0.60, 0.68, 1)), (2.36, 1.44, .08, .11, (0.72, 0.60, 0.40, 1)), (2.12, .92, .16, .22, WHITE), (2.40, .98, .11, .08, (0.60, 0.40, 0.34, 1)))): bx(f"Fridge_Paper_{k}", 1.794, 1.80, y - w / 2, y + w / 2, z, z + h, c)
    bx("Fridge_Card_S", 2.05, 2.24, 1.913, 1.92, 1.34, 1.48, (0.46, 0.58, 0.68, 1)); bx("Fridge_List", 2.05, 2.21, 1.913, 1.92, .92, 1.18, WHITE); plant("FridgePlant", 2.02, 2.52, 1.72, .32, .20, (0.55, 0.36, 0.26, 1), (0.30, 0.46, 0.22, 1), 7, True); make_cyl("CoffeeTin", (2.30, 2.12, 1.81), .075, .18, (0.62, 0.18, 0.14, 1), segments=18)
    rug("Mat", .55, 1.60, 2.95, 3.40, (0.46, 0.42, 0.34, 1))
    # the east door to the carport side, the calendar, the telephone, the hall
    E = (0.84, 0.82, 0.76, 1)
    bx("BackDoor_Low", 2.55, 2.60, .28, 1.16, 0, 1.0, E); bx("BackDoor_Top", 2.55, 2.60, .28, 1.16, 1.90, 2.05, E); [bx(f"BackDoor_Stile_{i}", 2.55, 2.60, a, a + .13, 1.0, 1.90, E) for i, a in enumerate((.28, 1.03))]; bx("BackDoor_Pane", 2.57, 2.58, .41, 1.03, 1.0, 1.90, GLASS); bx("BackDoor_Mun", 2.555, 2.595, .70, .74, 1.0, 1.90, E); bx("BackDoor_MunH", 2.555, 2.595, .41, 1.03, 1.43, 1.47, E); ball("BackDoor_Knob", 2.53, 1.08, 1.0, .032, BRASS)
    for n, a in (("L", (.17, .26, 0, 2.14)), ("R", (1.18, 1.27, 0, 2.14)), ("T", (.26, 1.18, 2.05, 2.14))): bx(f"BackDoor_Case_{n}", 2.47, 2.50, *a, E)
    bx("Calendar_Card", -2.02, -1.80, 2.975, 3.0, 1.62, 2.12, WHITE); bx("Calendar_Head", -2.01, -1.81, 2.970, 2.976, 2.02, 2.11, (0.66, 0.22, 0.16, 1)); make_tube("Calendar_Tyre", [(-1.91 + .055 * math.cos(math.tau * k / 16), 2.970, 1.93 + .062 * math.sin(math.tau * k / 16)) for k in range(17)], .018, (0.13, 0.13, 0.13, 1)); bx("Calendar_Month", -2.02, -1.80, 2.972, 3.0, 1.34, 1.60, WHITE); [bx(f"Calendar_Row_{k}", -2.0, -1.82, 2.968, 2.973, 1.37 + .038 * k, 1.385 + .038 * k, (0.60, 0.60, 0.58, 1)) for k in range(5)]
    bx("Phone_Body", -2.19, -2.09, 2.93, 3.0, 1.30, 1.55, (0.80, 0.70, 0.46, 1)); make_soft_box("Phone_Handset", (-2.14, 2.90, 1.44), (.055, .05, .24), (0.76, 0.66, 0.42, 1), round=.4); make_tube("Phone_Cord", [(-2.14 + .02 * math.sin(k * 1.9), 2.91 + .02 * math.cos(k * 1.9), 1.31 - .012 * k) for k in range(60)] + [(-2.13, 2.95, .60), (-2.11, 2.97, 1.0), (-2.10, 2.97, 1.30)], .007, (0.72, 0.62, 0.40, 1), segments=5); bx("LightSwitch", -1.98, -1.90, 2.99, 3.0, 1.12, 1.24, WHITE)
    bx("TrashCan", -1.68, -1.34, 3.02, 3.38, 0, .56, (0.76, 0.68, 0.52, 1)); bx("TrashCan_Lid", -1.70, -1.32, 3.00, 3.40, .56, .70, (0.42, 0.24, 0.17, 1))
    D = (0.74, 0.58, 0.38, 1)
    for n, a in (("L", (-3.24, -3.15, 0, 2.14)), ("R", (-2.29, -2.20, 0, 2.14)), ("T", (-3.15, -2.29, 2.05, 2.14))): bx(f"HallDoor_Case_{n}", a[0], a[1], 2.97, 3.0, a[2], a[3], E)
    make_rot_box("HallDoor_Leaf", (-3.10, 3.53, 1.02), (.80, .04, 2.02), D, yaw=1.48); ball("HallDoor_Knob", -3.02, 3.84, 1.0, .032, BRASS)
    bx("Hall_Floor", -3.6, WX, 3.0, 8.2, -.12, 0, (0.46, 0.32, 0.20, 1)); bx("Hall_Ceiling", -3.6, WX, 3.0, 8.2, H, H + .12, (0.80, 0.78, 0.72, 1)); bx("Hall_W", -3.6, -3.4, 3.0, 8.2, 0, H, (0.52, 0.62, 0.62, 1)); bx("Hall_E", WX - .15, WX, 4.4, 8.2, 0, H, (0.52, 0.62, 0.62, 1)); bx("Hall_End", -3.6, WX, 8.0, 8.2, 0, H, (0.52, 0.62, 0.62, 1)); bx("Hall_JogSkin", WX - .16, WX - .15, 3.15, 4.4, 0, H, (0.52, 0.62, 0.62, 1))
    for i, y in enumerate((5.0, 6.7)): bx(f"Hall_Door_{i}", -3.40, -3.36, y - .42, y + .42, 0, 2.03, (0.42, 0.26, 0.17, 1)); bx(f"Hall_DoorCase_{i}", -3.40, -3.375, y - .51, y + .51, 0, 2.12, E); ball(f"Hall_Knob_{i}", -3.33, y + .34, 1.0, .03, BRASS)
    bx("Hall_EndDoor", -2.95, -2.13, 7.94, 8.0, 0, 2.03, (0.42, 0.26, 0.17, 1)); bx("Hall_Closet", WX - .19, WX - .15, 5.3, 6.1, 0, 2.03, (0.70, 0.66, 0.56, 1)); rug("Hall_Rug", -3.05, -2.25, 3.4, 5.6, (0.50, 0.30, 0.26, 1)); make_cyl("Hall_DeadBulbRose", (-2.65, 5.4, H - .03), .06, .06, WHITE); ball("Hall_DeadBulb", -2.65, 5.4, H - .10, .035, (0.60, 0.58, 0.52, 1)); coat("Hall_Coat", WX - .17, 3.75, 1.72, math.pi / 2 + math.pi, (0.24, 0.30, 0.40, 1), 1.0, .40)
    # the table: chrome dinette, cloth, six places; the sixth at the west end
    tx, ty, tw, td, th = 0.0, 1.92, 1.62, 1.0, .745
    bx("Table_Top", tx - tw / 2, tx + tw / 2, ty - td / 2, ty + td / 2, th - .045, th - .006, (0.70, 0.46, 0.26, 1)); bx("Table_Cloth", tx - tw / 2 - .008, tx + tw / 2 + .008, ty - td / 2 - .008, ty + td / 2 + .008, th - .006, th, (0.86, 0.83, 0.74, 1))
    for s in (-1, 1): bx(f"Table_ClothX_{s:+d}", tx + s * (tw / 2 + .004) - .005, tx + s * (tw / 2 + .004) + .005, ty - td / 2 - .01, ty + td / 2 + .01, th - .17, th, (0.83, 0.80, 0.71, 1)); bx(f"Table_ClothY_{s:+d}", tx - tw / 2 - .01, tx + tw / 2 + .01, ty + s * (td / 2 + .004) - .005, ty + s * (td / 2 + .004) + .005, th - .17, th, (0.83, 0.80, 0.71, 1)); bx(f"Table_Band_{s:+d}", tx - tw / 2 - .012, tx + tw / 2 + .012, ty + s * (td / 2 + .006) - .006, ty + s * (td / 2 + .006) + .006, th - .15, th - .13, (0.58, 0.62, 0.50, 1))
    for i, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))): make_tube(f"Table_Leg_{i}", [(tx + a * .70, ty + b * .40, th - .04), (tx + a * .74, ty + b * .43, 0)], .020, CHROME, segments=8)
    s = Batch("Places"); hy = td / 2
    for x, y, a in ((-.42, ty + hy, math.pi), (.42, ty + hy, math.pi), (-.42, ty - hy, 0), (.42, ty - hy, 0), (tw / 2, ty, math.pi / 2), (-tw / 2, ty, -math.pi / 2)): place_setting(s, tx + x, y, th, a)
    s.done(); bowl("OrangeBowl", .02, ty, th, WHITE, .15, .10); [ball(f"Orange_{k}", .02 + .07 * math.cos(k * 1.26), ty + .07 * math.sin(k * 1.26), th + .10, .042, (0.86, 0.50, 0.16, 1)) for k in range(5)]; ball("Orange_5", .02, ty, th + .15, .042, (0.86, 0.50, 0.16, 1)); bx("Napkins", -.27, -.19, ty - .05, ty + .05, th, th + .12, CHROME); [make_cyl(f"Shaker_{k}", (-.15, ty - .06 + .09 * k, th + .045), .018, .09, CHROME) for k in range(2)]
    for i, (x, y, a) in enumerate(((-.42, 2.66, math.pi), (.42, 2.66, math.pi), (-.42, 1.20, 0), (.42, 1.16, .08), (1.05, 1.92, math.pi / 2), (-1.06, 1.92, -math.pi / 2))): chrome_chair(f"Chair_{i}", x, y, a, OLIVE)
    # the fluorescent ring
    make_cyl("Ring_Pan", (0, 1.92, H - .03), .20, .06, WHITE, segments=24); make_tube("Ring_Tube", [(.19 * math.cos(math.tau * k / 28), 1.92 + .19 * math.sin(math.tau * k / 28), H - .10) for k in range(29)], .017, (1, 1, .94, 1), segments=8); [rod(f"Ring_Clip_{k}", (.19 * math.cos(k * 2.09), 1.92 + .19 * math.sin(k * 2.09), H - .10), (.17 * math.cos(k * 2.09), 1.92 + .17 * math.sin(k * 2.09), H - .04), .008, CHROME) for k in range(3)]
    # west wall: a low dresser with the ledgers and the adding machine
    cupboards("Dresser", "W", -3.4, .35, 2.05, 0, .87, .46, 3, True); bx("Dresser_Top", -3.40, -2.88, .32, 2.08, .87, .91, TOP); [bx(f"Ledger_{k}", -3.32, -2.98, 1.30 + .02 * k, 1.56 + .02 * k, .91 + .035 * k, .942 + .035 * k, (0.24, 0.38, 0.27, 1)) for k in range(3)]; make_rot_box("AddingMachine", (-3.12, .85, .96), (.28, .22, .09), (0.66, 0.64, 0.56, 1), yaw=1.5, roll=.12); make_cyl("AddingMachine_Roll", (-3.27, .85, 1.04), .03, .10, WHITE, axis="Y", segments=12); frame("Picture_W", "W", -3.4, 1.2, 1.62, .52, .42, (0.40, 0.27, 0.18, 1), (0.60, 0.58, 0.46, 1)); make_cyl("Clock", (-3.38, 2.45, 1.95), .13, .04, WHITE, axis="X", segments=20); rod("Clock_Hand", (-3.355, 2.45, 1.95), (-3.355, 2.50, 2.02), .006, IRON)
    # the front room, seen through the opening
    C = (0.56, 0.48, 0.38, 1); FW = (0.76, 0.72, 0.62, 1); y0 = -4.4; bx("Front_Floor", -3.6, 2.7, y0 - .2, -.15, -.12, 0, C); bx("Front_Ceiling", -3.6, 2.7, y0 - .2, -.15, H, H + .12, (0.86, 0.84, 0.78, 1)); wall("Front_Wall_S", "S", -3.4, 2.5, y0, -.15, H, FW, [(-1.2, .75, 2.0, 1.9), (1.45, 0, 2.05, .95)]); wall("Front_Wall_W", "W", -3.4, 2.5, y0, -.15, H, FW); wall("Front_Wall_E", "E", -3.4, 2.5, y0, -.15, H, FW)
    for i, (a, b) in enumerate(((-3.4, -1.25), (1.25, 2.5))): bx(f"Front_Skin_{i}", a, b, -.16, -.15, 0, H, FW)
    bx("Front_SkinOver", -1.25, 1.25, -.16, -.15, 2.12, H, FW); window("FrontWindow", "S", y0, -1.2, .75, 2.0, 1.9, E, cols=3, rows=2); door("FrontDoor", "S", y0, 1.45, (0.46, 0.32, 0.22, 1), w=.95, frame=E); [curtain(f"FrontCurtain_{k:+d}", "S", y0, -1.2 + k * 1.08 - .22, -1.2 + k * 1.08 + .22, .55, 2.14, (0.62, 0.56, 0.40, 1), 4) for k in (-1, 1)]
    armchair("RayChair", -2.55, -1.5, 2.2, (0.44, 0.30, 0.22, 1), (0.36, 0.24, 0.16, 1), .82); bx("TV_Stand", 1.9, 2.45, -2.6, -1.5, 0, .50, (0.40, 0.27, 0.18, 1)); bx("TV_Set", 1.95, 2.42, -2.45, -1.65, .50, 1.08, (0.24, 0.20, 0.17, 1)); bx("TV_Glass", 1.935, 1.952, -2.33, -1.90, .58, 1.0, (0.24, 0.29, 0.30, 1)); rug("FrontRug", -1.6, 1.0, -3.4, -1.0, (0.50, 0.34, 0.26, 1)); make_soft_box("Sofa_Seat", (-1.2, -3.82, .30), (1.9, .80, .32), (0.50, 0.42, 0.30, 1), round=.2); make_soft_box("Sofa_Back", (-1.2, -4.12, .62), (1.9, .24, .52), (0.50, 0.42, 0.30, 1), round=.3); [make_soft_box(f"Sofa_Arm_{k:+d}", (-1.2 + k * .97, -3.85, .42), (.20, .80, .46), (0.48, 0.40, 0.29, 1), round=.3) for k in (-1, 1)]; frame("Picture_Front", "W", -3.4, -2.6, 1.6, .7, .55, (0.44, 0.32, 0.20, 1), (0.60, 0.56, 0.46, 1))
    # outside: the carport slab, its post and the bicycle, the drain, the fence, next door
    K, S = (0.66, 0.63, 0.57, 1), (0.80, 0.78, 0.72, 1); bx("Yard", -30, 40, -30, 40, -.62, -.45, (0.46, 0.48, 0.28, 1)); bx("Carport_Slab", WX, 8.6, 4.4, 10.6, -.45, -.32, K); bx("Side_Walk", 2.7, 5.2, -1.5, 4.4, -.45, -.33, K); bx("BackStep", 2.7, 3.6, .1, 1.3, -.45, -.10, shade(K, .92))
    for i, (x, y) in enumerate(((1.05, 8.2), (4.6, 8.2), (8.3, 8.2), (8.3, 4.6))): bx(f"Carport_Post_{i}", x - .06, x + .06, y - .06, y + .06, -.32, 2.35, S)
    bx("Carport_Beam", WX, 8.5, 8.1, 8.3, 2.33, 2.52, S); bx("Carport_Roof", WX - .1, 8.8, 4.35, 8.9, 2.52, 2.62, shade(S, .8)); [bx(f"Carport_Joist_{i}", -1.4 + 1.2 * i, -1.32 + 1.2 * i, 4.4, 8.8, 2.40, 2.52, shade(S, .85)) for i in range(9)]; make_cyl("Drain", (2.3, 6.3, -.315), .14, .012, IRON, segments=16)
    placed(lambda: bicycle("Bike", (0.44, 0.17, 0.14, 1), (0.15, 0.14, 0.14, 1)), (1.02, 7.98, -.32), yaw=.05, pitch=-.10, s=1.05)
    bx("Workbench", 5.4, 7.6, 7.3, 7.95, .38, .46, (0.46, 0.36, 0.26, 1)); [bx(f"Workbench_Leg_{i}", x, x + .08, 7.4, 7.48, -.32, .38, (0.40, 0.31, 0.22, 1)) for i, x in enumerate((5.5, 7.4))]; bx("OldUnit", 5.8, 6.5, 7.35, 7.85, .46, .86, (0.62, 0.62, 0.58, 1)); [bx(f"Fence_{i}", -14 + .26 * i, -13.78 + .26 * i, 14.0, 14.05, -.45, 1.30 + .03 * (i % 3), (0.58, 0.52, 0.44, 1)) for i in range(130)]; tree("Tree_A", -4, 19, 7, 2.8, -.45, (0.36, 0.44, 0.22, 1), seed=2); tree("Tree_B", 9, 21, 8, 3.2, -.45, (0.34, 0.42, 0.22, 1), seed=5); tree("Tree_C", 18, 6, 7, 2.6, -.45, seed=8); bush("Bush_A", 12, 13, .9, 1.4, -.45)
    bx("NextDoor_Body", -3, 9, 22, 30, -.45, 2.4, (0.74, 0.66, 0.60, 1)); loft("NextDoor_Roof", [[(-3.6, y, 2.3), (9.6, y, 2.3), (3, y, 4.6)] for y in (21.4, 30.6)], (0.44, 0.42, 0.42, 1)); bx("Carport_RoofE", 2.72, 8.8, -5.0, 4.35, 2.52, 2.62, shade(S, .8)); bx("Carport_SlabE", 2.7, 8.6, -5.2, 4.4, -.46, -.335, K); bx("Carport_PostE", 8.24, 8.36, -.6, -.48, -.32, 2.52, S); bx("East_House", 17, 27, -8, 4, -.45, 2.5, (0.70, 0.70, 0.64, 1)); bx("East_Roof", 16.6, 27.4, -8.4, 4.4, 2.5, 2.9, (0.42, 0.38, 0.36, 1)); bx("House_Eave_N", WX, 2.9, 4.4, 4.5, 2.35, 2.60, S); bx("Street", -40, 40, -26, -18, -.44, -.42, (0.36, 0.36, 0.36, 1)); bx("South_House", -9, 4, -38, -30, -.45, 2.6, (0.62, 0.40, 0.32, 1)); bx("South_Roof", -9.5, 4.5, -38.5, -29.5, 2.6, 3.2, (0.40, 0.36, 0.34, 1)); tree("OneTree", -1.8, -13, 9, 4.2, -.45, (0.32, 0.42, 0.20, 1), seed=11)
    out("moreau_kitchen", gamma=.78)


if __name__ == "__main__": main()
