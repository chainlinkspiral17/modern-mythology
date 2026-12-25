"""deep_ranch.py - THE RANCH HOUSES OF MEADOWLARK CIRCLE, AS THE PAINTINGS HAVE THEM.

DRAFT 1 (2026-12-25). The street was painted from sixteen angles over a simple set: ten-metre boxes under one gable
(`buildings.make_ranch_house`), and boxes behind them (`splat/land_b.py`, Kit.ranch). The paintings turned the boxes into brick
ranch houses with clapboard gables, a porch on two square posts, a brick chimney, slate-grey shingles. The paint is laid on this
shape, so every OUTLINE here is the simple one's (body, eave, ridge, porch roof, posts, chimney: same metres), and what lies
inside an outline is shallow: a window is a hand's breadth deep, a door less, so that paint from two angles meets on it.

    make_ranch(name, cx, cy, front, wins=[(u0, u1, z0, z1)], ...)    one mesh; u to the right as you look at the front
    crowns(), make_hull_tree(S, *crown)                              the yard trees, their crowns cut to the paintings (tools/splat/crowns.py)
    make_lawn, make_bush, make_woods, make_cobra_lamp                likewise few, even, smooth faces: the paint has the detail
Draft 2 targets: brick returns at the openings, a real garage behind the door, gutters with a joint; the porch lamp as its own part.
"""
import json
import math
import os
import random

from . import deep_out as O
from .deep_out import Shape, dim, _house_frame, _gable_wall

BRICK = (0.62, 0.55, 0.49, 1.0)
SIDING = (0.68, 0.65, 0.58, 1.0)
TRIM = (0.84, 0.80, 0.71, 1.0)
SLATE = (0.27, 0.28, 0.31, 1.0)
WARM = (0.98, 0.80, 0.50, 1.0)
DARK_PANE = (0.26, 0.29, 0.34, 1.0)
DOOR = (0.30, 0.32, 0.30, 1.0)
SHUTTER = (0.40, 0.37, 0.33, 1.0)


def _pane(F, u0, u1, z0, z1, lit, bars, detail):
    """a window in the wall frame F (a along, o out, z): casing, sash, bars, and close behind them curtains and the lit room"""
    back = WARM if lit else DARK_PANE
    cur = O.CURTAIN_LIT if lit else O.CURTAIN
    d = .16
    side = dim(TRIM, .86)
    F.sheet([(u0, 0, z0), (u0, -d, z0), (u0, -d, z1), (u0, 0, z1)], [[0, 1, 2, 3]], side, (1, 0, 0))
    F.sheet([(u1, 0, z0), (u1, -d, z0), (u1, -d, z1), (u1, 0, z1)], [[0, 1, 2, 3]], side, (-1, 0, 0))
    F.sheet([(u0, 0, z0), (u1, 0, z0), (u1, -d, z0), (u0, -d, z0)], [[0, 1, 2, 3]], side, (0, 0, 1))
    F.sheet([(u0, 0, z1), (u1, 0, z1), (u1, -d, z1), (u0, -d, z1)], [[0, 1, 2, 3]], side, (0, 0, -1))
    w = u1 - u0
    F.sheet([(u0, -d, z0), (u1, -d, z0), (u1, -d, z1), (u0, -d, z1)], [[0, 1, 2, 3]], back, (0, 1, 0))
    if not detail: return
    for sg in (-1, 1):                                                # curtains drawn to the sides, in shallow folds
        x0, n = (u0 if sg < 0 else u1), 6
        pts = [(x0 - sg * w * .27 * i / n, -.135 + (.012 if i % 2 else -.012)) for i in range(n + 1)]
        V = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]
        F.sheet(V, [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)], [cur if i % 2 else dim(cur, .88) for i in range(n)], (0, 1, 0))
    f = .05
    for a, b, p, q in ((u0, u0 + f, z0, z1), (u1 - f, u1, z0, z1), (u0 + f, u1 - f, z0, z0 + f), (u0 + f, u1 - f, z1 - f, z1)): F.box(a, b, -.11, -.05, p, q, TRIM, skip=('-v',))
    zm = (z0 + z1) / 2
    F.box(u0 + f, u1 - f, -.11, -.055, zm - .025, zm + .025, TRIM, skip=('-v', '-u', '+u'))
    for k in bars: F.box(u0 + w * k - .022, u0 + w * k + .022, -.11, -.055, z0 + f, z1 - f, TRIM, skip=('-v', '-z', '+z'))
    t = .07
    for a, b, p, q in ((u0 - t, u0, z0 - .02, z1 + t), (u1, u1 + t, z0 - .02, z1 + t), (u0, u1, z1, z1 + t)): F.box(a, b, -.01, .025, p, q, TRIM, skip=('-v',))
    F.box(u0 - t - .02, u1 + t + .02, -.02, .06, z0 - .07, z0, TRIM)


def _holed_wall(F, a0, a1, z0, z1, holes, col):
    """a plain wall with holes [(u0, u1, z0, z1)]"""
    zs = sorted({z0, z1} | {min(z1, max(z0, z)) for h in holes for z in h[2:4]})
    for z, y in zip(zs, zs[1:]):
        cut = sorted((h[0], h[1]) for h in holes if h[2] < y - 1e-4 and h[3] > z + 1e-4)
        x = a0
        for p, q in cut + [(a1, a1)]:
            if p > x + 1e-4: F.sheet([(x, 0, z), (p, 0, z), (p, 0, y), (x, 0, y)], [[0, 1, 2, 3]], col, (0, 1, 0))
            x = max(x, q)


def _roof(S, u0, u1, hv, plate, col, detail):
    """one gable in the house frame (u along the ridge, v out, z), on the simple set's profile and the paintings' eave: shingles from
    plate + .02 at v = hv + .55 up to plate + 2.24 at the ridge, a gutter .14 high whose foot is .12 under the plate, the soffit just over it"""
    xe, hi, lo = hv + .55, plate + 2.24, plate + .02
    p = (hi - lo) / xe
    n = {0: 1, 1: 7}.get(detail, 11)
    for sg in (-1, 1):
        poly, side = [(0.0, hi - .22), (sg * hv, lo - .06), (sg * xe, lo - .10)], [dim(TRIM, .86), dim(TRIM, .92), TRIM]
        for k in range(n):
            a, b = xe * (1 - k / n), xe * (1 - (k + 1) / n)
            z = lambda x: lo + (xe - x) * p
            poly += [(sg * a, z(a) + (.022 if detail else 0)), (sg * b, z(b))]
            side += [dim(col, .95 + .10 * ((k * 7) % 3) / 2), dim(col, .74)]
        S.prism(poly, 'u', u0, u1, col, side=side, ends=TRIM)
        if detail:
            S.box(u0, u1, sg * (xe - .01), sg * (xe + .075), plate - .12, plate + .02, TRIM)
            for u, d in ((u0, -1), (u1, 1)): S.prism([(0, hi + .015), (sg * (xe + .02), lo + .015), (sg * (xe + .02), lo - .17), (0, hi - .20)], 'u', u, u + d * .035, TRIM)
    S.prism([(-.15, hi - .045), (0, hi + .02), (.15, hi - .045), (.15, hi), (0, hi + .06), (-.15, hi)], 'u', u0 - .01, u1 + .01, dim(col, .78))


def make_ranch(name, cx, cy, front="-Y", *, w=10.0, d=8.0, plate=2.92, wins=(), backs=(), door=None, garage=None, lamps=(), shutters=(), posts=None, porch=None, chimney=3.0, side_lite=None,
               brick=BRICK, siding=SIDING, roof=SLATE, lit=True, detail=2, z0=0.0, cross=None, step=True, S=None, pipes=True, side_brick=True, tall=False):
    """w x d walls up to `plate`, one gable with its ridge along the front (eaves .55, rakes .45, ridge 2.24 over the plate).
    wins / backs: (u0, u1, z0, z1[, lit]) front and back. door, garage, side_lite: (u0, u1). lamps: u. posts: (u, u) with the porch's
    roof at porch = (u0, u1). cross: (u0, u1, apex) a small gable in the front roof. Its frame is deep_out._house_frame(cx, cy, z0, front)."""
    own = S is None
    S0 = S or Shape()
    S = S0.sub(_house_frame(cx, cy, z0, front))
    hu, hv = w / 2, d / 2
    WF = S.sub(lambda q: (q[0], hv + q[1], q[2])); WB = S.sub(lambda q: (-q[0], -hv - q[1], q[2]))
    WL = S.sub(lambda q: (-hu - q[1], q[0], q[2])); WR = S.sub(lambda q: (hu + q[1], -q[0], q[2]))
    H, p, t, e = plate + .10, .488, .14, .55                             # the walls run up into the roof's thickness
    S.box(-hu - .06, hu + .06, -hv - .06, hv + .06, -.3, .12, O.CONCRETE, skip=('-z',))
    holes = [(q[0], q[1], q[2], q[3]) for q in wins]
    if door: holes.append((door[0], door[1], .24, 2.16))
    if side_lite: holes.append((side_lite[0], side_lite[1], .50, 2.10))
    if garage: holes.append((garage[0], garage[1], .10, 2.24))
    _holed_wall(WF, -hu, hu, .1, H, holes, brick)
    _holed_wall(WB, -hu, hu, .1, H, [q[:4] for q in backs], siding)
    for F in (WL, WR):
        if tall or not side_brick: _holed_wall(F, -hv, hv, .1, H, [], siding)
        else:
            _holed_wall(F, -hv, hv, .1, plate - .14, [], brick)
            _holed_wall(F.sub(lambda q: (q[0], q[1] + .02, q[2])), -hv, hv, plate - .14, H, [], siding)
            F.box(-hv, hv, 0, .05, plate - .18, plate - .10, TRIM, skip=('-v',))
    _roof(S, -hu - .45, hu + .45, hv, plate, roof, detail)
    for F in (WL, WR): _gable_wall(F.sub(lambda q: (q[0], q[1] + .02, q[2])), hv, H, p, 'siding' if detail else 'flat', siding, min(detail, 1))
    ridge = H + hv * p + t
    # the chimney, brick, with its two courses and the pot
    if chimney is not None:
        a, b = chimney, -1.2 * d / 8
        S.box(a - .35, a + .35, b - .35, b + .35, plate, ridge + 1.10, dim(brick, 1.06)); S.box(a - .42, a + .42, b - .42, b + .42, ridge + .92, ridge + 1.06, dim(brick, .9))
        S.box(a - .39, a + .39, b - .39, b + .39, ridge + 1.10, ridge + 1.17, O.CONCRETE)
        if detail: S.cyl(a, b, ridge + 1.17, ridge + 1.36, .12, (.45, .30, .24, 1.), 8)
    for q in wins: _pane(WF, *q[:4], q[4] if len(q) > 4 and q[4] is not None else lit, q[5] if len(q) > 5 else (.5,), detail)
    for q in backs: _pane(WB, *q[:4], q[4] if len(q) > 4 and q[4] is not None else lit, (.5,), detail)
    if side_lite: _pane(WF, side_lite[0], side_lite[1], .50, 2.10, False, (), detail)
    for a, b in shutters:
        z_ = [q for q in wins if q[0] - .8 < a < q[1] + .8] or [(0, 0, .95, 2.25)]
        WF.box(a, b, 0, .035, z_[0][2] - .02, z_[0][3] + .05, SHUTTER, skip=('-v',))
        for k in range(1, 9 if detail > 1 else 0):
            z = z_[0][2] + (z_[0][3] - z_[0][2]) * k / 9
            WF.box(a + .04, b - .04, .03, .045, z - .02, z + .02, dim(SHUTTER, .8), skip=('-v',))
    if door:
        a, b = door
        WF.box(a, b, -.08, -.045, .24, 2.16, DOOR)
        if detail:
            m = (a + b) / 2
            for s in (-1, 1):
                for z, y in ((.36, .92), (1.02, 1.40)): WF.box(m + s * (b - a) * .23 - (b - a) * .16, m + s * (b - a) * .23 + (b - a) * .16, -.05, -.03, z, y, dim(DOOR, 1.2), skip=('-v',))
            WF.box(a + .10, b - .10, -.05, -.035, 1.55, 2.02, WARM if lit else DARK_PANE, skip=('-v',)); WF.box(m - .012, m + .012, -.045, -.025, 1.55, 2.02, DOOR, skip=('-v',))
            WF.box(b - .10, b - .05, -.05, .01, 1.08, 1.20, (.74, .62, .36, 1.))
        for q in ((a - .07, a, .24, 2.23), (b, b + .07, .24, 2.23), (a, b, 2.16, 2.23)): WF.box(q[0], q[1], -.08, .025, q[2], q[3], TRIM)
    if garage:
        a, b = garage
        WF.box(a, b, -.09, -.05, .02, 2.24, dim(TRIM, .92))
        for r in range(4):
            for i in range(3 if detail else 0): WF.box(a + (b - a) * (i + .10) / 3, a + (b - a) * (i + .90) / 3, -.055, -.038, .12 + r * .535, .52 + r * .535, dim(TRIM, .84), skip=('-v',))
        for q in ((a - .09, a, .02, 2.34), (b, b + .09, .02, 2.34), (a, b, 2.24, 2.34)): WF.box(q[0], q[1], -.09, .025, q[2], q[3], TRIM)
    for a in lamps:                                                     # a coach lamp close on the wall
        WF.box(a - .045, a + .045, 0, .03, 1.94, 2.16, O.IRON); WF.lathe(a, .075, 1.92, [(.03, 0), (.045, .02), (.062, .20), (.07, .22), (.02, .30), (0, .31)], [O.IRON, WARM if lit else (.8, .78, .7, 1.), O.IRON, O.IRON, O.IRON], 6)
    if posts:
        a, b = posts
        q0, q1 = porch or (a - .25, b + .25)
        S.box(a - .06, b + .06, hv, hv + 1.85, -.2, .24, O.CONCRETE, skip=('-z',))
        if step: S.box((a + b) / 2 - .70, (a + b) / 2 + .70, hv + 1.85, hv + 2.20, -.2, .12, O.CONCRETE, skip=('-z',))
        S.box(q0, q1, hv - .02, hv + 2.10, 2.57, 2.70, dim(roof, .95)); S.box(q0 - .01, q1 + .01, hv + 2.04, hv + 2.115, 2.56, 2.71, TRIM)
        for u in (q0, q1): S.box(u - .015, u + .015, hv, hv + 2.10, 2.56, 2.71, TRIM)
        for u in (a, b):
            v = hv + 1.75
            S.box(u - .072, u + .072, v - .072, v + .072, .24, 2.57, TRIM); S.box(u - .10, u + .10, v - .10, v + .10, .24, .40, TRIM); S.box(u - .09, u + .09, v - .09, v + .09, 2.46, 2.57, TRIM)
    if cross:
        a, b, top = cross
        m, half = (a + b) / 2, (b - a) / 2
        q = (top - .12 - (H - e * p)) / half
        vf = hv + e - .06
        n = S.sub(lambda c: (m + c[0], c[1], c[2]))
        back = hv - (top - H) / p
        for s in (-1, 1): n.prism([(0, top - .12), (0, top), (s * (half + .1), H - e * p + .10), (s * (half + .1), H - e * p - .02)], 'v', back, vf + .10, roof, ends=TRIM)
        n.sheet([(-half, vf - .03, H - e * p), (half, vf - .03, H - e * p), (0, vf - .03, top - .10)], [[0, 1, 2]], siding, (0, 1, 0)); n.box(-.16, .16, vf - .03, vf + .01, H + .12, H + .50, dim(TRIM, .85), skip=('-v',))
    if pipes and detail:
        for s in (-1, 1): S.tube([(s * (hu + .40), hv + e + .02, plate - .10), (s * (hu + .40), hv + .14, plate - .36), (s * (hu + .40), hv + .10, plate - .50), (s * (hu + .40), hv + .10, .02)], .038, TRIM, 6)
    if own: S0.emit(name)


def crowns(name="deep_ranch_crowns"):
    """the crowns measured off the paintings (tools/splat/crowns.py) as a table: [x, y, height, rings, limb ends], a ring being [its height, its middle x, y,
    then how far the leaves reach in 20 directions], all in centimetres. Here they become a skin: points and triangles"""
    out = []
    for x, y, h, rings, limbs in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".json"))):
        n = len(rings[0]) - 3
        V = [((r[1] + d * math.cos(6.28318531 * k / n)) / 100, (r[2] + d * math.sin(6.28318531 * k / n)) / 100, r[0] / 100) for r in rings for k, d in enumerate(r[3:])]
        F = [f for i in range(len(rings) - 1) for k in range(n) for a, b in [(i * n + k, i * n + (k + 1) % n)] for f in ((a, b + n, b), (a, a + n, b + n))]
        for r, o, turn in ((rings[0], 0, True), (rings[-1], (len(rings) - 1) * n, False)):
            V.append((r[1] / 100, r[2] / 100, r[0] / 100 + (-.12 if turn else .12)))
            F += [(len(V) - 1, o + k, o + (k + 1) % n) if turn else (len(V) - 1, o + (k + 1) % n, o + k) for k in range(n)]
        out.append((x, y, h, V, F, limbs))
    return out


def make_hull_tree(S, x, y, h, V, F, limbs, *, seed=1):
    """a yard tree: a trunk and a limb to each limb end inside a crown that is one smooth hull (its outline is the paintings')"""
    rnd = random.Random(seed)
    T = S.at(x, y, 0.0)
    low = min(p[2] for p in V)
    tr = .16 * (h / 9) + .02
    fork = max(1.0, low * .80)
    T.tube([(0, 0, -.2), (0, 0, .05), (.03, .02, fork * .5), (0, 0, fork)], [tr * 1.7, tr * 1.3, tr, tr * .92], O.BARK, 7)
    for q in limbs: T.tube([(0, 0, fork - .05), (q[0] * .45, q[1] * .45, fork + (q[2] - fork) * .55), tuple(q)], [tr * .62, tr * .42, tr * .2], O.BARK, 5)
    T.solid([tuple(p) for p in V], F, rnd.choice(O.LEAF), smooth=True)


def make_woods(S, p, q, h, *, deep=9.0, seed=1, cols=((0.26, 0.33, 0.24, 1.0), (0.23, 0.29, 0.22, 1.0)), step=2.0):
    """the woods as a ribbon from p to q: a front that bulges crown by crown and a ragged top that falls away behind, to the LEFT of the
    way from p to q. One skin: heaps of balls took the paint in ten thousand scraps"""
    rnd = random.Random(seed)
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    T = S.at(p[0], p[1], 0.0, math.atan2(q[1] - p[1], q[0] - p[0]))
    n = int(L / step)
    C, u = [], -h * .3                                                     # crowns: middle, half width, height
    while u < L + h * .4:
        r = h * rnd.uniform(.34, .60)
        C.append((u + r * .7, r, h * rnd.uniform(.70, 1.06)))
        u += r * rnd.uniform(1.05, 1.5)
    V = []
    for i in range(n + 1):
        u = L * i / n
        top = .52 * h
        for m, r, k in C:
            d = abs(u - m) / r
            if d < 1: top = max(top, k * (.62 + .38 * math.sqrt(1 - d * d)))
        b = deep * .32 * (top / h - .5) + rnd.uniform(-.25, .25)
        V += [(u, deep * .30 - b * .2, -.3), (u, deep * .18 - b, top * .30), (u, deep * .20 - b, top * .62), (u, deep * .38 - b * .5, top * .88), (u, deep * .62, top), (u, deep * 1.1, top * .80), (u, deep * 1.3, -.3)]
    m = 7
    T.solid(V, [[i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1] for i in range(n) for j in range(m - 1)], [cols[(i // 5 + j) % 2] for i in range(n) for j in range(m - 1)], smooth=True)


def make_bush(S, x, y, r, h, *, z0=0.0, seed=1, flowers=0, deep=None):
    """a round garden bush in a few smooth lumps: the paint has the leaves, facets would break them up"""
    rnd = random.Random(seed)
    k = (deep or r) / r
    T = S.sub(lambda p: (x + p[0], y + p[1] * k, z0 + p[2]))
    c = rnd.choice(O.LEAF)
    T.blob((0, 0, h * .50), (r * .90, r * .90, h * .50), c, rnd, .05, 2, flat_below=-.04)
    for i in range(6):
        a, m = i * 1.047 + rnd.uniform(-.2, .2), r * rnd.uniform(.34, .46)
        T.blob((math.cos(a) * r * .56, math.sin(a) * r * .56, h * rnd.uniform(.40, .74)), (m, m, m * .9), dim(c, rnd.uniform(.94, 1.08)), rnd, .07, 1, flat_below=-.04)
    for _ in range(flowers):
        a, q = rnd.uniform(0, 6.28), rnd.uniform(.3, .8) * r
        T.blob((math.cos(a) * q, math.sin(a) * q, h * (1.0 - .42 * (q / r) ** 2)), .05, (0.80, 0.42, 0.48, 1.0), rnd, .1, 0)


def make_lawn(name, near, far, top, col, *, cell=2.0, down=.11):
    """a lawn from its cut edge at the walk (near) to the wall or the fence (far), in even cells: long slivers take the paint in streaks"""
    S = Shape()
    n = len(near)
    L = max(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(near, far))
    m = max(1, int(round(L / cell)))
    V = [(p[0] + (q[0] - p[0]) * j / m, p[1] + (q[1] - p[1]) * j / m, top) for p, q in zip(near, far) for j in range(m + 1)]
    S.sheet(V, [[i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1] for i in range(n - 1) for j in range(m)], col, (0, 0, 1))
    for line, w in ((near, 1), (far, -1)):
        for i, (p, q) in enumerate(zip(line, line[1:])):
            o = (near[i][0] - far[i][0], near[i][1] - far[i][1], 0)
            S.sheet([(p[0], p[1], top), (q[0], q[1], top), (q[0], q[1], top - down), (p[0], p[1], top - down)], [[0, 1, 2, 3]], dim(col, .8), (o[0] * w, o[1] * w, 0))
    S.emit(name)


def make_cobra_lamp(name, x, y, *, S=None, col=(0.20, 0.20, 0.22, 1.0)):
    """the street's lamp where the simple one stood: a tapered pole on a flared foot, the arm a metre toward the street, a cobra head"""
    own = S is None
    S = (S or Shape()).at(x, y)
    S.lathe(0, 0, 0, [(.17, -.1), (.17, .10), (.13, .15), (.105, .22), (.095, 3.0), (.07, 5.86), (.085, 5.88), (.085, 5.94), (0, 5.98)], col, 10)
    S.tube([(0, 0, 5.80), (0, .30, 6.00), (0, .65, 6.06), (0, 1.02, 6.02)], .042, col, 6)
    T = S.at(0, 1.2, 5.95).sub(lambda p: (p[1], p[0], p[2]))
    T.prism([(-.30, -.09), (.30, -.05), (.35, .02), (.28, .07), (.05, .11), (-.30, .08)], 'v', -.17, .17, dim(col, 1.2))
    T.blob((.04, 0, -.08), (.23, .13, .055), O.GLASS_LIT, random.Random(2), 0.0, 1)
    if own: S.emit(name)
