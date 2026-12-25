# _props/deep_den.py
# ════════════════════════════════════════════════════════════════
# LIVED-IN ROOMS OF THE MAJOR ARCANA PROLOGUE (draft 1, 2026-12-25)
#
# What deep_in.py has no pattern for: upholstery with cushions, throws and rumpled
# blankets, low tables and what stands on them late at night, a laptop, a desktop
# computer, a cast radiator, and a city of real buildings beyond the glass.
#
# Everything draws into a deep_works Shape at the current frame (s.at(...)); a piece of
# furniture stands on z = 0 about the origin with its FRONT toward -y. Metres.
# ════════════════════════════════════════════════════════════════
import math
import random

from .deep_works import Shape, shade   # noqa: F401
from .deep_wreck import on_wall, holed, arch, trim, raised   # noqa: F401

WOOD, WOOD_DK, IRON, BRASS = (.46, .30, .18, 1.), (.27, .18, .12, 1.), (.13, .13, .14, 1.), (.66, .50, .24, 1.)
PAPER, BLACK, GLASS, AMBER = (.88, .85, .76, 1.), (.09, .09, .10, 1.), (.80, .84, .84, .35), (.70, .38, .12, 1.)
SPINE = ((.44, .16, .13, 1.), (.17, .25, .36, 1.), (.72, .62, .42, 1.), (.20, .32, .24, 1.), (.66, .44, .18, 1.), (.30, .20, .30, 1.), (.78, .75, .66, 1.), (.15, .15, .17, 1.), (.50, .33, .22, 1.), (.32, .42, .46, 1.))


# ── soft things ──
def _rr(w, d, r, n=5):
    """a rounded rectangle, 4 (n + 1) points"""
    r = min(r, w / 2 - .002, d / 2 - .002)
    return [(sx * (w / 2 - r) + r * math.cos(a0 + math.pi / 2 * i / n), sy * (d / 2 - r) + r * math.sin(a0 + math.pi / 2 * i / n))
            for sx, sy, a0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, math.pi * 1.5)) for i in range(n + 1)]


def cushion(s, c, size, col, seed=0, r=.09, crown=.035, welt=True, yaw=0., pitch=0., roll=0., dent=0.):
    """a stuffed cushion: rounded sides, a crowned top and belly, its corners pulled in, a piped seam round its middle. dent: sat in"""
    g = random.Random(seed)
    w, d, h = size
    ph = [g.uniform(0, 6.28) for _ in range(4)]

    def ring(k, z, m):
        out = []
        for x, y in _rr(w, d, r):
            q = k * (1 - .030 * (abs(2 * x / w) ** 6 * abs(2 * y / d) ** 6))
            b = math.exp(-((2.4 * x / w) ** 2 + (2.4 * y / d) ** 2)) if m > 0 else 0.
            out.append((x * q, y * q, z + .006 * m * math.sin(x * 19 / max(w, .3) + ph[0]) * math.sin(y * 17 / max(d, .3) + ph[1]) - dent * b * (m > 0)))
        return out
    H = h / 2
    prof = [(.02, -H - crown * .5), (.45, -H - crown * .42), (.78, -H - crown * .15), (.93, -H + .10 * h), (.985, -H * .55), (1., 0), (.985, H * .55), (.93, H - .10 * h), (.80, H + crown * .30), (.55, H + crown * .82), (.30, H + crown), (.02, H + crown)]
    with s.at(c, yaw, pitch, roll):
        s.loft([ring(k, z, 1 if z > 0 else 0) for k, z in prof], col)
        if welt: s.tube([(x * 1.003, y * 1.003, 0) for x, y in _rr(w, d, r)], .0075, shade(col, .82), 5, loop=True)


def drape(s, u0, u1, path, col, seed=0, th=.014, folds=3, deep=.016, paint=None, fringe=0., skew=.05):
    """cloth thrown over something: path is its section [(y, z), …] from hem to hem, u0..u1 its width"""
    g = random.Random(seed)
    ph = g.uniform(0, 6.28)
    L = [0.]
    for a, b in zip(path, path[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    N = len(path)
    nrm = []
    for i in range(N):
        a, b = path[max(i - 1, 0)], path[min(i + 1, N - 1)]
        k = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.
        nrm.append((-(b[1] - a[1]) / k, (b[0] - a[0]) / k))
    up = sum(n[1] for n in nrm)
    if up < 0: nrm = [(-a, -b) for a, b in nrm]

    def at(t):
        q = t * L[-1]
        i = max(0, min(N - 2, next((j for j in range(N - 1) if L[j + 1] >= q), N - 2)))
        f = (q - L[i]) / max(1e-6, L[i + 1] - L[i])
        return [path[i][k] + (path[i + 1][k] - path[i][k]) * f for k in (0, 1)] + [nrm[i][k] + (nrm[i + 1][k] - nrm[i][k]) * f for k in (0, 1)]

    def fn(a, b):
        y, z, ny, nz = at(b)
        w = th + deep * (1 + math.sin(a * folds * 6.2832 + ph + 1.2 * b))
        return (u0 + (u1 - u0) * a + skew * (b - .5) + .012 * math.sin(b * 9 + ph), y + ny * w, z + nz * w)
    m = max(12, folds * 7)
    n = max(8, int(L[-1] / .05))
    s.cloth(lambda a, b: fn(a, 1 - b), m, n, th, col, paint=(lambda a, b: paint(a, 1 - b)) if paint else None)
    if fringe:
        for b, e in ((0., -1), (1., 1)):
            for i in range(int(abs(u1 - u0) / .024)):
                a = (i + .5) / int(abs(u1 - u0) / .024)
                p, q = fn(a, b), fn(a, b + (-.03 if b > .5 else .03))
                d = (p[1] - q[1], p[2] - q[2])
                k = math.hypot(*d) or 1.
                f = fringe * g.uniform(.8, 1.1)
                s.rod(p, (p[0] + g.uniform(-.006, .006), p[1] + d[0] / k * f * .5, p[2] + (d[1] / k * f if abs(d[1] / k) > .3 else -.006)), .0055, shade(col, 1.12), 4)


def rumple(s, w, d, h, col, seed=0, th=.02, paint=None, lie=lambda x, y: 0., round_=.5):
    """a blanket or a sheet left in a heap w by d, h high: ridges that run across one another and die at its edge, lying on lie(x, y)"""
    g = random.Random(seed)
    W = [(g.uniform(2.2, 6.), g.uniform(0, 3.14), g.uniform(0, 6.28), g.uniform(.5, 1.)) for _ in range(6)]

    def fn(a, b):
        x, y = (a - .5), (b - .5)
        e = max(0., 1 - (abs(2 * x) ** 3 + abs(2 * y) ** 3) ** (1 / 3.) ** 2)
        e = e ** round_
        z = sum(k * (1 - abs(math.sin((x * math.cos(t) + y * math.sin(t)) * f * 3 + p))) for f, t, p, k in W) / 3.0
        edge = 1 + .06 * math.sin(math.atan2(y, x) * 5 + W[0][2]) + .04 * math.sin(math.atan2(y, x) * 9 + W[1][2])
        X, Y = x * w * edge, y * d * edge
        return (X, Y, lie(X, Y) + th + .004 + e * h * (.30 + .70 * z))
    m, n = max(16, int(w / .035)), max(14, int(d / .035))
    s.cloth(fn, min(m, 44), min(n, 40), th, col, paint=paint)


def plaid(a, b, base, dark, light, nu=7, nv=9):
    """paint for a tartan throw: (a, b) in 0..1"""
    i, j = (a * nu) % 1, (b * nv) % 1
    if i < .16 and j < .16: return shade(dark, .7)
    if i < .16 or j < .16: return dark
    if .5 < i < .58 or .5 < j < .58: return light
    return base


# ── upholstery ──
def _leg(s, x, y, h, col, r=.026):
    s.lathe([(r * .62, 0), (r * .75, .01), (r * .72, .02), (r, h * .7), (r * 1.15, h - .01), (r * 1.15, h)], col, 10, c=(x, y, 0))


def sofa(s, w=2.2, d=.95, seats=2, col=(.36, .35, .24, 1.), arm=.20, h=.84, seat=.44, wood=WOOD_DK, seed=0, back=True, sat=(.02, .035, .015)):
    """a deep sofa: frame on turned feet, loose seat and back cushions, rolled arms with a pleated front"""
    c2 = shade(col, .82)
    in_w = w - 2 * arm
    for x in (-w / 2 + .09, w / 2 - .09):
        for y in (-d / 2 + .10, d / 2 - .09): _leg(s, x, y, .13, wood)
    s.box((0, .02, .215), (w - .05, d - .08, .19), c2, ch=.022)
    s.box((0, -d / 2 + .055, .225), (in_w + .02, .03, .17), col, ch=.012)
    s.panel([(-w / 2 + .03, .28), (w / 2 - .03, .28), (w / 2 - .06, h - .06), (w / 2 - .14, h - .015), (0, h + .012), (-w / 2 + .14, h - .015), (-w / 2 + .06, h - .06)], lambda a, b: (a, d / 2 - .20 + .10 * (b - .28), b), -.13, col, step=.25, out=(0, -1, 0))
    for k in (-1, 1):
        x = k * (w / 2 - arm / 2)
        rings = []
        for y, q in ((-d / 2 + .015, .90), (-d / 2 + .035, 1.), (0, 1.0), (d / 2 - .10, 1.0), (d / 2 - .05, .95)):
            R = arm * .56 * q
            zc = .60
            ring = [(x + k * .012 * 0 + (arm * .40 * q) * e, y, z) for e, z in ((-1, .16), (-1, .30))]
            ring += [(x + k * .02 + R * math.cos(a), y, zc + R * .82 * math.sin(a)) for a in [math.pi * (1.12 - 1.24 * i / 12) for i in range(13)]]
            ring += [(x + (arm * .40 * q) * 1, y, z) for z in (.30, .16)]
            rings.append(ring)
        s.loft(rings, col)
        y = -d / 2 + .012
        s.lathe([(0, -.010), (.022, -.008), (arm * .40, -.004), (arm * .43, .006), (arm * .43, .02)], c2, 18, 'y', (x + k * .02, y, .60))
        for i in range(7): a = math.pi * i / 6; s.rod((x + k * .02 + .02 * math.cos(a), y - .006, .60 + .02 * math.sin(a)), (x + k * .02 + arm * .40 * math.cos(a), y - .002, .60 + arm * .36 * math.sin(a)), .004, shade(col, .7), 4)
        s.box((x, -d / 2 + .02, .40), (arm * .62, .02, .30), c2, ch=.008)
    cw = in_w / seats
    for i in range(seats):
        x = -in_w / 2 + cw * (i + .5)
        cushion(s, (x, -.085, seat - .055), (cw - .008, d - .27, .15), shade(col, 1.06), seed + i, r=.06, crown=.03, dent=sat[i % len(sat)])
        if back: cushion(s, (x + .01 * (-1) ** i, d / 2 - .285, seat + .235), (cw - .02, .40, .15), shade(col, 1.02), seed + 10 + i, r=.07, crown=.035, roll=-76 + 3 * (i % 2), yaw=(-1) ** i * 1.2)


def club(s, col=(.44, .18, .11, 1.), w=.92, d=.90, seed=0, wood=WOOD_DK, worn=1.18):
    """a cracked leather club chair: a barrel back that runs down into fat arms, a loose seat, brass nails along the front"""
    seat = .43
    for x in (-w / 2 + .10, w / 2 - .10):
        for y in (-d / 2 + .11, d / 2 - .12): _leg(s, x, y, .11, wood, .028)
    s.box((0, -.01, .20), (w - .10, d - .10, .19), shade(col, .8), ch=.03)
    n = 26
    A = [math.pi * (-.02 + 1.04 * i / n) for i in range(n + 1)]                                   # from the right arm's front round the back to the left's
    rings = []
    for i, a in enumerate(A):
        t = abs(2 * i / n - 1)
        px, py = (w / 2 - .115) * math.copysign(abs(math.cos(a)) ** .55, math.cos(a)), (d / 2 - .13) * abs(math.sin(a)) ** .62 * (1 if math.sin(a) >= 0 else -1) if math.sin(a) > .02 else 0.
        top = .60 + .24 * max(0., 1 - t / .62) ** .7 if t < .62 else .60
        rings.append((px, py, top, a))
    front = (-d / 2 + .06)
    P = [(w / 2 - .115, front, .585), (w / 2 - .115, front + .02, .60), (w / 2 - .115, -.18, .60)] + [r[:3] for r in rings] + [(-w / 2 + .115, -.18, .60), (-w / 2 + .115, front + .02, .60), (-w / 2 + .115, front, .585)]
    R = []
    for i, (x, y, z) in enumerate(P):
        a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        k = math.hypot(dx, dy) or 1.
        nx, ny = dy / k, -dx / k                                                                  # outward
        q = .92 if i in (0, len(P) - 1) else 1.
        th = .105 * q
        ring = [(x + nx * u, y + ny * u, v) for u, v in ((-th * .82, .20), (-th * .86, z - .12))]
        ring += [(x + nx * th * 1.02 * math.cos(e), y + ny * th * 1.02 * math.cos(e), z + .085 * q * math.sin(e) - .02) for e in [math.pi * (1 - j / 8) for j in range(9)]]
        ring += [(x + nx * u, y + ny * u, v) for u, v in ((th * .95, z - .12), (th * .88, .20))]
        R.append(ring)
    s.loft(R, col)
    cushion(s, (0, -.10, seat - .04), (w - .33, d - .27, .16), shade(col, worn), seed, r=.07, crown=.035, dent=.03)
    cushion(s, (0, d / 2 - .245, .66), (w - .36, .36, .12), shade(col, (1 + worn) / 2), seed + 3, r=.08, crown=.04, roll=-79)
    for i in range(3):
        for j in range(2): s.lathe([(0, -.012), (.014, -.008), (.016, 0)], shade(col, .6), 8, 'y', ((i - 1) * .15 + (j % 2) * .0, d / 2 - .335 - .02 * j, .60 + .13 * j))
    for i in range(17): s.lathe([(0, -.007), (.006, -.005), (.008, 0)], BRASS, 6, 'y', (-(w - .16) / 2 + (w - .16) * i / 16, front - .012 + .02, .125))
    s.box((0, front + .015, .205), (w - .26, .03, .15), shade(col, .9), ch=.01)


def easy(s, col=(.24, .22, .20, 1.), wood=WOOD, w=.74, d=.80, seed=0, back=True):
    """a low open-armed easy chair of the fifties: raked legs, paddle arms, a slatted back, two loose cushions"""
    for k in (-1, 1):
        x = k * (w / 2 - .03)
        s.tube([(x, -d / 2 + .06, 0), (x, -d / 2 + .10, .30), (x, -d / 2 + .115, .52)], [.015, .022, .017], wood, 10)
        s.tube([(x, d / 2 - .02, 0), (x, d / 2 - .13, .30), (x, d / 2 - .12, .50)], [.015, .022, .017], wood, 10)
        s.loft([[(x + e * q, y, z + f * .012) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, q, z in ((-d / 2 + .02, .018, .535), (-d / 2 + .06, .036, .540), (-d / 2 + .16, .038, .545), (0, .024, .54), (d / 2 - .10, .020, .52), (d / 2 - .06, .016, .515))], shade(wood, 1.1))
        s.bar((x - k * .03, -d / 2 + .10, .30), (x - k * .03, d / 2 - .10, .235), .024, .055, wood)
        s.tube([(k * (w / 2 - .085), d / 2 - .24, .22), (k * (w / 2 - .085), d / 2 - .09, .52), (k * (w / 2 - .095), d / 2 + .025, .84)], [.018, .021, .015], wood, 10)
    for y, z in ((-d / 2 + .11, .29), (d / 2 - .14, .235)): s.bar((-w / 2 + .03, y, z), (w / 2 - .03, y, z), .03, .055, wood)
    for i in range(6): t = i / 5; s.bar((-w / 2 + .08, d / 2 - .20 + .215 * t, .30 + .51 * t), (w / 2 - .08, d / 2 - .20 + .215 * t, .30 + .51 * t), .018, .036, shade(wood, 1.05), up=(0, -.38, .92))
    for i in range(5): y = -d / 2 + .16 + .105 * i; s.bar((-w / 2 + .06, y, .283 - .012 * i), (w / 2 - .06, y, .283 - .012 * i), .05, .014, shade(wood, .9))
    cushion(s, (0, -.05, .355), (w - .14, d - .24, .11), col, seed, r=.05, crown=.025, roll=5, dent=.02)
    if back: cushion(s, (0, d / 2 - .145, .635), (w - .16, .52, .10), shade(col, 1.06), seed + 1, r=.05, crown=.028, roll=-69)


# ── tables and what stands on them ──
def low_table(s, w=1.4, d=.85, h=.43, col=WOOD, shelf=True, boards=5, leg=.065):
    """a heavy low table: a top of boards with bread-board ends, square legs, an apron, a shelf of slats"""
    for i in range(boards): b = d / boards; s.box((0, -d / 2 + b * (i + .5), h - .02), (w - .19, b - .003, .04), shade(col, (1.0, 1.10, .93, 1.05, .97)[i % 5]), ch=.004)
    for k in (-1, 1): s.box((k * (w / 2 - .048), 0, h - .02), (.095, d + .006, .042), shade(col, .95), ch=.006)
    for i in (-1, 1):
        for j in (-1, 1): s.box((i * (w / 2 - .085), j * (d / 2 - .075), (h - .04) / 2), (leg, leg, h - .04), shade(col, .85), ch=.006)
        s.box((0, i * (d / 2 - .075), h - .085), (w - .20, .024, .09), shade(col, .8), ch=.004)
        s.box((i * (w / 2 - .085), 0, h - .085), (.024, d - .18, .09), shade(col, .8), ch=.004)
    if shelf:
        for i in (-1, 1): s.box((i * (w / 2 - .085), 0, .13), (.03, d - .18, .035), shade(col, .8), ch=.004)
        for i in range(7): s.box((0, -d / 2 + .13 + (d - .26) * i / 6, .155), (w - .13, .06, .016), shade(col, .92), ch=.003)


def tumbler(s, x, y, z, fill=.4, drink=AMBER, r=.041, h=.092, tip=0.):
    """a heavy glass with something in it"""
    with s.at((x, y, z), roll=tip):
        s.lathe([(0, 0), (r * .86, 0), (r * .90, .004), (r, h), (r - .004, h), (r * .82, .014), (0, .014)], GLASS, 16)
        if fill: s.lathe([(0, .0145), (r * .80, .0145), (r * (.80 + .12 * fill), .014 + h * .8 * fill), (0, .014 + h * .8 * fill)], drink, 16)


def bottle(s, x, y, z, h=.30, r=.046, col=(.26, .15, .06, 1.), label=PAPER, square=False, fill=None):
    """a liquor bottle: shoulders, a neck, a capsule, a label laid on"""
    with s.at((x, y, z)):
        if square:
            s.loft([[(a * k, b * k, q) for a, b in _rr(r * 1.9, r * 1.9, .014, 3)] for k, q in ((.94, 0), (1, .006), (1, h * .60), (.90, h * .66), (.36, h * .72), (.30, h * .76))], col)
            s.lathe([(r * .30, h * .75), (r * .30, h * .90), (r * .37, h * .90), (r * .37, h), (0, h)], shade(col, .7), 12)
            for k in (0, 90, 180, 270):
                with s.at((0, 0, 0), yaw=k): s.box((0, -r * .955, h * .33), (r * 1.55, .003, h * .34), label if k in (0, 180) else shade(label, .8), ch=0)
        else:
            s.lathe([(0, .006), (r * .55, .004), (r * .92, 0), (r, .01), (r, h * .58), (r * .92, h * .65), (r * .45, h * .74), (r * .32, h * .79), (r * .30, h * .92), (r * .37, h * .925), (r * .37, h * .95), (r * .33, h), (0, h)], [col] * 8 + [shade(col, .6)] * 5, 18)
            s.lathe([(r * .99, h * .16), (r + .0022, h * .165), (r + .0022, h * .49), (r * .99, h * .495)], label, 18)


def ashtray(s, x, y, z, r=.075, col=(.42, .40, .38, 1.), butts=7, seed=0, smoke=True):
    g = random.Random(seed)
    with s.at((x, y, z)):
        s.lathe([(0, 0), (r * .9, 0), (r, .012), (r * 1.02, .034), (r * .90, .036), (r * .82, .012), (0, .010)], col, 20)
        s.lump((0, 0, .012), r * .60, (.34, .33, .32, 1.), k=.22, noise=.3, seed=seed, n=10, m=5)
        for i in range(butts): a, q = i * 2.2 + g.uniform(-.3, .3), g.uniform(.1, .5) * r; p = (q * math.cos(a), q * math.sin(a), .020 + .004 * (i % 3)); b = a + g.uniform(-1, 1); e = (p[0] + .030 * math.cos(b), p[1] + .030 * math.sin(b), p[2] + .010); s.rod(p, e, .0042, (.78, .56, .34, 1.) if i % 2 else PAPER, 6)
        if smoke: s.rod((-r * .86, 0, .039), (-r * .86 + .052, .012, .034), .0043, PAPER, 6); s.rod((-r * .86 + .050, .0115, .0342), (-r * .86 + .074, .017, .0318), .0044, (.80, .56, .32, 1.), 6)


def cards(s, x, y, z, n=9, seed=0, spread=.16, w=.064, h=.089):
    """playing cards fallen on a table, one deck squared up beside them"""
    g = random.Random(seed)
    for i in range(n):
        c = PAPER if i % 3 else (.52, .16, .14, 1.)
        s.box((x + g.uniform(-spread, spread), y + g.uniform(-spread * .7, spread * .7), z + .0016 + .0022 * i), (w, h, .002), c, yaw=g.uniform(0, 180), ch=0)
    s.box((x + spread * 1.25, y + .02, z + .010), (w, h, .020), PAPER, yaw=12, ch=.001); s.box((x + spread * 1.25, y + .02, z + .0208), (w, h, .0016), (.52, .16, .14, 1.), yaw=12, ch=0)


def game_boxes(s, w, depth, heights, seed=0, cols=SPINE):
    """flat boxes of board games in a pile, lids over trays, none square on the next; the pile's front at y = 0, going back to y = depth"""
    g = random.Random(seed)
    z = 0.
    for i, h in enumerate(heights):
        a, b, c = w * g.uniform(.80, 1.), depth * g.uniform(.84, .98), cols[(i * 3 + seed) % len(cols)]
        with s.at((g.uniform(-.5, .5) * (w - a), depth / 2 + g.uniform(-.012, .012), z), yaw=g.uniform(-3, 3)):
            s.box((0, 0, h * .30), (a - .012, b - .012, h * .6), shade(c, .72), ch=0); s.box((0, 0, h * .60), (a, b, h * .78), c, ch=.002)
            s.box((-a * .18, -b / 2 - .0005, h * .62), (a * .42, .002, h * .36), shade(PAPER, .9), ch=0); s.box((a * .30, -b / 2 - .0005, h * .62), (h * .42, .002, h * .42), shade(c, 1.5), ch=0)
        z += h * .995
    return z


def open_book(s, x, y, z, w=.15, h=.22, yaw=0., col=(.44, .16, .13, 1.)):
    with s.at((x, y, z), yaw):
        s.box((0, 0, .003), (2 * w + .012, h + .01, .006), col, ch=0)
        for k in (-1, 1): s.loft([[(k * a, e * h / 2, q) for e, q in ((-1, .006), (1, .006), (1, b), (-1, b))] for a, b in ((.001, .010), (w * .10, .024), (w * .35, .026), (w * .8, .019), (w, .013))], shade(PAPER, 1.0 if k > 0 else .95))
        for k in (-1, 1): s.box((k * w * .55, -.01, .0245), (w * .62, h * .62, .001), shade(PAPER, .82), pitch=k * 3.0, ch=0)


def mug(s, x, y, z, col=(.80, .76, .68, 1.), r=.041, h=.095, yaw=0., drink=(.10, .06, .04, 1.), spoon=False):
    with s.at((x, y, z), yaw):
        s.lathe([(0, 0), (r * .86, 0), (r * .94, .006), (r, .02), (r, h), (r - .005, h + .001), (r - .006, h - .02), (r - .006, .012), (0, .012)], col, 20)
        if drink: s.lathe([(0, h - .024), (r - .0062, h - .024), (r - .0062, h - .018), (0, h - .018)], drink, 20)
        s.tube([(r - .003, 0, h * .80), (r + .022, 0, h * .82), (r + .031, 0, h * .55), (r + .020, 0, h * .27), (r - .003, 0, h * .22)], .0062, col, 8)
        if spoon: s.rod((-.01, .01, h - .04), (-.035, .02, h + .05), .003, (.7, .7, .7, 1.), 6)


def laptop(s, w=.33, d=.23, tilt=108., col=(.30, .31, .33, 1.), page=None, seed=0):
    """an open laptop on z = 0, its keys toward -y. page(p): draws on the screen in its own frame, u -.5...5 across, v 0..1 up, through p(u0, u1, v0, v1, colour, proud)"""
    s.box((0, 0, .008), (w, d, .013), col, ch=.0045)
    for x in (-w * .42, w * .42):
        for y in (-d * .4, d * .4): s.lathe([(.006, 0), (.006, .003)], BLACK, 8, c=(x, y, -.0005))
    s.box((0, d * .16, .0150), (w * .86, d * .50, .0012), shade(col, .55), ch=0)
    for j in range(5):
        n = (13, 13, 12, 11, 8)[j]
        y = d * .355 - j * d * .097
        xs = []
        if j < 4:
            k = w * .82 / n; xs = [(-w * .41 + k * (i + .5), k * .84) for i in range(n)]
        else: xs = [(-w * .375, .024), (-w * .29, .024), (-w * .205, .024), (0, w * .30), (w * .205, .024), (w * .29, .024), (w * .375, .024)]
        for x, k in xs: s.box((x, y, .0170), (k, d * .080, .0034), shade(col, .36), ch=.0008)
    s.box((0, -d * .28, .0148), (w * .34, d * .30, .0012), shade(col, 1.12), ch=0)
    s.rod((-w * .40, d / 2 - .004, .013), (w * .40, d / 2 - .004, .013), .0062, shade(col, .7), 8)
    with s.at((0, d / 2 - .004, .015), roll=90 - tilt):                                        # stands up from the hinge: x across, z up, the glass toward -y
        H = d * .98
        s.box((0, .0035, H / 2), (w, .007, H), col, ch=.0025); s.box((0, -.0008, H / 2), (w - .008, .0026, H - .008), BLACK, ch=0)
        W, V = w - .026, H - .032
        def p(u0, u1, v0, v1, c, proud=.0012): s.box((W * (u0 + u1) / 2, -.0021 - proud / 2, .012 + V * (v0 + v1) / 2), (W * (u1 - u0), proud, V * (v1 - v0)), c, ch=0)
        p(-.5, .5, 0, 1, (.20, .23, .28, 1.), .0006)
        if page: page(p)


def tower_pc(s, col=(.72, .69, .60, 1.), h=.42):
    s.box((0, 0, h / 2 + .012), (.19, .42, h), col, ch=.008); s.box((0, -.212, h / 2 + .012), (.178, .012, h - .02), shade(col, 1.08), ch=.005)
    for i in range(3): s.box((0, -.219, h - .045 - .048 * i), (.15, .006, .040), shade(col, .94), ch=.002); s.box((.05, -.2225, h - .055 - .048 * i), (.02, .004, .007), shade(col, .6), ch=0)
    s.lathe([(0, -.008), (.013, -.007), (.015, 0)], shade(col, .7), 12, 'y', (0, -.218, h * .42))
    for i in range(6): s.box((0, -.219, .05 + .014 * i), (.12, .004, .006), shade(col, .6), ch=0)
    for x in (-.07, .07):
        for y in (-.16, .16): s.lathe([(.014, 0), (.014, .014)], BLACK, 8, c=(x, y, 0))


def crt(s, col=(.72, .69, .60, 1.), w=.40, screen=(.20, .26, .32, 1.)):
    """a glass monitor on its swivel foot"""
    s.lathe([(.13, 0), (.13, .012), (.06, .025), (.05, .045)], shade(col, .9), 18)
    h = w * .86
    with s.at((0, 0, .04), roll=-4):
        s.loft([[(x * a, y0, .02 + h * .5 + z * b) for x, z in _rr(1., 1., .06, 3)] for y0, a, b in ((-.20, w * .98, h * .98), (-.185, w, h), (-.03, w, h), (.02, w * .86, h * .86), (.17, w * .52, h * .55), (.19, w * .50, h * .52))], col)
        s.box((0, -.200, .02 + h * .54), (w * .82, .010, h * .74), shade(col, .55), ch=.003)
        s.loft([[(x * w * .76 * k, -.206 - q, .02 + h * .54 + z * h * .67 * k) for x, z in _rr(1., 1., .10, 4)] for k, q in ((1, 0), (.96, .004), (.6, .009), (.05, .011))], screen)
        for i in range(4): s.lathe([(0, -.006), (.006, -.005), (.007, 0)], shade(col, .7), 8, 'y', (w * .15 + .025 * i, -.199, .02 + h * .07))


def keyboard(s, w=.44, d=.16, col=(.74, .71, .62, 1.)):
    s.prism([(-d / 2, 0), (d / 2, 0), (d / 2, .030), (-d / 2, .014)], w, col, 'x')
    with s.at((0, 0, .023), roll=5.7):
        for j in range(5):
            for i in range(15):
                if j == 0 and 3 < i < 10: continue
                s.box((-w * .465 + w * .062 * (i + .5), -d * .36 + d * .18 * j, .003), (w * .054, d * .15, .009), shade(col, 1.12 if 0 < i < 13 else .88), ch=.0016)
        s.box((-w * .465 + w * .062 * 7, -d * .36, .003), (w * .062 * 6 - .003, d * .15, .009), shade(col, 1.12), ch=.0016)


def lamp(s, x, y, z, h=.62, body=(.52, .38, .22, 1.), paper=(.90, .78, .52, 1.), r=.19, kind='urn', lit=True):
    """a table lamp: a turned or glazed body on a foot, harp and finial, a pleated shade open at both ends with its bulb inside"""
    b = h * .55
    with s.at((x, y, z)):
        P = {'urn': [(.075, 0), (.078, .012), (.05, .022), (.034, .05), (.075, b * .30), (.088, b * .48), (.070, b * .68), (.028, b * .84), (.024, b * .90), (.034, b * .92), (.016, b)],
             'stick': [(.085, 0), (.088, .012), (.05, .025), (.022, .05), (.030, .09), (.018, .12), (.024, b * .5), (.018, b * .55), (.026, b * .82), (.014, b * .88), (.02, b)],
             'jug': [(.055, 0), (.095, b * .10), (.115, b * .34), (.105, b * .60), (.05, b * .82), (.034, b * .90), (.036, b * .95), (.018, b)]}[kind]
        s.lathe([(0, 0)] + P + [(0, b)], body, 24)
        s.rod((0, 0, b), (0, 0, h * .99), .006, BRASS, 6)
        s.lump((0, 0, h * .74), .030, (.98, .94, .80, 1.) if lit else (.80, .80, .78, 1.), k=1.25, noise=0, n=10, m=7)
        n = 40
        T, B = r * .62, r
        def ring(q, zz, k): return [(q * (1 + .022 * (1 if i % 2 else -1)) * k * math.cos(2 * math.pi * i / n), q * (1 + .022 * (1 if i % 2 else -1)) * k * math.sin(2 * math.pi * i / n), zz) for i in range(n)]
        zb, zt = h * .56, h * .97
        O = [ring(B, zb, 1), ring(T, zt, 1), ring(T, zt, .965), ring(B, zb, .975)]
        v = [p for q in O for p in q]
        s.add(v, [[a * n + i, a * n + (i + 1) % n, ((a + 1) % 4) * n + (i + 1) % n, ((a + 1) % 4) * n + i] for a in range(4) for i in range(n)], paper)
        for q, zz in ((B, zb), (T, zt)): s.tube([(q * 1.004 * math.cos(6.2832 * i / 28), q * 1.004 * math.sin(6.2832 * i / 28), zz) for i in range(28)], .0055, shade(paper, .7), 5, loop=True)
        for k in range(3): a = 2.094 * k; s.rod((0, 0, h * .965), (T * math.cos(a), T * math.sin(a), h * .965), .003, BRASS, 5)
        s.lathe([(0, h * .96), (.010, h * .97), (.012, h * .99), (.006, h * 1.01), (.009, h * 1.03), (0, h * 1.045)], BRASS, 10)


def radiator(s, n=12, h=.66, col=(.62, .58, .50, 1.), pitch=.052, d=.15):
    """a column radiator, its back toward +y at y = d / 2 + .04: n sections, feet, a valve and the pipe that feeds it"""
    L = n * pitch
    for i in range(n):
        x = -L / 2 + pitch * (i + .5)
        for y in (-d / 3, 0, d / 3): s.tube([(x, y, .10), (x, y, h - .05)], .0135, col, 7)
        for z, q in ((h - .035, 1.), (.095, .95)):
            s.loft([[(x + e * .019, y, z + f * .024 * q) for e, f in ((-1, -.7), (1, -.7), (1, .6), (.3, 1), (-.3, 1), (-1, .6))] for y in (-d / 2, -d / 2 + .012, d / 2 - .012, d / 2)], shade(col, 1.06))
        if i in (0, n - 1):
            for y in (-d / 3, d / 3): s.lathe([(.020, 0), (.018, .012), (.012, .04), (.014, .09)], col, 8, c=(x, y, 0))
    for z in (.10, h - .035): s.rod((-L / 2 - .008, 0, z), (L / 2 + .008, 0, z), .017, shade(col, .9), 8)
    s.rod((L / 2 + .008, 0, .10), (L / 2 + .075, 0, .10), .012, col, 8); s.rod((L / 2 + .075, 0, 0), (L / 2 + .075, 0, .15), .013, shade(col, .85), 8); s.lathe([(.026, .15), (.030, .16), (.030, .18), (.014, .19), (0, .19)], BLACK, 12, c=(L / 2 + .075, 0, 0))


def cable(s, pts, r=.0045, col=BLACK): s.tube(pts, r, col, 5)


# ── the room itself ──
def shell(name, x0, x1, y0, y1, H, wall, holes=None, t=.2, trimc=WOOD_DK, ceil=(.60, .52, .40, 1.), sides='NSEW', skirt=.16, rail=2.45, crown=True, z=0., ext=None, field=None):
    """four walls t thick with holes cut in them, their skirting, picture rail and cornice in `<name>_Trim`, a ceiling with a coved edge.
    holes = {'N': [(x or y of its middle in the world, width, z0, z1)]}; one that starts at the floor breaks the skirting. No floor"""
    s, m = Shape(name + "_Walls"), Shape(name + "_Trim")
    holes = holes or {}
    for side in sides:
        at = {'N': y1, 'S': y0, 'W': x0, 'E': x1}[side]
        lo, hi = (x0, x1) if side in 'NS' else (y0, y1)
        f = (lambda q: q) if side in 'NW' else (lambda q: -q)
        a, b = sorted((f(lo), f(hi)))
        H_ = [(f(c), w, p, q) for c, w, p, q in holes.get(side, ())]
        with on_wall(s, side, at, z): holed(s, a - t, b + t, -.05, H, t, wall, [arch(c, w, p, q, 0) for c, w, p, q in H_])
        with on_wall(m, side, at, z):
            gaps = sorted((c - w / 2 - .085, c + w / 2 + .085) for c, w, p, q in H_ if p < .1)
            u = a
            for g0, g1 in gaps + [(b, b)]:
                if g0 - u > .02:
                    c, L = (u + g0) / 2, g0 - u
                    m.box((c, -.011, skirt / 2), (L, .022, skirt), trimc, ch=.003); m.box((c, -.016, skirt + .006), (L, .032, .026), shade(trimc, 1.1), ch=.009); m.box((c, -.020, .012), (L, .040, .024), shade(trimc, .9), ch=.008)
                u = max(u, g1)
            if rail:
                cut = sorted((c - w / 2 - .10, c + w / 2 + .10) for c, w, p, q in H_ if q + .14 > rail > p)
                u = a
                for g0, g1 in cut + [(b, b)]:
                    if g0 - u > .02: m.box(((u + g0) / 2, -.013, rail), (g0 - u, .026, .045), trimc, ch=.010)
                    u = max(u, g1)
            if crown:
                for d, za, zb in ((.032, .13, .10), (.060, .10, .065), (.095, .065, 0)): m.box(((a + b) / 2, -d / 2, H - (za + zb) / 2), (b - a, d, za - zb), shade(ceil, .92 if d < .05 else 1.), ch=.008)
    s.emit(); m.emit()
    c = Shape(name + "_Ceiling")
    with c.at((0, 0, z)): c.box(((x0 + x1) / 2, (y0 + y1) / 2, H + .08), (x1 - x0 + 2 * t, y1 - y0 + 2 * t, .16), ceil, ch=0)
    c.emit()


def rose(s, x, y, H, col, r=.24):
    s.lathe([(0, H - .035), (r * .30, H - .035), (r * .42, H - .018), (r * .60, H - .028), (r * .78, H - .012), (r, H - .022), (r, H)], col, 28, c=(x, y, 0))
    for i in range(12): a = math.pi * i / 6; s.lump((x + r * .6 * math.cos(a), y + r * .6 * math.sin(a), H - .026), .020, shade(col, 1.05), k=.6, noise=.1, seed=i, n=7, m=4)


# ── the city beyond the glass ──
def block(s, x, y, w, d, z0, h, col, seed=0, floor=3.2, bay=2.1, lit=.18, glow=(.86, .62, .28, 1.), near=True, faces='-y', roof=True, fire=False):
    """a building with its front toward -y at y: string courses, a cornice, windows in their frames with sills, some lit; on its roof
    a parapet, a stair head, vents, now and then a water tank on legs. near=False: windows only as flat panes"""
    g = random.Random(seed)
    s.box((x, y + d / 2, z0 + h / 2), (w, d, h), col, ch=0)
    dark = (.07, .08, .11, 1.)

    def front(L):
        n, m = max(1, int(L / bay)), int((h - 1.2) / floor)
        W, V = L / n, floor
        for j in range(m):
            zz = z0 + 1.4 + V * j
            for i in range(n):
                u = -L / 2 + W * (i + .5)
                c = glow if g.random() < lit else dark
                ww, wh = min(1.15, W * .52), min(1.75, V * .56)
                if near:
                    s.box((u, -.03, zz + wh / 2), (ww + .16, .14, wh + .16), shade(col, .72), ch=0); s.box((u, -.075, zz + wh / 2), (ww, .10, wh), c, ch=0)
                    s.box((u, -.12, zz + wh * .52), (ww, .05, .06), shade(col, .55), ch=0); s.box((u, -.12, zz + wh / 2), (.05, .05, wh), shade(col, .55), ch=0)
                    s.box((u, -.12, zz - .08), (ww + .34, .28, .12), shade(col, 1.25), ch=0); s.box((u, -.08, zz + wh + .15), (ww + .30, .18, .20), shade(col, 1.18), ch=0)
                    if c is glow and g.random() < .5: s.box((u, -.13, zz + wh * .82), (ww - .06, .02, wh * .34), shade(glow, .75), ch=0)
                else: s.box((u, -.02, zz + wh / 2), (ww, .10, wh), c, ch=0)
            if near and j % 3 == 2: s.box((0, -.08, zz - .55), (L + .1, .18, .16), shade(col, 1.16), ch=0)
        if near:
            s.box((0, -.22, z0 + h - .35), (L + .4, .50, .30), shade(col, 1.2), ch=0); s.box((0, -.12, z0 + h - .75), (L + .2, .28, .40), shade(col, .85), ch=0)
            for i in range(int(L / .9)): s.box((-L / 2 + .45 + .9 * i, -.24, z0 + h - .68), (.22, .34, .36), shade(col, 1.12), ch=0)
    with s.at((x, y, 0)): front(w)
    if '-x' in faces:
        with s.at((x - w / 2, y + d / 2, 0), yaw=-90): front(d)
    if '+x' in faces:
        with s.at((x + w / 2, y + d / 2, 0), yaw=90): front(d)
    if fire:
        u = x + w * .22
        for j in range(1, int((h - 1.2) / floor)):
            zz = z0 + 1.0 + floor * j
            s.box((u, y - .75, zz), (3.6, 1.1, .06), IRON, ch=0)
            for a, b in (((u - 1.8, y - 1.28, zz + .95), (u + 1.8, y - 1.28, zz + .95)), ((u - 1.8, y - 1.28, zz + .5), (u + 1.8, y - 1.28, zz + .5)), ((u - 1.8, y - .1, zz + .95), (u - 1.8, y - 1.28, zz + .95)), ((u + 1.8, y - .1, zz + .95), (u + 1.8, y - 1.28, zz + .95))): s.rod(a, b, .03, IRON, 4)
            for i in range(9): s.rod((u - 1.8 + .45 * i, y - 1.28, zz), (u - 1.8 + .45 * i, y - 1.28, zz + .95), .022, IRON, 4)
            k = 1 if j % 2 else -1
            for q in (-.28, .28): s.bar((u - k * 1.2, y - .75 + q, zz), (u + k * 1.0, y - .75 + q, zz + floor), .05, .12, IRON)
            for i in range(10): t = (i + .5) / 10; s.box((u - k * 1.2 + k * 2.2 * t, y - .75, zz + floor * t), (.22, .56, .035), IRON, ch=0)
    if roof:
        T = z0 + h
        for a, b, c, e in ((x, y + .15, w, .3), (x, y + d - .15, w, .3), (x - w / 2 + .15, y + d / 2, .3, d), (x + w / 2 - .15, y + d / 2, .3, d)): s.box((a, b, T + .4), (c, e, .8), shade(col, .92), ch=0)
        q = g.random()
        s.box((x + w * g.uniform(-.25, .25), y + d * .5, T + 1.3), (min(3., w * .4), min(3., d * .4), 2.6), shade(col, .8), ch=0)
        for i in range(3): a, b = x + w * g.uniform(-.4, .4), y + d * g.uniform(.15, .8); s.rod((a, b, T), (a, b, T + g.uniform(.8, 1.7)), .13, shade(col, .6), 7)
        if q < .55:
            a, b = x + w * g.uniform(-.25, .25), y + d * .35
            for i in range(4): e, f = (1, 1, -1, -1)[i], (1, -1, -1, 1)[i]; s.bar((a + e * 1.1, b + f * 1.1, T), (a + e * .85, b + f * .85, T + 3.), .16, .16, (.16, .13, .11, 1.))
            s.box((a, b, T + 3.05), (2.7, 2.7, .14), (.16, .13, .11, 1.), ch=0)
            s.lathe([(0, T + 3.1), (1.25, T + 3.1), (1.22, T + 6.0), (1.38, T + 6.05), (0, T + 7.2)], (.24, .18, .14, 1.), 14, c=(a, b, 0))
            for zz in (3.6, 4.4, 5.3): s.tube([(a + 1.27 * math.cos(6.2832 * i / 14), b + 1.27 * math.sin(6.2832 * i / 14), T + zz) for i in range(14)], .035, IRON, 4, loop=True)


def city(name, x0, x1, y, street=-12., seed=0, col=((.24, .19, .18, 1.), (.20, .19, .22, 1.), (.28, .22, .19, 1.), (.18, .17, .19, 1.)), lit=.18, near=(10., 22.), rows=3, glow=(.86, .62, .28, 1.), wide=16.):
    """a street of real blocks with its fronts toward -y at y (as seen from a room before it), and taller ones behind it, less and less detailed"""
    g = random.Random(seed)
    s = Shape(name)
    s.box(((x0 + x1) / 2, y + 40, street - .1), (x1 - x0 + 260, 200, .2), (.10, .10, .12, 1.), ch=0)
    x = x0
    i = 0
    while x < x1:
        w = g.uniform(.62, 1.) * wide
        block(s, x + w / 2, y + g.uniform(0, 1.2), w - .05, 14., street, g.uniform(*near), g.choice(col), seed * 50 + i, lit=lit, glow=glow, fire=i % 3 == 1)
        x += w
        i += 1
    s.emit()
    for r in range(1, rows):
        s = Shape(f"{name}_Behind_{r}")
        k = 1.3 + r * .55
        x = x0 * k
        while x < x1 * k:
            w = g.uniform(.7, 1.4) * wide
            c = g.choice(col)
            c = tuple(c[j] * (1 - .16 * r) + (.17, .18, .26)[j] * .16 * r * 1.4 for j in range(3)) + (1.,)
            block(s, x + w / 2, y + 26 * r + g.uniform(-4, 4), w - .8, 13., street, near[1] * g.uniform(.8, 1.25 + .55 * r), c, seed * 90 + r * 31 + i, floor=3.4, bay=2.8, lit=lit * .9, glow=shade(glow, .85), near=False, roof=r == 1)
            x += w + g.uniform(0, 5) * r
            i += 1
        s.emit()


# ── a kitchen along a wall ──
def kitchen(s, L, front=(.52, .45, .34, 1.), top=(.30, .27, .24, 1.), parts=('door', 'sink', 'stove', 'drawer'), uppers=True, seed=0, tile=(.66, .62, .52, 1.), hood=False, h=.90, up=(1.45, 2.15)):
    """base cabinets L long with their back at y = 0 and their front toward -y; one part to each stretch: door, drawer, sink, stove, fridge"""
    g = random.Random(seed)
    n = len(parts)
    W = {'stove': .62, 'fridge': .70}
    rest = (L - sum(W.get(p, 0) for p in parts)) / max(1, sum(p not in W for p in parts))
    u = -L / 2
    D = .60

    def face(a, b, z0, z1, y, pull):
        c, m = (a + b) / 2, (z0 + z1) / 2
        s.box((c, y - .011, m), (b - a - .008, .022, z1 - z0 - .008), front, ch=.004)
        if z1 - z0 > .25: raised(s, a + .06, b - .06, z0 + .06, z1 - .06, front, y - .020, .010)
        x, z = (b - .045, z1 - .10) if pull == 'v' else (c, m)
        if pull == 'V': x, z = a + .045, z0 + .10
        if pull == 'v' or pull == 'V': s.tube([(x, y - .02, z - .05), (x, y - .045, z - .045), (x, y - .045, z + .045), (x, y - .02, z + .05)], .006, BRASS, 6)
        else: s.tube([(x - .05, y - .02, z), (x - .045, y - .045, z), (x + .045, y - .045, z), (x + .05, y - .02, z)], .006, BRASS, 6)
    tops = []
    for k, p in enumerate(parts):
        w = W.get(p, rest)
        a, b = u, u + w
        c = (a + b) / 2
        if p == 'stove':
            e = (.80, .78, .72, 1.)
            s.box((c, -D / 2 - .01, h / 2 + .01), (w - .012, D + .02, h - .02), e, ch=.008); s.box((c, -.03, h + .09), (w - .012, .06, .20), e, ch=.008)
            s.box((c, -D - .030, .42), (w - .06, .024, .46), shade(e, .96), ch=.006); s.box((c, -D - .043, .44), (w * .62, .004, .24), (.10, .10, .11, 1.), ch=0); s.tube([(c - w * .36, -D - .04, .60), (c - w * .36, -D - .075, .61), (c + w * .36, -D - .075, .61), (c + w * .36, -D - .04, .60)], .009, (.7, .7, .7, 1.), 8)
            s.box((c, -D - .028, .09), (w - .06, .02, .13), shade(e, .94), ch=.005)
            for i in range(5): s.lathe([(0, -.03), (.014, -.028), (.018, -.012), (.022, 0)], BLACK, 12, 'y', (c + (i - 2) * w * .16, -D - .02, .76))
            for i in (-1, 1):
                for j in (-1, 1):
                    x, y = c + i * w * .24, -D * .52 + j * .13
                    s.lathe([(0, .002), (.045, .002), (.045, .014), (.028, .018), (0, .018)], BLACK, 14, c=(x, y, h))
                    for q in range(4): t = math.pi * q / 2 + .785; s.bar((x + .025 * math.cos(t), y + .025 * math.sin(t), h + .026), (x + .115 * math.cos(t), y + .115 * math.sin(t), h + .026), .010, .010, IRON)
                    s.tube([(x + .09 * math.cos(6.2832 * q / 12), y + .09 * math.sin(6.2832 * q / 12), h + .022) for q in range(12)], .006, IRON, 5, loop=True)
            tops.append((c - w * .24, -D * .52 + .13, h + .032, 'burner'))
        elif p == 'fridge':
            e = (.82, .80, .74, 1.)
            s.box((c, -.33, .86), (w - .02, .60, 1.66), e, ch=.02)
            for z0, z1 in ((.10, 1.12), (1.14, 1.68)): s.box((c, -.655, (z0 + z1) / 2), (w - .03, .055, z1 - z0), shade(e, 1.03), ch=.018); s.tube([(a + .07, -.68, z0 + .30 * (z1 - z0) + .1), (a + .07, -.72, z0 + .32 * (z1 - z0) + .1), (a + .07, -.72, z1 - .10), (a + .07, -.68, z1 - .08)], .010, (.7, .7, .7, 1.), 8)
            s.box((c, -.60, .055), (w - .06, .04, .07), BLACK, ch=0)
            for i in range(5): s.box((c + g.uniform(-.2, .2), -.6845, .5 + i * .11), (g.uniform(.05, .12), .003, g.uniform(.05, .10)), g.choice(SPINE + (PAPER,) * 6), roll=0, yaw=0, pitch=g.uniform(-8, 8), ch=0)
        else:
            q = .24 if p == 'sink' else .02
            s.box((c, -D / 2 + .01, (h - q + .08) / 2), (w, D - .02, h - q - .08), shade(front, .82), ch=0); s.box((c, -D / 2 + .04, .05), (w, D - .08, .10), shade(front, .4), ch=0)
            m = max(1, int(round(w / .46)))
            for i in range(m):
                q0, q1 = a + w * i / m, a + w * (i + 1) / m
                if p == 'drawer':
                    for z0, z1 in ((.12, .36), (.36, .62), (.62, h - .05)): face(q0, q1, z0, z1, -D, 'h')
                else: face(q0, q1, .12, h - .23, -D, 'v'); face(q0, q1, h - .22, h - .05, -D, 'h')
            if p == 'sink':
                x0, x1, y0, y1 = c - .27, c + .27, -D + .09, -.12
                for q in ((a, x0, -D - .025, 0), (x1, b, -D - .025, 0), (x0, x1, -D - .025, y0), (x0, x1, y1, 0)): s.box(((q[0] + q[1]) / 2, (q[2] + q[3]) / 2, h - .02), (q[1] - q[0], q[3] - q[2], .04), top, ch=0)
                e = (.80, .80, .78, 1.)
                R = [[(c + x * k, (y0 + y1) / 2 + y * k, z) for x, y in _rr(x1 - x0 + .02, y1 - y0 + .02, .06, 4)] for k, z in ((1.03, h + .006), (.97, h + .006), (.95, h - .16), (.5, h - .175), (.05, h - .178), (.05, h - .19), (.97, h - .185), (1.0, h - .02))]
                s.loft(R + [R[0]], e, caps=False)
                s.lathe([(.022, h), (.024, h + .012), (.016, h + .03), (.013, h + .05)], (.7, .7, .7, 1.), 12, c=(c, y1 + .05, 0)); s.tube([(c, y1 + .05, h + .04), (c, y1 + .05, h + .24), (c, y1 + .01, h + .29), (c, y1 - .07, h + .28), (c, y1 - .10, h + .22)], .0105, (.74, .74, .72, 1.), 8)
                for i in (-1, 1): s.rod((c + i * .09, y1 + .05, h), (c + i * .09, y1 + .05, h + .05), .012, (.7, .7, .7, 1.), 8); s.box((c + i * .09, y1 + .04, h + .056), (.014, .07, .012), (.74, .74, .72, 1.), ch=.003)
            else: s.box((c, -D / 2 - .012, h - .02), (w, D + .025, .04), top, ch=.004)
            tops.append((c, -D * .55, h, p))
        u = b
    m = int(L / .105)
    if tile:
        z0, z1 = h + .005, up[0] if uppers else h + .48
        rows = int((z1 - z0) / .105)
        a = -L / 2
        for i in range(m):
            for j in range(rows): s.box((a + L * (i + .5) / m, -.006, z0 + (z1 - z0) * (j + .5) / rows), (L / m - .005, .012, (z1 - z0) / rows - .005), shade(tile, g.uniform(.90, 1.08)), ch=.002)
    if uppers:
        u = -L / 2
        for p in parts:
            w = W.get(p, rest)
            z0 = {'stove': up[0] + .28, 'fridge': 1.78}.get(p, up[0])
            if z0 < up[1] - .2:
                s.box((u + w / 2, -.165, (z0 + up[1]) / 2), (w, .33, up[1] - z0), shade(front, .85), ch=0)
                m = max(1, int(round(w / .44)))
                for i in range(m): face(u + w * i / m, u + w * (i + 1) / m, z0 + .01, up[1] - .01, -.33, 'V')
            if p == 'stove': s.prism([(-.48, z0 - .10), (0, z0 - .10), (0, z0), (-.33, z0), (-.48, z0 - .05)], w - .02, (.76, .74, .68, 1.), 'x', (u + w / 2, 0, 0))
            u += w
        s.box((0, -.18, up[1] + .03), (L + .02, .38, .06), shade(front, 1.1), ch=.015)
    return tops


def pan(s, x, y, z, r=.11, h=.07, col=(.60, .60, .60, 1.), yaw=0., lid=False, long=True):
    with s.at((x, y, z), yaw):
        s.lathe([(0, 0), (r * .92, 0), (r, .008), (r, h), (r + .006, h + .003), (r - .003, h + .003), (r - .006, .010), (0, .008)], col, 22)
        if long: s.bar((r - .004, 0, h * .75), (r + .17, 0, h * .95), .018, .010, BLACK)
        else:
            for k in (-1, 1): s.tube([(k * (r - .002), -.035, h * .8), (k * (r + .03), -.03, h * .85), (k * (r + .03), .03, h * .85), (k * (r - .002), .035, h * .8)], .006, col, 6)
        if lid: s.lathe([(0, h + .02), (r * .6, h + .016), (r + .004, h + .003), (r + .004, h + .008), (r * .6, h + .021), (.012, h + .026), (.018, h + .045), (0, h + .048)], shade(col, 1.1), 22)


def kettle(s, x, y, z, col=(.66, .64, .60, 1.), yaw=0.):
    with s.at((x, y, z), yaw):
        s.lathe([(0, 0), (.095, 0), (.105, .02), (.095, .09), (.06, .135), (.035, .145), (.034, .150), (.012, .155), (.016, .172), (0, .176)], col, 22)
        s.tube([(.085, 0, .06), (.125, 0, .085), (.15, 0, .125)], [.020, .014, .010], col, 8); s.tube([(-.06, 0, .13), (-.075, 0, .19), (0, 0, .235), (.06, 0, .20), (.055, 0, .135)], .008, BLACK, 7)


def carpet(s, w, d, cols, seed=0, fringe=.07, medallion=True, t=.018, bands=((.0, 0), (.10, 1), (.135, 2), (.30, 1), (.33, 0)), step=.17):
    """a woven rug on z = 0, t thick, its pattern in flat relief: borders one inside the other, a running motif in the wide one, a field of
    small figures, a medallion. cols: ground, line, border, and two or three for the figures"""
    g = random.Random(seed)
    F = cols[3:] or cols
    s.box((0, 0, t / 2), (w, d, t), cols[bands[0][1]], ch=.004)
    for i, (k, c) in enumerate(bands[1:]): s.box((0, 0, t + .0009 * (i + 1) / 2 + .0002), (w - 2 * k, d - 2 * k, .0009 * (i + 1) + .0004), cols[c], ch=0)
    top = t + .0009 * (len(bands) - 1) + .0004
    k0, k1 = bands[2][0], bands[3][0]
    zb = t + .0018 + .0004
    m = (k0 + k1) / 2
    q = (k1 - k0) * .36

    def fig(x, y, z, r, c, kind):
        if kind == 0: s.prism([(-r, 0), (0, -r), (r, 0), (0, r)], .0012, c, 'z', (x, y, z + .0006))
        elif kind == 1: s.prism([(r * (1 if i % 2 else .5) * math.cos(math.pi * i / 6), r * (1 if i % 2 else .5) * math.sin(math.pi * i / 6)) for i in range(12)], .0012, c, 'z', (x, y, z + .0006))
        else: s.prism([(-r, -r * .3), (-r * .3, -r * .3), (-r * .3, -r), (r * .3, -r), (r * .3, -r * .3), (r, -r * .3), (r, r * .3), (r * .3, r * .3), (r * .3, r), (-r * .3, r), (-r * .3, r * .3), (-r, r * .3)], .0012, c, 'z', (x, y, z + .0006))
    for L, a in ((w - 2 * m, 0), (d - 2 * m, 1)):
        n = max(3, int(L / (q * 2.6)))
        for i in range(n):
            u = -L / 2 + L * i / n
            for e in (-1, 1):
                x, y = (u * e, e * (d / 2 - m)) if a == 0 else (e * (w / 2 - m), -u * e)
                fig(x, y, zb, q, F[i % len(F)], i % 2)
    fw, fd = w - 2 * bands[-1][0] - .16, d - 2 * bands[-1][0] - .16
    nx, ny = max(2, int(fw / step)), max(2, int(fd / step))
    R = min(fw, fd) * .36
    for i in range(nx):
        for j in range(ny):
            x, y = -fw / 2 + fw * (i + .5) / nx, -fd / 2 + fd * (j + .5) / ny
            if medallion and abs(x) / (R * 1.35) + abs(y) / R < 1.12: continue
            fig(x, y, top, step * (.20 if (i + j) % 2 else .30), F[(i + 2 * j) % len(F)], (i + j) % 3)
    if medallion:
        for i, (k, c) in enumerate(((1., cols[1]), (.94, cols[2]), (.66, cols[1]), (.60, F[0]), (.30, F[-1]))): s.prism([(R * 1.35 * k, 0), (R * .55 * k, R * .55 * k), (0, R * k), (-R * .55 * k, R * .55 * k), (-R * 1.35 * k, 0), (-R * .55 * k, -R * .55 * k), (0, -R * k), (R * .55 * k, -R * .55 * k)], .001 + .001 * i, c, 'z', (0, 0, top + (.001 + .001 * i) / 2))
    if fringe:
        n = int(d / .022)
        for e in (-1, 1):
            for i in range(n):
                y = -d / 2 + d * (i + .5) / n
                s.rod((e * w / 2, y, t * .5), (e * (w / 2 + fringe * g.uniform(.8, 1.1)), y + g.uniform(-.012, .012), .005), .0045, shade(cols[1], g.uniform(.85, 1.1)), 4)


def folding_chair(s, col=(.34, .33, .30, 1.), seat=(.40, .36, .28, 1.)):
    """a tin folding chair, open, facing -y"""
    for k in (-1, 1):
        x = k * .205
        s.tube([(x, -.24, .008), (x, -.02, .40), (x, .19, .78), (x, .20, .82)], .0105, col, 7); s.tube([(x * .92, .26, .008), (x * .92, .02, .38), (x * .92, -.14, .445)], .0105, col, 7)
    s.rod((-.205, -.19, .10), (.205, -.19, .10), .008, col, 7); s.rod((-.19, .20, .10), (.19, .20, .10), .008, col, 7)
    s.cloth(lambda a, b: (-.19 + .38 * a, -.20 + .37 * b, .455 - .010 * math.sin(math.pi * a) * math.sin(math.pi * b)), 6, 6, .016, seat)
    s.cloth(lambda a, b: (-.205 + .41 * a, .135 + .055 * b + .018 * math.sin(math.pi * a), .66 + .16 * b), 8, 4, .012, seat)


def round_table(s, r=.48, h=.73, col=WOOD, foot='pedestal'):
    s.lathe([(0, h - .035), (r - .02, h - .035), (r, h - .025), (r, h - .008), (r - .01, h), (0, h)], col, 40)
    s.lathe([(r * .86, h - .10), (r * .88, h - .10), (r * .88, h - .034), (r * .86, h - .034)], shade(col, .85), 36, loop=True)
    if foot == 'pedestal':
        s.lathe([(.045, .10), (.075, .16), (.050, .22), (.034, .30), (.050, .42), (.060, .50), (.036, .58), (.10, h - .05), (.10, h - .035)], shade(col, .85), 20)
        for i in range(4):
            with s.at((0, 0, 0), yaw=90 * i + 45): s.prism([(.03, .22), (.10, .20), (.24, .10), (.33, .0), (.38, 0), (.38, .03), (.33, .07), (.22, .17), (.10, .28), (.03, .30)], .036, shade(col, .85), 'y')
    else:
        for i in range(4): a = math.pi / 2 * i + .785; s.rod((r * .66 * math.cos(a), r * .66 * math.sin(a), h - .04), (r * .86 * math.cos(a), r * .86 * math.sin(a), 0), .020, shade(col, .85), 8, r2=.013)


def board_game(s, w=.46, seed=0, cols=((.52, .44, .30, 1.), (.30, .36, .28, 1.), (.50, .22, .16, 1.), (.24, .28, .38, 1.))):
    """a board laid open in the middle of play, z = 0: squares round its edge, pieces, two dice, a few cards face down"""
    g = random.Random(seed)
    s.box((0, 0, .003), (w, w, .006), (.16, .14, .13, 1.), ch=0)
    n = 10
    for i in range(n):
        for a in range(4):
            with s.at((0, 0, 0), yaw=90 * a): s.box((-w / 2 + w * (i + .5) / n, -w / 2 + w * .05, .0066), (w / n - .003, w * .09, .0014), cols[(i * 2 + a) % 4], ch=0)
    s.box((0, 0, .0064), (w * .76, w * .76, .001), (.42, .40, .30, 1.), ch=0); s.box((0, 0, .0072), (w * .20, w * .30, .0012), cols[2], yaw=35, ch=0)
    for i in range(9):
        a = g.randrange(4)
        with s.at((0, 0, 0), yaw=90 * a): s.lathe([(0, .007), (.008, .007), (.008, .010), (.004, .016), (.003, .022), (.006, .026), (.004, .031), (0, .032)], cols[(i + 1) % 4] if i % 3 else PAPER, 9, c=(g.uniform(-.44, .44) * w, -w * .45, 0))
    for i in range(3): s.box((w * .62 + g.uniform(-.02, .02), -w * .2 + .07 * i, .003 + .0004 * i), (.055, .085, .0022), PAPER if i else cols[2], yaw=g.uniform(-30, 30), ch=0)
    s.box((-w * .62, w * .1, .0085), (.016, .016, .016), PAPER, yaw=33, ch=.002); s.box((-w * .66, w * .16, .0085), (.016, .016, .016), PAPER, yaw=71, ch=.002)


def dartboard(s, z=1.73, r=.225):
    """on a wall frame: the room toward -y"""
    s.lathe([(0, -.036), (r * .76, -.036), (r, -.034), (r, 0), (0, 0)], (.13, .12, .11, 1.), 40, 'y', (0, 0, z))
    for i in range(20):
        a0, a1 = 2 * math.pi * (i - .5) / 20, 2 * math.pi * (i + .5) / 20
        for r0, r1, c in ((.08, .44, (.70, .62, .44, 1.) if i % 2 else (.16, .15, .14, 1.)), (.44, .49, (.52, .16, .12, 1.) if i % 2 else (.16, .34, .20, 1.)), (.49, .70, (.70, .62, .44, 1.) if i % 2 else (.16, .15, .14, 1.)), (.70, .755, (.52, .16, .12, 1.) if i % 2 else (.16, .34, .20, 1.))):
            s.prism([(r * k * math.cos(a), r * k * math.sin(a)) for k, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))], .003, c, 'y', (0, -.0375, z))
    s.lathe([(0, -.041), (.012, -.041), (.012, -.036)], (.52, .16, .12, 1.), 12, 'y', (0, 0, z))
    for u, v in ((-.04, .09), (.03, .12), (.07, -.03)): s.rod((u, -.035, z + v), (u + .006, -.12, z + v + .012), .0035, IRON, 6); s.add([(u + .006, -.115, z + v + .012), (u + .006, -.16, z + v + .036), (u + .006, -.165, z + v + .012), (u + .006, -.16, z + v - .010), (u + .010, -.115, z + v + .012), (u + .010, -.16, z + v + .036), (u + .010, -.165, z + v + .012), (u + .010, -.16, z + v - .010)], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], (.52, .16, .12, 1.))


def guitar(s, col=(.56, .34, .14, 1.)):
    """standing on z = 0, its face toward -y, the neck up"""
    P = [(0, .0), (.10, .012), (.17, .06), (.19, .14), (.165, .22), (.12, .28), (.115, .32), (.135, .38), (.135, .43), (.10, .475), (.03, .49)]
    O = P + [(-x, z) for x, z in P[::-1]]
    s.prism(O[:-1], .092, shade(col, .62), 'y'); s.prism([(x * .985, .003 + z * .988) for x, z in O[:-1]], .004, col, 'y', (0, -.047, 0))
    s.lathe([(0, -.0505), (.045, -.0505), (.053, -.0498), (.053, -.048)], (.08, .06, .05, 1.), 20, 'y', (0, 0, .33)); s.box((0, -.052, .15), (.13, .008, .022), (.16, .10, .07, 1.), ch=.002)
    s.box((0, -.054, .67), (.046, .016, .56), (.14, .10, .08, 1.), ch=.003); s.box((0, -.040, .70), (.038, .016, .42), shade(col, .55), ch=.004); s.prism([(-.026, .92), (.026, .92), (.034, 1.07), (-.034, 1.07)], .016, shade(col, .5), 'y', (0, -.045, 0))
    for i in range(3):
        for k in (-1, 1): s.rod((k * .026, -.044, .955 + .038 * i), (k * .048, -.044, .955 + .038 * i), .005, (.7, .7, .7, 1.), 6)
    for i in range(6): s.rod((-.017 + .0068 * i, -.0585, .15), (-.015 + .006 * i, -.0645, .93), .0009, (.75, .72, .62, 1.), 4)


def mosaic(s, w, h, fn, nx=48, nz=30, y=-.001, z0=0.):
    """a picture on an upright face: fn(u, v) -> (r, g, b), u -.5...5 across, v 0..1 up; its lower edge at z0, the face toward -y"""
    for i in range(nx):
        for j in range(nz):
            c = tuple(min(1., max(.01, k)) for k in fn((i + .5) / nx - .5, (j + .5) / nz)) + (1.,); a, b, p, q = w * (i / nx - .5), w * ((i + 1) / nx - .5), z0 + h * j / nz, z0 + h * (j + 1) / nz
            s.add([(a, y, p), (b, y, p), (b, y, q), (a, y, q)], [[0, 1, 2, 3]], c, closed=False)


def crumpled(s, x, y, z, r=.035, seed=0, col=(.70, .66, .56, 1.)): s.lump((x, y, z + r * .8), r, col, k=.9, noise=.20, seed=seed, n=9, m=6, rough=.16)
