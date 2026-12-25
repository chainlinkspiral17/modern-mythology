#!/usr/bin/env python3
"""stages.py — plain blockings of places the game has no 3D set for, only so
the painter knows where things stand (Andy: "3D models should just be used for
basic staging information"). DRAFT 1 (2026-12-23), from the manuscripts' own
words: vol9 `ezequiel_van` + `the_stand`, vol8 `whataburger_*` and
`north_hill_glass_house` (lore/manuscripts/*/places.json).

  python3 godot/tools/splat/stages.py      # writes stages/*.json, read by PlaceCapture.gd --stage

One item: [shape, x, y, z, width, height, depth, yaw, pitch, roll, colour]
metres and degrees, y up, a camera at yaw 0 looks to -z. Shapes: box, cyl,
cone, ball, pane (glass: seen through), dome (the sky all round).
"""
import json, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))


class Stage:
    def __init__(self): self.a = []
    def add(self, kind, x, y, z, w, h, d, col, yaw=0, pitch=0, roll=0): self.a.append([kind] + [round(float(v), 3) for v in (x, y, z, w, h, d, yaw, pitch, roll)] + [col])
    def box(self, *a, **k): self.add('box', *a, **k)
    def cyl(self, *a, **k): self.add('cyl', *a, **k)
    def bar(self, p, q, t, col):                 # a square bar from p to q
        d = [b - a for a, b in zip(p, q)]; L = math.sqrt(sum(v * v for v in d)); self.box(*[(a + b) / 2 for a, b in zip(p, q)], t, t, L, col, yaw=math.degrees(math.atan2(d[0], d[2])), pitch=-math.degrees(math.asin(d[1] / L)))
    def tree(self, x, z, h, r, y=0, seed=0, col='#4c5a3a'):
        rnd = random.Random(seed); self.cyl(x, y + h * .3, z, .28, h * .6, .28, '#5a4a3c', roll=rnd.uniform(-5, 5))
        for i in range(7): a = i * 2.4; s = r * rnd.uniform(.7, 1.1); self.add('ball', x + math.cos(a) * r * .55, y + h * .62 + rnd.uniform(0, h * .3), z + math.sin(a) * r * .55, s * 1.5, s, s * 1.5, col)
    def fir(self, x, z, h, y=0):
        self.cyl(x, y + h * .12, z, .3, h * .25, .3, '#4a3b30')
        for i in range(4): self.add('cone', x, y + h * (.26 + .19 * i), z, h * (.42 - .085 * i), h * .3, h * (.42 - .085 * i), '#2f4034')
    def save(self, name): os.makedirs(HERE + '/stages', exist_ok=True); json.dump(self.a, open('%s/stages/%s.json' % (HERE, name), 'w')); print(name, len(self.a), 'things')


def van(s, z0, inside=False, col='#d8d6cc', band='#2f7a5a'):
    """nose to -z, floor at .55; the door side is +x, at the curb. Draft 2 (2026-12-24): the roof, the windows and the
    windshield where Andy's painting of it has them, after angle 1 came back with a taller van than the set"""
    b, W, F, T = s.box, 2.2, .55, 2.36; x = W / 2; dark = '#7a2c26'
    for sx in (-1, 1):
        for zz in (-1.45, 1.35): s.cyl(sx * (x + .02), .33, z0 + zz, .66, .22, .66, '#1c1c1e', roll=90)
        b(sx * x, .55, z0, .06, .5, 4.6, band if not inside else col)
        if sx < 0 or not inside: b(sx * x, 1.0, z0, .06, .42, 4.6, col)
        else: b(sx * x, 1.0, z0 - 1.55, .06, .42, 1.5, col); b(sx * x, 1.0, z0 + 1.35, .06, .42, 1.9, col)      # the open sliding door, that does not slide
        b(sx * x, 2.10, z0 + .1, .08, .14, 4.2, dark if inside else col); b(sx * (x - .03), 1.21, z0 + .1 if sx < 0 or not inside else z0 + 1.35, .1, .05, 4.2 if sx < 0 or not inside else 1.9, dark if inside else col)
        for zz in ([-1.72, -.90, .38, 1.35, 2.24] if sx < 0 or not inside else [-1.72, -.84, .44, 1.35, 2.24]): b(sx * x, 1.62, z0 + zz, .09, .86, .13, dark if inside else col)
        s.bar((sx * (x - .02), 2.13, z0 + .15 - 2.1), (sx * (x - .02), 2.13, z0 + 2.25), .05, col)
        b(sx * .87, 2.255, z0 + .15, .52, .05, 4.2, col, roll=-sx * 26)                               # the roof curves down to the windows
        s.add('pane', sx * x, 1.63, z0 - 1.31, .02, .82, .68, '#8fb0b8')
        for zz, L in ((.90, .8), (1.8, .76)) + (((-.26, 1.14),) if sx < 0 or not inside else ()): s.add('pane', sx * x, 1.63, z0 + zz, .02, .82, L, '#8fb0b8')
    b(0, T, z0 + .15, 1.32, .05, 4.2, col); b(0, F - .04, z0, W, .08, 4.6, '#3a3a3c'); b(0, .87, z0 + 2.3, W, .7, .06, col); b(0, 2.14, z0 + 2.27, W, .2, .07, col); s.add('pane', 0, 1.63, z0 + 2.29, 1.9, .82, .02, '#8fb0b8')
    b(0, .78, z0 - 2.3, W, .70, .08, col); b(0, 1.14, z0 - 2.10, W, .06, .45, col); b(0, .45, z0 - 2.36, W + .04, .16, .1, '#8a8a8a')
    for sx in (-1, 1): s.bar((sx * (x - .03), 1.17, z0 - 2.08), (sx * (x - .07), 2.12, z0 - 1.80), .10, dark if inside else col); s.cyl(sx * .78, .82, z0 - 2.35, .24, .05, .24, '#f2e9c0', pitch=90)
    b(0, 2.16, z0 - 1.83, W - .1, .12, .1, col); b(0, 2.27, z0 - 1.92, W - .3, .24, .06, col, pitch=14); b(0, 2.28, z0 + 2.24, W - .3, .24, .06, col); s.add('pane', 0, 1.64, z0 - 1.95, 2.04, .98, .02, '#8fb0b8', pitch=-16)
    for zz in (-1.1, -.4, .3, 1.0, 1.7): b(0, T + .1, z0 + zz, 1.5, .04, .05, '#6b5f55')
    for sx in (-1, 1): b(sx * .72, T + .1, z0 + .3, .04, .06, 3.2, '#6b5f55')
    if not inside: return
    red, tape = '#8e2420', ['#c9a23a', '#2f7a5a', '#2c4f8c', '#c86a3a', '#8a3a7a', '#d8d2c0']
    def seat(sx, zz, w=.66, k=0, top=1.42, c=red, mend=True):
        b(sx, F + .30, z0 + zz, w, .17, .5, c); b(sx, F + .12, z0 + zz, w * .8, .24, .36, '#4a4a4c'); h = top - F - .36; b(sx, F + .33 + h / 2, z0 + zz + .27, w, h, .13, c, pitch=-6); s.cyl(sx, top - .035, z0 + zz + .305, .15, w - .02, .15, c, roll=90)
        if mend:
            for i in range(3): b(sx + (-.2 + .19 * i), F + .33 + h / 2 + .05 * (i - 1), z0 + zz + .345, .07 + .05 * (i % 2), .38, .012, tape[(k + i) % 6], pitch=-6, roll=[0, 90, 0][(k + i) % 3] * (i == 1))
    for r, zz in enumerate((-.70, -.02, .66)):                         # "Six seats behind the driver, in three rows of two"
        for i, sx in enumerate((-.62, .62)): seat(sx, zz, .68, r * 2 + i)
    seat(-.60, -1.42, .52, 1, 1.68, '#4a1a1a', False); seat(.60, -1.42, .52, 4, 1.60, '#4a1a1a', False)      # his, and the one where nobody sits
    s.cyl(.52, F + .56, z0 - 1.4, .09, .32, .09, '#9aa0a4'); b(.70, F + .46, z0 - 1.38, .14, .12, .12, '#a8763a')      # the thermos and the change tin
    b(0, 1.02, z0 - 1.86, 2.04, .34, .40, '#3a2422'); b(-.60, 1.22, z0 - 1.74, .5, .12, .18, '#2a1816'); b(0, .78, z0 - 1.78, .46, .3, .24, '#2a2020')
    s.cyl(-.60, 1.22, z0 - 1.58, .42, .03, .42, '#1c1c1e', pitch=62); b(0, 1.04, z0 - 1.65, .40, .12, .03, '#1c1c1e')
    for i, sx in enumerate((.12, .34, .54)): s.cyl(sx, 1.29, z0 - 1.86, .085, .20, .085, ['#7a5230', '#4f78b8', '#6b4a32'][i]); s.add('ball', sx, 1.42, z0 - 1.86, .06, .07, .06, '#caa27c')
    b(0, 2.0, z0 - 1.68, .40, .12, .04, '#1c1c1e')
    for sx in (-.05, .03): s.bar((sx, 1.95, z0 - 1.64), (sx * .5, 1.34, z0 - 1.64), .025, '#c9a23a')
    b(0, 1.28, z0 - 1.64, .06, .10, .02, '#c9a23a'); s.cyl(0, 2.31, z0 - .3, .12, .06, .12, '#f2d8a0')
    b(x + .05, 1.36, z0 + 1.5, .05, 1.6, 1.2, col)                     # the door, slid back
    b(.75, .32, z0 - .2, .5, .05, 1.1, '#6a6a6c')                      # its step


def avenue():
    """the stand on Avenida Sin Nombre: the curb, the almond trees, vans nose to tail; the first is Don Ezequiel's"""
    s = Stage(); s.add('dome', 0, 0, 0, 230, 230, 230, '#6a6278'); s.box(-6, -.05, -8, 16, .1, 84, '#4b4c52'); s.box(3.35, .05, -8, 4.1, .2, 84, '#7c7468'); s.box(1.38, .08, -8, .2, .24, 84, '#b89a3c'); s.box(-13.6, .05, -8, 3.2, .2, 84, '#6d675e')
    van(s, 0, inside=True)
    for i in range(1, 7): van(s, 5.35 * i, col=['#cfd2cc', '#c8c4b8', '#d8b8c0', '#c7cfd6', '#d6d2c4', '#bfc8c0'][i - 1], band=['#2f7a5a', '#8c3a5a', '#2c4f8c', '#2f7a5a', '#a8763a', '#5a5a8c'][i - 1])
    for i, z in enumerate((-15.5, -8.6, 3.3, 9.5, 16.0, 23.0)): s.tree(2.3, z, 6.2, 2.0, seed=i); s.box(2.3, .16, z, 1.0, .12, 1.0, '#5a4a3c')
    rnd = random.Random(4); z = -34
    while z < 32:                                                    # the wall side: shrine pillar, painted walls, shutters
        w = rnd.uniform(5, 8); h = rnd.uniform(4.5, 9); s.box(8.0, h / 2, z + w / 2, 5.2, h, w - .1, rnd.choice(['#a8705a', '#5a8c86', '#b8963f', '#7a5a86', '#9a9284'])); s.box(5.36, 1.5, z + w / 2, .08, 2.6, w * .45, '#4a4a50'); s.box(5.2, 3.1, z + w / 2, .7, .08, w * .6, '#8c3a3a'); s.box(5.35, h - 1.5, z + w / 2 - 1, .08, 1.3, .9, '#3a3f48'); z += w
    s.box(4.9, 1.7, -3.6, .8, 3.4, .9, '#a83a36'); s.box(4.48, 2.0, -3.6, .1, 1.1, .6, '#d8a84a'); s.cyl(4.4, 1.8, -3.6, .16, .5, .16, '#6a86b8'); s.box(4.45, 1.36, -3.6, .3, .06, .7, '#7a3a30')
    z = -34
    while z < 32:
        w = rnd.uniform(6, 10); h = rnd.uniform(6, 13); s.box(-18.6, h / 2, z + w / 2, 7, h, w - .15, rnd.choice(['#8a6a5a', '#5f7a86', '#9a8450', '#6a5a78', '#8c8478'])); s.box(-15.0, 1.6, z + w / 2, .1, 2.6, w * .6, '#5a4c40')
        for k in range(int(h // 3) - 1): s.box(-15.04, 4.4 + 3 * k, z + w / 2, .08, 1.3, w * .5, '#c8a860')
        z += w
    for z in (-26, -12, 2, 16): s.cyl(-12.6, 3, z, .14, 6, .14, '#3f4246'); s.box(-11.9, 6, z, 1.5, .1, .2, '#3f4246'); s.box(-11.3, 5.93, z, .5, .08, .26, '#f2d8a0')
    s.box(-6, 7.6, -33, 40, 1.3, 7, '#77757a')                        # the overpass ahead
    for x in (-14.5, 2.9, 14): s.box(x, 3.5, -33, 1.6, 7, 3, '#6e6c72')
    for x, y, r in ((-24, 0, 17), (-6, 0, 22), (12, 0, 18), (26, 0, 13)): s.add('cone', x, r * .42, -40 + abs(x) * .4, r * 1.5, r * .85, r * .5, '#3f4a58')
    for x in (-11.6, -8.2, -5.0): s.box(x, 5.4, -20, .02, .02, .02, '#777777')
    s.save('avenida_sin_nombre')


def whataburger():
    """an orange A-frame on the feeder road, the only lit thing for a mile"""
    s = Stage(); s.add('dome', 0, 0, 0, 230, 230, 230, '#2a2f42'); s.box(0, -.05, 4, 90, .1, 90, '#45464c'); W, L, H = 11.0, 13.0, 8.4; zf = -4.0; o, w = '#d9702a', '#e8e4da'
    s.box(0, .08, zf - L / 2, W + 2.2, .18, L + 1.6, '#8f8a80')
    roof = math.hypot(W / 2 + .9, H); ang = math.degrees(math.atan2(H, W / 2 + .9))
    for sx in (-1, 1):
        for i in range(7): s.box(sx * (W / 4 + .45), H / 2, zf + .7 - (L + 1.4) * (i + .5) / 7, roof, .22, (L + 1.4) / 7, o if i % 2 == 0 else w, roll=-sx * ang)
    ins = lambda y: max(0, (H - .25 - y) * (W / 2 + .9) / H - .3)
    for y in (2.6, 4.4): s.box(0, y, zf, 2 * ins(y), .12, .14, w)
    for x in (-3.9, -2.6, -1.3, 0, 1.3, 2.6, 3.9): h = H - .5 - abs(x) * H / (W / 2 + .9); s.box(x, h / 2, zf, .1, h, .14, w)
    for x in (-3.25, -1.95, 1.95, 3.25): s.add('pane', x, 1.4, zf, 1.2, 2.3, .02, '#f0d8a0')
    for x in (-.65, .65): s.add('pane', x, 1.3, zf, 1.2, 2.4, .02, '#f0d8a0'); s.box(x * .25, 1.15, zf + .08, .05, .7, .05, '#8a8a8a')
    for y, x0 in ((3.5, 2.6), (5.3, 1.3)): s.add('pane', 0, y, zf, x0 * 2, 1.6, .02, '#f0d8a0')
    s.box(0, 2.2, zf - L + .3, W, 4.4, .2, w); s.box(0, .18, zf - L / 2, W, .04, L, '#a86a44')
    s.box(0, .75, zf - 8.0, 6.6, 1.1, .7, o); s.box(0, 1.33, zf - 8.0, 6.8, .06, .85, '#d8d4c8'); s.box(-1.6, 1.52, zf - 8.0, .4, .34, .4, '#4a4a4c'); s.box(1.5, 1.52, zf - 8.0, .4, .34, .4, '#4a4a4c'); s.cyl(.2, 1.56, zf - 7.9, .1, .4, .1, '#e8e4da')
    for x in (-2.2, 0, 2.2): s.box(x, 3.3, zf - 8.3, 2.0, .9, .1, '#f2ead0')
    s.box(0, 1.1, zf - 10.6, 6, 1.7, .9, '#a8aaac'); s.box(0, 2.6, zf - 10.8, 6, .7, 1.1, '#b8babc')
    red = '#c8602a'
    for sx in (-1, 1):                                              # the booths by the window and down the walls; booth six is the first on the left
        for i, z in enumerate((-1.3, -3.5, -5.7)):
            cx = sx * 3.55; zc = zf + z; s.box(cx, .92, zc, 1.3, .06, .8, '#e0d8c4'); s.cyl(cx, .55, zc, .1, .7, .1, '#6a6a6c')
            for dz in (-1, 1): s.box(cx, .62, zc + dz * .72, 1.3, .16, .5, red); s.box(cx, .98, zc + dz * .98, 1.3, .8, .12, red); s.box(cx, .38, zc + dz * .74, 1.2, .36, .44, '#4a3a34')
            s.box(cx + sx * .5, 1.05, zc, .1, .2, .14, '#e8e4da')
            if sx < 0 and i == 0: s.cyl(cx + .3, 1.09, zc + .1, .11, .26, .11, '#d9702a')                      # the big cup, with ice
            s.cyl(cx, 2.85, zc, .02, .9, .02, '#333333'); s.add('cone', cx, 2.35, zc, .42, .22, .42, o)
    for i in range(-6, 7): s.box(i * 2.9, .012, 5.2, .1, .02, 5.0, '#c8c4b0')
    def car(x, z, col, yaw=0):
        c, n = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); at = lambda a, b: (x + a * c + b * n, z - a * n + b * c)
        s.box(x, .62, z, 1.76, .56, 4.4, col, yaw=yaw); q = at(0, .15); s.box(q[0], 1.12, q[1], 1.5, .5, 2.2, '#2a3038', yaw=yaw)
        for a in (-.8, .8):
            for b in (-1.4, 1.4): q = at(a, b); s.cyl(q[0], .32, q[1], .64, .2, .64, '#1a1a1c', yaw=yaw, roll=90)
            q = at(a * .8, -2.2); s.box(q[0], .68, q[1], .34, .14, .06, '#f2e9c0', yaw=yaw)
    car(-7.2, 5.4, '#7a7f86'); car(4.3, 5.2, '#5a3f38', 180); s.box(10.2, 1.05, 5.5, 1.95, 1.7, 4.9, '#d8d4c8')                       # Ray's van
    for a in (9.3, 11.1):
        for b in (4.0, 7.0): s.cyl(a, .35, b, .7, .22, .7, '#1a1a1c', roll=90)
    s.box(10.2, 1.45, 3.02, 1.7, .6, .06, '#2a3038')
    for x in (9.4, 11.6): s.box(x, .75, -14.5, 1.9, 1.4, 1.5, '#3f5a48'); s.box(x, 1.5, -14.6, 1.95, .1, 1.6, '#2f3f38', pitch=8)
    for x, z in ((-13, 9), (13, 9), (13.5, -8)): s.cyl(x, 3.7, z, .16, 7.4, .16, '#6a6c70'); s.box(x, 7.4, z, 1.1, .14, .5, '#f6eccb')
    s.cyl(-13.5, 4.5, 0, .4, 9, .4, '#b8b4a8'); s.box(-13.5, 9.6, 0, 3.8, 2.6, .5, o); s.box(-13.5, 7.6, 0, 3.0, 1.0, .4, w)
    s.box(0, .02, 17, 90, .04, 9, '#3a3b40'); s.box(0, .05, 17, 90, .02, .14, '#c8b060'); s.box(0, 6.2, 33, 92, 1.3, 12, '#7d7b7c'); s.box(0, 7.3, 27.2, 92, .9, .3, '#8a8888')
    for x in range(-40, 41, 10): s.box(x, 2.8, 33, 1.4, 5.6, 2.4, '#74727a')
    for x in range(-36, 37, 18): s.cyl(x, 10.5, 27.4, .14, 6, .14, '#5a5c60'); s.box(x, 13.4, 27.9, .3, .1, 1.2, '#f6dca0')
    rnd = random.Random(8)
    for i in range(13): s.tree(-42 + 7 * i + rnd.uniform(-2, 2), -30 - rnd.uniform(0, 8), 6, 2.4, seed=i, col='#2c352c')
    s.save('whataburger')


def glass_house():
    """the north hill, the summer it went up: the slab, the frame, half the panes in, the scaffold at the high corner"""
    s = Stage(); s.add('dome', 0, 0, 0, 230, 230, 230, '#b8c4cc'); L, D, H = 24.0, 10.0, 6.4; steel, glass = '#7a7f82', '#a8c8cc'
    s.box(6.5, -.55, 0, 37, 1.0, 44, '#7a7a54'); s.box(-15, -2.55, 0, 8.4, .8, 60, '#6a6c4c', roll=31)                 # the hill and its edge
    s.box(-30.5, -2.0, 0, 34, .3, 92, '#5f7f8a', roll=-9.4); sea = lambda x: -4.6 + (-14 - x) * .1655          # the bay, tipped up so its far edge stands at the eye
    for x, z, h, r in ((-36, -10, 6.5, 5), (-34, -16, 3.5, 3), (-39, 9, 4.5, 4), (-31, 19, 2.6, 2.4)): s.add('cone', x, sea(x) + h * .5, z, r, h * 1.1, r, '#4a4a48')
    s.box(-32, .6, -36, 26, 4.2, 9, '#4c5a4c'); s.box(-30, -.6, 37, 26, 3.4, 8, '#4c5a4c'); rnd = random.Random(2)
    for i in range(26): x = -19.5 - rnd.uniform(0, 4.5); s.box(x, sea(x) + .7, 13 + (i % 13) * 1.5, 1.3, rnd.uniform(1, 2.0), 1.1, rnd.choice(['#c8c0b0', '#8a5a4a', '#6a8088', '#b8a070']))       # the town along the water
    s.box(0, .1, 0, D, .3, L, '#a8a49a')
    xs, zs = [-5 + .1, 0, 5 - .1], [-L / 2 + .1 + i * (L - .2) / 6 for i in range(7)]
    for x in xs:
        for z in zs: s.box(x, .25 + H / 2, z, .16, H, .16, steel)
        for y in (3.3, H + .15): s.box(x, y, 0, .16, .2, L, steel)
    for z in zs:
        for y in (3.3, H + .15): s.box(0, y, z, D, .2, .16, steel)
    s.box(0, 3.46, -6, D, .1, L / 2, '#b08a5a')                          # the upper floor, half laid
    for i in range(6): s.box(-3.6 + 1.45 * i, 3.46, 1.4, .24, .06, 3.4, '#c09a68')
    for i in range(5): s.box(-3.9 + 1.9 * i, H + .32, -8.5, 1.7, .08, 6, '#8c8f90')
    gap = (L - .2) / 6
    for i in range(6):                                                  # the long west wall: panes in but the last, high one
        z = zs[i] + gap / 2
        for j, y in enumerate((1.72, 4.88)):
            if i == 5 and j == 1: continue
            for k in (-1, 1): s.add('pane', xs[0], y, z + k * gap / 4, .03, 2.9, gap / 2 - .1, glass)
            s.box(xs[0], y, z, .07, 2.95, .07, steel)
    for i in (0, 1): s.add('pane', xs[2], 1.72, zs[i] + gap / 2, .03, 2.9, gap - .2, glass)
    for x in (-2.5, 2.5): s.add('pane', x, 1.72, zs[0], 4.7, 2.9, .03, glass)
    s.add('pane', -2.5, 4.88, zs[0], 4.7, 2.9, .03, glass)
    zc = zs[5] + gap / 2; pine = '#b8935f'                               # the scaffold under it
    for z in (zc - 2, zc, zc + 2):
        for x in (-5.5, -6.8): s.box(x, 2.7, z, .1, 6.6, .1, pine)
        for y in (1.9, 3.8, 5.0): s.box(-6.15, y, z, 1.5, .09, .1, pine)
    for y in (1.98, 3.88): s.box(-6.15, y, zc, 1.3, .06, 4.6, '#c8a878')
    for k in (-1, 1): s.bar((-6.8, .2, zc - 2 * k), (-6.8, 5.6, zc + 2 * k), .07, pine)
    s.bar((-7.6, 0, zc + 2.9), (-6.7, 5.4, zc + 2.6), .07, pine); s.bar((-7.6, 0, zc + 3.3), (-6.7, 5.4, zc + 3.0), .07, pine)
    for i in range(14): t = (i + 1) / 15; s.box(-7.6 + .9 * t, 5.4 * t, zc + 3.1 - .3 * t, .05, .05, .42, pine)
    s.box(-7.2, 6.9, zc - .4, 1.8, .14, .14, pine); s.bar((-7.7, 6.9, zc - .4), (-7.7, 5.9, zc - .4), .03, '#8a7a5a'); s.box(-7.7, 4.6, zc - .4, .04, 2.6, 1.6, '#c8dcdc', yaw=22)          # the last pane, on its strap
    for i in range(3): s.box(9.5, .5, -7 + 2.4 * i, 2.6, 1.1, 1.7, '#a8814e'); s.box(9.5, 1.12, -7 + 2.4 * i, 2.7, .1, 1.8, '#8c6a3e')
    for i in range(5): s.box(8.6 + .13 * i, 1.35, 3.2, .05, 2.6, 1.9, '#c8dcdc', roll=9)                  # panes on edge against a rack
    s.bar((9.9, 0, 2.4), (8.9, 2.8, 2.4), .09, pine); s.bar((9.9, 0, 4.0), (8.9, 2.8, 4.0), .09, pine)
    for x, z in ((6.8, 7.5), (7.9, 8.4)):
        s.box(x, .8, z, 1.5, .09, .12, pine)
        for k in (-1, 1): s.bar((x + .6 * k, .8, z), (x + .7 * k, 0, z - .3), .06, pine); s.bar((x + .6 * k, .8, z), (x + .7 * k, 0, z + .3), .06, pine)
    for i in range(4): s.box(7.3, .9 + .05 * i, 8.0, .24, .05, 3.0, '#c09a68', yaw=38 + i)
    for i in range(3): s.box(1.5 + .5 * i, .4 + .08 * i, 4.5, .22, .07, 4.2, '#c09a68', yaw=4 * i)
    s.box(-2.2, .42, 6.2, .55, .34, .4, '#a8814e'); s.box(-1.5, .36, 6.9, .4, .22, .3, '#c8a050'); s.cyl(-2.1, .75, 6.2, .1, .3, .1, '#b04a3a')      # hinges, a lunch basket, Marit's thermos
    s.box(12.5, .03, 13, 3.2, .06, 16, '#8f8468', yaw=-24)
    for x, z, h in ((14, -12, 11), (18, -7, 9), (16, -16, 13), (11, -17, 10), (21, 2, 12), (19, 10, 9), (6, -18.5, 12), (0, -18, 9), (-7, -18, 7.5), (22, -14, 12), (17, 16.5, 8)): s.fir(x, z, h)
    s.box(8.2, .55, 11, .12, 1.4, .12, '#6a5a48', roll=11)               # the crooked fence post, pulled up and kept
    s.save('glass_house')


def model_city():
    """added to the cathedral set: Frasier's model city on its low table, between the bench and the nave"""
    s = Stage(); cx, cz = -.1, -.7; s.box(cx, .66, cz, 4.4, .08, 2.7, '#5a4632'); s.box(cx, .60, cz, 4.3, .12, 2.6, '#3e3024')
    for x in (-2, 0, 2):
        for z in (-1.15, 1.15): s.box(cx + x, .28, cz + z, .1, .56, .1, '#3e3024')
    s.box(cx - .15, .705, cz, .42, .02, 2.7, '#2f4a54', yaw=14); rnd = random.Random(11)
    for i in range(17):
        for j in range(10):
            x, z = -2.05 + i * .256, -1.2 + j * .266
            if abs(x + .15 - z * .25) < .33 or rnd.random() < .08: continue
            h = .05 + .5 * math.exp(-((x - .9) ** 2 / .5 + (z + .2) ** 2 / .35)) * rnd.uniform(.5, 1.2) + .28 * math.exp(-((x + 1.3) ** 2 / .3 + (z - .3) ** 2 / .5)) * rnd.uniform(.3, 1.2) + rnd.uniform(0, .07)
            w = rnd.uniform(.12, .19); s.box(cx + x, .70 + h / 2, cz + z, w, h, rnd.uniform(.12, .2), rnd.choice(['#b8924a', '#8c7040', '#6f7a6a', '#a8864e', '#54605a']))
            if h > .3: s.box(cx + x, .70 + h + .04, cz + z, .02, .1, .02, '#c8a860')
    s.box(cx - .28, .76, cz + .5, .13, .06, .42, '#e8e4da', yaw=14); s.box(cx - .28, .81, cz + .5, .10, .05, .32, '#e8e4da', yaw=14); s.box(cx - .28, .86, cz + .52, .08, .04, .2, '#e8e4da', yaw=14)
    for k in (-1, 1): s.cyl(cx - .26 + .025 * k, .92, cz + .40, .014, .12, .014, '#3a3a3a')
    s.bar((cx - .75, .86, cz - .75), (cx + .15, .86, cz - .55), .05, '#8a6a4a')                       # the bridge
    s.save('model_city')


if __name__ == '__main__': model_city(); avenue(); whataburger(); glass_house()
