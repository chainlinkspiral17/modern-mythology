"""Vol 5 · The ruined quarter of Graustark round the sinkhole. The deep build (2027-01-01): one real place for the chalk wall (graustark_chalk_wall,
_star, _morning), the ruins (graustark_ruins, _night, _hermit) and the inside of Joanna's house (graustark_shotgun_interior), which used to be a
corner of build_graustark.py's whole county. Same ground, same metres: a spot of the old scene is the same spot here. (graustark_cottage, ch 21,
still plays in graustark.tscn.)

What the text says: "Twilight bled purple and bruise-grey across the fractured skyline, catching on shards of glass embedded in crumbling concrete";
"the collapsed bandstand"; "a section of rusted I-beam ten feet above her"; "a rusted I-beam jutting from the earth like the bone of some long-dead
behemoth ... part of the kitchen's structural skeleton. The kitchen had been on the third floor of the Adelphia's Building"; "a relatively smooth
section of wall inside the gutted shell of what might have been a haberdashery"; "the limestone they had left in piles at the edges of the void";
"the stagnant pool"; "doorways that opened onto nothing but memory or sky"; "what had been Houston Street"; "the lip of the sinkhole proper";
"a crumbling archway"; "the back half of what had been a small shotgun house, the front half of which had folded into the void in 2021";
"the candle she kept in the niche beside the door"; "her small desk, a door laid across two stacks of bricks".

Blender metres, x east, y north, z 0 the street. Void centre (10, -300). No lettering but what the text gives (her verses are Label3Ds in the
scene). Plans: v5_chalk_wall, v5_ruins, v5_shotgun_house.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
for _p in (_BT, os.path.dirname(os.path.abspath(__file__))):
    if _p not in sys.path: sys.path.insert(0, _p)
import bpy
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade, lerp, car
from _props import deep_ruin as N, deep_wreck as W, deep_old_rooms as R, deep_den as D, deep_river as V, deep_suburb as U, deep_plants as P, deep_works as K, creatures as C
from _props.deep_desert import noise, fbm, smooth
from build_new_orleans_office import skin

CX, CY, R0 = 10., -300., 36.6
ARM = [(34., -326., 10.), (50., -342., 7.), (54., -360., 5.), (53.6, -372.2, 3.6)]
WOOD, WOODD, PAPER, IRN, BLACK = (.42, .33, .24, 1), (.28, .21, .16, 1), (.90, .87, .78, 1), (.16, .15, .15, 1), (.10, .10, .10, 1)
PLASTER, TILE_A, TILE_B = (.62, .60, .56, 1), (.62, .60, .53, 1), (.30, .28, .28, 1)
NEAR = (-106., 160., -444., -234.)


def void(x, y):
    """metres outside the sinkhole's edge: below 0 there is no ground. Calm where the animals lie (13, -340)"""
    k = smooth(4., 16., math.hypot(x - 13., y + 338.)); n = noise(x * .13, y * .13, 7) - .5; m = noise(x * .5, y * .5, 9) - .5
    return N.blend(math.hypot(x - CX, y - CY) - R0 + (4.4 * n + 1.1 * m) * k, N.capsule((x, y), ARM) - 1.5 * n + .8 * m, 4.)


def deep(x, y): return 9.5 + 12.5 * smooth(48., 32., math.hypot(x - CX, y - CY))
def bowl(x, y):
    """the sinkhole's floor dips in the middle and rises round it, so the water ends at a shore and not at the rim of a disc in the air. Nothing out in the arm toward the patched house: that is painted"""
    d = math.hypot(x - CX - 2, y - CY - 2); return -.5 * smooth(16., 8., d) + (1. * smooth(8., 19., d * (.75 + .5 * noise(x * .09, y * .09, 8)))) * smooth(36., 27., d)


def bayou(x): return -427. + 3.5 * math.sin(x * .045) + 1.5 * math.sin(x * .11 + 1)


def gz(x, y):
    d = max(NEAR[0] - x, x - NEAR[1], NEAR[2] - y, y - NEAR[3], 0.); h = 9. * smooth(10., 160., d) * (fbm(x * .013, y * .013, 5, 3) - .38)
    c = smooth(9., 4.5, abs(y - bayou(x))) * smooth(0., 30., min(x - NEAR[0], NEAR[1] - x)); return h - 2.6 * c - (.35 * smooth(2.4, 0., void(x, y)) if d <= 0 and -350 < y < -255 or 24 < x < 66 else 0.)


def earth(x, y):
    n, m = fbm(x * .07, y * .07, 3, 3), noise(x * .6, y * .6, 11); c = N.lerp4(N.MUD, N.GRASS, smooth(.15, .85, n)); v = void(x, y); c = N.lerp4(c, N.LIME, .34 * smooth(9., 1., v) * (.6 + .4 * m) if v < 9 else 0.)
    b = abs(y - bayou(x)); c = N.lerp4(c, (.26, .24, .17, 1), .8 * smooth(10., 5., b)); return shade(c, .96 + .07 * m)


def ground():
    s = Shape("Ground_Near", 40); cut = N.land(s, *NEAR, 1.75, gz, earth, void); s.emit()
    s = Shape("Ground_Far", 50); x0, x1, y0, y1 = NEAR; N.land(s, x0 - 14 * 18, x1 + 14 * 18, y0 - 14 * 18, y1 + 14 * 18, 14., gz, lambda x, y: shade(earth(x, y), .98), skip=lambda x, y: x0 < x < x1 and y0 < y < y1); s.emit()
    s = Shape("Sink_Brink", 50)
    for L, ring in N.chains(cut, 1.05): N.brink(s, L, ring, void, gz, deep, seed=3)
    s.emit(); s = Shape("Sink_Bottom", 50); fl = lambda x, y: -deep(x, y) + 1.6 * fbm(x * .16, y * .16, 21, 3) + 4.2 * smooth(-7.5, .5, void(x, y)) * (.5 + noise(x * .3, y * .3, 5)) + bowl(x, y)
    N.land(s, -32., 72., -380., -256., 2., fl, lambda x, y: shade((.34, .29, .25, 1), .55 + .5 * noise(x * .4, y * .4, 2)), lambda x, y: -void(x, y), at=-2.2); N.scree(s, lambda x, y: -9 < void(x, y) < -1.2, (-30, 62, -378, -262), 420, 5, z=fl, size=(.25, 1.5)); s.emit()
    w = Shape("Sink_Water", 40); w.lathe([(0, -20.9), (26., -20.9)], (.06, .08, .09, 1), 40, 'z', (CX + 2, CY + 2, 0)); w.emit()
    g = random.Random(8); s = Shape("Sink_Wreckage", 40)      # what has gone in: slabs of street, a roof, dead trees
    for i, a in enumerate((-2.5, -2.05, -1.66, -1.1, -.7, -.2, .5, 1.3, 2.2, 2.9)):
        r = R0 - g.uniform(1.6, 5.); x, y = CX + r * math.cos(a), CY + r * math.sin(a); N.tipped(s, (x, y, -g.uniform(2.5, 9.)), g.uniform(4.5, 9), g.uniform(3.2, 5), .24, math.degrees(a) + g.uniform(-25, 25), g.uniform(28, 62), (.40, .39, .37, 1) if i % 2 else (.30, .30, .30, 1), seed=i)
    for i, (x, y, a) in enumerate(((-6, -322, 40), (26, -284, 200), (30, -318, 120))): N.dead_tree(s, x, y, fl(x, y) + .4, 9., 40 + i, lean=(5. * math.cos(a), 5. * math.sin(a)))
    s.emit()
    s = Shape("Lip_Limestone", 40)                            # "the limestone they had left in piles at the edges of the void"
    for i, (a, d, r) in enumerate(((-2.15, 5.5, 2.3), (-1.86, 4.2, 1.5), (-1.02, 5.2, 2.0), (-.62, 4.4, 1.5), (-2.7, 5., 1.9), (.35, 5., 2.2), (1.2, 5.5, 2.4), (2.3, 5., 2.))): N.heap(s, CX + (R0 + d) * math.cos(a), CY + (R0 + d) * math.sin(a), r, r * .55, 60 + i, (N.LIME, shade(N.LIME, .86), (.66, .60, .48, 1)), boards=0, base=N.LIME, size=(.2, .8))
    for i, (x, y, r) in enumerate(((45.2, -352., 1.3), (60.8, -358.5, 1.5), (43.8, -345.2, 1.4))): N.heap(s, x, y, r, r * .5, 80 + i, (N.LIME, shade(N.LIME, .86), N.CONC), boards=1, base=N.LIME)
    s.emit()
    s = Shape("Lip_Fence", 40); pc = (.46, .46, .44, 1); ths = [-2.30 + .15 * i for i in range(11)]; Q = [(CX + 42.5 * math.cos(t), CY + 42.5 * math.sin(t)) for t in ths]
    for i, (x, y) in enumerate(Q): s.tube([(x, y, -.3), (x, y, 1.80)], .030, pc, 9); s.lathe([(.036, 0), (.036, .02), (.018, .04), (0, .045)], pc, 9, 'z', (x, y, 1.78)); s.lathe([(.13, -.1), (.12, .05), (.05, .08)], N.CONC2, 9, 'z', (x, y, 0))
    for i, (a, b) in enumerate(zip(Q, Q[1:])):
        for j, z in enumerate((.45, 1.05, 1.70)):
            if i in (3, 7): e = a if j % 2 else b; o = b if j % 2 else a; s.tube([(*e, z), (lerp(e[0], o[0], .12), lerp(e[1], o[1], .12), z * .55), (lerp(e[0], o[0], .28), lerp(e[1], o[1], .28) - .2, .05), (lerp(e[0], o[0], .42), lerp(e[1], o[1], .42) - .1, .03)], .007, pc, 5)
            else: N.wire(s, (*a, z), (*b, z), .05 + .05 * ((i + j) % 3), .007, pc, 8)
    s.emit()


def streets():
    s = Shape("Houston_Street", 40); N.street(s, -106, 160, -398.5, -390.5, 'x', 4, void, gz); s.emit(); s = Shape("Side_Street", 40); N.street(s, 25.5, 33.5, -390.2, -341, 'y', 6, void, gz); N.street(s, 25.5, 33.5, -418, -398.8, 'y', 7, void, gz); s.emit(); s = Shape("Walks", 40)
    for a, b in ((-106, 23.6), (35.4, 160)):
        for y in (-390.4, -400.1): N.street(s, a, b, y, y + 1.5, 'x', int(a + y) % 90, void, gz, (.58, .56, .51, 1), 1.6, 1, .16, 2.)
    for x in (24., 33.6): N.street(s, x, x + 1.4, -388.8, -346, 'y', int(x), void, gz, (.58, .56, .51, 1), 1.6, 1, .16, 2.)
    s.emit(); s = Shape("Street_Scree", 40); N.scree(s, lambda x, y: void(x, y) > .6 and not (36.3 < x < 44.5 and -378.6 < y < -369.5) and not (45.2 < x < 57.4 and -388.2 < y < -376.6) and not (11. < x < 18 and -344 < y < -337), (-30, 92, -412, -342), 1500, 9, (N.BRICK, N.CONC, N.CONC2, N.LIME, N.BRICK2), gz, (.05, .42)); s.emit()
    g = random.Random(2); s = Shape("Street_Poles", 40); Q = [(-40., (.5, -.6)), (-13., (-1.6, .4)), (19.2, (.3, .8)), (44.6, (2.0, .3)), (74., (-.6, .9)), (100., (.8, -.3))]; Kn = [N.pole(s, x, -389.6, 0, 8.6, l, 90 + g.uniform(-12, 12), arms=1 + i % 2) for i, (x, l) in enumerate(Q)]
    for i in range(len(Kn) - 1):
        for j in range(4):
            a, b = Kn[i][j], Kn[i + 1][j]
            if (i * 3 + j) % 5 == 2: d = (lerp(a[0], b[0], .5), a[1] + 1.2, .1); N.wire(s, a, (lerp(a[0], b[0], .22), a[1] + .5, .12), .3, end=d)
            else: N.wire(s, a, b, .7 + .3 * (j % 2))
    s.emit(); s = Shape("Dead_Trees", 40)
    for i, (x, y, h) in enumerate(((-20, -366, 8.5), (2, -389.2, 7.5), (20.6, -360.5, 7), (64.5, -362.5, 8.5), (73, -386.2, 7), (36.4, -389.0, 6.4), (88, -371, 9), (-38, -352, 9), (-34, -404, 8), (22, -404, 7.5), (46.8, -404.5, 7), (74, -347, 9), (-20, -270, 9), (44, -256, 8.5))): N.dead_tree(s, x, y, gz(x, y), h, 10 + i, lean=(g.uniform(-1, 1), g.uniform(-1, 1)))
    s.emit(); s = Shape("Weeds", 40); N.grass(s, lambda x, y: void(x, y) > 1 and not (36.3 < x < 44.5 and -378.6 < y < -369.5) and not (50.4 < x < 54.6 and -383.8 < y < -376.8), (-24, 86, -404, -343), 1500, 4, gz); s.emit()
    s = Shape("Stagnant_Pool", 40); px, py = 34.9, -375.6; f = lambda x, y: -(math.hypot((x - px) / 1.15, (y - py) / 1.9) - 1 + .35 * (noise(x * 1.6, y * 1.6, 3) - .5)); N.land(s, px - 1.7, px + 1.7, py - 2.5, py + 2.5, .12, lambda x, y: .022, lambda x, y: (.20, .17, .14, 1), f, at=-.16)
    def film(x, y): t = (noise(x * 1.9, y * 1.3, 8) * 2.2 + .5 * noise(x * 4, y * 4, 9)) % 1.; L = ((.10, .12, .16, 1), (.16, .14, .24, 1), (.30, .18, .30, 1), (.34, .28, .18, 1), (.14, .28, .26, 1), (.10, .16, .26, 1), (.10, .12, .16, 1)); i = int(t * 6); return N.lerp4(L[i], L[i + 1], t * 6 - i)
    N.land(s, px - 1.7, px + 1.7, py - 2.5, py + 2.5, .08, lambda x, y: .034, film, f); s.emit()


def frames(s, x, y, w, d, n, seed, h=3.6, bays=(3, 3), detail=1):
    """an empty concrete frame: floors on columns, a corner gone, bars out of the breaks"""
    g = random.Random(seed); z0 = gz(x, y) - .5; col = shade(N.CONC, g.uniform(.82, 1.08)); cut = g.choice((-1, 1)), g.choice((-1, 1))
    for k in range(n + 1):
        z = z0 + h * k; e = smooth(n * .35, n, k) * .55; a, b = w / 2, d / 2; sx, sy = cut; O = [(-a, -b), (a, -b), (a, b), (-a, b)]; q = [(-sx * a, -sy * b), (sx * a, -sy * b), (sx * a, sy * b * (1 - 2 * e)), (sx * a * (1 - .9 * e), sy * b * (1 - 1.6 * e)), (sx * a * (1 - 1.5 * e), sy * b * (1 - .5 * e)), (sx * a * (1 - 2 * e), sy * b), (-sx * a, sy * b)] if e > .03 else O
        if sx * sy < 0 and e > .03: q = q[::-1]
        if k: s.prism([(x + u, y + v) for u, v in q], .28, shade(col, g.uniform(.9, 1.1)), 'z', (0, 0, z))
        if k == n: break
        for i in range(bays[0] + 1):
            for j in range(bays[1] + 1):
                u, v = lerp(-a + .3, a - .3, i / bays[0]), lerp(-b + .3, b - .3, j / bays[1]); e2 = smooth(n * .35, n, k + 1) * .55; gone = u * sx > a * (1 - 2 * e2) and v * sy > b * (1 - 2 * e2) and e2 > .03; H = h if not gone else h * g.uniform(.2, .7); s.box((x + u, y + v, z + H / 2), (.46, .46, H), shade(col, g.uniform(.86, 1.05)), ch=0)
                if gone and detail: N.rebar(s, x + u, y + v, z + H, seed * 7 + i * 5 + j, 4, .16, 1.1, .018)
        for i in range(bays[0]):                             # some bays still have their wall
            for v in (-b + .1, b - .1):
                if g.random() < .28 and not (v * cut[1] > 0 and k >= n * .5): u = lerp(-a, a, (i + .5) / bays[0]); ww = w / bays[0] - .5; s.box((x + u, y + v, z + .75), (ww, .2, 1.3), shade(N.BRICK2, g.uniform(.7, 1)), ch=0); s.box((x + u, y + v, z + h - .35), (ww, .2, .45), shade(N.BRICK2, .8), ch=0)


def town():
    """roofless shells on their lots, both sides of Houston Street and round the void, and the fractured skyline behind them"""
    B = N.BRICK; B2 = N.BRICK2; CO = N.CONC; L = [
        ("Shell_S0", -45, -413, 12, 11.5, 8.0, B2, 'N'), ("Shell_S1", -30, -412, 10, 10.5, 4.6, CO, 'N'), ("Shell_S2", -17, -414, 14, 12.6, 10.5, B, 'N'), ("Shell_S3", -1, -412, 11, 10.5, 5.6, B2, 'N'), ("Shell_S4", 11.5, -412.5, 11.5, 11, 9.4, B, 'N'), ("Shell_S5", 36.5, -412.5, 11, 11, 6.6, B, 'N'), ("Shell_S6", 49.5, -411.6, 10, 10, 4.4, CO, 'N'), ("Shell_S7", 61.5, -413, 13, 11.5, 10.2, B2, 'N'), ("Shell_S8", 77, -412, 12, 10.5, 5.8, B, 'N'), ("Shell_S9", 92, -412.5, 12, 11, 8.4, CO, 'N'),
        ("Shell_N0", -44, -387.6, 13, 12, 5.0, B, 'S'), ("Shell_N1", -28, -387.6, 13, 13, 9.8, CO, 'S'), ("Shell_N2", -12, -387.6, 13, 12, 6.8, B2, 'S'), ("Shell_N4", 62, -387.4, 11.5, 11, 7.2, B, 'SW'), ("Shell_N5", 76.5, -387.6, 12.5, 13, 9.6, B2, 'S'), ("Shell_N6", 92, -387.6, 11, 11, 5.2, CO, 'S'),
        ("Shell_M0", -6, -367, 11, 9, 6.2, B, 'E'), ("Shell_M1", 7.5, -366, 11, 8.2, 4.4, B2, 'E'), ("Shell_M2", 66.5, -371, 11, 10, 8.4, CO, 'W'), ("Shell_M3", 81, -370, 11, 11, 6.2, B, 'W'), ("Shell_M4", -24, -350, 12, 11, 7.6, B2, 'E'),
        ("Shell_E0", 66, -343, 12, 10, 7.4, B, 'W'), ("Shell_E1", 82, -340, 12, 12, 10., CO, 'W'), ("Shell_E2", 57, -318, 11.5, 11, 6., B2, 'W'), ("Shell_E3", 57.5, -299, 12, 12, 9.4, B, 'W'), ("Shell_E4", 54, -281, 12, 11, 5.4, CO, 'W'),
        ("Shell_F0", 27, -262, 12, 10, 7.6, B, 'S'), ("Shell_F1", 9.5, -256, 14, 11, 12.4, B2, 'S'), ("Shell_F2", -7.5, -258, 12, 10, 8.4, CO, 'S'), ("Shell_F3", -28, -268, 13, 11, 6.4, B, 'E'), ("Shell_W0", -47, -290, 13, 12, 9.8, B2, 'E'), ("Shell_W1", -46, -310, 12, 12, 5.8, B, 'E'), ("Shell_W2", -47, -331, 13, 12, 8.2, CO, 'E')]
    for i, (n, x, y, w, d, H, c, f) in enumerate(L):
        far = math.hypot(x + w / 2 - 44, y + d / 2 + 380) > 52; N.ruin(n, x, y, w, d, H, 100 + i * 3, c, fronts=f, detail=0 if far else 1, fill=2 if far else 3, shop=i % 2 == 0 and y < -375, z=0.)
    g = random.Random(31); s = Shape("Skyline_Frames", 40)
    for i, (x, y, w, d, n) in enumerate(((-4, -216, 18, 14, 6), (30, -210, 16, 14, 9), (60, -222, 20, 14, 5), (-36, -222, 16, 14, 8), (92, -236, 18, 16, 7), (-74, -250, 18, 16, 6), (-84, -300, 16, 18, 9), (-90, -350, 16, 16, 5), (112, -290, 18, 18, 8), (122, -336, 16, 18, 6), (-82, -396, 16, 14, 7), (128, -384, 18, 16, 9), (14, -176, 22, 16, 11), (72, -182, 18, 16, 8), (-64, -190, 20, 16, 10), (132, -430, 18, 14, 5), (-96, -436, 16, 14, 6))): frames(s, x, y, w, d, n, 300 + i, 3.6, (3, 3), 0)
    s.emit(); s = Shape("Skyline_Far", 40)
    for i in range(44):
        a = i * 2 * math.pi / 44 + g.uniform(-.05, .05); r = g.uniform(205, 262); x, y = 30 + r * math.cos(a), -360 + r * math.sin(a); w, d, h = g.uniform(12, 24), g.uniform(12, 20), g.uniform(8, 38) * (.55 if math.sin(a) < -.5 else 1.); T = N.tops(0, w, h, h * .55, 500 + i, tooth=w / 6, rough=h * .3); z = gz(x, y) - 2; col = shade((.50, .48, .48, 1), g.uniform(.78, 1.1)); O = [(-w / 2, 0), (w / 2, 0)]
        for u0, u1, t in reversed(T): O += [(u1 - w / 2, t), (u0 - w / 2, t)]
        with s.at((x, y, z), math.degrees(a) - 90):
            s.prism(O, d, col, 'y')
            for k in range(int(h * .5 / 3.6)):
                for j in range(4): s.box((lerp(-w / 2, w / 2, (j + .5) / 4), d / 2 + .01, 2.4 + 3.6 * k), (w / 8, .12, 1.7), shade(col, .55), ch=0); s.box((lerp(-w / 2, w / 2, (j + .5) / 4), -d / 2 - .01, 2.4 + 3.6 * k), (w / 8, .12, 1.7), shade(col, .55), ch=0)
    s.emit()
    N.overpass("Overpass_West", -104., 43., -352., 9., 5.9, [-96 + 17 * i for i in range(8)] + [37.5], (False, True), seed=3); N.overpass("Overpass_East", 62.5, 158., -352., 9., 5.9, [67.5 + 17 * i for i in range(6)], (True, False), seed=4)
    s = Shape("Overpass_Fallen", 40); N.tipped(s, (47.6, -351.5, .6), 11.5, 8.6, .9, 4, 38, (.52, .50, .46, 1), 5); N.tipped(s, (57.4, -353, -4.6), 9., 8.2, .9, -8, -52, (.48, .46, .43, 1), 6); s.emit()


def bayou_side():
    s = Shape("Bayou_Water", 40); X = [NEAR[0] + 6 + i * 6.35 for i in range(41)]; [s.add([(a, bayou(a) - 7.4, -1.15), (b, bayou(b) - 7.4, -1.15), (b, bayou(b) + 7.4, -1.15), (a, bayou(a) + 7.4, -1.15)], [[0, 1, 2, 3]], shade((.12, .14, .12, 1), .9 + .2 * noise(a, 0, 1)), closed=False) for a, b in zip(X, X[1:])]; s.emit()
    s = Shape("Bayou_Cypresses", 40); g = random.Random(12); M = Shape("Bayou_Trestle", 40)
    for i in range(19):
        x = -66 + i * 9.4 + g.uniform(-2.5, 2.5); k = g.choice((-1, 1)); y = bayou(x) + k * g.uniform(5.2, 8.4)
        if k > 0 and y > -416.5: y = bayou(x) - 6.5
        V.cypress(s, x, y, gz(x, y), g.uniform(10, 16), g.uniform(.34, .5), 20 + i, 6, 5, 1)
    s.emit(); s = Shape("Bayou_Reeds", 40)
    for i in range(70): x = g.uniform(-60, 120); k = g.choice((-1, 1)); y = bayou(x) + k * g.uniform(5.6, 7.6); V.reed_clump(s, x, y, gz(x, y), g.uniform(1., 1.9), .4, i, 9)
    s.emit(); ty = -438.; T = (.30, .24, .20, 1)                  # the railway behind it on its trestle
    for i in range(34):
        x = -102 + i * 7.9; zg = gz(x, ty); [M.bar((x, ty + o * 2.0, zg - .5), (x, ty + o * .8, 4.0), .32, .32, T) for o in (-1, -.33, .33, 1)]; M.box((x, ty, 4.15), (.36, 4.4, .36), T, ch=0); M.bar((x + .2, ty - 2., zg + .6), (x + .2, ty + 1.4, 3.6), .08, .24, T); M.bar((x - .2, ty + 2., zg + .6), (x - .2, ty - 1.4, 3.6), .08, .24, T)
    for o in (-1, 1): M.box((26, ty + o * 1.1, 4.52), (264, .34, .40), T, ch=0); M.box((26, ty + o * .72, 4.98), (264, .07, .15), N.RUST, ch=0)
    for i in range(210): M.box((-105 + i * 1.256, ty, 4.80), (.24, 2.7, .18), shade(T, g.uniform(.8, 1.2)), ch=0)
    M.emit(); s = Shape("Treeline_South", 50); V.wood_edge(s, (190., -462.), (-140., -458.), 12., 14., gz, 5, fine=False, gap=2.2); s.emit()
    for n_, p, q, sd in (("Treeline_West", (-178., -470.), (-170., -250.), 6), ("Treeline_East", (222., -240.), (226., -470.), 7)): s = Shape(n_, 50); V.wood_edge(s, p, q, 11., 12., gz, sd, fine=False, gap=2.8); s.emit()


SX0, SX1, SY0, SY1, WF = 36.6, 44.2, -378.3, -369.75, 43.85      # the gutted shop; WF: the face she writes on


def shop():
    """the gutted shell: the chalk wall (east), a broken north wall, a south wall with its window and the doorway onto nothing, the west wall in a
    heap; the checker floor; what is left of the hat trade; Joanna's place"""
    B, B2 = N.BRICK, N.BRICK2; s = Shape("Chalked_Wall", 34); E = [(0, .6, 3.35), (.6, 1.5, 3.65), (1.5, 2.7, 3.50), (2.7, 4.3, 3.30), (4.3, 5.5, 3.45), (5.5, 6.9, 3.20), (6.9, 7.7, 3.05), (7.7, 8.55, 2.90)]
    N.broken_wall(s, (SX1, SY0), (SX1, SY1), SX1 - WF, E, B, seed=3); N.rebar(s, 44.02, -373.2, 3.25, 5, 5, .5, .55); s.done = set()
    with W.on_wall(s, 'E', WF):                                # plaster, sound where the verses are, gone at its edges
        u0, u1 = -SY1, -SY0; bare = [(u0 + .18, .5, .30, .7), (u0 + .1, 2.3, .22, .5), (u1 - .5, 2.55, .62, .55), (u1 - .3, .55, .34, .5), (372.85, .18, .8, .17), (375.9, 2.84, .7, .20), (376.4, .9, .26, .34)]
        skin(s, u0 + .02, u1 - .3, 0., 2.88, [], bare, col=PLASTER, t=.007, cell=.07, seed=4)
    s.emit(); h = Shape("Chalk_Haze_Wall", 40)
    with W.on_wall(h, 'E', WF - .0075):                        # the film of rubbed chalk where she writes
        g = random.Random(3)
        for i in range(46): u, z = 374.0 + g.gauss(0, .5), 1.7 + g.gauss(0, .38); r = g.uniform(.05, .16); q = [(u + r * k * (1 + .5 * g.random()) * math.cos(a), z + r * .5 * (1 + .5 * g.random()) * math.sin(a)) for k, a in ((1, t * .785) for t in range(8))]; h.add([(a, -.0006 - .00002 * i, b) for a, b in q], [list(range(8))], shade(PLASTER, 1.02 + .05 * g.random()), closed=False)
    h.emit()
    s = Shape("Shop_Wall_N", 34); N.broken_wall(s, (SX1, SY1), (SX0, SY1), .30, [(0, .35, 2.9), (.35, 1.1, 2.6), (1.1, 1.7, 2.1), (1.7, 2.3, 1.65), (2.3, 3.0, 1.2), (3.0, 4.4, 1.05), (4.4, 5.6, .75), (5.6, 6.6, .90), (6.6, 7.6, .45)], B2, seed=5); s.emit()
    s = Shape("Shop_Wall_S", 34); N.broken_wall(s, (SX0, SY0), (SX1, SY0), .30, [(0, .6, .7), (.6, 1.3, 1.5), (1.3, 1.9, 2.85), (1.9, 3.1, 2.95), (3.1, 4.9, 2.80), (4.9, 5.6, 3.1), (5.6, 7.6, 3.5)], B, [(2., 3., 1.0, 2.2), (3.66, 4.74, 0., 2.2)], trim=(.60, .55, .47, 1), seed=7); s.done = set()
    with W.on_wall(s, 'S', SY0 + .30): skin(s, -43.84, -37.9, .0, 2.7, [(-39.62, -38.58, .98, 2.36), (-41.36, -40.24, -.1, 2.36)], [(-43.4, 2.5, .6, .4), (-42.1, .2, .7, .3), (-38.0, 1.6, .5, .9), (-39.9, 2.66, .8, .20), (-40.0, .5, .24, .5)], col=shade(PLASTER, .95), t=.016, cell=.08, seed=6)
    s.emit(); s = Shape("Shop_Window_Frame", 40); q = (.34, .30, .24, 1); R.frame(s, 38.6, 39.6, 1.0, 2.2, SY0 + .06, SY0 + .22, .05, q); s.box((39.1, SY0 + .14, 1.62), (.90, .05, .05), q, ch=.004); s.box((38.92, SY0 + .14, 1.30), (.04, .04, .58), q, ch=.004)
    for i, t in enumerate(([(38.66, 1.06), (38.90, 1.06), (38.90, 1.20), (38.80, 1.34), (38.66, 1.52)], [(39.54, 1.06), (39.54, 1.42), (39.44, 1.24), (39.30, 1.06)], [(39.54, 2.14), (39.34, 2.14), (39.46, 1.94), (39.54, 1.78)])): s.add([(u, SY0 + .14, z) for u, z in t], [list(range(len(t)))], (.52, .62, .64, 1), closed=False)
    s.emit(); s = Shape("Shop_Wall_W_Fallen", 34); N.broken_wall(s, (SX0, SY1), (SX0, SY0), .30, [(0, .9, .6), (.9, 2.2, .35), (2.2, 4.0, .22), (4.0, 5.6, .40), (5.6, 7.2, .28), (7.2, 8.55, .65)], B, seed=9)
    for i, (x, y, r, k) in enumerate(((35.7, -377.3, .95, (1., 1.)), (37.5, -370.9, .8, (1., .8)), (35.6, -371.9, .8, (.7, 1.1)))): N.heap(s, x, y, r, r * .42, 20 + i, (B, B2, N.CONC), k=k, size=(.10, .34))
    s.emit()
    s = Shape("Shop_Floor", 40); s.box((40.35, -374.03, -.13), (7.1, 8.1, .28), (.42, .39, .35, 1), ch=0); g = random.Random(4); n = .60
    for i in range(12):
        for j in range(13):
            x, y = 36.95 + n * (i + .5) - .3, -377.98 + n * (j + .5); k = noise(i * .55, j * .55, 6)
            w = min(n, WF - .005 - x + .3); x += (w - n) / 2
            if w < .05 or k > (.70 if i > 2 else .56): continue
            loose = k > .60 and w > .5; s.box((x, y, .015 + (.006 if loose else 0.)), (w - .010, n - .010, .018), shade(TILE_A if (i + j) % 2 == 0 else TILE_B, g.uniform(.80, 1.06)), ch=.003, yaw=g.uniform(-4, 4) if loose else g.uniform(-.3, .3), pitch=g.uniform(-2.4, 2.4) if loose else 0.)
    s.emit(); s = Shape("Shop_Rubble", 40); N.scree(s, lambda x, y: not (40.9 < x < 43.8 and -377 < y < -374.3), (37, 43.6, -377.8, -370.2), 150, 12, (B, N.CONC, PLASTER, B2), lambda x, y: .02, (.03, .18)); N.scree(s, lambda x, y: True, (43.55, 43.8, -377., -370.3), 40, 13, (PLASTER, B), lambda x, y: .02, (.02, .09))
    for i in range(60): x, y = g.uniform(37.2, 43.2), g.uniform(-377.6, -370.4); r = g.uniform(.02, .07); s.add([(x + r * math.cos(a), y + r * math.sin(a) * .7, .024 + .010 * g.random()) for a in (g.uniform(0, 2), g.uniform(2.1, 4), g.uniform(4.2, 6.1))], [[0, 1, 2]], (.56, .68, .70, 1), closed=False)
    with s.at((38.3, -371.5, .10), 24, 3, -5): s.prism([(-.9, -.5), (.7, -.62), (.95, .1), (.5, .58), (-.6, .5)], .13, N.CONC, 'z')
    with s.at((42.75, -371.3, .085), -12, -4, 3): s.prism([(-.5, -.5), (.4, -.62), (.5, .3), (.1, .55), (-.45, .4)], .11, N.CONC2, 'z')
    s.emit()
    # the trade it was: counter with a glass end, block, hats, the stand, spools
    s = Shape("Shop_Counter", 40); c = (.40, .29, .20, 1); cx, cy = 42.55, -377.62; s.box((cx, cy, .49), (1.66, .50, .90), c, ch=.006); s.box((cx, cy, .965), (1.78, .60, .05), shade(c, 1.15), ch=.008); s.box((cx, cy, .08), (1.72, .56, .12), shade(c, .8), ch=.006)
    for i in range(4): R.cupboard_door(s, cx - .80 + .40 * i, cx - .42 + .40 * i, .18, .88, shade(c, (1.05, .96, 1.1, .9)[i]), cy - .25 if 0 else cy, knob=1, seed=i) if 0 else None; u = cx - .61 + .405 * i; s.box((u, cy + .255, .52), (.36, .016, .66), shade(c, (1.08, .97, 1.12, .92)[i]), ch=.005); s.box((u, cy + .266, .52), (.24, .010, .52), shade(c, .86), ch=.004)
    s.lathe([(0, 0), (.10, 0), (.10, .012), (.035, .03), (.03, .10), (.09, .12), (.112, .18), (.106, .26), (.07, .31), (0, .325)], (.62, .48, .32, 1), 22, 'z', (42.05, -377.60, .99)); s.emit()
    def hat(s, x, y, z, yaw, col, tip=(0, 0), k=1.):
        with s.at((x, y, z), yaw, *tip): s.lathe([(.088 * k, .012), (.155 * k, .004), (.165 * k, .012), (.155 * k, .016), (.090 * k, .022), (.090 * k, .050), (.084 * k, .10), (.060 * k, .118), (0, .100)], col, 26); s.lathe([(.092 * k, .024), (.0925 * k, .048)], shade(col, .55), 26)
    s = Shape("Shop_Hats", 40); hat(s, 42.55, -377.58, .99, 20, (.30, .24, .20, 1)); hat(s, 42.98, -377.66, .995, 60, (.46, .40, .30, 1), (4, 0), .95); hat(s, 39.45, -376.9, .03, 40, (.20, .18, .17, 1), (7, -5)); hat(s, 38.35, -374.9, .05, 10, (.44, .22, .18, 1), (-14, 6)); s.emit()
    s = Shape("Shop_Hat_Stand", 40)
    with s.at((38.75, -374.0, .09), 76, 0, 0):
        s.lathe([(.17, -.85), (.16, -.82), (.05, -.78), (.022, -.72), (.020, .55), (.032, .60), (.018, .66), (.018, .80), (.03, .84), (0, .87)], c, 14, 'x')
        for a in (.6, 2.7, 4.5): s.tube([(.62, 0, 0), (.68, .10 * math.cos(a), .10 * math.sin(a)), (.76, .15 * math.cos(a), .15 * math.sin(a))], .011, c, 8)
    s.emit(); s = Shape("Shop_Spools", 40)
    for i, (x, y) in enumerate(((39.0, -374.9), (39.6, -373.1), (41.9, -372.6), (38.3, -376.0), (43.0, -374.0), (39.12, -374.82))):
        with s.at((x, y, .045), i * 47): s.lathe([(0, -.026), (.024, -.026), (.024, -.018), (.015, -.016), (.015, .016), (.024, .018), (.024, .026), (0, .026)], ((.66, .18, .16, 1), (.20, .30, .54, 1), (.78, .68, .34, 1))[i % 3], 14, 'x')
    s.emit()
    # her place: the chunk she sits on and what her pockets yield
    s = Shape("Sitting_Block", 30)
    with s.at((41.4, -376.3, .02), 8): a = [(-.46, -.34), (.30, -.38), (.47, -.20), (.44, .31), (-.22, .36), (-.48, .18)]; s.loft([[(u * k + .01, v * k, z) for u, v in a] for z, k in ((0, 1.02), (.10, 1.05), (.30, .99), (.435, .97), (.45, .93))], N.CONC2)
    N.rebar(s, 40.93, -376.25, .26, 4, 3, .1, .34, .009, (-1, 0, .2)); s.emit(); bt = .47
    s = Shape("Joanna_Satchel", 50); q = (.34, .33, .22, 1); s.loft([[(41.38 + u * k, -375.86 + v * k2, z) for u, v in ((-.16, -.05), (.16, -.05), (.17, .05), (-.17, .05))] for z, k, k2 in ((.022, .9, 1.), (.05, 1.02, 1.3), (.16, 1., 1.1), (.25, .96, .6), (.265, .9, .4))], q); s.box((41.38, -375.795, .19), (.34, .012, .14), shade(q, 1.15), ch=.004); s.tube([(41.22, -375.84, .25), (41.16, -375.66, .12), (41.28, -375.52, .035), (41.55, -375.50, .03), (41.62, -375.68, .10), (41.54, -375.84, .25)], .010, shade(q, .8), 7); s.emit()
    f = Shape("Joanna_Flashlight", 40)
    with f.at((41.28, -376.17, bt + .026), 30, -6): f.lathe([(0, -.09), (.014, -.09), (.016, -.08), (.016, .035), (.024, .055), (.025, .082), (.021, .084)], (.24, .24, .27, 1), 16, 'x'); f.lathe([(0, .0825), (.021, .0825)], (.98, .88, .62, 1), 16, 'x')
    f.emit(); s = Shape("Joanna_Chalk", 40); [s.rod((41.50 + a, -376.42 + b, bt + .007), (41.50 + a + .03 * math.cos(c_), -376.42 + b + .03 * math.sin(c_), bt + .007), .0055, (.90, .89, .84, 1), 9) for a, b, c_ in ((0, 0, .4), (.07, .06, 1.9), (.12, -.05, 2.6))]; s.emit()
    s = Shape("Joanna_Charcoal", 40); s.add([(41.63 + .09 * r * math.cos(a), -376.43 + .13 * r * math.sin(a), bt + .001) for a, r in ((t * .698, .7 + .3 * noise(t, 0, 3)) for t in range(9))], [list(range(9))], (.30, .30, .30, 1), closed=False); s.rod((41.60, -376.48, bt + .011), (41.635, -376.37, bt + .011), .009, (.07, .07, .07, 1), 8, .007); s.rod((41.665, -376.35, bt + .009), (41.69, -376.335, bt + .009), .008, (.08, .08, .08, 1), 8); s.emit()
    s = Shape("Joanna_Lipstick", 40)
    with s.at((41.30, -376.02, bt + .010), 70): s.lathe([(0, -.03), (.009, -.03), (.009, .005), (.0075, .006), (.0075, .018), (.0055, .018), (.005, .032), (0, .034)], [(.20, .18, .18, 1)] * 2 + [(.70, .58, .28, 1)] * 2 + [(.64, .10, .16, 1)] * 3, 12, 'x')
    s.emit(); s = Shape("Chalk_Tin", 40); s.lathe([(0, 0), (.055, 0), (.055, .075), (.050, .075), (.050, .01), (0, .01)], (.50, .46, .42, 1), 20, 'z', (43.60, -374.55, .024)); [s.rod((43.60 + a, -374.55 + b, .035), (43.60 + a * 1.8, -374.55 + b * 1.7, .115), .006, (.90, .89, .84, 1), 8) for a, b in ((.014, .01), (-.018, .012), (.0, -.02))]; s.emit()
    s = Shape("Receipt_Chip", 40)                              # "a chip the size of a quarter", the folded paper behind it
    with W.on_wall(s, 'E', WF): s.add([(375.35 + .034 * (1 + .25 * noise(t, 1, 5)) * math.cos(t * .785), -.0078, 1.33 + .034 * (1 + .25 * noise(t, 2, 5)) * math.sin(t * .785)) for t in range(8)], [list(range(8))], (.30, .25, .20, 1), closed=False); s.box((375.352, -.010, 1.332), (.030, .004, .040), (.86, .76, .50, 1), ch=0, roll=0); s.box((375.356, -.0125, 1.334), (.022, .002, .034), (.92, .83, .58, 1), ch=0)
    s.emit()


def adelphia():
    """what is left of the Adelphia's Building: a corner of brick three floors up, its steel, the kitchen beam that bends down over the shop"""
    s = Shape("Adelphia_Walls", 34); B = (.50, .30, .22, 1); x0, x1, y0, y1 = 35.6, 46.4, -368.2, -359.6; T = (.64, .58, .48, 1); W3 = lambda a, b: [(c - .5, c + .5, .9 + 3.5 * f, 2.5 + 3.5 * f) for f in range(3) for c in (a, b)]
    N.broken_wall(s, (x1, y0), (x1, y1), .4, [(0, .9, .6), (.9, 2.0, 1.4), (2.0, 3.2, 3.0), (3.2, 4.4, 5.2), (4.4, 5.6, 8.0), (5.6, 7.2, 10.6), (7.2, 8.6, 11.3)], B, W3(3.9, 6.6), trim=T, seed=11); N.broken_wall(s, (x1, y1), (x0, y1), .4, [(0, 1.6, 11.3), (1.6, 3.0, 9.9), (3.0, 4.2, 7.2), (4.2, 5.4, 4.6), (5.4, 7.0, 2.6), (7.0, 8.8, 1.3), (8.8, 10.8, .8)], B, W3(2.1, 4.9), trim=T, seed=12)
    N.broken_wall(s, (x0, y1), (x0, y0), .4, [(0, 2., .7), (2., 4.4, .45), (4.4, 6.6, .9), (6.6, 8.6, .5)], B, seed=13); N.broken_wall(s, (x0, y0), (x1, y0), .4, [(0, 2.2, .55), (2.2, 3.6, .35), (3.6, 6.4, .25), (6.4, 9., .5), (9., 10.8, .7)], B, seed=14)
    for k in (1, 2): z = 3.5 * k; a, b = (4.6, 3.6) if k == 1 else (3.1, 2.6); s.prism([(x1 - .4, y1 - .4), (x1 - .4 - a, y1 - .4), (x1 - .4 - a * .8, y1 - .4 - b * .5), (x1 - .4 - a * .4, y1 - .4 - b * .7), (x1 - .4 - .3, y1 - .4 - b)], .26, N.CONC, 'z', (0, 0, z)); [N.rebar(s, x1 - .4 - a * .85 + .3 * i, y1 - .4 - b * .45 - .1 * i, z, 30 + i + k, 3, .2, .8, .011, (-.5, -.7, -.2)) for i in range(5)]
    s.box(((x0 + x1) / 2, (y0 + y1) / 2, .01), (x1 - x0 - .8, y1 - y0 - .8, .16), shade(N.CONC, .8), ch=0)
    for i, (x, y, r) in enumerate(((43.6, -362.6, 1.9), (38.2, -363.4, 1.5), (42.6, -366.3, 1.1))): N.heap(s, x, y, r, r * .55, 40 + i, (B, N.CONC, T), z=.05)
    s.emit(); s = Shape("Adelphia_Steel", 34); C_ = ((39.6, -364.6, 7.6), (43.2, -364.6, 10.4), (39.6, -361.2, 4.6), (43.2, -361.2, 10.9))
    for i, (x, y, h) in enumerate(C_): N.girder(s, (x, y, -.3), (x + (.5 if i == 2 else 0), y, h), .30, .30, .024)
    for a, b in (((39.6, -364.6, 3.3), (43.2, -364.6, 3.3)), ((43.2, -364.6, 3.3), (43.2, -361.2, 3.3)), ((43.2, -364.6, 6.9), (43.2, -361.2, 6.9)), ((39.6, -364.6, 6.9), (43.2, -364.6, 6.9)), ((39.6, -361.2, 3.3), (43.2, -361.2, 3.3)), ((43.2, -361.2, 10.4), (43.2, -364.6, 10.2)), ((43.2, -364.6, 10.2), (41.4, -364.9, 9.3))): N.girder(s, a, b, .34, .20)
    s.emit()
    b = Shape("I_Beam", 34); z = 3.06; h, w = .32, .22         # top 3.22: the crow's perch, ten feet over the shop floor
    N.girder(b, (40.5, -364.45, 3.06), (40.5, -375.3, z), h, w); N.girder(b, (40.5, -375.3, z), (40.56, -376.2, z - .34), h, w, roll=7); N.rebar(b, 40.5, -376.2, z - .36, 3, 3, .08, .3, .010, (0, -1, -.3))
    N.girder(b, (40.5, -375.05, -.2), (40.5, -375.05, z - h / 2), .20, .20, .018); b.box((40.5, -375.05, z - h / 2 - .012), (.34, .34, .024), N.RUST, ch=.003); b.box((40.5, -375.05, .035), (.42, .42, .05), N.RUST, ch=.004); b.emit()
    s = Shape("Jutting_Beam", 34); N.girder(s, (37.9, -359.1, -1.), (34.7, -357.0, 3.4), .34, .22, roll=20); N.girder(s, (34.7, -357.0, 3.4), (34.2, -356.1, 3.9), .34, .22, roll=34); N.heap(s, 37.6, -358.8, 1.0, .4, 51, (B, N.CONC)); s.emit()


def archway():
    """the Old Armory, or maybe the library: a crumbling archway on the side street, and the stacks inside"""
    S = (.62, .56, .46, 1); x0, x1, y0, y1 = 5., 22.6, -386., -369.5; s = Shape("Armory_Walls", 34); A = (-(-377.8), 3.4, 0., 2.7, 1.7)
    N.broken_wall(s, (x0, y0), (x1, y0), .6, N.tops(0, x1 - x0, 7.5, 2., 61, keep=[(x1 - x0, .9)]), S, [(c - .6, c + .6, 1.2, 4.) for c in (3., 7., 11.)], trim=shade(S, 1.1), seed=61); N.broken_wall(s, (x1, y1), (x0, y1), .6, N.tops(0, x1 - x0, 7., 1., 62, keep=[(0, .8)]), S, [(c - .6, c + .6, 1.2, 4.) for c in (3., 7., 11.)], trim=shade(S, 1.1), seed=62); N.broken_wall(s, (x0, y1), (x0, y0), .6, N.tops(0, y1 - y0, 6.5, .8, 63), S, seed=63)
    N.broken_wall(s, (x1, y0), (x1, y0 + 5.2), .7, N.tops(0, 5.2, 7.4, 5.6, 64, keep=[(5.2, .85)]), S, [(1.6, 2.8, 1.2, 3.6)], trim=shade(S, 1.1), seed=64); N.broken_wall(s, (x1, y0 + 11.2), (x1, y1), .7, N.tops(0, y1 - y0 - 11.2, 6.2, 1., 65, keep=[(0, .9)]), S, seed=65)
    s.emit(); s = Shape("Armory_Archway", 34); ya, yb = y0 + 5.2, y0 + 11.2; u, wd, sp = (ya + yb) / 2, 3.4, 2.9; r, ro = wd / 2, wd / 2 + .62; g = random.Random(5)
    for k in (-1, 1):
        q = r + .62
        for j in range(5): s.box((x1 - .35, u + k * (r + .31), .29 + .58 * j), (.86, .62, .565), shade(S, g.uniform(.9, 1.15)), ch=.02)
        s.box((x1 - .35, u + k * (r + .31), sp + .04), (.98, .80, .16), shade(S, 1.18), ch=.02); y = u + k * (q + (3. - q) / 2); s.box((x1 - .35, y, 2.6 if k < 0 else 2.1), (.7, 3. - q + .02, 5.4 if k < 0 else 4.6), S, ch=0)
    n = 13
    for i in range(n):                                        # the ring of wedges; two are out, one hangs low
        a0, a1 = math.pi * i / n + .008, math.pi * (i + 1) / n - .008
        if i in (8,): continue
        d = .10 if i == 7 else 0.; o = [(u - r * math.cos(a), sp + .12 + r * math.sin(a)) for a in (a0, a1)] + [(u - ro * math.cos(a), sp + .12 + ro * math.sin(a)) for a in (a1, a0)]; s.prism([(p, q - d) for p, q in o][::-1], .88, shade(S, g.uniform(.9, 1.16)), 'x', (x1 - .35, 0, 0))
    O = [(u - 3.0, 5.3)] + [(u - ro * math.cos(math.pi * i / n), sp + .12 + ro * math.sin(math.pi * i / n)) for i in range(1, 8)]; O = [(u - ro, sp + .1)] + O[1:] + [(u + .35, 5.9), (u - .4, 6.3), (u - 1.1, 6.05), (u - 1.6, 6.6), (u - 2.3, 6.5), (u - ro, 6.9)]; s.prism(O[::-1], .7, S, 'x', (x1 - .35, 0, 0)); N.heap(s, x1 + .6, u + 1.5, 1.2, .55, 66, (S, shade(S, .8), N.CONC), size=(.2, .6)); s.emit()
    s = Shape("Armory_Floor", 40); s.box(((x0 + x1) / 2, (y0 + y1) / 2, .0), (x1 - x0 - 1.2, y1 - y0 - 1.2, .14), shade(N.CONC, .78), ch=0); [N.heap(s, x, y, r_, r_ * .45, 70 + i, (S, N.BRICK, N.CONC), z=.05) for i, (x, y, r_) in enumerate(((9., -382., 2.2), (13.5, -372.4, 1.9), (18.2, -383.2, 1.6), (8., -373.6, 1.6)))]; s.emit()
    s = Shape("Library_Stacks", 40); SP = ((.40, .18, .15, 1), (.20, .28, .34, 1), (.52, .42, .26, 1), (.24, .32, .24, 1), (.34, .26, .36, 1), (.60, .54, .44, 1))
    for i, (x, y, yaw, tip) in enumerate(((17.6, -374.8, 90, 0), (17.6, -380.9, 90, 9), (14.2, -378.2, 74, -64), (11.2, -376., 90, 13))):
        with s.at((x, y, .07 if abs(tip) < 30 else .42), yaw, 0, tip):
            for k in (-1, 1): s.box((k * .98, 0, 1.05), (.04, .34, 2.1), WOODD, ch=.004)
            for j in range(6):
                s.box((0, 0, .05 + .41 * j), (1.94, .33, .03), WOODD, ch=0); u_ = -.92
                while u_ < .9 and j < 5 and abs(tip) < 30: b_ = g.uniform(.03, .07); hh = g.uniform(.22, .33); (s.box((u_ + b_ / 2, .0, .065 + .41 * j + hh / 2), (b_ - .004, .24, hh), shade(g.choice(SP), g.uniform(.7, 1.1)), ch=0) if g.random() < .55 else None); u_ += b_
    for i in range(120): x, y = g.uniform(9.5, 21), g.uniform(-383, -372); s.box((x, y, .095 + .03 * (i % 3)), (g.uniform(.15, .24), g.uniform(.20, .30), .035), shade(g.choice(SP), g.uniform(.7, 1.1)), yaw=g.uniform(0, 180), pitch=g.uniform(-8, 8), ch=0)
    s.emit()


def bandstand():
    """the collapsed bandstand where she found the dog: eight sides, its roof down on one edge"""
    x, y, r = 40.6, -384.7, 2.75; s = Shape("Bandstand_Base", 34); c, c2 = (.60, .58, .52, 1), (.66, .68, .62, 1); g = random.Random(6); Q = [(math.cos(math.pi / 8 + k * math.pi / 4), math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    s.loft([[(x + a * r * k, y + b * r * k, z) for a, b in Q] for k, z in ((1.02, -.2), (1.02, .08), (.96, .10), (.96, .50))], c); s.loft([[(x + a * r * k, y + b * r * k, z) for a, b in Q] for k, z in ((1.01, .50), (1.02, .52), (1.02, .57), (1.0, .585))], c2)
    for i in range(3): s.box((x, y - r - .02 - .16 - .28 * i, .40 - .17 * i - .2), (1.3, .30, .40 - .02 * i), shade(c, .95), ch=.012) if i < 2 else None
    for i in range(26): u = -r + .22 * (i + .5); h = math.sqrt(max(0, (r * .95) ** 2 - u * u)) * .96; (s.box((x + u * .96, y, .60), (.195, 2 * h, .03), shade((.50, .44, .36, 1), g.uniform(.75, 1.1)), ch=.003) if h > .2 and i not in (9, 15) else None)
    P8 = [(x + a * r * .92, y + b * r * .92) for a, b in Q]
    for k, H in ((0, 2.9), (1, 2.9), (2, 1.3), (3, .7), (5, 1.0), (6, .9), (7, 2.3)):      # turned posts, most of them snapped
        px, py = P8[k]; z = [0, .10, .14, .45, .50, .60, 1.4, 2.3, 2.6, 2.9]; rr = [.075, .075, .05, .062, .045, .055, .045, .04, .06, .06]; prof = [(rr[i], z[i]) for i in range(10) if z[i] <= H]; prof += [(prof[-1][0] * .7, H + .05), (0, H + .12)] if H < 2.8 else [(0, H)]; s.lathe(prof, shade(c2, g.uniform(.9, 1.08)), 12, 'z', (px, py, .61))
    for k in (0, 1, 6): a, b = P8[k], P8[(k + 1) % 8]; U.pickets(s, (lerp(a[0], b[0], .05), lerp(a[1], b[1], .05)), (lerp(a[0], b[0], .95), lerp(a[1], b[1], .95)), .61, .78, c2, .15, .08)
    s.emit(); s = Shape("Bandstand_Roof", 34); R_, H = 3.15, 1.45; rf = (.34, .40, .38, 1)
    # high edge on the two standing posts to the east-north-east, low edge on the ground to the west
    with s.at((x - .35, y - .18, 1.62), 0, -32, 0):
        rim = [(a * R_, b * R_, 0.) for a, b in Q]; top = (0, 0, H)
        for k in range(8):
            if k == 4: continue
            a, b = rim[k], rim[(k + 1) % 8]
            for i in range(6): q = lambda p, t: tuple(lerp(p[m], top[m], t) for m in range(3)); t0, t1 = i / 6, (i + 1) / 6 + .01; l = .03 - .004 * i; v = [q(a, t0), q(b, t0), q(b, t1), q(a, t1)]; s.add([(p[0], p[1], p[2] + (.045 if j < 2 else .012)) for j, p in enumerate(v)] + [(p[0], p[1], p[2] - .01) for p in v], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], shade(rf, g.uniform(.84, 1.12)))
            s.bar((a[0] * .97, a[1] * .97, -.10), (b[0] * .97, b[1] * .97, -.10), .07, .20, c2)
        for k in range(8): a = rim[k]; s.bar((a[0] * .98, a[1] * .98, -.03), (0, 0, H - .04), .06, .09, WOOD)
        s.lathe([(.16, H - .06), (.18, H), (.08, H + .10), (.13, H + .20), (.10, H + .32), (.02, H + .46), (0, H + .62)], c2, 14)
    N.heap(s, x - 2.9, y + .3, .9, .30, 67, (c, c2, WOOD), boards=3); s.emit()
    s = Shape("Lone_Doorway", 34); N.broken_wall(s, (59.2, -370.4), (62.6, -370.4), .36, [(0, .5, 1.4), (.5, 1.0, 2.9), (1.0, 2.6, 3.25), (2.6, 3.0, 2.5), (3.0, 3.4, .9)], N.BRICK2, [(1.15, 2.15, 0., 2.25)], trim=(.60, .55, .47, 1), seed=71); s.box((60.85, -370.62, .07), (1.5, .55, .30), N.CONC, ch=.02)
    with s.at((60.37, -370.12, .03), 74): R.panel_door(s, .96, 2.18, (.30, .40, .40, 1), t=.045, seed=9, chips=24)
    N.heap(s, 62.5, -369.4, .9, .35, 72, (N.BRICK2, N.CONC)); s.emit()

HX0, HX1, HY0, HY1, F0, HH = 50.6, 54.4, -383.5, -377.0, .78, 2.84      # Joanna's house: outside faces, floor top, room height
WT = .12
IX0, IX1, IY0, IY1 = HX0 + WT, HX1 - WT, HY0 + WT, HY1 - WT
DOOR, WIN_S, WIN_W, WIN_E = (51.09, 52.01, 0., 2.08), (53.05, 53.85, .95, 2.20), (-381.63, -380.77, .95, 2.20), (-380.98, -380.02, .95, 2.20)
SALV = ((.60, .52, .40, 1), (.46, .50, .46, 1), (.66, .60, .50, 1), (.50, .38, .28, 1), (.58, .58, .54, 1))


def house():
    neg = lambda h: (-h[1], -h[0], h[2], h[3]); walls = (('S', HY0 + WT, -IX1, -IX0, [neg(DOOR), neg(WIN_S)]), ('W', IX0, IY0, IY1, [WIN_W]), ('E', IX1, -IY1, -IY0, [neg(WIN_E)]))
    oppo = {'S': ('N', HY0, HX0, HX1, [DOOR, WIN_S]), 'W': ('E', HX0, -HY1, -HY0, [neg(WIN_W)]), 'E': ('W', HX1, HY0, HY1, [WIN_E])}; sd = (.58, .64, .58, 1)
    for k, at, a, b, H in walls:
        s = Shape(f"House_Wall_{k}", 34)
        with W.on_wall(s, k, at, F0):
            q = [[(h[0], h[2] - (.02 if h[2] == 0 else 0)), (h[1], h[2] - (.02 if h[2] == 0 else 0)), (h[1], h[3]), (h[0], h[3])] for h in H]; W.holed(s, a - (WT if k == 'S' else 0), b + (WT if k == 'S' else 0), -.18, HH + .06, WT - .02, (.40, .34, .28, 1), q)
            g = random.Random(ord(k)); z = 0.; n = 0                # salvaged boards, each run from another house
            while z < HH - .02:
                c = SALV[(n * 2 + ord(k)) % 5]; e = min(HH, z + g.uniform(.42, .85)); R.boards(s, a, b, z, e, [h for h in H], c, h=.145 if n % 2 else .115, t=.016, seed=n + ord(k), vary=.12, chips=.35, butt=1.5); z = e; n += 1
        kk, a2, u0, u1, H2 = oppo[k]
        with W.on_wall(s, kk, a2, F0): R.boards(s, u0, u1, -.20, HH + .06, H2, sd, h=.15, t=.022, seed=3 + ord(k), vary=.07, chips=.45, butt=3.)
        s.emit()
    s = Shape("House_Wall_N_Patch", 34)                        # the torn end, closed with studs and three sheets that do not match
    for i, (a, b, c) in enumerate(((IX0, 51.90, (.66, .54, .36, 1)), (51.90, 53.10, (.56, .48, .38, 1)), (53.10, IX1, (.72, .62, .44, 1)))):
        s.box(((a + b) / 2, IY1 + .010, F0 + HH / 2 + .02), (b - a - .008, .018, HH + .06), c, ch=.003); g = random.Random(i)
        for j in range(5): z = F0 + .25 + .55 * j; [s.lathe([(0, -.003), (.006, -.002), (.006, 0)], IRN, 7, 'y', (u, IY1, z)) for u in (a + .04, b - .04)]
        for j in range(3): u, z = g.uniform(a + .2, b - .2), F0 + g.uniform(.3, 2.4); s.lathe([(0, -.0012), (g.uniform(.02, .04), -.0012)], shade(c, .72), 12, 'y', (u, IY1 + .0008, z))
    for u in (50.75, 51.30, 51.90, 52.50, 53.10, 53.70, 54.25): s.box((u, IY1 + .065, F0 + HH / 2), (.045, .09, HH + .1), WOOD, ch=.003)
    for u, c in ((51.90, .8), (53.10, .9)): s.box((u, IY1 - .010, F0 + HH / 2), (.07, .018, HH), shade(WOOD, c + .3), ch=.003)
    s.box((52.5, IY1 - .010, F0 + 1.30), (3.52, .016, .07), shade(WOOD, 1.25), ch=.003)
    s.cloth(lambda a, b: (lerp(HX0 + .02, HX1 - .02, a), HY1 + .022 + .022 * math.sin(a * 19 + b * 2) * (1 - b) + .010 * math.sin(a * 43), lerp(F0 + 1.15 + .12 * math.sin(a * 9), F0 + HH + .1, b)), 46, 12, .003, (.20, .34, .56, 1)); [s.box((u, HY1 + .045, F0 + 1.9), (.05, .018, 1.6), shade(WOOD, 1.1), ch=.003) for u in (50.9, 52.1, 53.2, 54.2)]
    for sx, x in ((-1, HX0 + .05), (1, HX1 - .05)):             # the side walls torn off short, the joists out over nothing
        T = [(HY1, F0 - .2), (HY1 + .62, F0 - .2), (HY1 + .44, F0 + .25), (HY1 + .58, F0 + .55), (HY1 + .28, F0 + .9), (HY1 + .36, F0 + 1.3), (HY1 + .12, F0 + 1.7), (HY1, F0 + 1.75)]; s.prism(T, .10, sd, 'x', (x, 0, 0))
    for i, x in enumerate((50.72, 51.3, 51.9, 52.5, 53.1, 53.7, 54.28)): L = (.5, 1.15, .75, 1.6, .9, .55, 1.3)[i]; s.box((x, HY1 + L / 2 - .1, F0 - .17), (.05, L + .2, .20), shade(WOOD, .9), pitch=0, roll=-3 * L, ch=.003)
    s.emit()
    s = Shape("House_Piers", 34)
    for x in (50.85, 52.5, 54.15):
        for y in (-383.2, -380.25, -377.3):
            g = random.Random(int(x * 7 + y)); [s.box((x + (g.uniform(-.012, .012)) + (.10 if j % 2 else 0) * (1 if k else -1) * 0 + (.1 if k else -.1) * (1 - j % 2), y + (.1 if k else -.1) * (j % 2), .035 + .072 * j), ((.19, .39, .064) if j % 2 == 0 else (.39, .19, .064)), shade(N.BRICK, g.uniform(.8, 1.15)), ch=.005) for j in range(8) for k in (0, 1)]
    s.box((52.5, -380.25, F0 - .13), (3.7, 6.4, .10), (.30, .25, .20, 1), ch=0); s.emit()
    s = Shape("House_Floor", 40); g = random.Random(7); x = IX0
    while x < IX1 - .01:
        w = min(g.uniform(.10, .15), IX1 - x); y = IY0 - .10
        while y < IY1: e = min(IY1 + .02, y + g.uniform(1.1, 2.9)); s.box((x + w / 2, (y + e) / 2, F0 - .017 + g.uniform(-.0015, .0015)), (w - .005, e - y - .004, .034), shade((.44, .33, .23, 1), g.uniform(.78, 1.1) + .18 * math.exp(-((x - 52.2) / .5) ** 2)), ch=.003); y = e
        x += w
    s.emit(); s = Shape("House_Ceiling", 40); y = IY0
    while y < IY1 - .01: w = min(g.uniform(.12, .17), IY1 - y); wet = math.exp(-((y + 378.6) / .6) ** 2); s.box((52.5, y + w / 2, F0 + HH + .012), (3.56, w - .006, .022), shade((.68, .62, .50, 1), g.uniform(.84, 1.08) * (1 - .32 * wet)), ch=.003); y += w
    for y in (-382.2, -380.6, -379.0, -377.7): s.box((52.5, y, F0 + HH - .045), (3.56, .07, .09), shade(WOOD, .95), ch=.005)
    s.emit()
    z0 = F0 + HH + .06; rz = z0 + 1.42; a = math.atan2(1.42, 1.9); run = 1.9 + .36; r = Shape("House_Roof", 50); tin = (.50, .40, .34, 1)    # old tin with its ridges, a new sheet, a tarp
    def slope(k, y0, y1, d0, d1, lift, col, amp=.011, pitch=.076, paint=None):
        m = max(8, int((y1 - y0) / pitch * 4)); r.cloth(lambda p, q: (52.5 + k * lerp(d0, d1, q), lerp(y0, y1, p), rz - lerp(d0, d1, q) * math.tan(a) + lift + amp * math.cos(2 * math.pi * p * (y1 - y0) / pitch) - .02 * math.sin(q * 3.14) ** 2), m, 3, .004, col, paint)
    for k in (-1, 1):
        for j in range(4): slope(k, HY0 - .32 + j * 1.79, HY0 - .32 + (j + 1) * 1.79 + .05, 0., run, .05 + .005 * (j % 2), shade(tin, (1., .86, 1.12, .94)[j] * (1.05 if k > 0 else .95)), paint=lambda p, q, j=j: shade((.40, .24, .16, 1), .9 + .3 * noise(p * 9 + j, q * 5, 4)) if noise(p * 5 + j * 3, q * 3, 5) > .62 else None)
        for y in (HY0 - .28, HY1 + .28): r.bar((52.5, y, rz - .03), (52.5 + k * run, y, rz - run * math.tan(a) - .03), .03, .13, (.64, .62, .54, 1))
        r.bar((52.5 + k * run, HY0 - .3, rz - run * math.tan(a) - .03), (52.5 + k * run, HY1 + .3, rz - run * math.tan(a) - .03), .03, .12, (.60, .58, .50, 1)); [r.bar((52.5 + k * .02, y, rz - .09), (52.5 + k * (run - .02), y, rz - run * math.tan(a) - .09), .05, .10, WOOD) for y in [HY0 + .25 + 1. * i for i in range(7)]]
    slope(1, -379.5, -377.3, .55, 2.0, .078, (.70, .73, .74, 1)); r.cloth(lambda p, q: (52.5 - lerp(.1, 2.05, q), lerp(-378.9, -376.75, p), rz - lerp(.1, 2.05, q) * math.tan(a) + .082 + .016 * noise(p * 7, q * 7, 3)), 20, 14, .003, (.20, .34, .56, 1)); [r.bar((52.5 - .1 - u, -378.95, rz - (.1 + u) * math.tan(a) + .10), (52.5 - .1 - u, -376.7, rz - (.1 + u) * math.tan(a) + .10), .05, .022, shade(WOOD, 1.1)) for u in (.06, 1.0, 1.9)]
    r.prism([(-.16, -.10), (0, .03), (.16, -.10), (.16, -.08), (0, .06), (-.16, -.08)][::-1], 7.1, (.44, .36, .31, 1), 'y', (52.5, -380.25, rz + .06)); r.emit()
    gb = Shape("House_Gables", 40)
    for k, y, c in (('N', HY0, sd), ('S', HY1, (.20, .34, .56, 1))):
        gb.prism([(-1.88, 0), (1.88, 0), (0, 1.40)], .08, shade(c, .8), 'y', (52.5, y + (.06 if k == 'N' else -.06), z0))
        if k == 'N':
            for j in range(9): h = .15 * j; w = 1.9 * (1 - (h + .15) / 1.42) + .1; gb.box((52.5, y + .008, z0 + h + .075), (2 * w, .024, .145), shade(sd, random.Random(j).uniform(.9, 1.08)), ch=.004)
            gb.box((52.5, y - .010, z0 + .52), (.44, .03, .50), (.62, .60, .52, 1), ch=.005); [gb.box((52.5, y - .028, z0 + .34 + .065 * i), (.36, .02, .05), (.52, .50, .44, 1), pitch=0, roll=24, ch=0) for i in range(6)]
    gb.emit()
    w, gl = Shape("House_Windows", 40), Shape("House_Window_Glass", 40); tc = (.64, .60, .50, 1)
    for k, at, h, ra, lt in (('S', IY0, neg(WIN_S), 0., (2, 1)), ('W', IX0, WIN_W, .0, (1, 1)), ('E', IX1, neg(WIN_E), .12, (2, 1))):
        with W.on_wall(w, k, at, F0), W.on_wall(gl, k, at, F0): R.sash(w, gl, *h, 0., WT + .012, tc, lt, (1, 1), raised=ra); R.casing(w, *h, shade(tc, .96), w=.085, y=-.016, sill=.12 if k == 'W' else .07, chips=5, seed=ord(k))
        kk, a2, *_ = oppo[k]; hh = neg(h)
        with W.on_wall(w, kk, a2, F0): R.casing(w, *hh, (.72, .70, .62, 1), w=.095, y=-.022, sill=.06, chips=5, seed=9 + ord(k))
    with W.on_wall(w, 'E', HX0, F0): w.box((381.2, -.055, 1.30), (1.16, .024, .17), (.54, .44, .32, 1), yaw=0, pitch=0, ch=.004); w.box((381.22, -.056, 1.08), (1.10, .022, .13), (.48, .42, .34, 1), ch=.004)   # two boards over its broken lower pane
    with W.on_wall(w, 'S', IY0, F0): R.frame(w, *neg(DOOR), 0., WT + .01, .03, tc, foot=False) if 0 else None; R.casing(w, *neg(DOOR), shade(tc, .96), w=.085, y=-.016, chips=5, seed=2)
    with W.on_wall(w, 'N', HY0, F0): R.casing(w, *DOOR, (.72, .70, .62, 1), w=.095, y=-.022, chips=6, seed=5); w.box((51.55, .05, -.012), (.94, .24, .03), (.46, .36, .26, 1), ch=.006)
    w.emit(); gl.emit(); d = Shape("House_Door", 40)
    with d.at((51.115, IY0 + .01, F0 + .012), 84): R.panel_door(d, .88, 2.05, (.40, .44, .40, 1), t=.042, rows=((.07, .36), (.44, .92)), seed=8, chips=22)
    d.emit(); s = Shape("House_Steps", 30)
    for i in range(3): s.box((51.55, HY0 - .20 - .30 * i, (F0 - .05 - .24 * (i + 1)) / 2 + .0), (1.16 + .02 * i, .32, F0 - .05 - .24 * (i + 1) + .06), shade(N.CONC, 1. - .05 * i), ch=.016)
    s.emit(); inside()


def crate(s, x, y, z, yaw=0., w=.46, d=.31, h=.34, col=(.58, .46, .32, 1), seed=0):
    """a wooden fruit crate on its side, open to -y"""
    g = random.Random(seed)
    with s.at((x, y, z), yaw):
        for k in (-1, 1): s.box((k * (w / 2 - .008), 0, h / 2), (.016, d, h), shade(col, g.uniform(.85, 1.1)), ch=.003)
        for zz in (.006, h - .006): [s.box((0, -d / 2 + d * (i + .5) / 3, zz), (w, d / 3 - .008, .011), shade(col, g.uniform(.82, 1.12)), ch=.002) for i in range(3)]
        [s.box((0, d / 2 - .005, h * (i + .5) / 3), (w - .02, .009, h / 3 - .01), shade(col, g.uniform(.7, .95)), ch=0) for i in range(3)]


def inside():
    """one room: the door on two stacks of bricks under the east window, the bed on its pallet, crates of books, the niche by the door"""
    z = F0; dt = .74; s = Shape("Desk_Bricks", 40); g = random.Random(3)
    for y in (-381.14, -379.84):
        for j in range(10):
            for k in (-1, 1): s.box((53.90 + (k * .055 if j % 2 else g.uniform(-.006, .006)), y + (g.uniform(-.006, .006) if j % 2 else k * .055), z + .034 + .0685 * j), ((.10, .215, .064) if j % 2 else (.215, .10, .064)), shade(N.BRICK if g.random() < .7 else N.BRICK2, g.uniform(.8, 1.15)), yaw=g.uniform(-3, 3), ch=.005)
    s.emit(); s = Shape("Desk_Door", 40); tz = z + .685 + .046   # her desk, "a door laid across two stacks of bricks"
    with s.at((54.235, -381.50, tz - .021), 90, 0, -90): R.panel_door(s, 2.04, .70, (.36, .46, .44, 1), t=.042, rows=((.16, .84),), cols=2, knob=1, seed=5, chips=0) if 0 else None
    with s.at((54.24, -381.50, tz - .022), 90):                # lying down: stiles along y, its knob still on
        L, Wd = 2.02, .70; c = (.36, .46, .44, 1); z_ = .022
        for v in (.055, Wd - .055): s.box((L / 2, v, 0), (L, .11, .042), c, ch=.004)
        for u, q in ((.06, .12), (.72, .16), (L - .10, .20)): s.box((u, Wd / 2, 0), (q, Wd - .22, .042), c, ch=.004)
        for a, b in ((.12, .64), (.80, L - .20)): s.box(((a + b) / 2, Wd / 2, 0), (b - a, .10, .042), c, ch=.004); [(s.box(((a + b) / 2, v, -.004), (b - a, .20, .016), shade(c, .88), ch=0), s.box(((a + b) / 2, v, .008), (b - a - .07, .13, .014), shade(c, 1.05), ch=.005)) for v in (.20, .50)]
        for i in range(34): u, v = g.uniform(.05, L - .05), g.choice((.02, .09, Wd - .09, Wd - .02)) ; s.box((u, v, .0214), (g.uniform(.02, .09), g.uniform(.004, .014), .0012), R.BARE, yaw=g.uniform(-4, 4), ch=0)
        s.lathe([(.011, 0), (.011, .018), (.026, .026), (.029, .041), (.022, .053), (0, .056)], R.BRASS, 16, 'z', (L - .95, .055, .024)) if 0 else None; s.box((L - .96, .055, .0225), (.17, .046, .004), R.BRASS, ch=.0015); s.lathe([(0, 0), (.010, 0), (.010, .003), (0, .003)], BLACK, 12, 'z', (L - .96, .055, .0246)); [s.lathe([(.008, -.05), (.008, .05)], IRN, 8, 'x', (u, Wd + .004, .018)) for u in (.25, 1.8)]
    s.emit(); t = tz - .001
    s = Shape("Desk_Candle", 40); s.lathe([(0, 0), (.045, 0), (.062, .010), (.060, .013), (.042, .005), (0, .005)], (.62, .56, .44, 1), 22, 'z', (54.05, -379.75, t)); R.candle(s, 54.05, -379.75, t + .005, .020, .115, seed=4); s.emit()
    s = Shape("Desk_Notebook", 40); D.open_book(s, 53.80, -380.50, t, .145, .205, 96, (.20, .18, .22, 1)); s.emit(); s = Shape("Desk_Pen", 40)
    with s.at((53.72, -380.70, t + .0245), 70, -3): s.lathe([(0, -.068), (.002, -.060), (.0045, -.050), (.0045, .05), (.004, .066), (0, .068)], (.12, .14, .22, 1), 10, 'x')
    s.emit(); s = Shape("Letter_Paper", 40)
    with s.at((53.86, -381.02, t), 86): s.cloth(lambda a, b: ((a - .5) * .19, (b - .5) * .25, .001 + .012 * abs(b - .5) ** 1.5 + .004 * math.exp(-((b - .5) / .03) ** 2)), 4, 12, .0008, PAPER); [s.box((-.01 - .006 * (i % 3), .09 - .0175 * i, .0040 + .012 * abs((.09 - .0175 * i) / .25) ** 1.5), (.150 - .02 * (i % 3), .0032, .0006), (.24, .26, .36, 1), ch=0) for i in range(7)]
    s.emit(); s = Shape("Letter_Envelope", 40)
    with s.at((53.78, -381.30, t + .002), 78): s.box((0, 0, .001), (.22, .11, .003), (.86, .81, .68, 1), ch=.001); [s.box((.0 + .012 * i, .012 - .016 * i, .0028), (.10 - .02 * i, .003, .0006), (.24, .26, .36, 1), ch=0) for i in range(3)]
    s.emit(); s = Shape("Desk_Things", 40); R.jar(s, 54.14, -380.05, t, .038, .12, fill=(.40, .44, .30, 1), seed=2); R.mug(s, 54.10, -380.22, t, (.60, .44, .34, 1), yaw=40); [s.box((54.12, -381.28 + .003 * i, t + .012 + .022 * i), (.16, .22, .021), ((.46, .24, .18, 1), (.24, .34, .36, 1), (.58, .50, .34, 1))[i], yaw=(4, -7, 11)[i], ch=.002) for i in range(3)]
    with s.at((54.11, -379.58, t + .022), 20): s.lathe([(0, -.08), (.014, -.08), (.016, -.07), (.016, .03), (.023, .05), (.024, .075), (.020, .077), (0, .070)], (.24, .24, .27, 1), 16, 'x')   # the flashlight that failed
    s.emit(); s = Shape("Desk_Stool", 40); crate(s, 53.28, -380.55, z, 90, .40, .32, .42, seed=4)
    with s.at((53.28, -380.55, z + .42), 90): D.cushion(s, (0, 0, .035), (.38, .31, .07), (.50, .24, .20, 1), seed=3, r=.05, crown=.02)
    s.emit()
    s = Shape("Bed_Pallets", 40); K.pallet(s, 51.24, -377.86, z, 90, seed=3); K.pallet(s, 51.24, -378.50, z + .004, 90, seed=5) if 0 else None; s.emit()
    bx, by = 51.235, -378.10; s = Shape("Bed_Mattress", 50); rr = lambda q, zz: [(bx + u, by + v, zz) for u, v in D._rr(.92 - 2 * q, 1.90 - 2 * q, .07)]; s.loft([rr(.03, z + .13), rr(.004, z + .145), rr(0, z + .16), rr(0, z + .28), rr(.006, z + .295), rr(.035, z + .305)], (.74, .70, .60, 1)); s.emit()
    s = Shape("Bed_Quilt", 60); q = ((.44, .36, .50, 1), (.66, .56, .40, 1), (.34, .42, .46, 1), (.58, .30, .28, 1), (.72, .68, .58, 1))
    def quilt(a, b):
        x = lerp(bx - .50, bx + .62, a); y = lerp(by - .99, by + .42 + .07 * math.sin(a * 5), b); e = max(0., x - bx - .46) + 0.; h = .315 + .014 * noise(a * 9, b * 11, 3) + .012 * math.sin(b * 13 + a * 3) * smooth(.2, .9, b) + .045 * smooth(.93, 1., b); return (x if e <= 0 else bx + .46 + min(.05, e * 1.4) + .1 * e, y, z + h - (1.25 * max(0., e - .02)) - .30 * max(0., by - .945 - y) / .045 * .25)
    s.cloth(quilt, 32, 40, .016, q[0], lambda a, b: q[(int(a * 7) * 3 + int(b * 9) * 2) % 5]); s.emit(); s = Shape("Bed_Pillow", 60)
    with s.at((bx - .03, by + .68, z + .31), 5): D.cushion(s, (0, 0, .055), (.58, .36, .12), (.80, .76, .66, 1), seed=6, r=.06, crown=.03, welt=False, dent=.03)
    s.emit()
    s = Shape("Crate_Shelves", 40); SP = ((.44, .18, .15, 1), (.20, .30, .38, 1), (.60, .50, .28, 1), (.24, .34, .26, 1), (.38, .28, .40, 1), (.70, .64, .52, 1))
    for c_, y in enumerate((-380.16, -379.68)):
        for k in range(3):
            crate(s, IX0 + .018 + .16, y, z + .345 * k, 90, seed=c_ * 7 + k); u = y - .19
            while u < y + .16:
                b, h = g.uniform(.018, .045), g.uniform(.20, .28)
                if g.random() < .78: s.box((IX0 + .018 + .17, u + b / 2, z + .345 * k + .012 + h / 2), (.17, b - .002, h), shade(g.choice(SP), g.uniform(.75, 1.15)), ch=.002)
                u += b
            if k == 1: [s.box((IX0 + .2, y + .05, z + .345 * k + .30 - .0), (.01, .01, .01), WOOD, ch=0) for _ in ()]
    zt = z + 1.045; R.jar(s, IX0 + .14, -380.30, zt, .045, .15, fill=(.46, .50, .34, 1), seed=1); R.jar(s, IX0 + .17, -380.17, zt, .040, .12, fill=(.62, .44, .24, 1), seed=2); R.jar(s, IX0 + .13, -380.05, zt, .042, .16, fill=(.38, .44, .40, 1), seed=3); R.crock(s, IX0 + .17, -379.80, zt, .07, .15); s.box((IX0 + .17, -379.56, zt + .035), (.16, .22, .03), SP[0], ch=.003); s.box((IX0 + .17, -379.56, zt + .012), (.17, .23, .024), SP[3], ch=.003); s.emit()
    s = Shape("Candle_Niche", 40); u0, u1, n0, n1 = 52.28, 52.72, 1.16, 1.62    # a box let into the wall beside the door
    with W.on_wall(s, 'S', IY0, F0):
        a, b = -u1, -u0; [s.box(c, d, shade(WOOD, k), ch=.003) for c, d, k in ((((a + b) / 2, -.045, n0), (b - a + .05, .13, .022), 1.25), (((a + b) / 2, -.045, n1), (b - a + .05, .13, .022), 1.1), ((a - .011, -.045, (n0 + n1) / 2), (.022, .13, n1 - n0), 1.15), ((b + .011, -.045, (n0 + n1) / 2), (.022, .13, n1 - n0), 1.0))]; s.box(((a + b) / 2, -.0175, (n0 + n1) / 2), (b - a, .004, n1 - n0), (.24, .18, .14, 1), ch=0)
        s.lathe([(0, 0), (.036, 0), (.046, .012), (.044, .014), (.034, .004), (0, .004)], R.STEEL, 18, 'z', (-52.44, -.060, n0 + .011)); R.candle(s, -52.44, -.060, n0 + .015, .017, .07, lit=False, seed=2); s.box((-52.61, -.055, n0 + .020), (.056, .036, .016), (.66, .24, .18, 1), ch=.001)
    s.emit(); s = Shape("DAmbrosio_Apron", 50)
    with W.on_wall(s, 'W', IX0, F0):
        s.tube([(-382.62, -.016, 1.80), (-382.62, -.060, 1.79), (-382.62, -.066, 1.815)], .005, IRN, 7); c = (.22, .32, .28, 1); s.cloth(lambda a, b: (-382.62 + (a - .5) * lerp(.52, .12, smooth(.62, 1., b)) * (1 - .12 * math.sin(b * 3)), -.034 - .016 * math.sin(a * 17) * (1.1 - b) - .010 * b, lerp(.98, 1.74, b)), 24, 18, .003, c); s.tube([(-382.675, -.045, 1.735), (-382.64, -.062, 1.79), (-382.60, -.062, 1.79), (-382.565, -.045, 1.735)], .005, shade(c, 1.2), 6)
        s.cloth(lambda a, b: (-382.62 + (a - .5) * .24, -.052 - .010 * math.sin(a * 9), lerp(1.16, 1.33, b)), 10, 4, .003, shade(c, 1.15))
    s.emit(); s = Shape("Dog_Bed", 60)
    with s.at((52.62, -382.72, z), 12): D.rumple(s, .80, .62, .14, (.50, .42, .34, 1), seed=5, th=.03); D.cushion(s, (0, 0, .05), (.62, .46, .08), (.44, .30, .26, 1), seed=2, r=.09, crown=.02)
    s.emit(); s = Shape("Worn_Rug", 50)
    with s.at((52.38, -380.95, z), 90): D.carpet(s, 2.1, 1.15, ((.46, .17, .14, 1), (.26, .22, .24, 1), (.66, .48, .30, 1), (.28, .32, .36, 1), (.70, .60, .44, 1)), seed=4)
    s.emit(); s = Shape("Water_Jug", 40); s.lathe([(0, 0), (.10, 0), (.115, .03), (.115, .20), (.08, .27), (.032, .30), (.032, .34), (0, .34)], (.62, .70, .70, 1), 22, 'z', (53.45, -383.18, z)); s.lathe([(.036, .33), (.036, .365), (0, .367)], (.60, .20, .18, 1), 16, 'z', (53.45, -383.18, z)); s.emit()
    s = Shape("Poems_Pinned", 40)
    with W.on_wall(s, 'E', IX1, F0):
        for i, (u, zz, w, h) in enumerate(((381.36, 1.30, .20, .27), (381.66, 1.52, .21, .28), (381.32, 1.74, .15, .20), (381.98, 1.22, .20, .26), (379.68, 1.34, .20, .28), (379.40, 1.60, .21, .27), (379.62, 1.88, .16, .18), (379.10, 1.28, .20, .26), (380.50, 2.52, .22, .28), (380.14, 2.46, .15, .20))):
            with s.at((u, -.019, zz), 0, 0, g.uniform(-5, 5)): s.cloth(lambda a, b, w=w, h=h, i=i: ((a - .5) * w, -.002 - .016 * (1 - b) ** 2 * (.5 + .5 * math.sin(i * 2. + a * 3)), (b - 1) * h), 6, 6, .0006, shade(PAPER, g.uniform(.84, 1.04))); [s.box((-.01 * (j % 3), -.0045 - .016 * (.16 + j * .105) ** 2, -h * (.16 + .105 * j)), (w * (.72 - .16 * ((i * 3 + j) % 3)), .0006, .004), (.20, .20, .26, 1), ch=0) for j in range(7)]; s.lathe([(0, -.012), (.006, -.010), (.006, -.006), (.002, 0)], ((.70, .20, .16, 1), (.24, .36, .60, 1), (.74, .62, .28, 1))[i % 3], 8, 'y', (0, 0, -.012))
    s.emit(); s = Shape("Crow_Gifts", 40); st = F0 + .95 + .015       # on the west sill: the key with no lock, caps, a button
    k = (.72, .60, .32, 1); x = IX0 + .045; s.lathe([(.006, -.0015), (.012, -.0015), (.012, .0015), (.006, .0015)], k, 14, 'z', (x, -381.40, st + .002), loop=True); s.box((x, -381.372, st + .002), (.005, .034, .003), k, ch=0); s.box((x + .005, -381.360, st + .002), (.008, .004, .003), k, ch=0)
    for i, y in enumerate((-381.10, -381.03)): s.lathe([(0, .006), (.012, .006), (.014, 0), (.012, 0)], ((.66, .18, .14, 1), (.70, .66, .56, 1))[i], 14, 'z', (x + .01 * i, y, st))
    s.lathe([(0, 0), (.010, 0), (.010, .003), (0, .003)], (.20, .34, .62, 1), 12, 'z', (x, -380.90, st)); s.emit()
    s = Shape("House_Basin", 40); crate(s, IX1 - .19, -377.42, z, -90, .50, .34, .40, seed=9); s.lathe([(0, .405), (.10, .405), (.17, .47), (.185, .475), (.175, .49), (.10, .42), (0, .42)], (.74, .73, .68, 1), 24, 'z', (IX1 - .20, -377.42, z)); s.lathe([(0, 0), (.05, 0), (.065, .03), (.07, .11), (.05, .17), (.055, .20), (.048, .20), (.042, .17), (0, .03)], (.60, .66, .66, 1), 18, 'z', (IX1 - .18, -377.86, z)); s.emit()
    s = Shape("House_Clothes", 50); s.rod((52.72, IY1 - .055, z + 1.86), (54.24, IY1 - .055, z + 1.86), .010, IRN, 8)
    for i, (x, c, L) in enumerate(((53.05, (.30, .32, .38, 1), .92), (53.28, (.46, .36, .28, 1), .80), (53.50, (.34, .22, .24, 1), 1.02))): s.cloth(lambda a, b, x=x, L=L: (x + (a - .5) * lerp(.44, .34, b ** 3) * .62, IY1 - .09 - .035 * math.sin(a * 11 + x * 9) * (1.05 - b), z + 1.80 - L * (1 - b)), 16, 12, .005, c); s.tube([(x - .10, IY1 - .07, z + 1.79), (x, IY1 - .06, z + 1.835), (x + .10, IY1 - .07, z + 1.79)], .004, IRN, 6); s.tube([(x, IY1 - .06, z + 1.835), (x, IY1 - .055, z + 1.868)], .003, IRN, 5)
    s.emit()


def yard():
    s = Shape("Flagstones", 34); g = random.Random(4)
    for i, (y, w, d, o) in enumerate(((-388.05, .74, .58, -.06), (-387.30, .66, .54, .05), (-386.58, .72, .60, -.02), (-385.84, .64, .54, .07), (-385.12, .70, .56, -.04))): n = 7; s.prism([(51.55 + o + w / 2 * (1 + g.uniform(-.14, .1)) * math.cos(t * 6.2832 / n + .3), y + d / 2 * (1 + g.uniform(-.14, .1)) * math.sin(t * 6.2832 / n + .3)) for t in range(n)], .07, shade((.60, .57, .50, 1), g.uniform(.85, 1.1)), 'z', (0, 0, .005))
    s.emit(); s = Shape("Yard_Fence", 40); fy, pw = -388.40, (.80, .77, .68, 1); X = (45.0, 46.9, 48.8, 50.95, 52.15, 54.10, 56.0, 57.6); pc = (.48, .40, .30, 1)
    for x in X: s.box((x, fy, .52), (.09, .09, 1.24), shade(pc, g.uniform(.85, 1.1)), ch=.008, pitch=g.uniform(-1.5, 1.5))
    for a, b in zip(X, X[1:]):
        if a == 50.95: continue
        if a >= 54.1: [N.wire(s, (a, fy, z), (b, fy, z), .04, .005, (.40, .40, .40, 1), 6) for z in (.45, .90)]; continue
        [s.box(((a + b) / 2, fy, z), (b - a - .08, .04, .075), shade(pw, .92), ch=.005) for z in (.30, .85)]; x = a + .13
        while x < b - .1:
            if g.random() > .12: h = g.uniform(.88, .98); c = shade(pw if g.random() < .7 else (.56, .60, .56, 1), g.uniform(.84, 1.06)); s.prism([(x - .035, .05), (x + .035, .05), (x + .035, h), (x, h + .055), (x - .035, h)], .02, c, 'y', (0, fy - .032, 0))
            x += .14
    for y in (-386.5, -384.5, -382.5, -380.5, -378.5, -377.0): s.box((57.6, y, .52), (.09, .09, 1.24), shade(pc, g.uniform(.85, 1.1)), ch=.008)
    E_ = (fy, -386.5, -384.5, -382.5, -380.5, -378.5, -377.0); [N.wire(s, (57.6, a, z), (57.6, b, z), .05, .005, (.40, .40, .40, 1), 6) for a, b in zip(E_, E_[1:]) for z in (.45, .90)]; s.emit()
    s = Shape("Yard_Gate", 40)
    with s.at((52.10, fy + .02, 0), 97):                       # swung in, hanging a little
        for i in range(7): s.prism([(.05 + .15 * i - .04, .10), (.05 + .15 * i + .04, .10), (.05 + .15 * i + .04, .94), (.05 + .15 * i, .995), (.05 + .15 * i - .04, .94)], .02, shade(pw, g.uniform(.84, 1.06)), 'y')
        [s.box((.50, .022, z), (1.0, .024, .075), shade(pw, .9), ch=.004) for z in (.26, .82)]; s.bar((.06, .022, .28), (.94, .022, .80), .024, .07, shade(pw, .86)); [s.box((.02, .02, z), (.10, .03, .03), IRN, ch=.003) for z in (.26, .82)]
    s.emit(); s = Shape("Herb_Bed", 40); x0, x1, y0, y1 = 55.0, 56.8, -382.6, -378.6; w = (.46, .36, .26, 1)
    for y in (y0, y1): s.box(((x0 + x1) / 2, y, .11), (x1 - x0 + .04, .045, .24), shade(w, g.uniform(.9, 1.1)), ch=.006)
    for x in (x0, x1): s.box((x, (y0 + y1) / 2, .11), (.045, y1 - y0, .24), shade(w, g.uniform(.9, 1.1)), ch=.006)
    s.cloth(lambda a, b: (lerp(x0 + .02, x1 - .02, a), lerp(y0 + .02, y1 - .02, b), .175 + .035 * noise(a * 7, b * 15, 2)), 14, 28, .02, (.24, .18, .14, 1)); s.emit(); s = Shape("Herbs", 40); G_ = ((.28, .44, .20, 1), (.42, .50, .32, 1), (.22, .38, .18, 1), (.50, .54, .40, 1))
    for i in range(12): P.bushy(s, 55.35 + (i % 3) * .55, -382.2 + (i // 3) * .68, .19, g.uniform(.14, .26), g.uniform(.11, .18), 26, i, G_[i % 4], .05, 5 if i in (2, 7) else 0, (.62, .50, .74, 1))
    for i in range(9): x, y = 55.4 + .22 * (i % 5), -379.2 + .22 * (i // 5); [P.leaf(s, (x, y, .20), a, .07, .03, G_[0]) for a in (0., 2.1, 4.2)]
    s.emit(); s = Shape("Yard_Tools", 40); c = (.42, .50, .48, 1); wx, wy = 57.12, -381.4; s.lathe([(0, 0), (.12, 0), (.115, .24), (.10, .26), (.10, .24), (.105, .02), (0, .02)], c, 22, 'z', (wx, wy, 0)); s.tube([(wx, wy - .11, .06), (wx, wy - .26, .20), (wx, wy - .36, .31)], [.022, .016, .013], c, 9); s.lathe([(.013, 0), (.036, .03), (0, .034)], c, 12, 'z', (wx, wy - .36, .30)); s.tube([(wx, wy + .11, .05), (wx, wy + .20, .14), (wx, wy + .15, .26), (wx, wy + .04, .30), (wx, wy - .07, .25)], .009, c, 7)
    with s.at((55.62, -378.95, .22), 30, -62): s.box((0, 0, 0), (.16, .075, .006), (.52, .52, .54, 1), ch=.002); s.rod((.07, 0, .0), (.22, 0, .02), .013, (.50, .32, .20, 1), 9)
    s.emit(); s = Shape("Clothesline", 50); s.tube([(57.0, -385.6, -.3), (57.0, -385.6, 2.05)], .05, pc, 9); a, b = (57.0, -385.6, 1.98), (HX1 + .02, -382.7, 2.15); N.wire(s, a, b, .10, .005, (.78, .76, .68, 1), 10)
    for f, wd, h, c in ((.34, .62, .62, (.52, .56, .64, 1)), (.62, .46, .66, (.78, .70, .54, 1)), (.82, .22, .34, (.60, .28, .24, 1))): L_ = math.dist(a[:2], b[:2]); dx, dy = (b[0] - a[0]) / L_, (b[1] - a[1]) / L_; px, py, pz = lerp(a[0], b[0], f), lerp(a[1], b[1], f), lerp(a[2], b[2], f) - .10 * 4 * f * (1 - f); s.cloth(lambda p, q: (px + dx * (p - .5) * wd - dy * .03 * math.sin(p * 9 + f * 9) * (1 - q), py + dy * (p - .5) * wd + dx * .03 * math.sin(p * 9 + f * 9) * (1 - q), pz + .004 - h * (1 - q)), 14, 8, .004, c)
    s.emit(); s = Shape("Rain_Barrel", 40); s.lathe([(0, 0), (.27, 0), (.31, .20), (.325, .45), (.31, .70), (.27, .90), (.245, .90), (.245, .82), (0, .82)], [(.36, .30, .24, 1)] * 6 + [(.10, .13, .14, 1)] * 3, 24, 'z', (HX1 + .44, HY0 + .36, 0)); [s.lathe([(r_ + .002, z - .02), (r_ + .008, z), (r_ + .002, z + .02)], IRN, 24, 'z', (HX1 + .44, HY0 + .36, 0)) for r_, z in ((.288, .10), (.322, .34), (.322, .58), (.288, .80))]; s.tube([(HX1 + .40, HY0 - .24, 3.32), (HX1 + .40, HY0 - .10, 3.1), (HX1 + .16, HY0 + .2, 2.8), (HX1 + .16, HY0 + .2, 1.5), (HX1 + .34, HY0 + .34, 1.0)], .035, (.52, .50, .46, 1), 9); s.emit()
    s = Shape("House_Front_Half", 34); T = ((.58, .64, .58, 1), (.50, .40, .34, 1))   # "the front half of which had folded into the void in 2021"
    N.tipped(s, (53.4, -369.3, -5.2), 3.6, 3.5, .10, 96, 34, T[1], 3); N.tipped(s, (54.9, -366.2, -7.6), 3.2, 2.6, .12, 70, 62, T[0], 4); N.tipped(s, (52.2, -365.6, -7.7), 2.8, 2.5, .12, 120, -48, T[0], 5); [s.box((x, y, z_), (.14, 2.6, .14), (.72, .70, .62, 1), yaw=a_, pitch=0, roll=p_, ch=.01) for x, y, z_, a_, p_ in ((53.8, -364.2, -7.9, 30, 24), (52.6, -363.1, -8.2, -40, 12))]; N.heap(s, 53.6, -366., 2.0, .9, 90, (T[0], WOOD, N.BRICK), boards=6, z=-9.0); s.emit()


def beasts():
    """her animals, as stand-ins for their places; each crow is its own prop in the scene"""
    C.make_dog("Rumpus_Wall", 42.35, -376.40, .02, heading='-Y', pose='lying', one_eyed=True); C.make_cat("Joanna_Cat", 43.35, -375.00, .02, heading='-X', pose='sitting'); C.make_crow("Star_Crow", 40.5, -369.93, 3.22, facing=1.0)
    C.make_crow("Roof_Crow", 52.5, HY0 + .25, F0 + HH + .06 + 1.42 + .13, facing=1.0); C.make_dog("Rumpus_Yard", 52.60, -384.75, 0.0, heading='-X', pose='curled', one_eyed=True)
    old = {o.name for o in bpy.data.objects}; C.make_dog("Rumpus_Sinkhole", 12.6, -339.6, 0.0, heading='+Y', pose='lying', one_eyed=True); C.make_cat("Joanna_Cat_Sinkhole", 13.9, -340.2, 0.0, heading='+Y', pose='sitting'); C.make_crow("Sinkhole_Crow", CX + 42.5 * math.cos(-1.40), CY + 42.5 * math.sin(-1.40), 1.825, facing=1.0)
    for o in list(bpy.data.objects):
        if o.name not in old: o.name = o.name + "__graustark_ruins_hermit"
    # "The moon tonight was a shard of broken mirror stuck in the bruised velvet throat of the Graustark sky": on the line of its own light
    k = 8.6; mx, my, mz = 36. - 22.79 * k, -371. - 8.23 * k, 1.6 + 14. * k; s = Shape("Moon_Shard__graustark_chalk_wall_star", 20)
    with s.at((mx, my, mz), math.degrees(math.atan2(8.23, 22.79)) - 90, 0, 0, (1.7, 1.7, 1.7)): s.prism([(-3.9, -5.6), (-1.0, -6.6), (1.6, -3.6), (4.2, -1.0), (3.0, 2.0), (4.4, 6.0), (.6, 4.6), (-1.0, 7.4), (-2.6, 3.0), (-4.8, .6), (-3.2, -2.2)], .5, (.97, .97, .92, 1), 'y'); s.prism([(3.3, -5.4), (4.9, -5.0), (5.4, -2.6), (4.2, -3.2)], .4, (.94, .95, .92, 1), 'y')
    s.emit()


def main():
    clear_scene(); ground(); streets(); town(); bayou_side(); shop(); adelphia(); archway(); bandstand(); house(); yard(); beasts()
    out("graustark_ruins", gamma=.72)


if __name__ == "__main__": main()
