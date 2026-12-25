"""deep_site.py - A BUILDING SITE AND ITS WATER TOWER: what stands behind the NexCorp fence.

DRAFT 1 (2026-12-25). "behind the NexCorp lot, which is currently enclosed in a chain-link fence with green privacy screen"
(vol 6 ch0). It was one green box 16 m long with a white box beside it. Real shapes that read in clay from the street:
an excavator, a skid steer, a trailer on its blocks, pipes, heaps, pallets, a skip, cones, a silt fence, the screened fence
with its posts and gate, the panel van, the tower with its letters.
Draft 2 targets: a second machine (a loader) for the vol 6 day scenes; the substation on Gallatin.
"""
import math
import random

from .deep_out import Shape, dim, GALV, IRON, CONCRETE, WOOD, GLASS_DARK, GLASS_LIT, _seed

YELLOW = (0.80, 0.62, 0.22, 1.0)
SCREEN = (0.20, 0.36, 0.26, 1.0)
DIRT = (0.52, 0.42, 0.32, 1.0)
WHITE = (0.90, 0.90, 0.88, 1.0)
ORANGE = (0.86, 0.42, 0.18, 1.0)
RUBBER = (0.13, 0.13, 0.14, 1.0)


def make_screen_fence(prefix, p, q, *, h=2.2, z0=0.0, gate=None, seed=None, S=None, screen_side='L'):
    """a chain-link fence from p to q with the green screen tied on it: round posts with caps, top and bottom rail, the cloth
    bellied between its ties and sagging along the top, a double gate at gate=(from, to) metres along"""
    rnd = random.Random(_seed(prefix, seed))
    own = S is None
    S = S or Shape()
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    T = S.at(p[0], p[1], z0, math.atan2(q[1] - p[1], q[0] - p[0]))
    sg = 1 if screen_side == 'L' else -1
    runs = [(0.0, L)] if not gate else [(0.0, gate[0]), (gate[1], L)]
    for a, b in runs:
        n = max(1, int(round((b - a) / 3.0)))
        for i in range(n + 1):
            u = a + (b - a) * i / n
            T.lathe(u, 0, 0, [(.042, -.3), (.042, h + .04), (.055, h + .05), (.055, h + .09), (0, h + .12)], GALV, 8)
            T.lathe(u, 0, 0, [(.13, -.1), (.13, .03), (.05, .05)], CONCRETE, 8)
        T.tube([(a, 0, h), (b, 0, h)], .028, GALV, 6)
        T.tube([(a, 0, .12), (b, 0, .12)], .020, GALV, 5)
        m = n * 6
        cols = []
        for i in range(m + 1):                                          # the cloth: columns of 5 points
            u = a + (b - a) * i / m
            f = (i % 6) / 6.0
            belly = math.sin(math.pi * f)
            side = sg * (.045 + .055 * belly * rnd.uniform(.5, 1.2))
            top = h - .05 - .09 * belly * rnd.uniform(.6, 1.2)
            cols.append([(u, side * (.5 + .5 * math.sin(math.pi * k / 4)), .10 + (top - .10) * k / 4) for k in range(5)])
        V = [c for col in cols for c in col]
        F = [[i * 5 + k, (i + 1) * 5 + k, (i + 1) * 5 + k + 1, i * 5 + k + 1] for i in range(m) for k in range(4)]
        C = [dim(SCREEN, .94 + .12 * ((i * 5 + k) % 3) / 2) for i in range(m) for k in range(4)]
        T.sheet(V, F, C, (0, 1, 0))
        T.sheet([(x, y - sg * .006, z) for x, y, z in V], F, [dim(c, .86) for c in C], (0, -1, 0))
    if gate:
        g0, g1 = gate
        mid = (g0 + g1) / 2
        for a, b, hinge in ((g0 + .06, mid - .03, g0), (mid + .03, g1 - .06, g1)):
            for z in (.16, h * .55, h - .04): T.tube([(a, 0, z), (b, 0, z)], .026, GALV, 6)
            for u in (a, b): T.tube([(u, 0, .10), (u, 0, h)], .030, GALV, 6)
            T.tube([(a, 0, .16 if hinge == g0 else h - .04), (b, 0, h - .04 if hinge == g0 else .16)], .018, GALV, 5)
            m = 6
            V = [(a + (b - a) * i / m, sg * (.035 + .03 * math.sin(math.pi * ((i % 3) / 3.0))), z) for i in range(m + 1) for z in (.20, h * .5, h - .08)]
            F = [[i * 3 + k, (i + 1) * 3 + k, (i + 1) * 3 + k + 1, i * 3 + k + 1] for i in range(m) for k in range(2)]
            T.sheet(V, F, SCREEN, (0, 1, 0)); T.sheet([(x, y - sg * .006, z) for x, y, z in V], F, dim(SCREEN, .86), (0, -1, 0))
        T.tube([(mid - .10, sg * -.05, 1.15), (mid - .04, sg * -.09, 1.02), (mid + .05, sg * -.09, 1.02), (mid + .10, sg * -.05, 1.15)], .016, IRON, 5)
        T.box(mid - .045, mid + .045, sg * -.12, sg * -.07, .92, 1.03, (.74, .62, .30, 1.))
    if own: S.emit(prefix)


def make_panel_van(prefix, cx, cy, along='Y', *, z0=0.0, col=WHITE, stripe=(0.20, 0.45, 0.48, 1.0), S=None):
    """a white works van: a short sloping nose, a raked windscreen, a high box behind, sliding door, rear doors, ladder rack"""
    from .deep_car import _wheel, _loft, GLASS, DARK, LAMP, RED
    own = S is None
    a = math.radians({'X': 0.0, 'Y': 90.0, '-X': 180.0, '-Y': -90.0}.get(along, along))
    L, hw, r = 5.4, 1.0, .36
    S = (S or Shape()).at(cx, cy, z0, a).sub(lambda p: (L / 2 - p[0], p[1], p[2]))
    axles = (.95, 4.25)
    R = r + .07
    roof = ((0, .78), (.08, .98), (.55, 1.14), (.85, 1.24), (1.55, 2.02), (1.85, 2.14), (3.2, 2.18), (5.3, 2.16), (5.4, 2.08))
    from .deep_car import _lerp
    st = [(u, .32) for u in (0, .05, .12, .3, .55, .85, 1.2, 1.55, 1.85, 2.4, 3.0, 3.6, 4.9, 5.3, 5.4)]
    for ax in axles:
        st = [q for q in st if abs(q[0] - ax) > R + .01] + [(ax - R, .32), (ax + R, .32)] + [(ax + R * math.cos(t), r + R * math.sin(t)) for t in [math.pi * i / 10 for i in range(11)]]
    out = sorted(st, key=lambda q: round(q[0], 5))
    for ax in axles:
        for u, first in ((ax - R, True), (ax + R, False)):
            ij = [i for i, q in enumerate(out) if abs(q[0] - u) < 1e-6]
            if len(ij) == 2: out[ij[0]], out[ij[1]] = sorted((out[ij[0]], out[ij[1]]), key=lambda q: q[1] if first else -q[1])
    rings = []
    for u, zb in out:
        w = hw * (.84 + .16 * math.sin(min(1, u / .5) * math.pi / 2))
        zt = _lerp(roof, u)
        zb = min(zb, zt - .1)
        zm = max(zb + .02, min(.85, zt - .1))
        lean = .10 * max(0.0, min(1.0, (zt - 1.1) / 1.0))
        side = [(w - .04, zb), (w, zb + (zm - zb) * .4), (w, zm), (w - lean * .5, (zm + zt) / 2), (w - lean - .02, zt - .08), (w - lean - .10, zt - .005), (w * .4, zt + .02)]
        rings.append([(u, v, z) for v, z in side] + [(u, -v, z) for v, z in reversed(side)])
    n = len(rings[0])
    _loft(S, rings, lambda i, j: DARK if j == n - 1 else col, col)
    S.box(.3, L - .2, -hw + .28, hw - .28, .24, .8, DARK)
    for ax in axles:
        for sg in (-1, 1): _wheel(S, ax, sg * (hw - .115), r, .225, sg)
    # the windscreen, the side windows, the doors
    zf = lambda u: _lerp(roof, u)
    for u0, u1, w0, w1 in ((.93, 1.48, .82, .72),):
        V = [(u0, -w0, zf(u0) + .040), (u0, w0, zf(u0) + .040), (u1, w1, zf(u1) + .040), (u1, -w1, zf(u1) + .040)]
        S.solid(V + [(x + .03, y, z - .05) for x, y, z in V], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], GLASS)
    for sg in (-1, 1):
        S.prism([(1.15, 1.22), (2.10, 1.22), (2.10, 1.82), (1.62, 1.82)], 'v', sg * (hw - .10), sg * (hw + .004), GLASS)
        for u in (1.02, 2.20, 3.55): S.box(u - .010, u + .010, sg * (hw - .08), sg * (hw + .006), .42, 1.92 if u > 1.1 else 1.2, DARK)
        S.box(2.0, 3.6, sg * (hw - .06), sg * (hw + .015), 1.98, 2.02, dim(col, .7))
        S.box(1.90, 2.06, sg * (hw - .02), sg * (hw + .035), 1.06, 1.11, IRON); S.box(2.30, 2.46, sg * (hw - .02), sg * (hw + .035), 1.06, 1.11, IRON)
        S.box(.55, 5.2, sg * (hw - .02), sg * (hw + .012), .82, .98, stripe)
        S.box(1.12, 1.20, sg * (hw - .03), sg * (hw + .20), 1.24, 1.52, IRON)
        S.box(-.012, .14, sg * .50, sg * .82, .72, .90, LAMP); S.box(L - .05, L + .012, sg * .80, sg * .97, .85, 1.35, RED)
        for z in (.55, 1.05, 1.65): S.box(L - .06, L + .02, sg * .90, sg * .98, z, z + .10, IRON)
        S.box(L - .02, L + .008, sg * .10, sg * .76, 1.30, 1.82, GLASS)
        S.tube([(1.9, sg * .72, 2.12), (1.9, sg * .72, 2.32), (5.0, sg * .72, 2.32), (5.0, sg * .72, 2.12)], .025, IRON, 5)
    S.box(L - .02, L + .012, -.012, .012, .42, 2.0, DARK)
    S.box(-.03, .06, -.45, .45, .56, .70, DARK)
    for u0, u1 in ((-.08, .16), (L - .10, L + .10)): S.box(u0, u1, -.92, .92, .36, .52, IRON)
    for u in (2.2, 3.4, 4.6): S.tube([(u, -.72, 2.32), (u, .72, 2.32)], .022, IRON, 5)
    for v in (.18, .52): S.tube([(1.7, v, 2.38), (5.2, v, 2.38)], .030, GALV, 5)                                       # the ladder on the rack
    for i in range(9): S.tube([(1.9 + i * .38, .18, 2.38), (1.9 + i * .38, .52, 2.38)], .018, GALV, 4)
    if own: S.emit(prefix)


def make_excavator(prefix, x, y, yaw=0.0, *, z0=0.0, swing=0.4, S=None):
    """a 13-tonne digger at rest: two tracks, the house with its cab and counterweight, the boom up, the stick down, the bucket"""
    own = S is None
    S = (S or Shape()).at(x, y, z0, yaw)
    for sg in (-1, 1):
        n = 8
        P = [(-1.45 + .42 * math.cos(a), .42 + .42 * math.sin(a)) for a in [math.pi / 2 + math.pi * i / n for i in range(n + 1)]] + [(1.45 + .42 * math.cos(a), .42 + .42 * math.sin(a)) for a in [-math.pi / 2 + math.pi * i / n for i in range(n + 1)]]
        S.prism(P, 'v', sg * .85, sg * 1.38, RUBBER)
        for i in range(12): S.box(-1.45 + i * .26, -1.35 + i * .26, sg * .83, sg * 1.40, .82, .88, dim(RUBBER, 1.7))
        for i in range(5): S.sub(lambda p: (p[0], p[2], p[1])).lathe(-1.2 + i * .6, .32, sg * 1.10, [(.19, 0), (.19, sg * .32), (0, sg * .32)], (.44, .40, .30, 1.), 10)
        S.box(-1.2, 1.2, sg * 1.02, sg * 1.42, .44, .60, dim(YELLOW, .8))
    S.box(-.9, .9, -.85, .85, .45, .92, IRON)
    S.cyl(0, 0, .9, 1.08, .72, IRON, 14)
    T = S.at(0, 0, 1.06, swing)
    T.prism([(-1.75, -1.15), (.95, -1.2), (.95, 1.2), (-1.75, 1.15), (-2.1, .7), (-2.1, -.7)], 'z', 0, .32, dim(YELLOW, .92))
    T.prism([(-2.12, .20), (-.35, .20), (-.35, 1.10), (-1.5, 1.14), (-2.12, .95)], 'v', -1.12, 1.12, YELLOW)                # engine and counterweight
    for i in range(4): T.box(-1.6 + i * .26, -1.46 + i * .26, 1.12, 1.14, .45, .9, IRON)
    T.cyl(-1.0, -.6, 1.1, 1.5, .06, IRON, 8)
    T.prism([(-.32, .30), (.92, .30), (1.02, .85), (.80, 1.78), (-.32, 1.82)], 'v', .28, 1.18, YELLOW)                      # the cab, on the left
    T.prism([(-.18, .92), (.90, .92), (.72, 1.68), (-.18, 1.70)], 'v', .26, 1.20, GLASS_DARK)
    T.sheet([(.99, .38, .95), (.99, 1.08, .95), (.83, 1.08, 1.70), (.83, .38, 1.70)], [[0, 1, 2, 3]], GLASS_DARK, (1, 0, .3))
    B = T.sub(lambda p: (p[0], p[1] - .28, p[2]))
    b0, b1, b2, b3 = (.55, .45), (1.55, 2.35), (3.55, 2.85), (4.35, .75)
    for p, q, w0, w1, w in ((b0, b1, .24, .30, .17), (b1, b2, .30, .20, .17), ((3.10, 3.15), b3, .22, .14, .14)):
        d = math.hypot(q[0] - p[0], q[1] - p[1])
        nx, nz = -(q[1] - p[1]) / d, (q[0] - p[0]) / d
        B.prism([(p[0] + nx * w0, p[1] + nz * w0), (q[0] + nx * w1, q[1] + nz * w1), (q[0] - nx * w1, q[1] - nz * w1), (p[0] - nx * w0, p[1] - nz * w0)], 'v', -w, w, YELLOW)
    B.tube([(.95, .22, .55), (1.75, .22, 1.95)], .06, GALV, 6); B.tube([(.95, -.22, .55), (1.75, -.22, 1.95)], .06, GALV, 6)
    B.tube([(1.75, 0, 2.75), (3.05, 0, 3.22)], .06, GALV, 6)
    B.prism([(4.20, .82), (4.55, .62), (4.62, .10), (4.15, -.28), (3.72, -.12), (3.95, .25)], 'v', -.40, .40, dim(YELLOW, .6))
    for i in range(4): B.box(3.60, 3.86, -.36 + i * .20, -.28 + i * .20, -.16, -.08, IRON)
    if own: S.emit(prefix)


def make_skid_steer(prefix, x, y, yaw=0.0, *, z0=0.0, S=None):
    own = S is None
    S = (S or Shape()).at(x, y, z0, yaw)
    from .deep_car import _wheel
    for u in (-.55, .55):
        for sg in (-1, 1): _wheel(S, u, sg * .72, .40, .28, sg)
    S.prism([(-1.15, .35), (1.05, .35), (1.05, .85), (.80, 1.05), (-1.15, 1.25)], 'v', -.58, .58, YELLOW)
    S.prism([(-.62, 1.10), (.72, 1.0), (.62, 1.95), (-.58, 2.00)], 'v', -.48, .48, GLASS_DARK)
    S.box(-.72, .74, -.54, .54, 1.96, 2.06, YELLOW)
    for sg in (-1, 1):
        for u, t in ((-.66, -.64), (.76, .66)): S.tube([(u, sg * .50, 1.0), (t, sg * .50, 2.0)], .05, YELLOW, 5)
        S.prism([(-1.25, 1.25), (-1.05, 1.45), (.90, 1.18), (1.42, .42), (1.28, .34), (.80, 1.0), (-1.1, 1.22)], 'v', sg * .62, sg * .74, YELLOW)
        S.tube([(-.6, sg * .68, .95), (.35, sg * .68, 1.18)], .045, GALV, 6)
    S.prism([(1.30, .10), (1.95, .04), (2.02, .10), (1.42, .20), (1.40, .72), (1.28, .72)], 'v', -.88, .88, dim(YELLOW, .6))
    for sg in (-1, 1): S.prism([(1.32, .10), (1.98, .06), (1.42, .68), (1.32, .68)], 'v', sg * .84, sg * .88, dim(YELLOW, .6))
    if own: S.emit(prefix)


def make_site_trailer(prefix, x, y, yaw=0.0, *, z0=0.0, L=11.0, S=None):
    """the site office: ribbed sides, a curved roof, windows with shutters, a door with a landing and steps, blocks, a hitch"""
    own = S is None
    S = (S or Shape()).at(x, y, z0, yaw)
    w, z1, z2 = 1.5, .75, 3.15
    S.box(-L / 2, L / 2, -w, w, z1, z2, WHITE)
    S.prism([(-w - .10, z2), (w + .10, z2), (w + .10, z2 + .08), (.7, z2 + .20), (-.7, z2 + .20), (-w - .10, z2 + .08)], 'u', -L / 2 - .10, L / 2 + .10, dim(GALV, .95))
    n = int(L / .4)
    for sg in (-1, 1):
        for i in range(n): S.box(-L / 2 + (i + .5) * L / n - .03, -L / 2 + (i + .5) * L / n + .03, sg * w, sg * (w + .022), z1, z2, dim(WHITE, .92), skip=('-z', '+z'))
        S.box(-L / 2, L / 2, sg * (w - .02), sg * (w + .04), z1 - .06, z1 + .12, dim(SCREEN, .9))
    for u in (-3.6, 0.6, 3.6):
        for sg in (-1, 1):
            if u == .6 and sg < 0: continue
            S.box(u - .62, u + .62, sg * w, sg * (w + .06), 1.62, 2.62, dim(GALV, .9)); S.box(u - .54, u + .54, sg * (w + .06), sg * (w + .075), 1.70, 2.54, GLASS_DARK); S.box(u - .54, u + .54, sg * (w + .07), sg * (w + .095), 2.09, 2.14, GALV)
    S.box(.10, 1.05, -w - .06, -w, .82, 2.85, dim(GALV, .8)); S.box(.20, .95, -w - .085, -w - .05, .88, 2.78, (.52, .54, .54, 1.)); S.box(.36, .80, -w - .10, -w - .08, 1.9, 2.5, GLASS_DARK); S.box(.84, .90, -w - .13, -w - .08, 1.70, 1.80, IRON)
    S.box(-.10, 1.25, -w - 1.15, -w - .06, .62, .72, WOOD)
    for i in range(3): S.box(1.25 + i * .28, 1.53 + i * .28, -w - 1.10, -w - .15, .50 - i * .18, .56 - i * .18, WOOD)
    for u in (-.05, 1.20):
        for v in (-w - 1.10, -w - .15): S.box(u - .045, u + .045, v - .045, v + .045, -.1, 1.65, WOOD)
    S.box(-.10, 1.25, -w - 1.14, -w - 1.06, 1.60, 1.68, WOOD); S.box(-.10, 1.25, -w - 1.14, -w - 1.06, 1.12, 1.18, WOOD)
    for u in (-4.4, -1.5, 1.5, 4.4):
        for sg in (-1, 1): S.box(u - .2, u + .2, sg * 1.0 - .2, sg * 1.0 + .2, -.1, z1, CONCRETE)
    S.box(-L / 2 + 1.4, -L / 2 + 2.2, -.4, .4, z2 + .15, z2 + .75, dim(GALV, .85))                                   # a cooler on the roof
    S.tube([(L / 2, -.5, .72), (L / 2 + 1.1, 0, .66), (L / 2, .5, .72)], .05, IRON, 6); S.cyl(L / 2 + 1.0, 0, 0, .66, .04, IRON, 6)
    if own: S.emit(prefix)


def make_spoil_heap(prefix, x, y, r=3.5, h=1.9, *, z0=0.0, seed=None, S=None, col=DIRT):
    """a tipped heap of earth: not a cone but several loads run together, with clods round its foot"""
    rnd = random.Random(_seed(prefix, seed))
    own = S is None
    S = (S or Shape()).at(x, y, z0)
    loads = [(rnd.uniform(-.4, .4) * r, rnd.uniform(-.35, .35) * r, rnd.uniform(.62, 1.0) * h, rnd.uniform(.50, .72) * r) for _ in range(5)]
    n, m = 22, 7
    z = lambda a, b: max([k * max(0.0, 1 - (math.hypot(a - u, b - v) / q) ** 1.25) for u, v, k, q in loads] + [0.0])
    V, F = [], []
    for j in range(m + 1):
        for i in range(n):
            t = 2 * math.pi * i / n
            k = r * 1.35 * (1 - j / m) * (1 + .10 * math.sin(3 * t + 1) + .06 * math.sin(7 * t))
            a, b = k * math.cos(t), k * math.sin(t)
            V.append((a, b, -.12 if j == 0 else z(a, b) * 1.0 + rnd.uniform(-.05, .05) + .02))
    F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(m) for i in range(n)]
    S.sheet(V, F, [dim(col, rnd.uniform(.90, 1.08)) for _ in F], (0, 0, 1))
    for _ in range(26):
        t, k = rnd.uniform(0, 6.28), r * rnd.uniform(.85, 1.55)
        g = rnd.uniform(.05, .17)
        S.blob((k * math.cos(t), k * math.sin(t), g * .4), (g, g, g * .8), dim(col, rnd.uniform(.8, 1.1)), rnd, .3, 0)
    if own: S.emit(prefix)


def make_pipe_stack(prefix, x, y, yaw=0.0, *, r=0.42, L=2.4, rows=(3, 2, 1), z0=0.0, S=None):
    """concrete culvert pipes, hollow, stacked on runners"""
    own = S is None
    S = (S or Shape()).at(x, y, z0, yaw)
    for k, n in enumerate(rows):
        for i in range(n):
            v, z = (i - (n - 1) / 2) * (2 * r + .02), .10 + r + k * r * 1.75
            T = S.sub(lambda p, v=v, z=z: (p[2], v + p[0], z + p[1]))
            T.lathe(0, 0, -L / 2 + .04 * (i % 2), [(r * .72, .16), (r * .72, 0), (r, 0), (r, L * .86), (r * 1.10, L * .88), (r * 1.10, L), (r * .80, L), (r * .72, L * .88)], dim(CONCRETE, 1 - .05 * ((i + k) % 3)), 18)
            T.lathe(0, 0, -L / 2 + .16, [(r * .74, 0), (r * .74, L * .7)], (.22, .21, .20, 1.), 14)
    for u in (-L * .3, L * .3): S.box(u - .06, u + .06, -rows[0] * r - .1, rows[0] * r + .1, -.02, .11, WOOD)
    if own: S.emit(prefix)


def make_pallet_load(prefix, x, y, yaw=0.0, *, kind='brick', z0=0.0, seed=None, S=None):
    """a pallet with a load on it: 'brick' packs, 'bags' of cement, or 'lumber' on bearers"""
    rnd = random.Random(_seed(prefix, seed))
    own = S is None
    S = (S or Shape()).at(x, y, z0, yaw)
    if kind == 'lumber':
        for u in (-1.3, 0, 1.3): S.box(u - .05, u + .05, -.6, .6, -.02, .10, WOOD)
        for k in range(6):
            for i in range(7):
                q = rnd.uniform(-.12, .12)
                S.box(-2.0 + q, 2.0 + q, -.56 + i * .16, -.42 + i * .16, .10 + k * .10, .19 + k * .10, dim(WOOD, rnd.uniform(1.05, 1.35)))
    else:
        for v in (-.45, 0, .45): S.box(-.6, .6, v - .05, v + .05, 0, .10, WOOD)
        for i in range(6): S.box(-.60 + i * .204, -.45 + i * .204, -.52, .52, .10, .125, dim(WOOD, 1.1))
        if kind == 'brick':
            for k in range(8):
                for i in range(3):
                    for j in range(2): S.box(-.55 + i * .37, -.19 + i * .37, -.48 + j * .49, -.01 + j * .49, .13 + k * .115, .235 + k * .115, dim((.62, .42, .34, 1.), rnd.uniform(.86, 1.12)))
        else:
            for k in range(5):
                for i in range(3):
                    for j in range(2): S.blob((-.38 + i * .38, -.24 + j * .48, .21 + k * .14), (.21, .27, .085), dim(CONCRETE, rnd.uniform(.95, 1.2)), rnd, .06, 1)
    if own: S.emit(prefix)


def make_skip(prefix, x, y, yaw=0.0, *, z0=0.0, col=(0.30, 0.38, 0.44, 1.0), S=None, seed=3):
    """a roll-off skip: raked ends, ribs, a top rail, rubble over the edge"""
    rnd = random.Random(seed)
    own = S is None
    S = (S or Shape()).at(x, y, z0, yaw)
    P = [(-2.6, .22), (2.3, .22), (2.85, 1.55), (-2.6, 1.55)]
    for sg in (-1, 1):
        S.prism(P, 'v', sg * 1.10, sg * 1.16, col)
        for i in range(7): S.box(-2.45 + i * .76, -2.35 + i * .76, sg * 1.16, sg * 1.25, .22, 1.52, dim(col, .85))
        S.box(-2.62, 2.9, sg * 1.08, sg * 1.27, 1.50, 1.62, dim(col, .85))
    S.box(-2.62, -2.55, -1.12, 1.12, .22, 1.58, col); S.prism([(2.28, .22), (2.34, .22), (2.89, 1.55), (2.83, 1.55)], 'v', -1.12, 1.12, col)
    S.box(-2.6, 2.4, -1.12, 1.12, .20, 1.20, dim(DIRT, .8))
    for _ in range(16): S.blob((rnd.uniform(-2.2, 2.2), rnd.uniform(-.8, .8), 1.22), (rnd.uniform(.2, .5), rnd.uniform(.2, .45), rnd.uniform(.15, .4)), dim(rnd.choice((CONCRETE, DIRT, WOOD)), rnd.uniform(.8, 1.1)), rnd, .3, 0)
    for i in range(5):
        a = rnd.uniform(-.5, .5)
        S.tube([(-1.8 + i * .7, -.5, 1.2), (-1.4 + i * .7 + a, .6, 1.75)], .045, WOOD, 4)
    for u in (-2.0, 1.8):
        for sg in (-1, 1): S.box(u - .12, u + .12, sg * .7 - .06, sg * .7 + .06, 0, .22, IRON)
    if own: S.emit(prefix)


def make_portable_toilet(prefix, x, y, yaw=0.0, *, z0=0.0, col=(0.36, 0.50, 0.54, 1.0), S=None):
    own = S is None
    S = (S or Shape()).at(x, y, z0, yaw)
    S.box(-.60, .60, -.60, .60, 0, .12, IRON); S.box(-.55, .55, -.55, .55, .12, 2.10, col)
    for sg in (-1, 1):
        for i in range(5): S.box(-.42 + i * .19, -.36 + i * .19, sg * .55, sg * .585, .2, 1.7, dim(col, .85))
    S.prism([(-.60, 2.10), (.60, 2.10), (.60, 2.16), (.30, 2.34), (-.30, 2.34), (-.60, 2.16)], 'v', -.60, .60, (.84, .86, .84, 1.))
    S.box(.55, .60, -.44, .44, .18, 2.00, dim(col, 1.15)); S.box(.60, .63, .26, .36, 1.05, 1.16, IRON); S.box(.60, .615, -.36, .36, 1.62, 1.78, dim(col, .7))
    S.cyl(-.4, .4, 2.1, 2.62, .05, IRON, 8)
    if own: S.emit(prefix)


def make_cone(prefix, x, y, *, z0=0.0, S=None):
    own = S is None
    S = (S or Shape()).at(x, y, z0)
    S.box(-.18, .18, -.18, .18, 0, .035, IRON)
    S.lathe(0, 0, .03, [(.135, 0), (.108, .16), (.082, .30), (.062, .44), (.030, .68), (0, .69)], [ORANGE, WHITE, ORANGE, WHITE, ORANGE], 12)
    if own: S.emit(prefix)


def make_barricade(prefix, x, y, yaw=0.0, *, z0=0.0, S=None):
    """an A-frame with two striped boards and a lamp"""
    own = S is None
    S = (S or Shape()).at(x, y, z0, yaw)
    for u in (-.7, .7):
        S.tube([(u, -.30, 0), (u, 0, 1.10)], .03, GALV, 5); S.tube([(u, .30, 0), (u, 0, 1.10)], .03, GALV, 5)
        S.lathe(u, 0, 1.10, [(.07, 0), (.09, .05), (.09, .14), (0, .19)], ORANGE, 8)
    for z in (.45, .82):
        for i in range(6): S.prism([(-.9 + i * .3, z), (-.6 + i * .3, z), (-.6 + i * .3, z + .2), (-.9 + i * .3, z + .2)], 'v', -.19 + (z - .45) * .30, -.155 + (z - .45) * .30, ORANGE if i % 2 else WHITE)
    if own: S.emit(prefix)


def make_silt_fence(prefix, p, q, *, z0=0.0, seed=None, S=None):
    """the low black cloth on stakes along a bare lot"""
    rnd = random.Random(_seed(prefix, seed))
    own = S is None
    S = S or Shape()
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    T = S.at(p[0], p[1], z0, math.atan2(q[1] - p[1], q[0] - p[0]))
    n = max(1, int(round(L / 1.8)))
    for i in range(n + 1): T.box(L * i / n - .025, L * i / n + .025, -.05, 0, -.2, .78, dim(WOOD, 1.1))
    m = n * 3
    V = [(L * i / m, .012 + (0 if i % 3 == 0 else .05), z * (1 if i % 3 == 0 or z < .1 else .9)) for i in range(m + 1) for z in (-.06, .32, .66)]
    F = [[i * 3 + k, (i + 1) * 3 + k, (i + 1) * 3 + k + 1, i * 3 + k + 1] for i in range(m) for k in range(2)]
    T.sheet(V, F, (.24, .25, .26, 1.), (0, 1, 0)); T.sheet([(x, y - .006, z) for x, y, z in V], F, (.22, .23, .24, 1.), (0, -1, 0))
    if own: S.emit(prefix)


# ======================================================================
# THE TOWER
# ======================================================================
_STROKES = {                                                          # block letters on a 4 x 6 grid
    'H': [((0, 0), (0, 6)), ((4, 0), (4, 6)), ((0, 3), (4, 3))], 'A': [((0, 0), (0, 5)), ((4, 0), (4, 5)), ((0, 2.6), (4, 2.6)), ((0, 5), (1, 6)), ((1, 6), (3, 6)), ((3, 6), (4, 5))],
    'R': [((0, 0), (0, 6)), ((0, 6), (3.2, 6)), ((3.2, 6), (4, 5.2)), ((4, 5.2), (4, 3.8)), ((4, 3.8), (3.2, 3)), ((3.2, 3), (0, 3)), ((1.8, 3), (4, 0))],
    'M': [((0, 0), (0, 6)), ((4, 0), (4, 6)), ((0, 6), (2, 3)), ((2, 3), (4, 6))], 'O': [((0, 1), (0, 5)), ((4, 1), (4, 5)), ((1, 6), (3, 6)), ((1, 0), (3, 0)), ((0, 5), (1, 6)), ((3, 6), (4, 5)), ((4, 1), (3, 0)), ((1, 0), (0, 1))],
    'N': [((0, 0), (0, 6)), ((4, 0), (4, 6)), ((0, 6), (4, 0))], 'Y': [((0, 6), (2, 3)), ((4, 6), (2, 3)), ((2, 3), (2, 0))],
    'C': [((0, 1), (0, 5)), ((1, 6), (3.2, 6)), ((1, 0), (3.2, 0)), ((0, 5), (1, 6)), ((3.2, 6), (4, 5.2)), ((0, 1), (1, 0)), ((3.2, 0), (4, .8))],
    'E': [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((0, 3), (3.4, 3)), ((0, 0), (4, 0))], 'K': [((0, 0), (0, 6)), ((0, 2.6), (4, 6)), ((1.3, 3.6), (4, 0))]}


def letters_round(S, text, u, v, r, z, h, mid, col, *, wide=0.62, gap=0.42, thick=0.03, bold=0.17):
    """block letters laid round a drum of radius r at (u, v), feet at z, h high, the word's middle at the angle `mid`"""
    w = h * wide
    n = len(text)
    total = n * w + (n - 1) * w * gap
    b = h * bold
    for i, c in enumerate(text):
        x0 = -total / 2 + i * w * (1 + gap)
        for (p, q) in _STROKES.get(c, ()):
            a, d = (x0 + p[0] / 4 * w, p[1] / 6 * h), (x0 + q[0] / 4 * w, q[1] / 6 * h)
            l = math.hypot(d[0] - a[0], d[1] - a[1])
            t = ((d[0] - a[0]) / l, (d[1] - a[1]) / l)
            a, d = (a[0] - t[0] * b * .5, a[1] - t[1] * b * .5), (d[0] + t[0] * b * .5, d[1] + t[1] * b * .5)
            m = max(1, int(l / .3))
            V = []
            for k in range(m + 1):
                s = (a[0] + (d[0] - a[0]) * k / m, a[1] + (d[1] - a[1]) * k / m)
                for e, o in ((-1, -.02), (1, -.02), (1, thick), (-1, thick)):
                    x, y = s[0] - t[1] * b * .5 * e, s[1] + t[0] * b * .5 * e
                    th = mid + x / r                                   # x grows to the reader's right: counter-clockwise seen from above
                    V.append((u + (r + o) * math.cos(th), v + (r + o) * math.sin(th), z + y))
            F = [[k * 4 + e, k * 4 + (e + 1) % 4, (k + 1) * 4 + (e + 1) % 4, (k + 1) * 4 + e] for k in range(m) for e in range(4)] + [[3, 2, 1, 0], [m * 4, m * 4 + 1, m * 4 + 2, m * 4 + 3]]
            S.solid(V, F, col)
