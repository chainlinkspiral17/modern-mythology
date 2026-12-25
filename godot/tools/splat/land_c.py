#!/usr/bin/env python3
"""land_c.py — the country round the exteriors of volumes 2, 3 and 4 (draft 1, 2026-12-25). See land.py and land_b.py for the kit.
Andy: "proper scale of the whole exterior. and landscape" · "facade/theme park scale of illusion, but it has to be just right" ·
"as close to 360 degree coverage for the immediate exterior location". Plain country that fits each text; nothing named, nobody, no lettering.

  python3 godot/tools/splat/land_c.py [name ...]        # writes stages/land_*.json
"""
import math, sys
from land_b import Kit, FAR

FIR = ('#33463a', '#3a4c40', '#41523f'); PALE = ('#5d6f68', '#66776f', '#708078')


class C(Kit):
    def firs(self, x0, x1, z0, z1, h, n, y=None, keep=lambda x, z: True, col=FIR):
        """a wood of firs one can look into: trunk and three skirts each"""
        for i in range(n):
            x, z = self.u(x0, x1), self.u(z0, z1)
            if not keep(x, z): continue
            k = h * self.u(.62, 1.12); Y = self.g(x, z) if y is None else y; c = self.r.choice(col); self.cyl(x, Y + k * .12, z, k * .03, k * .26, k * .03, '#4a3b30')
            for t, w, e in ((.34, .40, .42), (.58, .30, .36), (.82, .19, .34)): self.add('cone', x, Y + k * t, z, k * w, k * e, k * w, c)

    def ridge(self, p, q, h, n, col, y=0., wide=1.9):
        """a line of worn hills, each a long low swell sunk in the ground"""
        L = math.hypot(q[0] - p[0], q[1] - p[1]) / n
        for i in range(n):
            t = (i + .5 + self.u(-.2, .2)) / n; k = h * self.u(.65, 1.15); w = L * wide * self.u(.9, 1.25)
            self.add('ball', p[0] + (q[0] - p[0]) * t, y - k * .15, p[1] + (q[1] - p[1]) * t, w, k * 2.3, w * .8, self.r.choice(col))

    def ground(self, x0, x1, z0, z1, top, col): self.box((x0 + x1) / 2, top - .5, (z0 + z1) / 2, x1 - x0, 1, z1 - z0, col)

    def block(self, x, z, w, d, h, y, col, lit=.25, band=3.4):
        """a plain city block seen from above or afar: roof, parapet, a box on top, bands of window"""
        self.box(x, y + h / 2, z, w, h, d, col); self.box(x, y + h + .25, z, w + .3, .5, d + .3, '#8b867f'); self.box(x + self.u(-.2, .2) * w, y + h + 1.2, z + self.u(-.2, .2) * d, w * .22, 2, d * .22, '#7b7772')
        for k in range(1, max(2, int(h / band))): self.box(x, y + k * band, z, w + .12, 1.2, d + .12, '#e2bd78' if self.r.random() < lit else '#565d66')


def ark_hillside():
    """ "sea stacks in the low gold sun", firs, the road below: the hill goes on up behind the ark, the wood across the road, the coast range inland"""
    s = C(seed=41); s.g = lambda x, z: 14.4 if z < -62 else 6. if x > 46 and z < 8 else -.1; b = s.box
    s.ground(200, 420, -300, 300, -.4, '#6c7458'); s.ground(-52, 420, 200, 330, -.4, '#6c7458'); s.road((-52, 10.5), (420, 10.5), 5.4, -.02, '#c8b060')
    s.firs(-34, 190, -150, -66, 24, 96); s.firs(52, 190, -56, 2, 21, 52, keep=lambda x, z: x > 58 or z > -50); s.firs(-46, 190, 22, 70, 21, 105, keep=lambda x, z: not (-2 < x < 34 and z < 46)); s.firs(-46, 190, 70, 190, 24, 60)
    for i in range(60): x, z = s.u(-48, 90), s.u(14.5, 24); s.bush(x, z, s.u(.4, 1.1), '#5f6f48')
    s.ridge((230, -260), (240, 210), 58, 7, ('#5a6b58', '#63735f'), -4); s.ridge((-30, 240), (240, 250), 50, 5, ('#5a6b58', '#63735f'), -4); s.ridge((-10, -290), (230, -300), 46, 5, PALE, 8)
    s.strip((-51, 13.8), (60, 13.8), .1, .5, '#8a8a84', .3); [b(-50 + i * 3.6, .35, 13.8, .16, .7, .16, '#77756e') for i in range(31)]
    s.save('land_ark_hillside')


def dry_gulch():
    """ "the wet woods of the Oregon coast ... Firs, low cloud, a grey sea far off": the wood closes in behind both rows, the lane goes out past the gate"""
    s = C(seed=42); s.g = lambda x, z: -.06; far = '#66705c'
    s.ground(-330, -90, -230, 330, -.3, far); s.ground(90, 330, -88, 330, -.3, far); s.ground(-90, 90, 60, 330, -.3, far)
    s.firs(-88, -17, -66, 58, 17, 120, keep=lambda x, z: x < -20 or z > 20); s.firs(18, 88, -58, 58, 17, 104, keep=lambda x, z: x > 21 or z > 22); s.firs(-190, -90, -110, 180, 22, 62); s.firs(90, 210, -80, 180, 22, 62); s.firs(-88, 88, 74, 190, 21, 95, keep=lambda x, z: abs(x + .16 * (z - 60)) > 7)
    s.road((0, 17), (-1, 62), 4.6, -.03, col='#7a6a58'); s.road((-1, 62), (-22, 190), 4.4, -.2, col='#7a6a58')
    for i in range(80): x, z = s.u(-1, 1), s.u(18, 70); x = math.copysign(s.u(4, 15), x); s.bush(x, z, s.u(.35, 1.0), '#55664a')
    s.ridge((-250, -120), (-240, 260), 62, 6, ('#5b6d63', '#65766c'), -5); s.ridge((-200, 262), (240, 270), 56, 6, ('#5b6d63', '#65766c'), -5); s.ridge((262, 250), (270, 20), 40, 4, ('#65766c', '#6f8076'), -5)
    s.save('land_dry_gulch')


def house_of_glass():
    """ "to the west roofs, firs, a headland and the ocean with rock stacks": a street before the forecourt, the small town's houses over it, firs and the hills inland"""
    s = C(seed=43); s.g = lambda x, z: -.4; b = s.box
    s.ground(-120, 330, 120, 330, -.45, '#7d8468'); s.road((-120, 24.5), (330, 24.5), 7.4, -.36, '#d8d0b0'); b(100, -.32, 19.9, 440, .14, 1.8, '#bab5a8'); b(100, -.32, 29.4, 440, .14, 1.8, '#bab5a8'); s.road((60, 120), (60, 28), 6, -.37)
    for x, k in ((-30, 0), (-12, 1), (5, 0), (22, 1), (40, 0), (80, 0), (98, 1), (118, 0), (140, 1)): s.ranch(x, 41 + s.u(-1, 1), 180, w=11, d=8, tall=bool(k), side=s.r.choice((-1, 1)), drive=7, lit=.1)
    for x in (32, 50, 68, 88, 106, 126): s.ranch(x, 6 + s.u(-1, 1), 0, w=11, d=8, tall=s.r.random() < .5, side=s.r.choice((-1, 1)), drive=8, lit=.1)
    for x in (30, 48, 74, 96, 120, 146): s.ranch(x, -24 + s.u(-2, 2), 180, w=11, d=8, tall=s.r.random() < .5, lit=.1)
    for x in (-34, -16, 2, 20, 38, 78, 96, 114): s.ranch(x, 66 + s.u(-2, 2), 0, w=11, d=8, lit=.1)
    for x, z, y in ((-9, 21.9, 90), (12, 21.9, 90), (31, 27.1, -90), (46, 21.9, 90), (-24, 27.1, -90)): s.car(x, z, y, y=-.3)
    for i in range(34): x, z = s.u(-60, 160), s.r.choice((33, 53, 74, 14)) + s.u(-1.5, 1.5); (s.oak(x, z, s.u(5, 8)) if (x < -24 or x > 26 or z > 30) and i % 2 else s.bush(x, z, 1.0, '#5f7a48') if z > 30 or x > 26 else None)
    s.firs(-110, 170, 84, 135, 19, 110); s.firs(150, 240, -56, 120, 19, 60); s.firs(24, 150, -56, -36, 17, 34); s.firs(-118, -60, 30, 90, 17, 30)
    s.poles((-60, 31.2), (230, 31.2), 30, 9.5); s.ridge((-120, 215), (250, 220), 66, 7, ('#5f7263', '#697b6b'), -6); s.ridge((280, 200), (290, -40), 60, 5, ('#697b6b', '#738475'), -6)
    s.save('land_house_of_glass')


def room_roof():
    """ "an old farmhouse at dusk ... a long field of dry grass runs down to an empty road": dark woods on the three sides that are not the hill of lights, a yard between"""
    s = C(seed=44); s.g = lambda x, z: -.1 if z > -4 else -.1 + (z + 4) * .118; dark = ('#2c3a30', '#334236', '#3a493a')
    s.ground(-330, 330, 118, 330, -.3, '#4a4c3a'); s.ground(200, 330, -60, 120, -.3, '#4a4c3a'); s.ground(-330, -200, -4, 120, -.3, '#4a4c3a')
    s.treeline((62, 100), (62, -62), 15, deep=16, col=dark); s.treeline((-64, -58), (-64, 100), 15, deep=16, col=dark); s.treeline((-70, 78), (70, 78), 15, deep=14, col=dark)
    s.firs(84, 190, -60, 116, 21, 66, col=dark); s.firs(-190, -84, -60, 116, 21, 66, col=dark); s.firs(-90, 90, 96, 190, 21, 54, col=dark)
    s.strip((12, 14), (30, 80), 3, .04, '#6a5a48', -.08); s.strip((30, 12), (60, 4), 2.6, .04, '#6a5a48', -.08)
    for i in range(26): x, z = s.u(-50, 50), s.u(20, 72); (s.oak(x, z, s.u(6, 10)) if i % 4 == 0 else s.bush(x, z, s.u(.5, 1.3), '#4d5238'))
    s.fence((-40, 24), (-9, 24), 1.3, '#6f6658', 3); s.fence((16, 24), (52, 24), 1.3, '#6f6658', 3)
    s.ridge((-260, 250), (260, 260), 60, 6, ('#3a4a46', '#43534e'), -6); s.ridge((262, 240), (270, -10), 60, 4, ('#3a4a46', '#43534e'), -6); s.ridge((-270, 10), (-262, 240), 60, 4, ('#3a4a46', '#43534e'), -6)
    s.save('land_room_roof')


def halloween_brick_wall():
    """ "a well-lit highway ... big rich houses with lit windows and black trees behind it, going on and on": the wall and the road go on both ways, dark lots over the road, the city's lights beyond"""
    s = C(seed=45); s.g = lambda x, z: .05; dark = ('#23281f', '#292e24', '#2f3529'); b = s.box; brick = '#8c4a3c'
    s.ground(-330, 330, 70, 330, -.12, '#33352b'); s.ground(90, 330, -330, 70, -.12, '#33352b'); s.ground(-330, -90, -330, 70, -.12, '#33352b'); s.ground(-90, 90, -330, -150, -.12, '#33352b')
    s.road((-10, 70), (-10, 330), 14, -.04, '#c8a850'); b(.5, .06, 200, 3, .2, 260, '#8f8a80')
    b(4.2, 1.35, 145, .5, 2.7, 150, brick); b(4.2, 2.78, 145, .8, .16, 150, '#c8bca8'); [b(4.2, 1.5, 72 + 7.5 * i, .9, 3, .9, brick) for i in range(20)]
    for z in (52, 74, 98, 122, 148): s.ranch(21 + s.u(-2, 3), z, -90, w=17, d=11, tall=True, lit=.75, col=s.r.choice(['#8f8272', '#a09484', '#7f776c']))
    for z in (-86, -60, -34, -8, 18, 44, 70): s.ranch(48 + s.u(-2, 3), z, 90, w=16, d=11, tall=True, lit=.6, back=True, col=s.r.choice(['#8f8272', '#a09484', '#7f776c']))
    s.treeline((34, 160), (34, -150), 10, deep=6, col=dark); s.treeline((68, -150), (68, 160), 14, deep=10, col=dark, step=9); s.treeline((90, -170), (90, 200), 17, deep=10, col=dark, step=11)
    # over the road: a low wall of shrubs, a parking lot, plain shops shut for the night
    for z, w, h in ((-118, 30, 5), (-78, 36, 6.5), (-34, 28, 5), (8, 40, 6), (56, 30, 5)): s.store(-46, z, 90, w=w, d=14, h=h, n=3, col='#6d665c')
    b(-29, .04, -30, 15, .06, 220, '#44444a'); [s.car(-27 - s.u(0, 6), z, 90) for z in (-96, -70, -58, -22, 14, 26, 62)]
    for i in range(8): z = -140 + i * 34; s.cyl(-22.5, 5, z, .2, 10, .2, '#5a5a58'); s.box(-21.4, 9.9, z, 2.2, .14, .3, '#5a5a58'); s.box(-20.6, 9.75, z, .8, .14, .36, '#ffc070')
    s.treeline((-60, -170), (-60, 120), 11, deep=8, col=dark, step=8); s.houses((-78, -150), (-78, 110), 16, k=1.1); s.treeline((-92, -190), (-92, 180), 14, deep=10, col=dark, step=11)
    s.downtown((-190, -170), (-190, 170), 22, 12, 46, .5, 1, ('#3a3d46', '#42444e', '#363944')); s.downtown((-60, 250), (90, 250), 14, 8, 26, .5, -2, ('#3a3d46', '#42444e'))
    s.downtown((150, 180), (150, -180), 18, 6, 20, .4, -1, ('#3a3d46', '#42444e'))
    s.save('land_halloween_brick_wall')


def helipad_roof():
    """ "all round a flat city of trees, roofs and glass towers going off to the horizon with its last lights on" """
    s = C(seed=46); G = -40.4; s.g = lambda x, z: G; s.ground(-420, 420, -420, 420, -41.1, '#5c6150'); tree = ('#4a5a44', '#53634b', '#44543f')
    cols = ['#a39a8d', '#8f8b84', '#b0a797', '#7f858a', '#988a7c']
    def city(x0, x1, z0, z1, n, lo, hi, keep=lambda x, z: True, k=1.):
        for i in range(n):
            x, z = s.u(x0, x1), s.u(z0, z1)
            if keep(x, z): s.block(x, z, s.u(12, 26) * k, s.u(12, 26) * k, s.u(lo, hi), G, s.r.choice(cols))
    def woods(x0, x1, z0, z1, n, h=9):
        for i in range(n): x, z = s.u(x0, x1), s.u(z0, z1); k = h * s.u(.7, 1.2); s.add('ball', x, G + k * .5, z, k * 1.5, k * 1.1, k * 1.5, s.r.choice(tree))
    city(-150, -34, -150, 150, 34, 5, 16, lambda x, z: x < -40); city(-20, 140, 70, 165, 24, 5, 14, lambda x, z: not (0 < x < 36 and z < 62)); city(-20, 140, -165, -74, 24, 5, 14)
    city(-330, -160, -260, 260, 40, 6, 22, k=1.5); city(-160, 330, 180, 330, 40, 6, 20, k=1.5); city(-160, 330, -330, -180, 40, 6, 20, k=1.5); city(190, 340, -170, 170, 26, 8, 26, k=1.5)
    woods(-150, -30, -160, 160, 70); woods(-20, 150, 66, 170, 60); woods(-20, 150, -170, -70, 60); woods(-330, -160, -260, 260, 70, 12); woods(-160, 330, 180, 330, 60, 12); woods(-160, 330, -330, -180, 60, 12)
    for x, z, w, h in ((-210, -230, 20, 62), (-188, -244, 16, 48), (-226, -206, 16, 74), (-240, -238, 22, 54), (-200, -210, 14, 40), (40, -290, 20, 58), (62, -300, 18, 44), (18, -304, 16, 70), (-120, 280, 20, 50), (-100, 292, 16, 64)): s.block(x, z, w, w * .8, h, G, s.r.choice(['#7c8794', '#8791a0', '#6f7a88']), .35)
    s.road((-26, -330), (-26, 330), 9, G); s.road((40, 330), (40, 66), 9, G); s.road((-330, 62), (330, 62), 10, G, '#c8b060'); s.road((-330, -66), (330, -66), 10, G, '#c8b060')
    s.save('land_helipad_roof')


def mojave_desert_1945():
    """ "Burnt red hills and pale blue mountains": they stand in the north of the set already; here they close the round, and the brush goes on to their feet"""
    s = C(seed=47); s.g = lambda x, z: -.05; red = ('#9a6450', '#8f5c4c', '#a46e58'); blue = ('#8b97a8', '#95a1b0', '#a0abb8')
    s.ground(-420, 420, -420, 420, -.42, '#c2a57e'); s.ridge((190, 80), (110, 210), 24, 4, red, -2); s.ridge((90, 220), (-110, 226), 22, 5, red, -2); s.ridge((-120, 214), (-196, 70), 25, 4, red, -2)
    s.ridge((330, -320), (340, 320), 74, 9, blue, -4); s.ridge((320, 345), (-320, 350), 70, 9, blue, -4); s.ridge((-345, 320), (-340, -320), 74, 9, blue, -4); s.ridge((-320, -345), (320, -350), 80, 9, blue, -4)
    for i in range(300):
        a = s.u(0, 6.283); d = 26 + 120 * s.r.random() ** .8; x, z = math.cos(a) * d, math.sin(a) * d
        for k in range(3): s.cyl(x + s.u(-.3, .3), .3, z + s.u(-.3, .3), .05, .8 * s.u(.7, 1.3), .05, s.r.choice(['#7a7a58', '#8a8560', '#6d7050']), yaw=s.u(0, 360), roll=s.u(-45, 45), pitch=s.u(-30, 30))
        s.box(x, .28, z, s.u(.6, 1.3), s.u(.35, .7), s.u(.6, 1.3), s.r.choice(['#8a8862', '#7d8058', '#96906a']), yaw=s.u(0, 90))
    for i in range(90): a = s.u(0, 6.283); d = s.u(20, 130); k = s.u(.3, 1.4); s.box(math.cos(a) * d, k * .2, math.sin(a) * d, k, k * .6, k * .8, s.r.choice(['#a88a6c', '#98705c']), yaw=s.u(0, 90), roll=s.u(-20, 20))
    s.save('land_mojave_desert_1945')


def oil_field():
    """ "others like it going off smaller and smaller to the horizon, none of them moving", on every side; mesquite, a line of poles, the field's own road"""
    s = C(seed=48); s.g = lambda x, z: -.1; rust = ('#6e4a38', '#7a5340', '#5f4236'); s.ground(-400, 400, -400, 400, -.45, '#6a5a48')
    def pump(x, z, k, yaw):
        at = s.at(x, z, yaw); y = s.g(x, z); c = s.r.choice(rust); q = at(0, 0); s.box(q[0], y + .25 * k, q[1], 1.6 * k, .5 * k, 7 * k, '#5a5048', yaw=yaw)
        for a, b in ((-.7, 1.2), (.7, 1.2), (-.7, -1.0), (.7, -1.0)): p, t = at(a * k, b * k), at(0, .1 * k); s.bar((p[0], y + .4 * k, p[1]), (t[0], y + 4.2 * k, t[1]), .2 * k, c)
        tip, tail = at(0, 3.6 * k), at(0, -3 * k); up = s.u(-.5, .9) * k; s.bar((tail[0], y + 4.4 * k - up, tail[1]), (tip[0], y + 4.4 * k + up, tip[1]), .42 * k, c)
        s.box(tip[0], y + 4.2 * k + up, tip[1], .5 * k, 1.9 * k, .9 * k, c, yaw=yaw); s.bar((tip[0], y + .2, tip[1]), (tip[0], y + 3.4 * k + up, tip[1]), .07 * k, '#3a3432'); s.cyl(*[at(0, -2.6 * k)[0], y + 1.6 * k, at(0, -2.6 * k)[1]], 2.1 * k, .5 * k, 2.1 * k, c, roll=90, yaw=yaw)
    for x, z, k, y in ((-44, 30, 1, 70), (30, 44, 1, 200), (-16, 70, 1, 120), (74, 62, 1, 250), (-88, 58, 1, 40), (62, 8, 1, 300), (-74, -6, 1, 80), (12, 112, 1, 160), (-60, 118, 1, 60), (120, 40, 1, 280), (-134, 14, 1, 90), (106, 118, 1, 210), (-128, 104, 1, 30), (52, 160, 1, 170), (-24, 172, 1, 110), (170, 100, 1, 240), (-176, 70, 1, 60), (96, -40, 1, 300), (-104, -60, 1, 50)): pump(x, z, k, y)
    for x, z in ((44, 66), (49.5, 66), (55, 66), (-104, 84), (-98, 84)): s.tank(x, z, 4.6, 5.4, '#8a6a54')
    s.strip((6, 14), (22, 170), 4, .05, '#7d6a54', -.12); s.strip((14, 60), (130, 84), 3.4, .05, '#7d6a54', -.12); s.strip((16, 90), (-140, 120), 3.4, .05, '#7d6a54', -.12); s.poles((28, 12), (46, 260), 34, 9.5)
    for i in range(120): a = s.u(0, 6.283); d = s.u(34, 170); x, z = math.cos(a) * d, math.sin(a) * d + 20; s.box(x, .3, z, s.u(.8, 2.2), s.u(.5, 1.3), s.u(.8, 2.2), s.r.choice(['#6d6040', '#5f5a3c', '#7a6a48']), yaw=s.u(0, 90))
    s.treeline((210, 190), (-210, 190), 5.5, deep=9, col=('#4d4a34', '#57523a'), step=6); s.treeline((210, -30), (210, 190), 5.5, deep=9, col=('#4d4a34', '#57523a'), step=6); s.treeline((-210, 190), (-210, -20), 5.5, deep=9, col=('#4d4a34', '#57523a'), step=6)
    s.ridge((-300, 300), (300, 306), 14, 9, ('#6e5a4a', '#78624f'), -2); s.ridge((310, 290), (315, -60), 14, 6, ('#6e5a4a', '#78624f'), -2); s.ridge((-315, -40), (-310, 290), 14, 6, ('#6e5a4a', '#78624f'), -2)
    s.save('land_oil_field')


def pod_street_dawn():
    """ "towers of a flat city far off at the end of the road ... no hills": the blocks behind the shops, the street going on south, two more rings of town"""
    s = C(seed=49); s.g = lambda x, z: -.05; b = s.box; s.ground(-400, 400, -400, 400, -.7, '#7a786e'); cols = ['#a89a88', '#b8a890', '#9a8c80', '#c4b8a0', '#a08a7a']
    s.road((0, 70), (0, 330), 14, -.05, '#d8c8a0'); [b(x, .02, 200, 4, .16, 260, '#a8a49a') for x in (-9, 9)]
    for z, w in ((92, 20), (116, 24), (142, 22), (168, 24)): [s.store(k * 19, z, -90 * k, w=w, d=14, h=s.u(5, 11), n=4, col=s.r.choice(cols), units=3) for k in (-1, 1)]
    for x in (36, 50, -36, -50):
        for z in range(-110, 60, 19): (s.ranch(x + s.u(-1, 1), z + s.u(-2, 2), 90 if x % 4 else -90, w=11, d=8, tall=s.r.random() < .4, lit=.1) if not (-34 - 8 < x < 0 and z > 50) else None)
    for i in range(64):
        x, z = s.r.choice((-1, 1)) * s.u(29, 58), s.u(-114, 58); s.oak(x, z, s.u(6, 9)) if i % 3 == 0 else s.bush(x, z, s.u(.8, 1.6), '#5a6a48')
    for x, z, w, d, h in ((60, 86, 24, 20, 12), (42, 118, 26, 24, 18), (-52, 100, 20, 26, 10), (-44, 140, 24, 22, 15), (62, 150, 22, 26, 9), (-70, 70, 18, 20, 14)): s.block(x, z, w, d, h, -.3, s.r.choice(cols), .1)
    far = ('#8f8e96', '#9a98a0', '#86868f'); s.downtown((-110, 210), (110, 210), 16, 16, 44, .08, -2, far); s.downtown((130, 190), (130, -150), 20, 14, 40, .08, -1, far); s.downtown((-130, -150), (-130, 190), 20, 14, 40, .08, 1, far)
    pale = ('#a9a8b0', '#b2b0b8'); s.downtown((-230, 300), (230, 300), 22, 26, 84, .04, -2, pale); s.downtown((250, 260), (250, -260), 24, 26, 80, .04, -1, pale); s.downtown((-250, -260), (-250, 260), 24, 26, 80, .04, 1, pale); s.downtown((230, -290), (-230, -290), 22, 30, 90, .04, 2, pale)
    s.save('land_pod_street_dawn')


def ruined_city():
    """ "buildings are only stubs of foundation ... small fires burn far apart ... the ruins of towers stand against a low lit sky", on to the end of sight"""
    s = C(seed=50); s.g = lambda x, z: -.1; b = s.box; s.ground(-400, 400, -400, 400, -.7, '#33302e'); ash = ['#4a4542', '#3e3a38', '#5a544f', '#6a635c']
    def stub(x, z, w, d, h):
        for k in (-1, 1):
            for i in range(4): b(x + k * w / 2, h * s.u(.3, 1) / 2, z + d * (i / 4 - .37), .5, h * s.u(.3, 1), d / 4, s.r.choice(ash)); b(x + w * (i / 4 - .37), h * s.u(.2, 1) / 2, z + k * d / 2, w / 4, h * s.u(.2, 1), .5, s.r.choice(ash))
        for i in range(10): b(x + s.u(-.5, .5) * w, s.u(.1, .5), z + s.u(-.5, .5) * d, s.u(.6, 2.6), s.u(.3, 1.2), s.u(.6, 2.6), s.r.choice(ash), yaw=s.u(0, 90), roll=s.u(-25, 25))
        for i in range(2): x1, z1 = x + s.u(-.4, .4) * w, z + s.u(-.4, .4) * d; s.bar((x1, 0, z1), (x1 + s.u(-2, 2), h * s.u(1, 1.6), z1 + s.u(-2, 2)), .22, '#2c2826')
    def tower(x, z, w, h, col):
        n = 4
        for i in range(n): k = h * s.u(.45, 1); b(x + w * (i / n - .37), k / 2, z, w / n * .98, k, w * .8, col); [b(x + w * (i / n - .37), j * 3.6, z + w * .41, w / n * .6, 1.6, .1, '#1c1a1a') for j in range(1, int(k / 3.6))]
    def fire(x, z, k=1.): [b(x + math.cos(a * 1.26) * k, .22, z + math.sin(a * 1.26) * k, .7, .4, .4, '#6a4a3c', yaw=a * 70) for a in range(5)]; s.add('cone', x, .55 * k, z, .8 * k, 1.1 * k, .8 * k, '#ff9a3c'); s.add('cone', x + .15, .4 * k, z + .1, .5 * k, .7 * k, .5 * k, '#ffd070')
    s.road((0, 70), (0, 300), 14, -.12, col='#3a3838')
    for x in (30, 48, 66, -30, -48, -66):
        for z in range(-116, 66, 22):
            if s.r.random() < .75: stub(x + s.u(-3, 3), z + s.u(-4, 4), s.u(9, 14), s.u(9, 15), s.u(1.4, 5))
    for z in (84, 108, 134, 160): [stub(k * 20, z, 14, 18, s.u(1.6, 6)) for k in (-1, 1)]
    for x, z in ((36, -20), (-41, 12), (52, 40), (-30, -76), (28, 88), (-12, 112), (74, -70), (-80, -40), (10, 150)): fire(x, z, 1.3)
    for i in range(62):
        a = i / 62 * 6.283 + s.u(-.04, .04); d = s.u(104, 150); x, z = math.cos(a) * d, math.sin(a) * d
        if abs(x) > 14: tower(x, z, s.u(9, 15), s.u(14, 40), s.r.choice(['#3c3836', '#45403d', '#36322f']))
    for i in range(70): a = i / 70 * 6.283; d = s.u(220, 300); tower(math.cos(a) * d, math.sin(a) * d, s.u(16, 26), s.u(30, 90), s.r.choice(['#5a4a44', '#64524a', '#50443f']))
    s.save('land_ruined_city')


def blue_sand_beach():
    """ "A steep black headland with firs closes the left side, a lava shelf the right ... driftwood and a grassy bluff behind": the coast goes on past both, the coast range behind"""
    s = C(seed=51); top = 9.4; s.g = lambda x, z: top; rock = ('#2f3236', '#383b3e', '#2a2d31')
    s.ground(-360, 360, 34, 380, top, '#59653f'); s.box(-210, 0, 20, 296, 18, 40, '#34373a'); s.box(211, 0, 26, 298, 18, 30, '#34373a')
    for x, z, w, h, d in ((-100, 2, 70, 66, 60), (-160, 14, 80, 54, 60), (-230, 4, 90, 60, 70), (-310, 10, 100, 46, 70), (86, 24, 50, 26, 40), (124, 10, 60, 34, 50), (184, 16, 80, 44, 60), (262, 6, 90, 52, 60), (330, 12, 90, 46, 60)): s.add('ball', x, 0, z, w, h, d, s.r.choice(rock))
    s.firs(-330, -84, 26, 70, 17, 70, y=top); s.firs(70, 330, 36, 80, 17, 74, y=top); s.firs(-120, 120, 56, 120, 18, 96, y=top - .3, keep=lambda x, z: abs(x - 6) > 10 or z > 84); s.firs(-300, 300, 120, 210, 24, 70, y=top)
    for i in range(70): s.bush(s.u(-60, 66), s.u(37, 56), s.u(.4, 1.1), '#6d7448')
    for x, z, w, h in ((112, -96, 16, 26), (134, -120, 24, 40), (150, -84, 10, 16), (206, -150, 30, 44), (-190, -120, 26, 38), (-250, -170, 34, 50)): s.add('ball', x, 0, z, w, h, w * .9, s.r.choice(rock)); s.add('ball', x + w * .2, h * .2, z, w * .6, h * .8, w * .6, s.r.choice(rock))
    s.strip((8, 37), (14, 84), 2, .06, '#8a7a5c', top); s.ridge((-320, 270), (320, 280), 74, 8, ('#4d5f58', '#576962'), 4)
    s.save('land_blue_sand_beach')


def esther_neighborhood():
    """ "An old urban neighborhood street at dusk, almost too perfect": the next streets on both sides, their gardens, the trees over their roofs, a low town beyond"""
    s = C(seed=52); s.g = lambda x, z: -.42; b = s.box; white = ['#d8d0c4', '#c8c4c0', '#bcc4c4', '#d0c4b4', '#c4b8b8']; tree = ('#4d5a4c', '#57634f', '#45524a'); s.ground(-400, 400, -400, 400, -1.3, '#5f6654')
    for x, y in ((-37, 90), (-66, -90), (-84, 90), (-113, -90)):
        for z in range(-112, 100, 15):
            if not (x == -37 and -14 < z < 14): s.ranch(x + s.u(-1, 1), z + s.u(-1, 1), y, w=9, d=8.5, tall=True, lit=.55, col=s.r.choice(white), side=s.r.choice((-1, 1)))
    s.road((-51.5, -118), (-51.5, 108), 7, -.36); s.road((-98.5, -118), (-98.5, 108), 7, -.36)
    for x, y in ((41, -90), (68, 90), (90, -90), (118, 90)):
        for z in range(-112, 100, 17):
            if not (x == 41 and -24 < z < 26): (s.store(x, z, y, w=15, d=11, h=s.u(6, 9.5), n=2, col=s.r.choice(['#8f6a5a', '#9a7a66', '#a88a78', '#8a7468'])) if x < 80 else s.ranch(x, z, y, w=9, d=8.5, tall=True, lit=.55, col=s.r.choice(white)))
    s.road((54, -118), (54, 108), 7, -.36); s.road((104, -118), (104, 108), 7, -.36)
    for i in range(96):
        x, z = s.r.choice((-57.5, -45.5, -92.6, -104, 48, 60, 98, 110, -75, 79)) + s.u(-.8, .8), s.u(-116, 104); s.oak(x, z, s.u(7, 10)) if i % 2 else s.bush(x, z, s.u(.8, 1.5), '#5f7050')
    for z in (64, 82, 100): [s.ranch(k * 17, z, -90 * k, w=11, d=9, tall=True, lit=.55, col=s.r.choice(white)) for k in (-1, 1)]
    s.road((0, 40), (0, 112), 9, -.35)
    kw = dict(col=tree, step=9); s.treeline((136, 116), (136, -190), 13, deep=10, **kw); s.treeline((-136, -190), (-136, 116), 13, deep=10, **kw); s.treeline((-140, 118), (140, 118), 13, deep=10, **kw); s.treeline((150, -178), (-150, -178), 14, deep=10, **kw)
    lil = ('#7a7488', '#847e92', '#706c80'); s.downtown((-190, 200), (190, 200), 26, 9, 30, .3, -2, lil); s.downtown((210, 190), (210, -230), 26, 9, 30, .3, -1, lil); s.downtown((-210, -230), (-210, 190), 26, 9, 30, .3, 1, lil); s.downtown((190, -270), (-190, -270), 24, 9, 34, .3, 2, lil)
    s.save('land_esther_neighborhood')


def graffiti_alley():
    """ "Poles and slack wires against a low burning sunset at the far end": roofs, tanks and poles over both walls, the town going on at the ends"""
    s = C(seed=53); s.g = lambda x, z: -.2; b = s.box; s.ground(-300, 300, -330, 300, -.75, '#5a5450'); cols = ['#8a6a5a', '#7a6458', '#948070', '#6f625a']
    for x, z, w, d, h in ((-26, -20, 22, 26, 9), (-28, -50, 24, 28, 7), (26, -20, 22, 34, 10), (24, -52, 22, 26, 8), (-56, -6, 26, 30, 12), (-58, -44, 26, 34, 8), (54, -10, 26, 30, 13), (52, -48, 24, 30, 9), (-46, 40, 26, 24, 11), (48, 42, 26, 24, 9), (-20, 56, 28, 18, 12), (14, 58, 26, 20, 9), (-84, -26, 24, 60, 14), (82, -24, 24, 60, 12)): s.block(x, z, w, d, h, -.3, s.r.choice(cols), .3)
    for x, z in ((-24, -30), (30, -8)): [s.bar((x + i * 1.4, 8, z + k * 1.4), (x + i * 1.2, 12, z + k * 1.2), .18, '#4a3f38') for i in (-1, 1) for k in (-1, 1)]; s.cyl(x, 13.8, z, 4, 3.8, 4, '#7a5a44'); s.add('cone', x, 16.4, z, 4.4, 1.6, 4.4, '#5a463a')
    s.poles((-15, 50), (-15, -100), 24, 11); s.poles((17, -100), (17, 50), 24, 11); s.poles((-60, -74), (60, -74), 24, 11)
    s.road((-90, -70), (90, -70), 8, -.12); s.road((-90, 16), (90, 16), 8, -.12)
    for i in range(26): x, z = s.r.choice((-1, 1)) * s.u(34, 84), s.r.choice((-70, 16)) + s.r.choice((-6, 6)); s.oak(x, z, s.u(6, 9))
    d = ('#5a4a50', '#64525a', '#504248'); s.downtown((-140, 110), (140, 110), 20, 9, 26, .3, -2, d); s.downtown((130, 100), (130, -160), 18, 9, 26, .3, -1, d); s.downtown((-130, -160), (-130, 100), 18, 9, 26, .3, 1, d); s.downtown((170, -210), (-170, -210), 24, 10, 34, .3, 2, ('#7a5a54', '#846460'))
    s.save('land_graffiti_alley')


def ivy_wall_door():
    """ "an enormous red-bricked wall covered in ivy ... so long it runs out of sight": it does now, both ways; meadow, old trees and hedges on this side to the hills"""
    s = C(seed=54); s.g = lambda x, z: -.05 if z < 24 else -1.; b = s.box; ivy = ['#4c5e3c', '#435636', '#566a44', '#3d4f33']; s.ground(-420, 420, 118, 420, -1.2, '#79825c'); s.ground(-420, -190, -200, 118, -1.2, '#79825c'); s.ground(240, 420, -200, 118, -1.2, '#79825c')
    for x0, x1 in ((-400, -60), (110, 400)):
        b((x0 + x1) / 2, 8, -.5, x1 - x0, 18, 1, '#8a4f40'); n = int((x1 - x0) / 4)
        for i in range(n * 3): x = s.u(x0, x1); h = s.u(3, 10); y = s.u(0, 17 - h); b(x, y + h / 2, .06 + s.u(0, .12), s.u(2.5, 7), h, .2, s.r.choice(ivy))
        b((x0 + x1) / 2, 0, 12, x1 - x0, .1, 24, '#7d8660'); b((x0 + x1) / 2, .08, 4, x1 - x0, .06, 2.4, '#b8ae98')
        for i in range(int((x1 - x0) / 7)): x = s.u(x0, x1); s.bush(x, s.u(1, 2.4), s.u(.6, 1.3), s.r.choice(ivy)) if abs(x) < 190 else None
    for x, z, h in ((-22, 15, 13), (-40, 20, 15), (24, 17, 14), (44, 14, 12), (62, 21, 16), (-62, 14, 13), (84, 17, 14), (-84, 20, 15), (8, 27, 15), (-10, 33, 14), (34, 34, 16), (-34, 38, 15), (110, 22, 15), (-112, 16, 14)): s.oak(x, z, h)
    s.treeline((-190, 46), (-14, 46), 13, deep=8, step=8); s.treeline((22, 44), (150, 30), 13, deep=8, step=8)
    for i in range(130): x, z = s.u(-90, 110), s.u(7, 42); s.bush(x, z, s.u(.3, 1.0), s.r.choice(['#8f9460', '#7d8a55', '#6d7d4a']))
    s.ridge((-330, 240), (330, 250), 54, 8, ('#7f8f78', '#8a9982'), -4)
    s.save('land_ivy_wall_door')


def vacant_lot():
    """ "at the edge of a small town at sundown ... low sheds and one brick block behind the fence, a water tower black against a low orange sun": the street and its houses behind us, fields beyond"""
    s = C(seed=55); s.g = lambda x, z: -.35; b = s.box; dark = ('#3a4232', '#434a38', '#4c523c'); s.ground(-400, 400, -400, 400, -1.3, '#6d6a4c'); s.road((-160, 26), (160, 26), 7, -.33, '#c8a850'); [b(0, -.28, z, 320, .14, 1.6, '#a39d90') for z in (20.6, 31.4)]
    for i in range(13): x = -92 + i * 15.5; s.ranch(x, 42 + s.u(-1, 1), 180, w=11, d=8, tall=s.r.random() < .25, side=s.r.choice((-1, 1)), drive=6, lit=.4, back=True)
    for i in range(11): x = -86 + i * 17; s.ranch(x, 68 + s.u(-1, 1), 0, w=11, d=8, lit=.3)
    for x, z, y in ((-58, 6, 90), (-60, -14, 90), (-58, -34, 90), (62, 4, -90), (60, -38, -90)): s.ranch(x, z, y, w=11, d=8, lit=.4, drive=6)
    s.shed(66, -20, 14, 5, 22, '#8a7a68'); s.shed(92, -10, 20, 6, 16, '#7a6a5c'); s.shed(-90, -40, 22, 6, 14, '#847462')
    for x, z, y in ((-22, 24.1, 90), (14, 28, -90), (40, 24.1, 90), (-60, 28, -90)): s.car(x, z, y, y=-.3)
    for i in range(44): x, z = s.u(-110, 110), s.r.choice((35, 54, 60, 78)) + s.u(-1.5, 1.5); s.oak(x, z, s.u(6, 10)) if i % 2 else s.bush(x, z, s.u(.7, 1.4), '#5d6844')
    for x, z in ((-46, 14), (-44, -6), (-47, -24), (-50, -44), (-72, -4), (-74, -26), (48, 12), (47, -30)): s.oak(x, z, s.u(9, 13))
    s.poles((-150, 33.4), (150, 33.4), 30, 10); kw = dict(col=dark, step=8); s.treeline((104, 90), (104, -100), 11, deep=9, **kw); s.treeline((-104, -100), (-104, 90), 11, deep=9, **kw); s.treeline((-120, 88), (120, 88), 11, deep=9, **kw)
    kw = dict(col=('#59604a', '#626950'), step=13); s.treeline((210, 190), (210, -190), 16, deep=12, **kw); s.treeline((-210, -190), (-210, 190), 16, deep=12, **kw); s.treeline((-210, 190), (210, 190), 16, deep=12, **kw); s.treeline((210, -200), (-210, -200), 16, deep=12, **kw)
    s.save('land_vacant_lot')


ALL = [ark_hillside, dry_gulch, house_of_glass, room_roof, halloween_brick_wall, helipad_roof, mojave_desert_1945, oil_field, pod_street_dawn, ruined_city, blue_sand_beach, esther_neighborhood, graffiti_alley, ivy_wall_door, vacant_lot]
if __name__ == '__main__': [f() for f in ALL if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]]
