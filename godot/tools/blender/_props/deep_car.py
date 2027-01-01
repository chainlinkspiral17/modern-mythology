"""deep_car.py - PARKED CARS THAT READ AS CARS IN CLAY.

DRAFT 1 (2026-12-25). `_props/vehicles.make_car` is a side profile extruded straight across with the glass laid on it: in
pale clay a pickup and a small car came out as the same loaf, and the painter gave each angle another make of car. Here the
body is lofted from sections (the nose and tail draw in, the hood crowns, the flanks swell), the wheel arches are cut, the
wheels have tyres, rims and spokes, the glass sits BEHIND the pillars and the roof, and a pickup has an open bed.

    make_deep_car(prefix, cx, cy, length, col, kind='sedan' | 'suv' | 'pickup', along='X' | '-X' | 'Y' | '-Y' | degrees,
                  z0=0.0, light_bar=False)
One mesh, `<prefix>_Body` (scenes strip cars by `<prefix>_`). About 2,500 triangles.
Draft 2 targets: a hatchback, a van body in the same loft, seats seen through the glass.
"""
import math
import random

from .deep_out import Shape, dim

GLASS = (0.22, 0.25, 0.30, 1.0)
RUBBER = (0.12, 0.12, 0.13, 1.0)
RIM = (0.66, 0.68, 0.70, 1.0)
DARK = (0.09, 0.09, 0.10, 1.0)
CHROME = (0.74, 0.76, 0.78, 1.0)
LAMP = (0.88, 0.88, 0.82, 1.0)
RED = (0.62, 0.12, 0.10, 1.0)

# distances back from the nose, for a body of this length; heights over the ground
KINDS = {
    'sedan': dict(L=4.6, hw=0.90, sill=0.26, r=0.33, axle=(0.92, 3.62), belt=((0, .58), (.10, .70), (.55, .82), (1.30, .93), (2.4, .96), (3.55, 1.00), (4.35, .97), (4.52, .90), (4.6, .74)),
                  glass=((1.18, .93), (1.95, 1.44), (3.05, 1.46), (3.95, 1.00)), roof=1.46, pillars=(2.62, 3.42)),
    'wagon': dict(L=4.9, hw=0.90, sill=0.27, r=0.33, axle=(0.94, 3.72), belt=((0, .60), (.10, .72), (.55, .84), (1.30, .94), (2.4, .97), (3.60, .99), (4.60, .99), (4.84, .96), (4.9, .78)),
                  glass=((1.20, .94), (1.96, 1.44), (4.34, 1.45), (4.74, .99)), roof=1.47, pillars=(2.58, 3.50)),
    'suv': dict(L=4.5, hw=0.92, sill=0.34, r=0.37, axle=(0.90, 3.58), belt=((0, .78), (.08, .95), (.45, 1.03), (1.20, 1.07), (2.4, 1.08), (4.2, 1.10), (4.42, 1.08), (4.5, .92)),
                glass=((1.10, 1.06), (1.72, 1.66), (4.02, 1.70), (4.40, 1.10)), roof=1.72, pillars=(2.36, 3.36)),
    'pickup': dict(L=5.7, hw=0.98, sill=0.44, r=0.41, axle=(1.02, 4.62), belt=((0, .92), (.07, 1.06), (.45, 1.12), (1.42, 1.15), (2.4, 1.16), (3.72, 1.16)),
                   glass=((1.34, 1.13), (2.00, 1.82), (3.52, 1.84), (3.72, 1.18)), roof=1.86, pillars=(2.72,)),
}


def _lerp(tab, x):
    if x <= tab[0][0]: return tab[0][1]
    for (a, p), (b, q) in zip(tab, tab[1:]):
        if x <= b: return p + (q - p) * (x - a) / (b - a)
    return tab[-1][1]


def _loft(S, rings, colour, caps):
    n = len(rings[0])
    V = [p for r in rings for p in r]
    F, C = [], []
    for i in range(len(rings) - 1):
        for j in range(n):
            k = (j + 1) % n
            F.append([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j]); C.append(colour(i, j))
    F += [list(reversed(range(n))), [(len(rings) - 1) * n + j for j in range(n)]]
    C += [caps, caps]
    S.solid(V, F, C)


def _wheel(S, u, v, r, w, sg):
    """tyre, rim, five spokes; sg: which side faces out"""
    T = S.sub(lambda p: (u + p[0], v + sg * p[2], r + p[1]))
    T.lathe(0, 0, -w / 2, [(r * .70, 0), (r * .94, .01), (r, .045), (r, w - .045), (r * .94, w - .005), (r * .74, w), (r * .68, w - .03), (r * .66, w - .10), (0, w - .10)], [RUBBER, RUBBER, RUBBER, RUBBER, RUBBER, RIM, RIM, DARK, DARK], 14)
    for i in range(5):
        a = 2 * math.pi * i / 5 + .3
        c, s = math.cos(a), math.sin(a)
        k = r * .085
        T.prism([(c * r * .10 - s * k, s * r * .10 + c * k), (c * r * .10 + s * k, s * r * .10 - c * k), (c * r * .68 + s * k * 1.5, s * r * .68 - c * k * 1.5), (c * r * .68 - s * k * 1.5, s * r * .68 + c * k * 1.5)], 'z', w / 2 - .075, w / 2 - .025, RIM)
    T.lathe(0, 0, w / 2 - .08, [(r * .19, 0), (r * .19, .06), (r * .10, .075), (0, .075)], RIM, 10)


def make_deep_car(prefix, cx, cy, length, col, *, kind='sedan', along='X', z0=0.0, light_bar=False, plate=True, S=None):
    K = KINDS[kind]
    own = S is None
    a = math.radians({'X': 0.0, 'Y': 90.0, '-X': 180.0, '-Y': -90.0}.get(along, along))
    k = length / K['L']
    half = length / 2
    S = (S or Shape()).at(cx, cy, z0, a).sub(lambda p: (half - p[0] * k, p[1], p[2]))          # p[0]: metres back from the nose
    L, hw, sill, r = K['L'], K['hw'], K['sill'], K['r']
    R = r + 0.075
    trim = dim(col, .62)
    end = L if kind != 'pickup' else 3.76
    # -- the lower body: stations from the nose back, with the arches cut
    us = {0.0, .04, .10, .24, .50, .80, 1.10, 1.45, 1.9, 2.4, 2.9, 3.3, end}
    if kind != 'pickup': us |= {3.9, L - .45, L - .20, L - .09, L - .03}
    st = [(u, sill + (.16 if u < .03 or u > L - .02 else .08 if u < .09 or u > L - .08 else 0)) for u in us]
    for ax in K['axle']:
        if ax > end: continue
        st = [q for q in st if abs(q[0] - ax) > R + .01]
        st += [(ax - R, sill), (ax + R, sill)] + [(ax + R * math.cos(t), r + R * math.sin(t)) for t in [math.pi * i / 10 for i in range(11)]]
    st = sorted(st, key=lambda q: (round(q[0], 5), 0))
    # at an arch's edge the sill comes first on the way in and last on the way out
    out = []
    for i, q in enumerate(st):
        out.append(q)
    for ax in K['axle']:
        for u, first in ((ax - R, True), (ax + R, False)):
            ij = [i for i, q in enumerate(out) if abs(q[0] - u) < 1e-6]
            if len(ij) == 2: out[ij[0]], out[ij[1]] = sorted((out[ij[0]], out[ij[1]]), key=lambda q: q[1] if first else -q[1])
    rings = []
    for u, zb in out:
        f, b = min(1.0, u / .55), min(1.0, max(0.0, (L - u) / .5))
        w = hw * (.80 + .20 * math.sin(f * math.pi / 2)) * ((.86 + .14 * math.sin(b * math.pi / 2)) if kind != 'pickup' else 1.0)
        zt = _lerp(K['belt'], u)
        zb = min(zb, zt - .10)
        zm = max(zb + .02, min(.66 + (sill - .26), zt - .08))
        crown = .045 if u < K['glass'][0][0] or kind != 'pickup' and u > K['glass'][3][0] else .0
        side = [(w - .05, zb), (w - .005, zb + (zm - zb) * .25), (w, zm), (w - .012, zm + (zt - .05 - zm) * .55), (w - .035, zt - .045), (w - .10, zt), (w * .45, zt + crown)]
        rings.append([(u, v, z) for v, z in side] + [(u, -v, z) for v, z in reversed(side)])
    n = len(rings[0])
    _loft(S, rings, lambda i, j: DARK if j == n - 1 else dim(col, .9) if j in (0, n - 2) else col, col)
    # what shows under and inside the arches
    S.box(.30, end - .25, -hw + .26, hw - .26, sill - .05, .74, DARK)
    for ax in K['axle']:
        for sg in (-1, 1):
            _wheel(S, ax, sg * (hw - .115), r, .225, sg)
            for i in range(8):                                         # the arch's lip
                t0, t1 = math.pi * i / 8, math.pi * (i + 1) / 8
                P = [(ax + (R + d) * math.cos(t), r + (R + d) * math.sin(t)) for d, t in ((-.004, t0), (.045, t0), (.045, t1), (-.004, t1))]
                S.sub(lambda p: (p[0], p[2], p[1])).prism([(x, z) for x, z in P], 'z', sg * (hw - .05), sg * (hw + .022), trim)
    # -- the glasshouse: dark glass set in, then the roof and the pillars standing proud of it
    (g0, h0), (g1, h1), (g2, h2), (g3, h3) = K['glass']
    b_, t_ = hw - .125, hw - .27                                       # half widths at the belt and at the roof
    wb = lambda z: b_ + (t_ - b_) * (z - h0) / (K['roof'] - h0)
    d = .030
    core = [(g0 + .02, h0 - .03), (g1 + d, h1 - .02), (g2 - d, h2 - .02), (g3 - .02, h3 - .03)]
    V = [(u, sg * (wb(z) - d), z) for sg in (-1, 1) for u, z in core]
    S.solid(V, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], GLASS)
    rz = K['roof']
    rows = [(g1 - .05, h1 - .035, .05), (g1 + .04, h1 + .015, .02), (g1 + .35, rz - .01, 0.0), ((g1 + g2) / 2, rz, 0.0), (g2 - .30, rz - .01, 0.0), (g2 - .03, h2 + .012, .02), (g2 + .05, h2 - .035, .05)]
    ring = lambda u, z, q: [(u, t_ + .02 - q, z - .05), (u, t_ + .008 - q, z - .008), (u, t_ - .12, z + .022), (u, 0.0, z + .034), (u, -t_ + .12, z + .022), (u, -t_ - .008 + q, z - .008), (u, -t_ - .02 + q, z - .05)]
    _loft(S, [ring(*q) for q in rows], lambda i, j: col, col)

    def post(ub, zb, ut, zt, wide_b, wide_t, c=col):                  # a pillar between belt and roof, along the glass's slant
        for sg in (-1, 1):
            P = [(ub - wide_b / 2, sg * wb(zb), zb), (ub + wide_b / 2, sg * wb(zb), zb), (ut + wide_t / 2, sg * wb(zt), zt), (ut - wide_t / 2, sg * wb(zt), zt)]
            V = [(x, y + sg * .006, z) for x, y, z in P] + [(x, y - sg * .055, z) for x, y, z in P]
            S.solid(V, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], c)
    zt = rz - .03
    post(g0 + .06, h0 - .02, g1 + .06, h1 - .01, .11, .08)
    post(g3 - (.16 if kind != 'pickup' else .07), h3 - .02, g2 - .08, h2 - .01, .30 if kind == 'sedan' else .17, .12)
    for u in K['pillars']: post(u, _lerp(K['belt'], u) - .02, u + .02, zt, .085, .07, trim)
    for sg in (-1, 1): S.box(g0 + .10, g3 - .08, sg * (b_ - .03), sg * (b_ + .02), _lerp(K['belt'], (g0 + g3) / 2) - .015, _lerp(K['belt'], (g0 + g3) / 2) + .018, trim)
    # -- doors, handles, mirrors, lamps, bumpers
    seams = [g0 + .12, K['pillars'][0] + .02] + ([K['pillars'][1] - .02] if len(K['pillars']) > 1 else [end - .10])
    zm = .66 + (sill - .26)
    for sg in (-1, 1):
        for u in seams: S.box(u - .009, u + .009, sg * (hw - .06), sg * (hw + .004), sill + .10, _lerp(K['belt'], u) - .05, DARK)
        for u in seams[1:]: S.box(u - .26, u - .10, sg * (hw - .03), sg * (hw + .030), zm + .13, zm + .165, trim)
        S.box(seams[0], seams[-1], sg * (hw - .05), sg * (hw + .012), sill + .02, sill + .10, trim)
        S.box(g0 + .30, g0 + .36, sg * (b_ - .02), sg * (hw + .10), h0 + .05, h0 + .09, trim)
        S.at(g0 + .33, sg * (hw + .15), h0 + .11).blob((0, 0, 0), (.065, .115, .085), col, random.Random(3), 0.0, 1)
        zl = _lerp(K['belt'], .10)
        S.box(-.012, .16, sg * (hw * .50), sg * (hw * .83), zl - .17, zl - .035, LAMP)
        if kind != 'pickup':
            zl = _lerp(K['belt'], L - .10)
            S.box(L - .13, L + .010, sg * (hw * .56), sg * (hw * .87), zl - .20, zl - .03, RED)
    zl = _lerp(K['belt'], .10)
    S.box(-.018, .10, -hw * .44, hw * .44, zl - .19, zl - .04, DARK)
    for i in range(3): S.box(-.032, .02, -hw * .42, hw * .42, zl - .17 + i * .048, zl - .148 + i * .048, CHROME)
    big = kind == 'pickup'
    for u0, u1 in ((-.075, .16),) + (() if big else ((L - .16, L + .075),)):
        S.box(u0, u1, -hw * .84, hw * .84, sill + .06, sill + .24, CHROME if big else dim(col, .86))
    if plate: S.box(-.09, -.07, -.16, .16, sill + .08, sill + .20, LAMP)
    if kind != 'pickup':
        S.box(L - .02, L + .012, -.17, .17, _lerp(K['belt'], L - .1) - .24, _lerp(K['belt'], L - .1) - .11, LAMP)
        S.box(L + .02, L + .09, hw * .45, hw * .55, sill - .03, sill + .04, CHROME)
    if kind in ('suv', 'wagon'):
        for sg in (-1, 1): S.tube([(g1 + .30, sg * (t_ - .10), rz + .02), (g1 + .40, sg * (t_ - .10), rz + .085), (g2 - .40, sg * (t_ - .10), rz + .085), (g2 - .30, sg * (t_ - .10), rz + .02)], .020, trim, 5)
        S.box(L - .30, L - .06, -t_ + .05, t_ - .05, rz + .00, rz + .035, col)                                         # the lip over the tailgate
        S.box(L - .06, L + .012, -hw * .5, hw * .5, 1.00, 1.035, trim)
    if big:
        b0, b1, zr, zf = 3.86, L - .05, 1.13, .80
        ax = K['axle'][1]
        arch = [(ax + R * math.cos(t), r + R * math.sin(t)) for t in [math.pi * i / 10 for i in range(11)]]
        for sg in (-1, 1):
            poly = [(b0, sill), (ax - R, sill)] + list(reversed(arch)) + [(ax + R, sill), (b1, sill + .04), (b1, zr), (b0, zr)]
            S.prism(poly, 'v', sg * (hw - .07), sg * hw, col)
            S.box(b0, b1, sg * (hw - .09), sg * (hw + .012), zr, zr + .05, trim)
            S.box(ax - R - .10, ax + R + .10, sg * (hw - .30), sg * (hw - .06), zf, zf + .16, DARK)                      # the tubs
            S.box(b1 - .10, b1 + .012, sg * (hw - .15), sg * (hw + .005), zr - .34, zr - .06, RED)
        S.box(b0, b1, -hw + .06, hw - .06, zf - .06, zf, dim(col, .55))
        for i in range(7): S.box(b0 + .05, b1 - .05, -hw + .20 + i * .26, -hw + .24 + i * .26, zf, zf + .02, dim(col, .45))
        S.box(b0, b0 + .06, -hw + .06, hw - .06, sill, zr + .02, col)
        S.box(b1 - .06, b1, -hw + .15, hw - .15, .62, zr + .03, col)
        S.box(b1, b1 + .02, -hw + .28, hw - .28, .74, 1.00, dim(col, .9))
        S.box(b1, b1 + .035, -.13, .13, 1.03, 1.08, trim)
        S.box(b1 + .02, L + .14, -hw * .90, hw * .90, .50, .68, CHROME)
        S.box(L + .02, L + .10, -.16, .16, .70, .80, LAMP)
        S.box(b0 + .2, b1 - .1, -.45, .45, .40, .74, DARK)
        S.tube([(b1 - .3, hw * .5, .42), (L + .10, hw * .5, .40)], .035, CHROME, 6)
    if light_bar:
        u = (g1 + g2) / 2 - .15
        S.box(u - .14, u + .14, -.58, .58, rz + .03, rz + .07, DARK)
        S.box(u - .13, u + .13, .06, .56, rz + .07, rz + .17, (.72, .14, .12, 1.))
        S.box(u - .13, u + .13, -.56, -.06, rz + .07, rz + .17, (.16, .26, .72, 1.))
        S.box(u - .13, u + .13, -.05, .05, rz + .07, rz + .15, CHROME)
        for sg in (-1, 1): S.box(-.14, -.05, sg * .30 - .025, sg * .30 + .025, sill + .05, .92, DARK)                   # the push bar
        S.box(-.14, -.08, -.42, .42, .78, .84, DARK)
    if own: S.emit(prefix + '_Body')
