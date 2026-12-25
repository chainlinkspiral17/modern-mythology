# _props/deep_river.py
# ════════════════════════════════════════════════════════════════
# RIVER KIT (draft 1, 2026-12-25): the river country of the Volume 5 prologue
# (the shallows, what lies outside the drowned steamship's windows).
#
#   land_mesh      ground or water over a grid that is fine near the camera and coarse far off
#   lines          the grid's lines: fine from a to b, coarser and coarser outside it
#   cypress        a bald cypress: fluted foot, knees, flat ragged crown, hanging moss
#   reed_clump     thick reeds round a solid heart, so that paint has something to lie on
#   sedge          a low tussock, the same way
#   drift_log      a stranded trunk with its root plate and broken limbs
#   pile, jetty    an old landing stage on piles
#   wood_edge      the edge of a wood: trunks, understorey, crowns, no row of balls
#
# Everything but land_mesh draws into a deep_works Shape `s`; metres, Blender Z-up.
# Nothing that stands free in the air is thinner than 2 cm: thinner things break up when painted.
# ════════════════════════════════════════════════════════════════
import math
import random

import bpy   # type: ignore

from .deep_works import Shape, shade   # noqa: F401

BARK = (.40, .35, .30, 1.)
BARK_WET = (.25, .21, .18, 1.)
NEEDLE = ((.33, .38, .22, 1.), (.38, .42, .25, 1.), (.29, .34, .20, 1.))
MOSS = (.52, .52, .42, 1.)
REED = ((.50, .48, .26, 1.), (.44, .45, .24, 1.), (.56, .50, .30, 1.))
WOOD = (.44, .38, .32, 1.)
PILE = (.31, .26, .22, 1.)
WEED = (.20, .20, .15, 1.)
RUST = (.42, .25, .16, 1.)
DRIFT = (.56, .50, .43, 1.)


def lines(a, b, step, lo, hi, grow=1.35, most=6.):
    """grid lines: every `step` from a to b, then each gap `grow` times the last out to lo and hi"""
    n = max(1, int(round((b - a) / step)))
    mid = [a + (b - a) * i / n for i in range(n + 1)]
    left, right = [], []
    g, x = step, a
    while x > lo + 1e-6:
        g = min(most, g * grow); x = max(lo, x - g); left.append(x)
    g, x = step, b
    while x < hi - 1e-6:
        g = min(most, g * grow); x = min(hi, x + g); right.append(x)
    return left[::-1] + mid + right


def land_mesh(name, xs, ys, height, colour, skirt=0.):
    """one smooth skin over the grid xs by ys: height(x, y), colour(x, y, z) at every corner. skirt: its edges go down that far"""
    X, Y = list(xs), list(ys)
    if skirt:
        X, Y = [X[0]] + X + [X[-1]], [Y[0]] + Y + [Y[-1]]
    nx, ny = len(X), len(Y)
    V, C = [], []
    for j, y in enumerate(Y):
        for i, x in enumerate(X):
            z = height(x, y)
            C.append(colour(x, y, z))
            V.append((x, y, z - skirt if skirt and (i in (0, nx - 1) or j in (0, ny - 1)) else z))
    F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    me = bpy.data.meshes.new(name + "_mesh")
    me.from_pydata(V, [], F)
    me.update()
    layer = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
    flat = []
    for lo in me.loops:
        flat += C[lo.vertex_index]
    layer.data.foreach_set("color", flat)
    me.color_attributes.active_color_name = "Col"
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o["inward"] = 1
    return o


def _moss(s, x, y, z, L, r, seed, col=MOSS):
    """a beard of moss: three or four thick tapering strands grown together at the top"""
    g = random.Random(seed)
    for i in range(3):
        a = 2.1 * i + g.uniform(-.5, .5)
        k = L * g.uniform(.6, 1.)
        ox, oy = math.cos(a) * r * .8, math.sin(a) * r * .8
        s.tube([(x + ox * .4, y + oy * .4, z + .08), (x + ox, y + oy, z - k * .4), (x + ox * 1.15 + g.uniform(-.05, .05), y + oy * 1.15, z - k)], [r, r * .8, .012], shade(col, g.uniform(.85, 1.1)), 5)


def spray(s, c, R, col, along, seed=0):
    """a flat feathery bough: many small tufts laid out like a hand along `along`, and needled ends that hang at its edge"""
    g = random.Random(seed * 13 + 3)
    ca, sa = math.cos(along), math.sin(along)
    s.lump((c[0], c[1], c[2] + .05 * R), R * .40, shade(col, .74), k=.22, noise=.3, seed=seed, n=8, m=4, rough=.12)
    m = 15
    for i in range(m):
        a = i * 2.4 + g.uniform(-.3, .3)
        q = math.sqrt((i + .6) / m)
        u, v = math.cos(a) * q * R * 1.02, math.sin(a) * q * R * .70
        p = (c[0] + ca * u - sa * v, c[1] + sa * u + ca * v, c[2] + R * (.12 - .22 * q * q) + g.uniform(-.05, .05) * R)
        s.lump(p, R * g.uniform(.20, .31), shade(col, g.uniform(.80, 1.24)), k=.46, noise=.35, seed=seed * 7 + i, n=6, m=4, rough=.2)
        if q > .62:
            d = R * g.uniform(.26, .42)
            w = R * .055 + .012
            n = math.hypot(u, v) or 1.
            o = ((ca * u - sa * v) / n, (sa * u + ca * v) / n)
            b = (p[0] + o[0] * d * .55, p[1] + o[1] * d * .55, p[2] - R * .02)
            s.tube([p, b, (p[0] + o[0] * d, p[1] + o[1] * d, p[2] - d * .42)], [w * 1.5, w * 1.7, .012], shade(col, g.uniform(.9, 1.3)), 5)


def cypress(s, x, y, z=0., h=13., r=.42, seed=0, moss=7, knees=6, detail=1, leaf=NEEDLE):
    """a bald cypress. r: the trunk at breast height; the foot is three times that and fluted"""
    g = random.Random(seed * 17 + 5)
    n = 18 if detail else 10
    lean = (g.uniform(-.05, .05), g.uniform(-.05, .05))
    ph = g.uniform(0, 6.28)

    def ring(t):
        zz = -.6 + (h * .93 + .6) * t
        f = math.exp(-max(0., zz + .2) / (.11 * h)) if zz > -.2 else 1.
        q = r * (1. - .78 * max(0., zz) / h) + r * 1.75 * f
        out = []
        for k in range(n):
            a = 2 * math.pi * k / n
            w = q * (1 + .30 * f * math.cos(6 * a + ph) + .04 * math.sin(3 * a + zz))
            out.append((x + lean[0] * max(0, zz) + math.cos(a) * w, y + lean[1] * max(0, zz) + math.sin(a) * w, z + zz))
        return out
    s.loft([ring(t) for t in (0, .05, .09, .14, .20, .30, .45, .62, .80, 1.)], shade(BARK, g.uniform(.85, 1.1)))
    top = lambda t: (x + lean[0] * h * t, y + lean[1] * h * t, z + h * t)
    m = 11 if detail else 6
    for i in range(m):
        t = .50 + .47 * i / (m - 1)
        a = i * 2.4 + g.uniform(-.4, .4)
        L = h * (.30 - .20 * abs(t - .72) / .28 * (1 if t > .72 else .45)) * g.uniform(.8, 1.15)
        p = top(t)
        q = (p[0] + math.cos(a) * L * .55, p[1] + math.sin(a) * L * .55, p[2] + L * .10)
        e = (p[0] + math.cos(a) * L, p[1] + math.sin(a) * L, p[2] + L * .04)
        rr = r * (.42 - .28 * (t - .5) / .47)
        s.tube([p, q, e], [rr, rr * .6, rr * .25], BARK, 6 if detail else 4)
        for j, (c, k) in enumerate(((e, .40), (q, .34)) + ((((q[0] + e[0]) / 2 - math.sin(a) * L * .25, (q[1] + e[1]) / 2 + math.cos(a) * L * .25, q[2] + .15), .28),) * (1 if detail else 0)):
            R, col = L * k, shade(g.choice(leaf), g.uniform(.85, 1.15))
            if detail < 2: s.lump((c[0], c[1], c[2] + .25), R, col, k=.34, noise=.30, seed=seed * 31 + i * 3 + j, n=9 if detail else 7, m=5 if detail else 4, rough=.10)
            else: spray(s, (c[0], c[1], c[2] + .12), R, col, a, seed * 31 + i * 3 + j)
        if moss and i % 2 == 0 and i / 2 < moss:
            _moss(s, q[0], q[1], q[2] - .1, h * g.uniform(.09, .17), .07, seed * 7 + i)
            if detail: _moss(s, (q[0] + e[0]) / 2, (q[1] + e[1]) / 2, q[2] - .1, h * g.uniform(.07, .13), .06, seed * 7 + i + 50)
    if detail < 2: s.lump(top(.99), h * .085, shade(leaf[0], 1.05), k=.7, noise=.3, seed=seed + 3, rough=.1)
    else:
        for i in range(3): p = top(.90 + .05 * i); spray(s, (p[0], p[1], p[2] + .1), h * (.10 - .025 * i), shade(leaf[0], 1.05), i * 2.1, seed + 90 + i)
    for i in range(knees):
        a = g.uniform(0, 6.28)
        d = r * g.uniform(3.2, 6.5)
        k = g.uniform(.25, .75)
        s.lathe([(k * .30, -.35), (k * .24, 0), (k * .15, k * .5), (k * .10, k * .85), (0, k)], shade(BARK, .92), 8, c=(x + math.cos(a) * d, y + math.sin(a) * d, z))


def reed_clump(s, x, y, z, h=1.4, r=.32, seed=0, n=16, cols=REED, heads=True):
    """reeds: a solid ragged heart to two thirds of their height, and broad blades out of it"""
    g = random.Random(seed * 13 + 1)
    c = g.choice(cols)
    m = 9
    s.loft([[(x + math.cos(6.283 * k / m + f) * r * q * (1 + .28 * (k % 2)), y + math.sin(6.283 * k / m + f) * r * q * (1 + .28 * (k % 2)), z + zz * h) for k in range(m)] for f, q, zz in ((0, .80, -.06), (.15, .72, .10), (.4, .46, .30), (.7, .14, .56))], shade(c, .88))
    for i in range(n):
        a = i * 2.4 + g.uniform(-.3, .3)
        q = r * math.sqrt((i + .5) / n)
        k = h * g.uniform(.72, 1.08)
        bend = g.uniform(.10, .38) * h
        w = g.uniform(.024, .038)
        b = (x + math.cos(a) * q * .8, y + math.sin(a) * q * .8)
        u = (-math.sin(a), math.cos(a))
        P = [(b[0], b[1], z - .04), (b[0] + math.cos(a) * bend * .25, b[1] + math.sin(a) * bend * .25, z + k * .55), (b[0] + math.cos(a) * bend, b[1] + math.sin(a) * bend, z + k)]
        rings = []
        for p, ww in zip(P, (w, w * 1.1, .006)):
            rings.append([(p[0] + u[0] * ww, p[1] + u[1] * ww, p[2]), (p[0] + math.cos(a) * ww * .7, p[1] + math.sin(a) * ww * .7, p[2]), (p[0] - u[0] * ww, p[1] - u[1] * ww, p[2])])
        s.loft(rings, shade(c, g.uniform(.85, 1.2)))
        if heads and i % 5 == 2:
            t = P[2]
            s.tube([(t[0], t[1], t[2] - .22 * h * .5), (t[0], t[1], t[2] + .02)], .026, (.36, .26, .17, 1.), 6)


def sedge(s, x, y, z, h=.45, r=.30, seed=0, col=(.52, .50, .28, 1.)):
    reed_clump(s, x, y, z, h, r, seed, n=11, cols=(col, shade(col, .9), shade(col, 1.1)), heads=False)


def drift_log(s, pts, r, seed=0, col=DRIFT, roots=True, limbs=3):
    """a stranded trunk along pts, thick at the first point, where its root plate stands up"""
    g = random.Random(seed)
    N = len(pts)
    R = [r * (1.12 - .5 * i / (N - 1)) for i in range(N)]
    n = 14
    from mathutils import Vector
    P = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, N - 1)] - P[max(i - 1, 0)]).normalized()
        u = t.cross(Vector((0, 0, 1))).normalized()
        w = u.cross(t)
        rings.append([tuple(p + (u * math.cos(6.283 * k / n) + w * math.sin(6.283 * k / n)) * R[i] * (1 + .09 * math.sin(3 * 6.283 * k / n + i * .7) + g.uniform(-.03, .03))) for k in range(n)])
    s.loft(rings, col)
    a = P[0]
    t = (P[0] - P[1]).normalized()
    u = t.cross(Vector((0, 0, 1))).normalized()
    w = u.cross(t)
    if roots:
        s.lump(tuple(a + t * r * .3), r * 1.35, shade(col, .85), k=1., noise=.25, seed=seed, n=12, m=7)
        for i in range(9):
            b = 6.283 * i / 9 + g.uniform(-.2, .2)
            d = u * math.cos(b) + w * math.sin(b)
            L = r * g.uniform(2.2, 4.0)
            if d.z < -.3: L *= .5
            s.tube([tuple(a), tuple(a + t * r * .5 + d * L * .5), tuple(a + t * r * g.uniform(.2, 1.4) + d * L)], [r * .42, r * .24, r * .07], shade(col, g.uniform(.8, 1.05)), 6)
    for i in range(limbs):
        k = 1 + int((N - 2) * (i + .5) / max(1, limbs))
        b = g.uniform(.3, 2.8)
        d = u * math.cos(b) + Vector((0, 0, 1)) * abs(math.sin(b))
        L = r * g.uniform(1.6, 3.4)
        f = (P[min(k + 1, N - 1)] - P[k]).normalized()                      # a limb leans the way the tree grew, bends, and is snapped off
        e = P[k] + d * L * .55 + f * L * .30
        s.tube([tuple(P[k]), tuple(P[k] + d * L * .3 + f * L * .08), tuple(e), tuple(e + d * L * .22 + f * L * .5 + Vector((0, 0, g.uniform(-.05, .12))))], [R[k] * .46, R[k] * .34, R[k] * .24, R[k] * .13], shade(col, .95), 7)


def pile(s, x, y, z0, z1, r=.15, seed=0, water=0., col=PILE):
    """a driven pile: worn and split at the head, dark with weed where the water comes and goes, a collar of shells"""
    g = random.Random(seed)
    lx, ly = g.uniform(-.045, .045), g.uniform(-.045, .045)
    n = 11
    lev = [z0, water - .1, water + .35, water + .62, (z1 + water) / 2 + .4, z1 - .25, z1 - .06, z1]
    lev = sorted(set(round(min(v, z1), 3) for v in lev))
    rings, cols = [], []
    for i, zz in enumerate(lev):
        q = r * (1.08 - .16 * (zz - z0) / max(.1, z1 - z0)) * (.80 if zz >= z1 - .01 else 1.)
        rings.append([(x + lx * (zz - z0) + math.cos(6.283 * k / n) * q * (1 + .07 * math.sin(k * 2.3 + seed)), y + ly * (zz - z0) + math.sin(6.283 * k / n) * q * (1 + .07 * math.sin(k * 2.3 + seed)), zz + (g.uniform(-.05, .05) if zz >= z1 - .01 else 0)) for k in range(n)])
        if i: cols += [WEED if zz <= water + .36 else shade(col, .8) if zz <= water + .63 else col] * n
    s.loft(rings, cols + [shade(col, 1.25)] * 2)
    for i in range(6):
        a = g.uniform(0, 6.283)
        s.lump((x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0, water + g.uniform(.05, .34)), r * g.uniform(.28, .45), shade((.34, .33, .31, 1.), g.uniform(.8, 1.3)), k=.8, noise=.3, seed=seed * 9 + i, n=6, m=4)


def jetty(deck, legs, x0, x1, y, w, top, gone=(), broken_from=None, seed=0, water=0., bay=2.4, bed=-1.8):
    """a landing stage along x from the bank (x0) out to x1: bents of three piles, caps, braces, stringers, boards.
    gone: numbers of boards that are missing. From broken_from on there are only the piles"""
    g = random.Random(seed)
    n = int((x1 - x0) / bay) + 1
    end = broken_from if broken_from is not None else x1
    for i in range(n):
        x = x0 + bay * i
        whole = x <= end + .1
        for j, dy in enumerate((-w / 2 + .15, 0., w / 2 - .15)):
            if not whole and g.random() < .34: continue
            t = top - .14 if whole and j == 1 else top + (g.uniform(.15, .75) if (i + j) % 3 == 0 else -.05) if whole else top - g.uniform(.1, 1.3)
            pile(legs, x + g.uniform(-.05, .05), y + dy, bed, t, .15 + .02 * (j != 1), seed * 100 + i * 3 + j, water)
        if whole:
            for k in (-1, 1):
                legs.box((x + k * .20, y, top - .28), (.12, w + .35, .26), shade(PILE, 1.12), roll=g.uniform(-1.2, 1.2))
                legs.rod((x + k * .29, y + k * (w / 2 - .15), top - .28), (x + k * .25, y + k * (w / 2 - .15), top - .28), .035, RUST, 6)
            legs.bar((x - .2, y - w / 2 + .1, water + .25), (x - .2, y + w / 2 - .1, top - .5), .16, .07, PILE)
            if i % 2: legs.bar((x + .2, y + w / 2 - .1, water + .25), (x + .2, y - w / 2 + .1, top - .5), .16, .07, PILE)
    for dy in (-w / 2 + .22, 0, w / 2 - .22):
        x = x0 - 1.4
        while x < end:
            L = min(4.8, end + .3 - x)
            if L > .5: legs.box((x + L / 2, y + dy + .03 * math.sin(x), top - .05), (L - .03, .11, .20), shade(PILE, g.uniform(1.0, 1.2)), pitch=g.uniform(-.5, .5))
            x += L
    m = int((end - x0 + 1.4) / .235)
    for i in range(m):
        if i in gone: continue
        L = w + g.uniform(-.12, .28)
        x = x0 - 1.4 + i * .235
        c = shade(WOOD, g.uniform(.82, 1.2))
        if i + 1 in gone and g.random() < .6:      # the neighbour of a hole: broken off short, or hanging
            deck.box((x + .1, y - w * .22, top + .075), (.205, L * .5, .055), c, yaw=g.uniform(-4, 4))
        else:
            deck.box((x + .1, y + g.uniform(-.06, .06), top + .075 + g.uniform(0, .012)), (.205, L, .055), c, yaw=g.uniform(-1.6, 1.6), roll=g.uniform(-.6, .6))


def leafy(s, c, r, col, seed=0, k=.75, n=7, sprigs=6):
    """a mass of leaves: lumps heaped on a core and pointed sprigs that break its outline; never a ball, never a stone"""
    g = random.Random(seed * 7 + 11)
    s.lump(c, r * .74, shade(col, .74), k=k, noise=.2, seed=seed, n=7, m=5)
    for i in range(n):
        z = 1. - (i + .5) * 1.5 / n
        a = i * 2.4 + g.uniform(-.4, .4)
        q = math.sqrt(max(0., 1 - z * z))
        d = r * g.uniform(.58, .80)
        s.lump((c[0] + math.cos(a) * q * d, c[1] + math.sin(a) * q * d, c[2] + z * d * k), r * g.uniform(.34, .50), shade(col, g.uniform(.84, 1.18)), k=.72, noise=.3, seed=seed * 19 + i, n=6, m=4, rough=.16)
    for i in range(sprigs):
        a, b = g.uniform(0, 6.283), g.uniform(-.2, 1.3)
        d = (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))
        p = [c[j] + d[j] * r * .80 * (k if j == 2 else 1) for j in range(3)]
        L = r * g.uniform(.32, .52)
        s.tube([tuple(p), (p[0] + d[0] * L * .5, p[1] + d[1] * L * .5, p[2] + d[2] * L * .4 + .02), (p[0] + d[0] * L * 1.1 + g.uniform(-.1, .1) * r, p[1] + d[1] * L * 1.1, p[2] + d[2] * L * .7)], [r * .07, r * .11, r * .01], shade(col, g.uniform(.9, 1.2)), 4)


def wood_edge(s, p, q, h=11., deep=9., z=lambda x, y: 0., seed=0, cols=NEEDLE, fine=True, gap=1.):
    """a wood seen from outside: stems of uneven thickness, a hem of low growth, crowns at different heights with dark between them.
    The wood lies to the left of the way from p to q"""
    g = random.Random(seed)
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
    n = (-d[1], d[0])
    P = lambda u, v: (p[0] + d[0] * u + n[0] * v, p[1] + d[1] * u + n[1] * v)
    m = int(L / (h * .30 * gap))
    for i in range(m):
        u = L * (i + g.uniform(.1, .9)) / m
        v = deep * g.random() ** 1.5
        X, Y = P(u, v)
        zz = z(X, Y)
        k = h * g.uniform(.72, 1.15) * (1 + .15 * v / deep)
        rr = h * .017 * g.uniform(.8, 1.7)
        t = (X + g.uniform(-.06, .06) * k, Y + g.uniform(-.06, .06) * k)
        s.tube([(X, Y, zz - .4), (X, Y, zz + .25), ((X + t[0]) / 2, (Y + t[1]) / 2, zz + k * .45), (t[0], t[1], zz + k * .86)], [rr * 1.9, rr * 1.2, rr, rr * .4], shade(BARK, g.uniform(.6, .9)), 6 if fine else 4)
        c = g.choice(cols)
        for j in range(5 if fine else 3):
            a = j * 2.4 + g.uniform(-.5, .5)
            f = (.0 if j == 0 else .17) * k
            s.lump((t[0] + math.cos(a) * f, t[1] + math.sin(a) * f, zz + k * (.92 - .10 * j)), k * g.uniform(.13, .20), shade(c, g.uniform(.72, 1.08)), k=.66, noise=.3, seed=seed * 97 + i * 5 + j, n=8 if fine else 7, m=5 if fine else 4, rough=.10)
    m = int(L / (h * .16 * gap))
    for i in range(m):                                          # the hem
        u = L * (i + g.random()) / m
        v = g.uniform(-.12, .20) * deep
        X, Y = P(u, v)
        r = h * g.uniform(.07, .15)
        if fine: leafy(s, (X, Y, z(X, Y) + r * .5), r * 1.1, shade(g.choice(cols), g.uniform(.70, .95)), seed * 53 + i, n=6, sprigs=5)
        else: s.lump((X, Y, z(X, Y) + r * .45), r * 1.2, shade(g.choice(cols), g.uniform(.65, .95)), k=.8, noise=.3, seed=seed * 53 + i, n=6, m=4, rough=.12)
    # what closes the view behind the stems: dark growth, low and unbroken, itself lumpy
    m = max(2, int(L / (h * .28)))
    for i in range(m + 1):
        X, Y = P(L * i / m, deep * g.uniform(.85, 1.05))
        s.lump((X, Y, z(X, Y) + h * .20), h * .27, shade(cols[-1], g.uniform(.42, .56)), k=1.35, noise=.22, seed=seed * 71 + i, n=8, m=5)
