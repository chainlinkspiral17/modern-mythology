"""The studio the child never leaves — vol 5 prologue, draft 2 (2026-12-25).

Reads from vol5_prelude_arcana_ep10_sound_of_silence.json:
  7  "Almost four, how old he is … Mother lost in a screen."
  8  "Father passed out on floor, arms out and head turned over. He climbs up in
      her lap"
  9  "A bag of cheerios split on the floor. He picks up pieces that have been
      kicked far down the way. Lights and noise and commotion"
  10 "He combs his hair in a tiny mirror from his mother's purse. They don't leave
      the studio. She is terrified, he is numb."
  12 "They push crayons in front of him, ask him to draw … When it rains, they
      open up the blinds, watch him watch it fall across the pane."
Laid out after the painting the scene shows (vol5_prelude_ep10_sound_of_silence.jpg): the bed
on the left under a knitted throw, a wide window with its blinds drawn up on a wet city, a
small high table and a jacket on its chair, the television on its shelf, the dark fridge at the
end of the counter; cereal, crayons, drawings and the mirror on the carpet. The middle of the
floor is clear: that is where the father lies.
Draft 2: the bedclothes hang and fold, every ring of cereal is a ring, the water runs down the
pane; behind us the chair she sits in, the bathroom, and a hall door with three locks.
One room x -3..3, y 0..7.2, 2.7 m high, on the fifth floor. Plan: v5p_studio_of_the_child.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade
from _props import deep_in as I, deep_plants as P, deep_textile as T
from _props.deep_den import *
from _props.deep_desert import noise, fbm
from _props.deep_photos import curling
from _props.deep_suburb import sheet

WALL, CEIL, TRIM, DK, SHEET, KNIT, STEEL_ = (.50, .485, .46, 1), (.54, .53, .51, 1), (.52, .51, .48, 1), (.17, .11, .075, 1), (.55, .51, .47, 1), (.17, .165, .14, 1), (.40, .41, .42, 1)
X, D, H = 3.0, 7.2, 2.7
WX, WW, W0, W1 = .05, 2.7, .82, 2.38


def the_room():
    shell("Studio", -X, X, 0, D, H, WALL, {'N': [(WX, WW, W0, W1)], 'S': [(2.1, .92, 0, 2.08), (-.4, .80, 0, 2.05)]}, trimc=TRIM, ceil=CEIL, skirt=.11, rail=0, crown=False)
    s = Shape("Carpet", 70); n = lambda a, b, k: [a + (b - a) * i / k for i in range(k + 1)]
    sheet(s, n(-X, X, 44), n(0, D, 52), lambda x, y: .004 * fbm(x * 5, y * 5, 2) - .002, lambda x, y: shade((.27, .215, .17, 1), .86 + .16 * noise(x * 1.1, y * 1.1, 3) + .12 * noise(x * 7, y * 7, 4)), deep=.12); s.emit()
    # the window: two wide panes in a grey metal frame; a deep sill; the heater in its case
    s = Shape("Window_Frame"); C = (.22, .225, .235, 1); y = D + .11
    for a, b in ((WX, .07), (WX - WW / 2 + .035, .07), (WX + WW / 2 - .035, .07)): s.box((a, y, (W0 + W1) / 2), (b, .10, W1 - W0), C, ch=.006)
    for z, b in ((W0 + .035, .07), (W1 - .035, .07)): s.box((WX, y, z), (WW, .10, b), C, ch=.006)
    for k in (-1, 1):
        c = WX + k * WW / 4
        for e in (-1, 1): s.box((c + e * (WW / 4 - .085), y - .035, (W0 + W1) / 2), (.045, .04, W1 - W0 - .14), shade(C, 1.25), ch=.004)
        for z in (W0 + .092, W1 - .092): s.box((c, y - .035, z), (WW / 2 - .14, .04, .045), shade(C, 1.25), ch=.004)
        s.box((WX + k * .12, y - .07, 1.45), (.022, .035, .12), shade(C, 1.6), ch=.004)
    s.emit(); s = Shape("Window_Sill"); s.box((WX, D - .05, W0 - .022), (WW + .22, .40, .045), (.56, .55, .52, 1), ch=.008); s.emit()
    s = Shape("Rain_On_The_Pane"); g = random.Random(4); R = (.42, .46, .50, 1)             # runs of water down the outside of the glass, frame to frame
    for i in range(15):
        x = WX + (-1 if i % 2 else 1) * g.uniform(.16, WW / 2 - .17); a, b = W1 - .11, W0 + .11; q = [(x + .006 * math.sin(t * 7 + i) + .004 * math.sin(t * 23 + 2 * i), y + .025, a + (b - a) * t) for t in [k / 14 for k in range(15)]]; s.tube(q, [.0024 + .0022 * (math.sin(k * 1.9 + i) > .6) for k in range(15)], R, 5)
    for i in range(60): s.lump((WX + (-1 if i % 2 else 1) * g.uniform(.13, WW / 2 - .13), y - .008, W0 + .118 + g.uniform(-.002, .004)), g.uniform(.006, .011), R, k=.7, noise=0, seed=i, n=7, m=4)
    s.emit(); s = Shape("Blinds"); B = (.58, .575, .56, 1)
    s.box((WX, D + .02, W1 - .028), (WW - .02, .07, .05), B, ch=.006)
    for i in range(11): s.box((WX, D + .02, W1 - .068 - .030 * i), (WW - .04, .052, .004), shade(B, .94 + .05 * (i % 2)), roll=24, ch=0)
    s.box((WX, D + .02, W1 - .400), (WW - .04, .055, .020), B, ch=.004); [s.rod((WX + e, D - .008, W1 - .06), (WX + e, D - .008, W1 - .40), .003, shade(B, .8), 4) for e in (-1.1, -.35, .4, 1.15)]; s.rod((WX - 1.27, D - .012, W1 - .05), (WX - 1.27, D - .012, 1.45), .006, shade(B, .9), 6); s.tube([(WX + 1.28, D - .01, W1 - .05), (WX + 1.285, D - .01, 1.75), (WX + 1.27, D - .012, 1.30)], .003, B, 4); s.lathe([(0, 0), (.010, .005), (.006, .035), (0, .035)], B, 8, c=(WX + 1.27, D - .012, 1.265)); s.emit()
    s = Shape("Heater"); C = (.50, .48, .44, 1); c = (.12, D - .12, .40)
    s.box(c, (1.10, .24, .50), C, ch=.018); s.box((c[0] - .10, c[1] - .122, .52), (.76, .012, .15), shade(C, .55), ch=0); [s.box((c[0] - .10, c[1] - .130, .455 + .022 * i), (.76, .02, .008), C, roll=22, ch=0) for i in range(7)]; s.box((c[0] - .10, c[1] - .122, .30), (.76, .012, .20), shade(C, .55), ch=0); [s.box((c[0] - .10, c[1] - .130, .215 + .028 * i), (.76, .02, .010), C, roll=22, ch=0) for i in range(7)]
    s.box((c[0] + .40, c[1] - .124, .52), (.20, .012, .14), shade(C, .85), ch=.004); [s.lathe([(0, -.022), (.017, -.020), (.02, 0)], shade(C, .6), 12, 'y', (c[0] + .36 + .075 * i, c[1] - .13, .52)) for i in range(2)]; s.box((c[0], c[1] + .02, .08), (1.0, .18, .16), shade(C, .6), ch=0); s.emit()
    I.make_real_door("Hall_Door", 2.1, -.1, axis='X', hinge=1, swing=1, w=.92, h=2.08, col=(.31, .30, .28, 1), trim=TRIM); I.make_real_door("Bath_Door", -.4, -.1, axis='X', hinge=-1, swing=-1, open_deg=58, w=.80, h=2.05, col=(.52, .51, .48, 1), trim=TRIM)
    s = Shape("Three_Locks"); B = (.52, .46, .32, 1)                                          # "She is terrified"
    for z in (1.22, 1.40): s.lathe([(0, -.022), (.024, -.020), (.030, -.006), (.032, 0)], B, 16, 'y', (1.76, -.0, z)); s.box((1.76, -.030 + .052 - .02, z), (.010, .02, .034), B, ch=.002)
    s.box((1.80, .035, 1.60), (.14, .02, .035), B, ch=.003); s.box((1.60, .02, 1.60), (.04, .03, .06), B, ch=.003); s.tube([(1.62, .035, 1.59), (1.68, .05, 1.545), (1.74, .05, 1.55), (1.79, .045, 1.595)], .0045, B, 5); s.lathe([(0, .02), (.012, .018), (.014, 0)], B, 10, 'y', (2.1, .0, 1.52)); s.emit()
    s = Shape("Bathroom"); T_ = (.44, .47, .46, 1)
    s.box((-.55, -2.35, 1.35), (2.3, .1, 2.7), T_, ch=0); s.box((-1.65, -1.25, 1.35), (.1, 2.1, 2.7), T_, ch=0); s.box((.55, -1.25, 1.35), (.1, 2.1, 2.7), shade(T_, .92), ch=0); s.box((-.55, -1.25, 2.72), (2.3, 2.2, .1), CEIL, ch=0); s.box((-.55, -1.25, -.05), (2.3, 2.2, .1), (.30, .31, .31, 1), ch=0)
    for i in range(12): s.box((-.55, -2.297, .12 + .15 * i), (2.1, .006, .008), shade(T_, .7), ch=0); s.box((-1.50 + .17 * i, -2.297, .9), (.008, .006, 1.75), shade(T_, .7), ch=0)
    PORC = (.66, .66, .63, 1); s.lathe([(.05, 0), (.09, .02), (.06, .10), (.055, .60), (.10, .68)], PORC, 16, c=(-.25, -2.05, 0)); s.loft([[(-.25 + a * k, -2.02 + b * k * .8, z) for a, b in ((math.cos(6.2832 * i / 20), math.sin(6.2832 * i / 20)) for i in range(20))] for k, z in ((.12, .66), (.25, .76), (.27, .84), (.24, .84), (.18, .74), (.03, .71))], PORC); s.tube([(-.25, -2.24, .84), (-.25, -2.24, .95), (-.25, -2.10, .95), (-.25, -2.10, .91)], .011, STEEL_, 8)
    s.box((-.25, -2.285, 1.50), (.52, .03, .66), STEEL_, ch=.004); s.box((-.25, -2.302 + .034, 1.50), (.47, .006, .61), (.38, .43, .45, 1), ch=0); s.box((-.25, -2.26, 1.95), (.36, .06, .07), (.80, .78, .68, 1), ch=.01); s.emit()
    s = Shape("Ceiling_Light"); s.lathe([(0, H - .12), (.11, H - .115), (.17, H - .08), (.185, H - .03), (.20, H - .028), (.20, H)], [(.62, .60, .53, 1)] * 4 + [STEEL_] * 2, 28, c=(-.1, 3.2, 0)); s.emit(); I.make_smoke_detector("Studio_Smoke", .9, 1.3, H)


def the_bed():
    """bed: head on the west wall, x -3..-.75, y 3.45..5.55"""
    x0, x1, yc, W, T_ = -2.96, -.74, 4.50, 2.02, .58; g = random.Random(5)
    s = Shape("Bed_Frame"); s.box(((x0 + x1) / 2, yc, .20), (x1 - x0, W, .16), DK, ch=.01); [s.box((a, yc + b, .06), (.07, .07, .12), DK, ch=.004) for a in (x0 + .1, x1 - .1) for b in (-W / 2 + .1, W / 2 - .1)]; s.box((x0 + .02, yc, .50), (.045, W + .04, .95), DK, ch=.012); s.emit()
    s = Shape("Mattress"); cushion(s, ((x0 + x1) / 2 + .02, yc, .42), (x1 - x0 - .05, W - .03, .26), (.52, .50, .46, 1), seed=2, r=.10, crown=.01); s.emit()
    # the cover: over the top in ridges, hanging in folds at the foot and the near side, trailing on the carpet at the corner
    hw = W / 2 + .01; s = Shape("Bed_Cover", 60)
    with s.at((x0 + .62, yc, 0)): T.bedclothes(s, x1 + .02 - (x0 + .62), hw, T_, SHEET)
    s.emit()
    s = Shape("Pillows"); cushion(s, (x0 + .34, yc - .48, .665), (.48, .74, .15), (.60, .57, .52, 1), 3, r=.13, crown=.06, yaw=6, pitch=-9, dent=.03); cushion(s, (x0 + .36, yc + .44, .665), (.48, .72, .15), (.56, .53, .49, 1), 5, r=.13, crown=.06, yaw=-9, pitch=-7, dent=.04); cushion(s, (x0 + .52, yc + .02, .70), (.34, .44, .12), (.34, .40, .44, 1), 8, r=.10, crown=.05, yaw=24, pitch=-14); s.emit()
    s = Shape("Knitted_Throw")                                                               # across the bed and down its near side to the floor
    with s.at((-1.42, yc, 0), yaw=0): T.knitted(s, -.46, .46, [(-hw - .20, .018), (-hw - .105, .05), (-hw - .085, .30), (-hw - .06, .56), (-hw + .03, .640), (-.62, .652), (-.30, .668), (0, .660), (.32, .664), (.60, .650), (.70, .640)], KNIT, 4, folds=3, fringe=.05, deep=.013)
    s.emit()
    # his own things on it: a stuffed rabbit
    s = Shape("Stuffed_Rabbit"); C = (.46, .41, .34, 1); q = (-1.98, 4.10, .665)
    with s.at(q, yaw=-30): s.lump((0, 0, .055), .085, C, k=.8, noise=.08, n=14, m=9); s.lump((.12, .0, .06), .060, C, k=.95, noise=.05, n=14, m=9); [s.tube([(.14, k * .03, .09), (.20, k * .07, .10), (.29, k * .10, .035)], [.016, .024, .012], C, 7) for k in (-1, 1)]; [s.tube([(-.05, k * .05, .04), (-.15, k * .08, .03), (-.19, k * .09, .035)], [.030, .026, .022], C, 7) for k in (-1, 1)]; [s.tube([(.04, k * .06, .06), (.07, k * .13, .02)], [.022, .018], C, 7) for k in (-1, 1)]; [s.lump((.168, k * .024, .080), .006, BLACK, noise=0, n=6, m=4) for k in (-1, 1)]
    s.emit()


def west_wall():
    I.make_real_bookcase("Bookcase", -X, 6.42, '+X', w=.92, h=1.92, d=.32, shelves=5, col=(.24, .15, .09, 1), seed=8, fill=('books', 'books', 'mixed', 'books', 'books'))
    s = Shape("Bookcase_Plant"); z = P.pot(s, -X + .18, 6.48, 1.925, .13, .17, (.24, .20, .17, 1)); P.pothos(s, -X + .18, 6.48, z, .13, 3, 9, 1.45, -.5, 2.7, (.20, .31, .13, 1), 28, .105); s.emit()
    s = Shape("Prints_Over_The_Bed")
    with on_wall(s, 'W', -X):
        for i, (u, z, w, h) in enumerate(((3.62, 1.72, .30, .42), (4.18, 1.86, .24, .34), (4.62, 1.36, .15, .19), (4.86, 1.40, .15, .19), (5.42, 1.80, .26, .36), (3.98, 1.34, .15, .19), (5.12, 1.33, .13, .17))): curling(s, u, z, w, h, (2, 5, 9, 12, 17, 21, 26)[i], i, tilt=(-1.5, 1, 2, -2, .6, -1, 3)[i], pin=(.30, .30, .30, 1))
    s.emit()
    s = Shape("Bed_Shelf"); s.box((-X + .17, 5.72, .60), (.30, .28, .025), DK, ch=.004); [s.box((-X + .17 + a, 5.72 + b, .30), (.03, .03, .60), DK, ch=.003) for a in (-.12, .12) for b in (-.11, .11)]; s.emit()
    s = Shape("Bed_Shelf_Things"); lamp(s, -X + .15, 5.72, .613, .36, (.30, .29, .27, 1), (.60, .56, .46, 1), .10, 'jug', lit=False); mug(s, -X + .27, 5.66, .613, (.20, .26, .30, 1), yaw=60); s.emit()


def by_the_window():
    s = Shape("Sill_Plant"); z = P.pot(s, WX - 1.02, D - .06, W0 + .001, .105, .16, (.16, .16, .16, 1), kind='straight'); P.broad(s, WX - 1.02, D - .06, z, .32, 20, 3, (.22, .36, .13, 1), .16, .20); P.pothos(s, WX - 1.02, D - .06, z, .09, 5, 3, .35, -1.57, 1.4, (.22, .36, .13, 1), 0, .08); s.emit()
    s = Shape("Sill_Things"); mug(s, WX - .72, D - .07, W0 + .001, (.40, .41, .41, 1), yaw=200); [s.box((WX - .42 + .006 * i, D - .06, W0 + .014 + .024 * i), (.25 - .015 * i, .16, .023), ((.14, .16, .18, 1), (.30, .26, .20, 1), (.20, .12, .11, 1))[i], yaw=4 - 5 * i, ch=.002) for i in range(3)]
    s.box((WX + 1.12, D - .06, W0 + .045), (.07, .035, .09), (.44, .20, .14, 1), yaw=20, ch=.004); s.lathe([(0, 0), (.030, .0), (.034, .006), (.034, .012), (0, .012)], (.42, .42, .20, 1), 14, c=(WX + .98, D - .07, W0 + .001)); s.emit()
    # the small high table; his jacket, or hers
    s = Shape("Window_Table"); x, y, T_ = 1.98, 6.42, .94; s.box((x, y, T_ - .018), (.92, .60, .036), (.24, .145, .085, 1), ch=.006); [s.box((x + a, y + b, T_ / 2 - .02), (.028, .028, T_ - .04), BLACK, ch=.003) for a in (-.42, .42) for b in (-.26, .26)]; [s.box((x, y + b, .16), (.84, .022, .022), BLACK, ch=0) for b in (-.26, .26)]; [s.box((x + a, y, .16), (.022, .52, .022), BLACK, ch=0) for a in (-.42, .42)]; s.emit()
    s = Shape("Table_Things"); mug(s, x - .24, y + .02, T_, (.56, .54, .49, 1), yaw=190); s.lathe([(0, 0), (.036, 0), (.038, .10), (.034, .10), (.033, .01), (0, .01)], (.13, .13, .135, 1), 16, c=(x + .02, y + .10, T_)); [s.rod((x + .02, y + .10, T_ + .012), (x + .02 + .030 * math.cos(i * 1.1), y + .10 + .030 * math.sin(i * 1.1), T_ + .17), .0036, ((.52, .36, .12, 1), (.36, .12, .10, 1), (.16, .22, .30, 1))[i % 3], 6) for i in range(7)]
    for i, c in enumerate(((.18, .12, .10, 1), (.34, .31, .24, 1), (.13, .17, .20, 1), (.30, .16, .10, 1))): s.box((x + .27 - .008 * i, y + .04, T_ + .015 + .028 * i), (.22 - .012 * i, .16, .026), c, yaw=3 - 6 * (i % 2), ch=.002); s.box((x + .268 - .008 * i, y + .036, T_ + .015 + .028 * i), (.216 - .012 * i, .158, .018), (.60, .56, .47, 1), yaw=3 - 6 * (i % 2), ch=0)
    s.emit(); I.make_real_chair("Table_Chair", 1.52, 5.86, math.radians(28), col=(.16, .10, .07, 1), seat_col=(.15, .145, .14, 1), w=.44, seat_h=.52, back_h=1.04, seed=4); I.make_cloth_over("Jacket_On_Chair", 1.52 - .20 * math.sin(math.radians(28)) * -1 - .19, 5.86 - .19, 1.045, 'X', kind='hoodie', bar=.045, w=.44, front=.56, back=.40, face='-Y', col=(.13, .14, .145, 1), seed=3)
    I.make_framed("Window_Print", (X, 6.55, 1.72), '-X', .46, .66, bar=.018, deep=.02, mat=.0, picture='landscape', col=BLACK, seed=12)


def the_screen_side():
    s = Shape("Screen_Shelf"); C = (.25, .15, .085, 1); x, ya, yb, h = X - .22, 4.18, 5.42, .78
    for y in (ya, (ya + yb) / 2, yb): s.box((x, y, h / 2), (.40, .03, h), C, ch=.004)
    for z in (.04, .40, h): s.box((x, (ya + yb) / 2, z), (.42, yb - ya + .03, .03), shade(C, 1.1), ch=.004)
    s.box((X - .02, (ya + yb) / 2, h / 2), (.012, yb - ya, h), shade(C, .6), ch=0); s.emit()
    s = Shape("Records_And_Books"); g = random.Random(6); y = ya + .035
    while y < ya + .56: w = g.uniform(.004, .009); s.box((x - .02, y + w / 2, .055 + .155), (.31, w, .31), shade(SPINE[g.randrange(10)], .62), ch=0); y += w + .0012
    s.box((x - .02, ya + .90, .055 + .15), (.30, .40, .30), (.12, .12, .125, 1), ch=.01); s.lathe([(0, -.006), (.09, -.004), (.10, 0)], (.20, .20, .20, 1), 20, 'x', (x - .175, ya + .90, .20)); s.lathe([(0, -.006), (.03, -.004), (.034, 0)], (.20, .20, .20, 1), 14, 'x', (x - .175, ya + .90, .315))
    for k, y0 in ((0, ya + .30), (1, ya + .86)):
        for i in range(4 - k): s.box((x - .03, y0 + .01 * i, .430 + .032 * i), (.17, .24 - .02 * i, .030), shade(SPINE[(i * 3 + k) % 10], .6), yaw=5 * (i % 2) - 3, ch=.002)
    s.lathe([(0, 0), (.036, 0), (.036, .11), (.012, .13), (.012, .16), (0, .16)], (.30, .15, .07, 1), 14, c=(x - .06, ya + 1.12, .416)); s.emit()
    s = Shape("Television")
    with s.at((x - .02, 4.72, .797), yaw=-80):
        s.box((0, .02, .008), (.30, .18, .016), BLACK, ch=.004); s.box((0, .03, .05), (.10, .03, .08), BLACK, ch=.004); s.box((0, .02, .37), (1.00, .035, .60), BLACK, ch=.008); s.box((0, .045, .34), (.60, .03, .30), (.09, .09, .095, 1), ch=.01)
        nx, nz = 46, 26; w, h_ = .955, .545                                                  # what is on: a tower in the rain
        for i in range(nx):
            for j in range(nz):
                u, v = (i + .5) / nx - .5, (j + .5) / nz; q = noise(u * 7, v * 5, 4); c = (.13 + .20 * q + .12 * v, .20 + .22 * q + .14 * v, .30 + .24 * q + .16 * v)
                for a, wd, t in ((-.12, .060, .88), (.10, .045, .72), (.24, .07, .52), (-.30, .08, .46), (-.42, .06, .60), (.40, .08, .40)):
                    if abs(u - a) < wd * (1 if v < t * .7 else .6 if v < t * .88 else .18) and v < t: c = (.05 + .05 * q, .08 + .06 * q, .12 + .08 * q)
                x0, x1, z0, z1 = w * (i / nx - .5), w * ((i + 1) / nx - .5), .10 + h_ * j / nz, .10 + h_ * (j + 1) / nz; s.add([(x0, .0008, z0), (x1, .0008, z0), (x1, .0008, z1), (x0, .0008, z1)], [[0, 1, 2, 3]], c + (1,), closed=False)
    s.emit(); s = Shape("Television_Cord"); cable(s, [(x + .10, 4.72, .85), (X - .03, 4.80, .60), (X - .03, 5.46, .30), (X - .02, 5.62, .28)], .005); s.box((X - .008, 5.64, .28), (.016, .08, .12), TRIM, ch=.003); s.emit()
    s = Shape("Shelf_Plant"); z = P.pot(s, x, 5.30, .797, .085, .13, (.18, .19, .19, 1), kind='round'); P.pothos(s, x, 5.30, z, .09, 6, 7, .74, 1.9, 2.0, (.20, .32, .12, 1), 20, .085); s.emit()
    # the little fridge, then the counter; one warm lamp under the cupboards
    s = Shape("Small_Fridge"); F = (.13, .135, .145, 1); y = 3.66
    s.box((X - .30, y, .45), (.56, .56, .84), shade(F, .8), ch=.012); s.box((X - .60, y, .46), (.05, .55, .80), F, ch=.014); s.box((X - .628, y - .23, .60), (.022, .028, .34), STEEL_, ch=.006); s.box((X - .626, y + .16, .80), (.006, .06, .022), STEEL_, ch=0); [s.lathe([(0, 0), (.02, 0), (.02, .03), (0, .03)], BLACK, 8, c=(X - .30 + a, y + b, 0)) for a in (-.24, .24) for b in (-.22, .22)]
    for i, (a, z, c) in enumerate(((.10, .55, (.56, .16, .12, 1)), (-.02, .66, (.20, .34, .52, 1)), (.17, .69, (.60, .50, .18, 1)))): s.box((X - .629, y + a, z), (.010, .035, .045), c, roll=14 * i - 10, ch=.003)
    s.box((X - .629, y + .02, .44), (.004, .20, .15), (.62, .58, .50, 1), roll=4, ch=0); s.emit()
    s = Shape("Counter")
    with s.at((X, 2.12, 0), yaw=-90): kitchen(s, 2.44, (.46, .44, .39, 1), (.21, .215, .22, 1), ('drawer', 'stove', 'sink', 'door'), uppers=True, seed=6, tile=(.40, .40, .38, 1), up=(1.48, 2.20))
    s.box((X - .31, 3.66, .905), (.64, .64, .04), (.21, .215, .22, 1), ch=.006); s.box((X - .20, 2.95, 1.455), (.10, .50, .03), (.96, .76, .42, 1), ch=.004); s.emit()
    s = Shape("Counter_Things"); z = .926; mug(s, X - .44, 3.52, z, BLACK, yaw=150); s.lathe([(0, 0), (.05, 0), (.05, .17), (.046, .17), (.045, .02), (0, .02)], (.16, .10, .07, 1), 20, c=(X - .22, 3.52, z)); [s.lathe([(.049, a), (.053, a), (.053, a + .012), (.049, a + .012)], STEEL_, 20, c=(X - .22, 3.52, z), loop=True) for a in (.01, .15)]; s.lathe([(0, .17), (.053, .17), (.050, .195), (.01, .205), (.006, .26), (.013, .262), (.013, .28), (0, .285)], STEEL_, 20, c=(X - .22, 3.52, z)); s.tube([(X - .22, 3.465, z + .16), (X - .22, 3.41, z + .15), (X - .22, 3.41, z + .05), (X - .22, 3.465, z + .03)], .008, BLACK, 7)
    s.box((X - .18, 3.82, z + .15), (.07, .20, .30), (.62, .44, .16, 1), yaw=8, ch=.003); s.lathe([(0, 0), (.05, 0), (.075, .05), (.072, .05), (.047, .006), (0, .006)], (.50, .56, .58, 1), 20, c=(X - .42, 3.80, z)); s.emit()
    s = Shape("Dish_Towel"); x = X - .655
    with s.at((x, 2.95, .845), yaw=-90): s.rod((-.20, -.0, 0), (.20, 0, 0), .008, STEEL_, 7); [s.rod((k * .20, 0, 0), (k * .20, .05, 0), .008, STEEL_, 7) for k in (-1, 1)]; drape(s, -.13, .13, [(-.022, -.42), (-.018, -.15), (-.014, .004), (0, .016), (.014, .004), (.016, -.10), (.018, -.24)], (.52, .47, .41, 1), seed=3, th=.007, folds=3, deep=.008)
    s.emit(); s = Shape("Counter_Mat")
    with s.at((1.90, 2.55, .002), yaw=90): T.woven(s, 1.2, .62, ((.14, .125, .11, 1), (.19, .165, .14, 1), (.10, .095, .09, 1)), 3, fringe=0)
    s.emit()


def ring(s, x, y, z, yaw, tip, g, r=.0125):
    with s.at((x, y, z), yaw=yaw, pitch=tip): s.lathe([(r, -.005), (r + .003, 0), (r, .005), (r * .42, .004), (r * .36, 0), (r * .42, -.004)], shade((.60, .36, .12, 1), g.uniform(.72, 1.2)), 9, loop=True)


def on_the_carpet():
    # the bag, split along its side, the cereal it has let go and the pieces kicked far down the way
    g = random.Random(7); s = Shape("Cereal_Bag"); c = (1.98, 4.52, 0); BAG = (.50, .50, .47, 1)
    with s.at(c, yaw=200):
        R = []
        for i, (u, w, h) in enumerate(((-.27, .02, .012), (-.22, .13, .09), (-.10, .165, .145), (.04, .165, .15), (.14, .15, .12), (.20, .165, .13))):
            R.append([(u + .012 * math.sin(k * 2.7 + i), w * math.cos(6.2832 * k / 22) * (1 + .06 * math.sin(k * 3.1 + i * 2)), max(.004, .004 + h * (.5 + .5 * math.sin(6.2832 * k / 22)) * (1 + .07 * math.sin(k * 4.3 + i)))) for k in range(22)])
        s.loft(R + [[(p[0] - .012, p[1] * .93, max(.012, p[2] * .93)) for p in R[-1]], [(p[0] - .02, p[1] * .86, max(.012, p[2] * .86)) for p in R[-2]]], BAG); s.lump((.10, 0, .05), .125, (.52, .32, .11, 1), k=.62, noise=.10, seed=3, n=16, m=8, rough=.04)
    s.emit(); s = Shape("Cereal")
    def put(x, y, z=0.): ring(s, x, y, z + .008, g.uniform(0, 360), g.uniform(-28, 28), g)
    ca, sa = math.cos(math.radians(200)), math.sin(math.radians(200))
    for i in range(95): a, q = g.uniform(-.95, .95), g.uniform(.02, 1.) ** .8 * .12; u, v = .16 + q * math.cos(a), q * 1.05 * math.sin(a) * 1.2; put(c[0] + ca * u - sa * v, c[1] + sa * u + ca * v, .07 * (1 - q / .13) + .0)
    for i in range(330):
        q = abs(g.gauss(0, .20)) + .02; a = g.uniform(-1.05, 1.05); u, v = .20 + q * math.cos(a), q * 1.25 * math.sin(a); x, y = c[0] + ca * u - sa * v, c[1] + sa * u + ca * v
        if x < 2.45: put(x, y, .010 * max(0, 1 - q / .1))
    for i in range(70):
        x, y = c[0] - abs(g.gauss(0, .95)) - .3, c[1] - abs(g.gauss(0, 1.15)) + .3
        if -.5 < x and .4 < y: put(x, y)
    s.emit()
    s = Shape("Crayons"); K = ((.50, .11, .08, 1), (.12, .22, .44, 1), (.16, .34, .16, 1), (.58, .42, .09, 1), (.28, .14, .34, 1), (.34, .18, .09, 1), (.58, .26, .08, 1), (.10, .10, .11, 1))
    for i, (x, y, a) in enumerate(((1.10, 3.70, 58), (1.36, 3.62, -24), (1.52, 3.78, -18), (1.24, 3.36, 30), (.86, 3.44, 80), (1.72, 3.50, 12), (1.62, 3.12, -50), (.52, 2.70, 15))):
        with s.at((x, y, .009), yaw=a): s.lathe([(0, -.045), (.0065, -.045), (.0065, -.034), (.0072, -.034), (.0072, .030), (.0062, .030), (.0062, .036), (.002, .047), (0, .047)], [K[i], K[i], shade(K[i], .7), shade(K[i], .75), shade(K[i], .7), K[i], K[i], K[i], K[i]], 9, 'x')
    s.emit()
    for i, (x, y, a) in enumerate(((2.02, 3.86, 74), (1.92, 3.55, 82), (1.98, 3.20, 98))):     # a tree, a house with three in it, the rain
        s = Shape(f"Drawing_{i}"); L = lambda p, c, w=.0045: [s.bar((*u, .0065), (*v, .0065), w, .0018, c) for u, v in zip(p, p[1:])]
        with s.at((x, y, .002 + .003 * i), yaw=a):
            s.box((0, 0, .003), (.30, .22, .003), (.62, .60, .54, 1), ch=0)
            if i == 0:
                L([(-.01, -.09), (-.005, -.02), (-.012, .02)], K[5], .009)
                for k in range(26): b = k * 2.4; q = .055 * math.sqrt(k / 26); L([(-.01 + q * math.cos(b), .04 + q * .8 * math.sin(b)), (-.01 + (q + .022) * math.cos(b + .5), .04 + (q + .02) * .8 * math.sin(b + .5))], (K[2], K[6], K[1], K[3])[k % 4])
                L([(-.14, -.09), (-.05, -.093), (.05, -.088), (.14, -.092)], K[2])
            elif i == 1:
                L([(-.08, -.08), (-.08, .02), (.04, .02), (.04, -.08), (-.08, -.08)], K[0]); L([(-.095, .02), (-.02, .085), (.055, .02)], K[4])
                for k, (u, h) in enumerate(((-.055, .07), (-.02, .065), (.012, .035))): L([(u, -.075), (u, -.075 + h * .6)], K[7]); L([(u + .008 * math.cos(j * .9), -.075 + h * .6 + .010 + .010 * math.sin(j * .9)) for j in range(8)], K[(k * 3 + 1) % 8], .003)
                L([(.10 + .02 * math.cos(j * .8), .07 + .02 * math.sin(j * .8)) for j in range(9)], K[3], .006)
            else:
                for k in range(34): u, v = -.13 + .0079 * k, .085 - .17 * ((k * 7 % 11) / 11); L([(u, v), (u - .003, v - .03)], K[1])
                L([(-.03 + .025 * math.cos(j * .8), -.03 + .025 * math.sin(j * .8)) for j in range(9)], K[6], .005); L([(-.04, -.03), (-.038, -.026)], K[7]); L([(-.022, -.03), (-.020, -.026)], K[7])
        s.emit()
    s = Shape("Little_Mirror"); q = (1.40, 2.88, 0); M = (.10, .10, .105, 1)                     # open, its hinge toward us
    with s.at(q, yaw=-20):
        s.lathe([(0, 0), (.040, 0), (.042, .004), (.042, .009), (.036, .010), (0, .010)], M, 26); s.lathe([(0, .0101), (.034, .0101), (.034, .0112), (0, .0112)], (.44, .47, .49, 1), 26)
        with s.at((.043, 0, .008), pitch=-118): s.lathe([(0, -.004), (.040, -.004), (.042, 0), (.042, .004), (.036, .005), (0, .005)], M, 26, c=(-.043, 0, 0)); s.lathe([(0, -.0052), (.035, -.0052), (.035, -.0040), (0, -.0040)], (.56, .59, .61, 1), 26, c=(-.043, 0, 0))
        s.rod((.043, -.014, .008), (.043, .014, .008), .004, STEEL_, 6)
    s.emit(); s = Shape("Mothers_Purse"); B = (.21, .115, .08, 1)
    with s.at((.62, 2.02, 0), yaw=24):
        s.loft([[(a * w * (1 + .03 * math.sin(k * 2 + z * 30)), b * d + sh, z) for k, (a, b) in enumerate((math.cos(6.2832 * i / 20), math.sin(6.2832 * i / 20)) for i in range(20))] for w, d, z, sh in ((.13, .055, .003, 0), (.155, .075, .02, 0), (.16, .075, .10, .008), (.14, .052, .17, .02), (.115, .026, .205, .032), (.105, .016, .205, .032), (.12, .035, .15, .022))], B); s.tube([(-.11, .03, .20), (-.15, .0, .16), (-.24, -.08, .02), (-.16, -.20, .012), (.04, -.22, .012), (.16, -.13, .012), (.17, -.02, .05), (.115, .03, .195)], .007, shade(B, .8), 6); s.box((0, -.062, .115), (.03, .012, .03), (.50, .42, .22, 1), ch=.003)
    s.tube([(.86, 1.86, .006), (.90, 1.90, .007), (.98, 1.885, .006)], .005, (.40, .10, .09, 1), 7); s.box((.98, 2.12, .006), (.055, .087, .010), (.30, .34, .36, 1), yaw=33, ch=.002); s.emit()
    s = Shape("Wooden_Blocks"); K2 = ((.44, .15, .09, 1), (.16, .26, .36, 1), (.50, .38, .14, 1), (.22, .32, .18, 1), (.44, .32, .20, 1))
    for i, (x, y, z, a) in enumerate(((-1.62, 2.62, 0, 10), (-1.56, 2.68, 0, 10), (-1.60, 2.65, .05, 22), (-1.35, 2.50, 0, 40), (-1.18, 2.78, 0, 70), (-1.84, 2.42, 0, 5), (-1.44, 2.92, 0, 28))): s.box((x + (.0 if i != 1 else .0), y, z + .026), (.05, .05, .05), K2[i % 5], yaw=a, ch=.004)
    s.emit(); s = Shape("Toy_Truck")
    with s.at((-1.02, 2.30, 0), yaw=205): s.box((.02, 0, .055), (.24, .09, .03), (.40, .12, .08, 1), ch=.004); s.box((.09, 0, .10), (.07, .085, .07), (.40, .12, .08, 1), ch=.012); s.box((.128, 0, .108), (.006, .07, .035), (.14, .17, .20, 1), ch=0); s.box((-.045, 0, .095), (.13, .09, .055), (.50, .38, .14, 1), ch=.006); [s.wheel((a, k * .045, .026), .026, .018, hub=(.5, .5, .5, 1), out=k, n=14) for a in (-.06, .09) for k in (-1, 1)]
    s.emit()


def behind_us():
    # the chair where she sits, lost in it; the laptop left open on the stool, the only other light
    s = Shape("Her_Chair")
    with s.at((-1.05, 1.36, 0), yaw=152): easy(s, (.17, .19, .21, 1), (.19, .115, .07, 1), w=.78, d=.84, seed=4)
    s.emit(); s = Shape("Her_Chair_Shawl")
    with s.at((-1.05, 1.36, 0), yaw=152): drape(s, -.31, .12, [(-.04, .45), (.10, .47), (.18, .60), (.29, .80), (.34, .905), (.40, .915), (.45, .84), (.47, .62), (.475, .34)], (.30, .20, .17, 1), seed=6, folds=3, fringe=.04)
    s.emit(); s = Shape("Stool"); x, y = -1.86, 1.72; s.lathe([(0, .44), (.17, .44), (.18, .45), (.18, .465), (0, .465)], DK, 26, c=(x, y, 0)); [s.tube([(x + .11 * math.cos(a), y + .11 * math.sin(a), .44), (x + .165 * math.cos(a), y + .165 * math.sin(a), 0)], [.016, .012], DK, 8) for a in (.5, 2.07, 3.64, 5.21)]; s.emit()
    s = Shape("Laptop")
    with s.at((x, y, .466), yaw=196): laptop(s, .32, .22, 112, (.26, .27, .28, 1), page=lambda p: [p(-.5, .5, 0, 1, (.34, .44, .56, 1)), p(-.46, .10, .30, .92, (.22, .30, .40, 1), .0016), p(-.46, .10, .12, .24, (.48, .56, .64, 1), .0016)] + [p(.14, .46, .80 - .16 * i, .90 - .16 * i, (.50, .57, .64, 1), .0016) for i in range(5)])
    s.emit(); s = Shape("Laptop_Cord"); cable(s, [(x - .10, y + .10, .474), (x - .24, y + .10, .40), (x - .42, y - .1, .02), (-X + .12, 1.2, .008), (-X + .02, 1.05, .26)]); s.box((-X + .008, 1.04, .28), (.016, .08, .12), TRIM, ch=.003); s.emit()
    I.make_basket("Laundry", -2.62, 2.62, r=.22, h=.46, clothes=True, col=(.42, .34, .24, 1), seed=5); I.make_clothes_heap("Clothes", -2.40, .62, r=.34, h=.20, seed=6)
    I.make_coat_hooks("Coats", (.86, 0, 1.70), '+Y', w=.66, hooks=4, col=DK, hang=(('coat', 0, 4), ('hoodie', 1, 0), ('bag', 3, 5)), seed=6); I.make_shoes("Boots", .82, .24, math.radians(92), kind='sneaker', col=(.16, .15, .14, 1), seed=2); I.make_shoes("Small_Shoes", 1.24, .22, math.radians(75), kind='sneaker', col=(.34, .14, .10, 1), seed=5, tossed=True)
    s = Shape("His_Drawings"); K = ((.44, .10, .08, 1), (.12, .20, .40, 1), (.16, .32, .15, 1), (.54, .38, .09, 1), (.26, .13, .32, 1))
    with on_wall(s, 'W', -X):
        for i, (u, z, w, h, t) in enumerate(((1.10, 1.30, .28, .21, 2), (1.48, 1.36, .21, .28, -3), (1.86, 1.26, .28, .21, 1), (1.30, 1.02, .28, .21, -2), (1.70, .98, .21, .28, 4))):
            with s.at((u, 0, z), pitch=t):
                s.box((0, -.003, 0), (w, .004, h), (.60, .58, .52, 1), ch=0); g = random.Random(i); L = lambda p, c, wd=.005: [s.bar((a[0], -.0062, a[1]), (b[0], -.0062, b[1]), wd, .0018, c, up=(0, 1, 0)) for a, b in zip(p, p[1:])]
                if i == 0: L([(.06 * math.cos(k * .5) * (1 - k / 60), .06 * math.sin(k * .5) * (1 - k / 60)) for k in range(50)], K[0])
                elif i == 1: L([(-.05, -.10), (-.05, .02), (.05, .02), (.05, -.10)], K[1]); L([(-.07, .02), (0, .10), (.07, .02)], K[0])
                elif i == 2: [L([(-.12 + .03 * k, -.08), (-.115 + .03 * k, .02 + .05 * math.sin(k))], K[2], .008) for k in range(9)]; L([(.08 + .02 * math.cos(j * .8), .06 + .02 * math.sin(j * .8)) for j in range(9)], K[3], .007)
                elif i == 3: [L([(-.12, -.07 + .03 * k), (-.04, -.055 + .03 * k), (.04, -.075 + .03 * k), (.12, -.06 + .03 * k)], K[k % 5]) for k in range(5)]
                else: L([(.035 * math.cos(j * .7), .05 + .035 * math.sin(j * .7)) for j in range(10)], K[4]); L([(0, .015), (0, -.06), (-.04, -.11)], K[4]); L([(0, -.06), (.04, -.11)], K[4]); L([(-.06, -.01), (.06, -.01)], K[4])
                s.lathe([(0, -.012), (.006, -.010), (.007, -.004)], (.40, .12, .10, 1), 8, 'y', (0, 0, h / 2 - .015))
    s.emit()


def the_wet_city():
    BR = ((.27, .16, .125, 1), (.30, .29, .29, 1), (.24, .15, .12, 1), (.33, .30, .27, 1)); city("City", -62, 62, D + 24, street=-17, seed=8, col=BR, lit=.07, near=(10, 14.5), rows=4, glow=(.62, .48, .26, 1), wide=14.)
    s = Shape("One_Tall_Tower"); C = (.32, .33, .36, 1); block(s, -14, 118, 16, 15, -15, 58, C, seed=4, near=False, lit=.05, glow=(.5, .42, .28, 1)); s.box((-14, 126, 46), (9, 9, 7), shade(C, .95), ch=0); s.box((-14, 126, 51), (4, 4, 4), shade(C, .9), ch=0); s.emit()


def main():
    clear_scene(); the_room(); the_bed(); west_wall(); by_the_window(); the_screen_side(); on_the_carpet(); behind_us(); the_wet_city(); out("studio_of_the_child", gamma=.60)


if __name__ == "__main__": main()
