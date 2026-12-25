"""An eave over a lake, in the rain — vol 5 prologue, draft 1 (2026-12-25).

Reads from vol5_prelude_arcana_ep11_writ_fer_rain.json ("writ fer rain"):
  "Beading up eyelash soft focus grill / Hold that thought hover that drop"
  "Soft water slicks sorry skin burdened with troubles"
  "Cold fluid motion cutting surface tension / Tread lightly lift gently collapse."
  "Say what you will about / What brung you here."
The text names no place. This follows the painting the scene shows
(vol5_prelude_ep11_writ_fer_rain.jpg): a dark eave with water gathering along its edge, one
drop about to let go; a wall and a steel post at the left, a wet parapet, spruces below it, a
grey lake and hills in cloud. Behind it stands what such an eave belongs to: a low house of
board-marked concrete on a wooded slope, one lamp on inside, a bench for two under the roof,
a chain that leads the water down from the corner, steps through the trees to a landing.
The terrace x -5.4..5.4, y 0..3.7 at z 0; the lake lies at z -15 from y 62 on, its far shore at
y 300, hills to 420 m. Blender metres, y north. Plan: v5p_eave_over_the_lake.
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

CONC, WETDK, TIMB, STEEL_, COPE, WATER = (.27, .27, .265, 1), (.13, .13, .135, 1), (.115, .095, .08, 1), (.10, .105, .11, 1), (.24, .25, .255, 1), (.38, .425, .46, 1)
X, D = 5.4, 3.7
LAKE = -15.0
EY, EZ, WZ = 4.55, 2.42, 3.02                               # the eave's edge: how far out, how high; its height at the wall


def under(y): return WZ + (EZ - WZ) * y / EY               # the underside of the boards


def ground(x, y):
    """the slope: a shelf the house stands on, down through the trees to the shore; behind, up into the wood; over the water, hills"""
    d = smooth(5.5, 60, y); z = -.55 + (LAKE + .4) * d - 1.6 * math.sin(d * math.pi) + (.9 * fbm(x * .06, y * .06, 3) - .45) * smooth(4, 14, y) * (1 - .6 * d) + (.5 * fbm(x * .2, y * .2, 5) - .25) * smooth(4, 9, y)
    z += 13 * smooth(-8, -120, y) + (3.2 * fbm(x * .04, y * .04, 8) - 1.2) * smooth(-9, -20, y)
    z += (6 * smooth(26, 120, abs(x)) * (.6 + .8 * noise(x * .02, y * .02, 6))) * (1 - smooth(20, 66, y))
    shore = 62 + 5 * math.sin(x * .05 + 1) + 3.5 * math.sin(x * .13)
    z -= 2.4 * smooth(shore - 3, shore + 7, y); far = 292 + 22 * math.sin(x * .012 + .6) + 9 * math.sin(x * .031)
    if y > 150: z += (58 + 34 * math.sin(x * .0105 + 2.2) + 14 * math.sin(x * .027)) * smooth(far, far + 118, y) + 3.4 * smooth(far - 8, far + 10, y)
    side = smooth(215, 300, abs(x)) * smooth(40, 90, y); return z + side * (22 + 16 * noise(x * .01, y * .01, 9)) * (1 if y < 330 else .4)


def Built(name):
    """a Shape for the house, the terrace and the eave: they are written with the lake toward -y, the way every wall frame looks, and mirrored to the north here"""
    from mathutils import Matrix
    s = Shape(name); s.M[0] = Matrix.Diagonal((1, -1, 1, 1)); return s


def the_land():
    R = [2. * i for i in range(1, 16)]
    while R[-1] < 405: R.append(R[-1] * 1.075)
    R[-1] = 420.
    def col(x, y, z, up):
        k = .82 + .34 * noise(x * .13, y * .13, 2)
        if z < LAKE + .35: return shade((.17, .17, .16, 1), k)
        far = smooth(120, 380, math.hypot(x, y)); t = smooth(.30, .70, fbm(x * .22, y * .22, 4)); c = tuple((.155, .115, .070)[i] * (1 - t) + (.115, .125, .070)[i] * t for i in range(3)); c = tuple(c[i] * (1 - far) + (.17, .20, .215)[i] * far for i in range(3)) + (1,); return shade(c, k * (.85 if up < .8 else 1.))
    s = Shape("Land", 60); polar_ground(s, 0, 6, R, 128, ground, col); s.emit()
    s = Shape("Lake", 60); xs = [-420 + 28 * i for i in range(31)]; ys = [50, 58, 64, 70, 78, 88, 100, 116, 136, 160, 190, 224, 262, 300, 340]; V = [(x, y, LAKE) for x in xs for y in ys]; m = len(ys)
    s.add(V, [[i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1] for i in range(len(xs) - 1) for j in range(m - 1)], [shade((.24, .275, .305, 1), .86 + .22 * noise(xs[i] * .02, ys[j] * .09, 7) + (.24 if 10 < xs[i] < 60 else 0) * smooth(70, 200, ys[j])) for i in range(len(xs) - 1) for j in range(m - 1)], closed=False); s.emit()
    s = Shape("Rain_Rings"); g = random.Random(5)
    for i in range(80): x, y, r = g.uniform(-14, 26), g.uniform(65, 84), g.uniform(.10, .42); s.lathe([(r - .02, 0), (r, .016), (r + .02, 0)], (.34, .385, .42, 1), 16, c=(x, y, LAKE), loop=True); s.lathe([(r * .5 - .012, 0), (r * .5, .012), (r * .5 + .012, 0)], (.34, .385, .42, 1), 12, c=(x, y, LAKE), loop=True)
    s.emit()
    s = Shape("Boulders"); g = random.Random(8)
    for i in range(46):
        x = g.uniform(-34, 40); y = 62 + 5 * math.sin(x * .05 + 1) + 3.5 * math.sin(x * .13) + g.uniform(-4, 4) if i < 26 else g.uniform(6, 50); r = g.uniform(.35, 1.2); s.lump((x, y, ground(x, y) + r * .12), r, shade((.19, .19, .185, 1), g.uniform(.75, 1.25)), k=g.uniform(.5, .75), noise=.20, seed=i, n=13, m=8, rough=.035)
    s.emit()


def board_marked(s, u0, u1, z0, z1, holes=(), seed=0, y=0.):
    """concrete that still shows the boards it was cast in; joints and tie holes"""
    g = random.Random(seed); h = .205; n = int((z1 - z0) / h)
    for i in range(n + 1):
        a, b = z0 + h * i, min(z1, z0 + h * (i + 1))
        if b - a < .03: continue
        cut = sorted((p, q) for p, q, c, d in holes if c < b - .02 and d > a + .02); u = u0
        for p, q in cut + [(u1, u1)]:
            while u < p - .01:
                e = min(p, u + g.uniform(1.5, 2.9)); s.box(((u + e) / 2, y - .012 - g.uniform(0, .007), (a + b) / 2), (e - u - .004, .03, b - a - .005), shade(CONC, g.uniform(.80, 1.14) * (.82 if a < z0 + .3 else 1.)), ch=0); u = e
            u = max(u, q)
    for i in range(int((u1 - u0) / 1.2)):
        for z in (.70, 1.95):
            u = u0 + .6 + 1.2 * i
            if z0 + .1 < z < z1 - .1 and not any(p - .05 < u < q + .05 and c < z < d for p, q, c, d in holes): s.lathe([(0, -.030), (.018, -.030), (.024, -.036), (.028, -.036), (.028, -.02)], WETDK, 12, 'y', (u, y, z))


def the_house():
    WIN, DOOR = (-2.7, 1.1, .42, 2.30), (2.0, 3.0, .0, 2.22); s = Built("House_Wall")
    holed(s, -X - .4, X + .4, -.6, 3.1, .30, shade(CONC, .8), [[(p, max(c, -.01)), (q, max(c, -.01)), (q, d), (p, d)] for p, q, c, d in (WIN, DOOR)]); board_marked(s, -X - .05, X + .4, 0, 3.05, (WIN, DOOR), 3); s.emit()
    s = Built("End_Wall")                                    # the wall at the left, as far out as the parapet
    ZT = under(4.2) - .02
    with s.at((-X, 0, 0), yaw=90): s.prism([(.1, -.9), (-4.18, -.9), (-4.18, ZT), (.1, WZ - .02)], .28, shade(CONC, .8), 'y', (0, .16, 0)); board_marked(s, -4.18, .02, 0, ZT, (), 5)
    with s.at((-X - .32, 0, 0), yaw=-90): board_marked(s, -.3, 4.18, -.6, ZT, (), 7)
    s.box((-X - .16, -4.19, (ZT - .9) / 2), (.36, .04, ZT + .9), shade(CONC, .92), ch=.004); s.emit()
    # the window: dark timber, one tall pane to each third; the door beside it
    s = Built("House_Window"); p, q, c, d = WIN; T = shade(TIMB, 1.25)
    for x in (p + .05, p + (q - p) / 3, p + 2 * (q - p) / 3, q - .05): s.box((x, .10, (c + d) / 2), (.10, .16, d - c), T, ch=.006)
    for z in (c + .05, d - .05): s.box(((p + q) / 2, .10, z), (q - p, .16, .10), T, ch=.006)
    s.box(((p + q) / 2, -.05, c - .03), (q - p + .16, .30, .06), COPE, ch=.008); s.emit()
    I.make_real_door("House_Door", 2.5, -.15, axis='X', hinge=1, swing=-1, w=1.0, h=2.22, wall_t=.30, col=(.16, .085, .05, 1), trim=T, casing=(False, False))
    s = Built("House_Room"); W = (.36, .27, .17, 1); y1 = 4.2
    s.box((-.2, y1, 1.4), (8.6, .1, 3.0), W, ch=0); s.box((-4.45, 2.2, 1.4), (.1, 4., 3.), shade(W, .9), ch=0); s.box((4.0, 2.2, 1.4), (.1, 4., 3.), shade(W, .9), ch=0); s.box((-.2, 2.3, 2.95), (8.6, 4.2, .1), shade(W, .8), ch=0); s.box((-.2, 2.3, -.05), (8.6, 4.2, .1), (.22, .14, .085, 1), ch=0)
    s.box((-2.2, 3.85, .45), (1.8, .60, .9), (.20, .20, .20, 1), ch=.01); s.box((-2.2, 3.80, 1.9), (1.2, .65, 2.0), (.23, .225, .22, 1), ch=.01); s.box((-2.2, 3.54, .50), (.9, .04, .60), BLACK, ch=0); [s.lump((-2.2 + .13 * i, 3.52, .30 + .04 * (i % 2)), .08, (.80, .32, .08, 1), k=1.2, noise=.3, seed=i, n=8, m=6) for i in range(-2, 3)]; s.emit()
    s = Built("House_Furniture")
    with s.at((-.15, 2.6, 0), yaw=-24): club(s, (.30, .13, .08, 1), seed=3)
    s.lathe([(0, .56), (.24, .56), (.25, .58), (0, .58)], WOOD_DK, 24, c=(-1.05, 2.2, 0)); s.rod((-1.05, 2.2, 0), (-1.05, 2.2, .56), .03, WOOD_DK, 8); s.lathe([(0, 0), (.17, 0), (0, .02)], WOOD_DK, 20, c=(-1.05, 2.2, 0)); lamp(s, -1.05, 2.2, .58, .52, (.46, .28, .14, 1), (.98, .76, .40, 1), .17, 'urn'); s.emit()
    I.make_real_bookcase("House_Books", 2.3, -y1 + .05, '+Y', w=1.5, h=2.1, d=.32, shelves=5, col=(.20, .12, .07, 1), seed=5, fill=('books', 'mixed', 'books', 'books', 'mixed'))
    s = Built("House_Sides"); [s.box((k * (X + .25), 2.4, 1.2), (.3, 4.6, 3.7), shade(CONC, .85), ch=0) for k in (-1, 1)]; s.box((0, 4.65, 1.2), (2 * X + .8, .3, 3.7), shade(CONC, .85), ch=0); s.emit()


def the_terrace():
    s = Built("Terrace_Floor"); g = random.Random(4); nx, ny = 9, 4                           # big slabs of wet stone, a drain along the parapet
    for i in range(nx):
        for j in range(ny): w, d = 2 * X / nx, (D - .18) / ny; s.box((-X + w * (i + .5), -d * (j + .5), -.03), (w - .010, d - .010, .06), shade(COPE, g.uniform(.72, 1.05)), ch=.004)
    s.box((0, -D / 2, -.13), (2 * X + .1, D + .1, .14), WETDK, ch=0); s.box((0, -D + .09, -.045), (2 * X, .16, .03), WETDK, ch=0); [s.box((-X + .06 + .12 * i, -D + .09, -.016), (.05, .15, .024), STEEL_, ch=.003) for i in range(int(2 * X / .12))]; s.emit()
    s = Built("Puddles"); g = random.Random(9)
    for i, (x, y, r) in enumerate(((-2.9, 2.75, .62), (-1.3, 3.05, .40), (1.7, 2.9, .75), (3.6, 2.2, .50), (-4.4, 1.6, .38), (4.6, 3.1, .42))):
        ph = g.uniform(0, 6); K = 26; Q = [(r * (1 + .22 * math.sin(3 * a + ph) + .10 * math.sin(7 * a)) * math.cos(a) * 1.5, r * (1 + .22 * math.sin(3 * a + ph) + .10 * math.sin(7 * a)) * .72 * math.sin(a)) for a in [6.2832 * k / K for k in range(K)]]
        s.loft([[(x + p[0] * k, -y + p[1] * k, z) for p in Q] for k, z in ((1., -.004), (.985, .003), (.3, .0035))], (.33, .37, .40, 1))
        for k in range(4): a, q, rr = g.uniform(0, 6.28), r * g.uniform(0, .5), g.uniform(.03, .08); s.lathe([(rr - .006, .003), (rr, .008), (rr + .006, .003)], WATER, 14, c=(x + q * math.cos(a) * 1.4, -y + q * math.sin(a) * .6, 0), loop=True)
    s.emit()
    # the parapet: a low wall with a wide stone coping that lets the water off on both sides
    s = Built("Parapet"); P0 = -D - .02
    for a, b in ((-X, 3.85),):
        s.box(((a + b) / 2, P0 - .13, .12), (b - a, .20, 1.45), shade(CONC, .8), ch=0)
        with s.at((0, P0 - .02, 0), yaw=180): board_marked(s, -b, -a, 0, .84, (), 11)
        with s.at((0, P0 - .24, 0)): board_marked(s, a, b, -.6, .84, (), 12)
        n = 6
        for i in range(n):
            u, w = a + (b - a) * (i + .5) / n, (b - a) / n; s.prism([(P0 + .07, .84), (P0 + .07, .895), (P0 - .13, .925), (P0 - .33, .895), (P0 - .33, .84)], w - .008, shade(COPE, g.uniform(.86, 1.12)), 'x', (u, 0, 0))
    s.box((3.96, P0 - .13, .30), (.30, .32, 1.8), shade(CONC, .95), ch=.012); s.box((3.96, P0 - .13, 1.22), (.40, .42, .06), COPE, ch=.012); s.emit()
    s = Built("Water_On_The_Coping"); g = random.Random(12)
    for i in range(190): x = g.uniform(-X + .1, 3.8); v = g.uniform(-.17, .17); r = g.uniform(.005, .013); s.lump((x, P0 - .13 + v, .925 - abs(v) * .15 + .001), r, WATER, k=.5, noise=.1, seed=i, n=7, m=4)
    for i in range(46): x = g.uniform(-X + .1, 3.8); e = g.choice((P0 + .072, P0 - .332)); drop(s, x, e, .838, g.uniform(.005, .008), g.uniform(.4, 1.4))
    s.emit()
    # posts of black steel that carry the eave
    s = Built("Posts")
    for x in (-X + .22, -1.75, 1.70, 5.05):
        y = -D + .30; zt = under(D - .30) - .20; s.box((x, y, zt / 2), (.09, .09, zt), STEEL_, ch=.006); s.box((x, y, .012), (.20, .20, .024), STEEL_, ch=.003); [s.lathe([(0, 0), (.012, 0), (.012, .014), (0, .014)], shade(STEEL_, 1.6), 6, c=(x + a, y + b, .024)) for a in (-.07, .07) for b in (-.07, .07)]
        s.tube([(x + .047, y - .01, zt - .1), (x + .048, y - .014, zt * .6), (x + .047, y - .004, .03)], [.002, .0035, .002], shade(WATER, .6), 5)
    s.emit()


def drop(s, x, y, z, r, stretch=1.):
    """a bead of water that hangs from (x, y, z)"""
    L = r * (1.6 + 1.5 * stretch); s.lathe([(r * .75, .002), (r * .50, -L * .30), (r * .42, -L * .48), (r * .86, -L * .72), (r, -L * .88), (r * .80, -L * 1.02), (r * .35, -L * 1.12), (0, -L * 1.14)], WATER, 10, c=(x, y, z))


def the_eave():
    s = Built("Eave_Boards"); g = random.Random(6); n = 25                                     # dark boards on rafters, all of it slick
    for i in range(n):
        a, b = EY * i / n, EY * (i + 1) / n; x = -X - .5
        while x < X + .7: e = min(X + .7, x + g.uniform(2.2, 4.4)); s.add([(x, -a - .004, under(a)), (e - .005, -a - .004, under(a)), (e - .005, -b, under(b)), (x, -b, under(b)), (x, -a - .004, under(a) + .03), (e - .005, -a - .004, under(a) + .03), (e - .005, -b, under(b) + .03), (x, -b, under(b) + .03)], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], shade(TIMB, g.uniform(.80, 1.35))); x = e
    s.emit(); s = Built("Eave_Rafters")
    for i in range(12): x = -X + .22 + .955 * i; s.bar((x, -.0, WZ - .09), (x, -EY + .08, EZ - .09), .085, .18, shade(TIMB, .9))
    y = -D + .30; s.box((0, y, under(D - .30) - .19 - .10), (2 * X + .9, .13, .20), shade(TIMB, .82), ch=.006); s.box((0, -.05, WZ - .22), (2 * X + .5, .08, .16), shade(TIMB, .82), ch=.005); s.emit()
    # the fascia with its metal drip, the box gutter behind it that has overflowed for years
    s = Built("Eave_Edge"); y = -EY; s.box((.05, y + .035, EZ - .05), (2 * X + 1.25, .07, .27), shade(TIMB, .78), ch=.006); s.prism([(y + .0, EZ - .185), (y - .055, EZ - .200), (y - .060, EZ - .192), (y - .012, EZ - .165), (y - .012, EZ + .10), (y + .0, EZ + .10)], 2 * X + 1.27, STEEL_, 'x', (.05, 0, 0))
    s.prism([(y - .012, EZ + .085), (y - .14, EZ + .07), (y - .14, EZ + .16), (y - .128, EZ + .16), (y - .128, EZ + .083), (y - .012, EZ + .10)], 2 * X + 1.27, STEEL_, 'x', (.05, 0, 0))
    for k in (-1, 1):
        x = .05 + k * (X + .62); s.bar((x, 0, WZ - .06), (x, y + .02, EZ - .06), .05, .27, shade(TIMB, .78))
    s.box((X + .66, y - .07, EZ + .03), (.16, .20, .24), STEEL_, ch=.01); s.emit()
    s = Built("Eave_Roof"); s.add([(-X - .62, .5, WZ + .23), (X + .72, .5, WZ + .23), (X + .72, y - .02, EZ + .11), (-X - .62, y - .02, EZ + .11), (-X - .62, .5, WZ + .15), (X + .72, .5, WZ + .15), (X + .72, y - .02, EZ + .032), (-X - .62, y - .02, EZ + .032)], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], shade(STEEL_, 1.2)); [s.bar((x, .5, WZ + .245), (x, y, EZ + .125), .03, .035, STEEL_) for x in [-X - .5 + .46 * i for i in range(26)]]
    s.add([(-X - .62, .5, WZ + .23), (X + .72, .5, WZ + .23), (X + .72, 5.0, WZ + 1.0), (-X - .62, 5.0, WZ + 1.0), (-X - .62, .5, WZ - .0), (X + .72, .5, WZ - .0), (X + .72, 5.0, WZ + .0), (-X - .62, 5.0, WZ + .0)], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], shade(STEEL_, 1.1)); s.emit()
    # what the whole scene is about: water along the edge, in every state between a film and a drop that lets go
    s = Built("Drops_On_The_Edge"); g = random.Random(3); x = -X - .4; zd = EZ - .199
    while x < X + .6: r = g.uniform(.006, .012); drop(s, x, y - .052, zd, r, g.uniform(.0, 1.) ** 2 * 2.2); x += g.uniform(.045, .16)
    for i in range(150): a = g.uniform(.3, EY - .1); r = g.uniform(.004, .009); xx = g.uniform(-X, X); s.lump((xx, -a, under(a) - .001), r, WATER, k=.75, noise=.08, seed=i, n=7, m=4)
    for i in range(70): xx = -X + .22 + .955 * g.randrange(12); a = g.uniform(1., EY - .2); drop(s, xx + g.uniform(-.03, .03), -a, under(a) - .178, g.uniform(.005, .009), g.uniform(0, .8))
    for i in range(16): xx = g.uniform(-X, X); s.tube([(xx, y - .013, EZ + .07), (xx + .01 * math.sin(i), y - .014, EZ - .04), (xx + .012 * math.sin(i * 2), y - .030, EZ - .168), (xx + .012 * math.sin(i * 2), y - .055, EZ - .200)], [.003, .005, .004, .006], WATER, 5)
    s.emit(); s = Built("The_Drop"); s.lathe([(.020, .006), (.013, -.018), (.0085, -.040), (.0065, -.058), (.0085, -.072), (.0165, -.090), (.0215, -.108), (.0205, -.122), (.013, -.134), (0, -.139)], WATER, 18, c=(-1.62, y - .052, zd)); s.emit()
    # a chain leads the water down from the corner into a stone basin
    s = Built("Rain_Chain"); x, yc = X + .66, y - .07; z = EZ - .10; s.rod((x, yc, z + .02), (x, yc, z - .06), .006, STEEL_, 5); C = (.20, .115, .07, 1); k = 0; zb = -.12
    while z > zb + .30: s.lathe([(.012, -.09), (.030, -.075), (.048, 0), (.044, 0), (.026, -.070), (.008, -.082)], C, 12, c=(x, yc, z - .02), loop=True); s.rod((x, yc, z - .11), (x, yc, z - .17), .005, C, 5); z -= .155; k += 1
    s.tube([(x + .01, yc, EZ - .1), (x + .014, yc + .006, 1.4), (x + .008, yc - .004, zb + .16)], [.006, .010, .007], WATER, 6); s.lathe([(0, -.30), (.24, -.30), (.34, -.06), (.36, .10), (.29, .10), (.26, -.02), (0, -.03)], shade(COPE, .9), 26, c=(x, yc, zb)); s.lathe([(0, .055), (.28, .055), (.28, .040), (0, .040)], (.33, .37, .40, 1), 24, c=(x, yc, zb)); [s.lathe([(r - .006, .055), (r, .063), (r + .006, .055)], WATER, 18, c=(x, yc, zb), loop=True) for r in (.06, .13, .21)]; s.emit()


def under_the_roof():
    # a bench for two, and what they have left on it
    s = Built("Bench"); W = (.20, .13, .085, 1); x0, x1 = -.55, 1.05; y = -.62
    for i in range(4): s.box(((x0 + x1) / 2, y - .16 + .108 * i, .445), (x1 - x0, .098, .034), shade(W, (.95, 1.1, .9, 1.05)[i]), ch=.006)
    for i in range(3): s.box(((x0 + x1) / 2, y + .245 + .022 * i, .60 + .115 * i), (x1 - x0, .030, .098), shade(W, (1.05, .92, 1.0)[i]), roll=-10, ch=.006)
    for x in (x0 + .10, x1 - .10): s.box((x, y - .15, .215), (.055, .055, .43), STEEL_, ch=.004); s.bar((x, y + .17, 0), (x, y + .305, .92), .055, .045, STEEL_); s.box((x, y, .41), (.05, .42, .04), STEEL_, ch=.004); s.box((x, y - .02, .64), (.06, .40, .035), W, ch=.008); s.box((x, y - .18, .53), (.045, .045, .22), STEEL_, ch=.004)
    s.emit(); s = Built("On_The_Bench"); z = .463; mug(s, .84, y - .02, z, (.40, .37, .31, 1), yaw=40); mug(s, .60, y - .10, z, (.18, .22, .25, 1), yaw=190); open_book(s, -.02, y - .01, z, w=.13, h=.20, yaw=12, col=(.28, .09, .07, 1)); s.emit()
    s = Built("Blanket_On_The_Bench")
    with s.at((-.36, y, 0)): drape(s, -.17, .17, [(-.225, .16), (-.215, .40), (-.18, .475), (.0, .475), (.16, .49), (.225, .60), (.262, .80), (.295, .905), (.34, .89), (.36, .70), (.365, .48)], (.26, .28, .24, 1), seed=5, folds=2, fringe=.04, paint=lambda a, b: plaid(a, b, (.24, .26, .22, 1), (.12, .13, .14, 1), (.42, .38, .28, 1), 4, 13))
    s.emit(); s = Built("Umbrella"); C = (.10, .12, .17, 1)                                         # furled, dripping, leaned in the corner by the door
    a, b = (3.42, -.30, .01), (3.50, -.045, .92); d = [b[i] - a[i] for i in range(3)]; f = lambda t, o=(0, 0): (a[0] + d[0] * t + o[0], a[1] + d[1] * t + o[1], a[2] + d[2] * t); s.rod(f(0), f(.10), .006, STEEL_, 6)
    s.loft([[f(t, (r * (1 + .28 * (k % 2)) * math.cos(6.2832 * k / 16 + t * 2), r * (1 + .28 * (k % 2)) * math.sin(6.2832 * k / 16 + t * 2))) for k in range(16)] for t, r in ((.08, .010), (.18, .026), (.50, .040), (.70, .046), (.73, .020))], C); s.rod(f(.70), f(.98), .007, STEEL_, 7); s.tube([f(.97), f(1.06), (b[0] + .015, b[1] - .03, b[2] + .09), (b[0] + .02, b[1] - .07, b[2] + .06), (b[0] + .02, b[1] - .075, b[2] + .03)], .011, (.24, .14, .08, 1), 8); s.emit()
    s = Built("Door_Things"); s.box((2.5, -.42, .008), (.95, .55, .016), (.12, .10, .08, 1), ch=.004); [s.box((2.5, -.66 + .06 * i, .018), (.90, .022, .006), (.17, .14, .11, 1), ch=0) for i in range(9)]
    for k, x in ((-1, 1.52), (1, 1.68)): s.loft([[(x + a * r, -.30 + b * q + sh, z) for a, b in ((math.cos(6.2832 * i / 14), math.sin(6.2832 * i / 14)) for i in range(14))] for z, r, q, sh in ((.004, .048, .125, -.045), (.05, .050, .128, -.045), (.10, .048, .095, -.012), (.16, .050, .060, .018), (.34, .062, .068, .02), (.345, .054, .060, .02), (.20, .040, .048, .02))], (.10, .14, .11, 1))
    s.emit()
    s = Built("Wall_Lamp"); x = 3.45; s.box((x, -.045, 1.95), (.11, .05, .16), STEEL_, ch=.006); s.lathe([(.075, 0), (.08, .01), (.05, .10), (0, .11)], STEEL_, 18, c=(x, -.14, 1.97)); s.rod((x, -.05, 2.04), (x, -.14, 2.05), .010, STEEL_, 6); s.lathe([(0, -.035), (.035, -.03), (.055, .0), (.05, .02), (0, .02)], (.96, .74, .40, 1), 14, c=(x, -.14, 1.965)); s.emit()
    s = Built("Firewood"); g = random.Random(6); C = ((.30, .20, .12, 1), (.24, .16, .10, 1), (.36, .25, .15, 1))
    for i in range(7):
        for j in range(5):
            x, z, r = -4.55 + .175 * i + (.09 if j % 2 else 0), .09 + .145 * j, g.uniform(.066, .082)
            if j == 4 and i in (0, 5, 6): continue
            s.lathe([(0, -.24), (r, -.235), (r, .0), (r, .235), (0, .24)], [shade((.46, .34, .21, 1), g.uniform(.8, 1.1)), shade(g.choice(C), .7), shade(g.choice(C), .7), shade((.46, .34, .21, 1), g.uniform(.8, 1.1)), (.4, .3, .2, 1)], 9, 'y', (x, -.32, z))
    for x in (-4.72, -3.26): s.box((x, -.32, .45), (.05, .44, .90), STEEL_, ch=.004)
    s.box((-3.99, -.32, .008), (1.5, .44, .016), STEEL_, ch=0); s.emit()


def the_way_down():
    # out through the gap at the right end, stone steps between the trees to a landing with a boat
    s = Shape("Steps_Down"); g = random.Random(3); W = [(4.75, 4.3), (4.9, 6.5), (6.4, 12), (9.5, 19), (8.6, 28), (4.5, 37), (3.6, 47), (6.0, 56), (6.2, 60)]; Q = []
    for (a, b), (c, d) in zip(W, W[1:]): n = max(1, int(math.dist((a, b), (c, d)) / .52)); Q += [(a + (c - a) * i / n, b + (d - b) * i / n, math.atan2(d - b, c - a)) for i in range(n)]
    for i, (x, y, a) in enumerate(Q): z = ground(x, y); s.box((x, y, z + .03), (.60, 1.35 + g.uniform(-.12, .12), .17), shade(COPE, g.uniform(.70, 1.05)), yaw=math.degrees(a) + g.uniform(-3, 3), ch=.02)
    for i in range(2): s.box((4.75, 3.92 + .30 * i, -.13 - .16 * i), (1.45, .34, .20), shade(COPE, .9), ch=.012)
    s.emit(); s = Shape("Hand_Rail"); H_ = [Q[i] for i in range(2, len(Q), 5)]; pts = []
    for x, y, a in H_: px, py = x + .85 * math.cos(a + math.pi / 2), y + .85 * math.sin(a + math.pi / 2); z = ground(px, py); s.rod((px, py, z - .3), (px, py, z + .95), .024, STEEL_, 6); pts.append((px, py, z + .95))
    s.tube(pts, .022, STEEL_, 6); s.emit()
    s = Shape("Landing"); T = (.25, .22, .19, 1); zt = LAKE + .55; g = random.Random(5)
    for i in range(46): s.box((6.2, 60 + .205 * i, zt), (1.7, .19, .045), shade(T, g.uniform(.72, 1.15)), yaw=g.uniform(-.6, .6), ch=.004)
    for y in (60.4, 63.2, 66.2, 69.0):
        for x in (5.45, 6.95): s.lathe([(.09, -3.), (.09, .55 if y > 62 else .0), (0, .58 if y > 62 else .02)], shade(T, .7), 9, c=(x, y, zt))
    for x in (5.6, 6.8): s.box((x, 64.7, zt - .10), (.09, 9.3, .14), shade(T, .6), ch=0)
    s.emit(); s = Shape("Row_Boat"); C = (.15, .20, .19, 1)
    with s.at((8.05, 66.2, LAKE - .06), yaw=86):
        hull = lambda k, dz: [[(u, w * k * a, (.06 + .02 * abs(u)) + h * b + dz) for a, b in ((-1, 1), (-.86, .5), (-.5, .08), (0, 0), (.5, .08), (.86, .5), (1, 1))] for u, w, h in ((-1.75, .44, .42), (-1.2, .60, .42), (0, .70, .42), (1.0, .58, .46), (1.7, .22, .56), (1.95, .03, .62))]
        A, B = hull(1, 0), hull(.93, .03); s.loft([a + b[::-1] for a, b in zip(A, B)], C); [s.box((u, 0, .34), (.24, 1.12 if u < .8 else .84, .03), (.30, .22, .14, 1), ch=.004) for u in (-1.1, 0, .95)]; [s.bar((-1.0, k * .30, .37), (1.0, k * .20, .40), .035, .035, (.30, .22, .14, 1)) for k in (-1, 1)]; s.box((0, 0, .09), (2.6, .7, .02), (.30, .34, .36, 1), ch=0)
    s.tube([(6.95, 66.2, zt + .5), (7.25, 66.6, zt + .05), (7.75, 67.7, LAKE + .50)], .012, (.36, .32, .24, 1), 5); s.emit()


def the_trees():
    g = random.Random(21); G = ((.085, .135, .095, 1), (.10, .155, .10, 1), (.075, .115, .09, 1), (.12, .16, .09, 1))
    for i, (x, y, h, r, d) in enumerate(((-7.6, 10.5, 11.5, 2.5, 2), (-3.6, 17.5, 10.5, 2.3, 2), (1.8, 23, 9.0, 2.1, 2), (11.6, 14.5, 12.5, 2.7, 2), (-12.5, 16, 14, 2.9, 1), (-9, 24, 13, 2.7, 1), (-16.5, 9, 13, 2.8, 1), (15.8, 22, 12, 2.5, 1), (17, 9.5, 13, 2.8, 1), (13, 31, 11, 2.4, 1), (-2.8, 31, 11, 2.4, 1), (-14, 33, 13, 2.6, 1), (22, 16, 14, 2.9, 1), (-22, 20, 15, 3., 1), (0, 42, 10, 2.2, 1), (-8, 42, 12, 2.4, 1), (10.5, 42, 10.5, 2.3, 1), (20, 36, 12, 2.5, 1), (-11, -9, 13, 2.8, 1), (11, -10, 14, 2.9, 1), (3, -13, 14, 2.9, 1), (-3, -15, 15, 3.1, 1))):
        s = Shape(f"Spruce_{i}"); P.spruce(s, x, y, ground(x, y) - .1, h, r, i + 2, G[i % 4], detail=d); s.emit()
    s = Shape("Spruce_Wood")
    n = 0
    while n < 190:
        x, y = g.uniform(-150, 150), g.uniform(-120, 60)
        if (abs(x) < 24 and -18 < y < 45) or ground(x, y) < LAKE + .7: continue
        P.spruce(s, x, y, ground(x, y) - .2, g.uniform(10, 16), g.uniform(2.2, 3.1), n, shade(G[n % 4], g.uniform(.8, 1.25)), detail=0); n += 1
    s.emit(); s = Shape("Far_Wood"); n = 0                                                    # over the water: only their outline, paler the farther off
    while n < 1500:
        x, y = g.uniform(-400, 400), g.uniform(270, 412)
        if math.hypot(x, y - 6) > 414: continue
        z = ground(x, y)
        if z < LAKE + .6: continue
        h, r = g.uniform(9, 15), g.uniform(2.6, 4.2); f = smooth(270, 412, y); c = tuple((.13, .165, .165)[k] * (1 - f) + (.27, .305, .335)[k] * f for k in range(3)) + (1,); c = shade(c, g.uniform(.85, 1.15)); a0 = g.uniform(0, 6); s.add([(x + r * math.cos(a0 + k * 1.2566), y + r * math.sin(a0 + k * 1.2566), z - .5) for k in range(5)] + [(x, y, z + h)], [[k, (k + 1) % 5, 5] for k in range(5)] + [[4, 3, 2, 1, 0]], c); n += 1
    for k in (-1, 1):
        for i in range(170):
            x, y = k * g.uniform(205, 380), g.uniform(40, 270); z = ground(x, y)
            if z < LAKE + .6 or math.hypot(x, y - 6) > 412: continue
            h, r, a0 = g.uniform(9, 15), g.uniform(2.6, 4.2), g.uniform(0, 6); s.add([(x + r * math.cos(a0 + j * 1.2566), y + r * math.sin(a0 + j * 1.2566), z - .5) for j in range(5)] + [(x, y, z + h)], [[j, (j + 1) % 5, 5] for j in range(5)] + [[4, 3, 2, 1, 0]], shade((.17, .205, .215, 1), g.uniform(.85, 1.15)))
    s.emit()
    for i in range(34):                                                                       # the undergrowth below the wall, some of it turning
        x, y = (g.uniform(-9, 8), g.uniform(5.6, 11)) if i < 20 else (g.uniform(-22, 24), g.uniform(12, 34))
        if 3.7 < x < 7.4 and y < 14: continue
        if i % 3: s = Shape(f"Under_Shrub_{i}"); q = g.uniform(.55, .95); z = ground(x, y) - .05; s.lump((x, y, z + q * .45), q * .62, (.07, .085, .05, 1), k=.8, noise=.2, seed=i, n=10, m=6); P.bushy(s, x, y, z, q * 1.35, q, 84, i, ((.14, .20, .085, 1), (.30, .26, .08, 1), (.17, .21, .09, 1), (.36, .24, .07, 1))[i % 4], .19); s.emit()
        else: s = Shape(f"Under_Fern_{i}"); [P.leaf(s, (x, y, ground(x, y) + .02), k * 2.4 / 1.0, g.uniform(.6, 1.0), .22, shade((.40, .33, .10, 1) if i % 2 else (.22, .30, .11, 1), g.uniform(.75, 1.25)), g.uniform(.6, 1.2), 1.8, .2, (.3, .9, .5, 1., .5, .8, .35, .5, .05), .008) for k in range(15)]; s.emit()
    s = Shape("Needles_And_Leaves"); P.fallen(s, [(x, y, .002) for x, y in [(g.uniform(-X + .2, X - .2), D - .25 - abs(g.gauss(0, .5))) for _ in range(90)] if 0 < y < D - .2], 4, .045, ((.40, .24, .07, 1), (.46, .34, .10, 1), (.28, .14, .06, 1))); s.emit()


def main():
    clear_scene(); the_land(); the_house(); the_terrace(); the_eave(); under_the_roof(); the_way_down(); the_trees(); out("eave_over_the_lake", gamma=.44)


if __name__ == "__main__": main()
