# _props/deep_wreck.py
# ════════════════════════════════════════════════════════════════
# OLD ORNATE ROOMS (draft 1, 2026-12-25): the drowned steamship's saloon and its
# round gallery, Volume 5 prologue.
#
# A wall is drawn in its own frame: u to the right as you look at it from the room,
# y OUT of the room (so the room's side is -y), z up. on_wall(s, side, at) gives it.
#
#   on_wall, holed, arch, sash        a wall with arched holes, its sashes and broken panes
#   panelling, raised, cornice        joinery
#   ragged                            a torn curtain
#   arcade, balustrade, fascia, column    cast iron and fretwork between deck posts
#   frame, oval_frame, sitter         portraits: a frame and somebody in it, in low relief
#   sconce, chandelier, louvre_door
# Everything draws into a deep_works Shape; metres; nothing free in the air under 2 cm.
# ════════════════════════════════════════════════════════════════
import math
import random

from .deep_works import Shape, shade   # noqa: F401

GLASS = (.62, .72, .76, .30)


def on_wall(s, side, at, z=0.):
    """the frame of a wall: side N S E W of the room, `at` its room face. u is x on N, -x on S, y on W, -y on E"""
    p, yaw = {'N': ((0, at, z), 0), 'S': ((0, at, z), 180), 'W': ((at, 0, z), 90), 'E': ((at, 0, z), -90)}[side]
    return s.at(p, yaw)


def arch(u, w, z0, spring, rise, n=9):
    """the outline of an arched opening; rise 0: a square one"""
    h = w / 2
    if rise <= 0: return [(u - h, z0), (u + h, z0), (u + h, spring), (u - h, spring)]
    return [(u - h, z0), (u + h, z0)] + [(u + h * math.cos(math.pi * i / n), spring + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]


def holed(s, u0, u1, z0, z1, t, col, holes=(), y=0.):
    """a wall t thick from the room face y outward, with holes cut through it"""
    s.panel([(u0, z0), (u1, z0), (u1, z1), (u0, z1)], lambda a, b: (a, y, b), t, col, holes=[list(h) for h in holes], step=9., out=(0, -1, 0), grid=False)


def trim(s, u, w, z0, spring, rise, col, k=.13, out=.05, foot=True):
    """the moulding round an opening, its keystone and feet"""
    A = arch(u, w, z0, spring, rise)[1:]
    if rise <= 0: A = [(u + w / 2, z0), (u + w / 2, spring), (u - w / 2, spring)]
    A = A + [(u - w / 2, z0)]
    m = (u, spring if rise > 0 else spring - .2)
    B = []
    for a, b in A:
        if b <= spring + 1e-6 and rise > 0: B.append((a + (k if a > u else -k), b))
        elif rise > 0:
            d = math.hypot(a - u, b - spring) or 1; B.append((a + (a - u) / d * k, b + (b - spring) / d * k))
        else: B.append((a + (k if a > u else -k), b + (k if b > z0 else 0)))
    for i in range(len(A) - 1):
        q = [A[i], A[i + 1], B[i + 1], B[i]]
        s.prism(q, out, col, 'y', (0, -out / 2, 0))
    if rise > 0: s.prism([(u - .07, spring + rise - .02), (u + .07, spring + rise - .02), (u + .10, spring + rise + k + .06), (u - .10, spring + rise + k + .06)], out + .05, shade(col, 1.12), 'y', (0, -(out + .05) / 2, 0))
    if foot:
        for q in (-1, 1): s.box((u + q * (w / 2 + k / 2), -out / 2 - .012, z0 + .10), (k + .03, out + .03, .20), shade(col, 1.08))


def sash(s, g, u, w, z0, spring, rise, col, cols=2, rows=4, y=.10, seed=0, whole=.55):
    """an old sash in its hole: stiles, bars, an arched head; panes that are whole, gone, or a few shards"""
    r = random.Random(seed)
    top = spring + rise
    ztop = lambda a: spring + (rise * math.sqrt(max(0., 1 - ((a - u) / (w / 2)) ** 2)) if rise > 0 else 0)
    for q in (-1, 1): s.box((u + q * (w / 2 - .03), y, (z0 + spring) / 2), (.07, .07, spring - z0), col)
    s.box((u, y, z0 + .05), (w, .08, .10), col)
    if rise > 0:
        A = arch(u, w - .06, z0, spring, rise - .03)[2:]
        s.tube([(a, y, b) for a, b in A], .038, col, 5)
    else: s.box((u, y, spring - .035), (w, .07, .07), col)
    L = [u - w / 2 + w * i / cols for i in range(cols + 1)]
    H = [z0 + (spring - z0) * i / rows for i in range(rows + 1)] + ([top] if rise > 0 else [])
    for a in L[1:-1]: s.box((a, y, (z0 + ztop(a)) / 2), (.036, .045, ztop(a) - z0), col)
    for b in H[1:-1]: s.box((u, y, b), (w - .06, .045, .036 if b < spring - .01 else .06), col)
    for i in range(cols):
        for j in range(len(H) - 1):
            a0, a1, b0, b1 = L[i] + .02, L[i + 1] - .02, H[j] + .02, H[j + 1] - .02
            k = r.random()
            if j == len(H) - 2 and rise > 0: b1 = min(ztop(a0 + .03), ztop(a1 - .03)) - .03
            if b1 - b0 < .08: continue
            if k < whole: g.box(((a0 + a1) / 2, y, (b0 + b1) / 2), (a1 - a0, .014, b1 - b0), GLASS, ch=0)
            elif k < whole + .28:
                for (cu, cv), (du, dv) in ((((a0, b0), (1, 1))), ((a1, b0), (-1, 1)), ((a0, b1), (1, -1))):
                    if r.random() < .7: g.prism([(cu, cv), (cu + du * (a1 - a0) * r.uniform(.3, .75), cv), (cu, cv + dv * (b1 - b0) * r.uniform(.3, .8))], .014, GLASS, 'y', (0, y, 0))


def raised(s, u0, u1, z0, z1, col, y=0., deep=.028):
    """a raised panel with its bead"""
    s.box(((u0 + u1) / 2, y - deep / 2, (z0 + z1) / 2), (u1 - u0, deep, z1 - z0), shade(col, .86), ch=.004)
    m = min(.07, .2 * min(u1 - u0, z1 - z0))
    s.box(((u0 + u1) / 2, y - deep * .9, (z0 + z1) / 2), (u1 - u0 - 2 * m, deep * 1.2, z1 - z0 - 2 * m), shade(col, 1.06), ch=.022)


def panelling(s, u0, u1, z0, z1, col, n=None, rail=.10, y=0., cap=True, skirt=True):
    """a run of panels between a skirting and a cap rail"""
    n = n or max(1, int(round((u1 - u0) / .72)))
    s.box(((u0 + u1) / 2, y - .02, (z0 + z1) / 2), (u1 - u0, .04, z1 - z0), col, ch=.004)
    w = (u1 - u0) / n
    b = z0 + (.20 if skirt else .05)
    for i in range(n): raised(s, u0 + w * i + rail / 2, u0 + w * (i + 1) - rail / 2, b + .04, z1 - rail * .8, col, y - .038)
    if skirt: s.box(((u0 + u1) / 2, y - .035, z0 + .09), (u1 - u0, .07, .18), shade(col, .8), ch=.012)
    if cap:
        s.box(((u0 + u1) / 2, y - .05, z1 + .025), (u1 - u0, .11, .05), shade(col, 1.15), ch=.014)
        s.box(((u0 + u1) / 2, y - .035, z1 - .025), (u1 - u0, .06, .05), shade(col, .95), ch=.012)


def cornice(s, u0, u1, z, col, k=1., dent=.17, y=0.):
    """a stepped cornice hanging from z, with dentils"""
    for d, a, b, c in ((.24, 0, .07, 1.1), (.17, .07, .15, .95), (.07, .27, .36, 1.0)): s.box(((u0 + u1) / 2, y - d * k / 2, z - (a + b) / 2 * k), (u1 - u0, d * k, (b - a) * k), shade(col, c), ch=.012)
    n = int((u1 - u0) / dent)
    for i in range(n): s.box((u0 + (i + .5) * (u1 - u0) / n, y - .055 * k, z - .21 * k), (dent * .55, .11 * k, .11 * k), shade(col, 1.12), ch=0)
    s.box(((u0 + u1) / 2, y - .02, z - .21 * k), (u1 - u0, .04, .13 * k), shade(col, .72), ch=0)


def ragged(s, u0, u1, z1, L, col, seed=0, y=-.13, folds=4, tear=.45):
    """a rotten curtain hanging from z1: folds, a torn hem, a hole or two eaten up from below. L: its whole length"""
    r = random.Random(seed)
    n = folds * 4
    hem = [r.uniform(1 - tear, 1.) for _ in range(folds + 2)]
    ph = r.uniform(0, 6)

    def f(a, b):
        k = a * folds
        i = int(k)
        cut = hem[i] + (hem[i + 1] - hem[i]) * (k - i)
        cut *= 1 - .10 * abs(math.sin(k * 9.1 + ph))
        d = .045 * math.sin(k * 2 * math.pi) * (.5 + .5 * b) + .03 * b * math.sin(ph + a * 3)
        g = (u0 + u1) / 2 + ((u0 + (u1 - u0) * a) - (u0 + u1) / 2) * (1 - .22 * math.sin(b * 2.2))
        return (g, y + d, z1 - L * cut * b)
    s.cloth(f, n, 7, .028, col, paint=lambda a, b: shade(col, (1.12 if int(a * folds * 2 + .5) % 2 else .80) * (1 - .25 * b)))


def column(s, x, y, z0, z1, col, r=.13, n=16, gilt=None):
    """a cast-iron post: stepped base, fluted shaft, a flaring leafed capital"""
    H = z1 - z0
    with s.at((x, y, z0)):
        s.box((0, 0, .06), (r * 3.6, r * 3.6, .12), shade(col, .9), ch=.02)
        s.lathe([(r * 1.7, .12), (r * 1.7, .20), (r * 1.35, .26), (r * 1.5, .34), (r * 1.05, .42)], shade(col, 1.1), n)
        rings = []
        for t in (0, .5, 1.):
            q = r * (1. - .22 * t)
            rings.append([(q * (1 if k % 2 else .84) * math.cos(math.pi * k / n), q * (1 if k % 2 else .84) * math.sin(math.pi * k / n), .42 + (H - 1.05) * t) for k in range(2 * n)])
        s.loft(rings, col)
        b = H - .63
        s.lathe([(r * .80, b), (r * 1.15, b + .04), (r * 1.15, b + .09), (r * .85, b + .13), (r * .95, b + .30), (r * 1.7, b + .50), (r * 1.9, b + .54)], shade(col, 1.08), n)
        for k in range(8):
            a = math.pi * k / 4
            d = (math.cos(a), math.sin(a))
            s.tube([(d[0] * r * .9, d[1] * r * .9, b + .14), (d[0] * r * 1.15, d[1] * r * 1.15, b + .32), (d[0] * r * 1.95, d[1] * r * 1.95, b + .46), (d[0] * r * 2.0, d[1] * r * 2.0, b + .39)], [.035, .045, .035, .015], gilt or shade(col, 1.3), 5)
        s.box((0, 0, H - .045), (r * 4.0, r * 4.0, .09), shade(col, 1.15), ch=.015)


def arcade(s, a, b, z1, drop, col, t=.055, bite=.30):
    """fretwork between two posts at a and b (x, y): a flat pierced arch hanging from z1, `drop` deep at its feet"""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    with s.at((a[0], a[1], 0), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
        n = 14
        low = lambda u: z1 - bite - (drop - bite) * abs(2 * u / L - 1) ** 2.4
        out = [(0, z1), (0, z1 - drop)] + [(L * i / n, low(L * i / n) - (.035 if i % 2 else 0)) for i in range(1, n)] + [(L, z1 - drop), (L, z1)]
        holes = []
        for side in (0, 1):
            for u, v, q in ((.30, .24, .11), (.26, .55, .085), (.62, .22, .085), (.95, .20, .07)):
                if v + q > drop - .1 or z1 - v - q < low(u) + .06: continue
                c = u if side == 0 else L - u
                holes.append([(c + q * math.cos(k * math.pi / 4) * (1.25 if k % 2 == 0 else .9), z1 - v + q * math.sin(k * math.pi / 4)) for k in range(8)])
        s.panel(out, lambda u, v: (u, 0, v), t, col, holes=holes, step=.6, out=(0, -1, 0), lift=t / 2, grid=False)
        for u in (0, L): s.lathe([(0, z1 - drop - .16), (.035, z1 - drop - .13), (.045, z1 - drop - .06), (.02, z1 - drop)], shade(col, 1.1), 8, c=(.03 if u == 0 else L - .03, 0, 0))


def balustrade(s, a, b, z, col, cap, h=1.0, gap=.20, z2=None, skip=(), r=.017):
    """an iron rail with a wooden cap from a to b (x, y): bars with a ring between every other pair"""
    z2 = z if z2 is None else z2
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(1, int(round(L / gap)))
    P = lambda t, h_: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z + (z2 - z) * t + h_)
    e = .022 / L; s.bar(P(-e, h), P(1 + e, h), .11, .055, cap); s.bar(P(0, h - .055), P(1, h - .055), .06, .03, shade(cap, .8))
    s.bar(P(0, .09), P(1, .09), .045, .03, col); s.bar(P(0, h - .20), P(1, h - .20), .035, .024, col)
    for i in range(n + 1):
        if i in skip: continue
        t = i / n
        big = i % 8 == 0
        s.rod(P(t, 0), P(t, h - .06), .034 if big else r, col, 6 if big else 5)
        if big: s.lathe([(.05, 0), (.05, .05), (.036, .07)], col, 8, c=P(t, 0))
        elif i < n and i % 2: s.tube([P(t + (.5 + .36 * math.cos(k * math.pi / 4)) / n, h * .47 + .10 * math.sin(k * math.pi / 4)) for k in range(8)], .014, col, 4, loop=True)


def fascia(s, a, b, z0, z1, col, step=.42):
    """the moulded edge of a deck from a to b, with turned drops under it"""
    s.bar((a[0], a[1], (z0 + z1) / 2), (b[0], b[1], (z0 + z1) / 2), .07, z1 - z0 - .03, col)
    s.bar((a[0], a[1], z1 - .03), (b[0], b[1], z1 - .03), .15, .06, shade(col, 1.15)); s.bar((a[0], a[1], z0 + .025), (b[0], b[1], z0 + .025), .12, .05, shade(col, .9))
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / step))
    for i in range(n):
        t = (i + .5) / n
        s.lathe([(0, z0 - .13), (.028, z0 - .10), (.036, z0 - .05), (.018, z0)], shade(col, 1.1), 7, c=(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0))


def louvre_door(s, u, w, h, col, y=.05, z=0., knob=(.62, .48, .22, 1.), glass=None):
    """a cabin door: louvres above, two panels below"""
    s.box((u, y, z + h / 2), (w, .05, h), shade(col, .8), ch=.006)
    f = y - .034
    for q in (-1, 1): s.box((u + q * (w / 2 - .055), f, z + h / 2), (.11, .03, h), col, ch=.006)
    for b, k in ((.10, .20), (h * .42, .13), (h - .07, .14)): s.box((u, f, z + b), (w - .2, .03, k), col, ch=.006)
    n = 9; b0, b1 = h * .42 + .10, h - .17
    for i in range(n): s.box((u, f + .004, z + b0 + (b1 - b0) * i / (n - 1)), (w - .22, .045, .035), shade(col, 1.12), roll=28, ch=0)
    raised(s, u - w / 2 + .14, u - .02, z + .24, z + h * .42 - .10, col, y - .02); raised(s, u + .02, u + w / 2 - .14, z + .24, z + h * .42 - .10, col, y - .02)
    s.lathe([(0, -.075), (.03, -.07), (.036, -.045), (.014, -.02), (.03, 0)], knob, 10, 'y', (u + w / 2 - .06, f - .01, z + h * .46))


# ── portraits ──────────────────────────────────────────────────────

def frame(s, u, z, w, h, col, b=.11, deep=.08, corners=True):
    """a carved frame: an outer moulding, a hollow, a bead; ornaments at the corners"""
    for q in (-1, 1):
        s.box((u + q * (w - b) / 2, -deep / 2, z), (b, deep, h), col, ch=.022); s.box((u, -deep / 2, z + q * (h - b) / 2), (w - 2 * b + .01, deep, b), col, ch=.022)
        s.box((u + q * (w / 2 - b - .012), -deep * .30, z), (.024, deep * .6, h - 2 * b), shade(col, 1.25), ch=0); s.box((u, -deep * .28, z + q * (h / 2 - b - .012)), (w - 2 * b - .048, deep * .56, .024), shade(col, 1.25), ch=0)
        if corners:
            for p in (-1, 1): s.box((u + q * (w / 2 - b * .5), -deep * .6, z + p * (h / 2 - b * .5)), (b * 1.05, deep * .95, b * 1.05), shade(col, 1.12), ch=.02); s.lathe([(0, -deep * 1.3), (b * .22, -deep * 1.22), (b * .36, -deep * 1.02)], shade(col, 1.2), 8, 'y', (u + q * (w / 2 - b * .5), 0, z + p * (h / 2 - b * .5)))


def oval_frame(s, u, z, w, h, col, b=.09, deep=.08):
    with s.at((u, 0, z), k=(w / 2, 1, h / 2)):
        k = 2 * b / (w + h) * 2
        s.lathe([(1 - k, 0), (1 - k, -deep * .4), (1 - k * .75, -deep * .75), (1 - k * .4, -deep), (1 - k * .1, -deep * .8), (1, -deep * .35), (1, 0)], col, 30, 'y')
    s.lump((u, -deep, z + h / 2 - b * .3), b * .9, shade(col, 1.15), k=.8, noise=.3, seed=3, n=9, m=5)


SKIN = ((.40, .30, .22, 1.), (.30, .21, .15, 1.), (.46, .36, .27, 1.), (.24, .17, .12, 1.))
CLOTH = ((.17, .15, .14, 1.), (.24, .16, .13, 1.), (.16, .18, .19, 1.), (.26, .23, .18, 1.), (.20, .13, .15, 1.))


def sitter(S, u, z, w, h, seed, kind=None, oval=False):
    """somebody painted, dim under the varnish: only what a silhouette tells. The picture's ground is w by h about (u, z).
    kind: 'bust', 'hat', 'bun', 'long', 'pair', 'child', 'seated', 'profile'"""
    s = Shape('_')
    r = random.Random(seed * 101 + 7)
    kind = kind or ('bust', 'hat', 'bun', 'long', 'pair', 'child', 'seated', 'profile')[r.randrange(8)]
    k = min(w, h * .8)
    skin, cloth = r.choice(SKIN), r.choice(CLOTH)
    hair = r.choice(((.12, .10, .09, 1.), (.22, .16, .11, 1.), (.36, .34, .31, 1.), (.28, .19, .11, 1.)))

    def one(cu, cz, q, look=0., style='bust', cl=cloth):
        """cz: the middle of the head, q: its height"""
        with s.at((cu, -.004, cz), k=(1, .30, 1)):
            s.lump((0, 0, -q * 1.62), q * 1.05, cl, k=.86, noise=.06, seed=seed, n=12, m=7)                              # the shoulders
            s.box((0, -.02, -q * 2.15), (q * 1.95, q * .9, q * 1.2), cl, ch=.03)
            s.lathe([(q * .26, -q * .86), (q * .22, -q * .38)], skin, 10)
            with s.at((look * q * .10, -q * .10, 0), k=(.76, .9, 1)): s.lump((0, 0, 0), q * .52, skin, k=1.0, noise=.05, seed=seed + 1, n=12, m=8)
            if look: s.lump((look * q * .46, -q * .1, -q * .04), q * .10, skin, k=1.1, noise=.1, seed=2, n=6, m=4)            # a nose, in profile
            else:
                s.box((0, -q * .60, -q * .05), (q * .09, q * .12, q * .22), shade(skin, 1.15), ch=.004)
                for e in (-1, 1): s.lump((e * q * .16, -q * .54, q * .06), q * .055, shade(skin, .35), k=.7, noise=0, n=6, m=4)
            hz = (0, q * .06, q * .20)
            if style in ('bust', 'pair', 'profile', 'seated'): s.lump(hz, q * .50, hair, k=.72, noise=.12, seed=seed + 5, n=11, m=6)
            if style == 'bun': s.lump(hz, q * .50, hair, k=.75, noise=.08, seed=5, n=11, m=6); s.lump((0, .02, q * .66), q * .22, hair, k=.9, noise=.1, seed=6, n=9, m=5)
            if style == 'long':
                s.lump(hz, q * .52, hair, k=.80, noise=.1, seed=5, n=11, m=6)
                for e in (-1, 1): s.lump((e * q * .44, .03, -q * .42), q * .26, hair, k=2.0, noise=.15, seed=8 + e, n=8, m=6)
            if style == 'child': s.lump((0, q * .06, q * .16), q * .55, hair, k=.85, noise=.28, seed=9, n=11, m=6)
            if style == 'hat':
                with s.at((0, -q * .05, q * .34), roll=4, pitch=r.uniform(-7, 7)): s.lathe([(0, 0), (q * .92, 0), (q * .92, q * .06), (q * .48, q * .10), (q * .44, q * .46), (q * .30, q * .54), (0, q * .50)], shade(hair, .8), 16)
            if style in ('bust', 'hat', 'seated') and r.random() < .7: s.prism([(-q * .24, -q * .78), (0, -q * 1.25), (q * .24, -q * .78), (0, -q * .92)], q * .1, shade((.50, .46, .38, 1.), .8), 'y', (0, -q * .92, 0))
            if style in ('bun', 'long') and r.random() < .7: s.lathe([(q * .05, -q * .95), (q * .10, -q * 1.02), (0, -q * 1.12)], (.52, .42, .22, 1.), 7, c=(0, -q * .80, 0))
    if kind == 'pair':
        one(u - k * .20, z + k * .06, k * .33, 0, 'bust', r.choice(CLOTH)); one(u + k * .21, z - k * .02, k * .31, 0, r.choice(('bun', 'long')), r.choice(CLOTH))
    elif kind == 'child': one(u, z - k * .04, k * .30, 0, 'child')
    elif kind == 'seated':
        one(u, z + k * .20, k * .28, 0, 'seated')
        with s.at((u, -.004, z), k=(1, .3, 1)):
            for e in (-1, 1): s.tube([(e * k * .22, -.05, -k * .20), (e * k * .27, -.12, -k * .42), (e * k * .04, -.18, -k * .46)], [k * .075, k * .07, k * .05], shade(cloth, 1.2), 7); s.lump((e * k * .03, -.2, -k * .46), k * .055, skin, k=.7, noise=.1, seed=3, n=7, m=4)
    else: one(u, z + k * .10, k * .40, r.choice((-1, 1)) if kind == 'profile' else 0., kind)
    V = []                                                      # nobody leans out of the picture
    for x, y, q in s.v:
        x, q = x - u, q - z
        if oval:
            d = math.hypot(x / (w / 2), q / (h / 2))
            if d > 1: x, q = x / d, q / d
        else: x, q = max(-w / 2, min(w / 2, x)), max(-h / 2, min(h / 2, q))
        V.append((x + u, y, q + z))
    S.add(V, s.f, s.c, closed=False)


def sconce(s, u, z, col, lit=(.94, .86, .62, 1.), y=0.):
    """a two-armed bracket with candles in glass shades"""
    s.lathe([(0, -.03), (.05, -.025), (.075, 0)], col, 12, 'y', (u, y, z)); s.lathe([(0, -.14), (.03, -.10), (.045, -.03), (.02, .02), (.03, .12), (0, .17)], col, 9, c=(u, y - .03, z))
    for q in (-1, 1):
        s.tube([(u, y - .04, z - .04), (u + q * .07, y - .13, z - .09), (u + q * .14, y - .17, z - .03), (u + q * .14, y - .17, z + .03)], .014, col, 6)
        s.lathe([(0, 0), (.045, .01), (.05, .03), (.02, .04)], col, 10, c=(u + q * .14, y - .17, z + .03)); s.lathe([(0, .04), (.017, .04), (.017, .14), (.006, .155), (.012, .175), (0, .205)], lit, 8, c=(u + q * .14, y - .17, z + .03))


def chandelier(s, x, y, top, z, col, k=1., plumb=True):
    """a two-tiered brass ring with arms, cups, candle stubs and drops, on a rod from the ceiling"""
    if plumb: s.rod((x, y, top), (x, y, z + .7 * k), .02, col, 6); s.lathe([(.16, 0), (.12, -.05), (.03, -.09)], col, 14, c=(x, y, top))
    with s.at((x, y, z), k=(k, k, k)):
        s.lathe([(0, -.12), (.04, -.10), (.07, -.03), (.03, .03), (.12, .12), (.17, .22), (.10, .32), (.04, .38), (.09, .48), (.05, .60), (.025, .72), (0, .74)], col, 14)
        for R, h, n, w in ((.85, .16, 10, .03), (.48, .50, 6, .024)):
            s.tube([(R * math.cos(6.2832 * i / 30), R * math.sin(6.2832 * i / 30), h) for i in range(30)], w, col, 6, loop=True)
            for i in range(n):
                a = 6.2832 * i / n
                c, d = math.cos(a), math.sin(a)
                s.tube([(c * .08, d * .08, h + .06), (c * R * .45, d * R * .45, h - .08), (c * R * .8, d * R * .8, h - .06), (c * R, d * R, h)], .018, col, 5)
                s.lathe([(0, 0), (.03, .02), (.055, .05), (.055, .07), (.02, .07)], col, 9, c=(c * R, d * R, h)); s.rod((c * R, d * R, h + .06), (c * R, d * R, h + .06 + .05 + .08 * ((i * 7) % 3) / 2), .018, (.80, .76, .64, 1.), 7)
                s.lathe([(0, -.17), (.022, -.13), (.012, -.05)], (.62, .66, .66, 1.), 6, c=(c * R, d * R, h))
