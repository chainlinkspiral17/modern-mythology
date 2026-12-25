#!/usr/bin/env python3
"""land_a.py — the country round the Volume 5 places (the theme park way: see land.py). DRAFT 1 (2026-12-24).
Near things at true size, then fronts in layers, each smaller and nearer than in life. Nothing here has a name:
what the text gives is in the plans' "more"; the rest is plain country that fits it.

  python3 godot/tools/splat/land_a.py [name ...]        # writes stages/land_*.json, read by PlaceCapture.gd --add

stages/ground_graustark.json is the height of the game's own Graustark every 6 m (from its triangles), so that
what is added stands on it.
Next (draft 2): the author's eye on the first paintings; shops and houses with a second storey; more kinds of car.
"""
import json, math, os, sys
from land import Land
from stages import HERE


def heights(name='ground_graustark'):
    G = json.load(open('%s/stages/%s.json' % (HERE, name))); H, s, x0, z0, n, m = G['h'], G['step'], G['x'], G['z'], G['n'], G['m']
    def g(x, z):
        a, b = min(max((x - x0) / s, 0), n - 1.001), min(max((z - z0) / s, 0), m - 1.001); i, j = int(a), int(b); a -= i; b -= j; k = lambda p, q: H[q * n + p] / 100.
        return (k(i, j) * (1 - a) + k(i + 1, j) * a) * (1 - b) + (k(i, j + 1) * (1 - a) + k(i + 1, j + 1) * a) * b
    return g


class LandA(Land):
    """more of the kit: things that turn. Yaw 0 has its front to +z, 90 to +x, 180 to -z"""
    WOOD = ['#c9bda4', '#b7b59c', '#c2a58e', '#a9b3b0', '#cfc6b4', '#b3a07e', '#9fae9a']
    def at(self, x, z, yaw): c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return lambda a, b: (x + a * c + b * s, z - a * s + b * c)
    def pick(self, *c): return self.r.choice(c)

    def gable(self, x, y, z, w, d, rise, yaw, wall, roof, over=.45):
        """a pitched roof, its ridge along the local z, and the wall under it"""
        p = self.at(x, z, yaw); a = math.atan2(rise, w / 2); L = (w / 2 + over) / math.cos(a)
        for i in range(6): self.box(x, y + rise * (i + .5) / 6, z, w * (1 - (i + 1) / 6) + .02, rise / 6 + .02, d - .02, wall, yaw=yaw)
        for s in (-1, 1): q = p(s * (w / 2 + over) / 2, 0); self.box(q[0], y + rise - math.tan(a) * (w / 2 + over) / 2 + .07, q[1], L, .14, d + 2 * over, roof, yaw=yaw, roll=-s * math.degrees(a))

    def house(self, x, z, yaw=0, w=7.4, d=10.5, h=3.1, col=None, roof=None, porch=True, lit=0., y=None, stone=False):
        """a small wooden house on piers: porch, door, two windows, a chimney"""
        y = self.g(x, z) if y is None else y; col = col or self.r.choice(self.WOOD); roof = roof or self.pick('#6a5b52', '#77716b', '#5c5652', '#7a5a4a'); p = self.at(x, z, yaw); f = .55; t = '#e6e0d2'
        self.box(x, y + f / 2 - .4, z, w - .3, f + .8, d - .3, '#7d766c', yaw=yaw); self.box(x, y + f + h / 2, z, w, h, d, col, yaw=yaw); self.gable(x, y + f + h, z, w, d, w * .27, yaw, col, roof)
        def on(a, b, yy, ww, hh, dd, c, turn=0): q = p(a, b); self.box(q[0], y + f + yy, q[1], ww, hh, dd, c, yaw=yaw + turn)
        for a in (-w * .30, w * .30): on(a, d / 2 + .03, 1.55, 1.1, 1.5, .08, t); on(a, d / 2 + .07, 1.55, .9, 1.3, .06, '#e8b45a' if self.r.random() < lit else '#565a5e')
        on(0, d / 2 + .04, 1.05, 1.0, 2.1, .08, self.pick('#6b3f34', '#4a5a52', '#5b4a3c', '#3f4e5e'))
        for s in (-1, 1):
            for b in (-d * .28, d * .1): on(s * (w / 2 + .03), b, 1.55, 1.1, 1.4, .08, t, 90); on(s * (w / 2 + .07), b, 1.55, .9, 1.2, .06, '#e8b45a' if self.r.random() < lit else '#565a5e', 90)
        if porch:
            on(0, d / 2 + 1.1, -.08, w * .94, .16, 2.2, '#8a7a68'); on(0, d / 2 + 1.15, -.4, w * .9, .5, 2.0, '#6d6459'); on(0, d / 2 + 2.6, -.32, 1.6, .22, .8, '#8a7a68')
            for a in (-w * .43, -w * .15, w * .15, w * .43): on(a, d / 2 + 2.05, 1.2, .13, 2.45, .13, t)
            q = p(0, d / 2 + 1.1); self.box(q[0], y + f + 2.62, q[1], w, .12, 2.7, roof, yaw=yaw, pitch=9)
        q = p(w * .2, -d * .2); self.box(q[0], y + f + h + w * .24, q[1], .6, 1.5, .6, '#8a5a48', yaw=yaw)

    def shop(self, x, z, yaw, w, d, h, col, floors=1, lit=.0, awning=None, y=None):
        """a brick front of a small town: parapet, show windows, an awning, windows above"""
        y = self.g(x, z) if y is None else y; p = self.at(x, z, yaw); on = lambda a, b, yy, ww, hh, dd, c, **k: (lambda q: self.box(q[0], y + yy, q[1], ww, hh, dd, c, yaw=yaw, **k))(p(a, b))
        on(0, 0, h / 2 - .4, w, h + .8, d, col); on(0, d / 2 - .1, h + .35, w + .1, .7, .4, col); on(0, d / 2, h + .75, w + .3, .16, .6, '#8a7f70'); on(0, d / 2 + .06, h - .35, w * .9, .22, .12, '#a59683')
        n = max(1, round(w / 4.2)); s = w / n
        for i in range(n):
            a = w * ((i + .5) / n - .5)
            if i == n // 2: on(a - s * .22, d / 2 + .05, 1.15, 1.0, 2.3, .1, '#4d4038'); on(a + s * .2, d / 2 + .05, 1.55, s * .42, 1.7, .08, '#e8b45a' if self.r.random() < lit else '#5c6468')
            else: on(a, d / 2 + .05, 1.5, s * .8, 1.9, .08, '#e8b45a' if self.r.random() < lit else '#5c6468'); on(a, d / 2 + .06, .3, s * .84, .6, .1, '#7a6a5c')
            for f in range(1, floors): on(a, d / 2 + .05, .9 + f * 3.4 + .8, 1.1, 1.8, .08, '#e8b45a' if self.r.random() < lit else '#4a4e54'); on(a, d / 2 + .1, f * 3.4 + .72, 1.4, .14, .2, '#a59683')
        if awning: on(0, d / 2 + .9, 2.95, w * .94, .1, 1.9, awning, pitch=16)
        q = p(w * .25, -d * .2); self.box(q[0], y + h + .5, q[1], 1.6, 1.0, 1.6, '#8a857c', yaw=yaw)

    def car(self, x, z, yaw=0, col='#7a8088', kind='car', y=None):
        """yaw 0: along z, its nose to +z"""
        y = self.g(x, z) if y is None else y; p = self.at(x, z, yaw); on = lambda a, b, yy, ww, hh, dd, c: (lambda q: self.box(q[0], y + yy, q[1], ww, hh, dd, c, yaw=yaw))(p(a, b))
        on(0, 0, .62, 1.8, .62, 4.6, col)
        if kind == 'pickup': on(0, .35, 1.2, 1.6, .6, 1.5, '#4a5056'); on(0, .35, 1.52, 1.62, .1, 1.5, col); [on(s * .85, -1.35, 1.02, .1, .3, 1.8, col) for s in (-1, 1)]
        else: on(0, -.2, 1.15, 1.55, .5, 2.2, '#4a5056'); on(0, -.2, 1.42, 1.5, .08, 1.9, col)
        for a in (-.8, .8):
            for b in (-1.4, 1.45): q = p(a, b); self.cyl(q[0], y + .33, q[1], .66, .24, .66, '#2c2a2c', yaw=yaw, roll=90)

    def strip(self, p, q, w, col, lift=.03, t=.5, step=6., g=None):
        """a road, a walk, a stripe: it follows the ground"""
        L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int(L / step)); g = g or self.g; yaw = math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])); last = None
        for i in range(n + 1):
            x, z = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n; c = (x, g(x, z), z)
            if last: l = L / n; dy = c[1] - last[1]; self.box((c[0] + last[0]) / 2, (c[1] + last[1]) / 2 + lift - t / 2, (c[2] + last[2]) / 2, w, t, math.hypot(l, dy) + .06, col, yaw=yaw, pitch=-math.degrees(math.atan2(dy, l)))
            last = c

    def fence(self, p, q, kind='picket', col='#ddd6c8', h=1.0):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); s = dict(picket=.5, rail=2.6, wire=3.4, board=2.4)[kind]; n = max(1, int(L / s)); yaw = math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])); last = None
        for i in range(n + 1):
            x, z = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n; y = self.g(x, z); post = kind != 'picket' or i % 5 == 0; k = .11 if post else .05; self.box(x, y + h / 2, z, k, h * (1.08 if post else 1), k if post else .14, col, yaw=yaw)
            if last:
                for r in dict(picket=(.3, .78), rail=(.45, .9), wire=(.97,), board=(.5,))[kind]: self.bar((last[0], last[1] + h * r, last[2]), (x, y + h * r, z), .06 if kind != 'wire' else .045, col)
                if kind == 'board': self.box((x + last[0]) / 2, (y + last[1]) / 2 + h * .5, (z + last[2]) / 2, .05, h * .96, L / n - .05, col, yaw=yaw)
            last = (x, y, z)

    def bush(self, x, z, k, col=None):
        y = self.g(x, z); col = col or self.pick('#55673a', '#4c6a34', '#5f6b45')
        for i in range(4): a = i * 1.7 + self.u(0, 1); q = k * self.u(.55, .85); r = k * (.42 if i else 0); self.add('ball', x + math.cos(a) * r, y + q * .34, z + math.sin(a) * r, q * 1.25, q * self.u(.8, 1.1), q * 1.2, col)
    def bushes(self, p, q, n, lo=.7, hi=1.5, wide=1.): [self.bush(p[0] + (q[0] - p[0]) * (i + self.u(.1, .9)) / n + self.u(-wide, wide) * (abs(q[1] - p[1]) > abs(q[0] - p[0])), p[1] + (q[1] - p[1]) * (i + self.u(.1, .9)) / n + self.u(-wide, wide) * (abs(q[0] - p[0]) >= abs(q[1] - p[1])), self.u(lo, hi)) for i in range(n)]

    def liveoak(self, x, z, h, moss=True, col=('#4a573a', '#54613f', '#43503a')):
        """low, wide, heavy: the oak of this country"""
        y = self.g(x, z); self.cyl(x, y + h * .22, z, h * .12, h * .5, h * .12, '#5f5348')
        for i in range(5): a = i * 1.257 + self.u(0, .5); self.bar((x, y + h * .34, z), (x + math.cos(a) * h * .34, y + h * .6, z + math.sin(a) * h * .34), h * .045, '#5f5348')
        for i in range(9): a = i * .7 + self.u(-.2, .2); r = h * self.u(.40, .54); k = h * self.u(.30, .42); self.add('ball', x + math.cos(a) * r, y + h * self.u(.55, .68), z + math.sin(a) * r, k, k * .72, k, self.r.choice(col))
        for i in range(6): a = i * 1.05 + self.u(-.2, .2); r = h * self.u(.18, .28); k = h * self.u(.36, .46); self.add('ball', x + math.cos(a) * r, y + h * self.u(.72, .84), z + math.sin(a) * r, k, k * .72, k, self.r.choice(col))
        self.add('ball', x, y + h * .70, z, h * .62, h * .42, h * .62, col[2])
        if moss:
            for i in range(9): a = self.u(0, 6.3); r = h * self.u(.3, .62); self.box(x + math.cos(a) * r, y + h * .5, z + math.sin(a) * r, .12, h * self.u(.1, .2), .12, '#8b8d7a')

    def pine(self, x, z, h, col=('#46553c', '#3f4e38')):
        y = self.g(x, z); self.cyl(x, y + h * .4, z, h * .028, h * .8, h * .028, '#6b5344')
        for i in range(8): a = i * 2.4 + self.u(0, .8); k = i / 7; r = h * (.11 - .085 * k); self.add('ball', x + math.cos(a) * r, y + h * (.56 + .42 * k), z + math.sin(a) * r, h * (.21 - .12 * k), h * .085, h * (.21 - .12 * k), self.r.choice(col))
    def pines(self, p, q, n, lo, hi, wide=6): [self.pine(p[0] + (q[0] - p[0]) * i / max(1, n - 1) + self.u(-wide, wide), p[1] + (q[1] - p[1]) * i / max(1, n - 1) + self.u(-wide, wide), self.u(lo, hi)) for i in range(n)]

    def lamp(self, x, z, h=5.5, yaw=0): y = self.g(x, z); q = self.at(x, z, yaw)(0, 1.1); self.cyl(x, y + h / 2, z, .13, h, .13, '#4a4a4c'); self.bar((x, y + h - .1, z), (q[0], y + h, q[1]), .08, '#4a4a4c'); self.box(q[0], y + h - .02, q[1], .3, .14, .6, '#ffd890', yaw=yaw)


    # what a sinkhole left of a town
    def rubble(self, x, z, r, n, cols=('#8a7f74', '#9a8d7e', '#7a6a60', '#8f6a58', '#6f6a66'), big=1.4):
        for i in range(n): a, d = self.u(0, 6.3), r * math.sqrt(self.u(0, 1)); px, pz = x + math.cos(a) * d, z + math.sin(a) * d; k = self.u(.25, big) * (1.15 - .7 * d / r); self.box(px, self.g(px, pz) + k * .2, pz, k * 1.3, k * .8, k, self.r.choice(cols), yaw=self.u(0, 90), pitch=self.u(-28, 28), roll=self.u(-20, 20))

    def wall(self, p, q, h, col, floors=1, broken=.5, gap=None, y=None, t=.36):
        """a standing wall with nothing behind it: window holes, a ragged top"""
        L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(2, round(L / 1.15)); yaw = math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])) - 90; k = 1 - broken * self.u(.2, .8); s = L / n
        for i in range(n):
            a = (i + .5) / n; x, z = p[0] + (q[0] - p[0]) * a, p[1] + (q[1] - p[1]) * a; b = self.g(x, z) if y is None else y; k = min(1, max(1 - broken, k + self.u(-.24, .24) * broken * 1.6)); H = h * k; self_hole = i % 3 == 1; f = h / floors
            if gap is not None and abs(a - gap) * L < 1.2: self.box(x, b + max(2.5, H * .5 + 1.2), z, s + .02, max(.4, H - 2.4), t, col, yaw=yaw); continue
            if not self_hole: self.box(x, b + H / 2 - .3, z, s + .02, H + .6, t, col, yaw=yaw); continue
            e = 0.
            for m in range(floors + 1):                      # the strips between one floor's windows and the next
                lo, hi = (0 if m == 0 else (m - 1) * f + f * .74), (m * f + f * .30 if m < floors else h); lo, hi = max(lo, 0) - (.6 if m == 0 else 0), min(hi, H)
                if hi > lo + .05: self.box(x, b + (lo + hi) / 2, z, s + .02, hi - lo, t, col, yaw=yaw)

    def shell(self, x, z, yaw, w, d, h, col, floors=1, broken=.55, sides='fblr', heap=True, y=None):
        """a building with its roof and floors gone"""
        p = self.at(x, z, yaw); c = [p(-w / 2, d / 2), p(w / 2, d / 2), p(w / 2, -d / 2), p(-w / 2, -d / 2)]
        for k, i, j in (('f', 0, 1), ('r', 1, 2), ('b', 2, 3), ('l', 3, 0)):
            if k in sides: self.wall(c[i], c[j], h, col, floors, broken, .5 if k == 'f' else None, y)
        if heap: self.rubble(*p(self.u(-.2, .2) * w, self.u(-.2, .2) * d), min(w, d) * .42, 14); self.rubble(*p(self.u(-.3, .3) * w, d * .55), 2.6, 8, big=.9)
        if floors > 1: a, b = p(-w / 2, 0), p(w / 2, self.u(-2, 2)); g = self.g(x, z) if y is None else y; self.bar((a[0], g + h / floors, a[1]), (b[0], g + h / floors * self.u(.4, 1), b[1]), .28, '#7a4632')

    def husk(self, x, z, w, d, h, col='#8c857c', yaw=0, lean=0., gone=.35):
        """a concrete frame of several floors, its walls fallen out, its top broken away"""
        y = self.g(x, z); f = 3.5; n = int(h / f); m = max(2, round(w / 4.5)); p = self.at(x, z, yaw)
        for i in range(n + 1): k = 1 if i < n * (1 - gone) else self.u(.35, .8); q = p(-w * (1 - k) / 2 * (1 if self.r.random() < .8 else -1), 0); self.box(q[0], y + i * f, q[1], w * k, .4, d, col, yaw=yaw, roll=lean + (self.u(-3, 3) if i > n * (1 - gone) else 0))
        for i in range(n):
            for a in range(m + 1):
                if i > n * (1 - gone) and self.r.random() < .5: continue
                for b in (-1, 1): q = p(w * (a / m - .5) * .96, b * d * .46); self.box(q[0], y + (i + .5) * f, q[1], .5, f, .5, col, yaw=yaw, roll=lean)
            for a in range(m):
                if self.r.random() < .42 and i <= n * (1 - gone): q = p(w * ((a + .5) / m - .5), d * .47); self.box(q[0], y + (i + .5) * f - self.u(0, .8), q[1], w / m - .4, f * self.u(.4, .95), .2, self.pick('#8f6a58', '#7d756c', '#9a8d7e'), yaw=yaw)

    def reeds(self, x0, x1, z0, z1, n, h=1.1, col=('#7f8a55', '#8f9460', '#6b7a4a'), y=None):
        for i in range(n):
            x, z = self.u(x0, x1), self.u(z0, z1); b = self.g(x, z) if y is None else y; k = h * self.u(.6, 1.2)
            for j in range(6): q = k * self.u(.6, 1); self.box(x + self.u(-.3, .3), b + q * .47, z + self.u(-.3, .3), .045, q, .045, self.r.choice(col), roll=self.u(-7, 7), pitch=self.u(-7, 7))

    def snag(self, x, z, h):
        """a dead tree"""
        y = self.g(x, z); q = (x + self.u(-.08, .08) * h, y + h * .6, z + self.u(-.08, .08) * h); self.bar((x, y - .2, z), q, h * .045, '#7a7068')
        for i in range(6): a = self.u(0, 6.3); b = self.u(.3, 1); m = tuple(p + (r - p) * b for p, r in zip((x, y, z), q)); self.bar(m, (m[0] + math.cos(a) * h * .22, m[1] + h * self.u(.12, .34), m[2] + math.sin(a) * h * .22), h * .018, '#7a7068')

    def broken_road(self, p, q, w, col='#6d6862', size=3.4, miss=.14):
        """old pavement in slabs, some gone, some tipped"""
        L = math.hypot(q[0] - p[0], q[1] - p[1]); n = int(L / size); m = max(1, round(w / size)); yaw = math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])); c, d = (q[0] - p[0]) / L, (q[1] - p[1]) / L
        for i in range(n):
            for j in range(m):
                if self.r.random() < miss: continue
                a, b = (i + .5) * L / n, ((j + .5) / m - .5) * w; x, z = p[0] + c * a - d * b, p[1] + d * a + c * b; self.box(x, self.g(x, z) - .10 + self.u(0, .05), z, w / m - self.u(.08, .4), .3, L / n - self.u(.08, .4), self.pick(col, '#76706a', '#645f5a'), yaw=yaw + self.u(-3, 3), pitch=self.u(-1.6, 1.6), roll=self.u(-1.6, 1.6))

    def skirt(self, side, at, a, b, deep=200, step=24, col='#6d6656', drop=.0):
        """the ground goes on where the set's own ends. side: 'n' 's' 'e' 'w'"""
        for i in range(int((b - a) / step)):
            m = a + (i + .5) * step; y = (self.g(m, at) if side in 'ns' else self.g(at, m)) - drop; o = at + deep / 2 * (1 if side in 'se' else -1); self.box(*((m, y - .5, o, step + .1, 1, deep) if side in 'ns' else (o, y - .5, m, deep, 1, step + .1)), col)

    def ripple(self, x, z, r, y): self.cyl(x, y, z, r, .03, r * .8, self.pick('#6d8054', '#7a8a5a', '#5f7350'))

    def rows(self, x0, x1, z0, z1, h, gap, col, along='x', piece=9.):
        """a field in rows: cane, corn, whatever stands in lines"""
        n = int(((z1 - z0) if along == 'x' else (x1 - x0)) / gap)
        for i in range(n):
            a, b = (x0, x1) if along == 'x' else (z0, z1); m = max(1, int((b - a) / piece)); o = (z0 if along == 'x' else x0) + (i + .5) * gap
            for j in range(m):
                k = h * self.u(.82, 1.1); t = a + (j + .5) * (b - a) / m; x, z = (t, o) if along == 'x' else (o, t); L = (b - a) / m - self.u(0, .3); self.box(x, self.g(x, z) + k / 2 - .1, z, *((L, k, gap * .5) if along == 'x' else (gap * .5, k, L)), self.r.choice(col))

    def crag(self, x, z, r, h, y=0., col=('#5f5e5e', '#6a6763', '#565758', '#726e68'), n=5):
        """a rock standing up: blocks, each smaller and turned"""
        for i in range(n):
            k = 1 - i / n * .72; a = self.u(0, 6.3); o = r * .22 * (1 - k * .5); self.box(x + math.cos(a) * o, y + h * (i + .5) / n - .2, z + math.sin(a) * o, 2 * r * k * self.u(.8, 1.05), h / n * 1.35, 2 * r * k * self.u(.75, 1), self.r.choice(col), yaw=self.u(0, 90), pitch=self.u(-9, 9), roll=self.u(-9, 9))

    def firs(self, p, q, n, lo, hi, wide=6):
        for i in range(n): t = (i + self.u(.1, .9)) / n; x, z = p[0] + (q[0] - p[0]) * t + self.u(-wide, wide), p[1] + (q[1] - p[1]) * t + self.u(-wide, wide); self.fir(x, z, self.u(lo, hi), self.g(x, z) - .3)


    def ranch(self, x, z, yaw=0, w=14, d=9, h=2.9, col=None, roof=None, lit=0., garage=True, y=None):
        """a suburban house: low and long, its ridge along the street, a garage door at one end"""
        y = self.g(x, z) if y is None else y; col = col or self.pick('#c9bda4', '#a9b3b0', '#b9907a', '#d2cabb', '#9fae9a', '#8fa0ac'); roof = roof or self.pick('#5a5450', '#6a5b52', '#4f5254'); p = self.at(x, z, yaw)
        def on(a, b, yy, ww, hh, dd, c, turn=0): q = p(a, b); self.box(q[0], y + yy, q[1], ww, hh, dd, c, yaw=yaw + turn)
        self.box(x, y + h / 2, z, w, h + .3, d, col, yaw=yaw); self.gable(x, y + h, z, d, w, d * .24, yaw + 90, col, roof, .6); m = self.pick(-1, 1)
        if garage: on(m * w * .33, d / 2 + .04, 1.1, w * .24, 2.2, .08, '#e2ddd0'); on(m * w * .33, d / 2 + 3.4, -.02, w * .24, .08, 6.6, '#b9b3a8')
        on(m * w * .08, d / 2 + .04, 1.05, 1, 2.1, .08, self.pick('#6b3f34', '#4a5a52', '#3f4e5e'))
        for a in (-m * w * .14, -m * w * .36): on(a, d / 2 + .03, 1.5, 1.9, 1.4, .08, '#ece7da'); on(a, d / 2 + .07, 1.5, 1.7, 1.2, .06, '#e8b45a' if self.r.random() < lit else '#5f676c')
        for k in (-1, 1): on(k * (w / 2 + .03), 0, 1.5, 1.4, 1.3, .08, '#5f676c', 90)
        for a in (-m * w * .05, -m * w * .25, -m * w * .42): q = p(a, d / 2 + .8); self.add('ball', q[0], y + .4, q[1], 1.5, 1.1, 1.2, '#4c6238')
        q = p(-m * w * .2, -d * .1); self.box(q[0], y + h + d * .24, q[1], .8, 1.4, .8, '#8a5a48', yaw=yaw)

    def shade(self, x, z, h, col=('#56683c', '#4c6038', '#617246'), y=None):
        """a street tree: a clear trunk and a round full crown"""
        y = self.g(x, z) if y is None else y; self.cyl(x, y + h * .2, z, h * .045, h * .42, h * .045, '#5f5043'); self.add('ball', x, y + h * .68, z, h * .56, h * .54, h * .56, col[0])
        for i in range(8): a = i * 2.4; r = h * (.24 if i < 5 else .13); k = h * self.u(.26, .36); self.add('ball', x + math.cos(a) * r, y + h * (.54 + .055 * i), z + math.sin(a) * r, k, k * .86, k, self.r.choice(col))


    def tiles(self, x0, x1, z0, z1, c, h, cols, thick=1.6):
        """ground that is not flat: slabs of c metres, each tipped to its slope. h(x, z) or None to leave a hole"""
        n, m = max(1, round((x1 - x0) / c)), max(1, round((z1 - z0) / c)); a, b = (x1 - x0) / n, (z1 - z0) / m
        for i in range(n):
            for j in range(m):
                x, z = x0 + (i + .5) * a, z0 + (j + .5) * b; y = h(x, z)
                if y is None: continue
                p = -math.atan((h(x, z + b / 2) - h(x, z - b / 2)) / b); r = math.atan((h(x + a / 2, z) - h(x - a / 2, z)) / a * math.cos(p)); u = thick / 2
                self.box(x + u * math.sin(r), y - u * math.cos(r) * math.cos(p), z - u * math.cos(r) * math.sin(p), a / math.cos(r) + .12, thick, b / math.cos(p) + .12, self.r.choice(cols), roll=math.degrees(r), pitch=math.degrees(p))

    def ridge(self, p, q, n, lo, hi, y=0., col=('#7a6c72', '#84757a', '#70646c')):
        """mountains: long ridges lying one behind the other"""
        yaw = math.degrees(math.atan2(q[0] - p[0], q[1] - p[1]))
        for i in range(n):
            t = (i + self.u(.2, .8)) / n; h = self.u(lo, hi); k = h * 1.414; L = h * self.u(2.2, 4.4); w = self.u(1.5, 2.3)
            for j in range(3): f = (1, .72, .5)[j]; o = L * self.u(-.34, .34) * j; d = self.u(-.3, .3) * h * j; self.box(p[0] + (q[0] - p[0]) * t + o * math.sin(math.radians(yaw)) + d, y - h * .12, p[1] + (q[1] - p[1]) * t + o * math.cos(math.radians(yaw)), k * f, k * f, L * (1.2 - .2 * j), self.r.choice(col), yaw=yaw + self.u(-14, 14), roll=45, pitch=self.u(-5, 5))

    def joshua(self, x, z, h):
        y = self.g(x, z) - .1; q = (x, y + h * .45, z); self.bar((x, y, z), q, h * .075, '#5f5043'); T = []
        for i in range(4): a = i * 1.6 + self.u(0, .7); e = (q[0] + math.cos(a) * h * .22, q[1] + h * self.u(.16, .32), q[2] + math.sin(a) * h * .22); self.bar(q, e, h * .055, '#5f5043'); T.append(e)
        for e in T + [(x, y + h * .85, z)]: self.add('ball', e[0], e[1] + h * .05, e[2], h * .19, h * .17, h * .19, self.pick('#6a7050', '#5f6748'))
        self.bar(q, (x, y + h * .85, z), h * .055, '#5f5043')

    def sage(self, n, x0, x1, z0, z1, keep=lambda x, z: True, col=('#8a8a68', '#7f8468', '#9a8f66')):
        for i in range(n):
            x, z = self.u(x0, x1), self.u(z0, z1)
            if keep(x, z): self.bush(x, z, self.u(.35, 1.1), self.pick(*col))


class Hills:
    """round hills as great flat balls half in the ground; calling it gives the height"""
    def __init__(self, base, hills): self.b = base if callable(base) else (lambda x, z: base); self.h = hills
    def __call__(self, x, z):
        y = self.b(x, z)
        for cx, cz, rx, h, rz, y0 in self.h: d = ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2; y = max(y, y0 + h * math.sqrt(1 - d)) if d < 1 else y
        return y
    def build(self, s, col='#66705a'): [s.add('ball', cx, y0, cz, 2 * rx, 2 * h, 2 * rz, col) for cx, cz, rx, h, rz, y0 in self.h]


def st_jude():
    """the church on its corner: small houses across the street, a row of shops over the highway, the town beyond.
    The game's set has the main road's walks, stripes and rails 2.7 m up in the air there: the plan drops them, they are laid again here"""
    g = heights(); s = LandA(g, 11); walk, tar = '#b9b0a0', '#55524f'
    # the church street goes on, west to the houses the town has there, east over the main road
    s.strip((-236, -171.5), (-284, -171.5), 7, tar, .05); s.strip((-172.6, -171.5), (-122, -171.5), 7, tar, .05); s.strip((-281, -262), (-281, -96), 7, tar, .06)
    for z, a, b in ((-176.4, -236, -277), (-166.8, -236, -277), (-176.4, -170.4, -124), (-166.8, -170.4, -124)): s.strip((a, z), (b, z), 2.2, walk, .11)
    for x in (-188, -172):
        for a, b in ((-262, -177.8), (-165.4, -100)): s.strip((x, a), (x, b), 1.8, walk, .12)
    for x in (-180.2, -179.8): s.strip((x, -262), (x, -100), .14, '#c8a040', .09, step=20)
    # across the street from the steps: wooden houses behind their fences
    for i, (x, d) in enumerate(((-196.4, 10), (-209.2, 11), (-222.4, 10), (-235.2, 11), (-250, 10), (-265, 11))):
        s.house(x, -157.6 + 6 + d / 2 - 5, 180, 7.2, d, col=LandA.WOOD[(i * 3) % 7]); s.strip((x, -165.7), (x, -160.2), 1.1, walk, .06)
        for a, b in ((-5.9, -.8), (.8, 5.9)): s.fence((x + a, -165.0), (x + b, -165.0), 'picket' if i % 3 else 'wire', '#ddd6c8' if i % 3 else '#8a8a86')
        s.bushes((x - 3.2, -161.8 + 1.2), (x + 3.2, -161.8 + 1.2), 4, .5, .9, .2)
        if i in (0, 2, 4): s.car(x + 5.4, -158, 180, s.pick('#8a8478', '#7a4a3a', '#6a7a80'), 'pickup' if i == 2 else 'car')
    for x, z, h in ((-202.8, -161.2, 6.5), (-229, -148, 9), (-243, -160.5, 7.5), (-189.9, -143, 7), (-216, -143, 9), (-257.5, -161, 7), (-203, -139, 9)): s.liveoak(x, z, h, moss=h > 8)
    for i, x in enumerate((-199, -213, -228, -243, -259)): s.house(x, -128 + (i % 2), 0, 7.4, 10, col=LandA.WOOD[(i * 2 + 1) % 7])
    s.treeline((-196, -104), (-276, -100), 9.5, deep=8); s.treeline((-196, -84), (-276, -80), 12, deep=9)
    # north, behind the church and its rectory
    for i, (x, z) in enumerate(((-246, -191), (-262, -192))): s.house(x, z, 0, 7.4, 10.5); s.bushes((x - 3.4, -183.6), (x + 3.4, -183.6), 4, .5, .9, .2); s.strip((x, -185), (x, -177.6), 1.1, walk, .06)
    for x, z, h in ((-229, -186, 8.5), (-237, -205, 9), (-254, -207, 8), (-214, -224, 10), (-196, -226, 9), (-226, -216, 8), (-270, -184, 7)): s.liveoak(x, z, h)
    s.fence((-236, -218), (-190.5, -218), 'board', '#9a8c78', 1.7); s.fence((-236, -186), (-236, -218), 'board', '#9a8c78', 1.7)
    for x in (-246, -230, -214): s.house(x, -236, 180, 7.4, 10)
    s.treeline((-276, -254), (-196, -254), 11, deep=9)
    # east, over the main road: a row of shops, their side street, the court house above them (the game's own)
    for z, w, h, f, c, a in ((-183.4, 9.6, 4.6, 1, '#a5705a', '#5f7a6a'), (-193.2, 9.6, 5.2, 1, '#b7a58c', '#8a4a3c'), (-203, 9.6, 4.4, 1, '#8f7f70', None), (-159.4, 11, 7.4, 2, '#9a6550', '#6a6f78'), (-148.2, 11, 4.8, 1, '#c2b49a', '#5f7a6a')): s.shop(-164.6, z, -90, w, 11, h, c, f, awning=a)
    for z, c, k in ((-196, '#6a7a80', 'car'), (-187, '#8a8478', 'pickup'), (-156, '#7a4a3a', 'car')): s.car(-174.6, z, 0, c, k, y=.05)
    s.shop(-146, -160.5, 180, 12, 11, 4.6, '#a89a86', awning='#8a4a3c'); s.shop(-133, -160.5, 180, 11, 11, 7.2, '#94705c', 2); s.shop(-148, -183, 0, 11, 11, 4.8, '#a07a64', awning='#6a6f78'); s.shop(-135, -183, 0, 12, 11, 4.4, '#b3a68e')
    for x, z, h in ((-156, -136, 9), (-141, -139, 8), (-168, -131, 7.5), (-160, -214, 8.5), (-142, -200, 8), (-128, -196, 9)): s.liveoak(x, z, h)
    for x, z, y in ((-189.6, -165.6, 0), (-231, -177.9, 0), (-189.8, -196, 90), (-170.4, -178.6, -90)): s.lamp(x, z, 6, y)
    # the rim: the treeline and the water tower
    s.water_tower(-236, -66, 30); s.treeline((-548, -400), (-548, 60), 17, deep=12); s.treeline((-540, 46), (-196, 52), 15, deep=12); s.treeline((-425, -412), (-196, -412), 17, deep=12); s.treeline((-168, -404), (-60, -400), 15, deep=12); s.save('land_st_jude')


def armory_park():
    """the park by the old armory: a street of houses along its open sides, shops over the highway, the railway behind
    them, sheds by the ice house, the levee's trees to the west"""
    g = heights(); s = LandA(g, 23); walk, tar = '#b9b0a0', '#55524f'
    # the lawn's own edge: a walk, a low rail; the streets lie below it, where the slope ends
    s.strip((214, 312.4), (249.6, 312.4), 1.8, walk, .1); s.strip((263.5, 262), (263.5, 350.4), 7, tar, .06); s.strip((192, 296.2), (334, 296.2), 7, tar, .07); s.strip((268.4, 262), (268.4, 292), 1.8, walk, .12); s.strip((268.4, 300.6), (268.4, 350), 1.8, walk, .12); s.strip((206, 291.6), (259, 291.6), 1.8, walk, .12)
    s.fence((249.7, 317), (249.7, 334.6), 'rail', '#5b5a58', .7); s.fence((249.7, 339.2), (249.7, 354.8), 'rail', '#5b5a58', .7); s.fence((216, 314.2), (230.4, 314.2), 'rail', '#5b5a58', .7); s.fence((233.6, 314.2), (249.7, 314.2), 'rail', '#5b5a58', .7)
    for z in range(6): s.box(255.2, 1.83, 309.8 + z * 7.6, 7.6, .3, 7.62, '#5d6b45', roll=-15.4)
    for x in range(11): s.box(172 + x * 7.6, 1.68, 303, 7.62, .3, 6.9, '#5d6b45', pitch=-20.6)
    s.bushes((250, 304), (259, 302), 7, .9, 1.7, 2)
    # east: porches that look on to the park, a second row behind, a wood
    for i, z in enumerate((272, 285, 308, 321, 334, 346)):
        s.house(279.5, z, -90, 7.4, 10.5, col=LandA.WOOD[(i * 3 + 1) % 7], lit=.55); s.strip((269.2, z), (271.8, z), 1.1, walk, .08); s.fence((270, z - 5.4), (270, z - .9), 'picket' if i % 2 else 'wire', '#ddd6c8' if i % 2 else '#8a8a86'); s.fence((270, z + .9), (270, z + 5.4), 'picket' if i % 2 else 'wire', '#ddd6c8' if i % 2 else '#8a8a86')
        s.bushes((271.4, z - 3.6), (271.4, z + 3.6), 4, .5, .9, .2)
    for z, c, k in ((314.6, '#7a4a3a', 'pickup'), (278.5, '#8a8478', 'car'), (327.6, '#6a7a80', 'car')): s.car(275, z, 90, c, k)
    for i, z in enumerate((272, 308, 324, 340)): s.house(304, z, -90 if i % 2 else 90, 7.4, 10)
    for x, z, h in ((272.6, 302.6, 7), (290, 328, 9), (291, 344, 10), (289, 305, 9), (291, 284, 10), (272, 340.4, 6)): s.liveoak(x, z, h)
    s.treeline((322, 262), (322, 350), 11, deep=8); s.treeline((420, 200), (420, 419), 17, deep=14); s.pines((334, 270), (334, 346), 9, 14, 20, 5)
    # north: houses, the ice house's yard (the game's own), sheds, the town's trees
    for i, x in enumerate((212, 225, 238, 251)): s.house(x, 280.6, 0, 7.4, 10.5, col=LandA.WOOD[(i * 2 + 4) % 7], lit=.55); s.strip((x, 290.6), (x, 288.4), 1.1, walk, .08); s.bushes((x - 3.6, 289.2), (x - 1, 289.2), 2, .5, .9, .2); s.bushes((x + 1, 289.2), (x + 3.6, 289.2), 2, .5, .9, .2)
    for x, z, h in ((218.6, 271, 9), (232, 269, 10), (244.6, 288, 7), (204, 288, 7), (258, 272, 8)): s.liveoak(x, z, h)
    s.shed(190, 262, 26, 6.5, 16, '#8f8272'); s.shed(232, 252, 34, 7, 16, '#7f6a5a', doors=3); s.water_tower(262, 236, 29); s.treeline((166, 240), (320, 236), 11, deep=9); s.pines((176, 230), (300, 224), 14, 14, 21, 6)
    # south, over the highway: a few low shops and the railway behind (Daigle's shop is the game's own)
    for x, w, h, f, c, a in ((203, 13, 4.6, 1, '#a5705a', '#5f7a6a'), (216.6, 12, 7.4, 2, '#8f7f70', None), (229, 11, 4.4, 1, '#b7a58c', '#8a4a3c')): s.shop(x, 380.5, 180, w, 11, h, c, f, lit=.35, awning=a, y=3.3)
    s.box(216, 2.2, 378.2, 42, 2.2, 17, walk)
    s.car(210.5, 372.9, 90, '#7a8088', y=3.3); s.car(224, 372.9, -90, '#8a6a4a', 'pickup', y=3.3); s.liveoak(241.6, 383, 8); s.liveoak(190, 383, 9)
    for i, x in enumerate((282, 296, 311)): s.house(x, 384, 180, 7.4, 10.5, lit=.5)
    for x, z, h in ((274.6, 376, 7), (289, 378, 7.5), (304, 377, 8)): s.liveoak(x, z, h)
    for x, c, t in ((203, '#7c4a38', 0), (217, '#8a8478', 1), (231, '#7c4a38', 0), (245, '#5c6a5a', 0)): [s.box(x + k * 4.4, 1.9, 400, 2.4, .6, 2.2, '#3a3634') for k in (-1, 1)]; (s.cyl(x, 3.7, 400, 2.9, 12, 2.9, c, roll=90) if t else s.box(x, 4.0, 400, 13, 3.2, 2.9, c))
    s.treeline((120, 411), (440, 411), 12, deep=8); s.pines((140, 414), (420, 414), 26, 13, 20, 4)
    # west, behind the armory: the levee and its trees
    s.treeline((152, 268), (150, 346), 9, deep=8); s.treeline((150, 372), (150, 408), 9, deep=8); s.save('land_armory_park')



def ruins():
    """the ruins, the chalk wall and Joanna's cottage stand in one place: shells of shops along a broken street, frames of
    taller houses behind them, the sinkhole to the north with the broken town on its far lip, the railway on its trestle
    and the bayou's cypresses to the south, the dead bridge (the game's own) over it all"""
    g = heights(); s = LandA(g, 41); brick, conc, tan = '#8f5f4c', '#8c857c', '#a3937e'
    s.broken_road((-22, 394.2), (106, 394.2), 6.4); s.broken_road((29.4, 374), (29.4, 391), 5.5, miss=.3); s.broken_road((66, 372), (66, 391), 5, miss=.3)
    # west of the chalk wall
    for x, z, yaw, w, d, h, c, f in ((19.5, 377, 90, 9, 8.4, 4.6, brick, 1), (19, 387, 90, 8.6, 8.4, 7.6, conc, 2), (6, 377.5, 180, 9, 8, 4.4, tan, 1), (5.6, 387, 0, 9.4, 8, 5.2, brick, 1), (-8, 382, 0, 11, 9, 8, '#7d6a60', 2)): s.shell(x, z, yaw, w, d, h, c, f)
    s.husk(-24, 379, 16, 10, 12.6, lean=2); s.husk(-46, 388, 20, 11, 17.5, '#7d7670', yaw=20); s.husk(-70, 380, 22, 12, 14.0, '#857a72', yaw=-15)
    # east of the cottage
    for x, z, yaw, w, d, h, c, f in ((76, 377.4, -90, 9.6, 8, 4.8, tan, 1), (76, 388, -90, 9, 8.4, 7.4, brick, 2), (89, 379, 180, 10, 8.6, 5, conc, 1), (90, 388.6, 0, 10, 7, 4.4, brick, 1), (104, 384, 0, 12, 9, 7.8, '#7d6a60', 2)): s.shell(x, z, yaw, w, d, h, c, f)
    s.husk(121, 383, 17, 10, 13.3, lean=-3); s.husk(141, 372 + 14, 20, 11, 18, '#7d7670', yaw=-20); s.husk(118, 334, 18, 11, 14.7, '#857a72', yaw=12)
    for x, z, yaw, w, d, h, c, f in ((82, 339, 0, 11, 9, 7.2, brick, 2), (96, 333, 0, 10, 9, 4.8, tan, 1), (74, 300, -90, 11, 9, 5, conc, 1), (-40, 336, 90, 11, 9, 7, brick, 2)): s.shell(x, z, yaw, w, d, h, c, f)
    # south: the rails on their trestle, shells beyond them, then water and cypress
    for x in range(34, 77, 4):
        for k in (-1.3, 1.3): s.box(x, -1.7, 400 + k, .34, 5.7, .34, '#4f443a', roll=k * 5)
        s.box(x, .85, 400, .4, .36, 4.4, '#4f443a')
    for x, z, yaw, w, d, h, c, f in ((24, 411, 180, 11, 8, 6.8, conc, 2), (9, 411, 180, 10, 8, 4.6, brick, 1), (-7, 412, 180, 12, 9, 7.6, tan, 2), (88, 411, 180, 11, 8, 4.8, brick, 1), (103, 412, 180, 11, 9, 7.4, conc, 2)): s.shell(x, z, yaw, w, d, h, c, f)
    s.skirt('s', 419, -240, 340); s.box(54, -2.65, 520, 62, .3, 202, '#5a6660')
    s.husk(-34, 428, 19, 11, 16.1, '#7d7670', yaw=8); s.husk(6, 436, 17, 10, 11.2, conc, lean=-2); s.husk(112, 432, 18, 11, 14.7, '#857a72', yaw=-10)
    for x, z, h in ((33.6, 409, 9), (38, 415, 11), (43.5, 421, 12), (50, 430, 13), (57, 419, 10), (63, 424, 12), (70, 414, 10), (75.4, 408, 9), (47, 442, 12), (60, 440, 14), (72, 432, 12), (35, 432, 13), (54, 454, 14), (40, 450, 13), (68, 450, 13)): s.cypress(x, z, h)
    s.treeline((-220, 452), (30, 452), 12, deep=9); s.treeline((80, 452), (300, 452), 12, deep=9); s.treeline((-220, 474), (330, 474), 16, deep=12, col=('#566052', '#5c6658')); s.refinery(168, 438, 84, 33, 'z', 13); s.refinery(-120, 440, 60, 26, 'z', 9)
    # north, past the sinkhole: the broken town on its far lip
    for x, z, w, h, c, yaw in ((-34, 236, 18, 11, conc, 0), (-8, 228, 16, 18, '#7d7670', 6), (14, 238, 15, 11, '#857a72', 0), (36, 226, 20, 21, '#7d7670', -5), (60, 238, 17, 14, conc, 4), (84, 230, 18, 18, '#857a72', 0)): s.husk(x, z, w, 10, h, c, yaw=yaw, lean=s.u(-3, 3))
    for x, z in ((-22, 250), (2, 249), (26, 249), (48, 250), (72, 252)): s.shell(x, z, 0, 11, 7, s.u(4.5, 7.5), s.pick(brick, conc, tan), 1, heap=False)
    s.treeline((-110, 214), (150, 212), 12, deep=8)
    # east and west rims: trees on the levees
    s.treeline((168, 230), (170, 344), 10, deep=8); s.treeline((172, 376), (172, 420), 10, deep=8); s.treeline((-104, 376), (-104, 452), 10, deep=8); s.treeline((-104, 214), (-104, 346), 10, deep=8)
    # what grows and what fell
    for i in range(70): x, z = s.u(-24, 112), s.u(371, 397); (s.bush(x, z, s.u(.4, 1.1), s.pick('#6f7046', '#7d7a4e', '#5f6b45')) if not (30 < x < 64) else None)
    for x, z, k in ((33.4, 384.4, .7), (62, 384, .8), (63, 377, 1), (60.4, 371.6, .8), (31.8, 387.6, .9), (47, 372.6, .5), (34.2, 396.4, .8), (58, 397, .7), (66, 397.2, 1), (28, 397, 1)): s.bush(x, z, k, s.pick('#6f7046', '#5f6b45'))
    for x, z, h in ((30.6, 396, 7), (68.6, 383.6, 8), (13, 382.4, 7), (83, 383, 7), (64, 331, 8), (-2, 395.6, 6), (97, 395.8, 7)): s.snag(x, z, h)
    for x, z, r, n in ((27, 383, 2.2, 9), (69, 374, 2.4, 10), (12, 395, 2, 8), (83, 395, 2.2, 8), (61.6, 396.6, 1.6, 7), (34, 346, 3, 12)): s.rubble(x, z, r, n)
    for x, z, a in ((24.4, 397, 7), (71.4, 397.2, -5), (86, 397.2, 9), (-6, 397, -8)): y = g(x, z); s.cyl(x + a * .06, y + 4.2, z, .26, 8.6, .26, '#5b4a3c', roll=-a); s.box(x + a * .13, y + 7.9, z, .12, .14, 2.2, '#5b4a3c', roll=-a)
    s.save('land_ruins')


def steamship_wreck():
    """the slough where the steamship lies: its cypresses and reeds on both banks, an old road breaking up behind it, a wood
    to the east, tanks and the refinery to the south (some of them the game's own), the town past the bridge"""
    g = heights(); s = LandA(g, 53)
    for x, z, h in ((63.6, 101, 13), (66, 111, 11), (65, 121, 14), (67.6, 131, 12), (64.4, 139.4, 11), (72, 106, 13), (74, 118, 12), (73, 128, 14), (75, 140, 12), (32.6, 146.4, 10), (22, 143.6, 11), (29.6, 104, 11), (24, 113.4, 10), (14.6, 140, 12)): s.cypress(x, z, h)
    # the game's own cypresses are two stacked barrels: the plan drops them, and these stand where they stood
    for x, z, h in ((60.5, 134, 11.5), (61.5, 124.5, 12), (60, 114, 11), (62, 104.5, 12), (29.5, 141, 11), (30.8, 127, 12.5), (39.3, 138.6, 11), (47.6, 129.4, 10.5)): s.cypress(x, z, h)
    for x0, x1, z0, z1, n in ((59.4, 61.4, 99, 143, 60), (40, 58, 143.4, 145, 26), (34.4, 36, 100, 110, 14), (31, 33.4, 138, 143, 8)): s.reeds(x0, x1, z0, z1, n, 1.05)
    for i in range(26): s.ripple(s.u(44, 58), s.u(101, 142), s.u(.5, 1.6), -2.47)
    for i in range(18): x, z = s.u(43, 57), s.u(101, 141); s.add('cone', x, -2.2, z, .3, s.u(.6, 1.1), .3, '#5c5248')
    # the old road, and the field it crosses
    s.broken_road((26, 146), (4, 104), 5.4, miss=.2); s.broken_road((4, 104), (-32, 104), 5.4, miss=.12)
    for i in range(60): x, z = s.u(-34, 32), s.u(101, 148); s.bush(x, z, s.u(.4, 1.2), s.pick('#7d7a4e', '#8a8650', '#5f6b45', '#6f7046'))
    s.reeds(-30, 32, 101, 148, 70, .8, y=0)
    for x, z, h in ((-6, 126, 10), (-20, 116, 9), (-28, 138, 10), (4, 146, 8)): s.liveoak(x, z, h)
    s.houses((-46, 118), (-46, 146), 3, k=1.1); s.treeline((-60, 104), (-60, 176), 10, deep=8); s.treeline((-58, 176), (40, 180), 11, deep=8)
    # east: a wood, a gap for the bridge road
    s.bushes((78, 100), (80, 146), 14, .8, 1.8, 2); s.treeline((92, 100), (92, 144), 11, deep=9); s.treeline((110, 88), (110, 176), 14, deep=10)
    # south, behind the tanks
    s.refinery(78, 172, 76, 31, 'z', 12); s.refinery(6, 174, 34, 20, 'z', 6); s.treeline((30, 194), (150, 194), 13, deep=9)
    s.save('land_steamship_wreck')


def county_line_station():
    """the station just over the parish line: cane on the far side of the road, a farm and its water tower, the bayou's
    cypresses behind the store, a last house or two along the road, the overpass coming down again in the west"""
    s = LandA(lambda x, z: -.04, 61); b = s.box; tar = '#4a4a4c'
    b(205, -.05, -14, 210, .1, 8, tar); [b(103 + i * 8, .012, -14, 3.4, .02, .14, '#c8a040') for i in range(24)]
    for k in (-1, 1): b(20, .012, -14 + k * 3.75, 160, .02, .1, '#cfc9b8'); b(205, .012, -14 + k * 3.75, 210, .02, .1, '#cfc9b8')
    b(-168, 5.95, -14, 37, .14, 8, tar); b(-168, 5.3, -14, 37, 1.1, 6.6, '#a09a90'); [b(-168, 6.6, -14 + k * 3.95, 37, 1.0, .16, '#a09a90') for k in (-1, 1)]; [b(x, 2.3, -14, 1, 5.2, 6, '#a09a90') for x in (-162, -178)]
    b(-215, 2.9, -14, 58, .2, 8, tar, roll=5.9); b(-206, .8, -14, 40, 4.0, 7.6, '#6f7a52', roll=5.9)
    for z0, z1, w in ((-150, 150, 0),): b(300, -.6, 0, 200, 1.0, 900, '#667048'); b(-300, -.6, 0, 200, 1.0, 900, '#667048'); b(0, -.6, -300, 400, 1.0, 300, '#667048'); b(0, -.6, 300, 400, 1.0, 300, '#667048')
    # the wires along the far side of the road, a ditch, then the wet edge under the game's own cypresses
    s.poles((-60, -20.6), (200, -20.6), 26, 9.5); b(60, -.02, -24.5, 260, .05, 2.6, '#5c6a42'); s.reeds(-54, 170, -26.4, -23, 150, .9, y=0)
    for x, z, h in ((-24, -44, 12), (-33, -37, 11), (22, -41, 13), (36, -36, 11), (48, -44, 12), (62, -38, 13), (-66, -42, 12), (110, -40, 12)): s.cypress(x, z, h)
    s.bushes((-60, -30), (120, -30), 34, .7, 1.6, 4)
    # cane, a farm at the end of its track, the parish water tower, a wood
    s.rows(-104, -8, -100, -52, 1.5, 3.2, ('#7f9450', '#8a9c58', '#748a4a')); s.rows(16, 118, -100, -52, 1.5, 3.2, ('#7f9450', '#8a9c58', '#748a4a')); b(4, -.02, -76, 5, .06, 60, '#a08c6c')
    s.house(-2, -113, 0, 8, 11, col='#cfc6b4'); s.shed(24, -114, 18, 6, 12, '#8a4a3c', doors=1); s.tank(40, -113, 5, 8, '#a9a59a'); s.liveoak(-14, -108, 9); s.liveoak(10, -118, 10); s.water_tower(-58, -128, 27)
    s.treeline((-196, -122), (-70, -128), 11, deep=8); s.treeline((52, -126), (196, -122), 11, deep=8); s.treeline((-210, -146), (210, -146), 14, deep=10); s.refinery(134, -170, 74, 27, 'z', 11)
    # along the road: a house each way, a works shed, oaks
    s.house(46, 6, 180, 7.6, 11, col='#b7b59c'); s.house(67, 8, 180, 7.6, 11, col='#c9bda4'); s.shed(98, 10, 22, 5.5, 14, '#7f8a86'); s.house(-42, 5, 180, 7.6, 11, col='#c2a58e')
    for x, y in ((46, -4), (67, -3), (-42, -4)): b(x + 5.6, .0, -3.4, 2.8, .05, 13, '#a08c6c')
    s.car(51.6, 1, 180, '#7a8088', 'pickup', y=.02); s.car(92, -1, 90, '#8a6a4a', 'pickup', y=0)
    for x, z, h in ((36, 2, 9), (56.6, 12, 10), (78, 3, 9), (-31, 9, 10), (-54, 3, 9), (-27, 22, 10), (20.4, 18.6, 8), (30, 22, 9)): s.liveoak(x, z, h)
    s.fence((-21, 8), (-21, 24), 'wire', '#7a6a58', 1.2); s.fence((-21, 24), (32, 24), 'wire', '#7a6a58', 1.2); s.bushes((-20, 26), (34, 26), 16, .7, 1.5, 1.4)
    # behind the store: the bayou, both its banks
    for x, z, h in ((-52, 38, 13), (-40, 42, 12), (-28, 37, 14), (-15, 39, 12), (-4, 43, 13), (2, 36, 11), (34, 37, 13), (49, 36, 12), (66, 37, 13), (100, 38, 12), (112, 42, 13), (-90, 38, 12), (-20, 52, 12), (18, 54, 13), (40, 56, 12), (-6, 66, 13), (30, 72, 12)): s.cypress(x, z, h)
    s.reeds(-80, 120, 37, 41.5, 130, 1.1, y=0); s.treeline((-180, 86), (180, 86), 12, deep=9); s.treeline((-200, 108), (200, 108), 16, deep=11, col=('#566052', '#5c6658'))
    s.treeline((182, -110), (182, -24), 12, deep=9); s.treeline((182, -4), (182, 90), 12, deep=9); s.treeline((-226, -110), (-226, -24), 12, deep=9); s.treeline((-226, -4), (-226, 90), 12, deep=9); s.treeline((300, -60), (300, 40), 13, deep=9)
    s.save('land_county_line_station')


def smolvud_jetty():
    """a small rainy town at a river's mouth on the Oregon coast: the rest of the town going up its hill, black firs above it,
    the wooded far side of the channel (in place of the set's grey block), rocks standing in the sea to the east, open sea"""
    H = Hills(lambda x, z: 1.8 if z > 8 else -.3, [(-72, 178, 120, 23, 66, 1.8), (78, 196, 140, 33, 78, 1.8), (222, 34, 78, 25, 104, -1), (-176, -34, 46, 15, 84, -1), (-236, 10, 74, 25, 130, -1), (-190, 130, 100, 20, 80, 1.8)]); s = LandA(H, 71); b = s.box; H.build(s, '#5a6350')
    # the land and the sea go on
    b(0, 1.28, 250, 720, 1, 300, '#66705a'); b(230, 1.27, 160, 220, 1, 300, '#66705a'); b(-240, 1.26, 160, 240, 1, 260, '#66705a'); b(0, -.56, -440, 1200, 1, 300, '#46565a'); [b(x, -.56, -140, 360, 1, 310, '#46565a') for x in (-420, 420)]
    # the town goes up its hill
    k = 0
    for z, xs in ((92, (-88, -70, -36, -20, 2, 40, 84, 100)), (108, (-78, -60, -44, -26, -8, 10, 28, 46, 66, 90)), (124, (-66, -48, -30, -12, 22, 42, 60, 80)), (140, (-52, -34, 30, 52, 72))):
        for x in xs: k += 1; s.house(x + s.u(-2, 2), z + s.u(-2, 2), 180 + s.u(-8, 8), s.u(7, 9), s.u(8.5, 11), s.u(3, 5), col=s.pick('#8f9a9c', '#a39b8c', '#7f8c86', '#b0aca0', '#8a7f78', '#6f7f8a'), roof=s.pick('#4f5254', '#5a5450', '#494f50'), porch=k % 3 == 0, lit=.3)
    s.box(-2, H(-2, 118) + 3.4, 118, 8, 7, 14, '#c8c8c0'); s.gable(-2, H(-2, 118) + 6.9, 118, 8, 14, 4, 0, '#c8c8c0', '#4f5254'); s.box(-2, H(-2, 110) + 6, 110, 3, 12, 3, '#c8c8c0'); s.add('cone', -2, H(-2, 110) + 15, 110, 3.6, 6, 3.6, '#4f5254')
    # sheds and a fuel tank on the quay, pilings
    s.shed(-66, 17, 20, 5.5, 11, '#7f8a86', roof='#5a5f60'); s.shed(-90, 20, 18, 6.5, 12, '#8a6a5a', roof='#5a5f60', doors=1); s.shed(40, 24, 14, 4.5, 9, '#8f9a9c', roof='#5a5450', doors=1); s.tank(-108, 18, 7, 6, '#a9aaa6')
    for i in range(12): x = -56 - i * 4.6; s.cyl(x, 1.0, 4.4 + (i % 2) * .5, .4, 5, .4, '#4a4440')
    b(-82, 1.75, 6.2, 56, .3, 4.6, '#6a645a'); [s.cyl(-38 - i * .1, .8, 3 - i * 5, .4, 5, .4, '#4a4440') for i in range(8)]
    # firs: between the houses, along the crest, on the far shore, on the east head
    for a, q, n, lo, hi, w in (((-96, 84), (100, 84), 16, 6, 11, 5), ((-90, 100), (96, 100), 16, 7, 12, 4), ((-92, 116), (98, 116), 18, 8, 13, 5), ((-100, 134), (110, 134), 26, 9, 15, 6), ((-130, 152), (150, 152), 40, 10, 17, 7), ((-140, 172), (170, 176), 44, 11, 18, 8), ((30, 196), (170, 196), 24, 12, 18, 8), ((-160, 96), (-104, 60), 14, 9, 14, 8), ((112, 60), (170, 100), 16, 9, 15, 10)): s.firs(a, q, n, lo, hi, w)
    for i in range(80): t = s.u(-1, 1); x, z = -176 + s.u(-26, 26), -34 + t * 70; s.fir(x, z, s.u(8, 14), H(x, z) - .4)
    for i in range(34): x, z = -226 + s.u(-24, 24), s.u(-80, 90); s.fir(x, z, s.u(10, 16), H(x, z) - .4)
    for i in range(70): x, z = 212 + s.u(-52, 40), s.u(-52, 110); (s.fir(x, z, s.u(8, 15), H(x, z) - .4) if H(x, z) > 6 else None)
    # rocks: at the feet of the heads, and standing in the sea
    for i in range(16): z = -110 + i * 9.6; s.crag(-134 + 30 * abs((z + 34) / 84) ** 2 * -.6 + s.u(-3, 3), z, s.u(2.5, 5), s.u(2, 5), -.6, n=3)
    for i in range(18): a = math.pi * (.62 + i / 17 * .9); s.crag(222 + 78 * math.cos(a) * 1.0, 34 - 104 * math.sin(a) * .96, s.u(3, 7), s.u(3, 7), -.6, n=3)
    for x, z, r, h in ((104, -58, 7, 14), (118, -72, 4.5, 8), (92, -78, 3, 5), (150, -112, 9, 18), (76, -120, 3.6, 6), (170, -140, 6, 11), (56, -34, 1.6, 1.7), (63, -28, 2, 1.4), (49, -46, 1.4, 1.2)): s.crag(x, z, r, h, -.8)
    s.fir(104, -58, 5, 12.4); s.fir(151, -111, 6, 16); s.fir(147, -113, 5, 15.4)
    for i in range(26): s.crag(s.u(100, 170), s.u(-6, 14), s.u(1, 2.6), s.u(1, 2.6), .2, n=3)
    for i in range(12): s.crag(s.u(12, 96), s.u(-7, 4), s.u(.4, 1), s.u(.4, .9), .0, n=2)
    s.save('land_smolvud_jetty')


def clinton_porch():
    """a quiet suburban street: it runs on both ways between low houses and round trees, back yards behind the house with
    the next street's roofs over their fences, the same again behind the houses opposite, a wood and a water tower last"""
    s = LandA(lambda x, z: -.5, 83); b = s.box; grass, walk, tar = '#7f9450', '#b9b3a8', '#5a5a5c'
    for x0, x1, z0, z1 in ((-420, -59.5, -400, 17), (59.5, 420, -400, 17), (-420, -59.5, 26.2, 400), (59.5, 420, 26.2, 400), (-60, 60, -400, -44.5), (-60, 60, 61.5, 400)): b((x0 + x1) / 2, -1.02, (z0 + z1) / 2, x1 - x0, 1, z1 - z0, grass)
    for k in (-1, 1):
        x = k * 190; b(x, -.92, 21.5, 260, 1, 9, tar); [b(x, -.78, z, 260, 1, .3, walk) for z in (16.9, 26.1)]; b(x, -.80, 14, 260, 1, 1.7, walk); b(x, -.80, 29.6, 260, 1, 1.3, walk)
        for i in range(8): s.ranch(k * (54 + i * 21) + s.u(-1, 1), -7 + s.u(-1, 1), 0, s.u(13, 16)); s.shade(k * (45 + i * 21), 16, s.u(6.5, 8.5)); s.shade(k * (62 + i * 21) + s.u(-2, 2), 5 + s.u(-2, 2), s.u(7, 10))
        for i in range(7): s.ranch(k * (62 + i * 21) + s.u(-1, 1), 39 + s.u(-1, 1), 180, s.u(13, 16)); s.shade(k * (52 + i * 21), 27.6, s.u(6.5, 8.5)); s.shade(k * (54 + i * 21), 50, s.u(9, 12))
    for x, c, a in ((-34, '#7a8088', 90), (44, '#8a4a3c', -90), (77, '#c9c4b8', 90), (-72, '#4f5a68', 90), (-103, '#a9a59a', 90)): s.car(x, 18.4 if a == 90 else 24.8, a, c, y=-.42)
    # behind the house: fences between the yards, a shed, the backs of the next street
    for x in (-15.4, 15.4, -45, 45): s.fence((x, -13), (x, -30), 'board', '#a89a84', 1.6)
    s.fence((-60, -30), (60, -30), 'board', '#a89a84', 1.6); s.shed(9.6, -25.6, 4, 2.4, 3, '#8a6a5a', doors=1); s.bushes((-14, -28.6), (6, -28.6), 9, .8, 1.5, .3)
    for x, z, h in ((-6, -23, 9), (-24, -20, 10), (24, -22, 9), (38, -26, 10), (-40, -25, 8.5), (52, -20, 9), (-54, -22, 10)): s.shade(x, z, h)
    for i in range(13): x = -126 + i * 21; s.ranch(x, -42, 180, s.u(13, 16)); s.shade(x + 10, -34 + s.u(-1, 1), s.u(8, 11)); s.shade(x + 9, -62, s.u(9, 12))
    for i in range(13): x = -126 + i * 21; s.ranch(x + 6, 78, 0, s.u(13, 16)); s.shade(x, 66 + s.u(-2, 2), s.u(9, 12))
    b(0, -.94, -56, 400, 1, 8, tar); b(0, -.94, 90, 400, 1, 8, tar)
    s.water_tower(64, 128, 30, '#d2cec4'); s.treeline((-240, -84), (240, -84), 13, deep=10); s.treeline((-240, 112), (240, 112), 13, deep=10); s.treeline((-226, 100), (-226, -80), 13, deep=10); s.treeline((226, 100), (226, -80), 13, deep=10)
    s.save('land_clinton_porch')


def milk_honey_lot():
    """the store stands alone on the blacktop: the refinery goes on behind its fence to the west and north, layer on layer; the
    road runs on past a tyre shed and a few dark houses; across it a freight yard, a ditch, a flat field and a black wood"""
    s = LandA(lambda x, z: -.27, 97); b = s.box; tar = '#3c3c40'; lamp = '#ffd890'
    b(0, -.80, 0, 900, 1, 900, '#4c4a42'); b(-205, -.74, 31, 272, 1, 10, tar); b(200, -.74, 31, 282, 1, 10, tar); [b(x, -.235, 31, 3.4, .03, .14, '#c8a040') for x in list(range(-340, -70, 9)) + list(range(64, 330, 9))]
    # west and north: what the torch burns over
    s.refinery(-74, -8, 110, 27, 'x', 15); s.refinery(-104, -20, 170, 34, 'x', 15); s.refinery(-140, 0, 240, 28, 'x', 16)
    for x, z, d, h in ((-58, -52, 15, 9), (-40, -60, 13, 8), (-22, -56, 15, 10), (-4, -62, 12, 8), (-62, 44, 13, 8)): s.tank(x, z, d, h, '#8d8a84')
    s.refinery(10, -86, 130, 26, 'z', 13); s.refinery(0, -118, 220, 32, 'z', 16)
    s.fence((-30, -42), (30, -42), 'wire', '#8a8a86', 1.9); s.fence((30, -42), (30, 14), 'wire', '#8a8a86', 1.9); s.bushes((-26, -40.6), (28, -40.6), 13, .5, 1.1, .5)
    for i in range(26): x, z = s.u(-150, -58), s.u(-90, 70); s.cyl(x, 5, z, .12, 11, .12, '#5a5a5c'); s.add('ball', x, 10.6, z, .7, .5, .7, lamp)
    for i in range(16): x, z = s.u(-60, 90), s.u(-110, -66); s.cyl(x, 5, z, .12, 11, .12, '#5a5a5c'); s.add('ball', x, 10.6, z, .7, .5, .7, lamp)
    # east along the road
    s.shed(49, 6, 22, 5, 14, '#6f6a64', doors=3); [s.cyl(38 + (i % 6) * .9, -.1 + .24 * (i // 6), 16.4, .7, .24, .7, '#2c2a2c') for i in range(18)]; s.car(56, 17.6, 90, '#5a5048', 'pickup', y=-.27); s.car(63, 17.6, 80, '#4f5a68', y=-.27)
    for i, x in enumerate((84, 101, 119, 138)): s.house(x, 10 + s.u(-2, 2), 0, lit=.4); s.liveoak(x + 8.6, 12, s.u(7, 9))
    s.shed(82, -26, 34, 6, 16, '#75706a', doors=2); s.shed(124, -34, 30, 6, 16, '#6a6660', doors=2)
    for x in (30, 66, 104, 142, 180, -40, -78, -116): s.lamp(x, 25.4, 8, 0)
    # south, over the road: a ditch, the freight yard, the field, the wood
    b(0, -.24, 42.5, 700, .06, 2.4, '#3a4440'); s.reeds(-90, 120, 41.4, 43.6, 90, .8, y=-.25); s.poles((-128, 38), (-62, 38), 24, 8.5); s.poles((66, 38), (190, 38), 24, 8.5)
    b(0, -.12, 56, 520, .3, 5, '#5a544c'); [b(0, .08, 56 + k, 520, .14, .09, '#7a5a48') for k in (-.72, .72)]
    for x, c, t in ((-52, '#6a4438', 0), (-38, '#77736c', 1), (-24, '#77736c', 1), (-10, '#77736c', 1), (4, '#6a4438', 0), (18, '#4f5a50', 0), (60, '#77736c', 1), (74, '#77736c', 1)): s.boxcar(x, 56, c, t)
    s.shed(38, 74, 26, 6, 12, '#6f6a64'); s.houses((-90, 84), (-30, 88), 5); s.water_tower(70, 92, 26, '#8d8a84')
    s.treeline((-240, 104), (240, 104), 11, deep=9); s.treeline((-240, 128), (240, 128), 15, deep=10); s.treeline((216, -140), (216, 24), 12, deep=9); s.treeline((216, 38), (216, 120), 12, deep=9); s.treeline((-190, -140), (-190, 24), 12, deep=9); s.treeline((-190, 38), (-190, 120), 12, deep=9); s.treeline((-200, -146), (220, -146), 12, deep=9)
    s.save('land_milk_honey_lot')


def river_shallows():
    """the bend goes on: the mudflat and the grass away to the right, a wood behind the bank, the left bank running out to a
    wooded point, and across the wide water the far shore low and dark in three layers, from side to side"""
    prof = ((-60, -.6), (-3, -.35), (0, .1), (4, .42), (8, 1.1), (12, 1.95), (16, 2.35), (20, 2.3), (900, 2.3))
    def g(x, z):
        if x < -34 and -30 < z: return 2.2
        for (a, p), (c, q) in zip(prof, prof[1:]):
            if a <= z <= c: return p + (q - p) * (z - a) / (c - a)
        return -.6
    s = LandA(g, 101); b = s.box; water, mud, grass = '#5f686c', '#8f7a60', '#7d8450'
    b(0, -.62, -250, 900, 1, 322, water); b(-250, -.62, -60, 342, 1, 130, water); b(250, -.62, -60, 342, 1, 140, water)
    for (a, p), (c, q) in zip(prof[1:7], prof[2:8]): L = math.hypot(c - a, q - p); b(214, (p + q) / 2 - .5, (a + c) / 2, 361, 1, L + .1, mud if a < 7 else grass, pitch=-math.degrees(math.atan2(q - p, c - a)))
    b(0, 1.75, 220, 900, 1, 400.6, grass); b(-214, 1.7, -4, 361, 1, 52, grass); b(-214, .2, -31, 361, 3.4, 4, mud, pitch=-32)
    # to the right: stones, reeds, drift, trees thinning out to a wood
    for i in range(40): x = s.u(34, 110); z = s.u(-2, 8); s.add('ball', x, g(x, z) + .05, z, s.u(.3, .9), s.u(.2, .5), s.u(.3, .8), '#5a524a')
    for i in range(12): x = s.u(20, 60); s.bar((x, g(x, 4) + .1, 4), (x + s.u(-2, 2), g(x, 5) + .3, s.u(5, 7)), .16, '#5f5348')
    s.reeds(34, 120, 9, 14, 90, 1.1); s.bushes((38, 14), (130, 15), 26, .8, 1.7, 1.5)
    for x, z, h in ((40, 13, 9), (54, 16, 10), (69, 14, 8.5), (84, 17, 10), (103, 15, 9)): s.liveoak(x, z, h)
    s.treeline((30, 33), (190, 26), 10, deep=8); s.treeline((-60, 36), (34, 34), 10, deep=8); s.treeline((-90, 56), (230, 54), 14, deep=10); s.bushes((-30, 24), (32, 24), 20, .9, 1.8, 2)
    # the left bank and its point
    s.reeds(-90, -35, -29.6, -25, 110, 1.3, y=1.2); s.bushes((-100, -24), (-38, -24), 24, .9, 1.8, 2); s.treeline((-54, -26), (-54, 34), 10, deep=8); s.treeline((-120, -20), (-54, -22), 9, deep=7)
    for x, z, h in ((-44, -21, 10), (-42, -8, 11), (-45, 8, 10), (-60, -24, 11), (-72, -23, 12)): s.cypress(x, z, h)
    # the far shore, wider and deeper than the set's own strip of it
    for k in (-1, 1): b(k * 230, -.1, -66 - (k < 0) * -6, 300, 1.4, 34, '#5c5f42'); s.treeline((k * 78, -52), (k * 200, -56 + 14 * (k < 0)), 5.5, deep=5)
    s.treeline((-200, -66), (220, -72), 5.5, deep=6); s.treeline((-220, -92), (240, -96), 8, deep=8, col=('#566052', '#5c6658')); b(0, -.1, -82, 480, 1.6, 40, '#5c5f42'); s.treeline((-190, -46), (-124, -24), 8, deep=6); s.treeline((210, -60), (214, 30), 9, deep=7)
    s.save('land_river_shallows')


FALL = ('#b06a34', '#c18a3c', '#8f4c34', '#7a6c3c', '#a8532e')


def sisters_wyrd_hill():
    """the hill does not end where the set's own does: its face runs on north, bending out over the plain and sinking to it, and
    south the same way; far below the plain goes to the sky with its buttes, a dry river and one line of low mesas"""
    e = heights('ground_sisters_wyrd_hill'); no = lambda x, z: .9 * math.sin(x * .19 + z * .11) + .6 * math.sin(z * .27 - x * .07)
    def h(x, z):
        t = -60.5 - z if z < -60.5 else z - 38.5 if z > 38.5 else 0
        if not t: return e(x, z)
        k = min(1, t / 20); a = .0021 * t * t if z < 0 else .0005 * t * t; edge = -61 if z < 0 else 37; xx = x - a; y = e(max(-45.9, min(57.5, xx)), edge); up = max(0, y + 38)
        return max(-38.4 if x > 32 else -60, -38 + up * max(.0, 1 - t / (330 if z < 0 else 300)) + no(x, z) * k * (1 if up > 1 else 0) + (4.5 * math.sin(t * .045) * k if up > 30 else 0))
    s = LandA(h, 113); rock = ('#6f6b66', '#7a746c', '#66625e'); straw = ('#a8946a', '#9c8a66', '#b09a70', '#948670')
    s.tiles(-46, 74, -94, -61.6, 3.4, h, straw); s.tiles(-46, 74, -134, -94, 6, h, straw); s.tiles(-46, 154, -290, -134, 10, h, straw); s.tiles(-46, 62, 39.6, 72, 3.4, h, straw); s.tiles(-46, 62, 72, 110, 6, h, straw); s.tiles(-46, 72, 110, 260, 10, h, straw)
    s.box(265, -38.7, 450, 470, 1, 304, '#8f8566'); s.box(265, -38.7, -550, 470, 1, 304, '#8f8566')
    # the crest goes on, broken; stones and grass on the face
    def crest(z): return max(range(-45, 150, 3), key=lambda x: h(x, z))
    for z in list(range(-280, -62, 7)) + list(range(42, 240, 7)): x = crest(z); s.crag(x + s.u(-3, 3), z, s.u(1.6, 4), s.u(3, 8), h(x, z) - 1, rock, 4)
    for i in range(150):
        z = s.u(-230, -63) if i % 3 else s.u(41, 160); x = crest(z) + s.u(4, 46); s.crag(x, z, s.u(.7, 3), s.u(.8, 3), h(x, z) - .3, rock, 3)
    for i in range(260):
        z = s.u(-150, -62) if i % 3 else s.u(40, 110); x = crest(z) + s.u(6, 50); y = h(x, z)
        for j in range(3): s.box(x + s.u(-.3, .3), y + .25, z + s.u(-.3, .3), .06, .8, .06, '#b8a478', roll=-52)
    for z in (-74, -96, -121, 52, 81): x = crest(z) + 24; s.snag(x, z, s.u(3, 4.6))
    # the plain
    s.g = lambda x, z: -38
    for x, z, r, q in ((250, -190, 22, 15), (290, -240, 30, 20), (330, -60, 26, 17), (300, 110, 24, 14), (220, 170, 18, 11), (352, 40, 30, 21), (160, -170, 9, 7), (120, 120, 8, 6), (196, 60, 10, 6)): s.crag(x, z, r, q, -38.5, ('#7a726a', '#857b70', '#6f6862'), 4)
    P = [(80 + 42 * math.sin(i * .62) + i * 9, -300 + i * 27) for i in range(24)]; [s.strip(a, b, 7, '#c2b48e', .55, .4, 14) for a, b in zip(P, P[1:])]
    for i in range(230): x, z = s.u(62, 340), s.u(-300, 280); k = s.u(1, 3); s.add('ball', x, -37.8, z, k * 1.6, k * .8, k * 1.6, s.pick('#6f6a4c', '#7a7452', '#66634a'))
    for x, z in P[::1]: [s.add('ball', x + s.u(-9, 9), -37.2, z + s.u(-9, 9), 5, 3, 5, '#5f6146') for i in range(3)]
    s.ridge((372, -250), (384, 260), 15, 9, 17, -38, ('#857c74', '#8d847b', '#7a736d')); s.ridge((60, -372), (360, -300), 8, 10, 18, -38, ('#857c74', '#8d847b', '#7a736d')); s.ridge((60, 372), (350, 310), 8, 9, 16, -38, ('#857c74', '#8d847b', '#7a736d'))
    s.save('land_sisters_wyrd_hill')


def liza_hillside():
    """the hillside among its neighbours: the same slope on both sides with woods and another house or two, a wood on the top
    behind Liza's, and below the road the small town going on over the valley floor to a stream and the far wooded hill.
    (Bernie's block stands in the same file 150 m to the west: the plan drops it, the wood hides what is left)"""
    e = heights('ground_liza_hillside')
    H = Hills(lambda x, z: 0 if z > 24 else e(154.5 + abs((x - 154.5 + 90.9) % 181.8 - 90.9), max(-45.9, z)) if not 154 < x < 246 else e(x, max(-45.9, z)), [(210, 268, 210, 44, 88, -.5), (30, 230, 130, 34, 80, -.5), (400, 210, 130, 36, 90, -.5)]); s = LandA(H, 127); b = s.box; lawn = ('#8a9050', '#7f8a4c', '#93965a')
    s.tiles(40, 154, -46, 24, 7.6, H, lawn); s.tiles(246, 360, -46, 24, 7.6, H, lawn); s.tiles(40, 360, -110, -46, 10.7, H, lawn)
    for x0, x1, z0, z1 in ((-60, 154, 24, 46), (246, 480, 24, 46), (-100, 520, 46, 420)): b((x0 + x1) / 2, -.55, (z0 + z1) / 2, x1 - x0, 1, z1 - z0, '#8a8c58')
    b(100, -.46, 29, 108, 1, 4, '#5a5a5c'); b(306, -.46, 29, 120, 1, 4, '#5a5a5c'); H.h and [s.add('ball', cx, y0, cz, 2 * rx, 2 * hh, 2 * rz, '#8f7044') for cx, cz, rx, hh, rz, y0 in H.h]
    s.fence((226, 20.4), (300, 20.4), 'rail', '#7a6a58', 1.1); s.fence((174, 20.4), (104, 20.4), 'rail', '#7a6a58', 1.1)
    # the neighbours on the slope, the woods
    s.house(136, -14, 0, 9, 11, 3.2, '#cfc6b4'); s.house(268, -18, 0, 9, 11, 3.2, '#a9b3b0'); s.house(300, -8, 0, 8, 10, 3, '#b59a86'); s.shed(284, -30, 10, 4, 8, '#8a4a3c', doors=1)
    def tree(x, z, k): s.shade(x, z, k, tuple(s.pick(*FALL) for i in range(3)))
    for x, z, k in ((148, -4, 9), (126, -2, 8), (144, -30, 11), (118, 8, 8), (150, 13, 7), (254, -4, 9), (258, -32, 11), (282, 4, 8), (250, 12, 7), (312, -26, 10), (292, 15, 7)): tree(x, z, k)
    s.treeline((112, -52), (112, 24), 11, deep=9, col=FALL); s.treeline((330, -52), (330, 24), 11, deep=9, col=FALL); s.treeline((330, -58), (110, -58), 11, deep=9, col=FALL); s.treeline((356, -78), (90, -78), 14, deep=9, col=FALL)
    for i in range(20): tree(s.u(158, 242), s.u(-56, -44), s.u(8, 12))
    # the town in the valley
    for i in range(7): s.houses((104 + (i % 2) * 6, 52 + i * 13), (320 + (i % 2) * 6, 52 + i * 13), 15 - (i > 3) * 2, k=1.05 - i * .03); [tree(104 + (j + s.u(.1, .9)) * 18, 58.5 + i * 13, s.u(6, 9)) for j in range(12)]
    s.houses((98, 38), (150, 38), 5); s.houses((250, 38), (318, 38), 6); [b(x, -.44, 92, 5, 1, 124, '#6a6660') for x in (150, 214, 268)]; [tree(x, 33.5, s.u(5, 7)) for x in (106, 120, 136, 254, 270, 288, 306)]
    s.shop(222, 66, 180, 13, 10, 6.5, '#9a6550', 2); s.shop(236, 66, 180, 13, 10, 5, '#b7a58c'); s.shop(200, 66, 180, 14, 10, 7.4, '#8f7f70', 2)
    b(183, 4, 84, 8, 8, 14, '#e2ded2'); s.gable(183, 8, 84, 8, 14, 4, 0, '#e2ded2', '#5a5450'); b(183, 6.5, 76, 3.2, 13, 3.2, '#e2ded2'); s.add('cone', 183, 16.5, 76, 3.8, 7.5, 3.8, '#5a5450'); s.water_tower(290, 112, 24, '#d2cec4')
    b(210, -.03, 152, 640, .08, 7, '#8fa0a6'); s.treeline((360, 160), (40, 160), 7, deep=6, col=FALL); s.treeline((380, 176), (20, 176), 10, deep=8, col=FALL)
    for i in range(170): a = s.u(math.pi * 1.02, math.pi * 1.98); k = s.u(.3, .96); x, z = 210 + 210 * k * math.cos(a), 268 + 88 * k * math.sin(a); w = s.u(9, 14); s.add('ball', x, H(x, z) + w * .3, z, w * 1.5, w, w * 1.4, s.pick(*FALL))
    for cx, rx in ((30, 130), (400, 130)): [s.add('ball', x, H(x, z) + 3, z, 17, 11, 16, s.pick(*FALL)) for x, z in ((cx + rx * k * math.cos(a), 220 + 80 * k * math.sin(a)) for a, k in ((s.u(math.pi * 1.02, math.pi * 1.98), s.u(.3, .95)) for i in range(60)))]
    s.treeline((40, 24), (40, 180), 11, deep=9, col=FALL); s.treeline((384, 180), (384, 24), 11, deep=9, col=FALL); s.save('land_liza_hillside')


def iris_caravan():
    """open desert to the mountains on every side: sage and Joshua trees thinning out, a dry wash, the track running out to a
    two-lane road with its poles, a windpump and its tank, mesas and three blue ranges one behind another, and the missile's
    long pale trail, so that it stands in one place in every picture"""
    e = heights('ground_iris_caravan')
    def g(x, z): k = max(-44.1 - x, x - 55.9, -64.1 + 0 - z, z - 35.9, 0); return e(x, z) if k == 0 else e(x, z) * max(0, 1 - k / 30) + (-.35 + .5 * math.sin(x * .05 + 1) * math.sin(z * .043) * min(1, max(0, abs(z - 90) - 9) / 12)) * min(1, k / 30)
    s = LandA(g, 131); b = s.box; sand = ('#b59a7c', '#ab9074', '#bda284')
    for x0, x1, z0, z1 in ((-124, -44, -144, 116), (56, 136, -144, 116), (-44, 56, -144, -64), (-44, 56, 36, 116)): s.tiles(x0, x1, z0, z1, 10, g, sand)
    b(0, -1.5, 0, 1000, 1, 1000, '#b0967a')
    out = lambda x, z: not (-43 < x < 55 and -63 < z < 35)
    s.sage(170, -110, 122, -130, 102, out); s.sage(26, -42, 54, -62, 34, lambda x, z: abs(x - 6) > 9 and (z > 8 or z < -48)); s.sage(170, -230, 240, -240, 230, lambda x, z: out(x, z) and abs(x) + abs(z) > 150, ('#7f8468', '#8a8462'))
    for i in range(56):
        x, z = s.u(-120, 130), s.u(-140, 110)
        if out(x, z): s.joshua(x, z, s.u(2.6, 5.6))
    for i in range(50): x, z = s.u(-100, 110), s.u(-120, 100); (s.crag(x, z, s.u(.3, 1.4), s.u(.3, 1.1), g(x, z) - .1, ('#8f7460', '#9a7e68', '#846a58'), 3) if out(x, z) else None)
    # the track south to the road; the wires go with it
    s.strip((4.5, 34), (9, 84), 3.6, '#c2a88a', .06, .3); b(0, -.62, 90, 700, .8, 7.4, '#5f5a56'); [b(-330 + i * 12, -.20, 90, 4, .03, .16, '#c8a040') for i in range(56)]; s.poles((-300, 97), (320, 97), 34, 8); s.poles((12.5, 38), (12.5, 92), 26, 6.6); s.car(-34, 88.4, 90, '#6a7a80', 'pickup', y=-.2)
    # a windpump and its tank, off to the east
    wx, wz = 74, -22; y = g(wx, wz); [s.bar((wx + a * 1.3, y, wz + c * 1.3), (wx + a * .2, y + 8.4, wz + c * .2), .12, '#6d665c') for a in (-1, 1) for c in (-1, 1)]; s.cyl(wx, y + 8.8, wz + .5, 2.6, .08, 2.6, '#8a8a86', pitch=90); b(wx, y + 8.8, wz - 1.4, .06, .9, 1.5, '#8a8a86'); s.cyl(wx + 4, y + .7, wz + 1, 4, 1.5, 4, '#8a8276'); s.fence((62, -40), (62, 26), 'wire', '#6d5f50', 1.1); s.fence((62, -40), (130, -40), 'wire', '#6d5f50', 1.1)
    # mesas and mountains
    for x, z, r, k in ((-150, -150, 26, 16), (-120, -190, 18, 13), (170, -120, 24, 15), (196, 40, 28, 17), (150, 130, 20, 12), (-170, 110, 26, 14), (40, 190, 22, 11)): s.crag(x, z, r, k, -2, ('#8f6a5c', '#9a7262', '#866256'), 4)
    for R, lo, hi, n, c in ((255, 12, 24, 30, ('#7f6a72', '#8a727a', '#76626c')), (320, 24, 42, 26, ('#867681', '#8f7e88', '#7d6f7a')), (385, 34, 62, 24, ('#908492', '#988c98', '#887d8c'))):
        for i in range(n): a = 2 * math.pi * (i + s.u(-.3, .3)) / n; d = 2 * math.pi * .8 / n; s.ridge((R * math.cos(a - d), R * math.sin(a - d)), (R * math.cos(a + d), R * math.sin(a + d)), 1, lo, hi, -2, c)
    last = None
    for i in range(27): t = i / 26; q = (-52 + 40 * t + 110 * t ** 2.2, 14 + 205 * t ** .92, -340 + 60 * t); (s.bar(last, q, 1.3 + 2.4 * (1 - t), '#f2e4dc') if last else None); last = q
    s.save('land_iris_caravan')


def rainy_park_bench():
    """the park goes on: lawns and big autumn trees west, north and south with their walks and lamps, the city's first houses
    behind the last trees; the lake runs up and down between wooded banks, and the towers stand along its far side, tall in
    the middle and lower to both ends"""
    def g(x, z): return (1.5 if z < -12 else max(0, 1.5 * (-z - 2) / 10)) if x < 6 else -.02
    s = LandA(g, 139); b = s.box; lawn = ('#5f6b45', '#66714a', '#586542'); walk = '#6a6664'; lamp = '#ffd890'; G = LandA(lambda x, z: 0, 140); no = '#4a5a66'
    s.tiles(-130, -40, -130, 130, 8.6, g, lawn); s.tiles(-40, 5.4, -130, -40, 8.6, g, lawn); s.tiles(-40, 5.4, 36, 130, 8.6, g, lawn); b(-215, 0.2, 0, 170, 1.4, 420, '#5f6b45'); b(-60, 0.2, -210, 140, 1.4, 160, '#5f6b45'); b(-60, -.7, 210, 140, 1.4, 160, '#5f6b45')
    for z0, z1 in ((-200, -40), (36, 200)): b(7.4, -.22, (z0 + z1) / 2, 3.4, .5, z1 - z0, walk); s.strip((9.05, z0), (9.05, z1), .3, '#7a7672', .3, .9, 40, lambda x, z: 0)
    # the lake wall's own ground beside the sloping lawn, the rail, lamps along the water
    for z0, z1 in ((-150, -40), (36, 150)):
        n = int((z1 - z0) / 2.4)
        for i in range(n + 1): b(8.9, .42, z0 + (z1 - z0) * i / n, .06, .86, .06, '#2f3234')
        for y in (.18, .8): b(8.9, y, (z0 + z1) / 2, .05, .05, z1 - z0, '#2f3234')
        for i in range(5): z = z0 + (z1 - z0) * (i + .5) / 5; s.cyl(6.2, 2, z, .14, 4, .14, '#2f3234'); s.add('cone', 6.2, 4.5, z, .5, .3, .5, '#2f3234'); b(6.2, 4.15, z, .32, .5, .32, lamp)
    s.strip((-40, 2.6), (-128, 2.6), 3, walk, .05, .3); s.strip((-62, 2), (-62, -118), 2.4, walk, .06, .3); s.strip((-62, 3), (-62, 118), 2.4, walk, .06, .3); s.strip((5, 62), (-110, 62), 2.4, walk, .06, .3); s.strip((5, -70), (-110, -70), 2.4, walk, .06, .3)
    for x, z in ((-46, 5), (-60, -26), (-64, 34), (-80, 4.6), (-104, 4.6), (-30, 64.4), (-56, 64), (-30, -67.6), (-88, -67.6), (-60, 92), (-60, -96)): y = g(x, z); s.cyl(x, y + 2, z, .14, 4, .14, '#2f3234'); b(x, y + 4.15, z, .32, .5, .32, lamp); s.add('cone', x, y + 4.5, z, .5, .3, .5, '#2f3234')
    for i in range(74):
        x, z = s.u(-126, 2), s.u(-126, 126)
        if (x > -43 and -43 < z < 39) or abs(z - 2.6) < 4 or abs(x + 62) < 3.4 or abs(z - 62) < 3.4 or abs(z + 70) < 3.4: continue
        s.shade(x, z, s.u(9, 14), tuple(s.pick(*FALL) for j in range(3)))
    s.bushes((-44, -30), (-44, 32), 9, .8, 1.5, 2); s.bushes((-110, 6), (-46, 6), 8, .8, 1.4, .8)
    s.treeline((-138, -140), (-138, 140), 12, deep=9, col=FALL); s.treeline((4, -136), (-138, -136), 12, deep=9, col=FALL); s.treeline((-138, 136), (4, 136), 12, deep=9, col=FALL)
    s.downtown((-172, -170), (-172, 170), 22, 12, 34, .3, 1, ('#565a62', '#5f6068', '#4f545c')); G.a = s.a; G.downtown((-150, -178), (-10, -178), 10, 12, 30, .3, 2, ('#565a62', '#5f6068')); G.downtown((-10, 178), (-150, 178), 10, 12, 30, .3, -2, ('#565a62', '#5f6068'))
    # the lake and its other side
    b(75, -.95, -210, 133, 1, 182, no); b(75, -.95, 210, 133, 1, 182, no); b(240, -.4, 0, 300, 1.4, 900, '#4f5a3e')
    for z0, z1 in ((-232, -84), (84, 232)): b(83, -.3, (z0 + z1) / 2, 30, 1.6, z1 - z0, '#4f5a3e'); G.treeline((76, z1), (76, z0), 9, deep=8, col=FALL)
    G.treeline((112, 230), (112, -230), 11, deep=9, col=FALL); G.treeline((10, -238), (100, -238), 11, deep=8, col=FALL); G.treeline((100, 238), (10, 238), 11, deep=8, col=FALL)
    G.downtown((178, -260), (178, -112), 12, 20, 52, .35, -1, ('#4f545c', '#565a62', '#484d58')); G.downtown((178, 112), (178, 260), 12, 20, 52, .35, -1, ('#4f545c', '#565a62', '#484d58')); G.downtown((140, -230), (140, 230), 34, 9, 20, .4, -1, ('#5a5650', '#625c56', '#565a62'))
    for i in range(24): z = -220 + i * 19; s.cyl(69, 1.6, z, .14, 4, .14, '#2f3234'); s.add('ball', 69, 3.8, z, .6, .6, .6, lamp)
    s.save('land_rainy_park_bench')

ALL = dict(st_jude=st_jude, armory_park=armory_park, ruins=ruins, steamship_wreck=steamship_wreck, county_line_station=county_line_station, smolvud_jetty=smolvud_jetty, clinton_porch=clinton_porch, milk_honey_lot=milk_honey_lot, river_shallows=river_shallows, sisters_wyrd_hill=sisters_wyrd_hill, liza_hillside=liza_hillside, iris_caravan=iris_caravan, rainy_park_bench=rainy_park_bench)
if __name__ == '__main__': [ALL[k]() for k in (sys.argv[1:] or ALL)]
