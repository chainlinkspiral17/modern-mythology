"""Trailers: a rounded metal skin bent both ways at its ends, with real openings cut in it, a lining inside, frames, seams, rivets,
wheels, a hitch. Drawn into deep_works.Shape in the trailer's own frame: x across (0 its middle), y along it from 0 to L, z = 0 the
floor inside. Windows on the ends are bent with them.
"""
import math
import random

from .deep_works import Shape, shade

ALU, ALU_DK, STEEL, BLACK, RUBBER = (.70, .71, .72, 1.), (.46, .47, .49, 1.), (.66, .66, .66, 1.), (.10, .10, .10, 1.), (.12, .12, .12, 1.)


class Van:
    """W half its width, L its length, H the roof, zb the skin's lower edge, zs where the wall turns into the roof; E how long each end's
    curve is and p how square it is (2 a circle, 4 a box); q the same for the roof. t: the wall's thickness.
    holes: dicts side (W E N S), c its middle (y on W and E, 0 on the ends), w, z0, z1; cloth: a colour for the curtains behind its glass"""

    def __init__(self, W=1.35, L=8.6, H=2.40, zb=-.34, zs=1.64, E=.75, p=2.6, q=2.2, t=.06, holes=(), ribs=1.22):
        self.W, self.L, self.H, self.zb, self.zs, self.E, self.p, self.q, self.t, self.holes = W, L, H, zb, zs, E, p, q, t, list(holes)
        z = {zb, zb + .12, zs, .30, .62}
        for h in self.holes: z |= {h['z0'], h['z1'], (h['z0'] + h['z1']) / 2}
        z = sorted(a for a in z if zb <= a <= zs)
        z = [a for i, a in enumerate(z) if i == 0 or a - z[i - 1] > .012]
        side = [(.90, zb)] + [(1., a) for a in z[1:]]
        for i in range(1, 8): a = math.pi / 2 * i / 8; side.append((math.cos(a) ** (2 / q), zs + (H - zs) * math.sin(a) ** (2 / q)))
        self.rows = [(-1, f, a) for f, a in side] + [(0, 0., H)] + [(1, f, a) for f, a in side[::-1]]
        f_ = []
        for i in range(1, 9): f_.append(math.cos(math.pi / 2 * i / 9) ** (2 / p))
        for h in self.holes:
            if h['side'] in 'NS': f_ = [a for a in f_ if abs(a - h['w'] / 2 / W) > .04] + [h['w'] / 2 / W, h['w'] / 4 / W]
        f_ = sorted(set(f_), reverse=True) + [0.]
        y = {E, L - E}
        for h in self.holes:
            if h['side'] in 'WE': y |= {h['c'] - h['w'] / 2 + h['w'] * i / 4 for i in range(5)}
        n = max(2, int((L - 2 * E) / .6))
        for i in range(1, n):
            a = E + (L - 2 * E) * i / n
            if min(abs(a - b) for b in y) > .22: y.add(a)
        y = sorted(b for b in y if E <= b <= L - E)
        y = [b for i, b in enumerate(y) if i == 0 or b - y[i - 1] > .012]
        self.cols = [('S', f) for f in f_[::-1]] + [('B', b) for b in y] + [('N', f) for f in f_]
        self.ribs = [E + (L - 2 * E) * i / max(1, round((L - 2 * E) / ribs)) for i in range(max(1, round((L - 2 * E) / ribs)) + 1)]

    def at(self, c, r, off=0.):
        """the point of column c = (kind, value) and row r = (side, fraction, z), `off` in from the outside"""
        k, a = c
        s, f, z = r
        if k == 'B': g, y = 1., a
        else:
            g = a
            t = (1 - min(1., g) ** self.p) ** (1 / self.p)
            y = self.E - (self.E - off) * t if k == 'S' else self.L - self.E + (self.E - off) * t
        if z > self.zs: z -= off * (z - self.zs) / (self.H - self.zs)
        h = self.zs - .02
        if g < 1 and z > h: z -= (1 - g) ** 1.6 * .34 * ((z - h) / (self.H - h)) ** 1.1
        return s * (self.W - off) * f * g, y, z

    def _hole(self, i, j):
        (k0, a0), (k1, a1) = self.cols[i], self.cols[i + 1]
        r0, r1 = self.rows[j], self.rows[j + 1]
        z = (r0[2] + r1[2]) / 2
        s = r0[0] or r1[0]
        for n, h in enumerate(self.holes):
            if not h['z0'] - .001 < z < h['z1'] + .001: continue
            if h['side'] in 'NS':
                if h['side'] in (k0, k1) and k0 == k1 and (a0 + a1) / 2 * self.W < h['w'] / 2: return n
            elif k0 == k1 == 'B' and s == (-1 if h['side'] == 'W' else 1) and abs((a0 + a1) / 2 - h['c']) < h['w'] / 2: return n
        return None

    def skin(self, s, paint, lining=None, glass=None, frame=None, fcol=ALU_DK, seams=True, rivets=True):
        """paint(side, y, z) -> the colour outside; lining(…) inside (None: the same); glass: a Shape for dark panes set in the openings; frame: a Shape
        for the frames round them"""
        nc, nr = len(self.cols), len(self.rows)
        lining = lining or paint
        V, F, C, ix = [], [], [], {}

        def vert(i, j, off):
            if i in (0, nc - 1): j = min(j, nr - 1 - j)
            k = (i, j, off)
            if k not in ix: ix[k] = len(V); V.append(self.at(self.cols[i], self.rows[j], off))
            return ix[k]
        out, inn, hol = {}, {}, {}
        for i in range(nc - 1):
            for j in range(nr - 1):
                h = self._hole(i, j)
                P = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                if h is not None: hol.setdefault(h, []).append((i, j)); continue
                m = [sum(self.at(self.cols[a], self.rows[b])[k] for a, b in P) / 4 for k in range(3)]
                for off, side, fn in ((0., out, paint), (self.t, inn, lining)):
                    q = [vert(a, b, off) for a, b in P]
                    q = [v for n, v in enumerate(q) if v != q[n - 1]]
                    if len(q) < 3: continue
                    if off: q = q[::-1]
                    for a, b in zip(q, q[1:] + q[:1]): side[(a, b)] = 1
                    F.append(q); C.append(fn(self.rows[j][0] or self.rows[j + 1][0], m[1], m[2]))
        back = {v: k for k, v in ix.items()}
        for a, b in list(out):
            if (b, a) in out: continue
            (i0, j0, _), (i1, j1, _) = back[a], back[b]
            F.append([b, a, ix[(i0, j0, self.t)], ix[(i1, j1, self.t)]]); C.append(fcol)
        s.add(V, F, C)
        for n, h in enumerate(self.holes):
            cells = hol.get(n)
            if not cells: continue
            I = sorted({i for i, _ in cells}); J = sorted({j for _, j in cells})
            ring = [(i, J[0]) for i in I] + [(I[-1] + 1, j) for j in J] + [(i + 1, J[-1] + 1) for i in I[::-1]] + [(I[0], j + 1) for j in J[::-1]]
            if h['side'] in 'NS':                           # both halves of the end: go round through the middle
                half = [j for j in J if self.rows[j][0] <= 0 and self.rows[j + 1][0] <= 0]
                edge = I[0] if h['side'] == 'N' else I[-1] + 1
                run = I if h['side'] == 'N' else [i + 1 for i in I[::-1]]
                mir = lambda j: nr - 1 - j
                a, b = half[0], half[-1] + 1
                ends = nc - 1 if h['side'] == 'N' else 0
                ring = [(i, a) for i in run] + [(ends, a)] + [(i, mir(a)) for i in run[::-1]] + [(edge, mir(j)) for j in range(a + 1, b)] + [(i, mir(b)) for i in run] + [(ends, b)] + [(i, b) for i in run[::-1]] + [(edge, j) for j in range(b - 1, a, -1)]
            R = .085 if h['side'] in 'NS' or h['w'] > .5 else .06
            for off, rr in ((-.004, .017), (self.t + .004, .015)):
                P = [self.at(self.cols[i], self.rows[j], off) for i, j in ring]
                P = [p for k, p in enumerate(P) if math.dist(p, P[k - 1]) > .02]
                Q = []
                for k, p in enumerate(P):
                    a, b = P[k - 1], P[(k + 1) % len(P)]
                    da, db = math.dist(a, p), math.dist(b, p)
                    if sum((p[m] - a[m]) * (b[m] - p[m]) for m in range(3)) / da / db > .5: Q.append(p); continue
                    u, w = (tuple(p[m] + (o[m] - p[m]) * min(R / d, .5) for m in range(3)) for o, d in ((a, da), (b, db)))
                    mid = tuple(.25 * u[m] + .5 * p[m] + .25 * w[m] for m in range(3))
                    mid = tuple(mid[m] + (p[m] - mid[m]) * .25 for m in range(3))
                    Q += [u, mid, w]
                    if off < 0:                                # the corner is filled in, so that the opening is round
                        d = .92 * self.t
                        nx = (0, -1 if h['side'] == 'N' else 1, 0) if h['side'] in 'NS' else (1 if h['side'] == 'W' else -1, 0, 0)
                        T = [p, u, mid, w]
                        v = [tuple(x[m] + nx[m] * .004 for m in range(3)) for x in T] + [tuple(x[m] + nx[m] * d for m in range(3)) for x in T]
                        (frame or s).add(v, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], fcol)
                if h['z0'] <= .01 and off > 0: continue
                (frame or s).tube(Q, rr, fcol, 6, loop=True)
            if glass and h.get('pane', True):
                cloth = h.get('cloth')
                v, f, c = [], [], []
                jx = {}
                def gv(i, j, off):
                    if i in (0, nc - 1): j = min(j, nr - 1 - j)
                    if (i, j, off) not in jx: jx[(i, j, off)] = len(v); v.append(self.at(self.cols[i], self.rows[j], off))
                    return jx[(i, j, off)]
                for i, j in cells:
                    P = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                    for off in (self.t * .45, self.t * .75):
                        q = [gv(a, b, off) for a, b in P]
                        q = [x for m, x in enumerate(q) if x != q[m - 1]]
                        f.append(q if off < self.t * .5 else q[::-1]); c.append(shade(cloth, .9 + .2 * ((i + j) % 2)) if cloth and i in (I[0], I[-1]) else (.16, .18, .20, 1.))
                glass.add(v, f, c, closed=False)
        if not seams: return
        n = nr
        for y in self.ribs:
            for off in ((-.001, self.t + .001) if lining is not paint else (-.001,)):
                run = []
                for j in range(1, nr - 1):
                    p = self.at(('B', y), self.rows[j], off)
                    bad = any(h['side'] in 'WE' and (h['side'] == 'W') == (self.rows[j][0] < 0) and abs(y - h['c']) < h['w'] / 2 + .02 and h['z0'] - .02 < p[2] < h['z1'] + .02 for h in self.holes)
                    if bad:
                        if len(run) > 1: s.tube(run, .006, shade(ALU, .85) if off < 0 else shade(lining(1, y, 1), .85), 4)
                        run = []
                    else: run.append(p)
                if len(run) > 1: s.tube(run, .006, shade(ALU, .85) if off < 0 else shade(lining(1, y, 1), .85), 4)
        if rivets:
            for y in self.ribs:
                for off, sg in (((-.001, 1), (self.t + .001, -1)) if lining is not paint else ((-.001, 1),)):
                    for j in range(1, nr - 2):
                        a, b = self.at(('B', y), self.rows[j], off), self.at(('B', y), self.rows[j + 1], off)
                        m = max(1, int(math.dist(a, b) / .11))
                        if self.rows[j + 1][2] <= self.zs and any(h['side'] in 'WE' and abs(y - h['c']) < h['w'] / 2 + .05 for h in self.holes): continue
                        nn = (-(b[2] - a[2]), 0, b[0] - a[0]); q = math.hypot(nn[0], nn[2]) or 1; nn = (nn[0] / q * sg, 0, nn[2] / q * sg)
                        for k in range(m):
                            c = [a[d] + (b[d] - a[d]) * (k + .5) / m for d in range(3)]
                            for dy in (-.025, .025):
                                e = ((b[0] - a[0]) / q * .008, 0, (b[2] - a[2]) / q * .008)
                                v = [(c[0] + e[0], c[1] + dy, c[2] + e[2]), (c[0], c[1] + dy + .008, c[2]), (c[0] - e[0], c[1] + dy, c[2] - e[2]), (c[0], c[1] + dy - .008, c[2]), (c[0] + nn[0] * .006, c[1] + dy, c[2] + nn[2] * .006)]
                                s.add(v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]], shade(paint(1, y, 1) if off < 0 else lining(1, y, 1), 1.1))

    def section(self, y, off=0., n=0):
        """the outline of the body across it at y, for a partition: (x, z) from the west sill over the roof to the east one"""
        if y < self.E: c = ('S', max(0., 1 - ((self.E - y) / self.E) ** self.p) ** (1 / self.p))
        elif y > self.L - self.E: c = ('N', max(0., 1 - ((y - self.L + self.E) / self.E) ** self.p) ** (1 / self.p))
        else: c = ('B', y)
        return [(p[0], p[2]) for p in (self.at(c, r, off) for r in self.rows)]

    def under(self, s, ground, col=ALU_DK, axles=((.52, 2),), track=None, hitch='S', skirt=False, r=.35, jacks=True, tanks=True):
        """what carries it: a belly, wheels, jacks on blocks, the A of the hitch with its two gas bottles. axles: (where along it 0..1, how many)"""
        W, L, zb, E = self.W, self.L, self.zb, self.E
        s.box((0, L / 2, zb + .02), (1.7 * W, L - E * .9, .10), shade(col, .8), ch=.01)
        for k in (-.6, .6): s.box((k * W, L / 2, zb - .07), (.07, L - E, .12), shade(col, .6), ch=0)
        for a, n in axles:
            for i in range(n):
                y = L * a + (i - (n - 1) / 2) * (2 * r + .12)
                for k in (-1, 1):
                    with s.at((k * (W - .11), y, ground + r), yaw=90): s.wheel((0, 0, 0), r, .19, hub=shade(ALU, 1.05), out=-k)
                    P = [(y + (r + .07) * math.cos(b), ground + r + (r + .07) * math.sin(b)) for b in [math.pi * m / 10 for m in range(11)]]
                    s.tube([(k * (W + .006), a_, min(b_, 10)) for a_, b_ in P], .018, col, 6)
                s.rod((-W + .15, y, ground + r), (W - .15, y, ground + r), .035, shade(col, .6), 8)
        y0, k = (0., -1) if hitch == 'S' else (L, 1)
        for x in (-.6, .6): s.bar((x * W, y0 - k * .25, zb - .06), (0, y0 + k * 1.05, zb - .06), .07, .10, shade(col, .7))
        s.box((0, y0 + k * 1.12, zb - .05), (.12, .26, .12), shade(col, .6), ch=.01); s.rod((0, y0 + k * 1.0, zb), (0, y0 + k * 1.0, ground + .10), .03, STEEL, 10); s.box((0, y0 + k * 1.0, ground + .05), (.30, .30, .10), (.44, .40, .36, 1.), ch=.01); s.rod((0, y0 + k * 1.0, zb), (0, y0 + k * 1.0, zb + .30), .022, STEEL, 8)
        if tanks:
            for x in (-.17, .17): s.lathe([(0, 0), (.13, 0), (.145, .02), (.145, .52), (.12, .60), (.05, .63), (.05, .70), (.03, .71), (0, .71)], (.62, .60, .54, 1.), 18, c=(x, y0 + k * .52, zb - .01))
            s.box((0, y0 + k * .52, zb - .02), (.66, .34, .03), col, ch=0)
        if jacks:
            for x in (-.68, .68):
                for y in (E * .8, L - E * .8): s.prism([(-.14, 0), (.14, 0), (.03, zb - ground - .02), (-.03, zb - ground - .02)], .10, STEEL, 'x', (x * W, y, ground)); s.box((x * W, y, ground + .03), (.34, .36, .09), (.42, .34, .26, 1.), ch=.01)

    def leaf(self, s, h, deg, col, hinge=1, lit=True):
        """the door of the opening h, hung on its north (1) or south (-1) edge, open by deg"""
        k = 1 if h['side'] == 'E' else -1
        w, z0, z1 = h['w'] - .03, h['z0'] + .015, h['z1'] - .015
        r = .09
        def rr(a, b, c, d, r): return [(p + r * math.cos(t), q + r * math.sin(t)) for p, q, t0 in ((b - r, d - r, 0), (a + r, d - r, 1), (a + r, c + r, 2), (b - r, c + r, 3)) for t in [math.pi / 2 * (t0 + m / 4) for m in range(5)]]
        with s.at((k * (self.W - .01), h['c'] + hinge * h['w'] / 2, 0), yaw=k * hinge * deg):
            u = lambda a: -hinge * a
            P = [(u(a), b) for a, b in rr(.015, w, z0, z1, r)]
            s.prism(P, .045, col, 'x'); s.prism([(u(a), b) for a, b in rr(.05, w - .035, z0 + .04, z0 + .78, .05)], .060, shade(col, .95), 'x')
            m = (z0 + z1) / 2 + .32
            s.tube([(k * .026, u(a), b) for a, b in rr(.14, w - .12, m - .28, m + .30, .06)], .012, ALU_DK, 6, loop=True); s.tube([(-k * .026, u(a), b) for a, b in rr(.14, w - .12, m - .28, m + .30, .06)], .012, ALU_DK, 6, loop=True)
            s.prism([(u(a), b) for a, b in rr(.14, w - .12, m - .28, m + .30, .06)], .050, (.22, .25, .28, 1.), 'x')
            for e in (-1, 1): s.lathe([(0, 0), (.035, 0), (.03, .012), (.012, .02), (.012, .05), (.024, .056), (.024, .07), (0, .075)] if e * k > 0 else [(0, 0), (.035, 0), (.03, -.012), (.012, -.02), (.012, -.05), (.024, -.056), (.024, -.07), (0, -.075)], STEEL, 14, 'x', (e * k * .022 * (1 if e * k > 0 else 1) if e * k > 0 else -.022, u(w - .06), z0 + .92))


def awning(s, x0, x1, y0, y1, z0, z1, ground, col=(.56, .48, .37, 1.), wood=(.36, .26, .17, 1.), seed=0, sag=.06):
    """a cloth on two posts: fixed to the wall at x0, z0, its outer edge at x1, z1, a scalloped hem"""
    g = random.Random(seed)
    s.cloth(lambda a, b: (x0 + (x1 - x0) * a, y0 + (y1 - y0) * b, z0 + (z1 - z0) * a - sag * math.sin(math.pi * a) * (1 + .4 * math.sin(b * 9)) ), 10, 20, .02, col, paint=lambda a, b: shade(col, 1.12 if int(b * 9) % 2 else .92))
    s.cloth(lambda a, b: (x1 + .01, y0 + (y1 - y0) * b, z1 - a * (.13 + .05 * abs(math.sin(b * 9 * math.pi)))), 3, 54, .02, shade(col, .9), paint=lambda a, b: shade(col, 1.12 if int(b * 9) % 2 else .92))
    for y in (y0 + .06, y1 - .06):
        s.rod((x1 - .02, y, ground), (x1 - .02, y, z1 + .02), .032, wood, 10); s.rod((x1 - .02, y, z1 - .30), (x0 + .02, y, z0 - .12), .016, wood, 8)
        s.lathe([(0, 0), (.11, 0), (.10, .05), (.04, .07), (0, .07)], (.44, .38, .32, 1.), 12, c=(x1 - .02, y, ground))
    s.rod((x1, y0, z1), (x1, y1, z1), .022, wood, 8)


def steps(s, x, y, ground, top, w=.95, n=3, tread=.28, wood=(.40, .29, .19, 1.), deck=0., rail=True, seed=0):
    """a small porch of planks against the wall at x (going toward +x), its steps down to the ground on the same side. deck: how deep it is"""
    g = random.Random(seed)
    if deck:
        for i in range(int(deck / .14)): s.box((x + .07 + .14 * i, y, top - .02), (.132, w + .5, .035), shade(wood, g.uniform(.85, 1.15)), ch=.004)
        for u in (.08, deck - .08):
            for v in (-w / 2 - .2, w / 2 + .2): s.box((x + u, y + v, (ground + top) / 2 - .02), (.08, .08, top - ground - .03), shade(wood, .8), ch=.004)
        for v in (-w / 2 - .22, w / 2 + .22): s.box((x + deck / 2, y + v, top - .10), (deck, .03, .13), shade(wood, .85), ch=.004)
    h = (top - ground) / (n + 1)
    for i in range(n):
        z = top - h * (i + 1); X = x + deck + tread * (i + .5)
        s.box((X, y, z - .02), (tread + .02, w, .04), shade(wood, g.uniform(.9, 1.15)), ch=.005)
        s.box((X + tread / 2 - .02, y, (z + max(ground, z - h)) / 2 - .02), (.025, w - .06, h - .02), shade(wood, .75), ch=0)
    for v in (-w / 2 + .03, w / 2 - .03): s.prism([(x + deck, ground), (x + deck + tread * n, ground), (x + deck + tread * n, ground + h * .7), (x + deck, top - .06)], .04, shade(wood, .7), 'y', (0, y + v, 0))
    if rail and deck:
        for u in (.08, deck - .06): s.box((x + u, y + w / 2 + .21, top + .42), (.055, .055, .88), wood, ch=.005)
        s.bar((x + .02, y + w / 2 + .21, top + .86), (x + deck, y + w / 2 + .21, top + .86), .07, .04, wood); s.bar((x + .02, y + w / 2 + .21, top + .42), (x + deck, y + w / 2 + .21, top + .42), .05, .03, wood)


def blinds(s, w, z0, z1, drawn, col=(.62, .50, .34, 1.), tilt=28., at=-.05):
    """slatted blinds in a wall frame (the room toward -y): slats let down from z1 to z1 - drawn, the rest bunched at the bottom of them"""
    s.box((0, at, z1 + .02), (w + .05, .06, .045), shade(col, 1.1), ch=.006)
    n = max(3, int(drawn / .042))
    for i in range(n): s.box((0, at, z1 - .020 - .042 * (i + .5)), (w, .040, .0035), shade(col, .92 + .12 * (i % 3) / 2), roll=tilt, ch=0)
    b = z1 - .025 - .042 * n
    for i in range(int((z1 - z0 - drawn) / .042 * .5)): s.box((0, at, b - .006 * (i + 1)), (w, .042, .0045), shade(col, .95), ch=0)
    b -= .006 * (int((z1 - z0 - drawn) / .042 * .5) + 2); s.box((0, at, b), (w + .01, .045, .016), shade(col, 1.1), ch=.004)
    for u in (-.36, .36): s.rod((u * w, at - .021, z1), (u * w, at - .021, b), .0035, shade(col, .8), 5); s.rod((u * w, at + .021, z1), (u * w, at + .021, b), .0035, shade(col, .8), 5)
    s.rod((w * .42, at - .03, z1), (w * .42, at - .03, z1 - .42), .003, (.7, .66, .56, 1.), 5); s.lathe([(0, 0), (.008, 0), (.006, .04), (0, .045)], (.5, .4, .3, 1.), 8, c=(w * .42, at - .03, z1 - .46))
