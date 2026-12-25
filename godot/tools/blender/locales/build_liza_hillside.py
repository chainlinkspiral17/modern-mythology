"""Liza's hillside, the autumn lawn — vol 5 prologue, draft 2 (2026-12-25).

Reads from vol5_prelude_arcana_ep08_autumn_crop.json ("This fall"):
  13 "Little Ron was currently shacked up with Liza, one of the many matronly social
      butterflies he had dated in recent years … he enjoyed riding around his electric
      lawn mower on her hillside property and paying neighboring school children ten
      dollars for an hour's work"
There is no painting of it. A white farmhouse on its shoulder of the hill, chairs enough on its
porch for everyone she knows; a lawn half mown in stripes, the mower stopped where he left it;
leaves the children have raked into heaps, their rakes and the barrow; the shed with the
mower's charging cord. A gravel drive runs from the house down to the road, and a street of the
town lies at its foot. The country goes on to 420 m: a wood behind, fields, a stream, a far hill.
Before draft 2 it was the second half of build_bernie_unit_and_hillside.py.
The hill round (200, 0), Blender metres, y north. Plan: v5p_liza_hillside.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade
from _props import deep_in as I, deep_out as O, deep_plants as P
from _props.deep_den import *
from _props.deep_desert import noise, fbm, smooth, polar_ground
from _props.deep_suburb import Street, sheet, ladder, turf, slabs, lap, shutter, pickets, post, lounge
from _props.deep_car import make_deep_car


OAKW, WALNUT = (.44, .28, .15, 1), (.25, .155, .09, 1)
RUST, SAGE, CREAM, SLATE, PLUM, OCHRE, UMBER, TEAL = (.54, .19, .07, 1), (.20, .25, .16, 1), (.68, .60, .45, 1), (.13, .17, .20, 1), (.32, .10, .09, 1), (.58, .38, .13, 1), (.28, .17, .11, 1), (.13, .24, .24, 1)
CLOTH = [RUST, SAGE, CREAM, SLATE, PLUM, OCHRE, UMBER, TEAL]
OX, OY = 200.0, 0.0
YC = -38.6                                                # the middle line of the town's street, from the hill's own zero
GX = 31.0


def slope(x, y):
    """the hill round Liza's: up to the north, a flat shoulder under the house, down to the street's lawns; a wooded top behind"""
    d = max(0., min(1., (y + 26) / 44.)); s = d * d * (3 - 2 * d); f = max(0., min(1., (y + 27) / 5)); q = 9.2 * s + (.5 * math.sin(x * .11 + 1) * s + .35 * math.sin(x * .23 + y * .12) + .10 * math.sin(x * .9) * math.sin(y * .7)) * f
    q += (17 + 9 * noise(x * .012, y * .012, 5)) * smooth(24, 120, y) - 8 * smooth(170, 330, y); pad = max(0., 1 - max(0., max(abs(x - 11) - 11, abs(y - 17) - 6.5)) / 6.); return q * (1 - pad) + 8.4 * pad


def country(wx, wy):
    x, y = wx - OX, wy - OY; z = slope(x, y) - .03
    if y < YC: z += 44 * smooth(-190, -345, y) * (1 + .35 * noise(x * .010, y * .010, 8)) - 1.6 * (smooth(-122, -127, y) - smooth(-139, -144, y))         # over the valley: the stream, then the far wooded hill
    if abs(y - YC) < 40 and y < YC + 8.0 and abs(x) < 141: z -= .55
    return z


def lie(x, y): return slope(x, y) - .02                    # what stands on the lawn, in the hill's own numbers


def the_hill():
    g = random.Random(4); LAWN, ROUGH = (.27, .36, .11, 1), (.36, .34, .13, 1); R = [1.5 * i for i in range(1, 38)]
    while R[-1] < 408: R.append(R[-1] * 1.085)
    R[-1] = 420.
    def col(x, y, z, up):
        x, y = x - OX, y - OY; k = .84 + .30 * noise(x * .11, y * .11, 2)
        if -139 < y < -127: return shade((.24, .30, .33, 1), k)
        if y < -200 or (y > 44 and math.hypot(x, y) < 330): return shade((.30, .19, .08, 1), k)
        if y < -95: return shade(((.40, .36, .16, 1), (.33, .36, .15, 1), (.46, .36, .16, 1))[int(noise(x * .015, y * .03, 9) * 8) % 3], k)
        return turf(x, y, 3, LAWN if y > -26 and -19 < x < 27 else ROUGH)
    s = Shape("Hill", 60); polar_ground(s, OX, OY, R, 132, country, col); s.emit()
    # what he has mown: stripes laid along the slope, each a deck wide, light and dark by the way he drove it; they stop at the mower
    s = Shape("Mown_Stripes", 60); W = 1.16; n = 16
    for i in range(n):
        y0 = 7.6 - W * i; a, b = -14.5 + .5 * math.sin(i * 1.3), (22.5 if y0 > 4 else 21.5) - .25 * i; xs = [(a, b)]
        if i == n - 1: xs = [(-1.4, b)]
        for a, b in xs:
            if y0 > 1.8: b = min(b, 21.0)
            sheet(s, [OX + q for q in ladder(a, b, 1.2, 1.2)], [OY + y0 - W, OY + y0 - W * .5, OY + y0], lambda x, y: slope(x - OX, y - OY) + .003, lambda x, y: shade(turf(x, y, 8, (.33, .43, .14, 1) if i % 2 else (.23, .33, .10, 1)), 1.), deep=.06)
    s.emit()
    s = Shape("Rough_Grass"); G = O.Shape(); O.make_grass_tufts("Rough_Grass", [(OX + x, OY + y, slope(x, y) - .02, g.uniform(1.6, 3.0)) for x, y in [(g.uniform(-17, 24), g.uniform(-24, -11.6)) for _ in range(330)]], seed=5)
    # the gravel drive: from the concrete at the street up the slope to the side of the house
    s = Shape("Gravel_Drive", 60); A = [(GX, -28.6), (GX, -22), (GX - .4, -15), (GX - 1.6, -7), (GX - 3.8, 1), (GX - 7., 8.5), (GX - 9.6, 14.5), (GX - 10.6, 19.5)]; Q = []
    for i in range(len(A) - 1):
        for k in range(5): t = k / 5; p = [A[max(0, min(len(A) - 1, i + e))] for e in (-1, 0, 1, 2)]; Q.append(tuple(.5 * (2 * p[1][j] + (p[2][j] - p[0][j]) * t + (2 * p[0][j] - 5 * p[1][j] + 4 * p[2][j] - p[3][j]) * t * t + (3 * p[1][j] - p[0][j] - 3 * p[2][j] + p[3][j]) * t ** 3) for j in (0, 1)))
    Q.append(A[-1]); V = []; w = [-1.75, -1.1, -.62, 0, .62, 1.1, 1.75]
    for i, p in enumerate(Q):
        a, b = Q[max(0, i - 1)], Q[min(len(Q) - 1, i + 1)]; L = math.dist(a, b); n = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L)
        V += [(OX + p[0] + n[0] * u, OY + p[1] + n[1] * u, slope(p[0] + n[0] * u, p[1] + n[1] * u) + (.035 if abs(u) < 1.7 else -.06) - (.03 if .9 < abs(u) < 1.4 else 0)) for u in w]
    m = len(w); s.add(V, [[i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1][::-1] for i in range(len(Q) - 1) for j in range(m - 1)], [shade((.46, .42, .35, 1), (.80 if j in (1, 4) else 1.) * g.uniform(.86, 1.1)) for i in range(len(Q) - 1) for j in range(m - 1)], closed=False)
    s.box((OX + GX - 10.6, OY + 18.4, 8.40), (5.0, 5.4, .10), (.46, .42, .35, 1), ch=.02)
    for i in range(130): k = g.randrange(1, len(Q) - 1); e = g.choice((-1, 1)); x, y = Q[k][0] + e * g.uniform(1.6, 2.0), Q[k][1] + g.uniform(-.6, .6); s.lump((OX + x, OY + y, slope(x, y) + .02), g.uniform(.05, .13), shade((.50, .47, .42, 1), g.uniform(.8, 1.15)), k=.6, noise=.3, seed=i, n=6, m=4)
    s.emit(); make_deep_car("Liza_Car", OX + GX - 10.6, OY + 18.2, 4.5, (.34, .42, .44, 1), kind='sedan', along='-Y', z0=8.45)


def lizas_house():
    hz = 8.4; F = hz + .55; x0, x1, y0, y1 = OX + 3., OX + 15., OY + 13.5, OY + 21.; cx = (x0 + x1) / 2; W, SID, SH, RF = (.80, .78, .71, 1), (.74, .71, .62, 1), (.16, .25, .21, 1), (.25, .21, .19, 1); g = random.Random(6)
    WN = [(-3.9, 1.25, .75, 2.35), (1.6, 1.25, .75, 2.35), (4.3, 1.25, .75, 2.35)]; DR = -1.1
    s = Shape("Liza_Walls"); hole = [(c - w / 2, c + w / 2, a, b) for c, w, a, b in WN] + [(DR - .48, DR + .48, -.02, 2.12)]
    with s.at((cx, y0, F)): holed(s, -6, 6, -.3, 2.9, .2, shade(SID, .8), [[(p, max(a, -.1)), (q, max(a, -.1)), (q, b), (p, b)] for p, q, a, b in hole]); lap(s, -6, 6, 0, 2.86, SID, [(p - .11, q + .11, a - .11, b + .13) for p, q, a, b in hole], seed=2)
    for k, xx in ((-1, x0), (1, x1)):
        with s.at((xx, 0, F), yaw=90 * k): a, b = sorted((k * y0, k * y1)); m = (a + b) / 2; s.box((m, .1, 1.4), (b - a, .2, 3.2), shade(SID, .8), ch=0); lap(s, a, b, -.15, 2.86, SID, [(m - .75, m + .75, .65, 2.5)], seed=4 + k)
    s.box((cx, y1 - .1, F + 1.35), (12, .2, 3.2), SID, ch=0); s.box((cx, (y0 + y1) / 2, hz - .15), (12.2, y1 - y0 + .1, 1.3), (.38, .35, .32, 1), ch=.01)
    for ax in (x0, x1):
        for ay in (y0, y1): s.box((ax, ay, F + 1.38), (.16, .16, 3.0), W, ch=.006)
    s.emit()
    for i, (c, w, a, b) in enumerate(WN): I.make_deep_window(f"Liza_Win_{i}", cx + c, y0 + .1, '-Y', w=w, h=b - a, z_mid=F + (a + b) / 2, units=1, col=W, glass=False)
    for k, xx in ((-1, x0), (1, x1)): I.make_deep_window(f"Liza_Win_{'WE'[k > 0]}", xx - k * .1, (y0 + y1) / 2, '+X' if k > 0 else '-X', w=1.28, h=1.62, z_mid=F + 1.57, units=2, col=W, glass=False)
    s = Shape("Liza_Rooms"); s.box((cx, y0 + 2.6, F + 1.4), (11.5, .06, 2.9), (.46, .38, .27, 1), ch=0); s.box((cx, y0 + 1.4, F - .03), (11.5, 2.4, .06), (.30, .20, .13, 1), ch=0); s.box((cx, y0 + 1.4, F + 2.86), (11.5, 2.4, .06), (.6, .55, .45, 1), ch=0); [s.box((cx + e, y0 + 1.4, F + 1.4), (.08, 2.4, 2.8), (.42, .35, .25, 1), ch=0) for e in (-5.7, -2.0, -.2, 2.9, 5.7)]; [s.box((xx, (y0 + y1) / 2, F + 1.57), (.03, 1.3, 1.62), (.12, .13, .15, 1), ch=0) for xx in (x0 + .24, x1 - .24)]
    lamp(s, cx + 1.9, y0 + 1.5, F + .75, .55, (.44, .26, .15, 1), (.94, .78, .48, 1), .17, 'urn'); s.box((cx + 1.9, y0 + 1.5, F + .37), (.6, .5, .75), WALNUT, ch=.01); s.box((cx - 3.9, y0 + 2.2, F + .5), (1.7, .6, 1.0), PLUM, ch=.05); s.box((cx + 4.3, y0 + 2.4, F + 1.0), (1.1, .3, 2.0), WALNUT, ch=.01); s.emit()
    for i, (c, w, a, b) in enumerate(WN): I.make_curtain_pair(f"Liza_Curtain_{i}", cx + c, y0 + .2, '+Y', w=w + .1, z_top=F + 2.4, z_bot=F + .6, off=.08, pane=.30, col=(.70, .64, .50, 1), rod_col=(.40, .32, .22, 1), folds=4, seed=i)
    s = Shape("Liza_Shutters")
    with s.at((cx, y0 - .02, F)): [shutter(s, c + k * (w / 2 + .31), a - .05, b + .05, .36, SH) for c, w, a, b in WN for k in (-1, 1)]
    s.emit(); I.make_real_door("Liza_Door", cx + DR, y0 + .1, axis='X', hinge=-1, swing=1, w=.96, h=2.12, z0=F, col=(.38, .12, .08, 1), trim=W)
    # the roof: shingled, one dormer to the south, a brick chimney
    s = Shape("Liza_Roof"); e = .5; A, B, C = (y0 - .55, F + 2.92), ((y0 + y1) / 2, F + 6.0), (y1 + .55, F + 2.92)
    for p, q, sg in ((A, B, 1), (C, B, -1)):
        n = 24; L = math.dist(p, q); ny, nz = -(q[1] - p[1]) / L * sg, (q[0] - p[0]) / L * sg; s.prism([p, q, (q[0], q[1] - .18), (p[0], p[1] - .03)][::sg], 12 + 2 * e, shade(RF, .8), 'x', (cx, 0, 0))
        for i in range(n):
            a, b = [tuple(p[k] + (q[k] - p[k]) * t for k in (0, 1)) for t in (i / n, (i + 1.12) / n)]
            for j in range(5): w = (12 + 2 * e) / 5; s.prism([a, b, (b[0] + ny * .006, b[1] + nz * .006), (a[0] + ny * .032, a[1] + nz * .032)][::sg], w, shade(RF, g.uniform(.82, 1.18)), 'x', (cx - 6 - e + w * (j + .5), 0, 0))
    s.box((cx, B[0], B[1] + .02), (12 + 2 * e, .30, .07), shade(RF, .9), ch=.02)
    for k in (-1, 1):
        xx = cx + 6 * k; s.prism([(y0, F + 2.8), (y1, F + 2.8), (y1, F + 3.0), (B[0], B[1] - .17), (y0, F + 3.0)], .18, SID, 'x', (xx - k * .09, 0, 0))
        for i in range(17):
            z = F + 2.94 + .17 * i; t = (z + .22 - A[1]) / (B[1] - A[1]); a, b = max(y0, A[0] + (B[0] - A[0]) * t), min(y1, C[0] - (C[0] - B[0]) * t)
            if b - a > .3: s.box((xx + k * .012, (a + b) / 2, z), (.022, b - a, .165), shade(SID, g.uniform(.95, 1.05)), ch=0)
        for p in (A, C): s.bar((cx + k * (6 + e - .02), p[0], p[1] - .05), (cx + k * (6 + e - .02), B[0], B[1] - .05), .035, .22, W)
        s.box((xx + k * .03, B[0], F + 4.1), (.06, .70, .90), W, ch=.006); s.box((xx + k * .055, B[0], F + 4.1), (.03, .54, .74), (.12, .14, .17, 1), ch=0); s.box((xx + k * .075, B[0], F + 4.1), (.02, .54, .03), W, ch=0)
    s.box((cx, A[0] + .02, F + 2.84), (12 + 2 * e, .04, .20), W, ch=.004); s.box((cx, C[0] - .02, F + 2.84), (12 + 2 * e, .04, .20), W, ch=.004)
    q = (cx + 1.6, y0 + 1.15); s.box((q[0], q[1] + .8, F + 4.35), (1.9, 1.7, 1.7), SID, ch=0); s.box((q[0], q[1] - .06, F + 4.45), (1.1, .06, 1.15), W, ch=.006); s.box((q[0], q[1] - .085, F + 4.45), (.92, .03, .98), (.12, .14, .17, 1), ch=0); s.box((q[0], q[1] - .10, F + 4.45), (.92, .03, .04), W, ch=0); s.box((q[0], q[1] - .10, F + 4.45), (.035, .03, .98), W, ch=0)
    for i in range(9): s.box((q[0] + (0 if i > 7 else 0), q[1] - .062 + .0, F + 3.62 + .19 * i), (1.9, .02, .18), shade(SID, g.uniform(.95, 1.05)), ch=0) if i == 0 or i > 7 else [s.box((q[0] + k * .76, q[1] - .062, F + 3.62 + .19 * i), (.38, .02, .18), shade(SID, g.uniform(.95, 1.05)), ch=0) for k in (-1, 1)]
    for k in (-1, 1): s.prism([(0, 1.0), (k * 1.2, .02), (k * 1.2, -.05), (0, .92)][::-k], 2.1, shade(RF, .95), 'y', (q[0], q[1] + .82, F + 5.18)); s.bar((q[0] + k * 1.2, q[1] - .24, F + 5.16), (q[0], q[1] - .24, F + 6.12), .035, .14, W)
    s.prism([(-.98, 0), (.98, 0), (0, .85)], .10, SID, 'y', (q[0], q[1] - .02, F + 5.18))
    s.box((cx - 3.6, B[0] + .5, F + 5.7), (.80, .70, 2.6), (.40, .21, .15, 1), ch=.01); s.box((cx - 3.6, B[0] + .5, F + 7.02), (.95, .85, .14), (.36, .19, .14, 1), ch=.02); [s.box((cx - 3.6, B[0] + .5, F + 4.7 + .16 * i), (.815, .715, .012), (.52, .47, .40, 1), ch=0) for i in range(14)]; s.emit()
    # the porch along the whole front, seats enough for everyone she knows
    pd = 2.45; px0, px1, py = x0 - .1, x1 + .1, y0 - pd; s = Shape("Liza_Porch"); n = 84; DECK = (.40, .34, .28, 1); sx = cx + DR
    for i in range(n): w = (px1 - px0) / n; s.box((px0 + w * (i + .5), y0 - pd / 2, F - .05), (w - .006, pd, .034), shade(DECK, g.uniform(.86, 1.12)), ch=.003)
    s.box((cx, y0 - pd / 2, F - .11), (px1 - px0, pd, .08), shade(DECK, .4), ch=0); s.box((cx, py - .01, F - .17), (px1 - px0 + .06, .04, .24), W, ch=.004); s.box((cx, py + .10, hz - .3), (px1 - px0, .02, 1.3), (.10, .09, .08, 1), ch=0)
    for i in range(62): u = px0 + (px1 - px0) * (i + .5) / 62; [s.bar((u - q_ * .32, py + .03 + .012 * q_, hz - .35), (u + q_ * .32, py + .03 + .012 * q_, F - .28), .035, .010, shade(W, .95), up=(0, 1, 0)) for q_ in (-1, 1) if abs(u - sx) > .95]
    posts = [px0 + .12, px0 + 2.7, sx - .95, sx + .95, px0 + 7.45, px0 + 9.8, px1 - .12]
    for u in posts: post(s, u, py + .14, F - .03, 2.55, W, .13, plinth=.96)
    s.box((cx, py + .14, F + 2.60), (px1 - px0 + .1, .18, .22), W, ch=.006); s.box((cx, y0 - pd / 2, F + 2.70), (px1 - px0 + .1, pd + .1, .03), (.60, .66, .66, 1), ch=0)
    for a, b in zip(posts, posts[1:]):
        if a == posts[2]: continue
        pickets(s, (a + .1, py + .14), (b - .1, py + .14), F - .03, .88, W)
    for u in (posts[0], posts[-1]): pickets(s, (u, py + .24), (u, y0 - .06), F - .03, .88, W)
    p, q = (py - .30, F + 2.68), (y0 + .1, F + 3.30); s.prism([p, q, (q[0], q[1] - .10), (p[0], p[1] - .02)], px1 - px0 + .6, shade(RF, .85), 'x', (cx, 0, 0)); L = math.dist(p, q); ny, nz = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
    for i in range(9):
        a, b = [tuple(p[k] + (q[k] - p[k]) * t for k in (0, 1)) for t in (i / 9, (i + 1.1) / 9)]
        for j in range(5): w = (px1 - px0 + .6) / 5; s.prism([a, b, (b[0] + ny * .006, b[1] + nz * .006), (a[0] + ny * .032, a[1] + nz * .032)], w, shade(RF, g.uniform(.82, 1.18)), 'x', (px0 - .3 + w * (j + .5), 0, 0))
    s.emit(); s = Shape("Liza_Steps"); k = 6; r = (F - .03 - (slope(DR + 9, 13.5 - pd - 1.9))) / k
    for i in range(k): z = F - .03 - r * (i + 1); s.box((sx, py - .15 - .30 * i, z - .02), (1.72, .33, .045), shade(DECK, (1., .92, 1.06)[i % 3]), ch=.005); s.box((sx, py - .02 - .30 * i, z + r / 2 - .02), (1.7, .025, r - .02), W, ch=0)
    for e in (-.86, .86): s.prism([(py, F - .10), (py - .30 * k, F - .10 - r * k), (py - .30 * k, hz - 1.6), (py, hz - 1.6)], .05, W, 'x', (sx + e, 0, 0)); s.bar((sx + e, py + .10, F + .84), (sx + e, py - .30 * k + .1, F + .84 - r * (k - .3)), .06, .06, W); s.box((sx + e, py - .30 * k + .08, F + .34 - r * (k - .3)), (.10, .10, 1.2), W, ch=.006); [s.box((sx + e, py - .30 * k * t, F + .42 - r * k * t), (.03, .03, .80), W, ch=0) for t in [.12 + .14 * i for i in range(6)]]
    s.emit()
    a, c = Shape("Liza_Chairs_Frame"), Shape("Liza_Chairs_Cushions")
    for x, y, yw, sd in ((-4.9, 1.0, 14, 1), (-3.6, 1.15, -10, 2), (1.0, 1.1, 24, 3), (2.4, 1.2, -6, 4), (3.7, 1.0, -26, 5)):
        with a.at((cx + x, y0 - y, F - .032), yaw=yw):
            with c.at((cx + x, y0 - y, F - .032), yaw=yw): lounge(a, c, ((.52, .20, .10, 1), (.30, .34, .20, 1), (.58, .42, .18, 1))[sd % 3], (.62, .60, .54, 1), CLOTH[sd], seed=sd)
    a.emit(); c.emit()
    s = Shape("Liza_Tea_Table"); x, y = cx - 4.25, y0 - 1.55; s.lathe([(0, .50), (.28, .50), (.29, .51), (.29, .53), (0, .53)], W, 26, c=(x, y, F - .03)); [s.tube([(x + .12 * math.cos(b), y + .12 * math.sin(b), F + .47), (x + .22 * math.cos(b), y + .22 * math.sin(b), F - .03)], .014, W, 7) for b in (.5, 2.6, 4.7)]
    zt = F + .50; s.lathe([(0, 0), (.06, 0), (.075, .03), (.075, .10), (.05, .14), (.05, .15), (.02, .155), (.012, .175), (0, .178)], (.30, .38, .44, 1), 20, c=(x, y + .08, zt)); s.tube([(x + .07, y + .08, zt + .05), (x + .11, y + .08, zt + .08), (x + .125, y + .08, zt + .13)], [.013, .010, .008], (.30, .38, .44, 1), 7); s.tube([(x - .07, y + .08, zt + .12), (x - .12, y + .08, zt + .10), (x - .075, y + .08, zt + .04)], .006, (.30, .38, .44, 1), 6); [mug(s, x + a_, y - .12 + b_, zt, CREAM, yaw=60 * i) for i, (a_, b_) in enumerate(((-.12, .0), (.10, -.02)))]; s.emit()
    for i, (x, r_, h_) in enumerate(((-5.6, .55, 1.0), (-4.5, .6, .95), (-3.3, .5, .85), (.9, .6, 1.0), (2.0, .55, .9), (3.2, .6, 1.05), (4.4, .55, .9), (5.5, .6, 1.0))): xx, yy = 9 + x, 13.5 - pd - .75; O.make_shrub(f"Liza_Shrub_{i}", OX + xx, OY + yy, r_, h_, z0=lie(xx, yy) - .05, seed=i + 2, detail=1)
    s = Shape("Porch_Pumpkins")
    for i, (x, y, r_) in enumerate(((sx - 1.05, py - .42, .19), (sx - 1.18, py - .75, .13), (sx + 1.08, py - .50, .16), (sx + .62, py + .42, .15))):
        z = F - .03 if y > py else slope(x - OX, y - OY) - .01; P_ = 9
        s.loft([[(x + r_ * k * (1 - .10 * (j % 2)) * math.cos(6.2832 * j / 18), y + r_ * k * (1 - .10 * (j % 2)) * math.sin(6.2832 * j / 18), z + r_ * .76 * (1 + v)) for j in range(18)] for k, v in ((.25, -.93), (.70, -.86), (.98, -.4), (1., .1), (.86, .62), (.5, .88), (.12, .80))], (.68, .30, .06, 1)); s.tube([(x, y, z + r_ * 1.30), (x + .02, y, z + r_ * 1.6), (x + .05, y + .01, z + r_ * 1.72)], [.020, .014, .012], (.32, .34, .14, 1), 6)
    s.emit()


def the_mower_and_the_work():
    x, y = -2.7, -10.35; th = math.degrees(math.atan2(slope(x, y + .6) - slope(x, y - .6), 1.2)); tx = -math.degrees(math.atan2(slope(x + .6, y) - slope(x - .6, y), 1.2)); RED, BK = (.46, .06, .04, 1), (.07, .07, .075, 1)
    s = Shape("Electric_Mower")
    with s.at((OX + x, OY + y, slope(x, y) + .008), yaw=180, pitch=-tx, roll=-th):                 # +x is where it is going: west, at the end of the last stripe
        for k in (-1, 1): s.wheel((-.52, k * .41, .25), .25, .24, hub=(.62, .54, .20, 1), out=k, lug=10); s.wheel((.66, k * .42, .19), .19, .15, hub=(.62, .54, .20, 1), out=k); s.rod((.66, k * .10, .20), (.66, k * .40, .19), .022, BK, 7)
        s.loft([[(a * k, b * k, z) for a, b in ((.44, -.40), (.50, 0), (.44, .40), (.10, .56), (-.30, .52), (-.34, 0), (-.30, -.52), (.10, -.56))] for k, z in ((1., .09), (1.02, .13), (.98, .24), (.80, .28))], BK); s.box((-.06, -.60, .17), (.34, .20, .08), BK, ch=.02)
        s.box((-.02, 0, .33), (1.30, .30, .10), (.12, .12, .12, 1), ch=.01)
        s.loft([[(u, a * w * .5, .34 + h * b) for a, b in ((-1, 0), (-1, .62), (-.82, .92), (-.4, 1), (.4, 1), (.82, .92), (1, .62), (1, 0))] for u, w, h in ((.18, .56, .38), (.30, .58, .40), (.62, .54, .36), (.84, .48, .28), (.92, .40, .18))], RED)
        s.box((.90, 0, .43), (.06, .30, .12), BK, ch=.01); [s.lathe([(0, .02), (.034, .015), (.04, 0)], (.92, .88, .70, 1), 14, 'x', (.905, e, .55)) for e in (-.14, .14)]; [s.box((.50, k * .272, .52), (.26, .02, .10), BK, ch=.004) for k in (-1, 1)]
        s.loft([[(u, a * .44, .46 + b * h) for a, b in ((-1, 0), (-1, .5), (-.8, 1), (.8, 1), (1, .5), (1, 0))] for u, h in ((-.92, .02), (-.84, .13), (-.50, .15), (-.22, .10), (-.16, .02))], RED); [s.box((.02, k * .36, .33), (.44, .24, .03), BK, ch=.006) for k in (-1, 1)]
        cushion(s, (-.46, 0, .69), (.42, .46, .11), BK, seed=2, r=.07, crown=.015)
        with s.at((-.68, 0, .90), pitch=78): cushion(s, (0, 0, 0), (.36, .44, .09), BK, seed=3, r=.08, crown=.02)
        s.rod((-.46, 0, .58), (-.46, 0, .65), .06, BK, 8); s.rod((.20, 0, .66), (.05, 0, .98), .020, BK, 8); [s.tube([(-.62, k * .24, .72), (-.62, k * .30, .90), (-.40, k * .30, .90)], .016, BK, 6) for k in (-1, 1)]
        with s.at((.05, 0, .98), pitch=-26): s.tube([(.17 * math.cos(6.2832 * i / 20), .17 * math.sin(6.2832 * i / 20), 0) for i in range(20)], .014, BK, 7, loop=True); [s.rod((0, 0, 0), (.165 * math.cos(a), .165 * math.sin(a), 0), .010, BK, 5) for a in (.5, 2.6, 4.7)]; s.lathe([(0, .02), (.035, .015), (.04, -.01)], BK, 12)
        s.rod((.02, -.22, .50), (.0, -.25, .74), .008, METAL_, 6); s.lump((.0, -.25, .75), .022, BK, noise=0, n=8, m=6); s.box((-.90, 0, .50), (.05, .20, .07), BK, ch=.006); s.box((-.93, .06, .50), (.02, .06, .04), (.62, .54, .20, 1), ch=.003)
    s.emit()
    G = random.Random(9); HP = ((3.2, -5.6, 1.0), (5.9, -3.4, .85), (8.0, -7.4, 1.1), (-8.4, -13.4, .9), (13.0, .9, .9), (-9.8, 1.2, .85)); s = Shape("Leaf_Heaps")
    for i, (a, b, r) in enumerate(HP): P.leaf_heap(s, OX + a, OY + b, 0, r, r * .55, seed=i, n=520 if i < 4 else 300, lie=lambda u, v: slope(u - OX, v - OY) - .01)
    s.emit(); s = Shape("Fallen_Leaves"); P.fallen(s, [(OX + a, OY + b, slope(a, b) + .012) for a, b in [(G.uniform(-20, 24), G.uniform(-22, 9.5)) for _ in range(620)]], 4, .085); s.emit()
    s = Shape("Rakes")
    for x, y, a, up in ((4.5, -5.0, 35, 0), (9.0, -6.3, 150, 1)):
        z = slope(x, y) + .02; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        if up: h0, h1 = (OX + 8.2, OY - 7.2, slope(8.2, -7.2) + .62), (OX + 9.35, OY - 6.4, slope(9.35, -6.4) + .02)
        else: h0, h1 = (OX + x, OY + y, z + .03), (OX + x + 1.5 * ca, OY + y + 1.5 * sa, slope(x + 1.5 * ca, y + 1.5 * sa) + .035)
        s.rod(h0, h1, .014, OAKW, 8); d = [h1[i] - h0[i] for i in range(3)]; L = math.sqrt(sum(e * e for e in d)); d = [e / L for e in d]; n = (-d[1], d[0], 0); q = math.hypot(*n[:2]); n = (n[0] / q, n[1] / q, 0)
        for k in range(15): t = (k - 7) / 7; tip = (h0[0] - d[0] * .34 + n[0] * .27 * t, h0[1] - d[1] * .34 + n[1] * .27 * t, h0[2] - d[2] * .34); s.tube([h0, tip, (tip[0] - d[0] * .02, tip[1] - d[1] * .02, tip[2] - .05)], .0035, (.44, .34, .12, 1), 4)
    s.emit()
    s = Shape("Wheelbarrow"); x, y = 10.4, -5.2; tub = (.13, .24, .19, 1); z = slope(x, y)
    with s.at((OX + x, OY + y, z - .02), yaw=24):
        s.wheel((.62, 0, .20), .20, .09, hub=(.5, .5, .5, 1)); s.loft([[(cx_ + a * w, b * h, z_) for a, b in ((-1, -1), (1, -.72), (1, .72), (-1, 1))] for cx_, w, h, z_ in ((.10, .26, .20, .36), (.12, .46, .33, .66), (.12, .48, .35, .67), (.12, .445, .315, .665), (.10, .25, .19, .385))], tub)
        for k in (-1, 1): s.tube([(.62, k * .06, .20), (.40, k * .16, .33), (-.25, k * .24, .42), (-.95, k * .30, .56)], .018, OAKW, 7); s.rod((-.95, k * .30, .56), (-1.08, k * .30, .58), .022, BK, 8); s.tube([(-.10, k * .22, .40), (-.24, k * .23, .02), (.02, k * .21, .39)], .014, METAL_, 6)
        s.lump((.12, 0, .60), .34, P.AUTUMN[0][0], k=.55, noise=.18, seed=4, n=14, m=8, rough=.06); [P.leaf(s, (.12 + G.uniform(-.38, .38), G.uniform(-.26, .26), .74 + G.uniform(-.03, .05)), G.uniform(0, 6), .11, .09, shade(G.choice(P.AUTUMN[0] + P.AUTUMN[1]), G.uniform(.8, 1.2)), .3, 1.) for _ in range(46)]
    s.emit()
    s = Shape("Leaf_Bags")
    for i, (x, y, a) in enumerate(((6.9, -2.3, 10), (7.55, -2.5, -20), (7.2, -1.75, 40))):
        z = slope(x, y) - .02; g = random.Random(i)
        with s.at((OX + x, OY + y, z), yaw=a): s.loft([[(.20 * k * u * (1 + .05 * math.sin(j + t * 9)), .15 * k * v * (1 + .05 * math.cos(j * 2 + t * 7)), .86 * t) for j, (u, v) in enumerate(((-1, -1), (0, -1.08), (1, -1), (1.05, 0), (1, 1), (0, 1.08), (-1, 1), (-1.05, 0)))] for t, k in ((0, .96), (.05, 1.), (.4, 1.06), (.75, 1.02), (1., .98), (1.0, .93), (.90, .92))], (.48, .36, .22, 1)); s.lump((0, 0, .80), .17, P.AUTUMN[1][1], k=.5, noise=.2, seed=i, n=10, m=6, rough=.06)
    s.emit()


METAL_ = (.46, .46, .46, 1)


def shed_and_fence():
    x0, x1, y0, y1 = -15.4, -11.2, 4.8, 8.0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; z = slope(cx, y0) + .12; R, W = (.40, .12, .07, 1), (.76, .73, .66, 1); g = random.Random(5); s = Shape("Shed")
    s.box((OX + cx, OY + cy, z - .55), (x1 - x0 + .1, y1 - y0 + .1, 1.2), (.40, .38, .35, 1), ch=.02)
    for a, b, L, yw in ((cx, y0, x1 - x0, 0), (x1, cy, y1 - y0, 90), (cx, y1, x1 - x0, 180), (x0, cy, y1 - y0, -90)):
        with s.at((OX + a, OY + b, z), yaw=yw):
            s.box((0, .06, 1.15), (L, .12, 2.3), shade(R, .7), ch=0); n = int(L / .16)
            for i in range(n):
                u = -L / 2 + L * (i + .5) / n
                if yw == 0 and abs(u) < .86: s.box((u, -.012, 2.19), (L / n - .010, .026, .22), shade(R, g.uniform(.86, 1.12)), ch=.003); continue
                s.box((u, -.012, 1.15), (L / n - .010, .026, 2.3), shade(R, g.uniform(.86, 1.12)), ch=.003)
            if yw == 0:
                for k in (-1, 1):
                    s.box((k * .415, -.03, 1.04), (.81, .04, 2.04), shade(W, .97), ch=.004); [s.box((k * .415, -.055, q), (.80, .02, .11), W, ch=.004) for q in (.10, 1.04, 1.98)]; s.bar((k * .06, -.056, .16), (k * .77, -.056, .98), .10, .02, W, up=(0, 1, 0)); s.bar((k * .06, -.056, 1.92), (k * .77, -.056, 1.10), .10, .02, W, up=(0, 1, 0)); s.box((k * .86, -.03, 1.08), (.09, .06, 2.16), W, ch=.004)
                s.box((0, -.03, 2.12), (1.82, .06, .09), W, ch=.004); s.box((.0, -.08, 1.06), (.05, .03, .16), BLACK, ch=.004)
            if yw == 90: s.box((0, -.03, 1.35), (.86, .06, .86), W, ch=.005); s.box((0, -.05, 1.35), (.70, .04, .70), (.13, .15, .18, 1), ch=0); s.box((0, -.07, 1.35), (.70, .02, .035), W, ch=0); s.box((0, -.07, 1.35), (.035, .02, .70), W, ch=0)
        for k in (0, 1): pass
    for a in (x0, x1):
        for b in (y0, y1): s.box((OX + a, OY + b, z + 1.15), (.13, .13, 2.32), W, ch=.005)
    for k in (-1, 1): s.prism([(0, 1.35), (k * 1.95, -.03), (k * 1.95, -.10), (0, 1.27)][::-k], x1 - x0 + .5, (.27, .25, .24, 1), 'x', (OX + cx, OY + cy, z + 2.3)); s.prism([(k * .02, .0), (k * 1.6, .0), (k * .02, 1.22)][::k], x1 - x0, R, 'x', (OX + cx, OY + cy, z + 2.29)); [s.bar((OX + cx + e * ((x1 - x0) / 2 + .26), OY + cy, z + 3.60), (OX + cx + e * ((x1 - x0) / 2 + .26), OY + cy + k * 1.95, z + 2.22), .03, .16, W) for e in (-1, 1)]
    zr = slope(cx, y0 - 1.7); s.add([(OX + cx - .8, OY + y0 - .02, z + .02), (OX + cx + .8, OY + y0 - .02, z + .02), (OX + cx + .8, OY + y0 - 1.9, zr + .02), (OX + cx - .8, OY + y0 - 1.9, zr + .02), (OX + cx - .8, OY + y0 - .02, z - .8), (OX + cx + .8, OY + y0 - .02, z - .8), (OX + cx + .8, OY + y0 - 1.9, zr - .3), (OX + cx - .8, OY + y0 - 1.9, zr - .3)], [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], (.38, .29, .20, 1))
    for i in range(9): t = (i + .5) / 9; s.box((OX + cx, OY + y0 - .05 - 1.85 * t, z + .03 + (zr - z) * t), (1.6, .03, .02), (.28, .21, .15, 1), ch=0)
    s.emit()
    s = Shape("Charging_Cord"); C = (.70, .34, .05, 1); Z = z + 1.05; u = (OX + x1 + .02, OY + y0 + .55); s.box((u[0] + .03, u[1], Z), (.06, .12, .16), (.5, .5, .5, 1), ch=.005); [s.tube([(u[0] + .05 + .02 * k, u[1] + (.15 + .01 * k) * math.cos(6.2832 * i / 16), Z - .30 + (.17 + .01 * k) * math.sin(6.2832 * i / 16)) for i in range(16)], .009, C, 5, loop=True) for k in range(4)]; s.lathe([(0, 0), (.02, 0), (.02, .16), (0, .16)], METAL_, 8, 'x', (u[0] - .0, u[1], Z - .16)); s.tube([(u[0] + .05, u[1], Z - .05), (u[0] + .07, u[1] - .02, Z - .12), (u[0] + .06, u[1] - .10, Z - .18)], .009, C, 5); s.emit()
    # split rails along the foot of the lawn, open where the drive comes through
    s = Shape("Rail_Fence"); F = [(-24 + 2.6 * i, -26.4) for i in range(21)]
    for i, (a, b) in enumerate(F):
        if abs(a - GX) < 1: continue
        z = slope(a, b); s.lathe([(.065, -.4), (.07, 1.05), (.05, 1.12), (0, 1.13)], shade((.34, .28, .21, 1), g.uniform(.85, 1.15)), 7, c=(OX + a, OY + b, z))
        if i + 1 < len(F):
            c, d = F[i + 1]
            for h in (.38, .84): s.tube([(OX + a - .10, OY + b + .05, z + h), (OX + (a + c) / 2, OY + b + .04, (z + slope(c, d)) / 2 + h + g.uniform(-.03, .03)), (OX + c + .10, OY + d - .05, slope(c, d) + h)], [.045, .055, .042], shade((.36, .30, .22, 1), g.uniform(.82, 1.18)), 5)
    s.emit(); O.make_mailbox("Liza_Mailbox", OX + GX - 3.2, OY + YC + 4.9, -90., z0=-.27)


def trees_and_town():
    for i, (x, y, h, k, d, wd) in enumerate(((-6.6, 10.2, 9.5, 0, 2, 1), (-19.5, 13, 10.5, 1, 1, 0), (24.8, 3.0, 9.5, 2, 1, 0), (17.5, -13.5, 9, 1, 2, 0), (-17.5, -10.5, 9.5, 0, 1, 1), (-1.5, 26.5, 12, 1, 1, 0), (9, 27.5, 12.5, 0, 1, 0), (19, 28, 12, 3, 1, 0), (-12, 24, 11.5, 2, 1, 0), (30, 20, 11.5, 0, 1, 0), (-29, -3, 10, 1, 1, 0), (38, -6, 10, 2, 1, 0), (-29, 22, 12, 0, 1, 0), (39, 12, 11, 1, 1, 0))): P.oak(f"Hill_Tree_{i}", OX + x, OY + y, slope(x, y) - .05, h, seed=i + 3, detail=d, kind=k, wide=bool(wd))
    g = random.Random(11); s, t = Shape("Woods_Trunks"), Shape("Woods"); C = P.AUTUMN[0] + P.AUTUMN[1] + P.AUTUMN[2] + P.AUTUMN[3]
    def one(x, y, h, far=0.):
        z = country(OX + x, OY + y); c = shade(g.choice(C), g.uniform(.75, 1.1)); c = tuple(c[k] * (1 - far) + (.46, .42, .42)[k] * far for k in range(3)) + (1,); s.tube([(OX + x, OY + y, z - .5), (OX + x, OY + y, z + h * .6)], .02 * h, (.20, .15, .11, 1), 4)
        near = far < .2 and math.hypot(x, y) < 95
        for k in range(6 if near else 3 if far < .3 else 1):
            q = 0 if k == 0 else (.19 if near else .13); a = 2.4 * k; t.lump((OX + x + q * h * math.cos(a), OY + y + q * h * math.sin(a), z + h * (.70 if k == 0 else (.50, .60, .74, .82, .56)[k - 1])), h * ((.24 if near else .27) if k == 0 else .17 if near else .20) if far < .3 else h * .32, shade(c, g.uniform(.84, 1.2)), k=.95, noise=.24, seed=g.randrange(999), n=8 if near else 7, m=5, rough=.12)
    for i in range(170):                                   # the wood along the top, behind the house and on both sides
        a = g.uniform(-.25, math.pi + .25); r = g.uniform(52, 175) if i > 70 else g.uniform(46, 70); x, y = r * math.cos(a), r * math.sin(a)
        if y < 2 or (y < 33 and abs(x) < 42): continue
        one(x, y, g.uniform(10, 15), .10 + .002 * r)
    for i in range(430): one(g.uniform(-335, 335), -g.uniform(205, 335), g.uniform(12, 18), .40)
    for i in range(60): one(g.uniform(-230, 230), g.choice((-121, -147)) + g.uniform(-3, 3), g.uniform(7, 11), .30)
    for i in range(46): one(g.choice((-1, 1)) * g.uniform(48, 150), g.uniform(-24, 0), g.uniform(8, 12), .12)
    s.emit(); t.emit()
    LOTS = [(-75, 0, 'R', 1), (-51, 2, 'L', 2), (-27, 1, 'R', 3), (-3, 0, 'L', 4), (21, 2, 'R', 5), (45, 1, 'L', 6), (69, 0, 'R', 7)]; sd = []
    for cx, k, gar, sdv in LOTS: O.make_town_house(f"Town_House_{sdv}", OX + cx, OY + YC - 21.2, '+Y', garage=gar, seed=sdv + 5, wall=k % 5, stone=(k + 2) % 5, roof=k % 4, stories=2 if k == 2 else 1, detail=1 if -40 < cx < 50 else 0, z0=-.06, yard=False, patio=False); sd.append((OX + cx - (3.4 if gar == 'R' else -3.4), 4.8, 14.05))
    Street(OY + YC, OX - 150, OX + 150, [(OX + GX, 3.6, 10.1)], sd, back=(9.9, 34.), seed=4).build("Town")
    for i, (x, c, k) in enumerate(((-54.2, (.40, .15, .11, 1), 'sedan'), (17.6, (.46, .46, .43, 1), 'suv'))): make_deep_car(f"Town_Car_{i}", OX + x, OY + YC - 11, 4.5, c, kind=k, along='Y', z0=-.02)
    for i, (x, y, k) in enumerate(((-38, -5.0, 0), (-15, -5.0, 1), (9, -5.0, 2), (33, -5.0, 0), (57, -5.0, 1), (-62, -5.0, 2))): P.oak(f"Street_Tree_{i}", OX + x, OY + YC + y, -.27, 6.5, seed=i + 30, detail=.5, kind=k)
    s = Shape("Town_Behind")                               # the rest of the town over the valley floor, a white church among it
    for r in range(3):
        for i in range(15):
            x, y = -168 + 24 * i + g.uniform(-4, 4) + 9 * r, YC - 47 - 16 * r + g.uniform(-2, 2); w, d, h = g.uniform(8, 12), g.uniform(7, 9), g.choice((3.2, 3.2, 5.8)); c = g.choice(((.62, .58, .48, 1), (.44, .25, .19, 1), (.54, .56, .54, 1), (.60, .50, .36, 1))); z = -.4
            with s.at((OX + x, OY + y, z), yaw=g.choice((0, 90)) + g.uniform(-4, 4)):
                s.box((0, 0, h / 2), (w, d, h), c, ch=0); s.prism([(-d / 2 - .4, 0), (d / 2 + .4, 0), (0, d * .40)], w + .6, shade(g.choice(((.26, .23, .22, 1), (.32, .22, .18, 1))), g.uniform(.9, 1.1)), 'x', (0, 0, h))
                for sg in (-1, 1): [s.box((-w / 2 + 1.6 + 2.6 * j, sg * d / 2, 1.6), (1.0, .10, 1.2), (.14, .15, .17, 1), ch=0) for j in range(int((w - 1) / 2.6))]
    c = (OX - 32, OY + YC - 72); s.box((c[0], c[1], 3.4), (8, 15, 7.4), (.74, .72, .66, 1), ch=0); s.prism([(-4.4, 0), (4.4, 0), (0, 4.2)], 15.6, (.25, .24, .24, 1), 'y', (c[0], c[1], 7.0)); s.box((c[0], c[1] + 8, 6), (3.4, 3.4, 12.8), (.76, .74, .68, 1), ch=0); s.lathe([(1.9, 0), (0, 9)], (.25, .24, .24, 1), 8, c=(c[0], c[1] + 8, 12.3)); s.emit()


def main():
    clear_scene(); the_hill(); lizas_house(); the_mower_and_the_work(); shed_and_fence(); trees_and_town(); out("liza_hillside", gamma=.66)


if __name__ == "__main__": main()
