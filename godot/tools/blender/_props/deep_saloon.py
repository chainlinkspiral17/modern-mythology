"""deep_saloon.py · what stands in an old bar: pool table and its lamp, pinball, a game cabinet, jukebox, cigarette machine, cash machine,
stools, channel-backed booths, taps, kegs, a glass-doored cooler, neon bent into shapes and a few letters, a pressed-tin ceiling, a gator's head.
Each draws into a Shape in its own frame: back on y 0, front toward -y, standing on z 0, unless it says otherwise. No lettering of its own."""
import math, random
from .deep_works import Shape, shade, lerp
from .deep_desert import noise
from . import deep_den as D
CHROME, BRASS, IRON, BLACK = (.66, .66, .66, 1), (.72, .52, .24, 1), (.13, .13, .135, 1), (.07, .07, .075, 1)
WOOD, FELT, VINYL = (.32, .18, .11, 1), (.16, .40, .28, 1), (.44, .10, .09, 1)
GLASSC, BONE = (.78, .84, .82, 1), (.86, .82, .70, 1)
rr = lambda w, d, r, n=5: [(sx * (w / 2 - r) + r * math.cos(math.radians(a0 + 90 * i / n)), sy * (d / 2 - r) + r * math.sin(math.radians(a0 + 90 * i / n))) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(n + 1)]


def pool_table(prefix, cx, cy, L=2.5, W=1.4, wood=WOOD, seed=3):
    """along x; cushions between six leather pockets, a skirt with a ball gate, turned legs; its balls are their own things"""
    s = Shape(prefix + "_Table_Body", 40); f = Shape(prefix + "_Table_Felt", 40); hx, hy = L / 2, W / 2; g = random.Random(seed)
    with s.at((cx, cy, 0)):
        R = lambda a, z, r=.10: [(x, y, z) for x, y in rr(L - 2 * a, W - 2 * a, r)]
        s.loft([R(.10, .50), R(.055, .54), R(.045, .74), R(.02, .77), R(0, .79), R(0, .845), R(.01, .8615), R(.17, .8615), R(.17, .80)], wood, caps=False)
        for k in (-1, 1):
            for q in (-1, 1): s.box((k * (hx - .28), q * (hy - .24), .44), (.20, .20, .14), shade(wood, .9), ch=.012); s.lathe([(.055, 0), (.085, .01), (.090, .05), (.060, .07), (.066, .10), (.092, .17), (.095, .28), (.070, .35), (.088, .37), (.088, .40)], shade(wood, 1.05), 20, 'z', (k * (hx - .28), q * (hy - .24), 0))
        for k in (-1, 1): s.box((0, k * (hy - .10), .48), (L - .2, .03, .05), wood, ch=0)
        for k in (-1, 1):                                 # sights in the rails
            for i in range(1, 8):
                if i != 4: s.prism([(-.008, 0), (0, -.014), (.008, 0), (0, .014)], .003, BONE, 'z', (lerp(-hx + .2, hx - .2, i / 8), k * (hy - .10), .8625))
            for i in range(1, 4): s.prism([(-.014, 0), (0, -.008), (.014, 0), (0, .008)], .003, BONE, 'z', (k * (hx - .10), lerp(-hy + .2, hy - .2, i / 4), .8625))
        for x, y in [(k * (hx - .19), q * (hy - .19)) for k in (-1, 1) for q in (-1, 1)] + [(0, hy - .165), (0, -hy + .165)]: s.lathe([(0, -.06), (.056, -.055), (.062, .003), (.082, .006), (.082, -.004), (.064, -.03), (0, -.065)][:5], BLACK, 20, 'z', (x, y, .864))
        s.box((-.62, -hy + .043, .63), (.58, .016, .11), BLACK, ch=.004); [s.lump((-.84 + .062 * i, -hy + .046, .612), .026, c, noise=0, n=9, m=6) for i, c in enumerate(((.78, .62, .16, 1), (.16, .24, .52, 1), (.66, .16, .12, 1), (.30, .16, .36, 1)))]; s.box((.70, -hy + .043, .63), (.26, .018, .15), (.50, .50, .50, 1), ch=.004); [s.box((.64 + .06 * i, -hy + .032, .64), (.012, .012, .05), BLACK, ch=0) for i in range(3)]
    with f.at((cx, cy, 0)):
        f.box((0, 0, .818), (L - .36, W - .36, .012), FELT, ch=0); c = shade(FELT, 1.12)
        for q in (-1, 1):
            for k in (-1, 1): f.prism([(0, .828), (.055, .848), (.055, .862), (0, .862)] if q > 0 else [(0, .828), (-.055, .848), (-.055, .862), (0, .862)][::-1], hx - .36, c, 'x', (k * (hx / 2 - .055), q * (hy - .225), 0))
        for k in (-1, 1): f.prism([(0, .828), (.055 * k, .848), (.055 * k, .862), (0, .862)][::k], W - .58, c, 'y', (k * (hx - .225), 0, 0))
    s.emit(); f.emit()
    for i, (x, y, c) in enumerate(((-.43, .10, (.88, .86, .78, 1)), (.02, -.14, (.10, .10, .11, 1)), (.28, .08, (.78, .58, .14, 1)), (.51, -.02, (.64, .15, .11, 1)), (-.02, .22, (.16, .24, .50, 1)), (-.78, -.26, (.18, .40, .26, 1)))): b = Shape(f"{prefix}_Ball_{i}", 60); b.lathe([(.0285 * math.sin(math.pi * j / 10), -.0285 * math.cos(math.pi * j / 10)) for j in range(11)], c, 16, 'z', (cx + x, cy + y, .8525)); b.emit()
    c = Shape(prefix + "_Cue", 40); c.tube([(cx + hx - .02, cy + .30, .874), (cx + .30, cy + .34, .872), (cx - .18, cy + .355, .872)], [.015, .010, .007], (.72, .56, .34, 1), 9); c.emit()
    k = Shape(prefix + "_Cue_Chalk", 40); k.box((cx + .95, cy + hy - .09, .873), (.024, .024, .022), (.24, .40, .60, 1), yaw=20, ch=.002); k.emit()


def pool_lamp(prefix, cx, cy, z, ceil, L=1.6):
    """a brass bar on two chains with three green glass shades; z is where the bulbs hang"""
    s = Shape(prefix + "_Shade", 40); G_ = (.16, .34, .24, 1)
    s.tube([(cx - L / 2, cy, z + .30), (cx + L / 2, cy, z + .30)], .016, BRASS, 10); [s.lump((cx + k * L / 2, cy, z + .30), .030, BRASS, noise=0, n=10, m=7) for k in (-1, 1)]
    for k in (-1, 0, 1): x = cx + k * L * .36; s.lathe([(.03, .20), (.05, .18), (.13, .10), (.19, .0), (.196, .0), (.138, .108), (.056, .192), (.034, .214)][::-1], G_, 24, 'z', (x, cy, z + .02), loop=True); s.lathe([(.016, .30), (.016, .22), (.036, .20), (.036, .17), (0, .16)][::-1], BRASS, 12, 'z', (x, cy, z))
    for k in (-1, 1): x = cx + k * L * .34; s.tube([(x, cy, z + .30), (x, cy, ceil)], .009, BRASS, 7); s.lathe([(0, 0), (.05, 0), (.045, -.03), (0, -.035)][::-1], BRASS, 14, 'z', (x, cy, ceil))
    s.emit()
    for i, k in enumerate((0, -1, 1)): b = Shape(prefix + "_Bulb" + ("" if i == 0 else f"_{i - 1}"), 40); b.lathe([(0, 0), (.025, .010), (.034, .04), (.022, .09), (.015, .12), (.015, .175), (0, .175)], (.98, .90, .68, 1), 14, 'z', (cx + k * L * .36, cy, z)); b.emit()


def stool(name, x, y, h=.78, col=VINYL, seed=0, torn=False):
    """a bar stool: a fat vinyl pad with piping on a fluted post, a foot ring, a bell foot"""
    s = Shape(name, 40); g = random.Random(seed)
    s.lathe([(0, 0), (.20, 0), (.205, .008), (.19, .022), (.10, .05), (.045, .09), (.034, .14), (.030, h - .22), (.045, h - .18), (.11, h - .12), (.165, h - .105), (.165, h - .085), (0, h - .085)], CHROME, 24, 'z', (x, y, 0)); s.lathe([(0, h - .09), (.172, h - .09), (.190, h - .075), (.192, h - .055), (.186, h - .045), (.192, h - .03), (.178, h - .008), (.12, h + .004), (0, h + .002)], [CHROME] * 3 + [col] * 6, 24, 'z', (x, y, 0))
    s.tube([(x + .165 * math.cos(a), y + .165 * math.sin(a), .27) for a in [6.2832 * i / 20 for i in range(20)]], .010, CHROME, 7, loop=True); [s.rod((x + .03 * math.cos(a), y + .03 * math.sin(a), .27), (x + .16 * math.cos(a), y + .16 * math.sin(a), .27), .007, CHROME, 6) for a in (.6, 2.17, 3.74, 5.31)]
    if torn: s.box((x + .04, y - .03, h + .003), (.11, .045, .003), (.16, .16, .17, 1), yaw=g.uniform(0, 180), ch=.001)
    s.emit()


def booth(s, L, col=VINYL, h=1.04, d=.60, seat=.46, wood=WOOD, rolls=None, ends=(True, True), seed=0, taped=()):
    """a built-in bench L long, centred on x, its back on y 0: a panelled base, a seat with piping, a back of upright rolls under a wood cap.
    taped: (u) places where its cracks are closed with silver tape"""
    g = random.Random(seed); n = rolls or max(3, int(round(L / .15))); w = L / n
    s.box((0, -d / 2 + .01, seat / 2 - .06), (L, d - .10, seat - .12), shade(wood, .8), ch=.004); s.box((0, -d + .075, .05), (L, .03, .10), BLACK, ch=0)
    m = max(1, int(L / .7)); [s.box((-L / 2 + L * (i + .5) / m, -d + .056, .205), (L / m - .09, .018, .17), shade(wood, 1.05), ch=.008) for i in range(m)]
    def seatp(a, b):                                      # one long cushion, sat down in the places people take
        u = lerp(-L / 2 + .005, L / 2 - .005, a); v = b * 6.2832; cy, hy, hz = -d / 2 - .02, d / 2 - .03, .065; q = lambda t: math.copysign(abs(t) ** .5, t); dip = .016 * (.5 + .5 * math.sin(u * 4.2 + seed)) * max(0, math.sin(v)); e = 1 - .25 * max(0, (abs(2 * a - 1) - .97) / .03); return (u, cy + hy * q(math.cos(v)) * e, seat - .035 + hz * q(math.sin(v)) * e - dip)
    k = max(8, int(L / .09)); rings = [[seatp(i / k, j / 20) for j in range(20)] for i in range(k + 1)]; s.loft(rings, col); [s.tube([(lerp(-L / 2, L / 2, i / 12), -d + .012, seat - .035 + z) for i in range(13)], .007, shade(col, .8), 6) for z in (-.045, .045)]
    for i in range(n):
        u = -L / 2 + w * (i + .5); R = lambda z, f: [(u + (w / 2 - .002) * math.cos(t), -.10 + (-.075 * f) * max(0, math.sin(t)) + (.04 if math.sin(t) < 0 else 0) * 1, z) for t in [math.pi * j / 7 for j in range(8)] + [math.pi * 1.25, math.pi * 1.75]]
        s.loft([R(seat + .01, .9), R(seat + .06, 1.1), R(seat + .30, 1.0), R(h - .08, .95), R(h - .03, .55)], shade(col, g.uniform(.92, 1.06)))
    s.box((0, -.05, h / 2), (L, .10, h - .02), shade(wood, .8), ch=0); s.box((0, -.085, h + .01), (L + .02, .19, .04), wood, ch=.010)
    for k_, on in zip((-1, 1), ends):
        if on: s.prism([(-d - .01, 0), (.0, 0), (.0, h + .03), (-.17, h + .03), (-.22, h - .12), (-.30, seat + .22), (-d + .02, seat + .12), (-d - .01, seat)], .04, wood, 'x', (k_ * (L / 2 + .02), 0, 0))
    for u in taped: s.box((u, -d * .52, seat + .027), (.17, .05, .003), (.56, .56, .55, 1), yaw=g.uniform(-25, 25), ch=0); s.box((u + .02, -d * .5, seat + .029), (.13, .05, .003), (.60, .60, .59, 1), yaw=g.uniform(30, 60), ch=0)


def pinball(s, art=((.20, .28, .46, 1), (.70, .30, .16, 1), (.80, .62, .24, 1))):
    """the player stands at -y; the backbox over y 0. A real playfield under its glass: bumpers, flippers, lanes, the plunger"""
    w, L = .70, 1.34; zf, zb = .86, .99; c = art[0]; z = lambda y: lerp(zb, zf, (-y - .05) / (L - .05)); S_ = lambda y0, y1: [(y0, .58), (y1, .62), (y1, z(y1)), (y0, z(y0))]
    for k in (-1, 1): s.prism(S_(-L, -.02), .025, c, 'x', (k * (w / 2 - .012), 0, 0)); [s.prism([(y, .66), (y - .16, .78), (y - .12, .72), (y - .30, .84), (y - .12, .80), (y - .17, .88), (y + .02, .76)], .004, art[1 + i % 2], 'x', (k * (w / 2 + .002), 0, 0)) for i, y in enumerate((-.25, -.62, -.95))]
    for y, h in ((-L + .012, .27), (-.032, .38)): s.box((0, y, .59 + h / 2), (w - .03, .025, h), c, ch=.003)
    s.box((0, -L / 2, .60), (w - .03, L - .04, .02), shade(c, .6), ch=0)
    for k in (-1, 1): s.bar((k * (w / 2 - .006), -L, zf + .008), (k * (w / 2 - .006), -.03, zb + .008), .032, .018, CHROME); [s.bar((k * (w / 2 - .005), y, 0.02), (k * (w / 2 - .02), y * .985, .72 if y < -.5 else .76), .045, .045, CHROME) for y in (-L + .02, -.06)]; [s.lathe([(0, 0), (.03, 0), (.03, .012), (.012, .018), (.012, .05), (0, .05)], BLACK, 12, 'z', (k * (w / 2 - .005), y, 0)) for y in (-L + .02, -.06)]
    s.box((0, -L - .004, zf + .006), (w, .05, .035), CHROME, ch=.008); pf = lambda x, y, dz=0.: (x, y, lerp(.80, .90, (y + L) / L) + dz)
    s.add([pf(-w / 2 + .02, -L + .03), pf(w / 2 - .02, -L + .03), pf(w / 2 - .02, -.05), pf(-w / 2 + .02, -.05)], [[0, 1, 2, 3]], (.72, .58, .36, 1), closed=False); g = random.Random(4)
    for i in range(9): x, y = g.uniform(-.24, .2), g.uniform(-.95, -.2); r = g.uniform(.03, .08); s.prism([(r * math.cos(t), r * math.sin(t)) for t in [6.2832 * j / 9 for j in range(9)]], .002, art[i % 3], 'z', pf(x, y, .004))
    for x, y in ((-.12, -.42), (.10, -.36), (0., -.58)): p = pf(x, y); s.lathe([(0, 0), (.040, 0), (.036, .012), (.024, .016), (.024, .038), (.050, .042), (.050, .052), (0, .056)], [(.86, .84, .76, 1)] * 5 + [art[1]] * 3, 18, 'z', p)
    for k in (-1, 1): a = pf(k * .15, -1.12, .018); s.bar(a, (k * .035, -1.17, a[2] - .004), .022, .018, art[2]); s.bar(pf(k * .24, -.95, .014), pf(k * .16, -1.10, .014), .012, .028, BONE); s.bar(pf(k * .29, -.25, .014), pf(k * .29, -1.0, .014), .010, .028, CHROME)
    for i in range(5): s.lathe([(0, 0), (.007, 0), (.007, .035), (0, .036)], art[1 + i % 2], 8, 'z', pf(-.22 + .1 * i, -.16, 0))
    s.rod((w / 2 - .07, -L - .03, .80), (w / 2 - .07, -L - .09, .80), .010, CHROME, 8); s.lump((w / 2 - .07, -L - .10, .80), .020, BLACK, noise=0, n=9, m=6); s.box((0, -L - .012, .70), (.30, .012, .17), (.16, .16, .17, 1), ch=.004); [s.box((k * .06, -L - .020, .73), (.05, .008, .04), (.64, .18, .10, 1), ch=.002) for k in (-1, 1)]
    for k in (-1, 1): s.lathe([(0, -.014), (.014, -.012), (.014, 0), (0, 0)], (.80, .16, .10, 1), 10, 'x', (k * (w / 2 + (.014 if k < 0 else .0)), -L + .16, .80))
    s.box((0, .04, 1.03), (w - .18, .18, .14), shade(c, .8), ch=.006); s.box((0, .05, 1.43), (w + .02, .20, .72), c, ch=.012); s.box((0, -.052, 1.45), (w - .06, .012, .62), BLACK, ch=0)
    art_ = [((-.28, 1.18), (.28, 1.18), (.28, 1.72), (-.28, 1.72))]; s.prism(list(art_[0]), .006, shade(art[0], 1.3), 'y', (0, -.062, 0)); s.prism([(.17 * math.cos(t) * (1 if i % 2 else .55), 1.48 + .17 * math.sin(t) * (1 if i % 2 else .55)) for i, t in enumerate([6.2832 * j / 18 for j in range(18)])], .008, art[2], 'y', (-.03, -.068, 0)); s.prism([(-.28, 1.18), (-.10, 1.36), (.02, 1.24), (.16, 1.42), (.28, 1.26), (.28, 1.18)], .008, art[1], 'y', (0, -.071, 0)); [s.box((-.19 + .127 * i, -.066, 1.685), (.10, .010, .045), (.90, .50, .16, 1), ch=0) for i in range(4)]


def pinball_glass(g, L=1.34, w=.70): g.add([(-w / 2 + .01, -L + .02, .866), (w / 2 - .01, -L + .02, .866), (w / 2 - .01, -.04, .996), (-w / 2 + .01, -.04, .996)], [[0, 1, 2, 3]], (.80, .86, .86, .08), closed=False)


def cabinet(s, c=(.14, .15, .18, 1), side=((.60, .20, .14, 1), (.80, .58, .20, 1), (.24, .40, .46, 1)), w=.68, h=1.76):
    """an upright game: three blue trackball and buttons, a hooded glass, painted sides without a word on them"""
    P = [(0, 0), (-.70, 0), (-.70, .10), (-.74, .12), (-.74, .84), (-.86, .93), (-.86, 1.0), (-.50, 1.08), (-.36, 1.52), (-.58, 1.60), (-.58, h), (-.02, h), (0, h - .05)]
    for k in (-1, 1):
        s.prism(P, .025, c, 'x', (k * (w / 2 - .012), 0, 0)); s.tube([(k * (w / 2), a, b) for a, b in P[2:11]], .009, side[1], 6)
        for i, q in enumerate(([(-.10, .15), (-.66, .15), (-.66, .50)], [(-.10, .22), (-.64, .62), (-.64, .76), (-.10, .40)], [(-.10, .48), (-.62, .84), (-.44, 1.02), (-.10, .70)], [(-.14, 1.0), (-.36, 1.12), (-.28, 1.46), (-.10, 1.64)])): s.prism(q, .004, side[i % 3], 'x', (k * (w / 2 + .002), 0, 0))
    i_ = w - .05; s.box((0, -.72, .47), (i_, .02, .72), c, ch=0); s.box((0, -.68, .05), (i_, .02, .10), BLACK, ch=0); s.box((0, -.02, .85), (i_, .02, 1.7), BLACK, ch=0); s.box((0, -.30, h - .012), (i_, .58, .02), c, ch=0)
    s.add([(-i_ / 2, -.86, .965), (i_ / 2, -.86, .965), (i_ / 2, -.48, 1.055), (-i_ / 2, -.48, 1.055)], [[0, 1, 2, 3]], (.10, .10, .11, 1), closed=False); s.box((0, -.855, .955), (i_, .02, .07), c, ch=.004); zz = lambda y: lerp(1.055, .965, (-y - .48) / .38)
    s.lump((.02, -.68, zz(-.68) + .004), .042, (.74, .14, .10, 1), noise=0, n=14, m=9); s.lathe([(.040, 0), (.062, 0), (.062, .008), (.042, .010)], CHROME, 20, 'z', (.02, -.68, zz(-.68) - .004), loop=True); [s.lathe([(.018, 0), (.022, .004), (.015, .012), (0, .014)], ((.82, .62, .18, 1), (.20, .36, .62, 1), (.78, .18, .12, 1))[i], 12, 'z', (-.22 + .065 * i, -.70, zz(-.70))) for i in range(3)]; s.lathe([(.014, 0), (.018, .004), (.012, .010), (0, .012)], BONE, 10, 'z', (.24, -.62, zz(-.62)))
    s.add([(-i_ / 2, -.50, 1.07), (i_ / 2, -.50, 1.07), (i_ / 2, -.36, 1.515), (-i_ / 2, -.36, 1.515)], [[0, 1, 2, 3]], BLACK, closed=False); q = lambda u, v, o: (u, lerp(-.50, -.36, v) - o * .95, lerp(1.07, 1.515, v) + o * .30); s.add([q(-.25, .12, .012), q(.25, .12, .012), q(.25, .92, .012), q(-.25, .92, .012)], [[0, 1, 2, 3]], (.10, .20, .24, 1), closed=False)
    g = random.Random(3)
    for i in range(6): u = -.20 + .08 * i; s.add([q(u, .16, .016), q(u + .05, .16, .016), q(u + .05, .16 + .05 * (1 + i % 3), .016), q(u, .16 + .05 * (1 + i % 3), .016)], [[0, 1, 2, 3]], ((.30, .66, .50, 1), (.72, .40, .20, 1))[i % 2], closed=False)
    for i in range(4): u0, u1 = g.uniform(-.2, .2), g.uniform(-.2, .2); s.add([q(u0 - .004, .85, .016), q(u0 + .004, .85, .016), q(u1 + .004, .35 + .1 * i, .016), q(u1 - .004, .35 + .1 * i, .016)], [[0, 1, 2, 3]], (.86, .60, .30, 1), closed=False)
    s.box((0, -.575, 1.68), (i_, .012, .135), (.84, .62, .30, 1), ch=0); s.prism([(-.28, 1.63), (-.10, 1.72), (0, 1.64), (.14, 1.73), (.28, 1.63)], .004, (.62, .20, .13, 1), 'y', (0, -.583, 0)); s.box((0, -.734, .46), (.34, .012, .42), (.17, .17, .18, 1), ch=.004); [s.box((k * .08, -.743, .54), (.055, .008, .09), (.60, .22, .10, 1), ch=.002) for k in (-1, 1)]; s.box((0, -.743, .36), (.26, .008, .13), (.22, .22, .23, 1), ch=.003)


def jukebox(s, c=(.38, .20, .12, 1)):
    """an old one: a rounded top, lit tubes up both sides, a grille of brass over cloth, a window on its discs, a slope of buttons"""
    w, d, h = .84, .60, 1.52; hw = w / 2; top = lambda a, r=0.: ((hw - r) * math.cos(a), h - hw * .9 + (hw * .9 - r) * math.sin(a)); arch = lambda r, z0: [(hw - r, z0)] + [top(math.pi * i / 14, r) for i in range(15)] + [(-hw + r, z0)]
    s.prism(arch(0, .06), d - .06, c, 'y', (0, -d / 2 + .03, 0)); s.box((0, -d / 2, .04), (w + .04, d + .02, .09), shade(c, .7), ch=.010); AM, RD, GN = (.95, .66, .26, 1), (.82, .22, .14, 1), (.34, .58, .34, 1)
    s.tube([(x, -d - .005, z) for x, z in arch(.055, .12)], .032, AM, 10); s.tube([(x, -d - .004, z) for x, z in arch(.125, .12)], .022, RD, 9); s.tube([(x, -d - .003, z) for x, z in arch(.175, .12)], .014, GN, 8); [s.lathe([(.020, -.02), (.042, -.018), (.042, .018), (.020, .02)], BRASS, 14, 'z', (k * (hw - .055), -d - .005, z), loop=True) for k in (-1, 1) for z in (.14, .62, 1.05)]
    s.prism([(-.21, .90), (.21, .90), (.21, 1.05)] + [(.21 * math.cos(math.pi * i / 10), 1.10 + .19 * math.sin(math.pi * i / 10)) for i in range(11)] + [(-.21, 1.05)], .02, (.14, .11, .10, 1), 'y', (0, -d + .012, 0))
    s.lathe([(0, -.006), (.030, -.005), (.085, -.004), (.088, 0), (0, 0)], [(.80, .30, .16, 1), (.80, .30, .16, 1), (.08, .08, .09, 1), (.08, .08, .09, 1), (.08, .08, .09, 1)], 26, 'y', (0, -d - .002, 1.08)); s.tube([(.15, -d - .01, 1.19), (.10, -d - .02, 1.14), (.05, -d - .018, 1.10)], .008, CHROME, 7)
    s.prism([(-d + .01, .74), (-d - .07, .77), (-d - .07, .80), (-d + .01, .90)], .46, CHROME, 'x'); [s.box((-.18 + .04 * i, -d - .045 + .014 * j * 2, .825 + .024 * j * 1.3), (.030, .014, .018), (BONE, (.82, .30, .20, 1))[(i + j) % 5 == 0], ch=.002) for i in range(10) for j in range(2)]
    s.prism([(-.21, .16), (.21, .16), (.21, .70), (-.21, .70)], .012, (.30, .12, .10, 1), 'y', (0, -d + .004, 0)); [s.bar((-.20 + .05 * i, -d - .012, .17), (-.20 + .05 * i, -d - .012, .69), .010, .014, BRASS) for i in range(9)]; [s.tube([(.20 * (2 * i / 12 - 1), -d - .018, z0 + .10 * math.sin(math.pi * i / 12)) for i in range(13)], .010, BRASS, 7) for z0 in (.22, .36, .50)]


def cig_machine(s, c=(.24, .17, .13, 1)):
    w, d, h = .84, .56, 1.66; s.box((0, -d / 2, h / 2 + .05), (w, d, h - .1), c, ch=.018); s.box((0, -d / 2, .03), (w - .06, d - .08, .06), BLACK, ch=0); s.box((0, -d - .006, 1.50), (w - .06, .02, .22), (.62, .20, .14, 1), ch=.006); s.prism([(-.36, 1.42), (-.12, 1.57), (.08, 1.46), (.36, 1.58), (.36, 1.42)], .006, (.80, .60, .28, 1), 'y', (0, -d - .019, 0))
    s.box((0, -d - .006, 1.17), (w - .06, .02, .36), (.15, .15, .16, 1), ch=.004); C = ((.74, .16, .12, 1), (.84, .82, .74, 1), (.20, .32, .48, 1), (.24, .42, .30, 1), (.80, .64, .28, 1))
    for i in range(10):
        for j in range(3): s.box((-.335 + .0745 * i, -d - .020, 1.055 + .115 * j), (.058, .016, .088), C[(i * 2 + j) % 5], ch=.003); s.box((-.335 + .0745 * i, -d - .0285, 1.075 + .115 * j), (.058, .002, .022), C[(i * 2 + j + 2) % 5], ch=0)
    s.box((0, -d - .008, .90), (w - .06, .03, .12), CHROME, ch=.006); [(s.rod((-.335 + .0745 * i, -d - .02, .90), (-.335 + .0745 * i, -d - .055, .90), .006, CHROME, 7), s.lump((-.335 + .0745 * i, -d - .06, .90), .016, (.84, .82, .76, 1), noise=0, n=9, m=6)) for i in range(10)]; s.box((0, -d - .006, .58), (w - .10, .016, .30), shade(c, 1.15), ch=.006); s.box((0, -d - .02, .24), (w - .14, .05, .14), CHROME, ch=.010); s.box((0, -d - .03, .25), (w - .22, .05, .08), BLACK, ch=0); s.box((.30, -d - .012, .72), (.10, .02, .07), CHROME, ch=.004)


def cash_machine(s, c=(.36, .40, .42, 1)):
    w, d = .48, .48; s.box((0, -d / 2, .50), (w, d, 1.0), c, ch=.015); s.prism([(0, 1.0), (-d, 1.0), (-d - .05, 1.04), (-d + .07, 1.15), (-d + .14, 1.50), (-.02, 1.50), (0, 1.48)], w, shade(c, 1.1), 'x'); q = lambda u, v, o=0.: (u, lerp(-d + .07, -d + .14, v) - o, lerp(1.15, 1.50, v)); s.add([q(-.16, .18, .004), q(.16, .18, .004), q(.16, .86, .004), q(-.16, .86, .004)], [[0, 1, 2, 3]], (.20, .42, .58, 1), closed=False); [s.add([q(-.12, .34 + .16 * i, .006), q(.12 - .06 * (i % 2), .34 + .16 * i, .006), q(.12 - .06 * (i % 2), .41 + .16 * i, .006), q(-.12, .41 + .16 * i, .006)], [[0, 1, 2, 3]], (.64, .76, .80, 1), closed=False) for i in range(3)]
    k = lambda y: lerp(1.04, 1.15, (y + d + .05) / .12); [s.box((-.07 + .045 * i, -d - .035 + .024 * j, k(-d - .035 + .024 * j) + .006), (.034, .017, .012), (.74, .74, .72, 1), ch=.002) for i in range(3) for j in range(4)]; s.box((.13, -d - .01, 1.085), (.09, .05, .03), BLACK, ch=.003); s.box((0, -d - .008, .82), (.30, .03, .08), (.20, .21, .22, 1), ch=.005); s.box((0, -d - .025, .815), (.20, .01, .012), BLACK, ch=0); s.box((.15, -d - .008, .50), (.05, .02, .08), CHROME, ch=.004); s.box((0, -d / 2 + .02, 1.64), (w, .14, .26), (.20, .46, .40, 1), ch=.012); s.prism([(-.16, 1.58), (-.02, 1.70), (.06, 1.62), (.16, 1.70), (.16, 1.58)], .008, (.86, .80, .50, 1), 'y', (0, -d / 2 - .053, 0))


def taps(s, n=5, w=.62):
    """a brass T of taps on the bar, its handles toward -y"""
    s.lathe([(.06, 0), (.065, .01), (.045, .03), (.040, .20), (.048, .22)], BRASS, 18, 'z', (0, 0, 0)); s.tube([(-w / 2, 0, .26), (w / 2, 0, .26)], .048, BRASS, 16); [s.lump((k * w / 2, 0, .26), .052, BRASS, noise=0, n=12, m=8) for k in (-1, 1)]
    for i in range(n):
        x = -w / 2 + w * (i + .5) / n; s.tube([(x, -.04, .26), (x, -.10, .26), (x, -.125, .235), (x, -.130, .17)], .012, CHROME, 8); s.lathe([(.008, 0), (.014, .02), (.022, .10), (.024, .17), (.012, .19), (0, .195)], ((.16, .14, .13, 1), (.62, .14, .10, 1), (.76, .58, .22, 1), (.20, .36, .28, 1), (.80, .78, .70, 1))[i % 5], 12, 'z', (x, -.10, .275))
    s.box((0, -.12, .008), (w + .06, .20, .016), CHROME, ch=.004); [s.box((-w / 2 + w * i / 14, -.12, .019), (.008, .17, .006), (.30, .30, .30, 1), ch=0) for i in range(15)]


def keg(s, x, y, z=0., r=.205, h=.60):
    s.lathe([(r * .80, .0), (r * .86, 0), (r * .86, .05), (r * .96, .08), (r, .14), (r, .24), (r * 1.03, .25), (r * 1.03, .27), (r, .28), (r, h - .28), (r * 1.03, h - .27), (r * 1.03, h - .25), (r, h - .24), (r, h - .14), (r * .96, h - .08), (r * .86, h - .05), (r * .86, h), (r * .80, h), (r * .80, h - .06), (0, h - .05)], (.60, .61, .61, 1), 28, 'z', (x, y, z)); s.lathe([(0, 0), (.035, 0), (.035, .03), (.022, .04), (.022, .07), (0, .07)], (.30, .30, .31, 1), 12, 'z', (x, y, z + h - .055)); s.box((x + r * .83, y, z + h - .025), (.012, .10, .025), BLACK, ch=0)


def cooler(s, g, w=1.40, d=.60, h=1.92, doors=2, seed=2):
    """a glass-doored cooler full of longnecks and cans; its lamp is its own thing"""
    c = (.20, .21, .22, 1); [s.box((k * (w / 2 - .02), -d / 2, h / 2), (.04, d, h), c, ch=.006) for k in (-1, 1)]; s.box((0, -.015, h / 2), (w - .04, .03, h), (.74, .76, .76, 1), ch=0); s.box((0, -d / 2, h - .09), (w, d, .18), c, ch=.008); s.box((0, -d / 2, .09), (w, d - .03, .18), c, ch=.006); [s.box((-w / 2 + .1 + (w - .2) * i / 15, -d + .010, .09), (.05, .012, .10), BLACK, ch=0) for i in range(16)]; s.box((0, -d - .006, h - .09), (w - .05, .012, .13), (.34, .50, .56, 1), ch=.003); s.prism([(-.5, h - .14), (-.2, h - .05), (.1, h - .12), (.5, h - .04), (.5, h - .14)], .006, (.78, .82, .80, 1), 'y', (0, -d - .014, 0)); r = random.Random(seed)
    C = ((.30, .18, .08, 1), (.22, .34, .16, 1), (.70, .72, .70, 1), (.62, .18, .12, 1), (.20, .34, .50, 1), (.80, .66, .28, 1))
    for j, z in enumerate((.22, .58, .94, 1.30)):
        s.box((0, -d / 2 + .02, z - .008), (w - .09, d - .12, .014), (.66, .68, .68, 1), ch=0)
        for i in range(int((w - .16) / .078)):
            x = -w / 2 + .10 + .078 * i; k = C[(i // 3 + j) % 6]
            for y in (-d + .13, -d + .22): (D.bottle(s, x, y, z, h=.23, r=.030, col=k, label=BONE) if j % 2 == 0 else s.lathe([(0, 0), (.026, 0), (.032, .008), (.032, .108), (.026, .118), (0, .116)], [(.7, .7, .7, 1), k, k, k, (.7, .7, .7, 1), (.7, .7, .7, 1)], 12, 'z', (x, y, z)))
    dw = (w - .05) / doors
    for i in range(doors):
        x = -w / 2 + .025 + dw * (i + .5); [s.box((x + k * (dw / 2 - .025), -d - .002, h / 2 + .0), (.045, .035, h - .38), c, ch=.004) for k in (-1, 1)]; [s.box((x, -d - .002, z), (dw - .005, .035, .05), c, ch=.004) for z in (.215, h - .215)]; g.box((x, -d, h / 2), (dw - .08, .006, h - .46), (.80, .86, .86, .10), ch=0); k = 1 if i % 2 == 0 else -1; s.tube([(x + k * (dw / 2 - .025), -d - .02, .85), (x + k * (dw / 2 - .025), -d - .055, .87), (x + k * (dw / 2 - .025), -d - .055, 1.23), (x + k * (dw / 2 - .025), -d - .02, 1.25)], .009, CHROME, 8)


NEON = {'I': [[(.5, 0), (.5, 1)]], 'R': [[(0, 0), (0, 1), (.7, 1), (.95, .78), (.7, .52), (0, .52)], [(.45, .52), (1, 0)]], 'O': [[(.5, 0), (.1, .15), (0, .5), (.1, .85), (.5, 1), (.9, .85), (1, .5), (.9, .15), (.5, 0)]], 'N': [[(0, 0), (0, 1), (1, 0), (1, 1)]], 'C': [[(1, .8), (.75, .98), (.4, 1), (.08, .8), (0, .5), (.08, .2), (.4, 0), (.75, .02), (1, .2)]], 'W': [[(0, 1), (.25, 0), (.5, .7), (.75, 0), (1, 1)]],
        'L': [[(0, 1), (0, 0), (.9, 0)]], 'A': [[(0, 0), (.5, 1), (1, 0)], [(.2, .38), (.8, .38)]], 'U': [[(0, 1), (0, .25), (.2, .03), (.5, 0), (.8, .03), (1, .25), (1, 1)]], 'D': [[(0, 0), (0, 1), (.6, .98), (.95, .75), (1, .5), (.95, .25), (.6, .02), (0, 0)]], 'M': [[(0, 0), (.1, 1), (.5, .3), (.9, 1), (1, 0)]], 'T': [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]]}


def neon_word(s, word, u0, z0, h, col, y=-.05, w=.62, gap=.24, r=.011):
    """letters of bent glass on a wall frame, from u0 on; returns where they end"""
    u = u0
    for ch in word:
        if ch == ' ': u += h * .55; continue
        k = .25 if ch == 'I' else w
        for st in NEON[ch]: s.tube([(u + a * h * k, y, z0 + b * h) for a, b in st], r, col, 8); a, b = st[0]; s.rod((u + a * h * k, y, z0 + b * h), (u + a * h * k, 0., z0 + b * h), .006, BLACK, 5)
        u += h * (k + gap)
    return u


def neon_shape(s, t, kind, u, z, k=1., y=-.07):
    """glass tube bent into a picture on a smoked back plate with its transformer and cord; s: the backing, t: the tubes. fleur, pennant, bottle, glass"""
    P = lambda L: [(u + a * k, y, z + b * k) for a, b in L]; Y, R_, G_, B_, W_ = (.98, .76, .30, 1), (.94, .20, .14, 1), (.34, .80, .44, 1), (.34, .56, .90, 1), (.96, .90, .76, 1); m = lambda L: [(-a, b) for a, b in L]
    if kind == 'fleur':
        t.tube(P([(0, -.06), (-.07, .04), (-.085, .12), (-.05, .20), (0, .29), (.05, .20), (.085, .12), (.07, .04), (0, -.06)]), .011, Y, 8)
        for f in (lambda L: L, m): t.tube(P(f([(.03, -.05), (.10, -.01), (.14, .08), (.19, .12), (.235, .08), (.225, .0), (.18, -.03), (.165, .02)])), .011, Y, 8); t.tube(P(f([(.03, -.10), (.06, -.16), (.12, -.20), (.14, -.16)])), .011, Y, 8)
        t.tube(P([(-.10, -.075), (.10, -.075)]), .013, Y, 8); t.tube(P([(0, -.10), (-.03, -.17), (0, -.25), (.03, -.17), (0, -.10)]), .011, Y, 8); W, H = .56, .64
    elif kind == 'pennant':
        t.tube(P([(-.30, -.16), (-.26, .16), (.0, .17), (.02, .22), (.08, .19), (.13, .22), (.15, .17), (.33, .17), (.20, .02), (.10, -.02), (-.30, -.16)]), .012, R_, 8); t.tube(P([(-.20, -.06), (-.16, .08), (-.10, -.03), (-.05, .09), (.0, .0), (.05, .09)]), .010, W_, 8); W, H = .76, .50
    elif kind == 'bottle':
        t.tube(P([(-.20, -.24), (-.20, .02), (-.16, .09), (-.14, .25), (-.08, .25), (-.06, .09), (-.02, .02), (-.02, -.24), (-.20, -.24)]), .011, G_, 8); [t.tube(P([(.04 + .035 * i, -.16 + .11 * j + .025 * math.sin(i * 1.3)) for i in range(8)]), .010, B_, 8) for j in range(3)]; t.tube(P([(-.17, -.14), (-.05, -.14)]), .010, Y, 8); W, H = .64, .62
    else:
        t.tube(P([(-.16, .20), (.16, .20), (0, .0), (-.16, .20)]), .011, B_, 8); t.tube(P([(0, .0), (0, -.20)]), .011, B_, 8); t.tube(P([(-.10, -.20), (.10, -.20)]), .011, B_, 8); t.tube(P([(.02, .10), (.14, .27)]), .009, R_, 7); t.lump(P([(.05, .14)])[0], .022, G_, noise=0, n=9, m=6); W, H = .46, .58
    W *= k; H *= k; s.box((u, -.018, z + .02 * k), (W, .022, H), (.10, .10, .11, 1), ch=.006); s.box((u, -.045, z + .02 * k - H / 2 + .03), (W * .5, .05, .06), BLACK, ch=.005); [s.rod((u + a * W * .3, -.02, z + b * H * .3), (u + a * W * .3, y, z + b * H * .3), .005, (.5, .5, .5, 1), 5) for a in (-1, 1) for b in (-1, 1)]; return W, H


def tin_ceiling(s, x0, x1, y0, y1, z, pitch=.60, col=(.42, .36, .29, 1), skip=()):
    """pressed tin under a ceiling at z: a bead round every square, a stepped panel and a rosette in it. Squares in `skip` (i, j) have been replaced by plain sheet"""
    nx, ny = max(1, round((x1 - x0) / pitch)), max(1, round((y1 - y0) / pitch)); dx, dy = (x1 - x0) / nx, (y1 - y0) / ny; g = random.Random(4)
    for i in range(nx + 1): s.prism([(-.014, 0), (0, -.016), (.014, 0)], y1 - y0, shade(col, 1.06), 'y', (x0 + dx * i, (y0 + y1) / 2, z))
    for j in range(ny + 1): s.prism([(-.014, 0), (0, -.016), (.014, 0)], x1 - x0, shade(col, 1.06), 'x', ((x0 + x1) / 2, y0 + dy * j, z))
    for i in range(nx):
        for j in range(ny):
            cx, cy = x0 + dx * (i + .5), y0 + dy * (j + .5); c = shade(col, g.uniform(.90, 1.08))
            if (i, j) in skip: s.box((cx, cy, z - .004), (dx - .03, dy - .03, .006), shade(col, g.uniform(.80, .92)), ch=0); continue
            sq = lambda f, q: [(cx + a * dx * f, cy + b * dy * f, z - q) for a, b in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]; R_ = [sq(.86, 0), sq(.78, .020), sq(.68, .020), sq(.60, .006)]
            V = [p for r in R_ for p in r]; s.add(V, [[4 * a + (b + 1) % 4, 4 * a + b, 4 * a + 4 + b, 4 * a + 4 + (b + 1) % 4] for a in range(3) for b in range(4)], c, closed=False)
            s.lathe([(0, -.034), (.03, -.030), (.045, -.012), (.085, -.020), (.11, -.014), (.12, 0)], c, 12, 'z', (cx, cy, z)); [s.lump((cx + a * dx * .24, cy + b * dy * .24, z - .004), .022, c, k=.6, noise=0, n=7, m=4) for a in (-1, 1) for b in (-1, 1)]


def gator_head(s, c=(.30, .32, .20, 1)):
    """on a wall frame: a gator's head on its plaque, jaws open, looking to -u"""
    s.prism([(-.44, -.17), (.44, -.17), (.50, 0), (.44, .17), (-.44, .17), (-.50, 0)], .035, WOOD, 'y', (0, -.018, 0)); H = [(.30, .13, .12), (.16, .15, .13), (.02, .12, .10), (-.12, .085, .060), (-.28, .070, .045), (-.42, .075, .045), (-.48, .050, .030)]
    for up in (1, -1):
        rings = []
        for x, w, h in H:
            lift = .035 + (.30 - x) * .10 if x < .18 else .018; n = 10; rings.append([(x, -.17 + w * math.cos(a), (.02 + (lift if up > 0 else -lift)) + up * h * (1. if up > 0 else .55) * max(0, math.sin(a))) for a in [math.pi * i / (n - 1) for i in range(n)]])
        rings = rings if up < 0 else [r[::-1] for r in rings]; s.loft(rings, c if up > 0 else shade(c, 1.25)); 
        for i in range(9):
            x = -.02 - .05 * i
            for k in (-1, 1): w = .085 if x < -.1 else .10; z = .02 + up * (.035 + (.30 - x) * .10); s.lathe([(.009, 0), (.006, .018), (0, .034)], BONE, 7, 'z', (x, -.17 + k * w * .85, z - .002 if up < 0 else z - .032)) if up < 0 else s.lathe([(0, -.030), (.006, -.014), (.009, .004)], BONE, 7, 'z', (x + .02, -.17 + k * w * .85, z))
    [(s.lump((.15, -.17 + k * .085, .20), .038, c, noise=0, n=10, m=7), s.lump((.135, -.17 + k * .110, .205), .017, (.80, .58, .16, 1), noise=0, n=9, m=6)) for k in (-1, 1)]; g = random.Random(2); [s.lump((g.uniform(-.05, .28), -.17 + g.uniform(-.09, .09), .175), .018, shade(c, .85), k=.7, noise=.1, seed=i, n=7, m=4) for i in range(22)]; s.box((.33, -.10, .03), (.10, .20, .24), shade(c, .8), ch=.03)
