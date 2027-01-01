"""THE RUIN KIT: a town half taken by a sinkhole. Land cut along any line and the real pit under it, walls broken along their tops with brick-stepped
edges, heaps, slabs of street, a dead overpass, bare trees. Used by build_graustark_ruins (Vol 5 ch 9, 17, 20, 21).
Blender metres, z up. f(x, y) is always "how far outside the void": > 0 there is land, < 0 there is none."""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.deep_works import Shape, shade, lerp
from _props.deep_desert import noise, fbm, smooth

CONC, CONC2, BRICK, BRICK2, RUST = (.56, .54, .50, 1), (.44, .43, .42, 1), (.46, .26, .20, 1), (.58, .40, .30, 1), (.36, .19, .12, 1)
ASPH, MUD, GRASS, LIME, CHAR = (.25, .25, .26, 1), (.34, .29, .24, 1), (.42, .40, .25, 1), (.74, .70, .60, 1), (.16, .14, .14, 1)
WOOD, SKYB, BARK = (.46, .40, .33, 1), (.44, .50, .50, 1), (.30, .27, .25, 1)


def capsule(p, pts):
    """signed distance to a bent tube of changing radius: pts = [(x, y, r), ...]"""
    b = 1e9
    for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0; t = max(0., min(1., ((p[0] - x0) * dx + (p[1] - y0) * dy) / (dx * dx + dy * dy))); b = min(b, math.hypot(p[0] - x0 - t * dx, p[1] - y0 - t * dy) - lerp(r0, r1, t))
    return b


def blend(a, b, k): h = max(k - abs(a - b), 0.) / k; return min(a, b) - h * h * k * .25


def land(s, x0, x1, y0, y1, cell, z, col, f=None, at=0., skip=None):
    """a sheet of ground from x0..x1, y0..y1, cut along f == at (kept where f > at). Returns the cut as pairs of points"""
    nx, ny = max(1, round((x1 - x0) / cell)), max(1, round((y1 - y0) / cell)); X = [lerp(x0, x1, i / nx) for i in range(nx + 1)]; Y = [lerp(y0, y1, j / ny) for j in range(ny + 1)]
    Z, FV = {}, {}; V, F, C, cut, own = [], [], [], [], []; ix = {}
    def val(i, j):
        if (i, j) not in FV: FV[i, j] = f(X[i], Y[j]) - at if f else 1.
        return FV[i, j]
    def put(x, y):
        k = (round(x, 4), round(y, 4))
        if k not in ix: ix[k] = len(V); V.append((x, y, z(x, y)))
        return ix[k]
    for i in range(nx):
        for j in range(ny):
            cx, cy = (X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2
            if skip and skip(cx, cy): continue
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; v = [val(*a) for a in q]
            if max(v) <= 0: continue
            P, rim = [], []
            for a in range(4):
                b = (a + 1) % 4; pa, pb = (X[q[a][0]], Y[q[a][1]]), (X[q[b][0]], Y[q[b][1]])
                if v[a] > 0: P.append(put(*pa))
                if (v[a] > 0) != (v[b] > 0): t = v[a] / (v[a] - v[b]); c = (lerp(pa[0], pb[0], t), lerp(pa[1], pb[1], t)); P.append(put(*c)); rim.append((c, v[a] > 0))
            P = [p for k, p in enumerate(P) if p != P[k - 1]]
            if len(P) < 3: continue
            F.append(P); C.append(col(cx, cy)); own.append(len(s.f) + len(F) - 1)
            if len(rim) == 2: cut.append((rim[0][0], rim[1][0]) if rim[0][1] else (rim[1][0], rim[0][0]))
    s.add(V, F, C, closed=False); _melt(s, set(own), col); return cut


def _melt(s, own, col):
    """the sheet's colour runs on from square to square (one colour a square reads as a tiled floor from above). It is laid on the mesh when the shape is
    written, so a builder asks for nothing and its points stay where they are: paint laid on the set before still fits"""
    write = s.emit
    def emit(parent=None):
        o = write(parent)
        if o is None: return o
        me = o.data; a = (me.vertex_colors if hasattr(me, "vertex_colors") else me.color_attributes)["Col"]; seen = {}      # the same door Shape.emit writes through: the other one reads a colour as linear, and pales it
        for p in me.polygons:
            if p.index not in own: continue
            for i in p.loop_indices:
                v = me.loops[i].vertex_index
                if v not in seen: seen[v] = col(me.vertices[v].co.x, me.vertices[v].co.y)
                a.data[i].color = seen[v]
        return o
    s.emit = emit


def chains(cut, step=1.):
    """the cut's pieces joined into lines, each point `step` from the next; land lies on one side all along"""
    nxt = {(round(a[0], 3), round(a[1], 3)): b for a, b in cut}; left = dict(nxt); out = []
    ends = {(round(b[0], 3), round(b[1], 3)) for _, b in cut}; starts = [k for k in nxt if k not in ends]
    while left:
        k = starts.pop() if starts else next(iter(left))
        if k not in left: continue
        L = [k]
        while k in left: b = left.pop(k); L.append(b); k = (round(b[0], 3), round(b[1], 3))
        ring = math.hypot(L[0][0] - L[-1][0], L[0][1] - L[-1][1]) < .01; D = [0.]
        for a, b in zip(L, L[1:]): D.append(D[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        n = max(3, round(D[-1] / step)); P = []; j = 0
        for i in range(n + 1):
            d = D[-1] * i / n
            while j < len(D) - 2 and D[j + 1] < d: j += 1
            t = (d - D[j]) / max(1e-9, D[j + 1] - D[j]); P.append((lerp(L[j][0], L[j + 1][0], t), lerp(L[j][1], L[j + 1][1], t)))
        out.append((P, ring))
    return out


def brink(s, P, ring, f, z, drop, seed=0, top=(.30, .25, .20, 1), cols=((.50, .36, .24, 1), (.42, .30, .22, 1), (.60, .48, .34, 1), (.46, .40, .34, 1), (.66, .58, .46, 1), (.54, .42, .30, 1), (.72, .68, .58, 1))):
    """the wall under the edge: soil, then layers that stand out or are eaten back, down `drop(x, y)` metres"""
    prof = [(.004, -.7, top), (.002, .01, top), (.05, .02, top), (.11, -.30, top), (.17, -.16, cols[0]), (.24, .10, cols[0]), (.31, -.12, cols[1]), (.38, .06, cols[2]), (.47, .30, cols[2]), (.50, .02, cols[3]), (.60, .22, cols[3]), (.68, .46, cols[4]), (.72, .20, cols[1]), (.82, .44, cols[5]), (.90, .78, cols[6]), (.94, .52, cols[3]), (1.06, 1.10, cols[2])]
    R, C = [], []; e = .25; N = []
    for x, y in P: gx, gy = f(x + e, y) - f(x - e, y), f(x, y + e) - f(x, y - e); L = math.hypot(gx, gy) or 1.; N.append((-gx / L, -gy / L))
    m = len(P)
    for i, (k, off, c) in enumerate(prof):
        row = []
        for j, (x, y) in enumerate(P):
            H = drop(x, y); q = j % (m - 1) if ring else j; w = noise(q * .31, i * .9, seed) - .5; w2 = noise(q * .9, i * .5, seed + 4) - .5; o = off + (.0 if i < 2 else .75 * w + .35 * w2) + k * .25
            row.append((x + N[j][0] * o, y + N[j][1] * o, z(x, y) - H * k + (0. if i < 2 else .30 * w2)))
        R.append(row); C.append(c)
    V = [p for r in R for p in r]; F, K = [], []
    for i in range(len(R) - 1):
        for j in range(m - 1): F.append([(i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1, i * m + j]); K.append(shade(C[i + 1], .84 + .34 * noise(j * .5, i * 1.3, seed + 8)))
    s.add(V, F, K, closed=False)


def tops(a, b, hi, lo, seed, tooth=.22, rough=.5, keep=()):
    """a broken wall's upper edge from a to b as steps [(u0, u1, z)]: high near `keep` (u, share of the height), eaten elsewhere"""
    g = random.Random(seed); n = max(2, round((b - a) / tooth)); out = []; zz = None
    for i in range(n):
        u = lerp(a, b, (i + .5) / n); k = fbm(u * .32 + seed * 1.7, seed * .37, seed, 3); k = smooth(.22, .78, k)
        for ku, kh in keep: k = max(k, kh * (1 - smooth(.5, 3.2, abs(u - ku))))
        t = lerp(lo, hi, k); t = round((t + g.uniform(-rough, rough) * .35) / .15) * .15; t = max(lo * .8, min(hi, t))
        if out and abs(out[-1][2] - t) < .08: out[-1][1] = lerp(a, b, (i + 1) / n)
        else: out.append([lerp(a, b, i / n), lerp(a, b, (i + 1) / n), t])
    return [tuple(x) for x in out]


def top_at(T, u0, u1): v = [t for a, b, t in T if b > u0 and a < u1]; return (min(v), max(v)) if v else (0., 0.)


def broken_wall(s, p, q, t, T, col, holes=(), z0=-.4, trim=None, seed=0, sill=True):
    """a wall t thick from p to q (its face on the right of the way is the outside), its top the steps T; a hole whose head is gone stays open to
    the sky. trim: colour of the stone round the openings"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); yaw = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])); g = random.Random(seed)
    with s.at((p[0], p[1], 0.), yaw):
        H, T2 = [], list(T)
        for a, b, lo, hi in holes:
            m, M = top_at(T2, a - .1, b + .1)
            if m > hi + .30: H.append((a, b, lo, hi, 1))
            elif m > lo + .10:
                N = []
                for u0, u1, h in T2:
                    if u1 <= a or u0 >= b: N.append((u0, u1, h)); continue
                    if u0 < a: N.append((u0, a, h))
                    N.append((max(u0, a), min(u1, b), lo))
                    if u1 > b: N.append((b, u1, h))
                T2 = [n for n in N if n[1] - n[0] > .004]; H.append((a, b, lo, hi, 0))
        O = [(0., z0), (L, z0)]
        for u0, u1, h in reversed(T2):
            for pt in ((u1, h), (u0, h)):
                if math.hypot(pt[0] - O[-1][0], pt[1] - O[-1][1]) > .004: O.append(pt)
        low = lambda c: c if c > z0 + .02 else z0 + .01
        s.panel(O, lambda u, v: (u, 0., v), t, col, holes=[[(a, low(lo)), (b, low(lo)), (b, hi), (a, hi)] for a, b, lo, hi, k in H if k], step=30., out=(0, -1, 0), grid=False)
        for a, b, lo, hi, k in H if trim else ():
            if k: s.box(((a + b) / 2, t / 2, hi + .11), (b - a + .36, t + .07, .24), trim, ch=.02)
            if lo > .2 and sill: s.box(((a + b) / 2, t / 2 - .03, lo - .05), (b - a + .24, t + .14, .11), trim, ch=.015)
        for u0, u1, h in T2:                             # the last course sits loose on the break
            if h > z0 + 1. and g.random() < .55 and not any(a < u1 and b > u0 for a, b, *_ in H): c = g.uniform(u0 + .08, max(u0 + .09, u1 - .08)); s.box((c, t / 2 + g.uniform(-.04, .04), h + .035), (.22, t * g.uniform(.4, .9), .08), shade(col, g.uniform(.8, 1.2)), yaw=g.uniform(-16, 16), ch=.008)


def chunk(s, x, y, z, r, seed, col, flat=.7):
    """one broken piece: a block with its corners off"""
    g = random.Random(seed); w, d, h = r * g.uniform(.8, 1.5), r * g.uniform(.7, 1.2), r * flat * g.uniform(.7, 1.2); P = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]; k = g.randrange(4); a, b, c = P[k - 1], P[k], P[(k + 1) % 4]; t, u = g.uniform(.3, .8), g.uniform(.3, .8)
    P[k:k + 1] = [(lerp(b[0], a[0], t), lerp(b[1], a[1], t)), (lerp(b[0], c[0], u), lerp(b[1], c[1], u))]
    with s.at((x, y, z + h * .30), g.uniform(0, 360), g.uniform(-26, 26), g.uniform(-26, 26)): n = len(P); j = .86; s.add([(p, q, -h / 2) for p, q in P] + [(p * j + g.uniform(-.06, .06) * r, q * j, h / 2 * g.uniform(.8, 1.15)) for p, q in P], [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], col)


def heap(s, x, y, r, h, seed, cols=(BRICK, BRICK2, CONC), n=None, z=0., size=(.14, .55), boards=2, base=MUD, k=(1., 1.)):
    """rubble as it lies: fine stuff in a low mound, pieces of every size on it, the big ones at the foot, a few boards and a bent bar"""
    g = random.Random(seed); m = 18; rings = []
    for q, e in ((1.0, -.15), (.86, .10), (.62, .48), (.36, .84), (.12, 1.)): rings.append([(x + r * q * k[0] * (1 + .22 * (noise(3 + 1.6 * math.cos(a), 3 + 1.6 * math.sin(a), seed) - .5)) * math.cos(a), y + r * q * k[1] * (1 + .22 * (noise(3 + 1.6 * math.cos(a), 3 + 1.6 * math.sin(a), seed) - .5)) * math.sin(a), z + h * .72 * e * (1 + .3 * (noise(a * 2, q * 5, seed + 1) - .5))) for a in [6.2832 * i / m for i in range(m)]])
    s.loft(rings, shade(lerp4(base, cols[0], .35), .92))
    for i in range(n or int(26 * r * r ** .3)):
        q, a = g.random() ** .6, g.uniform(0, 6.2832); e = .72 * (1 - q) ** .8; u = size[0] + (size[1] - size[0]) * g.random() ** 2.2 * (.5 + .7 * q); chunk(s, x + r * 1.06 * q * k[0] * math.cos(a), y + r * 1.06 * q * k[1] * math.sin(a), z + h * e * .9, u, seed * 97 + i, shade(g.choice(cols), g.uniform(.78, 1.15)))
    for i in range(boards):
        a, q = g.uniform(0, 6.28), r * g.uniform(.2, .6); L = g.uniform(1.1, 2.4)
        with s.at((x + q * math.cos(a), y + q * math.sin(a), z + h * .45 + .12), g.uniform(0, 360), g.uniform(-24, -8)): s.box((0, 0, 0), (L, .14, .035), shade(WOOD, g.uniform(.7, 1.1)), ch=.004)


def lerp4(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(4))


def scree(s, inside, box, n, seed, cols=(BRICK, CONC, CONC2, LIME), z=lambda x, y: 0., size=(.06, .30)):
    g = random.Random(seed)
    for i in range(n):
        x, y = g.uniform(box[0], box[1]), g.uniform(box[2], box[3])
        if inside(x, y): chunk(s, x, y, z(x, y), size[0] + (size[1] - size[0]) * g.random() ** 2.6, seed * 31 + i, shade(g.choice(cols), g.uniform(.8, 1.12)))


def street(s, x0, x1, y0, y1, along, seed, f=None, z=lambda x, y: 0., col=ASPH, bay=3.4, lanes=2, thick=.20, tilt=3.2):
    """a dead street: its slabs moved apart, tipped and cracked, grass in the joints; near the void they hang over it and the rest is gone"""
    g = random.Random(seed); a0, a1, b0, b1 = (x0, x1, y0, y1) if along == 'x' else (y0, y1, x0, x1); n = max(1, round((a1 - a0) / bay)); W = (b1 - b0) / lanes
    for i in range(n):
        for j in range(lanes):
            a, b = lerp(a0, a1, (i + .5) / n), b0 + W * (j + .5); x, y = (a, b) if along == 'x' else (b, a); d = f(x, y) if f else 99.
            if d < -.9: continue
            near = smooth(7., 0., d); L = (a1 - a0) / n
            parts = [(0., 0., 1., 1.)] if g.random() < .45 and near < .5 else ([(-.25, 0, .5, 1.), (.25, 0, .5, 1.)] if g.random() < .5 else [(-.22, -.25, .56, .5), (.28, -.25, .44, .5), (0., .25, 1., .5)])
            for pu, pv, su, sv in parts:
                px, py = (pu * L, pv * W) if along == 'x' else (pv * W, pu * L); sx, sy = (su * L - .07, sv * W - .07) if along == 'x' else (sv * W - .07, su * L - .07); gx = gy = 0.
                if f and near > 0: e = .5; gx, gy = (f(x + e, y) - f(x - e, y)), (f(x, y + e) - f(x, y - e))
                T = tilt * (1 + 2.2 * near); q = [(-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2)]; J = lambda: g.uniform(.0, .05) + (g.uniform(.2, .7) if g.random() < .16 else 0.)
                out = []
                for k, (u, v) in enumerate(q):
                    c = J()
                    if c > .15: u2, v2 = q[k - 1]; u3, v3 = q[(k + 1) % 4]; out += [(lerp(u, u2, c / max(.1, math.hypot(u2 - u, v2 - v))), lerp(v, v2, c / max(.1, math.hypot(u2 - u, v2 - v)))), (lerp(u, u3, c / max(.1, math.hypot(u3 - u, v3 - v))), lerp(v, v3, c / max(.1, math.hypot(u3 - u, v3 - v))))]
                    else: out.append((u * (1 - c * .3), v * (1 - c * .3)))
                with s.at((x + px, y + py, z(x + px, y + py) + thick * .28 + g.uniform(-.03, .05) - .25 * near), g.uniform(-1.6, 1.6) * (1 + near), g.uniform(-T, T) - 11 * near * gx, g.uniform(-T, T) + 11 * near * gy): s.prism(out, thick, shade(col, g.uniform(.86, 1.14)), 'z')


def dead_tree(s, x, y, z, h, seed, lean=(0., 0.), col=BARK, fork=.34, n=6):
    """a tree the water killed: trunk, limbs, limbs' limbs, a snapped top"""
    g = random.Random(seed); r = h * .030; top = (x + lean[0], y + lean[1], z + h * .72); base = lambda t: tuple(lerp(a, b, t) for a, b in zip((x, y, z), top)); w = lambda t: (base(t)[0] + .10 * h * .2 * math.sin(4 * t + seed), base(t)[1] + .10 * h * .2 * math.cos(3 * t + seed), base(t)[2])
    s.tube([(x, y, z - .3), (x, y, z + .05)] + [w(t) for t in (.15, .3, .45, .6, .75, .9, 1.)], [r * 1.9, r * 1.45, r * 1.1, r, r * .9, r * .78, r * .62, r * .48, r * .30], col, 10)
    for k in range(4): a = k * 1.57 + g.uniform(-.4, .4); s.tube([(x + r * .6 * math.cos(a), y + r * .6 * math.sin(a), z + .35), (x + r * 2. * math.cos(a), y + r * 2. * math.sin(a), z + .10), (x + r * 4.2 * math.cos(a + .2), y + r * 4.2 * math.sin(a + .2), z - .12)], [r * .8, r * .55, r * .2], col, 7)
    def limb(p, a, e, L, rr, deep):
        P = [p]; k = 4
        for i in range(k): a += g.uniform(-.35, .35); e = min(1.35, e + g.uniform(-.10, .28)); P.append(tuple(P[-1][j] + L / k * c for j, c in enumerate((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))))
        s.tube(P, [lerp(rr, rr * .25, i / k) for i in range(k + 1)], shade(col, g.uniform(.9, 1.12)), 6 if deep else 5)
        if deep:
            for i in range(2, k + 1):
                if g.random() < .8: limb(P[i], a + g.choice((-1, 1)) * g.uniform(.5, 1.1), e + g.uniform(-.2, .3), L * g.uniform(.35, .6), rr * lerp(1, .25, i / k) * .7, deep - 1)
    for i in range(n): t = lerp(fork, .96, i / (n - 1)); limb(w(t), i * 2.4 + g.uniform(-.4, .4), g.uniform(.25, .8), h * lerp(.42, .20, i / (n - 1)) * g.uniform(.8, 1.15), r * lerp(.55, .3, t), 2)


def pole(s, x, y, z, h, lean=(0., 0.), yaw=0., col=(.34, .28, .22, 1), arms=1):
    """a wooden pole with its crossarm and glass knobs, standing or leaning by lean (dx, dy at the top); returns the knobs' places"""
    t = (x + lean[0], y + lean[1], z + math.sqrt(max(.01, h * h - lean[0] ** 2 - lean[1] ** 2))); s.tube([(x - lean[0] * .1, y - lean[1] * .1, z - .8), (x, y, z), t], [.16, .15, .10], col, 10); K = []; c, d = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for a in range(arms):
        p = tuple(lerp(u, v, .93 - .09 * a) for u, v in zip((x, y, z), t)); s.bar((p[0] - c * 1.1, p[1] - d * 1.1, p[2]), (p[0] + c * 1.1, p[1] + d * 1.1, p[2]), .10, .12, col)
        for u in (-.95, -.45, .45, .95): k = (p[0] + c * u, p[1] + d * u, p[2] + .06); s.lathe([(.018, 0), (.018, .06), (.042, .07), (.036, .15), (0, .17)], (.44, .54, .52, 1), 9, 'z', k); K.append((k[0], k[1], k[2] + .12))
    return K


def wire(s, a, b, sag=.5, r=.011, col=(.10, .10, .11, 1), n=10, end=None):
    """from a to b hanging down; end: a point on the ground where it lies on from b"""
    P = [(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n), lerp(a[2], b[2], i / n) - sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]; s.tube(P + ([end] if end else []), r, col, 5)


def girder(s, a, b, h=.36, w=.22, t=.022, col=RUST, up=(0, 0, 1), roll=0.):
    """a rolled steel I from a to b: web, flanges, their rounded roots left out; rust-eaten end left to the caller"""
    from mathutils import Vector
    A, B = Vector(a), Vector(b); d = (B - A).normalized(); u = Vector(up); u = Vector((1, 0, 0)) if abs(d.dot(u)) > .98 else u; r = d.cross(u).normalized(); u = r.cross(d).normalized()
    if roll: c_, s_ = math.cos(math.radians(roll)), math.sin(math.radians(roll)); r, u = r * c_ + u * s_, u * c_ - r * s_
    P = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h / 2 + t), (t / 2, -h / 2 + t), (t / 2, h / 2 - t), (w / 2, h / 2 - t), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, h / 2 - t), (-t / 2, h / 2 - t), (-t / 2, -h / 2 + t), (-w / 2, -h / 2 + t)]; n = len(P)
    V = [tuple(E + r * p + u * q) for E in (A, B) for p, q in P]; cap = lambda o: [[o + 0, o + 1, o + 2, o + 3, o + 10, o + 11], [o + 3, o + 4, o + 9, o + 10], [o + 4, o + 5, o + 6, o + 7, o + 8, o + 9]]
    s.add(V, [c[::-1] for c in cap(0)] + cap(n) + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], col)


def rebar(s, x, y, z, seed, n=5, w=.5, L=.6, r=.011, d=(0, 0, 1), col=RUST):
    """bars left standing out of a break"""
    g = random.Random(seed)
    for i in range(n): p = (x + g.uniform(-w, w) * (1 - abs(d[0])), y + g.uniform(-w, w) * (1 - abs(d[1])), z + g.uniform(-.12, .12) * (1 - abs(d[2]))); q = L * g.uniform(.5, 1.2); b = [g.uniform(-.35, .35) for _ in range(3)]; s.tube([p] + [tuple(p[k] + q * t * d[k] + q * t * t * b[k] for k in range(3)) for t in (.35, .7, 1.)], r, shade(col, g.uniform(.8, 1.3)), 6)


def overpass(name, x0, x1, y, w, z, piers, broken=(False, False), col=(.58, .56, .52, 1), seed=0, detail=1):
    """a concrete road on legs along x: deck, five girders, low walls with a pipe rail, hammerhead piers. broken: an end torn off, bars hanging"""
    s = Shape(name, 40); g = random.Random(seed); n = 9
    def end(x, out): return [x + out * (.0 if not b_ else g.uniform(-.9, .9)) for b_ in [broken[0 if out < 0 else 1]] * (n + 1)]
    A, Bb = end(x0, -1), end(x1, 1); Y = [lerp(y - w / 2, y + w / 2, i / n) for i in range(n + 1)]; O = [(A[i], Y[i]) for i in range(n + 1)][::-1] + [(Bb[i], Y[i]) for i in range(n + 1)]; s.prism(O, .26, col, 'z', (0, 0, z + .13)); s.prism([(a * 1., b) for a, b in O], .07, ASPH, 'z', (0, 0, z + .295))
    for i in range(5): yy = y + (i - 2) * (w - 1.6) / 4; a, b = x0 + (g.uniform(-.8, .9) if broken[0] else 0), x1 + (g.uniform(-1.1, .6) if broken[1] else 0); s.prism([(-.26, -.95), (.26, -.95), (.26, -.78), (.10, -.66), (.10, -.18), (.30, -.06), (.30, .02), (-.30, .02), (-.30, -.06), (-.10, -.18), (-.10, -.66), (-.26, -.78)], b - a, shade(col, .92), 'x', ((a + b) / 2, yy, z))
    for k in (-1, 1):
        yy = y + k * (w / 2 - .18); a, b = x0 + (.5 if broken[0] else 0), x1 - (.7 if broken[1] else 0); s.prism([(-.18, .26), (.18, .26), (.10 * 1, .62), (.08, 1.02), (-.08, 1.02), (-.10, .62)], b - a, shade(col, 1.06), 'x', ((a + b) / 2, yy, z)); s.tube([(a, yy, z + 1.34), (b, yy, z + 1.34)], .05, RUST, 8); [s.rod((u, yy, z + 1.0), (u, yy, z + 1.34), .035, RUST, 7) for u in [lerp(a + .3, b - .3, i / max(1, round((b - a) / 3))) for i in range(max(1, round((b - a) / 3)) + 1)]]
    for px in piers: s.prism([(-w / 2 + .5, z - .95), (w / 2 - .5, z - .95), (w / 2 - .5, z - 1.45), (1.3, z - 2.15), (-1.3, z - 2.15), (-w / 2 + .5, z - 1.45)][::-1], 1.25, shade(col, .96), 'x', (px, y, 0)); s.lathe([(.75, -1.2), (.75, z - 2.1)], shade(col, .94), 20, 'z', (px, y, 0)); s.lathe([(1.05, -.2), (1.05, .12), (.80, .22)], shade(col, .86), 20, 'z', (px, y, 0))
    for (b_, x, d) in ((broken[0], x0, -1), (broken[1], x1, 1)):
        if b_: [rebar(s, x + d * .2, lerp(y - w / 2 + .5, y + w / 2 - .5, i / 7), z + .12, seed + i, 3, .5, 1.3, .014, (d, 0, -.25)) for i in range(8)]
    s.emit()


def tipped(s, c, L, w, t, yaw, pitch, col, seed=0, roll=0.):
    """one long slab lying as it fell, both ends torn"""
    g = random.Random(seed); n = 7; O = [(-L / 2 + g.uniform(-.5, .5), lerp(w / 2, -w / 2, i / n)) for i in range(n + 1)] + [(L / 2 + g.uniform(-.5, .5), lerp(-w / 2, w / 2, i / n)) for i in range(n + 1)]
    with s.at(c, yaw, pitch, roll): s.prism(O, t, col, 'z'); [rebar(s, k * L / 2, lerp(-w / 2, w / 2, (i + .5) / 6), 0, seed + i, 2, .3, .9, .013, (k, 0, 0)) for k in (-1, 1) for i in range(6)]


def ruin(name, x0, y0, w, d, H, seed, col=BRICK, trim=None, t=.38, fronts='S', bay=2.6, storey=3.3, low=.5, keep=None, floor=True, fill=3, detail=1, shop=False, z=0.):
    """what is left of a building on x0..x0+w, y0..y0+d: four broken walls with their openings, a floor, the corner of an upper one, heaps inside.
    fronts: which sides have doors; keep: corners left high ('NE', 'SW', ...)"""
    g = random.Random(seed); s = Shape(name, 34); trim = trim or shade(lerp4(col, CONC, .6), 1.1); x1, y1 = x0 + w, y0 + d; keep = keep or g.choice(('NE NW', 'SE', 'SW NE', 'NW', 'SE SW')); C = {'S': ((x0, y0), (x1, y0), 'SW', 'SE'), 'E': ((x1, y0), (x1, y1), 'SE', 'NE'), 'N': ((x1, y1), (x0, y1), 'NE', 'NW'), 'W': ((x0, y1), (x0, y0), 'NW', 'SW')}; T = {}
    with s.at((0, 0, z)):
        for i, k in enumerate('SENW'):
            p, q, a, b = C[k]; L = math.hypot(q[0] - p[0], q[1] - p[1]); K = ([(0., 1.)] if a in keep else []) + ([(L, 1.)] if b in keep else []); T[k] = tops(0., L, H, max(.45, H * low * (.5 if k in fronts and not K else 1.)), seed * 5 + i, keep=K, tooth=.22 if detail else .5); n = max(1, round(L / bay)); hs = []; door = g.randrange(n) if k in fronts else -1
            for f in range(max(1, math.ceil(H / storey))):
                for j in range(n):
                    c = L * (j + .5) / n; bw = L / n
                    if f == 0 and j == door: hs.append((c - .55, c + .55, 0., 2.35))
                    elif f == 0 and shop and k in fronts: hs.append((c - bw * .40, c + bw * .40, .55, 2.55))
                    elif g.random() < .86: ww = min(.56, bw * .32); hs.append((c - ww, c + ww, f * storey + .95, f * storey + 2.45))
            broken_wall(s, p, q, t, T[k], shade(col, g.uniform(.93, 1.05)), hs, trim=trim if detail else None, seed=seed * 3 + i)
        if floor:
            s.box((x0 + w / 2, y0 + d / 2, .02), (w - 2 * t + .02, d - 2 * t + .02, .16), shade(CONC, .82), ch=0)
            for k in keep.split() if H > storey + .8 else ():   # the corner of the floor above, its joists out in the air
                sx, sy = (1 if 'E' in k else -1), (1 if 'N' in k else -1); cx, cy = (x1 - t if sx > 0 else x0 + t), (y1 - t if sy > 0 else y0 + t); a, b = min(w * .42, 3.4), min(d * .42, 3.); P = [(0, 0), (-sx * a, 0), (-sx * a * .8, -sy * b * .35), (-sx * a * .45, -sy * b * .55), (-sx * a * .4, -sy * b), (0, -sy * b)]; P = P if sx * sy < 0 else P[::-1]; s.prism([(cx + u, cy + v) for u, v in P], .10, shade(WOOD, .8), 'z', (0, 0, storey + .18)); [s.box((cx - sx * (a * .1 + a * .9 * i / 5) , cy - sy * b * (.55 - .05 * (i % 2)) * .5 * (1 if i < 3 else .62), storey + .02), (.07, b * (.55 - .05 * (i % 2)) * (1 if i < 3 else .62), .22), shade(WOOD, .65), ch=0) for i in range(6)]
        for i in range(fill): r = g.uniform(.9, min(2.4, .3 * min(w, d))); heap(s, g.uniform(x0 + t + r, x1 - t - r) if w > 2 * (t + r) else x0 + w / 2, g.uniform(y0 + t + r, y1 - t - r) if d > 2 * (t + r) else y0 + d / 2, r, r * .42, seed * 11 + i, (col, shade(col, .8), CONC), z=.08, n=None if detail else 8, boards=3 if detail else 0)
        for i, k in enumerate(fronts if detail else ''):
            p, q, *_ = C[k]; u = g.uniform(.25, .75); nx, ny = (q[1] - p[1]), -(q[0] - p[0]); L = math.hypot(nx, ny); r = g.uniform(.8, 1.5); heap(s, lerp(p[0], q[0], u) + nx / L * (r * .7), lerp(p[1], q[1], u) + ny / L * (r * .7), r, r * .45, seed * 13 + i, (col, CONC), k=(1.2, .8) if k in 'NS' else (.8, 1.2))
    s.emit(); return T


def grass(s, inside, box, n, seed, z=lambda x, y: 0., cols=((.52, .47, .28, 1), (.40, .40, .22, 1), (.60, .54, .34, 1)), h=(.12, .42)):
    """tufts where nothing walks: each a fan of seven flat blades"""
    g = random.Random(seed)
    for i in range(n):
        x, y = g.uniform(box[0], box[1]), g.uniform(box[2], box[3])
        if not inside(x, y): continue
        H, c = g.uniform(*h), g.choice(cols); zz = z(x, y)
        for k in range(7): a = k * .9 + g.uniform(-.3, .3); l, w = H * g.uniform(.6, 1.1), .012 + .012 * H; dx, dy = math.cos(a), math.sin(a); o = l * g.uniform(.25, .6); s.add([(x - dy * w, y + dx * w, zz - .02), (x + dy * w, y - dx * w, zz - .02), (x + dx * o * .45 + dy * w * .7, y + dy * o * .45 - dx * w * .7, zz + l * .62), (x + dx * o * .45 - dy * w * .7, y + dy * o * .45 + dx * w * .7, zz + l * .62), (x + dx * o, y + dy * o, zz + l)], [[0, 1, 2, 3], [3, 2, 4], [3, 2, 1, 0], [4, 2, 3]], shade(c, g.uniform(.8, 1.15)), closed=False)
