"""Iris's silver trailer, the caravan and the museum — vol 5 prologue, draft 2 (2026-12-25).

Solid things, painted over from many angles. "It is Arizona in the year
1964" (ep06 node 7), the hour before dark. Built from
vol5_prelude_arcana_ep05_iris.json:
  6  "Out the window of her silverstream trailer, Iris sees the world end"
  11 "goes to her shelf, preparing a final tin of cat food … priceless works
     sheltered in the trailer"            13 "the bedroom portion of her trailer,
     rummages through a small cabinet … documents, photographs and a bible"
  17 "she walks along the trail leading to the caravan"
vol5_prelude_arcana_ep06_old_woman.json:
  9, 11 "finishes washing her dishes … a towelette, an olive yellow green"
  13 "her bedstand … the drawer"          15 "the blades of the blinds"
  17 "wind chime … Her trailer isn't far from the others, but it is the furthest
     out, save for Trini's which is past hers even further."
  18, 30 Devin hammering "fortifications in place on his trailer … mud and wood …
     an adobe cement"                     36 "Rafael who paints recklessly on the
     roof of his trailer … his easel"     36 "John's place"
  48 "the museum … the fine work that Devin has put in, the areas where shabbily
     cut corners. Inside the first section of the museum is a photo exhibit
     dedicated to the life and times of Grace Knight and company."
Laid out after the paintings the scenes show (vol5_prelude_ep05_iris.jpg,
vol5_prelude_ep06_old_woman.jpg). The cat is not built: it moves.

Draft 2: the trailer is a rounded riveted skin with its openings cut in it and a lining inside;
every thing in it is modelled; the desert goes on to mountains on every side by itself.
Iris's trailer: inside x -1.29..1.29, y -.3..8.9, floor z 0, the desert at -0.62.
Her door is in the east side. The trail runs north to the museum at (9, 38).
Three plans: v5p_iris_trailer (inside), v5p_iris_caravan, v5p_grace_knight_museum.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade
from _props import deep_in as I, deep_kitchen as K
from _props.deep_den import *
from _props.deep_desert import *
from _props.deep_trailer import *
from _props.deep_photos import photograph, curling

LINING, OAK, OAK_DK = (.60, .58, .53, 1), (.50, .32, .18, 1), (.34, .21, .12, 1)
VINYL, TOWEL, FORMICA, CLAY = (.22, .32, .22, 1), (.50, .51, .24, 1), (.72, .66, .54, 1), (.58, .33, .20, 1)
ADOBE, SAND, SAND_DK, ROCK = (.60, .41, .28, 1), (.62, .44, .31, 1), (.48, .34, .25, 1), (.42, .30, .24, 1)
Y0, L, G = -.35, 9.3, -.62
WIN = [dict(side='E', c=1.35, w=.78, z0=0., z1=1.80), dict(side='E', c=3.40, w=1.72, z0=.84, z1=1.60), dict(side='E', c=7.75, w=1.0, z0=1.02, z1=1.56), dict(side='W', c=1.72, w=1.3, z0=1.02, z1=1.60),
       dict(side='W', c=4.0, w=1.64, z0=1.02, z1=1.60), dict(side='W', c=7.75, w=1.0, z0=1.02, z1=1.56), dict(side='N', c=0, w=1.30, z0=.96, z1=1.58), dict(side='S', c=0, w=1.50, z0=.90, z1=1.58)]      # c along the trailer: world y + .35


def shapes(*names): return [Shape(n) for n in names]


# ---------------------------------------------------------------- her trailer
def her_trailer():
    van = Van(1.35, L, 2.40, holes=WIN)
    s, f = shapes("Iris_Skin", "Iris_Frames")
    with s.at((0, Y0, 0)):
        with f.at((0, Y0, 0)):
            van.skin(s, lambda k, y, z: shade(ALU, .94 + .10 * noise(y * .8, z * 1.3, 3)), lambda k, y, z: shade(LINING, .95 + .10 * noise(y * .8, z, 5)), frame=f, fcol=ALU_DK)
            van.leaf(f, WIN[0], 104, shade(ALU, 1.04), hinge=-1)
    s.emit(); f.emit()
    s = Shape("Iris_Under")
    with s.at((0, Y0, 0)): van.under(s, G, axles=((.54, 2),))
    s.emit()
    # the floor: old linoleum in squares, laid on a slab cut to the ends
    s = Shape("Iris_Floor"); g = random.Random(2)
    P = [(x, y) for y in [Y0 + .08 + (L - .16) * i / 60 for i in range(61)] for x in (van.section(y - Y0, .05)[2][0],)]
    s.prism(P + [(-x, y) for x, y in P[::-1]], .10, (.26, .19, .15, 1), 'z', (0, 0, -.056))
    n = 30
    for j in range(n):
        y = Y0 + .1 + (L - .2) * (j + .5) / n; w = min(abs(van.section(y - Y0 + e, .06)[2][0]) for e in (-.15, .15))
        for i in range(8):
            a, b = max(-w, -1.29 + .3225 * i), min(w, -1.29 + .3225 * (i + 1))
            if b - a > .04: s.box(((a + b) / 2, y, -.002), (b - a - .003, (L - .2) / n - .003, .008), shade((.42, .32, .24, 1) if (i + j) % 2 else (.28, .20, .16, 1), g.uniform(.86, 1.12)), ch=0)
    s.emit()
    # the partition, following the curve of the roof
    s = Shape("Iris_Partition"); y = 5.39
    A = [p for p in van.section(y - Y0, .062) if p[1] > -.001]; A = [(A[0][0], 0.)] + A + [(A[-1][0], 0.)]
    for k in (-1, 1): Q = [(a, b) for a, b in A if a * k > .42 and b < 1.96]; Q = Q if k < 0 else Q[::-1]; s.prism([(k * .42, 0.)] + Q + [(k * 1.10, 1.96), (k * .42, 1.96)], .05, shade(OAK, .95), 'y', (0, y, 0))
    s.prism([(-1.10, 1.96)] + [(a, b) for a, b in A if b > 1.97] + [(1.10, 1.96)], .05, shade(OAK, .95), 'y', (0, y, 0))
    for k in (-1, 1): s.box((k * .43, y, .98), (.045, .075, 1.96), OAK_DK, ch=.006)
    s.box((0, y, 1.965), (.90, .075, .045), OAK_DK, ch=.006); s.emit()
    kitchen_side(van); table_side(van); bedroom(van); front_end(van)
    # overhead: a vent with its crank, two dish lamps
    s = Shape("Iris_Ceiling"); W = (.70, .68, .62, 1)
    for i in range(4): a = i * 90; s.box((.19 * math.cos(math.radians(a)), 4.4 + .19 * math.sin(math.radians(a)), 2.315), (.035, .415, .045), W, yaw=a, ch=.006)
    s.box((0, 4.4, 2.335), (.36, .36, .012), (.52, .58, .62, 1), ch=0); s.rod((0, 4.4, 2.33), (0, 4.4, 2.25), .008, STEEL, 8); s.bar((0, 4.4, 2.25), (.07, 4.4, 2.25), .012, .010, STEEL); s.lathe([(0, 0), (.012, 0), (.012, .03), (0, .03)], BLACK, 8, c=(.07, 4.4, 2.22))
    for y, x in ((2.55, 0), (7.1, .0)): s.lathe([(0, 2.34), (.13, 2.34), (.14, 2.325), (.135, 2.30), (.11, 2.27), (.05, 2.25), (0, 2.247)], [ALU_DK, ALU_DK, (.92, .82, .60, 1), (.92, .82, .60, 1), (.94, .86, .66, 1), (.94, .86, .66, 1)], 22, c=(x, y, 0))
    s.emit()


def kitchen_side(van):
    s = Shape("Iris_Kitchen")
    with s.at((-1.285, 3.62, 0), yaw=90): kitchen(s, 3.30, front=OAK, top=(.52, .48, .40, 1), parts=('stove', 'drawer', 'sink', 'door'), uppers=False, tile=None, seed=2)
    s.emit()
    X = -1.285
    s = Shape("Iris_Icebox"); e = (.80, .78, .70, 1)                      # the icebox stands in the last cupboard's place
    s.box((X + .628, 4.86, .475), (.10, .79, .77), e, ch=.018); s.box((X + .680, 4.86, .77), (.006, .70, .012), STEEL, ch=0); s.tube([(X + .675, 4.55, .48), (X + .72, 4.55, .50), (X + .72, 4.55, .66), (X + .675, 4.55, .68)], .011, STEEL, 8); s.emit()
    s = Shape("Iris_Uppers")                                             # a cupboard over the range with its hood, one by the partition
    for a, b in ((1.98, 3.02), (5.0, 5.35)):
        s.prism([(-1.20, 1.72), (-.93, 1.72), (-.90, 2.08), (-1.02, 2.12), (-1.14, 2.02)], b - a, shade(OAK, .92), 'y', (0, (a + b) / 2, 0)); m = 2 if b - a > .5 else 1
        for i in range(m): c, w = a + (b - a) * (i + .5) / m, (b - a) / m; s.box((-.912, c, 1.90), (.020, w - .02, .31), shade(OAK, 1.08), pitch=-5, ch=.004); s.lathe([(0, 0), (.012, 0), (.010, .012), (.016, .022), (0, .028)], BRASS, 10, 'x', (-.908, c + (.17 if i == 0 else -.17) * (m > 1), 1.80))
    s.prism([(-1.26, 1.44), (-.84, 1.44), (-.82, 1.50), (-.96, 1.71), (-1.26, 1.71)], .66, (.70, .70, .68, 1), 'y', (0, 2.29, 0)); s.box((-.822, 2.29, 1.472), (.012, .60, .03), shade(ALU, .7), ch=0); s.emit()
    s = Shape("Iris_Sink_Blind")
    with s.at((-1.285, 3.65, 0), yaw=90): blinds(s, 1.60, 1.02, 1.60, .40, tilt=30, at=-.055)
    s.emit()
    # what stands on the counter
    s = Shape("Iris_Counter_Things"); T = .90
    kettle(s, X + .17, 2.42, T + .032, (.70, .69, .66, 1), yaw=30)
    s.lathe([(0, 0), (.05, 0), (.062, .02), (.062, .15), (.055, .155), (.052, .02), (0, .02)], (.34, .42, .30, 1), 18, c=(X + .20, 2.78, T))
    for i in range(6): a = i * 1.05; s.rod((X + .20 + .02 * math.cos(a), 2.78 + .02 * math.sin(a), T + .03), (X + .20 + .055 * math.cos(a), 2.78 + .055 * math.sin(a), T + .27 + .02 * (i % 3)), .007, (.60, .42, .24, 1), 6); s.lump((X + .20 + .058 * math.cos(a), 2.78 + .058 * math.sin(a), T + .28 + .02 * (i % 3)), .022, (.62, .44, .26, 1), k=1.3, noise=.05, n=8, m=5)
    for i, (y, r, h, c) in enumerate(((2.96, .045, .14, (.62, .60, .56, 1)), (3.07, .05, .11, (.66, .64, .60, 1)), (4.50, .048, .16, (.58, .30, .18, 1)), (4.62, .042, .12, (.62, .52, .34, 1)))): s.lathe([(0, 0), (r, 0), (r, h), (r * 1.06, h + .004), (r * 1.06, h + .022), (0, h + .026)], [c, c, c, shade(c, .7), shade(c, .7)], 16, c=(X + .15 + .02 * (i % 2), y, T))
    s.emit()
    K.bowl("Iris_Fruit_Bowl", X + .36, 3.12, T, .15, .085, (.74, .58, .38, 1)); [K.fruit(f"Iris_Fruit_{i}", X + .36 + .05 * math.cos(i * 2.1), 3.12 + .05 * math.sin(i * 2.1), T + .035, 'apple', seed=i) for i in range(3)]
    for i, (y, h, sd) in enumerate(((3.34, .26, 3), (4.42, .22, 5))): K.pot(f"Iris_Herb_Pot_{i}", X + .15, y, T, .062, .10, CLAY); K.plant(f"Iris_Herbs_{i}", X + .15, y, T + .09, h=h, r=.12, n=34, leaf_l=.055, leaf_w=.026, col=(.34, .42, .24, 1), seed=sd)
    s = Shape("Iris_Dishes")                                             # the last washing-up: a rack, two plates, a cup
    for k in (-.13, .13): s.rod((X + .22, 4.72 + k, T + .02), (X + .46, 4.72 + k, T + .02), .005, STEEL, 6)
    for i in range(7): s.tube([(X + .22 + .04 * i, 4.59, T + .02), (X + .22 + .04 * i, 4.59, T + .11), (X + .22 + .04 * i, 4.85, T + .11), (X + .22 + .04 * i, 4.85, T + .02)], .004, STEEL, 5)
    for i in (0, 1):
        with s.at((X + .26 + .08 * i, 4.72, T + .145), pitch=8): s.lathe([(0, 0), (.075, 0), (.118, .014), (.12, .020), (.074, .008), (0, .008)], (.78, .74, .64, 1), 26, 'x')
    mug(s, X + .44, 4.98, T, (.62, .36, .22, 1), yaw=40); s.emit()
    s = Shape("Iris_Towel")                                             # the olive one, over the range's rail
    with s.at((X, 0, 0), yaw=0):
        with s.at((.665, 2.36, 0), yaw=90): drape(s, -.12, .13, [(-.022, .26), (-.026, .45), (-.012, .625), (.012, .628), (.02, .50), (.022, .40)], TOWEL, seed=3, th=.010, folds=2, deep=.006, paint=lambda a, b: shade(TOWEL, .7) if .10 < b < .14 or .18 < b < .20 else shade(TOWEL, .94 + .12 * noise(a * 5, b * 9, 2)))
    s.emit()
    # on the partition over the counter's end: her tins, a postcard of a mesa
    s = Shape("Iris_Small_Shelf"); s.box((-.86, 5.27, 1.50), (.66, .16, .025), OAK, ch=.004)
    for x in (-1.10, -.62): s.prism([(5.362, 1.487), (5.21, 1.487), (5.362, 1.37)], .018, OAK_DK, 'x', (x, 0, 0))
    tins(s, [(-1.10 + .095 * i, 5.28, 1.5125 + .113 * r) for r, m in ((0, 6), (1, 4)) for i in range(m) for _ in (0,) if r == 0 or i != 2]); s.emit()
    s = Shape("Iris_Postcard")
    with s.at((-.80, 5.362, 1.20)):
        s.box((0, -.004, 0), (.27, .007, .20), (.76, .71, .58, 1), ch=0)
        with s.at((0, -.0085, 0)): art(s, .25, .18, 1)
    s.emit()
    s = Shape("Iris_Cat_Dish")
    for x, y, c in ((-.42, 5.16, (.52, .30, .20, 1)), (-.42, 4.90, (.62, .64, .60, 1))): s.lathe([(0, .006), (.075, .006), (.095, .055), (.088, .057), (.066, .018), (0, .018)], c, 20, c=(x + .0, y, 0)); s.lathe([(0, .02), (.07, .024), (0, .034)], (.40, .28, .20, 1) if y > 5 else (.50, .56, .58, 1), 14, c=(x, y, 0))
    s.emit()


def tins(s, P):
    C = ((.58, .30, .17, 1), (.44, .48, .44, 1), (.62, .50, .28, 1), (.36, .24, .18, 1), (.60, .56, .46, 1))
    for i, (x, y, z) in enumerate(P):
        c = C[(i * 3) % 5]; s.lathe([(0, 0), (.041, 0), (.043, .004), (.040, .008), (.040, .102), (.043, .106), (.043, .110), (.037, .111), (.037, .107), (0, .107)], [STEEL, STEEL, STEEL, c, STEEL, STEEL, STEEL, STEEL, STEEL], 16, c=(x, y, z))
        s.lathe([(.0405, .036), (.0412, .036), (.0412, .074), (.0405, .074)], (.74, .68, .54, 1), 16, c=(x, y, z), loop=True)


def table_side(van):
    # the table with its ribbed steel edge under the big window
    s = Shape("Iris_Table"); c = 3.05
    P = [(1.285, c - .66), (.62, c - .66)] + [(.62 - .66 * math.sin(a) * .86, c - .66 * math.cos(a)) for a in [math.pi * i / 16 for i in range(1, 16)]] + [(.62, c + .66), (1.285, c + .66)]
    s.prism(P[::-1], .030, FORMICA, 'z', (0, 0, .755))
    q = [((x - .8) * .985 + .8, (y - c) * .985 + c) for x, y in P]
    for z in (.738, .752, .766): s.tube([(x, y, z) for x, y in P], .009, STEEL, 6)
    s.lathe([(0, 0), (.24, 0), (.235, .02), (.06, .045), (.035, .09), (.035, .68), (.13, .72), (.13, .74), (0, .74)], STEEL, 24, c=(.42, c, 0)); s.box((1.26, c, .70), (.05, 1.20, .06), OAK_DK, ch=.004); s.emit()
    for nm, x, y, a in (("Iris_Chair_S", .58, 2.22, 180), ("Iris_Chair_N", .44, 4.02, 14)):
        s = Shape(nm)
        with s.at((x, y, 0), yaw=a):
            cushion(s, (0, 0, .465), (.42, .41, .075), VINYL, seed=1, r=.08, crown=.02)
            with s.at((0, .215, .735), roll=-10): cushion(s, (0, 0, 0), (.42, .30, .055), VINYL, seed=2, r=.07, crown=.015, roll=90)
            for k in (-1, 1):
                s.tube([(k * .19, -.18, 0), (k * .185, -.16, .42), (k * .19, .16, .425), (k * .20, .195, .50), (k * .205, .27, .90)], .0125, STEEL, 8)
                s.tube([(k * .20, .23, 0), (k * .19, .12, .42)], .0125, STEEL, 8)
            s.tube([(-.205, .27, .90), (0, .285, .915), (.205, .27, .90)], .0125, STEEL, 8); s.rod((-.19, -.15, .20), (.19, -.15, .20), .008, STEEL, 6)
        s.emit()
    s = Shape("Iris_Big_Blind")
    with s.at((1.285, 3.05, 0), yaw=-90): blinds(s, 1.70, .84, 1.60, .20, tilt=30, at=-.055)
    s.emit()
    # on it: books, an ashtray with the last of it, the lighter, a cactus, a cup, her glasses
    K.pot("Iris_Cactus_Pot", 1.10, 3.52, .771, .075, .12, CLAY)
    s = Shape("Iris_Cactus")
    for i, (x, y, z, r, h) in enumerate(((0, 0, 0, .038, .20), (.045, .02, .02, .026, .12), (-.04, .015, .03, .024, .10))):
        s.loft([[(1.10 + x + r * k * (1 + .14 * math.cos(8 * t)) * math.cos(t), 3.52 + y + r * k * (1 + .14 * math.cos(8 * t)) * math.sin(t), .885 + z + h * v) for t in [6.2832 * j / 32 for j in range(32)]] for v, k in ((0, .7), (.25, 1), (.7, 1), (.9, .75), (1, .25))], (.30, .40, .25, 1))
    s.emit()
    s = Shape("Iris_Table_Things")
    for i, (w, h, t, a, col) in enumerate(((.17, .24, .035, 8, (.40, .18, .13, 1)), (.16, .22, .028, -6, (.26, .32, .34, 1)), (.14, .20, .022, 14, (.62, .52, .34, 1)))): z = .771 + (0, .035, .063)[i]; s.box((1.12, 2.68, z + t / 2), (w, h, t), col, yaw=a, ch=.003); s.box((1.12 + .006, 2.68, z + t / 2), (w - .004, h - .01, t - .008), (.80, .75, .64, 1), yaw=a, ch=0)
    ashtray(s, .62, 3.36, .771, r=.06, col=(.46, .30, .20, 1), butts=2, seed=2, smoke=False); s.box((.76, 3.42, .779), (.037, .056, .013), (.74, .72, .66, 1), yaw=25, ch=.003); mug(s, .40, 2.72, .771, (.50, .52, .44, 1), yaw=200, spoon=True)
    open_book(s, .78, 2.96, .771, w=.13, h=.19, yaw=-80, col=(.30, .22, .16, 1)); s.emit()
    # beyond the table: the canvases she keeps from the weather, some in brown paper and string, one uncovered; over them the shelf
    s = Shape("Iris_Canvases"); PAPERB = (.50, .37, .24, 1); g = random.Random(4)
    for i, (y, w, h, x, tilt, k) in enumerate(((4.93, .78, 1.28, 1.20, 7, 0), (4.62, .86, 1.14, 1.13, 8, 1), (5.02, .60, 1.00, 1.04, 9, 1), (4.50, .60, .84, .97, 10, 2), (4.98, .52, .74, .90, 12, 3), (4.62, .44, .60, .83, 14, 1), (5.08, .36, .92, .80, 13, 1))):
        with s.at((x, y, .006), pitch=tilt):
            t = .028
            if k == 1:
                s.box((0, 0, h / 2), (t + .008, w, h), shade(PAPERB, g.uniform(.85, 1.15)), ch=.006); s.box((-.020, .02, h / 2), (.004, w * .5, h - .01), shade(PAPERB, 1.12), ch=0)
                s.rod((-.021, -w / 2, h * .45), (-.021, w / 2, h * .45), .004, (.70, .60, .44, 1), 5); s.rod((-.023, w * .06, 0), (-.023, w * .06, h), .004, (.70, .60, .44, 1), 5); s.lump((-.027, w * .06, h * .45), .012, (.70, .60, .44, 1), n=6, m=4)
            elif k == 0: s.box((0, 0, h / 2), (t, w, h), (.70, .64, .52, 1), ch=.004)
            else:
                s.box((0, 0, h / 2), (t, w, h), (.74, .68, .56, 1), ch=.003)
                with s.at((-.0145, 0, h / 2), yaw=-90): art(s, w - .02, h - .02, 1 if k == 2 else 2)
    s.emit()
    s = Shape("Iris_Shelf"); s.box((1.155, 4.80, 1.655), (.24, 1.06, .026), OAK, ch=.004)
    for y in (4.38, 5.22): s.prism([(1.28, 1.642), (1.06, 1.642), (1.28, 1.48)], .02, OAK_DK, 'y', (0, y, 0))
    tins(s, [(1.17 - .03 * (i % 2), 4.36 + .10 * i, 1.669) for i in range(6)] + [(1.17, 4.41, 1.78), (1.16, 4.62, 1.78)]); s.emit()
    b = Shape("Iris_Trailing_Pot"); b.lathe([(0, 0), (.06, 0), (.08, .11), (.086, .112), (.086, .13), (.074, .13), (.07, .10), (0, .10)], (.62, .56, .46, 1), 18, c=(1.15, 5.12, 1.669)); b.emit()
    s = Shape("Iris_Trailing_Leaves"); g = random.Random(9)
    for i in range(11):
        a, e = 1.57 + g.uniform(-1.9, 2.9), g.uniform(.10, .75); P = [(1.15, 5.12, 1.79), (1.15 + .09 * math.cos(a), 5.12 + .09 * math.sin(a), 1.84), (min(1.2, 1.15 + .14 * math.cos(a) - .05), 5.12 + .13 * math.sin(a), 1.80 - e * .4), (min(1.2, 1.15 + .13 * math.cos(a) - .06), 5.12 + .12 * math.sin(a), 1.80 - e)]
        P = bend(P, 4); s.tube(P, .0045, (.30, .36, .18, 1), 4)
        for j, p in enumerate(P[1:]):
            for q in range(2): b = a + q * 3 + j; s.lump((p[0] + .022 * math.cos(b), p[1] + .022 * math.sin(b), p[2]), .028, shade((.28, .38, .18, 1), g.uniform(.75, 1.25)), k=.55, noise=.25, seed=j + q, n=6, m=4)
    s.emit()
    s = Shape("Iris_Runner")
    with s.at((-.08, 4.45, .003)): carpet(s, .66, 1.55, ((.42, .19, .12, 1), (.60, .44, .24, 1), (.22, .15, .13, 1), (.62, .50, .32, 1), (.30, .33, .28, 1)), seed=5, medallion=False, fringe=.05)
    s.emit()


def art(s, w, h, k):
    """Grace Knight's hand: broad flat colour. In a wall frame, middle at 0"""
    def flat(P, c, n): s.prism([(a * w, b * h) for a, b in P], .003, c, 'y', (0, -.0022 * n, 0))
    if k == 1:                                              # a mesa over sage, the light going
        flat([(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)], (.70, .56, .42, 1), 0); flat([(-.5, .20), (.5, .26), (.5, .5), (-.5, .5)], (.42, .48, .52, 1), 1); flat([(-.5, -.05), (.5, -.05), (.5, .10), (.2, .12), (.12, .22), (-.24, .22), (-.32, .08), (-.5, .06)], (.46, .22, .15, 1), 2); flat([(-.5, -.5), (.5, -.5), (.5, -.03), (-.1, -.08), (-.5, .0)], (.52, .44, .28, 1), 3)
        for a, b in ((-.32, -.24), (.05, -.20), (.30, -.34), (-.10, -.40)): flat([(a - .09, b - .05), (a + .09, b - .05), (a + .05, b + .05), (a - .06, b + .04)], (.30, .32, .22, 1), 4)
    elif k == 2:                                            # a woman's back and a red scarf
        flat([(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)], (.36, .42, .42, 1), 0); flat([(-.30, -.5), (.30, -.5), (.24, -.06), (.08, .06), (-.08, .06), (-.24, -.06)], (.60, .42, .30, 1), 1); flat([(-.14, .0), (.14, .0), (.16, .22), (.06, .32), (-.08, .32), (-.16, .20)], (.18, .12, .10, 1), 2); flat([(-.2, -.02), (.2, .0), (.18, .08), (-.18, .07)], (.56, .16, .11, 1), 3)
    elif k == 3:                                            # the great one: she, standing, the desert opening behind her like wings
        flat([(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)], (.22, .24, .32, 1), 0); flat([(-.5, -.5), (.5, -.5), (.5, -.14), (.1, -.20), (-.3, -.12), (-.5, -.18)], (.46, .26, .17, 1), 1)
        for q in (-1, 1): flat([(q * .06, .12), (q * .46, .40), (q * .42, .10), (q * .34, -.14), (q * .08, -.10)][::q], (.62, .40, .20, 1), 2); flat([(q * .06, .08), (q * .32, .24), (q * .28, .02), (q * .07, -.06)][::q], (.72, .56, .30, 1), 3)
        flat([(-.10, -.42), (.12, -.42), (.09, .10), (.05, .17), (-.05, .17), (-.09, .10)], (.70, .62, .50, 1), 4); flat([(.055 * math.cos(6.2832 * i / 16), .235 + .055 * w / h * 1.2 * math.sin(6.2832 * i / 16)) for i in range(16)], (.60, .40, .28, 1), 5); flat([(-.07, .22), (.07, .22), (.08, .30), (0, .335), (-.08, .30)], (.16, .10, .08, 1), 6); flat([(.34 + .06 * math.cos(6.2832 * i / 16), .42 + .06 * w / h * math.sin(6.2832 * i / 16)) for i in range(16)], (.84, .70, .42, 1), 2)


def bedroom(van):
    s = Shape("Iris_Bed"); y0, y1 = 6.75, 8.72
    P = [(x, y) for y in [y0 + (y1 - y0) * i / 12 for i in range(13)] for x in (van.section(y - Y0, .068)[3][0],)]
    s.prism(P + [(-x, y) for x, y in P[::-1]], .40, OAK, 'z', (0, 0, .20))
    for i in (-1, 1): s.box((i * .60, y0 - .008, .20), (1.05, .018, .26), shade(OAK, 1.12), ch=.004); s.lathe([(0, 0), (.016, 0), (.012, -.012), (.020, -.022), (0, -.030)], BRASS, 10, 'y', (i * .60, y0 - .017, .26))
    Q = [(x * .985, y) for x, y in P]
    R = [[((x * k), (y - 7.7) * k + 7.7, z) for x, y in Q + [(-a, b) for a, b in Q[::-1]]] for k, z in ((.97, .40), (.995, .43), (.995, .56), (.97, .60), (.90, .615), (.05, .62))]
    s.loft(R, (.66, .60, .50, 1)); s.emit()
    s = Shape("Iris_Blanket"); B = (.44, .17, .11, 1)
    def stripes(a, b):
        k = b * 13 % 1; return shade((.18, .12, .11, 1) if k < .14 else (.66, .54, .36, 1) if .22 < k < .30 else (.30, .34, .28, 1) if .5 < k < .58 else B, .92 + .16 * noise(a * 6, b * 20, 1))
    drape(s, -1.18, 1.18, [(y0 - .035, .20), (y0 - .035, .52), (y0 + .02, .632), (y0 + .5, .636), (y0 + 1.05, .640), (y0 + 1.42, .646)], B, seed=5, th=.016, folds=5, deep=.008, paint=stripes, fringe=.05, skew=.0); s.emit()
    s = Shape("Iris_Pillows")
    for x, a, c in ((-.44, 6, (.74, .68, .56, 1)), (.38, -9, (.70, .62, .48, 1))):
        with s.at((x, 8.46, .75), yaw=a, roll=22): cushion(s, (0, 0, 0), (.62, .40, .16), c, seed=int(x * 10), r=.10, crown=.05, dent=.02)
    s.emit()
    # curtains at the rear window
    for k in (-1, 1): 
        s = Shape(f"Iris_Rear_Curtain_{'EW'[k < 0]}"); x = k * .76
        s.cloth(lambda a, b: (x + (a - .5) * .24 + .02 * b * k, 8.72 + .022 * math.sin(a * 22) - .10 * abs(k * (x + (a - .5) * .24)) , 1.66 - .86 * b), 24, 8, .012, (.46, .30, .17, 1), paint=lambda a, b: shade((.46, .30, .17, 1), 1 + .16 * math.sin(a * 22))); s.emit()
    s = Shape("Iris_Curtain_Rail"); s.rod((-.93, 8.655, 1.675), (.93, 8.655, 1.675), .009, BRASS, 8); s.emit()
    # the small cabinet: its drawer out, papers, photographs, a bible in it; the lamp
    s = Shape("Iris_Cabinet"); x, y = -1.285, 6.02
    s.box((x + .22, y, .33), (.42, .54, .62), OAK, ch=.006); s.box((x + .225, y, .655), (.46, .58, .028), shade(OAK, 1.12), ch=.006); s.box((x + .44, y, .22), (.018, .48, .34), shade(OAK, 1.10), ch=.004); s.lathe([(0, 0), (.014, 0), (.011, .012), (.018, .022), (0, .028)], BRASS, 10, 'x', (x + .449, y + .19, .30))
    s.box((x + .435, y, .505), (.008, .47, .17), (.10, .07, .05, 1), ch=0)
    s.box((x + .62, y, .505), (.018, .48, .17), shade(OAK, 1.15), ch=.004)
    for k in (-1, 1): s.box((x + .52, y + k * .215, .495), (.19, .012, .12), OAK_DK, ch=0)
    s.box((x + .52, y, .438), (.19, .42, .008), OAK_DK, ch=0); s.lathe([(0, 0), (.014, 0), (.011, .012), (.018, .022), (0, .028)], BRASS, 10, 'x', (x + .629, y, .51))
    s.box((x + .53, y - .10, .475), (.14, .19, .035), (.13, .10, .09, 1), yaw=6, ch=.004)
    for i in range(6): s.box((x + .52 + .01 * (i % 2), y + .10 + .012 * (i % 3), .446 + .008 * i), (.13, .18, .006), ((.80, .74, .60, 1), (.70, .64, .52, 1), (.40, .38, .35, 1))[i % 3], yaw=-12 + 9 * i, ch=0)
    lamp(s, x + .20, y + .10, .669, h=.44, body=(.46, .28, .18, 1), paper=(.80, .66, .42, 1), r=.13, kind='jug'); s.box((x + .30, y - .16, .678), (.11, .15, .016), (.24, .28, .32, 1), yaw=20, ch=.002); s.emit()
    # the closet, and photographs on its side
    s = Shape("Iris_Closet"); s.prism([(.72, 0), (1.288, 0), (1.288, 1.60), (1.25, 1.84), (1.10, 2.04), (.72, 2.04)], .80, OAK, 'y', (0, 5.82, 0))
    for i in (0, 1): s.box((.709, 5.63 + .385 * i, 1.03), (.022, .37, 1.92), shade(OAK, 1.10), ch=.004); s.box((.698, 5.63 + .385 * i, 1.03), (.006, .27, 1.70), shade(OAK, 1.02), ch=0)
    for y in (5.77, 5.86): s.lathe([(0, 0), (.014, 0), (.011, -.012), (.018, -.022), (0, -.028)], BRASS, 10, 'x', (.699, y, 1.0))
    s.emit()
    s = Shape("Iris_Bedroom_Photos")
    with on_wall(s, 'S', 5.419): photograph(s, -.64 + 1.28 + .30, 1.52, .22, .28, 0, 3, y=0.); photograph(s, .72, 1.40, .20, .25, 10, 4); photograph(s, .94, 1.14, .24, .19, 16, 6)
    s.emit()
    # over the doorway's west side, a blanket pushed back; her work smock on a hook
    s = Shape("Iris_Doorway_Blanket"); C = (.40, .15, .11, 1)
    s.cloth(lambda a, b: (-.66 + .26 * a - .02 * b, 5.325 + .035 * math.sin(a * 17 + b), 1.93 - 1.52 * b), 20, 14, .014, C, paint=lambda a, b: shade((.20, .13, .12, 1) if (b * 9) % 1 < .16 else (.62, .50, .32, 1) if .3 < (b * 9) % 1 < .40 else C, 1 + .15 * math.sin(a * 17)))
    s.rod((-.72, 5.33, 1.945), (.44, 5.33, 1.945), .010, BRASS, 8)
    for k in (-.71, .43): s.box((k, 5.35, 1.945), (.02, .03, .04), BRASS, ch=.003)
    s.emit()
    I.make_garment("Iris_Smock", .64, 5.33, 1.62, '-Y', 'coat', col=(.27, .33, .36, 1), seed=2, name="Iris_Smock")
    s = Shape("Iris_Smock_Hook"); s.box((.64, 5.357, 1.65), (.07, .014, .09), OAK_DK, ch=.003); s.tube([(.64, 5.35, 1.66), (.64, 5.31, 1.655), (.64, 5.30, 1.68)], .006, BRASS, 6); s.emit()


def photo_box(name, x, y, a, open_, seed):
    """a shallow carton of prints stood on edge; or shut, its lid on"""
    s = Shape(name); g = random.Random(seed); C = shade((.50, .36, .22, 1), .9 + .1 * seed); w, d, h = .33, .25, .15
    with s.at((x, y, .512), yaw=a):
        s.box((0, 0, .006), (w, d, .012), C, ch=0)
        for k in (-1, 1): s.box((k * (w / 2 - .005), 0, h / 2), (.010, d, h), C, ch=0); s.box((0, k * (d / 2 - .005), h / 2), (w - .02, .010, h), shade(C, .92), ch=0)
        if not open_: s.box((0, 0, h + .004), (w + .02, d + .02, .008), C, ch=0); [s.box((0, k * (d / 2 + .008), h - .02), (w + .02, .006, .05), shade(C, .95), ch=0) for k in (-1, 1)]; [s.box((k * (w / 2 + .008), 0, h - .02), (.006, d + .02, .05), shade(C, .95), ch=0) for k in (-1, 1)]; s.box((0, 0, h + .009), (.05, d + .02, .003), (.66, .58, .42, 1), ch=0)
        else:
            for i in range(17): s.box((-w / 2 + .025 + .0165 * i, g.uniform(-.008, .008), .09 + g.uniform(-.006, .012)), (.0045, d - .06, .15), ((.80, .75, .62, 1), (.70, .64, .52, 1), (.36, .35, .33, 1), (.84, .80, .70, 1))[g.randrange(4)], pitch=10 + g.uniform(-4, 4), ch=0)
            for k in (-1, 1): s.box((k * (w / 2 + .045), 0, h - .012), (.095, d - .01, .007), shade(C, 1.1), pitch=k * 18, ch=0)
    s.emit()


def front_end(van):
    # under the south window: a daybed with the museum's photographs on it in boxes; beside it a chest with the radio
    s = Shape("Iris_Daybed"); y0, y1 = -.16, .62
    P = [(x, y) for y in [y0 + (y1 - y0) * i / 8 for i in range(9)] for x in (van.section(y - Y0, .07)[3][0],)]
    s.prism(P + [(-x, y) for x, y in P[::-1]], .34, OAK, 'z', (0, 0, .17))
    for i in (-1, 1): s.box((i * .60, y1 + .008, .17), (1.05, .018, .24), shade(OAK, 1.12), ch=.004); s.lathe([(0, 0), (.016, 0), (.012, .012), (.020, .022), (0, .030)], BRASS, 10, 'y', (i * .60, y1 + .017, .22))
    s.emit()
    s = Shape("Iris_Daybed_Cushions")
    for i in (-1, 1): cushion(s, (i * .545, .24, .42), (1.07, .74, .15), VINYL, seed=i + 5, r=.09, crown=.025)
    for x, c, a in ((-.92, (.58, .36, .18, 1), 16), (.88, (.40, .17, .12, 1), -14)):
        with s.at((x, .06, .66), yaw=a, roll=66): cushion(s, (0, 0, 0), (.38, .38, .12), c, seed=int(x * 9), r=.06, crown=.05)
    s.emit()
    for i, (x, y, a, op) in enumerate(((-.42, .30, 6, True), (.02, .24, -8, False), (.42, .30, 12, True))): photo_box(f"Iris_Photo_Box_{i}", x, y, a, op, i)
    s = Shape("Iris_Loose_Photos")
    for i, (x, y, z, a) in enumerate(((-.16, .47, .516, 20), (-.20, .52, .520, -14), (.20, .52, .516, 40), (.03, .24, .678, 12), (.0, .22, .682, -20))):
        with s.at((x, y, z), yaw=a, roll=-90): curling(s, 0, 0, .13, .10, 3 + i * 3, i, pin=(.8, .76, .66, 1))
    s.emit()
    s = Shape("Iris_Chest"); x = -1.285
    s.box((x + .20, 1.34, .39), (.38, 1.10, .74), OAK, ch=.006); s.box((x + .205, 1.34, .775), (.42, 1.14, .028), shade(OAK, 1.12), ch=.006)
    for r in range(3):
        for i in (0, 1): s.box((x + .40, 1.07 + .54 * i, .15 + .235 * r), (.018, .52, .215), shade(OAK, 1.06 + .05 * r), ch=.005); s.tube([(x + .41, 1.02 + .54 * i, .16 + .235 * r), (x + .44, 1.025 + .54 * i, .155 + .235 * r), (x + .44, 1.115 + .54 * i, .155 + .235 * r), (x + .41, 1.12 + .54 * i, .16 + .235 * r)], .006, BRASS, 6)
    s.emit()
    s = Shape("Iris_Radio")                                             # a wooden set with a round-shouldered top
    with s.at((x + .19, 1.62, .789), yaw=90):
        s.prism([(-.20, 0), (.20, 0), (.20, .16), (.17, .21), (.10, .235), (-.10, .235), (-.17, .21), (-.20, .16)], .17, (.36, .20, .11, 1), 'y'); s.box((-.06, -.088, .125), (.20, .006, .15), (.58, .46, .28, 1), ch=0)
        for i in range(6): s.box((-.06 - .085 + .034 * i, -.093, .125), (.010, .008, .15), (.30, .17, .10, 1), ch=0)
        s.box((.115, -.089, .165), (.09, .006, .05), (.84, .74, .50, 1), ch=0); [s.lathe([(0, -.03), (.018, -.028), (.020, 0)], (.20, .13, .09, 1), 12, 'y', (.09 + .05 * i, -.086, .07)) for i in (0, 1)]
    s.emit()
    s = Shape("Iris_Chest_Things")
    s.lathe([(0, 0), (.05, 0), (.075, .06), (.07, .14), (.035, .19), (.032, .22), (.042, .235), (.036, .236), (.026, .22), (0, .2)], (.40, .22, .15, 1), 20, c=(x + .18, 1.05, .789))
    for i in range(9): a = i * .7; p = (x + .18 + .10 * math.cos(a), 1.05 + .10 * math.sin(a), 1.20 + .05 * math.sin(i * 2.3)); s.tube([(x + .18, 1.05, 1.0), ((x + .18 + p[0]) / 2, (1.05 + p[1]) / 2, 1.13), p], .003, (.50, .42, .26, 1), 4); s.lump(p, .017, ((.62, .44, .22, 1), (.56, .30, .18, 1), (.66, .58, .40, 1))[i % 3], k=1.2, noise=.3, seed=i, n=7, m=5)
    s.lathe([(0, 0), (.06, 0), (.065, .012), (0, .012)], (.60, .44, .28, 1), 18, c=(x + .28, 1.32, .789)); [s.tube([(x + .28 + .03 * math.cos(b) * (1 + .1 * i), 1.32 + .03 * math.sin(b) * (1 + .1 * i), .806 + .006 * i) for b in [6.2832 * j / 14 for j in range(14)]], .004, ((.30, .46, .46, 1), (.62, .60, .54, 1))[i % 2], 5, loop=True) for i in range(3)]; s.emit()
    s = Shape("Iris_Couch_Blind")
    with s.at((x, 1.37, 0), yaw=90): blinds(s, 1.26, 1.02, 1.60, .26, tilt=30, at=-.055)
    s.emit()
    # behind the door: her straw hat and a broom
    s = Shape("Iris_Hat_And_Broom")
    with s.at((1.285, 1.62, 1.50), yaw=-90): s.lathe([(0, -.13), (.07, -.128), (.095, -.10), (.10, -.035), (.20, -.02), (.21, -.012), (.10, -.025), (0, -.03)], (.68, .54, .32, 1), 26, 'y'); s.lathe([(.101, -.065), (.105, -.065), (.105, -.037), (.101, -.037)], (.40, .18, .12, 1), 24, 'y', loop=True); s.rod((0, 0, .06), (0, -.05, .07), .006, BRASS, 6)
    with s.at((1.17, 1.90, 0), pitch=3): s.rod((0, 0, .30), (0, 0, 1.40), .012, (.58, .42, .24, 1), 8); s.loft([[(a * k * .03, b * k * .11, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, k in ((.005, 1.25), (.14, 1.05), (.26, .55), (.33, .3))], (.62, .50, .26, 1)); [s.rod((-.028, 0, z), (.028, 0, z), .010, (.50, .16, .12, 1), 6) for z in (.20, .23)]
    s.emit()


def outside_her_door():
    s = Shape("Iris_Porch"); steps(s, 1.36, 1.0, G, -.03, w=.95, n=2, deck=.95, tread=.30, seed=3); s.emit()
    s = Shape("Iris_Awning"); awning(s, 1.36, 3.20, -.15, 3.35, 2.02, 1.72, G, seed=2); s.emit()
    s = Shape("Wind_Chime"); x, y, z = 3.12, 2.75, 1.56
    s.rod((x, y, z), (x, y, z + .18), .005, OAK_DK, 5); s.lathe([(0, 0), (.085, 0), (.085, .016), (0, .020)], OAK, 16, c=(x, y, z - .02))
    for i in range(6): a = i * 1.0472; h = .34 + .045 * i; s.rod((x + .062 * math.cos(a), y + .062 * math.sin(a), z - .02), (x + .066 * math.cos(a), y + .066 * math.sin(a), z - .07), .003, OAK_DK, 4); s.lathe([(.008, 0), (.0115, 0), (.0115, h), (.008, h)], shade(STEEL, .9 + .05 * i), 10, c=(x + .066 * math.cos(a), y + .066 * math.sin(a), z - .07 - h), loop=True)
    s.rod((x, y, z - .02), (x, y, z - .50), .003, OAK_DK, 4); s.lathe([(0, 0), (.032, 0), (.032, .014), (0, .014)], OAK, 12, c=(x, y, z - .30)); s.prism([(-.04, 0), (.04, 0), (.05, -.10), (0, -.13), (-.05, -.10)], .008, (.54, .36, .2, 1), 'y', (x, y, z - .50)); s.emit()
    s = Shape("Iris_Yard")                                              # a pail, pots, a tin chair, the water barrel, a crate
    s.lathe([(0, 0), (.13, 0), (.165, .29), (.175, .30), (.165, .305), (.155, .29), (.12, .02), (0, .02)], (.56, .57, .58, 1), 24, c=(1.80, .02, G)); s.tube([(1.80 + .17 * math.cos(a), .02, G + .29 + .17 * math.sin(a) * .5 - .1 * math.sin(a)) for a in [math.pi * i / 8 for i in range(9)]], .005, STEEL, 5)
    s.lathe([(0, 0), (.27, 0), (.285, .02), (.285, .28), (.295, .30), (.285, .32), (.285, .58), (.295, .60), (.285, .62), (.285, .87), (.29, .89), (.26, .89), (.26, .84), (0, .84)], (.36, .42, .42, 1), 26, c=(1.75, 5.2, G)); s.tube([(2.03, 5.2, G + .14), (2.10, 5.2, G + .14), (2.11, 5.2, G + .10)], .013, BRASS, 7)
    with s.at((2.45, 3.0, G), yaw=-96): folding_chair(s, (.40, .30, .20, 1), (.44, .20, .13, 1))
    for i in range(5): s.box((2.15 + .0, 4.25, G + .03 + .075 * i), (.46, .40, .055), shade((.52, .38, .24, 1), .85 + .06 * i), ch=.004)
    for a in (-.215, .215):
        for b in (-.185, .185): s.box((2.15 + a, 4.25 + b, G + .18), (.035, .035, .36), (.40, .28, .18, 1), ch=0)
    s.emit()
    for i, (x, y, z, r, h) in enumerate(((1.62, .40, -.012, .10, .17), (2.12, 1.62, -.012, .09, .15), (2.15, 4.25, G + .36, .12, .19), (1.78, 2.35, G, .14, .24))):
        K.pot(f"Porch_Pot_{i}", x, y, z, r, h, CLAY if i != 2 else (.44, .48, .44, 1))
        if i % 2 == 0: K.plant(f"Porch_Plant_{i}", x, y, z + h - .02, h=.30, r=.18, n=40, leaf_l=.09, leaf_w=.03, col=(.34, .42, .26, 1), seed=i + 3)
        else: s = Shape(f"Porch_Cactus_{i}"); prickly(s, x, y, z + h - .03, .34, seed=i); s.emit()


# ---------------------------------------------------------------- the neighbours
def neighbour(name, x, y, yaw, col, band, L=6.6, W=1.18, door=.42, seed=0, cloth=(.66, .56, .40, 1), hitch='S', extra=()):
    H = [dict(side='E', c=L * door, w=.70, z0=0., z1=1.76, pane=False), dict(side='E', c=L * door - 1.35, w=.90, z0=.98, z1=1.52, cloth=cloth), dict(side='E', c=L * door + 1.45, w=1.2, z0=.98, z1=1.52, cloth=cloth), dict(side='W', c=L * .28, w=1.0, z0=.98, z1=1.52, cloth=cloth), dict(side='W', c=L * .70, w=1.2, z0=.98, z1=1.52, cloth=cloth), dict(side='N', c=0, w=1.1, z0=.98, z1=1.52, cloth=cloth), dict(side='S', c=0, w=1.1, z0=.92, z1=1.52, cloth=cloth)]
    v = Van(W, L, 2.22, zs=1.58, E=.46, p=3.6, q=3.0, holes=H, ribs=1.5); s, f, p = shapes(name + "_Body", name + "_Frames", name + "_Panes")
    r = lambda k, y, z: shade(band if .40 < z < .86 else col, .90 + .14 * noise(y * .7 + seed, z * 1.6, 3) - (.16 if z < 0 else 0))
    with s.at((x, y, 0), yaw=yaw):
        with f.at((x, y, 0), yaw=yaw):
            with p.at((x, y, 0), yaw=yaw): v.skin(s, r, glass=p, frame=f, fcol=shade(ALU_DK, 1.1), rivets=False)
            v.leaf(f, H[0], 0, shade(col, 1.06)); s.box((0, L / 2, 2.235), (.42, .50, .10), shade(col, .8), ch=.02); s.rod((W * .5, L * .8, 2.1), (W * .5, L * .8, 2.52), .035, (.40, .38, .36, 1), 10); s.lathe([(.02, .0), (.07, .02), (.0, .09)], (.40, .38, .36, 1), 12, c=(W * .5, L * .8, 2.53))
            v.under(s, G, axles=((.5, 1),) if L < 6 else ((.5, 2),), r=.32, hitch=hitch)
            steps(s, W + .02, L * door, G, -.04, w=.80, n=2, deck=0., tread=.26, seed=seed)
            for fn in extra: fn(s, v)
    s.emit(); f.emit(); p.emit()
    return v


def brick(s, x, y, z, yaw=0., k=1., w=.42): s.box((x, y, z + .10), (w, .27, .19), shade(ADOBE, k), yaw=yaw, ch=.014)


def devins():
    v = neighbour("Devin", -7.6, 14.2, 0, (.58, .54, .44, 1), (.34, .43, .40, 1), L=6.8, seed=1, cloth=(.50, .36, .24, 1))
    X, y0 = -7.6 + 1.18, 14.2
    s = Shape("Devin_Boards"); g = random.Random(4)                     # what he has nailed up so far
    for i in range(6): u = y0 + .75 + .30 * i; h = g.uniform(1.5, 2.1); s.box((X + .035, u, G + .30 + h / 2), (.045, .25, h), shade((.50, .35, .21, 1), g.uniform(.75, 1.2)), roll=g.uniform(-3, 3), ch=.004)
    for z in (.10, .80, 1.35): s.box((X + .085, y0 + 1.45, G + .62 + z), (.045, 1.95, .14), shade((.44, .30, .18, 1), g.uniform(.85, 1.15)), roll=g.uniform(-2, 2), ch=.004)
    for i in range(3): s.bar((X + 1.05, y0 + .75 + .75 * i, G), (X + .08, y0 + .70 + .75 * i, G + 1.72), .09, .06, (.46, .32, .19, 1)); s.box((X + 1.08, y0 + .75 + .75 * i, G + .04), (.12, .12, .16), OAK_DK, roll=5, ch=.004)
    for i in range(4): s.box((X + .020, y0 + 4.50 + .30 * i, G + 1.25), (.045, .24, 1.15), shade((.50, .35, .21, 1), g.uniform(.75, 1.2)), roll=g.uniform(-4, 4), ch=.004)
    s.emit()
    s = Shape("Devin_Adobe")                                           # the wall of blocks going up before the north half
    for r in range(5):
        for i in range(8 - r - (r > 2)): brick(s, X + .55 + .012 * g.uniform(-1, 1), y0 + 3.85 + .435 * i + .21 * (r % 2), G + .20 * r - .01, 90 + g.uniform(-1.5, 1.5), g.uniform(.82, 1.15))
    for i in range(14): brick(s, X + 1.6 + .46 * (i % 4) + g.uniform(-.03, .03), y0 + 5.6 + .30 * (i // 4 % 2), G + .19 * (i // 8) - .01, g.uniform(-4, 4), g.uniform(.82, 1.15))
    for i in range(5): brick(s, X + 1.3 + g.uniform(-.4, 1.4), y0 + 4.2 + g.uniform(-.5, .8), G - .02, g.uniform(0, 180), g.uniform(.8, 1.1))
    s.emit()
    s = Shape("Devin_Works"); x, y = X + 2.3, y0 + 3.2; M = (.40, .29, .21, 1)
    for k in (-1, 1): s.box((x, y + k * .42, G + .13), (1.5, .04, .26), OAK_DK, ch=.004); s.box((x + k * .75, y, G + .13), (.04, .88, .26), OAK_DK, ch=.004)
    s.box((x, y, G + .03), (1.46, .82, .06), OAK_DK, ch=0); s.lump((x - .15, y, G + .10), .52, M, k=.32, noise=.35, seed=3, n=12, m=6, floor=G + .05); s.lump((x + .40, y + .1, G + .08), .28, shade(M, .85), k=.35, noise=.4, seed=6, n=10, m=5, floor=G + .05)
    s.rod((x + .2, y - .1, G + .16), (x + 1.2, y - .75, G + 1.05), .016, (.56, .42, .26, 1), 8); s.box((x + .12, y - .05, G + .12), (.22, .17, .02), (.42, .42, .44, 1), yaw=-35, pitch=20, ch=.002)
    for q in (-.62, .62):                                             # sawhorses with a plank across, his hammer and nails on it
        for k in (-1, 1): s.bar((X + 1.7, y0 + 1.3 + q + k * .05, G + .76), (X + 1.7 - .26, y0 + 1.3 + q + k * .05, G), .06, .035, OAK); s.bar((X + 1.7, y0 + 1.3 + q + k * .05, G + .76), (X + 1.7 + .26, y0 + 1.3 + q + k * .05, G), .06, .035, OAK)
        s.box((X + 1.7, y0 + 1.3 + q, G + .77), (.62, .09, .07), OAK, ch=.004)
    for i in range(2): s.box((X + 1.58 + .24 * i, y0 + 1.35 + .1 * i, G + .825), (.21, 2.1, .035), shade((.54, .38, .23, 1), .95 + .12 * i), yaw=2 * i, ch=.004)
    s.rod((X + 1.62, y0 + 1.0, G + .862), (X + 1.75, y0 + 1.27, G + .862), .013, (.60, .44, .26, 1), 7); s.box((X + 1.757, y0 + 1.285, G + .866), (.12, .032, .032), (.30, .30, .32, 1), yaw=-26, ch=.004); s.lathe([(0, 0), (.055, 0), (.06, .09), (.056, .09), (.05, .012), (0, .012)], (.50, .50, .48, 1), 16, c=(X + 1.6, y0 + 1.75, G + .843))
    for i in range(7): s.box((X + 3.35 + .19 * (i % 4) * .88, y0 + 1.2 - .19 * (i % 4) * .47, G + .03 + .045 * (i // 4)), (2.8 - .3 * (i % 3), .15, .04), shade((.52, .37, .23, 1), g.uniform(.8, 1.15)), yaw=62 + g.uniform(-1, 1) + 4 * (i // 4), ch=.004)
    # a barrow
    with s.at((X + 3.0, y0 + 5.0, G), yaw=150):
        s.loft([[(a, b, z) for a, b in ((-.32, -.24), (.36, -.24), (.36, .24), (-.32, .24))] if z < .35 else [(a, b, z) for a, b in ((-.46, -.34), (.56, -.34), (.56, .34), (-.46, .34))] for z in (.30, .56)] + [[(a * .96, b * .95, z) for a, b in ((-.46, -.34), (.56, -.34), (.56, .34), (-.46, .34))] if z > .4 else [(a, b, z) for a, b in ((-.30, -.22), (.34, -.22), (.34, .22), (-.30, .22))] for z in (.555, .32)], (.36, .22, .16, 1)); s.lump((.05, 0, .40), .30, shade(SAND_DK, .9), k=.5, noise=.3, seed=2, n=10, m=5, floor=.33)
        s.wheel((.66, 0, .19), .19, .08, hub=STEEL)
        for k in (-1, 1): s.bar((.72, k * .07, .19), (-.95, k * .29, .44), .035, .035, OAK_DK); s.bar((-.30, k * .22, .30), (-.36, k * .24, .0), .03, .03, STEEL)
    s.emit()


def rafaels():
    v = neighbour("Rafael", 16.4, 17.4, 180, (.62, .57, .47, 1), (.50, .22, .13, 1), L=6.8, seed=2, cloth=(.58, .30, .18, 1))
    s = Shape("Rafael_Roof"); z = 2.26; x, y = 16.4, 13.6
    for i in range(6): s.box((x - .75 + .30 * i, y, z), (.27, 3.0, .035), shade((.48, .34, .21, 1), .85 + .07 * (i % 4)), ch=.004)               # boards to stand on
    for q in (-1.2, 1.2): s.box((x, y + q, z - .035), (1.9, .09, .05), OAK_DK, ch=.004)
    z += .018
    a, b = (x - .10, y - .55), 1.75
    for dx in (-.42, .42): s.bar((a[0] + dx, a[1] - .12, z), (a[0] + dx * .25, a[1] + .22, z + b), .045, .03, (.52, .36, .21, 1))
    s.bar((a[0], a[1] + .95, z), (a[0], a[1] + .24, z + b - .08), .045, .03, (.52, .36, .21, 1)); s.box((a[0], a[1] - .02, z + .652), (.98, .09, .04), (.52, .36, .21, 1), ch=.004)
    with s.at((a[0], a[1] + .015, z + 1.10), roll=-11): s.box((0, 0, 0), (1.15, .032, .88), (.76, .70, .58, 1), ch=.003)
    with s.at((a[0], a[1] - .008, z + 1.10), roll=-11):
        def flat(P, c, n): s.prism([(p * 1.11, q * .84) for p, q in P], .003, c, 'y', (0, -.0022 * n, 0))
        flat([(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)], (.66, .32, .16, 1), 0); flat([(-.5, .15), (.5, .28), (.5, .5), (-.5, .5)], (.34, .24, .36, 1), 1); flat([(-.10, -.16), (-.06, -.16), (.30, .5), (.24, .5)], (.86, .78, .62, 1), 2); flat([(-.5, -.5), (.5, -.5), (.5, -.20), (.1, -.14), (-.2, -.22), (-.5, -.16)], (.22, .14, .14, 1), 3)
    s.box((x + .55, y + .1, z + .22), (.42, .38, .44), (.50, .36, .22, 1), ch=.006)                                # a crate with his pots on it
    for i in range(6): c = ((.52, .20, .13, 1), (.66, .48, .20, 1), (.26, .32, .42, 1), (.72, .68, .58, 1), (.30, .36, .22, 1), (.24, .16, .14, 1))[i]; p = (x + .43 + .12 * (i % 3), y + .02 + .15 * (i // 3)); s.lathe([(0, 0), (.042, 0), (.042, .09), (.036, .09), (.036, .07), (0, .07)], [STEEL, STEEL, STEEL, STEEL, c], 14, c=(*p, z + .44)); s.tube([(p[0] + .040 * math.cos(q), p[1] + .040 * math.sin(q), z + .50 - .03 * abs(math.sin(q * 2 + i))) for q in (0, .5, 1.0)], .008, c, 5)
    for i in range(4): s.rod((x + .50 + .02 * i, y + .22, z + .50), (x + .46 + .05 * i, y + .30 + .02 * i, z + .74), .005, (.62, .46, .26, 1), 5)
    s.emit()
    s = Shape("Rafael_Chair")
    with s.at((15.95, 14.45, z), yaw=12): folding_chair(s, (.42, .29, .18, 1), (.50, .36, .22, 1))
    s.emit()
    s = Shape("Rafael_Ladder"); x = 16.4 - 1.18
    for k in (-.21, .21): s.bar((x - .62, 16.4 + k, G), (x - .02, 16.4 + k, 2.75), .06, .04, (.50, .36, .22, 1), up=(1, 0, 0))
    for i in range(10): t = (i + .7) / 10.6; s.rod((x - .62 + .60 * t, 16.19, G + 3.37 * t), (x - .62 + .60 * t, 16.61, G + 3.37 * t), .018, (.46, .32, .19, 1), 8)
    s.emit()


def the_others():
    def porch(s, v):
        awning(s, v.W, v.W + 1.7, 1.2, 4.6, 1.95, 1.62, G, col=(.34, .42, .44, 1), seed=4)
        with s.at((v.W + .95, 4.0, G), yaw=-80): folding_chair(s)
    neighbour("John", -4.8, 28.0, -90, (.52, .56, .58, 1), (.24, .33, .43, 1), L=6.6, seed=3, cloth=(.62, .60, .54, 1), extra=(porch,))
    neighbour("Neighbour", 22.6, 28.6, 180, (.60, .55, .45, 1), (.36, .40, .28, 1), L=6.2, seed=5, cloth=(.44, .32, .24, 1))
    def line(s, v):                                               # Trini's washing
        for y in (0.4, 6.4): s.rod((4.2, y, G), (4.2, y, 1.35), .04, OAK_DK, 8); s.bar((3.8, y, 1.30), (4.6, y, 1.30), .06, .06, OAK_DK)
        for k in (3.9, 4.5): s.tube([(k, .4 + 6 * t, 1.31 - .16 * math.sin(math.pi * t)) for t in [i / 12 for i in range(13)]], .006, (.6, .58, .52, 1), 4)
        for i, (y, w, h, c) in enumerate(((1.5, .9, 1.1, (.70, .64, .54, 1)), (2.9, .5, .75, (.50, .24, .17, 1)), (3.7, .55, .7, (.34, .42, .44, 1)), (5.0, .8, 1.0, (.68, .60, .46, 1)))): zt = 1.31 - .16 * math.sin(math.pi * (y - .4) / 6); s.cloth(lambda a, b, y=y, w=w, h=h, zt=zt, i=i: (3.9 + .03 * math.sin(a * 11 + i) * b + .22 * b * b, y + (a - .5) * w, zt - h * b), 12, 8, .012, c)
    neighbour("Trini", -10.4, -16.5, 0, (.60, .53, .44, 1), (.46, .27, .25, 1), L=5.8, seed=7, cloth=(.62, .34, .26, 1), extra=(line,))


# ---------------------------------------------------------------- the country round them
def bed(y): return 4.7 + 1.7 * math.sin(y * .085) + (.115 * max(0, min(y, 34) - 12))              # the trail's middle


VANS = ((0, 4.3), (-7.6, 17.6), (16.4, 14.0), (-1.5, 28.0), (22.6, 25.5), (-10.4, -13.6), (9.2, 39))


def lie(x, y):
    r = math.hypot(x - 5, y - 14)
    k = smooth(4, 9, min(max(abs(x - a) - 2, abs(y - b) - 4) for a, b in VANS))
    z = G + k * (.42 * fbm(x * .10, y * .10, 3) - .20 + .05 * noise(x * .8, y * .8, 5))
    d = abs(x - bed(y))
    if -60 < y < 33: z = z * smooth(1.2, 3.2, d) + (G - .05 + .05 * abs(math.sin((x - bed(y)) * 2.6)) * -1 + .06 * noise(x * .3, y * .15, 8)) * (1 - smooth(1.2, 3.2, d))
    w = abs(y - .22 * x + 58 + 5 * math.sin(x * .05))                                               # a dry wash south of them
    z -= 1.1 * smooth(5, 1.5, w) * smooth(26, 34, r)
    z += (.8 * fbm(x * .03, y * .03, 12) - .3) * smooth(40, 90, r)
    road = abs(y + 96)
    if road < 14 and r < 400: z = z * smooth(4.5, 12, road) + (G + .15) * (1 - smooth(4.5, 12, road))
    f = smooth(170, 300, r)
    if f > 0:
        a = math.atan2(y - 14, x - 5)
        z += f * (6 + 62 * ridged(x * .0085, y * .0085, 41) ** 1.2 * (.45 + .55 * noise(a * 1.4 + 9, 1, 6))) * (1 + .5 * smooth(320, 420, r))
    return z


def ground_col(x, y, z, flat):
    r = math.hypot(x - 5, y - 14); k = .86 + .26 * noise(x * .3, y * .3, 14) if r < 70 else .92 + .16 * noise(x * .04, y * .04, 14)
    if z > 7 and r > 150: return shade((.36, .26, .28, 1), k * (1. if flat < .8 else 1.12))
    if abs(y + 96) < 4.2 and r < 400: return shade((.34, .32, .31, 1), k)
    if -60 < y < 33 and abs(x - bed(y)) < 1.5: return shade((.66, .49, .36, 1), k)
    if -96 < y <= -60 and abs(x - bed(-60)) < 1.8: return shade((.66, .49, .36, 1), k)
    m = smooth(.25, .60, fbm(x * .11, y * .11, 21)); return shade(tuple(SAND_DK[i] + (SAND[i] - SAND_DK[i]) * m for i in range(3)) + (1,), k)


def country():
    s = Shape("Desert", 60); R = [.8 + .72 * i for i in range(58)]
    while R[-1] < 415: R.append(R[-1] * 1.058)
    R[-1] = 420.
    polar_ground(s, 5, 14, R, 168, lie, ground_col); s.emit()
    g = random.Random(8); J, S_, D, P, R_ = shapes("Joshua_Trees", "Sage", "Dry_Grass", "Prickly_Pear", "Stones")
    clear = lambda x, y, m=1.0: all(abs(x - a) > (2.6 if b != 39 else 7.6) + m or abs(y - b) > (5.2 if b != 39 else 7.6) + m for a, b in VANS) and (abs(x - bed(y)) > 1.9 + .3 * m or y > 34 or y < -60) and not (1 < x < 4.2 and -1 < y < 7) and not (-6.5 < x < -1.5 and 13 < y < 21) and not (7 < x < 12.6 and 4 < y < 9.6) and not (-4 < x < 3 and 24 < y < 27) and not (abs(x - 9) < 3 and 28 < y < 34)
    for i, (x, y, h) in enumerate(((-4.4, 9.6, 3.6), (10.3, 17.6, 4.4), (-13, 25, 5.0), (25, 14.5, 4.6), (12.8, .5, 3.8), (-12.4, 3, 4.6), (21.5, 36.5, 5.2), (-10, 38, 4.6), (6.5, -9.5, 4.2), (1.2, 21.5, 3.4), (30, 34, 5.0), (-22, 12, 4.8), (22, -10, 4.4), (-4, -26, 4.6))): joshua(J, x, y, lie(x, y) - .05, h, seed=i + 2)
    for i in range(30): a, q = g.uniform(0, 6.28), g.uniform(48, 150); x, y = 5 + q * math.cos(a), 14 + q * math.sin(a); J.tube([(x, y, lie(x, y) - .2), (x + .2, y, lie(x, y) + 2.2)], [.2, .15], (.34, .27, .2, 1), 5); [J.tube([(x + .2, y, lie(x, y) + 2.0), (x + 1.0 * math.cos(b), y + 1.0 * math.sin(b), lie(x, y) + 3.3 + .5 * (j % 2))], [.13, .42], (.36, .40, .27, 1), 6) for j, b in enumerate((.3, 2.3, 4.4))]
    n = 0
    for i in range(900):
        q = 46 * g.random() ** .62; a = g.uniform(0, 6.28); x, y = 5 + q * math.cos(a), 14 + q * math.sin(a)
        if not clear(x, y): continue
        z = lie(x, y); n += 1; near = q < 26; edge = abs(x - bed(y)) < 4.4 and -20 < y < 33
        k = g.random()
        if k < (.50 if edge else .36): sage(S_, x, y, z - .02, g.uniform(.30, .75) if near else g.uniform(.4, .9), col=((.40, .42, .27, 1), (.34, .37, .23, 1), (.46, .44, .30, 1))[i % 3], seed=i, n=11 if near else 6)
        elif k < .80: dry_grass(D, x, y, z - .02, g.uniform(.25, .55), (.66, .53, .32, 1), 14 if near else 8, seed=i)
        elif k < .86 and near: prickly(P, x, y, z, g.uniform(.7, 1.2), seed=i)
        else: boulder(R_, x, y, z, .10 + .32 * g.random() ** 2, shade((.52, .40, .31, 1), g.uniform(.8, 1.15)), seed=i)
        if n > 390: break
    for i in range(70):                                              # stones set along the trail
        y = -2 + .52 * i; y += g.uniform(-.1, .1)
        for k in (-1, 1):
            x = bed(y) + k * (2.0 + g.uniform(-.08, .12))
            if (k < 0 and -1 < y < 7.5) or (k > 0 and 4.5 < y < 9.4) or y > 32: continue
            boulder(R_, x, y, lie(x, y) - .02, g.uniform(.10, .20), shade((.56, .43, .33, 1), g.uniform(.8, 1.15)), seed=i * 2 + k, k=.8)
    for q in (J, S_, D, P, R_): q.emit()
    # the blocks by the trail, stacked in an angle to dry, some down
    s = Shape("Trail_Adobe"); X, Y = 8.6, 5.4
    for r in range(5):
        for i in range(6 - (r > 2) * 2): brick(s, X + .435 * i + .21 * (r % 2), Y + 2.2 + g.uniform(-.012, .012), G + .20 * r - .02, g.uniform(-1.5, 1.5), g.uniform(.80, 1.18))
    for r in range(4):
        for i in range(4 - (r > 2)): brick(s, X + 2.9 + g.uniform(-.012, .012), Y + .35 + .435 * i + .21 * (r % 2), G + .20 * r - .02, 90 + g.uniform(-1.5, 1.5), g.uniform(.80, 1.18))
    for i, (x, y, a) in enumerate(((8.1, 6.9, 20), (8.55, 6.35, 75), (9.4, 6.2, -12), (9.9, 6.55, 40), (7.95, 5.7, 8), (10.6, 5.2, 60), (9.0, 5.3, -35))): brick(s, x, y, lie(x, y) - .02, a, g.uniform(.8, 1.15))
    brick(s, 9.55, 6.32, lie(9.5, 6.3) + .165, 15, .95); s.rod((9.0, 4.75, G + .03), (9.45, 4.62, G + .03), .018, (.56, .40, .24, 1), 8); s.box((8.97, 4.76, G + .05), (.06, .16, .06), (.30, .30, .32, 1), yaw=-14, ch=.006)
    s.box((10.4, 8.6, G + .06), (1.4, .45, .10), OAK_DK, ch=.004); s.emit()
    # poles and wires along the east side of the trail and out along the road; the windpump and its tank
    s = Shape("Wires"); W = (.32, .24, .17, 1); top = {}
    def pole(x, y, h=7.4, along=0):
        z = lie(x, y); s.lathe([(.13, -.3), (.12, 0), (.085, h)], W, 10, c=(x, y, z)); c, d = math.cos(math.radians(along)), math.sin(math.radians(along)); s.box((x, y, z + h - .45), (1.7, .10, .12), W, yaw=along, ch=.004)
        for k in (-.75, -.35, .35, .75): s.lathe([(0, 0), (.025, 0), (.04, .05), (.03, .09), (0, .10)], (.40, .48, .46, 1), 8, c=(x + k * c, y + k * d, z + h - .39))
        return [(x + k * c, y + k * d, z + h - .30) for k in (-.75, .75)]
    A = [pole(13.4, y) for y in (-52, -22, 6.5)] + [pole(18.2, 31.0)]; B = [pole(x, -88, 7.8, 90) for x in (-116, -72, -28, 13.4, 58, 102, 146)]
    for run in (A, B, [B[3], A[0]]):
        for p, q in zip(run, run[1:]):
            for k in (0, 1): s.tube([tuple(p[k][j] + (q[k][j] - p[k][j]) * t - (1.0 * math.sin(math.pi * t) if j == 2 else 0) for j in range(3)) for t in [i / 10 for i in range(11)]], .012 if run is A else .03, (.16, .15, .15, 1), 4)
    s.emit()
    s = Shape("Windpump"); x, y = -38, 44; z = lie(x, y); T = (.46, .40, .34, 1)
    for i in range(4): a = math.pi / 4 + i * math.pi / 2; s.bar((x + 1.6 * math.cos(a), y + 1.6 * math.sin(a), z - .1), (x + .25 * math.cos(a), y + .25 * math.sin(a), z + 9), .10, .10, T)
    for q in range(5):
        r = 1.6 - 1.35 * (q + .5) / 5; h = 9 * (q + .5) / 5
        for i in range(4): a, b = math.pi / 4 + i * math.pi / 2, math.pi / 4 + (i + 1) * math.pi / 2; s.bar((x + r * math.cos(a), y + r * math.sin(a), z + h), (x + r * math.cos(b), y + r * math.sin(b), z + h), .06, .06, T); s.bar((x + r * math.cos(a), y + r * math.sin(a), z + h), (x + (r - .25) * math.cos(b), y + (r - .25) * math.sin(b), z + h + 1.7), .03, .03, T)
    with s.at((x, y, z + 9.3), yaw=35):
        s.box((0, .2, 0), (.3, 1.0, .3), T, ch=.03); s.bar((0, .5, 0), (0, 3.0, .1), .06, .06, T); s.prism([(2.2, -.35), (3.2, -.6), (3.2, .8), (2.2, .5)], .03, (.56, .50, .42, 1), 'x')
        for i in range(16):
            with s.at((0, -.45, 0), pitch=i * 22.5): s.prism([(-.10, .45), (.10, .45), (.22, 1.55), (-.16, 1.55)], .03, shade((.60, .56, .50, 1), .85 + .1 * (i % 3)), 'y')
        s.tube([(1.45 * math.cos(6.2832 * i / 24), -.45, 1.45 * math.sin(6.2832 * i / 24)) for i in range(24)], .03, T, 5, loop=True)
    s.lathe([(0, 0), (2.3, 0), (2.35, .1), (2.35, 1.9), (2.42, 1.95), (2.3, 1.95), (2.25, 1.6), (0, 1.6)], (.48, .42, .36, 1), 28, c=(x + 5.4, y - 1.5, lie(x + 5.4, y - 1.5) - .1)); s.emit()
    # what goes up out of the ground a long way off, and bends over: her sky smoke
    s = Shape("Missile_Trail"); P = [(-70 + 150 * t ** 1.5, 395, 26 + 235 * t ** .8 - 30 * t * t) for t in [i / 26 for i in range(27)]]
    s.tube(P, [3.4 * (1 - i / 27) ** .8 + .35 + .5 * math.sin(i * 1.7) * (1 - i / 27) for i in range(27)], (.84, .72, .62, 1), 9); s.emit()


# ---------------------------------------------------------------- the museum
MX0, MX1, MY0, MY1, MZ, MH = 3., 15., 34., 44., G + .32, 3.3


def museum():
    IN, PL = (.70, .66, .56, 1), (.40, .29, .19, 1)
    s = Shape("Museum_Plinth"); s.box((9, 39.0, G + .09), (15.02, 13.02, .38), (.48, .35, .26, 1), ch=.03); s.box((9, 32.2, G + .02), (3.0, .64, .38), (.46, .33, .25, 1), ch=.02); s.box((9, 31.85, G - .06), (3.3, .64, .38), (.44, .32, .24, 1), ch=.02); s.emit()
    holes = {'S': [(9., 1.9, 0, 2.45), (5.1, 1.3, 1.0, 2.35), (12.9, 1.3, 1.0, 2.35)], 'W': [(37., 1.4, 1.75, 2.65)], 'E': [(37., 1.4, 1.75, 2.65)]}
    shell("Museum", MX0, MX1, MY0, MY1, MH, IN, holes, t=.45, trimc=(.30, .20, .13, 1), ceil=(.44, .33, .22, 1), skirt=.14, rail=0, crown=False, z=MZ)
    s = Shape("Museum_Adobe"); t = .47                                    # the plaster outside, rounded at its corners and rough
    def face(p, d, L, H_, side):
        q = lambda u, v: (p[0] + d[0] * u + d[1] * (.03 * noise(u * .9, v * .9, side) - .015), p[1] + d[1] * u - d[0] * (.03 * noise(u * .9, v * .9, side) - .015), MZ + v)
        s.panel([(0, -.05), (L, -.05), (L, MH + .15), (0, MH + .15)], q, .06, ADOBE, holes=[[(c - w / 2, max(a, -.04)), (c + w / 2, max(a, -.04)), (c + w / 2, b), (c - w / 2, b)] for c, w, a, b in H_], step=.6, out=(d[1], -d[0], 0), lift=.055, paint=lambda u, v: shade(ADOBE, .86 + .26 * noise(u * .5, v * .7, side + 4) - (.14 if v < .35 else 0)))
    face((MX0 - .45, MY0 - .45), (1, 0), 12.9, [(c - MX0 + .45, w, a, b) for c, w, a, b in holes['S']], 1); face((MX1 + .45, MY0 - .45), (0, 1), 10.9, [(c - MY0 + .45, w, a, b) for c, w, a, b in holes['E']], 2); face((MX1 + .45, MY1 + .45), (-1, 0), 12.9, [], 3); face((MX0 - .45, MY1 + .45), (0, -1), 10.9, [(MY1 + .45 - c, w, a, b) for c, w, a, b in holes['W']], 4)
    for x, y in ((MX0 - .47, MY0 - .47), (MX1 + .47, MY0 - .47), (MX0 - .47, MY1 + .47), (MX1 + .47, MY1 + .47)): s.lathe([(.30, -.10), (.24, .5), (.16, 1.6), (.12, MH + .1)], ADOBE, 12, c=(x, y, MZ))
    s.emit()
    WD = (.30, .20, .13, 1)
    for i, (c, w, z0, z1) in enumerate(holes['S'][1:]): I.make_deep_window(f"Museum_Win_S{i}", c, MY0 - .22, '+Y', w=w, h=z1 - z0, z_mid=MZ + (z0 + z1) / 2, wall_t=.45, units=2, col=WD, glass=False)
    for sd, x, o in (('W', MX0 - .22, '+X'), ('E', MX1 + .22, '-X')): I.make_deep_window(f"Museum_Win_{sd}", x, 37., o, w=1.4, h=.90, z_mid=MZ + 2.2, wall_t=.45, units=2, col=WD, glass=False)
    s = Shape("Museum_Door")                                             # two leaves folded back against the wall, boards and iron straps
    for k in (-1, 1):
        with s.at((9 + k * .96, MY0 - .56, MZ), yaw=-k * 8):
            for i in range(5): s.box((k * (.10 + .19 * i), 0, 1.22), (.182, .05, 2.42), shade((.36, .24, .15, 1), .85 + .08 * ((i * 3) % 4)), ch=.005)
            for z in (.35, 1.2, 2.05): s.box((k * .48, -.032, z), (.94, .018, .13), shade((.36, .24, .15, 1), .8), ch=.004); s.box((k * .30, -.045, z), (.56, .008, .045), BLACK, ch=.002)
            s.tube([(k * .86, -.03, 1.06), (k * .86, -.085, 1.08), (k * .86, -.085, 1.24), (k * .86, -.03, 1.26)], .010, BLACK, 7)
    for k in (-1, 1): s.box((9 + k * .97, MY0 - .22, MZ + 1.22), (.07, .48, 2.46), WD, ch=.006)
    s.box((9, MY0 - .28, MZ + 2.545), (2.7, .64, .22), (.32, .21, .13, 1), ch=.02); s.box((9, MY0 - .2, MZ + .005), (1.88, .55, .03), (.36, .26, .17, 1), ch=.004); s.emit()
    roof(WD); inside(IN, PL, WD); leanto()


def roof(WD):
    """a hipped roof of tin sheets, none quite matching; a glazed cupola on it; under its eaves a porch on posts"""
    z0, z1 = MZ + MH + .05, MZ + MH + 2.35; cx, cy = 9., 39.; X, Y, a = 7.5, 6.5, 1.55
    s = Shape("Museum_Roof"); g = random.Random(5); TIN = ((.46, .44, .42, 1), (.52, .50, .47, 1), (.40, .30, .24, 1), (.50, .38, .29, 1), (.44, .46, .46, 1))
    for k in range(4):
        W, D = (X, Y) if k % 2 == 0 else (Y, X)
        with s.at((cx, cy, 0), yaw=90 * k):                              # this side's eave toward -y
            n = 11
            for i in range(n):
                u0, u1 = -W + 2 * W * i / n, -W + 2 * W * (i + 1) / n
                for r in range(3):
                    t0, t1 = r / 3, (r + 1) / 3 + .02
                    P = lambda u, t: (max(-(W + (a - W) * t), min(W + (a - W) * t, u)), -(D + (a - D) * t), z0 + (z1 - z0) * t)
                    q = [P(u0, t0), P(u1, t0), P(u1, t1), P(u0, t1)]
                    if abs(q[2][0] - q[3][0]) < .03 and abs(q[1][0] - q[0][0]) < .03: continue
                    c = shade(TIN[(i * 3 + r * 2 + k * 5 + g.randrange(2)) % 5], g.uniform(.88, 1.1)); d = .02 * (3 - r) + g.uniform(0, .008)
                    s.add([(p[0], p[1], p[2] + d) for p in q] + [(p[0], p[1], p[2] + d - .035) for p in q], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[j, j + 4, (j + 1) % 4 + 4, (j + 1) % 4] for j in range(4)], c)
                if abs(u0) < W * .97: t = min(.98, (W - abs(u0)) / (W - a)) if abs(u0) > a else .98; s.bar((u0, -D, z0 + .08), (u0, -(D + (a - D) * t), z0 + (z1 - z0) * t + .04), .04, .035, (.44, .42, .40, 1))
            s.bar((-W, -D, z0 + .09), (-a, -a, z1 + .06), .16, .04, (.40, .38, .36, 1)); s.box((0, -D + .02, z0 - .06), (2 * W, .05, .20), shade(WD, 1.1), ch=.005)
    s.emit()
    s = Shape("Museum_Eaves")                                           # the soffit, rafter tails, and the porch's posts and rail
    for x0, x1, y0, y1 in ((cx - X, cx + X, cy - Y, MY0 - .4), (cx - X, cx + X, MY1 + .4, cy + Y), (cx - X, MX0 - .4, MY0 - .4, MY1 + .4), (MX1 + .4, cx + X, MY0 - .4, MY1 + .4)): s.box(((x0 + x1) / 2, (y0 + y1) / 2, z0 - .02), (x1 - x0, y1 - y0, .04), (.40, .29, .19, 1), ch=0)
    for i in range(18): s.box((cx - X + .3 + (2 * X - .6) * i / 17, cy - Y + .72, z0 - .10), (.08, 1.3, .12), shade(WD, .95 + .1 * (i % 3)), ch=.004)
    for i in range(7): s.rod((3.7 + 1.767 * i, MY0 - .95, z0 - .42), (3.7 + 1.767 * i, MY0 - .4, z0 - .42), .09, shade(WD, 1.05), 10)
    P = [cx - X + .18, 4.6, 7.2, 10.8, 13.4, cx + X - .18]; y = cy - Y + .18
    for i, x in enumerate(P):
        s.box((x, y, (MZ - .02 + z0 - .10) / 2), (.13, .13, z0 - .10 - MZ), shade(WD, 1.05 + .08 * (i % 2)), ch=.008); s.box((x, y, MZ + .06), (.22, .22, .16), shade(WD, .9), ch=.01)
        for k in (-1, 1): s.bar((x + k * .05, y, z0 - .55), (x + k * .48, y, z0 - .14), .07, .07, WD)
    s.box((cx, y, z0 - .16), (2 * X - .3, .12, .14), WD, ch=.006)
    for a_, b in ((P[0], P[1]), (P[1], P[2]), (P[3], P[4]), (P[4], P[5])):
        for z in (.18, .88): s.box(((a_ + b) / 2, y, MZ + z), (b - a_ - .12, .06, .07), WD, ch=.005)
        n = int((b - a_) / .17)
        for i in range(1, n): s.box((a_ + (b - a_) * i / n, y, MZ + .53), (.035, .035, .66), shade(WD, 1.1), ch=.003)
    s.box((cx, (cy - Y + MY0 - .45) / 2, MZ - .012), (2 * X, MY0 - .45 - cy + Y, .024), (.44, .32, .21, 1), ch=0)
    for i in range(12): s.box((cx, cy - Y + .07 + .1455 * i * .92, MZ + .012), (2 * X - .02, .128, .024), shade((.44, .32, .21, 1), .85 + .08 * ((i * 5) % 4)), ch=.003)
    s.emit()
    s = Shape("Museum_Porch_Things")
    I_ = (("bench", 5.0), ("bench2", 13.0))
    for n, x in I_:
        s.box((x, MY0 - .82, MZ + .47), (1.5, .36, .045), (.46, .33, .21, 1), ch=.006); s.box((x, MY0 - .66, MZ + .80), (1.5, .03, .22), (.46, .33, .21, 1), roll=-6, ch=.006)
        for k in (-.65, .65): s.box((x + k, MY0 - .82, MZ + .24), (.06, .34, .43), WD, ch=.004); s.box((x + k, MY0 - .655, MZ + .70), (.05, .04, .46), WD, roll=-6, ch=.004)
    for x in (7.2, 10.8):                                               # lanterns on the two middle posts
        s.tube([(x, y - .07, z0 - .62), (x, y - .26, z0 - .60), (x, y - .26, z0 - .68)], .009, BLACK, 6); s.lathe([(0, 0), (.075, 0), (.075, .02), (.065, .025), (.065, .17), (.085, .18), (.03, .25), (.0, .26)], [BLACK, BLACK, BLACK, (.90, .70, .36, 1), BLACK, BLACK, BLACK], 10, c=(x, y - .26, z0 - .94))
    s.emit()
    s = Shape("Museum_Cupola"); r, z = 1.45, z1 - .40; H = 1.90
    for i in range(8):
        a0, a1 = [math.pi / 8 + math.pi / 4 * (i + k) for k in (0, 1)]; p, q = (cx + r * math.cos(a0), cy + r * math.sin(a0)), (cx + r * math.cos(a1), cy + r * math.sin(a1)); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); w = math.dist(p, q); yaw = math.degrees((a0 + a1) / 2) + 90
        s.box((p[0], p[1], z + H / 2), (.12, .12, H), WD, yaw=math.degrees(a0), ch=.01)
        with s.at((m[0], m[1], z), yaw=yaw):
            s.box((0, 0, .32), (w, .09, .64), shade((.46, .33, .21, 1), .9 + .1 * (i % 2)), ch=.005)
            for zz in (.66, H - .06): s.box((0, -.0, zz), (w, .12, .08), WD, ch=.005)
            s.box((0, .02, .66 + (H - .72) / 2), (w - .1, .02, H - .74), (.76, .60, .34, 1), ch=0); s.box((0, -.02, .66 + (H - .72) / 2), (.04, .05, H - .74), WD, ch=.003); s.box((0, -.02, 1.24), (w - .1, .045, .035), WD, ch=.003)
        P0, P1 = (cx + (r + .42) * math.cos(a0), cy + (r + .42) * math.sin(a0), z + H - .18), (cx + (r + .42) * math.cos(a1), cy + (r + .42) * math.sin(a1), z + H - .18); T = (cx, cy, z + H + .85)
        s.add([P0, P1, T, (P0[0], P0[1], P0[2] - .05), (P1[0], P1[1], P1[2] - .05), (cx, cy, T[2] - .06)], [[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]], shade(TIN[i % 5], 1.02)); s.bar(P0, T, .06, .03, (.40, .38, .36, 1))
    s.lathe([(0, .0), (.10, .0), (.06, .12), (.03, .16), (.05, .22), (.0, .30)], (.42, .40, .38, 1), 12, c=(cx, cy, z + H + .80)); s.emit()


def leanto():
    """where he cut corners: a shed of odd boards against the east side"""
    s = Shape("Museum_LeanTo"); g = random.Random(6); x0, x1, y0, y1 = 15.5, 18.6, 38.2, 43.6
    for i in range(18): s.box((x1, y0 + .15 + .30 * i, G + 1.02), (.035, .28, 2.1 - g.uniform(0, .12)), shade((.44, .33, .23, 1), g.uniform(.65, 1.2)), roll=g.uniform(-1.6, 1.6), ch=.003)
    for y in (y0, y1):
        for i in range(10): h = 2.62 - .055 * i; s.box((x0 + .17 + .31 * i, y, G + h / 2), (.29, .035, h - g.uniform(0, .1)), shade((.44, .33, .23, 1), g.uniform(.65, 1.2)), pitch=g.uniform(-1.6, 1.6), ch=.003)
    for i in range(6): s.box(((x0 + x1) / 2 + .1, y0 + .4 + .95 * i, G + 2.44), (3.7, .98, .03), shade(((.50, .48, .45, 1), (.44, .32, .24, 1), (.40, .42, .42, 1))[i % 3], g.uniform(.85, 1.1)), pitch=10 + g.uniform(-.8, .8), ch=.004)
    for i in range(4): s.lump((x0 + .9 + .7 * i, y0 + 1.3 + g.uniform(0, 2), G + 2.62 - .1 * i), .13, (.44, .34, .27, 1), k=.7, noise=.3, seed=i, n=9, m=5)
    s.emit()
    s = Shape("Museum_Leavings")                                        # what was left over: beams, sacks, a drum
    for i in range(6): s.box((17.0 + .22 * (i % 3), 36.0, G + .08 + .15 * (i // 3)), (.17, 2.8, .14), shade((.42, .30, .20, 1), .85 + .06 * i), yaw=2 * i - 4, ch=.008)
    for i in range(5): s.lump((16.3 + .5 * (i % 3), 34.2 + .1 * i, G + .13 + .20 * (i // 3)), .30, shade((.60, .52, .40, 1), .9 + .05 * i), k=.42, noise=.14, seed=i, n=12, m=6, floor=G - .02 + .2 * (i // 3))
    s.lathe([(0, 0), (.29, 0), (.29, .29), (.30, .30), (.29, .31), (.29, .59), (.30, .60), (.29, .61), (.29, .88), (.27, .89), (0, .87)], (.44, .24, .16, 1), 22, c=(17.9, 34.3, G)); s.emit()


def inside(IN, PL, WD):
    I.make_plank_floor("Museum", MX0 - .1, MY0 - .1, MX1 + .1, MY1 + .1, along='X', w=.20, z0=MZ, col=PL, seed=5, vary=.16, name="Museum_Floor")
    s = Shape("Museum_Beams"); g = random.Random(3)
    for i in range(7): s.rod((MX0, 34.7 + 1.42 * i, MZ + MH - .11), (MX1, 34.7 + 1.42 * i, MZ + MH - .11), .10 + .008 * (i % 3), shade((.36, .25, .16, 1), g.uniform(.9, 1.15)), 12)
    s.emit()
    # the wall across, with the way through to the rest
    s = Shape("Museum_Divider"); yb = 40.1
    for a, b in ((MX0, 7.7), (10.3, MX1)): s.box(((a + b) / 2, yb, MZ + MH / 2), (b - a, .20, MH), IN, ch=0); s.box(((a + b) / 2, yb, MZ + .07), (b - a + .0, .24, .14), WD, ch=.005)
    s.box((9, yb, MZ + (2.5 + MH) / 2), (2.6, .20, MH - 2.5), IN, ch=0)
    for x in (7.7, 10.3): s.box((x, yb, MZ + 1.25), (.10, .28, 2.5), WD, ch=.008)
    s.box((9, yb, MZ + 2.55), (2.8, .28, .12), WD, ch=.008); s.emit()
    # the photographs: along both ends, on the wall across, on two boards that stand on the floor
    order = [2, 12, 9, 14, 24, 19, 5, 23, 21, 13, 7, 22, 3, 18, 1, 26, 17, 20, 6, 28, 27, 8, 25, 4, 15, 11, 29]; n = [0]          # each once; three others hang in her trailer
    def nxt(): n[0] += 1; return order[n[0] - 1], n[0] + 3
    def hang(s, u0, u1, m, z, seed, y=0.):
        g = random.Random(seed); w = (u1 - u0) / m
        for i in range(m):
            W, H_ = ((.80, .64), (.60, .74), (.74, .56), (.64, .64))[(i * 3 + seed) % 4]; q = min(1, (w - .06) / W); a, b = nxt(); photograph(s, u0 + w * (i + .5), z + g.uniform(-.03, .03), W * q, H_ * q, a, b, y=y, tilt=g.uniform(-1.2, 1.2) * (i % 3 == 1))
    for sd, at in (('W', MX0), ('E', MX1)):
        s = Shape(f"Photographs_{sd}"); f = 1 if sd == 'W' else -1
        with on_wall(s, sd, at, MZ):
            a, b = sorted((f * 34.4, f * 36.1)); hang(s, a, b, 2, 1.62, 1 + (sd == 'E')); a, b = sorted((f * 37.9, f * 39.7)); hang(s, a, b, 2, 1.62, 4 + (sd == 'E'))
        s.emit()
    s = Shape("Photographs_N")
    with on_wall(s, 'N', yb - .10, MZ): hang(s, 5.75, 7.5, 2, 1.62, 3); hang(s, 10.6, 14.6, 4, 1.62, 6)
    s.emit()
    s = Shape("Photographs_S")
    with on_wall(s, 'S', MY0, MZ): hang(s, -7.7, -6.1, 1, 1.62, 7)
    s.emit()
    for j, x in enumerate((6.35, 11.65)):
        s = Shape(f"Museum_Board_{'WE'[j]}"); s.box((x, 37.3, MZ + 1.32), (.07, 2.30, 1.75), shade(IN, .96), ch=.004)
        for y in (36.12, 38.48): s.box((x, y, MZ + 1.13), (.09, .08, 2.26), WD, ch=.006); s.box((x, y, MZ + .035), (.74, .09, .07), WD, ch=.008); [s.bar((x + e * .33, y, MZ + .06), (x + e * .03, y, MZ + .52), .05, .05, WD) for e in (-1, 1)]
        s.box((x, 37.3, MZ + 2.275), (.11, 2.50, .05), WD, ch=.006); s.box((x, 37.3, MZ + .43), (.09, 2.36, .06), WD, ch=.006)
        for sd, e in (('W', .036), ('E', -.036)):
            f = 1 if sd == 'W' else -1
            with on_wall(s, sd, x + e, MZ): a, b = sorted((f * 36.2, f * 38.4)); hang(s, a, b, 3, 1.36, 10 + j * 2 + (f > 0))
        s.emit()
    # beyond, facing whoever comes in: the great picture
    s = Shape("Grace_Knight_Painting")
    with on_wall(s, 'N', MY1, MZ):
        with s.at((9, -.03, 1.72)):
            for e in (-1, 1): s.box((0, -.02, e * 1.16), (1.86, .06, .10), (.42, .28, .14, 1), ch=.012); s.box((e * .88, -.02, 0), (.10, .06, 2.22), (.42, .28, .14, 1), ch=.012)
            s.box((0, 0, 0), (1.70, .03, 2.24), (.66, .60, .48, 1), ch=0)
            with s.at((0, -.018, 0)): art(s, 1.66, 2.22, 3)
    s.emit()
    s = Shape("Museum_Lamps")
    for x, y in ((4.7, 37.0), (9, 36.7), (13.3, 37.0), (9, 42.2)): s.rod((x, y, MZ + MH + .01), (x, y, MZ + 2.62), .006, BLACK, 5); s.lathe([(.03, .16), (.05, .13), (.21, 0), (.22, 0), (.06, .145), (.035, .18), (0, .19)], (.30, .34, .32, 1), 22, c=(x, y, MZ + 2.55)); s.lathe([(0, -.02), (.03, 0), (.04, .04), (.02, .10), (0, .10)], (.94, .82, .52, 1), 12, c=(x, y, MZ + 2.57))
    s.emit()
    s = Shape("Museum_Bench"); s.box((9, 37.35, MZ + .435), (1.7, .40, .05), (.46, .32, .20, 1), ch=.008)
    for e in (-.68, .68): s.box((9 + e, 37.35, MZ + .21), (.07, .34, .41), WD, ch=.006)
    s.box((9, 37.35, MZ + .20), (1.36, .05, .07), WD, ch=.004); s.emit()
    s = Shape("Museum_Guest_Table"); x, y = 11.3, 34.42
    s.box((x, y, MZ + .82), (.95, .50, .035), (.48, .33, .20, 1), ch=.006); [s.box((x + a * .42, y + b * .20, MZ + .40), (.05, .05, .80), WD, ch=.005) for a in (-1, 1) for b in (-1, 1)]; s.box((x, y, MZ + .755), (.86, .42, .09), WD, ch=.004)
    open_book(s, x - .06, y + .02, MZ + .838, w=.21, h=.29, yaw=174, col=(.36, .15, .11, 1)); s.lathe([(0, 0), (.028, 0), (.03, .035), (.012, .045), (.012, .055), (0, .055)], (.12, .14, .20, 1), 12, c=(x + .30, y + .10, MZ + .838)); s.rod((x + .30, y + .10, MZ + .88), (x + .37, y + .13, MZ + 1.03), .004, (.62, .50, .32, 1), 5)
    s.lathe([(0, 0), (.055, 0), (.062, .10), (.058, .10), (.052, .010), (0, .010)], (.56, .52, .42, 1), 16, c=(x - .36, y + .06, MZ + .838)); s.emit()
    s = Shape("Museum_Case"); x, y = 4.55, 39.45                         # in a case by the wall: her brushes, a palette, letters, a pair of gloves
    s.box((x, y, MZ + .78), (1.9, .70, .06), (.44, .30, .18, 1), ch=.006); [s.box((x + a * .88, y + b * .29, MZ + .375), (.06, .06, .75), WD, ch=.005) for a in (-1, 1) for b in (-1, 1)]; s.box((x, y, MZ + .70), (1.76, .58, .10), WD, ch=.004); s.box((x, y, MZ + .813), (1.82, .62, .006), (.42, .15, .11, 1), ch=0)
    for a in (-1, 1): s.box((x + a * .93, y, MZ + .92), (.035, .68, .22), WD, ch=.004); s.box((x, y + a * .33, MZ + .92), (1.83, .03, .22), WD, ch=.004)
    for i in range(5): s.rod((x - .72 + .05 * i, y - .20, MZ + .826), (x - .66 + .045 * i, y + .12, MZ + .826), .006, ((.62, .46, .28, 1), (.36, .20, .14, 1))[i % 2], 6); s.lathe([(0, 0), (.008, .005), (.008, .03), (0, .05)], (.16, .12, .10, 1), 7, 'y', (x - .66 + .045 * i, y + .12, MZ + .826))
    s.prism([(x - .12 + .21 * math.cos(t) * (1 if t < 5.2 else .7), y + .15 * math.sin(t)) for t in [6.2832 * i / 24 for i in range(24)]], .008, (.56, .38, .20, 1), 'z', (0, 0, MZ + .822)); [s.lump((x - .12 + .13 * math.cos(1 + .62 * i), y + .09 * math.sin(1 + .62 * i), MZ + .83), .022, c, k=.4, noise=.3, seed=i, n=8, m=4) for i, c in enumerate(((.56, .18, .12, 1), (.70, .52, .20, 1), (.24, .32, .42, 1), (.76, .72, .62, 1), (.30, .36, .22, 1), (.18, .12, .10, 1)))]
    for i in range(5): s.box((x + .34 + .09 * (i % 3), y - .06 + .05 * i, MZ + .820 + .004 * i), (.15, .21, .003), shade((.74, .68, .54, 1), .9 + .05 * i), yaw=-20 + 14 * i, ch=0)
    s.lump((x + .74, y - .05, MZ + .84), .10, (.50, .34, .22, 1), k=.35, noise=.4, seed=4, n=10, m=5); s.emit()
    # behind the wall: crates, canvases with their faces to the plaster, a trestle where he works
    s = Shape("Museum_Back"); g = random.Random(9)
    for x, y, w, d, h, a in ((13.9, 42.9, 1.2, .9, .85, 6), (13.7, 42.8, .8, .6, 1.4, -10), (4.0, 42.9, 1.1, 1.0, .75, -5)):
        z0 = MZ + (.86 if h == 1.4 else 0); h = .55 if h == 1.4 else h
        s.box((x, y, z0 + h / 2), (w - .05, d - .05, h - .03), (.44, .32, .20, 1), yaw=a, ch=0)
        with s.at((x, y, z0), yaw=a):
            for e in (-1, 1):
                for i in range(4): s.box((0, e * (d / 2 - .012), h * (i + .5) / 4), (w, .024, h / 4 - .012), shade((.54, .39, .24, 1), g.uniform(.85, 1.15)), ch=.003); s.box((e * (w / 2 - .012), 0, h * (i + .5) / 4), (.024, d - .05, h / 4 - .012), shade((.54, .39, .24, 1), g.uniform(.85, 1.15)), ch=.003)
                for f in (-1, 1): s.box((e * (w / 2 - .05), f * (d / 2 + .010), h / 2), (.08, .02, h), OAK_DK, ch=.003)
            for i in range(5): s.box((0, -d / 2 + d * (i + .5) / 5, h - .008), (w, d / 5 - .01, .022), shade((.54, .39, .24, 1), g.uniform(.85, 1.15)), ch=.003)
    for i in range(4):
        with s.at((3.18 + .09 * i, 41.3 + .1 * i, MZ + .003), pitch=-(6 + 2 * i)): h, w = 1.25 - .17 * i, .95 - .08 * i; s.box((0, 0, h / 2), (.028, w, h), (.68, .61, .48, 1), ch=.003); [s.box((.018, e * (w / 2 - .03), h / 2), (.02, .05, h), (.50, .35, .20, 1), ch=.002) for e in (-1, 0, 1)]; [s.box((.018, 0, z), (.02, w, .05), (.50, .35, .20, 1), ch=.002) for z in (.03, h - .03)]
    s.emit()


def main():
    clear_scene(); her_trailer(); outside_her_door(); devins(); rafaels(); the_others(); country(); museum(); out("iris_trailer", gamma=.62)


if __name__ == "__main__": main()
