# _props/deep_desert.py
# ════════════════════════════════════════════════════════════════
# DRY COUNTRY, AND ONE GREAT TREE (draft 1, 2026-12-25), Volume 5 prologue
#
#   noise, ridged            smooth random fields, the same every time
#   polar_ground             land whose cells grow with the distance from where one stands
#   strata_ring              the outline of a cliff at a height: layers that stand proud or are eaten back
#   cliff                    a wall of such rings, looking out (a mesa) or in (a chasm)
#   spire, boulder, sage, joshua, dry_grass, prickly
#   great_tree, root         a tree some hundred generations old
# Everything draws into a deep_works Shape; metres; nothing free in the air under 2 cm.
# ════════════════════════════════════════════════════════════════
import math
import random

from .deep_works import Shape, shade   # noqa: F401
from .deep_river import leafy          # noqa: F401


def _h(i, j, k):
    n = (i * 374761393 + j * 668265263 + k * 2147483647) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.


def noise(x, y, k=0):
    """0..1, smooth, one bump to a unit"""
    i, j = math.floor(x), math.floor(y)
    f, g = x - i, y - j
    f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    a, b, c, d = _h(i, j, k), _h(i + 1, j, k), _h(i, j + 1, k), _h(i + 1, j + 1, k)
    return (a + (b - a) * f) * (1 - g) + (c + (d - c) * f) * g


def fbm(x, y, k=0, n=3):
    s, a, t = 0., .5, 0.
    for i in range(n): s += a * noise(x * 2 ** i, y * 2 ** i, k + i); t += a; a *= .5
    return s / t


def ridged(x, y, k=0, n=4):
    """0..1 with sharp crests: mountains, dunes"""
    s, a, t = 0., .5, 0.
    for i in range(n): s += a * (1 - abs(2 * noise(x * 2.1 ** i, y * 2.1 ** i, k + i) - 1)) ** 2; t += a; a *= .5
    return s / t


def smooth(a, b, x):
    t = max(0., min(1., (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def polar_ground(s, cx, cy, rings, n, height, colour, hole=None, under=.6, sector=None):
    """land round (cx, cy): rings = the radii, n spokes; hole(x, y) True: that cell is left out. Its rim goes down a little so that it has an edge"""
    a0, a1 = sector or (0., 2 * math.pi)
    full = sector is None
    m = n if full else n + 1
    V = []
    for r in rings:
        for k in range(m):
            a = a0 + (a1 - a0) * k / n
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            V.append((x, y, height(x, y)))
    F, C = [], []
    for i in range(len(rings) - 1):
        for k in range(n):
            q = (k + 1) % m if full else k + 1
            f = [i * m + k, (i + 1) * m + k, (i + 1) * m + q, i * m + q]
            c = [sum(V[j][e] for j in f) / 4 for e in range(3)]
            if hole and hole(c[0], c[1]): continue
            p, e, g = V[f[0]], V[f[1]], V[f[3]]
            u, w = [e[j] - p[j] for j in range(3)], [g[j] - p[j] for j in range(3)]
            nz = u[0] * w[1] - u[1] * w[0]
            nn = math.sqrt((u[1] * w[2] - u[2] * w[1]) ** 2 + (u[2] * w[0] - u[0] * w[2]) ** 2 + nz ** 2) or 1.
            F.append(f)
            C.append(colour(c[0], c[1], c[2], abs(nz) / nn))
    if rings[0] > .01 and full: F.append(list(range(m))); C.append(colour(cx, cy, height(cx, cy), 1.))
    s.add(V, F, C, closed=False)


STRATA = ((.52, .27, .16, 1.), (.66, .42, .27, 1.), (.44, .21, .14, 1.), (.72, .56, .40, 1.), (.58, .30, .19, 1.), (.40, .22, .20, 1.), (.68, .47, .32, 1.), (.50, .25, .16, 1.), (.76, .62, .46, 1.), (.46, .24, .17, 1.), (.60, .35, .22, 1.), (.38, .19, .15, 1.))


def cliff(s, outline, z0, z1, n=140, seed=0, layer=1.3, bite=.55, crack=.35, lean=.05, inward=False, cols=STRATA, base=0):
    """a cliff of layers between z0 and z1: outline(a) = its radius point (x, y) at the angle a, at the top. Hard layers stand out, soft ones
    are eaten back; cracks run down through several. inward: the walls of a pit, seen from inside. Returns ring(a, z) -> point"""
    g = random.Random(seed)
    L = []
    z = z1
    i = 0
    while z > z0 + .05:
        h = min(z - z0, layer * g.uniform(.45, 1.6))
        L.append((z, z - h, bite * g.uniform(.0, 1.), cols[(i + base) % len(cols)], i % 2))
        z -= h
        i += 1
    cr = [g.uniform(-1, 1) * (1 if g.random() < .5 else .3) for _ in range(n)]
    sgn = -1 if inward else 1

    def at(k, z, off, j):
        a = 2 * math.pi * k / n
        x, y = outline(a)
        cx = cy = 0.
        o = outline(a + math.pi)
        cx, cy = (x + o[0]) / 2, (y + o[1]) / 2
        r = math.hypot(x - cx, y - cy)
        d = sgn * (lean * (z1 - z) - off + crack * cr[k] * (.6 + .4 * math.sin(j * 1.7 + k)) + .16 * (noise(k * .9, z * 1.1, seed + 3) - .5))
        return (x + (x - cx) / r * d, y + (y - cy) / r * d, z)
    R, C = [], []
    for j, (a, b, off, c, soft) in enumerate(L):
        o = off + (.25 if soft else 0.)
        R += [[at(k, a - .02, o + .05, j) for k in range(n)], [at(k, a - (a - b) * .5 + .10 * (noise(k * .7, j * 3.3, seed) - .5), o, j) for k in range(n)], [at(k, b + .02, o + .06, j) for k in range(n)]]
        C += [c, shade(c, .90), shade(c, .62)]
    v = [p for r in R for p in r]
    f, col = [], []
    for i in range(len(R) - 1):
        for k in range(n):
            q = (k + 1) % n
            e = [i * n + k, (i + 1) * n + k, (i + 1) * n + q, i * n + q]
            f.append(e[::-1] if inward else e)
            col.append(shade(C[i], 1 + .22 * (_h(k // 2, i // 3, seed) - .5)))
    s.add(v, f, col, closed=False)
    return L


def boulder(s, x, y, z, r, col, seed=0, k=.7): s.lump((x, y, z + r * k * .35), r, col, k=k, noise=.42, seed=seed, n=9, m=6, rough=.10)


def spire(s, x, y, z, h, r, seed=0, cols=STRATA, n=11):
    """a hoodoo: a tower of layers, waisted, a harder cap on top"""
    g = random.Random(seed)
    m = max(5, int(h / 1.1))
    R, C = [], []
    ox = oy = 0.
    for i in range(m + 1):
        t = i / m
        q = r * (1.35 - .95 * t ** .7) * g.uniform(.82, 1.14)
        if i >= m - 1: q = r * .62 * g.uniform(.9, 1.15) * (1 if i == m - 1 else .7)
        ox += g.uniform(-.07, .07) * r
        oy += g.uniform(-.07, .07) * r
        for e in ((0, 1.), (.55, .93)) if i < m else ((0, 1.),):
            R.append([(x + ox + q * e[1] * (1 + .18 * math.sin(k * 2.1 + seed) + g.uniform(-.08, .08)) * math.cos(2 * math.pi * k / n), y + oy + q * e[1] * (1 + .18 * math.sin(k * 2.1 + seed)) * math.sin(2 * math.pi * k / n), z - .5 + (h + .5) * min(1., t + e[0] / m)) for k in range(n)])
            C += [shade(cols[(i + seed) % len(cols)], g.uniform(.9, 1.1))] * n
    s.loft(R, C[:-n] + [C[-1]] * 2)


def sage(s, x, y, z, r=.4, col=(.44, .47, .36, 1.), seed=0, n=10):
    """a low grey-green bush: twigs out of one foot, a ragged tuft of small leaves at each end, a darker heart"""
    g = random.Random(seed)
    s.lump((x, y, z + r * .36), r * .42, shade(col, .55), k=.8, noise=.4, seed=seed, n=6, m=3, rough=.25)
    for i in range(n):
        a = i * 2.4 + g.uniform(-.4, .4)
        e = (.35, .85, 1.3)[i % 3] + g.uniform(-.15, .15)
        L = r * g.uniform(.72, 1.0)
        p = (x + math.cos(a) * math.cos(e) * L, y + math.sin(a) * math.cos(e) * L, z + math.sin(e) * L * .95 + .03)
        s.tube([(x + math.cos(a) * r * .08, y + math.sin(a) * r * .08, z), p], [r * .03 + .004, .006], shade(col, .6), 3)
        s.lump(p, r * g.uniform(.24, .34), shade(col, g.uniform(.78, 1.25)), k=.85, noise=.35, seed=seed * 7 + i, n=5, m=3, rough=.30)


def dry_grass(s, x, y, z, h=.4, col=(.70, .56, .32, 1.), n=12, seed=0, spread=.5):
    g = random.Random(seed)
    for i in range(n):
        a = i * 2.4 + g.uniform(-.5, .5)
        L = h * g.uniform(.6, 1.15)
        o = spread * L * g.uniform(.3, 1.)
        x0, y0 = x + .05 * math.cos(a), y + .05 * math.sin(a)
        s.tube([(x0, y0, z - .03), (x0 + math.cos(a) * o * .35, y0 + math.sin(a) * o * .35, z + L * .6), (x0 + math.cos(a) * o, y0 + math.sin(a) * o, z + L * .95)], [.012, .009, .003], shade(col, g.uniform(.8, 1.2)), 3)


def joshua(s, x, y, z, h=4., seed=0, bark=(.36, .28, .20, 1.), leaf=(.36, .42, .27, 1.)):
    """a Joshua tree: a shaggy trunk that forks and forks again, a burst of blades at every end, the dead ones hanging under it"""
    g = random.Random(seed)

    def head(p, d, k=1.):
        s.lump(p, .13 * k, shade(leaf, .6), k=1.2, noise=.2, seed=seed, n=7, m=5)
        for i in range(19):
            a = i * 2.4
            e = 1.35 - 2.3 * (i / 19)
            q = (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))
            q = tuple(q[j] + d[j] * .35 for j in range(3))
            L = .34 * k * g.uniform(.85, 1.15) * (1. if e > -.3 else .8)
            c = shade(leaf, g.uniform(.85, 1.25)) if e > -.35 else shade(bark, 1.25)
            s.tube([p, tuple(p[j] + q[j] * L * .5 for j in range(3)), tuple(p[j] + q[j] * L - (0, 0, .05 * L)[j] for j in range(3))], [.022 * k, .020 * k, .004], c, 3)

    def limb(p, d, L, r, n):
        b = [d[0] + g.uniform(-.25, .25), d[1] + g.uniform(-.25, .25), d[2] + .15]
        k = math.sqrt(sum(c * c for c in b))
        b = [c / k for c in b]
        m = tuple(p[j] + d[j] * L * .5 for j in range(3))
        e = tuple(m[j] + b[j] * L * .5 for j in range(3))
        s.tube([p, m, e], [r, r * .93, r * .86], shade(bark, g.uniform(.88, 1.1)), 8)
        for i in range(int(L / .16)):                                    # the shag of last year's leaves
            t = (i + .5) / int(L / .16)
            c = tuple(p[j] + (m[j] - p[j]) * 2 * t if t < .5 else m[j] + (e[j] - m[j]) * (2 * t - 1) for j in range(3))
            a = i * 2.1
            s.tube([(c[0] + math.cos(a) * r * .8, c[1] + math.sin(a) * r * .8, c[2]), (c[0] + math.cos(a) * r * 1.45, c[1] + math.sin(a) * r * 1.45, c[2] - .15)], [.022, .006], shade(bark, 1.2), 3)
        if n == 0: head(e, b, g.uniform(.85, 1.15)); return
        a = g.uniform(0, 6.28)
        for i in range(2 if g.random() < .7 else 3):
            w = a + i * (3.1 if n < 3 else 2.2) + g.uniform(-.4, .4)
            t = g.uniform(.5, .85)
            q = [math.cos(w) * t + b[0] * .3, math.sin(w) * t + b[1] * .3, 1 - .4 * t]
            k = math.sqrt(sum(c * c for c in q))
            limb(e, [c / k for c in q], L * g.uniform(.55, .85), r * .80, n - 1)
    s.lathe([(h * .07, -.2), (h * .055, .05), (h * .042, .3)], bark, 9, c=(x, y, z))
    limb((x, y, z), [g.uniform(-.1, .1), g.uniform(-.1, .1), 1.], h * .42, h * .040, 3 if h > 3 else 2)


def prickly(s, x, y, z, k=1., seed=0, col=(.40, .47, .30, 1.)):
    """prickly pear: flat pads growing out of one another's edges"""
    g = random.Random(seed)

    def pad(p, yaw, tilt, r, n):
        with s.at(p, yaw=yaw, roll=tilt):
            s.loft([[(r * .78 * e * math.cos(6.2832 * i / 14), y, r * 1.05 + r * 1.05 * e * math.sin(6.2832 * i / 14)) for i in range(14)] for y, e in ((-.018 * k, .80), (-.012 * k, .97), (.012 * k, .97), (.018 * k, .80))], shade(col, g.uniform(.85, 1.15)))
        if n:
            for i in range(g.choice((1, 2, 2, 3))):
                a = math.radians(yaw)
                t = g.uniform(-.8, .8)
                T = math.radians(tilt)
                u, w = r * .70 * math.sin(t), r * 1.05 + r * 1.0 * math.cos(t)
                q = (p[0] + u * math.cos(a) + math.sin(T) * w * math.sin(a), p[1] + u * math.sin(a) - math.sin(T) * w * math.cos(a), p[2] + w * math.cos(T))
                pad(q, yaw + g.uniform(-50, 50), tilt + g.uniform(-25, 25), r * g.uniform(.72, .95), n - 1)
    for i in range(3): a = 2.1 * i + g.uniform(-.5, .5); pad((x + .10 * k * math.cos(a), y + .10 * k * math.sin(a), z - .03), g.uniform(0, 180), g.uniform(-22, 22), .16 * k, 2)


# ── the great tree ──
def bend(P, n=8):
    """a smooth line through points"""
    o = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(n):
            t = k / n
            o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(len(b))))
    return o + [tuple(P[-1])]


def root(s, pts, r0, r1, col, seed=0, n=8, fine=4):
    """a root along a path of points: it bends, swells and thins, and never runs quite straight"""
    g = random.Random(seed)
    P = bend(pts, fine)
    m = len(P)
    ph = [g.uniform(0, 6.28) for _ in range(4)]
    R = [(r0 + (r1 - r0) * (i / (m - 1)) ** .75) * (1 + .16 * math.sin(i * .9 + ph[0]) + .10 * math.sin(i * 2.3 + ph[1])) for i in range(m)]
    P = [tuple(p[j] + (.42 * R[i] * math.sin(i * .75 + ph[j]) + .25 * R[i] * math.sin(i * 1.9 + ph[j + 1]) if 0 < i < m - 1 else 0) for j in range(3)) for i, p in enumerate(P)]
    s.tube(P, R, col, n)


def great_tree(bark_shape, leaf_shape, x, y, z, h=22., spread=22., r=2.3, seed=1, bark=(.34, .24, .17, 1.), leaf=((.24, .34, .15, 1.), (.32, .42, .18, 1.), (.40, .48, .20, 1.), (.20, .29, .14, 1.)), gold=.25):
    """an ancient spreading tree: a trunk of many stems grown together, limbs thick as trees that go out level before they turn up, a wide
    crown of separate clouds of leaves with sky between them"""
    s, L = bark_shape, leaf_shape
    g = random.Random(seed)
    n = 40
    ph = g.uniform(0, 6.28)
    fork = h * .24
    rings = []
    for zz, q, amp in ((-1.2, 2.15, .30), (.0, 1.85, .30), (.5, 1.48, .26), (1.2, 1.22, .21), (2.2, 1.05, .17), (fork * .6, .98, .15), (fork * .85, 1.02, .16), (fork, 1.12, .20), (fork + .8, .95, .24), (fork + 1.4, .45, .2)):
        rings.append([(x + r * q * (1 + amp * math.cos(9 * a + ph + zz * .12) + amp * .5 * math.cos(5 * a - ph + zz * .2)) * math.cos(a), y + r * q * (1 + amp * math.cos(9 * a + ph + zz * .12) + amp * .5 * math.cos(5 * a - ph + zz * .2)) * math.sin(a), z + zz) for a in [2 * math.pi * k / n for k in range(n)]])
    s.loft(rings, bark)
    for i in range(16):                                                 # the stems it grew together from, ropes on its sides
        a = i * 2 * math.pi / 16 + g.uniform(-.1, .1)
        q = [(x + r * c * math.cos(a + d), y + r * c * math.sin(a + d), z + zz) for zz, c, d in ((-.4, 2.0, 0), (.6, 1.42, .03), (1.8, 1.10, .08), (fork * .6, .98, .13), (fork + .2, 1.02, .20))]
        s.tube(q, [r * .24, r * .20, r * .15, r * .13, r * .10], shade(bark, g.uniform(.82, 1.2)), 7)
    tips = []

    def roof(q): return z + fork + (h * .97 - fork) * (.30 + .62 * math.sqrt(max(0., 1 - (math.hypot(q[0] - x, q[1] - y) / spread / 1.12) ** 2)))

    def limb(p, d, length, rad, lev):
        k = 4
        P, R = [p], [rad]
        for i in range(k):
            lift = (.02, .08, .20)[min(lev, 2)] if lev else (-.06 if i < 1 else .06)
            d = [d[0] + g.uniform(-.24, .24), d[1] + g.uniform(-.24, .24), d[2] + lift + g.uniform(-.10, .10)]
            e = math.sqrt(sum(c * c for c in d))
            d = [c / e for c in d]
            p = tuple(p[j] + d[j] * length / k for j in range(3))
            if p[2] > roof(p): p = (p[0], p[1], roof(p)); d[2] = min(d[2], -.05)
            P.append(p)
            R.append(rad * (1 - .52 * (i + 1) / k))
            if (lev == 0 and i >= 1) or (lev == 1 and i in (1, 3)):
                for w in (-1, 1) if lev == 0 else (g.choice((-1, 1)),):
                    t = w * g.uniform(.5, 1.0)
                    c = [d[0] * math.cos(t) - d[1] * math.sin(t), d[0] * math.sin(t) + d[1] * math.cos(t), d[2] + g.uniform(.05, .35)]
                    limb(p, c, length * g.uniform(.42, .62), R[-1] * .66, lev + 1)
        s.tube(P, R, shade(bark, g.uniform(.86, 1.12)), (12, 8, 6)[min(lev, 2)])
        tips.append((P[-1], d, lev))
        if lev == 1: tips.append((P[-2], d, lev))
    m = 9
    for i in range(m):
        a = 2 * math.pi * i / m + g.uniform(-.2, .2)
        e = g.uniform(.05, .34) if i % 3 else g.uniform(.75, 1.1)
        limb((x + r * .55 * math.cos(a), y + r * .55 * math.sin(a), z + fork + .2), [math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)], spread * (g.uniform(.70, .92) if i % 3 else g.uniform(.36, .44)), r * g.uniform(.34, .46), 0)
    # the crown closes over them: clouds of leaves on a wide low dome, each held by a branch to the nearest limb
    top, k = h * .97, 0
    for i in range(95):
        a, q = i * 2.39996, math.sqrt((i + .5) / 95) * spread * 1.02
        p = (x + q * math.cos(a) * g.uniform(.94, 1.06), y + q * math.sin(a) * g.uniform(.94, 1.06), z + fork + (top - fork) * (.34 + .60 * math.sqrt(max(0., 1 - (q / spread / 1.06) ** 2))) + g.uniform(-.9, .9))
        if min(math.dist(p, t[0]) for t in tips) < spread * .15: continue
        e = min((t[0] for t in tips if t[2] < 9 and t[0][2] < p[2] + .5), key=lambda t: math.dist(p, t), default=None)
        if e and math.dist(e, p) < spread * .8: s.tube([e, tuple((e[j] + p[j]) / 2 + (0, 0, -.4)[j] for j in range(3)), p], [r * .07, r * .055, r * .03], shade(bark, .95), 6)
        tips.append((p, (0, 0, 1), 9))
    for i, (p, d, lev) in enumerate(tips):
        q = spread * g.uniform(.085, .135) * (1.1 if lev < 2 else 1.)
        c = g.choice(leaf)
        if g.random() < gold: c = (.58, .50, .20, 1.)
        leafy(L, (p[0], p[1], p[2] + q * .2), q, c, seed=seed * 100 + i, k=.62, n=7, sprigs=7)
    return tips
