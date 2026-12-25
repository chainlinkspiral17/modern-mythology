"""Cloth somebody has made: pictures of cloth sewn on cloth and hung from a stick, patchwork, woven rugs, a knitted throw.
Frames: a hanging has its top middle at the frame's zero, its face toward -y.
"""
import math
import random

from .deep_works import shade
from .deep_desert import noise
from .deep_den import drape

LINEN = (.66, .56, .40, 1.)


def hanging(s, w, h, ground, pieces=(), stick=(.26, .17, .10, 1.), fringe=.05, cord=.16, seed=0, stitch=True):
    """pieces: (outline [(x, z), …] from the top middle down, colour) in the order they are sewn; x -w/2..w/2, z 0..-h"""
    g = random.Random(seed); ph = g.uniform(0, 6)
    F = lambda u, v: (w * (u - .5) * (1 - .015 * math.sin(3.14 * v)), -.022 - .005 * math.sin(u * 9 + ph) * v - .004 * math.sin(v * 7 + u * 3), -h * v)
    s.cloth(F, 14, 16, .008, ground, paint=lambda a, b: shade(ground, .92 + .16 * noise(a * 9, b * 11, seed)))
    for i, (P, c) in enumerate(pieces):
        a = sum(P[k][0] * P[(k + 1) % len(P)][1] - P[(k + 1) % len(P)][0] * P[k][1] for k in range(len(P))); P = P if a > 0 else P[::-1]
        d = .036 + .0025 * (i % 7) + .0004 * i; s.prism(P, .010, shade(c, g.uniform(.94, 1.06)), 'y', (0, -d, 0))
        if stitch and len(P) < 9:
            for p, q in zip(P, P[1:] + P[:1]):
                L = math.dist(p, q); cx, cz = sum(e[0] for e in P) / len(P), sum(e[1] for e in P) / len(P)
                for k in range(int(L / .05)):
                    t = (k + .5) / int(L / .05); x, z = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t; x, z = x + (cx - x) * .08, z + (cz - z) * .08; e = .012 / L; s.bar((x - (q[0] - p[0]) * e, -d - .0062, z - (q[1] - p[1]) * e), (x + (q[0] - p[0]) * e, -d - .0062, z + (q[1] - p[1]) * e), .003, .002, shade(LINEN, 1.15), up=(0, 1, 0))
    s.rod((-w / 2 - .05, -.024, .006), (w / 2 + .05, -.024, .010), .011, stick, 8)
    if cord: s.tube([(-w / 2 - .02, -.024, .012), (0, -.006, cord), (w / 2 + .02, -.024, .014)], .0025, shade(LINEN, .8), 4); s.lathe([(0, -.03), (.006, -.028), (.006, -.0)], (.4, .4, .4, 1.), 8, 'y', (0, 0, cord))
    if fringe:
        n = int(w / .022)
        for i in range(n): x, y, z = F((i + .5) / n, 1.); s.rod((x, y, z + .01), (x + g.uniform(-.008, .008), y, z - fringe * g.uniform(.7, 1.15)), .004, shade(ground, g.uniform(.85, 1.1)), 4)


def disc(x, z, r, n=22): return [(x + r * math.cos(6.2832 * i / n), z + r * math.sin(6.2832 * i / n)) for i in range(n)]
def rect(x0, x1, z0, z1, g=None, k=.008): return [(x + (g.uniform(-k, k) if g else 0), z + (g.uniform(-k, k) if g else 0)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
def petal(x, z, a, L, w): c, d = math.cos(a), math.sin(a); return [(x + c * L * t - d * w * k, z + d * L * t + c * w * k) for t, k in ((0, 0), (.25, .38), (.55, .5), (.85, .26), (1, 0), (.85, -.26), (.55, -.5), (.25, -.38))]


def patchwork(w, h, nx, nz, cols, seed=0, top=0.):
    """squares and halves of squares over the whole of a hanging"""
    g = random.Random(seed); O = []
    for i in range(nx):
        for j in range(nz):
            x0, x1, z1, z0 = -w / 2 + w * i / nx + .004, -w / 2 + w * (i + 1) / nx - .004, top - h * j / nz - .004, top - h * (j + 1) / nz + .004; k = g.random(); c = lambda: g.choice(cols)
            if k < .5: O.append((rect(x0, x1, z0, z1, g, .004), c()))
            elif k < .75: O += [([(x0, z0), (x1, z0), (x1, z1)], c()), ([(x0, z0), (x1, z1), (x0, z1)], c())]
            else: m = (z0 + z1) / 2 + g.uniform(-.2, .2) * (z1 - z0); O += [(rect(x0, x1, z0, m - .003), c()), (rect(x0, x1, m + .003, z1), c())]
    return O


def patches(cols, nx, ny, seed=0, joint=.0):
    """a colour for each point of a quilt: for drape(paint=…) and cloth(paint=…)"""
    g = random.Random(seed); T = [[shade(g.choice(cols), g.uniform(.85, 1.12)) for _ in range(ny + 1)] for _ in range(nx + 1)]
    return lambda a, b: T[int(min(.999, max(0, a)) * nx)][int(min(.999, max(0, b)) * ny)]


def woven(s, w, d, cols, seed=0, rows=None, fringe=.06, z=.012):
    """a flat woven rug lying on z = 0, its bands across x: every row its own threads, the edge not quite straight"""
    g = random.Random(seed); n = rows or int(d / .034); s.box((0, 0, z / 2 - .001), (w - .02, d - .02, z - .002), shade(cols[0], .5), ch=0)
    for j in range(n):
        y = -d / 2 + d * (j + .5) / n; t = noise(j * .16, 1.5, seed); base = cols[int(t * 1.6 * len(cols)) % len(cols)]; e = .012 * math.sin(j * .45) + g.uniform(-.006, .006); x = -w / 2 + e
        while x < w / 2 + e - .004:
            b = min(w / 2 + e, x + g.uniform(.05, .34)); c = base if g.random() < .72 else g.choice(cols); s.box(((x + b) / 2, y, z + .001 + .0015 * (j % 2)), (b - x + .001, d / n - .003, .008), shade(c, g.uniform(.78, 1.22)), ch=0); x = b
    if fringe:
        for k in (-1, 1):
            for i in range(int(w / .04)): x = -w / 2 + (i + .5) * .04; s.rod((x, k * d / 2, .008), (x + g.uniform(-.015, .015), k * (d / 2 + fringe * g.uniform(.6, 1.1)), .005), .0045, shade(LINEN, .8), 4)


def knitted(s, u0, u1, path, col, seed=0, folds=3, fringe=.09, deep=.020):
    """a thick knitted throw over something: ribs that run with its length, a knotted fringe"""
    drape(s, u0, u1, path, col, seed=seed, th=.026, folds=folds, deep=deep, paint=lambda a, b: shade(col, .86 + .22 * (math.sin(a * folds * 7 * 3.1416) > 0) - .10 * (math.sin(b * 60) > .5)), fringe=fringe)


def bedclothes(s, L, hw, top, col, foot=.60, near=.56, far=.34, seed=0, deep=.060, n=74, t=.016, lay=None, lift=0., paint=None, m=None, crease=0.):
    """the cover of an unmade bed: over the mattress in ridges, hanging in folds at the foot (+x) and on both sides, trailing where it meets
    the floor. Frame: x = 0 where it starts below the pillows, y = 0 the bed's middle, z = 0 the floor; near is the side toward -y.
    lay(u, v) -> (a, b): a second cloth over the first, only there; lift: how far it lies above"""
    q0 = seed * 1.7

    def fn(u, v):
        a, b = lay(u, v) if lay else (-.02 + u * (L + foot), -hw - near + v * (2 * hw + near + far)); ax, by = max(0., a - L), max(0., abs(b) - hw); q_ = max(ax, by) / (math.hypot(ax, by) or 1.); ax, by = ax * q_, by * q_; d = math.hypot(ax, by); w = 1 - min(1., d / .08)
        ph = (b if ax > by else a) * 15 + 1.5 * math.sin(b * 3 + a * 2 + q0); fl = (.035 + .045 * math.sin(ph) + .02 * math.sin(ph * 2.3 + 1)) * min(1., d / .25) + .03 * (1 - w); nx, ny = (ax / d, by / d * (1 if b > 0 else -1)) if d > 1e-6 else (0, 0)
        z = top + w * (.018 + deep * abs(math.sin(a * 4.1 + 2.4 * math.sin(b * 2.1 + 1 + q0))) ** 1.5 * (.5 + .5 * noise(a * 2, b * 2, 3 + seed)) + .025 * noise(a * 5, b * 5, 4 + seed) + crease * (1 - abs(math.sin(a * 9 + 3.4 * math.sin(b * 4.3 + q0) + 2.2 * noise(a * 3, b * 3, 9)))) ** 2 * noise(a * 2.2 + 5, b * 2.2, 7 + seed) * 2) - max(0., d - .03) * .98 + lift * w
        lim = .014 + .006 * (1 + math.sin(ph)); over = max(0., lim - z); fl += lift * (1 - w); lim += lift * .5; return (min(a, L) + nx * (fl + over * .35), max(-hw, min(hw, b)) + ny * (fl + over * .35), max(z, lim))
    s.cloth(fn, n, m or n, t, col, paint)
