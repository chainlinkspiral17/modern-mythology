"""deep_graustark.py - THE OUTDOORS OF GRAUSTARK (Volume 5), draft 1, 2027-01-01.

A river town of old wooden houses, brick shops and live oaks hung with moss, for the sets that are painted from every side
(St. Jude's on its Sunday, the park by the Old Armory).

  Town          the ground: one asphalt bed and, on it, blocks with their kerbs (a real quarter turn at each corner), walks, lawns. A lot on
                a side of a block brings its house, its concrete drive all the way to the road, its front walk, fence, yard and back yard
  cottage       a raised wooden house with a gallery the whole way along its front
  shop          a brick shop: a front with a recessed door and a lit room behind the glass, an awning, windows upstairs, four real sides
  live_oak      a trunk that forks low, limbs that go out level, separate clouds of leaves, moss hanging from them
  limousine     the old saloon drawn out by a door
  iron_fence, park_bench, park_lamp, courses (cut stone)

Blender Z-up, metres. House frame as in deep_out: u to the right as you look at the front, v out of it toward you.
"""
import math
import random

from . import deep_out as O
from . import deep_gallatin as G
from .deep_desert import noise, smooth
from .deep_river import leafy, _moss
from .deep_street import walk_run, drive, WALK, KERB
from .deep_suburb import sheet, turf
from .deep_works import Shape, shade, lerp, car, BLACK, STEEL

ROAD = (.17, .17, .175, 1.)
IRON = (.10, .10, .11, 1.)
TURF = (.27, .36, .15, 1.)
MOSS = (.50, .50, .40, 1.)
LEAVES = ((.20, .30, .13, 1.), (.25, .35, .15, 1.), (.30, .38, .17, 1.), (.17, .26, .12, 1.))
OAKBARK = (.30, .24, .19, 1.)
BRICK = ((.50, .25, .17, 1.), (.56, .32, .22, 1.), (.44, .22, .16, 1.), (.60, .42, .30, 1.))
WALLS = ((.84, .82, .76, 1.), (.80, .76, .64, 1.), (.68, .72, .68, 1.), (.84, .80, .72, 1.), (.72, .70, .62, 1.), (.66, .71, .74, 1.), (.78, .70, .58, 1.))
ROOFS = ((.34, .33, .33, 1.), (.40, .33, .28, 1.), (.46, .47, .47, 1.), (.30, .29, .29, 1.))
WHITE = (.86, .85, .81, 1.)
W = 2.45                                    # kerb face to the inner edge of the walk
R = 2.0                                     # the corner's radius


# ════════════════════════════════════════════════════════════════
# TREES
# ════════════════════════════════════════════════════════════════
VOID = []                                   # fn(x, y, z) -> True inside a building: no bough grows in there


def prune(s):
    """takes out of a tree's mesh what would stand inside a building"""
    if not VOID: return s
    k = []
    for f in s.f: m = [sum(s.v[i][j] for i in f) / len(f) for j in range(3)]; k.append(not any(q(*m) for q in VOID))
    s.f, s.c = [f for f, a in zip(s.f, k) if a], [c for c, a in zip(s.c, k) if a]
    u = sorted({i for f in s.f for i in f}); n = {i: j for j, i in enumerate(u)}; s.v = [s.v[i] for i in u]; s.f = [[n[i] for i in f] for f in s.f]
    return s


def unletter(name):
    """deep_gallatin.water_tower paints its own town's name on the tank: a tower in any other town goes bare"""
    import bpy
    o = bpy.data.objects.get(name + "_Letters")
    if o: bpy.data.objects.remove(o, do_unlink=True)


def live_oak(name, x, y, z=0., h=11., spread=9., r=.62, seed=0, detail=1, moss=1., leaf=LEAVES, lean=(0., 0.)):
    """detail 2 near, 1 across a street, 0 far. Three meshes: <name>_Wood, _Leaves, _Moss"""
    g = random.Random(seed * 7 + 5)
    s, L, M = Shape(name + "_Wood", 60), Shape(name + "_Leaves", 60), Shape(name + "_Moss", 60)
    n = (22, 12, 7)[2 - detail] if detail else 7
    ph, fork = g.uniform(0, 6.28), h * g.uniform(.17, .22)
    ring = lambda zz, q, amp, ox=0., oy=0.: [(x + ox + r * q * (1 + amp * math.cos(5 * a + ph) + amp * .5 * math.cos(3 * a - ph)) * math.cos(a), y + oy + r * q * (1 + amp * math.cos(5 * a + ph) + amp * .5 * math.cos(3 * a - ph)) * math.sin(a), z + zz) for a in [2 * math.pi * k / n for k in range(n)]]
    s.loft([ring(-.5, 2.1, .30), ring(.05, 1.75, .28), ring(.45, 1.30, .18), ring(fork * .6, 1.0, .10, lean[0] * .5, lean[1] * .5), ring(fork, 1.12, .12, *lean), ring(fork + r * .9, .62, .1, *lean)], OAKBARK)
    m = (4, 6, 8)[detail]
    tips = []
    c0 = (x + lean[0], y + lean[1], z + fork)
    for i in range(m):
        a = ph + 2 * math.pi * i / m + g.uniform(-.25, .25)
        far = spread * (g.uniform(.66, .90) if i % 3 else g.uniform(.34, .48))
        rise = h * (g.uniform(.26, .40) if i % 3 else g.uniform(.50, .60))
        P, b = [], g.uniform(-.35, .35)
        k = (3, 4, 6)[detail]
        for j in range(k + 1):
            t = j / k
            d = far * t
            aa = a + b * t * t
            P.append((c0[0] + d * math.cos(aa), c0[1] + d * math.sin(aa), c0[2] + .15 * r + rise * (t ** 1.25) * (1 - .22 * t * (1 if i % 3 else 0)) + g.uniform(-.12, .12) * (0 < j)))
        R_ = [r * .46 * (1 - .74 * j / k) for j in range(k + 1)]
        s.tube(P, R_, shade(OAKBARK, g.uniform(.88, 1.12)), (4, 6, 9)[detail])
        tips.append(P[-1])
        if detail:
            for j in range(1 if detail == 2 else 2, k):
                for w in ((-1, 1) if detail == 2 else (g.choice((-1, 1)),)):
                    e = a + w * g.uniform(.6, 1.15)
                    q = far * g.uniform(.24, .40)
                    c = (P[j][0] + q * math.cos(e), P[j][1] + q * math.sin(e), P[j][2] + h * g.uniform(.05, .17))
                    mid = tuple((P[j][v] + c[v]) / 2 + (0, 0, -.12)[v] for v in range(3))
                    s.tube([P[j], mid, c], [R_[j] * .55, R_[j] * .38, R_[j] * .18], shade(OAKBARK, g.uniform(.86, 1.1)), (4, 5, 6)[detail])
                    tips.append(c)
    top = h * .96
    N = (9, 22, 40)[detail]
    for i in range(N):                                                   # the crown closes over the limbs, clouds with sky between them
        a, q = i * 2.39996 + ph, math.sqrt((i + .6) / N) * spread * .98
        p = (c0[0] + q * math.cos(a) * g.uniform(.93, 1.07), c0[1] + q * math.sin(a) * g.uniform(.93, 1.07), z + fork + (top - fork) * (.30 + .60 * math.sqrt(max(0., 1 - (q / spread / 1.06) ** 2))) + g.uniform(-.04, .04) * h)
        if detail and min(math.dist(p, t) for t in tips) < spread * .13: continue
        if detail:
            e = min(tips, key=lambda t: math.dist(p, t))
            s.tube([e, tuple((e[j] + p[j]) / 2 + (0, 0, -.15)[j] for j in range(3)), p], [r * .10, r * .07, r * .03], shade(OAKBARK, .95), 4)
        tips.append(p)
    for i, p in enumerate(tips):
        q = spread * (g.uniform(.155, .215) if detail else g.uniform(.27, .36))
        c = g.choice(leaf)
        k = .9 + .18 * (p[2] - z - fork) / h
        if detail: leafy(L, (p[0], p[1], p[2] + q * .15), q, shade(c, k), seed=seed * 100 + i, k=.64, n=6 if detail == 2 else 4, sprigs=6 if detail == 2 else 2)
        else: L.lump((p[0], p[1], p[2]), q, shade(c, k * g.uniform(.86, 1.1)), k=.62, noise=.28, seed=seed * 100 + i, n=8, m=5, rough=.10)
        if moss and g.random() < (.55, .75, .9)[detail] * moss:
            for w in range((1, 1, 3)[detail]):
                e = g.uniform(0, 6.28)
                o = q * g.uniform(.3, .85)
                ln = g.uniform(.7, 1.9) * (1 if detail else 1.3) * (.6 + h / 22)
                _moss(M, p[0] + o * math.cos(e), p[1] + o * math.sin(e), p[2] - q * .18, ln, (.16, .10, .075)[detail] * (.8 + h / 40), seed * 31 + i * 3 + w, MOSS)
    for q in (s, L, M): prune(q).emit()
    return tips


def small_tree(name, x, y, z=0., h=6., spread=2.6, r=.13, seed=0, detail=1, leaf=LEAVES, flowers=None):
    """a magnolia, a citrus, a young oak: one stem that forks at breast height, an egg of separate leaf masses"""
    g = random.Random(seed * 11 + 3)
    s, L = Shape(name + "_Wood", 60), Shape(name + "_Leaves", 60)
    f = h * .24
    s.tube([(x, y, z - .3), (x, y, z + .1), (x + .04, y, z + f)], [r * 1.5, r * 1.15, r], OAKBARK, 9)
    N = (12, 30, 54)[detail]
    for i in range(N):
        t = (i + .5) / N
        a = i * 2.39996
        zz = f + (h - f) * (.10 + .84 * t)
        q = spread * math.sqrt(max(.02, 1 - (2 * ((zz - f) / (h - f)) - .82) ** 2 * .80)) * (.55 + .45 * ((i * 7) % 5) / 4)
        p = (x + q * .86 * math.cos(a), y + q * .86 * math.sin(a), z + zz)
        if i % 3 == 0: s.tube([(x + .04, y, z + f + (zz - f) * .25), (x + q * .45 * math.cos(a), y + q * .45 * math.sin(a), z + f + (zz - f) * .72), p], [r * .55, r * .34, r * .12], shade(OAKBARK, g.uniform(.9, 1.1)), 5)
        leafy(L, p, h * g.uniform(.085, .125) * (1 if detail else 1.6), shade(g.choice(leaf), g.uniform(.9, 1.12)), seed=seed * 50 + i, k=.8, n=5, sprigs=5 if detail else 1)
        if flowers and i % 2: L.lump((p[0] + .3 * math.cos(a), p[1] + .3 * math.sin(a), p[2] + .2), .10, flowers, k=.6, noise=.2, seed=i, n=6, m=4)
    s.emit(); L.emit()


def bush(s, x, y, z, r, h, seed=0, col=None, flowers=None, fine=True):
    """a planted shrub in an open mesh s: three or four leaf masses from the ground up; flowers: heads of bloom over it"""
    g = random.Random(seed * 3 + 1)
    c = col or g.choice(LEAVES)
    k = 4 if fine else 2
    for i in range(k):
        a = 6.283 * i / k + g.uniform(-.4, .4)
        d = r * .42
        leafy(s, (x + d * math.cos(a), y + d * math.sin(a), z + h * g.uniform(.34, .5)), r * g.uniform(.58, .74), shade(c, g.uniform(.85, 1.1)), seed=seed * 9 + i, k=h / r / 1.5, n=5, sprigs=6 if fine else 2)
    leafy(s, (x, y, z + h * .66), r * .55, shade(c, 1.08), seed=seed * 9 + 7, k=.8, n=5, sprigs=6 if fine else 2)
    for i in range(int(16 * r) if flowers else 0):
        a, q = g.uniform(0, 6.283), r * math.sqrt(g.random()) * 1.02
        s.lump((x + q * math.cos(a), y + q * math.sin(a), z + h * (1.06 - .5 * (q / r) ** 2)), g.uniform(.05, .085), flowers, k=.7, noise=.25, seed=i + seed, n=6, m=4)


# ════════════════════════════════════════════════════════════════
# HOUSES AND SHOPS
# ════════════════════════════════════════════════════════════════
def cottage(name, cx, cy, front, *, w=11.4, d=9.0, wall=WALLS[0], roof=ROOFS[0], trim=WHITE, door=(.24, .30, .28, 1.), shut=(.20, .28, .26, 1.), seed=1, detail=2, z0=0., hip=False, B=.72, H=3.05, p=.58, pd=2.35, chimney=True, lit=(), rail=True, turned=False):
    """a raised wooden house of the river towns: brick piers, a gallery the whole way along, tall windows with shutters. The steps are in its middle"""
    rnd = random.Random(seed); S = O.Shape(O._house_frame(cx, cy, z0, front)); hu, hv = w / 2, d / 2; P1 = B + H; det = detail; dim = O.dim; five = w > 9.5
    WF = S.sub(lambda q: (q[0], hv + q[1], q[2])); WB = S.sub(lambda q: (-q[0], -hv - q[1], q[2])); WL = S.sub(lambda q: (-hu - q[1], q[0], q[2])); WR = S.sub(lambda q: (hu + q[1], -q[0], q[2]))
    fs = [a * w for a in ((-.37, -.19, .19, .37) if five else (-.30, .30))]; bd = -hu * .35; brick = (.46, .29, .22, 1.)
    wins = [('F', a, B + .52, 1.0, 1.95) for a in fs] + [(k, a, B + .78, 1.0, 1.6) for k in 'LR' for a in (-hv * .55, hv * .45)] + [('B', hu * .1, B + .9, 1.0, 1.3), ('B', hu * .62, B + .9, 1.0, 1.3)]
    F = {'F': (WF, hu), 'B': (WB, hu), 'L': (WL, hv), 'R': (WR, hv)}
    for k, (f, h) in F.items():
        holes = [(a, zb, ww, hh) for s, a, zb, ww, hh in wins if s == k] + ([(0., B, 1.05, 2.25)] if k == 'F' else [(bd, B, .88, 2.0)] if k == 'B' else [])
        O._wall(f, -h, h, B, P1, holes, 'siding', wall, det, rnd); f.box(-h - .02, h + .02, -.02, .05, B - .16, B + .06, trim, skip=('-v',))
        if det: [f.box(g * (h - .13), g * (h + .035), -.02, .04, B, P1, trim, skip=('-v',)) for g in (-1, 1)]; f.box(-h, h, 0., .045, P1 - .24, P1, trim, skip=('-v',))
        m = max(2, int(h * 2 / 2.3))                                     # what it stands on: piers, and the dark between them
        f.box(-h + .05, h - .05, -.45, -.35, -.3, B - .1, (.13, .12, .11, 1.)); [f.box(lerp(-h + .02, h - .47, i / m), lerp(-h + .47, h - .02, i / m), -.40, .02, -.3, B - .10, dim(brick, rnd.uniform(.9, 1.1))) for i in range(m + 1)]
    for i, (s, a, zb, ww, hh) in enumerate(wins): O._window(F[s][0], a, zb, ww, hh, rnd=rnd, lit=i in lit, detail=det, shutter=shut if s == 'F' or (s in 'LR' and det > 1) else None, trim=trim)
    O._door(WF, 0., B, 1.05, 2.25, door, det, lite=True, lit='door' in lit); O._door(WB, bd, B, .88, 2.0, dim(door, 1.2), det, lite=True); WB.box(bd - .7, bd + .7, 0, 1.0, B - .18, B - .05, O.WOOD); [WB.box(bd - .6, bd + .6, 1.0 + .3 * i, 1.32 + .3 * i, -.2, (B - .05) * (1 - (i + 1) / 4), dim(O.WOOD, .95)) for i in range(3)]; [WB.box(bd + k * .62 - .05, bd + k * .62 + .05, .86, .96, -.3, B + .8, trim) for k in (-1, 1)]; WB.box(bd - .67, bd + .67, .87, .95, B - .30, B - .18, dim(O.WOOD, .8))
    top = P1 + (min(hu, hv) if hip else hv) * p + .17
    if hip: O._roof_hip(S, -hu, hu, -hv, hv, P1, p, roof, det, e=.50)
    else: O._roof_gable(S.sub(lambda q: (q[1], q[0], q[2])), hv, P1, p, -hu, hu, roof, det, e=.42); [O._gable_wall(f, hv, P1, p, 'siding', wall, det) for f in (WL, WR)]
    # the gallery
    S.box(-hu, hu, hv, hv + pd, B - .17, B - .04, O.WOOD); S.box(-hu, hu, hv + pd - .06, hv + pd + .01, B - .34, B - .15, trim); zb = B + 2.55; us = [lerp(-hu + .12, hu - .12, i / (5 if five else 3)) for i in range(6 if five else 4)]
    for u in us:
        S.box(u - .22, u + .22, hv + pd - .48, hv + pd - .04, -.3, B - .17, dim(brick, rnd.uniform(.9, 1.1)))
        if turned: S.lathe(u, hv + pd - .16, B - .04, [(.15, 0), (.15, .10), (.11, .14), (.125, .5), (.095, zb - B - .22), (.13, zb - B - .18), (.15, zb - B - .08), (.15, zb - B + .04)], trim, 12)
        else: S.box(u - .075, u + .075, hv + pd - .235, hv + pd - .085, B - .04, zb, trim); S.box(u - .11, u + .11, hv + pd - .27, hv + pd - .05, B - .04, B + .16, trim); S.box(u - .11, u + .11, hv + pd - .27, hv + pd - .05, zb - .14, zb, trim)
        if det > 1:
            for k in (-1, 1):
                if abs(u + k * .3) < hu: S.prism([(u + k * .07, zb), (u + k * .46, zb), (u + k * .36, zb - .10), (u + k * .16, zb - .18), (u + k * .07, zb - .42)], 'v', hv + pd - .18, hv + pd - .13, trim)
    S.box(-hu, hu, hv + pd - .25, hv + pd - .07, zb, zb + .22, trim); [S.box(u, u + .10, hv, hv + pd - .1, zb, zb + .22, trim) for u in (-hu, hu - .10)]
    O._shed_roof(S, -hu - .28, hu + .28, hv, hv + pd + .30, P1 + .10, zb + .30, roof, det)
    S.box(-hu, hu, hv, hv + pd - .1, zb + .20, zb + .24, (.62, .68, .68, 1.))                     # the gallery's ceiling
    gaps = [(us[i] + .09, us[i + 1] - .09) for i in range(len(us) - 1) if i != (len(us) - 1) // 2]
    if rail and det:
        for a, b in gaps:
            S.box(a, b, hv + pd - .20, hv + pd - .12, B + .78, B + .86, trim); S.box(a, b, hv + pd - .19, hv + pd - .13, B + .10, B + .16, trim); n = max(3, int((b - a) / (.15 if det > 1 else .30))); [S.box(lerp(a, b, (i + .5) / n) - .018, lerp(a, b, (i + .5) / n) + .018, hv + pd - .175, hv + pd - .145, B + .16, B + .78, trim) for i in range(n)]
        for k in (-1, 1): u = k * (hu - .12); S.box(u - .04, u + .04, hv + .05, hv + pd - .24, B + .78, B + .86, trim); [S.box(u - .018, u + .018, hv + .2 + .17 * i, hv + .236 + .17 * i, B - .04, B + .78, trim) for i in range(int((pd - .4) / .17))]
    n = 4; st = us[len(us) // 2] - .16; [S.box(-st, st, hv + pd + .30 * i, hv + pd + .33 + .30 * i, -.3, (B - .04) * (1 - (i + 1) / (n + 1)), dim(O.WOOD, 1. if i % 2 else .93)) for i in range(n)]
    if det: [S.tube([(k * st, hv + pd - .12, B + .84), (k * st, hv + pd + .30 * n, .92), (k * st, hv + pd + .30 * n, -.1)], .03, trim, 6) for k in (-1, 1)]
    if chimney: u, v = hu * .34, -hv * .30; zt = P1 + (hv - abs(v)) * p; S.box(u - .38, u + .38, v - .34, v + .34, zt - .6, top + .9, brick); S.box(u - .45, u + .45, v - .41, v + .41, top + .9, top + 1.04, dim(brick, .85)); S.lathe(u, v, top + 1.04, [(.13, 0), (.11, .3), (0, .3)], (.60, .40, .30, 1.), 8)
    if det:
        k = rnd.choice((-1, 1)); u = k * hu * .62                         # two chairs on the gallery, a fern at the door
        for e in (-.45, .45): c = S.at(u + e, hv + .85, B - .04, yaw=rnd.uniform(-.25, .25)); c.box(-.28, .28, -.26, .26, .36, .41, dim(trim, .8)); c.prism([(-.24, .38), (-.44, 1.08), (-.48, 1.06), (-.30, .36)], 'u', -.28, .28, dim(trim, .8)); [c.box(q - .025, q + .025, t - .025, t + .025, 0, .37, dim(trim, .75)) for q in (-.25, .25) for t in (-.22, .22)]; [c.tube([(q, -.30, .62), (q, .24, .60), (q, .24, .38)], .022, dim(trim, .75), 5) for q in (-.29, .29)]
        S.lathe(-k * .95, hv + .42, B - .04, [(.13, 0), (.19, .30), (.21, .32), (.17, .33), (0, .31)], (.56, .32, .22, 1.), 12)
        for i in range(11): a = .57 * i; S.tube([(-k * .95, hv + .42, B + .28), (-k * .95 + .22 * math.cos(a), hv + .42 + .22 * math.sin(a), B + .62), (-k * .95 + .42 * math.cos(a), hv + .42 + .42 * math.sin(a), B + .44)], (.03, .045, .006), (.26, .38, .16, 1.), 4)
    S.emit(name); return S


def shop(name, cx, cy, front, *, w=9., d=14., stories=1, col=BRICK[0], trim=(.70, .64, .52, 1.), awning=(.24, .34, .28, 1.), door=(.26, .20, .15, 1.), seed=1, detail=2, z0=.15, step=0, side_bays=3, lit=True, canopy=False, flat_sides=''):
    """a brick shop of the twenties. step: 0 a straight parapet, 1 a raised middle, 2 steps. canopy: a flat roof on rods over the walk in place of the awning. No lettering anywhere"""
    rnd = random.Random(seed); S = O.Shape(O._house_frame(cx, cy, z0, front)); hu, hv = w / 2, d / 2; dim = O.dim; det = detail; G1, U = 4.1, 3.5; T = G1 + U * (stories - 1); TP = T + .9
    WF = S.sub(lambda q: (q[0], hv + q[1], q[2])); WB = S.sub(lambda q: (-q[0], -hv - q[1], q[2])); WL = S.sub(lambda q: (-hu - q[1], q[0], q[2])); WR = S.sub(lambda q: (hu + q[1], -q[0], q[2]))
    a, b = -hu + .50, hu - .50; dr = 0. if w < 11 else -hu * .30; GL, WD = (.16, .20, .22, 1.), dim(door, 1.2); IN = (.74, .62, .42, 1.) if lit else (.34, .30, .26, 1.)
    ups = [(lerp(a, b, (i + .5) / n), G1 + .95 + U * j, 1.05, 1.75) for j in range(stories - 1) for n in (max(2, int(w / 2.6)),) for i in range(n)]
    O._wall(WF, -hu, hu, 0, TP, [((a + b) / 2, 0, b - a, 3.35)] + ups, 'brick', col, det, rnd)
    sides = [(-hv + d * (i + .5) / side_bays, 1.3 + (G1 - .35 + U * (j - 1) if j else 0), 1.0, 1.45) for i in range(side_bays) for j in range(stories)]
    for f, k in ((WL, 'L'), (WR, 'R')): hs = [] if k in flat_sides else sides; O._wall(f, -hv, hv, 0, TP, hs, 'brick', dim(col, .96), det, rnd); [O._window(f, *q, rnd=rnd, detail=min(det, 1), trim=dim(trim, .9)) for q in hs]
    bh = [(hu * .45, 1.5, 1.0, 1.2)] + [(u, G1 + .95 + U * j, 1.0, 1.5) for j in range(stories - 1) for u in (-hu * .5, hu * .45)]; O._wall(WB, -hu, hu, 0, TP, bh + [(-hu * .4, 0, 1.0, 2.15)], 'brick', dim(col, .92), det, rnd); [O._window(WB, *q, rnd=rnd, detail=min(det, 1), trim=dim(trim, .9)) for q in bh]; O._door(WB, -hu * .4, 0, 1.0, 2.15, dim(door, .9), det)
    for q in ups: O._window(WF, *q, rnd=rnd, detail=det, trim=trim, lit=rnd.random() < .2); WF.box(q[0] - .72, q[0] + .72, 0, .09, q[1] + q[3] + .10, q[1] + q[3] + .30, trim, skip=('-v',))
    # the shop's front: kick boards, panes set back, the door in its recess, the room behind them
    rc, dw = 1.15, 1.9; da, db = dr - dw / 2, dr + dw / 2; zt = 2.55
    S.box(a, b, hv - 4.6, hv - .02, -.08, .02, (.34, .25, .18, 1.)); S.box(a, b, hv - 4.7, hv - 4.55, 0, 3.35, IN); S.box(a, b, hv - 4.6, hv - .05, 3.33, 3.40, dim(IN, .8)); [S.box(u, u + .05, hv - 4.6, hv - .05, 0, 3.35, dim(IN, .9)) for u in (a - .05, b)]
    for u0, u1, o in ((a, da, -.10), (db, b, -.10)):
        WF.box(u0, u1, o - .12, o + .02, 0, .55, WD); WF.box(u0, u1, o - .10, o + .06, .55, .62, trim); n = max(1, int(round((u1 - u0) / 1.5)))
        for i in range(n + 1): u = lerp(u0 + .03, u1 - .03, i / n); WF.box(u - .03, u + .03, o - .08, o, .62, 3.3, WD)
        for zz in (zt, 3.27): WF.box(u0, u1, o - .08, o, zz - .035, zz + .035, WD)
        WF.box(u0 + .02, u1 - .02, o - .9, o - .12, .42, .48, dim(WD, .8))                              # the show window's floor and what stands in it
        for i in range(max(1, int((u1 - u0) / .8))): u = u0 + .4 + .8 * i; hh = rnd.uniform(.25, .95); WF.box(u - .2, u + .2, o - .7, o - .35, .48, .48 + hh, rnd.choice(((.56, .42, .28, 1.), (.40, .44, .42, 1.), (.62, .54, .40, 1.), (.44, .24, .18, 1.))))
    for k, u in ((-1, da), (1, db)): WF.box(u - .03, u + .03, -rc, -.10, 0, .55, WD); WF.box(u - .03, u + .03, -rc, -.10, 3.24, 3.3, WD); WF.box(u - .03, u + .03, -rc, -.10, zt - .035, zt + .035, WD)
    WF.box(da, db, -rc - .05, -rc, 0, 2.5, WD); WF.box(dr - .48, dr + .48, -rc - .01, -rc + .05, .02, 2.2, door); WF.box(dr - .34, dr + .34, -rc + .045, -rc + .06, .85, 2.02, GL); WF.box(da, db, -rc - .05, -rc + .02, 2.2, 2.3, WD); WF.box(dr + .36, dr + .42, -rc + .05, -rc + .10, .95, 1.15, O.GALV)
    for u in (lerp(a, b, .2), lerp(a, b, .75)): S.box(u - .9, u + .9, hv - 4.5, hv - 4.1, 0, 2.3, dim(IN, .62)); [S.box(u - .85, u + .85, hv - 4.12, hv - 4.02, .5 + .55 * i, .55 + .55 * i, dim(IN, .9)) for i in range(4)]
    for u in (-hu, hu - .5): WF.box(u, u + .5, 0., .10, 0, 3.55, dim(col, 1.08), skip=('-v',)); WF.box(u - .0, u + .5, 0., .14, 0, .5, trim, skip=('-v',))
    WF.box(-hu, hu, 0., .14, 3.40, 3.58, trim, skip=('-v',)); WF.box(-hu + .3, hu - .3, 0., .07, 3.66, 4.06, dim(trim, .82), skip=('-v',))                  # the blank sign band
    WF.box(-hu - .04, hu + .04, -.05, .20, TP - .55, TP - .38, trim); WF.box(-hu - .02, hu + .02, -.03, .10, TP - .64, TP - .55, dim(col, 1.1)); n = int(w / .42) if det else 0; [WF.box(-hu + w * (i + .5) / n - .07, -hu + w * (i + .5) / n + .07, 0., .13, TP - .80, TP - .62, dim(col, 1.12), skip=('-v',)) for i in range(n)]
    for k, q in enumerate(() if not step else ((.34, .55),) if step == 1 else ((.72, .35), (.40, .72))): S.box(-hu * q[0], hu * q[0], hv - .30, hv + .02 + .015 * k, TP - .02, TP + q[1], col); S.box(-hu * q[0] - .06, hu * q[0] + .06, hv - .36, hv + .08, TP + q[1], TP + q[1] + .09, trim)
    for u0, u1, v0, v1 in ((-hu, hu, hv - .3, hv), (-hu, hu, -hv, -hv + .3), (-hu, -hu + .3, -hv, hv), (hu - .3, hu, -hv, hv)): q = .012 if u1 - u0 < 1 else 0; S.box(u0 - .05 - q, u1 + .05 + q, v0 - .05 + 2 * q, v1 + .05 - 2 * q, TP, TP + .08 - q, trim); e = .02 if u1 - u0 < 1 else .01; S.box(u0 + e, u1 - e, v0 + e, v1 - e, T - .1, TP, dim(col, .9))
    S.box(-hu + .2, hu - .2, -hv + .2, hv - .2, T - .12, T, (.24, .24, .24, 1.)); S.box(hu * .1, hu * .1 + 1.5, -hv * .3, -hv * .3 + 1.2, T, T + 1.0, O.GALV); S.lathe(-hu * .4, -hv * .45, T, [(.14, 0), (.14, .7), (.24, .74), (.1, .95), (0, .96)], O.GALV, 10); S.box(-hu * .62, -hu * .62 + .6, hv * .2, hv * .2 + .6, T, TP + .8, dim(col, .8))
    if canopy:
        S.box(-hu, hu, hv, hv + 2.1, 3.10, 3.24, trim); S.box(-hu - .02, hu + .02, hv + 2.08, hv + 2.14, 3.02, 3.34, dim(trim, .8)); [S.tube([(u, hv + 1.95, 3.24), (u, hv + .02, G1 + .5)], .022, O.IRON, 5) for u in (-hu + .5, 0., hu - .5)]
    elif awning:
        n = int(w / .5); zh, zl, out_ = 3.15, 2.45, 1.55
        for i in range(n):
            u0, u1 = -hu + .25 + (w - .5) * i / n, -hu + .25 + (w - .5) * (i + 1) / n; S.prism([(hv + .02, zh), (hv + out_, zl), (hv + out_, zl - .26), (hv + out_ - .03, zl - .26), (hv + out_ - .03, zl - .03), (hv + .02, zh - .05)], 'u', u0 + .002, u1 - .002, awning if i % 2 else dim(awning, 1.45))
        for u in (-hu + .25, hu - .25): S.prism([(hv + .02, zh - .05), (hv + out_ - .03, zl - .03), (hv + .02, zl - .03)], 'u', u - .01, u + .01, awning)
    S.emit(name); return S


def shed(name, cx, cy, front, w=3., d=2.6, col=(.50, .42, .32, 1.), roof=(.44, .42, .40, 1.), z0=0., seed=0):
    rnd = random.Random(seed); S = O.Shape(O._house_frame(cx, cy, z0, front)); hu, hv = w / 2, d / 2; F = [S.sub(lambda q: (q[0], hv + q[1], q[2])), S.sub(lambda q: (-q[0], -hv - q[1], q[2])), S.sub(lambda q: (-hu - q[1], q[0], q[2])), S.sub(lambda q: (hu + q[1], -q[0], q[2]))]
    for f, h in zip(F, (hu, hu, hv, hv)): O._wall(f, -h, h, -.1, 2.1, [(0, 0, .9, 1.8)] if f is F[0] else [], 'siding', col, 1, rnd)
    F[0].box(-.45, .45, -.10, -.04, 0, 1.8, O.dim(col, .8)); [O._gable_wall(f, hu, 2.1, .5, 'siding', col, 0, vent=False) for f in F[:2]]; O._roof_gable(S, hu, 2.1, .5, -hv, hv, roof, 0, e=.25, gut=False, rake=.2); S.emit(name)


# ════════════════════════════════════════════════════════════════
# THE GROUND
# ════════════════════════════════════════════════════════════════
def far_walk(s, along, v0, v1, a0, a1, seed, dips=()):
    """a walk that nobody comes near: long slabs, one where a drive crosses"""
    r, q = random.Random(seed), [a0]
    for c, e in sorted(dips): q += [c - .3, e + .3]
    q.append(a1)
    for i, (a, b) in enumerate(zip(q, q[1:])):
        d = i % 2; n = max(1, int((b - a) / 7)) if not d else 1
        for j in range(n):
            m, L = a + (b - a) * (j + .5) / n, (b - a) / n; c = ((m, (v0 + v1) / 2), (L - .03, v1 - v0)) if along == 'X' else (((v0 + v1) / 2, m), (v1 - v0, L - .03))
            if L > .05: s.box((*c[0], (.045 if d else .14) - .1), (*c[1], .2), shade(WALK, r.uniform(.94, 1.04)), ch=0)


KEYS = {'cottage': ('w', 'd', 'wall', 'roof', 'trim', 'door', 'shut', 'hip', 'B', 'H', 'p', 'chimney', 'lit', 'rail', 'turned'),
        'bungalow': ('w', 'd', 'kind', 'style', 'wall', 'roof', 'door', 'stone', 'porch', 'lit', 'B', 'H', 'p', 'shutters', 'cooler', 'chimney', 'aerial', 'posts', 'rail'),
        'shop': ('w', 'd', 'stories', 'col', 'trim', 'awning', 'door', 'step', 'side_bays', 'canopy', 'flat_sides')}


class Block:
    """a block between streets: x0..x1, y0..y1 are its kerb faces. Sides S (y0) N (y1) W (x0) E (x1). lots: {'S': [dict(...)], ...};
    a lot: at (its middle along the side), house 'cottage' | 'bungalow' | 'shop' | None, and that builder's own keys; back: v of the house's front
    from the kerb; car 'L' | 'R' | None (the drive's side as you look at the house); fence 'picket' | 'mesh' | 'hedge' | None; width"""
    SG = {'S': 1, 'N': -1, 'E': 1, 'W': -1}
    FR = {'S': '-Y', 'N': '+Y', 'W': '-X', 'E': '+X'}

    def __init__(s, name, x0, x1, y0, y1, lots=None, seed=1, detail=1, grass=None, bare=(), cell=3.0, base=TURF, sides='SNWE', walks='SNWE'):
        s.n, s.b, s.lots, s.seed, s.det, s.grass, s.bare, s.cell, s.base, s.sides, s.walks = name, (x0, x1, y0, y1), lots or {}, seed, detail, grass, bare, cell, base, sides, walks

    def P(s, k, u, v):
        x0, x1, y0, y1 = s.b
        return {'S': (u, y0 + v), 'N': (u, y1 - v), 'W': (x0 + v, u), 'E': (x1 - v, u)}[k]

    def span(s, k): x0, x1, y0, y1 = s.b; return (x0, x1) if k in 'SN' else (y0, y1)

    def build(s, ground, kerbs, walks, drives):
        x0, x1, y0, y1 = s.b; g = random.Random(s.seed); D = {k: [] for k in 'SNWE'}; paths = []
        for k, ls in s.lots.items():
            for i, q in enumerate(ls):
                q.setdefault('back', 8.5); q.setdefault('seed', s.seed * 10 + i); kind = q.setdefault('house', 'cottage'); q.setdefault('car', None if kind == 'shop' else g.choice('LR')); q.setdefault('detail', s.det)
                w = q.setdefault('w', {'cottage': 11.4, 'bungalow': 10.4, 'shop': 9.}.get(kind, 9.)); q.setdefault('d', {'cottage': 9., 'bungalow': 7.6, 'shop': 14.}.get(kind, 9.))
                if q['car'] and kind != 'shop' and not q.get('nodrive'): c = q['at'] + s.SG[k] * (-1 if q['car'] == 'L' else 1) * (w / 2 + 1.72); q['drive'] = c; D[k].append((c - 1.65, c + 1.65))
                for c in q.get('dips', ()): D[k].append(c)
        # kerb: one closed run round the block
        def h(k, u):
            for a, b in D[k]:
                if a <= u <= b: return .03
                if a - .7 < u < a: return .03 + .12 * (a - u) / .7
                if b < u < b + .7: return .03 + .12 * (u - b) / .7
            return .15
        prof = lambda t: ((-.45, -.14), (-.45, .006), (-.06, -.012), (0., t * .6), (.035, t), (.16, t), (.16, -.14)); rings = []
        for k, fw in (('S', 1), ('E', 1), ('N', -1), ('W', -1)):
            a, b = s.span(k); a += R; b -= R; us = {a, b} | {a + (b - a) * i / max(1, int((b - a) / 8)) for i in range(int((b - a) / 8) + 1)}
            for c, e in D[k]: us |= {c - .7, c, e, e + .7}
            for u in sorted((u for u in us if a <= u <= b), reverse=fw < 0): rings.append([s.P(k, u, v) + (z,) for v, z in prof(h(k, u))])
            c = {'S': (x1 - R, y0 + R, -90), 'E': (x1 - R, y1 - R, 0), 'N': (x0 + R, y1 - R, 90), 'W': (x0 + R, y0 + R, 180)}[k]
            for i in range(1, 6): t = math.radians(c[2] + 15 * i); q = .05 if 2 <= i <= 4 else .15; rings.append([(c[0] + math.cos(t) * (R - v), c[1] + math.sin(t) * (R - v), z) for v, z in prof(q)])
        kerbs.loft([q[::-1] for q in rings + [rings[0]]], KERB, caps=False)
        # walks, and a cut corner at each end
        for j, k in enumerate('SNWE'):
            a, b = s.span(k)
            p, q = s.P(k, 0, .17), s.P(k, 0, W); v0, v1 = sorted((p[1], q[1]) if k in 'SN' else (p[0], q[0])); (walk_run if s.det else far_walk)(walks, 'X' if k in 'SN' else 'Y', v0, v1, a + W, b - W, s.seed * 7 + j, [(c, e) for c, e in D[k]])
        for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)):
            arc = [(cx + sx * (R - (R - .17) * math.cos(t)), cy + sy * (R - (R - .17) * math.sin(t))) for t in [math.pi / 2 * i / 6 for i in range(7)]]
            walks.prism(arc + [(cx + sx * W, cy + sy * .17), (cx + sx * W, cy + sy * W), (cx + sx * .17, cy + sy * W)], .24, shade(WALK, .98), 'z', (0, 0, .02))
        # the lots' concrete: a drive with no grass in it from the carport to the road, a front walk to the steps
        free = []
        for k, ls in s.lots.items():
            al = 'Y' if k in 'SN' else 'X'
            for q in ls:
                if 'drive' in q:
                    c = q['drive']; e = q['back'] - 5.2 if q['house'] == 'bungalow' else q['back'] + q['d'] * .55; f = s.P(k, c, e), s.P(k, c, W); i = 1 if al == 'Y' else 0; drive(drives, al, f[0][i], f[1][i], c, 3.3, .19, seed=q['seed'], z_end=.055); free.append((k, c - 1.7, c + 1.7, W + 1.1))
                    if q['house'] != 'bungalow': q['parked'] = s.P(k, c, q['back'] + 1.5)
                if q['house'] in ('cottage', 'bungalow'):
                    sg = s.SG[k]; u = q['at'] + sg * q.get('du', 0.); gg = {'L': -1, 'R': 1}.get(q['car'], 0); po = q.get('porch', 'shed')
                    if q['house'] == 'bungalow': u += sg * {'shed': -gg * q['w'] * .06 if gg else 0., 'gable': 0., 'stoop': gg * q['w'] * .10}[po]
                    e = q['back'] - (2.35 + 1.15 if q['house'] == 'cottage' else 2.1 + .55 if po != 'stoop' else 1.8); q['gate'] = u; f = s.P(k, u, e), s.P(k, u, W); i = 1 if al == 'Y' else 0; drive(drives, al, f[0][i], f[1][i], u, 1.15, .18, seed=q['seed'] + 3, bay=1.2, z_end=.14, fall=.5)
        free += [(k, c - .04, e + .04, W + 1.1) for k, ls in s.lots.items() for q in ls for c, e in q.get('dips', ())]
        # the lawn: it gives way where a drive falls to the walk
        def z(x, y):
            v = {'S': y - y0, 'N': y1 - y, 'W': x - x0, 'E': x1 - x}
            for k, a, b, e in free:
                if a - .01 < (x if k in 'SN' else y) < b + .01 and v[k] < e: return .0
            return .13 + .035 * smooth(W, W + 3, min(v.values())) + .012 * (noise(x * .3, y * .3, s.seed) - .5)
        X, Y = set(), set()
        for A, a, b in ((X, x0 + W, x1 - W), (Y, y0 + W, y1 - W)): m = max(1, int((b - a) / s.cell)); A |= {a + (b - a) * i / m for i in range(m + 1)}
        for k, a, b, e in free: (X if k in 'SN' else Y).update((a - .06, a, b, b + .06)); (Y if k in 'SN' else X).update((s.P(k, a, e)[1 if k in 'SN' else 0], s.P(k, a, e + .05)[1 if k in 'SN' else 0]))
        sheet(ground, sorted(X), sorted(Y), z, s.grass or (lambda x, y: turf(x, y, s.seed, s.base)), deep=.5)
        s.z = lambda x, y: z(x, y); s.houses(g)

    def houses(s, g):
        for k, ls in s.lots.items():
            for i, q in enumerate(ls):
                nm = f"{s.n}_{k}{i}"; kind, det = q['house'], q['detail']; fr = s.FR[k]; c = s.P(k, q['at'], q['back'] + q['d'] / 2); a = {x: y for x, y in q.items() if x in KEYS.get(kind, ())}
                if kind == 'cottage': cottage(nm, *c, fr, seed=q['seed'], detail=det, z0=.15, **a)
                elif kind == 'bungalow': G.bungalow(nm, *c, fr, seed=q['seed'], detail=det, z0=.16, car=q['car'], **a)
                elif kind == 'shop': shop(nm, *c, fr, seed=q['seed'], detail=det, z0=.14, **a)
                v, gt = W + .28, q.get('gate'); half = q.get('width', 16.) / 2; u0, u1 = q['at'] - half, q['at'] + half; cut = sorted(([(gt - .62, gt + .62)] if gt is not None else []) + ([(q['drive'] - 1.75, q['drive'] + 1.75)] if 'drive' in q else [])); runs, a0 = [], u0
                for p, e in cut: runs.append((a0, p)); a0 = e
                runs.append((a0, u1)); f = q.get('fence'); T = Shape(nm + "_Yard", 60)
                for j, (p, e) in enumerate(runs if f else ()):
                    if e - p < .5: continue
                    A, B = s.P(k, p, v), s.P(k, e, v)
                    if f == 'picket': G.picket_fence(f"{nm}_Fence_{j}", A, B, h=.95, seed=q['seed'] + j, z=.14, col=WHITE)
                    elif f == 'mesh': G.low_mesh_fence(f"{nm}_Fence_{j}", A, B, h=1.05, seed=q['seed'] + j, z=.14)
                    elif f == 'iron': S_ = Shape(f"{nm}_Fence_{j}"); iron_fence(S_, A, B, .14); S_.emit()
                    elif f == 'hedge': n = max(1, int((e - p) / .85)); [bush(T, *s.P(k, lerp(p, e, (m + .5) / n), v + .35), .14, .52, .95, seed=q['seed'] + m, col=LEAVES[q['seed'] % 4], fine=det > 1) for m in range(n)]
                if kind in ('cottage', 'bungalow') and det:
                    dp = q['back'] - (2.35 if kind == 'cottage' else 2.1); hw = q['w'] / 2
                    for m in range(int(hw * 2 / 1.25)):
                        u = q['at'] - hw + .6 + 1.25 * m
                        if gt is not None and abs(u - gt) < 1.3 or 'drive' in q and abs(u - q['drive']) < 2.2: continue
                        bush(T, *s.P(k, u, dp - .55), .14, g.uniform(.42, .62), g.uniform(.6, 1.0), seed=q['seed'] * 5 + m, flowers=g.choice((None, (.84, .80, .76, 1.), (.66, .26, .30, 1.))) if m % 2 else None, fine=det > 1)
                T.emit()

    def rng(s): return random.Random(s.seed + 99)


class Town:
    def __init__(s, name, x0, x1, y0, y1, hole=None): s.n, s.b, s.blocks, s.lines = name, (x0, x1, y0, y1), [], []

    def block(s, *a, **k): b = Block(*a, **k); s.blocks.append(b); return b

    def build(s, lines=(), cracks=(), patch=True):
        """lines: ((x, y), (x, y)) yellow middle lines"""
        x0, x1, y0, y1 = s.b; a = Shape(s.n + "_Asphalt", 60); m = lambda p, q, c: [p + (q - p) * i / max(1, int((q - p) / c)) for i in range(max(1, int((q - p) / c)) + 1)]
        sheet(a, m(x0, x1, 12.), m(y0, y1, 12.), lambda x, y: 0., lambda x, y: shade(ROAD, .92 + .16 * noise(x * .07, y * .07, 3)), deep=.6); a.emit()
        L, K, A, D = Shape(s.n + "_Lawns", 60), Shape(s.n + "_Kerbs", 40), Shape(s.n + "_Walks", 30), Shape(s.n + "_Drives", 30)
        for b in s.blocks: b.build(L, K, A, D)
        for q in (L, K, A, D): q.emit()
        P = Shape(s.n + "_Road_Lines", 60)
        for (ax, ay), (bx, by) in lines:
            n = math.dist((ax, ay), (bx, by)); u = ((bx - ax) / n, (by - ay) / n); v = (-u[1] * .06, u[0] * .06); P.add([(ax + v[0], ay + v[1], .006), (ax - v[0], ay - v[1], .006), (bx - v[0], by - v[1], .006), (bx + v[0], by + v[1], .006)], [[0, 1, 2, 3]], (.72, .56, .20, 1.), closed=False)
        from .deep_street import crack
        for i, (x, y, t, l) in enumerate(cracks): crack(P, x, y, t, l, .004, i)
        P.emit()


# ════════════════════════════════════════════════════════════════
# THINGS
# ════════════════════════════════════════════════════════════════
def iron_fence(s, p, q, z=0., h=1.15, step=.14, post=2.2, gap=()):
    """spear-headed bars between two rails from p to q (x, y); posts with balls. gap: (from, to) in metres left open"""
    L = math.dist(p, q); d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); runs, a = [], 0.
    for e in gap: runs.append((a, e[0])); a = e[1]
    runs.append((a, L))
    for a, b in runs:
        if b - a < .3: continue
        P = lambda u, v: (p[0] + d[0] * u, p[1] + d[1] * u, z + v)
        for v in (.14, h - .22): s.bar(P(a, v), P(b, v), .035, .022, IRON)
        n = max(1, int(round((b - a) / post)))
        for i in range(n + 1):
            u = lerp(a, b, i / n); s.box(P(u, h * .5), (.07, .07, h + .10), IRON, yaw=math.degrees(math.atan2(d[1], d[0])), ch=0); s.lump(P(u, h + .09), .055, IRON, noise=0, n=8, m=6)
        m = max(2, int((b - a) / step))
        for i in range(1, m):
            u = lerp(a, b, i / m); s.rod(P(u, .02), P(u, h - .05), .010, IRON, 4); s.lathe([(.008, h - .06), (.026, h - .02), (0, h + .07)], IRON, 4, c=P(u, 0))


def park_bench(s, x, y, z, yaw=0., seed=0, paint=(.26, .36, .28, 1.), missing=None):
    """slats on cast-iron ends, the sitter facing -y; chipped: bare wood where the paint went, an edge broken out of one slat"""
    g = random.Random(seed); bare = (.46, .38, .28, 1.)
    with s.at((x, y, z), yaw):
        for u in (-.82, 0., .82):
            s.tube([(u, -.27, 0), (u, -.24, .22), (u, -.27, .40), (u, .0, .42), (u, .20, .40), (u, .30, .62), (u, .38, .88)], [.030, .024, .028, .024, .028, .024, .020], IRON, 8); s.tube([(u, .20, .40), (u, .24, .20), (u, .34, .0)], [.026, .022, .030], IRON, 8); s.tube([(u, -.24, .20), (u, .0, .12), (u, .24, .20)], .014, IRON, 6)
            s.box((u, -.27, .012), (.10, .12, .024), IRON, ch=.005); s.box((u, .34, .012), (.10, .12, .024), IRON, ch=.005)
            if u: s.tube([(u, -.27, .41), (u, -.31, .58), (u, -.22, .66), (u, .10, .64), (u, .30, .68)], [.018, .022, .024, .020, .018], IRON, 8)
        for i in range(5):
            v = -.25 + .105 * i; zz = .445 + .004 * ((i - 2) ** 2)
            if i == missing: s.box((-.55, v, zz), (.66, .085, .030), shade(paint, .9), ch=.006, yaw=1.5); continue
            s.box((0, v, zz), (1.84, .085, .030), shade(paint, g.uniform(.86, 1.1)), ch=.006)
            for _ in range(5): u = g.uniform(-.85, .85); s.box((u, v + g.uniform(-.015, .015), zz + .0155), (g.uniform(.06, .22), g.uniform(.025, .06), .0025), shade(bare, g.uniform(.85, 1.15)), yaw=g.uniform(-6, 6), ch=0)
        for i in range(4):
            t = (i + .6) / 4; v, zz = .235 + .15 * t, .50 + .36 * t
            with s.at((0, v - .03, zz), roll=-20): s.box((0, 0, 0), (1.84, .026, .078), shade(paint, g.uniform(.86, 1.1)), ch=.006); [s.box((g.uniform(-.85, .85), -.0138, g.uniform(-.015, .015)), (g.uniform(.05, .20), .0025, g.uniform(.02, .05)), shade(bare, g.uniform(.85, 1.15)), ch=0) for _ in range(5)]


def park_lamp(s, x, y, z, h=3.5, broken=False, lit=True):
    """a fluted iron post on a stepped base, a glass globe in its collar; broken: the collar with two shards"""
    s.box((x, y, z + .04), (.52, .52, .16), (.52, .50, .46, 1.), ch=.02); s.lathe([(.20, .10), (.20, .22), (.15, .28), (.17, .40), (.115, .52), (.085, .58), (.10, .66), (.07, .74), (.055, h - .30), (.085, h - .26), (.07, h - .20), (.11, h - .08), (.13, h), (0, h)], IRON, 14, c=(x, y, z))
    s.bar((x - .34, y, z + h - .55), (x + .34, y, z + h - .55), .03, .03, IRON); [s.lump((x + k * .36, y, z + h - .55), .035, IRON, noise=0, n=8, m=6) for k in (-1, 1)]
    if broken: [s.add([(x + .11 * math.cos(a), y + .11 * math.sin(a), z + h), (x + .11 * math.cos(a + .7), y + .11 * math.sin(a + .7), z + h), (x + .17 * math.cos(a + .3), y + .17 * math.sin(a + .3), z + h + .2), (x + .09 * math.cos(a + .3), y + .09 * math.sin(a + .3), z + h)], [[0, 1, 2], [1, 3, 2], [3, 0, 2], [0, 3, 1]], (.84, .83, .76, 1.)) for a in (.4, 2.6, 4.2)]
    else: s.lathe([(.10, h), (.17, h + .06), (.215, h + .18), (.20, h + .30), (.13, h + .39), (.05, h + .42), (.06, h + .45), (.02, h + .52), (0, h + .55)], [(.94, .88, .68, 1.) if lit else (.80, .79, .72, 1.)] * 5 + [IRON] * 3, 18, c=(x, y, z))


def limousine(name, at, yaw=0., col=(.045, .045, .05, 1.), longer=1.0):
    """the old square saloon with a door's length let in behind the front seats: 5.7 m"""
    import bpy
    before = set(bpy.data.objects); car(name, (0, 0, 0), 0., col=col, kind='old'); new = [o for o in bpy.data.objects if o not in before]
    c, t = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for o in new:
        if o.type != 'MESH': continue
        for v in o.data.vertices:
            q = o.matrix_world @ v.co; f = max(0., min(1., (q.x + .55) / .75)); x = q.x + longer * (f - .5); v.co = (at[0] + c * x - t * q.y, at[1] + t * x + c * q.y, at[2] + q.z)
        o.matrix_world.identity()
        o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
    return new


def courses(s, u0, u1, z0, z1, col, holes=(), y=0., h=.62, L=1.35, seed=0, proud=.016, gap=.012, skip=.35):
    """cut stone on a wall frame (outside toward -y): a skin of blocks with joints, some stones a little proud; holes (u0, u1, z0, z1)"""
    g = random.Random(seed); n = max(1, int(round((z1 - z0) / h))); dz = (z1 - z0) / n
    for j in range(n):
        za, zb = z0 + dz * j + gap / 2, z0 + dz * (j + 1) - gap / 2; u = u0 - (L * .5 if j % 2 else 0)
        while u < u1:
            a, b = max(u0, u) + gap / 2, min(u1, u + L * g.uniform(.9, 1.1)) - gap / 2; u = b + gap / 2 if b + gap / 2 > u else u + L
            if b - a < .08: continue
            sp = [(a, b)]
            for p, q, r, t in holes:
                if r < zb and t > za: sp = [e for c, d in sp for e in ((c, min(d, p)), (max(c, q), d)) if e[1] - e[0] > .05]
            for c, d in sp: o = proud * (g.uniform(.5, 1.) if g.random() > skip else .35); s.box(((c + d) / 2, y - o / 2, (za + zb) / 2), (d - c, o, zb - za), shade(col, g.uniform(.90, 1.08)), ch=0)
