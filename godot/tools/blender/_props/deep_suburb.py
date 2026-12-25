"""A street of houses with everything on the ground joined up: a crowned road with gutters, a kerb that drops at every drive, verges,
poured walks with their joints, lawns, and concrete drives that run without a gap from the garage door over the walk to the road.
Side frame: v is the distance from the road's middle line; the north side has y = yc + v, the south side y = yc - v.
"""
import math
import random

from .deep_works import Shape, shade
from .deep_desert import noise, fbm, smooth

ASPHALT, CONCRETE, TURF, KERB = (.24, .24, .25, 1.), (.56, .54, .50, 1.), (.25, .37, .13, 1.), (.60, .58, .54, 1.)
ROAD, K1, W0, W1 = 3.6, 3.8, 6.0, 7.5
Z_ROAD, Z_KERB, Z_WALK = -.42, -.26, -.24


def ladder(a, b, near, far, x0=-34., x1=34.):
    """steps from a to b: short ones between x0 and x1, long ones elsewhere"""
    o, x = [a], a
    while x < b - .01: x = min(b, x + (near if x0 <= x < x1 else far)); o.append(x)
    return o


def sheet(s, X, Y, z, col, deep=.4, skirt=True):
    """ground over the grid X by Y: z(x, y), col(x, y); its edges go down, so that it is a solid"""
    n, m = len(X), len(Y)
    v = [(x, y, z(x, y)) for x in X for y in Y]
    f, c = [], []
    for i in range(n - 1):
        for j in range(m - 1): f.append([i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1]); c.append(col((X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2))
    if skirt:
        ring = [i * m for i in range(n)] + [(n - 1) * m + j for j in range(1, m)] + [i * m + m - 1 for i in range(n - 2, -1, -1)] + [j for j in range(m - 2, 0, -1)]
        b = len(v); v += [(v[k][0], v[k][1], v[k][2] - deep) for k in ring]
        for i in range(len(ring)): j = (i + 1) % len(ring); f.append([ring[i], b + i, b + j, ring[j]]); c.append(shade(col(*v[ring[i]][:2]), .7))
    s.add(v, f, c, closed=False)


def turf(x, y, seed=0, base=TURF):
    k = .92 + .10 * noise(x * .35, y * .35, seed) + .08 * noise(x * 1.3, y * 1.3, seed + 1)
    d = smooth(.62, .85, noise(x * .16 + 7, y * .16, seed + 2))
    return shade(tuple(base[i] + ((.40, .38, .18)[i] - base[i]) * d * .28 for i in range(3)) + (1.,), k)


def slabs(s, x0, x1, y0, y1, z, step=1.5, along='x', col=CONCRETE, seed=0, t=.14, gap=.018):
    """poured concrete with a joint every `step`; z: a height, or z(x, y)"""
    g = random.Random(seed)
    L = (x1 - x0) if along == 'x' else (y1 - y0)
    n = max(1, round(abs(L) / step))
    zz = z if callable(z) else (lambda x, y: z)
    for i in range(n):
        a, b = (x0 + L * i / n + gap / 2, x0 + L * (i + 1) / n - gap / 2) if along == 'x' else (y0 + L * i / n + gap / 2, y0 + L * (i + 1) / n - gap / 2)
        P = [(a, y0), (b, y0), (b, y1), (a, y1)] if along == 'x' else [(x0, a), (x1, a), (x1, b), (x0, b)]
        c = shade(col, g.uniform(.90, 1.08))
        s.add([(x, y, zz(x, y)) for x, y in P] + [(x, y, zz(x, y) - t) for x, y in P], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[j, j + 4, (j + 1) % 4 + 4, (j + 1) % 4] for j in range(4)], c)
    s.box(((x0 + x1) / 2, (y0 + y1) / 2, min(zz(x0, y0), zz(x1, y1)) - t - .01), (abs(x1 - x0), abs(y1 - y0), .06), shade(col, .45), ch=0)


def lawn_z(v): return Z_WALK + .02 + .19 * smooth(W1, W1 + 9, v)


class Street:
    """along x at y = yc from x0 to x1. lots: north and south, lists of drives (x of its middle, width, v of the garage door)"""

    def __init__(self, yc, x0, x1, north, south, back=46., seed=1): self.yc, self.x0, self.x1, self.N, self.S, self.back, self.seed = yc, x0, x1, north, south, back, seed

    def build(self, prefix="Street"):
        yc, x0, x1, g = self.yc, self.x0, self.x1, random.Random(self.seed)
        s = Shape(prefix + "_Road", 60)
        X = ladder(x0, x1, 2.4, 9.)
        def zr(x, y): d = abs(y - yc) / ROAD; return Z_ROAD + .09 * (1 - d * d)
        sheet(s, X, [yc + ROAD * k for k in (-1, -.8, -.55, -.28, 0, .28, .55, .8, 1)], zr, lambda x, y: shade(ASPHALT, .84 + .22 * noise(x * .22, y * .5, 4) + .12 * noise(x * 1.1, y * 1.1, 5) - .08 * (abs(abs(y - yc) - 1.7) < .5)))
        for i in range(14):                                 # the seams the crew has run over the cracks
            x, y = g.uniform(max(x0, -45), min(x1, 45)), yc + g.uniform(-3, 3); P = []
            for k in range(9): P.append((x, y, zr(x, y) + .004)); x += g.uniform(-.5, .5) + (.5 if i % 2 else 0); y = max(yc - 3.4, min(yc + 3.4, y + g.uniform(-.1, .75)))
            for a, b in zip(P, P[1:]): s.bar(a, b, .05, .012, (.12, .12, .13, 1.))
        s.lathe([(0, 0), (.33, 0), (.33, .012), (.37, .012), (.37, -.02)], (.22, .21, .20, 1.), 24, c=(6.5, yc + .9, zr(6.5, yc + .9) + .002)); s.emit()
        for side, L in ((1, self.N), (-1, self.S)): self._side(prefix + ('_N' if side > 0 else '_S'), side, sorted(L))

    def _side(self, name, sg, drives):
        yc, x0, x1 = self.yc, self.x0, self.x1
        back = self.back if not isinstance(self.back, tuple) else self.back[0 if sg > 0 else 1]     # (north, south): how deep the lawns go
        Y = lambda v: yc + sg * v
        s, w, t, d = Shape(name + "_Kerb"), Shape(name + "_Walk"), Shape(name + "_Lawn", 60), Shape(name + "_Drives")
        # the kerb and its gutter pan, dropped at each mouth
        runs, x = [], x0
        for c, wd, _ in drives: runs.append((x, c - wd / 2 - .9)); x = c + wd / 2 + .9
        runs.append((x, x1))
        for a, b in runs:
            n = max(1, round((b - a) / (3. if a > -50 and b < 60 else 14.)))
            for i in range(n):
                p, q = a + (b - a) * i / n + .006, a + (b - a) * (i + 1) / n - .006
                s.box(((p + q) / 2, Y((ROAD + K1) / 2), (Z_KERB + Z_ROAD) / 2 - .06), (q - p, K1 - ROAD, Z_KERB - Z_ROAD + .12), shade(KERB, .92 + .14 * noise(p, sg, 3)), ch=.03)
        s.box(((x0 + x1) / 2, Y(ROAD - .20), Z_ROAD - .005), (x1 - x0, .42, .05), shade(KERB, .88), ch=0)
        for c, wd, _ in drives:
            for k in (-1, 1): e = c + k * (wd / 2 + .45); s.prism([(e - k * .45, Z_ROAD + .03), (e + k * .45, Z_KERB), (e + k * .45, Z_ROAD - .1), (e - k * .45, Z_ROAD - .1)][::k], K1 - ROAD, KERB, 'y', (0, Y((ROAD + K1) / 2), 0))
        # the walk, straight through: the drives' concrete crosses it at its own height
        x = x0
        for c, wd, _ in drives + [(x1 + 99, 0, 0)]:
            b = min(x1, c - wd / 2)
            if b - x > .3: slabs(w, x, b, min(Y(W0), Y(W1)), max(Y(W0), Y(W1)), Z_WALK, 1.5 if x > -45 and b < 60 else 6., seed=int(x * 3))
            x = c + wd / 2
            if x >= x1: break
        # the drives: a flared apron over the verge, thick slabs over the walk, and on up to the garage door
        for i, (c, wd, vg) in enumerate(drives):
            P = [(c - wd / 2 - .9, K1 - .22), (c + wd / 2 + .9, K1 - .22), (c + wd / 2, W0), (c - wd / 2, W0)]
            z = [Z_ROAD + .035, Z_ROAD + .035, Z_WALK + .004, Z_WALK + .004]
            q = [(a, Y(v), zz) for (a, v), zz in zip(P, z)]
            for k in (0, 1):                                 # poured in two halves
                A = [tuple(q[0][j] + (q[1][j] - q[0][j]) * u for j in range(3)) for u in ((0, .497), (.503, 1))[k]] + [tuple(q[3][j] + (q[2][j] - q[3][j]) * u for j in range(3)) for u in ((.497, 0), (1, .503))[k]]
                f = [[0, 1, 2, 3], [7, 6, 5, 4]] + [[j, j + 4, (j + 1) % 4 + 4, (j + 1) % 4] for j in range(4)]
                d.add(A + [(a, b, e - .16) for a, b, e in A], f, shade(CONCRETE, .96 + .07 * k))
            zf = lambda x, y: lawn_z(abs(y - yc)) + .03 if abs(y - yc) > W1 + .01 else Z_WALK + .004
            for k in (0, 1):
                a, b = (c - wd / 2, c - .012) if k == 0 else (c + .012, c + wd / 2)
                slabs(d, a, b, min(Y(W0), Y(W1)), max(Y(W0), Y(W1)), Z_WALK + .004, 1.5, 'y', seed=i * 7 + k)
                slabs(d, a, b, min(Y(W1), Y(vg)), max(Y(W1), Y(vg)), zf, 3.0, 'y', seed=i * 9 + k)
        # grass: the verge and the lawns, up to the drives' edges
        x = x0
        for c, wd, vg in drives + [(x1 + 99, 0, 0)]:
            b = min(x1, c - wd / 2)
            if b - x > .3:
                for (v0, v1) in ((K1, W0), (W1, back)):
                    V = ladder(v0, v1, 1.1 if v0 == K1 else 1.5, 5., -99, 19.); V = sorted(Y(v) for v in V)
                    zz = (lambda X_, Y_: Z_KERB + .005 + .012 * noise(X_, Y_, 2)) if v0 == K1 else (lambda X_, Y_: lawn_z(abs(Y_ - yc)) + .03 * fbm(X_ * .3, Y_ * .3, 6) - .015)
                    sheet(t, ladder(x, b, 1.5, 8.), V, zz, lambda X_, Y_: turf(X_, Y_, self.seed), deep=.25)
            if x < x1 and v0 == W1 and c < x1 and vg < back:      # behind the garage
                V = sorted(Y(v) for v in ladder(vg, back, 3., 6., -99, 99)); sheet(t, [c - wd / 2, c, c + wd / 2], V, lambda X_, Y_: lawn_z(abs(Y_ - yc)), lambda X_, Y_: turf(X_, Y_, self.seed), deep=.25)
            x = c + wd / 2
            if x >= x1: break
        for q in (s, w, t, d): q.emit()


def pickets(s, a, b, z, h=.90, col=(.80, .78, .72, 1.), gap=.125, foot=.10, r=.035, turned=False):
    """a porch rail from a to b (x, y) standing on z: a moulded top rail, a bottom rail, square pickets"""
    L = math.dist(a, b); n = max(1, int(L / gap))
    A, B = (lambda q: (*a, z + q)), (lambda q: (*b, z + q))
    s.bar(A(h), B(h), .095, .045, col); s.bar(A(h - .035), B(h - .035), .055, .05, shade(col, .95)); s.bar(A(foot), B(foot), .06, .05, col)
    for i in range(n): t = (i + .5) / n; s.box((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z + (h + foot) / 2 - .01), (r, r, h - foot - .06), col, yaw=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), ch=.003)


def post(s, x, y, z, H, col=(.80, .78, .72, 1.), w=.17, plinth=1.02):
    """a square porch post with a boxed base, a cap to the base, a capital"""
    s.box((x, y, z + H / 2), (w, w, H), col, ch=.008)
    if plinth: s.box((x, y, z + plinth / 2), (w + .09, w + .09, plinth), shade(col, 1.02), ch=.008); s.box((x, y, z + plinth + .02), (w + .15, w + .15, .045), col, ch=.012); s.box((x, y, z + .07), (w + .13, w + .13, .14), col, ch=.01)
    for i, k in enumerate((.07, .12, .16)): s.box((x, y, z + H - .15 + .05 * i), (w + k, w + k, .05), col, ch=.006)


def lap(s, u0, u1, z0, z1, col, holes=(), step=.115, y=0., seed=0, t=.020):
    """lap siding in a wall frame (outside toward -y): boards that lean out at their lower edge, stopped at the holes (u0, u1, z0, z1)"""
    g = random.Random(seed); n = int((z1 - z0) / step)
    for i in range(n):
        a, b = z0 + step * i, z0 + step * (i + 1) + .012; m = (a + b) / 2
        run = [(u0, u1)]
        for p, q, c, d in holes:
            if c < m < d: run = [r for x0, x1 in run for r in ((x0, min(x1, p)), (max(x0, q), x1)) if r[1] - r[0] > .01]
        for x0, x1 in run: s.prism([(y, a), (y, b), (y - .006, b), (y - t, a)], x1 - x0, shade(col, g.uniform(.95, 1.04)), 'x', ((x0 + x1) / 2, 0, 0))


def shutter(s, u, z0, z1, w, col, y=0.):
    """a louvred shutter in a wall frame, outside toward -y"""
    h = z1 - z0
    for k in (-1, 1): s.box((u + k * (w / 2 - .025), y - .020, (z0 + z1) / 2), (.05, .04, h), col, ch=.004)
    for z in (z0 + .035, (z0 + z1) / 2, z1 - .035): s.box((u, y - .020, z), (w - .1, .04, .07), col, ch=.004)
    for a, b in ((z0 + .07, (z0 + z1) / 2 - .035), ((z0 + z1) / 2 + .035, z1 - .07)):
        n = int((b - a) / .045)
        for i in range(n): s.box((u, y - .018, a + (b - a) * (i + .5) / n), (w - .1, .036, .008), shade(col, 1.08), roll=38, ch=0)
    s.box((u, y - .003, (z0 + z1) / 2), (w - .1, .006, h - .1), shade(col, .5), ch=0)


def lounge(s, c, cloth=(.56, .48, .38, 1.), iron=(.10, .10, .10, 1.), pillow=(.40, .48, .54, 1.), seed=0, bar=True):
    """an iron garden armchair with deep cushions, facing -y; s its frame, c its cushions"""
    from .deep_den import cushion
    for k in (-1, 1):
        P = [(k * .36, -.40, 0), (k * .355, -.375, .30), (k * .35, -.36, .52), (k * .35, -.33, .60), (k * .35, -.22, .635), (k * .35, .05, .625), (k * .345, .26, .60), (k * .34, .34, .54)]
        s.tube(P, .017, iron, 8); s.tube([(k * .345, .20, .30), (k * .345, .36, .02), (k * .345, .38, 0)], .016, iron, 8)
        s.tube([(k * .33, -.36, .30), (k * .33, .22, .27), (k * .325, .36, .58), (k * .32, .47, .98)], .016, iron, 8); s.tube([(k * .345, -.375, .30), (k * .33, -.36, .30)], .015, iron, 6)
    for i in range(6): t = i / 5; y, z = .24 + .22 * t, .34 + .62 * t; s.rod((-.325, y, z), (.325, y, z), .009, iron, 6)
    for y in (-.36, -.12, .12): s.rod((-.34, y, .30 - .03 * (y + .36) / .5), (.34, y, .30 - .03 * (y + .36) / .5), .012, iron, 6)
    cushion(c, (0, -.05, .385), (.64, .66, .16), cloth, seed=seed, r=.09, crown=.03, dent=.012, pitch=0, roll=-3)
    with c.at((0, .285, .72), roll=70): cushion(c, (0, 0, 0), (.62, .62, .16), cloth, seed=seed + 1, r=.10, crown=.045, dent=.01)
    with c.at((.10 * (1 if seed % 2 else -1), .13, .61), roll=66, yaw=8 if seed % 2 else -10):
        cushion(c, (0, 0, 0), (.42, .36, .13), pillow, seed=seed + 2, r=.06, crown=.05)
        if bar: [c.box((u, 0, .075 - abs(u) * .12), (.022, .30, .012), (.66, .64, .56, 1.), ch=0) for u in (-.12, -.07, 0, .07, .12)]


def beer_cooler(s, ice, cans=((.20, .34, .50, 1.), (.62, .63, .64, 1.)), body=(.12, .22, .34, 1.), lid=True):
    """a hard cooler standing open: a rounded body, a pale rim and liner, ice, cans stuck in it; the lid leans on its hinge. Front -y"""
    from .deep_den import _rr
    R = [[(x * k, y * k, z) for x, y in _rr(.66, .42, .06, 4)] for k, z in ((.90, 0), (.93, .015), (1.0, .36), (1.0, .37))]
    s.loft(R, body); W = (.80, .79, .75, 1.)
    A = [[(x * k + 0, y * q, z) for x, y in _rr(.68, .44, .065, 4)] for k, q, z in ((1.0, 1.0, .35), (1.01, 1.01, .37), (1.01, 1.01, .425), (.99, .99, .435), (.90, .85, .435), (.88, .82, .30), (.88, .82, .28))]
    s.loft(A + [A[0]], W, caps=False); s.box((0, 0, .29), (.60, .37, .02), W, ch=0)
    for k in (-1, 1): s.tube([(k * .335, -.09, .33), (k * .385, -.085, .33), (k * .385, .085, .33), (k * .335, .09, .33)], .012, W, 6)
    s.box((0, -.222, .33), (.09, .02, .10), W, ch=.005); s.box((0, -.208, .14), (.18, .006, .06), shade(body, 1.5), ch=0)
    if lid:
        with s.at((0, .235, .435), roll=100): s.loft([[(x * k, y * k + .23, z) for x, y in _rr(.68, .45, .065, 4)] for k, z in ((.97, 0), (1.0, .01), (1.0, .055), (.94, .07))], W)
    g = random.Random(3)
    for i in range(46): ice.lump((g.uniform(-.27, .27), g.uniform(-.16, .16), .315 + g.uniform(-.01, .03)), g.uniform(.022, .034), (.80, .86, .88, 1.), k=.8, noise=.2, seed=i, n=6, m=4)
    for i, (x, y, t) in enumerate(((-.22, -.08, 6), (-.12, .05, -5), (-.03, -.08, 3), (.07, .06, -8), (.16, -.07, 7), (.23, .06, -4))):
        with ice.at((x, y, .305), pitch=t, roll=-t): can(ice, cans[i % 2])


def can(s, col, z=0.):
    M = (.70, .70, .70, 1.)
    s.lathe([(0, z + .004), (.023, z), (.026, z + .003), (.033, z + .012), (.033, z + .106), (.027, z + .118), (.027, z + .122), (.024, z + .122), (.024, z + .117), (0, z + .117)], [M, M, M, col, M, M, M, M, M], 16)
    s.lathe([(.0332, z + .045), (.0336, z + .045), (.0336, z + .080), (.0332, z + .080)], shade(col, 1.6), 16, loop=True)


def blooms(s, x, y, z, r, h, n, col=(.80, .80, .70, 1.), seed=0, size=.085):
    """heads of flower over a bush r wide and h high"""
    g = random.Random(seed)
    for i in range(n): a, q = i * 2.4, r * .98 * math.sqrt((i + .5) / n); s.lump((x + q * math.cos(a), y + q * math.sin(a), z + h * (1.02 - .52 * (q / r) ** 2) + g.uniform(-.03, .03)), size * g.uniform(.8, 1.2), shade(col, g.uniform(.9, 1.08)), k=.8, noise=.18, seed=i, n=9, m=5)
