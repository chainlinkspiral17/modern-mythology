"""fit_maya.py: Maya Daigle's room as the paintings have it (maya_bedroom, drafts 8 and 9, 2026-12-25).

Andy painted eight angles over the first, simple set. They are the target now: what stands here stands where the paintings have
it, with their outline, so that each painting laid on the set lands on the right shapes. Soft things (bedding, ivy, a jacket) are
one plain volume with the right outline, since the paint does the rest; rows of books are flush, since painted books have other
widths. Built with deep_maya.Bulk. Metres, Z up; +x east, +y north. Everything seeded."""
import math
import random
from . import deep_maya as M
from .deep_maya import Bulk, tint, smooth01, WHITE, PAPER, INK, BRASS, STEEL, DARK, CREAM, LEAF, LEAF2, CLAY, BOOKS

IVORY = (0.78, 0.72, 0.76, 1.0)          # the white painted wood of bed and nightstand, worn, in lilac shade
PURPLE = (0.46, 0.35, 0.44, 1.0)         # the stained wood of desk and shelves
BROWN = (0.50, 0.36, 0.36, 1.0)
WICKER = (0.74, 0.66, 0.64, 1.0)
SAGE = (0.42, 0.50, 0.46, 1.0)
QUILT = (0.38, 0.30, 0.46, 1.0)
CHAR = (0.17, 0.16, 0.20, 1.0)


# ------------------------------------------------------------------ paper and cloth on the walls
def card(b, wall, a0, a1, z0, z1, col, *, t=.012, off=0.0, border=(0.80, 0.76, 0.78, 1.0)):
    """a print or snapshot stuck flat on a wall: a white card and its picture in one plane (the painted set keeps no layer under 5 mm).
    wall: ('W', x) .. ('S', y), the wall's room face"""
    k, f = wall; n = 1 if k in 'WS' else -1; w, h = a1 - a0, z1 - z0; m = min(.022, w * .10); lo = 2.6 * m if h > w else m; border = border if min(w, h) < .60 else tint(col, .8); o = f + n * (off + t); g = f + n * (off + .001)
    P = lambda a, z, d: (d, a, z) if k in 'WE' else (a, d, z); A, Z = (a0, a0 + m, a1 - m, a1), (z0, z0 + lo, z1 - m, z1); V = [P(a, z, o) for z in Z for a in A]; F, C = [], []
    for j in range(3):
        for i in range(3): q = j * 4 + i; F.append([q, q + 1, q + 5, q + 4]); C.append(col if i == j == 1 else border)
    V += [P(a, z, g) for a, z in ((a0, z0), (a1, z0), (a1, z1), (a0, z1))]; F += [[0, 16, 17, 3], [3, 17, 18, 15], [15, 18, 19, 12], [12, 19, 16, 0]]; C += [border] * 4
    b.raw(V, F if k in 'WN' and k == 'W' or k == 'N' else [q[::-1] for q in F], C)


def disc(b, wall, a, z, r, col, *, t=.012):
    k, f = wall; n = 1 if k in 'WS' else -1; m = 28; pts = [(r * math.cos(q), r * math.sin(q)) for q in [2 * math.pi * i / m for i in range(m)]]
    b.prism((f + n * t / 2, a, z), pts, t, col, 'X')


def cloth_hanging(name, wall, corners, col, cfn=None, seed=1):
    """a printed cloth nailed up by its top corners: corners = (a, z) of top left, top right, bottom right, bottom left (a: y or x). Lies
    1.5 to 3 cm off the wall, soft folds falling from the nails"""
    k, f = wall; n = 1 if k in 'WS' else -1; (tl, tr, br, bl) = corners; q = random.Random(seed).uniform(0, 6.28); b = Bulk(name)
    def at(u, v):
        a = (tl[0] * (1 - u) + tr[0] * u) * (1 - v) + (bl[0] * (1 - u) + br[0] * u) * v; z = (tl[1] * (1 - u) + tr[1] * u) * (1 - v) + (bl[1] * (1 - u) + br[1] * u) * v - .018 * math.sin(math.pi * u) * (1 - v)
        o = f + n * (.020 + .006 * math.sin(u * 23 + q + v * 1.5) * (.4 + .6 * v) + .004 * math.sin(u * 9 + v * 4)); return (o, a, z) if k in 'WE' else (a, o, z)
    b.cloth(48, 14, at, col, thick=.006, under=False, flip=True, cfn=cfn)          # (from its top left as the room sees it, down: that way it faces the room)
    for a, z in (tl, tr): b.ball((f + n * .03, a, z - .008) if k in 'WE' else (a, f + n * .03, z - .008), .013, BRASS, rings=5, segments=8)
    b.emit()


def corkboard(name, wall, a0, a1, z0, z1, *, notes=(), frame=(0.42, 0.29, 0.25, 1.0), bar=.030, deep=.042, seed=4):
    k, f = wall; n = 1 if k in 'WS' else -1; b = Bulk(name); c, zc, w, h = (a0 + a1) / 2, (z0 + z1) / 2, a1 - a0, z1 - z0; P = lambda o, a, z: (f + n * o, a, z) if k in 'WE' else (a, f + n * o, z); S = lambda o, a, z: (o, a, z) if k in 'WE' else (a, o, z)
    b.box(P(.012, c, zc), S(.022, w - .01, h - .01), (0.52, 0.38, 0.32, 1.0))
    for s in (-1, 1):
        b.box(P(deep / 2, c, zc + s * (h - bar) / 2), S(deep, w, bar), frame, cut=.004); b.box(P(deep / 2, c + s * (w - bar) / 2, zc), S(deep, bar, h - 2 * bar), frame, cut=.004)
    b.emit(); p = Bulk('Pin_Notes' if k == 'W' else name + '_Notes')
    for x0, x1, y0, y1, cl in notes: card(p, wall, x0, x1, y0, y1, cl, t=.009, off=.022)
    p.emit()


# ------------------------------------------------------------------ plants
def lump(b, c, r, col, seed=0, noise=.20, rings=8, segs=12):
    """a rounded mass, r = (rx, ry, rz), its surface uneven like leaves lying over each other"""
    R = random.Random(seed); q = [R.uniform(0, 6.28) for _ in range(6)]; V = [(c[0], c[1], c[2] - r[2])]
    for i in range(1, rings):
        t = -math.pi / 2 + math.pi * i / rings
        for j in range(segs):
            a = 2 * math.pi * j / segs; k = 1 + noise * (math.sin(5 * a + 7 * t + q[0]) * .5 + math.sin(9 * a - 5 * t + q[1]) * .3 + R.uniform(-.35, .35)); V.append((c[0] + r[0] * math.cos(t) * math.cos(a) * k, c[1] + r[1] * math.cos(t) * math.sin(a) * k, c[2] + r[2] * math.sin(t) * (1 + (k - 1) * .5)))
    V.append((c[0], c[1], c[2] + r[2])); n = len(V) - 1; F = [[0, 1 + (j + 1) % segs, 1 + j] for j in range(segs)]
    for i in range(rings - 2):
        p, u = 1 + i * segs, 1 + (i + 1) * segs; F += [[p + j, p + (j + 1) % segs, u + (j + 1) % segs, u + j] for j in range(segs)]
    l = 1 + (rings - 2) * segs; F += [[l + j, l + (j + 1) % segs, n] for j in range(segs)]
    return b.raw(V, F, col, False)


def ivy(b, spine, col=LEAF, seed=1, away=(0, 0), leaves=2):
    """a hanging mass of leaves: spine = [(x, y, z, half width across, half depth out, half height)], one lump overlapping the next; a few
    leaves stand off it, so that it reads as a plant"""
    R = random.Random(seed); ax = abs(away[1]) > abs(away[0])                       # away: the way out from the wall; the width runs along the wall
    for k, (x, y, z, w, d, h) in enumerate(spine):
        r = (w, d, h) if ax else (d, w, h); lump(b, (x, y, z), r, tint(col, R.uniform(.82, 1.12)), seed * 31 + k)
        for j in range(leaves):
            s = R.uniform(-1, 1); e = R.uniform(-.7, .8); p = (x + (s * w * .75 if ax else away[0] * d * .8), y + (away[1] * d * .8 if ax else s * w * .75), z + e * h * .6); M.leaf(b, p, math.atan2(away[1], away[0]) + s * 1.2, .1, .075, .062, tint(LEAF2 if j % 2 else col, R.uniform(.9, 1.1)), droop=1.2, heart=True, n=4)


def pot(b, x, y, z, r, h, col):
    b.lathe((x, y, z), [(0, 0), (r * .74, 0), (r * .96, h * .78), (r * 1.05, h * .80), (r * 1.05, h), (r * .92, h), (r * .88, h * .88), (0, h * .88)], col, 20); return z + h


def hanging_pot(name, x, y, rim, spine, *, r=.115, h=.17, ceil=2.6, col=(0.44, 0.28, 0.26, 1.0), seed=1, away=(0, -1)):
    """a clay pot in a cord sling from the ceiling, a pothos falling over its rim and down"""
    b = Bulk(name); pot(b, x, y, rim - h, r, h, col)
    for k in range(3):
        a = 2 * math.pi * k / 3 + .4; b.tube([(x + r * math.cos(a), y + r * math.sin(a), rim - .01), (x, y, min(ceil - .06, rim + .30))], .0055, (0.46, 0.36, 0.28, 1.0), 5)
    b.tube([(x, y, min(ceil - .06, rim + .30)), (x, y, ceil - .02)], .0065, (0.46, 0.36, 0.28, 1.0), 5); b.lathe((x, y, ceil - .03), [(0, 0), (.022, .004), (.022, .03), (0, .03)], BRASS, 10); ivy(b, spine, seed=seed, away=away); b.emit()


# ------------------------------------------------------------------ the bed
def bed(name, *, foot=3.31, head=5.36):
    """white painted boards: square posts at the foot with a deep rail between them, side rails, a plain headboard with a ledge, wider than
    the mattress on its window side of the room. A violet quilt, a plaid throw across the foot, the flowered sheet turned back"""
    b = Bulk(name + '_Frame'); w = IVORY; F = foot
    for x, q in ((-.548, .076), (.603, .092)): b.box((x, F + .050, .185), (q, .100, .370), w, cut=.006)
    b.box((0, F + .055, .245), (1.10, .045, .215), w, cut=.006)
    for x in (-.562, .605): b.box((x, (F + head) / 2, .215), (.040, head - F - .16, .170), w, cut=.005)
    b.box((0, (F + head) / 2, .20), (1.17, head - F - .16, .03), tint(w, .6)); hy = 5.300
    b.box((-.140, hy, .480), (1.50, .045, .800), w, cut=.004)
    for x in (-.880, .598): b.box((x, hy - .004, .450), (.070, .070, .900), w, cut=.005)
    b.box((-.122, hy - .010, .905), (1.600, .110, .032), w, cut=.006); b.box((.632, hy - .010, .950), (.030, .040, .070), w, cut=.004); b.emit()
    b = Bulk(name + '_Mattress'); b.soft((0, 4.345, .400), (1.17, 1.84, .300), (0.80, 0.76, 0.80, 1.0), round=.10, segments=28); b.emit()
    B = M.BedTop(.012, F + .155, 5.26, .575, .565, side=.36, end=.26); B.r = .050
    def calm(u, v, l, w=.35):                                     # the quilt lies fuller along the tapestry's side, more so toward the pillows
        p = B.at(u, v, l, w); q = max(0., min(1., (-u - .22) / .30)); q *= q * (3 - 2 * q); n = max(0., min(1., (v - 3.45) / 1.35)); return (p[0] - .042 * q * n, p[1], p[2] + (.010 + .044 * n) * q)
    c = Bulk(name + '_Spread'); W, y0, y1 = .565 + .315, F + .155 - .245, 4.64
    c.cloth(56, 60, lambda u, v: calm((u * 2 - 1) * W, y0 + v * (y1 - y0), .010), QUILT, thick=.010, under=lambda u, v: abs(u * 2 - 1) * W > .56 or v < .1, cfn=lambda u, v: tint(QUILT, .84) if (u * 11) % 1 < .07 or (v * 13) % 1 < .07 else QUILT); c.emit()
    t = Bulk(name + '_Turndown'); W2 = .575 + .335; sheet = (0.80, 0.75, 0.80, 1.0); fr = lambda u: 4.50 + .035 * math.sin(u * 5)
    t.cloth(52, 12, lambda u, v: calm((u * 2 - 1) * W2, fr(u) + v * .27, .016 + .020 * math.sin(math.pi * min(1, v + .05)) ** .6), sheet, thick=.010); t.emit()
    s = Bulk(name + '_Sheet'); s.cloth(40, 14, lambda u, v: calm((u * 2 - 1) * (.575 + .20), 4.70 + v * .55, .002, .2), sheet, thick=.006, under=False); s.emit()
    k = Bulk(name + '_Throw'); a, e = .575 + .30, .575 + .345; mid = lambda u: 3.665 + .075 * u + .012 * math.sin(u * 9); wide = lambda u: .175 + .085 * u; A, C = (0.44, 0.28, 0.36, 1.0), (0.24, 0.32, 0.34, 1.0)
    k.cloth(64, 14, lambda u, v: calm(-a + u * (a + e), mid(u) + (v * 2 - 1) * wide(u), .034 + .004 * math.sin(v * 19 + u * 7), .7), A, thick=.012, cfn=lambda u, v: C if (int(u * 22) + int(v * 6)) % 2 else A)
    for u in (0.0, 1.0):
        for j in range(12): p = calm(-a if u == 0 else e, mid(u) + ((j + .5) / 6 - 1) * wide(u), .028, .7); k.tube([(p[0], p[1], p[2] + .01), (p[0] + .004, p[1], p[2] - .055)], .006, A, 5)
    k.emit()
    P = Bulk(name + '_Pillow_Pair'); P.pillow((-.330, 5.095, .665), (.68, .37, .16), sheet, roll=math.radians(46), yaw=-.02, seed=3); P.pillow((.285, 5.085, .650), (.58, .36, .16), sheet, roll=math.radians(44), yaw=-.08, seed=5); P.emit()
    A = Bulk(name + '_ThrowPillow_A'); A.pillow((-.385, 4.905, .660), (.50, .29, .14), (0.74, 0.62, 0.62, 1.0), roll=math.radians(46), yaw=.03, seed=7); A.emit()
    A = Bulk(name + '_ThrowPillow_B'); A.pillow((.120, 4.860, .668), (.65, .30, .14), (0.20, 0.38, 0.42, 1.0), roll=math.radians(44), yaw=-.05, seed=9); A.emit()
    u = Bulk('Under_Bed')
    for x, cl in ((-.375, (0.24, 0.32, 0.30, 1.0)), (.035, (0.20, 0.17, 0.20, 1.0))):
        u.box((x, F + .345, .062), (.375, .55, .118), cl, cut=.008); u.box((x, F + .345, .118), (.390, .565, .014), tint(cl, 1.15), cut=.004); u.box((x, F + .066, .092), (.07, .012, .030), tint(cl, 1.4))
    u.emit()


def nightstand(name, x0, x1, y0, y1, h):
    """a small cupboard: a drawer over a door, a plinth cut out into feet"""
    b = Bulk(name); w = IVORY; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; W, D = x1 - x0, y1 - y0
    b.box((cx, cy, (h - .025 + .06) / 2), (W - .04, D - .03, h - .025 - .06), w, cut=.004); b.box((cx, cy - .004, h - .0125), (W, D + .012, .025), w, cut=.005)
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((cx + sx * (W / 2 - .045), cy + sy * (D / 2 - .035), .035), (.055, .045, .070), w, cut=.004)
    f = y0 + .015; b.box((cx, f - .004, h - .025 - .085), (W - .11, .014, .120), tint(w, 1.04), cut=.003); b.box((cx, f - .004, .225), (W - .11, .014, .275), tint(w, 1.02), cut=.003); b.emit()
    b = Bulk(name + '_Pull'); b.lathe((cx + .005, f - .010, h - .110), [(0, 0), (.008, 0), (.008, .012), (.017, .020), (.015, .030), (0, .033)], BRASS, 12, roll=math.pi / 2); b.emit()


def dresser(name, wall, y0, y1, *, d=.47, h=.84):
    """white-washed wood gone lilac and brown: a slab top, three deep drawers whose fronts lie nearly flush, two knobs on each, short feet"""
    w = (0.56, 0.46, 0.50, 1.0); xf = wall - d; cx, cy, W = wall - d / 2, (y0 + y1) / 2, y1 - y0; b = Bulk(name + '_Body')
    b.box((cx + .004, cy, (h - .030 + .085) / 2), (d - .012, W - .024, h - .030 - .085), w, cut=.004); b.box((cx, cy, h - .015), (d + .012, W, .030), w, cut=.006)
    for x in (xf + .045, wall - .045):
        for y in (y0 + .05, y1 - .05): b.box((x, y, .045), (.060, .060, .090), w, cut=.005)
    b.emit(); zs = ((.115, .222), (.345, .222), (.575, .215))
    for k, (z, dh) in enumerate(zs):
        q = Bulk('%s_Drawer_%d' % (name, k)); q.box((xf + .004, cy, z + dh / 2), (.020, W - .115, dh), tint(w, 1.06), cut=.003); q.emit(); q = Bulk('%s_Pull_%d' % (name, k))
        for s in (-1, 1): q.lathe((xf - .005, cy + s * W * .235, z + dh / 2), [(0, 0), (.009, 0), (.008, .010), (.018, .018), (.016, .028), (0, .031)], BRASS, 12, pitch=-math.pi / 2)
        q.emit()


def dresser_things(x, y, z):
    """what the first painting has on the dresser: dried flowers in a jar, a blue mug of brushes, a flat tray, a magazine, bottles behind"""
    b = Bulk('Vanity_Top_Things'); cream = (0.72, 0.62, 0.58, 1.0)
    b.lathe((2.010, 4.725, z), [(0, 0), (.045, 0), (.066, .05), (.062, .09), (.040, .115), (.046, .130), (.036, .130), (.034, .11), (0, .10)], cream, 18); lump(b, (2.000, 4.725, z + .205), (.075, .085, .075), (0.42, 0.34, 0.34, 1.0), 5, .3); M.mug(b, 2.015, 4.41, z, (0.42, 0.50, 0.58, 1.0), r=.046, h=.10, yaw=-1.2, pens=5, seed=4)
    b.box((2.045, 4.13, z + .015), (.20, .26, .030), (0.36, 0.22, 0.20, 1.0), cut=.004); b.box((2.045, 4.13, z + .031), (.175, .235, .003), (0.24, 0.16, 0.18, 1.0)); b.box((1.905, 4.61, z + .008), (.17, .23, .016), (0.56, 0.52, 0.64, 1.0), yaw=.25, cut=.003)
    b.box((2.215, 3.975, z + .045), (.11, .13, .090), (0.46, 0.30, 0.24, 1.0), cut=.005); b.box((2.158, 3.975, z + .043), (.008, .105, .055), (0.52, 0.35, 0.28, 1.0), cut=.002); b.box((2.151, 3.975, z + .043), (.010, .018, .012), BRASS); b.emit()
    for k, (px, py, r, h, c) in enumerate(((2.085, 4.545, .036, .13, (0.72, 0.54, 0.30, 1.0)), (2.095, 4.330, .030, .11, (0.62, 0.42, 0.50, 1.0)), (2.18, 4.31, .036, .12, (0.66, 0.62, 0.66, 1.0)))):
        b = Bulk('Trinket_%d' % k); b.lathe((px, py, z), [(0, 0), (r, 0), (r * 1.05, .010), (r * 1.05, h * .60), (r * .45, h * .76), (r * .40, h), (0, h)], c, 14); b.emit()


def wooden_hand(x, y, z, *, h=.585):
    """a jointed wooden hand on its forearm, palm to the room (west), such as rings and bracelets are hung on (painting 2)"""
    b = Bulk('Vanity_Wooden_Hand'); w = (0.46, 0.31, 0.24, 1.0); k = h / .47; ring = lambda zz, cy, ry, rx: [(x + rx * k * math.cos(a), y + (cy + ry * math.sin(a)) * k, z + zz * k) for a in [2 * math.pi * i / 16 for i in range(16)]]
    b.loft([ring(*r) for r in ((0, 0, .046, .044), (.05, 0, .045, .042), (.13, 0, .037, .032), (.19, 0, .034, .027), (.215, .002, .042, .026), (.26, .004, .053, .025), (.31, .004, .056, .021), (.335, .004, .050, .015))], w)
    for o, l, r in ((.046, .085, .0100), (.018, .112, .0115), (-.010, .120, .0120), (-.038, .105, .0110)): b.tube([(x, y + o * k, z + .325 * k), (x - .004, y + o * 1.10 * k, z + (.325 + l * .5) * k), (x - .010, y + o * 1.16 * k, z + (.325 + l) * k)], r * k, w, 8)
    b.tube([(x, y - .040 * k, z + .235 * k), (x - .006, y - .072 * k, z + .275 * k), (x - .010, y - .098 * k, z + .318 * k)], .0125 * k, w, 8); b.emit()


# ------------------------------------------------------------------ shelves of books
def books(b, x0, x1, yf, z, hs, seed, *, d=.165, cols=BOOKS):
    """a row standing flush, no gaps, no leaning; heights step a little"""
    R = random.Random(seed); x = x0
    while x < x1 - .012:
        t = min(R.uniform(.026, .046), x1 - x); h = hs * R.uniform(.93, 1.0); c = tint(R.choice(cols), .72); b.box((x + t / 2, yf + d / 2, z + h / 2), (t - .0008, d, h), c); x += t


def bookcase_n(name, x0, x1, yb, yf, top, boards):
    """the wide one under the posters: boards at the painted heights, a deep plinth"""
    b = Bulk(name + '_Case'); t = .030; w = PURPLE; cx, cy, D = (x0 + x1) / 2, (yb + yf) / 2, yb - yf
    for x in (x0 + t / 2, x1 - t / 2): b.box((x, cy, top / 2), (t, D, top), w, cut=.004)
    b.box((cx, yb - .030, top / 2), (x1 - x0 - .01, .060, top - .01), tint(w, .55)); b.box((cx, cy - .005, top - .015), (x1 - x0 + .02, D + .014, .030), w, cut=.004); b.box((cx, yf + .025, boards[0] / 2 - .01), (x1 - x0 - 2 * t, .024, boards[0] - .02), tint(w, .9))
    for z in boards: b.box((cx, cy, z - .014), (x1 - x0 - 2 * t, D - .004, .028), w, cut=.003)
    b.emit(); s = Bulk(name + '_Books'); a, e = x0 + t + .003, x1 - t - .003; f = yf + .035; z = boards
    books(s, a, a + .20, f, z[0], .275, 1); s.box((a + .335, f + .10, z[0] + .110), (.235, .20, .22), (0.18, 0.22, 0.30, 1.0), cut=.008); s.box((a + .335, f + .10, z[0] + .233), (.19, .15, .024), BOOKS[0]); books(s, a + .465, e, f, z[0], .280, 2)
    books(s, a, a + .165, f, z[1], .235, 3); s.lathe((a + .255, f + .09, z[1]), [(0, 0), (.045, 0), (.030, .02), (.025, .035), (.070, .075), (.078, .115), (.060, .165), (0, .190)], (0.42, 0.28, 0.24, 1.0), 16); books(s, a + .345, e, f, z[1], .255, 4)
    books(s, a, a + .40, f, z[2], .262, 5)
    for k in range(4): s.box((a + .510, f + .085, z[2] + .017 + k * .032), (.205, .16, .030), tint(BOOKS[(k * 3 + 1) % 10], .75), yaw=.02 * (k % 2))
    lump(s, (a + .695, f + .08, z[2] + .155), (.056, .055, .060), (0.46, 0.38, 0.32, 1.0), 3, .08); lump(s, (a + .690, f + .08, z[2] + .052), (.050, .050, .056), (0.40, 0.33, 0.28, 1.0), 4, .10); books(s, a + .765, e, f, z[2], .22, 6)
    books(s, a, a + .125, f, z[3], .235, 7); M.framed(s, (a + .205, f + .055, z[3] + .075), .145, .145, '-Y', bar=.016, deep=.02, mat=.010, pic=[(0, 0, 1, 1, (0.40, 0.36, 0.40, 1.0), 0)], col=(0.34, 0.24, 0.20, 1.0)); books(s, a + .305, e - .08, f, z[3], .265, 8)
    s.box((1.375, yb - .15, top + .017), (.205, .16, .032), tint(BOOKS[1], .7)); s.box((1.375, yb - .15, top + .049), (.195, .15, .030), tint(BOOKS[3], .7)); s.box((1.665, yb - .15, top + .017), (.205, .16, .034), tint(BOOKS[6], .9)); s.box((1.665, yb - .15, top + .053), (.20, .15, .036), tint(BOOKS[4], .7)); s.box((1.665, yb - .15, top + .087), (.19, .15, .030), tint(BOOKS[0], .7)); s.emit()
    v = Bulk(name + '_Ivy'); pot(v, 1.895, yb - .14, top + .001, .060, .09, tint(CLAY, .7)); ivy(v, [(1.885, yb - .155, top + .085, .155, .120, .095), (1.965, yb - .22, top - .06, .115, .090, .13), (1.990, yf + .015, 1.56, .085, .060, .16), (1.985, yf + .010, 1.34, .070, .050, .15), (1.990, yf + .010, 1.12, .052, .042, .14), (1.985, yf + .012, .95, .034, .034, .10)], seed=11, away=(0, -1)); v.emit()


def bookcase_sw(name, x0, x1, yb, yf, top):
    """the narrow one in the south-west corner, its back to the south wall: four shelves of books over a drawer, two pots on it, ivy
    falling down its side"""
    b = Bulk(name + '_Case'); t = .035; w = PURPLE; cx, cy, D = (x0 + x1) / 2, (yb + yf) / 2, yf - yb
    for x in (x0 + t / 2, x1 - t / 2): b.box((x, cy, top / 2), (t, D, top), w, cut=.004)
    b.box((cx, yb + .008, top / 2), (x1 - x0 - .01, .016, top - .01), tint(w, .55)); b.box((cx, cy + .012, top - .018), (x1 - x0 + .05, D + .035, .036), w, cut=.005); b.box((cx, yf - .014, top - .058), (x1 - x0 - 2 * t, .026, .05), w); zs = (.235, .675, 1.085, 1.565)
    for z in zs: b.box((cx, cy, z - .016), (x1 - x0 - 2 * t, D - .006, .032), w, cut=.003)
    b.box((cx, yf - .016, .110), (x1 - x0 - 2 * t, .024, .180), tint(w, 1.05), cut=.004); b.box((cx, yf + .002, .115), (.10, .018, .020), DARK, cut=.004); b.emit()
    s = Bulk(name + '_Books'); a, e = x0 + t + .003, x1 - t - .003
    for k, (z, h) in enumerate(zip(zs, (.30, .275, .31, .27))): books(s, a, e, yf - .035 - .16, z, h, 20 + k, d=.16)
    s.v = [(p[0], p[1], p[2]) for p in s.v]; s.emit(); v = Bulk(name + '_Ivy'); pot(v, -1.79, cy, top + .001, .085, .135, (0.44, 0.32, 0.32, 1.0)); pot(v, -1.985, cy - .01, top + .001, .070, .115, (0.36, 0.30, 0.34, 1.0))
    X = x1 + .035; ivy(v, [(-1.80, cy, top + .235, .13, .15, .12), (-2.00, cy, top + .185, .10, .13, .075), (-1.62, cy + .02, top + .12, .13, .15, .12)], seed=13, away=(0, 1)); ivy(v, [(X, cy, top - .11, .165, .10, .18), (X + .01, cy, 1.70, .155, .085, .20), (X, cy - .005, 1.42, .14, .07, .20), (X, cy, 1.15, .13, .06, .19), (X - .005, cy, .90, .115, .05, .18), (X - .01, cy, .66, .085, .04, .15), (X - .015, cy, .50, .05, .03, .10)], seed=15, away=(1, 0)); v.emit()


# ------------------------------------------------------------------ the desk
def desk(name, x0, x1, y0, y1, top):
    """a plain table: square legs, an apron, a worn edge"""
    b = Bulk(name); w = (0.52, 0.38, 0.44, 1.0); l = .050; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; b.box((cx, cy, top - .016), (x1 - x0, y1 - y0, .032), w, cut=.006)
    for x in (x0 + .055, x1 - .055):
        for y in (y0 + .050, y1 - .050): b.box((x, y, (top - .030) / 2), (l, l, top - .030), w, cut=.005)
    for y in (y0 + .040, y1 - .040): b.box((cx, y, top - .072), (x1 - x0 - .16, .020, .080), tint(w, .92))
    for x in (x0 + .045, x1 - .045): b.box((x, cy, top - .072), (.020, y1 - y0 - .15, .080), tint(w, .92))
    b.emit()


def desk_lamp(x, y, z):
    """the green lamp: a weighted foot, a stem that bends over the desk, a cone open downward"""
    g = (0.40, 0.54, 0.48, 1.0); b = Bulk('Lamp_Base'); b.lathe((x, y, z), [(0, 0), (.068, 0), (.066, .018), (.050, .030), (.018, .036), (0, .036)], tint(g, .8), 22); b.emit()
    b = Bulk('Lamp_Arm'); b.loft([[(x + o + .0135 * k * math.cos(a), y + .0125 * math.sin(a), z + h) for a in [2 * math.pi * i / 12 for i in range(12)]] for h, o, k in ((.03, 0, 1), (.20, 0, 1), (.238, .004, 1.05), (.270, .017, 1.2), (.305, .042, 1.3), (.342, .072, 1.3))], (0.52, 0.48, 0.44, 1.0)); b.emit()
    b = Bulk('Lamp_Head'); b.lathe((x + .100, y, z + .303), [(0, 0), (.030, 0), (.034, .010), (.066, .100), (.064, .110), (0, .110)], g, 22); b.emit(); b = Bulk('Lamp_Bulb'); b.lathe((x + .100, y, z + .286), [(0, 0), (.016, .004), (.020, .022), (0, .030)], (0.98, 0.94, 0.80, 1.0), 12); b.emit()


def desk_things(top):
    """two books with the spiral notebook open on them, at the desk's near corner; the speckled mug of pencils by the wall"""
    b = Bulk('Desk_Book_Pile'); yaw = -.10; d = top - .760
    b.box((1.525, 1.362, .776 + d), (.285, .235, .030), (0.62, 0.52, 0.46, 1.0), yaw=yaw, cut=.002); b.box((1.522, 1.366, .803 + d), (.265, .225, .026), (0.66, 0.44, 0.24, 1.0), yaw=yaw - .05, cut=.002); b.emit()
    n = Bulk('Spiral_Notebook'); c = (1.518, 1.372); R = random.Random(3); ca, sa = math.cos(yaw), math.sin(yaw); lens = [R.uniform(.55, .92) for _ in range(20)]; T = lambda u, v, z: (c[0] + u * ca - v * sa, c[1] + u * sa + v * ca, z)
    n.box((c[0], c[1], .8185 + d), (.262, .225, .005), (0.30, 0.34, 0.44, 1.0), yaw=yaw)
    n.cloth(20, 44, lambda u, v: T((u - .5) * .250, (v - .5) * .215, .833 + d), PAPER, thick=.013, under=False, smooth=False, cfn=lambda u, v: (0.24, 0.25, 0.40, 1.0) if .08 < v < .90 and int(v * 44) % 4 == 1 and .08 < u < .08 + .84 * lens[int(v * 11)] else PAPER)      # "her rapid, cramped hand"
    n.emit(); s = Bulk('Spiral_Coil')
    for k in range(14):
        u, v = -.118 + k * .0182, .108; s.box((c[0] + u * ca - v * sa, c[1] + u * sa + v * ca, .824 + d), (.0055, .016, .017), STEEL, yaw=yaw)
    s.emit(); b = Bulk('Desk_Things'); mx, my = 2.022, 1.254; c = (0.62, 0.52, 0.50, 1.0); M.mug(b, mx, my, top, c, r=.048, h=.104, yaw=1.04, pens=1, seed=3)
    b.tube([(mx + math.cos(-2.10) * (.046 + .032 * math.sin(a)), my + math.sin(-2.10) * (.046 + .032 * math.sin(a)), top + .052 - .030 * math.cos(a)) for a in [math.pi * i / 8 for i in range(9)]], .0065, c, 7)
    b.loft([[(mx + q * math.cos(a), my + q * math.sin(a), top + h) for a in [2 * math.pi * i / 14 for i in range(14)]] for h, q in ((.085, .036), (.135, .046), (.158, .050))], (0.22, 0.17, 0.19, 1.0)); R = random.Random(8)      # a close bundle: the painted one lands on it
    for j in range(17):
        a = 2.4 * j; q = .050 * math.sqrt((j + .5) / 17); L = R.uniform(.186, .218); cl = R.choice(((0.20, 0.28, 0.50, 1.0), (0.72, 0.42, 0.26, 1.0), (0.60, 0.26, 0.26, 1.0), DARK, (0.66, 0.60, 0.52, 1.0))); b.tube([(mx + q * .78 * math.cos(a), my + q * .78 * math.sin(a), top + .090), (mx + q * 1.60 * math.cos(a), my + q * 1.60 * math.sin(a), top + L)], .0062, cl, 6); b.emit()


def tub(name):
    """a green storage tub in the corner behind the desk, her army jacket thrown over it"""
    b = Bulk(name); c = SAGE; x, y, yaw = 1.945, .800, .34; T = lambda u, v, z: (x + u * math.cos(yaw) - v * math.sin(yaw), y + u * math.sin(yaw) + v * math.cos(yaw), z); rings = []
    sq = lambda a, r: (r * math.copysign(abs(math.cos(a)) ** .35, math.cos(a)), r * math.copysign(abs(math.sin(a)) ** .35, math.sin(a)))
    for r, z in ((.165, .0), (.172, .02), (.190, .385), (.204, .388), (.206, .420), (.186, .420), (.176, .36)): rings.append([T(*sq(2 * math.pi * i / 24, r), z) for i in range(24)])
    b.loft(rings, c, smooth=False); b.emit(); j = Bulk(name + '_Jacket'); g = (0.34, 0.36, 0.30, 1.0)
    m, n = 72, 16; ex, ey = 1.925, .755; V, F = [(ex + .02, ey + .01, .588)], []                # one cloth from its crown over the rim, folds running out and down, longer on the room's side
    for r_ in range(1, n + 1):
        u = r_ / n
        for i in range(m):
            a = 2 * math.pi * i / m; west = max(0., math.cos(a - math.radians(212))) ** 1.5; q = min(1., u / .62); s = max(0., (u - .62) / .38); fold = (.55 * math.sin(7 * a + 1.3 * math.sin(2 * a) + .6) + .30 * math.sin(13 * a + 2.1) + .15 * math.sin(3 * a)) * (.25 + .75 * u)
            R = (.228 + .035 * west) * (q ** .8) * (1 + .055 * s) + .020 * fold; z = .588 - .055 * q ** 2 - s * (.070 + .155 * west) + .013 * fold * (1 - s) + .010 * math.sin(5 * a + 9 * u); V.append((min(2.262, ex + R * 1.08 * math.cos(a)), ey + R * math.sin(a), z))
    F += [[0, 1 + i, 1 + (i + 1) % m] for i in range(m)]
    for r_ in range(n - 1): o, p_ = 1 + r_ * m, 1 + (r_ + 1) * m; F += [[o + i, p_ + i, p_ + (i + 1) % m, o + (i + 1) % m] for i in range(m)]
    N = len(V); V += [(ex + (x_ - ex) * .95, ey + (y_ - ey) * .95, z_ - .012) for x_, y_, z_ in V]; F += [[N + v for v in f[::-1]] for f in F]; o = 1 + (n - 1) * m; F += [[o + i, N + o + i, N + o + (i + 1) % m, o + (i + 1) % m] for i in range(m)]; j.raw(V, F, g, True); j.emit()


# ------------------------------------------------------------------ what stands on the floor
def milk_crate(name, x0, x1, y0, y1, h):
    """a grey milk crate of records: posts, rims and a lattice, the sleeves seen through it; the record player closed on top of it"""
    c = (0.30, 0.28, 0.32, 1.0); b = Bulk(name); cx, cy, W, D = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0; p = .042
    for x in (x0 + p / 2, x1 - p / 2):
        for y in (y0 + p / 2, y1 - p / 2): b.box((x, y, h / 2), (p, p, h), c, cut=.004)
    for z in (.028, h - .024):
        for y in (y0 + .012, y1 - .012): b.box((cx, y, z), (W - p, .022, .048), c, cut=.003)
        for x in (x0 + .012, x1 - .012): b.box((x, cy, z), (.022, D - p, .048), c, cut=.003)
    b.box((cx, cy, h / 2), (W - .05, D - .05, h - .04), (0.20, 0.17, 0.20, 1.0)); a = math.radians(57); L = (h - .09) / math.sin(a)      # what is in it, and the lattice before it
    for s in (-1, 1):
        for i in range(-3, 9):
            for face, span in (('S', W), ('E', D)):
                u0 = (i + .5) * .062 - .06; u1 = u0 + s * L * math.cos(a); lo, hi = p, span - p
                pts = [(u0, .05), (u1, h - .045)]
                def clip(P, Q):
                    out = []
                    for A, B in ((P, Q), (Q, P)):
                        u, z = A
                        if u < lo: k = (lo - u) / (B[0] - u) if B[0] != u else 2; u, z = lo, z + (B[1] - z) * k
                        elif u > hi: k = (hi - u) / (B[0] - u) if B[0] != u else 2; u, z = hi, z + (B[1] - z) * k
                        else: k = 0
                        if not 0 <= k <= 1: return None
                        out.append((u, z))
                    return out
                q = clip(*pts)
                if q: b.tube([(x0 + u, y0 + .014, z) if face == 'S' else (x1 - .014, y0 + u, z) for u, z in q], .0065, tint(c, 1.15), 5)
    b.emit(); z = h; q = Bulk('RecordPlayer'); q.box((cx, cy + .02, z + .070), (W - .05, D - .13, .125), (0.17, 0.14, 0.15, 1.0), cut=.006); q.box((cx, cy + .02, z + .150), (W - .035, D - .115, .024), (0.24, 0.20, 0.21, 1.0), cut=.004); z += .040
    q.lathe((cx - .01, cy + .03, z + .122), [(0, 0), (.170, 0), (.175, .006), (.170, .012), (0, .012)], (0.30, 0.26, 0.27, 1.0), 30); q.emit()
    q = Bulk('Record'); q.lathe((cx - .01, cy + .03, z + .134), [(0, 0), (.150, 0), (.150, .003), (0, .003)], (0.10, 0.09, 0.10, 1.0), 30); q.emit(); q = Bulk('Record_Label'); q.lathe((cx - .01, cy + .03, z + .137), [(0, 0), (.050, 0), (.050, .002), (0, .002)], (0.52, 0.32, 0.28, 1.0), 18); q.emit()
    q = Bulk('Tonearm'); q.tube([(x1 - .055, y1 - .10, z + .140), (x1 - .065, cy + .02, z + .150), (cx + .06, cy - .04, z + .146)], .0068, STEEL, 7); q.emit()


def fan_shell(name, x, y, yaw):
    """the housing of an older fan, its blades and grille gone: a rounded sheet-metal case with a big round hole through it"""
    b = Bulk(name); W, D, H = .400, .330, .465; c = (0.66, 0.62, 0.62, 1.0); m = 36; r = .136; cz = H / 2 + .012; T = lambda u, o, z: M.turn((x + u, y + o, cz + z), (x, y, cz), yaw)
    sq = lambda a: (W / 2 * math.copysign(abs(math.cos(a)) ** .34, math.cos(a)), H / 2 * math.copysign(abs(math.sin(a)) ** .34, math.sin(a))); A = [2 * math.pi * i / m for i in range(m)]
    V = [T(g(a)[0] * k, o, g(a)[1] * k) for g, k, o in ((sq, .96, -D / 2), (sq, 1.0, -D / 2 + .02), (sq, 1.0, D / 2 - .02), (sq, .96, D / 2), (lambda a: (r * math.cos(a), r * math.sin(a)), 1, D / 2), (lambda a: (r * math.cos(a), r * math.sin(a)), 1, -D / 2)) for a in A]
    b.raw(V, [[k * m + i, k * m + (i + 1) % m, ((k + 1) % 6) * m + (i + 1) % m, ((k + 1) % 6) * m + i][::-1] for k in range(6) for i in range(m)], [tint(c, .45 if k == 4 else 1.0) for k in range(6) for i in range(m)])
    for s in (-1, 1): b.box(T(s * W * .32, 0, -H / 2 - .004), (.05, D - .04, .018), DARK, yaw=yaw)
    b.tube([T(-.07, 0, H / 2 - .004), T(-.05, 0, H / 2 + .012), T(.05, 0, H / 2 + .012), T(.07, 0, H / 2 - .004)], .010, tint(c, .7), 8); b.emit()


def box_fan(name, x, y, w, h, d):
    """the box fan that works, flat before the west wall, blowing east: a rounded frame, a grid of thin bars set back in it over the blades
    (one shallow dished face, so that the painted grille lies on it), a handle, two feet"""
    b = Bulk(name); c = (0.70, 0.68, 0.70, 1.0); m = 40; z0 = .030; cz = z0 + h / 2; sq = lambda a, k=1.0: (w / 2 * k * math.copysign(abs(math.cos(a)) ** .26, math.cos(a)), h / 2 * k * math.copysign(abs(math.sin(a)) ** .26, math.sin(a))); A = [2 * math.pi * i / m for i in range(m)]
    rings = [(.97, -d / 2), (1.0, -d / 2 + .015), (1.0, d / 2 - .015), (.97, d / 2), (.86, d / 2), (.84, d / 2 - .014)]; V = [(x + o, y + sq(a, k)[0], cz + sq(a, k)[1]) for k, o in rings for a in A]; n = len(rings)
    b.raw(V, [[k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i] for k in range(n - 1) for i in range(m)], c); b.raw([(x - d / 2, y + sq(a, .97)[0], cz + sq(a, .97)[1]) for a in A], [list(range(m))[::-1]], c)
    for s in (-1, 1): b.box((x, y + s * w * .36, .016), (d + .06, .050, .032), tint(c, .7), cut=.005)
    b.tube([(x, y - .10, cz + h / 2 - .006), (x, y - .09, cz + h / 2 + .036), (x, y + .09, cz + h / 2 + .036), (x, y + .10, cz + h / 2 - .006)], .0125, tint(c, .85), 8); b.emit()
    g = Bulk(name + '_Grille'); o = x + d / 2 - .013; g.raw([(o, y + sq(a, .845)[0], cz + sq(a, .845)[1]) for a in A], [list(range(m))], (0.34, 0.33, 0.37, 1.0)); W, H = w * .83, h * .83
    for k in range(1, 12): g.box((o + .003, y, cz - H / 2 + H * k / 12), (.006, W, .0055), c)
    for k in range(1, 10): g.box((o + .003, y - W / 2 + W * k / 10, cz), (.006, .0055, H), c)
    g.lathe((o + .002, y, cz), [(0, 0), (.055, 0), (.050, .010), (0, .013)], c, 18, pitch=math.pi / 2); g.emit()


def hamper(name, x, y, *, r=.245, h=.655):
    """white woven willow, open, a rolled rim"""
    b = Bulk(name); m, n = 48, 26; col = WICKER; R = lambda t: r * (.88 + .12 * t)
    V = [(x + (R(k / n) + .0055 * math.cos(math.pi * k) * math.cos(12 * a)) * math.cos(a), y + (R(k / n) + .0055 * math.cos(math.pi * k) * math.cos(12 * a)) * math.sin(a), .010 + (h - .03) * k / n) for k in range(n + 1) for a in [2 * math.pi * i / m for i in range(m)]]
    b.raw(V, [[k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i] for k in range(n) for i in range(m)], [tint(col, .86 if k % 2 else 1.0) for k in range(n) for i in range(m)])
    b.lathe((x, y, h - .032), [(r - .018, 0), (r + .012, 0), (r + .016, .016), (r + .012, .032), (r - .018, .032)], tint(col, .92), 40, loop=True); b.lathe((x, y, 0), [(0, 0), (r * .90, 0), (r * .92, .014), (0, .014)], tint(col, .85), 32); b.lathe((x, y, h - .10), [(0, 0), (r - .012, 0), (0, .01)], (0.40, 0.36, 0.38, 1.0), 24)
    V = [(x + (r - .016) * k * math.cos(a), y + (r - .016) * k * math.sin(a), z) for k, z in ((1, h - .02), (.96, h - .10)) for a in [2 * math.pi * i / m for i in range(m)]]; b.raw(V, [[i, m + i, m + (i + 1) % m, (i + 1) % m][::-1] for i in range(m)], (0.46, 0.41, 0.42, 1.0)); b.emit()


def rug(name, x0, x1, y0, y1, *, fold=None):
    """an old flowered carpet, dark teal and rose, fringed at both ends; fold: the y from which its north end is turned back over itself"""
    b = Bulk(name); T = .014; teal, rose, dk, cr = (0.24, 0.32, 0.36, 1.0), (0.48, 0.30, 0.36, 1.0), (0.16, 0.15, 0.22, 1.0), (0.56, 0.48, 0.50, 1.0); W, L = x1 - x0, y1 - y0; e = fold if fold else y1
    def cf(u, v):
        x, y = u * W, v * (e - y0); d = min(x, W - x, y, L - y)
        if d < .05: return dk
        if d < .20: return rose if (int(x / .10) + int(y / .10)) % 2 else teal
        if d < .24: return cr
        return (teal, rose, dk, teal, cr)[(int(x / .085) * 3 + int(y / .085) * 5 + int(x / .17) * int(y / .17)) % 5]
    b.cloth(36, 32, lambda u, v: (x0 + u * W, y0 + v * (e - y0), .006 + T), rose, thick=T, under=False, cfn=cf, smooth=False)
    for k in range(int(W / .035)): b.box((x0 + .02 + k * .035, y0 - .022, .009), (.012, .044, .008), cr)
    if fold:
        r = .030; b.cloth(36, 14, lambda u, v: (x0 + u * W, e + r * math.sin(min(1, v * 2.2) * math.pi) - max(0, v * 2.2 - 1) * .26, .006 + T + r - r * math.cos(min(1, v * 2.2) * math.pi) - .010 * max(0, v * 2.2 - 1.6)), tint(cr, .8), thick=.010, smooth=True)
    else:
        for k in range(int(W / .035)): b.box((x0 + .02 + k * .035, y1 + .022, .009), (.012, .044, .008), cr)
    b.emit()


# ------------------------------------------------------------------ lights
def globes(name, bulbs, string, *, first=0, wire=(0.20, 0.19, 0.22, 1.0)):
    """the string of small warm globes, each where the paintings light one"""
    c = Bulk(name + '_String'); c.tube(string, .0055, wire, 6); k = first
    for p in bulbs: c.lathe((p[0], p[1], p[2] + .016), [(0, 0), (.011, 0), (.012, .026), (0, .030)], wire, 8); g = Bulk('Fairy_%d' % k); g.ball(p, .021, (1.0, 0.84, 0.60, 1.0), rings=7, segments=10); g.emit(); k += 1
    c.emit(); return k
