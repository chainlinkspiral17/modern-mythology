"""Poblano: the bookbinders' street and the yellow door — vol 9, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
  vol9_ch3 52–57 "past the shop that sold only saints and the bookbinders’ shutters and the
     candle-maker on the corner of Calle de los Pabilos, who was dipping wicks into a vat in his
     doorway"; "It was the same yellow, the yellow of yolk … the brass hand on it, the woman’s hand
     holding its small brass ball"; ch3 90–95 "Across the street the saint-seller had put his whole
     stock out on the pavement for payday, rows of plaster virgins and plaster martyrs with their
     price tags tied round their necks … a dozen identical San Cristóbals"
  ch9 49–54 "candles burning in the windows in full daylight"; "The shutters, rolled down and
     painted in old gilt and older black"; the bin outside the bookbinders'; the step
  ch17 63–65 "Half the shutters on the street are painted with the names of bookbinders …"; "a shop
     that sells only paper, and a shop that has sold nothing for thirty years, with its window
     whitewashed from the inside"
  ch23 34 "The streets are narrow and bent, built for mules and processions, and the old houses
     lean their balconies together overhead so that the sky is a crooked blue crack"
  ch36b 44 "The street of the bookbinders goes down from the yellow door in a long curve to the
     square, and every shutter on it is painted with a name"
  ch43b 5–12 candle makers' trays on the steps; a hat shop with a bald mannequin in a mantilla
  ch69 14–17 "the window beside the door, the window of the room with the piano … In the window
     above him, the library window"; ch66 50 cobbles; ch60 21 kitchen chairs before the shutters
The street runs from (0, 0) at the yellow door toward +y, falling 7.5 cm a metre and bending to
the east; the professor's house is on its west side, the candle shop next to it uphill on the
corner of the lane (Calle de los Pabilos), the saint shop opposite. The square is at its foot.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_tube, make_soft_box, make_lathe
from _props.stage_kit_c9 import *

YOLK = (0.90, 0.68, 0.16, 1); W = 2.75; FALL = .075
STEP = .5; PTS = {}
def _walk():
    x = y = 0.0; PTS[0] = (0.0, 0.0, 0.0)
    for k in range(1, 170): s = k * STEP; a = heading(s - STEP / 2); x += math.sin(a) * STEP; y += math.cos(a) * STEP; PTS[k] = (x, y, a)
    x = y = 0.0
    for k in range(1, 90): s = -k * STEP; a = heading(s + STEP / 2); x -= math.sin(a) * STEP; y -= math.cos(a) * STEP; PTS[-k] = (x, y, a)
def heading(s): return max(0, min(1.12, (s - 8) / 44.0)) - max(0, min(.9, (-12 - s) / 22.0)) * -1
def zz(s): return -FALL * max(-40, min(64, s))
def at(s, u=0.0, z=0.0):
    """s metres down the street, u metres to its right"""
    k = s / STEP; i = math.floor(k); f = k - i; a, b = PTS[i], PTS[i + 1]; h = heading(s); return (a[0] + (b[0] - a[0]) * f + math.cos(h) * u, a[1] + (b[1] - a[1]) * f - math.sin(h) * u, zz(s) + z)


def front(name, side, s0, w, floors, col, ground, **k):
    """a house with its front on the street from s0 to about s0 + w"""
    a, b = (at(s0, -W), at(s0 + w, -W)) if side == "L" else (at(s0 + w, W), at(s0, W)); yaw = math.atan2(b[1] - a[1], b[0] - a[0]); L = math.hypot(b[0] - a[0], b[1] - a[1]); g = [(q, c * L / w, d, e) for q, c, d, e in ground]; f = zz(s0 + w / 2) + .14
    placed(lambda: house_front(name, L + .04, floors, col, g, **k), (a[0], a[1], f), yaw); c, s = math.cos(yaw), math.sin(yaw); return lambda u, d, z=0.0: (a[0] + u * c + d * s, a[1] + u * s - d * c, f + z), yaw


def main():
    clear_scene(); _walk(); rnd = random.Random(6); SH = [(0.28, 0.38, 0.36, 1), (0.34, 0.31, 0.29, 1), (0.30, 0.36, 0.42, 1), (0.38, 0.30, 0.25, 1), (0.26, 0.34, 0.29, 1)]
    ss = [-40 + 1.0 * i for i in range(105)]; loft("Street", [[at(s, -W - .3, .02), at(s, -W + .55, .02), at(s, -W + .60, -.08), at(s, 0, -.13), at(s, W - .60, -.08), at(s, W - .55, .02), at(s, W + .3, .02), at(s, W + .3, -1.6), at(s, -W - .3, -1.6)] for s in ss], (0.40, 0.38, 0.37, 1)); b = Batch("Cobbles")
    for i in range(150):
        s = -26 + .55 * i
        for j in range(11): u = -2.0 + .40 * j + (.2 if i % 2 else 0); p = at(s, u); b.box(p[0], p[1], p[2] - .14 + .05 * abs(u) / 2 + rnd.uniform(0, .012), .36, .50, .045, shade((0.47, 0.44, 0.42, 1), rnd.uniform(.78, 1.18)), yaw=-heading(s))
    b.done()
    # the professor's house: the yellow door, the window of the piano beside it, the library window above
    P, yw = front("Professor", "L", 0, 6.8, 3, (0.46, 0.58, 0.52, 1), [("door", 1.35, 1.10, YOLK), ("window", 4.3, 1.5, WOOD_DK)], bays=2, seed=4, balcony=False, sash=(0.30, 0.22, 0.17, 1), candles=True)
    c, s_ = math.cos(yw), math.sin(yw); make_soft_box("BrassHand_Cuff", P(1.35, .02, 1.66), (.075, .06, .08), BRASS, yaw=yw, round=.4); make_soft_box("BrassHand", P(1.35, .055, 1.565), (.085, .07, .14), BRASS, yaw=yw, round=.45); [make_rot_box(f"BrassHand_Finger{i}", P(1.35 + (i - 1.5) * .02, .085, 1.49), (.016, .03, .075), BRASS, yaw=yw) for i in range(4)]; ball("BrassBall", *P(1.35, .085, 1.44), .040, BRASS); make_rot_box("Yellow_Stoop", P(1.35, .30, .0), (1.5, .60, .22), (0.52, 0.49, 0.45, 1), yaw=yw); make_rot_box("Batik", P(4.3, -.13, 1.6), (1.42, .02, 1.6), (0.68, 0.48, 0.26, 1), yaw=yw); [rod(f"WindowBar{i}", P(3.62 + .17 * i, .06, .74), P(3.62 + .17 * i, .06, 2.46), .010, IRON) for i in range(9)]; [rod(f"WindowBarH{i}", P(3.55, .06, z), P(5.05, .06, z), .012, IRON) for i, z in enumerate((.95, 1.6, 2.25))]
    # Don Aurelio's candle shop on the corner of the lane, his vat, his trays
    Q, yq = front("CandleShop", "L", -6.1, 6.05, 2, (0.56, 0.40, 0.36, 1), [("shop", 1.7, 2.3, (0.26, 0.38, 0.38, 1)), ("arch", 4.5, 1.25, WOOD)], seed=2, candles=True)
    for r in range(3): make_rot_box(f"CandleShelf{r}", Q(1.7, -.10, .82 + .52 * r), (2.1, .16, .025), WOOD_DK, yaw=yq); [candle(f"ShopCandle{r}{i}", *Q(.8 + .21 * i, -.10, .835 + .52 * r), .10 + .05 * ((i + r) % 3), .024, ((0.90, 0.86, 0.74, 1), (0.70, 0.20, 0.18, 1), (0.90, 0.86, 0.74, 1), (0.18, 0.16, 0.16, 1))[(i + r) % 4], lit=(i + r) % 2 == 0, pool=False) for i in range(9)]
    make_cyl("Vat", Q(4.45, .10, .30), .30, .60, RUST, segments=18); make_cyl("Vat_Wax", Q(4.45, .10, .605), .26, .02, WAX, segments=18); rod("Dipping_Rod", Q(4.05, .10, 1.05), Q(4.85, .10, 1.05), .014, WOOD); [rod(f"Taper{i}", Q(4.15 + .1 * i, .10, 1.04), Q(4.15 + .1 * i, .10, .70), .011, WAX) for i in range(7)]
    for i, (u, d) in enumerate(((2.9, .42), (3.5, .50), (5.55, .42))): make_rot_box(f"CandleTray{i}", Q(u, d, .10), (.52, .36, .05), WOOD, yaw=yq); [candle(f"TrayCandle{i}{j}", *Q(u - .2 + .1 * (j % 5), d - .1 + .2 * (j // 5), .125), .16, .016, ((0.90, 0.86, 0.74, 1), (0.70, 0.20, 0.18, 1), (0.90, 0.86, 0.74, 1))[i], lit=False, pool=False) for j in range(10)]
    # the saint shop opposite, its stock on the pavement, Don Fermín's chair
    R, yr = front("SaintShop", "R", -.6, 7.4, 2, (0.52, 0.56, 0.66, 1), [("shop", 2.3, 3.2, (0.34, 0.42, 0.52, 1)), ("arch", 5.6, 1.2, WOOD)], seed=5, candles=True); BL, RD, OC = (0.30, 0.42, 0.62, 1), (0.60, 0.24, 0.22, 1), (0.66, 0.52, 0.30, 1)
    for r in range(3): make_rot_box(f"SaintShelf{r}", R(2.3, -.11, .80 + .54 * r), (3.0, .17, .025), WOOD_DK, yaw=yr); [saint(f"WindowSaint{r}{i}", *R(.95 + .30 * i, -.10, .815 + .54 * r), .42, mantle=(BL, RD, OC)[(i + r) % 3], yaw=yr, child=(i + r) % 5 == 4) for i in range(10)]
    for i in range(12): saint(f"SanCristobal{i}", *R(.55 + .34 * (i % 6), .42 + .36 * (i // 6), -.02), .58, mantle=RD, robe=(0.66, 0.58, 0.44, 1), yaw=yr, child=True); make_rot_box(f"Tag{i}", R(.55 + .34 * (i % 6), .52 + .36 * (i // 6) - .0, .36), (.06, .008, .08), WHITE, yaw=yr)
    for i in range(8): saint(f"PavementVirgin{i}", *R(2.75 + .36 * (i % 4), .42 + .38 * (i // 4), -.02), .72 + .08 * (i % 3), mantle=(BL, OC, BL, RD)[i % 4], yaw=yr); make_rot_box(f"TagV{i}", R(2.75 + .36 * (i % 4), .54 + .38 * (i // 4), .46), (.07, .008, .09), WHITE, yaw=yr)
    chair("FerminChair", *R(6.55, .45)[:2], yr, WOOD_DK, z=R(0, 0, -.06)[2]); saint("BigVirgin", *R(4.55, .40, -.02), 1.25, mantle=BL, yaw=yr)
    # the bookbinders' shutters down the hill, and what stands between them
    C = [shade(q, 1.02) for q in BARRIO]; sh = lambda c, w, k: ("shutter", c, w, SH[k % 5]); L = [(6.8, 6.6, 2, 2, [sh(1.9, 2.4, 0), ("door", 4.7, 1.0, WOOD)]), (6.4, 6.2, 3, 4, [sh(1.7, 2.3, 1), sh(4.7, 2.3, 2)]), (7.0, 6.8, 2, 7, [sh(2.0, 2.6, 3), ("door", 5.2, 1.0, (0.28, 0.40, 0.44, 1))]), (6.4, 6.4, 3, 0, [sh(1.8, 2.3, 4), sh(4.7, 2.2, 0)]), (7, 7, 2, 5, [("shop", 2.0, 2.4, (0.36, 0.30, 0.24, 1)), sh(5.2, 2.2, 1)]), (6.6, 6.6, 3, 3, [sh(1.9, 2.5, 2), ("door", 4.9, 1.0, WOOD)]), (6.8, 6.8, 2, 8, [sh(3.4, 3.0, 3)]), (6.6, 6.6, 2, 2, [sh(1.8, 2.2, 4), ("arch", 4.9, 1.2, WOOD)])]
    s = 6.9
    for i, (w, _, f, k, g) in enumerate(L): front(f"Left{i}", "L", s, w, f, C[k], g, seed=i + 10, candles=True); s += w + .05
    D = [(6.6, 3, 6, [("window", 1.9, 2.4, (0.70, 0.70, 0.66, 1)), ("door", 4.8, 1.0, WOOD)]), (6.4, 2, 3, [sh(1.8, 2.3, 2), sh(4.6, 2.2, 3)]), (6.8, 3, 1, [("shop", 2.2, 2.6, (0.44, 0.34, 0.24, 1)), ("arch", 5.2, 1.1, WOOD)]), (6.4, 2, 4, [sh(3.2, 2.9, 0)]), (6.8, 3, 7, [("shop", 2.0, 2.4, (0.26, 0.34, 0.38, 1)), sh(5.1, 2.2, 4)]), (6.6, 2, 0, [sh(1.8, 2.3, 1), ("door", 4.8, 1.0, WOOD)]), (6.6, 3, 5, [sh(3.3, 2.9, 2)]), (6.6, 2, 2, [sh(1.8, 2.3, 3), ("door", 4.8, 1.0, WOOD)])]
    s = 7.0
    for i, (w, f, k, g) in enumerate(D): T, yt = front(f"Right{i}", "R", s, w, f, C[k], g, seed=i + 30, candles=True); s += w + .05; (make_rot_box("Whitewash", T(1.9, -.055, 1.6), (2.3, .012, 1.6), (0.82, 0.81, 0.77, 1), yaw=yt) if i == 0 else None); ([make_lathe("Mannequin", T(1.7, -.10, .80), [(0, 0), (.09, 0), (.05, .16), (.05, .26), (.085, .34), (.09, .46), (.05, .55), (0, .56)], (0.82, 0.70, 0.58, 1), segments=14), make_soft_box("Mantilla", T(1.7, -.13, 1.22), (.24, .16, .34), (0.10, 0.09, 0.10, 1), yaw=yt, round=.45)] if i == 4 else None)
    # uphill: the lane and the bend that closes the street
    for i, (sd, s0, w, f, k, g) in enumerate((("L", -16.6, 6.6, 3, 3, [sh(1.9, 2.4, 1), ("door", 4.9, 1.0, WOOD)]), ("L", -23.4, 6.6, 2, 0, [sh(3.2, 2.8, 2)]), ("L", -30.4, 6.8, 3, 5, [sh(2, 2.4, 3)]), ("R", -7.4, 6.6, 3, 2, [("shop", 2.2, 2.4, (0.36, 0.28, 0.22, 1)), ("door", 5.0, 1.0, WOOD)]), ("R", -14.2, 6.6, 2, 8, [sh(1.9, 2.3, 4), sh(4.8, 2.2, 0)]), ("R", -21.0, 6.6, 3, 6, [sh(3.3, 2.8, 2)]), ("R", -27.8, 6.6, 2, 1, [sh(3.3, 2.6, 1)]), ("R", -34.6, 6.6, 3, 4, [sh(3.3, 2.6, 3)]), ("L", -37.4, 6.8, 2, 7, [sh(2, 2.4, 0)]))): front(f"Up{i}", sd, s0, w, f, C[k], g, seed=i + 50, candles=True)
    p = at(-8.1, -W); z = zz(-8.1); bx("Lane", p[0] - 24, p[0] + .4, p[1] - 1.75, p[1] + 1.9, z - 1.2, z - .02, (0.41, 0.39, 0.38, 1)); placed(lambda: house_front("LaneN", 14, 2, shade(BARRIO[4], .95), [sh(2.5, 2.4, 1), sh(6.5, 2.4, 2), ("door", 10, 1, WOOD)], seed=61, depth=5, roof="flat"), (p[0] - 21.5, p[1] + 1.95, z), 0); placed(lambda: house_front("LaneS", 14, 3, shade(BARRIO[2], .95), [sh(4, 2.4, 0), ("door", 8, 1, WOOD), sh(11, 2.4, 3)], seed=62, depth=5, roof="flat"), (p[0] - 7.4, p[1] - 1.8, z), math.pi); placed(lambda: house_front("LaneEnd", 6, 3, shade(BARRIO[6], .95), [sh(3, 2.4, 0)], seed=63, depth=5, roof="flat"), (p[0] - 24.2, p[1] - 3, z), math.pi / 2)
    # things in the street: the bin, kitchen chairs, a bucket of brushes, wires and washing overhead
    q = at(9.6, -W + .42); make_lathe("Bin", q, [(0, 0), (.21, 0), (.25, .70), (0, .70)], (0.48, 0.50, 0.52, 1), segments=18); make_lathe("Bin_Lid", (q[0], q[1], q[2] + .70), [(0, 0), (.27, 0), (.24, .05), (.05, .08), (0, .11)], (0.54, 0.56, 0.58, 1), segments=18)
    for i, (s, u, sd) in enumerate(((14.6, -2.2, 0), (21.5, 2.2, 1), (28.0, -2.2, 0))): chair(f"StreetChair{i}", *at(s, u)[:2], (math.pi / 2 if not sd else -math.pi / 2) - heading(s), WOOD, z=at(s, u, -.03)[2])
    for i, (s0, s1, z) in enumerate(((3.0, 6.0, 6.3), (12, 10, 6.6), (19, 22, 6.0), (31, 29, 6.2), (-4, -7, 6.2))): bunting(f"Flags{i}", at(s0, -W, z), at(s1, W, z + .3), .45, 11, i)
    for i in range(6): make_tube(f"Wire{i}", catenary(at(-10 + 9 * i, -W, 7.0), at(-3 + 9 * i, W, 7.4), .5, 8), .012, BLACK, segments=4)
    for i, s in enumerate((5.6, 25.5, 45)): e = at(s, -W + .02, 3.9); h = -heading(s); f = (math.cos(h), math.sin(h)); make_tube(f"WallLamp{i}_Arm", [e, (e[0] + f[0] * .35, e[1] + f[1] * .35, e[2] + .22), (e[0] + f[0] * .70, e[1] + f[1] * .70, e[2] + .10)], .018, IRON, segments=6); make_lathe(f"WallLamp{i}", (e[0] + f[0] * .70, e[1] + f[1] * .70, e[2] - .34), [(0, 0), (.09, 0), (.15, .34), (.03, .46), (0, .46)], (1.0, .86, .54, 1), segments=8)
    # the square at the foot of the street and the city over the roofs
    e = at(70); z = zz(64); a = heading(64); make_rot_box("Square", (e[0] + 6, e[1] + 3, z - .6), (46, 34, 1.2), (0.50, 0.47, 0.44, 1), yaw=-a); d = (math.sin(a), math.cos(a)); n = (math.cos(a), -math.sin(a)); G = lambda f, u: (e[0] + d[0] * f + n[0] * u, e[1] + d[1] * f + n[1] * u, z)
    for i, u in enumerate((-13, -5.6, 1.8, 9.2)): placed(lambda: house_front(f"SquareFront{i}", 7.3, 2 + i % 2, C[(i * 2 + 1) % 9], [sh(2, 2.4, i), ("door", 5.4, 1.0, WOOD)], seed=i + 70, candles=True), G(16, u), -a)
    for i, (f, u) in enumerate(((5, -6), (7, 5), (12, -1))): g = G(f, u); tree(f"SquareTree{i}", *g[:2], 6.5, 2.4, g[2], seed=i); make_cyl(f"SquareBench{i}", (g[0], g[1], g[2] + .22), 1.1, .44, (0.58, 0.55, 0.50, 1), segments=18)
    near = lambda x, y: min(math.hypot(x - p[0], y - p[1]) for k, p in PTS.items() if k % 8 == 0 and -80 <= k <= 156)
    def hill(x, y): r = near(x, y); return -15 + 82 * max(0, min(1, (r - 34) / 130)) + 5 * math.sin(x * .05) * math.sin(y * .04)
    painted_ground("Hill", -190, 220, -180, 230, 8, hill, lambda x, y, z: (0.33, 0.43, 0.27, 1), skirt=40); keep = lambda x, y: near(x, y) > 37; barrio("HillHouses", hill, -120, 150, -110, 160, 900, seed=4, size=(3.5, 7), keep=keep); green("HillGreen", hill, -180, 210, -170, 220, 420, seed=2, r=(2.5, 6), keep=keep)
    out("poblano_street", gamma=.8)


if __name__ == "__main__": main()
