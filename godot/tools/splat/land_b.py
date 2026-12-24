#!/usr/bin/env python3
"""land_b.py — the country round the places of volumes 6, 8 and 9 (land.py says why and how).
DRAFT 1 (2026-12-24). One function a place, or one for places that share a set; each writes stages/land_*.json.

  python3 godot/tools/splat/land_b.py [name ...]
"""
import json, math, os, sys
from land import Land
from stages import HERE

BRICK, ROOF = ['#9a6a58', '#b59a86', '#a88a72', '#c2b8a4', '#a7a894', '#8f7a6a', '#b9ad98'], ['#6a5b52', '#5f5a58', '#75665a', '#584f4c']
CARS = ['#8a8f96', '#d8d6cc', '#5a4640', '#3f4e60', '#7a3a34', '#b8b4a8', '#4a4c50']


class Kit(Land):
    def at(self, x, z, yaw):
        """from a thing's own right and front to the ground: front is +z at yaw 0, +x at yaw 90"""
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return lambda a, b: (x + a * c + b * s, z - a * s + b * c)

    def treeline(self, p, q, h, deep=8, step=None, col=('#44503a', '#3d4a38', '#4d5840')):
        """land.py's wood with a third of the crowns, for the sets that have many of them round: a ball costs the renderer as much as 300 boxes"""
        L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(2, int(L / (step or h * .55))); nx, nz = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
        for row in range(2):
            for i in range(n):
                t = (i + self.u(.15, .85) + .5 * row) / n; d = row * deep * .5 + self.u(0, deep * .4); x, z = p[0] + (q[0] - p[0]) * t + nx * d, p[1] + (q[1] - p[1]) * t + nz * d; k = h * self.u(.74, 1.1) * (1 + .14 * row); y = self.g(x, z); w = k * self.u(.62, .85)
                if row: self.add('ball', x, y + k * .5, z, w * 1.1, k, w * 1.1, self.r.choice(col))
                else: self.add('ball', x, y + k * .32, z, w * 1.2, k * .72, w * 1.2, self.r.choice(col)); self.add('ball', x + self.u(-.2, .2) * w, y + k * .70, z, w * .85, k * .56, w * .85, self.r.choice(col))

    def strip(self, p, q, w, h, col, y=None):
        """a long thing on the ground from p to q: a road, a walk, a fence"""
        dx, dz = q[0] - p[0], q[1] - p[1]; m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); y = self.g(*m) if y is None else y; self.box(m[0], y + h / 2, m[1], w, h, math.hypot(dx, dz), col, yaw=math.degrees(math.atan2(dx, dz)))

    def road(self, p, q, w, y=.0, dash=None, col='#55524f'):
        self.strip(p, q, w, .04, col, y)
        if dash:
            L = math.hypot(q[0] - p[0], q[1] - p[1]); n = int(L / 9); f = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            for i in range(n): self.strip(f((i + .3) / n), f((i + .3) / n + 3 / L), .12, .02, dash, y + .04)

    def fence(self, p, q, h=1.85, col='#8f7f6c', post=2.4):
        """a board fence: one sheet of boards, posts and a cap"""
        L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int(L / post)); self.strip(p, q, .05, h, col); y = self.g((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); self.strip(p, q, .12, .06, '#7a6b5a', y + h)
        for i in range(n + 1): self.box(p[0] + (q[0] - p[0]) * i / n, y + h * .52, p[1] + (q[1] - p[1]) * i / n, .12, h * 1.04, .12, '#7a6b5a')

    def ranch(self, x, z, yaw=0, w=11, d=8, col=None, roof=None, side=1, tall=False, k=1., drive=0, lit=.4, back=False):
        """a tract house, ridge along the street: garage to one side, porch, windows, chimney. drive: metres to the walk"""
        y = self.g(x, z); at = self.at(x, z, yaw); col = col or self.r.choice(BRICK); roof = roof or self.r.choice(ROOF); w, d = w * k, d * k; H = (5.4 if tall else 2.9) * k; b = self.box
        b(x, y + H / 2, z, w, H, d, col, yaw=yaw); rise = d * .27; a = math.degrees(math.atan2(rise, d / 2 + .4)); L = math.hypot(rise, d / 2 + .5) + .1
        for s in (-1, 1): q = at(0, s * (d / 4 + .2)); b(q[0], y + H + rise * .46, q[1], w + .8, .16, L, roof, yaw=yaw, pitch=s * a)
        for s in (-1, 1): q = at(s * (w / 2 - .06), 0); [b(q[0], y + H + rise * (.14 + .22 * i), q[1], .1, rise * .24, d * (.86 - .24 * i), col, yaw=yaw) for i in range(4)]
        q = at(-side * w * .36, -d * .1); b(q[0], y + H + rise + .15, q[1], .7 * k, 1.5 * k, .6 * k, '#8a5a4a', yaw=yaw)
        for f in ((1, -1) if back else (1,)):
            for lev in range(2 if tall else 1):
                for u in ((-.34, -.12, .14, .36) if lev or f < 0 else (-.34, -.14)):
                    u = u * side if f > 0 else u; q = at(u * w, f * (d / 2 + .03)); b(q[0], y + (1.55 + 2.65 * lev) * k, q[1], 1.5 * k, 1.15 * k, .08, '#e0b868' if self.r.random() < lit else '#5a626a', yaw=yaw)
        q = at(side * w * .33, d / 2 + .04); b(q[0], y + 1.1 * k, q[1], w * .26, 2.15 * k, .08, '#d8d2c4', yaw=yaw); q = at(side * w * .07, d / 2 + .04); b(q[0], y + 1.05 * k, q[1], .95 * k, 2.1 * k, .08, '#6a4038', yaw=yaw); q = at(side * w * .07, d / 2 + .8); b(q[0], y + 2.6 * k, q[1], 2.6 * k, .12, 1.7 * k, roof, yaw=yaw)
        for s in (-1, 1): q = at(side * w * .07 + s * 1.15 * k, d / 2 + 1.5 * k); b(q[0], y + 1.3 * k, q[1], .12, 2.6 * k, .12, '#e4dfd4', yaw=yaw)
        if drive: q, r = at(side * w * .33, d / 2), at(side * w * .33, d / 2 + drive); self.strip(q, r, 3.2 * k, .05, '#a8a398'); r = at(side * w * .33 - 2.6, d / 2 + drive + .2); self.box(r[0], y + .55, r[1], .1, 1.1, .1, '#4a4a4c'); self.box(r[0], y + 1.2, r[1], .22, .24, .45, '#3a3c40', yaw=yaw)

    def store(self, x, z, yaw=0, w=20, d=12, h=4.4, col=None, n=3, glass=True, back=False, units=2):
        """a plain flat-roofed shop building: parapet, n shop fronts under one awning, boxes on the roof; back: service doors behind"""
        y = self.g(x, z); at = self.at(x, z, yaw); col = col or self.r.choice(['#b8a890', '#a89a88', '#c4b8a0', '#9a8c80']); b = self.box; b(x, y + h / 2, z, w, h, d, col, yaw=yaw); q = at(0, 0); b(q[0], y + h + .06, q[1], w + .3, .12, d + .3, '#8a8278', yaw=yaw); q = at(0, d / 2 + .06); b(q[0], y + h - .55, q[1], w, .8, .1, '#d0c8b8', yaw=yaw)
        for i in range(n if glass else 0):
            a = w * ((i + .5) / n - .5); c = w / n
            for k in (-1, 1): q = at(a + k * c * .27, d / 2 + .04); b(q[0], y + 1.45, q[1], c * .34, 2.1, .08, '#6f8086', yaw=yaw)
            q = at(a, d / 2 + .04); b(q[0], y + 1.15, q[1], 1.0, 2.3, .08, '#4c565c', yaw=yaw)
        if glass: q = at(0, d / 2 + .9); b(q[0], y + 2.95, q[1], w, .16, 1.8, '#7a6a5a', yaw=yaw)
        for i in range(n if back else 0): q = at(w * ((i + .3) / n - .5), -d / 2 - .04); b(q[0], y + 1.05, q[1], 1.0, 2.1, .08, '#5c5a58', yaw=yaw); q = at(w * ((i + .7) / n - .5), -d / 2 - .3); b(q[0], y + .5, q[1], .9, .9, .6, '#a8a49c', yaw=yaw)
        for i in range(units): q = at(w * ((i + .5) / units - .5) + self.u(-1, 1), self.u(-.2, .1) * d); b(q[0], y + h + .55, q[1], 1.9, 1.0, 1.4, '#9a9a96', yaw=yaw)

    def fir_wood(self, p, q, h, n, deep=10, col=('#33463a', '#3a4c40', '#41523f'), y=None):
        """a slope of firs seen from outside, each a stack of two cones"""
        L = math.hypot(q[0] - p[0], q[1] - p[1]); nx, nz = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
        for i in range(n):
            t, d = self.u(0, 1), self.u(0, deep); x, z = p[0] + (q[0] - p[0]) * t + nx * d, p[1] + (q[1] - p[1]) * t + nz * d; k = h * self.u(.65, 1.15); Y = self.g(x, z) if y is None else y(t, d); c = self.r.choice(col); self.add('cone', x, Y + k * .38, z, k * .40, k * .76, k * .40, c); self.add('cone', x, Y + k * .72, z, k * .26, k * .56, k * .26, c)

    def cottage(self, x, y, z, w, h, d, col, roof='#5a5250', yaw=0, wall=True):
        """a small house from afar: a box and a gable"""
        if wall: self.box(x, y + h / 2, z, w, h, d, col, yaw=yaw)
        for k in (-1, 1): q = self.at(x, z, yaw)(k * w * .27, 0); self.box(q[0], y + h + w * .15, q[1], w * .66, .12, d + .25, roof, yaw=yaw, roll=-k * 32)

    def barrio(self, p, q, depth, y0, y1, rows, size=3.4, lit=.35, cols=('#a8705a', '#5a8c86', '#b8963f', '#7a5a86', '#9a9284', '#8a6a5a', '#5f7a86', '#b0607a', '#c08a5a'), green='#4f5f48'):
        """a hillside stacked with small painted houses, facing back over p-q (the hill stands to the left of p to q), row over row, each
        row a terrace; smaller toward the top, so the hill looks as high as it should"""
        dx, dz = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dz); ux, uz = dx / L, dz / L; nx, nz = uz, -ux; yaw = math.degrees(math.atan2(-nx, -nz))
        for r in range(rows):
            t = r / max(1, rows - 1); d = depth * t; Y = y0 + (y1 - y0) * t ** .9; k = size * (1 - .5 * t); w = L * (1 - .28 * t); m = (p[0] + dx / 2 + nx * (d + 2), p[1] + dz / 2 + nz * (d + 2)); self.box(m[0], (Y - 6) / 2, m[1], w, Y + 6, depth / rows + 4, green, yaw=yaw); x = -w / 2
            while x < w / 2:
                a = k * self.u(.8, 1.7); h = k * self.u(.8, 1.7); e = self.u(-.6, .6)
                if self.r.random() < .14: c = (m[0] + ux * (x + a / 2) - nx * (depth / rows / 2 + 1.4), m[1] + uz * (x + a / 2) - nz * (depth / rows / 2 + 1.4)); self.add('ball', c[0], Y + k * .4, c[1], a * 1.2, k * 1.1, a * 1.2, '#4a6040'); x += a; continue
                c = (m[0] + ux * (x + a / 2) - nx * (depth / rows / 2 + 1.2 + e), m[1] + uz * (x + a / 2) - nz * (depth / rows / 2 + 1.2 + e)); self.box(c[0], Y + h / 2 - k * .2, c[1], a * .97, h + k * .4, k * 1.3, self.r.choice(cols), yaw=yaw); f = (c[0] - nx * k * .67, c[1] - nz * k * .67)
                for g in range(1 if h < k * 1.25 else 2):
                    for o in (-.22, .22): self.box(f[0] + ux * a * o, Y + k * (.45 + .72 * g), f[1] + uz * a * o, a * .18, k * .30, .08, '#e8b45a' if self.r.random() < lit else '#3c4048', yaw=yaw)
                x += a

    def front(self, x, z, yaw, w, h, d, col, lit=.3, balcony=False, shutter='#4a4a50'):
        """a town house wall to wall with the next: a shutter below, windows above"""
        y = self.g(x, z); at = self.at(x, z, yaw); self.box(x, y + h / 2, z, w, h, d, col, yaw=yaw); q = at(-w * .16, d / 2 + .04); self.box(q[0], y + 1.45, q[1], w * .5, 2.6, .08, shutter, yaw=yaw); q = at(w * .32, d / 2 + .04); self.box(q[0], y + 1.1, q[1], 1.0, 2.2, .08, '#5a4030', yaw=yaw); q = at(0, d / 2 + .08); self.box(q[0], y + h - .15, q[1], w, .3, .3, '#8a8278', yaw=yaw)
        for lev in range(1, int((h - .6) / 2.9)):
            for o in (-.27, .27): q = at(o * w, d / 2 + .04); self.box(q[0], y + 2.9 * lev + 1.5, q[1], 1.0, 1.7, .08, '#e8b45a' if self.r.random() < lit else '#3a3f48', yaw=yaw)
            if balcony: q = at(0, d / 2 + .45); self.box(q[0], y + 2.9 * lev + .5, q[1], w * .8, .1, .9, '#8a8278', yaw=yaw); q = at(0, d / 2 + .88); self.box(q[0], y + 2.9 * lev + 1.0, q[1], w * .8, .9, .06, '#3f4246', yaw=yaw)

    def ground(self, x, z, w, d, top, col='#7d8060'): self.box(x, top - .15, z, w, .3, d, col)

    def cedar(self, x, z, h, col='#46523c'): y = self.g(x, z); self.add('ball', x, y + h * .30, z, h * .85, h * .66, h * .8, col); self.add('ball', x + self.u(-.1, .1) * h, y + h * .62, z, h * .58, h * .60, h * .55, col)

    def car(self, x, z, yaw=0, col=None, truck=False, y=None):
        """nose to +z at yaw 0"""
        y = self.g(x, z) if y is None else y; at = self.at(x, z, yaw); col = col or self.r.choice(CARS); self.box(x, y + .66, z, 1.78, .58, 4.5 if not truck else 5.2, col, yaw=yaw); q = at(0, -.2 if not truck else .5); self.box(q[0], y + 1.18, q[1], 1.5, .50, 2.3 if not truck else 1.7, '#39424a', yaw=yaw); self.box(q[0], y + 1.45, q[1], 1.4, .08, 1.8 if not truck else 1.5, col, yaw=yaw)
        if truck: q = at(0, -1.6); self.box(q[0], y + 1.02, q[1], 1.7, .2, 1.9, col, yaw=yaw)
        for a in (-.8, .8):
            for b in (-1.4, 1.4): q = at(a, b); self.cyl(q[0], y + .33, q[1], .66, .22, .66, '#1f1f21', yaw=yaw, roll=90)

    def lamp(self, x, z, h=7, yaw=0, col='#6a6c70'):
        y = self.g(x, z); at = self.at(x, z, yaw); self.cyl(x, y + h / 2, z, .14, h, .14, col); q = at(0, .8); self.box(q[0], y + h, q[1], .1, .1, 1.7, col, yaw=yaw); q = at(0, 1.6); self.box(q[0], y + h - .08, q[1], .3, .14, .6, '#e8ddb8', yaw=yaw)

    def pine(self, x, z, h, col='#3f4f3a'):
        """a loblolly: a long bare stem, the crown in the upper half"""
        y = self.g(x, z); self.cyl(x, y + h * .42, z, h * .025, h * .84, h * .025, '#6a5546')
        for i in range(5): a = i * 2.4 + self.u(0, 1); w = h * (.30 - .042 * i); self.add('ball', x + math.cos(a) * h * .05, y + h * (.55 + .105 * i), z + math.sin(a) * h * .05, w, h * .15, w, col)

    def bush(self, x, z, k, col=None): self.add('ball', x, self.g(x, z) + k * .3, z, k * self.u(1.3, 2.2), k, k * self.u(1.3, 2), col or self.r.choice(['#5a6a3c', '#6f7046', '#4c6a34', '#667048']))

    def ring(self, c, r, h, deep=8, n=12, gaps=(), **k):
        """a treeline all the way round c; gaps: the sides (by number) that something else closes"""
        for i in range(n):
            if i in gaps: continue
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1.04) / n; self.treeline((c[0] + r * math.cos(b), c[1] + r * math.sin(b)), (c[0] + r * math.cos(a), c[1] + r * math.sin(a)), h, deep=deep, **k)


FAR = dict(col=('#566052', '#5c6658', '#626c5e'))      # the last treeline: paler


def open_sky(name):
    """a stage of stages.py without its painted sky, a ball 115 m off that would stand in front of the land: stages/NAME_open.json, made
    from the stage as it is. (PlaceCapture could skip the dome instead when a plan has a reach; then these copies can go.)"""
    json.dump([i for i in json.load(open('%s/stages/%s.json' % (HERE, name))) if i[0] != 'dome'], open('%s/stages/%s_open.json' % (HERE, name), 'w')); print(name + '_open')


def meadowlark():
    """Meadowlark Circle: "Every tool in Harmony Creek knows what it is for", a tract of ranch houses, one shape repeated;
    the tower over the roofs, back fences, the next streets' roofs behind them, trees, trees"""
    s = Kit(seed=3); s.g = lambda x, z: 0.
    for x in (-56, -74, -92, -110): s.ranch(x, -19.5, 0, drive=10.4, side=1 if x % 4 else -1); s.box(x, .0, -10.2, 17.7, .03, 10.4, '#6a7a4c')
    for x in (-42, -60, -78, -96, -114): s.ranch(x, 19.5, 180, drive=10.4); s.box(x, .0, 10.2, 17.7, .03, 10.4, '#6a7a4c')
    for z in (-22, -2, 18): s.ranch(-141, z, 90, k=.95)
    s.ranch(60, -19, -36, drive=9); s.ranch(63.5, 17.6, -139, drive=9.5)                      # the two that share the bulb with Don Geller
    # back fences and the ones between the houses
    s.fence((-130, -33), (80, -33)); s.fence((-130, 33), (28, 33)); s.fence((80, -33), (80, 23.5)); s.fence((80, 23.5), (62, 23.5))
    for a in (-29, -11, 7, 25): s.fence((a - 4, -20), (a + 4, -20))
    for a in (-15, 3): s.fence((a - 4, 20), (a + 4, 20))
    s.fence((17.2, 20), (21.5, 20)); s.fence((21.5, 20), (21.5, 33)); s.fence((39.2, -20), (50, -26)); s.fence((74, 5), (80, 5)); s.fence((74, -5), (80, -5))
    # the next streets: their backs, a storey or two over the fences
    for i in range(11): s.ranch(-118 + i * 18.2, -46 - (i % 2), 180, tall=i % 4 == 1, back=True, lit=.25)
    for i in range(8): s.ranch(-116 + i * 18.4, 46 + (i % 2), 0, tall=i % 4 == 2, back=True, lit=.25)
    for i in range(5): s.ranch(93, -40 + i * 18, 90, tall=i % 3 == 1, back=True, lit=.25)
    # yard trees: live oaks behind the roofs, a few in the front lawns down the block
    for x, z, h in ((-47, -28, 9), (-29, -28, 8), (-11, -29, 10), (7, -28, 8.5), (24, -28.5, 10), (44, -26, 9), (74, -26, 9), (-33, 28, 9), (-14, 28.5, 10), (2.5, 28, 8), (76, 14, 8), (-29, -10.6, 7.5), (-47.5, -10.6, 7), (-33.5, 10.8, 8), (-51, 10.8, 7), (-69, -10.6, 7.5), (-87, 10.6, 8)): s.oak(x, z, h)
    for x in (-64, -48, -80): s.car(x, 4 * (1 if x % 3 else -1) * .62, 90)
    for x in (-60, -90, -120): s.lamp(x, 4.9, 6, 180)
    s.lamp(-105, -4.9, 6)
    # the woods the tract was cut out of: a near line, a far one
    s.treeline((-160, -64), (120, -64), 9, deep=8); s.treeline((120, 70), (-160, 66), 9.5, deep=8); s.treeline((112, -80), (112, 80), 10, deep=9); s.treeline((-158, 80), (-158, -80), 9.5, deep=8)
    s.treeline((-200, -108), (170, -108), 16, deep=12, **FAR); s.treeline((170, 112), (-200, 112), 16, deep=12, **FAR); s.treeline((158, -125), (158, 125), 16, deep=12, **FAR); s.treeline((-200, 125), (-200, -125), 15, deep=12, **FAR)
    for i in range(22): s.bush(s.u(24, 74), s.u(52, 62), s.u(.8, 2))
    s.save('land_meadowlark')



def new_auburn():
    """Cosmic Comics' lot, "in the strip mall on Linden", where Sam "turns onto Linden" and the sedan pulls out behind her:
    Linden before the lot, small shops across it, the strip running on, cedar scrub and live oaks past the back road"""
    s = Kit(seed=11); s.g = lambda x, z: -.06; b = s.box
    # the shop fronts of the strip itself: the set has only the one door
    for z0, w in ((-56.1, 2.8), (-51.6, 2.8), (-46.6, 2.8), (-41.5, 2.8), (-37.4, 2.0)): b(22.03, 1.45, z0, .06, 1.9, w, '#6f8086'); b(22.06, 1.45, z0, .08, 1.9, .08, '#d0c8b8'); b(22.06, 2.44, z0, .10, .08, w + .16, '#d0c8b8'); b(22.06, .46, z0, .10, .08, w + .16, '#d0c8b8')
    for z0 in (-54.0, -44.2, -39.3): b(22.03, 1.1, z0, .06, 2.2, .95, '#4c565c')
    b(22.75, 2.68, -47, 1.5, .12, 22, '#7a6a5a')
    # the lot runs on to the north before the next building of the strip, and out to the road by two mouths
    b(28.7, -.05, -72, 10.6, .1, 27, '#5a595a'); b(35.4, -.05, -40, 3, .1, 7, '#5a595a'); b(35.4, -.05, -66, 3, .1, 7, '#5a595a'); [b(30.5, .012, -60 - 2.8 * i, 5, .02, .1, '#c8c4b0') for i in range(9)]; b(23.0, .03, -72, 1.1, .16, 26, '#a8a49a'); s.store(17, -72, 90, w=25, d=11, h=4.6, n=4, col='#b3a48c', units=3)
    for x, z, y, t in ((30.6, -64.4, 90, 0), (30.7, -72.8, -90, 1), (30.4, -78.5, 90, 0)): s.car(x, z, y, truck=t)
    s.road((40.5, -240), (40.5, 150), 8.4, -.05, '#c8a850'); b(45.8, -.02, -45, 1.6, .12, 390, '#a8a49a'); s.poles((49.5, -174), (49.5, 60), 26, 9.5)
    s.car(38.6, -92, 180, '#5a4640', y=-.02); s.car(42.4, -12, 0, '#b8b4a8', y=-.02); s.car(42.5, -118, 0, '#3f4e60', truck=True, y=-.02)
    # across Linden: small shops, a works shed, a filling station's roof
    b(56, -.05, -62, 11, .1, 96, '#64625f'); s.store(68, -84, -90, w=26, d=12, h=4.4, n=3); s.store(69, -52, -90, w=20, d=11, h=5.2, n=2, col='#a88a78'); s.store(67, -28, -90, w=15, d=10, h=3.8, n=2, col='#c4b8a0')
    b(60, 4.9, 2, 11, .7, 15, '#c8c4bc'); [s.cyl(60 + i * 3.4, 2.2, 2 + k * 5, .3, 4.6, .3, '#9a9a96') for i in (-1, 1) for k in (-1, 1)]; [b(60, .75, 2 + k * 4.6, .8, 1.5, .5, '#8a8f96') for k in (-1, 1)]; s.store(74, 2, -90, w=14, d=8, h=3.6, n=2); b(58, -.05, 2, 20, .1, 22, '#64625f')
    for x, z, y in ((56, -80, 0), (56.4, -88, 0), (55.8, -56, 180), (56.2, -47, 0), (56, -30, 180)): s.car(x, z, y)
    for x, z, h in ((57, -68, 7), (58, -39, 8), (54, -14, 8), (84, -68, 9), (82, -36, 9), (30, -22, 8), (27, -4, 9), (31, 16, 8), (10, -88, 8), (28, -96, 9)): s.oak(x, z, h)
    s.houses((92, -20), (92, 60), 6, k=.9); s.houses((90, -140), (92, -98), 4, k=.9)
    # south of the lot: a board fence hides the houses' yards, dry grass, cedars
    s.fence((23.6, -34.5), (23.6, 8), 1.8); s.fence((23.6, -34.5), (18.5, -34.5), 1.8)
    for i in range(34): x, z = s.u(26, 35), s.u(-33, 34); s.bush(x, z, s.u(.3, .8), '#a09868')
    for i in range(16): s.cedar(s.u(12, 34), s.u(-128, -92), s.u(2.5, 5)); s.cedar(s.u(-52, -34), s.u(-60, 30), s.u(2.5, 5))
    s.treeline((104, -150), (104, 90), 9.5, deep=8); s.treeline((132, -200), (132, 140), 15, deep=12, **FAR); s.treeline((-90, -138), (110, -138), 9.5, deep=8); s.treeline((-120, -190), (140, -190), 15, deep=12, **FAR); s.treeline((110, 64), (-60, 64), 9.5, deep=8); s.treeline((140, 112), (-120, 112), 15, deep=12, **FAR)
    s.treeline((-62, 70), (-62, -145), 9, deep=8); s.treeline((-104, 120), (-104, -195), 15, deep=12, **FAR); s.save('land_new_auburn')


def pit_stop():
    """Behind the Pit Stop: "the strip-mall parking lot and the Coin Wash next door", the state highway in front, and
    at the back what lies behind such a strip: an alley, a ditch, back yards, live oaks and cedar scrub"""
    s = Kit(seed=13); s.g = lambda x, z: -.04; b = s.box; s.ground(0, -10, 520, 520, -.09)
    # next door, the strip going on east: the alley, the wash with its vents, more backs of shops
    b(10.6, -.05, -10.6, 6.0, .1, 23, '#5a595a'); b(43, -.05, -17, 60, .1, 10.4, '#5a595a'); s.store(22.5, -5.6, 0, w=17.5, d=12.6, h=4.3, n=2, col='#c2bba8', back=True, units=3); s.store(46.5, -5.2, 0, w=29, d=13, h=5.0, n=4, col='#a88a78', back=True, units=4); s.store(74, -5.4, 0, w=24, d=12, h=4.2, n=3, back=True)
    for i in range(5): s.cyl(15.6 + i * 1.5, 1.9, -12.1, .34, .5, .34, '#b8b8b4', pitch=90); b(15.6 + i * 1.5, 1.6, -12.2, .3, .7, .3, '#a8a8a4')
    for x, c in ((27.5, '#3f5a48'), (45, '#5a4a3c'), (66, '#3f5a48')): b(x, .65, -13.4, 1.9, 1.3, 1.1, c); b(x, 1.34, -13.4, 2.0, .08, 1.2, '#2f3432')
    s.car(33, -14.2, 90); s.car(52, -14.4, -90, truck=True); s.car(60, -18.6, 0); s.fence((13.6, -22), (84, -22), 1.8)
    b(10.5, .9, -22, 6.1, 1.75, .04, '#5c665a'); s.poles((-98, -25.6), (136, -25.6), 26, 9)
    b(-9.9, -.05, -19.6, 7.2, .08, 5.1, '#5a595a')                                           # the corner of the lot the set left open
    # past the fence: the mown strip, the ditch, back fences and the roofs of a street
    b(0, -.04, -36.4, 220, .04, 2.6, '#5c5e42'); s.fence((-60, -41), (96, -41), 1.85)
    for i in range(9): s.ranch(-58 + i * 18.4, -52 - (i % 2), 180, tall=i % 5 == 3, back=True, lit=0)
    for x, z, h in ((-47, -45, 8), (-29, -45.4, 9), (-21, -31, 7), (-9.5, -45, 9.5), (9, -46, 8), (28, -45, 9), (46, -45.6, 10), (64, -45, 8), (18, -30.5, 6.5), (-20, -8, 8), (-27, 8, 9), (-24, -24, 7)): s.oak(x, z, h)
    for i in range(26): s.bush(s.u(-32, 60), s.u(-39, -26), s.u(.5, 1.5))
    for i in range(12): s.cedar(s.u(-34, -17), s.u(-34, 0), s.u(2, 4.2))
    # west: the side road, small houses
    s.road((-41, -120), (-41, 120), 7, -.06, '#c8a850'); s.houses((-57, -34), (-57, 60), 9, k=1.); s.poles((-46.5, -84), (-46.5, 98), 26, 9)
    # south: the highway, the fronts across it
    b(0, -.075, 6.5, 330, .1, 8, '#55524f'); [b(-160 + i * 9, -.02, 6.5, 3, .02, .14, '#c8a850') for i in range(36) if abs(-160 + i * 9) > 13]; s.store(-30, 20, 180, w=22, d=12, h=4.6, n=3); s.store(28, 21, 180, w=28, d=13, h=5, n=4); s.store(60, 21, 180, w=26, d=12, h=4.2, n=3); s.shed(96, 22, 30, 6, 16, '#93897c')
    b(0, -.05, 12.4, 220, .08, 3, '#a8a49a'); s.car(-26, 12, 90); s.car(34, 8.6, 90, y=0); s.car(-24, 4.6, -90, truck=True, y=0)
    s.treeline((-84, -74), (120, -74), 9.5, deep=8); s.treeline((-140, -112), (150, -112), 15, deep=12, **FAR); s.treeline((120, 60), (-84, 60), 9.5, deep=8); s.treeline((150, 100), (-140, 100), 15, deep=12, **FAR); s.treeline((112, -80), (112, 66), 9.5, deep=8); s.treeline((140, -120), (140, 110), 15, deep=12, **FAR); s.treeline((-78, 66), (-78, -80), 9, deep=8); s.treeline((-122, 110), (-122, -120), 15, deep=12, **FAR); s.save('land_pit_stop')


def gallatin():
    """the south end of Gallatin Avenue: "The creek behind the Albertsons moves at the pace it always moves. The water
    tower stands at the south end of Gallatin." The avenue running back north into town, the next streets, the creek's trees"""
    s = Kit(seed=17); s.g = lambda x, z: -.05; b = s.box; s.ground(0, 0, 560, 560, -.13)
    s.road((0, -19.5), (0, -170), 8, -.05, '#c8a850')
    for k in (-1, 1): b(k * 5.6, -.0, -95, 1.6, .12, 150, '#a8a49a')
    for i in range(5):
        for k in (-1, 1): s.ranch(k * 15, -30 - i * 18.5 - 3 * k, -90 * k, drive=5, lit=.25, side=k); s.oak(k * 9.6, -39 - i * 18.5 - 3 * k, 6.5 + i % 2)
    s.store(-34, -136, 90, w=48, d=34, h=8, n=4, col='#b8a890', units=5); b(-9, -.03, -136, 14, .06, 56, '#64625f')                       # the one big plain store up the avenue
    s.poles((-6.8, -40.1), (-6.8, -170), 26, 9)
    # the set's six near houses are boxes under two slabs that lean the wrong way (dropped): roofs, gables, windows, and wires between its poles
    for k, z, H in ((-1, -12, 3.7), (-1, 4, 3.8), (-1, 20, 3.6), (1, -8, 3.6), (1, 8, 3.5), (1, 24, 4.0)):
        for e in (-3.96, 3.96): [b(k * 14, H + .11 + .22 * i, z + e, 8.8 * (1 - (i + .75) / 9.6), .24, .12, '#b0a898') for i in range(9)]
        for q in (-1, 1): b(k * 14 + q * 2.42, H + .98, z, 5.4, .16, 8.9, '#5a5250', roll=-q * 23.5)
        for e in (-2.6, 2.4): b(k * 9.46, 1.75, z + e, .08, 1.35, 1.5, '#e0b868' if s.r.random() < .4 else '#5a626a'); b(k * 9.44, 1.02, z + e, .12, .1, 1.7, '#d8d2c4')
        b(k * 8.7, 2.62, z, 1.6, .12, 2.4, '#5a5250'); [b(k * 8.0, 1.3, z + q, .12, 2.6, .12, '#d8d2c4') for q in (-1.05, 1.05)]
    for q0, q1 in ((-40.1, -14), (-14, 2), (2, 18), (18, 34)):
        for o in (-.6, 0, .6): s.bar((-6.8 + o, 8.72, q0), (-6.8 + o, 8.25, (q0 + q1) / 2), .04, '#2c2a2c'); s.bar((-6.8 + o, 8.25, (q0 + q1) / 2), (-6.8 + o, 8.72, q1), .04, '#2c2a2c')
    # the streets either side: back fences, roofs, trees over them
    for k in (-1, 1):
        s.fence((k * 25, -110), (k * 25, 30), 1.85)
        for i in range(8): s.ranch(k * 37, -100 + i * 18 + 4 * k, 90 * k, tall=i % 4 == 2, back=True, lit=.25)
        for i in range(7): s.oak(k * 29.5, -90 + i * 19 + 5 * k, 8 + (i * 3) % 4)
        s.ranch(k * 40, 48, 90 * k, back=True, lit=.25); s.ranch(k * 41, 68, 90 * k, back=True, tall=k > 0, lit=.25); s.fence((k * 33.5, 41), (k * 33.5, 92), 1.6)
        s.treeline((k * 62, -130 * k), (k * 62, 120 * k), 9.5, deep=8) if k > 0 else s.treeline((-62, 120), (-62, -130), 9.5, deep=8); s.treeline((k * 100, -190 * k), (k * 100, 170 * k), 16, deep=12, **FAR)
    for x, z, h in ((16, 34, 7), (-26, 35, 8), (26, 34.5, 8), (-22, 27, 6)): s.oak(x, z, h)
    # the lot by day: ruts, pipe, a second machine; past the tower the creek's trees
    for i in range(7): s.cyl(-24 + i * .02, .35 + .6 * (i // 4), 60 + (i % 4) * .75 + .37 * (i // 4), .7, 7, .7, '#8a9a92', roll=90)
    b(-14, 1.15, 56, 3.2, 1.5, 2.2, '#c8963a'); b(-14, 2.4, 56.3, 1.6, 1.2, 1.5, '#c8963a'); b(-14, .4, 56, 5, .75, 2.6, '#3a3a3a'); b(-10.6, .7, 56, .25, 1.3, 3.1, '#a8a49a')
    for i in range(30): s.bush(s.u(-60, 60), s.u(94, 102), s.u(.8, 2.4))
    s.treeline((68, 106), (-68, 106), 12, deep=9); s.treeline((110, 140), (-110, 140), 17, deep=12, **FAR); s.treeline((-110, -176), (110, -176), 13, deep=12, **FAR); s.save('land_gallatin')


def whataburger():
    """the Whataburger: "an orange A-frame in the dark", "the only lit thing for a mile in either direction except the
    freeway, like a boat". So round it nothing has a light but the road overhead: a dark city lot, low dark roofs, trees"""
    s = Kit(seed=19); s.g = lambda x, z: -.05; b = s.box; s.ground(0, 0, 190, 190, -.08, '#4e5148')      # sheds and trees stand near, a black ring close round the light
    # the feeder road and the freeway run on both ways, the far side of the freeway has its own feeder
    for k in (-1, 1):
        b(k * 72, .0, 17, 54, .06, 9, '#3a3b40'); b(k * 72, .05, 17, 54, .02, .14, '#c8b060'); b(k * 71, 6.2, 33, 50, 1.3, 12, '#7d7b7c'); b(k * 71, 7.3, 27.2, 50, .9, .3, '#8a8888'); b(k * 71, 7.3, 38.8, 50, .9, .3, '#8a8888')
        for i in range(5): b(k * (50 + 10 * i), 2.8, 33, 1.4, 5.6, 2.4, '#74727a')
        for i in range(3): x = k * (54 + 18 * i); s.cyl(x, 10.5, 27.4, .14, 6, .14, '#5a5c60'); b(x, 13.4, 27.9, .3, .1, 1.2, '#f6dca0')
        b(k * 52, .06, 6, 1.4, .3, 58, '#8a867c')
    b(0, 7.3, 38.8, 92, .9, .3, '#8a8888'); b(0, .0, 50, 190, .06, 9, '#3a3b40'); b(0, 7.05, 33, 190, .5, .25, '#8a8888'); s.poles((-90, 22.6), (94, 22.6), 23, 9)
    # under and past it: closed sheds, their yards, trees, all dark
    for x, w, h, c in ((-72, 34, 6, '#6a6660'), (-34, 26, 7, '#5f6064'), (6, 38, 5.4, '#6e665e'), (46, 24, 7.5, '#5c5a5c'), (78, 26, 6, '#68645e')): s.shed(x, 66, w, h, 14, c, roof='#55524e')
    s.treeline((78, 82), (-78, 82), 10, deep=7, col=('#39423a', '#404a40'))
    # behind it, over the drive: a slack chain fence, a ditch, a field gone to weeds, a closed long roof, trees
    for i in range(33): s.cyl(-48 + 3 * i, 1.0, -41.5, .07, 2.0, .07, '#7a7c7e')
    b(0, 1.95, -41.5, 96, .05, .05, '#7a7c7e'); b(0, 1.0, -41.5, 96, .04, .03, '#7a7c7e'); s.poles((-88, -44.5), (90, -44.5), 25, 10)
    for i in range(40): s.bush(s.u(-70, 70), s.u(-60, -43), s.u(.5, 1.6), s.r.choice(['#454a3a', '#4e4f3c', '#3f4838']))
    s.houses((-74, -66), (14, -70), 9, h=4.4, k=1.); s.shed(52, -66, 44, 6.5, 14, '#66625c', roof='#524e4a', doors=4); s.treeline((-84, -78), (84, -78), 11, deep=8, col=('#39423a', '#404a40'))
    # left and right along the feeder: empty lots, a dark box of a building each side, far trees
    s.store(-66, -8, 90, w=24, d=14, h=5, n=2, col='#6e6a64'); b(-55.5, -.04, -8, 7, .06, 26, '#45464c'); s.store(68, -10, -90, w=28, d=14, h=5.4, n=3, col='#6a6460'); b(57, -.04, -10, 7, .06, 30, '#45464c')
    for x, z, h in ((-56, -28, 8), (-50, 10, 6), (56, -32, 9), (51, 9, 6), (-60, -48, 9), (64, -46, 9)): s.oak(x, z, h)
    for k in (-1, 1): s.treeline((k * 78, -66 * k), (k * 78, 66 * k), 10, deep=6, col=('#39423a', '#404a40'))
    s.save('land_whataburger'); open_sky('whataburger')


def avenida():
    """Avenida Sin Nombre at the van stand: the avenue runs on south to the cathedral and north under the broken road; "the
    whole of Por Puesto lay below him in its bowl", painted houses up every slope"""
    s = Kit(seed=23); s.g = lambda x, z: -.02; b = s.box; s.ground(0, 0, 200, 200, -.10, '#5a5a52'); C = ['#a8705a', '#5a8c86', '#b8963f', '#7a5a86', '#9a9284', '#8a6a5a', '#5f7a86', '#9a8450', '#b0607a']
    # the street goes on down to the cathedral square
    b(-6, -.05, 53, 16, .1, 38, '#4b4c52'); b(3.35, .05, 53, 4.1, .2, 38, '#7c7468'); b(-13.6, .05, 53, 3.2, .2, 38, '#6d675e'); b(-6, -.04, 79, 44, .1, 16, '#5c5a58')
    for side, x, yaw in ((1, 8.6, -90), (-1, -18.8, 90)):
        z = 32.4
        while z < 66: w = s.u(6, 8.5); s.front(x, z + w / 2, yaw, w - .1, s.u(6.5, 12), 7, s.r.choice(C), balcony=s.r.random() < .5); z += w
    for z in (36, 50, 64): s.lamp(-12.6, z, 6.4, 90); s.lamp(1.9, z + 6, 6.4, -90)
    for i, z in enumerate((44, 58)): s.tree(2.3, z, 6.2, 2.0, seed=40 + i)
    for i, z in enumerate((40.5, 48, 56, 63)): s.car((-11.4, -2.2)[i % 2], z, 180 * (i % 2), s.r.choice(C), y=0)
    for i in range(7): z = 14 + 9 * i; s.bar((-14.9, 7.4, z), (-5, 6.5, z + 1), .05, '#2c2a2c'); s.bar((-5, 6.5, z + 1), (5.3, 7.4, z + 2), .05, '#2c2a2c')
    b(-6, 5.5, 88, 13, 11, 9, '#cfc4ae'); s.add('cone', -6, 12.4, 86, 15, 3.4, 5, '#a8705a'); b(-6, 2.6, 83.3, 3, 5.2, .3, '#5a4030'); s.cyl(-6, 8.2, 83.4, 2.4, .2, 2.4, '#e8c878', pitch=90)
    for k in (-1, 1): b(-6 + k * 9, 8.5, 87, 5, 17, 5, '#cfc4ae'); b(-6 + k * 9, 18.6, 87, 3.8, 3.6, 3.8, '#d8cdb6'); b(-6 + k * 9, 18.7, 85, 1.4, 2.4, .2, '#3a3f48'); s.add('ball', -6 + k * 9, 20.8, 87, 3.8, 3.4, 3.8, '#a8705a'); s.cyl(-6 + k * 9, 23.2, 87, .14, 1.8, .14, '#4a4a4c')
    # the blocks behind the first houses, with their tanks
    for x, k in ((21, 1), (-32, -1)):
        z = -40
        while z < 62:
            w = s.u(8, 12); h = s.u(8, 15); b(x, h / 2, z + w / 2, 10, h, w - .4, s.r.choice(C)); s.cyl(x + s.u(-2, 2), h + 1.1, z + w / 2 + s.u(-2, 2), 1.7, 1.6, 1.7, '#3f4a54')
            for lev in range(1, int(h / 3)): [b(x - k * 5.05, lev * 3 + 1.4, z + w * f, .08, 1.3, 1.1, '#e8b45a' if s.r.random() < .4 else '#3a3f48') for f in (.25, .7)]
            z += w
    # the bowl: hills of houses east, west, south beside the cathedral, and the mountain's own foot under the lit cones
    s.barrio((36, -54), (36, 66), 44, 5, 33, 9, size=4.4); s.barrio((-46, 66), (-46, -54), 40, 5, 31, 9, size=4.4); s.barrio((-18, 77), (-52, 77), 12, 4, 17, 4, size=3.6); s.barrio((40, 77), (6, 77), 12, 4, 18, 4, size=3.6)
    # the overpass has two ends; the mountain has its lights
    for x in (-32, 22): b(x, 7.6, -33, 14, 1.3, 7, '#77757a'); b(x, 3.5, -33, 1.6, 7, 3, '#6e6c72')
    for x, r in ((-24, 17), (-6, 22), (12, 18), (26, 13)):
        cz = -40 + abs(x) * .4
        for i in range(int(r * 2.4)):
            t = s.u(.02, .62); a = s.u(-1.2, 1.2); X, Z = x + math.sin(a) * r * .75 * (1 - t), cz + math.cos(a) * r * .25 * (1 - t); k = 1.25 * (1 - .45 * t); b(X, r * .85 * t + k * .35, Z + .25, k * s.u(.9, 1.5), k * s.u(.8, 1.3), k * .9, s.r.choice(C)); s.r.random() < .5 and b(X, r * .85 * t + k * .45, Z + k * .52 + .25, k * .3, k * .35, .06, '#e8b45a')
    s.barrio((-46, -46), (52, -46), 20, 4, 14, 4, size=3.2); s.save('land_avenida'); open_sky('avenida_sin_nombre')


def glass_house():
    """Small Wood from the top of the north hill: "with the town spread out below them", Front Street along the seawall from the
    slip to the breakwater, the long pier, the chapel on its bluff; the north road; firs, and headlands round the bay"""
    s = Kit(seed=29); sea = lambda x: -4.6 + (-14 - x) * .1655; b = s.box; r = s.r; grass, wood = '#7a7a54', ('#33463a', '#3a4c40', '#41523f', '#38493a')
    # the hilltop goes on inland, rising a little under the firs, and falls away north and south
    s.ground(48, 0, 50, 150, -.06, grass); s.ground(6.5, 47, 37, 50, -.06, grass); s.ground(6.5, -47, 37, 50, -.06, grass); b(62, 1.2, 0, 34, 6, 150, '#6c7050', roll=7)
    for z0 in (52, -52): b(-15, -2.55, z0, 8.4, .8, 46, '#6a6c4c', roll=31)
    s.fir_wood((30, 62), (30, -62), 13, 60, deep=26); s.fir_wood((56, 74), (56, -74), 17, 60, deep=22, col=('#43544a', '#4a5b50')); s.fir_wood((26, -26), (-10, -34), 11, 26, deep=24); s.fir_wood((-8, 70), (30, 40), 12, 24, deep=16)
    # the north road, down the hill's shoulder toward the town, its crates at the bottom, the grass and the fence line of one post
    s.strip((13.6, 18), (12.4, 34), 3.0, .05, '#8f8468'); s.strip((12.4, 33), (4, 52), 2.9, .05, '#8f8468'); s.strip((4, 51), (-9, 62), 2.8, .05, '#8f8468')
    # the town below on the water: Front Street behind its seawall, streets climbing back, the chapel, the pier, slip, breakwater
    at = lambda x: sea(x) + .15; W = ['#c8c0b0', '#8a5a4a', '#6a8088', '#b8a070', '#d8d4c8', '#7a8a78', '#a86a50']
    b(-21.4, sea(-21.4) + .1, 28, 7.6, .3, 37, '#8a8874', roll=-9.4); b(-240, .66, 0, 386, .3, 760, '#5f7f8a')                         # the shelf the town stands on; the sea going on to its own horizon
    for i in json.load(open(HERE + '/stages/glass_house.json')):                                              # the stage's own town is boxes: roofs on them
        if i[0] == 'box' and i[1] < -19 and 12 < i[3] < 34 and 1.2 < i[4] < 1.4: s.cottage(i[1], i[2] + i[5] / 2 - .02, i[3], i[4], 0, i[6], '', wall=False)
    s.strip((-24.6, 11), (-24.6, 44), .4, 1.0, '#a8a49a', sea(-24.6)); s.strip((-23.6, 11), (-23.6, 44), 1.7, .1, '#8a8780', sea(-23.6) + .5)
    for i in range(15): z = 12 + i * 2.1; h = s.u(1.1, 1.9); s.cottage(-22.0, sea(-22) + .3, z, 1.6, h, 1.8, r.choice(W))
    for row in range(3):
        for i in range(12): z = 30 + i * 2.6 + row; x = -19.4 + row * 2.9; y = -4.0 + row * 1.25; h = s.u(1.0, 1.7); s.cottage(x, y - 1, z, 1.7, h + 1, 1.7, r.choice(W))
    b(-15.5, -1.3, 28, 1.7, 2.2, 3.2, '#e0dccf'); b(-15.5, .1, 28, 2.1, .9, 3.3, '#5a5250'); b(-16.2, -.3, 26.1, 1.1, 4.2, 1.1, '#e0dccf'); s.add('cone', -16.2, 2.6, 26.1, 1.4, 1.8, 1.4, '#5a5250'); s.cyl(-16.6, -.6, 28, .7, .1, .7, '#c89a6a', roll=90)      # its round window to the bay
    for i in range(90): z = s.u(-60, 9); x = -19 - s.u(0, 1.6); s.add('ball', x, sea(x) + .1, z, s.u(.7, 2.2), s.u(.6, 1.6), s.u(.7, 2.2), r.choice(['#5f5e58', '#54544f', '#6a675e']))      # rocks at the foot of the hill
    for i in range(16): x = -19.5 - i * .38; s.add('ball', x, sea(x) + .2, 9.4 + s.u(-.5, .5), s.u(.7, 1.5), s.u(.6, 1.1), s.u(.7, 1.5), '#5f5e58')
    p, q = (-25, sea(-25) + .55, 22), (-44, sea(-44) + .55, 25); s.bar(p, q, .5, '#5a4e44'); n = 13
    for i in range(n): t = i / (n - 1); x, y, z = (p[j] + (q[j] - p[j]) * t for j in range(3)); s.cyl(x, y - .5, z, .16, 1.4, .16, '#4a4038')
    b(-43.4, q[1] + .7, 24.9, 1.0, 1.0, 1.0, '#6a6058')
    for i in range(16): t = i / 15; x, z = -25 - 8 * t, 43 - 5 * t * t; s.add('ball', x, sea(x) + .2, z, 1.5, 1.2, 1.5, '#5a5a58')      # the breakwater
    for i in range(7): x, z = -27 - s.u(0, 7), s.u(12, 40); b(x, sea(x) + .3, z, .7, .45, 1.9, r.choice(['#d8d4c8', '#8a3a34', '#3f5a6a']), yaw=s.u(-30, 30)); s.cyl(x, sea(x) + 1.1, z, .06, 1.6, .06, '#6a5f54')
    # headlands, each paler than the last; firs along their backs
    def cape(cx, cz, rx, h, rz, col, trees, y=-3):
        s.add('ball', cx, y, cz, rx * 2, h * 2, rz * 2, col)
        for i in range(trees): a = s.u(0, 6.28); f = s.u(0, .8); x, z = cx + math.cos(a) * rx * f, cz + math.sin(a) * rz * f; Y = y + h * math.sqrt(max(0, 1 - f * f)); k = s.u(2.2, 4.2); s.add('cone', x, Y + k * .4, z, k * .5, k, k * .5, r.choice(wood) if h > 0 else col)
    cape(-34, -37, 19, 8.6, 9, '#56644f', 70); cape(-31, 47, 17, 7, 9, '#56644f', 60); cape(-58, -52, 24, 9.5, 10, '#66725f', 60); cape(-54, 60, 24, 8, 9, '#66725f', 50); cape(-70, -36, 9, 6, 7, '#78836f', 16); cape(-66, 44, 9, 5, 7, '#78836f', 14)
    for x, z, h in ((-50, -26, 4), (-53, -23, 2.6), (-46, 31, 2.2), (-48, -5, 1.6)): s.add('cone', x, 1.0 + h * .4, z, h * .8, h * 1.3, h * .8, '#5a5a58')
    s.save('land_glass_house'); open_sky('glass_house')


def larkspur():
    """Larkspur Drive has its streets, the feeder road and the freeway in the set already; what is missing is where the flat city ends. "It was
    the only tree on the street": so no tree comes near, only the far line of the ones the developer did not reach, and what stands along a feeder"""
    s = Kit(seed=31); s.g = lambda x, z: -.5; far = dict(col=('#667058', '#5f6a54', '#6e7760'), step=11)
    s.treeline((-250, 262), (-250, -262), 11, deep=10, **far); s.treeline((-262, -250), (300, -250), 12, deep=10, **far); s.treeline((300, 262), (-262, 262), 12, deep=10, **far); s.treeline((196, -262), (196, 262), 13, deep=10, **far)
    for x, z, y, w, h in ((146, -150, -90, 40, 6), (148, -84, -90, 30, 8), (150, -20, -90, 46, 6.5), (147, 48, -90, 30, 9), (150, 118, -90, 44, 6.5), (149, 180, -90, 34, 7.5)): s.store(x, z, y, w=w, d=18, h=h, n=3, glass=False, units=3)
    s.water_tower(-176, -196, 34); s.water_tower(172, 150, 32); s.poles((-236, 170), (92, 170), 40, 11); s.poles((-236, -176), (92, -176), 40, 11)
    s.save('land_larkspur')


ALL = [meadowlark, new_auburn, pit_stop, gallatin, whataburger, avenida, glass_house, larkspur]
if __name__ == '__main__':
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f()
