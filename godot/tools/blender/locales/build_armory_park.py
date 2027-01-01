"""The park by the Old Armory, dusk: vol 5 chapter 5, The Hierophant, draft 1 (2027-01-01).

Reads from vol5_ch5_hierophant.json, nodes 89 to 112: John on "a chipped park bench", Paul near "the abandoned bandstand" surveying "the
empty park", the crow that watches from it, the dusk. There is no painting of it.
It stands where the town's model (build_graustark.py) has it, in the same metres (the lawn at 2.9), so that the chapter's cameras still
mean what they meant: a small park on the armory's east side, two cracked walks that cross in it, John's bench looking to the bandstand, two
more benches, two lamps, one of them smashed, a can, two old oaks. Round it, all four sides: the armory with its drill hall behind the tall
windows, wooden houses to the north and east, the highway with a few shops and the railway behind them to the south, and to the west the
levee and the river. The crow, the pigeon and John's notebook belong to the people and come with them.
Blender metres, y north. Plan: v5_armory_park.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade, lerp, mesh_wires, car
from _props import deep_gallatin as G, deep_out as O, deep_graustark as K, deep_wreck as W
from _props.deep_desert import smooth, noise
from _props.deep_river import _moss, wood_edge, leafy
from _props.deep_suburb import sheet, turf
from _props.deep_car import make_deep_car

ZUP = 2.9                                                 # the whole park lies on the town's civic shelf
BX, BY, BR, BH = 238., -326., 3.4, .72                    # the bandstand: its middle, its radius, its deck
AX0, AX1, AY0, AY1 = 188., 212., -354.2, -322.2            # the armory
OLDWHITE, GREENR, BARE, BRICKR, STONE = (.74, .72, .65, 1), (.27, .42, .35, 1), (.42, .36, .29, 1), (.47, .23, .16, 1), (.66, .62, .54, 1)
IRON = K.IRON


def bandstand():
    """eight posts on an eight-sided deck; the paint going, two panels of its rail gone, boards missing in its skirt, a sheet off its roof"""
    g = random.Random(5); A = [math.pi / 8 + k * math.pi / 4 for k in range(8)]; P = lambda r, a: (BX + r * math.cos(a), BY + r * math.sin(a)); o = lambda r: [P(r, a) for a in A]
    s = Shape("Bandstand_Deck", 30)
    n = 32; w = 2 * BR / n
    for i in range(n):                                                 # floor boards, each cut to the eight sides, two of them gone
        y = -BR + w * (i + .5); hx = min(BR * math.cos(math.pi / 8), BR * (math.cos(math.pi / 8) + math.sin(math.pi / 8)) - abs(y)) - .02
        if abs(y) > BR * math.cos(math.pi / 8): continue
        for a, b in (((-hx, -hx * .05), (hx * .0 - hx * .03, hx)) if i % 2 else ((-hx, hx * .35), (hx * .36, hx))):
            if (i, a < 0) in ((9, True), (22, False)): b = a + (b - a) * .45
            s.box((BX + (a + b) / 2, BY + y, BH - .02 + g.uniform(0, .007)), (b - a - .01, w - .012, .04), shade((.47, .42, .36, 1), g.uniform(.80, 1.14)), ch=.004)
    s.prism(o(BR - .12), .10, (.12, .11, .10, 1), 'z', (0, 0, BH - .30)); s.prism(o(BR - .35), BH - .3, (.10, .095, .09, 1), 'z', (0, 0, (BH - .3) / 2))
    for k in range(8):
        a, b = o(BR)[k], o(BR)[(k + 1) % 8]; L = math.dist(a, b); yw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        with s.at((a[0], a[1], 0), yw):                                # (this side's outside is -y)
            s.box((L / 2, .03, BH - .11), (L + .05, .05, .20), shade(OLDWHITE, .92), ch=.008); s.box((L / 2, .03, .10), (L, .05, .14), shade(OLDWHITE, .8), ch=.008); s.box((L / 2, -.01, BH - .02), (L + .08, .09, .035), shade(OLDWHITE, .98), ch=.008); m = int(L / .15)
            for i in range(m):
                if g.random() < (.34 if k in (2, 7) else .07): continue
                u = L * (i + .5) / m; s.box((u, .045, .34), (.10, .022, .44), shade(OLDWHITE if g.random() < .7 else BARE, g.uniform(.74, 1.0)), pitch=g.uniform(-3, 3) if g.random() < .2 else 0, ch=.003)
    for i in range(3): z = BH * (3 - i) / 4; s.box((BX, BY - BR * math.cos(math.pi / 8) - .17 - .31 * i, z - .025), (1.9, .34, .05), shade((.46, .41, .35, 1), (1., .88, 1.08)[i]), ch=.008); s.box((BX, BY - BR * math.cos(math.pi / 8) - .02 - .31 * i, z / 2 + .06), (1.84, .03, z - .1), shade(OLDWHITE, .78), ch=.004)
    for k in (-1, 1): s.prism([(0, -.1), (0, BH * .92), (-.30, BH * .68), (-.62, BH * .45), (-.96, BH * .22), (-.96, -.1)], .06, shade(OLDWHITE, .85), 'x', (BX + k * .97, BY - BR * math.cos(math.pi / 8) - .02, 0))
    s.emit()
    s = Shape("Bandstand_Posts", 36); Q = o(BR - .30); zt = BH + 2.72
    for k, (x, y) in enumerate(Q):
        with s.at((x, y, BH), math.degrees(A[k])):
            s.box((0, 0, .10), (.26, .26, .20), OLDWHITE, ch=.015); s.lathe([(.12, .20), (.13, .24), (.09, .30), (.085, .36), (.10, .50), (.105, .90), (.08, 1.0), (.10, 1.06), (.08, 1.12), (.085, 2.1), (.065, 2.20), (.10, 2.26), (.10, 2.32)], OLDWHITE, 14); s.box((0, 0, 2.50), (.20, .20, .40), OLDWHITE, ch=.012)
            for _ in range(7): a, zz = g.uniform(0, 6.28), g.choice((g.uniform(.25, .95), g.uniform(1.15, 2.05))); s.box((.094 * math.cos(a), .094 * math.sin(a), zz), (.022, g.uniform(.03, .07), g.uniform(.06, .22)), shade(BARE, g.uniform(.8, 1.15)), yaw=math.degrees(a), ch=0)           # bare wood where the paint has come away
    gone = {5: 'steps', 1: 'fallen', 3: 'half'}
    for k in range(8):
        a, b = Q[k], Q[(k + 1) % 8]; L = math.dist(a, b); yw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        with s.at((a[0], a[1], BH), yw):
            # the header and its fretwork: two quarter rounds cut with holes, a row of spindles between them
            s.box((L / 2, 0, 2.62), (L, .13, .18), OLDWHITE, ch=.01); s.box((L / 2, 0, 2.26), (L - .2, .05, .05), OLDWHITE, ch=.005); m = 13; [s.box((.12 + (L - .24) * (i + .5) / m, 0, 2.40), (.028, .028, .27), shade(OLDWHITE, g.uniform(.84, 1.0)), ch=0) for i in range(m) if g.random() > .10]
            for q in (-1, 1): s.panel([(0, 0), (.50, 0), (.42, -.06), (.24, -.14), (.12, -.30), (.05, -.52), (0, -.52)], lambda u, v, q=q: (L / 2 + q * (L / 2 - .10 - u), 0, 2.24 + v), .035, OLDWHITE, holes=[[(.10 + .055 * math.cos(t), -.11 + .055 * math.sin(t)) for t in [6.2832 * i / 8 for i in range(8)]]], step=.5, out=(0, -1, 0), lift=.017, grid=False) if (k, q) != (2, 1) else None
            if k in gone and gone[k] != 'half': continue
            e = L * .55 if k in gone else L - .10; s.box(((.1 + e) / 2, 0, .90), (e - .1, .09, .05), shade(OLDWHITE, .96), ch=.01); s.box(((.1 + e) / 2, 0, .14), (e - .1, .05, .06), shade(OLDWHITE, .9), ch=.006); m = int((e - .1) / .135)
            for i in range(m):
                if g.random() < .09: continue
                s.lathe([(.016, 0), (.022, .08), (.014, .14), (.024, .30), (.014, .46), (.022, .60), (.016, .70)], shade(OLDWHITE, g.uniform(.80, 1.0)), 6, c=(.1 + (e - .1) * (i + .5) / m, 0, .17))
    s.emit()
    s = Shape("Bandstand_Roof", 24); e = .55; rings = ((BR + e, zt - .10), (BR * .62, zt + .62), (BR * .26, zt + 1.45), (.34, zt + 1.86))
    for k in range(8):
        for i, ((r0, z0), (r1, z1)) in enumerate(zip(rings, rings[1:])):
            a0, a1 = A[k], A[(k + 1) % 8]; p0, p1, q1, q0 = P(r0, a0), P(r0, a1), P(r1, a1), P(r1, a0); m = max(1, int(math.dist(p0, p1) / .42))
            for j in range(m):
                t0, t1 = j / m, (j + 1) / m; f = lambda a, b, t, z: (lerp(a[0], b[0], t), lerp(a[1], b[1], t), z); c = shade(GREENR, g.uniform(.84, 1.14)) if g.random() > .13 else shade((.44, .30, .20, 1), g.uniform(.9, 1.1))
                if (k, i, j) == (6, 0, 3): continue                   # the sheet the wind took
                V = [f(p0, p1, t0, z0), f(p0, p1, t1, z0), f(q0, q1, t1, z1), f(q0, q1, t0, z1)]; s.add(V + [(x, y, z - .035) for x, y, z in V], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], c); s.bar((V[0][0], V[0][1], V[0][2] + .012), (V[3][0], V[3][1], V[3][2] + .012), .022, .05, shade(c, .92))
            s.tube([(p0[0], p0[1], z0 + .02), (q0[0], q0[1], z1 + .02)], .045, shade(GREENR, .9), 6)
        a, b = P(BR + e - .02, A[k]), P(BR + e - .02, A[(k + 1) % 8]); s.bar((*a, zt - .16), (*b, zt - .16), .05, .17, shade(OLDWHITE, .88)); s.bar((*P(BR - .3, A[k]), zt - .02), (*P(.3, A[k]), zt + 1.76), .07, .12, shade(BARE, .9)); a, b = P(BR * .62, A[k]), P(BR * .62, A[(k + 1) % 8]); s.bar((*a, zt + .50), (*b, zt + .50), .06, .09, shade(BARE, .85))
    for i in range(5): t = (i + .5) / 5; a, b = P(BR + e - .1 - t * 1.5, A[6]), P(BR + e - .1 - t * 1.5, A[7]); s.bar((*a, zt - .13 + t * .55), (*b, zt - .13 + t * .55), .09, .02, shade(BARE, 1.05))                 # the laths that show there
    s.lathe([(.36, 1.80), (.40, 1.86), (.34, 1.92), (.20, 2.0), (.10, 2.14), (.16, 2.22), (.16, 2.30), (.06, 2.40), (.025, 2.5), (.015, 2.95), (0, 2.96)], shade(GREENR, .8), 12, c=(BX, BY, zt)); s.emit()
    # what fell from it, and what has come up round it
    s = Shape("Bandstand_Fallen_Rail", 36)
    with s.at((BX + 5.3, BY + 2.4, .17), 23):
        s.box((0, 0, .03), (2.3, .05, .09), shade(OLDWHITE, .9), ch=.008); s.box((.05, .72, .03), (2.3, .06, .06), shade(OLDWHITE, .82), ch=.006); [s.rod((-1. + .135 * i, .02, .04), (-.97 + .135 * i, .71, .03), .017, shade(OLDWHITE, .8 + .02 * (i % 6)), 5) for i in range(16) if i not in (3, 8, 9)]
    for i, (x, y, a) in enumerate(((BX - 1.4, BY - 4.9, 20), (BX + 2.7, BY - 4.0, 80), (BX - 4.3, BY + .8, 150))):
        with s.at((x, y, .18 + .034), a, pitch=90): s.lathe([(0, -.06), (.028, -.06), (.033, -.05), (.033, .05), (.028, .06), (0, .057)], ((.62, .18, .14, 1), (.66, .66, .62, 1), (.20, .30, .46, 1))[i], 12)
    s.emit(); w = []
    for i in range(190):
        a = g.uniform(0, 6.283); r = BR + g.uniform(.02, .75) ** 1.0
        if abs(math.sin(a) * r + BR) < 1.3 and abs(math.cos(a) * r) < 1.1 and math.sin(a) < 0: continue
        w.append((BX + r * math.cos(a), BY + r * math.sin(a), .16, g.uniform(1.0, 3.2)))
    G.weeds("Bandstand_Weeds", w, seed=3); s = Shape("Bandstand_Vine", 50); x, y = Q[2]; last = None
    for i in range(46): t = i / 46; a = 5.5 * t * 2.2; p = (x + .13 * math.cos(a), y + .13 * math.sin(a), .1 + t * (zt + .2)); (s.tube([last, p], .014, (.28, .22, .14, 1), 5) if last else None); last = p; [leafy(s, (p[0] + g.uniform(-.16, .16), p[1] + g.uniform(-.16, .16), p[2] + g.uniform(-.08, .1)), g.uniform(.07, .13), shade(K.LEAVES[i % 4], 1.05), i * 3 + q, n=3, sprigs=3) for q in range(2)]
    for i in range(26): t = i / 26; a = A[2] + (A[3] - A[2]) * t; r = BR + .35 + .2 * math.sin(i); leafy(s, (BX + r * math.cos(a), BY + r * math.sin(a), zt + .02 + .1 * math.sin(i * 2.)), g.uniform(.10, .20), shade(K.LEAVES[i % 4], 1.05), i + 300, n=4, sprigs=4)
    s.emit()


def armory():
    """brick, tall round-headed windows over the heads of anyone looking in, towers at its corners; a drill hall behind them, trusses and all"""
    g = random.Random(8); H = 9.5; CX, CY = (AX0 + AX1) / 2, (AY0 + AY1) / 2; s, gl = Shape("Armory_Walls", 36), Shape("Armory_Panes", 36); DK, FR = shade(BRICKR, .8), (.22, .26, .24, 1); dx, dy = (AX1 - AX0) / 2, (AY1 - AY0) / 2
    for nm, x, y, yaw, half in (('E', AX1, CY, 90, dy), ('W', AX0, CY, -90, dy), ('S', CX, AY0, 0, dx), ('N', CX, AY1, 180, dx)):
        long = half == dy; us = [-12.4, -6.2, 0., 6.2, 12.4] if long else [-8.4, 8.4] if nm == 'S' else [-8.4, -2.8, 2.8, 8.4]; wn = [(u, 1.9, 2.5, 6.2, .95) for u in us]
        door = {'E': (3.1, 1.5, .25, 2.6, 0.), 'S': (0., 3.6, .25, 3.6, 1.8), 'W': (-3.1, 3.2, .0, 3.4, 0.), 'N': (0., 1.3, .1, 2.4, 0.)}[nm]
        with s.at((x, y, 0), yaw):
            with gl.at((x, y, 0), yaw):
                e = .5 if long else 0.; W.holed(s, -half + e, half - e, -.4, H, .5, BRICKR, [W.arch(u, w, a, b, r) for u, w, a, b, r in wn] + [W.arch(door[0], door[1], door[2], door[3], door[4])])
                for i, (u, w, a, b, r) in enumerate(wn): W.trim(s, u, w, a, b, r, shade(BRICKR, 1.18), .24, .09, foot=False); W.sash(s, gl, u, w, a, b, r, FR, cols=4, rows=6, y=.24, seed=i + int(yaw), whole=.66); s.box((u, -.07, a - .10), (w + .5, .42, .20), STONE, ch=.02)
                n = [(-half, 1.1)] + [((p + q) / 2, .9) for p, q in zip(us, us[1:])] + [(half, 1.1)]
                for u, w in n: u2 = max(-half + w / 2, min(half - w / 2, u)); (s.box((u2, -.11, H * .46), (w, .22, H * .92 + .6), shade(BRICKR, 1.05), ch=.015), s.box((u2, -.14, H * .92 + .14), (w + .12, .30, .16), STONE, ch=.02), s.box((u2, -.13, .55), (w + .1, .28, 1.3), shade(STONE, .9), ch=.02)) if abs(u2 - door[0]) > (w + door[1]) / 2 + .3 else None
                for a, b in ((-half, door[0] - door[1] / 2 - .26), (door[0] + door[1] / 2 + .26, half)): s.box(((a + b) / 2, -.07, .40), (b - a, .14, 1.4), STONE, ch=.02); s.box(((a + b) / 2, -.09, 1.14), (b - a, .20, .10), shade(STONE, 1.08), ch=.015)
                m = int(half * 2 / .46); [s.box((-half + half * 2 * (i + .5) / m, -.09, H - .52), (.20, .18, .34), shade(BRICKR, 1.1), ch=0) for i in range(m)]; s.box((0, -.11, H - .28), (half * 2 + .1, .24, .16), shade(BRICKR, 1.02), ch=.01); s.box((0, -.12, H - .12), (half * 2 + .16, .30, .14), STONE, ch=.02)
                # battlements
                m = int(half * 2 / 2.1); L = half * 2 / m; s.box((0, .14, H + .35), (half * 2 - (0 if not long else .9), .42, .84), shade(BRICKR, .97), ch=.01); [(s.box((-half + L * (i + .5), .14, H + 1.05), (L * .55, .42, .62), shade(BRICKR, g.uniform(.94, 1.06)), ch=.01), s.box((-half + L * (i + .5), .14, H + 1.39), (L * .55 + .12, .54, .09), STONE, ch=.015)) for i in range(m)]
                for _ in range(int(half * 7)):                       # bricks that stand out, and a few that fell
                    u, z = g.uniform(-half + .6, half - .8), 1.3 + .081 * int(g.uniform(0, 88))
                    if any(abs(u + .1 - q[0]) < q[1] / 2 + .5 and q[2] - .4 < z < q[3] + q[4] + .5 for q in wn + [door]): continue
                    for r_ in range(g.choice((1, 2, 3))): [s.box((u + .22 * c + (.11 if r_ % 2 else 0), -.006, z + .081 * r_), (.205, .014, .066), shade(BRICKR, g.choice((.76, .86, 1.16))), ch=0) for c in range(g.choice((1, 2, 3)))]
                # the doors
                u, w, a, b, r = door; W.trim(s, u, w, a, b, r, STONE, .26, .14, foot=False); dc = (.20, .26, .22, 1)
                if nm == 'W': [s.box((u, .20, a + .17 + .285 * i), (w, .05, .27), shade((.40, .42, .40, 1), (1., .93)[i % 2]), ch=.01) for i in range(12)]
                else:
                    for q in (-1, 1) if w > 1.4 else (0,):
                        ww = w / 2 if w > 1.4 else w; c = u + q * ww / 2; s.box((c, .22, (a + b) / 2), (ww - .02, .07, b - a), dc, ch=.008); [W.raised(s, c - ww * .36, c + ww * .36, a + (b - a) * p, a + (b - a) * t, dc, .185) for p, t in ((.07, .33), (.38, .64), (.69, .95))]; s.box((c - q * (ww / 2 - .10), .15, a + 1.05), (.04, .05, .24), IRON, ch=.005)
                    if r: W.sash(s, gl, u, w, b, b + .02, r - .04, FR, cols=6, rows=1, y=.24, seed=3, whole=.8); s.box((u, .18, b + .02), (w, .12, .14), STONE, ch=.01)
                k = 2 if nm in 'SE' else 0
                for i in range(k): s.box((u, -.35 - .34 * i, .085 * (k - i) - .0), (w + .8 + .5 * i, .38, .17 * (k - i)), shade(STONE, 1.05 - .08 * i), ch=.02)
                if nm in 'SE': s.box((u, -.04, a + .0), (w, .5, .10), STONE, ch=.01)
                if nm == 'E': s.box((-3.1, -.045, 1.78), (1.25, .07, .82), (.42, .34, .18, 1), ch=.01); s.box((-3.1, -.085, 1.78), (1.13, .02, .70), (.50, .42, .24, 1), ch=.004)
                if nm == 'E':                                            # a lamp on an iron arm over the side door, a downpipe
                    s.tube([(u, -.02, 3.5), (u, -.3, 3.75), (u, -.62, 3.72), (u, -.7, 3.5)], .022, IRON, 7); s.lathe([(0, .18), (.05, .16), (.20, .02), (.21, 0), (.05, .08), (0, .08)], FR, 14, c=(u, -.7, 3.32)); s.lump((u, -.7, 3.34), .06, (.96, .84, .54, 1), noise=0, n=8, m=6); s.tube([(-9.3, -.16, H - .6), (-9.3, -.16, .3), (-9.3, -.4, .2)], .06, (.34, .36, .34, 1), 8)
    for x in (AX0, AX1):
        for y in (AY0, AY1): a, b = x + (-.15 if x == AX0 else .15), y + (-.15 if y == AY0 else .15); s.box((a, b, H / 2 + .5), (2.3, 2.3, H + 1.6), shade(BRICKR, .96), ch=.03); s.box((a, b, H + 1.25), (2.6, 2.6, .18), STONE, ch=.03); s.box((a, b, H + 1.9), (2.3, 2.3, 1.2), shade(BRICKR, .96), ch=.02); [s.box((a + e, b + f, H + 2.75), (.62, .62, .6), BRICKR, ch=.01) for e in (-.84, 0, .84) for f in (-.84, 0, .84) if e or f]; s.box((a, b, .6), (2.5, 2.5, 1.6), STONE, ch=.03); [s.box((a + e * 1.16, b + f * 1.16, 6.), (.05 if e else .30, .05 if f else .30, 1.8), (.10, .10, .11, 1), ch=0) for e, f in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    s.emit(); gl.emit()
    s = Shape("Armory_Hall", 36); TIN, WDB = (.38, .36, .33, 1), (.34, .25, .17, 1); s.box((CX, CY, .10), (22.9, 30.9, .2), (.44, .35, .25, 1), ch=0)
    for i in range(10): s.box((CX - 10.2 + 2.27 * i, CY, .204), (.05, 30.6, .006), (.60, .54, .40, 1) if i in (2, 7) else (.36, .28, .20, 1), ch=0)
    for k in (-1, 1): s.prism([(0, H + .55), (k * 11.55, H - .45), (k * 11.55, H - .30), (0, H + .70)], 31., TIN, 'y', (CX, CY, 0))
    for i in range(7):
        y = AY0 + 2.4 + 4.55 * i; s.box((CX, y, H - 2.0), (22.9, .16, .22), IRON, ch=0); s.bar((AX0 + .5, y, H - .70), (CX, y, H + .38), .16, .2, IRON); s.bar((AX1 - .5, y, H - .70), (CX, y, H + .38), .16, .2, IRON)
        for j in range(8): u = AX0 + .6 + 2.85 * j; z = lambda u: H - .7 + 1.08 * (1 - abs(u - CX) / 11.5); s.bar((u, y, H - 1.95), (u + 1.42, y, z(u + 1.42)), .09, .09, IRON); s.bar((u + 1.42, y, z(u + 1.42)), (u + 2.85, y, H - 1.95), .09, .09, IRON)
        if i % 2: s.rod((CX, y, H - 2.0), (CX, y, H - 2.9), .012, IRON, 5); s.lathe([(.05, .32), (.10, .28), (.30, .02), (.32, 0), (.06, .16), (0, .16)], (.24, .32, .28, 1), 16, c=(CX, y, H - 3.2)); s.lump((CX, y, H - 3.14), .09, (.90, .80, .54, 1), noise=0, n=8, m=6)
    for i in range(4): s.box((AX0 + 2.2, CY - 8 + 3 * i, .2 + .24 * 2), (2.6, 2.4, .96), WDB, ch=.02) if i < 2 else s.box((AX0 + 1.6 + .5 * i, CY - 8 + 3 * i, .7), (1.2, 1.2, 1.0), shade(WDB, 1.1), ch=.02)
    for i in range(9): s.box((AX0 + 1.4, AY1 - 6.5, .45 + .1 * i), (1.0, 2.2, .05), (.34, .33, .30, 1), yaw=2 * (i % 3), ch=0)
    s.box((AX0 + .9, CY + 3, 3.9), (.8, 20, .16), WDB, ch=0); [s.rod((AX0 + 1.28, CY - 7 + 1.25 * i, 3.98), (AX0 + 1.28, CY - 7 + 1.25 * i, 4.95), .03, IRON, 6) for i in range(17)]; s.rod((AX0 + 1.28, CY - 7, 4.95), (AX0 + 1.28, CY + 13, 4.95), .035, IRON, 6); [s.bar((AX0 + .6, CY - 6 + 4.5 * i, 2.9), (AX0 + 1.2, CY - 6 + 4.5 * i, 3.84), .10, .10, IRON) for i in range(5)]
    s.emit()
    s = Shape("Armory_Roof", 30); n = 24
    for k in (-1, 1):
        s.prism([(0, H + .70), (k * 11.6, H - .28), (k * 11.6, H - .22), (0, H + .76)], 31.2, (.42, .42, .40, 1), 'y', (CX, CY, 0)); [s.bar((CX + k * .1, AY0 + .8 + 1.3 * i, H + .78), (CX + k * 11.5, AY0 + .8 + 1.3 * i, H - .18), .05, .05, (.38, .38, .36, 1)) for i in range(n)]
    for i in range(4): s.box((CX, AY0 + 5 + 7.4 * i, H + 1.0), (1.2, 2.2, .7), (.40, .42, .40, 1), ch=.02); s.prism([(-.8, 0), (.8, 0), (0, .35)], 2.5, (.36, .38, .36, 1), 'y', (CX, AY0 + 5 + 7.4 * i, H + 1.35))
    s.emit()


def park(z):
    g = random.Random(12); s = Shape("Park_Walks", 30)
    G.walk(s, 232., 1.7, -355.9, -337.95, z=.185, seed=2, broken=(4, 9)); G.walk(s, 232., 1.7, -336.05, -316.1, z=.185, seed=3, broken=(3, 10)); 
    with s.at((0, 0, 0), -90): G.walk(s, 337., 1.7, 213.1, 231.1, z=.185, seed=4, broken=(5,)); G.walk(s, 337., 1.7, 232.9, 249.9, z=.185, seed=5, broken=(3, 8))           # the same walk, lying east and west: (x, y) -> (y, -x)
    s.box((232., -337., .14), (1.78, 1.88, .10), shade(K.WALK, .96), ch=.01); G.walk(s, BX, 1.5, -336.1, -330.25, z=.185, seed=6); s.box((AX1 + .95, -335.95, .11), (1.7, 3.9, .15), shade(K.WALK, .97), ch=.01); K.drive(s, 'X', AX0 - .05, 182.45, -335.1, 4.2, .19, seed=8, z_end=.055); K.drive(s, 'Y', AY0 - .9, -355.98, 200., 4.6, .17, seed=9); s.emit()
    s = Shape("Park_Benches", 36); K.park_bench(s, 229.5, -345., z(229.5, -345), 180, seed=1, missing=3); K.park_bench(s, 245., -345., z(245, -345), 180, seed=2); K.park_bench(s, 222., -328., z(222, -328), 90, seed=3, missing=1); s.emit()
    s = Shape("Park_Lamps", 36); K.park_lamp(s, 230., -339.2, z(230, -339)); K.park_lamp(s, 234.3, -334.6, z(234, -334), broken=True); s.emit()
    s = Shape("Park_Small_Things", 36); x, y = 226.6, -345.3; zg = z(x, y); s.lathe([(0, 0), (.24, 0), (.24, .05), (.27, .80), (.29, .82), (.29, .86), (.25, .86), (.25, .62), (0, .62)], (.18, .22, .20, 1), 18, c=(x, y, zg)); [s.box((x + .262 * math.cos(a), y + .262 * math.sin(a), zg + .44), (.02, .05, .66), (.24, .29, .26, 1), yaw=math.degrees(a), ch=0) for a in [6.2832 * i / 14 for i in range(14)]]; [s.lump((x + .09 * math.cos(2 * i), y + .09 * math.sin(2 * i), zg + .80), .10, ((.70, .66, .56, 1), (.56, .42, .26, 1), (.74, .72, .68, 1))[i], noise=.3, seed=i, n=8, m=6, rough=.1) for i in range(3)]
    with s.at((241.6, -350.6, z(241, -350)), 0): s.lathe([(0, 0), (.42, 0), (.42, .10), (.20, .14), (.17, .70), (.30, .82), (.44, .88), (.46, .98), (.40, .98), (.34, .92), (0, .90)], STONE, 24)          # a drinking fountain nobody has turned on for years
    s.rod((241.6, -350.6, z(241, -350) + .9), (241.6, -350.6, z(241, -350) + 1.02), .02, (.5, .44, .3, 1), 7); s.emit()
    r = Shape("Park_Rail", 36)
    def rail(p, q):
        L = math.dist(p, q); n = max(1, round(L / 2.4)); [r.lathe([(.05, -.2), (.05, .58), (.065, .60), (.05, .66), (0, .69)], IRON, 9, c=(lerp(p[0], q[0], i / n), lerp(p[1], q[1], i / n), .14)) for i in range(n + 1)]; [r.rod((*p, .14 + h), (*q, .14 + h), .024, IRON, 7) for h in (.30, .54)]
    for p, q in (((249.75, -354.), (249.75, -339.2)), ((249.75, -334.8), (249.75, -318.2)), ((247.8, -316.3), (233.8, -316.3)), ((230.2, -316.3), (213.5, -316.3)), ((230.2, -355.7), (214.6, -355.7)), ((233.8, -355.7), (247.8, -355.7))): rail(p, q)
    r.emit(); K.live_oak("Park_Oak_0", 220.5, -350.5 + 1.2, .08, h=11.5, spread=8.6, r=.72, seed=61, detail=2); K.live_oak("Park_Oak_1", 246.3, -321.3, .08, h=10.5, spread=7.6, r=.62, seed=62, detail=2); K.small_tree("Park_Tree", 217.2, -320.4, .12, h=6., spread=2.5, r=.15, seed=63, detail=2)
    b = Shape("Park_Bushes", 60); [K.bush(b, AX1 + .95, AY0 + 2.6 + 2.35 * i, .12, g.uniform(.55, .8), g.uniform(.8, 1.3), seed=i, flowers=(.80, .76, .70, 1) if i % 4 == 1 else None) for i in range(12) if abs(AY0 + 2.6 + 2.35 * i + 335.9) > 2.6]; [K.bush(b, x, y, .12, .6, .9, seed=40 + i) for i, (x, y) in enumerate(((247.9, -352.8), (246.6, -353.6), (215.6, -353.9), (248.3, -318.6), (226.5, -318.1), (227.8, -318.), (236.3, -317.9)))]; b.emit()
    G.weeds("Park_Weeds", [(g.uniform(213.6, 249.4), g.uniform(-355.5, -316.5), .15, g.uniform(.5, 1.5)) for _ in range(260)] + [(232 + g.choice((-.9, .9)) + g.uniform(-.06, .06), g.uniform(-355, -317), .16, g.uniform(.7, 1.6)) for _ in range(110)] + [(g.uniform(213.5, 249.5), -337 + g.choice((-.9, .9)) + g.uniform(-.06, .06), .16, g.uniform(.7, 1.6)) for _ in range(110)], seed=5)
    f = Shape("Park_Leaves", 60); P_ = [(220.5, -349.3, 7.5), (246.3, -321.3, 6.5)]
    for i in range(300): a, q = g.uniform(0, 6.283), P_[i % 2]; d = q[2] * math.sqrt(g.random()); x, y = q[0] + d * math.cos(a), q[1] + d * math.sin(a); t = g.uniform(0, 6.28); (f.add([(x + .05 * math.cos(t), y + .05 * math.sin(t), .182), (x - .022 * math.sin(t), y + .022 * math.cos(t), .19), (x - .05 * math.cos(t), y - .05 * math.sin(t), .182), (x + .022 * math.sin(t), y - .022 * math.cos(t), .19)], [[0, 1, 2, 3]], shade(g.choice(((.40, .28, .13, 1), (.34, .26, .14, 1), (.46, .36, .16, 1))), g.uniform(.8, 1.2)), closed=False) if 213.4 < x < 249.6 and -355.6 < y < -316.4 else None)
    f.emit()


def train():
    """two tracks behind the shops, a string of old cars standing on the near one"""
    s = Shape("Railway", 36); X0, X1 = -60., 560.; y0 = -407.; s.prism([(-5.6, -.1), (5.6, -.1), (4.4, .42), (-4.4, .42)], X1 - X0, (.38, .36, .33, 1), 'x', ((X0 + X1) / 2, y0 - 2.1, 0))
    for y in (y0, y0 - 4.2):
        for e in (-.72, .72): s.box(((X0 + X1) / 2, y + e, .60), (X1 - X0, .07, .14), (.34, .24, .18, 1), ch=0); s.box(((X0 + X1) / 2, y + e, .52), (X1 - X0, .15, .03), (.30, .22, .17, 1), ch=0)
        [s.box((120 + .62 * i, y, .45), (.24, 2.5, .14), shade((.27, .22, .18, 1), .85 + .05 * (i % 6)), ch=0) for i in range(390)]
    s.emit()
    for i, (x, c, k) in enumerate(((186., (.42, .18, .13, 1), 'box'), (200., (.20, .21, .22, 1), 'tank'), (214., (.46, .30, .14, 1), 'box'), (228., (.22, .32, .28, 1), 'box'), (242., (.42, .18, .13, 1), 'hopper'), (256., (.44, .42, .38, 1), 'hopper'), (270., (.28, .22, .20, 1), 'box'))):
        s = Shape(f"Freight_Car_{i}", 36); DK = (.13, .12, .12, 1)
        with s.at((x, y0, .67)):
            s.box((0, 0, .95), (12.4, 2.5, .22), DK, ch=.02)
            for b in (-4.4, 4.4):
                for e in (-.85, .85): [s.lathe([(0, -.06), (.42, -.06), (.42, .03), (.47, .05), (.47, .08), (0, .08)], (.22, .20, .19, 1), 16, 'y', (b + e, k_ * .74, .42)) for k_ in (-1, 1)]; s.rod((b + e, -.95, .42), (b + e, .95, .42), .07, DK, 7)
                for k_ in (-1, 1): s.prism([(-1.35, .28), (-1.35, .56), (-.5, .78), (.5, .78), (1.35, .56), (1.35, .28), (.4, .40), (-.4, .40)], .14, DK, 'y', (b, k_ * .95, 0))
                s.box((b, 0, .66), (.5, 2.0, .2), DK, ch=0)
            [s.box((k_ * 6.55, 0, .85), (.7, .26, .24), DK, ch=.02) for k_ in (-1, 1)]
            if k == 'box':
                s.box((0, 0, 2.55), (12.1, 2.8, 3.0), c, ch=.03); s.prism([(-1.45, 0), (1.45, 0), (1.3, .14), (0, .30), (-1.3, .14)], 12.3, shade(c, .8), 'x', (0, 0, 4.05)); [s.box((-5.7 + .86 * j, k_ * 1.42, 2.55), (.10, .07, 2.9), shade(c, .88), ch=0) for j in range(15) for k_ in (-1, 1) if abs(-5.7 + .86 * j) > 1.1]
                for k_ in (-1, 1): s.box((0, k_ * 1.46, 2.5), (2.1, .09, 2.75), shade(c, 1.1), ch=.01); [s.box((0, k_ * 1.53, 1.5 + .68 * j), (2.0, .05, .07), shade(c, .8), ch=0) for j in range(4)]; s.box((.9, k_ * 1.54, 2.2), (.05, .05, 1.2), DK, ch=0); [s.box((5.75, k_ * 1.47, 1.4 + .42 * j), (.42, .04, .04), DK, ch=0) for j in range(6)]
            elif k == 'tank': s.lathe([(0, -5.9), (.7, -5.8), (1.2, -5.5), (1.38, -5.1), (1.38, 5.1), (1.2, 5.5), (.7, 5.8), (0, 5.9)], c, 26, 'x', (0, 0, 2.42)); s.lathe([(.62, 0), (.62, .62), (.5, .72), (0, .74)], c, 18, c=(0, 0, 3.66)); [s.box((b, 0, 1.25), (.5, 2.3, .7), DK, ch=.02) for b in (-4.2, 4.2)]; [s.tube([(-5., k_ * 1.5, 2.5), (5., k_ * 1.5, 2.5)], .03, DK, 6) for k_ in (-1, 1)]; [s.tube([(b, 1.40 * math.cos(a), 2.42 + 1.40 * math.sin(a)) for a in [6.2832 * j / 22 for j in range(22)]], .035, shade(c, .7), 5, loop=True) for b in (-3.4, 3.4)]
            else:
                s.prism([(-6., 3.6), (-6., 2.5), (-4.2, 1.6), (-1.6, 1.1), (1.6, 1.1), (4.2, 1.6), (6., 2.5), (6., 3.6)], 2.7, c, 'y', (0, 0, 0)); s.box((0, 0, 3.62), (12.3, 2.95, .16), shade(c, .85), ch=.01); [s.box((-5.4 + 1.2 * j, k_ * 1.40, 2.75), (.12, .10, 1.7), shade(c, .9), ch=0) for j in range(10) for k_ in (-1, 1)]; [s.prism([(-.9, 0), (.9, 0), (.35, -.55), (-.35, -.55)], 1.8, shade(c, .75), 'y', (b, 0, 1.25)) for b in (-2.2, 2.2)]
        s.emit()


def town():
    g = random.Random(33); KW, KR, KB = K.WALLS, K.ROOFS, K.BRICK; T = K.Town("Town", 128., 600., -402., 60.); DG = (.25, .31, .14, 1)
    xs = [(134., 172.9), (180., 252.45), (259.5, 335.), (342., 420.), (427., 600.)]; ys = [(-400., -368.6), (-358.45, -313.55), (-306.5, -225.), (-218., -140.), (-133., 60.)]; L = lambda **k: dict(k); near = {}
    near['park'] = T.block("Park", *xs[1], *ys[1], detail=1, seed=3, cell=1.3, base=(.26, .31, .15, 1), lots={'W': [dict(at=-335.1, house=None, car=None, back=3., dips=[(-337.2, -333.0)])]})
    near['N'] = T.block("North", *xs[1], *ys[2], detail=2, seed=4, cell=2., base=DG, lots={'S': [L(at=190.5, house='bungalow', wall=KW[4], car='L', fence='mesh', width=17, lit=('F0',)), L(at=209., wall=KW[1], roof=KR[1], car='L', fence='picket', width=18, lit=(1, 2)), L(at=227.5, house='bungalow', wall=KW[2], porch='gable', car='L', fence='hedge', width=18, lit=('F1', 'door')), L(at=244., w=9.2, wall=KW[6], roof=KR[2], car=None, fence='picket', width=13, turned=True, lit=('door', 0))],
                                                                                            'E': [L(at=-277., house='bungalow', wall=KW[5], car='R', width=17, detail=1, lit=('F0',)), L(at=-258., wall=KW[3], car='L', width=17, detail=1)], 'N': [L(at=a, wall=KW[i * 2 % 7], house=('cottage', 'bungalow')[i % 2], car='LR'[i % 2], detail=1, width=18) for i, a in enumerate((192., 211., 229., 242.))], 'W': [L(at=-280., wall=KW[0], car='R', width=17, detail=1), L(at=-260., house='bungalow', wall=KW[2], car='L', width=17, detail=1)]})
    near['E'] = T.block("East", *xs[2], *ys[1], detail=2, seed=5, cell=2., base=DG, lots={'W': [L(at=-350.3 + 1.6, w=9.4, wall=KW[3], roof=KR[2], car=None, fence='picket', width=13., lit=(0, 1)), L(at=-331.5, wall=KW[0], roof=KR[0], car='L', fence='hedge', width=15., hip=True, lit=('door', 2, 3))], 'N': [L(at=284., house='bungalow', wall=KW[1], car='R', width=17, lit=('F0',)), L(at=304., wall=KW[5], car='L', width=17, detail=1), L(at=323., house='bungalow', wall=KW[4], car='L', width=15, detail=1)], 'S': [L(at=a, house=('bungalow', 'cottage')[i % 2], wall=KW[(i + 2) % 7], car='LR'[i % 2], width=17, detail=1, lit=('F0',) if not i % 2 else (1,)) for i, a in enumerate((287., 306., 323.))]})
    near['NE'] = T.block("Northeast", *xs[2], *ys[2], detail=1, seed=6, cell=2.6, base=DG, lots={'W': [L(at=-296., house='bungalow', kind='front', w=7., d=11., porch='gable', wall=KW[6], car=None, fence='mesh', width=13, detail=2, lit=('door',)), L(at=-279.5, wall=KW[2], roof=KR[1], car='R', fence='picket', width=17, detail=2, lit=(0,)), L(at=-259., house='bungalow', wall=KW[0], car='L', width=17), L(at=-240., wall=KW[4], car='R', width=16)], 'S': [L(at=a, house=('cottage', 'bungalow')[i % 2], wall=KW[(i * 3) % 7], car='LR'[i % 2], width=18, fence=('picket', None, 'hedge')[i], lit=(2,) if not i % 2 else ('F0',)) for i, a in enumerate((287., 305.5, 323.))], 'N': [L(at=a, house=('bungalow', 'cottage')[i % 2], wall=KW[i], car='LR'[i % 2], width=18, detail=0) for i, a in enumerate((275., 294., 313.))]})
    near['S'] = T.block("Highway_Shops", *xs[1], *ys[0], detail=2, seed=7, cell=2.4, base=(.34, .33, .20, 1), lots={'N': [L(at=190.5, house='shop', back=5., w=13., d=12., col=KB[1], step=1, awning=(.34, .42, .36, 1)), L(at=203.2, house='shop', back=5., w=12., d=12., stories=2, col=KB[0], step=0, awning=(.46, .24, .18, 1)), L(at=214.9, house='shop', back=5., w=11., d=12., col=KB[3], canopy=True, step=2), L(at=233.5, house='shop', back=8.5, w=13.5, d=10., col=(.72, .68, .58, 1), step=0, canopy=True, dips=[(224.3, 228.3), (238.8, 242.8)])]})
    near['SE'] = T.block("Highway_East", *xs[2], *ys[0], detail=1, seed=8, cell=3., base=DG, lots={'N': [L(at=a, house=('cottage', 'bungalow', 'shop', 'bungalow')[i], back=(8.5, 8.5, 4., 8.5)[i], d=(9., 7.6, 11., 7.6)[i], wall=KW[(i * 2 + 1) % 7], col=KB[2], car=('L', 'R', None, 'L')[i], width=17, lit=((0, 1), ('F0',), True, ('F0',))[i]) for i, a in enumerate((271., 289., 306.5, 323.))]})
    near['W'] = T.block("West_Side", *xs[0], *ys[1], detail=1, seed=9, cell=3., base=DG, lots={}); T.block("West_North", *xs[0], *ys[2], detail=1, seed=10, cell=4., base=DG, lots={'E': [L(at=-290., house='bungalow', wall=KW[1], car='L', width=17, lit=('F0',)), L(at=-268., wall=KW[3], car='R', width=17), L(at=-246., house='bungalow', wall=KW[5], car='L', width=17)]}); T.block("West_South", *xs[0], *ys[0], detail=0, seed=11, cell=6., base=DG, lots={}); T.block("West_Far", *xs[0], *ys[3], detail=0, seed=12, cell=8., base=DG, lots={'E': [L(at=a, house='bungalow', wall=g.choice(KW), car='L') for a in (-200., -178., -157.)]}); T.block("West_Farther", *xs[0], *ys[4], detail=0, seed=13, cell=16., base=DG, lots={})
    for i in (1, 2, 3, 4):
        for j in range(5):
            if i < 3 and j < 3: continue
            a, b = xs[i]; c, d = ys[j]; q = {}
            for k, lo, hi in (('S', a, min(b, a + 80)), ('N', a, min(b, a + 80)), ('W', c + 20, min(d, c + 82) - 20)):
                if (k == 'S' and j == 0) or (k == 'N' and j == 4) or hi - lo < 15: continue
                m = max(1, int((hi - lo) / 20))
                for e in range(m):
                    if g.random() < .14 or (d - c < 50 and k == 'N'): continue
                    q.setdefault(k, []).append(L(at=lo + (hi - lo) * (e + .5) / m, house=g.choice(('cottage', 'bungalow', 'bungalow')), wall=g.choice(KW), roof=g.choice(KR), car=g.choice('LR'), detail=0, back=g.uniform(8.5, 10.5)))
            T.block(f"Block_{i}{j}", a, b, c, d, detail=0, seed=i * 10 + j + 40, cell=12., base=DG, lots=q)
    c = g.uniform; T.build(lines=[((134, -363.38), (600, -363.38)), ((134, -363.68), (600, -363.68)), ((256, -305), (256, -226)), ((256, -357), (256, -315))], cracks=[(c(180, 300), c(-368, -359), c(-.3, .3), c(4, 10)) for _ in range(16)] + [(c(253.5, 258.5), c(-356, -240), 1.57 + c(-.3, .3), c(4, 9)) for _ in range(8)] + [(c(180, 250), c(-312.5, -307.5), c(-.3, .3), c(4, 9)) for _ in range(8)]); return near


def shoulders():
    """what the grid of streets does not reach: the levee and the river to the west, rough ground along the railway, the woods"""
    g = random.Random(41); s = Shape("Levee", 60); hump = lambda x: 4.6 * (smooth(160., 146., x) if x > 142 else smooth(118., 138., x)) ; X = [104, 110, 114, 118, 122, 126, 130, 134, 138, 140, 142, 144, 146, 149, 152, 155, 158, 160, 162]; Y = [-760. + 20 * i for i in range(46)]
    lv = lambda x: -2.2 + 2.0 * smooth(104., 118., x) + hump(x) + (.18 if x < 160 else 0); sheet(s, X, Y, lambda x, y: lv(x) + (.12 * (noise(x * .2, y * .06, 2) - .5) if 106 < x < 160 else 0), lambda x, y: shade((.50, .45, .36, 1), .95) if 139.5 < x < 142.5 else turf(x, y, 4, (.27, .33, .15, 1)), deep=3.); s.emit()
    s = Shape("River", 60); sheet(s, [-420 + 24 * i for i in range(23)], [-760. + 46 * i for i in range(21)], lambda x, y: -1.9, lambda x, y: shade((.34, .33, .28, 1), .9 + .2 * noise(x * .02, y * .012, 3)), deep=.6); s.emit()
    s = Shape("Rough_Ground", 60); sheet(s, [162., 180, 200, 220, 240, 260, 280, 310, 340, 380, 430, 500, 600], [-760., -700, -640, -580, -540, -500, -470, -450, -438, -428, -418, -410, -402], lambda x, y: .02 + .10 * noise(x * .1, y * .1, 5) + 1.6 * smooth(-420, -470, y), lambda x, y: turf(x, y, 7, (.33, .34, .18, 1)), deep=.8); s.emit()
    w = Shape("Woods", 60); GR = ((.22, .28, .17, 1), (.26, .31, .19, 1), (.20, .26, .17, 1))
    for i in range(7): wood_edge(w, (560 - 62 * i, -424 - 6 * (i % 2)), (498 - 62 * i, -424 - 6 * ((i + 1) % 2)), h=14., deep=16., z=lambda x, y: .3, seed=i, cols=GR, fine=False, gap=1.15)
    for i in range(8): wood_edge(w, (600, -400 + 58 * i), (600, -342 + 58 * i), h=16., deep=12., seed=20 + i, cols=GR, fine=False, gap=1.5)
    for i in range(8): wood_edge(w, (560 - 58 * i, 60), (502 - 58 * i, 60), h=16., deep=12., seed=40 + i, cols=GR, fine=False, gap=1.5)
    for i in range(9): wood_edge(w, (-380, 60 - 90 * i), (-380, -30 - 90 * i), h=18., deep=12., seed=60 + i, cols=GR, fine=False, gap=2., z=lambda x, y: -1.5)
    w.emit(); k = 0
    for i, (x, y, h) in enumerate([(154. + g.uniform(-2, 3), -385. + 19 * i + g.uniform(-4, 4), g.uniform(9, 13)) for i in range(13)] + [(122. + g.uniform(-3, 3), -430. + 30 * i, g.uniform(10, 14)) for i in range(11)]): K.live_oak(f"Levee_Oak_{i}", x, y, lv(x) - .15, h=h, spread=h * .62, r=.5, seed=200 + i, detail=1 if i in (1, 2, 3, 4) else 0)


def round_about(near):
    g = random.Random(51)
    for i, (x, y, h, d) in enumerate(((218.4, -295.5, 11, 2), (199.6, -297., 9.5, 1), (236.5, -271., 12, 1), (203., -268., 12, 1), (187., -252., 11, 1), (222., -246., 12, 0), (267.4, -340.2, 9., 2), (283., -339., 12, 1), (300., -333., 12, 1), (318., -338., 12, 1), (266.2, -321.2, 7.5, 1), (281., -268., 12, 1), (300., -262., 12, 1), (318., -256., 12, 0), (266.3, -268.7, 9, 1), (247.5, -377., 9, 1), (183.6, -393., 9, 1), (262.5, -378.5, 8, 1), (279.6, -377., 8, 1), (298., -392., 10, 0), (165.5, -318., 10, 1), (162., -349., 11, 1))): K.live_oak(f"Oak_{i}", x, y, .08, h=h, spread=h * .68, r=.05 * h, seed=300 + i, detail=d)
    for i, (x, y, h) in enumerate(((242.6, -297.2, 5.5), (262.6, -288.2, 5.), (262.9, -303.6, 5.2), (231., -372.4 - 1, 4.6))): K.small_tree(f"Little_Tree_{i}", x, y, .12, h=h, spread=h * .4, seed=70 + i, detail=1)
    F = 0
    for i in range(120):
        x, y = g.uniform(184, 590), g.uniform(-395, 50)
        if x < 335 and y < -228 or any(abs(x - q) < 7 for q in (176.5, 256, 338.5, 423.5)) or any(abs(y - q) < 7.5 for q in (-363.5, -310, -221.5, -136.5)): continue
        K.live_oak(f"Far_Oak_{F}", x, y, .08, h=g.uniform(9, 14), spread=g.uniform(6, 9), r=.45, seed=400 + i, detail=0); F += 1
    for i, (x, y, f) in enumerate(((213., -282.5, '-X'), (233., -283., '+Y'), (191., -284., '+X'), (281.5, -349.5, '-X'), (283., -327., '+Y'), (282., -291., '-X'), (284., -274., '+Y'), (246., -391., '+Y'))): K.shed(f"Yard_Shed_{i}", x, y, f, seed=i, z0=.14, col=(K.WALLS + ((.50, .42, .32, 1),))[(i * 3) % 8])
    G.water_tower("Water_Tower", 292., -188., 0., R=4.4); K.unletter("Water_Tower")
    # wires along the highway and up the east street
    s = Shape("Poles", 40); L = [G.pole(s, x, -356.9, h=9., z=.1, along='x', can=i == 2, lamp=(0, -1) if i % 2 else None, seed=i) for i, x in enumerate((183.5, 213.2, 246.4 - .6, 281., 318., 356., 396.))]
    for a, b in zip(L, L[1:]): [G.wire(s, p, q, sag=.5, r=.016, n=8) for p, q in zip(a, b)]
    N = [G.pole(s, 262.4, y, h=8.8, z=.1, along='y', lamp=(-1, 0) if i in (1, 3) else None, seed=30 + i) for i, y in enumerate((-356.5, -320., -304.2, -268.5, -229.))]
    for a, b in zip(N, N[1:]): [G.wire(s, p, q, sag=.45, r=.016, n=8) for p, q in zip(a, b)]
    G.road_sign(s, 251.4, -356.4, 'plate', 180., z=.12); G.road_sign(s, 260.8, -315.4, 'plate', 0., z=.12); G.road_sign(s, 196., -370.2, 'diamond', -90., z=.12); s.emit()
    for i, (x, y, c, k, al) in enumerate(((258.2, -329., (.42, .24, .18, 1), 'pickup', 'Y'), (253.9, -300., (.52, .50, .44, 1), 'sedan', '-Y'), (206., -307.9, (.34, .38, .40, 1), 'sedan', 'X'), (196.5, -367.2, (.44, .42, .36, 1), 'sedan', 'X'), (211., -367.2, (.22, .28, .32, 1), 'pickup', 'X'), (231.4, -375.2 + .6, (.56, .52, .42, 1), 'sedan', 'X'), (296., -366.9, (.36, .16, .12, 1), 'sedan', 'X'))): make_deep_car(f"Street_Car_{i}", x, y, 4.7, c, kind=k, along=al, z0=0. if i != 5 else .17)
    for i, b in enumerate(('N', 'E', 'NE')):
        for k, ls in near[b].lots.items():
            for j, q in enumerate(ls):
                if 'parked' in q and (i + j) % 2 == 0 and q['detail'] > 1: x, y = q['parked']; make_deep_car(f"Drive_Car_{b}{k}{j}", x, y, 4.6, ((.30, .32, .36, 1), (.46, .16, .12, 1), (.58, .55, .48, 1))[(i + j) % 3], kind=('sedan', 'pickup', 'sedan')[j % 3], along='Y' if k in 'NS' else 'X', z0=.19)


def main():
    import bpy
    K.VOID[:] = [lambda x, y, z: AX0 - .3 < x < AX1 + .3 and AY0 - .3 < y < AY1 + .3 and z < 11.]; clear_scene(); near = town(); armory(); bandstand(); park(near['park'].z); train(); shoulders(); round_about(near)
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for v in o.data.vertices: v.co.z += ZUP
    out("armory_park", gamma=.66)


if __name__ == "__main__": main()
