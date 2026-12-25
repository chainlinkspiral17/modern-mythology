#!/usr/bin/env python3
"""land.py — the country round a place, so an exterior is painted at the scale it has.
DRAFT 1 (2026-12-24). Andy: "the backgrounds don't have enough reference, it's all just the building and immediate
environs, needs to be proper scale of the whole exterior. and landscape", and "you can probably fudge the exteriors
with facade/theme park scale of illusion, but it has to be just right."

The theme park way: what we can walk up to stands at its true size; what is beyond the fence is a front, set in
layers (neighbours, a treeline, the skyline, the last treeline), each smaller and nearer than the real thing would
be, so that they still slide past one another when the camera moves. Set in the plan as "add", with "reach": how far
the distances go. What each place has round it comes from the text or from the game's own set of it.

  python3 godot/tools/splat/land.py        # writes stages/land_*.json, read by PlaceCapture.gd --add
"""
import json, math, os, random
from stages import HERE, Stage


class Land(Stage):
    def __init__(self, ground=lambda x, z: 0., seed=1): super().__init__(); self.g = ground; self.r = random.Random(seed); self.marks = []
    def u(self, a, b): return self.r.uniform(a, b)

    def mark(self, what, a, b):
        """a landmark: two corners of the box it stands in. Each angle is told which of them it sees and where, and which not: Andy's warehouse came back with
        its refinery and water tower on every horizon, also where the set has only trees"""
        self.marks.append({'what': what, 'box': [round(min(p, q), 1) for p, q in zip(a, b)] + [round(max(p, q), 1) for p, q in zip(a, b)]})

    def save(self, name):
        super().save(name); f = os.path.join(HERE, 'stages', name + '.marks.json')
        if self.marks: json.dump(self.marks, open(f, 'w'), indent=1)
        elif os.path.exists(f): os.remove(f)

    def treeline(self, p, q, h, deep=8, step=None, col=('#44503a', '#3d4a38', '#4d5840')):
        """a wood seen from outside: crowns shoulder to shoulder, ragged on top, dark at the foot"""
        L = math.hypot(q[0] - p[0], q[1] - p[1]); step = step or h * .42; n = int(L / step); nx, nz = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
        for row in range(2):
            for i in range(n):
                t = (i + self.u(.1, .9)) / n; d = row * deep * .5 + self.u(0, deep * .4); x, z = p[0] + (q[0] - p[0]) * t + nx * d, p[1] + (q[1] - p[1]) * t + nz * d
                k = h * self.u(.72, 1.12) * (1 + .12 * row); y = self.g(x, z); w = k * self.u(.5, .75); self.add('ball', x, y + k * .34, z, w * 1.15, k * .74, w * 1.15, self.r.choice(col)); self.add('ball', x + self.u(-.2, .2) * w, y + k * .74, z, w * .78, k * .5, w * .78, self.r.choice(col))

    def cypress(self, x, z, h):
        y = self.g(x, z); self.add('cone', x, y + h * .09, z, h * .13, h * .22, h * .13, '#5c5248'); self.cyl(x, y + h * .42, z, h * .035, h * .84, h * .035, '#6a5f54')
        for i in range(4): a = i * 2.2 + self.u(0, 1); self.add('ball', x + math.cos(a) * h * .10, y + h * (.66 + .1 * i), z + math.sin(a) * h * .10, h * (.40 - .06 * i), h * .10, h * (.40 - .06 * i), '#54603f'); self.box(x + math.cos(a) * h * .12, y + h * (.60 + .1 * i), z + math.sin(a) * h * .12, .10, h * .09, .10, '#7a7c6a')

    def oak(self, x, z, h): self.tree(x, z, h, h * .36, y=self.g(x, z), seed=int(x * 7 + z), col='#4a573a')

    def shed(self, x, z, w, h, d, col, roof='#6a625c', doors=2, yaw=0):
        """a corrugated works building: long low gable, loading doors, a vent or two"""
        y = self.g(x, z); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); at = lambda a, b: (x + a * c + b * s, z - a * s + b * c); self.box(x, y + h / 2, z, w, h, d, col, yaw=yaw)
        long_x = w >= d; span = d if long_x else w; pitch = math.degrees(math.atan2(span * .16, span / 2)); L = (span / 2) / math.cos(math.radians(pitch)) + .3
        for k in (-1, 1):
            q = at(0, k * span / 4) if long_x else at(k * span / 4, 0)
            self.box(q[0], y + h + span * .08, q[1], w + .6 if long_x else L, .16, L if long_x else d + .6, roof, yaw=yaw, pitch=k * pitch if long_x else 0, roll=0 if long_x else -k * pitch)
        run = w if long_x else d
        for i in range(doors):
            a = run * ((i + .5) / doors - .5)
            for k in (-1, 1): q = at(a, k * (d / 2 + .04)) if long_x else at(k * (w / 2 + .04), a); self.box(q[0], y + h * .32, q[1], min(4, run / doors * .5), h * .62, .1, '#4d4a48', yaw=yaw + (0 if long_x else 90))
        for i in range(max(1, int(run / 14))): a = run * ((i + .5) / max(1, int(run / 14)) - .5); q = at(a, 0) if long_x else at(0, a); self.cyl(q[0], y + h + span * .16 + .5, q[1], .9, 1.3, .9, '#8a857c')

    def poles(self, p, q, step=26, h=10.5):
        """wooden power poles and their wires"""
        L = math.hypot(q[0] - p[0], q[1] - p[1]); n = int(L / step); along_x = abs(q[0] - p[0]) > abs(q[1] - p[1]); last = None
        for i in range(n + 1):
            x, z = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n; y = self.g(x, z); self.cyl(x, y + h / 2, z, .3, h, .3, '#5b4a3c'); self.box(x, y + h - .9, z, .12 if along_x else 2.4, .14, 2.4 if along_x else .12, '#5b4a3c'); tip = [(x + (0 if along_x else k), y + h - .75, z + (k if along_x else 0)) for k in (-1.05, 0, 1.05)]
            if last:
                for a, b in zip(last, tip): m = tuple((s + t) / 2 - (.7 if j == 1 else 0) for j, (s, t) in enumerate(zip(a, b))); self.bar(a, m, .05, '#2c2a2c'); self.bar(m, b, .05, '#2c2a2c')
            last = tip

    def refinery(self, x, z, w, h, face='x', n=9):
        """a petrochemical front: columns, stacks, drums on legs, pipe racks, one flare. w along the face, h the tallest"""
        place = (lambda a, b: (x + b, z + a)) if face == 'x' else (lambda a, b: (x + a, z + b)); steel = ['#8d8780', '#9a938a', '#7d7872', '#a39a8c']
        p, q = place(-w / 2 - 3, -w * .03 - 2), place(w / 2 + 3, w * .14 + h * .1 + 2); y = self.g(x, z); self.mark('refinery (its stacks, columns, flare and smoke)', (p[0], y + h * .3, p[1]), (q[0], y + h * 1.35, q[1]))
        for i in range(n):
            a = w * ((i + .5) / n - .5) + self.u(-1, 1); b = self.u(0, w * .14); q = place(a, b); y = self.g(*q); k = h * [.55, .85, .4, 1, .62, .48, .92, .5, .7, .38][i % 10] * self.u(.9, 1.08); t = [.055, .035, .11, .03, .06, .13, .035, .08, .05, .12][i % 10] * h
            self.cyl(q[0], y + k / 2, q[1], t, k, t, self.r.choice(steel))
            if t > .05 * h:
                for m in range(2, int(k / (h * .12))): self.cyl(q[0], y + m * h * .12, q[1], t * 1.35, h * .008, t * 1.35, '#6d6862')
            else: self.cyl(q[0], y + k * .93, q[1], t * 1.1, k * .07, t * 1.1, '#a04a3a')
        for lev, k in ((.16, 0), (.25, 1)):
            q = place(0, -w * .03 * k - 1); y = self.g(*q); s = (h * .02, h * .012, w) if face == 'x' else (w, h * .012, h * .02)
            for j in range(3): self.box(q[0], y + h * (lev + .02 * j), q[1], *s, steel[j])
        for i in range(int(w / 7)): q = place(w * ((i + .5) / int(w / 7) - .5), -1); self.box(q[0], self.g(*q) + h * .14, q[1], .35, h * .28, .35, '#6d6862')
        q = place(w * .46, w * .1); y = self.g(*q); self.cyl(q[0], y + h * .56, q[1], h * .016, h * 1.12, h * .016, '#77716b'); self.add('cone', q[0], y + h * 1.17, q[1], h * .05, h * .11, h * .05, '#ff9a3c')

    def tank(self, x, z, d, h, col='#b9b1a2'):
        y = self.g(x, z); self.cyl(x, y + h / 2, z, d, h, d, col); self.add('cone', x, y + h + d * .04, z, d, d * .08, d, '#a39b8d'); self.cyl(x, y + h * .97, z, d * 1.015, .25, d * 1.015, '#8a8276')
        for i in range(10): a = i * .13; self.box(x + math.cos(a) * d * .515, y + h * (i + .5) / 10, z + math.sin(a) * d * .515, .8, .12, .8, '#7a7268')

    def water_tower(self, x, z, h, col='#b7b0a0'):
        y = self.g(x, z); self.mark('water tower', (x - h * .24, y + h * .5, z - h * .24), (x + h * .24, y + h * 1.05, z + h * .24))
        for i in range(4): a = math.pi / 4 + i * math.pi / 2; self.bar((x + math.cos(a) * h * .20, y, z + math.sin(a) * h * .20), (x + math.cos(a) * h * .13, y + h * .72, z + math.sin(a) * h * .13), h * .018, '#7d766c')
        self.cyl(x, y + h * .82, z, h * .34, h * .22, h * .34, col); self.add('cone', x, y + h * .97, z, h * .37, h * .09, h * .37, col); self.cyl(x, y + h * .36, z, h * .03, h * .72, h * .03, '#7d766c'); self.cyl(x, y + h * .71, z, h * .40, h * .012, h * .40, '#6d665c')

    def houses(self, p, q, n, h=4.2, k=1.):
        """a row of small wooden houses, gables to the street"""
        for i in range(n):
            t = (i + .5) / n; x, z = p[0] + (q[0] - p[0]) * t + self.u(-1, 1), p[1] + (q[1] - p[1]) * t + self.u(-1.5, 1.5); y = self.g(x, z); w, d = 6 * k, 9 * k; col = self.r.choice(['#b9ad98', '#a7a894', '#b59a86', '#9aa3a2']); H = h * k; self.box(x, y + H * .4, z, w, H * .8, d, col)
            for s in (-1, 1): self.box(x + s * w * .26, y + H * .97, z, w * .60, .14, d + .8, '#6a5b52', roll=-s * 30)
            for s in (-1, 1): self.box(x + s * w * .22, y + H * .45, z + d / 2 + .04, w * .16, H * .3, .06, '#e0b060' if self.r.random() < .5 else '#4a4a4c')

    def boxcar(self, x, z, col, tank=False):
        y = self.g(x, z)
        for s in (-1, 1): self.box(x + s * 4.4, y + .55, z, 2.4, .6, 2.2, '#3a3634')
        if tank: self.cyl(x, y + 2.35, z, 2.9, 12, 2.9, col, roll=90); self.cyl(x, y + 4.0, z, 1.2, .7, 1.2, col)
        else: self.box(x, y + 2.7, z, 13, 3.2, 2.9, col); self.box(x, y + 2.6, z + 1.5, 2.6, 2.8, .1, '#5a4038')

    def downtown(self, p, q, n, lo, hi, lit=.4, face='x', cols=('#6d6660', '#7a6c62', '#5f6268', '#86786a')):
        """the fronts of a small city, with their lit windows"""
        for i in range(n):
            t = (i + .5) / n; x, z = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t; y = self.g(x, z); L = math.hypot(q[0] - p[0], q[1] - p[1]) / n; h = lo + (hi - lo) * self.r.random() ** 1.8; w = L * self.u(.7, 1.02); d = 9; s = (d, h, w) if abs(face) == 1 else (w, h, d); self.box(x, y + h / 2, z, *s, self.r.choice(cols))
            if self.r.random() < .4: self.box(x, y + h + .8, z, s[0] * .4, 1.6, s[2] * .4, '#5a5550')
            for a in range(max(1, int(w / 2.6))):
                for b in range(max(1, int(h / 3.2))):
                    if self.r.random() > lit: continue
                    o = w * ((a + .5) / max(1, int(w / 2.6)) - .5); e = (d / 2 + .05) * (face if abs(face) == 1 else face / 2); q2 = (x + e, z + o) if abs(face) == 1 else (x + o, z + e); self.box(q2[0], y + 1.9 + b * 3.2, q2[1], *((.08, 1.5, 1.1) if abs(face) == 1 else (1.1, 1.5, .08)), '#e8b45a')


def warehouse():
    """Frasier's: "the industrial edge of Graustark, where the Texas side bled into Louisiana's swampy embrace,
    sighing petrochemical breath into the humid twilight" """
    def ground(x, z):
        for (a, ha), (b, hb) in zip(((60, 1.2), (120, 5.2), (150, 8.4), (200, 4.8), (258, 1.4)), ((120, 5.2), (150, 8.4), (200, 4.8), (258, 1.4), (900, 1.4))):
            if a <= x <= b and z > -418: return ha + (hb - ha) * (x - a) / (b - a)
        return 1.2
    s = Land(ground, 7); b = s.box      # two rust streaks of the old set hang beside the wall: the plan drops them
    # the yard goes on to the road: old concrete, a curb, the front fence and its open gate
    b(296, 1.36, -334, 68, .1, 9, '#7c7268'); b(330, 1.38, -352, 8, .1, 44, '#6f685a')
    for i in range(24):
        x = 263 + i * 3
        if 274 < x < 284: continue
        s.cyl(x, 2.45, -331.5, .07, 2.1, .07, '#8a8a86')
        if not 271 < x < 284 and i < 23: b(x + 1.5, 3.45, -331.5, 3, .05, .05, '#8a8a86'); b(x + 1.5, 1.75, -331.5, 3, .05, .05, '#8a8a86')
        if s.r.random() < .55: s.add('ball', x + s.u(-1, 1), s.u(1.7, 3.2), -331.5, s.u(1.2, 2.4), s.u(.8, 1.5), .7, '#4c6a34')
    for x0, a in ((274, 62), (284, 118)): s.bar((x0, 2.0, -331.5), (x0 + 4.4 * math.cos(math.radians(a)), 2.0, -331.5 - 4.4 * math.sin(math.radians(a))), .06, '#8a8a86'); s.bar((x0, 3.3, -331.5), (x0 + 4.4 * math.cos(math.radians(a)), 3.3, -331.5 - 4.4 * math.sin(math.radians(a))), .06, '#8a8a86')
    # the road, the poles along it, the rail spur
    b(340, 1.40, -324, 560, .1, 8, '#55524f'); [b(80 + i * 9, 1.46, -324, 4, .03, .14, '#c8a040') for i in range(60) if 80 + i * 9 > 256]; b(278.5, 1.42, -330, 9, .1, 5, '#6b665f'); s.poles((248, -329.2), (612, -329.2), 26)
    b(400, 1.45, -311, 420, .25, 5, '#6d6459'); [b(400, 1.66, -311 + k, 420, .14, .09, '#7a5a48') for k in (-.72, .72)]; [b(200 + i * 1.7, 1.58, -311, .3, .1, 2.6, '#4f443a') for i in range(130)]
    for x, col, t in ((318, '#7c4a38', 0), (332, '#7c4a38', 0), (346, '#8a8478', 1), (360, '#8a8478', 1), (374, '#5c6a5a', 0)): s.boxcar(x, -311, col, t)
    # across the road: works sheds, a scrap heap, the town behind them
    s.shed(262, -288, 40, 7, 18, '#8f8272'); s.shed(312, -286, 34, 8.5, 20, '#7f6a5a', doors=3); s.shed(356, -290, 30, 6.5, 16, '#93897c'); s.shed(402, -284, 44, 9, 22, '#7a7368', doors=3)
    for i in range(46): a = s.u(0, 6.3); d = s.u(0, 6.5); b(286 + math.cos(a) * d, 1.4 + (7 - d) * .38 * s.u(.3, 1), -297 + math.sin(a) * d * .5, s.u(.6, 2.2), s.u(.3, 1.1), s.u(.5, 1.8), s.r.choice(['#7a4a34', '#8a6a4a', '#5f6468', '#93522f']), yaw=s.u(0, 90), pitch=s.u(-30, 30))
    s.water_tower(236, -262, 27); s.houses((205, -276), (244, -270), 6, k=.9); s.houses((196, -254), (300, -250), 11, k=.8); s.treeline((150, -236), (470, -232), 9.5, deep=9)
    # west, past the kudzu fence: a field gone wild, a few houses up the rise
    for i in range(44): x, z = s.u(206, 258), s.u(-404, -334); k = s.u(.6, 1.7); s.add('ball', x, ground(x, z) + k * .3, z, k * 2.2, k, k * 2, s.r.choice(['#4c6a34', '#5a6a3c', '#6f7046']))
    for x, z, h in ((250, -352, 7), (244, -371, 9), (252, -390, 8), (232, -345, 8), (226, -384, 10)): s.oak(x, z, h)
    s.houses((214, -398), (212, -340), 5, k=.85); s.treeline((188, -330), (190, -420), 11, deep=10); s.treeline((158, -300), (158, -440), 9, deep=8)
    # east: a neighbour's long shed, the tank farm, and behind it the refinery, breathing
    [s.cyl(334, 2.45, -402 + i * 3.4, .07, 2.1, .07, '#8a8a86') for i in range(20)]; b(334, 3.45, -369.7, .05, .05, 65, '#8a8a86')
    s.shed(352, -376, 20, 7.5, 46, '#8a7a68', doors=4); s.oak(341, -349, 7)
    for x, z, d, h in ((384, -350, 17, 10), (384, -372, 14, 8.5), (386, -396, 16, 9), (408, -346, 15, 11), (412, -406, 18, 10), (426, -362, 14, 9)): s.tank(x, z, d, h)
    s.refinery(446, -372, 104, 40, 'x', 16); s.refinery(476, -350, 130, 33, 'x', 14); s.treeline((520, -470), (520, -250), 13, deep=10)
    # north: the ditch, then the swamp
    b(330, 1.0, -585, 760, .3, 350, '#4e5a56'); b(300, 1.28, -409, 220, .3, 8, '#5c5e42'); [s.add('ball', s.u(200, 420), 1.4, s.u(-412, -407), s.u(1.4, 3), s.u(1, 2.2), s.u(1, 2), s.r.choice(['#5a6a3c', '#6f7046', '#4c6a34'])) for i in range(60)]
    for i in range(46): s.cypress(s.u(196, 440), -s.u(420, 470), s.u(9, 16))
    s.treeline((120, -482), (560, -482), 13, deep=12); s.treeline((90, -530), (600, -530), 17, deep=12, col=('#566052', '#5c6658')); s.save('land_warehouse')


def paddlewheel(s, x, y, z, long=8.4, r=2.1, n=12):
    """a stern-wheeler's wheel, open all through: rings of red spokes round one axle, and long boards across them. The old set had its housing, a flat red
    slab, standing in the middle of the wheel (Andy, 2026-12-24: "paddlewheel issue"), so that every painting had to make something of a wall with spokes."""
    red, dark, brass = '#8a2c22', '#6e241d', '#b08a44'; at = lambda a, k: (y + math.sin(a) * k, z + math.cos(a) * k)
    s.cyl(x, y, z, .36, long + 1.0, .36, brass, roll=90)
    for i in range(4):
        h = x + long * (i / 3 - .5) * .92; s.cyl(h, y, z, .95, .26, .95, brass, roll=90)
        for j in range(n):
            a = 2 * math.pi * j / n; p, q = at(a, .3), at(a, r + .22); s.bar((h, *p), (h, *q), .11, red)
            for k in (r * .62, r - .02): p, q = at(a, k), at(a + 2 * math.pi / n, k); s.bar((h, *p), (h, *q), .09, red)
    for j in range(n): a = 2 * math.pi * j / n; p = at(a, r); s.box(x, *p, long, .62, .07, dark if j % 2 else red, pitch=90 - math.degrees(a))


def riverboat():
    """D'Ambrosio's: the Texas side with the town behind the lot, the river, Louisiana flat and wooded on the other"""
    s = Land(lambda x, z: -.1, 5)
    s.treeline((168, -190), (168, 190), 14, deep=10); s.treeline((196, -230), (196, 230), 20, deep=12, col=('#4a5450', '#505a55')); s.refinery(182, -78, 70, 36, 'x', 11); s.refinery(186, 96, 50, 28, 'x', 8); s.water_tower(176, 36, 30)
    s.downtown((-150, -96), (-150, 96), 17, 8, 30, .3, 1); s.downtown((-176, -130), (-176, 130), 14, 14, 44, .22, 1, cols=('#565a62', '#5f6068', '#4f545c')); s.treeline((-200, 180), (-60, 186), 12, deep=9); s.treeline((-60, -184), (-200, -180), 12, deep=9)
    s.treeline((180, 172), (-60, 176), 13, deep=10); s.treeline((-70, -178), (190, -178), 13, deep=10); s.downtown((-46, -168), (40, -168), 9, 6, 18, .35, 2); paddlewheel(s, 0, -.1, 15.35); s.save('land_riverboat')


if __name__ == '__main__': warehouse(); riverboat()
