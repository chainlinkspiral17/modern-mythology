"""Clinton's porch on a suburban street — vol 5 prologue, draft 2 (2026-12-25).

A plain staging set, painted over from many angles. Built from
vol5_prelude_arcana_ep07_backyard_dogs.json:
  6  "CLINTON, a precise and well-groomed suburban idler, takes a beer from the
      cooler and sits down on his porch. BREAKER … takes a seat next to Clinton."
  7  "this fine afternoon"        15 "a late afternoon picnic"
  13 "Neighbors had a row of it but they’re all done now."
  27 "a fine enough afternoon"    51 "They clink cans."
and the scene's own shot names: cooler, neighbors, street, chairs.
Laid out after the painting the scene shows (vol5_prelude_ep07_backyard_dogs.jpg):
the house on the left, two cushioned chairs with the cooler between them, a white
rail, steps down to a clipped lawn, the quiet street, the neighbours' white tent.
Draft 2: iron chairs with stuffed cushions, a cooler full of ice and cans, siding laid board by board; the street, its kerbs,
walks and drives are poured in one piece (deep_suburb.py): every drive runs in concrete from its garage door to the road.
Porch x -4.8..4.8, y 0..3.0, deck at z 0.70; the house stands north of it, the street's middle line at y -20.9.
The airport hotel at the end of the same scene is a place of its own (build_airport_hotel.py).
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade
from _props import deep_in as I, deep_kitchen as K, deep_out as O
from _props.deep_den import *
from _props.deep_desert import polar_ground, noise, fbm, smooth
from _props.deep_suburb import *
from _props.deep_car import make_deep_car

SIDE, WHITE, DECK, SHUT, RED = (.72, .67, .56, 1), (.82, .80, .74, 1), (.54, .45, .35, 1), (.11, .15, .14, 1), (.40, .13, .10, 1)
P0, P1, D, Z = -4.8, 4.8, 3.0, .70
HX, HB, HH = 7.4, 11.0, 3.0
SX0, SX1 = 1.45, 3.25
WINS = [(-3.0, 1.5, .62, 2.35), (3.3, 1.5, .62, 2.35)]
DOOR = (.45, 1.0, 0, 2.15)


def the_house():
    s = Shape("House_Siding")
    H = [(c - w / 2, c + w / 2, a, b) for c, w, a, b in WINS] + [(DOOR[0] - .5, DOOR[0] + .5, -.1, 2.15)]
    with s.at((0, D, Z)):
        holed(s, -HX, HX, -.75, HH, .2, shade(SIDE, .8), [[(p, max(a, -.10)), (q, max(a, -.10)), (q, b), (p, b)] for p, q, a, b in H])
        K_ = [(p - .12, q + .12, a - .12, b + .14) for p, q, a, b in H]
        lap(s, -HX, HX, .02, HH, SIDE, K_, seed=2); lap(s, -HX, P0 - .06, -.70, .02, SIDE, (), seed=3); lap(s, P1 + .06, HX, -.70, .02, SIDE, (), seed=4)
    for k in (-1, 1):
        with s.at((k * HX, 0, Z), yaw=90 * k):
            a, b = sorted((k * (D + .0), k * HB)); s.box(((a + b) / 2, .1, HH / 2 - .35), (b - a, .2, HH + .7), shade(SIDE, .8), ch=0); hole = [(k * 7.0 - .75, k * 7.0 + .75, .70, 2.45)]; lap(s, a, b, -.70, HH, SIDE, hole, step=.15, seed=5 + k)
        s.box((k * (HX + .02), D - .02, Z + HH / 2 - .35), (.13, .13, HH + .7), WHITE, ch=.006); s.box((k * (HX + .02), HB, Z + HH / 2 - .35), (.13, .13, HH + .7), WHITE, ch=.006)
    s.box((0, HB - .1, Z + HH / 2 - .35), (2 * HX, .2, HH + .7), SIDE, ch=0); s.box((0, (D + HB) / 2, .0), (2 * HX + .1, HB - D - .1, .34), (.42, .40, .37, 1), ch=.01); s.emit()
    for i, (c, w, a, b) in enumerate(WINS): I.make_deep_window(f"House_Win_{i}", c, D + .1, '-Y', w=w, h=b - a, z_mid=Z + (a + b) / 2, units=2, col=WHITE, raised=.0, glass=True)
    for k in (-1, 1): I.make_deep_window(f"House_Win_{'EW'[k < 0]}", k * (HX - .1), 7.0, '+X' if k > 0 else '-X', w=1.5, h=1.75, z_mid=Z + 1.575, units=2, col=WHITE, glass=False); s = Shape(f"House_Pane_{'EW'[k < 0]}"); s.box((k * (HX - .16), 7.0, Z + 1.575), (.02, 1.5, 1.75), (.30, .33, .35, 1), ch=0); s.emit()
    s = Shape("Shutters")
    with s.at((0, D - .02, Z)):
        for c, w, a, b in WINS:
            for k in (-1, 1): shutter(s, c + k * (w / 2 + .34), a - .06, b + .06, .40, SHUT)
    s.emit()
    I.make_real_door("Front_Door", DOOR[0], D + .1, axis='X', hinge=-1, swing=1, w=1.0, h=2.15, wall_t=.2, z0=Z, col=RED, trim=WHITE)
    s = Shape("Porch_Lamps")
    for u in (DOOR[0] - .82, DOOR[0] + .82):
        with s.at((u, D - .02, Z + 1.72)):
            s.box((0, -.012, .10), (.10, .025, .22), (.10, .09, .08, 1), ch=.006); s.tube([(0, -.02, .17), (0, -.10, .22), (0, -.13, .20)], .010, (.10, .09, .08, 1), 6)
            s.lathe([(.05, 0), (.055, .01), (.055, .02), (.050, .02), (.058, .17), (.08, .175), (.03, .235), (0, .25)], [(.10, .09, .08, 1), (.10, .09, .08, 1), (.10, .09, .08, 1), (.80, .66, .40, 1), (.10, .09, .08, 1), (.10, .09, .08, 1), (.10, .09, .08, 1)], 8, c=(0, -.13, -.06)); s.lathe([(0, 0), (.05, 0)], (.10, .09, .08, 1), 8, c=(0, -.13, -.06))
    s.emit()
    # what the windows show: a tidy front room, its curtains tied back
    s = Shape("Room_Inside"); W = (.52, .47, .38, 1)
    s.box((0, 6.5, Z + 1.5), (14.4, .1, 3.1), W, ch=0); s.box((0, 4.85, Z - .03), (14.4, 3.3, .06), (.34, .23, .15, 1), ch=0); s.box((0, 4.85, Z + 2.98), (14.4, 3.3, .06), (.62, .58, .50, 1), ch=0)
    for x in (-7.15, -1.3, 1.5, 7.15): s.box((x, 4.85, Z + 1.5), (.1, 3.3, 3.0), shade(W, .92), ch=0)
    s.box((-3.6, 6.42, Z + 1.0), (.9, .05, 2.0), (.38, .27, .18, 1), ch=.004); s.emit()
    s, c = Shape("Room_Sofa"), Shape("Room_Lamp")
    with s.at((-3.1, 5.9, Z)): sofa(s, 1.9, .85, 2, (.36, .36, .30, 1), seed=3)
    with s.at((3.6, 6.0, Z)): low_table(s, 1.3, .40, .74, WOOD_DK, shelf=False)
    lamp(c, 3.95, 6.0, Z + .745, .60, (.44, .30, .18, 1), (.80, .68, .44, 1), .17, 'urn'); s.emit(); c.emit()
    I.make_framed("Room_Picture_A", (3.3, 6.44, Z + 1.65), '-Y', .8, .6, picture='abstract', seed=3); I.make_framed("Room_Picture_B", (-2.3, 6.44, Z + 1.65), '-Y', .5, .65, picture='leaves', seed=6)
    for i, (c_, w, a, b) in enumerate(WINS): I.make_curtain_pair(f"Room_Curtain_{i}", c_, D + .2, '+Y', w=w + .1, z_top=Z + 2.5, z_bot=Z + .25, off=.10, pane=.42, col=(.66, .62, .52, 1), rod_col=(.40, .32, .22, 1), folds=5)
    the_roof()


def the_roof():
    s = Shape("Roof"); g = random.Random(4); R = (.24, .22, .21, 1)
    A, T, B, e = (-.72, Z + 3.07), (5.8, Z + 6.05), (HB + .55, Z + 3.07), .5
    for p, q, sg in ((A, T, 1), (B, T, -1)):
        n = 30; L = math.dist(p, q); ny, nz = -(q[1] - p[1]) / L * sg, (q[0] - p[0]) / L * sg
        s.prism([p, q, (q[0], q[1] - .16), (p[0], p[1] - .02)][::sg], 2 * HX + 2 * e, shade(R, .8), 'x')
        for i in range(n):
            a, b = [tuple(p[k] + (q[k] - p[k]) * t for k in (0, 1)) for t in (i / n, (i + 1.12) / n)]
            for j in range(4):
                x0 = -HX - e + (2 * HX + 2 * e) * j / 4; w = (2 * HX + 2 * e) / 4
                s.prism([a, b, (b[0] + ny * .006, b[1] + nz * .006), (a[0] + ny * .030, a[1] + nz * .030)][::sg], w, shade(R, g.uniform(.84, 1.14)), 'x', (x0 + w / 2, 0, 0))
    s.box((0, T[0], T[1] + .02), (2 * HX + 2 * e, .30, .07), shade(R, .9), ch=.02)
    for k in (-1, 1):                                       # the gable ends with their boards and barge boards
        x = k * HX
        s.prism([(D, Z + HH), (HB, Z + HH), (HB, Z + 3.1), (T[0], T[1] - .15), (D, Z + 3.1 + (D - A[0]) * (T[1] - A[1]) / (T[0] - A[0]) - .12)], .18, SIDE, 'x', (x - k * .09, 0, 0))
        for i in range(17):
            z = Z + HH + .05 + .17 * i; y0 = max(D, A[0] + (z + .25 - A[1]) * (T[0] - A[0]) / (T[1] - A[1])); y1 = B[0] - (z + .25 - B[1]) * (B[0] - T[0]) / (T[1] - B[1])
            if y1 - y0 > .3: s.box((x + k * .012, (y0 + y1) / 2, z), (.022, y1 - y0, .165), shade(SIDE, g.uniform(.95, 1.05)), ch=0)
        for p, q in ((A, T), (B, T)): s.bar((k * (HX + e - .02), p[0], p[1] - .06), (k * (HX + e - .02), q[0], q[1] - .06), .035, .22, WHITE)
        s.lathe([(0, 0), (.30, 0), (.30, .05), (.24, .05), (.24, .02), (0, .02)] if k > 0 else [(0, 0), (.30, 0), (.30, -.05), (.24, -.05), (.24, -.02), (0, -.02)], WHITE, 24, 'x', (x + k * .02, T[0], Z + 4.7))
    s.box((-5.0, 7.2, Z + 5.6), (.9, .7, 3.6), (.46, .27, .20, 1), ch=.01); s.box((-5.0, 7.2, Z + 7.36), (1.05, .85, .14), (.42, .25, .19, 1), ch=.02); s.lathe([(.14, 0), (.13, .3), (.11, .3), (.11, 0)], (.50, .30, .20, 1), 14, c=(-5.0, 7.2, Z + 7.42), loop=True); s.emit()
    s = Shape("Eaves")
    s.box((0, -.70, Z + 2.98), (2 * HX + 2 * e, .04, .20), WHITE, ch=.004); s.prism([(-.72, Z + 3.05), (-.72, Z + 2.93), (-.80, Z + 2.93), (-.845, Z + 3.0), (-.845, Z + 3.05), (-.825, Z + 3.05), (-.80, Z + 2.96), (-.74, Z + 2.96)], 2 * HX + 2 * e, WHITE, 'x')
    for k in (-1, 1): s.box((k * (P1 + HX + e) / 2, 1.15, Z + 2.90), (HX + e - P1, D + .70, .04), shade(WHITE, .97), ch=0); s.tube([(k * 7.0, -.78, Z + 2.92), (k * 7.0, -.5, Z + 2.72), (k * 7.0, D - .12, Z + 2.55), (k * 7.0, D - .10, Z + 2.3), (k * 7.0, D - .10, -.0), (k * 7.0, D - .4, -.02)], .038, WHITE, 6)
    s.box((0, HB + .25, Z + 2.98), (2 * HX + 2 * e, .6, .14), WHITE, ch=.01); s.emit()


def the_porch():
    s = Shape("Porch_Floor"); g = random.Random(6); n = 74
    for i in range(n): w = (P1 - P0) / n; s.box((P0 + w * (i + .5), D / 2 - .02, Z - .016), (w - .006, D + .06, .032), shade(DECK, g.uniform(.86, 1.12)), ch=.003)
    s.box((0, D / 2, Z - .07), (P1 - P0, D, .07), shade(DECK, .4), ch=0); s.emit()
    s = Shape("Porch_Frame")
    s.box((0, -.03, Z - .16), (P1 - P0 + .08, .04, .25), WHITE, ch=.004)
    for k in (-1, 1): s.box((k * (P1 + .02), D / 2, Z - .16), (.04, D, .25), WHITE, ch=.004)
    for a, b in ((P0, SX0 - .1), (SX1 + .1, P1)):                     # lattice under it, the dark behind
        s.box(((a + b) / 2, .10, .20), (b - a, .02, .50), (.10, .09, .08, 1), ch=0); m = int((b - a) / .17)
        for i in range(m):
            for q in (-1, 1): x = a + (b - a) * (i + .5) / m; s.bar((x - q * .2, .03 + .012 * q, -.04), (x + q * .2, .03 + .012 * q, .42), .035, .010, shade(WHITE, .95), up=(0, 1, 0))
        for z in (-.03, .42): s.box(((a + b) / 2, .02, z), (b - a, .05, .05), WHITE, ch=.003)
    posts = [P0 + .12, -1.70, SX0 - .10, SX1 + .10, P1 - .12]; y = .12
    for x in posts: post(s, x, y, Z, 2.62, WHITE, .16)
    for x in (P0 + .12, P1 - .12): post(s, x, D - .09, Z, 2.62, WHITE, .12, plinth=0)
    s.box((0, y, Z + 2.72), (P1 - P0 + .1, .20, .24), WHITE, ch=.006); s.box((0, y - .01, Z + 2.60), (P1 - P0 + .14, .26, .04), WHITE, ch=.006)
    for k in (-1, 1): s.box((k * (P1 - .12), D / 2, Z + 2.72), (.20, D, .24), WHITE, ch=.006)
    s.emit()
    s = Shape("Porch_Rail"); a = .125
    for p, q in (((posts[0] + a, y), (posts[1] - a, y)), ((posts[1] + a, y), (posts[2] - a, y)), ((posts[3] + a, y), (posts[4] - a, y)), ((posts[0], y + a), (posts[0], D - .15)), ((posts[4], y + a), (posts[4], D - .15))): pickets(s, p, q, Z, .90, WHITE)
    s.emit()
    s = Shape("Porch_Ceiling"); m = 34
    for i in range(m): w = (D + .72) / m; s.box((0, -.70 + w * (i + .5), Z + 2.865), (P1 - P0 + .1, w - .010, .03), shade((.60, .68, .70, 1), g.uniform(.96, 1.04)), ch=.004)
    s.box((0, 1.15, Z + 2.89), (P1 - P0 + .1, D + .70, .02), (.36, .42, .44, 1), ch=0); s.emit()
    s = Shape("Porch_Steps"); r, t = Z / 4, .30
    for i in range(3): z = Z - r * (i + 1); s.box(((SX0 + SX1) / 2, -.06 - t * (i + .5), z - .018), (SX1 - SX0 + .04, t + .03, .036), shade(DECK, (1.0, .92, 1.06)[i]), ch=.005); s.box(((SX0 + SX1) / 2, -.06 - t * i, z + r / 2 - .03), (SX1 - SX0, .022, r - .02), shade(WHITE, .96), ch=0)
    s.box(((SX0 + SX1) / 2, -.06 - 3 * t, r / 2 - .06), (SX1 - SX0, .022, r + .04), shade(WHITE, .96), ch=0)
    for x in (SX0, (SX0 + SX1) / 2, SX1): s.prism([(-.05, -.06), (-.05, Z - .05), (-.05 - 3 * t, r - .06), (-.05 - 3 * t, -.06)], .05, WHITE if x != (SX0 + SX1) / 2 else shade(WHITE, .5), 'x', (x, 0, 0))
    for x in (SX0 + .02, SX1 - .02):
        p, q = (x, -.02, Z + .86), (x, -1.02, r + .74); s.bar(p, q, .085, .05, WHITE); s.bar((x, -.02, Z + .10), (x, -1.02, r + .0), .055, .05, WHITE)
        for i in range(7): k = (i + .6) / 7.2; yy = -.02 - 1.0 * k; s.box((x, yy, Z + .48 - (Z - r + .11) * k), (.032, .032, .76), WHITE, ch=.003)
        s.box((x, -1.06, .52), (.11, .11, 1.12), WHITE, ch=.006); s.box((x, -1.06, 1.10), (.16, .16, .04), WHITE, ch=.010); s.lump((x, -1.06, 1.16), .055, WHITE, n=12, m=8, noise=0)
    s.emit()
    s = Shape("Doormat"); s.box((DOOR[0], D - .42, Z + .012), (.92, .50, .024), (.30, .21, .13, 1), ch=.006); s.box((DOOR[0], D - .42, Z + .0245), (.80, .38, .004), (.36, .26, .16, 1), ch=0); s.emit()


def on_the_porch():
    for nm, x, y, a, sd in (("Chair_Clinton", -3.60, 1.72, 48, 1), ("Chair_Breaker", -1.55, 2.12, -12, 4), ("Chair_East", 4.0, 2.0, -38, 7)):
        s, c = Shape(nm + "_Iron"), Shape(nm + "_Cushions")
        with s.at((x, y, Z), yaw=a):
            with c.at((x, y, Z), yaw=a): lounge(s, c, seed=sd)
        s.emit(); c.emit()
    s, c = Shape("Cooler"), Shape("Cooler_Ice_And_Cans")
    with s.at((-2.62, 2.18, Z), yaw=14):
        with c.at((-2.62, 2.18, Z), yaw=14): beer_cooler(s, c)
    s.emit(); c.emit()
    s = Shape("Cans_About")
    for x, y, z, t in ((-2.98, 1.36, Z, 0), (-2.4, .12, Z + .923, 0), (-2.86, 1.18, Z, 0)):
        with s.at((x, y, z)): can(s, (.62, .63, .64, 1) if y < 1 else (.20, .34, .50, 1))
    with s.at((-3.12, 1.0, Z + .033), yaw=30, pitch=90): can(s, (.62, .63, .64, 1))
    s.emit()
    s = Shape("Side_Table"); q = (-.62, 2.42)
    s.lathe([(0, .50), (.25, .50), (.26, .506), (.26, .518), (0, .518)], (.10, .10, .10, 1), 28, c=(*q, Z)); s.lathe([(.018, .02), (.018, .50)], (.10, .10, .10, 1), 10, c=(*q, Z))
    for i in range(3): a = i * 2.094; s.tube([(q[0], q[1], Z + .16), (q[0] + .14 * math.cos(a), q[1] + .14 * math.sin(a), Z + .10), (q[0] + .19 * math.cos(a), q[1] + .19 * math.sin(a), Z + .012)], .012, (.10, .10, .10, 1), 6)
    open_book(s, q[0], q[1], Z + .518, w=.13, h=.20, yaw=24, col=(.20, .26, .32, 1)); s.emit()
    CL = (.56, .32, .20, 1)
    for nm, x, y, r, h, ph, pr, n in (("Fern", P0 + .52, 2.52, .17, .30, .52, .36, 60), ("Pot_Door", 1.62, 2.62, .15, .28, .50, .26, 46), ("Pot_East", 4.38, .52, .13, .24, .40, .24, 40)):
        K.pot(f"{nm}_Pot", x, y, Z, r, h, CL); K.plant(f"{nm}_Leaves", x, y, Z + h - .03, h=ph, r=pr, n=n, leaf_l=.20 if nm == "Fern" else .13, leaf_w=.05, col=(.18, .30, .12, 1), seed=len(nm), trail=.25 if nm == "Fern" else 0.)
    s = Shape("Hanging_Basket"); x, y, z = -.10, .62, Z + 1.86
    s.lathe([(0, 0), (.08, .01), (.15, .10), (.17, .17), (.155, .17), (.13, .09), (0, .06)], (.36, .24, .14, 1), 20, c=(x, y, z))
    for i in range(3): a = i * 2.094; s.rod((x + .16 * math.cos(a), y + .16 * math.sin(a), z + .17), (x, y, z + .62), .004, (.2, .2, .2, 1), 4)
    s.rod((x, y, z + .62), (x, y, Z + 2.86), .005, (.2, .2, .2, 1), 5); s.emit(); K.plant("Hanging_Leaves", x, y, z + .13, h=.26, r=.30, n=54, leaf_l=.13, leaf_w=.045, col=(.22, .34, .14, 1), seed=9, trail=.6)


YC = -20.9
NORTH = [(-75, 0, 'R', 1), (-51, 1, 'L', 2), (-27, 2, 'L', 3), (25.5, 1, 'R', 4), (49.5, 2, 'R', 5), (73.5, 0, 'L', 6)]
SOUTH = [(-84, 0, 'R', 7), (-60, 1, 'L', 8), (-36, 2, 'R', 9), (-12, 0, 'R', 10), (12, 1, 'L', 11), (36, 2, 'R', 12), (60, 0, 'L', 13), (84, 1, 'R', 14)]


def the_street():
    nd, sd = [(-10.4, 4.2, 28.4)], []
    for cx, k, gar, seed in NORTH:
        det = 1 if abs(cx) < 40 else 0; r = O.make_town_house(f"House_N{seed}", cx, 7.5, '-Y', garage=gar, seed=seed, wall=k % 5, stone=(k + 2) % 5, roof=k % 4, stories=2 if k == 2 else 1, detail=det, z0=-.06, yard=False, patio=False)
        nd.append((cx + (3.4 if gar == 'R' else -3.4), 4.8, 21.35))
    for cx, k, gar, seed in SOUTH:
        det = 1 if abs(cx) < 40 else 0; O.make_town_house(f"House_S{seed}", cx, -41.2, '+Y', garage=gar, seed=seed + 3, wall=(k + 1) % 5, stone=k % 5, roof=(k + 1) % 4, stories=2 if k == 1 and cx != 12 else 1, detail=det, z0=-.06, yard=False, patio=False)
        sd.append((cx - (3.4 if gar == 'R' else -3.4), 4.8, 13.15))
    Street(YC, -150, 150, nd, sd, back=47., seed=3).build("Street")
    s = Shape("Front_Walk"); slabs(s, SX0 + .1, SX1 - .1, -13.4, -1.0, lambda x, y: lawn_z(y - YC) + .025, 1.35, 'y', seed=8); s.emit()
    # his garage, at the head of the drive: a sectional door, a lamp each side, a gable
    s = Shape("Garage"); x0, x1, y0, y1, h = -13.0, -7.8, 7.5, 13.6, 2.75; c = (x0 + x1) / 2
    s.box((c, (y0 + y1) / 2 + .1, h / 2 - .05), (x1 - x0, y1 - y0 - .2, h + .1), shade(SIDE, .9), ch=0)
    with s.at((c, y0, 0)):
        lap(s, x0 - c, x1 - c, -.02, h, SIDE, [(-2.12, 2.12, -.1, 2.32)], seed=8); s.box((0, .04, 1.1), (4.1, .08, 2.2), shade(WHITE, .5), ch=0)
        for r in range(4):
            s.box((0, -.01, .02 + .275 + .55 * r), (4.04, .04, .54), WHITE, ch=.006)
            for i in range(4): s.box((-1.5 + 1.0 * i, -.034, .02 + .275 + .55 * r), (.84, .014, .38), shade(WHITE, .96) if r < 3 else (.26, .29, .31, 1), ch=.012)
        for k in (-1, 1): s.box((k * 2.10, -.02, 1.14), (.12, .06, 2.4), WHITE, ch=.005)
        s.box((0, -.02, 2.30), (4.32, .06, .13), WHITE, ch=.005)
        for k in (-1, 1): s.lathe([(0, 0), (.05, 0), (.06, .16), (.08, .17), (0, .24)], (.12, .11, .10, 1), 10, c=(k * 2.36, -.12, 1.7)); s.box((k * 2.36, -.05, 1.82), (.05, .10, .04), (.12, .11, .10, 1), ch=0)
    A, T = (y0 - .4, h - .02), None
    for k in (-1, 1):
        for i in range(14): a, b = i / 14, (i + 1.1) / 14; P = lambda t: (c + k * (x1 - x0 + .8) / 2 * (1 - t), h - .10 + 1.75 * t); p, q = P(a), P(b); s.prism([p, q, (q[0], q[1] + .01), (p[0], p[1] + .045)][::k], y1 - y0 + .8, shade((.24, .22, .21, 1), .88 + .06 * (i * 7 % 4)), 'y', (0, (y0 + y1) / 2, 0))
        p, q = (c + k * (x1 - x0 + .8) / 2, y0 - .40, h - .16), (c, y0 - .40, h + 1.59); s.bar(p, q, .035, .2, WHITE, up=(0, 0, 1))
    s.prism([(x0, h), (x1, h), (c, h + 1.55)], y1 - y0, SIDE, 'y', (0, (y0 + y1) / 2, 0)); s.box((c, y0 - .03, h + .62), (.5, .05, .62), WHITE, ch=.006); [s.box((c, y0 - .06, h + .40 + .1 * i), (.40, .02, .05), shade(WHITE, .85), roll=30, ch=0) for i in range(5)]; s.emit()
    make_deep_car("Clinton_Car", -10.4, 1.4, 4.7, (.16, .20, .25, 1), kind='sedan', along='-Y', z0=lawn_z(22.) + .03)
    for i, (x, y, k, c, al) in enumerate(((28.9, -4.5, 'suv', (.50, .50, .47, 1), '-Y'), (-30.4, -4.0, 'sedan', (.40, .17, .13, 1), '-Y'), (-39.4, -31.0, 'pickup', (.30, .36, .42, 1), 'Y'), (-15.4, -31.2, 'sedan', (.62, .60, .54, 1), 'Y'))): make_deep_car(f"Drive_Car_{i}", x, y, None or {'suv': 4.5, 'sedan': 4.6, 'pickup': 5.6}[k], c, kind=k, along=al, z0=lawn_z(abs(y - YC)) + .03)
    O.make_mailbox("Mailbox", -7.3, -17.05, -90., z0=-.27); O.make_mailbox("Mailbox_East", 22.2, -17.05, -90., z0=-.27); O.make_mailbox("Mailbox_Over", 4.6, -24.75, 90., z0=-.27)
    O.make_hydrant("Hydrant", -.4, -16.7, -90., z0=-.26, col=(.60, .20, .14, 1))
    for i, (x, y, a) in enumerate(((-30, -17.0, -90.), (18.4, -24.8, 90.), (66, -17.0, -90.), (-72, -24.8, 90.))): O.make_street_lamp(f"Street_Lamp_{i}", x, y, a, z0=-.27, on=False)


def the_green():
    # near the house: beds along the porch, the white hydrangeas at its east end
    for i, (a, b) in enumerate((((P0 - .1, -.12), (SX0 - .25, -.12)), ((SX1 + .25, -.12), (P1 + .1, -.12)))): O.make_shrub_bed(f"Bed_{i}", a, b, depth=1.15, z0=-.04, seed=4 + i, detail=1, out=(0, -1), tall=.86)
    for i, (x, y, r, h, f) in enumerate(((5.75, .9, .62, 1.30, 26), (5.85, 2.2, .66, 1.42, 30), (6.5, -.2, .5, .9, 14), (-5.7, .6, .6, 1.1, 0), (-5.8, 1.9, .6, 1.25, 0), (-6.7, -.1, .5, .8, 10))):
        O.make_shrub(f"Shrub_{i}", x, y, r, h, z0=-.05, seed=i + 3, detail=1)
        if f: s = Shape(f"Hydrangea_{i}"); blooms(s, x, y, -.05, r, h, f, seed=i); s.emit()
    T = [(8.6, -6.6, 6.8, 2, 0), (-5.4, -9.4, 6.2, 1, 1), (12.6, 3.2, 8.2, 1, 0), (6.4, -16.0, 5.4, 1, 1), (-3.4, -16.0, 5.4, 1, 1), (19.6, -16.0, 5.6, .5, 1), (-17.6, -16.0, 5.4, .5, 1), (33.5, -16.0, 5.5, .5, 1), (-34, -16, 5.6, .5, 1),
         (2.2, -25.8, 5.6, .5, 1), (20.8, -25.8, 5.4, .5, 1), (-8.2, -25.8, 5.6, .5, 1), (-25, -25.8, 5.5, .5, 1), (30, -25.8, 5.5, .5, 1), (-19.5, -33.5, 8, .5, 0), (23.5, -36.5, 9, .5, 0), (-3.5, -45, 10, .5, 0), (18, 14, 10, .5, 0), (-17.5, 6, 9.5, .5, 0), (36.5, 2, 8.5, .5, 0), (-39, 4, 9, .5, 0)]
    for i, (x, y, h, d, k) in enumerate(T):
        (O.make_red_oak if k else O.make_live_oak)(f"Tree_{i}", x, y, h, z0=-.27 if abs(y + 16) < .3 or abs(y + 25.8) < .1 else -.06, seed=i + 11, detail=d)
        if k and d >= 1: s = Shape(f"Tree_Ring_{i}"); s.lathe([(0, .05), (.45, .05), (.62, .0), (.62, -.05), (0, -.05)], (.30, .20, .13, 1), 18, c=(x, y, -.26 if y < -12 else -.09)); s.emit()
    for i, (x, y, h) in enumerate([(-62, 16, 10), (-44, 20, 11), (-8, 21, 11), (6, 23, 12), (33, 20, 11), (58, 18, 10), (80, 14, 10), (-86, 12, 11), (-70, -55, 11), (-48, -52, 10), (-24, -54, 12), (2, -56, 11), (26, -53, 12), (47, -51, 10), (72, -54, 11), (95, -30, 9), (-98, -34, 10), (100, 6, 9)]): O.make_live_oak(f"Tree_Back_{i}", x, y, h, z0=-.1, seed=i + 40, detail=0)
    for i, (p, q) in enumerate((((14.4, 2.6), (14.4, 25.0)), ((-16.4, 5.0), (-16.4, 25.0)), ((-16.4, 25.0), (14.4, 25.0)), ((14.4, 25), (62, 25)), ((-64, 25), (-16.4, 25)), ((-72, -66.5), (72, -66.5)))): O.make_board_fence(f"Fence_{i}", p, q, h=1.75, z0=-.08, seed=i, detail=1 if i < 3 else 0, col=(.60, .55, .46, 1))
    g = random.Random(5); s = O.Shape(); O.make_grass_tufts("Tufts", [(x, y, lawn_z(y - YC), g.uniform(.8, 1.5)) for x, y in [(g.uniform(-4, 9), g.uniform(-9, -1.4)) for _ in range(150)] if not SX0 - .1 < x < SX1 + .1], seed=3)
    far()


def far():
    s = Shape("Far_Ground", 60); R = [30. * 1.16 ** i for i in range(19)]; R = [6., 16.] + [r for r in R if r < 420] + [420.]
    polar_ground(s, 0, YC, R, 64, lambda x, y: -.62 + 9. * smooth(230, 420, math.hypot(x, y)) * noise(x * .008, y * .008, 3), lambda x, y, z, k: shade((.25, .34, .14, 1), .85 + .3 * noise(x * .05, y * .05, 2))); s.emit()
    g = random.Random(9); spots = []
    for y, f in ((42, '+Y'), (78, '-Y'), (-83, '-Y'), (-119, '+Y')):
        for i in range(-5, 6): spots.append((i * 24 + g.uniform(-2, 2), y, f, g.random() < .4, 'back' if abs(y + 20) < 65 else 'front'))
    for k in (-1, 1):
        for i in range(-3, 4): spots.append((k * 172, YC + i * 24, '+X' if k < 0 else '-X', g.random() < .4, 'front'))
    O.make_roofs_far("Far_Roofs", spots, z0=-.4, seed=4)
    s = O.Shape()
    for a, b in (((-190, 66), (190, 66)), ((190, -104), (-190, -104)), ((-196, -120), (-196, 90)), ((196, 90), (196, -120)), ((-240, 150), (240, 150)), ((240, -190), (-240, -190))): O.make_treeline_far("x", a, b, 11. if abs(a[1]) < 140 else 15., z0=-.5, seed=int(abs(a[0]) + a[1]), S=s, step=6. if abs(a[1]) < 140 else 10., fine=0)
    s.emit("Far_Trees")


def the_party():
    """what is left of the neighbours' row: a canopy over the way, its table, chairs pushed back"""
    s = Shape("Neighbours_Tent"); x, y = 8.2, -31.6; z = lawn_z(YC - y); W = (.80, .78, .72, 1)
    for a in (-1.9, 1.9):
        for b in (-1.7, 1.7): s.box((x + a, y + b, z + 1.12), (.045, .045, 2.24), (.70, .70, .68, 1), ch=.004); s.box((x + a, y + b, z + .01), (.13, .13, .02), (.70, .70, .68, 1), ch=0); s.bar((x + a, y + b, z + 1.75), (x + a * .72, y + b * .72, z + 2.22), .02, .02, (.70, .70, .68, 1))
    def top(a, b): u, v = a * 2 - 1, b * 2 - 1; r = max(abs(u), abs(v)); return (x + 2.0 * u, y + 1.8 * v, z + 2.24 + .86 * (1 - r) ** 1.05 + .012 * math.sin(9 * u + 5 * v))
    s.cloth(top, 16, 16, .02, W)
    for k in (-1, 1): s.cloth(lambda a, b: (x + 2.01 * (2 * a - 1), y + k * 1.81, z + 2.25 - .22 * b - .02 * abs(math.sin(a * 25))), 26, 2, .015, W); s.cloth(lambda a, b: (x + k * 2.01, y + 1.81 * (2 * a - 1), z + 2.25 - .22 * b - .02 * abs(math.sin(a * 25))), 26, 2, .015, W)
    s.emit()
    s = Shape("Neighbours_Table")
    for u in (-.92, .92): s.box((x + u, y, z + .72), (1.80, .74, .04), (.72, .69, .61, 1), ch=.008); [s.tube([(x + u + q * .7, y - .30, z), (x + u + q * .7, y - .28, z + .70), (x + u + q * .7, y + .28, z + .70), (x + u + q * .7, y + .30, z)], .013, (.5, .5, .5, 1), 6) for q in (-1, 1)]
    g = random.Random(4)
    for i in range(9): px, py = x + g.uniform(-1.6, 1.6), y + g.uniform(-.25, .25); s.lathe([(0, 0), (.11, .0), (.13, .015), (.10, .006), (0, .006)], (.78, .76, .70, 1), 14, c=(px, py, z + .74)) if i % 2 else s.lathe([(0, 0), (.033, 0), (.042, .11), (.038, .11), (.03, .01), (0, .01)], (.56, .16, .12, 1), 10, c=(px, py, z + .74))
    bottle(s, x + .3, y + .1, z + .74); s.emit()
    s = Shape("Neighbours_Chairs")
    for i, (a, b, w) in enumerate(((-1.5, -1.0, 172), (-.6, -.85, 190), (.4, -1.15, 160), (1.5, -.9, 205), (-1.2, 1.0, 10), (.1, .95, -14), (1.4, 1.3, 40), (-3.0, .5, 80), (-3.6, -.9, 140), (3.0, 1.0, -60))):
        with s.at((x + a, y + b, z), yaw=w): folding_chair(s, (.62, .62, .60, 1), (.70, .68, .62, 1) if i % 3 else (.36, .44, .48, 1))
    with s.at((x + 2.9, y - 1.3, z + .24), yaw=30, roll=86): folding_chair(s, (.62, .62, .60, 1), (.70, .68, .62, 1))
    s.emit()


def main():
    clear_scene(); the_house(); the_porch(); on_the_porch(); the_street(); the_green(); the_party(); out("clinton_porch", gamma=.72)


if __name__ == "__main__": main()
