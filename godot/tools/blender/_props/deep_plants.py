"""Plants kept indoors, leaf by leaf, in pots with saucers: pothos with its vines, a spider plant, a monstera, a snake plant, small ones that
flower, succulents. And trees for out of doors: spruces bough by bough, oaks in autumn, their fallen leaves.
All of it goes into a deep_works Shape. Metres; angles in radians here.
"""
import math
import random

from .deep_works import Shape, shade
from . import deep_out as O

CLAY, GREEN, LIME, DARK = (.56, .29, .17, 1.), (.17, .31, .10, 1.), (.34, .48, .15, 1.), (.10, .21, .09, 1.)
AUTUMN = (((.74, .34, .09, 1.), (.80, .44, .12, 1.), (.66, .26, .08, 1.)), ((.80, .54, .15, 1.), (.72, .44, .12, 1.), (.84, .62, .22, 1.)), ((.56, .17, .08, 1.), (.66, .24, .09, 1.), (.48, .13, .08, 1.)), ((.46, .40, .14, 1.), (.56, .46, .16, 1.), (.38, .36, .13, 1.)))
LONG, HEART, SPLIT, OVAL = (.5, .9, 1., .85, .55, .06), (.62, 1., .98, .74, .38, .04), (.5, 1., .52, 1., .5, .98, .46, .8, .40, .05), (.3, .8, 1., .92, .6, .05)


def leaf(s, b, az, L, w, col, up=.5, droop=1.2, fold=.22, shape=OVAL, t=.004):
    """one leaf from b out along az: it rises at the angle up, bends over by droop along its length; folded along its rib. Returns its tip"""
    n = len(shape); p, a = tuple(b), up; R = []; sx, sy = -math.sin(az), math.cos(az)
    for i, k in enumerate(shape):
        h = w * k / 2; f = fold * h
        R.append([(p[0] + sx * h, p[1] + sy * h, p[2]), (p[0], p[1], p[2] - f), (p[0] - sx * h, p[1] - sy * h, p[2]), (p[0], p[1], p[2] - f - t - .1 * h)])
        d = L / (n - 1); p = (p[0] + math.cos(az) * math.cos(a) * d, p[1] + math.sin(az) * math.cos(a) * d, p[2] + math.sin(a) * d); a -= droop / n
    s.loft(R, col)
    return p


def pot(s, x, y, z, r=.10, h=.17, col=CLAY, saucer=True, kind='clay'):
    """returns the height of the soil"""
    if saucer: s.lathe([(0, 0), (r * 1.12, 0), (r * 1.28, .022), (r * 1.20, .024), (r * 1.05, .010), (0, .010)], shade(col, .92), 22, c=(x, y, z)); z += .010
    if kind == 'clay': P = [(0, 0), (r * .70, 0), (r * .96, h * .76), (r * 1.06, h * .77), (r * 1.08, h), (r * .96, h), (r * .92, h * .86), (0, h * .86)]
    elif kind == 'round': P = [(0, 0), (r * .6, 0), (r * .98, h * .35), (r * 1.02, h * .62), (r * .82, h * .96), (r * .84, h), (r * .74, h), (r * .72, h * .86), (0, h * .86)]
    else: P = [(0, 0), (r * .94, 0), (r, h * .06), (r, h), (r * .92, h), (r * .92, h * .86), (0, h * .86)]
    s.lathe(P, [col] * 6 + [(.12, .08, .05, 1.)] * 2 if len(P) == 8 else [col] * (len(P) - 2) + [(.12, .08, .05, 1.)] * 2, 24, c=(x, y, z))
    return z + h * .86


def pothos(s, x, y, z, r=.12, seed=0, vines=6, fall=.8, toward=None, wide=2.2, col=LIME, crown=16, size=.095, lean=.10):
    """a heart-leaved creeper: a tuft over the pot and vines that hang over its edge, toward an angle or all round"""
    g = random.Random(seed)
    for i in range(crown):
        a = i * 2.4 + g.uniform(-.3, .3); q = r * g.uniform(.3, 1.); H = g.uniform(.05, .17); b = (x + q * math.cos(a), y + q * math.sin(a), z + H)
        s.tube([(x + q * .3 * math.cos(a), y + q * .3 * math.sin(a), z - .02), (x + q * .7 * math.cos(a), y + q * .7 * math.sin(a), z + H * .8), b], .0035, shade(col, .8), 4)
        leaf(s, b, a + g.uniform(-.4, .4), size * g.uniform(.85, 1.35), size * g.uniform(.75, 1.05), shade(col, g.uniform(.72, 1.18)), g.uniform(-.1, .5), 1.3, shape=HEART)
    for i in range(vines):
        a = (toward + wide * ((i + .5) / vines - .5) if toward is not None else 6.2832 * i / vines) + g.uniform(-.15, .15); L = fall * g.uniform(.45, 1.); n = max(4, int(L / .075)); P = [(x, y, z), (x + r * .8 * math.cos(a), y + r * .8 * math.sin(a), z + .06), (x + r * 1.22 * math.cos(a), y + r * 1.22 * math.sin(a), z + .02)]
        ph = g.uniform(0, 6)
        for k in range(n): t = (k + 1) / n; q = r * 1.25 + lean * t; b_ = a + .10 * math.sin(3.1 * t * L * 3 + ph) / max(q * 3, .5); P.append((x + q * math.cos(b_), y + q * math.sin(b_), z + .0 - L * t))
        s.tube(P, .004, shade(col, .72), 4)
        for k in range(2, len(P)):
            e = a + (1.05 if k % 2 else -1.05) + g.uniform(-.45, .45); leaf(s, P[k], e, size * g.uniform(.75, 1.2), size * g.uniform(.66, .95), shade(col, g.uniform(.68, 1.22)), g.uniform(-.7, .1), .9, shape=HEART)


def spider(s, x, y, z, L=.42, n=46, seed=0, col=(.36, .50, .18, 1.), babies=3):
    """long arching blades, a paler band in some"""
    g = random.Random(seed)
    for i in range(n):
        a = i * 2.4 + g.uniform(-.3, .3); k = g.uniform(.6, 1.1)
        leaf(s, (x + .02 * math.cos(a), y + .02 * math.sin(a), z - .01), a, L * k, .020, shade(col if i % 3 else (.60, .66, .36, 1.), g.uniform(.75, 1.15)), g.uniform(.75, 1.45), g.uniform(2.2, 3.1), .5, (.5, .8, 1., 1., .85, .6, .3, .05))
    for i in range(babies):
        a = g.uniform(0, 6.28); q = L * g.uniform(.7, .9); e = (x + q * math.cos(a), y + q * math.sin(a), z - g.uniform(.10, .30)); s.tube([(x, y, z), (x + q * .6 * math.cos(a), y + q * .6 * math.sin(a), z + .20), e], .003, (.60, .62, .34, 1.), 4)
        for k in range(8): leaf(s, e, k * .785, L * .25, .011, shade(col, g.uniform(.9, 1.2)), .5, 1.8, .4, (.5, 1., .6, .05))


def monstera(s, x, y, z, h=.8, n=9, seed=0, col=(.13, .27, .10, 1.), size=.30, spread=.42):
    """stems out of one foot, each with a big leaf cut in from its edges"""
    g = random.Random(seed)
    for i in range(n):
        a = i * 2.4 + g.uniform(-.3, .3); f = (i + .5) / n; H = h * (1 - .55 * f) * g.uniform(.85, 1.08); q = spread * (.25 + .75 * f) * g.uniform(.8, 1.1); b = (x + q * math.cos(a), y + q * math.sin(a), z + H)
        s.tube([(x + .02 * math.cos(a), y + .02 * math.sin(a), z - .02), (x + q * .35 * math.cos(a), y + q * .35 * math.sin(a), z + H * .72), b], [.009, .007, .005], shade(col, 1.2), 5)
        k = g.uniform(.75, 1.15); leaf(s, b, a + g.uniform(-.35, .35), size * k, size * .92 * k, shade(col, g.uniform(.8, 1.3)), g.uniform(-.25, .25), 1.1, .16, SPLIT, .005)


def broad(s, x, y, z, h=.6, n=14, seed=0, col=(.18, .33, .12, 1.), size=.20, spread=.34, shape=HEART):
    """a floor plant with whole leaves: a philodendron, a rubber tree"""
    g = random.Random(seed)
    for i in range(n):
        a = i * 2.4 + g.uniform(-.3, .3); f = (i + .5) / n; H = h * (1 - .72 * f) * g.uniform(.85, 1.1); q = spread * (.2 + .8 * f) * g.uniform(.8, 1.1); b = (x + q * math.cos(a), y + q * math.sin(a), z + H)
        s.tube([(x + .02 * math.cos(a), y + .02 * math.sin(a), z - .02), (x + q * .4 * math.cos(a), y + q * .4 * math.sin(a), z + H * .75), b], [.007, .005, .004], shade(col, 1.15), 5)
        k = g.uniform(.75, 1.2); leaf(s, b, a + g.uniform(-.4, .4), size * k, size * .70 * k, shade(col, g.uniform(.75, 1.35)), g.uniform(-.3, .3), 1.2, .2, shape)


def bushy(s, x, y, z, h=.18, r=.13, n=34, seed=0, col=GREEN, size=.055, flowers=0, bloom=(.66, .14, .12, 1.)):
    """a small full plant, with flowers on top if it has any"""
    g = random.Random(seed)
    for i in range(n):
        a = i * 2.4 + g.uniform(-.3, .3); f = (i + .5) / n; q = r * math.sqrt(f); H = h * (1 - .6 * f) * g.uniform(.85, 1.1); b = (x + q * math.cos(a), y + q * math.sin(a), z + H)
        if i % 3 == 0: s.tube([(x, y, z - .01), (x + q * .5 * math.cos(a), y + q * .5 * math.sin(a), z + H * .7), b], .003, shade(col, .8), 4)
        leaf(s, b, a + g.uniform(-.5, .5), size * g.uniform(.8, 1.3), size * .62, shade(col, g.uniform(.72, 1.3)), g.uniform(-.2, .6), 1.1)
    for i in range(flowers):
        a = i * 2.4 + .7; q = r * g.uniform(.1, .8); b = (x + q * math.cos(a), y + q * math.sin(a), z + h * g.uniform(.95, 1.25)); s.tube([(x + q * .4 * math.cos(a), y + q * .4 * math.sin(a), z), b], .0025, shade(col, .8), 4)
        for k in range(5): leaf(s, b, k * 1.2566, .026, .022, shade(bloom, g.uniform(.85, 1.2)), .5, 1., .2, (.4, 1., .9, .1))


def snake(s, x, y, z, h=.55, n=11, seed=0, col=(.20, .31, .14, 1.)):
    g = random.Random(seed)
    for i in range(n): a = i * 2.4; q = .05 * math.sqrt(i / n) * 1.4; leaf(s, (x + q * math.cos(a), y + q * math.sin(a), z - .02), a + g.uniform(-.4, .4), h * g.uniform(.55, 1.), .055, shade(col if i % 2 else (.44, .46, .20, 1.), g.uniform(.8, 1.15)), 1.45, .35, .35, (.7, .9, 1., .95, .75, .06), .006)


def rosette(s, x, y, z, r=.05, seed=0, col=(.36, .46, .32, 1.)):
    for k, (m, u, q) in enumerate(((8, .25, 1.), (7, .7, .8), (5, 1.15, .55))):
        for i in range(m): leaf(s, (x, y, z + .004 * k), 6.2832 * i / m + .4 * k, r * q, r * .44, shade(col, .9 + .1 * k), u, .2, -.3, (.5, .9, 1., .6, .05), .008)


# ── out of doors ──
def spruce(s, x, y, z, h=9., r=2.2, seed=0, col=(.10, .17, .12, 1.), bark=(.17, .13, .10, 1.), detail=1, bare=.10):
    """boughs in whorls round one stem, each drooping and turning up at its end. detail 2: about 6000 triangles, 1: 1500, 0: 250"""
    g = random.Random(seed); lx, ly = g.uniform(-.02, .02) * h, g.uniform(-.02, .02) * h
    s.tube([(x, y, z - .3), (x + lx * .4, y + ly * .4, z + h * .5), (x + lx, y + ly, z + h * .97)], [.016 * h, .010 * h, .002 * h], bark, 6 if detail else 4)
    if detail == 0:
        for i in range(6):
            t = bare + (1 - bare) * i / 6; R = r * (1 - t) ** .85 * g.uniform(.88, 1.1); zt = z + h * min(1., t + .26); zb = z + h * t; n = 7; P = [(x + lx * t + R * (1 if k % 2 else .58) * math.cos(math.pi * k / n + i), y + ly * t + R * (1 if k % 2 else .58) * math.sin(math.pi * k / n + i), zb + (0 if k % 2 else .05 * h)) for k in range(2 * n)]
            s.add([(x + lx * t, y + ly * t, zt)] + P + [(x + lx * t, y + ly * t, zb + .06 * h)], [[0, 1 + k, 1 + (k + 1) % (2 * n)] for k in range(2 * n)] + [[2 * n + 1, 1 + (k + 1) % (2 * n), 1 + k] for k in range(2 * n)], shade(col, g.uniform(.82, 1.2)))
        return
    m = 17 if detail > 1 else 11
    for i in range(m):
        t = bare + (1 - bare) * (i / m) ** .92; R = r * (1 - t) ** .80 * g.uniform(.86, 1.12) + .05; n = (9 if detail > 1 else 6) if t < .8 else 5
        for k in range(n):
            a = 6.2832 * (k + g.uniform(-.22, .22)) / n + i * 1.1; b = (x + lx * t, y + ly * t, z + h * (t + .05 * g.random()) + .05); q = R * g.uniform(.72, 1.1)
            leaf(s, b, a, q, q * (.62 if detail > 1 else .78) + .06, shade(col, g.uniform(.72, 1.35)), g.uniform(-.05, .2), g.uniform(.5, .9), .30, (.25, .8, .42, 1., .5, .86, .4, .66, .3, .05) if detail > 1 else (.25, .95, .5, .9, .4, .05), .02)
            if detail > 1 and q > .5:
                for e in (-.5, .5): leaf(s, (b[0] + .35 * q * math.cos(a), b[1] + .35 * q * math.sin(a), b[2] - .04 * q), a + e, q * .55, q * .26, shade(col, g.uniform(.8, 1.4)), 0., .9, .3, (.3, 1., .5, .8, .05), .02)


def oak(name, x, y, z, h=9., spread=None, seed=0, detail=1, kind=0, wide=False):
    """an oak or a maple in one of the four autumn colours"""
    S = O._tree(name, x, y, z, h, spread or h * (1.05 if wide else .72), seed, detail, 'live_oak' if wide else 'red_oak', leaf=AUTUMN[kind % 4])
    return S


def fallen(s, spots, seed=0, size=.07, cols=AUTUMN[0] + AUTUMN[1] + AUTUMN[2]):
    """leaves on the ground at [(x, y, z)], each lying its own way"""
    g = random.Random(seed)
    for x, y, z in spots:
        a, k = g.uniform(0, 6.28), size * g.uniform(.7, 1.3); c, d = math.cos(a) * k, math.sin(a) * k; u = g.uniform(.004, .03)
        s.add([(x - c, y - d, z + .006), (x + d * .5, y - c * .5, z + u), (x + c, y + d, z + .010), (x - d * .5, y + c * .5, z + u * .5), (x, y, z)], [[0, 1, 2, 3], [0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0]], shade(g.choice(cols), g.uniform(.8, 1.2)))


def leaf_heap(s, x, y, z, r=.9, h=.45, seed=0, cols=AUTUMN[0] + AUTUMN[1] + AUTUMN[2], n=150, lie=None):
    """raked leaves: a lumpy core and leaves all over it and round its foot. lie(x, y): the ground"""
    g = random.Random(seed); lie = lie or (lambda a, b: z)
    s.lump((x, y, lie(x, y) + .02), r * .80, shade(cols[seed % len(cols)], .6), k=.82 * h / r, noise=.07, seed=seed, n=16, m=9, rough=.05)
    for i in range(n):
        t = (i + .5) / n; a, q = i * 2.39996 + g.uniform(-.2, .2), math.sqrt(t) * r * 1.32; X, Y = x + q * math.cos(a), y + q * math.sin(a); u = min(1., q / r); H = h * math.sqrt(max(0., 1 - u * u)) * .98; k = g.uniform(.07, .13); b = g.uniform(0, 6.28)
        f = min(1.2, h * u / r / max(.18, math.sqrt(max(0., 1 - u * u)))) if u < 1 else .05; O_ = (X, Y, lie(X, Y) + H + g.uniform(.0, .03)); e1 = (-math.sin(a), math.cos(a), g.uniform(-.35, .35)); e2 = (math.cos(a), math.sin(a), -f + g.uniform(-.3, .5))
        P_ = lambda c, d, w: tuple(O_[j] + (e1[j] * c + e2[j] * d) * k + (w if j == 2 else 0) for j in range(3))
        s.add([P_(math.cos(b) * 1.1, math.sin(b) * 1.1, .02), P_(-math.sin(b) * .7, math.cos(b) * .7, .0), P_(-math.cos(b), -math.sin(b), .02), P_(math.sin(b) * .7, -math.cos(b) * .7, .0), P_(0, 0, -.03)], [[0, 1, 2, 3], [0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0]], shade(g.choice(cols), g.uniform(.75, 1.3)))
